using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The sky about the high places of other regions (style guide, "High places"): the same sea of clouds Mt. Coronet stands over, in
/// each place's own colours, and the light it throws on them. GPU-free, and a pure function of the hour and of who has come.
/// </summary>
internal static class HighSky
{
    private static Vector3 V(int r, int g, int b) => new(r / 255f, g / 255f, b / 255f);

    // Over Sky Pillar the clouds are far below, and the sea shows blue between them
    private static readonly CloudColours Ocean = new(V(236, 242, 250), V(198, 216, 240), V(128, 168, 218), V(24, 84, 152), V(150, 188, 230), 0f);

    /// <summary>The colours of the clouds under a high place at an hour, over the field's own sea of clouds' (<see cref="SummitSky.ColoursAt"/>).</summary>
    public static CloudColours Clouds(CloudColours now, float hour, SummitLook look)
    {
        float day = Daylight(hour);
        return look switch
        {
            SummitLook.Pillar => CloudColours.Lerp(now, Ocean, 0.9f * day) with { Stars = MathF.Max(now.Stars, 0.12f) },
            // (the tower stands in the light of a late afternoon a little longer than the hour says)
            SummitLook.Roof => now with { Lit = Vector3.Lerp(now.Lit, V(255, 238, 206), 0.45f * day), Mid = Vector3.Lerp(now.Mid, V(244, 208, 190), 0.3f * day), Haze = Vector3.Lerp(now.Haze, V(252, 222, 190), 0.45f * day) },
            _ => now
        };
    }

