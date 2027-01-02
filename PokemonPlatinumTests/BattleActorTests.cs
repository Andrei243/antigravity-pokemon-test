using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using Raylib_cs;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP4: the bodies of a battle on the land (<see cref="BattleActor"/>), how each move is staged
/// (<see cref="MoveStaging"/>), what the land does back (<see cref="LandTouch"/>) and the clips a body moves by. GPU-free.
/// </summary>
public class BattleActorTests
{
    private static readonly Place Mine = new(BattleSide.Player, 0), Theirs = new(BattleSide.Enemy, 0);

    /// <summary>A line of a length on ground of a kind, sloping so much to the metre.</summary>
    private static (BattleActor Actor, LandTouch Touch, BattleFrame Frame) Ground(float length = 8f, float slope = 0f, LandGround on = LandGround.Grass, ActorSize? own = null, ActorSize? foe = null)
    {
        float Land(float x, float z) => z * slope;
        var frame = new BattleFrame(new Vector3(0, Land(0, -length / 2), -length / 2), new Vector3(0, Land(0, length / 2), length / 2), Land);
        var touch = new LandTouch(frame, (_, _) => on, new[] { new Vector3(3f, 3f, length / 2) });
        var actor = new BattleActor(frame, touch);
        actor.Measure(BattleSide.Player, own ?? ActorSize.Typical(1f));
        actor.Measure(BattleSide.Enemy, foe ?? ActorSize.Typical(1.2f));
        return (actor, touch, frame);
    }

    private static MoveShown Shown(string move, bool missed = false, bool blocked = false, bool foes = false)
    {
        var data = MoveDatabase.Get(move)!;
        var from = foes ? Theirs : Mine;
        return new MoveShown(move, data.Type, data.Category, from, data.Target is MoveTarget.User or MoveTarget.UserSide ? from : foes ? Mine : Theirs, missed, blocked, false, false);
    }

    [Theory]
    [InlineData("Tackle", ActWay.Strike)]
    [InlineData("Quick Attack", ActWay.Strike)]
    [InlineData("Body Slam", ActWay.Leap)]
    [InlineData("Fly", ActWay.Leap)]
    [InlineData("Dig", ActWay.Burrow)]
    [InlineData("Phantom Force", ActWay.Burrow)]
    [InlineData("Flamethrower", ActWay.Shoot)]
    [InlineData("Hyper Beam", ActWay.Shoot)]
    [InlineData("Rock Slide", ActWay.Throw)]
    [InlineData("Seed Bomb", ActWay.Throw)]
    [InlineData("Surf", ActWay.Call)]
    [InlineData("Earthquake", ActWay.Call)]
    [InlineData("Blizzard", ActWay.Call)]
    [InlineData("Swords Dance", ActWay.Self)]
    [InlineData("Growl", ActWay.Self)]
    public void AMoveIsPlayedItsOwnWay(string move, object way)
    {
        var data = MoveDatabase.Get(move)!;
        Assert.Equal((ActWay)way, MoveStaging.WayOf(data, data.Target == MoveTarget.User));
    }

    [Fact]
    public void EveryNameInTheTablesIsAMoveOfTheGame()
    {
        var names = MoveStaging.Named.Keys.Concat(MoveStaging.Calls.Keys).Concat(MoveStaging.Throws.Keys);
        Assert.Empty(names.Where(n => MoveDatabase.Get(n) == null).Distinct());
    }

    [Fact]
    public void EveryContactMoveGoesToItsFoeUnlessTheTableSaysWhyNot()
    {
        var stand = MoveDatabase.GetAll().Where(m => m.Kind == MoveKind.Standard && m.Category != MoveCategory.Status && m.Flags.HasFlag(MoveFlags.Contact))
            .Where(m => MoveStaging.WayOf(m, false) is not (ActWay.Strike or ActWay.Leap or ActWay.Burrow)).Select(m => m.Name);
        Assert.Empty(stand.Where(n => !MoveStaging.Named.ContainsKey(n) && MoveStaging.StageOf(n)?.Way == null));
    }

