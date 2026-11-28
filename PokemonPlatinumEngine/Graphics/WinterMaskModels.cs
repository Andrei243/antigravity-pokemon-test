using System;
using System.Collections.Generic;
using System.Numerics;
using System.Threading.Tasks;
using PokemonPlatinumEngine.Data;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The four winter masks as models (plan 46 · CP14; style guide, "The winter masks on the body"): our own, after the
/// carved and furred masks of the New Year's dances, each sculpted once with the SDF kit in a space of its own (its
/// plate a unit across, the middle of its inside at the origin, looking along +Z; one bone) and drawn on whoever
/// wears it by <see cref="Draw"/>, at <see cref="MaskFit"/>'s place on its bone. Nothing else of the Pokémon changes.
/// </summary>
internal static class WinterMaskModels
{
    /// <summary>The cell the masks are meshed at (a unit plate, about a hundred and twenty cells across).</summary>
    public const float Cell = 1f / 72f;

    /// <summary>The outline's width, in the mask's units.</summary>
    public const float OutlineWidth = 0.022f;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Color Felt = Rgb(86, 46, 40), Hole = Rgb(34, 22, 24), Red = Rgb(196, 58, 52);

    private sealed class Built
    {
        public SdfMesh Mesh = new(), Shell = new();
        public SkinnedModel? Body, Outline;
    }

    private static readonly object Gate = new();
    private static Task<Dictionary<string, Built>>? making;
    private static readonly Matrix4x4[] One = new Matrix4x4[1];

    /// <summary>Starts making the four on a worker (a battle being prepared asks); nothing the second time.</summary>
    public static void Request()
    {
        lock (Gate) making ??= Task.Run(MakeAll);
    }

    /// <summary>The four are made (a tool waits on <see cref="Wait"/>; a frame never does).</summary>
    public static bool Ready => making is { IsCompletedSuccessfully: true };

    /// <summary>Makes the four now, if they aren't yet, and waits for them (tools and tests only).</summary>
    public static void Wait()
    {
        Request();
        making!.Wait();
    }

    private static Dictionary<string, Built> MakeAll()
    {
        var all = new Dictionary<string, Built>();
        foreach (var mask in WinterMasks.All)
        {
            var sdf = Sculpt(mask.Id);
            all[mask.Id] = new Built { Mesh = SdfCache.Get(sdf, Cell), Shell = SdfCache.Get(sdf, Cell * 1.25f, OutlineWidth) };
        }
        return all;
    }

    /// <summary>A mask's mesh, made on the calling thread if it isn't yet (tests).</summary>
    internal static SdfMesh MeshOf(string id)
    {
        Wait();
        return making!.Result[id].Mesh;
    }

    // ------------------------------------------------------------------ the sculpts

    /// <summary>A mask's sculpt (its id is <see cref="WinterMasks"/>'s).</summary>
    internal static SdfModel Sculpt(string id)
    {
        var m = new SdfModel("winter mask " + id) { BoneCount = 1, WeightBlend = 0.03f, ColorSharpness = 0.9f };
        var (face, material) = id switch
        {
            WinterMasks.Bear => (Rgb(110, 70, 44), SurfaceMaterial.Fur),
            WinterMasks.Goat => (Red, SurfaceMaterial.Default),
            WinterMasks.Horse => (Rgb(236, 226, 206), SurfaceMaterial.Default),
            _ => (Rgb(176, 128, 84), SurfaceMaterial.Default)
        };
        // The plate: a domed oval shell, open behind; felt inside and on its cut rim
        var middle = new Vector3(0, 0, -MaskFit.InnerZ);
        m.Ellipsoid(middle, new Vector3(0.5f, 0.46f, 0.27f), face, 0, mat: material);
        m.Ellipsoid(middle, new Vector3(MaskFit.InnerX, MaskFit.InnerY, MaskFit.InnerZ), face, 0, op: SdfOp.Cut);
        m.Box(new Vector3(0, 0, MaskFit.Cut - 1f), new Vector3(2f, 2f, 1f), 0f, face, 0, op: SdfOp.Cut);
        m.Paint(m.Ellipsoid(middle, new Vector3(MaskFit.InnerX + 0.035f, MaskFit.InnerY + 0.035f, MaskFit.InnerZ + 0.035f), Felt, 0, mat: SurfaceMaterial.Cloth), true);

        switch (id)
        {
            case WinterMasks.Bear: Bear(m); break;
            case WinterMasks.Goat: Goat(m); break;
            case WinterMasks.Horse: Horse(m); break;
            default: Stag(m); break;
        }

        // The eyeholes, over the wearer's own eyes
        foreach (float s in new[] { -1f, 1f })
            m.Paint(m.Ellipsoid(new Vector3(s * MaskFit.EyeHalfSpacing, MaskFit.EyeRise, 0.06f), new Vector3(0.085f, 0.06f, 0.05f), Hole, 0));
        return m;
    }

