using System;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models.Cabinets;
using PokemonPlatinumEngine.UI.Kit;
using Raylib_cs;

namespace PokemonPlatinumEngine.UI;

/// <summary>The arcade's pinball table on screen (plan 42 · PS10; style guide, "The pinball table"). Every shape is ours.</summary>
internal static partial class ModernUi
{
    private const float PinScale = 1.4f, PinLeft = 590, PinTop = 24;

    private static Vector2 PinAt(Vector2 p, float dy) => new(PinLeft + p.X * PinScale, PinTop + dy + p.Y * PinScale);

    public static void DrawPinball(int sw, int sh, PinballScreen screen, float appear)
    {
        var table = screen.Table;
        if (table == null) return;
        ArcadeBack(sw, sh, screen.Age);
        float drop = (1f - UiMotion.EaseOut(appear)) * 60f;

        var sheet = new Rectangle(PinLeft - 12, PinTop - 4 + drop, Pinball.Width * PinScale + 24, Pinball.Height * PinScale + 8);
        UiShapes.Shadow(sheet, 28, 24, new Vector2(0, 10), ShadowColor);
        UiShapes.Shape(sheet, 28, ArcadeBottom, ArcadeBottom, ArcadeCyan, 5);

        // The walls and the lamps under the lanes
        foreach (var w in Pinball.Walls) UiShapes.Line(PinAt(w.A, drop), PinAt(w.B, drop), 8, ArcadeCyan);
        for (int i = 0; i < Pinball.Lanes.Count; i++)
        {
            int lit = table.LaneLit(i);
            var lamp = lit >= Pinball.LaneFull ? Gold : Lighter(ArcadeFill, 0.3f * lit);
            UiShapes.Circle(PinAt(Pinball.Lanes[i], drop), 22, lamp);
        }
        // The spinner turns by what is left of its spin
        Vector2 sa = PinAt(Pinball.Spinner.A, drop), sb = PinAt(Pinball.Spinner.B, drop);
        float lift = MathF.Sin(screen.Age * 30f) * Math.Min(14f, table.Spin * 4f);
        UiShapes.Line(sa + new Vector2(0, lift), sb - new Vector2(0, lift), 6, ArcadeMagenta);

        for (int i = 0; i < Pinball.Bumpers.Count; i++)
        {
            var b = Pinball.Bumpers[i];
            var at = PinAt(b.At, drop);
            UiShapes.Circle(at, b.Radius * PinScale + 4, Color.White);
            UiShapes.Circle(at, b.Radius * PinScale, table.BumperAge[i] < 10 ? Color.White : ArcadeMagenta);
        }

        var target = PinAt(Pinball.Target.At, drop);
        if (table.Shown is { } shown)
        {
            float pulse = 1f + 0.08f * MathF.Sin(screen.Age * 8f);
            UiShapes.Circle(target, (Pinball.Target.Radius + 10) * PinScale * pulse, Gold);
            UiShapes.Circle(target, Pinball.Target.Radius * PinScale, ArcadeFill);
            var icon = PixelArtGenerator.GetPokemonIcon(shown);
            Raylib.DrawTexturePro(icon, new Rectangle(0, 0, icon.Width, icon.Height),
                new Rectangle(MathF.Round(target.X - icon.Width), MathF.Round(target.Y - icon.Height), icon.Width * 2, icon.Height * 2),
                Vector2.Zero, 0f, Color.White);
        }
        else
        {
            UiShapes.Circle(target, Pinball.Target.Radius * PinScale, ArcadeCyan);
            UiShapes.Circle(target, (Pinball.Target.Radius - 7) * PinScale, ArcadeFill);
        }

        DrawFlipper(Pinball.LeftPivot, table.LeftAngle, false, drop);
        DrawFlipper(Pinball.RightPivot, table.RightAngle, true, drop);

        if (!table.Over)
        {
            var ball = PinAt(table.Position, drop);
            UiShapes.Circle(ball, Pinball.BallRadius * PinScale, new Color(196, 204, 214, 255));
            UiShapes.Circle(ball - new Vector2(4, 4), 4, Color.White);
        }

        // ---- the panels
        var left = new Rectangle(80, 150 + drop, 440, 500);
        Panel(left, 30, border: 6, frame: ArcadeCyan);
        Label(Text.Of("cabinet.pinball.score"), left.X + 36, left.Y + 30);
        UiFonts.DrawDisplay(table.Score.ToString("N0"), left.X + 36, left.Y + 58, 88, 0, Ink);
        Label(Text.Of("cabinet.pinball.best"), left.X + 36, left.Y + 180);
        UiFonts.Draw(Math.Max(screen.Best, table.Score).ToString("N0"), left.X + 36, left.Y + 208, 40, Darker(ArcadeMagenta, 0.2f), UiWeight.Black);
        Label(Text.Of("cabinet.pinball.balls"), left.X + 36, left.Y + 286);
        for (int i = 0; i < table.BallsLeft; i++)
            UiShapes.Circle(new Vector2(left.X + 56 + i * 44, left.Y + 340), 15, new Color(160, 170, 184, 255));
        Label(Text.Of("cabinet.pinball.lanes"), left.X + 36, left.Y + 386);
        for (int i = 0; i < Pinball.Lanes.Count; i++)
            UiFonts.Draw($"{table.LaneLit(i)} / {Pinball.LaneFull}", left.X + 36 + i * 132, left.Y + 414, 40, Ink, UiWeight.Black);

        var right = new Rectangle(1330, 150 + drop, 500, 360);
        Panel(right, 30, border: 6, frame: ArcadeCyan);
        Label(Text.Of("cabinet.pinball.target"), right.X + 36, right.Y + 30);
        if (table.Shown is { } species)
        {
            var sprite = PixelArtGenerator.GetPokemonSprite(species, false);
            Raylib.DrawTexturePro(sprite, new Rectangle(0, 0, sprite.Width, sprite.Height),
                new Rectangle(right.X + 140, right.Y + 54, 220, 220), Vector2.Zero, 0f, Color.White);
            UiFonts.Draw(LocalNames.Species(species), right.X + 36, right.Y + 268, 40, Ink, UiWeight.Black);
            UiFonts.Draw(Text.Of("cabinet.pinball.reward", ("points", Pinball.BonusScore.ToString("N0"))), right.X + 36, right.Y + 316,
                26, Darker(ArcadeMagenta, 0.2f), UiWeight.ExtraBold);
        }
        else DrawWrapped(Text.Of("cabinet.pinball.light"), right.X + 36, right.Y + 100, right.Width - 72, 34, Ink, 44, UiWeight.Bold);

        var line = new Rectangle(80, 680 + drop, 440, 190);
        UiShapes.Fill(line, 22, new Color(14, 10, 34, 230));
        DrawWrapped(screen.Line, line.X + 24, line.Y + 20, line.Width - 48, 28, Color.White, 36, UiWeight.ExtraBold);
        if (screen.Phase == PinballPhase.Result)
            Hints(sw - Margin, CabinetHintTop, Hint("shared.keys.z", "shared.hints.leave"));
        else
            Hints(sw - Margin, CabinetHintTop, Hint("shared.keys.arrows", "cabinet.pinball.hint.flippers"),
                Hint("shared.keys.z", "cabinet.pinball.hint.plunger"), Hint("shared.keys.esc", "cabinet.hint.quit"));

        switch (screen.Phase)
        {
            case PinballPhase.Intro:
                Prompt(sw, sh, Text.Of("cabinet.pinball.ask.title"), Text.Of("cabinet.pinball.ask.body", ("balls", Pinball.Balls)),
                    new[] { (Text.Of("cabinet.ask.play"), Green), (Text.Of("cabinet.ask.leave"), Blue) }, screen.Choice);
                break;
            case PinballPhase.ConfirmQuit:
                Prompt(sw, sh, Text.Of("cabinet.quitAsk.title"), Text.Of("cabinet.quitAsk.body"),
                    new[] { (Text.Of("cabinet.quitAsk.yes"), Red), (Text.Of("cabinet.quitAsk.no"), Blue) }, screen.Choice);
                break;
        }
    }

    private static void DrawFlipper(Vector2 pivot, float angle, bool right, float dy)
    {
        var a = PinAt(pivot, dy);
        var b = PinAt(Pinball.Tip(pivot, angle, right), dy);
        UiShapes.Line(a, b, Pinball.FlipperRadius * 2 * PinScale, Gold);
        UiShapes.Circle(a, Pinball.FlipperRadius * PinScale + 3, Gold);
        UiShapes.Circle(b, Pinball.FlipperRadius * PinScale, Gold);
        UiShapes.Circle(a, 4, Darker(Gold, 0.4f));
    }
}
