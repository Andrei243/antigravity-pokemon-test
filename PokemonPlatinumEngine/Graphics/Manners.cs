using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// How someone stands when nothing is asked of them (style guide, "Characters", "Manners"): a look's own bearing, laid
/// over the idle of either kit. A look says its own in <c>characters.json</c> (<c>manner</c>); one that says nothing
/// stands easy, an elder with the hands behind the back.
/// </summary>
internal enum Manner { Easy, HandOnHip, Akimbo, Crossed, Behind, Folded }

/// <summary>The manners' arms, solved to where the hands should be so that they suit any build of either kit. No GPU calls.</summary>
internal static class Manners
{
    /// <summary>The manner of a look: its own, or the rule's; hands that hold something are busy.</summary>
    public static Manner Of(CharacterStyle style) =>
        style.Holds != HeldProp.None ? Manner.Easy
        : style.Manner ?? (style.Build.ToString().Contains("Elder") ? Manner.Behind : Manner.Easy);

    /// <summary>Whether a trainer waits on guard: one who stands easy does; anyone with a bearing of their own keeps it on the platform.</summary>
    public static bool OnGuard(CharacterStyle style, bool ready) => ready && Of(style) == Manner.Easy && style.Holds == HeldProp.None;

    /// <summary>Which foot the weight rests on, +1 the left and -1 the right: from the look's own colours, so a crowd doesn't lean as one.</summary>
    public static float SideOf(CharacterStyle style) => ((style.HairColor.G >> 2) + (style.Top.B >> 2) + (style.Bottom.R >> 2)) % 2 == 0 ? 1f : -1f;

    /// <summary>Puts the arms where the manner has them, over an idle; <paramref name="ready"/> is a trainer's guard before a battle.</summary>
    public static void Arms(Skeleton sk, Manner manner, bool ready, float side, float breath, SkeletonPose pose)
    {
        var shoulder = sk[HumanBones.UpperArmL].Joint;
        float hip = sk[HumanBones.Hips].Joint.Y, tall = shoulder.Y - hip, wide = shoulder.X;
        float arm = Vector3.Distance(shoulder, sk[HumanBones.ForeArmL].Joint) + Vector3.Distance(sk[HumanBones.ForeArmL].Joint, sk[HumanBones.HandL].Joint);
        bool grown = sk.Count >= HumanBones.GrownCount;             // longer arms on a flatter body
        // A place on the body: across in shoulder's widths, up from the hips to the shoulders, ahead in arm's lengths
        Vector3 At(float x, float y, float z) => new(x * wide, hip + (y + 0.012f * breath) * tall, shoulder.Z + z * arm * (grown ? 0.62f : 1f));
        void Left(Vector3 hand, Vector3 elbow, float turn = 0f) => Reach(sk, pose, true, hand, elbow, turn);
        void Right(Vector3 hand, Vector3 elbow, float turn = 0f) => Reach(sk, pose, false, hand with { X = -hand.X }, elbow with { X = -elbow.X }, turn);

        if (ready)
        {
            // The ball hand up before the chest, the other low and out for balance
            Right(At(0.55f, 0.72f, 0.62f), new Vector3(1f, -0.9f, -0.2f));
            Left(At(1.25f, 0.28f, 0.42f), new Vector3(1f, -0.1f, -0.7f));
            return;
        }
        var outward = new Vector3(1f, 0.1f, -0.45f);
        switch (manner)
        {
            case Manner.HandOnHip:
                if (side > 0f) Left((grown ? At(1.12f, 0.16f, -0.02f) : At(1.02f, 0.2f, 0.12f)), outward);
                else Right((grown ? At(1.12f, 0.16f, -0.02f) : At(1.02f, 0.2f, 0.12f)), outward);
                break;
            case Manner.Akimbo:
                Left((grown ? At(1.12f, 0.16f, -0.02f) : At(1.02f, 0.2f, 0.12f)), outward);
                Right((grown ? At(1.12f, 0.16f, -0.02f) : At(1.02f, 0.2f, 0.12f)), outward);
                break;
            case Manner.Crossed:
                Left(At(-0.05f, 0.5f, 0.36f), new Vector3(1f, -0.7f, 0f));
                Right(At(-0.05f, 0.4f, 0.5f), new Vector3(1f, -0.7f, 0f));
                break;
            case Manner.Behind:
                Left(At(0.12f, grown ? 0.02f : 0.12f, -0.6f), new Vector3(1f, 0f, -0.5f));
                Right(At(0.12f, grown ? 0.05f : 0.16f, -0.68f), new Vector3(1f, 0f, -0.5f));
                break;
            case Manner.Folded:
                Left(At(0.16f, 0.12f, 0.6f), new Vector3(1f, -0.2f, -0.2f));
                Right(At(0.12f, 0.16f, 0.66f), new Vector3(1f, -0.2f, -0.2f));
                break;
        }
    }

    /// <summary>
    /// Turns an arm so that its wrist comes to <paramref name="hand"/>, a place in the shoulders' own space as sculpted,
    /// with the elbow toward <paramref name="elbow"/>; a place out of reach is reached for. However the collarbone is
    /// turned meanwhile, the hand comes to that place.
    /// </summary>
    internal static void Reach(Skeleton sk, SkeletonPose pose, bool left, Vector3 hand, Vector3 elbow, float turn)
    {
        int upper = left ? HumanBones.UpperArmL : HumanBones.UpperArmR, fore = left ? HumanBones.ForeArmL : HumanBones.ForeArmR, wrist = left ? HumanBones.HandL : HumanBones.HandR;
        Vector3 s = sk[upper].Joint, e = sk[fore].Joint, w = sk[wrist].Joint;
        int clavicle = left ? HumanBones.ClavicleL : HumanBones.ClavicleR;
        if (clavicle < pose.Count)
        {
            var back = Quaternion.Inverse(pose.Rotation[clavicle]);
            hand = sk[clavicle].Joint + Vector3.Transform(hand - sk[clavicle].Joint, back);
            elbow = Vector3.Transform(elbow, back);
        }
        float a = Vector3.Distance(s, e), b = Vector3.Distance(e, w);
        var way = hand - s;
        float d = Math.Clamp(way.Length(), MathF.Abs(a - b) + 0.004f, (a + b) * 0.995f);
        way = Vector3.Normalize(way);
        var pole = Vector3.Normalize(elbow - way * Vector3.Dot(elbow, way));
        float along = (a * a - b * b + d * d) / (2f * d);
        var bend = s + way * along + pole * MathF.Sqrt(MathF.Max(0f, a * a - along * along));
        var up = GrownAnimation.FromTo(e - s, bend - s);
        pose.Rotation[upper] = up;
        pose.Rotation[fore] = GrownAnimation.FromTo(w - e, Vector3.Transform(s + way * d - bend, Quaternion.Inverse(up)));
        pose.Rotation[wrist] = Quaternion.Identity;
        if (turn != 0f) pose.Turn(wrist, 0f, turn);
    }
}
