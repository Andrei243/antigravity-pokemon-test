using System;
using System.Collections.Generic;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The clips of a body that really moves (plan 50 · IP4; style guide, "Clips", "Bodies on the land"): a run, a crouch, a
/// leap, a landing, a body braced against its own fire, one that digs, one that throws and one knocked back that catches
/// itself. Layered over the idle and the walk by role, as every clip here is, so each serves every species of a body plan;
/// a model built from a file has them on its own bones by their names (<see cref="ImportedModels.RolesOf"/>). Every one is
/// nothing at nought and at its end, so a pose without them is what it was, to the bit.
/// </summary>
internal static partial class PokemonAnimation
{
    /// <summary>The land's clips by name, for a tool's boards and the tests. Not in <see cref="Clips"/>, which the gallery and the harness's boards list.</summary>
    internal static readonly string[] LandClipNames = { "run", "crouch", "leap", "land", "brace", "dig", "heave", "reel" };

    /// <summary>The pose for one moment of a clip of <see cref="LandClipNames"/>, as <see cref="ClipPose"/> gives the others: a stride a second for the run, held at full for the crouch, the brace and the dig, 0 to 1 for the rest.</summary>
    internal static PokePose LandClipPose(string clip, float t)
    {
        var pose = new PokePose { Time = 0.4f };
        switch (clip)
        {
            case "run": pose.Time = t; pose.Walk = t - MathF.Floor(t); pose.Moving = pose.Run = 1f; break;
            case "crouch": pose.Crouch = 1f; break;
            case "leap": pose.Leap = t; break;
            case "land": pose.Landing = t; break;
            case "brace": pose.Time = t; pose.Brace = 1f; break;
            case "dig": pose.Time = t; pose.Digging = 1f; break;
            case "heave": pose.Heave = t; break;
            case "reel": pose.Reel = t; break;
        }
        return pose;
    }

    /// <summary>The pose of a moment of a blow (0 to 1, landing at a half), for a tool's boards and the tests.</summary>
    internal static PokePose BlowPose(LandBlow by, float t, float side = 1f) => new() { Time = 0.4f, Blow = t, BlowBy = by, BlowSide = side };

    /// <summary>Whether a pose has anything of the land's clips.</summary>
    internal static bool OnTheMove(in PokePose p) =>
        p.Run > 0f || p.Crouch > 0f || p.Leap > 0f || p.Landing > 0f || p.Brace > 0f || p.Digging > 0f || p.Heave > 0f || p.Reel > 0f || p.Blow > 0f;