    /// <summary>The lead is the blow's moment less the effect's own, whatever the ground, and never a long wait.</summary>
    [Fact]
    public void TheLineWaitsForTheBlowAndNoLonger()
    {
        foreach (var move in MoveDatabase.GetAll().Where(m => m.Kind == MoveKind.Standard))
            foreach (float length in new[] { 6f, 9f, 13f })
                foreach (var (own, foe) in new[] { (0.6f, 0.6f), (0.6f, 5f), (5f, 0.6f), (1.5f, 1.5f) })
                {
                    var way = MoveStaging.WayOf(move, move.Target == MoveTarget.User);
                    float lead = MoveStaging.LeadOf(way, move.Name, length, own, foe);
                    // (whoever is seized and thrown down lands later by the throw: Seismic Toss by 1.05 s, the style guide's)
                    Assert.True(lead >= 0f && lead <= 1.3f + (MoveStaging.StageOf(move.Name)?.Toss ?? 0f), $"{move.Name}: {lead} over {length} m ({way})");
                    if (way == ActWay.Self) Assert.Equal(0f, lead);
                    else if (way == ActWay.Strike && length > 8f) Assert.True(lead > 0.05f, $"{move.Name}: {lead}");
                }
    }

    /// <summary>The wait may not hang on what only a window knows: how wide a model is changes nothing of it.</summary>
    [Fact]
    public void HowABodyIsBuiltChangesNothingOfTheWait()
    {
        foreach (string move in new[] { "Tackle", "Body Slam", "Dig", "Flamethrower", "Rock Slide", "Surf", "Earthquake" })
        {
            var narrow = Ground(own: new ActorSize(1f, 0.2f, 0.3f)).Actor.Begin(Shown(move), 5f, 1f, 1.2f);
            var wide = Ground(own: new ActorSize(1f, 0.6f, 1.5f, BodyPlan.Serpent), foe: new ActorSize(1.2f, 0.7f, 1.4f, BodyPlan.Bird, true)).Actor.Begin(Shown(move), 5f, 1f, 1.2f);
            Assert.Equal(narrow, wide);
        }
    }

    /// <summary>Every move there is, on a level and on a slope, by both sides: there as it lands, no jump, home again at rest.</summary>
    [Theory]
    [InlineData(0f)]
    [InlineData(0.3f)]
    public void EveryMovesBodyArrivesAndComesHome(float slope)
    {
        var wrong = new List<string>();
        foreach (var move in MoveDatabase.GetAll().Where(m => m.Kind == MoveKind.Standard))
            foreach (bool foes in new[] { false, true })
                foreach (bool missed in new[] { false, true })
                {
                    var (actor, _, frame) = Ground(8.5f, slope, own: ActorSize.Typical(1.4f));
                    const float t = 3f;
                    float lead = actor.Begin(Shown(move.Name, missed, foes: foes), t, 1.4f, 1.2f);
                    var side = foes ? BattleSide.Enemy : BattleSide.Player;
                    if (actor.Staged(t) is { } act)
                    {
                        Assert.Equal(act.Blow, t + lead + BattleAnimator.ImpactTime, 3);
                        wrong.AddRange(new[] { LandChecks.Arrives(actor, act), LandChecks.GoesSmoothly(actor, BattleSide.Player, t, act.Home + 0.1f), LandChecks.GoesSmoothly(actor, BattleSide.Enemy, t, act.Home + 0.1f) }.OfType<string>().Select(w => $"{move.Name}: {w}"));
                    }
                    foreach (var s in new[] { BattleSide.Player, BattleSide.Enemy })
                    {
                        var rest = actor.Of(s, t + 6f);
                        if (rest.Feet != frame.Feet(s) || rest.Acting || rest.Hidden || rest.Run != 0f || rest.Pitch != 0f) wrong.Add($"{move.Name}: {s} never came home");
                    }
                }
        Assert.True(wrong.Count == 0, string.Join("\n", wrong.Distinct().Take(30)));
    }

