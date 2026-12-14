using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>The help pages' tabs, in their order.</summary>
public enum HelpPage { Types, Controls, Notes, Tips }

/// <summary>
/// The help pages under OPTIONS (plan 12 · Q10; style guide, "Menu screens"): the type chart the game is played by,
/// the controls as the bindings have them, and a few notes of our own. Its state moves through methods that take no
/// input (<see cref="Move"/>, <see cref="Cancel"/>), so tests and the harness drive it; <see cref="Update"/> maps the
/// keys onto them and <c>ModernUi.Help</c> draws it.
/// </summary>
public sealed class HelpScreen
{
    public static readonly HelpPage[] Pages = Enum.GetValues<HelpPage>();

    /// <summary>The chart's types, attacking down its side and defending across its top.</summary>
    /// <summary>The chart's types: the games' eighteen, Sound (plan 46 · CP2) left off until the grid is drawn nineteen wide.</summary>
    public static readonly PokemonType[] Types = TypeChart.GamesTypes.ToArray();

    /// <summary>The types' three-letter names over the chart's columns.</summary>
    public static string ShortName(PokemonType type) => Text.Of($"help.short.{type}");

    /// <summary>The notes page: a few short paragraphs, each a title and its lines.</summary>
    public static (string Title, string Text)[] Notes => new[]
    {
        (Text.Of("help.note.about.title"), Text.Of("help.note.about.text")),
        (Text.Of("help.note.battle.title"), Text.Of("help.note.battle.text")),
        (Text.Of("help.note.poketch.title"), Text.Of("help.note.poketch.text")),
        (Text.Of("help.note.saving.title"), Text.Of("help.note.saving.text")),
        // The ten sound moves made Sound-type, named from the data (plan 46 · CP2b; the user's answer of 2026-12-14)
        (Text.Of("help.note.sound.title"), Text.Of("help.note.sound.text", ("moves", SoundMoves()), ("ability", LocalNames.Ability("Pixilate"))))
    };

    /// <summary>The games' moves made Sound-type as a list in words: "A, B and C".</summary>
    private static string SoundMoves()
    {
        var names = MoveDatabase.SoundRetyped.Select(m => m.DisplayName).ToList();
        if (names.Count < 2) return string.Join("", names);
        return Text.Of("help.note.sound.last", ("rest", string.Join(", ", names.Take(names.Count - 1))), ("last", names[^1]));
    }

    /// <summary>The NOTES page's panel on a screen <paramref name="sw"/> layout units wide (<c>ModernUi.NotesPanel</c> draws it here).</summary>
    public static (float X, float Y, float Width, float Height) NotesPanelOf(int sw) => (64, 232, sw - 64 * 2, 1032 - 232);

    /// <summary>The notes' insets in the panel, the gutter between a row's two, a title's line and the text's leading.</summary>
    public const float NoteInsetX = 56, NoteInsetY = 48, NoteGutter = 64, NoteTitleLine = 64, NoteLeading = 42;

    /// <summary>
    /// Where each note stands on the NOTES page (style guide, "Menu screens", Help): two to a row, a row as tall as the
    /// taller of its pair (a title's line and its text's lines), the height left over shared under each row, and a note
    /// alone in the last row as wide as the panel. <paramref name="lines"/> counts the lines a text takes at a width.
    /// <paramref name="fits"/> says whether every note fits the panel.
    /// </summary>
    public static (float X, float Y, float Width, float Height)[] NotePlaces((string Title, string Text)[] notes, Func<string, float, int> lines, out bool fits, int sw = 1920)
    {
        var (px, py, pw, ph) = NotesPanelOf(sw);
        float inner = pw - NoteInsetX * 2, half = (inner - NoteGutter) / 2f;
        int rows = (notes.Length + 1) / 2;
        var widths = new float[notes.Length];
        var heights = new float[rows];
        for (int i = 0; i < notes.Length; i++)
        {
            bool alone = i % 2 == 0 && i == notes.Length - 1;
            widths[i] = alone ? inner : half;
            heights[i / 2] = Math.Max(heights[i / 2], NoteTitleLine + lines(notes[i].Text, widths[i]) * NoteLeading);
        }
        float free = ph - NoteInsetY * 2 - heights.Sum();
        fits = free >= 0;
        float spread = Math.Max(0, free) / rows;
        var places = new (float, float, float, float)[notes.Length];
        float y = py + NoteInsetY;
        for (int r = 0; r < rows; r++)
        {
            for (int i = r * 2; i < Math.Min(notes.Length, r * 2 + 2); i++)
                places[i] = (px + NoteInsetX + (i % 2) * (half + NoteGutter), y, widths[i], heights[r]);
            y += heights[r] + spread;
        }
        return places;
    }


