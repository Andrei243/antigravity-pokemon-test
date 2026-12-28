using System;
using System.Collections.Generic;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands on a region's heights (style guide, "Livelier land", "On the heights"): on the bare tops of rock nobody walks
/// on, here and there, a thing of the place: a small torii and stone lanterns in Johto, broken columns in Kalos, carved totems
/// in Alola. The picture's alone, chosen by a hash of the place. GPU-free.
/// </summary>
internal static class Heights
{
    /// <summary>A cell of <see cref="Sheet"/>, a tile and a half wide and two tall, its foot on the last row.</summary>
    internal enum Thing
    {
        Cairn, Gorse, Torii, Lantern, Bamboo, Banana, Ruin, Azalea, Menhir, Edelweiss, Crystal, Scrub, Column, Cypress, Vines, Totem, Obsidian, Ginger
    }

    internal readonly record struct Standing(Thing Thing, float X, float Z, bool Mirrored);

    public const int Cell = 48, CellTall = 64;
    public static readonly int Cells = Enum.GetValues<Thing>().Length;

    private static readonly Dictionary<string, Thing[]> ByLand = new(StringComparer.OrdinalIgnoreCase)
    {
        ["kanto"] = new[] { Thing.Cairn, Thing.Gorse, Thing.Gorse, Thing.Cypress },
        ["johto"] = new[] { Thing.Lantern, Thing.Bamboo, Thing.Azalea, Thing.Bamboo, Thing.Lantern, Thing.Torii, Thing.Bamboo, Thing.Azalea, Thing.Cypress },
        ["hoenn"] = new[] { Thing.Banana, Thing.Ruin, Thing.Azalea, Thing.Banana },
        ["sinnoh"] = new[] { Thing.Menhir, Thing.Edelweiss, Thing.Edelweiss, Thing.Cairn },
        ["unova"] = new[] { Thing.Crystal, Thing.Scrub, Thing.Scrub, Thing.Cairn },
        ["kalos"] = new[] { Thing.Column, Thing.Cypress, Thing.Vines, Thing.Cypress },
        ["alola"] = new[] { Thing.Totem, Thing.Obsidian, Thing.Ginger, Thing.Banana }
    };

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static float OnGrid(float at) => MathF.Round(at * 32f) / 32f;

    /// <summary>What a region has for its heights, or null where there is none.</summary>
    public static IReadOnlyList<Thing>? Of(string? region) => region != null && ByLand.TryGetValue(region, out var own) ? own : null;

    /// <summary>
    /// What stands on a tile of rock, or null: one to a stretch five tiles by four at the most, on eight stretches in ten where a
    /// place for it can be found.
    /// </summary>
    public static Standing? On(Map map, IReadOnlyList<Thing> own, int x, int y)
    {
        int sx = (int)MathF.Floor(x / 5f), sy = (int)MathF.Floor(y / 4f);
        if (Rand(sx, sy, 2401) > 0.8f) return null;
        // (the first of six tiles of the stretch that will do)
        bool here = false;
        for (int k = 0; k < 6 && !here; k++)
        {
            int tx = sx * 5 + (int)(Rand(sx + k * 977, sy, 2402) * 5f), ty = sy * 4 + (int)(Rand(sx, sy + k * 991, 2403) * 4f);
            if (!Stands(map, tx, ty)) continue;
            if (tx != x || ty != y) return null;
            here = true;
        }
        if (!here || !Crags.Grows(map.AreaAt(x, y))) return null;
        var what = own[(int)(Rand(sx, sy, 2404) * own.Count) % own.Count];
        // (what is lit down one side is never turned round)
        return new Standing(what, OnGrid(x - 0.25f + (Rand(sx, sy, 2405) - 0.5f) * 0.4f), OnGrid(y + 0.62f), Rand(sx, sy, 2406) < 0.5f && what is Thing.Gorse or Thing.Bamboo or Thing.Banana or Thing.Azalea or Thing.Edelweiss or Thing.Scrub or Thing.Cypress or Thing.Vines or Thing.Ginger);
    }

