using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What drifts through each arena (plan 04 · G8): snow falling, sand blowing, light shafts and motes under the
/// trees, fireflies at night, dust in caves and rooms, glints on the sea, and in gyms and the League the matter of
/// their type (embers, bubbles, leaves, sparks, wisps). Particles loop in time, so nothing is simulated; GPU-free.
/// </summary>
internal static partial class ArenaFx
{
    private static float R(int i, int salt) => SoftCanvas.Rand(i, 0, salt);

    private static Color Rgba(int r, int g, int b, int a = 255) => new(r, g, b, a);

    /// <summary>A point in the box in front of the camera that loops: <paramref name="speed"/> world units per second.</summary>
    private static Vector3 Drift(int i, float time, Vector3 min, Vector3 max, Vector3 speed, int salt)
    {
        var size = max - min;
        var p = new Vector3(R(i, salt) * size.X, R(i, salt + 1) * size.Y, R(i, salt + 2) * size.Z) + speed * time;
        p = new Vector3(Wrap(p.X, size.X), Wrap(p.Y, size.Y), Wrap(p.Z, size.Z));
        return min + p;
    }

    private static float Wrap(float v, float span) => span <= 0f ? 0f : ((v % span) + span) % span;

    /// <summary>Fades a looping particle in and out near the ends of its fall or flight (0..1 along it).</summary>
    private static float EdgeFade(float u) => Math.Clamp(Math.Min(u, 1f - u) * 6f, 0f, 1f);

    /// <param name="weatherCover">
    /// How far a battle's weather has come in over the stage (plan 25 · Y1, 0..1): a snow or sand arena's own drift
    /// gives way to it, so two weathers never fall at once.
    /// </param>
    public static void Emit(ArenaSpec spec, float time, bool night, FxList fx, float weatherCover = 0f)
    {
        float own = 1f - Math.Clamp(weatherCover, 0f, 1f);
        switch (spec.Kind)
        {
            case BattleArena.Snow:
                if (own > 0f) Snowfall(fx, time, 140, own);
                break;
            case BattleArena.Sand:
                if (own > 0f) BlowingSand(fx, time, own);
                break;
            case BattleArena.Forest:
                if (night) Fireflies(fx, time, 26);
                else
                {
                    LightShafts(fx, time);
                    Motes(fx, time, 30, Rgba(255, 246, 200, 150), 0.05f, new Vector3(0.15f, 0.08f, 0f));
                }
                break;
            case BattleArena.Grass:
                if (night) Fireflies(fx, time, 14);
                break;
            case BattleArena.Water:
                Glints(fx, time, night);
                break;
            case BattleArena.Cave:
                Motes(fx, time, 34, Rgba(255, 214, 160, 110), 0.045f, new Vector3(0.05f, 0.1f, 0.02f));
                break;
            case BattleArena.Indoors:
                Motes(fx, time, 22, Rgba(255, 248, 220, 90), 0.04f, new Vector3(0.04f, 0.05f, 0f));
                break;
            case BattleArena.Gym:
            case BattleArena.League:
                HallMatter(fx, time, spec.Theme, spec.Kind == BattleArena.League);
                break;
            case BattleArena.Sky:
                // The sky (plan 14 · B2): wisps of cloud blowing past
                Wisps(fx, time, night);
                break;
            case BattleArena.Distortion:
                // Dust and light that fall upward out of the void
                Motes(fx, time, 34, Rgba(120, 240, 230, 150), 0.055f, new Vector3(0.03f, 0.62f, 0.02f));
                Motes(fx, time * 0.8f + 40f, 22, Rgba(196, 130, 255, 130), 0.05f, new Vector3(-0.05f, 0.45f, 0.03f));
                break;
            case BattleArena.Summit when Summit.IsAbroad(spec.Summit):
                HighAir(fx, spec.Summit, time, night, own);
                break;
            case BattleArena.Summit:
                // Mt. Coronet's summit: cloud blowing past below, and what its own air is full of
                Wisps(fx, time, night || spec.Summit == SummitLook.Torn);
                switch (spec.Summit)
                {
                    case SummitLook.Origin: Motes(fx, time, 60, Rgba(255, 226, 150, 200), 0.05f, new Vector3(0.03f, 0.5f, 0.02f)); break;
                    case SummitLook.Torn: Motes(fx, time, 46, Rgba(214, 130, 255, 190), 0.055f, new Vector3(0.05f, 0.9f, 0.02f)); break;
                    case SummitLook.Time: Motes(fx, (float)(SummitSky.Clock(SummitLook.Time, time) % 3600.0), 44, Rgba(150, 220, 255, 180), 0.05f, new Vector3(0.35f, -0.25f, 0.05f)); break;
                    case SummitLook.Space: Motes(fx, time, 44, Rgba(255, 170, 226, 180), 0.06f, new Vector3(0.1f, 0.12f, 0.04f)); break;
                    default: Motes(fx, time, 40, Rgba(238, 246, 255, 170), 0.045f, new Vector3(0.5f, -0.3f, 0.08f)); break;
                }
                break;
            case BattleArena.Underwater:
                // The sea floor (plan 21 · H5): bubbles rising, the waves' light slanting down, motes adrift
                SeaBubbles(fx, time);
                LightShafts(fx, time, Rgba(170, 236, 226), 40);
                Motes(fx, time, 26, Rgba(214, 240, 236, 110), 0.04f, new Vector3(0.06f, 0.04f, 0.02f));
                break;
        }
    }

