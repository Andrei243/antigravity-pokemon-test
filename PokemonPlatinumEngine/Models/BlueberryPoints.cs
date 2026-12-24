using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// Blueberry Points (plan 34 · PD11, its second session; <c>docs/mechanics/rulings.md</c>, "The Indigo Disk"): what the
/// League club writes down for whatever its members do in the Terarium, once the player's name is in its book, and what
/// its dues and Snacksworth's treats are paid with. A story's variable and nothing else, so a script reads and takes it.
/// The numbers are ours. GPU-free.
/// </summary>
public static class BlueberryPoints
{
    /// <summary>The points held, and the open map they are earned in.</summary>
    public const string Variable = "VAR_PALDEA_BLUEBERRY_POINTS", Map = "Terarium";

    /// <summary>The academy's count, and the step of it from which the club counts (the player entered in the BB League).</summary>
    public const string CountVariable = "VAR_PALDEA_BLUEBERRY";
    public const int CountedFrom = 4;

    /// <summary>What each deed is worth: a wild Pokémon felled, one caught, a Trainer beaten, a Tera crystal's raid won.</summary>
    public const int Felled = 3, Caught = 10, Trainer = 15, Raid = 40;

    /// <summary>The most held at once.</summary>
    public const int Most = 9999;

    /// <summary>What a battle won or a catch in the Terarium is worth; nought for a battle lost, run from or fought elsewhere.</summary>
    public static int For(BattleResult result, bool trainer, bool raid, string? openMap) =>
        openMap != Map ? 0 : result switch
        {
            BattleResult.EnemyCaught => Caught,
            BattleResult.PlayerVictory => raid ? Raid : trainer ? Trainer : Felled,
            _ => 0
        };

    /// <summary>Writes points down once the club counts, held to <see cref="Most"/>; gives back how many were added.</summary>
    public static int Add(StoryState story, int points)
    {
        if (points <= 0 || story.Var(CountVariable) < CountedFrom) return 0;
        int held = story.Var(Variable), now = System.Math.Min(Most, held + points);
        if (now > held) story.SetVar(Variable, now);
        return now - held;
    }
}
