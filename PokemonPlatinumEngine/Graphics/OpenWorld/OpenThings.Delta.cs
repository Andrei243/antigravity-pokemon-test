using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The coast's and the delta's things that move (plan 46 · CP19; style guide, "The trials in the open"): Nicoleta's skiff,
/// its sail and the course's buoys; Pavel's wing, the bells that hang on the reed towers, the pennon on the tower that is
/// next and the birds that circle in the warm air. All ours, sculpted as the carts and the sledge are.
/// </summary>
internal static partial class OpenThings
{
    // ------------------------------------------------------------------ the skiff

    /// <summary>The skiff's thwart and its sailor's place on it: how high its seat is and where along the boat, in metres (nought is the water).</summary>
    public const float SkiffSeat = 0.34f, SkiffSailor = -0.95f;

    /// <summary>Where the skiff's mast stands along it, in metres.</summary>
    private const float SkiffMast = 0.62f;

    private static readonly Color HullBlue = Rgb(38, 92, 150), HullWhite = Rgb(238, 236, 226), Canvas = Rgb(240, 226, 196), CanvasRed = Rgb(190, 58, 48),
        BuoyRed = Rgb(206, 54, 44), Lamp = Rgb(255, 206, 104), LampOut = Rgb(74, 78, 90), Foam = Rgb(206, 228, 240);

    private static readonly Made skiff = new(SkiffModel, 1f / 30f, 0.016f), sail = new(SailModel, 1f / 32f, 0.012f), foam = new(FoamModel, 1f / 28f, 0.001f),
        buoy = new(() => BuoyModel(false), 1f / 38f, 0.016f), buoyLit = new(() => BuoyModel(true), 1f / 38f, 0.016f);

    /// <summary>Half the skiff's beam and its rail's height at a place along it (−1 the stern, 1 the bow).</summary>
    private static (float Beam, float Rail) SkiffAt(float t)
    {
        float beam = t < 0 ? 0.74f - 0.16f * t * t : 0.74f * MathF.Pow(MathF.Max(0f, 1f - t * t), 0.62f) + 0.03f;
        return (beam, 0.46f + 0.20f * MathF.Max(0f, t) * MathF.Max(0f, t) + 0.05f * t * t);
    }

    /// <summary>The skiff afloat (the origin on the water at its middle): a clinker hull in blue under a white strake and a red rail, a floor of boards, three thwarts, its mast's step and a tiller.</summary>
    public static SdfModel SkiffModel()
    {
        var m = new SdfModel("harbour skiff") { ColorSharpness = 0.92f };
        const int stations = 13;
        const float half = 2.15f;
        // The planks, a strake at a time, from the stern to the bow
        for (int i = 0; i + 1 < stations; i++)
        {
            float t0 = -1f + 2f * i / (stations - 1), t1 = -1f + 2f * (i + 1) / (stations - 1);
            var (b0, r0) = SkiffAt(t0);
            var (b1, r1) = SkiffAt(t1);
            foreach (float s in new[] { -1f, 1f })
                for (int k = 0; k < 10; k++)
                {
                    // (round of section: narrow at the keel, full at the water, a little flare over it)
                    float u = k / 9f, w = MathF.Sin((0.18f + 0.82f * u) * MathF.PI / 2f);
                    float y0 = -0.26f + (r0 + 0.26f) * u, y1 = -0.26f + (r1 + 0.26f) * u;
                    var tone = k == 9 ? Red : k >= 7 ? HullWhite : HullBlue;
                    m.Capsule(new Vector3(s * b0 * w, y0, t0 * half), new Vector3(s * b1 * w, y1, t1 * half), k == 9 ? 0.046f : 0.050f, k == 9 ? 0.046f : 0.050f, tone, 0, k == 9 ? 0f : 0.03f);
                }
        }
        // The transom, the floor and the thwarts
        m.Box(new Vector3(0, 0.14f, -half - 0.055f), new Vector3(0.60f, 0.36f, 0.05f), 0.03f, Oak, 0, 0f);
        for (int i = -3; i <= 3; i++)
            m.Box(new Vector3(i * 0.15f, 0.02f, -0.25f), new Vector3(0.066f, 0.05f, 1.72f - MathF.Abs(i) * 0.10f), 0.015f, i % 2 == 0 ? Oak : OakDark, 0, 0f);
        foreach (float z in new[] { SkiffSailor, 0.05f, 1.05f })
        {
            var (b, _) = SkiffAt(z / half);
            m.Box(new Vector3(0, SkiffSeat - 0.03f, z), new Vector3(b - 0.03f, 0.028f, 0.15f), 0.014f, Oak, 0, 0f);
        }
        m.Capsule(new Vector3(0, -0.28f, half - 0.12f), new Vector3(0, 0.40f, half + 0.02f), 0.075f, 0.075f, OakDark, 0, 0.02f);
        m.Capsule(new Vector3(0, 0.40f, half + 0.02f), new Vector3(0, 0.90f, half + 0.12f), 0.075f, 0.045f, OakDark, 0, 0.02f);
        // The rudder behind the transom and its tiller to the sailor's hand
        m.Box(new Vector3(0, 0.08f, -half - 0.20f), new Vector3(0.022f, 0.42f, 0.11f), 0.02f, OakDark, 0, 0f);
        m.Capsule(new Vector3(0, 0.56f, -half - 0.18f), new Vector3(0.10f, 0.60f, SkiffSailor - 0.42f), 0.026f, 0.022f, OakDark, 0, 0f);
        return m;
    }

