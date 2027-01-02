using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI.Kit;
using Raylib_cs;

namespace PokemonPlatinumEngine.UI;

/// <summary>What a pin on the little map stands for, the least of them first: a later one is drawn over an earlier.</summary>
internal enum MiniMapPinKind { Door, Person, Wild, Noticed, Item, Trainer, Partner, Mount, Lab, Mart, League, Gym, Center }

/// <summary>A pin on the little map (style guide, "The little map", "Pins"): what it is, where on the disc, whether it stands past the rim and is only pointed at, and where in its pulse it is.</summary>
internal readonly record struct MiniMapPin(MiniMapPinKind Kind, Vector2 At, bool Outside, float Pulse);

internal static partial class ModernUi
{
    /// <summary>The little map's radius, and the large one's, in layout units.</summary>
    public const float MiniMapRadius = 124f, LargeMapRadius = 330f;

    /// <summary>How far in from the picture's corner the map's rim stands.</summary>
    private const float MiniMapMargin = 34f;

    /// <summary>Where the map's middle is.</summary>
    public static Vector2 MiniMapMiddle(int sw, float radius)
    {
        float whole = radius * (1f + Graphics.OpenWorld.MiniMap.Rim);
        return new Vector2(sw - MiniMapMargin - whole, MiniMapMargin + whole);
    }

    /// <summary>How much of the picture's width the map takes at its right, which the corner's other panels stand clear of.</summary>
    public static float MiniMapTakes(float radius) => MiniMapMargin + radius * 2f * (1f + Graphics.OpenWorld.MiniMap.Rim) - 8f;

