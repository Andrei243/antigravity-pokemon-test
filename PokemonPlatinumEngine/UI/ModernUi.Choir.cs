using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>Lavinia's choir on its screen (plan 46 · CP24, its second sitting; style guide, "The choir"): flat, drawn with the kit.</summary>
internal static partial class ModernUi
{
    private static readonly Color ChoirHall = new(28, 22, 34, 255);
    private static readonly Color ChoirCurtain = new(150, 28, 40, 255);
    private static readonly Color ChoirFold = new(112, 18, 30, 255);
    private static readonly Color ChoirBoards = new(96, 62, 40, 255);
    private static readonly Color ChoirSeam = new(74, 46, 30, 255);
    private static readonly Color ChoirGold = new(234, 186, 74, 255);
    private static readonly Color ChoirMissRed = new(196, 46, 44, 255);

    /// <summary>Pixels of the staves to a beat, where the baton's line stands across them, and the staves' gap.</summary>
    private const float ChoirBeatWidth = 200f, ChoirLineX = 480f, ChoirStaffGap = 120f;

    private static Color VoiceColour(ChoirVoice voice) => voice switch
    {
        ChoirVoice.Low => new Color(88, 112, 204, 255),
        ChoirVoice.Middle => new Color(98, 168, 92, 255),
        _ => new Color(222, 146, 56, 255)
    };

    /// <summary>A voice's staff: the high on top, the low at the bottom.</summary>
    private static float StaffY(int sh, ChoirVoice voice) => sh / 2f + ((int)ChoirVoice.Middle - (int)voice) * ChoirStaffGap;

