using System;
using System.Linq;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The Distortion World's own art (style guide, "The Distortion World"): the basalt its islands stand and hang in, what grows
/// on them, what floats about the player and the islands far off. Painted in code, in the field's texels. GPU-free.
/// </summary>
internal static class DistortionArt
{
    private static Color Rgb(int r, int g, int b, int a = 255) => new(r, g, b, a);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static Color Glow(int r, int g, int b) => new(r, g, b, (int)ArtSheet.PublicLight);

    // ------------------------------------------------------------------ the basalt's faces

    // The columns of a face from west to east: how wide each is. They fill 64 texels, and twice that the underside's sheet
    private static readonly int[] Widths = { 7, 9, 8, 6, 10, 8, 9, 7 };
    private static readonly Color Lit = Rgb(112, 106, 146), Body = Rgb(82, 77, 110), Shade = Rgb(58, 53, 82), Seam = Rgb(32, 28, 48);

    // Which column a texel is of, how far across it, and how wide it is
    private static (int Column, int In, int Wide) ColumnAt(int x)
    {
        int turn = Math.DivRem(x, 64, out int at);
        for (int i = 0; ; i++)
        {
            if (at < Widths[i]) return (turn * Widths.Length + i, at, Widths[i]);
            at -= Widths[i];
        }
    }

    private static Color Column(int x, int y, out int column)
    {
        var (i, at, wide) = ColumnAt(x);
        column = i;
        if (at == 0) return Seam;
        // (each is crossed by joints of its own)
        int joint = (y + i * 13) % (17 + i * 5 % 9);
        if (joint == 0) return Seam;
        var col = at <= 2 ? Lit : at >= wide - 2 ? Shade : Body;
        return joint == 1 ? PixelCanvas.Light1(col, 0.12f) : col;
    }

