using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a battle on the land stands on, for what it does back (plan 50 · IP4).</summary>
internal enum LandGround { Grass, Earth, Stone, Sand, Snow, Water }

/// <summary>What is left lying on the land.</summary>
internal enum LandMarkKind
{
    /// <summary>Trodden or pressed flat, a furrow of dragged feet, a hole with its mouth, a crack.</summary>
    Trodden, Furrow, Hole, Crack,
    /// <summary>Burnt, soaked, frosted over, a shadow that passes.</summary>
    Burnt, Soaked, Frosted, Shadow
}

/// <summary>Something solid thrown up or let fall by a move, where it is at a moment, in the world: a stone of three shapes, a clod, a splinter of ice, a husk, a clod of snow, one of sand.</summary>
internal readonly record struct LandSolid(int Shape, Vector3 At, float Size, float Turn, float Tumble);

/// <summary>
/// What the land does back (plan 50 · IP4; style guide, "What the land does back"): one small set every move uses. Dust,
/// blades of grass, sand, powder or spray thrown up; grass trodden flat, furrows, cracks and holes; burnt, soaked and
/// frosted ground; stones, splinters and clods that fly, roll down the slope and lie there; leaves out of the trees near.
/// What each is goes by the ground it happens on. It is told of an act as the act begins, with the moment each thing
/// happens at, so that everything it draws is a pure function of the battle's clock; what lies on the land fades within
/// <see cref="Lasts"/> seconds and is the picture's alone. GPU-free.
/// </summary>
internal sealed partial class LandTouch
{
    /// <summary>How long a mark or a stone lies there, seconds, and how much of that it fades for.</summary>
    public const float Lasts = 20f, Fades = 7f;

    /// <summary>The most marks, solids and puffs kept at a time, and the most quads drawn over the land in a frame: the oldest go first.</summary>
    public const int MostMarks = 72, MostSolids = 56, MostPuffs = 90, MostQuads = 260;

    /// <summary>How long blades of rock stand round their foe, seconds.</summary>
    public const float BladesStand = 1.8f;

    /// <summary>How long Grav Apple's lies beside its foe, seconds (IP7).</summary>
    public const float AppleLies = 1.4f;

    private const float PuffTime = 0.8f, BladeTime = 0.9f;

    private readonly record struct Mark(LandMarkKind Kind, LandGround Ground, Vector3 At, float Size, float Turn, float Born, float Life);
    private readonly record struct Puff(LandGround Ground, Vector3 At, Vector3 Away, float Born, float Size, int Count, int Seed, bool Blades, float Rise);
    private readonly record struct Flying(int Shape, Vector3 From, Vector3 Hit, Vector3 Roll, float Lands, float Falls, float Size, float Turn, int Seed);
    private readonly record struct Gust(Vector3 From, Vector3 Way, Vector3 Across, float Born, float Life, Color Colour, FxShape Carries, int Seed);
    private readonly record struct Ring(Vector3 At, LandGround Ground, float Born, float Reach, int Seed);

    private readonly BattleFrame frame;
    private readonly Func<float, float, LandGround> ground;
    private readonly IReadOnlyList<Vector3> trees;
    private readonly List<Mark> marks = new();
    private readonly List<Puff> puffs = new();
    private readonly List<Flying> solids = new();
    private readonly List<Gust> gusts = new();
    private readonly List<Ring> rings = new();

    /// <summary>What a wave called up is like at a moment, or null: drawn by the picture as a wall of water over the land itself.</summary>
    private (BodyAct Act, float High)? wave;

    /// <param name="ground">What the land is at a column of the world.</param>
    /// <param name="trees">The crowns of the trees near, in the world.</param>
    public LandTouch(BattleFrame frame, Func<float, float, LandGround> ground, IReadOnlyList<Vector3>? trees = null)
    {
        this.frame = frame;
        this.ground = ground;
        this.trees = trees ?? Array.Empty<Vector3>();
    }

    public LandGround GroundAt(Vector3 world) => ground(world.X, world.Z);
    internal int Marks => marks.Count;
    internal int Solids => solids.Count;

    private Vector3 OnLand(Vector3 local)
    {
        var w = frame.World(local with { Y = BattleFrame.Floor });
        return w with { Y = frame.Height(w.X, w.Z) };
    }

    private static float Rand(int seed, int i, int salt) => Fx.Rand(seed, i, salt);
    private static void Room<T>(List<T> list, int most)
    {
        if (list.Count >= most) list.RemoveRange(0, list.Count - most + 1);
    }

    // ------------------------------------------------------------------ being told

    private void Lay(LandMarkKind kind, Vector3 local, float size, float turn, float born, float life = Lasts)
    {
        var at = OnLand(local);
        var on = GroundAt(at);
        // Water keeps nothing but its rings, and stone neither prints nor furrows
        if (on == LandGround.Water && kind != LandMarkKind.Shadow)
        {
            if (kind is LandMarkKind.Trodden or LandMarkKind.Furrow or LandMarkKind.Hole or LandMarkKind.Crack) kind = LandMarkKind.Trodden;
            else return;
            life = 1.2f;
        }
        else if (on == LandGround.Stone && kind is LandMarkKind.Trodden or LandMarkKind.Furrow) return;
        else if (on == LandGround.Earth && kind == LandMarkKind.Trodden) return;
        Room(marks, MostMarks);
        marks.Add(new Mark(kind, on, at, size, turn, born, life));
    }

    /// <summary>A foot or a body coming down: what the ground there throws up.</summary>
    private void Thud(Vector3 local, float born, float size, int seed, int count = 9, float rise = 0.9f, Vector3 away = default, LandGround? of = null)
    {
        var at = OnLand(local);
        var on = of ?? GroundAt(at);
        Room(puffs, MostPuffs);
        puffs.Add(new Puff(on, at, frame.Way(away), born, size, count, seed, false, rise));
        if (on is LandGround.Grass or LandGround.Water && size > 0.3f) puffs.Add(new Puff(on, at, frame.Way(away), born, size * 1.1f, Math.Min(12, count), seed + 1, true, rise));
        if (of == LandGround.Water && GroundAt(at) != LandGround.Water) Lay(LandMarkKind.Soaked, local, size * 1.1f, 0f, born, 10f);
        else if (on == LandGround.Water) Lay(LandMarkKind.Trodden, local, size * 1.4f, 0f, born);
    }