    // The air of a high place, and of Lugia's cavern (style guide, "High places", "The stages")
    private static void HighAir(FxList fx, SummitLook look, float time, bool night, float own)
    {
        switch (look)
        {
            case SummitLook.Roof:
                // Leaves of the city's maples, and gold in the light about the bell
                Wisps(fx, time, night);
                for (int i = 0; i < 30; i++)
                {
                    var p = Drift(i, time, NearMin, NearMax, new Vector3(1f + R(i, 3), -0.5f - 0.5f * R(i, 4), 0.12f), 60);
                    p.Y += 0.3f * MathF.Sin(time * 1.9f + i);
                    float u = (p.Y - NearMin.Y) / (NearMax.Y - NearMin.Y);
                    var hue = (i % 3) switch { 0 => Rgba(236, 84, 44), 1 => Rgba(248, 150, 52), _ => Rgba(206, 44, 52) };
                    fx.Sprite(FxShape.Leaf, p, 0.13f + 0.07f * R(i, 5), Rgba(hue.R, hue.G, hue.B, (int)(235 * EdgeFade(u))), FxBlend.Alpha, time * (1.4f + R(i, 6)) + i, depth: true);
                }
                Motes(fx, time, 22, Rgba(255, 214, 130, 170), 0.045f, new Vector3(0.1f, 0.3f, 0.02f));
                break;
            case SummitLook.Pillar:
                // The wind never drops here, and the jade gives off a light of its own
                Wisps(fx, time * 2.2f, night);
                Motes(fx, time, 34, Rgba(120, 255, 186, 180), 0.05f, new Vector3(0.5f, 0.35f, 0.06f));
                break;
            case SummitLook.Deep:
            {
                // The falls run, spray stands at their foot, and the dust turns in the shaft of light
                for (int i = 0; i < 130; i++)
                {
                    float a = -1.35f + 2.7f * R(i, 71), share = (time * (0.42f + 0.3f * R(i, 72)) + R(i, 73)) % 1f;
                    var p = BattleArenas.FallsFoot(a);
                    p = Vector3.Lerp(p, new Vector3(-2.6f, 0f, 5f), 0.03f) with { Y = 9.5f - 9.5f * share * (0.5f + 0.5f * share) };
                    fx.Streak(FxShape.Streak, p, Vector3.UnitY, 0.34f + 0.3f * R(i, 74), 1.5f + 1.6f * R(i, 75), Rgba(206, 236, 255, (int)(150 * EdgeFade(share))), FxBlend.Alpha, depth: true);
                }
                for (int i = 0; i < 22; i++)
                {
                    float a = -1.3f + 2.6f * (i + 0.5f) / 22f, swell = 0.5f + 0.5f * MathF.Sin(time * 0.7f + i * 2.1f);
                    var p = Vector3.Lerp(BattleArenas.FallsFoot(a), new Vector3(-2.6f, 0f, 5f), 0.1f);
                    fx.Sprite(FxShape.Smoke, p with { Y = 0.5f + 0.4f * swell }, 1.9f + 0.5f * swell, Rgba(176, 214, 240, 62), FxBlend.Alpha, i + time * 0.06f, depth: true);
                }
                Glints(fx, time, night: true);
                Motes(fx, time, 40, Rgba(176, 236, 255, 190), 0.05f, new Vector3(0.05f, 0.22f, 0.02f));
                break;
            }
            default:
                // Snow on the wind, and the fire; after dark the lights of the far north stand over it
                Wisps(fx, time, night);
                if (night)
                    for (int i = 0; i < 26; i++)
                    {
                        float x = -46f + 3.5f * i, wave = MathF.Sin(i * 0.5f + time * 0.22f), y = 7.2f + 1.3f * wave + 0.9f * MathF.Sin(i * 0.21f - time * 0.1f);
                        var hue = i % 5 == 3 ? Rgba(150, 130, 255) : wave > 0.2f ? Rgba(96, 255, 206) : Rgba(70, 214, 240);
                        fx.Streak(FxShape.Glow, new Vector3(x, y, -74f), new Vector3(0.1f, 1f, 0f), 3.4f, 2.2f, Rgba(hue.R, hue.G, hue.B, (int)(84 + 34 * MathF.Sin(time * 0.7f + i * 1.3f))), depth: true);
                    }
                if (own > 0f) Snowfall(fx, time, 80, own * 0.9f);
                for (int i = 0; i < 9; i++)
                {
                    float share = (time * (1.1f + 0.5f * R(i, 81)) + R(i, 82)) % 1f, aside = 0.2f * (R(i, 83) - 0.5f) * (1f - share);
                    fx.Sprite(FxShape.Flame, BattleArenas.SilverFire + new Vector3(aside, 0.32f + 0.8f * share, 0.15f), 0.4f * (1f - 0.6f * share), i % 2 == 0 ? Rgba(255, 138, 44, (int)(230 * (1f - share))) : Rgba(255, 216, 110, (int)(230 * (1f - share))), FxBlend.Add, 0f, depth: true);
                    fx.Sprite(FxShape.Ember, BattleArenas.SilverFire + new Vector3(0.5f * MathF.Sin(time + i * 2f) * share, 0.9f + 2.6f * share, 0.15f), 0.05f, Rgba(255, 190, 90, (int)(220 * (1f - share))), FxBlend.Add, 0f, depth: true);
                }
                break;
        }
    }

