using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The grown kit's clips (plan 30 · FM5; style guide, "Grown animation"): standing, the walk and the run as one gait
/// blended by speed, the step-turn, starts and stops, a lean into a turn, the hop, talking, the stances, the rides and
/// the emotes, for the 26-bone grown skeleton. Wherever a grown body stands its legs are solved to where its feet
/// should be (<see cref="SolveLegs"/>), so a dip, a lean or a bow never moves a foot, and the gait's feet move back
/// under the body at the body's own speed, so a foot never slides. The chibi kit's clips are
/// <see cref="CharacterAnimation.ApplyChibi"/> and are not touched by any of this. Angles as in
/// <see cref="CharacterAnimation"/>: radians about the model's axes, the character facing +Z with its left at +X; a
/// positive pitch swings a hanging limb back and tips the face down; a positive roll lifts the left arm out. No GPU calls.
/// </summary>
internal static class GrownAnimation
{
    private const float Tau = MathF.PI * 2f;

    /// <summary>How much of the cycle a foot is on the ground walking, and running.</summary>
    public const float WalkStance = 0.60f, RunStance = 0.31f;

    /// <summary>A seat's top, as a share of the hip joints' height (style guide, "Grown animation", "Stances").</summary>
    public const float SeatShare = 0.45f;

    /// <summary>A grown body's legs, read off its skeleton: hip joint to ankle, the thigh's and the shin's lengths, the hip joints' height and the body's size beside a grown adult's.</summary>
    internal readonly record struct Legs(float Length, float Thigh, float Shin, float HipY, float Size);

    /// <summary>The legs of a skeleton of the grown kit (the left one; the right mirrors it).</summary>
    public static Legs LegsOf(Skeleton sk)
    {
        var j = sk[HumanBones.ThighL].Joint;
        var k = sk[HumanBones.ShinL].Joint;
        var a = sk[HumanBones.FootL].Joint;
        return new Legs(j.Y - a.Y, Vector3.Distance(j, k), Vector3.Distance(k, a), j.Y, j.Y / 0.82f);
    }

    /// <summary>The gait's own stride (two steps), in legs: the pace each was drawn at, and what <see cref="StrideOf"/> gives when nobody hands one.</summary>
    public const float WalkStride = 1.80f, RunStride = 3.40f;

    /// <summary>The gait's own stride (two steps) when nobody hands one.</summary>
    public static float StrideOf(float leg, float runBlend) => leg * (WalkStride + (RunStride - WalkStride) * Math.Clamp(runBlend, 0f, 1f));

    /// <summary>Where a grown sitter's seat is, in model units before the rig's scale.</summary>
    public static float SeatOf(Skeleton sk) => SeatShare * LegsOf(sk).HipY;

    /// <summary>The middle of a Bicycle rider's crank (<see cref="Ride"/>'s), in model units from the feet before the rig's scale.</summary>
    public static Vector3 BicycleCrankOf(Skeleton sk)
    {
        var legs = LegsOf(sk);
        return new Vector3(0, legs.HipY - 0.12f * legs.Length - 0.62f * legs.Length, sk[HumanBones.ThighL].Joint.Z + 0.2f * legs.Length);
    }

    /// <summary>Where a Bicycle rider's saddle top is (under the hip joints, lowered as <see cref="Ride"/> lowers them), in model units from the feet.</summary>
    public static Vector3 BicycleSeatOf(Skeleton sk)
    {
        var legs = LegsOf(sk);
        return new Vector3(0, legs.HipY - 0.12f * legs.Length - 0.07f * legs.Size, sk[HumanBones.ThighL].Joint.Z - 0.03f * legs.Size);
    }

    [ThreadStatic] private static SkeletonPose? gaitScratch, emoteScratch;

    /// <summary>Where each foot's ankle should be in model space, and how far each foot is pitched against the ground (positive lifts the heel).</summary>
    internal struct Feet
    {
        public Vector3 AnkleL, AnkleR;
        public float PitchL, PitchR;

        /// <summary>How far the toes are pitched against the ground while the heel is up: nought flat on it, as much as the foot once it is in the air.</summary>
        public float ToesL, ToesR;

        /// <summary>The ground's rise under the feet, to their left and ahead (<see cref="CharacterPose.Slope"/>): each foot stands on it where it is, tipped as it is.</summary>
        public Vector2 Ground;

        /// <summary>How far the feet are a gait's, whose root has been worked out for them (<see cref="Gait"/>): the body doesn't sink to reach them.</summary>
        public float Loose;

        public static Feet Lerp(Feet a, Feet b, float t) => new()
        {
            AnkleL = Vector3.Lerp(a.AnkleL, b.AnkleL, t), AnkleR = Vector3.Lerp(a.AnkleR, b.AnkleR, t),
            PitchL = a.PitchL + (b.PitchL - a.PitchL) * t, PitchR = a.PitchR + (b.PitchR - a.PitchR) * t,
            ToesL = a.ToesL + (b.ToesL - a.ToesL) * t, ToesR = a.ToesR + (b.ToesR - a.ToesR) * t,
            Loose = a.Loose + (b.Loose - a.Loose) * t
        };
    }

    public static void Apply(CharacterRig rig, CharacterPose p, SkeletonPose pose)
    {
        var sk = rig.Skeleton;
        var legs = LegsOf(sk);
        pose.Reset();
        Standing(p.Time, legs, pose);
        var rest = RestFeet(sk);
        // A look's own manner, or a trainer's guard, while nothing else has the arms (a glide is the skater's own)
        if (p.Riding == Riding.None && p.Stance == Overworld.Stance.Stand && !p.Gliding)
        {
            float weight = Manners.SideOf(rig.Style), S = legs.Size;
            Manners.Arms(sk, Manners.Of(rig.Style), Manners.OnGuard(rig.Style, p.Ready), Manners.SideOf(rig.Style), MathF.Sin(p.Time * Tau / 3.6f), pose);
            if (Manners.OnGuard(rig.Style, p.Ready))
            {
                rest.AnkleL += new Vector3(0.05f, 0f, 0.07f) * legs.Size;
                rest.AnkleR -= new Vector3(0.05f, 0f, 0.05f) * legs.Size;
                pose.Offset[HumanBones.Root] -= new Vector3(0f, 0.035f * legs.Size, 0f);
                pose.Turn(HumanBones.Spine, 0.07f, -0.16f);
                pose.Turn(HumanBones.Head, -0.05f, 0.14f);
            }
            else
            {
                // The weight on one foot: the hip out over it, the shoulders level against it, the other foot set out and ahead
                float ease = Manners.Of(rig.Style) is Manner.Folded or Manner.Behind ? 0.35f : 1f;
                var set = new Vector3(0.034f, 0f, 0.04f) * S * ease;
                rest.AnkleL += weight > 0f ? new Vector3(0.008f * S, 0f, 0f) : set;
                rest.AnkleR += weight > 0f ? set with { X = -set.X } : new Vector3(-0.008f * S, 0f, 0f);
                pose.Offset[HumanBones.Root] += new Vector3(weight * ease * 0.03f * S, 0f, 0f);
                pose.Turn(HumanBones.Hips, 0f, 0.05f * weight * ease, 0.06f * weight * ease);
                pose.Turn(HumanBones.Spine, 0f, 0f, -0.05f * weight * ease);
                pose.Turn(HumanBones.Chest, 0f, -0.04f * weight * ease, -0.045f * weight * ease);
                pose.Turn(HumanBones.Head, 0f, 0f, 0.04f * weight * ease);
            }
        }

        if (p.Riding != Riding.None)
        {
            Ride(sk, p, legs, pose);
            return;
        }
        if (p.Stance != Overworld.Stance.Stand)
        {
            StanceClip(sk, p, legs, pose);
            // (someone on a bench looks about, and at whoever sits beside them)
            if (p.Stance == Overworld.Stance.Sit) LookAt(p.Gaze, pose);
            return;
        }

        var feet = rest;
        float walk = Math.Clamp(p.WalkBlend, 0f, 1f);
        if (walk > 0f)
        {
            var gait = Scratch(ref gaitScratch, pose.Count);
            gait.Reset();
            Standing(p.Time, legs, gait);
            var stepping = p.Skating ? Skate(sk, p, legs, gait) : Gait(sk, p, legs, gait);
            pose.BlendToward(gait, walk);
            feet = Feet.Lerp(rest, stepping, walk);
        }
        // A glide (skates let go of, or ice) with no step under way: the skater's stance alone
        if (p.Gliding && !(p.Skating && walk > 0f)) Glide(legs, pose, 1f - walk);

        // What moves the body over its feet before they are solved: a start, a stop, a lean, a step-turn's dip
        if (p.Start > 0f && p.Start < 1f)
        {
            float s = MathF.Sin(p.Start * MathF.PI);
            pose.Turn(HumanBones.Spine, 0.08f * s);
            pose.Offset[HumanBones.Root] += new Vector3(0, -0.008f * legs.Size * s, 0.012f * legs.Size * s);
        }
        if (p.Stop > 0f && p.Stop < 1f)
        {
            float s = MathF.Sin(p.Stop * MathF.PI);
            pose.Turn(HumanBones.Spine, -0.06f * s);
            pose.Offset[HumanBones.Root] += new Vector3(0, -0.012f * legs.Size * s, -0.006f * legs.Size * s);
            pose.Turn(HumanBones.UpperArmL, -0.18f * s);
            pose.Turn(HumanBones.UpperArmR, -0.18f * s);
        }
        if (p.Lean != 0f)
        {
            float lean = Math.Clamp(p.Lean, -GrownMotion.MaxLean, GrownMotion.MaxLean);
            pose.Turn(HumanBones.Root, 0f, 0f, -lean);
            pose.Turn(HumanBones.Head, 0f, 0.4f * lean);
        }
        if (p.Surge != 0f) pose.Turn(HumanBones.Root, Math.Clamp(p.Surge, -GrownMotion.MostBack, GrownMotion.MostForward));
        if (p.Slope != Vector2.Zero)
        {
            // On a slope each foot stands where the ground is under it, and the body leans up the hill, or a little back going down one
            feet.Ground = p.Slope;
            feet.AnkleL.Y += p.Slope.X * feet.AnkleL.X + p.Slope.Y * feet.AnkleL.Z;
            feet.AnkleR.Y += p.Slope.X * feet.AnkleR.X + p.Slope.Y * feet.AnkleR.Z;
            float up = MathF.Atan(p.Slope.Y);
            pose.Turn(HumanBones.Spine, (up > 0f ? 0.42f : 0.25f) * up * walk);
            pose.Turn(HumanBones.Head, (up > 0f ? -0.30f : -0.2f) * up * walk);
            pose.Offset[HumanBones.Root] -= new Vector3(0f, legs.Length * walk * ((up > 0f ? 0.13f : 0.19f) * MathF.Abs(p.Slope.Y) + 0.03f * MathF.Abs(p.Slope.X)), 0f);
        }
        float turn = p.StepTurn > 0f && p.StepTurn < 1f ? p.StepTurn : 0f;
        if (turn > 0f)
        {
            float remaining = p.StepTurnAngle * (1f - Smooth(0f, 1f, turn));
            pose.Turn(HumanBones.Head, 0f, Math.Clamp(0.45f * remaining, -0.6f, 0.6f));
            pose.Turn(HumanBones.Chest, 0f, Math.Clamp(0.25f * remaining, -0.35f, 0.35f));
            pose.Offset[HumanBones.Root] += new Vector3(0, -0.012f * legs.Size * MathF.Sin(turn * MathF.PI), 0);
        }

        SolveLegs(sk, pose, feet);

        // What lifts a foot off the ground after: a step-turn's two steps, a hop
        if (turn > 0f)
        {
            // The foot on the side turned toward first, then the other
            bool leftFirst = p.StepTurnAngle > 0f;
            float first = turn < 0.5f ? MathF.Sin(turn / 0.5f * MathF.PI) : 0f;
            float second = turn >= 0.5f ? MathF.Sin((turn - 0.5f) / 0.5f * MathF.PI) : 0f;
            LiftLeg(pose, leftFirst ? first : second, true);
            LiftLeg(pose, leftFirst ? second : first, false);
        }
        if (p.Hop > 0f && p.Hop < 1f) Hop(p.Hop, pose);
        // Standing about: what the hands do for a while, the feet where they are (nobody who speaks, guards or gestures)
        float speaks = p.Talking ? 1f : Smooth(0f, 1f, p.TalkShare);
        if (p.Idle != IdleAct.None && p.IdleShare > 0f && !p.Ready && p.Emote == Emote.None)
        {
            var act = Scratch(ref emoteScratch, pose.Count);
            act.CopyFrom(pose);
            About(sk, p.Idle, p.Time, legs, act);
            SolveLegs(sk, act, feet);
            pose.BlendToward(act, p.IdleShare * (1f - speaks));
        }
        if (speaks > 0f)
        {
            var saying = Scratch(ref emoteScratch, pose.Count);
            saying.CopyFrom(pose);
            Talk(p.Time, saying);
            pose.BlendToward(saying, speaks);
        }
        // Where they look: the head most of the way, the neck and a little of the chest after it
        LookAt(p.Gaze, pose);

        float duration = CharacterAnimation.Duration(p.Emote);
        if (p.Emote != Emote.None && p.EmoteTime < duration)
        {
            var extra = Scratch(ref emoteScratch, pose.Count);
            extra.Reset();
            Standing(p.Time, legs, extra);
            EmoteClip(p.Emote, p.EmoteTime, legs, extra);
            SolveLegs(sk, extra, rest);
            float t = p.EmoteTime;
            float envelope = Smooth(0f, 0.18f, t) * (1f - Smooth(duration - 0.22f, duration, t));
            pose.BlendToward(extra, envelope);
        }
    }

