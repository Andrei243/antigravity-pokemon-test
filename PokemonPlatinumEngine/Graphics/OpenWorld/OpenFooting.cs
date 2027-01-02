using System;
using System.Numerics;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The ground as whoever stands on it has it under their feet (style guide, "Open world", "Feet on the land"; 2027-01-02):
/// how it rises to their left and ahead, asked of the land a little way round them. The picture's alone: the rules know
/// where a body stands and nothing of how. A place with nothing under it, or a step's edge, is taken for level. GPU-free.
/// </summary>
internal static class OpenFooting
{
    /// <summary>How much further up or down than a slope of this could be the ground is asked at a distance, and past which it is an edge.</summary>
    public const float Steepest = 0.95f;

    /// <summary>The height of the ground at a place by someone whose feet are at <paramref name="near"/>, or null where there is none a stride could reach.</summary>
    public static float? HeightAt(OpenGround ground, float x, float z, float near, float away) =>
        ground.Footing(x, z, near + away * Steepest + 0.25f, near - away * Steepest - 0.25f) is { } found ? (float)found.Y : null;

    /// <summary>
    /// The rise a metre to their left (x) and ahead (y) of a body at <paramref name="feet"/> facing <paramref name="yaw"/>,
    /// over <paramref name="ahead"/> metres before and behind them and <paramref name="aside"/> to each side.
    /// </summary>
    public static Vector2 SlopeUnder(OpenGround ground, Vector3 feet, float yaw, float ahead = 0.3f, float aside = 0.16f)
    {
        if (!ground.HasAnything) return Vector2.Zero;
        (float sin, float cos) = MathF.SinCos(yaw);
        float Rise(float dx, float dz, float reach)
        {
            if (HeightAt(ground, feet.X + dx * reach, feet.Z + dz * reach, feet.Y, reach) is not { } there
                || HeightAt(ground, feet.X - dx * reach, feet.Z - dz * reach, feet.Y, reach) is not { } back) return 0f;
            float rise = (there - back) / (2f * reach);
            return MathF.Abs(rise) > Steepest ? 0f : rise;
        }
        return new Vector2(Rise(cos, -sin, aside), Rise(sin, cos, ahead));
    }
}
