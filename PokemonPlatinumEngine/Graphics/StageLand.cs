using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The land of a battle's stage (style guide, "Arenas (G8)", "The stages' land"): cut rock in beds, ranges of hills and
/// mountains with crests of their own, dunes, mesas, mounds, stalagmites and clouds. Each is plain geometry with the
/// light and the colour in its vertices, on the shared white texture, made without the graphics card; everything about
/// one is decided by its seed and its place, so a stage is the same every time it is built.
/// </summary>
internal static class StageLand
{
    private static float Rand(int a, int b, int salt) => GroundBaker.Rand01(a, b, salt);
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Smooth(float t) { t = Math.Clamp(t, 0f, 1f); return t * t * (3f - 2f * t); }

    // A flat face with one light over the whole of it: what makes cut stone read as stone
    private static void Face(MeshBuilder b, Vector3 p, Vector3 q, Vector3 r, Vector3 outward, Color c)
    {
        var n = Vector3.Cross(q - p, r - p);
        if (n.LengthSquared() < 1e-10f) return;
        n = Vector3.Normalize(n);
        if (Vector3.Dot(n, outward) < 0f) n = -n;
        b.Tri(p, q, r, default, default, default, n, n, n, c, c, c);
    }

    // ------------------------------------------------------------------ stone

    // The round of directions a boulder is cut from: an icosahedron's faces, each cut in four twice
    private static readonly Lazy<Vector3[]> directions = new(() =>
    {
        const float g = 1.618034f;
        var v = new[]
        {
            new Vector3(-1, g, 0), new(1, g, 0), new(-1, -g, 0), new(1, -g, 0), new(0, -1, g), new(0, 1, g),
            new(0, -1, -g), new(0, 1, -g), new(g, 0, -1), new(g, 0, 1), new(-g, 0, -1), new(-g, 0, 1)
        };
        int[] f =
        {
            0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8,
            3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1
        };
        var made = new List<Vector3>();
        void Cut(Vector3 p, Vector3 q, Vector3 r, int left)
        {
            if (left == 0) { made.Add(p); made.Add(q); made.Add(r); return; }
            Vector3 pq = Vector3.Normalize(p + q), qr = Vector3.Normalize(q + r), rp = Vector3.Normalize(r + p);
            Cut(p, pq, rp, left - 1); Cut(pq, q, qr, left - 1); Cut(rp, qr, r, left - 1); Cut(pq, qr, rp, left - 1);
        }
        for (int i = 0; i < f.Length; i += 3) Cut(Vector3.Normalize(v[f[i]]), Vector3.Normalize(v[f[i + 1]]), Vector3.Normalize(v[f[i + 2]]), 2);
        return made.ToArray();
    });

