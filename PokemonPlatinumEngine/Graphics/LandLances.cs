using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the fourth batch's moves send over the land or bring up out of it (plan 50 · IP8), beside or in place of their
/// type's template: a lance that flies and stands in its foe, what is drained going home, a sheet of sparks or stars
/// coming down, roots that close over a foe, a low cloud that rolls up to it. Pure in the act and the battle's clock, in
/// the battle's own space. GPU-free.
/// </summary>
internal static class LandLances
{
    /// <summary>When a lance leaves its user's hand after it sets off, how long it is beside the length of its user, and how long it stands in the foe, seconds.</summary>
    public const float Leaves = 0.36f, Stands = 0.45f;

    private static BattleSide Other(BattleSide side) => side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;

    public static void Emit(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (act.Stage is not { } stage) return;
        if (stage.Lance) Flight(act, time, places, fx);
        if (stage.Anchor) Anchored(act, time, places, fx);
        if (stage.Drains && act.Lands) Drained(act, time, places, fx);
        if (stage.Pours) Poured(act, time, places, fx);
        if (stage.Roots) Rooted(act, time, places, fx);
        if (stage.Veils) Veil(act, time, places, fx);
    }

    /// <summary>Where a lance is at a moment: its tip, the way it points, how long it is and how much of it there is; null for nowhere.</summary>
    internal static (Vector3 Tip, Vector3 Way, float Long, float Share)? LanceAt(BodyAct act, float time, FxPlaces places)
    {
        float lets = act.Start + Leaves, t = time - lets, flies = MathF.Max(0.1f, act.Blow - lets);
        if (time < act.Start + 0.1f || time > act.Blow + Stands + 0.25f) return null;
        float tall = places.Height(act.Side, 0), size = 1.5f + 0.6f * MathF.Min(2f, tall);
        var toward = BattleActor.Toward(act.Side);
        var hand = places.Feet(act.Side, 0) + Vector3.UnitY * tall * 1.02f + BattleActor.Across(act.Side) * tall * 0.3f;
        var to = places.Body(Other(act.Side), 0) + (act.Lands ? Vector3.Zero : BattleActor.Across(act.Side) * (places.Height(Other(act.Side), 0) + 0.8f));
        var from = hand + toward * size * 0.5f;
        if (t < 0f)
        {
            // Grown in the hand, held level
            float grown = BattleActor.Smooth(0.1f, Leaves - 0.06f, time - act.Start);
            return (hand + toward * size * (0.5f * grown - 0.2f), Vector3.Normalize(to - from), size * MathF.Max(0.15f, grown), grown);
        }
        float u = MathF.Min(1f, t / flies), arc = 0.1f * Vector3.Distance(from, to);
        var at = Vector3.Lerp(from - toward * size * 0.2f, to, u) + Vector3.UnitY * arc * 4f * u * (1f - u);
        var way = Vector3.Normalize((to - from) / flies + Vector3.UnitY * arc * 4f * (1f - 2f * u) / flies);
        // (a third of it in the foe)
        float deep = act.Lands ? 0.3f * size * BattleActor.Smooth(0.82f, 1f, u) : 0f;
        return (at + way * deep, way, size, 1f - BattleActor.Smooth(act.Blow + Stands - 0.1f, act.Blow + Stands + 0.25f, time));
    }

    /// <summary>The solid a lance is, of the types whose matter is: stone, ice, a spine; −1 for one of light or fire.</summary>
    internal static int SolidOf(PokemonType type) => type switch { PokemonType.Rock => LandSolids.Crystal, PokemonType.Ice => LandSolids.Frost, PokemonType.Poison => LandSolids.Spine, _ => -1 };

