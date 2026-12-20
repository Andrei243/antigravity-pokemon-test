using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The plain east of the capital (plan 46 · CP24, its third sitting): Route 13 out of Voioasa's east gate across the plain
/// to the coast, past the Crossroads Inn, through the salt brook's ford and the pass to Route 14's road, shut by the road
/// warden until the country is open; Route 12 from the crossroads north up its valley to Fierbătoarea, the field of mud
/// volcanoes. The land way to the coast beside the fisherman's boat.
/// </summary>
public partial class CarpathiaTests
{
    private static readonly string[] PlainTrainers =
    {
        "carpathia_hiker_petru", "carpathia_bug_catcher_matei", "carpathia_aroma_lady_lavinia", "carpathia_fisherman_grigore",
        "carpathia_hiker_vlad", "carpathia_ranger_victor", "carpathia_ranger_silvia",
    };

    [Fact]
    public void ThePlainsTrainersAndWildPokemonCarryTheLadderOnPastRoute11()
    {
        foreach (string id in PlainTrainers)
        {
            var record = TrainerDatabase.Get(id, Region.Folder);
            Assert.NotNull(record);
            Assert.All(record!.Party, p =>
            {
                Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species);
                // Past Route 11's trainers (10, 11) and under the second badge's cap
                Assert.InRange(p.Level, 14, 18);
            });
        }
        var map = Open.Value;
        foreach (string place in new[] { "carpathia_route_13", "carpathia_route_12", "fierbatoarea" })
        {
            var zones = map.Zones.Where(z => z.Place == place).ToList();
            Assert.NotEmpty(zones);
            foreach (var slot in zones.SelectMany(z => z.Slots))
            {
                var species = PokemonDatabase.Get(slot.Species);
                Assert.True(species != null && species.IsCarpathian, slot.Species);
                // Route 11's wild ones are 11 to 15; the plain's go on from 14 to 20
                Assert.InRange(slot.MinLevel, 14, 20);
                Assert.InRange(slot.MaxLevel, slot.MinLevel, 20);
            }
        }
        // The mud field is Namolel's
        Assert.Contains(map.Zones.Where(z => z.Place == "fierbatoarea").SelectMany(z => z.Slots), s => s.Species == "Namolel");
    }

    [Fact]
    public void TheEastGateIsShutUntilTheCountryIsOpen()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.Set("FLAG_CARPATHIA_PONY_LENT");
        story.SetVar("VAR_CARPATHIA_STORY", 5);
        var shut = CoastHost(story, null);
        Play(shut, "carpathia_route_13", "EastGate");
        Assert.NotEmpty(shut.Transcript);
        // Open when the fisherman's boat is: the professors have sent the player on
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        var open = CoastHost(story, null);
        Play(open, "carpathia_route_13", "EastGate");
        Assert.Empty(open.Transcript);
        Assert.Contains(Open.Value.Triggers, t => t.Name == "the_east_gate" && t.Script == "EastGate");
    }

    [Fact]
    public void ThePlainsGiftsAreGivenOnce()
    {
        foreach (var (file, script, item, count) in new[]
        {
            ("carpathia_route_13", "Innkeeper", "Fresh Water", 3),
            ("carpathia_route_13", "Farmer", "Oran Berry", 2),
            ("carpathia_route_12", "Gatherer", "Super Potion", 1),
            ("fierbatoarea", "MudBather", "Soft Sand", 1),
        })
        {
            var story = new StoryState();
            StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
            story.SetVar("VAR_CARPATHIA_STORY", 9);
            var first = CoastHost(story, null);
            Play(first, file, script);
            Assert.Equal(count, first.Bag.GetQuantity(ItemDatabase.Get(item)!));
            var again = CoastHost(story, null);
            Play(again, file, script);
            Assert.Equal(0, again.Bag.GetQuantity(ItemDatabase.Get(item)!));
            Assert.NotEmpty(again.Transcript);
        }
    }

    [Fact]
    public void TheCoastIsComeToOnFootFromTheCapitalAcrossThePlain()
    {
        var (_, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route_13_east_gate", "route_13_west", "route_13_crossroads", "route_13_inn", "route_13_toward_the_capital", "route_13_ford", "route_13_sunflowers", "route_13_pass", "route_12_south", "route_12_bend", "route_12_north", "fierbatoarea_way_in", "fierbatoarea_great_cone", "fierbatoarea_east" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        Assert.Equal("carpathia_route_13", map.AreaAt(map.Marker("route_13_ford")!.Pos)?.Key);
        Assert.Equal("carpathia_route_12", map.AreaAt(map.Marker("route_12_bend")!.Pos)?.Key);
        Assert.Equal("fierbatoarea", map.AreaAt(map.Marker("fierbatoarea_great_cone")!.Pos)?.Key);

        // The land way, both ways and with nothing granted: from the capital's square to the port's, and back
        var square = map.Marker("voioasa_square")!.Pos;
        var port = map.Marker("pescarusa_square")!.Pos;
        Assert.NotNull(Policy.Route(map, square, port));
        Assert.NotNull(Policy.Route(map, port, square));
        // ...and up the valley to the mud volcanoes
        Assert.NotNull(Policy.Route(map, map.Marker("route_13_crossroads")!.Pos, map.Marker("fierbatoarea_great_cone")!.Pos));
        // The plain's hills are never climbed: north of the road, south of it, and over the mud field's shelf
        Assert.False(walk.Reaches(OpenPos.FromMetres(800, 22, 520)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(800, 22, 730)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(760, 22, 310)));
    }
}
