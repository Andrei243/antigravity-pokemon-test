using System;
using System.Collections.Generic;
using System.Globalization;
using Raylib_cs;

namespace PokemonPlatinumEngine.Data;

/// <summary>One of a model's own colours and what it is on the shiny (the same colour where the shiny keeps it).</summary>
public readonly record struct ShinyPair(Color From, Color To);

/// <summary>
/// The shiny looks in the games' own colours (plan 48 · BL-S): <c>Data/shiny-colours.json</c>, a row a model (a species, a
/// form or a female look by the name its model goes by), each its own colours in the order of how much of it they cover,
/// <c>RRGGBB&gt;RRGGBB</c> where the shiny changes one and <c>RRGGBB</c> where it keeps it. Numbers alone, written by
/// <c>tools/BlenderAnim/blender/shinytable.py</c>, never by hand; a model with no row (a species of ours, a form of our
/// own) takes <c>Graphics/ShinyPalettes</c>' palette or rule.
/// </summary>
public static class ShinyColours
{
    public const string FileName = "shiny-colours.json";

    private static readonly Dictionary<string, string> Rows = new(GameDataFiles.Load<Dictionary<string, string>>(FileName), StringComparer.OrdinalIgnoreCase);

    /// <summary>The names that have a row.</summary>
    public static IReadOnlyCollection<string> Names => Rows.Keys;

    /// <summary>
    /// The row a model's shiny is told by, or null: its own; a female look's male's; and last its species', but for a form
    /// of Carpathia, which is another creature in other colours.
    /// </summary>
    public static string? RowOf(string look, string species)
    {
        if (Rows.TryGetValue(look, out var row)) return row;
        string model = look.EndsWith("+f", StringComparison.Ordinal) ? look[..^2] : look;
        if (Rows.TryGetValue(model, out row)) return row;
        if (model.EndsWith("-Carpathia", StringComparison.Ordinal)) return null;
        return Rows.TryGetValue(species, out row) ? row : null;
    }

    /// <summary>A row read into its pairs.</summary>
    public static ShinyPair[] Parse(string row)
    {
        var words = row.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        var pairs = new ShinyPair[words.Length];
        for (int i = 0; i < words.Length; i++)
        {
            var from = Hex(words[i], 0);
            pairs[i] = new ShinyPair(from, words[i].Length > 6 ? Hex(words[i], 7) : from);
        }
        return pairs;
    }

    private static Color Hex(string word, int at)
    {
        int n = int.Parse(word.AsSpan(at, 6), NumberStyles.HexNumber, CultureInfo.InvariantCulture);
        return new Color((n >> 16) & 255, (n >> 8) & 255, n & 255, 255);
    }
}
