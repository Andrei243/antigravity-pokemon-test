using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The Distortion World as it is seen (style guide, "The Distortion World"): what stands and floats there hides no way and changes nothing that is walked.</summary>
public class DistortionWorldLooksTests
{
    private static IEnumerable<Map> Floors() => MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m!.IsVoid).Select(m => m!);

    [Fact]
    public void ThereAreTenFloorsAndEachIsFoughtOnItsOwnStage()
    {
        var floors = Floors().ToList();
        Assert.Equal(10, floors.Count);
        foreach (var map in floors)
            for (int y = 0; y < map.Height; y += 3)
                for (int x = 0; x < map.Width; x += 3) Assert.Equal(BattleArena.Distortion, map.ArenaAt(x, y));
    }

    [Fact]
    public void ColumnsStandOnRockAloneAndHideNoWay()
    {
        int seen = 0;
        foreach (var map in Floors())
            for (int y = 0; y < map.Height; y++)
                for (int x = 0; x < map.Width; x++)
                    foreach (var (cx, cz, wide, high) in Distortion.ColumnsAt(map, x, y))
                    {
                        seen++;
                        Assert.Equal(TileType.Rock, map.GetGroundTile(x, y));
                        Assert.InRange(cx, x, x + 1f);
                        Assert.InRange(cz, y, y + 1f);
                        if (map.InBounds(x, y - 1) && !map.IsSolid(x, y - 1)) Assert.True(high <= 0.14f, $"{map.Name} {x},{y}: {high}");
                        if (map.InBounds(x, y - 2) && !map.IsSolid(x, y - 2)) Assert.True(high <= 0.5f, $"{map.Name} {x},{y}: {high}");
                        Assert.InRange(wide, 0.1f, 0.3f);
                    }
        Assert.True(seen > 500, $"{seen}");
    }

    [Fact]
    public void TheGroundIsTheSameFromWhicheverChunkItIsBaked()
    {
        var map = MapDatabase.Get("DistortionWorld1F")!;
        const int t = GroundBaker.ArtTile;
        var left = PixelGround.Bake(map, new TileWindow(24, 24, 8, 8), PixelGround.ChunkPad, worldSeeds: true, null, out _);
        var both = PixelGround.Bake(map, new TileWindow(20, 20, 16, 16), PixelGround.ChunkPad, worldSeeds: true, null, out _);
        for (int y = 0; y < 8 * t; y++)
            for (int x = 0; x < 8 * t; x++)
            {
                if (GroundBaker.TypeAt(map, 24 + x / t, 24 + y / t) == TileType.Void) continue;
                Color a = left.Get(x, y), b = both.Get(x + 4 * t, y + 4 * t);
                Assert.True(a.R == b.R && a.G == b.G && a.B == b.B && a.A == b.A, $"{x},{y}: {a} {b}");
            }
    }

    [Fact]
    public void WhatFloatsIsTheSameEveryTimeAndStaysWithinItsSheet()
    {
        foreach (var map in Floors())
        {
            List<VoidPiece> one = new(), two = new();
            float x = map.Width / 2f, z = map.Height / 2f;
            Distortion.Pieces(map, x, z, 123.4, 1.9f, (_, _) => 0f, one);
            Distortion.Pieces(map, x, z, 123.4, 1.9f, (_, _) => 0f, two);
            Assert.Equal(one, two);
            Assert.InRange(one.Count, 1, 700);
            Assert.All(one, p => Assert.True(p.Piece.X >= 0 && p.Piece.Y >= 0 && p.Piece.X + p.Piece.Width <= DistortionArt.Width && p.Piece.Y + p.Piece.Height <= DistortionArt.Height));
            Assert.All(one, p => Assert.False(float.IsNaN(p.At.X + p.At.Y + p.At.Z)));
        }
    }

    [Fact]
    public void TheShadowPassesAndIsGoneAndNeverInTheLair()
    {
        Assert.False(Distortion.HasShadow("DistortionWorldGiratinaRoom"));
        Assert.False(Distortion.HasShadow("DistortionWorldTurnbackCaveRoom"));
        Assert.False(Distortion.HasShadow("Sinnoh"));
        Assert.True(Distortion.HasShadow("DistortionWorldB4F"));
        var body = new Vector2[84];
        int passing = 0;
        for (int s = 0; s < 470; s++) if (Distortion.Shadow(s, body)) { passing++; Assert.All(body, p => Assert.InRange(p.Length(), 0f, 2f)); }
        Assert.InRange(passing, 100, 160);
    }

    [Fact]
    public void EveryPieceOfItsArtIsPaintedAndItsNoiseRepeats()
    {
        var islands = DistortionArt.IslandSheet();
        for (int i = 0; i < DistortionArt.Islands; i++)
        {
            var at = DistortionArt.Island(i);
            int painted = 0;
            for (int y = 0; y < at.Height; y++) for (int x = 0; x < at.Width; x++) if (islands.Get((int)at.X + x, (int)at.Y + y).A > 0) painted++;
            Assert.True(painted > 1500, $"{i}: {painted}");
        }
        var growths = DistortionArt.GrowthSheet();
        for (int i = 0; i < DistortionArt.Growths; i++)
            Assert.Contains(Enumerable.Range(0, DistortionArt.GrowthWide * DistortionArt.GrowthHigh), n => growths.Get(i * DistortionArt.GrowthWide + n % DistortionArt.GrowthWide, n / DistortionArt.GrowthWide).A > 0);
        // (a seam would show as a line from the whirl's heart outward)
        var noise = DistortionArt.Noise();
        float Step(int a, int b) => Enumerable.Range(0, DistortionArt.NoiseSize).Average(y => MathF.Abs(noise.Get(a, y).R - noise.Get(b, y).R));
        Assert.True(Step(DistortionArt.NoiseSize - 1, 0) < 3f * Step(40, 41) + 6f);
    }
}
