using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>A café's card (plan 43 · LF9; style guide, "Menu screens", "The café's card").</summary>
internal static partial class ModernUi
{
    /// <summary>The card's own warm cream and its stamps' coffee brown.</summary>
    private static readonly Color CafeCardPaper = new(250, 242, 226, 255), CafeStampInk = new(150, 92, 58, 255);

    /// <summary>The card: the café's name over two rows of five stamps, those given filled, and the gift's line under them.</summary>
    public static void DrawCafeCard(int sw, int sh, CafeCardScreen screen)
    {
        Backdrop(sw, sh);
        string cafe = screen.Cafe;
        ScreenTitle(Text.Of("cafe.card.heading"));
        Hints(sw - Margin, 44, Hint("shared.keys.x", "cafe.card.back"));

        var card = new Rectangle(sw / 2f - 520, ContentTop + 80, 1040, 600);
        UiShapes.Fill(new Rectangle(card.X - 6, card.Y - 6, card.Width + 12, card.Height + 12), 40, CafeStampInk);
        UiShapes.Fill(card, 34, CafeCardPaper);
        Middle(Text.Of($"cafe.name.{cafe}"), card.X + card.Width / 2f, card.Y + 80, 52, Ink, UiWeight.Black);
        Middle(Text.Of("cafe.card.count", ("n", screen.Stamps), ("of", CafeCards.Full)), card.X + card.Width / 2f, card.Y + 144, 30, Muted, UiWeight.Bold);

        for (int i = 0; i < CafeCards.Full; i++)
        {
            var at = new Vector2(card.X + 160 + i % 5 * 180, card.Y + 270 + i / 5 * 170);
            if (i < screen.Stamps)
            {
                UiShapes.Circle(at, 62, CafeStampInk);
                UiShapes.Circle(at, 26, CafeCardPaper);
                UiShapes.Circle(at, 14, CafeStampInk);
            }
            else UiShapes.Ring(at, 62, 5, new Color(214, 196, 170, 255));
        }

        string line = screen.Gifted ? Text.Of("cafe.card.gifted") : Text.Of("cafe.card.toGo", ("n", CafeCards.Full - screen.Stamps));
        Middle(line, card.X + card.Width / 2f, card.Y + card.Height - 56, 30, Ink, UiWeight.Bold);
    }

    /// <summary>Text centred on a point both ways.</summary>
    private static void Middle(string text, float x, float y, float size, Color colour, UiWeight weight) =>
        UiFonts.DrawCentered(text, x - UiFonts.Measure(text, size, weight) / 2f, y, size, colour, weight);
}
