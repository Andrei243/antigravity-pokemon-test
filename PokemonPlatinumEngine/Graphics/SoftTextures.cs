using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Smooth textures for the 3D battles: soft, low-frequency colour fields at 64 texels per unit, mipmapped and
/// filtered, with no per-texel noise (the field's textures are pixel art instead).
/// </summary>
internal static class SoftTextures
{
    private static readonly Dictionary<string, Texture2D> Cache = new();

    private static Texture2D Get(string key, Func<SoftCanvas> build, bool repeat)
    {
        if (Cache.TryGetValue(key, out var tex)) return tex;
        tex = build().ToTexture(repeat);
        Cache[key] = tex;
        return tex;
    }

    private static Vector4 C(int r, int g, int b, int a = 255) => SoftCanvas.C(r, g, b, a);
    private static Vector4 Scale(Vector4 c, float f) => new(c.X * f, c.Y * f, c.Z * f, c.W);

    // ------------------------------------------------------------------ battle ground

    /// <summary>
    /// The leaves, needles and bark of the open world's trees (<see cref="OpenWorld.OpenTreeArt.PaintSheet"/>), what is cut out cut by
    /// its alpha; it repeats, which is how a leaf is laid sixty-four sheets aside (<see cref="SoftFoliage.Aside"/>).
    /// </summary>
    public static Texture2D Leaves
    {
        get
        {
            if (Cache.TryGetValue("leaves", out var made)) return made;
            var tex = OpenWorld.OpenTreeArt.PaintSheet().ToTexture(1, "stage");
            Raylib.GenTextureMipmaps(ref tex);
            Raylib.SetTextureWrap(tex, TextureWrap.Repeat);
            Raylib.SetTextureFilter(tex, TextureFilter.Trilinear);
            return Cache["leaves"] = tex;
        }
    }

    /// <summary>Battle meadow (four world units): patches of green under short grass, blade by blade.</summary>
    public static Texture2D Meadow => Land("meadow", new Color(110, 180, 92, 255), new Color(138, 200, 100, 255), new Color(82, 154, 82, 255), new Color(150, 178, 92, 255), 0.18f, Grain.Blades);

    /// <summary>What lies on a stage's ground, stroke by stroke.</summary>
    public enum Grain { Blades, Litter, Grit, Ripples, Cracks, Drift }

    /// <summary>
    /// The ground of a stage out of doors (four world units, repeating, 128 texels to the unit): soft patches of three tones and
    /// blotches of <paramref name="other"/>, with what lies on it drawn over them: blades of grass, blades and fallen leaves,
    /// pebbles, the wind's ripples, cracks in rock, or snow in long drifts.
    /// </summary>
    public static Texture2D Land(string key, Color baseColor, Color light, Color deep, Color other, float otherAmount, Grain grain) =>
        Get("land_" + key, () => Painted(512, baseColor, light, deep, other, otherAmount, grain, 40 + key.Length, null), repeat: true);

    /// <summary>A platform's top in the same strokes: <paramref name="inner"/> in the middle going over to <paramref name="outer"/>, a worn ring, the edge's own colour at its rim.</summary>
    public static Texture2D LandTop(string key, Color inner, Color outer, Color edge, Grain grain) =>
        Get("landtop_" + key, () => Painted(512, inner, Mixed(inner, new Color(255, 255, 255, 255), 0.10f), Mixed(inner, outer, 0.7f), outer, 0.12f, grain, 60 + key.Length, (V(outer), V(edge))), repeat: false);

    private static Color Mixed(Color a, Color b, float t) => PixelCanvas.Mix(a, b, t);

