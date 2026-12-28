using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A plant of a region's own that stands on its lawns (style guide, "Livelier land", "What grows where"), a cell of <see cref="Flora.Sheet"/> each.</summary>
internal enum Plant { Lavender, Poppy, Cornflower, Daisy, Sunflower, Hibiscus, Plumeria, Ti, Fern, Heather, Bluebell, Cosmos, Dandelion, Strelitzia, Castle, Ball, Pail }

/// <summary>What the trees of a place are.</summary>
internal enum Climate { Temperate, Tropic, Garden }

/// <summary>
/// What grows where (style guide, "Livelier land"): each region's lawns have wild plants of its own, in drifts of one kind that
/// thin out at their edges, Kalos's flower beds are lavender, poppies and cornflowers and Alola's hibiscus and plumeria, palms
/// stand along the sands of Alola and Hoenn, and the trees of Kalos's towns are clipped. A pure function of the tile, the
/// picture's alone: whoever walks there walks through them as through grass. GPU-free.
/// </summary>
internal static class Flora
{
    /// <summary>What a region's lawns bear, what its flower beds are planted with (null: the field's own flowers), and how much of its lawn a drift covers.</summary>
    internal sealed record Growth(Plant[] Wild, Plant[]? Beds, float Share);

    public const int CellWidth = 16, CellHeight = 24;

    /// <summary>How many plants there are: the cells of <see cref="Sheet"/>.</summary>
    public static readonly int Kinds = Enum.GetValues<Plant>().Length;

    private static readonly Dictionary<string, Growth> Regions = new(StringComparer.OrdinalIgnoreCase)
    {
        // (Unova's flowers are its seasons': SeasonPalette)
        ["Sinnoh"] = new(new[] { Plant.Heather, Plant.Bluebell, Plant.Daisy }, null, 0.16f),
        ["Kanto"] = new(new[] { Plant.Daisy, Plant.Dandelion, Plant.Cornflower }, null, 0.16f),
        ["Johto"] = new(new[] { Plant.Cosmos, Plant.Bluebell, Plant.Dandelion }, null, 0.16f),
        ["Hoenn"] = new(new[] { Plant.Fern, Plant.Hibiscus, Plant.Daisy }, null, 0.16f),
        ["Kalos"] = new(new[] { Plant.Lavender, Plant.Poppy, Plant.Cornflower, Plant.Sunflower }, new[] { Plant.Lavender, Plant.Poppy, Plant.Cornflower }, 0.34f),
        ["Alola"] = new(new[] { Plant.Fern, Plant.Hibiscus, Plant.Ti, Plant.Strelitzia, Plant.Plumeria }, new[] { Plant.Hibiscus, Plant.Plumeria, Plant.Strelitzia }, 0.34f)
    };

    /// <summary>Places with palms along their sand beside Alola and Hoenn, by their area's key.</summary>
    private static readonly HashSet<string> Shores = new(StringComparer.OrdinalIgnoreCase) { "resort_area", "sunyshore_city", "route_213", "route_222" };

    public static Growth? Of(string region) => Regions.TryGetValue(region, out var growth) ? growth : null;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>How deep in a drift a tile lies: nought outside one, one in its middle.</summary>
    internal static float DriftAt(int x, int y, float share)
    {
        // (the noise is even enough that its share over a line is known: a third of the land over 0.57, a sixth over 0.66)
        float from = share > 0.25f ? 0.57f : 0.66f;
        return Math.Clamp((SoftCanvas.Fbm(x / 7.5f, y / 7.5f, 1701) - from) / 0.14f, 0f, 1f);
    }

    /// <summary>The kind of a drift: one to a patch of land some ten tiles wide, whose borders wander.</summary>
    internal static int KindAt(int x, int y, int kinds, int salt = 1702)
    {
        const float wide = 11f;
        int cx = (int)MathF.Floor(x / wide), cy = (int)MathF.Floor(y / wide), kind = 0;
        float best = float.MaxValue;
        for (int j = cy - 1; j <= cy + 1; j++)
            for (int i = cx - 1; i <= cx + 1; i++)
            {
                float dx = (i + Rand(i, j, salt)) * wide - x, dy = (j + Rand(i, j, salt + 1)) * wide - y, d = dx * dx + dy * dy;
                if (d < best) (best, kind) = (d, (int)(Rand(i, j, salt + 2) * kinds) % kinds);
            }
        return kind;
    }