    /// <summary>
    /// A boulder: a ball cut by a dozen planes, as frost cuts one, so it has broad faces that meet in edges; dark where it
    /// meets the ground, pale where it looks up, its beds a shade apart, and with a <paramref name="grown"/> colour (moss,
    /// snow, sand) over what lies flat on top.
    /// </summary>
    /// <param name="size">About its width: a boulder is a little lower than it is wide, and sits a seventh of itself in the ground.</param>
    public static void Boulder(MeshBuilder b, Vector3 at, float size, int seed, Color foot, Color body, Color top, Color? grown = null, float tall = 0.78f)
    {
        const int planes = 13;
        Span<Vector4> cuts = stackalloc Vector4[planes];
        for (int i = 0; i < planes; i++)
        {
            float y = i == 0 ? 0.96f : 1f - 1.7f * Rand(seed, i, 211), a = i * 2.4f + Rand(seed, i, 212) * 1.4f, ring = MathF.Sqrt(MathF.Max(0f, 1f - y * y));
            cuts[i] = new Vector4(ring * MathF.Cos(a), y, ring * MathF.Sin(a), (i == 0 ? 0.80f : 0.66f) + 0.24f * Rand(seed, i, 213));
        }
        float turn = Rand(seed, 3, 214) * MathF.Tau, wide = 0.9f + 0.25f * Rand(seed, 4, 214), deep = 0.8f + 0.2f * Rand(seed, 5, 214);
        float half = size * 0.62f, lift = half * tall * 0.72f;
        Vector3 middle = at + new Vector3(0, lift, 0);
        var way = directions.Value;
        float cos = MathF.Cos(turn), sin = MathF.Sin(turn);
        Vector3 Out(Vector3 d, Span<Vector4> planesOf)
        {
            float r = 1f;
            foreach (var c in planesOf)
            {
                float toward = d.X * c.X + d.Y * c.Y + d.Z * c.Z;
                if (toward > 0.05f) r = MathF.Min(r, c.W / toward);
            }
            r *= 0.985f + 0.03f * SoftCanvas.Noise(d.X * 4f + seed, d.Y * 4f + d.Z * 3f, 215);
            var p = new Vector3(d.X * r * wide, d.Y * r * tall, d.Z * r * deep) * half;
            return middle + new Vector3(p.X * cos - p.Z * sin, p.Y, p.X * sin + p.Z * cos);
        }
        for (int i = 0; i < way.Length; i += 3)
        {
            Vector3 p = Out(way[i], cuts), q = Out(way[i + 1], cuts), r = Out(way[i + 2], cuts);
            var mid = (p + q + r) / 3f;
            if (mid.Y < at.Y - 0.12f * size) continue;
            var n = Vector3.Normalize(Vector3.Cross(q - p, r - p));
            if (Vector3.Dot(n, mid - middle) < 0f) n = -n;
            float up = (mid.Y - at.Y) / MathF.Max(0.01f, lift * 1.9f), bed = SoftCanvas.Noise(mid.Y / size * 7f + seed * 3.1f, seed, 216);
            var c = up < 0.4f ? Mix(foot, body, up / 0.4f) : Mix(body, top, (up - 0.4f) / 0.6f * (0.4f + 0.6f * MathF.Max(0f, n.Y)));
            c = MeshBuilder.Scale(c, 0.93f + 0.13f * bed);
            if (grown is { } over)
            {
                float lies = Smooth((n.Y - 0.72f) / 0.2f) * Smooth((SoftCanvas.Noise(mid.X * 2.2f + seed, mid.Z * 2.2f, 217) + up * 0.5f - 0.45f) / 0.25f);
                c = Mix(c, over, lies * 0.9f);
            }
            Face(b, p, q, r, mid - middle, c);
        }
    }

