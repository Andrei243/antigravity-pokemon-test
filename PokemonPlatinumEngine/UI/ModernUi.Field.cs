using PokemonPlatinumEngine.Core;
using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>What sits over the field: dialogue, the start menu, the location sign and notices.</summary>
internal static partial class ModernUi
{
    /// <summary>The frame the text box is drawn in (the options' Text frame, plan 08 · P2); <see cref="Core.GameEngine.ApplySettings"/> sets it.</summary>
    internal static TextFrame TextFrame { get; set; } = TextFrame.Plain;

    /// <summary>
    /// The text box's panel in a frame (style guide, "Field menus and notices", "Text frames"): six of our own, all
    /// drawn with shapes. Returns the colour its writing is in.
    /// </summary>
    internal static Color DrawTextBox(Rectangle r, TextFrame frame)
    {
        // High contrast passes the frame over: opaque, white on black (plan 12 · Q8)
        if (Seeing.HighContrast) return ContrastBox(r, 32);
        var clear = new Color(0, 0, 0, 0);
        switch (frame)
        {
            case TextFrame.DoubleRule:
                Panel(r, 32);
                UiShapes.Shape(new Rectangle(r.X + 12, r.Y + 12, r.Width - 24, r.Height - 24), 22, clear, clear, Frame, 2);
                return Ink;
            case TextFrame.Wood:
                Panel(r, 28, 0f, 10f, new Color(122, 82, 46, 255));
                UiShapes.Shape(new Rectangle(r.X + 10, r.Y + 10, r.Width - 20, r.Height - 20), 20, clear, clear, new Color(176, 128, 78, 255), 2);
                return Ink;
            case TextFrame.Stone:
                Panel(r, 10, 0f, 10f, new Color(112, 118, 130, 255));
                UiShapes.Shape(new Rectangle(r.X + 10, r.Y + 10, r.Width - 20, r.Height - 20), 4, clear, clear, new Color(168, 174, 186, 255), 2);
                return Ink;
            case TextFrame.Glass:
                var dark = new Color(24, 30, 52, 235);
                UiShapes.Shadow(r, 32, 24, new Vector2(0, 8), ShadowColor);
                UiShapes.Shape(r, 32, Lighter(dark, 0.06f), dark, new Color(120, 150, 210, 255), 3);
                return new Color(236, 242, 255, 255);
            case TextFrame.Ribbon:
                Panel(r, 32);
                UiShapes.Fill(new Rectangle(r.X + 56, r.Y - 8, r.Width - 112, 16), 8, Red);
                UiShapes.Fill(new Rectangle(r.X + 56, r.Y + r.Height - 8, r.Width - 112, 16), 8, Red);
                return Ink;
            default:
                Panel(r, 32);
                return Ink;
        }
    }

    /// <summary>
    /// Text in the box's colours (plan 09 · L3, style guide "Text box markup"): wrapped as the box wraps it, each row set
    /// piece by piece in the colour of its run. <paramref name="runs"/> index <paramref name="text"/>.
    /// </summary>
    public static void DrawRuns(string text, IReadOnlyList<RunSpan>? runs, float x, float y, float width, Color ink)
    {
        // The size and the rows' distance follow the options' text size (plan 12 · Q8)
        float size = DialogueBox.SizeNow, rowHeight = DialogueBox.RowHeightNow;
        var rows = Wrap(text, width, size, DialogueBox.TextWeight);
        if (runs == null || runs.Count == 0)
        {
            foreach (var row in rows)
            {
                if (row.Length > 0) UiFonts.Draw(row, x, y, size, ink, DialogueBox.TextWeight);
                y += rowHeight;
            }
            return;
        }
        foreach (var pieces in RichText.Pieces(text, runs, rows))
        {
            float px = x;
            foreach (var (piece, colour) in pieces)
            {
                UiFonts.Draw(piece, px, y, size, RunInk(colour, ink), DialogueBox.TextWeight);
                px += UiFonts.Measure(piece, size, DialogueBox.TextWeight);
            }
            y += rowHeight;
        }
    }

