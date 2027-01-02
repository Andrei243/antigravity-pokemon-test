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
/// Plan 50 · IP9: the fifth batch of moves on the land and what it brought: what is hurled over it (an egg, a ball of ice
/// that rolls, arrows out of the sky), what breaks out of the ground under a foe, one that is tripped, one held in the air.
/// GPU-free. What holds for every batch's rows is <see cref="MoveStagesTests"/>'.
/// </summary>
public class MoveStagesBatch5Tests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame, BodyAct Act) Played(string move, bool missed = false, int blows = 1, LandGround on = LandGround.Grass)
    {
        var frame = new BattleFrame(new Vector3(0, 0, -4), new Vector3(0, 0, 4), (_, _) => 0f);
        var touch = new LandTouch(frame, (_, _) => on);
        var actor = new BattleActor(frame, touch);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) actor.Measure(side, ActorSize.Typical(1.2f));
        var data = MoveDatabase.Get(move)!;
        actor.Begin(new MoveShown(move, data.Type, data.Category, Mine, data.Target is MoveTarget.User or MoveTarget.UserSide ? Mine : Theirs, missed, false, false, false), 0f, 1.2f, 1.2f, blows: blows);
        return (actor, touch, frame, actor.LastBegun!);
    }

    private static List<LandSolid> Solids(LandTouch touch, float time, int shape)
    {
        var things = new List<LandSolid>();
        touch.Emit(time, new FxList(), new List<LyingQuad>(), things);
        return things.Where(t => t.Shape == shape).ToList();
    }

    private static float Up(BattleActor actor, BattleFrame frame, float time) => actor.Of(BattleSide.Enemy, time).Feet.Y - frame.Feet(BattleSide.Enemy).Y;

    /// <summary>The first half of what no batch of the regions' own has, by number, no gap in it: IP10 begins after its last.</summary>
    [Fact]
    public void TheFifthBatchEndsWithLightOfRuin()
    {
        var moves = MoveStaging.MovesOf("IP9").Select(m => MoveDatabase.Get(m)).ToList();
        Assert.Equal(174, moves.Count);
        Assert.Empty(moves.Where(m => m is not { Kind: MoveKind.Standard }));
        int last = MoveDatabase.Get("Light of Ruin")!.Id;
        Assert.Equal(last, moves.Max(m => m!.Id));
    }

    /// <summary>An egg is in the air on its way, at the foe as the blow lands, and gone.</summary>
    [Theory]
    [InlineData("Egg Bomb", LandSolids.Egg)]
    [InlineData("Ice Ball", LandSolids.IceBall)]
    [InlineData("Natural Gift", LandSolids.Apple)]
    public void WhatIsHurledIsThereAsTheBlowLands(string move, int shape)
    {
        var (_, touch, frame, act) = Played(move);
        Assert.Empty(Solids(touch, act.Start + 0.05f, shape));
        var half = Assert.Single(Solids(touch, act.Blow - 0.2f, shape));
        var there = Assert.Single(Solids(touch, act.Blow - 0.005f, shape));
        var foe = frame.World(frame.Feet(BattleSide.Enemy));
        float Off(LandSolid s) => new Vector2(s.At.X - foe.X, s.At.Z - foe.Z).Length();
        Assert.True(Off(there) < 0.3f && Off(half) > 1.5f, move);
        Assert.Empty(Solids(touch, act.Blow + 0.05f, shape));
    }

    /// <summary>A ball of ice goes along the ground, and turns over as far as it has come.</summary>
    [Fact]
    public void ABallRollsAlongTheGround()
    {
        var (_, touch, _, act) = Played("Ice Ball");
        for (float t = act.Blow - 0.4f; t < act.Blow; t += 0.05f)
            Assert.InRange(Assert.Single(Solids(touch, t, LandSolids.IceBall)).At.Y, 0.3f, 0.7f);
        Assert.True(Solids(touch, act.Blow - 0.01f, LandSolids.IceBall)[0].Tumble > 8f);
    }

    /// <summary>Arrows and diamonds fall out of the sky, stand in the ground and go down into it; in water they are gone at once.</summary>
    [Theory]
    [InlineData("Thousand Arrows", LandSolids.Arrow, 14)]
    [InlineData("Diamond Storm", LandSolids.Diamond, 12)]
    public void WhatFallsStandsInTheGround(string move, int shape, int count)
    {
        var (_, touch, _, act) = Played(move);
        Assert.Contains(Solids(touch, act.Blow - 0.3f, shape), s => s.At.Y > 2f);
        var standing = Solids(touch, act.Blow + 1f, shape);
        Assert.Equal(count, standing.Count);
        Assert.All(standing, s => Assert.InRange(s.At.Y, 0f, s.Size));
        Assert.Empty(Solids(touch, act.Blow + LandTouch.StandsFor + 2f, shape));
        (_, touch, _, act) = Played(move, on: LandGround.Water);
        Assert.Empty(Solids(touch, act.Blow + 1f, shape));
    }

    /// <summary>Whatever breaks out of the ground throws its foe up by as much as its row says, and only when it lands.</summary>
    [Fact]
    public void TheGroundThrowsAFoeUp()
    {
        foreach (string move in MoveStaging.MovesOf("IP9").Where(m => MoveStaging.StageOf(m)!.Heaves > 0f))
        {
            var (actor, _, frame, act) = Played(move);
            float heaves = MoveStaging.StageOf(move)!.Heaves;
            Assert.InRange(Enumerable.Range(0, 60).Max(i => Up(actor, frame, act.Blow + i * 0.01f)), heaves * 0.95f, heaves * 1.05f);
            Assert.Equal(0f, Up(actor, frame, act.Blow + 1.2f), 3);
            (actor, _, frame, act) = Played(move, missed: true);
            for (float t = 0f; t < act.Home; t += 0.05f) Assert.Equal(0f, Up(actor, frame, t), 3);
        }
    }

    [Fact]
    public void AKnotOfGrassTripsItsFoe()
    {
        var (actor, _, frame, act) = Played("Grass Knot");
        Assert.True(actor.Of(BattleSide.Enemy, act.Blow + 0.35f).Pitch > 1f);
        var rest = actor.Of(BattleSide.Enemy, act.Blow + BattleActor.GiveWay + 0.1f);
        Assert.Equal((frame.Feet(BattleSide.Enemy), 0f), (rest.Feet, rest.Pitch));
        Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Enemy, 0f, act.Home + 0.5f));
    }

    /// <summary>Telekinesis holds its foe off the ground, hurts nobody and keeps nobody waiting; Magnet Rise lifts its user.</summary>
    [Fact]
    public void APoseMayLiftAFoeOrItsUser()
    {
        var (actor, _, frame, act) = Played("Telekinesis");
        Assert.InRange(Up(actor, frame, act.Blow + 0.45f), 0.8f, 1f);
        Assert.Equal(0f, Up(actor, frame, act.Blow + 1f), 3);
        Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Enemy, 0f, 2f));
        (actor, _, frame, act) = Played("Magnet Rise");
        Assert.True(actor.Of(BattleSide.Player, act.Start + 0.6f).Feet.Y - frame.Feet(BattleSide.Player).Y > 0.2f);
        Assert.Equal(frame.Feet(BattleSide.Player), actor.Of(BattleSide.Player, act.Home + 0.01f).Feet);
    }

    /// <summary>Every solid of the batch has a place of its own among the shapes, and a move of several throws one for each.</summary>
    [Fact]
    public void TheSolidsHavePlacesOfTheirOwn()
    {
        int[] mine = { LandSolids.Block, LandSolids.Egg, LandSolids.Diamond, LandSolids.Arrow, LandSolids.IceBall, LandSolids.Steel };
        Assert.Equal(mine.Length, mine.Distinct().Count());
        Assert.All(mine, s => Assert.InRange(s, 9, LandSolids.Shapes - 1));
        foreach (string move in MoveStaging.MovesOf("IP9"))
            if (MoveStaging.StageOf(move)!.Hurls is { } what)
            {
                Assert.InRange(what.Shape, 0, LandSolids.Shapes - 1);
                Assert.InRange(what.Count, 0, 16);
                Assert.False(what.Falls && what.Bowls, move);
            }
    }
}
