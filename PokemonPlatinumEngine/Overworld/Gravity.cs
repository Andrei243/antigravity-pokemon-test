using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>Which way a wall of the Distortion World stands to the floor it is walked onto from: the floor ends at it to the west or to the east; a ceiling goes on from the top of such a wall.</summary>
public enum GravitySide
{
    West,
    East,
    Ceiling
}

/// <summary>
/// A wall or a ceiling of the Distortion World laid out flat (plan 01 · M8, "until gravity turns"; docs/data-files.md, "Walls
/// walked on"): a piece of the map of its own, east of the floor's chunks, whose rows are the floor's rows and whose columns
/// go up the wall. To the rules it is ground like any other; only the picture stands it up where it belongs
/// (<c>Graphics/GravityView</c>).
/// </summary>
/// <param name="Side">How it stands.</param>
/// <param name="X">Its first column on the map.</param>
/// <param name="Z">Its first row, which is the row of the floor it stands beside.</param>
/// <param name="Cols">How many columns it has: a west wall's last is at its foot, an east wall's first; a ceiling's first is over the wall it goes on from.</param>
/// <param name="Rows">How many rows it has.</param>
/// <param name="Edge">The line of the floor it stands up at, in tiles; a ceiling's is its wall's.</param>
/// <param name="Level">The height of that floor, which its tiles have too.</param>
/// <param name="On">For a ceiling, the wall it goes on from.</param>
public sealed record GravityNet(GravitySide Side, int X, int Z, int Cols, int Rows, float Edge, float Level, GravityNet? On = null)
{
    public bool Holds(float x, float z) => x >= X && x < X + Cols && z >= Z && z < Z + Rows;
}

/// <summary>Where a step that turns one's footing comes to: the tile, and the way one faces there.</summary>
public readonly record struct GravityTurn(int X, int Y, Direction Facing);

/// <summary>The walls and ceilings of a map that are walked on, and the steps that lead onto them, off them and from one to the other.</summary>
public sealed class Gravity
{
    private readonly Dictionary<(int X, int Y, Direction Way), GravityTurn> turns = new();

    /// <summary>The walls and ceilings, in the order the map names them.</summary>
    public IReadOnlyList<GravityNet> Nets { get; }

    /// <summary>The width of the map's floors: everything east of it is walls and ceilings laid flat.</summary>
    public int FloorWidth { get; }

    public Gravity(int floorWidth, IReadOnlyList<GravityNet> nets)
    {
        FloorWidth = floorWidth;
        Nets = nets;
    }

    /// <summary>Joins two tiles: a step <paramref name="way"/> from the first is a step onto the second, and a step <paramref name="back"/> from that leads back.</summary>
    public void Join((int X, int Y) from, Direction way, (int X, int Y) to, Direction back)
    {
        turns[(from.X, from.Y, way)] = new GravityTurn(to.X, to.Y, FieldMovement.Opposite(back));
        turns[(to.X, to.Y, back)] = new GravityTurn(from.X, from.Y, FieldMovement.Opposite(way));
    }

    /// <summary>Where a step from a tile turns one's footing to, or null where it is a step like any other.</summary>
    public GravityTurn? From(int x, int y, Direction way) => turns.TryGetValue((x, y, way), out var turn) ? turn : null;

    /// <summary>Every step that turns one's footing: the tile it is taken from and the one it comes to.</summary>
    public IEnumerable<((int X, int Y) From, (int X, int Y) To)> Ways => turns.Select(t => ((t.Key.X, t.Key.Y), (t.Value.X, t.Value.Y)));

    /// <summary>The wall or the ceiling a point of the map lies on, or null on a floor.</summary>
    public GravityNet? At(float x, float z)
    {
        if (x < FloorWidth) return null;
        foreach (var net in Nets) if (net.Holds(x, z)) return net;
        return null;
    }
}
