using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a body of a battle on the land is, as an act needs it: its own size and how it gets about. Metres.</summary>
/// <param name="Reach">How far the body reaches along the ground from its middle.</param>
internal readonly record struct ActorSize(float Tall, float HalfWidth, float Reach, BodyPlan Plan = BodyPlan.Biped, bool Hovers = false)
{
    public static ActorSize Typical(float tall) => new(tall, tall * FxPlaces.TypicalHalfWidth, tall * 0.5f);

    /// <summary>Whether it goes over the ground without a foot on it.</summary>
    public bool Flies => Hovers || Plan is BodyPlan.Bird or BodyPlan.Floating;
}

/// <summary>A body at a moment, in the battle's own space.</summary>
internal struct ActorBody
{
    /// <summary>Its feet: over the ground by as much as it is in the air.</summary>
    public Vector3 Feet;

    /// <summary>Turned from its foe, tipped forward about its middle, spun about the upright, radians.</summary>
    public float Yaw, Pitch, Spin;

    /// <summary>Turned about its own length, radians (plan 50 · IP6).</summary>
    public float Roll;

    /// <summary>Turned about its own upright before it is tipped, radians: a drill that flies head first (IP6).</summary>
    public float Twist;

    /// <summary>Pressed flat, and how many of its heights it is under the ground.</summary>
    public float Squash, Sunk;

    public bool Hidden, Airborne;

    /// <summary>An act has the body: whatever the stage would have done with it (a lunge on the spot, a rush) is left out.</summary>
    public bool Acting;

    // The pose
    public float Walk, Moving, Run, Crouch, Leap, Landing, Brace, Digging, Heave, Reel;

    /// <summary>The blow it strikes: how far through it is (0 to 1, landing at a half; nought for none), with what, and which arm or foot (−1 or 1).</summary>
    public float Blow, BlowSide;
    public LandBlow Limb;
}

/// <summary>One move as a body plays it: who, how, and when. Times are the battle's own clock's, seconds.</summary>
internal sealed class BodyAct
{
    public required BattleSide Side { get; init; }
    public required string Move { get; init; }
    public required PokemonType Type { get; init; }
    public required ActWay Way { get; init; }
    public CalledUp Call { get; init; }
    public Thrown Thrown { get; init; }

    /// <summary>When the body sets off, when the blow lands and when it is home again.</summary>
    public required float Start { get; init; }
    public required float Blow { get; init; }
    public required float Home { get; init; }

    /// <summary>The blow comes to something: it neither missed nor was stopped.</summary>
    public required bool Lands { get; init; }

    /// <summary>It was already under the ground or up in the air as it set off (the second turn of Dig, of Fly), or goes through the dark.</summary>
    public bool Under { get; init; }
    public bool Above { get; init; }
    public bool Dark { get; init; }
    public bool Dances { get; init; }
    public required int Seed { get; init; }

    /// <summary>How far along the line it strikes from, metres from its own place.</summary>
    public required float Contact { get; init; }

    /// <summary>What it strikes with, how many times, how long from one blow to the next, and how long it holds on afterwards (IP5).</summary>
    public LandBlow Limb { get; init; }
    public LandStage? Stage { get; init; }
    public int Blows { get; init; } = 1;
    public float Between { get; init; }
    public float Holds { get; init; }

    /// <summary>How long before the blow it has its foe off its feet, seconds: nought for one that only strikes (IP7).</summary>
    public float Toss { get; init; }

    /// <summary>When the last of its blows lands: the first's moment for a move of one.</summary>
    public float LastBlow => Blow + (Blows - 1) * Between;
}

/// <summary>
/// The bodies of a battle on the land (plan 50 · IP4; style guide, "A battle on the land", "Bodies that really move"): the
/// layer between the battle's log and its picture. As the line of a move appears, <see cref="Begin"/> is told what it
/// shows, sets its user off on the move's way (<see cref="MoveStaging"/>) and answers how long the line must wait for the
/// blow. From then on where each body stands, how it is turned and posed is a pure function of the battle's clock
/// (<see cref="Of"/>). Whoever is struck gives way along the blow and catches itself.
/// <para>
/// <b>The wait is worked out from data alone</b>: the length of the line and the two heights as they are drawn; what a
/// model measures only says how near a runner comes. Its seeds are its own count's. Nothing here is asked by the rules.
/// GPU-free.
/// </para>
/// </summary>
internal sealed partial class BattleActor
{
    /// <summary>How long a body takes to come home once its blow has landed, seconds, and how long it stays at the foe first.</summary>
    public const float Stay = 0.16f, Return = 0.95f;

    /// <summary>How long the struck gives way and catches itself, seconds, and the furthest it is thrown, metres.</summary>
    public const float GiveWay = 0.95f, MostThrown = 1.4f;

    /// <summary>The longest a move waits for a body that is still on its way home, seconds.</summary>
    public const float MostWait = 0.9f;

    private sealed record Struck(float At, float Metres, float Up, float Turn, float Press, float Jolt, Vector3 Way, int Seed)
    {
        // Struck several times: jolted by each, thrown by the last
        public int Blows { get; init; } = 1;
        public float Between { get; init; }
        // Held where it stands before it is let go, or lifted off its feet and thrown down again (IP7)
        public float Held { get; init; }
        public float Toss { get; init; }
        public float Last => At + Held + Toss + (Blows - 1) * Between;

        /// <summary>Thrown head over heels, and how deep the ground has it, of its own height (IP6).</summary>
        public bool Over { get; init; }
        public float Sinks { get; init; }

        /// <summary>Tripped on its face, or how high it is held in the air, metres (IP9).</summary>
        public bool Trips { get; init; }
        public float Floats { get; init; }

        /// <summary>How far to each side it is thrown in the air, metres (IP10).</summary>
        public float Batters { get; init; }
    }

