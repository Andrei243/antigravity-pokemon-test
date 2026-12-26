using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Nimbasa City's Ferris wheel (style guide, "Livelier land", "The great wheel"): a wheel of twelve cabins turning over the
/// hall of its station, which is the building the world has there. This says where every part of it is at a moment, in tiles
/// from its foot on the hall's roof (x east, y up, as they look on the picture: the renderer stretches y as it does everything upright).
/// GPU-free; the picture's alone.
/// </summary>
internal static class FerrisWheel
{
    /// <summary>The model whose building it stands on.</summary>
    public const string Model = "c04_fwheel";

    public const int Cabins = 12, Bulbs = 48;
    public const float Radius = 4.5f, HubHeight = 5.6f, TurnSeconds = 48f;

    /// <summary>How high the roof it stands on is, in tiles (a flat-roofed building of one storey), and how far in from the hall's front it stands.</summary>
    public const float RoofHeight = (BuildingArt.GroundStorey + BuildingArt.TopBand) / 32f, SetIn = 0.8f;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    internal static readonly Color Steel = Rgb(232, 236, 244), Inner = Rgb(228, 104, 148), Leg = Rgb(208, 214, 228), Shoe = Rgb(112, 118, 146), Hub = Rgb(250, 208, 84);

    /// <summary>The cabins' colours, going round.</summary>
    internal static readonly Color[] Paint = { Rgb(236, 92, 92), Rgb(250, 184, 72), Rgb(112, 200, 112), Rgb(88, 168, 236), Rgb(168, 124, 232), Rgb(244, 134, 186) };

    /// <summary>How far round it is at a moment of the field's clock, in radians; it stands under REDUCE MOTION.</summary>
    public static float TurnAt(double now) => Core.Accessibility.ReduceMotion ? 0.2f : (float)(now / TurnSeconds % 1.0 * Math.Tau);

    /// <summary>A bar of the wheel: its two ends, how wide it is, and its colour.</summary>
    internal readonly record struct Bar(Vector2 From, Vector2 To, float Wide, Color Colour);

    private static Vector2 Rim(float angle, float radius) => new(MathF.Cos(angle) * radius, HubHeight + MathF.Sin(angle) * radius);

    /// <summary>The bars at a turn, the furthest back first: the legs, the spokes, the two rims and the hub.</summary>
    public static void Bars(float turn, List<Bar> into)
    {
        into.Add(new Bar(new(-2.7f, 0f), new(0f, HubHeight), 0.3f, Leg));
        into.Add(new Bar(new(2.7f, 0f), new(0f, HubHeight), 0.3f, Leg));
        // (each leg in a shoe on the roof)
        foreach (float x in new[] { -2.7f, 2.7f }) into.Add(new Bar(new(x - 0.42f, 0.02f), new(x + 0.42f, 0.02f), 0.24f, Shoe));
        for (int i = 0; i < Cabins; i++)
        {
            float a = turn + i * MathF.Tau / Cabins;
            into.Add(new Bar(new(0f, HubHeight), Rim(a, Radius), 0.07f, Steel));
        }
        const int sides = 48;
        foreach (var (radius, wide, colour) in new[] { (Radius * 0.72f, 0.1f, Inner), (Radius, 0.14f, Steel) })
            for (int i = 0; i < sides; i++)
                into.Add(new Bar(Rim(turn + i * MathF.Tau / sides, radius), Rim(turn + (i + 1.05f) * MathF.Tau / sides, radius), wide, colour));
        into.Add(new Bar(new(-0.34f, HubHeight), new(0.34f, HubHeight), 0.68f, Hub));
    }

    /// <summary>Where each cabin hangs at a turn (the middle of its foot) and its colour: always upright under the rim.</summary>
    public static IEnumerable<(Vector2 Foot, Color Colour)> CabinsAt(float turn)
    {
        for (int i = 0; i < Cabins; i++)
        {
            var at = Rim(turn + i * MathF.Tau / Cabins, Radius);
            yield return (at - new Vector2(0f, 0.86f), Paint[i % Paint.Length]);
        }
    }

    /// <summary>The bulbs round the rim at a moment: where, and how brightly each is lit as the light chases round, 0.25 to 1.</summary>
    public static IEnumerable<(Vector2 At, Color Colour, float Lit)> BulbsAt(float turn, double now)
    {
        int chase = Core.Accessibility.ReduceMotion ? 0 : (int)(now * 8.0 % 6.0);
        for (int i = 0; i < Bulbs; i++)
            yield return (Rim(turn + (i + 0.5f) * MathF.Tau / Bulbs, Radius), Paint[i / 2 % Paint.Length], (i + chase) % 6 < 3 ? 1f : 0.25f);
    }

