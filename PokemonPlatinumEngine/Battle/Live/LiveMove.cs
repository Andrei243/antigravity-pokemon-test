using System;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>What a move takes in as it lands (plan 49, decision 4).</summary>
public enum LiveShape
{
    /// <summary>A short band in front of its user.</summary>
    Strike,
    /// <summary>A long band from its user through where it was aimed.</summary>
    Line,
    /// <summary>A circle on the ground where it was aimed.</summary>
    Circle,
    /// <summary>A circle round its user.</summary>
    Round,
    /// <summary>Its user alone, or the field: nobody has to stand anywhere.</summary>
    Self
}

internal static class LiveShapes
{
    /// <summary>Whether a move is meant for somebody across the field, who then has to stand in its shape.</summary>
    public static bool IsAimed(MoveTarget target) => target is not (MoveTarget.User or MoveTarget.UserSide or MoveTarget.UserOrAlly or MoveTarget.Field
        or MoveTarget.FoeSide or MoveTarget.UserAndAllies or MoveTarget.Ally or MoveTarget.Allies or MoveTarget.AllPokemon);
}

/// <summary>
/// A move on the clock, its row of the table (<see cref="LiveMoves"/>) in ticks: its shape, how far it reaches past its
/// user, half its width (or a circle's radius), its wind-up, its way there and how long it is away; what it takes to get
/// ready before the wind-up, whether its shape goes after its target, and whether its user goes with it.
/// </summary>
public readonly record struct LiveMove(LiveShape Shape, int Reach, int Half, int WindUp, int Travel, int Cooldown, int Gathers = 0, bool Follows = false, bool Carries = false)
{
    /// <summary>How near its user goes before winding it up, middle to middle: well within the shape, so the other has to do something about it.</summary>
    internal int From(int userRadius, int targetRadius) => targetRadius + Shape switch
    {
        LiveShape.Round => Math.Max(20, Half - 40),
        LiveShape.Strike => userRadius + Reach - 25,
        LiveShape.Self => 100_000,
        _ => Reach - 80
    };
}
