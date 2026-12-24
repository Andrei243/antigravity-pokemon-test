using System;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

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
/// A move on the clock: its shape, how far it reaches past its user, half its width (or a circle's radius), and in ticks
/// its wind-up, its way there and how long it is away. <see cref="Of"/> is the rule that works them out from the move's
/// own data, the prototype's (LB0); the table with the rows set by hand is plan 49 · LB2's. The numbers are ours.
/// </summary>
public readonly record struct LiveMove(LiveShape Shape, int Reach, int Half, int WindUp, int Travel, int Cooldown)
{
    /// <summary>What a turn spent getting ready comes to: a wind-up a second and a third longer.</summary>
    public const int GetsReady = 40;

    public static LiveMove Of(MoveData data, MoveCategory category, int power, MoveTarget target, bool getsReady)
    {
        var shape = !LiveShapes.IsAimed(target) ? LiveShape.Self
            : target == MoveTarget.AllOthers ? LiveShape.Round
            : data.Flags.HasFlag(MoveFlags.Contact) ? LiveShape.Strike
            : category == MoveCategory.Status || data.Accuracy == 0 ? LiveShape.Circle
            : LiveShape.Line;
        var (reach, half, windUp, travel) = shape switch
        {
            LiveShape.Strike => (120, 55, 12, 0),
            LiveShape.Line => (850, 45, 18, 10),
            LiveShape.Circle => (700, 130, 22, 10),
            LiveShape.Round => (0, 300, 20, 4),
            _ => (0, 0, 10, 0)
        };
        // What would miss now and then winds up longer instead (decision 5): a tick for every three points under a hundred
        if (data.Accuracy is > 0 and < 100) windUp += (100 - data.Accuracy) / 3;
        if (data.Priority > 0) windUp /= 2;
        if (getsReady) windUp += GetsReady;
        // A second and a half and a thirtieth more for every point of power; six seconds for a move that only gives something
        return new(shape, reach, half, Math.Max(1, windUp), travel, category == MoveCategory.Status ? 180 : 45 + power);
    }

    /// <summary>How near its user goes before winding it up, middle to middle: well within the shape, so the other has to do something about it.</summary>
    internal int From(int userRadius, int targetRadius) => targetRadius + Shape switch
    {
        LiveShape.Round => Half - 40,
        LiveShape.Strike => userRadius + Reach - 25,
        LiveShape.Self => 100_000,
        _ => Reach - 80
    };
}
