using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Kitakami (plan 34 · PD10, its first session; <c>docs/mechanics/rulings.md</c>, "Kitakami"): Paldea's second open map, in
/// a folder and a bake of its own as the Isle of Armor is Galar's, its places with their songs, weather, wild Pokémon and
/// trainers, the school trip once Paldea's Hall of Fame is entered, the walk of the whole valley, and the first chapter
/// from the bus to Kieran's battle.
/// </summary>
public class KitakamiTests
{
    private const string Name = "Kitakami";
    private static Region Region => RegionDatabase.Get(RegionDatabase.Paldea)!;
    private static string Folder => Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", "kitakami");
    private static readonly Lazy<OpenMap> Open = new(() => OpenRegions.Load(Region).Single(m => m.Name == Name));
    private static readonly Lazy<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static readonly string[] Areas = { "kitakami_mossui_town", "kitakami_apple_hills", "kitakami_revelers_road", "kitakami_hall",
        "kitakami_loyalty_plaza", "kitakami_oni_mountain", "kitakami_crystal_pool", "kitakami_infernal_pass", "kitakami_timeless_woods",
        "kitakami_chilling_waterhead", "kitakami_fellhorn_gorge", "kitakami_wistful_fields", "kitakami_paradise_barrens" };

    [Fact]
    public void TheValleyIsPaldeasSecondOpenMapInAFolderOfItsOwn()
    {
        Assert.Equal(new[] { "Paldea", Name }, Region.OpenMaps);
        Assert.Equal(new[] { "paldea", "kitakami" }, OpenRegions.FoldersOf(Region).Select(f => Path.GetFileName(f)));
        Assert.Equal("Paldea", OpenRegions.RegionOfFolder("kitakami"));
        Assert.All(Areas, a => Assert.Equal(Name, OpenRegions.MapOfArea(a)));
        Assert.DoesNotContain(Open.Value.Land!.Chunks, c => c.X is < -6 or > 5 || c.Z is < -6 or > 5);
        // A line said in the valley is Paldea's, for the voices
        Assert.Equal("paldea", VoiceCatalogue.RegionOf("script:kitakami_mossui_town.TheSister#0.0"));
        // Its Pokédex is a further one the story hands over, never the crossing (KitakamiStoryTests)
        Assert.Equal(new[] { "paldea" }, Region.Dexes);
    }

    [Fact]
    public void TheBakeIsWhatTheDescriptionsGive()
    {
        var files = OpenWorldBake.RegionBake.Files(OpenWorldBake.RegionDescription.Read(Folder));
        var differences = OpenWorldBake.RegionBake.Differences(Path.Combine(Folder, "baked"), files);
        Assert.True(differences.Count == 0, "run `dotnet run --project tools/OpenWorldBake -- kitakami`:\n" + string.Join("\n", differences.Take(10)));
    }

    [Fact]
    public void EveryPlaceHasItsSongItsWeatherAndWildPokemonOfTheValleysOwnPokedex()
    {
        var map = Open.Value;
        Assert.Equal(Areas, map.Areas.Select(a => a.Key));
        Assert.All(map.Areas, a => Assert.False(string.IsNullOrEmpty(a.Music), a.Key));
        Assert.All(Areas, a => Assert.True(map.Calendar!.Keeps(a), $"{a} has no column of the calendar"));
        // Nothing wild walks about the town
        foreach (string key in Areas.Where(k => k != "kitakami_mossui_town")) Assert.Contains(map.Zones, z => z.Place == key);
        string[] later = { "Ogerpon", "Okidogi", "Munkidori", "Fezandipiti", "Ursaluna" };
        foreach (var slot in map.Zones.SelectMany(z => z.Slots.Concat(z.Rustle)))
        {
            var species = PokemonDatabase.Get(slot.Species) ?? PokemonDatabase.SpeciesOfForm(slot.Species);
            Assert.True(species != null, slot.Species);
            Assert.True(species!.DexNumbers!.ContainsKey("kitakami"), $"{slot.Species} is not of the valley's Pokédex");
            Assert.DoesNotContain(species.Name, later);
            Assert.InRange(slot.MinLevel, 60, 66);
            Assert.InRange(slot.MaxLevel, slot.MinLevel, 66);
        }
        var trainers = map.People.Where(p => p.TrainerId != null).ToList();
        Assert.Equal(12, trainers.Count);
        foreach (var person in trainers) Assert.NotNull(TrainerDatabase.Get(person.TrainerId!, "paldea"));
        foreach (string id in new[] { "paldea_carmine_1", "paldea_kieran_1" }) Assert.NotNull(TrainerDatabase.Get(id, "paldea"));
        // The pool on the summit and the pass at the mountain's foot are areas of their own, over and under the mountain's
        Assert.Equal("kitakami_crystal_pool", map.AreaAt(map.Marker("crystal_pool")!.Pos)!.Key);
        Assert.Equal("kitakami_infernal_pass", map.AreaAt(map.Marker("ogres_den")!.Pos)!.Key);
        Assert.Equal("kitakami_oni_mountain", map.AreaAt(map.Marker("oni_mountain_shelf")!.Pos)!.Key);
        // The apples hang on trees that stand there
        foreach (var apples in map.Monuments.Where(m => m.Kind == OpenMonumentKind.Apples))
        {
            int x = (apples.Box.Min.X + apples.Box.Max.X) / 2, z = (apples.Box.Min.Z + apples.Box.Max.Z) / 2;
            Assert.Contains(map.Trees, t => t.Kind == OpenTreeKind.Round && Math.Abs(t.X - x) < 20 && Math.Abs(t.Z - z) < 20);
        }
    }

