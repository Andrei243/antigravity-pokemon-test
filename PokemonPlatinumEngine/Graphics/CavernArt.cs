using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What Lugia's cavern under the Whirl Islands is painted with (style guide, "High places", "Lugia's cavern"): the islet's wet stone
/// and the silver laid in it, the columns of basalt it stands on, the ring of rocks round the pool, the two birds of stone that watch
/// it, crystals, the basin, the water that falls round it all, and the shaft of light that comes down through the roof. The lake
/// itself is a program's (<see cref="Lake"/>). Our own, GPU-free.
/// </summary>
internal static class CavernArt
{
    private const int T = GroundBaker.ArtTile;
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static readonly Color Clear = new(0, 0, 0, 0);
    private static readonly int[] Bayer = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
    private static float Dither(int x, int y) => (Bayer[(y & 3) * 4 + (x & 3)] + 0.5f) / 16f;
    private static int Mod(int a, int n) => (a % n + n) % n;

    private static float Noise(float x, float y, int salt)
    {
        int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y);
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3f - 2f * fx);
        fy = fy * fy * (3f - 2f * fy);
        float a = Rand(ix, iy, salt), b = Rand(ix + 1, iy, salt), c = Rand(ix, iy + 1, salt), d = Rand(ix + 1, iy + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
    }

    /// <summary>The cavern's stone, wet and blue with the light that comes off the water, and the silver in it.</summary>
    public static readonly Tone Slate = Tone.Of(112, 130, 156, 148, 170, 192, 78, 92, 124);
    public static readonly Tone Silver = Tone.Of(176, 200, 218, 228, 242, 248, 118, 142, 172);
    private static readonly Color SlateDeep = Rgb(42, 50, 82), Ink = Rgb(26, 30, 56);
    /// <summary>The light in its water and its crystals.</summary>
    public static readonly Color Glow = Rgb(112, 226, 250), Moon = Rgb(186, 220, 255);

    // ------------------------------------------------------------------ the islet

    // Great flags of no shape in particular, fitted to one another: how far a texel is from the nearest seam, and whose it is
    private static (float Seam, int Stone) Flag(int x, int y)
    {
        const float cell = 27f;
        int cx = (int)MathF.Floor(x / cell), cy = (int)MathF.Floor(y / cell);
        float first = 1e9f, second = 1e9f;
        int stone = 0;
        for (int j = -1; j <= 1; j++)
            for (int i = -1; i <= 1; i++)
            {
                float px = (cx + i + 0.18f + 0.64f * Rand(cx + i, cy + j, 6601)) * cell, py = (cy + j + 0.18f + 0.64f * Rand(cx + i, cy + j, 6603)) * cell;
                float d = MathF.Sqrt((x - px) * (x - px) + (y - py) * (y - py) * 1.25f);
                if (d < first) { second = first; first = d; stone = (cx + i) * 131 + cy + j; }
                else if (d < second) second = d;
            }
        return (second - first, stone);
    }

    public static Color Floor(Summit plan, int x, int y)
    {
        float tx = (x + 0.5f) / T, tz = (y + 0.5f) / T, dx = x + 0.5f - Summit.DeepX * T, dz = y + 0.5f - Summit.BasinZ * T;
        // The two flights of steps, a lip of silver on each tread
        foreach (int row in new[] { 24, 35 })
            if (tx is >= 16f and < 17f && tz >= row && tz < row + 2)
            {
                int v = Mod(y, 8);
                return v == 0 ? Silver.Light : v == 1 ? Slate.Light : v == 7 ? SlateDeep : v == 6 ? Slate.Dark : Mix(Slate.Base, Slate.Light, 0.3f * Rand(x / 5, y / 8, 6605));
            }
        var (seam, stone) = Flag(x, y);
        float tone = Rand(stone, 1, 6607), wear = Noise(x / 24f, y / 18f, 6609) * 0.6f + Noise(x / 7f, y / 6f, 6611) * 0.4f;
        var col = Mix(Slate.Base, tone < 0.5f ? Slate.Dark : Slate.Light, MathF.Abs(tone - 0.5f) * 0.9f);
        if (wear > 0.62f) col = Mix(col, Slate.Light, 0.4f); else if (wear < 0.36f) col = Mix(col, Slate.Dark, 0.4f);
        if (seam < 1.5f) col = Mix(SlateDeep, Ink, 0.3f); else if (seam < 2.6f) col = Mix(col, Slate.Light, 0.55f);
        // Water stands in the low places, and the light of the roof in it
        float low = Noise(x / 34f, y / 22f, 6613) * 0.75f + Noise(x / 10f, y / 8f, 6615) * 0.25f;
        if (low > 0.66f)
            col = low < 0.68f ? Mix(SlateDeep, col, 0.3f) : low > 0.76f && Mod(x + y * 2, 23) < 7 && Mod(y, 5) == 0 ? Rgb(190, 232, 244) : Mix(Rgb(58, 108, 158), Rgb(92, 160, 200), Math.Clamp((low - 0.68f) * 7f + (Dither(x, y) - 0.5f) * 0.3f, 0f, 1f));

        // Silver laid in the upper court: waves that run in a ring round the basin, and out of it to the north and the south the two
        // long feathers of a wing
        if (tz is >= 26f and < 35f)
        {
            float r = MathF.Sqrt(dx * dx + dz * dz), a = MathF.Atan2(dx, -dz);
            var laid = Inlay(dx, dz, r, a);
            if (laid is { } silver && Noise(x / 6f, y / 6f, 6617) > 0.16f) col = silver;
        }
        // The south side is the cavern's own rock, and the mouth of the way out in it, a kerb of silver to either side, going into the dark
        if (tz >= 38.1f)
        {
            float off = MathF.Abs(tx - Summit.DeepX);
            if (off < 1.5f)
            {
                if (off > 1.26f) col = Mix(Silver.Base, Silver.Dark, off > 1.4f ? 0.6f : 0f);
                return Mix(col, SouthDark, (tz - 39.1f) * 0.55f + (Dither(x, y) - 0.5f) * 0.16f);
            }
            col = Mix(col, SouthDark, (tz - 38.5f) * 0.95f + (Noise(x / 20f, y / 9f, 6619) - 0.5f) * 0.5f + (Dither(x, y) - 0.5f) * 0.2f);
            if (tz >= 38.8f) return col;
        }
        return Rimmed(plan, x, y, col);
    }

    // (what the lake's program paints the rock with past its south shore)
    private static readonly Color SouthDark = Rgb(4, 6, 14);

    private static Color? Inlay(float dx, float dz, float r, float a)
    {
        // (the ring: two lines, and between them crests that all lean one way)
        if (r is > 74f and < 76.2f || r is > 97f and < 99.2f) return Silver.Base;
        if (r is > 78f and < 95f)
        {
            // (scales of the sea: each a fan of two arcs, a pearl at the heart of it)
            float turn = (a / MathF.Tau + 1f) * 18f, f = (turn - MathF.Floor(turn) - 0.5f) * MathF.Tau * 86f / 18f, fan = MathF.Sqrt(f * f + (r - 79f) * (r - 79f));
            return fan < 2.4f ? Silver.Light : fan is > 5.6f and < 7.4f ? Silver.Base : fan is > 11.4f and < 13.6f ? Silver.Light : null;
        }
        // (the feathers: a shaft, and barbs that sweep back from it)
        float along = MathF.Abs(dz) - 50f, side = MathF.Abs(dx);
        if (along is < 0f or > 88f || r < 101f) return null;
        float wide = 15f * MathF.Pow(MathF.Max(0f, 1f - along / 90f), 0.55f);
        if (side > wide) return null;
        if (side < 1.1f) return Silver.Light;
        if (side > wide - 1.3f) return Silver.Base;
        return Mod((int)MathF.Floor(along - side * 0.9f), 6) < 2 ? Mix(Silver.Base, Silver.Dark, 0.35f) : null;
    }

    // The islet's broken edge: lit where it turns to the shaft of light, dark where it turns away
    private static Color Rimmed(Summit plan, int x, int y, Color col)
    {
        for (int d = 1; d <= 3; d++)
        {
            if (plan.AtTexel(x - d, y) == 0 || plan.AtTexel(x, y - d) == 0) return d < 3 ? Mix(col, Silver.Light, d == 1 ? 0.75f : 0.35f) : col;
            if (plan.AtTexel(x + d, y) == 0 || plan.AtTexel(x, y + d) == 0) return Mix(col, SlateDeep, d == 1 ? 0.8f : 0.45f);
        }
        return col;
    }

    /// <summary>What the islet stands on: columns of basalt side by side, each with its own height of light, wet and green with algae where the water laps.</summary>
    public static PixelCanvas Cliff()
    {
        var c = new PixelCanvas(SummitArt.CliffWide, SummitArt.CliffDeep);
        int from = 0, k = 0;
        while (from < c.Width)
        {
            int wide = Math.Min(c.Width - from, 11 + (int)(8f * Rand(k, 0, 6621)));
            if (c.Width - from - wide < 9) wide = c.Width - from;
            float face = Rand(k, 1, 6623);
            int cut = (int)(7f * Rand(k, 2, 6625));
            for (int i = 0; i < wide; i++)
                for (int y = 0; y < c.Height; y++)
                {
                    int x = from + i;
                    // three faces of a six-sided column: lit, plain, dark
                    float u = (i + 0.5f) / wide;
                    var col = u < 0.3f ? Mix(Slate.Base, Slate.Light, 0.35f + 0.3f * face) : u < 0.72f ? Mix(Slate.Dark, Slate.Base, 0.3f + 0.4f * face) : Mix(SlateDeep, Slate.Dark, 0.35f);
                    if (i == 0) col = Ink;
                    else if (i == 1) col = Mix(col, Silver.Base, 0.35f);
                    // (joints across it, where it was laid down in courses)
                    int joint = Mod(y + k * 17 + (u < 0.3f ? 1 : u < 0.72f ? 0 : 2), 31 + (int)(Rand(k, 3, 6627) * 14f));
                    if (y > cut + 2 && joint == 0) col = Ink; else if (y > cut + 2 && joint == 1) col = Mix(col, Slate.Light, 0.4f);
                    if (y < cut) col = Mix(col, Slate.Light, 0.5f); else if (y == cut) col = SlateDeep;
                    // water runs down it in threads
                    if (Noise(x / 2.2f, k, 6629) > 0.8f && Noise(x, y / 9f, 6631) > 0.36f) col = Mix(col, Rgb(150, 208, 228), 0.55f);
                    float wet = (y - 42f - 5f * Noise(x / 9f, 1f, 6633)) / 16f;
                    if (wet > 0f) col = Mix(col, Rgb(34, 92, 118), Math.Clamp(wet * 0.55f + (Dither(x, y) - 0.5f) * 0.25f, 0f, 0.6f));
                    c.SetRaw(x, y, col);
                }
            from += wide;
            k++;
        }
        return c;
    }

    // ------------------------------------------------------------------ what stands

    // A body made of rounded limbs, lit from the upper left: (x0, y0, r0) to (x1, y1, r1), how far forward it stands, and its tone
    private readonly record struct Limb(float X0, float Y0, float R0, float X1, float Y1, float R1, float Near, int Hue = 0);

    private static void Model(PixelCanvas c, Limb[] limbs, Func<int, float, int, int, Color> tone, bool turned, int inkEdge = 1)
    {
        int w = c.Width, h = c.Height;
        var front = new float[w, h];
        var what = new int[w, h];
        var lit = new float[w, h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                front[x, y] = float.MinValue;
                what[x, y] = -1;
                for (int i = 0; i < limbs.Length; i++)
                {
                    var l = limbs[i];
                    float px = x + 0.5f, py = y + 0.5f, ax = l.X1 - l.X0, ay = l.Y1 - l.Y0, len = MathF.Max(0.001f, ax * ax + ay * ay);
                    float t = Math.Clamp(((px - l.X0) * ax + (py - l.Y0) * ay) / len, 0f, 1f), ox = px - l.X0 - ax * t, oy = py - l.Y0 - ay * t, r = l.R0 + (l.R1 - l.R0) * t, d = ox * ox + oy * oy;
                    if (d > r * r) continue;
                    float z = MathF.Sqrt(r * r - d);
                    if (z + l.Near <= front[x, y]) continue;
                    front[x, y] = z + l.Near;
                    what[x, y] = i;
                    float side = turned ? -ox : ox;
                    lit[x, y] = (-0.5f * side - 0.62f * oy + 0.6f * z) / MathF.Max(0.5f, r);
                }
            }
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int at = turned ? w - 1 - x : x;
                int i = what[x, y];
                if (i < 0) { c.SetRaw(at, y, Clear); continue; }
                bool edge = false, crease = false;
                foreach (var (ex, ey) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                {
                    int nx = x + ex, ny = y + ey;
                    if (nx < 0 || ny < 0 || nx >= w || ny >= h || what[nx, ny] < 0) edge |= ny < h;
                    else if (what[nx, ny] != i && front[nx, ny] - front[x, y] > 1.3f) crease = true;
                }
                c.SetRaw(at, y, edge && inkEdge > 0 ? Ink : crease ? SlateDeep : tone(limbs[i].Hue, lit[x, y], x, y));
            }
    }

    private static Color StoneTone(int hue, float lit, int x, int y)
    {
        lit += (Dither(x, y) - 0.5f) * 0.1f + 0.16f * (Noise(x / 4f, y / 4f, 6641) - 0.5f);
        if (hue == 1) return lit > 0.72f ? Color.White : lit > 0.4f ? Silver.Light : lit > 0.08f ? Silver.Base : Silver.Dark;
        return lit > 0.78f ? Silver.Base : lit > 0.48f ? Slate.Light : lit > 0.14f ? Slate.Base : lit > -0.2f ? Slate.Dark : SlateDeep;
    }

    /// <summary>A rock of the ring round the pool, one of four, foam about its foot.</summary>
    public const int RockWide = 40, RockHigh = 38, RockKinds = 4;

    public static void PaintRock(PixelCanvas c, int kind)
    {
        Limb[] limbs = kind switch
        {
            0 => new Limb[] { new(13, 30, 9, 16, 15, 5, 0), new(24, 31, 9, 23, 20, 6, 2), new(31, 33, 6, 32, 27, 4, 3) },
            1 => new Limb[] { new(18, 30, 10, 20, 9, 5, 0), new(29, 32, 7, 28, 22, 4, 3), new(10, 33, 6, 9, 28, 4, 3) },
            2 => new Limb[] { new(12, 31, 8, 11, 22, 6, 1), new(25, 30, 10, 27, 14, 5, 0), new(19, 33, 6, 19, 29, 4, 5) },
            _ => new Limb[] { new(20, 31, 11, 19, 20, 8, 0), new(31, 33, 5, 31, 30, 4, 3), new(8, 34, 4, 8, 31, 3, 3) }
        };
        Model(c, limbs, StoneTone, turned: false);
        // (split down into columns, as all the rock here is, and wet at the foot of it)
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                var at = c.Get(x, y);
                bool foam = y > c.Height - 5 && MathF.Abs(x - c.Width / 2f) < 17f - 1.2f * (y - c.Height + 5) && Noise(x / 2.5f, y / 1.6f, 6643 + kind) > 0.42f;
                if (at.A == 0) { if (foam && y > c.Height - 4) c.SetRaw(x, y, Rgb(206, 238, 246)); continue; }
                if (Mod(x + (int)(3f * Noise(kind, y / 12f, 6645)), 7) == 0 && y > 12) at = Mix(at, SlateDeep, 0.55f);
                if (y > c.Height - 11) at = Mix(at, Rgb(30, 84, 112), 0.25f + 0.05f * (y - c.Height + 11));
                c.SetRaw(x, y, foam ? Rgb(222, 246, 250) : at);
            }
    }

    /// <summary>A bird of the sea in stone, its wings folded and its crest laid back, that watches the pool from a plinth in the water.</summary>
    public const int BirdWide = 50, BirdHigh = 84;

    public static void PaintBird(PixelCanvas c, bool turned)
    {
        var limbs = new Limb[]
        {
            // the plinth, its foot in the water
            new(12, 79, 6, 38, 79, 6, -4), new(14, 73, 5, 36, 73, 5, -3),
            // tail, body, breast
            new(14, 62, 6, 6, 72, 2.5f, -1), new(23, 58, 12, 26, 44, 10, 0), new(29, 52, 9, 30, 42, 7, 2),
            // neck in a swan's line, head and beak
            new(29, 40, 7, 33, 28, 5, 1), new(33, 28, 5, 31, 18, 4.5f, 1), new(31, 17, 5.2f, 35, 15, 4.4f, 2), new(37, 16, 3, 43, 19, 1.1f, 2),
            // the crest: two plates that sweep back over the neck
            new(30, 14, 2.6f, 19, 5, 1.1f, 3, 1), new(28, 17, 2.2f, 17, 13, 1, 3, 1),
            // the wing folded along it, a long feather over the next
            new(23, 46, 7, 20, 56, 6, 6), new(19, 52, 4.4f, 9, 70, 1.6f, 7, 1), new(22, 54, 4.4f, 14, 73, 1.6f, 8, 1), new(25, 56, 4.2f, 20, 74, 1.5f, 9, 1),
            // its feet
            new(26, 69, 3, 30, 71, 2, 4)
        };
        Model(c, limbs, StoneTone, turned);
        int ex = turned ? c.Width - 1 - 35 : 35;
        foreach (var (ox, oy) in new[] { (0, 14), (turned ? 1 : -1, 14), (0, 15) }) c.SetRaw(ex + ox, oy, Glow);
        for (int y = c.Height - 7; y < c.Height; y++)
            for (int x = 3; x < c.Width - 3; x++)
                if (Noise(x / 2.5f, y / 1.6f, 6649) > 0.5f - 0.05f * (y - c.Height + 7) && (y > c.Height - 4 || c.Get(x, y).A != 0)) c.SetRaw(x, y, Rgb(206, 238, 246));
                else if (c.Get(x, y).A != 0) c.SetRaw(x, y, Mix(c.Get(x, y), Rgb(30, 84, 112), 0.4f));
    }

    /// <summary>A cluster of crystals, one of three: clear, with the light of the water in them.</summary>
    public const int CrystalWide = 36, CrystalHigh = 48, CrystalKinds = 3;

    public static void PaintCrystal(PixelCanvas c, int kind)
    {
        for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, Clear);
        (float Foot, float Top, float High, float Half)[] spears = kind switch
        {
            0 => new[] { (25f, 31f, 27f, 4f), (12f, 6f, 30f, 4.4f), (19f, 20f, 44f, 6f), (28f, 30f, 14f, 3f), (9f, 5f, 12f, 3f) },
            1 => new[] { (13f, 10f, 38f, 5.4f), (23f, 28f, 32f, 5f), (18f, 18f, 20f, 4.6f), (29f, 33f, 15f, 3f) },
            _ => new[] { (23f, 25f, 40f, 5.6f), (13f, 7f, 26f, 4.6f), (17f, 15f, 17f, 4f), (30f, 34f, 20f, 3.2f), (8f, 3f, 11f, 2.6f) }
        };
        Color pale = Rgb(226, 250, 255), light = Rgb(150, 222, 244), mid = Rgb(84, 162, 214), dark = Rgb(50, 98, 172), deep = Rgb(36, 56, 122);
        foreach (var (foot, top, high, half) in spears)
            for (int y = 0; y < c.Height; y++)
                for (int x = 0; x < c.Width; x++)
                {
                    float v = (c.Height - y - 0.5f) / high;
                    if (v is < 0f or > 1f) continue;
                    float mid0 = foot + (top - foot) * v, point = v > 0.78f ? (1f - v) / 0.22f : 1f, wide = half * (0.72f + 0.28f * v) * point, d = x + 0.5f - mid0;
                    if (MathF.Abs(d) > wide) continue;
                    float u = d / MathF.Max(0.6f, half);
                    var col = v > 0.78f ? u < 0.1f ? pale : light : u < -0.3f ? light : u < 0.34f ? mid : dark;
                    if (MathF.Abs(u + 0.3f) < 0.14f && v > 0.12f) col = pale;
                    if (MathF.Abs(d) > wide - 0.9f) col = u < 0f ? Mix(col, pale, 0.35f) : deep;
                    if (v < 0.16f) col = Mix(col, deep, 0.5f);
                    c.SetRaw(x, y, col);
                }
    }

    /// <summary>The top of the basin: a rim of silver, and in it water that turns and never spills.</summary>
    public static void PaintBasin(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float dx = x + 0.5f - c.Width / 2f, dy = y + 0.5f - c.Height / 2f, r = MathF.Sqrt(dx * dx + dy * dy), edge = c.Width / 2f;
                int rim = Math.Min(Math.Min(x, y), Math.Min(c.Width - 1 - x, c.Height - 1 - y));
                var col = Mix(Slate.Base, Slate.Light, 0.3f + 0.4f * Rand(x / 9, y / 9, 6651));
                if (rim == 0) col = Silver.Light; else if (rim == 1) col = Slate.Light;
                float ring = edge - 7f;
                if (r < ring)
                {
                    float arm = MathF.Atan2(dy, dx) / MathF.Tau * 4f + 1.9f * MathF.Log(r + 4f) , f = arm - MathF.Floor(arm);
                    col = r > ring - 1.2f ? Ink : r > ring - 4f ? dx + dy < 0f ? Silver.Light : Silver.Base : r > ring - 5.4f ? SlateDeep
                        : r < 3.4f ? Rgb(16, 40, 84) : f < 0.13f ? Rgb(214, 246, 252) : f < 0.36f ? Rgb(112, 196, 226) : f < 0.66f ? Rgb(56, 132, 190) : Rgb(32, 82, 148);
                }
                c.SetRaw(x, y, col);
            }
    }

    public static void PaintCourse(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                bool seam = Mod(x + 9, 22) == 0;
                c.SetRaw(x, y, y == 0 ? Silver.Light : y == c.Height - 1 ? Ink : seam ? SlateDeep : Mod(x + 9, 22) == 1 ? Slate.Light : Mix(Slate.Dark, Slate.Base, 0.5f + 0.5f * Rand((x + 9) / 22, y / 7, 6653)));
            }
    }

    // ------------------------------------------------------------------ the water that falls, and the light

    /// <summary>The falls: threads of water side by side, as wide as the cavern and the same again every <see cref="FallsDeep"/> texels down.</summary>
    public const int FallsWide = 640, FallsDeep = 128;

    public static PixelCanvas Falls()
    {
        var c = new PixelCanvas(FallsWide, FallsDeep);
        Color foam = Rgb(236, 250, 255), light = Rgb(164, 216, 238), mid = Rgb(92, 158, 204), deep = Rgb(48, 98, 158), dark = Rgb(28, 58, 112);
        int from = 0, k = 0;
        while (from < c.Width)
        {
            int wide = Math.Min(c.Width - from, 1 + (int)(4f * Rand(k, 0, 6661)));
            float body = Noise(from / 23f, 1f, 6663) * 0.7f + 0.3f * Rand(k, 1, 6665);
            int off = (int)(FallsDeep * Rand(k, 2, 6667)), twice = Rand(k, 3, 6669) < 0.5f ? 1 : 2;
            for (int x = from; x < from + wide; x++)
                for (int y = 0; y < c.Height; y++)
                {
                    float v = Mod(y * twice + off + (x - from), FallsDeep) / (float)FallsDeep, t = body + (v < 0.2f ? 0.42f : v < 0.46f ? 0.18f : v < 0.74f ? 0f : -0.2f);
                    c.SetRaw(x, y, t > 0.98f ? foam : t > 0.7f ? light : t > 0.44f ? mid : t > 0.2f ? deep : dark);
                }
            from += wide;
            k++;
        }
        return c;
    }

    /// <summary>The sheet of what hangs in the cavern's air: the shaft of light and a drop of spray.</summary>
    public static readonly SummitPiece Beam = new(0, 0, 232, 420), Drop = new(236, 0, 2, 4);
    public const int SheetWide = 244, SheetHigh = 424;

    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(SheetWide, SheetHigh);
        for (int y = 0; y < SheetHigh; y++) for (int x = 0; x < SheetWide; x++) c.SetRaw(x, y, Clear);
        for (int y = 0; y < Beam.H; y++)
            for (int x = 0; x < Beam.W; x++)
            {
                // (it comes down from the upper left, wider the lower it is, in leaves of light with darker air between)
                float v = y / (float)(Beam.H - 1), mid = 62f + 70f * v, half = 26f + 56f * v, u = (x + 0.5f - mid) / half;
                if (MathF.Abs(u) >= 1f) continue;
                float leaf = 0.62f + 0.38f * MathF.Sin(u * 9f + 1.3f) * MathF.Cos(u * 4.1f), soft = MathF.Min(1f, (1f - MathF.Abs(u)) * 2.6f), foot = MathF.Min(1f, (1f - v) * 7f), a = leaf * soft * foot * (0.55f + 0.45f * v);
                float stepped = MathF.Floor(a * 7f + Dither(x, y)) / 7f;
                if (stepped > 0f) c.SetRaw(x, y, new Color((byte)255, (byte)255, (byte)255, (byte)(stepped * 255f)));
            }
        for (int y = 0; y < Drop.H; y++) for (int x = 0; x < Drop.W; x++) c.SetRaw(Drop.X + x, Drop.Y + y, Color.White);
        return c;
    }

    /// <summary>How far each eighth of a tile of the cavern is from whatever stands out of its water (in red, nought to two tiles), for the foam about it.</summary>
    public static PixelCanvas Shore(Summit plan)
    {
        const int per = Summit.Cells, reach = 2 * per;
        int w = plan.Width * per, h = plan.Height * per;
        var c = new PixelCanvas(w, h);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float best = 2f, rock = 2f;
                // (under the ground itself there is none, or it would show wherever two slopes don't quite meet)
                if (plan.At(x, y) != 0) best = 0.6f;
                else
                    for (int j = -reach; j <= reach; j++)
                        for (int i = -reach; i <= reach; i++)
                            if (i * i + j * j < best * best * per * per && plan.At(x + i, y + j) != 0) best = MathF.Sqrt(i * i + j * j) / per;
                foreach (var (sx, sz, _) in plan.Stones)
                {
                    float dx = (x + 0.5f) / per - sx, dz = ((y + 0.5f) / per - sz + 0.1f) * 1.5f;
                    rock = MathF.Min(rock, MathF.Max(0f, MathF.Sqrt(dx * dx + dz * dz) - 0.4f));
                }
                // (red, from whatever is nearest; green, from a rock: the water breaks white on the rocks alone)
                byte v = (byte)Math.Clamp(MathF.Min(best, rock) * 127.5f, 0f, 255f), g = (byte)Math.Clamp(rock * 127.5f, 0f, 255f);
                c.SetRaw(x, y, new Color(v, g, v, (byte)255));
            }
        return c;
    }

    // ------------------------------------------------------------------ the lake

    /// <summary>The foot of the falls at a place across the cavern: a horseshoe round the pool (the program has the same line).</summary>
    public static float FallsAt(float x) => 11.2f + 6.4f * MathF.Pow(MathF.Min(1f, MathF.Abs(x - Summit.DeepX) / FallsHalf), 3.2f);

    /// <summary>Half the cavern's width where the water falls.</summary>
    public const float FallsHalf = 9.9f;

    /// <summary>
    /// The lake under the Whirl Islands, painted texel by texel where it lies: dark but where the shaft of light falls on the pool,
    /// rings that go out from whoever rests there, three whirlpools that turn for ever, foam about every rock and along the foot of
    /// the falls, and whatever stands by it mirrored in it; past the falls and the islet's south side, the rock of the cavern.
    /// </summary>
    public const string Lake = @"#version 330