    /// <summary>A solid lance among the land's own solids, in the world.</summary>
    public static void Solid(BodyAct act, float time, FxPlaces places, BattleFrame frame, List<LandSolid> things)
    {
        if (act.Stage is not { Lance: true } || SolidOf(act.Type) is not (>= 0 and var shape) || LanceAt(act, time, places) is not { Share: > 0.05f } lance) return;
        // (the shape is five and a half of its own sizes long, about its middle, along its upright)
        var (a, b) = (frame.World(lance.Tip - lance.Way * lance.Long), frame.World(lance.Tip));
        var way = Vector3.Normalize(b - a);
        float size = lance.Long / LandSolids.LanceLong * (0.4f + 0.6f * lance.Share);
        things.Add(new LandSolid(shape, (a + b) / 2f, size, MathF.Atan2(way.X, way.Z), MathF.Acos(Math.Clamp(way.Y, -1f, 1f))));
    }

    private static void Flight(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (LanceAt(act, time, places) is not { } lance || lance.Share <= 0.02f) return;
        var col = MoveFx.ColorsOf(act.Type);
        bool solid = SolidOf(act.Type) >= 0, flying = time > act.Start + Leaves && time < act.Blow;
        var tail = lance.Tip - lance.Way * lance.Long;
        float share = lance.Share, wide = 0.036f * lance.Long;
        if (!solid)
        {
            // Its heart is pale and its rim its type's own: matter first, or over a bright field it is only white
            var line = new Vector3[7];
            for (int i = 0; i < 7; i++)
            {
                float u = i / 6f;
                line[i] = Vector3.Lerp(tail, lance.Tip, u);
                if (act.Type == PokemonType.Electric && i is > 0 and < 6) line[i] += (Vector3.UnitY * MathF.Sin(i * 2.6f + time * 61f) + BattleActor.Across(act.Side) * MathF.Cos(i * 3.1f + time * 47f)) * wide * 0.9f;
            }
            fx.Ribbon(line, wide * 2.5f, Fx.Fade(col.Main, 0.95f * share), FxBlend.Alpha, depth: true);
            fx.Ribbon(line, wide * 1.1f, Fx.Fade(col.Light, share), FxBlend.Alpha, depth: true);
            fx.Streak(FxShape.Shard, lance.Tip, lance.Way, wide * 2.4f, 2.2f, Fx.Fade(col.Main, share), FxBlend.Alpha, depth: true);
        }
        var shape = act.Type switch
        {
            PokemonType.Fire => FxShape.Flame, PokemonType.Grass => FxShape.Leaf, PokemonType.Ice => FxShape.Snowflake, PokemonType.Poison => FxShape.Drop, PokemonType.Steel => FxShape.Shard, _ => FxShape.Spark
        };
        var (side, up) = Fx.Frame(lance.Way);
        for (int i = 0; i < 20; i++)
        {
            // Wound about the shaft, and torn off behind it while it flies
            float u = (i + 0.5f) / 20f, a = i * 2.1f + time * 15f, back = flying ? lance.Long * 0.9f * Fx.Rand(act.Seed, i, 171) : 0f;
            var at = Vector3.Lerp(tail, lance.Tip, u) + (side * MathF.Cos(a) + up * MathF.Sin(a)) * wide * (solid ? 2.2f : 1.7f) - lance.Way * back;
            fx.Sprite(shape, at, wide * (solid ? 0.55f : 1f) * (1.5f + 1.1f * Fx.Rand(act.Seed, i, 172)), Fx.Fade(i % 3 == 0 ? col.Light : col.Main, (solid ? 0.55f : 0.85f) * share * (1f - 0.5f * back / lance.Long)), FxBlend.Alpha, a, depth: true);
        }
        fx.Sprite(FxShape.Glow, lance.Tip, wide * 5f, Fx.Fade(col.Main, 0.4f * share));
    }

