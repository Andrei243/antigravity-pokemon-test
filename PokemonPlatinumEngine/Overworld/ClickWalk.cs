using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// Click to walk (plan 30 · FM11; style guide, "The pointer"): a way to a tile clicked, by <c>Policy.Route</c> over the
/// field's own steps, followed a step at a time. GPU-free: it says which way to step next from where the player is, and
/// when the walk is over (arrived, or off the way and no new way, or stuck). The engine gives the steps to the player as
/// its scripts' steering does, or as the stick in a free region; any input of the player's stops it there.
/// </summary>
public sealed class ClickWalk
{
    /// <summary>How many tiles the search may look at: a click is on the picture, so its tile is near.</summary>
    public const int MostLooked = 6000;

    /// <summary>How long the player may stand still on the way before the walk is given up.</summary>
    public const float StuckSeconds = 0.8f;

    public string MapName { get; }
    public (int X, int Y) Goal { get; }
    private List<Direction> ways = new();
    private List<(int X, int Y)> tiles = new();
    private (int X, int Y) lastTile;
    private float still;
    private int replans;

    private ClickWalk(string map, (int X, int Y) goal)
    {
        MapName = map;
        Goal = goal;
    }

    /// <summary>A walk from where the player stands to a tile; null where no way leads there (or the player stands on it).</summary>
    public static ClickWalk? To(Map map, int x, int y, Walker walker, int goalX, int goalY)
    {
        var walk = new ClickWalk(map.Name, (goalX, goalY));
        return walk.Plan(map, x, y, walker) && walk.ways.Count > 0 ? walk : null;
    }

    private bool Plan(Map map, int x, int y, Walker walker)
    {
        var (gx, gy) = Goal;
        var steps = Core.Autoplay.Policy.Route(map, x, y, walker, (tx, ty) => tx == gx && ty == gy, gx, gy, null, MostLooked);
        if (steps == null) return false;
        ways = steps;
        tiles = new List<(int X, int Y)>(steps.Count) { (x, y) };
        float h = walker.Height;
        var mode = walker.Mode;
        int cx = x, cy = y;
        foreach (var step in steps)
        {
            var s = FieldMovement.Step(map, cx, cy, step, walker with { Height = h, Mode = mode, Running = false, Climbing = false });
            (cx, cy, h, mode) = (s.X, s.Y, s.Height, s.Mode);
            tiles.Add((cx, cy));
        }
        lastTile = (x, y);
        still = 0f;
        return true;
    }

    /// <summary>The tiles the way goes through, from where it began to the goal.</summary>
    public IReadOnlyList<(int X, int Y)> Tiles => tiles;

    /// <summary>
    /// The way to step now, from the tile the player stands on (or is stepping onto); null when the walk is over:
    /// <see cref="Arrived"/> says whether it reached its tile.
    /// </summary>
    public Direction? Next(Map map, int x, int y, Walker walker, float dt)
    {
        if (!string.Equals(map.Name, MapName, StringComparison.OrdinalIgnoreCase)) return null;
        if ((x, y) == Goal)
        {
            Arrived = true;
            return null;
        }
        if ((x, y) == lastTile) still += dt;
        else (lastTile, still) = ((x, y), 0f);
        int at = tiles.IndexOf((x, y));
        if (at < 0 || at >= ways.Count || still > StuckSeconds)
        {
            // Off the way (a ledge taken, someone in the way, a slide): searched again, a few times at most
            if (++replans > 3 || !Plan(map, x, y, walker) || ways.Count == 0) return null;
            at = 0;
        }
        return ways[at];
    }

    /// <summary>Whether the walk ended on its tile.</summary>
    public bool Arrived { get; private set; }
}
