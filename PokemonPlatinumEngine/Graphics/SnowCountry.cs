using System;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Where the grid's snow country lies (style guide, "Livelier land", "Snow country"): an area with more snow than lawn, or one it
/// always snows on, is white all over (its lawns, its tall grass, its woods and the tops of its rock), and the wood round it with it,
/// as far as an edge that wanders some tiles either way over the borders of the chunks. The picture's alone, a function of the place,
/// so that chunks baked apart agree. GPU-free.
/// </summary>
internal static class SnowCountry
{
    /// <summary>How much of a piece of a map lies in it.</summary>
    internal enum Share { None, Some, All }

    private const int C = Map.ChunkTiles;

    // A flag to every chunk of the map and one chunk round it; null where no area of it is snowed in
    private sealed record Lying(bool[] Chunks, int Across, int Down);
    private static readonly ConditionalWeakTable<Map, Lying[]> known = new();

    private static Lying? Of(Map map) => map.IsIndoors || map.IsCave || map.IsVoid || map.IsUnderwater || Summit.Is(map) ? null : known.GetValue(map, m => new[] { Find(m) }!)[0];

    private static Lying Find(Map map)
    {
        int across = (map.Width + C - 1) / C, down = (map.Height + C - 1) / C;
        MapArea? Area(int cx, int cy) => map.AreaAt(Math.Clamp(cx * C + C / 2, 0, map.Width - 1), Math.Clamp(cy * C + C / 2, 0, map.Height - 1));
        bool Snowed(int cx, int cy) => cx >= 0 && cy >= 0 && cx < across && cy < down && Area(cx, cy)?.Snowbound == true;
        bool any = false;
        var chunks = new bool[(across + 2) * (down + 2)];
        for (int cy = -1; cy <= down; cy++)
            for (int cx = -1; cx <= across; cx++)
            {
                bool lies = Snowed(cx, cy);
                // (the wood between the places is white as far as it stands beside one)
                if (!lies && (cx < 0 || cy < 0 || cx == across || cy == down || Area(cx, cy) is null or { Open: false }))
                    for (int dy = -1; dy <= 1 && !lies; dy++)
                        for (int dx = -1; dx <= 1 && !lies; dx++) lies = Snowed(cx + dx, cy + dy);
                chunks[(cy + 1) * (across + 2) + cx + 1] = lies;
                any |= lies;
            }
        return any ? new Lying(chunks, across, down) : null!;
    }

    private static bool Flag(Lying on, int cx, int cy) => on.Chunks[(Math.Clamp(cy, -1, on.Down) + 1) * (on.Across + 2) + Math.Clamp(cx, -1, on.Across) + 1];

    /// <summary>How much of a window of a map's tiles lies in the snow.</summary>
    public static Share In(Map map, TileWindow window)
    {
        if (Of(map) is not { } on) return Share.None;
        bool white = false, green = false;
        // (an edge wanders no further than half a chunk)
        for (int cy = (int)MathF.Floor((window.Y - Reach) / (float)C); cy <= (int)MathF.Floor((window.Bottom + Reach) / (float)C); cy++)
            for (int cx = (int)MathF.Floor((window.X - Reach) / (float)C); cx <= (int)MathF.Floor((window.Right + Reach) / (float)C); cx++)
                if (Flag(on, cx, cy)) white = true; else green = true;
        return !white ? Share.None : green ? Share.Some : Share.All;
    }

    // How far from the border of a chunk the edge may come to lie, in tiles
    private const int Reach = 7;

    /// <summary>Whether snow lies on a point of a map, in tiles.</summary>
    public static bool At(Map map, float x, float y)
    {
        if (Of(map) is not { } on) return false;
        int cx = (int)MathF.Floor(x / C), cy = (int)MathF.Floor(y / C);
        bool own = Flag(on, cx, cy);
        // How near the nearest chunk of the other kind is
        float near = Reach;
        for (int dy = -1; dy <= 1; dy++)
            for (int dx = -1; dx <= 1; dx++)
            {
                if (Flag(on, cx + dx, cy + dy) == own) continue;
                float ox = dx < 0 ? x - cx * C : dx > 0 ? (cx + 1) * C - x : 0f, oy = dy < 0 ? y - cy * C : dy > 0 ? (cy + 1) * C - y : 0f;
                near = MathF.Min(near, MathF.Sqrt(ox * ox + oy * oy));
            }
        if (near >= Reach) return own;
        float wander = (SoftCanvas.Noise(x / 6.5f, y / 6.5f, 1901) - 0.5f) * 11f + (SoftCanvas.Noise(x / 1.7f, y / 1.7f, 1903) - 0.5f) * 2f + (SoftCanvas.Noise(x * 2.2f, y * 2.2f, 1905) - 0.5f) * 0.5f;
        return (own ? near : -near) + Math.Clamp(wander, -Reach + 0.5f, Reach - 0.5f) > 0f;
    }

