using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// How a batch of static geometry is shaded. <see cref="Light"/> and <see cref="HomeLight"/> are the pools and
/// halos added on top after dark: the first for lights that burn all night, the second for the windows of homes.
/// </summary>
internal enum MeshPass { Opaque, Ground, Water, SoftWater, Light, HomeLight }

/// <summary>A rectangle of a map's tiles: a chunk of a streamed map, or the part of a map a scene covers.</summary>
internal readonly record struct TileWindow(int X, int Y, int Width, int Height)
{
    public int Right => X + Width;
    public int Bottom => Y + Height;
    public bool Contains(int x, int y) => x >= X && y >= Y && x < Right && y < Bottom;
}

/// <summary>A rectangle of ground, x and z in tiles: what the camera can see, or where shadows can reach it from.</summary>
internal readonly record struct GroundRect(float MinX, float MinZ, float MaxX, float MaxZ)
{
    public bool Touches(Vector3 min, Vector3 max) => max.X >= MinX && min.X <= MaxX && max.Z >= MinZ && min.Z <= MaxZ;
}

/// <summary>Collects static geometry into one mesh per texture and pass, which keeps draw calls low.</summary>
internal sealed class MeshBatches
{
    private readonly Dictionary<(uint, MeshPass, int), (Texture2D Tex, MeshBuilder Builder)> map = new();

    /// <summary>
    /// While this is not 0, geometry goes into a mesh of its own for that chunk of the map, and a chunk is only
    /// drawn when it is in view. For what there is a great deal of across a map: its trees.
    /// </summary>
    public int Chunk { get; set; }

    /// <summary>The chunk a tile belongs to: squares of eight tiles.</summary>
    public static int ChunkOf(int tileX, int tileY) => 1 + ((tileX + 64) >> 3) + ((tileY + 64) >> 3) * 256;

    public MeshBuilder For(Texture2D tex, MeshPass pass = MeshPass.Opaque)
    {
        if (!map.TryGetValue((tex.Id, pass, Chunk), out var entry))
        {
            entry = (tex, new MeshBuilder());
            map[(tex.Id, pass, Chunk)] = entry;
        }
        return entry.Builder;
    }

    /// <summary>Adds geometry that was built before its texture existed (an art sheet is uploaded last).</summary>
    public void Attach(Texture2D tex, MeshPass pass, MeshBuilder builder)
    {
        if (builder.VertexCount > 0) For(tex, pass).Append(builder, Matrix4x4.Identity);
    }

    public IEnumerable<(Texture2D Tex, MeshPass Pass, bool Chunked, MeshBuilder Builder)> All
    {
        get { foreach (var (key, e) in map) yield return (e.Tex, key.Item2, key.Item3 != 0, e.Builder); }
    }
}

/// <summary>
/// Uploaded static scenery: each batch drawn with the lit scene shader (or a water shader), and the opaque
/// batches drawn again into the shadow map. Texels marked as lit glass glow after dark (see
/// <see cref="FieldShaders.SetGlow"/>), and the light batches are added on top.
/// </summary>
internal sealed class SceneMeshes
{
    /// <param name="Bounds">Set for a chunk of the map, which is skipped when out of view; null for what is always drawn.</param>
    /// <param name="Prepass">Set for what lays down its depth before it is shaded (see <see cref="Draw"/>): foliage, and all of a battle's stage.</param>
    /// <param name="Solid">Stands on the ground and hides it (<see cref="MeshPass.Opaque"/>), so it is drawn before the ground is.</param>
    /// <param name="Water">Drawn with the field's water program, which reads the mirror (plan 09 · L10).</param>
    private sealed record Part(Mesh Mesh, Material Main, Material? Depth, (Vector3 Min, Vector3 Max)? Bounds, Material? Prepass, bool Solid, bool Water = false);
    private readonly List<Part> parts = new();
    private readonly List<(Mesh Mesh, Material Material, bool Home)> lights = new();

    /// <summary>
    /// Lays the depth of everything solid down before any of it is shaded. For a scene looked at from low down,
    /// where one thing stands behind another all the way to the horizon: a battle's stage.
    /// </summary>
    public bool PrepassEverything { get; init; }

    /// <param name="prepassEverything">See <see cref="PrepassEverything"/>.</param>
    public static SceneMeshes Upload(MeshBatches batches, FieldShaders shaders, bool prepassEverything = false)
    {
        var result = new SceneMeshes { PrepassEverything = prepassEverything };
        foreach (var (tex, pass, chunked, builder) in batches.All)
        {
            if (builder.VertexCount == 0) continue;
            result.Add(builder.Upload(), tex, pass, chunked ? builder.Bounds() : null, shaders);
        }
        return result;
    }

