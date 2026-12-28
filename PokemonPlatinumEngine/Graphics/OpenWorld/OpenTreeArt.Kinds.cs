using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What an open map's trees are drawn as (style guide, "Open world", "Kinds of tree"): the soft pine's and the round tree's
/// three shapes first, as the files tell them apart, then the kinds a region's land grows (<see cref="OpenWoodland"/>). A
/// value is a row of the impostors' atlas: new ones at the end.
/// </summary>
internal enum OpenTreeShape { PineA, PineB, PineC, RoundA, RoundB, RoundC, Oak, Birch, Cypress, Umbrella, Olive, Copper, Blossom, Golden, Spruce, Maple, Palm, SnowPine }

internal static partial class OpenTreeArt
{
    /// <summary>A tree of a shape, standing at the origin, in a season's look (none: the open world's own).</summary>
    public static MeshBuilder Tree(OpenTreeShape shape, OpenSeasonLook? season = null)
    {
        var look = season ?? OpenSeasonLook.Default;
        bool own = ReferenceEquals(look, OpenSeasonLook.Default), autumn = ReferenceEquals(look, OpenSeasonLook.Autumn);
        // A kind's own greens; in a season of its own the season's, an autumn's warmed toward the kind's
        (Color, Color) Of(Color dark, Color light, Color? fallDark = null, Color? fallLight = null) =>
            own ? (dark, light) : autumn && fallDark is { } d && fallLight is { } l ? (d, l) : (look.BroadDark.A, look.BroadLight.A);
        var b = new MeshBuilder();
        switch (shape)
        {
            case <= OpenTreeShape.PineC:
            {
                int v = (int)shape;
                PineOf(b, 331 + 41 * v, 5.7f + 0.25f * v, 1.86f - 0.16f * v, 0.75f + 0.1f * v, Mix(look.PineDark.A, look.PineDark.B, v * 0.5f), Mix(look.PineLight.A, look.PineLight.B, v * 0.5f));
                return b;
            }
            case <= OpenTreeShape.RoundC: return Broadleaf((int)shape - (int)OpenTreeShape.RoundA, look);
            case OpenTreeShape.Oak: { var (d, l) = Of(Rgb(38, 84, 34), Rgb(116, 168, 62), Rgb(120, 62, 28), Rgb(214, 142, 58)); Oak(b, 1201, d, l); return b; }
            case OpenTreeShape.Copper: { var (d, l) = Of(Rgb(78, 28, 36), Rgb(176, 78, 62), Rgb(112, 30, 26), Rgb(214, 84, 48)); Oak(b, 1249, d, l); return b; }
            case OpenTreeShape.Birch: { var (d, l) = Of(Rgb(72, 128, 50), Rgb(172, 214, 92), Rgb(190, 130, 34), Rgb(252, 214, 84)); Birch(b, 1301, d, l); return b; }
            case OpenTreeShape.Cypress: Cypress(b, 1361, Mix(look.PineDark.A, Rgb(24, 58, 38), 0.6f), Mix(look.PineLight.A, Rgb(84, 126, 66), 0.6f)); return b;
            case OpenTreeShape.Umbrella: UmbrellaPine(b, 1409, Mix(look.PineDark.B, Rgb(30, 76, 48), 0.5f), Mix(look.PineLight.B, Rgb(118, 168, 82), 0.6f)); return b;
            case OpenTreeShape.Olive: { var (d, l) = Of(Rgb(76, 96, 68), Rgb(176, 192, 146), Rgb(76, 96, 68), Rgb(176, 192, 146)); Olive(b, 1451, d, l); return b; }
            // (out of flower they are green, and in autumn as the rest)
            case OpenTreeShape.Blossom: { var (d, l) = Of(Rgb(206, 108, 146), Rgb(255, 214, 226)); FlowerTree(b, 1511, d, l); return b; }
            case OpenTreeShape.Golden: { var (d, l) = Of(Rgb(196, 144, 30), Rgb(255, 222, 88), Rgb(196, 134, 30), Rgb(255, 210, 80)); FlowerTree(b, 1559, d, l); return b; }
            case OpenTreeShape.Maple: { var (d, l) = Of(Rgb(150, 36, 28), Rgb(246, 122, 54), Rgb(150, 36, 28), Rgb(246, 122, 54)); FlowerTree(b, 1601, d, l); return b; }
            case OpenTreeShape.Spruce: PineOf(b, 1667, 6.3f, 1.34f, 0.55f, Mix(look.PineDark.A, Rgb(22, 60, 54), 0.5f), Mix(look.PineLight.A, Rgb(76, 134, 104), 0.4f)); return b;
            case OpenTreeShape.SnowPine: PineOf(b, 1709, 5.6f, 1.45f, 0.8f, Rgb(58, 96, 92), Rgb(236, 243, 252)); return b;
            default: Palm(b, 1759, Rgb(52, 112, 44), Rgb(158, 204, 84)); return b;
        }
    }

