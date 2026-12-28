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
/// The twelfth pass over the grid's regions, Kalos and Alola with them (style guide, "Livelier land", "What grows where" and
/// "Paving"): each region's own plants, palms and clipped trees, what is left on a beach, and how a region paves its towns.
/// </summary>
public class FloraTests
{
    private static readonly string[] Grid = { "Sinnoh", "Kanto", "Johto", "Hoenn", "Kalos", "Alola" };

    private static IEnumerable<Map> MapsOf(string region) => MapDatabase.MapNames.Where(n => RegionDatabase.RegionOfMap(n)?.Id == RegionDatabase.Get(region).Id).Select(MapDatabase.Get).Where(m => m.IsStreamed && !m.IsIndoors && !m.IsCave);

    [Fact]
    public void EveryRegionGrowsItsOwnAndUnovasFlowersStayItsSeasons()
    {
        Assert.Null(Flora.Of("Unova"));
        Assert.Null(Flora.Of(""));
        foreach (string region in Grid)
        {
            var growth = Flora.Of(region)!;
            Assert.True(growth.Wild.Distinct().Count() >= 3, region);
            Assert.DoesNotContain(growth.Wild, p => p is Plant.Castle or Plant.Ball or Plant.Pail);
        }
        Assert.Contains(Plant.Lavender, Flora.Of("Kalos")!.Beds!);
        Assert.Contains(Plant.Hibiscus, Flora.Of("Alola")!.Beds!);
    }

    [Theory]
    [InlineData("Kanto", 0.03f, 0.3f)]
    [InlineData("Hoenn", 0.03f, 0.3f)]
    [InlineData("Kalos", 0.15f, 0.6f)]
    [InlineData("Alola", 0.15f, 0.6f)]
    public void ALawnHasDriftsOfOneKindAndIsLawnBetweenThem(string region, float least, float most)
    {
        var growth = Flora.Of(region)!;
        var on = new List<(Plant What, float X, float Z)>();
        var again = new List<(Plant What, float X, float Z)>();
        int tiles = 0, planted = 0, borders = 0;
        var seen = new HashSet<Plant>();
        for (int y = 0; y < 260; y++)
            for (int x = 0; x < 260; x++)
            {
                Flora.On(growth, TileType.Grass, x, y, on);
                Flora.On(growth, TileType.Grass, x, y, again);
                Assert.Equal(on, again);
                tiles++;
                if (Flora.DriftAt(x, y, growth.Share) > 0f) planted++;
                Assert.True(on.Count <= 3);
                Assert.True(on.Select(p => p.What).Distinct().Count() <= 1);
                foreach (var (what, px, pz) in on)
                {
                    seen.Add(what);
                    Assert.InRange(px, 0f, 1f);
                    Assert.InRange(pz, 0f, 1f);
                    // In whole texels along the picture, as all field art stands
                    Assert.Equal(0f, MathF.Abs(px * GroundBaker.ArtTile - MathF.Round(px * GroundBaker.ArtTile)), 0.001f);
                }
                if (Flora.KindAt(x, y, growth.Wild.Length) != Flora.KindAt(x + 1, y, growth.Wild.Length)) borders++;
            }
        Assert.InRange(planted / (float)tiles, least, most);
        Assert.Equal(growth.Wild.ToHashSet(), seen);
        // A drift of one kind is wide: its neighbour is another kind on few tiles
        Assert.True(borders < tiles / 8, $"{borders} borders on {tiles} tiles");
    }

    [Fact]
    public void ABedIsPlantedCloseAndOnlyWhereARegionPlantsItsOwn()
    {
        var on = new List<(Plant What, float X, float Z)>();
        for (int x = 0; x < 200; x++)
        {
            Flora.On(Flora.Of("Kalos")!, TileType.FlowerGrass, x, 7, on);
            Assert.Equal(5, on.Count);
            Assert.All(on, p => Assert.Contains(p.What, Flora.Of("Kalos")!.Beds!));
            // Sinnoh's beds keep the field's own flowers, and nothing grows on a road
            Flora.On(Flora.Of("Sinnoh")!, TileType.FlowerGrass, x, 7, on);
            Assert.Empty(on);
            Flora.On(Flora.Of("Kalos")!, TileType.Path, x, 7, on);
            Assert.Empty(on);
        }
    }

