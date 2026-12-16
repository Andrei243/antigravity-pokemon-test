using System;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Jubilife Village's life (plan 23 · Z17, life; style guide, "Props", "Hisui's village"): the market's stalls, the well,
/// hay, the dyer's rack, washing on a line, firewood, the bell post, the smith's forge, the village's lanterns and the
/// smoke over its chimneys. A village of ours in a past age: wood, straw, stone and cloth, never iron lamps. Our own
/// drawing; no GPU calls.
/// </summary>
internal static partial class Landmarks
{
    /// <summary>How far under the top of a street lamp's card a village lantern's paper is lit, in texels (where its halo goes).</summary>
    public const int LanternGlowDepth = 22;

    /// <summary>The sprites' sizes in texels (32 to the tile).</summary>
    public const int StallWidth = 62, StallHeight = 54, WellWidth = 30, WellHeight = 40, HayWidth = 30, HayHeight = 26,
        RackWidth = 62, RackHeight = 40, FirewoodWidth = 30, FirewoodHeight = 24, BellWidth = 24, BellHeight = 62,
        ForgeWidth = 32, ForgeHeight = 46, SmokeWidth = 18, SmokeHeight = 34, LanternWidth = 22;

    private static readonly Tone Thatch = Tone.Of(222, 190, 104, 242, 216, 134, 176, 142, 70);
    private static readonly Tone Weathered = Tone.Of(150, 116, 82, 182, 146, 104, 108, 80, 58);
    private static readonly Tone FieldStone = Tone.Of(150, 146, 142, 186, 182, 176, 104, 100, 106);
    private static readonly Color Paper = Rgb(244, 226, 176), PaperShade = Rgb(220, 186, 120), Rope = Rgb(196, 170, 112);

    /// <summary>The colours a stall's awning takes, chosen by its tile: madder red, woad blue and ochre, each striped with cream.</summary>
    private static readonly Color[] Awnings = { Rgb(184, 72, 58), Rgb(64, 92, 150), Rgb(204, 150, 58) };

    /// <summary>The colours of the dyer's cloth: woad, madder, weld yellow and a green of both.</summary>
    private static readonly Color[] Dyes = { Rgb(62, 96, 168), Rgb(186, 66, 56), Rgb(226, 190, 70), Rgb(84, 140, 92) };

    /// <summary>Builds the village's props (false for any other type); the kit's origin is the north-west corner of their tiles.</summary>
    internal static bool AddVillage(KitBuilder kit, Prop prop, int w, int d)
    {
        switch (prop.Type)
        {
            case PropType.MarketStall:
            {
                int look = Math.Abs(prop.X * 7 + prop.Y * 13) % Awnings.Length;
                kit.Sprite(kit.Face($"hisui.stall.{look}", StallWidth, StallHeight, c => PaintStall(c, look)), w / 2f, d / 2f + 10);
                return true;
            }
            case PropType.VillageWell:
                kit.Sprite(kit.Face("hisui.well", WellWidth, WellHeight, PaintWell), w / 2f, d / 2f + 8);
                return true;
            case PropType.HayStack:
                kit.Sprite(kit.Face("hisui.hay", HayWidth, HayHeight, PaintHay), w / 2f, d / 2f + 8);
                return true;
            case PropType.DryingRack:
                kit.Sprite(kit.Face("hisui.rack", RackWidth, RackHeight, PaintDryingRack), w / 2f, d / 2f + 6);
                return true;
            case PropType.LaundryLine:
            {
                int width = Math.Max(1, prop.Width) * 32 - 2;
                kit.Sprite(kit.Face($"hisui.washing.{width}", width, 40, c => PaintWashing(c, prop.X + prop.Y)), w / 2f, d / 2f + 4);
                return true;
            }
            case PropType.Firewood:
                kit.Sprite(kit.Face("hisui.firewood", FirewoodWidth, FirewoodHeight, PaintFirewood), w / 2f, d / 2f + 8);
                return true;
            case PropType.BellPost:
                kit.Sprite(kit.Face("hisui.bell", BellWidth, BellHeight, PaintBellPost), w / 2f, d / 2f + 8);
                return true;
            case PropType.Forge:
                kit.Sprite(kit.Frames("hisui.forge", ForgeWidth, ForgeHeight, MovingFrames, 6f, PaintForge), w / 2f, d / 2f + 8);
                return true;
        }
        return false;
    }

