using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The thirteenth pass over the grid's regions (style guide, "Livelier land", "Seas, lakes and beaches", "Great bridges" and
/// "Paving"): what each body of water is and what lies under it, the beaches the waves wash over, and Unova's bridges, puddles
/// and streets.
/// </summary>
public class WatersTests
{
    private const int T = GroundBaker.ArtTile;

    private static Map Hoenn => MapDatabase.Get("Hoenn");
    private static Map Sinnoh => MapDatabase.Get("Sinnoh");

    private static (int Current, bool Beach, WaterKind Kind, int Band, int Bed) Read(Color c) => (c.G >> 5, (c.G >> 3 & 1) == 1, (WaterKind)(c.G & 7), c.B >> 6, c.B & 63);

    // ------------------------------------------------------------------ the kinds

    [Fact]
    public void EachBodyOfWaterIsWhatItsPlaceMakesIt()
    {
        Assert.Equal(WaterKind.Tropic, Waters.KindAt(Hoenn, 620, 200));
        Assert.Equal(WaterKind.Sea, Waters.KindAt(Sinnoh, 640, 860));
        // The lakes are lakes, however large, and the one in snow country is a cold one
        foreach (string lake in new[] { "LakeVerity", "LakeValor" })
        {
            var map = MapDatabase.Get(lake);
            var kinds = Tiles(map).Where(t => map.IsDeepWater(t.X, t.Y)).Select(t => Waters.KindAt(map, t.X, t.Y)).Distinct().ToList();
            Assert.Equal(new[] { WaterKind.Fresh }, kinds);
        }
        // A cave's water and a room's stay as they were
        var cave = MapDatabase.MapNames.Select(MapDatabase.Get).First(m => m.IsCave && m.IsStreamed && Tiles(m).Any(t => m.IsDeepWater(t.X, t.Y)));
        Assert.All(Tiles(cave), t => Assert.Equal(WaterKind.Plain, Waters.KindAt(cave, t.X, t.Y)));
        // Sinnoh has both a sea and fresh water inland
        var here = Tiles(Sinnoh).Where(t => Sinnoh.IsDeepWater(t.X, t.Y)).GroupBy(t => Waters.KindAt(Sinnoh, t.X, t.Y)).ToDictionary(g => g.Key, g => g.Count());
        Assert.True(here[WaterKind.Sea] > 5000 && here[WaterKind.Fresh] > 300, string.Join(", ", here));
        Assert.DoesNotContain(WaterKind.Tropic, here.Keys);
    }

    private static IEnumerable<(int X, int Y)> Tiles(Map map)
    {
        for (int y = 0; y < map.Height; y++) for (int x = 0; x < map.Width; x++) yield return (x, y);
    }

    [Fact]
    public void HowFarOffTheShoreGrowsStepByStepAndLandIsNought()
    {
        var map = Hoenn;
        for (int y = 340; y < 372; y++)
            for (int x = 40; x < 100; x++)
            {
                float here = Waters.OffAt(map, x + 0.5f, y + 0.5f);
                Assert.InRange(here, 0f, Waters.MostOff);
                if (!GroundBaker.IsWaterAt(map, x, y) && !map.IsDeepWater(x, y)) Assert.Equal(0f, here);
                Assert.True(MathF.Abs(Waters.OffAt(map, x + 1.5f, y + 0.5f) - here) < 1.01f);
                Assert.InRange(Waters.BandAt(map, x * T, y * T), 0, Waters.Bands - 1);
            }
        // The open sea reaches the deepest step, and the shore none
        Assert.Contains(Tiles(map), t => t.X % 8 == 0 && t.Y % 8 == 0 && Waters.BandAt(map, t.X * T, t.Y * T) == Waters.Bands - 1);
    }

    // ------------------------------------------------------------------ what the mask carries