    /// <summary>A tile's own share of it: whether its middle lies in the snow.</summary>
    public static bool On(Map map, int x, int y) => At(map, x + 0.5f, y + 0.5f);

    // ------------------------------------------------------------------ art

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>Snow as it lies on the tops of rock, from its lit drifts to its blue edge over the stone.</summary>
    public static readonly Color Lit = Rgb(206, 220, 242), Lies = Rgb(194, 210, 236), Shade = Rgb(168, 188, 224), Edge = Rgb(140, 160, 200);

    /// <summary>
    /// A cliff's face under snow: the brow's whole cap is white and hangs over it in a ragged lip with a blue underside, icicles hang
    /// from that, and snow has caught on the ledges of the crags. Laid over the face as it is, which comes back changed.
    /// </summary>
    public static PixelCanvas Cap(PixelCanvas face)
    {
        int w = face.Width, h = face.Height;
        const int cap = NatureArt.FaceCap;
        float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
        // How low the lip hangs at a column, round and round the face's width
        float Lip(int x)
        {
            float u = (x + 0.5f) / w * MathF.Tau;
            return cap * 0.62f + 1.6f * MathF.Sin(u * 3f + 0.7f) + 1.2f * MathF.Sin(u * 7f + 2.1f) + 0.9f * MathF.Sin(u * 13f);
        }
        // What of the crags faces up: lit where the texel over it is a cleft's
        for (int y = h - 1; y > cap; y--)
            for (int x = 0; x < w; x++)
            {
                static bool Dark(Color c) => c.R < 136;
                if (Dark(face.Get(x, y)) || !Dark(face.Get(x, y - 1)) || Rand(x / 5, y / 3, 1911) < 0.35f) continue;
                face.SetRaw(x, y, Shade);
                if (y + 1 < h && !Dark(face.Get(x, y + 1)) && Rand(x / 3, y, 1912) < 0.6f) face.SetRaw(x, y + 1, Edge);
                face.SetRaw(x, y, Rand(x / 4, y, 1913) < 0.5f ? Lies : Shade);
            }
        for (int x = 0; x < w; x++)
        {
            int lip = (int)MathF.Round(Lip(x));
            for (int y = 0; y < lip; y++) face.SetRaw(x, y, y < 2 ? Lit : y >= lip - 1 ? Edge : y >= lip - 3 ? Shade : Lies);
            face.SetRaw(x, lip, Rgb(96, 104, 138));
        }
        // Icicles, in clusters
        for (int k = 0; k < w / 4; k++)
        {
            int x = k * 4 + (int)(Rand(k, 0, 1915) * 3f);
            if (SoftCanvas.Noise(k * 0.55f, 3.5f, 1916) < 0.5f) continue;
            int from = (int)MathF.Round(Lip(x)), length = 3 + (int)(Rand(k, 1, 1915) * 7f);
            for (int i = 0; i < length && from + i < h; i++)
            {
                face.SetRaw(x, from + i, i < length / 2 ? Lit : Rgb(176, 206, 246));
                if (i < length / 2 - 1 && x + 1 < w) face.SetRaw(x + 1, from + i, Shade);
            }
        }
        return face;
    }

    /// <summary>The sheet of what stands on the crags, with snow on it: on everything that faces up, two texels deep and ragged along its foot.</summary>
    public static PixelCanvas Dust(PixelCanvas things)
    {
        for (int x = 0; x < things.Width; x++)
        {
            int run = 0;
            for (int y = 0; y < things.Height; y++)
            {
                if (things.Get(x, y).A == 0) { run = 0; continue; }
                run++;
                // (on a fir's every bough: where a dark foot of the one above it ends, the next begins)
                var at = things.Get(x, y);
                bool tier = run > 4 && y > 0 && things.Get(x, y - 1) is var over && over.R + over.G < 130 && at.R + at.G > 150;
                if (tier) run = 1;
                int deep = 2 + (GroundBaker.Rand01(x / 2, y / 9, 1917) < 0.5f ? 1 : 0);
                if (run <= deep) things.SetRaw(x, y, run == deep ? Shade : x % 32 < 14 ? Lit : Lies);
            }
        }
        return things;
    }
}
