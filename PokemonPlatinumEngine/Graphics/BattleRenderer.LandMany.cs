using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A battle of several on the land (plan 50 · IP12; style guide, "Several on a side"): a double, a partner beside the player, two
/// trainers, a horde, a call answered, a raid. Everybody stands at a spot of their own, each move is played between two of them
/// as between two alone (<see cref="LandPair"/>), and what is everybody's (the marks about a body, the field, the sky, the balls, the
/// trainers) in the battle's own frame. One against one goes the way it always went, to the bit.
/// </summary>
public sealed partial class BattleRenderer
{
    // The pair each is seen in this frame, how tall and how wide each stands as it is asked for an act, how far each is
    // still turned from whom it faces, and where the partner and the foes' second trainer are among the trainers drawn
    private readonly LandPair[,] landPair = new LandPair[2, BattleAnimator.MostSlots];
    private readonly float[,] landStandsTall = new float[2, BattleAnimator.MostSlots], landStandsWide = new float[2, BattleAnimator.MostSlots];
    private readonly float[,] landFaced = new float[2, BattleAnimator.MostSlots], landOff = new float[2, BattleAnimator.MostSlots];
    private int landPartnerAt = -1, landSecondAt = -1;

    /// <summary>How far behind its place one that answers a call is when it is first seen, metres.</summary>
    private const float LandComesFrom = 3.2f;

    /// <summary>How quickly one turns from the one it faced to another, a second.</summary>
    private const float LandTurnRate = 9f;

    /// <summary>How many places of a side are on the land now.</summary>
    private static int LandPlacesOn(BattleLand on, BattleAnimator anim, BattleSide side) => on.Many ? Math.Min(anim.SlotsOf(side), on.Ranks.Count(side)) : 1;

    private static IEnumerable<(BattleSide Side, int Slot)> LandEverybody(BattleLand on, BattleAnimator anim)
    {
        for (int slot = 0; slot < LandPlacesOn(on, anim, BattleSide.Player); slot++) yield return (BattleSide.Player, slot);
        for (int slot = 0; slot < LandPlacesOn(on, anim, BattleSide.Enemy); slot++) yield return (BattleSide.Enemy, slot);
    }

    private static LandPair LandFacing(BattleLand on, BattleAnimator anim, BattleSide side, int slot)
    {
        if (!on.Many) return on.Ranks.Of(0, 0);
        var other = side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        return on.Ranks.Facing(side, slot, i => i < LandPlacesOn(on, anim, other) && anim[other, i].Present);
    }

    /// <summary>The pair a cue is played in: the two it goes between, or the one somebody is seen in for what they do to themselves. Null for what is no two's: a weather, and what one does to another beside it.</summary>
    private LandPair? LandPairOf(EffectCue cue, BattleLand on)
    {
        if (!on.Many) return on.Ranks.Of(0, 0);
        if (cue.Kind == CueKind.Weather) return null;
        if (cue.FromSide != cue.ToSide) return on.Ranks.Of(cue.FromSide, cue.FromSlot, cue.ToSlot);
        if (cue.FromSlot != cue.ToSlot) return null;
        return landPair[(int)cue.ToSide, Math.Clamp(cue.ToSlot, 0, on.Ranks.Count(cue.ToSide) - 1)] ?? on.Ranks.Of(cue.ToSide, cue.ToSlot, 0);
    }

    private static BodyAct? LandActIn(LandPair pair, BattleSide side, float time) => pair.Actor.ActOf(side, time) ?? pair.Actor.EchoOf(side, time);

    /// <summary>A side's body in a pair: its own where that is the pair it moves in, and elsewhere a body standing where it is.</summary>
    private ActorBody LandBodyIn(LandPair pair, BattleSide side)
    {
        int slot = pair.SlotOf(side);
        var body = landBodies[(int)side, slot];
        return ReferenceEquals(landPair[(int)side, slot], pair) ? body : new ActorBody { Feet = pair.Places.Feet(side, 0), Hidden = body.Hidden };
    }

    /// <summary>Where a place of a side is in the battle's own space when nothing moves whoever stands there.</summary>
    private static Vector3 LandRest(BattleLand on, BattleSide side, int slot) =>
        on.Many ? on.Frame.Local(on.Ranks.Spot(side, slot)) with { Y = BattleFrame.Floor } : on.Frame.Feet(side);