    /// <summary>The plants on a tile of a region's land, each with its middle within the tile: none but on a lawn or in a flower bed.</summary>
    public static void On(Growth growth, TileType type, int x, int y, List<(Plant What, float X, float Z)> into)
    {
        into.Clear();
        if (type == TileType.FlowerGrass && growth.Beds is { } beds)
        {
            // A bed is planted close, in two rows that aren't ruled
            var what = beds[KindAt(x, y, beds.Length, 1712)];
            for (int i = 0; i < 5; i++)
                into.Add((Rand(x, y, 1720 + i) < 0.12f ? beds[(int)(Rand(x, y, 1730 + i) * beds.Length) % beds.Length] : what,
                    Whole(0.14f + i % 3 * 0.32f + (i > 2 ? 0.16f : 0f) + 0.12f * Rand(x, y, 1740 + i)), (i > 2 ? 0.74f : 0.3f) + 0.2f * Rand(x, y, 1750 + i)));
            return;
        }
        if (type != TileType.Grass) return;
        float deep = DriftAt(x, y, growth.Share);
        if (deep <= 0f) return;
        var kind = growth.Wild[KindAt(x, y, growth.Wild.Length)];
        // Big ones stand apart
        int most = kind is Plant.Sunflower or Plant.Hibiscus or Plant.Ti or Plant.Strelitzia or Plant.Fern ? 1 : 3;
        if (most == 1)
        {
            if (Rand(x, y, 1760) < 0.14f + 0.36f * deep) into.Add((kind, Whole(0.12f + 0.76f * Rand(x, y, 1770)), 0.24f + 0.7f * Rand(x, y, 1780)));
            return;
        }
        for (int i = 0; i < most; i++)
            if (Rand(x, y, 1760 + i) < 0.22f + 0.6f * deep)
                into.Add((kind, Whole(0.12f + i * 0.31f + 0.16f * Rand(x, y, 1770 + i)), 0.26f + (i * 0.41f + 0.45f * Rand(x, y, 1780 + i)) % 0.66f));
    }

    private static float Whole(float x) => MathF.Round(x * GroundBaker.ArtTile) / GroundBaker.ArtTile;

    /// <summary>What children have left on a beach: a castle of sand, a ball, a pail and its spade, on one tile in fifty of the sand by a sea.</summary>
    /// <param name="bySea">Asked only of the few tiles that would have something: whether the sea is near.</param>
    public static Plant? OnBeach(string region, int x, int y, Func<bool> bySea)
    {
        if (!Regions.ContainsKey(region) || region.Equals("Kalos", StringComparison.OrdinalIgnoreCase)) return null;
        float pick = Rand(x, y, 1791);
        return pick < 0.02f && bySea() ? pick < 0.009f ? Plant.Castle : pick < 0.015f ? Plant.Ball : Plant.Pail : null;
    }

    /// <summary>What a place's trees are: a tropic's all over Alola but on its snow, and along the sands of Hoenn and a few shores more; clipped in Kalos's towns and along its avenues.</summary>
    public static Climate ClimateOf(string region, MapArea? area, Func<bool> bySand)
    {
        if (area == null || area.Snowbound) return Climate.Temperate;
        if (region.Equals("Alola", StringComparison.OrdinalIgnoreCase)) return Climate.Tropic;
        if (region.Equals("Kalos", StringComparison.OrdinalIgnoreCase)) return area.IsTown || area.Key.Equals("kalos_route_4", StringComparison.OrdinalIgnoreCase) ? Climate.Garden : Climate.Temperate;
        return (region.Equals("Hoenn", StringComparison.OrdinalIgnoreCase) || Shores.Contains(area.Key)) && bySand() ? Climate.Tropic : Climate.Temperate;
    }

