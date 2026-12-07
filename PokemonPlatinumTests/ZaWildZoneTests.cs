using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Lumiose era's twenty Wild Zones (plan 23 · Z22, both parts): areas of the city's fenced grass whose Pokémon stand in sight
/// whatever the options' WILD POKéMON row says and are caught with a thrown ball, their keepers in the gates until each
/// zone opens, the chain that opens them one after another, and the Rogue Mega Absol of the first, whose stone is given once.
/// </summary>
public class ZaWildZoneTests
{
    private static readonly string[] Zones = Enumerable.Range(1, 20).Select(n => $"za_wild_zone_{n}").ToArray();

    private static int NumberOf(string zone) => int.Parse(zone["za_wild_zone_".Length..]);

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
            // The first four are the parks and plazas Z21 fenced; the sixteen of the second part are smaller pockets of the city
            Assert.True(grass.Count >= (NumberOf(zone) <= 4 ? 30 : 18), $"{zone} has only {grass.Count} tiles of grass");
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
            Assert.Equal($"FLAG_ZA_WILD_ZONE_{NumberOf(zone)}_OPEN", keeper.HiddenBy);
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
        // A walk of the whole game for each count is slow: none open, the first, the first part's four with the next, and all
        foreach (int open in new[] { 0, 1, 5, Zones.Length })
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
            // The engine starts a Noble's Calmed with the Noble itself as its subject
            string subject = script == NobleFight.CalmedScript ? "RogueAbsol" : script;
            var self = map.Everyone.FirstOrDefault(n => n.Script == subject && (n.ScriptFile ?? map.AreaAt(n.GridX, n.GridY)?.Key) == file);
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

        // The rogue: first fought in the field as a Noble is (Z19's NobleFight), nothing settled by that alone
        var field = Play("za_wild_zone_1", "RogueAbsol");
        Assert.Equal(new[] { "Absol" }, field.NobleFights);
        Assert.False(story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED"));
        Assert.True(NobleFight.Levels.ContainsKey("Absol"));
        // Driven back, nothing changes
        Play("za_wild_zone_1", NobleFight.DrivenBackScript);
        Assert.False(story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED"));
        // Calmed in the field, battled as a Rogue Mega with its own stone, then gone, the stone in the bag and the second zone open
        var fight = Play("za_wild_zone_1", NobleFight.CalmedScript);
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
        // and so on to the twentieth, which opens nothing more
        for (int n = 4; n < Zones.Length; n++)
        {
            Assert.False(story.Has($"FLAG_ZA_WILD_ZONE_{n + 1}_OPEN"));
            Play($"za_wild_zone_{n}", "OnEnter");
            Assert.True(story.Has($"FLAG_ZA_WILD_ZONE_{n + 1}_OPEN"), $"zone {n} opened no zone {n + 1}");
        }
        Assert.Null(library.In("za_wild_zone_20", "OnEnter"));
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

    // Zone 3 is the one wave 124's shots saw empty; 18 one of the second part's smallest pockets
    [Theory]
    [InlineData(2)]
    [InlineData(3)]
    [InlineData(18)]
    public void AZonesPokemonStandInSightWithTheRowHidden(int zone)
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
            for (int n = 1; n <= 20; n++) game.Story.Set($"FLAG_ZA_WILD_ZONE_{n}_OPEN");
            game.State = GameState.Overworld;
            game.TrainersLookOnArrival = false;

            var city = MapDatabase.Get("LumioseZA");
            var grass = new List<(int X, int Y)>();
            for (int y = 0; y < city.Height; y++)
                for (int x = 0; x < city.Width; x++)
                    if (city.AreaAt(x, y)?.Key == $"za_wild_zone_{zone}" && city.BehaviourAt(x, y) == TileBehavior.TallGrass && city.IsWalkable(x, y))
                        grass.Add((x, y));
            Assert.NotEmpty(grass);
            // At the zone's gate, between its posts, as a player walks in: a pocket of the second part is only three rows
            // deep, and from its middle nothing could come out further off than FieldPokemon.NotWithin
            var posts = city.Props.Where(p => p.Type == PropType.ZonePost && city.AreaAt(p.X, p.Y)?.Key == $"za_wild_zone_{zone}").ToList();
            Assert.Equal(2, posts.Count);
            int gx = (posts[0].X + posts[1].X) / 2, gy = posts[0].Y;
            game.Place(city, gx, gy, Direction.Down);
            var seen = game.WildInSight;
            for (int f = 0; f < 60 * 90 && seen.All.Count < 1; f++) game.KeepWildInSight(Frame);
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
