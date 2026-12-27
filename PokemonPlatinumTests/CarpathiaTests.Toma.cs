using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Toma Lemnaru's name on the gatepost (the user, 2026-12-27; rulings, "Toma Lemnaru"): offered once he is back from the
/// carved gate, turned down with no harm, told by him alone, and once.
/// </summary>
public partial class CarpathiaTests
{
    private const string TomaSigned = "FLAG_CARPATHIA_TOMA_SIGNED";
    private const string TomaAtGate = "FLAG_CARPATHIA_LEMNARU_AT_GATE";
    private const string HoldTheBoard = "Would you hold the other end?";

    private HeadlessScriptHost TalkToToma(StoryState story, params int[] answers)
    {
        var host = CoastHost(story, "Sindrilesti_Gym");
        foreach (int answer in answers) host.Answers.Enqueue(answer);
        Play(host, "Sindrilesti_Gym", "Leader", "lemnaru");
        return host;
    }

    private static StoryState TomaBeaten()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        story.GiveBadge(RegionDatabase.Carpathia, "Grass");
        return story;
    }

    [Fact]
    public void TomaAsksForAHandWithHisNameOnceHisTaleIsTold()
    {
        var story = TomaBeaten();
        // While his tale waits at the carved gate he says what he always said
        story.Set(TomaAtGate);
        Assert.Empty(TalkToToma(story).Asked);
        story.Unset(TomaAtGate);

        // Turned down: nothing is told, his old line follows, and it is asked again
        var no = TalkToToma(story, 1);
        Assert.Single(no.Asked);
        Assert.False(story.Has(TomaSigned));
        Assert.Contains(no.Transcript, l => l.Text.Contains("Doina's door", StringComparison.Ordinal));

        // Held: told, whichever way the name is read out
        foreach (int read in new[] { 0, 1 })
        {
            story.Unset(TomaSigned);
            var yes = TalkToToma(story, 0, read);
            Assert.Equal(2, yes.Asked.Count);
            Assert.EndsWith(HoldTheBoard, yes.Asked[0].Question, StringComparison.Ordinal);
            Assert.Contains(yes.Transcript, l => l.Text.StartsWith("I'm a man.", StringComparison.Ordinal));
            Assert.True(story.Has(TomaSigned));
        }

        // Once: afterwards the name on the post, and the line about Doina's door as before
        var after = TalkToToma(story);
        Assert.Empty(after.Asked);
        Assert.Contains(after.Transcript, l => l.Text.Contains("the name hasn't moved", StringComparison.Ordinal));
        Assert.Contains(after.Transcript, l => l.Text.Contains("Doina's door", StringComparison.Ordinal));
    }

    [Fact]
    public void NobodyButTomaTellsIt()
    {
        var told = TalkToToma(TomaBeaten(), 0, 0);
        Assert.All(told.Transcript.Where(l => l.Speaker != null), l => Assert.Equal("Toma", l.Speaker));
    }

    [Fact]
    public void TheRematchIsStillAskedFirst()
    {
        var story = TomaBeaten();
        story.Set("CarpathiaHallOfFame");
        var host = TalkToToma(story);
        Assert.DoesNotContain(host.Asked, a => a.Question.EndsWith(HoldTheBoard, StringComparison.Ordinal));
        Assert.True(story.Has("FLAG_DAILY_CARPATHIA_LEMNARU_REMATCH"));
    }

    [Fact]
    public void TomasScenePlayedAndSkippedLeavesTheSame()
    {
        var ends = new List<string>();
        foreach (bool hurry in new[] { false, true })
        {
            var host = CoastHost(TomaBeaten(), "Sindrilesti_Gym");
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find("Leader", "Sindrilesti_Gym")!, host.Map!.Everyone.First(n => n.Id == "lemnaru"));
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            Assert.True(host.Story.Has(TomaSigned));
            ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()));
        }
        Assert.Equal(ends[0], ends[1]);
    }
}
