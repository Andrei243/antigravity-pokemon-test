using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Crown Tundra (plan 33 · GL9, its first session; <c>docs/mechanics/rulings.md</c>, "The Crown Tundra"): Galar's third
/// open map, in a folder and a bake of its own as the Isle of Armor is, its places with their songs, weather, wild Pokémon
/// and trainers, the line from Wedgehurst once the Hall of Fame is entered, the walk of the whole country, and the first
/// chapter from the train to Peony's three legends.
/// </summary>
public class CrownTundraTests
{
    private const string Name = "CrownTundra";
    private static Region Region => RegionDatabase.Get(RegionDatabase.Galar)!;
    private static string Folder => Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", "crown_tundra");
    private static readonly Held<OpenMap> Open = new(() => OpenRegions.Load(Region).Single(m => m.Name == Name));
    private static readonly Held<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static readonly string[] Areas = { "tundra_slippery_slope", "tundra_freezington", "tundra_frostpoint_field", "tundra_giants_bed",
        "tundra_old_cemetery", "tundra_snowslide_slope", "tundra_path_to_the_peak", "tundra_crown_shrine", "tundra_ballimere_lake",
        "tundra_giants_foot", "tundra_three_point_pass", "tundra_frigid_sea", "tundra_dyna_tree_hill", "tundra_tunnel_to_the_top",
        "tundra_lakeside_cave", "tundra_roaring_sea_caves" };

    [Fact]
    public void TheTundraIsAnOpenMapOfGalarsInAFolderOfItsOwn()
    {
        Assert.Contains(Name, Region.OpenMaps);
        Assert.Equal("Galar", Region.OpenMaps[0]);
        Assert.Equal("Galar", OpenRegions.RegionOfFolder("crown_tundra"));
        Assert.True(OpenRegions.IsOpenMap(Name));
        Assert.All(Areas, a => Assert.Equal(Name, OpenRegions.MapOfArea(a)));
        Assert.DoesNotContain(Open.Value.Land!.Chunks, c => c.X is < -6 or > 5 || c.Z is < -6 or > 5);
        Assert.Equal("galar", VoiceCatalogue.RegionOf("script:tundra_slippery_slope.TheQuarrel#0.0"));
        // Its Pokédex is a further one of Galar's, which Peony hands over (CrownTundraStoryTests)
        Assert.Contains("crown-tundra", Region.AllDexes);
        Assert.DoesNotContain("crown-tundra", Region.Dexes);
    }

    [Fact]
    public void TheBakeIsWhatTheDescriptionsGive() => WholeBake.IsWhatTheDescriptionsGive("crown_tundra");

    [Fact]
    public void EveryPlaceHasItsSongItsWeatherAndWildPokemonOfTheTundrasOwnPokedex()
    {
        var map = Open.Value;
        Assert.Equal(Areas, map.Areas.Select(a => a.Key));
        Assert.All(map.Areas, a => Assert.False(string.IsNullOrEmpty(a.Music), a.Key));
        Assert.All(Areas, a => Assert.True(map.Calendar!.Keeps(a), $"{a} has no column of the calendar"));
        // Nothing wild walks about the village
        foreach (string key in Areas.Where(k => k != "tundra_freezington")) Assert.Contains(map.Zones, z => z.Place == key);
        string[] later = { "Regirock", "Regice", "Registeel", "Regieleki", "Regidrago", "Articuno", "Zapdos", "Moltres", "Cobalion", "Terrakion",
            "Virizion", "Glastrier", "Spectrier", "Calyrex" };
        foreach (var slot in map.Zones.SelectMany(z => z.Slots.Concat(z.Rustle).Concat(z.Fishing)))
        {
            var species = PokemonDatabase.Get(slot.Species) ?? PokemonDatabase.SpeciesOfForm(slot.Species);
            Assert.True(species != null, slot.Species);
            Assert.True(species!.DexNumbers!.ContainsKey("crown-tundra"), $"{slot.Species} is not of the tundra's Pokédex");
            Assert.DoesNotContain(species.Name, later);
            Assert.InRange(slot.MinLevel, 62, 68);
            Assert.InRange(slot.MaxLevel, slot.MinLevel, 68);
        }
        // Every wild Pokémon comes out on ground of its own place
        var trainers = map.People.Where(p => p.TrainerId != null).ToList();
        Assert.Equal(12, trainers.Count);
        foreach (var person in trainers) Assert.NotNull(TrainerDatabase.Get(person.TrainerId!, "galar"));
        Assert.NotNull(TrainerDatabase.Get("galar_peony_1", "galar"));
        // Every marker stands in the place whose file names it, the caves' and the hill's among them
        foreach (var key in Areas)
        {
            var place = OpenPlaceFiles.Read(File.ReadAllText(Path.Combine(Folder, OpenPlaceFiles.Folder, key + ".json")), key);
            foreach (var marker in place.Markers) Assert.True(map.AreaAt(map.Marker(marker.Name)!.Pos)?.Key == key, $"{marker.Name} of {key} is in {map.AreaAt(map.Marker(marker.Name)!.Pos)?.Key}");
        }
        // A solid that is no building is held whole by its piece, or it would be drawn as a bare block over it
        foreach (var solid in map.Solids.Where(b => map.Buildings.All(x => x.Box.Name != b.Name)))
            Assert.True(map.Monuments.Any(m => m.Holds(solid)), $"{solid.Name} is drawn as a block");
        Assert.Equal(4, map.Monuments.Count(m => m.Kind == OpenMonumentKind.TitanTemple));
        Assert.Equal(4, map.Monuments.Where(m => m.Kind == OpenMonumentKind.TitanTemple).Select(m => m.Name[^1]).Distinct().Count());
    }

