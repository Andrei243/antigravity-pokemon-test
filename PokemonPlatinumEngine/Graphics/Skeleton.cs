using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A hierarchy of bones in model space. Each bone turns about its joint (its position in the bind pose, the pose
/// the model was sculpted in); children follow their parent. Bones carry no rotation of their own at rest, so a
/// bone's skinning matrix maps a point of the sculpted model straight to where it is in a pose.
/// </summary>
internal sealed class Skeleton
{
    public readonly record struct Bone(string Name, int Parent, Vector3 Joint);

    private readonly List<Bone> bones = new();
    private readonly Dictionary<string, int> byName = new(StringComparer.OrdinalIgnoreCase);

    // The order the bones are posed in, every parent before its children: null while each bone hangs from one added
    // before it (every skeleton but the grown kit's), which is the order they were added in
    private int[]? order;

    public int Count => bones.Count;

    public IReadOnlyList<Bone> Bones => bones;

    public Bone this[int index] => bones[index];

    /// <summary>Adds a bone; parents must be added before their children (<see cref="Reparent"/> hangs one from a later bone).</summary>
    public int Add(string name, int parent, Vector3 joint)
    {
        if (parent >= bones.Count) throw new ArgumentException("parents come before their children", nameof(parent));
        bones.Add(new Bone(name, parent, joint));
        byName[name] = bones.Count - 1;
        if (order != null) order = [.. order, bones.Count - 1];
        return bones.Count - 1;
    }

    /// <summary>
    /// Hangs <paramref name="bone"/> from <paramref name="parent"/>, which may come later in the list (the grown kit's
    /// head from its neck, bone 19, and each upper arm from its collarbone, plan 30 · FM4: a body's bones keep the
    /// chibi kit's numbers, so what a grown body puts between them is appended). The bones are then posed in an order
    /// that has every parent before its children. A parent that is the bone itself or hangs from it is refused.
    /// </summary>
    public void Reparent(int bone, int parent)
    {
        if ((uint)bone >= (uint)bones.Count) throw new ArgumentOutOfRangeException(nameof(bone));
        if (parent >= bones.Count) throw new ArgumentOutOfRangeException(nameof(parent));
        for (int p = parent; p >= 0; p = bones[p].Parent)
            if (p == bone) throw new ArgumentException($"{bones[bone].Name} can't hang from {bones[parent].Name}, which hangs from it", nameof(parent));
        bones[bone] = bones[bone] with { Parent = parent };
        order = PosingOrder();
    }

    /// <summary>The order the bones are posed in: every parent before its children, and otherwise as they were added.</summary>
    public IReadOnlyList<int> Order => order ?? Enumerable.Range(0, bones.Count).ToArray();

    // Depth first from each root, the children of a bone in the order they were added
    private int[] PosingOrder()
    {
        var children = new List<int>[bones.Count];
        for (int b = 0; b < bones.Count; b++) children[b] = new List<int>();
        var roots = new List<int>();
        for (int b = 0; b < bones.Count; b++)
            if (bones[b].Parent < 0) roots.Add(b);
            else children[bones[b].Parent].Add(b);
        var result = new List<int>(bones.Count);
        var stack = new Stack<int>();
        for (int r = roots.Count - 1; r >= 0; r--) stack.Push(roots[r]);
        while (stack.Count > 0)
        {
            int b = stack.Pop();
            result.Add(b);
            for (int c = children[b].Count - 1; c >= 0; c--) stack.Push(children[b][c]);
        }
        return result.ToArray();
    }

    // The bones that stand between a limb's two at its joint, which no pose turns itself
    private readonly record struct Between(int Bone, int Of, Vector3 Along, float Push);
    private List<Between>? between;

    /// <summary>
    /// Adds a bone at the joint of <paramref name="of"/> that takes half of its turn (style guide, "Grown animation",
    /// "Elbows and knees"): skin that follows it keeps a joint's thickness, where skin shared between the limb's two bones alone
    /// is drawn through the bend and folds like a hose. <paramref name="along"/> is the way the limb runs on from the joint, and
    /// the bone moves out on the bend's outer side as it folds, by up to <paramref name="push"/>: the point of an elbow, a kneecap.
    /// </summary>
    public int AddBetween(string name, int of, Vector3 along, float push)
    {
        int b = Add(name, bones[of].Parent, bones[of].Joint);
        (between ??= new()).Add(new Between(b, of, Vector3.Normalize(along), push));
        return b;
    }

    public int Find(string name) => byName.TryGetValue(name, out int i) ? i : -1;

    /// <summary>Moves the joints of every bone from <paramref name="first"/> on (a sculpt shifted after it was built).</summary>
    public void Shift(Vector3 delta, int first = 0)
    {
        for (int b = first; b < bones.Count; b++) bones[b] = bones[b] with { Joint = bones[b].Joint + delta };
    }

    /// <summary>Scales the joints of every bone about the origin (a sculpt stretched after it was built).</summary>
    public void Scale(Vector3 k)
    {
        for (int b = 0; b < bones.Count; b++) bones[b] = bones[b] with { Joint = bones[b].Joint * k };
    }

    /// <summary>
    /// Skinning matrices for <paramref name="pose"/> (System.Numerics row-vector convention): each maps a point
    /// of the sculpted model to where the bone has taken it.
    /// </summary>
    public void Evaluate(SkeletonPose pose, Span<Matrix4x4> skin)
    {
        if (order == null)
            for (int b = 0; b < bones.Count; b++) Pose(b, pose, skin);
        else
            foreach (int b in order) Pose(b, pose, skin);
        if (between == null) return;
        foreach (var j in between)
        {
            var joint = bones[j.Bone].Joint;
            var turn = pose.Rotation[j.Of];
            // (twice the sine of half the bend, toward its outer side)
            var outer = j.Along - Vector3.Transform(j.Along, turn);
            var local = Matrix4x4.CreateTranslation(-joint)
                * Matrix4x4.CreateScale((Vector3.One + pose.Scale[j.Of]) * 0.5f)
                * Matrix4x4.CreateFromQuaternion(Quaternion.Slerp(Quaternion.Identity, turn, 0.5f))
                * Matrix4x4.CreateTranslation(joint + pose.Offset[j.Of] * 0.5f + outer * (0.5f * j.Push));
            int parent = bones[j.Bone].Parent;
            skin[j.Bone] = parent < 0 ? local : local * skin[parent];
        }
    }

    private void Pose(int b, SkeletonPose pose, Span<Matrix4x4> skin)
    {
        var joint = bones[b].Joint;
        var local = Matrix4x4.CreateTranslation(-joint)
            * Matrix4x4.CreateScale(pose.Scale[b])
            * Matrix4x4.CreateFromQuaternion(pose.Rotation[b])
            * Matrix4x4.CreateTranslation(joint + pose.Offset[b]);
        int parent = bones[b].Parent;
        skin[b] = parent < 0 ? local : local * skin[parent];
    }

    /// <summary>Where a point of bone <paramref name="b"/>'s sculpted geometry is in the pose that gave <paramref name="skin"/>.</summary>
    public static Vector3 Transform(Vector3 bindPoint, int b, ReadOnlySpan<Matrix4x4> skin) => Vector3.Transform(bindPoint, skin[b]);
}

/// <summary>A rotation, offset and scale for every bone of a <see cref="Skeleton"/>; identity is the sculpted pose.</summary>
internal sealed class SkeletonPose
{
    public readonly Quaternion[] Rotation;
    public readonly Vector3[] Offset;
    public readonly Vector3[] Scale;

    public SkeletonPose(int bones)
    {
        Rotation = new Quaternion[bones];
        Offset = new Vector3[bones];
        Scale = new Vector3[bones];
        Reset();
    }

    public int Count => Rotation.Length;

    public void Reset()
    {
        Array.Fill(Rotation, Quaternion.Identity);
        Array.Fill(Offset, Vector3.Zero);
        Array.Fill(Scale, Vector3.One);
    }

    /// <summary>Turns bone <paramref name="b"/> further by Euler angles in radians (pitch about X, yaw about Y, roll about Z).</summary>
    public void Turn(int b, float pitch, float yaw = 0f, float roll = 0f)
    {
        if (b < 0) return;
        Rotation[b] = Quaternion.Normalize(Quaternion.CreateFromYawPitchRoll(yaw, pitch, roll) * Rotation[b]);
    }

    public void CopyFrom(SkeletonPose other)
    {
        Array.Copy(other.Rotation, Rotation, Count);
        Array.Copy(other.Offset, Offset, Count);
        Array.Copy(other.Scale, Scale, Count);
    }

    /// <summary>Moves this pose toward <paramref name="other"/> by <paramref name="t"/> (0 keeps this pose, 1 takes the other).</summary>
    public void BlendToward(SkeletonPose other, float t)
    {
        if (t <= 0f) return;
        if (t >= 1f)
        {
            CopyFrom(other);
            return;
        }
        for (int b = 0; b < Count; b++)
        {
            Rotation[b] = Quaternion.Slerp(Rotation[b], other.Rotation[b], t);
            Offset[b] = Vector3.Lerp(Offset[b], other.Offset[b], t);
            Scale[b] = Vector3.Lerp(Scale[b], other.Scale[b], t);
        }
    }
}
