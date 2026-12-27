using System;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The characters' animation clips, written in code: idle breathing, the walk and run cycles, the ledge hop and
/// the emotes, blended by the pose's inputs. Hair, bag and skirt follow through: they lag the body's bounce and
/// swing back after it. Angles are in radians about the model axes (the character faces +Z; L is +X): a positive
/// pitch swings a hanging limb backward and tips the face down; a positive roll lifts the left arm outward.
/// No GPU calls.
/// </summary>
internal static class CharacterAnimation
{
    private const float Tau = MathF.PI * 2f;

    /// <summary>How long each emote lasts, in seconds.</summary>
    public static float Duration(Emote emote) => emote switch
    {
        Emote.Wave => 1.6f,
        Emote.Surprised => 0.9f,
        Emote.Nod => 1.0f,
        Emote.Cheer => 1.4f,
        Emote.Throw => 0.75f,
        Emote.Bow => 1.2f,
        Emote.Shrug => 1.0f,
        Emote.Point => 1.2f,
        Emote.Laugh => 1.4f,
        _ => 0f
    };

    /// <summary>
    /// The emote a script's gesture plays (plan 11 · C11); none for a jump, which is the hop's clip played on the
    /// spot (<see cref="HopOnTheSpot"/>).
    /// </summary>
    public static Emote EmoteOf(Gesture gesture) => gesture switch
    {
        Gesture.Wave => Emote.Wave,
        Gesture.Nod => Emote.Nod,
        Gesture.Cheer => Emote.Cheer,
        Gesture.Surprised => Emote.Surprised,
        Gesture.Bow => Emote.Bow,
        Gesture.Shrug => Emote.Shrug,
        Gesture.Point => Emote.Point,
        Gesture.Laugh => Emote.Laugh,
        _ => Emote.None
    };

    /// <summary>The face a script's mood holds (plan 11 · C11).</summary>
    public static Expression ExpressionOf(Mood mood) => mood switch
    {
        Mood.Happy => Expression.Happy,
        Mood.Surprised => Expression.Surprised,
        Mood.Sad => Expression.Sad,
        Mood.Angry => Expression.Angry,
        _ => Expression.Neutral
    };

    /// <summary>
    /// The pose of someone playing a gesture <paramref name="age"/> seconds into its round: an emote over the idle,
    /// or for a jump the hop's progress (the lift is the caller's, <see cref="JumpLift"/>).
    /// </summary>
    public static void Act(ref CharacterPose pose, Gesture gesture, float age)
    {
        if (gesture == Gesture.Jump)
        {
            pose.Hop = HopOnTheSpot(age);
            return;
        }
        pose.Emote = EmoteOf(gesture);
        pose.EmoteTime = age;
    }

    /// <summary>A jump on the spot's progress through the hop's clip, <paramref name="age"/> seconds into it; 0 once it is over.</summary>
    public static float HopOnTheSpot(float age) => age > 0f && age < Acting.JumpSeconds ? age / Acting.JumpSeconds : 0f;

    /// <summary>How high a jump on the spot lifts its jumper, in texels of the field (32 to a tile): eight at its height.</summary>
    public static float JumpLift(float age) => MathF.Round(Acting.JumpTexels * MathF.Sin(HopOnTheSpot(age) * MathF.PI));

    /// <summary>When a throw lets go of the ball, seconds into the emote.</summary>
    public const float ThrowRelease = 0.3f;

    /// <summary>The face an emote pulls, unless the pose asks for another.</summary>
    public static Expression ExpressionOf(CharacterPose p)
    {
        if (p.Expression != Expression.Neutral) return p.Expression;
        if (p.EmoteTime >= Duration(p.Emote)) return Expression.Neutral;
        return p.Emote switch
        {
            Emote.Wave or Emote.Cheer or Emote.Laugh => Expression.Happy,
            Emote.Surprised => Expression.Surprised,
            _ => Expression.Neutral
        };
    }

    private static SkeletonPose? walkScratch, extraScratch;

    /// <summary>
    /// Poses a rig for a frame: a humanoid of the grown kit by its own clips (plan 30 · FM5, <see cref="GrownAnimation"/>),
    /// everything else by the chibi kit's (<see cref="ApplyChibi"/>), which are as they always were.
    /// </summary>
    public static void Apply(CharacterRig rig, CharacterPose p, SkeletonPose pose)
    {
        if (rig.Kind == RigKind.Humanoid && rig.Style.Kit == Data.CharacterKit.Grown && pose.Count >= HumanBones.GrownCount)
        {
            GrownAnimation.Apply(rig, p, pose);
            return;
        }
        ApplyChibi(rig, p, pose);
    }

