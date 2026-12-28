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
/// Plan 50 · IP6: what the second batch of moves brought to a battle on the land: bodies that turn on their way, a hold that
/// ends in a throw, one's own shadow, snow out of the air, a wind of a pose's, a whirl that stays where it is and a blast.
/// Its rows are held by <see cref="MoveStagesTests"/> as every batch's are. GPU-free.
/// </summary>
public class MoveStagesBatch2Tests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame) Ground()
    {
        static float Land(float x, float z) => 0f;
        var frame = new BattleFrame(new Vector3(0, 0, -4), new Vector3(0, 0, 4), Land);
        var touch = new LandTouch(frame, (_, _) => LandGround.Grass);
        var actor = new BattleActor(frame, touch);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) actor.Measure(side, ActorSize.Typical(1.2f));
        return (actor, touch, frame);
    }

    private static MoveShown Shown(string move)
    {
        var data = MoveDatabase.Get(move)!;
        return new MoveShown(move, data.Type, data.Category, Mine, data.Target is MoveTarget.User or MoveTarget.UserSide ? Mine : Theirs, false, false, false, false);
    }

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame, BodyAct Act) Played(string move)
    {
        var (actor, touch, frame) = Ground();
        actor.Begin(Shown(move), 0f, 1.2f, 1.2f);
        return (actor, touch, frame, actor.LastBegun!);
    }

    private static List<LandSolid> Solids(LandTouch touch, float time)
    {
        var things = new List<LandSolid>();
        touch.Emit(time, new FxList(), new List<LyingQuad>(), things);
        return things;
    }

    [Fact]
    public void TheSecondBatchIsAHundredAndFiftyMovesOfTheGame()
    {
        var moves = MoveStaging.MovesOf("IP6").ToList();
        Assert.Equal(150, moves.Count);
        Assert.Empty(moves.Where(m => MoveDatabase.Get(m) is not { Kind: MoveKind.Standard }));
        Assert.Empty(moves.Intersect(MoveStaging.MovesOf("IP5")));
    }

    /// <summary>A drill and a top are turning as they strike, and have made whole turns when they stop.</summary>
    [Fact]
    public void ABodyThatTurnsStopsFacingItsFoe()
    {
        foreach (string move in MoveStaging.MovesOf("IP6").Where(m => MoveStaging.StageOf(m) is { Drills: > 0 } or { Spins: > 0 }))
        {
            var (actor, _, _, act) = Played(move);
            float Turn(float t) => actor.Of(BattleSide.Player, t) is var b ? b.Roll + b.Spin + b.Twist : 0f;
            Assert.Equal(0f, Turn(act.Start + 0.05f), 3);
            Assert.True(Turn(act.Blow) - Turn(act.Blow - 0.1f) > 0.5f, move);
            float end = Turn(act.LastBlow + BattleActor.TurnsOn + 0.05f) / MathF.Tau;
            Assert.Equal(MathF.Round(end), end, 3);
        }
    }

    /// <summary>What is held is shaken where it stands, and thrown over only as it is let go.</summary>
    [Fact]
    public void WhatIsHeldIsThrownAsItIsLetGo()
    {
        foreach (string move in new[] { "Submission", "Vital Throw" })
        {
            var (actor, _, frame, act) = Played(move);
            Assert.True(act.Holds > 0f, move);
            Vector3 Off(float t) => actor.Of(BattleSide.Enemy, t).Feet - frame.Feet(BattleSide.Enemy);
            for (float t = act.Blow; t < act.Blow + act.Holds; t += 0.02f) Assert.True(Off(t).Length() < 0.4f && Off(t).Y < 0.01f, move);
            Assert.True(Enumerable.Range(0, 30).Max(i => Off(act.Blow + act.Holds + i * 0.02f).Y) > 0.6f, $"{move} throws nobody");
            Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Enemy, 0f, act.Home + 1.5f));
            Assert.Equal(frame.Feet(BattleSide.Enemy), actor.Of(BattleSide.Enemy, act.Home + 1.5f).Feet);
        }
    }

    [Fact]
    public void AShadowDigsNothing()
    {
        foreach (string move in new[] { "Shadow Sneak", "Phantom Force" })
        {
            var (actor, touch, _, act) = Played(move);
            Assert.True(act.Dark, move);
            for (float t = 0f; t < act.Home; t += 0.1f) Assert.Empty(Solids(touch, t));
            Assert.True(actor.Of(BattleSide.Player, act.Blow - 0.05f).Hidden, move);
        }
    }

    [Fact]
    public void SnowComesDownOutOfTheAirAndClodsFromTheHand()
    {
        var (_, snow, _, act) = Played("Avalanche");
        // (powder on its way, lumps once it lies)
        var air = new FxList();
        var falling = new List<LandSolid>();
        snow.Emit(act.Blow - 0.35f, air, new List<LyingQuad>(), falling);
        Assert.Empty(falling);
        Assert.Contains(air.Quads, q => q.Shape == FxShape.Smoke && q.Center.Y > 3f);
        Assert.True(Solids(snow, act.Blow + 0.7f).Count(s => s.Shape == 6) >= 10);
        Assert.Equal(1f, act.Blow - act.Start, 3);
        var (_, mud, _, slap) = Played("Mud-Slap");
        Assert.All(Solids(mud, slap.Blow - 0.1f), s => Assert.True(s.At.Y < 2.5f));
        Assert.NotEmpty(Solids(mud, slap.Blow - 0.1f));
    }

    /// <summary>Whoever is caught in the sand goes into it and is out again.</summary>
    [Fact]
    public void SandTakesItsFoeInAndGivesItBack()
    {
        var (actor, _, _, act) = Played("Sand Tomb");
        Assert.InRange(actor.Of(BattleSide.Enemy, act.Blow + 0.4f).Sunk, 0.3f, 0.5f);
        Assert.Equal(0f, actor.Of(BattleSide.Enemy, act.Blow + 0.94f).Sunk, 2);
    }

    /// <summary>A whirl of fire comes up about its foe and goes nowhere; a whirlwind crosses the land.</summary>
    [Fact]
    public void ARootedWhirlStaysAboutItsFoe()
    {
        float Nearest(string move, float share)
        {
            var (_, _, frame, act) = Played(move);
            var places = new FxPlaces();
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) places.Set(side, 0, frame.Feet(side), 1.2f);
            var fx = new FxList();
            LandBlows.Funnel(act, act.Start + (act.Blow - act.Start) * share, places, fx);
            Assert.NotEmpty(fx.Quads);
            return fx.Quads.Min(q => Vector3.Distance(q.Center with { Y = 0f }, frame.Feet(BattleSide.Enemy) with { Y = 0f }));
        }
        Assert.True(Nearest("Fire Spin", 1f) < 1f);
        Assert.True(Nearest("Hurricane", 0.4f) > 2f);
    }

    [Fact]
    public void AWaveIsOfWhatItsMoveIs()
    {
        Assert.Equal(WaveTint.Water, WaveTint.Of(Played("Surf").Act));
        Assert.Equal(WaveTint.Mud, WaveTint.Of(Played("Muddy Water").Act));
        Assert.Equal(WaveTint.Sludge, WaveTint.Of(Played("Sludge Wave").Act));
    }

    /// <summary>A pose may raise a wind; it keeps nobody waiting for it.</summary>
    [Fact]
    public void AWindRaisedByAPoseGoesOverTheLand()
    {
        foreach (string move in new[] { "Whirlwind", "Tailwind" })
        {
            var (actor, touch, _) = Ground();
            Assert.Equal(0f, actor.Begin(Shown(move), 0f, 1.2f, 1.2f));
            var fx = new FxList();
            touch.Emit(0.8f, fx, new List<LyingQuad>(), new List<LandSolid>());
            Assert.True(fx.Quads.Count > 30, move);
        }
    }

    /// <summary>A blast leaves the land torn about its user, within the marks the land keeps.</summary>
    [Fact]
    public void ABlastTearsTheLandOpen()
    {
        var (_, touch, _, act) = Played("Explosion");
        var lying = new List<LyingQuad>();
        touch.Emit(act.Blow + 1f, new FxList(), lying, new List<LandSolid>());
        Assert.True(lying.Count > 10);
        Assert.InRange(touch.Marks, 10, LandTouch.MostMarks);
    }
}
