using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>A point or a way on the arena's plane: whole centimetres (a way in thousandths), +Z toward where the player begins, so a tick is the same on every machine.</summary>
public readonly record struct LivePoint(int X, int Z)
{
    public static LivePoint operator +(LivePoint a, LivePoint b) => new(a.X + b.X, a.Z + b.Z);
    public static LivePoint operator -(LivePoint a, LivePoint b) => new(a.X - b.X, a.Z - b.Z);

    /// <summary>The point so far along a way from this one.</summary>
    public LivePoint Along(LivePoint way, int distance) => new((int)(X + (long)way.X * distance / 1000), (int)(Z + (long)way.Z * distance / 1000));

    public int DistanceTo(LivePoint other)
    {
        long dx = X - other.X, dz = Z - other.Z;
        return (int)Root(dx * dx + dz * dz);
    }

    /// <summary>The way from this point to another, a thousand long; <paramref name="otherwise"/> where they are one.</summary>
    public LivePoint WayTo(LivePoint other, LivePoint otherwise)
    {
        long dx = other.X - X, dz = other.Z - Z, length = Root((dx * dx + dz * dz) * 1_000_000);
        return length == 0 ? otherwise : new((int)(dx * 1_000_000 / length), (int)(dz * 1_000_000 / length));
    }

    /// <summary>The whole square root, rounded down: the floating point only guesses it.</summary>
    internal static long Root(long v)
    {
        long r = (long)Math.Sqrt(v);
        while (r * r > v) r--;
        while ((r + 1) * (r + 1) <= v) r++;
        return r;
    }
}

/// <summary>Something that stands on the arena and is walked round, a circle like everyone on it. No move is stopped by one.</summary>
public readonly record struct LiveBlock(int X, int Z, int Radius);

/// <summary>Where a battle on the clock is fought: a disc of the place's ground round (0, 0), and what the stage has standing on it.</summary>
public sealed record LiveArena(int Radius, IReadOnlyList<LiveBlock> Blocks)
{
    /// <summary>The bare disc the prototype was judged on, fourteen metres across.</summary>
    public static LiveArena Plain { get; } = new(700, Array.Empty<LiveBlock>());

    /// <summary>A body's place, kept on the disc and out of whatever stands on it.</summary>
    internal LivePoint Within(LivePoint at, int radius)
    {
        foreach (var block in Blocks)
        {
            var middle = new LivePoint(block.X, block.Z);
            int apart = radius + block.Radius, now = middle.DistanceTo(at);
            if (now < apart) at = middle.Along(middle.WayTo(at, new(0, 1000)), apart);
        }
        int room = Radius - radius, off = at.DistanceTo(default);
        return off > room ? new((int)((long)at.X * room / off), (int)((long)at.Z * room / off)) : at;
    }
}
