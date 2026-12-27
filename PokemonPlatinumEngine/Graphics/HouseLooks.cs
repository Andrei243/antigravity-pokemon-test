using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a house's wallpaper is patterned with, how its floor is laid and what its rug is woven in (style guide, "Rooms", "Houses of their own").</summary>
internal enum PaperPattern { Dots, Stripes, Check, Screens, Sprigs, Waves, Logs, Worn, Panels, Pilasters, Glazed }
internal enum FloorLay { Planks, Mats, Parquet, Tiles, Plates, Concrete, Slabs, Carpet }
internal enum RugWeave { Bordered, Striped, Round, None }

/// <summary>One house's look: its walls, its floor, its rug and its curtains.</summary>
internal sealed record HouseLook(string Name, Color Paper, Color Motif, PaperPattern Pattern, Tone Wainscot, Tone Trim, Tone Skirting,
    FloorLay Lay, Color Floor, Color Rug, Color RugTrim, RugWeave Weave, Color Curtain);

/// <summary>
/// The looks of the houses of the grid's regions (style guide, "Rooms", "Houses of their own"): each region has a handful,
/// and a house has one of them by a hash of its own name, the same on all its floors; a few places have a look of their own.
/// The picture's alone, and the same every run. GPU-free.
/// </summary>
internal static partial class HouseLooks
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Tone T(int r, int g, int b) => Tone.Of(Rgb(r, g, b));

    private static readonly Tone White = T(246, 244, 238), Cream = T(250, 244, 226), Walnut = T(126, 86, 62), Oak = T(178, 124, 82), Dark = T(92, 62, 48), Ink = T(70, 50, 44);

    private static readonly HouseLook
        Homely = new("Homely", Rgb(247, 234, 206), Rgb(226, 190, 150), PaperPattern.Sprigs, Oak, Cream, T(120, 84, 58), FloorLay.Planks, Rgb(206, 154, 104), Rgb(196, 78, 66), Rgb(242, 206, 126), RugWeave.Bordered, Rgb(226, 120, 96)),
        Lakeside = new("Lakeside", Rgb(214, 228, 240), Rgb(180, 204, 228), PaperPattern.Stripes, Walnut, White, T(82, 56, 44), FloorLay.Planks, Rgb(188, 142, 100), Rgb(72, 108, 172), Rgb(226, 234, 246), RugWeave.Striped, Rgb(110, 150, 206)),
        Sage = new("Sage", Rgb(222, 230, 206), Rgb(172, 196, 152), PaperPattern.Sprigs, T(122, 146, 108), White, T(80, 98, 74), FloorLay.Planks, Rgb(216, 184, 138), Rgb(110, 146, 92), Rgb(236, 230, 192), RugWeave.Round, Rgb(150, 182, 122)),
        Rose = new("Rose", Rgb(246, 224, 220), Rgb(228, 178, 178), PaperPattern.Dots, T(226, 216, 208), White, T(160, 134, 126), FloorLay.Parquet, Rgb(182, 128, 88), Rgb(190, 96, 116), Rgb(250, 226, 220), RugWeave.Round, Rgb(236, 160, 168)),
        Cabin = new("Cabin", Rgb(184, 134, 88), Rgb(148, 102, 66), PaperPattern.Logs, T(150, 104, 68), T(200, 152, 102), Ink, FloorLay.Planks, Rgb(158, 112, 76), Rgb(156, 58, 54), Rgb(236, 222, 196), RugWeave.Striped, Rgb(196, 70, 62)),
        Screens = new("Screens", Rgb(244, 238, 216), Rgb(140, 98, 66), PaperPattern.Screens, T(112, 78, 56), T(140, 98, 66), Ink, FloorLay.Mats, Rgb(196, 192, 128), Rgb(120, 48, 58), Rgb(220, 184, 110), RugWeave.None, Rgb(236, 228, 206)),
        Teahouse = new("Teahouse", Rgb(226, 214, 180), Rgb(196, 178, 136), PaperPattern.Check, Dark, T(116, 80, 56), Ink, FloorLay.Mats, Rgb(186, 188, 122), Rgb(66, 88, 110), Rgb(226, 214, 180), RugWeave.None, Rgb(84, 110, 134)),
        Mint = new("Mint", Rgb(214, 238, 228), Rgb(162, 212, 194), PaperPattern.Check, White, T(110, 176, 156), T(84, 140, 126), FloorLay.Tiles, Rgb(238, 232, 218), Rgb(92, 168, 150), Rgb(246, 246, 234), RugWeave.Bordered, Rgb(120, 192, 172)),
        Honey = new("Honey", Rgb(250, 230, 176), Rgb(236, 200, 122), PaperPattern.Stripes, T(196, 140, 84), Cream, T(132, 88, 54), FloorLay.Parquet, Rgb(196, 140, 86), Rgb(204, 122, 60), Rgb(252, 230, 170), RugWeave.Bordered, Rgb(238, 166, 82)),
        Seaside = new("Seaside", Rgb(218, 240, 244), Rgb(140, 200, 216), PaperPattern.Waves, White, T(120, 184, 204), T(150, 176, 186), FloorLay.Planks, Rgb(226, 200, 158), Rgb(64, 156, 176), Rgb(248, 246, 230), RugWeave.Striped, Rgb(98, 182, 204)),
        Coral = new("Coral", Rgb(252, 226, 206), Rgb(244, 168, 140), PaperPattern.Waves, T(236, 150, 122), White, T(166, 96, 80), FloorLay.Planks, Rgb(220, 184, 138), Rgb(234, 112, 92), Rgb(254, 236, 210), RugWeave.Round, Rgb(244, 150, 118)),
        Palm = new("Palm", Rgb(234, 240, 202), Rgb(158, 200, 114), PaperPattern.Sprigs, T(204, 166, 108), T(150, 188, 104), T(130, 102, 66), FloorLay.Mats, Rgb(214, 190, 140), Rgb(92, 152, 82), Rgb(244, 226, 150), RugWeave.Round, Rgb(140, 190, 96)),
        Slate = new("Slate", Rgb(216, 220, 230), Rgb(184, 192, 208), PaperPattern.Check, T(92, 102, 126), White, T(58, 64, 84), FloorLay.Parquet, Rgb(176, 136, 104), Rgb(74, 84, 116), Rgb(222, 188, 104), RugWeave.Bordered, Rgb(98, 112, 150)),
        Loft = new("Loft", Rgb(204, 132, 104), Rgb(232, 200, 178), PaperPattern.Worn, T(74, 72, 84), T(96, 92, 104), T(48, 46, 58), FloorLay.Tiles, Rgb(206, 206, 210), Rgb(70, 74, 92), Rgb(236, 180, 76), RugWeave.Striped, Rgb(92, 98, 122)),
        Lilac = new("Lilac", Rgb(236, 226, 244), Rgb(202, 180, 224), PaperPattern.Stripes, White, T(178, 154, 204), T(130, 110, 154), FloorLay.Parquet, Rgb(190, 146, 108), Rgb(140, 104, 178), Rgb(248, 236, 250), RugWeave.Bordered, Rgb(180, 146, 212)),
        Ship = new("Ship", Rgb(238, 242, 246), Rgb(196, 210, 226), PaperPattern.Stripes, T(52, 78, 128), T(214, 176, 98), T(34, 50, 86), FloorLay.Planks, Rgb(196, 144, 94), Rgb(166, 50, 58), Rgb(232, 196, 112), RugWeave.Bordered, Rgb(178, 58, 64)),
        Gloom = new("Gloom", Rgb(122, 108, 134), Rgb(100, 86, 114), PaperPattern.Worn, T(76, 58, 66), T(128, 112, 116), T(46, 36, 44), FloorLay.Planks, Rgb(112, 84, 78), Rgb(104, 36, 54), Rgb(168, 138, 88), RugWeave.Bordered, Rgb(112, 46, 62));

    // The first of these a room's name holds gives it its look
    private static readonly (string Part, HouseLook Look)[] Own =
    {
        ("OldChateau", Gloom), ("PokemonTower", Gloom), ("LostTower", Gloom), ("CelestialTower", Gloom), ("StrangeHouse", Gloom), ("HouseOfMemories", Gloom), ("AbandonedShip", Gloom), ("PokemonMansion_", Gloom),
        ("SSAnne", Ship), ("SSAqua", Ship), ("SSTidal", Ship), ("Seagallop", Ship), ("Harbor", Ship), ("Harbour", Ship), ("Lighthouse", Ship), ("Sailor", Ship), ("SeashoreHouse", Coral),
        ("KurtsHouse", Screens), ("DanceTheat", Screens), ("Kimono", Screens), ("Celestic", Teahouse), ("Kitakami", Screens),
        ("Snowpoint", Cabin), ("Route217", Cabin), ("Route216", Cabin), ("Lodge", Cabin), ("Cabin", Cabin), ("Blackthorn", Teahouse), ("IcicleTown", Cabin), ("Fortree", Cabin),
        ("PlayerHouse", Homely), ("PlayersHouse", Homely), ("BrendansHouse", Coral), ("MaysHouse", Seaside), ("RivalHouse", Lakeside), ("PoffinHouse", Rose), ("FlowerShop", Sage)
    };

    private static readonly Dictionary<string, HouseLook[]> Regions = new(StringComparer.OrdinalIgnoreCase)
    {
        ["Sinnoh"] = new[] { Homely, Lakeside, Sage, Rose, Cabin, Honey },
        ["Kanto"] = new[] { Mint, Honey, Screens, Lakeside, Homely, Rose },
        ["Johto"] = new[] { Screens, Teahouse, Honey, Sage, Screens, Homely },
        ["Hoenn"] = new[] { Seaside, Coral, Palm, Honey, Mint, Seaside },
        ["Unova"] = new[] { Slate, Loft, Lakeside, Sage, Honey, Lilac },
        ["Kalos"] = new[] { Lilac, Rose, Slate, Honey, Sage, Lakeside },
        ["Alola"] = new[] { Palm, Coral, Seaside, Honey }
    };

    internal static IEnumerable<HouseLook> All => new[] { Homely, Lakeside, Sage, Rose, Cabin, Screens, Teahouse, Mint, Honey, Seaside, Coral, Palm, Slate, Loft, Lilac, Ship, Gloom };

    private static readonly ConcurrentDictionary<string, HouseLook?> known = new();

    /// <summary>A house's look, or null for a room that is no house, or one of an open region, which has walls and floors of its own make.</summary>
    public static HouseLook? Of(Map map)
    {
        if (!map.IsIndoors || map.Interior is not (InteriorStyle.House or InteriorStyle.Lab) || map.Hall != null || RoomInTheRound.Is(map)) return null;
        var look = known.GetOrAdd(map.Name, name => OfName(name, RegionDatabase.RegionOfMap(name)?.Id ?? ""));
        // (a tower's bare rooms and a works' are a laboratory's to the import: only the haunted ones and the great halls have a look here)
        return map.Interior == InteriorStyle.House || look == Gloom || look != null && map.IsStreamed && IsHall(look) ? look : null;
    }

    /// <summary>The same by the room's name and its region's.</summary>
    internal static HouseLook? OfName(string name, string region)
    {
        // (a base and a home of the player's are furnished by the player)
        if (name.Contains("SecretBase", StringComparison.Ordinal) || name.StartsWith("Home", StringComparison.Ordinal) && !name.StartsWith("HomeT", StringComparison.Ordinal)) return null;
        foreach (var (part, look) in Own) if (name.Contains(part, StringComparison.Ordinal)) return look;
        foreach (var (part, look) in GreatHalls) if (name.Contains(part, StringComparison.Ordinal)) return look;
        if (name.EndsWith("Dojo", StringComparison.Ordinal)) return Screens;
        if (!Regions.TryGetValue(region, out var looks)) return null;
        return looks[Hash(HouseOf(name)) % (uint)looks.Length];
    }

    // The house a room belongs to: its name without the floor it is on
    internal static string HouseOf(string name)
    {
        int end = name.Length;
        if (end > 2 && name[end - 1] == 'F' && char.IsAsciiDigit(name[end - 2]))
        {
            end -= 2;
            while (end > 0 && char.IsAsciiDigit(name[end - 1])) end--;
            if (end > 0 && name[end - 1] == 'B') end--;
            if (end > 0 && name[end - 1] == '_') end--;
        }
        return name[..end];
    }

    internal static uint Hash(string text)
    {
        uint h = 2166136261;
        foreach (char c in text) h = (h ^ c) * 16777619;
        return h ^ h >> 15;
    }

    private static uint Pick(int x, int y, int salt) => (uint)(GroundBaker.Rand01(x, y, salt) * 65536f);

    // ------------------------------------------------------------------ the floor

    /// <summary>A texel of a house's floor: planks eight deep, mats two tiles by one bound in cloth, blocks of parquet, or tiles.</summary>
    public static Color FloorTexel(HouseLook look, int x, int y)
    {
        var mid = look.Floor;
        switch (look.Lay)
        {
            case FloorLay.Mats:
            {
                // Mats of woven straw, each course of them half a mat along from the last, a cloth border down their long sides
                int row = y / 32, along = x + (row & 1) * 32, mat = along / 64, lx = along % 64, ly = y % 32;
                if (ly is 0 or 1 or 30 or 31) return look.Name == "Palm" ? PixelCanvas.Shadow(mid, 0.3f) : Rgb(92, 104, 72);
                if (lx is 0 or 63) return PixelCanvas.Shadow(mid, 0.28f);
                var straw = Pick(mat, row, 811) % 3 == 0 ? PixelCanvas.Shadow(mid, 0.05f) : mid;
                return ly % 4 == 3 ? PixelCanvas.Shadow(straw, 0.09f) : straw;
            }
            case FloorLay.Parquet:
            {
                // Blocks half a tile square of four strips each, turned by turns
                int bx = x / 16, by = y / 16, lx = x % 16, ly = y % 16;
                bool turned = (bx + by) % 2 == 0;
                int across = turned ? ly : lx, strip = across / 4, along = turned ? lx : ly;
                if (across % 4 == 3 || along == 15) return PixelCanvas.Shadow(mid, 0.24f);
                uint pick = Pick(bx * 4 + strip, by * 7 + (turned ? 1 : 0), 813) % 4;
                return pick == 0 ? PixelCanvas.Light1(mid, 0.12f) : pick == 1 ? PixelCanvas.Shadow(mid, 0.08f) : mid;
            }
            case FloorLay.Tiles:
            {
                int lx = x % 16, ly = y % 16;
                var tile = (x / 16 + y / 16) % 2 == 0 ? mid : PixelCanvas.Mix(mid, look.Wainscot.Base, 0.22f);
                return lx == 15 || ly == 15 ? PixelCanvas.Shadow(mid, 0.22f) : lx == 0 || ly == 0 ? PixelCanvas.Light1(tile, 0.35f) : tile;
            }
            case FloorLay.Plates or FloorLay.Concrete or FloorLay.Slabs or FloorLay.Carpet:
                return HallFloorTexel(look, x, y);
            default:
            {
                int row = y / 8, along = x + row * 23 % 56, plank = along / 56, j = along % 56;
                if (y % 8 == 7 || j == 0) return PixelCanvas.Shadow(mid, 0.27f);
                uint pick = Pick(plank, row, 601) % 5;
                var tone = pick == 0 ? PixelCanvas.Light1(mid, 0.16f) : pick == 1 ? PixelCanvas.Shadow(mid, 0.06f) : mid;
                int grain = 12 + (int)(Pick(plank, row, 602) % 24);
                return Pick(plank, row, 603) % 3 == 0 && y % 8 == 3 && j >= grain && j < grain + 7 ? PixelCanvas.Shadow(tone, 0.1f) : tone;
            }
        }
    }

    // ------------------------------------------------------------------ the walls

    /// <summary>A texel of a house's wallpaper, <paramref name="y"/> rows under the crown: every pattern repeats each sixteen texels along, as a room's wall does.</summary>
    public static Color PaperTexel(HouseLook look, int x, int y)
    {
        if (HallPaperTexel(look, x, y) is { } sheet) return sheet;
        var (paper, motif) = (look.Paper, look.Motif);
        int row = y / 14, my = y % 14, mx = (x + row % 2 * 8) % 16;
        bool on = look.Pattern switch
        {
            // Two narrow stripes and a broad one's rest
            PaperPattern.Stripes => x % 16 is 0 or 1 or 4 or 5,
            // A windowpane check
            PaperPattern.Check => x % 8 is 0 or 1 && y / 2 % 4 != 0 || y % 8 is 0 or 1,
            // Paper screens in a lattice of timber
            PaperPattern.Screens => x % 16 is 0 or 1 || my is 0 or 1,
            // A sprig: two leaves on a stalk under a bud
            PaperPattern.Sprigs => mx is 7 or 8 && my is >= 7 and <= 10 || mx is 5 or 6 && my is 5 or 6 || mx is 9 or 10 && my is 5 or 6 || mx is 7 or 8 && my is 3 or 4,
            // A crest and its fall
            PaperPattern.Waves => my is 7 or 8 && mx is >= 2 and <= 6 || my is 5 or 6 && mx is >= 6 and <= 10 || my is 7 or 8 && mx is 10 or 11,
            _ => mx is 7 or 8 && my is 6 or 7
        };
        if (look.Pattern == PaperPattern.Logs)
        {
            // Logs ten rows deep, lit along their tops, dark where two meet
            int ly = y % 10;
            return ly == 9 ? PixelCanvas.Shadow(motif, 0.25f) : ly is 0 or 1 ? PixelCanvas.Light1(paper, 0.16f) : ly >= 6 ? motif : paper;
        }
        if (look.Pattern == PaperPattern.Worn)
        {
            // Bricks in Unova's lofts; in a gloomy house a paper gone dark in blocks, its damask half worn away
            if (look.Name == "Loft") return y % 7 == 6 || (x + y / 7 % 2 * 8) % 16 == 15 ? motif : y % 7 == 0 ? PixelCanvas.Light1(paper, 0.12f) : paper;
            if (y > 24 && Pick(x % 16 / 4, y / 6, 821) % 3 == 0) return PixelCanvas.Shadow(paper, 0.12f);
        }
        return on ? motif : y == 0 ? PixelCanvas.Shadow(paper, 0.14f) : paper;
    }

    // ------------------------------------------------------------------ what an import has no name for

    // Whether a room's floor is all at one height (an imported room carries its heights, though it is level)
    private static bool IsLevel(Map map)
    {
        if (!map.HasRelief) return true;
        float? first = null;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (map.GetGroundTile(x, y) is TileType.Wall or TileType.Void) continue;
                float at = Relief.At(map, x + 0.5f, y + 0.5f);
                if (first is { } level && MathF.Abs(at - level) > 0.01f) return false;
                first ??= at;
            }
        return true;
    }

    /// <summary>
    /// The furniture of an imported house that its import knows only as blocked tiles, and which stood there as blocks of wall:
    /// a block on the open floor is a table, a tile alone in a corner or by a wall a plant, and a pair of them by the front wall
    /// two. Nothing of the kind in a room made by hand, whose inner walls are walls.
    /// </summary>
    public static List<Prop> BlocksOf(Map map)
    {
        var found = new List<Prop>();
        if (!map.IsStreamed) return found;
        var hall = Of(map) is { } own && IsHall(own) ? own.Name : null;
        var (left, back) = map.RoomCorner();
        int right = map.Width - 1, front = map.Height - 1;
        bool In(int x, int y) => x >= left && x < right && y >= back && y < front;
        bool Wall(int x, int y) => In(x, y) && map.GetGroundTile(x, y) == TileType.Wall;
        var seen = new HashSet<(int, int)>();
        for (int y = back; y < front; y++)
            for (int x = left; x < right; x++)
            {
                if (!Wall(x, y) || !seen.Add((x, y))) continue;
                var tiles = new List<(int X, int Y)> { (x, y) };
                bool other = false;
                for (int i = 0; i < tiles.Count; i++)
                    foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                    {
                        int nx = tiles[i].X + dx, ny = tiles[i].Y + dy;
                        if (Wall(nx, ny)) { if (seen.Add((nx, ny))) tiles.Add((nx, ny)); }
                        else if (map.InBounds(nx, ny) && map.GetGroundTile(nx, ny) == TileType.Void) other = true;
                    }
                int x0 = tiles.Min(t => t.X), x1 = tiles.Max(t => t.X), y0 = tiles.Min(t => t.Y), y1 = tiles.Max(t => t.Y), w = x1 - x0 + 1, d = y1 - y0 + 1;
                // What reaches the back wall is the wall come forward, and what is no rectangle a partition
                if (other || y0 == back || tiles.Count != w * d || tiles.Any(t => map.GetWarpAt(t.X, t.Y) != null || map.PartitionAt(t.X, t.Y) != PartitionLook.Wall)) continue;
                bool open = x0 > left && x1 < right - 1 && y1 < front - 1;
                if (hall is "Hideout" or "Tides" or "Works" && w * d <= 6)
                    foreach (var (bx, by) in tiles) found.Add(new Prop { Type = PropType.Crates, X = bx, Y = by, Width = 1, Depth = 1 });
                else if (hall is "Gallery" or "Oceanic" && w <= 6 && d <= 3) found.Add(new Prop { Type = PropType.DisplayCase, X = x0, Y = y0, Width = w, Depth = d });
                else if (open && w is >= 2 and <= 6 && d <= 3) found.Add(new Prop { Type = PropType.Table, X = x0, Y = y0, Width = w, Depth = d });
                else if (d == 1 && w <= 2)
                    for (int i = 0; i < w; i++) found.Add(new Prop { Type = PropType.Plant, X = x0 + i, Y = y0, Width = 1, Depth = 1 });
            }
        return found;
    }

    // ------------------------------------------------------------------ rugs

    /// <summary>
    /// Where a house's rug lies: round its largest table, a tile out on every side that is open floor, or on the open floor
    /// nearest its middle where it has none; null in a room too small or too full, or one that is matted. In tiles.
    /// </summary>
    public static (int X, int Y, int Width, int Height)? RugOf(Map map, HouseLook look)
    {
        if (look.Weave == RugWeave.None || !IsLevel(map) || map.Name.EndsWith("_Gym", StringComparison.Ordinal)) return null;
        var (left, back) = map.RoomCorner();
        int right = map.Width - 1, front = map.Height - 1;
        // (one that has a rug of its own keeps to it)
        if (right - left < 5 || front - back < 4 || map.Props.Exists(p => p.Type == PropType.Rug && p.Width * p.Depth >= 4)) return null;
        bool Ground(int x, int y) => x >= left && x < right && y > back && y < front && map.GetGroundTile(x, y) == TileType.Floor && map.GetWarpAt(x, y) == null;
        bool Bare(int x, int y) => Ground(x, y) && !map.Props.Exists(p => p.Covers(x, y));
        (int, int, int, int)? best = null;
        int most = 0;
        foreach (var table in map.Props.Where(p => p.Type == PropType.Table).Concat(BlocksOf(map).Where(p => p.Type == PropType.Table)).Where(p => p.Width * p.Depth >= 2))
        {
            if (table.Width * table.Depth <= most || table.Width > (look.Name == "Gloom" ? 20 : 6)) continue;
            int tw = table.Width, th = table.Depth;
            int x0 = table.X - 1, y0 = table.Y - 1, x1 = table.X + tw, y1 = table.Y + th;
            // It draws in from a side where something else stands or the wall is
            bool Side(Func<int, (int X, int Y)> along, int count) => Enumerable.Range(0, count).All(i => Ground(along(i).X, along(i).Y) && !map.Props.Exists(p => p != table && p.Type is not (PropType.Chair or PropType.Cushion) && p.Covers(along(i).X, along(i).Y)));
            if (!Side(i => (x0, y0 + 1 + i), th)) x0++;
            if (!Side(i => (x1, y0 + 1 + i), th)) x1--;
            if (!Side(i => (x0 + i, y0), x1 - x0 + 1)) y0++;
            if (!Side(i => (x0 + i, y1), x1 - x0 + 1)) y1--;
            if (y1 - y0 + 1 <= th && x1 - x0 + 1 <= tw) continue;
            most = tw * th;
            best = (x0, y0, x1 - x0 + 1, y1 - y0 + 1);
        }
        if (best is { } under) return under;
        foreach (var (w, h) in new[] { (4, 3), (3, 2), (2, 2) })
        {
            float near = float.MaxValue, cx = (left + right) / 2f, cy = (back + front) / 2f;
            for (int y = back + 1; y + h <= front; y++)
                for (int x = left; x + w <= right; x++)
                {
                    bool open = true;
                    for (int j = 0; j < h && open; j++) for (int i = 0; i < w && open; i++) open = Bare(x + i, y + j);
                    float away = MathF.Abs(x + w / 2f - cx) + MathF.Abs(y + h / 2f - cy);
                    if (open && away < near) (near, best) = (away, (x, y, w, h));
                }
            if (best != null) return best;
        }
        return null;
    }

    /// <summary>Lays a house's rug on its floor's canvas.</summary>
    public static void PaintRug(PixelCanvas floor, Map map, HouseLook look)
    {
        if (RugOf(map, look) is not { } at) return;
        const int tile = GroundBaker.ArtTile, inset = 5;
        int ox = at.X * tile + inset, oy = at.Y * tile + inset, w = at.Width * tile - 2 * inset, h = at.Height * tile - 2 * inset;
        var (field, trim) = (look.Rug, look.RugTrim);
        var deep = PixelCanvas.Shadow(field, 0.24f);
        var soft = PixelCanvas.Light1(field, 0.14f);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                Color col;
                if (look.Weave == RugWeave.Round)
                {
                    // An oval braided in rings four texels wide
                    float u = (x + 0.5f - w / 2f) / (w / 2f), v = (y + 0.5f - h / 2f) / (h / 2f), d = 1f - MathF.Sqrt(u * u + v * v);
                    if (d < 0f) continue;
                    int ring = (int)(d * MathF.Min(w, h) / 2f / 4f);
                    col = d * MathF.Min(w, h) / 2f < 1.2f ? deep : ring % 4 == 1 ? trim : ring % 4 == 3 ? soft : field;
                }
                else
                {
                    int edge = Math.Min(Math.Min(x, w - 1 - x), Math.Min(y, h - 1 - y));
                    if (look.Weave == RugWeave.Striped)
                    {
                        // Bands across it, a fringe at both ends
                        if (x < 3 || x >= w - 3) { if (y % 4 < 2) continue; col = trim; }
                        else { int band = x / 6 % 6; col = y == 0 || y == h - 1 ? deep : band == 0 ? trim : band == 3 ? soft : band is 2 or 4 ? deep : field; }
                    }
                    else
                    {
                        // A border between two lines, and a lozenge at every tile of the field
                        int lx = Math.Abs((x - w / 2) % 32 + (x < w / 2 ? 32 : 0) - 16), ly = Math.Abs((y - h / 2) % 32 + (y < h / 2 ? 32 : 0) - 16), away = lx / 2 * 2 + ly / 2 * 2;
                        col = edge == 0 ? deep : edge is 3 or 4 ? trim : edge is 8 ? trim : edge < 8 ? soft : edge > 11 && away is >= 8 and < 12 ? trim : edge > 11 && away < 4 ? trim : field;
                    }
                }
                floor.SetRaw(ox + x, oy + y, col);
            }
    }

    // ------------------------------------------------------------------ what hangs on the walls

    internal enum Hung { Window, Sea, Peaks, Ball, Flowers, Clock, Shelf, Plates, Scroll, Vent, Pipes, Gauges, Monitor, Chart, Banner }

    /// <summary>
    /// What hangs on the bare stretches of a house's back wall: one thing to every third tile or so, never over furniture that
    /// stands at the wall, a way through it or anything that hangs there already; and in a house above the ground with no
    /// window, a window first.
    /// </summary>
    public static List<(Hung What, int X, int Width)> OnTheWalls(Map map, HouseLook look)
    {
        var hung = new List<(Hung, int, int)>();
        if (!IsLevel(map)) return hung;
        var (left, back) = map.RoomCorner();
        int right = map.Width - 1;
        bool Free(int x) => x >= left && x < right && map.GetGroundTile(x, back) != TileType.Wall && map.GetWarpAt(x, back) == null && map.GetWarpAt(x, back - 1) == null
            && !map.Props.Exists(p => x >= p.X && x < p.X + p.Width && p.Y <= back);
        bool window = map.Props.Exists(p => p.Type == PropType.Window) || map.Name.Contains("B1F", StringComparison.Ordinal) || map.Name.Contains("B2F", StringComparison.Ordinal) || look.Name is "Gloom" or "Hideout" or "Tides" or "Works" or "Arcade" or "Station";
        int own = (int)(Hash(map.Name) % 9973), pane = -9;
        if (!window)
        {
            // The window in the middle of the longest bare stretch
            int longest = 1;
            for (int x = left; x < right; x++)
            {
                int run = 0;
                while (Free(x + run)) run++;
                if (run > longest) (longest, pane) = (run, x + (run - 2) / 2);
                x += run;
            }
            if (pane >= 0) hung.Add((Hung.Window, pane, 2));
        }
        for (int x = left; x < right; x++)
        {
            if (!Free(x) || x >= pane && x < pane + 2) continue;
            if (Pick(x, own, 831) % 3 == 0) continue;
            uint pick = Pick(x, own, 832);
            Hung what = HallHangs(look, pick) is { } its ? its : look.Name is "Screens" or "Teahouse" ? (pick % 4) switch { 0 => Hung.Scroll, 1 => Hung.Peaks, 2 => Hung.Shelf, _ => Hung.Scroll }
                : look.Name == "Gloom" ? pick % 2 == 0 ? Hung.Peaks : Hung.Clock
                : (pick % 7) switch { 0 => Hung.Clock, 1 => Hung.Sea, 2 => Hung.Peaks, 3 => Hung.Ball, 4 => Hung.Flowers, 5 => Hung.Shelf, _ => Hung.Plates };
            // (never the same thing twice)
            if (!Repeats(what) && hung.Any(h => h.Item1 == what)) continue;
            hung.Add((what, x, 1));
            x += 1 + (int)(pick / 7 % 2);
        }
        return hung;
    }

    /// <summary>Hangs a house's things on its back wall.</summary>
    public static void HangOnTheWalls(KitBuilder kit, Map map, HouseLook look)
    {
        var (_, back) = map.RoomCorner();
        foreach (var (what, x, _) in OnTheWalls(map, look))
        {
            if (what == Hung.Window) continue;   // (built as a room's own windows are, with its daylight)
            kit.Origin = new System.Numerics.Vector3(x, Relief.At(map, x + 0.5f, back + 0.5f), back - 1);
            switch (what)
            {
                case Hung.Clock: kit.Card(8, 24, 32.5f, 50, 66, kit.Face("clock", 16, 16, PropModels.PaintClock)); break;
                case Hung.Shelf: kit.Card(2, 30, 32.6f, 42, 60, kit.Face("hung.shelf", 28, 18, PaintShelf)); break;
                case Hung.Plates: kit.Card(2, 30, 32.5f, 46, 62, kit.Face($"hung.plates.{look.Name}", 28, 16, c => PaintPlates(c, look))); break;
                case Hung.Vent: kit.Card(4, 28, 32.5f, 50, 64, kit.Face("hung.vent", 24, 14, PaintVent)); break;
                case Hung.Pipes: kit.Card(0, 32, 32.6f, 46, 68, kit.Face("hung.pipes", 32, 22, PaintPipes)); break;
                case Hung.Gauges: kit.Card(3, 29, 32.5f, 42, 62, kit.Face("hung.gauges", 26, 20, PaintGauges)); break;
                case Hung.Monitor: kit.Card(3, 29, 32.5f, 42, 62, kit.Face("hung.monitor", 26, 20, PaintMonitor)); break;
                case Hung.Chart: kit.Card(2, 30, 32.5f, 42, 62, kit.Face("hung.chart", 28, 20, PaintChart)); break;
                case Hung.Banner: kit.Card(8, 24, 32.5f, 34, 68, kit.Face($"hung.banner.{look.Name}", 16, 34, c => PaintBanner(c, look))); break;
                case Hung.Scroll: kit.Card(9, 23, 32.5f, 34, 68, kit.Face("hung.scroll", 14, 34, PaintScroll)); break;
                default: kit.Card(3, 29, 32.5f, 42, 62, kit.Face($"hung.{what}", 26, 20, c => PaintPicture(c, what))); break;
            }
        }
        kit.Origin = System.Numerics.Vector3.Zero;
    }

    /// <summary>A framed picture 26 by 20: a sail on the sea, snowy peaks at dusk, a Poké Ball's print, a vase of flowers.</summary>
    internal static void PaintPicture(PixelCanvas c, Hung what)
    {
        Pix.Raised(c, 0, 0, 26, 20, what is Hung.Ball or Hung.Flowers ? T(236, 230, 216) : T(168, 116, 72));
        switch (what)
        {
            case Hung.Sea:
                c.Rect(2, 2, 22, 9, Rgb(250, 214, 168)); c.Rect(2, 2, 22, 4, Rgb(246, 176, 142));
                c.Rect(2, 11, 22, 7, Rgb(70, 132, 184)); c.Rect(2, 11, 22, 1, Rgb(150, 200, 226));
                foreach (var (x, y) in new[] { (5, 14), (17, 13), (10, 16) }) c.Rect(x, y, 4, 1, Rgb(136, 188, 220));
                for (int i = 0; i < 6; i++) c.Rect(12, 5 + i, 1 + i, 1, Rgb(250, 248, 240));
                c.Rect(9, 11, 9, 2, Rgb(140, 72, 58));
                break;
            case Hung.Peaks:
                c.Rect(2, 2, 22, 16, Rgb(108, 96, 156)); c.Rect(2, 8, 22, 10, Rgb(196, 132, 160)); c.Rect(2, 12, 22, 6, Rgb(238, 178, 150));
                for (int x = 2; x < 24; x++)
                {
                    int far = 6 + Math.Abs(x - 16) * 2 / 3, near = 9 + Math.Abs(x - 8) * 3 / 4;
                    if (far < 18) { c.VLine(x, far, 18 - far, Rgb(96, 100, 148)); c.VLine(x, far, Math.Min(3, 18 - far), Rgb(240, 240, 250)); }
                    if (near < 18) c.VLine(x, near, 18 - near, Rgb(62, 66, 104));
                }
                break;
            case Hung.Ball:
                c.Rect(2, 2, 22, 16, Rgb(248, 226, 150));
                BuildingArt.BallRoundel(c, 6, 3, 14);
                break;
            default:
                c.Rect(2, 2, 22, 16, Rgb(204, 226, 222)); c.Rect(2, 14, 22, 4, Rgb(170, 126, 92));
                c.Rect(10, 10, 6, 6, Rgb(92, 128, 190)); c.Rect(10, 10, 2, 6, Rgb(136, 170, 222));
                foreach (var (x, y, col) in new[] { (6, 4, Rgb(232, 96, 104)), (11, 3, Rgb(250, 206, 92)), (16, 5, Rgb(232, 130, 176)) })
                {
                    c.Rect(x + 1, y + 4, 2, 12 - y - 4 > 0 ? 12 - y - 4 : 1, Rgb(88, 142, 84));
                    Pix.Disc(c, x, y, 5, col); c.Rect(x + 2, y + 2, 1, 1, Rgb(255, 246, 214)); c.Rect(x + 1, y + 2, 1, 1, Rgb(255, 246, 214));
                }
                break;
        }
        Pix.Shade(c, 2, 2, 22, 1, 0.2f);
    }

    /// <summary>A shelf on the wall with a pot, a few books and a jug: 28 by 18, clear round them.</summary>
    internal static void PaintShelf(PixelCanvas c)
    {
        var wood = T(158, 108, 70);
        Pix.Raised(c, 0, 13, 28, 3, wood);
        c.Rect(3, 16, 2, 2, wood.Dark); c.Rect(23, 16, 2, 2, wood.Dark);
        // Books, leaning on a jug
        int x = 2;
        foreach (var (w, h, col) in new[] { (3, 9, Rgb(200, 72, 70)), (3, 11, Rgb(70, 116, 190)), (2, 8, Rgb(236, 224, 196)), (3, 10, Rgb(86, 158, 104)) })
        {
            c.Rect(x, 13 - h, w, h, col); c.Rect(x, 13 - h, 1, h, PixelCanvas.Light1(col, 0.3f));
            x += w;
        }
        c.Rect(18, 7, 6, 6, Rgb(204, 112, 72)); c.Rect(18, 7, 6, 1, Rgb(232, 150, 104)); c.Rect(22, 8, 2, 5, Rgb(160, 80, 54));
        c.Rect(17, 3, 3, 4, Rgb(86, 160, 88)); c.Rect(20, 1, 3, 6, Rgb(120, 192, 104)); c.Rect(23, 3, 2, 4, Rgb(86, 160, 88));
    }

    /// <summary>Three painted plates in a row: 28 by 16.</summary>
    internal static void PaintPlates(PixelCanvas c, HouseLook look)
    {
        foreach (var (x, y, size, col) in new[] { (0, 6, 8, look.Curtain), (9, 0, 10, look.Rug), (20, 6, 8, look.Curtain) })
        {
            Pix.Disc(c, x, y, size, Rgb(214, 210, 206)); Pix.Disc(c, x, y, size - 1, Rgb(250, 248, 242));
            Pix.Disc(c, x + size / 2 - 2, y + size / 2 - 2, 4, col);
        }
    }

    /// <summary>A hanging scroll with a branch in ink and red blossom: 14 by 34.</summary>
    internal static void PaintScroll(PixelCanvas c)
    {
        c.Rect(0, 0, 14, 2, Rgb(92, 60, 46)); c.Rect(0, 32, 14, 2, Rgb(92, 60, 46));
        c.Rect(1, 2, 12, 30, Rgb(92, 116, 128)); c.Rect(2, 6, 10, 22, Rgb(248, 242, 222));
        var ink = Rgb(70, 58, 62);
        c.Rect(4, 18, 2, 9, ink); c.Rect(5, 13, 2, 6, ink); c.Rect(7, 10, 2, 4, ink); c.Rect(3, 14, 2, 2, ink);
        foreach (var (x, y) in new[] { (8, 8), (4, 11), (9, 13), (3, 16) }) c.Rect(x, y, 2, 2, Rgb(212, 76, 84));
        c.Rect(9, 24, 2, 3, Rgb(196, 58, 60));
    }
}