    /// <summary>
    /// A crown of leaves in lobes: each a ball of cards standing off the others, lit from above and dark where it goes under
    /// its neighbour, so a crown is a heap of masses and never one ball. The cards are shared out by the lobes' faces.
    /// </summary>
    private static void Crown(MeshBuilder b, int s, (Vector3 Middle, Vector3 Radii)[] lobes, int cards, float card, Color dark, Color light, float sway = 1f)
    {
        float low = float.MaxValue, high = float.MinValue, all = 0f;
        var core = Vector3.Zero;
        foreach (var (m, r) in lobes) { low = MathF.Min(low, m.Y - r.Y); high = MathF.Max(high, m.Y + r.Y); float face = r.X * r.Y + r.Y * r.Z + r.X * r.Z; all += face; core += m * face; }
        core = core / all - new Vector3(0, (high - low) * 0.22f, 0);
        int laid = 0;
        for (int l = 0; l < lobes.Length; l++)
        {
            var (middle, radii) = lobes[l];
            int mine = l == lobes.Length - 1 ? cards - laid : (int)MathF.Round(cards * (radii.X * radii.Y + radii.Y * radii.Z + radii.X * radii.Z) / all);
            laid += mine;
            for (int i = 0; i < mine; i++)
            {
                int k = l * 200 + i;
                // Spread evenly round the lobe, few of them under it
                float z = 1f - 1.62f * (i + 0.5f * Rand(s, k, 20)) / mine, ring = MathF.Sqrt(MathF.Max(0f, 1f - z * z)), a = i * 2.39996f + 0.7f * Rand(s, k, 21);
                var way = new Vector3(ring * MathF.Cos(a), z, ring * MathF.Sin(a));
                float depth = 0.62f + 0.38f * MathF.Sqrt(Rand(s, k, 22));
                var at = middle + way * radii * depth;
                float size = card * (0.80f + 0.42f * Rand(s, k, 23));
                var facing = Vector3.Normalize(way + new Vector3(Rand(s, k, 24) - 0.5f, Rand(s, k, 25) - 0.25f, Rand(s, k, 26) - 0.5f) * 1.15f);
                var x = Vector3.Normalize(Vector3.Cross(facing, MathF.Abs(facing.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY));
                var y = Vector3.Cross(x, facing);
                float turn = Rand(s, k, 27) * MathF.Tau, tone = 0.90f + 0.20f * Rand(s, k, 28);
                (x, y) = ((x * MathF.Cos(turn) + y * MathF.Sin(turn)) * size, (y * MathF.Cos(turn) - x * MathF.Sin(turn)) * size);
                Vector3 N(Vector3 p) => Vector3.Normalize(Vector3.Normalize(p - (middle - new Vector3(0, radii.Y * 0.4f, 0))) * 0.62f + Vector3.Normalize(p - core) * 0.38f + facing * 0.12f);
                Color C(Vector3 p)
                {
                    float over = Math.Clamp((p.Y - low) / (high - low), 0f, 1f), own = Math.Clamp((p.Y - middle.Y) / radii.Y * 0.5f + 0.5f, 0f, 1f), outside = Math.Clamp(((p - middle) / radii).Length(), 0f, 1.1f);
                    var c = MeshBuilder.Scale(Mix(dark, light, over * 0.34f + own * own * 0.52f + outside * outside * 0.22f - 0.10f), tone);
                    return MeshBuilder.Sway(c, (0.08f + 0.20f * over + 0.10f * outside) * sway);
                }
                Vector3 p00 = at - x - y, p10 = at + x - y, p11 = at + x + y, p01 = at - x + y;
                Card(b, 0, p00, p10, p11, p01, N(p00), N(p10), N(p11), N(p01), C(p00), C(p10), C(p11), C(p01));
                if (i % 3 != 0) continue;
                var f = facing * size;
                (p00, p10, p11, p01) = (at - f - y, at + f - y, at + f + y, at - f + y);
                Card(b, 0, p00, p10, p11, p01, N(p00), N(p10), N(p11), N(p01), C(p00), C(p10), C(p11), C(p01));
            }
        }
    }

    // A trunk through points, thinner as it climbs, roots flaring at its foot
    private static void Trunk(MeshBuilder b, Vector3[] at, float r0, float r1, Color bark, int sides = 9, int roots = 0, int s = 0)
    {
        for (int i = 0; i + 1 < at.Length; i++)
        {
            float t0 = i / (at.Length - 1f), t1 = (i + 1) / (at.Length - 1f);
            Tube(b, at[i], at[i + 1], (r0 + (r1 - r0) * t0) * (i == 0 ? 1.22f : 1f), r0 + (r1 - r0) * t1, sides, bark, i * 0.42f, (i + 1) * 0.42f);
        }
        for (int i = 0; i < roots; i++)
        {
            float a = (i + 0.6f * Rand(s, i, 41)) * MathF.Tau / roots; var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
            Tube(b, at[0] + o * r0 * 0.5f + new Vector3(0, r0 * 1.9f, 0), at[0] + o * r0 * 2.6f - new Vector3(0, 0.03f, 0), r0 * 0.55f, r0 * 0.14f, 5, bark, 0f, 0.5f);
        }
    }

    // A broad old tree: a short stout trunk, great boughs, a crown of eight masses wider than it is tall
    private static void Oak(MeshBuilder b, int s, Color dark, Color light)
    {
        var bark = Rgb(98, 82, 66);
        Trunk(b, new Vector3[] { new(0, -0.05f, 0), new(0.04f, 0.55f, 0.02f), new(0.02f, 1.1f, 0.05f), new(-0.03f, 1.6f, 0.03f) }, 0.21f, 0.165f, bark, 10, 5, s);
        var lobes = new (Vector3, Vector3)[8];
        lobes[0] = (new(0, 3.05f, 0), new(1.15f, 0.85f, 1.15f));
        for (int i = 0; i < 7; i++)
        {
            float a = (i + 0.35f * Rand(s, i, 1)) * MathF.Tau / 7f, away = 1.16f + 0.34f * Rand(s, i, 2), y = 2.15f + 0.62f * Rand(s, i, 3), r = 0.74f + 0.24f * Rand(s, i, 4);
            var m = new Vector3(MathF.Cos(a) * away, y, MathF.Sin(a) * away);
            lobes[i + 1] = (m, new Vector3(r, r * 0.78f, r));
            var fork = new Vector3(-0.03f, 1.35f, 0.03f); var elbow = Vector3.Lerp(fork, m, 0.55f) + new Vector3(0, -0.05f, 0);
            Tube(b, fork, elbow, 0.105f, 0.065f, 6, bark, 0f, 0.5f); Tube(b, elbow, m, 0.065f, 0.025f, 5, bark, 0.5f, 0.9f);
        }
        Crown(b, s, lobes, 132, 0.46f, dark, light);
    }

    // A birch: two slender white stems banded with black, a light crown that hangs
    private static void Birch(MeshBuilder b, int s, Color dark, Color light)
    {
        Color white = Rgb(255, 252, 242), band = Rgb(74, 66, 64);
        void Stem(Vector3[] at, float r0, float r1, int marks, int salt)
        {
            for (int i = 0; i + 1 < at.Length; i++)
            {
                float t0 = i / (at.Length - 1f), t1 = (i + 1) / (at.Length - 1f);
                Tube(b, at[i], at[i + 1], r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1, 8, i == 0 ? Mix(white, band, 0.30f) : white, 0.42f, 0.47f);
            }
            for (int i = 0; i < marks; i++)
            {
                float t = (i + 0.2f + 0.6f * Rand(s + salt, i, 5)) / marks * (at.Length - 1), h = 0.030f + 0.035f * Rand(s + salt, i, 6);
                int k = Math.Min((int)t, at.Length - 2); var p = Vector3.Lerp(at[k], at[k + 1], t - k); float r = (r0 + (r1 - r0) * t / (at.Length - 1)) * 1.03f;
                Tube(b, p, p + new Vector3(0, h, 0), r, r, 8, band, 0.42f, 0.46f);
            }
        }
        Stem(new Vector3[] { new(0, -0.05f, 0), new(0.03f, 0.9f, 0), new(-0.02f, 1.9f, 0.03f), new(0.02f, 3.0f, 0.04f), new(0.03f, 4.1f, 0.02f) }, 0.105f, 0.035f, 11, 0);
        Stem(new Vector3[] { new(0.07f, -0.05f, 0.05f), new(0.24f, 0.9f, 0.13f), new(0.40f, 1.9f, 0.20f), new(0.50f, 2.8f, 0.24f) }, 0.075f, 0.03f, 7, 9);
        var lobes = new (Vector3, Vector3)[]
        {
            (new(0.02f, 4.05f, 0.02f), new(0.52f, 0.72f, 0.52f)), (new(0.42f, 3.15f, 0.26f), new(0.66f, 0.80f, 0.60f)), (new(-0.46f, 3.05f, -0.12f), new(0.62f, 0.78f, 0.60f)),
            (new(0.10f, 2.75f, -0.50f), new(0.58f, 0.74f, 0.52f)), (new(-0.12f, 2.55f, 0.52f), new(0.58f, 0.70f, 0.52f)), (new(0.66f, 2.45f, 0.02f), new(0.44f, 0.58f, 0.44f))
        };
        Crown(b, s, lobes, 104, 0.34f, dark, light, 1.5f);
    }

    // A column of dark green, pointed as a flame
    private static void Cypress(MeshBuilder b, int s, Color dark, Color light)
    {
        Trunk(b, new Vector3[] { new(0, -0.05f, 0), new(0, 0.6f, 0) }, 0.11f, 0.10f, Rgb(104, 84, 68), 7);
        const int cards = 116; const float foot = 0.32f, height = 5.6f;
        for (int i = 0; i < cards; i++)
        {
            float t = (i + 0.5f) / cards, a = i * 2.39996f, r = 0.58f * MathF.Pow(MathF.Sin(MathF.PI * MathF.Pow(0.06f + 0.94f * t, 0.72f)), 0.8f) * (0.82f + 0.2f * Rand(s, i, 1)) + 0.02f;
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)); var at = o * r + new Vector3(0, foot + height * t, 0);
            var y = Vector3.Normalize(new Vector3(0, 1f, 0) - o * (0.10f + 0.20f * t)) * (0.46f - 0.16f * t); var x = new Vector3(-o.Z, 0, o.X) * (0.30f - 0.13f * t);
            var n = Vector3.Normalize(o + new Vector3(0, 0.42f, 0)); float tone = 0.86f + 0.28f * Rand(s, i, 2);
            Color low = MeshBuilder.Sway(MeshBuilder.Scale(Mix(dark, light, 0.10f + 0.25f * t), tone), 0.04f + 0.12f * t), high = MeshBuilder.Sway(MeshBuilder.Scale(Mix(dark, light, 0.50f + 0.40f * t), tone), 0.06f + 0.16f * t);
            Card(b, 0, at - x - y, at + x - y, at + x + y, at - x + y, n, n, n, n, low, low, high, high);
        }
    }

    // A stone pine: a tall bare trunk that forks high up under a broad flat crown
    private static void UmbrellaPine(MeshBuilder b, int s, Color dark, Color light)
    {
        var bark = Rgb(150, 104, 80);
        var fork = new Vector3(0.30f, 3.05f, 0.10f);
        Trunk(b, new Vector3[] { new(0, -0.05f, 0), new(0.02f, 0.9f, 0.01f), new(0.12f, 2.0f, 0.04f), fork }, 0.16f, 0.105f, bark, 9, 4, s);
        var lobes = new (Vector3, Vector3)[9];
        lobes[0] = (new(0.30f, 4.35f, 0.10f), new(0.95f, 0.40f, 0.95f));
        for (int i = 0; i < 8; i++)
        {
            float a = (i + 0.4f * Rand(s, i, 1)) * MathF.Tau / 8f, away = 1.12f + 0.42f * Rand(s, i, 2), r = 0.66f + 0.18f * Rand(s, i, 3);
            var m = fork + new Vector3(MathF.Cos(a) * away, 0.98f + 0.18f * Rand(s, i, 4), MathF.Sin(a) * away);
            lobes[i + 1] = (m, new Vector3(r, 0.34f, r));
            Tube(b, fork - new Vector3(0, 0.05f, 0), m - new Vector3(0, 0.12f, 0), 0.065f, 0.024f, 5, bark, 0f, 0.8f);
        }
        Crown(b, s, lobes, 122, 0.38f, dark, light, 0.6f);
    }

    // An olive: a short twisted trunk of two stems, a silver crown
    private static void Olive(MeshBuilder b, int s, Color dark, Color light)
    {
        var bark = Rgb(136, 122, 106);
        for (int k = 0; k < 2; k++)
        {
            float w = k == 0 ? 1f : -1f;
            Trunk(b, new Vector3[] { new(0.07f * w, -0.05f, 0), new(0.02f * w, 0.35f, 0.10f * w), new(-0.10f * w, 0.72f, 0.02f), new(0.14f * w, 1.08f, -0.12f * w), new(0.42f * w, 1.55f, -0.10f * w) }, 0.17f, 0.07f, bark, 8, k == 0 ? 5 : 0, s);
        }
        Tube(b, new Vector3(0, 0.85f, 0), new Vector3(-0.05f, 1.75f, 0.50f), 0.08f, 0.03f, 5, bark, 0f, 0.7f);
        var lobes = new (Vector3, Vector3)[]
        {
            (new(0.0f, 2.32f, 0.02f), new(0.72f, 0.56f, 0.72f)), (new(0.72f, 1.88f, -0.14f), new(0.60f, 0.50f, 0.58f)), (new(-0.72f, 1.92f, 0.12f), new(0.60f, 0.50f, 0.58f)),
            (new(-0.10f, 1.86f, 0.74f), new(0.56f, 0.46f, 0.54f)), (new(0.16f, 1.80f, -0.74f), new(0.56f, 0.46f, 0.52f))
        };
        Crown(b, s, lobes, 104, 0.33f, dark, light, 0.8f);
    }

    // A small tree in flower, a bent dark stem that forks low, clouds of blossom
    private static void FlowerTree(MeshBuilder b, int s, Color dark, Color light)
    {
        var bark = Rgb(92, 70, 68);
        var fork = new Vector3(0.10f, 1.15f, -0.04f);
        Trunk(b, new Vector3[] { new(0, -0.05f, 0), new(-0.06f, 0.45f, 0.04f), new(0.03f, 0.85f, 0.02f), fork }, 0.125f, 0.095f, bark, 8, 4, s);
        var lobes = new (Vector3, Vector3)[7];
        lobes[0] = (new(0.08f, 3.0f, 0f), new(0.86f, 0.66f, 0.86f));
        for (int i = 0; i < 6; i++)
        {
            float a = (i + 0.4f * Rand(s, i, 1)) * MathF.Tau / 6f, away = 1.02f + 0.30f * Rand(s, i, 2), r = 0.62f + 0.20f * Rand(s, i, 3);
            var m = new Vector3(0.08f + MathF.Cos(a) * away, 2.12f + 0.62f * Rand(s, i, 4), MathF.Sin(a) * away);
            lobes[i + 1] = (m, new Vector3(r, r * 0.72f, r));
            var elbow = Vector3.Lerp(fork, m, 0.5f) + new Vector3(0, 0.10f, 0);
            Tube(b, fork, elbow, 0.065f, 0.042f, 5, bark, 0f, 0.5f); Tube(b, elbow, m, 0.042f, 0.016f, 4, bark, 0.5f, 0.9f);
        }
        Crown(b, s, lobes, 118, 0.36f, dark, light, 1.2f);
    }

    // A palm: a ringed trunk that leans and rights itself, a dozen arching fronds, a few dates
    private static void Palm(MeshBuilder b, int s, Color dark, Color light)
    {
        var bark = Rgb(160, 134, 106); const int rings = 11;
        Vector3 P(float t) => new(0.62f * t * t - 0.10f * t, 3.9f * t - 0.05f, 0.16f * MathF.Sin(t * 2.6f));
        for (int i = 0; i < rings; i++)
        {
            float t0 = i / (float)rings, t1 = (i + 1) / (float)rings, r = 0.135f - 0.045f * t0;
            Tube(b, P(t0), P(t1), r * (i == 0 ? 1.35f : 0.90f), r * 1.06f, 8, i % 2 == 0 ? bark : Mix(bark, Rgb(110, 88, 70), 0.35f), 0.2f, 0.45f);
        }
        var top = P(1f);
        for (int i = 0; i < 15; i++)
        {
            float a = i * 2.39996f, rise = i < 9 ? 0.42f + 0.25f * Rand(s, i, 1) : 0.95f + 0.35f * Rand(s, i, 1), reach = (i < 9 ? 1.85f : 1.35f) * (0.9f + 0.2f * Rand(s, i, 2));
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)); var side = new Vector3(-o.Z, 0, o.X);
            Vector3 F(float t) => top + o * reach * t * (1f - 0.12f * t) + new Vector3(0, rise * t * 1.5f - (rise + 0.95f) * t * t, 0);
            // (a length of the needles' bough, folded along its rib as a frond is)
            const int parts = 4;
            for (int k = 0; k < parts; k++)
            {
                float t0 = k / (float)parts, t1 = (k + 1) / (float)parts, w = 0.46f * (0.55f + 0.45f * MathF.Sin(MathF.PI * MathF.Min(1f, t0 + 0.3f)));
                Vector3 p0 = F(t0), p1 = F(t1), fold = new Vector3(0, -0.42f, 0) * w;
                Color c0 = MeshBuilder.Sway(Mix(dark, light, 0.25f + 0.5f * t0), 0.20f * t0), c1 = MeshBuilder.Sway(Mix(dark, light, 0.25f + 0.6f * t1), 0.20f + 0.35f * t1);
                foreach (float way in new[] { -1f, 1f })
                {
                    var n = Vector3.Normalize(new Vector3(0, 1f, 0) + side * way * 0.35f + o * 0.15f);
                    float mid = 0.5f, edge = way < 0f ? 0.03f : 0.97f;
                    Vector2 T(float u, float v) => Uv(1, 0, u, v);
                    float u0 = 0.05f + 0.90f * t0, u1 = 0.05f + 0.90f * t1;
                    Vector3 e0 = p0 + side * way * w + fold, e1 = p1 + side * way * w * (k == parts - 1 ? 0.6f : 1f) + fold;
                    b.Vertex(p0, T(u0, mid), n, c0); b.Vertex(p1, T(u1, mid), n, c1); b.Vertex(e1, T(u1, edge), n, c1);
                    b.Vertex(p0, T(u0, mid), n, c0); b.Vertex(e1, T(u1, edge), n, c1); b.Vertex(e0, T(u0, edge), n, c0);
                }
            }
        }
        for (int i = 0; i < 7; i++) { float a = i * MathF.Tau / 7f; Stone(b, top + new Vector3(MathF.Cos(a) * 0.15f, -0.12f - 0.05f * (i % 2), MathF.Sin(a) * 0.15f), 0.075f, 0, 71 + i, Rgb(150, 92, 40), Rgb(206, 142, 66), Rgb(222, 164, 86)); }
    }

    // A pine of whorls of boughs, as tall and as broad as told
    private static void PineOf(MeshBuilder b, int s, float height, float spread, float low, Color dark, Color light)
    {
        var bark = Rgb(88, 68, 54); const int lengths = 5, whorls = 15;
        for (int i = 0; i < lengths; i++)
        {
            float t0 = i / (float)lengths, t1 = (i + 1) / (float)lengths;
            Tube(b, new Vector3(0, height * t0 - (i == 0 ? 0.05f : 0f), 0), new Vector3(0, height * t1, 0), 0.135f * (1f - t0 * 0.9f), 0.135f * (1f - t1 * 0.9f), 8, bark, t0 * 2.2f, t1 * 2.2f);
        }
        for (int k = 0; k < whorls; k++)
        {
            float t = k / (whorls - 1f), y = low + (height - low) * MathF.Pow(t, 0.92f) * 0.98f, reach = spread * (MathF.Pow(1f - t, 0.66f) * 0.90f + 0.15f) * (k % 2 == 0 ? 1f : 0.84f);
            int boughs = t > 0.8f ? 4 : 7; float droop = 0.52f - 0.74f * t;
            for (int i = 0; i < boughs; i++)
            {
                float a = (i + Rand(s + k, i, 10) * 0.5f) * MathF.Tau / boughs + k * 0.9f, length = reach * (0.84f + 0.28f * Rand(s + k, i, 11)), half = length * 0.38f, tone = 0.90f + 0.20f * Rand(s + k, i, 13);
                Vector3 o = new(MathF.Cos(a), 0, MathF.Sin(a)), side = new(-o.Z, 0, o.X), root = new(0, y + (Rand(s + k, i, 12) - 0.5f) * 0.16f, 0), tip = root + o * length - new Vector3(0, droop * length, 0);
                var over = Vector3.Normalize(Vector3.Cross(side, Vector3.Normalize(tip - root)));
                Color inner = MeshBuilder.Sway(MeshBuilder.Scale(Mix(dark, light, 0.12f + 0.28f * t), tone), 0.04f + 0.08f * t), outer = MeshBuilder.Sway(MeshBuilder.Scale(Mix(dark, light, 0.66f + 0.34f * t), tone), 0.16f + 0.18f * t);
                Vector3 n0 = Vector3.Normalize(over * 0.8f + o * 0.3f), n1 = Vector3.Normalize(over * 0.6f + o * 0.8f);
                Card(b, 1, root - side * half, tip - side * half, tip + side * half, root + side * half, n0, n1, n1, n0, inner, outer, outer, inner);
                Card(b, 1, root - over * half * 0.62f, tip - over * half * 0.62f, tip + over * half * 0.62f, root + over * half * 0.62f, n0, n1, n1, n0, inner, outer, outer, inner);
            }
        }
        for (int i = 0; i < 3; i++)
        {
            float a = i * MathF.Tau / 3f; var side = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * 0.30f; Vector3 root = new(0, height - 0.55f, 0), tip = new(0, height + 0.20f, 0);
            var c = MeshBuilder.Sway(light, 0.3f); var n = Vector3.Normalize(Vector3.UnitY + Vector3.Normalize(Vector3.Cross(side, Vector3.UnitY)));
            Card(b, 1, root - side, tip - side, tip + side, root + side, n, n, n, n, c, c, c, c);
        }
    }
}
