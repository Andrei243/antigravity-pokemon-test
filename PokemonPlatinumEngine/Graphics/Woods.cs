using System;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a tree of a wood is (style guide, "Livelier land", "Kinds of tree").</summary>
internal enum WoodKind { Broad, Birch, Poplar, Oak, Conifer, Flowering, Palm, Clipped }

/// <summary>
/// Which kind of tree stands where: a wood is a broad-leaved or a pine wood by its place, and in it birches, poplars and
/// conifers stand together in groups, a great oak rises here and there, and now and then one is in flower. A pure function of the
/// tile; GPU-free.
/// </summary>
internal static class Woods
{
    /// <summary>The kind of a tree.</summary>
    /// <param name="pine">Whether the wood is one of pines.</param>
    /// <param name="deep">Whether trees stand on all four sides of it.</param>
    /// <param name="tall">Whether one that stands higher than its neighbours hides nothing but more of the wood: three rows of trees to the north.</param>
    /// <param name="climate">What the place's trees are (<see cref="Flora.ClimateOf"/>).</param>
    public static WoodKind KindAt(int x, int y, bool pine, bool deep, bool tall, Climate climate = Climate.Temperate)
    {
        if (climate == Climate.Tropic)
        {
            // Palms at a wood's edge and by themselves; within, broad crowns with groups of palms among them and a tree in flower
            float among = SoftCanvas.Noise(x / 5f, y / 5f, 1541), pick = GroundBaker.Rand01(x, y, 1542);
            return pick > 0.95f ? WoodKind.Flowering : !deep ? pick < 0.7f ? WoodKind.Palm : WoodKind.Broad : among > 0.6f && pick < 0.7f || pick < 0.07f ? WoodKind.Palm : WoodKind.Broad;
        }
        // (a garden's avenue is all of one shape: only what stands within a wood has been let grow)
        if (climate == Climate.Garden && !deep) return WoodKind.Clipped;
        float stand = SoftCanvas.Noise(x / 5.5f, y / 5.5f, 1521), other = SoftCanvas.Noise(x / 8f, y / 8f, 1522), r = GroundBaker.Rand01(x, y, 1523);
        if (pine) return stand > 0.66f && r < 0.6f ? WoodKind.Birch : WoodKind.Conifer;
        if (deep && r < 0.045f) return WoodKind.Oak;
        if (r > 0.984f) return WoodKind.Flowering;
        if (stand > 0.62f && r < 0.8f) return WoodKind.Birch;
        if (tall && other < 0.34f && r < 0.6f) return WoodKind.Conifer;
        if (tall && stand < 0.33f && r < 0.55f) return WoodKind.Poplar;
        return WoodKind.Broad;
    }

    /// <summary>A season's crown leaned toward a kind's own colour: its green where the season is green, gold where leaves turn, and nothing of its own under snow.</summary>
    public static Color Leaned(Color tint, Color green, Color gold, float amount, bool snow) =>
        snow ? tint : PixelCanvas.Mix(tint, tint.G > tint.R ? green : gold, amount);

    public static readonly Color BirchGreen = new(152, 226, 116, 255), BirchGold = new(246, 208, 88, 255);
    public static readonly Color PoplarGreen = new(82, 168, 78, 255), PoplarGold = new(240, 190, 70, 255);
    public static readonly Color OakGreen = new(66, 138, 84, 255), OakGold = new(196, 104, 54, 255);

    /// <summary>The blossom of a tree in flower: cream, white or rose.</summary>
    public static Color BlossomOf(int x, int y) => (int)(GroundBaker.Rand01(x, y, 1524) * 2.99f) switch
    {
        0 => new(255, 240, 196, 255),
        1 => new(250, 244, 250, 255),
        _ => new(255, 190, 210, 255)
    };
}

