using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The legs' joints (2027-01-02; style guide, "Open world", "Four legs"): a file's model on four legs cut, as it is read, at
/// the joints its legs, its neck and its tail would have (<see cref="LegRig"/>). Each new bone is the old one's own twin (the
/// same node and the same offset), so a clip of the file moves the model as it always did.
/// </summary>
internal static partial class ImportedModels
{
    /// <summary>A leg shorter than this share of the model is a stump with no joints to show.</summary>
    private const float ShortestLeg = 0.26f;

    /// <summary>Where the joints are down a leg, in shares of its length from the ground: the knee and the fetlock before; the stifle, the hock and the fetlock behind.</summary>
    private const float KneeAt = 0.50f, StifleAt = 0.72f, HockAt = 0.47f, FetlockAt = 0.215f;

    private static LegRig? JointLegs(GltfAsset asset, List<Gathered> gathered, ImportedRig rig, Matrix4x4[] rest)
    {
        // The bones by what their names say: two fore legs, two hind, a body and a head, and no leg already in parts
        var nodes = new Dictionary<int, (PokeRole Role, bool Hind, float X)>();
        foreach (var (node, _) in rig.Bones)
            if (RolesOf(asset.Nodes[node].Name ?? "") is { } role && !nodes.ContainsKey(node))
                nodes[node] = (role.Role, role.Hind, Vector3.Transform(rest[node].Translation, rig.Normalize).X);
        var fore = nodes.Where(n => n.Value is { Role: PokeRole.Leg, Hind: false }).Select(n => n.Key).ToList();
        var hind = nodes.Where(n => n.Value is { Role: PokeRole.Leg, Hind: true }).Select(n => n.Key).ToList();
        if (fore.Count != 2 || hind.Count != 2 || nodes.Values.Count(n => n.Role == PokeRole.Body) != 1 || nodes.Values.Count(n => n.Role == PokeRole.Head) != 1) return null;
        int One(PokeRole role) => nodes.Where(n => n.Value.Role == role).Select(n => n.Key).DefaultIfEmpty(-1).First();
        int bodyNode = One(PokeRole.Body), headNode = One(PokeRole.Head);
        var tails = nodes.Where(n => n.Value.Role == PokeRole.Tail).Select(n => n.Key).ToList();
        Vector3 Joint(int node) => Vector3.Transform(rest[node].Translation, rig.Normalize);

        // The vertices of each leg, and where its foot stands
        var nodeOf = rig.Bones.Select(b => b.Node).ToArray();
        List<Vector3> Of(int node, float least)
        {
            var found = new List<Vector3>();
            foreach (var g in gathered)
                for (int v = 0; v < g.World.Length; v++)
                {
                    float w = 0f;
                    for (int k = 0; k < 4; k++) if (g.Weights[v * 4 + k] > 0f && nodeOf[g.Bones[v * 4 + k]] == node) w += g.Weights[v * 4 + k];
                    if (w >= least) found.Add(Vector3.Transform(g.World[v], rig.Normalize));
                }
            return found;
        }
        var all = fore.Concat(hind).ToArray();
        var points = all.Select(n => Of(n, 0.6f)).ToArray();
        float reach = all.Average(n => Joint(n).Y);
        if (reach < ShortestLeg || points.Any(p => p.Count < 24)) return null;
        static (Vector3 Min, Vector3 Max)? Box(IEnumerable<Vector3> of)
        {
            var min = new Vector3(float.MaxValue);
            var max = new Vector3(float.MinValue);
            int n = 0;
            foreach (var p in of) { min = Vector3.Min(min, p); max = Vector3.Max(max, p); n++; }
            return n < 3 ? null : (min, max);
        }
        var feet = new Vector3[4];
        for (int i = 0; i < 4; i++)
        {
            if (Box(points[i].Where(p => p.Y < 0.2f * reach)) is not { } box) return null;
            feet[i] = (box.Min + box.Max) / 2f;
        }
        // The way it faces, from its hind feet to its fore: a sculpt turned to show its side is put straight
        var ahead = (feet[0] + feet[1] - feet[2] - feet[3]) / 2f;
        if (ahead.Z < 0.1f) return null;
        float turned = MathF.Atan2(ahead.X, ahead.Z);
        if (MathF.Abs(turned) < 0.06f) turned = 0f;
        var middle = (feet[0] + feet[1] + feet[2] + feet[3]) / 4f;
        var straight = Matrix4x4.CreateTranslation(-middle.X, 0f, -middle.Z) * Matrix4x4.CreateRotationY(-turned) * Matrix4x4.CreateTranslation(0f, 0f, middle.Z);
        Vector3 S(Vector3 p) => Vector3.Transform(p, straight);

        var legs = new LegRig { Reach = reach, Straight = straight };
        legs.Legs = new LegRig.Leg[4];
        for (int i = 0; i < 4; i++)
        {
            bool isHind = i >= 2;
            var own = points[i].Select(S).ToList();
            if (Box(own.Where(p => p.Y < 0.2f * reach)) is not { } hoof) return null;
            float x = (hoof.Min.X + hoof.Max.X) / 2f;
            float Along(float height) => Box(own.Where(p => MathF.Abs(p.Y - height * reach) < 0.07f * reach)) is { } s ? (s.Min.Z + s.Max.Z) / 2f : (hoof.Min.Z + hoof.Max.Z) / 2f;
            Vector3 P(float height, float z) => new(x, height * reach, z);
            float fetlock = Along(FetlockAt);
            Vector3[] joints;
            if (isHind)
            {
                float hock = Along(HockAt);
                joints = new[] { P(1f, hock + 0.03f * reach), P(StifleAt, hock + 0.13f * reach), P(HockAt, hock), P(FetlockAt, fetlock) };
            }
            else
            {
                float knee = Along(KneeAt);
                joints = new[] { P(1f, (knee + fetlock) / 2f), P(KneeAt, MathF.Max(knee, (knee + fetlock) / 2f + 0.02f * reach)), P(FetlockAt, fetlock) };
            }
            legs.Legs[i] = new LegRig.Leg { Hind = isHind, Left = x > 0f, Joints = joints, Toe = MathF.Max(0.05f * reach, hoof.Max.Z - 0.02f * reach - fetlock) };
        }
        if (legs.Legs[0].Left == legs.Legs[1].Left || legs.Legs[2].Left == legs.Legs[3].Left) return null;

        float foreZ = (legs.Legs[0].Joints[0].Z + legs.Legs[1].Joints[0].Z) / 2f, hindZ = (legs.Legs[2].Joints[0].Z + legs.Legs[3].Joints[0].Z) / 2f;
        // (the joints down the middle line stand where the file has them: a sculpt is turned after it is hung on its skeleton)
        Vector3 Mid(int node) => Joint(node) with { X = 0f };
        legs.Centre = new Vector3(0f, reach * 1.1f, (foreZ + hindZ) / 2f);
        legs.HeadJoint = Mid(headNode);
        legs.NeckJoint = new Vector3(0f, reach + 0.43f * (legs.HeadJoint.Y - reach), foreZ);
        bool necked = (legs.HeadJoint - legs.NeckJoint).Length() > 0.16f && legs.HeadJoint.Y > legs.NeckJoint.Y;
        if (!necked) legs.NeckJoint = legs.HeadJoint;

        // What each bone of the file follows: itself, or whatever it hangs from that is known
        int Part(int node)
        {
            for (int n = node; n >= 0; n = asset.Nodes[n].Parent)
            {
                int leg = Array.IndexOf(all, n);
                if (leg >= 0) return LegRig.FirstLeg + leg * 4;
                if (n == headNode) return LegRig.Head;
                if (tails.Contains(n)) return LegRig.Tail;
                if (RolesOf(asset.Nodes[n].Name ?? "") is { Role: PokeRole.Ear }) return S(Joint(n)).X + 0f > 0f ? LegRig.EarL : LegRig.EarR;
                if (RolesOf(asset.Nodes[n].Name ?? "") is { Role: PokeRole.Jaw }) return LegRig.Head;
            }
            return LegRig.Body;
        }
        var follows = rig.Bones.Select(b => Part(b.Node)).ToList();
        for (int b = 0; b < rig.Bones.Length; b++)
            if (follows[b] is LegRig.EarL or LegRig.EarR) legs.EarJoints[follows[b] - LegRig.EarL] = Joint(rig.Bones[b].Node);
        legs.BodyBone = Math.Max(0, follows.FindIndex(x => x == LegRig.Body));

        // The tail's middle, half its length from its root
        var hair = new List<Vector3>();
        foreach (int t in tails) hair.AddRange(Of(t, 0.6f).Select(S));
        legs.TailJoint = tails.Count > 0 ? Mid(tails[0]) : new Vector3(0f, reach * 1.3f, hindZ);
        float tail = hair.Count == 0 ? 0f : hair.Max(p => (p - legs.TailJoint).Length());
        var half = hair.Where(p => MathF.Abs((p - legs.TailJoint).Length() - 0.45f * tail) < 0.08f * tail).ToList();
        legs.TailMiddle = half.Count > 0 ? half.Aggregate(Vector3.Zero, (a, b) => a + b) / half.Count : legs.TailJoint;

        // The mane's hair hangs from the crest, from the withers to between the ears
        Vector3 withers = legs.NeckJoint + new Vector3(0f, 0.30f * reach, -0.06f * reach), poll = legs.HeadJoint + new Vector3(0f, 0.14f * reach, -0.02f * reach);
        legs.ManeJoints[0] = Vector3.Lerp(withers, poll, 0.25f);
        legs.ManeJoints[1] = Vector3.Lerp(withers, poll, 0.75f);

        // New bones, each the twin of the one it is cut from, and the weights shared out along them
        var bones = rig.Bones.ToList();
        var twins = new Dictionary<(int Bone, int Part), int>();
        int Twin(int bone, int part)
        {
            if (follows[bone] == part) return bone;
            if (twins.TryGetValue((bone, part), out int t)) return t;
            t = bones.Count;
            bones.Add(bones[bone]);
            follows.Add(part);
            twins[(bone, part)] = t;
            return t;
        }
        static float Step(float from, float to, float x)
        {
            x = Math.Clamp((x - from) / (to - from), 0f, 1f);
            return x * x * (3f - 2f * x);
        }
        var toHead = Vector3.Normalize(legs.HeadJoint - legs.NeckJoint + new Vector3(0f, 1e-4f, 0f));
        Span<float> shares = stackalloc float[4];
        var into = new List<(int Bone, float Weight)>(12);
        foreach (var g in gathered)
        {
            bool hairy = necked && SurfaceNamed(g.Material?.Name) == SurfaceMaterial.Hair;
            for (int v = 0; v < g.World.Length; v++)
            {
                var at = S(Vector3.Transform(g.World[v], rig.Normalize));
                // (how far down its lock this hair is, how far up the crest the lock hangs from, and on which side)
                float hangs = 0f, crest = 0f, leftward = 0f;
                if (hairy)
                {
                    var up = poll - withers;
                    crest = Vector3.Dot(at - withers, up) / up.LengthSquared();
                    float from = MathF.Abs(crest - Math.Clamp(crest, 0f, 1f)) * up.Length();
                    hangs = Step(0.10f * reach, 0.62f * reach, (at - Vector3.Lerp(withers, poll, Math.Clamp(crest, 0f, 1f))).Length()) * (1f - Step(0.25f * reach, 0.5f * reach, from * (crest > 1f ? 2f : 0.4f)));
                    crest = Step(0.2f, 0.8f, crest);
                    leftward = Step(-0.05f * reach, 0.05f * reach, at.X);
                }
                into.Clear();
                void Give(int bone, float weight)
                {
                    if (weight <= 0.004f) return;
                    int had = into.FindIndex(x => x.Bone == bone);
                    if (had < 0) into.Add((bone, weight));
                    else into[had] = (bone, into[had].Weight + weight);
                }
                bool cut = false;
                for (int k = 0; k < 4; k++)
                {
                    float w = g.Weights[v * 4 + k];
                    if (w <= 0f) continue;
                    int bone = g.Bones[v * 4 + k], part = follows[bone];
                    if (hangs > 0f && part is LegRig.Body or LegRig.Neck or LegRig.Head)
                    {
                        for (int lock_ = 0; lock_ < 4; lock_++)
                            Give(Twin(bone, LegRig.Mane + lock_), w * hangs * (lock_ >= 2 ? crest : 1f - crest) * ((lock_ & 1) == 0 ? leftward : 1f - leftward));
                        w *= 1f - hangs;
                        cut = true;
                    }
                    if (part >= LegRig.FirstLeg)
                    {
                        var leg = legs.Legs[(part - LegRig.FirstLeg) / 4];
                        float left = 1f;
                        for (int j = 0; j < leg.Joints.Length; j++)
                        {
                            // (how much of it is below the next joint down)
                            float below = j + 1 < leg.Joints.Length ? 1f - Step(leg.Joints[j + 1].Y - 0.075f * reach, leg.Joints[j + 1].Y + 0.075f * reach, at.Y) : 0f;
                            Give(Twin(bone, part + j), w * left * (1f - below));
                            left *= below;
                        }
                        cut = true;
                    }
                    else if (part == LegRig.Body && necked)
                    {
                        // Over the neck's root and before it: the withers and what is on the back stay, and so does the breast
                        float over = Vector3.Dot(at - legs.NeckJoint, toHead), before = 0.35f * (at.Y - legs.NeckJoint.Y) + 0.94f * (at.Z - legs.NeckJoint.Z);
                        float share = Step(0f, 0.27f * reach, MathF.Min(over, before));
                        if (share > 0f)
                        {
                            Give(Twin(bone, LegRig.Neck), w * share);
                            cut = true;
                        }
                        Give(bone, w * (1f - share));
                    }
                    else if (part == LegRig.Tail && tail > 0.1f)
                    {
                        float share = Step(0.25f, 0.65f, (at - legs.TailJoint).Length() / tail);
                        Give(Twin(bone, LegRig.TailEnd), w * share);
                        Give(bone, w * (1f - share));
                        cut = true;
                    }
                    else Give(bone, w);
                }
                if (!cut) continue;
                into.Sort((a, b) => b.Weight.CompareTo(a.Weight));
                float sum = 0f;
                for (int k = 0; k < 4 && k < into.Count; k++) sum += into[k].Weight;
                for (int k = 0; k < 4; k++)
                {
                    g.Bones[v * 4 + k] = k < into.Count ? into[k].Bone : 0;
                    g.Weights[v * 4 + k] = k < into.Count ? into[k].Weight / sum : 0f;
                }
            }
        }
        rig.Bones = bones.ToArray();
        legs.Follows = follows.ToArray();
        return legs;
    }
}