    /// <summary>The chibi kit's clips, on any humanoid: a grown body follows them with its seven appended bones at rest.</summary>
    public static void ApplyChibi(CharacterRig rig, CharacterPose p, SkeletonPose pose)
    {
        pose.Reset();
        switch (rig.Kind)
        {
            case RigKind.Briefcase:
                return;
            case RigKind.Rift:
                Rift(p, pose);
                return;
        }

        var walk = walkScratch is { } w && w.Count == pose.Count ? w : walkScratch = new SkeletonPose(pose.Count);
        var extra = extraScratch is { } e && e.Count == pose.Count ? e : extraScratch = new SkeletonPose(pose.Count);

        // On a bicycle the whole body is the rider's (style guide, "On a bicycle")
        if (p.Riding == Riding.Bicycle && p.Stance == Overworld.Stance.Stand)
        {
            BicycleArt.Ride(rig, p.Walk, p.Running, pose);
            return;
        }
        Idle(p.Time, pose);
        // A stance is breathed in as the idle is, and nothing else plays over it (plan 11 · C7)
        if (p.Stance != Overworld.Stance.Stand)
        {
            StanceClip(rig, p.Stance, p.Time, pose);
            return;
        }
        Stand(rig, p, pose);
        // Standing about (style guide, "Sprites"): what the hands do for a while, and a look to a side
        if (p.Idle != IdleAct.None && p.IdleShare > 0f && !p.Ready && p.Emote == Emote.None)
        {
            extra.CopyFrom(pose);
            About(rig, p, extra);
            pose.BlendToward(extra, p.IdleShare);
        }
        if (p.Gaze != Vector2.Zero)
        {
            pose.Turn(HumanBones.Spine, 0f, 0.12f * p.Gaze.X);
            pose.Turn(HumanBones.Head, p.Gaze.Y, p.Gaze.X);
        }
        if (p.WalkBlend > 0f)
        {
            walk.Reset();
            Gait(rig.Skeleton, p.Walk, p.Running, walk);
            pose.BlendToward(walk, Math.Clamp(p.WalkBlend, 0f, 1f));
        }
        if (p.Hop > 0f && p.Hop < 1f)
        {
            extra.Reset();
            Hop(p.Hop, extra);
            pose.BlendToward(extra, MathF.Sin(p.Hop * MathF.PI));
        }
        float duration = Duration(p.Emote);
        if (p.Emote != Emote.None && p.EmoteTime < duration)
        {
            extra.Reset();
            Idle(p.Time, extra);
            Weight(rig, p, extra);
            EmoteClip(p.Emote, p.EmoteTime, extra);
            float t = p.EmoteTime;
            float envelope = Smooth(0f, 0.18f, t) * (1f - Smooth(duration - 0.22f, duration, t));
            pose.BlendToward(extra, envelope);
        }
    }

