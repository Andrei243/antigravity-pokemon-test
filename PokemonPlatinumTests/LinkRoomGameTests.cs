using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.LinkRooms;
using PokemonPlatinumEngine.Models.Rides;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The link rooms' games (plan 42 · PS9; rulings "The link rooms' games, played alone"): the skipping game frame by frame
/// (a jump that clears, a press too soon, a miss that ends the run, jumps all together scoring more), the berry race (a
/// peck that catches, an empty one, a rotten one's stun), the bands of the berries, the bests through a save, the screen
/// played to its prize, and the two rooms' offers and boards on every way through them. That each event is the same for
/// the same seed and presses and takes no more than its length is <see cref="AthlonTests"/>' over every kind.
/// </summary>
public class LinkRoomGameTests
{
    private static readonly LinkRoom Joyful = LinkGames.Room("joyful")!;

    private static Athlete Jumper(int jump = 3) => new("Pikachu", new AthleteStats(3, 3, 3, 3, jump));

    private static RopeSkip Rope(int seed = 4, Athlete? mine = null) =>
        new(LinkGames.Teams(LinkGame.Rope, Joyful, mine ?? Jumper()), seed);

    private static BerryRace Race(int seed = 4, AthleteStats? stats = null) =>
        new(LinkGames.Teams(LinkGame.Berries, Joyful, stats is { } s ? new Athlete(LinkGames.Racer, s) : LinkGames.CounterDodrio()), seed);

    // Waits until the rope is so many frames from the feet, then presses once
    private static void JumpAt(RopeSkip rope, int lead)
    {
        while (!rope.IsDone && rope.PassFrame - rope.Frames > lead) rope.Step(AthlonInput.None);
        int turn = rope.Turn;
        rope.Step(new AthlonInput(Tap: true));
        while (!rope.IsDone && rope.Turn == turn) rope.Step(AthlonInput.None);
    }

    // ------------------------------------------------------------------ the rooms

    [Fact]
    public void EachRoomHasThreePlayersWhosePokemonTheDataHas()
    {
        Assert.Equal(new[] { "joyful", "mossdeep", "kitakami" }, LinkGames.Rooms.Select(r => r.Id));
        Assert.All(LinkGames.Rooms, room =>
        {
            Assert.Equal(AthlonRun.TeamCount - 1, room.Players.Count);
            Assert.All(room.Players, p => Assert.NotNull(PokemonDatabase.Get(p.Jumper)));
        });
        Assert.All(new[] { AthlonEventKind.Rope, AthlonEventKind.Berries }, kind =>
        {
            Assert.True(AthlonEvent.IsRide(kind));
            Assert.All(AthlonCourses.All, c => Assert.DoesNotContain(kind, c.Events));
        });
        Assert.True(LinkGames.TryRead("link:berries:mossdeep", out var game, out var found));
        Assert.Equal((LinkGame.Berries, "mossdeep"), (game, found.Id));
        Assert.False(LinkGames.TryRead("race:blossom", out _, out _));
        Assert.False(LinkGames.TryRead("link:rope:nowhere", out _, out _));
    }

    // ------------------------------------------------------------------ the skipping game

    [Fact]
    public void AJumpInTimeClearsTheRopeAndTheRopeQuickens()
    {
        var rope = Rope();
        Assert.Equal(RopeSkip.FirstTurn - 1, rope.PassFrame);
        int air = RopeSkip.AirFrames(rope.StatsOf(0));
        JumpAt(rope, air / 2);
        Assert.False(rope.Broken);
        Assert.Equal(1, rope.Turns);
        Assert.Equal(1, rope.Jumpers[0].Sweet);
        // The next turn is a frame shorter, down to the quickest
        Assert.Equal(RopeSkip.FirstTurn + RopeSkip.FirstTurn - 2, rope.PassFrame);
        Assert.Equal(RopeSkip.QuickestTurn, RopeSkip.PeriodOf(60));
    }

