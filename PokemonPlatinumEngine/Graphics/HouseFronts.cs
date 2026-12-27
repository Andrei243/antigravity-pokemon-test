using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands at the foot of a town's front walls (style guide, "Buildings", "House fronts"): pots and tubs, a woodpile, barrels,
/// nets by the sea, a sled in the snow, a bicycle in the city, and a pair of pennants in the Leader's colours either side of a
/// Gym's door. Each stands within a quarter of a tile of the wall, behind whoever walks along it, and is in nobody's way: the
/// picture's alone, by a hash of its tile, the same every run. GPU-free.
/// </summary>
internal static class HouseFronts
{
    internal enum Thing { Pot, Pots, Tub, Barrel, Fruit, Woodpile, Churns, Bucket, Bicycle, Nets, Buoys, Rope, Sled, StoneLantern, Umbrellas, Dustbin, News, Cat, Pennant }

    /// <summary>A thing at a wall: its middle, in texels from the building's west end, and what it is.</summary>
    internal readonly record struct Standing(Thing What, int Middle);

    private static readonly Thing[]
        Village = { Thing.Pot, Thing.Pots, Thing.Tub, Thing.Barrel, Thing.Woodpile, Thing.Churns, Thing.Bucket, Thing.Fruit, Thing.Cat },
        City = { Thing.Tub, Thing.Pots, Thing.Bicycle, Thing.Dustbin, Thing.News, Thing.Umbrellas, Thing.Pot },
        Sea = { Thing.Nets, Thing.Buoys, Thing.Rope, Thing.Barrel, Thing.Pots, Thing.Fruit, Thing.Pot },
        Snow = { Thing.Sled, Thing.Woodpile, Thing.Barrel, Thing.Woodpile, Thing.Bucket },
        Old = { Thing.StoneLantern, Thing.Barrel, Thing.Tub, Thing.Umbrellas, Thing.Pots, Thing.Bucket },
        Works = { Thing.Barrel, Thing.Barrel, Thing.Dustbin },
        Shop = { Thing.Fruit, Thing.News, Thing.Pots, Thing.Tub };