    [Fact]
    public void EveryDoorIsInItsBuildingsFrontAndLeadsBothWays()
    {
        var map = Open.Value;
        foreach (var (door, building) in new[] { ("mossui_centre_door", "Mossui Town's community centre"), ("mossui_shop_door", "Mossui Town's shop"), ("mossui_house_door", "the grandparents' house") })
        {
            var d = map.Doors.Single(x => x.Name == door);
            Assert.True(OpenBuildingKit.PlanOf(map.Buildings.Single(b => b.Box.Name == building), new[] { d }).DoorBay >= 0, building);
            Assert.NotNull(map.Marker(d.Out));
            var room = Rooms.Value(d.Room);
            Assert.True(room.IsWalkable(d.RoomX, d.RoomY));
            Assert.Contains(room.Warps.Where(w => w.TargetMap == Name), way => Equals(d, map.DoorBackFrom(room.Name, way.SourceX, way.SourceY)));
        }
        Assert.Equal(3, map.Doors.Count);
    }

    [Fact]
    public void TheWholeValleyIsReachedFromTheBusAndTheHillsRoundItNeverAre()
    {
        var open = new Dictionary<string, OpenWalk>(StringComparer.OrdinalIgnoreCase);
        var grid = WorldWalk.From(Rooms.Value, open, new MapSpot("Kitakami_CommunityCenter", 7, 9, Direction.Down));
        Assert.Contains(grid.Keys, m => m.Name == "Kitakami_GrandparentsHouse");
        // (the bus back: its driver warps, and the walk goes with them)
        Assert.Contains(grid.Keys, m => m.Name == "Mesagoza_AcademyHall");
        var walk = open[Name];
        var map = Open.Value;
        Assert.Empty(walk.Unreached(map.Markers.Where(Walked)).Select(m => m.Name));
        foreach (var person in map.People) Assert.True(walk.Reaches(person.Home), $"{person.Key} stands where nobody can come");
        foreach (var trigger in map.Triggers)
        {
            var at = trigger.Shape.Base;
            (double Y, int Triangle)? ground;
            lock (OpenRegions.Reading) ground = map.Ground.Footing(at.MetresX, at.MetresZ, trigger.Shape.Max.MetresY, trigger.Shape.Min.MetresY, walkableOnly: true);
            Assert.True(ground != null && walk.Reaches(OpenPos.FromMetres(at.MetresX, ground.Value.Y, at.MetresZ)), $"the trigger {trigger.Name} can't be come to");
        }
        // Every place is come to on foot with no swim, the summit among them
        lock (OpenRegions.Reading)
            foreach (var marker in map.Markers.Where(Walked))
                Assert.True(NavPath.Find(map.Land!.Nav!, map.Marker("kitakami_bus_stop")!.Pos, marker.Pos) != null, $"{marker.Name} is not reached on foot");
        // The hills that shut the valley in are never climbed: not from any side
        double Top(double x, double z) { lock (OpenRegions.Reading) return map.Ground.Footing(x, z, 100, -10, walkableOnly: true)!.Value.Y; }
        for (int i = -5; i <= 5; i++)
            foreach (var (x, z) in new[] { (i * 34, -184), (i * 34, 184), (-184, i * 34), (184, i * 34) })
                Assert.False(walk.Reaches(OpenPos.FromMetres(x, Top(x, z), z)), $"the hill at {x}, {z} is walked");
    }

