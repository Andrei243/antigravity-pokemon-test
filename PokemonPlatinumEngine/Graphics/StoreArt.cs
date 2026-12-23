using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The clothing floors' fittings (plan 47 · WD7a, second sitting; style guide, "Rooms", "The clothing floors"): a round
/// rail of garments, a dressed mannequin, a stand of hats, a wall of folded clothes and a tiered stand of shoes, built
/// in the rooms' kit and coloured by the room's finish (<see cref="HallStyle.StoreStone"/> and the rest: its wood, its
/// metal and the eight cloths of its region). Boxes and cards painted at their own size, with no GPU call, like
/// <see cref="PropModels"/>.
/// </summary>
internal static class StoreArt
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>A finish's materials: the wood of its stands, the metal of its rails and posts, its eight cloths and the colour of its counters.</summary>
    internal sealed record Palette(string Name, Tone Wood, Tone Metal, Color[] Cloth, Tone Accent);

    private static readonly Palette Stone = new("stone", Tone.Of(150, 104, 66), Tone.Of(176, 184, 196),
        new[] { Rgb(86, 110, 150), Rgb(232, 236, 240), Rgb(96, 132, 96), Rgb(128, 84, 120), Rgb(196, 72, 64), Rgb(204, 180, 140), Rgb(70, 76, 92), Rgb(150, 170, 196) },
        Tone.Of(96, 116, 146));
    private static readonly Palette Bright = new("bright", Tone.Of(226, 196, 150), Tone.Of(210, 216, 222),
        new[] { Rgb(70, 140, 220), Rgb(232, 96, 64), Rgb(170, 140, 210), Rgb(226, 96, 170), Rgb(232, 140, 60), Rgb(70, 170, 110), Rgb(250, 214, 76), Rgb(244, 244, 246) },
        Tone.Of(78, 168, 114));
    private static readonly Palette Brass = new("brass", Tone.Of(120, 76, 46), Tone.Of(214, 170, 80),
        new[] { Rgb(178, 52, 52), Rgb(214, 170, 60), Rgb(68, 70, 140), Rgb(130, 60, 96), Rgb(236, 220, 186), Rgb(70, 110, 70), Rgb(206, 110, 60), Rgb(52, 46, 54) },
        Tone.Of(150, 62, 48));
    private static readonly Palette Sea = new("sea", Tone.Of(206, 188, 158), Tone.Of(232, 238, 244),
        new[] { Rgb(40, 70, 130), Rgb(70, 140, 210), Rgb(244, 246, 250), Rgb(238, 120, 104), Rgb(240, 206, 120), Rgb(140, 140, 150), Rgb(200, 60, 64), Rgb(110, 196, 206) },
        Tone.Of(60, 120, 190));

    private static readonly Palette Wool = new("wool", Tone.Of(112, 66, 44), Tone.Of(200, 160, 84),
        new[] { Rgb(52, 92, 72), Rgb(132, 44, 56), Rgb(226, 214, 190), Rgb(176, 104, 56), Rgb(70, 84, 128), Rgb(126, 120, 112), Rgb(212, 172, 72), Rgb(104, 72, 110) },
        Tone.Of(62, 98, 78));
    private static readonly Palette Clay = new("clay", Tone.Of(190, 142, 92), Tone.Of(74, 76, 88),
        new[] { Rgb(206, 100, 64), Rgb(48, 96, 168), Rgb(246, 240, 226), Rgb(232, 180, 70), Rgb(122, 140, 74), Rgb(190, 54, 66), Rgb(112, 86, 140), Rgb(226, 160, 128) },
        Tone.Of(196, 104, 66));

    /// <summary>Whether a hall is one of the clothing floors' finishes.</summary>
    public static bool IsStore(HallStyle? hall) => hall is HallStyle.StoreStone or HallStyle.StoreBright or HallStyle.StoreBrass or HallStyle.StoreSea
        or HallStyle.StoreWool or HallStyle.StoreClay;

    /// <summary>The materials of a room's finish; a room with none (a boutique, a test's) takes Veilstone's.</summary>
    public static Palette Of(HallStyle? hall) => hall switch
    {
        HallStyle.StoreBright => Bright,
        HallStyle.StoreBrass => Brass,
        HallStyle.StoreSea => Sea,
        HallStyle.StoreWool => Wool,
        HallStyle.StoreClay => Clay,
        _ => Stone,
    };

    /// <summary>Whether a prop is built here: the five fittings.</summary>
    public static bool Builds(Prop p) => p.Type is PropType.GarmentRail or PropType.Mannequin or PropType.HatStand or PropType.FoldedShelf or PropType.ShoeDisplay;

    public static void Build(KitBuilder kit, Prop p, Map map)
    {
        var pal = Of(map.Hall);
        int w = p.Width * 32, d = p.Depth * 32;
        // Which of the finish's cloths come first: the prop's own place, so no two fittings of a room look alike
        int turn = (p.X * 3 + p.Y * 5) % pal.Cloth.Length;
        switch (p.Type)
        {
            case PropType.GarmentRail:
                kit.Sprite(kit.Face($"store.rail.{pal.Name}.{w}.{turn}", w - 4, 46, c => PaintRail(c, pal, turn)), w / 2f, d / 2f + 4);
                break;
            case PropType.Mannequin:
                kit.Sprite(kit.Face($"store.mannequin.{pal.Name}.{turn}", 24, 58, c => PaintMannequin(c, pal, turn)), w / 2f, d / 2f + 4);
                break;
            case PropType.HatStand:
                kit.Sprite(kit.Face($"store.hats.{pal.Name}.{turn}", 24, 52, c => PaintHatStand(c, pal, turn)), w / 2f, d / 2f + 4);
                break;
            case PropType.FoldedShelf: FoldedShelf(kit, pal, w, turn); break;
            case PropType.ShoeDisplay: ShoeDisplay(kit, pal, w, d, turn); break;
        }
    }

    private static Color Cloth(Palette pal, int i) => pal.Cloth[((i % pal.Cloth.Length) + pal.Cloth.Length) % pal.Cloth.Length];

    private static void Top(PixelCanvas c, Tone t)
    {
        c.Rect(0, 0, c.Width, c.Height, t.Base);
        c.HLine(0, c.Height - 1, c.Width, t.Light);
        c.VLine(0, 0, c.Height, t.Light);
        c.HLine(0, 0, c.Width, t.Dark);
        c.VLine(c.Width - 1, 0, c.Height, t.Dark);
    }

    /// <summary>
    /// A round rail of garments seen from the front: a ring of the finish's metal on a post with a weighted foot, and
    /// hung from it shirts, coats and dresses in the finish's cloths, the far ones darker and higher, the near ones
    /// whole, each with its hanger's hook.
    /// </summary>
    internal static void PaintRail(PixelCanvas c, Palette pal, int turn)
    {
        int w = c.Width, h = c.Height;
        var metal = pal.Metal;
        // The post and its round foot
        int mid = w / 2;
        c.Rect(mid - 1, 8, 3, h - 11, metal.Base);
        c.VLine(mid - 1, 8, h - 11, metal.Light);
        c.Rect(mid - 7, h - 3, 15, 3, metal.Dark);
        c.HLine(mid - 6, h - 3, 13, metal.Base);
        // The far half of the ring and the garments behind the post, in shade
        int n = Math.Max(2, (w - 6) / 6);
        for (int i = 0; i < n; i++)
        {
            int x = 3 + i * (w - 10) / Math.Max(1, n - 1);
            var col = PixelCanvas.Shadow(Cloth(pal, turn + i * 3 + 1), 0.3f);
            c.Rect(x, 6, 5, 14 + i % 2 * 4, col);
        }
        c.HLine(2, 4, w - 4, metal.Dark);
        // The near half of the ring
        c.HLine(1, 7, w - 2, metal.Base);
        c.HLine(1, 6, w - 2, metal.Light);
        // The near garments, whole: a shirt, a coat, a dress by turns, a little apart from one another
        int near = Math.Max(2, (w - 4) / 8);
        for (int i = 0; i < near; i++)
        {
            int x = 2 + i * (w - 10) / Math.Max(1, near - 1);
            var col = Cloth(pal, turn + i);
            var shade = PixelCanvas.Shadow(col, 0.28f);
            var lit = PixelCanvas.Light1(col, 0.3f);
            c.Set(x + 3, 7, metal.Dark);
            c.HLine(x + 1, 8, 5, metal.Dark);
            int kind = (turn + i) % 3, length = kind switch { 0 => 16, 1 => 24, _ => 20 };
            if (kind == 2)
            {
                // A dress: narrow at the waist, flaring to its hem
                c.Rect(x + 1, 9, 5, 7, col);
                for (int r = 0; r < length - 7; r++) c.HLine(x + 1 - Math.Min(1, r / 5), 16 + r, 5 + 2 * Math.Min(1, r / 5), col);
                c.HLine(x, 9 + length - 1, 7, shade);
            }
            else
            {
                c.Rect(x, 9, 7, length, col);
                c.VLine(x + 6, 9, length, shade);
                c.HLine(x, 9 + length - 1, 7, shade);
                c.VLine(x, 9, length, lit);
                // A coat's buttons, a shirt's collar
                if (kind == 1) for (int b = 12; b < 9 + length - 3; b += 4) c.Set(x + 3, b, shade);
                else { c.Set(x + 2, 9, Rgb(250, 250, 252)); c.Set(x + 4, 9, Rgb(250, 250, 252)); }
            }
        }
        Pix.Outline(c, 0.45f);
    }

    /// <summary>
    /// A mannequin on its stand: a pale head and arms, a top and a skirt or trousers in two of the finish's cloths, a
    /// hat on one in two, on a post of the finish's wood with a round foot.
    /// </summary>
    internal static void PaintMannequin(PixelCanvas c, Palette pal, int turn)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        var form = Tone.Of(236, 228, 214);
        var top = Cloth(pal, turn);
        var bottom = Cloth(pal, turn + 3);
        // The stand
        c.Rect(mid - 1, h - 12, 3, 9, pal.Wood.Base);
        c.VLine(mid - 1, h - 12, 9, pal.Wood.Light);
        c.Rect(mid - 7, h - 3, 15, 3, pal.Wood.Dark);
        c.HLine(mid - 6, h - 3, 13, pal.Wood.Base);
        // The head and neck
        c.Rect(mid - 4, 4, 8, 9, form.Base);
        c.VLine(mid - 4, 5, 7, form.Light);
        c.VLine(mid + 3, 5, 7, form.Dark);
        c.Rect(mid - 1, 13, 3, 2, form.Dark);
        // A hat on one mannequin in two: a cap's crown and peak
        if (turn % 2 == 0)
        {
            var hat = Cloth(pal, turn + 5);
            c.Rect(mid - 5, 1, 10, 4, hat);
            c.HLine(mid - 5, 1, 10, PixelCanvas.Light1(hat, 0.3f));
            c.Rect(mid + 2, 4, 6, 2, PixelCanvas.Shadow(hat, 0.25f));
        }
        // The top: shoulders, sleeves and body
        c.Rect(mid - 8, 15, 16, 15, top);
        c.HLine(mid - 8, 15, 16, PixelCanvas.Light1(top, 0.3f));
        c.VLine(mid + 7, 16, 14, PixelCanvas.Shadow(top, 0.28f));
        c.VLine(mid - 3, 18, 10, PixelCanvas.Shadow(top, 0.18f));
        c.VLine(mid + 2, 18, 10, PixelCanvas.Shadow(top, 0.18f));
        // The hands below the sleeves
        c.Rect(mid - 8, 30, 3, 3, form.Base);
        c.Rect(mid + 5, 30, 3, 3, form.Base);
        // A skirt flaring or a pair of trousers by turns
        if (turn % 3 == 1)
            for (int r = 0; r < 12; r++) c.HLine(mid - 5 - r / 4, 30 + r, 10 + r / 2, r == 11 ? PixelCanvas.Shadow(bottom, 0.28f) : bottom);
        else
        {
            c.Rect(mid - 5, 30, 4, 13, bottom);
            c.Rect(mid + 1, 30, 4, 13, bottom);
            c.VLine(mid + 4, 30, 13, PixelCanvas.Shadow(bottom, 0.28f));
            c.HLine(mid - 5, 30, 10, PixelCanvas.Shadow(bottom, 0.2f));
        }
        Pix.Outline(c, 0.45f);
    }

    /// <summary>
    /// A stand of hats: a post of the finish's wood with a round foot and three pegs, a hat on each, a cap, a beanie
    /// and a wide sun hat in the finish's cloths.
    /// </summary>
    internal static void PaintHatStand(PixelCanvas c, Palette pal, int turn)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        var wood = pal.Wood;
        c.Rect(mid - 1, 6, 3, h - 9, wood.Base);
        c.VLine(mid - 1, 6, h - 9, wood.Light);
        c.Rect(mid - 7, h - 3, 15, 3, wood.Dark);
        c.HLine(mid - 6, h - 3, 13, wood.Base);
        // The pegs
        c.HLine(mid - 6, 18, 5, wood.Dark);
        c.HLine(mid + 2, 26, 5, wood.Dark);
        // A wide sun hat on top
        var sun = Cloth(pal, turn + 4);
        c.Rect(mid - 10, 6, 20, 2, PixelCanvas.Shadow(sun, 0.2f));
        c.Rect(mid - 5, 1, 10, 5, sun);
        c.HLine(mid - 5, 1, 10, PixelCanvas.Light1(sun, 0.3f));
        c.HLine(mid - 5, 4, 10, Cloth(pal, turn + 6));
        // A cap on the left peg, its peak to the left
        var cap = Cloth(pal, turn);
        c.Rect(mid - 9, 13, 7, 5, cap);
        c.HLine(mid - 9, 13, 7, PixelCanvas.Light1(cap, 0.3f));
        c.Rect(mid - 12, 16, 4, 2, PixelCanvas.Shadow(cap, 0.25f));
        // A beanie on the right peg, ribbed at its hem
        var beanie = Cloth(pal, turn + 2);
        c.Rect(mid + 2, 20, 7, 6, beanie);
        c.HLine(mid + 3, 19, 5, beanie);
        c.HLine(mid + 2, 25, 7, PixelCanvas.Shadow(beanie, 0.25f));
        c.Set(mid + 5, 18, PixelCanvas.Light1(beanie, 0.3f));
        c.Set(mid + 6, 18, PixelCanvas.Light1(beanie, 0.3f));
        Pix.Outline(c, 0.45f);
    }

    /// <summary>
    /// A wall of folded clothes on the back wall, as a wall of shelves hangs there: a frame of the finish's wood 56
    /// texels high and six proud of the wall, cubbies 14 wide in three rows, a stack of folded garments in each.
    /// </summary>
    private static void FoldedShelf(KitBuilder kit, Palette pal, int w, int turn)
    {
        const int proud = 6, high = 56;
        int sw = w - 2;
        var wood = pal.Wood;
        var top = kit.Face($"store.folded.top.{pal.Name}.{sw}", sw, proud, c => Top(c, wood));
        var side = kit.Face($"store.folded.side.{pal.Name}", proud, high, c => Pix.Raised(c, 0, 0, proud, high, Tone.Of(wood.Dark)));
        var front = kit.Face($"store.folded.front.{pal.Name}.{sw}.{turn}", sw, high, c => PaintFolded(c, pal, turn));
        kit.Box(1, w - 1, 32, 32 + proud, 0, high, top, front, side, side);
    }

    internal static void PaintFolded(PixelCanvas c, Palette pal, int turn)
    {
        int w = c.Width, h = c.Height;
        var wood = pal.Wood;
        Pix.Raised(c, 0, 0, w, h, wood);
        int cols = Math.Max(1, (w - 4) / 14), cw = (w - 4) / cols;
        const int rows = 3;
        int rh = (h - 6) / rows;
        for (int r = 0; r < rows; r++)
            for (int k = 0; k < cols; k++)
            {
                int x = 2 + k * cw, y = 2 + r * rh;
                // The cubby's dark back
                c.Rect(x + 1, y + 1, cw - 2, rh - 2, PixelCanvas.Shadow(wood.Dark, 0.35f));
                // A stack of two to four folded garments, each three texels deep with a lit fold along its top
                int stack = 2 + (turn + r * 2 + k) % 3;
                for (int s = 0; s < stack; s++)
                {
                    var col = Cloth(pal, turn + r * cols + k + s * 3);
                    int sy = y + rh - 2 - (s + 1) * 3;
                    c.Rect(x + 2, sy, cw - 4, 3, col);
                    c.HLine(x + 2, sy, cw - 4, PixelCanvas.Light1(col, 0.3f));
                    c.Set(x + cw - 3, sy + 1, PixelCanvas.Shadow(col, 0.3f));
                }
            }
    }

    /// <summary>
    /// A low tiered stand of shoes: two steps of the finish's wood, and on each pair after pair of shoes in the
    /// finish's cloths, toes to the front.
    /// </summary>
    private static void ShoeDisplay(KitBuilder kit, Palette pal, int w, int d, int turn)
    {
        var wood = pal.Wood;
        int x0 = 3, x1 = w - 3;
        int bw = x1 - x0;
        Art Front(int high) => kit.Face($"store.shoes.front.{pal.Name}.{bw}x{high}", bw, high, c => Pix.Raised(c, 0, 0, bw, high, wood));
        Art Side(int deep, int high) => kit.Face($"store.shoes.side.{pal.Name}.{deep}x{high}", deep, high, c => Pix.Raised(c, 0, 0, deep, high, Tone.Of(wood.Dark)));
        // The low step at the front and the high one behind it
        int zMid = d / 2, zBack = 5, zFront = d - 4;
        var lowTop = kit.Face($"store.shoes.low.{pal.Name}.{bw}x{zFront - zMid}.{turn}", bw, zFront - zMid, c => PaintShoes(c, pal, turn));
        kit.Box(x0, x1, zMid, zFront, 0, 8, lowTop, Front(8), Side(zFront - zMid, 8), Side(zFront - zMid, 8));
        var highTop = kit.Face($"store.shoes.high.{pal.Name}.{bw}x{zMid - zBack}.{turn}", bw, zMid - zBack, c => PaintShoes(c, pal, turn + 4));
        kit.Box(x0, x1, zBack, zMid, 0, 16, highTop, Front(16), Side(zMid - zBack, 16), Side(zMid - zBack, 16), Front(16));
    }

    internal static void PaintShoes(PixelCanvas c, Palette pal, int turn)
    {
        int w = c.Width, h = c.Height;
        Top(c, pal.Wood);
        int pairs = Math.Max(1, (w - 4) / 11);
        for (int i = 0; i < pairs; i++)
        {
            int x = 3 + i * (w - 6) / pairs;
            var col = Cloth(pal, turn + i * 2);
            var shade = PixelCanvas.Shadow(col, 0.3f);
            int y = Math.Max(1, h / 2 - 4);
            foreach (int dx in new[] { 0, 5 })
            {
                // A shoe from above: a rounded toe to the front, a pale opening at its heel
                c.Rect(x + dx, y, 4, 8, col);
                c.VLine(x + dx + 3, y, 8, shade);
                c.HLine(x + dx, y + 7, 4, shade);
                c.Rect(x + dx + 1, y + 1, 2, 2, Rgb(246, 240, 228));
            }
        }
    }

    // ------------------------------------------------------------------ the room's own surfaces

    /// <summary>
    /// A clothing floor's floor by its finish (style guide, "Rooms", "The clothing floors"): Veilstone's cool stone
    /// flags, Celadon's white and mint tiles, Goldenrod's honey parquet in a basket weave, Lilycove's white and pale
    /// blue tiles with a lozenge of sea blue where four meet.
    /// </summary>
    public static Color FloorTexel(HallStyle hall, int x, int y)
    {
        switch (hall)
        {
            case HallStyle.StoreStone:
            {
                // Flags 32 by 16, every other row half a flag along, in three cool greys; a grout of slate
                int row = y / 16, along = x + row % 2 * 16, flag = along / 32;
                int lx = along % 32, ly = y % 16;
                if (lx == 31 || ly == 15) return Rgb(112, 126, 148);
                uint pick = Hash(flag, row, 701) % 3;
                var tone = pick == 0 ? Rgb(164, 178, 198) : pick == 1 ? Rgb(150, 166, 188) : Rgb(176, 188, 206);
                return lx == 0 || ly == 0 ? PixelCanvas.Light1(tone, 0.3f) : tone;
            }
            case HallStyle.StoreBrass:
            {
                // Honey parquet in squares of 16, each two blocks of 16 by 8 laid across or along by turns
                int sx = x / 16, sy = y / 16, lx = x % 16, ly = y % 16;
                bool across = (sx + sy) % 2 == 0;
                int lane = across ? ly / 8 : lx / 8, j = across ? ly % 8 : lx % 8;
                if (j == 7 || (across ? lx == 15 : ly == 15)) return Rgb(150, 100, 58);
                uint pick = Hash(sx * 2 + lane, sy, 702) % 3;
                return pick == 0 ? Rgb(214, 160, 98) : pick == 1 ? Rgb(194, 138, 80) : Rgb(206, 150, 90);
            }
            case HallStyle.StoreWool:
            {
                // Oak boards eight texels deep running east and west, 48 long, their ends staggered row by row, in three browns
                int row = y / 8, along = x + row * 20 % 48, board = along / 48;
                if (y % 8 == 7 || along % 48 == 47) return Rgb(104, 72, 48);
                uint pick = Hash(board, row, 703) % 3;
                return pick == 0 ? Rgb(160, 116, 76) : pick == 1 ? Rgb(146, 104, 68) : Rgb(154, 110, 74);
            }
            case HallStyle.StoreClay:
            {
                // Clay tiles 16 square in two warm tones, a small blue tile set where four meet, every other corner
                int cx = (x + 16) % 32 - 16, cy = (y + 16) % 32 - 16, away = Math.Max(Math.Abs(cx), Math.Abs(cy));
                if (x % 64 < 32 == (y % 64 < 32) && away <= 3) return away == 3 ? Rgb(236, 228, 210) : Rgb(56, 104, 172);
                int lx = x % 16, ly = y % 16;
                if (lx == 15 || ly == 15) return Rgb(150, 92, 66);
                var tile = Hash(x / 16, y / 16, 704) % 2 == 0 ? Rgb(206, 132, 96) : Rgb(196, 122, 86);
                return lx == 0 || ly == 0 ? PixelCanvas.Light1(tile, 0.25f) : tile;
            }
            default:
            {
                bool sea = hall == HallStyle.StoreSea;
                var (a, b) = sea ? (Rgb(244, 248, 252), Rgb(206, 226, 244)) : (Rgb(246, 248, 248), Rgb(206, 236, 222));
                // A lozenge of sea blue where four tiles meet, every other corner
                if (sea)
                {
                    int cx = (x + 16) % 32 - 16, cy = (y + 16) % 32 - 16, away = Math.Abs(cx) + Math.Abs(cy);
                    if (x % 64 < 32 == (y % 64 < 32) && away <= 3) return away == 3 ? Rgb(40, 90, 156) : Rgb(70, 130, 200);
                }
                var tile = (x / 16 + y / 16) % 2 == 0 ? a : b;
                int lx = x % 16, ly = y % 16;
                return lx == 15 || ly == 15 ? PixelCanvas.Shadow(b, 0.15f) : lx == 0 || ly == 0 ? PixelCanvas.Light1(tile, 0.35f) : tile;
            }
        }
    }

    /// <summary>The wall strip's colours of a finish: paper, motif, wainscot, trim and skirting.</summary>
    public static (Color Paper, Color Motif, Tone Wainscot, Tone Trim, Tone Skirting) WallColours(HallStyle hall) => hall switch
    {
        // Celadon: white with mint dots over a wainscot of the town's green
        HallStyle.StoreBright => (Rgb(248, 250, 248), Rgb(150, 212, 176), Tone.Of(86, 170, 118), Tone.Of(252, 252, 252), Tone.Of(48, 112, 74)),
        // Goldenrod: brick (its motif the mortar) over dark wood, a brass rail
        HallStyle.StoreBrass => (Rgb(178, 92, 66), Rgb(214, 172, 140), Tone.Of(110, 70, 44), Tone.Of(220, 176, 84), Tone.Of(70, 46, 30)),
        // Lilycove: white with sea-blue waves over a wainscot of sea blue
        HallStyle.StoreSea => (Rgb(246, 250, 252), Rgb(110, 166, 214), Tone.Of(60, 120, 190), Tone.Of(250, 252, 254), Tone.Of(36, 74, 130)),
        // Motostoke: bottle green in a windowpane check over mahogany, a brass rail
        HallStyle.StoreWool => (Rgb(74, 108, 90), Rgb(104, 138, 116), Tone.Of(112, 62, 44), Tone.Of(212, 172, 92), Tone.Of(66, 38, 30)),
        // Mesagoza: whitewash with clay dots over painted tiles of blue
        HallStyle.StoreClay => (Rgb(250, 246, 236), Rgb(222, 164, 130), Tone.Of(62, 112, 176), Tone.Of(240, 228, 204), Tone.Of(158, 86, 58)),
        // Veilstone: blue-grey stone over a wainscot of wood
        _ => (Rgb(192, 204, 220), Rgb(168, 182, 204), Tone.Of(150, 104, 66), Tone.Of(236, 238, 242), Tone.Of(96, 66, 44)),
    };

    private static uint Hash(int x, int y, int salt)
    {
        unchecked
        {
            uint h = (uint)(x * 73856093) ^ (uint)(y * 19349663) ^ (uint)(salt * 83492791);
            h ^= h >> 13;
            h *= 0x5bd1e995;
            h ^= h >> 15;
            return h;
        }
    }
}