    private void Throw(int shape, Vector3 from, Vector3 hit, Vector3 roll, float lands, float falls, float size, int seed)
    {
        Room(solids, MostSolids);
        // (a clod is of what it was torn out of)
        if (shape == 3) shape = GroundAt(OnLand(hit)) switch { LandGround.Snow => 6, LandGround.Sand => 7, LandGround.Stone => 1, _ => 3 };
        solids.Add(new Flying(shape, frame.World(from), OnLand(hit), frame.Way(roll), lands, falls, size, Rand(seed, 1, 61) * MathF.Tau, seed));
    }

    /// <summary>Clods round a mouth in the ground (snow, sand and stone have their own colours of them).</summary>
    private void Clods(Vector3 local, float round, int count, float born, int seed, float up = 0f)
    {
        for (int i = 0; i < count; i++)
        {
            float a = i * MathF.Tau / count + Rand(seed, i, 41), far = round * (0.9f + 0.5f * Rand(seed, i, 42));
            var hit = local + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far;
            Throw(3, local + Vector3.UnitY * up, hit, default, born + 0.3f + 0.25f * Rand(seed, i, 43), 0.45f, 0.12f + 0.14f * Rand(seed, i, 44), seed + i);
        }
    }

    /// <summary>A Pokémon goes under the ground for its move's turn, or comes back to where it stood.</summary>
    public void Hole(Vector3 local, ActorSize me, float born, int seed)
    {
        float rim = 0.5f * me.HalfWidth + 0.22f, big = MathF.Sqrt(me.Tall);
        Thud(local, born + 0.05f, 0.6f * big, seed, 12);
        Thud(local, born + 0.25f, 0.7f * big, seed + 3, 12);
        Lay(LandMarkKind.Hole, local, rim * 1.5f, 0f, born + 0.1f);
        if (GroundAt(OnLand(local)) != LandGround.Water) Clods(local, rim * 1.2f, 8, born, seed);
    }

    /// <summary>Everything gone at once: for a tool that plays one move after another on the same ground.</summary>
    public void Forget()
    {
        marks.Clear();
        puffs.Clear();
        solids.Clear();
        flung.Clear();
        gusts.Clear();
        rings.Clear();
        wave = null;
    }

    /// <summary>One that dives where there is no water goes down in a pool of its own, which the ground drinks up again.</summary>
    public void Pool(Vector3 local, ActorSize me, float born, int seed)
    {
        float big = MathF.Sqrt(me.Tall);
        for (int i = 0; i < 3; i++) Thud(local, born + 0.05f + 0.14f * i, (0.6f + 0.2f * i) * big, seed + i * 3, 14, 1.3f, default, LandGround.Water);
    }

    /// <summary>The grass laid down in a ring by a dance.</summary>
    public void Danced(BodyAct act, Vector3 home, ActorSize me)
    {
        for (int i = 0; i < 10; i++)
        {
            float a = i * MathF.Tau / 10f;
            Lay(LandMarkKind.Trodden, home + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * 0.6f * me.Tall, 0.3f, a, act.Start + 0.15f + 0.06f * i);
        }
        for (int i = 0; i < 4; i++) Thud(home, act.Start + 0.25f * (i + 1), 0.28f * MathF.Sqrt(me.Tall), act.Seed + i, 5);
    }

    /// <summary>What the ground does under a pose (<see cref="LandPose"/>): sand scraped at the foe, a puff under each hop and each quick step.</summary>
    public void Posed(BodyAct act, Vector3 home, Vector3 toward, ActorSize me)
    {
        float big = MathF.Sqrt(me.Tall);
        switch (act.Stage?.Pose)
        {
            case LandPose.Scrape:
                for (int i = 0; i < 5; i++) Thud(home + toward * 0.3f * me.Tall, act.Start + 0.18f + 0.1f * i, 0.42f * big, act.Seed + i, 7, 1.1f, toward * 1.2f);
                Lay(LandMarkKind.Furrow, home + toward * 0.25f * me.Tall, 0.3f + 0.12f * me.Tall, 0.6f, act.Start + 0.3f);
                break;
            case LandPose.Hop:
                for (int i = 1; i <= 3; i++) Thud(home, act.Start + i * 1.15f / 3f, 0.34f * big, act.Seed + i, 7);
                break;
            case LandPose.Dash:
                for (int i = 0; i < 6; i++) Thud(home + new Vector3(-toward.Z, 0f, toward.X) * ((i % 2 == 0 ? 0.4f : -0.4f) * me.Tall), act.Start + 0.1f + i * 0.19f, 0.26f * big, act.Seed + i, 5);
                break;
            case LandPose.Cry or LandPose.Curl or LandPose.Summon:
                Thud(home, act.Start + 0.3f, 0.26f * big, act.Seed, 5, 0.6f);
                break;
        }
        PosedMore(act, home, toward, me);
        PosedOfTheFourth(act, home, toward, me);
        Tilled(act, home, toward);
    }