    [Fact]
    public void TheMaskHoldsEverythingInItsTwoChannels()
    {
        foreach (var kind in Enum.GetValues<WaterKind>())
            for (int current = 0; current <= 4; current++)
                foreach (bool beach in new[] { false, true })
                    for (int band = 0; band < Waters.Bands; band++)
                    {
                        int green = Waters.Green(current, beach, kind), blue = Waters.Blue(band, Waters.BedColours.Length - 1);
                        Assert.InRange(green, 0, 255);
                        Assert.InRange(blue, 0, 255);
                        Assert.Equal((current, beach, kind, band, Waters.BedColours.Length - 1), Read(new Color(0, green, blue, 255)));
                    }
    }

    [Fact]
    public void TheProgramKnowsTheSameKindsAndTheSameBed()
    {
        string source = File.ReadAllText(Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Graphics", "FieldShaders.cs"));
        List<Color> List(string name)
        {
            var body = Regex.Match(source, name + @"\[(\d+)\] = vec3\[\d+\]\((.*?)\);", RegexOptions.Singleline);
            Assert.True(body.Success, name);
            var found = Regex.Matches(body.Groups[2].Value, @"vec3\((\d+), (\d+), (\d+)\)").Select(m => new Color(int.Parse(m.Groups[1].Value), int.Parse(m.Groups[2].Value), int.Parse(m.Groups[3].Value), 255)).ToList();
            Assert.Equal(int.Parse(body.Groups[1].Value), found.Count);
            return found;
        }
        Assert.Equal(Waters.BedColours, List("beds"));
        var waters = List("waters");
        Assert.Equal(Enum.GetValues<WaterKind>().Length * 6, waters.Count);
        // Every kind darkens away from its shore, and a room's and a cave's water is the colour it always was
        for (int kind = 0; kind < waters.Count; kind += 6)
            for (int band = 1; band < 6; band++) Assert.True(Light(waters[kind + band]) <= Light(waters[kind + band - 1]));
        Assert.Equal(new[] { new Color(116, 184, 232, 255), new Color(76, 146, 214, 255), new Color(58, 118, 190, 255) }, waters.Take(3));
    }

    private static int Light(Color c) => c.R * 3 + c.G * 5 + c.B * 2;

    // ------------------------------------------------------------------ the bed

    [Fact]
    public void WhatLiesOnTheBedIsDrawnWhole()
    {
        foreach (var kind in Enum.GetValues<WaterKind>())
        {
            var (gathered, alone, share) = Waters.Beds(kind);
            Assert.InRange(share, 0f, 0.4f);
            Assert.Equal(kind is WaterKind.Plain or WaterKind.Marsh or WaterKind.Abyss, gathered.Length == 0);
            foreach (var what in gathered.Concat(alone))
            {
                Assert.All(what.Rows, r => Assert.Equal(what.Width, r.Length));
                Assert.All(what.Rows, r => Assert.Matches("^[.dmls]+$", r));
                Assert.InRange(what.Width, 4, 22);
                Assert.InRange(what.Height, 3, 10);
                Assert.InRange(Math.Max(what.Dark, Math.Max(what.Mid, what.Light)), 1, Waters.BedColours.Length - 1);
            }
        }
    }

    private static PixelCanvas MaskOf(Map map, TileWindow at)
    {
        PixelGround.Bake(map, at, PixelGround.ChunkPad, worldSeeds: true, out var mask);
        return mask!;
    }

    [Fact]
    public void AWarmSeasShoreHasCoralUnderItAndNothingLiesAtTheWatersEdge()
    {
        // Route 106's beach
        var mask = MaskOf(Hoenn, new TileWindow(44, 344, 32, 24));
        int things = 0, swash = 0, sea = 0;
        for (int y = 0; y < mask.Height; y++)
            for (int x = 0; x < mask.Width; x++)
            {
                var c = mask.Get(x, y);
                if (c.A == 255)
                {
                    sea++;
                    var (_, _, _, _, bed) = Read(c);
                    if (bed is > 0 and < 26) { things++; Assert.True(c.R >= 3 * PixelGround.MaskScale, $"{x},{y}"); }
                }
                else if (c.A != 0)
                {
                    // The sand a wave washes over: never more than its reach from the water
                    Assert.Equal(PixelGround.SwashAlpha, c.A);
                    Assert.InRange(c.R / PixelGround.MaskScale, 0, PixelGround.SwashReach);
                    swash++;
                }
            }
        Assert.InRange(things / (float)sea, 0.01f, 0.3f);
        Assert.True(swash > 2000, swash.ToString());
    }

    [Fact]
    public void AChunkOfTheShoreIsTheSameHoweverMuchIsBakedWithIt()
    {
        foreach (var (map, x, y) in new[] { (Hoenn, 44, 344), (Hoenn, 206, 330), (Sinnoh, 164, 868) })
        {
            var whole = MaskOf(map, new TileWindow(x, y, 24, 16));
            var part = MaskOf(map, new TileWindow(x + 8, y + 4, 10, 8));
            for (int py = 0; py < part.Height; py++)
                for (int px = 0; px < part.Width; px++) Assert.Equal(whole.Get(px + 8 * T, py + 4 * T), part.Get(px, py));
        }
    }

    [Fact]
    public void ABeachRunsDownIntoTheSeaAndALakesSandDoesNot()
    {
        Assert.True(Waters.IsBeach(Hoenn, 56, 352) || Tiles(Hoenn).Any(t => t.X is > 40 and < 80 && t.Y is > 340 and < 372 && Waters.IsBeach(Hoenn, t.X, t.Y)));
        var verity = MapDatabase.Get("LakeVerity");
        Assert.DoesNotContain(Tiles(verity), t => Waters.IsBeach(verity, t.X, t.Y));
        foreach (var (x, y) in Tiles(Hoenn).Where(t => (t.X * 7 + t.Y) % 5 == 0))
            if (Waters.IsBeach(Hoenn, x, y)) Assert.Equal(TileType.Sand, Hoenn.GetGroundTile(x, y));
    }

    [Fact]
    public void FloesLieOnlyInSnowCountry()
    {
        Assert.DoesNotContain(Tiles(Hoenn).Where(t => (t.X + t.Y) % 3 == 0), t => Waters.HasFloe(Hoenn, t.X, t.Y));
        foreach (var (x, y) in Tiles(Sinnoh))
            if (GroundBaker.IsWaterAt(Sinnoh, x, y) && Waters.HasFloe(Sinnoh, x, y)) Assert.True(Sinnoh.AreaAt(x, y)?.Snowbound == true || Waters.KindAt(Sinnoh, x, y) == WaterKind.Cold);
        var art = NatureArt.Floes();
        Assert.Equal((96, 32), (art.Width, art.Height));
        for (int k = 0; k < 3; k++)
        {
            int clear = 0, ice = 0;
            for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) if (art.Get(k * 32 + x, y).A == 0) clear++; else ice++;
            Assert.True(clear > 200 && ice > 200, k.ToString());
        }
    }

