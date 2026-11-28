using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>The body between kits (plan 30; style guide, "Grown characters", "The body between kits").</summary>
internal static partial class ModernUi
{
    /// <summary>Where the figure's feet stand, and how tall its picture is drawn (the picture's 2.2 tiles).</summary>
    public const float KitCrossingFeet = 840f, KitCrossingPictureHeight = 900f;

    public static void DrawKitCrossing(int sw, int sh, KitCrossingScreen screen, KitCrossingLook look, Texture2D? picture)
    {
        // The evolution scene's stage: its floor's pool of light lies 300 under the middle, so the middle is 300 over the feet
        var c = new Vector2(sw / 2f, KitCrossingFeet - 300f);
        EvolutionStage(sw, sh, c, screen.Time, look.Glow);
        EvolutionMotes(c, screen.Time, look.Aura * 0.8f, screen.Phase == KitCrossingPhase.Reveal ? Math.Clamp(1f - look.White / KitCrossingScreen.FullWhite, 0f, 1f) : 0f);
        if (picture is { } p)
        {
            float h = KitCrossingPictureHeight, w = h * p.Width / p.Height;
            // The picture's bottom is a tenth of a tile under the feet (its middle 1.0 tile over them, 2.2 tall)
            float tile = h / KitCrossingScreen.ViewTiles;
            float bottom = KitCrossingFeet + (KitCrossingScreen.ViewTiles / 2f - KitCrossingScreen.MiddleTiles) * tile;
            Raylib.DrawTexturePro(p, new Rectangle(0, 0, p.Width, -p.Height), new Rectangle(sw / 2f - w / 2f, bottom - h, w, h), Vector2.Zero, 0f, Color.White);
            if (look.White > 0.01f) EvolutionAura(new Vector2(sw / 2f, KitCrossingFeet - 0.7f * tile), 520f, look.White);
        }
        if (look.Caption > 0.01f && screen.Caption.Length > 0)
        {
            const float size = 30f, height = 48f;
            string words = screen.Caption.ToUpperInvariant();
            float w = UiFonts.Measure(words, size, UiWeight.Black) + 56f;
            float y = KitCrossingFeet + 80f + 12f * (1f - look.Caption);
            var r = new Rectangle(sw / 2f - w / 2f, y, w, height);
            var ink = Ink with { A = (byte)(230 * look.Caption) };
            UiShapes.Fill(r, height / 2f, ink);
            UiFonts.DrawCentered(words, sw / 2f - (w - 56f) / 2f, y + height / 2f, size, Color.White with { A = (byte)(255 * look.Caption) }, UiWeight.Black);
        }
    }
}
