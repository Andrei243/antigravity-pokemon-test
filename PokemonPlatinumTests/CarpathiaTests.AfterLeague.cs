using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumTests;

/// <summary>
/// After the Hall of Fame (plan 46 · CP27, its second sitting): the empty labs and the professors' notes (the chapters'
/// A-1), the hundredth day counted from the Hall of Fame, the greetings at the window (V6) and the rival's verse at the
/// sanctuary (A-4).
/// </summary>
public partial class CarpathiaTests
{
    private static StoryState LongAfter(int day = 9000)
    {
        var story = AfterTheLeague();
        story.SetVar("VAR_CARPATHIA_RIDGE", 5);
        story.SetVar("VAR_CARPATHIA_HUNDREDTH_DAY", day);
        return story;
    }

    [Fact]
    public void EveryPageOfTheProfessorsNotesIsWrittenInBothLanguagesAndFitsItsRules()
    {
        foreach (string tag in new[] { "en", "ro" })
        {
            string path = Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "text", tag, "ui.json");
            using var doc = System.Text.Json.JsonDocument.Parse(File.ReadAllText(path),
                new System.Text.Json.JsonDocumentOptions { CommentHandling = System.Text.Json.JsonCommentHandling.Skip, AllowTrailingCommas = true });
            var pages = doc.RootElement.GetProperty("notes").GetProperty("page");
            foreach (string who in ProfessorsNotes.Who)
            {
                Assert.True(ProfessorsNotes.PageCount(who) >= 3);
                for (int page = 1; page <= ProfessorsNotes.PageCount(who); page++)
                {
                    Assert.True(pages.TryGetProperty(who + page, out var entry), $"no {tag} words for {who}'s page {page}");
                    string text = entry.GetString()!;
                    var rows = TextMetrics.Wrap(text, ModernUi.NotesTextWidth, ModernUi.NotesTextSize, ModernUi.NotesTextWeight);
                    Assert.True(rows.Count <= ModernUi.NotesRows, $"{tag}: {who}'s page {page} takes {rows.Count} rules");
                    Assert.All(text.EnumerateRunes(), r => Assert.True(TextMetrics.CanDraw(r), $"{tag}: {who}'s page {page} has '{r}'"));
                }
            }
        }
    }

    [Fact]
    public void TheNotesScreenTurnsItsPagesAndTellsWhetherTheLastWasReached()
    {
        var screen = new NotesScreen();
        screen.Open("ilie");
        Assert.Equal(0, screen.Page);
        Assert.False(screen.ReachedTheLast);
        screen.Turn(-1);
        Assert.Equal(0, screen.Page);
        for (int i = 0; i < 10; i++) screen.Turn(1);
        Assert.Equal(screen.Count - 1, screen.Page);
        Assert.True(screen.ReachedTheLast);
        screen.Turn(-1);
        Assert.True(screen.ReachedTheLast);
        screen.Close();
        Assert.False(screen.IsActive);
    }

    [Theory]
    [InlineData("Ochisoara_DoinasLab", "FLAG_CARPATHIA_READ_DOINAS_NOTES")]
    [InlineData("PlaiulSoarelui_Observatory", "FLAG_CARPATHIA_READ_ILIES_NOTES")]
    public void TheProfessorsNotesAreReadOnlyAfterTheHallOfFameAndTheLastPageIsKept(string room, string flag)
    {
        var before = new StoryState();
        StoryMigration.BeginNewGame(before, ScriptLibrary.Default);
        var working = CoastHost(before, room);
        Play(working, room, "Notes");
        Assert.DoesNotContain(working.Log, l => l.StartsWith("open Notes"));

        var story = AfterTheLeague();
        var stopped = CoastHost(story, room);
        stopped.NotesReadToTheEnd = false;
        Play(stopped, room, "Notes");
        Assert.Contains(stopped.Log, l => l.StartsWith("open Notes"));
        Assert.False(story.Has(flag));

        var read = CoastHost(story, room);
        Play(read, room, "Notes");
        Assert.True(story.Has(flag));
    }

    [Fact]
    public void TheHundredthDayIsCountedFromTheFirstTimeItIsAskedAndTheRoamersCanBringItSooner()
    {
        var story = AfterTheLeague();
        var first = CoastHost(story, null);
        first.Day = 9000;
        Play(first, "carpathia_roamers", "Settled");
        Assert.Equal(9100, story.Var("VAR_CARPATHIA_HUNDREDTH_DAY"));
        Assert.False(story.Has("FLAG_CARPATHIA_LONG_AFTER"));

        var later = CoastHost(story, null);
        later.Day = 9099;
        Play(later, "carpathia_roamers", "Settled");
        Assert.Equal(9100, story.Var("VAR_CARPATHIA_HUNDREDTH_DAY"));
        Assert.False(story.Has("FLAG_CARPATHIA_LONG_AFTER"));

        var come = CoastHost(story, null);
        come.Day = 9100;
        Play(come, "carpathia_roamers", "Settled");
        Assert.True(story.Has("FLAG_CARPATHIA_LONG_AFTER"));

        // Nothing is counted before the Hall of Fame
        var early = new StoryState();
        StoryMigration.BeginNewGame(early, ScriptLibrary.Default);
        Play(CoastHost(early, null), "carpathia_roamers", "Settled");
        Assert.Equal(0, early.Var("VAR_CARPATHIA_HUNDREDTH_DAY"));
    }

    [Theory]
    [InlineData("Ochisoara_DoinasLab", "FLAG_CARPATHIA_WINDOW_DOINA", "Lunacolac")]
    [InlineData("PlaiulSoarelui_Observatory", "FLAG_CARPATHIA_WINDOW_ILIE", "Solzmeu")]
    public void TheGreetingAtTheWindowComesOnceAtNightLongAfter(string room, string flag, string beast)
    {
        var story = LongAfter();
        var day = CoastHost(story, room);
        day.Day = 9100;
        day.TimeOfDay = TimeOfDay.Day;
        Play(day, room, "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_LONG_AFTER"));
        Assert.False(story.Has(flag));

        var night = CoastHost(story, room);
        night.TimeOfDay = TimeOfDay.Night;
        Play(night, room, "OnEnter");
        Assert.True(story.Has(flag));
        Assert.Contains(night.Log, l => l.Contains(beast));

        var again = CoastHost(story, room);
        again.TimeOfDay = TimeOfDay.Night;
        Play(again, room, "OnEnter");
        Assert.DoesNotContain(again.Log, l => l.Contains(beast));
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheRivalsVerseIsSungOnceAtDuskAndTheDarkOneAnswersWhileItRoams(bool lunacolacCaught)
    {
        var story = LongAfter();
        var noon = CoastHost(story, null);
        noon.Day = 9100;
        noon.TimeOfDay = TimeOfDay.Day;
        Play(noon, "piatra_steagului", "RivalVerse");
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_VERSE_HEARD"));

        var dusk = CoastHost(story, null);
        dusk.TimeOfDay = TimeOfDay.Twilight;
        dusk.Pokedex = new Pokedex();
        if (lunacolacCaught) dusk.Pokedex.RegisterCaught(new Pokemon(PokemonDatabase.Get("Lunacolac")!, 60));
        Play(dusk, "piatra_steagului", "RivalVerse");
        Assert.True(story.Has("FLAG_CARPATHIA_RIVAL_VERSE_HEARD"));
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_AT_SANCTUARY"));
        Assert.Equal(!lunacolacCaught, dusk.Log.Any(l => l.Contains("Lunacolac")));
        Assert.Contains("Maiastra", dusk.SeenSpecies);

        var again = CoastHost(story, null);
        again.TimeOfDay = TimeOfDay.Twilight;
        Play(again, "piatra_steagului", "RivalVerse");
        // The verse is sung once: the dusks after it are Măiastra's (CarpathiaTests.Mythicals), and the rival is not there
        Assert.DoesNotContain(again.Log, l => l.Contains("rival_sanctuary"));
        Assert.False(again.Story.Has("FLAG_CARPATHIA_RIVAL_AT_SANCTUARY"));
        Assert.Contains(again.Log, l => l.StartsWith("wildbattle Maiastra"));
    }

    [Fact]
    public void TheRivalKeepsTheObservatorysDoorOnlyAfterTheHallOfFame()
    {
        var before = new StoryState();
        StoryMigration.BeginNewGame(before, ScriptLibrary.Default);
        // A room of this test's own: a scene another test plays there hides the rival until the room is come to again
        var map = MapDatabase.Fresh()("PlaiulSoarelui_Observatory");
        map.ApplyPresence(before.Has);
        Assert.DoesNotContain(map.NPCs, n => n.Id == "rival_observatory");
        map.ApplyPresence(AfterTheLeague().Has);
        Assert.Contains(map.NPCs, n => n.Id == "rival_observatory");
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheRivalsVersePlayedAndSkippedLeavesTheSame(bool lunacolacCaught)
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null, TimeOfDay = TimeOfDay.Twilight };
            StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
            host.Story.Set("CarpathiaHallOfFame");
            host.Story.Set("FLAG_CARPATHIA_LONG_AFTER");
            host.Pokedex = new Pokedex();
            if (lunacolacCaught) host.Pokedex.RegisterCaught(new Pokemon(PokemonDatabase.Get("Lunacolac")!, 60));
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("RivalVerse", "piatra_steagului")!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.Contains("piatra_steagului.The rival's verse", host.Story.ScenesSeen);
            ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
        }
        Assert.True(ends[0] == ends[1], $"the verse skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
    }

    [Fact]
    public void EveryLeaderTheFourRuxandraAndTheRivalHaveARematchAfterTheHallOfFame()
    {
        var expected = new (string File, string Id, int Lowest, int Highest)[]
        {
            ("Voioasa_Gym", "carpathia_cantarescu_rematch", 62, 64), ("Pescarusa_Gym", "carpathia_valureanu_rematch", 62, 64),
            ("Chipeana_Gym", "carpathia_chipescu_rematch", 62, 64), ("ColtulVantului_Gym", "carpathia_stancu_rematch", 62, 64),
            ("Brumari_Gym", "carpathia_ghetaru_rematch", 62, 64), ("Sindrilesti_Gym", "carpathia_lemnaru_rematch", 62, 64),
            ("Plaureni_Gym", "carpathia_stufaru_rematch", 62, 64), ("CetateaCorbului_Gym", "carpathia_umbrescu_rematch", 62, 64),
            ("Voioasa_PalaceNightRoom", "carpathia_nopteanu_rematch", 64, 68), ("Voioasa_PalaceCalusRoom", "carpathia_vatafu_rematch", 64, 68),
            ("Voioasa_PalaceMeadowRoom", "carpathia_florescu_rematch", 64, 68), ("Voioasa_PalaceMudRoom", "carpathia_glodeanu_rematch", 64, 68),
            ("Voioasa_PalaceThroneRoom", "carpathia_ruxandra_rematch", 70, 70),
            ("PlaiulSoarelui_Observatory", "carpathia_rival_observatory_a", 68, 70), ("PlaiulSoarelui_Observatory", "carpathia_rival_observatory_b", 68, 70),
            ("PlaiulSoarelui_Observatory", "carpathia_rival_observatory_c", 68, 70),
        };
        foreach (var (file, id, lowest, highest) in expected)
        {
            var team = TrainerDatabase.Get(id, Region.Folder);
            Assert.True(team != null, $"{id} is no trainer of Carpathia's");
            Assert.InRange(team!.Party.Count, 3, 6);
            Assert.All(team.Party, p => Assert.InRange(p.Level, lowest, highest));
            // The script that battles it asks for the Hall of Fame first
            var scripts = ScriptLibrary.Default.All.Where(s => s.File == file).ToList();
            Assert.Contains(scripts, s => s.Code.Any(i => i.Op == Op.Battle && i.AsTrainer == id));
            Assert.Contains(scripts, s => s.Code.Any(i => i.Condition?.Name == "CarpathiaHallOfFame"));
        }
    }

    [Fact]
    public void VoioasasDesignerHandsOverTheCharmsAndReadsTheCarpathianDiploma()
    {
        var designer = ScriptLibrary.Default.Find("Designer", "Voioasa_PokemonCenter")!;
        Assert.Contains(designer.Code, i => i.Op == Op.Charm);
        Assert.Contains(designer.Code, i => i.Condition?.Query == Query.Diploma && i.Condition.Name == "Carpathia");
    }

    /// <summary>A script of a Carpathian room played to its end on a host past the Hall of Fame, spoken to as a person of the room.</summary>
    private static HeadlessScriptHost PastTheLeague(string script, string file)
    {
        var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia };
        StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
        host.Story.Set("CarpathiaHallOfFame");
        foreach (var badge in Region.BadgeNames) host.Story.GiveBadge(RegionDatabase.Carpathia, badge);
        var map = GameDataFiles.Load<MapFile>(Path.Combine("maps", file + ".json")).ToMap();
        host.Map = map;
        var person = map.Everyone.FirstOrDefault(n => n.Script == script);
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find(script, file)!, person);
        runner.RunToEnd();
        Assert.Empty(host.Problems);
        return host;
    }

    [Fact]
    public void ALeaderBattlesTheRematchOnceADay()
    {
        var host = PastTheLeague("Leader", "Brumari_Gym");
        // The Leader's own talk after the Badge, then the question, the battle and the day's flag
        Assert.Contains(host.Log, l => l.StartsWith("battle carpathia_ghetaru_rematch Won"));
        Assert.True(host.Story.Has("FLAG_DAILY_CARPATHIA_GHETARU_REMATCH"));
        // Spoken to again the same day: no battle
        var again = new ScriptRunner(ScriptLibrary.Default, host);
        int before = host.Log.Count(l => l.StartsWith("battle"));
        again.Start(ScriptLibrary.Default.Find("Leader", "Brumari_Gym")!, host.Map!.Everyone.First(n => n.Script == "Leader"));
        again.RunToEnd();
        Assert.Equal(before, host.Log.Count(l => l.StartsWith("battle")));
    }

    [Fact]
    public void AnEliteFourRoomFightsItsRematchTeamAndStillOpensItsDoor()
    {
        var host = PastTheLeague("Dumitru", "Voioasa_PalaceMudRoom");
        Assert.Contains(host.Log, l => l.StartsWith("battle carpathia_glodeanu_rematch Won"));
        Assert.DoesNotContain(host.Log, l => l.StartsWith("battle carpathia_glodeanu Won"));
        Assert.True(host.Story.Has("FLAG_CARPATHIA_DEFEATED_GLODEANU"));
    }
}
