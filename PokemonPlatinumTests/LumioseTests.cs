using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Lumiose era, a side era off Kalos (plan 23 · Z21; decisions 10 and 11): its record and its branch off the chain,
/// the world files the drawings of <c>tools/MapDraw/lumiose</c> make (Z2's city copied and changed by hand), the five
/// districts built from them, Hotel Z and its rooms, where a new game there begins and a Champion lands, the night train
/// in from Lumiose Station and back from the hotel, and the welcome played headless. Floors, not counts, wherever a later
/// session draws more.
/// </summary>
public class LumioseTests
{
    private static readonly Lazy<World> LoadedWorld = new(() => World.LoadAll().Single(w => w.Index.Region == "Lumiose"));
    private static readonly Lazy<Dictionary<string, Map>> BuiltMaps = new(() => LoadedWorld.Value.BuildMaps().ToDictionary(m => m.Name));
    private static readonly Lazy<Dictionary<Map, HashSet<(int X, int Y)>>> Walked =
        new(() => WorldWalk.From(MapNamed, RegionDatabase.Get(RegionDatabase.Lumiose)!.Start!));

    private static World Era => LoadedWorld.Value;
    private static Region Region => RegionDatabase.Get(RegionDatabase.Lumiose)!;
    private static Map City => BuiltMaps.Value["LumioseZA"];

    private static readonly Lazy<Func<string, Map>> Rooms = new(MapDatabase.Fresh);
    private static Map MapNamed(string name) => BuiltMaps.Value.TryGetValue(name, out var map) ? map : Rooms.Value(name);

    private static readonly string[] Districts = { "za_centrico", "za_jaune", "za_bleu", "za_vert", "za_rouge" };

    [Fact]
    public void TheEraIsASideRegionBuiltWithItsFileAStartAndMapsOfItsOwn()
    {
        Assert.True(Region.IsBuilt);
        Assert.True(Region.Side);
        Assert.False(Region.IsHub);
        Assert.False(Region.BorrowsRules);
        Assert.True(Region.HasStory);
        Assert.Equal(new[] { "Chikorita", "Tepig", "Totodile" }, Region.Starters);
        Assert.Empty(Region.BadgeNames);
        Assert.Equal("royale", Region.File!.Challenge);
        Assert.Equal("lumiose-city", Region.Dex);
        Assert.Equal(232, SpeciesSources.DexOf(RegionDatabase.Lumiose).Count);
        Assert.Equal("LumioseZA", Region.OverworldMap);
        Assert.Equal(205, Region.Levels!.Map(2));
        foreach (string name in Region.Maps)
        {
            Assert.Equal(1, RegionDatabase.All.Count(r => r.Maps.Contains(name)));
            Assert.NotNull(MapNamed(name));
        }
        // Every map of the era is its own: none of Z2's Lumiose, and no warp of the era leads into Kalos
        var kalos = RegionDatabase.Get(RegionDatabase.Kalos)!;
        Assert.DoesNotContain(Region.Maps, kalos.Maps.Contains);
        foreach (string name in Region.Maps)
            Assert.All(MapNamed(name).Warps, w => Assert.Contains(w.TargetMap, Region.Maps));
    }

    [Fact]
    public void TheBranchLeavesKalosAfterItsHallOfFameAndIsNoStepOfTheJourney()
    {
        var branch = Assert.Single(RegionDatabase.SideLinksFrom(RegionDatabase.Kalos));
        Assert.Equal(LinkKind.Side, branch.Kind);
        Assert.Equal(RegionDatabase.Lumiose, branch.To);
        Assert.Same(branch, RegionDatabase.SideLinkInto(RegionDatabase.Lumiose));
        Assert.Equal("LumioseCity_Station", branch.DepartureMap);
        Assert.Contains(branch.DepartureMap, RegionDatabase.Get(RegionDatabase.Kalos)!.Maps);
        // The chain goes on from Kalos to Alola as before, and nothing goes on from the era
        Assert.Equal(RegionDatabase.Alola, RegionDatabase.LinkFrom(RegionDatabase.Kalos)!.To);
        Assert.Null(RegionDatabase.LinkFrom(RegionDatabase.Lumiose));
        Assert.Empty(RegionDatabase.SideLinksFrom(RegionDatabase.Lumiose));

        var story = new StoryState();
        Assert.Equal(TravelCheck.StoryUnfinished, RegionDatabase.CheckTravel(branch, story));
        story.CompleteRegion(RegionDatabase.Kalos);
        Assert.Equal(TravelCheck.Ready, RegionDatabase.CheckTravel(branch, story));

        // No harbour sails to it, even once entered; Fly neither lands there nor leaves it for another region
        story.EnterRegion(RegionDatabase.Lumiose);
        story.EnterRegion(RegionDatabase.Kalos);
        foreach (var region in RegionDatabase.All.Where(r => r.IsBuilt))
            Assert.DoesNotContain(RegionDatabase.LinksFrom(region, story), w => w.To == RegionDatabase.Lumiose);
        var kalos = RegionDatabase.Get(RegionDatabase.Kalos)!;
        Assert.False(Crossing.CanFly(kalos, Region, story, new[] { "lumiose-city", "kalos-central" }));
        Assert.False(Crossing.CanFly(Region, kalos, story, new[] { "lumiose-city", "kalos-central" }));
    }

