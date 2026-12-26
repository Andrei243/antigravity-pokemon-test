using System;
using System.Collections.Generic;
using System.Globalization;
using System.Numerics;
using System.Text;
using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The open world's sign lettering (style guide, "Open world", "Signs"): capitals of our own drawn as strokes with round
/// ends, each a few lines and arcs on a grid four wide and six tall, so a shop's name is smooth at whatever size it is
/// painted where the field's five by seven texels stand as steps. GPU-free.
/// </summary>
internal static class Lettering
{
    // "L x0 y0 x1 y1 ..." joined points; "A cx cy rx ry from to" an arc in degrees, nought to the right and turning down
    private static readonly Dictionary<char, (float Wide, string Strokes)> glyphs = new()
    {
        ['A'] = (4.2f, "L 0 6 2.1 0 4.2 6;L 0.75 4 3.45 4"),
        ['B'] = (3.5f, "L 0 0 0 6;L 0 0 2 0;A 2 1.4 1.3 1.4 -90 90;L 0 2.8 2 2.8;A 2 4.4 1.5 1.6 -90 90;L 0 6 2 6"),
        ['C'] = (4f, "A 2.3 3 2.3 3 45 315"),
        ['D'] = (3.9f, "L 0 0 0 6 1.4 6;L 0 0 1.4 0;A 1.4 3 2.5 3 -90 90"),
        ['E'] = (3.2f, "L 3.2 0 0 0 0 6 3.2 6;L 0 2.9 2.7 2.9"),
        ['F'] = (3.1f, "L 3.1 0 0 0 0 6;L 0 2.9 2.6 2.9"),
        ['G'] = (4.3f, "A 2.3 3 2.3 3 0 315;L 4.6 3 2.7 3"),
        ['H'] = (3.8f, "L 0 0 0 6;L 3.8 0 3.8 6;L 0 2.9 3.8 2.9"),
        ['I'] = (0f, "L 0 0 0 6"),
        ['J'] = (2.6f, "L 2.6 0 2.6 4.4;A 1.3 4.4 1.3 1.6 0 180"),
        ['K'] = (3.6f, "L 0 0 0 6;L 3.4 0 0 3.6;L 1.3 2.4 3.6 6"),
        ['L'] = (3f, "L 0 0 0 6 3 6"),
        ['M'] = (4.6f, "L 0 6 0.3 0 2.3 4.2 4.3 0 4.6 6"),
        ['N'] = (3.8f, "L 0 6 0 0 3.8 6 3.8 0"),
        ['O'] = (4.6f, "A 2.3 3 2.3 3 0 360"),
        ['P'] = (3.5f, "L 0 6 0 0 1.9 0;A 1.9 1.65 1.6 1.65 -90 90;L 0 3.3 1.9 3.3"),
        ['Q'] = (4.6f, "A 2.3 3 2.3 3 0 360;L 2.8 4.4 4.5 6.3"),
        ['R'] = (3.6f, "L 0 6 0 0 1.9 0;A 1.9 1.6 1.6 1.6 -90 90;L 0 3.2 1.9 3.2 3.6 6"),
        ['S'] = (3.4f, "A 1.75 1.5 1.55 1.5 90 325;A 1.7 4.45 1.65 1.55 -90 150"),
        ['T'] = (3.8f, "L 0 0 3.8 0;L 1.9 0 1.9 6"),
        ['U'] = (3.8f, "L 0 0 0 4.1;L 3.8 0 3.8 4.1;A 1.9 4.1 1.9 1.9 0 180"),
        ['V'] = (4f, "L 0 0 2 6 4 0"),
        ['W'] = (5.8f, "L 0 0 1.4 6 2.9 1 4.4 6 5.8 0"),
        ['X'] = (3.8f, "L 0 0 3.8 6;L 3.8 0 0 6"),
        ['Y'] = (3.8f, "L 0 0 1.9 3 3.8 0;L 1.9 3 1.9 6"),
        ['Z'] = (3.6f, "L 0 0 3.6 0 0 6 3.6 6"),
        ['0'] = (3.8f, "A 1.9 3 1.9 3 0 360"),
        ['1'] = (1.6f, "L 0 1.3 1.6 0 1.6 6"),
        ['2'] = (3.4f, "A 1.7 1.7 1.65 1.7 180 390;L 3.1 2.6 0 6 3.4 6"),
        ['3'] = (3.4f, "A 1.6 1.5 1.5 1.5 200 450;A 1.6 4.4 1.7 1.6 -90 160"),
        ['4'] = (3.8f, "L 2.8 6 2.8 0 0 4.2 3.8 4.2"),
        ['5'] = (3.4f, "L 3.1 0 0.5 0 0.2 2.7;A 1.6 4.1 1.8 1.9 -130 145"),
        ['6'] = (3.6f, "A 1.8 4.1 1.8 1.9 0 360;A 3.4 4.1 3.4 4.1 180 255"),
        ['7'] = (3.4f, "L 0 0 3.4 0 1.2 6"),
        ['8'] = (3.6f, "A 1.8 1.45 1.5 1.45 0 360;A 1.8 4.4 1.8 1.6 0 360"),
        ['9'] = (3.6f, "A 1.8 1.9 1.8 1.9 0 360;A 0.2 1.9 3.4 4.1 0 75"),
        ['-'] = (2f, "L 0 3.2 2 3.2"),
        ['.'] = (0f, "L 0 5.9 0 6"),
        ['\''] = (0f, "L 0 0 0 1.3"),
        ['&'] = (4.2f, "L 4.2 6 1 2.2;A 1.8 1.4 1.1 1.4 140 400;L 2.7 2.2 0.6 3.6;A 1.6 4.5 1.6 1.5 60 220;L 2.4 5.8 4 3.6"),
        ['!'] = (0f, "L 0 0 0 4;L 0 5.9 0 6"),
        [':'] = (0f, "L 0 2 0 2.1;L 0 5 0 5.1"),
    };

