using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The looks of the great halls that an import takes for houses (style guide, "Rooms", "Great halls"): a hideout's steel, a
/// works' concrete, a museum's marble, an office's carpet, a department store's polished tiles, a game corner's stars and a
/// station's white tiles. They are looks as the houses' are, found by a part of the room's name, with no rug, a line laid round
/// their floor and things of their own on the walls.
/// </summary>
internal static partial class HouseLooks
{
    private static readonly HouseLook
        Hideout = new("Hideout", Rgb(104, 108, 124), Rgb(78, 80, 96), PaperPattern.Panels, T(70, 70, 84), T(196, 62, 62), T(44, 44, 56), FloorLay.Plates, Rgb(132, 134, 150), Rgb(196, 62, 62), Rgb(64, 64, 78), RugWeave.None, Rgb(150, 48, 52)),
        Tides = new("Tides", Rgb(96, 122, 148), Rgb(68, 92, 120), PaperPattern.Panels, T(54, 78, 112), T(112, 190, 226), T(36, 52, 78), FloorLay.Plates, Rgb(118, 142, 164), Rgb(112, 190, 226), Rgb(48, 68, 98), RugWeave.None, Rgb(70, 120, 170)),
        Works = new("Works", Rgb(186, 190, 186), Rgb(156, 160, 158), PaperPattern.Panels, T(96, 112, 112), T(236, 190, 70), T(60, 70, 74), FloorLay.Concrete, Rgb(146, 162, 178), Rgb(240, 196, 66), Rgb(58, 58, 64), RugWeave.None, Rgb(120, 140, 140)),
        Gallery = new("Gallery", Rgb(240, 232, 216), Rgb(222, 208, 184), PaperPattern.Pilasters, T(136, 62, 66), T(214, 178, 106), T(84, 40, 46), FloorLay.Slabs, Rgb(236, 230, 220), Rgb(150, 72, 76), Rgb(214, 178, 106), RugWeave.None, Rgb(150, 60, 66)),
        Oceanic = new("Oceanic", Rgb(222, 238, 244), Rgb(176, 212, 226), PaperPattern.Pilasters, T(48, 104, 146), T(238, 244, 246), T(32, 68, 100), FloorLay.Slabs, Rgb(224, 236, 238), Rgb(62, 128, 166), Rgb(170, 206, 218), RugWeave.None, Rgb(70, 140, 184)),
        Office = new("Office", Rgb(232, 238, 242), Rgb(172, 206, 224), PaperPattern.Glazed, T(120, 136, 158), T(248, 250, 252), T(74, 86, 108), FloorLay.Carpet, Rgb(128, 146, 174), Rgb(92, 110, 142), Rgb(196, 210, 226), RugWeave.None, Rgb(150, 180, 206)),
        Emporium = new("Emporium", Rgb(252, 238, 222), Rgb(240, 206, 178), PaperPattern.Stripes, T(196, 92, 96), T(250, 246, 236), T(132, 62, 70), FloorLay.Slabs, Rgb(250, 242, 228), Rgb(222, 128, 118), Rgb(240, 206, 140), RugWeave.None, Rgb(226, 124, 118)),
        Arcade = new("Arcade", Rgb(62, 48, 104), Rgb(236, 192, 88), PaperPattern.Dots, T(110, 44, 92), T(236, 192, 88), T(42, 26, 60), FloorLay.Carpet, Rgb(140, 44, 78), Rgb(236, 192, 88), Rgb(92, 30, 74), RugWeave.None, Rgb(150, 50, 96)),
        Station = new("Station", Rgb(238, 242, 240), Rgb(202, 212, 210), PaperPattern.Glazed, T(74, 128, 132), T(240, 246, 244), T(46, 82, 88), FloorLay.Concrete, Rgb(178, 188, 192), Rgb(240, 208, 84), Rgb(86, 92, 98), RugWeave.None, Rgb(96, 150, 152));

    internal static IEnumerable<HouseLook> Halls => new[] { Hideout, Tides, Works, Gallery, Oceanic, Office, Emporium, Arcade, Station };

    /// <summary>Whether a look is a great hall's and no house's.</summary>
    internal static bool IsHall(HouseLook look) => look.Name is "Hideout" or "Tides" or "Works" or "Gallery" or "Oceanic" or "Office" or "Emporium" or "Arcade" or "Station";

