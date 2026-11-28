using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>The three gifts a café's tenth stamp gives (plan 43 · LF9; the user's 37a): a decoration, a dye, a studio backdrop.</summary>
public enum CafeGift { Kettle, Teal, Teahouse }

/// <summary>A drink of a café's menu: its id (its words are <c>ui.json</c>'s) and its price.</summary>
public sealed class CafeDrink
{
    [DataRequired] public string Id { get; set; } = "";
    [DataRequired] public int Price { get; set; }
}

/// <summary>A café of <c>cafes.json</c>: its id, region, the place its counter stands in, its own gift and its menu.</summary>
public sealed class Cafe
{
    [DataRequired] public string Id { get; set; } = "";
    [DataRequired] public string Region { get; set; } = "";
    /// <summary>The area's key or the room's name the counter stands in.</summary>
    [DataRequired] public string Place { get; set; } = "";
    [DataRequired] public CafeGift Gift { get; set; }
    [DataRequired] public List<CafeDrink> Drinks { get; set; } = new();
}

/// <summary>What <c>cafes.json</c> holds.</summary>
public sealed class CafeFile
{
    [DataRequired] public List<Cafe> Cafes { get; set; } = new();
}

/// <summary>The cafés (plan 43 · LF9), read strictly from <c>Data/cafes.json</c> once. GPU-free.</summary>
public static class CafeDatabase
{
    public const string FileName = "cafes.json";

    private static readonly Lazy<CafeFile> file = new(() => GameDataFiles.Load<CafeFile>(FileName, strict: true));

    /// <summary>Every café, in the file's order (the folk's seats go by it).</summary>
    public static IReadOnlyList<Cafe> All => file.Value.Cafes;

    public static Cafe? Get(string? id) => All.FirstOrDefault(c => string.Equals(c.Id, id, StringComparison.OrdinalIgnoreCase));

    /// <summary>The café whose counter stands in a place; null for none.</summary>
    public static Cafe? At(string? place) => All.FirstOrDefault(c => string.Equals(c.Place, place, StringComparison.OrdinalIgnoreCase));
}

/// <summary>A café's card: the stamps on it, the day the last was given and whether its tenth's gift is taken.</summary>
public sealed class CafeCard
{
    public int Stamps { get; set; }
    /// <summary>The day of the last stamp, by <see cref="ApricornBox.DayOf"/>; -1 for none.</summary>
    public int LastDay { get; set; } = -1;
    public bool Gifted { get; set; }
}

/// <summary>What a drink paid for came to at its café today.</summary>
public enum CafeVisit
{
    /// <summary>Paid; the card was stamped already today, so nothing more.</summary>
    Paid,
    /// <summary>Paid, stamped and the lead's friendship raised.</summary>
    Stamped,
    /// <summary>As <see cref="Stamped"/>, and the stamp was the tenth: the café's gift is due.</summary>
    Tenth
}

/// <summary>
/// The cafés' cards (plan 43 · LF9; <c>SaveData.CafeCards</c>, null while empty, so no save version was raised): a stamp
/// once a day at each café, the tenth giving the café's gift once. Plain data, GPU-free.
/// </summary>
public sealed class CafeCards
{
    /// <summary>The stamps a card holds.</summary>
    public const int Full = 10;

    private readonly Dictionary<string, CafeCard> cards = new(StringComparer.OrdinalIgnoreCase);

    public bool IsEmpty => cards.Count == 0;

    public CafeCard? Of(string cafe) => cards.GetValueOrDefault(cafe);

    public int StampsAt(string cafe) => Of(cafe)?.Stamps ?? 0;

    /// <summary>Whether a drink at the café would stamp its card on that day.</summary>
    public bool StampsToday(string cafe, int day) => Of(cafe) is not { } card || card.LastDay != day && card.Stamps < Full;

    /// <summary>
    /// A drink paid for at a café on a day: the stamp once a day (none past the tenth), and whether it was the tenth. The
    /// friendship that goes with the stamp is the caller's (<see cref="FriendshipEvent.Cafe"/>).
    /// </summary>
    public CafeVisit Drink(string cafe, int day)
    {
        if (!StampsToday(cafe, day)) return CafeVisit.Paid;
        if (!cards.TryGetValue(cafe, out var card)) cards[cafe] = card = new CafeCard();
        card.Stamps++;
        card.LastDay = day;
        return card.Stamps == Full && !card.Gifted ? CafeVisit.Tenth : CafeVisit.Stamped;
    }

    /// <summary>Whether the café's tenth stamp is on the card and its gift not yet given.</summary>
    public bool GiftDue(string cafe) => Of(cafe) is { Stamps: >= Full, Gifted: false };

    /// <summary>The café's gift marked given.</summary>
    public void Gift(string cafe)
    {
        if (cards.TryGetValue(cafe, out var card)) card.Gifted = true;
    }

    public void Clear() => cards.Clear();

    public Dictionary<string, CafeCard>? ToSave() =>
        IsEmpty ? null : cards.ToDictionary(c => c.Key, c => new CafeCard { Stamps = c.Value.Stamps, LastDay = c.Value.LastDay, Gifted = c.Value.Gifted });

    public void Load(IReadOnlyDictionary<string, CafeCard>? saved)
    {
        cards.Clear();
        if (saved == null) return;
        foreach (var (cafe, card) in saved)
            if (CafeDatabase.Get(cafe) != null)
                cards[cafe] = new CafeCard { Stamps = Math.Clamp(card.Stamps, 0, Full), LastDay = card.LastDay, Gifted = card.Gifted };
    }

    /// <summary>The story flags that say a gift is had, by gift.</summary>
    public static string FlagOf(CafeGift gift) => gift switch
    {
        CafeGift.Kettle => "FLAG_CAFE_GIFT_KETTLE",
        CafeGift.Teal => "FLAG_CAFE_GIFT_TEAL",
        _ => "FLAG_CAFE_GIFT_TEAHOUSE"
    };

    /// <summary>The decoration the kettle is, the dye teal is and the studio backdrop the teahouse is.</summary>
    public const string KettleDecoration = "Brass Kettle", TealDye = "teal", TeahouseBackdrop = "studio_teahouse";

    /// <summary>
    /// The gift a café's tenth stamp gives: its own, or the first of the others not yet had, or the kettle once all three
    /// are (a decoration, of which the PC holds more than one).
    /// </summary>
    public static CafeGift GiftFor(Cafe cafe, Func<CafeGift, bool> had)
    {
        if (!had(cafe.Gift)) return cafe.Gift;
        foreach (var g in Enum.GetValues<CafeGift>())
            if (!had(g)) return g;
        return CafeGift.Kettle;
    }
}
