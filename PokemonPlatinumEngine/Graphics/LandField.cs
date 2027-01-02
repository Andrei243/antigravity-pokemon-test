using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Where one side stands for what lies about it: its feet in the battle's own space, its height and how far out the edge of its body is, metres.</summary>
internal readonly record struct LandStanding(Vector3 Feet, float Tall, float HalfWidth)
{
    /// <summary>How far out from its middle what lies about it lies.</summary>
    public float Round => Math.Clamp(HalfWidth * 1.7f, 1.1f, 2.4f);
}

/// <summary>
/// What lies on the field of a battle on the land while it lasts (plan 50 · IP11; style guide, "What lasts on the land"):
/// the looks of <see cref="BattleFieldFx"/> made for grass, slopes and a camera that goes anywhere. On a platform of bare
/// stone seen from one place a hair of light is enough; in grass half a metre high it is lost, so here what is hard is
/// solid, a screen stands as high as whoever is behind it, and a terrain or a room takes the whole field between the two and
/// round them. Told by the same views (<see cref="FieldLook"/>), each a pure function of them and of the battle's clock, in
/// the battle's own space: the frame bends it to the land. The stage draws none of this. GPU-free.
/// </summary>
internal static class LandField
{
    /// <summary>The most quads and ribbons any one look of it draws at any age (a test holds each to it).</summary>
    public const int MostOfOne = 96;

    /// <summary>How far past the two the terrains and the rooms go, and how far to either side of the line, metres.</summary>
    public const float Past = 3.4f, Aside = 5.2f;

    /// <summary>How high Trick Room's walls stand, metres.</summary>
    public const float RoomHigh = 3.4f;

    private static readonly SideCondition[] SideKinds = Enum.GetValues<SideCondition>();
    private static readonly FieldCondition[] FieldKinds = Enum.GetValues<FieldCondition>();
    private static readonly PlaceCondition[] PlaceKinds = Enum.GetValues<PlaceCondition>();

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static float R(int seed, int i, int salt) => Fx.Rand(seed, i, salt);

    private static Vector3 Out(float a) => new(MathF.Cos(a), 0f, MathF.Sin(a));

    /// <summary>Everything that lies there or is going, for the two sides as they stand.</summary>
    /// <param name="at">Where each place of several stands (plan 50 · IP12); null where a side is its one place.</param>
    public static void Emit(FieldLook look, float time, in LandStanding own, in LandStanding foe, FxList fx, Func<Place, LandStanding?>? at = null)
    {
        if (!look.Any) return;
        foreach (var side in stackalloc[] { BattleSide.Player, BattleSide.Enemy })
        {
            var me = side == BattleSide.Player ? own : foe;
            foreach (var kind in SideKinds) Side(kind, look.Of(side, kind), time, me, BattleActor.Toward(side), fx);
            for (int slot = 0; slot < (at == null ? 1 : BattleAnimator.MostSlots); slot++)
                if ((at == null ? me : at(new Place(side, slot))) is { } stands)
                    foreach (var kind in PlaceKinds) Waits(kind, look.Of(new Place(side, slot), kind), time, stands, fx);
        }
        foreach (var kind in FieldKinds) Field(kind, look.Of(kind), time, own, foe, fx);
    }

    /// <summary>What of it is solid: caltrops, stones that hang in the air and splinters of steel, in the world.</summary>
    public static void Solids(FieldLook look, float time, in LandStanding own, in LandStanding foe, BattleFrame frame, List<LandRelic> into)
    {
        if (!look.Any) return;
        foreach (var side in stackalloc[] { BattleSide.Player, BattleSide.Enemy })
        {
            var me = side == BattleSide.Player ? own : foe;
            Caltrops(look.Of(side, SideCondition.Spikes), me, 3, RelicShape.Caltrop, frame, into);
            Caltrops(look.Of(side, SideCondition.ToxicSpikes), me, 2, RelicShape.ToxicCaltrop, frame, into);
            Hang(look.Of(side, SideCondition.StealthRock), time, me, RelicShape.Stone, frame, into);
            Hang(look.Of(side, SideCondition.GMaxSteelsurge), time, me, RelicShape.Steel, frame, into);
        }
    }

    // ------------------------------------------------------------------ what is solid

    /// <summary>How many caltrops a layer scatters, and how many stones hang about a side.</summary>
    public const int PerLayer = 9, Hanging = 7;

    private static void Caltrops(ConditionView view, in LandStanding me, int most, RelicShape shape, BattleFrame frame, List<LandRelic> into)
    {
        if (!view.Visible) return;
        int layers = Math.Min(view.Shown, most);
        for (int layer = 0; layer < layers; layer++)
        {
            float comes = view.Up && layer == view.Layers - 1 ? view.Arrival : 1f;
            for (int i = 0; i < PerLayer; i++)
            {
                int id = layer * PerLayer + i;
                // Each falls in its own moment, hops once and lies as it fell
                float u = Math.Clamp((comes - R(view.Seed, id, 3) * 0.45f) / 0.55f, 0f, 1f);
                if (u <= 0f) continue;
                float a = (i + 0.33f * layer + 0.3f * Fx.Signed(view.Seed, id, 1)) * MathF.Tau / PerLayer, far = me.Round * (0.95f + 0.3f * layer + 0.14f * Fx.Signed(view.Seed, id, 2));
                float size = 0.3f + 0.08f * R(view.Seed, id, 4), up = u < 0.7f ? 2.4f * (1f - u / 0.7f * (u / 0.7f)) : 0.22f * MathF.Sin((u - 0.7f) / 0.3f * MathF.PI);
                var at = frame.World(me.Feet + Out(a) * far);
                into.Add(new LandRelic(shape, at + Vector3.UnitY * (size * 0.34f + up - (1f - view.Strength) * size), size, a * 3f, u < 0.7f ? u * 9f : 0.25f * Fx.Signed(view.Seed, id, 5)));
            }
        }
    }