    /// <summary>How long one who seizes its foe holds it, seconds.</summary>
    public const float HoldTime = 0.6f;

    private readonly BattleFrame frame;
    private readonly LandTouch? touch;
    // (what a side was doing goes on until what it is told next begins)
    private readonly BodyAct?[] acts = new BodyAct?[2], actsBefore = new BodyAct?[2];
    private readonly Struck?[] struck = new Struck?[2], struckBefore = new Struck?[2];
    private readonly ActorSize[] sizes = { ActorSize.Typical(1f), ActorSize.Typical(1f) };
    private int count;

    /// <param name="touch">What the land does back, told of every act; null for a test of the bodies alone.</param>
    public BattleActor(BattleFrame frame, LandTouch? touch = null)
    {
        this.frame = frame;
        this.touch = touch;
    }

    private static int I(BattleSide side) => (int)side;
    private static BattleSide Other(BattleSide side) => side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;

    /// <summary>How big whoever stands on a side is: told by the picture each frame, since only it has the models.</summary>
    public void Measure(BattleSide side, ActorSize size) => sizes[I(side)] = size;
    public ActorSize SizeOf(BattleSide side) => sizes[I(side)];

    /// <summary>The way from a side's place to its foe's, along the ground of the battle's own space, and the way across it.</summary>
    public static Vector3 Toward(BattleSide side) => side == BattleSide.Player ? -BattleFrame.StageBack : BattleFrame.StageBack;
    public static Vector3 Across(BattleSide side) => Toward(side) is var d ? new Vector3(-d.Z, 0f, d.X) : default;

    /// <summary>Whoever stood on a side has gone or another has come: what the last one was doing is over.</summary>
    public void Clear(BattleSide side) => (acts[I(side)], struck[I(side)], actsBefore[I(side)], struckBefore[I(side)]) = (null, null, null, null);

    /// <summary>The act a side's body is in, or null.</summary>
    public BodyAct? ActOf(BattleSide side, float time)
    {
        var act = acts[I(side)] is { } next && time < next.Start ? actsBefore[I(side)] : acts[I(side)];
        return act != null && time >= act.Start && time < act.Home ? act : null;
    }

    private Struck? BlowOn(BattleSide side, float time)
    {
        var blow = struck[I(side)] is { } next && time < next.At ? struckBefore[I(side)] : struck[I(side)];
        return blow != null && time >= blow.At && time < blow.Last + GiveWay ? blow : null;
    }

    /// <summary>The move being played now or about to be, of either side, but for a pose on the spot that is its user's alone: what the camera goes with.</summary>
    public BodyAct? Staged(float time)
    {
        BodyAct? found = null;
        foreach (var act in acts)
            if (act is { Way: not ActWay.Self } or { Stage.Across: true } && time < act.Home && (found == null || act.Blow > found.Blow)) found = act;
        return found;
    }

    /// <summary>The act begun last, whoever's.</summary>
    public BodyAct? LastBegun { get; private set; }

    private void Set(BodyAct act)
    {
        LastBegun = act;
        actsBefore[I(act.Side)] = acts[I(act.Side)];
        acts[I(act.Side)] = act;
    }

    // ------------------------------------------------------------------ setting off

