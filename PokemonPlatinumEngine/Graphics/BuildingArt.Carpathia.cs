using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Carpathia's building art (plan 46 · CP17; style guide, "Buildings": the materials, the roofs and the towns' rows):
/// the plateau's painted plaster, the castle's render with its stone showing, the north's dark logs, the painted
/// monastery's fresco, the capital's ornate stucco and the delta's whitewash over its blue dado; the roofs of wooden
/// shingles and of reed thatch; the plateau's roofs' eyes and the wooden church's open belfry. All our own, after
/// Romania's vernacular building; the kit's rules hold: flat shades, one-texel bevels, nothing per texel at random.
/// </summary>
internal static partial class BuildingArt
{
    /// <summary>The roof "colour" of wooden shingles: <see cref="RoofTiles"/> gives the shingle sheet for it.</summary>
    public static readonly Color ShingleRoof = Rgb(104, 90, 80);

    /// <summary>The roof "colour" of reed thatch: <see cref="RoofTiles"/> gives the thatch sheet for it.</summary>
    public static readonly Color ReedRoof = Rgb(180, 158, 108);

    /// <summary>The castle village's brown-red tiles, the castle's and its keep's too.</summary>
    public static readonly Color CastleRoof = Rgb(150, 66, 50);

    /// <summary>The plateau's five pastels, a house's chosen by where it stands.</summary>
    private static readonly Color[] PaintedTints =
    {
        Rgb(226, 190, 118), Rgb(228, 168, 156), Rgb(182, 200, 154), Rgb(170, 196, 216), Rgb(236, 218, 150)
    };

    /// <summary>The pastel a house of the plateau is painted, by where it stands (its footprint's corner).</summary>
    public static Color PaintedTint(int x, int y) => PaintedTints[((x * 7 + y * 13) % 5 + 5) % 5];

    private static readonly Tone Render = Tone.Of(236, 232, 222, 248, 246, 240, 198, 194, 196);
    private static readonly Tone RenderStone = Tone.Of(168, 160, 152, 192, 184, 176, 118, 112, 110);
    private static readonly Tone DarkLog = Tone.Of(96, 74, 60, 124, 98, 78, 64, 48, 42);
    private static readonly Tone FrescoBlue = Tone.Of(46, 78, 150, 70, 104, 176, 30, 52, 110);
    private static readonly Tone FrescoOchre = Tone.Of(202, 160, 72, 226, 190, 110, 150, 112, 48);
    private static readonly Color FrescoFace = Rgb(232, 196, 160);
    private static readonly Tone[] FrescoRobes =
    {
        Tone.Of(176, 58, 52, 206, 90, 76, 126, 40, 44), Tone.Of(70, 124, 88, 98, 154, 110, 46, 88, 66), Tone.Of(202, 160, 72, 226, 190, 110, 150, 112, 48)
    };
    private static readonly Tone Ornate = Tone.Of(232, 220, 194, 246, 238, 220, 190, 176, 156);
    private static readonly Tone Whitewash = Tone.Of(246, 246, 242, 255, 255, 252, 206, 212, 224);
    private static readonly Tone DadoBlue = Tone.Of(64, 118, 196, 92, 146, 220, 44, 86, 156);
    private static readonly Color StringCourse = Rgb(246, 242, 232), StringShade = Rgb(222, 214, 202);