    /// <summary>
    /// The ink of a run on the box: the name colours are the tag's red and the blue of the buttons, a shade deeper to
    /// read on the panel; on the high-contrast box (plan 12 · Q8) lighter, to read on black.
    /// </summary>
    public static Color RunInk(RunColour colour, Color ink)
    {
        var t = TextTokens;
        return Seeing.HighContrast ? colour switch
        {
            RunColour.Red or RunColour.Name => t.ContrastRed,
            RunColour.Blue => t.ContrastBlue,
            RunColour.Money => t.ContrastMoney,
            _ => ink
        } : colour switch
        {
            RunColour.Red or RunColour.Name => t.RunRed,
            RunColour.Blue => t.RunBlue,
            RunColour.Money => t.RunMoney,
            _ => ink
        };
    }

    /// <summary>The colours text is written in and on (plan 12 · Q8: what <c>StyleGuideTests</c> holds the contrast of under each remap).</summary>
    internal readonly record struct TextColours(Color Ink, Color Muted, Color Frame, Color PanelTop, Color PanelBottom,
        Color RunRed, Color RunBlue, Color RunMoney, Color ContrastBack, Color ContrastRed, Color ContrastBlue, Color ContrastMoney);

    internal static TextColours TextTokens => new(Ink, Muted, Frame, PanelTop, PanelBottom,
        Darker(Red, 0.1f), Darker(Blue, 0.12f), Darker(Gold, 0.3f),
        ContrastBack, Lighter(Red, 0.45f), Lighter(Blue, 0.5f), Lighter(Gold, 0.3f));

    /// <summary>
    /// The backlog (plan 09 · L3): over the dimmed field, a panel above the text box with the last lines written, the
    /// speaker's name in a small tag and the line under it, five rows to a window that Up and Down move.
    /// </summary>
    public static void DrawBacklog(int sw, int sh, IReadOnlyList<(string Speaker, string Text)> entries, int top, int rows)
    {
        Dim(sw, sh, 150);
        const float rowHeight = 112, pad = 28;
        float width = sw - DialogueBox.Side * 2, height = pad * 2 + rows * rowHeight;
        var panel = new Rectangle(DialogueBox.Side, 70, width, height);
        Panel(panel, 32);
        for (int i = 0; i < rows && top + i < entries.Count; i++)
        {
            var (speaker, text) = entries[top + i];
            float y = panel.Y + pad + i * rowHeight;
            bool newest = top + i == entries.Count - 1;
            if (speaker.Length > 0) UiFonts.Draw(speaker, panel.X + 48, y, 22, Red, UiWeight.Black);
            string shown = text.Replace('\n', ' ');
            while (shown.Length > 1 && UiFonts.Measure(shown, 30, UiWeight.ExtraBold) > width - 96) shown = shown[..^2] + "…";
            UiFonts.Draw(shown, panel.X + 48, y + 30, 30, newest ? Ink : Muted, UiWeight.ExtraBold);
        }
        if (entries.Count > rows)
        {
            var track = new Rectangle(panel.X + width - 24, panel.Y + pad, 6, height - pad * 2);
            UiShapes.Fill(track, 3, Rule);
            float thumb = track.Height * rows / entries.Count;
            UiShapes.Fill(new Rectangle(track.X, track.Y + (track.Height - thumb) * top / (entries.Count - rows), 6, thumb), 3, Selection);
        }
    }

    public static void DrawDialogue(int sw, int sh, string speaker, string visibleText, bool complete, IReadOnlyList<RunSpan>? runs = null)
    {
        // The box's measures are DialogueBox's, which a check with no window reads too (plan 16 · T8)
        var r = new Rectangle(DialogueBox.Side, sh - DialogueBox.Foot - DialogueBox.HeightNow, sw - DialogueBox.Side * 2, DialogueBox.HeightNow);
        var ink = DrawTextBox(r, TextFrame);
        if (!string.IsNullOrEmpty(speaker))
        {
            float w = UiFonts.Measure(speaker, 30, UiWeight.Black) + 56;
            var tag = new Rectangle(r.X + 44, r.Y - 30, w, 58);
            UiShapes.Shadow(tag, 29, 12, new Vector2(0, 5), ShadowColor);
            UiShapes.Shape(tag, 29, Lighter(Red, 0.12f), Darker(Red, 0.08f), Darker(Red, 0.3f), 3);
            UiFonts.DrawCentered(speaker, tag.X + 28, tag.Y + 29, 30, Color.White, UiWeight.Black);
        }
        DrawRuns(visibleText, runs, r.X + DialogueBox.TextLeft, r.Y + DialogueBox.TextTop, DialogueBox.TextWidth(sw), ink);
        if (complete) AdvanceArrow(r.X + r.Width - 80, r.Y + r.Height - 60);
    }