    // ------------------------------------------------------------------ the art

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>Every plant side by side, 16 by 24 texels each, standing on its cell's last row.</summary>
    public static PixelCanvas Sheet()
    {
        var plants = Enum.GetValues<Plant>();
        var sheet = new PixelCanvas(CellWidth * plants.Length, CellHeight);
        foreach (var plant in plants)
        {
            var cell = new PixelCanvas(CellWidth, CellHeight);
            Paint(cell, plant);
            for (int y = 0; y < CellHeight; y++) for (int x = 0; x < CellWidth; x++) if (cell.IsOpaque(x, y)) sheet.SetRaw((int)plant * CellWidth + x, y, cell.Get(x, y));
        }
        return sheet;
    }

    internal static void Paint(PixelCanvas c, Plant plant)
    {
        Color stem = Rgb(74, 146, 74), leaf = Rgb(92, 170, 84), dark = Rgb(46, 112, 70), gold = Rgb(244, 190, 72);
        const int foot = CellHeight - 1;
        void Stalk(int x, int top, int lean = 0) { for (int y = top; y <= foot; y++) c.SetRaw(x + (y < top + 4 ? lean : 0), y, stem); }
        // A bloom of five texels or three, lit at its upper left
        void Bloom(int x, int y, int r, Color petal, Color shade, Color heart)
        {
            for (int dy = -r; dy <= r; dy++)
                for (int dx = -r; dx <= r; dx++)
                    if (Math.Abs(dx) + Math.Abs(dy) <= r + (r > 1 ? 1 : 0)) c.SetRaw(x + dx, y + dy, dx + dy >= r ? shade : petal);
            c.SetRaw(x, y, heart); if (r > 1) c.SetRaw(x - 1, y, heart);
        }
        void Blades(int x, int height, int spread, Color a, Color b)
        {
            for (int side = -1; side <= 1; side += 2)
                for (int i = 0; i < height; i++) { int off = side * (i * spread / Math.Max(1, height)); c.SetRaw(x + off, foot - i, side < 0 ? a : b); c.SetRaw(x + off + side, foot - i, side < 0 ? a : b); }
        }
        switch (plant)
        {
            case Plant.Lavender:
                {
                    Color pale = Rgb(188, 156, 236), mid = Rgb(146, 108, 208), deep = Rgb(104, 76, 168);
                    foreach (var (x, top) in new[] { (3, 6), (7, 3), (11, 5), (14, 9) })
                    {
                        Stalk(x, top + 8);
                        for (int y = top; y < top + 9; y++) { bool notch = (y - top) % 3 == 2; if (!notch) c.SetRaw(x - 1, y, pale); c.SetRaw(x, y, y % 3 == 0 ? pale : mid); if (!notch && x < 15) c.SetRaw(x + 1, y, deep); }
                        c.SetRaw(x, top - 1, mid);
                    }
                    Blades(8, 5, 5, leaf, dark);
                    break;
                }
            case Plant.Poppy:
                Stalk(4, 11); Stalk(11, 7, 0); Blades(7, 5, 5, leaf, dark);
                Bloom(4, 11, 2, Rgb(240, 84, 66), Rgb(196, 48, 52), Rgb(70, 42, 56)); Bloom(11, 7, 2, Rgb(240, 84, 66), Rgb(196, 48, 52), Rgb(70, 42, 56));
                c.Rect(7, 15, 2, 3, Rgb(214, 62, 56));
                break;
            case Plant.Cornflower:
                Stalk(3, 13); Stalk(8, 9); Stalk(13, 12); Blades(8, 6, 5, leaf, dark);
                foreach (var (x, y) in new[] { (3, 12), (8, 8), (12, 12) }) Bloom(x, y, 2, Rgb(112, 146, 240), Rgb(72, 96, 204), Rgb(58, 54, 142));
                break;
            case Plant.Daisy:
                Stalk(4, 17); Stalk(10, 15); Blades(7, 3, 4, leaf, dark);
                Bloom(4, 16, 2, Rgb(246, 246, 240), Rgb(208, 212, 226), gold); Bloom(10, 14, 2, Rgb(246, 246, 240), Rgb(208, 212, 226), gold);
                break;
            case Plant.Sunflower:
                {
                    for (int y = 9; y <= foot; y++) { c.SetRaw(7, y, stem); c.SetRaw(8, y, dark); }
                    c.Rect(3, 14, 4, 2, leaf); c.Rect(2, 13, 3, 2, leaf); c.Rect(9, 17, 4, 2, leaf); c.Rect(11, 16, 3, 2, leaf);
                    Color petal = Rgb(250, 200, 62), shade = Rgb(226, 152, 46), heart = Rgb(116, 72, 48), heartLit = Rgb(152, 98, 58);
                    for (int y = 0; y < 13; y++)
                        for (int x = 1; x < 15; x++)
                        {
                            float dx = x + 0.5f - 8f, dy = y + 0.5f - 6.5f, r = MathF.Sqrt(dx * dx + dy * dy), a = MathF.Atan2(dy, dx) / MathF.Tau * 9f;
                            if (r < 3.1f) c.SetRaw(x, y, dx + dy < -1f ? heartLit : heart);
                            else if (r < 5f + 1.5f * MathF.Cos((a - MathF.Floor(a) - 0.5f) * MathF.PI)) c.SetRaw(x, y, dx + dy > 3f ? shade : petal);
                        }
                    break;
                }
            case Plant.Hibiscus:
                {
                    // A low bush of broad leaves with two open blooms
                    foreach (var (x, y, w) in new[] { (1, 16, 6), (8, 15, 7), (4, 13, 7), (0, 20, 7), (7, 19, 8) }) { c.Rect(x + 1, y, w - 2, 4, leaf); c.Rect(x, y + 1, w, 2, leaf); c.HLine(x + 1, y + 3, w - 2, dark); }
                    foreach (var (x, y, petal, shade) in new[] { (5, 11, Rgb(244, 92, 128), Rgb(204, 54, 98)), (11, 16, Rgb(250, 128, 92), Rgb(214, 82, 70)) })
                    {
                        c.Rect(x - 3, y - 1, 7, 3, petal); c.Rect(x - 1, y - 3, 3, 7, petal); c.Rect(x - 2, y - 2, 5, 5, petal); c.HLine(x - 1, y + 3, 3, shade); c.VLine(x + 3, y - 1, 3, shade); c.SetRaw(x + 2, y + 2, shade);
                        c.Rect(x - 1, y - 1, 2, 2, shade); c.SetRaw(x + 1, y - 2, gold); c.SetRaw(x + 1, y - 1, gold); c.SetRaw(x + 2, y - 3, gold);
                    }
                    break;
                }
            case Plant.Plumeria:
                foreach (var (x, y, w) in new[] { (0, 17, 7), (8, 16, 8), (4, 19, 9) }) { c.Rect(x + 1, y, w - 2, 3, leaf); c.HLine(x, y + 1, w, leaf); c.HLine(x + 1, y + 2, w - 2, dark); }
                Stalk(8, 14);
                foreach (var (x, y) in new[] { (4, 13), (9, 10), (12, 15) }) { Bloom(x, y, 2, Rgb(250, 244, 234), Rgb(240, 196, 204), gold); c.SetRaw(x, y - 1, gold); }
                break;
            case Plant.Ti:
                {
                    // A rosette of long red leaves
                    Color red = Rgb(196, 62, 98), lit = Rgb(236, 112, 136), deep = Rgb(128, 40, 82);
                    foreach (var (tipX, tipY) in new[] { (0, 13), (3, 6), (8, 3), (12, 6), (15, 13) })
                        for (int i = 0; i <= 18; i++)
                        {
                            float t = i / 18f;
                            int x = (int)MathF.Round(8 + (tipX - 8) * t), y = (int)MathF.Round(foot - 1 + (tipY - foot + 1) * (1 - (1 - t) * (1 - t)));
                            int w = t < 0.2f ? 1 : t < 0.75f ? 3 : 2;
                            for (int k = 0; k < w; k++) if (x - w / 2 + k is >= 0 and < CellWidth) c.SetRaw(x - w / 2 + k, y, k == 0 ? lit : k == w - 1 ? deep : red);
                        }
                    break;
                }
            case Plant.Fern:
                {
                    foreach (var (tipX, tipY) in new[] { (0, 17), (2, 9), (8, 6), (13, 9), (15, 17) })
                        for (int i = 0; i <= 16; i++)
                        {
                            float t = i / 16f;
                            int x = (int)MathF.Round(8 + (tipX - 8) * t), y = (int)MathF.Round(foot + (tipY - foot) * MathF.Sin(t * 2.1f) / MathF.Sin(2.1f) * (t < 1 ? 1f : 1f));
                            y = Math.Clamp(y, 1, foot);
                            int w = t < 0.15f ? 0 : (int)(3.2f * (1f - t) + 0.6f);
                            for (int k = -w; k <= w; k++) if (x + k is >= 0 and < CellWidth && (i % 2 == 0 || k == 0)) c.SetRaw(x + k, y, k <= 0 ? leaf : dark);
                        }
                    break;
                }
            case Plant.Heather:
                {
                    Color pink = Rgb(216, 138, 198), mid = Rgb(176, 98, 172), deep = Rgb(122, 72, 138);
                    for (int i = 0; i < 6; i++)
                    {
                        int x = 1 + i * 5 / 2, top = 14 + Math.Abs(i - 3) + (i % 2);
                        for (int y = top; y < foot - 1; y++) { c.SetRaw(x, y, y % 3 == 0 ? pink : mid); c.SetRaw(x + 1, y, y % 3 == 1 ? pink : deep); }
                        c.SetRaw(x, foot - 1, dark); c.SetRaw(x + 1, foot - 1, dark); c.SetRaw(x, foot, dark);
                    }
                    break;
                }
            case Plant.Bluebell:
                Blades(8, 8, 6, leaf, dark);
                foreach (var (x, top, way) in new[] { (5, 9, -1), (10, 6, 1) })
                {
                    Stalk(x, top);
                    for (int i = 0; i < 3; i++) { int bx = x + way * (i == 0 ? 2 : 1), by = top + i * 3; c.Rect(Math.Min(bx, bx + way), by, 2, 3, Rgb(122, 128, 232)); c.SetRaw(bx + (way > 0 ? 1 : 0), by + 2, Rgb(82, 82, 188)); c.SetRaw(bx, by - 1, stem); }
                }
                break;
            case Plant.Cosmos:
                Stalk(3, 12); Stalk(8, 7); Stalk(13, 11); Blades(8, 4, 5, leaf, dark);
                Bloom(3, 11, 2, Rgb(250, 176, 212), Rgb(222, 122, 176), gold); Bloom(8, 6, 2, Rgb(238, 110, 172), Rgb(196, 70, 138), gold); Bloom(12, 10, 2, Rgb(252, 226, 238), Rgb(232, 176, 206), gold);
                break;
            case Plant.Dandelion:
                Stalk(4, 16); Stalk(11, 12); Blades(7, 3, 6, leaf, dark);
                Bloom(4, 15, 2, Rgb(252, 212, 74), Rgb(230, 166, 50), Rgb(244, 190, 60));
                // One gone to seed
                Bloom(11, 11, 2, Rgb(240, 242, 244), Rgb(204, 210, 222), Rgb(176, 184, 200));
                break;
            case Plant.Castle:
                {
                    Color sand = Rgb(232, 200, 146), lit = Rgb(248, 224, 176), shade = Rgb(194, 154, 112), flag = Rgb(228, 84, 80);
                    void Tower(int x, int top, int w)
                    {
                        c.Rect(x, top, w, foot - top + 1, sand); c.VLine(x, top, foot - top + 1, lit); c.VLine(x + w - 1, top, foot - top + 1, shade);
                        for (int i = 0; i < w; i += 2) c.SetRaw(x + i, top - 1, lit);
                    }
                    Tower(1, 16, 4); Tower(11, 16, 4); c.Rect(4, 19, 8, 5, sand); c.HLine(4, 19, 8, lit); Tower(6, 12, 5);
                    c.Rect(7, 20, 3, 4, shade); c.VLine(8, 5, 7, Rgb(120, 86, 66)); c.Rect(9, 5, 4, 3, flag);
                    c.HLine(0, foot, 16, shade);
                    break;
                }
            case Plant.Ball:
                {
                    Color[] gores = { Rgb(232, 86, 80), Rgb(246, 244, 238), Rgb(80, 150, 224), Rgb(246, 244, 238), Rgb(248, 200, 76) };
                    for (int y = 0; y < 12; y++)
                        for (int x = 0; x < 12; x++)
                        {
                            float dx = x + 0.5f - 6f, dy = y + 0.5f - 6f, d = MathF.Sqrt(dx * dx + dy * dy);
                            if (d > 6f) continue;
                            int gore = Math.Clamp((int)((dx / MathF.Max(1f, MathF.Sqrt(MathF.Max(1f, 36f - dy * dy))) + 1f) * 2.5f), 0, 4);
                            c.SetRaw(2 + x, foot - 11 + y, dx + dy > 5.2f ? PixelCanvas.Shadow(gores[gore], 0.25f) : gores[gore]);
                        }
                    Pix.Outline(c);
                    break;
                }
            case Plant.Pail:
                {
                    var red = Tone.Of(228, 92, 84); var blue = Tone.Of(78, 146, 214);
                    for (int y = 0; y < 9; y++) { int half = 4 - y / 4; c.Rect(5 - half, foot - 8 + y, half * 2 + 1, 1, y == 0 ? red.Light : red.Base); c.SetRaw(5 + half, foot - 8 + y, red.Dark); }
                    foreach (var (x, y) in new[] { (1, 14), (2, 12), (3, 11), (4, 11), (5, 11), (6, 11), (7, 12), (8, 14) }) c.SetRaw(x + 1, y, Rgb(236, 236, 240));
                    c.Rect(12, 8, 2, 8, blue.Base); c.Rect(11, 7, 4, 2, blue.Light); c.Rect(11, 16, 4, 6, blue.Base); c.VLine(14, 16, 6, blue.Dark); c.Rect(12, 22, 2, 2, blue.Dark);
                    break;
                }
            default:
                {
                    // A bird of paradise: grey-green blades, and a bloom like a crested head
                    Blades(6, 15, 4, leaf, dark); Blades(10, 11, 4, leaf, dark);
                    Stalk(8, 8);
                    c.Rect(5, 7, 8, 2, Rgb(92, 146, 110)); c.Rect(12, 6, 3, 2, Rgb(206, 84, 72));
                    foreach (var (x, y) in new[] { (5, 2), (7, 0), (9, 1) }) { c.VLine(x, y, 7 - y, Rgb(250, 156, 54)); c.VLine(x + 1, y + 1, 6 - y, Rgb(226, 110, 42)); }
                    c.Rect(10, 4, 3, 2, Rgb(80, 104, 214));
                    break;
                }
        }
    }

