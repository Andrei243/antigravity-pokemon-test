using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The land of a region (style guide, "Livelier land", "A region's own land"): the green of its lawns, grass and woods, the
/// earth of its tracks and banks, and its stone, from which its cliffs, boulders, sea stacks and shores are cut.
/// </summary>
/// <param name="Key">What its own sheets are kept under.</param>
/// <param name="Green">Its lawn, grass, woods and flowers; null where the seasons have them.</param>
/// <param name="Path">A track's own colour, its lit line, its worn patches and its rim.</param>
/// <param name="Earth">The earth of a bank, the stones in it, its strata and the dark of its foot.</param>
/// <param name="Stone">Its stone in five shades from the clefts to the brow, as <see cref="Lands.Grey"/> is.</param>
internal sealed record Land(string Key, SeasonPalette? Green, (Color Base, Color Light, Color Worn, Color Rim) Path, (Color Dirt, Color Light, Color Strata, Color Dark) Earth, Color[] Stone);

/// <summary>Which region has which land. Sinnoh, and every place no region of the grid's owns, is the field as it always was. GPU-free.</summary>
internal static class Lands
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The field's own stone, from the clefts of a cliff to its brow: what every painter paints in, and <see cref="Stone"/> carries over.</summary>
    public static readonly Color[] Grey = { Rgb(96, 88, 95), Rgb(130, 120, 121), Rgb(168, 158, 150), Rgb(198, 187, 171), Rgb(222, 212, 196) };

    private static readonly (Color, Color)[] MeadowFlowers = SeasonPalette.Default.Flowers;

    private static readonly Land[] Known =
    {
        // Kanto: a fresh, light green, pale tracks and tan cliffs
        new("kanto", new SeasonPalette(
                Rgb(120, 194, 92), Rgb(138, 204, 98),
                new[] { Rgb(82, 152, 74), Rgb(104, 176, 82), Rgb(138, 204, 98), Rgb(184, 228, 122) },
                new[] { Rgb(50, 126, 58), Rgb(90, 170, 74), Rgb(140, 210, 92), Rgb(206, 240, 134) },
                Rgb(68, 128, 74), Rgb(56, 128, 62), Rgb(106, 178, 90), Rgb(132, 194, 94), Rgb(100, 172, 102), Rgb(124, 190, 110), MeadowFlowers, Snow: false) { Name = "kanto" },
            (Rgb(226, 212, 176), Rgb(240, 229, 200), Rgb(217, 201, 162), Rgb(172, 150, 116)),
            (Rgb(186, 148, 104), Rgb(210, 176, 130), Rgb(154, 118, 82), Rgb(122, 92, 68)),
            new[] { Rgb(100, 86, 76), Rgb(140, 122, 96), Rgb(182, 166, 126), Rgb(207, 192, 150), Rgb(231, 219, 182) }),
        // Johto: a mellow, olive green, brown earth and ochre rock
        new("johto", new SeasonPalette(
                Rgb(134, 186, 88), Rgb(152, 198, 96),
                new[] { Rgb(90, 142, 66), Rgb(114, 166, 76), Rgb(152, 198, 96), Rgb(196, 222, 122) },
                new[] { Rgb(62, 116, 52), Rgb(104, 158, 66), Rgb(154, 200, 86), Rgb(214, 232, 130) },
                Rgb(78, 122, 66), Rgb(66, 118, 56), Rgb(124, 172, 82), Rgb(152, 186, 88), Rgb(108, 168, 98), Rgb(128, 186, 106), MeadowFlowers, Snow: false) { Name = "johto" },
            (Rgb(210, 180, 134), Rgb(226, 199, 154), Rgb(200, 168, 121), Rgb(150, 116, 82)),
            (Rgb(164, 122, 80), Rgb(190, 150, 106), Rgb(132, 94, 64), Rgb(104, 74, 54)),
            new[] { Rgb(92, 78, 70), Rgb(129, 111, 88), Rgb(168, 150, 112), Rgb(196, 179, 137), Rgb(221, 206, 166) }),
        // Hoenn: a lush green, red earth and sandstone
        new("hoenn", new SeasonPalette(
                Rgb(92, 196, 106), Rgb(108, 208, 112),
                new[] { Rgb(54, 148, 88), Rgb(72, 174, 98), Rgb(108, 208, 112), Rgb(152, 232, 134) },
                new[] { Rgb(28, 118, 72), Rgb(58, 164, 92), Rgb(100, 208, 116), Rgb(170, 244, 150) },
                Rgb(44, 122, 84), Rgb(36, 120, 76), Rgb(80, 176, 106), Rgb(106, 198, 112), Rgb(88, 176, 120), Rgb(110, 196, 130), MeadowFlowers, Snow: false) { Name = "hoenn" },
            (Rgb(230, 190, 144), Rgb(243, 207, 166), Rgb(221, 177, 130), Rgb(172, 122, 88)),
            (Rgb(184, 122, 84), Rgb(210, 152, 110), Rgb(150, 92, 68), Rgb(118, 72, 58)),
            new[] { Rgb(106, 74, 70), Rgb(148, 104, 84), Rgb(191, 144, 106), Rgb(217, 173, 128), Rgb(240, 203, 157) }),
        // Unova: its green is its seasons'; tracks of grey gravel and cliffs of slate
        new("unova", null,
            (Rgb(214, 207, 192), Rgb(229, 224, 212), Rgb(204, 196, 180), Rgb(156, 148, 138)),
            (Rgb(158, 134, 110), Rgb(184, 162, 136), Rgb(126, 104, 88), Rgb(98, 82, 74)),
            new[] { Rgb(84, 88, 106), Rgb(117, 122, 139), Rgb(155, 160, 173), Rgb(186, 191, 202), Rgb(211, 215, 224) }),
        // Kalos: a soft garden green, chalk tracks and limestone
        new("kalos", new SeasonPalette(
                Rgb(122, 188, 108), Rgb(138, 200, 116),
                new[] { Rgb(80, 146, 84), Rgb(100, 168, 94), Rgb(138, 200, 116), Rgb(186, 224, 146) },
                new[] { Rgb(56, 122, 72), Rgb(90, 164, 90), Rgb(140, 204, 112), Rgb(204, 238, 158) },
                Rgb(74, 126, 88), Rgb(60, 124, 76), Rgb(110, 172, 106), Rgb(134, 190, 114), Rgb(100, 166, 118), Rgb(120, 184, 128), MeadowFlowers, Snow: false) { Name = "kalos" },
            (Rgb(230, 222, 202), Rgb(242, 236, 222), Rgb(221, 212, 191), Rgb(178, 166, 146)),
            (Rgb(188, 162, 124), Rgb(212, 190, 154), Rgb(156, 130, 98), Rgb(124, 102, 80)),
            new[] { Rgb(124, 114, 112), Rgb(163, 153, 141), Rgb(204, 194, 174), Rgb(226, 217, 197), Rgb(243, 236, 220) }),
        // Alola: a green with the sun in it, golden sand underfoot and black rock from the volcanoes
        new("alola", new SeasonPalette(
                Rgb(112, 202, 88), Rgb(130, 214, 92),
                new[] { Rgb(62, 152, 74), Rgb(84, 180, 82), Rgb(130, 214, 92), Rgb(184, 238, 118) },
                new[] { Rgb(34, 122, 60), Rgb(72, 172, 74), Rgb(122, 218, 92), Rgb(196, 250, 132) },
                Rgb(54, 130, 70), Rgb(44, 126, 60), Rgb(98, 186, 86), Rgb(126, 206, 90), Rgb(96, 180, 104), Rgb(118, 198, 112), MeadowFlowers, Snow: false) { Name = "alola" },
            (Rgb(234, 207, 157), Rgb(246, 223, 180), Rgb(225, 195, 143), Rgb(180, 142, 100)),
            (Rgb(150, 108, 84), Rgb(178, 136, 108), Rgb(118, 82, 68), Rgb(90, 64, 58)),
            new[] { Rgb(58, 52, 66), Rgb(84, 77, 91), Rgb(114, 106, 118), Rgb(143, 135, 147), Rgb(170, 162, 173) })
    };

    private static readonly Dictionary<string, Land> ByRegion = Known.ToDictionary(l => l.Key, StringComparer.OrdinalIgnoreCase);

    /// <summary>Every land there is, for whoever must make its sheets ready.</summary>
    public static IReadOnlyList<Land> All => Known;

    /// <summary>The land of a region by its id, or null for the field's own.</summary>
    public static Land? OfRegion(string? region) => region != null && ByRegion.TryGetValue(region, out var land) ? land : null;

    /// <summary>The land a map's open country lies in; null in a room, a cave, the void and the sea floor, which have looks of their own.</summary>
    public static Land? Of(Map map) => map.IsIndoors || map.IsCave || map.IsVoid || map.IsUnderwater ? null : OfRegion(RegionDatabase.RegionOfMap(map.Name)?.Id);

    /// <summary>The green a map is drawn in: a season's where its region has them, its land's own, or the field's.</summary>
    public static SeasonPalette GreenOf(Map map, Core.Season? season) => season is { } now ? SeasonPalette.For(now) : Of(map)?.Green ?? SeasonPalette.Default;

    private static float Light(Color c) => c.R * 0.3f + c.G * 0.5f + c.B * 0.2f;

    /// <summary>
    /// A colour of the field's own stone as a land has it: found by its light between the shades of <see cref="Grey"/> and taken
    /// from the same place between the land's. Its alpha stays.
    /// </summary>
    public static Color Stone(Land? land, Color grey)
    {
        if (land == null) return grey;
        float at = Light(grey);
        int k = 0;
        while (k < Grey.Length - 2 && at > Light(Grey[k + 1])) k++;
        float low = Light(Grey[k]), high = Light(Grey[k + 1]), t = Math.Clamp((at - low) / (high - low), -0.6f, 1.5f);
        byte Mix(byte a, byte b) => (byte)Math.Clamp((int)MathF.Round(a + (b - a) * t), 0, 255);
        Color from = land.Stone[k], to = land.Stone[k + 1];
        return new Color(Mix(from.R, to.R), Mix(from.G, to.G), Mix(from.B, to.B), grey.A);
    }

    /// <summary>A whole picture painted in the field's own stone, carried over to a land's.</summary>
    public static PixelCanvas Recut(Land? land, PixelCanvas art)
    {
        if (land == null) return art;
        for (int y = 0; y < art.Height; y++)
            for (int x = 0; x < art.Width; x++)
                if (art.Get(x, y) is { A: > 0 } c) art.SetRaw(x, y, Stone(land, c));
        return art;
    }
}