    /// <summary>
    /// A move's line appears: its user sets off. <paramref name="shown"/> is the line's first effect;
    /// <paramref name="ownTall"/> and <paramref name="foeTall"/> the two sides' heights as they are drawn
    /// (<see cref="OpenWorld.BattleAsk.InField"/>). What it returns is how long the line waits before its effect begins,
    /// seconds; nought where nobody goes anywhere.
    /// </summary>
    /// <param name="away">Where the user is out of sight for the move's own turn: the way it went, or null where it stands.</param>
    /// <param name="doll">The target stands behind a Substitute's doll, which takes the blow.</param>
    /// <param name="blows">How many times it lands by the rules: each is a blow of its own, <see cref="BodyAct.Between"/> apart.</param>
    /// <param name="busy">How long one of the two is still busy with somebody else of several, seconds (plan 50 · IP12).</param>
    public float Begin(MoveShown shown, float time, float ownTall, float foeTall, GoneWay? away = null, bool doll = false, int blows = 1, float busy = 0f)
    {
        var data = MoveDatabase.Get(shown.Move);
        if (data == null) return 0f;
        var side = shown.From.Side;
        var way = MoveStaging.WayOf(data, shown.To == shown.From);
        float mine = side == BattleSide.Player ? ownTall : foeTall, theirs = side == BattleSide.Player ? foeTall : ownTall;
        int seed = ++count * 7919;
        if (way == ActWay.Self)
        {
            // A pose where it stands: a dance, or what its batch has it do there, over the clip the stage has for it
            var settled = MoveStaging.StageOf(shown.Move);
            bool dances = data.Flags.HasFlag(MoveFlags.Dance);
            if (!dances && settled is not { Pose: not LandPose.Stand }) return 0f;
            var dance = new BodyAct { Stage = settled, Side = side, Move = shown.Move, Type = shown.Type, Way = way, Start = time, Blow = time + BattleAnimator.ImpactTime, Home = time + 1.2f, Lands = false, Dances = dances, Seed = seed, Contact = 0f };
            Set(dance);
            if (dances) touch?.Danced(dance, HomeOf(side), sizes[I(side)]);
            else touch?.Posed(dance, HomeOf(side), Toward(side), sizes[I(side)]);
            Lifted(dance, settled);
            return 0f;
        }
        // Whoever is still coming home is waited for: nobody strikes at a body that isn't there
        float wait = busy;
        foreach (var s in new[] { side, Other(side) })
        {
            if (acts[I(s)] is { } last) wait = MathF.Max(wait, last.Home - time);
            if (struck[I(s)] is { } hurt) wait = MathF.Max(wait, hurt.Last + GiveWay * 0.7f - time);
        }
        wait = Math.Clamp(wait, 0f, MostWait);
        bool under = way == ActWay.Burrow && (away is GoneWay.Under or GoneWay.Dark), above = way == ActWay.Leap && away == GoneWay.Up;
        float blow = MoveStaging.BlowAt(way, shown.Move, frame.Length, mine, theirs) - (under ? MoveStaging.Dig : 0f);
        float start = time + wait;
        bool lands = !shown.Missed && !shown.Blocked && shown.Category != MoveCategory.Status;
        // (whoever has hold of nobody lifts nobody)
        float toss = way == ActWay.Strike ? MoveStaging.StageOf(shown.Move)?.Toss ?? 0f : 0f;
        if (!lands) (blow, toss) = (blow - toss, 0f);
        var (me, foe) = (sizes[I(side)], sizes[I(Other(side))]);
        // (its user is seen to strike as often as it lands, or as often as its batch has it)
        var limb = MoveStaging.BlowOf(data);
        var stage = MoveStaging.StageOf(shown.Move);
        int times = Math.Max(1, Math.Max(blows, lands ? stage?.Blows ?? 1 : 1));
        float between = MoveStaging.Between(times), holds = lands && way == ActWay.Strike ? limb == LandBlow.Hold ? HoldTime : stage?.Keeps ?? 0f : 0f;
        var act = new BodyAct
        {
            Limb = limb, Stage = stage, Blows = times, Between = between, Holds = holds, Toss = toss,
            Side = side, Move = shown.Move, Type = shown.Type, Way = way, Call = MoveStaging.CallOf(shown.Move), Thrown = MoveStaging.ThrownBy(shown.Move),
            Start = start, Blow = start + blow, Home = start + blow + (times - 1) * between + holds + HomeAfter(way), Lands = lands, Under = under, Above = above, Dark = way == ActWay.Burrow && (BodyMotions.WayOf(shown.Move) == GoneWay.Dark || stage is { Dark: true }),
            Seed = seed, Contact = MathF.Max(0.6f, frame.Length + Beyond[I(Other(side))] - foe.HalfWidth * 0.8f - MathF.Min(me.Reach, me.Tall) * 0.7f)
        };
        Set(act);
        if (lands && !doll) (struckBefore[I(Other(side))], struck[I(Other(side))]) = (struck[I(Other(side))], BlowOf(act, me, foe) with
        {
            Blows = times, Between = between, Held = holds, Over = stage is { Tosses: true }, Sinks = stage?.Sinks ?? 0f
        });
        if (lands && !doll) struck[I(Other(side))] = AsStaged(struck[I(Other(side))]!, stage) with { Batters = stage?.Batters ?? 0f };
        touch?.Acted(act, HomeOf(side), HomeOf(Other(side)), Toward(side), Across(side), me, foe);
        return act.Blow - BattleAnimator.ImpactTime - time;
    }

    /// <summary>How long after its blow a body is home again.</summary>
    private static float HomeAfter(ActWay way) => way switch
    {
        ActWay.Strike => Stay + Return,
        ActWay.Leap or ActWay.Burrow => Stay + Return + 0.25f,
        ActWay.Shoot => 0.95f,
        ActWay.Lash => 0.7f,
        _ => 0.8f
    };

    private static Struck BlowOf(BodyAct act, ActorSize me, ActorSize foe)
    {
        // The heavier the one that strikes beside the one that is struck, the further
        float weight = MathF.Sqrt(me.Tall / MathF.Max(0.2f, foe.Tall));
        float metres = MathF.Min(MostThrown, (0.3f + 0.5f * weight) * MathF.Min(1.2f, 0.5f + 0.5f * foe.Tall));
        var way = Toward(act.Side);
        return act.Way switch
        {
            ActWay.Strike when act.Stage is { Tosses: true } => new Struck(act.Blow, metres * 0.6f, 0.7f + 0.4f * MathF.Min(2f, foe.Tall), 0f, 0f, 0f, way, act.Seed),
            ActWay.Strike when act.Toss > 0f => new Struck(act.Blow - act.Toss, 0.25f, act.Stage!.Lifts, 0f, 0.4f, 0f, way, act.Seed) { Toss = act.Toss },
            ActWay.Strike when act.Holds > 0f => new Struck(act.Blow, metres * 0.4f, 0f, 0f, 0f, 0f, way, act.Seed) { Held = act.Holds },
            ActWay.Strike => new Struck(act.Blow, metres, act.Stage?.Lifts ?? 0f, 0f, 0f, 0f, way, act.Seed),
            ActWay.Leap => new Struck(act.Blow, 0.1f, 0f, 0f, 0.5f, 0f, way, act.Seed),
            ActWay.Burrow => new Struck(act.Blow, metres * 0.6f, 0.5f + 0.35f * MathF.Min(2f, me.Tall), 0.6f, 0f, 0f, way, act.Seed),
            ActWay.Lash => new Struck(act.Blow, metres * 0.7f, 0f, 0f, 0f, 0f, way, act.Seed),
            ActWay.Shoot => new Struck(act.Blow, metres * 0.6f, 0f, 0f, 0f, 0f, way, act.Seed),
            ActWay.Throw when act.Thrown == Thrown.Spikes => new Struck(act.Blow, metres * 0.4f, 0.4f, 0.2f, 0f, 0f, way, act.Seed),
            ActWay.Throw => new Struck(act.Blow, metres * 0.5f, 0f, 0.15f, 0f, 0f, way, act.Seed),
            _ => act.Call switch
            {
                CalledUp.Wave => new Struck(act.Blow, MostThrown, 0.6f, 0.9f, 0f, 0f, way, act.Seed),
                CalledUp.Wind => new Struck(act.Blow, metres * 0.9f, 0.12f, 0.35f, 0f, 0f, way, act.Seed),
                CalledUp.Tremor => new Struck(act.Blow, 0.12f, 0f, 0f, 0f, 0.45f, way, act.Seed),
                _ => new Struck(act.Blow, metres * 0.6f, 0f, 0f, 0f, 0f, way, act.Seed)
            }
        };
    }

