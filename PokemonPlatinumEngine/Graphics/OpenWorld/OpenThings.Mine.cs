using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What moves in Salina Ocnei (plan 46 · CP22, the second sitting; style guide, "Open world", "Salina Ocnei's machines"):
/// the salt cutter's boat and its oars, the lift's cage and its cable, and the wheel with its cars. <see cref="SaltMine"/>
/// says where each is.
/// </summary>
internal static partial class OpenThings
{
    /// <summary>The boat's floor over the water, its two thwarts' height, and where along it the rower and the passenger sit, in metres (+z the bow).</summary>
    public const float SaltBoatFloor = 0.06f, SaltBoatSeat = 0.36f, Rower = 0.30f, Passenger = -0.95f;

    /// <summary>Where an oar's pin is on the rail (to the right; the left's is its mirror).</summary>
    private static readonly Vector3 OarPin = new(0.70f, 0.50f, -0.20f);

    private static readonly Color Tarred = Rgb(98, 74, 58), TarredDark = Rgb(70, 52, 44), SaltCrust = Rgb(206, 200, 196), LampLit = Rgb(255, 210, 120),
        WheelRed = Rgb(176, 58, 50), WheelCream = Rgb(226, 214, 190), CageIron = Rgb(92, 90, 98);

    private static readonly Made saltBoat = new(SaltBoatModel, 1f / 36f, 0.014f), oar = new(OarModel, 1f / 60f, 0.010f),
        cage = new(CageModel, 1f / 40f, 0.012f), cable = new(CableModel, 1f / 60f, 0.006f),
        wheel = new(WheelModel, 1f / 14f, 0.022f), wheelStill = new(() => WheelModel(false), 1f / 14f, 0.022f), car = new(WheelCarModel, 1f / 40f, 0.014f);

    private static (float Beam, float Rail) SaltBoatAt(float t) =>
        (0.70f * MathF.Pow(MathF.Max(0.02f, 1f - MathF.Pow(MathF.Abs(t), 3.2f)), 0.6f) + 0.06f, 0.42f + 0.16f * t * t);

    /// <summary>The boat afloat (the origin on the water at its middle): a flat miners' punt of tarred planks, a crust of salt along its waterline, two thwarts and a lantern on a crook at the bow.</summary>
    public static SdfModel SaltBoatModel()
    {
        var m = new SdfModel("salt boat") { ColorSharpness = 0.92f };
        const int stations = 11;
        const float half = 1.85f;
        for (int i = 0; i + 1 < stations; i++)
        {
            float t0 = -1f + 2f * i / (stations - 1), t1 = -1f + 2f * (i + 1) / (stations - 1);
            var (b0, r0) = SaltBoatAt(t0);
            var (b1, r1) = SaltBoatAt(t1);
            foreach (float s in new[] { -1f, 1f })
                for (int k = 0; k < 8; k++)
                {
                    float u = k / 7f, w = 0.80f + 0.20f * u;
                    float y0 = -0.16f + (r0 + 0.16f) * u, y1 = -0.16f + (r1 + 0.16f) * u;
                    var tone = k == 7 ? Oak : k is 2 or 3 ? SaltCrust : k % 2 == 0 ? Tarred : TarredDark;
                    m.Capsule(new Vector3(s * b0 * w, y0, t0 * half), new Vector3(s * b1 * w, y1, t1 * half), 0.048f, 0.048f, tone, 0, k == 7 ? 0f : 0.02f);
                }
        }
        for (int i = -4; i <= 4; i++)
            m.Box(new Vector3(i * 0.135f, 0.0f, 0f), new Vector3(0.062f, 0.05f, 1.62f - MathF.Abs(i) * 0.10f), 0.014f, i % 2 == 0 ? Oak : OakDark, 0, 0f);
        foreach (float z in new[] { Rower, Passenger })
            m.Box(new Vector3(0, SaltBoatSeat - 0.03f, z), new Vector3(SaltBoatAt(z / half).Beam - 0.03f, 0.03f, 0.15f), 0.014f, Oak, 0, 0f);
        foreach (float s in new[] { -1f, 1f })
            m.Capsule(new Vector3(s * OarPin.X, 0.40f, OarPin.Z), new Vector3(s * OarPin.X, 0.60f, OarPin.Z), 0.030f, 0.026f, Iron, 0, 0f, SurfaceMaterial.Metal);
        // The lantern on its crook at the bow
        m.Capsule(new Vector3(0, 0.50f, half - 0.14f), new Vector3(0, 1.42f, half - 0.04f), 0.032f, 0.026f, OakDark, 0, 0f);
        m.Capsule(new Vector3(0, 1.42f, half - 0.04f), new Vector3(0, 1.46f, half + 0.26f), 0.026f, 0.022f, OakDark, 0, 0.02f);
        m.Ellipsoid(new Vector3(0, 1.22f, half + 0.26f), new Vector3(0.085f, 0.11f, 0.085f), LampLit, 0, 0f, SurfaceMaterial.Glow);
        m.Cylinder(new Vector3(0, 1.36f, half + 0.26f), 0.10f, 0.022f, 0.01f, Iron, 0, 0f, SurfaceMaterial.Metal);
        m.Cylinder(new Vector3(0, 1.10f, half + 0.26f), 0.09f, 0.018f, 0.01f, Iron, 0, 0f, SurfaceMaterial.Metal);
        return m;
    }

