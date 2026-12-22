using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The professors' unfinished notes on their tables (plan 46 · CP27, the chapters' A-1), GPU-free: whose notes there are
/// and how many pages each has, the words being <c>ui.json</c>'s (<c>notes.title.&lt;who&gt;</c>, <c>notes.page.&lt;who&gt;&lt;n&gt;</c>
/// from 1). The last page of each is what that professor wrote about the other. Read through <see cref="UI.NotesScreen"/>,
/// opened by a script's <c>notes "doina"</c>; nothing of it is saved but what the script makes of its <c>RESULT</c>.
/// </summary>
public static class ProfessorsNotes
{
    private static readonly Dictionary<string, int> Pages = new(StringComparer.Ordinal)
    {
        ["doina"] = 5,
        ["ilie"] = 5,
    };

    /// <summary>Whose notes there are, in a fixed order.</summary>
    public static IReadOnlyList<string> Who => Pages.Keys.OrderBy(k => k, StringComparer.Ordinal).ToList();

    public static bool Has(string who) => Pages.ContainsKey(who);

    /// <summary>How many pages someone's notes have (none for no one's).</summary>
    public static int PageCount(string who) => Pages.TryGetValue(who, out int n) ? n : 0;

    /// <summary>The heading of someone's notes, in the language in force.</summary>
    public static string TitleOf(string who) => Text.Of($"notes.title.{who}");

    /// <summary>A page of someone's notes, from 0, in the language in force.</summary>
    public static string PageOf(string who, int page)
    {
        string key = who + (page + 1);
        return Text.Of($"notes.page.{key}");
    }
}
