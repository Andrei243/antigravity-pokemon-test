using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Lumiose era's first four Wild Zones (plan 23 · Z22): areas of the city's fenced grass whose Pokémon stand in sight
/// whatever the options' WILD POKéMON row says and are caught with a thrown ball, their keepers in the gates until each
/// zone opens, the chain that opens them one after another, and the Rogue Mega Absol of the first, whose stone is given once.
/// </summary>
public class ZaWildZoneTests
{
    private static readonly string[] Zones = { "za_wild_zone_1", "za_wild_zone_2", "za_wild_zone_3", "za_wild_zone_4" };

    private static World Era => World.LoadAll().Single(w => w.Index.Region == "Lumiose");

    private static Dictionary<string, Map> FreshMaps() => Era.BuildMaps().ToDictionary(m => m.Name);

    private static List<(int X, int Y)> GrassOf(Map city, string zone)
    {
        var grass = new List<(int, int)>();
        for (int y = 0; y < city.Height; y++)
            for (int x = 0; x < city.Width; x++)
                if (city.AreaAt(x, y)?.Key == zone && city.BehaviourAt(x, y) == TileBehavior.TallGrass) grass.Add((x, y));
        return grass;
    }

    [Fact]
    public void EachZoneIsAnAreaOfGrassWhosePokemonAreSeenAndCaughtInTheField()
    {
        var city = FreshMaps()["LumioseZA"];
        foreach (string zone in Zones)
        {
            Assert.Contains(zone, Era.Index.Areas);
            var grass = GrassOf(city, zone);
            Assert.True(grass.Count >= 30, $"{zone} has only {grass.Count} tiles of grass");
            var (x, y) = grass[grass.Count / 2];
            var area = city.AreaAt(x, y)!;
            Assert.True(area.WildVisible, $"{zone} keeps its Pokémon hidden");
            Assert.True(area.FieldCatch, $"{zone} catches no Pokémon in the field");
            Assert.True(city.WildVisibleAt(x, y));
            Assert.Contains(grass, t => FieldPokemon.CanStand(city, t.X, t.Y, water: false));
            Assert.NotEmpty(area.WildEncounters);
            // A post stands at its gate, and its keeper is hidden by the flag that opens it
            Assert.Contains(city.Props, p => p.Type == PropType.ZonePost && city.AreaAt(p.X, p.Y)?.Key == zone);
            var keeper = Assert.Single(city.Everyone, n => n.Script == "Keeper" && city.AreaAt(n.GridX, n.GridY)?.Key == zone);
            Assert.Equal($"FLAG_ZA_WILD_ZONE_{zone[^1]}_OPEN", keeper.HiddenBy);
        }
        // The zones' grass is all the city's grass: none lies outside a zone
        int all = 0;
        for (int y = 0; y < city.Height; y++)
            for (int x = 0; x < city.Width; x++)
                if (city.BehaviourAt(x, y) == TileBehavior.TallGrass) all++;
        Assert.Equal(all, Zones.Sum(z => GrassOf(city, z).Count));
    }

    [Fact]
    public void WithItsFlagSetEachZonesGrassIsReachedOnFootFromHotelZAndShutWithout()
    {
        var region = RegionDatabase.Get(RegionDatabase.Lumiose)!;
        var rooms = MapDatabase.Fresh();
        for (int open = 0; open <= Zones.Length; open++)
        {
            var maps = FreshMaps();
            var opened = Enumerable.Range(1, open).Select(n => $"FLAG_ZA_WILD_ZONE_{n}_OPEN").ToHashSet();
            var city = maps["LumioseZA"];
            city.ApplyPresence(opened.Contains);
            // The walk of the whole game takes anyone a script ever hides as gone; a keeper still in the gate is a wall here
            foreach (var keeper in city.NPCs.Where(n => n.Script == "Keeper").ToList()) city.SetSolid(keeper.GridX, keeper.GridY, true);
            var walked = WorldWalk.From(name => maps.TryGetValue(name, out var m) ? m : rooms(name), region.Start!);
            var tiles = walked.Single(p => p.Key.Name == "LumioseZA").Value;
            for (int n = 0; n < Zones.Length; n++)
            {
                bool reached = GrassOf(city, Zones[n]).Any(tiles.Contains);
                Assert.True(reached == n < open, $"{Zones[n]} with {open} zones open: reached {reached}");
            }
        }
    }

