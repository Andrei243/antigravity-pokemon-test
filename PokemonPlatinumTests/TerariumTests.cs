using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Blueberry Academy and the Terarium (plan 34 · PD11, its first session; <c>docs/mechanics/rulings.md</c>, "The Terarium"):
/// Paldea's third open map, in a folder and a bake of its own as Kitakami is, its places with their songs, weather, wild
/// Pokémon and trainers, the walk of the whole dome, the academy's rooms, and the chapter from Cyrano's invitation through
/// the BB League's four, in any order, to the match agreed with Kieran.
/// </summary>
public class TerariumTests
{
    private const string Name = "Terarium";
    private static Region Region => RegionDatabase.Get(RegionDatabase.Paldea)!;
    private static string Folder => Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", "terarium");
    private static readonly Held<OpenMap> Open = new(() => OpenRegions.Load(Region).Single(m => m.Name == Name));
    private static readonly Held<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static readonly string[] Areas = { "terarium_central_plaza", "terarium_savanna_biome", "terarium_coastal_biome", "terarium_canyon_biome",
        "terarium_polar_biome", "terarium_chargestone_cavern", "terarium_torchlit_labyrinth" };

    [Fact]
    public void TheTerariumIsAnOpenMapOfPaldeasInAFolderOfItsOwn()
    {
        Assert.Contains(Name, Region.OpenMaps);
        Assert.Equal("Paldea", Region.OpenMaps[0]);
        Assert.Equal("Paldea", OpenRegions.RegionOfFolder("terarium"));
        Assert.All(Areas, a => Assert.Equal(Name, OpenRegions.MapOfArea(a)));
        Assert.DoesNotContain(Open.Value.Land!.Chunks, c => c.X is < -6 or > 5 || c.Z is < -6 or > 5);
        Assert.Equal("paldea", VoiceCatalogue.RegionOf("script:terarium_central_plaza.TheTour#0.0"));
        Assert.Equal("paldea", VoiceCatalogue.RegionOf("script:Blueberry_LeagueClub.OnEnter#0.0"));
        // Its Pokédex is handed over in the academy's hall, never by the crossing (its second session: IndigoDiskTests)
        Assert.DoesNotContain("blueberry", Region.Dexes);
        Assert.Contains("blueberry", Region.AllDexes);
    }

    [Fact]
    public void TheBakeIsWhatTheDescriptionsGive() => WholeBake.IsWhatTheDescriptionsGive("terarium");

    [Fact]
    public void EveryPlaceHasItsSongItsWeatherAndWildPokemonOfTheAcademysOwnPokedex()
    {
        var map = Open.Value;
        Assert.Equal(Areas, map.Areas.Select(a => a.Key));
        Assert.All(map.Areas, a => Assert.False(string.IsNullOrEmpty(a.Music), a.Key));
        Assert.All(Areas, a => Assert.True(map.Calendar!.Keeps(a), $"{a} has no column of the calendar"));
        // Nothing wild walks the plaza
        foreach (string key in Areas.Where(k => k != "terarium_central_plaza")) Assert.Contains(map.Zones, z => z.Place == key);
        Assert.DoesNotContain(map.Zones, z => z.Place == "terarium_central_plaza");
        // What the story or a purse brings walks about nowhere by itself: the paradox Pokémon, Terapagos, Pecharunt; and the
        // regions' first partners stand only in the four zones the League club's dues open (IndigoDiskTests)
        string[] later = RegionDatabase.All.SelectMany(r => r.Starters).Concat(new[] { "Gouging Fire", "Raging Bolt", "Iron Crown", "Iron Boulder", "Walking Wake",
            "Iron Leaves", "Terapagos", "Pecharunt", "Hydrapple", "Archaludon" }).ToArray();
        foreach (var slot in map.Zones.Where(z => z.OpenedBy == null).SelectMany(z => z.Slots.Concat(z.Rustle).Concat(z.Fishing)))
        {
            var species = PokemonDatabase.Get(slot.Species) ?? PokemonDatabase.SpeciesOfForm(slot.Species);
            Assert.True(species != null, slot.Species);
            Assert.True(species!.DexNumbers!.ContainsKey("blueberry"), $"{slot.Species} is not of the academy's Pokédex");
            Assert.DoesNotContain(species.Name, later);
            Assert.InRange(slot.MinLevel, 66, 72);
            Assert.InRange(slot.MaxLevel, slot.MinLevel, 72);
        }
        var trainers = map.People.Where(p => p.TrainerId != null).ToList();
        Assert.Equal(14, trainers.Count);
        foreach (var key in Areas)
        {
            var place = OpenPlaceFiles.Read(File.ReadAllText(Path.Combine(Folder, OpenPlaceFiles.Folder, key + ".json")), key);
            foreach (var marker in place.Markers) Assert.True(map.AreaAt(map.Marker(marker.Name)!.Pos)?.Key == key, $"{marker.Name} of {key} is in {map.AreaAt(map.Marker(marker.Name)!.Pos)?.Key}");
        }
        // A solid that is no building is held whole by its piece, or it would be drawn as a bare block over it
        foreach (var solid in map.Solids.Where(b => map.Buildings.All(x => x.Box.Name != b.Name)))
            Assert.True(map.Monuments.Any(m => m.Kind != OpenMonumentKind.TerariumDome && m.Holds(solid)), $"{solid.Name} is drawn as a block");
        Assert.Single(map.Monuments, m => m.Kind == OpenMonumentKind.TerariumDome);
        Assert.Equal(4, map.Monuments.Count(m => m.Kind == OpenMonumentKind.BattleCourt));
        Assert.Equal(4, map.Monuments.Count(m => m.Kind == OpenMonumentKind.RingBeacon));
        Assert.Equal(new[] { '1', '1', '2', '2', '3', '3', '4', '4' }, map.Monuments.Where(m => m.Kind == OpenMonumentKind.BiomePillar).Select(m => m.Name[^1]).Order());
    }