    /// <summary>Whether a Pokémon of the player's is called back because the battle is over.</summary>
    private bool LandCalledOff(CombatantView v, BattleSide side) =>
        side == BattleSide.Player && landRecall >= 0f && v.Present && v.RecallAge < 0f && v.FaintAge < 0f;

    /// <summary>Where the others of a wild side come from as they are met: about the first, as they will stand.</summary>
    internal static Vector3 LandCameFrom(BattleLand on, Vector3 met, int slot) =>
        met + (on.Ranks.Spot(BattleSide.Enemy, slot) - on.Ranks.Spot(BattleSide.Enemy, 0)) * 0.6f;

    /// <summary>Everybody's place for the effects: in the battle's own space, and in each pair's.</summary>
    private void LandPlaces(BattleLand on, BattleAnimator anim)
    {
        if (!on.Many)
        {
            var solo = on.Ranks.Of(0, 0);
            solo.Places = places;
            foreach (var s in new[] { BattleSide.Player, BattleSide.Enemy })
            {
                var body = landBodies[(int)s, 0];
                for (int slot = 0; slot < BattleAnimator.MostSlots; slot++)
                    places.Set(s, slot, body.Hidden ? on.Frame.Feet(s) : on.Actor.Rooted(s, anim.Time, body.Feet), landStandsTall[(int)s, 0], landStandsWide[(int)s, 0]);
            }
            places.Fuller = MathF.Min(3f, 1f + 0.16f * on.Frame.Length);
            return;
        }
        foreach (var (s, slot) in LandEverybody(on, anim))
        {
            var (pair, body) = (landPair[(int)s, slot], landBodies[(int)s, slot]);
            var at = body.Hidden ? pair.Frame.Feet(s) : pair.Actor.Rooted(s, anim.Time, body.Feet);
            var world = pair.Frame.World(at);
            float tall = landStandsTall[(int)s, slot], wide = landStandsWide[(int)s, slot];
            places.Set(s, slot, on.Frame.Local(world), tall, wide);
            foreach (var other in on.Ranks.Pairs)
            {
                if (!other.Has(s, slot)) continue;
                var there = ReferenceEquals(other, pair) ? at : other.Frame.Local(world);
                for (int i = 0; i < BattleAnimator.MostSlots; i++) other.Places.Set(s, i, there, tall, wide);
                other.Places.Fuller = MathF.Min(3f, 1f + 0.16f * other.Frame.Length);
            }
        }
        places.Fuller = MathF.Min(3f, 1f + 0.16f * on.Frame.Length);
    }

    /// <summary>Of several, one that turns from one foe to another turns, and is not turned.</summary>
    private void LandTurnsRound(BattleLand on, BattleAnimator anim, float seconds)
    {
        foreach (var (s, slot) in LandEverybody(on, anim))
        {
            ref float off = ref landOff[(int)s, slot];
            off = 0f;
            if (!on.Many) continue;
            float want = YawOf(BattleActor.Toward(s)) + landPair[(int)s, slot].Frame.Turned;
            ref float faced = ref landFaced[(int)s, slot];
            float still = MathF.IEEERemainder(faced - want, MathF.Tau);
            if (seconds <= 0f && MathF.Abs(still) > 0f && landFacedOf != on || MathF.Abs(still) > 1.6f) still = 0f;
            off = still * MathF.Exp(-LandTurnRate * seconds);
            faced = want + off;
        }
        landFacedOf = on;
    }

    private BattleLand? landFacedOf;

    // What goes with a body of several beside its moves: a doll's own effects, and who holds it at a turn's end
    private void LandAlsoIn(BattleAnimator anim, BattleLand on, LandPair pair)
    {
        foreach (var (side, slot) in LandEverybody(on, anim))
        {
            if (!ReferenceEquals(landPair[(int)side, slot], pair)) continue;
            var v = anim[side, slot];
            if (v.Substitute != null && v.FaintAge < 0f) SubstituteDoll.Effects(v.Substitute, LandDollFeet(pair.Frame, side), LandDoll, fx);
        }
        LandHolds(anim, pair.Places, cue => ReferenceEquals(LandPairOf(cue, on), pair));
    }

