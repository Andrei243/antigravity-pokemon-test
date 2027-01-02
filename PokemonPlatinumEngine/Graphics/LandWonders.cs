using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the sixth batch's moves bring over the land (plan 50 · IP10), beside their recipes, which were drawn for a
/// platform: what is swung and what flies out of the hand, blades out of the ground, a ball as large as somebody, a
/// column, dragons of light, a dome that breaks out. Pure in the act and the battle's clock, in the battle's own space
/// but for the solids, which are the world's. GPU-free.
/// </summary>
internal static class LandWonders
{
    private static BattleSide Other(BattleSide side) => side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
    private static float Smooth(float a, float b, float x) => BattleActor.Smooth(a, b, x);

    /// <summary>Where the blow lands on the ground: the foe's feet, or beside them where it missed.</summary>
    private static Vector3 Spot(BodyAct act, FxPlaces places)
    {
        var foe = Other(act.Side);
        return (places.Feet(foe, 0) + (act.Lands ? Vector3.Zero : BattleActor.Across(act.Side) * (places.HalfWidth(foe, 0) + 1.2f))) with { Y = BattleFrame.Floor };
    }

    // ------------------------------------------------------------------ the solids

    /// <summary>The blades of a row that are no steel: the rock Stone Edge drives up, and ice.</summary>
    public const int RockBlade = 8, IceBlade = 32;

    /// <summary>Everything solid of an act at a moment, in the world.</summary>
    public static void Solids(BodyAct act, float time, in ActorBody body, ActorSize me, FxPlaces places, BattleFrame frame, List<LandSolid> things)
    {
        if (act.Stage is not { } stage) return;
        if (stage.Wields > 0) Wielded(act, time, body, me, frame, things);
        if (stage.Flies is { } what) Flying(act, what, time, places, frame, things);
        if (stage.Ranks is { } blade) Ranked(act, blade, time, places, frame, things);
    }

    // (a shape's own length is along its upright: turned over by so much, then round to the way it goes)
    private static LandSolid Along(int shape, Vector3 at, Vector3 way, float size) => new(shape, at, size, MathF.Atan2(way.X, way.Z), MathF.Acos(Math.Clamp(way.Y, -1f, 1f)));

    /// <summary>A weapon in both hands: grown as its user sets off, carried back over the shoulder and brought down with the blow.</summary>
    private static void Wielded(BodyAct act, float time, in ActorBody body, ActorSize me, BattleFrame frame, List<LandSolid> things)
    {
        if (body.Hidden) return;
        float grown = Smooth(act.Start, act.Start + 0.22f, time) * (1f - Smooth(act.LastBlow + 0.38f, act.LastBlow + 0.6f, time));
        if (grown <= 0.02f) return;
        // (carried back until the limb is wound up, over the head, and down past the level as it lands)
        float u = body.Blow, angle = u <= 0f ? -1f : u < 0.5f ? -1f + 3f * u * u * u * 8f : 2f + 0.3f * Smooth(0.5f, 0.8f, u);
        if (u <= 0f && time > act.LastBlow) angle = 2.3f;
        var toward = BattleActor.Toward(act.Side);
        var grip = body.Feet + Vector3.UnitY * me.Tall * 0.62f + toward * me.Tall * 0.26f + BattleActor.Across(act.Side) * me.HalfWidth * 0.3f;
        var way = frame.Way(Vector3.UnitY * MathF.Cos(angle) + toward * MathF.Sin(angle));
        things.Add(Along(act.Stage!.Wields, frame.World(grip), Vector3.Normalize(way), act.Stage.Long * me.Tall * grown));
    }

    /// <summary>When each of a volley strikes.</summary>
    private static float Strikes(BodyAct act, Volley what, int i) => act.Blow + (what.Count == 0 ? i * act.Between : i == 0 ? 0f : 0.035f * i);

