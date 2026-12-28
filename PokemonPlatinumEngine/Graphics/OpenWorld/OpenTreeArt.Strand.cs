using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

// What lies on the barer grounds (2026-12-28; style guide, "Open world", "Undergrowth"): the sea's leavings on a beach, a
// desert's cacti, dry shrubs, bones and sandstone, a road's pebbles and straw, and what stands in snow with it on its arms
internal static partial class OpenTreeArt
{
    /// <summary>Whether a kind is one of these, and its mesh.</summary>
    private static bool StrandClutter(MeshBuilder b, OpenClutterKind kind, OpenSeasonLook look, Color dark, Color light)
    {
        switch (kind)
        {
            case OpenClutterKind.Driftwood: Driftwood(b, 501); return true;
            case OpenClutterKind.Shells: Shells(b, 521); return true;
            case OpenClutterKind.SeaWrack: SeaWrack(b, 541); return true;
            case OpenClutterKind.Cactus: Cactus(b, 557); return true;
            case OpenClutterKind.BarrelCactus: BarrelCactus(b, 571); return true;
            case OpenClutterKind.DryShrub: DryShrub(b, 587); return true;
            case OpenClutterKind.Bones: Bones(b, 601); return true;
            case OpenClutterKind.SandRocks:
                foreach (var (x, z, r, s) in new[] { (0f, 0f, 0.42f, 21), (0.52f, 0.16f, 0.25f, 22), (-0.30f, 0.44f, 0.17f, 23), (0.20f, -0.42f, 0.12f, 24) })
                    Stone(b, new Vector3(x, r * 0.32f, z), r, 0, s, Rgb(158, 104, 72), Rgb(222, 168, 118), Rgb(238, 198, 148));
                return true;
            case OpenClutterKind.Pebbles:
                for (int i = 0; i < 8; i++)
                {
                    float a = i * 2.4f + Rand(617, i, 1), away = 0.10f + 0.42f * Rand(617, i, 2), r = 0.030f + 0.050f * Rand(617, i, 3) * Rand(617, i, 4) * 2f, tone = Rand(617, i, 5);
                    Stone(b, new Vector3(MathF.Cos(a) * away, r * 0.35f, MathF.Sin(a) * away), r, 0, 31 + i, Mix(Rgb(110, 102, 96), Rgb(142, 118, 94), tone), Mix(Rgb(176, 170, 162), Rgb(204, 182, 150), tone), Mix(Rgb(196, 190, 180), Rgb(220, 202, 170), tone));
                }
                return true;
            case OpenClutterKind.DryTuft:
                for (int i = 0; i < 13; i++)
                {
                    float a = i * 2.4f, h = 0.16f + 0.20f * Rand(631, i, 1);
                    var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
                    bool green = i % 3 == 0;
                    Blade(b, o * 0.05f, o * (0.10f + 0.16f * Rand(631, i, 2)) + new Vector3(0, h, 0), new Vector3(-o.Z, 0, o.X) * 0.012f,
                        green ? Rgb(108, 128, 66) : Rgb(146, 124, 78), green ? Rgb(166, 184, 98) : Rgb(222, 200, 138), 0.5f);
                }
                return true;
            case OpenClutterKind.BerryBush: Shrub(b, 643, Rgb(44, 70, 56), Rgb(206, 220, 226), Rgb(206, 42, 52)); return true;
            case OpenClutterKind.FirSapling: FirSapling(b, 659); return true;
            case OpenClutterKind.TallFlowers: TallFlowers(b, 673, look, dark, light); return true;
            case OpenClutterKind.Stump: Stump(b, 691, Mix(dark, light, 0.5f)); return true;
            default: return false;
        }
    }

