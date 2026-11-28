using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models.Cabinets;

/// <summary>What the player holds in one frame of the pinball table: the two flippers and the plunger's press.</summary>
public readonly record struct PinballInput(bool Left, bool Right, bool Launch = false);

/// <summary>What happened in a frame of the pinball table, for the screen's sounds and lines.</summary>
[Flags]
public enum PinballEvent
{
    None = 0,
    Launched = 1,
    Bumper = 2,
    Lane = 4,
    Spinner = 8,
    Target = 16,
    /// <summary>A lane was lit its third time, so a species stands on the centre target.</summary>
    SpeciesShown = 32,
    /// <summary>The shown species was hit for its bonus.</summary>
    Bonus = 64,
    Drain = 128,
    Flip = 256
}

/// <summary>A wall of the table: a straight segment.</summary>
public readonly record struct PinballWall(Vector2 A, Vector2 B);

/// <summary>A round bumper of the table.</summary>
public readonly record struct PinballBumper(Vector2 At, float Radius);

/// <summary>
/// A pinball table of ours (plan 42 · PS10; rulings, "The pinball table"; an idea from Pokémon Pinball): a ball on
/// straight walls, three bumpers, three lanes, a spinner, a centre target and two flippers, stepped eight times a frame
/// in single precision. Every kick draws on the table's own generator, so a game is a pure function of its seed and the
/// flippers' and the plunger's presses. A lane lit three times shows a species of the Pokédex's seen on the centre
/// target, hit for a bonus. GPU-free; coins only.
/// </summary>
public sealed class Pinball
{
    public const float Width = 400, Height = 720;
    public const float BallRadius = 11;
    public const int Substeps = 8;
    /// <summary>The frames a second the table is stepped at.</summary>
    public const int Rate = 60;
    public const int Balls = 3;

    /// <summary>Gravity down the table, in units a frame a frame.</summary>
    public const float Gravity = 0.13f;

    /// <summary>The ball's fastest, in units a frame: a substep moves less than its radius, so it passes through nothing.</summary>
    public const float MaxSpeed = 18f;

    public const float PlungerSpeed = 15.5f;

    /// <summary>A ball played longer than this drains: the flippers give out, so a ball always ends.</summary>
    public const int LongestBall = Rate * 90;

    /// <summary>A ball this still for this long, with no flipper held, is nudged.</summary>
    public const int StillFrames = Rate * 3;

    /// <summary>The ball's start at the foot of the plunger's lane.</summary>
    public static readonly Vector2 PlungerSpot = new(362, 680);

    /// <summary>The walls: the outside, the top's curve, the plunger's lane, the slopes to the flippers and the lanes' dividers.</summary>
    public static readonly IReadOnlyList<PinballWall> Walls = new PinballWall[]
    {
        new(new(20, 720), new(20, 130)),
        new(new(20, 130), new(62, 52)),
        new(new(62, 52), new(140, 20)),
        new(new(140, 20), new(290, 20)),
        new(new(290, 20), new(352, 52)),
        new(new(352, 52), new(380, 130)),
        new(new(380, 130), new(380, 720)),
        // The plunger's lane, with its floor
        new(new(345, 150), new(345, 720)),
        new(new(345, 695), new(380, 695)),
        // The slopes down to the flippers
        new(new(20, 548), new(112, 645)),
        new(new(345, 548), new(252, 645)),
        // The lanes' dividers
        new(new(147, 76), new(147, 128)),
        new(new(222, 76), new(222, 128)),
        // A slope that turns a ball down off the spinner's side
        new(new(20, 420), new(52, 465))
    };

    public static readonly IReadOnlyList<PinballBumper> Bumpers = new PinballBumper[]
    {
        new(new(125, 205), 24), new(new(243, 205), 24), new(new(184, 272), 24)
    };

    /// <summary>Where each lane's lamp is, between the dividers: crossing the line there lights it.</summary>
    public static readonly IReadOnlyList<Vector2> Lanes = new Vector2[] { new(110, 105), new(184, 105), new(260, 105) };
    public const float LaneHalf = 28;
    /// <summary>The times a lane is lit before it shows a species.</summary>
    public const int LaneFull = 3;

    /// <summary>The spinner: a line across the left side, crossed to spin it.</summary>
    public static readonly PinballWall Spinner = new(new(30, 350), new(88, 350));

    public static readonly PinballBumper Target = new(new(184, 375), 22);