    /// <summary>The academy's rule: every trainer of its is fought two against two, with at least two Pokémon to do it with.</summary>
    [Fact]
    public void EveryBattleOfTheAcademysIsADouble()
    {
        var own = TrainerDatabase.OfRegion("paldea").Where(t => t.Id.StartsWith("paldea_bb_", StringComparison.Ordinal)
            || t.Id is "paldea_crispin" or "paldea_lacey_1" or "paldea_lacey_2" or "paldea_amarys" or "paldea_drayton"
                or "paldea_kieran_champion" or "paldea_kieran_rematch" or "paldea_crispin_rematch" or "paldea_lacey_rematch"
                or "paldea_amarys_rematch" or "paldea_drayton_rematch").ToList();
        Assert.Equal(28, own.Count);
        Assert.All(own, t => Assert.True(t.DoubleBattle && t.Party.Count >= 2, t.Id));
        foreach (string id in new[] { "paldea_crispin", "paldea_lacey_2", "paldea_amarys", "paldea_drayton", "paldea_kieran_champion", "paldea_kieran_rematch",
            "paldea_crispin_rematch", "paldea_lacey_rematch", "paldea_amarys_rematch", "paldea_drayton_rematch" })
        {
            var four = own.Single(t => t.Id == id);
            Assert.Equal(6, four.Party.Count);
            Assert.True(four.TeraOrb && four.Party[^1].TeraType != null, id);
        }
        // Someone of an open map told to fight as one of them does so two against two
        var npc = new Trainer { Name = "Crispin", TrainerClass = "Elite Four" };
        TrainerDatabase.Fill(npc, own.Single(t => t.Id == "paldea_crispin"));
        Assert.True(npc.DoubleBattle);
    }

    [Fact]
    public void TheLiftLeadsBothWaysAndTheAcademysRoomsLeadToOneAnother()
    {
        var map = Open.Value;
        var door = Assert.Single(map.Doors);
        Assert.Equal("Blueberry_EntranceHall", door.Room);
        Assert.True(OpenBuildingKit.PlanOf(map.Buildings.Single(b => b.Box.Name == "the lift house"), new[] { door }).DoorBay >= 0);
        var hall = Rooms.Value(door.Room);
        Assert.True(hall.IsWalkable(door.RoomX, door.RoomY));
        Assert.Contains(hall.Warps.Where(w => w.TargetMap == Name), way => Equals(door, map.DoorBackFrom(hall.Name, way.SourceX, way.SourceY)));
        Assert.Contains(hall.Everyone, n => n.IsHealingNurse);
    }

