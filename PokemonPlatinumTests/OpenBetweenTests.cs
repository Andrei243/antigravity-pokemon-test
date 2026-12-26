using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The land between a region's places that the baker leaves out (style guide, "The land between"): no hole is left for the sky to show through.</summary>
public class OpenBetweenTests
{
    // Two places of four chunks at the ends of a rectangle of twelve by six, the west one with the sea along its south
    private static bool Baked(int x, int z) => z is >= 1 and <= 2 && (x is >= 0 and <= 2 || x is >= 9 and <= 11);
    private static float? Height(float x, float z) => x > 200 ? 20f + MathF.Sin(x * 0.1f) : z > 94 ? -3f : 3f + z * 0.02f;
    private static float? Water(float x, float z) => x < 200 && z > 94 ? 0f : null;
    private static OpenBetween Land() => OpenBetween.Of((0, 0, 11, 5), Baked, (x, z) => Height(x, z), (x, z) => Water(x, z), 7u)!;

    [Fact]
    public void EveryChunkThatIsNotBakedHasLandAndNoneThatIs()
    {
        var land = Land();
        var under = land.Tiles.SelectMany(t => Enumerable.Range(0, t.Land.Count / 3).Select(i => (t.Land.Positions[i * 3] + t.Land.Positions[i * 3 + 1] + t.Land.Positions[i * 3 + 2]) / 3f))
            .Select(p => ((int)MathF.Floor(p.X / 32f), (int)MathF.Floor(p.Z / 32f))).ToHashSet();
        for (int z = 0; z <= 5; z++)
            for (int x = 0; x <= 11; x++) Assert.Equal(!Baked(x, z), under.Contains((x, z)));
        // The whole of each: a chunk's square metres, no more and no fewer
        double area = land.Tiles.Sum(t => Enumerable.Range(0, t.Land.Count / 3).Sum(i =>
        {
            Vector3 a = t.Land.Positions[i * 3], b = t.Land.Positions[i * 3 + 1], c = t.Land.Positions[i * 3 + 2];
            return Math.Abs((b.X - a.X) * (c.Z - a.Z) - (b.Z - a.Z) * (c.X - a.X)) / 2.0;
        }));
        Assert.Equal(60 * 32.0 * 32.0, area, 1.0);
        Assert.Null(OpenBetween.Of((0, 1, 2, 2), Baked, (x, z) => Height(x, z), (x, z) => Water(x, z), 7u));
    }

    [Fact]
    public void ItMeetsThePlacesAtTheirOwnHeightsAndIsClosed()
    {
        var land = Land();
        var points = land.Tiles.SelectMany(t => t.Land.Positions.Take(t.Land.Count)).ToList();
        Assert.All(points, p => Assert.True(float.IsFinite(p.Y)));
        // Along the west place's north side and the east place's west one
        foreach (var p in points.Where(p => p.Z == 32f && p.X > 1f && p.X < 95f)) Assert.InRange(p.Y, 3.4f, 3.7f);
        foreach (var p in points.Where(p => p.X == 288f && p.Z > 33f && p.Z < 95f)) Assert.InRange(p.Y, 18.5f, 21.1f);
        // One height to a place, whichever chunk's mesh has it: no crack between two of them
        foreach (var at in points.GroupBy(p => (p.X, p.Z))) Assert.True(at.Max(p => p.Y) - at.Min(p => p.Y) < 0.02f, $"{at.Key} has two heights");
    }

    [Fact]
    public void ALongRunOfTheBorderUnderWaterIsTheSeas()
    {
        var land = Land();
        Assert.Equal(0f, land.SeaLevel);
        Assert.Contains(land.Tiles, t => t.Sea.Count > 0);
        Assert.True(land.HeightAt(48f, 130f) < 0f);
        Assert.True(land.HeightAt(330f, 130f) > 0f);
        Assert.All(land.Trees, t => Assert.True(t.Foot.Y > 0.5f));
        Assert.Equal(land.Tiles[0].Land.Positions.Take(300), Land().Tiles[0].Land.Positions.Take(300));
    }
}
