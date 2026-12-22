using System;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>Plan 43 · LF9: the travelling folk (<see cref="TravellingFolk"/>, the script command <c>folk</c>).</summary>
public class TravellingFolkTests
{
    [Fact]
    public void EachWeekTheFiveSitInFiveOfTheSixCafes()
    {
        for (int week = 1000; week < 1060; week++)
        {
            var seats = TravellingFolk.Seating(week);
            Assert.Equal(CafeDatabase.All.Count, seats.Count);
            Assert.Single(seats, s => s == null);
            Assert.Equal(TravellingFolk.All.OrderBy(f => f), seats.Where(s => s != null).Select(s => s!.Value).OrderBy(f => f));
            // The same week asked again is the same
            Assert.Equal(seats, TravellingFolk.Seating(week));
        }
        // and the weeks don't all seat them alike
        Assert.True(Enumerable.Range(1000, 10).Select(w => string.Join(",", TravellingFolk.Seating(w))).Distinct().Count() > 3);
    }

    [Fact]
    public void AWeekRunsFromMondayToSunday()
    {
        var monday = new DateTime(2026, 11, 23);
        Assert.Equal(DayOfWeek.Monday, monday.DayOfWeek);
        int week = TravellingFolk.Week(monday);
        Assert.Equal(week, TravellingFolk.Week(monday.AddDays(6)));
        Assert.Equal(week + 1, TravellingFolk.Week(monday.AddDays(7)));
        Assert.Equal(week - 1, TravellingFolk.Week(monday.AddDays(-1)));
    }

    [Fact]
    public void TheSameWordsGiveTheSameTuneAndSong()
    {
        var words = new[] { "feelings:happy", "places:road" };
        int tune = TravellingFolk.TuneOf(words);
        Assert.Equal(tune, TravellingFolk.TuneOf(words.ToArray()));
        Assert.InRange(tune, 0, TravellingFolk.Tunes.Count - 1);
        // Every tune is a song of the game, and some words reach each of them
        var tunes = PhraseGroups.OwnWords(PhraseGroup.Feelings).SelectMany(a => PhraseGroups.OwnWords(PhraseGroup.People)
            .Select(b => TravellingFolk.TuneOf(new[] { "feelings:" + a, "people:" + b }))).ToHashSet();
        Assert.Equal(TravellingFolk.Tunes.Count, tunes.Count);
        Assert.All(TravellingFolk.Tunes, t => Assert.NotNull(PokemonPlatinumEngine.Audio.MusicLibrary.Get("common/" + t)));

        var host = new HeadlessScriptHost();
        host.Story.SetPhrase(TravellingFolk.SongPhrase, words);
        var sung = Run(host, "folk sing");
        Assert.Contains($"music common/{TravellingFolk.Tunes[tune]}", host.Log);
        var again = new HeadlessScriptHost();
        again.Story.SetPhrase(TravellingFolk.SongPhrase, words);
        Run(again, "folk sing");
        Assert.Equal(host.Transcript.Select(t => t.Text), again.Transcript.Select(t => t.Text));
        Assert.Contains(host.Transcript, t => t.Text.Contains(PhraseGroups.Shown("places:road")));
    }

    [Fact]
    public void TheTaleGrowsAsTheCountersPassItsMarks()
    {
        Assert.Equal(new[] { 0 }, TravellingFolk.TaleOf(TaleFacts.None));
        Assert.Equal(new[] { 0, 1 }, TravellingFolk.TaleOf(new TaleFacts { Badges = 1 }));
        Assert.Equal(new[] { 0, 1, 2, 3, 4, 5, 6 }, TravellingFolk.TaleOf(new TaleFacts { Badges = 8, Caught = 10, TrainersBeaten = 25, Steps = 10000, Champions = 1 }));
        Assert.Equal(TravellingFolk.Chapters + 1, TravellingFolk.TaleOf(new TaleFacts { Badges = 24, Caught = 500, TrainersBeaten = 999, Steps = 99999, Champions = 3, Medals = 50 }).Count);

        var host = new HeadlessScriptHost();
        Run(host, "folk tell");
        int before = host.Transcript.Count;
        var later = new HeadlessScriptHost { TaleFacts = new TaleFacts { Badges = 1, Caught = 12 } };
        Run(later, "folk tell");
        Assert.Equal(before + 2, later.Transcript.Count);
    }

    [Fact]
    public void TheSwapperOffersThreeOfOursByTheWeekAndSwapsOnceAWeek()
    {
        var offers = TravellingFolk.SwapOffers(1234);
        Assert.Equal(3, offers.Distinct().Count());
        Assert.Equal(offers, TravellingFolk.SwapOffers(1234));
        Assert.All(TravellingFolk.SwapperGoods, g => Assert.True(DecorationDatabase.Get(g)?.Key.StartsWith("DECOR_OURS_"), g));

        var host = new HeadlessScriptHost { Today = new DateTime(2026, 11, 23) };
        // Nothing in the PC: nothing to swap
        Assert.Equal(0, Run(host, "folk swap"));
        SecretBases.Add(host.Decorations, DecorationDatabase.IdOf("Pikachu Doll"));
        host.Answers.Enqueue(1);
        host.Answers.Enqueue(0);
        Assert.Equal(1, Run(host, "folk swap"));
        string offered = TravellingFolk.SwapOffers(TravellingFolk.Week(host.Today))[1];
        Assert.Single(host.Decorations);
        Assert.Equal(DecorationDatabase.IdOf(offered), host.Decorations[0].Kind);
        // Once a week
        Assert.Equal(3, Run(host, "folk swap"));
        host.Today = host.Today.AddDays(7);
        Assert.NotEqual(3, Run(host, "folk swap"));
    }

