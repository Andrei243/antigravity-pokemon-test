using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Pixel art drawn again at four times its size with its outlines rounded (style guide, "Rooms in the round"): whatever
/// of a stood-in room has no model of its own yet is shown so, never as squares. Each doubling gives a corner to the
/// colour that runs diagonally through it (the rule known as EPX), and a light blur between texels of one alpha takes
/// the last steps off; the alphas that mark lit glass are kept as they are. GPU-free.
/// </summary>
internal static class FineArt
{
    /// <summary><paramref name="c"/> at <paramref name="by"/> (2 or 4) times its size.</summary>
    public static PixelCanvas Upscale(PixelCanvas c, int by)
    {
        for (int k = by; k > 1; k /= 2) c = Doubled(c);
        return Softened(c);
    }

    private static bool Same(Color a, Color b) => a.R == b.R && a.G == b.G && a.B == b.B && a.A == b.A;

    private static PixelCanvas Doubled(PixelCanvas c)
    {
        var big = new PixelCanvas(c.Width * 2, c.Height * 2);
        int w = c.Width, h = c.Height;
        Parallel.For(0, h, y =>
        {
            for (int x = 0; x < w; x++)
            {
                Color p = c.Get(x, y), n = c.Get(x, y > 0 ? y - 1 : y), s = c.Get(x, y < h - 1 ? y + 1 : y), e = c.Get(x < w - 1 ? x + 1 : x, y), o = c.Get(x > 0 ? x - 1 : x, y);
                Color a = p, b = p, d = p, f = p;
                if (!Same(n, s) && !Same(o, e))
                {
                    if (Same(o, n)) a = o;
                    if (Same(n, e)) b = e;
                    if (Same(o, s)) d = o;
                    if (Same(s, e)) f = e;
                }
                big.SetRaw(2 * x, 2 * y, a); big.SetRaw(2 * x + 1, 2 * y, b);
                big.SetRaw(2 * x, 2 * y + 1, d); big.SetRaw(2 * x + 1, 2 * y + 1, f);
            }
        });
        return big;
    }

    private static PixelCanvas Softened(PixelCanvas c)
    {
        var soft = new PixelCanvas(c.Width, c.Height);
        Parallel.For(0, c.Height, y =>
        {
            for (int x = 0; x < c.Width; x++)
            {
                var p = c.Get(x, y);
                int r = 0, g = 0, b = 0, n = 0;
                for (int dy = -1; dy <= 1; dy++)
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        int px = x + dx, py = y + dy;
                        if (px < 0 || py < 0 || px >= c.Width || py >= c.Height) continue;
                        var q = c.Get(px, py);
                        if (q.A != p.A) continue;
                        int k = (dx == 0 ? 2 : 1) * (dy == 0 ? 2 : 1);
                        r += q.R * k; g += q.G * k; b += q.B * k; n += k;
                    }
                soft.SetRaw(x, y, new Color((byte)(r / n), (byte)(g / n), (byte)(b / n), p.A));
            }
        });
        return soft;
    }
}