    private static void Hang(ConditionView view, float time, in LandStanding me, RelicShape shape, BattleFrame frame, List<LandRelic> into)
    {
        if (!view.Visible) return;
        for (int i = 0; i < Hanging; i++)
        {
            // Out of the ground one after another, and there it hangs, turning
            float u = Fx.EaseOut(Math.Clamp((view.Arrival - i * 0.08f) / 0.5f, 0f, 1f));
            if (u <= 0f) continue;
            float a = (i + 0.35f * Fx.Signed(view.Seed, i, 1)) * MathF.Tau / Hanging, size = (shape == RelicShape.Steel ? 0.5f : 0.34f) + 0.14f * R(view.Seed, i, 3);
            float over = 0.55f + 0.5f * R(view.Seed, i, 2) + 0.07f * MathF.Sin(time * (0.9f + 0.4f * R(view.Seed, i, 4)) + i * 1.7f);
            var at = frame.World(me.Feet + Out(a) * (me.Round * 1.25f));
            into.Add(new LandRelic(shape, at + Vector3.UnitY * (over * u * view.Strength - size * (1f - u * view.Strength)), size, a + time * 0.35f, 0.3f * Fx.Signed(view.Seed, i, 5)));
        }
    }

    // A line of wind as long as it is: a streak keeps its whole length on the picture, and blown at the eye all of them would be spokes
    private static void Gust(FxList fx, Vector3 at, Vector3 way, float length, float width, Color colour)
    {
        var half = Vector3.Normalize(way) * length * 0.5f;
        fx.Ribbon(new[] { at - half, at, at + half }, width, colour, FxBlend.Alpha, depth: true);
    }

    // ------------------------------------------------------------------ a side

