using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>Toma's căluș on its screen (plan 46 · CP23, its second sitting; style guide, "The căluș"): flat, drawn with the kit.</summary>
internal static partial class ModernUi
{
    private static readonly Color CalusFloor = new(132, 92, 60, 255);
    private static readonly Color CalusFloorDark = new(104, 70, 44, 255);
    private static readonly Color CalusRed = new(196, 46, 44, 255);
    private static readonly Color CalusWhite = new(246, 240, 226, 255);
    private static readonly Color CalusGold = new(234, 186, 74, 255);

    /// <summary>Pixels of the track to a beat, and where the beat's line stands across it.</summary>
    private const float CalusBeatWidth = 220f, CalusLineX = 480f;

    public static void DrawCalus(int sw, int sh, CalusScreen screen)
    {
        if (screen.Dance is not { } dance) return;
        // The floor: boards of the barn, a band of red and white embroidery across its middle
        var (x, y, w, h) = Canvas2D.Bled(sw, sh);
        Raylib.DrawRectangle(x, y, w, h, CalusFloor);
        for (int bx = x - (x % 120); bx < x + w; bx += 120) Raylib.DrawRectangle(bx, y, 4, h, CalusFloorDark);
        float trackY = sh / 2f;
        Raylib.DrawRectangle(x, (int)(trackY - 110), w, 220, CalusWhite);
        for (int bx = x; bx < x + w; bx += 48)
        {
            UiShapes.Triangle(new(bx, trackY - 110), new(bx + 24, trackY - 92), new(bx + 48, trackY - 110), CalusRed);
            UiShapes.Triangle(new(bx, trackY + 110), new(bx + 48, trackY + 110), new(bx + 24, trackY + 92), CalusRed);
        }

        // The beat's line and the steps coming to it from the right
        UiShapes.Line(new(CalusLineX, trackY - 84), new(CalusLineX, trackY + 84), 8, CalusGold);
        double beatsNow = dance.Frame / CalusDance.FramesPerBeat - CalusDance.CountIn;
        for (int b = 0; b < CalusDance.Beats; b++)
        {
            float px = CalusLineX + (float)((b - beatsNow) * CalusBeatWidth);
            if (px < -80 || px > sw + 80) continue;
            var mark = dance.Marks[b];
            var fill = mark switch { CalusMark.Hit => Green, CalusMark.Missed => Rule, _ => CalusRed };
            var at = new Vector2(px, trackY);
            UiShapes.Circle(at, 56, fill);
            UiShapes.Ring(at, 56, 6, Color.White);
            CalusArrow(at, dance.Figure[b], Color.White);
        }
        // The flash of the step just marked, at the line
        if (screen.SinceMark < 0.3f)
        {
            byte a = Fade(screen.SinceMark, 0.3f);
            UiShapes.Ring(new(CalusLineX, trackY), 64 + screen.SinceMark * 120f, 8, (screen.LastMark == CalusMark.Hit ? Green : CalusRed) with { A = a });
        }

        // Toma's count-in, in the beats before the first step
        if (screen.Phase == CalusPhase.Dancing && beatsNow < 0)
        {
            string count = ((int)Math.Floor(-beatsNow) + 1).ToString();
            UiFonts.Draw(count, sw / 2f - UiFonts.Measure(count, 96, UiWeight.Black) / 2f, trackY - 260, 96, CalusWhite, UiWeight.Black);
        }

        // The card: steps danced against those wanted
        var card = new Rectangle(32, 28, 460, 110);
        Panel(card, 24);
        UiFonts.Draw(Text.Of("calus.title"), card.X + 28, card.Y + 14, 34, Ink, UiWeight.Black);
        Label(Text.Of("calus.danced"), card.X + 28, card.Y + 66);
        string tally = Text.Of("calus.tally", ("hits", dance.Hits.ToString()), ("needed", CalusDance.ToPass.ToString()));
        UiFonts.Draw(tally, card.X + 200, card.Y + 60, 30, dance.Hits >= CalusDance.ToPass ? Green : Ink, UiWeight.Black);

        switch (screen.Phase)
        {
            case CalusPhase.Brief:
            {
                Dim(sw, sh, 120);
                var r = new Rectangle(sw / 2f - 560, sh / 2f - 250, 1120, 500);
                Panel(r, 36);
                UiFonts.Draw(Text.Of("calus.title"), r.X + 56, r.Y + 44, 44, Ink, UiWeight.Black);
                float ax = r.X + 110;
                foreach (var step in new[] { CalusStep.Left, CalusStep.Right, CalusStep.Leap, CalusStep.Click })
                {
                    var at = new Vector2(ax, r.Y + 170);
                    UiShapes.Circle(at, 40, CalusRed);
                    CalusArrow(at, step, Color.White, 0.7f);
                    ax += 110;
                }
                float ly = r.Y + 250;
                foreach (var key in new[] { "calus.how.steps", "calus.how.beat", "calus.how.pass" })
                {
                    UiFonts.Draw(Text.Of(key, ("needed", CalusDance.ToPass.ToString()), ("beats", CalusDance.Beats.ToString())), r.X + 56, ly, 30, Muted, UiWeight.Bold);
                    ly += 50;
                }
                Hints(sw - 32, 32, Hint("shared.keys.z", "calus.start"), Hint("shared.keys.x", "shared.hints.back"));
                break;
            }
            case CalusPhase.Dancing:
                Hints(sw - 32, 32, Hint("shared.keys.x", "calus.giveUp"));
                break;
            case CalusPhase.Over:
            {
                Dim(sw, sh, 120);
                var r = new Rectangle(sw / 2f - 450, sh - 330, 900, 260);
                Panel(r, 36);
                string title = Text.Of(screen.Passed ? "calus.passed" : "calus.failed");
                UiFonts.Draw(title, sw / 2f - UiFonts.Measure(title, 56, UiWeight.Black) / 2f, r.Y + 56, 56, screen.Passed ? Green : Muted, UiWeight.Black);
                string line = Text.Of(screen.Passed ? "calus.passedLine" : "calus.failedLine", ("hits", dance.Hits.ToString()), ("needed", CalusDance.ToPass.ToString()));
                UiFonts.Draw(line, sw / 2f - UiFonts.Measure(line, 30, UiWeight.Bold) / 2f, r.Y + 158, 30, Ink, UiWeight.Bold);
                if (screen.PhaseTime >= CalusScreen.EndHold) Hints(sw - 32, 32, Hint("shared.keys.z", "calus.goOn"));
                break;
            }
        }
    }

    /// <summary>A step's arrow: left and right stamps, a leap up, a click down.</summary>
    private static void CalusArrow(Vector2 at, CalusStep step, Color color, float scale = 1f)
    {
        var dir = step switch
        {
            CalusStep.Left => new Vector2(-1, 0),
            CalusStep.Right => new Vector2(1, 0),
            CalusStep.Leap => new Vector2(0, -1),
            _ => new Vector2(0, 1)
        };
        var side = new Vector2(-dir.Y, dir.X);
        float s = 30f * scale;
        UiShapes.Triangle(at + dir * s, at - dir * s * 0.2f + side * s * 0.8f, at - dir * s * 0.2f - side * s * 0.8f, color, 3f);
        UiShapes.Line(at - dir * s * 0.2f, at - dir * s * 0.9f, 12f * scale, color);
    }
}