    public bool IsActive { get; private set; }
    public HelpPage Page { get; private set; }

    /// <summary>The tips the game has shown (plan 12 · Q23), which the TIPS page lists; the game hands them over as it opens the options.</summary>
    public IReadOnlyList<Tip> TipsSeen { get; set; } = Array.Empty<Tip>();

    /// <summary>The TIPS page's rows on its panel at once (<c>ModernUi.RowsIn</c> of the panel's height).</summary>
    public const int VisibleTipRows = 8;

    /// <summary>The TIPS page's cursor and the first row in its window.</summary>
    public int TipCursor { get; private set; }
    public int FirstTip { get; private set; }

    /// <summary>The cursor is on the tabs rather than in the chart.</summary>
    public bool OnTabs { get; private set; }

    /// <summary>The chart's cursor: the attacking type's row and the defending type's column.</summary>
    public int Attack { get; private set; }
    public int Defend { get; private set; }

    /// <summary>Opens on the chart, its cursor on Fire against Grass.</summary>
    public void Open()
    {
        IsActive = true;
        Page = HelpPage.Types;
        OnTabs = false;
        Attack = (int)PokemonType.Fire;
        Defend = (int)PokemonType.Grass;
        TipCursor = 0;
        FirstTip = 0;
    }

    public void Close() => IsActive = false;

    public void Draw(int sw, int sh)
    {
        if (IsActive) ModernUi.DrawHelp(this, sw, sh);
    }

    /// <summary>
    /// One step of the arrows: in the chart the cursor (up from its top row to the tabs, its columns wrapping
    /// round); on the tabs, or on a page without a cursor, left and right change page and down goes into the chart.
    /// </summary>
    public void Move(int dx, int dy)
    {
        if (Page == HelpPage.Types && !OnTabs)
        {
            if (dy < 0 && Attack == 0) OnTabs = true;
            else Attack = Math.Clamp(Attack + dy, 0, Types.Length - 1);
            Defend = (Defend + dx + Types.Length) % Types.Length;
            return;
        }
        // The TIPS page's list (plan 12 · Q23): up from its first row to the tabs, its window following the cursor
        if (Page == HelpPage.Tips && !OnTabs && dx == 0)
        {
            if (dy < 0 && TipCursor == 0) OnTabs = true;
            else TipCursor = Math.Clamp(TipCursor + dy, 0, Math.Max(0, TipsSeen.Count - 1));
            if (TipCursor < FirstTip) FirstTip = TipCursor;
            else if (TipCursor >= FirstTip + VisibleTipRows) FirstTip = TipCursor - VisibleTipRows + 1;
            return;
        }
        if (dx != 0)
        {
            Page = Pages[(Array.IndexOf(Pages, Page) + dx + Pages.Length) % Pages.Length];
            OnTabs = true;
        }
        else if (dy > 0 && (Page == HelpPage.Types || Page == HelpPage.Tips && TipsSeen.Count > 0)) OnTabs = false;
    }

    /// <summary>B: back to the options.</summary>
    public void Cancel() => IsActive = false;

    public void Update()
    {
        if (!IsActive) return;
        int dx = InputManager.Axis(GameAction.Left, GameAction.Right), dy = InputManager.Axis(GameAction.Up, GameAction.Down);
        if (dx != 0 || dy != 0)
        {
            Move(dx, dy);
            AudioManager.PlaySound("cursor");
        }
        else if (InputManager.IsActionPressed(GameAction.Cancel) || InputManager.IsActionPressed(GameAction.Menu))
        {
            Cancel();
            AudioManager.PlaySound("cancel");
        }
    }

    /// <summary>The chart's matchup of one type against another, by the rules of the game in progress.</summary>
    public static float Effectiveness(PokemonType attack, PokemonType defend) =>
        TypeChart.GetEffectiveness(attack, defend, null, Ruleset.Current);

    /// <summary>A cell of the chart as the battle's hint pill would have it.</summary>
    public static MoveHint Hint(PokemonType attack, PokemonType defend) => MoveHints.Of(Effectiveness(attack, defend));

    /// <summary>What the chart's cursor is on, in words: a headline and a line under it.</summary>
    public (string Headline, string Line) Describe()
    {
        var attack = Types[Attack];
        var defend = Types[Defend];
        string matchup = Hint(attack, defend) switch
        {
            MoveHint.SuperEffective => "super",
            MoveHint.NotVeryEffective => "half",
            MoveHint.NoEffect => "none",
            _ => "plain"
        };
        return (Text.Of($"help.matchup.{matchup}.headline"),
            Text.Of($"help.matchup.{matchup}.line", ("attack", Words.Type(attack)), ("defend", Words.Type(defend))));
    }
}
