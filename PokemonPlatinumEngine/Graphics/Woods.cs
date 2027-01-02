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
    /// <summary>
    /// A tree of the Distortion World (style guide, "The Distortion World"): a bent black stem under flat crowns of teal and
    /// violet, one over the other; one in five hangs on its head, its crown a little over the ground and its roots in the air.
    /// </summary>
    public static void Warped(MeshBatches batches, float cx, float cz, int seedX, int seedY, float scale, float y0)
    {
        float s = (0.86f + Rand(seedX, seedY, 3221) * 0.3f) * scale, phase = Rand(seedX, seedY, 3222) * 6.3f, lean = 0.13f + 0.1f * Rand(seedX, seedY, 3223);
        var stem = new Color(96, 84, 128, 255);
        float other = SoftCanvas.Noise(seedX / 5f, seedY / 5f, 3224);
        var crown = PixelCanvas.Mix(new Color(64, 160, 170, 255), new Color(122, 92, 190, 255), Math.Clamp((other - 0.36f) * 3.6f, 0f, 1f));
        if (Rand(seedX, seedY, 3225) < 0.06f) crown = new Color(196, 84, 150, 255);
        var bark = batches.For(SceneTextures.White);
        Vector3 Stem(float up) => new(cx + lean * MathF.Sin(up * 2.3f + phase) * up * 0.7f, y0 + up * s, cz + lean * 0.4f * MathF.Cos(up * 2.1f + phase));
        const int parts = 7;
        if (Rand(seedX, seedY, 3226) < 0.2f)
        {
            // On its head: the crowns below, the stem above them, the roots spread on nothing
            for (int i = 0; i < parts; i++) bark.Cylinder(Stem(0.75f + i * 0.24f), 0.06f * s + 0.012f * i, 0.072f * s + 0.012f * i, 0.31f * s, 6, stem, cap: i == parts - 1, capColor: stem);
            var head = Stem(0.75f + parts * 0.24f);
            for (int r = 0; r < 5; r++)
                for (int k = 0; k < 6; k++)
                {
                    float a = r * MathF.Tau / 5f + phase, reach = (0.05f + 0.07f * k) * s;
                    bark.Cylinder(head + new Vector3(MathF.Cos(a) * reach, (0.07f * k - 0.05f) * s, MathF.Sin(a) * reach), (0.06f - 0.008f * k) * s, (0.054f - 0.008f * k) * s, 0.13f * s, 5, stem, cap: true, capColor: stem);
                }
            LeafBall(batches, Stem(0.34f), 0.34f * s, 0.14f * s, PixelCanvas.Light1(crown, 0.1f), 0.1f);
            LeafBall(batches, Stem(0.64f), 0.56f * s, 0.17f * s, crown, 0.14f);
            return;
        }
        for (int i = 0; i < parts - 1; i++) bark.Cylinder(Stem(i * 0.34f), (0.13f - 0.012f * i) * s, (0.118f - 0.012f * i) * s, 0.38f * s, 6, stem, cap: false);
        LeafBall(batches, Stem(1.2f), 0.62f * s, 0.15f * s, PixelCanvas.Shadow(crown, 0.16f), 0.18f);
        LeafBall(batches, Stem(1.86f), 0.46f * s, 0.14f * s, crown, 0.3f);
        LeafBall(batches, Stem(2.46f), 0.29f * s, 0.12f * s, PixelCanvas.Light1(crown, 0.14f), 0.42f);
    }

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
