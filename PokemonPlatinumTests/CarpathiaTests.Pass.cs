using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The castle's pass (plan 46, Route 10; the user's word of 2026-12-28): from Cetatea Corbului's hamlet down through the
/// mountains to the capital, its foot kept by a warden until the country is open.
/// </summary>
public partial class CarpathiaTests
{
    private static readonly string[] PassTrainers =
    {
        "carpathia_bird_keeper_smaranda", "carpathia_hiker_nelu", "carpathia_psychic_ozana", "carpathia_picnicker_anca",
    };

    [Fact]
    public void ThePasssTrainersAndWildPokemonStandBetweenTheTerracesAndTheRidges()
    {
        foreach (string id in PassTrainers)
        {
            var record = TrainerDatabase.Get(id, Region.Folder);
            Assert.NotNull(record);
            Assert.All(record!.Party, p =>
            {
                Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species);
                Assert.InRange(p.Level, 18, 20);
            });
            Assert.Single(Open.Value.People, p => p.TrainerId == id);
        }
        var zones = Open.Value.Zones.Where(z => z.Place == "carpathia_route_10").ToList();
        Assert.Equal(4, zones.Count);
        foreach (var slot in zones.SelectMany(z => z.Slots))
        {
            var species = PokemonDatabase.Get(slot.Species);
            Assert.True(species != null && species.IsCarpathian, slot.Species);
            Assert.InRange(slot.MinLevel, 16, 20);
            Assert.InRange(slot.MaxLevel, slot.MinLevel, 20);
        }
        // Six that lived nowhere in the wild before
        foreach (string first in new[] { "Lanita", "Stejarel", "Zimbrel", "Turnulet", "Strigoias", "Naiet" })
            Assert.Contains(zones.SelectMany(z => z.Slots), s => s.Species == first);
    }

    [Fact]
    public void ThePasssFootIsShutUntilTheCountryIsOpen()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 5);
        var shut = CoastHost(story, null);
        Play(shut, "carpathia_route_10", "PassGate");
        Assert.NotEmpty(shut.Transcript);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        var open = CoastHost(story, null);
        Play(open, "carpathia_route_10", "PassGate");
        Assert.Empty(open.Transcript);

        // The trigger stands across the whole of the foot: with it in the way nobody comes from the city to the pass
        var gate = Assert.Single(Open.Value.Triggers, t => t.Name == "the_pass_gate");
        Assert.Equal("PassGate", gate.Script);
        var (_, walked) = Walked.Value;
        var walk = walked["Carpathia"];
        for (int x = 30; x <= 160; x++)
            if (walk.Reaches(TopAt(Open.Value, x, 488))) Assert.InRange(x * 1000, gate.Shape.Min.X, gate.Shape.Max.X);
        Assert.True(gate.Shape.Min.Y <= 0 && gate.Shape.Max.Y >= 40_000);
        // Whoever is turned back stands on the city's side of it
        Assert.True(Open.Value.Marker("route_10_turned_back")!.Pos.Z > gate.Shape.Max.Z);
    }

    [Fact]
    public void ThePasssGiftsAreGivenOnce()
    {
        foreach (var (script, item, count) in new[] { ("Shepherd", "Moomoo Milk", 1), ("TollKeeper", "Spell Tag", 1), ("PlumLady", "Leppa Berry", 2) })
        {
            var story = new StoryState();
            StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
            story.SetVar("VAR_CARPATHIA_STORY", 9);
            var first = CoastHost(story, null);
            Play(first, "carpathia_route_10", script);
            Assert.Equal(count, first.Bag.GetQuantity(ItemDatabase.Get(item)!));
            var again = CoastHost(story, null);
            Play(again, "carpathia_route_10", script);
            Assert.Equal(0, again.Bag.GetQuantity(ItemDatabase.Get(item)!));
            Assert.NotEmpty(again.Transcript);
        }
    }

    [Fact]
    public void TheCastleLeadsDownToTheCapitalOnFootAndTheMountainsRoundThePassAreNotClimbed()
    {
        var (_, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route_10_top", "route_10_pasture", "route_10_lookout", "route_10_bends", "route_10_beeches", "route_10_toll_gate", "route_10_toll_gate_south", "route_10_plum_meadow", "route_10_mouth", "route_10_gate", "route_10_turned_back" })
        {
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
            Assert.Equal("carpathia_route_10", map.AreaAt(map.Marker(marker)!.Pos)?.Key);
        }
        var hamlet = map.Marker("cetatea_square")!.Pos;
        var capital = map.Marker("voioasa_square")!.Pos;
        Assert.NotNull(Policy.Route(map, hamlet, capital));
        Assert.NotNull(Policy.Route(map, capital, hamlet));
        // The mountains either side, and the hills over the plum meadow and behind the palace
        // (each asked at the ground's own height there, or it would ask nothing)
        foreach (var (x, z) in new[] { (212.0, 300.0), (84, 322), (190, 436), (150, 482), (200, 340), (108, 340) })
            Assert.False(walk.Reaches(TopAt(map, x, z)), $"({x}, {z}) is come to");
        // The toll gate's walls end in the rock: its line is crossed by the arch alone
        for (double x = 116; x <= 172; x += 0.5)
            if (x < 138.7 || x > 141.7) Assert.False(walk.Reaches(TopAt(map, x, 362)), $"the toll gate is walked round at x {x}");
    }

    /// <summary>The highest ground at a column, walked or not.</summary>
    private static OpenPos TopAt(OpenMap map, double x, double z)
    {
        lock (OpenRegions.Reading) return OpenPos.FromMetres(x, map.Ground.Footing(x, z, 1000, -1000, walkableOnly: false)!.Value.Y, z);
    }
}