    /// <summary>The skiff's sail about its mast (the y axis, the origin at the mast's foot): a mast and a boom, and a cream sail with a red band bellied a little to one side.</summary>
    public static SdfModel SailModel()
    {
        var m = new SdfModel("harbour skiff's sail") { ColorSharpness = 0.95f };
        const float top = 3.2f, foot = 1.02f, boom = 1.9f;
        m.Capsule(new Vector3(0, 0.05f, 0), new Vector3(0, top + 0.12f, 0), 0.046f, 0.03f, OakDark, 0, 0f);
        m.Capsule(new Vector3(0, foot - 0.05f, 0.06f), new Vector3(0, foot, -boom - 0.05f), 0.032f, 0.026f, OakDark, 0, 0f);
        // The cloth in rows close enough to melt into one, narrower as they rise, bellied to +x
        const int rows = 31;
        for (int i = 0; i < rows; i++)
        {
            float u = i / (rows - 1f), y = foot + 0.10f + (top - foot - 0.2f) * u, length = boom * (1f - u) * 0.98f + 0.10f;
            float belly = 0.20f * MathF.Sin(MathF.PI * MathF.Min(1f, 0.18f + u * 0.9f));
            var tone = i is >= 8 and <= 12 ? CanvasRed : Canvas;
            const int parts = 5;
            for (int k = 0; k < parts; k++)
            {
                float z0 = -0.03f - length * k / parts, z1 = -0.03f - length * (k + 1) / parts;
                float x0 = belly * MathF.Sin(MathF.PI * k / parts), x1 = belly * MathF.Sin(MathF.PI * (k + 1) / parts);
                m.Capsule(new Vector3(x0, y, z0), new Vector3(x1, y, z1), 0.052f, 0.052f, tone, 0, 0.045f);
            }
        }
        // A little pennant at the masthead
        m.Capsule(new Vector3(0, top + 0.08f, 0), new Vector3(0.05f, top + 0.06f, -0.42f), 0.05f, 0.012f, CanvasRed, 0, 0f);
        return m;
    }