    [Theory]
    [InlineData(1)]
    [InlineData(5)]
    public void TheJumpCoversMoreFramesForAHigherJumper(int jump)
    {
        var low = Rope(mine: Jumper(jump));
        JumpAt(low, RopeSkip.AirFrames(low.StatsOf(0)) - 1);
        Assert.False(low.Jumpers[0].Missed);
        var early = Rope(mine: Jumper(jump));
        JumpAt(early, RopeSkip.AirFrames(early.StatsOf(0)));
        Assert.True(early.Jumpers[0].Missed);
        Assert.True(early.Broken);
        Assert.True(early.IsDone);
    }

    [Fact]
    public void ATurnHasOneJumpSoMashingTheButtonMisses()
    {
        var rope = Rope();
        while (!rope.IsDone) rope.Step(new AthlonInput(Tap: true));
        Assert.True(rope.Jumpers[0].Missed);
        Assert.Equal(0, rope.Turns);
        Assert.Equal(0, rope.Score);
    }

    [Fact]
    public void AMissEndsTheRun()
    {
        var rope = Rope();
        while (!rope.IsDone && rope.Turns < 3) rope.Step(rope.Autopilot(1f));
        int score = rope.Score;
        while (!rope.IsDone) rope.Step(AthlonInput.None);
        Assert.True(rope.Broken);
        Assert.Equal(3, rope.Turns);
        Assert.Equal(score, rope.Score);
        Assert.True(rope.Frames < rope.Length);
    }

    [Fact]
    public void TheRopeLiesStillForAMomentAfterAMissSoItIsSeen()
    {
        var rope = Rope();
        while (!rope.Broken) rope.Step(AthlonInput.None);
        Assert.False(rope.IsDone);
        int still = 0;
        while (!rope.IsDone)
        {
            rope.Step(new AthlonInput(Tap: true));
            still++;
        }
        Assert.Equal(RopeSkip.MissFrames, still);
        Assert.Equal(0, rope.Score);
    }

    [Fact]
    public void APressDuringTheCountSpendsNoJump()
    {
        var screen = new RideScreen();
        screen.OpenLink(LinkGame.Rope, Joyful, Jumper(), new RideRecords(), TimingAssist.Off, new Random(3));
        screen.Confirm();
        for (float t = 0f; t < RideScreen.CountIn - 0.2f; t += 0.1f)
        {
            screen.Input = new AthlonInput(Tap: true);
            screen.Advance(0.1f);
            Assert.False(screen.Input.Tap);
        }
        screen.Advance(0.5f);
        Assert.True(screen.Rope!.Frames > 0);
        Assert.Equal(-1, screen.Rope.Jumpers[0].JumpFrame);
    }

    [Fact]
    public void JumpsAllTogetherScoreMoreAndMoreInARow()
    {
        var rope = Rope();
        var gains = new List<int>();
        // In the first turns nobody of ours misses; a player who jumps in the middle of the window with them scores a run
        while (!rope.IsDone && rope.Turns < RopeSkip.SafeTurns)
        {
            int before = rope.Score, together = rope.TogetherTurns, turns = rope.Turns, streak = rope.Streak;
            JumpAt(rope, RopeSkip.AirFrames(rope.StatsOf(0)) / 2);
            Assert.Equal(turns + 1, rope.Turns);
            int expected = rope.TogetherTurns > together
                ? RopeSkip.TurnPoints + RopeSkip.TogetherStep * Math.Min(streak + 1, RopeSkip.MostTogetherSteps)
                : RopeSkip.TurnPoints;
            Assert.Equal(expected, rope.Score - before);
        }
        Assert.True(rope.TogetherTurns > 0);

        // The same turns jumped late in the window clear the rope and are never "all together"
        var late = Rope();
        for (int n = 0; n < RopeSkip.SafeTurns; n++) JumpAt(late, 0);
        Assert.Equal(0, late.TogetherTurns);
        Assert.Equal(RopeSkip.SafeTurns * RopeSkip.TurnPoints, late.Score);
    }