    // The first of these a room's name holds gives it its look (after the houses' own, "Own")
    internal static readonly (string Part, HouseLook Look)[] GreatHalls =
    {
        ("RocketHideout", Hideout), ("TeamRocketHQ", Hideout), ("RocketWarehouse", Hideout), ("AquaHideout", Tides), ("Underground_Warehouse", Works), ("DeptStore_Basement", Works), ("PlasmaFrigate", Tides),
        ("PowerPlant", Works), ("NewMauville", Works), ("Shipyard", Works), ("CargoHall", Works), ("_Warehouse", Works), ("CableCarStation", Works),
        ("OceanicMuseum", Oceanic), ("Museum", Gallery),
        ("SilphCo", Office), ("DevonCorp", Office), ("SpaceCenter", Office), ("WeatherInstitute", Office), ("RadioTower", Office), ("Condominiums", Office), ("BattleInstitute", Office),
        ("DepartmentStore", Emporium), ("DeptStore", Emporium),
        ("GameCorner", Arcade), ("PrizeRoom", Arcade), ("PrizeCorner", Arcade), ("MusicalTheater", Arcade), ("PokestarStudios", Arcade),
        ("UndergroundPath", Station), ("Goldenrod_Underground", Station), ("TrainStation", Station), ("PortHall", Station), ("MarineTubeGate", Station), ("UndergroundGate", Station)
    };

    // ------------------------------------------------------------------ their floors

    private static Color HallFloorTexel(HouseLook look, int x, int y)
    {
        var mid = look.Floor;
        int lx = x % 32, ly = y % 32;
        switch (look.Lay)
        {
            case FloorLay.Plates:
            {
                // Plates of steel a tile square, a rivet in each corner, one in four of them a tread
                if (lx == 31 || ly == 31) return PixelCanvas.Shadow(mid, 0.42f);
                uint own = Pick(x / 32, y / 32, 841) % 8;
                var plate = own is 0 or 5 ? PixelCanvas.Shadow(mid, 0.09f) : own == 3 ? PixelCanvas.Light1(mid, 0.08f) : mid;
                if (lx == 0 || ly == 0) return PixelCanvas.Light1(plate, 0.22f);
                if (lx is 3 or 4 or 26 or 27 && ly is 3 or 4 or 26 or 27) return lx is 3 or 26 && ly is 3 or 26 ? PixelCanvas.Light1(plate, 0.4f) : PixelCanvas.Shadow(plate, 0.24f);
                return own < 2 && lx is >= 6 and < 26 && ly is >= 6 and < 26 && (lx / 2 + ly / 2) % 4 == 0 ? PixelCanvas.Shadow(plate, 0.12f) : plate;
            }
            case FloorLay.Concrete:
            {
                // Concrete poured in squares of two tiles, a joint between them, worn in blocks of four
                int jx = x % 64, jy = y % 64;
                if (jx >= 62 || jy >= 62) return PixelCanvas.Shadow(mid, 0.26f);
                var pour = Pick(x / 64, y / 64, 843) % 3 == 0 ? PixelCanvas.Shadow(mid, 0.04f) : mid;
                if (jx == 0 || jy == 0) return PixelCanvas.Light1(pour, 0.18f);
                float worn = SoftCanvas.Noise(x / 4 * 4 / 46f, y / 4 * 4 / 46f, 845);
                return worn > 0.68f ? PixelCanvas.Shadow(pour, 0.045f) : worn < 0.27f ? PixelCanvas.Light1(pour, 0.05f) : pour;
            }
            case FloorLay.Slabs:
            {
                // Polished slabs a tile square, each with its corners cut for a small stone of the hall's colour
                int cx = Math.Min(lx, 31 - lx), cy = Math.Min(ly, 31 - ly);
                if (cx / 2 + cy / 2 < 3) return cx / 2 + cy / 2 == 2 ? PixelCanvas.Shadow(look.Rug, 0.16f) : look.Rug;
                if (lx == 31 || ly == 31) return PixelCanvas.Shadow(mid, 0.18f);
                var slab = (x / 32 + y / 32) % 2 == 0 ? mid : PixelCanvas.Mix(mid, look.RugTrim, 0.16f);
                if (lx == 0 || ly == 0) return PixelCanvas.Light1(slab, 0.5f);
                // (a vein across one in three, two texels thick)
                uint own = Pick(x / 32, y / 32, 847) % 6;
                int vein = own == 0 ? lx + ly - 27 : own == 1 ? lx - ly + 5 : 99;
                return vein / 2 == 0 && vein >= 0 ? PixelCanvas.Shadow(slab, 0.07f) : slab;
            }
            default:
            {
                if (look.Name == "Arcade")
                {
                    // A star in every tile and a lozenge between, woven in gold
                    int sx = Math.Abs(lx / 2 - 8), sy = Math.Abs(ly / 2 - 8), dx = Math.Abs((lx + 16) % 32 / 2 - 8), dy = Math.Abs((ly + 16) % 32 / 2 - 8);
                    if (sx + sy <= 1 || sx == 0 && sy <= 3 || sy == 0 && sx <= 3) return look.Rug;
                    if (dx + dy is 2 or 3) return look.RugTrim;
                    return y % 4 == 3 ? PixelCanvas.Shadow(mid, 0.09f) : mid;
                }
                // Squares of carpet a tile wide, brushed by turns, a fleck of the lighter yarn in rows
                var square = (x / 32 + y / 32) % 2 == 0 ? mid : PixelCanvas.Shadow(mid, 0.075f);
                bool along = (x / 32 + y / 32) % 2 == 0;
                int row = along ? ly : lx, run = along ? lx : ly;
                return row % 8 is 3 or 4 && (run + row / 8 * 6) % 12 < 4 ? PixelCanvas.Light1(square, 0.13f) : square;
            }
        }
    }