    /// <summary>The water a hull throws up as it goes: a curl either side of the bow and the wash behind it, flat on the water.</summary>
    public static SdfModel FoamModel()
    {
        var m = new SdfModel("a bow wave") { ColorSharpness = 0.9f };
        // The wash behind: flecks thinning out down a widening way
        for (int i = 0; i < 40; i++)
        {
            float u = (i + 0.5f) / 40f, side = i % 2 == 0 ? 1f : -1f, own = MathF.Abs(MathF.Sin(i * 12.9898f) * 43758.5453f) % 1f;
            m.Ellipsoid(new Vector3(side * (0.08f + 0.35f * u + (0.42f + 0.35f * u) * own), 0f, -2.35f - 2.4f * u), new Vector3(0.075f * (1.1f - u) + 0.018f, 0.022f, 0.12f * (1.1f - u) + 0.03f), Foam, 0, 0.01f);
        }
        foreach (float s in new[] { -1f, 1f })
        {
            var line = new[] { new Vector3(s * 0.10f, 0.05f, 2.28f), new Vector3(s * 0.58f, 0.09f, 1.55f), new Vector3(s * 0.92f, 0.05f, 0.6f), new Vector3(s * 1.02f, 0.0f, -0.3f) };
            float[] thick = { 0.06f, 0.13f, 0.09f, 0.03f };
            for (int i = 1; i < line.Length; i++) m.Capsule(line[i - 1], line[i], thick[i - 1], thick[i], Foam, 0, 0.03f);
            for (int i = 0; i < 9; i++)
            {
                float u = i / 8f, own = MathF.Abs(MathF.Sin(i * 78.233f + s) * 12543.123f) % 1f;
                m.Ellipsoid(new Vector3(s * (1.04f + 0.42f * u + 0.08f * own), -0.005f, -0.55f - 1.9f * u), new Vector3(0.09f * (1.2f - u), 0.028f, 0.17f * (1.2f - u) + 0.04f), Foam, 0, 0.02f);
            }
        }
        return m;
    }

    /// <summary>
    /// A buoy of the course (the origin on the water, its arrow along +x): a red float with a white band, an iron frame, a
    /// lamp in it, alight on the buoy that is next, and over all an arrow as long as a man is tall, white, or shining amber on the lit one.
    /// </summary>
    public static SdfModel BuoyModel(bool alight)
    {
        var m = new SdfModel(alight ? "course buoy, lit" : "course buoy") { ColorSharpness = 0.95f };
        m.Cylinder(new Vector3(0, 0.02f, 0), 0.64f, 0.26f, 0.08f, BuoyRed, 0, 0f);
        m.Cylinder(new Vector3(0, 0.26f, 0), 0.50f, 0.07f, 0.03f, HullWhite, 0, 0f);
        m.Cylinder(new Vector3(0, 0.42f, 0), 0.42f, 0.12f, 0.05f, BuoyRed, 0, 0f);
        for (int i = 0; i < 4; i++)
        {
            float a = MathF.Tau * (i + 0.5f) / 4f;
            var foot = new Vector3(MathF.Sin(a) * 0.36f, 0.5f, MathF.Cos(a) * 0.36f);
            m.Capsule(foot, new Vector3(MathF.Sin(a) * 0.13f, 1.72f, MathF.Cos(a) * 0.13f), 0.032f, 0.028f, Iron, 0, 0f, SurfaceMaterial.Metal);
        }
        m.Torus(new Vector3(0, 1.05f, 0), 0.25f, 0.024f, Iron, 0, 0f, SurfaceMaterial.Metal);
        m.Sphere(new Vector3(0, 1.34f, 0), alight ? 0.20f : 0.16f, alight ? Lamp : LampOut, 0, 0f, alight ? SurfaceMaterial.Glow : SurfaceMaterial.Plastic);
        // The arrow
        var tone = alight ? Rgb(255, 146, 38) : Rgb(228, 224, 212);
        var shine = alight ? SurfaceMaterial.Glow : SurfaceMaterial.Default;
        m.Cylinder(new Vector3(0, 1.80f, 0), 0.10f, 0.06f, 0.02f, Iron, 0, 0f, SurfaceMaterial.Metal);
        const float y = 2.16f, tip = 0.98f;
        m.Capsule(new Vector3(-0.72f, y, 0), new Vector3(tip - 0.06f, y, 0), 0.085f, 0.085f, tone, 0, 0f, shine);
        foreach (float s in new[] { -1f, 1f }) m.Capsule(new Vector3(tip, y, 0), new Vector3(tip - 0.46f, y + s * 0.38f, 0), 0.085f, 0.085f, tone, 0, 0f, shine);
        return m;
    }