    [Fact]
    public void ThePlantsAreCleanPixelArtEachItsOwn()
    {
        var sheet = Flora.Sheet();
        Assert.Equal((Flora.Kinds * Flora.CellWidth, Flora.CellHeight), (sheet.Width, sheet.Height));
        foreach (var plant in Enum.GetValues<Plant>())
        {
            var cell = new PixelCanvas(Flora.CellWidth, Flora.CellHeight);
            Flora.Paint(cell, plant);
            var (opaque, colours, alone) = WorldModelTests.Cleanliness(cell);
            Assert.True(opaque > 24, $"{plant}: {opaque} texels");
            Assert.True(colours <= 14, $"{plant}: {colours} colours");
            Assert.True(alone <= Math.Max(10, opaque / 5), $"{plant}: {alone} of {opaque} alone");
            // It stands on the ground: something of it is in the cell's last two rows
            Assert.True(Enumerable.Range(0, Flora.CellWidth).Any(x => cell.IsOpaque(x, Flora.CellHeight - 1) || cell.IsOpaque(x, Flora.CellHeight - 2)), $"{plant} hangs in the air");
        }
    }

    // ------------------------------------------------------------------ trees

    [Fact]
    public void PalmsStandInAlolaAndBySandAndKalossTownsAreClipped()
    {
        MapArea Area(string key, bool town = false, bool snow = false) => MapDatabase.MapNames.Select(MapDatabase.Get).SelectMany(m => m.Areas).First(a => a.IsTown == town && a.Snowbound == snow && (key.Length == 0 || a.Key == key));
        Assert.Equal(Climate.Tropic, Flora.ClimateOf("Alola", Area(""), () => false));
        Assert.Equal(Climate.Temperate, Flora.ClimateOf("Alola", Area("", snow: true), () => true));
        Assert.Equal(Climate.Garden, Flora.ClimateOf("Kalos", Area("", town: true), () => true));
        Assert.Equal(Climate.Temperate, Flora.ClimateOf("Kalos", Area(""), () => true));
        Assert.Equal(Climate.Tropic, Flora.ClimateOf("Hoenn", Area(""), () => true));
        Assert.Equal(Climate.Temperate, Flora.ClimateOf("Hoenn", Area(""), () => false));
        Assert.Equal(Climate.Temperate, Flora.ClimateOf("Sinnoh", null, () => true));

        int palms = 0, all = 0;
        for (int y = 0; y < 100; y++)
            for (int x = 0; x < 100; x++)
            {
                all++;
                if (Woods.KindAt(x, y, false, deep: false, tall: false, Climate.Tropic) == WoodKind.Palm) palms++;
                Assert.Contains(Woods.KindAt(x, y, false, deep: true, tall: true, Climate.Tropic), new[] { WoodKind.Palm, WoodKind.Broad, WoodKind.Flowering });
                // An avenue is of one shape from end to end
                Assert.Equal(WoodKind.Clipped, Woods.KindAt(x, y, false, deep: false, tall: false, Climate.Garden));
            }
        Assert.InRange(palms / (float)all, 0.55f, 0.85f);
    }

    [Theory]
    [InlineData("frond")]
    [InlineData("bark")]
    public void APalmIsDrawnInAFewShades(string what)
    {
        var art = what == "frond" ? Flora.Frond() : Flora.PalmBark();
        var shades = new HashSet<Color>();
        for (int y = 0; y < art.Height; y++) for (int x = 0; x < art.Width; x++) if (art.IsOpaque(x, y)) shades.Add(art.Get(x, y));
        Assert.InRange(shades.Count, 3, 4);
        // The bark comes round; a leaf's rib runs unbroken from its foot to its tip
        if (what == "frond") for (int y = 1; y < art.Height; y++) Assert.True(art.IsOpaque(0, y), $"the rib is broken at {y}");
    }

    // ------------------------------------------------------------------ the beach

