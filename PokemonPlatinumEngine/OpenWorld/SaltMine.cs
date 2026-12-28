using System;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// The set pieces of Salina Ocnei's great hall (plan 46 · CP22, the second sitting; style guide, "Open world", "Salina
/// Ocnei's machines"): the old salt cutter's boat across the lake, the lift that always stops halfway, and the wheel.
/// Everything is a function of the time since a piece began, in the open map's metres; the picture reads it and the
/// rules never do (a script puts the player down on the far shore itself). GPU-free.
/// </summary>
public static class SaltMine
{
    /// <summary>The area the pieces are played in, and nowhere else.</summary>
    public const string Area = "salina_ocnei";

    /// <summary>Set once the Stillers have gone up by the lift with their chains: the wheel turns again and the cage hangs where it stopped.</summary>
    public const string GoneFlag = "FLAG_CARPATHIA_ZAMFIRA_BEATEN";

    /// <summary>Set while the boat lies at the west shore.</summary>
    public const string BoatWestFlag = "FLAG_CARPATHIA_SALT_BOAT_WEST";

    // ------------------------------------------------------------------ the boat

    /// <summary>The lake's surface (<c>water.json</c>), and where the boat's middle lies at each shore, its bow on the salt.</summary>
    public const double Water = 62.6;
    public static readonly (double X, double Z) East = (-693.6, -282.4), West = (-722.4, -284.6);

    /// <summary>How long a crossing takes; the boat turns on the spot between <see cref="TurnFrom"/> and <see cref="TurnTo"/>, and rows from <see cref="RowFrom"/> until <see cref="Drift"/> seconds before its end.</summary>
    public const float CrossSeconds = 20f, TurnFrom = 0.4f, TurnTo = 3.6f, RowFrom = 1.6f, Drift = 1.8f;

    /// <summary>One stroke of the oars.</summary>
    public const float StrokeSeconds = 2.2f;

    private static double Smooth(double t)
    {
        t = Math.Clamp(t, 0, 1);
        return t * t * t * (t * (t * 6 - 15) + 10);
    }

    /// <summary>The boat's middle, the way it heads (radians, nought south and a quarter turn east) and how far through a stroke the oars are, at an age of a crossing.</summary>
    public static (double X, double Z, double Yaw, double Stroke) Crossing(float age, bool west)
    {
        var (from, to) = west ? (East, West) : (West, East);
        double s = Smooth((age - RowFrom) / (CrossSeconds - RowFrom));
        // Bow on the near shore, round by the north to the far one
        double near = Math.Atan2(from.X - to.X, from.Z - to.Z);
        double yaw = near + (west ? -Math.PI : Math.PI) * Smooth((age - TurnFrom) / (TurnTo - TurnFrom));
        return (from.X + (to.X - from.X) * s, from.Z + (to.Z - from.Z) * s, yaw, Stroke(age));
    }

    /// <summary>Where the boat lies when nobody rows it: at a shore, its bow on it.</summary>
    public static (double X, double Z, double Yaw) Moored(bool west)
    {
        var (at, other) = west ? (West, East) : (East, West);
        return (at.X, at.Z, Math.Atan2(at.X - other.X, at.Z - other.Z));
    }

    /// <summary>How far through a stroke the oars are, nought to one; nought (shipped, trailing) before the first and after the last.</summary>
    public static double Stroke(float age) => age < RowFrom || age >= CrossSeconds - Drift ? 0 : (age - RowFrom) / StrokeSeconds % 1.0;

    /// <summary>How many strokes a crossing takes: the oars are heard once to each.</summary>
    public static int Strokes => (int)Math.Ceiling((CrossSeconds - Drift - RowFrom) / StrokeSeconds);

    // ------------------------------------------------------------------ the lift

    /// <summary>The foot of the lift's shaft, its cage's floor there and where it always stops.</summary>
    public static readonly (double X, double Z) Lift = (-669.0, -264.0);
    public const double CageFoot = 64.12, CageStuck = 71.4, ShaftTop = 79.5;

    /// <summary>How long the cage climbs before it jams, and how long the whole piece takes.</summary>
    public const float ClimbSeconds = 6f, LiftSeconds = 7.5f;

    /// <summary>The cage's floor at an age of the ride: up at an even pace, a jolt past its place and back as it jams.</summary>
    public static double Cage(float age)
    {
        if (age <= 0) return CageFoot;
        double t = age / ClimbSeconds;
        // (gathering way over the first sixth)
        double way = t < 1 / 6.0 ? 3 * t * t : t - 1 / 12.0;
        if (t < 1) return CageFoot + (CageStuck - CageFoot) * Math.Min(1, way / (11 / 12.0));
        double since = age - ClimbSeconds;
        return CageStuck + 0.16 * Math.Exp(-since * 4.5) * Math.Sin(since * 19);
    }

    // ------------------------------------------------------------------ the wheel

    /// <summary>The wheel's axle, its radius to the cars' pins and how fast it goes round, in radians a second.</summary>
    public static readonly (double X, double Y, double Z) Wheel = (-722.0, 71.4, -263.0);
    public const float WheelRadius = 5.6f, WheelSpeed = 0.14f;
    public const int Cars = 8;

    /// <summary>How far round the wheel is at a moment of the frame's clock: still while the Stillers have the mine.</summary>
    public static float WheelTurn(double time, bool turning) => turning ? (float)(time * WheelSpeed % (Math.PI * 2)) : 0.2f;
}
