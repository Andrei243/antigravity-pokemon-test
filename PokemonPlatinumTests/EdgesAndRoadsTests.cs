using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The tenth pass over the grid's regions (style guide, "Livelier land", "Past the edge", "Roads" and "Bridges and piers"): the
/// land past a map's edge, what the coming and going of a road leaves in it, and the sides of the bridges.
/// </summary>
public class EdgesAndRoadsTests
{
    private const int T = GroundBaker.ArtTile;

    private static Map Overworld(string region) => MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);

    // ------------------------------------------------------------------ past the edge

    [Fact]
    public void TheLandGoesOnPastTheEdgeAsItIsThere()
    {
        var map = Overworld("Hoenn");
        Assert.True(Beyond.GoesOn(map));
        int sea = 0, wood = 0;
        for (int y = 0; y < map.Height; y++)
            foreach (int off in new[] { 1, 7, Beyond.Rim })
            {
                var edge = map.GetGroundTile(0, y);
                var type = GroundBaker.TypeAt(map, -off, y);
                Assert.NotNull(type);
                if (edge == TileType.Water) { Assert.Equal(TileType.Water, type); sea++; }
                if (edge == TileType.Tree) { Assert.Equal(TileType.Tree, type); wood++; }
                // as high as the edge, wherever one stands on it
                Assert.Equal(Relief.At(map, 0f, y + 0.5f), Relief.At(map, -off + 0.5f, y + 0.5f), 0.001f);
            }
        Assert.True(sea > 100 && wood > 100, $"{sea} of sea, {wood} of wood");
    }

    [Theory]
    [InlineData("MtMoon_1F")]
    [InlineData("OreburghGate1F")]
    [InlineData("DistortionWorld1F")]
    [InlineData("HoennUnderwater")]
    public void ACaveTheVoidAndTheSeaFloorEndWhereTheyEnd(string name)
    {
        var map = MapDatabase.Get(name);
        Assert.Equal(name, map.Name);
        Assert.False(Beyond.GoesOn(map));
        Assert.Empty(WorldRenderer.BeyondAround(map, 1f, 1f));
    }

    [Fact]
    public void WhateverTheCameraSeesPastTheEdgeIsThere()
    {
        foreach (string name in new[] { "BirthIsland_Harbor", "PlasmaFrigate", "FloaromaMeadow", RegionDatabase.Get("Kanto").OverworldMap! })
        {
            var map = MapDatabase.Get(name);
            Assert.Equal(name, map.Name);
            foreach (var (px, pz) in new[] { (0.5f, 0.5f), (map.Width - 0.5f, 0.5f), (0.5f, map.Height - 0.5f), (map.Width - 0.5f, map.Height - 0.5f), (map.Width / 2f, 0.5f) })
            {
                var windows = WorldRenderer.ChunksAround(map, px, pz, WorldRenderer.ChunkReach).Concat(WorldRenderer.BeyondAround(map, px, pz)).Select(c => MapScene.ChunkWindow(map, c.X, c.Y)).ToList();
                // Twelve tiles to either side, ten to the north and six to the south of the player
                for (int y = (int)pz - 10; y <= (int)pz + 6; y += 2)
                    for (int x = (int)px - 12; x <= (int)px + 12; x += 3)
                        Assert.Single(windows, w => w.Contains(x, y));
            }
            // and nothing of it is made ready where the edge is far
            if (map.Width > 200) Assert.Empty(WorldRenderer.BeyondAround(map, map.Width / 2f, map.Height / 2f));
        }
    }

    [Theory]
    [InlineData("Hoenn", 3)]
    [InlineData("Kanto", 6)]
    [InlineData("Sinnoh", 28)]
    public void TheEdgeIsNoSeam(string region, int row)
    {
        var map = Overworld(region);
        var past = MapScene.ChunkWindow(map, -1, row);
        var own = MapScene.ChunkWindow(map, 0, row);
        Assert.Equal((-Beyond.Rim, Beyond.Rim, own.Y, own.Height), (past.X, past.Width, past.Y, past.Height));
        var left = PixelGround.Bake(map, past, PixelGround.ChunkPad, worldSeeds: true, out _);
        var right = PixelGround.Bake(map, own, PixelGround.ChunkPad, worldSeeds: true, out _);
        var both = PixelGround.Bake(map, new TileWindow(past.X, past.Y, past.Width + own.Width, own.Height), PixelGround.ChunkPad, worldSeeds: true, out _);
        int differing = 0;
        for (int y = 0; y < both.Height; y++)
            for (int x = 0; x < both.Width; x++)
            {
                var part = x < left.Width ? left.Get(x, y) : right.Get(x - left.Width, y);
                var whole = both.Get(x, y);
                if (part.R != whole.R || part.G != whole.G || part.B != whole.B) differing++;
            }
        Assert.Equal(0, differing);
    }

    // ------------------------------------------------------------------ roads

    [Theory]
    [InlineData("Sinnoh")]
    [InlineData("Kanto")]
    [InlineData("Unova")]
    public void ARoadKeepsToItsMiddle(string region)
    {
        var map = Overworld(region);
        int roads = 0, squares = 0;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (map.GetGroundTile(x, y) != TileType.Path) { Assert.Null(Roads.Tuft(map, x, y)); continue; }
                if (Roads.Way(map, x, y) is not { } way) { squares++; continue; }
                roads++;
                // The middle is that of the path's own breadth there: as much of it on one side as on the other
                int from = way.Down ? x : y, to = from;
                while (GroundBaker.TypeAt(map, way.Down ? from - 1 : x, way.Down ? y : from - 1) == TileType.Path) from--;
                while (GroundBaker.TypeAt(map, way.Down ? to + 1 : x, way.Down ? y : to + 1) == TileType.Path) to++;
                Assert.InRange(to - from + 1, Roads.LeastWide, Roads.MostWide);
                Assert.Equal((from + to + 1) / 2f, way.Middle);
            }
        Assert.True(roads > 300, $"{region}: {roads} tiles of road, {squares} of square");
    }

    [Fact]
    public void NothingOfARoadIsPaintedOffIt()
    {
        var path = new Raylib_cs.Color(222, 204, 160, 255);
        var other = new Raylib_cs.Color(1, 2, 3, 255);
        var map = Overworld("Sinnoh");
        // Route 201 and the tiles round it, as bare path wherever there is path and one colour everywhere else
        const int w = 40, h = 24, x0 = 100, y0 = 850;
        var c = new PixelCanvas(w * T, h * T);
        for (int y = 0; y < h * T; y++) for (int x = 0; x < w * T; x++) c.SetRaw(x, y, GroundBaker.TypeAt(map, x0 + x / T, y0 + y / T) == TileType.Path ? path : other);
        Roads.Paint(c, map, x0, y0, w, h, SeasonPalette.Default, new[] { path });
        int painted = 0;
        for (int y = 0; y < h * T; y++)
            for (int x = 0; x < w * T; x++)
            {
                var at = c.Get(x, y);
                if (GroundBaker.TypeAt(map, x0 + x / T, y0 + y / T) != TileType.Path) Assert.Equal(other, at);
                else if (!at.Equals(path)) painted++;
            }
        Assert.True(painted > 500, $"{painted} texels");
    }

    // ------------------------------------------------------------------ bridges

    [Fact]
    public void ARopeIsSlungOnlyWhereNobodyCanStepOff()
    {
        int ropes = 0, steel = 0, lanterns = 0;
        foreach (string name in MapDatabase.MapNames)
        {
            var map = MapDatabase.Get(name);
            if (!map.IsStreamed || map.IsIndoors) continue;
            foreach (var s in Railings.On(map, new TileWindow(0, 0, map.Width, map.Height)))
            {
                int nx = s.X + s.DX, ny = s.Y + s.DY;
                Assert.True(map.GetGroundTile(s.X, s.Y) is TileType.Planks or TileType.Walkway, $"{name} {s.X},{s.Y}");
                float drop = s.Level - Relief.At(map, nx + 0.5f, ny + 0.5f);
                Assert.True(map.IsDeepWater(nx, ny) || drop >= 0.75f, $"{name}: a rope before the step from {s.X},{s.Y} to {nx},{ny}");
                Assert.Empty(map.WarpsAt(nx, ny));
                if (s.Steel) steel++; else ropes++;
                if (Railings.HasLantern(s)) { lanterns++; Assert.False(s.Steel); }
            }
        }
        Assert.True(ropes > 300 && steel > 50, $"{ropes} sides roped, {steel} railed");
        Assert.InRange(lanterns, ropes / 14, ropes / 3);
    }

    [Fact]
    public void APostNeverStandsOverTheFeetBehindIt()
    {
        // A post at the southern edge of a tile, seen at the field's pitch, comes less far up the picture than whoever stands in the
        // tile's middle has their feet
        float pitch = MapScene.OutdoorPitchDeg * MathF.PI / 180f, tall = Railings.PostHeight / (float)T;
        Assert.True(tall <= (31f / T - 0.5f) * MathF.Sin(pitch), $"{tall}");
        var art = new PixelCanvas(9, 25);
        Railings.PaintLantern(art);
        Assert.True(Enumerable.Range(0, 25).Sum(y => Enumerable.Range(0, 9).Count(x => art.Get(x, y).A is > 150 and < 250)) > 12, "its glass is not marked as lit");
    }
}
