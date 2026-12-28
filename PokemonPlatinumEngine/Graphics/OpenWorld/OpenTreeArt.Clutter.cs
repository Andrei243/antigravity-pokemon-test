using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

// What is strewn over the land between the trees (style guide, "Open world", "Undergrowth"): a mesh a kind, on the
// trees' own sheet (leaves, needles, bark, plain white), standing at the origin
internal static partial class OpenTreeArt
{
    /// <summary>A kind of undergrowth's mesh, in the season's greens.</summary>
    public static MeshBuilder Clutter(OpenClutterKind kind, OpenSeasonLook look)
    {
        var b = new MeshBuilder();
        if (CaveClutter(b, kind)) return b;
        var dark = Mix(look.BroadDark.A, look.BroadLight.A, 0.38f); var light = Mix(look.BroadLight.B, Rgb(206, 230, 120), 0.18f);
        if (StrandClutter(b, kind, look, dark, light)) return b;
        switch (kind)
        {
            case OpenClutterKind.Bush: Shrub(b, 61, dark, light, null); break;
            case OpenClutterKind.FlowerBush: Shrub(b, 73, dark, light, look.Flowers ? Rgb(246, 160, 196) : null); break;
            case OpenClutterKind.GorseBush: Shrub(b, 87, Mix(dark, Rgb(70, 88, 40), 0.5f), Mix(light, Rgb(150, 160, 70), 0.5f), look.Flowers ? Rgb(255, 214, 74) : null); break;
            case OpenClutterKind.SnowBush: Shrub(b, 99, Rgb(40, 74, 62), Rgb(232, 240, 250), null); break;
            case OpenClutterKind.Fern: Fern(b, 113, dark, Mix(light, Rgb(150, 206, 96), 0.4f)); break;
            case OpenClutterKind.Stones: foreach (var (x, z, r, s) in new[] { (0f, 0f, 0.26f, 3), (0.34f, 0.12f, 0.15f, 4), (-0.16f, 0.3f, 0.11f, 5) }) Stone(b, new Vector3(x, r * 0.35f, z), r, 0, s, Rgb(128, 122, 114), Rgb(190, 184, 172), Mix(dark, light, 0.4f)); break;
            case OpenClutterKind.SnowStones: foreach (var (x, z, r, s) in new[] { (0f, 0f, 0.32f, 6), (0.4f, 0.1f, 0.18f, 7) }) Stone(b, new Vector3(x, r * 0.35f, z), r, 0, s, Rgb(112, 118, 134), Rgb(236, 242, 252), Rgb(240, 246, 255)); break;
            case OpenClutterKind.Ivy: Ivy(b, 131, dark, light); break;
            case OpenClutterKind.Reeds: Reeds(b, 149); break;
            case OpenClutterKind.Mushrooms: Mushrooms(b, 163); break;
            case OpenClutterKind.Log: Log(b, 177, Mix(dark, light, 0.5f)); break;
            case OpenClutterKind.Agave: Agave(b, 191); break;
            default: DuneGrass(b, 211); break;
        }
        return b;
    }

    /// <summary>The balloons' envelopes: how many sets of stripes there are.</summary>
    public const int Balloons = 4;

