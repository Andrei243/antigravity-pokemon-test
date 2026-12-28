using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The ninth pass over the grid's regions (style guide, "Livelier land", "Kinds of tree" and "Banks and ledges"): woods of
/// several kinds of tree, whoever looks out of them after dark, and ledges that are banks of earth.
/// </summary>
public class WoodsTests
{
    [Fact]
    public void AWoodIsOfManyKindsAndAPlainTreeIsStillTheCommonest()
    {
        var count = new Dictionary<WoodKind, int>();
        for (int y = 0; y < 200; y++)
            for (int x = 0; x < 200; x++)
            {
                var kind = Woods.KindAt(x, y, pine: false, deep: true, tall: true);
                Assert.Equal(kind, Woods.KindAt(x, y, pine: false, deep: true, tall: true));
                count[kind] = count.GetValueOrDefault(kind) + 1;
            }
        // (palms are a tropic's and clipped trees a garden's: FloraTests)
        foreach (var kind in Enum.GetValues<WoodKind>().Where(k => k is not (WoodKind.Palm or WoodKind.Clipped))) Assert.True(count.GetValueOrDefault(kind) > 200, $"{kind}: {count.GetValueOrDefault(kind)} in forty thousand");
        Assert.Equal(WoodKind.Broad, count.MaxBy(k => k.Value).Key);
        Assert.InRange(count[WoodKind.Flowering], 1, 1200);
        Assert.InRange(count[WoodKind.Oak], 1, 3000);
    }

    [Fact]
    public void WhatStandsHighStandsDeepInTheWood()
    {
        for (int y = 0; y < 120; y++)
            for (int x = 0; x < 120; x++)
            {
                // At a wood's edge none is taller than a plain one, so nothing behind it is hidden that was seen
                Assert.DoesNotContain(Woods.KindAt(x, y, pine: false, deep: false, tall: false), new[] { WoodKind.Oak, WoodKind.Poplar, WoodKind.Conifer });
                // and a pine wood keeps its pines, with birches among them
                Assert.Contains(Woods.KindAt(x, y, pine: true, deep: true, tall: true), new[] { WoodKind.Conifer, WoodKind.Birch });
            }
    }

    [Fact]
    public void BirchBarkIsDrawnAsBarkIs()
    {
        var art = NatureArt.BirchBark();
        var shades = new HashSet<Color>();
        for (int y = 0; y < art.Height; y++) for (int x = 0; x < art.Width; x++) { Assert.True(art.IsOpaque(x, y)); shades.Add(art.Get(x, y)); }
        Assert.InRange(shades.Count, 2, 3);
    }

    // ------------------------------------------------------------------ banks

    [Fact]
    public void ALedgeRunsOnFromTileToTileAndStaysInItsOwn()
    {
        for (int line = 0; line < 60; line++)
            for (int border = 0; border < 400; border++)
            {
                float off = Turf.Wander(border, line), high = Turf.Swell(border, line);
                Assert.InRange(off, -0.1001f, 0.1001f);
                Assert.InRange(high, 0.8f, 1.2f);
                // No step in it: it wanders, two texels at the most from one border to the next
                Assert.True(MathF.Abs(off - Turf.Wander(border + 1, line)) <= 2f / 32f, $"{border},{line}");
                Assert.True(MathF.Abs(high - Turf.Swell(border + 1, line)) < 0.1f, $"{border},{line}");
            }
        // It comes up out of the ground at an open end
        Assert.Equal(0f, Turf.Taper(0));
        for (int i = 0; i < Turf.Lengths; i++) Assert.True(Turf.Taper(i) <= Turf.Taper(i + 1));
        Assert.Equal(1f, Turf.Taper(Turf.Lengths / 2));
    }

    [Theory]
    [InlineData(null)]
    [InlineData(Season.Autumn)]
    [InlineData(Season.Winter)]
    public void TheTurfOverAFaceIsTheSeasons(Season? season)
    {
        var palette = SeasonPalette.For(season);
        foreach (var art in new[] { Turf.BankFace(palette), Turf.LedgeFace(palette) })
            for (int x = 0; x < art.Width; x++)
            {
                Assert.Equal(palette.Tufts[3], art.Get(x, 0));
                Assert.Equal(palette.GrassLight, art.Get(x, 1));
                // The blades hang in pairs of texels, and the pattern comes round where the art does
                Assert.Equal(Turf.Hang(x), Turf.Hang(x / 2 * 2));
                Assert.InRange(Turf.Hang(x), 3, 6);
            }
        Assert.Equal(Turf.Hang(3), Turf.Hang(3 + 32 * Turf.FaceTiles));
    }

    // ------------------------------------------------------------------ whoever looks out

    [Fact]
    public void EyesLookOutOfTheWoodsAfterDarkAndAreGoneWhenOneComesNear()
    {
        var map = MapDatabase.Get(RegionDatabase.Get("Kanto").OverworldMap!);
        int pairs = 0;
        for (int step = 0; step < 90; step++)
        {
            // Along the woods of the region's middle, an instant of a night at each
            float px = 40 + step * 4.3f, pz = 60 + step % 9 * 24;
            if (!map.InBounds((int)px, (int)pz)) continue;
            List<WildQuad> At(float hour)
            {
                var quads = new List<WildQuad>();
                FieldWildlife.Quads(new WildMoment(map, px, pz, hour, FieldWeather.HeavyRain, 100.0 + step * 7.7, null, (x, z) => Relief.At(map, x, z)), quads);
                return quads.Where(q => q.Glows && q.Cell == WildlifeArt.Mote).ToList();
            }
            Assert.Empty(At(12f));
            var eyes = At(23f);
            pairs += eyes.Count / 2;
            Assert.Equal(0, eyes.Count % 2);
            foreach (var eye in eyes) Assert.True(MathF.Max(MathF.Abs(eye.At.X - px), MathF.Abs(eye.At.Z - pz)) > FieldWildlife.WatchersFlee - 1f, $"eyes at {eye.At} with someone at {px},{pz}");
        }
        Assert.InRange(pairs, 3, 400);
    }
}
