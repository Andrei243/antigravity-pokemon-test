using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A picture of the summit's sheet: where it lies on it, in texels.</summary>
internal readonly record struct SummitPiece(int X, int Y, int W, int H)
{
    public Rectangle Source => new(X, Y, W, H);
    public float Wide => W / (float)GroundBaker.ArtTile;
    public float High => H / (float)GroundBaker.ArtTile;
}

/// <summary>
/// What is painted for Mt. Coronet's summit beside its floor (style guide, "Spear Pillar"): the cliff its plateau stands on, the
/// gate at its head, and the sheet of what floats about it: pieces of the temple that never fell, crystals, tablets with a sign
/// each, peaks out of the sea of clouds, and clouds. Our own, and GPU-free.
/// </summary>
internal static class SummitArt
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    // The mountain's rock, from the light to the dark, and the haze its foot goes into
    private static readonly Color[] Rock = { Rgb(196, 202, 222), Rgb(150, 156, 186), Rgb(116, 120, 156), Rgb(86, 88, 126), Rgb(62, 62, 98) };
    private static readonly Color Haze = Rgb(176, 192, 226), Snow = Rgb(212, 222, 240), SnowShade = Rgb(180, 193, 220);
    /// <summary>The temple's dressed stone.</summary>
    public static readonly Tone Stone = Tone.Of(178, 180, 194, 214, 217, 228, 122, 126, 156);
    public static readonly Tone Gold = Tone.Of(214, 186, 118, 244, 226, 170, 146, 118, 74);

    private static float Noise(float x, float y, int salt, int around = 0)
    {
        int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y);
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3f - 2f * fx);
        fy = fy * fy * (3f - 2f * fy);
        int W(int v) => around > 0 ? (v % around + around) % around : v;
        float a = Rand(W(ix), iy, salt), b = Rand(W(ix + 1), iy, salt), c = Rand(W(ix), iy + 1, salt), d = Rand(W(ix + 1), iy + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
    }

    private static readonly int[] Bayer = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
    private static float Dither(int x, int y) => (Bayer[(y & 3) * 4 + (x & 3)] + 0.5f) / 16f;

    // ------------------------------------------------------------------ the cliff

    /// <summary>The cliff under the plateau's edge: how many texels it is long before it comes round again, and deep.</summary>
    public const int CliffWide = 256, CliffDeep = 224;

    /// <summary>
    /// The side of the plateau over the clouds: the slabs' own edge, two courses of the temple's footing with stones gone from them,
    /// and the mountain's rock in tall broken facets, snow on its shelves, its foot lost in the haze and ending in points.
    /// </summary>
    public static PixelCanvas Cliff()
    {
        var c = new PixelCanvas(CliffWide, CliffDeep);
        for (int y = 0; y < CliffDeep; y++)
            for (int x = 0; x < CliffWide; x++)
            {
                // How deep it goes here, in points
                float point = 150f + 70f * Noise(x / 32f, 0f, 5301, CliffWide / 32) + 10f * Rand(x / 5, 0, 5303);
                if (y > point) { c.SetRaw(x, y, new Color(0, 0, 0, 0)); continue; }
                Color col;
                if (y < 9)
                {
                    // The slabs' edge
                    bool joint = (x + 11) % 32 == 0;
                    col = y == 0 ? Stone.Light : y >= 7 ? Mix(Stone.Dark, Rock[4], y == 8 ? 0.8f : 0.3f) : joint ? Stone.Dark : Mix(Stone.Base, Stone.Dark, 0.12f + 0.2f * Rand(x / 32, 1, 5305));
                }
                else
                {
                    // Broken facets, each leaning its own way
                    int block = (int)MathF.Floor((x + 7f * Noise(0f, y / 17f, 5307)) / 13f) % (CliffWide / 13 + 1);
                    float ledge = Noise(x / 32f, y / 11f, 5309, CliffWide / 32), face = Noise(block * 1.7f, y / 40f, 5311) * 0.6f + Noise(x / 8f, y / 21f, 5313, CliffWide / 8) * 0.4f;
                    int tone = Math.Clamp((int)(face * 5.2f), 0, 4);
                    col = Rock[tone];
                    if (ledge > 0.66f && Noise(x / 32f, (y - 1) / 11f, 5309, CliffWide / 32) <= 0.66f) col = Snow;
                    else if (ledge > 0.66f && Noise(x / 32f, (y - 3) / 11f, 5309, CliffWide / 32) <= 0.66f) col = SnowShade;
                    // The footing: two courses of dressed blocks, with the rock showing where one has gone
                    if (y < 41)
                    {
                        int course = (y - 9) / 16, v = (y - 9) % 16, run = x + course * 13, stone = run / 26 % (CliffWide / 26 + 1), u = run % 26;
                        if (Rand(stone, course, 5315) > (course == 0 ? 0.16f : 0.42f))
                        {
                            var body = Mix(Stone.Base, Stone.Dark, 0.3f + 0.35f * Rand(stone, course, 5317));
                            col = u == 25 || v == 15 ? Rock[4] : v == 0 || u == 0 ? Mix(body, Stone.Light, 0.5f) : v == 14 || u == 24 ? Mix(body, Rock[3], 0.5f) : body;
                        }
                        else if (v < 4) col = Rock[4];
                    }
                    // Into the haze, the deeper the paler
                    float far = Math.Clamp((y - 60f) / 130f, 0f, 1f);
                    col = Mix(col, Haze, far * 0.72f);
                }
                // Its foot goes out in a scatter of texels
                float left = (point - y) / 14f;
                if (left < 1f && left < Dither(x, y)) { c.SetRaw(x, y, new Color(0, 0, 0, 0)); continue; }
                c.SetRaw(x, y, col);
            }
        return c;
    }

    /// <summary>The root of a slab that has come away from the floor, laid whole across the slab however wide it is; its first rows are the slab's own edge.</summary>
    public const int RootWide = 64, RootDeep = 44, RootEdge = 7;

    /// <summary>A loose slab's side: its dressed edge and the rough stone it tore away with, in points.</summary>
    public static PixelCanvas Root()
    {
        var c = new PixelCanvas(RootWide, RootDeep);
        for (int y = 0; y < RootDeep; y++)
            for (int x = 0; x < RootWide; x++)
            {
                float across = MathF.Abs(x + 0.5f - RootWide / 2f) / (RootWide / 2f), point = RootEdge + 1f + 35f * MathF.Pow(1f - across, 0.8f) * (0.55f + 0.45f * Noise(x / 9f, 0f, 5421));
                if (y > point) { c.SetRaw(x, y, new Color(0, 0, 0, 0)); continue; }
                float face = Noise((x + y * 0.3f) / 10f, y / 12f, 5423) * 0.7f + x / (float)RootWide * 0.3f;
                c.SetRaw(x, y, y == 0 ? Stone.Light : y < 7 ? Mix(Stone.Base, Stone.Dark, y > 5 ? 0.7f : 0.25f) : Rock[Math.Clamp((int)(face * 5f + y / 60f), 1, 4)]);
            }
        return c;
    }

    // ------------------------------------------------------------------ columns

    /// <summary>How many sides a column has, and how many texels wide each is painted.</summary>
    public const int Sides = 12, SideWide = 8;

    /// <summary>A column's skin, side by side: hollow flutes, a joint at every drum, a band of signs in gold, and where it has stood in the weather longest, snow.</summary>
    public static void PaintShaft(PixelCanvas c, int salt, bool band)
    {
        int h = c.Height;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int u = x % SideWide, side = x / SideWide, drum = (h - 1 - y) / 34, v = (h - 1 - y) % 34;
                var body = Mix(Stone.Base, Stone.Dark, 0.1f + 0.22f * Rand(drum, salt, 5321));
                var col = u == 0 ? Mix(body, Stone.Light, 0.75f) : u == 1 ? Mix(body, Stone.Light, 0.3f) : u is 3 or 4 ? Mix(body, Stone.Dark, 0.62f) : u is 2 or 5 ? Mix(body, Stone.Dark, 0.3f) : body;
                if (v == 33) col = Rock[3];
                else if (v == 32) col = Mix(col, Stone.Light, 0.4f);
                else if (v == 0) col = Mix(col, Rock[3], 0.35f);
                // Chips out of the flutes' edges
                if (u is 0 or 7 && Rand(x, y / 3, 5323 + salt) < 0.06f) col = Mix(body, Stone.Dark, 0.5f);
                // A streak of damp down a side here and there
                if (Rand(side, salt, 5325) < 0.2f && Noise(x / 3f, y / 24f, 5327) > 0.6f) col = Mix(col, Rock[3], 0.22f);
                c.SetRaw(x, y, col);
            }
        if (!band) return;
        // The band: a collar of night blue between two gold rings, and a sign on every other side
        int top = (int)(h * 0.3f);
        for (int y = 0; y < 22 && top + y < h; y++)
            for (int x = 0; x < c.Width; x++)
            {
                var col = y is 0 or 1 or 20 or 21 ? (y is 0 or 20 ? Gold.Light : Gold.Base) : Rgb(64, 72, 118);
                if (y is > 3 and < 18 && SummitFloor.Glyph((x / (SideWide * 2) + salt) % 11, x % (SideWide * 2) - 7.5f, y - 10.5f, 6f)) col = Rgb(176, 206, 244);
                c.SetRaw(x, top + y, col);
            }
    }

    /// <summary>The broken top of a column: rough stone in rings, pale where it parted.</summary>
    public static void PaintBreak(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float n = Noise(x / 4f, y / 4f, 5331);
                c.SetRaw(x, y, n > 0.62f ? Stone.Light : n > 0.4f ? Stone.Base : n > 0.24f ? Mix(Stone.Base, Stone.Dark, 0.6f) : Stone.Dark);
            }
    }

    /// <summary>The top of a dressed block, its rim lit and snow lying on it.</summary>
    public static void PaintTop(PixelCanvas c, int salt)
    {
        int w = c.Width, h = c.Height;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int rim = Math.Min(Math.Min(x, y), Math.Min(w - 1 - x, h - 1 - y));
                float n = Noise(x / 7f, y / 6f, 5333 + salt);
                c.SetRaw(x, y, rim == 0 ? Stone.Light : n > 0.68f ? Mix(Snow, SnowShade, 0.6f) : n > 0.63f ? Mix(SnowShade, Stone.Base, 0.4f) : rim == 1 ? Mix(Stone.Base, Stone.Light, 0.3f) : Stone.Base);
            }
    }

    // ------------------------------------------------------------------ the gate

    /// <summary>The gate's picture, and the middle and the inner edge of its ring on it, in texels from its top left.</summary>
    public const int GateWide = 236, GateHigh = 196;
    public static readonly Vector2 GateMiddle = new(118f, 92f);
    public const float GateInner = 60f, GateOuter = 84f;

    /// <summary>A ring of stone stood on end on three steps, a stone gone from its crown and its two halves carved, one with time's signs, the other with space's; and before it on either side a spear of stone.</summary>
    public static void PaintGate(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float dx = x + 0.5f - GateMiddle.X, dy = y + 0.5f - GateMiddle.Y, r = MathF.Sqrt(dx * dx + dy * dy);
                if (r < GateInner || r >= GateOuter) continue;
                float turn = MathF.Atan2(dx, -dy) / MathF.Tau, stones = (turn + 0.5f) * 20f, f = stones % 1f;
                int stone = (int)stones;
                // (the crown's stone hangs over its gap, two texels off its neighbours)
                bool crown = stone is 11 or 12;
                if (crown && (r < GateInner + 5f || f is < 0.1f or > 0.9f && stone == (f < 0.5f ? 11 : 12))) continue;
                bool time = dx < 0f;
                var body = Mix(Stone.Base, time ? Rgb(112, 142, 196) : Rgb(190, 138, 178), 0.34f);
                body = Mix(body, Stone.Dark, 0.18f * Rand(stone, 3, 5341));
                float across = (r - GateInner) / (GateOuter - GateInner);
                Color col;
                if (across is > 0.3f and < 0.72f)
                {
                    col = Rgb(60, 66, 110);
                    float u = (f - 0.5f) * (MathF.Tau * 72f / 20f), v = 72f - r;
                    if (SummitFloor.Glyph(stone * 7 % 11, u, v, 5f)) col = time ? Rgb(168, 212, 255) : Rgb(255, 188, 232);
                }
                else if (across is > 0.25f and < 0.77f) col = across is < 0.27f or > 0.75f ? Gold.Light : Gold.Base;
                // Round, as the light falls on it: bright above and to the left, dark under and within
                else
                {
                    float lit = (-dy * (across > 0.5f ? 1f : -1f) - dx * 0.5f * (across > 0.5f ? 1f : -1f)) / r;
                    col = Mix(body, lit > 0f ? Stone.Light : Rock[3], MathF.Abs(lit) * 0.62f);
                }
                if (f * (MathF.Tau * r / 20f) < 1.2f) col = Rock[3];
                if (r >= GateOuter - 1.2f || r < GateInner + 1.2f) col = Mix(col, Rock[4], 0.75f);
                // Snow on its shoulders
                if (across > 0.77f && dy < -34f && Noise(x / 9f, y / 9f, 5343) > 0.36f) col = across > 0.9f ? Snow : SnowShade;
                c.SetRaw(x, y, col);
            }
        // What is left of the steps it stands on
        foreach (var (half, top, tall) in new[] { (46, 168, 10), (64, 177, 10), (82, 186, 10) })
            for (int y = top; y < top + tall; y++)
                for (int x = (int)GateMiddle.X - half; x < (int)GateMiddle.X + half; x++)
                {
                    int v = y - top, run = x + top * 7;
                    if (v > 1 && (x < (int)GateMiddle.X - half + 6 || x >= (int)GateMiddle.X + half - 6) && Rand(x / 3, top, 5345) < 0.4f) continue;
                    c.SetRaw(x, y, v == 0 ? Stone.Light : v == 1 ? Mix(Stone.Light, Stone.Base, 0.5f) : v >= tall - 2 || run % 24 == 0 ? Stone.Dark : Mix(Stone.Base, Stone.Dark, 0.2f * Rand(run / 24, top, 5347)));
                }
        Spear(c, 20, 40, h - 1, Rgb(112, 168, 236), Rgb(196, 230, 255));
        Spear(c, w - 21, 52, h - 1, Rgb(232, 132, 196), Rgb(255, 212, 240));
    }

    // A spear of stone: a shaft of two faces that narrows to its point, a jewel in its blade
    private static void Spear(PixelCanvas c, int cx, int top, int foot, Color jewel, Color shine)
    {
        for (int y = top; y <= foot; y++)
        {
            int d = y - top, blade = 44;
            float half = d < blade ? 2f + d * 0.27f : d < blade + 6 ? 8f : d > foot - top - 12 ? 15f : 10f + (d - blade) * 0.02f;
            for (int x = (int)MathF.Ceiling(cx - half); x <= (int)MathF.Floor(cx + half); x++)
            {
                int u = x - cx;
                var col = u < 0 ? Mix(Stone.Base, Stone.Light, 0.5f) : Mix(Stone.Base, Stone.Dark, 0.55f);
                if (MathF.Abs(u) > half - 1.2f) col = Rock[4];
                else if (d is >= 44 and < 50) col = d == 44 ? Gold.Light : d == 49 ? Gold.Dark : Gold.Base;
                else if (d > foot - top - 12) col = d == foot - top - 11 ? Stone.Light : Mix(col, Stone.Base, 0.5f);
                else if (d > blade && (d - blade) % 28 == 27) col = Rock[3];
                else if (d > blade + 12 && d < blade + 30 && SummitFloor.Glyph(cx % 11, u, d - blade - 21f, 6f)) col = shine;
                if (d is > 16 and < 36 && MathF.Abs(u) + MathF.Abs(d - 26) * 0.55f < 5.5f) col = MathF.Abs(u) + MathF.Abs(d - 26) * 0.55f > 4.2f ? Gold.Dark : u + (d - 26) * 0.4f < 0 ? shine : jewel;
                c.SetRaw(x, y, col);
            }
        }
    }

    // ------------------------------------------------------------------ the sheet

    public const int SheetWide = 512, SheetHigh = 640;

    public static readonly SummitPiece[] Islets = { new(0, 0, 120, 132), new(122, 0, 96, 104), new(220, 0, 72, 76) };
    public static readonly SummitPiece[] Shards = { new(294, 0, 30, 28), new(326, 0, 24, 30), new(352, 0, 36, 24), new(390, 0, 22, 20), new(414, 0, 28, 22), new(444, 0, 18, 24) };
    /// <summary>A crystal turning: eight frames of a turn, for time's, space's and the heart's.</summary>
    public const int CrystalFrames = 8;
    public static SummitPiece Crystal(int hue, int frame) => new((hue * CrystalFrames + frame) * 21, 134, 20, 46);
    /// <summary>A tablet by its sign, and the sign alone, white, for its light.</summary>
    public const int Signs = 11;
    public static SummitPiece Tablet(int sign) => new(sign * 27, 182, 26, 38);
    public static SummitPiece Sign(int sign) => new(sign * 27, 222, 26, 38);
    public static readonly SummitPiece[] Puffs = { new(0, 262, 168, 60), new(170, 262, 150, 52), new(322, 262, 188, 66) };
    public static readonly SummitPiece[] Peaks = { new(0, 330, 200, 130), new(202, 330, 150, 104), new(354, 330, 156, 120) };
    public static readonly SummitPiece Glint = new(300, 182, 9, 9), Mote = new(311, 182, 3, 3), Soft = new(300, 194, 64, 64);
    /// <summary>The mouth of a rift, in white and greys for its colour to be laid on.</summary>
    public const int RiftFrames = 6;
    public static SummitPiece Rift(int frame) => new(164 + frame * 50, 464, 48, 168);
    /// <summary>A bubble of bent space, and the ring of light a crystal stands in.</summary>
    public static readonly SummitPiece Bubble = new(0, 464, 24, 24), Halo = new(26, 464, 48, 20);

    /// <summary>The pieces a battle's stage shows, by themselves: the islets, and the peaks (whose place on the strip is theirs on the sheet, moved up by the first one's row).</summary>
    public const int AfloatWide = 292, AfloatHigh = 132, PeaksWide = 510, PeaksHigh = 130;

    /// <summary>A part of the sheet as a picture of its own.</summary>
    public static PixelCanvas Part(int x, int y, int w, int h)
    {
        var all = Sheet();
        var c = new PixelCanvas(w, h);
        for (int v = 0; v < h; v++) for (int u = 0; u < w; u++) c.SetRaw(u, v, all.Get(x + u, y + v));
        return c;
    }

    /// <summary>The gate's mouth at one moment, in greys.</summary>
    public static PixelCanvas Mouth(int wide)
    {
        var c = new PixelCanvas(wide, wide);
        PaintWhirl(c, new SummitPiece(0, 0, wide, wide), 0f, grey: true);
        return c;
    }

    public static PixelCanvas Gate()
    {
        var c = new PixelCanvas(GateWide, GateHigh);
        PaintGate(c);
        return c;
    }

    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(SheetWide, SheetHigh);
        Islet(c, Islets[0], 62, 46, 0);
        Islet(c, Islets[1], 50, 34, 1);
        Islet(c, Islets[2], 30, 22, 2);
        for (int i = 0; i < Shards.Length; i++) Shard(c, Shards[i], i);
        for (int hue = 0; hue < 3; hue++)
            for (int f = 0; f < CrystalFrames; f++) PaintCrystal(c, Crystal(hue, f), hue, f);
        for (int s = 0; s < Signs; s++)
        {
            PaintTablet(c, Tablet(s), s);
            var at = Sign(s);
            for (int y = 0; y < at.H; y++)
                for (int x = 0; x < at.W; x++)
                    if (SummitFloor.Glyph(s, x - 12.5f, y - 18f, 8f)) c.SetRaw(at.X + x, at.Y + y, Color.White);
        }
        for (int i = 0; i < Puffs.Length; i++) Puff(c, Puffs[i], i);
        for (int i = 0; i < Peaks.Length; i++) Peak(c, Peaks[i], i);
        for (int y = 0; y < 9; y++)
            for (int x = 0; x < 9; x++)
            {
                int a = Math.Abs(x - 4), b = Math.Abs(y - 4);
                if (a * b == 0 && a + b <= 4) c.SetRaw(Glint.X + x, Glint.Y + y, new Color(255, 255, 255, 255 - (a + b) * 46));
                else if (a == 1 && b == 1) c.SetRaw(Glint.X + x, Glint.Y + y, new Color(255, 255, 255, 120));
            }
        for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) c.SetRaw(Mote.X + x, Mote.Y + y, new Color(255, 255, 255, x == 1 && y == 1 ? 255 : x == 1 || y == 1 ? 190 : 70));
        for (int y = 0; y < Soft.H; y++)
            for (int x = 0; x < Soft.W; x++)
            {
                float r = MathF.Sqrt((x - 31.5f) * (x - 31.5f) + (y - 31.5f) * (y - 31.5f)) / 32f, a = MathF.Max(0f, 1f - r);
                c.SetRaw(Soft.X + x, Soft.Y + y, new Color((byte)255, (byte)255, (byte)255, (byte)(a * a * 255f)));
            }
        for (int y = 0; y < Bubble.H; y++)
            for (int x = 0; x < Bubble.W; x++)
            {
                float dx = x - 11.5f, dy = y - 11.5f, r = MathF.Sqrt(dx * dx + dy * dy);
                if (r is > 9.4f and < 11.4f) c.SetRaw(Bubble.X + x, Bubble.Y + y, new Color(255, 255, 255, dx + dy < 0f ? 230 : 130));
                else if (r < 9.4f) c.SetRaw(Bubble.X + x, Bubble.Y + y, new Color(255, 255, 255, dx < -3f && dy < -3f && r > 5.5f ? 200 : 26));
            }
        for (int y = 0; y < Halo.H; y++)
            for (int x = 0; x < Halo.W; x++)
            {
                float r = MathF.Sqrt((x - 23.5f) * (x - 23.5f) / (23.5f * 23.5f) + (y - 9.5f) * (y - 9.5f) / (9.5f * 9.5f));
                if (r is > 0.8f and < 0.98f) c.SetRaw(Halo.X + x, Halo.Y + y, new Color(255, 255, 255, 210));
            }
        for (int f = 0; f < RiftFrames; f++) PaintRift(c, Rift(f), f);
        return c;
    }

    // A piece of the plateau that never fell: a stretch of floor with what stands on it, over a root of rock. The floor is an
    // ellipse seen from the camera's height
    private static void Islet(PixelCanvas c, SummitPiece p, int floor, int half, int kind)
    {
        int cx = p.W / 2, flat = Math.Max(7, half / 4);
        for (int y = 0; y < p.H; y++)
            for (int x = 0; x < p.W; x++)
            {
                float dx = x + 0.5f - cx, jag = 4f * (Noise(x / 6f, kind * 9f, 5351) - 0.5f);
                // Its root: narrowing to points
                float deep = (p.H - floor - 4) * (0.45f + 0.55f * Noise(x / 11f, kind * 5f + 2f, 5353)) * MathF.Pow(MathF.Max(0f, 1f - MathF.Abs(dx) / (half + jag)), 0.62f);
                float rim = floor + flat * MathF.Sqrt(MathF.Max(0f, 1f - dx * dx / (half * (float)half)));
                if (y >= rim && y < rim + deep && MathF.Abs(dx) < half)
                {
                    float face = Noise((x + y * 0.3f) / 7f, y / 15f, 5355 + kind) * 0.75f + (dx / half * 0.5f + 0.5f) * 0.25f + (y - rim) / 190f;
                    var col = y < rim + 6 ? (y < rim + 1 ? Stone.Light : Mix(Stone.Base, Stone.Dark, 0.35f)) : Rock[Math.Clamp((int)(face * 5f), 0, 4)];
                    c.SetRaw(p.X + x, p.Y + y, y >= rim + 6 ? Mix(col, Haze, Math.Clamp((y - rim - 20f) / 60f, 0f, 0.45f)) : col);
                }
                float e = dx * dx / (half * (float)half) + (y - floor) * (y - floor) / (float)(flat * flat);
                if (e < 1f)
                {
                    float n = Noise(x / 8f, y / 5f, 5357 + kind);
                    bool seam = (x + (y - floor) / 2 + 400) % 20 == 0 || (y - floor + 40) % 8 == 0;
                    c.SetRaw(p.X + x, p.Y + y, n > 0.6f ? (n > 0.64f ? Snow : SnowShade) : seam ? Mix(Stone.Base, Rock[3], 0.6f) : Mix(Stone.Base, Stone.Light, 0.18f));
                }
            }
        // What stands on it
        if (kind == 0) { Pillar(c, p, cx - 12, floor + 2, 15, 54, true); Pillar(c, p, cx + 22, floor + 4, 13, 24, false); }
        else if (kind == 1) Pillar(c, p, cx + 4, floor + 2, 15, 28, false);
    }

    private static void Pillar(PixelCanvas c, SummitPiece p, int cx, int foot, int wide, int tall, bool whole)
    {
        for (int y = foot - tall; y < foot; y++)
            for (int x = cx - wide / 2; x <= cx + wide / 2; x++)
            {
                int v = foot - 1 - y, u = x - (cx - wide / 2);
                if (!whole && v > tall - 7 && v > tall - 7 + 6f * Rand(u / 3, tall, 5361)) continue;
                var col = u == 0 || u == wide - 1 ? Rock[3] : u % 4 == 1 ? Stone.Light : u % 4 == 3 ? Mix(Stone.Base, Stone.Dark, 0.7f) : Stone.Base;
                if (u > wide * 0.62f) col = Mix(col, Stone.Dark, 0.5f);
                if (v % 15 == 14) col = Rock[3];
                c.SetRaw(p.X + x, p.Y + y, col);
            }
        void Slab(int half, int top, int high)
        {
            for (int y = top; y < top + high; y++)
                for (int x = cx - half; x <= cx + half; x++) c.SetRaw(p.X + x, p.Y + y, y == top ? Stone.Light : y == top + high - 1 || x == cx + half || x == cx - half ? Rock[3] : Mix(Stone.Base, Stone.Dark, x > cx + half / 3 ? 0.45f : 0.1f));
        }
        Slab(wide / 2 + 4, foot - 5, 6);
        if (whole) Slab(wide / 2 + 4, foot - tall - 6, 7);
    }

    private static void Shard(PixelCanvas c, SummitPiece p, int i)
    {
        for (int y = 0; y < p.H; y++)
            for (int x = 0; x < p.W; x++)
            {
                float u = (x + 0.5f) / p.W * 2f - 1f, v = (y + 0.5f) / p.H * 2f - 1f;
                // (a lump with flat faces: the nearest of seven sides)
                float edge = 0f;
                for (int k = 0; k < 7; k++)
                {
                    float a = (k + 0.4f * Rand(i, k, 5363)) / 7f * MathF.Tau;
                    edge = MathF.Max(edge, (MathF.Cos(a) * u + MathF.Sin(a) * v) / (0.76f + 0.2f * Rand(i, k, 5365)));
                }
                if (edge >= 1f) continue;
                bool top = v < -0.18f + 0.3f * u;
                var col = edge > 0.86f ? Rock[4] : top ? (Noise(x / 5f, y / 4f, 5367 + i) > 0.5f ? Snow : Stone.Light) : u < 0.1f ? Stone.Base : Mix(Stone.Dark, Rock[3], 0.3f);
                c.SetRaw(p.X + x, p.Y + y, col);
            }
    }

    // A crystal like a spear's head, turning: three faces seen at once, their edges going round
    private static void PaintCrystal(PixelCanvas c, SummitPiece p, int hue, int frame)
    {
        var (dark, mid, light) = hue switch
        {
            0 => (Rgb(42, 96, 186), Rgb(86, 168, 244), Rgb(190, 232, 255)),
            1 => (Rgb(168, 52, 138), Rgb(244, 124, 206), Rgb(255, 214, 242)),
            _ => (Rgb(186, 138, 72), Rgb(248, 214, 142), Rgb(255, 248, 220))
        };
        float turn = frame / (float)CrystalFrames * MathF.Tau / 4f;
        for (int y = 0; y < p.H; y++)
        {
            float v = y < 30 ? y / 30f : (p.H - 1 - y) / (float)(p.H - 31), half = 8.6f * v;
            for (int x = 0; x < p.W; x++)
            {
                float u = x + 0.5f - p.W / 2f;
                if (MathF.Abs(u) > half) continue;
                // Three of its faces are turned this way, parted by two edges that go round with it
                float e0 = -MathF.Cos(turn) * half * 0.62f, e1 = MathF.Sin(turn) * half * 0.9f + half * 0.1f;
                var col = u < e0 ? light : u < e1 ? mid : dark;
                if (y >= 30) col = Mix(col, dark, 0.35f);
                if (MathF.Abs(u) > half - 1.1f) col = Mix(dark, Rgb(30, 24, 70), 0.45f);
                else if (MathF.Abs(u - e1) < 0.7f) col = Mix(light, Color.White, 0.6f);
                c.SetRaw(p.X + x, p.Y + y, col);
            }
        }
    }

    private static void PaintTablet(PixelCanvas c, SummitPiece p, int sign)
    {
        for (int y = 0; y < p.H; y++)
            for (int x = 0; x < p.W; x++)
            {
                // A slab with its corners cut, a gold rim within it and the sign carved in its middle
                int ax = Math.Min(x, p.W - 1 - x), ay = Math.Min(y, p.H - 1 - y);
                if (ax + ay < 5) continue;
                int rim = Math.Min(Math.Min(ax, ay), (ax + ay - 5) * 3 / 4);
                var col = rim == 0 ? Rock[4] : rim == 1 ? (x < p.W / 2 || y < 6 ? Stone.Light : Stone.Dark) : rim == 3 ? (x + y < 30 ? Gold.Light : Gold.Dark) : rim == 2 ? Stone.Base : Rgb(92, 100, 146);
                if (SummitFloor.Glyph(sign, x - 12.5f, y - 18f, 8f)) col = Rgb(224, 236, 255);
                c.SetRaw(p.X + x, p.Y + y, col);
            }
    }

    // A bank of cloud: balls of it heaped on a level foot, lit from the upper left, its foot going out in a scatter
    private static void Puff(PixelCanvas c, SummitPiece p, int kind)
    {
        int balls = 9 + kind * 2;
        for (int y = 0; y < p.H; y++)
            for (int x = 0; x < p.W; x++)
            {
                float best = -1f, lit = 0f;
                for (int b = 0; b < balls; b++)
                {
                    float t = (b + 0.5f) / balls, r = p.H * (0.2f + 0.3f * MathF.Sin(t * MathF.PI) * (0.6f + 0.4f * Rand(b, kind, 5371)));
                    float bx = 14f + t * (p.W - 28f) + 6f * (Rand(b, kind, 5373) - 0.5f), by = p.H * 0.66f - r * 0.55f * Rand(b, kind, 5375);
                    float dx = (x + 0.5f - bx) / r, dy = (y + 0.5f - by) / r, d = 1f - dx * dx - dy * dy;
                    if (d <= 0f) continue;
                    float z = MathF.Sqrt(d) * r;
                    if (z > best) (best, lit) = (z, -dx * 0.42f - dy * 0.8f + MathF.Sqrt(d) * 0.42f);
                }
                if (best < 0f) continue;
                float foot = (p.H - y) / (p.H * 0.5f);
                float tone = lit + (Dither(x, y) - 0.5f) * 0.22f;
                byte v = tone > 0.72f ? (byte)255 : tone > 0.42f ? (byte)238 : tone > 0.12f ? (byte)216 : (byte)192;
                c.SetRaw(p.X + x, p.Y + y, new Color(v, (byte)Math.Min(255, v + 5), (byte)Math.Min(255, v + 16), Steps(foot)));
            }
    }

    // How much of a picture is left toward its foot, where it goes into the mist: five steps
    private static byte Steps(float left) => (byte)(Math.Clamp(MathF.Floor(left * 6f) / 5f, 0f, 1f) * 255f);

    // A summit out of the clouds: ridges that run down from its point, snow above, blue rock below, its foot in the haze
    private static void Peak(PixelCanvas c, SummitPiece p, int kind)
    {
        float top = p.W * (0.4f + 0.16f * kind * 0.7f);
        for (int x = 0; x < p.W; x++)
        {
            float away = MathF.Abs(x - top) / (x < top ? top : p.W - top);
            float crest = p.H * (0.04f + 0.9f * MathF.Pow(away, 0.82f)) + 9f * (Noise(x / 7f, kind * 3f, 5381) - 0.5f) + 16f * (Noise(x / 23f, kind * 7f, 5383) - 0.5f) * MathF.Min(1f, away * 4f);
            for (int y = Math.Max(0, (int)crest); y < p.H; y++)
            {
                float down = y - crest, left = (p.H - y) / (p.H * 0.4f);
                // The ridge that runs down toward the viewer parts the lit face from the dark
                float ridge = top + (y - p.H * 0.04f) * (0.16f - 0.2f * kind) + 11f * (Noise(y / 9f, kind * 4f, 5385) - 0.5f);
                bool lit = x < ridge;
                float gully = Noise((x + (lit ? y : -y) * 0.7f) / 9f, y / 26f, 5387 + kind), snow = 1f - y / (p.H * 0.78f) + (gully - 0.5f) * 0.9f;
                var col = snow > 0.1f ? (lit ? (gully > 0.64f ? SnowShade : Snow) : gully > 0.6f ? Rgb(150, 166, 212) : Rgb(168, 184, 224)) : lit ? (gully > 0.5f ? Rock[1] : Rock[2]) : gully > 0.5f ? Rock[3] : Mix(Rock[3], Rock[2], 0.4f);
                if (down < 1.2f && lit) col = Color.White;
                c.SetRaw(p.X + x, p.Y + y, Mix(col, Haze, Math.Clamp((y / (float)p.H - 0.35f) * 1.1f, 0f, 0.7f)) with { A = Steps(left) });
            }
        }
    }

    // ------------------------------------------------------------------ the tear and the rifts

    /// <summary>How many frames a whirl turns in, and how wide the tear's is and the gate's, in texels.</summary>
    public const int WhirlFrames = 8, TearWide = 248, MouthWide = 120;

    /// <summary>A whirl's frames side by side: the tear's in its own violet, or the gate's in greys.</summary>
    public static PixelCanvas Whirl(int wide, bool grey)
    {
        var c = new PixelCanvas(wide * WhirlFrames, wide);
        for (int f = 0; f < WhirlFrames; f++) PaintWhirl(c, new SummitPiece(f * wide, 0, wide, wide), f / (float)WhirlFrames, grey);
        return c;
    }

    // A whirl of dark, seen from over it: five arms wound in toward a black middle, a lip of light on each
    private static void PaintWhirl(PixelCanvas c, SummitPiece p, float turned, bool grey)
    {
        Color[] tones = grey ? new[] { Rgb(206, 206, 206), Rgb(156, 156, 156), Rgb(108, 108, 108), Rgb(70, 70, 70), Rgb(40, 40, 40) }
            : new[] { Rgb(150, 96, 214), Rgb(104, 62, 164), Rgb(70, 40, 118), Rgb(42, 24, 78), Rgb(20, 12, 40) };
        float mid = p.W / 2f;
        for (int y = 0; y < p.H; y++)
            for (int x = 0; x < p.W; x++)
            {
                float dx = x + 0.5f - mid, dy = y + 0.5f - mid, r = MathF.Sqrt(dx * dx + dy * dy) / mid;
                float a = MathF.Atan2(dy, dx) / MathF.Tau, wind = a * 5f + 1.9f * MathF.Log(r + 0.08f) * 1.4f + turned, arm = wind - MathF.Floor(wind);
                float rim = grey ? 1f : 0.93f + 0.07f * MathF.Sin(a * MathF.Tau * 11f) * Noise(a * 30f + 30f, 1f, 5391);
                if (r > rim) continue;
                float deep = 1f - r, shade = deep * 4.1f + (arm < 0.5f ? 0.55f : -0.35f) + (Dither(x, y) - 0.5f) * 0.5f;
                var col = tones[Math.Clamp((int)shade, 0, 4)];
                if (arm is > 0.46f and < 0.54f && r > 0.16f) col = Mix(grey ? Color.White : Rgb(226, 170, 255), tones[2], deep);
                if (!grey && r > rim - 0.03f) col = Rgb(206, 150, 255);
                c.SetRaw(p.X + x, p.Y + y, col);
            }
    }

    // A rift in white and greys, for its colour to be laid on: a slit that wavers, lit along its lips, with what is beyond it drawn in
    private static void PaintRift(PixelCanvas c, SummitPiece p, int frame)
    {
        float t = frame / (float)RiftFrames * MathF.Tau;
        for (int y = 2; y < p.H - 1; y++)
        {
            float v = y / (float)p.H, swell = MathF.Pow(MathF.Max(0f, MathF.Sin(MathF.Min(1f, v * 1.02f) * MathF.PI)), 0.7f);
            float half = 14f * swell * (0.86f + 0.14f * MathF.Sin(v * 17f + t)) + (Rand(y / 4, frame, 5393) < 0.24f ? 2f : 0f);
            float mid = p.W / 2f + 3.4f * MathF.Sin(v * 9f + t) + 1.6f * MathF.Sin(v * 23f - t * 2f);
            for (int x = 0; x < p.W; x++)
            {
                float u = x + 0.5f - mid, a = MathF.Abs(u);
                if (a > half + 4f) continue;
                if (a > half + 1.5f) { if (Dither(x, y) < 0.45f) c.SetRaw(p.X + x, p.Y + y, new Color(170, 170, 170, 255)); continue; }
                if (a > half - 1.5f) { c.SetRaw(p.X + x, p.Y + y, Color.White); continue; }
                if (a > half - 3.2f) { c.SetRaw(p.X + x, p.Y + y, new Color(160, 160, 160, 255)); continue; }
                // Beyond it: bands that fall inward and a few far lights
                float band = (v * 15f + a * 0.22f + frame / (float)RiftFrames * 2f) % 2f;
                bool star = Rand(x, (y + frame * 3) / 2, 5395) < 0.014f;
                byte g = star ? (byte)255 : band < 0.9f ? (byte)34 : band < 1.15f ? (byte)78 : (byte)20;
                c.SetRaw(p.X + x, p.Y + y, new Color(g, g, g, (byte)255));
            }
        }
    }
}