    private static void Flying(BodyAct act, Volley what, float time, FxPlaces places, BattleFrame frame, List<LandSolid> things)
    {
        int count = what.Count > 0 ? what.Count : act.Blows;
        var (toward, across) = (BattleActor.Toward(act.Side), BattleActor.Across(act.Side));
        var foe = Other(act.Side);
        float tall = places.Height(act.Side, 0), theirs = places.Height(foe, 0), wide = places.HalfWidth(foe, 0);
        for (int i = 0; i < count; i++)
        {
            float lands = Strikes(act, what, i), leaves = lands - 0.4f, waits = leaves - 0.22f, side = i % 2 == 0 ? 1f : -1f;
            if (time < waits || time > lands + (what.Sticks && act.Lands ? 0.55f : 0.02f)) continue;
            var from = places.Feet(act.Side, 0) + Vector3.UnitY * tall * 0.72f + toward * tall * 0.35f + across * side * (count == 1 ? 0f : tall * (0.16f + 0.2f * Fx.Rand(act.Seed, i, 401)));
            var to = places.Feet(foe, 0) + Vector3.UnitY * theirs * (count == 1 ? 0.55f : 0.3f + 0.5f * Fx.Rand(act.Seed, i, 402)) + across * (count == 1 ? 0f : wide * 0.9f * (Fx.Rand(act.Seed, i, 403) - 0.5f)) + (act.Lands ? default : across * (wide + 0.9f));
            float u = Math.Clamp((time - leaves) / (lands - leaves), 0f, 1f), low = 0.05f * Vector3.Distance(from, to);
            Vector3 At(float k) => Vector3.Lerp(from, to, k) + Vector3.UnitY * low * 4f * k * (1f - k) + across * side * what.Bows * 4f * k * (1f - k) * (1f - 0.4f * k);
            var way = Vector3.Normalize(u < 0.98f ? At(u + 0.02f) - At(u) : At(1f) - At(0.98f));
            // (grown in the hand; and gone into what it struck)
            float size = what.Size * Smooth(waits, leaves, time) * (1f - Smooth(lands + 0.35f, lands + 0.55f, time)), deep = what.Sticks ? 0.25f * what.Size : 0f;
            if (act.Lands && u >= 1f) deep += 0.1f * what.Size;
            var (a, b) = (frame.World(At(u) - way * 0.2f), frame.World(At(u)));
            var on = Vector3.Normalize(b - a);
            // (an arrow's point is its foot)
            if (what.Shape == LandSolids.Arrow) things.Add(Along(what.Shape, b - on * (0.5f * size - deep), -on, size));
            else
            {
                float longIs = what.Shape is LandSolids.Spine or LandSolids.Crystal or LandSolids.Frost ? LandSolids.LanceLong : 1f;
                things.Add(Along(what.Shape, b - on * (0.5f * size - deep), on, size / longIs));
            }
        }
    }

    /// <summary>How many blades a row of them has: so many on the way, and the rest about the foe.</summary>
    public const int MostBlades = 18, OnTheWay = 9;

    /// <summary>One blade of a row: how far along the line and to its side it comes up, how much of the full height it has, and when.</summary>
    public static (float Along, float Aside, float Tall, float When) BladeOf(BodyAct act, int i, float length, float wide)
    {
        if (i < OnTheWay)
        {
            float k = (i + 0.6f) / OnTheWay;
            return (1.1f + (length - 2.2f - wide) * k, (i % 2 == 0 ? 0.45f : -0.45f) * (0.6f + 0.8f * Fx.Rand(act.Seed, i, 411)), 0.35f + 0.3f * k + 0.2f * Fx.Rand(act.Seed, i, 412), act.Start + 0.24f + (act.Blow - act.Start - 0.28f) * k);
        }
        float a = (i - OnTheWay) * MathF.Tau / (MostBlades - OnTheWay) + 0.3f * Fx.Rand(act.Seed, i, 413), round = wide + 0.35f + 0.25f * Fx.Rand(act.Seed, i, 414);
        float miss = act.Lands ? 0f : wide + 1.2f;
        // (low on the side it is seen from, or nobody would see whom they close in)
        return (length + MathF.Sin(a) * round, MathF.Cos(a) * round + miss, (0.75f + 0.25f * Fx.Rand(act.Seed, i, 415)) * (1f - 0.45f * MathF.Max(0f, -MathF.Sin(a))), act.Blow - 0.04f + 0.012f * (i - OnTheWay));
    }