    [Fact]
    public void TheWorldFilesAreWhatTheDrawingsGive()
    {
        string root = MapDraw.Repository.Root();
        var files = MapDraw.Repository.Files(Path.Combine(root, "tools", "MapDraw", "lumiose"), Path.Combine(root, "PokemonPlatinumEngine", "Data", "world", "lumiose"));
        foreach (var (path, text) in files)
        {
            Assert.True(File.Exists(path), $"{path} is missing: run `dotnet run --project tools/MapDraw -- lumiose`");
            Assert.True(File.ReadAllText(path).Replace("\r\n", "\n") == text, $"{path} is not what the drawings give: run `dotnet run --project tools/MapDraw -- lumiose`");
        }
        Assert.Empty(MapDraw.Repository.Stale(Path.Combine(root, "PokemonPlatinumEngine", "Data", "world", "lumiose"), files));
    }

    [Fact]
    public void TheFiveDistrictsAreOpenWithTheirSongsBlocksAndOwnKeys()
    {
        Assert.Equal(Districts, Era.Index.Areas.Take(Districts.Length));
        foreach (string key in Districts)
        {
            Assert.NotNull(Era.Area(key));
            Assert.Equal("lumiose/city", Era.Overlay(key)?.BgmTrack);
            Assert.Equal(Architecture.LumioseRebuilt, Era.Overlay(key)!.Architecture);
        }
        var others = World.LoadAll().Where(w => w.Index.Region != "Lumiose").SelectMany(w => w.Index.Areas).ToHashSet();
        Assert.DoesNotContain(Era.Index.Areas, others.Contains);
        Assert.True(City.PlacedBuildings.Count >= 30, "the blocks are found at their doors");
        // The Pokémon Center heals and sells, Hotel Z's keeper keeps its desk
        var center = MapNamed("LumioseZA_PokemonCenter");
        Assert.Contains(center.Everyone, n => n.IsHealingNurse);
        Assert.Contains(center.Everyone, n => n.IsPokeMartClerk);
        Assert.Contains(MapNamed("LumioseZA_HotelZ").Everyone, n => n.Script == "Zephyrine");
    }

    [Fact]
    public void TheWildZonesFencedGroundIsLongGrassShutInByFences()
    {
        // The Wild Zones are fenced off with long grass inside (plan 23 · Z21, decision 11), their keepers in the gates until
        // the story opens each (plan 23 · Z22, ZaWildZoneTests): with the keepers standing as walls (the walk of the whole
        // game takes anyone a script ever hides as gone), no walk reaches their grass
        var maps = LoadedWorld.Value.BuildMaps().ToDictionary(m => m.Name);
        var city = maps["LumioseZA"];
        foreach (var keeper in city.NPCs.Where(n => n.Script == "Keeper").ToList()) city.SetSolid(keeper.GridX, keeper.GridY, true);
        var walked = WorldWalk.From(name => maps.TryGetValue(name, out var m) ? m : Rooms.Value(name), Region.Start!).Single(p => p.Key.Name == "LumioseZA").Value;
        int grass = 0;
        for (int y = 0; y < city.Height; y++)
            for (int x = 0; x < city.Width; x++)
                if (city.BehaviourAt(x, y) == TileBehavior.TallGrass)
                {
                    grass++;
                    Assert.False(walked.Contains((x, y)), $"the Wild Zone's grass at {x},{y} is open but by a keeper's tile");
                }
        Assert.True(grass > 100);
    }

    [Fact]
    public void ANewGameInTheEraBeginsInHotelZAndAReturnArrivesThere()
    {
        var start = Region.Start!;
        Assert.Equal("LumioseZA_HotelZ", start.Map);
        Assert.True(MapNamed(start.Map).IsWalkable(start.X, start.Y));
        Assert.Equal(start, Region.ArrivalSpot);
        foreach (var spawn in Region.File!.Spawns)
        {
            Assert.True(City.IsWalkable(spawn.X, spawn.Y), $"spawn {spawn.Id} stands on a blocked tile");
            Assert.Equal(spawn.Room, City.GetWarpAt(spawn.X, spawn.Y - 1)?.TargetMap);
        }
        // Hotel Z's door is on the south square, beside the Pokémon Center
        Assert.Equal("za_bleu", City.AreaAt(88, 156)?.Key);
        Assert.Equal("LumioseZA_HotelZ", City.GetWarpAt(88, 155)?.TargetMap);
    }

