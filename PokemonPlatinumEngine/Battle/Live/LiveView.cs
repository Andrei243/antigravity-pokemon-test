using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>A move's shape on the ground as it is shown: how much of it the glow has filled (nought while its user only gets ready), and how much of it is left once it has landed or come to nothing.</summary>
public readonly record struct LiveShapeShown(LiveAct Act, bool GettingReady, float Filled, float Left);

/// <summary>A line of the feed: what it says, who says it (a trainer), and how long it has been up.</summary>
public sealed class LiveLine
{
    public required string Text { get; init; }
    public string? Speaker { get; init; }
    public float Age { get; internal set; }
}

/// <summary>
/// What a battle in real time looks like at a moment (plan 49 · LB4; style guide, "A battle in real time"): everyone's
/// place between two of the clock's ticks, the shapes on the ground, the cooldowns' rings, the trainer's hits, the feed
/// of lines and the camera. It reads the driver and changes nothing of it: a battle watched through one is the battle
/// that isn't. One unit is a metre. GPU-free.
/// </summary>
public sealed class LiveView
{
    /// <summary>The least and the most a Pokémon is drawn tall, in metres, and what each metre over two counts for.</summary>
    public const float Smallest = 0.5f, Tallest = 3.6f, OverTwo = 0.3f;

    /// <summary>A shape's stay on the ground after its move has landed, and after it came to nothing, in seconds.</summary>
    public const float ShapeLeaves = 0.2f, ShapeBreaks = 0.12f;

    /// <summary>The feed: three lines, each up for so long and fading over its last part.</summary>
    public const int FeedLines = 3;
    public const float LineStays = 3.6f, LineFades = 0.6f;

    /// <summary>How long the picture's edge is red after a hit on the trainer.</summary>
    public const float TrainerHitTime = 0.8f;

    /// <summary>A body carried by its move is seen going for so many ticks before it lands, at the most.</summary>
    public const int GoesFor = 8;

    /// <summary>One that is out of sight for its move is brought over its mark in so many ticks from its being laid, before it is seen coming back.</summary>
    public const int CrossesFor = 5;

    /// <summary>A body that is somewhere else at once (a move that carried it, a push) comes there with this half-life, in seconds.</summary>
    public const float SlipHalfLife = 0.045f;

    private sealed class Body
    {
        public Vector3 Was, Now, Shown, Slip;
        public float Yaw;
        public Pokemon? Out;
        public LiveAct? Act;
        public bool Placed;

        /// <summary>How far it has walked, in metres, and how fast it goes now.</summary>
        public float Walked, Pace;
    }

    private readonly LiveBattle battle;
    private readonly Body[] bodies = { new(), new(), new() };
    private readonly List<(LiveAct Act, bool Landed, float Age)> leaving = new();
    private readonly Dictionary<(Pokemon, int), int> cooldowns = new();
    private readonly List<LiveLine> feed = new();
    private float trainerHitFor;

    /// <summary>How much of a tick has gone by since the last one, 0 to 1.</summary>
    public float Share { get; private set; }

    public LiveCamera Camera { get; } = new();

    /// <summary>Seconds since a wild Pokémon's move took the trainer in; −1 for none lately.</summary>
    public float TrainerHitAge { get; private set; } = -1f;

    /// <summary>The hits on the trainer that still count toward a stun.</summary>
    public int TrainerHits { get; private set; }

    /// <summary>The player's Pokémon stands stunned for the trainer's third hit.</summary>
    public bool Stunned => battle.Tick < stunnedUntil;
    private int stunnedUntil;

    /// <summary>What was just refused, over the picture's middle for as long as a line of the feed; null for nothing.</summary>
    public LiveLine? Refused { get; private set; }

    /// <summary>The foe is watched whether it is held in sight or not: a ball is on its way to it.</summary>
    public bool WatchesTheFoe { get; set; }

    /// <summary>And from up close: the ball has opened at it.</summary>
    public bool UpClose { get; set; }

    /// <summary>The feed, the newest last.</summary>
    public IReadOnlyList<LiveLine> Feed => feed;

    public LiveView(LiveBattle battle)
    {
        this.battle = battle;
        Read();
        Advance(0f, 0f);
    }

    /// <summary>How tall a Pokémon is drawn: its own height, the smallest a little larger and the giants drawn in.</summary>
    public static float DrawnHeight(float metres) => Math.Clamp(metres <= 2f ? metres : 2f + (metres - 2f) * OverTwo, Smallest, Tallest);

    // ---------------------------------------------------------------- what the clock did

