using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The paving of a region that lays its own (style guide, "Livelier land", "Paving"): Kalos's towns in fans of small setts, as
/// its old cities are, Alola's in split stone the colour of its sand with a course of wave mosaic, and Unova's in long cool slabs
/// laid running, with a course of dark granite set with steel studs. Each is a sheet that
/// repeats, laid by the map's own texels, so chunks agree; the courses are the place's own colour. GPU-free.
/// </summary>
internal static class Setts
{
    internal enum Kind { None, Fans, Split, Slabs }

    private const int T = GroundBaker.ArtTile, Side = 128;

    public static Kind Of(string? region) => region switch { "Kalos" => Kind.Fans, "Alola" => Kind.Split, "Unova" => Kind.Slabs, _ => Kind.None };

    private static readonly Lazy<PixelCanvas> FanSheet = new(PaintFans), SplitSheet = new(PaintSplit), SlabSheet = new(PaintLongSlabs);

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static int Mod(int a, int n) => ((a % n) + n) % n;

    /// <summary>One tile of it at a canvas's texel, the tile's own place in the world given.</summary>
    public static void Paint(PixelCanvas c, int ox, int oy, int tileX, int tileY, Kind kind, Color course)
    {
        var sheet = (kind == Kind.Fans ? FanSheet : kind == Kind.Split ? SplitSheet : SlabSheet).Value;
        int px = Mod(tileX * T, Side), py = Mod(tileY * T, Side);
        for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) c.SetRaw(ox + x, oy + y, sheet.Get((px + x) % Side, (py + y) % Side));
        // A course every six tiles each way, half a tile wide
        bool down = Mod(tileX, PixelGround.PavingLook.Every) == 0, across = Mod(tileY, PixelGround.PavingLook.Every) == 0;
        if (down) Course(c, ox, oy, tileY * T, kind, course, upright: true);
        if (across) Course(c, ox, oy, tileX * T, kind, course, upright: false);
        if (down && across) Pix.Raised(c, ox, oy, 16, 16, Tone.Of(kind == Kind.Slabs ? Granite : PixelCanvas.Light1(course, 0.25f)));
    }

    private static void Course(PixelCanvas c, int ox, int oy, int start, Kind kind, Color colour, bool upright)
    {
        Color joint = PixelCanvas.Shadow(colour, 0.18f), pale = PixelCanvas.Light1(colour, 0.35f), wave = Rgb(118, 176, 184), foam = Rgb(222, 232, 226);
        for (int along = 0; along < T; along++)
            for (int off = 0; off < 16; off++)
            {
                int a = Mod(start + along, Side);
                Color col;
                if (kind == Kind.Slabs)
                {
                    // Dark granite between two lines of the place's own stone, a steel stud to every block of it
                    int block = a % 32;
                    col = off is 0 or 15 ? joint : off is 1 or 2 or 13 or 14 ? off is 1 or 13 ? pale : colour
                        : off is 7 or 8 && block is 15 or 16 ? off == 7 ? Rgb(226, 232, 240) : Rgb(176, 186, 200) : block == 0 || off is 3 or 12 ? PixelCanvas.Shadow(Granite, 0.2f) : block == 1 || off == 4 ? PixelCanvas.Light1(Granite, 0.18f) : Granite;
                }
                else if (kind == Kind.Fans) col = off is 0 or 15 || a % 16 == 15 ? joint : off == 1 || a % 16 == 0 ? pale : colour;
                else
                {
                    // Waves of small stones between two pale rims
                    float crest = 7.5f + 3.2f * MathF.Sin(a / 32f * MathF.Tau);
                    col = off is 0 or 15 ? joint : off is 1 or 14 ? pale : MathF.Abs(off - crest) < 1.3f ? foam : off > crest ? wave : colour;
                }
                if (upright) c.SetRaw(ox + off, oy + along, col); else c.SetRaw(ox + along, oy + off, col);
            }
    }

    /// <summary>Fans of setts: arcs of small stones that spring from the foot of each fan, every other row half a fan along. A fan is two tiles wide.</summary>
    internal static PixelCanvas PaintFans()
    {
        var c = new PixelCanvas(Side, Side);
        // (two fans to the sheet's width and four rows to its height, so it comes round)
        const float R = Side / 4f, arc = R / 6f;
        Color a = Rgb(202, 202, 208), b = Rgb(190, 192, 202), warm = Rgb(208, 202, 198), joint = Rgb(180, 182, 194), rim = Rgb(166, 168, 184);
        for (int y = 0; y < Side; y++)
            for (int x = 0; x < Side; x++)
            {
                // The front-most fan that reaches here: its foot lies south of the point and it covers those behind it
                for (int row = (int)(y / R) + 2; row >= (int)(y / R) - 1; row--)
                {
                    float cy = row * R, dx0 = x + 0.5f + (Mod(row, 2) == 0 ? 0f : R), cx = MathF.Round(dx0 / (2 * R)) * 2 * R, dx = dx0 - cx, dy = cy - (y + 0.5f);
                    float d = MathF.Sqrt(dx * dx + dy * dy);
                    // (below its foot one shows only as the sliver between the two before it, which runs its arcs out to a point)
                    if (d >= R) continue;
                    int fan = Mod((int)MathF.Round(cx / (2 * R)), 2) + Mod(row, 4) * 2, ring = (int)(d / arc);
                    float inRing = d - ring * arc, angle = MathF.Atan2(dx, dy) / MathF.PI + 0.5f;
                    int setts = 4 + ring * 3, sett = (int)(angle * setts + (ring % 2) * 0.5f);
                    float inSett = (angle * setts + (ring % 2) * 0.5f - sett) / setts * MathF.PI * MathF.Max(2f, d);
                    float pick = GroundBaker.Rand01(sett + ring * 17, fan * 5 + ring, 1901);
                    c.SetRaw(x, y, d > R - 1.8f ? rim : inRing < 1f || inSett < 1f ? joint : pick < 0.2f ? warm : pick < 0.5f ? b : a);
                    break;
                }
            }
        return c;
    }

    private static readonly Color Granite = Rgb(142, 149, 168);

    /// <summary>Long slabs two tiles by one laid running, in three cool greys, one here and there cut into four or set with a grating's lines.</summary>
    internal static PixelCanvas PaintLongSlabs()
    {
        var c = new PixelCanvas(Side, Side);
        Color[] stones = { Rgb(200, 204, 214), Rgb(192, 197, 209), Rgb(207, 209, 216) };
        Color joint = Rgb(168, 174, 190), pale = Rgb(218, 221, 228);
        for (int y = 0; y < Side; y++)
            for (int x = 0; x < Side; x++)
            {
                int row = y / 32, along = Mod(x + row * 32 + (row / 2) * 16, Side), slab = along / 64, inX = along % 64, inY = y % 32;
                float pick = GroundBaker.Rand01(slab, row, 1921);
                bool cut = pick > 0.72f;
                // (a slab cut into four: a joint half way each way)
                bool seam = inX == 0 || inY == 0 || cut && (inX == 32 || inY == 16), lit = inX == 1 || inY == 1 || cut && (inX == 33 || inY == 17);
                int stone = cut ? (int)(GroundBaker.Rand01(slab * 2 + inX / 32, row * 2 + inY / 16, 1922) * 3f) % 3 : (int)(GroundBaker.Rand01(slab, row, 1923) * 3f) % 3;
                c.SetRaw(x, y, seam ? joint : lit ? pale : stones[stone]);
            }
        return c;
    }

    /// <summary>Split stone: slabs of every shape, each nearest its own seed, in four tones of sand and coral with a joint between.</summary>
    internal static PixelCanvas PaintSplit()
    {
        var c = new PixelCanvas(Side, Side);
        const int cell = 16, cells = Side / cell;
        Color[] stones = { Rgb(214, 204, 186), Rgb(206, 194, 178), Rgb(220, 206, 194), Rgb(200, 196, 186) };
        var joint = Rgb(182, 170, 158);
        for (int y = 0; y < Side; y++)
            for (int x = 0; x < Side; x++)
            {
                float best = 1e9f, next = 1e9f; int own = 0;
                int gx = x / cell, gy = y / cell;
                for (int j = gy - 1; j <= gy + 1; j++)
                    for (int i = gx - 1; i <= gx + 1; i++)
                    {
                        int wi = Mod(i, cells), wj = Mod(j, cells);
                        float dx = (i + 0.12f + 0.76f * GroundBaker.Rand01(wi, wj, 1911)) * cell - x - 0.5f, dy = (j + 0.12f + 0.76f * GroundBaker.Rand01(wi, wj, 1912)) * cell - y - 0.5f, d = MathF.Sqrt(dx * dx + dy * dy);
                        if (d < best) { next = best; best = d; own = (int)(GroundBaker.Rand01(wi, wj, 1913) * stones.Length) % stones.Length; }
                        else if (d < next) next = d;
                    }
                c.SetRaw(x, y, next - best < 1.5f ? joint : stones[own]);
            }
        return c;
    }
}