    [Fact]
    public void TheStruckGivesWayAlongTheBlowAndOnlyWhenItIsStruck()
    {
        foreach (var (missed, blocked) in new[] { (false, false), (true, false), (false, true) })
        {
            var (actor, _, frame) = Ground();
            actor.Begin(Shown("Tackle", missed, blocked), 0f, 1f, 1.2f);
            var act = actor.Staged(0f)!;
            var home = frame.Feet(BattleSide.Enemy);
            Assert.Equal(home, actor.Of(BattleSide.Enemy, act.Blow - 0.01f).Feet);
            var pushed = actor.Of(BattleSide.Enemy, act.Blow + 0.25f).Feet - home;
            float along = Vector3.Dot(pushed, BattleActor.Toward(BattleSide.Player));
            if (missed || blocked) Assert.Equal(0f, along);
            else Assert.InRange(along, 0.3f, BattleActor.MostThrown);
        }
        // Behind a doll nobody is touched
        var behind = Ground();
        behind.Actor.Begin(Shown("Tackle"), 0f, 1f, 1.2f, doll: true);
        Assert.Equal(behind.Frame.Feet(BattleSide.Enemy), behind.Actor.Of(BattleSide.Enemy, behind.Actor.Staged(0f)!.Blow + 0.25f).Feet);
    }

    [Fact]
    public void ALargeOneThrowsASmallOneFurther()
    {
        float Thrown(float own, float foe)
        {
            var (actor, _, frame) = Ground(own: ActorSize.Typical(own), foe: ActorSize.Typical(foe));
            actor.Begin(Shown("Tackle"), 0f, own, foe);
            return Vector3.Distance(actor.Of(BattleSide.Enemy, actor.Staged(0f)!.Blow + 0.2f).Feet, frame.Feet(BattleSide.Enemy));
        }
        Assert.True(Thrown(4f, 0.8f) > Thrown(1f, 1f) && Thrown(1f, 1f) > Thrown(0.6f, 4f) * 0.99f);
    }

    [Fact]
    public void ADiggerGoesUnderAndIsSeenAgainUnderItsFoe()
    {
        var (actor, _, frame) = Ground();
        actor.Begin(Shown("Dig"), 0f, 1f, 1.2f);
        var act = actor.Staged(0f)!;
        Assert.False(actor.Of(BattleSide.Player, 0.2f).Hidden);
        Assert.True(actor.Of(BattleSide.Player, act.Blow - 0.2f).Hidden);
        var up = actor.Of(BattleSide.Player, act.Blow + 0.1f);
        Assert.False(up.Hidden);
        Assert.True(Vector3.Distance(up.Feet with { Y = 0 }, frame.Feet(BattleSide.Enemy) with { Y = 0 }) < 2f);
        // On its second turn it is under already, and comes that much sooner
        var (later, _, _) = Ground();
        later.Begin(Shown("Dig"), 0f, 1f, 1.2f, GoneWay.Under);
        Assert.True(later.Of(BattleSide.Player, 0.05f).Hidden);
        Assert.Equal(act.Blow - MoveStaging.Dig, later.Staged(0f)!.Blow, 3);
    }

    [Fact]
    public void TheNextMoveWaitsForABodyThatIsNotHomeYet()
    {
        var (actor, _, _) = Ground();
        float first = actor.Begin(Shown("Tackle"), 0f, 1f, 1.2f);
        var act = actor.Staged(0f)!;
        float now = act.Blow + 0.2f;
        float second = actor.Begin(Shown("Tackle", foes: true), now, 1f, 1.2f);
        Assert.True(second > first, "the foe set off while its attacker was still before it");
        // And the first one's way home is not cut short by it
        Assert.Null(LandChecks.GoesSmoothly(actor, BattleSide.Player, now - 0.1f, now + 3f));
    }

    // ------------------------------------------------------------------ the land

