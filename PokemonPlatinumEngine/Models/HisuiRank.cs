using System.Collections.Generic;
using System.Linq;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The Survey Corps' rank in Hisui (plan 23 · Z19; our own numbers, <c>docs/mechanics/rulings.md</c>, "The research
/// rank"): read from the Pokédex's research (plan 15 · E1) and nothing else, so nothing is saved for it. Its score is the
/// research points of every species of the Hisui Pokédex together (each rung of each task a point, as a species' level is
/// its points out of ten), and the rank is the highest of <see cref="Thresholds"/> the score has reached, 1 to 10. The
/// story asks it through the scripts' built-in <c>HISUI_RANK</c>: Kleavor's request waits for rank 2.
/// </summary>
public static class HisuiRank
{
    /// <summary>The Pokédex the rank counts: Hisui's (<c>Data/regions/hisui.json</c>'s).</summary>
    public const string Dex = "hisui";

    /// <summary>The score each rank asks, from rank 1 (nothing) to rank 10.</summary>
    public static readonly IReadOnlyList<int> Thresholds = new[] { 0, 12, 30, 60, 100, 150, 220, 300, 400, 520 };

    /// <summary>The highest rank.</summary>
    public static int Highest => Thresholds.Count;

    /// <summary>The rank Kleavor's request waits for.</summary>
    public const int ForKleavor = 2;

    /// <summary>The research points of every species of the Hisui Pokédex together.</summary>
    public static int ScoreOf(Research research) => Pokedex.Entries(Dex).Sum(e => research.Points(e.Species).Points);

    /// <summary>The rank a score has reached, 1 to <see cref="Highest"/>.</summary>
    public static int RankFor(int score)
    {
        int rank = 0;
        while (rank < Thresholds.Count && score >= Thresholds[rank]) rank++;
        return rank < 1 ? 1 : rank;
    }

    /// <summary>The rank the research has reached.</summary>
    public static int Of(Research research) => RankFor(ScoreOf(research));

    /// <summary>The score the next rank asks, or null at the highest.</summary>
    public static int? NextAt(int rank) => rank >= Highest ? null : Thresholds[rank];
}
