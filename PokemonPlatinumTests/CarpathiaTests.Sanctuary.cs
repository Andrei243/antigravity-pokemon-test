using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// After the Hall of Fame (plan 46 · CP27), the Dacian sanctuary at Piatra Steagului (the chapters' A-3): shut until the
/// player is the region's Champion, its forest's wild Pokémon waiting too; the Draco's tale read off the carved blocks
/// once; Stindrac on the sun-disc at dawn alone, battled at 68 until caught, and never left standing on the disc
/// however its battle ends.
/// </summary>
public partial class CarpathiaTests
{
    private static StoryState AfterTheLeague()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.Set("CarpathiaHallOfFame");
        // (by the usual road, the ridge first; the League won before it is SeventeenthPassStoryTests')
        story.Set("FLAG_CARPATHIA_PROFESSORS_GONE");
        return story;
    }

    [Fact]
    public void TheSanctuaryIsShutUntilTheHallOfFameAndItsForestWaitsToo()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        var shut = CoastHost(story, null);
        Play(shut, "piatra_steagului", "SanctuaryWay");
        Assert.NotEmpty(shut.Transcript);
        // The tale and the banner wait as well, in case a way in is found round the trees
        var carvings = CoastHost(story, null);
        Play(carvings, "piatra_steagului", "DracoCarvings");
        Assert.Empty(carvings.Transcript);
        Assert.False(story.Has(TaleTable.FlagOf("draco")));

        story.Set("CarpathiaHallOfFame");
        var open = CoastHost(story, null);
        Play(open, "piatra_steagului", "SanctuaryWay");
        Assert.Empty(open.Transcript);

        // The forest's zone waits for the same flag
        var zone = Open.Value.Zones.Single(z => z.Name == "sanctuary_forest");
        Assert.Equal("CarpathiaHallOfFame", zone.OpenedBy);
        var wild = new OpenWildField { FlagSet = new StoryState().Has };
        Assert.False(wild.IsOpen(zone));
        wild.FlagSet = AfterTheLeague().Has;
        Assert.True(wild.IsOpen(zone));
        Assert.All(Open.Value.Zones.Where(z => z.OpenedBy == null), z => Assert.True(new OpenWildField { FlagSet = _ => false }.IsOpen(z)));
    }

    [Fact]
    public void TheDracosTaleIsReadOffTheCarvedBlocksOnce()
    {
        var story = AfterTheLeague();
        var host = CoastHost(story, null);
        Play(host, "piatra_steagului", "DracoCarvings");
        Assert.True(story.Has(TaleTable.FlagOf("draco")));
        Assert.True(story.Has("FLAG_CARPATHIA_DRACO_READ"));
        var again = CoastHost(story, null);
        Play(again, "piatra_steagului", "DracoCarvings");
        Assert.Empty(again.Transcript);
    }

    [Theory]
    [InlineData(BattleOutcome.Caught, true)]
    [InlineData(BattleOutcome.Won, false)]
    [InlineData(BattleOutcome.Lost, false)]
    [InlineData(BattleOutcome.Fled, false)]
    public void StindracComesDownAtDawnAndNeverStaysOnTheDisc(BattleOutcome outcome, bool caught)
    {
        var story = AfterTheLeague();
        // Not at noon
        var noon = CoastHost(story, null);
        noon.TimeOfDay = TimeOfDay.Day;
        Play(noon, "piatra_steagului", "SunDisc");
        Assert.DoesNotContain(noon.Log, l => l.Contains("Stindrac"));

        var dawn = CoastHost(story, null);
        dawn.TimeOfDay = TimeOfDay.Morning;
        dawn.Fight = _ => outcome;
        Play(dawn, "piatra_steagului", "SunDisc");
        Assert.Contains(dawn.Log, l => l.StartsWith("wildbattle Stindrac 68"));
        // However the battle ended, the banner is off the disc
        Assert.False(story.Has("FLAG_CARPATHIA_STINDRAC_DOWN"));
        Assert.Equal(caught, story.Has("FLAG_CARPATHIA_STINDRAC_CAUGHT"));

        // Caught, the disc is quiet for good; not, it comes down again at the next dawn
        var next = CoastHost(story, null);
        next.TimeOfDay = TimeOfDay.Morning;
        Play(next, "piatra_steagului", "SunDisc");
        Assert.Equal(!caught, next.Log.Any(l => l.StartsWith("wildbattle Stindrac")));
    }

    [Fact]
    public void TheSanctuarysScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (script, outcome) in new[] { ("DracoCarvings", BattleOutcome.Won), ("SunDisc", BattleOutcome.Caught), ("SunDisc", BattleOutcome.Won), ("SunDisc", BattleOutcome.Lost) })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null, TimeOfDay = TimeOfDay.Morning, Fight = _ => outcome };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.Set("CarpathiaHallOfFame");
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 70, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, "piatra_steagului")!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.NotEmpty(host.Story.ScenesSeen);
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + host.Party.Count + "|"
                    + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{script} ({outcome}) skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
        }
    }

    [Fact]
    public void TheSanctuaryIsComeToOnFoot()
    {
        var (_, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "sanctuary_path", "sanctuary_clearing", "carved_stones", "sun_disc" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
    }

    [Fact]
    public void RuxandraNamesTheSanctuaryInTheHallOfFame()
    {
        var script = ScriptLibrary.Default.Find("OnEnter", "Voioasa_PalaceHallOfFame")!;
        Assert.Contains(script.Code, i => i.Lines?.Any(l => l.Contains("Brumari") && l.Contains("ring of old stones")) == true);
    }
}
