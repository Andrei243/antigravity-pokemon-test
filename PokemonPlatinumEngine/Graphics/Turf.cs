using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Banks of earth under turf (style guide, "Livelier land", "Banks and ledges"): the art of their faces, four tiles long so
/// that it doesn't come round tile by tile, and the line a ledge runs in, which had been a ruled bar. GPU-free and the same
/// every time it is asked.
/// </summary>
internal static class Turf
{
    /// <summary>How many tiles of a face one width of the art covers.</summary>
    public const int FaceTiles = 4;

    private const int W = 32 * FaceTiles;
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static readonly Color Dirt = Rgb(178, 138, 90), DirtLight = Rgb(204, 166, 116), Strata = Rgb(146, 108, 72), Dark = Rgb(116, 84, 60);

    /// <summary>How many rows the grass hangs down at a column of the art: blades two texels wide, some of them long.</summary>
    internal static int Hang(int x)
    {
        float r = Rand((x % W + W) % W / 2, 0, 1501);
        return r < 0.3f ? 3 : r < 0.62f ? 4 : r < 0.86f ? 5 : 6;
    }

    // The turf along the top of a face: a bright edge, and blades that hang in shade at their tips
    private static void Lip(PixelCanvas c, SeasonPalette season)
    {
        for (int x = 0; x < W; x++)
        {
            int hang = Hang(x);
            c.SetRaw(x, 0, season.Tufts[3]);
            for (int y = 1; y < hang; y++) c.SetRaw(x, y, season.GrassLight);
            c.SetRaw(x, hang, season.Tufts[0]);
        }
    }

    // A stone in the earth, lit from the upper left, in the shade of the earth over its foot
    private static void Stone(PixelCanvas c, int cx, int cy, int rx, int ry, Color shade, Color DirtLight)
    {
        for (int y = -ry; y <= ry; y++)
            for (int x = -rx; x <= rx; x++)
            {
                float d = x * x / (rx + 0.4f) / (rx + 0.4f) + y * y / (ry + 0.4f) / (ry + 0.4f);
                if (d <= 1f) c.SetRaw(((cx + x) % W + W) % W, cy + y, y == ry || x == rx && y >= 0 ? shade : DirtLight);
            }
    }

    /// <summary>
    /// The face of an earth bank: 128 by <see cref="NatureArt.FaceCap"/> + <see cref="NatureArt.FaceBody"/>. Turf that hangs in
    /// blades, a few roots under it, then earth in broken strata with stones in it.
    /// </summary>
    public static PixelCanvas BankFace(SeasonPalette season, Land? land = null)
    {
        var (Dirt, DirtLight, Strata, _) = land?.Earth ?? (Turf.Dirt, Turf.DirtLight, Turf.Strata, Turf.Dark);
        const int cap = NatureArt.FaceCap, h = cap + NatureArt.FaceBody;
        var c = new PixelCanvas(W, h);
        for (int x = 0; x < W; x++)
            for (int y = 0; y < h; y++)
            {
                // Each strata line runs in lengths of its own; the pattern comes round with the body
                int course = y / 6 % 8, piece = (x + course * 11) / 8 % (W / 8);
                c.SetRaw(x, y, y % 6 == 3 && Rand(piece, course, 1502) < 0.52f ? Strata : Dirt);
            }
        // Roots, down from the turf: never past the cap, which is drawn once
        for (int k = 0; k < 9; k++)
        {
            int x = (int)(Rand(k, 1, 1503) * W), length = 7 + (int)(Rand(k, 2, 1503) * 7f);
            for (int y = 3; y < length + 2 && y < cap; y++)
            {
                if (y % 3 == 0) x += Rand(k, y, 1504) < 0.5f ? -1 : 1;
                for (int thick = 0; thick < (y < 8 ? 2 : 1); thick++) c.SetRaw(((x + thick) % W + W) % W, y, Strata);
            }
        }
        for (int k = 0; k < 22; k++)
        {
            int rx = 2 + (int)(Rand(k, 3, 1505) * 2.99f), ry = 1 + (int)(Rand(k, 4, 1505) * 1.99f);
            Stone(c, (int)(Rand(k, 5, 1505) * W), k < 6 ? 11 : cap + 3 + (int)(Rand(k, 6, 1505) * (NatureArt.FaceBody - 7)), rx, ry, Strata, DirtLight);
        }
        Lip(c, season);
        return c;
    }

    /// <summary>A ledge's face: 128 by 12. The bank's own turf, earth with a few stones, and the dark of its foot, which is uneven.</summary>
    public static PixelCanvas LedgeFace(SeasonPalette season, Land? land = null)
    {
        var (Dirt, DirtLight, _, Dark) = land?.Earth ?? (Turf.Dirt, Turf.DirtLight, Turf.Strata, Turf.Dark);
        const int h = 12;
        var c = new PixelCanvas(W, h);
        for (int x = 0; x < W; x++)
        {
            int foot = Rand(x / 4, 1, 1506) < 0.4f ? 9 : 10;
            for (int y = 0; y < h; y++) c.SetRaw(x, y, y >= foot ? Dark : Dirt);
        }
        for (int k = 0; k < 12; k++) Stone(c, (int)(Rand(k, 7, 1507) * W), 8, 2 + (int)(Rand(k, 8, 1507) * 1.99f), 1, Dark, DirtLight);
        Lip(c, season);
        return c;
    }

    // ------------------------------------------------------------------ the line of a ledge

    /// <summary>A ledge is laid in lengths of four texels, so many to a tile, and this is told of the borders between them.</summary>
    public const int Lengths = 8;

    /// <summary>How far a ledge's front stands off its plain line at a border along the world, in tiles: up to a tenth either way.</summary>
    public static float Wander(int border, int line) => (SoftCanvas.Noise(border * 0.19f, line * 3.7f, 1511) - 0.5f) * 0.2f;

    /// <summary>A ledge's height there, as a share of the plain one.</summary>
    public static float Swell(int border, int line) => 0.84f + 0.34f * SoftCanvas.Noise(border * 0.13f, line * 3.7f, 1512);

    /// <summary>How much of its height a ledge has near an end of its run that lies open: it comes up out of the lawn over three eighths of a tile.</summary>
    public static float Taper(int fromEnd) => fromEnd switch { 0 => 0f, 1 => 0.52f, 2 => 0.84f, _ => 1f };
}
