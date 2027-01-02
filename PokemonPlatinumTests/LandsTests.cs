using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The fourteenth pass over the grid's regions (style guide, "Livelier land", "A region's own land", "On the heights" and
/// "Wet ground"): each region's green, tracks, earth and stone, what stands on its rock, its fences, signs and lamps, and what
/// rain leaves on the ground.
/// </summary>
public class LandsTests
{
    private const int T = GroundBaker.ArtTile;
    private static readonly string[] Regions = { "Kanto", "Johto", "Hoenn", "Unova", "Kalos", "Alola" };

    private static Map MapOf(string region) => MapDatabase.Get(region == "Alola" ? "Melemele" : region);
    private static int Apart(Color a, Color b) => Math.Abs(a.R - b.R) + Math.Abs(a.G - b.G) + Math.Abs(a.B - b.B);
    private static float Light(Color c) => c.R * 0.3f + c.G * 0.5f + c.B * 0.2f;

    // ------------------------------------------------------------------ the lands

    [Fact]
    public void EveryRegionButSinnohHasALandOfItsOwnToldApartAtAGlance()
    {
        Assert.Null(Lands.Of(MapDatabase.Get("Sinnoh")));
        Assert.Same(SeasonPalette.Default, Lands.GreenOf(MapDatabase.Get("Sinnoh"), null));
        var lands = Regions.Select(r => Lands.Of(MapOf(r))!).ToList();
        Assert.All(lands, Assert.NotNull);
        Assert.Equal(Lands.All.Count, lands.Distinct().Count());
        for (int i = 0; i < lands.Count; i++)
            for (int j = i + 1; j < lands.Count; j++)
            {
                // (no two have the same rock, and what is alike in one thing is unlike in another)
                Assert.True(Apart(lands[i].Stone[2], lands[j].Stone[2]) + Apart(lands[i].Path.Base, lands[j].Path.Base) >= 24, $"{lands[i].Key} and {lands[j].Key}");
                if (lands[i].Green is { } a && lands[j].Green is { } b) Assert.True(Apart(a.Grass, b.Grass) >= 12, $"{lands[i].Key} and {lands[j].Key}");
            }
        // A region with seasons is as green as its season
        Assert.Same(SeasonPalette.For(Season.Autumn), Lands.GreenOf(MapDatabase.Get("Unova"), Season.Autumn));
        // A room and a cave keep looks of their own
        Assert.Null(Lands.Of(MapDatabase.Get("PalletTown_PlayersHouse_1F")));
        Assert.Null(Lands.Of(MapDatabase.MapNames.Select(MapDatabase.Get).First(m => m.IsCave && m.IsStreamed)));
    }

    [Fact]
    public void ALandsStoneKeepsTheOrderOfTheFieldsShades()
    {
        foreach (var land in Lands.All)
        {
            Assert.Equal(Lands.Grey.Length, land.Stone.Length);
            for (int k = 1; k < land.Stone.Length; k++) Assert.True(Light(land.Stone[k]) > Light(land.Stone[k - 1]) + 15f, land.Key);
            // Each of the field's own shades is the land's, a shade between two lies between them, and alpha stays (it marks what glows)
            for (int k = 0; k < land.Stone.Length; k++) Assert.Equal(land.Stone[k], Lands.Stone(land, Lands.Grey[k]));
            var between = Lands.Stone(land, new Color(149, 139, 135, 204));
            Assert.InRange(Light(between), Light(land.Stone[1]), Light(land.Stone[2]));
            Assert.Equal(204, between.A);
        }
        Assert.Equal(new Color(168, 158, 150, 255), Lands.Stone(null, new Color(168, 158, 150, 255)));
    }