    /// <summary>
    /// What is laid over the little map's picture: the compass's four letters on the rim, the pins, the player's own arrow
    /// and, under it, the place's name with the hour and the weather. <paramref name="heading"/> and <paramref name="north"/>
    /// are turns from the disc's top, clockwise.
    /// </summary>
    public static void MiniMapOver(Vector2 middle, float radius, IReadOnlyList<MiniMapPin> pins, Vector2 player, float heading, float north, bool riding,
        string place, string clock, FieldWeather weather, bool dark, bool underRock, float shown)
    {
        byte A(float a) => (byte)Math.Clamp(a * shown * 255f, 0f, 255f);
        float size = MathF.Min(1.5f, MathF.Sqrt(radius / MiniMapRadius));

        // The houses' lamps, the doors and everybody, then the places one looks for
        foreach (var pin in pins)
        {
            var at = middle + pin.At * radius;
            Pin(pin, at, size, shown);
        }

        // The player: an arrow the way they face, over a ring of their own light
        var here = middle + player * radius;
        float r = (riding ? 13.5f : 11.5f) * size;
        UiShapes.Glow(here, r * 2.6f, r * 2.6f, new Color((byte)255, (byte)244, (byte)190, A(0.55f)));
        Arrow(here + new Vector2(0f, 1.6f), heading, r * 1.16f, new Color((byte)20, (byte)24, (byte)48, A(0.45f)));
        Arrow(here, heading, r * 1.24f, new Color((byte)255, (byte)255, (byte)255, A(1f)));
        Arrow(here, heading, r * 0.86f, riding ? new Color((byte)236, (byte)140, (byte)36, A(1f)) : new Color((byte)234, (byte)62, (byte)70, A(1f)));

        // The compass on the rim: north in red on a white stud, the others small
        float rim = radius * (1f + Graphics.OpenWorld.MiniMap.Rim / 2f);
        for (int k = 0; k < 4; k++)
        {
            float turn = north + k * MathF.PI / 2f;
            var at = middle + new Vector2(MathF.Sin(turn), -MathF.Cos(turn)) * rim;
            string letter = k switch
            {
                0 => Text.Of("field.miniMap.compass.north"),
                1 => Text.Of("field.miniMap.compass.east"),
                2 => Text.Of("field.miniMap.compass.south"),
                _ => Text.Of("field.miniMap.compass.west")
            };
            float stud = (k == 0 ? 13.5f : 10f) * size, tall = (k == 0 ? 20f : 14f) * size;
            UiShapes.Circle(at + new Vector2(0f, 1.5f), stud + 1f, new Color((byte)16, (byte)18, (byte)34, A(0.45f)));
            UiShapes.Circle(at, stud, k == 0 ? new Color((byte)255, (byte)255, (byte)255, A(1f)) : new Color((byte)44, (byte)52, (byte)78, A(1f)));
            var ink = k == 0 ? new Color((byte)222, (byte)48, (byte)56, A(1f)) : new Color((byte)244, (byte)240, (byte)226, A(1f));
            float w = UiFonts.Measure(letter, tall, UiWeight.Black);
            UiFonts.Draw(letter, at.X - w / 2f, at.Y - tall * 0.62f, tall, ink, UiWeight.Black);
        }

        // The place, the hour and the sky, on a pill under it
        float name = 19f, hour = 17f;
        float nameW = UiFonts.Measure(place, name, UiWeight.Black), clockW = UiFonts.Measure(clock, hour, UiWeight.Bold);
        while (nameW > 250f && name > 13f) nameW = UiFonts.Measure(place, name -= 1f, UiWeight.Black);
        float wide = MathF.Max(150f, nameW + clockW + 24f + 62f);
        var pill = new Rectangle(middle.X - wide / 2f, middle.Y + radius * (1f + Graphics.OpenWorld.MiniMap.Rim) + 9f, wide, 34f);
        // (kept on the picture where the name is long)
        pill.X = MathF.Min(pill.X, 1920f - 14f - wide);
        UiShapes.Shadow(pill, 17f, 10f, new Vector2(0f, 3f), new Color((byte)10, (byte)14, (byte)34, A(0.4f)));
        UiShapes.Shape(pill, 17f, new Color((byte)42, (byte)50, (byte)78, A(0.90f)), new Color((byte)30, (byte)36, (byte)60, A(0.90f)), new Color((byte)255, (byte)255, (byte)255, A(0.22f)), 1.5f);
        var sky = new Vector2(pill.X + 20f, pill.Y + 17f);
        if (underRock)
        {
            // No sky there: the mouth of a cave in its hill
            UiShapes.Triangle(sky + new Vector2(0f, -10f), sky + new Vector2(11f, 8f), sky + new Vector2(-11f, 8f), new Color((byte)176, (byte)168, (byte)176, A(1f)), 2f);
            UiShapes.Circle(sky + new Vector2(0f, 3.5f), 4.2f, new Color((byte)36, (byte)32, (byte)48, A(1f)));
            UiShapes.Fill(new Rectangle(sky.X - 4.2f, sky.Y + 3.5f, 8.4f, 5.4f), 0f, new Color((byte)36, (byte)32, (byte)48, A(1f)));
        }
        else SkyMark(sky, 9.5f, weather, dark, A(1f));
        UiFonts.Draw(place, pill.X + 38f, pill.Y + 17f - name * 0.62f, name, new Color((byte)255, (byte)255, (byte)255, A(1f)), UiWeight.Black);
        UiFonts.Draw(clock, pill.X + wide - 16f - clockW, pill.Y + 17f - hour * 0.62f, hour, new Color((byte)255, (byte)222, (byte)138, A(1f)), UiWeight.Bold);
    }

    private static void Arrow(Vector2 at, float turn, float r, Color colour)
    {
        Vector2 On(float ahead, float aside) => at + new Vector2(MathF.Sin(turn) * ahead + MathF.Cos(turn) * aside, -MathF.Cos(turn) * ahead + MathF.Sin(turn) * aside) * r;
        // (two halves, so the tail is notched as a compass needle's is)
        UiShapes.Triangle(On(1.05f, 0f), On(-0.80f, 0.78f), On(-0.34f, 0f), colour, r * 0.10f);
        UiShapes.Triangle(On(1.05f, 0f), On(-0.34f, 0f), On(-0.80f, -0.78f), colour, r * 0.10f);
    }