    /// <summary>An oar along the x axis over its pin (the origin): the grip inboard (−x), the blade out.</summary>
    public static SdfModel OarModel()
    {
        var m = new SdfModel("salt boat oar") { ColorSharpness = 0.92f };
        m.Capsule(new Vector3(-0.58f, 0, 0), new Vector3(1.40f, 0, 0), 0.030f, 0.026f, Oak, 0, 0f);
        m.Ellipsoid(new Vector3(1.72f, 0, 0), new Vector3(0.38f, 0.100f, 0.022f), Oak, 0, 0.02f);
        m.Capsule(new Vector3(-0.08f, 0, 0), new Vector3(0.08f, 0, 0), 0.040f, 0.040f, TarredDark, 0, 0f);
        return m;
    }

    /// <summary>The lift's cage (the origin at its floor's middle): boards in an iron frame, bars on two sides, a hipped iron roof with a lamp under it.</summary>
    public static SdfModel CageModel()
    {
        var m = new SdfModel("mine lift cage") { ColorSharpness = 0.92f };
        const SurfaceMaterial metal = SurfaceMaterial.Metal;
        for (int i = -3; i <= 3; i++) m.Box(new Vector3(i * 0.22f, 0.0f, 0f), new Vector3(0.10f, 0.045f, 0.74f), 0.014f, i % 2 == 0 ? Oak : OakDark, 0, 0f);
        foreach (float x in new[] { -0.76f, 0.76f })
        {
            foreach (float z in new[] { -0.74f, 0.74f }) m.Capsule(new Vector3(x, -0.04f, z), new Vector3(x, 2.25f, z), 0.045f, 0.045f, CageIron, 0, 0f, metal);
            foreach (float y in new[] { -0.03f, 1.05f, 2.25f }) m.Capsule(new Vector3(x, y, -0.74f), new Vector3(x, y, 0.74f), 0.040f, 0.040f, CageIron, 0, 0f, metal);
            for (int i = -2; i <= 2; i++) m.Capsule(new Vector3(x, 0f, i * 0.25f), new Vector3(x, 1.05f, i * 0.25f), 0.022f, 0.022f, CageIron, 0, 0f, metal);
        }
        foreach (float z in new[] { -0.74f, 0.74f }) m.Capsule(new Vector3(-0.76f, 2.25f, z), new Vector3(0.76f, 2.25f, z), 0.040f, 0.040f, CageIron, 0, 0f, metal);
        foreach (float x in new[] { -0.76f, 0.76f })
            foreach (float z in new[] { -0.74f, 0.74f }) m.Capsule(new Vector3(x, 2.25f, z), new Vector3(0, 2.72f, 0), 0.036f, 0.036f, CageIron, 0, 0f, metal);
        m.Ellipsoid(new Vector3(0, 2.02f, 0), new Vector3(0.10f, 0.13f, 0.10f), LampLit, 0, 0f, SurfaceMaterial.Glow);
        m.Capsule(new Vector3(0, 2.14f, 0), new Vector3(0, 2.76f, 0), 0.020f, 0.030f, CageIron, 0, 0f, metal);
        return m;
    }