    private static void Bear(SdfModel m)
    {
        var fur = Rgb(72, 44, 30);
        var tan = Rgb(196, 156, 110);
        // A red band across the brow
        m.Paint(m.Box(new Vector3(0, 0.24f, 0.05f), new Vector3(0.6f, 0.035f, 0.1f), 0.01f, Red, 0));
        // The ruff, lumped all round the rim
        for (int i = 0; i < 14; i++)
        {
            float a = i * MathF.Tau / 14f;
            m.Sphere(new Vector3(MathF.Cos(a) * 0.47f, MathF.Sin(a) * 0.43f, -0.13f), 0.085f, fur, 0, 0.03f, SurfaceMaterial.Fur);
        }
        // Round ears with a tan inside
        foreach (float s in new[] { -1f, 1f })
        {
            m.Sphere(new Vector3(s * 0.34f, 0.5f, -0.14f), 0.14f, fur, 0, 0.02f, SurfaceMaterial.Fur);
            m.Paint(m.Sphere(new Vector3(s * 0.34f, 0.52f, -0.02f), 0.08f, Rgb(196, 140, 110), 0));
        }
        // The muzzle and its nose
        m.Ellipsoid(new Vector3(0, -0.17f, 0.05f), new Vector3(0.17f, 0.12f, 0.12f), tan, 0, 0.02f, SurfaceMaterial.Fur);
        m.Ellipsoid(new Vector3(0, -0.11f, 0.16f), new Vector3(0.065f, 0.045f, 0.045f), Rgb(30, 22, 20), 0, 0.01f);
    }

    private static void Goat(SdfModel m)
    {
        var bone = Rgb(232, 220, 190);
        // The white stripe down its middle
        m.Paint(m.Box(new Vector3(0, 0.08f, 0.05f), new Vector3(0.05f, 0.42f, 0.12f), 0.01f, Rgb(240, 232, 214), 0));
        // A short snout with dark nostrils, and a white beard under the chin
        m.Ellipsoid(new Vector3(0, -0.2f, 0.06f), new Vector3(0.13f, 0.13f, 0.11f), Red, 0, 0.02f);
        foreach (float s in new[] { -1f, 1f })
            m.Paint(m.Sphere(new Vector3(s * 0.05f, -0.24f, 0.17f), 0.025f, Hole, 0));
        m.Ellipsoid(new Vector3(0, -0.47f, -0.02f), new Vector3(0.09f, 0.14f, 0.07f), Rgb(236, 232, 220), 0, 0.02f, SurfaceMaterial.Fur);
        // Two horns sweeping up and back, tapering, and ribbons streaming from their roots
        var ribbons = new[] { Rgb(214, 48, 48), Rgb(240, 196, 60), Rgb(70, 160, 90), Rgb(70, 120, 210) };
        foreach (float s in new[] { -1f, 1f })
        {
            var points = new[] { new Vector3(s * 0.17f, 0.33f, -0.03f), new Vector3(s * 0.21f, 0.52f, -0.1f), new Vector3(s * 0.28f, 0.66f, -0.22f), new Vector3(s * 0.38f, 0.7f, -0.38f), new Vector3(s * 0.46f, 0.62f, -0.5f) };
            float[] radii = { 0.075f, 0.065f, 0.052f, 0.038f, 0.022f };
            for (int i = 0; i + 1 < points.Length; i++) m.Capsule(points[i], points[i + 1], radii[i], radii[i + 1], bone, 0, 0f, SurfaceMaterial.Shell);
            for (int r = 0; r < 2; r++)
            {
                var root = new Vector3(s * 0.21f, 0.52f, -0.1f);
                var end = new Vector3(s * (0.62f + 0.06f * r), 0.12f - 0.14f * r, -0.32f - 0.06f * r);
                m.Capsule(root, end, 0.03f, 0.022f, ribbons[(s < 0 ? 0 : 2) + r], 0, 0f, SurfaceMaterial.Cloth);
            }
        }
    }

    private static void Horse(SdfModel m)
    {
        var cream = Rgb(236, 226, 206);
        var mane = Rgb(40, 34, 40);
        // The long muzzle, its nostrils and a red bridle band across the nose
        m.Ellipsoid(new Vector3(0, -0.2f, 0.12f), new Vector3(0.17f, 0.2f, 0.19f), cream, 0, 0.03f);
        foreach (float s in new[] { -1f, 1f })
            m.Paint(m.Sphere(new Vector3(s * 0.065f, -0.31f, 0.27f), 0.03f, Hole, 0));
        m.Paint(m.Box(new Vector3(0, -0.06f, 0.1f), new Vector3(0.6f, 0.03f, 0.3f), 0.01f, Red, 0));
        // Two pointed ears with a dark inside
        foreach (float s in new[] { -1f, 1f })
        {
            m.Capsule(new Vector3(s * 0.2f, 0.36f, -0.08f), new Vector3(s * 0.28f, 0.62f, -0.12f), 0.075f, 0.018f, cream, 0, 0.02f);
            m.Paint(m.Ellipsoid(new Vector3(s * 0.22f, 0.46f, -0.03f), new Vector3(0.035f, 0.08f, 0.04f), Rgb(90, 64, 60), 0));
        }
        // The mane, arching up over its top and back
        var arch = new[] { new Vector3(0, 0.44f, -0.04f), new Vector3(0, 0.56f, -0.14f), new Vector3(0, 0.61f, -0.27f), new Vector3(0, 0.58f, -0.4f), new Vector3(0, 0.5f, -0.52f) };
        for (int i = 0; i < arch.Length; i++)
        {
            m.Sphere(arch[i], 0.085f - 0.008f * i, mane, 0, 0.04f, SurfaceMaterial.Hair);
            if (i + 1 < arch.Length) m.Capsule(arch[i], arch[i + 1], 0.06f - 0.006f * i, 0.054f - 0.006f * i, mane, 0, 0.02f, SurfaceMaterial.Hair);
        }
    }

