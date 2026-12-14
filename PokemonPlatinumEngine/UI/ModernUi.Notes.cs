using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

// A professor's notes on screen (plan 46 · CP27, the chapters' A-1; style guide, "Menu screens", "A professor's notes"):
// the Journal's notebook page, the professor's name and the notebook's heading over it, the page's words on the rules in
// a fountain pen's blue, a small sketch in the page's corner (Doina's pressed flower, Ilie's sun with its spots), and
// the page's number between the arrows the Book of Tales has.
internal static partial class ModernUi
{
    /// <summary>The ink a professor's notes are written in: a fountain pen's blue-black.</summary>
    private static readonly Color NotesInk = new(36, 52, 104, 255);

    /// <summary>The width a page of notes is written across, its size and weight, and the rules it may fill (GPU-free: the tests measure by these).</summary>
    public const float NotesTextWidth = 1240, NotesTextSize = 32;
    public const UiWeight NotesTextWeight = UiWeight.ExtraBold;
    public const int NotesRows = 8;

    public static void DrawNotes(int sw, int sh, NotesScreen screen, float appear = 1f)
    {
        Backdrop(sw, sh);
        ScreenTitle(ProfessorsNotes.TitleOf(screen.Who));
        Hints(sw - Margin, 44, Hint("shared.keys.leftRight", "shared.hints.turnPage"), Hint("shared.keys.esc", "shared.hints.close"));
        float rise = (1f - UiMotion.EaseOut(appear)) * 60f;
        var page = new Rectangle(sw / 2f - 760, ContentTop + 6 + rise, 1520, ContentBottom - ContentTop - 6);
        float textX = page.X + 196, firstRule = page.Y + 180;
        NotebookPage(page, firstRule, page.X + 168);
        if (screen.Count == 0) return;

        // ---- The notebook's heading, in pencil, and a small sketch in the corner
        UiFonts.Draw(Text.Of("notes.heading").ToUpperInvariant(), textX, page.Y + 64, 24, Muted, UiWeight.Black);
        var corner = new Vector2(page.X + page.Width - 120, page.Y + 96);
        if (screen.Who == "doina") PressedFlower(corner);
        else SunSketch(corner);

        // ---- The page's words, a line to a rule
        int row = 0;
        foreach (string part in Wrap(ProfessorsNotes.PageOf(screen.Who, screen.Page), NotesTextWidth, NotesTextSize, NotesTextWeight))
        {
            if (row >= NotesRows) break;
            float rule = firstRule + (row + 1) * NotebookRule;
            UiFonts.DrawCentered(part, textX, rule - 24, NotesTextSize, NotesInk, NotesTextWeight);
            row++;
        }

        // ---- Which page, between arrows where there are more
        string where = $"{screen.Page + 1} / {screen.Count}";
        float cx = page.X + page.Width / 2f + 84, cy = page.Y + page.Height - 40;
        UiFonts.DrawCentered(where, cx - UiFonts.Measure(where, 28, UiWeight.Black) / 2f, cy, 28, Muted, UiWeight.Black);
        if (screen.Page > 0) UiIcons.ArrowH(new Vector2(cx - 90, cy), 18, -1, Selection);
        if (screen.Page < screen.Count - 1) UiIcons.ArrowH(new Vector2(cx + 90, cy), 18, 1, Selection);
    }

    /// <summary>Doina's pressed flower: a stem and five pale petals round a yellow eye, flattened on the page.</summary>
    private static void PressedFlower(Vector2 at)
    {
        var stem = new Color(104, 132, 78, 255);
        UiShapes.Line(at + new Vector2(0, 10), at + new Vector2(-18, 66), 4, stem);
        UiShapes.Line(at + new Vector2(-10, 40), at + new Vector2(-30, 32), 3, stem);
        for (int i = 0; i < 5; i++)
        {
            float a = i * MathF.Tau / 5f - MathF.PI / 2f;
            UiShapes.Circle(at + new Vector2(MathF.Cos(a), MathF.Sin(a)) * 15, 11, new Color(214, 196, 226, 255));
        }
        UiShapes.Circle(at, 8, new Color(232, 196, 84, 255));
    }

    /// <summary>Ilie's sketch of the sun through the filter: a ring in pencil and its spots counted in two groups.</summary>
    private static void SunSketch(Vector2 at)
    {
        var pencil = new Color(120, 120, 128, 255);
        UiShapes.Ring(at, 38, 3, pencil);
        foreach (var spot in new[] { new Vector2(-16, -6), new Vector2(-10, -12), new Vector2(-20, 4), new Vector2(12, 10), new Vector2(18, 4) })
            UiShapes.Circle(at + spot, 3.5f, pencil);
    }
}