    /// <summary>Adds a mesh that is already on the GPU, to be drawn with a texture in a pass.</summary>
    /// <param name="bounds">Set for one of the map's chunks of trees, which is skipped when out of view and gets a depth pre-pass.</param>
    public void Add(Mesh mesh, Texture2D tex, MeshPass pass, (Vector3 Min, Vector3 Max)? bounds, FieldShaders shaders)
    {
        if (pass is MeshPass.Light or MeshPass.HomeLight)
        {
            // Lights are unlit and added on top of the scene
            lights.Add((mesh, RenderContext.MaterialFor(shaders.Light, tex), pass == MeshPass.HomeLight));
            return;
        }
        var shader = pass == MeshPass.Water ? shaders.Water : pass == MeshPass.SoftWater ? shaders.SoftWater : shaders.World;
        var main = RenderContext.MaterialFor(shader, tex);
        Material? depth = pass == MeshPass.Opaque ? RenderContext.MaterialFor(shaders.Depth, tex) : null;
        // Chunks are the map's trees: many layers of leaves over each other, so they get a depth pre-pass
        bool early = PrepassEverything ? pass is MeshPass.Opaque or MeshPass.Ground : bounds != null && pass == MeshPass.Opaque;
        Material? prepass = early ? RenderContext.MaterialFor(shaders.Prepass, tex) : null;
        parts.Add(new Part(mesh, main, depth, bounds, prepass, pass == MeshPass.Opaque, pass == MeshPass.Water));
    }

    private static bool Hidden(Part part, GroundRect? within) =>
        within.HasValue && part.Bounds is { } b && !within.Value.Touches(b.Min, b.Max);

    /// <summary>
    /// Draws the scenery. Foliage goes first, as depth alone: a forest is many cut-out layers over each other,
    /// and shading every layer costs a couple of milliseconds. With the depth laid down (and not written again),
    /// only the leaves that end up visible are shaded, and the ground beneath them is skipped too. Then what
    /// stands on the ground (buildings, props, the trees themselves), and the ground last, so that none of it
    /// is shaded where something stands on it.
    /// </summary>
    /// <param name="view">The ground the camera can see; chunks of the map outside it are skipped. Null draws everything.</param>
    public void Draw(GroundRect? view = null)
    {
        bool early = false;
        foreach (var part in parts)
        {
            if (!part.Prepass.HasValue || Hidden(part, view)) continue;
            if (!early)
            {
                Rlgl.DrawRenderBatchActive();
                Rlgl.ColorMask(false, false, false, false);
                early = true;
            }
            Raylib.DrawMesh(part.Mesh, part.Prepass.Value, Placed);
            FrameProfiler.Count(part.Mesh.TriangleCount);
        }
        if (early) Rlgl.ColorMask(true, true, true, true);

        foreach (var part in parts)
            if (part.Solid && !Hidden(part, view)) Shade(part);
        foreach (var part in parts)
            if (!part.Solid && !Hidden(part, view)) Shade(part);
    }

    /// <summary>
    /// Draws only what stands on the ground (buildings, props, trees: <see cref="MeshPass.Opaque"/>), for the mirror
    /// pass (plan 09 · L10): the ground, grass, water and lights are never mirrored. The trees lay their depth down
    /// first, as in <see cref="Draw"/>.
    /// </summary>
    public void DrawStanding(GroundRect? view = null)
    {
        bool early = false;
        foreach (var part in parts)
        {
            if (!part.Solid || !part.Prepass.HasValue || Hidden(part, view)) continue;
            if (!early)
            {
                Rlgl.DrawRenderBatchActive();
                Rlgl.ColorMask(false, false, false, false);
                early = true;
            }
            Raylib.DrawMesh(part.Mesh, part.Prepass.Value, Placed);
            FrameProfiler.Count(part.Mesh.TriangleCount);
        }
        if (early) Rlgl.ColorMask(true, true, true, true);
        foreach (var part in parts)
            if (part.Solid && !Hidden(part, view)) Shade(part);
    }

    /// <summary>Whether any of this scene is water the field's water program draws (and so may mirror).</summary>
    public bool HasWater
    {
        get
        {
            foreach (var part in parts)
                if (part.Water) return true;
            return false;
        }
    }