    // ------------------------------------------------------------------ their walls

    private static Color? HallPaperTexel(HouseLook look, int x, int y)
    {
        var (paper, motif) = (look.Paper, look.Motif);
        int px = x % 16;
        switch (look.Pattern)
        {
            case PaperPattern.Panels:
                // Sheets of steel, their joint in shade beside a lit edge, a seam across at half their height
                if (y == 0) return PixelCanvas.Shadow(paper, 0.2f);
                if (px == 15 || y % 21 == 20) return motif;
                if (px == 0 || y % 21 == 0) return PixelCanvas.Light1(paper, 0.18f);
                return px is 2 or 3 or 11 or 12 && y % 21 is 3 or 4 ? PixelCanvas.Shadow(paper, 0.16f) : paper;
            case PaperPattern.Pilasters:
                // A flat pillar in every sixteen texels, a moulding over it
                if (y < 3) return y == 2 ? motif : PixelCanvas.Shadow(paper, 0.08f);
                return px switch { 4 => PixelCanvas.Light1(paper, 0.5f), 5 or 6 or 7 or 8 or 9 => px == 7 ? PixelCanvas.Shadow(paper, 0.1f) : PixelCanvas.Light1(paper, 0.22f), 10 or 11 => motif, _ => paper };
            case PaperPattern.Glazed:
                // White tiles, two courses of the hall's colour among them
                if (y % 7 == 6 || (x + y / 7 % 2 * 4) % 8 == 7) return PixelCanvas.Shadow(paper, 0.1f);
                return y / 7 is 1 or 4 ? motif : y == 0 ? PixelCanvas.Shadow(paper, 0.12f) : paper;
            default:
                return null;
        }
    }

    // ------------------------------------------------------------------ what is laid into their floors

    /// <summary>The line round a great hall's floor: a works' and a hideout's is a band of warning stripes, any other's a line in its colour.</summary>
    internal static (Color Line, Color? Stripe) LineOf(HouseLook look) => look.Name switch
    {
        "Works" or "Station" => (look.Rug, look.RugTrim),
        "Hideout" or "Tides" => (look.Rug, look.RugTrim),
        "Office" => (look.RugTrim, null),
        "Emporium" => (look.RugTrim, null),
        _ => (look.Rug, null)
    };

    // ------------------------------------------------------------------ what hangs on their walls

    private static Hung? HallHangs(HouseLook look, uint pick) => look.Name switch
    {
        "Hideout" or "Tides" => (pick % 4) switch { 0 => Hung.Vent, 1 => Hung.Pipes, 2 => Hung.Monitor, _ => Hung.Vent },
        "Works" => (pick % 4) switch { 0 => Hung.Gauges, 1 => Hung.Pipes, 2 => Hung.Vent, _ => Hung.Gauges },
        "Gallery" or "Oceanic" => (pick % 4) switch { 0 => Hung.Sea, 1 => Hung.Peaks, 2 => Hung.Flowers, _ => Hung.Banner },
        "Office" => (pick % 4) switch { 0 => Hung.Chart, 1 => Hung.Clock, 2 => Hung.Monitor, _ => Hung.Chart },
        "Emporium" => (pick % 4) switch { 0 => Hung.Banner, 1 => Hung.Ball, 2 => Hung.Flowers, _ => Hung.Banner },
        "Arcade" => (pick % 3) switch { 0 => Hung.Banner, 1 => Hung.Ball, _ => Hung.Banner },
        "Station" => (pick % 3) switch { 0 => Hung.Clock, 1 => Hung.Chart, _ => Hung.Monitor },
        _ => null
    };

    // Whether a hall may have the same thing on its wall more than once (its vents, pipes and banners)
    private static bool Repeats(Hung what) => what is Hung.Vent or Hung.Pipes or Hung.Gauges or Hung.Banner or Hung.Chart;

