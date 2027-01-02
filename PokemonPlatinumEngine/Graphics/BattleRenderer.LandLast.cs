using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What lasts and what is giant in a battle on the land (plan 50 · IP11; style guide, "What lasts on the land", "Giants on the land"):
/// the field's conditions as <see cref="LandField"/> draws them, a weather that is the open world's own, Dynamaxed Pokémon as
/// tall as the land has room for (<see cref="LandGiants"/>) with their trainers' call, and whoever is held at a turn's end. The
/// picture's alone, as everything of a battle on the land is.
/// </summary>
public sealed partial class BattleRenderer
{
    private readonly LandGiant?[,] landGiants = new LandGiant?[2, BattleAnimator.MostSlots];
    private readonly float[,] landGrown = new float[2, BattleAnimator.MostSlots];
    private readonly LandStanding[] landStands = new LandStanding[2];
    private readonly List<LandRelic> landRelics = new();

    /// <summary>The solids of what lies on the field in the last frame, for a tool.</summary>
    internal IReadOnlyList<LandRelic> LandRelics => landRelics;

    /// <summary>How tall each side is drawn in the last frame, and how far from its place, for a tool.</summary>
    internal (float Tall, float Back) LandGiantOf(BattleSide side, int slot = 0) => (places.Height(side, slot), LandBack(side, slot));

    // ------------------------------------------------------------------ giants

    /// <summary>How far a side's body stands back from its place, metres: a giant's, as it grows.</summary>
    private float LandBack(BattleSide side, int slot) => landGiants[(int)side, slot] is { } giant ? giant.Back * Math.Clamp(landGrown[(int)side, slot], 0f, 1f) : 0f;

    // (of several, back from the whole battle's line whoever it faces, and aside from a giant beside it)
    private Vector3 LandBackOf(BattleLand on, BattleSide side, int slot, BattleFrame? within = null)
    {
        if (!on.Many) return -BattleActor.Toward(side) * LandBack(side, slot);
        if (landGiants[(int)side, slot] is not { } giant) return default;
        return LandBehind(on, side, giant, within ?? landPair[(int)side, slot].Frame) * Math.Clamp(landGrown[(int)side, slot], 0f, 1f);
    }

    // Where a grown giant of several stands from its own place, in a space of the battle's
    private static Vector3 LandBehind(BattleLand on, BattleSide side, LandGiant giant, BattleFrame within) => within.LocalWay(LandBehind(on, side, giant));
    private static Vector3 LandBehind(BattleLand on, BattleSide side, LandGiant giant) =>
        Metres(on.Place.Way) * (side == BattleSide.Player ? -giant.Back : giant.Back) + new Vector3(-(float)on.Place.Way.Z, 0f, (float)on.Place.Way.X) * giant.Aside;

    /// <summary>
    /// How tall a side is this frame, a giant's growth and fall at the stage's own moments; worked out once a battle for whoever
    /// stands there, and told to the camera and to whoever runs at it.
    /// </summary>
    private float LandGrows(BattleLand on, CombatantView v, BattleSide side, int slot, PokeModel model, float small, float halfWidth)
    {
        int i = (int)side;
        float grown = landGrown[i, slot] = LandGiants.Grown(v, side == BattleSide.Player);
        if (!v.Dynamaxed && MathF.Abs(grown) < 1e-4f) return LandIsSmall(on, side, slot, small);
        var key = (side, slot, v.Shown!.LookName, small);
        if (!on.Giants.TryGetValue(key, out var giant))
            on.Giants[key] = giant = on.Many ? LandFitsBeside(on, side, slot, small, halfWidth / MathF.Max(0.1f, small), model.Reach / MathF.Max(0.05f, model.Height))
                : LandGiants.Fit(on.Place, on.Ground, side, small, halfWidth / MathF.Max(0.1f, small), model.Reach / MathF.Max(0.05f, model.Height));
        landGiants[i, slot] = giant;
        if (!on.Many) on.Director.Giants[i] = v.Dynamaxed || grown > 0.35f ? giant : null;
        foreach (var pair in on.Ranks.Pairs)
            if (pair.Has(side, slot)) pair.Actor.Beyond[i] = (giant.Back - giant.Reach * 0.9f) * Math.Clamp(grown, 0f, 1f);
        return MathF.Max(small * 0.9f, small + (giant.Tall - small) * grown);
    }