    /// <summary>Everything of the land's clips a pose has, laid over what the bones have already.</summary>
    internal static void LandClips(IReadOnlyList<PokeBoneInfo> bones, BodyPlan plan, bool hovers, float height, in PokePose p, SkeletonPose pose)
    {
        if (!OnTheMove(p)) return;
        float up = 1f - (p.Faint > 0f ? Smooth(0f, 0.5f, p.Faint) : 0f);
        if (up <= 0f) return;
        BlowClip(bones, plan, height, p, pose, up);
        // The air is a flier's; a fish on land goes by its tail; a floater glides
        bool flies = plan == BodyPlan.Bird, floats = !flies && (hovers || plan == BodyPlan.Floating), waves = plan is BodyPlan.Serpent or BodyPlan.Fish, four = plan == BodyPlan.Quadruped;
        float h = height;
        float run = Math.Clamp(p.Run, 0f, 1f) * up, a = Frac(p.Walk) * MathF.Tau;
        float crouch = Math.Clamp(p.Crouch, 0f, 1f) * up, brace = Math.Clamp(p.Brace, 0f, 1f) * up, digs = Math.Clamp(p.Digging, 0f, 1f) * up;
        // A leap: stretched off the ground, gathered at the top, reaching down at the end
        float off = Bump(p.Leap, 0f, 0.18f, 0.5f) * up, tuck = Bump(p.Leap, 0.25f, 0.52f, 0.8f) * up, reach = Bump(p.Leap, 0.55f, 0.85f, 1f) * up;
        float land = Bump(p.Landing, 0f, 0.22f, 1f) * up;
        float draw = Bump(p.Heave, 0f, 0.34f, 0.56f) * up, let = Bump(p.Heave, 0.42f, 0.58f, 1f) * up;
        float thrown = Bump(p.Reel, 0f, 0.14f, 0.55f) * up, caught = Bump(p.Reel, 0.35f, 0.6f, 1f) * up;
        float shake = MathF.Sin(p.Time * 47f) * 0.025f * brace, paddle = p.Time * 24f;
        for (int b = 0; b < bones.Count; b++)
        {
            var info = bones[b];
            float side = info.Side, ph = info.Phase;
            switch (info.Role)
            {
                case PokeRole.Root:
                {
                    // Both feet off the ground twice a stride, a gallop once
                    float bounce = flies ? 0.1f + 0.03f * MathF.Sin(2f * a) : floats || waves ? 0f : four ? 0.06f * MathF.Max(0f, MathF.Sin(a + 0.6f)) : 0.045f * MathF.Abs(MathF.Sin(a));
                    pose.Offset[b].Y += bounce * h * run;
                    if (floats || flies) pose.Turn(b, 0.26f * run);
                    break;
                }
                case PokeRole.Body:
                {
                    float lean = four ? 0.12f * MathF.Sin(a + 0.6f) : floats || flies ? 0.06f : waves ? 0f : 0.24f;
                    float sway = waves ? 0.16f * MathF.Sin(a) : 0f;
                    pose.Turn(b, lean * run + 0.12f * crouch - 0.24f * off + 0.22f * reach + 0.12f * land + (four ? 0.06f : 0.14f) * brace + 0.3f * digs
                        - (four ? 0.34f : 0.26f) * draw + (four ? 0.16f : 0.3f) * let - 0.3f * thrown + 0.14f * caught, sway * run + shake, 0f);
                    pose.Offset[b].Y -= (0.07f * crouch + 0.06f * land + 0.03f * brace + 0.05f * digs + 0.04f * caught) * h;
                    pose.Scale[b] *= new Vector3(1f + 0.05f * (crouch + land) - 0.04f * off, 1f - 0.1f * crouch - 0.15f * land + 0.09f * off - 0.06f * tuck, 1f + 0.05f * (crouch + land) - 0.02f * off);
                    break;
                }
                case PokeRole.Head:
                    // It looks where it is going, whatever the body does under it
                    pose.Turn(b, (four ? -0.1f * MathF.Sin(a + 0.6f) : -0.16f) * run - 0.1f * crouch + 0.1f * off - 0.18f * reach - 0.1f * land - 0.06f * brace + 0.42f * digs
                        - 0.2f * draw + 0.24f * let - 0.34f * thrown + 0.1f * caught, 0.1f * MathF.Sin(paddle * 0.5f) * digs);
                    break;
                case PokeRole.Jaw:
                    pose.Turn(b, 0.12f * run + 0.35f * let + 0.4f * brace + 0.3f * thrown);
                    break;
                case PokeRole.Arm:
                    pose.Turn(b, (floats ? 0.5f : -side * 0.75f * MathF.Sin(a) + 0.2f) * run + 0.6f * crouch - 0.9f * off - 0.5f * tuck - 1.1f * reach + 0.3f * land - 0.7f * brace
                        + (-0.9f + 0.75f * MathF.Sin(paddle + side * MathF.PI / 2f)) * digs + 1.1f * draw - 2.0f * let - 0.8f * thrown - 0.2f * caught,
                        0f, side * (0.1f * run + 0.2f * crouch + 0.3f * tuck + 0.45f * land + 0.15f * brace + 0.4f * draw + 0.8f * thrown + 0.4f * caught));
                    break;
                case PokeRole.Leg:
                    if (floats || flies) pose.Turn(b, 0.55f * run + 0.4f * off - 0.6f * reach + 0.3f * thrown);
                    else if (four)
                    {
                        // A gallop: the hind pair drives, the front pair reaches, a hair of time between left and right
                        float turn = info.Front ? 0.78f * MathF.Sin(a + side * 0.3f) : 0.78f * MathF.Sin(a + 2.7f + side * 0.3f);
                        float fore = info.Front ? 1f : -1f;
                        pose.Turn(b, turn * run + fore * (-0.12f * crouch - 0.75f * off - 0.1f * tuck - 0.45f * land - 0.22f * brace) - fore * 0.35f * tuck
                            + (info.Front ? -0.7f * reach - 0.75f * draw + 0.35f * let : 0.45f * reach + 0.3f * draw)
                            + (info.Front ? (-0.45f + 0.7f * MathF.Sin(paddle + side * MathF.PI / 2f)) * digs : 0.15f * digs)
                            + (info.Front ? -0.5f * thrown - 0.25f * caught : -0.35f * thrown + 0.25f * caught), 0f, side * 0.12f * (land + caught));
                    }
                    else
                        pose.Turn(b, side * 0.95f * MathF.Sin(a) * run - 0.3f * crouch + (side > 0f ? 0.75f : 0.35f) * off - 0.75f * tuck - 0.45f * reach - 0.2f * land
                            + side * 0.4f * brace + side * 0.3f * digs + side * (0.3f * draw - 0.45f * let) - 0.45f * thrown + side * 0.45f * caught, 0f, side * 0.14f * (land + brace + caught));
                    break;
                case PokeRole.Wing:
                {
                    float beat = flies || floats ? 0.85f * MathF.Sin(2f * a + ph) + 0.15f : 0.25f;
                    pose.Turn(b, 0f, -side * (0.5f * let + 0.3f * run * (flies ? 0f : 1f)), side * (beat * run + 0.4f * crouch - 0.7f * off + 1.0f * tuck + 0.9f * reach + 0.6f * land + 0.35f * brace
                        + 0.9f * draw - 0.5f * let + 0.9f * thrown + 0.6f * caught));
                    break;
                }
                case PokeRole.Tail:
                    pose.Turn(b, 0.25f * run + 0.25f * crouch - 0.3f * off + 0.3f * tuck + 0.35f * reach - 0.2f * land + 0.35f * draw - 0.4f * let - 0.5f * thrown + 0.3f * brace,
                        (waves ? 0.5f * MathF.Sin(a + ph) : 0.12f * MathF.Sin(a)) * run + shake * 2f);
                    break;
                case PokeRole.Ear:
                    pose.Turn(b, -0.45f * run - 0.3f * (crouch + off) - 0.35f * reach - 0.3f * brace - 0.5f * thrown);
                    break;
                case PokeRole.Leaf:
                    pose.Turn(b, -0.35f * run - 0.3f * off - 0.3f * brace - 0.35f * thrown);
                    break;
                case PokeRole.Flame:
                    // Drawn out behind it as it goes
                    pose.Turn(b, -0.4f * run - 0.3f * off);
                    pose.Scale[b] *= new Vector3(1f, 1f + 0.25f * run + 0.35f * brace, 1f);
                    break;
                case PokeRole.Fin:
                    if (side == 0f) pose.Turn(b, 0f, 0.45f * MathF.Sin(a - ph) * run);
                    else pose.Turn(b, 0f, 0f, side * (0.4f * MathF.Sin(2f * a) * run + 0.5f * off + 0.4f * land + 0.5f * thrown));
                    break;
                case PokeRole.Segment:
                    // The walk's wave, wider and with it a rear up before a blow; each turn adds to the ones before it
                    pose.Turn(b, -0.07f * (draw + off) + 0.08f * (let + reach) - 0.05f * thrown + 0.05f * digs, 0.14f * MathF.Sin(a - ph) * run);
                    break;
            }
        }
    }
}