    [Fact]
    public void ARegionsGroundIsBakedInItsOwnColours()
    {
        foreach (string region in Regions)
        {
            var map = MapOf(region);
            var land = Lands.Of(map)!;
            var (x, y) = Tiles(map).First(t => map.GetGroundTile(t.X, t.Y) == TileType.Path && Around(map, t.X, t.Y, 1, TileType.Path));
            var baked = PixelGround.Bake(map, new TileWindow(x, y, 1, 1), 2, true, out _);
            int own = 0, fields = 0;
            for (int py = 0; py < T; py++)
                for (int px = 0; px < T; px++)
                {
                    var c = baked.Get(px, py);
                    if (c.Equals(land.Path.Base) || c.Equals(land.Path.Worn) || c.Equals(land.Path.Light)) own++;
                    if (c.Equals(new Color(222, 204, 160, 255))) fields++;
                }
            Assert.True(own > T * T / 3, $"{region}: {own} texels of its own track at {x},{y}");
            Assert.Equal(0, fields);
        }
    }

    [Fact]
    public void TheGroundIsTheSameWhicheverChunkItIsBakedWith()
    {
        // By the water, where a region's stones lie round the shore
        foreach (string region in new[] { "Johto", "Hoenn", "Kalos" })
        {
            var map = MapOf(region);
            var (x, y) = Tiles(map).First(t => t.X > 40 && t.Y > 40 && map.GetGroundTile(t.X, t.Y) == TileType.Path && Enumerable.Range(2, 4).Any(d => new[] { (d, 0), (-d, 0), (0, d), (0, -d) }.Any(o => map.InBounds(t.X + o.Item1, t.Y + o.Item2) && GroundBaker.IsWaterAt(map, t.X + o.Item1, t.Y + o.Item2))));
            var wide = PixelGround.Bake(map, new TileWindow(x - 4, y - 4, 10, 10), 2, true, out _);
            var close = PixelGround.Bake(map, new TileWindow(x - 1, y - 1, 2, 2), 2, true, out _);
            for (int py = 0; py < 2 * T; py++) for (int px = 0; px < 2 * T; px++) Assert.Equal(wide.Get(px + 3 * T, py + 3 * T), close.Get(px, py));
        }
    }

    // ------------------------------------------------------------------ the heights

    [Fact]
    public void ThingsOfThePlaceStandOnlyOnRockThatHidesNobody()
    {
        var seen = new HashSet<Heights.Thing>();
        foreach (string region in Regions.Append("Sinnoh"))
        {
            var map = MapOf(region);
            var own = Heights.Of(RegionDatabase.RegionOfMap(map.Name)!.Id)!;
            int standing = 0;
            foreach (var (x, y) in Tiles(map))
            {
                if (!Crags.IsTop(map, x, y) || Heights.On(map, own, x, y) is not { } it) continue;
                standing++;
                seen.Add(it.Thing);
                Assert.Contains(it.Thing, own);
                Assert.Equal(it, Heights.On(map, own, x, y));
                Assert.True(map.IsSolid(x, y) && map.IsSolid(x - 1, y) && map.IsSolid(x + 1, y));
                for (int up = 1; up <= 4; up++) for (int side = -1; side <= 1; side++) Assert.True(!map.InBounds(x + side, y - up) || map.IsSolid(x + side, y - up), $"{region} {x},{y}");
                // (its foot is seen: nothing drawn higher right before it)
                Assert.True(!map.InBounds(x, y + 1) || Relief.At(map, x + 0.5f, y + 1.5f) <= Relief.At(map, x + 0.5f, y + 0.5f) + 0.06f, $"{region} {x},{y}");
            }
            Assert.True(standing >= 3, $"{region}: {standing}");
        }
        Assert.Equal(Heights.Cells, seen.Count);
        Assert.Null(Heights.Of("galar"));
    }

    [Fact]
    public void EveryThingHasItsPictureWithItsFootOnTheGround()
    {
        var sheet = Heights.Sheet();
        Assert.Equal((Heights.Cell * Heights.Cells, Heights.CellTall), (sheet.Width, sheet.Height));
        for (int k = 0; k < Heights.Cells; k++)
        {
            int painted = 0, foot = 0, sides = 0;
            for (int y = 0; y < Heights.CellTall; y++)
                for (int x = 0; x < Heights.Cell; x++)
                {
                    if (!sheet.IsOpaque(k * Heights.Cell + x, y)) continue;
                    painted++;
                    if (y >= Heights.CellTall - 3) foot++;
                    if (x is 0 or Heights.Cell - 1) sides++;
                }
            Assert.True(painted > 120 && foot > 0, $"{(Heights.Thing)k}: {painted} texels, {foot} at its foot");
            Assert.True(sides <= 6, $"{(Heights.Thing)k} runs over its cell's side");
        }
    }

