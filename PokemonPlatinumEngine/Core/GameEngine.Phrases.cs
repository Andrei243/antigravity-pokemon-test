using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Phrases (plan 08 · P9): a script's <c>phrase</c> opens the picker over the field on the words this player has (the
/// Pokémon seen, the team's moves, the types and our own lists), and what is chosen is kept in the story under the
/// script's name (<see cref="Story.StoryState.Phrases"/>), where Jubilife TV reads the interview back.
/// </summary>
public partial class GameEngine
{
    /// <summary>The words a phrase can be made of now: the Pokémon seen in National Pokédex order and the moves the team knows.</summary>
    internal PhraseGroups PhraseGroupsNow()
    {
        var seen = flow.Pokedex.SeenSpecies.OrderBy(n => n)
            .Select(n => PokemonDatabase.GetByDex(n)?.Name)
            .Where(name => name != null)
            .Select(name => name!);
        var moves = flow.Party.Members.Where(p => !p.IsEgg)
            .SelectMany(p => p.Moves)
            .Select(m => m.Data.Name);
        // The Roadside Sayings the travelling word-collector has taught (plan 43 · LF9)
        return new PhraseGroups(seen, moves, Models.TravellingFolk.Taught(flow.Story.Var(Models.TravellingFolk.TaughtVar)));
    }

    /// <summary>The picker, open on the phrase kept under <paramref name="name"/>; the script waits on it.</summary>
    internal void OpenPhrases(string name)
    {
        flow.PhraseScreen.Open(name, PhraseGroupsNow(), flow.Story.PhraseOf(name));
        flow.State = GameState.Phrases;
    }

    /// <summary>The picker closed: a phrase given is kept and the script hears 1, one backed out of leaves the phrase as it was and the script hears 0.</summary>
    private void ClosePhrases()
    {
        // The card designer's greeting (plan 43 · LF1): kept, and back to the designer, with no script to answer
        if (flow.PhrasesReturn == GameState.CardDesign)
        {
            flow.PhrasesReturn = GameState.Overworld;
            CloseGreetingPicker();
            return;
        }
        // A film's caption (plan 43 · LF10): kept in the film alone, never the story, whose last phrase the folk chat with
        if (flow.PhrasesReturn == GameState.FilmDesk)
        {
            flow.PhrasesReturn = GameState.Overworld;
            CloseCaptionPicker();
            return;
        }
        if (flow.PhraseScreen.Outcome is IReadOnlyList<string> phrase && PhraseGroups.IsWhole(phrase))
        {
            flow.Story.SetPhrase(flow.PhraseScreen.Name, phrase);
            flow.ScriptAnswer = 1;
        }
        else flow.ScriptAnswer = 0;
        flow.State = GameState.Overworld;
    }
}
