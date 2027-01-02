using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The Bell Tower's roof (style guide, "High places", "The Bell Tower's roof"): its floor of pale cypress with a wheel of fourteen
/// feathers inlaid, one in each of the rainbow's colours, the glazed tiles that fall away from it on four sides between their gilded
/// hips, the eaves, the storeys under it, and the sheet of what stands and drifts there: the great bell and its frame, the gilded
/// birds of the corners, the porch over the stair, lanterns and maple leaves. Our own, and GPU-free.
/// </summary>
internal static class PagodaArt
{
    private const int T = GroundBaker.ArtTile;
    private const float MidX = Summit.RoofX * T, MidY = Summit.RoofZ * T, FloorHalf = Summit.RoofFloor * T;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static readonly Color Clear = new(0, 0, 0, 0);

    public static readonly Tone Gold = Tone.Of(222, 172, 76, 255, 226, 142, 150, 96, 48);
    public static readonly Tone Lacquer = Tone.Of(184, 52, 44, 226, 92, 66, 112, 28, 38);
    private static readonly Tone Glaze = Tone.Of(44, 122, 116, 104, 186, 166, 22, 70, 82);
    private static readonly Color GlazeDeep = Rgb(14, 44, 60), Cypress = Rgb(206, 168, 116), CypressLight = Rgb(224, 190, 140), CypressDark = Rgb(160, 118, 78), Seam = Rgb(112, 74, 54);
    private static readonly Color[] Maple = { Rgb(214, 62, 40), Rgb(236, 112, 44), Rgb(244, 176, 66), Rgb(168, 36, 44) };

    /// <summary>The colours of the wheel's feathers, which are the bird's that the tower was raised to.</summary>
    public static readonly Color[] Rainbow =
    {
        Rgb(216, 54, 48), Rgb(232, 98, 46), Rgb(244, 150, 52), Rgb(248, 204, 82), Rgb(150, 190, 76), Rgb(64, 158, 92), Rgb(40, 150, 140),
        Rgb(52, 136, 190), Rgb(66, 98, 186), Rgb(104, 78, 176), Rgb(150, 76, 168), Rgb(196, 74, 140), Rgb(220, 82, 104), Rgb(224, 64, 62)
    };