    /// <summary>The face a rim of rock stands on, sixty-four texels wide: a pale brow once, then columns that go on downward.</summary>
    public static PixelCanvas Face()
    {
        var c = new PixelCanvas(32 * NatureArt.RockFaceTiles, NatureArt.FaceCap + NatureArt.FaceBody);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                var col = Column(x, y, out int column);
                int brow = 1 + column * 7 % 3;
                c.SetRaw(x, y, y < brow ? Rgb(150, 146, 186) : y == brow ? Lit : col);
            }
        return c;
    }

    /// <summary>A ledge's drop, in the same columns.</summary>
    public static PixelCanvas LedgeFace()
    {
        var c = new PixelCanvas(64, 12);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, y == 0 ? Rgb(196, 194, 222) : y == 1 ? Rgb(150, 146, 186) : Column(x, y + 3, out _));
        return c;
    }

    /// <summary>How many tiles of an island's edge one width of its underside covers, how many rows it has, and how far down it hangs.</summary>
    public const int UndersideTiles = 4, UndersideRows = 88;
    public const float UndersideDrop = 5.5f;

    /// <summary>
    /// The underside of an island: its columns hanging into the void, each broken off at a depth of its own and darker the
    /// further down, with light in the seams of a few. Below them there is nothing.
    /// </summary>
    public static PixelCanvas Underside()
    {
        const int w = 32 * UndersideTiles, h = UndersideRows;
        var c = new PixelCanvas(w, h);
        // (deep in two places of the sheet's width and shallow between them)
        int Depth(int column)
        {
            float a = column / 16f * MathF.Tau;
            float d = 47f + 17f * MathF.Sin(a * 2f + 0.6f) + 9f * MathF.Sin(a * 3f) + 24f * (Rand(column, 1, 3301) - 0.5f);
            return Math.Clamp((int)d, 20, h - 2);
        }
        for (int x = 0; x < w; x++)
        {
            var (column, at, wide) = ColumnAt(x);
            int depth = Depth(column);
            bool lights = column % 5 == 2;
            for (int y = 0; y <= depth; y++)
            {
                // It ends in a broken point, longer on its lit side
                int short1 = depth - y;
                if (short1 < 6 && at > wide - (6 - short1) * wide / 9) continue;
                if (short1 < 3 && at < 2 - short1) continue;
                var col = Column(x, y, out _);
                float deep = y / (float)h;
                col = PixelCanvas.Mix(col, Rgb(24, 20, 42), MathF.Floor(deep * 5f) / 5f * 0.9f);
                if (y == 0) col = Rgb(196, 194, 222);
                else if (y == 1) col = Rgb(146, 142, 182);
                // A seam with light in it, in a run that fades out
                if (lights && at is 3 or 4 && y > 8 && y < depth - 9 && Rand(column, y / 5, 3303) > 0.35f) col = at == 3 ? Glow(86, 226, 214) : Rgb(66, 112, 136);
                c.SetRaw(x, y, col);
            }
        }
        return c;
    }

    // ------------------------------------------------------------------ water that falls between floors

    /// <summary>A strand of the falling water: two tiles across, four high and repeating that way; two strands side by side, the body of it and the white that runs before it.</summary>
    public const int FallWide = 64, FallHigh = 128;

    public static PixelCanvas Fall()
    {
        var c = new PixelCanvas(FallWide * 2, FallHigh);
        for (int x = 0; x < FallWide; x++)
            for (int y = 0; y < FallHigh; y++)
            {
                // Its sides are ragged, and come round where the sheet repeats
                int ragged = 2 + (int)(2.6f + 2.6f * MathF.Sin(y * MathF.Tau / 64f + (x < 32 ? 0f : 2f)) + 1.4f * MathF.Sin(y * MathF.Tau / 21.33f));
                int side = Math.Min(x, FallWide - 1 - x);
                // Strands two to five texels wide, each at a shade of its own, that shift a texel now and then on their way down
                int strand = (x + (int)(1.5f * MathF.Sin(y * MathF.Tau / 128f + x * 0.4f))) / 3;
                float shade = Rand(strand, 1, 3431), run = ((y + (int)(Rand(strand, 2, 3431) * 128f)) % 128) / 128f;
                if (side >= ragged)
                {
                    var body = shade < 0.3f ? Rgb(48, 40, 118) : shade < 0.62f ? Rgb(66, 56, 150) : shade < 0.86f ? Rgb(92, 82, 184) : Rgb(128, 120, 214);
                    if (side < ragged + 2) body = Rgb(178, 172, 240);
                    c.SetRaw(x, y, body with { A = (byte)(shade < 0.3f ? 205 : 185) });
                }
                // The white before it: long broken streaks, thickest at the sides
                float much = side < ragged + 9 ? 0.5f : 0.26f;
                if (side >= ragged - 1 && Rand(strand, 3, 3431) < much && run < 0.34f + 0.3f * shade)
                    c.SetRaw(FallWide + x, y, run < 0.03f || x % 3 == 2 && shade < 0.5f ? Rgb(178, 172, 240, 200) : Rgb(236, 234, 255, 225));
            }
        return c;
    }

    // ------------------------------------------------------------------ the slabs that carry

    /// <summary>A slab that carries whoever stands on it: its top, a tile of the field's own slab, and under it the face it shows, a clump of columns that ends in points.</summary>
    public const int RaftFace = 40;

    public static PixelCanvas Raft()
    {
        // (a slab, its face, and under them a stone's top with no light in it)
        var c = new PixelCanvas(32, 64 + RaftFace);
        PixelGround.PaintSlab(c, 0, 0);
        for (int y = 0; y < 32; y++)
            for (int x = 0; x < 32; x++)
            {
                int edge = Math.Min(Math.Min(x, 31 - x), Math.Min(y, 31 - y));
                // (its corners are broken off)
                int corner = Math.Min(x, 31 - x) + Math.Min(y, 31 - y);
                if (corner < 4 + (int)(4f * Rand(x / 16, y / 16, 3329))) continue;
                c.SetRaw(x, 32 + RaftFace + y, edge < 2 ? Rgb(214, 212, 236) : Distortion.Floor(x + 900, y + 420) with { A = 255 });
            }
        for (int x = 0; x < 32; x++)
        {
            var column = ColumnAt(x + 32).Column;
            // (its middle columns are the longest)
            int reach = (int)(RaftFace * (0.3f + 0.7f * (1f - MathF.Abs(x - 15.5f) / 16f)) - 7f * Rand(column, 3, 3321));
            for (int y = 0; y < reach; y++) c.SetRaw(x, 32 + y, y == 0 ? Rgb(176, 174, 206) : Column(x + 32, y, out _));
        }
        // (it is drawn with no light on it: in the colours the field's own slab has under the void's)
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < 32; x++)
                if (c.Get(x, y) is { A: > 0 } own) c.SetRaw(x, y, new Color(Math.Min(255, (int)(own.R * 1.12f)), Math.Min(255, (int)(own.G * 1.1f)), Math.Min(255, (int)(own.B * 1.38f)), 255));
        return c;
    }

    // ------------------------------------------------------------------ what floats (one sheet)

    public const int Splinters = 4;
    public const int Width = 256, Height = 64;
    public static Rectangle Splinter(int i) => new(i * 18, 0, 18, 20);
    public static Rectangle Spark(int i) => new(80 + i * 8, 0, 7, 7);
    public static Rectangle Dust(int i) => new(80 + i * 4, 10, 3, 3);
    public static Rectangle Drop => new(92, 10, 3, 5);
    public static Rectangle Shaft => new(100, 0, 26, 52);
    public static Rectangle Rise(int frame, int down) => new(128 + frame * 20 + 2, down * 21, 16, 21);
    public static Rectangle Disc => new(210, 0, 44, 44);
    public static Rectangle Eye => new(96, 0, 3, 3);

    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(Width, Height);
        // Splinters: shards of a column, lit from the left, with a lit seam in two of them
        (int X, int Y, int W, int H, int Lean)[] shards = { (3, 2, 9, 15, 3), (2, 5, 12, 9, -2), (5, 3, 6, 14, 1), (2, 6, 13, 8, 4) };
        for (int i = 0; i < Splinters; i++)
        {
            var (ox, oy, w, h, lean) = shards[i];
            for (int y = 0; y < h; y++)
            {
                float v = (y + 0.5f) / h, half = w / 2f * MathF.Min(1f, MathF.Min(v * 3.2f, (1f - v) * 2.1f)), mid = ox + w / 2f + lean * (v - 0.5f);
                for (int x = (int)(mid - half); x < mid + half; x++)
                {
                    float u = (x + 0.5f - mid) / MathF.Max(1f, half);
                    c.SetRaw(i * 18 + x, oy + y, v < 0.16f ? Rgb(176, 174, 206) : u < -0.25f ? Rgb(132, 126, 166) : u > 0.4f ? Rgb(56, 51, 80) : i % 2 == 0 && MathF.Abs(u - 0.05f) < 0.2f && y % 5 > 1 ? Rgb(110, 236, 222) : Rgb(88, 83, 118));
                }
            }
        }
        Outline(c, new Rectangle(0, 0, 76, 20));
        // Sparks: a cross of light, wide and narrow
        for (int i = 0; i < 2; i++)
        {
            int cx = 83 + i * 8, reach = i == 0 ? 3 : 2;
            for (int d = -reach; d <= reach; d++)
            {
                var col = d == 0 ? Rgb(244, 255, 252) : Math.Abs(d) == 1 ? Rgb(150, 246, 232) : Rgb(90, 214, 210, 190);
                c.SetRaw(cx + d, 3, col); c.SetRaw(cx, 3 + d, col);
            }
        }
        foreach (var (x, y) in new[] { (0, 0), (1, 0), (0, 1), (1, 1) }) { c.SetRaw(80 + x, 10 + y, Rgb(176, 166, 214)); if (x + y < 2) c.SetRaw(84 + x, 10 + y, Rgb(128, 118, 172)); }
        for (int y = 0; y < 5; y++) for (int x = 0; x < 3; x++) if (y > 0 || x == 1) c.SetRaw(92 + x, 10 + y, x == 0 ? Rgb(226, 250, 252) : Rgb(142, 206, 226));
        for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) if (x + y is > 0 and < 4) c.SetRaw(96 + x, y, Rgb(255, 64, 84));
        // The shaft over a way: three steps of light that thin out upward
        for (int y = 0; y < 52; y++)
            for (int x = 0; x < 26; x++)
            {
                float u = MathF.Abs(x + 0.5f - 13f) / 13f, v = 1f - y / 52f;
                float a = (u < 0.45f ? 0.72f : u < 0.75f ? 0.48f : 0.26f) * (1f - v) * (1f - v * 0.3f);
                // (in rows that break up as they rise)
                if (v > 0.5f && ((y / 2 + x / 5) & 1) == 0) a *= 0.55f;
                c.SetRaw(100 + x, y, new Color(140, 244, 232, (int)(a * 255f)));
            }
        // Water climbing: streaks that run up, four frames, three lengths of it, the lowest lost in the dark
        for (int f = 0; f < 4; f++)
            for (int y = 0; y < 63; y++)
                for (int x = 0; x < 16; x++)
                {
                    float fade = y > 34 ? 1f - (y - 34) / 29f : 1f;
                    int edge = 1 + (y / 3 % 2);
                    if (x < edge || x >= 16 - edge) continue;
                    int run = (y + f * 4 + (int)(Rand(x, 0, 3311) * 16f)) % 16;
                    var col = run < 3 && Rand(x, 1, 3311) > 0.35f ? Rgb(226, 250, 252) : run < 7 ? Rgb(146, 206, 228) : Rgb(92, 142, 190);
                    c.SetRaw(130 + f * 20 + x, y, col with { A = (byte)(fade * 225f) });
                }
        for (int y = 0; y < 44; y++)
            for (int x = 0; x < 44; x++)
                if ((x - 21.5f) * (x - 21.5f) + (y - 21.5f) * (y - 21.5f) < 22f * 22f) c.SetRaw(210 + x, y, Color.White);
        return c;
    }

    private static void Outline(PixelCanvas c, Rectangle of)
    {
        var ink = Rgb(28, 24, 44);
        for (int y = (int)of.Y; y < of.Y + of.Height; y++)
            for (int x = (int)of.X; x < of.X + of.Width; x++)
            {
                if (c.Get(x, y).A != 0) continue;
                bool by = false;
                foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) }) { var n = c.Get(x + dx, y + dy); by |= n.A > 200 && !(n.R == ink.R && n.G == ink.G && n.B == ink.B); }
                if (by) c.SetRaw(x, y, ink);
            }
    }

    // ------------------------------------------------------------------ what grows

    /// <summary>How many things the sheet of growths holds, and how large each is.</summary>
    public const int Growths = 8, GrowthWide = 16, GrowthHigh = 24;

    /// <summary>A curled fern, a pale bell and a tuft of thin blades; then crystals, a broken column, a coil and an open eye of a flower.</summary>
    public static PixelCanvas GrowthSheet()
    {
        var c = new PixelCanvas(Growths * GrowthWide, GrowthHigh);
        Color stem = Rgb(58, 92, 116), leaf = Rgb(82, 150, 160), light = Rgb(148, 220, 212), rose = Rgb(196, 108, 190), pale = Rgb(232, 196, 236);
        void P(int look, float x, float y, Color col) { int ix = (int)MathF.Round(x), iy = (int)MathF.Round(y); if (ix is >= 0 and < GrowthWide && iy is >= 0 and < GrowthHigh) c.SetRaw(look * GrowthWide + ix, iy, col); }
        // 0: two fronds that end in a coil
        foreach (var (foot, high, side) in new[] { (6f, 15f, 1), (9f, 9f, -1) })
        {
            for (float t = 0; t < 1f; t += 0.04f) { P(0, foot + side * 1.5f * MathF.Sin(t * 2f), 23 - high * t, stem); P(0, foot + 1 + side * 1.5f * MathF.Sin(t * 2f), 23 - high * t, leaf); }
            float top = 23 - high, ex = foot + side * 1.4f;
            for (float a = 0; a < 9f; a += 0.16f) { float r = 4.1f - a * 0.42f; P(0, ex + side * (3.6f - r * MathF.Cos(a)), top - r * MathF.Sin(a) * 0.95f, a < 3f ? leaf : light); }
        }
        // 1: bells hanging from a bent stalk
        for (float t = 0; t < 1f; t += 0.03f) P(1, 5 + 6f * t * t, 23 - 18f * MathF.Sin(t * 1.9f) / 0.95f * 0.95f, stem);
        foreach (var (bx, by) in new[] { (11, 7), (7, 9) })
            for (int y = 0; y < 5; y++) for (int x = -1 - y / 2; x <= 1 + y / 2; x++) P(1, bx + x, by + y, y == 4 ? pale : x < 0 ? pale : rose);
        // 2: thin blades, every one leaning its own way
        for (int i = 0; i < 7; i++)
        {
            float lean = (i - 3) * 1.7f, high = 7f + 5f * Rand(i, 2, 3321);
            for (float t = 0; t < 1f; t += 0.06f) P(2, 7.5f + (i - 3) * 0.9f + lean * t * t, 23 - high * t, t > 0.7f ? light : i % 2 == 0 ? leaf : stem);
        }
        // 3, 4: crystals, alight from within
        void Crystal(int look, int foot, int high, int half, int lean)
        {
            for (int y = 0; y < high; y++)
            {
                float v = y / (float)high, wide = MathF.Min(half, (1f - v) * half * 2.4f);
                for (int x = (int)-wide; x <= wide; x++)
                    P(look, foot + x + lean * v, 23 - y, x < -wide * 0.2f ? Glow(190, 255, 246) : x > wide * 0.55f ? Rgb(52, 116, 142) : Glow(92, 220, 214));
            }
        }
        Crystal(3, 5, 10, 2, -2); Crystal(3, 11, 8, 2, 2); Crystal(3, 8, 17, 3, 0);
        Crystal(4, 6, 9, 2, -3); Crystal(4, 10, 6, 1, 3);
        // 5: a column's stump with its head broken
        for (int y = 0; y < 13; y++)
            for (int x = 0; x < 9; x++)
                if (y < 13 - (x > 5 ? (x - 5) * 2 : 0)) P(5, 3 + x, 23 - y, y == 12 - (x > 5 ? (x - 5) * 2 : 0) ? Rgb(150, 146, 186) : x < 3 ? Lit : x > 6 ? Shade : Body);
        // 6: a coil of stone standing on nothing but its foot
        for (float a = 0; a < 12f; a += 0.09f) { float r = 6.6f - a * 0.5f; for (int k = 0; k < 2; k++) P(6, 8 - r * MathF.Cos(a), 14 - (r - k) * MathF.Sin(a), k == 0 ? Rgb(128, 122, 164) : Rgb(78, 72, 108)); }
        for (int y = 20; y < 24; y++) for (int x = 6; x < 11; x++) P(6, x, y, x < 8 ? Lit : Shade);
        // 7: a flower that is an eye, red in its heart
        for (int y = 12; y < 24; y++) P(7, 7.5f + MathF.Sin(y * 0.5f), y, stem);
        for (int y = -4; y <= 4; y++)
            for (int x = -7; x <= 7; x++)
            {
                float e = MathF.Abs(x) / 7.4f + MathF.Abs(y) / 4.4f;
                if (e < 1f) P(7, 8 + x, 8 + y, x * x + y * y < 3 ? Rgb(36, 20, 40) : x * x + y * y < 8 ? Glow(255, 88, 110) : e > 0.8f ? rose : pale);
            }
        Outline(c, new Rectangle(0, 0, c.Width, c.Height));
        return c;
    }

    /// <summary>A plain scrap of light, for what is built and glows.</summary>
    public static PixelCanvas Gleam()
    {
        var c = new PixelCanvas(4, 4);
        c.Fill(default);
        for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) c.SetRaw(x, y, Glow(110, 232, 222));
        return c;
    }

    // ------------------------------------------------------------------ the islands far off

    public const int Islands = 6, IslandWide = 168, IslandHigh = 150;
    public static Rectangle Island(int i) => new(i % 3 * IslandWide, i / 3 * IslandHigh, IslandWide, IslandHigh);

    /// <summary>Six islands seen from far: a bare one, a wood, a broken colonnade, stairs that lead nowhere, an arch, and a long reef.</summary>
    public static PixelCanvas IslandSheet()
    {
        var c = new PixelCanvas(IslandWide * 3, IslandHigh * 2);
        (int Half, int Deep, int Hang)[] shapes = { (34, 15, 52), (54, 24, 64), (60, 22, 58), (46, 24, 62), (52, 20, 60), (78, 13, 34) };
        for (int i = 0; i < Islands; i++)
        {
            var at = Island(i);
            int ox = (int)at.X, oy = (int)at.Y, mx = IslandWide / 2, my = 66;
            var (half, deep, hang) = shapes[i];
            // Its outline from above: an oval whose edge wanders
            float Reach(float a) => 0.8f + 0.2f * MathF.Sin(a * 3f + i * 1.7f) * 0.6f + 0.2f * (SoftCanvas.Noise(a * 1.9f + 9f, i * 3f, 3331) - 0.3f);
            bool On(int x, int y)
            {
                float u = (x + 0.5f - mx) / half, v = (y + 0.5f - my) / deep, r = MathF.Sqrt(u * u + v * v);
                float a = MathF.Atan2(v, u);
                return r < Reach(a < 0 ? a + MathF.Tau : a) * (a is > -3.1f and < 3.1f ? 1f : 1f);
            }
            for (int x = 0; x < IslandWide; x++)
            {
                int foot = -1;
                for (int y = 0; y < IslandHigh; y++) if (On(x, y)) foot = y;
                if (foot < 0) continue;
                // What hangs beneath: columns of their own length, longest under the middle
                var (column, along, wide) = ColumnAt((x + i * 23) % 128);
                float u = (x - mx) / (float)half;
                int length = (int)(hang * MathF.Pow(MathF.Max(0f, 1f - MathF.Abs(u) * 0.9f), 0.9f) * (0.55f + 0.6f * Rand(column, i, 3333)));
                for (int k = 1; k <= length && foot + k < IslandHigh; k++)
                {
                    if (length - k < 5 && along > wide - (5 - (length - k))) continue;
                    var col = Column((x + i * 23) % 128, k, out _);
                    c.SetRaw(ox + x, oy + foot + k, PixelCanvas.Mix(col, Rgb(28, 24, 48), MathF.Floor(k / (float)hang * 4f) / 4f * 0.85f));
                }
                for (int y = 0; y <= foot; y++)
                {
                    if (!On(x, y)) continue;
                    bool rim = !On(x - 1, y) || !On(x + 1, y) || !On(x, y + 1) || !On(x, y - 1);
                    c.SetRaw(ox + x, oy + y, rim ? Rgb(176, 174, 206) : PixelCanvas.Mix(Distortion.Floor(x * 2 + i * 400, y * 3), Rgb(120, 116, 150), 0.45f) with { A = 255 });
                }
            }
            switch (i)
            {
                case 1:
                    foreach (var (tx, ty, s) in new[] { (58, 62, 1f), (76, 54, 1.25f), (98, 58, 1.1f), (112, 68, 0.85f), (86, 74, 0.95f) }) Tree(c, ox + tx, oy + ty, s);
                    break;
                case 2:
                    foreach (var (px, py, high) in new[] { (44, 62, 34), (60, 58, 46), (76, 57, 20), (94, 58, 44), (112, 62, 30) }) Pillar(c, ox + px, oy + py, high);
                    // (two of them still carry their lintel)
                    for (int x = 90; x < 122; x++) for (int y = 0; y < 5; y++) if (x < 117 || Rand(x, y, 3341) > 0.4f) c.SetRaw(ox + x, oy + 10 + y + (x > 106 ? 1 : 0), y == 0 ? Rgb(186, 184, 214) : y == 4 ? Shade : Body);
                    break;
                case 3:
                    for (int s = 0; s < 11; s++)
                        for (int y = 0; y < 5 + (10 - s); y++)
                            for (int x = 0; x < 7; x++) c.SetRaw(ox + 60 + s * 5 + x, oy + 62 - s * 5 + y, y < 2 ? Rgb(186, 184, 214) : x == 0 ? Seam : y > 7 ? Shade : Body);
                    break;
                case 4:
                    for (float a = 0; a <= MathF.PI; a += 0.012f)
                        for (int r = 21; r < 30; r++)
                            c.SetRaw(ox + mx + (int)(MathF.Cos(a) * r), oy + 60 - (int)(MathF.Sin(a) * r * 1.35f), r > 27 ? Rgb(176, 174, 206) : r < 23 ? Seam : (int)(a * 9f) % 2 == 0 ? Body : Lit);
                    for (int y = -20; y < 20; y++) for (int x = -12; x <= 12; x++) if (x * x / 144f + y * y / 400f < 1f) { var old = c.Get(ox + mx + x, oy + 42 + y); if (old.A == 0) c.SetRaw(ox + mx + x, oy + 42 + y, x * x / 60f + y * y / 190f < 1f ? Rgb(190, 250, 242) : Rgb(86, 198, 206)); }
                    break;
            }
        }
        return c;
    }

    private static void Tree(PixelCanvas c, int x, int y, float s)
    {
        for (int k = 0; k < 20 * s; k++) for (int w = 0; w < 2; w++) c.SetRaw(x + w + (int)(2.4f * MathF.Sin(k * 0.3f)), y - k, w == 0 ? Lit : Shade);
        foreach (var (up, half, high) in new[] { (15f, 11f, 4f), (21f, 8f, 3.4f), (26f, 4.5f, 2.6f) })
            for (int dy = (int)(-high * s); dy <= high * s; dy++)
                for (int dx = (int)(-half * s); dx <= half * s; dx++)
                {
                    float d = dx * dx / (half * s * half * s) + dy * dy / (high * s * high * s);
                    if (d < 1f) c.SetRaw(x + dx, y - (int)(up * s) + dy, dy < -high * s * 0.25f ? Rgb(112, 190, 192) : dy < high * s * 0.4f ? Rgb(66, 130, 152) : Rgb(54, 72, 118));
                }
    }

    private static void Pillar(PixelCanvas c, int x, int y, int high)
    {
        for (int k = 0; k < high; k++)
            for (int w = -4; w <= 4; w++)
            {
                if (Math.Abs(w) > 3 && k > 3 && k < high - 3) continue;
                if (k > high - 4 && Rand(x + w, k, 3343) > 0.8f) continue;
                c.SetRaw(x + w, y - k, k == high - 1 ? Rgb(186, 184, 214) : w < -1 ? Rgb(146, 142, 180) : w > 1 ? Shade : (w & 1) == 0 ? Lit : Body);
            }
    }

    // ------------------------------------------------------------------ the void's noise

    public const int NoiseSize = 128;

    /// <summary>A soft noise that repeats, its value in red: what the void's program makes its clouds of.</summary>
    public static PixelCanvas Noise()
    {
        var c = new PixelCanvas(NoiseSize, NoiseSize);
        for (int y = 0; y < NoiseSize; y++)
            for (int x = 0; x < NoiseSize; x++)
            {
                float n = 0.55f * SoftCanvas.Noise(x / 16f, y / 16f, 3351, 8) + 0.28f * SoftCanvas.Noise(x / 8f, y / 8f, 3352, 16) + 0.17f * SoftCanvas.Noise(x / 4f, y / 4f, 3353, 32);
                int v = (int)Math.Clamp((n - 0.2f) / 0.6f * 255f, 0f, 255f);
                c.SetRaw(x, y, new Color(v, v, v, 255));
            }
        return c;
    }
}
