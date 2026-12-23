using System;
using System.Collections.Generic;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What lies in an open map to be picked up (plan 47 · WD7c; style guide, "Monuments", "Finds"): the grid's item ball,
/// in metres.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>An item ball's radius in metres: a little larger than life, so it shows over a lawn's tufts.</summary>
    public const float ItemBallRadius = 0.24f;

    private sealed partial class Mason
    {
        /// <summary>
        /// A Poké Ball resting on the ground: red over white with a dark band, a button on each of its four sides, so it is
        /// told for what it is from wherever the camera stands.
        /// </summary>
        public void ItemBall()
        {
            const float r = ItemBallRadius;
            const int sides = 14, rings = 5;
            Art Plain(string key, Color body, Color shade) => kit.Face(key, 8, 16, c =>
            {
                for (int y = 0; y < 16; y++) c.HLine(0, y, 8, PixelCanvas.Mix(body, shade, y / 15f));
            });
            var red = Plain("mon.f.ball.red", new Color(230, 62, 58, 255), new Color(180, 40, 46, 255));
            var white = Plain("mon.f.ball.white", new Color(240, 240, 244, 255), new Color(176, 178, 194, 255));
            var dark = kit.Face("mon.f.ball.band", 8, 8, c => c.Rect(0, 0, 8, 8, new Color(44, 44, 56, 255)));
            var pale = kit.Face("mon.f.ball.button", 8, 8, c => c.Rect(0, 0, 8, 8, new Color(250, 250, 252, 255)));

            // A band a tenth of the radius high either side of the middle, and a hemisphere's rings beyond it
            const float band = 0.1f;
            float cy = r * 0.97f, start = MathF.Asin(band);
            (float, float) At(float up) => (MathF.Max(0.002f, r * MathF.Cos(up)), cy + r * MathF.Sin(up));
            var top = new List<(float, float)>();
            var bottom = new List<(float, float)>();
            for (int i = 0; i <= rings; i++)
            {
                float up = start + (MathF.PI / 2 - start) * i / rings;
                top.Add(At(up));
                bottom.Insert(0, At(-up));
            }
            Lathe(0, 0, bottom.ToArray(), sides, white, White);
            Lathe(0, 0, new[] { (r * 1.01f, cy - r * band), (r * 1.01f, cy + r * band) }, sides, dark, White);
            Lathe(0, 0, top.ToArray(), sides, red, White);
            float b = r * 0.27f, k = r * 0.17f;
            Box(-b, b, cy - b, cy + b, -r * 1.015f, r * 1.015f, dark, dark, dark, White, bottom: true);
            Box(-r * 1.015f, r * 1.015f, cy - b, cy + b, -b, b, dark, dark, dark, White, bottom: true);
            Box(-k, k, cy - k, cy + k, -r * 1.035f, r * 1.035f, pale, pale, pale, White, bottom: true);
            Box(-r * 1.035f, r * 1.035f, cy - k, cy + k, -k, k, pale, pale, pale, White, bottom: true);
        }
    }
}