    // The middle of the Crystal Pool is a sight the camera is sent to, in deep water nobody stands in
    private static bool Walked(OpenMarker marker) => marker.Name != "pool_middle";

    private static HeadlessScriptHost Play(StoryState story, Party party, Inventory bag, string file, string script, string? room, Func<NPC?, BattleOutcome>? fight = null, params int[] answers)
    {
        var host = new HeadlessScriptHost(story, party, bag)
        {
            Fight = fight, Map = room != null ? Rooms.Value(room) : null, OpenMap = room == null ? Open.Value : null,
            OpenMapNamed = n => n == Name ? Open.Value : null, Region = RegionDatabase.Paldea
        };
        foreach (int answer in answers) host.Answers.Enqueue(answer);
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
        runner.RunToEnd();
        Assert.Empty(host.Problems);
        return host;
    }

    private static Party Team()
    {
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 68, new Random(0)));
        return party;
    }

    [Fact]
    public void TheTripIsOfferedOnlyToAChampionAndTheDriverStandsThereOnceItHasBegun()
    {
        var hall = Rooms.Value("Mesagoza_AcademyHall");
        var story = new StoryState();
        string[] Who() { hall.ApplyPresence(story.Has); return hall.NPCs.Select(n => n.Id).Where(i => i is "trip_teacher" or "trip_driver").ToArray()!; }
        Assert.Empty(Who());
        story.Set("PaldeaHallOfFame");
        Assert.Equal(new[] { "trip_teacher" }, Who());
        // A no leaves her there
        Play(story, Team(), new Inventory(), "Mesagoza_AcademyHall", "TripTeacher", "Mesagoza_AcademyHall", null, 1);
        Assert.Equal(0, story.Var("VAR_PALDEA_KITAKAMI"));
        Assert.Equal(new[] { "trip_teacher" }, Who());
        story.Set("FLAG_PALDEA_KITAKAMI_TRIP");
        Assert.Equal(new[] { "trip_driver" }, Who());
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheFirstChapterRunsFromTheBusToKieransBattle(bool lostToKieran)
    {
        var story = new StoryState();
        story.Set("PaldeaHallOfFame");
        var party = Team();
        var bag = new Inventory();
        string? Next() => new[] { "paldeaKitakamiTrip", "paldeaKitakamiCarmine", "paldeaKitakamiCenter", "paldeaKitakamiKieran" }
            .FirstOrDefault(o => !Objectives.Find(o)!.Done(story)); // (the tale's own go on in KitakamiStoryTests)

        Assert.Equal("paldeaKitakamiTrip", Next());
        var trip = Play(story, party, bag, "Mesagoza_AcademyHall", "TripTeacher", "Mesagoza_AcademyHall");
        Assert.Contains(trip.Log, l => l.Contains(Name, StringComparison.Ordinal));
        Assert.Equal(1, story.Var("VAR_PALDEA_KITAKAMI"));
        Assert.True(story.Has("FLAG_PALDEA_CARMINE_AT_GATE"));
        Assert.Equal("paldeaKitakamiCarmine", Next());
        var met = Play(story, party, bag, "kitakami_mossui_town", "TheSister", null);
        Assert.Contains(met.Log, l => l.StartsWith("battle paldea_carmine_1", StringComparison.Ordinal));
        Assert.Equal(2, story.Var("VAR_PALDEA_KITAKAMI"));
        Assert.False(story.Has("FLAG_PALDEA_CARMINE_AT_GATE"));
        Assert.Equal("paldeaKitakamiCenter", Next());
        Play(story, party, bag, "Kitakami_CommunityCenter", "OnEnter", "Kitakami_CommunityCenter");
        Assert.Equal(3, story.Var("VAR_PALDEA_KITAKAMI"));
        Assert.True(story.Has("FLAG_PALDEA_KIERAN_IN_SQUARE") && story.Has("FLAG_PALDEA_CARMINE_AT_CENTER"));
        Assert.False(story.Has("FLAG_PALDEA_KIERAN_AT_CENTER"));
        // Come in again it plays nothing
        int before = story.Revision;
        Play(story, party, bag, "Kitakami_CommunityCenter", "OnEnter", "Kitakami_CommunityCenter");
        Assert.Equal(before, story.Revision);
        // Kieran may be told no, and waits; won or lost, his battle is had once
        Play(story, party, bag, "kitakami_mossui_town", "KieranSquare", null, null, 1);
        Assert.Equal(3, story.Var("VAR_PALDEA_KITAKAMI"));
        var kieran = Play(story, party, bag, "kitakami_mossui_town", "KieranSquare", null, lostToKieran ? _ => BattleOutcome.Lost : null);
        Assert.Contains(kieran.Log, l => l.StartsWith("battle paldea_kieran_1", StringComparison.Ordinal));
        Assert.Equal(4, story.Var("VAR_PALDEA_KITAKAMI"));
        Assert.Null(Next());
        Assert.DoesNotContain(Play(story, party, bag, "kitakami_mossui_town", "KieranSquare", null).Log, l => l.StartsWith("battle", StringComparison.Ordinal));
        // (Asked again he has his route, and goes ahead to the first board)
        Assert.True(story.Has("FLAG_PALDEA_KIERAN_AT_PLAZA"));
        story.Unset("FLAG_PALDEA_KIERAN_AT_PLAZA");
        // What is read about the valley with nobody beside the boards changes nothing, and the bus runs both ways
        before = story.Revision;
        foreach (var (file, script) in new[] { ("kitakami_loyalty_plaza", "TaleBoard"), ("kitakami_infernal_pass", "TaleBoard"), ("kitakami_paradise_barrens", "TaleBoard"),
            ("kitakami_infernal_pass", "TheDen"), ("kitakami_hall", "HallDoors"), ("kitakami_crystal_pool", "ThePool") })
            Play(story, party, bag, file, script, null);
        Assert.Equal(before, story.Revision);
        Assert.Contains(Play(story, party, bag, "kitakami_mossui_town", "Driver", null).Log, l => l.Contains("Mesagoza_AcademyHall", StringComparison.Ordinal));
        Assert.Contains(Play(story, party, bag, "Mesagoza_AcademyHall", "TripDriver", "Mesagoza_AcademyHall").Log, l => l.Contains(Name, StringComparison.Ordinal));
    }

    [Fact]
    public void TheSisterPlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var host = new HeadlessScriptHost { Region = RegionDatabase.Paldea, OpenMap = Open.Value, OpenMapNamed = n => n == Name ? Open.Value : null };
            host.Story.SetVar("VAR_PALDEA_KITAKAMI", 1);
            host.Story.Set("FLAG_PALDEA_CARMINE_AT_GATE");
            host.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 68, new Random(0)));
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("TheSister", "kitakami_mossui_town")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.Equal(2, host.Story.Var("VAR_PALDEA_KITAKAMI"));
            ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
        }
        Assert.Equal(ends[0], ends[1]);
    }

    [Fact]
    public void TheValleysScriptsStoreNoObjectiveOverTheOnesAChampionStillHas()
    {
        foreach (string file in Directory.GetFiles(GameDataFiles.PathOf("scripts"), "?itakami_*.txt").Select(f => Path.GetFileNameWithoutExtension(f)!).Append("Mesagoza_AcademyHall"))
            Assert.DoesNotContain("objective paldeaKitakami", File.ReadAllText(GameDataFiles.PathOf(Path.Combine("scripts", file + ".txt"))));
        // Area Zero's still comes first, whatever the valley's count
        for (int count = 0; count <= 16; count++)
        {
            var story = new StoryState();
            story.Set("PaldeaHallOfFame");
            story.SetVar("VAR_PALDEA_STORY", 7);
            story.SetVar("VAR_PALDEA_KITAKAMI", count);
            Assert.DoesNotContain("Kitakami", Objectives.Current(story, RegionDatabase.Paldea)!.Name);
        }
    }
}