    /// <summary>
    /// The answers to a question asked in the field (style guide, "Questions in the field"): a panel that slides in
    /// from the right and stands on the right end of the text box, a row to an answer, the one under the cursor a
    /// filled pill as in the start menu.
    /// </summary>
    /// <summary>The most answers a question shows at once; a longer list scrolls.</summary>
    public const int MostChoiceRows = 8;

    public static void DrawChoices(int sw, int sh, IReadOnlyList<string> options, int selected, float shown)
    {
        const float row = 72, pad = 16, size = DialogueBox.ChoiceSize;
        float widest = 0f;
        foreach (string option in options) widest = Math.Max(widest, UiFonts.Measure(option, size, DialogueBox.ChoiceWeight));
        float width = Math.Max(DialogueBox.ChoiceWidth, widest + DialogueBox.ChoicePadding);
        // A long list (a catalogue, a counter's prizes) shows a window of its rows that follows the cursor (plan 06 · R16b)
        int rows = Math.Min(options.Count, MostChoiceRows), first = Math.Clamp(selected - MostChoiceRows / 2, 0, options.Count - rows);
        float height = pad * 2 + rows * row;
        // Its right edge is the text box's (96 from the screen's), and it stands 22 above it
        var panel = new Rectangle(sw - 96 - width + (1f - shown) * (width + 140), sh - DialogueBox.Foot - DialogueBox.HeightNow - 22 - height, width, height);
        Panel(panel, 32);

        if (rows < options.Count)
        {
            // Where the window stands in the list: a thumb on a track down the panel's right edge
            var track = new Rectangle(panel.X + panel.Width - 12, panel.Y + pad + 6, 6, height - pad * 2 - 12);
            UiShapes.Shape(track, 3, Darker(PanelBottom, 0.12f), Darker(PanelBottom, 0.12f), Darker(PanelBottom, 0.12f), 0);
            float thumb = track.Height * rows / options.Count;
            var at = new Rectangle(track.X, track.Y + (track.Height - thumb) * first / (options.Count - rows), 6, thumb);
            UiShapes.Shape(at, 3, Selection, Selection, Selection, 0);
        }
        for (int i = first; i < first + rows; i++)
        {
            var r = new Rectangle(panel.X + 14, panel.Y + pad + (i - first) * row + 4, width - 28, row - 8);
            if (i == selected)
            {
                UiShapes.Shadow(r, r.Height / 2f, 18, new Vector2(0, 5), Selection with { A = 120 });
                UiShapes.Shape(r, r.Height / 2f, Lighter(Selection, 0.14f), Darker(Selection, 0.06f), Darker(Selection, 0.3f), 3);
            }
            UiFonts.DrawCentered(options[i], r.X + 36, r.Y + r.Height / 2f, size, i == selected ? Color.White : Ink, UiWeight.Black);
        }
    }

    /// <summary>
    /// The start menu: a panel on the right that slides in, one row per entry with its icon on a coloured chip.
    /// The selected row is a filled pill; the last entry (leaving the game) sits under a rule.
    /// </summary>
    public static void DrawStartMenu(int sw, IReadOnlyList<(string Label, UiIcon Icon, Color Color)> entries, int selected, float shown, string objective = "", string counts = "")
    {
        const float width = 440;
        float row = StartMenuRowHeight(entries.Count);
        float height = 40 + entries.Count * row + 18;
        var panel = new Rectangle(sw - 40 - width + (1f - shown) * (width + 80), 40, width, height);
        Panel(panel, 34);

        // What to do next (plan 12 · Q14): a smaller panel under the menu's, its line wrapped to the panel's width
        float below = panel.Y + height + 16;
        if (objective.Length > 0)
        {
            var next = new Rectangle(panel.X, below, width, NextPanelHeight(objective, width - 56));
            Panel(next, 30);
            NextLine(new Rectangle(next.X + 28, next.Y + 18, width - 56, next.Height - 28), objective);
            below = next.Y + next.Height + 16;
        }
        // What is left here (plan 12 · Q22): one more under the last
        if (counts.Length > 0) LeftHerePanel(new Rectangle(panel.X, below, width, LeftHereHeight), counts);

        // The rows stand where the pointer finds them (plan 12 · Q6)
        var rows = StartMenuRows(sw, entries.Count, shown);
        for (int i = 0; i < entries.Count; i++)
        {
            bool last = i == entries.Count - 1;
            var r = rows[i];
            if (last) UiShapes.Fill(new Rectangle(panel.X + 36, r.Y - 11, width - 72, 3), 1.5f, Rule);

            var (label, icon, color) = entries[i];
            var chip = new Vector2(r.X + 40, r.Y + r.Height / 2f);
            if (i == selected)
            {
                UiShapes.Shadow(r, r.Height / 2f, 18, new Vector2(0, 5), Selection with { A = 120 });
                UiShapes.Shape(r, r.Height / 2f, Lighter(Selection, 0.14f), Darker(Selection, 0.06f), Darker(Selection, 0.3f), 3);
                UiShapes.Circle(chip, 25, Color.White);
                UiIcons.Draw(icon, chip, 13, color, Color.White);
                UiFonts.DrawCentered(label, r.X + 84, r.Y + r.Height / 2f, 32, Color.White, UiWeight.Black);
            }
            else
            {
                UiShapes.Circle(chip, 25, color);
                UiIcons.Draw(icon, chip, 13, Color.White, color);
                UiFonts.DrawCentered(label, r.X + 84, r.Y + r.Height / 2f, 32, Ink, UiWeight.Black);
            }
        }
    }