    /// <summary>Everyone's places after a tick has been played.</summary>
    public void Read()
    {
        foreach (var who in new[] { LiveWho.Trainer, LiveWho.Mine, LiveWho.Foe })
        {
            var (body, now) = (bodies[(int)who], BodyOf(who));
            var at = Metres(now.At);
            var before = body.Act;
            body.Act = now.Act;
            if (!body.Placed || body.Out != now.Out && now.Out != null)
            {
                (body.Was, body.Now, body.Slip, body.Shown, body.Yaw) = (at, at, default, at, YawOf(now.Facing));
                (body.Out, body.Placed) = (now.Out, true);
                continue;
            }
            // One set down somewhere else at once comes there from where it was seen
            bool jumped = Vector3.Distance(at, body.Now) > 0.45f;
            body.Was = jumped ? at : body.Now;
            body.Now = at;
            if (jumped || before != body.Act && before != null && before.Shape.Carries) body.Slip = body.Shown - at;
        }
        if (battle.Tick >= trainerHitFor) TrainerHits = 0;
    }

    /// <summary>One of the clock's own events: the shapes that leave the ground, a cooldown begun, the trainer hit.</summary>
    public void Tell(BattleEvent happening)
    {
        switch (happening)
        {
            case Landed landed when bodies[landed.Place.Side == BattleSide.Player ? 1 : 2].Act is { } act:
                leaving.Add((act, true, 0f));
                break;
            case WindUpBroken broken when bodies[broken.Place.Side == BattleSide.Player ? 1 : 2].Act is { } act:
                leaving.Add((act, false, 0f));
                break;
            case Cooldown away when battle.Core.At(away.Place).Pokemon is { } theirs:
                cooldowns[(theirs, away.Slot)] = away.Ticks;
                break;
            case TrainerStruck struck:
                TrainerHitAge = 0f;
                TrainerHits = struck.Lately;
                trainerHitFor = battle.Tick + (struck.Stuns ? LiveTimes.Stun : LiveTimes.TrainerHitsWithin);
                if (struck.Stuns) stunnedUntil = battle.Tick + LiveTimes.Stun;
                break;
        }
    }

    public void Say(string text, string? speaker = null)
    {
        feed.Add(new LiveLine { Text = text, Speaker = speaker });
        if (feed.Count > FeedLines) feed.RemoveAt(0);
    }

    /// <summary>Says why something can't be done now, a menu open or not.</summary>
    public void Refuse(string why) => Refused = new LiveLine { Text = why };

    /// <summary>What goes on with the clock standing and a menu open: only the line that refused something grows old.</summary>
    public void Stand(float dt)
    {
        if (Refused is { } line && (line.Age += dt) >= LineStays) Refused = null;
    }

    // ---------------------------------------------------------------- the frame

    /// <summary>A frame of so many seconds, <paramref name="share"/> of a tick after the last one.</summary>
    public void Advance(float dt, float share, float shoulders = 0f)
    {
        Share = Math.Clamp(share, 0f, 1f);
        for (int i = 0; i < bodies.Length; i++)
        {
            var b = bodies[i];
            var before = b.Shown;
            b.Slip *= MathF.Pow(0.5f, dt / SlipHalfLife);
            var at = Vector3.Lerp(b.Was, b.Now, Share);
            // (between the last tick and the one before it, so that there is always a place to walk to; on its way with a move that carries it)
            if (b.Act is { Shape.Carries: true } act) at += (GoalOf(act, i == 2 ? LiveWho.Mine : LiveWho.Foe) - at) * Going(act);
            b.Shown = at + b.Slip;
            float want = YawOf(BodyOf((LiveWho)i).Facing);
            b.Yaw = LiveCamera.Wrap(b.Yaw + LiveCamera.Wrap(want - b.Yaw) * (1f - MathF.Exp(-14f * dt)));
            float gone = Vector3.Distance(before, b.Shown);
            b.Walked += gone;
            if (dt > 0f) b.Pace += (gone / dt - b.Pace) * (1f - MathF.Exp(-12f * dt));
        }
        for (int i = leaving.Count - 1; i >= 0; i--)
        {
            var (act, landed, age) = leaving[i];
            if (age + dt >= (landed ? ShapeLeaves : ShapeBreaks)) leaving.RemoveAt(i);
            else leaving[i] = (act, landed, age + dt);
        }
        if (TrainerHitAge >= 0f && (TrainerHitAge += dt) >= TrainerHitTime) TrainerHitAge = -1f;
        foreach (var line in feed) line.Age += dt;
        feed.RemoveAll(l => l.Age >= LineStays);
        Stand(dt);
        Camera.Advance(dt, At(LiveWho.Trainer), battle.Locked || WatchesTheFoe ? At(LiveWho.Foe) : null, bodies[2].Out is { } foe ? DrawnHeight(foe.Height * foe.Scale) : 0f, shoulders, UpClose);
    }

