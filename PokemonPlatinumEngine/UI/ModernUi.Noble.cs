using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

// A frenzied Noble's fight over the field (plan 23 · Z19; style guide, "Field menus and notices", "A Noble's frenzy"):
// a panel at the bottom's middle (the Noble stands north of the player, toward the top of the picture) with the Noble's name, its frenzy as a bar from gold to red, the balms left, the strikes
// taken as pips, STUNNED while it reels, and the key's hint under it.
internal static partial class ModernUi
{
    private static readonly Color FrenzyGold = new(255, 196, 70, 255), FrenzyRed = new(220, 56, 40, 255), FrenzyTrack = new(214, 220, 232, 255);

    public static void NobleGauge(int sw, int sh, string name, int frenzy, int full, int balms, int strikes, int strikesToLose, bool stunned, string hint)
    {
        const float width = 640, height = 132;
        var r = new Rectangle((sw - width) / 2f, sh - 28 - height, width, height);
        Panel(r, 24);
        UiFonts.Draw(name.ToUpperInvariant(), r.X + 28, r.Y + 16, 30, Ink, UiWeight.Black);
        if (stunned)
        {
            string word = Text.Of("noble.stunned");
            float ww = UiFonts.Measure(word, 22, UiWeight.Black) + 28;
            var pill = new Rectangle(r.X + 40 + UiFonts.Measure(name.ToUpperInvariant(), 30, UiWeight.Black), r.Y + 18, ww, 32);
            UiShapes.Shape(pill, 16, FrenzyGold, Darker(FrenzyGold, 0.2f));
            UiFonts.DrawCentered(word, pill.X + 14, pill.Y + 16, 22, Ink, UiWeight.Black);
        }
        // The balms left and the strikes taken, at the right
        string balmText = Text.Of("noble.balms", ("count", balms));
        float bw = UiFonts.Measure(balmText, 22, UiWeight.Black);
        UiFonts.Draw(balmText, r.X + width - 28 - bw, r.Y + 20, 22, balms <= 5 ? Red : Ink, UiWeight.Black);
        for (int i = 0; i < strikesToLose; i++)
        {
            var c = new Vector2(r.X + width - 36 - i * 26, r.Y + 64);
            UiShapes.Circle(c, 9, i < strikes ? Red : FrenzyTrack);
        }
        // The frenzy's bar
        var track = new Rectangle(r.X + 28, r.Y + 56, width - 28 - 120, 18);
        UiShapes.Shape(track, 9, FrenzyTrack, Darker(FrenzyTrack, 0.08f));
        float share = full <= 0 ? 0f : Math.Clamp(frenzy / (float)full, 0f, 1f);
        if (share > 0f)
        {
            var colour = new Color(
                (byte)(FrenzyGold.R + (FrenzyRed.R - FrenzyGold.R) * share),
                (byte)(FrenzyGold.G + (FrenzyRed.G - FrenzyGold.G) * share),
                (byte)(FrenzyGold.B + (FrenzyRed.B - FrenzyGold.B) * share), (byte)255);
            UiShapes.Shape(new Rectangle(track.X, track.Y, Math.Max(18f, track.Width * share), track.Height), 9, Lighter(colour, 0.1f), Darker(colour, 0.1f));
        }
        UiFonts.Draw(hint, r.X + 28, r.Y + 90, 20, Muted, UiWeight.Bold);
    }
}