    /// <summary>The wheels of a map: the building each stands on.</summary>
    public static IEnumerable<BuildingInfo> On(Map map)
    {
        foreach (var b in MapStructures.BuildingsOf(map))
            if (b.Model == Model && !b.Annex) yield return b;
    }
}

public sealed partial class WorldRenderer
{
    private Map? wheelsOf;
    private readonly List<Vector3> wheels = new();
    private readonly List<FerrisWheel.Bar> wheelBars = new();

    /// <summary>The great wheel over its hall, in the scene and behind whatever stands before it.</summary>
    private void DrawWheels(Map map, Camera3D camera, LightRig rig, float px, float pz)
    {
        if (wheelsOf != map)
        {
            wheelsOf = map;
            wheels.Clear();
            if (!map.IsIndoors)
                foreach (var b in FerrisWheel.On(map))
                    wheels.Add(new Vector3((b.X0 + b.X1 + 1) / 2f, Relief.At(map, b.X0 + b.Width / 2f, b.Y1 + 0.5f), b.Y1 + 1 - FerrisWheel.SetIn));
        }
        if (wheels.Count == 0) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map), lit = 0.3f + 0.7f * Brightness(rig), turn = FerrisWheel.TurnAt(Life.Now), night = Math.Clamp(rig.LampGlow, 0f, 1f);
        foreach (var foot in wheels)
        {
            if (MathF.Abs(foot.X - px) > 22f || MathF.Abs(foot.Z - pz) > 26f) continue;
            float roof = foot.Y + FerrisWheel.RoofHeight * vs;
            void Corner(Vector2 p, float ahead) { float y = roof + p.Y * vs, z = foot.Z + ahead; Rlgl.Vertex3f(Straighten(camera, pitchDeg, foot.X + p.X, y, z), y, z); }
            wheelBars.Clear();
            FerrisWheel.Bars(turn, wheelBars);
            // (the plain white texture by its id: naught leaves whichever atlas was last in the batch)
            uint plain = Rlgl.GetTextureIdDefault();
            Rlgl.SetTexture(plain);
            float ahead = 0f;
            foreach (var bar in wheelBars)
            {
                var along = Vector2.Normalize(bar.To - bar.From);
                var side = new Vector2(-along.Y, along.X) * bar.Wide / 2f;
                var c = Dimmed(bar.Colour, lit);
                // (each a hair nearer than the last, so they never fight over a texel)
                ahead += 0.0006f;
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Quads);
                Rlgl.Color4ub(c.R, c.G, c.B, 255);
                Corner(bar.From - side, ahead); Corner(bar.To - side, ahead); Corner(bar.To + side, ahead); Corner(bar.From + side, ahead);
                Rlgl.End();
            }
            var atlas = SceneTextures.Wildlife;
            const float cell = WildlifeArt.Cell;
            var src = new Rectangle(WildlifeArt.Cabin % WildlifeArt.Columns * cell, WildlifeArt.Cabin / WildlifeArt.Columns * cell, cell, cell);
            foreach (var (at, colour) in FerrisWheel.CabinsAt(turn))
                DrawUpright(atlas, src, SnapToTexel(foot.X + at.X), foot.Z + 0.08f, roof + at.Y * vs, 1f, vs, Dimmed(colour, lit), camera, pitchDeg);
            // Its bulbs: a chase of colours round the rim after dark, pale by day
            foreach (var (at, colour, glow) in FerrisWheel.BulbsAt(turn, Life.Now))
            {
                float size = 0.08f + 0.05f * night * glow;
                var c = PixelCanvas.Mix(Dimmed(new Color(250, 246, 226, 255), lit), PixelCanvas.Light1(colour, 0.35f), night * glow);
                Rlgl.SetTexture(plain);
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.Begin(DrawMode.Quads);
                Rlgl.Color4ub(c.R, c.G, c.B, 255);
                Corner(at + new Vector2(-size, -size), 0.1f); Corner(at + new Vector2(size, -size), 0.1f); Corner(at + new Vector2(size, size), 0.1f); Corner(at + new Vector2(-size, size), 0.1f);
                Rlgl.End();
            }
            Rlgl.SetTexture(0);
            Rlgl.DrawRenderBatchActive();
        }
    }
}