    /// <summary>
    /// One of Carpathia's walls, <paramref name="h"/> rows tall, rows counted up from its foot so courses and registers meet
    /// at the corners; <paramref name="tint"/> is a painted wall's colour (its place's pastel when none is given).
    /// </summary>
    private static void CarpathianWall(PixelCanvas c, WallKind kind, int x, int y, int w, int h, int seed, Color? tint)
    {
        switch (kind)
        {
            case WallKind.Painted:
            {
                var t = Tone.Of(tint ?? PaintedTints[((seed % 5) + 5) % 5]);
                c.Rect(x, y, w, h, t.Base);
                TrowelMarks(c, x, y, w, h, seed, t);
                // A white string course two rows tall over the ground storey and over every storey above it
                for (int up = 36; up + 1 < h; up += UpperStorey)
                {
                    c.HLine(x, y + h - 1 - up, w, StringShade);
                    c.HLine(x, y + h - 2 - up, w, StringCourse);
                }
                break;
            }
            case WallKind.Render:
                c.Rect(x, y, w, h, Render.Base);
                TrowelMarks(c, x, y, w, h, seed, Render);
                FallenRender(c, x, y, w, h, seed);
                break;
            case WallKind.DarkLog:
                for (int py = 0; py < h; py++)
                {
                    int up = h - 1 - py, row = up / 8, r = up % 8;
                    for (int px = 0; px < w; px++)
                    {
                        int j = (px + (row * 17 + seed * 7) % 40) % 40;
                        c.SetRaw(x + px, y + py, r <= 1 ? DarkLog.Dark : r == 7 ? DarkLog.Light : j == 0 ? DarkLog.Dark : j == 1 ? DarkLog.Light : DarkLog.Base);
                    }
                }
                break;
            case WallKind.Fresco:
                for (int py = 0; py < h; py++)
                    for (int px = 0; px < w; px++)
                        c.SetRaw(x + px, y + py, FrescoTexel(px, h - 1 - py));
                break;
            case WallKind.Ornate:
                for (int py = 0; py < h; py++)
                {
                    int up = h - 1 - py;
                    for (int px = 0; px < w; px++)
                    {
                        int col = (px + Inset) % (2 * Bay);
                        var at = col == 0 ? Ornate.Light : col == 3 ? Ornate.Dark
                            : up < 48 && up % 8 == 0 ? Ornate.Dark : up < 48 && up % 8 == 1 ? Ornate.Light
                            : Ornate.Base;
                        c.SetRaw(x + px, y + py, at);
                    }
                }
                TrowelMarks(c, x, y, w, Math.Max(0, h - 50), seed, Ornate);
                break;
            case WallKind.Whitewash:
                c.Rect(x, y, w, h, Whitewash.Base);
                TrowelMarks(c, x, y, w, h, seed, Whitewash);
                // The blue dado over the base course, a light line along its top and a white one over that
                for (int up = 0; up < 13 && up < h; up++)
                    c.HLine(x, y + h - 1 - up, w, up <= 10 ? (up == 10 ? DadoBlue.Light : DadoBlue.Base) : Whitewash.Light);
                break;
        }
    }

    /// <summary>
    /// The render fallen away in patches (style guide, "Render"): in one bay in three a patch over the joint between two
    /// bays, its ragged edge in whole texels, the cut stone under it in blocks 12 by 6.
    /// </summary>
    private static void FallenRender(PixelCanvas c, int x, int y, int w, int h, int seed)
    {
        for (int edge = Bay - Inset; edge < w - 8; edge += Bay)
        {
            int bay = (edge + Inset) / Bay;
            if ((bay * 7 + seed * 3) % 3 != 0) continue;
            int half = 9 + (bay + seed) % 3;
            // Low on the wall in one, higher in the next, so the patches don't line up
            int foot = 3 + (bay * 5 + seed) % 3 * 12, top = foot + 14 + (bay + seed * 2) % 6;
            for (int dx = -half; dx <= half; dx++)
            {
                int px = edge + dx;
                if (px < 0 || px >= w) continue;
                // A ragged edge: the patch's top and foot step by whole texels across it
                int lift = Math.Abs(dx) > half - 3 ? 3 : (dx * 5 + seed) % 3 == 0 ? 1 : 0;
                for (int up = foot + lift; up <= top - lift && up < h; up++)
                {
                    int row = up / 6, along = px + (row % 2) * 6;
                    var col = up % 6 == 0 || along % 12 == 0 ? RenderStone.Dark : up % 6 == 5 ? RenderStone.Light : RenderStone.Base;
                    c.SetRaw(x + px, y + h - 1 - up, col);
                }
            }
        }
    }