    /// <summary>A palm's bark: rings where old leaves stood, lit from the left.</summary>
    public static PixelCanvas PalmBark()
    {
        var c = new PixelCanvas(16, 16);
        Color pale = Rgb(196, 164, 126), mid = Rgb(166, 132, 100), ring = Rgb(118, 88, 72);
        for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) c.SetRaw(x, y, (y + (x / 4 % 2)) % 5 == 4 ? ring : (y + (x / 4 % 2)) % 5 == 0 ? pale : mid);
        return c;
    }

    /// <summary>Half of a palm's leaf: its rib along the left edge, its tip at the top, the leaflets slanting out toward the tip with gaps between them.</summary>
    public static PixelCanvas Frond()
    {
        const int w = 16, h = 48;
        var c = new PixelCanvas(w, h);
        Color rib = Rgb(206, 214, 128), lit = Rgb(138, 202, 98), leaf = Rgb(108, 182, 88), dark = Rgb(74, 146, 78);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                // From its foot (the last row) to its tip: narrow, widest a third of the way up, then to a point
                float t = 1f - (y + 0.5f) / h, reach = w * MathF.Pow(MathF.Sin(MathF.Min(1f, t * 1.1f + 0.1f) * MathF.PI), 0.55f);
                int along = (y + x * 3 / 4) % 8;
                // The leaflets part only toward their ends, each cut to a point of its own
                if (x > reach - (along is 0 or 7 ? 4 : along is 1 or 6 ? 2 : 0) || along == 7 && x > w * 0.45f) continue;
                c.SetRaw(x, y, x < 1 ? rib : along is 1 or 2 ? lit : along >= 6 ? dark : leaf);
            }
        return c;
    }
}

