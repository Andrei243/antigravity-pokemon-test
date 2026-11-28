using System;
using System.Numerics;
using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>The Rotom Bike's pieces, meshed and (once drawn) on the GPU.</summary>
internal sealed class BikeModel
{
    public SdfMesh Frame = new(), Wheel = new(), Saddle = new(), Kit = new();
    public SdfMesh FrameShell = new(), WheelShell = new(), SaddleShell = new(), KitShell = new();
    public SkinnedModel? FrameBody, WheelBody, SaddleBody, KitBody, FrameOutline, WheelOutline, SaddleOutline, KitOutline;
    public bool Uploaded;
}

/// <summary>Where the bike's pieces stand this frame: the frame's root, the two wheels' and the saddle's, and whether its water kit shows.</summary>
internal readonly record struct OpenBikeDraw(BikeModel Model, Matrix4x4 Root, Matrix4x4 Front, Matrix4x4 Back, Matrix4x4 Saddle, bool Kit);

/// <summary>
/// The Rotom Bike in 3D (Galar's, plan 30's <c>RotomBike</c> mode; style guide, "Open world", "The Rotom Bike"): a
/// challenger's step-through bike of our own design, sculpted with the SDF kit in metres (+z ahead, the ground at
/// nought) and meshed once in the background like the ball; its wheels and its saddle are pieces of their own, so the
/// wheels turn and the saddle stands under whoever rides. Sculpting and meshing are GPU-free.
/// </summary>
internal static class RotomBikeArt
{
    /// <summary>The wheels' radius and where their axles are along the bike.</summary>
    public const float WheelRadius = 0.33f, FrontAxle = 0.52f, BackAxle = -0.53f;

    /// <summary>The crank's middle: where a Bicycle rider's feet turn.</summary>
    public static readonly Vector3 Crank = new(0, 0.30f, -0.04f);

    /// <summary>How deep the water kit's floats sit in the water, metres.</summary>
    public const float FloatDraught = 0.12f;

    /// <summary>How far the floats' undersides stand under the axles.</summary>
    public const float FloatsUnderAxle = 0.10f;

    /// <summary>The distance ridden for a whole turn of the crank, metres.</summary>
    public const double CrankStride = 2.2;

    /// <summary>The distance a whole turn of a wheel rides, metres.</summary>
    public static float Girth => MathF.Tau * WheelRadius;

    private const float Cell = 1f / 110f;
    private const float OutlineWidth = 0.012f;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    public static readonly Color Teal = Rgb(30, 122, 120), Coral = Rgb(232, 96, 60), Cream = Rgb(236, 226, 200),
        Amber = Rgb(255, 186, 72), Tyre = Rgb(38, 38, 44), Rim = Rgb(190, 196, 206), Steel = Rgb(120, 126, 138), Brown = Rgb(76, 54, 44),
        Turbine = Rgb(64, 68, 80);

    private static readonly Matrix4x4[] Skin = { Matrix4x4.Identity };
    private static readonly Lazy<BikeModel> model = new(Build);
    private static Task? building;

    /// <summary>The bike if it has been made; otherwise starts making it in the background and gives null. Never waits.</summary>
    public static BikeModel? TryGet()
    {
        if (model.IsValueCreated) return model.Value;
        building ??= Task.Run(() => model.Value);
        return null;
    }

    /// <summary>The bike made now (a tool's), waiting for a build in progress.</summary>
    public static BikeModel Get() => model.Value;

    // ------------------------------------------------------------------ sculpting

    private static Quaternion AlongX => Quaternion.CreateFromAxisAngle(Vector3.UnitZ, MathF.PI / 2f);