    // ------------------------------------------------------------------ Unova

    [Theory]
    [InlineData("DriftveilDrawbridge", true, 9)]
    [InlineData("MarvelousBridge", true, 7)]
    [InlineData("TubelineBridge", false, 18)]
    public void AGreatBridgeCarriesARoadBetweenItsTowers(string name, bool eastWest, int least)
    {
        var map = MapDatabase.Get(name);
        Assert.NotNull(GreatBridges.Of(map));
        var deck = GreatBridges.DeckOf(map);
        Assert.Equal(eastWest, deck.EastWest);
        Assert.InRange(deck.Width, least - 2, least + 2);
        // There is the sea on both sides of it, well under it
        int x = eastWest ? map.Width / 2 : deck.First - 1, y = eastWest ? deck.First - 1 : map.Height / 2;
        Assert.Equal(TileType.Water, map.GetGroundTile(x, y));
        var steel = GreatBridges.SteelOf(GreatBridges.Of(map)!.Value);
        int wide = deck.Width * T;
        Assert.Equal(steel.Deep, GreatBridges.DeckAt(GreatBridges.Of(map)!.Value, 100, 0, wide));
        Assert.Equal(steel.Deep, GreatBridges.DeckAt(GreatBridges.Of(map)!.Value, 100, wide - 1, wide));
        Assert.NotEqual(steel.Base, GreatBridges.DeckAt(GreatBridges.Of(map)!.Value, 100, wide / 2, wide));
    }

