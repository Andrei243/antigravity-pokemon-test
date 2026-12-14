using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// Where a Pokémon was met, as the summary's memo, the PC's panel and the Hall of Fame's card say it. What a Pokémon
/// keeps of it is English (the save's): a place's name, which is shown as the language names the place (an area's or a
/// room's, <see cref="LocalNames.PlaceShown"/>), or the words of an in-game trade and of a stroll, which name no place
/// and have lines of their own ("Met at a trade" was the summary's, and no preposition before them is Romanian). A
/// hatched Pokémon (met at level nought) says where it hatched.
/// </summary>
public static class MetWords
{
    /// <summary>How a Pokémon came, where what it keeps names no place: <c>trade</c>, <c>stroll</c>; null for a place.</summary>
    public static string? HowCame(string? kept) => kept switch
    {
        NpcTrade.MetBy => "trade",
        StrollCounter.MetPlace => "stroll",
        _ => null
    };

    /// <summary>The line under the summary memo's MET.</summary>
    public static string Memo(Pokemon p)
    {
        if (HowCame(p.MetLocation) is { } how) return Text.Of($"summary.memo.came.{how}", ("level", p.MetLevel));
        string where = p.MetLocation is { Length: > 0 } place ? LocalNames.PlaceShown(null, place) : "";
        return where.Length == 0 ? Text.Of("summary.memo.unknownLine")
            : p.MetLevel == 0 ? Text.Of("summary.memo.hatchedLine", ("where", where))
            : Text.Of("summary.memo.metLine", ("where", where), ("level", p.MetLevel));
    }

    /// <summary>The line under the PC panel's MET, for a Pokémon that keeps where it was met.</summary>
    public static string Boxes(Pokemon p)
    {
        if (HowCame(p.MetLocation) is { } how) return Text.Of($"boxes.came.{how}", ("level", p.MetLevel));
        string where = PlaceWords.In(p.MetLocation ?? "");
        return p.MetLevel == 0 ? Text.Of("boxes.hatchedLine", ("where", where))
            : Text.Of("boxes.metLine", ("where", where), ("level", p.MetLevel));
    }

    /// <summary>The Hall of Fame card's line.</summary>
    public static string Card(Pokemon p)
    {
        if (HowCame(p.MetLocation) is { } how) return Text.Of($"ceremony.came.{how}", ("level", p.MetLevel));
        string place = p.MetLocation is { Length: > 0 } kept ? LocalNames.PlaceShown(null, kept) : "";
        return place.Length == 0 ? Text.Of("ceremony.metAlong")
            : p.MetLevel == 0 ? Text.Of("ceremony.hatchedAt", ("place", place))
            : Text.Of("ceremony.metAt", ("place", place), ("level", p.MetLevel));
    }
}