    /// <summary>A short notice ("Game saved.") on a dark pill that drops in from the top edge.</summary>
    public static void DrawToast(int sw, string text, float shown)
    {
        float w = Math.Min(sw - 160, UiFonts.Measure(text, 30, UiWeight.ExtraBold) + 96);
        var r = new Rectangle((sw - w) / 2f, 28 - (1f - shown) * 130, w, 68);
        UiShapes.Shadow(r, 34, 22, new Vector2(0, 8), ShadowColor);
        UiShapes.Shape(r, 34, new Color(58, 70, 104, 245), new Color(36, 44, 68, 245), new Color(255, 255, 255, 60), 3);
        float tw = UiFonts.Measure(text, 30, UiWeight.ExtraBold);
        UiFonts.DrawCentered(text, r.X + (w - tw) / 2f, r.Y + r.Height / 2f, 30, Color.White, UiWeight.ExtraBold);
    }

    /// <summary>Where the autosave's disc stands (plan 12 · Q3; style guide, "Field menus and notices", "Autosave"): its distance from the left and bottom edges, to its middle, and its radius.</summary>
    public const float CandleMargin = 64f, CandleHeight = 96f;

    /// <summary>
    /// The candle carried through Cetatea Corbului's halls (plan 46 · CP25; style guide, "The candle walk"): a dark disc at
    /// the bottom left with a candle on it, whose wax and flame are what is left of the light (<paramref name="left"/>, 0 to 1).
    /// </summary>
    public static void CandleInHand(int sh, float left, float time)
    {
        left = Math.Clamp(left, 0f, 1f);
        var middle = new Vector2(CandleMargin + 20f, sh - CandleMargin - 20f);
        UiShapes.Circle(middle, 56f, new Color(36, 44, 68, 215));
        UiShapes.Ring(middle, 56f, 3f, left > 0.34f ? new Color(255, 206, 96, 255) : new Color(232, 96, 72, 255));
        float foot = middle.Y + 36f, tall = 10f + 26f * left;
        UiShapes.Fill(new Rectangle(middle.X - 22f, foot - 4f, 44f, 8f), 4f, new Color(150, 122, 84, 255));
        UiShapes.Fill(new Rectangle(middle.X - 9f, foot - 4f - tall, 18f, tall), 4f, new Color(246, 236, 212, 255));
        float size = 7f + 5f * left, sway = MathF.Sin(time * 7f) * 1.5f;
        var flame = new Vector2(middle.X, foot - 6f - tall - size);
        UiShapes.Glow(flame, size * 3f, size * 3f, new Color(255, 190, 90, 110));
        UiShapes.Circle(flame, size, new Color(248, 156, 56, 255));
        UiShapes.Triangle(flame + new Vector2(-size * 0.85f, -size * 0.4f), flame + new Vector2(size * 0.85f, -size * 0.4f), flame + new Vector2(sway, -size * 2.2f), new Color(248, 156, 56, 255));
        UiShapes.Circle(flame + new Vector2(0f, size * 0.2f), size * 0.5f, new Color(255, 236, 170, 255));
    }

    public const float AutosaveDiscMargin = 64f, AutosaveDiscRadius = 26f;