    [Theory]
    [InlineData(TimingAssist.Generous)]
    [InlineData(TimingAssist.Automatic)]
    public void TheAssistDoublesThePlayersJumpAndPressesNothingForThem(TimingAssist assist)
    {
        var rope = Rope();
        int plain = rope.Window(0);
        rope.Assist = assist;
        Assert.Equal(plain * 2, rope.Window(0));
        Assert.Equal(RopeSkip.AirFrames(rope.StatsOf(1)), rope.Window(1));
        JumpAt(rope, plain * 2 - 1);
        Assert.False(rope.Jumpers[0].Missed);
        // Nothing is pressed by itself: a score on a board is not won by the assist
        while (!rope.IsDone) rope.Step(AthlonInput.None);
        Assert.True(rope.Jumpers[0].Missed);
    }

    // ------------------------------------------------------------------ the berry race

    private static int FirstOf(BerryRace race, Func<FallingBerry, bool> which) =>
        Enumerable.Range(0, race.Berries.Count).First(i => which(race.Berries[i]));

    private static void Until(BerryRace race, int frame)
    {
        while (race.Frames < frame && !race.IsDone) race.Step(AthlonInput.None);
    }

    [Fact]
    public void TheBerriesAreTheSameForAllAndLandOneAtATimeBeforeTheEnd()
    {
        var race = Race();
        Assert.Equal(race.Berries, Race().Berries);
        Assert.NotEqual(race.Berries, Race(9).Berries);
        for (int i = 1; i < race.Berries.Count; i++) Assert.True(race.Berries[i].Arrive > race.Berries[i - 1].Arrive);
        Assert.All(race.Berries, b => Assert.InRange(b.Arrive, 0, race.Length - 1));
        Assert.All(race.Berries, b => Assert.InRange(b.Column, 0, BerryRace.Columns - 1));
        foreach (var kind in Enum.GetValues<FallingKind>()) Assert.Contains(race.Berries, b => b.Kind == kind);
    }

    [Fact]
    public void APeckAsABerryLandsCatchesItAndOneIntoTheAirRestsTheHeads()
    {
        var race = Race();
        int i = FirstOf(race, b => b.Kind != FallingKind.Rotten);
        var berry = race.Berries[i];
        var me = race.Peckers[0];
        Until(race, berry.Arrive - 2);
        race.Step(BerryRace.InputFor(berry.Column));
        Until(race, berry.Arrive + 1);
        Assert.True(me.Taken[i]);
        Assert.Equal(berry.Kind == FallingKind.Golden ? BerryRace.GoldenPoints : BerryRace.RipePoints, me.Score);
        Assert.Equal(0, me.Empty);

        // A peck at nothing: the head comes down empty and rests, and a press meanwhile does nothing
        var empty = Race();
        empty.Step(new AthlonInput(Dx: -1));
        for (int f = 0; f < BerryRace.PeckFrames; f++) empty.Step(AthlonInput.None);
        Assert.Equal(1, empty.Peckers[0].Empty);
        Assert.True(empty.Peckers[0].Rest > 0);
        int pecks = empty.Peckers[0].Pecks;
        empty.Step(new AthlonInput(Dx: 1));
        Assert.Equal(pecks, empty.Peckers[0].Pecks);
    }

    [Fact]
    public void HoldingAnArrowIsOnePeck()
    {
        var race = Race();
        for (int f = 0; f < 60; f++) race.Step(new AthlonInput(Dx: -1));
        Assert.Equal(1, race.Peckers[0].Pecks);
    }