    /// <summary>The skiff under sail at its root (the water at its middle), its sail out by <paramref name="sheet"/> (radians) and the foam by its speed (0 to 1).</summary>
    public static void Skiff(List<OpenThingDraw> into, Matrix4x4 root, Matrix4x4 level, float sheet, float speed)
    {
        var hull = skiff.TryGet();
        var cloth = sail.TryGet();
        var wash = foam.TryGet();
        if (hull != null) into.Add(new OpenThingDraw(hull, root));
        // (bellied to the side the boom is out on)
        if (cloth != null) into.Add(new OpenThingDraw(cloth, Matrix4x4.CreateRotationY(sheet) * Matrix4x4.CreateTranslation(0, 0.02f, SkiffMast) * root));
        if (wash != null && speed > 0.12f) into.Add(new OpenThingDraw(wash, Matrix4x4.CreateScale(0.7f + 0.3f * speed, speed, 0.55f + 0.45f * speed) * level));
    }

    /// <summary>A buoy afloat, its arrow pointing along <paramref name="arrow"/>, rocked by the time.</summary>
    public static void Buoy(List<OpenThingDraw> into, Vector3 at, Vector2 arrow, bool lit, double time)
    {
        var plain = buoy.TryGet();
        var bright = buoyLit.TryGet();
        if ((lit ? bright : plain) is not { } made) return;
        float t = (float)(time % 3600.0), own = at.X * 0.7f + at.Z * 1.3f;
        var rock = Matrix4x4.CreateRotationX(0.05f * MathF.Sin(t * 1.3f + own)) * Matrix4x4.CreateRotationZ(0.06f * MathF.Sin(t * 1.7f + own * 1.9f));
        // (its +x turned along the arrow: a turn about y takes +x to (cos, 0, −sin))
        into.Add(new OpenThingDraw(made, rock * Matrix4x4.CreateRotationY(MathF.Atan2(-arrow.Y, arrow.X)) * Matrix4x4.CreateTranslation(at + new Vector3(0, 0.05f * MathF.Sin(t * 1.1f + own), 0))));
    }

    // ------------------------------------------------------------------ the wing, the bells and the birds

    private static readonly Color ReedGold = Rgb(214, 186, 112), ReedBrown = Rgb(150, 118, 66), Linen = Rgb(226, 212, 180), BellBrass = Rgb(206, 158, 66),
        BirdWhite = Rgb(246, 244, 238), BirdBlack = Rgb(44, 46, 54), Bill = Rgb(240, 164, 64);

    private static readonly Made wing = new(WingModel, 1f / 32f, 0.014f), bell = new(BellModel, 1f / 90f, 0.010f), pennon = new(PennonModel, 1f / 44f, 0.012f), bird = new(BirdModel, 1f / 48f, 0.010f);

    /// <summary>Pavel's wing over its flier (the origin at the flier's shoulders, +z ahead): two swept reed spars, ribs of split reed, linen stretched over them with a red border, and the bar and straps the flier hangs in.</summary>
    public static SdfModel WingModel()
    {
        var m = new SdfModel("reed wing") { ColorSharpness = 0.94f };
        var nose = new Vector3(0, 0.62f, 1.05f);
        foreach (float s in new[] { -1f, 1f })
        {
            var tip = new Vector3(s * 2.75f, 0.74f, -0.55f);
            m.Capsule(nose, tip, 0.045f, 0.03f, ReedGold, 0, 0f);
            // The cloth: ribs from the leading spar back, each a flat band, close enough to be one
            const int ribs = 34;
            for (int i = 0; i <= ribs; i++)
            {
                float u = i / (float)ribs;
                var front = Vector3.Lerp(nose, tip, u);
                float back = -0.95f + 0.20f * u + 0.12f * MathF.Abs(MathF.Sin(u * MathF.PI * 5f));
                var end = new Vector3(front.X * 0.985f, front.Y - 0.05f + 0.09f * MathF.Sin(MathF.PI * u), MathF.Min(back, front.Z - 0.12f));
                var tone = i >= ribs - 2 || i is 12 or 13 ? CanvasRed : Linen;
                m.Capsule(front, end, 0.056f, 0.046f, tone, 0, 0.045f);
                if (i % 7 == 4) m.Capsule(front - new Vector3(0, 0.05f, 0), end - new Vector3(0, 0.045f, 0), 0.022f, 0.018f, ReedBrown, 0, 0f);
            }
        }
        // The keel, the king post and the frame with its bar under the hands
        m.Capsule(nose, new Vector3(0, 0.60f, -1.25f), 0.042f, 0.034f, ReedGold, 0, 0f);
        foreach (float s in new[] { -1f, 1f })
        {
            m.Capsule(new Vector3(0, 0.60f, 0.20f), new Vector3(s * 0.46f, -0.24f, 0.40f), 0.026f, 0.026f, ReedBrown, 0, 0f);
            m.Capsule(new Vector3(s * 0.10f, 0.58f, -0.10f), new Vector3(s * 0.16f, 0.10f, -0.12f), 0.018f, 0.018f, Rope, 0, 0f);
        }
        m.Capsule(new Vector3(-0.48f, -0.24f, 0.40f), new Vector3(0.48f, -0.24f, 0.40f), 0.028f, 0.028f, ReedGold, 0, 0f);
        return m;
    }