    /// <summary>One look of a side, as it stands or goes.</summary>
    public static void Side(SideCondition what, ConditionView view, float time, in LandStanding me, Vector3 toward, FxList fx)
    {
        if (!view.Visible) return;
        float k = view.Strength, grow = Fx.EaseOut(view.Arrival);
        int seed = view.Seed;
        var feet = me.Feet;
        float round = me.Round;
        switch (what)
        {
            case SideCondition.Reflect:
                Pane(me, toward, round + 0.35f, time, k, grow, seed, Rgb(255, 190, 92), Rgb(255, 240, 200), fx);
                break;
            case SideCondition.LightScreen:
                Pane(me, toward, round + 0.75f, time, k, grow, seed, Rgb(96, 190, 255), Rgb(226, 246, 255), fx);
                break;
            case SideCondition.AuroraVeil:
                Aurora(me, toward, time, k, grow, seed, fx);
                break;
            case SideCondition.Safeguard:
            {
                var pale = Rgb(150, 255, 196);
                float breathe = MathF.Sin(time * 1.3f + seed);
                fx.Flat(FxShape.Ring, feet + Vector3.UnitY * 0.03f, Vector3.UnitY, round * 1.55f * grow * (1f + 0.02f * breathe), Fx.Fade(pale, k * (0.75f + 0.15f * breathe)), FxBlend.Alpha);
                for (int i = 0; i < 14; i++)
                {
                    float phase = time * (0.4f + 0.1f * R(seed, i, 2)) + R(seed, i, 3), u = phase - MathF.Floor(phase);
                    fx.Sprite(FxShape.Glow, feet + Out((i + R(seed + (int)phase, i, 4)) * MathF.Tau / 14f) * round * 1.2f + Vector3.UnitY * (0.05f + me.Tall * 0.9f * u), 0.09f, Fx.Fade(pale, k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, depth: true);
                }
                break;
            }
            case SideCondition.Mist:
                for (int i = 0; i < 18; i++)
                {
                    float a = i * 2.399f + time * (i % 2 == 0 ? 0.14f : -0.1f), far = round * (0.55f + 0.95f * R(seed, i, 1));
                    fx.Sprite(FxShape.Smoke, feet + Out(a) * far + Vector3.UnitY * (0.18f + 0.3f * R(seed, i, 2)), 0.42f + 0.25f * R(seed, i, 3), Fx.Fade(Rgb(240, 245, 252), 0.5f * k * grow * (0.8f + 0.2f * MathF.Sin(time * 0.9f + i))), FxBlend.Alpha, i + time * 0.1f, depth: true);
                }
                break;
            case SideCondition.Tailwind:
            {
                // A wind at one's back: long streaks past both flanks and the grass's own blades in it
                var across = new Vector3(-toward.Z, 0f, toward.X);
                for (int i = 0; i < 26; i++)
                {
                    float phase = time / (0.75f + 0.5f * R(seed, i, 2)) + R(seed, i, 3), u = phase - MathF.Floor(phase), ends = Math.Clamp(MathF.Min(u, 1f - u) * 5f, 0f, 1f);
                    float aside = (i % 2 == 0 ? 1f : -1f) * (me.HalfWidth * 0.9f + 1.3f * R(seed, i, 1));
                    var at = feet + toward * (round * (-2.2f + 4.4f * u)) + across * (aside + 0.12f * MathF.Sin(u * 7f + i)) + Vector3.UnitY * (0.25f + me.Tall * 1.15f * R(seed, i, 4));
                    if (i % 4 == 3) fx.Sprite(FxShape.Leaf, at, 0.1f, Fx.Fade(Rgb(116, 168, 72), 0.9f * k * grow * ends), FxBlend.Alpha, i + time * 6f, depth: true);
                    else Gust(fx, at, toward, 1.9f, 0.07f, Fx.Fade(Rgb(236, 248, 255), 0.8f * k * grow * ends));
                }
                break;
            }
            case SideCondition.LuckyChant:
                for (int i = 0; i < 7; i++)
                {
                    float a = i * MathF.Tau / 7f + time * 0.35f, beat = 0.5f + 0.5f * MathF.Sin(time * 2.2f + i * 2.4f);
                    var at = feet + Out(a) * round * 1.05f + Vector3.UnitY * (me.Tall * 0.75f + 0.12f * MathF.Sin(time * 1.7f + i * 2.1f)) * grow;
                    fx.Sprite(FxShape.Glow, at, 0.28f, Fx.Fade(Rgb(255, 150, 206), 0.45f * k * grow), FxBlend.Alpha, depth: true);
                    fx.Sprite(FxShape.Star, at, 0.15f, Fx.Fade(Rgb(255, 214, 236), k * grow), FxBlend.Alpha, 0.2f * MathF.Sin(time + i), depth: true);
                    fx.Sprite(FxShape.Spark, at, 0.26f * beat, Fx.Fade(Color.White, k * grow * beat), depth: true);
                }
                break;
            case SideCondition.ToxicSpikes:
                for (int i = 0; i < 8; i++)
                {
                    float phase = time / (1.4f + 0.5f * R(seed, i, 31)) + R(seed, i, 32), u = phase - MathF.Floor(phase);
                    var at = feet + Out((i + R(seed + (int)phase, i, 33)) * MathF.Tau / 8f) * round * (1f + 0.3f * R(seed, i, 34)) + Vector3.UnitY * (0.15f + 0.7f * u);
                    fx.Sprite(FxShape.Dot, at, 0.07f, Fx.Fade(Rgb(120, 52, 168), 0.5f * k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, depth: true);
                    fx.Sprite(FxShape.Bubble, at, 0.08f, Fx.Fade(Rgb(220, 150, 255), k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, depth: true);
                }
                break;
            case SideCondition.StickyWeb:
                Web(me, time, k, grow, seed, fx);
                break;
            case SideCondition.Rainbow:
            {
                // Over the whole side and behind it, both its feet on the land
                var across = new Vector3(-toward.Z, 0f, toward.X);
                float wide = round + 1.5f, high = MathF.Max(me.Tall * 1.5f, 1.9f);
                var bands = new[] { Rgb(255, 92, 92), Rgb(255, 164, 60), Rgb(255, 232, 92), Rgb(96, 214, 116), Rgb(92, 156, 255), Rgb(176, 120, 255) };
                for (int b = 0; b < bands.Length; b++)
                {
                    var arc = new Vector3[25];
                    for (int i = 0; i < arc.Length; i++)
                    {
                        float a = MathF.PI * i / (arc.Length - 1f) * grow;
                        arc[i] = feet - toward * (me.HalfWidth + 0.5f) + across * (MathF.Cos(a) * (wide - 0.13f * b)) + Vector3.UnitY * (0.05f + MathF.Sin(a) * (high - 0.13f * b));
                    }
                    fx.Ribbon(arc, 0.2f, Fx.Fade(bands[b], 0.62f * k * (0.85f + 0.15f * MathF.Sin(time * 0.9f - b))), FxBlend.Alpha, depth: true);
                }
                break;
            }
            case SideCondition.SeaOfFire:
            case SideCondition.GMaxWildfire:
                Burning(feet, round, time, k, grow, seed, fx, rocks: false);
                break;
            case SideCondition.GMaxVolcalith:
                Burning(feet, round, time, k, grow, seed, fx, rocks: true);
                break;
            case SideCondition.Swamp:
                for (int i = 0; i < 13; i++)
                    fx.Flat(FxShape.Smoke, feet + Out(i * 2.399f) * round * 1.5f * MathF.Sqrt((i + 0.5f) / 13f) + Vector3.UnitY * 0.03f, Vector3.UnitY, round * 0.85f * grow, Fx.Fade(i % 3 == 0 ? Rgb(92, 96, 44) : Rgb(66, 60, 36), 0.72f * k), FxBlend.Alpha, i * 1.3f);
                // (mud between the blades, or the grass stands over all of it)
                for (int i = 0; i < 16; i++)
                    fx.Sprite(FxShape.Smoke, feet + Out(i * 2.399f + 0.7f) * round * 1.5f * MathF.Sqrt((i + 0.5f) / 16f) + Vector3.UnitY * 0.1f, 0.42f * grow, Fx.Fade(i % 2 == 0 ? Rgb(86, 72, 40) : Rgb(70, 74, 38), 0.6f * k), FxBlend.Alpha, i, depth: true);
                for (int i = 0; i < 12; i++)
                {
                    float phase = time / (1.8f + 0.7f * R(seed, i, 4)) + R(seed, i, 5), u = phase - MathF.Floor(phase);
                    var at = feet + Out(R(seed + (int)phase, i, 6) * MathF.Tau) * round * (0.5f + 0.95f * R(seed + (int)phase, i, 7)) + Vector3.UnitY * (0.1f + 0.16f * u);
                    fx.Sprite(FxShape.Dot, at, 0.06f + 0.11f * u, Fx.Fade(Rgb(84, 86, 44), 0.9f * k * grow * MathF.Min(1f, (1f - u) * 8f)), FxBlend.Alpha, depth: true);
                    fx.Sprite(FxShape.Bubble, at, 0.07f + 0.13f * u, Fx.Fade(Rgb(206, 214, 150), k * grow * MathF.Min(1f, (1f - u) * 8f)), FxBlend.Alpha, depth: true);
                }
                break;
            case SideCondition.GMaxCannonade:
                // Water that turns about them, and its spray
                for (int i = 0; i < 34; i++)
                {
                    float a = i * MathF.Tau / 34f - time * 1.7f, far = round * (1.15f + 0.22f * (i % 3));
                    fx.Streak(FxShape.Smoke, feet + Out(a) * far + Vector3.UnitY * (0.12f + 0.14f * (i % 3) + 0.06f * MathF.Sin(time * 3f + i)), new Vector3(MathF.Sin(a), 0f, -MathF.Cos(a)), 0.2f, 3f, Fx.Fade(i % 3 == 0 ? Rgb(226, 244, 255) : Rgb(72, 148, 232), 0.62f * k * grow), FxBlend.Alpha, depth: true);
                    if (i % 3 == 0) fx.Sprite(FxShape.Drop, feet + Out(a) * far + Vector3.UnitY * (0.3f + 0.5f * MathF.Abs(MathF.Sin(time * 2.4f + i))), 0.1f, Fx.Fade(Rgb(150, 210, 255), 0.9f * k * grow), FxBlend.Alpha, depth: true);
                }
                break;
            case SideCondition.GMaxVineLash:
                for (int v = 0; v < 6; v++)
                {
                    // Vines out of the ground that whip and draw back
                    float a = v * MathF.Tau / 6f + 0.4f, lash = MathF.Sin(time * 2.6f + v * 1.9f);
                    var foot = feet + Out(a) * round * 1.25f;
                    var vine = new Vector3[9];
                    for (int i = 0; i < 9; i++)
                    {
                        float u = i / 8f;
                        vine[i] = foot + Vector3.UnitY * (MathF.Sin(u * 1.9f) * (0.8f + me.Tall * 0.45f) * grow) + Out(a + MathF.PI * 0.5f) * (0.55f * lash * u * u) - Out(a) * (0.7f * u * u);
                    }
                    fx.Ribbon(vine, 0.2f, Fx.Fade(Rgb(44, 112, 52), 0.95f * k), FxBlend.Alpha, depth: true);
                    fx.Ribbon(vine, 0.08f, Fx.Fade(Rgb(150, 224, 110), 0.9f * k), FxBlend.Alpha, depth: true);
                    for (int i = 2; i < 9; i += 3) fx.Sprite(FxShape.Leaf, vine[i], 0.17f, Fx.Fade(Rgb(92, 180, 84), k * grow), FxBlend.Alpha, a + i, depth: true);
                }
                break;
        }
        if (view.ArrivingFromABlow) Flood(view, BattleFieldFx.ArrivalColour(what), me, round * 2.2f, fx);
    }

    // Brought by a blow (a Max Move's), it comes out over the ground from whoever it struck
    private static void Flood(ConditionView view, Color colour, in LandStanding from, float reach, FxList fx)
    {
        float u = Math.Clamp(view.Age / BattleAnimator.BlowArrivalTime, 0f, 1f), far = MathF.Max(0.3f, reach * Fx.EaseOut(u));
        fx.Flat(FxShape.Glow, from.Feet + Vector3.UnitY * 0.05f, Vector3.UnitY, far, Fx.Fade(colour, 0.7f * (1f - u * u)), FxBlend.Alpha);
        fx.Flat(FxShape.Ring, from.Feet + Vector3.UnitY * 0.06f, Vector3.UnitY, far * 1.35f, Fx.Fade(colour, 1f - u * u), FxBlend.Alpha);
    }

    /// <summary>A screen's pane: a curved wall of coloured glass before whoever is behind it, as high as they are and no higher than two metres, set with hexagons that light up by turns.</summary>
    private static void Pane(in LandStanding me, Vector3 toward, float far, float time, float k, float grow, int seed, Color glass, Color light, FxList fx)
    {
        float high = Math.Clamp(me.Tall * 1.05f, 0.9f, 2f) * grow, arc = 1.02f * (0.35f + 0.65f * grow);
        var across = new Vector3(-toward.Z, 0f, toward.X);
        var feet = me.Feet;
        Vector3 At(float u, float y) => feet + toward * (MathF.Cos(u * arc) * far) + across * (MathF.Sin(u * arc) * far) + Vector3.UnitY * y;
        Vector3[] Along(float y)
        {
            var line = new Vector3[15];
            for (int i = 0; i < 15; i++) line[i] = At(i / 7f - 1f, y);
            return line;
        }
        float breathe = 0.88f + 0.12f * MathF.Sin(time * 1.6f + seed);
        // (in courses: one band as high as all of it would turn on its side where the curve runs away from the eye)
        const int courses = 7;
        for (int i = 0; i < courses; i++) fx.Ribbon(Along(high * (i + 0.5f) / courses), high / courses * 2f, Fx.Fade(glass, 0.3f * k * breathe), FxBlend.Alpha, depth: true);
        fx.Ribbon(Along(high), 0.07f, Fx.Fade(light, 0.95f * k), FxBlend.Alpha, depth: true);
        fx.Ribbon(Along(0.06f), 0.06f, Fx.Fade(glass, 0.9f * k), FxBlend.Alpha, depth: true);
        foreach (float end in stackalloc[] { -1f, 1f }) fx.Ribbon(new[] { At(end, 0.04f), At(end, high) }, 0.07f, Fx.Fade(light, 0.8f * k), FxBlend.Alpha, depth: true);
        int rows = high > 1.3f ? 3 : 2;
        for (int row = 0; row < rows; row++)
            for (int i = 0; i < 9; i++)
            {
                float u = (i + 0.5f + (row % 2 == 0 ? 0f : 0.5f)) / 9.5f * 2f - 1f, lit = MathF.Max(0f, MathF.Sin(time * 1.9f - i * 0.7f - row * 1.1f + seed));
                fx.Sprite(FxShape.Hex, At(u, high * (row + 0.5f) / rows), high * 0.52f / rows, Fx.Fade(light, k * (0.2f + 0.5f * lit * lit * lit)), FxBlend.Alpha, depth: true);
            }
    }

    private static void Aurora(in LandStanding me, Vector3 toward, float time, float k, float grow, int seed, FxList fx)
    {
        float high = Math.Clamp(me.Tall * 1.2f, 1.1f, 2.3f), far = me.Round + 0.5f;
        var across = new Vector3(-toward.Z, 0f, toward.X);
        var colours = new[] { Rgb(88, 255, 180), Rgb(112, 214, 255), Rgb(224, 128, 255) };
        for (int band = 0; band < 3; band++)
        {
            var line = new Vector3[21];
            for (int i = 0; i < 21; i++)
            {
                float u = i / 10f - 1f, a = u * 1.9f, wave = MathF.Sin(u * 7f + time * (1.1f + 0.25f * band) + seed + band * 1.4f);
                line[i] = me.Feet + (toward * MathF.Cos(a) + across * MathF.Sin(a)) * (far + 0.18f * band + 0.12f * wave) + Vector3.UnitY * ((0.3f + 0.3f * band) * high + 0.1f * wave) * grow;
            }
            fx.Ribbon(line, high * 0.62f * grow, Fx.Fade(colours[band], 0.46f * k * (0.8f + 0.2f * MathF.Sin(time * 0.8f + band * 2.1f))), FxBlend.Alpha, depth: true);
        }
        for (int i = 0; i < 12; i++)
        {
            float phase = time / (1.3f + 0.4f * R(seed, i, 1)) + R(seed, i, 2), u = phase - MathF.Floor(phase), a = Fx.Signed(seed + (int)phase, i, 3) * 1.9f;
            fx.Sprite(FxShape.Spark, me.Feet + (toward * MathF.Cos(a) + across * MathF.Sin(a)) * far + Vector3.UnitY * (high * (1f - 0.8f * u)) * grow, 0.11f, Fx.Fade(Color.White, k * grow * MathF.Sin(u * MathF.PI)), depth: true);
        }
    }

    /// <summary>A web strung over the blades of the grass, a hand's width off the ground.</summary>
    private static void Web(in LandStanding me, float time, float k, float grow, int seed, FxList fx)
    {
        const int spokes = 12;
        const float over = 0.3f;
        float far = me.Round * 1.5f, turn = R(seed, 0, 1);
        var silver = Rgb(244, 247, 252);
        var feet = me.Feet;
        Vector3 At(float spoke, float share) => feet + Out(turn + spoke * MathF.Tau / spokes) * far * share + Vector3.UnitY * (over + 0.05f * MathF.Sin(time * 1.1f + spoke));
        for (int i = 0; i < spokes; i++) fx.Ribbon(new[] { At(i, 0.06f), At(i, 0.5f * grow), At(i, 1f * grow), feet + Out(turn + i * MathF.Tau / spokes) * far * 1.08f * grow + Vector3.UnitY * 0.02f }, 0.055f, Fx.Fade(silver, 0.9f * k), FxBlend.Alpha, depth: true);
        for (int ring = 0; ring < 5; ring++)
        {
            float share = 0.2f + 0.18f * ring;
            if (share > grow) break;
            var line = new Vector3[spokes * 2 + 1];
            for (int i = 0; i < line.Length; i++) line[i] = At(i * 0.5f, share * (i % 2 == 1 ? 0.9f : 1f));
            fx.Ribbon(line, 0.045f, Fx.Fade(silver, 0.82f * k), FxBlend.Alpha, depth: true);
        }
        for (int i = 0; i < 7; i++)
        {
            float phase = time / (1.6f + 0.4f * R(seed, i, 2)) + R(seed, i, 4), u = phase - MathF.Floor(phase);
            fx.Sprite(FxShape.Spark, At((int)(R(seed + (int)phase, i, 5) * spokes), 0.25f + 0.7f * R(seed + (int)phase, i, 6)), 0.14f, Fx.Fade(Color.White, k * grow * MathF.Sin(u * MathF.PI)), depth: true);
        }
    }

    private static void Burning(Vector3 feet, float round, float time, float k, float grow, int seed, FxList fx, bool rocks)
    {
        for (int i = 0; i < 8; i++)
            fx.Flat(FxShape.Smoke, feet + Out(i * MathF.Tau / 8f) * round * 1.15f + Vector3.UnitY * 0.03f, Vector3.UnitY, round * 0.7f * grow, Fx.Fade(rocks ? Rgb(64, 44, 36) : Rgb(48, 24, 14), 0.6f * k), FxBlend.Alpha, i);
        for (int i = 0; i < 34; i++)
        {
            float phase = time * (1.1f + 0.6f * R(seed, i, 1)) + R(seed, i, 2), u = phase - MathF.Floor(phase), a = i * 2.399f, far = round * (0.95f + 0.6f * R(seed, i, 3));
            float big = (0.24f + 0.16f * R(seed, i, 4)) * (1f - 0.55f * u) * grow;
            var at = feet + Out(a) * far + Vector3.UnitY * (0.14f + 0.62f * u);
            if (rocks && i % 3 == 0) fx.Sprite(FxShape.Rock, at with { Y = feet.Y + 0.28f + 0.1f * MathF.Sin(time * 2f + i) }, 0.2f, Fx.Fade(Rgb(178, 92, 58), k * grow), FxBlend.Alpha, i, depth: true);
            else fx.Sprite(FxShape.Flame, at, big, Fx.Fade(i % 3 == 0 ? Rgb(255, 206, 82) : Rgb(255, 112, 28), 0.95f * k * MathF.Min(1f, (1f - u) * 2.5f)), FxBlend.Alpha, 0.2f * MathF.Sin(time * 5f + i), depth: true);
        }
        for (int i = 0; i < 8; i++)
        {
            float phase = time * 0.7f + R(seed, i, 7), u = phase - MathF.Floor(phase);
            fx.Sprite(FxShape.Ember, feet + Out(i * 0.8f + (int)phase) * round + Vector3.UnitY * (0.4f + 1.6f * u), 0.07f, Fx.Fade(Rgb(255, 176, 70), k * grow * (1f - u)), depth: true);
        }
    }

    // ------------------------------------------------------------------ the whole field

    /// <summary>A terrain or a room over the whole field, or Gravity's weight on it.</summary>
    public static void Field(FieldCondition what, ConditionView view, float time, in LandStanding own, in LandStanding foe, FxList fx)
    {
        if (!view.Visible) return;
        float k = view.Strength, grow = Fx.EaseOut(view.Arrival);
        if (grow <= 0f) return;
        int seed = view.Seed;
        var middle = (own.Feet + foe.Feet) * 0.5f;
        var back = BattleFrame.StageBack;
        var across = new Vector3(-back.Z, 0f, back.X);
        float half = Vector3.Distance(own.Feet, foe.Feet) * 0.5f + Past;
        // A place on the field by two numbers, evenly over it, its edge rounded
        Vector3 On(float a, float b)
        {
            float turn = a * MathF.Tau, out_ = MathF.Sqrt(b) * grow;
            return middle + back * (MathF.Cos(turn) * out_ * half) + across * (MathF.Sin(turn) * out_ * Aside);
        }
        void Wash(Color colour, float share)
        {
            for (int i = 0; i < 14; i++) fx.Flat(FxShape.Glow, On(i * 0.381966f, (i + 0.5f) / 14f) + Vector3.UnitY * 0.04f, Vector3.UnitY, 3.4f, Fx.Fade(colour, share * k * grow * (0.85f + 0.15f * MathF.Sin(time * 1.1f + i))), FxBlend.Alpha);
        }
        switch (what)
        {
            case FieldCondition.TrickRoom:
                Room(middle, back, across, half, time, k, grow, fx);
                break;

            case FieldCondition.Gravity:
                Wash(Rgb(58, 34, 96), 0.3f);
                for (int i = 0; i < 3; i++)
                {
                    // Pressed down ring after ring, drawn in to the middle
                    float u = time * 0.5f + i / 3f;
                    u -= MathF.Floor(u);
                    fx.Flat(FxShape.Ring, middle + Vector3.UnitY * 0.06f, Vector3.UnitY, half * 1.2f * (1f - 0.8f * u), Fx.Fade(Rgb(190, 150, 255), 0.6f * k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha);
                }
                for (int i = 0; i < 46; i++)
                {
                    float phase = time / (0.9f + 0.5f * R(seed, i, 1)) + R(seed, i, 2), u = phase - MathF.Floor(phase);
                    int round = seed + (int)MathF.Floor(phase);
                    fx.Streak(FxShape.Streak, On(R(round, i, 3), R(round, i, 4)) + Vector3.UnitY * (0.1f + 2.7f * (1f - u * u)), -Vector3.UnitY, 0.13f, 4.2f, Fx.Fade(Rgb(206, 180, 255), 0.85f * k * grow * Math.Clamp(MathF.Min(u * 5f, (1f - u) * 7f), 0f, 1f)), FxBlend.Alpha, depth: true);
                }
                break;

            case FieldCondition.WonderRoom or FieldCondition.MagicRoom:
                for (int i = 0; i < 18; i++)
                {
                    bool magic = what == FieldCondition.MagicRoom;
                    var at = On(i * 0.381966f, 0.55f + 0.45f * (i + 0.5f) / 18f) + Vector3.UnitY * (0.6f + 1.5f * R(seed, i, 2) + 0.14f * MathF.Sin(time * 1.3f + i * 2.1f)) * grow;
                    if (magic)
                    {
                        float pulse = 0.65f + 0.35f * MathF.Sin(time * 1.5f + i * 1.7f);
                        fx.Sprite(FxShape.Glow, at, 0.42f, Fx.Fade(Rgb(255, 110, 206), 0.45f * k * pulse), FxBlend.Alpha, depth: true);
                        fx.Sprite(FxShape.Orb, at, 0.2f, Fx.Fade(Rgb(255, 176, 232), 0.95f * k * pulse), FxBlend.Alpha, time * 0.3f, depth: true);
                    }
                    else
                    {
                        float face = MathF.Cos(time * 1.5f + i * 1.3f);
                        fx.Sprite(FxShape.Hex, at, 0.3f * (0.4f + 0.6f * MathF.Abs(face)), Fx.Fade(face >= 0f ? Rgb(86, 236, 222) : Rgb(120, 104, 255), 0.85f * k), FxBlend.Alpha, time * 0.5f + i, depth: true);
                    }
                }
                Edge(what == FieldCondition.MagicRoom ? Rgb(255, 120, 208) : Rgb(96, 220, 226));
                break;

            case FieldCondition.ElectricTerrain:
                Wash(Rgb(255, 226, 60), 0.3f);
                for (int i = 0; i < 9; i++)
                {
                    // A crack of lightning along the ground, somewhere new each time
                    float phase = time / (0.5f + 0.35f * R(seed, i, 1)) + R(seed, i, 2), u = phase - MathF.Floor(phase);
                    if (u > 0.45f) continue;
                    int round = seed + (int)MathF.Floor(phase);
                    var at = On(R(round, i, 3), R(round, i, 4));
                    float way = R(round, i, 5) * MathF.Tau;
                    var bolt = new Vector3[7];
                    for (int p = 0; p < 7; p++) bolt[p] = at + Out(way) * (p * 0.3f - 0.9f) + Out(way + MathF.PI / 2f) * (Fx.Signed(round, i * 9 + p, 6) * 0.22f) + Vector3.UnitY * (0.16f + 0.16f * R(round, i * 9 + p, 7));
                    float lit = k * grow * MathF.Sin(u / 0.45f * MathF.PI);
                    fx.Ribbon(bolt, 0.2f, Fx.Fade(Rgb(255, 208, 40), 0.75f * lit), FxBlend.Alpha, depth: true);
                    fx.Ribbon(bolt, 0.07f, Fx.Fade(Rgb(255, 255, 226), lit), FxBlend.Alpha, depth: true);
                }
                for (int i = 0; i < 24; i++)
                {
                    float phase = time / (0.8f + 0.5f * R(seed, i, 11)) + R(seed, i, 12), u = phase - MathF.Floor(phase);
                    int round = seed + (int)MathF.Floor(phase);
                    fx.Sprite(FxShape.Spark, On(R(round, i, 13), R(round, i, 14)) + Vector3.UnitY * (0.15f + 0.9f * u), 0.15f, Fx.Fade(Rgb(255, 244, 130), k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, i + time * 3f, depth: true);
                }
                Edge(Rgb(255, 232, 90));
                break;

            case FieldCondition.GrassyTerrain:
                Wash(Rgb(58, 214, 84), 0.34f);
                for (int i = 0; i < 62; i++)
                {
                    float sway = 0.25f * MathF.Sin(time * 1.6f + i * 1.3f), tall = (0.42f + 0.3f * R(seed, i, 2)) * grow;
                    var up = Vector3.Normalize(new Vector3(sway, 1f, 0.3f * Fx.Signed(seed, i, 3)));
                    fx.Streak(FxShape.Leaf, On(i * 0.381966f, (i + 0.5f) / 62f) + up * tall * 0.5f, up, tall * 0.085f, 6.5f, Fx.Fade(i % 3 == 0 ? Rgb(176, 246, 112) : i % 3 == 1 ? Rgb(92, 218, 88) : Rgb(64, 190, 92), 0.95f * k), FxBlend.Alpha, depth: true);
                }
                for (int i = 0; i < 12; i++)
                {
                    float phase = time / 2.6f + R(seed, i, 7), u = phase - MathF.Floor(phase);
                    fx.Sprite(FxShape.Glow, On(R(seed + (int)phase, i, 8), R(seed + (int)phase, i, 9)) + Vector3.UnitY * (0.2f + 1.3f * u), 0.1f, Fx.Fade(Rgb(206, 255, 150), 0.9f * k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, depth: true);
                }
                Edge(Rgb(140, 244, 120));
                break;

            case FieldCondition.MistyTerrain:
                Wash(Rgb(255, 96, 196), 0.42f);
                for (int i = 0; i < 40; i++)
                {
                    var at = On(i * 0.381966f + 0.004f * time * (i % 2 == 0 ? 1f : -1f), (i + 0.5f) / 40f) + Vector3.UnitY * (0.24f + 0.3f * R(seed, i, 2));
                    fx.Sprite(FxShape.Smoke, at, 0.72f + 0.36f * R(seed, i, 3), Fx.Fade(i % 3 == 0 ? Rgb(255, 226, 246) : Rgb(255, 140, 214), 0.44f * k * grow * (0.8f + 0.2f * MathF.Sin(time + i))), FxBlend.Alpha, i + time * 0.12f, depth: true);
                }
                for (int i = 0; i < 14; i++)
                {
                    float phase = time / 1.9f + R(seed, i, 5), u = phase - MathF.Floor(phase);
                    fx.Sprite(FxShape.Spark, On(R(seed + (int)phase, i, 6), R(seed + (int)phase, i, 7)) + Vector3.UnitY * (0.3f + 1.1f * u), 0.13f, Fx.Fade(Color.White, k * grow * MathF.Sin(u * MathF.PI)), rotation: time, depth: true);
                }
                Edge(Rgb(255, 176, 226));
                break;

            case FieldCondition.PsychicTerrain:
                Wash(Rgb(168, 40, 255), 0.5f);
                for (int i = 0; i < 16; i++) fx.Sprite(FxShape.Glow, On(i * 0.381966f + 0.2f, (i + 0.5f) / 16f) + Vector3.UnitY * 0.25f, 1.25f, Fx.Fade(Rgb(190, 70, 255), 0.3f * k * grow * (0.8f + 0.2f * MathF.Sin(time * 1.4f + i * 2f))), FxBlend.Alpha, depth: true);
                for (int i = 0; i < 5; i++)
                {
                    // Rings that open slowly all over it and run into one another
                    float phase = time / 2.8f + i * 0.2f, u = phase - MathF.Floor(phase);
                    int round = seed + (int)MathF.Floor(phase);
                    fx.Flat(FxShape.Ring, On(R(round, i, 1), 0.5f * R(round, i, 2)) + Vector3.UnitY * 0.07f, Vector3.UnitY, 0.5f + 3.6f * u, Fx.Fade(Rgb(240, 170, 255), 0.85f * k * grow * (1f - u) * MathF.Min(1f, u * 6f)), FxBlend.Alpha);
                }
                for (int i = 0; i < 26; i++)
                {
                    float phase = time / (2f + 0.7f * R(seed, i, 3)) + R(seed, i, 4), u = phase - MathF.Floor(phase);
                    int round = seed + (int)MathF.Floor(phase);
                    fx.Sprite(FxShape.Orb, On(R(round, i, 5), R(round, i, 6)) + Vector3.UnitY * (0.15f + 1.5f * u), 0.17f, Fx.Fade(i % 2 == 0 ? Rgb(232, 150, 255) : Rgb(150, 170, 255), k * grow * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, time, depth: true);
                }
                Edge(Rgb(214, 130, 255));
                break;
        }
        // Where it ends on the land: a thin band of its colour over the grass
        void Edge(Color colour)
        {
            var line = new Vector3[49];
            for (int i = 0; i < 49; i++) line[i] = On(i / 48f, 1f) + Vector3.UnitY * (0.16f + 0.05f * MathF.Sin(time * 2f + i * 0.9f));
            fx.Ribbon(line, 0.34f, Fx.Fade(colour, 0.5f * k * grow), FxBlend.Alpha, depth: true);
        }
        if (view.ArrivingFromABlow) Flood(view, BattleFieldFx.ArrivalColour(what), view.From!.Value.Side == BattleSide.Player ? own : foe, half * 1.5f, fx);
    }

    /// <summary>
    /// Trick Room: a room of violet lines stood over the field, its floor bent to the land, its four corners upright and the lines
    /// of its walls and of its ceiling between them, a light going along them by turns. It is open nowhere, since the camera
    /// stands inside it or out of it as it likes, and thin enough to see through everywhere.
    /// </summary>
    private static void Room(Vector3 middle, Vector3 back, Vector3 across, float half, float time, float k, float grow, FxList fx)
    {
        var violet = Rgb(206, 84, 255);
        var pale = Rgb(246, 206, 255);
        float wide = Aside * 0.92f;
        int n = 0;
        // (a line on the land is taken in steps, or it would go through a hump)
        void Line(Vector3 a, Vector3 b, float width, float share, bool bends)
        {
            var mid = (a + b) * 0.5f;
            (a, b) = (Vector3.Lerp(mid, a, grow), Vector3.Lerp(mid, b, grow));
            int steps = bends ? 14 : 1;
            var line = new Vector3[steps + 1];
            for (int i = 0; i <= steps; i++) line[i] = Vector3.Lerp(a, b, i / (float)steps);
            float lit = 0.72f + 0.28f * MathF.Sin(time * 1.8f - n++ * 0.7f);
            fx.Ribbon(line, width * 2.6f, Fx.Fade(violet, 0.4f * share * k * lit), FxBlend.Alpha, depth: true);
            fx.Ribbon(line, width, Fx.Fade(pale, share * k * lit), FxBlend.Alpha, depth: true);
        }
        Vector3 At(float along, float aside, float up) => middle + back * (along * half) + across * (aside * wide) + Vector3.UnitY * up;
        const float floor = 0.14f;
        for (int i = 0; i <= 6; i++) Line(At(i / 3f - 1f, -1f, floor), At(i / 3f - 1f, 1f, floor), 0.075f, 0.9f, true);
        for (int i = 0; i <= 4; i++) Line(At(-1f, i / 2f - 1f, floor), At(1f, i / 2f - 1f, floor), 0.075f, 0.9f, true);
        float high = RoomHigh * grow;
        foreach (float along in stackalloc[] { -1f, 1f })
            foreach (float aside in stackalloc[] { -1f, 1f })
                Line(At(along, aside, 0f), At(along, aside, high), 0.09f, 1f, false);
        foreach (float up in stackalloc[] { high * 0.5f, high })
        {
            foreach (float along in stackalloc[] { -1f, 1f }) Line(At(along, -1f, up), At(along, 1f, up), 0.06f, 0.75f, false);
            foreach (float aside in stackalloc[] { -1f, 1f }) Line(At(-1f, aside, up), At(1f, aside, up), 0.06f, 0.75f, false);
        }
        foreach (float along in stackalloc[] { -0.34f, 0.34f })
            foreach (float aside in stackalloc[] { -1f, 1f }) Line(At(along, aside, 0f), At(along, aside, high), 0.06f, 0.7f, false);
    }

    // ------------------------------------------------------------------ what waits

    /// <summary>A Wish's star or the mote of an attack sent ahead, over the head of whoever stands there.</summary>
    public static void Waits(PlaceCondition what, ConditionView view, float time, in LandStanding me, FxList fx)
    {
        if (!view.Visible) return;
        float k = view.Strength, grow = Fx.EaseOut(view.Arrival), turn = time * 2.1f + view.Seed;
        var over = me.Feet + Vector3.UnitY * (me.Tall + 0.45f + 0.06f * MathF.Sin(time * 1.5f + view.Seed));
        if (what == PlaceCondition.Wish)
        {
            var gold = Rgb(255, 216, 84);
            fx.Sprite(FxShape.Glow, over, 0.5f, Fx.Fade(gold, 0.55f * k * grow), FxBlend.Alpha, depth: true);
            fx.Sprite(FxShape.Star, over, 0.24f * (0.4f + 0.6f * grow), Fx.Fade(gold, k), FxBlend.Alpha, 0.15f * MathF.Sin(time * 0.9f), depth: true);
            fx.Sprite(FxShape.Spark, over, 0.42f * (0.5f + 0.5f * MathF.Sin(time * 2.6f)), Fx.Fade(Color.White, 0.6f * k * grow), rotation: time * 0.4f, depth: true);
            return;
        }
        bool doom = what == PlaceCondition.DoomDesire;
        var colour = doom ? Rgb(214, 224, 246) : Rgb(224, 88, 244);
        var at = over + new Vector3(MathF.Cos(turn) * 0.16f, 0.2f, MathF.Sin(turn) * 0.16f);
        fx.Sprite(FxShape.Glow, at, 0.46f, Fx.Fade(colour, 0.5f * k * grow), FxBlend.Alpha, depth: true);
        fx.Sprite(FxShape.Orb, at, 0.19f * (0.4f + 0.6f * grow), Fx.Fade(colour, k), FxBlend.Alpha, time, depth: true);
        float ring = time / 1.5f + R(view.Seed, 0, 7);
        ring -= MathF.Floor(ring);
        fx.Sprite(FxShape.Ring, at, 0.28f + 0.5f * ring, Fx.Fade(colour, (1f - ring) * 0.9f * k * grow), FxBlend.Alpha, depth: true);
        if (doom) fx.Sprite(FxShape.Cross, at, 0.3f, Fx.Fade(Color.White, 0.8f * k * grow), rotation: MathF.PI / 4f, depth: true);
    }

    // ------------------------------------------------------------------ a weather on the ground

    /// <summary>
    /// What a weather a move called does on the ground about the two; what falls out of the sky is the open world's own
    /// (<see cref="OpenWorld.IOpenGuest.Called"/>): rings where the rain lands, stones of hail that hop, sand that smokes along
    /// the ground, gusts of the strong winds.
    /// </summary>
    public static void Weather(BattleWeather weather, float share, float time, float length, FxList fx)
    {
        if (share <= 0.01f) return;
        var back = BattleFrame.StageBack;
        var across = new Vector3(-back.Z, 0f, back.X);
        float half = length * 0.5f + 5f;
        Vector3 On(int i, int round) => (BattleFrame.StageMiddle + back * (Fx.Signed(round, i, 1) * half) + across * (Fx.Signed(round, i, 2) * 7f)) with { Y = BattleFrame.Floor };
        switch (weather)
        {
            case BattleWeather.Rain or BattleWeather.HeavyRain:
                for (int i = 0; i < (weather == BattleWeather.Rain ? 46 : 80); i++)
                {
                    float phase = time / (0.5f + 0.35f * R(7, i, 3)) + R(7, i, 4), u = phase - MathF.Floor(phase);
                    var at = On(i, (int)MathF.Floor(phase));
                    if (i % 2 == 0) fx.Flat(FxShape.Ring, at + Vector3.UnitY * 0.03f, Vector3.UnitY, 0.08f + 0.26f * Fx.EaseOut(u), Fx.Fade(Rgb(226, 238, 252), 0.7f * share * (1f - u)), FxBlend.Alpha);
                    else if (u < 0.5f) fx.Sprite(FxShape.Drop, at + Vector3.UnitY * (0.08f + 0.5f * u * (0.5f - u) * 4f), 0.045f, Fx.Fade(Rgb(214, 232, 255), share), FxBlend.Alpha, depth: true);
                }
                break;
            case BattleWeather.Hail:
                for (int i = 0; i < 60; i++)
                {
                    float phase = time / (0.7f + 0.4f * R(9, i, 3)) + R(9, i, 4), u = phase - MathF.Floor(phase);
                    int round = (int)MathF.Floor(phase);
                    // One hop off the ground, a little onward
                    fx.Sprite(FxShape.Dot, On(i, round) + Out(R(round, i, 5) * MathF.Tau) * 0.35f * u + Vector3.UnitY * (0.06f + 1.6f * u * (1f - u)), 0.07f + 0.04f * R(9, i, 6), Fx.Fade(Rgb(238, 246, 255), share * MathF.Min(1f, (1f - u) * 3f)), FxBlend.Alpha, depth: true);
                }
                break;
            case BattleWeather.Sandstorm:
                for (int i = 0; i < 44; i++)
                {
                    float phase = time / (1.1f + 0.7f * R(11, i, 3)) + R(11, i, 4), u = phase - MathF.Floor(phase), ends = Math.Clamp(MathF.Min(u, 1f - u) * 4f, 0f, 1f);
                    int round = (int)MathF.Floor(phase);
                    var at = BattleFrame.StageMiddle + back * (Fx.Signed(round, i, 1) * half) + across * (9f - 18f * u) + Vector3.UnitY * (0.2f + 1.9f * R(round, i, 2) * R(round, i, 2) + 0.15f * MathF.Sin(time * 3f + i));
                    if (i % 3 == 0) fx.Sprite(FxShape.Smoke, at, 0.9f + 0.7f * R(11, i, 5), Fx.Fade(Rgb(226, 196, 142), 0.3f * share * ends), FxBlend.Alpha, i + time, depth: true);
                    else Gust(fx, at, across, 2f, 0.05f, Fx.Fade(Rgb(240, 216, 166), 0.75f * share * ends));
                }
                break;
            case BattleWeather.StrongWinds:
                for (int i = 0; i < 60; i++)
                {
                    float phase = time / (0.7f + 0.5f * R(13, i, 3)) + R(13, i, 4), u = phase - MathF.Floor(phase), ends = Math.Clamp(MathF.Min(u, 1f - u) * 4f, 0f, 1f);
                    int round = (int)MathF.Floor(phase);
                    var at = BattleFrame.StageMiddle + back * (Fx.Signed(round, i, 1) * half) + across * (10f - 20f * u) + Vector3.UnitY * (0.3f + 3.2f * R(round, i, 2) + 0.3f * MathF.Sin(u * 6f + i));
                    if (i % 5 == 0) fx.Sprite(FxShape.Leaf, at, 0.11f, Fx.Fade(Rgb(120, 172, 76), share * ends), FxBlend.Alpha, i + time * 7f, depth: true);
                    else Gust(fx, at, across + Vector3.UnitY * 0.1f * MathF.Sin(i), 3f, 0.07f, Fx.Fade(Rgb(240, 250, 255), 0.7f * share * ends));
                }
                break;
        }
    }
}