    /// <summary>
    /// Hands the water the mirror pass's target as its material's second map, which raylib binds to the program's
    /// <c>texture1</c> as it draws (plan 09 · L10); a texture of id 0 unbinds it. The materials' maps are shared
    /// memory, so the change holds for every draw after it.
    /// </summary>
    public unsafe void MirrorWater(Texture2D mirror)
    {
        foreach (var part in parts)
            if (part.Water && part.Main.Maps != null) part.Main.Maps[(int)MaterialMapIndex.Metalness].Texture = mirror;
    }

    private static void Shade(Part part)
    {
        if (part.Prepass.HasValue) Rlgl.DisableDepthMask();
        Raylib.DrawMesh(part.Mesh, part.Main, Placed);
        FrameProfiler.Count(part.Mesh.TriangleCount);
        if (part.Prepass.HasValue) Rlgl.EnableDepthMask();
    }

    /// <summary>
    /// Adds the light that lamps, doors and windows throw, each kind at its own strength (0 to 1) and all of it
    /// tinted by <paramref name="tint"/>.
    /// </summary>
    public unsafe void DrawLights(float publicLevel, float homeLevel, Vector3 tint)
    {
        if (lights.Count == 0 || (publicLevel <= 0.01f && homeLevel <= 0.01f)) return;
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetBlendMode(BlendMode.Additive);
        Rlgl.DisableDepthMask();
        foreach (var (mesh, material, home) in lights)
        {
            float level = Math.Clamp(home ? homeLevel : publicLevel, 0f, 1f);
            if (level <= 0.01f) continue;
            // Additive blending multiplies by alpha, so the level goes there alone
            material.Maps[(int)MaterialMapIndex.Albedo].Color = new Color(
                (int)(255 * Math.Clamp(tint.X, 0f, 1f)), (int)(255 * Math.Clamp(tint.Y, 0f, 1f)),
                (int)(255 * Math.Clamp(tint.Z, 0f, 1f)), (int)(255 * level));
            Raylib.DrawMesh(mesh, material, Placed);
            FrameProfiler.Count(mesh.TriangleCount);
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        Rlgl.EnableDepthMask();
    }

    /// <summary>
    /// Where the meshes are drawn: as they lie, but for the Distortion World's walls and floors once the world is turned
    /// (<see cref="GravityView"/>), which the renderer sets round each scene and puts back. Transposed, as raylib takes it.
    /// </summary>
    internal static Matrix4x4 Placed = Matrix4x4.Identity;

    /// <summary>Draws everything that casts shadows, for the shadow-map pass.</summary>
    /// <param name="casters">The ground whose shadows can reach the view; chunks outside it are skipped. Null draws everything.</param>
    public void DrawDepth(GroundRect? casters = null)
    {
        foreach (var part in parts)
        {
            if (!part.Depth.HasValue || Hidden(part, casters)) continue;
            Raylib.DrawMesh(part.Mesh, part.Depth.Value, Placed);
            FrameProfiler.Count(part.Mesh.TriangleCount);
        }
    }

    /// <summary>
    /// Frees the meshes when a chunk of the world is left behind. The materials' shaders and textures are shared
    /// or belong to the scene, so only each material's own table of maps is freed: unloading a material whole
    /// would take the shader with it.
    /// </summary>
    public unsafe void Unload()
    {
        static void Free(Material? material)
        {
            if (material is { } m && m.Maps != null) Raylib.MemFree(m.Maps);
        }
        foreach (var part in parts)
        {
            Gpu.Unload(part.Mesh);
            Free(part.Main);
            Free(part.Depth);
            Free(part.Prepass);
        }
        foreach (var (mesh, material, _) in lights)
        {
            Gpu.Unload(mesh);
            Free(material);
        }
        parts.Clear();
        lights.Clear();
    }
}

/// <summary>Trees and foliage cards shared by the field maps and the battle stage.</summary>
internal static partial class TreeModels
{
    private static readonly Vector3 Up = Vector3.UnitY;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>Sinnoh pine: four tiers of needled cones with serrated, cut-out rims.</summary>
    /// <param name="y0">The height of the ground the tree stands on.</param>
    /// <param name="snow">Snow lies on it: each tier is white at its tip, fading into its green toward the rim.</param>
    /// <param name="season">A season's palette (plan 22 · U3): its pines' greens, and in winter snow on every tier; null is the field's own.</param>
    public static void Pine(MeshBatches batches, float cx, float cz, int seedX, int seedY, float scale = 1f, bool soft = false, float y0 = 0f, bool snow = false, SeasonPalette? season = null)
    {
        season ??= SeasonPalette.Default;
        snow |= season.Snow;
        if (soft)
        {
            SoftFoliage.Pine(batches, cx, cz, seedX, seedY, scale);
            return;
        }
        float s = (0.92f + Rand(seedX, seedY, 3) * 0.16f) * scale;
        batches.For(SceneTextures.Bark).Cylinder(new(cx, y0, cz), 0.12f * scale, 0.08f * scale, 1.1f * s, 7, Color.White, cap: false);

        var tint = Groves.Drifted(PixelCanvas.Mix(season.PineFrom, season.PineTo, Rand(seedX, seedY, 4)), seedX, seedY);
        var b = batches.For(SceneTextures.Needles);
        (float BaseY, float ApexY, float R)[] tiers =
        {
            (0.5f, 2.0f, 0.7f), (1.25f, 2.7f, 0.6f), (2.0f, 3.4f, 0.48f), (2.75f, 4.1f, 0.34f)
        };
        const int segments = 14;
        float spin = Rand(seedX, seedY, 5) * MathF.Tau;
        for (int k = 0; k < tiers.Length; k++)
        {
            var (baseY, apexY, radius) = tiers[k];
            float h = (apexY - baseY) * s, r = radius * s;
            var apex = new Vector3(cx, y0 + apexY * s, cz);
            // Lower tiers are darker, so the tree is lit from above; everything sways a little, more toward the top
            var tierColor = PixelCanvas.Mix(MeshBuilder.Scale(tint, 0.86f), Groves.Sunlit(tint), 0.12f + k * 0.14f);
            float sway = 0.12f + k * 0.08f;
            // Under snow the tip of each tier is white, and its rim keeps its green
            var tip = snow ? new Color(250, 252, 255, 255) : PixelCanvas.Light1(tierColor, 0.3f);

            for (int i = 0; i < segments; i++)
            {
                float a0 = spin + i * MathF.Tau / segments, a1 = spin + (i + 1) * MathF.Tau / segments;
                var d0 = new Vector3(MathF.Cos(a0), 0, MathF.Sin(a0));
                var d1 = new Vector3(MathF.Cos(a1), 0, MathF.Sin(a1));
                var rim0 = new Vector3(cx, y0 + baseY * s, cz) + d0 * r;
                var rim1 = new Vector3(cx, y0 + baseY * s, cz) + d1 * r;
                var n0 = Vector3.Normalize(d0 * h + Up * r);
                var n1 = Vector3.Normalize(d1 * h + Up * r);
                var na = Vector3.Normalize(n0 + n1);
                float u0 = i / (float)segments * 3f, u1 = (i + 1) / (float)segments * 3f;
                b.Tri(apex, rim0, rim1, new((u0 + u1) / 2f, 0), new(u0, 1), new(u1, 1), na, n0, n1,
                    MeshBuilder.Sway(tip, sway), MeshBuilder.Sway(tierColor, sway * 0.6f), MeshBuilder.Sway(tierColor, sway * 0.6f));
            }
            // And what lies on the boughs: a cap on each tier with a ragged foot, some of its tongues run down further than others
            if (!snow) continue;
            var cap = batches.For(SceneTextures.White);
            Vector3 On(int i, out Vector3 normal)
            {
                float a = spin + i * MathF.Tau / segments, down = (i % 2 == 0 ? 0.74f : 0.5f) + 0.2f * (Rand(seedX * 7 + i % segments, seedY * 5 + k, 1921) - 0.5f);
                var d = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
                normal = Vector3.Normalize(d * h + Up * r);
                return apex + (new Vector3(cx, y0 + baseY * s, cz) + d * r - apex) * down + normal * 0.025f * s;
            }
            Color crown = new(244, 248, 255, 255), fringe = new(206, 220, 244, 255);
            for (int i = 0; i < segments; i++)
            {
                var p = On(i, out var np);
                var q = On(i + 1, out var nq);
                cap.Tri(apex + Up * 0.03f * s, p, q, default, default, default, Vector3.Normalize(np + nq), np, nq,
                    MeshBuilder.Sway(crown, sway), MeshBuilder.Sway(fringe, sway * 0.75f), MeshBuilder.Sway(fringe, sway * 0.75f));
            }
        }
    }

