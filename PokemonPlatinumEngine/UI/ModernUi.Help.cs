using System;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

// The help pages under OPTIONS (plan 12 · Q10; style guide, "Menu screens", Help)
internal static partial class ModernUi
{
    private static (string Label, UiIcon Icon, Color Color)[] HelpTabs => new[]
    {
        (Text.Of("help.tab.types"), UiIcon.Boost, new Color(232, 72, 76, 255)),
        (Text.Of("help.tab.controls"), UiIcon.Key, new Color(70, 136, 232, 255)),
        (Text.Of("help.tab.notes"), UiIcon.Letter, new Color(56, 182, 104, 255)),
        (Text.Of("help.tab.tips"), UiIcon.Star, Gold)
    };

    public static void DrawHelp(HelpScreen screen, int sw, int sh)
    {
        Backdrop(sw, sh);
        ScreenTitle(Text.Of("help.title"));
        if (screen.Page == HelpPage.Types && !screen.OnTabs) Hints(sw - Margin, 44, Hint("shared.keys.arrows", "shared.hints.look"), Hint("shared.keys.esc", "shared.hints.back"));
        else if (screen.Page == HelpPage.Tips && !screen.OnTabs) Hints(sw - Margin, 44, Hint("shared.keys.upDown", "shared.hints.look"), Hint("shared.keys.leftRight", "shared.hints.page"), Hint("shared.keys.esc", "shared.hints.back"));
        else Hints(sw - Margin, 44, Hint("shared.keys.leftRight", "shared.hints.page"), Hint("shared.keys.esc", "shared.hints.back"));

        var strip = new Rectangle(Margin, ContentTop, sw - Margin * 2, 76);
        // The tabs glow while the cursor is on them
        if (screen.OnTabs) UiShapes.Shadow(strip, 38, 18, Vector2.Zero, Selection with { A = 90 });
        Tabs(strip, HelpTabs, (int)screen.Page);

        const float top = ContentTop + 76 + 24;
        switch (screen.Page)
        {
            case HelpPage.Types:
                TypeChartPanel(screen, top, sw);
                break;
            case HelpPage.Tips:
                TipsPanel(screen, top, sw);
                break;
            case HelpPage.Controls:
                ControlsPanel(top, sw);
                break;
            default:
                NotesPanel(top, sw);
                break;
        }
    }

    /// <summary>A cell's signed pill: the hint's sign and ×2, ×½ or ×0 on its colour, or a faint dot for a plain matchup.</summary>
    public static void ChartPill(Rectangle r, MoveHint hint)
    {
        var c = new Vector2(r.X + r.Width / 2f, r.Y + r.Height / 2f);
        if (MoveHints.Words(hint) == null)
        {
            UiShapes.Circle(c, 3, Rule);
            return;
        }
        var color = HintColor(hint);
        UiShapes.Shape(r, r.Height / 2f, Lighter(color, 0.1f), Darker(color, 0.08f));
        string text = hint switch { MoveHint.SuperEffective => "×2", MoveHint.NotVeryEffective => "×½", _ => "×0" };
        float w = UiFonts.Measure(text, 16, UiWeight.Black);
        UiFonts.DrawCentered(text, c.X - w / 2f, c.Y, 16, Color.White, UiWeight.Black);
    }

    private static void TypeChartPanel(HelpScreen screen, float top, int sw)
    {
        const float pitchX = 44, pitchY = 40, labelW = 150;
        var types = HelpScreen.Types;
        var chart = new Rectangle(Margin, top, 24 + labelW + 12 + types.Length * pitchX + 24, ContentBottom - top);
        Panel(chart, 30);
        float gridX = chart.X + 24 + labelW + 12, gridY = chart.Y + 20 + pitchY;
        bool cursor = !screen.OnTabs;

        // The cursor's row and column lit faintly, under everything
        if (cursor)
        {
            var lit = Selection with { A = 34 };
            UiShapes.Fill(new Rectangle(chart.X + 16, gridY + screen.Attack * pitchY, chart.Width - 32, pitchY), 14, lit);
            UiShapes.Fill(new Rectangle(gridX + screen.Defend * pitchX, chart.Y + 14, pitchX, chart.Height - 28), 14, lit);
        }

        for (int d = 0; d < types.Length; d++)
        {
            var color = Palette.GetTypeColor(types[d].ToString());
            var head = new Rectangle(gridX + d * pitchX + 2, chart.Y + 20 + 6, pitchX - 4, 28);
            UiShapes.Shape(head, 10, Lighter(color, 0.12f), Darker(color, 0.1f));
            string name = HelpScreen.ShortName(types[d]);
            float w = UiFonts.Measure(name, 13, UiWeight.Black);
            UiFonts.DrawCentered(name, head.X + (head.Width - w) / 2f, head.Y + head.Height / 2f, 13, Color.White, UiWeight.Black);
        }
        for (int a = 0; a < types.Length; a++)
        {
            float y = gridY + a * pitchY;
            TypePill(chart.X + 24, y + 4, types[a], pitchY - 8, labelW);
            for (int d = 0; d < types.Length; d++)
                ChartPill(new Rectangle(gridX + d * pitchX + 2, y + 5, pitchX - 4, pitchY - 10), HelpScreen.Hint(types[a], types[d]));
        }
        if (cursor)
        {
            var cell = new Rectangle(gridX + screen.Defend * pitchX - 1, gridY + screen.Attack * pitchY + 1, pitchX + 2, pitchY - 2);
            UiShapes.Shape(cell, 16, default, default, Selection, 4);
        }

        // What the cursor is on, in words, and what the pills mean
        float x = chart.X + chart.Width + Gutter;
        var side = new Rectangle(x, top, sw - Margin - x, ContentBottom - top);
        Panel(side, 30);
        float px = side.X + 44, py = side.Y + 44;
        Label(Text.Of("help.attacking"), px, py);
        Label(Text.Of("help.defending"), px + 250, py);
        TypePill(px, py + 32, types[screen.Attack], 44, 200);
        TypePill(px + 250, py + 32, types[screen.Defend], 44, 200);
        var hint = HelpScreen.Hint(types[screen.Attack], types[screen.Defend]);
        var (headline, line) = screen.Describe();
        float hy = py + 136;
        if (MoveHints.Words(hint) != null) HintSign(hint, new Vector2(px + 18, hy), 14, HintColor(hint));
        UiFonts.DrawCentered(headline, px + (MoveHints.Words(hint) != null ? 48 : 0), hy, 44, Ink, UiWeight.Black);
        DrawWrapped(line, px, hy + 44, side.Width - 88, 30, Muted, 40, UiWeight.ExtraBold);

        float ly = side.Y + side.Height - 44 - 4 * 64;
        UiShapes.Fill(new Rectangle(px, ly - 28, side.Width - 88, 3), 1.5f, Rule);
        (MoveHint Hint, string Text)[] legend =
        {
            (MoveHint.SuperEffective, Text.Of("help.legend.twice")),
            (MoveHint.NotVeryEffective, Text.Of("help.legend.half")),
            (MoveHint.NoEffect, Text.Of("help.legend.none"))
        };
        for (int i = 0; i < legend.Length; i++)
        {
            ChartPill(new Rectangle(px, ly + i * 64, 64, 34), legend[i].Hint);
            UiFonts.DrawCentered(legend[i].Text, px + 88, ly + i * 64 + 17, 28, Ink, UiWeight.ExtraBold);
        }
        DrawWrapped(Text.Of("help.twoTypes"),
            px, ly + 3 * 64 - 6, side.Width - 88, 26, Muted, 34, UiWeight.ExtraBold);
    }