    /// <summary>An anchor of iron at the end of a chain that runs out of its user's hand, its flukes into the foe.</summary>
    private static void Anchored(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (LanceAt(act, time, places) is not { Share: > 0.02f } at) return;
        Color iron = new(112, 122, 142, 255), lit = new(198, 208, 224, 255);
        float share = at.Share, big = 0.45f * at.Long;
        var up = Vector3.Normalize(Vector3.UnitY - at.Way * Vector3.Dot(Vector3.UnitY, at.Way));
        Vector3 crown = at.Tip, ring = crown - at.Way * big;
        void Bar(float w, params Vector3[] line)
        {
            fx.Ribbon(line, w, Fx.Fade(iron, share), FxBlend.Alpha, depth: true);
            fx.Ribbon(line, w * 0.4f, Fx.Fade(lit, share), FxBlend.Alpha, depth: true);
        }
        Bar(0.1f * big, ring, crown);
        Bar(0.08f * big, ring + at.Way * big * 0.2f + up * big * 0.28f, ring + at.Way * big * 0.2f - up * big * 0.28f);
        var flukes = new Vector3[9];
        for (int i = 0; i < 9; i++)
        {
            float a = (i / 8f - 0.5f) * 2.7f;
            flukes[i] = crown - at.Way * big * 0.42f * (1f - MathF.Cos(a)) + up * big * 0.46f * MathF.Sin(a);
        }
        Bar(0.12f * big, flukes);
        foreach (int end in stackalloc[] { 0, 8 }) fx.Streak(FxShape.Shard, flukes[end], flukes[end] - flukes[end == 0 ? 1 : 7], 0.12f * big, 1.6f, Fx.Fade(iron, share), FxBlend.Alpha, depth: true);
        // The chain hangs between the hand and the ring, tighter as it runs out
        var hand = places.Feet(act.Side, 0) + Vector3.UnitY * places.Height(act.Side, 0) * 0.7f + BattleActor.Across(act.Side) * places.Height(act.Side, 0) * 0.3f;
        float length = Vector3.Distance(hand, ring), sag = 0.07f * length;
        Vector3 Hangs(float u) => Vector3.Lerp(hand, ring, u) - Vector3.UnitY * sag * 4f * u * (1f - u);
        var run = new Vector3[13];
        for (int i = 0; i < 13; i++) run[i] = Hangs(i / 12f);
        fx.Ribbon(run, 0.05f, Fx.Fade(iron, share), FxBlend.Alpha, depth: true);
        int links = Math.Clamp((int)(length / 0.16f), 2, 50);
        for (int i = 0; i < links; i++) fx.Streak(FxShape.Dot, Hangs((i + 0.5f) / links), ring - hand, 0.055f, 1.5f, Fx.Fade(i % 2 == 0 ? lit : iron, share), FxBlend.Alpha, depth: true);
    }

    private static void Drained(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        float since = time - act.Blow - 0.06f;
        if (since is < 0f or > 0.85f) return;
        var col = MoveFx.ColorsOf(act.Type);
        Vector3 from = places.Body(Other(act.Side), 0), to = places.Body(act.Side, 0);
        for (int i = 0; i < 22; i++)
        {
            float t = (since - 0.3f * i / 22f) / 0.5f;
            if (t is <= 0f or >= 1f) continue;
            float a = Fx.Rand(act.Seed, i, 173) * MathF.Tau, bow = MathF.Sin(t * MathF.PI), eased = t * t * (3f - 2f * t);
            var at = Vector3.Lerp(from, to, eased) + Vector3.UnitY * bow * (0.5f + 0.35f * MathF.Sin(a)) + BattleActor.Across(act.Side) * (bow * 0.45f * MathF.Cos(a));
            float size = 0.1f * (0.7f + 0.6f * Fx.Rand(act.Seed, i, 174)) * MathF.Min(1f, 4f * MathF.Min(t, 1f - t));
            fx.Sprite(FxShape.Dot, at, size, Fx.Fade(col.Main, 0.95f), FxBlend.Alpha, depth: true);
            fx.Sprite(FxShape.Dot, at, size * 0.5f, col.Light, FxBlend.Alpha, depth: true);
        }
    }