    [Fact]
    public void WhatTheLandDoesGoesByTheGroundAndFades()
    {
        foreach (LandGround on in Enum.GetValues<LandGround>())
            foreach (string move in new[] { "Tackle", "Body Slam", "Dig", "Flamethrower", "Rock Slide", "Icicle Spear", "Surf", "Blizzard", "Earthquake" })
            {
                var (actor, touch, frame) = Ground(8f, 0.2f, on);
                actor.Begin(Shown(move), 0f, 1f, 1.2f);
                var act = actor.Staged(0f)!;
                int most = 0;
                for (float t = 0f; t < act.Home + 0.5f; t += 1f / 30f)
                {
                    var (fx, lying, things) = (new FxList(), new List<LyingQuad>(), new List<LandSolid>());
                    touch.Emit(t, fx, lying, things);
                    most = Math.Max(most, fx.Count);
                    Assert.True(fx.Quads.Count <= LandTouch.MostQuads);
                    Assert.Null(LandChecks.UnderTheGround(frame, fx));
                    foreach (var q in fx.Quads) Assert.True(float.IsFinite(q.Center.X + q.Center.Y + q.Center.Z + q.Size), move);
                }
                Assert.True(most > 0, $"{move} on {on}: the land did nothing");
                // Well after, only what lies there is left; and in the end not that
                var (air, marks, stones) = (new FxList(), new List<LyingQuad>(), new List<LandSolid>());
                touch.Emit(act.Home + 3.5f, air, marks, stones);
                Assert.Null(LandChecks.LeftHanging(frame, air, stones));
                if (on == LandGround.Water) Assert.Empty(stones);
                (air, marks, stones) = (new FxList(), new List<LyingQuad>(), new List<LandSolid>());
                touch.Emit(act.Home + LandTouch.Lasts + 3f, air, marks, stones);
                Assert.True(air.Count + marks.Count + stones.Count == 0, $"{move} on {on}: {marks.Count} marks and {stones.Count} stones are still there");
            }
    }

    [Fact]
    public void TheSameMomentIsTheSamePictureHoweverItIsComeTo()
    {
        List<Vector3> At(float step)
        {
            var (actor, touch, _) = Ground(on: LandGround.Snow);
            actor.Begin(Shown("Rock Slide"), 0f, 1f, 1.2f);
            var (fx, lying, things) = (new FxList(), new List<LyingQuad>(), new List<LandSolid>());
            for (float t = 0f; t < 1.2f; t += step) touch.Emit(t, new FxList(), new List<LyingQuad>(), new List<LandSolid>());
            touch.Emit(1.25f, fx, lying, things);
            return fx.Quads.Select(q => q.Center).Concat(things.Select(t => t.At)).ToList();
        }
        Assert.Equal(At(1f / 120f), At(1f / 24f));
    }

    [Fact]
    public void AWaveIsOverTheFoeAsItsBlowLands()
    {
        var (actor, touch, _) = Ground();
        actor.Begin(Shown("Surf"), 0f, 1f, 1.2f);
        var act = actor.Staged(0f)!;
        Assert.Null(touch.WaveAt(-0.1f));
        Assert.InRange(touch.WaveAt(act.Blow)!.Value.Front, act.Contact - 0.1f, act.Contact + 0.1f);
        Assert.Null(touch.WaveAt(act.Blow + 1.2f));
    }

    // ------------------------------------------------------------------ the clips

    private static readonly (BodyPlan Plan, PokeBoneInfo[] Bones)[] Plans =
    {
        (BodyPlan.Biped, Bones((PokeRole.Arm, -1), (PokeRole.Arm, 1), (PokeRole.Leg, -1), (PokeRole.Leg, 1), (PokeRole.Tail, 0))),
        (BodyPlan.Quadruped, Bones((PokeRole.Leg, -1), (PokeRole.Leg, 1), (PokeRole.Leg, -2), (PokeRole.Leg, 2), (PokeRole.Tail, 0), (PokeRole.Ear, 1))),
        (BodyPlan.Bird, Bones((PokeRole.Wing, -1), (PokeRole.Wing, 1), (PokeRole.Leg, -1), (PokeRole.Leg, 1), (PokeRole.Tail, 0))),
        (BodyPlan.Serpent, Bones((PokeRole.Segment, 0), (PokeRole.Segment, 0), (PokeRole.Segment, 0))),
        (BodyPlan.Fish, Bones((PokeRole.Fin, -1), (PokeRole.Fin, 1), (PokeRole.Fin, 0), (PokeRole.Tail, 0))),
        (BodyPlan.Floating, Bones((PokeRole.Leaf, 0), (PokeRole.Flame, 0)))
    };

    private static PokeBoneInfo[] Bones(params (PokeRole Role, int Side)[] more) =>
        new[] { new PokeBoneInfo(PokeRole.Root, 0, 0, false), new PokeBoneInfo(PokeRole.Body, 0, 0, false), new PokeBoneInfo(PokeRole.Head, 0, 0, false) }
            .Concat(more.Select((b, i) => new PokeBoneInfo(b.Role, Math.Sign(b.Side), i * 0.3f, Math.Abs(b.Side) == 1))).ToArray();