    /// <summary>A grille two bars deep in a steel frame: 24 by 14.</summary>
    internal static void PaintVent(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, 24, 14, T(150, 154, 168));
        for (int y = 3; y < 11; y += 3) { c.Rect(3, y, 18, 2, Rgb(46, 48, 60)); c.Rect(3, y + 2, 18, 1, Rgb(196, 200, 212)); }
    }

    /// <summary>Three pipes along the wall, a collar and a wheel on them: 32 by 22, meeting itself end to end.</summary>
    internal static void PaintPipes(PixelCanvas c)
    {
        foreach (var (y, h, tone) in new[] { (0, 6, T(150, 158, 172)), (8, 5, T(188, 104, 70)), (15, 6, T(110, 122, 140)) })
        {
            c.Rect(0, y, 32, h, tone.Base); c.Rect(0, y, 32, 2, tone.Light); c.Rect(0, y + h - 2, 32, 2, tone.Dark);
            int at = y == 8 ? 20 : 6;
            c.Rect(at, y - (y > 0 ? 1 : 0), 4, h + (y > 0 ? 2 : 1), tone.Dark); c.Rect(at, y, 4, 2, tone.Light);
        }
        Pix.Disc(c, 12, 4, 12, Rgb(150, 44, 46)); Pix.Disc(c, 13, 5, 10, Rgb(214, 74, 68)); Pix.Disc(c, 15, 7, 6, Rgb(110, 34, 40)); c.Rect(17, 6, 2, 8, Rgb(214, 74, 68)); c.Rect(14, 9, 8, 2, Rgb(214, 74, 68));
    }

    /// <summary>Two dials over a row of lamps: 26 by 20. The lamps are lit after dark as a screen is.</summary>
    internal static void PaintGauges(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, 26, 20, T(122, 134, 138));
        foreach (int x in new[] { 3, 14 })
        {
            Pix.Disc(c, x, 2, 10, Rgb(52, 60, 66)); Pix.Disc(c, x + 1, 3, 8, Rgb(244, 244, 232));
            c.Rect(x + 4, 4, 2, 4, Rgb(206, 60, 54)); c.Rect(x + 4, 7, 2, 2, Rgb(52, 60, 66));
        }
        foreach (var (x, col) in new[] { (4, Rgb(104, 222, 124)), (10, Rgb(250, 208, 84)), (16, Rgb(104, 222, 124)), (21, Rgb(236, 88, 76)) }) { c.Rect(x - 1, 14, 4, 4, Rgb(52, 60, 66)); c.Rect(x, 15, 2, 2, col); }
    }

    /// <summary>A screen in a dark frame with a line of a chart on it: 26 by 20.</summary>
    internal static void PaintMonitor(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, 26, 20, T(62, 66, 82));
        c.Rect(2, 2, 22, 14, Rgb(18, 52, 66));
        for (int y = 5; y < 16; y += 4) c.Rect(2, y, 22, 1, Rgb(28, 78, 92));
        foreach (var (x, y, w, h) in new[] { (3, 11, 4, 2), (6, 8, 2, 4), (7, 7, 4, 2), (10, 8, 2, 5), (11, 12, 4, 2), (14, 5, 2, 8), (15, 4, 4, 2), (18, 5, 2, 5), (19, 9, 4, 2) }) c.Rect(x, y, w, h, Rgb(118, 240, 206));
        c.Rect(19, 17, 4, 2, Rgb(118, 240, 206));
    }

    /// <summary>A white board with bars in three colours and a line under them: 28 by 20.</summary>
    internal static void PaintChart(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, 28, 20, T(170, 178, 190));
        c.Rect(2, 2, 24, 16, Rgb(250, 251, 252));
        c.Rect(4, 15, 20, 1, Rgb(110, 120, 138));
        foreach (var (x, h, col) in new[] { (5, 5, Rgb(92, 152, 222)), (10, 8, Rgb(92, 152, 222)), (15, 6, Rgb(240, 160, 80)), (20, 11, Rgb(108, 190, 122)) }) { c.Rect(x, 15 - h, 3, h, col); c.Rect(x, 15 - h, 1, h, PixelCanvas.Light1(col, 0.35f)); }
        c.Rect(4, 4, 8, 2, Rgb(196, 204, 214));
    }

    /// <summary>A long banner in the hall's colours, a ball on it and its foot cut in a swallow's tail: 16 by 34.</summary>
    internal static void PaintBanner(PixelCanvas c, HouseLook look)
    {
        var cloth = look.Wainscot;
        c.Rect(0, 0, 16, 2, look.Trim.Dark);
        for (int y = 2; y < 34; y++)
            for (int x = 1; x < 15; x++)
            {
                if (y >= 28 && Math.Abs(x / 2 * 2 + 1 - 8) < (y - 28) / 2 * 2 + 1) continue;
                c.Set(x, y, x is 1 or 14 ? look.Trim.Base : x is 2 or 3 ? cloth.Light : x is 12 or 13 ? cloth.Dark : cloth.Base);
            }
        Pix.Disc(c, 3, 9, 10, look.Trim.Light); c.Rect(3, 13, 10, 2, cloth.Dark); Pix.Disc(c, 6, 12, 4, cloth.Dark); c.Rect(7, 13, 2, 2, look.Trim.Light);
    }
}