    /// <summary>A tower's bell hung from the origin: a brass bell a forearm tall with its clapper and a rope's end.</summary>
    public static SdfModel BellModel()
    {
        var m = new SdfModel("reed tower's bell") { ColorSharpness = 0.95f };
        m.Capsule(new Vector3(0, 0, 0), new Vector3(0, -0.10f, 0), 0.02f, 0.02f, Iron, 0, 0f, SurfaceMaterial.Metal);
        // Crown, waist and lip melted into one curve, two lines cast round it
        m.Capsule(new Vector3(0, -0.20f, 0), new Vector3(0, -0.34f, 0), 0.115f, 0.155f, BellBrass, 0, 0f, SurfaceMaterial.Metal);
        m.Cylinder(new Vector3(0, -0.40f, 0), 0.175f, 0.07f, 0.03f, BellBrass, 0, 0.06f, SurfaceMaterial.Metal);
        m.Cylinder(new Vector3(0, -0.475f, 0), 0.225f, 0.028f, 0.02f, BellBrass, 0, 0.09f, SurfaceMaterial.Metal);
        foreach (var (y, r) in new[] { (-0.24f, 0.128f), (-0.375f, 0.182f) }) m.Torus(new Vector3(0, y, 0), r, 0.011f, Rgb(160, 112, 44), 0, 0f, SurfaceMaterial.Metal);
        m.Sphere(new Vector3(0, -0.54f, 0), 0.05f, Iron, 0, 0f, SurfaceMaterial.Metal);
        m.Capsule(new Vector3(0, -0.56f, 0), new Vector3(0, -0.92f, 0), 0.014f, 0.014f, Rope, 0, 0f);
        m.Sphere(new Vector3(0, -0.94f, 0), 0.03f, CanvasRed, 0, 0f);
        return m;
    }

    /// <summary>The pennon on the tower that is next: a tall reed pole with a lit lantern and a long red streamer on the wind.</summary>
    public static SdfModel PennonModel()
    {
        var m = new SdfModel("reed tower's pennon") { ColorSharpness = 0.94f };
        m.Capsule(Vector3.Zero, new Vector3(0, 4.3f, 0), 0.05f, 0.035f, ReedGold, 0, 0f);
        m.Sphere(new Vector3(0, 4.45f, 0), 0.19f, Lamp, 0, 0f, SurfaceMaterial.Glow);
        for (int i = 0; i < 12; i++)
        {
            float u0 = i / 12f, u1 = (i + 1) / 12f;
            Vector3 P(float u) => new(2.9f * u, 4.02f - 0.22f * u + 0.16f * MathF.Sin(u * 7.5f) * u, 0.20f * MathF.Sin(u * 9f));
            for (int k = 0; k < 3; k++)
            {
                float drop = 0.15f * k * (1f - 0.75f * u0), drop1 = 0.15f * k * (1f - 0.75f * u1);
                m.Capsule(P(u0) - new Vector3(0, drop, 0), P(u1) - new Vector3(0, drop1, 0), 0.085f * (1f - 0.6f * u0), 0.085f * (1f - 0.6f * u1), k == 1 ? Linen : CanvasRed, 0, 0.01f);
            }
        }
        return m;
    }