    private static void Ranked(BodyAct act, int shape, float time, FxPlaces places, BattleFrame frame, List<LandSolid> things)
    {
        var (toward, across) = (BattleActor.Toward(act.Side), BattleActor.Across(act.Side));
        var home = frame.Feet(act.Side);
        for (int i = 0; i < MostBlades; i++)
        {
            var (along, aside, tall, when) = BladeOf(act, i, frame.Length, places.HalfWidth(Other(act.Side), 0));
            float up = Smooth(when, when + 0.1f, time) * (1f - Smooth(act.Home - 0.32f, act.Home - 0.04f, time));
            if (up <= 0.02f) continue;
            float size = act.Stage!.Tall * tall;
            var at = frame.World(home + toward * along + across * aside);
            things.Add(new LandSolid(shape, at with { Y = frame.Height(at.X, at.Z) - size * 1.15f * (1f - up) }, size, i * 1.9f, 0.16f * (Fx.Rand(act.Seed, i, 416) - 0.5f)));
        }
    }

    // ------------------------------------------------------------------ the effects

    public static void Emit(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (act.Stage is not { } stage) return;
        if (stage.Ball is { } ball) Ball(act, ball, time, places, fx);
        if (stage.Spouts > 0f) Column(act, stage.Spouts, time, places, fx);
        if (stage.Dragons > 0) Dragons(act, stage.Dragons, time, places, fx);
        if (stage.Dome > 0f) Dome(act, stage.Dome, time, places, fx);
    }

    /// <summary>What a type's matter is drawn with: its shape, its dark, its body and its light. Matter first: light over a bright field is only white.</summary>
    private static (FxShape Shape, Color Dark, Color Main, Color Light) Matter(PokemonType type)
    {
        var c = MoveFx.ColorsOf(type);
        return type switch
        {
            PokemonType.Fire => (FxShape.Flame, new(196, 44, 14, 255), new(255, 112, 26, 255), new(255, 206, 92, 255)),
            PokemonType.Water => (FxShape.Drop, c.Dark, c.Main, c.Light),
            PokemonType.Grass => (FxShape.Leaf, c.Dark, c.Main, c.Light),
            PokemonType.Ice => (FxShape.Shard, c.Dark, c.Main, c.Light),
            PokemonType.Poison => (FxShape.Bubble, c.Dark, c.Main, c.Light),
            PokemonType.Ground or PokemonType.Rock => (FxShape.Smoke, c.Dark, c.Main, c.Light),
            PokemonType.Ghost => (FxShape.Wisp, new(44, 24, 84, 255), c.Main, c.Light),
            PokemonType.Dark => (FxShape.Wisp, new(26, 14, 36, 255), new(84, 52, 104, 255), new(214, 92, 130, 255)),
            PokemonType.Dragon => (FxShape.Flame, c.Dark, c.Main, c.Light),
            PokemonType.Fairy => (FxShape.Star, c.Dark, c.Main, c.Light),
            PokemonType.Flying => (FxShape.Feather, c.Dark, c.Main, c.Light),
            PokemonType.Bug => (FxShape.Spore, c.Dark, c.Main, c.Light),
            PokemonType.Sound => (FxShape.Note, c.Dark, c.Main, c.Light),
            PokemonType.Normal => (FxShape.Star, new(206, 176, 110, 255), new(255, 230, 150, 255), c.Light),
            _ => (FxShape.Spark, c.Dark, c.Main, c.Light)
        };
    }