    /// <summary>A metre of the lift's cable, up from the origin.</summary>
    public static SdfModel CableModel()
    {
        var m = new SdfModel("mine lift cable");
        m.Capsule(new Vector3(0, 0, 0), new Vector3(0, 1, 0), 0.030f, 0.030f, CageIron, 0, 0f, SurfaceMaterial.Metal);
        return m;
    }

    private static Quaternion AlongZ => Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2f);

    /// <summary>The wheel about its axle (the z axis) at the origin, lit.</summary>
    public static SdfModel WheelModel() => WheelModel(true);

    /// <summary>The wheel about its axle (the z axis) at the origin: two rims joined by the cars' pins, spokes painted red and cream by turns, a lamp to every pin and one between, alight or dark.</summary>
    public static SdfModel WheelModel(bool alight)
    {
        var m = new SdfModel(alight ? "salt mine wheel, lit" : "salt mine wheel") { ColorSharpness = 0.92f };
        const float r = SaltMine.WheelRadius, side = 0.62f;
        foreach (float z in new[] { -side, side })
        {
            m.Torus(new Vector3(0, 0, z), r, 0.095f, WheelRed, 0, 0f, SurfaceMaterial.Default, AlongZ);
            m.Torus(new Vector3(0, 0, z), r * 0.58f, 0.070f, WheelCream, 0, 0f, SurfaceMaterial.Default, AlongZ);
            for (int i = 0; i < 2 * SaltMine.Cars; i++)
            {
                float a = i * MathF.Tau / (2 * SaltMine.Cars);
                var way = new Vector3(MathF.Sin(a), MathF.Cos(a), 0);
                m.Capsule(new Vector3(0, 0, z * 0.7f) + way * 0.35f, new Vector3(0, 0, z) + way * r, 0.075f, 0.062f, i % 2 == 0 ? WheelRed : WheelCream, 0, 0f);
                m.Ellipsoid(new Vector3(0, 0, z * 1.22f) + way * r, new Vector3(0.13f), alight ? LampLit : LampOut, 0, 0f, alight ? SurfaceMaterial.Glow : SurfaceMaterial.Default);
            }
        }
        for (int i = 0; i < SaltMine.Cars; i++)
        {
            float a = i * MathF.Tau / SaltMine.Cars;
            var way = new Vector3(MathF.Sin(a), MathF.Cos(a), 0) * r;
            m.Capsule(way - Vector3.UnitZ * side, way + Vector3.UnitZ * side, 0.070f, 0.070f, Iron, 0, 0f, SurfaceMaterial.Metal);
        }
        m.Cylinder(Vector3.Zero, 0.42f, side, 0.05f, Iron, 0, 0f, SurfaceMaterial.Metal, AlongZ);
        return m;
    }

    /// <summary>One of the wheel's cars, hung from its pin (the origin): a scalloped tub in red with a cream rim under a little roof.</summary>
    public static SdfModel WheelCarModel()
    {
        var m = new SdfModel("salt mine wheel car") { ColorSharpness = 0.92f };
        m.Cylinder(new Vector3(0, -1.55f, 0), 0.52f, 0.28f, 0.10f, WheelRed, 0, 0f);
        m.Cylinder(new Vector3(0, -1.30f, 0), 0.43f, 0.30f, 0.08f, WheelCream, 0, 0f, SurfaceMaterial.Default, op: SdfOp.Cut);
        m.Torus(new Vector3(0, -1.27f, 0), 0.50f, 0.045f, WheelCream, 0, 0f);
        m.Cylinder(new Vector3(0, -0.40f, 0), 0.62f, 0.035f, 0.03f, WheelCream, 0, 0f);
        m.Ellipsoid(new Vector3(0, -0.36f, 0), new Vector3(0.56f, 0.20f, 0.56f), WheelRed, 0, 0.02f);
        for (int i = 0; i < 4; i++)
        {
            float a = (i + 0.5f) * MathF.PI / 2f;
            var at = new Vector3(MathF.Sin(a), 0, MathF.Cos(a)) * 0.46f;
            m.Capsule(at + new Vector3(0, -1.30f, 0), at + new Vector3(0, -0.42f, 0), 0.026f, 0.026f, Iron, 0, 0f, SurfaceMaterial.Metal);
        }
        m.Capsule(new Vector3(0, -0.30f, 0), Vector3.Zero, 0.055f, 0.055f, Iron, 0, 0f, SurfaceMaterial.Metal);
        return m;
    }

    /// <summary>The boat at its root (the water at its middle), its oars so far through a stroke (nought trails them).</summary>
    public static void SaltBoat(List<OpenThingDraw> into, Matrix4x4 root, float stroke)
    {
        if (saltBoat.TryGet() is not { } hull) return;
        into.Add(new OpenThingDraw(hull, root));
        if (oar.TryGet() is not { } blade) return;
        // The pull with the blade under (the first half), the way back with it over the water
        float sweep = stroke <= 0f ? -0.55f : 0.55f * MathF.Cos(stroke * MathF.Tau), dip = stroke <= 0f ? 0.20f : 0.13f + 0.17f * MathF.Sin(stroke * MathF.Tau);
        foreach (float s in new[] { 1f, -1f })
        {
            // (the left oar is the right one turned about: its blade out to −x)
            var turn = Matrix4x4.CreateRotationZ(-dip) * Matrix4x4.CreateRotationY(s > 0 ? -sweep : MathF.PI + sweep);
            into.Add(new OpenThingDraw(blade, turn * Matrix4x4.CreateTranslation(s * OarPin.X, OarPin.Y + 0.08f, OarPin.Z) * root));
        }
    }

    /// <summary>The cage with its floor at a height, hung on its cable from the head of the shaft.</summary>
    public static void MineCage(List<OpenThingDraw> into, Vector3 floor, float head)
    {
        if (cage.TryGet() is not { } box || cable.TryGet() is not { } line) return;
        into.Add(new OpenThingDraw(box, Matrix4x4.CreateTranslation(floor)));
        float from = floor.Y + 2.72f;
        if (head > from) into.Add(new OpenThingDraw(line, Matrix4x4.CreateScale(1, head - from, 1) * Matrix4x4.CreateTranslation(floor.X, from, floor.Z)));
    }

    /// <summary>The wheel turned so far round, its cars hanging level from their pins.</summary>
    public static void MineWheel(List<OpenThingDraw> into, Vector3 axle, float turn, bool alight)
    {
        if ((alight ? wheel : wheelStill).TryGet() is not { } rim || car.TryGet() is not { } tub) return;
        into.Add(new OpenThingDraw(rim, Matrix4x4.CreateRotationZ(turn) * Matrix4x4.CreateTranslation(axle)));
        for (int i = 0; i < SaltMine.Cars; i++)
        {
            float a = i * MathF.Tau / SaltMine.Cars - turn;
            into.Add(new OpenThingDraw(tub, Matrix4x4.CreateTranslation(axle + new Vector3(MathF.Sin(a), MathF.Cos(a), 0) * SaltMine.WheelRadius)));
        }
    }
}