    // The marks drawn aside, each turned to the camera about whoever it is nearest to
    private void LandBringRound(BattleLand on, BattleAnimator anim)
    {
        var seen = on.Frame.Local(camera.Position);
        var about = LandEverybody(on, anim).Select(p => (Feet: places.Feet(p.Side, p.Slot), p.Side)).Select(p => (p.Feet, Turn: YawOf(seen - p.Feet) - YawOf(BattleStage.CameraPosition - SpotOnStage(p.Side)))).ToArray();
        BringRound(p =>
        {
            var (least, best) = (float.MaxValue, about[0]);
            foreach (var one in about)
            {
                float far = new Vector2(p.X - one.Feet.X, p.Z - one.Feet.Z).LengthSquared();
                if (far < least) (least, best) = (far, one);
            }
            return best;
        });
    }

    // ------------------------------------------------------------------ what lies about a row

    private LandStanding LandRowStands(BattleLand on, BattleAnimator anim, BattleSide side)
    {
        float tall = 0.6f, wide = 0.3f;
        for (int slot = 0; slot < LandPlacesOn(on, anim, side); slot++)
        {
            tall = MathF.Max(tall, landStandsTall[(int)side, slot]);
            wide = MathF.Max(wide, MathF.Abs(Vector3.Dot(LandRest(on, side, slot) - on.Frame.Feet(side), BattleActor.Across(side))) + landStandsWide[(int)side, slot]);
        }
        return new LandStanding(on.Frame.Feet(side), tall, wide);
    }

    private LandStanding? LandStandsAt(BattleLand on, BattleAnimator anim, Place place) =>
        place.Slot >= LandPlacesOn(on, anim, place.Side) ? null : new LandStanding(LandRest(on, place.Side, place.Slot), landStandsTall[(int)place.Side, place.Slot], landStandsWide[(int)place.Side, place.Slot]);

    // ------------------------------------------------------------------ giants of several

    /// <summary>A giant that may have another beside it on its side: as large as there is room for behind its own place, and far enough aside for both.</summary>
    private LandGiant LandFitsBeside(BattleLand on, BattleSide side, int slot, float small, float halfWidth, float reach)
    {
        var giant = LandGiants.Fit(on.Ranks.Of(side, slot, 0).Place, on.Ground, side, small, halfWidth, reach);
        var right = new Vector3(-(float)on.Place.Way.Z, 0f, (float)on.Place.Way.X);
        for (int i = 0; i < on.Ranks.Count(side); i++)
        {
            if (i == slot || landGiants[(int)side, i] is not { } beside) continue;
            float apart = Vector3.Dot(on.Ranks.Spot(side, slot) - on.Ranks.Spot(side, i), right) - beside.Aside, want = (giant.HalfWidth + beside.HalfWidth) * 0.85f;
            if (MathF.Abs(apart) < want) giant = giant with { Aside = (apart < 0f ? -1f : 1f) * (want - MathF.Abs(apart)) };
        }
        return giant;
    }

    /// <summary>How wide at the least whoever a giant's Max Move lands on is to its effect, metres: what comes down from so high is no smaller for the small.</summary>
    internal const float LandUnderAGiant = 2.6f;

    // A Max Move out of a giant lands as large as it was thrown, however small its target
    private void LandWidens(BattleLand on, BattleAnimator anim)
    {
        foreach (var cue in anim.Cues)
        {
            if (!LandFromAGiant(cue, on) || LandPairOf(cue, on) is not { } pair || landGiants[(int)cue.ToSide, pair.SlotOf(cue.ToSide)] != null) continue;
            var (feet, tall, wide) = (pair.Places.Feet(cue.ToSide, 0), pair.Places.Height(cue.ToSide, 0), pair.Places.HalfWidth(cue.ToSide, 0));
            for (int i = 0; i < BattleAnimator.MostSlots; i++) pair.Places.Set(cue.ToSide, i, feet, MathF.Max(tall, LandUnderAGiant), MathF.Max(wide, LandUnderAGiant * 0.4f));
            landWidened.Add((pair.Places, cue.ToSide, feet, tall, wide));
        }
    }

    private readonly List<(FxPlaces Places, BattleSide Side, Vector3 Feet, float Tall, float Wide)> landWidened = new();

    // (the marks about its body go by the body)
    private void LandNarrows()
    {
        foreach (var (at, side, feet, tall, wide) in landWidened)
            for (int i = 0; i < BattleAnimator.MostSlots; i++) at.Set(side, i, feet, tall, wide);
        landWidened.Clear();
    }

