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
/// Plan 50 · IP10: the sixth and last batch of moves on the land, with every Z-Move, Max Move and G-Max Move, and what it
/// brought: weapons, volleys, blades out of the ground, balls as large as somebody, columns, dragons, a foe battered in the
/// air. GPU-free. What holds for every batch's rows is <see cref="MoveStagesTests"/>'.
/// </summary>
public class MoveStagesBatch6Tests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame, FxPlaces Places, BodyAct Act) Played(string move, bool missed = false, int blows = 1, LandGround on = LandGround.Grass, float own = 1.2f)
    {
        var frame = new BattleFrame(new Vector3(0, 0, -4), new Vector3(0, 0, 4), (_, _) => 0f);
        var touch = new LandTouch(frame, (_, _) => on);
        var actor = new BattleActor(frame, touch);
        actor.Measure(BattleSide.Player, ActorSize.Typical(own));
        actor.Measure(BattleSide.Enemy, ActorSize.Typical(1.2f));
        var places = new FxPlaces();
        places.Set(BattleSide.Player, 0, frame.Feet(BattleSide.Player), own);
        places.Set(BattleSide.Enemy, 0, frame.Feet(BattleSide.Enemy), 1.2f);
        var data = MoveDatabase.Get(move)!;
        actor.Begin(new MoveShown(move, data.Type, data.Category, Mine, data.Target is MoveTarget.User or MoveTarget.UserSide ? Mine : Theirs, missed, false, false, false), 0f, own, 1.2f, blows: blows);
        return (actor, touch, frame, places, actor.LastBegun!);
    }

    private static List<LandSolid> Solids((BattleActor Actor, LandTouch Touch, BattleFrame Frame, FxPlaces Places, BodyAct Act) p, float time)
    {
        var things = new List<LandSolid>();
        if (p.Actor.ActOf(BattleSide.Player, time) is { } act) LandWonders.Solids(act, time, p.Actor.Of(BattleSide.Player, time), p.Actor.SizeOf(BattleSide.Player), p.Places, p.Frame, things);
        return things;
    }

    private static IEnumerable<string> Mine10 => MoveStaging.MovesOf("IP10");

    /// <summary>With this batch every move of the game has a stage of its own: 173 that were left, and the Z, Max and G-Max Moves.</summary>
    [Fact]
    public void EveryMoveOfTheGameIsStaged()
    {
        Assert.Empty(MoveDatabase.GetAll().Where(m => MoveStaging.StageOf(m.Name) == null).Select(m => m.Name));
        var moves = Mine10.Select(m => MoveDatabase.Get(m)!).ToList();
        Assert.Equal(173, moves.Count(m => m.Kind == MoveKind.Standard));
        Assert.Equal(MoveDatabase.GetAll().Count(m => m.Kind != MoveKind.Standard), moves.Count(m => m.Kind != MoveKind.Standard));
        Assert.Equal(MoveDatabase.Get("Origin Pulse")!.Id, moves.Where(m => m.Kind == MoveKind.Standard).Min(m => m.Id));
    }

    /// <summary>Whoever uses a Max Move is a giant: nothing of one sends its user anywhere.</summary>
    [Fact]
    public void AGiantStaysWhereItStands()
    {
        foreach (var move in MoveDatabase.GetAll().Where(m => m.Kind is MoveKind.MaxMove or MoveKind.GMaxMove && m.Category != MoveCategory.Status))
        {
            Assert.True(MoveStaging.WayOf(move, false) is ActWay.Throw or ActWay.Call or ActWay.Shoot or ActWay.Lash, move.Name);
            Assert.False(MoveStaging.StageOf(move.Name)!.Wreathed, move.Name);
        }
    }

    /// <summary>A Z-Move goes the way its batch has it, whatever the category of the move it was made of.</summary>
    [Fact]
    public void AZMoveGoesItsOwnWay()
    {
        Assert.Equal(ActWay.Strike, MoveStaging.WayOf(MoveDatabase.Get("Breakneck Blitz")!, false));
        Assert.Equal(ActWay.Leap, MoveStaging.WayOf(MoveDatabase.Get("Catastropika")!, false));
        Assert.Equal(ActWay.Burrow, MoveStaging.WayOf(MoveDatabase.Get("Tectonic Rage")!, false));
        Assert.Equal(ActWay.Self, MoveStaging.WayOf(MoveDatabase.Get("Extreme Evoboost")!, true));
    }

    /// <summary>A weapon is in its user's hands from its first step to after its blow, over its head before it and down as it lands.</summary>
    [Fact]
    public void AWeaponComesDownWithTheBlow()
    {
        foreach (string move in Mine10.Where(m => MoveStaging.StageOf(m)!.Wields > 0))
        {
            var p = Played(move);
            var run = Assert.Single(Solids(p, p.Act.Start + 0.4f));
            var lands = Assert.Single(Solids(p, p.Act.Blow));
            Assert.Equal(MoveStaging.StageOf(move)!.Wields, lands.Shape);
            Assert.True(MathF.Cos(run.Tumble) > 0.3f && MathF.Cos(lands.Tumble) < 0f, move);
            Assert.Empty(Solids(p, p.Act.LastBlow + 0.7f));
        }
    }

    /// <summary>What flies leaves the hand, is at its foe as its blow lands, one to each blow where the rules have several.</summary>
    [Fact]
    public void AVolleyStrikesAsTheBlowLands()
    {
        foreach (string move in Mine10.Where(m => MoveStaging.StageOf(m)!.Flies != null))
        {
            var what = MoveStaging.StageOf(move)!.Flies!;
            var p = Played(move, blows: what.Count == 0 ? 2 : 1);
            // (on the land, where the things that fly are: a place is the stage's own)
            var foe = p.Frame.World(p.Places.Body(BattleSide.Enemy, 0));
            float off = Solids(p, p.Act.Blow - 0.01f).Min(s => Vector3.Distance(s.At, foe));
            Assert.True(off < 1.5f, $"{move}: {off} m off its foe as its blow lands; {string.Join("; ", Solids(p, p.Act.Blow - 0.01f).Take(3))} foe {foe}");
            Assert.True(Solids(p, p.Act.Blow - 0.3f).All(s => Vector3.Distance(s.At, foe) > 2f), move);
            if (what.Count == 0) Assert.Equal(2, new[] { p.Act.Blow - 0.1f }.SelectMany(t => Solids(p, t)).Count());
            // (each of a counted volley strikes 0.035 s after the one before it, and is gone by its own strike: Barb Barrage has nine)
            Assert.Empty(Solids(p, p.Act.LastBlow + 0.035f * Math.Max(0, what.Count - 1) + 0.7f));
        }
    }

    /// <summary>Blades come up one after another from the user to the foe, stand about it as the blow lands and are gone before their user is home.</summary>
    [Fact]
    public void BladesComeUpOnTheWayToTheFoe()
    {
        foreach (string move in Mine10.Where(m => MoveStaging.StageOf(m)!.Ranks != null))
        {
            var p = Played(move);
            int shape = MoveStaging.StageOf(move)!.Ranks!.Value;
            int At(float t) => Solids(p, t).Count(s => s.Shape == shape);
            Assert.Equal(0, At(p.Act.Start + 0.1f));
            Assert.InRange(At((p.Act.Start + p.Act.Blow) * 0.5f), 1, LandWonders.OnTheWay);
            Assert.Equal(LandWonders.MostBlades, At(p.Act.Blow + 0.25f));
            Assert.Equal(0, At(p.Act.Home - 0.01f));
        }
    }

    /// <summary>A foe that is battered goes up and to both sides, lands where it stood and never jumps; one that is missed stays.</summary>
    [Fact]
    public void ABatteredFoeComesDownWhereItStood()
    {
        foreach (string move in Mine10.Where(m => MoveStaging.StageOf(m)!.Batters > 0f))
        {
            var p = Played(move);
            var home = p.Frame.Feet(BattleSide.Enemy);
            var way = Enumerable.Range(0, 95).Select(i => p.Actor.Of(BattleSide.Enemy, p.Act.Blow + i * 0.01f).Feet - home).ToList();
            var across = BattleActor.Across(BattleSide.Player);
            Assert.True(way.Max(v => v.Y) > 0.5f && way.Max(v => Vector3.Dot(v, across)) > 0.3f && way.Min(v => Vector3.Dot(v, across)) < -0.3f, move);
            Assert.Equal(home, p.Actor.Of(BattleSide.Enemy, p.Act.LastBlow + BattleActor.GiveWay + 0.1f).Feet);
            Assert.Null(LandChecks.GoesSmoothly(p.Actor, BattleSide.Enemy, 0f, p.Act.Home + 0.6f));
            p = Played(move, missed: true);
            Assert.Equal(home, p.Actor.Of(BattleSide.Enemy, p.Act.Blow + 0.4f).Feet);
        }
    }

    /// <summary>Everything the batch draws over the land is finite, over the ground, under its cap, and gone when its user is home.</summary>
    [Fact]
    public void WhatIsDrawnKeepsItsBounds()
    {
        foreach (string move in Mine10.Where(m => MoveDatabase.Get(m)!.Category != MoveCategory.Status))
            foreach (float own in new[] { 1.2f, 5f })
            {
                var p = Played(move, own: own);
                for (float t = p.Act.Start; t < p.Act.Home + 0.2f; t += 0.05f)
                {
                    var fx = new FxList();
                    LandWonders.Emit(p.Act, t, p.Places, fx);
                    Assert.True(fx.Count <= 240, $"{move}: {fx.Count} at {t:0.00}");
                    Assert.All(fx.Quads, q => Assert.True(float.IsFinite(q.Center.X + q.Center.Y + q.Center.Z + q.Size) && q.Center.Y > BattleFrame.Floor - q.Size - 0.3f, $"{move}: a {q.Shape} at {q.Center}"));
                    foreach (var s in Solids(p, t))
                    {
                        Assert.InRange(s.Shape, 0, LandSolids.Shapes - 1);
                        Assert.True(float.IsFinite(s.At.X + s.At.Y + s.At.Z + s.Size + s.Turn + s.Tumble), move);
                    }
                }
                var left = new FxList();
                LandWonders.Emit(p.Act, p.Act.Home + 0.05f, p.Places, left);
                Assert.Equal(0, left.Count);
            }
    }
}