    private static void Stag(SdfModel m)
    {
        var antler = Rgb(226, 206, 168);
        var tan = Rgb(176, 128, 84);
        var beads = new[] { Rgb(214, 48, 48), Rgb(240, 196, 60), Rgb(70, 160, 90) };
        // A pale muzzle and a dark nose
        m.Paint(m.Ellipsoid(new Vector3(0, -0.24f, 0.07f), new Vector3(0.17f, 0.13f, 0.12f), Rgb(236, 226, 206), 0));
        m.Ellipsoid(new Vector3(0, -0.15f, 0.08f), new Vector3(0.07f, 0.05f, 0.05f), Rgb(40, 28, 24), 0, 0.01f);
        foreach (float s in new[] { -1f, 1f })
        {
            // A leaf-shaped ear out to the side
            m.Capsule(new Vector3(s * 0.36f, 0.24f, -0.06f), new Vector3(s * 0.64f, 0.32f, -0.14f), 0.075f, 0.025f, tan, 0, 0.02f);
            // The antler's beam, up and back, and its three tines, a bead at each tip
            var beam = new[] { new Vector3(s * 0.15f, 0.35f, -0.05f), new Vector3(s * 0.28f, 0.66f, -0.16f), new Vector3(s * 0.4f, 0.9f, -0.3f), new Vector3(s * 0.46f, 1.08f, -0.44f) };
            float[] radii = { 0.05f, 0.042f, 0.034f, 0.026f };
            for (int i = 0; i + 1 < beam.Length; i++) m.Capsule(beam[i], beam[i + 1], radii[i], radii[i + 1], antler, 0, 0f, SurfaceMaterial.Shell);
            var tines = new[] { (beam[1], new Vector3(s * 0.12f, 0.86f, -0.16f)), (beam[2], new Vector3(s * 0.24f, 1.08f, -0.3f)), (beam[2], new Vector3(s * 0.6f, 1.0f, -0.28f)) };
            for (int t = 0; t < tines.Length; t++)
            {
                m.Capsule(tines[t].Item1, tines[t].Item2, 0.03f, 0.02f, antler, 0, 0f, SurfaceMaterial.Shell);
                m.Sphere(tines[t].Item2, 0.04f, beads[t], 0, 0f, SurfaceMaterial.Plastic);
            }
            m.Sphere(beam[^1], 0.04f, beads[(int)(s + 1) / 2], 0, 0f, SurfaceMaterial.Plastic);
        }
    }

    // ------------------------------------------------------------------ drawing

    /// <summary>
    /// Draws <paramref name="mask"/> on <paramref name="wearer"/>, which has just been drawn posed (its
    /// <see cref="PokeModel.Skin"/> is this frame's), with the same <paramref name="root"/> and in the same pass.
    /// Nothing while the masks are still being made.
    /// </summary>
    public static void Draw(RenderContext context, PokeModel wearer, string mask, Matrix4x4 root, CharacterPass pass)
    {
        Request();
        if (!Ready || !making!.Result.TryGetValue(mask, out var built)) return;
        if (built.Body == null)
        {
            built.Body = SkinnedModel.Upload(built.Mesh, 1);
            built.Outline = SkinnedModel.Upload(built.Shell, 1);
        }
        var fit = MaskFit.Of(wearer);
        if (fit.Bone < 0 || fit.Bone >= wearer.Skin.Length) return;
        One[0] = fit.Local * wearer.Skin[fit.Bone];
        switch (pass)
        {
            case CharacterPass.Depth:
                built.Body.Draw(context.DepthSkinned, One, root);
                break;
            case CharacterPass.Color:
                built.Body.Draw(context.ToonSkinned, One, root);
                break;
            case CharacterPass.Outline:
                context.Shaders.SetOutlineWidth(0f);
                Rlgl.DrawRenderBatchActive();
                Rlgl.EnableBackfaceCulling();
                Rlgl.SetCullFace(0);
                built.Outline!.Draw(context.OutlineSkinned, One, root);
                Rlgl.SetCullFace(1);
                break;
        }
    }
}