    [Fact]
    public void WhatIsLeftOnABeachIsBySomeSea()
    {
        int left = 0, asked = 0;
        for (int y = 0; y < 150; y++)
            for (int x = 0; x < 150; x++)
            {
                if (Flora.OnBeach("Alola", x, y, () => { asked++; return true; }) is { } what) { left++; Assert.Contains(what, new[] { Plant.Castle, Plant.Ball, Plant.Pail }); }
                Assert.Null(Flora.OnBeach("Alola", x, y, () => false));
                Assert.Null(Flora.OnBeach("Unova", x, y, () => true));
            }
        Assert.InRange(left, 200, 700);
        Assert.Equal(left, asked);
    }

    [Theory]
    [InlineData("Alola")]
    [InlineData("Hoenn")]
    public void TowelsLieOnOpenLevelSandAndClearOfOneAnother(string region)
    {
        int towels = 0;
        const int T = GroundBaker.ArtTile;
        foreach (var map in MapsOf(region))
        {
            var laid = TownGround.Of(map).Towels;
            towels += laid.Count;
            foreach (var t in laid)
                foreach (var (x, y) in new[] { (t.X, t.Y), (t.X + TownGround.TowelWidth - 1, t.Y), (t.X, t.Y + TownGround.TowelLength - 1), (t.X + TownGround.TowelWidth - 1, t.Y + TownGround.TowelLength - 1) })
                {
                    Assert.Equal(TileType.Sand, map.GetGroundTile(x / T, y / T));
                    Assert.False(map.IsSolid(x / T, y / T));
                    Assert.True(laid.All(o => o == t || MathF.Abs(o.X - t.X) >= TownGround.TowelWidth || MathF.Abs(o.Y - t.Y) >= TownGround.TowelLength), $"{map.Name}: two towels at {t.X / T},{t.Y / T}");
                }
        }
        Assert.True(towels > 8, $"{region}: {towels} towels");
    }

    [Fact]
    public void RouteOneHundredAndNinesBeachIsLevel()
    {
        // (Emerald keeps the mats there a level up: they had come out as tents of sand)
        var map = MapDatabase.Get(RegionDatabase.Get("Hoenn").OverworldMap!);
        int sand = 0;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (map.AreaAt(x, y)?.Key != "route_109" || map.GetGroundTile(x, y) != TileType.Sand || map.IsSolid(x, y)) continue;
                sand++;
                Assert.Equal((0f, 0f), map.SlopeAt(x, y));
            }
        Assert.True(sand > 300, $"{sand} tiles of sand");
    }

    // ------------------------------------------------------------------ paving

    [Fact]
    public void KalosLaysFansAndAlolaSplitStoneAndNoOtherRegionEither()
    {
        Assert.Equal(Setts.Kind.Fans, Setts.Of(RegionDatabase.Get("Kalos").Id));
        Assert.Equal(Setts.Kind.Split, Setts.Of(RegionDatabase.Get("Alola").Id));
        foreach (string region in new[] { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova" }) Assert.Equal(Setts.Kind.None, Setts.Of(RegionDatabase.Get(region).Id));
        Assert.Equal(Setts.Kind.None, Setts.Of(null));
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void ASheetOfSettsIsWholeAndComesRound(bool fans)
    {
        var sheet = fans ? Setts.PaintFans() : Setts.PaintSplit();
        var shades = new HashSet<Color>();
        for (int y = 0; y < sheet.Height; y++) for (int x = 0; x < sheet.Width; x++) { Assert.True(sheet.IsOpaque(x, y), $"a hole at {x},{y}"); shades.Add(sheet.Get(x, y)); }
        Assert.InRange(shades.Count, 4, 6);
        // Across the sheet's edge it changes no more often than within it
        int Changes(int a, int b) => Enumerable.Range(0, sheet.Height).Count(y => !sheet.Get(a, y).Equals(sheet.Get(b, y)));
        double within = Enumerable.Range(0, sheet.Width - 1).Average(x => Changes(x, x + 1));
        Assert.True(Changes(sheet.Width - 1, 0) < within * 2.2, $"{Changes(sheet.Width - 1, 0)} changes over the edge, {within:0.0} within");
    }
}
