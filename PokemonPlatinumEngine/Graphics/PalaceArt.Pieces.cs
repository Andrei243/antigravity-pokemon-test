using System;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands in the rooms of Voioasa's palace (plan 46 · CP26; style guide, "The palace's rooms"): one kind of prop,
/// <see cref="PropType.PalacePiece"/>, its look by the name its map file gives (<see cref="Prop.Model"/>). It blocks
/// nothing by itself: the room's <c>solid</c> does.
/// </summary>
internal static partial class PalaceArt
{
    /// <summary>Every piece by its name, with the tiles it covers.</summary>
    public static readonly (string Name, int Width, int Depth)[] Pieces =
    {
        ("column", 1, 1), ("candles", 1, 1), ("stove", 1, 1), ("lantern", 1, 1), ("halberds", 1, 1), ("flag", 1, 1), ("drum", 1, 1),
        ("sticks", 1, 1), ("birch", 1, 1), ("hay", 1, 1), ("cone", 1, 1), ("volcano", 2, 2), ("shoe", 2, 1), ("throne", 3, 1),
        ("bucium", 2, 1), ("standard.sun", 1, 1), ("standard.moon", 1, 1), ("register", 3, 1), ("crown", 1, 1)
    };

    public static bool Builds(Prop p) => p.Type is PropType.PalacePiece or PropType.PalaceHanging;

    public static void Build(KitBuilder kit, Prop p, Map map)
    {
        int w = p.Width * T, d = p.Depth * T;
        if (p.Type == PropType.PalaceHanging)
        {
            Hang(kit, p, w);
            return;
        }
        // Two of a kind in a room burn and bubble apart
        int turn = (p.X * 3 + p.Y * 5) % 4;
        switch (p.Model)
        {
            case "" or "column":
                kit.Block("palace.column.foot", Stone, 5, 27, 8, 28, 0, 8);
                kit.Sprite(kit.Face("palace.column", 24, 70, PaintColumn), 16, 20, 8);
                break;
            case "candles":
                kit.Sprite(kit.Frames($"palace.candles.{turn}", 30, 62, 4, 5f, (c, f) => PaintCandles(c, f + turn)), 16, 20);
                break;
            case "stove": Stove(kit); break;
            case "lantern":
                kit.Sprite(kit.Frames($"palace.lantern.{turn}", 20, 56, 4, 3f, (c, f) => PaintLantern(c, f + turn)), 16, 20);
                break;
            case "halberds":
                kit.Sprite(kit.Face("palace.halberds", 30, 66, PaintHalberds), 16, 18);
                break;
            case "flag":
                kit.Sprite(kit.Face("palace.flag", 28, 76, PaintDanceFlag), 16, 20);
                break;
            case "drum":
                kit.Sprite(kit.Face("palace.drum", 30, 30, PaintDrum), 16, 22);
                break;
            case "sticks":
                kit.Sprite(kit.Face("palace.sticks", 30, 46, PaintSticks), 16, 18);
                break;
            case "birch":
                kit.Sprite(kit.Face($"palace.birch.{turn % 2}", 34, 76, c => PaintBirch(c, turn % 2 == 1)), 16, 20);
                break;
            case "hay":
                kit.Sprite(kit.Face("palace.hay", 30, 38, PaintSheaf), 16, 22);
                break;
            case "cone":
                kit.Sprite(kit.Frames($"palace.cone.{turn}", 32, 30, 8, 4f, (c, f) => PaintMudCone(c, (f + turn * 2) % 8)), 16, 26);
                break;
            case "volcano":
                kit.Sprite(kit.Frames($"palace.volcano.{turn}", 64, 54, 8, 4f, (c, f) => PaintMudCone(c, (f + turn * 2) % 8)), 32, 54);
                break;
            case "shoe":
                kit.Sprite(kit.Face("palace.shoe", 60, 40, PaintGiantShoe), 32, 22);
                break;
            case "throne": Throne(kit); break;
            case "bucium":
                kit.Sprite(kit.Face("palace.bucium", 62, 40, PaintBucium), 32, 20);
                break;
            case "standard.sun":
            case "standard.moon":
                bool moon = p.Model == "standard.moon";
                kit.Sprite(kit.Face($"palace.{p.Model}", 26, 76, c => PaintStandard(c, moon)), 16, 18);
                break;
            case "register": Register(kit); break;
            case "crown":
                kit.Block("palace.crown.foot", Walnut, 5, 27, 8, 28, 0, 20);
                kit.Sprite(kit.Face("palace.crown", 24, 32, PaintCrown), 16, 18, 20);
                break;
            default:
                throw new InvalidOperationException($"No piece of the palace is called '{p.Model}'.");
        }
    }

