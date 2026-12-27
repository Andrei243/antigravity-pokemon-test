using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The vârcolac on the chapel's roof (plan 46 · CP25; style guide, "Open world", "The vârcolac at moonrise"): the wolf of the
/// tale, black against the night on the ridge of Cetatea Corbului's halls from moonrise until a little before midnight, seen
/// from the terrace of the stone faces and never by whoever goes up to look. Nobody meets it, nothing of it is in the rules,
/// and no script knows of it. Ours, sculpted as the carts are. The rule and the sculpt are GPU-free.
/// </summary>
internal static partial class OpenThings
{
    /// <summary>Where it sits, in the open map's metres: the far end of the halls' ridge behind the belfry, where the sky stands behind it from the terrace, looking out over the plateau.</summary>
    public static readonly Vector3 VarcolacSeat = new(126f, 89.12f, 139.4f);

    /// <summary>The hours it comes and goes between, and how near anyone may come along the ground before it is gone, and how far off it is drawn, metres.</summary>
    public const float MoonUp = 20f, MoonHigh = 23.5f, VarcolacShy = 24f, VarcolacSeen = 260f;

    /// <summary>How often it lifts its head to the moon, and for how long, in seconds.</summary>
    public const double HowlEvery = 38.0, HowlLasts = 5.0;

    /// <summary>Whether it is on the roof for someone standing at a place at an hour: by night alone, under a sky with a moon in it, and only from afar.</summary>
    public static bool VarcolacOut(Vector3 from, float hour, bool clear)
    {
        if (!clear || hour < MoonUp || hour >= MoonHigh) return false;
        float dx = from.X - VarcolacSeat.X, dz = from.Z - VarcolacSeat.Z, along = MathF.Sqrt(dx * dx + dz * dz);
        return along > VarcolacShy && along < VarcolacSeen;
    }

    /// <summary>How far its head is thrown back, nought to one, at a moment of the frame's clock.</summary>
    public static float Howling(double time)
    {
        double into = ((time % HowlEvery) + HowlEvery) % HowlEvery;
        if (into >= HowlLasts) return 0f;
        float t = (float)Math.Min(1.0, Math.Min(into, HowlLasts - into) / 0.8);
        return t * t * (3f - 2f * t);
    }

    private static readonly Made varcolac = new(VarcolacBody, 1f / 26f, 0.03f), varcolacHead = new(VarcolacHead, 1f / 34f, 0.025f);
    private static readonly Vector3 VarcolacNeck = new(0, 1.62f, 0.34f);

    private static readonly Color Pelt = Rgb(58, 54, 78), PeltPale = Rgb(134, 130, 160), PeltDark = Rgb(30, 28, 42), Claw = Rgb(196, 190, 176), Ember = Rgb(255, 92, 48);

    /// <summary>It, sitting on its haunches astride the ridge: gaunt, long in the arm, a mane down its back and a tail over the tiles (the origin on the ridge, +z the way it looks).</summary>
    public static SdfModel VarcolacBody()
    {
        var m = new SdfModel("varcolac body") { ColorSharpness = 0.9f };
        const SurfaceMaterial fur = SurfaceMaterial.Fur;
        // The haunches, the drawn-in belly and the great chest
        m.Ellipsoid(new(0, 0.42f, -0.34f), new(0.36f, 0.34f, 0.40f), Pelt, 0, 0f, fur);
        m.Capsule(new(0, 0.55f, -0.22f), new(0, 1.12f, 0.06f), 0.25f, 0.30f, Pelt, 0, 0.12f, fur);
        m.Ellipsoid(new(0, 1.22f, 0.12f), new(0.38f, 0.40f, 0.34f), Pelt, 0, 0.12f, fur);
        // The mane, in tufts from the crown down the spine
        for (int i = 0; i < 7; i++)
        {
            float t = i / 6f; var at = Vector3.Lerp(new(0, 1.72f, 0.10f), new(0, 0.66f, -0.50f), t);
            m.Capsule(at, at + new Vector3(0, 0.16f - 0.10f * t, -0.30f + 0.06f * t), 0.15f - 0.05f * t, 0.012f, i % 2 == 0 ? PeltPale : Pelt, 0, 0.04f, fur);
            foreach (float s in new[] { -1f, 1f }) m.Capsule(at + new Vector3(s * 0.13f, -0.03f, 0.04f), at + new Vector3(s * 0.32f, 0.02f, -0.16f), 0.10f - 0.03f * t, 0.012f, Pelt, 0, 0.04f, fur);
        }
        foreach (float s in new[] { -1f, 1f })
        {
            // A folded hind leg down each slope of the roof
            m.Capsule(new(s * 0.26f, 0.42f, -0.28f), new(s * 0.52f, 0.36f, 0.16f), 0.21f, 0.13f, Pelt, 0, 0.08f, fur);
            m.Capsule(new(s * 0.52f, 0.36f, 0.16f), new(s * 0.62f, -0.34f, -0.02f), 0.12f, 0.075f, Pelt, 0, 0.04f, fur);
            m.Capsule(new(s * 0.62f, -0.36f, -0.02f), new(s * 0.66f, -0.42f, 0.26f), 0.08f, 0.06f, PeltDark, 0, 0.04f, fur);
            // The long arms set down before it
            m.Capsule(new(s * 0.33f, 1.32f, 0.14f), new(s * 0.52f, 0.78f, 0.34f), 0.15f, 0.10f, Pelt, 0, 0.08f, fur);
            m.Capsule(new(s * 0.52f, 0.78f, 0.34f), new(s * 0.36f, -0.02f, 0.62f), 0.10f, 0.065f, Pelt, 0, 0.03f, fur);
            for (int k = -1; k <= 1; k++) m.Capsule(new(s * 0.36f + k * 0.05f, -0.03f, 0.64f), new(s * 0.36f + k * 0.075f, -0.12f, 0.82f), 0.034f, 0.008f, Claw, 0, 0f, SurfaceMaterial.Shell);
        }
        // The tail, over the west slope
        m.Capsule(new(0, 0.32f, -0.66f), new(-0.30f, 0.10f, -1.0f), 0.13f, 0.17f, Pelt, 0, 0.06f, fur);
        m.Capsule(new(-0.30f, 0.10f, -1.0f), new(-0.62f, -0.36f, -1.12f), 0.17f, 0.03f, PeltPale, 0, 0.08f, fur);
        return m;
    }

