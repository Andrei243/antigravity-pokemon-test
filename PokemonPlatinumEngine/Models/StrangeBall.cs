using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The Strange Ball on a Pokémon brought out of Hisui (plan 23 · Z18, second part; <c>docs/mechanics/rulings.md</c>,
/// "Catching from the field"): the later games show a Pokémon of Legends: Arceus's in a Strange Ball, since the balls of
/// Hisui's makers are no ball of theirs. Here a Pokémon that belongs to Hisui (<see cref="Pokemon.Region"/>) is shown in one
/// wherever it is seen outside Hisui, and in its own ball in Hisui. It is a look alone: <see cref="Pokemon.Ball"/> is never
/// changed, so the save, a catch's rules and a ball's bonuses (none for the Strange Ball, which catches as a Poké Ball) are as
/// they were. GPU-free.
/// </summary>
public static class StrangeBall
{
    public const string Name = "Strange Ball";

    /// <summary>The region the game stands in, which the engine sets every frame; null for a tool or a test with no game, where every ball is its own.</summary>
    public static string? Here { get; set; }

    /// <summary>The ball a Pokémon in <paramref name="ball"/> is shown in, standing in <paramref name="here"/>: the Strange Ball for one of Hisui's outside Hisui, else its own.</summary>
    public static string Shown(Pokemon? pokemon, string ball, string? here) =>
        pokemon?.Region == RegionDatabase.Hisui && here != null && here != RegionDatabase.Hisui ? Name : ball;
}
