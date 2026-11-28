using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// The film desk, the films of the Vs. Recorder's list and a film as it plays (plan 43 · LF10; style guide, "Menu
/// screens", "The film desk" and "A film watched"). Every piece is ours.
/// </summary>
internal static partial class ModernUi
{
    /// <summary>The room under the desk's rows for what it says after a press.</summary>
    public const float FilmNoticeRoom = 76;

    /// <summary>The film card's night and its gold.</summary>
    private static readonly Color FilmNight = new(20, 15, 28, 255), FilmGold = new(236, 192, 92, 255), FilmCream = new(244, 232, 206, 255);

    /// <summary>The room the Vs. Recorder's tab strip takes above its panels.</summary>
    public const float FilmTabsRoom = 100;

    /// <summary>The Vs. Recorder's FILMS tab: the films by their titles, and the one under the cursor told on the right.</summary>
    private static void DrawFilmList(int sw, ReplayListScreen screen, float top)
    {
        float height = ContentBottom - ContentTop - FilmTabsRoom;
        var list = new Rectangle(Margin, top, 1040, height);
        Panel(list, 40);
        int visible = ReplayListScreen.RowsUnderTabs;
        bool scrolls = screen.Films.Count > visible;
        for (int row = 0; row < visible && screen.FirstFilm + row < screen.Films.Count; row++)
        {
            int index = screen.FirstFilm + row;
            var entry = screen.Films[index];
            bool selected = index == screen.FilmCursor;
            var r = RowRect(list, row, scrolls: scrolls);
            if (entry.Playable)
            {
                var ink = ListRow(r, selected, Fitted(entry.Film!.Title, r.Width - 104 - 260, 34));
                if (ReplayLead(entry.Film.Battle) is { } lead) RowIcon(r, PixelArtGenerator.GetPokemonIcon(lead), 1, selected, hop: Hop(selected));
                if (entry.Film.Made is { } day) RowValue(r, Words.ShortDate(day), ink, 26);
            }
            else
            {
                var ink = ListRow(r, selected, Fitted(entry.FileName, r.Width - 104 - 260, 34), enabled: false);
                UiShapes.Circle(new Vector2(r.X + 52, r.Y + r.Height / 2f), 34, selected ? Color.White : Disc);
                RowValue(r, Text.Of("replays.unreadable"), selected ? ink : Red, 26);
            }
        }
        ScrollBar(list, screen.FirstFilm, visible, screen.Films.Count);

        var detail = new Rectangle(list.X + list.Width + Gutter, top, sw - Margin * 2 - list.Width - Gutter, height);
        Panel(detail, 40);
        if (screen.SelectedFilm is not { } shown) return;
        float x = detail.X + 44, wide = detail.Width - 88, y = detail.Y + 48;
        if (shown.Film is not { } film)
        {
            UiFonts.Draw(Fitted(shown.FileName, wide, 36), x, y, 36, Ink, UiWeight.Black);
            DrawWrapped(shown.Notice, x, y + 90, wide, 30, Ink, 42);
            return;
        }
        UiFonts.Draw(Fitted(film.Title, wide, 44), x, y, 44, Ink, UiWeight.Black);
        UiFonts.Draw(Fitted(film.Battle.Foe, wide, 28), x, y + 60, 28, Muted, UiWeight.ExtraBold);
        Tag(x, y + 112, film.Cuts.Count == 1 ? Text.Of("filmDesk.oneCut") : Text.Of("filmDesk.cutCount", ("n", film.Cuts.Count)), Blue, 44);
        UiShapes.Fill(new Rectangle(x, y + 190, wide, 3), 1.5f, Rule);
        Label(Text.Of("filmDesk.row.song"), x, y + 220);
        UiFonts.Draw(Fitted(SongName(film.Song), wide, 30), x, y + 252, 30, Ink, UiWeight.ExtraBold);
        Label(Text.Of("replays.theirs"), x, y + 330);
        ReplayTeam(film.Battle.Trainers.Count > 0 ? film.Battle.Trainers.SelectMany(t => t.Party) : film.Battle.Wild, x, y + 362, wide);
        Label(Text.Of("replays.yours"), x, y + 550);
        ReplayTeam(film.Battle.Player, x, y + 582, wide);
    }