    private static readonly Vector3 NearMin = new(-22f, 0f, -14f), NearMax = new(16f, 10f, 22f);

    private static void Snowfall(FxList fx, float time, int count, float strength)
    {
        for (int i = 0; i < count; i++)
        {
            var speed = new Vector3(0.35f, -1.1f - R(i, 3) * 0.6f, 0.1f);
            var p = Drift(i, time, NearMin, NearMax, speed, 10);
            // A little sway as it falls
            p.X += MathF.Sin(time * 1.3f + i) * 0.25f;
            float u = (p.Y - NearMin.Y) / (NearMax.Y - NearMin.Y);
            fx.Sprite(FxShape.Snowflake, p, 0.07f + R(i, 4) * 0.06f, Rgba(255, 255, 255, (int)(230 * EdgeFade(u) * strength)), FxBlend.Alpha, time * (R(i, 5) - 0.5f) * 3f, depth: true);
        }
    }

    private static void BlowingSand(FxList fx, float time, float strength = 1f)
    {
        var min = new Vector3(-26f, 0f, -12f);
        var max = new Vector3(18f, 3.5f, 22f);
        for (int i = 0; i < 110; i++)
        {
            var speed = new Vector3(6f + R(i, 3) * 5f, 0.2f * MathF.Sin(i), 0.4f);
            var p = Drift(i, time, min, max, speed, 20);
            p.Y += MathF.Sin(time * 3f + i) * 0.15f;
            float u = (p.X - min.X) / (max.X - min.X);
            var color = Rgba(232, 206, 158, (int)(170 * EdgeFade(u) * strength));
            fx.Streak(FxShape.Streak, p, Vector3.UnitX, 0.03f + R(i, 4) * 0.03f, 6f + R(i, 5) * 6f, color, FxBlend.Alpha, depth: true);
        }
        for (int i = 0; i < 6; i++)
        {
            var p = Drift(i, time, min, max, new Vector3(4f, 0.1f, 0f), 30);
            float u = (p.X - min.X) / (max.X - min.X);
            fx.Sprite(FxShape.Smoke, p + Vector3.UnitY, 1.4f + R(i, 6), Rgba(236, 214, 170, (int)(70 * EdgeFade(u) * strength)), FxBlend.Alpha, R(i, 7) * 6f, depth: true);
        }
    }

    /// <summary>Soft rays of sunlight slanting down through the canopy (or the sea's light through the water).</summary>
    private static void LightShafts(FxList fx, float time) => LightShafts(fx, time, Rgba(255, 244, 196), 46);

