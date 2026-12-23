using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Isle of Armor (plan 33 · GL8, its first session; <c>docs/mechanics/rulings.md</c>, "The Isle of Armor"): Galar's
/// second open map, in a folder and a bake of its own, its places with their songs, weather, wild Pokémon and trainers,
/// the line from Wedgehurst once the Hall of Fame is entered, the walk of the whole isle, the sea that ends where the
/// bake does, and the first chapter to Mustard's welcome, in both versions.
/// </summary>
public class IsleOfArmorTests
{
    private const string Name = "IsleOfArmor";
    private static Region Region => RegionDatabase.Get(RegionDatabase.Galar)!;
    private static string Folder => Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", "isle_of_armor");
    private static readonly Lazy<OpenMap> Open = new(() => OpenRegions.Load(Region).Single(m => m.Name == Name));
    private static readonly Lazy<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static readonly string[] Areas = { "armor_workout_sea", "armor_fields_of_honor", "armor_soothing_wetlands", "armor_forest_of_focus",
        "armor_challenge_beach", "armor_challenge_road", "armor_loop_lagoon", "armor_training_lowlands", "armor_potbottom_desert",
        "armor_honeycalm_island", "armor_brawlers_cave", "armor_warm_up_tunnel" };

    [Fact]
    public void TheIsleIsGalarsSecondOpenMapInAFolderOfItsOwn()
    {
        // (the Crown Tundra is its third since plan 33 · GL9, its folder read before the isle's: CrownTundraTests)
        Assert.Equal(new[] { "Galar", "CrownTundra", Name }, Region.OpenMaps);
        var folders = OpenRegions.FoldersOf(Region).Select(f => Path.GetFileName(f)).ToList();
        Assert.Equal(new[] { "galar", "crown_tundra", "isle_of_armor" }, folders);
        Assert.Equal("Galar", OpenRegions.RegionOfFolder("isle_of_armor"));
        Assert.True(OpenRegions.IsOpenMap(Name));
        Assert.All(Areas, a => Assert.Equal(Name, OpenRegions.MapOfArea(a)));
        // Each map has its own land: the mainland's chunks and the isle's never share a bake, a horizon or a mesh
        var maps = OpenRegions.Load(Region);
        var isle = maps.Single(m => m.Name == Name);
        Assert.NotSame(maps[0].Land, isle.Land);
        Assert.DoesNotContain(isle.Land!.Chunks, c => c.X is < -6 or > 5 || c.Z is < -6 or > 5);
        // A region of one folder has that one alone, and one that isn't open none
        Assert.Single(OpenRegions.FoldersOf(RegionDatabase.Get(RegionDatabase.Carpathia)!));
        Assert.Empty(OpenRegions.FoldersOf(RegionDatabase.Get(RegionDatabase.Sinnoh)!));
        // A line said on the isle is Galar's, for the voices
        Assert.Equal("galar", VoiceCatalogue.RegionOf("script:armor_fields_of_honor.TheRival#0.0"));
    }

    [Fact]
    public void TheBakeIsWhatTheDescriptionsGive()
    {
        var files = OpenWorldBake.RegionBake.Files(OpenWorldBake.RegionDescription.Read(Folder));
        var differences = OpenWorldBake.RegionBake.Differences(Path.Combine(Folder, "baked"), files);
        Assert.True(differences.Count == 0, "run `dotnet run --project tools/OpenWorldBake -- isle_of_armor`:\n" + string.Join("\n", differences.Take(10)));
    }