    // ---------------------------------------------------------------- what is shown

    private LiveBody BodyOf(LiveWho who) => who switch { LiveWho.Trainer => battle.Trainer, LiveWho.Mine => battle.MyBody, _ => battle.FoeBody };

    public static Vector3 Metres(LivePoint p) => new(p.X / 100f, 0f, p.Z / 100f);

    /// <summary>The way someone looks, in radians: nought is +Z.</summary>
    public static float YawOf(LivePoint way) => MathF.Atan2(way.X, way.Z);

    /// <summary>Where someone's feet are drawn, a side-step's leap apart (<see cref="Leap"/>).</summary>
    public Vector3 At(LiveWho who) => bodies[(int)who].Shown;
    public float YawOf(LiveWho who) => bodies[(int)who].Yaw;
    public float Walked(LiveWho who) => bodies[(int)who].Walked;
    public float Pace(LiveWho who) => bodies[(int)who].Pace;

    /// <summary>The way the trainer turns to where they stand: to the foe held in sight, or as they last walked.</summary>
    public float TrainerLooks => battle.Locked || WatchesTheFoe ? MathF.Atan2(At(LiveWho.Foe).X - At(LiveWho.Trainer).X, At(LiveWho.Foe).Z - At(LiveWho.Trainer).Z) : YawOf(LiveWho.Trainer);

    /// <summary>How far through its side-step a Pokémon is, 0 to 1; −1 for none.</summary>
    public float SideStep(LiveWho who)
    {
        float left = BodyOf(who).DodgesUntil - battle.Tick - Share;
        return left <= 0f || left > LiveTimes.Dodge ? -1f : 1f - left / LiveTimes.Dodge;
    }

    /// <summary>The move a Pokémon has under way.</summary>
    public LiveAct? ActOf(LiveWho who) => bodies[(int)who].Act;

    /// <summary>The ticks until a move lands, in seconds.</summary>
    public float LandsIn(LiveAct act) => (act.LandsAt - battle.Tick - Share) / LiveTimes.TicksPerSecond;

    /// <summary>How far a body has gone with the move that carries it: the last of its wind-up and its way there.</summary>
    private float Going(LiveAct act)
    {
        // Whoever goes up, under or out of sight comes back on its mark: it crosses while nobody sees it
        if (act.Shape.Gathers > 0 && battle.Core.At(act.Who).IsElsewhere)
            return Math.Clamp((battle.Tick + Share - act.Told - act.Shape.Gathers) / CrossesFor, 0f, 1f);
        float ticks = Math.Min(GoesFor, act.LandsAt - act.Told - act.Shape.Gathers), left = act.LandsAt - battle.Tick - Share;
        float t = Math.Clamp(1f - left / Math.Max(1f, ticks), 0f, 1f);
        return t * t;
    }

    /// <summary>Where a move carries its user: the circle's middle, or down its band as far as whoever stands in the way.</summary>
    private Vector3 GoalOf(LiveAct act, LiveWho foe)
    {
        if (act.Shape.Shape == LiveShape.Circle)
        {
            // Beside whoever stands on the mark, as far as the driver will set it down there, and never inside them
            var (spot, there) = (Metres(act.Spot), Metres(BodyOf(foe).At));
            float apart = (act.UserRadius + BodyOf(foe).Radius) / 100f;
            if (Vector3.Distance(spot, there) >= apart || !battle.Core.At(foe == LiveWho.Mine ? LiveBattle.Mine : LiveBattle.Foe).IsActive) return spot;
            var back = Metres(act.From) - there;
            return there + (back.LengthSquared() < 1e-4f ? Vector3.UnitZ : Vector3.Normalize(back)) * apart;
        }
        var (from, way) = (Metres(act.From), new Vector3(act.Way.X / 1000f, 0f, act.Way.Z / 1000f));
        float far = act.Shape.Reach / 100f;
        var other = BodyOf(foe);
        if (act.Holds(other.At, other.Radius)) far = Math.Clamp(Vector3.Dot(Metres(other.At) - from, way) - (act.UserRadius + other.Radius) / 100f, 0f, far);
        return from + way * far;
    }