    /// <summary>
    /// One texel of the fresco (style guide, "Fresco"): registers 32 rows tall parted by an ochre band, in each a row of
    /// painted figures 16 texels apart under their arches, out of step by half a figure from one register to the next.
    /// </summary>
    private static Color FrescoTexel(int x, int up)
    {
        int register = up / 32, r = up % 32;
        if (r == 0) return FrescoOchre.Dark;
        if (r == 1) return FrescoOchre.Base;
        int along = x + Inset + (register % 2) * 8, figure = along / 16, col = along % 16;
        // The arch's legs either side of every figure, and its curve over its halo
        if ((col == 0 || col == 15) && r < 22) return FrescoOchre.Base;
        float ax = col - 7.5f, ay = r - 21f;
        if (r >= 21)
        {
            float d = MathF.Sqrt(ax * ax + ay * ay);
            if (d >= 6.4f && d < 8.2f) return FrescoOchre.Base;
        }
        // The halo and the face in it
        float hx = col - 7.5f, hy = r - 17.5f;
        if (r is 17 or 18 && col is 7 or 8) return FrescoFace;
        if (hx * hx + hy * hy <= 9.5f) return FrescoOchre.Light;
        // The robe: shoulders under the halo, then six wide down to its hem, a dark fold down its middle
        var robe = FrescoRobes[(figure + register) % FrescoRobes.Length];
        if (r is 15 or 16 && col is >= 6 and <= 9) return robe.Base;
        if (r >= 3 && r <= 14 && col >= 5 && col <= 10)
            return col == 8 && r <= 12 ? robe.Dark : col == 5 ? robe.Light : robe.Base;
        return r == 2 ? FrescoBlue.Dark : FrescoBlue.Base;
    }

    // ------------------------------------------------------------------ roofs

    /// <summary>
    /// Wooden shingles (style guide, "Wooden shingles"): a 64 by 64 sheet that repeats, shingles 8 by 8 in rows half a
    /// shingle out of step, each lit down its left and dark down its right, its foot in the shadow of the row over it,
    /// one in three weathered grey.
    /// </summary>
    private static PixelCanvas ShingleSheet()
    {
        var brown = Tone.Of(104, 90, 80, 134, 118, 104, 70, 58, 54);
        var grey = Tone.Of(122, 116, 110, 148, 142, 134, 86, 80, 78);
        var shade = Rgb(58, 48, 46);
        var c = new PixelCanvas(64, 64);
        for (int y = 0; y < 64; y++)
            for (int x = 0; x < 64; x++)
            {
                int row = y / 8, r = y % 8;
                int along = (x + row % 2 * 4) % 64, shingle = along / 8, sx = along % 8;
                var t = (shingle * 5 + row * 2) % 3 == 0 ? grey : brown;
                c.SetRaw(x, y, r >= 6 ? (r == 7 ? shade : t.Dark) : sx == 0 ? t.Light : sx == 7 ? t.Dark : t.Base);
            }
        return c;
    }

    /// <summary>
    /// Reed thatch (style guide, "Reed thatch"): a 64 by 64 sheet of upright reeds, each column of texels a shade by a fixed
    /// pattern, in courses 16 rows deep each ending in two rows of shade and a row of cut ends, the courses out of step.
    /// </summary>
    private static PixelCanvas ReedSheet()
    {
        var reed = Tone.Of(180, 158, 108, 208, 190, 140, 140, 120, 82);
        var ends = Rgb(222, 206, 160);
        var c = new PixelCanvas(64, 64);
        for (int y = 0; y < 64; y++)
            for (int x = 0; x < 64; x++)
            {
                int course = y / 16, r = y % 16;
                // Columns two texels wide, their shade by a fixed pattern that changes from course to course
                int strand = (x + course * 32) % 64 / 2, pick = (strand * 7 + course * 3) % 5;
                var col = r == 13 || r == 14 ? reed.Dark : r == 15 ? ends
                    : pick == 0 ? reed.Light : pick == 3 ? reed.Dark : reed.Base;
                c.SetRaw(x, y, col);
            }
        return c;
    }