    /// <summary>
    /// The little disc in the bottom left corner while the autosave is written: a dark disc with a Selection rim and three
    /// dots going round in it, the head a full Selection and the two behind it fainter, a turn in 0.8 s. It fades in
    /// over the first tenth of <paramref name="t"/> (0 to 1, the whole time it shows) and out over the last fifth, and
    /// says nothing in words.
    /// </summary>
    public static void AutosaveDisc(int sw, int sh, float t)
    {
        float alpha = Math.Clamp(Math.Min(t / 0.1f, (1f - t) / 0.2f), 0f, 1f);
        if (alpha <= 0f) return;
        var middle = new Vector2(AutosaveDiscMargin, sh - AutosaveDiscMargin);
        UiShapes.Circle(middle, AutosaveDiscRadius, new Color(36, 44, 68, (int)(215 * alpha)));
        UiShapes.Ring(middle, AutosaveDiscRadius, 3f, Selection with { A = (byte)(255 * alpha) });
        // t is a share of AutosaveDiscSeconds (1.6 s): two turns in all
        float turn = t * 2f * MathF.PI * 2f;
        for (int k = 0; k < 3; k++)
        {
            float a = turn - k * 0.7f;
            var dot = middle + new Vector2(MathF.Cos(a), MathF.Sin(a)) * (AutosaveDiscRadius - 11f);
            UiShapes.Circle(dot, 4.5f - k, Selection with { A = (byte)((k == 0 ? 255 : k == 1 ? 150 : 80) * alpha) });
        }
    }

    /// <summary>
    /// The hold that skips a scene (plan 12 · Q20; style guide, "Story scenes"): how far its pill stands from the
    /// screen's right edge, the height of its middle (the middle of a cinema bar), the pill's height, and the ring's
    /// radius and width.
    /// </summary>
    public const float SkipRingMargin = 64f, SkipRingMiddle = 60f, SkipPillHeight = 56f, SkipRingRadius = 18f, SkipRingWidth = 5f;

    /// <summary>The strokes a whole turn of the hold's ring is laid in.</summary>
    private const int SkipRingStrokes = 48;

    /// <summary>
    /// The hold's ring: SKIP on a dark pill at the top right with a ring beside it that fills clockwise from twelve
    /// o'clock as the button is held, <paramref name="fill"/> from 0 to 1. Drawn only while the button is down and
    /// the scene may be skipped; <paramref name="right"/> is how far its right end stands from the screen's.
    /// </summary>
    public static void SkipRing(int sw, float fill, float right = SkipRingMargin)
    {
        string label = Text.Of("field.skip");
        float tw = UiFonts.Measure(label, 24, UiWeight.Black);
        float w = 24 + tw + 14 + SkipRingRadius * 2 + 12;
        var r = new Rectangle(sw - right - w, SkipRingMiddle - SkipPillHeight / 2f, w, SkipPillHeight);
        UiShapes.Shadow(r, SkipPillHeight / 2f, 18, new Vector2(0, 6), ShadowColor);
        UiShapes.Shape(r, SkipPillHeight / 2f, new Color(58, 70, 104, 245), new Color(36, 44, 68, 245), new Color(255, 255, 255, 60), 3);
        UiFonts.DrawCentered(label, r.X + 24, SkipRingMiddle, 24, Color.White, UiWeight.Black);

        var centre = new Vector2(r.X + r.Width - 12 - SkipRingRadius, SkipRingMiddle);
        UiShapes.Ring(centre, SkipRingRadius, SkipRingWidth, new Color(255, 255, 255, 70));
        // What is filled so far, in short strokes with round ends along the ring's middle
        float turn = Math.Clamp(fill, 0f, 1f) * MathF.Tau;
        if (turn <= 0f) return;
        float middle = SkipRingRadius - SkipRingWidth / 2f;
        Vector2 At(float angle) => centre + new Vector2(MathF.Sin(angle), -MathF.Cos(angle)) * middle;
        float step = MathF.Tau / SkipRingStrokes;
        for (float from = 0f; from < turn; from += step)
            UiShapes.Line(At(from), At(MathF.Min(turn, from + step)), SkipRingWidth, Color.White);
    }