    [Fact]
    public void EveryPlaceHasItsSongItsWeatherAndWildPokemonOfTheIslesOwnPokedex()
    {
        var map = Open.Value;
        Assert.Equal(Areas, map.Areas.Select(a => a.Key));
        Assert.All(map.Areas, a => Assert.False(string.IsNullOrEmpty(a.Music), a.Key));
        foreach (string key in Areas.Where(k => k is not ("armor_brawlers_cave" or "armor_warm_up_tunnel")))
            Assert.True(map.Calendar!.Keeps(key), $"{key} has no column of the calendar");
        foreach (string key in Areas) Assert.Contains(map.Zones, z => z.Place == key);
        foreach (var slot in map.Zones.SelectMany(z => z.Slots.Concat(z.Rustle)))
        {
            var species = PokemonDatabase.Get(slot.Species) ?? PokemonDatabase.SpeciesOfForm(slot.Species);
            Assert.True(species != null, slot.Species);
            Assert.True(species!.DexNumbers!.ContainsKey("isle-of-armor"), $"{slot.Species} is not of the isle's Pokédex");
            Assert.InRange(slot.MinLevel, 58, 64);
            Assert.InRange(slot.MaxLevel, slot.MinLevel, 64);
        }
        foreach (var person in map.People.Where(p => p.TrainerId != null)) Assert.NotNull(TrainerDatabase.Get(person.TrainerId!, "galar"));
        foreach (string id in new[] { "galar_klara_1", "galar_avery_1", "galar_mustard_1" }) Assert.NotNull(TrainerDatabase.Get(id, "galar"));
        // The caves are areas of their own under the ridges, and the land over them is not
        Assert.Equal("armor_brawlers_cave", map.AreaAt(OpenPos.FromMetres(-102, 2.9, -45))!.Key);
        Assert.NotEqual("armor_brawlers_cave", map.AreaAt(OpenPos.FromMetres(-102, 20, -45))!.Key);
        Assert.Equal("armor_workout_sea", map.AreaAt(OpenPos.FromMetres(0, -1.1, 160))!.Key);
    }

    [Fact]
    public void EveryDoorAgainstABuildingIsInItsFront()
    {
        var map = Open.Value;
        // (the station is the kit's; the dojo's hall a monument of its own, whose doors are painted in the middle of its front)
        var station = map.Buildings.Single(b => b.Box.Name == "Armor Station");
        Assert.True(OpenBuildingKit.PlanOf(station, new[] { map.Doors.Single(d => d.Name == "armor_station_door") }).DoorBay >= 0);
        var hall = map.Monuments.Single(m => m.Kind == OpenMonumentKind.DojoHall);
        Assert.Equal((map.Doors.Single(d => d.Name == "master_dojo_door").Shape.Middle.X), (hall.Box.Min.X + hall.Box.Max.X) / 2);
        foreach (string door in new[] { "armor_station_door", "master_dojo_door" })
        {
            var d = map.Doors.Single(x => x.Name == door);
            Assert.NotNull(map.Marker(d.Out));
            var room = Rooms.Value(d.Room);
            Assert.True(room.IsWalkable(d.RoomX, d.RoomY));
            Assert.Contains(room.Warps.Where(w => w.TargetMap == Name), way => Equals(d, map.DoorBackFrom(room.Name, way.SourceX, way.SourceY)));
        }
    }

    [Fact]
    public void TheWholeIsleIsReachedFromItsStationAndTheRidgesNeverAre()
    {
        var open = new Dictionary<string, OpenWalk>(StringComparer.OrdinalIgnoreCase);
        var grid = WorldWalk.From(Rooms.Value, open, new MapSpot("ArmorStation", 7, 6, Direction.Down));
        Assert.Contains(grid.Keys, m => m.Name == "MasterDojo");
        // (the train back: the station's attendant warps, and the walk goes with her)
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
        // The ridge over Brawlers' Cave, the tunnel's ridge and the desert's wall are banks nobody walks
        double Top(double x, double z) { lock (OpenRegions.Reading) return map.Ground.Footing(x, z, 100, -10, walkableOnly: true)!.Value.Y; }
        Assert.False(walk.Reaches(OpenPos.FromMetres(-140, Top(-140, -44), -44)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(150, Top(150, 75), 75)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(60, Top(60, 112), 112)));
        // and the desert, the lagoon and the summit are come to on foot, with no swim
        lock (OpenRegions.Reading)
            foreach (string marker in new[] { "potbottom_desert", "loop_lagoon", "tower_of_waters_back", "tower_of_darkness_back", "training_lowlands" })
                Assert.True(WalkedOnly(map, "armor_station_door", marker), $"{marker} is not reached on foot");
    }

    // Whether the navigation mesh has a way from one marker to another for a walker who can't swim
    private static bool WalkedOnly(OpenMap map, string from, string to) =>
        NavPath.Find(map.Land!.Nav!, map.Marker(from)!.Pos, map.Marker(to)!.Pos) != null;

