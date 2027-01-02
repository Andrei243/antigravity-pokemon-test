using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// How a body on four legs goes at one moment (2027-01-02; style guide, "Open world", "Four legs"): what a model with
/// jointed legs (<see cref="LegRig"/>) is posed by in place of its file's clips. Lengths are in the model's own units.
/// </summary>
/// <param name="Gait">0 a walk, 1 a trot, 2 a canter, 3 a gallop, and every way between.</param>
/// <param name="Phase">How far through a stride it is, from the landing of the right hind foot.</param>
/// <param name="Moving">0 standing, 1 on the move.</param>
/// <param name="Stride">How far a stride carries it.</param>
/// <param name="Lean">Into a turn, in radians, positive toward its left.</param>
/// <param name="Slope">The ground's rise, a unit up for each to its left (x) and ahead (y).</param>
/// <param name="Surge">How hard it gathers pace (positive) or brakes, −1 to 1.</param>
/// <param name="Time">Seconds, for what it does standing.</param>
/// <param name="Seed">Who it is, 0 to 1, so two don't do the same at once.</param>
internal readonly record struct GaitPose(float Gait, float Phase, float Moving, float Stride, float Lean, Vector2 Slope, float Surge, float Time, float Seed);

/// <summary>
/// The four gaits of a horse as numbers, and every way between two (style guide, "Open world", "Four legs"): when each foot
/// lands after the right hind, how long it is down, how high it is carried, and what the body, the neck and the tail do over
/// them. Lengths are in legs (the height of the elbow), turns in radians, moments in shares of the stride. GPU-free.
/// </summary>
internal readonly record struct GaitShape(
    float LeftHind, float RightFore, float LeftFore, float Down, float LiftFore, float LiftHind, float Off,
    float Twice, float TwiceAt, float Once, float OnceAt, float Rock, float RockAt,
    float Neck, float Nod, float NodAt, float Tail, float Low)
{
    /// <summary>Four beats, a foot at a time, two or three always down; the head nods with each fore foot.</summary>
    public static readonly GaitShape Walk = new(0.50f, 0.25f, 0.75f, 0.62f, 0.15f, 0.12f, 0.75f, 0.012f, 0.18f, 0f, 0f, 0.012f, 0.1f, 0.05f, 0.055f, 0.30f, 0.05f, 0.012f);

    /// <summary>Two beats, the diagonal pairs, and a moment in the air between them; the head is held still.</summary>
    public static readonly GaitShape Trot = new(0.50f, 0.50f, 1.00f, 0.40f, 0.27f, 0.21f, 0.95f, 0.038f, 0.46f, 0f, 0f, 0f, 0f, -0.02f, 0.012f, 0.1f, 0.30f, 0.02f);

    /// <summary>Three beats, a hind foot, a diagonal pair, the leading fore foot, then a moment in the air: the body rocks.</summary>
    public static readonly GaitShape Canter = new(0.28f, 0.30f, 0.58f, 0.31f, 0.34f, 0.25f, 1.05f, 0f, 0f, 0.052f, 0.96f, 0.105f, 0.08f, 0.12f, 0.085f, 0.55f, 0.55f, 0.03f);

    /// <summary>Four quick beats, the hind feet and then the fore, and a long moment in the air with all of them gathered under.</summary>
    public static readonly GaitShape Gallop = new(0.12f, 0.42f, 0.55f, 0.20f, 0.42f, 0.31f, 1.15f, 0f, 0f, 0.050f, 0.88f, 0.095f, 0.06f, 0.42f, 0.10f, 0.52f, 0.95f, 0.065f);

    public static GaitShape At(float gait)
    {
        gait = Math.Clamp(gait, 0f, 3f);
        return gait <= 1f ? Mix(Walk, Trot, gait) : gait <= 2f ? Mix(Trot, Canter, gait - 1f) : Mix(Canter, Gallop, gait - 2f);
    }

    private static GaitShape Mix(in GaitShape a, in GaitShape b, float t)
    {
        if (t <= 0f) return a;
        if (t >= 1f) return b;
        float L(float x, float y) => x + (y - x) * t;
        return new GaitShape(L(a.LeftHind, b.LeftHind), L(a.RightFore, b.RightFore), L(a.LeftFore, b.LeftFore), L(a.Down, b.Down), L(a.LiftFore, b.LiftFore), L(a.LiftHind, b.LiftHind), L(a.Off, b.Off),
            L(a.Twice, b.Twice), L(a.TwiceAt, b.TwiceAt), L(a.Once, b.Once), L(a.OnceAt, b.OnceAt), L(a.Rock, b.Rock), L(a.RockAt, b.RockAt),
            L(a.Neck, b.Neck), L(a.Nod, b.Nod), L(a.NodAt, b.NodAt), L(a.Tail, b.Tail), L(a.Low, b.Low));
    }
}

