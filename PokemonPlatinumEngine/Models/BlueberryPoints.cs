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

    /// <summary>
    /// The academy's students, whose battles the club writes down: by their ids in the data. Its four and its Champion pay by
    /// their own scripts, and were paid for twice (found 2027-01-02).
    /// </summary>
    public const string Students = "paldea_bb_student_";

    /// <summary>What a battle won or a catch in the Terarium is worth, <paramref name="student"/> where a student was battled; nought for a battle lost, run from or fought elsewhere.</summary>
    public static int For(BattleResult result, bool trainer, bool raid, string? openMap, bool student = true) =>
        openMap != Map ? 0 : result switch
        {
            BattleResult.EnemyCaught => Caught,
            BattleResult.PlayerVictory => raid ? Raid : trainer ? (student ? Trainer : 0) : Felled,
            _ => 0
        };

    /// <summary>Writes points down once the club counts, held to <see cref="Most"/>; gives back how many were added.</summary>
    public static int Add(StoryState story, int points)
    {
        if (points <= 0 || story.Var(CountVariable) < CountedFrom) return 0;
        // (a script's own sixty may have gone over the most: those stay, and nothing is added to them)
        int held = story.Var(Variable), now = System.Math.Max(held, System.Math.Min(Most, held + points));
        if (now > held) story.SetVar(Variable, now);
        return now - held;
    }
}