    /// <summary>Whether a tile will do for a thing: the top of rock, with rock beside it on both sides, and nobody able to walk for four tiles to the north, whom it would hide; and no terrace to the south that would hide its foot.</summary>
    private static bool Stands(Map map, int x, int y)
    {
        if (!Crags.IsTop(map, x, y) || !Crags.IsTop(map, x - 1, y) || !Crags.IsTop(map, x + 1, y)) return false;
        float at = Relief.At(map, x + 0.5f, y + 0.5f);
        for (int side = -1; side <= 1; side++) if (map.InBounds(x + side, y + 1) && Relief.At(map, x + side + 0.5f, y + 1.5f) > at + 0.05f) return false;
        for (int up = 1; up <= 4; up++)
            for (int side = -1; side <= 1; side++) if (map.InBounds(x + side, y - up) && !map.IsSolid(x + side, y - up)) return false;
        return true;
    }

    /// <summary>Whether a thing has a light in it after dark, and how high over its foot, in texels.</summary>
    public static int? LightOf(Thing thing) => thing == Thing.Lantern ? 23 : null;

    // ------------------------------------------------------------------ art

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The sheet of everything here, a cell to each <see cref="Thing"/>.</summary>
    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(Cell * Cells, CellTall);
        int ox = 0;
        void Dot(int x, int up, Color col) { if (x is >= 0 and < Cell && up is >= 0 and < CellTall) c.SetRaw(ox + x, CellTall - 1 - up, col); }
        void Rect(int x, int up, int w, int h, Color col) { for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) Dot(x + i, up + j, col); }
        // A block of three shades: lit along its left side and its top, dark along its right
        void Block(int x, int up, int w, int h, (Color Light, Color Mid, Color Dark) t)
        {
            Rect(x, up, w, h, t.Mid);
            Rect(x, up, Math.Max(1, w / 5), h, t.Light);
            Rect(x, up + h - 1, w, 1, t.Light);
            Rect(x + w - Math.Max(1, w / 4), up, Math.Max(1, w / 4), h - 1, t.Dark);
            Rect(x, up, w, 1, t.Dark);
        }
        void Mound(int middle, int up0, int half, int tall, (Color Light, Color Mid, Color Dark) t)
        {
            for (int up = 0; up < tall; up++)
            {
                float v = up / (float)tall, wide = half * MathF.Sqrt(MathF.Max(0.05f, 1f - v * v));
                for (int x = (int)MathF.Ceiling(middle - wide); x <= middle + wide; x++)
                {
                    float u = (x - middle) / wide;
                    // (leaves in clumps of two texels, or a stone's plain face)
                    float leaf = (Rand(x / 2, up / 2, 2411) - 0.5f) * 0.5f;
                    Dot(x, up0 + up, u + (1f - v) * 0.8f + leaf < 0.05f || v > 0.82f ? t.Light : u + leaf > 0.45f || v < 0.18f ? t.Dark : t.Mid);
                }
            }
        }
        void Blossom(int x, int up, Color petal, Color heart) { Rect(x, up, 3, 1, petal); Rect(x + 1, up - 1, 1, 3, petal); Dot(x + 1, up, heart); }
        // A blade that leans: from its foot to its tip, so many texels wide at the foot
        void Blade(float x, int up0, float lean, int tall, int wide, Color lit, Color plain, Color dark)
        {
            for (int up = 0; up < tall; up++)
            {
                float t = up / (float)tall;
                int w = Math.Max(1, (int)MathF.Round(wide * (1f - t * t)));
                int at = (int)MathF.Round(x + lean * up * (0.5f + 0.5f * t)) - w / 2;
                for (int i = 0; i < w; i++) Dot(at + i, up0 + up, i == 0 ? lit : i == w - 1 && w > 1 ? dark : plain);
            }
        }
        var stone = (Rgb(206, 200, 192), Rgb(162, 156, 154), Rgb(112, 106, 114));
        var pale = (Rgb(244, 238, 226), Rgb(214, 206, 190), Rgb(162, 152, 144));
        var green = (Rgb(126, 190, 96), Rgb(82, 148, 80), Rgb(50, 104, 72));
        foreach (var thing in Enum.GetValues<Thing>())
        {
            ox = (int)thing * Cell;
            switch (thing)
            {
                case Thing.Cairn:
                    Block(12, 0, 24, 7, stone); Block(15, 7, 19, 6, stone); Block(17, 13, 14, 5, stone); Block(20, 18, 9, 5, stone); Block(22, 23, 5, 4, stone);
                    break;
                case Thing.Gorse:
                    Mound(18, 0, 12, 16, green); Mound(33, 0, 10, 12, green);
                    foreach (var (x, up) in new[] { (9, 6), (13, 12), (18, 8), (21, 14), (25, 6), (30, 10), (35, 6), (39, 5), (16, 3), (33, 3) }) { Rect(x, up, 2, 2, Rgb(250, 214, 74)); Dot(x, up + 1, Rgb(255, 240, 150)); Dot(x + 1, up, Rgb(214, 160, 50)); }
                    break;
                case Thing.Torii:
                {
                    var red = (Rgb(238, 104, 78), Rgb(208, 66, 54), Rgb(148, 40, 48)); var dark = (Rgb(96, 90, 108), Rgb(62, 58, 76), Rgb(42, 38, 54));
                    Block(9, 3, 5, 34, red); Block(34, 3, 5, 34, red); Block(8, 0, 7, 4, dark); Block(33, 0, 7, 4, dark);
                    Block(6, 27, 36, 4, red); Rect(22, 31, 4, 6, red.Item2); Rect(22, 31, 1, 6, red.Item1);
                    // The lintel, its two ends turned up under a black cap
                    Rect(4, 37, 40, 4, red.Item2); Rect(4, 40, 40, 1, red.Item1); Rect(4, 37, 40, 1, red.Item3);
                    Rect(2, 41, 44, 3, dark.Item2); Rect(2, 43, 44, 1, dark.Item1); Rect(1, 43, 4, 2, dark.Item2); Rect(43, 43, 4, 2, dark.Item2); Rect(0, 44, 3, 2, dark.Item1); Rect(45, 44, 3, 2, dark.Item1);
                    break;
                }
                case Thing.Lantern:
                    Block(15, 0, 18, 4, stone); Block(20, 4, 8, 12, stone); Block(16, 16, 16, 4, stone); Block(18, 20, 12, 9, stone);
                    Rect(21, 21, 6, 7, new Color((byte)255, (byte)222, (byte)140, ArtSheet.PublicLight)); Rect(24, 21, 1, 7, stone.Item3);
                    for (int row = 0; row < 6; row++) { int half = 12 - row * 2; Rect(24 - half, 29 + row, half * 2, 1, row == 0 ? stone.Item3 : row > 3 ? stone.Item1 : stone.Item2); }
                    Rect(22, 35, 4, 4, stone.Item2); Rect(22, 35, 1, 4, stone.Item1);
                    // Moss at its foot
                    Rect(16, 3, 5, 1, green.Item2); Rect(27, 3, 4, 1, green.Item1);
                    break;
                case Thing.Bamboo:
                    foreach (var (x, tall, lean) in new[] { (12, 46, 0.02f), (18, 58, -0.03f), (24, 50, 0.05f), (30, 61, 0.02f), (36, 42, 0.07f) })
                        for (int up = 0; up < tall; up++)
                        {
                            int at = (int)MathF.Round(x + lean * up); bool joint = up % 9 == 0;
                            Dot(at, up, joint ? Rgb(196, 214, 128) : Rgb(156, 196, 92)); Dot(at + 1, up, joint ? Rgb(132, 160, 74) : Rgb(116, 164, 74)); Dot(at + 2, up, Rgb(78, 122, 62));
                            if (up > tall / 3 && up % 9 == 4) for (int k = 0; k < 7; k++) { int s = up % 18 == 4 ? 1 : -1; Dot(at + 1 + s * (2 + k), up - k / 2, k < 4 ? Rgb(134, 196, 96) : Rgb(82, 146, 76)); Dot(at + 1 + s * (2 + k), up - k / 2 - 1, Rgb(66, 124, 70)); }
                        }
                    break;
                case Thing.Banana:
                {
                    for (int up = 0; up < 20; up++) { Rect(22, up, 5, 1, up % 5 == 0 ? Rgb(126, 98, 66) : Rgb(158, 130, 86)); Dot(22, up, Rgb(190, 162, 110)); Dot(26, up, Rgb(110, 84, 62)); }
                    foreach (var (lean, reach, drop) in new[] { (-1f, 20, 10), (1f, 20, 10), (-0.62f, 17, 1), (0.62f, 17, 1), (-0.12f, 9, -14), (0.2f, 8, -12) })
                        for (int k = 0; k < reach; k++)
                        {
                            float t = k / (float)reach; int x = (int)(24 + lean * k * 1.05f), up = (int)(20 + 14 * MathF.Sin(t * 2.2f) - drop * t * t * 0.8f + (drop < 0 ? k * 1.5f : 0));
                            int wide = (int)(1 + 4.5f * MathF.Sin(t * 3.0f));
                            for (int i = -wide; i <= wide; i++) Dot(x, up + i, i == 0 ? Rgb(190, 226, 128) : k % 4 == 3 && Math.Abs(i) > 1 ? Rgb(62, 128, 76) : i > 0 ? Rgb(118, 192, 96) : Rgb(82, 156, 84));
                        }
                    foreach (var (x, up) in new[] { (20, 17), (22, 15), (25, 16), (27, 18) }) { Rect(x, up, 2, 4, Rgb(246, 214, 84)); Dot(x + 1, up, Rgb(206, 158, 56)); }
                    break;
                }
                case Thing.Ruin:
                {
                    // Two worn pillars of red stone under a lintel, one end of it fallen, with vines over them
                    var worn = (Rgb(238, 200, 154), Rgb(198, 150, 112), Rgb(142, 98, 80));
                    Block(10, 0, 8, 28, worn); Block(29, 0, 8, 22, worn); Block(8, 0, 12, 4, worn); Block(27, 0, 12, 4, worn);
                    Rect(9, 14, 10, 1, worn.Item3); Rect(28, 11, 10, 1, worn.Item3); Rect(29, 21, 5, 2, new Color(0, 0, 0, 0));
                    for (int x = 6; x < 41; x++) { int foot = 28 - Math.Max(0, x - 18) * 7 / 22; for (int up = 0; up < 6; up++) Dot(x, foot + up, up == 5 ? worn.Item1 : up == 0 ? worn.Item3 : (x + up) % 13 == 4 ? worn.Item3 : worn.Item2); }
                    foreach (var (x, up, drop) in new[] { (9, 30, 13), (15, 31, 8), (24, 28, 6), (34, 25, 12), (38, 23, 7) }) for (int k = 0; k < drop; k++) { int s = k % 4 < 2 ? 0 : 1; Dot(x + s, up - k, k % 3 == 0 ? green.Item1 : green.Item2); if (k % 3 == 1) { Dot(x + s - 1, up - k, green.Item2); Dot(x + s + 1, up - k, green.Item3); } }
                    Mound(7, 0, 5, 5, green); Mound(41, 0, 5, 6, green);
                }
                    break;
                case Thing.Azalea:
                    Mound(17, 0, 13, 17, green); Mound(34, 0, 10, 13, green);
                    foreach (var (x, up) in new[] { (7, 6), (12, 12), (17, 6), (20, 14), (25, 8), (29, 4), (33, 10), (38, 6), (14, 3) }) Blossom(x, up, Rgb(238, 96, 138), Rgb(255, 214, 224));
                    break;
                case Thing.Menhir:
                    for (int up = 0; up < 38; up++)
                    {
                        int left = 16 + up / 12, right = 33 - up / 9 - (up > 32 ? (up - 32) * 2 : 0);
                        for (int x = left; x <= right; x++) Dot(x, up, x <= left + 2 || up > 35 ? stone.Item1 : x >= right - 3 ? stone.Item3 : stone.Item2);
                    }
                    // The spiral cut into it
                    foreach (var (x, up) in new[] { (22, 16), (23, 15), (24, 15), (25, 15), (26, 16), (27, 17), (27, 18), (27, 19), (26, 20), (25, 21), (24, 21), (23, 21), (22, 20), (21, 19), (21, 18), (24, 18), (25, 18), (23, 18), (25, 19) }) Dot(x, up, Rgb(92, 104, 146));
                    Mound(15, 0, 5, 4, green); Mound(34, 0, 5, 5, green);
                    break;
                case Thing.Edelweiss:
                    foreach (var (x, up, lean) in new[] { (12, 0, -0.3f), (18, 0, 0f), (24, 0, 0.2f), (30, 0, -0.1f), (36, 0, 0.3f) }) Blade(x, up, lean, 9, 3, green.Item1, green.Item2, green.Item3);
                    foreach (var (x, up) in new[] { (9, 9), (17, 11), (25, 9), (29, 12), (38, 9) }) { Rect(x - 2, up, 5, 1, Rgb(246, 248, 252)); Rect(x, up - 2, 1, 5, Rgb(246, 248, 252)); Rect(x - 1, up - 1, 3, 3, Rgb(226, 232, 244)); Dot(x, up, Rgb(244, 214, 110)); }
                    break;
                case Thing.Crystal:
                    foreach (var (x, tall, half, lean) in new[] { (15, 22, 4, -0.22f), (24, 38, 6, 0.03f), (34, 26, 5, 0.24f) })
                        for (int up = 0; up < tall; up++)
                        {
                            float wide = up > tall - half * 2 ? (tall - up) / 2f : half; int middle = (int)MathF.Round(x + lean * up);
                            for (int i = (int)-wide; i <= wide; i++) Dot(middle + i, up, i < -wide * 0.35f ? Rgb(178, 232, 250) : i > wide * 0.4f ? Rgb(66, 118, 178) : Rgb(110, 178, 224));
                            if (up % 11 == 6) Dot(middle - 1, up, Rgb(236, 252, 255));
                        }
                    break;
                case Thing.Scrub:
                    foreach (var (x, lean, tall) in new[] { (10, -0.5f, 14), (14, -0.2f, 19), (19, 0.1f, 16), (24, -0.1f, 22), (29, 0.2f, 18), (33, 0.35f, 15), (38, 0.6f, 12) }) Blade(x, 0, lean, tall, 3, Rgb(214, 202, 128), Rgb(178, 164, 94), Rgb(124, 112, 72));
                    foreach (var (x, up) in new[] { (13, 18), (24, 22), (33, 17) }) { Rect(x - 1, up, 4, 4, Rgb(166, 112, 178)); Rect(x - 1, up + 3, 4, 1, Rgb(216, 164, 226)); Dot(x + 2, up, Rgb(116, 72, 132)); }
                    break;
                case Thing.Column:
                    // A fluted column on its plinth, broken off high up, and beside it a drum of it that fell
                    Block(10, 0, 20, 3, pale); Block(12, 3, 16, 3, pale); Block(13, 6, 14, 38, pale);
                    foreach (int flute in new[] { 17, 20, 23 }) Rect(flute, 7, 1, 36, pale.Item3);
                    Rect(12, 25, 16, 1, pale.Item3);
                    foreach (var (x, from) in new[] { (13, 43), (14, 43), (15, 42), (16, 43), (17, 41), (18, 41), (19, 40), (20, 41), (21, 39), (22, 38), (23, 39), (24, 37), (25, 38), (26, 37) })
                    {
                        for (int up = from; up < 46; up++) Dot(x, up, new Color(0, 0, 0, 0));
                        Dot(x, from - 1, pale.Item1);
                    }
                    Block(31, 0, 14, 10, pale); Rect(34, 1, 1, 8, pale.Item3); Rect(37, 1, 1, 8, pale.Item3); Rect(40, 1, 1, 8, pale.Item3); Rect(43, 2, 2, 6, pale.Item3);
                    foreach (var (x, up) in new[] { (12, 4), (14, 7), (13, 11), (15, 14), (14, 18), (16, 21), (15, 25), (17, 28), (25, 5), (24, 9) }) { Rect(x, up, 3, 2, green.Item2); Dot(x, up + 1, green.Item1); Dot(x + 2, up, green.Item3); }
                    break;
                case Thing.Cypress:
                    foreach (var (x, tall, half) in new[] { (17, 60, 6), (31, 46, 5) })
                    {
                        Rect(x - 1, 0, 3, 4, Rgb(112, 82, 62));
                        for (int up = 3; up < tall; up++)
                        {
                            float t = (up - 3) / (float)(tall - 3), wide = half * MathF.Pow(MathF.Sin(MathF.Min(1f, t * 1.15f + 0.12f) * MathF.PI * 0.93f), 0.6f);
                            for (int i = (int)-wide; i <= wide; i++) { float leaf = (Rand((x + i) / 2, up / 3, 2413) - 0.5f) * 0.7f, u = i / MathF.Max(1f, wide) + leaf; Dot(x + i, up, u < -0.35f ? Rgb(104, 160, 92) : u > 0.4f ? Rgb(38, 82, 64) : Rgb(64, 122, 78)); }
                        }
                    }
                    break;
                case Thing.Vines:
                    // A row of vines on stakes, heavy with grapes
                    foreach (int x in new[] { 6, 22, 38 }) { Rect(x, 0, 2, 22, Rgb(146, 112, 80)); Dot(x, 21, Rgb(186, 150, 110)); }
                    Rect(4, 15, 40, 1, Rgb(150, 140, 130));
                    for (int k = 0; k < 5; k++) Mound(7 + k * 8, 8, 5, 12, green);
                    foreach (var (x, up) in new[] { (8, 7), (17, 5), (27, 7), (36, 5) }) { Rect(x, up, 4, 3, Rgb(118, 74, 150)); Rect(x + 1, up - 2, 2, 2, Rgb(92, 54, 124)); Dot(x, up + 2, Rgb(172, 128, 200)); }
                    break;
                case Thing.Totem:
                {
                    var wood = (Rgb(206, 158, 104), Rgb(166, 116, 74), Rgb(112, 74, 56));
                    Block(15, 0, 18, 15, wood); Block(14, 15, 20, 19, wood); Block(16, 34, 16, 8, wood);
                    // Its face: brows, eyes and a mouthful of teeth, and feathers of leaves over it
                    Rect(16, 28, 6, 2, wood.Item3); Rect(26, 28, 6, 2, wood.Item3); Rect(17, 24, 4, 3, Rgb(250, 238, 210)); Rect(27, 24, 4, 3, Rgb(250, 238, 210)); Rect(19, 24, 2, 2, Rgb(52, 38, 44)); Rect(27, 24, 2, 2, Rgb(52, 38, 44));
                    Rect(22, 21, 4, 4, wood.Item1); Rect(17, 16, 14, 4, Rgb(112, 48, 52)); for (int k = 0; k < 7; k++) Rect(17 + k * 2, 18, 1, 2, Rgb(250, 238, 210));
                    Rect(17, 5, 14, 2, Rgb(206, 84, 62)); Rect(17, 9, 14, 2, Rgb(76, 142, 124));
                    foreach (var (x, lean) in new[] { (17, -0.55f), (20, -0.25f), (24, 0f), (28, 0.25f), (31, 0.55f) }) Blade(x, 42, lean, 14, 4, Rgb(178, 220, 104), Rgb(108, 178, 84), Rgb(60, 122, 72));
                    break;
                }
                case Thing.Obsidian:
                    foreach (var (x, tall, half, lean) in new[] { (14, 18, 5, -0.2f), (23, 32, 7, -0.04f), (34, 22, 6, 0.18f) })
                        for (int up = 0; up < tall; up++)
                        {
                            float wide = half * (1f - up / (float)tall); int middle = (int)MathF.Round(x + lean * up);
                            for (int i = (int)-wide; i <= wide; i++) Dot(middle + i, up, i < -wide * 0.3f ? Rgb(122, 114, 146) : i > wide * 0.3f ? Rgb(38, 34, 50) : Rgb(70, 62, 86));
                        }
                    break;
                default:
                    foreach (var (x, lean, tall) in new[] { (12, -0.45f, 24), (18, -0.2f, 30), (24, 0.05f, 33), (30, 0.2f, 29), (36, 0.45f, 23) }) Blade(x, 0, lean, tall, 5, Rgb(134, 200, 100), Rgb(84, 156, 82), Rgb(50, 110, 70));
                    foreach (var (x, up) in new[] { (12, 20), (22, 30), (32, 24) }) for (int k = 0; k < 10; k++) { int w = Math.Max(1, 5 - k / 2); Rect(x - w / 2, up + k, w, 1, k % 2 == 0 ? Rgb(236, 74, 92) : Rgb(188, 42, 74)); Dot(x - w / 2, up + k, Rgb(255, 140, 146)); }
                    break;
            }
        }
        return c;
    }
}