    /// <summary>A move is played: everything the land will do about it, each at its moment.</summary>
    public void Acted(BodyAct act, Vector3 home, Vector3 foeHome, Vector3 toward, Vector3 across, ActorSize me, ActorSize foe)
    {
        float big = MathF.Sqrt(me.Tall), bigFoe = MathF.Sqrt(foe.Tall), length = Vector3.Distance(home, foeHome);
        int seed = act.Seed;
        Vector3 At(float along, float aside = 0f) => home + toward * along + across * aside;
        var struckAt = At(act.Contact + 0.6f * foe.HalfWidth);
        switch (act.Way)
        {
            case ActWay.Strike:
            {
                float sets = act.Start + MoveStaging.Gather, run = act.Blow - sets;
                if (!me.Flies)
                {
                    int steps = Math.Clamp((int)(act.Contact / MathF.Max(0.55f, 0.5f * me.Tall)), 4, 12);
                    for (int i = 0; i < steps; i++)
                    {
                        // (the share of its time a share of its way is come to at)
                        float s = (i + 0.4f) / steps, u = s;
                        for (int k = 0; k < 4; k++) u = Math.Clamp(u + (s - BattleActor.RunShare(u)) * 0.8f, 0f, 1f);
                        float aside = (i % 2 == 0 ? 1f : -1f) * 0.22f * me.HalfWidth;
                        Thud(At(act.Contact * s, aside), sets + run * u, 0.2f * big + 0.08f, seed + i, 4, 0.7f, -toward * 0.6f);
                        Lay(LandMarkKind.Trodden, At(act.Contact * s, aside), 0.15f + 0.1f * me.Tall, i * 1.7f, sets + run * u);
                    }
                    if (me.Plan is BodyPlan.Serpent or BodyPlan.Fish or BodyPlan.Quadruped or BodyPlan.Biped && me.Tall <= 2.2f && me.Plan is not (BodyPlan.Serpent or BodyPlan.Fish))
                        foreach (var (way, time) in BattleActor.HopsHome)
                            Thud(At(act.Contact * (1f - way)), act.LastBlow + act.Holds + BattleActor.Stay + time * BattleActor.Return, 0.24f * big, seed + 60 + (int)(way * 10), 5);
                }
                Driven(act, foeHome, toward, across, me, foe, 1f);
                if (act.Toss > 0f)
                {
                    // Thrown down: the ground gives under it
                    Thud(foeHome, act.Blow, 0.8f * bigFoe + 0.2f, seed + 70, 14, 1f);
                    Lay(LandMarkKind.Crack, foeHome, 0.6f + 0.4f * foe.Tall, 0.9f, act.Blow);
                    Shaken(foeHome, act.Blow, foe.Tall, seed);
                }
                break;
            }

            case ActWay.Leap:
            {
                if (!act.Above)
                {
                    Thud(home, act.Start + MoveStaging.Crouch, 0.5f * big, seed, 9);
                    Lay(LandMarkKind.Trodden, home, 0.35f * me.Tall + 0.15f, 0.4f, act.Start + MoveStaging.Crouch);
                }
                var down = act.Lands ? foeHome : At(act.Contact);
                Thud(down, act.Blow, 1.0f * big + 0.15f, seed + 3, 16, 1f);
                Lay(LandMarkKind.Furrow, down, 0.55f * me.Tall + 0.4f, 0.4f, act.Blow);
                Shaken(down, act.Blow, me.Tall, seed);
                Thud(At(length * 0.5f), act.LastBlow + BattleActor.Stay + 0.48f, 0.4f * big, seed + 5, 7);
                break;
            }

            case ActWay.Burrow when act.Dark:
                // A shadow runs along the ground from the one to the other
                for (int i = 0; i < 9; i++)
                {
                    float s = i / 8f, sets = act.Start + (act.Under ? 0f : MoveStaging.Dig * 0.6f);
                    Lay(LandMarkKind.Shadow, At(length * s), 0.55f * me.Tall + 0.25f, i, sets + (act.Blow - sets) * s, 0.55f);
                }
                break;

            case ActWay.Burrow:
            {
                float sets = act.Start + (act.Under ? 0f : MoveStaging.Dig), under = act.Blow - sets;
                bool swims = act.Type == PokemonType.Water, wet = swims || GroundAt(OnLand(home)) == LandGround.Water;
                LandGround? of = swims ? LandGround.Water : null;
                if (!act.Under && swims) Pool(home, me, act.Start, seed);
                else if (!act.Under) Hole(home, me, act.Start, seed);
                int lumps = Math.Clamp((int)(length / 0.27f), 8, 30);
                for (int i = 0; i < lumps; i++)
                {
                    float s = (i + 0.5f) / lumps * (length - 0.4f), when = sets + under * (i + 0.5f) / lumps;
                    var at = At(s, (Rand(seed, i, 3) - 0.5f) * 0.25f);
                    // The ridge heaves up out of the ground where it goes by
                    if (!wet) Throw(3, at - Vector3.UnitY * 0.4f, at, default, when, 0.12f, (0.13f + 0.13f * Rand(seed, i, 4)) * MathF.Min(1.5f, 0.6f + 0.4f * big), seed + 100 + i);
                    if (i % (swims ? 2 : 3) == 0) Thud(at, when, swims ? 0.42f : 0.3f, seed + 20 + i, swims ? 7 : 4, 0.9f, default, of);
                }
                Thud(foeHome, act.Blow, 0.9f * big + 0.3f, seed + 5, 18, 2f, default, of);
                if (!swims) Lay(LandMarkKind.Hole, foeHome - toward * 0.3f, 0.75f * me.HalfWidth + 0.33f, 1f, act.Blow);
                if (!wet) Clods(foeHome - toward * 0.3f, 0.7f * me.HalfWidth + 0.5f, 9, act.Blow, seed + 40, 0.3f);
                Shaken(foeHome, act.Blow, me.Tall, seed);
                break;
            }

            case ActWay.Shoot:
                if (!me.Flies)
                {
                    float back = 0.42f * big;
                    for (int i = 0; i < 4; i++)
                    {
                        Thud(At(-back * i / 4f), act.Blow - 0.15f + i * 0.12f, 0.24f * big, seed + i, 5, 0.7f, -toward * 0.5f);
                        Lay(LandMarkKind.Furrow, At(-back * i / 4f, (i % 2 - 0.5f) * me.HalfWidth), 0.12f + 0.08f * me.Tall, i, act.Blow - 0.1f + i * 0.1f);
                    }
                }
                Driven(act, foeHome, toward, across, me, foe, 0.6f);
                break;

            case ActWay.Lash:
                Thud(home, act.Blow - 0.2f, 0.3f * big, seed + 1, 6);
                Driven(act, foeHome, toward, across, me, foe, 0.7f);
                break;

            case ActWay.Throw:
            {
                int things = act.Stage?.Things ?? 0;
                bool stones = MoveStaging.FallsOnIt(act.Thrown, act.Stage), snow = act.Thrown == Thrown.Snow, spikes = act.Thrown == Thrown.Spikes;
                Thud(home, act.Start + (stones ? 0.45f : 0.36f), (stones ? 0.7f : 0.35f) * big, seed + 1, stones ? 12 : 6);
                if (stones) Lay(LandMarkKind.Crack, home + toward * 0.3f, 0.5f * me.Tall + 0.3f, 0.7f, act.Start + 0.45f);
                // (one that lands several times throws one thing for each)
                bool each = act.Blows > 1 && act.Thrown != Thrown.Nothing;
                int count = each ? act.Blows : things > 0 ? things : act.Stage is { Rains: > 0 and var rains } ? rains : act.Thrown switch { Thrown.Spikes => 9, Thrown.Stones => 8, Thrown.Snow => 14, Thrown.Clods => 5, Thrown.Ice => 7, Thrown.Seeds => 6, Thrown.Pins => 5, Thrown.Apple => 1, _ => 0 };
                bool falls = stones || act.Thrown == Thrown.Apple;
                for (int i = 0; i < count; i++)
                {
                    float a = spikes ? i * MathF.Tau / 9f + 0.3f * Rand(seed, i, 2) : Rand(seed, i, 2) * MathF.Tau, wide = spikes ? 0.35f * foe.HalfWidth + 0.35f + 0.2f * (i % 3) : i < 2 || each || things > 0 ? 0.25f * foe.HalfWidth : 0.4f + (1.2f + 0.3f * foe.Tall) * Rand(seed, i, 3);
                    float when = each ? act.Blow + i * act.Between : act.Blow - 0.1f + (stones ? 0.5f : 0.25f) * i / count, size = (spikes ? (0.5f + 0.3f * Rand(seed, i, 1))
                        // (low on its user's side, or nobody would see whom they close in)
                        * (1f - 0.5f * MathF.Max(0f, -Vector3.Dot(new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)), toward))) : act.Thrown is Thrown.Stones or Thrown.Snow ? (act.Stage?.Size ?? 1f) * (0.42f + 0.4f * Rand(seed, i, 1)) : act.Thrown == Thrown.Apple ? 0.95f : act.Thrown == Thrown.Pins ? 0.1f * (act.Stage?.Size ?? 1f) : 0.2f + 0.12f * Rand(seed, i, 1)) * MathF.Min(1.5f, 0.6f + 0.4f * foe.Tall);
                    var hit = foeHome + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * wide + (act.Lands ? default : across * (1.2f + foe.HalfWidth));
                    // The stones come down out of the air over the foe; what is thrown crosses from the hand to it
                    var from = falls && !each ? hit - toward * 2.4f + Vector3.UnitY * (6f + 1.5f * Rand(seed, i, 5)) : home + toward * me.Reach * 0.6f + Vector3.UnitY * me.Tall * 0.7f;
                    Throw(act.Thrown switch { Thrown.Clods => 3, Thrown.Snow => 6, Thrown.Spikes => 8, Thrown.Ice => 4, Thrown.Seeds => 5, Thrown.Apple => LandSolids.Apple, Thrown.Pins => LandSolids.PinOf(act.Type), Thrown.Stones when act.Stage is { Breaks: true } => LandSolids.Boulder, Thrown.Stones when act.Stage is { Burning: true } => LandSolids.Meteor, Thrown.Stones when act.Type == PokemonType.Fire => LandSolids.Lava, _ => i % 3 }, from, hit, new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * 0.5f + toward * 0.4f, when, falls && !each ? 0.5f : 0.38f, size, seed + 200 + i);
                    Thud(hit, when, (snow ? 0.9f : 0.5f) * size + 0.15f, seed + 30 + i, snow ? 7 : 5, 0.9f, default, snow ? LandGround.Snow : null);
                    if (act.Stage is { Breaks: true }) Broken(hit, size, when, toward, seed);
                    if (stones && !snow) Lay(LandMarkKind.Furrow, hit, 0.45f * size + 0.1f, a, when);
                }
                Driven(act, foeHome, toward, across, me, foe, 0.5f);
                break;
            }

