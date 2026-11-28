using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A tale told on the field (plan 46 · CP12; style guide, "A tale told on the field, and a Tale Form waking"): beside
/// the tale's sky (<see cref="StageLights.TaleLight"/>), a thing low on the sky north of the stage (outdoors only) and
/// motes over the field, both at the sky's strength. State of the tale the screen has told (<see cref="BattleAnimator.Tale"/>),
/// never the rules', so it shows with the Battle Scene off too. Everything is our own, matter alpha-blended and in the
/// scene; a pure function of the tale, its strength and the battle's clock. GPU-free.
/// </summary>
internal static class TaleFx
{
    /// <summary>The most a tale's look draws at any age: its sky's pieces and its motes.</summary>
    public const int Cap = 30;

    /// <summary>The box the motes stay in, which the overview takes in.</summary>
    public static readonly Vector3 BoxMin = new(-13f, 0.3f, -6f), BoxMax = new(7f, 4.5f, 18f);

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static float Frac(float v) => v - MathF.Floor(v);

    /// <summary>A fixed number of the tale's own for mote <paramref name="i"/>, 0..1, so the look is the same every run.</summary>
    private static float R(int i, int salt) => Fx.Rand(7331, i, salt);

    /// <summary>
    /// A tale's two colours: its body (the sky's colour) and its light (lifted halfway to white), which the waking and
    /// the Book's mark take. Grey for a tale the table doesn't have.
    /// </summary>
    public static (Color Body, Color Light) ColoursOf(string? tale)
    {
        if (tale == null || Data.TaleTable.Default.Get(tale)?.Sky is not { } sky || sky.Color.Length < 3)
            return (Rgb(150, 140, 170), Rgb(230, 226, 240));
        var body = Rgb(sky.Color[0], sky.Color[1], sky.Color[2]);
        // A dark tale's light is its colour lifted further, so it reads as light at all
        float lift = (sky.Color[0] + sky.Color[1] + sky.Color[2]) / 765f < 0.3f ? 0.7f : 0.5f;
        return (body, Fx.Mix(body, Color.White, lift));
    }

    /// <summary>Everything a tale told over the field draws now: nothing with no tale or no strength.</summary>
    public static void Emit(BattleAnimator anim, FxPlaces places, bool outdoors, FxList fx) =>
        Emit(anim.Tale, anim.TaleStrength, anim.Time, places, outdoors, fx);

    /// <summary>The same for a tale by its id, at <paramref name="strength"/> (0..1) and the battle's clock.</summary>
    public static void Emit(string? tale, float strength, float time, FxPlaces places, bool outdoors, FxList fx)
    {
        if (tale == null || strength <= 0f) return;
        strength = Math.Clamp(strength, 0f, 1f);
        if (outdoors) Sky(tale, strength, time, fx);
        Field(tale, strength, time, places, fx);
    }

    // ------------------------------------------------------------------ the sky

    private static readonly Vector3 SkyAt = new(-6f, 11f, -46f);

    /// <summary>How much larger than the sizes named a mote is drawn: the field is seen from far off.</summary>
    public const float MoteScale = 1.5f;

