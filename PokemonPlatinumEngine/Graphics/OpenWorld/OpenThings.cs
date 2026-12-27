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
/// "Things that move"): the pony carts of Vasile's round-up, Viorica's sledge with the poles of its gates, and the coast's and the delta's (OpenThings.Delta.cs). Each is sculpted with the SDF kit in metres (+z ahead, the
/// ground at nought) and meshed once in the background, as the Rotom Bike is, and drawn wherever a frame's
/// <see cref="OpenScene.Things"/> puts it. Sculpting, meshing and placing are GPU-free.
/// </summary>
internal static partial class OpenThings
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

    // ------------------------------------------------------------------ the sledge

    /// <summary>How high the sledge's deck is, and where its rider kneels along it, in metres.</summary>
    public const float SledgeDeck = 0.29f, SledgeSeat = -0.12f;

    private static readonly Color Blue = Rgb(52, 108, 168), Rope = Rgb(206, 186, 142), Frost = Rgb(226, 240, 250);

    private static readonly Made sledge = new(SledgeModel, 1f / 96f, 0.012f), pole = new(() => PoleModel(false), 1f / 80f, 0.012f), lit = new(() => PoleModel(true), 1f / 80f, 0.012f);

    /// <summary>The sledge on its runners (the origin on the snow under its middle): two bent ash runners shod in iron, three posts a side, a slatted deck and a rope from its horns.</summary>
    public static SdfModel SledgeModel()
    {
        var m = new SdfModel("mountain sledge") { ColorSharpness = 0.92f };
        foreach (float side in new[] { -1f, 1f })
        {
            float x = side * 0.27f;
            // The runner: flat along the snow, bent up at the front into a horn
            var line = new[]
            {
                new Vector3(x, 0.045f, -0.68f), new Vector3(x, 0.035f, -0.2f), new Vector3(x, 0.035f, 0.36f), new Vector3(x, 0.08f, 0.60f),
                new Vector3(x, 0.20f, 0.76f), new Vector3(x, 0.36f, 0.78f), new Vector3(x, 0.44f, 0.70f)
            };
            for (int i = 1; i < line.Length; i++) m.Capsule(line[i - 1], line[i], 0.026f, 0.026f, Oak, 0, 0f);
            m.Capsule(new Vector3(x, 0.016f, -0.66f), new Vector3(x, 0.012f, 0.40f), 0.014f, 0.014f, Iron, 0, 0f, SurfaceMaterial.Metal);
            // The posts and the deck's rail
            foreach (float z in new[] { -0.52f, -0.08f, 0.36f })
                m.Capsule(new Vector3(x, 0.05f, z), new Vector3(side * 0.25f, 0.24f, z), 0.022f, 0.022f, OakDark, 0, 0f);
            m.Capsule(new Vector3(side * 0.25f, 0.245f, -0.66f), new Vector3(side * 0.25f, 0.245f, 0.52f), 0.024f, 0.024f, Blue, 0, 0f);
            m.Capsule(new Vector3(side * 0.25f, 0.245f, 0.52f), line[^1], 0.022f, 0.02f, Blue, 0, 0.01f);
        }
        foreach (float z in new[] { -0.52f, -0.08f, 0.36f })
            m.Capsule(new Vector3(-0.25f, 0.225f, z), new Vector3(0.25f, 0.225f, z), 0.02f, 0.02f, OakDark, 0, 0f);
        // Five slats along the deck, the middle one red
        for (int i = -2; i <= 2; i++)
            m.Box(new Vector3(i * 0.105f, 0.272f, -0.08f), new Vector3(0.043f, 0.014f, 0.58f), 0.010f, i == 0 ? Red : Oak, 0, 0f);
        // The bar between the horns, and the rope from them to the rider's hand
        m.Capsule(new Vector3(-0.27f, 0.43f, 0.71f), new Vector3(0.27f, 0.43f, 0.71f), 0.02f, 0.02f, OakDark, 0, 0f);
        var hand = new Vector3(0, 0.62f, 0.34f);
        foreach (float side in new[] { -1f, 1f })
            m.Capsule(new Vector3(side * 0.22f, 0.44f, 0.71f), hand, 0.012f, 0.012f, Rope, 0, 0f);
        return m;
    }

    /// <summary>A gate's pole: an ash pole ringed in blue and white with a lantern hung at its head, alight on the gate that is next.</summary>
    public static SdfModel PoleModel(bool alight)
    {
        var m = new SdfModel(alight ? "sledge gate pole, lit" : "sledge gate pole") { ColorSharpness = 0.95f };
        for (int i = 0; i < 6; i++)
            m.Capsule(new Vector3(0, i * 0.32f, 0), new Vector3(0, (i + 1) * 0.32f, 0), 0.04f, 0.04f, i % 2 == 0 ? Blue : Frost, 0, 0f);
        m.Sphere(new Vector3(0, 0.02f, 0), 0.11f, Frost, 0, 0.03f);
        m.Cylinder(new Vector3(0, 2.18f, 0), 0.13f, 0.02f, 0.012f, Iron, 0, 0f, SurfaceMaterial.Metal);
        m.Cylinder(new Vector3(0, 1.92f, 0), 0.12f, 0.02f, 0.012f, Iron, 0, 0f, SurfaceMaterial.Metal);
        m.Sphere(new Vector3(0, 2.05f, 0), alight ? 0.12f : 0.10f, alight ? Rgb(255, 196, 92) : Rgb(70, 76, 92), 0, 0f, alight ? SurfaceMaterial.Glow : SurfaceMaterial.Plastic);
        return m;
    }

    /// <summary>The sledge at its root; nothing until it is made.</summary>
    public static void Sledge(List<OpenThingDraw> into, Matrix4x4 root)
    {
        if (sledge.TryGet() is { } made) into.Add(new OpenThingDraw(made, root));
    }

    /// <summary>A gate's pole standing at a place; nothing until it is made.</summary>
    public static void GatePole(List<OpenThingDraw> into, Vector3 at, float yaw, bool lit)
    {
        var plain = pole.TryGet();
        var bright = OpenThings.lit.TryGet();
        if ((lit ? bright : plain) is { } made) into.Add(new OpenThingDraw(made, Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(at)));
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
