using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Graphics.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What grows on a battle's stage, a photo tour's course and the arena of a battle in real time (style guide, "Arenas
/// (G8)", "The stages' land"): the open world's own trees, shrubs, ferns, logs, mushrooms and grass
/// (<see cref="OpenTreeArt"/>), leaf by leaf on one sheet (<see cref="SoftTextures.Leaves"/>), each shape made once and
/// laid again turned, sized and shaded by its seed. Stones are <see cref="StageLand"/>'s.
/// </summary>
internal static class SoftFoliage
{
    /// <summary>
    /// How many whole sheets to the left the leaves' texture coordinates are laid: the sheet repeats, so the picture is the same,
    /// and the lit program knows a leaf by it (<c>FieldShaders</c>, <c>leaf</c>).
    /// </summary>
    public const float Aside = -64f;

    /// <summary>How many shapes of each kind of tree there are.</summary>
    private const int Variants = 6;

    private static readonly Dictionary<(string, int), MeshBuilder> kept = new();

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static MeshBuilder Kept(string what, int variant, Func<MeshBuilder> make)
    {
        lock (kept)
        {
            if (!kept.TryGetValue((what, variant), out var made)) kept[(what, variant)] = made = make();
            return made;
        }
    }

    // (the open world's greens are made for its own brighter sun: a stage's trees and shrubs are laid a sixth lighter)
    private const float Lighter = 1.18f;

    // Boughs under snow: white over all their length, a grey green left within
    private static readonly OpenSeasonLook Laden = OpenSeasonLook.Winter with { PineDark = (Rgb(136, 164, 172), Rgb(156, 182, 190)), PineLight = (Rgb(244, 248, 255), Rgb(252, 254, 255)) };

    private static void Lay(MeshBatches batches, MeshBuilder piece, Vector3 at, Vector3 size, float yaw, float shade = 1f) =>
        batches.For(SoftTextures.Leaves).AppendLaid(piece, Matrix4x4.CreateScale(size) * Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(at), Aside, shade);

    private static MeshBuilder Clutter(OpenClutterKind kind) => Kept("clutter", (int)kind, () => OpenTreeArt.Clutter(kind, OpenSeasonLook.Default));

    // ------------------------------------------------------------------ trees

    /// <summary>A pine: whorls of boughs of needles up a straight trunk, about 3.6 units tall at size one; under <paramref name="snow"/> its boughs are laden.</summary>
    public static void Pine(MeshBatches batches, float cx, float cz, int seedX, int seedY, float scale = 1f, bool snow = false, float y0 = 0f)
    {
        int v = (int)(Rand(seedX, seedY, 3) * Variants);
        var tree = snow ? Kept("snowpine", v, () => OpenTreeArt.Pine(v, Laden)) : Kept("pine", v, () => OpenTreeArt.Pine(v));
        float s = 0.62f * (0.9f + Rand(seedX, seedY, 4) * 0.22f) * scale, wide = 0.94f + 0.2f * Rand(seedX, seedY, 6);
        Lay(batches, tree, new Vector3(cx, y0 - 0.03f, cz), new Vector3(s * wide, s, s * wide), Rand(seedX, seedY, 5) * MathF.Tau, (0.92f + 0.16f * Rand(seedX, seedY, 7)) * Lighter);
    }

    /// <summary>A broad-leaved tree: a bending trunk, boughs and a crown of leaves, about 3.1 units tall at size one.</summary>
    public static void Round(MeshBatches batches, float cx, float cz, int seedX, int seedY, float scale = 1f, float y0 = 0f)
    {
        int v = (int)(Rand(seedX, seedY, 3) * Variants);
        var tree = Kept("broadleaf", v, () => OpenTreeArt.Broadleaf(v));
        float s = 0.68f * (0.9f + Rand(seedX, seedY, 4) * 0.22f) * scale, wide = 0.94f + 0.18f * Rand(seedX, seedY, 6);
        Lay(batches, tree, new Vector3(cx, y0 - 0.03f, cz), new Vector3(s * wide, s, s * wide), Rand(seedX, seedY, 5) * MathF.Tau, (0.92f + 0.16f * Rand(seedX, seedY, 7)) * Lighter);
    }

    // ------------------------------------------------------------------ undergrowth

    /// <summary>
    /// A bush about as tall as <paramref name="size"/> and twice as wide: a shrub of leaves with a smaller one leaning out on
    /// each side; of a <paramref name="kind"/> (plain, in flower, gorse, under snow).
    /// </summary>
    public static void Bush(MeshBatches batches, Vector3 at, float size, int seed, OpenClutterKind kind = OpenClutterKind.Bush, float shade = Lighter)
    {
        var shrub = Clutter(kind);
        float turn = Rand(seed, 0, 31) * MathF.Tau;
        Lay(batches, shrub, at, new Vector3(1.35f, 1.28f, 1.35f) * size, turn, (0.96f + 0.1f * Rand(seed, 1, 31)) * shade);
        for (int k = 0; k < 2; k++)
        {
            float side = k == 0 ? -1f : 1f, s = (0.74f + 0.26f * Rand(seed, k, 33)) * size;
            Lay(batches, shrub, at + new Vector3(side * (0.55f + 0.14f * Rand(seed, k, 32)) * size, 0, (Rand(seed, k, 34) - 0.35f) * 0.5f * size), new Vector3(s, s, s), turn + 1.9f * (k + 1), (0.9f + 0.18f * Rand(seed, k, 35)) * shade);
        }
    }

    /// <summary>A single piece of undergrowth of a kind (a fern, reeds, an agave, dune grass, a shrub), at a size of its own.</summary>
    public static void Piece(MeshBatches batches, OpenClutterKind kind, float x, float z, float size, int seed, float y = 0f) =>
        Lay(batches, Clutter(kind), new Vector3(x, y, z), new Vector3(size), Rand(seed, 2, 36) * MathF.Tau, (0.92f + 0.16f * Rand(seed, 3, 36)) * Lighter);

    /// <summary>A fallen log of <paramref name="length"/>, turned <paramref name="yaw"/> radians, moss along its back.</summary>
    public static void Log(MeshBatches batches, Vector3 at, float length, float radius, float yaw) =>
        Lay(batches, Clutter(OpenClutterKind.Log), at, new Vector3(length / 1.7f, radius / 0.18f, radius / 0.18f), yaw, Lighter);

    /// <summary>A troop of mushrooms, <paramref name="size"/> about how tall the tallest stands.</summary>
    public static void Mushroom(MeshBatches batches, Vector3 at, float size) =>
        Lay(batches, Clutter(OpenClutterKind.Mushrooms), at, new Vector3(size * 3.4f), at.X * 3.1f + at.Z);

    // ------------------------------------------------------------------ stones and grass

    /// <summary>A boulder with two smaller stones fallen off it, dark at its foot and pale on top (<see cref="StageLand.Boulder"/>).</summary>
    public static void Rock(MeshBuilder b, float cx, float cz, float size, int seed, Color? footColor = null, Color? bodyColor = null, Color? topColor = null, Color? grown = null)
    {
        Color foot = footColor ?? Rgb(98, 96, 104), body = bodyColor ?? Rgb(146, 142, 142), top = topColor ?? Rgb(196, 192, 184);
        // (moss on the stones of a green place)
        var over = grown ?? (footColor == null ? Rgb(112, 158, 78) : null);
        StageLand.Boulder(b, new Vector3(cx, 0, cz), size * 1.35f, seed, foot, body, top, over);
        float side = Rand(seed, 3, 41) < 0.5f ? -1f : 1f;
        StageLand.Boulder(b, new Vector3(cx + side * 0.86f * size, 0, cz + 0.30f * size), size * (0.42f + 0.2f * Rand(seed, 4, 41)), seed + 57, foot, body, top, over);
        StageLand.Boulder(b, new Vector3(cx - side * 0.62f * size, 0, cz + 0.62f * size), size * (0.20f + 0.14f * Rand(seed, 5, 41)), seed + 91, foot, body, top, over);
    }

    /// <summary>
    /// A tuft of grass: eleven broad blades leaning out of one foot, dark at the root and light at the tips, swaying in the
    /// wind; with a <paramref name="flower"/> (<see cref="OpenTreeArt.FlowerOf"/>, none under nought) four blossoms over them.
    /// </summary>
    public static void Tuft(MeshBuilder b, float cx, float cz, float width, float height, int seed, Color? rootColor = null, Color? tipColor = null, int flower = -1, float y = 0f)
    {
        Color root = rootColor ?? Rgb(78, 150, 74), tip = tipColor ?? Rgb(160, 214, 112);
        const int shapes = 8;
        int v = (int)(Rand(seed, 6, 37) * shapes);
        string key = $"tuft {root.R},{root.G},{root.B} {tip.R},{tip.G},{tip.B} {flower}";
        var tuft = Kept(key, v, () => { var made = new MeshBuilder(); OpenTreeArt.Tuft(made, 40 + v, root, tip, flower); return made; });
        float s = width / 0.52f, h = height / 0.27f;
        b.AppendLaid(tuft, Matrix4x4.CreateScale(s, flower < 0 ? h : MathF.Min(h, s * 1.2f), s) * Matrix4x4.CreateRotationY(Rand(seed, 7, 37) * MathF.Tau) * Matrix4x4.CreateTranslation(cx, y, cz), 0f, 0.93f + 0.14f * Rand(seed, 8, 37));
    }

    /// <summary>
    /// A wild flower as a stage shows one, large enough to be told across the field: three stems, each with a blossom of six petals
    /// round its heart, turned up and toward the lens (<see cref="OpenTreeArt.FlowerOf"/> for its kind's colours).
    /// </summary>
    public static void Flower(MeshBuilder b, float cx, float cz, float size, int seed, int kind)
    {
        var (petal, heart) = OpenTreeArt.FlowerOf(kind);
        var stem = Rgb(92, 160, 78);
        for (int i = 0; i < 3; i++)
        {
            float a = i * 2.1f + Rand(seed, i, 51) * 1.6f, out1 = (0.05f + 0.16f * Rand(seed, i, 52)) * size * 2.2f, h = (0.62f + 0.55f * Rand(seed, i, 53)) * size;
            var foot = new Vector3(cx + MathF.Cos(a) * out1 * 0.4f, 0, cz + MathF.Sin(a) * out1 * 0.4f);
            var head = new Vector3(cx + MathF.Cos(a) * out1, h, cz + MathF.Sin(a) * out1);
            var w = new Vector3(0.018f * size, 0, 0);
            var top = MeshBuilder.Sway(stem, 0.5f);
            b.Tri(foot - w, foot + w, head, default, default, default, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, stem, stem, top);
            // The blossom's face
            var n = Vector3.Normalize(new Vector3((Rand(seed, i, 54) - 0.5f) * 0.9f, 0.75f, 0.75f));
            var x = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, n)); var y = Vector3.Cross(n, x);
            float r = (0.15f + 0.05f * Rand(seed, i, 55)) * size;
            Color p0 = MeshBuilder.Sway(MeshBuilder.Scale(petal, 0.80f), 0.5f), p1 = MeshBuilder.Sway(petal, 0.5f), c = MeshBuilder.Sway(heart, 0.5f);
            var lit = Vector3.Normalize(n + Vector3.UnitY);
            for (int k = 0; k < 6; k++)
            {
                float t = k * MathF.Tau / 6f + a;
                Vector3 way = x * MathF.Cos(t) + y * MathF.Sin(t), side = -x * MathF.Sin(t) + y * MathF.Cos(t);
                Vector3 l = head + way * r * 0.62f - side * r * 0.32f, q = head + way * r * 0.62f + side * r * 0.32f, tip = head + way * r + n * r * 0.12f;
                b.Tri(head, l, q, default, default, default, lit, lit, lit, p0, p1, p1);
                b.Tri(l, tip, q, default, default, default, lit, lit, lit, p1, p1, p1);
                Vector3 h0 = head + n * 0.012f * size + way * r * 0.26f, h1 = head + n * 0.012f * size + (x * MathF.Cos(t + MathF.Tau / 6f) + y * MathF.Sin(t + MathF.Tau / 6f)) * r * 0.26f;
                b.Tri(head + n * r * 0.16f, h0, h1, default, default, default, lit, lit, lit, c, c, c);
            }
        }
    }
}
