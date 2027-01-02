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
/// Plan 50 · IP5: the move batches' tables (<see cref="MoveStaging.StageOf"/>), the blow by limb, moves of several blows,
/// what reaches over the land and what is done on the spot. GPU-free. A later batch's rows are held by the same tests.
/// </summary>
public class MoveStagesTests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame) Ground(ActorSize? own = null, float slope = 0f)
    {
        float Land(float x, float z) => z * slope;
        var frame = new BattleFrame(new Vector3(0, Land(0, -4), -4), new Vector3(0, Land(0, 4), 4), Land);
        var touch = new LandTouch(frame, (_, _) => LandGround.Grass);
        var actor = new BattleActor(frame, touch);
        actor.Measure(BattleSide.Player, own ?? ActorSize.Typical(1.2f));
        actor.Measure(BattleSide.Enemy, ActorSize.Typical(1.2f));
        return (actor, touch, frame);
    }

    private static MoveShown Shown(string move)
    {
        var data = MoveDatabase.Get(move)!;
        return new MoveShown(move, data.Type, data.Category, Mine, data.Target is MoveTarget.User or MoveTarget.UserSide ? Mine : Theirs, false, false, false, false);
    }

    private static IEnumerable<string> Staged => MoveDatabase.GetAll().Select(m => m.Name).Where(n => MoveStaging.StageOf(n) != null);

    [Fact]
    public void TheFirstBatchIsAHundredAndFiftyMovesOfTheGame()
    {
        var moves = MoveStaging.MovesOf("IP5").ToList();
        Assert.Equal(150, moves.Count);
        Assert.Empty(moves.Where(m => MoveDatabase.Get(m) is not { Kind: MoveKind.Standard }));
    }

    /// <summary>A row says nothing its move can't do: a pose is a status move's, a way to the foe is not one's.</summary>
    [Fact]
    public void ARowFitsItsMove()
    {
        foreach (string name in Staged)
        {
            var (move, stage) = (MoveDatabase.Get(name)!, MoveStaging.StageOf(name)!);
            Assert.False(string.IsNullOrEmpty(stage.Batch), name);
            if (move.Category == MoveCategory.Status) Assert.True(stage.Way == null && stage.Blow == null && stage.Blows == 1, $"{name}: a status move goes nowhere");
            else Assert.True(stage.Pose == LandPose.Stand, $"{name}: a move that strikes has a way, not a pose");
            // (a tongue may be out of the mouth of one that has come to its foe)
            if (stage.Lash != LashLook.Vine) Assert.True(stage.Way == ActWay.Lash || stage is { Way: null, Lash: LashLook.Tongue }, name);
            if (stage.Wreathed) Assert.True(MoveStaging.WayOf(move, false) is ActWay.Strike or ActWay.Leap, name);
            Assert.InRange(stage.Blows, 1, 6);
        }
    }

    [Theory]
    [InlineData("Crunch", LandBlow.Bite)]
    [InlineData("Dynamic Punch", LandBlow.Punch)]
    [InlineData("Slash", LandBlow.Claw)]
    [InlineData("Iron Tail", LandBlow.Tail)]
    [InlineData("Headbutt", LandBlow.Butt)]
    [InlineData("Tackle", LandBlow.Ram)]
    [InlineData("Peck", LandBlow.Horn)]
    // By their data alone, whatever batch they wait for
    [InlineData("Thunder Fang", LandBlow.Bite)]
    [InlineData("Mach Punch", LandBlow.Punch)]
    public void AMoveStrikesWithItsLimb(string move, object limb) => Assert.Equal((LandBlow)limb, MoveStaging.BlowOf(MoveDatabase.Get(move)!));

    /// <summary>The limb lands as the blow does, and is at rest before and after.</summary>
    [Fact]
    public void TheLimbLandsAtTheBlow()
    {
        foreach (string move in new[] { "Crunch", "Pound", "Slash", "Peck", "Slam" })
        {
            var (actor, _, _) = Ground();
            actor.Begin(Shown(move), 0f, 1.2f, 1.2f);
            var act = actor.Staged(0f)!;
            Assert.Equal(0f, actor.Of(BattleSide.Player, act.Start + 0.1f).Blow);
            Assert.InRange(actor.Of(BattleSide.Player, act.Blow).Blow, 0.49f, 0.51f);
            Assert.InRange(actor.Of(BattleSide.Player, act.Blow - 0.1f).Blow, 0.2f, 0.49f);
            Assert.Equal(0f, actor.Of(BattleSide.Player, act.Home - 0.1f).Blow);
        }
    }

    /// <summary>A Fury Attack that lands four times is four blows, the arms by turns, its foe jolted by each and thrown by the last.</summary>
    [Fact]
    public void SeveralBlowsAreEachStruck()
    {
        var (actor, _, frame) = Ground();
        float lead = actor.Begin(Shown("Fury Attack"), 0f, 1.2f, 1.2f, blows: 4);
        var act = actor.Staged(0f)!;
        Assert.Equal(4, act.Blows);
        Assert.Equal(lead + BattleAnimator.ImpactTime, act.Blow, 3);
        Assert.Equal(act.Blow + 3 * act.Between, act.LastBlow, 3);
        float? last = null;
        for (int k = 0; k < 4; k++)
        {
            var body = actor.Of(BattleSide.Player, act.Blow + k * act.Between);
            Assert.InRange(body.Blow, 0.48f, 0.52f);
            Assert.NotEqual(last, body.BlowSide);
            last = body.BlowSide;
        }
        float Off(float t) => Vector3.Distance(actor.Of(BattleSide.Enemy, t).Feet, frame.Feet(BattleSide.Enemy));
        Assert.True(Off(act.Blow + act.Between * 0.5f) > 0.05f);
        Assert.True(Off(act.LastBlow + 0.2f) > Off(act.Blow + act.Between * 0.5f));
        Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Player, 0f, act.Home + 0.1f));
        Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Enemy, 0f, act.Home + 0.1f));
    }

    /// <summary>Every move staged, struck once and five times: nobody jumps, everybody is home.</summary>
    [Fact]
    public void WhateverIsStagedComesHome()
    {
        var wrong = new List<string>();
        foreach (string move in Staged)
            foreach (int blows in new[] { 1, 5 })
            {
                var (actor, _, frame) = Ground(slope: 0.2f);
                actor.Begin(Shown(move), 1f, 1.2f, 1.2f, blows: blows);
                foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
                {
                    if (LandChecks.GoesSmoothly(actor, side, 1f, 6f) is { } jump) wrong.Add($"{move}: {jump}");
                    var rest = actor.Of(side, 7f);
                    if (rest.Feet != frame.Feet(side) || rest.Acting || rest.Blow != 0f || rest.Spin != 0f) wrong.Add($"{move}: {side} never came home");
                }
            }
        Assert.True(wrong.Count == 0, string.Join("\n", wrong.Take(30)));
    }

    /// <summary>What reaches over the land is on the foe as the blow lands, and drawn in again; its user never leaves its place.</summary>
    [Fact]
    public void ALashReachesItsFoeAndComesBack()
    {
        foreach (string move in Staged.Where(m => MoveStaging.StageOf(m)!.Way == ActWay.Lash))
        {
            var (actor, _, frame) = Ground();
            var places = new FxPlaces();
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) places.Set(side, 0, frame.Feet(side), 1.2f);
            actor.Begin(Shown(move), 0f, 1.2f, 1.2f);
            var act = actor.Staged(0f)!;
            FxList At(float t)
            {
                var fx = new FxList();
                LandBlows.Lashes(act, t, places, BattleActor.Across(act.Side), fx);
                return fx;
            }
            Assert.Equal(0, At(act.Start + 0.05f).Count);
            Assert.Contains(At(act.Blow).Ribbons, r => Vector3.Distance(r.Points[^1], places.Body(BattleSide.Enemy, 0)) < 0.35f);
            Assert.Equal(0, At(act.Home + 0.1f).Count);
            for (float t = 0f; t < act.Home; t += 0.05f) Assert.True(Vector3.Distance(actor.Of(BattleSide.Player, t).Feet, frame.Feet(BattleSide.Player)) < 0.6f, move);
        }
    }

    /// <summary>Blades of rock are up as the blow lands and down again before anybody else has a turn.</summary>
    [Fact]
    public void BladesOfRockStandForAMoment()
    {
        var (actor, touch, _) = Ground();
        actor.Begin(Shown("Stone Edge"), 0f, 1.2f, 1.2f);
        var act = actor.Staged(0f)!;
        int Standing(float t)
        {
            var things = new List<LandSolid>();
            touch.Emit(t, new FxList(), new List<LyingQuad>(), things);
            return things.Count(s => s.Shape == 8);
        }
        Assert.Equal(0, Standing(act.Start + 0.1f));
        Assert.Equal(9, Standing(act.Blow + 0.5f));
        Assert.Equal(0, Standing(act.Blow + 0.5f + LandTouch.BladesStand + 1.2f));
    }

    /// <summary>A pose is on the spot, waits for nothing and ends as it began.</summary>
    [Fact]
    public void APoseKeepsNobodyWaiting()
    {
        foreach (string move in Staged.Where(m => MoveDatabase.Get(m)!.Category == MoveCategory.Status))
        {
            var (actor, _, frame) = Ground();
            Assert.Equal(0f, actor.Begin(Shown(move), 0f, 1.2f, 1.2f));
            for (float t = 0f; t < 1.2f; t += 0.02f) Assert.True(Vector3.Distance(actor.Of(BattleSide.Player, t).Feet, frame.Feet(BattleSide.Player)) < 0.8f, move);
        }
    }

    // ------------------------------------------------------------------ the clip

    private static PokeBoneInfo[] Bones(params (PokeRole Role, int Side, bool Front)[] more) =>
        new[] { new PokeBoneInfo(PokeRole.Root, 0, 0, false), new PokeBoneInfo(PokeRole.Body, 0, 0, false), new PokeBoneInfo(PokeRole.Head, 0, 0, false) }
            .Concat(more.Select((b, i) => new PokeBoneInfo(b.Role, b.Side, i * 0.3f, b.Front))).ToArray();

    [Fact]
    public void WhoeverHasNoSuchLimbStrikesWithWhatItHas()
    {
        var biped = Bones((PokeRole.Arm, -1, false), (PokeRole.Arm, 1, false), (PokeRole.Leg, -1, false), (PokeRole.Leg, 1, false));
        var four = Bones((PokeRole.Leg, -1, true), (PokeRole.Leg, 1, true), (PokeRole.Leg, -1, false), (PokeRole.Leg, 1, false));
        var bird = Bones((PokeRole.Wing, -1, false), (PokeRole.Wing, 1, false), (PokeRole.Leg, -1, false), (PokeRole.Leg, 1, false));
        var serpent = Bones((PokeRole.Segment, 0, false), (PokeRole.Segment, 0, false));
        Assert.Equal(LandBlow.Punch, PokemonAnimation.LimbOf(LandBlow.Punch, biped, BodyPlan.Biped));
        Assert.Equal(LandBlow.Punch, PokemonAnimation.LimbOf(LandBlow.Punch, four, BodyPlan.Quadruped));
        Assert.Equal(LandBlow.Wing, PokemonAnimation.LimbOf(LandBlow.Punch, bird, BodyPlan.Bird));
        Assert.Equal(LandBlow.Ram, PokemonAnimation.LimbOf(LandBlow.Kick, serpent, BodyPlan.Serpent));
        Assert.Equal(LandBlow.Hold, PokemonAnimation.LimbOf(LandBlow.Hold, serpent, BodyPlan.Serpent));
        Assert.Equal(LandBlow.Bite, PokemonAnimation.LimbOf(LandBlow.Bite, serpent, BodyPlan.Serpent));
    }

    [Fact]
    public void EveryLimbMovesEveryBodyAndEndsAtRest()
    {
        var plans = new[]
        {
            (BodyPlan.Biped, Bones((PokeRole.Arm, -1, false), (PokeRole.Arm, 1, false), (PokeRole.Leg, -1, false), (PokeRole.Leg, 1, false), (PokeRole.Tail, 0, false))),
            (BodyPlan.Quadruped, Bones((PokeRole.Leg, -1, true), (PokeRole.Leg, 1, true), (PokeRole.Leg, -1, false), (PokeRole.Leg, 1, false), (PokeRole.Tail, 0, false))),
            (BodyPlan.Bird, Bones((PokeRole.Wing, -1, false), (PokeRole.Wing, 1, false))),
            (BodyPlan.Serpent, Bones((PokeRole.Segment, 0, false), (PokeRole.Segment, 0, false))),
            (BodyPlan.Floating, Bones())
        };
        foreach (var (plan, bones) in plans)
            foreach (LandBlow limb in Enum.GetValues<LandBlow>())
            {
                float Most(float at)
                {
                    var pose = new SkeletonPose(bones.Length);
                    PokemonAnimation.LandClips(bones, plan, false, 1f, PokemonAnimation.BlowPose(limb, at), pose);
                    return pose.Rotation.Max(r => MathF.Acos(Math.Clamp(MathF.Abs(r.W), 0f, 1f)) * 2f);
                }
                Assert.True(Most(0.5f) > 0.08f, $"{plan} does nothing with its {limb}");
                Assert.True(Most(0f) < 0.001f && Most(0.999f) < 0.02f, $"{plan} is not at rest after its {limb}");
            }
    }
}