    private readonly float[,] landSmall = new float[2, BattleAnimator.MostSlots];

    /// <summary>How tall a side is when it is no giant: as it was before it grew, since a Gigantamax form's own height is the giant's.</summary>
    private float LandSmall(BattleLand on, CombatantView v, BattleSide side, int slot)
    {
        if (side == BattleSide.Enemy && slot == 0 && on.FoeTall is { } its) return landSmall[1, 0] = its;
        ref float small = ref landSmall[(int)side, slot];
        if (small <= 0f || !v.Dynamaxed && v.GiantAge < 0f || v.SendOutAge >= 0f) small = LandHeight(v.Shown!);
        return small;
    }

    private float LandIsSmall(BattleLand on, BattleSide side, int slot, float small)
    {
        int i = (int)side;
        landGiants[i, slot] = null;
        if (!on.Many) on.Director.Giants[i] = null;
        landGrown[i, slot] = 0f;
        foreach (var pair in on.Ranks.Pairs) if (pair.Has(side, slot)) pair.Actor.Beyond[i] = 0f;
        return small;
    }

    /// <summary>
    /// Where the effects have each side this frame: a giant where it stands grown, but for a blow of whoever is at its feet, which
    /// lands on its foot and not seven metres up in the air.
    /// </summary>
    private void LandPlacesOfGiants(BattleLand on, BattleAnimator anim, bool atItsFeet)
    {
        foreach (var (side, at) in LandEverybody(on, anim))
        {
            int i = (int)side;
            if (landGiants[i, at] is not { } giant || landGrown[i, at] <= 0f) continue;
            var other = side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
            foreach (var pair in on.Ranks.Pairs)
            {
                if (!pair.Has(side, at)) continue;
                var body = LandBodyIn(pair, side);
                var feet = pair.Actor.Rooted(side, anim.Time, body.Hidden ? pair.Frame.Feet(side) : body.Feet) + LandBackOf(on, side, at, pair.Frame);
                float tall = landTall[i, at], half = landHalf[i, at];
                if (atItsFeet && pair.Actor.ActOf(other, anim.Time) is { Way: ActWay.Strike or ActWay.Leap or ActWay.Burrow })
                {
                    feet += BattleActor.Toward(side) * giant.Reach * 0.9f * landGrown[i, at];
                    (tall, half) = (Math.Clamp(1.7f * pair.Actor.SizeOf(other).Tall, 1f, MathF.Max(1f, tall * 0.5f)), MathF.Min(half, 1.2f));
                }
                for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) pair.Places.Set(side, slot, feet, tall, half);
            }
            if (on.Many) places.Set(side, at, LandRest(on, side, at) + LandBackOf(on, side, at, on.Frame), landTall[i, at], landHalf[i, at]);
        }

    }

    private readonly float[,] landTall = new float[2, BattleAnimator.MostSlots], landHalf = new float[2, BattleAnimator.MostSlots];

    /// <summary>The cues the land answers once as they begin: a growth, a fall, a blow sent ahead.</summary>
    private void LandAnswers(BattleLand on, BattleAnimator anim)
    {
        foreach (var cue in anim.Cues)
        {
            bool ahead = cue.Kind == CueKind.Move && cue.Arriving;
            if (!ahead && cue.Kind is not (CueKind.Dynamax or CueKind.DynamaxEnd) || !on.Answered.Add(cue)) continue;
            var side = cue.ToSide;
            int slot = on.Many ? Math.Clamp(cue.ToSlot, 0, LandPlacesOn(on, anim, side) - 1) : 0;
            var its = landPair[(int)side, slot];
            float began = anim.Time - cue.Age;
            if (ahead) its.Touch.Lands(its.Frame.Feet(side) + LandBackOf(on, side, slot), places.Height(side, slot), began + BattleAnimator.ImpactTime, cue.Move == "Doom Desire", cue.Seed + 17);
            else if (landGiants[(int)side, slot] is { } giant)
            {
                var middle = its.Frame.Feet(side) + (on.Many ? LandBehind(on, side, giant, its.Frame) : -BattleActor.Toward(side) * giant.Back);
                if (cue.Kind == CueKind.Dynamax) its.Touch.Grows(middle, giant.Tall, began + cue.Lead + BattleAnimator.DynamaxGrown, cue.Seed + 17);
                else its.Touch.Shrinks(middle, giant.Tall, began + BattleAnimator.DynamaxFallStart + 0.15f, cue.Seed + 17);
            }
        }
        // (a growth is heavy: the picture shakes with it as it bursts)
        foreach (var cue in anim.Cues)
            if (cue.Kind == CueKind.Dynamax && cue.Age - cue.Lead - BattleAnimator.DynamaxGrown is >= 0f and < 0.7f and var since) fx.Shake = MathF.Max(fx.Shake, 1.1f * (1f - since / 0.7f));
    }

    /// <summary>The storm over a giant: dark red cloud turning about its head, wherever it stands, with light in it now and then.</summary>
    private void LandStorm(BattleAnimator anim, BattleLand on)
    {
        foreach (var (side, slot) in LandEverybody(on, anim))
        {
            if (landGiants[(int)side, slot] is not { } giant) continue;
            float share = GiantSky.PresenceOf(anim[side, slot]);
            if (share <= 0.01f) continue;
            var over = (places.Feet(side, slot) with { Y = BattleFrame.Floor }) + Vector3.UnitY * giant.Tall * 1.22f;
            for (int i = 0; i < 34; i++)
            {
                float a = i * 2.399f + anim.Time * (0.2f + 0.1f * (i % 3)), far = giant.Tall * (0.3f + 0.62f * ((i + 0.5f) / 34f)) * (0.6f + 0.4f * share);
                var at = over + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far + Vector3.UnitY * giant.Tall * 0.07f * MathF.Sin(i * 1.7f + anim.Time * 0.5f);
                var dark = i % 3 == 0 ? new Color(206, 46, 96, 255) : i % 3 == 1 ? new Color(118, 26, 66, 255) : new Color(74, 18, 52, 255);
                fx.Sprite(FxShape.Smoke, at, giant.Tall * (0.3f + 0.06f * (i % 4)), Fx.Fade(dark, 0.42f * share), FxBlend.Alpha, a + i, depth: true);
            }
            float beat = anim.Time * 0.9f + (int)side * 0.4f, u = beat - MathF.Floor(beat);
            if (u < 0.16f)
            {
                int seed = (int)MathF.Floor(beat) * 131 + (int)side;
                float a = Fx.Rand(seed, 0, 1) * MathF.Tau;
                var from = over + new Vector3(MathF.Cos(a), 0.05f, MathF.Sin(a)) * giant.Tall * 0.5f;
                Fx.Bolt(fx, u, seed, from, from + new Vector3(Fx.Signed(seed, 1, 2), -1.1f, Fx.Signed(seed, 2, 2)) * giant.Tall * 0.3f, 0f, 0.16f, 0.14f, new Color(255, 84, 130, 255), new Color(255, 226, 236, 255), 1);
            }
        }
    }

    // ------------------------------------------------------------------ the call

    /// <summary>How large the ball swells over its trainer's hand, metres.</summary>
    private const float LandSwollenBall = 0.72f;

    /// <summary>A trainer who calls a Dynamax, from where they stand: the arm held back while the ball swells, and the throw.</summary>
    /// <param name="slot">Whose call it is where two trainers stand on the side; less than nought for whoever's.</param>
    private static void LandCalls(ref CharacterPose pose, BattleAnimator anim, BattleSide side, int slot = -1)
    {
        if (anim.Call is not { } call || call.Side != side || slot >= 0 && call.Slot != slot) return;
        float age = call.Age;
        if (age > BattleAnimator.CallThrow + 0.75f) return;
        pose.Ready = false;
        pose.WalkBlend = 0f;
        pose.Expression = CharacterAnimation.ExpressionOf(Overworld.Mood.Angry);
        pose.Emote = Emote.Throw;
        pose.EmoteTime = age < BattleAnimator.CallThrow ? MathF.Min(WindUp, age) : WindUp + (age - BattleAnimator.CallThrow);
    }

    /// <summary>The ball of the call: the Pokémon drawn back into it, swollen in the band's light over the hand, thrown to where it will stand.</summary>
    private void LandCallBall(BattleAnimator anim, BattleLand on, LandPlayer player)
    {
        if (anim.Call is not { } call || call.Age >= BattleAnimator.DynamaxCallTime) return;
        var frame = on.Frame;
        float age = call.Age;
        var side = call.Side;
        int slot = on.Many ? Math.Clamp(call.Slot, 0, LandPlacesOn(on, anim, side) - 1) : 0;
        var model = BattleBall.Get(anim[side, slot].Ball);
        float swell = Smooth(BattleAnimator.CallDrawEnd, BattleAnimator.CallSwellEnd, age), size = LiveHandBall + (LandSwollenBall - LiveHandBall) * swell, facing = YawOf(BattleActor.Toward(side));
        if (age < CallRelease)
        {
            var hand = LandHand(frame, side, player, slot: slot);
            var at = hand + Vector3.UnitY * size * 0.5f;
            float pull = Fx.Envelope(age, BattleAnimator.CallDrawStart, BattleAnimator.CallDrawStart + 0.08f, BattleAnimator.CallDrawEnd - 0.05f, BattleAnimator.CallDrawEnd + 0.03f);
            balls.Add(new BallDraw(model, BattleBall.Place(at, size, facing), pull));
            BallRecall.Beam(fx, pull, anim.Time, at, places.Body(side, slot), places.Height(side, slot));
            float band = age < 0.25f ? 0f : 0.5f + 0.5f * swell;
            fx.Sprite(FxShape.Glow, hand, 0.18f + 0.16f * swell, Fx.Fade(CallBand, band * 0.9f), depth: true);
            if (call.Cue.MegaMax) fx.Sprite(FxShape.Spark, hand + Vector3.UnitY * 0.08f, 0.3f, Fx.Fade(CallKeyStone, band), rotation: anim.Time * 2f, depth: true);
            if (swell > 0f) fx.Sprite(FxShape.Glow, at, size * (1.1f + 0.15f * MathF.Sin(anim.Time * 14f)), Fx.Fade(CallGlow, 0.6f * swell), depth: true);
            return;
        }
        float t = Math.Clamp((age - CallRelease) / (BattleAnimator.DynamaxCallTime - CallRelease), 0f, 1f);
        var from = LandHand(frame, side, player, letGo: true, slot) + Vector3.UnitY * LandSwollenBall * 0.5f;
        var where = BattleBall.Arc(from, LandRest(on, side, slot) + Vector3.UnitY * 1.1f, 1.1f, t);
        balls.Add(new BallDraw(model, BattleBall.Place(where, size, facing, t * MathF.Tau * 1.5f), 0f));
        fx.Sprite(FxShape.Glow, where, size * 1.3f, Fx.Fade(CallGlow, 0.6f), depth: true);
    }

    // ------------------------------------------------------------------ what lies there, and the weather

    /// <summary>Everything that lasts on the field, as the land has it.</summary>
    private void LandLasts(BattleAnimator anim, BattleLand on)
    {
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            // (about the place and not about a giant that stands behind it: whoever comes in next stands there too)
            if (on.Many) { landStands[(int)side] = LandRowStands(on, anim, side); continue; }
            var size = on.Actor.SizeOf(side);
            landStands[(int)side] = new LandStanding(on.Frame.Feet(side), size.Tall, size.HalfWidth);
        }
        LandField.Emit(anim.FieldLook, anim.Time, landStands[0], landStands[1], fx, on.Many ? place => LandStandsAt(on, anim, place) : null);
        if (LandCallsIt(on, anim.FadingWeather)) LandField.Weather(anim.FadingWeather, anim.FadingStrength * LandStays, anim.Time, on.Frame.Length, fx);
        if (LandCallsIt(on, anim.Weather)) LandField.Weather(anim.Weather, anim.WeatherStrength * LandStays, anim.Time, on.Frame.Length, fx);
        if (!on.Many) LandHolds(anim, places, _ => true);
    }

    /// <summary>Who is held at a turn's end is held by the same whirl as when the move took hold.</summary>
    private void LandHolds(BattleAnimator anim, FxPlaces places, Func<EffectCue, bool> ofThem)
    {
        foreach (var cue in anim.Cues)
            if (ofThem(cue) && cue.Kind == CueKind.Moment && LandDirector.HeldBy(cue.Moment) is { } move && MoveStaging.StageOf(move) is { Funnel: true } stage)
            {
                float began = anim.Time - cue.Age;
                var held = new BodyAct
                {
                    Side = cue.ToSide == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player, Move = move, Type = MoveDatabase.Get(move)!.Type, Way = ActWay.Shoot, Stage = stage,
                    Start = began, Blow = began + 0.25f, Home = began + cue.Length, Lands = true, Seed = cue.Seed, Contact = 1f
                };
                LandBlows.Funnel(held, anim.Time, places, fx);
            }
    }

    /// <summary>How a body is pressed and shaken that is held at a turn's end: how flat, and how far to the side, of its height.</summary>
    private static (float Press, float Aside) LandHeld(BattleAnimator anim, BattleSide side, int slot)
    {
        foreach (var cue in anim.Cues)
            if (cue.Kind == CueKind.Moment && cue.ToSide == side && cue.ToSlot == slot && LandDirector.HeldBy(cue.Moment) != null)
            {
                float share = Fx.Envelope(cue.Age, 0.08f, 0.3f, 0.7f, 1.0f);
                return (0.16f * share, 0.035f * share * MathF.Sin(cue.Age * 46f));
            }
        return default;
    }

    /// <summary>How much of a weather a move called is still there on the way out of the battle, where the land's own comes back.</summary>
    private float LandStays => landPassing.Way == LandPassage.Out ? 1f - landPassing.Share : 1f;

    /// <summary>Whether a weather of the battle's is one a move called, and not the land's own going on.</summary>
    private static bool LandCallsIt(BattleLand on, BattleWeather weather) =>
        weather != BattleWeather.None && (on.WeatherGone || !SameSky(weather, Weathers.InBattle(on.Weather)));

    /// <summary>How much of the land's own weather still falls: all of it until a move puts it away, over a second; back again on the way out.</summary>
    private float LandOwnWeather(BattleLand on) => !on.WeatherGone ? 1f : MathF.Max(1f - Math.Clamp(landTime - on.WeatherWent, 0f, 1f), 1f - LandStays);

    /// <summary>The land's light under a battle's weather: the open world's own under the same one, the harsh sun's half as strong as on a stage, where nothing is as bright as a beach.</summary>
    private static LightRig LandUnder(LightRig rig, BattleWeather weather, float share)
    {
        share = Math.Clamp(share, 0f, 1f);
        if (weather == BattleWeather.None || share <= 0f) return rig;
        var field = Weathers.FromBattle(weather);
        if (field != FieldWeather.Clear)
        {
            rig = LightRig.Lerp(rig, OpenLook.Weathered(rig, field), share);
            // (the open world's snow falls on a bright day too; what a move calls darkens the sky it came out of)
            return weather is BattleWeather.Hail or BattleWeather.Snow ? ArtLook.InBattleWeather(rig, weather, share * 0.6f) : rig;
        }
        float most = weather switch { BattleWeather.Sun => 0.5f, BattleWeather.HarshSun => 0.8f, _ => 1f };
        return ArtLook.InBattleWeather(rig, weather, share * most);
    }
}
