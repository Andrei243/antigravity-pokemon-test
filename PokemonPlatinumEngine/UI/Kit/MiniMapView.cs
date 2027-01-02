using System;
using System.Numerics;

namespace PokemonPlatinumEngine.UI.Kit;

/// <summary>
/// How the little relief map of the open regions looks at the land (style guide, "Open world", "The little map"): a disc
/// that shows the country round the player as a model on a table, seen from over their shoulder, so a hill stands up, a
/// house has walls and what is ahead is further up. One reckoning for the picture's shader and for whatever is pinned on
/// it, GPU-free: <see cref="On"/> says where on the disc a place is shown.
/// </summary>
/// <param name="Feet">Where the player's feet are, in metres.</param>
/// <param name="Yaw">The way the top of the disc looks, in radians: nought south, a quarter turn east.</param>
/// <param name="Reach">How many metres of land the disc's radius is, across.</param>
public readonly record struct MiniMapView(Vector3 Feet, float Yaw, float Reach)
{
    /// <summary>How steeply the land is looked down at: the sine and the cosine of fifty-six degrees.</summary>
    public const float Sine = 0.829f, Cosine = 0.559f;

    /// <summary>How far ahead of the player the disc's middle stands, in shares of its reach: more is seen of where one goes than of where one was.</summary>
    public const float Ahead = 0.30f;

    /// <summary>The way the top of the disc looks along the ground, and what lies to its right (x east, y south).</summary>
    public Vector2 Forward => new(MathF.Sin(Yaw), MathF.Cos(Yaw));
    public Vector2 Right => new(-MathF.Cos(Yaw), MathF.Sin(Yaw));

    /// <summary>The ground at the disc's middle.</summary>
    public Vector2 Middle => new Vector2(Feet.X, Feet.Z) + Forward * (Ahead * Reach);

    /// <summary>The most a height over the player's feet, and under them, is ever shown as, in metres.</summary>
    public float High => 0.40f * Reach;
    public float Low => 0.24f * Reach;

    /// <summary>A height over the player's feet as the model shows it: true where it is small, and never so high that a mountain hides the map.</summary>
    public float Shown(float over) => over >= 0f ? High * (1f - MathF.Exp(-over / High)) : -Low * (1f - MathF.Exp(over / Low));

    /// <summary>Where a place is on the disc, in shares of its radius from its middle (y down).</summary>
    public Vector2 On(Vector3 place)
    {
        var away = new Vector2(place.X, place.Z) - Middle;
        return new Vector2(Vector2.Dot(away, Right), -(Vector2.Dot(away, Forward) * Sine + Shown(place.Y - Feet.Y) * Cosine)) / Reach;
    }

    /// <summary>Where a way along the ground points on the disc, as a turn from its top, clockwise, in radians.</summary>
    public float Turn(float yaw) => MathF.IEEERemainder(Yaw - yaw, MathF.Tau);

    /// <summary>A place on the disc kept within <paramref name="most"/> of its radius, and whether it had to be.</summary>
    public static (Vector2 At, bool Outside) Within(Vector2 at, float most)
    {
        float far = at.Length();
        return far <= most ? (at, false) : (at * (most / far), true);
    }

    /// <summary>
    /// How much land the disc shows, in metres: a village's streets on foot, more at a run, the valley ahead at a gallop,
    /// a gallery under rock; twice as much on the large map.
    /// </summary>
    public static float ReachFor(float speed, bool riding, float underRock, bool large)
    {
        float open = riding ? 78f + 52f * Math.Clamp((speed - 4f) / 9f, 0f, 1f) : 58f + 16f * Math.Clamp((speed - 2f) / 4f, 0f, 1f);
        float reach = open + (36f - open) * Math.Clamp(underRock, 0f, 1f);
        return large ? reach * 2.1f : reach;
    }
}