/// <summary>Plan 50 · IP5: a line whose move lands several times lets each of its hits fall in its turn, on the land alone.</summary>
public class SeveralBlowsLandInTurnTests
{
    private static List<int> HpAsShown(Func<IReadOnlyList<BattleEvent>, MoveLeadTime>? lead, out int blows)
    {
        // Double Kick strikes twice whatever the dice say
        var b = Scenario.Battle(Scenario.Mon("Lucario", 30, "Double Kick"), Scenario.Mon("Snorlax", 40, "Splash"), Scenario.Steady());
        b.MoveLead = lead;
        for (int i = 0; i < 4000 && b.HUD.MenuState != BattleMenuState.Main; i++)
        {
            b.Update(1 / 60f);
            if (i % 20 == 19 && b.IsWaitingForConfirm) b.ConfirmMessage();
        }
        b.SelectMainMenuOption(0);
        b.SelectMove(0);
        var seen = new List<int> { b.EnemyPokemon.CurrentHP };
        blows = 0;
        for (int i = 0; i < 600; i++)
        {
            b.Update(1 / 60f);
            if (b.EnemyPokemon.CurrentHP != seen[^1]) seen.Add(b.EnemyPokemon.CurrentHP);
            blows = Math.Max(blows, b.BlowsLanding);
        }
        return seen;
    }

    [Fact]
    public void EachBlowTakesItsOwnShare()
    {
        var together = HpAsShown(null, out _);
        var apart = HpAsShown(_ => new MoveLeadTime(0.5f, 0.26f), out int blows);
        Assert.Equal(2, blows);
        Assert.Equal(2, together.Count);
        Assert.Equal(3, apart.Count);
        // And they come to the same
        Assert.Equal(together[^1], apart[^1]);
    }
}