    [Fact]
    public void EveryDoorIsInItsBuildingsFrontAndLeadsBothWays()
    {
        var map = Open.Value;
        foreach (var (door, building) in new[] { ("tundra_station_door", "Crown Tundra Station"), ("peonys_lodge_door", "Peony's lodge"), ("mayors_house_door", "the mayor's house") })
        {
            var d = map.Doors.Single(x => x.Name == door);
            Assert.True(OpenBuildingKit.PlanOf(map.Buildings.Single(b => b.Box.Name == building), new[] { d }).DoorBay >= 0, building);
            Assert.NotNull(map.Marker(d.Out));
            var room = Rooms.Value(d.Room);
            Assert.True(room.IsWalkable(d.RoomX, d.RoomY));
            Assert.Contains(room.Warps.Where(w => w.TargetMap == Name), way => Equals(d, map.DoorBackFrom(room.Name, way.SourceX, way.SourceY)));
        }
        // The four temples' and the Max Lair's doors (GL9's second session) wait for the story, each with a hall of its own behind it
        var shut = map.Doors.Where(d => d.OpenedBy != null).ToList();
        Assert.Equal(new[] { "IcebergRuins", "IronRuins", "MaxLair", "RockPeakRuins", "SplitDecisionRuins" }, shut.Select(d => d.Room).OrderBy(r => r));
        foreach (var d in shut)
        {
            Assert.Contains(d.OpenedBy!, ScriptLibrary.Default.FlagsWritten);
            Assert.NotNull(map.Marker(d.Out));
            var hall = Rooms.Value(d.Room);
            Assert.True(hall.IsWalkable(d.RoomX, d.RoomY), d.Room);
            Assert.Contains(hall.Warps.Where(w => w.TargetMap == Name), way => Equals(d, map.DoorBackFrom(hall.Name, way.SourceX, way.SourceY)));
        }
        Assert.Equal(8, map.Doors.Count);
    }

