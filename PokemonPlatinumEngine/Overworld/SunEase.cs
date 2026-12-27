using System;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// The hour an open map's picture is lit at, where a story holds the sun over a place (plan 46 · CP25; style guide, "Open
/// world", "The endless noon"): it follows the clock, runs to the held hour in <see cref="Into"/> seconds as the player
/// comes under it or walks out from under it, and once the story lets it go runs on to the clock's own in <see cref="Out"/>, always forward and never by less
/// than <see cref="AtLeast"/> hours, so an evening owed goes over the land before the day is the day again. The picture's
/// alone: the rules ask <c>EndlessNoon</c>. GPU-free.
/// </summary>
public sealed class SunEase
{
    public const double Into = 4.0, Out = 13.0;
    public const float AtLeast = 8f;

    /// <summary>The evening owed is given its time: the sun is down to <see cref="DuskFrom"/> by the first share of the way, spends the next going to <see cref="DuskTo"/>, and runs on.</summary>
    public const float DuskFrom = 17.6f, DuskTo = 19.3f;
    public const double DuskBegins = 0.28, DuskEnds = 0.68;

    private float? held;
    private float from, span;
    private double along = 1, takes = Into;

    /// <summary>The hour shown, nought to twenty-four.</summary>
    public float Hour { get; private set; }

    /// <summary>Whether the sun is on its way between the two.</summary>
    public bool Moving => along < 1;

    /// <summary>At once: where the view is first placed with no sun held before it, the hour is what it is.</summary>
    public void Settle(float? wanted, float clock)
    {
        held = wanted;
        along = 1;
        Hour = wanted ?? clock;
    }

    /// <summary>The hour the sun is held at, or null under the clock's.</summary>
    public float? Held => held;

    /// <summary>
    /// A frame of <paramref name="seconds"/>: the hour a place holds the sun at, or null for the clock's. Walked out from
    /// under, the sun goes to the clock's by the shorter way in <see cref="Into"/> seconds; let go of for good
    /// (<paramref name="owed"/>) it runs on forward, the evening it owes and all.
    /// </summary>
    public void Advance(float? wanted, float clock, double seconds, bool owed = false)
    {
        float target = wanted ?? clock;
        if (wanted != held)
        {
            from = Hour;
            bool letGo = wanted == null && owed;
            span = letGo ? Forward(target - from) : Nearest(target - from);
            takes = letGo ? Out : Into;
            along = 0;
            held = wanted;
        }
        if (along >= 1) { Hour = target; return; }
        along = Math.Min(1, along + Math.Max(0, seconds) / takes);
        if (along >= 1) { Hour = target; return; }
        static float Smooth(double t) => (float)(t * t * (3 - 2 * t));
        float dusk0 = Forward(DuskFrom - from, 0f), dusk1 = dusk0 + DuskTo - DuskFrom;
        // (an evening only where the way there goes past one)
        if (takes != Out || dusk1 >= span) { Hour = Wrap(from + span * Smooth(along)); return; }
        Hour = Wrap(from + (along < DuskBegins ? dusk0 * Smooth(along / DuskBegins)
            : along < DuskEnds ? dusk0 + (dusk1 - dusk0) * (float)((along - DuskBegins) / (DuskEnds - DuskBegins))
            : dusk1 + (span - dusk1) * Smooth((along - DuskEnds) / (1 - DuskEnds))));
    }

    private static float Wrap(float hour) => ((hour % 24f) + 24f) % 24f;

    // Into the held hour by the shorter way round, out of it only ever on
    private static float Nearest(float by)
    {
        by = Wrap(by);
        return by > 12f ? by - 24f : by;
    }

    private static float Forward(float by, float least = AtLeast)
    {
        by = Wrap(by);
        return by < least ? by + 24f : by;
    }
}