in vec2 fragTexCoord;
in vec4 fragColor;
uniform sampler2D texture0;
uniform sampler2D shore;
uniform sampler2D mirrored;
uniform vec3 eye;
uniform vec3 ahead;
uniform vec3 across;
uniform vec3 up;
uniform float plane;
uniform float lean;
uniform float time;
uniform float lord;
uniform float still;
uniform vec3 heart;
uniform vec2 extent;
uniform vec4 mirror;
uniform mat4 mirrorVP;
out vec4 finalColor;

float Bayer(vec2 p)
{
    ivec2 i = ivec2(mod(p, 4.0));
    int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
    return (float(m[i.y * 4 + i.x]) + 0.5) / 16.0;
}

vec3 Tone(float k)
{
    vec3 c[8] = vec3[8](vec3(0.022, 0.040, 0.100), vec3(0.032, 0.076, 0.168), vec3(0.046, 0.130, 0.252), vec3(0.070, 0.216, 0.364), vec3(0.118, 0.344, 0.500), vec3(0.246, 0.530, 0.660), vec3(0.540, 0.790, 0.860), vec3(0.870, 0.970, 0.990));
    return c[int(clamp(k, 0.0, 7.0))];
}

void main()
{
    vec2 ndc = vec2(fragTexCoord.x, 1.0 - fragTexCoord.y) * 2.0 - 1.0;
    vec3 way = ahead + across * ndc.x + up * ndc.y;
    // (across the picture it lies as the field's straightening lays whatever is at its height)
    float deep = (plane - eye.y) / way.y;
    vec3 world = eye + (ahead + up * ndc.y) * deep + across * ndc.x * (deep + lean);
    vec2 t = floor(world.xz * 32.0), p = (t + 0.5) / 32.0;
    float grain = Bayer(t) - 0.5, tick = floor(time * 10.0) / 10.0;

    // The rock of the cavern: behind the falls, and south of the islet
    float off = min(1.0, abs(p.x - heart.x) / heart.z), foot = 11.2 + 6.4 * pow(off, 3.2), aside = max(0.0, abs(p.x - heart.x) - heart.z), south = 39.25 + 0.5 * texture(texture0, vec2(p.x / 9.0, 0.3)).r + 0.05 * pow(max(0.0, abs(p.x - 16.5) - 6.0), 1.5);
    // (past the falls the shore goes on as rock, in coves)
    foot += min(1.0, aside * 1.5) * (1.9 * texture(texture0, vec2(p.x / 6.5, 0.7)).g - 0.3 - 0.16 * aside);
    bool wall = p.y < foot;
    if (wall || p.y > south)
    {
        float r1 = texture(texture0, p / 7.0).r, r2 = texture(texture0, p / 2.3 + 0.4).g, k = floor((r1 * 0.7 + r2 * 0.5) * 5.0 + grain * 0.5);
        float gone = wall ? smoothstep(2.0, 0.0, foot - p.y - 3.0) * 0.5 : smoothstep(2.6, 0.0, p.y - south);
        vec3 rock = mix(vec3(0.020, 0.026, 0.058), vec3(0.082, 0.104, 0.170), clamp(k / 5.0, 0.0, 1.0)) * (0.35 + 0.65 * gone);
        if (!wall && p.y < south + 0.12 || wall && aside > 0.0 && p.y > foot - 0.12) rock = vec3(0.16, 0.24, 0.34);
        finalColor = vec4(rock, 1.0);
        return;
    }

    vec2 to = p - heart.xy;
    float r = length(to * vec2(1.0, 1.1));
    float beam = exp(-r * r / 17.0) * (0.84 + 0.36 * lord), near = smoothstep(19.0, 5.0, length((p - vec2(16.5, 25.0)) * vec2(1.0, 0.66)));
    // Light that the surface gathers in lines on what lies under it
    vec2 run = vec2(tick * 0.021, tick * 0.013) * still;
    float n0 = texture(texture0, p / 10.5 + run).r, n1 = texture(texture0, p / 3.9 + run * 2.0).r, n2 = texture(texture0, p / 3.1 - run.yx * 2.4).g;
    float net = smoothstep(0.90, 1.0, 1.0 - abs(n1 - n2) * 2.3);
    float level = 0.9 + 1.5 * near + 2.5 * beam + (n0 - 0.5) * 2.0 + net * (0.12 + 0.3 * near + 1.1 * beam);

    // Rings that go out from the heart of the pool, stronger while its master rests there
    float ring = smoothstep(0.80, 1.0, sin(r * 5.2 - tick * (1.5 + 0.9 * lord))) * exp(-r / 6.5) * smoothstep(0.5, 1.3, r);
    level += ring * (0.9 + 1.9 * lord);

    // The whirlpools the islands are named for
    vec3 whirl[3] = vec3[3](vec3(5.6, 26.6, 3.4), vec3(27.6, 29.6, 3.7), vec3(4.2, 35.2, 2.3));
    bool foam = false;
    for (int i = 0; i < 3; i++)
    {
        vec2 o = (p - whirl[i].xy) * vec2(1.0, 1.0);
        float d = length(o), big = whirl[i].z;
        if (d > big) continue;
        float in_ = 1.0 - d / big, a = atan(o.y, o.x) / 6.2831853, arm = fract(a * 3.0 + 1.5 * log(d + 0.22) + tick * 0.34 * still + (texture(texture0, p / 5.0).r - 0.5) * 0.5);
        level = mix(level, 1.2 + (arm < 0.30 ? 3.0 : arm < 0.52 ? 1.7 : 0.3), smoothstep(0.0, 0.45, in_));
        if (arm < 0.11 * smoothstep(0.02, 0.5, in_) && d > 0.4) foam = true;
        if (d < 0.42 + 0.08 * sin(a * 18.0 + tick)) { level = d < 0.3 ? 0.0 : 1.0; foam = false; }
        else if (d < 0.56) level = 5.0;
    }

    // Foam: where the water lands, and about whatever stands in it
    float land = p.y - foot, froth = texture(texture0, vec2(p.x / 1.9, p.y / 1.5 - tick * 0.34)).g;
    if (aside > 0.0) land += 9.0;
    if (land < 0.34 + 0.9 * froth * froth + 0.1 * grain) foam = true;
    else if (land < 3.6) level += smoothstep(0.55, 1.0, sin(land * 6.5 - tick * 3.4 + froth * 3.0)) * 2.4 * (1.0 - land / 3.6);
    vec2 edges = texture(shore, p / extent).rg * 2.0;
    float edge = edges.r, lap = 0.05 * sin(tick * 1.4 + p.x * 2.0 + p.y * 1.3);
    if (edges.g < 0.13 + lap) foam = true;
    else if (edge < 0.16 + lap) level += 1.9;
    else if (abs(edge - 0.34 - lap * 2.0) < 0.035 && texture(texture0, p / 2.1 + 0.2).r > 0.46) level += 2.2;
    else if (edge < 0.7) level += 0.5;

    float k = floor(clamp(level + grain * 0.5, 0.0, foam ? 7.0 : 6.0));
    vec3 color = foam ? mix(Tone(6.0), Tone(7.0), step(0.52, froth + grain * 0.3)) * (0.66 + 0.34 * clamp(near + beam, 0.0, 1.0)) : Tone(k);

    // What stands by it, mirrored, each row of it pushed about a little
    if (mirror.x > 0.5 && !foam)
    {
        float swell = floor(1.4 * sin(tick * 1.5 + t.y * 0.8) + 0.5);
        vec3 at = vec3((t.x + swell + 0.5) / 32.0, mirror.y, (t.y + 0.5) / 32.0);
        vec4 m = mirrorVP * vec4(at, 1.0);
        float under = m.w + at.y * mirror.z + mirror.w;
        vec2 uv = vec2(m.x / under, m.y / m.w) * 0.5 + 0.5;
        if (m.w > 0.0 && uv.x >= 0.0 && uv.y >= 0.0 && uv.x <= 1.0 && uv.y <= 1.0)
        {
            vec4 seen = texture(mirrored, uv);
            color = mix(color, mix(seen.rgb, color, 0.3) * 0.9, seen.a * 0.62 * (k > 4.5 ? 0.45 : 1.0));
        }
    }
    // Sparks of light on it, gone as soon as seen
    vec2 cell = floor(t / 9.0), in9 = t - cell * 9.0;
    vec3 seed = texelFetch(texture0, ivec2(mod(cell * vec2(17.0, 31.0) + floor(tick * 1.25 + texelFetch(texture0, ivec2(mod(cell, 256.0)), 0).r * 9.0) * vec2(7.0, 3.0), 256.0)), 0).rgb;
    if (seed.b > 0.97 - 0.09 * min(1.0, beam + 0.3 * near) && in9 == floor(seed.rg * 8.0)) color = mix(color, vec3(0.9, 0.98, 1.0), 0.35 + 0.6 * clamp(beam + 0.5 * near, 0.0, 1.0));
    finalColor = vec4(color, 1.0);
}";
}