    [Fact]
    public void TheWholeTundraIsReachedFromItsStationAndTheMountainsRoundItNeverAre()
    {
        var open = new Dictionary<string, OpenWalk>(StringComparer.OrdinalIgnoreCase);
        var grid = WorldWalk.From(Rooms.Value, open, new MapSpot("CrownTundraStation", 4, 8, Direction.Down));
        Assert.Contains(grid.Keys, m => m.Name == "Freezington_PeonysLodge");
        Assert.Contains(grid.Keys, m => m.Name == "Freezington_MayorsHouse");
        // (the train back, and the walk goes with it)
        Assert.Contains(grid.Keys, m => m.Name == "Wedgehurst_Station");
        var walk = open[Name];
        var map = Open.Value;
        Assert.Empty(walk.Unreached(map.Markers).Select(m => m.Name));
        foreach (var person in map.People) Assert.True(walk.Reaches(person.Home), $"{person.Key} stands where nobody can come");
        foreach (var trigger in map.Triggers)
        {
            var at = trigger.Shape.Base;
            (double Y, int Triangle)? ground;
            lock (OpenRegions.Reading) ground = map.Ground.Footing(at.MetresX, at.MetresZ, trigger.Shape.Max.MetresY, trigger.Shape.Min.MetresY, walkableOnly: true);
            Assert.True(ground != null && walk.Reaches(OpenPos.FromMetres(at.MetresX, ground.Value.Y, at.MetresZ)), $"the trigger {trigger.Name} can't be come to");
        }
        // Every place is come to on foot with no swim, the shrine on the peak and the lake behind its cave among them
        lock (OpenRegions.Reading)
            foreach (var marker in map.Markers)
                Assert.True(NavPath.Find(map.Land!.Nav!, map.Marker("tundra_station_door")!.Pos, marker.Pos) != null, $"{marker.Name} is not reached on foot");
        // The mountains that shut the tundra in are never climbed: not from any side
        double Top(double x, double z) { lock (OpenRegions.Reading) return map.Ground.Footing(x, z, 120, -10, walkableOnly: true)?.Y ?? double.NaN; }
        for (int i = -5; i <= 5; i++)
            foreach (var (x, z) in new[] { (i * 34, -186), (i * 34, 186), (-186, i * 34), (186, i * 34) })
                if (Top(x, z) is var y && !double.IsNaN(y))
                    Assert.False(walk.Reaches(OpenPos.FromMetres(x, y, z)), $"the mountain at {x}, {z} is walked");
    }