    private static void LookAt(Vector2 gaze, SkeletonPose pose)
    {
        if (gaze == Vector2.Zero) return;
        pose.Turn(HumanBones.Chest, 0f, 0.12f * gaze.X);
        pose.Turn(HumanBones.Neck, 0.35f * gaze.Y, 0.33f * gaze.X);
        pose.Turn(HumanBones.Head, 0.65f * gaze.Y, 0.55f * gaze.X);
    }

    private static SkeletonPose Scratch(ref SkeletonPose? scratch, int count) =>
        scratch is { } s && s.Count == count ? s : scratch = new SkeletonPose(count);

    private static float Smooth(float a, float b, float x)
    {
        float t = Math.Clamp((x - a) / (b - a), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    private static Quaternion Pitch(float angle) => Quaternion.CreateFromAxisAngle(Vector3.UnitX, angle);

    // ------------------------------------------------------------------ standing

    /// <summary>
    /// How far the collarbones hang from where the figures are sculpted (radians): their shoulder joints stand level with
    /// the neck's foot, and with nobody letting them down everyone stood as if in a padded coat (2026-12-27). Whatever sets
    /// an arm outright gives the turn back (<see cref="SwingArm"/>, <see cref="Manners.Reach"/>), so the hands stay where they were meant.
    /// </summary>
    internal const float ShouldersDown = 0.19f;

    /// <summary>
    /// Standing: breathing in the chest, a slow sway of the weight from foot to foot, the arms down 15° from the A-pose
    /// with the elbows a little bent, the head looking ahead. The legs are left for <see cref="SolveLegs"/>.
    /// </summary>
    private static void Standing(float t, Legs legs, SkeletonPose pose)
    {
        const float d = ShouldersDown;
        float breath = MathF.Sin(t * Tau / 3.6f);
        pose.Offset[HumanBones.Root] += new Vector3(0.004f * legs.Size * MathF.Sin(t * 0.45f), 0, 0);
        pose.Turn(HumanBones.Spine, -0.012f - 0.006f * breath);
        pose.Offset[HumanBones.Chest] += new Vector3(0, 0.0015f * legs.Size * breath, 0);
        pose.Turn(HumanBones.Chest, -0.01f * breath);
        pose.Turn(HumanBones.Neck, -0.03f);
        pose.Turn(HumanBones.Head, -0.05f + 0.015f * MathF.Sin(t * 2.3f + 0.6f), 0.035f * MathF.Sin(t * 0.7f));
        pose.Turn(HumanBones.ClavicleL, 0f, 0f, -0.02f - d + 0.008f * breath);
        pose.Turn(HumanBones.ClavicleR, 0f, 0f, 0.02f + d - 0.008f * breath);
        pose.Turn(HumanBones.UpperArmL, 0.04f, 0f, -0.26f + d + 0.01f * breath);
        pose.Turn(HumanBones.UpperArmR, 0.04f, 0f, 0.26f - d - 0.01f * breath);
        pose.Turn(HumanBones.ForeArmL, -0.16f, 0f, -0.04f);
        pose.Turn(HumanBones.ForeArmR, -0.16f, 0f, 0.04f);
        pose.Turn(HumanBones.HandL, 0f, 0f, -0.08f);
        pose.Turn(HumanBones.HandR, 0f, 0f, 0.08f);
        pose.Turn(HumanBones.Hair, 0.02f * breath);
        pose.Turn(HumanBones.Bag, -0.02f * breath);
    }

    /// <summary>The feet where they were sculpted, flat on the ground.</summary>
    internal static Feet RestFeet(Skeleton sk) => new()
    {
        AnkleL = sk[HumanBones.FootL].Joint, AnkleR = sk[HumanBones.FootR].Joint
    };

    // ------------------------------------------------------------------ the gait

    /// <summary>
    /// How a foot goes through a cycle, and the body over it (style guide, "Grown animation", "The walk and the run";
    /// 2027-01-02): a walk's and a run's, fitted to how a person's hip, knee and ankle turn through a stride, and blended
    /// between. Lengths are in legs, turns in radians, moments in shares of the cycle from the foot's landing.
    /// </summary>
    /// <param name="Down">How long the foot is down.</param>
    /// <param name="Heel">By when it has come down flat off the heel it landed on, its toes <paramref name="Land"/> up.</param>
    /// <param name="Rise">From when the heel comes up, and how far it is up (<paramref name="Off"/>) as the toes leave.</param>
    /// <param name="Middle">How far ahead of the hip the ball is at the middle of its way.</param>
    /// <param name="Lift">How high the ankle is carried over where it stands, <paramref name="LiftAt"/> of the way through the air.</param>
    /// <param name="Trail">How far the foot hangs toes down behind, at <paramref name="TrailAt"/> of the way through the air.</param>
    /// <param name="Low">How much lower the body goes than it stands, <paramref name="Bob"/> either side of it, highest at <paramref name="High"/> and half a cycle on.</param>
    private readonly record struct Step(float Down, float Heel, float Rise, float Land, float Off, float Middle, float Lift, float LiftAt, float Trail, float TrailAt, float Low, float Bob, float High)
    {
        public static readonly Step Walk = new(WalkStance, 0.104f, 0.376f, 0.29f, 1.149f, 0.083f, 0.153f, 0.10f, 0.998f, 0.194f, 0.030f, 0.026f, 0.236f);
        public static readonly Step Run = new(RunStance, 0.030f, 0.100f, 0.30f, 0.995f, 0.017f, 0.269f, 0.389f, 1.199f, 0.460f, 0.065f, 0.034f, 0.433f);

        /// <summary>The step a body takes: between the two by how far it runs, a stride shorter than the gait's own with less of everything.</summary>
        public static Step At(float run, float size)
        {
            static float L(float a, float b, float t) => a + (b - a) * t;
            size = Math.Clamp(size, 0.25f, 1.15f);
            return new Step(L(Walk.Down, Run.Down, run), L(Walk.Heel, Run.Heel, run), L(Walk.Rise, Run.Rise, run), L(Walk.Land, Run.Land, run) * size,
                L(Walk.Off, Run.Off, run) * (0.45f + 0.55f * size), L(Walk.Middle, Run.Middle, run), L(Walk.Lift, Run.Lift, run) * (0.35f + 0.65f * size), L(Walk.LiftAt, Run.LiftAt, run),
                L(Walk.Trail, Run.Trail, run) * (0.35f + 0.65f * size), L(Walk.TrailAt, Run.TrailAt, run), L(Walk.Low, Run.Low, run) * size * size, L(Walk.Bob, Run.Bob, run) * size * size, L(Walk.High, Run.High, run));
        }
    }

    /// <summary>
    /// The walk and the run as one gait (style guide, "Grown animation", "The walk and the run"): each foot lands on its heel,
    /// rolls flat, and goes off its ball and its toes, its ground under it all the while going back at the body's own speed;
    /// then it is folded up behind and carried through. The body rides up over the leg that is down in a walk, and sinks on it
    /// and flies between steps in a run; the hips turn after the leg ahead and drop on the side that is in the air, the
    /// shoulders go against them, the head holds still over both; arms, the coat's tails, a skirt, the hair and the bag
    /// follow. Returns where the feet go.
    /// </summary>
    private static Feet Gait(Skeleton sk, CharacterPose p, Legs legs, SkeletonPose pose)
    {
        float run = p.RunBlend > 0f ? Math.Clamp(p.RunBlend, 0f, 1f) : p.Running ? 1f : 0f;
        float L = legs.Length;
        float stride = p.Stride > 0f ? p.Stride : StrideOf(L, run);
        float size = Math.Clamp(stride / StrideOf(L, run), 0.25f, 1.15f);
        var step = Step.At(run, size);
        float cycle = p.Walk - MathF.Floor(p.Walk);

        var (ankleL, pitchL, toesL) = Foot(sk, HumanBones.FootL, HumanBones.ToeL, cycle, step, stride, run, L);
        float other = cycle + 0.5f;
        var (ankleR, pitchR, toesR) = Foot(sk, HumanBones.FootR, HumanBones.ToeR, other - MathF.Floor(other), step, stride, run, L);

        // What the body does over its feet goes by smooth swings, the left foot's landing at their start, each part a beat
        // behind the one that carries it. Going by the feet themselves, which turn about at once as they land, the arms and
        // the hips jerked at every step
        float Swing(float behind) => MathF.Cos(Tau * (cycle - behind));
        float legsApart = Swing(0.02f), arms = Swing(0.05f), hands = Swing(0.12f), over = Swing(0.28f - 0.14f * run), drop = Swing(0.14f);
        float root = L * (step.Bob * MathF.Cos(2f * Tau * (cycle - step.High)) - step.Low);
        pose.Offset[HumanBones.Root] += new Vector3(0.026f * L * (1f - 0.55f * run) * size * over, root, 0);

        float bounce = MathF.Sin(2f * Tau * cycle - 1.1f);
        float spread = MathF.Min(1f, MathF.Abs(ankleL.Z - ankleR.Z) / (1.1f * L));

        // The hips turn after the leg ahead and drop on the side in the air; the shoulders go the other way about; the head looks ahead
        float turn = (0.10f + 0.05f * run) * size, list = (0.05f + 0.02f * run) * size, against = (0.15f + 0.15f * run) * size;
        pose.Turn(HumanBones.Hips, 0.02f + 0.07f * run, -turn * legsApart, list * drop);
        pose.Turn(HumanBones.Spine, 0.015f + 0.13f * run, 0.35f * against * arms, -0.55f * list * drop);
        pose.Turn(HumanBones.Chest, 0.01f + 0.05f * run + 0.012f * bounce, 0.65f * against * arms, -0.35f * list * drop);
        pose.Turn(HumanBones.Neck, -0.02f - 0.08f * run, -0.45f * (against - turn) * arms);
        pose.Turn(HumanBones.Head, -0.02f - 0.12f * run - (0.012f + 0.02f * run) * MathF.Cos(2f * Tau * (cycle - step.High)), -0.55f * (against - turn) * arms, -0.1f * list * drop);

        // The arms against the legs, the elbows bending as the run comes in, the forward arm bent more
        // (a walker's hands hang at their sides and turn in a little; a runner's elbows stay by the ribs and drive back, the hands
        // coming up before the chest)
        float swing = (0.36f + 0.28f * run) * (0.4f + 0.6f * size), elbow = 0.20f + 1.22f * run, more = 0.34f + 0.12f * run, close = 0.27f - 0.10f * run, inward = 0.16f + 0.24f * run, back = 0.05f + 0.13f * run;
        // (an arm is forward by this much of its swing: only then does the hand turn in, or it would go through the hip behind)
        float aheadL = 0.5f - 0.5f * hands, aheadR = 0.5f + 0.5f * hands;
        SwingArm(sk, pose, true, back + swing * arms, close, elbow + more * aheadL, inward * aheadL, 0.12f * (1f - run) + 0.1f * hands);
        SwingArm(sk, pose, false, back - swing * arms, close, elbow + more * aheadR, inward * aheadR, 0.12f * (1f - run) - 0.1f * hands);
        pose.Offset[HumanBones.ClavicleL] += new Vector3(0, (-0.004f * arms + 0.005f * run * bounce) * legs.Size, 0);
        pose.Offset[HumanBones.ClavicleR] += new Vector3(0, (0.004f * arms + 0.005f * run * bounce) * legs.Size, 0);

        // What follows through: the coat's tails back and apart, a skirt's flare, the hair and the bag a beat behind
        pose.Turn(HumanBones.CoatTail, 0.06f + 0.12f * spread + 0.22f * run);
        pose.Scale[HumanBones.CoatTail] = new Vector3(1f + 0.16f * spread, 1f, 1f + 0.08f * spread);
        // A running knee lifts the skirt's front with it (plan 30 · FM10): as the foot in the air rises, the skirt tips
        // forward and flares, so the thigh coming up under it stays under it (the skirt's share of each thigh, sculpted, does
        // the rest)
        float footUp = MathF.Max(ankleL.Y, ankleR.Y) - sk[HumanBones.FootL].Joint.Y;
        float kneeUp = (0.6f + 0.4f * run) * Math.Clamp(footUp / (0.34f * L), 0f, 1f);
        pose.Turn(HumanBones.Skirt, 0.03f + 0.05f * run - 0.6f * kneeUp, 0f, 0.04f * MathF.Sin(Tau * cycle - 0.7f));
        // A skirt flares fore and aft with the stride, a run's the more, so a leg forward stays under it
        pose.Scale[HumanBones.Skirt] = new Vector3(1f + 0.03f * (1f - run) + (0.16f + 0.04f * run) * spread + 0.16f * kneeUp, 1f, 1f + (0.5f + 0.2f * run) * spread + 0.7f * kneeUp);
        pose.Turn(HumanBones.Hair, 0.04f + 0.12f * run + (0.05f + 0.07f * run) * bounce);
        pose.Turn(HumanBones.Bag, (0.05f + 0.08f * run) * bounce + 0.03f * run);
        pose.Offset[HumanBones.Bag] += new Vector3(0, (0.003f + 0.009f * run) * legs.Size * bounce, 0);

        return new Feet { AnkleL = ankleL, AnkleR = ankleR, PitchL = pitchL, PitchR = pitchR, ToesL = toesL, ToesR = toesR, Loose = 1f };
    }

    /// <summary>
    /// One arm of a stride, set outright: the upper arm brought in to the side by <paramref name="close"/> from the A-pose it was
    /// sculpted in and swung (positive back), and the forearm folded by <paramref name="bend"/> about the elbow's own hinge, which lies
    /// square to the arm. Folded about the body's width instead, an arm sculpted a little out to the side kept its forearm out to
    /// the side, and a runner's hands flew apart (2026-12-27). <paramref name="inward"/> turns the arm about its own length, so
    /// the hand comes before the body; <paramref name="droop"/> lets the hand hang.
    /// </summary>
    internal static void SwingArm(Skeleton sk, SkeletonPose pose, bool left, float swing, float close, float bend, float inward, float droop)
    {
        float side = left ? 1f : -1f;
        var along = Vector3.Normalize((sk[left ? HumanBones.ForeArmL : HumanBones.ForeArmR].Joint - sk[left ? HumanBones.UpperArmL : HumanBones.UpperArmR].Joint) with { Z = 0f });
        var hinge = new Vector3(-along.Y, along.X, 0f);
        pose.Rotation[left ? HumanBones.UpperArmL : HumanBones.UpperArmR] = Quaternion.Normalize(
            Pitch(swing) * Quaternion.CreateFromAxisAngle(Vector3.UnitZ, side * (ShouldersDown - close)) * Quaternion.CreateFromAxisAngle(along, side * inward));
        pose.Rotation[left ? HumanBones.ForeArmL : HumanBones.ForeArmR] = Quaternion.CreateFromAxisAngle(hinge, -bend);
        pose.Rotation[left ? HumanBones.HandL : HumanBones.HandR] = Quaternion.CreateFromAxisAngle(hinge, droop);
    }

    // ------------------------------------------------------------------ skating

    /// <summary>
    /// The skater's stride (style guide, "Grown animation", "Skating"): one push for each two of the gait's cycles, each
    /// foot in turn driven out to its side and a little back on its wheels for nearly half its cycle, lifted and brought
    /// back under the body, then rolling under it while the other pushes; the body crouched and leaning into the way it
    /// goes, the hips turned toward the pushing foot, the arms swinging across the body against it. Returns where the feet go.
    /// </summary>
    private static Feet Skate(Skeleton sk, CharacterPose p, Legs legs, SkeletonPose pose)
    {
        float L = legs.Length;
        float cycle = p.Walk * 0.5f;
        cycle -= MathF.Floor(cycle);
        var rest = RestFeet(sk);
        (Vector3 Ankle, float Out) Push(Vector3 ankle, float phase, float side)
        {
            // Out and back on the ground, then lifted home, then rolling under the body
            float outward = phase < SkatePush ? Smooth(0f, SkatePush, phase) : phase < SkateReturn ? 1f - Smooth(SkatePush, SkateReturn, phase) : 0f;
            float lift = phase >= SkatePush && phase < SkateReturn ? MathF.Sin((phase - SkatePush) / (SkateReturn - SkatePush) * MathF.PI) : 0f;
            return (ankle + new Vector3(side * 0.26f * L * outward, 0.1f * L * lift, -0.16f * L * outward), outward);
        }
        var (ankleL, outL) = Push(rest.AnkleL, cycle, 1f);
        float other = cycle + 0.5f;
        var (ankleR, outR) = Push(rest.AnkleR, other - MathF.Floor(other), -1f);

        // Crouched over the skates, leaning into the way, the head up to look ahead
        float sway = outL - outR;
        pose.Offset[HumanBones.Root] += new Vector3(-0.05f * L * sway, -SkateCrouch * L, 0.02f * L);
        pose.Turn(HumanBones.Hips, 0.06f, 0.12f * sway);
        pose.Turn(HumanBones.Spine, 0.24f);
        pose.Turn(HumanBones.Chest, 0.06f, -0.1f * sway);
        pose.Turn(HumanBones.Neck, -0.1f);
        pose.Turn(HumanBones.Head, -0.2f);
        // The arms swing against the pushing leg, the one in front folded and brought before the chest, the one behind longer
        // (a stride's own arms, SwingArm: until 2026-12-27 each forearm was folded about the body's width and stood out to the side)
        float aheadL = MathF.Max(0f, sway), aheadR = MathF.Max(0f, -sway);
        SwingArm(sk, pose, true, 0.14f - 0.58f * sway, 0.18f, 0.55f + 0.6f * aheadL, 0.06f + 0.34f * aheadL, 0.1f);
        SwingArm(sk, pose, false, 0.14f + 0.58f * sway, 0.18f, 0.55f + 0.6f * aheadR, 0.06f + 0.34f * aheadR, 0.1f);
        // What follows through: the coat and the hair streaming back, the skirt and the bag with the sway
        pose.Turn(HumanBones.CoatTail, 0.3f);
        pose.Turn(HumanBones.Skirt, 0.05f, 0f, 0.05f * sway);
        pose.Turn(HumanBones.Hair, 0.2f);
        pose.Turn(HumanBones.Bag, 0.08f, 0f, 0.06f * sway);
        return new Feet { AnkleL = ankleL, AnkleR = ankleR };
    }

    /// <summary>How much of a foot's skating cycle it pushes for on the ground, and by when it is home under the body.</summary>
    public const float SkatePush = 0.42f, SkateReturn = 0.58f;

    /// <summary>How far the skater's hips drop, as a share of the leg.</summary>
    public const float SkateCrouch = 0.07f;

    /// <summary>The glide (skates let go of, or ice): the knees a little bent, leaning forward, the arms out for balance, by <paramref name="share"/>.</summary>
    private static void Glide(Legs legs, SkeletonPose pose, float share)
    {
        if (share <= 0f) return;
        pose.Offset[HumanBones.Root] += new Vector3(0, -0.05f * legs.Length * share, 0);
        pose.Turn(HumanBones.Spine, 0.14f * share);
        pose.Turn(HumanBones.Head, -0.12f * share);
        pose.Turn(HumanBones.UpperArmL, 0f, 0f, 0.35f * share);
        pose.Turn(HumanBones.UpperArmR, 0f, 0f, -0.35f * share);
        pose.Turn(HumanBones.Hair, 0.1f * share);
    }

    /// <summary>
    /// One foot of the gait <paramref name="phase"/> of the way through its cycle (it lands at 0): where its ankle goes, how
    /// far it is pitched against the ground, and how far its toes are. Down, it is a foot rolling on the ground: about its
    /// heel until it lies flat, flat, then about its ball and last off its toes, and whatever it stands on goes back at the
    /// body's speed. In the air it leaves and meets the ground as fast as it goes there, so it is still in the world as it
    /// lifts and as it lands.
    /// </summary>
    private static (Vector3 Ankle, float Pitch, float Toes) Foot(Skeleton sk, int foot, int toe, float phase, in Step step, float stride, float run, float L)
    {
        var ankle = sk[foot].Joint;
        var ball = sk[toe].Joint;
        float heelZ = ankle.Z - 0.065f * L, toeZ = ball.Z + 0.083f * L;
        float landed = step.Middle * L + step.Down * stride / 2f - 0.043f * L;
        // (the ankle turned with the foot about a point of its sole: z ahead, y up)
        static (float Z, float Y) Turned(float z, float y, float pitch)
        {
            (float sin, float cos) = MathF.SinCos(pitch);
            return (z * cos + y * sin, y * cos - z * sin);
        }
        const float OnToes = 0.6f, ToesTurn = 0.9f;
        (float Z, float Y, float Pitch) On(float at, in Step s)
        {
            float pitch = 0f, pivot = ball.Z;
            if (at < s.Heel)
            {
                float left = 1f - at / s.Heel;
                pitch = -s.Land * left * MathF.Sqrt(left);
                pivot = heelZ;
            }
            else if (at > s.Rise) pitch = s.Off * MathF.Pow((at - s.Rise) / (s.Down - s.Rise), 1.7f);
            var (z, y) = Turned(ankle.Z - pivot, ankle.Y, pitch);
            z += landed + pivot - ball.Z;
            if (pitch > OnToes)
            {
                var (dz, dy) = Turned(ball.Z - toeZ, 0f, (pitch - OnToes) * ToesTurn);
                z += dz - (ball.Z - toeZ);
                y += dy;
            }
            return (z - stride * at, y, pitch);
        }
        static float Hermite(float x, float x0, float y0, float v0, float x1, float y1, float v1)
        {
            float h = x1 - x0, t = (x - x0) / h, t2 = t * t, t3 = t2 * t;
            return y0 * (2f * t3 - 3f * t2 + 1f) + v0 * h * (t3 - 2f * t2 + t) + y1 * (3f * t2 - 2f * t3) + v1 * h * (t3 - t2);
        }
        float atZ, atY, atPitch, toes;
        if (phase < step.Down)
        {
            (atZ, atY, atPitch) = On(phase, step);
            toes = MathF.Max(0f, atPitch - OnToes) * ToesTurn;
        }
        else
        {
            const float e = 2e-3f;
            float air = 1f - step.Down, w = (phase - step.Down) / air, per = air / e;
            var (z0, y0, p0) = On(step.Down - 1e-5f, step);
            var (zb, yb, pb) = On(step.Down - e, step);
            var (z1, y1, p1) = On(0f, step);
            var (za, ya, _) = On(e, step);
            atZ = Hermite(w, 0f, z0, (z0 - zb) * per * 0.9f, 1f, z1, (za - z1) * per);
            float top = MathF.Max(ankle.Y + step.Lift * L, y0 + 0.01f * L);
            atY = w < step.LiftAt ? Hermite(w, 0f, y0, MathF.Min((y0 - yb) * per, 2.5f * (top - y0) / step.LiftAt), step.LiftAt, top, 0f)
                : Hermite(w, step.LiftAt, top, 0f, 1f, y1, (ya - y1) * per * 0.6f);
            float trail = MathF.Max(step.Trail, p0 * 0.8f);
            atPitch = w < step.TrailAt ? Hermite(w, 0f, p0, Math.Clamp((p0 - pb) * per, -3f * MathF.Abs(trail - p0) / step.TrailAt, 3f * MathF.Abs(trail - p0) / step.TrailAt), step.TrailAt, trail, 0f)
                : w < 0.86f ? Hermite(w, step.TrailAt, trail, 0f, 0.86f, p1 - 0.06f, 0f) : Hermite(w, 0.86f, p1 - 0.06f, 0f, 1f, p1, 0f);
            // (off the ground, the toes come into line with the foot)
            float bent = MathF.Max(0f, atPitch - OnToes) * ToesTurn;
            toes = atPitch > 0f ? bent + (atPitch - bent) * Smooth(0f, 0.45f, w) : 0f;
        }
        // A walker sets their feet down nearer one line than they stand, and a runner nearly on it
        return (new Vector3(ankle.X * (0.80f - 0.30f * run), atY, atZ), atPitch, toes);
    }

    // ------------------------------------------------------------------ the legs solved

    /// <summary>
    /// Turns each leg so its ankle is where <paramref name="feet"/> says, whatever the root and the hips have done: the
    /// knee bent until the hip reaches the ankle, the thigh turned onto it, the foot set at its pitch against the ground
    /// (not against the leg), the toes flat on the ground when the heel is lifted.
    /// </summary>
    internal static void SolveLegs(Skeleton sk, SkeletonPose pose, Feet feet)
    {
        var hips = Local(sk, pose, HumanBones.Hips) * Local(sk, pose, HumanBones.Root);
        // Where a lean, a sway or a turned pelvis has lifted a hip past where its leg reaches, the body sinks until it reaches
        float sink = MathF.Max(Sink(sk, hips, HumanBones.ThighL, HumanBones.FootL, feet.AnkleL), Sink(sk, hips, HumanBones.ThighR, HumanBones.FootR, feet.AnkleR));
        // (a walker's root has been brought to where the legs that are down reach, and a leg in the air is let trail: sunk
        // to it as well, the body fell at every step)
        sink *= 1f - feet.Loose;
        if (sink > 0f)
        {
            pose.Offset[HumanBones.Root] -= new Vector3(0, sink, 0);
            hips = Local(sk, pose, HumanBones.Hips) * Local(sk, pose, HumanBones.Root);
        }
        if (!Matrix4x4.Invert(hips, out var undo)) return;
        var above = pose.Rotation[HumanBones.Root] * pose.Rotation[HumanBones.Hips];
        SolveLeg(sk, pose, HumanBones.ThighL, HumanBones.ShinL, HumanBones.FootL, HumanBones.ToeL, feet.AnkleL, feet.PitchL, feet.ToesL, feet.Ground, undo, above);
        SolveLeg(sk, pose, HumanBones.ThighR, HumanBones.ShinR, HumanBones.FootR, HumanBones.ToeR, feet.AnkleR, feet.PitchR, feet.ToesR, feet.Ground, undo, above);
    }

    // How far a hip must come down for its leg to reach its ankle with the knee no straighter than the sculpt's
    private static float Sink(Skeleton sk, Matrix4x4 hips, int thigh, int foot, Vector3 ankle)
    {
        var hip = Vector3.Transform(sk[thigh].Joint, hips);
        float reach = 0.9985f * Vector3.Distance(sk[thigh].Joint, sk[foot].Joint);
        float dx = ankle.X - hip.X, dz = ankle.Z - hip.Z;
        float across = MathF.Min(dx * dx + dz * dz, reach * reach * 0.98f);
        return MathF.Max(0f, (hip.Y - ankle.Y) - MathF.Sqrt(reach * reach - across));
    }

    private static Matrix4x4 Local(Skeleton sk, SkeletonPose pose, int b)
    {
        var joint = sk[b].Joint;
        return Matrix4x4.CreateTranslation(-joint) * Matrix4x4.CreateScale(pose.Scale[b]) * Matrix4x4.CreateFromQuaternion(pose.Rotation[b])
            * Matrix4x4.CreateTranslation(joint + pose.Offset[b]);
    }

    private static void SolveLeg(Skeleton sk, SkeletonPose pose, int thigh, int shin, int foot, int toe, Vector3 ankle, float pitch, float toes, Vector2 ground, Matrix4x4 undo, Quaternion above)
    {
        var j = sk[thigh].Joint;
        var k = sk[shin].Joint;
        var a = sk[foot].Joint;
        var target = Vector3.Transform(ankle, undo);
        float want = Vector3.Distance(target, j);
        float Reach(float bend) => Vector3.Distance(Vector3.Transform(a - k, Pitch(bend)) + k, j);

        // The knee's bend, by halves between straight and folded
        const float Folded = 2.6f;
        float bendAt;
        if (want >= Reach(0f)) bendAt = 0f;
        else if (want <= Reach(Folded)) bendAt = Folded;
        else
        {
            float lo = 0f, hi = Folded;
            for (int i = 0; i < 24; i++)
            {
                float mid = (lo + hi) / 2f;
                if (Reach(mid) > want) lo = mid; else hi = mid;
            }
            bendAt = (lo + hi) / 2f;
        }
        var knee = Pitch(bendAt);
        var thighTurn = FromTo(Vector3.Transform(a - k, knee) + k - j, target - j);
        pose.Rotation[thigh] = thighTurn;
        pose.Rotation[shin] = knee;
        var chain = above * thighTurn * knee;
        var sole = Pitch(pitch);
        if (ground != Vector2.Zero) sole = Quaternion.CreateFromAxisAngle(Vector3.UnitZ, MathF.Atan(ground.X)) * Pitch(-MathF.Atan(ground.Y)) * sole;
        pose.Rotation[foot] = Quaternion.Normalize(Quaternion.Inverse(chain) * sole);
        // The chibi kit has no toes of its own
        if (toe < pose.Count) pose.Rotation[toe] = pitch > 0f ? Pitch(toes - pitch) : Quaternion.Identity;
    }

    /// <summary>The shortest turn that takes the way of <paramref name="from"/> to the way of <paramref name="to"/>.</summary>
    internal static Quaternion FromTo(Vector3 from, Vector3 to)
    {
        var a = Vector3.Normalize(from);
        var b = Vector3.Normalize(to);
        float dot = Math.Clamp(Vector3.Dot(a, b), -1f, 1f);
        if (dot > 0.999999f) return Quaternion.Identity;
        var axis = Vector3.Cross(a, b);
        if (axis.LengthSquared() < 1e-12f) return Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI);
        return Quaternion.CreateFromAxisAngle(Vector3.Normalize(axis), MathF.Acos(dot));
    }

    /// <summary>A leg lifted off the ground by <paramref name="h"/> (0 down, 1 at its highest): a step on the spot.</summary>
    private static void LiftLeg(SkeletonPose pose, float h, bool left)
    {
        if (h <= 0f) return;
        pose.Turn(left ? HumanBones.ThighL : HumanBones.ThighR, -0.32f * h);
        pose.Turn(left ? HumanBones.ShinL : HumanBones.ShinR, 0.62f * h);
        pose.Turn(left ? HumanBones.FootL : HumanBones.FootR, -0.12f * h);
    }

    // ------------------------------------------------------------------ hop, talking

    /// <summary>A hop: a crouch into it, the knees tucked at its top with the arms out at the shoulders, the legs reaching for the ground as it ends.</summary>
    private static void Hop(float progress, SkeletonPose pose)
    {
        float h = MathF.Sin(Math.Clamp(progress, 0f, 1f) * MathF.PI);
        float reachDown = Smooth(0.7f, 1f, progress);
        float tuck = h * (1f - 0.5f * reachDown);
        pose.Turn(HumanBones.ThighL, -0.55f * tuck);
        pose.Turn(HumanBones.ThighR, -0.45f * tuck);
        pose.Turn(HumanBones.ShinL, 1.0f * tuck);
        pose.Turn(HumanBones.ShinR, 0.85f * tuck);
        pose.Turn(HumanBones.FootL, -0.15f * tuck);
        pose.Turn(HumanBones.FootR, -0.15f * tuck);
        pose.Turn(HumanBones.UpperArmL, -0.25f * h, 0f, 0.95f * h);
        pose.Turn(HumanBones.UpperArmR, -0.25f * h, 0f, -0.95f * h);
        pose.Turn(HumanBones.ForeArmL, -0.3f * h);
        pose.Turn(HumanBones.ForeArmR, -0.3f * h);
        pose.Turn(HumanBones.Hips, -0.25f * tuck);
        pose.Turn(HumanBones.Spine, 0.1f * h + 0.25f * tuck);
        pose.Turn(HumanBones.Head, -0.12f * h);
        pose.Turn(HumanBones.Hair, -0.25f * h);
        pose.Turn(HumanBones.CoatTail, 0.3f * h);
        pose.Turn(HumanBones.Skirt, -0.1f * h);
        pose.Offset[HumanBones.Bag] += new Vector3(0, -0.012f * h, 0);
    }

    /// <summary>Talking with a hand: the right forearm raised before the body, the hand open, beating gently with the words; the head nodding a little.</summary>
    private static void Talk(float t, SkeletonPose pose)
    {
        // Two slow swings of times that never meet, so no beat comes back the same; the left hand joins now and then
        float beat = 0.6f * MathF.Sin(t * 2.9f) + 0.4f * MathF.Sin(t * 1.73f + 0.8f), slow = MathF.Sin(t * 0.83f);
        float left = Smooth(0.1f, 0.9f, MathF.Sin(t * 0.61f + 1.2f));
        pose.Rotation[HumanBones.UpperArmR] = Quaternion.Slerp(pose.Rotation[HumanBones.UpperArmR], Quaternion.CreateFromAxisAngle(Vector3.UnitZ, 0.26f), 0.85f);
        pose.Rotation[HumanBones.ForeArmR] = Quaternion.Slerp(pose.Rotation[HumanBones.ForeArmR], Quaternion.Identity, 0.85f);
        pose.Turn(HumanBones.UpperArmR, -0.30f - 0.05f * beat, 0f, 0.02f);
        pose.Turn(HumanBones.ForeArmR, -1.05f + 0.20f * beat, 0f, 0.22f);
        pose.Turn(HumanBones.HandR, 0.12f * beat, 0f, -0.30f);
        pose.Turn(HumanBones.UpperArmL, -0.22f * left, 0f, 0f);
        pose.Turn(HumanBones.ForeArmL, (-0.75f - 0.14f * beat) * left, 0f, -0.18f * left);
        pose.Turn(HumanBones.Chest, 0.015f * beat, 0.05f * slow);
        pose.Turn(HumanBones.Head, 0.04f * beat, -0.05f * slow, 0.03f * slow);
    }

    /// <summary>Standing about (<see cref="IdleActs"/>; style guide, "Grown animation", "Standing about"): each act held, with a little life in it.</summary>
    private static void About(Skeleton sk, IdleAct act, float t, Legs legs, SkeletonPose pose)
    {
        var shoulder = sk[HumanBones.UpperArmL].Joint;
        float hip = sk[HumanBones.Hips].Joint.Y, tall = shoulder.Y - hip, wide = shoulder.X;
        float arm = Vector3.Distance(shoulder, sk[HumanBones.ForeArmL].Joint) + Vector3.Distance(sk[HumanBones.ForeArmL].Joint, sk[HumanBones.HandL].Joint);
        // A place on the body, as a manner's (Manners.Arms): across in shoulders, up from the hips to the shoulders, ahead in arm's lengths
        Vector3 At(float x, float y, float z) => new(x * wide, hip + y * tall, shoulder.Z + z * arm);
        float breath = MathF.Sin(t * Tau / 3.6f), slow = MathF.Sin(t * 0.9f);
        switch (act)
        {
            case IdleAct.Chin:
                // Thinking: a hand to the chin, the other arm across under its elbow
                Manners.Reach(sk, pose, false, At(-0.16f, 1.06f + 0.01f * breath, 0.34f), new Vector3(-0.6f, -1f, 0.2f), 0f);
                Manners.Reach(sk, pose, true, At(-0.24f, 0.36f, 0.30f), new Vector3(1f, -0.6f, -0.1f), 0f);
                pose.Turn(HumanBones.Head, 0.10f, 0.06f * slow, 0.06f);
                break;
            case IdleAct.Watch:
                // The left wrist up before the chest, and a look down at it
                Manners.Reach(sk, pose, true, At(0.05f, 0.66f, 0.42f), new Vector3(1f, -0.5f, -0.1f), 0.5f);
                pose.Turn(HumanBones.Neck, 0.16f);
                pose.Turn(HumanBones.Head, 0.28f, -0.10f);
                break;
            case IdleAct.Neck:
                // A hand behind the neck, the head tipped into it
                Manners.Reach(sk, pose, false, At(-0.42f, 1.16f, -0.06f), new Vector3(-1f, 0.35f, 0.35f), 0f);
                pose.Turn(HumanBones.Head, 0.05f, 0.05f * slow, -0.12f);
                pose.Turn(HumanBones.Chest, 0f, 0.05f);
                break;
            case IdleAct.Stretch:
                // Both hands behind the head with the elbows out wide, the back arched (straight arms went up through a
                // scarecrow's cross, and were seen in it from across a square)
                Manners.Reach(sk, pose, true, At(0.40f, 1.36f, -0.08f), new Vector3(1f, 0.55f, 0.15f), 0f);
                Manners.Reach(sk, pose, false, At(-0.40f, 1.36f, -0.08f), new Vector3(-1f, 0.55f, 0.15f), 0f);
                pose.Turn(HumanBones.Spine, -0.09f);
                pose.Turn(HumanBones.Chest, -0.09f - 0.02f * breath);
                pose.Turn(HumanBones.Head, -0.16f);
                break;
            case IdleAct.Shift:
                // The weight over to the other foot
                float now = MathF.Sign(pose.Offset[HumanBones.Root].X) is var side && side != 0f ? -side : 1f;
                pose.Offset[HumanBones.Root] = pose.Offset[HumanBones.Root] with { X = now * 0.03f * legs.Size };
                pose.Turn(HumanBones.Hips, 0f, 0.08f * now, 0.11f * now);
                pose.Turn(HumanBones.Spine, 0f, 0f, -0.10f * now);
                pose.Turn(HumanBones.Chest, 0f, -0.05f * now, -0.05f * now);
                break;
            case IdleAct.Hips:
                // Both hands on the hips and a breath taken
                Manners.Reach(sk, pose, true, At(1.12f, 0.16f, -0.02f), new Vector3(1f, 0.1f, -0.45f), 0f);
                Manners.Reach(sk, pose, false, At(-1.12f, 0.16f, -0.02f), new Vector3(-1f, 0.1f, -0.45f), 0f);
                pose.Turn(HumanBones.Chest, -0.05f - 0.02f * breath);
                break;
        }
    }

    // ------------------------------------------------------------------ stances and rides

    /// <summary>
    /// A grown stance (style guide, "Grown animation", "Stances"): sitting on a seat <see cref="SeatShare"/> of the hip
    /// joints' height with the pelvis tilted back and the feet on the floor, sitting on the ground with the legs out,
    /// lying, swimming, fishing and tugging.
    /// </summary>
    private static void StanceClip(Skeleton sk, CharacterPose p, Legs legs, SkeletonPose pose)
    {
        var rest = RestFeet(sk);
        float hip = sk[HumanBones.ThighL].Joint.Y;
        switch (p.Stance)
        {
            case Overworld.Stance.Sit:
            {
                // The hip joints a little over the seat, the pelvis back 0.3 and the spine forward as much, so the thigh turns
                // about 70° at the hip; the shins down to the feet on the floor under the knees
                float seat = (p.Seat > 0f ? p.Seat : SeatShare * legs.HipY) + 0.075f * legs.Size;
                pose.Offset[HumanBones.Root] += new Vector3(0, seat - hip, 0);
                pose.Turn(HumanBones.Hips, -0.3f);
                pose.Turn(HumanBones.Spine, 0.32f);
                var sat = rest;
                float ahead = sk[HumanBones.ThighL].Joint.Z + 0.94f * legs.Thigh;
                sat.AnkleL = sat.AnkleL with { X = sat.AnkleL.X * 1.05f, Z = ahead };
                sat.AnkleR = sat.AnkleR with { X = sat.AnkleR.X * 1.05f, Z = ahead };
                SolveLegs(sk, pose, sat);
                pose.Turn(HumanBones.UpperArmL, -0.12f, 0f, 0.1f);
                pose.Turn(HumanBones.UpperArmR, -0.12f, 0f, -0.1f);
                pose.Turn(HumanBones.ForeArmL, -0.75f);
                pose.Turn(HumanBones.ForeArmR, -0.75f);
                pose.Turn(HumanBones.Skirt, -0.9f);
                pose.Turn(HumanBones.CoatTail, -0.55f);
                break;
            }
            case Overworld.Stance.SitGround:
            {
                // The pelvis rolled well back, so the legs out ahead are only about 60° from it at the hip
                float low = 0.12f * legs.Size;
                pose.Offset[HumanBones.Root] += new Vector3(0, low - hip, 0);
                pose.Turn(HumanBones.Hips, -0.65f);
                pose.Turn(HumanBones.Spine, 0.45f);
                pose.Turn(HumanBones.Neck, 0.12f);
                pose.Turn(HumanBones.Head, 0.08f);
                var out_ = rest;
                float ahead = sk[HumanBones.ThighL].Joint.Z + 0.93f * (legs.Thigh + legs.Shin);
                float floor = 0.045f * legs.Size;
                out_.AnkleL = out_.AnkleL with { X = out_.AnkleL.X * 1.05f, Y = floor, Z = ahead };
                out_.AnkleR = out_.AnkleR with { X = out_.AnkleR.X * 1.05f, Y = floor, Z = ahead };
                out_.PitchL = out_.PitchR = -1.2f;
                SolveLegs(sk, pose, out_);
                pose.Turn(HumanBones.UpperArmL, 0.4f, 0f, -0.12f);
                pose.Turn(HumanBones.UpperArmR, 0.4f, 0f, 0.12f);
                pose.Turn(HumanBones.Skirt, -0.85f);
                pose.Turn(HumanBones.CoatTail, -0.9f);
                break;
            }
            case Overworld.Stance.Lie:
                pose.Turn(HumanBones.Root, -MathF.PI / 2f);
                pose.Offset[HumanBones.Root] += new Vector3(0, LieLift * legs.Size, 0);
                pose.Turn(HumanBones.Head, 0.1f);
                pose.Turn(HumanBones.UpperArmL, 0f, 0f, 0.1f);
                pose.Turn(HumanBones.UpperArmR, 0f, 0f, -0.1f);
                break;
            case Overworld.Stance.Swim:
            {
                // Treading water upright: long breaststroke sweeps at the shoulders' height, the legs kicking a little apart
                float phase = p.Time / Overworld.Seats.StrokeSeconds * Tau;
                float sweep = 0.5f + 0.5f * MathF.Sin(phase);
                pose.Turn(HumanBones.Spine, 0.08f);
                pose.Turn(HumanBones.Neck, -0.08f);
                pose.Turn(HumanBones.Head, -0.1f);
                pose.Turn(HumanBones.UpperArmL, -1.2f, 0f, -0.15f - 0.65f * sweep);
                pose.Turn(HumanBones.UpperArmR, -1.2f, 0f, 0.15f + 0.65f * sweep);
                pose.Turn(HumanBones.ForeArmL, -0.6f + 0.45f * sweep);
                pose.Turn(HumanBones.ForeArmR, -0.6f + 0.45f * sweep);
                pose.Turn(HumanBones.ThighL, -0.3f - 0.18f * MathF.Cos(phase), 0f, 0.1f);
                pose.Turn(HumanBones.ThighR, -0.3f - 0.18f * MathF.Cos(phase), 0f, -0.1f);
                pose.Turn(HumanBones.ShinL, 0.65f);
                pose.Turn(HumanBones.ShinR, 0.65f);
                pose.Turn(HumanBones.FootL, 0.5f);
                pose.Turn(HumanBones.FootR, 0.5f);
                pose.Turn(HumanBones.Hair, 0.04f * MathF.Sin(phase));
                pose.Turn(HumanBones.CoatTail, 0.4f);
                break;
            }
            case Overworld.Stance.Fish:
            case Overworld.Stance.Tug:
            {
                // The rod out over the water in both hands, the left foot a little ahead; a bite pulls the arms back and up
                float pull = p.Stance == Overworld.Stance.Tug ? MathF.Floor(p.Time / Overworld.Seats.TugSeconds % 1f * 3f) / 2f : 0f;
                pose.Turn(HumanBones.Spine, -0.1f * pull);
                // (the elbows down and the hands up at the chest, the rod's way kept by the wrist: from the front the arms
                // read as holding the rod, where reaching out ahead they pointed at the eye, style guide, "Stances")
                pose.Turn(HumanBones.UpperArmR, -0.45f - 0.5f * pull, 0f, 0.22f);
                // (the forearm bent past level, so the hand comes up the picture from the front, where a forearm level
                // toward the eye put it at the waist)
                pose.Turn(HumanBones.ForeArmR, -1.6f - 0.3f * pull);
                // (the rod rises some 70° over the water, a bite lifting it further: held lower, from the field's steep
                // camera, 59° down, a rod toward the eye ran down the picture and read as held low; it must stand steeper
                // than the camera looks down to rise on the picture. Its sideways turn small, or from the front it lay
                // out to the side)
                pose.Turn(HumanBones.HandR, 1.4f - 0.35f * pull, -0.15f);
                pose.Turn(HumanBones.UpperArmL, -0.4f - 0.45f * pull, 0f, 0.38f);
                pose.Turn(HumanBones.ForeArmL, -1.1f - 0.3f * pull, 0f, 0.3f);
                var braced = rest;
                braced.AnkleL = braced.AnkleL with { Z = braced.AnkleL.Z + 0.14f * legs.Length };
                braced.AnkleR = braced.AnkleR with { Z = braced.AnkleR.Z - 0.04f * legs.Length };
                pose.Offset[HumanBones.Root] += new Vector3(0, -0.02f * legs.Size, -0.01f * legs.Size * pull);
                SolveLegs(sk, pose, braced);
                break;
            }
        }
    }

    /// <summary>How far a grown lier's body is lifted off what it lies on, in the body's size: the depth of its back.</summary>
    public const float LieLift = 0.08f;

    /// <summary>
    /// Riding (style guide, "Grown animation", "Stances"): kneeling on a Surfer's back, seated on a Bicycle with the feet
    /// on a crank that turns with the cycle, or astride a mount, crouching lower as it runs. Nothing here touches the ground.
    /// </summary>
    private static void Ride(Skeleton sk, CharacterPose p, Legs legs, SkeletonPose pose)
    {
        float hip = sk[HumanBones.ThighL].Joint.Y;
        float run = p.RunBlend > 0f ? Math.Clamp(p.RunBlend, 0f, 1f) : p.Running ? 1f : 0f;
        switch (p.Riding)
        {
            case Riding.Surf:
            case Riding.Mount when p.RideStance == RideStance.Swim:
            {
                // (a mount swimming is ridden kneeling on its back, as a Surfer is (plan 30 · FM13): its floats are too
                // wide to sit astride, so the root, which the field puts its saddle under the seat, is raised by it)
                if (p.Riding == Riding.Mount) pose.Offset[HumanBones.Root] += new Vector3(0, legs.HipY - 0.075f * legs.Size, 0);
                // Kneeling: the thighs a little forward of upright, the shins along the back behind, the body forward over
                // the right hand held ahead, the left on the thigh
                float kneel = 0.045f * legs.Size + legs.Thigh * MathF.Cos(0.3f);
                pose.Offset[HumanBones.Root] += new Vector3(0, kneel - hip, 0);
                pose.Turn(HumanBones.ThighL, -0.3f, 0f, 0.06f);
                pose.Turn(HumanBones.ThighR, -0.3f, 0f, -0.06f);
                pose.Turn(HumanBones.ShinL, MathF.PI / 2f + 0.3f);
                pose.Turn(HumanBones.ShinR, MathF.PI / 2f + 0.3f);
                pose.Turn(HumanBones.FootL, 0.6f);
                pose.Turn(HumanBones.FootR, 0.6f);
                pose.Turn(HumanBones.Spine, 0.28f);
                pose.Turn(HumanBones.Chest, 0.1f);
                pose.Turn(HumanBones.Head, -0.32f);
                pose.Turn(HumanBones.UpperArmR, -0.95f, 0f, 0.1f);
                pose.Turn(HumanBones.ForeArmR, -0.3f);
                pose.Turn(HumanBones.UpperArmL, -0.35f, 0f, 0.05f);
                pose.Turn(HumanBones.ForeArmL, -0.65f);
                pose.Turn(HumanBones.CoatTail, -0.5f);
                pose.Turn(HumanBones.Skirt, -0.9f);
                pose.Turn(HumanBones.Hair, 0.08f + 0.04f * MathF.Sin(p.Time * 3f));
                break;
            }
            case Riding.Bicycle:
            {
                // Seated, leaning to the bars, the feet on pedals round a crank ahead of and below the hips
                pose.Offset[HumanBones.Root] += new Vector3(0, -0.12f * legs.Length, 0);
                pose.Turn(HumanBones.Hips, -0.3f);
                pose.Turn(HumanBones.Spine, 0.75f);
                pose.Turn(HumanBones.Neck, -0.15f);
                pose.Turn(HumanBones.Head, -0.3f);
                // (the arms give back the turn the lowered shoulders took, or the hands hang wide of the grips and under them)
                pose.Turn(HumanBones.UpperArmL, -1.05f, 0f, -0.1f - ShouldersDown);
                pose.Turn(HumanBones.UpperArmR, -1.05f, 0f, 0.1f + ShouldersDown);
                pose.Turn(HumanBones.ForeArmL, -0.35f);
                pose.Turn(HumanBones.ForeArmR, -0.35f);
                var j = sk[HumanBones.ThighL].Joint;
                var centre = new Vector3(0, hip - 0.12f * legs.Length - 0.62f * legs.Length, j.Z + 0.2f * legs.Length);
                float crank = 0.17f * legs.Length, turn = Tau * p.Walk;
                var feet = new Feet
                {
                    AnkleL = centre + new Vector3(sk[HumanBones.FootL].Joint.X, crank * MathF.Cos(turn), crank * MathF.Sin(turn)),
                    AnkleR = centre + new Vector3(sk[HumanBones.FootR].Joint.X, -crank * MathF.Cos(turn), -crank * MathF.Sin(turn)),
                    PitchL = -0.1f, PitchR = -0.1f
                };
                SolveLegs(sk, pose, feet);
                pose.Turn(HumanBones.CoatTail, 0.35f);
                pose.Turn(HumanBones.Skirt, -0.5f);
                pose.Turn(HumanBones.Hair, 0.1f + 0.1f * Math.Clamp(p.WalkBlend, 0f, 1f));
                if (run > 0f)
                {
                    // Bent low in top gear, the arms folded back by as much so the hands stay on the bars
                    pose.Turn(HumanBones.Spine, 0.22f * run);
                    pose.Turn(HumanBones.Head, -0.2f * run);
                    pose.Turn(HumanBones.UpperArmL, 0.12f * run);
                    pose.Turn(HumanBones.UpperArmR, 0.12f * run);
                    pose.Turn(HumanBones.ForeArmL, -0.5f * run);
                    pose.Turn(HumanBones.ForeArmR, -0.5f * run);
                }
                break;
            }
            case Riding.Wing:
            {
                // Hung under a wing (the field lays the whole body forward): the arms up past the head to the bar ahead of
                // it, the back arched, the head up to see the way, the legs straight behind with the toes pointed
                float sway = 0.05f * MathF.Sin(p.Time * 1.9f);
                pose.Turn(HumanBones.Spine, -0.14f);
                pose.Turn(HumanBones.Chest, -0.06f);
                pose.Turn(HumanBones.Neck, -0.35f);
                pose.Turn(HumanBones.Head, -0.55f);
                pose.Turn(HumanBones.UpperArmL, -2.15f, 0f, 0.22f);
                pose.Turn(HumanBones.UpperArmR, -2.15f, 0f, -0.22f);
                pose.Turn(HumanBones.ForeArmL, -0.45f);
                pose.Turn(HumanBones.ForeArmR, -0.45f);
                pose.Turn(HumanBones.ThighL, 0.10f + sway, 0f, 0.05f);
                pose.Turn(HumanBones.ThighR, 0.10f - sway, 0f, -0.05f);
                pose.Turn(HumanBones.ShinL, 0.14f + sway);
                pose.Turn(HumanBones.ShinR, 0.14f - sway);
                pose.Turn(HumanBones.FootL, 0.85f);
                pose.Turn(HumanBones.FootR, 0.85f);
                pose.Turn(HumanBones.CoatTail, 0.25f + sway);
                pose.Turn(HumanBones.Skirt, 0.1f);
                pose.Turn(HumanBones.Hair, 0.45f + sway);
                break;
            }
            case Riding.Mount:
            {
                // Astride: the thighs out round the mount's back and forward, the shins down and back, the hands ahead;
                // crouched lower over it as it runs, the head up to see the way
                if (p.RideGait is { } gait)
                {
                    Horseback(sk, p, gait, legs, pose);
                    break;
                }
                float rock = 0.012f * legs.Size * MathF.Sin(2f * Tau * p.Walk) * Math.Clamp(p.WalkBlend, 0f, 1f);
                pose.Offset[HumanBones.Root] += new Vector3(0, rock, 0);
                pose.Turn(HumanBones.Hips, -0.35f);
                // The thighs spread round the mount's back where its width is told (plan 30 · FM13), the old 0.34 otherwise
                float spread = p.Astride > 0f ? AstrideSpread(sk, legs, p.Astride) : 0.34f;
                // (a small ride's rider folds the legs up, the knees forward and the feet back under the seat: RideSeats)
                float tuck = Math.Clamp(p.RideTuck, 0f, 1f);
                pose.Turn(HumanBones.ThighL, -0.6f - 0.45f * tuck, 0f, spread);
                pose.Turn(HumanBones.ThighR, -0.6f - 0.45f * tuck, 0f, -spread);
                pose.Turn(HumanBones.ShinL, 1.1f + 0.9f * tuck);
                pose.Turn(HumanBones.ShinR, 1.1f + 0.9f * tuck);
                pose.Turn(HumanBones.FootL, 0.3f);
                pose.Turn(HumanBones.FootR, 0.3f);
                pose.Turn(HumanBones.Spine, 0.5f + 0.25f * run);
                pose.Turn(HumanBones.Chest, 0.1f * run);
                pose.Turn(HumanBones.Neck, -0.05f - 0.05f * run);
                pose.Turn(HumanBones.Head, -0.12f - 0.25f * run);
                pose.Turn(HumanBones.UpperArmL, -0.8f - 0.3f * run, 0f, -0.12f);
                pose.Turn(HumanBones.UpperArmR, -0.8f - 0.3f * run, 0f, 0.12f);
                pose.Turn(HumanBones.ForeArmL, -0.5f);
                pose.Turn(HumanBones.ForeArmR, -0.5f);
                pose.Turn(HumanBones.CoatTail, 0.2f + 0.3f * run);
                pose.Turn(HumanBones.Skirt, -0.6f);
                pose.Turn(HumanBones.Hair, 0.08f + 0.18f * run);
                RideStanceOver(p.RideStance, legs, pose);
                break;
            }
        }
    }

    /// <summary>
    /// A rider on a horse (style guide, "Open world", "Four legs"): deep in the saddle at a stand and a walk, the hips giving
    /// with it; rising every other beat of a trot; rocking in a canter; over a gallop standing in the stirrups, folded forward
    /// along the neck with the hands up the mane. The heels down, the reins in both hands.
    /// </summary>
    private static void Horseback(Skeleton sk, CharacterPose p, float gait, Legs legs, SkeletonPose pose)
    {
        float going = Math.Clamp(p.WalkBlend, 0f, 1f), f = p.Walk;
        float trot = going * Math.Clamp(1f - MathF.Abs(gait - 1f), 0f, 1f), canter = going * Math.Clamp(1f - MathF.Abs(gait - 2f), 0f, 1f), gallop = going * Math.Clamp(gait - 2f, 0f, 1f), walk = going * Math.Clamp(1f - gait, 0f, 1f);
        float Wave(float at) => MathF.Cos(Tau * (f - at));
        // (up with one diagonal pair of feet, down with the other)
        float rise = trot * (0.5f + 0.5f * Wave(0.35f));
        float beat = Wave(0.55f);
        pose.Offset[HumanBones.Root] += new Vector3(0f, legs.Size * (0.080f * rise + 0.046f * gallop + 0.010f * gallop * beat + 0.012f * canter * Wave(0.1f)), legs.Size * (0.015f * rise - 0.035f * gallop));
        float spread = p.Astride > 0f ? AstrideSpread(sk, legs, p.Astride) : 0.34f;
        float stand = 0.38f * rise + 0.16f * gallop;
        float hips = -0.06f + 0.05f * walk * MathF.Cos(2f * Tau * (f - 0.1f)) + 0.10f * canter * Wave(0.30f) + 0.22f * gallop;
        pose.Turn(HumanBones.Hips, hips);
        float thigh = -1.02f + stand - hips, shin = 1.32f - 1.05f * stand;
        pose.Turn(HumanBones.ThighL, thigh, 0f, spread);
        pose.Turn(HumanBones.ThighR, thigh, 0f, -spread);
        pose.Turn(HumanBones.ShinL, shin);
        pose.Turn(HumanBones.ShinR, shin);
        float foot = -0.12f - (thigh + hips + shin);
        pose.Turn(HumanBones.FootL, foot);
        pose.Turn(HumanBones.FootR, foot);
        float forward = 0.10f + 0.16f * trot + 0.14f * canter + 0.40f * gallop - 0.06f * canter * Wave(0.30f) + 0.03f * gallop * beat;
        pose.Turn(HumanBones.Spine, forward);
        pose.Turn(HumanBones.Chest, 0.03f + 0.14f * gallop, 0f, 0.02f * walk * Wave(0.2f));
        pose.Turn(HumanBones.Neck, -0.05f - 0.06f * canter - 0.24f * gallop);
        pose.Turn(HumanBones.Head, -0.02f - 0.10f * trot - 0.10f * canter - 0.50f * gallop - 0.02f * gallop * beat);
        // The hands low before the saddle, up the neck and giving with it at speed
        float reach = -0.34f - 0.05f * trot - 0.10f * canter - 0.42f * gallop - (0.03f * walk + 0.06f * canter + 0.09f * gallop) * Wave(0.52f) - 0.10f * rise;
        float fold = -1.12f + 0.10f * canter + 0.36f * gallop;
        pose.Turn(HumanBones.UpperArmL, reach - forward * 0.6f, 0f, -0.06f);
        pose.Turn(HumanBones.UpperArmR, reach - forward * 0.6f, 0f, 0.06f);
        pose.Turn(HumanBones.ForeArmL, fold, -0.20f, 0f);
        pose.Turn(HumanBones.ForeArmR, fold, 0.20f, 0f);
        float wind = 0.05f * going + 0.10f * canter + 0.26f * gallop, flutter = (0.03f * canter + 0.06f * gallop) * MathF.Sin(2f * Tau * f + 0.8f);
        pose.Turn(HumanBones.CoatTail, 0.25f + 1.4f * wind + flutter);
        pose.Turn(HumanBones.Skirt, -0.55f);
        pose.Turn(HumanBones.Hair, 0.05f + wind + flutter);
        pose.Turn(HumanBones.Bag, 0.10f * rise + 0.12f * gallop + flutter);
    }

    /// <summary>
    /// How far a rider's root is under the top of what they sit astride, in model units (plan 30 · FM13): the hip
    /// joints' height less the seat's flesh under them, as the sitter's (<see cref="StanceClip"/>, 0.075 of the body's size).
    /// </summary>
    public static float SaddleOf(Skeleton sk)
    {
        var legs = LegsOf(sk);
        return legs.HipY - 0.075f * legs.Size;
    }

    /// <summary>The widest the thighs spread astride (a roll at the hip): wider stretches the crotch's edges past what the grown sculpt's weights hold.</summary>
    public const float MostSpread = 0.6f;

    /// <summary>How far a climbing rider is leant forward about the hips onto the mount's back (plan 30 · FM13), in radians: the field leans the root, the clip turns the thighs back by as much.</summary>
    public const float ClimbLean = 0.6f;

    /// <summary>The thighs' spread (a roll at the hip) that brings the knees clear of a mount <paramref name="halfWidth"/> wide at the seat, with a thigh's girth to spare.</summary>
    internal static float AstrideSpread(Skeleton sk, Legs legs, float halfWidth)
    {
        float hipX = MathF.Abs(sk[HumanBones.ThighL].Joint.X);
        float clear = halfWidth + 0.06f * legs.Size - hipX;
        float share = Math.Clamp(clear / MathF.Max(1e-4f, legs.Thigh), 0f, 0.95f);
        return Math.Clamp(MathF.Asin(share), 0.34f, MostSpread);
    }

    /// <summary>
    /// What a rider's stance adds over sitting astride (style guide, "Open world", "The mount"): a dash crouches lower
    /// with the head up, a glide sits up with the arms out wide, a climb lies flat along the mount's back with the head
    /// turned up the face. Seated adds nothing; a swim is ridden kneeling (<see cref="Ride"/>).
    /// </summary>
    private static void RideStanceOver(RideStance stance, Legs legs, SkeletonPose pose)
    {
        switch (stance)
        {
            case RideStance.Dash:
                pose.Turn(HumanBones.Spine, 0.08f);
                pose.Turn(HumanBones.Neck, -0.1f);
                pose.Turn(HumanBones.Head, -0.2f);
                pose.Turn(HumanBones.UpperArmL, -0.2f);
                pose.Turn(HumanBones.UpperArmR, -0.2f);
                pose.Turn(HumanBones.CoatTail, 0.3f);
                pose.Turn(HumanBones.Hair, 0.15f);
                break;
            case RideStance.Glide:
                pose.Turn(HumanBones.Spine, -0.25f);
                pose.Turn(HumanBones.Head, 0.1f);
                pose.Turn(HumanBones.UpperArmL, 0.35f, 0f, 0.75f);
                pose.Turn(HumanBones.UpperArmR, 0.35f, 0f, -0.75f);
                pose.Turn(HumanBones.ForeArmL, 0.3f);
                pose.Turn(HumanBones.ForeArmR, 0.3f);
                pose.Turn(HumanBones.CoatTail, 0.6f);
                pose.Turn(HumanBones.Hair, 0.3f);
                break;
            case RideStance.Climb:
                // (the field leans the whole rider ClimbLean forward onto the mount's back; the thighs are turned back by it)
                pose.Turn(HumanBones.ThighL, ClimbLean);
                pose.Turn(HumanBones.ThighR, ClimbLean);
                pose.Turn(HumanBones.Spine, 0.15f);
                pose.Turn(HumanBones.Hips, -0.15f);
                pose.Turn(HumanBones.Neck, -0.25f);
                pose.Turn(HumanBones.Head, -0.45f);
                pose.Turn(HumanBones.UpperArmL, -0.5f);
                pose.Turn(HumanBones.UpperArmR, -0.5f);
                break;
            case RideStance.Reins:
                // The grid's ride on land (plan 30, the gate's owed): the upper arms back nearly to hanging and the forearms
                // forward, the hands down on the ride's back before the hips, under the seat's line, so that facing the
                // camera no hand rises over the ride's card
                pose.Turn(HumanBones.UpperArmL, 0.6f, 0f, 0.05f);
                pose.Turn(HumanBones.UpperArmR, 0.6f, 0f, -0.05f);
                pose.Turn(HumanBones.ForeArmL, -0.15f);
                pose.Turn(HumanBones.ForeArmR, -0.15f);
                break;
        }
    }

    // ------------------------------------------------------------------ emotes

    /// <summary>The emotes at a grown body's size (style guide, "Grown animation"), over a standing pose whose feet are solved after.</summary>
    private static void EmoteClip(Emote emote, float t, Legs legs, SkeletonPose pose)
    {
        float d = CharacterAnimation.Duration(emote);
        switch (emote)
        {
            case Emote.Wave:
            {
                // The upper arm out a little over the shoulder's line, the forearm upright beside the head with the palm
                // to the front, waving from the elbow (w117: the elbow over the shoulder and the arm almost straight read
                // as bent the wrong way)
                float wave = MathF.Sin(t * Tau * 2.2f);
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.UpperArmR, -0.15f, 0f, -1.12f);
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.ForeArmR, -0.1f, 0f, -1.62f + 0.32f * wave);
                pose.Turn(HumanBones.HandR, 0f, -1.2f, 0f);
                pose.Turn(HumanBones.ClavicleR, 0f, 0f, -0.15f);
                pose.Turn(HumanBones.Head, 0f, -0.08f, 0.06f);
                pose.Turn(HumanBones.Hair, 0f, 0f, -0.03f * wave);
                break;
            }
            case Emote.Surprised:
            {
                // A start back, the hands up before the chest, the head up
                float jump = MathF.Sin(Math.Clamp(t / 0.3f, 0f, 1f) * MathF.PI);
                pose.Offset[HumanBones.Root] += new Vector3(0, -0.015f * legs.Size * jump, -0.03f * legs.Size * Smooth(0f, 0.3f, t));
                pose.Turn(HumanBones.Spine, -0.1f);
                pose.Turn(HumanBones.Chest, -0.06f);
                pose.Turn(HumanBones.Head, -0.16f);
                pose.Turn(HumanBones.ClavicleL, 0f, 0f, 0.06f);
                pose.Turn(HumanBones.ClavicleR, 0f, 0f, -0.06f);
                pose.Turn(HumanBones.UpperArmL, -0.75f, 0f, 0.1f);
                pose.Turn(HumanBones.UpperArmR, -0.75f, 0f, -0.1f);
                pose.Turn(HumanBones.ForeArmL, -1.35f);
                pose.Turn(HumanBones.ForeArmR, -1.35f);
                pose.Turn(HumanBones.Hair, -0.2f * jump);
                break;
            }
            case Emote.Nod:
            {
                float nod = MathF.Max(0f, MathF.Sin(t * Tau * 2f));
                pose.Turn(HumanBones.Neck, 0.1f * nod);
                pose.Turn(HumanBones.Head, 0.2f * nod);
                pose.Turn(HumanBones.Hair, 0.08f * MathF.Max(0f, MathF.Sin(t * Tau * 2f - 0.8f)));
                break;
            }
            case Emote.Cheer:
            {
                // Both arms up in a V, bouncing on the knees
                float bounce = MathF.Abs(MathF.Sin(t * Tau * 1.6f));
                pose.Offset[HumanBones.Root] += new Vector3(0, -0.03f * legs.Size * (1f - bounce), 0);
                pose.Rotation[HumanBones.UpperArmL] = Quaternion.Identity;
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Identity;
                // The shoulders lifted on the collarbones and the forearms up from the elbows, so the armpit isn't stretched
                pose.Turn(HumanBones.UpperArmL, -0.15f, 0f, 0.95f);
                pose.Turn(HumanBones.UpperArmR, -0.15f, 0f, -0.95f);
                pose.Rotation[HumanBones.ForeArmL] = Quaternion.Identity;
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.ForeArmL, -0.1f, 0f, 1.15f);
                pose.Turn(HumanBones.ForeArmR, -0.1f, 0f, -1.15f);
                pose.Turn(HumanBones.ClavicleL, 0f, 0f, 0.25f);
                pose.Turn(HumanBones.ClavicleR, 0f, 0f, -0.25f);
                pose.Turn(HumanBones.Head, -0.18f);
                pose.Turn(HumanBones.Hair, -0.1f * bounce);
                break;
            }
            case Emote.Throw:
            {
                // Overarm: back and up, over the top as the chest turns into it, let go at the release, through low across the body
                float back = Smooth(0f, 0.18f, t) * (1f - Smooth(0.18f, CharacterAnimation.ThrowRelease, t));
                float over = Smooth(0.16f, CharacterAnimation.ThrowRelease, t) * (1f - Smooth(CharacterAnimation.ThrowRelease + 0.05f, 0.62f, t));
                float through = Smooth(CharacterAnimation.ThrowRelease, 0.45f, t);
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.UpperArmR, 1.2f * back - 2.6f * over - 0.95f * through * (1f - over), 0f, -0.6f * back - 0.25f * over);
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.ForeArmR, -1.4f * back - 0.25f * over - 0.3f * through);
                pose.Turn(HumanBones.ClavicleR, 0.1f * back - 0.12f * over, 0f, -0.1f * back);
                pose.Turn(HumanBones.UpperArmL, -0.55f * back + 0.3f * through, 0f, 0.35f * back);
                pose.Turn(HumanBones.Spine, -0.08f * back + 0.12f * over + 0.08f * through, -0.2f * back + 0.15f * over);
                pose.Turn(HumanBones.Chest, -0.06f * back + 0.12f * over + 0.06f * through, -0.25f * back + 0.2f * over);
                pose.Turn(HumanBones.Head, 0.06f * back - 0.08f * over, 0.3f * back - 0.25f * over);
                pose.Offset[HumanBones.Root] += new Vector3(0, -0.01f * legs.Size * over, 0.02f * legs.Size * (over + through * (1f - over)));
                pose.Turn(HumanBones.Hair, 0.15f * back - 0.2f * over);
                break;
            }
            case Emote.Bow:
            {
                // From the hips, the spine and the head following, the arms hanging straight down, the hips going back over the feet
                float bend = Smooth(0.05f, 0.4f, t) * (1f - Smooth(d - 0.45f, d - 0.1f, t));
                pose.Offset[HumanBones.Root] += new Vector3(0, 0, -0.04f * legs.Size * bend);
                pose.Turn(HumanBones.Hips, 0.45f * bend);
                pose.Turn(HumanBones.Spine, 0.2f * bend);
                pose.Turn(HumanBones.Chest, 0.08f * bend);
                pose.Turn(HumanBones.Neck, 0.08f * bend);
                pose.Turn(HumanBones.Head, 0.12f * bend);
                pose.Turn(HumanBones.UpperArmL, -0.75f * bend, 0f, -0.04f * bend);
                pose.Turn(HumanBones.UpperArmR, -0.75f * bend, 0f, 0.04f * bend);
                pose.Turn(HumanBones.ForeArmL, 0.1f * bend);
                pose.Turn(HumanBones.ForeArmR, 0.1f * bend);
                pose.Turn(HumanBones.Hair, 0.15f * bend);
                pose.Turn(HumanBones.Bag, -0.2f * bend);
                pose.Turn(HumanBones.CoatTail, -0.35f * bend);
                pose.Turn(HumanBones.Skirt, -0.3f * bend);
                break;
            }
            case Emote.Shrug:
            {
                // Both collarbones up, the forearms out with the palms up, the head tilted
                float up = Smooth(0.1f, 0.35f, t) * (1f - Smooth(d - 0.4f, d - 0.12f, t));
                pose.Turn(HumanBones.ClavicleL, 0f, 0f, 0.22f * up);
                pose.Turn(HumanBones.ClavicleR, 0f, 0f, -0.22f * up);
                pose.Turn(HumanBones.UpperArmL, -0.15f * up, 0f, -0.1f * up);
                pose.Turn(HumanBones.UpperArmR, -0.15f * up, 0f, 0.1f * up);
                pose.Turn(HumanBones.ForeArmL, -1.0f * up, 0f, 0.6f * up);
                pose.Turn(HumanBones.ForeArmR, -1.0f * up, 0f, -0.6f * up);
                pose.Turn(HumanBones.HandL, 0f, 0f, 0.4f * up);
                pose.Turn(HumanBones.HandR, 0f, 0f, -0.4f * up);
                pose.Turn(HumanBones.Head, 0.04f * up, 0f, 0.14f * up);
                break;
            }
            case Emote.Point:
            {
                // The right arm straight out ahead at the shoulder's height, the chest and the head turned after it
                float out_ = Smooth(0.05f, 0.3f, t) * (1f - Smooth(d - 0.35f, d - 0.08f, t));
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Slerp(pose.Rotation[HumanBones.UpperArmR], Quaternion.Identity, out_);
                pose.Turn(HumanBones.UpperArmR, -1.5f * out_, 0f, 0.36f * out_);
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Slerp(pose.Rotation[HumanBones.ForeArmR], Quaternion.Identity, out_);
                pose.Rotation[HumanBones.HandR] = Quaternion.Slerp(pose.Rotation[HumanBones.HandR], Quaternion.Identity, out_);
                pose.Turn(HumanBones.ClavicleR, -0.05f * out_);
                pose.Turn(HumanBones.Chest, 0f, -0.14f * out_);
                pose.Turn(HumanBones.Head, 0.03f * out_, -0.12f * out_);
                break;
            }
            case Emote.Laugh:
            {
                // The head back, the chest shaking with it, the hands at the belly
                float back = Smooth(0.05f, 0.3f, t) * (1f - Smooth(d - 0.35f, d - 0.08f, t));
                float shake = MathF.Abs(MathF.Sin(t * Tau * 3.5f)) * back;
                pose.Turn(HumanBones.Neck, -0.14f * back);
                pose.Turn(HumanBones.Head, -0.26f * back + 0.05f * shake);
                pose.Turn(HumanBones.Spine, -0.1f * back);
                pose.Offset[HumanBones.Chest] += new Vector3(0, 0.006f * legs.Size * shake, 0);
                pose.Turn(HumanBones.UpperArmL, -0.12f * back, 0f, 0.04f * back);
                pose.Turn(HumanBones.UpperArmR, -0.12f * back, 0f, -0.04f * back);
                pose.Turn(HumanBones.ForeArmL, -1.2f * back, 0f, -0.55f * back);
                pose.Turn(HumanBones.ForeArmR, -1.2f * back, 0f, 0.55f * back);
                pose.Turn(HumanBones.Hair, -0.12f * back + 0.06f * shake);
                break;
            }
        }
    }
}
