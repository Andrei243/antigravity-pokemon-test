using System;
using System.IO;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The film desk (plan 43 · LF10; rulings, "The film desk"): a script's <c>film</c> opens it over the field and waits
/// for it. It cuts a film from a recording of the Vs. Recorder's folder; the game writes it into
/// <see cref="FilmsFolder"/>, shows it as the watch mode shows a recording (<c>GameEngine.Replays.cs</c>) and chooses
/// its captions on the phrase picker. Nothing of the game is read or changed but the songs heard and the words the
/// picker offers.
/// </summary>
public partial class GameEngine
{
    private string? filmsFolder;

    /// <summary>Where films are written: the folder beside the saves unless a tool or a test names another.</summary>
    internal string FilmsFolder
    {
        get => filmsFolder ?? SavePaths.Current.Films;
        set => filmsFolder = value;
    }

    internal void OpenFilmDesk()
    {
        flow.FilmDeskScreen.Open(ReplayListScreen.Read(ReplaysFolder), AudioManager.Heard, GameClock.Today);
        flow.ScriptAnswer = 0;
        flow.State = GameState.FilmDesk;
    }

    private void UpdateFilmDesk(float dt)
    {
        var desk = flow.FilmDeskScreen;
        desk.Update(dt);
        switch (desk.TakeRequest())
        {
            case FilmDeskRequest.Caption:
                // The phrase picker over the field, on the caption the cut has; the desk is left as it is
                flow.PhrasesReturn = GameState.FilmDesk;
                flow.PhraseScreen.Open("FILM", PhraseGroupsNow(), desk.CaptionOf(desk.CaptionTurn));
                flow.State = GameState.Phrases;
                return;
            case FilmDeskRequest.Preview:
                if (desk.Build() is { } shown) WatchFilm(shown, GameState.FilmDesk);
                return;
            case FilmDeskRequest.Keep:
                if (desk.Build() is { } kept) desk.Told(WriteFilm(kept));
                return;
        }
        if (!desk.IsActive)
        {
            // What the script hears: the films kept this visit
            flow.ScriptAnswer = desk.Kept;
            flow.State = GameState.Overworld;
        }
    }

    private void CloseCaptionPicker()
    {
        flow.FilmDeskScreen.SetCaption(flow.PhraseScreen.Outcome);
        flow.State = GameState.FilmDesk;
    }

    /// <summary>Writes a film into <see cref="FilmsFolder"/>; false (and a line in the log) where it can't.</summary>
    private bool WriteFilm(Film film)
    {
        try
        {
            Log.Info($"Film kept: {film.WriteTo(FilmsFolder)}");
            return true;
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException)
        {
            Log.Warn($"The film couldn't be kept in {FilmsFolder}: {e.Message}");
            return false;
        }
    }

    /// <summary>Over a film with a song of its own, the battle's arrangements are never taken.</summary>
    private static void QuietTheBattlesArrangements()
    {
        AudioManager.LowHp = false;
        AudioManager.Giant = false;
        AudioManager.Tale = null;
    }
}