    private static float Smooth(float a, float b, float x)
    {
        float t = Math.Clamp((x - a) / (b - a), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    private static void Up(SkeletonPose pose, int bone, float dy) => pose.Offset[bone] += new Vector3(0, dy, 0);

    // ------------------------------------------------------------------ clips

    /// <summary>
    /// A stance over the idle (plan 11 · C7; style guide, "Characters", "Stances"). Sitting, the whole body drops by
    /// the height between the hips and the knees, so with the thighs turned level ahead and the shins straight down
    /// the feet stay on the ground; the hands rest on the lap and a skirt or a coat's tails lie forward. On the ground
    /// the hips drop to it and the legs lie out ahead; lying, the body turns onto its back about the feet, the head
    /// along the way behind them, lifted by the body's depth so the back rests on what is under it.
    /// </summary>
    private static void StanceClip(CharacterRig rig, Overworld.Stance stance, float time, SkeletonPose pose)
    {
        float hips = rig.Skeleton[HumanBones.Hips].Joint.Y, knee = rig.Skeleton[HumanBones.ShinL].Joint.Y;
        switch (stance)
        {
            case Overworld.Stance.Sit:
                Up(pose, HumanBones.Root, -(hips - knee));
                pose.Turn(HumanBones.ThighL, -MathF.PI / 2f, 0f, 0.05f);
                pose.Turn(HumanBones.ThighR, -MathF.PI / 2f, 0f, -0.05f);
                pose.Turn(HumanBones.ShinL, MathF.PI / 2f - 0.03f);
                pose.Turn(HumanBones.ShinR, MathF.PI / 2f - 0.03f);
                pose.Turn(HumanBones.UpperArmL, -0.4f, 0f, 0.1f);
                pose.Turn(HumanBones.UpperArmR, -0.4f, 0f, -0.1f);
                pose.Turn(HumanBones.ForeArmL, -0.85f);
                pose.Turn(HumanBones.ForeArmR, -0.85f);
                pose.Turn(HumanBones.Skirt, -1.25f);
                break;
            case Overworld.Stance.SitGround:
                Up(pose, HumanBones.Root, -(hips - 0.075f));
                pose.Turn(HumanBones.ThighL, -1.42f, 0f, 0.12f);
                pose.Turn(HumanBones.ThighR, -1.42f, 0f, -0.12f);
                pose.Turn(HumanBones.ShinL, 0.3f);
                pose.Turn(HumanBones.ShinR, 0.3f);
                pose.Turn(HumanBones.FootL, -0.35f);
                pose.Turn(HumanBones.FootR, -0.35f);
                pose.Turn(HumanBones.UpperArmL, 0.12f, 0f, -0.18f);
                pose.Turn(HumanBones.UpperArmR, 0.12f, 0f, 0.18f);
                pose.Turn(HumanBones.Skirt, -1.3f);
                break;
            case Overworld.Stance.Lie:
                pose.Turn(HumanBones.Root, -MathF.PI / 2f);
                Up(pose, HumanBones.Root, LieLift);
                // The head lies back on the pillow rather than tipped up to the camera
                pose.Turn(HumanBones.Head, 0.1f);
                pose.Turn(HumanBones.UpperArmL, 0f, 0f, 0.12f);
                pose.Turn(HumanBones.UpperArmR, 0f, 0f, -0.12f);
                break;
            case Overworld.Stance.Swim:
            {
                // Treading water upright (plan 11 · C8): the arms out at the shoulders' height sweeping out and round
                // in a breaststroke, a stroke every Seats.StrokeSeconds, the legs a little apart and kicking
                float phase = time / Overworld.Seats.StrokeSeconds * Tau;
                float sweep = 0.5f + 0.5f * MathF.Sin(phase);
                pose.Turn(HumanBones.Spine, 0.08f);
                pose.Turn(HumanBones.Head, -0.12f);
                pose.Turn(HumanBones.UpperArmL, -1.15f, 0f, -0.2f - 0.55f * sweep);
                pose.Turn(HumanBones.UpperArmR, -1.15f, 0f, 0.2f + 0.55f * sweep);
                pose.Turn(HumanBones.ForeArmL, -0.7f + 0.5f * sweep);
                pose.Turn(HumanBones.ForeArmR, -0.7f + 0.5f * sweep);
                pose.Turn(HumanBones.ThighL, -0.3f - 0.15f * MathF.Cos(phase), 0f, 0.12f);
                pose.Turn(HumanBones.ThighR, -0.3f - 0.15f * MathF.Cos(phase), 0f, -0.12f);
                pose.Turn(HumanBones.ShinL, 0.6f);
                pose.Turn(HumanBones.ShinR, 0.6f);
                pose.Turn(HumanBones.Hair, 0.04f * MathF.Sin(phase));
                break;
            }
            case Overworld.Stance.Fish:
            case Overworld.Stance.Tug:
            {
                // The rod out over the water in both hands, the right forward (plan 11 · C8); on a bite the arms pull
                // back and up in three beats a pull, the body leaning back against it
                float pull = stance == Overworld.Stance.Tug ? MathF.Floor(time / Overworld.Seats.TugSeconds % 1f * 3f) / 2f : 0f;
                pose.Turn(HumanBones.Spine, -0.12f * pull);
                pose.Turn(HumanBones.UpperArmR, -0.95f - 0.55f * pull, 0f, 0.15f);
                pose.Turn(HumanBones.ForeArmR, -0.45f - 0.3f * pull);
                // The wrist tipped down so the rod points out over the water nearly level, not up with the raised arm
                // (a rod tilted up toward the camera as much as the sprite's camera looks down would vanish from the front)
                pose.Turn(HumanBones.HandR, 1.85f - 0.7f * pull, -0.55f);
                pose.Turn(HumanBones.UpperArmL, -0.8f - 0.5f * pull, 0f, 0.35f);
                pose.Turn(HumanBones.ForeArmL, -0.75f - 0.3f * pull, 0f, 0.3f);
                break;
            }
        }
    }

    /// <summary>How far a lier's body is lifted off what it lies on: the depth of the back behind the feet' line.</summary>
    public const float LieLift = 0.1f;

    /// <summary>Standing: breathing, the arms down from the sculpted A-pose, the head tipped up toward the camera.</summary>
    private static void Idle(float t, SkeletonPose pose)
    {
        float breath = MathF.Sin(t * Tau / 3.4f);
        Up(pose, HumanBones.Spine, 0.003f * breath);
        pose.Turn(HumanBones.Spine, -0.02f - 0.012f * breath);
        pose.Turn(HumanBones.Head, -0.1f + 0.02f * MathF.Sin(t * 2.3f + 0.6f), 0.04f * MathF.Sin(t * 0.7f));
        pose.Turn(HumanBones.UpperArmL, 0.03f, 0f, -0.26f + 0.015f * breath);
        pose.Turn(HumanBones.UpperArmR, 0.03f, 0f, 0.26f - 0.015f * breath);
        pose.Turn(HumanBones.ForeArmL, -0.2f, 0f, -0.06f);
        pose.Turn(HumanBones.ForeArmR, -0.2f, 0f, 0.06f);
        pose.Turn(HumanBones.HandL, 0f, 0f, -0.1f);
        pose.Turn(HumanBones.HandR, 0f, 0f, 0.1f);
        pose.Turn(HumanBones.ShinL, 0.03f);
        pose.Turn(HumanBones.ShinR, 0.03f);
        pose.Turn(HumanBones.Hair, 0.03f * breath);
        pose.Turn(HumanBones.Bag, -0.02f * breath);
    }

    /// <summary>Someone standing: the weight on one foot, the other set a little out, and the arms as the look's manner has them.</summary>
    private static void Stand(CharacterRig rig, CharacterPose p, SkeletonPose pose)
    {
        Weight(rig, p, pose);
        Manners.Arms(rig.Skeleton, Manners.Of(rig.Style), Manners.OnGuard(rig.Style, p.Ready), Manners.SideOf(rig.Style), MathF.Sin(p.Time * Tau / 3.4f), pose);
    }

    /// <summary>The acts of <see cref="IdleActs"/> on a chibi body: short arms and a large head, so a hand goes to the cheek and not under the chin.</summary>
    private static void About(CharacterRig rig, CharacterPose p, SkeletonPose pose)
    {
        var sk = rig.Skeleton;
        var shoulder = sk[HumanBones.UpperArmL].Joint;
        float hip = sk[HumanBones.Hips].Joint.Y, tall = shoulder.Y - hip, wide = shoulder.X;
        float arm = Vector3.Distance(shoulder, sk[HumanBones.ForeArmL].Joint) + Vector3.Distance(sk[HumanBones.ForeArmL].Joint, sk[HumanBones.HandL].Joint);
        // A place on the body, as a manner's: across in shoulders, up from the hips to the shoulders, ahead in arm's lengths
        Vector3 At(float x, float y, float z) => new(x * wide, hip + y * tall, shoulder.Z + z * arm);
        float side = Manners.SideOf(rig.Style);
        switch (p.Idle)
        {
            case IdleAct.Chin:
                Manners.Reach(sk, pose, false, At(-0.2f, 1.2f, 0.72f), new Vector3(-0.8f, -1f, 0.2f), 0f);
                Manners.Reach(sk, pose, true, At(-0.05f, 0.5f, 0.46f), new Vector3(1f, -0.7f, 0f), 0f);
                pose.Turn(HumanBones.Head, 0.06f, 0f, 0.1f);
                break;
            case IdleAct.Watch:
                Manners.Reach(sk, pose, true, At(0.2f, 0.72f, 0.7f), new Vector3(1f, -0.6f, 0f), 0f);
                pose.Turn(HumanBones.Head, 0.2f, 0.12f);
                break;
            case IdleAct.Neck:
                Manners.Reach(sk, pose, false, At(-1.5f, 1.9f, -0.25f), new Vector3(-1f, 0.2f, 0.2f), 0f);
                pose.Turn(HumanBones.Head, 0.05f, 0f, -0.14f);
                break;
            case IdleAct.Stretch:
                Manners.Reach(sk, pose, true, At(1.45f, 1.95f, -0.2f), new Vector3(1f, 0.45f, 0.2f), 0f);
                Manners.Reach(sk, pose, false, At(-1.45f, 1.95f, -0.2f), new Vector3(-1f, 0.45f, 0.2f), 0f);
                pose.Turn(HumanBones.Spine, -0.12f);
                pose.Turn(HumanBones.Head, -0.1f);
                break;
            case IdleAct.Shift:
                pose.Offset[HumanBones.Root] -= new Vector3(side * 0.045f, 0f, 0f);
                pose.Turn(HumanBones.Hips, 0f, -0.08f * side, -0.08f * side);
                pose.Turn(HumanBones.Spine, 0f, 0f, 0.14f * side);
                pose.Turn(HumanBones.Head, 0f, 0f, -0.08f * side);
                break;
            case IdleAct.Hips:
                Manners.Reach(sk, pose, true, At(1.02f, 0.2f, 0.12f), new Vector3(1f, 0.1f, -0.45f), 0f);
                Manners.Reach(sk, pose, false, At(-1.02f, 0.2f, 0.12f), new Vector3(-1f, 0.1f, -0.45f), 0f);
                break;
        }
    }

    /// <summary>
    /// The body's weight over its feet: on one foot with the hip out over it and the shoulders level against it, or low
    /// between both feet with the left ahead on a trainer's guard. The feet are planted: the legs are solved to them.
    /// </summary>
    private static void Weight(CharacterRig rig, CharacterPose p, SkeletonPose pose)
    {
        var sk = rig.Skeleton;
        var feet = GrownAnimation.RestFeet(sk);
        float leg = feet.AnkleL.Y > 0f ? sk[HumanBones.ThighL].Joint.Y - feet.AnkleL.Y : 0.25f;
        float side = Manners.SideOf(rig.Style), sway = MathF.Sin(p.Time * 0.55f);
        if (Manners.OnGuard(rig.Style, p.Ready))
        {
            feet.AnkleL += new Vector3(0.11f, 0f, 0.2f) * leg;
            feet.AnkleR -= new Vector3(0.11f, 0f, 0.14f) * leg;
            pose.Offset[HumanBones.Root] += new Vector3(0f, -0.09f + 0.012f * MathF.Sin(p.Time * Tau / 1.7f), 0.03f) * leg;
            pose.Turn(HumanBones.Hips, 0.04f, -0.2f);
            pose.Scale[HumanBones.Skirt] = new Vector3(1.06f, 1f, 1.34f);          // over the knee that is ahead
            pose.Turn(HumanBones.Spine, 0.09f, -0.08f);
            pose.Turn(HumanBones.Head, -0.08f, 0.24f);
        }
        else
        {
            bool prim = Manners.Of(rig.Style) is Manner.Folded or Manner.Behind;
            float apart = prim ? 0.02f : 0.075f, lean = prim ? 0.35f : 1f;
            var ease = new Vector3(apart, 0f, prim ? 0f : 0.06f) * leg;
            feet.AnkleL += side > 0f ? new Vector3(apart * 0.4f * leg, 0f, 0f) : ease;
            feet.AnkleR += side > 0f ? ease with { X = -ease.X } : new Vector3(-apart * 0.4f * leg, 0f, 0f);
            pose.Offset[HumanBones.Root] += new Vector3(side * lean * (0.05f + 0.008f * sway) * leg, 0f, 0f);
            pose.Turn(HumanBones.Hips, 0f, 0.05f * side * lean, 0.045f * side * lean);
            pose.Turn(HumanBones.Spine, 0f, -0.03f * side * lean, -0.075f * side * lean);
            pose.Turn(HumanBones.Head, 0f, 0f, 0.035f * side * lean);
        }
        GrownAnimation.SolveLegs(sk, pose, feet);
        // The toes turned a little out
        pose.Turn(HumanBones.FootL, 0f, 0.16f);
        pose.Turn(HumanBones.FootR, 0f, -0.16f);
    }

    /// <summary>
    /// The walk and the run, one cycle (two steps) per unit of <paramref name="cycle"/>, the left foot furthest ahead at a
    /// quarter. Each foot lands on its heel, goes back flat under the body, rolls off its ball and swings through with the
    /// knee up; the body rises over the standing leg and sinks between steps (a run leaves the ground there instead), the
    /// hips turn after the leg ahead and the shoulders against them, and the arms, hair, bag and skirt follow a beat behind.
    /// </summary>
    private static void Gait(Skeleton sk, float cycle, bool running, SkeletonPose pose)
    {
        float th = cycle * Tau, s = MathF.Sin(th), c = MathF.Cos(th), bounce = MathF.Sin(2f * th - 1.1f), run = running ? 1f : 0f;
        // What lags the legs: the forearms and the hands by a tenth of the cycle
        float late = MathF.Sin(th - 0.65f);
        var feet = GrownAnimation.RestFeet(sk);
        float leg = sk[HumanBones.ThighL].Joint.Y - feet.AnkleL.Y;
        float phase = cycle - 0.25f;
        (feet.AnkleL, feet.PitchL) = Step(feet.AnkleL, phase - MathF.Floor(phase), running, leg);
        (feet.AnkleR, feet.PitchR) = Step(feet.AnkleR, phase + 0.5f - MathF.Floor(phase + 0.5f), running, leg);

        float up = running ? 0.10f * MathF.Cos(2f * th) - 0.045f : -0.035f - 0.035f * MathF.Cos(2f * th + MathF.PI);
        pose.Offset[HumanBones.Root] += new Vector3((running ? 0.02f : 0.05f) * c, up, 0f) * leg;
        pose.Turn(HumanBones.Hips, 0.03f + 0.09f * run, -(0.13f + 0.05f * run) * s, 0.045f * c);
        pose.Turn(HumanBones.Spine, 0.03f + 0.17f * run, (0.24f + 0.1f * run) * s, -0.05f * c);
        pose.Turn(HumanBones.Head, -0.1f - 0.2f * run + 0.035f * MathF.Cos(2f * th - 0.5f), -(0.1f + 0.04f * run) * s, 0.012f * c);
        GrownAnimation.SolveLegs(sk, pose, feet);

        float swing = 0.44f + 0.4f * run, elbow = 0.3f + 1.05f * run;
        // (each forearm folds about the elbow's own hinge, and the hand turns in only as the arm comes forward: GrownAnimation.SwingArm)
        float close = 0.24f - 0.06f * run, inward = 0.2f + 0.25f * run, aheadL = 0.5f - 0.5f * late, aheadR = 0.5f + 0.5f * late;
        GrownAnimation.SwingArm(sk, pose, true, swing * s, close, elbow + (0.32f - 0.05f * run) * aheadL, inward * aheadL, 0.16f * late);
        GrownAnimation.SwingArm(sk, pose, false, -swing * s, close, elbow + (0.32f - 0.05f * run) * aheadR, inward * aheadR, -0.16f * late);

        pose.Turn(HumanBones.Hair, 0.05f + 0.11f * run + (0.07f + 0.03f * run) * bounce, 0f, 0.05f * late);
        pose.Turn(HumanBones.Bag, (0.06f + 0.06f * run) * bounce + 0.04f * run, 0f, 0.03f * late);
        Up(pose, HumanBones.Bag, (0.004f + 0.006f * run) * bounce);
        pose.Turn(HumanBones.Skirt, 0.03f + 0.05f * run, 0.06f * late, (0.06f + 0.02f * run) * MathF.Sin(th - 0.7f));
        // A skirt or a coat's foot opens fore and aft with the stride, so the leg ahead stays under it
        float open = MathF.Abs(s);
        pose.Scale[HumanBones.Skirt] = new Vector3(1f + 0.05f * open, 1f, 1f + (0.3f + 0.25f * run) * MathF.Max(open, 0.6f * run));
    }

    /// <summary>Where a foot is in its own cycle, from its heel's landing: its ankle, and its pitch (the heel up is above nought).</summary>
    private static (Vector3 Ankle, float Pitch) Step(Vector3 rest, float phase, bool running, float leg)
    {
        float down = running ? 0.4f : 0.56f, half = (running ? 0.5f : 0.42f) * leg, off = running ? 0.95f : 0.6f, land = running ? -0.12f : -0.3f;
        float toes = 0.24f * leg;                    // from the ankle to the ball the heel lifts about
        float z, y, pitch;
        if (phase < down)
        {
            float u = phase / down;
            z = half * (1f - 2f * u);
            float roll = Smooth(0.55f, 1f, u);
            pitch = land * (1f - Smooth(0f, 0.22f, u)) + off * roll;
            y = toes * MathF.Sin(off * roll);
        }
        else
        {
            float v = (phase - down) / (1f - down), over = Smooth(0f, 1f, v);
            z = half * (2f * over - 1f);
            pitch = off + (land - off) * Smooth(0f, 0.85f, v);
            y = toes * MathF.Sin(off) * (1f - over) + (running ? 0.42f : 0.17f) * leg * MathF.Sin(v * MathF.PI);
        }
        return (rest + new Vector3(-MathF.Sign(rest.X) * 0.05f * leg, y, z), pitch);
    }

    /// <summary>Jumping down a ledge: knees tucked, arms up for balance, hair lifting.</summary>
    private static void Hop(float progress, SkeletonPose pose)
    {
        float h = MathF.Sin(Math.Clamp(progress, 0f, 1f) * MathF.PI);
        pose.Turn(HumanBones.ThighL, -0.7f * h);
        pose.Turn(HumanBones.ThighR, -0.55f * h);
        pose.Turn(HumanBones.ShinL, 1.2f * h);
        pose.Turn(HumanBones.ShinR, 1.0f * h);
        pose.Turn(HumanBones.UpperArmL, -0.5f * h, 0f, 0.9f * h);
        pose.Turn(HumanBones.UpperArmR, -0.5f * h, 0f, -0.9f * h);
        pose.Turn(HumanBones.ForeArmL, -0.4f * h);
        pose.Turn(HumanBones.ForeArmR, -0.4f * h);
        pose.Turn(HumanBones.Spine, 0.12f * h);
        pose.Turn(HumanBones.Head, -0.15f * h);
        pose.Turn(HumanBones.Hair, -0.3f * h);
        Up(pose, HumanBones.Bag, -0.015f * h);
        pose.Turn(HumanBones.Skirt, -0.12f * h);
    }

    private static void EmoteClip(Emote emote, float t, SkeletonPose pose)
    {
        switch (emote)
        {
            case Emote.Bow or Emote.Shrug or Emote.Point or Emote.Laugh:
                CueClip(emote, t, pose);
                break;
            case Emote.Wave:
            {
                // The right hand up beside the head (out to the side, the forearm raised, so the big head
                // doesn't hide it), waving from the elbow
                float wave = MathF.Sin(t * Tau * 2.2f);
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.UpperArmR, -0.2f, 0f, -1.55f);
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.ForeArmR, -0.15f, 0f, -1.25f + 0.4f * wave);
                pose.Turn(HumanBones.Head, 0f, -0.06f, 0.08f);
                pose.Turn(HumanBones.Hair, 0f, 0f, -0.04f * wave);
                break;
            }
            case Emote.Surprised:
            {
                // A start: a little jump back, arms flung out, the head up
                float jump = MathF.Sin(Math.Clamp(t / 0.3f, 0f, 1f) * MathF.PI);
                Up(pose, HumanBones.Root, 0.05f * jump);
                pose.Offset[HumanBones.Root] += new Vector3(0, 0, -0.03f * Smooth(0f, 0.3f, t));
                pose.Turn(HumanBones.UpperArmL, -0.3f, 0f, 1.0f);
                pose.Turn(HumanBones.UpperArmR, -0.3f, 0f, -1.0f);
                pose.Turn(HumanBones.ForeArmL, -0.7f);
                pose.Turn(HumanBones.ForeArmR, -0.7f);
                pose.Turn(HumanBones.Spine, -0.12f);
                pose.Turn(HumanBones.Head, -0.2f);
                pose.Turn(HumanBones.Hair, -0.3f * jump);
                pose.Turn(HumanBones.ShinL, 0.3f * jump);
                pose.Turn(HumanBones.ShinR, 0.3f * jump);
                break;
            }
            case Emote.Nod:
                pose.Turn(HumanBones.Head, 0.28f * MathF.Max(0f, MathF.Sin(t * Tau * 2f)));
                pose.Turn(HumanBones.Hair, 0.1f * MathF.Max(0f, MathF.Sin(t * Tau * 2f - 0.8f)));
                break;
            case Emote.Throw:
            {
                // Overarm: the right arm swings back and up, comes over the top as the body turns into the throw,
                // lets go at ThrowRelease and follows through low across the body
                float back = Smooth(0f, 0.18f, t) * (1f - Smooth(0.18f, ThrowRelease, t));
                float over = Smooth(0.16f, ThrowRelease, t) * (1f - Smooth(ThrowRelease + 0.05f, 0.62f, t));
                float through = Smooth(ThrowRelease, 0.45f, t);
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.UpperArmR, 1.25f * back - 2.5f * over - 0.9f * through * (1f - over), 0f, -0.55f * back - 0.25f * over);
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.ForeArmR, -1.3f * back - 0.25f * over - 0.3f * through);
                pose.Turn(HumanBones.UpperArmL, -0.5f * back + 0.3f * through, 0f, 0.35f * back);
                pose.Turn(HumanBones.Spine, -0.12f * back + 0.22f * over + 0.12f * through, -0.4f * back + 0.3f * over);
                pose.Turn(HumanBones.Head, 0.08f * back - 0.1f * over, 0.25f * back - 0.15f * over);
                pose.Turn(HumanBones.ThighR, 0.25f * back - 0.15f * through);
                pose.Turn(HumanBones.ThighL, -0.3f * over);
                pose.Turn(HumanBones.Hair, 0.2f * back - 0.25f * over);
                break;
            }
            case Emote.Cheer:
            {
                // Both arms up, bouncing on the spot
                float bounce = MathF.Abs(MathF.Sin(t * Tau * 1.6f));
                Up(pose, HumanBones.Root, 0.03f * bounce);
                // A "\o/": upper arms out, forearms up, hands either side of the head
                pose.Rotation[HumanBones.UpperArmL] = Quaternion.Identity;
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.UpperArmL, -0.15f, 0f, 1.75f);
                pose.Turn(HumanBones.UpperArmR, -0.15f, 0f, -1.75f);
                pose.Rotation[HumanBones.ForeArmL] = Quaternion.Identity;
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Identity;
                pose.Turn(HumanBones.ForeArmL, -0.1f, 0f, 0.95f);
                pose.Turn(HumanBones.ForeArmR, -0.1f, 0f, -0.95f);
                pose.Turn(HumanBones.Head, -0.18f);
                pose.Turn(HumanBones.Hair, -0.12f * bounce);
                pose.Turn(HumanBones.ShinL, 0.25f * (1f - bounce));
                pose.Turn(HumanBones.ShinR, 0.25f * (1f - bounce));
                break;
            }
        }
    }

    /// <summary>The emotes of plan 11 · C11, which a script plays on cue (<c>act</c>): a bow, a shrug, a point and a laugh.</summary>
    private static void CueClip(Emote emote, float t, SkeletonPose pose)
    {
        float d = Duration(emote);
        switch (emote)
        {
            case Emote.Bow:
            {
                // Bent forward from the waist and held a moment, the head down, the arms hanging straight from the
                // shoulders, then up again
                float bend = Smooth(0.05f, 0.4f, t) * (1f - Smooth(d - 0.45f, d - 0.1f, t));
                pose.Turn(HumanBones.Hips, 0.12f * bend);
                pose.Turn(HumanBones.Spine, 0.42f * bend);
                pose.Turn(HumanBones.Head, 0.3f * bend);
                pose.Turn(HumanBones.UpperArmL, -0.4f * bend, 0f, -0.06f * bend);
                pose.Turn(HumanBones.UpperArmR, -0.4f * bend, 0f, 0.06f * bend);
                pose.Turn(HumanBones.ForeArmL, 0.12f * bend);
                pose.Turn(HumanBones.ForeArmR, 0.12f * bend);
                pose.Turn(HumanBones.Hair, 0.2f * bend);
                pose.Turn(HumanBones.Bag, -0.15f * bend);
                pose.Turn(HumanBones.Skirt, -0.08f * bend);
                break;
            }
            case Emote.Shrug:
            {
                // Both shoulders up, the forearms out to the sides with the hands open, the head tilted
                float up = Smooth(0.1f, 0.35f, t) * (1f - Smooth(d - 0.4f, d - 0.12f, t));
                Up(pose, HumanBones.UpperArmL, 0.035f * up);
                Up(pose, HumanBones.UpperArmR, 0.035f * up);
                pose.Turn(HumanBones.UpperArmL, -0.15f * up, 0f, 0.2f * up);
                pose.Turn(HumanBones.UpperArmR, -0.15f * up, 0f, -0.2f * up);
                pose.Turn(HumanBones.ForeArmL, -0.9f * up, 0f, 0.55f * up);
                pose.Turn(HumanBones.ForeArmR, -0.9f * up, 0f, -0.55f * up);
                pose.Turn(HumanBones.HandL, 0f, 0f, 0.3f * up);
                pose.Turn(HumanBones.HandR, 0f, 0f, -0.3f * up);
                pose.Turn(HumanBones.Head, 0.04f * up, 0f, 0.16f * up);
                Up(pose, HumanBones.Spine, 0.006f * up);
                break;
            }
            case Emote.Point:
            {
                // The right arm straight out ahead at the shoulder's height, the head and the body turned a little
                // after it
                float out_ = Smooth(0.05f, 0.3f, t) * (1f - Smooth(d - 0.35f, d - 0.08f, t));
                pose.Rotation[HumanBones.UpperArmR] = Quaternion.Slerp(pose.Rotation[HumanBones.UpperArmR], Quaternion.Identity, out_);
                pose.Turn(HumanBones.UpperArmR, -1.5f * out_, 0f, 0.42f * out_);
                pose.Rotation[HumanBones.ForeArmR] = Quaternion.Slerp(pose.Rotation[HumanBones.ForeArmR], Quaternion.Identity, out_);
                pose.Rotation[HumanBones.HandR] = Quaternion.Slerp(pose.Rotation[HumanBones.HandR], Quaternion.Identity, out_);
                pose.Turn(HumanBones.Spine, 0f, -0.12f * out_);
                pose.Turn(HumanBones.Head, 0.04f * out_, -0.14f * out_);
                pose.Turn(HumanBones.Hair, 0f, 0f, 0.04f * out_);
                break;
            }
            case Emote.Laugh:
            {
                // The head tipped back, the shoulders shaking with it, the hands at the belly
                float back = Smooth(0.05f, 0.3f, t) * (1f - Smooth(d - 0.35f, d - 0.08f, t));
                float shake = MathF.Abs(MathF.Sin(t * Tau * 3.5f)) * back;
                pose.Turn(HumanBones.Head, -0.42f * back + 0.06f * shake);
                pose.Turn(HumanBones.Spine, -0.14f * back);
                Up(pose, HumanBones.Spine, 0.008f * shake);
                pose.Turn(HumanBones.UpperArmL, -0.3f * back, 0f, 0.05f * back);
                pose.Turn(HumanBones.UpperArmR, -0.3f * back, 0f, -0.05f * back);
                pose.Turn(HumanBones.ForeArmL, -0.75f * back, 0f, -0.25f * back);
                pose.Turn(HumanBones.ForeArmR, -0.75f * back, 0f, 0.25f * back);
                pose.Turn(HumanBones.Hair, -0.15f * back + 0.08f * shake);
                break;
            }
        }
    }

    /// <summary>The Rift floats, its heart pulses and its rings turn.</summary>
    private static void Rift(CharacterPose p, SkeletonPose pose)
    {
        float t = p.Time;
        pose.Offset[0] = new Vector3(0, 0.08f * MathF.Sin(t * 1.7f), 0);
        if (pose.Count < 4) return;
        float pulse = 1f + 0.06f * MathF.Sin(t * 3.1f);
        pose.Scale[1] = new Vector3(pulse);
        pose.Rotation[2] = Quaternion.CreateFromAxisAngle(Vector3.UnitY, t * 1.9f);
        pose.Rotation[3] = Quaternion.CreateFromAxisAngle(Vector3.UnitY, -t * 1.3f);
    }
}
