using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>What a bowl of Max Soup would do for a Pokémon, as the script's <c>team soup</c> answers it.</summary>
public enum SoupAnswer
{
    /// <summary>Nobody chosen, or an Egg.</summary>
    Nobody = 0,
    /// <summary>It would have the Gigantamax Factor.</summary>
    Gains = 1,
    /// <summary>It has it, and would lose it.</summary>
    Loses = 2,
    /// <summary>The soup does nothing for its kind.</summary>
    NoForm = 3,
    /// <summary>An Urshifu, which won't touch it without Max Honey in it.</summary>
    WantsHoney = 4,
    /// <summary>Too few Max Mushrooms in the bag.</summary>
    NoMushrooms = 5
}

/// <summary>
/// Max Soup (plan 33 · GL8; <c>docs/mechanics/rulings.md</c>, "The Isle of Armor's story"): three Max Mushrooms cooked at the
/// Master Dojo give a Pokémon with a Gigantamax form the Gigantamax Factor, and take it from one that has it. An Urshifu's
/// bowl has a jar of Max Honey in it too. GPU-free.
/// </summary>
public static class MaxSoup
{
    public const string Mushrooms = "Max Mushrooms", Honey = "Max Honey";
    public const int MushroomsABowl = 3;

    /// <summary>What a bowl would do for a Pokémon, with what the bag holds.</summary>
    public static SoupAnswer Ask(Pokemon? p, Inventory bag)
    {
        if (p == null || p.IsEgg) return SoupAnswer.Nobody;
        if (BattleCore.GigantamaxFormFor(p) == null) return SoupAnswer.NoForm;
        if (Held(bag, Mushrooms) < MushroomsABowl) return SoupAnswer.NoMushrooms;
        if (WantsHoney(p) && Held(bag, Honey) < 1) return SoupAnswer.WantsHoney;
        return p.GigantamaxFactor ? SoupAnswer.Loses : SoupAnswer.Gains;
    }

    /// <summary>Serves the bowl <see cref="Ask"/> allowed: what is in it leaves the bag and the Factor is turned round.</summary>
    public static void Serve(Pokemon p, Inventory bag)
    {
        bag.RemoveItem(ItemDatabase.Get(Mushrooms)!, MushroomsABowl);
        if (WantsHoney(p)) bag.RemoveItem(ItemDatabase.Get(Honey)!, 1);
        p.GigantamaxFactor = !p.GigantamaxFactor;
    }

    private static bool WantsHoney(Pokemon p) => p.Species.Name == "Urshifu" && !p.GigantamaxFactor;

    private static int Held(Inventory bag, string item) => ItemDatabase.Get(item) is { } data ? bag.GetQuantity(data) : 0;
}