    /// <summary>How much a heavy landing shakes the camera at a moment, 0 to 1.</summary>
    public float ShakeAt(float time)
    {
        float most = 0f;
        foreach (var act in acts)
        {
            if (act == null || time < act.Blow || !act.Lands && act.Way != ActWay.Leap) continue;
            var (amount, seconds) = act.Way switch
            {
                _ when act.Stage is { Crater: > 0f } => (0.9f, 0.7f), ActWay.Leap => (0.55f, 0.35f), ActWay.Burrow when !act.Dark => (0.45f, 0.35f), ActWay.Throw when act.Thrown is Thrown.Stones or Thrown.Snow => (0.5f, 0.6f), ActWay.Call when act.Stage is { Blast: > 0f } => (1.2f, 0.9f),
                ActWay.Call when act.Call == CalledUp.Tremor => (1.1f, 1.1f), ActWay.Call when act.Call == CalledUp.Wave => (0.45f, 0.6f), ActWay.Strike => act.Toss > 0f ? (0.7f, 0.4f) : (0.25f, 0.2f), _ => (0f, 1f)
            };
            // (a small one shakes nothing)
            amount *= Math.Clamp(sizes[I(act.Side)].Tall / 1.2f, 0.35f, 1.3f);
            most = MathF.Max(most, amount * (1f - Math.Clamp((time - act.Blow) / seconds, 0f, 1f)));
        }
        return most;
    }

    // ------------------------------------------------------------------ where everybody is

    private Vector3 HomeOf(BattleSide side) => frame.Feet(side);

