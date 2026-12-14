using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Core;

// The Tales in the game (plan 46 · CP11): which tales the player has learned is the story's own flags
// (TaleTable.FlagOf, FLAG_TALE_<ID>: no save field, no version), handed to a battle as BattleSetup.Tales and told only
// with the Book of Tales in the bag; the Book's screen (UI/BookOfTalesScreen) lists them, opened by USE on the Book.
// A script learns one with `tale learn "<id>"` (plan 46 · CP12, Story/ScriptRunner.Tales.cs), which sets that flag.
public partial class GameEngine
{
    /// <summary>The Book of Tales' field use, by name (<c>items.json</c>'s <c>fieldUse</c>).</summary>
    internal const string BookOfTalesUse = "BookOfTales";

    /// <summary>The player has the Book of Tales in the bag.</summary>
    internal bool HasBookOfTales => ItemDatabase.Get(Battle.Sim.BattleCore.BookOfTalesItem) is { } book && flow.Bag.GetQuantity(book) > 0;

    /// <summary>The tales the player has learned, in the table's order: those whose flag is set.</summary>
    internal IReadOnlyList<string> TalesLearned() =>
        TaleTable.Default.All.Where(t => flow.Story.Has(TaleTable.FlagOf(t.Id))).Select(t => t.Id).ToList();

    /// <summary>Opens the Book of Tales over the field.</summary>
    private void OpenBookOfTales()
    {
        flow.State = GameState.BookOfTales;
        flow.BookOfTalesScreen.Open(TalesLearned(), TaleWakers());
    }

    /// <summary>
    /// Who wakes to each tale (plan 46 · CP12): the species each binds, by the name the Pokédex shows once seen and null
    /// before, so the Book tells no more than the Pokédex does.
    /// </summary>
    internal IReadOnlyDictionary<string, IReadOnlyList<string?>> TaleWakers()
    {
        var wakers = new Dictionary<string, IReadOnlyList<string?>>();
        foreach (var tale in TaleTable.Default.All)
        {
            var who = tale.Forms.Select(f => PokemonDatabase.Get(f.Species))
                .Where(s => s != null)
                .Select(s => flow.Pokedex.IsSeen(s!.DexNumber) ? s.DisplayName : null)
                .ToList();
            if (who.Count > 0) wakers[tale.Id] = who;
        }
        return wakers;
    }

    private void UpdateBookOfTales(float dt)
    {
        flow.BookOfTalesScreen.Update(dt);
        if (!flow.BookOfTalesScreen.IsActive) flow.State = GameState.Overworld;
    }

    /// <summary>A professor's notes over the field, a script's <c>notes</c> waiting on them (plan 46 · CP27, the chapters' A-1).</summary>
    internal void OpenNotes(string who)
    {
        flow.NotesScreen.Open(who);
        flow.ScriptAnswer = 0;
        flow.State = GameState.Notes;
    }

    private void UpdateNotes(float dt)
    {
        flow.NotesScreen.Update(dt);
        if (flow.NotesScreen.IsActive) return;
        // What the script hears: whether the last page was turned to
        flow.ScriptAnswer = flow.NotesScreen.ReachedTheLast ? 1 : 0;
        flow.State = GameState.Overworld;
    }
}