    private const float Gap = 1.75f, Space = 2.6f, Pen = 0.52f;

    /// <summary>A name as the signs can spell it: capitals, its accents left off.</summary>
    private static string Plain(string text)
    {
        var to = new StringBuilder();
        foreach (char ch in text.Normalize(NormalizationForm.FormD))
            if (CharUnicodeInfo.GetUnicodeCategory(ch) != UnicodeCategory.NonSpacingMark) to.Append(ch is '’' ? '\'' : char.ToUpperInvariant(ch));
        return to.ToString();
    }

    /// <summary>How wide a name is for each unit of its capitals' height, its strokes' own width with it.</summary>
    public static float Width(string text)
    {
        float x = 0;
        foreach (char ch in Plain(text)) x += ch == ' ' ? Space : glyphs.TryGetValue(ch, out var g) ? g.Wide + Gap : 0f;
        return MathF.Max(0f, x - Gap + 2 * Pen) / (6f + 2 * Pen);
    }

    /// <summary>
    /// Writes a name over a whole canvas, as tall as it is and as wide as <see cref="Width"/> has it: the letters in
    /// <paramref name="ink"/> (whose alpha marks them lit after dark), a rim of <paramref name="rim"/> round each and nothing
    /// between them.
    /// </summary>
    public static void Paint(PixelCanvas c, string text, Color ink, Color rim)
    {
        float scale = c.Height / (6f + 2 * Pen + 0.5f);
        var segments = new List<(Vector2 A, Vector2 B)>();
        float at = Pen + 0.25f;
        foreach (char ch in Plain(text))
        {
            if (ch == ' ') { at += Space; continue; }
            if (!glyphs.TryGetValue(ch, out var g)) continue;
            foreach (string stroke in g.Strokes.Split(';'))
            {
                var parts = stroke.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                float N(int i) => float.Parse(parts[i], CultureInfo.InvariantCulture);
                var points = new List<Vector2>();
                if (parts[0] == "L") for (int i = 1; i + 1 < parts.Length; i += 2) points.Add(new(N(i), N(i + 1)));
                else
                    for (int i = 0; i <= 20; i++)
                    {
                        float a = (N(5) + (N(6) - N(5)) * i / 20f) * MathF.PI / 180f;
                        points.Add(new(N(1) + MathF.Cos(a) * N(3), N(2) + MathF.Sin(a) * N(4)));
                    }
                for (int i = 0; i + 1 < points.Count; i++)
                    segments.Add((new Vector2(at + points[i].X, points[i].Y + Pen + 0.25f), new Vector2(at + points[i + 1].X, points[i + 1].Y + Pen + 0.25f)));
            }
            at += g.Wide + Gap;
        }
        float fit = MathF.Min(scale, c.Width / MathF.Max(1f, at - Gap + Pen + 0.25f));
        Parallel.For(0, c.Height, y =>
        {
            for (int x = 0; x < c.Width; x++)
            {
                var p = new Vector2(x + 0.5f, y + 0.5f) / fit;
                float best = 9f;
                foreach (var (a, b) in segments)
                {
                    var ab = b - a;
                    float t = ab.LengthSquared() < 1e-8f ? 0f : Math.Clamp(Vector2.Dot(p - a, ab) / ab.LengthSquared(), 0f, 1f);
                    best = MathF.Min(best, Vector2.DistanceSquared(p, a + ab * t));
                }
                best = MathF.Sqrt(best);
                float core = Math.Clamp((Pen - best) * fit + 0.5f, 0f, 1f);
                if (best > Pen + 0.25f) { c.SetRaw(x, y, new Color(rim.R, rim.G, rim.B, (byte)0)); continue; }
                var mixed = PixelCanvas.Mix(rim, ink, core);
                c.SetRaw(x, y, new Color(mixed.R, mixed.G, mixed.B, core > 0.5f ? ink.A : (byte)255));
            }
        });
    }
}
