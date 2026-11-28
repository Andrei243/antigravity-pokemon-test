using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Xunit;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.Cabinets;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>Plan 42 · PS10: the arcade's pinball table (<see cref="Pinball"/>, <see cref="PinballScreen"/>).</summary>
public class PinballTests
{
    private static readonly List<string> Seen = new() { "Bidoof", "Starly", "Shinx" };

    /// <summary>A game with the flippers held by a seeded hand, its every frame's place and events.</summary>
    private static List<(Vector2 At, PinballEvent Events, int Score)> Play(uint seed, uint hand, int most = 100000)
    {
        var table = new Pinball(seed, Seen);
        var dice = new Random((int)hand);
        var trace = new List<(Vector2, PinballEvent, int)>();
        bool left = false, right = false;
        while (!table.Over && table.Frames < most)
        {
            if (table.Frames % 7 == 0) (left, right) = (dice.Next(3) == 0, dice.Next(3) == 0);
            var events = table.Step(new PinballInput(left, right, table.Waiting));
            trace.Add((table.Position, events, table.Score));
        }
        return trace;
    }

    [Fact]
    public void AGameIsAPureFunctionOfItsSeedAndItsPresses()
    {
        Assert.Equal(Play(77, 5), Play(77, 5));
        Assert.NotEqual(Play(77, 5), Play(78, 5));
    }

    [Fact]
    public void EveryBallDrainsAndNeverLeavesTheTable()
    {
        for (uint seed = 1; seed <= 40; seed++)
        {
            var trace = Play(seed, seed * 13);
            Assert.Equal(Pinball.Balls, trace.Count(f => f.Events.HasFlag(PinballEvent.Drain)));
            // The bound: three balls, each at most its longest and the ten seconds a dead one is given
            Assert.True(trace.Count <= Pinball.Balls * (Pinball.LongestBall + Pinball.Rate * 12), $"seed {seed}: {trace.Count} frames");
            Assert.All(trace, f => Assert.True(f.At.X is > 20 - 1 and < 380 + 1 && f.At.Y is > 20 - 1 and < Pinball.Height + 30, $"seed {seed}: {f.At}"));
        }
        // And with a quick hand holding every ball, which gives out only at the longest ball
        var table = new Pinball(3, Seen);
        while (!table.Over && table.Frames < 100000) table.Step(table.Autopilot());
        Assert.True(table.Over);
        Assert.True(table.Frames <= Pinball.Balls * (Pinball.LongestBall + Pinball.Rate * 12));
    }

    [Fact]
    public void TheCoinsStayUnderTheirCap()
    {
        for (uint seed = 1; seed <= 8; seed++)
        {
            var table = new Pinball(seed, Seen);
            while (!table.Over && table.Frames < 100000) table.Step(table.Autopilot());
            Assert.InRange(table.Coins, 0, Pinball.MostCoins);
        }
        var idle = new Pinball(1, Seen);
        while (!idle.Over) idle.Step(new PinballInput(false, false, idle.Waiting));
        Assert.Equal(0, idle.Coins);
    }

    /// <summary>The ball rolled down through a lane once, until the lane counts it.</summary>
    private static PinballEvent ThroughLane(Pinball table, int lane)
    {
        var at = Pinball.Lanes[lane];
        table.Place(new Vector2(at.X, at.Y - 26), new Vector2(0, 3));
        var all = PinballEvent.None;
        for (int i = 0; i < 20 && !all.HasFlag(PinballEvent.Lane); i++) all |= table.Step(default);
        return all;
    }