    /// <summary>The colour of a place's sign: green for routes, blue for lakes and water, gold for towns and cities.</summary>
    public static Color PlaceColor(string name) =>
        name.StartsWith("Route", StringComparison.OrdinalIgnoreCase) ? Green
        : name.Contains("Lake", StringComparison.OrdinalIgnoreCase) ? Blue
        : name.Contains("Town", StringComparison.OrdinalIgnoreCase) || name.Contains("City", StringComparison.OrdinalIgnoreCase) ? Gold
        : Muted;

    /// <summary>The sign that drops in at the top left on arriving somewhere, as in the games: the place's name on a slanted plate.</summary>
    /// <param name="second">A second line under the name (the season in Unova, plan 22 · U3; style guide, "Location sign"), or null for the one-line sign.</param>
    /// <param name="counts">What is left in the place (plan 12 · Q22; style guide, "Location sign"), a line under the name and the season, or null.</param>
    public static void DrawLocationSign(string name, float shown, string? second = null, string? counts = null)
    {
        if (counts != null)
        {
            DrawCountedSign(name, shown, second, counts);
            return;
        }
        float textW = UiFonts.Measure(name, 44, UiWeight.Black);
        if (second != null) textW = Math.Max(textW, UiFonts.Measure(second, 28, UiWeight.Bold));
        float height = second != null ? 132 : 96;
        var r = new Rectangle(48, 40 - (1f - shown) * (height + 94), Math.Max(380, textW + 150), height);
        Panel(r, 24, skew: -0.2f);
        var color = PlaceColor(name);
        UiShapes.Shape(new Rectangle(r.X + 26, r.Y + 16, 22, r.Height - 32), 11, Lighter(color, 0.15f), Darker(color, 0.1f), skew: -0.2f);
        if (second == null)
        {
            UiFonts.DrawCentered(name, r.X + 76, r.Y + r.Height / 2f, 44, Ink, UiWeight.Black);
            return;
        }
        UiFonts.DrawCentered(name, r.X + 76, r.Y + 50, 44, Ink, UiWeight.Black);
        UiFonts.DrawCentered(second, r.X + 76, r.Y + 96, 28, Muted, UiWeight.Bold);
    }

    /// <summary>The location sign with the counts of what is left there (plan 12 · Q22): 36 taller for the line, as wide as its widest.</summary>
    private static void DrawCountedSign(string name, float shown, string? second, string counts)
    {
        var lines = new List<string>();
        if (second != null) lines.Add(second);
        lines.Add(counts);
        float textW = UiFonts.Measure(name, 44, UiWeight.Black);
        foreach (string line in lines) textW = Math.Max(textW, UiFonts.Measure(line, 28, UiWeight.Bold));
        float height = 96 + lines.Count * 36;
        var r = new Rectangle(48, 40 - (1f - shown) * (height + 94), Math.Max(380, textW + 150), height);
        Panel(r, 24, skew: -0.2f);
        var color = PlaceColor(name);
        UiShapes.Shape(new Rectangle(r.X + 26, r.Y + 16, 22, r.Height - 32), 11, Lighter(color, 0.15f), Darker(color, 0.1f), skew: -0.2f);
        UiFonts.DrawCentered(name, r.X + 76, r.Y + 50, 44, Ink, UiWeight.Black);
        for (int i = 0; i < lines.Count; i++)
            UiFonts.DrawCentered(lines[i], r.X + 76, r.Y + 96 + i * 36, 28, Muted, UiWeight.Bold);
    }

    /// <summary>The height of the start menu's LEFT HERE panel: a caption and one line, as the NEXT panel's.</summary>
    public const float LeftHereHeight = 28 + 30 + NextLineHeight + 12;

    /// <summary>
    /// What is left here (plan 12 · Q22; style guide, "Start menu"): the caption LEFT HERE and the counts' line under it, in a
    /// panel as wide as the start menu's.
    /// </summary>
    public static void LeftHerePanel(Rectangle panel, string counts)
    {
        Panel(panel, 30);
        Label(Text.Of("leftHere.caption"), panel.X + 28, panel.Y + 18);
        UiFonts.Draw(counts, panel.X + 28, panel.Y + 48, NextSize, Ink, UiWeight.ExtraBold);
    }