    public const float FlipperLength = 56, FlipperRadius = 7;
    public static readonly Vector2 LeftPivot = new(112, 645), RightPivot = new(252, 645);
    /// <summary>A flipper's angle below the level at rest, and above it raised (radians), and how far it turns a frame.</summary>
    public const float RestAngle = 0.52f, RaisedAngle = -0.52f, FlipSpeed = 0.26f;

    public const int BumperScore = 100, LaneScore = 50, SpinScore = 10, TargetScore = 150, BonusScore = 2500;
    /// <summary>A coin for this many points, at most <see cref="MostCoins"/> a game.</summary>
    public const int PointsPerCoin = 250, MostCoins = 80;

    private readonly SplitMix rng;
    private readonly IReadOnlyList<string> seen;
    private readonly int[] laneLit = new int[3];
    private readonly bool[] inLane = new bool[3];
    private bool onSpinner;
    private int stillFrames;
    private Vector2 stillFrom;

    public Pinball(uint seed, IReadOnlyList<string> seenSpecies)
    {
        rng = new SplitMix(seed ^ 0x9114BA11u);
        seen = seenSpecies.Count > 0 ? seenSpecies : CabinetDatabase.Helpers;
        LeftAngle = RestAngle;
        RightAngle = RestAngle;
        Position = PlungerSpot;
        BallsLeft = Balls;
    }

    public Vector2 Position { get; private set; }
    public Vector2 Velocity { get; private set; }
    public float LeftAngle { get; private set; }
    public float RightAngle { get; private set; }

    /// <summary>The balls still to be played, the one on the table among them.</summary>
    public int BallsLeft { get; private set; }

    /// <summary>Whether the ball sits on the plunger, waiting for it.</summary>
    public bool Waiting { get; private set; } = true;

    public bool Over => BallsLeft <= 0;
    public int Score { get; private set; }
    public int Frames { get; private set; }
    /// <summary>The frames the ball now on the table has been in play.</summary>
    public int BallFrames { get; private set; }

    public int LaneLit(int lane) => laneLit[lane];

    /// <summary>The species on the centre target; null while no lane is lit three times.</summary>
    public string? Shown { get; private set; }
    /// <summary>The lane that showed it, or -1.</summary>
    public int ShownBy { get; private set; } = -1;
    public int Bonuses { get; private set; }

    /// <summary>How hard the spinner turns: what is left of a spin, falling frame by frame.</summary>
    public float Spin { get; private set; }

    /// <summary>Frames since each bumper was last struck, for its flash.</summary>
    public readonly int[] BumperAge = { 99, 99, 99 };

    public int Coins => Math.Min(MostCoins, Score / PointsPerCoin);

    /// <summary>The ball put somewhere with a velocity, for a test's scenario.</summary>
    internal void Place(Vector2 at, Vector2 velocity)
    {
        Position = at;
        Velocity = velocity;
        Waiting = false;
        stillFrames = 0;
        stillFrom = at;
    }

    /// <summary>One frame (a sixtieth of a second) with what is held.</summary>
    public PinballEvent Step(PinballInput input)
    {
        if (Over) return PinballEvent.None;
        var events = PinballEvent.None;
        Frames++;
        for (int i = 0; i < BumperAge.Length; i++) BumperAge[i]++;
        Spin = Math.Max(0f, Spin * 0.97f - 0.01f);

        // The flippers turn whether or not a ball is near; they give out for a ball that has gone on too long
        bool dead = BallFrames >= LongestBall;
        float leftBefore = LeftAngle, rightBefore = RightAngle;
        bool leftUp = input.Left && !dead, rightUp = input.Right && !dead;
        if (leftUp && LeftAngle == RestAngle || rightUp && RightAngle == RestAngle) events |= PinballEvent.Flip;

        if (Waiting && input.Launch)
        {
            Waiting = false;
            Velocity = new Vector2(0, -(PlungerSpeed + rng.Int(100) / 100f));
            stillFrames = 0;
            stillFrom = Position;
            events |= PinballEvent.Launched;
        }

        for (int s = 0; s < Substeps; s++)
        {
            LeftAngle = Turn(LeftAngle, leftUp ? RaisedAngle : RestAngle, FlipSpeed / Substeps);
            RightAngle = Turn(RightAngle, rightUp ? RaisedAngle : RestAngle, FlipSpeed / Substeps);
            if (Waiting) continue;
            events |= Substep(leftBefore, rightBefore, s);
            if ((events & PinballEvent.Drain) != 0 || Waiting) break;
        }
        // The angles end where the whole frame takes them, whether or not the ball drained mid-frame
        LeftAngle = Turn(leftBefore, leftUp ? RaisedAngle : RestAngle, FlipSpeed);
        RightAngle = Turn(rightBefore, rightUp ? RaisedAngle : RestAngle, FlipSpeed);

        if (!Waiting && (events & PinballEvent.Drain) == 0)
        {
            BallFrames++;
            if (BallFrames >= LongestBall + Rate * 10) events |= Drain();
            else Nudge(input);
        }
        return events;
    }

