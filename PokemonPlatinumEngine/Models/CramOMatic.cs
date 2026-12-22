using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The cram-o-matic (plan 33 · GL8; <c>docs/mechanics/rulings.md</c>, "The Isle of Armor's story"): four items dropped into
/// the Master Dojo's machine come out as one. Four of a kind with a recipe of their own always give that recipe's item;
/// any others are told by what the four are worth together, the shelf they reach and a die on it. The shelves and the
/// recipes are ours, and what comes out never sells for more than the shelf's floor asked. GPU-free.
/// </summary>
public static class CramOMatic
{
    /// <summary>How many items a go takes.</summary>
    public const int Slots = 4;

    /// <summary>A shelf: what the four must be worth in the shops at least, and what stands on it.</summary>
    public sealed record Shelf(int Worth, IReadOnlyList<string> Items);

    /// <summary>The shelves, the poorest first.</summary>
    public static readonly IReadOnlyList<Shelf> Shelves = new[]
    {
        new Shelf(0, new[] { "Exp. Candy XS", "Fresh Water", "Poké Ball" }),
        new Shelf(1500, new[] { "Exp. Candy S", "Great Ball", "Super Potion", "Repel" }),
        new Shelf(6000, new[] { "Exp. Candy M", "Ultra Ball", "Full Heal", "Ether" }),
        new Shelf(16000, new[] { "Exp. Candy L", "PP Up", "Rare Candy", "Wishing Piece", "Max Mushrooms" }),
        new Shelf(40000, new[] { "Exp. Candy XL", "Dynamax Candy", "Bottle Cap", "Ability Capsule" }),
    };

    /// <summary>What four of one thing always give.</summary>
    public static readonly IReadOnlyDictionary<string, string> Recipes = new Dictionary<string, string>(StringComparer.Ordinal)
    {
        ["Big Mushroom"] = "Max Mushrooms",
        ["Exp. Candy L"] = "Exp. Candy XL",
        ["Bottle Cap"] = "Gold Bottle Cap",
    };

    /// <summary>What the four are worth together: each its price in a shop.</summary>
    public static int WorthOf(IEnumerable<ItemData> items) => items.Sum(i => Math.Max(0, i.Price));

    /// <summary>The shelf four items reach.</summary>
    public static Shelf ShelfOf(IEnumerable<ItemData> items)
    {
        int worth = WorthOf(items);
        return Shelves.Last(s => worth >= s.Worth);
    }

    /// <summary>What comes out for four items, on the caller's die (a number below the one it is asked for; not asked for a recipe).</summary>
    public static string Cram(IReadOnlyList<ItemData> items, Func<int, int> die)
    {
        if (items.Count != Slots) throw new ArgumentException($"the machine takes {Slots} items", nameof(items));
        if (items.All(i => i.Name == items[0].Name) && Recipes.TryGetValue(items[0].Name, out string? own)) return own;
        var shelf = ShelfOf(items);
        return shelf.Items[die(shelf.Items.Count)];
    }
}