    /// <summary>The spot of the ground a move is let go at: the circle's middle, where the other stands in its band, or the band's far end with nobody in it.</summary>
    public Vector3 SpotOf(LiveAct act)
    {
        var foe = act.Who.Side == BattleSide.Player ? LiveWho.Foe : LiveWho.Mine;
        switch (act.Shape.Shape)
        {
            case LiveShape.Circle: return Metres(act.Spot);
            case LiveShape.Strike or LiveShape.Line:
                var (from, way) = (Metres(act.From), new Vector3(act.Way.X / 1000f, 0f, act.Way.Z / 1000f));
                return from + way * Math.Clamp(Vector3.Dot(At(foe) - from, way), act.UserRadius / 100f, (act.UserRadius + act.Shape.Reach) / 100f);
            default: return At(foe);
        }
    }

    /// <summary>Every shape on the ground now; a move for its user alone lays none.</summary>
    public IEnumerable<LiveShapeShown> Shapes()
    {
        foreach (var who in new[] { LiveWho.Mine, LiveWho.Foe })
        {
            if (bodies[(int)who].Act is not { } act || act.Shape.Shape == LiveShape.Self) continue;
            float since = battle.Tick + Share - act.Told - act.Shape.Gathers;
            yield return new(act, since < 0f, Math.Clamp(since / Math.Max(1f, act.Shape.WindUp + act.Shape.Travel), 0f, 1f), 1f);
        }
        foreach (var (act, landed, age) in leaving)
        {
            if (act.Shape.Shape == LiveShape.Self) continue;
            float filled = landed ? 1f : Math.Clamp((battle.Tick - act.Told - act.Shape.Gathers) / (float)Math.Max(1, act.Shape.WindUp + act.Shape.Travel), 0f, 1f);
            yield return new(act, false, filled, 1f - age / (landed ? ShapeLeaves : ShapeBreaks));
        }
    }

    /// <summary>A shape's outline on the ground, in metres: what is drawn is what <see cref="LiveAct.Holds"/> asks, to the centimetre.</summary>
    /// <param name="outward">How far from its beginning (a band's user, a circle's middle) to its end, 0 to 1.</param>
    /// <param name="across">Across a band from one side to the other, or round a circle, 0 to 1.</param>
    public static Vector3 PointOf(LiveAct act, float outward, float across)
    {
        var shape = act.Shape;
        if (shape.Shape is LiveShape.Strike or LiveShape.Line)
        {
            var way = new Vector3(act.Way.X / 1000f, 0f, act.Way.Z / 1000f);
            float along = (act.UserRadius + shape.Reach * outward) / 100f;
            return Metres(act.From) + way * along + new Vector3(way.Z, 0f, -way.X) * ((across - 0.5f) * 2f * shape.Half / 100f);
        }
        float turn = across * MathF.Tau, r = shape.Half / 100f * outward;
        return Metres(shape.Shape == LiveShape.Circle ? act.Spot : act.From) + new Vector3(MathF.Sin(turn) * r, 0f, MathF.Cos(turn) * r);
    }

    /// <summary>How far a move of the player's Pokémon has come back (1 for ready), and the seconds until it is.</summary>
    public (float Back, float Seconds) CooldownOf(int slot)
    {
        if (battle.Core.At(LiveBattle.Mine).Pokemon is not { } mine) return (1f, 0f);
        float left = battle.ReadyAt(mine, slot) - battle.Tick - Share;
        if (left <= 0f) return (1f, 0f);
        int whole = Math.Max(1, cooldowns.GetValueOrDefault((mine, slot), (int)MathF.Ceiling(left)));
        return (Math.Clamp(1f - left / whole, 0f, 1f), left / LiveTimes.TicksPerSecond);
    }

    /// <summary>The seconds until the trainer's hands are free again, nought for free; and those left to choose who comes in for a fallen Pokémon, below nought with nobody to choose for.</summary>
    public float HandsBusy => Math.Max(0f, (battle.HandsFreeAt - battle.Tick - Share) / LiveTimes.TicksPerSecond);
    public float ChoosesFor => battle.MyBody.DownSince < 0 || battle.MyBody.Calling >= 0 || battle.IsOver ? -1f
        : Math.Max(0f, (battle.MyBody.DownSince + LiveTimes.PlayerSends - battle.Tick - Share) / LiveTimes.TicksPerSecond);

    /// <summary>How far the side-step has come back, 1 for ready.</summary>
    public float SideStepBack => Math.Clamp(1f - (battle.MyBody.DodgeReady - battle.Tick - Share) / LiveTimes.DodgeAgain, 0f, 1f);
}
