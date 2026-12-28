using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.InteropServices;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A body seen from far, or by the sun alone (2026-12-28; style guide, "People and Pokémon"): a mesh's triangles
/// thinned over its own vertices. The vertices that share a small cube of space, a side of the surface, a bone and
/// about a colour become the one of them nearest their middle, and the triangles that lose a corner by it go. Nothing
/// new is made but a list of indices, so the coarse body is posed, coloured and lit by the vertices of the fine one,
/// closes wherever the fine one does and keeps the lines between its colours. GPU-free, a function of the mesh alone.
/// </summary>
internal static class CoarseMesh
{
    /// <summary>The cubes' side as a share of the body's height: a centimetre and a half of someone of 1.7 m.</summary>
    public const float Share = 1f / 112f;

    /// <summary>The fewest triangles worth thinning.</summary>
    public const int Worth = 6000;

    /// <summary>The indices of a mesh thinned to cubes of <paramref name="cell"/>, three a triangle, wound as the fine ones are.</summary>
    public static int[] Of(SdfMesh mesh, float cell)
    {
        int n = mesh.VertexCount;
        var group = new int[n];
        var groups = new Dictionary<long, int>(n / 4);
        var sums = new List<(Vector3 Sum, int Count)>(n / 4);
        for (int v = 0; v < n; v++)
        {
            long key = KeyOf(mesh, v, cell);
            ref int g = ref CollectionsMarshal.GetValueRefOrAddDefault(groups, key, out bool had);
            if (!had) { g = sums.Count; sums.Add((Vector3.Zero, 0)); }
            var (sum, count) = sums[g];
            sums[g] = (sum + mesh.Positions[v], count + 1);
            group[v] = g;
        }
        // The one nearest each group's middle stands for it
        var stands = new int[sums.Count];
        var nearest = new float[sums.Count];
        Array.Fill(stands, -1);
        for (int v = 0; v < n; v++)
        {
            int g = group[v];
            float d = Vector3.DistanceSquared(mesh.Positions[v], sums[g].Sum / sums[g].Count);
            if (stands[g] >= 0 && d >= nearest[g]) continue;
            (stands[g], nearest[g]) = (v, d);
        }
        var kept = new List<int>(mesh.Indices.Length / 5);
        var seen = new HashSet<(int, int, int)>(mesh.Indices.Length / 12);
        for (int t = 0; t + 2 < mesh.Indices.Length; t += 3)
        {
            int a = stands[group[mesh.Indices[t]]], b = stands[group[mesh.Indices[t + 1]]], c = stands[group[mesh.Indices[t + 2]]];
            if (a == b || b == c || c == a) continue;
            // (the same three the same way round, whichever of them the fine triangle began with)
            var way = a < b && a < c ? (a, b, c) : b < a && b < c ? (b, c, a) : (c, a, b);
            if (!seen.Add(way)) continue;
            kept.Add(a); kept.Add(b); kept.Add(c);
        }
        return kept.ToArray();
    }

    /// <summary>Thins a body's mesh for its height, where it has enough triangles to be worth it.</summary>
    public static void Thin(SdfMesh? mesh, float height)
    {
        if (mesh == null || mesh.TriangleCount < Worth || height <= 0f) return;
        mesh.Coarse = Of(mesh, height * Share);
    }

    // Its cube, which way it faces (the axis it leans to most, and its sign), the bone it follows most and its colour in steps
    private static long KeyOf(SdfMesh mesh, int v, float cell)
    {
        var p = mesh.Positions[v] / cell;
        long key = ((long)MathF.Floor(p.X) & 0x7FF) | (((long)MathF.Floor(p.Y) & 0x7FF) << 11) | (((long)MathF.Floor(p.Z) & 0x7FF) << 22);
        var n = mesh.Normals[v];
        float x = MathF.Abs(n.X), y = MathF.Abs(n.Y), z = MathF.Abs(n.Z);
        int side = x >= y && x >= z ? (n.X < 0 ? 0 : 1) : y >= z ? (n.Y < 0 ? 2 : 3) : n.Z < 0 ? 4 : 5;
        key |= (long)side << 33;
        int bone = 0;
        float most = -1f;
        for (int k = 0; k < 4; k++)
            if (mesh.BoneWeights[v * 4 + k] > most) (bone, most) = (mesh.BoneIndices[v * 4 + k], mesh.BoneWeights[v * 4 + k]);
        key |= (long)(bone & 0x3F) << 36;
        Color c = mesh.Colors[v];
        return key | ((long)(c.R >> 5) << 42) | ((long)(c.G >> 5) << 45) | ((long)(c.B >> 5) << 48);
    }
}
