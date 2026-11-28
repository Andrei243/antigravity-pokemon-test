using System.Collections.Generic;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle;

/// <summary>
/// Where a film is as it plays: its title card up while the battle runs unseen to the first cut, a cut shown, the card
/// between two cuts (or after the last, while the rest of the battle runs unseen to its end), the end card, and done.
/// </summary>
public enum FilmPhase { Title, Cut, Between, End, Done }

/// <summary>
/// A film's reel (plan 43 · LF10; style guide, "Menu screens", "A film watched"): which turns of a recording watched are
/// shown. The battle asks it before each answer of the record is handed to the rules (<see cref="MayFeed"/>), with the
/// turn the rules count then, which is the turn <see cref="Highlights"/> gave a cut: a cut's turns play at the watch
/// mode's pace under its caption, everything else is stepped through behind a card. A function of the answers and of
/// the card's own clock; no drawing and no input.
/// </summary>
public sealed class FilmReel
{
    /// <summary>The least the title card, a card between two cuts and the end card stand.</summary>
    public const float TitleHold = 2.5f, BetweenHold = 1.2f, EndHold = 2.5f;

    private readonly List<int> shown = new();
    private float cardAge;

    public FilmReel(Film film) => Film = film;

    public Film Film { get; }

    public FilmPhase Phase { get; private set; } = FilmPhase.Title;

    /// <summary>The cut shown, or waited for behind the card; -1 before the first is reached.</summary>
    public int Cut { get; private set; } = -1;

    /// <summary>The battle has come to the next cut, and waits for the card to have stood its time.</summary>
    public bool Reached { get; private set; }

    /// <summary>A card covers the battle.</summary>
    public bool CardUp => Phase != FilmPhase.Cut;

    /// <summary>The film is over: the battle has run to its end and the end card has stood.</summary>
    public bool Done => Phase == FilmPhase.Done;

    /// <summary>How long the card up now has stood.</summary>
    public float CardAge => cardAge;

    /// <summary>The cuts shown so far, by their turns, in the order they came.</summary>
    public IReadOnlyList<int> Shown => shown;

    /// <summary>The caption of the cut shown, in the words of the language of the moment; empty behind a card or with none.</summary>
    public string Caption => Phase == FilmPhase.Cut && Cut >= 0 && Film.Cuts[Cut].Caption is { } words ? Data.PhraseGroups.Shown(words) : "";

    /// <summary>
    /// Whether the record's next answer, whose work belongs to <paramref name="turn"/>, may be handed over now. No at
    /// the edge of a cut: going in, until the card has stood its time; coming out, until the card is up.
    /// </summary>
    public bool MayFeed(int turn)
    {
        int cut = Film.Cuts.FindIndex(c => c.Turn == turn);
        if (cut >= 0)
        {
            if (Phase == FilmPhase.Cut)
            {
                // The next turn is a cut too: it follows with no card between
                if (cut != Cut) Show(cut);
                return true;
            }
            Cut = cut;
            Reached = true;
            return false;
        }
        if (Phase != FilmPhase.Cut) return true;
        Phase = FilmPhase.Between;
        cardAge = 0f;
        return false;
    }

    /// <summary>Time passing over a card. True the moment a cut that was reached begins.</summary>
    public bool Advance(float dt)
    {
        if (!CardUp) return false;
        cardAge += dt;
        if (Phase == FilmPhase.End && cardAge >= EndHold) Phase = FilmPhase.Done;
        float hold = Phase == FilmPhase.Title ? TitleHold : BetweenHold;
        if (!Reached || cardAge < hold) return false;
        Reached = false;
        Phase = FilmPhase.Cut;
        Show(Cut);
        return true;
    }

    private void Show(int cut)
    {
        Cut = cut;
        shown.Add(Film.Cuts[cut].Turn);
    }

    /// <summary>The battle has been shown, or run unseen, to its end: the end card comes up.</summary>
    public void Finish()
    {
        if (Phase is FilmPhase.End or FilmPhase.Done) return;
        Phase = FilmPhase.End;
        Reached = false;
        cardAge = 0f;
    }
}
