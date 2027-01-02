using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Who is about a battle on the land and doesn't fight in it (plan 50 · IP12; decision 5; style guide, "Onlookers"). Whoever stands on the
/// ground it is fought on, or before its camera, draws back to the nearest edge of it and stays there to watch; whoever is
/// near turns to look. Passers-by who come to it on their way stop at its edge. Only the picture's figures are moved: the map, its
/// people and its wild Pokémon are where they were, and are seen there again once it is over. GPU-free, and a function of
/// where somebody was when the battle came to them.
/// </summary>
internal static class LandOnlookers
{
    /// <summary>How far past the clear width of the battle's ground nobody stands, how far behind the player's own (the camera's lane) and how far behind the foe's, metres.</summary>
    public const double Beside = 1.6, Behind = 8, Beyond = 3;

    /// <summary>How much further off than the edge they stand, and by how much one from another, metres.</summary>
    public const double Off = 0.8, Apart = 1.6;

    /// <summary>From how near anybody turns to look, metres from the battle's middle.</summary>
    public const double Looks = 20;

    /// <summary>The mount the player got off, as a figure.</summary>
    public const string MountKey = "battle:mount";

    private static IEnumerable<(double Along, double Across)> MountWaits(BattlePlace place)
    {
        double far = place.HalfWidth + Beside + Off + MountOff;
        foreach (double along in new[] { place.Length / 2 + Beyond, place.Length / 2 + Beyond + 4, 0 })
            yield return (along, far * -place.CameraSide);
        yield return (place.Length / 2 + Beyond + 4, far * place.CameraSide);
    }

    /// <summary>How much further off than anybody else a mount waits, metres.</summary>
    public const double MountOff = 2.5;

    /// <summary>Where each has drawn back to in one battle.</summary>
    public sealed class Kept
    {
        internal BattlePlace? Of;
        internal readonly Dictionary<string, Vector3?> Spots = new();
    }

    private static (double Along, double Across) Of(BattlePlace place, double x, double z)
    {
        double dx = x - place.Middle.X, dz = z - place.Middle.Z;
        return (dx * place.Way.X + dz * place.Way.Z, -dx * place.Way.Z + dz * place.Way.X);
    }

    /// <summary>Whether a spot is on the ground a battle keeps to itself.</summary>
    public static bool IsInTheWay(BattlePlace place, double x, double z)
    {
        var (along, across) = Of(place, x, z);
        return Math.Abs(across) < place.HalfWidth + Beside && along > -place.Length / 2 - Behind && along < place.Length / 2 + Beyond;
    }

    /// <summary>Where somebody who stands in the way of a battle draws back to: the nearest edge of its ground they can walk onto; null where there is none.</summary>
    public static Vector3? DrawsBackTo(BattlePlace place, Vector3 from, string key, OpenGround ground)
    {
        var (along, across) = Of(place, from.X, from.Z);
        int seed = key.Aggregate(17, (h, c) => h * 31 + c & 0xffff);
        double wide = place.HalfWidth + Beside + Off + Apart * (seed % 97 / 97.0), far = place.Length / 2 + Beyond + Off + Apart * (seed % 89 / 89.0);
        var edges = new (double Along, double Across)[] { (along, wide), (along, -wide), (far, across), (far, wide * 0.6), (far, -wide * 0.6) };
        // (a mount is as large as any of them: on the side the camera isn't, and behind the foe)
        if (key == MountKey) edges = MountWaits(place).ToArray();
        foreach (var (s, a) in key == MountKey ? edges : edges.OrderBy(e => Math.Abs(e.Along - along) + Math.Abs(e.Across - across)).AsEnumerable())
        {
            double x = place.Middle.X + place.Way.X * s - place.Way.Z * a, z = place.Middle.Z + place.Way.Z * s + place.Way.X * a;
            if (place.Things.StandingAt(x, from.Y, z) != null) continue;
            if (ground.WaterAt(x, z) is { } water && water > from.Y + 0.1 != place.Afloat) continue;
            if (place.Afloat) return new Vector3((float)x, from.Y, (float)z);
            if (ground.Footing(x, z, from.Y + 1.6, from.Y - 1.6) is { } on) return new Vector3((float)x, (float)on.Y, (float)z);
        }
        return null;
    }

    /// <summary>A figure as it is seen with a battle there: as it was, turned to look, drawn back; or null where it has nowhere to go and is left out.</summary>
    /// <param name="share">How far they have drawn back, 0 to 1.</param>
    public static OpenFigure? Look(BattlePlace place, OpenFigure f, float share, OpenGround ground, Kept kept)
    {
        if (!ReferenceEquals(kept.Of, place))
        {
            kept.Of = place;
            kept.Spots.Clear();
        }
        // (somebody of the map who stands for good is kept clear of by the battle itself, and is only turned)
        bool stays = f.Key.StartsWith("person:", StringComparison.Ordinal);
        if (!stays && !kept.Spots.ContainsKey(f.Key) && (f.Key == MountKey || IsInTheWay(place, f.Feet.X, f.Feet.Z))) kept.Spots[f.Key] = DrawsBackTo(place, f.Feet, f.Key, ground);
        var at = f.Feet;
        float yaw = f.Yaw;
        bool moved = false;
        // (its surprise was at the player who has walked up; the battle has that answered)
        if (share > 0.2f) f = f with { Exclaiming = false };
        if (kept.Spots.TryGetValue(f.Key, out var spot))
        {
            if (spot is not { } to) return share < 0.5f ? f : null;
            at = Vector3.Lerp(f.Feet, to, share);
            moved = Vector3.Distance(f.Feet, to) > 0.3f;
        }
        else if (f.Passing) return f;
        if (f.Posed != null || f.Dancing || f.Saying || f.Gesture != null || f.Seat > 0f) return f with { Feet = at };
        double dx = place.Middle.X - at.X, dz = place.Middle.Z - at.Z;
        if (dx * dx + dz * dz > Looks * Looks) return f with { Feet = at };
        // (on the way out of it they look where they go, and only then round)
        float look = MathF.Atan2((float)dx, (float)dz), goes = moved && share is > 0f and < 0.85f ? MathF.Atan2(at.X - f.Feet.X, at.Z - f.Feet.Z) : look;
        yaw += MathF.IEEERemainder(goes - yaw, MathF.Tau) * Math.Clamp(share * 2f, 0f, 1f);
        return f with { Feet = at, Yaw = yaw };
    }
}
