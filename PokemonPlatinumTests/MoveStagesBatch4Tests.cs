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
/// Plan 50 · IP8: the fourth batch of moves on the land and what it brought: lances, what is drained, what pours down,
/// roots, a low cloud, a vent under the foe, a rift, cracks, stones that burn, a higher leap and two poses. GPU-free. What
/// holds for every batch's rows is <see cref="MoveStagesTests"/>'.
/// </summary>
public class MoveStagesBatch4Tests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame, BodyAct Act, FxPlaces Places) Played(string move, bool missed = false, int blows = 1)
    {
        var frame = new BattleFrame(new Vector3(0, 0, -4), new Vector3(0, 0, 4), (_, _) => 0f);
        var touch = new LandTouch(frame, (_, _) => LandGround.Grass);
        var actor = new BattleActor(frame, touch);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) actor.Measure(side, ActorSize.Typical(1.2f));
        var data = MoveDatabase.Get(move)!;
        actor.Begin(new MoveShown(move, data.Type, data.Category, Mine, data.Target is MoveTarget.User or MoveTarget.UserSide ? Mine : Theirs, missed, false, false, false), 0f, 1.2f, 1.2f, blows: blows);
        var places = new FxPlaces();
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) places.Set(side, 0, frame.Feet(side), 1.2f);
        return (actor, touch, frame, actor.LastBegun!, places);
    }

    private static FxList Drawn(BodyAct act, FxPlaces places, float time)
    {
        var fx = new FxList();
        LandLances.Emit(act, time, places, fx);
        return fx;
    }

    private static List<LandSolid> Solids(LandTouch touch, float time)
    {
        var things = new List<LandSolid>();
        touch.Emit(time, new FxList(), new List<LyingQuad>(), things);
        return things;
    }

    private static int Marks(LandTouch touch, float time, float from = 0f)
    {
        var lying = new List<LyingQuad>();
        touch.Emit(time, new FxList(), lying, new List<LandSolid>());
        return lying.Count;
    }

    [Fact]
    public void TheFourthBatchIsTheRestOfTheMovesTheRegionsMeet()
    {
        var moves = MoveStaging.MovesOf("IP8").ToList();
        Assert.Equal(129, moves.Count);
        Assert.Empty(moves.Where(m => MoveDatabase.Get(m) is not { Kind: MoveKind.Standard }));
    }

    public static TheoryData<string> Lances => new() { "Arc Lance", "Venom Lance", "Pyre Lance", "Magnet Lance", "Crystal Lance", "Permafrost Lance", "Sap Lance" };

    /// <summary>A lance is in its user's hand, in its foe as the blow lands, never jumps on the way, and is gone soon after.</summary>
    [Theory]
    [MemberData(nameof(Lances))]
    public void ALanceIsInItsFoeAsTheBlowLands(string move)
    {
        var (_, _, frame, act, places) = Played(move);
        Assert.Null(LandLances.LanceAt(act, act.Start, places));
        var held = LandLances.LanceAt(act, act.Start + LandLances.Leaves - 0.01f, places)!.Value;
        Assert.True(Vector3.Distance(held.Tip, places.Body(BattleSide.Player, 0)) < 2.5f);
        var there = LandLances.LanceAt(act, act.Blow, places)!.Value;
        Assert.True(Vector3.Distance(there.Tip, places.Body(BattleSide.Enemy, 0)) < 0.8f, $"{Vector3.Distance(there.Tip, places.Body(BattleSide.Enemy, 0)):0.00}");
        Vector3? last = null;
        for (float t = act.Start + 0.11f; t < act.Blow + 0.4f; t += 1f / 120f)
        {
            var at = LandLances.LanceAt(act, t, places)!.Value;
            Assert.InRange(at.Way.Length(), 0.99f, 1.01f);
            if (last is { } before) Assert.True(Vector3.Distance(before, at.Tip) < 0.6f, $"{move} jumps at {t:0.00}");
            last = at.Tip;
        }
        Assert.Null(LandLances.LanceAt(act, act.Blow + 1f, places));
        // One of stone, ice or horn is a solid, one of light a ribbon
        var things = new List<LandSolid>();
        LandLances.Solid(act, act.Blow, places, frame, things);
        Assert.Equal(LandLances.SolidOf(act.Type) >= 0 ? 1 : 0, things.Count);
        Assert.Equal(LandLances.SolidOf(act.Type) >= 0, Drawn(act, places, act.Blow).Ribbons.Count == 0);
    }

    /// <summary>A lance that misses goes by its foe.</summary>
    [Fact]
    public void ALanceThatMissesGoesBy()
    {
        var (_, _, _, act, places) = Played("Pyre Lance", missed: true);
        Assert.True(Vector3.Distance(LandLances.LanceAt(act, act.Blow, places)!.Value.Tip, places.Body(BattleSide.Enemy, 0)) > 1.2f);
    }

    /// <summary>Whatever the batch draws of its own is a pure function of the moment, finite, under its cap, and over with its act.</summary>
    [Fact]
    public void WhatItDrawsIsHeld()
    {
        foreach (string move in MoveStaging.MovesOf("IP8"))
        {
            var (_, _, _, act, places) = Played(move);
            if (act == null) continue;
            for (float t = act.Start; t < act.Home + 0.5f; t += 0.05f)
            {
                var (one, two) = (Drawn(act, places, t), Drawn(act, places, t));
                Assert.Equal(one.Count, two.Count);
                Assert.True(one.Count <= 90, $"{move} draws {one.Count}");
                Assert.All(one.Quads, q => Assert.True(float.IsFinite(q.Center.X + q.Center.Y + q.Center.Z + q.Size), move));
                Assert.All(one.Ribbons, r => Assert.All(r.Points, p => Assert.True(float.IsFinite(p.X + p.Y + p.Z), move)));
            }
            Assert.Equal(0, Drawn(act, places, act.Blow + 1.3f).Count);
        }
    }

    /// <summary>What is drained leaves the foe after the blow, never before it, and nothing is drained by a move that missed.</summary>
    [Fact]
    public void WhatIsDrainedGoesHome()
    {
        var (_, _, _, act, places) = Played("Soul Siphon");
        Assert.Equal(0, Drawn(act, places, act.Blow).Count);
        float Near(float t) => Drawn(act, places, t).Quads.Average(q => Vector3.Distance(q.Center, places.Body(BattleSide.Player, 0)));
        Assert.True(Near(act.Blow + 0.2f) > Near(act.Blow + 0.7f) + 2f);
        (_, _, _, act, places) = Played("Soul Siphon", missed: true);
        Assert.Equal(0, Drawn(act, places, act.Blow + 0.3f).Count);
    }

    /// <summary>Roots come out of the ground round the foe.</summary>
    [Fact]
    public void RootsCloseOverTheFoe()
    {
        var (_, _, _, act, places) = Played("Root Snare");
        var there = Drawn(act, places, act.Blow + 0.2f);
        Assert.Equal(21, there.Ribbons.Count);
        var foe = places.Feet(BattleSide.Enemy, 0);
        Assert.All(there.Ribbons, r => Assert.True(MathF.Abs(r.Points[0].Y - foe.Y) < 0.15f && r.Points.All(p => Vector2.Distance(new(p.X, p.Z), new(foe.X, foe.Z)) < 1.2f)));
        Assert.Equal(0, Drawn(act, places, act.Start + 0.05f).Count);
    }

    /// <summary>One boulder comes down for Boulder Crush, seven burning ones for Skyfall Stone, and one is hurled by Rock Wrecker.</summary>
    [Fact]
    public void StonesAreCounted()
    {
        int Of(string move, out LandTouch touch, out BodyAct act)
        {
            (_, touch, _, act, _) = Played(move);
            return Solids(touch, act.Blow + 0.6f).Count(s => s.Size > 0.35f);
        }
        foreach (string one in new[] { "Boulder Crush", "Rock Wrecker" })
        {
            // Whole until it strikes, in pieces afterwards
            Of(one, out var land, out var thrown);
            Assert.True(Assert.Single(Solids(land, thrown.Blow - 0.15f)).Size > 1f, one);
            Assert.Equal(7, Solids(land, thrown.Blow + 0.8f).Count(s => s.Shape < 3));
            Assert.DoesNotContain(Solids(land, thrown.Blow + 0.8f), s => s.Shape == LandSolids.Boulder);
        }
        Assert.Equal(7, Of("Skyfall Stone", out var touch, out var act));
        Assert.All(Solids(touch, act.Blow + 0.6f), s => Assert.Equal(LandSolids.Meteor, s.Shape));
        var (_, rivets, _, punched, _) = Played("Rivet Shot", blows: 2);
        Assert.Equal(2, Solids(rivets, punched.LastBlow + 0.01f).Count(s => s.Shape == LandSolids.Rivet));
        foreach (int shape in new[] { LandSolids.Crystal, LandSolids.Frost, LandSolids.Spine, LandSolids.Rivet, LandSolids.Meteor, LandSolids.Boulder }) Assert.InRange(shape, 0, LandSolids.Shapes - 1);
    }

    /// <summary>A rift opens from the one to the other before the blow; a heavy blow cracks the ground under its foe as it lands, and not where it missed.</summary>
    [Fact]
    public void TheGroundOpens()
    {
        var (_, touch, _, act, _) = Played("Fault Line");
        int early = Marks(touch, act.Start + 0.3f);
        Assert.True(Marks(touch, act.Blow - 0.01f) > early + 5);
        var cracked = Played("Mountain Breaker");
        var missed = Played("Mountain Breaker", missed: true);
        Assert.True(Marks(cracked.Touch, cracked.Act.Blow + 0.2f) >= Marks(missed.Touch, missed.Act.Blow + 0.2f) + 5);
    }

    /// <summary>Zenith Plunge goes higher than any other leap, and is on its foe as the blow lands all the same.</summary>
    [Fact]
    public void ThePlungeComesFromHigher()
    {
        float High(string move)
        {
            var (actor, _, frame, act, _) = Played(move);
            Assert.Null(LandChecks.Arrives(actor, act));
            Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Player, 0f, act.Home + 0.1f));
            return Enumerable.Range(0, 60).Max(i => actor.Of(BattleSide.Player, act.Start + (act.Blow - act.Start) * i / 60f).Feet.Y - frame.Feet(BattleSide.Player).Y);
        }
        Assert.True(High("Zenith Plunge") > High("Serpent Crash") + 2.5f);
    }

    /// <summary>One that rises is off the ground in the middle of its pose, one that plants itself isn't, and both are at rest before and after.</summary>
    [Fact]
    public void TheTwoPosesComeToRest()
    {
        foreach (var (move, rises) in new[] { ("Cosmic Power", true), ("Updraft", true), ("Monolith Pose", false), ("Shore Up", false) })
        {
            var (actor, _, frame, act, _) = Played(move);
            var home = frame.Feet(BattleSide.Player);
            Assert.Equal(rises, actor.Of(BattleSide.Player, act.Start + 0.6f).Feet.Y > home.Y + 0.4f);
            Assert.Equal(home, actor.Of(BattleSide.Player, act.Home + 0.01f).Feet);
            Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Player, 0f, act.Home + 0.1f));
        }
    }

    /// <summary>A low cloud starts at its user and lies about the foe at the end.</summary>
    [Fact]
    public void AVeilRollsUpToTheFoe()
    {
        var (_, _, _, act, places) = Played("Dust Veil");
        float Far(float t) => Drawn(act, places, t).Quads.Average(q => Vector3.Distance(q.Center, places.Feet(BattleSide.Player, 0)));
        Assert.True(Far(act.Start + 0.9f) > Far(act.Start + 0.3f) + 2f);
    }
}