    [Fact]
    public void ThePoseWithNothingOfTheLandIsWhatItWas()
    {
        foreach (var (plan, bones) in Plans)
        {
            var pose = new SkeletonPose(bones.Length);
            PokemonAnimation.LandClips(bones, plan, false, 1f, new PokePose { Time = 3f, Walk = 0.4f, Moving = 1f, Attack = 0.5f, Hurt = 0.3f }, pose);
            Assert.All(pose.Rotation, r => Assert.Equal(Quaternion.Identity, r));
            Assert.All(pose.Offset, o => Assert.Equal(Vector3.Zero, o));
            Assert.All(pose.Scale, s => Assert.Equal(Vector3.One, s));
        }
    }

    [Fact]
    public void EveryBodyPlanHasEveryClipAndComesToRestAfterIt()
    {
        foreach (var (plan, bones) in Plans)
            foreach (string clip in PokemonAnimation.LandClipNames)
            {
                float moved = 0f;
                var pose = new SkeletonPose(bones.Length);
                for (float t = 0.05f; t < 1f; t += 0.05f)
                {
                    pose.Reset();
                    PokemonAnimation.LandClips(bones, plan, plan == BodyPlan.Floating, 1f, PokemonAnimation.LandClipPose(clip, t), pose);
                    foreach (var r in pose.Rotation) { Assert.True(float.IsFinite(r.X + r.Y + r.Z + r.W)); moved = MathF.Max(moved, MathF.Acos(Math.Clamp(MathF.Abs(r.W), 0f, 1f)) * 2f); }
                }
                Assert.True(moved > 0.05f, $"{plan} does nothing at a {clip}");
                if (clip is "run" or "crouch" or "brace" or "dig") continue;
                pose.Reset();
                PokemonAnimation.LandClips(bones, plan, false, 1f, PokemonAnimation.LandClipPose(clip, 1f), pose);
                Assert.All(pose.Rotation, r => Assert.True(MathF.Abs(r.W) > 0.99999f, $"{plan} ends its {clip} turned"));
            }
    }

    [Theory]
    [InlineData("legL", PokeRole.Leg, false, 0)]
    [InlineData("hindR.001", PokeRole.Leg, true, 1)]
    [InlineData("seg11", PokeRole.Segment, false, 11)]
    [InlineData("tailFin", PokeRole.Fin, false, 0)]
    [InlineData("wing2L", PokeRole.Wing, false, 2)]
    public void AFilesBonesAreToldByTheirNames(string name, object role, bool hind, int number) =>
        Assert.Equal(((PokeRole)role, hind, number), ImportedModels.RolesOf(name));

    [Theory]
    [InlineData("bead4")]
    [InlineData("eyes.Open")]
    [InlineData("Armature")]
    [InlineData("legend")]
    [InlineData("Heading")]
    public void AndTheRestAreNobodys(string name) => Assert.Null(ImportedModels.RolesOf(name));

    [Fact]
    public void AStreamIsFullerOnTheLandAloneAndOnAStageWhatItWas()
    {
        int Count(float fuller)
        {
            var places = new FxPlaces { Fuller = fuller };
            int most = 0;
            for (float age = 0.05f; age < 1f; age += 0.05f)
            {
                var cue = new BattleAnimator().Cue(new EffectCue { Kind = CueKind.Move, Move = "Flamethrower", Type = PokemonType.Fire, Category = MoveCategory.Special, FromSide = BattleSide.Player, ToSide = BattleSide.Enemy });
                cue.Age = age;
                var fx = new FxList();
                MoveFx.Play(cue, places, fx);
                most = Math.Max(most, fx.Count);
            }
            return most;
        }
        Assert.Equal(1f, new FxPlaces().Fuller);
        Assert.True(Count(2.3f) > Count(1f));
        Assert.True(Count(2.3f) <= LandChecks.MostDrawn - LandTouch.MostQuads);
    }
}

