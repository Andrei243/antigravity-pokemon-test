using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What of the arms a top leaves out (style guide, "Characters from files", "Under a sleeve"). A file's sleeve lies a few
/// millimetres over its arm, and the two go with the bones by weights of their own: with the arm raised or held out the
/// skin came through the cloth in patches (found 2027-01-02). So of an arm that a sleeve covers only what can be seen is
/// drawn: from a little inside the cuff down. Worked out once for a top of a file, from the pieces alone; GPU-free.
/// </summary>
internal static class CharacterSleeves
{
    /// <summary>How far over the skin cloth still covers it, how far the arm goes on into the sleeve, and the breadth of a ring looked at: shares of the upper arm's length.</summary>
    private const float Reach = 0.3f, Inside = 0.16f, Ring = 0.08f;

    /// <summary>Where on the upper arm a top with sleeves must cover it, and how much of a ring is covered.</summary>
    private const float SleeveAt = 0.3f, Covered = 0.85f;

    /// <summary>The triangles of <c>body.arms</c> left to draw under the clothes worn, or null where they cover none of it.</summary>
    public static int[]? ArmsSeen(CharacterFile file, IEnumerable<string> clothes, Skeleton skeleton)
    {
        if (CharacterFiles.Find(file, "body.arms") is not { } arms) return null;
        var tops = clothes.Where(n => n.StartsWith("top.", StringComparison.OrdinalIgnoreCase)).Select(n => CharacterFiles.Find(file, n)).Where(p => p != null).Select(p => p!).ToList();
        if (tops.Count == 0) return null;
        string key = string.Join("+", tops.Select(t => t.Name));
        lock (file.ArmsSeen)
        {
            if (!file.ArmsSeen.TryGetValue(key, out var seen)) file.ArmsSeen[key] = seen = Seen(arms.Mesh, tops.Select(t => t.Mesh).ToList(), skeleton);
            return seen;
        }
    }

    /// <summary>As <see cref="ArmsSeen"/>, of an arms' mesh and the tops' meshes themselves.</summary>
    internal static int[]? Seen(SdfMesh arms, IReadOnlyList<SdfMesh> tops, Skeleton skeleton)
    {
        var along = new float[arms.VertexCount];
        var until = new float[arms.VertexCount];   // how far down its arm a vertex is covered: the cuff, less what goes on inside
        bool any = false;
        foreach (string side in new[] { "L", "R" })
        {
            int up = skeleton.Find("upperArm." + side), fore = skeleton.Find("foreArm." + side), hand = skeleton.Find("hand." + side);
            if (up < 0 || fore < 0 || hand < 0) return null;
            Vector3 shoulder = skeleton[up].Joint, elbow = skeleton[fore].Joint, wrist = skeleton[hand].Joint;
            float upper = Vector3.Distance(shoulder, elbow), whole = upper + Vector3.Distance(elbow, wrist), reach = Reach * upper, ring = Ring * upper;
            bool Mine(Vector3 p) => p.X * shoulder.X > 0f;
            var own = Enumerable.Range(0, arms.VertexCount).Where(v => Mine(arms.Positions[v])).ToArray();
            if (own.Length == 0) continue;
            // The cloth near this arm, kept by cells as wide as the reach
            var cloth = new Dictionary<(int, int, int), List<(Vector3 At, Vector3 Normal)>>();
            (int, int, int) Cell(Vector3 p) => ((int)MathF.Floor(p.X / reach), (int)MathF.Floor(p.Y / reach), (int)MathF.Floor(p.Z / reach));
            foreach (var top in tops)
                for (int v = 0; v < top.VertexCount; v++)
                {
                    if (!Mine(top.Positions[v])) continue;
                    var cell = Cell(top.Positions[v]);
                    if (!cloth.TryGetValue(cell, out var there)) cloth[cell] = there = new();
                    there.Add((top.Positions[v], top.Normals[v]));
                }
            bool Under(int v)
            {
                var (p, n) = (arms.Positions[v], arms.Normals[v]);
                var (x, y, z) = Cell(p);
                for (int i = x - 1; i <= x + 1; i++)
                    for (int j = y - 1; j <= y + 1; j++)
                        for (int k = z - 1; k <= z + 1; k++)
                            if (cloth.TryGetValue((i, j, k), out var there))
                                foreach (var (at, normal) in there)
                                {
                                    // (over the skin, not beside it: what lies past the cuff is bare however near the cuff is)
                                    float over = Vector3.Dot(at - p, n);
                                    if (over > -0.1f * reach && over < reach && Vector3.Dot(normal, n) > 0.2f && (at - p - n * over).LengthSquared() < 0.0625f * reach * reach) return true;
                                }
                return false;
            }
            // Each ring of the arm from the shoulder down: how much of it lies under cloth
            int rings = (int)MathF.Ceiling(whole / ring);
            var of = new int[rings];
            var under = new int[rings];
            foreach (int v in own)
            {
                along[v] = Along(arms.Positions[v], shoulder, elbow, wrist, upper);
                int r = (int)(along[v] / ring);
                if (along[v] < 0f || r >= rings) continue;
                of[r]++;
                if (Under(v)) under[r]++;
            }
            bool Held(int r) => of[r] == 0 || under[r] >= Covered * of[r];
            int first = (int)(SleeveAt * upper / ring), cuff = first;
            if (of[first] == 0 || !Held(first)) { foreach (int v in own) until[v] = float.MinValue; continue; }
            while (cuff < rings && Held(cuff)) cuff++;
            float ends = cuff >= rings ? float.MaxValue : cuff * ring - Inside * upper;
            foreach (int v in own) until[v] = ends;
            any = true;
        }
        if (!any) return null;
        var left = new List<int>(arms.Indices.Length);
        for (int t = 0; t + 2 < arms.Indices.Length; t += 3)
        {
            int a = arms.Indices[t], b = arms.Indices[t + 1], c = arms.Indices[t + 2];
            if (along[a] < until[a] && along[b] < until[b] && along[c] < until[c]) continue;
            left.Add(a); left.Add(b); left.Add(c);
        }
        return left.Count == arms.Indices.Length ? null : left.ToArray();
    }

    /// <summary>How far down the arm a place is, from the shoulder's joint by the elbow's to the wrist's; under nought over the shoulder.</summary>
    private static float Along(Vector3 p, Vector3 shoulder, Vector3 elbow, Vector3 wrist, float upper)
    {
        var first = Vector3.Normalize(elbow - shoulder);
        float t = Vector3.Dot(p - shoulder, first);
        if (t <= upper) return t;
        float past = Vector3.Dot(p - elbow, Vector3.Normalize(wrist - elbow));
        return upper + MathF.Max(0f, past);
    }
}
