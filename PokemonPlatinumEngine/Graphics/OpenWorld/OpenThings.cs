using System;
using System.Collections.Generic;
using System.Numerics;
using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>A thing's mesh and its outline's shell, and (once drawn) both on the GPU.</summary>
internal sealed class ThingModel
{
    public SdfMesh Mesh = new(), Shell = new();
    public SkinnedModel? Body, Outline;
}

/// <summary>A thing standing in an open map this frame: its model and where it stands.</summary>
internal readonly record struct OpenThingDraw(ThingModel Model, Matrix4x4 Root);

/// <summary>
/// Things that move about an open map and are neither a person nor a Pokémon (plan 46 · CP21; style guide, "Open world",
/// "Things that move"): the pony carts of Vasile's round-up. Each is sculpted with the SDF kit in metres (+z ahead, the
/// ground at nought) and meshed once in the background, as the Rotom Bike is, and drawn wherever a frame's
/// <see cref="OpenScene.Things"/> puts it. Sculpting, meshing and placing are GPU-free.
/// </summary>
internal static class OpenThings
{
    private static readonly Matrix4x4[] Skin = { Matrix4x4.Identity };

    /// <summary>A thing made once, in the background the first time it is asked for.</summary>
    private sealed class Made(Func<SdfModel> sculpt, float cell, float outline)
    {
        private readonly Lazy<ThingModel> model = new(() =>
        {
            var m = sculpt();
            return new ThingModel { Mesh = SdfCache.Get(m, cell), Shell = SdfCache.Get(m, cell * 1.25f, outline) };
        });
        private Task? building;

        /// <summary>The thing if it has been made; otherwise starts making it and gives null. Never waits.</summary>
        public ThingModel? TryGet()
        {
            if (model.IsValueCreated) return model.Value;
            building ??= Task.Run(() => model.Value);
            return null;
        }
    }

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static readonly Color Oak = Rgb(150, 104, 62), OakDark = Rgb(108, 72, 44), Iron = Rgb(78, 80, 90), Hay = Rgb(222, 184, 96), HayDark = Rgb(196, 152, 72),
        Red = Rgb(176, 52, 44), Wool = Rgb(232, 220, 196);

    private static Quaternion AlongX => Quaternion.CreateFromAxisAngle(Vector3.UnitZ, MathF.PI / 2f);

    // ------------------------------------------------------------------ the cart

    /// <summary>A cart wheel's radius, and how far out from the middle each stands, in metres.</summary>
    public const float CartWheel = 0.46f, CartTrack = 0.74f;

    private static readonly Made cartBody = new(CartModel, 1f / 48f, 0.014f), cartWheel = new(CartWheelModel, 1f / 60f, 0.014f);

    /// <summary>The cart over its axle (the origin on the ground under it): a bed of planks with hurdled sides, a load of hay, and two shafts to the pony.</summary>
    public static SdfModel CartModel()
    {
        var m = new SdfModel("pony cart") { ColorSharpness = 0.9f };
        const SurfaceMaterial wood = SurfaceMaterial.Default;
        // The bed and its frame
        m.Box(new Vector3(0, 0.66f, -0.05f), new Vector3(0.58f, 0.04f, 1.0f), 0.02f, Oak, 0, 0f, wood);
        foreach (float side in new[] { -1f, 1f })
        {
            m.Capsule(new Vector3(side * 0.42f, 0.60f, -1.05f), new Vector3(side * 0.42f, 0.60f, 1.0f), 0.05f, 0.05f, OakDark, 0, 0f, wood);
            // The shafts, up along the pony's sides
            m.Capsule(new Vector3(side * 0.42f, 0.60f, 0.95f), new Vector3(side * 0.36f, 0.82f, 2.55f), 0.036f, 0.028f, OakDark, 0, 0.02f, wood);
            // The hurdles: three stakes a side and two rails, leaning out
            foreach (float z in new[] { -0.95f, -0.05f, 0.85f })
                m.Capsule(new Vector3(side * 0.56f, 0.66f, z), new Vector3(side * 0.70f, 1.14f, z), 0.03f, 0.026f, OakDark, 0, 0f, wood);
            m.Capsule(new Vector3(side * 0.63f, 0.90f, -1.0f), new Vector3(side * 0.63f, 0.90f, 0.9f), 0.026f, 0.026f, Oak, 0, 0f, wood);
            m.Capsule(new Vector3(side * 0.70f, 1.12f, -1.0f), new Vector3(side * 0.70f, 1.12f, 0.9f), 0.028f, 0.028f, Red, 0, 0f, wood);
        }
        m.Capsule(new Vector3(-CartTrack, CartWheel, 0), new Vector3(CartTrack, CartWheel, 0), 0.045f, 0.045f, Iron, 0, 0f, SurfaceMaterial.Metal);
        m.Box(new Vector3(0, 0.55f, 0), new Vector3(0.40f, 0.09f, 0.08f), 0.02f, OakDark, 0, 0f, wood);
        // The load, and a blanket thrown over its front
        m.Ellipsoid(new Vector3(0, 1.02f, -0.12f), new Vector3(0.62f, 0.42f, 0.92f), Hay, 0, 0.05f, wood);
        m.Ellipsoid(new Vector3(0.18f, 1.24f, -0.38f), new Vector3(0.36f, 0.26f, 0.42f), HayDark, 0, 0.10f, wood);
        m.Ellipsoid(new Vector3(-0.16f, 1.20f, 0.14f), new Vector3(0.34f, 0.24f, 0.40f), Hay, 0, 0.10f, wood);
        m.Box(new Vector3(0, 0.98f, 0.80f), new Vector3(0.42f, 0.05f, 0.18f), 0.04f, Wool, 0, 0.02f, wood);
        return m;
    }