    /// <summary>Round broadleaf tree: a few leafy clumps on a short trunk.</summary>
    /// <param name="y0">The height of the ground the tree stands on.</param>
    /// <param name="season">A season's palette (plan 22 · U3): its crowns' tints, gold in autumn and snow in winter; null is the field's own.</param>
    /// <param name="grove">The place's grove (style guide, "Livelier land"): some of its trees wear its colour.</param>
    public static void Round(MeshBatches batches, float cx, float cz, int seedX, int seedY, float scale = 1f, bool soft = false, float y0 = 0f, SeasonPalette? season = null, Grove grove = Grove.None)
    {
        season ??= SeasonPalette.Default;
        if (soft)
        {
            SoftFoliage.Round(batches, cx, cz, seedX, seedY, scale);
            return;
        }
        float s = (0.92f + Rand(seedX, seedY, 3) * 0.16f) * scale;
        batches.For(SceneTextures.Bark).Cylinder(new(cx, y0, cz), 0.14f * scale, 0.1f * scale, 0.9f * s, 7, Color.White, cap: false);

        // The crown hangs low over a short trunk, so trees cut off by the top of the screen still read as foliage
        var tint = Groves.Drifted(PixelCanvas.Mix(season.RoundFrom, season.RoundTo, Rand(seedX, seedY, 4)), seedX, seedY);
        if (grove != Grove.None && Rand(seedX, seedY, 14) < Groves.ShareOf(grove))
        {
            var (from, to) = Groves.CrownOf(grove);
            tint = PixelCanvas.Mix(from, to, Rand(seedX, seedY, 15));
        }
        LeafBall(batches, new Vector3(cx, y0 + 1.45f * s, cz), 0.74f * s, 0.86f * s, tint, 0.25f);
        LeafBall(batches, new Vector3(cx - 0.22f * scale, y0 + 2.05f * s, cz + 0.06f * scale), 0.5f * s, 0.58f * s, PixelCanvas.Light1(tint, 0.08f), 0.4f);
        LeafBall(batches, new Vector3(cx + 0.26f * scale, y0 + 1.85f * s, cz - 0.1f * scale), 0.46f * s, 0.52f * s, tint, 0.35f);
    }

