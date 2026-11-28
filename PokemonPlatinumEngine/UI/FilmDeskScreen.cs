using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>Where the film desk is: choosing a recording, cutting it, or writing the film's title on the keyboard.</summary>
public enum FilmDeskPhase { Choose, Cut, Title }

/// <summary>What the desk asks of the game: a caption chosen on the phrase picker, the film shown, or the film kept.</summary>
public enum FilmDeskRequest { None, Caption, Preview, Keep }

/// <summary>What a row of the cutting page is.</summary>
public enum FilmRow { Title, Song, Turn, Preview, Keep }

/// <summary>
/// The film desk (plan 43 · LF10; style guide, "Menu screens", "The film desk"): a recording of the Vs. Recorder's is
/// chosen; its turns with a moment in them (<see cref="Highlights"/>) are offered, up to <see cref="Film.MaxCuts"/> of
/// them taken as cuts, each with a caption of two words; the film is given a title and one of the songs heard, shown,
/// and kept. The logic takes no input (<see cref="Move"/>, <see cref="Change"/>, <see cref="Confirm"/>,
/// <see cref="Cancel"/>, <see cref="ToDone"/>); what only the game can do is asked for (<see cref="TakeRequest"/>).
/// </summary>
public sealed class FilmDeskScreen : IPointable
{
    private const float AppearTime = 0.3f;

    /// <summary>What is being cut of one recording, kept while the desk is open, so going back loses nothing.</summary>
    private sealed class Draft
    {
        public string Title = "";
        public int Song = -1;
        public readonly SortedDictionary<int, List<string>?> Cuts = new();
    }

    private readonly Dictionary<string, Draft> drafts = new();
    private IReadOnlyList<Highlight> highlights = Array.Empty<Highlight>();
    private Draft draft = new();
    private FilmDeskRequest request;
    private DateTime today;
    private float age;
    private int captionTurn = -1;

    public bool IsActive { get; private set; }

    public FilmDeskPhase Phase { get; private set; }

    /// <summary>The recordings that can be cut: those that play, but for the film studio's takes.</summary>
    public IReadOnlyList<ReplayEntry> Recordings { get; private set; } = Array.Empty<ReplayEntry>();

    /// <summary>The songs a film may have, by their ids: every song heard that is no jingle.</summary>
    public IReadOnlyList<string> Songs { get; private set; } = Array.Empty<string>();

    /// <summary>The recording chosen, and the row under the cursor in the list shown.</summary>
    public ReplayEntry? Chosen { get; private set; }
    public int Cursor { get; private set; }
    public int First { get; private set; }

    /// <summary>The recording's turns that hold a moment.</summary>
    public IReadOnlyList<Highlight> Offered => highlights;

    /// <summary>The keyboard, while the title is written.</summary>
    public NameEntry? Entry { get; private set; }

    /// <summary>What the desk says under its list after a press: a refusal, or that a film was kept. Empty for nothing.</summary>
    public string Notice { get; private set; } = "";

    /// <summary>The films kept since the desk was opened: what the script hears.</summary>
    public int Kept { get; private set; }

    public float Appear => Math.Clamp(age / AppearTime, 0f, 1f);

    public string Title => draft.Title;

    /// <summary>The song chosen, by its id; null for the battle's own music.</summary>
    public string? Song => draft.Song >= 0 && draft.Song < Songs.Count ? Songs[draft.Song] : null;

    public int CutCount => draft.Cuts.Count;

    public bool IsCut(int turn) => draft.Cuts.ContainsKey(turn);

    public IReadOnlyList<string>? CaptionOf(int turn) => draft.Cuts.GetValueOrDefault(turn);

    /// <summary>The turn whose caption was asked for.</summary>
    public int CaptionTurn => captionTurn;

    /// <summary>How many rows the list shows: as many as its panel holds.</summary>
    public static int VisibleRows => ModernUi.RowsIn(ModernUi.ContentBottom - ModernUi.ContentTop - ModernUi.FilmNoticeRoom);

    /// <summary>The rows of the list shown now.</summary>
    public int RowCount => Phase == FilmDeskPhase.Choose ? Recordings.Count : highlights.Count + 4;

    /// <summary>What a row of the cutting page is: the title, the song, a turn offered, PREVIEW or KEEP.</summary>
    public FilmRow KindOf(int row) => row switch
    {
        0 => FilmRow.Title,
        1 => FilmRow.Song,
        _ when row < highlights.Count + 2 => FilmRow.Turn,
        _ when row == highlights.Count + 2 => FilmRow.Preview,
        _ => FilmRow.Keep
    };

    /// <summary>The turn offered on a row of the cutting page.</summary>
    public Highlight? TurnAt(int row) => Phase != FilmDeskPhase.Choose && KindOf(row) == FilmRow.Turn ? highlights[row - 2] : null;