    private bool LandFromAGiant(EffectCue cue, BattleLand on) =>
        cue.Kind == CueKind.Move && cue.MaxMove && cue.FromSide != cue.ToSide && !cue.Charging && !cue.Arriving
        && LandPairOf(cue, on) is { } pair && landGiants[(int)cue.FromSide, pair.SlotOf(cue.FromSide)] != null;

    /// <summary>What crosses the land from a giant to whoever its Max Move is for: as thick as the giant is tall, where the stage's crossing is a thread from forty metres off.</summary>
    private void LandCrosses(BattleAnimator anim, LandPair pair, BattleLand on)
    {
        foreach (var cue in anim.Cues)
        {
            // (vines and a lance are what crosses themselves)
            if (!ReferenceEquals(LandPairOf(cue, on), pair) || !LandFromAGiant(cue, on) || MoveStaging.StageOf(cue.Move) is { Way: ActWay.Lash } or { Lance: true }) continue;
            float t = cue.ShownAge, cross = Fx.Envelope(t, 0.06f, 0.14f, 0.36f, 0.55f);
            if (cross <= 0f) continue;
            var giant = landGiants[(int)cue.FromSide, pair.SlotOf(cue.FromSide)]!.Value;
            var col = MoveFx.ColorsOf(cue.Type);
            var red = new Color(226, 30, 84, 255);
            // Gathered before its chest, and down over the land in an arc
            var from = pair.Places.Body(cue.FromSide, 0) + Vector3.UnitY * giant.Tall * 0.12f + BattleActor.Toward(cue.FromSide) * giant.Reach * 0.7f;
            var to = pair.Places.Body(cue.ToSide, 0);
            float gather = Fx.Envelope(t, 0f, 0.1f, 0.18f, 0.34f), head = Fx.EaseOut(Math.Clamp((t - 0.08f) / 0.27f, 0f, 1f)), tail = Math.Clamp((t - 0.3f) / 0.25f, 0f, 1f);
            fx.Sprite(FxShape.Glow, from, giant.Tall * 0.2f, Fx.Fade(red, gather * 0.8f));
            fx.Sprite(FxShape.Dot, from, giant.Tall * 0.07f, Fx.Fade(col.Light, gather));
            const int Pieces = 7;
            var way = new Vector3[Pieces];
            for (int i = 0; i < Pieces; i++)
            {
                float u = tail + (head - tail) * i / (Pieces - 1);
                way[i] = Vector3.Lerp(from, to, u) + Vector3.UnitY * giant.Tall * 0.1f * 4f * u * (1f - u);
            }
            fx.Ribbon(way, giant.Tall * 0.085f, Fx.Fade(red, cross * 0.55f), FxBlend.Alpha);
            fx.Ribbon(way, giant.Tall * 0.05f, Fx.Fade(col.Main, cross * 0.9f));
            fx.Ribbon(way, giant.Tall * 0.02f, Fx.Fade(Fx.Mix(col.Light, Color.White, 0.5f), cross));
            fx.Sprite(FxShape.Glow, way[^1], giant.Tall * 0.13f, Fx.Fade(col.Light, cross * 0.9f));
        }
    }

    // ------------------------------------------------------------------ the other trainers

    /// <summary>Whoever battles beside the player and the second of two on the other side, each by their own Pokémon as the first ones are.</summary>
    private void LandTheOthers(BattleAnimator anim, BattleLand on)
    {
        if (!on.Many) return;
        if (on.HasSecond && (on.Second ?? anim.EnemyTrainer2Look) is { } second)
            landSecondAt = LandStands(anim, on, second, Metres(on.Place.FoeSecond), on.SecondStood, on.Frame.Own, BattleSide.Enemy, anim.Speaking is { LeaveAge: < 0f, Second: true } speaking ? speaking : null);
        if (on.HasPartner && (on.Partner ?? anim.PartnerTrainer) is { } partner)
            landPartnerAt = LandStands(anim, on, partner, Metres(on.Place.Partner), on.PartnerStood, on.Frame.Foe, BattleSide.Player, null);
    }

    /// <summary>
    /// Where whoever stands beside one of the two trainers is on their way to their place, a share of it gone: a little behind the
    /// other, so that two who change sides pass one another and don't walk through each other.
    /// </summary>
    internal static Vector3 LandPasses(BattleLand on, Vector3 stood, Vector3 goes, float share, BattleSide side) =>
        Vector3.Lerp(stood, goes, share) + Metres(on.Place.Way) * ((side == BattleSide.Player ? -1f : 1f) * 1.3f * MathF.Sin(MathF.PI * Math.Clamp(share, 0f, 1f)));