    /// <summary>The frame: the tubes, the fork, the bars and their lamp, the mudguards, the chain guard, the battery case and the crank's hub.</summary>
    public static SdfModel FrameModel()
    {
        var m = new SdfModel("rotom bike frame") { ColorSharpness = 0.9f };
        const SurfaceMaterial paint = SurfaceMaterial.Plastic, metal = SurfaceMaterial.Metal;
        var back = new Vector3(0, WheelRadius, BackAxle);
        var front = new Vector3(0, WheelRadius, FrontAxle);
        var seatTop = new Vector3(0, 0.80f, -0.24f);
        var head = new Vector3(0, 0.86f, 0.36f);
        var headLow = new Vector3(0, 0.66f, 0.42f);
        // The step-through's down tube from the head to the crank, low and curved, and the seat tube up from the crank
        m.Capsule(headLow, new Vector3(0, 0.36f, 0.10f), 0.032f, 0.034f, Teal, 0, 0.02f, paint);
        m.Capsule(new Vector3(0, 0.36f, 0.10f), Crank, 0.034f, 0.036f, Teal, 0, 0.02f, paint);
        m.Capsule(Crank, seatTop, 0.034f, 0.028f, Teal, 0, 0.02f, paint);
        // The head tube, and the fork down to the front axle
        m.Capsule(head, headLow, 0.034f, 0.034f, Teal, 0, 0.02f, paint);
        foreach (float side in new[] { -1f, 1f })
        {
            m.Capsule(headLow + new Vector3(side * 0.05f, 0, 0), front + new Vector3(side * 0.05f, 0, 0), 0.018f, 0.014f, Teal, 0, 0.01f, paint);
            // The chain stays and the seat stays to the back axle
            m.Capsule(Crank + new Vector3(side * 0.04f, 0, 0), back + new Vector3(side * 0.05f, 0, 0), 0.016f, 0.014f, Teal, 0, 0.01f, paint);
            m.Capsule(seatTop + new Vector3(side * 0.03f, -0.08f, 0), back + new Vector3(side * 0.05f, 0, 0), 0.015f, 0.013f, Teal, 0, 0.01f, paint);
            // The axles' nuts
            m.Sphere(back + new Vector3(side * 0.06f, 0, 0), 0.022f, Steel, 0, 0f, metal);
            m.Sphere(front + new Vector3(side * 0.06f, 0, 0), 0.022f, Steel, 0, 0f, metal);
        }
        // The bars: a stem up from the head and a bar across, its grips dark
        var stemTop = new Vector3(0, 0.98f, 0.33f);
        m.Capsule(head, stemTop, 0.02f, 0.02f, Steel, 0, 0.01f, metal);
        m.Capsule(stemTop + new Vector3(-0.26f, 0.02f, -0.06f), stemTop + new Vector3(0.26f, 0.02f, -0.06f), 0.016f, 0.016f, Steel, 0, 0.02f, metal);
        foreach (float side in new[] { -1f, 1f })
            m.Capsule(stemTop + new Vector3(side * 0.2f, 0.02f, -0.06f), stemTop + new Vector3(side * 0.28f, 0.02f, -0.07f), 0.022f, 0.022f, Brown, 0, 0f, SurfaceMaterial.Leather);
        // The lamp ahead of the bars, amber and of its own light
        m.Cylinder(new Vector3(0, 0.88f, 0.44f), 0.05f, 0.035f, 0.015f, Cream, 0, 0f, paint, Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2f));
        m.Sphere(new Vector3(0, 0.88f, 0.475f), 0.036f, Amber, 0, 0f, SurfaceMaterial.Glow);
        // The mudguards: arcs over each wheel, a little wider than the tyre
        foreach (var axle in new[] { back, front })
        {
            m.Torus(axle, WheelRadius + 0.05f, 0.045f, Coral, 0, 0f, paint, AlongX);
            // cut to the upper part and to a strip across the wheel
            m.Box(axle + new Vector3(0, -0.22f, 0), new Vector3(0.3f, 0.3f, 0.6f), 0f, Coral, 0, op: SdfOp.Cut);
            m.Box(axle + new Vector3(0.3f, 0, 0), new Vector3(0.25f, 0.6f, 0.6f), 0f, Coral, 0, op: SdfOp.Cut);
            m.Box(axle + new Vector3(-0.3f, 0, 0), new Vector3(0.25f, 0.6f, 0.6f), 0f, Coral, 0, op: SdfOp.Cut);
        }
        // The battery case behind the seat tube, cream, and the chain guard over the crank, coral
        m.Box(new Vector3(0, 0.56f, -0.30f), new Vector3(0.07f, 0.09f, 0.16f), 0.035f, Cream, 0, 0.01f, paint,
            Quaternion.CreateFromAxisAngle(Vector3.UnitX, -0.45f));
        m.Box(new Vector3(0.05f, 0.30f, -0.22f), new Vector3(0.012f, 0.06f, 0.26f), 0.012f, Coral, 0, 0f, paint);
        // The crank's hub and its two arms (the pedals are under the rider's feet)
        m.Cylinder(Crank, 0.05f, 0.05f, 0.01f, Steel, 0, 0f, metal, AlongX);
        return m;
    }

    /// <summary>A wheel round its own axle (the x axis) at the origin: a tyre, a rim and six spokes.</summary>
    public static SdfModel WheelModel()
    {
        var m = new SdfModel("rotom bike wheel") { ColorSharpness = 0.92f };
        m.Torus(Vector3.Zero, WheelRadius - 0.035f, 0.035f, Tyre, 0, 0f, SurfaceMaterial.Leather, AlongX);
        m.Torus(Vector3.Zero, WheelRadius - 0.07f, 0.016f, Rim, 0, 0.01f, SurfaceMaterial.Metal, AlongX);
        m.Cylinder(Vector3.Zero, 0.035f, 0.045f, 0.01f, Rim, 0, 0f, SurfaceMaterial.Metal, AlongX);
        for (int i = 0; i < 6; i++)
        {
            float a = i * MathF.Tau / 6f;
            var to = new Vector3(0, MathF.Sin(a), MathF.Cos(a)) * (WheelRadius - 0.075f);
            m.Capsule(Vector3.Zero, to, 0.009f, 0.009f, Rim, 0, 0.005f, SurfaceMaterial.Metal);
        }
        return m;
    }

    /// <summary>The saddle on its post, the saddle's top at the origin and the post running 0.6 m down (into the frame however high it stands).</summary>
    public static SdfModel SaddleModel()
    {
        var m = new SdfModel("rotom bike saddle") { ColorSharpness = 0.9f };
        m.Ellipsoid(new Vector3(0, -0.035f, -0.02f), new Vector3(0.09f, 0.035f, 0.14f), Brown, 0, 0f, SurfaceMaterial.Leather);
        m.Capsule(new Vector3(0, -0.05f, -0.02f), new Vector3(0, -0.6f, 0.06f), 0.016f, 0.016f, Steel, 0, 0.01f, SurfaceMaterial.Metal);
        return m;
    }

    /// <summary>The water kit: two floats along the wheels' sides at the axles, and a turbine behind the saddle.</summary>
    public static SdfModel KitModel()
    {
        var m = new SdfModel("rotom bike water kit") { ColorSharpness = 0.9f };
        foreach (float side in new[] { -1f, 1f })
        {
            m.Capsule(new Vector3(side * 0.24f, WheelRadius - FloatsUnderAxle + 0.06f, BackAxle - 0.12f),
                new Vector3(side * 0.24f, WheelRadius - FloatsUnderAxle + 0.06f, FrontAxle + 0.12f), 0.06f, 0.05f, Cream, 0, 0f, SurfaceMaterial.Plastic);
            // and its strut to the frame
            m.Capsule(new Vector3(side * 0.24f, WheelRadius - 0.02f, -0.04f), new Vector3(side * 0.04f, 0.36f, -0.04f), 0.014f, 0.014f, Steel, 0, 0.005f, SurfaceMaterial.Metal);
        }
        // The turbine: a short drum on the carrier behind the saddle, its mouth back
        m.Cylinder(new Vector3(0, 0.74f, -0.48f), 0.075f, 0.09f, 0.02f, Turbine, 0, 0f, SurfaceMaterial.Metal,
            Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2f));
        m.Cylinder(new Vector3(0, 0.74f, -0.58f), 0.05f, 0.02f, 0.005f, Coral, 0, 0f, SurfaceMaterial.Plastic,
            Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2f));
        m.Capsule(new Vector3(0, 0.74f, -0.40f), new Vector3(0, 0.62f, -0.30f), 0.014f, 0.014f, Steel, 0, 0.005f, SurfaceMaterial.Metal);
        return m;
    }

    /// <summary>Sculpts and meshes every piece and its outline shell (no GPU calls).</summary>
    internal static BikeModel Build()
    {
        var frame = FrameModel();
        var wheel = WheelModel();
        var saddle = SaddleModel();
        var kit = KitModel();
        return new BikeModel
        {
            Frame = SdfCache.Get(frame, Cell), FrameShell = SdfCache.Get(frame, Cell * 1.25f, OutlineWidth),
            Wheel = SdfCache.Get(wheel, Cell), WheelShell = SdfCache.Get(wheel, Cell * 1.25f, OutlineWidth),
            Saddle = SdfCache.Get(saddle, Cell), SaddleShell = SdfCache.Get(saddle, Cell * 1.25f, OutlineWidth),
            Kit = SdfCache.Get(kit, Cell), KitShell = SdfCache.Get(kit, Cell * 1.25f, OutlineWidth)
        };
    }

    // ------------------------------------------------------------------ placing

    /// <summary>
    /// Where the bike's pieces stand: its root at <paramref name="feet"/> turned by <paramref name="yaw"/> and raised by
    /// <paramref name="lift"/>, the wheels turned by the distance ridden, and the saddle's top at <paramref name="saddle"/>
    /// (the rider's hips, in the bike's own space).
    /// </summary>
    public static OpenBikeDraw Place(BikeModel m, Vector3 feet, float yaw, float lift, double ridden, Vector3 saddle, bool kit)
    {
        var root = Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(feet + new Vector3(0, lift, 0));
        // A wheel rolling ahead turns over its top toward +z: about +x
        float turn = (float)(ridden % Girth / Girth) * MathF.Tau;
        var spin = Matrix4x4.CreateRotationX(turn);
        var front = spin * Matrix4x4.CreateTranslation(0, WheelRadius, FrontAxle) * root;
        var back = spin * Matrix4x4.CreateTranslation(0, WheelRadius, BackAxle) * root;
        var seat = Matrix4x4.CreateTranslation(saddle) * root;
        return new OpenBikeDraw(m, root, front, back, seat, kit);
    }

    // ------------------------------------------------------------------ drawing

    private static void EnsureUploaded(BikeModel m)
    {
        if (m.Uploaded) return;
        m.FrameBody = SkinnedModel.Upload(m.Frame, 1);
        m.WheelBody = SkinnedModel.Upload(m.Wheel, 1);
        m.SaddleBody = SkinnedModel.Upload(m.Saddle, 1);
        m.KitBody = SkinnedModel.Upload(m.Kit, 1);
        m.FrameOutline = SkinnedModel.Upload(m.FrameShell, 1);
        m.WheelOutline = SkinnedModel.Upload(m.WheelShell, 1);
        m.SaddleOutline = SkinnedModel.Upload(m.SaddleShell, 1);
        m.KitOutline = SkinnedModel.Upload(m.KitShell, 1);
        m.Uploaded = true;
    }

    /// <summary>The bike in a pass, as the ball is drawn.</summary>
    public static void Draw(RenderContext context, OpenBikeDraw bike, CharacterPass pass)
    {
        var m = bike.Model;
        EnsureUploaded(m);
        void Each(Material mat, bool outline)
        {
            (outline ? m.FrameOutline : m.FrameBody)!.Draw(mat, Skin, bike.Root);
            (outline ? m.WheelOutline : m.WheelBody)!.Draw(mat, Skin, bike.Front);
            (outline ? m.WheelOutline : m.WheelBody)!.Draw(mat, Skin, bike.Back);
            (outline ? m.SaddleOutline : m.SaddleBody)!.Draw(mat, Skin, bike.Saddle);
            if (bike.Kit) (outline ? m.KitOutline : m.KitBody)!.Draw(mat, Skin, bike.Root);
        }
        switch (pass)
        {
            case CharacterPass.Depth: Each(context.DepthSkinned, false); break;
            case CharacterPass.Color: Each(context.ToonSkinned, false); break;
            case CharacterPass.Outline:
                context.Shaders.SetOutlineWidth(0f);
                Rlgl.DrawRenderBatchActive();
                Rlgl.EnableBackfaceCulling();
                Rlgl.SetCullFace(0);
                Each(context.OutlineSkinned, true);
                Rlgl.SetCullFace(1);
                break;
        }
    }
}
