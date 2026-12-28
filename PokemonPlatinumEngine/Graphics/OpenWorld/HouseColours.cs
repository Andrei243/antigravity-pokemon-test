using System;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The colours of an open town's houses (style guide, "Open world", "Houses of a street"): no two neighbours alike. A town's
/// way of building stays what it is; which of its walls, plasters, roofs and shutters a house has goes by where it stands,
/// so a street of Paldea is white, cream, rose and ochre under tiles of three fires, and one of Galar is field stone with a
/// whitewashed front, a brick and a honey-coloured one among it. Houses alone: a public building looks the same everywhere.
/// GPU-free.
/// </summary>
internal static class HouseColours
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Color[] Paldea = { Rgb(255, 250, 238), Rgb(252, 236, 202), Rgb(250, 222, 188), Rgb(246, 210, 138), Rgb(244, 196, 176), Rgb(255, 246, 230), Rgb(238, 172, 132), Rgb(214, 230, 236) };
    private static readonly Color[] PaldeaRoofs = { Rgb(190, 94, 58), Rgb(172, 76, 52), Rgb(210, 122, 72), Rgb(186, 92, 58), Rgb(154, 84, 60) };
    private static readonly Color[] PaldeaShutters = { Rgb(70, 128, 92), Rgb(56, 104, 172), Rgb(40, 138, 144), Rgb(142, 56, 58), Rgb(118, 84, 58), Rgb(236, 232, 220) };

    private static readonly Color[] Galar = { Rgb(250, 246, 236), Rgb(248, 236, 208), Rgb(232, 238, 226), Rgb(244, 222, 206) };
    private static readonly Color[] GalarRoofs = { Rgb(70, 76, 92), Rgb(78, 92, 122), Rgb(118, 82, 68), Rgb(92, 88, 86), Rgb(86, 102, 96) };
    private static readonly Color[] GalarDoors = { Rgb(46, 86, 140), Rgb(150, 48, 50), Rgb(42, 104, 78), Rgb(196, 142, 48), Rgb(92, 62, 112) };

    private static readonly Color[] Monastery = { Rgb(255, 251, 242), Rgb(250, 242, 222), Rgb(236, 240, 246) };
    private static readonly Color[] MonasteryBlues = { Rgb(52, 92, 168), Rgb(46, 120, 156), Rgb(150, 54, 52), Rgb(52, 118, 84) };
    private static readonly Color[] DeltaBlues = { Rgb(56, 112, 196), Rgb(46, 142, 176), Rgb(60, 138, 96), Rgb(198, 74, 62) };
    private static readonly Color[] Coast = { Rgb(255, 250, 240), Rgb(250, 226, 200), Rgb(210, 232, 238), Rgb(252, 238, 190), Rgb(240, 206, 206) };

    /// <summary>A house's style in its street, by the metre its corner stands on.</summary>
    public static BuildingStyle Of(BuildingStyle style, string region, BuildingKind kind, Architecture town, int x, int z)
    {
        if (kind is not (BuildingKind.House or BuildingKind.Apartments)) return style;
        uint h = SplitMix.Mix(0x48C1u, (uint)x, (uint)z);
        Color Any(Color[] of, int shift) => of[(int)((h >> shift) & 255) * of.Length >> 8];
        float roll = ((h >> 24) & 255) / 256f;
        switch (town)
        {
            case Architecture.Paldea:
                return style with { Wall = WallKind.Painted, WallTint = Any(Paldea, 0), RoofColor = style.Pitched ? Any(PaldeaRoofs, 8) : style.RoofColor, Accent = Any(PaldeaShutters, 16) };
            case Architecture.Galar:
                style = style with { RoofColor = Any(GalarRoofs, 8), Accent = Any(GalarDoors, 16) };
                return roll < 0.44f ? style : roll < 0.60f ? style with { Wall = WallKind.PaleStone } : roll < 0.76f ? style with { Wall = WallKind.Brick } : style with { Wall = WallKind.Painted, WallTint = Any(Galar, 0) };
            case Architecture.Monastery:
                return style with { Wall = WallKind.Painted, WallTint = Any(Monastery, 0), Accent = Any(MonasteryBlues, 16) };
            case Architecture.Delta:
                return style with { Accent = Any(DeltaBlues, 16) };
            case Architecture.Wooden:
                return roll < 0.68f ? style : style with { Wall = WallKind.Log };
            case Architecture.Coast:
                return style with { Wall = WallKind.Painted, WallTint = Any(Coast, 0) };
            default:
                // Whatever else Paldea builds in plaster wears its colours too, under its own roof
                return region == "Paldea" && style.Wall is (WallKind.Stucco or WallKind.Plaster or WallKind.Whitewash)
                    ? style with { Wall = WallKind.Painted, WallTint = Any(Paldea, 0) }
                    : style;
        }
    }
}
