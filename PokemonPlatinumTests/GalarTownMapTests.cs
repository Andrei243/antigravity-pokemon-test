using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Galar's Town Map, Fly's places, the area page's habitats and the Isle of Armor's Pokédex (plan 33 · GL8, its second
/// session): two open maps, each a bake of its own, on one grid, and the Crown Tundra the third since GL9.
/// </summary>
public class GalarTownMapTests
{
    private static Region Region => RegionDatabase.Get(RegionDatabase.Galar)!;
    private static readonly Lazy<Dictionary<string, OpenMap>> Maps = new(() => OpenRegions.Load(Region).ToDictionary(m => m.Name));

    [Fact]
    public void EveryOpenMapLiesOnOneGridAndFlyLandsOnEachTownsMarker()
    {
        var map = RegionMap.Of("galar")!;
        Assert.Same(map, RegionMap.ForMap("Galar"));
        Assert.Same(map, RegionMap.ForMap("IsleOfArmor"));
        Assert.Same(map, RegionMap.ForMap("CrownTundra"));
        Assert.Equal(new[] { "CrownTundra", "Galar", "IsleOfArmor" }, map.Overworlds.Keys.OrderBy(k => k));
        // Each lies inside the grid, and neither on the other
        var taken = new HashSet<(int, int)>();
        foreach (var (name, at) in map.Overworlds)
        {
            var (_, _, columns, rows) = RegionMapArt.OpenBoundsOf(Maps.Value[name].Land!);
            Assert.InRange(at.X + columns, 1, map.Columns);
            Assert.InRange(at.Y + rows, 1, map.Rows);
            for (int y = 0; y < rows; y++) for (int x = 0; x < columns; x++) Assert.True(taken.Add((at.X + x, at.Y + y)), $"{name} lies over the other at {x},{y}");
        }
        // Every area of both has a block, and every marker's cell on the isle its own area's or a neighbour's across a border
        foreach (var open in Maps.Value.Values)
            Assert.All(open.Areas, a => Assert.Contains(map.Blocks, b => b.Area.Key == a.Key));
        var spawns = SpawnLocations.In(RegionDatabase.Galar);
        Assert.Equal(spawns.Count, map.FlySpots.Count);
        foreach (var spot in map.FlySpots)
        {
            var town = spawns.Single(s => s.Id == spot.Spawn);
            var open = Maps.Value[town.Map];
            var marker = open.Marker(spot.Marker!);
            Assert.NotNull(marker);
            Assert.Equal(town.Area, open.AreaAt(marker!.Pos)?.Key);
            var (x, y) = RegionMapArt.OpenCellOf(open.Land!, marker.Pos);
            var at = map.Overworlds[town.Map];
            Assert.Contains((at.X + x, at.Y + y), spot.Cells);
            Assert.Equal(marker, GameEngine.FlyLandingIn(open, map, town.Id)!.Value.Marker);
        }
        var story = new StoryState();
        story.Set("FLAG_FIRST_ARRIVAL_ARMOR_FIELDS_OF_HONOR");
        Assert.Equal(new[] { "armor_fields_of_honor" }, new TownMapState(map, story).Spots.Where(s => s.Open).Select(s => s.Town.Area));
    }

    [Fact]
    public void TheIslesWildPokemonAreOnGalarsAreaPage()
    {
        var map = RegionMap.Of("galar")!;
        var (file, _) = OpenHabitats.FileOf("galar", map);
        Assert.Contains(file.Areas, a => a.Key == "galar_route_1");
        Assert.Contains(file.Areas, a => a.Key == "armor_challenge_road" && a.Day!.Contains("Mienfoo"));
        Assert.Contains(file.Areas, a => a.Key == "armor_warm_up_tunnel" && a.Cells.Length > 0);
        Assert.Contains(file.Areas, a => a.Key == "tundra_lakeside_cave" && a.Cells.Length > 0);
        Assert.All(file.Areas, a => Assert.False(string.IsNullOrEmpty(a.Cells), a.Key));
        Assert.NotNull(OpenHabitats.For("galar"));
        // A region of one folder is read as it was
        Assert.All(OpenHabitats.FileOf("paldea", RegionMap.Of("paldea")!).File.Areas, a => Assert.DoesNotContain("armor", a.Key));
    }

    [Fact]
    public void TheIslesPokedexIsHandedOverByTheStoryAndNeverByTheCrossing()
    {
        const string isle = "isle-of-armor";
        var pokedex = new Pokedex();
        var story = new StoryState();
        pokedex.Enter(Region);
        pokedex.EnterLater(Region, story.Has);
        Assert.Equal(new[] { "galar" }, Region.Dexes);
        Assert.DoesNotContain(isle, pokedex.Dexes);
        story.Set("FLAG_GALAR_ISLE_POKEDEX");
        pokedex.EnterLater(Region, story.Has);
        pokedex.EnterLater(Region, story.Has);
        Assert.Single(pokedex.Dexes, d => d == isle);
        Assert.True(pokedex.Dexes.ToList().IndexOf(isle) == pokedex.Dexes.ToList().IndexOf("galar") + 1);
        Assert.Equal(211, Pokedex.Entries(isle).Count);
        Assert.Equal(RegionDatabase.Galar, Pokedex.RegionOf(isle)!.Id);
        // Its words, and a diploma of its own that Galar's doesn't wait for
        foreach (string path in new[] { "mode", "modeName", "diploma", "diploma.line" })
            Assert.NotEqual($"pokedex.{path}.isleofarmor", Text.Of($"pokedex.{path}.isleofarmor"));
        Assert.Equal(new[] { isle }, Pokedex.DiplomaDexes(isle));
        Assert.Equal(new[] { "galar" }, Pokedex.DiplomaDexes("Galar"));
        // Mustard hands it over with the first trial, and a save keeps it
        Assert.Contains("FLAG_GALAR_ISLE_POKEDEX", ScriptLibrary.Default.FlagsWritten);
        var again = new Pokedex();
        again.Restore(false, Array.Empty<string>(), pokedex.Entered);
        Assert.Contains(isle, again.Dexes);
    }

    /// <summary>
    /// What the isle's own Pokédex has that nothing in Galar gives yet: a session that gives one takes it off, as
    /// <see cref="GalarSpeciesTests.Owed"/> is kept.
    /// </summary>
    [Fact]
    public void EverySpeciesOfTheIslesPokedexCanBeHadInGalarButWhatIsOwed()
    {
        var dex = Pokedex.Entries("isle-of-armor").Select(e => e.Species.Name).ToList();
        var problems = RegionSpeciesCheck.Problems(SpeciesSources.Of(RegionDatabase.Galar), dex, Owed);
        Assert.True(problems.Count == 0, string.Join("\n", problems));
    }

    private static readonly Dictionary<string, string> Owed = new();
}