    [Fact]
    public void EveryOtherBridgeKeepsItsBoards()
    {
        Assert.Null(GreatBridges.Of(Hoenn));
        Assert.Null(GreatBridges.Of(MapDatabase.Get("VillageBridge")));
    }

    [Fact]
    public void TheCablesAndArchesRunOnFromTileToTile()
    {
        int span = GreatBridges.Span * T;
        for (int a = 1; a < span; a++)
        {
            Assert.InRange(Math.Abs(GreatBridges.CableAt(a) - GreatBridges.CableAt(a - 1)), 0, 2);
            Assert.InRange(Math.Abs(GreatBridges.ArchAt(a, 160) - GreatBridges.ArchAt(a - 1, 160)), 0, 2);
        }
        Assert.InRange(Math.Abs(GreatBridges.CableAt(0) - GreatBridges.CableAt(span - 1)), 0, 1);
        foreach (var look in Enum.GetValues<GreatBridges.Look>())
            for (int tile = 0; tile < GreatBridges.Span; tile++)
            {
                var panel = new PixelCanvas(T, GreatBridges.TowerHeight);
                GreatBridges.PaintSpan(panel, look, tile);
                // The cable crosses every column, and only a span's two ends have a tower
                for (int x = 0; x < T; x++) Assert.True(panel.Get(x, GreatBridges.TowerHeight - 1 - GreatBridges.CableAt(tile * T + x)).A > 0);
                bool tower = Enumerable.Range(0, T).Any(x => panel.Get(x, 8).A > 0);
                Assert.Equal(tile is 0 or GreatBridges.Span - 1, tower);
            }
    }

    [Fact]
    public void WhatTheRainLeftInUnovasWoodsIsAPuddleAndNoPaving()
    {
        var map = MapDatabase.Get("Unova");
        var puddles = Tiles(map).Where(t => map.GetGroundTile(t.X, t.Y) == TileType.Puddle).ToList();
        Assert.Contains(puddles, t => map.AreaAt(t.X, t.Y)?.Key == "pinwheel_forest");
        Assert.Contains(puddles, t => map.AreaAt(t.X, t.Y)?.Key == "twist_mountain");
        Assert.All(puddles, t => Assert.False(map.IsSolid(t.X, t.Y)));
        // The Battle Frontier's walkways over its canals are paved as they were
        var frontier = MapDatabase.Get("BattleFrontier");
        Assert.DoesNotContain(Tiles(frontier), t => frontier.GetGroundTile(t.X, t.Y) == TileType.Puddle && frontier.BehaviourAt(t.X, t.Y) == TileBehavior.None);
    }

    [Fact]
    public void UnovaLaysLongSlabsAndTheGreatCitiesHaveLidsInTheirStreets()
    {
        Assert.Equal(Setts.Kind.Slabs, Setts.Of("Unova"));
        Assert.Equal(Setts.Kind.None, Setts.Of("Sinnoh"));
        var sheet = Setts.PaintLongSlabs();
        var colours = new HashSet<Color>();
        for (int y = 0; y < sheet.Height; y++) for (int x = 0; x < sheet.Width; x++) colours.Add(sheet.Get(x, y));
        Assert.InRange(colours.Count, 4, 5);

        int all = 0, steaming = 0;
        foreach (string region in new[] { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova" })
        {
            var map = MapDatabase.Get(region);
            foreach (var lid in TownGround.Of(map).Lids)
            {
                all++;
                if (lid.Steams) steaming++;
                for (int j = -1; j <= 1; j++)
                    for (int i = -1; i <= 1; i++) Assert.True(map.GetGroundTile(lid.X + i, lid.Y + j) == TileType.Paving && !map.IsSolid(lid.X + i, lid.Y + j), $"{region} {lid}");
            }
        }
        Assert.True(all > 20 && steaming > 5 && steaming < all, $"{all}, {steaming}");
        Assert.Null(TownGround.LidTexel(0, 0));
        Assert.NotNull(TownGround.LidTexel(TownGround.LidSize / 2, TownGround.LidSize / 2));
    }
}
