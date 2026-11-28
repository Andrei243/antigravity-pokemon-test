using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Where a winter mask sits on a Pokémon (plan 46 · CP14; style guide, "The winter masks on the body"): the bone it
/// rides on and the matrix that takes the mask's own space (<see cref="WinterMaskModels"/>: its plate a unit across,
/// the middle of its inside at the origin, looking along +Z) into the model's rest space. Worked out once for each
/// model from its own mesh and eyes, with no drawing: what <c>MaskModelTests</c> holds on one species of each body plan.
/// </summary>
internal sealed record MaskFit(int Bone, Vector3 Origin, float Width, Vector3 FaceMin, Vector3 FaceMax)
{
    /// <summary>The mask's space into the model's rest space: scaled to its width and set at its origin.</summary>
    public Matrix4x4 Local => Matrix4x4.CreateScale(Width) * Matrix4x4.CreateTranslation(Origin);

    // The plate's inside (WinterMaskModels' inner ellipsoid, in the mask's units) and where it is cut behind
    public const float InnerX = 0.46f, InnerY = 0.42f, InnerZ = 0.2f, Cut = -0.12f;

    /// <summary>The eyeholes' half spacing, in the mask's units: the width is the eyes' spacing over twice this.</summary>
    public const float EyeHalfSpacing = 0.17f, EyeRise = 0.06f;

    /// <summary>How deep the plate's inside may sink into the brow, in the mask's units (the outline covers it).</summary>
    public const float Sink = 0.02f;

    /// <summary>How far under its middle the plate must clear the face, in the mask's units: the brow and a muzzle's top (a chin may come through below).</summary>
    public const float ClearFrom = -0.25f;

    /// <summary>The inside's depth at <paramref name="x"/>, <paramref name="y"/> (the mask's units), or null outside its oval.</summary>
    public static float? InsideAt(float x, float y)
    {
        float r = (x / InnerX) * (x / InnerX) + (y / InnerY) * (y / InnerY);
        if (r >= 1f) return null;
        float z = -InnerZ + InnerZ * MathF.Sqrt(1f - r);
        return z >= Cut ? z : null;
    }

    /// <summary>The model's fit, worked out the first time it is asked for (main thread; the model's own mesh is read only).</summary>
    public static MaskFit Of(PokeModel m) => m.MaskFit ??= Work(m);

    /// <summary>A vertex of the model at rest, with the weight it gives each bone the fit may ride on.</summary>
    private readonly record struct Point(Vector3 P, int Bone, float Weight);

    internal static MaskFit Work(PokeModel m)
    {
        // What the model is: its surface at rest and, for each vertex, its strongest bone
        var points = new List<Point>();
        var eyes = new List<(Vector3 Centre, int Bone)>();
        int headBone = -1;
        if (m.Imported is { } rig)
        {
            for (int b = 0; b < rig.Bones.Length; b++)
            {
                string name = rig.Asset.Nodes[rig.Bones[b].Node].Name ?? "";
                if (name.Equals("head", StringComparison.OrdinalIgnoreCase)) { headBone = b; break; }
            }
            var eyePoints = new List<Vector3>();
            foreach (var part in rig.Parts)
            {
                var mesh = part.Mesh;
                for (int v = 0; v < mesh.VertexCount; v++)
                {
                    int best = 0;
                    float bw = -1f;
                    for (int k = 0; k < 4; k++)
                        if (mesh.BoneWeights[v * 4 + k] > bw) { bw = mesh.BoneWeights[v * 4 + k]; best = mesh.BoneIndices[v * 4 + k]; }
                    int owner = best < part.Palette.Length ? part.Palette[best] : 0;
                    if (part.Eyes == EyeState.Open) eyePoints.Add(mesh.Positions[v]);
                    else if (part.Eyes == null) points.Add(new Point(mesh.Positions[v], owner, bw));
                }
            }
            // The open eyes' piece, split down the middle into the two eyes
            foreach (var side in new[] { -1f, 1f })
            {
                var half = eyePoints.Where(p => p.X * side > 0f).ToList();
                if (half.Count > 0) eyes.Add((half.Aggregate(Vector3.Zero, (a, p) => a + p) / half.Count, headBone));
            }
        }
        else
        {
            headBone = m.Find(PokeRole.Head);
            var mesh = m.Mesh;
            for (int v = 0; v < mesh.VertexCount; v++)
            {
                int best = 0;
                float bw = -1f;
                for (int k = 0; k < 4; k++)
                    if (mesh.BoneWeights[v * 4 + k] > bw) { bw = mesh.BoneWeights[v * 4 + k]; best = mesh.BoneIndices[v * 4 + k]; }
                points.Add(new Point(mesh.Positions[v], best, bw));
            }
            foreach (var d in m.Decals)
                if (d.IsEye) eyes.Add((d.Center, d.Bone));
        }

        // The bone it rides on: the eyes' (a head that is part of the body has its eyes on the body), else the head,
        // else the bone that carries most of the top front of the body
        int bone = eyes.Count > 0 && eyes[0].Bone >= 0 ? eyes[0].Bone : headBone;
        float height = Math.Max(0.1f, m.Height);
        if (bone < 0 || points.Count(p => p.Bone == bone && p.Weight >= 0.5f) < 12)
        {
            var top = points.Where(p => p.P.Y > height * 0.6f && p.P.Z > 0f).ToList();
            if (top.Count == 0) top = points;
            bone = top.GroupBy(p => p.Bone).OrderByDescending(g => g.Sum(p => p.Weight)).Select(g => g.Key).FirstOrDefault();
        }
        var face = points.Where(p => p.Bone == bone && p.Weight >= 0.5f).Select(p => p.P).ToList();
        if (face.Count < 12) face = points.Select(p => p.P).ToList();
        var min = new Vector3(float.MaxValue);
        var max = new Vector3(float.MinValue);
        foreach (var p in face)
        {
            min = Vector3.Min(min, p);
            max = Vector3.Max(max, p);
        }
        float headW = Math.Max(1e-3f, max.X - min.X), headH = Math.Max(1e-3f, max.Y - min.Y);
        float cx = (min.X + max.X) * 0.5f;

        // Its width puts its eyeholes over the eyes; its middle is between them, a touch above
        float width, cy;
        if (eyes.Count > 0)
        {
            float spacing = eyes.Count > 1 ? MathF.Abs(eyes.Max(e => e.Centre.X) - eyes.Min(e => e.Centre.X)) : 0f;
            float eyeY = eyes.Average(e => e.Centre.Y);
            width = spacing > 1e-3f ? spacing / (2f * EyeHalfSpacing) : headW * 0.8f;
            width = Math.Clamp(width, headW * 0.55f, headW);
            cy = eyeY - EyeRise * width;
        }
        else
        {
            width = headW * 0.8f;
            cy = min.Y + headH * 0.6f;
        }
        width = Math.Min(width, Math.Max(headH * 1.2f, headW * 0.55f));

        // Set forward until its inside clears the brow: the head's surface inside its oval from the eyes up
        float z = float.MinValue;
        foreach (var p in face)
        {
            float x = (p.X - cx) / width, y = (p.Y - cy) / width;
            if (y < ClearFrom) continue;
            if (InsideAt(x, y) is not { } inside) continue;
            z = Math.Max(z, p.Z - inside * width);
        }
        if (z == float.MinValue) z = max.Z;
        z -= Sink * width;
        return new MaskFit(bone, new Vector3(cx, cy, z), width, min, max);
    }
}
