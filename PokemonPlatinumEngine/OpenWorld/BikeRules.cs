namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>Why the player can't get on the Rotom Bike (or off it) now, the first that holds (rulings, "The Rotom Bike").</summary>
public enum BikeRefusal
{
    None,

    /// <summary>The movement in force doesn't list <c>RotomBike</c>: anywhere but Galar.</summary>
    NotHere,

    /// <summary>On the grid: a room, a mine, Glimwood Tangle (the grid's own Bicycle rules are never asked in Galar).</summary>
    OnTheGrid,

    /// <summary>No bike in the bag.</summary>
    NoBike,

    /// <summary>A script has the field.</summary>
    Scripted,

    /// <summary>Someone travels beside the player who battles with them.</summary>
    Company,

    /// <summary>Not on the ground: falling, or swimming with no water kit fitted (and off the bike only on the ground).</summary>
    NotOnTheGround,

    /// <summary>On the mount (a region of both would ride one at a time).</summary>
    Mounted
}

/// <summary>What the game knows when the player asks to get on the bike: plain values, so the rule needs no game.</summary>
public readonly record struct BikeAsk(bool ModeHere, bool InOpenField, bool HasBike, bool WaterKit, bool ScriptRunning, bool WithCompany, bool Mounted, OpenStance Stance);

/// <summary>
/// Galar's Rotom Bike in an open map (plan 30's <c>RotomBike</c> mode, plan 33's Galar; rulings, "The Rotom Bike"): the
/// Bicycle item ridden on the open world, faster than running, and over deep water once Route 9's mechanic has fitted
/// its water kit (<see cref="OpenGrants.BikeWaterFlag"/>), the swim being the bike's alone. Whether the player may get
/// on or off; how the bike moves is <see cref="OpenBody"/>'s while <see cref="OpenBody.Cycling"/>. GPU-free.
/// </summary>
public static class BikeRules
{
    /// <summary>The item that is the bike.</summary>
    public const string Item = "Bicycle";

    /// <summary>Why the player can't get on now, the first reason that holds; <see cref="BikeRefusal.None"/> where they can.</summary>
    public static BikeRefusal WhyNot(in BikeAsk ask)
    {
        if (!ask.ModeHere) return BikeRefusal.NotHere;
        if (!ask.InOpenField) return BikeRefusal.OnTheGrid;
        if (!ask.HasBike) return BikeRefusal.NoBike;
        if (ask.ScriptRunning) return BikeRefusal.Scripted;
        if (ask.WithCompany) return BikeRefusal.Company;
        if (ask.Mounted) return BikeRefusal.Mounted;
        if (ask.Stance == OpenStance.Standing) return BikeRefusal.None;
        // On the water the bike is got on only with its kit (the walker is swimming out)
        if (ask.Stance == OpenStance.Swimming && ask.WaterKit) return BikeRefusal.None;
        return BikeRefusal.NotOnTheGround;
    }

    /// <summary>Why the player can't get off by their own press: only on the ground (a fade or a script takes them off anywhere).</summary>
    public static BikeRefusal WhyNotOff(OpenStance stance) =>
        stance == OpenStance.Standing ? BikeRefusal.None : BikeRefusal.NotOnTheGround;

    /// <summary>
    /// Whether a walker stopped at the water's edge is put on the bike by itself (and taken off again on the far shore):
    /// the water kit fitted, and the bike otherwise to be had there. The water is the bike's, so walking into it is asking
    /// for the bike, as the games' own bike takes to the water at the shore.
    /// </summary>
    public static bool RidesOntoTheWater(in BikeAsk ask) =>
        ask.WaterKit && WhyNot(ask) == BikeRefusal.None;
}
