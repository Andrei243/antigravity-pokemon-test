using System;
using System.Collections.Generic;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The blow by limb of a body that really goes to its foe (plan 50 · IP5; style guide, "Clips", "The blow by limb"): a
/// bite, a fist, a foot, claws, a wing, a horn, a head, both arms, a hold, or the whole body, each wound up before a half
/// of its clip and landing at it. Layered by role over whatever else the body does, so it serves every species of a body
/// plan, built here or read from a file. A body that has no such limb strikes with what it has (<see cref="LimbOf"/>).
/// Nothing at nought and at its end.
/// </summary>
internal static partial class PokemonAnimation
{
    /// <summary>What a body really strikes with: a fist is a forefoot on four feet and a wing on a bird, and whoever has nothing of the kind throws itself.</summary>
    internal static LandBlow LimbOf(LandBlow asked, IReadOnlyList<PokeBoneInfo> bones, BodyPlan plan)
    {
        bool arms = false, legs = false, wings = false;
        foreach (var b in bones)
        {
            arms |= b.Role == PokeRole.Arm;
            legs |= b.Role == PokeRole.Leg;
            wings |= b.Role == PokeRole.Wing;
        }
        bool hands = arms || plan == BodyPlan.Quadruped && legs;
        return asked switch
        {
            LandBlow.Punch or LandBlow.Claw or LandBlow.Slam when !hands => wings ? LandBlow.Wing : asked == LandBlow.Slam ? LandBlow.Butt : LandBlow.Ram,
            LandBlow.Hold when !hands && plan is not (BodyPlan.Serpent or BodyPlan.Fish) => wings ? LandBlow.Wing : LandBlow.Ram,
            LandBlow.Kick when !legs => LandBlow.Ram,
            LandBlow.Wing when !wings => hands ? LandBlow.Claw : LandBlow.Ram,
            _ => asked
        };
    }