    private static float Turn(float angle, float to, float by) =>
        angle < to ? Math.Min(to, angle + by) : Math.Max(to, angle - by);

    private PinballEvent Substep(float leftBefore, float rightBefore, int s)
    {
        var events = PinballEvent.None;
        const float dt = 1f / Substeps;
        var v = Velocity + new Vector2(0, Gravity * dt);
        float speed = v.Length();
        if (speed > MaxSpeed) v *= MaxSpeed / speed;
        var from = Position;
        var p = from + v * dt;

        foreach (var wall in Walls)
            Bounce(ref p, ref v, Closest(wall.A, wall.B, p), BallRadius + 2, Vector2.Zero, 0.55f, Normal(wall));

        for (int i = 0; i < Bumpers.Count; i++)
        {
            var b = Bumpers[i];
            var to = p - b.At;
            float d = to.Length();
            if (d >= b.Radius + BallRadius) continue;
            var n = d > 0.001f ? to / d : new Vector2(0, -1);
            p = b.At + n * (b.Radius + BallRadius);
            // A bumper kicks the ball away, a little to one side by the table's own die
            float angle = (rng.Int(41) - 20) / 100f;
            var kick = Rotate(n, angle);
            v = kick * Math.Max(7.5f, v.Length() * 0.9f);
            Score += BumperScore;
            BumperAge[i] = 0;
            events |= PinballEvent.Bumper;
        }

        events |= HitTarget(ref p, ref v);
        FlipperContact(ref p, ref v, LeftPivot, LeftAngle, leftBefore, right: false);
        FlipperContact(ref p, ref v, RightPivot, RightAngle, rightBefore, right: true);

        speed = v.Length();
        if (speed > MaxSpeed) v *= MaxSpeed / speed;

        events |= CrossLanes(p);
        events |= CrossSpinner(from, p, v);
        Position = p;
        Velocity = v;

        // Back down the plunger's lane: the ball rests on it again and waits
        if (p.X > 345 && p.Y >= PlungerSpot.Y && v.Y >= 0 && v.Length() < 3f)
        {
            Position = PlungerSpot;
            Velocity = Vector2.Zero;
            Waiting = true;
        }
        else if (p.Y > Height + BallRadius || BallFrames >= LongestBall && p.Y > RightPivot.Y + 40) events |= Drain();
        return events;
    }

    private PinballEvent HitTarget(ref Vector2 p, ref Vector2 v)
    {
        var to = p - Target.At;
        float d = to.Length();
        if (d >= Target.Radius + BallRadius) return PinballEvent.None;
        var n = d > 0.001f ? to / d : new Vector2(0, -1);
        p = Target.At + n * (Target.Radius + BallRadius);
        float into = Vector2.Dot(v, n);
        if (into >= 0) return PinballEvent.None;
        v -= n * into * 1.8f;
        if (Shown != null)
        {
            Score += BonusScore;
            Bonuses++;
            laneLit[ShownBy] = 0;
            Shown = null;
            ShownBy = -1;
            return PinballEvent.Bonus;
        }
        Score += TargetScore;
        return PinballEvent.Target;
    }

    private PinballEvent CrossLanes(Vector2 p)
    {
        var events = PinballEvent.None;
        for (int i = 0; i < Lanes.Count; i++)
        {
            bool inside = MathF.Abs(p.X - Lanes[i].X) < LaneHalf && MathF.Abs(p.Y - Lanes[i].Y) < 14;
            if (inside && !inLane[i])
            {
                Score += LaneScore;
                events |= PinballEvent.Lane;
                if (laneLit[i] < LaneFull)
                {
                    laneLit[i]++;
                    if (laneLit[i] == LaneFull && Shown == null) events |= Show(i);
                }
            }
            inLane[i] = inside;
        }
        // A lane already full waits its turn on the target
        if (Shown == null)
            for (int i = 0; i < Lanes.Count; i++)
                if (laneLit[i] >= LaneFull)
                {
                    events |= Show(i);
                    break;
                }
        return events;
    }

    private PinballEvent Show(int lane)
    {
        ShownBy = lane;
        Shown = seen[rng.Int(seen.Count)];
        return PinballEvent.SpeciesShown;
    }