    [Fact]
    public void TheZonesOpenOneAfterAnotherAndTheAbsoliteIsGivenOnce()
    {
        var story = new StoryState();
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Chikorita")!, 30));
        var bag = new Inventory();
        var library = ScriptLibrary.Default;
        var maps = FreshMaps();
        var rooms = MapDatabase.Fresh();
        HeadlessScriptHost Play(string file, string script)
        {
            var map = file.StartsWith("za_") ? maps["LumioseZA"] : rooms("LumioseZA_HotelZ");
            var host = new HeadlessScriptHost(story, party, bag) { Map = map, Region = RegionDatabase.Lumiose };
            var runner = new ScriptRunner(library, host);
            var self = map.Everyone.FirstOrDefault(n => n.Script == script && (n.ScriptFile ?? map.AreaAt(n.GridX, n.GridY)?.Key) == file);
            runner.Start(library.Find(script, file)!, self);
            runner.RunToEnd();
            return host;
        }

        // Before the welcome the first keeper keeps the gate
        Play("za_wild_zone_1", "Keeper");
        Assert.False(story.Has("FLAG_ZA_WILD_ZONE_1_OPEN"));
        // The welcome opens the first zone
        Play("common", "LumioseNewGame");
        Play("LumioseZA_HotelZ", "OnEnter");
        Assert.True(story.Has("FLAG_ZA_WILD_ZONE_1_OPEN"));

        // The rogue: battled as a Rogue Mega with its own stone, then gone, the stone in the bag and the second zone open
        var fight = Play("za_wild_zone_1", "RogueAbsol");
        Assert.Contains(fight.Log, l => l.StartsWith("roguebattle Absol") && l.Contains("holding Absolite"));
        Assert.True(story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED"));
        Assert.True(story.Has("FLAG_ZA_WILD_ZONE_2_OPEN"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Absolite")!));
        Assert.False(story.Has("FLAG_ZA_WILD_ZONE_3_OPEN"));

        // Walking into the second opens the third, and the third the fourth, once each
        Play("za_wild_zone_2", "OnEnter");
        Assert.True(story.Has("FLAG_ZA_WILD_ZONE_3_OPEN"));
        Play("za_wild_zone_3", "OnEnter");
        Assert.True(story.Has("FLAG_ZA_WILD_ZONE_4_OPEN"));
        var again = Play("za_wild_zone_2", "OnEnter");
        Assert.Empty(again.Transcript);

        // The rogue is hidden by its flag from then on, so its stone can't be had twice
        var city = FreshMaps()["LumioseZA"];
        city.ApplyPresence(story.Has);
        Assert.DoesNotContain(city.NPCs, n => n.Script == "RogueAbsol");
        Assert.Contains(city.Absent, n => n.Script == "RogueAbsol");
    }

    [Fact]
    public void TheRoguesBattleRefusesItsCanLoseAndTheTotemsWords()
    {
        foreach (string bad in new[] { "rogue canlose", "rogue totem", "rogue titan", "rogue shiny" })
            Assert.ThrowsAny<Exception>(() => ScriptParser.Parse("test", $"script X\n  wildbattle \"Absol\" 22 {bad}\n  end\n"));
    }
}

/// <summary>
/// A Wild Zone played by the whole game with no window (plan 23 · Z22): its Pokémon stand in sight with the options'
/// WILD POKéMON row at HIDDEN. It shares the dice and the databases with the whole process, so it runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class ZaWildZoneGameTests
{
    private const float Frame = 1f / 60f;

    [Fact]
    public void AZonesPokemonStandInSightWithTheRowHidden()
    {
        try
        {
            Dice.Seed(31);
            var engine = new GameEngine(new GameSettings { Muted = true, WildInSight = false });
            engine.InitializeHeadless();
            engine.PeopleStayPut = true;
            var game = engine.Drive;
            engine.NewGameRegion = RegionDatabase.Lumiose;
            engine.StartNewGame();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Chikorita")!, 20));
            game.State = GameState.Overworld;
            game.TrainersLookOnArrival = false;

            var city = MapDatabase.Get("LumioseZA");
            var grass = new List<(int X, int Y)>();
            for (int y = 0; y < city.Height; y++)
                for (int x = 0; x < city.Width; x++)
                    if (city.AreaAt(x, y)?.Key == "za_wild_zone_2" && city.BehaviourAt(x, y) == TileBehavior.TallGrass && city.IsWalkable(x, y))
                        grass.Add((x, y));
            var (gx, gy) = grass[grass.Count / 2];
            game.Place(city, gx, gy, Direction.Down);
            var seen = game.WildInSight;
            for (int f = 0; f < 60 * 30 && seen.All.Count < 2; f++) game.KeepWildInSight(Frame);
            Assert.NotEmpty(seen.All);
            Assert.True(game.Player.WildInSight);

            // Out on the boulevard, with the row hidden, nobody stands in sight
            var hotel = RegionDatabase.Get(RegionDatabase.Lumiose)!.File!.Spawns.First();
            game.Place(city, hotel.X, hotel.Y, Direction.Down);
            for (int f = 0; f < 10; f++) game.KeepWildInSight(Frame);
            Assert.Empty(seen.All);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }
}