    private static void Ball(BodyAct act, Balled ball, float time, FxPlaces places, FxList fx)
    {
        float since = time - act.Blow, t = time - act.Start;
        var spot = Spot(act, places);
        var (shape, dark, main, light) = Matter(act.Type);
        float r = ball.Size * 0.5f, grown, share;
        Vector3 at;
        if (ball.Hangs)
        {
            grown = Smooth(-0.3f, 0.1f, since);
            share = grown * (1f - Smooth(0.55f, 0.78f, since));
            at = spot + Vector3.UnitY * (places.Height(Other(act.Side), 0) + r * 1.15f);
            r *= 1f - 0.9f * Smooth(0.5f, 0.78f, since);
        }
        else if (ball.Falls)
        {
            float u = Math.Clamp(1f + since / 0.6f, 0f, 1f);
            if (since < -0.6f || since > 0.1f) return;
            (grown, share) = (Smooth(0f, 0.2f, u), 1f - Smooth(0f, 0.1f, since));
            at = spot - BattleActor.Toward(act.Side) * 3.2f * (1f - u) + Vector3.UnitY * (r * 0.75f + 7f * (1f - u * u));
        }
        else
        {
            // Gathered over its user's head, and thrown from there
            float leaves = act.Blow - 0.34f, u = Math.Clamp((time - leaves) / 0.34f, 0f, 1f);
            if (t < 0.05f || since > 0.1f) return;
            (grown, share) = (Smooth(act.Start + 0.05f, leaves, time), 1f - Smooth(0f, 0.1f, since));
            at = Vector3.Lerp(places.Feet(act.Side, 0) + Vector3.UnitY * (places.Height(act.Side, 0) + r * 0.9f * grown), spot + Vector3.UnitY * r * 0.75f, u) + Vector3.UnitY * 1.1f * 4f * u * (1f - u);
        }
        r *= MathF.Max(0.05f, grown);
        if (share <= 0.02f) return;
        // Its dark for a rim, its body, its heart, and what it is of turning all over it
        fx.Sprite(FxShape.Glow, at, r * 2.1f, Fx.Fade(main, 0.5f * share), ball.Hangs ? FxBlend.Alpha : FxBlend.Add, depth: true);
        fx.Sprite(FxShape.Dot, at, r * 1.08f, Fx.Fade(dark, share), FxBlend.Alpha, depth: true);
        if (ball.Hangs) fx.Sprite(FxShape.Swirl, at, r * 1.5f, Fx.Fade(light, 0.9f * share), FxBlend.Alpha, time * 7f, depth: true);
        else
        {
            fx.Sprite(FxShape.Dot, at, r * 0.96f, Fx.Fade(main, share), FxBlend.Alpha);
            fx.Sprite(FxShape.Glow, at + Vector3.UnitY * r * 0.15f, r * 0.95f, Fx.Fade(light, share), FxBlend.Alpha);
        }
        for (int i = 0; i < 34; i++)
        {
            float y = 1f - 2f * (i + 0.5f) / 34f, a = i * 2.399f + time * (ball.Hangs ? 5f : 3f), flat = MathF.Sqrt(1f - y * y);
            var out_ = new Vector3(MathF.Cos(a) * flat, y, MathF.Sin(a) * flat);
            // (what hangs takes in what it can reach)
            float far = ball.Hangs ? 2.6f - 1.7f * ((time * 1.6f + Fx.Rand(act.Seed, i, 421)) % 1f) : 0.95f + 0.12f * MathF.Sin(time * 17f + i);
            fx.Sprite(shape, at + out_ * r * far, r * (shape is FxShape.Flame or FxShape.Smoke ? 0.5f : 0.3f) * (ball.Hangs ? 0.7f : 1f), Fx.Fade(i % 3 == 0 ? light : i % 3 == 1 ? main : dark, 0.9f * share), FxBlend.Alpha, shape == FxShape.Flame ? 0f : a, depth: true);
        }
        if (!ball.Falls || ball.Hangs) return;
        for (int i = 1; i <= 8; i++)
            fx.Sprite(shape is FxShape.Flame ? FxShape.Flame : FxShape.Smoke, at + (Vector3.UnitY * 1.6f - BattleActor.Toward(act.Side) * 0.6f) * (r * 0.4f * i), r * (1f - 0.09f * i), Fx.Fade(i % 2 == 0 ? main : dark, 0.6f * share * (1f - i / 9f)), FxBlend.Alpha, i, depth: true);
    }