    private static void Pin(MiniMapPin pin, Vector2 c, float size, float shown)
    {
        byte A(float a) => (byte)Math.Clamp(a * shown * 255f, 0f, 255f);
        Color C(int r, int g, int b, float a = 1f) => new((byte)r, (byte)g, (byte)b, A(a));
        void Dot(float r, Color fill)
        {
            UiShapes.Circle(c + new Vector2(0f, 1.2f), (r + 1.8f) * size, C(16, 20, 40, 0.5f));
            UiShapes.Circle(c, (r + 1.6f) * size, C(255, 255, 255));
            UiShapes.Circle(c, r * size, fill);
        }
        void Beat(Color colour)
        {
            if (pin.Pulse <= 0f) return;
            float beat = pin.Pulse % 1f;
            UiShapes.Ring(c, (6f + 20f * beat) * size, 2.6f * size, colour with { A = A((1f - beat) * 0.9f) });
        }
        switch (pin.Kind)
        {
            case MiniMapPinKind.Door: UiShapes.Fill(new Rectangle(c.X - 2.6f * size, c.Y - 3.4f * size, 5.2f * size, 6.8f * size), 1.4f, C(255, 240, 200, 0.95f)); return;
            case MiniMapPinKind.Person: UiShapes.Circle(c, 3.5f * size, C(24, 30, 54, 0.75f)); UiShapes.Circle(c, 2.5f * size, C(250, 250, 255)); return;
            case MiniMapPinKind.Wild: UiShapes.Circle(c, 4.5f * size, C(18, 46, 26, 0.8f)); UiShapes.Circle(c, 3.3f * size, C(122, 236, 118)); return;
            case MiniMapPinKind.Noticed: Beat(C(255, 80, 64)); Dot(4.2f, C(240, 62, 52)); return;
            case MiniMapPinKind.Item:
                Beat(C(255, 226, 120));
                UiShapes.Circle(c, 4.6f * size, C(44, 40, 30, 0.8f));
                UiShapes.Circle(c, 3.4f * size, C(255, 214, 84));
                return;
            case MiniMapPinKind.Trainer:
                Beat(C(255, 168, 60));
                Dot(5f, C(246, 138, 36));
                UiShapes.Line(c + new Vector2(0f, -2.9f) * size, c + new Vector2(0f, 0.5f) * size, 2f * size, C(255, 255, 255));
                UiShapes.Circle(c + new Vector2(0f, 2.9f) * size, 1.1f * size, C(255, 255, 255));
                return;
            case MiniMapPinKind.Partner: Dot(4f, C(92, 168, 250)); return;
            case MiniMapPinKind.Mount: Dot(5f, C(236, 140, 36)); return;
        }
        // The places one looks for: a white badge with its own mark, smaller where it is only pointed at from the rim
        float s = size * (pin.Outside ? 0.82f : 1f), r0 = 11.5f * s;
        if (pin.Outside)
        {
            // (a point on the badge's outer side says which way)
            var way = pin.At.LengthSquared() > 1e-5f ? Vector2.Normalize(pin.At) : -Vector2.UnitY;
            var side = new Vector2(-way.Y, way.X);
            UiShapes.Triangle(c + way * r0 * 1.75f, c + way * r0 * 0.5f + side * r0 * 0.85f, c + way * r0 * 0.5f - side * r0 * 0.85f, C(255, 255, 255), 1f);
        }
        UiShapes.Circle(c + new Vector2(0f, 2f), r0 + 1.5f, C(14, 18, 38, 0.45f));
        UiShapes.Circle(c, r0, C(255, 255, 255));
        switch (pin.Kind)
        {
            case MiniMapPinKind.Center:
                UiShapes.Circle(c, r0 * 0.80f, C(230, 58, 62));
                UiShapes.Fill(new Rectangle(c.X - r0 * 0.17f, c.Y - r0 * 0.54f, r0 * 0.34f, r0 * 1.08f), r0 * 0.08f, C(255, 255, 255));
                UiShapes.Fill(new Rectangle(c.X - r0 * 0.54f, c.Y - r0 * 0.17f, r0 * 1.08f, r0 * 0.34f), r0 * 0.08f, C(255, 255, 255));
                break;
            case MiniMapPinKind.Mart:
                UiShapes.Circle(c, r0 * 0.80f, C(58, 120, 224));
                UiShapes.Fill(new Rectangle(c.X - r0 * 0.42f, c.Y - r0 * 0.16f, r0 * 0.84f, r0 * 0.60f), r0 * 0.12f, C(255, 255, 255));
                UiShapes.Ring(c + new Vector2(0f, -r0 * 0.16f), r0 * 0.30f, r0 * 0.14f, C(255, 255, 255));
                break;
            case MiniMapPinKind.Gym:
            case MiniMapPinKind.League:
                UiShapes.Circle(c, r0 * 0.80f, pin.Kind == MiniMapPinKind.Gym ? C(240, 160, 32) : C(122, 84, 196));
                PinStar(c, r0 * 0.62f, C(255, 255, 255));
                break;
            case MiniMapPinKind.Lab:
                UiShapes.Circle(c, r0 * 0.80f, C(44, 158, 148));
                UiShapes.Triangle(c + new Vector2(0f, -r0 * 0.5f), c + new Vector2(r0 * 0.5f, r0 * 0.42f), c + new Vector2(-r0 * 0.5f, r0 * 0.42f), C(255, 255, 255), 1f);
                break;
        }
    }

