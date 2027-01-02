using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>A print left on the ground: its middle, which way it points, the ground's rise under it, its size, its colour and when it was made.</summary>
internal readonly record struct OpenPrint(Vector3 At, float Yaw, Vector2 Slope, float Long, float Wide, Color Colour, double Born, bool Hoof);

/// <summary>
/// What the player's feet, and their mount's, do to the ground of an open map (2027-01-02; style guide, "Open world",
/// "Under the feet"): dust off a path, clods thrown up behind a gallop, blades of grass, powder off snow, drops out of
/// shallows, and the prints that stay a while in sand, snow and mud. Told of each foot as it comes down; each thing is a
/// function of its age after that. The picture's alone, its chance from a count of its own, never <c>Dice</c>. GPU-free.
/// </summary>
internal sealed class OpenTrail
{
    /// <summary>The most puffs and the most prints there are at once: the oldest give way.</summary>
    public const int MostPuffs = 150, MostPrints = 90;

    /// <summary>How long a print stays, fading over its last third.</summary>
    public const float PrintSeconds = 22f;

    private enum Stuff : byte { Dust, Clod, Blade, Powder, Drop }

    private readonly record struct Puff(Stuff Stuff, Vector3 From, Vector3 Speed, float Size, float Lives, Color Colour, double Born, float Floor);

    private readonly List<Puff> puffs = new();
    private readonly List<OpenPrint> prints = new();
    private uint count;

    public IReadOnlyList<OpenPrint> Prints => prints;

    /// <summary>The reins from the bit to the rider's hands, set each frame they are held.</summary>
    public readonly List<WeatherPiece> Reins = new();

    public int Alive => puffs.Count;

    public void Clear()
    {
        puffs.Clear();
        prints.Clear();
        Reins.Clear();
    }

    /// <summary>What a foot sounds like on a ground: a hoof's or a shoe's, or the snow's, the mud's, the shallows' own.</summary>
    public static string SoundOf(OpenCover? cover, bool shallows, bool hoof) => shallows ? "step_shallows" : cover switch
    {
        OpenCover.Snow => "step_snow",
        OpenCover.Mud => "step_mud",
        OpenCover.Rock or OpenCover.RockDark or OpenCover.CaveFloor or OpenCover.ClimbableRock or OpenCover.Paving or OpenCover.Salt or OpenCover.Ice => hoof ? "hoof_hard" : "foot_hard",
        OpenCover.Grass or OpenCover.GrassLight or OpenCover.GrassDeep or OpenCover.Highland => hoof ? "hoof_soft" : "foot_grass",
        _ => hoof ? "hoof_soft" : "foot_soft"
    };

    private float Roll(int what) => (SplitMix.Mix(count, (uint)what, 0x7A11u) >> 8) / (float)(1 << 24);

    /// <summary>
    /// A foot comes down: where, which way the body goes and how fast (metres a second), on what, and how hard (a walker's
    /// 0.2, a runner's 0.5, a gallop's 1).
    /// </summary>
    public void Foot(Vector3 at, float yaw, float speed, OpenCover? cover, bool shallows, Vector2 slope, float hard, bool hoof, double now)
    {
        count++;
        (float sin, float cos) = MathF.SinCos(yaw);
        var way = new Vector3(sin, 0f, cos);
        var aside = new Vector3(cos, 0f, -sin);
        void Throw(Stuff stuff, int n, float back, float up, float apart, float size, float lives, Color colour)
        {
            for (int i = 0; i < n; i++)
            {
                int k = (int)stuff * 97 + i * 7;
                // (off the ground the foot pushes back: some of the body's own way stays in it)
                var goes = -way * (back * (0.5f + 0.8f * Roll(k))) + way * (speed * 0.12f) + aside * ((Roll(k + 1) - 0.5f) * 2f * apart) + Vector3.UnitY * (up * (0.5f + 0.7f * Roll(k + 2)));
                byte Tone(byte c) => (byte)Math.Clamp(c * (0.88f + 0.24f * Roll(k + 3)), 0f, 255f);
                if (puffs.Count >= MostPuffs) puffs.RemoveAt(0);
                puffs.Add(new Puff(stuff, at + aside * ((Roll(k + 4) - 0.5f) * 0.12f) + Vector3.UnitY * 0.03f, goes, size * (0.7f + 0.6f * Roll(k + 5)), lives * (0.75f + 0.5f * Roll(k + 6)),
                    new Color(Tone(colour.R), Tone(colour.G), Tone(colour.B), colour.A), now, at.Y));
            }
        }
        int Some(float most) => (int)(most * hard + Roll(90));
        if (shallows)
        {
            Throw(Stuff.Drop, 2 + Some(7f), 0.7f * hard, 1.4f + 1.9f * hard, 0.9f, 0.035f, 0.5f, new Color(222, 238, 246, 215));
            return;
        }
        switch (cover)
        {
            case OpenCover.Snow:
                Throw(Stuff.Powder, Some(5f), 0.9f * hard, 0.9f * hard + 0.2f, 0.5f, 0.30f, 0.75f, new Color(246, 250, 255, 190));
                break;
            case OpenCover.Sand:
                Throw(Stuff.Dust, Some(5f), 1.0f * hard, 0.75f * hard + 0.15f, 0.45f, 0.36f, 0.95f, new Color(236, 214, 168, 170));
                break;
            case OpenCover.Path or OpenCover.CaveFloor or OpenCover.Salt or null:
                Throw(Stuff.Dust, Some(7f), 1.0f * hard, 0.9f * hard + 0.15f, 0.55f, 0.46f, 1.15f, new Color(212, 200, 178, 150));
                if (hoof && hard > 0.7f) Throw(Stuff.Clod, Some(2.2f), 2.2f, 2.6f, 0.8f, 0.045f, 0.7f, new Color(124, 98, 70, 255));
                break;
            case OpenCover.Mud:
                Throw(Stuff.Clod, Some(4f), 1.2f * hard, 1.7f * hard + 0.3f, 0.7f, 0.04f, 0.6f, new Color(84, 66, 50, 255));
                break;
            case OpenCover.Grass or OpenCover.GrassLight or OpenCover.GrassDeep or OpenCover.Highland:
                Throw(Stuff.Blade, Some(4f), 0.9f * hard, 1.5f * hard + 0.3f, 0.7f, 0.07f, 0.7f, cover == OpenCover.GrassDeep ? new Color(74, 128, 56, 255) : new Color(112, 168, 70, 255));
                if (hoof && hard > 0.7f) Throw(Stuff.Clod, Some(3f), 2.4f, 2.9f, 0.8f, 0.05f, 0.75f, new Color(96, 74, 50, 255));
                break;
            default:
                if (hard > 0.45f) Throw(Stuff.Dust, Some(1.6f), 0.6f * hard, 0.35f, 0.3f, 0.24f, 0.6f, new Color(206, 202, 194, 90));
                break;
        }
        // What takes a print
        Color? print = cover switch
        {
            OpenCover.Snow => new Color(146, 168, 204, 130), OpenCover.Sand => new Color(138, 108, 66, 105), OpenCover.Mud => new Color(40, 28, 20, 140), OpenCover.Path => new Color(112, 88, 60, 72), _ => null
        };
        if (print is not { } ink) return;
        if (prints.Count >= MostPrints) prints.RemoveAt(0);
        prints.Add(new OpenPrint(at, yaw, slope, hoof ? 0.17f : 0.24f, hoof ? 0.15f : 0.10f, ink, now, hoof));
    }