internal static partial class TreeModels
{
    /// <summary>A tree of one of a broad-leaved wood's own kinds (style guide, "Livelier land", "Kinds of tree"); a plain one is <see cref="Round"/> and a conifer <see cref="Pine"/>.</summary>
    public static void Wood(MeshBatches batches, WoodKind kind, float cx, float cz, int seedX, int seedY, float scale, float y0, SeasonPalette season)
    {
        float s = (0.92f + Rand(seedX, seedY, 3) * 0.16f) * scale;
        var tint = Groves.Drifted(PixelCanvas.Mix(season.RoundFrom, season.RoundTo, Rand(seedX, seedY, 4)), seedX, seedY);
        float lean = (Rand(seedX, seedY, 1525) - 0.5f) * 0.24f;
        void Ball(float dx, float up, float dz, float radius, float height, Color colour, float sway) =>
            LeafBall(batches, new Vector3(cx + dx * s, y0 + up * s, cz + dz * s), radius * s, height * s, colour, sway);
        switch (kind)
        {
            case WoodKind.Birch:
                // Slender, on a white stem that shows, its crown in two thin clouds
                tint = Woods.Leaned(tint, Woods.BirchGreen, Woods.BirchGold, 0.58f, season.Snow);
                batches.For(SceneTextures.BirchBark).Cylinder(new(cx, y0, cz), 0.085f * scale, 0.05f * scale, 1.5f * s, 6, Color.White, cap: false);
                Ball(lean * 0.4f, 1.62f, 0.04f, 0.54f, 0.72f, tint, 0.34f);
                Ball(lean, 2.4f, -0.02f, 0.38f, 0.56f, PixelCanvas.Light1(tint, 0.08f), 0.5f);
                break;
            case WoodKind.Poplar:
                // A spire
                tint = Woods.Leaned(tint, Woods.PoplarGreen, Woods.PoplarGold, 0.5f, season.Snow);
                batches.For(SceneTextures.Bark).Cylinder(new(cx, y0, cz), 0.11f * scale, 0.08f * scale, 0.8f * s, 6, Color.White, cap: false);
                Ball(0f, 1.6f, 0f, 0.5f, 1.05f, tint, 0.26f);
                Ball(lean * 0.3f, 2.75f, 0f, 0.36f, 0.98f, PixelCanvas.Light1(tint, 0.06f), 0.5f);
                break;
            case WoodKind.Oak:
                // The old one of the wood: broad and dark, its crown in four
                tint = Woods.Leaned(tint, Woods.OakGreen, Woods.OakGold, 0.5f, season.Snow);
                batches.For(SceneTextures.Bark).Cylinder(new(cx, y0, cz), 0.24f * scale, 0.17f * scale, 1.2f * s, 8, Color.White, cap: false);
                Ball(0f, 1.95f, 0f, 1.02f, 0.86f, tint, 0.2f);
                Ball(-0.46f, 2.55f, 0.12f, 0.62f, 0.56f, PixelCanvas.Light1(tint, 0.07f), 0.3f);
                Ball(0.5f, 2.45f, -0.06f, 0.6f, 0.54f, tint, 0.3f);
                Ball(0.04f, 2.95f, -0.14f, 0.52f, 0.46f, PixelCanvas.Light1(tint, 0.12f), 0.36f);
                break;
            default:
                // In flower, but where the leaves turn
                if (!season.Snow && season.RoundFrom.G > season.RoundFrom.R) tint = Woods.BlossomOf(seedX, seedY);
                batches.For(SceneTextures.Bark).Cylinder(new(cx, y0, cz), 0.12f * scale, 0.08f * scale, 0.95f * s, 7, Color.White, cap: false);
                Ball(0f, 1.42f, 0f, 0.64f, 0.66f, tint, 0.25f);
                Ball(-0.24f, 1.9f, 0.05f, 0.44f, 0.46f, PixelCanvas.Light1(tint, 0.1f), 0.4f);
                Ball(0.26f, 1.8f, -0.08f, 0.42f, 0.44f, tint, 0.35f);
                break;
        }
    }

    /// <summary>A bush at a wood's edge, in the wood's own green and half as light under it.</summary>
    public static void Bush(MeshBatches batches, float cx, float cz, int seedX, int seedY, float radius, float y0, SeasonPalette season)
    {
        var tint = Groves.Drifted(PixelCanvas.Mix(season.RoundFrom, season.RoundTo, Rand(seedX, seedY, 1526)), seedX, seedY);
        LeafBall(batches, new Vector3(cx, y0 + radius * 0.75f, cz), radius, radius * 1.05f, PixelCanvas.Mix(tint, MeshBuilder.Scale(tint, 0.7f), 0.4f), 0.12f);
    }
}