    private static SoftCanvas Painted(int s, Color baseColor, Color light, Color deep, Color other, float otherAmount, Grain grain, int salt, (Vector4 Outer, Vector4 Edge)? round)
    {
        var px = new Vector4[s * s];
        Vector4 b = V(baseColor), l = V(light), d = V(deep), o = V(other);
        float f = s / 4f;
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
            {
                float n = SoftCanvas.Fbm(x / f, y / f, salt, 4);
                var col = n > 0.5f ? Vector4.Lerp(b, l, (n - 0.5f) * 1.7f) : Vector4.Lerp(b, d, (0.5f - n) * 1.9f);
                if (otherAmount > 0f)
                {
                    float m = SoftCanvas.Fbm(x / f * 2f, y / f * 2f, salt + 40, 8);
                    col = Vector4.Lerp(col, o, Math.Clamp((m - (1f - otherAmount) * 0.78f) * 5f, 0f, 1f) * 0.75f);
                }
                if (grain == Grain.Ripples)
                {
                    // Ripples steeper on the side away from the wind, fading where the sand lies flat
                    float phase = y / (float)s * 26f + SoftCanvas.Fbm(x / f, y / f, salt + 7, 4) * 5f, t = phase - MathF.Floor(phase);
                    float r = t < 0.72f ? t / 0.72f : (1f - t) / 0.28f, much = Math.Clamp(SoftCanvas.Noise(x / f * 0.5f, y / f * 0.5f, salt + 9, 2) * 1.6f - 0.3f, 0f, 1f);
                    col = Scale(col, 1f + (r - 0.55f) * 0.15f * much);
                }
                if (grain == Grain.Drift)
                {
                    float r = MathF.Sin((y / (float)s * 5f + SoftCanvas.Fbm(x / f * 0.5f, y / f * 0.5f, salt + 7, 2) * 2.2f) * MathF.Tau);
                    col = Scale(col, 1f + 0.028f * r);
                }
                if (round is { } ring)
                {
                    float u = (x + 0.5f) / s * 2f - 1f, v = (y + 0.5f) / s * 2f - 1f, away = MathF.Sqrt(u * u + v * v);
                    col = Vector4.Lerp(col, ring.Outer, Math.Clamp((away - 0.25f) / 0.7f, 0f, 1f) * 0.85f);
                    col = Scale(col, 1f - 0.13f * MathF.Exp(-MathF.Pow((away - 0.8f) / 0.04f, 2f)));
                    col = Vector4.Lerp(col, ring.Edge, Math.Clamp((away - 0.9f + 0.05f * (n - 0.5f)) / 0.09f, 0f, 1f));
                }
                px[y * s + x] = col;
            }

        float R(int i, int k) => SoftCanvas.Rand(i, k, salt + 90);
        void Dab(float cx, float cy, float radius, Vector4 c, float much)
        {
            int x0 = (int)MathF.Floor(cx - radius), x1 = (int)MathF.Ceiling(cx + radius), y0 = (int)MathF.Floor(cy - radius), y1 = (int)MathF.Ceiling(cy + radius);
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    float away = MathF.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy)), cover = Math.Clamp(radius + 0.5f - away, 0f, 1f) * much;
                    if (cover <= 0f) continue;
                    int at = ((y % s) + s) % s * s + ((x % s) + s) % s;
                    px[at] = Vector4.Lerp(px[at], c, cover);
                }
        }
        // The colour a stroke is laid in: the ground's own there, lighter or deeper
        Vector4 Under(float x, float y) => px[(((int)y % s) + s) % s * s + (((int)x % s) + s) % s];

        if (grain is Grain.Blades or Grain.Litter)
            for (int i = 0; i < 5200; i++)
            {
                float x = R(i, 1) * s, y = R(i, 2) * s, a = -MathF.PI / 2f + (R(i, 3) - 0.5f) * 2.6f, len = 9f + 15f * R(i, 4), bend = (R(i, 5) - 0.5f) * 0.09f;
                var under = Under(x, y);
                var c = R(i, 6) < 0.55f ? Vector4.Lerp(under, l, 0.7f) * 1.06f : Scale(under, 0.84f);
                c.W = 1f;
                int steps = (int)(len / 1.4f);
                for (int k = 0; k < steps; k++)
                {
                    float t = k / (float)steps;
                    Dab(x, y, 1.25f * (1f - t * 0.75f), c, 0.55f);
                    x += MathF.Cos(a) * 1.4f; y += MathF.Sin(a) * 1.4f; a += bend;
                }
            }
        if (grain == Grain.Litter)
            for (int i = 0; i < 620; i++)
            {
                // Fallen leaves: a spindle with a rib, in browns, ochres and a few still green
                float x = R(i, 11) * s, y = R(i, 12) * s, a = R(i, 13) * MathF.Tau, len = 7f + 7f * R(i, 14), pick = R(i, 15);
                var c = pick < 0.4f ? C(150, 112, 66) : pick < 0.7f ? C(186, 146, 78) : pick < 0.88f ? C(122, 86, 58) : C(132, 164, 84);
                Vector2 way = new(MathF.Cos(a), MathF.Sin(a));
                for (float t = -1f; t <= 1f; t += 1.2f / len) { float w = len * 0.30f * (1f - t * t); Dab(x + way.X * t * len * 0.5f + 1.2f, y + way.Y * t * len * 0.5f + 1.6f, w, C(50, 62, 40), 0.10f); }
                for (float t = -1f; t <= 1f; t += 1.2f / len) { float w = len * 0.30f * (1f - t * t); Dab(x + way.X * t * len * 0.5f, y + way.Y * t * len * 0.5f, w, c, 0.7f); }
                for (float t = -1f; t <= 1f; t += 1.2f / len) Dab(x + way.X * t * len * 0.5f, y + way.Y * t * len * 0.5f, 0.6f, Scale(c, 0.78f), 0.7f);
            }
        if (grain is Grain.Grit or Grain.Cracks or Grain.Ripples)
        {
            int stones = grain == Grain.Ripples ? 260 : grain == Grain.Cracks ? 520 : 900;
            for (int i = 0; i < stones; i++)
            {
                float x = R(i, 21) * s, y = R(i, 22) * s, r = (grain == Grain.Ripples ? 0.9f : 1.2f) + (grain == Grain.Ripples ? 1.6f : 4.2f) * MathF.Pow(R(i, 23), 4f);
                var under = Under(x, y);
                var c = Vector4.Lerp(Scale(under, 0.86f + 0.36f * R(i, 24)), o, 0.25f);
                c.W = 1f;
                Dab(x + r * 0.35f, y + r * 0.5f, r, Scale(under, 0.62f) with { W = 1f }, 0.45f);
                Dab(x, y, r, c, 0.9f);
                if (r > 2f) Dab(x - r * 0.3f, y - r * 0.35f, r * 0.45f, Vector4.Lerp(c, l, 0.6f), 0.6f);
            }
        }
        if (grain == Grain.Cracks)
            for (int i = 0; i < 30; i++)
            {
                float x = R(i, 31) * s, y = R(i, 32) * s, a = R(i, 33) * MathF.Tau;
                int steps = 40 + (int)(90 * R(i, 34));
                for (int k = 0; k < steps; k++)
                {
                    float w = 1.5f * MathF.Sin(MathF.PI * (k + 1) / (steps + 1));
                    Dab(x + 0.9f, y + 1.3f, w, l, 0.18f);
                    Dab(x, y, w, Scale(d, 0.62f) with { W = 1f }, 0.6f);
                    a += (R(i * 200 + k, 35) - 0.5f) * 0.75f;
                    x += MathF.Cos(a) * 1.5f; y += MathF.Sin(a) * 1.5f;
                }
            }
        if (grain == Grain.Drift)
            for (int i = 0; i < 520; i++) Dab(R(i, 41) * s, R(i, 42) * s, 0.7f + 0.8f * R(i, 43), C(255, 255, 255), 0.75f);

        var made = new SoftCanvas(s, s);
        for (int i = 0; i < px.Length; i++) made.SetPixel(i % s, i / s, px[i]);
        return made;
    }

    /// <summary>Top of a battle platform: bright, short grass going over to a darker rim, with one soft worn ring.</summary>
    public static Texture2D PlatformTop => LandTop("platform", new Color(150, 216, 122, 255), new Color(104, 182, 96, 255), new Color(84, 158, 82, 255), Grain.Blades);

    // ------------------------------------------------------------------ arenas (plan 04 · G8)

    private static Vector4 V(Color c) => new(c.R / 255f, c.G / 255f, c.B / 255f, c.A / 255f);

    /// <summary>
    /// Ground for an arena (four world units, repeating): soft light and deep patches over a base colour, with
    /// <paramref name="other"/> blotches (leaf litter, gravel) and, for sand, wind ripples.
    /// </summary>
    public static Texture2D Ground(string key, Color baseColor, Color light, Color deep, Color other, float otherAmount = 0f, float ripples = 0f) =>
        Get("ground_" + key, () =>
        {
            const int s = 256;
            var c = new SoftCanvas(s, s);
            Vector4 b = V(baseColor), l = V(light), d = V(deep), o = V(other);
            for (int y = 0; y < s; y++)
                for (int x = 0; x < s; x++)
                {
                    float n = SoftCanvas.Fbm(x / 64f, y / 64f, 30 + key.Length, 4);
                    var col = n > 0.5f ? Vector4.Lerp(b, l, (n - 0.5f) * 1.6f) : Vector4.Lerp(b, d, (0.5f - n) * 1.8f);
                    if (otherAmount > 0f)
                    {
                        float m = SoftCanvas.Fbm(x / 32f, y / 32f, 70 + key.Length, 8);
                        col = Vector4.Lerp(col, o, Math.Clamp((m - (1f - otherAmount)) * 4f, 0f, 1f) * 0.8f);
                    }
                    if (ripples > 0f)
                    {
                        // Wind ripples: soft bands across, bent by the noise
                        float r = MathF.Sin((y / 256f * 18f + n * 3f) * MathF.Tau);
                        col = Scale(col, 1f + r * 0.035f * ripples);
                    }
                    c.SetPixel(x, y, col);
                }
            return c;
        }, repeat: true);

    /// <summary>A platform's top: <paramref name="inner"/> in the middle fading to <paramref name="outer"/>, a worn ring, then the edge colour.</summary>
    public static Texture2D Top(string key, Color inner, Color outer, Color edge, int rings = 1) => Get("top_" + key, () =>
    {
        const int s = 256;
        var c = new SoftCanvas(s, s);
        Vector4 i0 = V(inner), o0 = V(outer), e0 = V(edge);
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
            {
                float u = (x + 0.5f) / s * 2f - 1f, v = (y + 0.5f) / s * 2f - 1f;
                float d = MathF.Sqrt(u * u + v * v);
                var col = Vector4.Lerp(i0, o0, Math.Clamp((d - 0.2f) / 0.7f, 0f, 1f));
                for (int k = 0; k < rings; k++)
                {
                    float at = 0.8f - k * 0.22f;
                    float ring = MathF.Exp(-MathF.Pow((d - at) / 0.035f, 2f));
                    col = rings > 1 ? Vector4.Lerp(col, e0, ring * 0.7f) : Scale(col, 1f - ring * 0.1f);
                }
                col = Vector4.Lerp(col, e0, Math.Clamp((d - 0.9f) / 0.1f, 0f, 1f));
                c.SetPixel(x, y, col);
            }
        return c;
    }, repeat: false);

    /// <summary>
    /// Polished hall tiles (repeating, four by four to a sheet): two tones of stone in a checker, each tile clouded and veined its own
    /// way, its edges cut to catch the light, thin grout between them and a small stone set in where four meet.
    /// </summary>
    public static Texture2D Tiles(string key, Color a, Color b, Color grout) => Get("tiles_" + key, () =>
    {
        const int s = 512, n = 4;
        var c = new SoftCanvas(s, s);
        Vector4 a0 = V(a), b0 = V(b), g0 = V(grout), white = C(255, 255, 255);
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
            {
                int tx = x * n / s, ty = y * n / s;
                float fx = x * n / (float)s - tx, fy = y * n / (float)s - ty, own = SoftCanvas.Rand(tx, ty, 301);
                var col = Scale((tx + ty) % 2 == 0 ? a0 : b0, 0.94f + 0.12f * own);
                // The stone's clouds, and a vein or two across each tile
                float cloud = SoftCanvas.Fbm(x / 64f, y / 64f, 302 + tx * 5 + ty * 23, 8), fine = SoftCanvas.Fbm(x / 24f, y / 24f, 303 + tx * 7 + ty * 19, 0);
                col = Scale(col, 0.90f + 0.20f * cloud);
                float way = own * MathF.Tau, along = (fx - 0.5f) * MathF.Cos(way) + (fy - 0.5f) * MathF.Sin(way);
                float vein = MathF.Abs(MathF.Sin((along * 1.3f + fine * 0.55f + own) * MathF.PI * 2f));
                col = Vector4.Lerp(col, white, 0.13f * MathF.Pow(1f - vein, 9f));
                // A gentle sheen across each tile, its cut edges, then the grout
                col = Scale(col, 1f + 0.05f * (1f - fx - fy));
                float left = Math.Min(fx, fy), right = Math.Min(1f - fx, 1f - fy), edge = Math.Min(left, right);
                if (edge < 0.045f) col = left < right ? Vector4.Lerp(col, white, 0.16f) : Scale(col, 0.86f);
                col = Vector4.Lerp(g0, col, Math.Clamp((edge - 0.010f) / 0.010f, 0f, 1f));
                float cx = Math.Min(fx, 1f - fx), cy = Math.Min(fy, 1f - fy), stud = cx + cy;
                if (stud < 0.15f) col = stud > 0.128f ? g0 : Scale(Vector4.Lerp(b0, white, 0.22f), 0.92f + 0.2f * cloud);
                col.W = 1f;
                c.SetPixel(x, y, col);
            }
        return c;
    }, repeat: true);

    /// <summary>
    /// Floorboards (repeating, eight units: lay them with a tile of eight): sixteen boards running into the picture, each with a tone and a
    /// grain of its own, a knot here and there, their ends met at no two alike.
    /// </summary>
    public static Texture2D Planks(string key, Color wood, Color dark) => Get("planks_" + key, () =>
    {
        const int s = 512, long1 = 1024, boards = 16;
        var c = new SoftCanvas(s, long1);
        Vector4 w0 = V(wood), d0 = V(dark), pale = Vector4.Lerp(w0, C(255, 240, 210), 0.35f);
        for (int x = 0; x < s; x++)
        {
            int board = x * boards / s;
            float fx = x * boards / (float)s - board;
            // Two ends a board in the sheet's length, anywhere but level with its neighbours'
            float e0 = (board * 0.38f + 0.12f * SoftCanvas.Rand(board, 1, 311)) % 1f, e1 = (e0 + 0.42f + 0.16f * SoftCanvas.Rand(board, 2, 311)) % 1f;
            if (e1 < e0) (e0, e1) = (e1, e0);
            for (int y = 0; y < long1; y++)
            {
                float v = y / (float)long1;
                int piece = v >= e0 && v < e1 ? 1 : 0, id = board * 2 + piece;
                float tone = SoftCanvas.Rand(id, 3, 312), knotAt = SoftCanvas.Rand(id, 4, 312), knotX = 0.25f + 0.5f * SoftCanvas.Rand(id, 5, 312);
                float ky = (v - (piece == 1 ? e0 + (e1 - e0) * knotAt : (e1 + (1f - e1 + e0) * knotAt) % 1f)) * long1 / 32f, kx = fx - knotX;
                float knot = SoftCanvas.Rand(id, 6, 312) < 0.4f ? MathF.Exp(-(kx * kx * 26f + ky * ky * 3.2f)) : 0f;
                // The grain runs the board's length and bends round the knot
                float wander = SoftCanvas.Fbm(fx * 1.5f + id * 3.7f, v * 8f, 313, 0) * 1.1f + knot * 0.9f;
                float ringed = MathF.Abs(MathF.Sin((fx * 2.3f + wander + tone * 5f) * MathF.PI * 2.2f)), fibre = SoftCanvas.Fbm(x / 2.6f, y / 90f, 314 + id, 0);
                var col = Vector4.Lerp(w0, d0, 0.06f + 0.42f * tone * tone + 0.16f * MathF.Pow(ringed, 3f) + 0.16f * fibre);
                col = Vector4.Lerp(col, pale, 0.30f * MathF.Pow(1f - tone, 3f));
                col = Vector4.Lerp(col, Scale(d0, 0.62f), MathF.Min(1f, knot * knot * 0.9f));
                // The board's edges: one catches the light, the gap beside it dark
                float side = Math.Min(fx, 1f - fx) * 32f, end = Math.Min(MathF.Abs(v - e0), MathF.Abs(v - e1)) * long1;
                if (fx < 0.12f) col = Vector4.Lerp(col, pale, 0.22f);
                float gap = Math.Min(side / 1.3f, end / 1.6f);
                col = Vector4.Lerp(Scale(d0, 0.5f), col, Math.Clamp(gap, 0f, 1f));
                col.W = 1f;
                c.SetPixel(x, y, col);
            }
        }
        return c;
    }, repeat: true);

    /// <summary>
    /// The mark in the middle of a hall's floor, cut out to lie over the tiles: a battle field's own lines, two rings in
    /// <paramref name="mark"/> with eight small wedges between them, the line that halves it, and a ball in the middle of rings with
    /// its button in <paramref name="light"/> (alpha is 1 on the marks and 0 between them).
    /// </summary>
    public static Texture2D Emblem(string key, Color mark, Color light) => Get("emblem_" + key, () =>
    {
        const int s = 1024;
        var c = new SoftCanvas(s, s);
        Vector4 m0 = V(mark), l0 = V(light);
        float px = 2f / s;
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
            {
                float u = (x + 0.5f) / s * 2f - 1f, v = (y + 0.5f) / s * 2f - 1f;
                float d = MathF.Sqrt(u * u + v * v), a = MathF.Atan2(v, u);
                float Ring(float r, float w) => Math.Clamp(1f - (MathF.Abs(d - r) - w) / px, 0f, 1f);
                float rings = Math.Max(Ring(0.955f, 0.022f), Math.Max(Ring(0.80f, 0.009f), Ring(0.40f, 0.030f)));
                // The halving line, from the ball to the inner ring
                if (d > 0.37f && d < 0.80f) rings = Math.Max(rings, Math.Clamp(1f - (MathF.Abs(v) - 0.013f) / px, 0f, 1f));
                // Wedges between the rings, a point toward the middle
                float turn = (a / (MathF.Tau / 8f) + 8.5f) % 1f - 0.5f, wide = 0.085f * (d - 0.835f) / 0.06f;
                if (d > 0.835f && d < 0.90f) rings = Math.Max(rings, Math.Clamp((wide - MathF.Abs(turn) * 1f) / 0.012f, 0f, 1f));
                // The ball: its band across, and the button in its own ring
                float button = Math.Clamp(1f - (d - 0.085f) / px, 0f, 1f);
                float ball = Ring(0.155f, 0.018f);
                if (d > 0.155f && d < 0.38f) ball = Math.Max(ball, Math.Clamp(1f - (MathF.Abs(v) - 0.024f) / px, 0f, 1f));
                float lit = Math.Max(button, ball);
                // Transparent texels keep the mark's colour so filtering doesn't darken the edges
                var col = lit > rings ? l0 : m0;
                col.W = Math.Max(rings, lit);
                c.SetPixel(x, y, col);
            }
        return c;
    }, repeat: false);

    /// <summary>A soft ring of light (white, in alpha), added on top for glowing rims.</summary>
    public static Texture2D GlowRing => Get("glow_ring", () =>
    {
        const int s = 128;
        var c = new SoftCanvas(s, s);
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
            {
                float u = (x + 0.5f) / s * 2f - 1f, v = (y + 0.5f) / s * 2f - 1f;
                float d = MathF.Sqrt(u * u + v * v);
                float a = MathF.Exp(-MathF.Pow((d - 0.82f) / 0.06f, 2f)) + 0.35f * MathF.Exp(-MathF.Pow((d - 0.82f) / 0.16f, 2f));
                c.SetPixel(x, y, new Vector4(1f, 1f, 1f, Math.Clamp(a, 0f, 1f)));
            }
        return c;
    }, repeat: false);

    /// <summary>Battle water (repeats): a calm blue with soft lighter swells; green carries the foam's breakup.</summary>
    public static Texture2D Water => Get("soft_water", () => Waves(C(58, 118, 190), C(116, 184, 232)), repeat: true);

    /// <summary>The same under the ground, where no sky lies on it: the lake of Lugia's cavern (style guide, "High places", "The stages").</summary>
    public static Texture2D DarkWater => Get("dark_water", () => Waves(C(10, 30, 72), C(36, 92, 158)), repeat: true);

    private static SoftCanvas Waves(Vector4 deep, Vector4 light)
    {
        const int s = 256;
        var c = new SoftCanvas(s, s);
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
            {
                float swell = SoftCanvas.Fbm(x / 64f, y / 32f, 61, 4);
                float n = SoftCanvas.Fbm(x / 16f, y / 16f, 62, 16);
                var col = Vector4.Lerp(deep, light, Math.Clamp((swell - 0.42f) * 2.2f, 0f, 1f) * 0.55f);
                // The shader reads green as noise for the foam's edge, so keep it close to the colour's own green
                col.Y = Math.Clamp(col.Y * (0.9f + n * 0.2f), 0f, 1f);
                c.SetPixel(x, y, col);
            }
        return c;
    }
}