    /// <summary>How strongly a print shows: whole for two thirds of its time, then fading.</summary>
    public static float Shows(in OpenPrint print, double now) => Math.Clamp((PrintSeconds - (float)(now - print.Born)) / (PrintSeconds / 3f), 0f, 1f);

    /// <summary>The frame's pieces: what is soft as round dots, clods and blades and reins as lit ribbons; what is over is let go of.</summary>
    public void Pieces(double now, List<WeatherPiece> lit, List<WeatherPiece> dots)
    {
        puffs.RemoveAll(p => now - p.Born >= p.Lives || now < p.Born);
        prints.RemoveAll(p => now - p.Born >= PrintSeconds || now < p.Born);
        foreach (var p in puffs)
        {
            float age = (float)(now - p.Born), t = age / p.Lives;
            if (p.Stuff is Stuff.Dust or Stuff.Powder)
            {
                // (the air stops it at once; then it swells, drifts up and thins away)
                var at = p.From + p.Speed * ((1f - MathF.Exp(-5f * age)) / 5f) + Vector3.UnitY * (0.18f * age);
                float size = p.Size * (0.35f + 1.25f * MathF.Sqrt(t)), strength = MathF.Min(1f, age / 0.05f) * (1f - t) * (1f - t);
                dots.Add(new WeatherPiece(at, at, size, p.Colour with { A = (byte)(p.Colour.A * strength) }));
                continue;
            }
            float drag = p.Stuff == Stuff.Blade ? 3.2f : 0.6f, falls = p.Stuff == Stuff.Blade ? 3.4f : 9.8f;
            Vector3 Place(float a) => p.From + p.Speed * ((1f - MathF.Exp(-drag * a)) / drag) - Vector3.UnitY * (0.5f * falls * a * a);
            var here = Place(age);
            if (here.Y < p.Floor - 0.02f) continue;
            float gone = Math.Clamp((1f - t) * 4f, 0f, 1f);
            if (p.Stuff == Stuff.Drop)
            {
                dots.Add(new WeatherPiece(here, here, p.Size * 1.7f, p.Colour with { A = (byte)(p.Colour.A * gone) }));
                continue;
            }
            // A clod turns over as it flies, a blade flutters
            float spin = age * (p.Stuff == Stuff.Clod ? 14f : 9f) + p.Lives * 40f;
            var along = new Vector3(MathF.Cos(spin), MathF.Sin(spin) * 0.8f, MathF.Sin(spin * 0.7f)) * (p.Size * 0.5f);
            lit.Add(new WeatherPiece(here + along, here - along, p.Size * (p.Stuff == Stuff.Clod ? 0.85f : 0.28f), p.Colour with { A = (byte)(255f * gone) }, p.Size * (p.Stuff == Stuff.Clod ? 0.6f : 0.08f)));
        }
        lit.AddRange(Reins);
    }

    /// <summary>One rein from the bit to a hand, hanging a little between and bowed out round the neck (<paramref name="round"/>, a way and how far): as ribbons end to end.</summary>
    public static void Rein(Vector3 bit, Vector3 hand, float slack, Vector3 round, List<WeatherPiece> into)
    {
        const int Parts = 9;
        var leather = new Color(128, 78, 46, 255);
        Vector3 At(float t) => Vector3.Lerp(bit, hand, t) + (round - Vector3.UnitY * slack) * (4f * t * (1f - t));
        for (int i = 0; i < Parts; i++) into.Add(new WeatherPiece(At((i + 1.04f) / Parts), At((i - 0.04f) / Parts), 0.018f, leather));
    }
}