/// <summary>
/// The going of one body on four legs, kept from frame to frame (style guide, "Open world", "Four legs"): which gait its pace
/// asks for, by its speed against the length of its legs as every animal's goes, its stride, and the turn of its feet, all
/// eased so that it goes up and down through the gaits. The picture's alone: nothing of the rules reads it. GPU-free.
/// </summary>
internal sealed class GaitMotion
{
    /// <summary>Where one gait gives way to the next, by the speed over the root of gravity times the leg: a walk to a trot, a trot to a canter, a canter to a gallop.</summary>
    public const float TrotFrom = 0.68f, TrotBy = 0.92f, CanterFrom = 1.55f, CanterBy = 1.95f, GallopFrom = 2.75f, GallopBy = 3.6f;

    /// <summary>The most it leans into a turn, and how fast the gait goes up and down.</summary>
    public const float MostLean = 0.24f, GaitsASecond = 3.2f;

    private const float Gravity = 9.81f;

    public float Gait, Phase, Moving, Lean, Surge, Speed;
    public Vector2 Slope;

    /// <summary>The gait a pace asks for, with legs this long (metres).</summary>
    public static float GaitAt(float speed, float leg)
    {
        float pace = PaceOf(speed, leg);
        return Smooth(TrotFrom, TrotBy, pace) + Smooth(CanterFrom, CanterBy, pace) + Smooth(GallopFrom, GallopBy, pace);
    }

    /// <summary>How far a stride carries it at a speed, in metres: longer with the pace, as a pony's and a horse's alike.</summary>
    public static float StrideAt(float speed, float leg) => leg * MathF.Max(0.9f, 2.72f * MathF.Pow(MathF.Max(0.01f, PaceOf(speed, leg)), 0.578f));

    private static float PaceOf(float speed, float leg) => MathF.Max(0f, speed) / MathF.Sqrt(Gravity * MathF.Max(0.02f, leg));

    /// <summary>One frame: its speed along its way and how fast it turns (metres and radians a second), its leg in metres, the slope under it.</summary>
    public void Step(float dt, float speed, float turning, float leg, Vector2 slope)
    {
        if (dt <= 0f) return;
        float gains = (speed - Speed) / dt;
        // (turning on the spot it steps round: the feet go as fast as its ends swing)
        float feet = MathF.Max(speed, MathF.Min(1.1f, MathF.Abs(turning) * leg * 0.7f));
        Speed += (speed - Speed) * (1f - MathF.Exp(-16f * dt));
        float wanted = GaitAt(feet, leg);
        Gait += Math.Clamp(wanted - Gait, -GaitsASecond * dt, GaitsASecond * dt);
        bool goes = feet > 0.12f;
        Moving += ((goes ? 1f : 0f) - Moving) * (1f - MathF.Exp(-(goes ? 9f : 7.5f) * dt));
        if (Moving < 0.002f) Moving = 0f;
        // (coming to a stand the feet finish the step they are in)
        float pace = MathF.Max(feet, Moving > 0.05f && !goes ? 0.5f * Moving : 0f);
        Phase += pace * dt / StrideAt(MathF.Max(pace, 0.1f), leg);
        Phase -= MathF.Floor(Phase);
        float lean = Math.Clamp(0.62f * MathF.Atan(speed * turning / Gravity), -MostLean, MostLean);
        Lean += (lean - Lean) * (1f - MathF.Exp(-6f * dt));
        Surge += (Math.Clamp(gains / 9f, -1f, 1f) - Surge) * (1f - MathF.Exp(-7f * dt));
        slope = Vector2.Clamp(slope, new Vector2(-0.8f), new Vector2(0.8f));
        Slope += (slope - Slope) * (1f - MathF.Exp(-9f * dt));
    }

    /// <summary>The pose it has come to, for a model drawn at <paramref name="scale"/> metres a unit.</summary>
    public GaitPose Pose(float leg, float scale, float time, float seed) =>
        new(Gait, Phase, Moving, StrideAt(MathF.Max(Speed, 0.1f), leg) / MathF.Max(1e-3f, scale), Lean, Slope, Surge, time, seed);

    public void Reset()
    {
        Gait = Phase = Moving = Lean = Surge = Speed = 0f;
        Slope = Vector2.Zero;
    }

    private static float Smooth(float from, float to, float x)
    {
        x = Math.Clamp((x - from) / (to - from), 0f, 1f);
        return x * x * (3f - 2f * x);
    }
}