    /// <summary>What a building's front is given to stand before it.</summary>
    internal static IReadOnlyList<Thing> SetOf(BuildingInfo b, Architecture town) => b.Kind switch
    {
        BuildingKind.PokeMart or BuildingKind.Shop => Shop,
        BuildingKind.Factory or BuildingKind.Warehouse or BuildingKind.PowerPlant => Works,
        BuildingKind.House or BuildingKind.Apartments or BuildingKind.Mansion or BuildingKind.Hotel => town switch
        {
            Architecture.Snow => Snow,
            Architecture.City or Architecture.Brick or Architecture.Townhouse or Architecture.Metropolis or Architecture.Uptown or Architecture.Skyline or Architecture.Plaza or Architecture.Gallery
                or Architecture.Lumiose or Architecture.Dynamo or Architecture.Boulevard or Architecture.Funfair or Architecture.Riverside => City,
            Architecture.Harbour or Architecture.Seaside or Architecture.Resort or Architecture.Portside or Architecture.Wharf or Architecture.Isle or Architecture.Islet or Architecture.Shoreline
                or Architecture.Raft or Architecture.Seaport or Architecture.Bayside or Architecture.Stilts or Architecture.Seabreeze or Architecture.Dockyard or Architecture.Storehouse => Sea,
            Architecture.OldTimber or Architecture.Woodland or Architecture.Heritage or Architecture.Dragonstone or Architecture.Upland or Architecture.Hisuian => Old,
            _ => Village
        },
        BuildingKind.PokemonCenter or BuildingKind.Lab or BuildingKind.School or BuildingKind.Library or BuildingKind.Museum or BuildingKind.Hall or BuildingKind.Office or BuildingKind.Terminal
            or BuildingKind.TvStation or BuildingKind.Observatory or BuildingKind.Gym => new[] { Thing.Tub },
        _ => Array.Empty<Thing>()
    };

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>What stands before a building: nothing before a door, a plaque, a sign, a fence or water, nor where the ground lies at another height than its front.</summary>
    public static List<Standing> Of(Map map, BuildingInfo b, Architecture town)
    {
        var found = new List<Standing>();
        if (b.Annex || b.Forecourt || b.Porch.Count > 0 || b.SideDoors.Count > 0 || map.IsIndoors || map.IsCave) return found;
        var set = SetOf(b, town);
        if (set.Count == 0) return found;
        int row = b.Y1 + 1;
        float foot = Relief.At(map, b.X0 + b.Width / 2f, b.Y1 + 0.5f);
        var bays = BuildingArt.BaysOf(b);
        bool Free(int bay)
        {
            int x = b.X0 + bay;
            if (bay < 0 || bay >= bays.Length || !map.InBounds(x, row) || map.GetWarpAt(x, row) != null) return false;
            if (map.GetGroundTile(x, row) is not (TileType.Grass or TileType.FlowerGrass or TileType.Path or TileType.Dirt or TileType.Paving or TileType.Sand or TileType.Snow or TileType.Planks or TileType.Walkway)) return false;
            if (MathF.Abs(Relief.At(map, x + 0.5f, row + 0.2f) - foot) > 0.05f) return false;
            return !map.IsSolid(x, row);
        }
        bool Door(int bay) => bay >= 0 && bay < bays.Length && bays[bay] == BuildingArt.BayKind.Door;
        const int tile = GroundBaker.ArtTile;
        // A Gym's pennants, and the tubs either side of a public building's door
        bool pair = set.Count == 1;
        if (pair)
        {
            for (int i = 0; i < bays.Length; i++)
            {
                if (!Door(i)) continue;
                foreach (int side in new[] { -1, 1 })
                {
                    // (the second tile out: the entrance block takes the first)
                    int bay = i + side * 2;
                    if (Door(bay) || Door(bay + side) && !Free(bay) || !Free(bay)) continue;
                    if (found.Exists(f => Math.Abs(f.Middle - bay * tile - tile / 2) < 20)) continue;
                    found.Add(new Standing(b.Kind == BuildingKind.Gym ? Thing.Pennant : set[0], bay * tile + tile / 2 - side * 4));
                }
            }
            return found;
        }
        for (int i = 0; i < bays.Length; i++)
        {
            if (!Free(i) || Door(i) || bays[i] == BuildingArt.BayKind.Plaque || Door(i - 1) && Door(i + 1)) continue;
            if (Rand(b.X0 + i, row, 871) > 0.46f) continue;
            var what = set[(int)(Rand(b.X0 + i, row, 872) * set.Count) % set.Count];
            // The same thing isn't seen twice before one house
            if (found.Exists(f => f.What == what)) continue;
            int middle = i * tile + tile / 2 + (int)((Rand(b.X0 + i, row, 873) - 0.5f) * 8f);
            if (what == Thing.Bicycle)
            {
                // (as long as two tiles)
                if (!Free(i + 1) || Door(i + 1) || Door(i + 2)) continue;
                found.Add(new Standing(what, i * tile + tile));
                i++;
                continue;
            }
            // It keeps clear of a doorstep beside it
            if (Door(i - 1)) middle = i * tile + tile - 11;
            else if (Door(i + 1)) middle = i * tile + 11;
            found.Add(new Standing(what, middle));
        }
        return found;
    }

    /// <summary>Builds them, the kit's origin the building's north-west corner at the foot of its front.</summary>
    public static void Add(KitBuilder kit, Map map, BuildingInfo b, Architecture town)
    {
        int z = b.Depth * GroundBaker.ArtTile + 5;
        Board(kit, b, BuildingArt.StyleOf(b, town));
        foreach (var (what, middle) in Of(map, b, town))
        {
            var (w, h, paint) = ArtOf(what);
            string key = $"front.{what}";
            if (what == Thing.Pennant)
            {
                var colour = BuildingArt.StyleOf(b, town).RoofColor;
                key += $".{colour.R}.{colour.G}.{colour.B}";
                paint = c => PaintPennant(c, colour);
            }
            else if (what is Thing.Pot or Thing.Pots)
            {
                int bloom = (int)(Rand(b.X0, b.Y1, 874) * Blooms.Length) % Blooms.Length;
                key += $".{bloom}";
                paint = what == Thing.Pot ? c => PaintPot(c, 1, Blooms[bloom], tall: true) : c => { PaintPot(c, 1, Blooms[bloom], tall: false); PaintPot(c, 14, Blooms[(bloom + 1) % Blooms.Length], tall: true); };
            }
            kit.Sprite(kit.Face(key, w, h, paint), middle, z);
        }
    }

