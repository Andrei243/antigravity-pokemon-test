using System;
using System.Collections.Generic;
using System.Linq;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// Where several on one side of a battle on the land stand (plan 50 · IP12; style guide, "Several on a side"): in a row
/// across the line, each with room by its own height, the player's first on the left of whoever looks along the line and
/// the foe's first on the right, as their HP boxes have them. Three or more foes stand in a bow, those in the middle
/// furthest back, so that nobody is behind another from the menu's camera. Worked out from the heights alone. GPU-free.
/// </summary>
public static class BattleRows
{
    /// <summary>The widest a row is from its first to its last, metres: more than that and they stand closer together.</summary>
    public const double Widest = 9.0;

    /// <summary>How far back the middle of a bow stands, of half its width.</summary>
    public const double Bow = 0.45;

    /// <summary>How much of a row one takes up by its height as it is drawn, metres.</summary>
    public static double RoomOf(double metres) => 0.95 + 0.72 * BattleAsk.InField(metres);

    /// <summary>
    /// Where each stands of a side: metres to the right of whoever looks from the player's side to the foe's, and metres back
    /// from the other side.
    /// </summary>
    /// <param name="metres">How tall each is.</param>
    /// <param name="player">The player's side: its first stands on the left, the foe's on the right.</param>
    /// <param name="calls">The first stands in the middle, where it was met, and whoever answers its call beside it.</param>
    public static IReadOnlyList<(double Right, double Back)> Of(IReadOnlyList<double> metres, bool player, bool calls = false)
    {
        int n = metres.Count;
        var at = new (double Right, double Back)[n];
        if (n < 2) return at;
        var across = new double[n];
        for (int i = 1; i < n; i++) across[i] = across[i - 1] + (RoomOf(metres[i - 1]) + RoomOf(metres[i])) / 2;
        double whole = across[^1], squeeze = Math.Min(1, Widest / whole), middle = calls ? 0 : whole / 2;
        for (int i = 0; i < n; i++)
        {
            double off = (across[i] - middle) * squeeze, t = whole > 0 ? off / (whole * squeeze / 2) : 0;
            at[i] = ((player ? 1 : -1) * off, !player && n > 2 && !calls ? Bow * whole * squeeze / 2 * (1 - t * t) : 0);
        }
        return at;
    }

    /// <summary>How far out from the line a side's row reaches, its bodies' own half widths with it, metres.</summary>
    public static double Reach(IReadOnlyList<double> metres, bool player, bool calls = false) =>
        Of(metres, player, calls).Select((p, i) => Math.Abs(p.Right) + RoomOf(metres[i]) * 0.4).DefaultIfEmpty(0).Max();
}