    // ------------------------------------------------------------------ fences, signs, lamps

    [Fact]
    public void EachRegionHasItsOwnFenceSignAndLamp()
    {
        var fences = Regions.Select(r => OutdoorProps.FenceOf(Architecture.Timber, Lands.Of(MapOf(r)))).ToList();
        Assert.Equal(fences.Count, fences.Distinct().Count());
        Assert.Equal(OutdoorProps.FenceOf(Architecture.Timber), OutdoorProps.FenceOf(Architecture.Timber, null));
        var signs = new HashSet<string>();
        var lamps = new HashSet<string>();
        foreach (string? land in Regions.Select(r => (string?)Lands.Of(MapOf(r))!.Key).Append(null))
        {
            var sign = new PixelCanvas(30, 30);
            OutdoorProps.PaintSignpost(sign, land);
            signs.Add(Print(sign));
            var lamp = new PixelCanvas(OutdoorProps.LampSize(land).Wide, OutdoorProps.LampHeight);
            OutdoorProps.PaintLamp(lamp, land);
            lamps.Add(Print(lamp));
            // It has glass that lights after dark, a foot on the ground, and its light is where it is said to be
            var lit = Enumerable.Range(0, lamp.Height).Where(y => Enumerable.Range(0, lamp.Width).Any(x => lamp.Get(x, y).A == ArtSheet.PublicLight)).ToList();
            Assert.True(lit.Count > 0, land);
            Assert.InRange(OutdoorProps.LampSize(land).Glow, lit.Min() - 1, lit.Max() + 1);
            Assert.Contains(Enumerable.Range(0, lamp.Width), x => lamp.IsOpaque(x, lamp.Height - 1));
        }
        // (Kanto keeps the field's own sign and lamp)
        Assert.Equal(Regions.Length, signs.Count);
        Assert.Equal(Regions.Length, lamps.Count);
    }

    private static string Print(PixelCanvas c) => string.Join(",", Enumerable.Range(0, c.Width * c.Height).Select(i => c.Get(i % c.Width, i / c.Width)).Select(p => p.A == 0 ? "-" : $"{p.R:x2}{p.G:x2}{p.B:x2}"));

    [Fact]
    public void ALampsLightIsGoldenOverPalePavingAndTheSameAsEverElsewhere()
    {
        var level = new Color(200, 200, 200, 255);
        var plain = new KitBuilder(new ArtSheet(), 1f);
        Assert.Equal(level, plain.LightOn(Vector3.Zero, level));
        var town = new KitBuilder(new ArtSheet(), 1f) { OnPale = (x, _) => x > 5f };
        Assert.Equal(level, town.LightOn(Vector3.Zero, level));
        var gold = town.LightOn(new Vector3(6f, 0f, 0f), level);
        Assert.True(gold.R < level.R && gold.R > gold.G && gold.G > gold.B);
    }

    // ------------------------------------------------------------------ rain

