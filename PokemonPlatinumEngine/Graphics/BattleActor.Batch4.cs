using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the fourth batch adds to a body's act (plan 50 · IP8): two poses more.</summary>
internal sealed partial class BattleActor
{
    /// <summary>The poses of the fourth batch, over 1.2 seconds as the others are.</summary>
    private static void PosesOfTheFourth(LandPose pose, ActorSize me, Vector3 home, float t, ref ActorBody body)
    {
        switch (pose)
        {
            case LandPose.Rise:
            {
                // Lifted off the ground, held there on nothing, and let down
                float up = Smooth(0.08f, 0.45f, t) * (1f - Smooth(0.72f, 1.12f, t));
                body.Crouch = 0.5f * Smooth(0f, 0.1f, t) * (1f - Smooth(0.12f, 0.25f, t));
                body.Feet = home + Vector3.UnitY * (up * (0.25f + 0.45f * MathF.Min(2f, me.Tall)) + 0.03f * up * MathF.Sin(t * 11f));
                body.Airborne = up > 0.03f;
                body.Leap = 0.45f * up;
                body.Landing = Math.Clamp((t - 1.02f) / 0.18f, 0f, 1f);
                break;
            }
            case LandPose.Plant:
            {
                // One short hop, and down with its whole weight, where it stands and doesn't stir
                float hop = Math.Clamp((t - 0.08f) / 0.22f, 0f, 1f), set = Smooth(0.3f, 0.36f, t) * (1f - Smooth(0.85f, 1.15f, t));
                body.Feet = home + Vector3.UnitY * (Hump(hop) * 0.16f * MathF.Min(2.5f, me.Tall));
                body.Airborne = hop is > 0f and < 1f;
                body.Crouch = 0.65f * set;
                body.Brace = 0.6f * set;
                body.Squash = 0.14f * Smooth(0.29f, 0.33f, t) * (1f - Smooth(0.36f, 0.6f, t));
                break;
            }
        }
    }
}