    private static void Poured(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        float from = act.Blow - (act.Type == PokemonType.Electric ? 0.3f : 0.5f), share = BattleActor.Smooth(from, from + 0.1f, time) * (1f - BattleActor.Smooth(act.Blow + 0.35f, act.Blow + 0.65f, time));
        if (share <= 0.02f) return;
        var foe = Other(act.Side);
        var col = MoveFx.ColorsOf(act.Type);
        float h = places.Height(foe, 0), high = 2.4f + 1.3f * h, wide = places.HalfWidth(foe, 0) + 0.35f;
        var foot = (places.Feet(foe, 0) + (act.Lands ? Vector3.Zero : BattleActor.Across(act.Side) * (h + 0.8f))) with { Y = BattleFrame.Floor };
        bool stars = act.Type != PokemonType.Electric;
        for (int i = 0; i < 46; i++)
        {
            float speed = stars ? 1.9f : 3.1f, u = (Fx.Rand(act.Seed, i, 175) + (time - from) * speed) % 1f, a = i * 2.399f, r = wide * MathF.Sqrt((i + 0.5f) / 46f);
            // (what hasn't left the sky yet isn't there)
            if ((time - from) * speed < u - 0.05f) continue;
            var at = foot + new Vector3(MathF.Cos(a) * r, 0.05f + high * (1f - u * u), MathF.Sin(a) * r);
            var tone = i % 3 == 0 ? col.Light : col.Main;
            if (stars) fx.Sprite(i % 2 == 0 ? FxShape.Star : FxShape.Spark, at, 0.11f + 0.1f * Fx.Rand(act.Seed, i, 176), Fx.Fade(tone, share), FxBlend.Alpha, a + time * 4f, depth: true);
            else fx.Streak(FxShape.Streak, at, Vector3.UnitY, 0.07f, 7f, Fx.Fade(tone, share), i % 3 == 0 ? FxBlend.Add : FxBlend.Alpha, depth: true);
            if (!stars && u > 0.85f) fx.Sprite(FxShape.Spark, at with { Y = foot.Y + 0.1f }, 0.16f, Fx.Fade(col.Light, share), depth: true);
        }
    }

    private static void Rooted(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        float rises = act.Blow - 0.16f, out_ = BattleActor.Smooth(rises, rises + 0.24f, time) * (1f - BattleActor.Smooth(act.Blow + 0.5f, act.Blow + 0.78f, time));
        if (out_ <= 0.02f) return;
        var foe = Other(act.Side);
        float h = places.Height(foe, 0), round = places.HalfWidth(foe, 0) + 0.16f;
        var foot = (places.Feet(foe, 0) + (act.Lands ? Vector3.Zero : BattleActor.Across(act.Side) * (h + 0.8f))) with { Y = BattleFrame.Floor };
        Color bark = new(104, 74, 44, 255), pale = new(156, 118, 72, 255), leaf = MoveFx.ColorsOf(PokemonType.Grass).Main;
        const int roots = 7, points = 9;
        for (int r = 0; r < roots; r++)
        {
            float a = r * MathF.Tau / roots + 0.4f * Fx.Rand(act.Seed, r, 177), tall = h * (0.5f + 0.35f * Fx.Rand(act.Seed, r, 178)), turn = (r % 2 == 0 ? 1f : -1f) * (2.2f + Fx.Rand(act.Seed, r, 183));
            var line = new Vector3[points];
            for (int i = 0; i < points; i++)
            {
                // Out of the ground beside it, up and round it, its end drawn in over it
                float u = i / (points - 1f) * out_, b = a + turn * u * MathF.Sqrt(u), off = round * (1.4f - 0.75f * u) + 0.05f * MathF.Sin(i * 2.1f + r);
                line[i] = foot + new Vector3(MathF.Cos(b) * off, tall * MathF.Sin(u * 2.2f) - 0.08f, MathF.Sin(b) * off);
            }
            float w = 0.06f * MathF.Max(0.7f, MathF.Sqrt(h));
            // (thick at its foot and thin at its end)
            fx.Ribbon(line, w * 1.1f, bark, FxBlend.Alpha, depth: true);
            fx.Ribbon(line[..6], w * 2.1f, bark, FxBlend.Alpha, depth: true);
            fx.Ribbon(line[..6], w * 0.7f, pale, FxBlend.Alpha, depth: true);
            fx.Sprite(FxShape.Leaf, line[^1], w * 2.2f, leaf, FxBlend.Alpha, a * 3f, depth: true);
            fx.Sprite(FxShape.Leaf, line[points / 2], w * 1.8f, leaf, FxBlend.Alpha, a * 5f, depth: true);
        }
    }

