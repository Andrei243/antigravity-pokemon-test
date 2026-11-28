using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The winter masks on the body (plan 46 · CP14; style guide, "The winter masks on the body"): the four sculpts, each in
/// one piece, even about its middle and standing up over its plate so it reads from behind; and the fit on one species
/// of each body plan: on the bone its eyes are on, between the eyes, no wider than the head, and clear of the brow.
/// </summary>
public class MaskModelTests
{
    public static IEnumerable<object[]> Masks => WinterMasks.All.Select(m => new object[] { m.Id });

    [Theory]
    [MemberData(nameof(Masks))]
    public void EachMaskIsOnePieceEvenAboutItsMiddleAndStandsOverItsPlate(string id)
    {
        var mesh = WinterMaskModels.MeshOf(id);
        Assert.True(mesh.TriangleCount > 500, $"{id}: {mesh.TriangleCount} triangles");
        var min = new Vector3(float.MaxValue);
        var max = new Vector3(float.MinValue);
        foreach (var p in mesh.Positions)
        {
            min = Vector3.Min(min, p);
            max = Vector3.Max(max, p);
        }
        Assert.InRange(min.X + max.X, -0.03f, 0.03f);
        Assert.InRange(max.X - min.X, 0.95f, 1.6f);
        // Something of it above the plate's top (0.46), so the player's own Pokémon, seen from behind, shows which it wears
        Assert.True(max.Y > 0.55f, $"{id} reaches only {max.Y:0.00} up");
        Assert.Equal(1, Pieces(mesh));
    }

    /// <summary>One species of each body plan, and a face that is part of the body (Voltorb's).</summary>
    public static IEnumerable<object[]> Bodies => new[]
    {
        new object[] { "Machamp", "Biped" }, new object[] { "Luxray", "Quadruped" }, new object[] { "Staraptor", "Bird" },
        new object[] { "Onix", "Serpent" }, new object[] { "Magikarp", "Fish" }, new object[] { "Bronzong", "Floating" },
        new object[] { "Voltorb", "Floating" }
    };

    [Theory]
    [MemberData(nameof(Bodies))]
    public void TheMaskSitsOnTheFaceOfEveryBodyPlan(string species, string plan)
    {
        var m = PokemonModels.Get(species);
        Assert.Equal(plan, m.Plan.ToString());
        var fit = MaskFit.Work(m);
        var eyes = m.Decals.Where(d => d.IsEye).ToList();

        // On the bone the eyes are on (the head, or the body where the head is the body), within the skeleton
        Assert.InRange(fit.Bone, 0, m.Skeleton.Count - 1);
        if (eyes.Count > 0) Assert.Equal(eyes[0].Bone, fit.Bone);
        else Assert.Equal(m.Find(PokeRole.Head), fit.Bone);

        // On the middle, at the eyes' height, no wider than the head and never a speck
        float headW = fit.FaceMax.X - fit.FaceMin.X;
        Assert.InRange(fit.Origin.X, -0.02f * m.Height, 0.02f * m.Height);
        Assert.InRange(fit.Width, headW * 0.5f, headW * 1.01f);
        Assert.True(fit.Width > 0.08f * m.Height, $"{species}'s mask is {fit.Width / m.Height:0.00} of its height");
        if (eyes.Count > 0)
        {
            float eyeY = eyes.Average(e => e.Center.Y);
            Assert.InRange(fit.Origin.Y, eyeY - 0.15f * fit.Width, eyeY + 0.05f * fit.Width);
            // and its eyeholes' oval takes the eyes in
            foreach (var e in eyes) Assert.True(MathF.Abs(e.Center.X - fit.Origin.X) < MaskFit.InnerX * fit.Width, $"{species}'s eye at x {e.Center.X:0.00} is outside the mask");
        }

        // Clear of the brow: nothing of the face from the eyes up stands in front of the plate's inside
        int through = 0, inside = 0;
        for (int v = 0; v < m.Mesh.VertexCount; v++)
        {
            if (m.Mesh.WeightOf(v, fit.Bone) < 0.5f) continue;
            var p = m.Mesh.Positions[v];
            float x = (p.X - fit.Origin.X) / fit.Width, y = (p.Y - fit.Origin.Y) / fit.Width;
            if (y < MaskFit.ClearFrom || MaskFit.InsideAt(x, y) is not { } depth) continue;
            inside++;
            if (p.Z > fit.Origin.Z + depth * fit.Width + 0.025f * fit.Width) through++;
        }
        Assert.True(inside > 0, $"{species}: no face under the mask");
        Assert.Equal(0, through);
    }

    /// <summary>The number of pieces of a mesh: triangles joined by shared vertices.</summary>
    private static int Pieces(SdfMesh mesh)
    {
        var parent = Enumerable.Range(0, mesh.VertexCount).ToArray();
        int Find(int a)
        {
            while (parent[a] != a) a = parent[a] = parent[parent[a]];
            return a;
        }
        for (int t = 0; t < mesh.Indices.Length; t += 3)
        {
            int a = Find(mesh.Indices[t]);
            parent[Find(mesh.Indices[t + 1])] = a;
            parent[Find(mesh.Indices[t + 2])] = a;
        }
        return mesh.Indices.Select(Find).Distinct().Count();
    }
}