    /// <summary>A hot-air balloon of a set of stripes, its basket's floor at the origin, some 17 m tall.</summary>
    public static MeshBuilder Balloon(int stripes)
    {
        var b = new MeshBuilder();
        Color[] set = stripes switch
        {
            0 => new[] { Rgb(226, 66, 58), Rgb(250, 244, 230) },
            1 => new[] { Rgb(50, 116, 196), Rgb(250, 208, 78) },
            2 => new[] { Rgb(248, 150, 52), Rgb(250, 238, 206), Rgb(196, 62, 84) },
            _ => new[] { Rgb(64, 158, 120), Rgb(246, 240, 220), Rgb(120, 82, 168) }
        };
        const int gores = 18, rings = 12;
        Vector3 P(int g, int r)
        {
            // From the mouth (0) over the shoulder to the crown: a pear
            float t = r / (float)rings, a = g * MathF.Tau / gores, w = MathF.Sin(MathF.PI * MathF.Pow(t, 0.80f)) * 5.6f * (0.72f + 0.28f * t) + 0.75f * (1f - t);
            return new Vector3(MathF.Cos(a) * w, 4.2f + 12.6f * MathF.Pow(t, 0.92f), MathF.Sin(a) * w);
        }
        var middle = new Vector3(0, 11.5f, 0);
        for (int g = 0; g < gores; g++)
            for (int r = 0; r < rings; r++)
            {
                var c = r == 7 ? set[(g / 1 + 1) % set.Length] : set[g % set.Length];
                Vector3 p0 = P(g, r), p1 = P(g + 1, r), p2 = P(g + 1, r + 1), p3 = P(g, r + 1);
                Vector3 N(Vector3 p) => Vector3.Normalize(p - middle);
                b.Tri(p0, p1, p2, Plain, Plain, Plain, N(p0), N(p1), N(p2), c, c, c); b.Tri(p0, p2, p3, Plain, Plain, Plain, N(p0), N(p2), N(p3), c, c, c);
            }
        // The basket and its ropes
        var wicker = Rgb(166, 118, 74);
        for (int i = 0; i < 4; i++)
        {
            float a = i * MathF.PI / 2f + MathF.PI / 4f, e = a + MathF.PI / 2f;
            Vector3 q0 = new(MathF.Cos(a) * 1.1f, 0, MathF.Sin(a) * 1.1f), q1 = new(MathF.Cos(e) * 1.1f, 0, MathF.Sin(e) * 1.1f), up = new(0, 1.25f, 0), n = Vector3.Normalize(q0 + q1);
            Plate(b, q0, q1, q1 + up, n, wicker, wicker, Rgb(206, 158, 104)); Plate(b, q0, q1 + up, q0 + up, n, wicker, Rgb(206, 158, 104), Rgb(206, 158, 104));
            Tube(b, q0 + up, new Vector3(q0.X * 0.85f, 4.3f, q0.Z * 0.85f), 0.035f, 0.035f, 3, Rgb(110, 90, 76), 0, 0.2f);
        }
        return b;
    }

    private static readonly Vector2 Plain = Uv(1, 1, 0.5f, 0.5f);

    private static void Plate(MeshBuilder b, Vector3 a, Vector3 c, Vector3 d, Vector3 n, Color ca, Color cc, Color cd) =>
        b.Tri(a, c, d, Plain, Plain, Plain, n, n, n, ca, cc, cd);

    // A shrub's three lobes, a large one and two that lean out of it, and how many of its cards each has
    private static readonly (Vector3 Middle, Vector3 Radii, int Cards)[] lobes =
    {
        (new(0f, 0.37f, 0f), new(0.50f, 0.45f, 0.46f), 19), (new(0.40f, 0.24f, 0.13f), new(0.33f, 0.29f, 0.31f), 8), (new(-0.36f, 0.22f, -0.17f), new(0.31f, 0.27f, 0.30f), 8)
    };