    private int LandStands(BattleAnimator anim, BattleLand on, string theirs, Vector3 feet, Vector3? stood, Vector3 facing, BattleSide side, SpeakingTrainer? speaking)
    {
        float yaw = YawOf(facing - feet), time = anim.Time + (side == BattleSide.Player ? 2.1f : 0.5f);
        bool person = CharacterModels.KindOf(theirs) == RigKind.Humanoid, walks = landPassing.Way != LandPassage.None && stood != null;
        string look = person ? CharacterStyle.InKit(theirs, CharacterKit.Grown) : theirs;
        if (walks) feet = LandPasses(on, stood!.Value, feet, landPassing.Way == LandPassage.In ? landPassing.Share : 1f - landPassing.Share, side);
        feet.Y = on.Frame.Height(feet.X, feet.Z);
        if (on.Place.Afloat) feet.Y -= (float)OpenBody.SwimDepth;
        // (one who would stand before the lens of a shot of somebody else is left out of it)
        if (!walks && Photo == null && on.Director.Subject != LandSubject.Menu && Vector3.Distance(camera.Position, feet) < Vector3.Distance(camera.Position, camera.Target) * 0.8f
            && BattleShots.PastSomebody(Of(camera.Position), Of(camera.Target), new BattleBody(Of(feet), LandDirector.PersonTall, LandDirector.PersonWide)) < 0.35) return -1;
        static OpenVec Of(Vector3 v) => new(v.X, v.Y, v.Z);
        var stands = new CharacterPose { Time = time, Blink = time % 3.7f < 0.12f, Ready = true };
        if (walks && person)
        {
            if (!on.Walkers.TryGetValue(side, out var gait)) on.Walkers[side] = gait = (GrownMotion.For(CharacterModels.Get(look, context.Shaders), yaw), feet, (float)(FrameClock.Now % 3600.0));
            float now = (float)(FrameClock.Now % 3600.0), dt = Math.Clamp(now - gait.At, 0f, 0.1f);
            gait.Motion.Step(dt, FieldRigChoice.VelocityOf(gait.Feet, feet, dt, 1f), yaw);
            on.Walkers[side] = (gait.Motion, feet, now);
            stands.Ready = false;
            gait.Motion.Fill(ref stands);
            yaw = gait.Motion.Yaw;
        }
        LiveThrow(ref stands, anim[side, 1]);
        LandCalls(ref stands, anim, side, 1);
        if (speaking != null)
        {
            stands.Ready = false;
            stands.Expression = CharacterAnimation.ExpressionOf(speaking.Mood);
            stands.MouthOpen = speaking.MouthOpen;
            if (speaking.Gesture is { } gesture && speaking.GestureAge >= 0f && speaking.GestureAge < Acting.Length(gesture)) CharacterAnimation.Act(ref stands, gesture, speaking.GestureAge);
        }
        trainers.Add(new TrainerPlacement(look, Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(feet), stands));
        return trainers.Count - 1;
    }

    // ------------------------------------------------------------------ what the camera is told

    /// <summary>Everybody as the director of several is told of them.</summary>
    private LandCrowd LandCrowdNow(BattleLand on, BattleAnimator anim)
    {
        var ones = new List<LandOne>();
        foreach (var (side, slot) in LandEverybody(on, anim))
        {
            var v = anim[side, slot];
            var giant = landGiants[(int)side, slot] is { } g && (v.Dynamaxed || landGrown[(int)side, slot] > 0.35f) ? g : (LandGiant?)null;
            var spot = on.Ranks.Spot(side, slot);
            var behind = giant is { } there ? spot + LandBehind(on, side, there) : spot;
            ones.Add(new LandOne(side, slot, v.Present || v.FaintAge >= 0f || v.RecallAge >= 0f, Seen(spot), giant, Seen(behind with { Y = on.Frame.Height(behind.X, behind.Z) }),
                giant != null ? landSmall[(int)side, slot] : landStandsTall[(int)side, slot], landStandsWide[(int)side, slot]));
        }
        return new LandCrowd(on.Ranks, ones, on.HasPartner, on.HasSecond);
        static OpenVec Seen(Vector3 v) => new(v.X, v.Y, v.Z);
    }
}