    [Fact]
    public void TheSeaEndsWhereTheBakeDoesAndABodyAfloatStopsThere()
    {
        var map = Open.Value;
        lock (OpenRegions.Reading)
        {
            var start = OpenPos.FromMetres(-84, map.Ground.Footing(-84, 116, 20, -10, walkableOnly: true)!.Value.Y, 116);
            var field = new OpenField(map, start, 0) { Grants = MovementGrants.Swim };
            field.Player.SwimOnTheBikeOnly = true;
            field.Player.Body.GetOnTheBike();
            for (int i = 0; i < 6000; i++)
            {
                field.Player.Step(field.Map, new OpenInput(0, 1, Run: true), field.Grants);
                Assert.False(field.Player.Body.Caught);
            }
            Assert.Equal(OpenStance.Swimming, field.Player.Body.Stance);
            Assert.InRange(field.Player.Pos.MetresZ, 191, 192);
        }
        Assert.True(map.Ground.PastTheLand(0, 193));
        Assert.False(map.Ground.PastTheLand(0, 191));
        // A ground of no baked land has no such edge
        Assert.False(new OpenGround(null, new[] { OpenBox.Metres("floor", -5, 0, -5, 5, 1, 5) }).PastTheLand(100, 100));
    }

    [Fact]
    public void TheLineLeavesWedgehurstOnlyForAChampion()
    {
        var station = Rooms.Value("Wedgehurst_Station");
        var story = new StoryState();
        station.ApplyPresence(story.Has);
        Assert.DoesNotContain(station.NPCs, n => n.Id == "armor_line_clerk");
        story.Set("GalarHallOfFame");
        station.ApplyPresence(story.Has);
        Assert.Contains(station.NPCs, n => n.Id == "armor_line_clerk");
    }

    [Theory]
    [InlineData(1, "klara", false)]
    [InlineData(2, "avery", false)]
    [InlineData(1, "klara", true)]
    public void TheFirstChapterRunsFromTheTrainToMustardsWelcome(int version, string rival, bool lostToMustard)
    {
        var story = new StoryState();
        story.Set("GalarHallOfFame");
        story.SetVar("VAR_GALAR_VERSION", version);
        story.SetVar("VAR_GALAR_STORY", 47);
        foreach (string done in new[] { "FLAG_GALAR_LEON_TOWER_WON", "FLAG_GALAR_SHIELBERT_BEATEN", "FLAG_GALAR_SORDWARD_BEATEN" }) story.Set(done);
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Rillaboom")!, 65, new Random(0)));
        var bag = new Inventory();
        HeadlessScriptHost Play(string file, string script, string? room, Func<PokemonPlatinumEngine.Overworld.NPC?, BattleOutcome>? fight = null)
        {
            var host = new HeadlessScriptHost(story, party, bag)
            {
                Fight = fight, Map = room != null ? Rooms.Value(room) : null, OpenMap = room == null ? Open.Value : null,
                OpenMapNamed = n => n == Name ? Open.Value : null, Region = RegionDatabase.Galar
            };
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }
        string? Next() => Objectives.Current(story, RegionDatabase.Galar)?.Name;
        string flag = rival.ToUpperInvariant();

        Assert.Equal("galarArmorTrain", Next());
        var train = Play("Wedgehurst_Station", "ArmorLine", "Wedgehurst_Station");
        Assert.Contains(train.Log, l => l.Contains("ArmorStation", StringComparison.Ordinal));
        Assert.Equal(1, story.Var("VAR_GALAR_ARMOR"));
        Assert.True(story.Has($"FLAG_GALAR_{flag}_AT_STATION"));
        Assert.Equal("galarArmorRival", Next());
        // Outside the station the version's rival, and never the other's
        var met = Play("armor_fields_of_honor", "TheRival", null);
        Assert.Contains(met.Log, l => l.StartsWith($"battle galar_{rival}_1", StringComparison.Ordinal));
        Assert.Equal(2, story.Var("VAR_GALAR_ARMOR"));
        Assert.False(story.Has($"FLAG_GALAR_{flag}_AT_STATION"));
        Assert.Equal("galarArmorDojo", Next());
        // The towers' doors are shut: a line each and nothing more
        int before = story.Revision;
        Play("armor_challenge_beach", "TowerOfDarkness", null);
        Play("armor_challenge_road", "TowerOfWaters", null);
        Assert.Equal(before, story.Revision);
        // Honey's welcome and Mustard's: won or lost he takes the player on, and the rival is there from then on
        var dojo = Play("MasterDojo", "OnEnter", "MasterDojo", lostToMustard ? _ => BattleOutcome.Lost : null);
        Assert.Contains(dojo.Log, l => l.StartsWith("battle galar_mustard_1", StringComparison.Ordinal));
        Assert.Equal(3, story.Var("VAR_GALAR_ARMOR"));
        Assert.True(story.Has("FLAG_GALAR_MUSTARD_IN_DOJO"));
        Assert.True(story.Has($"FLAG_GALAR_{flag}_AT_DOJO"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Black Belt")!));
        // (the story goes on in IsleOfArmorStoryTests)
        Assert.Equal("galarArmorTrials", Next());
        // Come to again it plays nothing, and the train runs both ways
        Assert.DoesNotContain(Play("MasterDojo", "OnEnter", "MasterDojo").Log, l => l.StartsWith("battle", StringComparison.Ordinal));
        Assert.Contains(Play("ArmorStation", "Attendant", "ArmorStation").Log, l => l.Contains("Wedgehurst_Station", StringComparison.Ordinal));
    }

    [Fact]
    public void TheRivalOutsideTheStationPlayedAndSkippedLeavesTheSame()
    {
        foreach (int version in new[] { 1, 2 })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Galar, OpenMap = Open.Value, OpenMapNamed = n => n == Name ? Open.Value : null };
                host.Story.SetVar("VAR_GALAR_VERSION", version);
                host.Story.SetVar("VAR_GALAR_ARMOR", 1);
                host.Story.Set(version == 1 ? "FLAG_GALAR_KLARA_AT_STATION" : "FLAG_GALAR_AVERY_AT_STATION");
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Rillaboom")!, 65, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find("TheRival", "armor_fields_of_honor")!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.Equal(2, host.Story.Var("VAR_GALAR_ARMOR"));
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.Equal(ends[0], ends[1]);
        }
    }

