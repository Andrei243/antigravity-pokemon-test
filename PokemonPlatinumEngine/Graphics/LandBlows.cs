using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the picture of a move takes from the body that plays it on the land (plan 50 · IP5; style guide, "Bodies that
/// really move"): which of its recipe's pictures the body's own limb stands for, what is turned about the foe to face
/// whoever looks, the bursts of the blows after the first, and what a <see cref="ActWay.Lash"/> reaches with. Pure in the
/// act and the battle's clock. GPU-free.
/// </summary>
internal static class LandBlows
{
    /// <summary>Whether a shape of a recipe is the stage's picture of the very limb that strikes here.</summary>
    public static bool StandsFor(BodyAct act, FxShape shape) => act.Stage?.Own == shape || act.Stage?.Without is { } without && Array.IndexOf(without, shape) >= 0 || act.Way switch
    {
        ActWay.Leap => shape is FxShape.Foot || act.Limb is LandBlow.Punch or LandBlow.Slam && shape is FxShape.Fist or FxShape.Palm,
        ActWay.Strike => act.Limb switch
        {
            LandBlow.Punch or LandBlow.Slam or LandBlow.Hold => shape is FxShape.Fist or FxShape.Palm,
            LandBlow.Claw => shape is FxShape.Palm,
            LandBlow.Kick => shape is FxShape.Foot,
            LandBlow.Horn => shape is FxShape.Horn or FxShape.Beak,
            _ => false
        },
        // (what is thrown here is solid: the picture of it is left to the stage)
        ActWay.Throw => act.Thrown switch
        {
            Thrown.Stones or Thrown.Spikes => shape is FxShape.Rock,
            Thrown.Snow => shape is FxShape.Rock or FxShape.Shard,
            Thrown.Clods => shape is FxShape.Drop,
            Thrown.Ice => shape is FxShape.Shard,
            Thrown.Seeds => shape is FxShape.Seed,
            Thrown.Apple => shape is FxShape.Orb or FxShape.Leaf,
            Thrown.Pins => shape is FxShape.Streak,
            _ => false
        },
        _ => false
    };

    /// <summary>
    /// Nothing happens to a foe nobody has come to yet: what a recipe has about it before the blow (the stage's user is
    /// upon it from the first moment) is left out while whoever strikes, or what it reaches with, is still on its way.
    /// </summary>
    public static void NotYet(BodyAct act, float age, FxPlaces places, FxList fx)
    {
        if (act.Way is not (ActWay.Strike or ActWay.Leap or ActWay.Lash) || age >= BattleAnimator.ImpactTime - 0.07f) return;
        Vector3 own = places.Body(act.Side, 0), foe = places.Body(act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player, 0);
        // (nor does anything run ahead of a runner: the stage's speed lines were drawn for a lunge that has arrived)
        var toward = BattleActor.Toward(act.Side);
        float ahead = act.Way == ActWay.Strike ? places.Height(act.Side, 0) * 0.45f : float.MaxValue;
        bool AtTheFoe(Vector3 p) => Vector3.DistanceSquared(p, foe) < Vector3.DistanceSquared(p, own) || Vector3.Dot(p - own, toward) > ahead;
        fx.Quads.RemoveAll(q => AtTheFoe(q.Center));
        fx.Ribbons.RemoveAll(r => AtTheFoe(r.Points[^1]) || AtTheFoe(r.Points[0]));
    }

    /// <summary>Whether what a recipe has at the foe is turned to the camera there.</summary>
    public static bool Faces(BodyAct act) => act.Way is ActWay.Strike or ActWay.Leap or ActWay.Lash || act.Stage is { Faces: true };

    /// <summary>A move cast on one's own side as if on the foe: its recipe draws there, or at both, what the stage's one line has at its user alone (IP7).</summary>
    public static EffectCue AtTheFoe(EffectCue cue) => new()
    {
        Kind = cue.Kind, Move = cue.Move, Type = cue.Type, Category = cue.Category, Terrain = cue.Terrain, FromSide = cue.FromSide, FromSlot = cue.FromSlot,
        ToSide = cue.FromSide == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player, Missed = cue.Missed, Blocked = cue.Blocked, Seed = cue.Seed, Age = cue.Age
    };

    /// <summary>The bursts of the blows after the first, each a landing of the move's own type at its own moment.</summary>
    public static void Again(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (act.Blows < 2 || !act.Lands) return;
        var foe = act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        for (int k = 1; k < act.Blows; k++)
        {
            float age = time - (act.Blow + k * act.Between) + BattleAnimator.ImpactTime;
            if (age is < BattleAnimator.ImpactTime - 0.02f or > 1.1f) continue;
            MoveFx.Blow(new EffectCue { Kind = CueKind.Move, Move = act.Move, Type = act.Type, FromSide = act.Side, ToSide = foe, Age = age, Seed = act.Seed + k * 31 }, places, fx, 0.75f);
        }
    }

    /// <summary>What wraps a body on its way to its foe: its type's own matter, streaming back off it from the first step to the blow.</summary>
    public static void Wreath(BodyAct act, float time, in ActorBody body, ActorSize me, FxList fx)
    {
        if (act.Stage is not { Wreathed: true } || body.Hidden || act.Way is not (ActWay.Strike or ActWay.Leap)) return;
        float sets = act.Start + MoveStaging.Gather * 0.5f, share = BattleActor.Smooth(sets, sets + 0.2f, time) * (1f - BattleActor.Smooth(act.LastBlow, act.LastBlow + 0.25f, time));
        if (share <= 0.02f) return;
        var col = MoveFx.ColorsOf(act.Type);
        var (shape, blend, size) = act.Type switch
        {
            PokemonType.Fire => (FxShape.Flame, FxBlend.Add, 0.24f),
            PokemonType.Water => (FxShape.Drop, FxBlend.Alpha, 0.11f),
            PokemonType.Electric => (FxShape.Spark, FxBlend.Add, 0.16f),
            PokemonType.Ice => (FxShape.Shard, FxBlend.Alpha, 0.12f),
            PokemonType.Dragon => (FxShape.Flame, FxBlend.Add, 0.22f),
            PokemonType.Flying => (FxShape.Feather, FxBlend.Alpha, 0.1f),
            PokemonType.Poison => (FxShape.Bubble, FxBlend.Alpha, 0.15f),
            PokemonType.Dark or PokemonType.Ghost => (FxShape.Wisp, FxBlend.Alpha, 0.2f),
            PokemonType.Fairy => (FxShape.Star, FxBlend.Alpha, 0.13f),
            _ => (FxShape.Spark, FxBlend.Add, 0.12f)
        };
        var toward = BattleActor.Toward(act.Side);
        var across = BattleActor.Across(act.Side);
        float wide = MathF.Max(0.25f * me.Tall, me.HalfWidth), loops = time - act.Start;
        if (act.Stage.Rolls)
        {
            // A wheel of it round the one that rolls in it, and what it leaves behind it
            var middle = body.Feet + Vector3.UnitY * me.Tall * 0.5f;
            for (int i = 0; i < 30; i++)
            {
                float a = i % 24 * MathF.Tau / 24f - loops * 13f, rim = me.Tall * (0.62f + 0.06f * MathF.Sin(loops * 30f + i * 2.1f));
                var at = i < 24 ? middle + (Vector3.UnitY * MathF.Sin(a) + toward * MathF.Cos(a)) * rim + across * ((i % 2 - 0.5f) * wide * 0.5f)
                    : middle - toward * me.Tall * (0.5f + 0.25f * (i - 23)) - Vector3.UnitY * me.Tall * 0.38f;
                at.Y = MathF.Max(at.Y, body.Feet.Y + 0.04f);
                fx.Sprite(shape, at, me.Tall * size * (i < 24 ? 1.15f : 0.8f), Fx.Fade(i % 3 == 0 ? col.Light : col.Main, share * (i < 24 ? 0.95f : 0.6f)), blend, shape == FxShape.Flame ? a - MathF.PI / 2f : a, depth: true);
            }
            if (blend == FxBlend.Add) fx.Sprite(FxShape.Glow, middle, me.Tall * 0.9f, Fx.Fade(col.Main, 0.35f * share));
            return;
        }
        for (int i = 0; i < 30; i++)
        {
            // Each piece is torn off the front of the body and left behind it
            float u = (loops * 2.6f + Fx.Rand(act.Seed, i, 81)) % 1f, a = Fx.Rand(act.Seed, i, 82) * MathF.Tau;
            float off = (0.75f + 0.45f * u) * (act.Type == PokemonType.Water ? 1.05f : 1f);
            var at = body.Feet + Vector3.UnitY * me.Tall * (0.5f + 0.5f * off * MathF.Sin(a)) + across * (MathF.Cos(a) * wide * off) + toward * (me.Tall * (0.65f - 1.7f * u));
            if (at.Y < body.Feet.Y + 0.04f) at.Y = body.Feet.Y + 0.04f;
            fx.Sprite(shape, at, me.Tall * size * (1.2f - 0.7f * u), Fx.Fade(blend == FxBlend.Alpha ? (i % 3 == 0 ? Color.White : Fx.Mix(col.Main, col.Light, 0.35f)) : Fx.Mix(i % 3 == 0 ? col.Light : col.Main, col.Dark, u * 0.6f), share * MathF.Min(1f, (1f - u) * 2.2f)), blend, shape == FxShape.Flame ? 0f : a + u * 5f, depth: true);
            if (i % 5 == 0) fx.Streak(FxShape.Streak, at, toward, me.Tall * 0.05f, 6f, Fx.Fade(col.Light, 0.6f * share * (1f - u)), FxBlend.Add, depth: true);
        }
        // Water stands before its swimmer in a bow of foam
        if (act.Type == PokemonType.Water)
            for (int i = 0; i < 9; i++)
            {
                float a = (i / 8f - 0.5f) * 2.5f, beat = 0.9f + 0.1f * MathF.Sin(time * 31f + i * 2f);
                fx.Sprite(FxShape.Smoke, body.Feet + Vector3.UnitY * me.Tall * (0.48f + 0.42f * MathF.Sin(a)) + toward * me.Tall * (0.42f * MathF.Cos(a) * beat), me.Tall * 0.26f * beat, Fx.Fade(i % 2 == 0 ? Color.White : Fx.Mix(col.Light, col.Main, 0.6f), 0.75f * share), FxBlend.Alpha, a, depth: true);
            }
        if (blend == FxBlend.Add) fx.Sprite(FxShape.Glow, body.Feet + Vector3.UnitY * me.Tall * 0.5f, me.Tall * 0.85f, Fx.Fade(col.Main, 0.35f * share));
    }

    /// <summary>A whirlwind that gathers before its user, goes over the land to the foe and stands about it as the blow lands: turning bands, wider the higher, and what it has picked up.</summary>
    public static void Funnel(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (act.Stage is not { Funnel: true }) return;
        // (one that shuts its foe in where it stands is a whirl of its own)
        if (act.Stage.Rooted)
        {
            LandWhirl.Emit(act, time, places, fx);
            return;
        }
        // (one that takes its foe into a whirl as it gets there has none before, IP8)
        float rises = act.Way == ActWay.Strike ? act.Blow - 0.3f : act.Start + 0.1f, share = BattleActor.Smooth(rises, rises + 0.3f, time) * (1f - BattleActor.Smooth(act.Blow + 0.45f, act.Blow + 0.95f, time));
        if (share <= 0.02f) return;
        var foe = act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        var from = places.Feet(act.Side, 0) + BattleActor.Toward(act.Side) * (places.Height(act.Side, 0) + 0.8f);
        var to = places.Feet(foe, 0) + (act.Lands ? Vector3.Zero : BattleActor.Across(act.Side) * 2.5f);
        var foot = Vector3.Lerp(from, to, BattleActor.Smooth(act.Start + 0.25f, act.Blow, time)) with { Y = BattleFrame.Floor };
        // (a whirlpool rises about the foe itself, and leaves its head out)
        bool pool = act.Type == PokemonType.Water;
        if (pool) foot = to with { Y = BattleFrame.Floor };
        float tall = pool ? 0.35f + 0.6f * places.Height(foe, 0) : 3.2f + 1.1f * places.Height(foe, 0), t = time - act.Start;
        var col = MoveFx.ColorsOf(act.Type);
        for (int i = 0; i < 84; i++)
        {
            float u = (i % 14 + 0.5f) / 14f, a = i * 1.047f + t * (11f - 4f * u) + u * 4f, wide = (0.35f + 1.5f * u * u + 0.35f * u) * (0.9f + 0.2f * Fx.Rand(act.Seed, i, 91));
            if (pool) wide = (0.45f + 0.3f * u) * places.Height(foe, 0) + places.HalfWidth(foe, 0) * 0.4f;
            // (its foot drags behind its head)
            var middle = foot + Vector3.UnitY * tall * u + new Vector3(MathF.Sin(t * 5f + u * 3f), 0f, MathF.Cos(t * 4.3f + u * 3f)) * 0.16f * u;
            var at = middle + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * wide;
            var along = new Vector3(-MathF.Sin(a), 0.12f, MathF.Cos(a));
            fx.Streak(FxShape.Smoke, at, along, pool ? 0.13f + 0.05f * u : 0.17f + 0.2f * u, 3.4f, Fx.Fade(Fx.Mix(col.Light, col.Main, Fx.Rand(act.Seed, i, 92)), (pool ? 0.55f : 0.34f) * share), FxBlend.Alpha, depth: true);
            if (pool && i % 4 == 0) fx.Sprite(FxShape.Drop, at + Vector3.UnitY * 0.1f, 0.09f, Fx.Fade(col.Light, 0.9f * share), FxBlend.Alpha, depth: true);
            else if (i % 4 == 0) fx.Sprite(act.Type == PokemonType.Fire ? FxShape.Ember : FxShape.Leaf, at + Vector3.UnitY * 0.1f, 0.1f, Fx.Fade(act.Type == PokemonType.Fire ? col.Light : new Color(118, 156, 74, 255), 0.9f * share), FxBlend.Alpha, a * 2f, depth: true);
        }
    }

    /// <summary>How long what reaches out takes to come to the foe, and to be drawn in again, seconds.</summary>
    public const float Out = 0.26f, In = 0.34f;

    private static (Color Main, Color Light, float Thick) LookOf(LashLook look, PokemonType type) => look switch
    {
        LashLook.Vine => (new Color(62, 132, 48, 255), new Color(150, 204, 92, 255), 0.075f),
        LashLook.Tongue => (new Color(226, 104, 138, 255), new Color(255, 176, 196, 255), 0.13f),
        LashLook.Thread => (new Color(232, 232, 226, 255), new Color(255, 255, 255, 255), 0.03f),
        LashLook.Whip => (MoveFx.ColorsOf(type).Main, MoveFx.ColorsOf(type).Light, 0.06f),
        LashLook.Sting => (MoveFx.ColorsOf(type).Dark, MoveFx.ColorsOf(type).Main, 0.05f),
        _ => (MoveFx.ColorsOf(type).Dark, MoveFx.ColorsOf(type).Light, 0.09f)
    };

    /// <summary>One that has come to its foe to lick it: a tongue out of its mouth, up the foe's side and in again (IP7).</summary>
    private static void Tongue(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        float t = time - act.Blow, reach = BattleActor.Smooth(-0.14f, -0.02f, t) * (1f - BattleActor.Smooth(act.Holds, act.Holds + 0.16f, t));
        if (reach <= 0.02f || !act.Lands) return;
        var foe = act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        var (main, light, _) = LookOf(LashLook.Tongue, act.Type);
        float tall = places.Height(act.Side, 0), theirs = places.Height(foe, 0), up = BattleActor.Smooth(-0.05f, act.Holds, t);
        var toward = BattleActor.Toward(act.Side);
        var from = places.Feet(act.Side, 0) + Vector3.UnitY * tall * 0.62f + toward * tall * 0.42f;
        // (on the side of it that is seen as well as the one it is licked on)
        var to = places.Feet(foe, 0) + Vector3.UnitY * theirs * (0.35f + 0.5f * up) - toward * places.HalfWidth(foe, 0) * 0.6f;
        var line = new Vector3[9];
        for (int i = 0; i < line.Length; i++)
        {
            float u = i / (line.Length - 1f) * reach;
            line[i] = Vector3.Lerp(from, to, u) - Vector3.UnitY * 0.12f * tall * MathF.Sin(u * MathF.PI);
        }
        float w = 0.1f * MathF.Max(0.6f, MathF.Sqrt(tall));
        fx.Ribbon(line, w * 1.4f, main, FxBlend.Alpha, FxShape.Beam);
        fx.Ribbon(line, w * 0.5f, light, FxBlend.Alpha, FxShape.Beam);
        fx.Sprite(FxShape.Dot, line[^1], w * 0.8f, main, FxBlend.Alpha);
    }

    /// <summary>
    /// What a lash reaches with: two vines (one tongue) out of the body, over the land to the foe in a curve that
    /// straightens as it cracks, and back in again. For several blows they go by turns.
    /// </summary>
    public static void Lashes(BodyAct act, float time, FxPlaces places, Vector3 across, FxList fx)
    {
        if (act is { Way: ActWay.Strike, Stage.Lash: LashLook.Tongue }) Tongue(act, time, places, fx);
        if (act.Way != ActWay.Lash) return;
        var foe = act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        var look = act.Stage?.Lash ?? LashLook.Vine;
        var (main, light, thick) = LookOf(look, act.Type);
        float tall = places.Height(act.Side, 0), theirs = places.Height(foe, 0);
        var from = places.Feet(act.Side, 0) + Vector3.UnitY * tall * (look == LashLook.Tongue ? 0.72f : 0.55f);
        var to = places.Body(foe, 0) + (act.Lands ? Vector3.Zero : across * (theirs + 0.6f));
        int strands = look is LashLook.Tongue or LashLook.Whip ? 1 : 2;
        for (int k = 0; k < Math.Max(act.Blows, 1); k++)
            for (int s = 0; s < strands; s++)
            {
                if (act.Blows > 1 && strands > 1 && (k & 1) != s) continue;
                float side = s == 0 ? 1f : -1f, t = time - (act.Blow + k * act.Between + (act.Blows > 1 ? 0f : s * 0.05f));
                if (t < -Out || t > In) continue;
                float reach = t < 0f ? 1f - (t / Out) * (t / Out) : 1f - BattleActor.Smooth(0.08f, In, t);
                if (reach <= 0.02f) continue;
                // (cracked like a whip: a wave that runs out along it and is gone as it lands)
                float swing = side * (0.32f * (1f - reach) + 0.12f) * Vector3.Distance(from, to), wave = t < 0f ? -t / Out : 0.35f * t / In;
                const int points = 15;
                var line = new Vector3[points];
                var root = from + across * side * places.HalfWidth(act.Side, 0) * 0.55f;
                for (int i = 0; i < points; i++)
                {
                    float u = i / (points - 1f), bow = MathF.Sin(u * MathF.PI);
                    line[i] = Vector3.Lerp(root, to, u * reach) + across * (swing * bow * (1f - 0.6f * reach) + 0.35f * wave * MathF.Sin(u * 9f - t * 26f) * u)
                        + Vector3.UnitY * (0.35f * bow * (0.4f + wave) + 0.12f * wave * MathF.Sin(u * 11f - t * 22f));
                }
                float w = thick * 1.9f * MathF.Max(0.6f, MathF.Sqrt(tall)) * (act.Stage?.Size ?? 1f);
                fx.Ribbon(line, w * 1.5f, Fx.Fade(main, 1f), FxBlend.Alpha, FxShape.Beam, depth: true);
                fx.Ribbon(line, w * 0.6f, Fx.Fade(light, 0.95f), FxBlend.Alpha, FxShape.Beam, depth: true);
                fx.Sprite(look == LashLook.Vine ? FxShape.Leaf : FxShape.Dot, line[^1], w * (look == LashLook.Vine ? 2.4f : 1.1f), light, FxBlend.Alpha, t * 12f, depth: true);
                if (look == LashLook.Whip && act.Type == PokemonType.Fire)
                    for (int i = 2; i < points; i++) fx.Sprite(FxShape.Flame, line[i] + Vector3.UnitY * w * 0.9f, w * (1.5f + Fx.Rand(act.Seed, i, 84)), Fx.Fade(i % 2 == 0 ? main : light, 0.9f), depth: true);
            }
    }
}
