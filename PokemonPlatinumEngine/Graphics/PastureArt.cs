using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the pasture's hidden jobs show (plan 35 · BN6; style guide, "The pasture"): the nursery's basket of Eggs by the
/// shed and the cart before the cave's mouth. Cards a tile across with the one-texel outline every card has, our own
/// drawing, no GPU calls.
/// </summary>
internal static class PastureArt
{
    public const int BasketWidth = 30, BasketHeight = 22, CartWidth = 32, CartHeight = 28;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The nursery's basket: three Eggs in a pale blanket, in a low basket of woven straw.</summary>
    public static void PaintBasket(PixelCanvas c)
    {
        var shell = Rgb(244, 236, 214);
        var spots = new[] { Rgb(126, 184, 118), Rgb(112, 156, 214), Rgb(224, 138, 150) };
        int[] at = { 8, 15, 22 };
        for (int i = 0; i < 3; i++)
        {
            c.Ball(at[i], i == 1 ? 7 : 8, 4.2f, 5.4f, shell, highlight: false);
            c.Rect(at[i] - 2, i == 1 ? 4 : 5, 2, 2, spots[i]);
            c.Rect(at[i] + 1, i == 1 ? 7 : 8, 2, 2, spots[i]);
        }
        // The blanket over the rim, folded in three
        for (int x = 3; x <= 26; x++) c.VLine(x, 10 + (x / 4 % 2), 3, x / 4 % 2 == 0 ? Rgb(226, 206, 226) : Rgb(204, 178, 208));
        // The basket: rows of straw laid over and under
        for (int y = 13; y <= 20; y++)
        {
            int inset = y > 18 ? 2 : y > 16 ? 1 : 0;
            for (int x = 2 + inset; x <= 27 - inset; x++)
                c.Set(x, y, ((x / 3) + (y / 2)) % 2 == 0 ? Rgb(206, 158, 88) : Rgb(170, 120, 62));
        }
        c.HLine(2, 13, 26, Rgb(228, 186, 116));
        Pix.Outline(c);
    }

    /// <summary>The cave's cart: an iron tub on two wheels heaped with rock, a red and a blue shard shining in it.</summary>
    public static void PaintCart(PixelCanvas c)
    {
        // The heap
        c.Ball(11, 9, 7f, 5.5f, Rgb(136, 122, 108), highlight: false);
        c.Ball(20, 8, 7f, 5.5f, Rgb(156, 142, 126), highlight: false);
        c.Ball(16, 5, 4.5f, 3.5f, Rgb(172, 158, 142), highlight: false);
        c.Poly(Rgb(226, 84, 78), 8, 8, 10, 3, 13, 8);
        c.Poly(Rgb(96, 150, 230), 21, 8, 24, 2, 26, 8);
        c.VLine(10, 4, 3, Rgb(250, 176, 168));
        c.VLine(24, 4, 3, Rgb(190, 220, 252));
        // The tub, narrower at its foot, banded and riveted
        for (int y = 10; y <= 21; y++)
        {
            int inset = (y - 10) / 4;
            for (int x = 3 + inset; x <= 28 - inset; x++) c.Set(x, y, x > 25 - inset ? Rgb(84, 90, 104) : Rgb(112, 120, 136));
        }
        c.Rect(2, 9, 28, 2, Rgb(158, 166, 182));
        c.HLine(4, 15, 24, Rgb(84, 90, 104));
        for (int x = 6; x <= 26; x += 5) c.Set(x, 13, Rgb(186, 194, 208));
        // The wheels
        foreach (int x in new[] { 9, 22 })
        {
            c.Disc(x, 23, 3.6f, Rgb(58, 60, 72));
            c.Disc(x, 23, 1.5f, Rgb(168, 174, 188));
        }
        Pix.Outline(c);
    }
}