    [Fact]
    public void ARottenBerryStunsTheDodrioAndScoresNothing()
    {
        var race = Race();
        int i = FirstOf(race, b => b.Kind == FallingKind.Rotten);
        var berry = race.Berries[i];
        var me = race.Peckers[0];
        Until(race, berry.Arrive - 2);
        race.Step(BerryRace.InputFor(berry.Column));
        Until(race, berry.Arrive + 1);
        Assert.Equal(1, me.Rotten);
        Assert.Equal(0, me.Score);
        Assert.Equal(BerryRace.StunFrames(race.StatsOf(0)), me.Stun);
        int pecks = me.Pecks;
        race.Step(new AthlonInput(Dx: 1));
        Assert.Equal(pecks, me.Pecks);
        while (me.Stun > 1) race.Step(AthlonInput.None);
        race.Step(new AthlonInput(Dy: -1));
        Assert.Equal(pecks + 1, me.Pecks);
        // A skilful one is stunned for less
        Assert.True(BerryRace.StunFrames(new AthleteStats(3, 3, 5, 3, 3)) < BerryRace.StunFrames(new AthleteStats(3, 3, 1, 3, 3)));
    }

    [Fact]
    public void TheAssistKeepsThePlayersHeadUpTwiceAsLong()
    {
        var race = Race();
        race.Assist = TimingAssist.Automatic;
        Assert.Equal(2 * BerryRace.PeckFrames, race.Window(0));
        Assert.Equal(BerryRace.PeckFrames, race.Window(1));
    }

    // ------------------------------------------------------------------ the prizes, the records and the screen

    [Theory]
    [InlineData(LinkGame.Rope)]
    [InlineData(LinkGame.Berries)]
    public void TheBandsRiseAndAGoodPlayerWinsEachOfThemNowAndThen(LinkGame game)
    {
        var bands = LinkGames.BandsOf(game);
        Assert.Equal(3, bands.Count);
        Assert.True(bands[0] > 0 && bands[0] < bands[1] && bands[1] < bands[2]);
        Assert.Equal(0, LinkGames.TierOf(game, bands[0] - 1));
        Assert.Equal(1, LinkGames.TierOf(game, bands[0]));
        Assert.Equal(3, LinkGames.TierOf(game, bands[2]));
        var tiers = new HashSet<int>();
        for (int seed = 1; seed <= 40; seed++)
        {
            AthlonEvent ev = game == LinkGame.Rope ? Rope(seed) : Race(seed);
            while (!ev.IsDone) ev.Step(ev.Autopilot());
            tiers.Add(LinkGames.TierOf(game, ev.Points(0)));
        }
        Assert.Contains(2, tiers);
        Assert.Contains(3, tiers);
        // Doing nothing wins nothing
        AthlonEvent idle = game == LinkGame.Rope ? Rope() : Race();
        while (!idle.IsDone) idle.Step(AthlonInput.None);
        Assert.Equal(0, LinkGames.TierOf(game, idle.Points(0)));
    }

    [Fact]
    public void TheBestsGoThroughASaveAndPayNoBattlePoints()
    {
        var records = new RideRecords();
        Assert.Equal(0, records.RecordLink(LinkGame.Rope, 500, 0, 22).Paid);
        records.RecordLink(LinkGame.Rope, 300, 0, 25);
        records.RecordLink(LinkGame.Berries, 420, 2);
        var json = System.Text.Json.JsonSerializer.Serialize(new SaveData { Rides = records.ToSave() });
        var again = new RideRecords();
        again.Load(System.Text.Json.JsonSerializer.Deserialize<SaveData>(json)!.Rides);
        Assert.Equal(500, again.BestOf("link:rope"));
        Assert.Equal(25, again.BestOf(LinkGames.TurnsKey));
        Assert.Equal(2, again.RunsOf("link:rope"));
        Assert.Equal(420, again.BestOf("link:berries"));
        Assert.Equal(0, again.PointsWon);
    }