    private static void LightShafts(FxList fx, float time, Color color, int alpha)
    {
        (float X, float Z, float W)[] shafts = { (-9f, -6f, 1.6f), (4f, -9f, 2.2f), (-2f, 3f, 1.2f), (10f, -2f, 1.4f) };
        var along = Vector3.Normalize(new Vector3(0.45f, -1f, 0.2f));
        for (int i = 0; i < shafts.Length; i++)
        {
            var (x, z, w) = shafts[i];
            float breathe = 0.75f + 0.25f * MathF.Sin(time * 0.4f + i * 1.7f);
            var at = new Vector3(x, 6f, z);
            fx.Streak(FxShape.Glow, at, along, w, 4.5f, Rgba(color.R, color.G, color.B, (int)(alpha * breathe)), depth: true);
        }
    }

    /// <summary>Wisps of cloud blowing across the sky's stage (plan 14 · B2), in the scene, greyer after dark.</summary>
    private static void Wisps(FxList fx, float time, bool night)
    {
        var min = new Vector3(-26f, -2f, -14f);
        var max = new Vector3(18f, 6f, 20f);
        for (int i = 0; i < 26; i++)
        {
            var speed = new Vector3(1.6f + R(i, 3) * 1.4f, 0f, 0.15f);
            var p = Drift(i, time, min, max, speed, 30);
            float u = (p.X - min.X) / (max.X - min.X);
            var color = night ? Rgba(170, 186, 220, (int)(90 * EdgeFade(u))) : Rgba(255, 255, 255, (int)(150 * EdgeFade(u)));
            fx.Streak(FxShape.Wisp, p, Vector3.UnitX, 0.5f + R(i, 4) * 0.5f, 3.5f + R(i, 5) * 3f, color, FxBlend.Alpha, depth: true);
        }
    }

    private static void Motes(FxList fx, float time, int count, Color color, float size, Vector3 speed)
    {
        for (int i = 0; i < count; i++)
        {
            var p = Drift(i, time, NearMin, NearMax with { Y = 7f }, speed * (0.5f + R(i, 3)), 40);
            p += new Vector3(MathF.Sin(time * 0.7f + i) * 0.3f, MathF.Sin(time * 0.5f + i * 2f) * 0.2f, 0);
            float twinkle = 0.6f + 0.4f * MathF.Sin(time * 2f + i * 3f);
            fx.Sprite(FxShape.Glow, p, size * (0.7f + R(i, 4)), Fx.Fade(color, twinkle), depth: true);
        }
    }

    private static void Fireflies(FxList fx, float time, int count)
    {
        var min = new Vector3(-20f, 0.3f, -12f);
        var max = new Vector3(14f, 3.5f, 20f);
        for (int i = 0; i < count; i++)
        {
            var home = min + new Vector3(R(i, 1) * (max.X - min.X), R(i, 2) * (max.Y - min.Y), R(i, 3) * (max.Z - min.Z));
            var p = home + new Vector3(MathF.Sin(time * 0.6f + i) * 0.8f, MathF.Sin(time * 0.9f + i * 1.3f) * 0.4f, MathF.Cos(time * 0.5f + i) * 0.6f);
            // Each one blinks on and off on its own rhythm
            float blink = MathF.Max(0f, MathF.Sin(time * (1.2f + R(i, 4)) + i * 2.1f));
            fx.Sprite(FxShape.Glow, p, 0.16f, Rgba(220, 255, 140, (int)(230 * blink)), depth: true);
            fx.Sprite(FxShape.Glow, p, 0.05f, Rgba(255, 255, 230, (int)(255 * blink)), depth: true);
        }
    }

    /// <summary>Sun (or moon) glinting off the sea.</summary>
    private static void Glints(FxList fx, float time, bool night)
    {
        for (int i = 0; i < 40; i++)
        {
            var p = new Vector3(-22f + R(i, 1) * 40f, 0.05f, -20f + R(i, 2) * 40f);
            float k = (time * (0.8f + R(i, 3)) + R(i, 4)) % 1f;
            float pop = MathF.Max(0f, MathF.Sin(k * MathF.PI * 2f)) * (k < 0.5f ? 1f : 0f);
            fx.Sprite(FxShape.Spark, p, 0.18f + R(i, 5) * 0.12f, Rgba(255, 255, night ? 230 : 250, (int)(220 * pop * (night ? 0.5f : 1f))), depth: true, rotation: R(i, 6));
        }
    }