    [Fact]
    public void TheWholeTerariumIsReachedFromItsLiftAndTheDomesWallNeverIs()
    {
        var open = new Dictionary<string, OpenWalk>(StringComparer.OrdinalIgnoreCase);
        var grid = WorldWalk.From(Rooms.Value, open, new MapSpot("Blueberry_EntranceHall", 8, 11, Direction.Up));
        Assert.Contains(grid.Keys, m => m.Name == "Blueberry_Classroom");
        Assert.Contains(grid.Keys, m => m.Name == "Blueberry_LeagueClub");
        Assert.Contains(grid.Keys, m => m.Name == "Mesagoza_AcademyHall");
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
        // Every place is come to on foot with no swim, the island over its bar and the far table over the arch among them
        lock (OpenRegions.Reading)
            foreach (var marker in map.Markers)
                Assert.True(NavPath.Find(map.Land!.Nav!, map.Marker("terarium_lift_door")!.Pos, marker.Pos) != null, $"{marker.Name} is not reached on foot");
        // The wall the dome stands on is never climbed: not from any side
        double Top(double x, double z) { lock (OpenRegions.Reading) return map.Ground.Footing(x, z, 120, -10, walkableOnly: true)?.Y ?? double.NaN; }
        for (int i = 0; i < 36; i++)
        {
            double x = 178 * Math.Cos(i * Math.PI / 18), z = 178 * Math.Sin(i * Math.PI / 18);
            if (Top(x, z) is var y && !double.IsNaN(y)) Assert.False(walk.Reaches(OpenPos.FromMetres(x, y, z)), $"the wall at {x}, {z} is walked");
        }
    }

    // ------------------------------------------------------------------ the chapter

    /// <summary>A game past Kitakami's tale, its story, team and bag.</summary>
    private sealed class Game
    {
        public readonly StoryState Story = new();
        public readonly Party Party = new();
        public readonly Inventory Bag = new();

        /// <summary>One set of rooms for the whole game, so whoever a scene walked about is where it left them the next time.</summary>
        public readonly Func<string, Map> Rooms = MapDatabase.Fresh();

