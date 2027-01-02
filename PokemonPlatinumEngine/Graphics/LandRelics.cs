using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What is solid of what lies on a field of the land (plan 50 · IP11).</summary>
internal enum RelicShape { Caltrop, ToxicCaltrop, Stone, Steel }

/// <summary>One solid thing that lies or hangs about a side for as long as its condition lasts, in the world.</summary>
internal readonly record struct LandRelic(RelicShape Shape, Vector3 At, float Size, float Turn, float Tip);

/// <summary>
/// The solids of what lasts on the land (plan 50 · IP11; <see cref="LandField"/>): caltrops of steel, caltrops steeped in
/// poison, the pointed stones of Stealth Rock and G-Max Steelsurge's splinters, small meshes of our own lit and shadowed as
/// the land is. Apart from <see cref="LandSolids"/>, which has what moves throw.
/// </summary>
internal static class LandRelics
{
    private static Mesh[]? shapes;
    private static Material lit, depth;

    public static void Draw(RenderContext context, List<LandRelic> things, CharacterPass pass)
    {
        if (things.Count == 0 || pass == CharacterPass.Outline) return;
        Ready(context);
        foreach (var t in things)
        {
            if (t.Size <= 0.01f) continue;
            var root = Matrix4x4.CreateScale(t.Size) * Matrix4x4.CreateRotationX(t.Tip) * Matrix4x4.CreateRotationY(t.Turn) * Matrix4x4.CreateTranslation(t.At);
            Raylib.DrawMesh(shapes![(int)t.Shape], pass == CharacterPass.Depth ? depth : lit, Matrix4x4.Transpose(root));
        }
    }

    private static void Ready(RenderContext context)
    {
        if (shapes != null) return;
        shapes = new[]
        {
            Points(new Color(226, 232, 244, 255), new Color(122, 130, 152, 255)), Points(new Color(214, 120, 255, 255), new Color(96, 34, 138, 255)),
            Shard(new Color(168, 146, 116, 255), 0.42f, 7), Shard(new Color(196, 208, 228, 255), 0.2f, 4)
        };
        lit = RenderContext.MaterialFor(context.Shaders.World, SceneTextures.White);
        depth = RenderContext.MaterialFor(context.Shaders.Depth, SceneTextures.White);
    }

    // Four points out of one middle, so that one always stands up
    private static Mesh Points(Color tip, Color root)
    {
        var b = new MeshBuilder();
        foreach (var way in new[] { new Vector3(0f, 1f, 0f), new Vector3(0.94f, -0.33f, 0f), new Vector3(-0.47f, -0.33f, 0.82f), new Vector3(-0.47f, -0.33f, -0.82f) })
        {
            var u = Vector3.Normalize(Vector3.Cross(way, MathF.Abs(way.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY));
            var v = Vector3.Cross(way, u);
            for (int i = 0; i < 4; i++)
            {
                Vector3 At(int k) => (u * MathF.Cos(k * MathF.PI / 2f) + v * MathF.Sin(k * MathF.PI / 2f)) * 0.17f;
                var out_ = At(i) + At(i + 1);
                var shade = MeshBuilder.Scale(Color.White, i % 2 == 0 ? 1f : 0.8f);
                var n = Vector3.Normalize(out_ + way * 0.2f);
                Color Lit(Color c) => new(c.R * shade.R / 255, c.G * shade.G / 255, c.B * shade.B / 255, 255);
                b.Tri(At(i), At(i + 1), way, default, default, default, n, n, n, Lit(root), Lit(root), Lit(tip));
            }
        }
        return b.Upload("battle on the land");
    }

    // A splinter with a point at either end, its widest a little over its middle
    private static Mesh Shard(Color c, float wide, int seed)
    {
        var b = new MeshBuilder();
        const int n = 6;
        Vector3 P(int i, float y, float r)
        {
            float a = i % n * MathF.Tau / n + y;
            return new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * (r * (0.75f + 0.5f * GroundBaker.Rand01(i % n, seed, 91))) + Vector3.UnitY * y;
        }
        var top = new Vector3(0.05f, 0.95f, 0.02f);
        var foot = new Vector3(-0.03f, -0.75f, 0f);
        for (int i = 0; i < n; i++)
        {
            Vector3 p = P(i, -0.2f, wide * 0.8f), q = P(i + 1, -0.2f, wide * 0.8f), s = P(i + 1, 0.22f, wide), t = P(i, 0.22f, wide);
            var shade = MeshBuilder.Scale(c, 0.8f + 0.36f * GroundBaker.Rand01(i, seed, 31));
            var out_ = p + q + s + t;
            b.Tri(foot, q, p, default, default, default, MeshBuilder.Scale(shade, 0.78f), out_ with { Y = -0.8f });
            b.Tri(p, q, s, default, default, default, shade, out_);
            b.Tri(p, s, t, default, default, default, shade, out_);
            b.Tri(t, s, top, default, default, default, MeshBuilder.Scale(shade, 1.1f), out_ with { Y = 0.8f });
        }
        return b.Upload("battle on the land");
    }
}