    /// <summary>
    /// A market stall, 62 by 54, one of three looks: four poles under an awning striped in its colour and cream with a
    /// scalloped hem, a counter of planks with baskets of produce and pots on it, its front boards in the weathered wood.
    /// </summary>
    public static void PaintStall(PixelCanvas c, int look)
    {
        var stripe = Awnings[look % Awnings.Length];
        var cream = Rgb(238, 226, 196);
        var stripeShade = PixelCanvas.Shadow(stripe, 0.25f);
        var creamShade = Rgb(206, 192, 160);
        // The poles, back two shorter and darker
        foreach (int x in new[] { 6, 54 })
            c.Rect(x, 10, 2, 40, DarkWood.Dark);
        foreach (int x in new[] { 2, 58 })
            c.Rect(x, 14, 3, 40, DarkWood.Base);
        // The counter: a top of planks and a front of boards
        c.Rect(3, 32, 56, 4, Weathered.Light);
        c.Rect(3, 36, 56, 14, Weathered.Base);
        for (int x = 3; x < 59; x += 8) c.VLine(x, 36, 14, Weathered.Dark);
        c.Rect(3, 49, 56, 1, Weathered.Dark);
        // The wares by look: apples and greens; pots and jars; sacks of grain and a basket of berries
        switch (look)
        {
            case 0:
                Basket(c, 6, 26, Rgb(206, 58, 48), Rgb(236, 110, 90));
                Basket(c, 22, 26, Rgb(104, 164, 70), Rgb(150, 204, 96));
                Basket(c, 38, 26, Rgb(232, 156, 52), Rgb(250, 196, 96));
                break;
            case 1:
                Pot(c, 7, 22, 10, Rgb(150, 92, 64));
                Pot(c, 20, 25, 8, Rgb(92, 112, 150));
                Pot(c, 31, 21, 11, Rgb(178, 120, 80));
                Pot(c, 45, 24, 9, Rgb(120, 96, 80));
                break;
            default:
                Sack(c, 6, 21, Thatch);
                Sack(c, 19, 22, Thatch);
                Basket(c, 34, 26, Rgb(124, 58, 120), Rgb(170, 96, 166));
                Basket(c, 47, 26, Rgb(206, 58, 48), Rgb(236, 110, 90));
                break;
        }
        // The awning: a sloped roof of stripes, darker at its back, with a scalloped hem
        for (int y = 2; y < 14; y++)
        {
            int inset = (14 - y) / 3;
            for (int x = inset; x < c.Width - inset; x++)
            {
                bool band = (x / 8) % 2 == 0;
                var col = band ? stripe : cream;
                if (y < 5) col = band ? stripeShade : creamShade;
                c.Set(x, y, col);
            }
        }
        for (int x = 0; x < c.Width; x++)
        {
            bool band = (x / 8) % 2 == 0;
            int dip = x % 8 is >= 2 and <= 5 ? 2 : 1;
            c.Rect(x, 14, 1, dip, band ? stripeShade : creamShade);
        }
        c.HLine(1, 2, c.Width - 2, PixelCanvas.Shadow(stripe, 0.4f));
        Pix.Outline(c);
    }

    private static void Basket(PixelCanvas c, int x, int y, Color fruit, Color fruitLight)
    {
        c.Rect(x, y + 2, 12, 5, Thatch.Base);
        c.HLine(x, y + 2, 12, Thatch.Light);
        c.HLine(x + 1, y + 6, 10, Thatch.Dark);
        for (int i = 0; i < 3; i++)
        {
            Pix.Disc(c, x + 1 + i * 4, y - 1, 4, fruit);
            c.Set(x + 2 + i * 4, y, fruitLight);
        }
    }

    private static void Pot(PixelCanvas c, int x, int y, int size, Color clay)
    {
        int bottom = 32;
        Pix.Disc(c, x, y + 2, size, clay);
        c.Rect(x + 1, y + size / 2 + 2, size - 2, bottom - (y + size / 2 + 2), clay);
        c.Rect(x + size / 4, y, size / 2, 3, PixelCanvas.Shadow(clay, 0.2f));
        c.VLine(x + 2, y + 4, bottom - y - 5, PixelCanvas.Mix(clay, Rgb(255, 255, 255), 0.25f));
    }

    private static void Sack(PixelCanvas c, int x, int y, Tone t)
    {
        c.Rect(x + 1, y + 2, 10, 9, t.Base);
        c.Rect(x + 3, y, 6, 2, t.Dark);
        c.VLine(x + 2, y + 3, 7, t.Light);
        c.HLine(x + 1, y + 10, 10, t.Dark);
    }