    private static float Noise(float x, float y, int salt)
    {
        int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y);
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3f - 2f * fx);
        fy = fy * fy * (3f - 2f * fy);
        float a = Rand(ix, iy, salt), b = Rand(ix + 1, iy, salt), c = Rand(ix, iy + 1, salt), d = Rand(ix + 1, iy + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
    }

    private static int Mod(int a, int n) => (a % n + n) % n;

    // ------------------------------------------------------------------ the roof from above

    /// <summary>The roof's own picture at a texel of its map.</summary>
    public static Color Floor(Summit plan, int x, int y)
    {
        float px = x + 0.5f - MidX, py = y + 0.5f - MidY, ax = MathF.Abs(px), ay = MathF.Abs(py), m = MathF.Max(ax, ay);
        // The stair, cut through the south side
        int stair = x - Summit.RoofStairX * T, down = y - (int)(MidY + FloorHalf);
        if (stair is >= -5 and < T + 5 && down >= -6 && y < (Summit.RoofStairFoot + 1) * T) return Stair(stair, down);
        if (m < FloorHalf) return Deck(x, y, px, py, m);
        float corner = MathF.Min(ax, ay) / m;
        if (m >= Summit.Eaves(corner) * T) return Clear;
        return Slope(x, y, px, py, m - FloorHalf, corner, Summit.Eaves(corner) * T - m, 0);
    }

    private static Color Stair(int u, int down)
    {
        if (u is < 0 or >= T)
        {
            int edge = u < 0 ? u + 5 : u - T;
            return edge is 0 or 4 ? Lacquer.Dark : edge == (u < 0 ? 1 : 1) ? Lacquer.Light : Lacquer.Base;
        }
        if (down < 0) return Mix(Cypress, CypressLight, 0.4f);
        int step = down / 9, v = down % 9;
        var tread = Mix(CypressLight, Cypress, 0.5f * Rand(step, 2, 6203));
        var col = v == 0 ? Mix(CypressLight, Color.White, 0.25f) : v >= 7 ? Seam : v == 6 ? CypressDark : tread;
        // (worn pale down the middle, where nine hundred years of feet have gone)
        if (v is > 0 and < 6 && MathF.Abs(u - 15.5f) < 7f) col = Mix(col, CypressLight, 0.4f);
        // It goes down into the dark under the porch
        return Mix(col, Rgb(30, 18, 26), Math.Clamp((down - 116f) / 26f, 0f, 0.95f));
    }

    private static Color Deck(int x, int y, float px, float py, float m)
    {
        float rim = FloorHalf - m;
        if (rim < 12f)
        {
            // A sill of lacquer round it, gilded at both its edges
            int i = (int)rim;
            return i == 0 ? Gold.Dark : i == 1 ? Gold.Light : i == 2 ? Gold.Base : i == 10 ? Gold.Base : i == 11 ? Gold.Dark : i == 3 ? Lacquer.Dark : i == 4 ? Lacquer.Light : Lacquer.Base;
        }
        // Boards of cypress, a quarter of a tile wide and laid across
        int board = y / 8, v = y % 8, run = x + board * 37 % 96, plank = run / 96, u = run % 96;
        var wood = Mix(Cypress, CypressDark, 0.34f * Rand(plank, board, 6205));
        float grain = Noise((x + plank * 31) / 13f, y / 1.6f + board * 7, 6207);
        if (grain > 0.66f) wood = Mix(wood, CypressDark, 0.3f); else if (grain < 0.26f) wood = Mix(wood, CypressLight, 0.4f);
        if (v == 7 || u == 0) wood = Seam;
        else if (v == 0) wood = Mix(wood, CypressLight, 0.6f);
        else if (v is 3 or 4 && u is 5 or 90) wood = Seam;
        if (Wheel(px, py, out var inlay)) wood = Mix(inlay, wood, 0.08f + 0.1f * grain);
        // The bell's frame throws a little shade on the boards at its foot, whatever the hour
        float shade = (px * px) / (70f * 70f) + (py + 12f) * (py + 12f) / (24f * 24f);
        if (shade < 1f) wood = Mix(wood, Rgb(70, 40, 52), 0.34f * (1f - shade));
        return Leaves(x, y, wood, 0.0009f);
    }

    /// <summary>The wheel's outer rim, in texels from its middle.</summary>
    public const float WheelRadius = 122f;

    /// <summary>The colour of the wheel at a place, in texels from its middle; false past its rim.</summary>
    public static bool WheelAt(float px, float py, out Color c) => Wheel(px, py, out c);

    private static bool Wheel(float px, float py, out Color c)
    {
        c = default;
        float r = MathF.Sqrt(px * px + py * py);
        if (r > WheelRadius) return false;
        float turn = MathF.Atan2(px, -py) / MathF.Tau + 1f;
        if (r > WheelRadius - 3f) { c = r > WheelRadius - 1f ? Gold.Dark : Gold.Light; return true; }
        if (r > WheelRadius - 12f)
        {
            // A band of lacquer with a gold bead at every feather's point and between
            float beads = turn * 28f % 1f - 0.5f, across = beads * MathF.Tau * r / 28f, mid = r - (WheelRadius - 7.5f);
            c = across * across + mid * mid < 7f ? across + mid < -0.5f ? Gold.Light : Gold.Base : Lacquer.Dark;
            return true;
        }
        if (r > WheelRadius - 14f) { c = Gold.Base; return true; }
        if (r > 46f)
        {
            // Fourteen feathers, each of one of the colours, lying over one another as on a wing
            float f = turn * 14f, at = f - MathF.Floor(f) - 0.5f;
            int k = Mod((int)MathF.Floor(f), 14);
            float along = (r - 46f) / (WheelRadius - 14f - 46f), across = at * MathF.Tau * r / 14f;
            float half = (9.5f + 13f * MathF.Sin(MathF.PI * Math.Clamp(along * 0.86f + 0.08f, 0f, 1f))) * MathF.Sqrt(MathF.Max(0f, 1f - MathF.Pow(along, 7f)));
            var hue = Rainbow[k];
            if (MathF.Abs(across) < half)
            {
                // a quill of gold, barbs running out from it, and an eye near the point
                float eyeY = (along - 0.72f) * (WheelRadius - 60f), eye = MathF.Sqrt(across * across + eyeY * eyeY * 0.62f);
                float barb = ((r + MathF.Abs(across) * 1.3f) % 6f) / 6f;
                c = MathF.Abs(across) < 0.9f && along < 0.62f ? Gold.Light : eye < 2.6f ? Rgb(40, 30, 64) : eye < 4.6f ? Gold.Light : eye < 6.4f ? Mix(Rainbow[(k + 7) % 14], Color.White, 0.2f)
                    : MathF.Abs(across) > half - 1.3f ? Gold.Base : across < 0f ? Mix(hue, Color.White, barb < 0.25f ? 0.34f : 0.16f) : Mix(hue, Rgb(60, 20, 50), barb < 0.25f ? 0.06f : 0.24f);
                return true;
            }
            c = Mix(Rgb(70, 26, 40), Rgb(104, 36, 44), along);
            return true;
        }
        if (r > 43f) { c = r > 45f ? Gold.Dark : Gold.Light; return true; }
        // The sun at its heart: rays of two lengths
        float ray = MathF.Abs(turn * 16f % 1f - 0.5f) * 2f, reach = 30f + 11f * (1f - ray);
        c = r > reach ? Rgb(146, 40, 42) : r > reach - 1.6f ? Gold.Dark : r > 24f ? Mix(Gold.Base, Gold.Light, 1f - ray) : r > 22f ? Lacquer.Dark : Mix(Gold.Light, Rgb(255, 240, 190), 1f - r / 22f);
        return true;
    }

    // A leaf or two of the city's maples, blown up here
    private static Color Leaves(int x, int y, Color under, float often)
    {
        for (int dy = 0; dy <= 3; dy++)
            for (int dx = 0; dx <= 3; dx++)
                if (Rand(x - dx, y - dy, 6209) < often)
                {
                    int kind = (int)(Rand(x - dx, y - dy, 6211) * 2f);
                    string[] shape = kind == 0 ? new[] { ".o.", "ooo", ".o." } : new[] { "o.o", ".oo", "oo." };
                    if (dx < 3 && dy < 3 && shape[dy][dx] == 'o') return Maple[(int)(Rand(x - dx, y - dy, 6213) * 3.99f)];
                    if (dx is > 0 and < 4 && dy is > 0 and < 4 && shape[dy - 1][dx - 1] == 'o') return Mix(under, Rgb(40, 24, 44), 0.34f);
                }
        return under;
    }

    /// <summary>
    /// A side of a tiled roof: round tiles in columns that run down it, overlapped course by course; gilded hips where two sides meet,
    /// and along the eaves a gilded disc at the end of every column.
    /// </summary>
    /// <param name="d">How far down the slope, in texels.</param>
    /// <param name="left">How far it still is to the eaves.</param>
    private static Color Slope(int x, int y, float px, float py, float d, float corner, float left, int storey)
    {
        bool side = MathF.Abs(px) > MathF.Abs(py);
        float s = side ? py : px;
        // The hips: a rolled ridge, a gilded cap to every tile of it
        float hip = MathF.Abs(MathF.Abs(px) - MathF.Abs(py)) * 0.7071f;
        if (hip < 4.6f && left > 1.5f)
        {
            int u = (int)hip, cap = (int)(d * 1.2f) % 18;
            bool lit = px * py > 0f ? px < py : px + py < 0f;
            return hip >= 3.8f ? GlazeDeep : cap is 0 ? Gold.Dark : cap is 1 or 2 or 3 ? u < 2 ? Gold.Light : Gold.Base : u < 2 ? Gold.Base : lit ? Gold.Base : Gold.Dark;
        }
        int column = (int)MathF.Floor(s / 8f), v = Mod((int)MathF.Floor(s), 8);
        float row = d + (column & 1) * 0f;
        int course = (int)(row / 11f), w = (int)(row % 11f);
        float worn = Rand(column, course * 5 + (side ? 1 : 0) + (px + py > 0f ? 2 : 0), 6215 + storey);
        var body = Mix(Glaze.Base, worn < 0.16f ? Rgb(70, 140, 104) : worn > 0.84f ? Rgb(34, 98, 122) : Glaze.Base, 0.6f);
        // (round across, as the light falls on it from over the left)
        bool over = side ? v is 1 or 2 : v is 1 or 2;
        var col = v is 6 or 7 ? GlazeDeep : v == 0 ? Mix(body, Glaze.Light, 0.35f) : over ? Mix(body, Glaze.Light, 0.72f) : v == 3 ? body : v == 4 ? Mix(body, Glaze.Dark, 0.45f) : Glaze.Dark;
        if (v < 6)
        {
            if (w == 0) col = Mix(Glaze.Light, Color.White, v is 1 or 2 ? 0.34f : 0.06f);
            else if (w == 10) col = Mix(col, GlazeDeep, 0.72f);
            else if (w == 9) col = Mix(col, GlazeDeep, 0.3f);
        }
        // Each side takes the light differently: the west and the north the brighter
        bool far = side ? px > 0f : py > 0f;
        col = Mix(col, far ? GlazeDeep : Glaze.Light, side ? far ? 0.2f : 0.1f : far ? 0.04f : 0.1f);
        if (left < 7f)
        {
            // the discs at their ends, and the gutter board under them
            float mid = v - 3f, end = left - 4f;
            col = left < 1.2f ? Lacquer.Dark : mid * mid + end * end < 8.5f ? mid + end < -1f ? Gold.Dark : mid * mid + end * end < 2f ? Lacquer.Base : Gold.Light : left > 5f ? GlazeDeep : Lacquer.Base;
        }
        else if (left < 9f) col = Mix(col, GlazeDeep, 0.35f);
        return Leaves(x, y, col, storey == 0 ? 0.0011f : 0.0006f);
    }

    /// <summary>The roof of a storey further down, from above: half its width in tiles, and how much of its middle is never seen.</summary>
    public const int LowerHalf = 13, LowerHole = 7;

    /// <summary>That roof as one picture, its middle left out.</summary>
    public static PixelCanvas Lower()
    {
        int size = LowerHalf * 2 * T;
        var c = new PixelCanvas(size, size);
        for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                float px = x + 0.5f - size / 2f, py = y + 0.5f - size / 2f, ax = MathF.Abs(px), ay = MathF.Abs(py), m = MathF.Max(ax, ay), corner = MathF.Min(ax, ay) / MathF.Max(m, 0.01f);
                float edge = (LowerHalf - 1.55f + 1.5f * corner * corner * corner) * T;
                if (m >= edge || m < LowerHole * T) { c.SetRaw(x, y, Clear); continue; }
                c.SetRaw(x, y, Slope(x, y, px, py, m - LowerHole * T, corner, edge - m, 1));
            }
        return c;
    }

    /// <summary>What is under the eaves: the discs' board, the ends of the rafters in two rows, and the shade they hold.</summary>
    public const int EaveWide = 64, EaveDeep = 20;

    public static PixelCanvas Eave()
    {
        var c = new PixelCanvas(EaveWide, EaveDeep);
        for (int y = 0; y < EaveDeep; y++)
            for (int x = 0; x < EaveWide; x++)
            {
                int u = x % 8, v = y;
                Color col = v == 0 ? Gold.Light : v == 1 ? Gold.Base : v == 2 ? Lacquer.Dark : Clear;
                if (v is >= 3 and < 10) col = u is 2 or 3 or 4 or 5 ? v == 3 ? Lacquer.Dark : u == 2 || v == 4 ? Lacquer.Light : v >= 8 ? Gold.Base : Lacquer.Base : Rgb(44, 20, 34);
                if (v is >= 10 and < 17) col = u is 0 or 1 or 6 or 7 ? v == 10 ? Lacquer.Dark : v >= 15 ? Gold.Dark : Mix(Lacquer.Base, Lacquer.Dark, 0.6f) : Rgb(36, 16, 30);
                if (v >= 17) col = v == 17 ? Rgb(36, 16, 30) : (x + y) % 2 == 0 ? Rgb(36, 16, 30) : Clear;
                c.SetRaw(x, y, col);
            }
        return c;
    }

    /// <summary>The wall of a storey between two roofs: posts of lacquer, plaster between them, lattice windows lit from within.</summary>
    public const int WallWide = 128, WallDeep = 96;

    public static PixelCanvas Wall()
    {
        var c = new PixelCanvas(WallWide, WallDeep);
        for (int y = 0; y < WallDeep; y++)
            for (int x = 0; x < WallWide; x++)
            {
                int u = x % 64;
                Color col = Mix(Rgb(214, 196, 176), Rgb(150, 124, 128), y / 130f);
                if (u < 8) col = u == 0 || u == 7 ? Lacquer.Dark : u == 2 ? Lacquer.Light : Lacquer.Base;
                else if (y % 40 is 0 or 1 or 2 or 3 or 4) col = y % 40 == 0 ? Lacquer.Light : y % 40 == 4 ? Lacquer.Dark : Lacquer.Base;
                else if (u is > 18 and < 54 && y % 40 is > 9 and < 35)
                {
                    int lx = u - 19, ly = y % 40 - 10;
                    col = lx % 6 == 0 || ly % 6 == 0 ? Rgb(96, 40, 38) : Rgb(255, 214, 138);
                }
                c.SetRaw(x, y, Mix(col, Rgb(34, 18, 34), y < 14 ? 0.5f - y * 0.03f : 0.08f));
            }
        return c;
    }

    // ------------------------------------------------------------------ the sheet

    public const int SheetWide = 384, SheetHigh = 256;

    /// <summary>The bell's frame, the bell, and the log it is struck with.</summary>
    public static readonly SummitPiece Frame = new(0, 0, 132, 122), Bell = new(134, 0, 50, 62);
    /// <summary>The gilded bird of a corner, looking left; the wind bell under it; the porch over the stair's foot.</summary>
    public static readonly SummitPiece Bird = new(186, 0, 46, 52), Chime = new(234, 0, 9, 20), Porch = new(0, 124, 96, 78);
    /// <summary>A lantern, a leaf in its four turns, a feather of light.</summary>
    public static readonly SummitPiece Lantern = new(246, 0, 15, 24);
    public static SummitPiece Leaf(int kind, int frame) => new(264 + frame * 8, kind * 8, 7, 7);
    public static SummitPiece Feather(int frame) => new(264 + frame * 16, 36, 15, 24);
    public const int LeafKinds = 4, LeafFrames = 4, FeatherFrames = 4;

    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(SheetWide, SheetHigh);
        for (int y = 0; y < SheetHigh; y++) for (int x = 0; x < SheetWide; x++) c.SetRaw(x, y, Clear);
        PaintFrame(c, Frame);
        PaintBell(c, Bell);
        PaintBird(c, Bird);
        PaintPorch(c, Porch);
        for (int y = 0; y < Chime.H; y++)
            for (int x = 0; x < Chime.W; x++)
            {
                float dx = x - 4f, half = y < 5 ? 0.5f : y < 14 ? 1.6f + (y - 5) * 0.24f : y < 15 ? 4f : 0.6f;
                if (MathF.Abs(dx) <= half) c.SetRaw(Chime.X + x, y, y < 5 ? Gold.Dark : y == 14 ? Gold.Dark : y > 15 ? Lacquer.Base : dx < -1f ? Gold.Light : dx < 1.5f ? Gold.Base : Gold.Dark);
            }
        for (int y = 0; y < Lantern.H; y++)
            for (int x = 0; x < Lantern.W; x++)
            {
                float dx = x - 7f, v = y - 12.5f, half = y < 4 ? 0.6f : 6.6f * MathF.Sqrt(MathF.Max(0f, 1f - v * v / 82f));
                if (y is 4 or 5 or 20 or 21) half = 3.6f;
                if (y > 21) half = 0.9f;
                if (MathF.Abs(dx) > half) continue;
                c.SetRaw(Lantern.X + x, y, y < 4 ? Seam : y is 4 or 5 or 20 or 21 ? Gold.Dark : y > 21 ? Gold.Base : (y - 6) % 4 == 3 ? Lacquer.Base : MathF.Abs(dx) > half - 1.2f ? Lacquer.Base
                    : Mix(Rgb(255, 226, 150), Rgb(242, 112, 62), MathF.Abs(dx) / 6f + MathF.Abs(v) / 26f));
            }
        string[][] leaf =
        {
            new[] { "...o...", ".o.o.o.", "..ooo..", "ooooooo", "..ooo..", ".o.s.o.", "...s..." },
            new[] { ".......", "..o.o..", ".oooo..", "..oooo.", ".oosoo.", "...s...", "...s..." },
            new[] { ".......", ".......", "..oo...", ".oooo..", "..osoo.", "....s..", "......." },
            new[] { ".......", "...oo..", ".ooooo.", "oooooo.", ".oosoo.", "..s.o..", "..s...." }
        };
        for (int k = 0; k < LeafKinds; k++)
            for (int f = 0; f < LeafFrames; f++)
            {
                var at = Leaf(k, f);
                for (int y = 0; y < 7; y++)
                    for (int x = 0; x < 7; x++)
                        if (leaf[f][y][x] != '.') c.SetRaw(at.X + x, at.Y + y, leaf[f][y][x] == 's' ? Mix(Maple[k], Rgb(70, 24, 30), 0.5f) : x + y < 5 ? Mix(Maple[k], Color.White, 0.22f) : Maple[k]);
            }
        for (int f = 0; f < FeatherFrames; f++)
        {
            var at = Feather(f);
            float lean = (f - 1.5f) * 0.42f;
            for (int y = 0; y < at.H; y++)
                for (int x = 0; x < at.W; x++)
                {
                    float v = (y + 0.5f) / at.H, dx = x + 0.5f - at.W / 2f - lean * (v - 0.5f) * 12f, half = 4.6f * MathF.Sin(MathF.PI * MathF.Pow(v, 0.72f)) * (1f - 0.14f * MathF.Abs(f - 1.5f));
                    if (MathF.Abs(dx) > half) continue;
                    // (grey, for its colour to be laid on)
                    float g = MathF.Abs(dx) < 0.7f ? 1f : dx < 0f ? 0.94f : 0.76f;
                    c.SetRaw(at.X + x, at.Y + y, new Color((byte)(g * 255f), (byte)(g * 255f), (byte)(g * 255f), (byte)255));
                }
        }
        return c;
    }

    // Two posts of lacquer that lean to one another, a beam across them shod in gold, and a little roof of the tower's own tiles over it
    private static void PaintFrame(PixelCanvas c, SummitPiece at)
    {
        int w = at.W, h = at.H;
        float cx = w / 2f;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float dx = x + 0.5f - cx, a = MathF.Abs(dx);
                Color? col = null;
                // the roof: an inverted bow of tiles, its ends drawn up, a ridge of gold along it
                float lift = a * a / (cx * cx), low = 31f - 9f * lift * a / cx, high = 7f + 4f * lift - 6f * lift * lift * lift;
                float edge = 44f + (y - high) * 0.95f;
                if (y >= high && y < low && a < MathF.Min(edge, cx - 1f))
                {
                    int v = Mod((int)MathF.Floor(dx), 8);
                    float d = y - high;
                    col = d < 1.2f ? Gold.Light : d < 4f ? Gold.Base : d < 5f ? Gold.Dark : low - y < 1.2f ? Lacquer.Dark : low - y < 5f ? v is 1 or 2 or 3 or 4 ? v is 1 or 4 ? Gold.Dark : Gold.Light : GlazeDeep
                        : v is 6 or 7 ? GlazeDeep : v is 1 or 2 ? Mix(Glaze.Base, Glaze.Light, 0.7f) : (int)d % 8 == 0 ? Glaze.Light : (int)d % 8 == 7 ? GlazeDeep : v == 5 ? Glaze.Dark : Glaze.Base;
                }
                // its ridge's ends: curls of gold
                float rx = a - 45f, ry = y - 7f;
                if (rx * rx + ry * ry < 20f) col = rx * rx + ry * ry < 5f ? Lacquer.Base : rx - ry > 2f ? Gold.Dark : Gold.Light;
                // the pearl of flame in the middle of the ridge
                float fx = a, fy = y - 4f;
                if (fx * fx + fy * fy * 0.9f < 15f) col = fx * fx + fy * fy < 4f ? Rgb(255, 246, 206) : dx < 0f ? Gold.Light : Gold.Base;
                // the two beams
                if (y is >= 33 and < 43 && a < 58f) col = y == 33 ? Lacquer.Light : y >= 41 ? Lacquer.Dark : a > 52f ? a > 56f ? Gold.Dark : Gold.Base : Lacquer.Base;
                if (y is >= 50 and < 56 && a is > 30f and < 50f) col = y == 50 ? Lacquer.Light : y == 55 ? Lacquer.Dark : Lacquer.Base;
                // the posts, a little apart at the foot, shod in gold
                float post = 43f + (y - 40f) * 0.06f;
                if (y >= 43 && MathF.Abs(a - post) < 5f)
                {
                    float u = (dx < 0f ? -1f : 1f) * (a - post) * (dx < 0f ? -1f : 1f);
                    float side = dx < 0f ? post - a : a - post;
                    col = MathF.Abs(a - post) > 4f ? Lacquer.Dark : side < -1.5f ? Lacquer.Light : side < 2f ? Lacquer.Base : Mix(Lacquer.Base, Lacquer.Dark, 0.6f);
                    _ = u;
                    if (y > h - 15) col = MathF.Abs(a - post) > 4f || y == h - 14 ? Gold.Dark : side < 0f ? Gold.Light : Gold.Base;
                    if (y is > 64 and < 69) col = y is 65 or 68 ? Gold.Dark : Gold.Light;
                }
                if (y >= h - 5 && MathF.Abs(a - post) < 8f) col = y == h - 5 ? Rgb(196, 190, 196) : Rgb(132, 126, 144);
                // the bell's yoke
                if (y is >= 43 and < 49 && a < 3.5f) col = a > 2.5f ? Gold.Dark : dx < 0f ? Gold.Light : Gold.Base;
                if (col is { } paint) c.SetRaw(at.X + x, at.Y + y, paint);
            }
    }

    // A bell of gilded bronze: bosses in rows on its shoulders, two bands, the sun on its face and a lip that turns out
    private static void PaintBell(PixelCanvas c, SummitPiece at)
    {
        for (int y = 0; y < at.H; y++)
            for (int x = 0; x < at.W; x++)
            {
                float dx = x + 0.5f - at.W / 2f, a = MathF.Abs(dx), v = y - 8f;
                float half = y < 8 ? 4.5f - MathF.Abs(y - 4f) * 0.5f : v < 7f ? 9f + 9f * MathF.Sqrt(Math.Clamp(v / 7f, 0f, 1f)) : 18f + (v - 7f) * 0.07f + (v > 42f ? (v - 42f) * 0.62f : 0f);
                if (a > half || y >= at.H - 1) continue;
                float turn = dx / half, lit = -turn * 0.55f + 0.25f + 0.35f * MathF.Max(0f, 1f - MathF.Abs(turn + 0.45f) * 4f);
                if (y < 8 && a < 2f && y is > 2 and < 6) continue;
                var col = lit > 0.55f ? Gold.Light : lit > 0.1f ? Gold.Base : lit > -0.2f ? Mix(Gold.Base, Gold.Dark, 0.55f) : Gold.Dark;
                if (v is > 9f and < 20f && ((int)v - 10) % 5 < 3 && Mod((int)(MathF.Asin(Math.Clamp(turn, -1f, 1f)) * 15f), 5) < 3)
                    col = ((int)v - 10) % 5 == 0 ? Mix(Gold.Light, Color.White, 0.3f) : Mix(col, Gold.Dark, 0.15f);
                if (v is >= 21f and < 24f or >= 39f and < 42f) col = v is < 22f or >= 41f and < 42f ? Gold.Dark : Mix(col, Gold.Light, 0.45f);
                float sy = v - 31.5f, sun = MathF.Sqrt(dx * dx + sy * sy);
                if (sun < 6.5f) col = sun < 2.6f ? Rgb(255, 244, 196) : sun < 3.8f ? Lacquer.Base : ((int)(MathF.Atan2(dx, sy) / MathF.Tau * 12f + 24f) & 1) == 0 ? Gold.Light : Lacquer.Base;
                if (a > half - 1.1f || y == at.H - 2) col = Mix(Gold.Dark, Rgb(70, 30, 30), 0.5f);
                c.SetRaw(at.X + x, at.Y + y, col);
            }
    }

    // A bird with its wings half up, its tail streaming: gold in three tones
    public static void PaintBird(PixelCanvas c, SummitPiece at, bool turned = false)
    {
        string[] art =
        {
            "................................",
            "......o.........................",
            ".....oo.........................",
            "....ooo.o.......................",
            "...o.oooo.......................",
            "....ooLoo.......................",
            "...ooLLoo.............o.........",
            "..yyoLloo...........oo..........",
            ".yy.oLloo.........ooo...........",
            "....ooLloo......ooLo............",
            ".....oLloo....ooLLo...o.........",
            ".....oLLloo..oLLLoo.oo..........",
            ".....ooLlloooLLLoooLo...........",
            "......oLllooLLLooLLLo...........",
            "......oLLlloLLooLLLoo...........",
            "......ooLlllLoLLLLooo...........",
            ".......oLLlllLLLLooLLo..........",
            ".......ooLLlllLLooLLLoo.........",
            "........ooLLlllloLLLLLoooo......",
            ".........ooLLlllllLLLLLLLLooo...",
            "..........oooLLllllLLLooooLLLoo.",
            "............oooLLlllooo...oooLLo",
            "..............oooloo.........ooo",
            "...............oloo.............",
            "................oo..............",
            "...............oloo.............",
            "..............ooLloo............",
            ".............oooooooo..........."
        };
        int ox = at.X + (at.W - 32) / 2, oy = at.Y + at.H - art.Length - 14;
        for (int y = 0; y < art.Length; y++)
            for (int x = 0; x < art[y].Length; x++)
            {
                char k = art[y][x];
                if (k == '.') continue;
                c.SetRaw(turned ? ox + 31 - x : ox + x, oy + y, k == 'o' ? Gold.Dark : k == 'L' ? Gold.Light : k == 'l' ? Gold.Base : Lacquer.Base);
            }
        // The gilded knob it stands on
        for (int y = 0; y < 14; y++)
            for (int x = 0; x < at.W; x++)
            {
                float dx = x + 0.5f - at.W / 2f, half = y < 4 ? 5f + y : y < 9 ? 9f : 12f;
                if (MathF.Abs(dx) <= half) c.SetRaw(at.X + x, at.Y + at.H - 14 + y, y is 0 or 9 ? Gold.Light : y is 8 or 13 || MathF.Abs(dx) > half - 1.2f ? Gold.Dark : dx < -2f ? Mix(Gold.Base, Gold.Light, 0.5f) : Gold.Base);
            }
    }

    // The porch over the stair's foot, its back to the south: a bowed gable of the tower's tiles over panels of lacquer with the sun on them
    public static void PaintPorch(PixelCanvas c, SummitPiece at)
    {
        int w = at.W, h = at.H;
        float cx = w / 2f;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float dx = x + 0.5f - cx, a = MathF.Abs(dx), bow = a / cx;
                Color? col = null;
                float high = 6f + 26f * bow * bow - 13f * bow * bow * bow * bow, low = high + 17f + 7f * (1f - bow);
                if (y >= 34f && a < 33f)
                {
                    bool post = a > 26f;
                    float side = dx < 0f ? a - 29.5f : 29.5f - a;
                    col = post ? a > 32f || a < 27f ? Lacquer.Dark : side > 0f ? Lacquer.Light : Lacquer.Base : (int)(a + 1) % 9 == 0 ? Rgb(84, 34, 36) : Rgb(150, 70, 52);
                    if (y is > 40 and < 44 && !post) col = y == 41 ? Gold.Light : Gold.Dark;
                    float sy = y - 58f, sun = MathF.Sqrt(dx * dx + sy * sy);
                    if (sun < 11f) col = sun > 9.5f ? Gold.Dark : sun < 4f ? Gold.Light : ((int)(MathF.Atan2(dx, sy) / MathF.Tau * 14f + 28f) & 1) == 0 ? Gold.Base : Lacquer.Base;
                    if (y > h - 6) col = y == h - 5 ? Rgb(196, 190, 196) : Rgb(132, 126, 144);
                }
                if (y >= high && y < low && a < cx - 1f)
                {
                    int v = Mod((int)MathF.Floor(dx), 8);
                    float d = y - high, left = low - y;
                    col = d < 1.2f ? Gold.Light : d < 3.4f ? Gold.Base : left < 1.2f ? Lacquer.Dark : left < 5f ? v is >= 1 and <= 4 ? v is 1 or 4 ? Gold.Dark : Gold.Light : GlazeDeep
                        : v is 6 or 7 ? GlazeDeep : (int)d % 9 == 4 ? Glaze.Light : (int)d % 9 == 3 ? GlazeDeep : v is 1 or 2 ? Mix(Glaze.Base, Glaze.Light, 0.7f) : v == 5 ? Glaze.Dark : Glaze.Base;
                }
                float ky = y - 5f;
                if (dx * dx + ky * ky < 21f) col = dx * dx + ky * ky < 6f ? Rgb(255, 246, 206) : dx + ky < 0f ? Gold.Light : Gold.Base;
                if (col is { } paint) c.SetRaw(at.X + x, at.Y + y, paint);
            }
    }
}
