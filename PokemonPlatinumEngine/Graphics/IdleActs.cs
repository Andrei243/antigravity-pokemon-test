using System;
using System.Numerics;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What someone standing about does with themselves for a few seconds (style guide, "Grown animation", "Standing about").</summary>
internal enum IdleAct { None, Chin, Watch, Neck, Stretch, Shift, Hips }

/// <summary>
/// The small life of people who stand about (2026-12-26; style guide, "Grown animation", "Standing about"): every ten
/// seconds or so a glance round, a hand to the chin, a look at a watch, a stretch, the weight on the other foot. Each is
/// a function of who they are (a seed of their own) and of the time, never of <c>Dice</c>, so two runs show the same and
/// nothing of the rules hears of it; and each comes in and goes out slowly, its strength nought at both ends. GPU-free.
/// </summary>
internal static class IdleActs
{
    /// <summary>A turn at doing something, in seconds: the act is in the middle of it, the rest is standing.</summary>
    public const float Turn = 11f;

    /// <summary>How long an act takes, from its first move to the last.</summary>
    public const float Length = 4.2f;

    /// <summary>How long the hands take to come up and go down again.</summary>
    public const float Ease = 0.9f;

    /// <summary>The furthest the eyes and the head go to a side, and up or down, in radians.</summary>
    public const float MostYaw = 1.05f, MostPitch = 0.35f;

    /// <summary>What they are doing at a time, and how strongly (0 to 1).</summary>
    public static (IdleAct Act, float Share) At(float seed, double time)
    {
        double t = time + seed * 97.0;
        long turn = (long)Math.Floor(t / Turn);
        float age = (float)(t - turn * (double)Turn) - (Turn - Length) * Roll(seed, turn, 1);
        if (age <= 0f || age >= Length) return (IdleAct.None, 0f);
        float share = Smooth(age / Ease) * Smooth((Length - age) / Ease);
        // Two turns in five nothing but a glance
        float what = Roll(seed, turn, 2);
        var act = what < 0.4f ? IdleAct.None : (IdleAct)(1 + (int)((what - 0.4f) / 0.6f * 5.999f));
        return (act, act == IdleAct.None ? 0f : share);
    }

    /// <summary>Where they look when nobody is near: ahead for the most part, now and then a slow look to a side (yaw to their left, pitch down).</summary>
    public static Vector2 Glance(float seed, double time)
    {
        double t = time * 0.27 + seed * 41.0;
        long n = (long)Math.Floor(t);
        Vector2 Look(long k) => Roll(seed, k, 3) < 0.45f ? Vector2.Zero : new Vector2((Roll(seed, k, 4) - 0.5f) * 1.3f, (Roll(seed, k, 5) - 0.4f) * 0.22f);
        // (held for most of the while, and turned to over its first third)
        return Vector2.Lerp(Look(n - 1), Look(n), Smooth((float)(t - n) * 3.2f));
    }

    /// <summary>
    /// The turn of the head that looks from one place to another, or null where it is behind them: from the feet and
    /// the way they face (radians, nought south), to someone's feet, both as tall as one another but for their sizes.
    /// </summary>
    public static Vector2? Toward(Vector3 from, float yaw, Vector3 to, float eyes = 0f)
    {
        var way = new Vector2(to.X - from.X, to.Z - from.Z);
        float far = way.Length();
        if (far < 0.2f) return null;
        float turn = GrownMotion.Wrap(MathF.Atan2(way.X, way.Y) - yaw);
        if (MathF.Abs(turn) > 1.75f) return null;
        return new Vector2(Math.Clamp(turn, -MostYaw, MostYaw), Math.Clamp(-MathF.Atan2(to.Y + eyes - from.Y, far), -MostPitch, MostPitch));
    }

    /// <summary>Whether they blink now: a tenth of a second every four or so.</summary>
    public static bool Blinks(float seed, double time) => (time + seed * 7.3) % 4.1 < 0.13;

    private static float Smooth(float x)
    {
        x = Math.Clamp(x, 0f, 1f);
        return x * x * (3f - 2f * x);
    }

    private static float Roll(float seed, long turn, uint what) =>
        (SplitMix.Mix((uint)(seed * 1048576f), unchecked((uint)turn), what) >> 8) / (float)(1 << 24);
}