    /// <summary>A stone well, 30 by 40: a round lip of field stone, two posts under a little roof of planks and a bucket on its rope.</summary>
    public static void PaintWell(PixelCanvas c)
    {
        // The posts and the windlass bar
        c.Rect(4, 8, 3, 22, DarkWood.Base);
        c.Rect(23, 8, 3, 22, DarkWood.Base);
        c.Rect(6, 14, 18, 2, Weathered.Dark);
        // The rope and its bucket
        c.VLine(15, 16, 8, Rope);
        c.Rect(12, 22, 7, 5, Weathered.Base);
        c.HLine(12, 22, 7, Weathered.Light);
        // The roof: a gable of planks
        for (int y = 0; y < 9; y++)
        {
            int hw = 4 + y * 11 / 8;
            c.Rect(15 - hw, y, hw * 2, 1, y < 3 ? DarkWood.Light : DarkWood.Base);
        }
        c.HLine(1, 8, 28, DarkWood.Dark);
        // The lip: a ring of stones seen from the front, with dark water inside its far half
        c.Rect(2, 27, 26, 4, Rgb(40, 52, 70));
        for (int i = 0; i < 6; i++)
        {
            int x = 2 + i * 5;
            var tone = i % 2 == 0 ? FieldStone.Base : FieldStone.Light;
            c.Rect(x, 30, 5, 8, tone);
            c.HLine(x, 30, 5, FieldStone.Light);
            c.VLine(x + 4, 31, 7, FieldStone.Dark);
        }
        c.HLine(2, 37, 26, FieldStone.Dark);
        Pix.Outline(c);
    }

    /// <summary>A stack of hay, 30 by 26: a rounded heap of straw lit from the west, with loose stalks and a darker foot.</summary>
    public static void PaintHay(PixelCanvas c)
    {
        for (int y = 3; y < 24; y++)
        {
            float t = (y - 3) / 21f;
            int hw = (int)(14 * MathF.Sqrt(Math.Min(1f, t * 1.6f)));
            for (int x = 15 - hw; x < 15 + hw; x++)
            {
                var col = x < 12 - y / 6 ? Thatch.Light : x > 19 ? Thatch.Dark : Thatch.Base;
                if (y > 20) col = Thatch.Dark;
                c.Set(x, y, col);
            }
        }
        // Stalks: short strokes across the heap, and a few sticking out of the top
        foreach (var (x, y) in new[] { (8, 10), (14, 8), (19, 12), (10, 16), (17, 17), (22, 18), (6, 19) })
            c.HLine(x, y, 3, Thatch.Dark);
        c.VLine(13, 1, 3, Thatch.Light);
        c.VLine(17, 2, 2, Thatch.Base);
        Pix.Outline(c);
    }

    /// <summary>A dyer's drying rack, 62 by 40: two crossed frames joined by poles, and lengths of cloth in four dyes hung over them.</summary>
    public static void PaintDryingRack(PixelCanvas c)
    {
        // The frames: crossed legs at either end
        for (int i = 0; i < 30; i++)
        {
            c.Rect(2 + i / 4, 8 + i, 2, 1, DarkWood.Base);
            c.Rect(10 - i / 4, 8 + i, 2, 1, DarkWood.Dark);
            c.Rect(50 + i / 4, 8 + i, 2, 1, DarkWood.Base);
            c.Rect(58 - i / 4, 8 + i, 2, 1, DarkWood.Dark);
        }
        // The pole along the top
        c.Rect(3, 7, 56, 2, Weathered.Light);
        // The cloths: hung over the pole, each a different dye, the far side a step darker
        for (int i = 0; i < 4; i++)
        {
            var dye = Dyes[i];
            int x = 11 + i * 10, length = 18 + (i % 2) * 6;
            c.Rect(x, 9, 8, length, dye);
            c.VLine(x, 9, length, PixelCanvas.Mix(dye, Rgb(255, 255, 255), 0.25f));
            c.VLine(x + 7, 9, length, PixelCanvas.Shadow(dye, 0.25f));
            c.HLine(x, 9 + length, 8, PixelCanvas.Shadow(dye, 0.35f));
        }
        Pix.Outline(c);
    }