        public Game()
        {
            Story.Set("PaldeaHallOfFame");
            Story.SetVar("VAR_PALDEA_KITAKAMI", 16);
            Story.Set("FLAG_PALDEA_OGERPON_CAUGHT");
            Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 80, new Random(0)));
            Party.Add(new Pokemon(PokemonDatabase.Get("Garganacl")!, 80, new Random(1)));
        }

        public int Count => Story.Var("VAR_PALDEA_BLUEBERRY");
        public string[] There() => Open.Value.People.Where(p => (p.ShownBy == null || Story.Has(p.ShownBy)) && (p.HiddenBy == null || !Story.Has(p.HiddenBy))).Select(p => p.Key).ToArray();

        public string[] In(string room)
        {
            var map = Rooms(room);
            // (come to afresh: a scene's own hide and show hold no longer)
            foreach (var person in map.Everyone) person.Forced = null;
            map.ApplyPresence(Story.Has);
            return map.NPCs.Select(n => n.Id ?? "").ToArray();
        }

        public HeadlessScriptHost Play(string file, string script, bool inRoom = false, Func<NPC?, BattleOutcome>? fight = null, bool hurry = false, params int[] answers)
        {
            var host = new HeadlessScriptHost(Story, Party, Bag)
            {
                Fight = fight, OpenMap = inRoom ? null : Open.Value, OpenMapNamed = n => n == Name ? Open.Value : null, Region = RegionDatabase.Paldea
            };
            if (inRoom)
            {
                var room = Rooms(file);
                foreach (var person in room.Everyone) person.Forced = null;
                room.ApplyPresence(Story.Has);
                host.Map = room;
                host.PlayerTile = (room.Warps[0].SourceX, room.Warps[0].SourceY - 1);
                host.PlayerFacing = Direction.Up;
            }
            foreach (int a in answers) host.Answers.Enqueue(a);
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find(script, file) ?? throw new InvalidOperationException($"no script {file}.{script}"), null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }

        public HeadlessScriptHost Cross(string trigger)
        {
            var t = Open.Value.Triggers.Single(x => x.Name == trigger);
            if (t.Variable is { Length: > 0 } variable) Assert.Equal(t.Value, Story.Var(variable));
            return Play(t.Place, t.Script);
        }

        public string? Next() => Objectives.All.Where(o => o.Name.StartsWith("paldeaBlueberry", StringComparison.Ordinal)).OrderBy(o => o.Id).FirstOrDefault(o => !o.Done(Story))?.Name;
        public string[] Fights(HeadlessScriptHost host) => host.Log.Where(l => l.StartsWith("battle ", StringComparison.Ordinal)).Select(l => l.Split(' ')[1]).ToArray();
    }

    [Fact]
    public void CyranoComesForAStudentOnceKitakamisTaleIsTold()
    {
        var g = new Game();
        g.Story.Unset("FLAG_PALDEA_OGERPON_CAUGHT");
        Assert.DoesNotContain("blueberry_director", g.In("Mesagoza_AcademyHall"));
        g.Story.Set("FLAG_PALDEA_OGERPON_CAUGHT");
        Assert.Contains("blueberry_director", g.In("Mesagoza_AcademyHall"));
        // A no leaves everything as it was
        int before = g.Story.Revision;
        g.Play("Mesagoza_AcademyHall", "BlueberryDirector", inRoom: true, answers: 1);
        Assert.Equal(before, g.Story.Revision);
        Assert.Equal("paldeaBlueberryInvite", g.Next());
        var asked = g.Play("Mesagoza_AcademyHall", "BlueberryDirector", inRoom: true);
        Assert.Contains(asked.Log, l => l.Contains("Blueberry_EntranceHall", StringComparison.Ordinal));
        Assert.Equal(1, g.Count);
        Assert.DoesNotContain("blueberry_director", g.In("Mesagoza_AcademyHall"));
        Assert.Contains("blueberry_attendant", g.In("Mesagoza_AcademyHall"));
        // The flight goes both ways from then on
        Assert.Contains(g.Play("Mesagoza_AcademyHall", "BlueberryFlight", inRoom: true).Log, l => l.Contains("Blueberry_EntranceHall", StringComparison.Ordinal));
        Assert.Contains(g.Play("Blueberry_EntranceHall", "FlightHome", inRoom: true).Log, l => l.Contains("Mesagoza_AcademyHall", StringComparison.Ordinal));
        Assert.True(Rooms.Value("Mesagoza_AcademyHall").IsWalkable(7, 10) && Rooms.Value("Blueberry_EntranceHall").IsWalkable(8, 11));
    }

    private static Game Shown(bool lost = false)
    {
        var g = new Game();
        g.Play("Mesagoza_AcademyHall", "BlueberryDirector", inRoom: true);
        Assert.Equal("paldeaBlueberryWelcome", g.Next());
        Assert.Contains("lacey_hall", g.In("Blueberry_EntranceHall"));
        var welcome = g.Play("Blueberry_EntranceHall", "OnEnter", inRoom: true, fight: _ => lost ? BattleOutcome.Lost : BattleOutcome.Won);
        Assert.Equal(new[] { "paldea_lacey_1" }, g.Fights(welcome));
        Assert.Equal(2, g.Count);
        Assert.DoesNotContain("lacey_hall", g.In("Blueberry_EntranceHall"));
        Assert.Contains("lacey_plaza", g.There());
        Assert.Equal("paldeaBlueberryTour", g.Next());
        g.Cross("the_tour");
        Assert.Equal(3, g.Count);
        Assert.DoesNotContain("lacey_plaza", g.There());
        // Nobody's trial begins before the League has the player's name
        foreach (var (file, who) in new[] { ("terarium_savanna_biome", "Crispin"), ("terarium_canyon_biome", "Amarys") }) Assert.Empty(g.Play(file, who).Asked);
        foreach (string who in new[] { "lacey_court", "drayton_court" }) Assert.DoesNotContain(who, g.There());
        Assert.Equal("paldeaBlueberryClub", g.Next());
        foreach (string who in new[] { "kieran_club", "carmine_club", "drayton_club" }) Assert.Contains(who, g.In("Blueberry_LeagueClub"));
        g.Play("Blueberry_LeagueClub", "OnEnter", inRoom: true);
        Assert.Equal(4, g.Count);
        Assert.Equal("paldeaBlueberryFour", g.Next());
        foreach (string who in new[] { "kieran_club", "drayton_club" }) Assert.DoesNotContain(who, g.In("Blueberry_LeagueClub"));
        foreach (string who in new[] { "crispin_court", "lacey_court", "amarys_court", "drayton_court" }) Assert.Contains(who, g.There());
        return g;
    }

    private static (int X, int Y) Where(Game g)
    {
        var kieran = g.Rooms("Blueberry_LeagueClub").Everyone.Single(n => n.Id == "kieran_club");
        return (kieran.GridX, kieran.GridY);
    }

    private static void BeatCrispin(Game g)
    {
        g.Play("terarium_savanna_biome", "Crispin");
        Assert.Equal(1, g.Story.Var("VAR_PALDEA_BB_CRISPIN"));
        g.Cross("a_smoky_herb");
        g.Cross("a_red_pepper_bush");
        Assert.Empty(g.Fights(g.Play("terarium_savanna_biome", "Crispin")));
        g.Cross("a_red_pepper_bush");
        g.Cross("a_sour_berry_bush");
        // Eaten, and a battle put off is asked for again without another sandwich
        Assert.Empty(g.Fights(g.Play("terarium_savanna_biome", "Crispin", answers: 1)));
        Assert.Equal(2, g.Story.Var("VAR_PALDEA_BB_CRISPIN"));
        g.Play("terarium_savanna_biome", "Crispin", fight: _ => BattleOutcome.Lost);
        Assert.Equal(2, g.Story.Var("VAR_PALDEA_BB_CRISPIN"));
        Assert.Equal(new[] { "paldea_crispin" }, g.Fights(g.Play("terarium_savanna_biome", "Crispin")));
    }

    private static void BeatLacey(Game g)
    {
        // (ready, then right, wrong, wrong, right, wrong)
        Assert.Empty(g.Fights(g.Play("terarium_coastal_biome", "Lacey", answers: new[] { 0, 0, 0 })));
        Assert.Equal(0, g.Story.Var("VAR_PALDEA_BB_LACEY"));
        Assert.Empty(g.Fights(g.Play("terarium_coastal_biome", "Lacey", answers: new[] { 0, 0, 1, 1, 0, 0 })));
        Assert.Equal(0, g.Story.Var("VAR_PALDEA_BB_LACEY"));
        Assert.Equal(new[] { "paldea_lacey_2" }, g.Fights(g.Play("terarium_coastal_biome", "Lacey", answers: new[] { 0, 0, 1, 1, 0, 1, 0 })));
    }

    private static void BeatAmarys(Game g)
    {
        g.Play("terarium_canyon_biome", "Amarys");
        foreach (string ring in new[] { "ring_one", "ring_two", "ring_three" }) g.Cross(ring);
        Assert.Empty(g.Fights(g.Play("terarium_canyon_biome", "Amarys")));
        g.Cross("ring_four");
        Assert.Equal(new[] { "paldea_amarys" }, g.Fights(g.Play("terarium_canyon_biome", "Amarys")));
    }

    private static void BeatDrayton(Game g)
    {
        Assert.Empty(g.Fights(g.Play("terarium_polar_biome", "Drayton", answers: 1)));
        // Lost to the second, the row begins again
        int fought = 0;
        g.Play("terarium_polar_biome", "Drayton", fight: _ => ++fought == 2 ? BattleOutcome.Lost : BattleOutcome.Won);
        Assert.Equal(0, g.Story.Var("VAR_PALDEA_BB_DRAYTON"));
        Assert.Equal(new[] { "paldea_bb_alaric", "paldea_bb_beatriz", "paldea_bb_cosmo", "paldea_drayton" }, g.Fights(g.Play("terarium_polar_biome", "Drayton")));
    }

    [Theory]
    [InlineData(new[] { 0, 1, 2, 3 }, false)]
    [InlineData(new[] { 3, 2, 1, 0 }, true)]
    [InlineData(new[] { 2, 0, 3, 1 }, false)]
    public void TheLeaguesFourAreBeatenInAnyOrderAndTheChampionAgreesToAMatch(int[] order, bool lostToLacey)
    {
        var g = Shown(lostToLacey);
        var four = new Action<Game>[] { BeatCrispin, BeatLacey, BeatAmarys, BeatDrayton };
        foreach (int which in order)
        {
            Assert.Equal(4, g.Count);
            Assert.DoesNotContain("kieran_club", g.In("Blueberry_LeagueClub"));
            four[which](g);
        }
        Assert.Equal(5, g.Count);
        Assert.Equal("paldeaBlueberryKieran", g.Next());
        Assert.Contains("kieran_club", g.In("Blueberry_LeagueClub"));
        // Sent out by the door the first time, he is back in his place for the second, and goes the same way
        Assert.Equal((7, 10), Where(g));
        g.Play("Blueberry_LeagueClub", "OnEnter", inRoom: true);
        Assert.Equal((7, 10), Where(g));
        // Sent out by the door the first time, he is back before his desk for the second
        Assert.Equal(6, g.Count);
        Assert.Equal("paldeaBlueberryMatch", g.Next());
        Assert.DoesNotContain("kieran_club", g.In("Blueberry_LeagueClub"));
        // (the academy's Pokédex hangs on the hall's door: the second session's, IndigoDiskTests)
        g.Play("Blueberry_EntranceHall", "OnEnter", inRoom: true);
        // From here on nothing asks for a battle again, and nobody's words change anything
        int before = g.Story.Revision;
        foreach (var (file, script, room) in new[] { ("terarium_savanna_biome", "Crispin", false), ("terarium_coastal_biome", "Lacey", false), ("terarium_canyon_biome", "Amarys", false),
            ("terarium_polar_biome", "Drayton", false), ("terarium_central_plaza", "Warden", false), ("terarium_torchlit_labyrinth", "TheBlindEnd", false),
            ("Blueberry_LeagueClub", "OnEnter", true), ("Blueberry_LeagueClub", "Carmine", true), ("Blueberry_LeagueClub", "TheChair", true),
            ("Blueberry_EntranceHall", "OnEnter", true) })
            Assert.Empty(g.Fights(g.Play(file, script, inRoom: room)));
        Assert.Equal(before, g.Story.Revision);
    }

    [Fact]
    public void TheTourPlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var g = new Game();
            g.Story.SetVar("VAR_PALDEA_BLUEBERRY", 2);
            g.Story.Set("FLAG_PALDEA_BB_LACEY_IN_PLAZA");
            var host = g.Play("terarium_central_plaza", "TheTour", hurry: hurry);
            Assert.Equal(3, g.Count);
            ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
        }
        Assert.Equal(ends[0], ends[1]);
    }

    [Fact]
    public void TheAcademysScriptsStoreNoObjectiveOverTheOnesAChampionStillHas()
    {
        foreach (string file in new[] { "Blueberry_EntranceHall", "Blueberry_LeagueClub", "terarium_central_plaza", "Blueberry_MatchHall", "AreaZero_Underdepths", "AreaZero_CrystalHall" })
            Assert.DoesNotContain("objective ", File.ReadAllText(GameDataFiles.PathOf(Path.Combine("scripts", file + ".txt"))));
        for (int count = 0; count <= 11; count++)
        {
            var story = new StoryState();
            story.Set("PaldeaHallOfFame");
            story.SetVar("VAR_PALDEA_BLUEBERRY", count);
            Assert.DoesNotContain("Blueberry", Objectives.Current(story, RegionDatabase.Paldea)!.Name);
        }
    }

    // ------------------------------------------------------------------ the maps

    [Fact]
    public void TheTerariumLiesUnderTheValleyOnPaldeasTownMapAndFlyLandsOnItsPlaza()
    {
        var map = RegionMap.Of("paldea")!;
        Assert.Same(map, RegionMap.ForMap(Name));
        Assert.All(Open.Value.Areas, a => Assert.Contains(map.Blocks, b => b.Area.Key == a.Key));
        Assert.Equal(144, map.Blocks.Count(b => b.Area.Key.StartsWith("terarium_", StringComparison.Ordinal)));
        var plaza = SpawnLocations.In(RegionDatabase.Paldea).Single(s => s.Area == "terarium_central_plaza");
        Assert.Equal("Blueberry_EntranceHall", plaza.Room);
        var spot = map.FlySpots.Single(f => f.Spawn == plaza.Id);
        var landing = GameEngine.FlyLandingIn(Open.Value, map, plaza.Id)!.Value.Marker;
        Assert.Equal(Open.Value.Marker("terarium_plaza"), landing);
        var (cx, cy) = RegionMapArt.OpenCellOf(Open.Value.Land!, landing.Pos);
        Assert.Contains((map.Overworlds[Name].X + cx, map.Overworlds[Name].Y + cy), spot.Cells);
        var story = new StoryState();
        story.Set("FLAG_FIRST_ARRIVAL_TERARIUM_CENTRAL_PLAZA");
        Assert.Equal(new[] { "terarium_central_plaza" }, new TownMapState(map, story).Spots.Where(s => s.Open).Select(s => s.Town.Area));
        // and its wild Pokémon are on the Pokédex's area page
        var (file, _) = OpenHabitats.FileOf("paldea", map);
        Assert.Equal(6, file.Areas.Where(a => a.Key.StartsWith("terarium_", StringComparison.Ordinal)).Select(a => a.Key).Distinct().Count());
    }
}
