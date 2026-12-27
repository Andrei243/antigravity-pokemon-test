using System;
using System.Numerics;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Whether the picture is on its way into a battle on the land or out of it.</summary>
internal enum LandPassage { None, In, Out }

/// <summary>
/// The way in or out as a frame of it is drawn (plan 50 · IP3): how many of its seconds have gone and how many it has, which
/// are the transition's own (the game takes the same time with a curtain and without one), the camera it began from and
/// the one it ends on.
/// </summary>
internal readonly record struct LandPassing(LandPassage Way, float Seconds, float Whole, BattleShot From = default, BattleShot Home = default)
{
    /// <summary>How far through it is, eased at both ends.</summary>
    public float Share => LandWays.Smooth(Whole <= 0f ? 1f : Seconds / Whole);

    /// <summary>Whether the way out has come to its middle, which is where one that is a cut cuts.</summary>
    public bool HalfOut => Way == LandPassage.Out && Seconds >= Whole * 0.5f;
}

/// <summary>The ways into a battle on the land, out of it and away from it (plan 50 · IP3; style guide, "A battle on the land"): functions of time, GPU-free.</summary>
internal static class LandWays
{
    /// <summary>How long the camera takes to swing in, seconds: under a second, whatever the way's own length.</summary>
    public const float SwingSeconds = 0.9f;

    /// <summary>How fast the player runs from a foe they got away from, metres a second, how far, which is past the camera, and how long they take to gather that pace.</summary>
    public const float RunPace = 6.5f, RunsFar = 11f, RunGathers = 0.35f;

    /// <summary>A Pokémon got away from: how long it looks after the player, how long it takes to go off, how far, and how long it dwindles at the end.</summary>
    public const float LooksAfter = 0.5f, GoesOff = 1.9f, GoesFar = 9f, Dwindles = 0.35f;

    public static float Smooth(float t)
    {
        t = Math.Clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>How far the camera has swung in, 0 to 1, by the way's own seconds.</summary>
    public static float Swung(in LandPassing p) => Smooth(p.Seconds / MathF.Min(SwingSeconds, p.Whole));

    /// <summary>How far the player has run from it, metres, by how long ago they got away.</summary>
    public static float Ran(float age)
    {
        if (age <= 0f) return 0f;
        float t = MathF.Min(age, RunGathers);
        return MathF.Min(RunsFar, RunPace * (t * t / (2f * RunGathers) + age - t));
    }

    /// <summary>How far off the Pokémon got away from has gone, metres, and how large it still is: nothing once it is gone.</summary>
    public static (float Far, float Size) Off(float age)
    {
        float t = (age - LooksAfter) / GoesOff;
        if (t <= 0f) return (0f, 1f);
        return (GoesFar * MathF.Min(1f, t) * MathF.Min(1f, t + 0.25f), Math.Clamp((1f - t) * GoesOff / Dwindles, 0f, 1f));
    }
}