    /// <summary>
    /// The name of a tall building over its door, on a board of its own: the one on its cornice is out of the picture from the
    /// street. Its letters burn all night.
    /// </summary>
    private static void Board(KitBuilder kit, BuildingInfo b, BuildingStyle s)
    {
        if (!b.TownsRoof || s.Pitched || s.Storeys < 3 || s.SignText is not { } name || kit.FineWalls != null) return;
        int door = Array.IndexOf(BuildingArt.BaysOf(b), BuildingArt.BayKind.Door), wide = Pix.TextWidth(name, 2) + 14, whole = b.Width * GroundBaker.ArtTile;
        if (door < 0 || wide > whole - 8) return;
        float x0 = Math.Clamp(door * GroundBaker.ArtTile + GroundBaker.ArtTile / 2 - wide / 2, 4, whole - 4 - wide);
        int z = b.Depth * GroundBaker.ArtTile;
        var face = kit.Face($"front.board.{name}", wide, BoardHeight, c => PaintBoard(c, name, s.Accent));
        kit.Box(x0, x0 + wide, z, z + 4, 46, 46 + BoardHeight, south: face);
    }

    internal const int BoardHeight = 22;

    internal static void PaintBoard(PixelCanvas c, string name, Color colour)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Tone.Of(colour));
        var ink = Rgb(255, 250, 232);
        Pix.Text(c, 7, 4, name, ink, 2);
        for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) if (c.Get(x, y) is { R: 255, G: 250, B: 232 }) Pix.Lit(c, x, y, 1, 1, ArtSheet.PublicLight);
    }

    // ------------------------------------------------------------------ the art

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Tone T(int r, int g, int b) => Tone.Of(Rgb(r, g, b));
    private static readonly Tone Clay = T(198, 112, 76), Wood = T(172, 122, 80), Dark = T(118, 80, 56), Iron = T(110, 118, 132), Leaf = T(82, 156, 82), Stone = T(168, 164, 166);
    private static readonly Color[] Blooms = { Rgb(232, 84, 88), Rgb(250, 208, 84), Rgb(236, 128, 184), Rgb(248, 246, 238), Rgb(142, 116, 222), Rgb(246, 150, 74) };

    /// <summary>The size of a thing's art and its painter.</summary>
    internal static (int Width, int Height, Action<PixelCanvas> Paint) ArtOf(Thing what) => what switch
    {
        Thing.Pot => (14, 24, c => PaintPot(c, 1, Blooms[0], tall: true)),
        Thing.Pots => (28, 24, c => { PaintPot(c, 1, Blooms[0], tall: false); PaintPot(c, 14, Blooms[1], tall: true); }),
        Thing.Tub => (20, 28, PaintTub),
        Thing.Barrel => (18, 22, PaintBarrel),
        Thing.Fruit => (26, 17, PaintFruit),
        Thing.Woodpile => (30, 20, PaintWoodpile),
        Thing.Churns => (24, 20, PaintChurns),
        Thing.Bucket => (20, 30, PaintBucket),
        Thing.Bicycle => (58, 36, PropModels.PaintBicycle),
        Thing.Nets => (28, 18, PaintNets),
        Thing.Buoys => (24, 20, PaintBuoys),
        Thing.Rope => (18, 11, PaintRope),
        Thing.Sled => (28, 18, PaintSled),
        Thing.StoneLantern => (18, 32, PaintStoneLantern),
        Thing.Umbrellas => (16, 28, PaintUmbrellas),
        Thing.Dustbin => (16, 22, PaintDustbin),
        Thing.News => (20, 24, PaintNews),
        Thing.Cat => (20, 11, PaintCat),
        _ => (18, 48, c => PaintPennant(c, Rgb(150, 128, 100)))
    };

    private static void PaintPot(PixelCanvas c, int x, Color bloom, bool tall)
    {
        int foot = c.Height - 1, top = foot - 9;
        c.Rect(x, top, 12, 3, Clay.Base); c.Rect(x, top, 12, 1, Clay.Light);
        c.Rect(x + 1, top + 3, 10, 6, Clay.Base); c.Rect(x + 1, top + 3, 2, 6, Clay.Light); c.Rect(x + 9, top + 3, 2, 6, Clay.Dark); c.Rect(x + 1, top + 3, 10, 1, Clay.Dark);
        int high = tall ? 12 : 7;
        Pix.Disc(c, x, top - high + 1, 12, Leaf.Dark); Pix.Disc(c, x + 1, top - high + 1, 10, Leaf.Base);
        c.Rect(x + 1, top - high + 6, 10, high - 6, Leaf.Base);
        foreach (var (dx, dy) in new[] { (2, 2), (7, 1), (5, 5), (9, 5), (1, 7) })
        {
            if (top - high + dy + 2 > top) continue;
            c.Rect(x + dx, top - high + dy, 2, 2, bloom);
        }
        c.Rect(x + 4, top - high + 2, 2, 2, Leaf.Light);
        Pix.Outline(c);
    }

    private static void PaintTub(PixelCanvas c)
    {
        Pix.Disc(c, 2, 1, 16, Leaf.Dark); Pix.Disc(c, 2, 1, 14, Leaf.Base); Pix.Disc(c, 5, 3, 6, Leaf.Light);
        c.Rect(9, 16, 2, 3, Dark.Base);
        c.Rect(3, 18, 14, 9, Wood.Base); c.Rect(3, 18, 14, 1, Wood.Light); c.Rect(3, 19, 2, 8, Wood.Light); c.Rect(15, 19, 2, 8, Wood.Dark);
        c.Rect(3, 21, 14, 2, Iron.Base); c.Rect(3, 25, 14, 1, Iron.Dark);
        Pix.Outline(c);
    }

    private static void PaintBarrel(PixelCanvas c)
    {
        c.Rect(3, 1, 12, 20, Wood.Base); c.Rect(2, 5, 14, 12, Wood.Base);
        c.Rect(3, 1, 12, 3, Dark.Base); c.Rect(4, 1, 10, 1, Dark.Light);
        c.Rect(3, 5, 2, 15, Wood.Light); c.Rect(13, 5, 2, 15, Wood.Dark); c.Rect(8, 4, 1, 17, Wood.Dark);
        c.Rect(2, 6, 14, 2, Iron.Base); c.Rect(2, 15, 14, 2, Iron.Base); c.Rect(2, 6, 4, 1, Iron.Light); c.Rect(2, 15, 4, 1, Iron.Light);
        Pix.Outline(c);
    }

    private static void PaintFruit(PixelCanvas c)
    {
        foreach (var (x, y, col) in new[] { (2, 3, Rgb(222, 68, 62)), (8, 1, Rgb(222, 68, 62)), (5, 5, Rgb(236, 96, 80)), (14, 2, Rgb(248, 170, 62)), (19, 3, Rgb(248, 170, 62)), (16, 5, Rgb(252, 194, 92)) })
        {
            Pix.Disc(c, x, y, 6, col); c.Rect(x + 1, y + 1, 2, 2, PixelCanvas.Light1(col, 0.4f));
        }
        c.Rect(1, 8, 24, 8, Wood.Base); c.Rect(1, 8, 24, 1, Wood.Light); c.Rect(1, 11, 24, 1, Wood.Dark); c.Rect(1, 15, 24, 1, Wood.Dark); c.Rect(12, 8, 2, 8, Wood.Dark); c.Rect(1, 8, 2, 8, Wood.Light); c.Rect(23, 8, 2, 8, Wood.Dark);
        Pix.Outline(c);
    }

    private static void PaintWoodpile(PixelCanvas c)
    {
        var end = T(226, 188, 138);
        foreach (var (x, y) in new[] { (1, 12), (8, 12), (15, 12), (22, 12), (4, 6), (11, 6), (18, 6), (8, 1), (15, 1) })
        {
            Pix.Disc(c, x, y, 7, Dark.Base); Pix.Disc(c, x + 1, y + 1, 5, end.Base); c.Rect(x + 3, y + 3, 1, 1, end.Dark); c.Rect(x + 2, y + 2, 2, 1, end.Light);
        }
        Pix.Outline(c);
    }

    private static void PaintChurns(PixelCanvas c)
    {
        var tin = T(190, 200, 212);
        foreach (int x in new[] { 1, 13 })
        {
            c.Rect(x + 3, 1, 4, 2, tin.Dark); c.Rect(x + 2, 3, 6, 3, tin.Base); c.Rect(x, 6, 10, 13, tin.Base); c.Rect(x + 1, 6, 2, 13, tin.Light); c.Rect(x + 8, 6, 2, 13, tin.Dark);
            c.Rect(x, 9, 10, 1, tin.Dark); c.Rect(x, 16, 10, 1, tin.Dark);
        }
        Pix.Outline(c);
    }

    private static void PaintBucket(PixelCanvas c)
    {
        // A broom leaning on the wall, a bucket beside it
        for (int y = 1; y < 22; y++) c.Rect(13 + y / 11, y, 2, 1, Dark.Base);
        c.Rect(12, 21, 6, 2, Rgb(196, 66, 62)); c.Rect(12, 23, 7, 6, Rgb(226, 184, 104)); c.Rect(14, 24, 1, 5, Rgb(188, 144, 76)); c.Rect(16, 24, 1, 5, Rgb(188, 144, 76));
        c.Rect(1, 19, 10, 2, Iron.Light); c.Rect(2, 21, 8, 8, Iron.Base); c.Rect(2, 21, 2, 8, Iron.Light); c.Rect(8, 21, 2, 8, Iron.Dark); c.Rect(3, 19, 6, 1, Rgb(112, 176, 226));
        Pix.Outline(c);
    }

    private static void PaintNets(PixelCanvas c)
    {
        // A pot of withies with a net thrown over it, corks along its edge
        var cord = T(92, 142, 136);
        c.Rect(3, 4, 18, 13, cord.Dark); c.Rect(5, 2, 14, 2, cord.Dark);
        for (int y = 4; y < 16; y++) for (int x = 4; x < 20; x++) if ((x + y) % 6 < 2 || (x - y + 60) % 6 < 2) c.Rect(x, y, 1, 1, cord.Light);
        c.Rect(18, 12, 9, 5, cord.Base); c.Rect(20, 13, 5, 1, cord.Light);
        foreach (int x in new[] { 3, 9, 15, 21 }) { c.Rect(x, 14, 4, 3, Rgb(240, 150, 74)); c.Rect(x, 14, 4, 1, Rgb(252, 190, 120)); }
        Pix.Outline(c);
    }

    private static void PaintBuoys(PixelCanvas c)
    {
        foreach (var (x, y, col) in new[] { (1, 7, Rgb(226, 78, 66)), (12, 4, Rgb(248, 200, 72)) })
        {
            Pix.Disc(c, x, y, 11, PixelCanvas.Shadow(col, 0.22f)); Pix.Disc(c, x, y, 10, col); c.Rect(x, y + 5, 11, 2, Rgb(250, 248, 240)); c.Rect(x + 3, y + 2, 2, 2, PixelCanvas.Light1(col, 0.45f)); c.Rect(x + 4, y - 3, 3, 3, Iron.Dark);
        }
        Pix.Outline(c);
    }

    private static void PaintRope(PixelCanvas c)
    {
        var rope = T(214, 182, 128);
        c.Rect(2, 2, 14, 8, rope.Base); c.Rect(1, 4, 16, 5, rope.Base);
        c.Rect(2, 2, 14, 1, rope.Light); c.Rect(1, 5, 16, 1, rope.Dark); c.Rect(1, 8, 16, 1, rope.Dark); c.Rect(6, 3, 6, 1, Dark.Base);
        Pix.Outline(c);
    }

    private static void PaintSled(PixelCanvas c)
    {
        var red = T(206, 66, 62);
        c.Rect(3, 6, 22, 3, red.Base); c.Rect(3, 6, 22, 1, red.Light); c.Rect(3, 11, 22, 2, red.Dark);
        c.Rect(6, 9, 2, 6, Wood.Dark); c.Rect(19, 9, 2, 6, Wood.Dark);
        c.Rect(2, 15, 23, 2, Iron.Base); c.Rect(2, 15, 23, 1, Iron.Light); c.Rect(24, 11, 2, 5, Iron.Base); c.Rect(22, 9, 3, 2, Iron.Base);
        c.Rect(8, 3, 9, 3, Rgb(242, 246, 252)); c.Rect(10, 2, 5, 1, Rgb(242, 246, 252));
        Pix.Outline(c);
    }

    private static void PaintStoneLantern(PixelCanvas c)
    {
        c.Rect(8, 1, 2, 2, Stone.Dark); c.Rect(4, 3, 10, 2, Stone.Base); c.Rect(2, 5, 14, 3, Stone.Base); c.Rect(2, 5, 14, 1, Stone.Light); c.Rect(2, 7, 14, 1, Stone.Dark);
        c.Rect(4, 8, 10, 8, Stone.Base); c.Rect(6, 9, 6, 6, Rgb(254, 234, 170));
        c.Rect(3, 16, 12, 2, Stone.Dark); c.Rect(7, 18, 4, 8, Stone.Base); c.Rect(7, 18, 1, 8, Stone.Light); c.Rect(10, 18, 1, 8, Stone.Dark);
        c.Rect(4, 26, 10, 5, Stone.Base); c.Rect(4, 26, 10, 1, Stone.Light); c.Rect(4, 29, 5, 2, Rgb(108, 148, 92));
        Pix.Outline(c);
        Pix.Lit(c, 6, 9, 6, 6, ArtSheet.PublicLight);
    }

    private static void PaintUmbrellas(PixelCanvas c)
    {
        foreach (var (x, top, col) in new[] { (3, 2, Rgb(206, 66, 74)), (7, 4, Rgb(66, 112, 186)), (11, 3, Rgb(236, 186, 74)) }) { c.Rect(x, top, 2, 4, Dark.Base); c.Rect(x, top + 4, 3, 14, col); c.Rect(x, top + 4, 1, 14, PixelCanvas.Light1(col, 0.35f)); }
        c.Rect(2, 16, 12, 11, Clay.Base); c.Rect(2, 16, 12, 2, Clay.Light); c.Rect(2, 18, 2, 9, Clay.Light); c.Rect(12, 18, 2, 9, Clay.Dark); c.Rect(2, 21, 12, 1, Clay.Dark);
        Pix.Outline(c);
    }

    private static void PaintDustbin(PixelCanvas c)
    {
        c.Rect(6, 1, 4, 1, Iron.Dark); c.Rect(2, 2, 12, 3, Iron.Base); c.Rect(2, 2, 12, 1, Iron.Light);
        c.Rect(3, 5, 10, 16, Iron.Base); c.Rect(3, 5, 10, 1, Iron.Dark);
        foreach (int x in new[] { 4, 7, 10 }) c.Rect(x, 7, 1, 12, Iron.Light);
        c.Rect(12, 6, 1, 15, Iron.Dark);
        Pix.Outline(c);
    }

    private static void PaintNews(PixelCanvas c)
    {
        var box = T(214, 74, 66);
        c.Rect(2, 2, 16, 15, box.Base); c.Rect(2, 2, 16, 2, box.Light); c.Rect(16, 4, 2, 13, box.Dark);
        c.Rect(4, 5, 12, 9, Rgb(250, 248, 240)); c.Rect(5, 6, 10, 2, Rgb(70, 70, 86)); c.Rect(5, 9, 4, 4, Rgb(150, 178, 206)); c.Rect(10, 9, 5, 1, Rgb(160, 160, 170)); c.Rect(10, 11, 5, 1, Rgb(160, 160, 170));
        c.Rect(4, 17, 2, 6, Iron.Dark); c.Rect(14, 17, 2, 6, Iron.Dark);
        Pix.Outline(c);
    }

    private static void PaintCat(PixelCanvas c)
    {
        // Asleep, its tail round it
        var fur = T(226, 162, 96);
        c.Rect(4, 4, 12, 6, fur.Base); c.Rect(6, 3, 9, 1, fur.Base); c.Rect(6, 3, 8, 1, fur.Light); c.Rect(9, 4, 2, 4, fur.Dark); c.Rect(13, 4, 2, 4, fur.Dark);
        c.Rect(1, 4, 6, 5, fur.Base); c.Rect(1, 2, 2, 2, fur.Base); c.Rect(5, 2, 2, 2, fur.Base); c.Rect(2, 6, 1, 1, Dark.Dark); c.Rect(5, 6, 1, 1, Dark.Dark); c.Rect(3, 7, 2, 1, Rgb(250, 236, 220));
        c.Rect(4, 9, 14, 1, fur.Dark); c.Rect(16, 6, 2, 4, fur.Base);
        Pix.Outline(c);
    }

    /// <summary>A pennant on a pole in a Leader's colour, a ball on it: 18 by 48.</summary>
    internal static void PaintPennant(PixelCanvas c, Color colour)
    {
        var cloth = Tone.Of(colour);
        c.Rect(2, 1, 2, 45, Iron.Base); c.Rect(2, 1, 1, 45, Iron.Light); c.Rect(1, 44, 5, 3, Iron.Dark);
        c.Rect(2, 3, 14, 2, Iron.Dark);
        for (int y = 5; y < 35; y++)
            for (int x = 5; x < 16; x++)
            {
                if (y >= 29 && Math.Abs((x - 5) / 2 * 2 + 1 - 5) < (y - 29) / 2 * 2 + 1) continue;
                c.Set(x, y, x < 7 ? cloth.Light : x >= 14 ? cloth.Dark : cloth.Base);
            }
        Pix.Disc(c, 6, 10, 9, Rgb(252, 250, 244)); c.Rect(6, 14, 9, 1, cloth.Dark); Pix.Disc(c, 9, 13, 3, cloth.Dark);
        Pix.Outline(c);
    }
}