    /// <summary>The desk's list once it has slid in.</summary>
    public static Rectangle FilmDeskList() => new(Margin, ContentTop, 1040, ContentBottom - ContentTop);

    public static void DrawFilmDesk(int sw, int sh, FilmDeskScreen screen)
    {
        Backdrop(sw, sh);
        if (screen.Phase == FilmDeskPhase.Title && screen.Entry is { } entry)
        {
            var lead = screen.Chosen?.File is { } cut && ReplayLead(cut) is { } name ? PixelArtGenerator.GetPokemonSprite(name, isBack: false) : (Texture2D?)null;
            DrawNameEntry(sw, sh, entry, lead, PlayerIdentity.Look, 1f, Text.Of("filmDesk.titleOfFilm"),
                Text.Of("filmDesk.untitled"), Text.Of("filmDesk.titleBlurb", ("most", Film.TitleLength)), spriteScale: 3);
            return;
        }

        ScreenTitle(Text.Of("filmDesk.heading"));
        if (screen.Phase == FilmDeskPhase.Choose)
            Hints(sw - Margin, 44, Hint("shared.keys.upDown", "shared.hints.choose"), Hint("shared.keys.z", "filmDesk.hint.cut"), Hint("shared.keys.esc", "shared.hints.back"));
        else
            Hints(sw - Margin, 44, Hint("shared.keys.z", "filmDesk.hint.choose"), Hint("shared.keys.leftRight", "filmDesk.hint.change"), Hint("shared.keys.esc", "shared.hints.back"));

        float rise = (1f - UiMotion.EaseOut(screen.Appear)) * 60f;
        var list = FilmDeskList();
        list.Y += rise;
        if (screen.Phase == FilmDeskPhase.Choose && screen.Recordings.Count == 0)
        {
            var whole = new Rectangle(Margin, ContentTop + rise, sw - Margin * 2, ContentBottom - ContentTop);
            Panel(whole, 40);
            EmptyNote(whole, Text.Of("filmDesk.empty"));
            return;
        }
        Panel(list, 40);
        int visible = FilmDeskScreen.VisibleRows, count = screen.RowCount;
        bool scrolls = count > visible;
        for (int row = 0; row < visible && screen.First + row < count; row++)
        {
            int index = screen.First + row;
            var r = RowRect(list, row, scrolls: scrolls);
            bool selected = index == screen.Cursor;
            if (screen.Phase == FilmDeskPhase.Choose) FilmRecordingRow(r, selected, screen.Recordings[index]);
            else FilmCuttingRow(r, selected, screen, index);
        }
        ScrollBar(list, screen.First, visible, count);
        if (screen.Notice.Length > 0)
            Middle(screen.Notice, list.X + list.Width / 2f, list.Y + list.Height - FilmNoticeRoom / 2f - 4, 30, Ink, UiWeight.ExtraBold);

        var detail = new Rectangle(list.X + list.Width + Gutter, ContentTop + rise, sw - Margin * 2 - list.Width - Gutter, ContentBottom - ContentTop);
        Panel(detail, 40);
        float x = detail.X + 44, wide = detail.Width - 88, y = detail.Y + 48;
        if (screen.Phase == FilmDeskPhase.Choose)
        {
            if (screen.Cursor >= screen.Recordings.Count || screen.Recordings[screen.Cursor].File is not { } file) return;
            UiFonts.Draw(Fitted(file.Foe, wide, 44), x, y, 44, Ink, UiWeight.Black);
            if (file.Day is { } day) UiFonts.Draw(Words.Date(day), x, y + 60, 28, Muted, UiWeight.ExtraBold);
            UiShapes.Fill(new Rectangle(x, y + 120, wide, 3), 1.5f, Rule);
            Label(Text.Of("replays.theirs"), x, y + 150);
            ReplayTeam(file.Trainers.Count > 0 ? file.Trainers.SelectMany(t => t.Party) : file.Wild, x, y + 182, wide);
            Label(Text.Of("replays.yours"), x, y + 370);
            ReplayTeam(file.Player, x, y + 402, wide);
            return;
        }

        // ---- The film as it stands
        UiFonts.Draw(Fitted(screen.Title.Length > 0 ? screen.Title : Text.Of("filmDesk.untitled"), wide, 44), x, y, 44, Ink, UiWeight.Black);
        UiFonts.Draw(Fitted(screen.Chosen?.File?.Foe ?? "", wide, 28), x, y + 60, 28, Muted, UiWeight.ExtraBold);
        Tag(x, y + 112, Text.Of("filmDesk.cuts", ("n", screen.CutCount), ("most", Film.MaxCuts)), Blue, 44);
        UiShapes.Fill(new Rectangle(x, y + 190, wide, 3), 1.5f, Rule);
        float line = y + 220;
        int number = 1;
        foreach (var offered in screen.Offered.Where(t => screen.IsCut(t.Turn)))
        {
            UiFonts.Draw(Text.Of("filmDesk.cutLine", ("n", number++), ("turn", offered.Turn + 1)), x, line, 30, Ink, UiWeight.Black);
            string caption = screen.CaptionOf(offered.Turn) is { } words ? PhraseGroups.Shown(words) : Text.Of("filmDesk.noCaption");
            UiFonts.Draw(Fitted(caption, wide, 26), x, line + 36, 26, Muted, UiWeight.ExtraBold);
            line += 76;
        }
        if (screen.TurnAt(screen.Cursor) is { } under)
        {
            float foot = detail.Y + detail.Height - 150;
            UiShapes.Fill(new Rectangle(x, foot, wide, 3), 1.5f, Rule);
            DrawWrapped(MomentsText(under.Moments), x, foot + 30, wide, 28, Ink, 40);
        }
    }