/// <summary>Plan 50 · IP4: the lead a battle's lines take from whoever plays them on the land, and that nothing waits where nobody does.</summary>
public class MoveLeadTests
{
    private static BattleEngine Battle(uint seed = 7) =>
        Scenario.Battle(Scenario.Mon("Lucario", 40, "Tackle"), Scenario.Mon("Mudbray", 40, "Tackle"), Scenario.Steady(seed));

    private static void ToTheMenu(BattleEngine b)
    {
        for (int i = 0; i < 4000 && b.HUD.MenuState != BattleMenuState.Main; i++)
        {
            b.Update(1 / 60f);
            if (i % 20 == 19 && b.IsWaitingForConfirm) b.ConfirmMessage();
        }
        Assert.Equal(BattleMenuState.Main, b.HUD.MenuState);
    }

    /// <summary>The seconds from a move's line to its effect and to its damage.</summary>
    private static (float Effect, float Damage) Timed(BattleEngine b, bool press)
    {
        ToTheMenu(b);
        b.SelectMainMenuOption(0);
        b.SelectMove(0);
        float line = -1f, effect = -1f, t = 0f;
        string said = b.CurrentMessage;
        for (int i = 0; i < 1200; i++, t += 1 / 60f)
        {
            if (line < 0f && b.CurrentMessage.Contains("Tackle")) line = t;
            if (line >= 0f && press && b.IsWaitingForConfirm && t - line > 0.05f && effect < 0f) b.ConfirmMessage();
            if (effect < 0f && b.Anim.Cues.Any(c => c.Kind == CueKind.Move)) effect = t;
            if (b.Anim[BattleSide.Enemy, 0].HitAge >= 0f || b.Anim[BattleSide.Player, 0].HitAge >= 0f) return (effect - line, t - line);
            b.Update(1 / 60f);
        }
        throw new InvalidOperationException("nobody was hit");
    }

    [Fact]
    public void WithNobodyOnTheLandNothingWaits()
    {
        var (effect, damage) = Timed(Battle(), press: false);
        Assert.InRange(effect, -0.01f, 0.02f);
        Assert.InRange(damage, 0.33f, 0.39f);
    }

    [Fact]
    public void TheEffectAndTheDamageComeThatMuchLaterTogether()
    {
        var b = Battle();
        b.MoveLead = shows => shows.OfType<MoveShown>().Any() ? 0.8f : 0f;
        var (effect, damage) = Timed(b, press: false);
        Assert.InRange(effect, 0.78f, 0.84f);
        Assert.InRange(damage, 1.12f, 1.2f);
    }

    /// <summary>A press as the body runs is remembered: the line goes on by itself as the blow lands, never before.</summary>
    [Fact]
    public void APressOnTheWayLandsNothingEarly()
    {
        var b = Battle();
        b.MoveLead = _ => 0.8f;
        var (_, damage) = Timed(b, press: true);
        Assert.InRange(damage, 1.12f, 1.2f);
    }

    [Fact]
    public void WithTheSceneOffNobodyGoesAnywhere()
    {
        var b = Battle();
        b.Scene = false;
        b.MoveLead = _ => throw new InvalidOperationException("asked with the scene off");
        ToTheMenu(b);
        b.SelectMainMenuOption(0);
        b.SelectMove(0);
        ToTheMenu(b);
    }

    /// <summary>The rules never hear of it: the same battle, to the last line, whatever the bodies take.</summary>
    [Fact]
    public void TheRulesAreTheSameWhateverTheBodiesTake()
    {
        List<string> Played(float lead)
        {
            var b = Battle(11);
            if (lead > 0f) b.MoveLead = _ => lead;
            for (int turn = 0; turn < 4 && !b.IsBattleOver; turn++)
            {
                for (int i = 0; i < 4000 && b.HUD.MenuState != BattleMenuState.Main && !b.IsBattleOver; i++)
                {
                    b.Update(1 / 60f);
                    if (i % 20 == 19 && b.IsWaitingForConfirm) b.ConfirmMessage();
                }
                if (b.IsBattleOver) break;
                b.SelectMainMenuOption(0);
                b.SelectMove(0);
            }
            return b.Core.Log.Select(e => e.ToString()!).ToList();
        }
        Assert.Equal(Played(0f), Played(0.9f));
    }
}