    private static void Veil(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        float t = time - act.Start, length = Vector3.Distance(places.Feet(act.Side, 0), places.Feet(Other(act.Side), 0));
        float share = BattleActor.Smooth(0.12f, 0.35f, t) * (1f - BattleActor.Smooth(0.85f, 1.18f, t));
        if (share <= 0.02f) return;
        var col = MoveFx.ColorsOf(act.Type);
        // (a dark one is told from a shadow by its rim, a pale one from the sky by its foot)
        var (body, rim, mote) = act.Type switch
        {
            PokemonType.Ground => (new Color(206, 172, 112, 255), new Color(232, 208, 156, 255), FxShape.Dot),
            PokemonType.Ice => (new Color(206, 232, 248, 255), new Color(250, 253, 255, 255), FxShape.Snowflake),
            PokemonType.Dark => (new Color(58, 44, 72, 255), new Color(116, 86, 134, 255), FxShape.Wisp),
            PokemonType.Ghost => (new Color(108, 84, 168, 255), new Color(188, 170, 236, 255), FxShape.Wisp),
            _ => (col.Main, col.Light, FxShape.Bubble)
        };
        var toward = BattleActor.Toward(act.Side);
        var across = BattleActor.Across(act.Side);
        float h = places.Height(Other(act.Side), 0), front = length * BattleActor.Smooth(0.1f, 0.62f, t) + 0.6f;
        var home = places.Feet(act.Side, 0) with { Y = BattleFrame.Floor };
        for (int i = 0; i < 52; i++)
        {
            // (thick behind its front and thinning out along the ground after it, its sides and its top drawn in: no block of it)
            float lag = 0.5f * (Fx.Rand(act.Seed, i, 179) + Fx.Rand(act.Seed, i, 184)), lump = MathF.Sin(MathF.PI * MathF.Pow(lag, 0.6f));
            float s = front - 3.8f * lag * (0.35f + 0.65f * front / length), a = Fx.Rand(act.Seed, i, 181) * MathF.PI, off = MathF.Sqrt(Fx.Rand(act.Seed, i, 180)) * (0.35f + 0.65f * lump);
            if (s < 0.3f) continue;
            // (half a round in cut: widest at the ground)
            var at = home + toward * s + across * (MathF.Cos(a) * off * (0.9f + 0.6f * h)) + Vector3.UnitY * (0.12f + MathF.Sin(a) * off * MathF.Min(1.6f, 0.45f + 0.6f * h) + 0.08f * MathF.Sin(t * 5f + i));
            float size = (0.34f + 0.36f * Fx.Rand(act.Seed, i, 182)) * (0.6f + 0.5f * lump);
            if (i % 5 == 0) fx.Sprite(mote, at + Vector3.UnitY * 0.2f, 0.12f, Fx.Fade(rim, 0.95f * share), FxBlend.Alpha, i + t * 3f, depth: true);
            else fx.Sprite(FxShape.Smoke, at, size, Fx.Fade(i % 3 == 0 ? rim : body, 0.55f * share), FxBlend.Alpha, i * 1.3f + t, depth: true);
        }
    }
}