    private static void FilmRecordingRow(Rectangle r, bool selected, ReplayEntry entry)
    {
        var file = entry.File!;
        var ink = ListRow(r, selected, Fitted(file.Foe, r.Width - 104 - 260, 34));
        if (ReplayLead(file) is { } lead) RowIcon(r, PixelArtGenerator.GetPokemonIcon(lead), 1, selected, hop: Hop(selected));
        if (file.Day is { } day) RowValue(r, Words.ShortDate(day), ink, 26);
    }

    private static void FilmCuttingRow(Rectangle r, bool selected, FilmDeskScreen screen, int index)
    {
        switch (screen.KindOf(index))
        {
            case FilmRow.Title:
            {
                var ink = ListRow(r, selected, Text.Of("filmDesk.row.title"), nameX: 44);
                RowValue(r, Fitted(screen.Title.Length > 0 ? screen.Title : Text.Of("filmDesk.untitled"), 520, 28), ink, 28);
                break;
            }
            case FilmRow.Song:
            {
                var ink = ListRow(r, selected, Text.Of("filmDesk.row.song"), nameX: 44);
                RowValue(r, Fitted(SongName(screen.Song), 520, 28), ink, 28);
                break;
            }
            case FilmRow.Turn:
            {
                var turn = screen.TurnAt(index)!;
                var ink = ListRow(r, selected, Text.Of("filmDesk.row.turn", ("turn", turn.Turn + 1)), nameX: 44);
                bool cut = screen.IsCut(turn.Turn);
                string held = Fitted(MomentsText(turn.Moments), r.Width - 360 - (cut ? 130 : 0), 24);
                UiFonts.DrawCentered(held, r.X + 290, r.Y + r.Height / 2f, 24, selected ? ink : Muted, UiWeight.ExtraBold);
                if (cut) Tag(r.X + r.Width - 128, r.Y + (r.Height - 40) / 2f, Text.Of("filmDesk.cutTag"), selected ? Gold : Green, 40);
                break;
            }
            case FilmRow.Preview:
                ListRow(r, selected, Text.Of("filmDesk.row.preview"), screen.CutCount > 0, nameX: 44);
                break;
            default:
                ListRow(r, selected, Text.Of("filmDesk.row.keep"), screen.CutCount > 0, nameX: 44);
                break;
        }
    }

    /// <summary>A film's song by its title, or the battle's own music.</summary>
    public static string SongName(string? id) =>
        id == null ? Text.Of("filmDesk.ownMusic") : MusicLibrary.Get(id) is { Title.Length: > 0 } song ? song.Title : id;

    /// <summary>What a turn holds, as the desk says it.</summary>
    public static string MomentsText(FilmMoments moments) => string.Join(", ", Enum.GetValues<FilmMoments>()
        .Where(m => m != FilmMoments.None && moments.HasFlag(m)).Select(MomentWord));