    private static void ControlsPanel(float top, int sw)
    {
        var panel = new Rectangle(Margin, top, sw - Margin * 2, ContentBottom - top);
        Panel(panel, 30);
        // (an action nothing reads yet is left out; plan 12 · Q5's Controls page lists every action)
        var rows = InputManager.Bindings.Where(b => !InputManager.NotReadYet.Contains(b.Action))
            .Select(b => (b.Name, Keys: b.Keys.Select(InputManager.KeyName).ToArray(), Pad: b.Pad.Length == 0 ? null : string.Join(" / ", b.Pad.Select(InputManager.PadName)))).ToArray();
        int perColumn = (rows.Length + 1) / 2;
        float colW = (panel.Width - 64 - Gutter) / 2f, pitch = (panel.Height - 48) / perColumn;
        for (int i = 0; i < rows.Length; i++)
        {
            var r = new Rectangle(panel.X + 32 + (i / perColumn) * (colW + Gutter), panel.Y + 24 + (i % perColumn) * pitch, colW, pitch - 8);
            if (i % perColumn > 0) UiShapes.Fill(new Rectangle(r.X + 16, r.Y - 5, r.Width - 32, 2), 1, Rule);
            UiFonts.DrawCentered(rows[i].Name, r.X + 24, r.Y + r.Height / 2f, 30, Ink, UiWeight.Black);
            float kx = r.X + r.Width - 16;
            if (rows[i].Pad is { } pad) kx -= KeyPill(kx, r.Y + r.Height / 2f, pad, Blue) + 16;
            foreach (string key in rows[i].Keys.Reverse()) kx -= KeyPill(kx, r.Y + r.Height / 2f, key, Frame) + 10;
        }
    }

    /// <summary>A key's name on a pill ending at <paramref name="rightX"/>; returns its width.</summary>
    private static float KeyPill(float rightX, float centerY, string text, Color color)
    {
        float w = UiFonts.Measure(text, 22, UiWeight.Black) + 32;
        UiShapes.Fill(new Rectangle(rightX - w, centerY - 20, w, 40), 20, color);
        UiFonts.DrawCentered(text, rightX - w + 16, centerY, 22, Color.White, UiWeight.Black);
        return w;
    }

    private static void NotesPanel(float top, int sw)
    {
        var (px, py, pw, ph) = HelpScreen.NotesPanelOf(sw);
        Panel(new Rectangle(px, py, pw, ph), 30);
        var notes = HelpScreen.Notes;
        // Laid out by how tall each note is, two to a row and a note alone as wide as the panel (plan 46 · CP2b)
        var places = HelpScreen.NotePlaces(notes, (text, width) => Wrap(text, width, 30).Count, out _, sw);
        for (int i = 0; i < notes.Length; i++)
        {
            var (title, text) = notes[i];
            var (x, y, width, _) = places[i];
            UiFonts.Draw(title, x, y, 40, Ink, UiWeight.Black);
            DrawWrapped(text, x, y + HelpScreen.NoteTitleLine, width, 30, Ink, HelpScreen.NoteLeading);
        }
    }

    /// <summary>
    /// A retyped move's mark (plan 46 · CP2b, the user's answer of 2026-12-14; style guide, "The retyped mark"): a white
    /// disc 18 across ringed 3 wide in the type's colour with a dot of it in its middle, on a type band's or pill's top
    /// right corner, its centre 5 in from the right edge and 5 down from the top.
    /// </summary>
    private static void RetypedMark(MoveData move, float right, float top)
    {
        if (!move.Retyped) return;
        var color = Palette.GetTypeColor(move.Type.ToString());
        var at = new Vector2(right - 5, top + 5);
        UiShapes.Circle(at, 9, Color.White);
        UiShapes.Ring(at, 9, 3, color);
        UiShapes.Circle(at, 3, color);
    }
}
