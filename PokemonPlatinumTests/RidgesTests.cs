using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The shape of the grid regions' rock (style guide, "Livelier land", "Mountains"): terraces away from where people walk and
/// edges broken cell by cell, in the picture alone.
/// </summary>
public class RidgesTests
{
    // The open country of five regions, and three caves
    public static TheoryData<string> Places => new() { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova", "MtMoon_1F", "VictoryRoad_1F", "OreburghGate1F" };

    private static Map Of(string place) => MapDatabase.Get(RegionDatabase.All.FirstOrDefault(r => r.Name == place)?.OverworldMap ?? place);

    // Every tile of a small map, and of a large one a stretch in each of its corners and its middles
    private static IEnumerable<(int X, int Y)> Some(Map map)
    {
        int step = map.Width * map.Height > 90_000 ? 5 : 1;
        for (int y = 1; y < map.Height - 1; y++)
            for (int x = 1; x < map.Width - 1; x++)
                if (step == 1 || (x / 24 + y / 24 * 3) % step == 0) yield return (x, y);
    }

    [Theory]
    [MemberData(nameof(Places))]
    public void OnlyRockNobodyWalksOnIsShaped(string place)
    {
        var map = Of(place);
        Assert.True(Ridges.On(map), place);
        int broken = 0, high = 0;
        foreach (var (x, y) in Some(map))
        {
            int up = Ridges.TerracesAt(map, x, y);
            var cut = Ridges.CutOf(map, x, y);
            if (map.IsWalkable(x, y) || !map.IsSolid(x, y))
            {
                Assert.Equal(0, up);
                Assert.False(cut.Any, $"{place} {x},{y}");
                Assert.False(Ridges.Broken(map, x, y), $"{place} {x},{y}");
                // and is drawn at the height it was: nothing round it climbs either, so no slope of its own is another
                for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) Assert.Equal(0f, Ridges.Rise(map, x + dx, y + dy));
            }
            if (up > 0) high++;
            if (!cut.Any) continue;
            broken++;
            // The middle of a tile always stands: a rock is never cut in two
            for (int row = 3; row <= 4; row++) for (int column = 3; column <= 4; column++) Assert.False(cut.Has(column, row), $"{place} {x},{y}");
            // and what shows in a cell that is gone lies lower than the rock
            float top = Relief.Corners(map, x, y).NW;
            for (int row = 0; row < Ridges.Cells; row++)
                for (int column = 0; column < Ridges.Cells; column++)
                    if (cut.Has(column, row)) Assert.True(cut.Low(column, row) <= top - PixelGround.BrinkDrop + 0.01f, $"{place} {x},{y} cell {column},{row}");
        }
        Assert.True(broken > 100, $"{place}: {broken} tiles are broken");
        if (map.IsCave) Assert.Equal(0, high);
    }

    [Theory]
    [InlineData("Sinnoh")]
    [InlineData("Kanto")]
    [InlineData("Johto")]
    [InlineData("Hoenn")]
    public void TheMountainsClimbAndHideNothing(string region)
    {
        var map = Of(region);
        int climbing = 0;
        foreach (var (x, y) in Some(map))
        {
            int up = Ridges.TerracesAt(map, x, y);
            if (up == 0) continue;
            climbing++;
            Assert.InRange(up, 1, Ridges.MostTerraces);
            // Never within two tiles of anything but rock
            for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++) Assert.True(Ridges.IsRock(map, x + dx, y + dy), $"{region} {x},{y}");
            // and the ground to the north is seen over it from the field's camera (six tenths of a tile further off a unit)
            for (int north = 1; north <= 9 && map.InBounds(x, y - north); north++)
            {
                if (Ridges.IsRock(map, x, y - north)) continue;
                Assert.True((Relief.Unshaped(map, x, y) + up * Ridges.Terrace - Relief.Unshaped(map, x, y - north)) * 0.6f <= north - 1 + 0.2f, $"{region} {x},{y} hides {x},{y - north}");
                break;
            }
        }
        Assert.True(climbing > 100, $"{region}: {climbing} tiles climb");
    }

    [Fact]
    public void NoEdgeIsBrokenBesideAWayIn()
    {
        foreach (string place in new[] { "Hoenn", "Johto", "MtMoon_1F" })
        {
            var map = Of(place);
            foreach (var warp in map.Warps)
                foreach (var (dx, dy, side) in new[] { (0, -1, 0), (-1, 0, 1), (1, 0, 2) })
                {
                    var cut = Ridges.CutOf(map, warp.SourceX + dx, warp.SourceY + dy);
                    for (int row = 0; row < Ridges.Cells; row++)
                        for (int column = 0; column < Ridges.Cells; column++)
                            Assert.False(cut.Has(column, row) && cut.Side(column, row) == side, $"{place}: the rock beside the way at {warp.SourceX},{warp.SourceY} is broken toward it");
                }
        }
    }

    [Fact]
    public void AMountainIsTheSameHoweverOftenItIsAsked()
    {
        var map = Of("Hoenn");
        var tiles = Some(map).Where(t => t.Y < 160).ToList();
        var first = tiles.Select(t => (Ridges.TerracesAt(map, t.X, t.Y), Ridges.CutOf(map, t.X, t.Y))).ToList();
        Ridges.Forget(map);
        for (int i = tiles.Count - 1; i >= 0; i--)
        {
            Assert.Equal(first[i].Item2, Ridges.CutOf(map, tiles[i].X, tiles[i].Y));
            Assert.Equal(first[i].Item1, Ridges.TerracesAt(map, tiles[i].X, tiles[i].Y));
        }
    }

    // Two chunks of mountains baked alone and together, in the open and in a cave: the edges run on from one to the other
    [Theory]
    [InlineData("route_112")]
    [InlineData("route_115")]
    [InlineData("mt_moon_1f")]
    public void AMountainRunsOnFromChunkToChunk(string key)
    {
        var (map, at) = MapWith(key);
        int cx = Math.Min(at.X / Map.ChunkTiles, map.Width / Map.ChunkTiles - 2), cy = at.Y / Map.ChunkTiles;
        const int texels = Map.ChunkTiles * 32;
        var a = MapScene.ChunkWindow(map, cx, cy);
        var b = MapScene.ChunkWindow(map, cx + 1, cy);
        if (a.Height != b.Height || a.Width != Map.ChunkTiles) return;
        var left = PixelGround.Bake(map, a, PixelGround.ChunkPad, worldSeeds: true, out _);
        var right = PixelGround.Bake(map, b, PixelGround.ChunkPad, worldSeeds: true, out _);
        var both = PixelGround.Bake(map, new TileWindow(a.X, a.Y, a.Width + b.Width, a.Height), PixelGround.ChunkPad, worldSeeds: true, out _);
        int differing = 0;
        for (int y = 0; y < both.Height; y++)
            for (int x = 0; x < both.Width; x++)
            {
                var part = x < texels ? left.Get(x, y) : right.Get(x - texels, y);
                var whole = both.Get(x, y);
                if (part.R != whole.R || part.G != whole.G || part.B != whole.B) differing++;
            }
        Assert.Equal(0, differing);
    }

    private static (Map Map, (int X, int Y) At) MapWith(string key)
    {
        foreach (string place in new[] { "Hoenn", "MtMoon_1F" })
        {
            var map = Of(place);
            for (int y = 0; y < map.Height; y += 4)
                for (int x = 0; x < map.Width; x += 4)
                    if (map.AreaAt(x, y)?.Key == key || map.AreaAt(x, y)?.Key == "hoenn_" + key) return (map, (x, y));
        }
        throw new InvalidOperationException(key);
    }
}