    /// <summary>A line of washing as wide as its tiles, 40 tall: a post at each end, a sagging line and shirts and cloths pegged on it.</summary>
    public static void PaintWashing(PixelCanvas c, int seed)
    {
        int w = c.Width;
        c.Rect(1, 6, 2, 34, DarkWood.Base);
        c.Rect(w - 3, 6, 2, 34, DarkWood.Base);
        // The line: a sag deepest in the middle
        for (int x = 3; x < w - 3; x++)
        {
            float t = (x - 3f) / (w - 6f);
            int sag = (int)MathF.Round(4f * (1f - (2f * t - 1f) * (2f * t - 1f)));
            c.Set(x, 8 + sag, Rope);
        }
        var cloths = new[] { Rgb(238, 232, 214), Dyes[0], Rgb(214, 196, 156), Dyes[1], Rgb(238, 232, 214), Dyes[2] };
        int n = 0;
        for (int x = 7; x + 9 < w - 4; x += 13, n++)
        {
            float t = (x + 4 - 3f) / (w - 6f);
            int top = 9 + (int)MathF.Round(4f * (1f - (2f * t - 1f) * (2f * t - 1f)));
            var col = cloths[(n + seed) % cloths.Length];
            bool shirt = (n + seed) % 2 == 0;
            if (shirt)
            {
                // A shirt: shoulders with short sleeves and a body
                c.Rect(x - 2, top, 14, 4, col);
                c.Rect(x, top + 4, 10, 10, col);
                c.VLine(x + 5, top + 1, 12, PixelCanvas.Shadow(col, 0.15f));
            }
            else
            {
                c.Rect(x, top, 10, 14, col);
                c.HLine(x, top + 13, 10, PixelCanvas.Shadow(col, 0.3f));
            }
            c.VLine(x + 9, top + 1, 12, PixelCanvas.Shadow(col, 0.2f));
        }
        Pix.Outline(c);
    }

    /// <summary>A stack of firewood, 30 by 24: split logs laid end on in three rows, their ends pale with rings, on two rails.</summary>
    public static void PaintFirewood(PixelCanvas c)
    {
        var cut = Rgb(214, 176, 124);
        var ring = Rgb(170, 128, 84);
        int[] rows = { 4, 9, 14 };
        for (int r = 0; r < 3; r++)
        {
            int count = r == 0 ? 3 : r == 1 ? 4 : 5;
            int start = 15 - count * 5 / 2 - 1;
            for (int i = 0; i < count; i++)
            {
                int x = start + i * 5 + (r == 1 ? 1 : 0);
                int y = rows[2 - r];
                Pix.Disc(c, x, y, 6, Wood.Dark);
                Pix.Disc(c, x + 1, y + 1, 4, cut);
                c.Rect(x + 2, y + 2, 2, 2, ring);
            }
        }
        c.Rect(3, 20, 24, 2, DarkWood.Base);
        c.Rect(3, 22, 2, 2, DarkWood.Dark);
        c.Rect(25, 22, 2, 2, DarkWood.Dark);
        Pix.Outline(c);
    }

    /// <summary>The village's bell post, 24 by 62: a squared timber on a stone foot, a little gable roof and a bronze bell hung under it with its rope.</summary>
    public static void PaintBellPost(PixelCanvas c)
    {
        var bronze = Tone.Of(176, 136, 70, 214, 178, 102, 126, 92, 50);
        // The post and its foot
        c.Rect(10, 8, 4, 50, DarkWood.Base);
        c.VLine(10, 8, 50, DarkWood.Light);
        c.Rect(7, 56, 10, 6, FieldStone.Base);
        c.HLine(7, 56, 10, FieldStone.Light);
        // The arm and the bell
        c.Rect(4, 12, 16, 2, DarkWood.Dark);
        for (int y = 0; y < 10; y++)
        {
            int hw = 2 + y * 4 / 9;
            c.Rect(6 - hw + 2, 14 + y, hw * 2, 1, y < 2 ? bronze.Light : bronze.Base);
        }
        c.HLine(2, 24, 10, bronze.Dark);
        c.Set(6, 25, bronze.Dark);
        // The rope down the post
        c.VLine(15, 14, 22, Rope);
        // The roof
        for (int y = 0; y < 8; y++)
        {
            int hw = 3 + y * 9 / 7;
            c.Rect(12 - hw, y + 3, hw * 2, 1, y < 3 ? Thatch.Light : Thatch.Base);
        }
        c.HLine(1, 11, 22, Thatch.Dark);
        Pix.Outline(c);
    }