    /// <summary>
    /// A field move's cut-in (style guide, "A field move's cut-in"): a dark band across the screen edged with the
    /// Selection colour, the Pokémon's sprite running through it and the move's name on a slanted plate beside it.
    /// </summary>
    public static void DrawCutIn(int sw, int sh, Texture2D sprite, string move, float band, float slide, float label)
    {
        if (band <= 0f) return;
        const float full = 300f, edge = 4f, size = 256f;
        float middle = sh * 0.44f, half = full / 2f * band;
        var dark = new Color(36, 44, 68, 236);
        Raylib.DrawRectangleRec(new Rectangle(0, middle - half, sw, half * 2f), dark);
        if (band >= 0.5f)
        {
            Raylib.DrawRectangleRec(new Rectangle(0, middle - half, sw, edge), Selection);
            Raylib.DrawRectangleRec(new Rectangle(0, middle + half - edge, sw, edge), Selection);
        }

        // The Pokémon holds a little left of the middle, and comes from beyond the right edge and leaves past the left
        float hold = sw * 0.42f - size / 2f;
        float x = slide >= 0f ? hold + slide * (sw - hold + 40f) : hold + slide * (hold + size + 40f);
        float top = middle - size / 2f - 8f;
        // Only what is inside the band shows: the sprite is cut to it, top and bottom
        float y0 = Math.Max(top, middle - half), y1 = Math.Min(top + size, middle + half);
        if (y1 > y0)
        {
            float texel = sprite.Height / size;
            var source = new Rectangle(0, (y0 - top) * texel, sprite.Width, (y1 - y0) * texel);
            Raylib.DrawTexturePro(sprite, source, new Rectangle(MathF.Round(x), y0, size, y1 - y0), Vector2.Zero, 0f, Color.White);
        }

        if (label <= 0f) return;
        float tw = UiFonts.Measure(move, 52, UiWeight.Black);
        var plate = new Rectangle(sw * 0.42f + size / 2f + 24f + (1f - label) * 60f, middle - 44f, tw + 96f, 88f);
        var fill = new Color(255, 255, 255, (int)(255 * label));
        UiShapes.Shape(plate, 18, fill, new Color(234, 240, 248, (int)(255 * label)), new Color(52, 64, 96, (int)(255 * label)), 3, skew: -0.2f);
        UiFonts.DrawCentered(move, plate.X + 48f, plate.Y + plate.Height / 2f, 52, Ink with { A = (byte)(255 * label) }, UiWeight.Black);
    }

    /// <summary>
    /// The Safari Game's count (style guide, "The Safari Game"; plan 01 · M7): the balls and the steps left, on a
    /// panel at the top right. A number turns red at a fifth of its start or under. A game with no limit of steps (the
    /// Johto Safari Zone's, plan 20 · J8, part b) shows the balls alone, on a panel half as wide.
    /// </summary>
    public static void StreakCount(int sw, string species, int streak, int hooks)
    {
        // The catch streak and the chain of hooks (plan 38 · EX3; style guide, "Field menus and notices"): where the Safari
        // Game's count stands, a panel with the species' icon and the count, Gold from the streak's first step
        bool both = streak > 0 && hooks > 0;
        float width = both ? 360 : 230;
        var r = new Rectangle(sw - 32 - width, 32, width, 96);
        Panel(r, 24);
        var icon = Graphics.PixelArtGenerator.GetPokemonIcon(species);
        float scale = 2f;
        Raylib.DrawTexturePro(icon, new Rectangle(0, 0, icon.Width, icon.Height),
            new Rectangle(r.X + 16, r.Y + (r.Height - icon.Height * scale) / 2f, icon.Width * scale, icon.Height * scale), Vector2.Zero, 0f, Color.White);
        float x = r.X + 24 + icon.Width * scale;
        void Count(string label, int value, bool lit)
        {
            Label(label, x, r.Y + 18);
            UiFonts.Draw(value.ToString(), x, r.Y + 44, 36, lit ? Gold : Ink, UiWeight.Black);
            x += 130;
        }
        if (streak > 0) Count(Text.Of("field.streak"), streak, streak >= Overworld.CatchStreak.FirstStep);
        if (hooks > 0) Count(Text.Of("field.hooks"), hooks, hooks >= 2);
    }

    /// <summary>
    /// What is in hand where a ball may be thrown from the field (plan 23 · Z18, second part; style guide, "Field menus and
    /// notices", "In hand"): a panel at the bottom right, its label, the ball and how many are left or the Pokémon that
    /// will be sent, and the shoulders that turn it.
    /// </summary>
    public static void FieldHand(int sw, int sh, string thing, string hint, bool pokemon)
    {
        const float width = 360;
        var r = new Rectangle(sw - 32 - width, sh - 32 - 124, width, 124);
        Panel(r, 24);
        Label(Text.Of("fieldCatch.hand"), r.X + 28, r.Y + 18);
        UiFonts.Draw(thing, r.X + 28, r.Y + 44, 34, pokemon ? Gold : Ink, UiWeight.Black);
        UiFonts.Draw(hint, r.X + 28, r.Y + 88, 20, Muted, UiWeight.Bold);
    }

