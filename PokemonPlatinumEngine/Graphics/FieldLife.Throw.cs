using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A ball thrown from the field (plan 23 · Z18; style guide, "Life", "A ball thrown from the field"): the engine hands the
/// throw that plays (<see cref="Throw"/>, a <see cref="FieldThrowShow"/>, a function of its own time) and this turns it into
/// cells of the life atlas, standing up as dust and drops do: the ball on its arc and on the ground leaning as it wobbles,
/// the flash as it opens and as it bursts, and three stars over a ball that held. GPU-free.
/// </summary>
internal sealed partial class FieldLife
{
    /// <summary>The atlas's blocks for a thrown ball and its flash, two cells by two each (the marks' rows, cells no other block takes).</summary>
    public const int ThrownBall = 36, ThrowFlash = 38;

    /// <summary>How far over the bottom of its block the ball's middle is painted, in tiles: it sits on the block's foot.</summary>
    public const float BallMiddle = 6f / 32f;

    /// <summary>The throw playing now, and where its ground lies: set by the engine each frame, null when none plays.</summary>
    public FieldThrowShow? Throw { get; set; }

    private static readonly Color FlashTint = Rgb(255, 250, 226), StarTint = Rgb(255, 236, 140);

    /// <summary>The thrown ball's quads now, standing up: nothing when no throw plays.</summary>
    public void ThrowQuads(List<LifeQuad> upright)
    {
        if (Throw is not { } show) return;
        float t = show.Time;
        var at = show.BallAt(t);
        if (show.BallShown(t)) upright.Add(new LifeQuad(new Vector3(at.X, at.Y - BallMiddle, at.Z), 1f, 1f, ThrownBall, Color.White));
        float flash = show.Flash(t);
        if (flash > 0f)
        {
            // Over the Pokémon's middle and a little before it, so neither it nor the grass hides the light
            float size = 1.4f + 0.8f * (1f - flash);
            upright.Add(new LifeQuad(new Vector3(show.To.X, show.To.Y - 0.1f, show.To.Z + 0.3f), size, size, ThrowFlash, FlashTint with { A = Fade(flash) }));
        }
        float stars = show.Stars(t);
        if (stars > 0f)
        {
            float rise = (1f - stars) * 0.5f;
            for (int i = 0; i < 3; i++)
            {
                float side = (i - 1) * 0.3f;
                upright.Add(new LifeQuad(new Vector3(show.To.X + side, show.To.Y + 0.35f + rise + (i == 1 ? 0.12f : 0f), show.To.Z), 0.5f, 0.5f, Star, StarTint with { A = Fade(stars) }));
            }
        }
    }
}

internal static partial class LifeArt
{
    /// <summary>
    /// A thrown ball, a disc twelve texels across sitting on its block's foot (the top red, the bottom white, a dark band
    /// and a pale button, lit from the upper left), and its flash, a white burst of eight rays round a soft disc, in its
    /// own colours over white to be tinted. Painted into the marks' rows, in blocks no mark takes.
    /// </summary>
    internal static void PaintThrown(PixelCanvas c)
    {
        int cell = FieldLife.Cell;
        (int X, int Y) BlockOrigin(int index) => (cell * (index % FieldLife.Columns), cell * (index / FieldLife.Columns));

        var (bx, by) = BlockOrigin(FieldLife.ThrownBall);
        Color red = Rgb(214, 56, 52), redLit = Rgb(244, 104, 92), redDark = Rgb(150, 34, 40);
        Color white = Rgb(244, 244, 236), whiteDark = Rgb(190, 192, 200), band = Rgb(40, 36, 44), button = Rgb(250, 250, 244);
        const float cx = 16f, cy = 26f, r = 6f;
        for (int y = 19; y < 32; y++)
            for (int x = 9; x < 23; x++)
            {
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy;
                float d = dx * dx + dy * dy;
                if (d > r * r) continue;
                bool rim = d > (r - 1f) * (r - 1f);
                Color colour;
                if (rim || Math.Abs(dy) < 1f) colour = band;
                else if (dy < 0f) colour = dx < -1.5f && dy < -2f ? redLit : dx > 2.5f ? redDark : red;
                else colour = dx > 2.5f ? whiteDark : white;
                c.SetRaw(bx + x, by + y, colour);
            }
        // The button in the band's middle
        c.Rect(bx + 15, by + 25, 2, 2, button);
        c.SetRaw(bx + 14, by + 25, band);
        c.SetRaw(bx + 17, by + 26, band);

        var (fx, fy) = BlockOrigin(FieldLife.ThrowFlash);
        for (int y = 0; y < 32; y++)
            for (int x = 0; x < 32; x++)
            {
                float dx = x + 0.5f - 16f, dy = y + 0.5f - 16f;
                float d = MathF.Sqrt(dx * dx + dy * dy);
                // A soft disc of 7, and eight rays to 15: across, up, and the four diagonals
                bool ray = d < 15f && (Math.Abs(dx) < 1f || Math.Abs(dy) < 1f || Math.Abs(Math.Abs(dx) - Math.Abs(dy)) < 1f && d < 11f);
                int alpha = d < 4f ? 255 : d < 7f ? 200 : ray ? (d < 10f ? 200 : 120) : 0;
                if (alpha > 0) c.SetRaw(fx + x, fy + y, new Color(255, 255, 255, alpha));
            }
    }
}