    /// <summary>Whether a song is one a film may have: heard in the game, and no jingle.</summary>
    public static bool MayScore(string songId) => !songId.Contains("fanfare", StringComparison.Ordinal);

    public void Open(IEnumerable<ReplayEntry> recordings, IEnumerable<string> heard, DateTime day)
    {
        Recordings = recordings.Where(r => r.Playable && r.File!.StudioFilm == null).ToList();
        Songs = heard.Where(MayScore).OrderBy(s => s, StringComparer.Ordinal).ToList();
        today = day;
        drafts.Clear();
        draft = new Draft();
        highlights = Array.Empty<Highlight>();
        Chosen = null;
        Entry = null;
        Phase = FilmDeskPhase.Choose;
        Cursor = 0;
        First = 0;
        Kept = 0;
        Notice = "";
        request = FilmDeskRequest.None;
        captionTurn = -1;
        age = 0f;
        IsActive = true;
        AudioManager.PlaySound("menu_open");
    }

    /// <summary>Back to the desk after a film shown or a caption chosen, as it was left.</summary>
    public void Resume()
    {
        IsActive = true;
        age = AppearTime;
    }

    /// <summary>The cursor up (-1) or down (+1), wrapping round; on the keyboard, a key.</summary>
    public void Move(int dx, int dy)
    {
        if (!IsActive) return;
        if (Phase == FilmDeskPhase.Title)
        {
            Entry!.Move(dx, dy);
            AudioManager.PlaySound("cursor");
            return;
        }
        if (dy != 0) SetCursor(UiNav.Wrap(Cursor, dy, Math.Max(1, RowCount)));
    }

    private void SetCursor(int row)
    {
        if (row == Cursor || row < 0 || row >= RowCount) return;
        Cursor = row;
        First = UiNav.Window(First, Cursor, RowCount, VisibleRows);
        Notice = "";
        AudioManager.PlaySound("cursor");
    }

    /// <summary>Left and right on the cutting page: the song before or after; on a cut, right writes its caption and left takes it off.</summary>
    public void Change(int delta)
    {
        if (!IsActive || delta == 0 || Phase != FilmDeskPhase.Cut) return;
        if (KindOf(Cursor) == FilmRow.Song)
        {
            // The battle's own music stands before the first song
            draft.Song = UiNav.Wrap(draft.Song + 1, Math.Sign(delta), Songs.Count + 1) - 1;
            AudioManager.PlaySound("cursor");
        }
        else if (TurnAt(Cursor) is { } turn && IsCut(turn.Turn))
        {
            if (delta > 0)
            {
                captionTurn = turn.Turn;
                request = FilmDeskRequest.Caption;
                AudioManager.PlaySound("select");
            }
            else if (draft.Cuts[turn.Turn] != null)
            {
                draft.Cuts[turn.Turn] = null;
                AudioManager.PlaySound("cancel");
            }
        }
    }

    public void Confirm()
    {
        if (!IsActive) return;
        Notice = "";
        switch (Phase)
        {
            case FilmDeskPhase.Choose:
                ChooseRecording();
                break;
            case FilmDeskPhase.Title:
                var key = Entry!.Press();
                AudioManager.PlaySound(key == NameKey.Delete ? "cancel" : "select");
                if (Entry.Done)
                {
                    draft.Title = Entry.Result("").Trim();
                    Phase = FilmDeskPhase.Cut;
                    Entry = null;
                }
                break;
            default:
                PressRow();
                break;
        }
    }

    private void ChooseRecording()
    {
        if (Cursor < 0 || Cursor >= Recordings.Count) return;
        var entry = Recordings[Cursor];
        var offered = Highlights.Of(entry.File!);
        if (offered.Count == 0)
        {
            Notice = Text.Of("filmDesk.nothing");
            AudioManager.PlaySound("error");
            return;
        }
        highlights = offered;
        Chosen = entry;
        if (!drafts.TryGetValue(entry.Path, out var kept)) drafts[entry.Path] = kept = new Draft();
        draft = kept;
        Phase = FilmDeskPhase.Cut;
        Cursor = 0;
        First = 0;
        AudioManager.PlaySound("select");
    }

    private void PressRow()
    {
        switch (KindOf(Cursor))
        {
            case FilmRow.Title:
                Entry = new NameEntry(draft.Title, Film.TitleLength);
                Phase = FilmDeskPhase.Title;
                AudioManager.PlaySound("select");
                break;
            case FilmRow.Song:
                Change(1);
                break;
            case FilmRow.Turn:
                ToggleCut(TurnAt(Cursor)!.Turn);
                break;
            case FilmRow.Preview:
                Ask(FilmDeskRequest.Preview);
                break;
            default:
                Ask(FilmDeskRequest.Keep);
                break;
        }
    }

