using System;
using System.Linq;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// When a move is mastered (plan 23 · Z19, Hisui's battle styles; our own rule, <c>docs/mechanics/rulings.md</c>, "Battle
/// styles"): a move the Pokémon learns by level is mastered once it stands <see cref="LevelsPast"/> levels past the level it
/// learns it at (a move learned at 1, or on evolving, at <see cref="LevelsPast"/> + 1); a move it doesn't learn by level
/// (a machine's, a tutor's, an Egg's) is never mastered by level. Mastery stays once it is had (<see cref="Move.Mastered"/>,
/// saved), so a move forgotten and learned again, or a level lost, keeps nothing and loses nothing of it. The game asks it of
/// the player's Pokémon in Hisui as each battle there begins and after it ends.
/// </summary>
public static class Mastery
{
    /// <summary>How many levels past the level a move is learned at it is mastered.</summary>
    public const int LevelsPast = 10;

    /// <summary>The level the Pokémon masters a move at by level, or null where it never does.</summary>
    public static int? LevelFor(Pokemon p, string move)
    {
        var learned = p.Learnset.Where(l => string.Equals(l.MoveName, move, StringComparison.Ordinal)).Select(l => (int?)Math.Max(1, l.Level)).Min();
        return learned is { } level ? level + LevelsPast : null;
    }

    /// <summary>Masters every move of the Pokémon its level has reached; how many it mastered now.</summary>
    public static int Learn(Pokemon p)
    {
        if (p.IsEgg) return 0;
        int now = 0;
        foreach (var m in p.Moves)
        {
            if (m.Mastered || LevelFor(p, m.Name) is not { } at || p.Level < at) continue;
            m.Mastered = true;
            now++;
        }
        return now;
    }
}