    private static void Column(BodyAct act, float high, float time, FxPlaces places, FxList fx)
    {
        float since = time - act.Blow, share = Smooth(-0.1f, 0.06f, since) * (1f - Smooth(0.5f, 0.8f, since));
        if (share <= 0.02f) return;
        var spot = Spot(act, places);
        var (shape, dark, main, light) = Matter(act.Type);
        float wide = places.HalfWidth(Other(act.Side), 0) * 0.9f + 0.2f, tall = high * Smooth(-0.1f, 0.14f, since);
        bool ray = act.Type is PokemonType.Psychic or PokemonType.Electric or PokemonType.Fairy or PokemonType.Normal or PokemonType.Steel;
        if (ray)
        {
            // A pillar of light: its colour broad, its heart pale
            var line = new[] { spot, spot + Vector3.UnitY * tall * 0.5f, spot + Vector3.UnitY * tall };
            fx.Ribbon(line, wide * 1.7f, Fx.Fade(main, 0.6f * share), FxBlend.Alpha, depth: true);
            fx.Ribbon(line, wide * 0.9f, Fx.Fade(light, 0.8f * share), FxBlend.Alpha, depth: true);
        }
        for (int i = 0; i < 64; i++)
        {
            // Up, each at its own pace, out at the top and over
            float u = (Fx.Rand(act.Seed, i, 431) + time * 1.9f) % 1f, a = i * 2.399f + time * 3f, over = Smooth(0.72f, 1f, u);
            var at = spot + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * wide * (0.35f + 0.65f * Fx.Rand(act.Seed, i, 432) + 1.5f * over) + Vector3.UnitY * (tall * (u - 0.22f * over) + 0.05f);
            float size = (shape is FxShape.Flame ? 0.5f : ray ? 0.22f : 0.2f) * (0.7f + 0.6f * Fx.Rand(act.Seed, i, 433)) * (1f - 0.35f * u);
            var tone = i % 3 == 0 ? light : i % 3 == 1 ? main : dark;
            if (!ray && i % 2 == 0) fx.Streak(FxShape.Smoke, at, Vector3.UnitY, size * 1.5f, 2.4f, Fx.Fade(tone, 0.6f * share), FxBlend.Alpha, depth: true);
            else fx.Sprite(shape, at, size, Fx.Fade(tone, 0.95f * share * MathF.Min(1f, (1f - u) * 4f)), FxBlend.Alpha, shape == FxShape.Flame ? 0f : a, depth: true);
        }
        fx.Sprite(FxShape.Glow, spot + Vector3.UnitY * tall * 0.4f, wide * 2.4f, Fx.Fade(main, 0.35f * share));
    }