    /// <summary>Its head on its neck (the origin where the neck leaves the shoulders): a long muzzle a little open, ears laid back, two embers.</summary>
    public static SdfModel VarcolacHead()
    {
        var m = new SdfModel("varcolac head") { ColorSharpness = 0.92f };
        const SurfaceMaterial fur = SurfaceMaterial.Fur;
        m.Capsule(new(0, -0.18f, -0.14f), new(0, 0.18f, 0.06f), 0.24f, 0.19f, Pelt, 0, 0f, fur);
        m.Ellipsoid(new(0, 0.28f, 0.12f), new(0.21f, 0.20f, 0.24f), Pelt, 0, 0.08f, fur);
        m.Capsule(new(0, 0.27f, 0.26f), new(0, 0.22f, 0.62f), 0.125f, 0.065f, Pelt, 0, 0.06f, fur);
        m.Capsule(new(0, 0.13f, 0.22f), new(0, 0.05f, 0.52f), 0.085f, 0.04f, PeltDark, 0, 0.03f, fur);
        m.Sphere(new(0, 0.25f, 0.68f), 0.045f, PeltDark, 0, 0.01f, SurfaceMaterial.Leather);
        foreach (float s in new[] { -1f, 1f })
        {
            m.Capsule(new(s * 0.13f, 0.40f, 0.04f), new(s * 0.21f, 0.68f, -0.16f), 0.085f, 0.012f, Pelt, 0, 0.03f, fur);
            m.Capsule(new(s * 0.17f, 0.22f, 0.10f), new(s * 0.36f, 0.12f, -0.08f), 0.10f, 0.012f, PeltPale, 0, 0.04f, fur);
            m.Sphere(new(s * 0.095f, 0.335f, 0.305f), 0.036f, Ember, 0, 0f, SurfaceMaterial.Glow);
            m.Capsule(new(s * 0.05f, 0.175f, 0.50f), new(s * 0.05f, 0.105f, 0.52f), 0.016f, 0.004f, Claw, 0, 0f, SurfaceMaterial.Shell);
        }
        return m;
    }

    /// <summary>It on its ridge at a moment: breathing, its head turning over the hamlet, and thrown back to the moon as it howls. Nothing until it is made.</summary>
    public static void Varcolac(List<OpenThingDraw> into, double time)
    {
        var body = varcolac.TryGet();
        var head = varcolacHead.TryGet();
        if (body == null || head == null) return;
        const float size = 1.6f;
        float howl = Howling(time), breath = 1f + 0.012f * MathF.Sin((float)(time * 1.7 % (Math.PI * 2)));
        var root = Matrix4x4.CreateScale(1f, breath, 1f) * Matrix4x4.CreateScale(size) * Matrix4x4.CreateRotationY(1.05f) * Matrix4x4.CreateTranslation(VarcolacSeat);
        into.Add(new OpenThingDraw(body, root));
        float look = 0.55f * MathF.Sin((float)(time * 0.23 % (Math.PI * 2))) * (1f - howl);
        // (+z ahead: a muzzle that goes up turns about −x)
        into.Add(new OpenThingDraw(head, Matrix4x4.CreateRotationX(0.2f - 1.25f * howl) * Matrix4x4.CreateRotationY(look) * Matrix4x4.CreateTranslation(VarcolacNeck) * root));
    }
}