    /// <summary>
    /// A room names each piece by its place in the decoration PC, so a swap that took the piece out of the list and put the
    /// other at its end turned every piece after it into another (found 2026-12-22, the fifteenth pass).
    /// </summary>
    [Fact]
    public void ASwapLeavesEveryPieceStandingInTheHomeAsItWas()
    {
        var host = new HeadlessScriptHost { Today = new DateTime(2026, 11, 23) };
        int desk = DecorationDatabase.IdOf("Small Desk"), doll = DecorationDatabase.IdOf("Pikachu Doll"), poster = DecorationDatabase.IdOf("Ball Poster");
        foreach (int kind in new[] { desk, doll, poster }) Assert.True(SecretBases.Add(host.Decorations, kind));
        // The desk is in the PC; the doll and the poster stand in the home
        var home = new SecretBaseSave { Id = 1, Placed = { new PlacedDecoration { Slot = 1, X = 3, Y = 4 }, new PlacedDecoration { Slot = 2, X = 5, Y = 1 } } };
        host.Decorations[1].Out = host.Decorations[2].Out = true;

        host.Answers.Enqueue(1);
        host.Answers.Enqueue(0);
        Assert.Equal(1, Run(host, "folk swap"));

        Assert.Equal(new[] { (doll, 3, 4), (poster, 5, 1) }, SecretBases.Standing(home, host.Decorations).Select(p => (p.Decoration.Id, p.X, p.Y)));
        Assert.All(home.Placed, p => Assert.True(host.Decorations[p.Slot].Out));
        // The desk is gone and the week's piece is in the PC, free to be set down
        Assert.Equal(DecorationDatabase.IdOf(TravellingFolk.SwapOffers(TravellingFolk.Week(host.Today))[1]), Assert.Single(host.Decorations, d => !d.Out).Kind);
    }

    [Fact]
    public void TheChatterersWordsAreTheLastPhraseGiven()
    {
        var host = new HeadlessScriptHost();
        Assert.Equal(0, Run(host, "folk chat"));
        host.Story.SetPhrase(StoryState.InterviewPhrase, new[] { "feelings:happy", "people:friend" });
        host.Story.SetPhrase("CARD", new[] { "feelings:brave", "people:rival" });
        Assert.Equal(1, Run(host, "folk chat"));
        Assert.Contains(host.Transcript, t => t.Text.Contains(PhraseGroups.Shown(new[] { "feelings:brave", "people:rival" })));
    }

    [Fact]
    public void TheWordCollectorTeachesSixADayIntoThePicker()
    {
        Assert.Empty(new PhraseGroups(Array.Empty<string>(), Array.Empty<string>()).WordsOf(PhraseGroup.Roadside));
        var host = new HeadlessScriptHost { Today = new DateTime(2026, 5, 1) };
        Assert.Equal(TravellingFolk.WordsAVisit, Run(host, "folk teach"));
        // Not twice in a day
        Assert.Equal(0, Run(host, "folk teach"));
        host.Today = host.Today.AddDays(1);
        Assert.Equal(TravellingFolk.WordsAVisit, Run(host, "folk teach"));
        int taught = host.Story.Var(TravellingFolk.TaughtVar);
        Assert.Equal(2 * TravellingFolk.WordsAVisit, taught);
        var groups = new PhraseGroups(Array.Empty<string>(), Array.Empty<string>(), TravellingFolk.Taught(taught));
        Assert.Equal(taught, groups.WordsOf(PhraseGroup.Roadside).Count);
        Assert.Equal("roadside:hearth", groups.WordsOf(PhraseGroup.Roadside)[0]);
        Assert.True(PhraseGroups.IsWord("roadside:crossroads"));
        // Every word taught in time, and then none
        for (int d = 2; d < 10; d++) { host.Today = host.Today.AddDays(1); Run(host, "folk teach"); }
        Assert.Equal(PhraseGroups.OwnWords(PhraseGroup.Roadside).Count, host.Story.Var(TravellingFolk.TaughtVar));
    }

    [Fact]
    public void EachCafesArrivalStandsTheWeeksFolkAtItsSeat()
    {
        var host = new HeadlessScriptHost { Today = new DateTime(2026, 11, 23) };
        int week = TravellingFolk.Week(host.Today);
        foreach (var cafe in CafeDatabase.All)
        {
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(cafe.Place + ".OnEnter")!);
            runner.RunToEnd();
            var here = TravellingFolk.At(cafe.Id, week);
            foreach (var folk in TravellingFolk.All)
                Assert.Equal(folk == here, host.Story.Has(TravellingFolk.HereFlag(folk)));
        }
    }

    /// <summary>One line of a script played headless; its RESULT.</summary>
    private static int Run(HeadlessScriptHost host, string line)
    {
        var script = ScriptParser.Parse("test", $"script Test\n  {line}\n  setvar VAR_TEST_RESULT RESULT\n  end\n").First();
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(script);
        runner.RunToEnd();
        return host.Story.Var("VAR_TEST_RESULT");
    }
}