    /// <summary>A shaft turned like rope between a carved capital and a ringed base, lit from the left as a round thing is.</summary>
    internal static void PaintColumn(PixelCanvas c)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        for (int y = 14; y < h - 6; y++)
            for (int x = -7; x < 7; x++)
            {
                // (in steps of two texels, so no texel of the rope stands alone)
                int band = ((x + 8) / 2 * 2 + y / 2 * 3) % 9;
                var col = band < 2 ? Stone.Deep : band < 4 ? Stone.Dark : x < -3 ? Stone.Light : x > 3 ? Stone.Dark : Stone.Base;
                c.SetRaw(mid + x, y, col);
            }
        // The capital: leaves under a slab, a line of gold
        c.Rect(mid - 11, 1, 22, 3, Stone.Light);
        c.Rect(mid - 11, 4, 22, 1, Stone.Dark);
        for (int y = 5; y < 13; y++)
        {
            int half = 10 - (y - 5) / 3;
            c.Rect(mid - half, y, half * 2, 1, Stone.Base);
        }
        foreach (int x in new[] { -8, -3, 2, 7 }) c.Rect(mid + x - 1, 6, 2, 5, Stone.Dark);
        c.Rect(mid - 7, 12, 14, 2, Gold.Base);
        // The base's two rings
        c.Rect(mid - 8, h - 6, 16, 2, Gold.Base);
        c.Rect(mid - 9, h - 4, 18, 2, Stone.Light);
        c.Rect(mid - 9, h - 2, 18, 1, Stone.Dark);
        Pix.Outline(c, 0.42f);
    }

    private static void Flame(PixelCanvas c, int x, int foot, int frame)
    {
        int lean = (frame % 4) switch { 1 => 1, 3 => -1, _ => 0 }, tall = frame % 2 == 0 ? 6 : 5;
        c.Rect(x - 1, foot - 3, 3, 3, Rgb(248, 156, 56));
        c.Rect(x, foot - 2, 1, 2, Rgb(255, 232, 150));
        c.Rect(x + lean, foot - tall, 1, tall - 2, Rgb(255, 206, 96));
    }

    /// <summary>A standing candle-tree of dark iron: three curling arms on a twisted stem, five candles alight.</summary>
    internal static void PaintCandles(PixelCanvas c, int frame)
    {
        int h = c.Height;
        const int mid = 14;
        c.Rect(mid, 18, 2, h - 23, Iron.Base);
        c.VLine(mid, 18, h - 23, Iron.Light);
        for (int y = 26; y < h - 8; y += 6) c.Rect(mid - 1, y, 4, 2, Iron.Dark);
        // The feet
        c.Line(mid, h - 6, 6, h - 2, Iron.Base);
        c.Line(mid, h - 5, 6, h - 1, Iron.Dark);
        c.Line(mid + 1, h - 6, 23, h - 2, Iron.Base);
        c.Line(mid + 1, h - 5, 23, h - 1, Iron.Dark);
        // Arms: a wide pair and a narrow one, each up from the stem to its cup
        foreach (var (reach, top) in new[] { (11, 20), (6, 16) })
            foreach (int side in new[] { -1, 1 })
            {
                int x = mid + (side < 0 ? 0 : 1);
                c.Line(x, top + 10, x + side * (reach - 3), top + 8, Iron.Base);
                c.Line(x + side * (reach - 3), top + 8, x + side * reach, top + 2, Iron.Base);
                c.Rect(x + side * reach - 1, top + 1, 4, 2, Iron.Light);
                c.Rect(x + side * reach, top - 5, 2, 6, Rgb(232, 218, 186));
                Flame(c, x + side * reach, top - 5, frame + reach + side);
            }
        c.Rect(mid - 1, 16, 4, 2, Iron.Light);
        c.Rect(mid, 9, 2, 7, Rgb(232, 218, 186));
        Flame(c, mid, 9, frame);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>A stove of green glazed tiles, a crest along its head and the fire showing through its iron door.</summary>
    private static void Stove(KitBuilder kit)
    {
        const int w = 28, d = 20, h = 66;
        void Tiles(PixelCanvas c)
        {
            var glaze = Tone.Of(62, 122, 98, 104, 162, 128, 40, 88, 78);
            c.Rect(0, 0, c.Width, c.Height, glaze.Dark);
            for (int y = 6; y < c.Height - 6; y += 9)
                for (int x = 0; x < c.Width; x += 9)
                {
                    c.Rect(x + 1, y + 1, 8, 8, glaze.Base);
                    c.HLine(x + 1, y + 1, 8, glaze.Light);
                    c.Rect(x + 4, y + 3, 2, 4, glaze.Light);
                    c.Rect(x + 3, y + 4, 4, 2, glaze.Light);
                }
            c.Rect(0, 0, c.Width, 6, glaze.Base);
            c.HLine(0, 0, c.Width, glaze.Light);
            c.HLine(0, 5, c.Width, glaze.Deep);
            c.Rect(0, c.Height - 6, c.Width, 6, Iron.Base);
            c.HLine(0, c.Height - 6, c.Width, Iron.Light);
        }
        var front = kit.Face("palace.stove.front", w, h, c =>
        {
            Tiles(c);
            c.Rect(7, h - 26, 14, 16, Iron.Dark);
            Pix.Border(c, 7, h - 26, 14, 16, Iron.Light);
            c.Rect(9, h - 23, 10, 10, Rgb(206, 84, 34));
            c.Rect(11, h - 19, 6, 6, Rgb(248, 164, 62));
            for (int x = 10; x < 19; x += 3) c.VLine(x, h - 24, 12, Iron.Dark);
        });
        var side = kit.Face("palace.stove.side", d, h, Tiles);
        var top = kit.Face("palace.stove.top", w, d, c => Pix.Raised(c, 0, 0, w, d, Tone.Of(50, 104, 86)));
        kit.Box(2, 2 + w, 4, 4 + d, 0, h, top, front, side, side);
    }

    /// <summary>The night watch's lantern on an iron post, its glass warm.</summary>
    internal static void PaintLantern(PixelCanvas c, int frame)
    {
        int h = c.Height;
        c.Rect(9, 20, 3, h - 24, Iron.Base);
        c.VLine(9, 20, h - 24, Iron.Light);
        c.Rect(5, h - 4, 11, 3, Iron.Dark);
        c.HLine(5, h - 4, 11, Iron.Base);
        // The roof and its ring
        c.Rect(9, 1, 3, 2, Iron.Light);
        for (int y = 3; y < 7; y++) c.Rect(10 - (y - 1), y, 2 * (y - 1) + 1, 1, y == 3 ? Iron.Light : Iron.Base);
        c.Rect(4, 7, 13, 11, Rgb(244, 186, 84));
        c.Rect(7, 9, 7, 8, Rgb(252, 216, 124));
        Flame(c, 10, 17, frame);
        foreach (int x in new[] { 4, 16 }) c.VLine(x, 7, 11, Iron.Dark);
        c.HLine(4, 12, 13, Iron.Dark);
        c.Rect(3, 18, 15, 2, Iron.Base);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>The watch's halberds in their rack, a round shield with a crescent hung before them.</summary>
    internal static void PaintHalberds(PixelCanvas c)
    {
        int h = c.Height;
        var steel = Tone.Of(158, 166, 186);
        foreach (int x in new[] { 6, 15, 24 })
        {
            c.Rect(x - 1, 10, 2, h - 12, Walnut.Light);
            c.VLine(x, 10, h - 12, Walnut.Dark);
            // The blade, its spike and the beak behind it
            c.Rect(x - 1, 1, 2, 10, steel.Light);
            c.FlatPoly(steel.Base, x, 8, x + 5, 6, x + 5, 16, x, 14);
            c.VLine(x + 4, 7, 8, steel.Light);
            c.Rect(x - 4, 10, 3, 2, steel.Dark);
        }
        c.Rect(1, h - 24, 28, 3, Walnut.Base);
        c.HLine(1, h - 24, 28, Walnut.Light);
        c.Rect(1, h - 4, 28, 4, Walnut.Dark);
        c.HLine(1, h - 4, 28, Walnut.Base);
        Disc(c, 15, h - 26, 10, Rgb(40, 46, 86));
        Ring(c, 15, h - 26, 10, 8, steel.Base);
        Moon(c, 15, h - 26, 5.5f, 0.17f, Rgb(224, 208, 154), Rgb(40, 46, 86));
        Pix.Outline(c, 0.5f);
    }

    /// <summary>The flag of the căluș: a tall pole, a linen cloth tied to it with garlic and wormwood, red ribbons down it.</summary>
    internal static void PaintDanceFlag(PixelCanvas c)
    {
        int h = c.Height;
        c.Rect(8, 3, 2, h - 6, Walnut.Light);
        c.VLine(9, 3, h - 6, Walnut.Dark);
        c.Rect(3, h - 4, 12, 4, Walnut.Base);
        c.HLine(3, h - 4, 12, Walnut.Light);
        // The cloth, falling in three folds
        c.FlatPoly(Linen, 10, 9, 26, 12, 24, 40, 18, 37, 15, 42, 10, 38);
        c.FlatPoly(LinenShade, 17, 11, 20, 11, 18, 37, 15, 41);
        for (int i = 0; i < 4; i++) c.Rect(11 + i * 4, 31 + i % 2, 2, 2, Thread);
        c.HLine(11, 14, 13, Thread);
        c.HLine(11, 28, 12, Thread);
        // Wormwood and three heads of garlic at the knot
        c.Rect(4, 6, 11, 4, Rgb(112, 146, 104));
        c.Rect(6, 3, 6, 4, Rgb(136, 170, 120));
        foreach (int x in new[] { 4, 9, 13 })
        {
            c.Rect(x, 9, 4, 4, Rgb(222, 210, 206));
            c.Rect(x + 1, 13, 2, 1, Rgb(184, 160, 170));
        }
        // Ribbons
        c.FlatPoly(Thread, 7, 13, 5, 30, 3, 44, 6, 44, 8, 28);
        c.FlatPoly(Rgb(214, 170, 82), 8, 13, 8, 36, 6, 54, 8, 54, 10, 34);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>A great drum on its stand, red and linen by turns, its cords drawn tight, two sticks across it.</summary>
    internal static void PaintDrum(PixelCanvas c)
    {
        int w = c.Width;
        c.Rect(4, 24, 3, 5, Walnut.Dark);
        c.Rect(w - 7, 24, 3, 5, Walnut.Dark);
        c.Rect(2, 9, w - 4, 16, Crimson.Base);
        for (int x = 2; x < w - 2; x++)
        {
            // The cords, up and down between the hoops
            int k = (x - 2) % 8;
            int y = 11 + (k < 4 ? k * 3 : (7 - k) * 3);
            c.Rect(x, y, 1, 2, Linen);
        }
        c.Rect(2, 9, 3, 16, Crimson.Light);
        c.Rect(w - 6, 9, 4, 16, Crimson.Dark);
        c.Rect(1, 23, w - 2, 2, Gold.Base);
        c.FlatEllipse(w / 2f, 7f, w / 2f - 1, 5f, Gold.Base);
        c.FlatEllipse(w / 2f, 6.5f, w / 2f - 3, 3.6f, Rgb(224, 208, 176));
        c.Line(6, 3, 20, 8, Walnut.Light);
        c.Line(24, 3, 12, 8, Walnut.Light);
        c.Rect(19, 7, 3, 2, Thread);
        c.Rect(10, 7, 3, 2, Thread);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>The dancers' sticks in their rack, wound with red, and the bells for the knee hung under them.</summary>
    internal static void PaintSticks(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        c.Rect(2, 5, w - 4, h - 8, Walnut.Deep);
        for (int i = 0; i < 5; i++)
        {
            int x = 3 + i * 5;
            for (int y = 1 + i % 2 * 2; y < h - 4; y++)
            {
                bool wound = (y + i * 3) % 8 < 3;
                c.Rect(x, y, 3, 1, wound ? Thread : Rgb(206, 176, 126));
                c.Rect(x + 2, y, 1, 1, wound ? Crimson.Dark : Rgb(166, 130, 90));
            }
            c.Rect(x - 1, 1 + i % 2 * 2, 5, 3, Walnut.Base);
        }
        c.Rect(0, 14, w, 3, Walnut.Base);
        c.HLine(0, 14, w, Walnut.Light);
        c.Rect(0, h - 5, w, 5, Walnut.Base);
        c.HLine(0, h - 5, w, Walnut.Light);
        // Straps of bells
        foreach (int x in new[] { 4, 17 })
        {
            c.Rect(x, 24, 10, 3, Rgb(92, 52, 40));
            foreach (int b in new[] { 0, 4, 8 })
            {
                c.Rect(x + b - 1, 27, 3, 3, Gold.Base);
                c.Rect(x + b - 1, 27, 2, 1, Gold.Light);
            }
        }
        Pix.Outline(c, 0.5f);
    }

    /// <summary>A young birch in a tub of willow, a crown of yellow flowers hung from it by a ribbon.</summary>
    internal static void PaintBirch(PixelCanvas c, bool mirrored)
    {
        int h = c.Height;
        var leaf = Tone.Of(116, 168, 84, 162, 204, 112, 76, 128, 72);
        // The crown: three masses of leaf, each lit at its head
        foreach (var (x, y, r) in new[] { (11, 26, 10), (24, 24, 9), (17, 14, 12), (17, 32, 10) })
        {
            Disc(c, x, y + 1, r, leaf.Dark);
            Disc(c, x, y - 1, r - 1, leaf.Base);
            Disc(c, x - 2, y - 4, r * 0.5f, leaf.Light);
        }
        // The trunk, white with dark scars
        for (int y = 30; y < h - 14; y++)
        {
            c.Rect(16, y, 4, 1, Rgb(222, 218, 206));
            c.Rect(19, y, 1, 1, Rgb(172, 166, 160));
        }
        foreach (int y in new[] { 36, 44, 53 }) c.Rect(16, y, 2, 2, Rgb(70, 62, 66));
        c.Rect(18, 48, 2, 2, Rgb(70, 62, 66));
        // The tub
        c.FlatPoly(Rgb(170, 122, 74), 7, h - 15, 29, h - 15, 26, h - 1, 10, h - 1);
        for (int y = h - 14; y < h - 2; y += 4)
            for (int x = 9 + (y / 4 % 2) * 3; x < 26; x += 6) c.Rect(x, y, 3, 2, Rgb(206, 160, 104));
        c.Rect(6, h - 16, 24, 3, Rgb(132, 90, 58));
        // The crown of flowers
        for (int i = 0; i < 12; i++)
        {
            float a = i * MathF.Tau / 12;
            int x = 26 + (int)MathF.Round(MathF.Cos(a) * 5), y = 42 + (int)MathF.Round(MathF.Sin(a) * 5);
            c.Rect(x - 1, y - 1, 3, 3, i % 3 == 0 ? Rgb(92, 148, 74) : i % 2 == 0 ? Bedstraw : BedstrawShade);
        }
        c.Rect(26, 30, 1, 7, Thread);
        Pix.Outline(c, 0.5f);
        if (mirrored) c.MirrorHorizontal();
    }

    /// <summary>A sheaf of cut hay and bedstraw bound with a red thread.</summary>
    internal static void PaintSheaf(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        for (int i = 0; i < 13; i++)
        {
            int top = 2 + i * 2, foot = 7 + i * 16 / 12;
            var straw = (i % 3) switch { 0 => Rgb(214, 176, 92), 1 => Rgb(190, 150, 74), _ => Rgb(228, 196, 116) };
            c.Line(top + 1, 6 + Math.Abs(i - 6), foot, 22, straw);
            c.Line(top + 2, 6 + Math.Abs(i - 6), foot + 1, 22, straw);
            c.Line(foot, 22, 4 + i * 22 / 12, h - 2, straw);
            c.Line(foot + 1, 22, 5 + i * 22 / 12, h - 2, straw);
            if (i % 2 == 0) c.Rect(top, 2 + Math.Abs(i - 6), 4, 5, i % 4 == 0 ? Bedstraw : Rgb(232, 228, 212));
        }
        c.Rect(6, 20, w - 12, 4, Thread);
        c.HLine(6, 20, w - 12, Crimson.Light);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>
    /// A mud volcano: a grey cone with mud run down it in tongues, the mud in its mouth rising in a bubble that swells,
    /// bursts and falls in eight frames. Any size; the mouth is a quarter of its width.
    /// </summary>
    internal static void PaintMudCone(PixelCanvas c, int frame)
    {
        int w = c.Width, h = c.Height, top = h / 3;
        var mud = Tone.Of(134, 126, 122, 172, 164, 156, 98, 92, 94);
        float mid = w / 2f, mouth = w / 7f;
        for (int y = top; y < h - 1; y++)
        {
            float k = (y - top) / (float)(h - 2 - top), half = mouth + (w / 2f - 2 - mouth) * MathF.Pow(k, 1.35f);
            for (int x = (int)(mid - half); x < mid + half; x++)
            {
                float u = (x + 0.5f - mid) / half;
                // Tongues of newer mud, three of them, wider as they go down
                float lane = u * 2.2f + 0.35f * MathF.Sin(k * 5f);
                bool tongue = MathF.Abs(lane - MathF.Round(lane)) < 0.2f && k < 0.86f;
                var col = u < -0.55f ? mud.Light : u > 0.5f ? mud.Dark : mud.Base;
                if (tongue) col = u > 0.5f ? Rgb(84, 82, 88) : Rgb(108, 104, 108);
                c.SetRaw(x, y, col);
            }
        }
        // The rim and the mud in it
        c.FlatEllipse(mid, top, mouth + 1.5f, 3f, mud.Light);
        c.FlatEllipse(mid, top, mouth - 0.5f, 1.8f, Rgb(78, 78, 88));
        float swell = frame switch { 0 => 0.25f, 1 => 0.45f, 2 => 0.65f, 3 => 0.85f, 4 => 1f, _ => 0f };
        if (swell > 0f)
        {
            float r = mouth * swell;
            for (int y = (int)(top - r * 1.1f); y <= top; y++)
                for (int x = (int)(mid - r); x <= mid + r; x++)
                {
                    float u = (x + 0.5f - mid) / r, v = (y - top) / (r * 1.1f);
                    if (u * u + v * v > 1f) continue;
                    c.SetRaw(x, y, u < -0.1f && v < -0.3f && u * u + v * v < 0.6f ? Rgb(178, 176, 180) : Rgb(112, 110, 116));
                }
        }
        else if (frame is 5 or 6)
        {
            // Drops thrown up and coming down
            int up = frame == 5 ? 5 : 3, wide = (int)mouth + (frame == 5 ? 0 : 3);
            foreach (var (dx, dy) in new[] { (-wide, 0), (wide - 2, 1), (-1, -2) }) c.Rect((int)mid + dx, top - up + dy - 2, 2, 2, Rgb(112, 110, 116));
        }
        Pix.Outline(c, 0.45f);
    }

    /// <summary>One shoe of a giant's: a peasant's opincă of laced hide with its toe turned up, as long as a cart.</summary>
    internal static void PaintGiantShoe(PixelCanvas c)
    {
        var hide = Tone.Of(158, 106, 66, 194, 142, 92, 116, 74, 52);
        c.FlatPoly(hide.Dark, 4, 26, 1, 18, 6, 12, 12, 20, 24, 24, 54, 22, 58, 34, 52, 38, 12, 38);
        c.FlatPoly(hide.Base, 5, 25, 4, 18, 7, 15, 13, 23, 25, 26, 52, 24, 55, 33, 50, 35, 14, 35);
        // The opening, and wool foot-cloth in it
        c.FlatPoly(Linen, 28, 24, 34, 8, 50, 6, 53, 24, 40, 28);
        c.FlatPoly(LinenShade, 44, 8, 50, 6, 53, 24, 46, 26);
        foreach (int y in new[] { 11, 17 }) c.Line(33, y + 2, 51, y, Thread);
        // Thongs laced over the instep and up the cloth
        for (int i = 0; i < 5; i++) c.Line(16 + i * 5, 23, 19 + i * 5, 32, hide.Deep);
        for (int i = 0; i < 3; i++)
        {
            c.Line(31, 12 + i * 6, 52, 16 + i * 5, hide.Deep);
            c.Line(31, 17 + i * 5, 51, 11 + i * 6, hide.Deep);
        }
        c.HLine(14, 24, 12, hide.Light);
        c.HLine(12, 36, 42, hide.Deep);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>
    /// The throne on its step: a dais three tiles wide under crimson cloth, the chair of walnut and gold with a high back
    /// that ends in a rising sun, the stag's antlers over it.
    /// </summary>
    private static void Throne(KitBuilder kit)
    {
        const int w = 92, d = 28, h = 9;
        var top = kit.Face("palace.dais.top", w, d, c =>
        {
            Pix.Raised(c, 0, 0, w, d, Tone.Of(204, 188, 158));
            c.Rect(22, 0, w - 44, d, Crimson.Base);
            foreach (int x in new[] { 22, w - 24 }) c.Rect(x, 0, 2, d, Gold.Base);
        });
        var front = kit.Face("palace.dais.front", w, h, c =>
        {
            Pix.Raised(c, 0, 0, w, h, Tone.Of(176, 160, 132));
            c.Rect(22, 0, w - 44, h, Crimson.Dark);
            foreach (int x in new[] { 22, w - 24 }) c.Rect(x, 0, 2, h, Gold.Dark);
        });
        var side = kit.Face("palace.dais.side", d, h, c => Pix.Raised(c, 0, 0, d, h, Tone.Of(176, 160, 132)));
        kit.Box(2, 2 + w, 2, 2 + d, 0, h, top, front, side, side);
        kit.Sprite(kit.Face("palace.throne", 52, 66, PaintThrone), 48, 18, h);
    }

    internal static void PaintThrone(PixelCanvas c)
    {
        int h = c.Height;
        const int mid = 26;
        // The antlers
        foreach (int side in new[] { -1, 1 })
            foreach (var (x0, y0, x1, y1) in new[] { (3, 14, 12, 8), (12, 8, 18, 2), (9, 10, 11, 2), (13, 8, 21, 8), (6, 12, 6, 5) })
            {
                c.Line(mid + side * x0, y0, mid + side * x1, y1, Rgb(224, 202, 160));
                c.Line(mid + side * x0, y0 + 1, mid + side * x1, y1 + 1, Rgb(176, 146, 106));
            }
        // The back
        c.FlatPoly(Walnut.Base, mid - 15, 24, mid - 9, 15, mid + 9, 15, mid + 15, 24, mid + 15, 50, mid - 15, 50);
        c.FlatPoly(Gold.Base, mid - 13, 25, mid - 8, 17, mid + 8, 17, mid + 13, 25, mid + 13, 48, mid - 13, 48);
        c.FlatPoly(Crimson.Base, mid - 11, 26, mid - 7, 19, mid + 7, 19, mid + 11, 26, mid + 11, 48, mid - 11, 48);
        for (int y = 30; y < 46; y += 6)
            for (int x = -8 + y / 6 % 2 * 4; x <= 8; x += 8) c.Rect(mid + x - 1, y, 2, 2, Crimson.Light);
        // The rising sun at its head
        Disc(c, mid, 18, 7, Gold.Dark);
        Disc(c, mid, 18, 6, Gold.Light);
        Disc(c, mid, 18, 3, Crimson.Base);
        // Arms and seat
        foreach (int x in new[] { mid - 20, mid + 14 })
        {
            c.Rect(x, 38, 6, 26, Walnut.Base);
            c.VLine(x, 38, 26, Walnut.Light);
            c.Rect(x - 1, 36, 8, 3, Gold.Base);
            c.Rect(x, 34, 6, 2, Gold.Light);
            c.Rect(x, h - 4, 6, 3, Gold.Dark);
        }
        c.Rect(mid - 14, 47, 28, 7, Crimson.Light);
        c.Rect(mid - 14, 51, 28, 3, Crimson.Base);
        c.Rect(mid - 14, 54, 28, 6, Walnut.Base);
        c.HLine(mid - 14, 54, 28, Gold.Base);
        c.Rect(mid - 3, 56, 6, 3, Gold.Base);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>The Champion's bucium on two forks: a horn of ash as long as she is tall, bound with birch bark, its bell turned up.</summary>
    internal static void PaintBucium(PixelCanvas c)
    {
        int h = c.Height;
        foreach (int x in new[] { 15, 41 })
        {
            // Two crossed poles with the horn lying where they cross
            c.Line(x - 4, 10, x + 5, h - 2, Walnut.Base);
            c.Line(x - 3, 10, x + 6, h - 2, Walnut.Dark);
            c.Line(x + 5, 10, x - 4, h - 2, Walnut.Light);
            c.Line(x + 6, 10, x - 3, h - 2, Walnut.Base);
        }
        // The horn: a long thin tube from the mouthpiece in the west, opening at the last to a bell that turns up
        for (int x = 1; x < 58; x++)
        {
            float k = (x - 1) / 57f, r = 1.3f + 0.9f * k + 3.4f * MathF.Pow(k, 9f);
            float y = 19.5f - 26f * MathF.Pow(MathF.Max(0f, k - 0.62f), 1.7f);
            for (int i = (int)MathF.Floor(y - r); i <= y + r; i++)
            {
                bool bark = x % 10 < 2;
                var tone = bark ? Tone.Of(226, 216, 196) : Tone.Of(178, 122, 76);
                c.SetRaw(x, i, i < y - r * 0.3f ? tone.Light : i > y + r * 0.4f ? tone.Dark : tone.Base);
            }
        }
        c.FlatEllipse(58f, 14.4f, 2.4f, 5.4f, Rgb(214, 166, 108));
        c.FlatEllipse(58.6f, 14.4f, 1.3f, 3.8f, Rgb(72, 46, 40));
        c.Rect(27, 21, 2, 9, Thread);
        c.Rect(30, 21, 2, 7, Gold.Base);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>A standard on its pole: the sun on crimson, or the moon on blue.</summary>
    internal static void PaintStandard(PixelCanvas c, bool moon)
    {
        int h = c.Height;
        c.Rect(12, 4, 2, h - 6, Gold.Dark);
        c.Rect(7, h - 4, 12, 3, Gold.Dark);
        c.HLine(7, h - 4, 12, Gold.Base);
        c.FlatPoly(Gold.Light, 13, 0, 16, 4, 13, 8, 10, 4);
        var field = moon ? Tone.Of(48, 62, 122) : Crimson;
        c.Rect(2, 9, 22, 2, Gold.Base);
        c.FlatPoly(field.Base, 3, 11, 23, 11, 23, 50, 13, 58, 3, 50);
        c.Rect(3, 11, 2, 39, field.Light);
        c.Rect(21, 11, 2, 39, field.Dark);
        c.Line(3, 50, 13, 58, Gold.Base);
        c.Line(23, 50, 13, 58, Gold.Base);
        if (moon) Moon(c, 13, 27, 7f, 0.2f, Rgb(220, 218, 226), field.Base);
        else
        {
            for (int i = 0; i < 8; i++)
            {
                float a = i * MathF.Tau / 8;
                c.Line(13, 27, 13 + (int)MathF.Round(MathF.Cos(a) * 8), 27 + (int)MathF.Round(MathF.Sin(a) * 8), Gold.Base);
            }
            Disc(c, 13, 27, 5, Gold.Light);
        }
        // Hills under it
        c.FlatPoly(field.Deep, 5, 46, 10, 38, 13, 43, 17, 36, 21, 46);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>
    /// Where Carpathia writes its Champions down: a carved table three tiles wide with a great book open on it, a quill, and
    /// six cups for the Poké Balls of the team being entered.
    /// </summary>
    private static void Register(KitBuilder kit)
    {
        const int w = 88, d = 26, h = 22;
        var top = kit.Face("palace.register.top", w, d, c =>
        {
            Pix.Raised(c, 0, 0, w, d, Walnut);
            Pix.Border(c, 2, 2, w - 4, d - 4, Gold.Base);
            // The book: two pages, lines of writing, a ribbon
            c.Rect(26, 4, 36, 18, Rgb(120, 34, 40));
            c.Rect(28, 5, 16, 16, Rgb(228, 214, 182));
            c.Rect(44, 5, 16, 16, Rgb(216, 202, 170));
            c.VLine(44, 5, 16, Rgb(168, 148, 118));
            for (int y = 8; y < 19; y += 3)
            {
                c.HLine(30, y, y % 2 == 0 ? 11 : 9, Rgb(116, 96, 92));
                c.HLine(47, y, y < 14 ? 10 : 6, Rgb(116, 96, 92));
            }
            c.Rect(43, 20, 2, 4, Thread);
            // Three cups to a side
            foreach (int x in new[] { 6, 13, 20, 64, 71, 78 })
            {
                c.Rect(x, 10, 5, 5, Gold.Dark);
                c.Rect(x + 1, 11, 3, 3, Walnut.Deep);
                c.HLine(x + 1, 10, 3, Gold.Light);
            }
        });
        var front = kit.Face("palace.register.front", w, h, c =>
        {
            Pix.Raised(c, 0, 0, w, h, Walnut);
            for (int i = 0; i < 4; i++) Pix.Sunken(c, 4 + i * 21, 4, 17, h - 8, Walnut);
            for (int i = 0; i < 4; i++) Star(c, 12 + i * 21, h / 2, 4, Gold.Base);
        });
        var side = kit.Face("palace.register.side", d, h, c => Pix.Raised(c, 0, 0, d, h, Tone.Of(Walnut.Dark)));
        kit.Box(4, 4 + w, 4, 4 + d, 0, h, top, front, side, side);
        kit.Sprite(kit.Face("palace.register.quill", 12, 18, c =>
        {
            c.Rect(1, 13, 5, 4, Iron.Base);
            c.HLine(1, 13, 5, Iron.Light);
            c.Line(4, 13, 9, 3, Rgb(222, 216, 206));
            c.Line(5, 13, 10, 3, Rgb(222, 216, 206));
            c.Line(6, 11, 10, 5, Rgb(176, 172, 176));
            Pix.Outline(c, 0.45f);
        }), 66, 12, h);
    }

    /// <summary>The old kings' crown on a cushion under glass: grey steel cast from a gun, a cross and pearls.</summary>
    internal static void PaintCrown(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        // The cushion
        c.FlatEllipse(12, h - 5, 9, 4, Crimson.Dark);
        c.FlatEllipse(12, h - 6, 8, 3, Crimson.Base);
        // The crown
        var steel = Tone.Of(140, 146, 160);
        c.Rect(6, 17, 12, 5, steel.Base);
        c.HLine(6, 17, 12, steel.Light);
        c.HLine(6, 21, 12, steel.Dark);
        c.FlatPoly(steel.Base, 5, 17, 4, 10, 8, 14, 9, 9, 12, 13, 15, 9, 16, 14, 20, 10, 19, 17);
        c.Line(4, 10, 5, 17, steel.Light);
        c.Line(9, 9, 8, 15, steel.Light);
        c.Line(15, 9, 16, 15, steel.Dark);
        foreach (var (x, y) in new[] { (3, 8), (8, 7), (14, 7), (19, 8) }) c.Rect(x, y, 2, 2, Rgb(222, 214, 198));
        c.Rect(8, 18, 2, 2, Thread);
        c.Rect(14, 18, 2, 2, Thread);
        c.Rect(11, 3, 2, 9, Gold.Base);
        c.Rect(9, 5, 6, 2, Gold.Base);
        // The glass: its edges and a gleam, nothing between
        foreach (int x in new[] { 0, w - 1 }) c.VLine(x, 0, h, Gold.Dark);
        c.HLine(0, 0, w, Gold.Base);
        c.HLine(0, h - 1, w, Gold.Dark);
        c.Line(3, 26, 6, 23, Rgb(176, 196, 204));
        c.Line(19, 4, 21, 2, Rgb(176, 196, 204));
    }
}
