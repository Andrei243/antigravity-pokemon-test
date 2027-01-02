using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// West of the home village (plan 46 · CP24, its fourth sitting): Route 15 out of Vatra Nucului along the great river's
/// north bank and over the old stone bridge, shut by the river warden until the country is open; and Porțile de Aramă,
/// the gorge where the river comes in, a king's face carved in its north cliff.
/// </summary>
public partial class CarpathiaTests
{
    private static readonly string[] GorgeTrainers =
    {
        "carpathia_fisherman_sandu", "carpathia_bird_keeper_dorina", "carpathia_picnicker_ilinca",
        "carpathia_hiker_toader", "carpathia_ranger_mirela",
    };

    [Fact]
    public void TheRiverRoadsTrainersAndWildPokemonCarryTheLadderOnPastThePlain()
    {
        foreach (string id in GorgeTrainers)
        {
            var record = TrainerDatabase.Get(id, Region.Folder);
            Assert.NotNull(record);
            Assert.All(record!.Party, p =>
            {
                Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species);
                // Past the plain's trainers (14 to 18) and under the second badge's cap
                Assert.InRange(p.Level, 18, 22);
            });
        }
        var map = Open.Value;
        foreach (var (place, low, high) in new[] { ("carpathia_route_15", 16, 20), ("portile_de_arama", 18, 22) })
        {
            var zones = map.Zones.Where(z => z.Place == place).ToList();
            Assert.NotEmpty(zones);
            foreach (var slot in zones.SelectMany(z => z.Slots))
            {
                var species = PokemonDatabase.Get(slot.Species);
                Assert.True(species != null && species.IsCarpathian, slot.Species);
                Assert.InRange(slot.MinLevel, low, high);
                Assert.InRange(slot.MaxLevel, slot.MinLevel, high);
            }
        }
        // The gorge's walls are the vultures' and the bats'
        var gorge = map.Zones.Where(z => z.Place == "portile_de_arama").SelectMany(z => z.Slots).ToList();
        Assert.Contains(gorge, s => s.Species == "Zaganul");
        Assert.Contains(gorge, s => s.Species == "Liliacel");
    }

    [Fact]
    public void TheWestGateIsShutUntilTheCountryIsOpen()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 5);
        var shut = CoastHost(story, null);
        Play(shut, "carpathia_route_15", "WestGate");
        Assert.NotEmpty(shut.Transcript);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        var open = CoastHost(story, null);
        Play(open, "carpathia_route_15", "WestGate");
        Assert.Empty(open.Transcript);
        var gate = Assert.Single(Open.Value.Triggers, t => t.Name == "the_west_gate");
        Assert.Equal("WestGate", gate.Script);
        // It spans the route from wall to wall (the area runs z 686 to 800) and stands higher than any bank, so nobody walks round it
        Assert.True(gate.Shape.Min.Z <= 686_000 && gate.Shape.Max.Z >= 800_000, $"the gate spans z {gate.Shape.Min.Z} to {gate.Shape.Max.Z}");
        Assert.True(gate.Shape.Min.Y <= 0 && gate.Shape.Max.Y >= 30_000);
        // The turned-back marker stands east of the gate, toward the village, and still on Route 15
        var back = Open.Value.Marker("route_15_turned_back")!.Pos;
        Assert.Equal("carpathia_route_15", Open.Value.AreaAt(back)?.Key);
    }

    [Fact]
    public void TheRiverRoadsGiftsAreGivenOnce()
    {
        foreach (var (file, script, item, count) in new[]
        {
            ("carpathia_route_15", "Fisherwoman", "Great Ball", 1),
            ("portile_de_arama", "Stonecarver", "Hard Stone", 1),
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
    public void TheMudFieldsVentsAndTheGorgesFaceHaveAnAirOfTheirOwn()
    {
        var map = Open.Value;
        string PlaceOf(OpenAirSpot a) => map.AreaAt(a.At)?.Key ?? "";
        // A vent on each of the five craters, over its ground and within a metre of it
        var vents = map.AirSpots.Where(a => a.Kind == OpenAirKind.Steam).ToList();
        Assert.Equal(5, vents.Count);
        foreach (var vent in vents)
        {
            Assert.Equal("fierbatoarea", PlaceOf(vent));
            (double Y, int Triangle)? ground;
            lock (OpenRegions.Reading) ground = map.Ground.Footing(vent.At.MetresX, vent.At.MetresZ, vent.At.MetresY + 3, vent.At.MetresY - 3, walkableOnly: false);
            Assert.True(ground != null, $"{vent.Name} stands over no ground");
            Assert.InRange(vent.At.MetresY - ground!.Value.Y, -0.2, 1.0);
        }
        // The vultures circle the face and the way in, and the morning sun lies on the face
        Assert.Equal(2, map.AirSpots.Count(a => a.Kind == OpenAirKind.Vultures));
        var sun = Assert.Single(map.AirSpots, a => a.Kind == OpenAirKind.MorningLight);
        var face = map.Marker("portile_face")!.Pos;
        Assert.InRange(Math.Abs(sun.At.X - face.X), 0, 2_000);
        Assert.All(map.AirSpots.Where(a => a.Kind is OpenAirKind.Vultures or OpenAirKind.MorningLight), a => Assert.True(a.At.X is > -1_050_000 and < -880_000, a.Name));
    }

    [Fact]
    public void TheGorgeIsComeToOnFootFromTheVillageOverTheOldBridge()
    {
        var (_, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route_15_west_gate", "route_15_east", "route_15_meadow", "route_15_rest", "route_15_reeds", "route_15_bridge_north", "route_15_bridge", "route_15_south_bank", "route_15_south_meadow", "portile_way_in", "portile_ledge", "portile_terrace", "portile_west" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        Assert.Equal("carpathia_route_15", map.AreaAt(map.Marker("route_15_bridge")!.Pos)?.Key);
        Assert.Equal("portile_de_arama", map.AreaAt(map.Marker("portile_terrace")!.Pos)?.Key);

        // From the village square to the terrace under the face, and back, with nothing granted
        var square = map.Marker("square_west")!.Pos;
        var terrace = map.Marker("portile_terrace")!.Pos;
        Assert.NotNull(Policy.Route(map, square, terrace));
        Assert.NotNull(Policy.Route(map, terrace, square));
        // The hills over the river road and the gorge's walls are never climbed
        Assert.False(walk.Reaches(OpenPos.FromMetres(-700, 24, 660)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-700, 24, 830)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-980, 46, 700)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-980, 46, 830)));
    }
}