    /// <summary>A round clump of leaves: a solid core plus a cut-out shell for a leafy outline.</summary>
    private static void LeafBall(MeshBatches batches, Vector3 center, float radius, float height, Color tint, float sway)
    {
        // Lit from above: its foot is three fifths of its tint and bluer (style guide, "Livelier land")
        // (blossom keeps its light: pale petals shaded as leaves are came out mauve and grey)
        bool pale = Math.Min(tint.R, Math.Min(tint.G, tint.B)) >= 150 && tint.R >= tint.G;
        var foot = pale ? new Color((int)(tint.R * 0.88f), (int)(tint.G * 0.76f), (int)(tint.B * 0.8f), 255)
            : new Color((int)(tint.R * 0.62f), (int)(tint.G * 0.68f), (int)(tint.B * 0.8f), 255);
        var top = PixelCanvas.Mix(tint, Groves.Sunlit(tint), 0.62f);
        Icosphere.Add(batches.For(SceneTextures.Leaves), center, new Vector3(radius, height, radius) * 0.9f, MeshBuilder.Scale(top, 0.86f), 0, 1.4f, sway, foot: MeshBuilder.Scale(foot, 0.86f));
        Icosphere.Add(batches.For(SceneTextures.LeafShell), center, new Vector3(radius, height, radius) * 1.08f, top, 1, 1.4f, sway, foot: foot);
    }

    /// <summary>
    /// An upright card facing the camera (which always looks north), swaying at the top: a grass tuft or a flower.
    /// <paramref name="x"/> is its left edge; <paramref name="u0"/> and <paramref name="u1"/> pick a frame of the texture.
    /// </summary>
    /// <param name="y0">The height of the ground it stands on.</param>
    /// <param name="stands">Whether it is a thing that stands there, which the wind doesn't move.</param>
    public static void Card(MeshBuilder b, float x, float z, float w, float h, float u0, float u1, float y0 = 0f, bool stands = false)
    {
        var normal = Vector3.Normalize(new Vector3(0, 0.8f, 0.6f));
        b.Quad(new(x, y0, z), new(x + w, y0, z), new(x + w, y0 + h, z), new(x, y0 + h, z), new(u0, 1), new(u1, 1), new(u1, 0), new(u0, 0),
            Color.White, stands ? Color.White : MeshBuilder.Sway(Color.White, 1f), normal);
    }
}