    private void ToggleCut(int turn)
    {
        if (draft.Cuts.Remove(turn))
        {
            AudioManager.PlaySound("cancel");
            return;
        }
        if (draft.Cuts.Count >= Film.MaxCuts)
        {
            Notice = Text.Of("filmDesk.full", ("most", Film.MaxCuts));
            AudioManager.PlaySound("error");
            return;
        }
        draft.Cuts[turn] = null;
        AudioManager.PlaySound("select");
    }

    private void Ask(FilmDeskRequest what)
    {
        if (draft.Cuts.Count == 0)
        {
            Notice = Text.Of("filmDesk.noCuts");
            AudioManager.PlaySound("error");
            return;
        }
        request = what;
        AudioManager.PlaySound("select");
    }

    public void Cancel()
    {
        if (!IsActive) return;
        Notice = "";
        AudioManager.PlaySound("cancel");
        switch (Phase)
        {
            case FilmDeskPhase.Choose:
                IsActive = false;
                break;
            case FilmDeskPhase.Title:
                // A letter deleted, and with none left the keyboard is left with the title as it was
                if (!Entry!.Backspace())
                {
                    Entry = null;
                    Phase = FilmDeskPhase.Cut;
                }
                break;
            default:
                Phase = FilmDeskPhase.Choose;
                Cursor = Math.Max(0, Recordings.ToList().FindIndex(r => r.Path == Chosen?.Path));
                First = UiNav.Window(0, Cursor, Recordings.Count, VisibleRows);
                Chosen = null;
                break;
        }
    }

    /// <summary>The Menu button: on the keyboard, the cursor to OK.</summary>
    public void ToDone()
    {
        if (!IsActive || Phase != FilmDeskPhase.Title) return;
        Entry!.ToDone();
        AudioManager.PlaySound("cursor");
    }

    /// <summary>The caption chosen on the phrase picker; null where it was left, which keeps the caption as it was.</summary>
    public void SetCaption(IReadOnlyList<string>? words)
    {
        if (words != null && draft.Cuts.ContainsKey(captionTurn)) draft.Cuts[captionTurn] = words.ToList();
        captionTurn = -1;
    }

    /// <summary>What the desk asks of the game, handed over once.</summary>
    public FilmDeskRequest TakeRequest()
    {
        var taken = request;
        request = FilmDeskRequest.None;
        return taken;
    }

    /// <summary>The film as the desk has it now; null with no recording chosen or no cut.</summary>
    public Film? Build()
    {
        if (Chosen?.File is not { } file || draft.Cuts.Count == 0) return null;
        return new Film
        {
            Title = draft.Title.Length > 0 ? draft.Title : Text.Of("filmDesk.untitled"),
            Song = Song,
            Cuts = draft.Cuts.Select(c => new FilmCut { Turn = c.Key, Caption = c.Value?.ToList() }).ToList(),
            Made = today.Date,
            Battle = file
        };
    }

    /// <summary>The game's word on a film asked to be kept: written, or not.</summary>
    public void Told(bool written)
    {
        if (written) Kept++;
        Notice = Text.Of(written ? "filmDesk.kept" : "filmDesk.notKept");
        if (!written) AudioManager.PlaySound("error");
    }

    // ------------------------------------------------------------------ the pointer

    public int? HitTest(Vector2 at)
    {
        if (!IsActive) return null;
        if (Phase == FilmDeskPhase.Title)
            return ModernUi.HitRow(ModernUi.KeyboardKeys(ModernUi.NameBoardRect(1920), Entry!), at);
        var list = ModernUi.FilmDeskList();
        bool scrolls = RowCount > VisibleRows;
        for (int row = 0; row < VisibleRows && First + row < RowCount; row++)
            if (Raylib_cs.Raylib.CheckCollisionPointRec(at, ModernUi.RowRect(list, row, scrolls: scrolls))) return First + row;
        return null;
    }

    public void PointAt(int index)
    {
        if (!IsActive) return;
        if (Phase == FilmDeskPhase.Title)
        {
            Entry!.PointAt(index / 16, index % 16);
            return;
        }
        SetCursor(index);
    }

    // ------------------------------------------------------------------ the frame

    public void Update(float dt)
    {
        if (!IsActive) return;
        age += dt;
        int dx = InputManager.Axis(GameAction.Left, GameAction.Right), dy = InputManager.Axis(GameAction.Up, GameAction.Down);
        if (Phase == FilmDeskPhase.Title && (dx != 0 || dy != 0)) Move(dx, dx != 0 ? 0 : dy);
        else if (Phase != FilmDeskPhase.Title && dy != 0) Move(0, dy);
        else if (dx != 0) Change(dx);
        else if (InputManager.IsActionPressed(GameAction.Confirm)) Confirm();
        else if (InputManager.IsActionPressed(GameAction.Cancel)) Cancel();
        else if (InputManager.IsActionPressed(GameAction.Menu)) ToDone();
    }
}