    /// <summary>A great white bird of the delta on spread wings (+z ahead): black flight feathers, a long yellow bill laid on its breast, short tail.</summary>
    public static SdfModel BirdModel()
    {
        var m = new SdfModel("a white bird soaring") { ColorSharpness = 0.94f };
        m.Ellipsoid(Vector3.Zero, new Vector3(0.17f, 0.15f, 0.42f), BirdWhite, 0, 0f);
        m.Capsule(new Vector3(0, 0.02f, 0.30f), new Vector3(0, 0.12f, 0.46f), 0.085f, 0.075f, BirdWhite, 0, 0.05f);
        m.Sphere(new Vector3(0, 0.13f, 0.50f), 0.095f, BirdWhite, 0, 0.03f);
        m.Capsule(new Vector3(0, 0.09f, 0.57f), new Vector3(0, -0.02f, 0.92f), 0.045f, 0.022f, Bill, 0, 0f);
        m.Box(new Vector3(0, 0.02f, -0.48f), new Vector3(0.12f, 0.02f, 0.14f), 0.02f, BirdWhite, 0, 0.04f);
        foreach (float s in new[] { -1f, 1f })
        {
            var line = new[] { new Vector3(s * 0.10f, 0.05f, 0.10f), new Vector3(s * 0.62f, 0.17f, 0.20f), new Vector3(s * 1.15f, 0.15f, 0.08f), new Vector3(s * 1.50f, 0.13f, -0.06f) };
            for (int row = 0; row < 4; row++)
                for (int i = 1; i < line.Length; i++)
                {
                    var back = new Vector3(0, -0.012f * row, -0.085f * row);
                    var tone = i == 3 || row >= 2 ? BirdBlack : BirdWhite;
                    m.Capsule(line[i - 1] + back, line[i] + back * (i == 3 ? 0.6f : 1f), 0.05f, i == 3 ? 0.03f : 0.05f, tone, 0, 0.02f);
                }
        }
        return m;
    }

    /// <summary>The wing over a flier at a root (their shoulders).</summary>
    public static void Wing(List<OpenThingDraw> into, Matrix4x4 root)
    {
        if (wing.TryGet() is { } made) into.Add(new OpenThingDraw(made, root));
    }

    /// <summary>A bell hung at a place, swung by an angle about the x axis.</summary>
    public static void Bell(List<OpenThingDraw> into, Vector3 at, float swing)
    {
        if (bell.TryGet() is { } made) into.Add(new OpenThingDraw(made, Matrix4x4.CreateRotationX(swing) * Matrix4x4.CreateTranslation(at)));
    }

    /// <summary>The pennon at a place, streaming down the wind.</summary>
    public static void Pennon(List<OpenThingDraw> into, Vector3 at, double time)
    {
        float t = (float)(time % 3600.0);
        if (pennon.TryGet() is { } made) into.Add(new OpenThingDraw(made, Matrix4x4.CreateRotationY(0.5f + 0.14f * MathF.Sin(t * 1.4f) + 0.06f * MathF.Sin(t * 3.7f)) * Matrix4x4.CreateTranslation(at)));
    }

    /// <summary>The birds circling in a column of warm air: five to a column, each at a height and a distance of its own, banked into its turn and climbing as it goes round.</summary>
    public static void Birds(List<OpenThingDraw> into, Vector3 foot, float radius, float top, double time)
    {
        if (bird.TryGet() is not { } made) return;
        for (int i = 0; i < 5; i++)
        {
            double around = time * (0.52 + 0.05 * i) + i * 1.37 + foot.X;
            float a = (float)(around % Math.Tau), r = radius * (0.62f + 0.09f * (i % 4));
            // (each rises through the column and slips down again)
            double climb = (time / 26.0 + i * 0.21 + foot.Z * 0.01) % 1.0;
            float y = foot.Y + 4f + (top - 4f) * (float)(climb < 0.8 ? climb / 0.8 : 1 - (climb - 0.8) / 0.2);
            var at = new Vector3(foot.X + MathF.Sin(a) * r, y, foot.Z + MathF.Cos(a) * r);
            // (going round by a growing: its way is a quarter turn on, its inner wing low)
            into.Add(new OpenThingDraw(made, Matrix4x4.CreateRotationZ(-0.42f) * Matrix4x4.CreateRotationY(a + MathF.PI / 2f) * Matrix4x4.CreateTranslation(at)));
        }
    }
}
