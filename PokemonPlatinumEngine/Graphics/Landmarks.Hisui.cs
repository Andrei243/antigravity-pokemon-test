using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands in Hisui's base camps (plan 23 · Z18; style guide, "Props", "Camp tent" and "Campfire"): the Galaxy Team's
/// tents of pale canvas and the fire the camp keeper rests the team by. Our own drawing; no GPU calls.
/// </summary>
internal static partial class Landmarks
{
    /// <summary>The tent's sprite in texels: it stands on two tiles by two.</summary>
    public const int TentWidth = 60, TentHeight = 50;

    private static readonly Color Canvas = Rgb(214, 200, 168), CanvasLight = Rgb(236, 224, 196), CanvasShade = Rgb(164, 148, 118),
        CanvasSeam = Rgb(186, 170, 138), TentDoor = Rgb(58, 46, 40), TentDoorLight = Rgb(92, 74, 60), GalaxyNavy = Rgb(48, 62, 108);

    /// <summary>
    /// A ridge tent seen from its door, 60 by 50: the front's triangle of canvas with its navy hem, the two slopes of the
    /// roof running back behind it (the west lit, the east in shade), the door a dark wedge held open, a pole's tip and a
    /// navy pennant at the apex.
    /// </summary>
    public static void PaintCampTent(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        int cx = w / 2, frontApex = 16, backApex = 5, foot = h - 4;
        float half(int y, int apex) => (y - apex) / (float)(foot - apex) * (w / 2f - 2);
        // The roof running back: the triangle of the far end, shown above and beside the front one
        for (int y = backApex; y < foot - 6; y++)
        {
            float hw = half(y, backApex) * 0.92f;
            for (int x = (int)(cx - hw); x < cx + hw; x++) c.Set(x, y, x < cx ? CanvasLight : CanvasShade);
        }
        // The ridge line running back from the front's apex
        c.Rect(cx - 1, backApex, 2, frontApex - backApex, CanvasSeam);
        // The front: a triangle of canvas, lit to the west, with two seams down it
        for (int y = frontApex; y < foot; y++)
        {
            float hw = half(y, frontApex) + 1;
            for (int x = (int)(cx - hw); x < cx + hw; x++) c.Set(x, y, x < cx - hw / 2 ? CanvasLight : Canvas);
            c.Set((int)(cx - hw * 0.55f), y, CanvasSeam);
            c.Set((int)(cx + hw * 0.55f), y, CanvasSeam);
        }
        // The navy hem along the foot
        for (int y = foot - 4; y < foot - 1; y++)
        {
            float hw = half(y, frontApex) + 1;
            c.Rect((int)(cx - hw), y, (int)(hw * 2), 1, GalaxyNavy);
        }
        // The door: a dark wedge held open, its flaps' edges lighter
        for (int y = frontApex + 10; y < foot; y++)
        {
            int hw = (y - (frontApex + 10)) * 9 / (foot - frontApex - 10) + 1;
            c.Rect(cx - hw, y, hw * 2, 1, TentDoor);
            c.Set(cx - hw - 1, y, TentDoorLight);
            c.Set(cx + hw, y, TentDoorLight);
        }
        // A strip of shade on the ground before it
        c.Rect(cx - 24, foot, 48, 2, CanvasShade);
        // The pole's tip and a pennant of the Galaxy Team's navy
        c.Rect(cx - 1, 0, 2, backApex + 1, DarkWood.Base);
        c.Rect(cx + 1, 1, 6, 3, GalaxyNavy);
        c.Set(cx + 7, 2, GalaxyNavy);
        Pix.Outline(c);
    }

    /// <summary>
    /// A camp's fire, 28 by 30, one of four frames: a ring of grey stones round two crossed logs and a flame that leans
    /// and lifts from frame to frame, its texels marked lit so that it glows after dark.
    /// </summary>
    public static void PaintCampfire(PixelCanvas c, int frame)
    {
        var stone = Tone.Of(150, 146, 142, 186, 182, 176, 104, 100, 106);
        // The logs, crossed
        for (int i = 0; i < 16; i++)
        {
            c.Rect(6 + i, 21 + i / 4, 2, 2, DarkWood.Base);
            c.Rect(20 - i, 21 + i / 4, 2, 2, Wood.Dark);
        }
        // The flame: three tongues, each taller in its turn
        var outer = Rgb(236, 118, 40);
        var mid = Rgb(248, 170, 56);
        var core = Rgb(254, 226, 120);
        int[] heights = { 14, 18, 12, 16 };
        for (int t = 0; t < 3; t++)
        {
            int height = heights[(frame + t) % 4] - t * 2;
            int baseX = 9 + t * 4 + (t == 1 ? 1 : 0);
            for (int y = 0; y < height; y++)
            {
                int hw = Math.Max(1, (height - y) * 3 / height + (t == 1 ? 1 : 0));
                int lean = (frame % 2 == 0 ? 1 : -1) * (y * y) / (height * 4 + 1);
                int x0 = baseX + lean - hw + 2;
                c.Rect(x0, 23 - y, hw * 2, 1, outer);
                if (hw > 1) c.Rect(x0 + 1, 23 - y, hw * 2 - 2, 1, y < height / 2 ? mid : outer);
                if (hw > 2 && y < height / 3) c.Rect(x0 + 2, 23 - y, hw * 2 - 4, 1, core);
            }
        }
        // The ring of stones in front
        foreach (var (x, y) in new[] { (1, 23), (5, 25), (10, 26), (15, 26), (20, 25), (24, 23) })
        {
            c.Rect(x, y, 4, 3, stone.Base);
            c.HLine(x, y, 4, stone.Light);
            c.HLine(x + 2, y + 2, 2, stone.Dark);
        }
        Pix.Outline(c);
        // The flame lights itself after dark (ArtSheet.PublicLight): marked last, so the outline doesn't overwrite it
        for (int y = 0; y < 24; y++)
            for (int x = 0; x < c.Width; x++)
            {
                if (!c.IsOpaque(x, y)) continue;
                var col = c.Get(x, y);
                if (col.R > 220 && col.G > 100) c.SetRaw(x, y, new Color(col.R, col.G, col.B, ArtSheet.PublicLight));
            }
    }
}