    /// <summary>How much of it is day: one from nine to four, nothing by night.</summary>
    public static float Daylight(float hour)
    {
        hour = (hour % 24f + 24f) % 24f;
        float t = hour < 12f ? (hour - 6.4f) / 2.4f : (17.4f - hour) / 1.6f;
        t = Math.Clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>How dark it is, from nothing by day to one by night.</summary>
    public static float Dark(float hour)
    {
        hour = (hour % 24f + 24f) % 24f;
        float t = hour < 12f ? (6.2f - hour) / 1.4f : (hour - 17.6f) / 2.2f;
        t = Math.Clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>The light on a high place, over the hour's: the thin air of a summit; gold on the tower's roof while the bird of its bell stands there, green over the pillar while its serpent does.</summary>
    public static LightRig Lit(LightRig rig, SummitLook look, float lord)
    {
        // (no hour of the day comes down into the cavern: it has the light of the moon, through a hole in its roof, and the water's own)
        if (look == SummitLook.Deep) rig = ArtLook.FieldRig(12f, indoors: false);
        var thin = SummitSky.Lit(rig, SummitLook.Whole);
        if (look == SummitLook.Deep)
            return thin with
            {
                Light = thin.Light with { SunColor = thin.Light.SunColor * new Vector3(0.64f, 0.74f, 0.84f) * (1f + 0.12f * lord), SkyAmbient = thin.Light.SkyAmbient * new Vector3(0.66f, 0.74f, 0.76f), GroundAmbient = thin.Light.GroundAmbient * new Vector3(0.6f, 0.7f, 0.74f) },
                Post = thin.Post with { Saturation = thin.Post.Saturation * 0.86f, ShadowTint = new Vector3(0.94f, 1f, 1.06f), HighlightTint = new Vector3(0.96f, 1.01f, 1.05f) },
                LampGlow = 0.9f, CloudShade = 0f,
                GlowColor = new Vector3(0.44f, 0.88f, 0.98f)
            };
        if (look == SummitLook.Silver) return ArtLook.Snowbound(thin);
        var light = thin.Light;
        var (sun, sky, high) = look == SummitLook.Roof
            ? (new Vector3(1.04f, 1f - 0.02f * lord, 0.94f - 0.05f * lord), new Vector3(1f + 0.03f * lord, 1f, 1f - 0.02f * lord), new Vector3(1.02f, 1f, 0.97f - 0.01f * lord))
            : (new Vector3(1.03f - 0.06f * lord, 1f, 0.98f), new Vector3(1f - 0.05f * lord, 1f + 0.02f * lord, 1.02f), Vector3.One);
        return thin with
        {
            Light = light with { SunColor = light.SunColor * sun, SkyAmbient = light.SkyAmbient * sky },
            Post = thin.Post with { HighlightTint = thin.Post.HighlightTint * high }
        };
    }

    /// <summary>The light of a battle on a high place, over a battle's own: thinner and clearer, over Sky Pillar with the dark of space coming down into the day; and under the Whirl Islands a blue dusk that no hour changes.</summary>
    public static LightRig OnStage(LightRig rig, SummitLook look)
    {
        static Color C(int r, int g, int b) => new(r, g, b, 255);
        if (look == SummitLook.Deep)
        {
            var dark = new SkyColors(C(3, 5, 16), C(6, 11, 30), C(12, 24, 54), C(24, 40, 78), 0f);
            return rig with
            {
                Light = rig.Light with { SunColor = rig.Light.SunColor * new Vector3(0.62f, 0.76f, 0.92f), SkyAmbient = rig.Light.SkyAmbient * new Vector3(0.58f, 0.72f, 0.86f), GroundAmbient = rig.Light.GroundAmbient * new Vector3(0.5f, 0.66f, 0.86f) },
                Sky = dark, Background = dark.Horizon, FogColor = new Vector3(0.05f, 0.1f, 0.22f), FogAmount = 0.5f, LampGlow = 0.95f, CloudShade = 0f,
                GlowColor = new Vector3(0.44f, 0.88f, 0.98f)
            };
        }
        var lit = Lit(rig, look, 0.35f) with { FogAmount = rig.FogAmount * 0.6f, LampGlow = MathF.Max(rig.LampGlow, 0.5f) };
        if (look != SummitLook.Pillar) return lit;
        var sky = lit.Sky;
        return lit with { Sky = sky with { Zenith = PixelCanvas.Mix(sky.Zenith, C(14, 22, 82), 0.68f), Middle = PixelCanvas.Mix(sky.Middle, C(40, 78, 168), 0.35f), Stars = MathF.Max(sky.Stars, 0.45f) } };
    }

    /// <summary>How far north of whoever it follows the camera looks on a high place, in tiles.</summary>
    public static float Ahead(float z, SummitLook look, float lord)
    {
        static float Ease(float t) { t = Math.Clamp(t, 0f, 1f); return t * t * (3f - 2f * t); }
        return look switch
        {
            SummitLook.Roof => (0.6f + 1.1f * lord) - (1.2f + 0.6f * lord) * Ease((z - 20f) / 4f),
            SummitLook.Pillar => 1.6f * Ease((12f - z) / 5f) + 1.8f * lord * Ease((17f - z) / 4f),
            SummitLook.Deep => 0.9f + (2.9f + 0.9f * lord) * Ease((33f - z) / 4.5f) + 1.5f * Ease((z - 33.5f) / 3f),
            _ => 1.2f + 2.9f * Ease((20f - z) / 7f)
        };
    }

    public const int BowWide = 604, BowHigh = 300;

    /// <summary>A rainbow as wide as the tower's roof: seven colours run into one another, in the texels of the clouds it lies on.</summary>
    public static PixelCanvas Bow()
    {
        var c = new PixelCanvas(BowWide, BowHigh);
        Vector3[] hues = { V(236, 74, 70), V(246, 138, 62), V(250, 214, 92), V(112, 206, 112), V(72, 186, 214), V(84, 112, 222), V(158, 92, 206) };
        int[] bayer = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
        for (int y = 0; y < BowHigh; y++)
            for (int x = 0; x < BowWide; x++)
            {
                float dx = (x + 0.5f - BowWide / 2f) / (BowWide / 2f), dy = (BowHigh - y - 0.5f) / (BowHigh - 2f), r = MathF.Sqrt(dx * dx + dy * dy), band = (0.995f - r) / 0.15f, dither = (bayer[(y & 3) * 4 + (x & 3)] + 0.5f) / 16f;
                if (band is < 0f or >= 1f) { c.SetRaw(x, y, new(0, 0, 0, 0)); continue; }
                float at = band * 7f - 0.5f + (dither - 0.5f) * 0.9f;
                int k = Math.Clamp((int)MathF.Round(at), 0, 6);
                float edge = MathF.Min(1f, MathF.Min(band, 1f - band) * 7f), foot = Math.Clamp(dy * 5f, 0f, 1f);
                float a = edge * foot;
                if (a < dither) { c.SetRaw(x, y, new(0, 0, 0, 0)); continue; }
                c.SetRaw(x, y, new Raylib_cs.Color((byte)(hues[k].X * 255f), (byte)(hues[k].Y * 255f), (byte)(hues[k].Z * 255f), (byte)255));
            }
        return c;
    }
}