    [Theory]
    [InlineData(LinkGame.Rope)]
    [InlineData(LinkGame.Berries)]
    public void TheScreenPlaysAGameToItsPrizeTwiceTheSame(LinkGame game)
    {
        string Run()
        {
            var screen = new RideScreen();
            var records = new RideRecords();
            screen.OpenLink(game, Joyful, game == LinkGame.Rope ? Jumper() : LinkGames.CounterDodrio(), records, TimingAssist.Off, new Random(11));
            Assert.Equal(RidePhase.Briefing, screen.Phase);
            screen.Confirm();
            Assert.Equal(RidePhase.Riding, screen.Phase);
            screen.PlayLink(int.MaxValue, e => e.Autopilot());
            Assert.Equal(RidePhase.Results, screen.Phase);
            screen.Confirm();
            Assert.Equal(RidePhase.Points, screen.Phase);
            screen.Confirm();
            Assert.False(screen.IsActive);
            Assert.Equal(1 + LinkGames.TierOf(game, screen.Result.Score), screen.Outcome);
            Assert.Equal(1, records.RunsOf(LinkGames.KeyOf(game)));
            Assert.Equal(0, screen.Result.Paid);
            return $"{screen.Result} {screen.Tier}";
        }
        Assert.Equal(Run(), Run());
    }

    [Fact]
    public void TheBriefingMayBeLeftAndAGameBegunMayNot()
    {
        var screen = new RideScreen();
        screen.OpenLink(LinkGame.Rope, Joyful, Jumper(), new RideRecords(), TimingAssist.Off, new Random(1));
        screen.Cancel();
        Assert.False(screen.IsActive);
        Assert.Equal(0, screen.Outcome);
        screen.OpenLink(LinkGame.Rope, Joyful, Jumper(), new RideRecords(), TimingAssist.Off, new Random(1));
        screen.Confirm();
        screen.Cancel();
        Assert.True(screen.IsActive);
    }

    // ------------------------------------------------------------------ the rooms' scripts

    private const string Games = "VAR_MAP_SCENE_TWO_ISLAND_JOYFUL_GAME_CORNER";

    [Fact]
    public void TwoIslandsManOffersNoGameWhileTheFamilyHasItsTroubles()
    {
        foreach (int scene in new[] { 1, 3 })
        {
            var host = new HeadlessScriptHost();
            host.Story.SetVar(Games, scene);
            Play(host, "two_island_joyful_game_corner.InfoMan");
            Assert.Empty(host.Asked);
        }
        Assert.Single(Play(new HeadlessScriptHost { RidePlace = 0 }, "two_island_joyful_game_corner.InfoMan", 2).Asked);
    }

    private static HeadlessScriptHost Play(HeadlessScriptHost host, string script, params int[] answers)
    {
        foreach (int a in answers) host.Answers.Enqueue(a);
        var found = ScriptLibrary.Default.Find(script)!;
        // On the room's map, started by whoever runs it, as talking to them does
        host.Map ??= MapDatabase.Get(found.File.StartsWith("mossdeep", StringComparison.Ordinal) ? "MossdeepCity_GameCorner_1F" : "TwoIsland_JoyfulGameCorner");
        var self = host.Map.Everyone.FirstOrDefault(n => n.Script == script.Split('.')[1]);
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        // Two Island's games run once her father has said so (the room's own story)
        if (found.File.StartsWith("two_island", StringComparison.Ordinal) && host.Story.Var(Games) == 0) host.Story.SetVar(Games, 4);
        runner.Start(found, self);
        runner.RunToEnd();
        Assert.Empty(host.Problems);
        return host;
    }

    private static int Held(HeadlessScriptHost host, string item) => host.Bag.GetQuantity(ItemDatabase.Get(item)!);