    [Theory]
    [InlineData(RegionDatabase.Galar)]
    [InlineData(RegionDatabase.Paldea)]
    public void NoMonumentStandsOnItsOwnSolid(string region)
    {
        // A solid under a metre and a half tall was taken for the ground under its own bench, hedge or low wall, which
        // hung in the air over it (found at Armor Station; Wedgehurst's and Mesagoza's benches too)
        int own = 0;
        foreach (var map in OpenRegions.Load(RegionDatabase.Get(region)!))
            foreach (var m in map.Monuments)
                foreach (var s in map.Solids.Where(s => m.Holds(s) && s.Max.Y - m.Box.Min.Y is > 300 and <= 1500))
                {
                    float foot;
                    lock (OpenRegions.Reading) foot = PokemonPlatinumEngine.Graphics.OpenWorld.OpenBuildingKit.FootOf(map, m, map.Ground);
                    Assert.True(Math.Abs(foot * 1000 - s.Max.Y) > 50, $"{map.Name}: {m.Name} stands on its own solid at {foot} m");
                    own++;
                }
        Assert.True(own > 0);
    }

    [Theory]
    [InlineData("Wedgehurst_Station.txt")]
    [InlineData("armor_fields_of_honor.txt")]
    [InlineData("MasterDojo.txt")]
    [InlineData("TowerOfDarkness.txt")]
    [InlineData("TowerOfWaters.txt")]
    [InlineData("armor_honeycalm_island.txt")]
    public void TheIslesScriptsHideNoObjectiveAChampionStillHas(string file)
    {
        // The isle's are read from VAR_GALAR_ARMOR; one stored by a script would stand over the Weald's, Leon's and
        // the brothers', which a Champion may ride past
        string text = System.IO.File.ReadAllText(GameDataFiles.PathOf(System.IO.Path.Combine("scripts", file)));
        Assert.DoesNotContain("objective galarArmor", text);
        Assert.DoesNotContain("objective galarFree", text);
        for (int count = 0; count <= 15; count++)
        {
            var story = new StoryState();
            story.Set("GalarHallOfFame");
            story.SetVar("VAR_GALAR_STORY", 46);
            story.SetVar("VAR_GALAR_ARMOR", count);
            Assert.Equal("galarWeald", Objectives.Current(story, RegionDatabase.Galar)?.Name);
        }
    }
}