            case ActWay.Call when act.Call == CalledUp.Wave:
            {
                wave = (act, BattleActor.WaveHigh(me));
                float crosses = act.Blow - act.Start;
                for (int i = 0; i < 10; i++)
                    Lay(LandMarkKind.Soaked, At(length * (Rand(seed, i, 11) * 1.3f - 0.05f), (Rand(seed, i, 12) - 0.5f) * 7f), 0.9f + 0.9f * Rand(seed, i, 13), i, act.Start + crosses * (0.6f + 0.6f * i / 10f), 9f);
                Thud(struckAt, act.Blow, 1.1f * bigFoe, seed + 2, 14, 1.3f, toward * 0.6f);
                Shaken(foeHome, act.Blow, 2f, seed);
                break;
            }

            case ActWay.Call when act.Call == CalledUp.Wind:
            {
                var on = GroundAt(OnLand(foeHome));
                var (colour, carries) = Carried(act.Type, on);
                if (act.Stage?.Carries is { } own) (colour, carries) = (MoveFx.CarriedColour(own, colour), own);
                gusts.Add(new Gust(OnLand(At(-1.5f)), frame.Way(toward), frame.Way(across), act.Start + 0.15f, act.Blow - act.Start + 0.75f, colour, carries, seed));
                if (gusts.Count > 3) gusts.RemoveAt(0);
                Driven(act, foeHome, toward, across, me, foe, 0.7f);
                if (act.Type is PokemonType.Ice or PokemonType.Fire) Ground(act, foeHome, toward, across, length, foe);
                Shaken(foeHome, act.Blow, 3f, seed);
                break;
            }