    [Fact]
    public void RainLeavesPoolsOnlyWhereItRainsAndOnLevelGround()
    {
        var map = MapDatabase.Get("Sinnoh");
        var pools = new List<(int X, int Y)>();
        var b = map.AreaBounds("route_215")!.Value;
        for (int y = b.Y; y < b.Y + b.Height; y++)
            for (int x = b.X; x < b.X + b.Width; x++)
            {
                if (WetGround.On(map, x, y) is not { } p) continue;
                Assert.False(map.IsSolid(x, y));
                Assert.InRange(p.Shape, 0, 3);
                Assert.True(p.Size is 1f or 2f);
                if (WetGround.Rains(map, x, y)) pools.Add((x, y));
            }
        Assert.True(pools.Count > 5, $"{pools.Count} pools on Route 215");
        // Pools, rings and nothing else by day; the same at the same moment; none where the sky is clear, and none in a photo's fair weather
        var (px, py) = pools[pools.Count / 2];
        List<WildQuad> At(float hour, FieldWeather? borrowed = null, float x = 0, float z = 0, params (float, float)[] lamps)
        {
            var into = new List<WildQuad>();
            WetGround.Quads(new WildMoment(map, x, z, hour, FieldWeather.Rain, 100.25, null, (_, _) => 0f), borrowed, lamps, into);
            return into;
        }
        var day = At(12f, null, px, py);
        Assert.NotEmpty(day);
        Assert.Equal(day, At(12f, null, px, py));
        Assert.All(day, q => Assert.True(q.Flat && q.Cell is >= WildlifeArt.Pools and < WildlifeArt.Pools + 4 or >= WildlifeArt.Ring and < WildlifeArt.Ring + 3));
        Assert.InRange(day.Count, 1, 120);
        Assert.Empty(At(12f, FieldWeather.Clear, px, py));
        // After dark a lamp's light is drawn out over the wet
        Assert.DoesNotContain(At(12f, null, px, py, (px, py)), q => q.Cell >= WildlifeArt.Shine);
        Assert.Contains(At(23f, null, px, py, (px, py)), q => q.Cell >= WildlifeArt.Shine);
        // Whoever stands in the middle of a pool is mirrored in it, and nobody well outside one
        var pool = WetGround.On(map, px, py)!.Value;
        Assert.True(WetGround.ReachOf(map, new Vector3(pool.X, 0f, pool.Z)) is > 0f and < 1f);
        Assert.Null(WetGround.ReachOf(map, new Vector3(pool.X, 0f, pool.Z), FieldWeather.Clear));
    }

    [Fact]
    public void AlolasRoute17IsUnderRain()
    {
        // (its file says "Rain", as the game's own weather is called, where the original's say "Raining")
        Assert.Equal(FieldWeather.Rain, Weathers.Of("Rain"));
        Assert.Equal(FieldWeather.Ash, Weathers.Of("Ash"));
        var map = MapDatabase.Get("Ulaula");
        var b = map.AreaBounds("ulaula_route_17")!.Value;
        Assert.Contains(Tiles(map), t => map.AreaAt(t.X, t.Y)?.Key == "ulaula_route_17" && map.WeatherAt(t.X, t.Y) == FieldWeather.Rain);
        Assert.True(b.Width > 0);
    }

    // ------------------------------------------------------------------ Unova's wild places, Lavaridge's sand

    [Fact]
    public void WildPlacesAreNotPavedAndCatwalksAreBoards()
    {
        var map = MapDatabase.Get("Unova");
        foreach (var (x, y) in Tiles(map))
        {
            var ground = map.GetGroundTile(x, y);
            if (ground == TileType.Paving) Assert.False(map.AreaAt(x, y)?.Key is "reversal_mountain" or "giant_chasm_3" or "giant_chasm_4", $"{x},{y}");
            if (map.DeckAt(x, y) != null) Assert.False(ground is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Tree, $"{x},{y}");
        }
    }

    [Fact]
    public void LavaridgesHotSandLiesLevel()
    {
        var map = MapDatabase.Get("Hoenn");
        var b = map.AreaBounds("lavaridge_town")!.Value;
        // The two baths at the town's 3, 9 and 5, 9, a level up in the original for whoever lies in them
        foreach (int at in new[] { 3, 5 })
        {
            float sand = Relief.At(map, b.X + at + 0.5f, b.Y + 9.5f);
            for (int side = -1; side <= 1; side += 2) Assert.Equal(sand, Relief.At(map, b.X + at + side + 0.5f, b.Y + 10.5f), 0.01f);
        }
    }

    private static IEnumerable<(int X, int Y)> Tiles(Map map)
    {
        for (int y = 0; y < map.Height; y++) for (int x = 0; x < map.Width; x++) yield return (x, y);
    }

    private static bool Around(Map map, int x, int y, int reach, TileType what)
    {
        for (int dy = -reach; dy <= reach; dy++) for (int dx = -reach; dx <= reach; dx++) if (!map.InBounds(x + dx, y + dy) || map.GetGroundTile(x + dx, y + dy) != what) return false;
        return true;
    }
}
