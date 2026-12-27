using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The garlands strung between a town's street lamps (style guide, "Livelier land", "Garlands"): a cord that hangs in a bow from
/// lantern to lantern over the street, bulbs along it that burn after dark, and pennants between them in some towns. Over
/// everybody's head, the picture's alone, and the same every run but for the wind in them. GPU-free.
/// </summary>
internal static class Garlands
{
    /// <summary>A garland from one lamp to another to its east, in tiles, with a hash of its own; and whether pennants hang on it.</summary>
    internal readonly record struct Garland(float X0, float Z0, float X1, float Z1, int Seed, bool Pennants);

    /// <summary>A point along a garland: where its cord hangs, and what hangs there.</summary>
    internal readonly record struct Knot(Vector3 At, int Hangs, Color Tint);

    internal const int Nothing = 0, Bulb = 1, Flag = 2;
    // The shortest and the longest a cord is, and how far north or south its ends may lie, in tiles
    private const float Shortest = 2.9f, Longest = 9.2f, Aslant = 1.6f;

    private static readonly Color[] Flags = { new(226, 78, 74, 255), new(250, 204, 84, 255), new(86, 146, 220, 255), new(250, 248, 240, 255), new(104, 178, 104, 255) };
    private static readonly Color[] Bulbs = { new(255, 224, 150, 255), new(255, 170, 120, 255), new(255, 224, 150, 255), new(170, 220, 255, 255) };

    /// <summary>The garlands between a map's lamps: from each to the nearest one east of it that it can be strung to, four in five of them.</summary>
    public static List<Garland> Between(Map map, IReadOnlyList<(float X, float Z)> lamps)
    {
        var found = new List<Garland>();
        for (int i = 0; i < lamps.Count; i++)
        {
            var (x, z) = lamps[i];
            int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
            if (map.AreaAt(tx, tz) is not { IsTown: true } area) continue;
            int best = -1;
            for (int j = 0; j < lamps.Count; j++)
            {
                float dx = lamps[j].X - x, dz = lamps[j].Z - z;
                if (dx < Shortest || dx > Longest || MathF.Abs(dz) > Aslant || best >= 0 && dx >= lamps[best].X - x) continue;
                if (MathF.Abs(Relief.At(map, lamps[j].X, lamps[j].Z) - Relief.At(map, x, z)) > 0.2f || !Clear(map, x, z, lamps[j].X, lamps[j].Z)) continue;
                best = j;
            }
            int own = tx * 131 + tz;
            if (best < 0 || GroundBaker.Rand01(tx, tz, 981) > 0.8f) continue;
            found.Add(new Garland(x, z, lamps[best].X, lamps[best].Z, own, HouseLooks.Hash(area.Key) % 5 < 3));
        }
        return found;
    }

    // Nothing as tall as the cord between them: a building or a tree
    private static bool Clear(Map map, float x0, float z0, float x1, float z1)
    {
        for (float x = x0 + 0.5f; x < x1; x += 0.5f)
        {
            int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z0 + (z1 - z0) * (x - x0) / (x1 - x0));
            if (!map.InBounds(tx, tz) || map.GetGroundTile(tx, tz) is TileType.Tree or TileType.TreeTrunk or TileType.Wall or TileType.RoofRed or TileType.RoofBlue or TileType.RoofGreen || MapStructures.IsBuildingTile(map, tx, tz)) return false;
        }
        return true;
    }

    /// <summary>The knots of a garland at a moment, from its west end to its east: a bow four texels deep to the tile, swaying a little.</summary>
    public static void Knots(Garland g, double now, float ground, float vs, List<Knot> into)
    {
        float length = g.X1 - g.X0;
        int n = Math.Max(6, (int)MathF.Round(length * 2.5f) / 2 * 2);
        float clock = (float)(now % 3600.0), rows = length * 2.6f;
        for (int i = 0; i <= n; i++)
        {
            float t = i / (float)n, bow = 4f * t * (1f - t);
            float sway = bow * 0.07f * MathF.Sin(clock * 1.15f + g.Seed % 17 + t * 1.4f);
            var at = new Vector3(g.X0 + length * t + sway, ground + (OutdoorProps.LampHeight - 11 - rows * bow) / GroundBaker.ArtTile * vs, g.Z0 + (g.Z1 - g.Z0) * t + 0.03f);
            int hangs = i == 0 || i == n ? Nothing : i % 2 == 1 ? Bulb : g.Pennants ? Flag : Nothing;
            into.Add(new Knot(at, hangs, hangs == Flag ? Flags[(i / 2 + g.Seed) % Flags.Length] : Bulbs[(i / 2 + g.Seed) % Bulbs.Length]));
        }
    }
}
