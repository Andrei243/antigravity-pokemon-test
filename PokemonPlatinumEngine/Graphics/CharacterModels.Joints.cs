using System;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A body's elbows and knees, in both kits (style guide, "Grown animation", "Elbows and knees"): a bone of their own
/// between a limb's two, which takes half the bend, and the skin round each joint given to the three by where it lies along
/// the limb. Made as a rig is finished, from a file or from the kit, so neither the files nor the sculpts know of them.
/// </summary>
internal static partial class CharacterModels
{
    /// <summary>Adds the four joints to <paramref name="rig"/> and hands them their skin; the poses go on naming the limbs' bones alone.</summary>
    /// <param name="arm">How far before and beyond an elbow the skin bends: a little over the arm's own thickness.</param>
    /// <param name="leg">The same of a knee.</param>
    /// <param name="point">How far the point of the elbow stands out, as a share of <paramref name="arm"/>.</param>
    private static void AddJoints(CharacterRig rig, float arm, float leg, float point)
    {
        var sk = rig.Skeleton;
        if (sk.Find("elbow.L") >= 0) return;
        Vector3 At(string bone) => sk[sk.Find(bone)].Joint;
        Span<(int Upper, int Lower, int Joint, Vector3 At, Vector3 Along, float Half)> joints = stackalloc (int, int, int, Vector3, Vector3, float)[4];
        int n = 0;
        foreach (string name in new[] { "L", "R" })
        {
            Vector3 elbow = At("foreArm." + name), knee = At("shin." + name);
            var along = Vector3.Normalize(At("hand." + name) - elbow);
            joints[n++] = (sk.Find("upperArm." + name), sk.Find("foreArm." + name),
                sk.AddBetween("elbow." + name, sk.Find("foreArm." + name), along, point * arm), elbow, along, arm);
            along = Vector3.Normalize(At("foot." + name) - knee);
            joints[n++] = (sk.Find("thigh." + name), sk.Find("shin." + name),
                sk.AddBetween("knee." + name, sk.Find("shin." + name), along, 0.27f * leg), knee, along, leg);
        }
        foreach (var mesh in new[] { rig.Mesh, rig.Shell, rig.Clothes, rig.ClothesShell, rig.Held, rig.HeldShell })
            if (mesh is { VertexCount: > 0 })
                foreach (var j in joints) ShareJoint(mesh, j.Upper, j.Lower, j.Joint, j.At, j.Along, j.Half);
    }

    /// <summary>
    /// What a point had of a limb's two bones, shared anew between the upper, the joint and the lower by how far along the limb it
    /// lies: the upper's alone <paramref name="half"/> before the joint, the joint's own at it, the lower's alone as far beyond. A skirt's
    /// or a coat's cloth, which goes with the legs only by the share its maker gave it, keeps what it has.
    /// </summary>
    private static void ShareJoint(SdfMesh mesh, int upper, int lower, int joint, Vector3 at, Vector3 along, float half)
    {
        Span<(int Bone, float Weight)> kept = stackalloc (int, float)[6];
        for (int v = 0; v < mesh.VertexCount; v++)
        {
            float limb = 0f;
            int n = 0;
            for (int k = 0; k < 4; k++)
            {
                float w = mesh.BoneWeights[v * 4 + k];
                if (w <= 0f) continue;
                int b = mesh.BoneIndices[v * 4 + k];
                if (b == upper || b == lower || b == joint) limb += w;
                else if (b is HumanBones.Skirt or HumanBones.CoatTail) { limb = 0f; break; }
                else kept[n++] = (b, w);
            }
            if (limb <= 0f) continue;
            // -1 at the upper's end of the joint, 1 at the lower's
            float u = Math.Clamp(Vector3.Dot(mesh.Positions[v] - at, along) / half, -1f, 1f);
            float own = 1f - MathF.Abs(u);
            own = own * own * (3f - 2f * own);
            if (own > 0f) kept[n++] = (joint, limb * own);
            if (own < 1f) kept[n++] = (u < 0f ? upper : lower, limb * (1f - own));
            Keep(mesh, v, kept, n);
        }
    }

    /// <summary>A vertex's bones from <paramref name="kept"/>: the four strongest, their weights one together.</summary>
    private static void Keep(SdfMesh mesh, int v, Span<(int Bone, float Weight)> kept, int n)
    {
        while (n > 4)
        {
            int least = 0;
            for (int k = 1; k < n; k++) if (kept[k].Weight < kept[least].Weight) least = k;
            kept[least] = kept[--n];
        }
        float sum = 0f;
        for (int k = 0; k < n; k++) sum += kept[k].Weight;
        for (int k = 0; k < 4; k++)
        {
            mesh.BoneIndices[v * 4 + k] = (byte)(k < n ? kept[k].Bone : 0);
            mesh.BoneWeights[v * 4 + k] = k < n ? kept[k].Weight / sum : 0f;
        }
    }
}