    // A bent round rod through points, smooth round its side, its colour from foot to tip; ribbed, every other line of it is
    // drawn in and shaded. Its far end is closed to a point
    private static void Rod(MeshBuilder b, Vector3[] at, float[] r, int sides, Func<float, Color> colour, float ribs = 0f, float crown = 0f)
    {
        Vector3 along = Vector3.Normalize(at[1] - at[0]), x = Vector3.Normalize(Vector3.Cross(along, MathF.Abs(along.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY));
        var ring = new Vector3[at.Length, sides]; var way = new Vector3[at.Length, sides];
        for (int i = 0; i < at.Length; i++)
        {
            along = Vector3.Normalize(at[Math.Min(i + 1, at.Length - 1)] - at[Math.Max(i - 1, 0)]);
            x = Vector3.Normalize(x - along * Vector3.Dot(x, along));
            var z = Vector3.Cross(along, x);
            for (int k = 0; k < sides; k++)
            {
                float a = k * MathF.Tau / sides;
                way[i, k] = x * MathF.Cos(a) + z * MathF.Sin(a);
                ring[i, k] = at[i] + way[i, k] * r[i] * (k % 2 == 1 ? 1f - ribs : 1f);
            }
        }
        Color At(int i, int k) { var c = colour(i / (float)(at.Length - 1)); return ribs > 0f && k % 2 == 1 ? Mix(c, Rgb(24, 44, 34), 0.34f) : c; }
        for (int i = 0; i + 1 < at.Length; i++)
            for (int k = 0; k < sides; k++)
            {
                int n = (k + 1) % sides;
                Color c0 = At(i, k), c1 = At(i, n), c2 = At(i + 1, n), c3 = At(i + 1, k);
                b.Tri(ring[i, k], ring[i, n], ring[i + 1, n], Plain, Plain, Plain, way[i, k], way[i, n], way[i + 1, n], c0, c1, c2);
                b.Tri(ring[i, k], ring[i + 1, n], ring[i + 1, k], Plain, Plain, Plain, way[i, k], way[i + 1, n], way[i + 1, k], c0, c2, c3);
            }
        int last = at.Length - 1;
        var tip = at[last] + along * (crown > 0f ? crown : r[last] * 0.6f);
        for (int k = 0; k < sides; k++)
        {
            int n = (k + 1) % sides;
            b.Tri(ring[last, k], ring[last, n], tip, Plain, Plain, Plain, Vector3.Normalize(way[last, k] + along * 0.4f), Vector3.Normalize(way[last, n] + along * 0.4f), along, At(last, k), At(last, n), colour(1f));
        }
    }

    private static Vector3[] Curve(Vector3 a, Vector3 b, Vector3 c, int n)
    {
        var p = new Vector3[n];
        for (int i = 0; i < n; i++) { float t = i / (n - 1f); p[i] = a * ((1 - t) * (1 - t)) + b * (2 * t * (1 - t)) + c * (t * t); }
        return p;
    }

    // A trunk the sea has bleached, bent, with the stubs of two boughs
    private static void Driftwood(MeshBuilder b, int s)
    {
        Color grey = Rgb(168, 154, 138), pale = Rgb(224, 212, 192);
        Rod(b, Curve(new(-1.05f, 0.10f, 0.06f), new(0.05f, 0.12f, -0.26f), new(1.0f, 0.30f, 0.10f), 7), new[] { 0.10f, 0.135f, 0.13f, 0.115f, 0.095f, 0.07f, 0.045f }, 7, t => Mix(grey, pale, 0.35f + 0.5f * MathF.Abs(MathF.Sin(t * 9f))));
        Rod(b, Curve(new(-0.35f, 0.16f, -0.06f), new(-0.42f, 0.42f, -0.22f), new(-0.62f, 0.56f, -0.30f), 4), new[] { 0.06f, 0.05f, 0.035f, 0.02f }, 5, t => Mix(grey, pale, 0.4f + 0.5f * t));
        Rod(b, Curve(new(0.30f, 0.15f, -0.06f), new(0.46f, 0.22f, 0.18f), new(0.52f, 0.20f, 0.46f), 4), new[] { 0.05f, 0.04f, 0.03f, 0.018f }, 5, t => Mix(grey, pale, 0.5f + 0.4f * t));
    }

    // Scallops, a starfish and a whelk where the tide left them
    private static void Shells(MeshBuilder b, int s)
    {
        for (int i = 0; i < 4; i++)
        {
            float a = i * 1.9f + Rand(s, i, 1), away = 0.16f + 0.32f * Rand(s, i, 2), size = 0.060f + 0.045f * Rand(s, i, 3), turn = Rand(s, i, 4) * MathF.Tau;
            var at = new Vector3(MathF.Cos(a) * away, 0.022f, MathF.Sin(a) * away);
            Color rim = i % 3 == 0 ? Rgb(248, 176, 160) : i % 3 == 1 ? Rgb(252, 236, 214) : Rgb(236, 190, 122), root = Mix(rim, Rgb(150, 90, 86), 0.35f);
            var up = new Vector3(0, 1, 0);
            // A fan of ribs from its hinge, vaulted over the sand
            const int ribs = 9;
            Vector3 Edge(int k) { float e = turn + (k / (float)ribs - 0.5f) * 2.5f; return at + new Vector3(MathF.Cos(e), 0f, MathF.Sin(e)) * size * (1.6f + (k % 2 == 0 ? 0.10f : 0f)) - up * 0.012f; }
            Vector3 Mid(int k) { float e = turn + (k / (float)ribs - 0.5f) * 2.3f; return at + new Vector3(MathF.Cos(e), 0f, MathF.Sin(e)) * size * 0.85f + up * (size * (k % 2 == 0 ? 0.62f : 0.46f)); }
            for (int k = 0; k < ribs; k++)
            {
                Vector3 m0 = Mid(k), m1 = Mid(k + 1), e0 = Edge(k), e1 = Edge(k + 1);
                var n = Vector3.Normalize(Vector3.Cross(m1 - at, m0 - at)); if (n.Y < 0) n = -n;
                Color c = k % 2 == 0 ? rim : Mix(rim, root, 0.45f);
                Plate(b, at, m0, m1, n, root, c, c); Plate(b, m0, e0, e1, n, c, c, c); Plate(b, m0, e1, m1, n, c, c, c);
            }
        }
        // The starfish: five arms, each a ridge
        var star = new Vector3(-0.30f, 0.018f, 0.26f);
        for (int k = 0; k < 5; k++)
        {
            float a = k * MathF.Tau / 5f + 0.3f;
            Vector3 o = new(MathF.Cos(a), 0, MathF.Sin(a)), side = new(-o.Z, 0, o.X), tip = star + o * 0.16f, l = star + o * 0.045f + side * 0.040f, r = star + o * 0.045f - side * 0.040f, top = star + new Vector3(0, 0.042f, 0);
            Color c = Rgb(238, 118, 72), d = Rgb(206, 84, 56);
            Plate(b, top, l, tip, Vector3.Normalize(side + Vector3.UnitY * 1.4f), Rgb(250, 160, 104), c, d); Plate(b, top, tip, r, Vector3.Normalize(-side + Vector3.UnitY * 1.4f), Rgb(250, 160, 104), d, c);
        }
    }

    // A strand of weed the tide laid down, ribbons lying over one another, a few bladders in it
    private static void SeaWrack(MeshBuilder b, int s)
    {
        for (int i = 0; i < 16; i++)
        {
            float x = (i / 15f - 0.5f) * 1.7f, a = (Rand(s, i, 1) - 0.5f) * 2.2f, len = 0.18f + 0.22f * Rand(s, i, 2);
            var foot = new Vector3(x, 0.012f, 0.16f * MathF.Sin(x * 3f) + 0.10f * (Rand(s, i, 3) - 0.5f));
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * (Rand(s, i, 4) < 0.5f ? 1f : -1f);
            var side = new Vector3(-o.Z, 0, o.X) * (0.016f + 0.014f * Rand(s, i, 5));
            Color wet = i % 3 == 0 ? Rgb(94, 104, 48) : Rgb(66, 62, 38), edge = i % 3 == 0 ? Rgb(150, 156, 74) : Rgb(112, 98, 56);
            Vector3 m = foot + o * len * 0.5f + new Vector3(0, 0.022f + 0.016f * Rand(s, i, 6), 0), e = foot + o * len + new Vector3(0, 0.004f, 0);
            Plate(b, foot - side, foot + side, m + side, Vector3.UnitY, wet, wet, edge); Plate(b, foot - side, m + side, m - side, Vector3.UnitY, wet, edge, edge); Plate(b, m - side, m + side, e, Vector3.UnitY, edge, edge, wet);
            if (i % 4 == 1) Stone(b, m + new Vector3(0, 0.012f, 0), 0.028f, 0, 41 + i, Rgb(86, 92, 40), Rgb(156, 160, 78), Rgb(178, 180, 96));
        }
    }

    // A great ribbed cactus with two arms, a flower or two on its crowns
    private static void Cactus(MeshBuilder b, int s)
    {
        Color foot = Rgb(88, 126, 80), top = Rgb(150, 192, 112);
        Color C(float t) => Mix(foot, top, t);
        Rod(b, new Vector3[] { new(0, -0.05f, 0), new(0, 0.35f, 0), new(0.01f, 0.8f, 0), new(0.015f, 1.2f, 0.01f), new(0.01f, 1.5f, 0.01f), new(0.01f, 1.62f, 0.01f) }, new[] { 0.15f, 0.175f, 0.18f, 0.17f, 0.135f, 0.075f }, 16, C, 0.17f, 0.03f);
        Rod(b, new Vector3[] { new(0.14f, 0.62f, 0), new(0.32f, 0.63f, 0.02f), new(0.42f, 0.74f, 0.03f), new(0.44f, 0.95f, 0.03f), new(0.44f, 1.13f, 0.03f), new(0.44f, 1.20f, 0.03f) }, new[] { 0.085f, 0.095f, 0.10f, 0.10f, 0.08f, 0.045f }, 12, t => C(0.35f + 0.6f * t), 0.17f, 0.02f);
        Rod(b, new Vector3[] { new(-0.13f, 0.82f, 0.01f), new(-0.28f, 0.83f, -0.03f), new(-0.35f, 0.92f, -0.05f), new(-0.36f, 1.08f, -0.05f), new(-0.36f, 1.18f, -0.05f), new(-0.36f, 1.23f, -0.05f) }, new[] { 0.07f, 0.08f, 0.085f, 0.082f, 0.065f, 0.035f }, 12, t => C(0.4f + 0.55f * t), 0.17f, 0.02f);
        foreach (var (at, size) in new[] { (new Vector3(0.01f, 1.64f, 0.01f), 0.075f), (new Vector3(0.44f, 1.21f, 0.03f), 0.055f), (new Vector3(0.09f, 1.56f, 0.06f), 0.05f) }) Blossom(b, at, size, Rgb(250, 238, 214), Rgb(252, 206, 84));
        Spines(b, s, 34, (i, a) => (new Vector3(MathF.Cos(a) * 0.18f, 0.15f + 1.25f * Rand(s, i, 9), MathF.Sin(a) * 0.18f), new Vector3(MathF.Cos(a), 0.25f, MathF.Sin(a))));
    }

    private static void BarrelCactus(MeshBuilder b, int s)
    {
        Rod(b, new Vector3[] { new(0, -0.03f, 0), new(0, 0.08f, 0), new(0, 0.20f, 0), new(0, 0.32f, 0), new(0, 0.41f, 0), new(0, 0.45f, 0) }, new[] { 0.17f, 0.235f, 0.26f, 0.235f, 0.15f, 0.07f }, 20, t => Mix(Rgb(94, 134, 84), Rgb(162, 200, 112), t), 0.15f, 0.01f);
        for (int i = 0; i < 5; i++) { float a = i * MathF.Tau / 5f; Blossom(b, new Vector3(MathF.Cos(a) * 0.09f, 0.44f, MathF.Sin(a) * 0.09f), 0.055f, Rgb(244, 104, 142), Rgb(252, 214, 110)); }
        Spines(b, s, 40, (i, a) => { float h = Rand(s, i, 9), r = 0.265f * MathF.Sin(MathF.PI * (0.18f + 0.66f * h)); return (new Vector3(MathF.Cos(a) * r, 0.05f + 0.36f * h, MathF.Sin(a) * r), Vector3.Normalize(new Vector3(MathF.Cos(a), 1.4f * (h - 0.35f), MathF.Sin(a)))); });
    }

    private static void Spines(MeshBuilder b, int s, int count, Func<int, float, (Vector3 At, Vector3 Way)> where)
    {
        for (int i = 0; i < count; i++)
        {
            var (at, way) = where(i, i * 2.39996f);
            var side = Vector3.Normalize(Vector3.Cross(way, Vector3.UnitY)) * 0.006f;
            Plate(b, at - side, at + side, at + way * 0.065f + new Vector3(0, 0.01f, 0), Vector3.UnitY, Rgb(236, 224, 176), Rgb(236, 224, 176), Rgb(250, 244, 214));
        }
    }

    private static void Blossom(MeshBuilder b, Vector3 at, float size, Color petal, Color heart)
    {
        for (int k = 0; k < 8; k++)
        {
            float a = k * MathF.Tau / 8f, w = 0.42f;
            Vector3 tip = at + new Vector3(MathF.Cos(a), 0.55f, MathF.Sin(a)) * size, l = at + new Vector3(MathF.Cos(a - w), 0.42f, MathF.Sin(a - w)) * size * 0.62f, r = at + new Vector3(MathF.Cos(a + w), 0.42f, MathF.Sin(a + w)) * size * 0.62f;
            Plate(b, at, l, tip, Vector3.UnitY, heart, petal, petal); Plate(b, at, tip, r, Vector3.UnitY, heart, petal, petal);
        }
    }

    // Bare forked twigs from one foot, a few leaves the sun has left
    private static void DryShrub(MeshBuilder b, int s)
    {
        for (int i = 0; i < 9; i++)
        {
            float a = i * 2.4f + Rand(s, i, 1), lean = 0.35f + 0.45f * Rand(s, i, 2), h = 0.42f + 0.34f * Rand(s, i, 3);
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
            Vector3 fork = o * lean * 0.45f + new Vector3(0, h * 0.55f, 0);
            Color bark = Rgb(118, 92, 66), tip = Rgb(186, 156, 112);
            Rod(b, new[] { o * 0.02f, fork * 0.6f + o * 0.02f, fork }, new[] { 0.018f, 0.014f, 0.010f }, 3, t => Mix(bark, tip, t * 0.5f));
            for (int k = 0; k < 3; k++)
            {
                float turn = (k - 1) * 0.7f + 0.3f * (Rand(s, i * 5 + k, 4) - 0.5f);
                var way = new Vector3(MathF.Cos(a + turn), 1.1f + 0.5f * Rand(s, i * 5 + k, 5), MathF.Sin(a + turn)) * (0.20f + 0.08f * Rand(s, i * 5 + k, 6));
                Blade(b, fork, fork + way, new Vector3(-MathF.Sin(a + turn), 0, MathF.Cos(a + turn)) * 0.007f, bark, tip, 0.05f);
                if (k == 1) continue;
                var leaf = fork + way * 0.8f; var side = new Vector3(-MathF.Sin(a), 0.3f, MathF.Cos(a)) * 0.030f;
                Plate(b, leaf - side, leaf + side, leaf + way * 0.35f, Vector3.UnitY, Rgb(150, 144, 92), Rgb(172, 164, 104), Rgb(196, 184, 124));
            }
        }
    }

    // The ribs of something great that lay down here long ago, half under the sand
    private static void Bones(MeshBuilder b, int s)
    {
        Color old = Rgb(196, 180, 150), bone = Rgb(246, 238, 218);
        Rod(b, Curve(new(-1.15f, 0.02f, 0f), new(0f, 0.16f, 0.03f), new(1.2f, -0.02f, 0f), 9), new[] { 0.05f, 0.075f, 0.085f, 0.09f, 0.09f, 0.085f, 0.075f, 0.06f, 0.04f }, 6, t => Mix(old, bone, 0.55f + 0.35f * MathF.Sin(t * 50f)));
        for (int i = 0; i < 6; i++)
        {
            float x = -0.75f + i * 0.30f, h = 0.95f - 0.13f * MathF.Abs(i - 2.4f), wide = 0.46f - 0.03f * MathF.Abs(i - 2.4f);
            foreach (float side in new[] { -1f, 1f })
            {
                if (i == 4 && side > 0f) continue;                      // (one has broken off)
                Rod(b, new Vector3[] { new(x, 0.08f, side * 0.05f), new(x + 0.02f, h * 0.42f, side * wide * 0.85f), new(x + 0.05f, h * 0.80f, side * wide), new(x + 0.09f, h, side * wide * 0.70f), new(x + 0.12f, h * 1.02f, side * wide * 0.34f) },
                    new[] { 0.045f, 0.042f, 0.036f, 0.028f, 0.016f }, 5, t => Mix(old, bone, 0.35f + 0.6f * t));
            }
        }
    }

    // A fir no taller than a child, its arms weighed down with snow
    private static void FirSapling(MeshBuilder b, int s)
    {
        Rod(b, new Vector3[] { new(0, -0.03f, 0), new(0, 0.6f, 0), new(0, 1.18f, 0) }, new[] { 0.040f, 0.026f, 0.010f }, 5, _ => Rgb(96, 74, 60));
        Color green = Rgb(38, 82, 66), snow = Rgb(238, 244, 252);
        for (int tier = 0; tier < 6; tier++)
        {
            float y = 0.20f + tier * 0.175f, r = 0.50f * (1f - tier / 6.6f);
            int arms = 10 - tier;
            for (int i = 0; i < arms; i++)
            {
                float a = (i + 0.5f * (tier % 2) + 0.35f * Rand(s, tier * 13 + i, 1)) * MathF.Tau / arms, w = MathF.PI / arms * 1.25f, reach = r * (0.88f + 0.24f * Rand(s, tier * 13 + i, 2));
                Vector3 top = new(0, y + 0.17f, 0), tip = new(MathF.Cos(a) * reach, y - 0.06f, MathF.Sin(a) * reach);
                Vector3 l = new(MathF.Cos(a - w) * reach * 0.62f, y + 0.02f, MathF.Sin(a - w) * reach * 0.62f), m = new(MathF.Cos(a) * reach * 0.55f, y + 0.085f, MathF.Sin(a) * reach * 0.55f), e = new(MathF.Cos(a + w) * reach * 0.62f, y + 0.02f, MathF.Sin(a + w) * reach * 0.62f);
                var n = Vector3.Normalize(new Vector3(MathF.Cos(a), 1.1f, MathF.Sin(a)));
                Plate(b, top, l, m, n, green, green, snow); Plate(b, top, m, e, n, green, snow, green); Plate(b, m, l, tip, n, snow, green, Mix(green, snow, 0.35f)); Plate(b, m, tip, e, n, snow, Mix(green, snow, 0.35f), green);
            }
        }
        Stone(b, new Vector3(0, 1.22f, 0), 0.055f, 0, 51, Rgb(206, 218, 234), Rgb(236, 242, 250), Rgb(250, 252, 255));
    }

    // Spires of flowers over a rosette of leaves, violet, rose and white; out of season their leaves alone
    private static void TallFlowers(MeshBuilder b, int s, OpenSeasonLook look, Color dark, Color light)
    {
        for (int i = 0; i < 12; i++)
        {
            float a = i * 2.4f; var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
            Blade(b, o * 0.04f, o * (0.24f + 0.08f * Rand(s, i, 1)) + new Vector3(0, 0.20f + 0.10f * Rand(s, i, 2), 0), new Vector3(-o.Z, 0, o.X) * 0.026f, dark, light, 0.25f);
        }
        if (!look.Flowers) return;
        Color[] tones = { Rgb(142, 106, 214), Rgb(236, 132, 186), Rgb(250, 244, 250), Rgb(112, 132, 226), Rgb(206, 110, 206) };
        for (int i = 0; i < 6; i++)
        {
            float a = i * 1.31f + Rand(s, i, 3), away = i == 0 ? 0f : 0.10f + 0.13f * Rand(s, i, 4), h = 0.62f + 0.32f * Rand(s, i, 5);
            var foot = new Vector3(MathF.Cos(a) * away, 0, MathF.Sin(a) * away); var top = foot * 1.6f + new Vector3(0, h, 0);
            Tube(b, foot, top, 0.012f, 0.007f, 3, MeshBuilder.Sway(Mix(dark, light, 0.6f), 0.12f), 0f, 0.2f);
            var tone = tones[i % tones.Length];
            for (int k = 0; k < 14; k++)
            {
                float t = k / 13f, y = h * (0.40f + 0.60f * t), size = 0.050f * (1.05f - 0.70f * t), turn = k * 2.39996f;
                var at = Vector3.Lerp(foot, top, y / h); var way = new Vector3(MathF.Cos(turn), 0.25f, MathF.Sin(turn));
                var side = new Vector3(-way.Z, 0, way.X) * size * 0.55f; var n = Vector3.Normalize(way + Vector3.UnitY * 0.5f);
                Color c = MeshBuilder.Sway(Mix(tone, Rgb(255, 255, 255), 0.10f + 0.28f * (k % 3) / 2f), 0.16f + 0.14f * t), d = MeshBuilder.Sway(Mix(tone, Rgb(70, 40, 110), 0.25f), 0.16f + 0.14f * t);
                Plate(b, at, at + way * size + side, at + way * size - side, n, d, c, c);
                Plate(b, at + way * size - side, at + way * size + side, at + way * size * 1.25f + new Vector3(0, size * 0.75f, 0), n, c, c, c);
            }
        }
    }

    // A tree that was felled: its bark, its rings, roots into the ground, moss and two caps
    private static void Stump(MeshBuilder b, int s, Color moss)
    {
        Color bark = Rgb(112, 86, 66);
        Tube(b, new Vector3(0, -0.05f, 0), new Vector3(0.01f, 0.36f, 0), 0.30f, 0.235f, 11, bark, 0f, 0.9f);
        const int sides = 11;
        for (int r = 0; r < 4; r++)
            for (int k = 0; k < sides; k++)
            {
                float a0 = k * MathF.Tau / sides, a1 = (k + 1) * MathF.Tau / sides, i0 = 0.235f * r / 4f, i1 = 0.235f * (r + 1) / 4f;
                Vector3 P(float a, float d) => new(0.01f + MathF.Cos(a) * d, 0.362f, MathF.Sin(a) * d);
                Color c = r % 2 == 0 ? Rgb(228, 194, 144) : Rgb(206, 166, 116); if (r == 3) c = Rgb(170, 128, 90);
                Plate(b, P(a0, i0), P(a0, i1), P(a1, i1), Vector3.UnitY, c, c, c); if (r > 0) Plate(b, P(a0, i0), P(a1, i1), P(a1, i0), Vector3.UnitY, c, c, c);
            }
        for (int i = 0; i < 5; i++)
        {
            float a = i * MathF.Tau / 5f + 0.4f * Rand(s, i, 1); var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
            Rod(b, new[] { o * 0.20f + new Vector3(0, 0.14f, 0), o * 0.34f + new Vector3(0, 0.05f, 0), o * 0.52f - new Vector3(0, 0.03f, 0) }, new[] { 0.075f, 0.055f, 0.02f }, 5, t => Mix(bark, Rgb(86, 66, 52), t));
            var at = o * 0.225f + new Vector3(0, 0.33f, 0); float r = 0.07f + 0.04f * Rand(s, i, 2); var c = Mix(moss, Rgb(170, 200, 90), 0.4f * Rand(s, i, 3));
            Stone(b, at, r, 0, 61 + i, Mix(c, Rgb(40, 60, 30), 0.3f), c, Mix(c, Rgb(210, 230, 130), 0.25f));
        }
    }
}
