using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Mt. Chimney's cable car, seen from both its stations (style guide, "Livelier land", "What travels"): two cables from the
/// station's roof over the rock nobody walks on, and two cabins, one up as the other comes down. Who rides it goes by the
/// stations' own scripts; this is the picture's alone. GPU-free.
/// </summary>
internal static class CableCar
{
    /// <summary>A line: the map it is on, where it leaves the station's roof and where it is lost to sight (tiles, x and z), how high each end is over the station's ground, and the shares of its way its pylons stand at.</summary>
    internal readonly record struct Line(string Map, Vector2 From, float FromUp, Vector2 To, float ToUp, float[] Pylons);

    internal static readonly Line[] Lines =
    {
        new("Hoenn", new Vector2(186f, 46.4f), 2.6f, new Vector2(158f, 49f), 5.6f, new[] { 0.3f, 0.7f }),
        new("MtChimney", new Vector2(18f, 35f), 2.5f, new Vector2(38f, 52f), 1f, new[] { 0.4f })
    };

    public const int Pieces = 18;
    public const float RideSeconds = 24f, WaitSeconds = 7f;

    public static IEnumerable<Line> On(Map map)
    {
        foreach (var line in Lines) if (line.Map == map.Name) yield return line;
    }

    /// <summary>A point of a cable, so far along (0 the station, 1 the far end), on one side or the other (0 between them), over the station's ground: it hangs a little between its ends.</summary>
    public static Vector3 At(in Line line, float along, int side, float vs)
    {
        var at = Vector2.Lerp(line.From, line.To, along);
        float up = line.FromUp + (line.ToUp - line.FromUp) * along - 0.55f * MathF.Sin(along * MathF.PI);
        return new Vector3(at.X + side * 0.62f, up * vs, at.Y);
    }

    /// <summary>Where the two cabins are: how far along, and on which side. One leaves the station as the other leaves the far end, and both wait before they start back.</summary>
    public static IEnumerable<(float Along, int Side)> CabinsAt(double now)
    {
        double t = now % (2.0 * (RideSeconds + WaitSeconds));
        bool back = t >= RideSeconds + WaitSeconds;
        float u = Math.Clamp((float)(back ? t - RideSeconds - WaitSeconds : t) / RideSeconds, 0f, 1f);
        u = u * u * (3f - 2f * u);
        if (back) u = 1f - u;
        yield return (u, -1);
        yield return (1f - u, 1);
    }
}
