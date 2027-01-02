using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What makes the open country's rock and its woods' edges a land and not a plan (style guide, "Livelier land", "Crags and
/// the edges of woods"): the natural face of a cliff, what grows and lies on the tops nobody walks on, and the small things on
/// the lawn under the trees. The picture's alone, chosen by a hash of the place. GPU-free.
/// </summary>
internal static class Crags
{
    /// <summary>A cell of <see cref="Things"/>: a tile wide and one and a half tall, its foot on the last row.</summary>
    internal enum Thing { Pine, Pines, Bush, Boulder, Tuft, Heather, Fern, Mushrooms, Toadstool, Branch }

    internal readonly record struct Standing(Thing Thing, float X, float Z, bool Mirrored);

    public const int Cell = 32, CellTall = 48;
    public static readonly int Cells = Enum.GetValues<Thing>().Length;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static float OnGrid(float at) => MathF.Round(at * 32f) / 32f;

    /// <summary>Whether an area's rock grows anything: a temperate place, in no sandstorm, snow, ash or heat.</summary>
    public static bool Grows(MapArea? area) => area is null or { Snowbound: false, Climate: AreaClimate.Temperate } && area?.Weather is not (FieldWeather.Sandstorm or FieldWeather.Ash);

    /// <summary>Whether snow stays on an area's rock where it is winter: anywhere but in heat, ash and a sandstorm.</summary>
    public static bool Holds(MapArea? area) => area is null or { Climate: AreaClimate.Temperate or AreaClimate.Frozen } && area?.Weather is not (FieldWeather.Sandstorm or FieldWeather.Ash);

    /// <summary>Whether a tile is the bare top of rock that nobody walks on.</summary>
    public static bool IsTop(Map map, int x, int y) => map.InBounds(x, y) && map.GetGroundTile(x, y) == TileType.Rock && map.IsSolid(x, y);

    /// <summary>
    /// What stands on a tile of the open country's rock, or null: in clumps, and only where nobody can walk for three tiles to
    /// the north, whom it would hide.
    /// </summary>
    public static Standing? OnRock(Map map, int x, int y, bool winter = false)
    {
        float roll = Rand(x, y, 841);
        if (roll > 0.4f || roll > (SoftCanvas.Noise(x / 4.7f, y / 3.9f, 846) - 0.5f) * 1.6f || !IsTop(map, x, y)) return null;
        for (int up = 1; up <= 3; up++) if (map.InBounds(x, y - up) && !map.IsSolid(x, y - up)) return null;
        float pick = Rand(x, y, 842);
        // (snow country grows firs and little else)
        var thing = map.AreaAt(x, y) is { Snowbound: true, Climate: AreaClimate.Temperate } ? pick < 0.3f ? Thing.Pine : pick < 0.48f ? Thing.Pines : pick < 0.75f ? Thing.Boulder : (Thing?)null
            : !Grows(map.AreaAt(x, y)) ? pick < 0.45f ? Thing.Boulder : (Thing?)null
            : pick < 0.2f ? Thing.Pine : pick < 0.32f ? Thing.Pines : pick < 0.52f ? Thing.Bush : pick < 0.66f ? Thing.Boulder : pick < 0.84f ? Thing.Tuft : Thing.Heather;
        if (winter && thing is Thing.Tuft or Thing.Heather or Thing.Bush) thing = Thing.Boulder;
        return thing is { } it ? new Standing(it, OnGrid(x + (Rand(x, y, 843) - 0.5f) * 0.5f), OnGrid(y + 0.5f + (Rand(x, y, 844) - 0.5f) * 0.5f), Rand(x, y, 845) < 0.5f && it is Thing.Bush or Thing.Tuft or Thing.Heather) : null;
    }

    /// <summary>What lies on a tile of lawn under the trees, or null: low things, which people walk through as they do through the grass's tufts.</summary>
    public static Standing? UnderTrees(Map map, int x, int y)
    {
        if (map.GetGroundTile(x, y) != TileType.Grass || Rand(x, y, 851) > 0.3f) return null;
        bool Tree(int tx, int ty) => map.InBounds(tx, ty) && map.GetGroundTile(tx, ty) is TileType.Tree or TileType.TreeTrunk;
        if (!Tree(x, y - 1) && !Tree(x - 1, y) && !Tree(x + 1, y)) return null;
        float pick = Rand(x, y, 852);
        var thing = pick < 0.45f ? Thing.Fern : pick < 0.68f ? Thing.Mushrooms : pick < 0.82f ? Thing.Toadstool : Thing.Branch;
        return new Standing(thing, OnGrid(x + (Rand(x, y, 853) - 0.5f) * 0.4f), OnGrid(y + 0.2f + Rand(x, y, 854) * 0.3f), Rand(x, y, 855) < 0.5f);
    }

    // ------------------------------------------------------------------ art

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>
    /// The face of a cliff in the open, as large as <see cref="NatureArt.RockFace"/>, laid as it is and in its shades: upright
    /// crags leaning on one another, each lit down its left side and along its brow, dark in the clefts between.
    /// </summary>
    public static PixelCanvas Face()
    {
        const int w = 32 * NatureArt.RockFaceTiles, cap = NatureArt.FaceCap, body = NatureArt.FaceBody, h = cap + body;
        var (top, lit, rock, deep, cleft) = (Rgb(222, 212, 196), Rgb(198, 187, 171), Rgb(168, 158, 150), Rgb(130, 120, 121), Rgb(96, 88, 95));
        var c = new PixelCanvas(w, h);
        const int cols = 5, rows = 3;
        float stepX = w / (float)cols, stepY = body / (float)rows;
        (float X, float Y) Seed(int col, int row)
        {
            int cc = ((col % cols) + cols) % cols, rr = ((row % rows) + rows) % rows;
            return ((col + 0.5f + (rr % 2) * 0.5f + (Rand(cc, rr, 861) - 0.5f) * 0.6f) * stepX, (row + 0.5f + (Rand(cc, rr, 862) - 0.5f) * 0.7f) * stepY);
        }
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float py = y < cap ? y - cap + body : y - cap;
                int col0 = (int)MathF.Floor(x / stepX), row0 = (int)MathF.Floor(py / stepY);
                float best = 1e9f, second = 1e9f, bx = 0, by = 0;
                int bc = 0, br = 0;
                for (int row = row0 - 2; row <= row0 + 2; row++)
                    for (int col = col0 - 2; col <= col0 + 2; col++)
                    {
                        var (sx, sy) = Seed(col, row);
                        // Crags stand taller than they are broad
                        float dx = (x - sx) * 1.1f, dy = (py - sy) * 0.55f, d = MathF.Sqrt(dx * dx + dy * dy);
                        if (d < best) { second = best; best = d; bx = x - sx; by = py - sy; bc = ((col % cols) + cols) % cols; br = ((row % rows) + rows) % rows; }
                        else if (d < second) second = d;
                    }
                float seam = second - best;
                Color col1;
                if (y == 0) col1 = top;
                else
                {
                    float tone = Rand(bc, br, 863);
                    var plain = tone < 0.35f ? PixelCanvas.Mix(rock, deep, 0.3f) : tone > 0.72f ? PixelCanvas.Mix(rock, lit, 0.35f) : rock;
                    if (seam < 1.1f && (by > 2f || bx > 1.5f)) col1 = cleft;
                    else if (seam < 2.8f && (bx > 1f && by > -4f || by > 5f)) col1 = deep;
                    else if (seam < 1f) col1 = deep;
                    else if (seam < 3.2f && (bx < -1f || by < -5f)) col1 = lit;
                    else col1 = plain;
                }
                c.SetRaw(x, y, col1);
            }
        return c;
    }

    /// <summary>The sheet of everything here, a cell of 32 by 48 to each <see cref="Thing"/>.</summary>
    /// <param name="land">The land whose stone its boulders are of, or null for the field's own.</param>
    public static PixelCanvas Things(Land? land = null)
    {
        var c = new PixelCanvas(Cell * Cells, CellTall);
        int ox = 0;
        void Dot(int x, int y, Color col) { if (x is >= 0 and < Cell && y is >= 0 and < CellTall) c.SetRaw(ox + x, y, col); }
        void Row(int x, int y, int length, Color col) { for (int i = 0; i < length; i++) Dot(x + i, y, col); }
        var (needle, needleLit, needleDark) = (Rgb(52, 116, 82), Rgb(88, 156, 100), Rgb(32, 78, 66));
        var (bark, barkDark) = (Rgb(122, 86, 62), Rgb(82, 56, 48));
        // A small fir: tiers of boughs, each lit on its left and ragged along its foot
        void Fir(int middle, int tall, int broad)
        {
            for (int up = 0; up < 4; up++) { Dot(middle, 47 - up, bark); Dot(middle + 1, 47 - up, barkDark); }
            int crown = tall - 3, tiers = Math.Max(2, crown / 9);
            for (int up = 0; up < crown; up++)
            {
                float t = up / (float)crown, tier = (1f - t) * tiers % 1f, half = 0.6f + broad * (1f - t) * (0.62f + 0.38f * tier);
                int y = 44 - up;
                for (int x = (int)MathF.Ceiling(middle + 0.5f - half); x <= middle + 0.5f + half; x++)
                {
                    float u = (x - middle - 0.5f) / MathF.Max(1f, half);
                    if (tier > 0.86f && (x + up) % 3 == 0 && MathF.Abs(u) > 0.5f) continue;
                    Dot(x, y, tier > 0.8f ? needleDark : u < -0.25f ? needleLit : u > 0.45f ? needleDark : needle);
                }
            }
        }
        void Mound(int middle, int y, int half, int tall, Color light, Color mid, Color dark)
        {
            for (int up = 0; up < tall; up++)
            {
                float v = up / (float)tall, wide = half * MathF.Sqrt(MathF.Max(0.04f, 1f - v * v));
                for (int x = (int)MathF.Ceiling(middle - wide); x <= middle + wide; x++)
                {
                    float u = (x - middle) / wide;
                    Dot(x, y - up, u + (1f - v) * 0.8f < 0.05f || v > 0.8f ? light : u > 0.45f || v < 0.2f ? dark : mid);
                }
            }
        }
        foreach (var thing in Enum.GetValues<Thing>())
        {
            ox = (int)thing * Cell;
            switch (thing)
            {
                case Thing.Pine: Fir(15, 40, 11); break;
                case Thing.Pines: Fir(21, 32, 9); Fir(8, 24, 7); break;
                case Thing.Bush:
                    Mound(11, 46, 9, 12, Rgb(118, 186, 92), Rgb(78, 146, 78), Rgb(48, 104, 70)); Mound(22, 47, 8, 9, Rgb(118, 186, 92), Rgb(78, 146, 78), Rgb(48, 104, 70));
                    foreach (var (x, y) in new[] { (7, 40), (13, 37), (19, 41), (25, 43), (11, 43) }) { Dot(x, y, Rgb(238, 120, 132)); Dot(x + 1, y, Rgb(206, 78, 104)); Dot(x, y + 1, Rgb(206, 78, 104)); Dot(x + 1, y + 1, Rgb(206, 78, 104)); }
                    break;
                case Thing.Boulder:
                {
                    Color light = Lands.Stone(land, Rgb(206, 198, 184)), mid = Lands.Stone(land, Rgb(164, 155, 148)), dark = Lands.Stone(land, Rgb(114, 106, 110));
                    Mound(13, 47, 11, 15, light, mid, dark); Mound(25, 47, 5, 7, light, mid, dark);
                    break;
                }
                case Thing.Tuft:
                case Thing.Heather:
                {
                    for (int blade = 0; blade < 9; blade++)
                    {
                        float lean = (blade - 4) / 4f;
                        int tall = 11 - Math.Abs(blade - 4) + (blade * 5 + 3) % 4;
                        for (int up = 0; up < tall; up++)
                        {
                            int x = (int)(16 + lean * 6f + lean * up * 0.45f);
                            Dot(x, 47 - up, up > tall * 2 / 3 ? Rgb(158, 206, 96) : blade % 2 == 0 ? Rgb(102, 164, 78) : Rgb(68, 124, 70));
                            Dot(x + 1, 47 - up, blade % 2 == 0 ? Rgb(82, 142, 74) : Rgb(56, 108, 66));
                        }
                        if (thing != Thing.Heather || blade % 2 != 0) continue;
                        int hx = (int)(16 + lean * 6f + lean * tall * 0.45f);
                        for (int d = 0; d < 4; d++) { Dot(hx, 47 - tall - d + 1, d == 3 ? Rgb(236, 186, 246) : Rgb(190, 116, 212)); Dot(hx + 1, 47 - tall - d + 1, Rgb(150, 82, 180)); }
                    }
                    break;
                }
                case Thing.Fern:
                    for (int frond = 0; frond < 7; frond++)
                    {
                        float lean = (frond - 3) / 3f;
                        int tall = 11 - Math.Abs(frond - 3) * 2;
                        for (int up = 0; up < tall; up++)
                        {
                            int x = (int)(16 + lean * (up * 0.8f + up * up * 0.04f));
                            Dot(x, 47 - up, up > tall / 2 ? Rgb(126, 190, 92) : Rgb(74, 142, 74)); Dot(x + 1, 47 - up, Rgb(54, 110, 66));
                        }
                    }
                    break;
                case Thing.Mushrooms:
                case Thing.Toadstool:
                {
                    var (light, cap, dark) = thing == Thing.Toadstool ? (Rgb(250, 122, 104), Rgb(214, 66, 62), Rgb(148, 40, 52)) : (Rgb(224, 178, 122), Rgb(186, 132, 84), Rgb(130, 86, 62));
                    foreach (var (mx, tall, half) in new[] { (12, 6, 4), (21, 4, 3) })
                    {
                        for (int up = 0; up < tall; up++) { Row(mx, 47 - up, 2, Rgb(240, 230, 210)); Dot(mx + 1, 47 - up, Rgb(200, 186, 170)); }
                        for (int up = 0; up < half; up++) for (int x = -half + up; x <= half - up + 1; x++) Dot(mx + x, 47 - tall - up, up == 0 ? dark : x < 0 ? light : cap);
                        if (thing == Thing.Toadstool) { Row(mx - 1, 47 - tall - 1, 2, Rgb(252, 244, 236)); Row(mx + 2, 47 - tall - 1, 1, Rgb(252, 244, 236)); Row(mx + 1, 47 - tall - 2, 1, Rgb(252, 244, 236)); Row(mx, 47 - tall - 2, 1, Rgb(252, 244, 236)); }
                    }
                    break;
                }
                default:
                    // A fallen branch with two leaves still on it
                    Row(6, 45, 18, Rgb(150, 108, 74)); Row(6, 46, 18, bark); Row(7, 47, 16, barkDark);
                    foreach (var (x, y) in new[] { (12, 44), (11, 43), (19, 44), (20, 43), (21, 42) }) { Dot(x, y, bark); Dot(x + 1, y, barkDark); }
                    Row(9, 41, 3, Rgb(122, 186, 92)); Row(9, 42, 3, Rgb(84, 148, 78)); Row(22, 40, 3, Rgb(122, 186, 92)); Row(22, 41, 3, Rgb(84, 148, 78));
                    break;
            }
        }
        return c;
    }
}
