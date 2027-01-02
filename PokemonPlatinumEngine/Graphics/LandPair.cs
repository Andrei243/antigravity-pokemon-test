using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Two who face one another in a battle of several on the land (plan 50 · IP12): one of the player's side and one of the other, with a
/// line, a frame, bodies and an answer of the land's of their own. <b>A move between two of them is played as the same move in a
/// battle of two</b>, along their own line, by everything that plays one there; the picture is put together in the world, where
/// every pair's frame ends. One against one is a single pair, which is the battle's own frame and bodies and nothing beside them.
/// </summary>
internal sealed class LandPair
{
    public required int Own { get; init; }
    public required int Foe { get; init; }
    public required BattlePlace Place { get; init; }
    public required BattleFrame Frame { get; init; }
    public required BattleActor Actor { get; init; }
    public required LandTouch Touch { get; init; }

    /// <summary>Where the two are this frame in the pair's own space, whatever place is asked of a side.</summary>
    public required FxPlaces Places { get; set; }

    /// <summary>How a mark about each of the two is turned for the stage's camera's sake (the battle's picture works it out each frame).</summary>
    public float[] Turns { get; } = new float[2];

    public int SlotOf(BattleSide side) => side == BattleSide.Player ? Own : Foe;
    public bool Has(BattleSide side, int slot) => SlotOf(side) == slot;
}

/// <summary>Who stands where in a battle on the land, by the battle's places (plan 50 · IP12): the spots, and the pair each move is played in.</summary>
internal sealed class LandRanks
{
    private readonly BattlePlace place;
    private readonly Func<(int Own, int Foe), LandPair> made;
    private readonly Dictionary<(int, int), LandPair> pairs = new();
    private readonly Vector3[][] spots;

    /// <param name="alone">One against one: the battle's own frame and bodies as their only pair; null for several.</param>
    public LandRanks(BattlePlace place, LandPair? alone, Func<(int Own, int Foe), LandPair> made)
    {
        (this.place, this.made) = (place, made);
        if (alone != null) pairs[(0, 0)] = alone;
        Vector3 On(OpenVec v) => new((float)v.X, (float)place.Height(v.X, v.Z), (float)v.Z);
        spots = new[] { place.Owns.Select(On).ToArray(), place.Foes.Select(On).ToArray() };
    }

    /// <summary>How many places a side has on this ground.</summary>
    public int Count(BattleSide side) => Math.Max(1, spots[(int)side].Length);

    /// <summary>Where a place of a side stands, on the land.</summary>
    public Vector3 Spot(BattleSide side, int slot) => spots[(int)side][Math.Clamp(slot, 0, spots[(int)side].Length - 1)];

    /// <summary>Every pair a move has been played in or somebody stands facing another in.</summary>
    public IReadOnlyCollection<LandPair> Pairs => pairs.Values;

    /// <summary>The pair of a place of the player's side and one of the other.</summary>
    public LandPair Of(int own, int foe)
    {
        (own, foe) = (Math.Clamp(own, 0, Count(BattleSide.Player) - 1), Math.Clamp(foe, 0, Count(BattleSide.Enemy) - 1));
        if (!pairs.TryGetValue((own, foe), out var pair)) pairs[(own, foe)] = pair = made((own, foe));
        return pair;
    }

    public LandPair Of(BattleSide side, int slot, int other) => side == BattleSide.Player ? Of(slot, other) : Of(other, slot);

    /// <summary>Who of the other side somebody looks at who has nothing to do: whoever of those there stands nearest across the line.</summary>
    public LandPair Facing(BattleSide side, int slot, Func<int, bool> there)
    {
        var other = side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        var at = Spot(side, slot);
        int best = -1;
        float least = float.MaxValue;
        for (int i = 0; i < Count(other); i++)
        {
            if (!there(i)) continue;
            float far = Vector3.DistanceSquared(at, Spot(other, i));
            if (far < least - 0.01f) (best, least) = (i, far);
        }
        return Of(side, slot, Math.Max(0, best));
    }
}
