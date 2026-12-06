using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What marks a Wild Zone of the Lumiose era (plan 23 · Z22; style guide, "Props", "Wild Zone post"): a post of dark
/// steel either side of a zone's gate, its lamp of green glass lit after dark. Our own drawing; no GPU calls.
/// </summary>
internal static partial class Landmarks
{
    /// <summary>A Wild Zone post's sprite in texels.</summary>
    public const int ZonePostWidth = 20, ZonePostHeight = 64;

    private static readonly Color ZoneSteel = Rgb(58, 64, 74), ZoneSteelLight = Rgb(92, 100, 112), ZoneSteelDark = Rgb(36, 40, 48),
        ZoneGlass = Rgb(110, 214, 150), ZoneGlassLight = Rgb(196, 246, 210), ZoneStripe = Rgb(232, 196, 64);

    /// <summary>
    /// A Wild Zone post, 20 by 64: a square shaft of dark steel lit from the west, a band of yellow and dark stripes at
    /// eye height that says "keep out" until the gate is open, a lamp box of green glass on top (lit after dark), and a foot.
    /// </summary>
    public static void PaintZonePost(PixelCanvas c)
    {
        // The shaft
        c.Rect(6, 16, 8, 44, ZoneSteel);
        c.Rect(6, 16, 2, 44, ZoneSteelLight);
        c.Rect(12, 16, 2, 44, ZoneSteelDark);
        // The striped band
        for (int y = 30; y < 38; y++)
            for (int x = 6; x < 14; x++) c.Set(x, y, ((x + y) / 2) % 2 == 0 ? ZoneStripe : ZoneSteelDark);
        // The lamp: a cap, glass on three sides, a sill
        c.Rect(4, 3, 12, 2, ZoneSteelDark);
        c.Rect(5, 5, 10, 9, ZoneGlass);
        c.Rect(6, 6, 3, 6, ZoneGlassLight);
        Pix.Lit(c, 5, 5, 10, 9, ArtSheet.PublicLight);
        c.Rect(5, 14, 10, 2, ZoneSteelDark);
        // The foot
        c.Rect(4, 59, 12, 3, ZoneSteelDark);
        c.Rect(4, 59, 12, 1, ZoneSteel);
        Pix.Outline(c);
    }
}