    private static void PinStar(Vector2 c, float r, Color colour)
    {
        // Five long triangles from the middle: a star with no outline of its own
        for (int k = 0; k < 5; k++)
        {
            float a = k * MathF.Tau / 5f;
            var out_ = new Vector2(MathF.Sin(a), -MathF.Cos(a));
            var side = new Vector2(-out_.Y, out_.X);
            UiShapes.Triangle(c + out_ * r, c + side * r * 0.34f - out_ * r * 0.18f, c - side * r * 0.34f - out_ * r * 0.18f, colour);
        }
    }

    /// <summary>The sky over the place in a mark: a sun, a moon, a cloud, rain or snow.</summary>
    private static void SkyMark(Vector2 c, float r, FieldWeather weather, bool dark, byte alpha)
    {
        Color C(int x, int y, int z) => new((byte)x, (byte)y, (byte)z, alpha);
        void Body(float s, Vector2 at)
        {
            if (dark)
            {
                UiShapes.Circle(at, r * 0.86f * s, C(246, 236, 184));
                UiShapes.Circle(at + new Vector2(0.44f, -0.26f) * r * s, r * 0.74f * s, C(38, 46, 72));
                return;
            }
            for (int k = 0; k < 8; k++)
            {
                float a = k * MathF.PI / 4f;
                var way = new Vector2(MathF.Cos(a), MathF.Sin(a));
                UiShapes.Line(at + way * r * 0.78f * s, at + way * r * 1.12f * s, r * 0.22f * s, C(255, 200, 70));
            }
            UiShapes.Circle(at, r * 0.60f * s, C(255, 206, 80));
        }
        void Cloud(Vector2 at, Color colour)
        {
            UiShapes.Circle(at + new Vector2(-0.46f, 0.10f) * r, r * 0.44f, colour);
            UiShapes.Circle(at + new Vector2(0.04f, -0.20f) * r, r * 0.56f, colour);
            UiShapes.Circle(at + new Vector2(0.56f, 0.12f) * r, r * 0.40f, colour);
            UiShapes.Fill(new Rectangle(at.X - 0.70f * r, at.Y + 0.02f * r, 1.5f * r, 0.52f * r), 0.24f * r, colour);
        }
        switch (weather)
        {
            case FieldWeather.Rain or FieldWeather.HeavyRain or FieldWeather.Thunderstorm:
                Cloud(c + new Vector2(0f, -0.25f * r), C(206, 216, 232));
                for (int k = -1; k <= 1; k++) UiShapes.Line(c + new Vector2(k * 0.48f, 0.48f) * r, c + new Vector2(k * 0.48f - 0.16f, 1.02f) * r, r * 0.20f, C(108, 184, 250));
                return;
            case FieldWeather.Snow or FieldWeather.HeavySnow or FieldWeather.Blizzard or FieldWeather.Hail:
                Cloud(c + new Vector2(0f, -0.25f * r), C(206, 216, 232));
                for (int k = -1; k <= 1; k++) UiShapes.Circle(c + new Vector2(k * 0.50f, 0.72f + 0.14f * (k & 1)) * r, r * 0.17f, C(255, 255, 255));
                return;
            case FieldWeather.Clear or FieldWeather.Drought:
                Body(1f, c);
                return;
            default:
                Body(0.74f, c + new Vector2(0.34f, -0.34f) * r);
                Cloud(c + new Vector2(-0.10f, 0.22f) * r, C(226, 232, 242));
                return;
        }
    }
}