    internal static float Smooth(float a, float b, float x)
    {
        float t = Math.Clamp((x - a) / (b - a), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>A side's body at a moment: at its place, at rest, unless an act or a blow has it.</summary>
    public ActorBody Of(BattleSide side, float time)
    {
        var body = new ActorBody { Feet = HomeOf(side) };
        if (ActOf(side, time) is { } act) Play(act, time, ref body);
        if (BlowOn(side, time) is { } blow) GivesWay(blow, sizes[I(side)], time - blow.At, ref body);
        return body;
    }

    /// <summary>How far along its line to the foe a side's body is, metres (its own place is nought), and how far through its act (0 to 1 at the blow, on to 2 at home).</summary>
    public (float Along, float Up, float Share) Progress(BodyAct act, float time)
    {
        var body = Of(act.Side, time);
        var from = body.Feet - HomeOf(act.Side);
        float share = time < act.Blow ? Math.Clamp((time - act.Start) / MathF.Max(0.01f, act.Blow - act.Start), 0f, 1f) : 1f + Math.Clamp((time - act.Blow) / MathF.Max(0.01f, act.Home - act.Blow), 0f, 1f);
        return (Vector3.Dot(from, Toward(act.Side)), MathF.Max(0f, from.Y), share);
    }

    private void Play(BodyAct act, float time, ref ActorBody body)
    {
        var me = sizes[I(act.Side)];
        float t = time - act.Start, since = time - act.Blow, blow = act.Blow - act.Start;
        var home = body.Feet;
        var toward = Toward(act.Side);
        body.Acting = true;
        float flurry = (act.Blows - 1) * act.Between, stays = Stay + flurry + act.Holds;
        if (act.Way is ActWay.Strike or ActWay.Leap) Strikes(act, time, ref body);
        void At(ref ActorBody b, float along, float up = 0f) => b.Feet = home + toward * along + Vector3.UnitY * up;
        switch (act.Way)
        {
            case ActWay.Strike:
                if (t < MoveStaging.Gather)
                {
                    body.Crouch = Smooth(0f, MoveStaging.Gather, t);
                    At(ref body, -0.18f * body.Crouch * MathF.Min(1.5f, me.Tall));
                }
                else if (since < -act.Toss)
                {
                    float u = (t - MoveStaging.Gather) / MathF.Max(0.01f, blow - act.Toss - MoveStaging.Gather);
                    float back = -0.18f * MathF.Min(1.5f, me.Tall), s = back + (act.Contact - back) * RunShare(u);
                    At(ref body, s, me.Flies ? 0.25f * me.Tall * Hump(u) : 0f);
                    Gait(ref body, me, s, Smooth(0f, 0.15f, u) * (1f - Smooth(0.9f, 1f, u)));
                    body.Crouch = 1f - Smooth(0f, 0.12f, u);
                    body.Pitch = 0.1f * Smooth(0f, 0.3f, u);
                    if (act.Stage is { Rolls: true } or { Whirls: true }) Turns(act, me, RunShare(u), ref body);
                }
                else if (since < 0f)
                {
                    // It has hold of its foe: bent to it, and up with it in both arms
                    float u = 1f + since / act.Toss;
                    At(ref body, act.Contact);
                    body.Crouch = 0.7f * Hump(Math.Clamp(u / 0.3f, 0f, 1f));
                    body.Heave = 0.34f * Smooth(0.1f, 0.4f, u) * (1f - Smooth(0.75f, 0.95f, u));
                }
                else if (since < stays)
                {
                    // Into it with every blow; one that has seized it stays on it
                    float u = act.Holds > 0f ? Math.Clamp(since / stays, 0f, 1f) : since < flurry ? Frac(since / act.Between) : (since - flurry) / Stay;
                    At(ref body, act.Contact + (act.Holds > 0f ? 0.3f : 0.12f) * me.Tall * Hump(u));
                }
                else GoHome(ref body, me, home, toward, act.Contact, since - stays);
                break;

            case ActWay.Leap:
            {
                float over = frame.Length - sizes[I(Other(act.Side))].HalfWidth * 0.2f, top = sizes[I(Other(act.Side))].Tall;
                if (!act.Lands) (over, top) = (act.Contact, 0f);
                if (t < MoveStaging.Crouch && !act.Above)
                {
                    body.Crouch = Smooth(0f, MoveStaging.Crouch, t);
                    body.Squash = 0.12f * body.Crouch;
                }
                else if (since < 0f)
                {
                    float begins = act.Above ? 0f : MoveStaging.Crouch, u = (t - begins) / MathF.Max(0.01f, blow - begins);
                    float end = top * 0.55f, apex = 1.1f + frame.Length * 0.16f + me.Tall * 0.3f + (act.Stage?.Soars ?? 0f);
                    // (out of the sky it comes down from over its own place, and is seen only as it does)
                    if (act.Above) At(ref body, over * (0.35f + 0.65f * u), end + 6.5f * (1f - u) * (1f - 0.4f * u));
                    else At(ref body, over * u, end * u + apex * 4f * u * (1f - u));
                    body.Airborne = true;
                    body.Leap = act.Above ? 0.55f + 0.4f * u : u;
                    body.Pitch = act.Above ? 0.75f : -0.35f + 1.0f * Smooth(0.3f, 0.95f, u);
                }
                else if (since < flurry)
                {
                    // Up off it and down on it again
                    At(ref body, over, top * 0.55f + 0.3f * MathF.Min(2f, me.Tall) * Hump(Frac(since / act.Between)));
                    body.Airborne = true;
                    body.Pitch = 0.45f;
                }
                else if ((since -= flurry) < Stay + 0.06f)
                {
                    float k = since / (Stay + 0.06f);
                    At(ref body, over, top * 0.55f * (1f - 0.3f * Hump(k)));
                    body.Airborne = top > 0f;
                    body.Landing = 0.22f * k;
                    body.Pitch = 0.6f * (1f - 0.4f * k);
                }
                else
                {
                    float k = (since - Stay - 0.06f) / 0.42f, mid = over * 0.5f;
                    if (k < 1f)
                    {
                        // Off the foe again, over the ground between
                        At(ref body, over + (mid - over) * k, top * 0.55f * (1f - k) + (0.5f + 0.35f * MathF.Min(2.5f, me.Tall)) * 4f * k * (1f - k));
                        body.Airborne = true;
                        body.Leap = 1f - 0.6f * k;
                        body.Pitch = 0.36f * (1f - k) - 0.15f * Hump(k);
                    }
                    else
                    {
                        body.Landing = Math.Clamp((since - Stay - 0.48f) / 0.4f, 0f, 1f);
                        GoHome(ref body, me, home, toward, mid, since - Stay - 0.48f, 0.72f);
                    }
                }
                break;
            }

            case ActWay.Burrow:
            {
                float dig = act.Under ? 0f : MoveStaging.Dig, deep = 1.15f, comes = frame.Length - 0.35f * me.Reach, lands = MathF.Max(act.Contact - 0.5f, frame.Length * 0.5f);
                if (t < dig)
                {
                    float k = Smooth(0.1f, 1f, t / dig);
                    body.Digging = 1f - Smooth(0.9f, 1f, t / dig);
                    body.Sunk = deep * k;
                    body.Pitch = act.Dark ? 0f : 0.5f * MathF.Sin(Math.Clamp(t / dig, 0f, 1f) * MathF.PI * 0.75f);
                }
                else if (since < 0f) body.Hidden = true;
                else if (since < 0.55f)
                {
                    // Up under the foe, over it and down before it
                    float u = since / 0.55f;
                    At(ref body, comes + (lands - comes) * u, 4f * u * (1f - u) * (0.45f + 0.5f * MathF.Min(2.5f, me.Tall)));
                    body.Sunk = deep * (1f - Smooth(0f, 0.2f, u));
                    body.Pitch = -0.6f * (1f - u);
                    body.Leap = 0.1f + 0.8f * u;
                    body.Airborne = true;
                }
                else
                {
                    body.Landing = Math.Clamp((since - 0.55f) / 0.4f, 0f, 1f);
                    GoHome(ref body, me, home, toward, lands, since - 0.55f, 0.8f);
                }
                break;
            }

            case ActWay.Shoot:
            {
                // It sets itself, and is driven back for as long as it lasts; then up to its place again
                float aim = Smooth(0f, 0.3f, t) * (1f - Smooth(blow - 0.22f, blow - 0.08f, t));
                float push = Smooth(blow - 0.18f, blow + 0.35f, t) * (1f - Smooth(blow + 0.5f, act.Home - act.Start, t)), far = me.Flies ? 0.3f : 0.42f * MathF.Sqrt(me.Tall);
                At(ref body, -far * push);
                body.Crouch = 0.6f * aim;
                body.Brace = Smooth(blow - 0.25f, blow - 0.05f, t) * (1f - Smooth(blow + 0.4f, blow + 0.7f, t));
                body.Pitch = -0.07f * push;
                // (a dance is danced before anything leaves it)
                if (act.Stage is { Whirls: true }) body.Spin = MathF.Tau * 2f * Smooth(0.02f, blow - 0.12f, t);
                if (since > 0.5f && push > 0.02f)
                {
                    body.Moving = MathF.Min(1f, push * 5f);
                    body.Walk = Frac(-far * push / MathF.Max(0.5f, me.Tall * 1.3f));
                }
                break;
            }

            case ActWay.Lash:
            {
                // Drawn back, and thrown forward as what it reaches with goes out; its feet stay where they are
                body.Crouch = 0.45f * Smooth(0f, 0.25f, t) * (1f - Smooth(blow - 0.2f, blow, t));
                body.Heave = Math.Clamp(t / (blow / 0.52f), 0f, 1f);
                if (!me.Flies) At(ref body, 0.14f * me.Tall * Smooth(blow - 0.2f, blow, t) * (1f - Smooth(blow + 0.25f, act.Home - act.Start, t)));
                break;
            }

            case ActWay.Throw:
            {
                // Reared and let go; stones answer a stamp, which comes before they fall
                bool stamps = act.Thrown == Thrown.Spikes || MoveStaging.FallsOnIt(act.Thrown, act.Stage);
                float lets = stamps ? 0.42f : 0.36f, whole = lets / 0.52f;
                body.Heave = Math.Clamp(t / whole, 0f, 1f);
                // (one thing after another: the arm goes with each)
                if (act.Blows > 1 && t > lets && t < lets + flurry) body.Heave = 0.52f - 0.12f * Hump(Frac((t - lets) / act.Between));
                else if (act.Blows > 1 && t >= lets + flurry) body.Heave = Math.Clamp((t - flurry) / whole, 0f, 1f);
                float hop = Math.Clamp((t - lets * 0.45f) / (lets * 0.62f), 0f, 1f);
                if (!me.Flies) At(ref body, 0.12f * me.Tall * Hump(Math.Clamp(t / whole, 0f, 1f)), 4f * hop * (1f - hop) * (stamps ? 0.26f : 0.12f) * me.Tall);
                body.Airborne = hop is > 0f and < 1f;
                body.Landing = stamps ? Math.Clamp((t - lets * 1.07f) / 0.35f, 0f, 1f) : 0f;
                break;
            }

            case ActWay.Call when act.Call == CalledUp.Tremor:
            {
                float hop = Math.Clamp((t - 0.18f) / MathF.Max(0.1f, blow - 0.18f), 0f, 1f);
                body.Crouch = Smooth(0f, 0.18f, t) * (1f - Smooth(0.18f, 0.28f, t));
                At(ref body, 0f, 4f * hop * (1f - hop) * (0.35f + 0.3f * MathF.Min(2.5f, me.Tall)));
                body.Airborne = hop is > 0f and < 1f;
                body.Leap = body.Airborne ? hop : 0f;
                body.Landing = since > 0f ? Math.Clamp(since / 0.45f, 0f, 1f) : 0f;
                break;
            }

            case ActWay.Call when act.Call == CalledUp.Wave:
            {
                // It rides up as the wave rises under it, and is set down behind it
                float over = Smooth(0.15f, 0.5f, t) * (1f - Smooth(0.6f, 0.95f, t));
                At(ref body, 0f, over * 0.55f * WaveHigh(me));
                body.Airborne = over > 0.05f;
                body.Heave = Math.Clamp(t / 0.8f, 0f, 1f);
                body.Pitch = 0.12f * over;
                break;
            }

            case ActWay.Call:
            {
                body.Crouch = 0.7f * Smooth(0f, 0.25f, t) * (1f - Smooth(blow - 0.3f, blow - 0.15f, t));
                body.Heave = act.Call == CalledUp.Wind ? 0f : Math.Clamp((t - 0.1f) / 0.9f, 0f, 1f);
                body.Brace = act.Call == CalledUp.Wind ? Smooth(0.25f, 0.45f, t) * (1f - Smooth(blow + 0.2f, blow + 0.6f, t)) : 0f;
                break;
            }

            default:
                if (!act.Dances)
                {
                    Poses(act.Stage?.Pose ?? LandPose.Stand, me, home, toward, t, ref body);
                    break;
                }
                float turn = Smooth(0.1f, 1.1f, t);
                body.Spin = MathF.Tau * 2f * turn;
                At(ref body, 0f, 0.14f * me.Tall * MathF.Abs(MathF.Sin(turn * MathF.PI * 4f)));
                body.Airborne = true;
                break;
        }
        TurnsOnTheWay(act, me, time, ref body);
        Rises(act, me, t, ref body);
    }

    /// <summary>What a body does on the spot (<see cref="LandPose"/>), over 1.2 seconds; its effect leaves it 0.35 in.</summary>
    private static void Poses(LandPose pose, ActorSize me, Vector3 home, Vector3 toward, float t, ref ActorBody body)
    {
        // Out by the effect's moment, held, and back
        float held = Smooth(0.05f, 0.33f, t) * (1f - Smooth(0.75f, 1.15f, t));
        switch (pose)
        {
            case LandPose.Cry:
                body.Crouch = 0.6f * Smooth(0f, 0.14f, t) * (1f - Smooth(0.18f, 0.32f, t));
                body.Brace = Smooth(0.18f, 0.34f, t) * (1f - Smooth(0.8f, 1.15f, t));
                body.Pitch = 0.08f * body.Brace;
                body.Feet = home + toward * (0.08f * me.Tall * body.Brace);
                break;
            case LandPose.Cast:
                body.Heave = Math.Clamp(t / 0.7f, 0f, 1f);
                break;
            case LandPose.Stare:
                body.Crouch = 0.55f * held;
                body.Feet = home + toward * (0.24f * MathF.Min(1.6f, me.Tall) * held);
                body.Moving = Hump(Math.Clamp(t / 0.33f, 0f, 1f)) * 0.6f;
                body.Walk = 0.5f * held;
                break;
            case LandPose.Hop:
            {
                float u = Math.Clamp(t / 1.15f, 0f, 1f) * 3f, up = u >= 3f ? 0f : Hump(Frac(u));
                body.Feet = home + Vector3.UnitY * (up * 0.34f * MathF.Min(2f, me.Tall));
                body.Squash = 0.14f * (1f - up) * Smooth(0f, 0.1f, t) * (1f - Smooth(1f, 1.15f, t));
                body.Airborne = up > 0.05f;
                body.Pitch = me.Plan == BodyPlan.Fish ? 0.35f * MathF.Sin(u * MathF.Tau) * MathF.Min(1f, up * 3f) : 0f;
                break;
            }
            case LandPose.Dash:
            {
                float swing = MathF.Sin(Math.Clamp(t / 1.15f, 0f, 1f) * MathF.Tau * 3f);
                body.Feet = home + new Vector3(-toward.Z, 0f, toward.X) * (swing * 0.42f * MathF.Min(1.8f, me.Tall));
                body.Moving = body.Run = MathF.Min(1f, held * 1.4f);
                body.Walk = Frac(t * 4.5f);
                break;
            }
            case LandPose.Wag:
                body.Spin = MathF.PI * Smooth(0f, 0.28f, t) + MathF.PI * Smooth(0.85f, 1.15f, t) + 0.3f * MathF.Sin(t * 21f) * held;
                body.Crouch = 0.35f * held;
                break;
            case LandPose.Scrape:
                body.Spin = MathF.PI * Smooth(0f, 0.2f, t) + MathF.PI * Smooth(0.85f, 1.15f, t);
                body.Digging = 0.8f * Smooth(0.08f, 0.24f, t) * (1f - Smooth(0.65f, 0.9f, t));
                break;
            case LandPose.Summon:
                body.Crouch = 0.6f * Smooth(0f, 0.15f, t) * (1f - Smooth(0.18f, 0.35f, t));
                body.Heave = t < 0.35f ? 0.34f * Smooth(0.1f, 0.35f, t) : t < 0.8f ? 0.34f : Math.Clamp(0.34f + 0.66f * (t - 0.8f) / 0.4f, 0f, 1f);
                break;
            case LandPose.Curl:
                body.Crouch = held;
                body.Squash = 0.1f * held;
                break;
            case LandPose.Guard:
                // Out before what stands behind it, set against whatever comes
                body.Feet = home + toward * (0.3f * MathF.Min(1.6f, me.Tall) * held);
                body.Crouch = 0.45f * held;
                body.Brace = 0.85f * held;
                body.Moving = Hump(Math.Clamp(t / 0.33f, 0f, 1f)) * 0.6f;
                body.Walk = 0.5f * held;
                break;
            case LandPose.Sway:
            {
                float swing = MathF.Sin(Math.Clamp(t / 1.15f, 0f, 1f) * MathF.Tau * 2f);
                body.Feet = home + new Vector3(-toward.Z, 0f, toward.X) * (swing * 0.16f * MathF.Min(1.8f, me.Tall));
                body.Yaw = 0.5f * swing;
                body.Squash = 0.06f * held * MathF.Abs(swing);
                break;
            }
            default:
                MorePoses(pose, me, home, toward, t, ref body);
                break;
        }
    }

    /// <summary>
    /// The blow itself, by the limb it is struck with: wound up on the last of the way, landing at its moment, and let go;
    /// of several, each has its own and the arms and feet take turns. A tail is brought round by the body's own turn.
    /// </summary>
    private static void Strikes(BodyAct act, float time, ref ActorBody body)
    {
        int k = act.Between > 0f ? Math.Clamp((int)MathF.Round((time - act.Blow) / act.Between), 0, act.Blows - 1) : 0;
        float local = time - act.Blow - k * act.Between;
        float before = k == 0 ? WindUp : act.Between * 0.5f, after = k == act.Blows - 1 ? LetGo + act.Holds : act.Between * 0.5f;
        if (local <= -before || local >= after) return;
        body.Limb = act.Limb;
        body.BlowSide = ((act.Seed / 7919 + k) & 1) == 0 ? 1f : -1f;
        body.Blow = local < 0f ? 0.5f * (1f + local / before)
            // (what has hold of its foe keeps it until it lets go)
            : local < act.Holds ? 0.5f : 0.5f + 0.5f * (local - act.Holds) / (after - act.Holds);
        if (act.Limb == LandBlow.Tail) body.Spin += MathF.Tau * Smooth(0f, 1f, body.Blow) * body.BlowSide;
    }

    /// <summary>How long a limb is wound up before its blow and let go after it, seconds.</summary>
    public const float WindUp = 0.26f, LetGo = 0.36f;

    /// <summary>How far along a run is at a share of its time: quickening from the first step.</summary>
    internal static float RunShare(float u) => 0.55f * u * u + 0.45f * MathF.Pow(Math.Clamp(u, 0f, 1f), 1.15f);

    /// <summary>How high the wave a body calls up stands, metres.</summary>
    internal static float WaveHigh(ActorSize me) => 1.5f + 0.3f * MathF.Min(3f, me.Tall);

    private static float Hump(float u) => u is <= 0f or >= 1f ? 0f : 4f * u * (1f - u);
    private static float Frac(float x) => x - MathF.Floor(x);

    /// <summary>One that goes rolled up turns over as often as its way is long, a top three times about itself; both arrive the way they set off (IP7).</summary>
    private static void Turns(BodyAct act, ActorSize me, float way, ref ActorBody body)
    {
        way = Math.Clamp(way, 0f, 1f);
        if (act.Stage!.Whirls) body.Spin += MathF.Tau * 3f * way * (((act.Seed / 7919) & 1) == 0 ? 1f : -1f);
        if (!act.Stage.Rolls) return;
        body.Pitch = MathF.Tau * Math.Clamp(MathF.Round(act.Contact / (MathF.PI * MathF.Max(0.3f, me.Tall))), 1f, 5f) * way;
        float curled = Smooth(0f, 0.12f, way) * (1f - Smooth(0.92f, 1f, way));
        (body.Crouch, body.Squash, body.Run, body.Moving) = (MathF.Max(body.Crouch, curled), 0.14f * curled, 0f, 0f);
        // (what turns over is no foot's business: no slope tips it)
        body.Airborne = curled > 0.5f;
    }

    // The gait by how far the feet have come: a stride longer at a run than at a walk
    private static void Gait(ref ActorBody body, ActorSize me, float walked, float run)
    {
        body.Moving = 1f;
        body.Run = run;
        body.Walk = Frac(walked / MathF.Max(0.6f, me.Tall * (me.Plan == BodyPlan.Quadruped ? 2.1f : 1.7f)));
    }

    /// <summary>
    /// Home from where the blow left it, facing the foe all the way: a light one springs back in three hops, one that is
    /// large steps back, what flies or slides goes as it goes.
    /// </summary>
    private static void GoHome(ref ActorBody body, ActorSize me, Vector3 home, Vector3 toward, float from, float t, float seconds = Return)
    {
        float k = Math.Clamp(t / seconds, 0f, 1f);
        if (me.Flies || me.Plan is BodyPlan.Serpent or BodyPlan.Fish || me.Tall > 2.2f)
        {
            float s = from * (1f - Smooth(0f, 1f, k));
            body.Feet = home + toward * s + Vector3.UnitY * (me.Flies ? 0.18f * MathF.Min(2f, me.Tall) * Hump(k) : 0f);
            body.Moving = MathF.Min(1f, 6f * k * (1f - k) * 1.2f);
            body.Walk = Frac(s / MathF.Max(0.6f, me.Tall * 1.3f));
            return;
        }
        (float A, float B, float S0, float S1)[] hops = { (0f, 0.45f, 0f, 0.5f), (0.45f, 0.75f, 0.5f, 0.8f), (0.75f, 1f, 0.8f, 1f) };
        foreach (var (a, b, s0, s1) in hops)
        {
            if (k < a || k > b) continue;
            float u = (k - a) / (b - a), s = s0 + (s1 - s0) * u, up = Hump(u);
            body.Feet = home + toward * (from * (1f - s)) + Vector3.UnitY * (up * (0.22f + 0.26f * me.Tall) * (s1 - s0) * 2f);
            body.Airborne = up > 0.05f;
            body.Pitch = -0.14f * up;
            body.Leap = MathF.Max(body.Leap, 0.5f * up);
            break;
        }
    }

    /// <summary>Where the three hops of a spring home come down, as shares of its way and of its time.</summary>
    internal static readonly (float Way, float Time)[] HopsHome = { (0.5f, 0.45f), (0.8f, 0.75f), (1f, 1f) };

    private static void GivesWay(Struck blow, ActorSize me, float since, ref ActorBody body)
    {
        if (LiftedOrTripped(blow, me, since, ref body) || Battered(blow, me, since, ref body)) return;
        if (since < blow.Toss)
        {
            // Lifted off its feet, over once in the air, and down on its back as the blow
            float u = since / blow.Toss;
            float up = u < 0.62f ? Smooth(0.06f, 0.62f, u) : 1f - (u - 0.62f) / 0.38f * ((u - 0.62f) / 0.38f);
            body.Feet += Vector3.UnitY * (blow.Up * up);
            body.Airborne = true;
            body.Pitch -= MathF.Tau * Smooth(0.25f, 1f, u);
            body.Reel = 0.2f * Smooth(0f, 0.2f, u);
            return;
        }
        since -= blow.Toss;
        if (since < blow.Held)
        {
            // Pressed and shaken where it stands for as long as it is held
            float shut = Smooth(0f, 0.1f, since) * (1f - Smooth(blow.Held - 0.08f, blow.Held, since));
            body.Squash += 0.07f * shut * (1f + MathF.Sin(since * 24f));
            body.Pitch -= 0.1f * shut * (1f + 0.6f * MathF.Sin(since * 24f));
            body.Feet += blow.Way * (0.08f * me.Tall * shut * MathF.Sin(since * 24f));
            return;
        }
        since -= blow.Held;
        float last = (blow.Blows - 1) * blow.Between;
        if (since < last)
        {
            // Jolted by each of several, and back on its feet for the next
            float jab = Hump(Frac(since / blow.Between));
            body.Feet += blow.Way * (MathF.Min(0.22f * me.Tall, blow.Metres * 0.4f) * jab);
            body.Pitch -= 0.16f * jab;
            body.Squash += 0.08f * jab;
            return;
        }
        since -= last;
        float k = since / GiveWay;
        float push = k < 0.16f ? Smooth(0f, 0.16f, k) : 1f - Smooth(0.42f, 1f, k);
        body.Feet += blow.Way * (blow.Metres * push);
        body.Yaw += blow.Turn * push;
        body.Reel = blow.Press > 0f || blow.Jolt > 0f ? 0f : k;
        body.Pitch -= 0.12f * push;
        if (blow.Up > 0f && blow.Toss <= 0f)
        {
            float u = Math.Clamp(since / 0.55f, 0f, 1f);
            body.Feet += Vector3.UnitY * (blow.Up * Hump(u));
            body.Airborne |= u is > 0f and < 1f;
            body.Pitch -= blow.Over ? MathF.Tau * Smooth(0f, 1f, u) : 0.6f * MathF.Sin(u * MathF.PI);
            body.Landing = Math.Clamp((since - 0.55f) / 0.35f, 0f, 1f);
        }
        if (blow.Sinks > 0f) body.Sunk += blow.Sinks * Smooth(0f, 0.3f, since) * (1f - Smooth(0.55f, 0.9f, since));
        if (blow.Press > 0f) body.Squash = blow.Press * (since < 0.07f ? since / 0.07f : 1f - Smooth(0.2f, 0.6f, since));
        if (blow.Jolt > 0f && since < 0.85f)
        {
            float left = 1f - since / 0.85f;
            body.Feet += Vector3.UnitY * (MathF.Abs(MathF.Sin(since * 14f)) * blow.Jolt * left);
            body.Airborne = true;
            body.Pitch += 0.22f * MathF.Sin(since * 17f) * left;
        }
        // (what stands walks back up to its place; what flies drifts)
        if (!me.Flies && k > 0.42f && blow.Metres > 0.2f)
        {
            body.Moving = MathF.Max(body.Moving, 0.8f * push);
            body.Walk = Frac(-blow.Metres * push / MathF.Max(0.5f, me.Tall * 1.3f));
        }
    }
}