    private PinballEvent CrossSpinner(Vector2 from, Vector2 to, Vector2 v)
    {
        bool near = to.X > Spinner.A.X && to.X < Spinner.B.X && (from.Y - Spinner.A.Y) * (to.Y - Spinner.A.Y) <= 0;
        if (!near) { onSpinner = false; return PinballEvent.None; }
        if (onSpinner) return PinballEvent.None;
        onSpinner = true;
        int turns = Math.Max(1, (int)(v.Length() / 3f));
        Score += SpinScore * turns;
        Spin = turns;
        return PinballEvent.Spinner;
    }

    private void FlipperContact(ref Vector2 p, ref Vector2 v, Vector2 pivot, float angle, float before, bool right)
    {
        var tip = Tip(pivot, angle, right);
        var closest = Closest(pivot, tip, p);
        // The flipper's own speed where it touches: its turn this frame times the arm to that point
        float turned = angle - before;
        float arm = Vector2.Distance(pivot, closest);
        var along = Vector2.Normalize(tip - pivot);
        var side = new Vector2(-along.Y, along.X);
        // A flipper rising moves its surface up the table
        var flipper = Vector2.Zero;
        if (turned != 0f && Math.Abs(turned) > 0.001f)
        {
            float rise = MathF.Min(FlipSpeed, MathF.Abs(turned));
            flipper = new Vector2(0, turned < 0 ? -rise * arm * 0.9f : rise * arm * 0.5f);
        }
        var normalUp = side.Y > 0 ? -side : side;
        Bounce(ref p, ref v, closest, BallRadius + FlipperRadius, flipper, 0.3f, normalUp);
    }

    /// <summary>Where a flipper's tip stands at an angle: below the level for a positive one.</summary>
    public static Vector2 Tip(Vector2 pivot, float angle, bool right) =>
        pivot + new Vector2((right ? -1 : 1) * MathF.Cos(angle), MathF.Sin(angle)) * FlipperLength;

    private static Vector2 Closest(Vector2 a, Vector2 b, Vector2 p)
    {
        var ab = b - a;
        float length = ab.LengthSquared();
        float t = length > 0 ? Math.Clamp(Vector2.Dot(p - a, ab) / length, 0f, 1f) : 0f;
        return a + ab * t;
    }

    private static Vector2 Normal(PinballWall w)
    {
        var d = w.B - w.A;
        var n = new Vector2(-d.Y, d.X);
        return n.LengthSquared() > 0 ? Vector2.Normalize(n) : new Vector2(0, -1);
    }

    private static Vector2 Rotate(Vector2 v, float a)
    {
        float c = MathF.Cos(a), s = MathF.Sin(a);
        return new Vector2(v.X * c - v.Y * s, v.X * s + v.Y * c);
    }

    /// <summary>A ball closer to a surface than it may be is put out on its side of it and its speed into it turned back.</summary>
    private static void Bounce(ref Vector2 p, ref Vector2 v, Vector2 closest, float keep, Vector2 surface, float restitution, Vector2 fallback)
    {
        var to = p - closest;
        float d = to.Length();
        if (d >= keep) return;
        var n = d > 0.001f ? to / d : fallback;
        p = closest + n * keep;
        float into = Vector2.Dot(v - surface, n);
        if (into >= 0) return;
        v -= n * into * (1f + restitution);
    }

    private void Nudge(PinballInput input)
    {
        if (input.Left || input.Right || Vector2.Distance(Position, stillFrom) > BallRadius * 2)
        {
            stillFrom = Position;
            stillFrames = 0;
            return;
        }
        if (++stillFrames < StillFrames) return;
        stillFrames = 0;
        Velocity = new Vector2((rng.Int(9) - 4) * 0.9f, -5f - rng.Int(30) / 10f);
    }

    private PinballEvent Drain()
    {
        BallsLeft--;
        BallFrames = 0;
        Position = PlungerSpot;
        Velocity = Vector2.Zero;
        Waiting = true;
        return PinballEvent.Drain;
    }

    /// <summary>A simple hand for tests and the harness: the plunger when the ball waits, a flipper as the ball comes down to it.</summary>
    public PinballInput Autopilot()
    {
        if (Waiting) return new PinballInput(false, false, true);
        bool near = Velocity.Y > -1f && Position.Y > 612 && Position.Y < 690;
        return new PinballInput(near && Position.X > 100 && Position.X < 184, near && Position.X >= 184 && Position.X < 264);
    }
}
