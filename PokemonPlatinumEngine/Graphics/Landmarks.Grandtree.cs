using System;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What marks a Noble's arena in Hisui (style guide, "Props", "The Grandtree" and "Arena post"): the great tree the
/// Grandtree Arena is named for and the roped posts at its mouth. Our own drawing; no GPU calls.
/// </summary>
internal static partial class Landmarks
{
    /// <summary>The Grandtree's sprite in texels: seven tiles wide, six tall.</summary>
    public const int GrandTreeWidth = 224, GrandTreeHeight = 192;

    /// <summary>An arena post's sprite in texels.</summary>
    public const int ArenaPostWidth = 22, ArenaPostHeight = 60;

    private static readonly Color Straw = Rgb(222, 196, 120), StrawDark = Rgb(168, 138, 78),
        Streamer = Rgb(240, 236, 222), PennantRed = Rgb(190, 74, 56), PennantDark = Rgb(142, 50, 42);

    /// <summary>
    /// The Grandtree, 224 by 192: a trunk three tiles thick flaring into roots, furrowed bark lit from the west, a
    /// plaited straw rope round it with paper streamers, two boughs, and a wide crown of leaf clumps in an old tree's
    /// deeper greens over it all.
    /// </summary>
    public static void PaintGrandTree(PixelCanvas c)
    {
        var bark = Rgb(122, 86, 58);
        var barkLight = Rgb(156, 114, 76);
        var barkDark = Rgb(84, 58, 44);
        var leaf = Rgb(86, 134, 66);
        var leafLight = Rgb(134, 176, 80);
        var leafDeep = Rgb(52, 96, 60);
        int mid = c.Width / 2, foot = c.Height - 3;

        // The trunk: waisted below the boughs, flaring over its last rows into the roots
        int Half(int y) => y < 118 ? 34 : 34 + (y - 118) * (y - 118) / 190;
        for (int y = 66; y <= foot; y++)
        {
            int half = Half(y);
            for (int x = mid - half; x < mid + half; x++)
                c.Set(x, y, x < mid - half / 2 ? barkLight : x > mid + half / 3 ? barkDark : bark);
        }
        // The roots running out over the ground either side, and the hollows between them
        foreach (var (from, to) in new[] { (-52, -84), (50, 86), (-26, -46), (24, 44) })
            for (int i = 0; i <= 24; i++)
            {
                int x = mid + from + (to - from) * i / 24, thick = 12 - i / 3;
                c.Rect(x - thick / 2, foot - thick + 2, thick, thick, from < 0 ? bark : barkDark);
                c.Rect(x - thick / 2, foot - thick + 2, thick, 2, from < 0 ? barkLight : bark);
            }
        // The furrows of its bark
        foreach (var (dx, y0, len) in new[] { (-24, 84, 46), (-12, 116, 60), (0, 74, 38), (9, 130, 52), (19, 92, 44), (-3, 150, 30), (-28, 142, 34), (27, 148, 28) })
            for (int y = y0; y < Math.Min(y0 + len, foot - 4); y++)
            {
                int x = mid + dx + (int)MathF.Round(MathF.Sin(y * 0.14f + dx) * 1.6f);
                c.Rect(x, y, 2, 1, barkDark);
                c.Set(x - 1, y, barkLight);
            }
        // Two boughs going up into the crown
        for (int i = 0; i <= 40; i++)
        {
            c.Rect(mid - 30 - i, 96 - i, 14 - i / 6, 10 - i / 8, bark);
            c.Rect(mid + 18 + i, 100 - i, 14 - i / 6, 10 - i / 8, barkDark);
        }

        // The rope round the trunk, sagging a little, plaited, with its paper streamers
        const int rope = 156;
        int reach = Half(rope) + 2;
        for (int x = mid - reach; x < mid + reach; x++)
        {
            float u = (x - mid) / (float)reach;
            int y = rope + (int)MathF.Round((1 - u * u) * 7);
            for (int r = 0; r < 6; r++) c.Set(x, y + r, (x + r * 2) % 7 < 2 || r == 5 ? StrawDark : Straw);
        }
        foreach (int dx in new[] { -24, -8, 8, 24 })
        {
            float u = dx / (float)reach;
            int y = rope + (int)MathF.Round((1 - u * u) * 7) + 6;
            // A folded strip: three steps, each a little to the side
            c.Rect(mid + dx - 3, y, 5, 6, Streamer);
            c.Rect(mid + dx, y + 6, 5, 6, Streamer);
            c.Rect(mid + dx - 3, y + 12, 5, 6, Streamer);
        }

        void Clump(float cx, float cy, float rx, float ry) => Lump(c, cx, cy, rx, ry, leafLight, leaf, leafDeep);
        Clump(mid, 40, 76, 36);
        Clump(mid - 70, 56, 40, 26);
        Clump(mid + 70, 58, 42, 26);
        Clump(mid - 42, 26, 40, 23);
        Clump(mid + 38, 22, 42, 20);
        Clump(mid - 90, 70, 20, 15);
        Clump(mid + 90, 72, 20, 15);
        Clump(mid - 36, 68, 32, 18);
        Clump(mid + 34, 70, 34, 18);
        Clump(mid, 58, 30, 18);
        Pix.Outline(c);
    }

    /// <summary>A post at an arena's mouth, 22 by 60: a squared timber capped dark, a straw rope wound under its top and a red pennant.</summary>
    public static void PaintArenaPost(PixelCanvas c)
    {
        c.Rect(5, 8, 8, 50, Wood.Base);
        c.Rect(5, 8, 2, 50, Wood.Light);
        c.Rect(11, 8, 2, 50, Wood.Dark);
        c.Rect(4, 4, 10, 4, DarkWood.Base);
        c.Rect(4, 4, 10, 1, DarkWood.Light);
        for (int y = 14; y < 24; y++)
            for (int x = 4; x < 14; x++) c.Set(x, y, (x + y) % 4 == 0 ? StrawDark : Straw);
        for (int y = 25; y < 45; y++)
        {
            int width = Math.Max(2, 8 - (y - 25) * 6 / 20);
            c.Rect(13, y, width, 1, y < 29 ? PennantRed : y % 7 < 4 ? PennantRed : PennantDark);
        }
        c.Rect(3, 56, 12, 3, DarkWood.Dark);
        Pix.Outline(c);
    }
}