    /// <summary>A cart's wheel round its own axle (the x axis) at the origin: an iron tyre, a felloe, a hub and eight spokes.</summary>
    public static SdfModel CartWheelModel()
    {
        var m = new SdfModel("pony cart wheel") { ColorSharpness = 0.92f };
        m.Torus(Vector3.Zero, CartWheel - 0.03f, 0.03f, Iron, 0, 0f, SurfaceMaterial.Metal, AlongX);
        m.Torus(Vector3.Zero, CartWheel - 0.075f, 0.034f, Oak, 0, 0f, SurfaceMaterial.Default, AlongX);
        m.Cylinder(Vector3.Zero, 0.075f, 0.075f, 0.02f, OakDark, 0, 0f, SurfaceMaterial.Default, AlongX);
        for (int i = 0; i < 8; i++)
        {
            float a = i * MathF.Tau / 8f;
            m.Capsule(Vector3.Zero, new Vector3(0, MathF.Sin(a), MathF.Cos(a)) * (CartWheel - 0.08f), 0.022f, 0.019f, Oak, 0, 0f, SurfaceMaterial.Default);
        }
        return m;
    }

    /// <summary>
    /// A cart standing with its axle over <paramref name="wagon"/> and its shafts at <paramref name="pony"/>: turned to the
    /// pony and tipped by the ground between the two, its wheels turned by how far it has rolled. Nothing until it is made.
    /// </summary>
    public static void Cart(List<OpenThingDraw> into, Vector3 wagon, Vector3 pony, float rolled)
    {
        // (both asked for at once, so they are made together)
        var body = cartBody.TryGet();
        var wheel = cartWheel.TryGet();
        if (body == null || wheel == null) return;
        var way = pony - wagon;
        float level = MathF.Max(0.01f, MathF.Sqrt(way.X * way.X + way.Z * way.Z));
        // (+z ahead: a nose that goes up turns about −x)
        var root = Matrix4x4.CreateRotationX(-MathF.Atan2(way.Y, level)) * Matrix4x4.CreateRotationY(MathF.Atan2(way.X, way.Z)) * Matrix4x4.CreateTranslation(wagon);
        into.Add(new OpenThingDraw(body, root));
        var turn = Matrix4x4.CreateRotationX(rolled / CartWheel % MathF.Tau);
        foreach (float side in new[] { -1f, 1f })
            into.Add(new OpenThingDraw(wheel, turn * Matrix4x4.CreateTranslation(side * CartTrack, CartWheel, 0) * root));
    }

    // ------------------------------------------------------------------ drawing

    /// <summary>The frame's things in a pass, as the bike is drawn.</summary>
    public static void Draw(RenderContext context, IReadOnlyList<OpenThingDraw> things, CharacterPass pass)
    {
        void Each(Material mat, bool outline)
        {
            foreach (var thing in things)
            {
                var m = thing.Model;
                m.Body ??= SkinnedModel.Upload(m.Mesh, 1);
                m.Outline ??= SkinnedModel.Upload(m.Shell, 1);
                (outline ? m.Outline : m.Body)!.Draw(mat, Skin, thing.Root);
            }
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