internal static partial class TreeModels
{
    /// <summary>
    /// A palm: a trunk that leans and curves up, and nine leaves that rise and hang over, each in two halves that fall away from
    /// its rib. No higher than a plain tree with its crown.
    /// </summary>
    public static void Palm(MeshBatches batches, float cx, float cz, int seedX, int seedY, float scale, float y0, SeasonPalette season)
    {
        float s = (0.9f + Rand(seedX, seedY, 3) * 0.2f) * scale, lean = (Rand(seedX, seedY, 1801) - 0.5f) * 0.9f, away = (Rand(seedX, seedY, 1802) - 0.5f) * 0.3f, tall = 1.98f * s;
        var bark = batches.For(SceneTextures.PalmBark);
        const int rings = 4, sides = 5;
        Vector3 Spine(float t) => new(cx + lean * t * t * s, y0 + tall * t, cz + away * t * t * s);
        for (int i = 0; i < rings; i++)
        {
            float t0 = i / (float)rings, t1 = (i + 1) / (float)rings, r0 = (0.125f - 0.055f * t0 + (i == 0 ? 0.035f : 0f)) * s, r1 = (0.125f - 0.055f * t1) * s;
            var (a, b) = (Spine(t0), Spine(t1));
            for (int k = 0; k < sides; k++)
            {
                float a0 = k * MathF.Tau / sides, a1 = (k + 1) * MathF.Tau / sides;
                Vector3 d0 = new(MathF.Cos(a0), 0, MathF.Sin(a0)), d1 = new(MathF.Cos(a1), 0, MathF.Sin(a1));
                bark.Quad(a + d1 * r0, a + d0 * r0, b + d0 * r1, b + d1 * r1, new(k / 4f + 0.25f, -t0 * 3.4f), new(k / 4f, -t0 * 3.4f), new(k / 4f, -t1 * 3.4f), new(k / 4f + 0.25f, -t1 * 3.4f), Color.White, Vector3.Normalize(d0 + d1));
            }
        }
        var top = Spine(1f);
        // Nuts under the crown of one in three
        if (Rand(seedX, seedY, 1803) < 0.36f)
            for (int i = 0; i < 3; i++)
            {
                float a = i * 2.1f + Rand(seedX, seedY, 1804) * 6f;
                Icosphere.Add(batches.For(SceneTextures.White), top + new Vector3(MathF.Cos(a) * 0.12f, -0.09f, MathF.Sin(a) * 0.12f) * s, new Vector3(0.085f, 0.1f, 0.085f) * s, new Color(138, 96, 62, 255), 0, 1f, 0f, foot: new Color(92, 62, 52, 255));
            }
        var fronds = batches.For(SceneTextures.Frond);
        var tint = PixelCanvas.Mix(new Color(214, 236, 196, 255), Color.White, Rand(seedX, seedY, 4));
        const int leaves = 9, pieces = 3;
        for (int i = 0; i < leaves; i++)
        {
            float a = (i + 0.55f * Rand(seedX, seedY, 1810 + i)) * MathF.Tau / leaves, length = (1.02f + 0.24f * Rand(seedX, seedY, 1820 + i)) * s, rise = 0.3f + 0.3f * Rand(seedX, seedY, 1830 + i);
            Vector3 way = new(MathF.Cos(a), 0, MathF.Sin(a)), side = new(-way.Z, 0, way.X);
            Vector3 Rib(float t) => top + way * (length * (t - 0.08f * t * t)) + Vector3.UnitY * (length * (rise * 1.7f * t - (rise * 1.1f + 0.5f) * t * t));
            for (int p = 0; p < pieces; p++)
            {
                float t0 = p / (float)pieces, t1 = (p + 1) / (float)pieces;
                Vector3 r0 = Rib(t0), r1 = Rib(t1), along = Vector3.Normalize(r1 - r0);
                foreach (float half in new[] { -1f, 1f })
                {
                    // Each half hangs from the rib
                    Vector3 Out(Vector3 at) => at + side * (half * 0.27f * s) - Vector3.UnitY * (0.1f * s);
                    var normal = Vector3.Normalize(Vector3.Cross(side * half - Vector3.UnitY * 0.43f, along) * half + Vector3.UnitY * 0.8f);
                    if (normal.Y < 0) normal = -normal;
                    Color foot = MeshBuilder.Sway(tint, 0.15f + 0.45f * t0), tip = MeshBuilder.Sway(tint, 0.15f + 0.45f * t1);
                    Vector2 v0 = new(0, 1 - t0), v1 = new(0, 1 - t1), e0 = new(1, 1 - t0), e1 = new(1, 1 - t1);
                    // Seen from above; only the end of a leaf that hangs over to the north shows the camera its underside
                    bool under = p == pieces - 1 && way.Z < 0.2f, east = half > 0;
                    if (east || under) fronds.Quad(r0, Out(r0), Out(r1), r1, v0, e0, e1, v1, foot, tip, normal);
                    if (!east || under) fronds.Quad(Out(r0), r0, r1, Out(r1), e0, v0, v1, e1, foot, tip, normal);
                }
            }
        }
    }

