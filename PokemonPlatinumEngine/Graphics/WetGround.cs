using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What rain leaves on the ground (style guide, "Livelier land", "Wet ground"): pools on the tracks, the paving and the lawn of
/// a place where it rains, the sky in them and rings where drops land, and after dark the light of the street's lamps drawn out
/// over the wet. Each is a pure function of the place and of the field's clock, and the picture's alone. GPU-free.
/// </summary>
internal static class WetGround
{
    /// <summary>A pool of rain: its middle, which of the <see cref="WildlifeArt.Pools"/> shapes it has, how many tiles across it is.</summary>
    internal readonly record struct Pool(float X, float Z, int Shape, float Size, bool Mirrored);

    /// <summary>How much of a pool's picture is water: half its width and half its depth, as shares of its size.</summary>
    public const float HalfWide = 0.4f, HalfDeep = 0.25f;

    // The most tiles in a hundred that hold a pool
    private const float Most = 0.26f;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static float OnGrid(float at) => MathF.Round(at * 32f) / 32f;

    private static bool Holds(Map map, int x, int y) => map.InBounds(x, y) && !map.IsSolid(x, y) && map.DeckAt(x, y) == null
        && map.GetGroundTile(x, y) is TileType.Path or TileType.Paving or TileType.Dirt or TileType.Grass;

    /// <summary>
    /// The pool rain leaves on a tile, or null: on level, open ground with the same on every side, thicker in some places than in
    /// others, and fewer on a lawn, which drinks it.
    /// </summary>
    public static Pool? On(Map map, int x, int y)
    {
        float roll = Rand(x, y, 2501);
        if (roll > Most || !Holds(map, x, y)) return null;
        float low = SoftCanvas.Noise(x / 5.3f, y / 4.1f, 2502);
        if (roll > (map.GetGroundTile(x, y) == TileType.Grass ? 0.1f : Most) * Math.Clamp((low - 0.26f) * 2.6f, 0f, 1f)) return null;
        float at = Relief.At(map, x + 0.5f, y + 0.5f);
        for (int dy = -1; dy <= 1; dy++)
            for (int dx = -1; dx <= 1; dx++)
                if (!Holds(map, x + dx, y + dy) || MathF.Abs(Relief.At(map, x + dx + 0.5f, y + dy + 0.5f) - at) > 0.01f) return null;
        return new Pool(OnGrid(x + 0.5f + (Rand(x, y, 2503) - 0.5f) * 0.5f), OnGrid(y + 0.5f + (Rand(x, y, 2504) - 0.5f) * 0.4f), (int)(Rand(x, y, 2505) * 3.999f),
            Rand(x, y, 2506) < 0.6f ? 2f : 1f, Rand(x, y, 2507) < 0.5f);
    }

    /// <summary>Whether it rains on a tile: by the place's own weather, or by a photo's borrowed one.</summary>
    public static bool Rains(Map map, int x, int y, FieldWeather? borrowed = null) => Weathers.IsRain(borrowed ?? map.WeatherAt(x, y));

    /// <summary>How far south of a pair of feet the pool they stand in goes on, in tiles; null for whoever stands in none.</summary>
    public static float? ReachOf(Map map, Vector3 feet, FieldWeather? borrowed = null)
    {
        int tx = (int)MathF.Floor(feet.X), tz = (int)MathF.Floor(feet.Z);
        for (int y = tz - 1; y <= tz + 1; y++)
            for (int x = tx - 1; x <= tx + 1; x++)
            {
                if (On(map, x, y) is not { } p || !Rains(map, x, y, borrowed)) continue;
                float u = (feet.X - p.X) / (p.Size * HalfWide), v = (feet.Z - p.Z) / (p.Size * HalfDeep);
                if (u * u + v * v > 0.72f || MathF.Abs(u) > 0.7f) continue;
                return MathF.Max(0f, p.Size * HalfDeep * MathF.Sqrt(1f - u * u) * 0.9f - (feet.Z - p.Z));
            }
        return null;
    }

    // The sky in the pools through the day, over a dark bed: pale under the clouds, warm in the evening, deep blue after dark
    private static Color SkyAt(float hour)
    {
        Color day = new(134, 192, 250, 255), evening = new(220, 170, 176, 255), night = new(74, 100, 162, 255);
        return hour < 4.5f || hour >= 20.5f ? night : hour < 7f ? PixelCanvas.Mix(night, day, (hour - 4.5f) / 2.5f)
            : hour < 16f ? day : hour < 18.5f ? PixelCanvas.Mix(day, evening, (hour - 16f) / 2.5f) : PixelCanvas.Mix(evening, night, (hour - 18.5f) / 2f);
    }

    /// <summary>The pools about the player with the rings of the drops in them, and after dark what the lamps draw over the wet.</summary>
    public static void Quads(in WildMoment at, FieldWeather? borrowed, IReadOnlyList<(float X, float Z)> lamps, List<WildQuad> into)
    {
        var map = at.Map;
        if (map.IsCave || borrowed is { } fair && !Weathers.IsRain(fair)) return;
        var sky = SkyAt(at.Hour);
        int x0 = (int)MathF.Floor(at.X) - FieldWildlife.ReachX, x1 = x0 + FieldWildlife.ReachX * 2, z0 = (int)MathF.Floor(at.Z) - FieldWildlife.ReachNorth, z1 = (int)MathF.Floor(at.Z) + FieldWildlife.ReachSouth;
        for (int z = z0; z <= z1; z++)
            for (int x = x0; x <= x1; x++)
            {
                // (the cheap questions first: nearly everywhere the sky is clear)
                if (Rand(x, z, 2501) > Most || !map.InBounds(x, z) || !Rains(map, x, z, borrowed) || On(map, x, z) is not { } p) continue;
                float y = at.Ground(p.X, p.Z) + 0.012f;
                into.Add(new WildQuad(new Vector3(p.X, y, p.Z), WildlifeArt.Pools + p.Shape, sky, Flat: true, Mirrored: p.Mirrored, Size: p.Size));
                // Two drops at a time, each in a place of its own
                for (int i = 0; i < 2; i++)
                {
                    double beat = at.Now * 1.7 + Rand(x, z, 2508 + i);
                    int n = (int)(Math.Floor(beat) % 100000);
                    float u = (float)(beat - Math.Floor(beat));
                    if (u > 0.75f) continue;
                    float dx = (Rand(n, x * 3 + i, 2510) - 0.5f) * p.Size * HalfWide * 1.1f, dz = (Rand(n, z * 3 + i, 2511) - 0.5f) * p.Size * HalfDeep * 1.0f;
                    into.Add(new WildQuad(new Vector3(OnGrid(p.X + dx), y + 0.004f, OnGrid(p.Z + dz)), WildlifeArt.Ring + (int)(u * 3.99f), new Color(236, 246, 255, (int)(210f * (1f - u))), Flat: true, Size: 0.5f));
                }
            }
        if (!FieldWildlife.IsNight(at.Hour)) return;
        foreach (var (x, z) in lamps)
            if (MathF.Abs(x - at.X) < 15f && z > at.Z - 13f && z < at.Z + 9f && Rains(map, (int)MathF.Floor(x), (int)MathF.Floor(z), borrowed))
                into.Add(new WildQuad(new Vector3(x, at.Ground(x, z) + 0.02f, z + 1.05f), WildlifeArt.Shine + (int)(Math.Floor(at.Now * 5.0) % 2), new Color(255, 214, 140, 165), Flat: true, Size: 2.1f));
    }
}
