using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's coast and delta (plan 46 · CP19): Pescărușa, Route 14, Plaureni and Poiana Ielelor, reached by the
/// fisherman's boat down the great river; the boat lent at Plaureni's landing, a grant of Carpathia's alone that never
/// takes a body off the baked land; the two gyms' leaders scaled to the badges held, their badges and their tales; and
/// the chapters' I-6, Sabina's false dawn in the old casino, at three badges.
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void TheCoastIsReachedByTheFishermansBoatAndItsPlacesAreComeTo()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        // Pescărușa's square and quay, Route 14's road and Plaureni's landing (the walk swims, as WorldWalk.Open grants,
        // so the island and the meadow beyond the river's arms are come to too, as the boat comes to them)
        Assert.True(walk.Reaches(OpenPos.FromMetres(1352, 4, 876)), "Pescărușa's square is never reached");
        Assert.True(walk.Reaches(OpenPos.FromMetres(1350, 4, 700)), "Route 14 is never reached");
        Assert.True(walk.Reaches(OpenPos.FromMetres(1396, 1.2, 527)), "Plaureni's gym door is never reached");
        Assert.True(walk.Reaches(OpenPos.FromMetres(1400, 1.2, 418)), "Poiana Ielelor is never reached");
        // The province's walls are never climbed: the eastern hills' feet on the west and north, the bluffs on the south
        Assert.False(walk.Reaches(OpenPos.FromMetres(1210, 20, 700)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(1350, 20, 350)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(1350, 16, 990)));
        foreach (string room in new[] { "Pescarusa_PokemonCenter", "Pescarusa_Gym", "Pescarusa_Casino", "Plaureni_Gym" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
    }

    [Fact]
    public void TheBoatIsCarpathiasOwnGrantAndTakesNobodyOffTheBakedLand()
    {
        var story = new StoryState();
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        // Galar's bike fitted for the water swims only in Galar, and Carpathia's boat only in Carpathia
        story.Set(OpenGrants.BikeWaterFlag);
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        Assert.Equal(MovementGrants.Swim, OpenGrants.Of(story, "Galar"));
        story.Unset(OpenGrants.BikeWaterFlag);
        story.Set(OpenGrants.CarpathiaBoatFlag);
        Assert.Equal(MovementGrants.Swim, OpenGrants.Of(story, RegionDatabase.Carpathia));
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, "Galar"));

        var map = Open.Value;
        var landing = map.Marker("plaureni_landing")!.Pos;
        var gym = map.Marker("plaureni_gym_door")!.Pos;
        var meadow = map.Marker("ielele_meadow")!.Pos;
        // Without the boat the island and the meadow are across deep water; with it both are come to
        Assert.Null(Policy.Route(map, landing, gym));
        Assert.Null(Policy.Route(map, landing, meadow));
        Assert.NotNull(Policy.Route(map, landing, gym, MovementGrants.Swim));
        Assert.NotNull(Policy.Route(map, landing, meadow, MovementGrants.Swim));
        // ...and nothing the boat swims to lies off the baked land: out to sea past the bake
        Assert.Null(Policy.Route(map, landing, OpenPos.FromMetres(1580, 0, 600), MovementGrants.Swim));
        // The village a mile west was across the eastern hills' feet until CP24's third sitting; Route 13 crosses the
        // plain to it now, so it is walked to with nothing granted (CarpathiaTests.Plain holds the land way)
        Assert.NotNull(Policy.Route(map, landing, OpenPos.FromMetres(-350, 4, 640)));
    }

    [Fact]
    public void TheCoastsLeadersAreScaledToTheBadgesHeld()
    {
        int[] tops = { 15, 22, 29, 35, 41, 47, 52, 57 };
        foreach (var (leader, ace, early) in new[] { ("valureanu", "Belugrand", "Morunel"), ("stufaru", "Starcarno", "Starcel") })
            for (int b = 0; b < 8; b++)
            {
                var record = TrainerDatabase.Get($"carpathia_{leader}_b{b}", Region.Folder)!;
                Assert.Equal("Leader", record.Class);
                Assert.Equal(tops[b], record.Party.Max(p => p.Level));
                Assert.Equal(record.Party[^1].Level, tops[b]);
                // (the ace is met as its first stage until it would have evolved: Morunel at 40, Starcel at 32)
                Assert.Equal(b >= (leader == "valureanu" ? 4 : 3) ? ace : early, record.Party[^1].Species);
                Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
            }
    }

    private HeadlessScriptHost CoastHost(StoryState story, string? room)
    {
        var open = Open.Value;
        // (who a room shows is decided by the flags as it is come to, as the game does on arrival)
        var map = room != null ? Rooms.Value(room) : null;
        map?.ApplyPresence(story.Has);
        return new HeadlessScriptHost(story, new Party(), new Inventory())
        {
            Map = map,
            OpenMap = room == null ? open : null,
            OpenMapNamed = name => name == open.Name ? open : null,
            Region = RegionDatabase.Carpathia
        };
    }

    private void Play(HeadlessScriptHost host, string file, string script, string? who = null)
    {
        var library = ScriptLibrary.Default;
        var runner = new ScriptRunner(library, host);
        runner.Start(library.Find(script, file)!, who != null ? host.Map!.Everyone.First(n => n.Id == who) : null);
        runner.RunToEnd();
        Assert.Empty(host.Problems);
    }

    [Fact]
    public void TheCoastsGymsGiveTheirBadgesAndTheirLeadersTellTheirTales()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        // The Water gym: Nicoleta's battle, the badge, and her tale in the old casino's card room
        SailTheBuoys(story);
        Play(CoastHost(story, "Pescarusa_Gym"), "Pescarusa_Gym", "Leader", "valureanu");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Water"));
        Assert.True(story.Has("FLAG_CARPATHIA_VALUREANU_AT_CASINO"));
        Play(CoastHost(story, "Pescarusa_Casino"), "Pescarusa_Casino", "SpiridusTale");
        Assert.True(story.Has(TaleTable.FlagOf("spiridus")));
        Assert.False(story.Has("FLAG_CARPATHIA_VALUREANU_AT_CASINO"));
        // The boat at Plaureni's landing, then the Flying gym and Pavel's tale at the meadow, only after dark
        Play(CoastHost(story, null), "plaureni", "Boatman");
        Assert.True(story.Has(OpenGrants.CarpathiaBoatFlag));
        RingTheBells(story);
        Play(CoastHost(story, "Plaureni_Gym"), "Plaureni_Gym", "Leader", "stufaru");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Flying"));
        Assert.True(story.Has("FLAG_CARPATHIA_STUFARU_AT_MEADOW"));
        var day = CoastHost(story, null);
        day.TimeOfDay = TimeOfDay.Day;
        Play(day, "poiana_ielelor", "IeleleTale");
        Assert.False(story.Has(TaleTable.FlagOf("ielele")));
        var night = CoastHost(story, null);
        night.TimeOfDay = TimeOfDay.Night;
        Play(night, "poiana_ielelor", "IeleleTale");
        Assert.True(story.Has(TaleTable.FlagOf("ielele")));
        Assert.False(story.Has("FLAG_CARPATHIA_STUFARU_AT_MEADOW"));
    }

    [Fact]
    public void SabinasFalseDawnPlaysInTheOldCasinoAtThreeBadges()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        story.GiveBadge(RegionDatabase.Carpathia, "Water");
        story.GiveBadge(RegionDatabase.Carpathia, "Flying");
        // Two badges: the card room is quiet
        Play(CoastHost(story, "Pescarusa_Casino"), "Pescarusa_Casino", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_FALSE_DAWN_DONE"));
        // (the third badge given by hand here; PlaythroughTests.ACarpathiaGameWinsItsThirdBadgeAtThePortAndPlaysTheFalseDawn wins it in play)
        story.GiveBadge(RegionDatabase.Carpathia, "Rock");
        var host = CoastHost(story, "Pescarusa_Casino");
        host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 30, new Random(0)));
        Play(host, "Pescarusa_Casino", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_FALSE_DAWN_DONE"));
        Assert.False(story.Has("FLAG_CARPATHIA_SABINA_AT_CASINO"));
        // Played once: in again, nothing
        Play(CoastHost(story, "Pescarusa_Casino"), "Pescarusa_Casino", "OnEnter");
        // The tag battle's three teams by the rival's starter, and Sabina's and the Stiller's
        foreach (string id in new[] { "carpathia_zenith_sabina_1", "carpathia_stiller_casino", "carpathia_rival_casino_a", "carpathia_rival_casino_b", "carpathia_rival_casino_c" })
            Assert.NotNull(TrainerDatabase.Get(id, Region.Folder));
    }

    [Fact]
    public void TheIelelesTalePlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null, TimeOfDay = TimeOfDay.Night };
            StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
            host.Story.Set("FLAG_CARPATHIA_STUFARU_AT_MEADOW");
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("IeleleTale", "poiana_ielelor")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.True(host.Story.Has(TaleTable.FlagOf("ielele")));
            ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()));
        }
        Assert.Equal(ends[0], ends[1]);
    }

    // ------------------------------------------------------------------ CP19's second sitting

    private HeadlessScriptHost MeadowHost(StoryState story, TimeOfDay time) => new HeadlessScriptHost(story, new Party(), new Inventory())
    {
        OpenMap = Open.Value,
        OpenMapNamed = name => name == Open.Value.Name ? Open.Value : null,
        Region = RegionDatabase.Carpathia,
        TimeOfDay = time
    };

    [Fact]
    public void TheIeleleTakeTheRivalsVoiceAtNightAfterThePonyRoadAndTheVerseGivesItBack()
    {
        // The chapters' I-4b: the meadow's edge at two badges, after I-4's battle on the pony road, at night
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        story.GiveBadge(RegionDatabase.Carpathia, "Water");
        story.GiveBadge(RegionDatabase.Carpathia, "Flying");
        Play(MeadowHost(story, TimeOfDay.Night), "poiana_ielelor", "VoiceTaken");
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_VOICE_TAKEN"));
        story.Set("FLAG_CARPATHIA_RIVAL_ROAD_2");
        Play(MeadowHost(story, TimeOfDay.Day), "poiana_ielelor", "VoiceTaken");
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_VOICE_TAKEN"));
        Play(MeadowHost(story, TimeOfDay.Night), "poiana_ielelor", "VoiceTaken");
        Assert.True(story.Has("FLAG_CARPATHIA_RIVAL_VOICE_TAKEN"));
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_AT_MEADOW"));
        Assert.False(story.Has("FLAG_CARPATHIA_IELELE_DOWN"));
        // The Ielele are not battled, and the Pokédex has seen them
        Assert.Contains(story.Has("FLAG_CARPATHIA_IELELE_MET") ? "met" : "not met", new[] { "not met" });

        // The keep's gate: the rival shouts where the other sings
        story.GiveBadge(RegionDatabase.Carpathia, "Psychic");
        story.GiveBadge(RegionDatabase.Carpathia, "Rock");
        var keep = CoastHost(story, "CetateaCorbului_Keep1F");
        keep.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 40, new Random(0)));
        Play(keep, "CetateaCorbului_Keep1F", "OnEnter");
        Assert.Contains(keep.Transcript, l => l.Text.Contains("voice or no voice", StringComparison.Ordinal));
        Assert.DoesNotContain(keep.Transcript, l => l.Text.Contains("listen to me sing", StringComparison.Ordinal));

        // The verse at the sanctuary gives the voice back
        story.Set("CarpathiaHallOfFame");
        story.Set("FLAG_CARPATHIA_LONG_AFTER");
        var sanctuary = MeadowHost(story, TimeOfDay.Twilight);
        Play(sanctuary, "piatra_steagului", "RivalVerse");
        Assert.True(story.Has("FLAG_CARPATHIA_RIVAL_VERSE_HEARD"));
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_VOICE_TAKEN"));
        Assert.Contains(sanctuary.Transcript, l => l.Text.Contains("only listens", StringComparison.Ordinal));
    }

    [Fact]
    public void TheVoiceTakenPlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var story = new StoryState();
            StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
            story.SetVar("VAR_CARPATHIA_STORY", 9);
            story.GiveBadge(RegionDatabase.Carpathia, "Water");
            story.GiveBadge(RegionDatabase.Carpathia, "Flying");
            story.Set("FLAG_CARPATHIA_RIVAL_ROAD_2");
            var host = MeadowHost(story, TimeOfDay.Night);
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("VoiceTaken", "poiana_ielelor")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            ends.Add(System.Text.Json.JsonSerializer.Serialize(story.Snapshot()));
        }
        Assert.Equal(ends[0], ends[1]);
    }

    [Fact]
    public void AChampionCrossedInIsSentFromThePortsCenterToTheQuayWhereDoinaRidesThemToTheVillage()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        // A game begun in Carpathia is never sent out: CROSSED_IN is 0
        var home = CoastHost(story, "Pescarusa_PokemonCenter");
        Play(home, "Pescarusa_PokemonCenter", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_DOINA_AT_QUAY"));
        // A Champion crossed in from Paldea with the story at 0
        var center = CoastHost(story, "Pescarusa_PokemonCenter");
        center.BeganInRegion = RegionDatabase.Paldea;
        Play(center, "Pescarusa_PokemonCenter", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_DOINA_AT_QUAY"));
        Assert.True(story.Has("FLAG_CARPATHIA_QUAY_LANDED"));
        Assert.Contains(center.Log, l => l.Contains("pescarusa_quay", StringComparison.Ordinal));
        var quay = CoastHost(story, null);
        quay.BeganInRegion = RegionDatabase.Paldea;
        Play(quay, "pescarusa", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_DOINA_AT_QUAY"));
        Assert.Contains(quay.Transcript, l => l.Speaker == "Professor Lupescu");
        Assert.Contains(quay.Log, l => l.Contains("VatraNucului_PlayersHouse_1F", StringComparison.Ordinal));
        // Landed once: a return to the port later plays nothing
        var again = CoastHost(story, "Pescarusa_PokemonCenter");
        again.BeganInRegion = RegionDatabase.Paldea;
        Play(again, "Pescarusa_PokemonCenter", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_DOINA_AT_QUAY"));
    }
    [Fact]
    public void TheChampionOnTheQuayPlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var story = new StoryState();
            StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
            story.Set("FLAG_CARPATHIA_QUAY_LANDED");
            story.Set("FLAG_CARPATHIA_DOINA_AT_QUAY");
            var host = CoastHost(story, null);
            host.BeganInRegion = RegionDatabase.Paldea;
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("OnEnter", "pescarusa")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.Contains(host.Log, l => l.Contains("VatraNucului_PlayersHouse_1F", StringComparison.Ordinal));
            ends.Add(System.Text.Json.JsonSerializer.Serialize(story.Snapshot()));
        }
        Assert.Equal(ends[0], ends[1]);
    }
}