    public static void DrawChoir(int sw, int sh, ChoirScreen screen)
    {
        if (screen.Song is not { } song) return;
        // The hall, the curtains at both sides and the stage's boards
        var (x, y, w, h) = Canvas2D.Bled(sw, sh);
        Raylib.DrawRectangle(x, y, w, h, ChoirHall);
        Raylib.DrawRectangle(x, sh - 220, w, 220 + (y + h - sh), ChoirBoards);
        for (int bx = x - (x % 120); bx < x + w; bx += 120) Raylib.DrawRectangle(bx, sh - 220, 4, 220 + (y + h - sh), ChoirSeam);
        // (The bled canvas may reach past the picture's sides: each curtain runs from its edge of the canvas to 140 in)
        foreach (bool leftSide in new[] { true, false })
        {
            int left = leftSide ? x : sw - 140, width = leftSide ? 140 - x : x + w - (sw - 140);
            Raylib.DrawRectangle(left, y, width, h, ChoirCurtain);
            for (int fx = left + 20; fx < left + width; fx += 40) Raylib.DrawRectangle(fx, y, 6, h, ChoirFold);
            UiShapes.Circle(new(leftSide ? 120 : sw - 120, sh - 240), 14, ChoirGold);
        }

        // The staves, each with its voice's arrow at the left
        foreach (var voice in new[] { ChoirVoice.High, ChoirVoice.Middle, ChoirVoice.Low })
        {
            float sy = StaffY(sh, voice);
            UiShapes.Line(new(180, sy), new(sw - 180, sy), 4, ChoirGold);
            var at = new Vector2(230, sy);
            UiShapes.Circle(at, 34, VoiceColour(voice));
            ChoirArrow(at, voice, Color.White, 0.8f);
        }

        // The baton's line and the entries coming to it from the right
        float top = StaffY(sh, ChoirVoice.High), bottom = StaffY(sh, ChoirVoice.Low);
        UiShapes.Line(new(ChoirLineX, top - 70), new(ChoirLineX, bottom + 70), 6, Color.White);
        double beatsNow = song.Frame / ChoirSong.FramesPerBeat - ChoirSong.CountIn;
        for (int b = 0; b < ChoirSong.Beats; b++)
        {
            float px = ChoirLineX + (float)((b - beatsNow) * ChoirBeatWidth);
            if (px < 160 || px > sw - 160) continue;
            if (song.Song[b] is not { } voice)
            {
                // A rest: the breath mark over the top staff
                var mark = new Vector2(px, top - 70);
                UiShapes.Circle(mark, 8, Color.White);
                UiShapes.Line(mark + new Vector2(4, 4), mark + new Vector2(-4, 18), 5, Color.White);
                continue;
            }
            var fill = song.Marks[b] switch { ChoirMark.Hit => Green, ChoirMark.Missed => Rule, _ => VoiceColour(voice) };
            var at = new Vector2(px, StaffY(sh, voice));
            UiShapes.Line(at + new Vector2(40, 0), at + new Vector2(40, -86), 8, fill);
            UiShapes.Circle(at, 44, fill);
            UiShapes.Ring(at, 44, 6, Color.White);
        }
        // The flash of the entry just marked, at the line
        if (screen.SinceMark < 0.3f)
        {
            byte a = Fade(screen.SinceMark, 0.3f);
            UiShapes.Ring(new(ChoirLineX, StaffY(sh, screen.LastVoice)), 52 + screen.SinceMark * 120f, 8,
                (screen.LastMark == ChoirMark.Hit ? Green : ChoirMissRed) with { A = a });
        }

        // The chorus along the boards: a voice's three rise as one of its entries is cued
        for (int i = 0; i < 9; i++)
        {
            var voice = (ChoirVoice)(i / 3);
            bool rising = screen.SinceMark < 0.3f && screen.LastMark == ChoirMark.Hit && screen.LastVoice == voice;
            float cx = sw / 2f + (i - 4) * 120f, foot = sh - 60 - (rising ? 10 : 0);
            var colour = VoiceColour(voice);
            UiShapes.Triangle(new(cx, foot - 64), new(cx - 34, foot), new(cx + 34, foot), colour, 8f);
            UiShapes.Circle(new(cx, foot - 78), 26, colour);
        }

        // Lavinia's count-in, in the beats before the first entry
        if (screen.Phase == ChoirPhase.Singing && beatsNow < 0)
        {
            string count = ((int)Math.Floor(-beatsNow) + 1).ToString();
            UiFonts.Draw(count, sw / 2f - UiFonts.Measure(count, 96, UiWeight.Black) / 2f, top - 230, 96, Color.White, UiWeight.Black);
        }

        // The card: entries cued against those wanted
        var card = new Rectangle(32, 28, 460, 110);
        Panel(card, 24);
        UiFonts.Draw(Text.Of("choir.title"), card.X + 28, card.Y + 14, 34, Ink, UiWeight.Black);
        Label(Text.Of("choir.inTime"), card.X + 28, card.Y + 66);
        string tally = Text.Of("choir.tally", ("hits", song.Hits.ToString()), ("needed", ChoirSong.ToPass.ToString()));
        UiFonts.Draw(tally, card.X + 200, card.Y + 60, 30, song.Hits >= ChoirSong.ToPass ? Green : Ink, UiWeight.Black);

        switch (screen.Phase)
        {
            case ChoirPhase.Brief:
            {
                Dim(sw, sh, 120);
                var r = new Rectangle(sw / 2f - 560, sh / 2f - 250, 1120, 500);
                Panel(r, 36);
                UiFonts.Draw(Text.Of("choir.title"), r.X + 56, r.Y + 44, 44, Ink, UiWeight.Black);
                float ax = r.X + 110;
                foreach (var voice in new[] { ChoirVoice.Low, ChoirVoice.Middle, ChoirVoice.High })
                {
                    var at = new Vector2(ax, r.Y + 170);
                    UiShapes.Circle(at, 40, VoiceColour(voice));
                    ChoirArrow(at, voice, Color.White, 0.7f);
                    ax += 110;
                }
                float ly = r.Y + 250;
                foreach (var key in new[] { "choir.how.voices", "choir.how.beat", "choir.how.pass" })
                {
                    UiFonts.Draw(Text.Of(key, ("needed", ChoirSong.ToPass.ToString()), ("cues", ChoirSong.Cues.ToString())), r.X + 56, ly, 30, Muted, UiWeight.Bold);
                    ly += 50;
                }
                Hints(sw - 32, 32, Hint("shared.keys.z", "choir.start"), Hint("shared.keys.x", "shared.hints.back"));
                break;
            }
            case ChoirPhase.Singing:
                Hints(sw - 32, 32, Hint("shared.keys.x", "choir.giveUp"));
                break;
            case ChoirPhase.Over:
            {
                Dim(sw, sh, 120);
                var r = new Rectangle(sw / 2f - 450, sh - 330, 900, 260);
                Panel(r, 36);
                string title = Text.Of(screen.Passed ? "choir.passed" : "choir.failed");
                UiFonts.Draw(title, sw / 2f - UiFonts.Measure(title, 56, UiWeight.Black) / 2f, r.Y + 56, 56, screen.Passed ? Green : Muted, UiWeight.Black);
                string line = Text.Of(screen.Passed ? "choir.passedLine" : "choir.failedLine", ("hits", song.Hits.ToString()), ("needed", ChoirSong.ToPass.ToString()));
                UiFonts.Draw(line, sw / 2f - UiFonts.Measure(line, 30, UiWeight.Bold) / 2f, r.Y + 158, 30, Ink, UiWeight.Bold);
                if (screen.PhaseTime >= ChoirScreen.EndHold) Hints(sw - 32, 32, Hint("shared.keys.z", "choir.goOn"));
                break;
            }
        }
    }

    /// <summary>A voice's arrow: left for the low voices, up for the middle, right for the high.</summary>
    private static void ChoirArrow(Vector2 at, ChoirVoice voice, Color color, float scale = 1f)
    {
        var dir = voice switch
        {
            ChoirVoice.Low => new Vector2(-1, 0),
            ChoirVoice.Middle => new Vector2(0, -1),
            _ => new Vector2(1, 0)
        };
        var side = new Vector2(-dir.Y, dir.X);
        float s = 30f * scale;
        UiShapes.Triangle(at + dir * s, at - dir * s * 0.2f + side * s * 0.8f, at - dir * s * 0.2f - side * s * 0.8f, color, 3f);
        UiShapes.Line(at - dir * s * 0.2f, at - dir * s * 0.9f, 12f * scale, color);
    }
}