    private static void Sky(string tale, float k, float time, FxList fx)
    {
        switch (tale)
        {
            case "zmeu":
                // The sun held: a gold disc in a corona
                fx.Sprite(FxShape.Glow, SkyAt, 22f, Fx.Fade(Rgb(255, 150, 60), 0.5f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Orb, SkyAt, 14f, Fx.Fade(Rgb(255, 196, 96), 0.95f * k), FxBlend.Alpha, depth: true);
                break;
            case "varcolac":
                // The eclipse: a dark moon in a pale rim
                fx.Sprite(FxShape.Glow, SkyAt, 20f, Fx.Fade(Rgb(224, 214, 255), 0.35f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Ring, SkyAt, 12.6f, Fx.Fade(Rgb(224, 214, 255), 0.9f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Orb, SkyAt, 12f, Fx.Fade(Rgb(34, 26, 60), k), FxBlend.Alpha, depth: true);
                break;
            case "solomonar":
                // Storm clouds larger and denser than Baba Dochia's, each on a dark glow, so they stand over the far trees
                Clouds(Rgb(40, 46, 72), 0.6f * k, time, fx, size: 26f, shape: FxShape.Glow);
                Clouds(Rgb(52, 60, 88), 0.95f * k, time, fx, size: 22f);
                break;
            case "dochia":
                Clouds(Rgb(214, 226, 242), 0.6f * k, time, fx);
                break;
            case "ielele":
                fx.Sprite(FxShape.Glow, SkyAt, 14f, Fx.Fade(Rgb(206, 168, 255), 0.35f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Orb, SkyAt, 9f, Fx.Fade(Rgb(226, 220, 255), 0.9f * k), FxBlend.Alpha, depth: true);
                break;
            case "miorita":
                fx.Sprite(FxShape.Glow, SkyAt + new Vector3(8f, 2f, 0f), 7f, Fx.Fade(Rgb(255, 236, 180), 0.4f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Star, SkyAt + new Vector3(8f, 2f, 0f), 4f, Fx.Fade(Rgb(255, 236, 180), k), FxBlend.Alpha, time * 0.1f, depth: true);
                break;
            case "fatfrumos":
                fx.Sprite(FxShape.Glow, SkyAt + new Vector3(10f, -3.5f, 0f), 26f, Fx.Fade(Rgb(255, 214, 150), 0.45f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Orb, SkyAt + new Vector3(10f, -3.5f, 0f), 11f, Fx.Fade(Rgb(255, 236, 190), 0.95f * k), FxBlend.Alpha, depth: true);
                break;
            case "sanziene":
                fx.Sprite(FxShape.Glow, SkyAt, 20f, Fx.Fade(Rgb(250, 210, 90), 0.45f * k), FxBlend.Alpha, depth: true);
                fx.Sprite(FxShape.Orb, SkyAt, 12f, Fx.Fade(Rgb(250, 226, 110), 0.95f * k), FxBlend.Alpha, depth: true);
                break;
        }
    }

    /// <summary>Two banks of cloud low on the sky, turning slowly.</summary>
    private static void Clouds(Color color, float alpha, float time, FxList fx, float rise = 0f, float size = 14f, FxShape shape = FxShape.Smoke)
    {
        for (int i = 0; i < 2; i++)
        {
            var p = SkyAt + new Vector3(-10f + i * 18f + 2f * MathF.Sin(time * 0.05f + i * 2.3f), 0.8f * i - 1f + rise, -2f * i);
            fx.Sprite(shape, p, size, Fx.Fade(color, alpha), FxBlend.Alpha, time * 0.03f * (i == 0 ? 1f : -1f), depth: true);
        }
    }

    // ------------------------------------------------------------------ the field

    /// <summary>A point in the box: <paramref name="u"/>, <paramref name="v"/>, <paramref name="w"/> each 0..1 across it.</summary>
    private static Vector3 InBox(float u, float v, float w) =>
        new(BoxMin.X + (BoxMax.X - BoxMin.X) * Frac(u), BoxMin.Y + (BoxMax.Y - BoxMin.Y) * Math.Clamp(v, 0f, 1f), BoxMin.Z + (BoxMax.Z - BoxMin.Z) * Frac(w));

    /// <summary>How a mote fades in and out over its round (0..1), so none pops at the box's edge.</summary>
    private static float Life(float u) => MathF.Sin(Math.Clamp(u, 0f, 1f) * MathF.PI);

    private static void Field(string tale, float k, float time, FxPlaces places, FxList fx)
    {
        switch (tale)
        {
            case "zmeu":
                Rising(fx, 18, FxShape.Ember, Rgb(255, 130, 40), 0.18f, 0.3f, 0.12f, time, k, 0.9f);
                break;
            case "varcolac":
                Drifting(fx, 14, FxShape.Wisp, Rgb(60, 40, 96), 0.6f, 0.6f, 0.04f, time, k, 0.7f, low: true);
                break;
            case "solomonar":
                Drifting(fx, 6, FxShape.Smoke, Rgb(70, 82, 116), 1f, 1.4f, 0.03f, time, k, 0.65f, low: true);
                // Glints of lightning flickering in the air
                for (int i = 0; i < 6; i++)
                {
                    var p = InBox(R(i, 50), 0.45f + 0.45f * R(i, 51), R(i, 52));
                    float flicker = 0.35f + 0.65f * MathF.Max(0f, MathF.Sin(time * (3.1f + R(i, 53)) + i * 2.7f));
                    fx.Sprite(FxShape.Spark, p, 0.45f * MoteScale, Fx.Fade(Rgb(220, 232, 255), 0.95f * k * flicker), FxBlend.Alpha, i * 0.9f, depth: true);
                }
                break;
            case "dochia":
                Falling(fx, 8, FxShape.Snowflake, Rgb(236, 244, 255), 0.2f, 0.28f, 0.08f, time, k, 0.95f);
                break;
            case "ielele":
            {
                // Lights dancing in a ring round the field's middle, and notes rising
                var middle = (places.Feet(BattleSide.Player, 0) + places.Feet(BattleSide.Enemy, 0)) * 0.5f;
                for (int i = 0; i < 14; i++)
                {
                    float a = i * MathF.Tau / 14f + time * 0.45f;
                    var p = middle + new Vector3(MathF.Cos(a) * 6.5f, 1.2f + 0.5f * MathF.Sin(time * 2f + i * 1.3f), MathF.Sin(a) * 4.5f);
                    fx.Sprite(FxShape.Glow, p, 0.42f * MoteScale, Fx.Fade(Rgb(206, 168, 255), 0.85f * k), FxBlend.Alpha, depth: true);
                }
                Rising(fx, 4, FxShape.Note, Rgb(236, 214, 255), 0.3f, 0.3f, 0.1f, time, k, 0.9f, salt: 9);
                break;
            }
            case "miorita":
                Hanging(fx, 12, FxShape.Star, Rgb(255, 226, 150), 0.26f, time, k);
                Rising(fx, 4, FxShape.Note, Rgb(236, 220, 230), 0.28f, 0.28f, 0.08f, time, k, 0.85f, salt: 9);
                break;
            case "mumapadurii":
                Falling(fx, 6, FxShape.Leaf, Rgb(70, 96, 40), 0.3f, 0.38f, 0.1f, time, k, 0.95f);
                Falling(fx, 6, FxShape.Leaf, Rgb(110, 82, 46), 0.3f, 0.38f, 0.1f, time, k, 0.95f, salt: 5);
                Drifting(fx, 8, FxShape.Glow, Rgb(150, 255, 150), 0.32f, 0.32f, 0.05f, time, k, 0.8f, low: true, salt: 7);
                break;
            case "fatfrumos":
                Hanging(fx, 16, FxShape.Spark, Rgb(255, 226, 140), 0.24f, time, k, spin: true);
                break;
            case "uriasi":
                Drifting(fx, 3, FxShape.Glow, Rgb(214, 188, 140), 1.2f, 1.6f, 0.025f, time, k, 0.45f, low: true, salt: 3);
                Drifting(fx, 10, FxShape.Dot, Rgb(214, 188, 140), 0.26f, 0.36f, 0.05f, time, k, 0.9f, low: true);
                Drifting(fx, 6, FxShape.Rock, Rgb(96, 82, 66), 0.32f, 0.42f, 0.04f, time, k, 0.95f, low: true, salt: 6);
                break;
            case "spiridus":
                // Each spark on a dark ember body, so it reads over the meadow at the menu's distance
                Rising(fx, 12, FxShape.Dot, Rgb(150, 56, 20), 0.29f, 0.45f, 0.2f, time, k, 0.6f, swirl: true);
                Rising(fx, 12, FxShape.Spark, Rgb(255, 176, 80), 0.22f, 0.34f, 0.2f, time, k, 0.95f, swirl: true);
                break;
            case "sanziene":
                Falling(fx, 14, FxShape.Petal, Rgb(255, 220, 70), 0.24f, 0.3f, 0.09f, time, k, 0.95f);
                Drifting(fx, 6, FxShape.Glow, Rgb(230, 255, 140), 0.26f, 0.26f, 0.06f, time, k, 0.8f, low: true, salt: 8);
                break;
            case "draco":
            {
                // Streamers of war red blowing west to east, a ribbon each, and a few embers
                for (int i = 0; i < 10; i++)
                {
                    float u = Frac(time * 0.07f + R(i, 1));
                    var start = InBox(u, 0.15f + 0.7f * R(i, 2), R(i, 3));
                    var points = new Vector3[5];
                    for (int j = 0; j < 5; j++)
                        points[j] = start + new Vector3(j * 0.6f, 0.18f * MathF.Sin(time * 3f + i + j * 0.9f), 0f);
                    fx.Ribbon(points, 0.12f, Fx.Fade(Rgb(186, 52, 44), 0.85f * k * Life(u)), FxBlend.Alpha, depth: true);
                }
                Rising(fx, 6, FxShape.Ember, Rgb(255, 120, 50), 0.18f, 0.26f, 0.1f, time, k, 0.85f, salt: 4);
                break;
            }
        }
    }

    /// <summary>Motes rising through the box and fading as they go.</summary>
    private static void Rising(FxList fx, int count, FxShape shape, Color color, float small, float big, float rate, float time, float k, float alpha,
        int salt = 0, bool swirl = false)
    {
        for (int i = 0; i < count; i++)
        {
            float u = Frac(time * rate + R(i, 10 + salt));
            var p = InBox(R(i, 11 + salt) + (swirl ? 0.02f * MathF.Sin(time * 2f + i) : 0f), u, R(i, 12 + salt) + (swirl ? 0.02f * MathF.Cos(time * 2f + i) : 0f));
            float size = MoteScale * (small + (big - small) * R(i, 13 + salt));
            fx.Sprite(shape, p, size, Fx.Fade(color, alpha * k * Life(u)), FxBlend.Alpha, time * 0.8f + i, depth: true);
        }
    }

    /// <summary>Motes falling through the box, swaying.</summary>
    private static void Falling(FxList fx, int count, FxShape shape, Color color, float small, float big, float rate, float time, float k, float alpha, int salt = 0)
    {
        for (int i = 0; i < count; i++)
        {
            float u = Frac(time * rate + R(i, 20 + salt));
            var p = InBox(R(i, 21 + salt) + 0.015f * MathF.Sin(time * 1.3f + i), 1f - u, R(i, 22 + salt));
            float size = MoteScale * (small + (big - small) * R(i, 23 + salt));
            fx.Sprite(shape, p, size, Fx.Fade(color, alpha * k * Life(u)), FxBlend.Alpha, time * 1.1f + i * 0.7f, depth: true);
        }
    }

    /// <summary>Motes drifting across the box from west to east, low where asked.</summary>
    private static void Drifting(FxList fx, int count, FxShape shape, Color color, float small, float big, float rate, float time, float k, float alpha,
        bool low = false, int salt = 0)
    {
        for (int i = 0; i < count; i++)
        {
            float u = Frac(time * rate + R(i, 30 + salt));
            float height = (low ? 0.05f + 0.35f * R(i, 31 + salt) : R(i, 31 + salt)) + 0.04f * MathF.Sin(time * 0.9f + i);
            var p = InBox(u, height, R(i, 32 + salt));
            float size = MoteScale * (small + (big - small) * R(i, 33 + salt));
            fx.Sprite(shape, p, size, Fx.Fade(color, alpha * k * Life(u)), FxBlend.Alpha, time * 0.3f + i, depth: true);
        }
    }

    /// <summary>Lights hanging in the air and swaying in place (star candles, glints), each breathing.</summary>
    private static void Hanging(FxList fx, int count, FxShape shape, Color color, float size, float time, float k, bool spin = false)
    {
        for (int i = 0; i < count; i++)
        {
            var p = InBox(R(i, 40), 0.35f + 0.55f * R(i, 41), R(i, 42)) + new Vector3(0.15f * MathF.Sin(time * 0.8f + i), 0.1f * MathF.Sin(time * 1.1f + i * 1.7f), 0f);
            float breath = 0.65f + 0.35f * MathF.Sin(time * 2.2f + i * 2.1f);
            fx.Sprite(shape, p, size * MoteScale, Fx.Fade(color, 0.9f * k * breath), FxBlend.Alpha, spin ? time * 1.5f + i : 0f, depth: true);
        }
    }
}