    [Theory]
    // the room's script, the offer's answer, the screen's answer, the berry and how many it brings
    [InlineData("two_island_joyful_game_corner.InfoMan", 0, 2, "Oran Berry", 2)]
    [InlineData("two_island_joyful_game_corner.InfoMan", 0, 3, "Sitrus Berry", 2)]
    [InlineData("two_island_joyful_game_corner.InfoMan", 0, 4, "Lum Berry", 3)]
    [InlineData("two_island_joyful_game_corner.InfoMan", 1, 2, "Pecha Berry", 2)]
    [InlineData("two_island_joyful_game_corner.InfoMan", 1, 3, "Leppa Berry", 2)]
    [InlineData("two_island_joyful_game_corner.InfoMan", 1, 4, "Sitrus Berry", 3)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 0, 2, "Cheri Berry", 2)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 0, 3, "Persim Berry", 2)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 0, 4, "Lum Berry", 3)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 1, 2, "Chesto Berry", 2)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 1, 3, "Sitrus Berry", 2)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 1, 4, "Leppa Berry", 3)]
    public void EachRoomHandsOverTheBerriesOfThePrizeWon(string script, int offer, int outcome, string berry, int count)
    {
        var host = new HeadlessScriptHost { RidePlace = outcome, RideScore = 900 };
        int before = Held(host, berry);
        Play(host, script, offer);
        Assert.Equal(before + count, Held(host, berry));
        var game = offer == 0 ? LinkGame.Rope : LinkGame.Berries;
        Assert.Equal(1, host.Rides!.RunsOf(LinkGames.KeyOf(game)));
        Assert.Equal(0, host.Frontier.BattlePoints);
    }

    [Theory]
    [InlineData("two_island_joyful_game_corner.InfoMan", 0)]
    [InlineData("two_island_joyful_game_corner.InfoMan", 1)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 0)]
    [InlineData("mossdeep_city_game_corner_1f.Attendant", 1)]
    public void NoPrizeAndABackingOutHandOverNothing(string script, int offer)
    {
        foreach (int outcome in new[] { 0, 1 })
        {
            var host = new HeadlessScriptHost { RidePlace = outcome, RideScore = 20 };
            var berries = new[] { "Oran Berry", "Sitrus Berry", "Lum Berry", "Pecha Berry", "Leppa Berry", "Cheri Berry", "Persim Berry", "Chesto Berry" };
            int[] before = berries.Select(b => Held(host, b)).ToArray();
            Play(host, script, offer);
            Assert.Equal(before, berries.Select(b => Held(host, b)).ToArray());
            Assert.Equal(outcome, host.Rides!.RunsOf(LinkGames.KeyOf(offer == 0 ? LinkGame.Rope : LinkGame.Berries)));
        }
    }

    [Fact]
    public void WithNobodyFitToJumpTheSkippingGameIsRefused()
    {
        var host = Play(new HeadlessScriptHost { RopeJumper = null }, "two_island_joyful_game_corner.InfoMan", 0);
        Assert.Contains(host.Transcript, line => line.Text.Contains("fit to jump"));
        Assert.Equal(0, host.Rides!.RunsOf("link:rope"));
    }

    [Theory]
    [InlineData("two_island_joyful_game_corner")]
    [InlineData("mossdeep_city_game_corner_1f")]
    public void TheBoardsTellNothingUntilAGameHasBeenPlayedAndThenTheBests(string place)
    {
        var host = new HeadlessScriptHost();
        Play(host, place + ".JumpBoard");
        Play(host, place + ".BerryBoard");
        Assert.Equal(2, host.Transcript.Count(l => l.Text.Contains("Nothing has been written up yet")));
        host.Rides!.RecordLink(LinkGame.Rope, 1230, 0, 31);
        host.Rides.RecordLink(LinkGame.Berries, 640, 1);
        host.Transcript.Clear();
        Play(host, place + ".JumpBoard");
        Assert.Contains(host.Transcript, l => l.Text.Contains("31"));
        Assert.Contains(host.Transcript, l => l.Text.Contains("1,230"));
        Play(host, place + ".BerryBoard");
        Assert.Contains(host.Transcript, l => l.Text.Contains("640"));
    }

    [Theory]
    [InlineData("TwoIsland_JoyfulGameCorner")]
    [InlineData("MossdeepCity_GameCorner_1F")]
    public void TheRoomsRecordBoardsAreReadByTheirScripts(string name)
    {
        var map = MapDatabase.Get(name);
        Assert.Equal(name, map.Name);
        Assert.Contains("JumpBoard", map.TileScripts.Values);
        Assert.Contains("BerryBoard", map.TileScripts.Values);
    }
}
