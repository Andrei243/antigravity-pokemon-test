using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the second batch adds to a body's act (plan 50 · IP6): turning like a drill or a top on its way, and four poses more.</summary>
internal sealed partial class BattleActor
{
    /// <summary>
    /// A body that turns as it goes to its foe, about its own length or upright: from its first step, quicker and quicker, on
    /// through the blow, and come to rest facing it, whole turns made.
    /// </summary>
    private static void TurnsOnTheWay(BodyAct act, ActorSize me, float time, ref ActorBody body)
    {
        if (act.Stage is not { } stage || act.Way is not (ActWay.Strike or ActWay.Leap) || stage.Drills == 0 && stage.Spins == 0) return;
        float from = act.Start + MoveStaging.Gather * 0.6f, to = act.LastBlow + TurnsOn, u = Math.Clamp((time - from) / (to - from), 0f, 1f);
        // (at its quickest over the last of the way and through the blow)
        float turned = u * u * (3f - 2f * u);
        if (stage.Drills > 0)
        {
            // What is long lies along its way already; who stands upright flies at its foe head first
            float air = Smooth(0f, 0.25f, u) * (1f - Smooth(0.78f, 1f, u));
            if (me.Plan is BodyPlan.Quadruped or BodyPlan.Serpent or BodyPlan.Fish) body.Roll += MathF.Tau * stage.Drills * turned;
            else
            {
                body.Twist = MathF.Tau * stage.Drills * turned;
                body.Pitch += 1.3f * air;
                // (its head goes before its feet, and must not come out behind its foe)
                body.Feet -= Toward(act.Side) * (0.17f * me.Tall * air);
            }
            body.Feet += Vector3.UnitY * ((body.Twist != 0f ? 0.1f : 0.3f) * me.Tall * air);
            body.Airborne |= air > 0.05f;
            body.Moving *= 1f - air;
        }
        body.Spin += MathF.Tau * stage.Spins * turned;
    }

    /// <summary>How long a turning body goes on turning in its foe, seconds.</summary>
    public const float TurnsOn = 0.3f;

    /// <summary>The poses of the second batch, over 1.2 seconds as the first's are.</summary>
    private static void MorePoses(LandPose pose, ActorSize me, Vector3 home, Vector3 toward, float t, ref ActorBody body)
    {
        float held = Smooth(0.05f, 0.33f, t) * (1f - Smooth(0.75f, 1.15f, t));
        switch (pose)
        {
            case LandPose.Melt:
                // Run down into itself, and up again
                body.Crouch = held;
                body.Squash = held * (0.58f + 0.05f * MathF.Sin(t * 19f));
                break;
            case LandPose.Croon:
            {
                float swing = MathF.Sin(Math.Clamp(t / 1.15f, 0f, 1f) * MathF.Tau * 2f), out_ = Smooth(0f, 0.15f, t) * (1f - Smooth(1f, 1.15f, t));
                body.Roll = 0.2f * swing * out_;
                body.Yaw = 0.16f * swing * out_;
                body.Feet = home + new Vector3(-toward.Z, 0f, toward.X) * (0.07f * me.Tall * swing * out_);
                body.Brace = 0.3f * out_;
                break;
            }
            case LandPose.Twirl:
            {
                float u = Smooth(0.08f, 0.85f, t);
                body.Spin = MathF.Tau * u;
                body.Feet = home + Vector3.UnitY * (0.2f * MathF.Min(2f, me.Tall) * Hump(Math.Clamp((t - 0.12f) / 0.6f, 0f, 1f)));
                body.Airborne = t is > 0.14f and < 0.7f;
                body.Landing = Math.Clamp((t - 0.72f) / 0.35f, 0f, 1f);
                break;
            }
            case LandPose.Flare:
            {
                // Shaking low as it gathers, then thrown open
                float low = Smooth(0f, 0.2f, t) * (1f - Smooth(0.3f, 0.42f, t)), open = Smooth(0.32f, 0.45f, t) * (1f - Smooth(0.8f, 1.15f, t));
                body.Crouch = low;
                body.Squash = 0.12f * low - 0.08f * open;
                body.Brace = open;
                body.Pitch = -0.12f * open;
                body.Feet = home + new Vector3(-toward.Z, 0f, toward.X) * (0.025f * me.Tall * low * MathF.Sin(t * 70f));
                break;
            }
            default:
                PosesOfTheFourth(pose, me, home, t, ref body);
                break;
        }
    }
}