    private static HeadlessScriptHost Play(StoryState story, Party party, Inventory bag, string file, string script, string? room, Func<NPC?, BattleOutcome>? fight = null, params int[] answers)
    {
        var host = new HeadlessScriptHost(story, party, bag)
        {
            Fight = fight, Map = room != null ? Rooms.Value(room) : null, OpenMap = room == null ? Open.Value : null,
            OpenMapNamed = n => n == Name ? Open.Value : null, Region = RegionDatabase.Galar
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
        party.Add(new Pokemon(PokemonDatabase.Get("Cinderace")!, 70, new Random(0)));
        return party;
    }

    [Fact]
    public void TheLineRunsForAChampionAlone()
    {
        var station = Rooms.Value("Wedgehurst_Station");
        var story = new StoryState();
        station.ApplyPresence(story.Has);
        Assert.DoesNotContain(station.NPCs, n => n.Id == "tundra_line_clerk");
        story.Set("GalarHallOfFame");
        station.ApplyPresence(story.Has);
        Assert.Contains(station.NPCs, n => n.Id == "tundra_line_clerk");
        // A no leaves everything as it was
        Play(story, Team(), new Inventory(), "Wedgehurst_Station", "TundraLine", "Wedgehurst_Station", null, 1);
        Assert.Equal(0, story.Var("VAR_GALAR_TUNDRA"));
        Assert.False(story.Has("FLAG_GALAR_PEONY_AT_STATION"));
        Assert.True(station.IsWalkable(8, 7) && Rooms.Value("CrownTundraStation").IsWalkable(7, 6));
    }

    [Fact]
    public void TheFirstChapterRunsFromTheTrainToPeonysThreeLegends()
    {
        var story = new StoryState();
        story.Set("GalarHallOfFame");
        var party = Team();
        var bag = new Inventory();
        string? Next() => new[] { "galarTundraTrain", "galarTundraPeony", "galarTundraLodge" }.FirstOrDefault(o => !Objectives.Find(o)!.Done(story));

        Assert.Equal("galarTundraTrain", Next());
        var train = Play(story, party, bag, "Wedgehurst_Station", "TundraLine", "Wedgehurst_Station");
        Assert.Contains(train.Log, l => l.Contains("CrownTundraStation", StringComparison.Ordinal));
        Assert.Equal(1, story.Var("VAR_GALAR_TUNDRA"));
        Assert.True(story.Has("FLAG_GALAR_PEONY_AT_STATION"));
        Assert.Equal("galarTundraPeony", Next());
        // The lodge says nothing of legends before he has been met
        int before = story.Revision;
        Play(story, party, bag, "Freezington_PeonysLodge", "OnEnter", "Freezington_PeonysLodge");
        Assert.Equal(before, story.Revision);
        // A battle lost is a loss as anywhere, and the two are still there
        Play(story, party, bag, "tundra_slippery_slope", "TheQuarrel", null, _ => BattleOutcome.Lost);
        Assert.Equal(1, story.Var("VAR_GALAR_TUNDRA"));
        Assert.True(story.Has("FLAG_GALAR_PEONY_AT_STATION"));
        var met = Play(story, party, bag, "tundra_slippery_slope", "TheQuarrel", null);
        Assert.Contains(met.Log, l => l.StartsWith("battle galar_peony_1", StringComparison.Ordinal));
        Assert.Equal(2, story.Var("VAR_GALAR_TUNDRA"));
        Assert.False(story.Has("FLAG_GALAR_PEONY_AT_STATION"));
        Assert.True(story.Has("FLAG_GALAR_PEONIA_AT_LAIR") && story.Has("FLAG_GALAR_PEONY_AT_LODGE"));
        Assert.Equal("galarTundraLodge", Next());
        Play(story, party, bag, "tundra_slippery_slope", "Peonia", null);
        Play(story, party, bag, "Freezington_PeonysLodge", "OnEnter", "Freezington_PeonysLodge");
        Assert.Equal(3, story.Var("VAR_GALAR_TUNDRA"));
        Assert.Null(Next());
        // (told of, the first legend is the next thing to do: CrownTundraStoryTests goes on from here)
        Assert.True(story.Has("FLAG_GALAR_TUNDRA_POKEDEX"));
        // Come in again it plays nothing; and the train runs both ways
        before = story.Revision;
        foreach (var (file, script, room) in new (string, string, string?)[] { ("Freezington_PeonysLodge", "OnEnter", "Freezington_PeonysLodge"),
            ("Freezington_PeonysLodge", "Peony", "Freezington_PeonysLodge"), ("Freezington_PeonysLodge", "Keeper", "Freezington_PeonysLodge"),
            ("tundra_slippery_slope", "LairDoor", null),
            ("tundra_frostpoint_field", "TheTemple", null), ("tundra_three_point_pass", "TheTemple", null), ("tundra_giants_bed", "TheRockTemple", null),
            ("tundra_giants_bed", "TheSplitTemple", null), ("tundra_old_cemetery", "TheLargestGrave", null), ("tundra_crown_shrine", "TheEmptySeat", null) })
            Play(story, party, bag, file, script, room);
        Assert.Equal(before, story.Revision);
        Assert.Contains(Play(story, party, bag, "CrownTundraStation", "Attendant", "CrownTundraStation").Log, l => l.Contains("Wedgehurst_Station", StringComparison.Ordinal));
        Assert.Contains(Play(story, party, bag, "Wedgehurst_Station", "TundraLine", "Wedgehurst_Station").Log, l => l.Contains("CrownTundraStation", StringComparison.Ordinal));
        Assert.Equal(3, story.Var("VAR_GALAR_TUNDRA"));
    }

    [Fact]
    public void TheQuarrelPlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var host = new HeadlessScriptHost { Region = RegionDatabase.Galar, OpenMap = Open.Value, OpenMapNamed = n => n == Name ? Open.Value : null };
            host.Story.SetVar("VAR_GALAR_TUNDRA", 1);
            host.Story.Set("FLAG_GALAR_PEONY_AT_STATION");
            host.Party.Add(new Pokemon(PokemonDatabase.Get("Cinderace")!, 70, new Random(0)));
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("TheQuarrel", "tundra_slippery_slope")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.Equal(2, host.Story.Var("VAR_GALAR_TUNDRA"));
            ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
        }
        Assert.Equal(ends[0], ends[1]);
    }

    [Fact]
    public void TheTundrasScriptsStoreNoObjectiveOverTheOnesAChampionStillHas()
    {
        foreach (string file in new[] { "Wedgehurst_Station", "tundra_slippery_slope", "Freezington_PeonysLodge" })
            Assert.DoesNotContain("objective galarTundra", File.ReadAllText(GameDataFiles.PathOf(Path.Combine("scripts", file + ".txt"))));
        for (int count = 0; count <= 3; count++)
        {
            var story = new StoryState();
            story.Set("GalarHallOfFame");
            story.SetVar("VAR_GALAR_STORY", 46);
            story.SetVar("VAR_GALAR_TUNDRA", count);
            Assert.DoesNotContain("Tundra", Objectives.Current(story, RegionDatabase.Galar)!.Name);
        }
    }
}