    /// <summary>
    /// The smith's forge, 32 by 46, one of four frames: a hearth of field stone under a hood of clay whose stack rises
    /// above it, the fire in its mouth lifting and dimming from frame to frame (its texels marked lit, so it glows after
    /// dark) and an anvil on a stump beside it.
    /// </summary>
    public static void PaintForge(PixelCanvas c, int frame)
    {
        var clay = Tone.Of(176, 126, 92, 204, 156, 116, 128, 88, 64);
        // The stack and the hood
        c.Rect(9, 0, 10, 14, clay.Base);
        c.VLine(9, 0, 14, clay.Light);
        c.VLine(18, 0, 14, clay.Dark);
        for (int y = 14; y < 22; y++)
        {
            int hw = 5 + (y - 14);
            c.Rect(14 - hw, y, hw * 2, 1, y < 16 ? clay.Light : clay.Base);
        }
        // The hearth
        c.Rect(2, 22, 24, 22, FieldStone.Base);
        for (int y = 24; y < 44; y += 5)
            for (int x = 2 + (y / 5 % 2) * 3; x < 26; x += 6) c.VLine(x, y, 4, FieldStone.Dark);
        c.HLine(2, 22, 24, FieldStone.Light);
        // The mouth and its fire
        c.Rect(7, 28, 14, 10, Rgb(40, 28, 26));
        int[] heights = { 6, 8, 5, 7 };
        var outer = Rgb(236, 118, 40);
        var mid = Rgb(248, 170, 56);
        var core = Rgb(254, 226, 120);
        for (int t = 0; t < 3; t++)
        {
            int h = heights[(frame + t) % 4];
            int x = 9 + t * 4;
            c.Rect(x, 38 - h, 3, h, outer);
            c.Rect(x + 1, 38 - h + 1, 1, h - 1, t == 1 ? core : mid);
        }
        c.Rect(8, 36, 12, 2, core);
        // The anvil on its stump
        c.Rect(24, 34, 6, 10, Wood.Dark);
        c.Rect(22, 30, 10, 3, Iron.Base);
        c.HLine(22, 30, 10, Iron.Light);
        c.Rect(25, 33, 4, 1, Iron.Dark);
        Pix.Outline(c);
        // The fire lights itself after dark, marked after the outline
        for (int y = 26; y < 40; y++)
            for (int x = 7; x < 21; x++)
            {
                if (!c.IsOpaque(x, y)) continue;
                var col = c.Get(x, y);
                if (col.R > 220 && col.G > 100) c.SetRaw(x, y, new Color(col.R, col.G, col.B, ArtSheet.PublicLight));
            }
    }

    /// <summary>
    /// Smoke over a chimney, 18 by 34, one of four frames: three puffs in pale greys rising from its foot, each a step
    /// higher and wider from frame to frame and the topmost thinning out, so the column climbs in whole texels.
    /// </summary>
    public static void PaintChimneySmoke(PixelCanvas c, int frame)
    {
        var pale = Rgb(214, 212, 210);
        var grey = Rgb(178, 176, 178);
        for (int p = 0; p < 4; p++)
        {
            int step = p * 4 + frame;
            int y = 30 - step * 2;
            if (y < 2) continue;
            int size = 4 + step / 3;
            int x = 9 - size / 2 + (step % 4 == 3 ? 1 : 0) + step / 6;
            Pix.Disc(c, x, y - size, size, grey);
            Pix.Disc(c, x, y - size, size - 2, pale);
        }
    }

    /// <summary>
    /// A village lantern in Hisui, 22 wide and as tall as a street lamp: a squared post, a crossarm and a box lantern of
    /// paper hung from it, whose paper is marked lit so it glows after dark (the field's lamplight lies under it).
    /// </summary>
    public static void PaintVillageLantern(PixelCanvas c)
    {
        int h = c.Height;
        c.Rect(1, 6, 3, h - 6, DarkWood.Base);
        c.VLine(1, 6, h - 6, DarkWood.Light);
        c.Rect(0, h - 4, 6, 4, FieldStone.Base);
        // The crossarm reaching east, and the lantern under its end, in the card's middle where the lamplight's halo is
        c.Rect(1, 8, 15, 2, DarkWood.Dark);
        c.VLine(11, 10, 3, DarkWood.Dark);
        c.Rect(7, 13, 9, 3, DarkWood.Base);
        c.Rect(8, 16, 7, 12, Paper);
        c.VLine(14, 16, 12, PaperShade);
        c.HLine(8, 21, 7, PaperShade);
        c.Rect(7, 28, 9, 2, DarkWood.Base);
        Pix.Outline(c);
        Pix.Lit(c, 8, 16, 6, 12, ArtSheet.PublicLight);
    }
}