    /// <summary>A clipped tree of a garden: on a bare stem a ball, a cone, or three tiers, one shape to a place.</summary>
    public static void Clipped(MeshBatches batches, float cx, float cz, int shape, int seedX, int seedY, float scale, float y0, SeasonPalette season)
    {
        float s = (0.97f + Rand(seedX, seedY, 3) * 0.06f) * scale;
        var tint = PixelCanvas.Mix(new Color(66, 148, 84, 255), new Color(84, 168, 86, 255), Rand(seedX, seedY, 4));
        if (season.Snow || season.RoundFrom.R > season.RoundFrom.G) tint = PixelCanvas.Mix(season.RoundFrom, season.RoundTo, 0.5f);
        batches.For(SceneTextures.Bark).Cylinder(new(cx, y0, cz), 0.075f * scale, 0.06f * scale, 0.85f * s, 6, Color.White, cap: false);
        var leaves = batches.For(SceneTextures.Leaves);
        void Ball(float up, float radius, float height, int light)
        {
            var top = MeshBuilder.Scale(PixelCanvas.Mix(tint, Groves.Sunlit(tint), 0.35f + 0.1f * light), 1f);
            var foot = new Color((int)(tint.R * 0.6f), (int)(tint.G * 0.66f), (int)(tint.B * 0.8f), 255);
            Icosphere.Add(leaves, new Vector3(cx, y0 + up * s, cz), new Vector3(radius, height, radius) * s, top, 1, 1.4f, 0.1f, foot: foot);
        }
        switch (shape % 3)
        {
            case 0: Ball(1.35f, 0.62f, 0.66f, 1); break;
            case 1: Ball(0.9f, 0.56f, 0.5f, 0); Ball(1.36f, 0.44f, 0.5f, 1); Ball(1.82f, 0.3f, 0.46f, 2); Ball(2.16f, 0.16f, 0.32f, 2); break;
            default: Ball(0.78f, 0.58f, 0.3f, 0); Ball(1.4f, 0.44f, 0.27f, 1); Ball(1.95f, 0.3f, 0.25f, 2); break;
        }
    }
}