    /// <summary>
    /// A crag: a buttress of rock in beds, each bed standing a little out of the one over it or back from it, its sides
    /// cut into faces that run through the beds; for the walls of a cave, rock behind a sea floor and stacks out at sea.
    /// </summary>
    /// <param name="size">Half its width, its height and half its depth.</param>
    /// <param name="point">What is left of its width at its top.</param>
    public static void Crag(MeshBuilder b, Vector3 at, Vector3 size, Color foot, Color mid, Color lit, int seed, float point = 0.5f, Color? grown = null)
    {
        const int sides = 13;
        int beds = Math.Clamp((int)(size.Y / 1.15f), 4, 13);
        // How far each side stands out all the way up: ribs and gullies
        Span<float> rib = stackalloc float[sides];
        for (int i = 0; i < sides; i++) rib[i] = 0.80f + 0.34f * Rand(seed, i, 221);
        var rings = new Vector3[beds * 2, sides];
        float y = -0.3f;
        for (int k = 0; k < beds; k++)
        {
            float t0 = k / (float)beds, t1 = (k + 1) / (float)beds, high = size.Y * (1f / beds) * (0.7f + 0.6f * Rand(seed, k, 222));
            float reach = 1f - (1f - point) * MathF.Pow((t0 + t1) * 0.5f, 1.35f) + 0.10f * (Rand(seed, k, 223) - 0.4f);
            float slip = (Rand(seed, k, 224) - 0.5f) * 0.16f, slipZ = (Rand(seed, k, 225) - 0.5f) * 0.12f;
            for (int e = 0; e < 2; e++)
                for (int i = 0; i < sides; i++)
                {
                    float a = i * MathF.Tau / sides + 0.10f * (Rand(seed + k / 2, i, 226) - 0.5f) + seed;
                    float r = reach * rib[i] * (0.94f + 0.12f * Rand(seed + k, i, 227)) * (e == 0 ? 1.02f : 0.95f);
                    rings[k * 2 + e, i] = at + new Vector3((MathF.Cos(a) * r + slip) * size.X, y + e * high + (e == 1 ? 0.10f * high * (Rand(seed + k, i, 228) - 0.5f) : 0f), (MathF.Sin(a) * r + slipZ) * size.Z);
                }
            y += high * 0.98f;
        }
        for (int k = 0; k < beds * 2 - 1; k++)
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                Vector3 p0 = rings[k, i], p1 = rings[k, j], q0 = rings[k + 1, i], q1 = rings[k + 1, j];
                var centre = (p0 + p1 + q0 + q1) / 4f;
                var outward = new Vector3(centre.X - at.X, k % 2 == 1 ? size.X * 0.8f : 0.1f, centre.Z - at.Z);
                float up = Math.Clamp((centre.Y - at.Y) / size.Y, 0f, 1.1f);
                var n = Vector3.Normalize(Vector3.Cross(p1 - p0, q0 - p0));
                if (Vector3.Dot(n, outward) < 0f) n = -n;
                var c = up < 0.45f ? Mix(foot, mid, up / 0.45f) : Mix(mid, lit, (up - 0.45f) / 0.55f);
                c = MeshBuilder.Scale(c, (0.88f + 0.20f * Rand(seed, k / 2, 229)) * (0.95f + 0.10f * Rand(seed + k, i, 230)));
                if (n.Y > 0.45f) c = Mix(c, grown ?? lit, grown == null ? 0.35f : 0.8f);
                Face(b, p0, p1, q1, outward, c);
                Face(b, p0, q1, q0, outward, c);
            }
        // Its top
        var cap = Vector3.Zero;
        for (int i = 0; i < sides; i++) cap += rings[beds * 2 - 1, i] / sides;
        cap.Y += size.Y * 0.03f;
        for (int i = 0; i < sides; i++) Face(b, cap, rings[beds * 2 - 1, i], rings[beds * 2 - 1, (i + 1) % sides], Vector3.UnitY, MeshBuilder.Scale(grown ?? lit, 0.95f + 0.1f * Rand(seed, i, 231)));
    }

    /// <summary>A tooth of dripstone: rings that swell and pinch up it to a blunt point, wet and pale at its tip.</summary>
    public static void Spike(MeshBuilder b, Vector3 at, float r, float h, int seed, Color root, Color body, Color tip)
    {
        const int sides = 11, rings = 9;
        Vector3 P(int k, int i)
        {
            float t = k / (float)rings, a = i * MathF.Tau / sides;
            float round = r * MathF.Pow(1f - t, 0.82f) * (k == 0 ? 1.35f : 0.86f + 0.26f * Rand(seed, k, 241)) * (0.90f + 0.2f * Rand(seed, i % sides, 242)) + (k == rings ? 0f : 0.02f * r);
            float lean = r * 0.35f * t * t;
            return at + new Vector3(MathF.Cos(a) * round + lean * MathF.Cos(seed), -0.08f + h * MathF.Pow(t, 0.92f), MathF.Sin(a) * round + lean * MathF.Sin(seed));
        }
        Color C(int k) { float t = k / (float)rings; return MeshBuilder.Scale(t < 0.6f ? Mix(root, body, t / 0.6f) : Mix(body, tip, (t - 0.6f) / 0.4f), 0.94f + 0.12f * Rand(seed, k, 243)); }
        for (int k = 0; k < rings; k++)
            for (int i = 0; i < sides; i++)
            {
                Vector3 p0 = P(k, i), p1 = P(k, i + 1), q0 = P(k + 1, i), q1 = P(k + 1, i + 1);
                float a0 = i * MathF.Tau / sides, a1 = (i + 1) * MathF.Tau / sides;
                Vector3 n0 = Vector3.Normalize(new(MathF.Cos(a0), 0.25f, MathF.Sin(a0))), n1 = Vector3.Normalize(new(MathF.Cos(a1), 0.25f, MathF.Sin(a1)));
                Color c0 = C(k), c1 = C(k + 1);
                b.Tri(p0, p1, q1, default, default, default, n0, n1, n1, c0, c0, c1);
                b.Tri(p0, q1, q0, default, default, default, n0, n1, n0, c0, c1, c1);
            }
    }

    // ------------------------------------------------------------------ ranges

    /// <summary>What a range is: wooded hills, dunes with one sharp crest, or mountains of rock and snow.</summary>
    public enum RangeKind { Hills, Dunes, Peaks }

    /// <summary>
    /// A range seen across the field, from its foot at <paramref name="z"/> back and up to a crest of its own: a sheet
    /// of ground a hundred steps wide, so its outline rolls or breaks as the kind of land does. Hills carry their woods
    /// as darker, rougher patches; a dune's crest is one clean line with a lit side and a shaded one; a peak is rock
    /// where it is steep and white where snow can lie.
    /// </summary>
    /// <param name="from">Its left end.</param>
    /// <param name="to">Its right end.</param>
    /// <param name="deep">How far back its crest stands behind its foot.</param>
    public static void Range(MeshBuilder b, RangeKind kind, float from, float to, float z, float deep, float height, int seed, Color low, Color high, Color other, int across = 96)
    {
        int up = kind == RangeKind.Peaks ? 13 : 8;
        float span = to - from, wave = kind switch { RangeKind.Peaks => height * 1.15f, RangeKind.Dunes => height * 6.5f, _ => height * 4.2f };
        // The crest's height over a place along the range, in 0..1
        float Crest(float x)
        {
            float a = SoftCanvas.Noise(x / wave + seed * 7.3f, seed, 251), c = SoftCanvas.Noise(x / wave * 2.3f + seed, seed, 252), d = SoftCanvas.Noise(x / wave * 5.1f, seed, 253);
            return kind switch
            {
                RangeKind.Peaks => 0.34f + 0.42f * (1f - MathF.Abs(2f * a - 1f)) + 0.24f * (1f - MathF.Abs(2f * c - 1f)) + 0.10f * (1f - MathF.Abs(2f * d - 1f)),
                RangeKind.Dunes => 0.30f + 0.62f * a + 0.10f * c,
                _ => 0.36f + 0.46f * a + 0.18f * c
            };
        }
        float Wooded(float x, float t) => Smooth((SoftCanvas.Fbm(x / (height * 1.7f) + seed, t * 2.4f + seed, 254) - 0.44f) / 0.12f);
        var points = new Vector3[across + 1, up + 1];
        for (int i = 0; i <= across; i++)
        {
            float x = from + span * i / across, crest = Crest(x) * height;
            for (int k = 0; k <= up; k++)
            {
                float t = k / (float)up, rise, px = x, pz = z - deep * t;
                switch (kind)
                {
                    case RangeKind.Peaks:
                        // Spurs that run down from the crest, sharp between their gullies
                        float spur = 1f - MathF.Abs(2f * SoftCanvas.Noise(x / (height * 0.34f) + t * 0.7f, seed + t * 1.1f, 255) - 1f);
                        rise = crest * MathF.Pow(t, 1.25f) + height * 0.22f * (spur - 0.5f) * 4f * t * (1f - t);
                        px += (Rand(seed + i, k, 256) - 0.5f) * span / across * 0.8f;
                        pz += (spur - 0.5f) * deep * 0.25f * (1f - t);
                        break;
                    case RangeKind.Dunes:
                        rise = crest * MathF.Pow(t, 1.5f);
                        pz += deep * 0.55f * (SoftCanvas.Noise(x / (wave * 0.7f), seed, 257) - 0.5f) * t;
                        break;
                    default:
                        rise = crest * Smooth(t * 0.92f + 0.04f) + height * 0.10f * (SoftCanvas.Noise(x / (height * 0.8f), t * 3f + seed, 258) - 0.5f) * 4f * t * (1f - t);
                        // The woods' tops stand over the open ground, uneven as crowns are
                        rise += Wooded(x, t) * height * (0.018f + 0.045f * Rand(seed + i * 3, k, 259));
                        break;
                }
                points[i, k] = new Vector3(px, rise - 0.4f * (1f - t), pz);
            }
        }
        for (int i = 0; i < across; i++)
            for (int k = 0; k < up; k++)
            {
                Vector3 p = points[i, k], q = points[i + 1, k], r = points[i + 1, k + 1], s = points[i, k + 1];
                void One(Vector3 a, Vector3 c, Vector3 d)
                {
                    var n = Vector3.Normalize(Vector3.Cross(c - a, d - a));
                    if (n.Y < 0f) n = -n;
                    var m = (a + c + d) / 3f;
                    float t = Math.Clamp(m.Y / height, 0f, 1f), steep = 1f - n.Y;
                    Color tone;
                    switch (kind)
                    {
                        case RangeKind.Peaks:
                            float snow = Smooth((t * 0.9f + 0.32f - steep * 0.95f + 0.18f * (SoftCanvas.Noise(m.X * 0.2f, m.Y * 0.3f, 260) - 0.5f)) / 0.12f);
                            tone = Mix(MeshBuilder.Scale(Mix(low, other, t), 0.92f + 0.16f * Rand((int)(m.X * 9), (int)(m.Y * 9), 261)), high, snow);
                            break;
                        case RangeKind.Dunes:
                            tone = Mix(low, high, 0.25f + 0.75f * t);
                            tone = Mix(tone, other, Smooth((SoftCanvas.Noise(m.X * 0.12f, m.Z * 0.2f, 262) - 0.55f) / 0.3f) * 0.3f);
                            break;
                        default:
                            tone = Mix(Mix(low, high, t), other, Wooded(m.X, (z - m.Z) / deep) * 0.85f);
                            tone = MeshBuilder.Scale(tone, 0.95f + 0.10f * Rand((int)(m.X * 5), (int)(m.Z * 5), 263));
                            break;
                    }
                    // (dunes are smooth: their light goes over from face to face)
                    if (kind == RangeKind.Dunes) b.Tri(a, c, d, default, default, default, Soft(a), Soft(c), Soft(d), tone, tone, tone);
                    else b.Tri(a, c, d, default, default, default, n, n, n, tone, tone, tone);
                }
                Vector3 Soft(Vector3 at)
                {
                    // the slope of the sheet about a point, from its neighbours along the range and up it
                    int ci = at == p || at == s ? i : i + 1, ck = at == p || at == q ? k : k + 1;
                    Vector3 l = points[Math.Max(0, ci - 1), ck], rr = points[Math.Min(across, ci + 1), ck], d0 = points[ci, Math.Max(0, ck - 1)], u0 = points[ci, Math.Min(up, ck + 1)];
                    var n = Vector3.Cross(rr - l, u0 - d0);
                    if (n.Y < 0f) n = -n;
                    return Vector3.Normalize(n);
                }
                One(p, q, r);
                One(p, r, s);
            }
    }

    /// <summary>
    /// A mound: a low rise of ground with an outline of its own (a drift of snow, a heap of sand, an island out at sea),
    /// <paramref name="low"/> at its rim and <paramref name="high"/> on its back, with <paramref name="steep"/> where it is
    /// too steep for either.
    /// </summary>
    public static void Mound(MeshBuilder b, Vector3 at, Vector3 size, int seed, Color low, Color high, Color? steep = null, float rough = 0.12f, int sides = 26)
    {
        const int rings = 8;
        Vector3 P(int k, int i)
        {
            float t = k / (float)rings, a = i % sides * MathF.Tau / sides;
            float edge = 0.82f + 0.30f * SoftCanvas.Noise(MathF.Cos(a) * 1.3f + seed, MathF.Sin(a) * 1.3f + seed * 1.7f, 271);
            float x = MathF.Cos(a) * t * edge, z = MathF.Sin(a) * t * edge;
            float y = 1f - Smooth(t) + rough * 2f * (SoftCanvas.Fbm(x * 2.6f + seed, z * 2.6f - seed, 272) - 0.5f) * (1f - t * t);
            return at + new Vector3(x * size.X, y * size.Y, z * size.Z);
        }
        for (int k = 0; k < rings; k++)
            for (int i = 0; i < sides; i++)
            {
                Vector3 p0 = P(k, i), p1 = P(k, i + 1), q0 = P(k + 1, i), q1 = P(k + 1, i + 1);
                void One(Vector3 a, Vector3 c, Vector3 d)
                {
                    var n = Vector3.Cross(c - a, d - a);
                    if (n.LengthSquared() < 1e-9f) return;
                    n = Vector3.Normalize(n);
                    if (n.Y < 0f) n = -n;
                    float t = Math.Clamp(((a.Y + c.Y + d.Y) / 3f - at.Y) / size.Y, 0f, 1f);
                    var tone = Mix(low, high, Smooth(t * 1.5f));
                    if (steep is { } rock) tone = Mix(tone, rock, Smooth((0.80f - n.Y) / 0.12f) * Smooth(t * 4f));
                    Vector3 Lean(Vector3 v) => rough > 0.2f ? n : Vector3.Normalize(n * 0.4f + new Vector3((v.X - at.X) / size.X, 1.1f, (v.Z - at.Z) / size.Z) * 0.6f);
                    b.Tri(a, c, d, default, default, default, Lean(a), Lean(c), Lean(d), tone, tone, tone);
                }
                One(p0, q0, q1);
                if (k > 0) One(p0, q1, p1);
            }
    }

    /// <summary>A mesa on the horizon: a skirt of scree, walls fluted by rain in beds of red and ochre, and a flat top.</summary>
    public static void Mesa(MeshBuilder b, Vector3 at, float r, float h, int seed)
    {
        const int sides = 40;
        (float Y, float R, Color C)[] beds =
        {
            (0.00f, 1.34f, Rgb(196, 138, 98)), (0.14f, 1.16f, Rgb(188, 122, 88)), (0.26f, 1.02f, Rgb(170, 96, 70)), (0.40f, 0.99f, Rgb(208, 134, 94)), (0.46f, 0.94f, Rgb(224, 160, 114)),
            (0.62f, 0.93f, Rgb(182, 106, 78)), (0.74f, 0.91f, Rgb(214, 142, 100)), (0.80f, 0.86f, Rgb(232, 176, 128)), (0.97f, 0.85f, Rgb(192, 116, 84)), (1.00f, 0.82f, Rgb(226, 170, 122))
        };
        Vector3 P(int k, int i)
        {
            float a = i % sides * MathF.Tau / sides;
            float flute = 0.90f + 0.10f * SoftCanvas.Noise(i % sides * 0.31f + seed, seed, 281) + (k > 1 ? 0.055f * Rand(seed, i % sides, 282) : 0f);
            return at + new Vector3(MathF.Cos(a) * r * beds[k].R * flute, beds[k].Y * h * (k == beds.Length - 1 ? 1f : 0.985f + 0.03f * Rand(seed + k, i % sides, 283)), MathF.Sin(a) * r * beds[k].R * flute);
        }
        for (int k = 0; k < beds.Length - 1; k++)
            for (int i = 0; i < sides; i++)
            {
                Vector3 p0 = P(k, i), p1 = P(k, i + 1), q0 = P(k + 1, i), q1 = P(k + 1, i + 1);
                var outward = new Vector3((p0.X + p1.X) / 2f - at.X, r * 0.3f, (p0.Z + p1.Z) / 2f - at.Z);
                var c = MeshBuilder.Scale(beds[k + 1].C, 0.93f + 0.12f * Rand(seed + k, i, 284));
                Face(b, p0, p1, q1, outward, c);
                Face(b, p0, q1, q0, outward, c);
            }
        for (int i = 0; i < sides; i++) Face(b, at + new Vector3(0, h, 0), P(beds.Length - 1, i), P(beds.Length - 1, i + 1), Vector3.UnitY, Rgb(228, 178, 130));
    }

    // ------------------------------------------------------------------ air

    /// <summary>
    /// A cloud: puffs heaped on a flat foot, the largest in the middle, shaded as one soft mass: grey-blue beneath,
    /// white where the light falls.
    /// </summary>
    public static void Cloud(MeshBuilder b, Vector3 at, float size, int seed, Color under, Color over, float deep = 0.62f)
    {
        var heap = new MeshBuilder();
        for (int i = 0; i < 15; i++)
        {
            float t = i / 14f * 2f - 1f, a = i * 2.4f, away = MathF.Abs(t);
            float r = size * (0.52f - 0.26f * away) * (0.74f + 0.5f * Rand(seed, i, 291));
            var off = new Vector3(t * size * 1.25f, r * (0.45f + 0.9f * (1f - away) * Rand(seed, i, 292)), MathF.Sin(a) * size * 0.32f * deep);
            heap.Ellipsoid(at + off, new Vector3(r, r * 0.86f, r * (0.7f + 0.3f * deep)), Color.White, 12, 8);
        }
        var core = at + new Vector3(0, -size * 0.25f, 0);
        heap.MapVertices((p, n, _) =>
        {
            float t = Math.Clamp((p.Y - at.Y) / (size * 0.75f), 0f, 1f), out1 = MathF.Max(0f, n.Y * 0.5f + 0.5f);
            return (Vector3.Normalize(n * 0.55f + Vector3.Normalize(p - core) * 0.45f), Mix(under, over, 0.55f * t + 0.55f * out1));
        });
        b.Append(heap, Matrix4x4.Identity);
    }
}