    /// <summary>A serpent's long body of its type's light: over the land in a wave, and once and a half about the foe, going up it.</summary>
    private static void Dragons(BodyAct act, int count, float time, FxPlaces places, FxList fx)
    {
        var (toward, across) = (BattleActor.Toward(act.Side), BattleActor.Across(act.Side));
        var spot = Spot(act, places);
        var foe = Other(act.Side);
        float theirs = places.Height(foe, 0), round = places.HalfWidth(foe, 0) + 0.45f, since = time - act.Blow;
        var from = places.Feet(act.Side, 0) + Vector3.UnitY * places.Height(act.Side, 0) * 0.7f + toward * places.Height(act.Side, 0) * 0.4f;
        float length = Vector3.Distance(from, spot), share = Smooth(-0.5f, -0.38f, since) * (1f - Smooth(0.45f, 0.72f, since));
        if (share <= 0.02f) return;
        var (_, dark, main, light) = Matter(act.Type);
        if (act.Type == PokemonType.Dragon) main = Fx.Mix(main, dark, 0.35f);
        for (int d = 0; d < count; d++)
        {
            float phase = d * MathF.Tau / count, sign = d % 2 == 0 ? 1f : -1f;
            // Where its head is when it has gone so many metres
            Vector3 At(float s)
            {
                if (s < length - round)
                {
                    // (its swings die out as it comes to the ring it winds round the foe)
                    float k = s / (length - round), swings = 1f - k * k * k;
                    return Vector3.Lerp(from, spot - toward * round + Vector3.UnitY * theirs * 0.3f, k) + (across * (sign * (0.35f + 0.5f * (count > 1 ? 1f : 0.4f)) * MathF.Sin(k * 6.5f)) + Vector3.UnitY * (0.35f * MathF.Sin(k * 9f + phase) + 0.3f)) * swings;
                }
                float a = (s - length + round) / round * 0.9f;
                return spot + (-toward * MathF.Cos(a) + across * sign * MathF.Sin(a)) * round + Vector3.UnitY * (theirs * 0.3f + 0.16f * a * theirs);
            }
            float head = (since + 0.5f) / 0.5f * length, body = 4.4f;
            const int beads = 17;
            var line = new Vector3[beads];
            for (int i = 0; i < beads; i++) line[i] = At(MathF.Max(0f, head - body * i / (beads - 1f)));
            fx.Ribbon(line, 0.8f, Fx.Fade(dark, share), FxBlend.Alpha, depth: true);
            fx.Ribbon(line, 0.56f, Fx.Fade(main, share), FxBlend.Alpha, depth: true);
            fx.Ribbon(line[..11], 0.1f, Fx.Fade(light, share), FxBlend.Alpha, depth: true);
            var way = At(head + 0.1f) - At(head);
            if (way.LengthSquared() < 1e-6f) way = toward;
            way = Vector3.Normalize(way);
            var (side, up) = Fx.Frame(way);
            // A snout, a pair of horns laid back, a mane of its own fire
            fx.Streak(FxShape.Dot, line[0], way, 0.42f, 1.6f, Fx.Fade(main, share), FxBlend.Alpha, depth: true);
            fx.Sprite(FxShape.Dot, line[0] + way * 0.2f + Vector3.UnitY * 0.16f, 0.09f, Fx.Fade(light, share), FxBlend.Alpha);
            foreach (float s in stackalloc[] { -1f, 1f })
                fx.Streak(FxShape.Shard, line[0] - way * 0.3f + side * s * 0.24f + Vector3.UnitY * 0.34f, -way + Vector3.UnitY * 0.5f + side * s * 0.3f, 0.15f, 3f, Fx.Fade(light, share), FxBlend.Alpha, depth: true);
            for (int i = 1; i < beads; i++)
                fx.Sprite(FxShape.Flame, line[i] + Vector3.UnitY * 0.15f, 0.25f * (1f - 0.6f * i / beads), Fx.Fade(i % 2 == 0 ? main : light, 0.85f * share), FxBlend.Alpha, 0f, depth: true);
        }
    }

    private static void Dome(BodyAct act, float wide, float time, FxPlaces places, FxList fx)
    {
        float age = time - act.Blow + 0.03f;
        if (age is < 0f or > 0.75f) return;
        var at = act.Way == ActWay.Call ? places.Feet(act.Side, 0) with { Y = BattleFrame.Floor } : Spot(act, places);
        var (shape, dark, main, light) = Matter(act.Type);
        float out_ = Fx.EaseOut(MathF.Min(1f, age / 0.4f)), left = 1f - Smooth(0.35f, 0.75f, age);
        for (int i = 0; i < 52; i++)
        {
            float y = (i + 0.5f) / 52f, a = i * 2.399f, flat = MathF.Sqrt(1f - y * y);
            var way = new Vector3(MathF.Cos(a) * flat, y * 0.75f, MathF.Sin(a) * flat);
            var p = at + way * wide * (0.3f + 0.8f * out_) * (0.85f + 0.3f * Fx.Rand(act.Seed, i, 441)) + Vector3.UnitY * 0.15f;
            if (i % 2 == 0) fx.Sprite(FxShape.Smoke, p, wide * (0.2f + 0.16f * out_), Fx.Fade(i % 4 == 0 ? light : main, 0.42f * left), FxBlend.Alpha, a + age, depth: true);
            else fx.Sprite(shape, p, wide * (shape == FxShape.Flame ? 0.2f : 0.12f) * (0.8f + 0.5f * Fx.Rand(act.Seed, i, 442)), Fx.Fade(i % 3 == 0 ? light : i % 3 == 1 ? main : dark, left), FxBlend.Alpha, shape == FxShape.Flame ? 0f : a + age * 4f, depth: true);
        }
        fx.Sprite(FxShape.Glow, at + Vector3.UnitY * wide * 0.35f, wide * 1.5f, Fx.Fade(main, 0.5f * (1f - Smooth(0f, 0.35f, age))), FxBlend.Alpha);
    }
}