    public static void SafariCount(int sw, int balls, int steps, bool endless = false)
    {
        float width = endless ? 150 : 300;
        var r = new Rectangle(sw - 32 - width, 32, width, 96);
        Panel(r, 24);
        void Count(string label, int value, int low, float x)
        {
            Label(label, x, r.Y + 18);
            UiFonts.Draw(value.ToString(), x, r.Y + 44, 36, value <= low ? Red : Ink, UiWeight.Black);
        }
        Count(Text.Of("field.safariBalls"), balls, Models.SafariGame.StartBalls / 5, r.X + 28);
        if (!endless) Count(Text.Of("field.steps"), steps, Models.SafariGame.StartSteps / 5, r.X + 184);
    }

    /// <summary>
    /// The Z-A Royale's panel (plan 23 · Z23; style guide, "Field menus and notices"), at the top right where the Safari
    /// Game's count stands: the rank's letter, the points over the rank's threshold (Gold once the ticket is held) and the
    /// night's card.
    /// </summary>
    public static void RoyaleCount(int sw, int rank, int points, int threshold, Models.RoyaleCard card, bool ticket, bool realTime = false)
    {
        const float width = 460;
        var r = new Rectangle(sw - 32 - width, 32, width, 96);
        Panel(r, 24);
        Label(Text.Of("field.royale.rank"), r.X + 28, r.Y + 18);
        UiFonts.Draw(Models.Royale.Letter(rank).ToString(), r.X + 28, r.Y + 44, 36, Ink, UiWeight.Black);
        Label(Text.Of("field.royale.points"), r.X + 112, r.Y + 18);
        UiFonts.Draw(Text.Of("field.royale.count", ("points", points), ("threshold", threshold)), r.X + 112, r.Y + 44, 36, ticket ? Gold : Ink, UiWeight.Black);
        Label(Text.Of("field.royale.tonight"), r.X + 290, r.Y + 18);
        string kind = CardKey(card, realTime);
        UiFonts.Draw(Text.Of($"field.royale.card.{kind}"), r.X + 290, r.Y + 50, 22, Ink, UiWeight.Bold);
    }

    private static string CardKey(Models.RoyaleCard card, bool realTime) => card switch
    {
        Models.RoyaleCard.OneType => "onetype",
        Models.RoyaleCard.NoHitTaken => "nohit",
        _ => realTime ? "twentyseconds" : "threeturns"
    };

    /// <summary>
    /// A raid on a Team Star base's gate (plan 34 · PD5; style guide, "Field menus and notices"), at the top right as the
    /// Safari Game's count is: the crew felled of the goal, and the clock's minutes and seconds, red in its last thirty.
    /// </summary>
    public static void StarRaidCount(int sw, int felled, int goal, int secondsLeft) =>
        CountAndClock(sw, Text.Of("field.starRaid.felled"), felled, goal, secondsLeft);

    /// <summary>A Leader's trial in Carpathia's open field (plan 46 · CP21; style guide, "Field menus and notices"): the raid's panel, with what is counted named over the count.</summary>
    public static void TrialCount(int sw, string counted, int count, int goal, int secondsLeft, int late = 30) =>
        CountAndClock(sw, counted, count, goal, secondsLeft, late);

    private static void CountAndClock(int sw, string counted, int count, int goal, int secondsLeft, int late = 30)
    {
        const float width = 340;
        var r = new Rectangle(sw - 32 - width, 32, width, 96);
        Panel(r, 24);
        Label(counted, r.X + 28, r.Y + 18);
        UiFonts.Draw(Text.Of("field.starRaid.count", ("felled", count), ("goal", goal)), r.X + 28, r.Y + 44, 36, count >= goal ? Green : Ink, UiWeight.Black);
        Label(Text.Of("field.starRaid.clock"), r.X + 196, r.Y + 18);
        UiFonts.Draw($"{secondsLeft / 60}:{secondsLeft % 60:00}", r.X + 196, r.Y + 44, 36, secondsLeft <= late ? Red : Ink, UiWeight.Black);
    }
}
