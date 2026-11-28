using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

// Hisui's battle styles on screen (plan 23 · Z19; style guide, "Battle panels", "The STYLE button"): the item button of a
// battle that offers the styles, the style it would use and its key, and the mastered moves' gold diamonds on their cards.
internal static partial class ModernUi
{
    /// <summary>The STYLE button's colours: the strong style's ember, the agile style's teal (our own, from the style guide).</summary>
    private static readonly Color StrongTop = new(206, 74, 40, 255), StrongBottom = new(150, 40, 24, 255), StrongGlow = new(255, 170, 90, 255),
        AgileTop = new(46, 176, 170, 255), AgileBottom = new(24, 112, 120, 255), AgileGlow = new(150, 236, 224, 255),
        MasteredGold = new(240, 196, 60, 255);

    /// <summary>The style the STYLE button shows (None while unarmed); null where no style can be used.</summary>
    public static MoveStyle? StyleButtonOf(BattleEngine battle) => battle.CanStyleNow ? battle.StyleArmed : null;

    /// <summary>A mastered move's gold diamond at the left of its card's PP, in a battle that offers the styles.</summary>
    private static void MasteredMark(BattleEngine battle, Move move, Rectangle card, float ppWidth)
    {
        if (!battle.StylesOffered || !move.Mastered) return;
        var at = new Vector2(card.X + card.Width - 52 - ppWidth - UiFonts.Measure(Text.Of("summary.pp"), 18, UiWeight.ExtraBold) - 10, card.Y + card.Height / 2f);
        UiShapes.Triangle(at + new Vector2(0, -7), at + new Vector2(-6, 0), at + new Vector2(6, 0), MasteredGold);
        UiShapes.Triangle(at + new Vector2(-6, 0), at + new Vector2(0, 7), at + new Vector2(6, 0), Darker(MasteredGold, 0.2f));
    }

    /// <summary>The STYLE button: of the item button's shape and place, its mark, its word and its key; lit in the style's colours while armed.</summary>
    private static void StyleButton(BattleEngine battle)
    {
        if (StyleButtonOf(battle) is not { } style) return;
        bool armed = style != MoveStyle.None;
        string word = Text.Of(style switch
        {
            MoveStyle.Strong => "battle.style.nameStrong",
            MoveStyle.Agile => "battle.style.nameAgile",
            _ => "battle.style.nameNone"
        });
        string key = Text.Of("shared.keys.c");
        float wordWidth = UiFonts.Measure(word, 26, UiWeight.Black);
        float keyWidth = Math.Max(34f, UiFonts.Measure(key, 22, UiWeight.Black) + 18f);
        float width = 72 + wordWidth + 18 + keyWidth + 14;
        var r = new Rectangle(1216 - width, 772, width, 62);
        Color top = style == MoveStyle.Agile ? AgileTop : StrongTop, bottom = style == MoveStyle.Agile ? AgileBottom : StrongBottom;
        if (armed)
        {
            UiShapes.Shadow(r, 31, 24, Vector2.Zero, (style == MoveStyle.Agile ? AgileGlow : StrongGlow) with { A = 170 });
            UiShapes.Shape(r, 31, top, bottom, Darker(bottom, 0.3f), 3f);
        }
        else
        {
            UiShapes.Shadow(r, 31, 14, new Vector2(0, 6), ShadowColor);
            UiShapes.Shape(r, 31, PanelTop, PanelBottom, Frame, 3f);
        }
        var disc = new Vector2(r.X + 37, r.Y + 31);
        UiShapes.Circle(disc, 25, armed ? Color.White : new Color(232, 236, 246, 255));
        if (style == MoveStyle.Agile)
        {
            // Three slanted speed strokes
            for (int i = 0; i < 3; i++)
            {
                var a = disc + new Vector2(-12 + i * 8, 12);
                var b = disc + new Vector2(-2 + i * 8, -12);
                UiShapes.Line(a, b, 4.5f, AgileTop);
            }
        }
        else
        {
            // A fist: three stacked rounded bars on a short wrist (the plain button shows the strong style's mark)
            for (int i = 0; i < 3; i++)
                UiShapes.Shape(new Rectangle(disc.X - 12, disc.Y - 14 + i * 7, 24, 6), 3f, StrongTop, StrongBottom);
            UiShapes.Shape(new Rectangle(disc.X - 6, disc.Y + 7, 12, 8), 2f, StrongBottom, Darker(StrongBottom, 0.2f));
        }
        UiFonts.DrawCentered(word, r.X + 72, r.Y + 31, 26, armed ? Color.White : Ink, UiWeight.Black);
        var pill = new Rectangle(r.X + r.Width - 14 - keyWidth, r.Y + 14, keyWidth, 34);
        UiShapes.Shape(pill, 17, armed ? Darker(bottom, 0.2f) : Frame, armed ? Darker(bottom, 0.35f) : Darker(Frame, 0.15f));
        float kw = UiFonts.Measure(key, 22, UiWeight.Black);
        UiFonts.DrawCentered(key, pill.X + (pill.Width - kw) / 2f, pill.Y + 17, 22, Color.White, UiWeight.Black);
    }
}