            case ActWay.Call when act.Call == CalledUp.Tremor:
            {
                if (act.Stage is { Ploughs: true }) Ploughed(act, home, toward, across, length);
                Thud(home, act.Blow, 1.1f * big, seed, 16);
                for (int i = 0; i < 3; i++)
                {
                    if (rings.Count > 8) rings.RemoveAt(0);
                    rings.Add(new Ring(OnLand(home), GroundAt(OnLand(home)), act.Blow + i * 0.18f, length * 1.6f, seed + i));
                }
                for (int i = 0; i < 6; i++)
                    Lay(LandMarkKind.Crack, At(0.8f + length * i / 5.2f, (Rand(seed, i, 2) - 0.5f) * 1.6f), 0.8f + 0.7f * Rand(seed, i, 3), Rand(seed, i, 4) * 6f, act.Blow + 0.06f * i);
                if (GroundAt(OnLand(foeHome)) != LandGround.Water) Clods(foeHome, 0.8f + foe.HalfWidth, 8, act.Blow + 0.2f, seed + 80, 0.1f);
                Shaken(foeHome, act.Blow, 4f, seed);
                break;
            }

            default:
                if (act.Stage is { Blast: > 0f } torn) Blasted(act, torn.Vents ? foeHome : home, torn.Blast * MathF.Min(1.5f, 0.6f + 0.4f * me.Tall));
                Thud(home, act.Blow, 0.6f * big, seed, 10, 0.7f);
                Driven(act, foeHome, toward, across, me, foe, 0.6f);
                break;
        }
        ActedOfTheFourth(act, home, foeHome, toward, across, foe);
        ActedMore(act, home, foeHome, toward, across, me, foe);
        ActedOfTheSixth(act, home, foeHome, toward, across, foe);
        // What fire, water and ice leave where they land
        if (act.Way is not ActWay.Call && act.Lands) Ground(act, foeHome, toward, across, length, foe);
    }

    // The struck gives way: the furrow its feet leave and what they throw up
    private void Driven(BodyAct act, Vector3 foeHome, Vector3 toward, Vector3 across, ActorSize me, ActorSize foe, float share)
    {
        if (!act.Lands) return;
        float metres = MathF.Min(BattleActor.MostThrown, (0.3f + 0.5f * MathF.Sqrt(me.Tall / MathF.Max(0.2f, foe.Tall))) * MathF.Min(1.2f, 0.5f + 0.5f * foe.Tall)) * share;
        for (int k = 0; k < act.Blows - 1; k++) Thud(foeHome + toward * 0.1f, act.Blow + k * act.Between, 0.25f * MathF.Sqrt(foe.Tall), act.Seed + 13 + k, 4, 0.7f);
        Thud(foeHome + toward * metres * 0.5f, act.LastBlow + act.Holds + 0.05f, 0.4f * MathF.Sqrt(foe.Tall), act.Seed + 11, 8, 0.8f, toward * 0.7f);
        if (foe.Flies || metres < 0.2f) return;
        for (int i = 0; i < 5; i++)
            foreach (float foot in stackalloc[] { -1f, 1f })
                Lay(LandMarkKind.Furrow, foeHome + toward * metres * (i / 4f) + across * foot * 0.35f * foe.HalfWidth, 0.12f + 0.08f * foe.Tall, i * 1.3f, act.LastBlow + act.Holds + 0.03f * i);
    }

    private void Ground(BodyAct act, Vector3 foeHome, Vector3 toward, Vector3 across, float length, ActorSize foe)
    {
        LandMarkKind? kind = act.Type switch { PokemonType.Fire => LandMarkKind.Burnt, PokemonType.Water => LandMarkKind.Soaked, PokemonType.Ice => LandMarkKind.Frosted, PokemonType.Electric => LandMarkKind.Burnt, _ => null };
        if (kind is not { } left) return;
        // (a body of flame scorches the last of its way as well; a bolt only where it strikes)
        int count = act.Way is ActWay.Shoot or ActWay.Call && act.Type != PokemonType.Electric ? 9 : 4;
        for (int i = 0; i < count; i++)
        {
            float s = count > 4 ? -length * 0.45f + length * 0.62f * i / (count - 1f) : (Rand(act.Seed, i, 71) - 0.5f) * foe.Tall;
            Lay(left, foeHome + toward * s + across * (Rand(act.Seed, i, 72) - 0.5f) * (0.5f + 0.4f * foe.Tall), 0.35f + 0.3f * Rand(act.Seed, i, 73) + 0.12f * foe.Tall, i, act.Blow + 0.02f * i, left == LandMarkKind.Soaked ? 10f : Lasts);
        }
    }

    // What a wind has in it: its own type's, or what the ground it goes over gives it
    private static (Color, FxShape) Carried(PokemonType type, LandGround on) => type switch
    {
        PokemonType.Ice => (new Color(238, 248, 255, 255), FxShape.Snowflake),
        PokemonType.Fire => (new Color(255, 150, 60, 255), FxShape.Ember),
        PokemonType.Grass => (new Color(126, 190, 74, 255), FxShape.Leaf),
        PokemonType.Fairy => (new Color(255, 178, 214, 255), FxShape.Petal),
        PokemonType.Ground => (new Color(214, 184, 126, 255), FxShape.Dot),
        PokemonType.Dark => (new Color(70, 56, 92, 255), FxShape.Wisp),
        PokemonType.Ghost => (new Color(146, 104, 214, 255), FxShape.Wisp),
        _ => on switch
        {
            LandGround.Snow => (new Color(240, 248, 255, 255), FxShape.Dot),
            LandGround.Sand => (new Color(220, 194, 140, 255), FxShape.Dot),
            LandGround.Water => (new Color(214, 238, 255, 255), FxShape.Dot),
            LandGround.Grass => (new Color(120, 170, 72, 255), FxShape.Leaf),
            _ => (new Color(196, 184, 164, 255), FxShape.Dot)
        }
    };

    /// <summary>Leaves come out of the trees near a heavy blow.</summary>
    private void Shaken(Vector3 local, float born, float heavy, int seed)
    {
        if (heavy < 0.9f) return;
        var at = OnLand(local);
        int n = 0;
        foreach (var tree in trees)
        {
            if (new Vector2(tree.X - at.X, tree.Z - at.Z).Length() > 5f + 2f * MathF.Min(3f, heavy) || n++ >= 3) continue;
            Room(puffs, MostPuffs);
            puffs.Add(new Puff(LandGround.Grass, tree, default, born + 0.1f * n, 1.4f, 10, seed + 300 + n, true, -1f));
        }
    }

    // ------------------------------------------------------------------ being drawn

    /// <summary>The wave there is at a moment: how far along the user's way its front stands from the user's place, how high it is and how much of it is left; null for none.</summary>
    public (BodyAct Act, float Front, float High, float Share)? WaveAt(float time)
    {
        if (wave is not { } w || time < w.Act.Start) return null;
        float t = time - w.Act.Start, blow = w.Act.Blow - w.Act.Start, since = time - w.Act.Blow;
        if (since > 0.95f) return null;
        // It swells behind its user, then goes over the land to the foe and on past it
        const float swells = 0.45f, behind = 1.6f;
        float speed = (w.Act.Contact + behind) / MathF.Max(0.1f, blow - swells);
        float front = -behind + speed * MathF.Max(0f, t - swells);
        float share = Smooth(0f, 0.2f, t) * (1f - Smooth(0.45f, 0.95f, since));
        return (w.Act, front, w.High * Smooth(0f, swells, t) * (1f - 0.7f * Smooth(0.15f, 0.9f, since)), share);
    }

    private static float Smooth(float a, float b, float x) => BattleActor.Smooth(a, b, x);

    /// <summary>Everything the land does at a moment: what stands in the air into <paramref name="fx"/> (in the world), what lies on it into <paramref name="lying"/>, the solids into <paramref name="things"/>.</summary>
    public void Emit(float time, FxList fx, List<LyingQuad> lying, List<LandSolid> things)
    {
        int before = fx.Quads.Count;
        marks.RemoveAll(m => time > m.Born + m.Life);
        puffs.RemoveAll(p => time > p.Born + 2.4f);
        solids.RemoveAll(s => time > s.Lands + Lasts);
        gusts.RemoveAll(g => time > g.Born + g.Life);
        rings.RemoveAll(r => time > r.Born + 1.8f);
        foreach (var m in marks) if (time >= m.Born) Lie(m, time, lying);
        foreach (var s in solids)
            if (Where(s, time) is { } thing)
            {
                // (snow out of the air is powder until it lies: a lump against the light is a stone to look at)
                bool snow = thing.Shape == 6 && thing.Size > 0.28f;
                if (snow) Powder(s.Seed, thing, time - s.Lands, fx);
                if (!snow || time > s.Lands) things.Add(thing);
                if (thing.Shape == LandSolids.Meteor) Burns(s.Seed, thing, Vector3.Normalize(s.From - s.Hit), time - s.Lands, fx);
            }
        EmitMore(time, fx, things);
        bool Full() => fx.Quads.Count - before >= MostQuads;
        // (the newest first, so that a full picture loses what is going already)
        for (int i = puffs.Count - 1; i >= 0 && !Full(); i--)
            if (time >= puffs[i].Born) (puffs[i].Blades ? (Action<Puff>)(p => Blades(p, time, fx)) : p => Dust(p, time, fx))(puffs[i]);
        foreach (var g in gusts) if (time >= g.Born && !Full()) Blow(g, time, fx);
        foreach (var r in rings) if (time >= r.Born && !Full()) Spread(r, time, fx);
        if (fx.Quads.Count - before > MostQuads) fx.Quads.RemoveRange(before + MostQuads, fx.Quads.Count - before - MostQuads);
    }

    private static Color A(Color c, float share) => Fx.Fade(c, share);

    private static void Lie(Mark m, float time, List<LyingQuad> lying)
    {
        float age = time - m.Born, share = MathF.Min(1f, age / 0.08f) * MathF.Min(1f, (m.Life - age) / MathF.Min(Fades, m.Life * 0.6f));
        void Put(FxShape shape, float size, Color colour, FxBlend blend = FxBlend.Alpha, float over = 0f) => lying.Add(new LyingQuad(shape, blend, m.At, over, size, m.Turn, colour));
        if (m.Ground == LandGround.Water && m.Kind != LandMarkKind.Shadow)
        {
            float k = Math.Clamp(age / m.Life, 0f, 1f);
            Put(FxShape.Ring, m.Size * (0.4f + 1.3f * k), A(new Color(236, 250, 255, 255), 0.7f * (1f - k)));
            return;
        }
        switch (m.Kind)
        {
            case LandMarkKind.Trodden:
                Put(m.Ground == LandGround.Snow ? FxShape.Dot : FxShape.Smoke, m.Size, A(m.Ground switch
                {
                    LandGround.Snow => new Color(126, 146, 178, 255), LandGround.Sand => new Color(134, 104, 62, 255), _ => new Color(206, 220, 122, 255)
                }, (m.Ground == LandGround.Grass ? 0.34f : 0.5f) * share));
                break;
            case LandMarkKind.Furrow:
                Put(FxShape.Smoke, m.Size * 1.25f, A(m.Ground switch
                {
                    LandGround.Snow => new Color(112, 132, 166, 255), LandGround.Sand => new Color(120, 92, 54, 255), LandGround.Stone => new Color(70, 66, 62, 255), _ => new Color(84, 62, 36, 255)
                }, 0.62f * share));
                break;
            case LandMarkKind.Hole:
                Put(FxShape.Smoke, m.Size * 1.7f, A(m.Ground == LandGround.Snow ? new Color(190, 204, 224, 255) : m.Ground == LandGround.Sand ? new Color(186, 156, 104, 255) : new Color(104, 76, 46, 255), 0.8f * share));
                Put(FxShape.Dot, m.Size, A(new Color(38, 26, 18, 255), 0.94f * share));
                break;
            case LandMarkKind.Crack:
                Put(FxShape.Crack, m.Size, A(m.Ground == LandGround.Snow ? new Color(84, 104, 140, 255) : new Color(46, 32, 20, 255), 0.9f * share));
                break;
            case LandMarkKind.Burnt:
                // Snow melts and earth blackens; embers go out in a second or two
                Put(FxShape.Smoke, m.Size * 1.3f, A(m.Ground == LandGround.Snow ? new Color(116, 124, 132, 255) : new Color(24, 18, 14, 255), 0.72f * share));
                if (age < 1.6f && m.Ground != LandGround.Snow) Put(FxShape.Glow, m.Size * 0.6f, A(new Color(255, 118, 30, 255), 0.65f * (1f - age / 1.6f)), FxBlend.Add);
                break;
            case LandMarkKind.Soaked:
                Put(FxShape.Smoke, m.Size * 1.3f, A(m.Ground == LandGround.Snow ? new Color(150, 176, 204, 255) : new Color(34, 52, 62, 255), 0.42f * share));
                break;
            case LandMarkKind.Frosted:
                Put(FxShape.Smoke, m.Size * 1.3f, A(new Color(226, 242, 255, 255), 0.6f * share));
                Put(FxShape.Snowflake, m.Size * 0.6f, A(new Color(255, 255, 255, 255), 0.55f * share));
                break;
            case LandMarkKind.Shadow:
                float half = 1f - MathF.Abs(age / m.Life * 2f - 1f);
                Put(FxShape.Glow, m.Size * 1.3f, A(new Color(26, 14, 44, 255), 0.85f * half));
                break;
        }
    }

    // What a ground throws up: its colour, its shape and how much of it there is
    private static (Color Colour, FxShape Shape, float Alpha, bool Falls) ThrowsUp(LandGround on) => on switch
    {
        LandGround.Water => (new Color(212, 238, 255, 255), FxShape.Dot, 0.95f, true),
        LandGround.Snow => (new Color(240, 246, 255, 255), FxShape.Smoke, 0.75f, false),
        LandGround.Sand => (new Color(224, 200, 148, 255), FxShape.Smoke, 0.68f, false),
        LandGround.Stone => (new Color(188, 182, 172, 255), FxShape.Smoke, 0.45f, false),
        LandGround.Earth => (new Color(178, 148, 106, 255), FxShape.Smoke, 0.62f, false),
        _ => (new Color(190, 176, 130, 255), FxShape.Smoke, 0.42f, false)
    };

    private void Dust(in Puff p, float time, FxList fx)
    {
        float age = time - p.Born;
        if (age > PuffTime) return;
        var (colour, shape, alpha, falls) = ThrowsUp(p.Ground);
        for (int i = 0; i < p.Count; i++)
        {
            float a = Rand(p.Seed, i, 1) * MathF.Tau, k = age / (PuffTime * (0.6f + 0.4f * Rand(p.Seed, i, 2)));
            if (k >= 1f) continue;
            float outward = Fx.EaseOut(k) * p.Size * (0.7f + 0.8f * Rand(p.Seed, i, 3));
            var at = p.At + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * outward + p.Away * outward;
            at.Y = frame.Height(at.X, at.Z) + p.Size * 0.12f + (falls ? p.Size * p.Rise * 5.2f * (0.5f + Rand(p.Seed, i, 4)) * k * (1f - k) : p.Size * p.Rise * k * (0.3f + 0.6f * Rand(p.Seed, i, 4)));
            fx.Sprite(shape, at, p.Size * (falls ? 0.055f : 0.24f + 0.34f * k) * (0.7f + 0.6f * Rand(p.Seed, i, 5)), A(colour, alpha * (1f - k)), FxBlend.Alpha, falls ? 0f : a, depth: true);
        }
    }

    // Blades of grass (or drops) torn up and falling again; a tree's leaves come down from where they hung
    private void Blades(in Puff p, float time, FxList fx)
    {
        float age = time - p.Born, life = p.Rise < 0f ? 2.2f : BladeTime;
        if (age > life) return;
        bool drops = p.Ground == LandGround.Water;
        for (int i = 0; i < p.Count; i++)
        {
            float a = Rand(p.Seed, i, 6) * MathF.Tau, far = p.Size * (0.4f + 1.1f * Rand(p.Seed, i, 7));
            var at = p.At + (new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) + p.Away * 0.5f) * far * age / life;
            float up = p.Rise < 0f ? -(0.7f + 0.5f * Rand(p.Seed, i, 8)) * age : p.Size * (1.6f + 1.4f * Rand(p.Seed, i, 8)) * age - 3.4f * MathF.Max(0.4f, p.Size) * age * age;
            at.Y = MathF.Max(frame.Height(at.X, at.Z) + 0.03f, p.At.Y + up);
            if (p.Rise < 0f) at += new Vector3(MathF.Sin(age * 3f + a), 0f, MathF.Cos(age * 2.4f + a)) * 0.12f;
            fx.Sprite(drops ? FxShape.Drop : FxShape.Leaf, at, (drops ? 0.05f : 0.06f) + 0.04f * Rand(p.Seed, i, 9), A(drops ? new Color(200, 232, 255, 255) : new Color(98, 148, 58, 255), MathF.Min(1f, (life - age) * 4f)), FxBlend.Alpha, drops ? 0f : a + age * 9f, depth: true);
        }
    }

    // A wind over the land, along the way it was sent: long streaks of air and what it carries
    private void Blow(in Gust g, float time, FxList fx)
    {
        float age = time - g.Born, share = MathF.Min(1f, age / 0.2f) * MathF.Min(1f, (g.Life - age) / 0.4f), length = frame.Length + 5f;
        for (int i = 0; i < 64; i++)
        {
            bool air = i % 4 == 0;
            float speed = 9f + 6f * Rand(g.Seed, i, 1), along = (Rand(g.Seed, i, 2) * length + speed * age) % length, aside = (Rand(g.Seed, i, 3) - 0.5f) * 5.5f;
            float over = 0.15f + 2.3f * MathF.Pow(Rand(g.Seed, i, 4), 1.4f) + 0.18f * MathF.Sin(age * 7f + i);
            var at = g.From + g.Way * along + g.Across * (aside + 0.3f * MathF.Sin(along * 0.9f + i));
            at.Y = frame.Height(at.X, at.Z) + over;
            float edge = share * MathF.Min(1f, MathF.Min(along, length - along) / 1.2f);
            if (air) fx.Streak(FxShape.Streak, at, g.Way, 0.14f, 6f, A(new Color(236, 244, 250, 255), 0.42f * edge), FxBlend.Alpha, depth: true);
            else fx.Sprite(g.Carries, at, (g.Carries switch { FxShape.Dot => 0.045f, FxShape.Leaf => 0.15f, _ => 0.1f }) * (0.7f + 0.8f * Rand(g.Seed, i, 5)), A(g.Colour, 0.9f * edge), FxBlend.Alpha, i + age * 6f, depth: true);
        }
    }

    // A tremor's ring of the ground's own dust, running out over the hill
    private void Spread(in Ring r, float time, FxList fx)
    {
        float far = (time - r.Born) * 8.5f;
        if (far > r.Reach || far < 0.3f) return;
        var (colour, shape, alpha, _) = ThrowsUp(r.Ground);
        float left = 1f - far / r.Reach;
        for (int i = 0; i < 26; i++)
        {
            float a = i * MathF.Tau / 26f + r.Seed;
            var at = r.At + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far * (0.94f + 0.12f * Rand(r.Seed, i, 2));
            at.Y = frame.Height(at.X, at.Z) + 0.16f + 0.2f * left;
            fx.Sprite(shape, at, (shape == FxShape.Dot ? 0.08f : 0.34f) + 0.16f * Rand(r.Seed, i, 1), A(colour, alpha * 1.2f * left), FxBlend.Alpha, a, depth: true);
        }
    }

    // A solid on its way, then rolling the way the land falls, then lying there until it sinks into it
    private LandSolid? Where(in Flying s, float time)
    {
        float k = (time - s.Lands + s.Falls) / s.Falls;
        if (k < 0f) return null;
        float spin = Rand(s.Seed, 2, 62) * 6f, size = s.Size;
        if (s.Shape == 8)
        {
            // Driven up out of the ground where it is, leaning, and down again before the next move, which it would hide; out of the water only for a moment
            float up = MathF.Min(1f, k * 1.6f), down = ground(s.Hit.X, s.Hit.Z) == LandGround.Water ? (time - s.Lands - 0.7f) / 0.5f : (time - s.Lands - BladesStand) / 0.7f;
            if (down >= 1f) return null;
            return new LandSolid(8, s.Hit + Vector3.UnitY * size * (0.42f - 1.45f * (1f - up * (2f - up)) - 1.45f * MathF.Max(0f, down)), size, s.Turn, 0.3f * (Rand(s.Seed, 3, 63) - 0.3f));
        }
        if (k < 1f)
        {
            // (what falls from high up falls faster and faster; what is thrown up or across goes in an arc)
            var at = Vector3.Lerp(s.From, s.Hit, k);
            at.Y = s.From.Y > s.Hit.Y + 3f ? s.From.Y + (s.Hit.Y - s.From.Y) * k * k : at.Y + 4f * k * (1f - k) * MathF.Min(1.2f, 0.25f + 0.5f * s.Falls);
            if (Points(s) is { } way) return new LandSolid(s.Shape, at + Vector3.UnitY * 0.25f, size, way, MathF.PI / 2f);
            return new LandSolid(s.Shape, at + Vector3.UnitY * size * 0.28f, size, s.Turn, spin + k * 7f);
        }
        if (s.Shape == LandSolids.Boulder) return null;
        float on = time - s.Lands, roll = 1f - MathF.Exp(-on * 2.6f);
        // The way the land falls there
        const float d = 0.5f;
        var fall = new Vector3(frame.Height(s.Hit.X - d, s.Hit.Z) - frame.Height(s.Hit.X + d, s.Hit.Z), 0f, frame.Height(s.Hit.X, s.Hit.Z - d) - frame.Height(s.Hit.X, s.Hit.Z + d));
        // (an apple as large as its foe would hide it for the rest of the battle: the ground takes it back before the next move)
        bool gone = s.Shape == LandSolids.Apple;
        if (gone && on > AppleLies + 0.6f) return null;
        bool rolls = s.Shape is < 3 or LandSolids.Apple or LandSolids.Lava or LandSolids.Meteor;
        var lies = s.Hit + (rolls ? s.Roll + fall * 2.2f : s.Roll * 0.4f) * roll;
        if (ground(lies.X, lies.Z) == LandGround.Water)
            // Into the water, and gone
            return on > 0.25f ? null : new LandSolid(s.Shape, lies with { Y = frame.Height(lies.X, lies.Z) - on * 2f * size }, size, s.Turn, spin + 7f);
        float bounce = rolls && on < 0.36f ? 4f * (on / 0.36f) * (1f - on / 0.36f) * 0.45f : 0f, sinks = gone ? 1.3f * MathF.Max(0f, (on - AppleLies) / 0.6f) : MathF.Max(0f, (on - (Lasts - Fades)) / Fades);
        lies.Y = frame.Height(lies.X, lies.Z) + size * (0.24f - 0.75f * sinks) + bounce;
        if (Points(s) is { } lay) return new LandSolid(s.Shape, lies, size, lay, MathF.PI / 2f);
        return new LandSolid(s.Shape, lies, size, s.Turn, rolls ? spin + 7f + roll * 5f : spin);
    }
}