    // ------------------------------------------------------------------ the roofs' eyes and the belfry

    /// <summary>How wide one of the plateau's roofs' eyes is and how far up its slope it reaches, in texels.</summary>
    public const int EyeWidth = 32, EyeRows = 10;

    /// <summary>
    /// One of the plateau's roofs' eyes (style guide, the Plateau's row): a low hump of the roof's own tiles over a dark
    /// almond slit, on nothing (cut out), the slit's glass glowing faintly in the evening as a home's window does.
    /// </summary>
    public static void PaintRoofEye(PixelCanvas c, Color roof)
    {
        var t = Tone.Of(roof);
        var slit = Rgb(70, 52, 50);
        int w = c.Width, mid2 = w - 1;
        for (int x = 0; x < w; x++)
        {
            float u = (2 * x - mid2) / (float)mid2;
            int lid = (int)MathF.Round(4.6f * u * u);      // nought in the middle, four or five at the ends
            for (int k = 0; k < 3; k++)
                c.SetRaw(x, lid + k, k == 0 ? t.Light : k == 1 ? t.Base : t.Dark);
            // The slit under the lid, narrowing to the ends
            if (MathF.Abs(u) < 0.72f)
            {
                int foot = MathF.Abs(u) < 0.35f ? 7 : 6;
                for (int sy = lid + 3; sy <= foot; sy++) c.SetRaw(x, sy, new Color(slit.R, slit.G, slit.B, ArtSheet.HomeLight));
            }
        }
        // The shadow the hump lays on the tiles under it
        c.HLine(4, EyeRows - 2, w - 8, t.Deep);
    }

    /// <summary>
    /// A tower's clock dial (the plateau's clock tower): a cream face in a dark rim on nothing (cut out), twelve marks
    /// round it and two hands at ten past ten; the face is lit after dark as a public light is.
    /// </summary>
    public static void PaintClock(PixelCanvas c)
    {
        int w = c.Width;
        float mid = (w - 1) / 2f, r = w / 2f;
        var rim = Rgb(86, 58, 44);
        var ink = Rgb(44, 36, 40);
        var face = Rgb(240, 232, 206);
        for (int y = 0; y < w; y++)
            for (int x = 0; x < w; x++)
            {
                float d = MathF.Sqrt((x - mid) * (x - mid) + (y - mid) * (y - mid));
                if (d > r) continue;
                c.SetRaw(x, y, d > r - 3f ? rim : new Color(face.R, face.G, face.B, ArtSheet.PublicLight));
            }
        for (int hour = 0; hour < 12; hour++)
        {
            float a = MathF.Tau * hour / 12f, at = r - 6f;
            c.Rect((int)MathF.Round(mid + MathF.Sin(a) * at - 0.5f), (int)MathF.Round(mid - MathF.Cos(a) * at - 0.5f), 2, 2, ink);
        }
        void Hand(float hour, float length)
        {
            float a = MathF.Tau * hour / 12f;
            for (float k = 0; k <= length; k += 0.5f)
                c.Rect((int)MathF.Round(mid + MathF.Sin(a) * k - 0.5f), (int)MathF.Round(mid - MathF.Cos(a) * k - 0.5f), 2, 2, ink);
        }
        Hand(10f, r * 0.42f);
        Hand(2f, r * 0.62f);
    }

    /// <summary>The wooden church's open belfry (style guide, "The wooden church"): posts of dark log with the dark of the belfry between them, rails above and below.</summary>
    public static void PaintBelfry(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        c.Rect(0, 0, w, h, Rgb(46, 36, 34));
        for (int x = 0; x < w; x += 8) Pix.Raised(c, x, 0, Math.Min(3, w - x), h, DarkLog);
        Pix.Raised(c, 0, 0, w, 3, DarkLog);
        Pix.Raised(c, 0, h - 3, w, 3, DarkLog);
    }
}