    // A shrub of leaf cards in three lobes, darker within, closed round its foot by a skirt of them (strewn by chance alone
    // some sides had none, and the lawn was seen through the bush); a blossom's colour strews it with flowers
    private static void Shrub(MeshBuilder b, int s, Color dark, Color light, Color? blossom)
    {
        var middle = new Vector3(0, 0.36f, 0);
        const int skirt = 10;
        for (int i = 0; i < 35 + skirt; i++)
        {
            int l = i < 19 ? 0 : i < 27 ? 1 : 2;
            var lobe = lobes[l];
            float y = 0.95f - 1.25f * Rand(s, i, 1), ring = MathF.Sqrt(MathF.Max(0f, 1f - y * y)), a = i * 2.4f + Rand(s, i, 2);
            var way = new Vector3(ring * MathF.Cos(a), y, ring * MathF.Sin(a));
            var at = lobe.Middle + way * lobe.Radii * (0.62f + 0.38f * Rand(s, i, 3));
            float size = (l == 0 ? 0.24f : 0.19f) + 0.10f * Rand(s, i, 4);
            if (i >= 35)
            {
                a = (i - 35 + 0.35f * Rand(s, i, 2)) * MathF.Tau / skirt;
                way = Vector3.Normalize(new Vector3(MathF.Cos(a), -0.12f, MathF.Sin(a)));
                at = new Vector3(MathF.Cos(a) * 0.46f, 0.15f, MathF.Sin(a) * 0.38f);
                size = 0.21f + 0.05f * Rand(s, i, 4);
            }
            var facing = Vector3.Normalize(way + new Vector3(Rand(s, i, 5) - 0.5f, Rand(s, i, 6) - 0.2f, Rand(s, i, 7) - 0.5f));
            var across = Vector3.Normalize(Vector3.Cross(facing, MathF.Abs(facing.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY)) * size;
            var up = Vector3.Normalize(Vector3.Cross(across, facing)) * size;
            Color At(Vector3 p) => MeshBuilder.Sway(Mix(dark, light, (p.Y - 0.02f) / 0.78f + 0.16f * Rand(s, i, 8)), 0.06f + 0.10f * MathF.Max(0f, p.Y));
            Vector3 N(Vector3 p) => Vector3.Normalize(p - middle + new Vector3(0, 0.25f, 0));
            Vector3 p0 = at - across - up, p1 = at + across - up, p2 = at + across + up, p3 = at - across + up;
            Card(b, 0, p0, p1, p2, p3, N(p0), N(p1), N(p2), N(p3), At(p0), At(p1), At(p2), At(p3));
        }
        if (blossom is not { } petal) return;
        for (int i = 0; i < 22; i++)
        {
            float y = 0.95f - 0.95f * Rand(s, i, 21), ring = MathF.Sqrt(MathF.Max(0f, 1f - y * y)), a = i * 2.4f + Rand(s, i, 22);
            var way = new Vector3(ring * MathF.Cos(a), y, ring * MathF.Sin(a));
            var lobe = lobes[i % 4 % 3];
            var at = lobe.Middle + way * lobe.Radii * 1.18f;
            var x = Vector3.Normalize(Vector3.Cross(way, new Vector3(0.1f, 1f, 0.2f))) * 0.036f; var z = Vector3.Normalize(Vector3.Cross(x, way)) * 0.036f;
            var c = MeshBuilder.Sway(Mix(petal, Rgb(255, 255, 255), 0.35f * Rand(s, i, 23)), 0.14f);
            Plate(b, at - x, at + z, at + x, way, c, c, c); Plate(b, at - x, at + x, at - z, way, c, c, c);
        }
    }

    // Fronds arching out from one foot
    private static void Fern(MeshBuilder b, int s, Color dark, Color light)
    {
        for (int i = 0; i < 9; i++)
        {
            float a = (i + Rand(s, i, 1) * 0.6f) * MathF.Tau / 9f, len = 0.52f + 0.22f * Rand(s, i, 2);
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)); var w = new Vector3(-o.Z, 0, o.X);
            Vector3 P(float t) => o * len * t + new Vector3(0, 0.62f * t * (1.35f - t) , 0);
            for (int k = 0; k < 3; k++)
            {
                float t0 = k / 3f, t1 = (k + 1) / 3f, w0 = 0.15f * (1f - t0 * 0.55f), w1 = k == 2 ? 0.02f : 0.15f * (1f - t1 * 0.55f);
                Vector3 p0 = P(t0), p1 = P(t1);
                var n = Vector3.Normalize(new Vector3(0, 1, 0) + o * 0.2f);
                Color c0 = MeshBuilder.Sway(Mix(dark, light, t0), 0.3f * t0), c1 = MeshBuilder.Sway(Mix(dark, light, t1), 0.3f * t1);
                Card(b, 1, p0 - w * w0, p0 + w * w0, p1 + w * w1, p1 - w * w1, n, n, n, n, c0, c0, c1, c1);
            }
        }
    }

    // A stone: an icosahedron pushed about, cut flat face by face, its top grown over
    private static void Stone(MeshBuilder b, Vector3 at, float r, int cuts, int s, Color dark, Color light, Color top)
    {
        const float g = 1.618034f;
        var v = new[] { new Vector3(-1, g, 0), new(1, g, 0), new(-1, -g, 0), new(1, -g, 0), new(0, -1, g), new(0, 1, g), new(0, -1, -g), new(0, 1, -g), new(g, 0, -1), new(g, 0, 1), new(-g, 0, -1), new(-g, 0, 1) };
        int[] f = { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
        Vector3 Push(Vector3 d)
        {
            d = Vector3.Normalize(d);
            int hx = (int)MathF.Round(d.X * 100), hy = (int)MathF.Round(d.Y * 100), hz = (int)MathF.Round(d.Z * 100);
            float k = 0.78f + 0.42f * Rand(hx + s * 7, hy, hz);
            return at + d * new Vector3(1.05f, 0.82f, 0.95f) * r * k;
        }
        void Face(Vector3 p, Vector3 q, Vector3 t, int left)
        {
            if (left > 0)
            {
                Vector3 pq = Vector3.Normalize(p + q), qt = Vector3.Normalize(q + t), tp = Vector3.Normalize(t + p);
                Face(p, pq, tp, left - 1); Face(pq, q, qt, left - 1); Face(tp, qt, t, left - 1); Face(pq, qt, tp, left - 1);
                return;
            }
            Vector3 x = Push(p), y = Push(q), z = Push(t);
            var n = Vector3.Normalize(Vector3.Cross(y - x, z - x));
            if (Vector3.Dot(n, x + y + z - at * 3f) < 0f) n = -n;
            var c = n.Y > 0.72f ? top : Mix(dark, light, 0.35f + 0.5f * n.Y + 0.35f * Rand((int)(n.X * 90) + s, (int)(n.Z * 90), 5));
            Plate(b, x, y, z, n, c, c, c);
        }
        for (int i = 0; i < f.Length; i += 3) Face(Vector3.Normalize(v[f[i]]), Vector3.Normalize(v[f[i + 1]]), Vector3.Normalize(v[f[i + 2]]), cuts);
    }

    // Leaves hanging down a face that looks along +Z, from a ragged line at the top to trailing ends
    private static void Ivy(MeshBuilder b, int s, Color dark, Color light)
    {
        for (int strand = 0; strand < 5; strand++)
        {
            float middle = 1f - MathF.Abs(strand - 2) * 0.28f, x = (strand - 2) * 0.40f + 0.3f * (Rand(s, strand, 1) - 0.5f), len = (0.7f + 2.9f * Rand(s, strand, 2)) * middle;
            int n = (int)(len / 0.32f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)n, size = 0.27f * (1.2f - 0.85f * t) * (0.75f + 0.5f * middle);
                var at = new Vector3(x + 0.10f * MathF.Sin(i * 1.7f + strand), 0.9f * middle - len * t, 0.10f + 0.06f * Rand(s, strand * 20 + i, 3));
                float turn = (Rand(s, strand * 20 + i, 4) - 0.5f) * 1.2f;
                var across = new Vector3(MathF.Cos(turn), MathF.Sin(turn), 0.2f * (Rand(s, i, 5) - 0.5f)) * size; var up = new Vector3(-MathF.Sin(turn), MathF.Cos(turn), 0.25f) * size;
                var c = MeshBuilder.Sway(Mix(dark, light, 0.75f - 0.55f * t + 0.2f * Rand(s, strand * 20 + i, 6)), 0.05f + 0.14f * t);
                var nrm = Vector3.Normalize(new Vector3(0.1f * MathF.Sin(i), 0.45f, 1f));
                Card(b, 0, at - across - up, at + across - up, at + across + up, at - across + up, nrm, nrm, nrm, nrm, c, c, c, c);
            }
        }
    }

    private static void Blade(MeshBuilder b, Vector3 foot, Vector3 tip, Vector3 side, Color root, Color top, float sway)
    {
        var n = Vector3.Normalize(new Vector3(0, 0.8f, 0) + Vector3.Cross(side, tip - foot) * 2f);
        var mid = Vector3.Lerp(foot, tip, 0.55f) + new Vector3(0, 0.04f * Vector3.Distance(foot, tip), 0);
        Color m = MeshBuilder.Sway(Mix(root, top, 0.6f), sway * 0.4f), t = MeshBuilder.Sway(top, sway);
        Plate(b, foot - side, foot + side, mid + side * 0.8f, n, root, root, m); Plate(b, foot - side, mid + side * 0.8f, mid - side * 0.8f, n, root, m, m); Plate(b, mid - side * 0.8f, mid + side * 0.8f, tip, n, m, m, t);
    }

    private static void Reeds(MeshBuilder b, int s)
    {
        for (int i = 0; i < 12; i++)
        {
            float a = Rand(s, i, 1) * MathF.Tau, r = 0.38f * Rand(s, i, 2), h = 0.8f + 0.55f * Rand(s, i, 3);
            var foot = new Vector3(MathF.Cos(a) * r, 0, MathF.Sin(a) * r); var lean = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * 0.16f;
            var side = new Vector3(MathF.Sin(a), 0, -MathF.Cos(a)) * 0.022f;
            Blade(b, foot, foot + lean + new Vector3(0, h, 0), side, Rgb(66, 116, 62), Rgb(146, 184, 92), 0.55f);
            if (i % 3 != 0) continue;
            // A bulrush's brown head on its stem
            var top = foot + lean * 0.5f + new Vector3(0, h + 0.12f, 0);
            Tube(b, foot, top - new Vector3(0, 0.2f, 0), 0.010f, 0.008f, 3, Rgb(96, 136, 70), 0, 0.2f);
            Tube(b, top - new Vector3(0, 0.22f, 0), top, 0.034f, 0.030f, 5, Rgb(120, 76, 48), 0, 0.2f);
        }
    }

    private static void Mushrooms(MeshBuilder b, int s)
    {
        for (int i = 0; i < 5; i++)
        {
            float a = i * 1.5f + Rand(s, i, 1), r = 0.07f + 0.24f * Rand(s, i, 2), h = 0.10f + 0.16f * Rand(s, i, 3), w = 0.07f + 0.06f * Rand(s, i, 4);
            var foot = new Vector3(MathF.Cos(a) * r, 0, MathF.Sin(a) * r); var top = foot + new Vector3(0, h, 0);
            Tube(b, foot, top, w * 0.32f, w * 0.26f, 5, Rgb(240, 228, 206), 0, 0.1f);
            Color cap = i % 2 == 0 ? Rgb(206, 72, 58) : Rgb(224, 150, 82), rim = Mix(cap, Rgb(120, 50, 40), 0.35f);
            for (int k = 0; k < 7; k++)
            {
                float a0 = k * MathF.Tau / 7f, a1 = (k + 1) * MathF.Tau / 7f;
                Vector3 o0 = new(MathF.Cos(a0), 0, MathF.Sin(a0)), o1 = new(MathF.Cos(a1), 0, MathF.Sin(a1));
                Plate(b, top + new Vector3(0, w * 0.75f, 0), top + o0 * w, top + o1 * w, Vector3.Normalize(o0 + o1 + new Vector3(0, 1.4f, 0)), cap, rim, rim);
                if (k % 2 == 0) { var d = top + (o0 + o1) * w * 0.27f + new Vector3(0, w * 0.40f, 0); var x = new Vector3(0.012f, 0, 0); var z = new Vector3(0, 0, 0.012f); Plate(b, d - x, d + z, d + x, Vector3.UnitY, Rgb(255, 246, 232), Rgb(255, 246, 232), Rgb(255, 246, 232)); }
            }
        }
    }

    private static void Log(MeshBuilder b, int s, Color moss)
    {
        Vector3 a = new(-0.85f, 0.17f, 0.05f), c = new(0.85f, 0.15f, -0.08f);
        Tube(b, a, c, 0.19f, 0.16f, 9, Rgb(112, 86, 66), 0f, 0.9f);
        foreach (var (at, way, r) in new[] { (a, -1f, 0.19f), (c, 1f, 0.16f) })
            for (int k = 0; k < 9; k++)
            {
                float a0 = k * MathF.Tau / 9f, a1 = (k + 1) * MathF.Tau / 9f;
                Plate(b, at, at + new Vector3(0, MathF.Cos(a0), MathF.Sin(a0)) * r, at + new Vector3(0, MathF.Cos(a1), MathF.Sin(a1)) * r, new Vector3(way, 0.3f, 0), Rgb(226, 190, 140), Rgb(186, 142, 96), Rgb(186, 142, 96));
            }
        for (int i = 0; i < 7; i++)
        {
            var at = Vector3.Lerp(a, c, 0.12f + 0.12f * i) + new Vector3(0, 0.17f, 0.05f * MathF.Sin(i * 2f)); float r = 0.10f + 0.05f * Rand(s, i, 2);
            var m = Mix(moss, Rgb(170, 200, 90), 0.3f * Rand(s, i, 3));
            Plate(b, at + new Vector3(-r, 0, -r), at + new Vector3(-r, 0, r), at + new Vector3(r, 0.02f, 0), Vector3.UnitY, m, m, m);
        }
    }

    private static void Agave(MeshBuilder b, int s)
    {
        for (int i = 0; i < 16; i++)
        {
            float a = i * 2.4f, rise = 0.25f + 0.75f * i / 15f, len = 0.62f - 0.14f * rise;
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)); var side = new Vector3(-o.Z, 0, o.X) * 0.055f;
            Blade(b, o * 0.05f, o * len * (1.1f - 0.75f * rise) + new Vector3(0, len * (0.25f + 0.95f * rise), 0), side, Rgb(84, 122, 104), Rgb(168, 200, 164), 0.04f);
        }
    }

    private static void DuneGrass(MeshBuilder b, int s)
    {
        for (int i = 0; i < 14; i++)
        {
            float a = i * 2.4f, h = 0.34f + 0.3f * Rand(s, i, 1);
            var o = new Vector3(MathF.Cos(a), 0, MathF.Sin(a));
            Blade(b, o * 0.06f, o * (0.16f + 0.2f * Rand(s, i, 2)) + new Vector3(0, h, 0), new Vector3(-o.Z, 0, o.X) * 0.014f, Rgb(150, 150, 84), Rgb(222, 212, 138), 0.6f);
        }
    }
}
