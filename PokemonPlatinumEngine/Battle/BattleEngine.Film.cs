using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle;

/// <summary>
/// A film watched (plan 43 · LF10): a recorded battle played as the watch mode plays one
/// (<c>BattleEngine.Watching.cs</c>), with a <see cref="FilmReel"/> that says which of its turns are shown. A cut plays
/// at the watch mode's pace; the rest is stepped through many times as fast behind a card, with nothing heard (as a
/// suspended battle catches up, <c>BattleEngine.CatchUp.cs</c>). The whole record is played: a film ends where its
/// recording ends. Nothing of the rules is touched.
/// </summary>
public partial class BattleEngine
{
    /// <summary>How many steps of the unseen battle a frame takes, and how long each is.</summary>
    private const int UnseenSteps = 24;
    private const float UnseenStep = 0.5f;

    /// <summary>The reel of a film watched; null for every other battle.</summary>
    public FilmReel? Reel { get; private set; }

    /// <summary>The record's next answer is held back at the edge of a cut.</summary>
    private bool answerHeld;

    /// <summary>The battle's own changes of music stand aside for a film's song.</summary>
    private bool SongIsTheFilms => Reel?.Film.Song != null;

    /// <summary>A film to watch: its recording as <see cref="ForReplay"/> makes it, with the film's reel on it.</summary>
    public static BattleEngine ForFilm(Film film, bool scene = true, bool trainerLines = true, string? playerLook = null)
    {
        // What the battle says as it is made is behind the title card, and unheard
        bool wasHushed = AudioManager.Hushed;
        AudioManager.Hushed = true;
        try
        {
            var battle = ForReplay(film.Battle, scene, trainerLines, playerLook);
            battle.Reel = new FilmReel(film);
            return battle;
        }
        finally
        {
            AudioManager.Hushed = wasHushed;
        }
    }

    /// <summary>A frame of a film: Run held plays a cut three times as fast, as a replay.</summary>
    private void WatchFilm(float dt, bool fast)
    {
        var reel = Reel!;
        if (reel.Advance(dt))
        {
            // A cut begins on a battle at rest: whatever was in the air behind the card has landed, unheard
            bool hushed = AudioManager.Hushed;
            AudioManager.Hushed = true;
            FlushPendingEffects();
            Anim.Update(10f, (side, slot) => SlotsOf(side).ElementAtOrDefault(slot)?.Pokemon);
            AudioManager.Hushed = hushed;
        }
        if (IsBattleOver)
        {
            reel.Finish();
            return;
        }
        if (!reel.CardUp)
        {
            StepTheFilm(fast ? dt * WatchFastForward : dt);
            return;
        }
        bool wasHushed = AudioManager.Hushed;
        AudioManager.Hushed = true;
        try
        {
            for (int i = 0; i < UnseenSteps && reel.CardUp && !reel.Reached && !WatchBroke && !IsBattleOver; i++)
                StepTheFilm(UnseenStep);
        }
        finally
        {
            AudioManager.Hushed = wasHushed;
        }
    }

    private void StepTheFilm(float step)
    {
        if (!answerHeld)
        {
            WatchStep(step);
            return;
        }
        answerHeld = false;
        FeedTheRecord();
        if (!answerHeld) Pump();
    }
}