    /// <summary>A pose's blow, laid over what the bones have already.</summary>
    private static void BlowClip(IReadOnlyList<PokeBoneInfo> bones, BodyPlan plan, float height, in PokePose p, SkeletonPose pose, float up)
    {
        if (p.Blow is <= 0f or >= 1f) return;
        var limb = LimbOf(p.BlowBy, bones, plan);
        bool four = plan == BodyPlan.Quadruped;
        // Wound up, struck, and held at the foe a moment before it is let go
        float w = Bump(p.Blow, 0f, 0.27f, 0.47f) * up, s = Bump(p.Blow, 0.34f, 0.52f, 1f) * up, side = p.BlowSide >= 0f ? 1f : -1f, h = height;
        for (int b = 0; b < bones.Count; b++)
        {
            var info = bones[b];
            // (the limb whose turn it is, the other of the pair balancing it)
            bool its = info.Side == 0f || info.Side * side > 0f;
            switch (info.Role)
            {
                case PokeRole.Body:
                    var (lean, twist) = limb switch
                    {
                        LandBlow.Bite => (-0.16f * w + 0.3f * s, 0f),
                        LandBlow.Butt => (-0.22f * w + 0.42f * s, 0f),
                        LandBlow.Horn => (0.32f * w - 0.12f * s, 0f),
                        LandBlow.Punch => (0.02f * w + 0.24f * s, side * (0.4f * w - 0.5f * s)),
                        LandBlow.Claw => ((four ? -0.3f : -0.1f) * w + 0.26f * s, side * (0.3f * w - 0.4f * s)),
                        LandBlow.Kick => (0.12f * w - (four ? 0.38f : 0.3f) * s, side * (0.15f * w - 0.3f * s)),
                        LandBlow.Slam => ((four ? -0.45f : -0.3f) * w + 0.4f * s, 0f),
                        LandBlow.Wing => (-0.25f * w + 0.28f * s, 0f),
                        LandBlow.Hold => (0.05f * w + 0.26f * s, 0f),
                        LandBlow.Tail => (0.12f * (w + s), 0f),
                        _ => (-0.12f * w + 0.36f * s, side * 0.22f * s)
                    };
                    pose.Turn(b, lean, twist, 0f);
                    pose.Offset[b].Z += (limb is LandBlow.Ram or LandBlow.Butt or LandBlow.Bite ? 0.1f : 0.05f) * h * s - 0.03f * h * w;
                    break;
                case PokeRole.Head:
                    pose.Turn(b, limb switch
                    {
                        LandBlow.Bite => -0.5f * w + 0.34f * s,
                        LandBlow.Butt => -0.55f * w + 0.7f * s,
                        LandBlow.Horn => 0.6f * w - 0.55f * s,
                        LandBlow.Kick => 0.2f * s,
                        LandBlow.Ram => -0.1f * w + 0.22f * s,
                        _ => -0.12f * s
                    });
                    break;
                case PokeRole.Jaw:
                    // Open all the way there, and shut as it lands
                    pose.Turn(b, limb == LandBlow.Bite ? 0.95f * Bump(p.Blow, 0.02f, 0.4f, 0.5f) * up : 0.2f * s);
                    break;
                case PokeRole.Arm:
                    pose.Turn(b, limb switch
                    {
                        LandBlow.Punch => its ? 1.0f * w - 1.75f * s : -0.45f * w + 0.55f * s,
                        LandBlow.Claw => its ? -2.3f * w - 0.75f * s : 0.3f * s,
                        LandBlow.Slam => -2.5f * w - 0.7f * s,
                        LandBlow.Hold => -0.6f * w - 1.4f * s,
                        LandBlow.Kick => 0.35f * s,
                        LandBlow.Ram or LandBlow.Butt => 0.55f * s,
                        LandBlow.Horn or LandBlow.Bite => 0.4f * w + 0.2f * s,
                        _ => 0.2f * s
                    }, 0f, limb switch
                    {
                        LandBlow.Claw => its ? info.Side * (0.5f * w - 0.5f * s) : info.Side * 0.3f * s,
                        LandBlow.Hold => info.Side * (0.8f * w - 0.35f * s),
                        LandBlow.Kick => info.Side * 0.6f * s,
                        LandBlow.Tail => info.Side * 0.5f * (w + s),
                        _ => 0f
                    });
                    break;
                case PokeRole.Leg:
                    if (four && info.Front)
                        pose.Turn(b, limb switch
                        {
                            LandBlow.Punch => its ? -0.4f * w - 1.05f * s : 0f,
                            LandBlow.Claw => its ? -1.45f * w - 0.55f * s : -0.2f * w,
                            LandBlow.Kick => -0.7f * w - 1.1f * s,
                            LandBlow.Slam or LandBlow.Hold => -1.2f * w - 0.6f * s,
                            _ => 0.3f * s
                        });
                    else if (four) pose.Turn(b, limb is LandBlow.Kick or LandBlow.Slam or LandBlow.Claw ? 0.3f * w + 0.2f * s : 0.35f * s);
                    else
                        pose.Turn(b, limb switch
                        {
                            LandBlow.Kick => its ? 0.7f * w - 1.5f * s : 0.15f * s,
                            LandBlow.Tail => info.Side * 0.2f * (w + s),
                            _ => info.Side * side * (0.2f * w + 0.4f * s)
                        });
                    break;
                case PokeRole.Wing:
                    pose.Turn(b, 0f, limb == LandBlow.Wing ? -info.Side * 0.7f * s : 0f, info.Side * (limb == LandBlow.Wing ? 1.25f * w - 0.95f * s : 0.5f * w + 0.25f * s));
                    break;
                case PokeRole.Tail:
                    pose.Turn(b, limb == LandBlow.Tail ? 0.2f * (w + s) : 0.25f * w - 0.3f * s, limb == LandBlow.Tail ? -side * 0.35f * (w + s) : 0f);
                    break;
                case PokeRole.Ear:
                    pose.Turn(b, -0.35f * s);
                    break;
                case PokeRole.Segment:
                    // A serpent strikes with its whole front, and closes round what it holds
                    pose.Turn(b, -0.07f * w + 0.06f * s, limb == LandBlow.Hold ? 0.24f * s * side : limb == LandBlow.Tail ? 0.1f * (w + s) * side : 0f);
                    break;
            }
        }
    }
}