    private static string MomentWord(FilmMoments moment) => moment switch
    {
        FilmMoments.KnockOut => Text.Of("filmDesk.moment.knockOut"),
        FilmMoments.CriticalHit => Text.Of("filmDesk.moment.criticalHit"),
        FilmMoments.SuperEffective => Text.Of("filmDesk.moment.superEffective"),
        FilmMoments.Power => Text.Of("filmDesk.moment.power"),
        FilmMoments.LastPokemon => Text.Of("filmDesk.moment.lastPokemon"),
        FilmMoments.Catch => Text.Of("filmDesk.moment.catch"),
        _ => Text.Of("filmDesk.moment.finish")
    };

    /// <summary>
    /// A film's card, over the whole picture: night between two gold rules, with the film's title over whom the battle
    /// was against, or "The End" once the battle has run to its end.
    /// </summary>
    public static void FilmCard(int sw, int sh, FilmReel reel)
    {
        Raylib.DrawRectangle(0, 0, sw, sh, FilmNight);
        UiShapes.Fill(new Rectangle(sw / 2f - 560, 260, 1120, 6), 3, FilmGold);
        UiShapes.Fill(new Rectangle(sw / 2f - 560, sh - 266, 1120, 6), 3, FilmGold);
        float middle = sw / 2f;
        bool end = reel.Phase is FilmPhase.End or FilmPhase.Done;
        bool between = reel.Phase == FilmPhase.Between;
        string heading = end ? Text.Of("filmDesk.card.end") : reel.Film.Title;
        Middle(Fitted(heading, 1100, 84), middle, sh / 2f - 40, 84, FilmCream, UiWeight.Black);
        string under = end ? reel.Film.Title
            : between ? Text.Of("filmDesk.card.later")
            : Text.Of("filmDesk.card.against", ("player", reel.Film.Battle.PlayerName), ("foe", reel.Film.Battle.Foe));
        Middle(Fitted(under, 1100, 36), middle, sh / 2f + 70, 36, FilmGold, UiWeight.ExtraBold);
        Hints(sw - Margin, 44, Hint("shared.keys.enter", "shared.hints.leave"));
    }

    /// <summary>Over a cut: its caption on a dark band under the top of the picture, and the film's tag at the top right.</summary>
    public static void FilmOverlay(int sw, int sh, FilmReel reel, bool fast)
    {
        if (reel.Caption is { Length: > 0 } caption)
        {
            // At the very top, where it hides neither Pokémon, and no wider than the room between the HP box and the tag
            float size = MathF.Min(44f, 44f * 520f / MathF.Max(1f, UiFonts.Measure(caption, 44, UiWeight.Black)));
            float wide = UiFonts.Measure(caption, size, UiWeight.Black) + 80;
            var band = new Rectangle(sw / 2f - wide / 2f, 16, wide, 72);
            UiShapes.Fill(band, band.Height / 2f, FilmNight with { A = 215 });
            Middle(caption, sw / 2f, band.Y + band.Height / 2f, size, FilmCream, UiWeight.Black);
        }
        const float pill = 44;
        float right = sw - 56, top = 52;
        string title = Fitted(reel.Film.Title, 520, 28);
        string banner = Text.Of("filmDesk.banner"), faster = Text.Of("replays.fast");
        float bannerW = UiFonts.Measure(banner, pill * 0.58f, UiWeight.Black) + pill * 0.9f;
        float fastW = fast ? UiFonts.Measure(faster, pill * 0.58f, UiWeight.Black) + pill * 0.9f + 12 : 0f;
        float titleW = UiFonts.Measure(title, 28, UiWeight.Bold);
        float width = bannerW + 16 + titleW + 28 + fastW;
        var plate = new Rectangle(right - width - 12, top - 8, width + 24, pill + 16);
        UiShapes.Fill(plate, plate.Height / 2f, new Color(12, 20, 40, 170));
        float x = plate.X + 12;
        x += Tag(x, top, banner, FilmGold, pill) + 16;
        UiFonts.DrawCentered(title, x, top + pill / 2f, 28, Color.White, UiWeight.Bold);
        x += titleW + 28;
        if (fast) Tag(x, top, faster, Gold, pill);
        Hints(right, top + pill + 28, Hint("shared.keys.enter", "shared.hints.leave"), Hint("shared.keys.shift", "replays.hintFast"));
    }
}