    [Fact]
    public void FromHotelZEveryDistrictAndRoomIsReachedOnFootRoundTheRing()
    {
        var walked = Walked.Value;
        foreach (string key in Districts)
            Assert.True(walked.Any(p => p.Value.Any(t => p.Key.AreaAt(t.X, t.Y)?.Key == key)), $"{key} is never reached");
        foreach (string room in Region.Maps.Where(m => m != "LumioseZA"))
            Assert.True(walked.Keys.Any(m => m.Name == room), $"{room} is never reached");
        // Round the ring both ways: the outer boulevard's four sides are walked, north, south, west and east of the tower
        var city = walked.Single(p => p.Key.Name == "LumioseZA").Value;
        Assert.Contains(city, t => t.Y < 62);
        Assert.Contains(city, t => t.Y > 152);
        Assert.Contains(city, t => t.X < 57);
        Assert.Contains(city, t => t.X > 157);
        // and nothing outside the city's closed outer ring
        Assert.DoesNotContain(city, t => t.X < 48 || t.X > 167 || t.Y < 52 || t.Y > 163);
    }

    [Fact]
    public void AChampionOfKalosTakesTheNightTrainInAndBack()
    {
        var story = new StoryState();
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Greninja")!, 70));
        var library = ScriptLibrary.Default;

        // Before Kalos's Hall of Fame the conductor says nothing
        var host = new HeadlessScriptHost(story, party, new Inventory()) { Region = RegionDatabase.Kalos, BeganInRegion = RegionDatabase.Kalos };
        Run(library, host, "LumioseCity_Station", "Conductor");
        Assert.Empty(host.Crossings);

        // After it, the night train takes the whole team to Hotel Z's lobby, with the era's story begun
        story.CompleteRegion(RegionDatabase.Kalos);
        Run(library, host, "LumioseCity_Station", "Conductor");
        Assert.Equal(new[] { RegionDatabase.Lumiose }, host.Crossings);
        Assert.Equal(RegionDatabase.Lumiose, host.Region);
        Assert.Equal((Region.ArrivalSpot!.X, Region.ArrivalSpot!.Y), host.PlayerTile);
        Assert.True(story.Has("FLAG_ZA_STORY_BEGUN"));
        Assert.True(story.Has("FLAG_ZA_HIDE_PARTNER_LOBBY"));
        Assert.True(story.HasEntered(RegionDatabase.Lumiose));
        Assert.Single(party.Members);

        // The bellhop sees a Champion back to the station's platform
        Run(library, host, "LumioseZA_HotelZ", "Bellhop");
        Assert.Equal(new[] { RegionDatabase.Lumiose, RegionDatabase.Kalos }, host.Crossings);
        Assert.Equal((2, 4), host.PlayerTile);
    }

    [Fact]
    public void AGameBegunInTheEraFindsNoTrainBack()
    {
        var story = new StoryState();
        var host = new HeadlessScriptHost(story, new Party(), new Inventory()) { Region = RegionDatabase.Lumiose };
        Run(ScriptLibrary.Default, host, "LumioseZA_HotelZ", "Bellhop");
        Assert.Empty(host.Crossings);
        Assert.Empty(host.Asked);
    }

    [Fact]
    public void TheWelcomeGivesAPartnerAndBringsTheEraHeroOnHeadless()
    {
        var story = new StoryState();
        var party = new Party();
        var lobby = MapNamed("LumioseZA_HotelZ");
        var library = ScriptLibrary.Default;
        void Play(string file, string script)
        {
            var host = new HeadlessScriptHost(story, party, new Inventory()) { Map = lobby, Region = RegionDatabase.Lumiose };
            Run(library, host, file, script);
        }
        string? Next() => Objectives.Current(story, RegionDatabase.Lumiose)?.Name;

        Play("common", "LumioseNewGame");
        Assert.Equal("zaWelcome", Next());
        Play("LumioseZA_HotelZ", "OnEnter");
        Assert.Equal(1, story.Var("VAR_ZA_STORY"));
        Assert.Single(party.Members);
        Assert.Contains(party.Members[0].Species.Name, Region.Starters);
        Assert.False(story.Has("FLAG_ZA_HIDE_PARTNER_LOBBY"));
        Assert.Equal("zaExplore", Next());
        // Coming in again welcomes nobody twice
        Play("LumioseZA_HotelZ", "OnEnter");
        Assert.Single(party.Members);
    }

    private static void Run(ScriptLibrary library, HeadlessScriptHost host, string file, string script)
    {
        var runner = new ScriptRunner(library, host);
        runner.Start(library.Find(script, file)!, null);
        runner.RunToEnd();
    }
}