    [Fact]
    public void ALaneLitThreeTimesShowsASpeciesWhichIsHitForABonus()
    {
        var table = new Pinball(9, Seen);
        for (int n = 1; n <= Pinball.LaneFull; n++)
        {
            var events = ThroughLane(table, 0);
            Assert.True(events.HasFlag(PinballEvent.Lane));
            Assert.Equal(n, table.LaneLit(0));
            Assert.Equal(n == Pinball.LaneFull, events.HasFlag(PinballEvent.SpeciesShown));
        }
        Assert.Contains(table.Shown, Seen);
        int before = table.Score;
        table.Place(Pinball.Target.At - new Vector2(0, 45), new Vector2(0, 6));
        var hit = PinballEvent.None;
        for (int i = 0; i < 20 && !hit.HasFlag(PinballEvent.Bonus); i++) hit |= table.Step(default);
        Assert.True(hit.HasFlag(PinballEvent.Bonus));
        Assert.True(table.Score >= before + Pinball.BonusScore);
        Assert.Null(table.Shown);
        Assert.Equal(0, table.LaneLit(0));
        Assert.Equal(1, table.Bonuses);
    }

    [Fact]
    public void WithNoSpeciesSeenTheTargetShowsOneOfTheHelpers()
    {
        var table = new Pinball(2, Array.Empty<string>());
        for (int n = 0; n < Pinball.LaneFull; n++) ThroughLane(table, 1);
        Assert.Contains(table.Shown, CabinetDatabase.Helpers);
    }

    [Fact]
    public void TheScreenIsPlayedToItsCoinsAndAGameGivenUpPaysNothing()
    {
        int Run(out int score)
        {
            var screen = new PinballScreen();
            screen.Open(31, Seen, 0);
            screen.Confirm();
            for (int i = 0; i < 100000 && screen.Phase == PinballPhase.Play; i++) screen.Step(screen.Table!.Autopilot());
            Assert.Equal(PinballPhase.Result, screen.Phase);
            score = screen.Score;
            screen.Confirm();
            Assert.False(screen.IsActive);
            return screen.Outcome;
        }
        int coins = Run(out int first);
        Assert.Equal(coins, Run(out int second));
        Assert.Equal(first, second);
        Assert.True(coins > 0);

        var left = new PinballScreen();
        left.Open(31, Seen, 0);
        left.Confirm();
        for (int i = 0; i < 600; i++) left.Step(left.Table!.Autopilot());
        left.Cancel();
        Assert.Equal(PinballPhase.ConfirmQuit, left.Phase);
        left.Move(1, 0);
        left.Confirm();
        Assert.False(left.IsActive);
        Assert.Equal(0, left.Outcome);
    }

    [Fact]
    public void APullOfThePlungerIsKeptUntilAStepTakesIt()
    {
        var screen = new PinballScreen();
        screen.Open(31, Seen, 0);
        screen.Confirm();
        // At 120 frames a second every other update runs no step of the table: the press comes on such a one
        screen.Advance(1f / 120f, false, false, true);
        Assert.True(screen.Table!.Waiting);
        screen.Advance(1f / 120f, false, false, false);
        Assert.False(screen.Table.Waiting);
    }

    [Fact]
    public void TheBestScoreGoesThroughASave()
    {
        var records = new CabinetRecords();
        records.RecordStage(CabinetRecords.PinballKey, 5000, false);
        records.RecordStage(CabinetRecords.PinballKey, 300, false);
        var again = new CabinetRecords();
        again.Load(records.ToSave());
        Assert.Equal(5000, again.BestOf(CabinetRecords.PinballKey));
        Assert.Empty(again.StagesCleared);
    }

    [Fact]
    public void TheTablesScriptSendsThePlayerToItOnlyWithACoinCase()
    {
        foreach (bool coinCase in new[] { false, true })
        {
            var host = new HeadlessScriptHost();
            if (coinCase) host.Bag.AddItem(ItemDatabase.Get("Coin Case")!, 1);
            host.Answers.Enqueue(0);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find("LumioseCity_Arcade.PinballTable")!, new NPC { Name = "" });
            runner.RunToEnd();
            Assert.Equal(coinCase, host.Log.Contains("pastime cabinet 2"));
        }
    }
}
