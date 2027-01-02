using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP7: the third batch of moves on the land and what it brought: who goes rolled up or whirling, who is thrown
/// up, seized and thrown down or held, a whip, a whirlpool, pins and an apple, two poses. GPU-free. What holds for every
/// batch's rows is <see cref="MoveStagesTests"/>'.
/// </summary>
public class MoveStagesBatch3Tests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame, BodyAct Act) Played(string move, float at = 0f, bool missed = false, int blows = 1)
    {
        var frame = new BattleFrame(new Vector3(0, 0, -4), new Vector3(0, 0, 4), (_, _) => 0f);
        var touch = new LandTouch(frame, (_, _) => LandGround.Grass);
        var actor = new BattleActor(frame, touch);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) actor.Measure(side, ActorSize.Typical(1.2f));
        var data = MoveDatabase.Get(move)!;
        actor.Begin(new MoveShown(move, data.Type, data.Category, Mine, data.Target is MoveTarget.User or MoveTarget.UserSide ? Mine : Theirs, missed, false, false, false), at, 1.2f, 1.2f, blows: blows);
        return (actor, touch, frame, actor.LastBegun!);
    }

    private static float Up(BattleActor actor, BattleFrame frame, float time) => actor.Of(BattleSide.Enemy, time).Feet.Y - frame.Feet(BattleSide.Enemy).Y;

    [Fact]
    public void TheThirdBatchIsAHundredAndFiftyMovesOfTheGame()
    {
        var moves = MoveStaging.MovesOf("IP7").ToList();
        Assert.Equal(150, moves.Count);
        Assert.Empty(moves.Where(m => MoveDatabase.Get(m) is not { Kind: MoveKind.Standard }));
    }

    /// <summary>Only who goes to its foe can go there rolled up, seize it or keep at it.</summary>
    [Fact]
    public void WhatABodyDoesOnItsWayIsARunners()
    {
        foreach (var move in MoveDatabase.GetAll())
            if (MoveStaging.StageOf(move.Name) is { } stage && (stage.Rolls || stage.Whirls || stage.Toss > 0f || stage.Lifts > 0f || stage.Keeps > 0f))
            {
                Assert.True(MoveStaging.WayOf(move, false) == ActWay.Strike || stage is { Way: ActWay.Shoot, Whirls: true, Toss: 0f, Lifts: 0f, Rolls: false }, move.Name);
                Assert.True(stage.Toss <= 0f || stage.Lifts > 0f && stage.Blows == 1, move.Name);
                Assert.InRange(stage.Toss, 0f, 1.2f);
                Assert.InRange(stage.Lifts, 0f, 3.5f);
            }
    }

    /// <summary>One that rolls turns over whole times: upright as it sets off and as it lands, and never tipped back between two moments.</summary>
    [Theory]
    [InlineData("Rollout")]
    [InlineData("Flame Wheel")]
    [InlineData("Aura Wheel")]
    public void ARollTurnsOverWholeTimes(string move)
    {
        var (actor, _, _, act) = Played(move);
        float most = 0f, last = 0f;
        for (float t = act.Start + MoveStaging.Gather + 0.01f; t < act.Blow; t += 0.01f)
        {
            float pitch = actor.Of(BattleSide.Player, t).Pitch;
            Assert.True(pitch >= last - 0.001f, $"{move} rolls back at {t:0.00}");
            most = last = pitch;
        }
        float turns = most / MathF.Tau;
        Assert.True(turns > 0.9f && MathF.Abs(turns - MathF.Round(turns)) < 0.06f, $"{move} ends {turns:0.00} turns round");
    }

    [Fact]
    public void ATopSpinsWholeTimes()
    {
        var (actor, _, _, act) = Played("Ice Spinner");
        float spin = MathF.Abs(actor.Of(BattleSide.Player, act.Blow - 0.001f).Spin) / MathF.Tau;
        Assert.InRange(spin, 2.9f, 3.05f);
    }

    /// <summary>Seized before the blow, high up in the middle, and on the ground again as the blow lands.</summary>
    [Theory]
    [InlineData("Seismic Toss", 2.5f)]
    [InlineData("Circle Throw", 1.1f)]
    [InlineData("Storm Throw", 1.1f)]
    public void AThrowIsDownAsTheBlowLands(string move, float high)
    {
        var (actor, _, frame, act) = Played(move);
        Assert.True(act.Toss > 0f);
        Assert.Equal(0f, Up(actor, frame, act.Blow - act.Toss - 0.05f), 2);
        Assert.True(Enumerable.Range(0, 40).Max(i => Up(actor, frame, act.Blow - act.Toss * i / 40f)) > high);
        Assert.InRange(Up(actor, frame, act.Blow - 0.001f), -0.01f, 0.1f);
        // Whoever has seized it is there all that time
        Assert.Null(LandChecks.Arrives(actor, act));
        Assert.True(actor.Progress(act, act.Blow - act.Toss + 0.02f).Along > act.Contact - 0.1f);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) Assert.Null(LandChecks.GoesSmoothly(actor, side, 0f, act.Home + 0.2f));
    }

    /// <summary>One that misses lifts nobody and is waited for no longer than any runner.</summary>
    [Fact]
    public void AThrowThatMissesLiftsNobody()
    {
        var (actor, _, frame, act) = Played("Seismic Toss", missed: true);
        Assert.Equal(0f, act.Toss);
        for (float t = 0f; t < act.Home; t += 0.05f) Assert.Equal(0f, Up(actor, frame, t), 3);
        Assert.True(act.Blow - act.Start < 1.5f);
    }

    /// <summary>Held, a foe stays where it stands until it is let go, and its holder stays by it.</summary>
    [Theory]
    [InlineData("Wrap")]
    [InlineData("Bind")]
    [InlineData("Jaw Lock")]
    public void WhoeverIsHeldStaysThere(string move)
    {
        var (actor, _, frame, act) = Played(move);
        Assert.True(act.Holds > 0.3f);
        for (float t = act.Blow; t < act.Blow + act.Holds; t += 0.04f)
        {
            Assert.True(Vector3.Distance(actor.Of(BattleSide.Enemy, t).Feet, frame.Feet(BattleSide.Enemy)) < 0.2f, move);
            Assert.True(actor.Progress(act, t).Along > act.Contact - 0.05f, move);
        }
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) Assert.Null(LandChecks.GoesSmoothly(actor, side, 0f, act.Home + 0.2f));
    }

    [Theory]
    [InlineData("Waterfall")]
    [InlineData("Dragon Tail")]
    public void AFoeIsThrownUpByTheBlow(string move)
    {
        var (actor, _, frame, act) = Played(move);
        Assert.Equal(0f, Up(actor, frame, act.Blow - 0.02f), 3);
        Assert.True(Up(actor, frame, act.Blow + 0.27f) > 1f);
        Assert.Equal(0f, Up(actor, frame, act.Blow + 0.6f), 2);
    }

    private static List<LandSolid> Solids(LandTouch touch, float time)
    {
        var things = new List<LandSolid>();
        touch.Emit(time, new FxList(), new List<LyingQuad>(), things);
        return things;
    }

    /// <summary>One apple comes down out of the air, and one pin crosses for each that lands.</summary>
    [Fact]
    public void AnAppleFallsAndPinsFly()
    {
        var (_, touch, _, act) = Played("Grav Apple");
        Assert.True(Assert.Single(Solids(touch, act.Blow - 0.4f).Where(s => s.Shape == LandSolids.Apple)).At.Y > 2f);
        Assert.True(Assert.Single(Solids(touch, act.Blow + 1f).Where(s => s.Shape == LandSolids.Apple)).At.Y < 1f);
        // (and doesn't stand in anybody's way for the rest of the battle)
        Assert.DoesNotContain(Solids(touch, act.Blow + LandTouch.AppleLies + 1f), s => s.Shape == LandSolids.Apple);
        (_, touch, _, act) = Played("Pin Missile", blows: 4);
        Assert.Equal(4, Solids(touch, act.LastBlow + 0.01f).Count(s => s.Shape == LandSolids.Pin));
        Assert.InRange(LandSolids.Apple, 0, LandSolids.Shapes - 1);
        Assert.InRange(LandSolids.Pin, 0, LandSolids.Shapes - 1);
    }

    /// <summary>A whirlpool stands about its foe from the first and is gone with it.</summary>
    [Fact]
    public void AWhirlpoolRisesAboutItsFoe()
    {
        var (_, _, frame, act) = Played("Whirlpool");
        var places = new FxPlaces();
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) places.Set(side, 0, frame.Feet(side), 1.2f);
        FxList At(float t)
        {
            var fx = new FxList();
            LandBlows.Funnel(act, t, places, fx);
            return fx;
        }
        var there = At(act.Blow);
        Assert.True(there.Count > 40);
        Assert.All(there.Quads, q => Assert.True(new Vector2(q.Center.X - frame.Feet(BattleSide.Enemy).X, q.Center.Z - frame.Feet(BattleSide.Enemy).Z).Length() < 3.2f));
        Assert.Equal(0, At(act.Blow + 1.2f).Count);
    }

    /// <summary>What passes between the two or lies over both is an act the camera goes with though nobody goes anywhere; a pose that is its user's alone isn't.</summary>
    [Fact]
    public void WhatIsForBothIsSeenWhole()
    {
        Assert.NotNull(Played("Trick").Actor.Staged(0.1f));
        Assert.NotNull(Played("Gravity").Actor.Staged(0.1f));
        Assert.Null(Played("Harden").Actor.Staged(0.1f));
        var cue = LandBlows.AtTheFoe(new EffectCue { Kind = CueKind.Move, Move = "Sticky Web", FromSide = BattleSide.Player, ToSide = BattleSide.Player });
        Assert.Equal((BattleSide.Player, BattleSide.Enemy, "Sticky Web"), (cue.FromSide, cue.ToSide, cue.Move));
    }

    /// <summary>The stage's picture of what the body does here is left out: the jaws of a bite, the leaf and the ball of an apple.</summary>
    [Fact]
    public void WhatTheBodyDoesIsNotPainted()
    {
        Assert.True(LandBlows.StandsFor(Played("Jaw Lock").Act, FxShape.Fang));
        Assert.False(LandBlows.StandsFor(Played("Jaw Lock").Act, FxShape.Spark));
        Assert.True(LandBlows.StandsFor(Played("Grav Apple").Act, FxShape.Orb));
    }

    /// <summary>The two new poses are at rest before and after, and a guard steps out toward the foe.</summary>
    [Fact]
    public void AGuardStepsOut()
    {
        var (actor, _, frame, act) = Played("Block");
        var home = frame.Feet(BattleSide.Player);
        Assert.True(Vector3.Dot(actor.Of(BattleSide.Player, act.Start + 0.5f).Feet - home, BattleActor.Toward(BattleSide.Player)) > 0.2f);
        Assert.Equal(home, actor.Of(BattleSide.Player, act.Home + 0.01f).Feet);
        (actor, _, frame, act) = Played("Tickle");
        Assert.True(Enumerable.Range(0, 24).Max(i => actor.Of(BattleSide.Player, act.Start + i * 0.05f).Yaw) > 0.3f);
        Assert.Equal(0f, actor.Of(BattleSide.Player, act.Home + 0.01f).Yaw);
    }
}