    /// <summary>A gym's or League room's type in the air.</summary>
    private static void HallMatter(FxList fx, float time, PokemonType? theme, bool league)
    {
        var colors = theme.HasValue ? MoveFx.ColorsOf(theme.Value) : new FxColors(Rgba(255, 230, 160), Rgba(255, 250, 230), Rgba(220, 180, 90));
        int count = league ? 44 : 32;
        switch (theme)
        {
            case PokemonType.Fire:
            case PokemonType.Dragon:
                Rising(fx, time, count, FxShape.Ember, colors.Main, colors.Light, 0.07f, 1.2f, FxBlend.Add);
                break;
            case PokemonType.Water:
                Rising(fx, time, count, FxShape.Bubble, colors.Light, Rgba(255, 255, 255), 0.09f, 0.8f, FxBlend.Alpha);
                break;
            case PokemonType.Grass:
            case PokemonType.Bug:
                for (int i = 0; i < count; i++)
                {
                    var p = Drift(i, time, NearMin, NearMax, new Vector3(0.4f, -0.6f, 0.1f), 50);
                    p.X += MathF.Sin(time * 1.1f + i) * 0.4f;
                    float u = p.Y / NearMax.Y;
                    fx.Sprite(theme == PokemonType.Bug ? FxShape.Spore : FxShape.Leaf, p, 0.1f, Fx.Fade(Fx.Mix(colors.Main, colors.Light, R(i, 5)), EdgeFade(u)),
                        theme == PokemonType.Bug ? FxBlend.Add : FxBlend.Alpha, time * 2f + i, depth: true);
                }
                break;
            case PokemonType.Electric:
                for (int i = 0; i < count; i++)
                {
                    var p = Drift(i, time * 0.2f, NearMin, NearMax with { Y = 6f }, Vector3.Zero, 60);
                    float k = (time * (1.5f + R(i, 3)) + R(i, 4)) % 1f;
                    fx.Sprite(FxShape.Spark, p, 0.16f, Fx.Fade(colors.Light, k < 0.25f ? MathF.Sin(k * 4f * MathF.PI) : 0f), depth: true, rotation: i);
                }
                break;
            case PokemonType.Ice:
                Snowfall(fx, time, count * 2, 0.8f);
                break;
            case PokemonType.Ghost:
            case PokemonType.Dark:
            case PokemonType.Psychic:
                Rising(fx, time, count / 2, FxShape.Wisp, colors.Main, colors.Light, 0.14f, 0.5f, FxBlend.Add);
                break;
            default:
                Motes(fx, time, count, Fx.Fade(colors.Light, 0.7f), 0.05f, new Vector3(0.05f, 0.12f, 0f));
                break;
        }
    }

    /// <summary>
    /// Bubbles rising through the sea (plan 21 · H5): some alone, some in threes one under another, each a pale body
    /// under its rim and glint so it reads over the sand and the kelp, swaying as it rises and fading at the ends.
    /// </summary>
    private static void SeaBubbles(FxList fx, float time)
    {
        var rimColor = Rgba(214, 236, 250);
        var body = Rgba(170, 214, 230);
        for (int i = 0; i < 30; i++)
        {
            var p = Drift(i, time, NearMin, NearMax, new Vector3(0.05f, 0.7f + R(i, 3) * 0.6f, 0f), 80);
            int count = i % 3 == 0 ? 3 : 1;
            for (int k = 0; k < count; k++)
            {
                var q = p + new Vector3(MathF.Sin(time * 1.6f + i + k) * 0.12f, -k * 0.32f, 0f);
                float u = (q.Y - NearMin.Y) / (NearMax.Y - NearMin.Y);
                float fade = EdgeFade(Math.Clamp(u, 0f, 1f));
                float size = (0.07f + R(i, 4) * 0.05f) * (1f - 0.15f * k);
                fx.Sprite(FxShape.Dot, q, size * 1.3f, Fx.Fade(body, 0.6f * fade), FxBlend.Alpha, 0f, depth: true);
                fx.Sprite(FxShape.Bubble, q, size, Fx.Fade(rimColor, fade), FxBlend.Alpha, time + i, depth: true);
            }
        }
    }

    private static void Rising(FxList fx, float time, int count, FxShape shape, Color a, Color b, float size, float speed, FxBlend blend)
    {
        for (int i = 0; i < count; i++)
        {
            var p = Drift(i, time, NearMin, NearMax, new Vector3(0.1f, speed * (0.6f + R(i, 3) * 0.8f), 0f), 70);
            p.X += MathF.Sin(time * 1.4f + i) * 0.2f;
            float u = p.Y / NearMax.Y;
            fx.Sprite(shape, p, size * (0.7f + R(i, 4) * 0.6f), Fx.Fade(Fx.Mix(a, b, R(i, 5)), EdgeFade(u)), blend, time + i, depth: true);
        }
    }
}
