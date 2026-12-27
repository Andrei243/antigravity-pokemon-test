using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The land between a region's places that the baker leaves out (style guide, "Open world", "The land between"): a region
/// with a <c>bakeRing</c> bakes the chunks its areas touch and a ring round them, and every other chunk of its rectangle
/// was a hole, through which the sky's own foot was seen and the hills behind it hung in the air. Here each such chunk is
/// given land of the picture's own: it takes the baked border's own height where it meets it, runs smooth from one border
/// to the next, and rises into hills away from them; where a long run of the border is under water at the sea's level the
/// land goes under and the sea is laid over it. Nobody can walk there and the rules know nothing of it. GPU-free, pure in
/// what it is handed.
/// </summary>
internal sealed class OpenBetween
{
    /// <summary>The spacing of the heights worked out, and of the finer ones beside a baked chunk, in metres.</summary>
    public const int Coarse = 16, Fine = 4;

    /// <summary>How high the hills rise over the land that joins the borders, and how far from a border they begin and stand whole, in metres.</summary>
    public const float HillsRise = 38f, HillsFrom = 24f, HillsFull = 260f;

    /// <summary>How far the knolls and hollows go up and down between them, in metres.</summary>
    public const float KnollsRise = 34f;

    /// <summary>How far under the baked border the land lies where they meet, in metres: under the outlines, too little to be seen.</summary>
    public const float Drop = 0.06f;

    /// <summary>How long a run of border under water must be to be the sea's, in coarse steps, and how deep the floor goes under it, in metres.</summary>
    public const int SeaRun = 3;
    public const float SeaFloor = 5f;

    /// <summary>A square of the land, eight chunks a side, with what lies in it: drawn or left out together.</summary>
    public sealed record Tile(OpenVertices Land, OpenVertices Sea, Vector3 Min, Vector3 Max);

    /// <summary>How many chunks a side a tile has.</summary>
    public const int TileChunks = 8;

    private const int PerChunk = 32 / Coarse;

    private readonly (int X0, int Z0, int X1, int Z1) bounds;
    private readonly Func<int, int, bool> baked;
    private readonly Func<float, float, float?> borderAt;
    private readonly OpenHorizon.Hills hills;
    private readonly int w, h;
    private readonly float[] land, sea, far;
    private readonly bool snow;

    /// <summary>The sea's surface, or null where no border of the land between is the sea's.</summary>
    public float? SeaLevel { get; }

    /// <summary>The land and its sea, a tile to a square with any of it.</summary>
    public List<Tile> Tiles { get; } = new();

    /// <summary>Its forests.</summary>
    public List<OpenFarTree> Trees { get; } = new();

    /// <summary>Whether a chunk of the region's rectangle is one of these.</summary>
    public bool Holds(int x, int z) => x >= bounds.X0 && x <= bounds.X1 && z >= bounds.Z0 && z <= bounds.Z1 && !baked(x, z);

    /// <summary>The land between of a region, or null where every chunk of its rectangle is baked.</summary>
    public static OpenBetween? Of((int X0, int Z0, int X1, int Z1) bounds, Func<int, int, bool> baked, Func<float, float, float?> heightAt,
        Func<float, float, float?> waterAt, uint seed, Func<float, float, bool>? snowAt = null)
    {
        for (int z = bounds.Z0; z <= bounds.Z1; z++)
            for (int x = bounds.X0; x <= bounds.X1; x++)
                if (!baked(x, z)) return new OpenBetween(bounds, baked, heightAt, waterAt, seed, snowAt);
        return null;
    }

    private OpenBetween((int X0, int Z0, int X1, int Z1) bounds, Func<int, int, bool> baked, Func<float, float, float?> heightAt,
        Func<float, float, float?> waterAt, uint seed, Func<float, float, bool>? snowAt)
    {
        this.bounds = bounds;
        this.baked = baked;
        hills = new OpenHorizon.Hills(seed ^ 0x51ED27u);
        w = (bounds.X1 - bounds.X0 + 1) * PerChunk + 1;
        h = (bounds.Z1 - bounds.Z0 + 1) * PerChunk + 1;
        land = new float[w * h];
        sea = new float[w * h];
        far = new float[w * h];

        // A point of the border a hair inside the baked chunk that has it, so that its own ground answers for it
        float? Inside(float x, float z, Func<float, float, float?> ask)
        {
            float? low = null;
            foreach (var (dx, dz) in new[] { (-0.3f, -0.3f), (0.3f, -0.3f), (-0.3f, 0.3f), (0.3f, 0.3f) })
                if (IsBaked(x + dx, z + dz) && ask(x + dx, z + dz) is { } y) low = low is { } l ? MathF.Min(l, y) : y;
            return low;
        }
        borderAt = (x, z) => Inside(x, z, heightAt);

        // What is given: the border's heights and where it is under water; what is asked: every point of a hole
        var given = new bool[w * h];
        var wet = new float?[w * h];
        var asked = new bool[w * h];
        int white = 0, edges = 0;
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                var (x, z) = At(i, j);
                bool any = false, all = true;
                foreach (var (dx, dz) in new[] { (-1f, -1f), (1f, -1f), (-1f, 1f), (1f, 1f) })
                {
                    var (cx, cz) = ChunkOf(x + dx, z + dz);
                    if (cx < bounds.X0 || cx > bounds.X1 || cz < bounds.Z0 || cz > bounds.Z1) continue;
                    if (baked(cx, cz)) any = true; else all = false;
                }
                int k = j * w + i;
                asked[k] = !all;
                if (!any || all) continue;
                if (Inside(x, z, heightAt) is not { } y) continue;
                given[k] = true;
                land[k] = y;
                edges++;
                if (Inside(x, z, waterAt) is { } water && water > y + 0.3f) wet[k] = water;
                if (snowAt != null && Inside(x, z, (a, b) => snowAt(a, b) ? 1f : null) != null) white++;
            }
        snow = edges > 0 && white * 2 > edges;
        SeaLevel = LevelOf(wet);
        for (int k = 0; k < land.Length; k++)
        {
            if (!given[k] || wet[k] is not { } water) continue;
            if (SeaLevel is { } level && MathF.Abs(water - level) < 0.75f) sea[k] = 1f;
            // A river's or a tarn's end: its bank closes it
            else land[k] = MathF.Max(land[k], water + 0.25f);
        }
        Distances(asked, given);
        Smooth(land, asked, given);
        Smooth(sea, asked, given);
        for (int tz = bounds.Z0; tz <= bounds.Z1; tz += TileChunks)
            for (int tx = bounds.X0; tx <= bounds.X1; tx += TileChunks) Build(tx, tz);
        Forest(seed);
    }

    private (float X, float Z) At(int i, int j) => (bounds.X0 * 32f + i * Coarse, bounds.Z0 * 32f + j * Coarse);
    private static (int X, int Z) ChunkOf(float x, float z) => ((int)MathF.Floor(x / 32f), (int)MathF.Floor(z / 32f));
    private bool IsBaked(float x, float z)
    {
        var (cx, cz) = ChunkOf(x, z);
        return cx >= bounds.X0 && cx <= bounds.X1 && cz >= bounds.Z0 && cz <= bounds.Z1 && baked(cx, cz);
    }

    /// <summary>The sea's surface: the lowest level that a long enough run of the border stands under.</summary>
    private float? LevelOf(float?[] wet)
    {
        var seen = new bool[wet.Length];
        float? lowest = null;
        for (int k = 0; k < wet.Length; k++)
        {
            if (seen[k] || wet[k] is not { } level) continue;
            var open = new Queue<int>();
            open.Enqueue(k);
            seen[k] = true;
            int count = 0;
            while (open.Count > 0)
            {
                int at = open.Dequeue();
                count++;
                int i = at % w, j = at / w;
                for (int dj = -1; dj <= 1; dj++)
                    for (int di = -1; di <= 1; di++)
                    {
                        int ni = i + di, nj = j + dj;
                        if (ni < 0 || nj < 0 || ni >= w || nj >= h) continue;
                        int n = nj * w + ni;
                        if (seen[n] || wet[n] is not { } other || MathF.Abs(other - level) > 0.75f) continue;
                        seen[n] = true;
                        open.Enqueue(n);
                    }
            }
            if (count >= SeaRun && (lowest is not { } l || level < l)) lowest = level;
        }
        return lowest;
    }

    /// <summary>How far each point asked for lies from the baked border, in metres.</summary>
    private void Distances(bool[] asked, bool[] given)
    {
        Array.Fill(far, float.MaxValue);
        for (int k = 0; k < far.Length; k++) if (given[k]) far[k] = 0f;
        const float d = Coarse, x = Coarse * 1.41421356f;
        void From(int k, int i, int j, int di, int dj, float step)
        {
            int ni = i + di, nj = j + dj;
            if (ni >= 0 && nj >= 0 && ni < w && nj < h && far[nj * w + ni] < float.MaxValue) far[k] = MathF.Min(far[k], far[nj * w + ni] + step);
        }
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++) { int k = j * w + i; From(k, i, j, -1, 0, d); From(k, i, j, 0, -1, d); From(k, i, j, -1, -1, x); From(k, i, j, 1, -1, x); }
        for (int j = h - 1; j >= 0; j--)
            for (int i = w - 1; i >= 0; i--) { int k = j * w + i; From(k, i, j, 1, 0, d); From(k, i, j, 0, 1, d); From(k, i, j, 1, 1, x); From(k, i, j, -1, 1, x); }
        for (int k = 0; k < far.Length; k++) if (!asked[k] || far[k] == float.MaxValue) far[k] = 0f;
    }

    /// <summary>Every point asked for that isn't given becomes the mean of its neighbours: the smoothest land that meets every border.</summary>
    private void Smooth(float[] field, bool[] asked, bool[] given)
    {
        double sum = 0;
        int count = 0;
        for (int k = 0; k < field.Length; k++) if (given[k]) { sum += field[k]; count++; }
        float mean = count > 0 ? (float)(sum / count) : 0f;
        var free = new List<int>();
        for (int k = 0; k < field.Length; k++) if (asked[k] && !given[k]) { field[k] = mean; free.Add(k); }
        // (over-relaxed: a few hundred rounds carry a border's height across the widest hole)
        const float over = 1.92f;
        for (int round = 0; round < 260; round++)
            foreach (int k in free)
            {
                int i = k % w, j = k / w, n = 0;
                float all = 0f;
                if (i > 0 && asked[k - 1]) { all += field[k - 1]; n++; }
                if (i + 1 < w && asked[k + 1]) { all += field[k + 1]; n++; }
                if (j > 0 && asked[k - w]) { all += field[k - w]; n++; }
                if (j + 1 < h && asked[k + w]) { all += field[k + w]; n++; }
                if (n > 0) field[k] += (all / n - field[k]) * over;
            }
    }

    private static float Step(float from, float to, float x)
    {
        float t = Math.Clamp((x - from) / (to - from), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    private float Of(float[] field, float x, float z)
    {
        float fx = Math.Clamp((x - bounds.X0 * 32f) / Coarse, 0f, w - 1.001f), fz = Math.Clamp((z - bounds.Z0 * 32f) / Coarse, 0f, h - 1.001f);
        int i = (int)fx, j = (int)fz;
        float tx = fx - i, tz = fz - j;
        float a = field[j * w + i], b = field[j * w + i + 1], c = field[(j + 1) * w + i], d = field[(j + 1) * w + i + 1];
        return (a + (b - a) * tx) * (1f - tz) + (c + (d - c) * tx) * tz;
    }

    /// <summary>The land's height at a point of a hole.</summary>
    public float HeightAt(float x, float z)
    {
        float away = Of(far, x, z), under = Step(0.12f, 0.6f, Of(sea, x, z));
        float y = Of(land, x, z) + HillsRise * Step(HillsFrom, HillsFull, away) * hills.At(new Vector2(x, z));
        // Knolls and hollows over the smooth run from one border to the next, or its near slopes were ramps with a ruler's crest
        y += KnollsRise * Step(10f, 80f, away) * (hills.Raw(new Vector2(x, z) * 2.6f + new Vector2(911f, 377f)) - 0.5f);
        return SeaLevel is { } level ? y + (MathF.Min(y, level - SeaFloor) - y) * under : y;
    }

    /// <summary>The sea's surface over a point of a hole, or null over its land.</summary>
    public float? WaterAt(float x, float z) => SeaLevel is { } level && HeightAt(x, z) < level ? level : null;

    private bool NextToBaked(int cx, int cz)
    {
        for (int dz = -1; dz <= 1; dz++)
            for (int dx = -1; dx <= 1; dx++)
            {
                int x = cx + dx, z = cz + dz;
                if (x >= bounds.X0 && x <= bounds.X1 && z >= bounds.Z0 && z <= bounds.Z1 && baked(x, z)) return true;
            }
        return false;
    }

    /// <summary>A mesh's point: the baked border's own ground on it, and on a side toward a coarse chunk the straight line between that chunk's points.</summary>
    private float Corner(float x, float z, bool fine)
    {
        if (!fine) return OnBorder(x, z) ?? HeightAt(x, z);
        bool onX = x % 32f == 0f, onZ = z % 32f == 0f;
        if (OnBorder(x, z) is { } border) return border;
        if (onX && z % Coarse != 0f && (Holds(ChunkOf(x - 1f, z).X, ChunkOf(x, z).Z) && !NextToBaked(ChunkOf(x - 1f, z).X, ChunkOf(x, z).Z)
                || Holds(ChunkOf(x + 1f, z).X, ChunkOf(x, z).Z) && !NextToBaked(ChunkOf(x + 1f, z).X, ChunkOf(x, z).Z)))
        {
            float a = MathF.Floor(z / Coarse) * Coarse, t = (z - a) / Coarse;
            return HeightAt(x, a) * (1f - t) + HeightAt(x, a + Coarse) * t;
        }
        if (onZ && x % Coarse != 0f && (Holds(ChunkOf(x, z).X, ChunkOf(x, z - 1f).Z) && !NextToBaked(ChunkOf(x, z).X, ChunkOf(x, z - 1f).Z)
                || Holds(ChunkOf(x, z).X, ChunkOf(x, z + 1f).Z) && !NextToBaked(ChunkOf(x, z).X, ChunkOf(x, z + 1f).Z)))
        {
            float a = MathF.Floor(x / Coarse) * Coarse, t = (x - a) / Coarse;
            return HeightAt(a, z) * (1f - t) + HeightAt(a + Coarse, z) * t;
        }
        return HeightAt(x, z);
    }

    private float? OnBorder(float x, float z)
    {
        if (x % 32f != 0f && z % 32f != 0f) return null;
        if (borderAt(x, z) is not { } y) return null;
        return y - Drop;
    }

    private void Build(int tx, int tz)
    {
        OpenVertices ground = new(4096), water = new(256);
        var deep = new Vector2(OpenTerrainMesh.NoGroundDepth, 0f);
        var white = new Raylib_cs.Color(255, 255, 255, 255);
        Vector3 min = new(float.MaxValue), max = new(float.MinValue);
        for (int cz = tz; cz < Math.Min(tz + TileChunks, bounds.Z1 + 1); cz++)
            for (int cx = tx; cx < Math.Min(tx + TileChunks, bounds.X1 + 1); cx++)
            {
                if (baked(cx, cz)) continue;
                bool fine = NextToBaked(cx, cz);
                int step = fine ? Fine : Coarse, n = 32 / step;
                var points = new Vector3[(n + 1) * (n + 1)];
                bool wet = false;
                for (int j = 0; j <= n; j++)
                    for (int i = 0; i <= n; i++)
                    {
                        float x = cx * 32f + i * step, z = cz * 32f + j * step;
                        var p = new Vector3(x, Corner(x, z, fine), z);
                        points[j * (n + 1) + i] = p;
                        wet |= SeaLevel is { } l && p.Y < l;
                        min = Vector3.Min(min, p);
                        max = Vector3.Max(max, p);
                    }
                // Lit by the land's own slope at each point, not by its faces: a hill far off is round, not cut
                Vector3 Normal(Vector3 p)
                {
                    float e = step;
                    return Vector3.Normalize(new Vector3(HeightAt(p.X - e, p.Z) - HeightAt(p.X + e, p.Z), 2f * e, HeightAt(p.X, p.Z - e) - HeightAt(p.X, p.Z + e)));
                }
                var normals = new Vector3[points.Length];
                for (int k = 0; k < points.Length; k++) normals[k] = Normal(points[k]);
                void Face(int a, int b, int c)
                {
                    var covers = OpenTerrainMesh.Covers(CoverOf(a), CoverOf(b), CoverOf(c));
                    ground.Add(points[a], normals[a], covers, OpenTerrainMesh.Corners[0]);
                    ground.Add(points[b], normals[b], covers, OpenTerrainMesh.Corners[1]);
                    ground.Add(points[c], normals[c], covers, OpenTerrainMesh.Corners[2]);
                }
                OpenCover CoverOf(int k) =>
                    SeaLevel is { } l && points[k].Y < l + 1.1f ? OpenCover.Sand : OpenHorizon.CoverOf(normals[k].Y, points[k].Y - Of(land, points[k].X, points[k].Z), snow);
                for (int j = 0; j < n; j++)
                    for (int i = 0; i < n; i++)
                    {
                        int a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1;
                        Face(a, c, b);
                        Face(b, c, d);
                    }
                if (!wet || SeaLevel is not { } sheet) continue;
                Vector3 S(float x, float z) => new(cx * 32f + x, sheet, cz * 32f + z);
                foreach (var p in new[] { S(0, 0), S(0, 32), S(32, 0), S(32, 0), S(0, 32), S(32, 32) }) water.Add(p, Vector3.UnitY, deep, white);
                max = Vector3.Max(max, S(32, 32));
            }
        if (ground.Count > 0) Tiles.Add(new Tile(ground, water, min, max));
    }

    /// <summary>Forests over the hills by the horizon's own rule, thinner: a tree is a card there, and nobody comes nearer than a ring of chunks.</summary>
    private void Forest(uint seed)
    {
        const float cell = 16f;
        var forests = new OpenHorizon.Hills(seed ^ 0x2545F491u);
        for (int r = (int)(bounds.Z0 * 32f / cell); r * cell < (bounds.Z1 + 1) * 32f; r++)
            for (int c = (int)(bounds.X0 * 32f / cell); c * cell < (bounds.X1 + 1) * 32f; c++)
            {
                uint d = SplitMix.Mix(seed ^ 0x7F4A7C15u, (uint)c, (uint)r);
                float x = (c + 0.15f + 0.7f * (d & 1023) / 1023f) * cell, z = (r + 0.15f + 0.7f * ((d >> 10) & 1023) / 1023f) * cell;
                var (cx, cz) = ChunkOf(x, z);
                if (!Holds(cx, cz) || Of(far, x, z) < 8f || forests.Raw(new Vector2(x, z) * 2.4f) < 0.47f) continue;
                float y = HeightAt(x, z);
                if (SeaLevel is { } level && y < level + 1.5f) continue;
                if (MathF.Abs(HeightAt(x + 4f, z) - y) > 4.2f || MathF.Abs(HeightAt(x, z + 4f) - y) > 4.2f) continue;
                bool pine = snow || forests.Raw(new Vector2(z, x) * 0.7f + new Vector2(311, 97)) > 0.48f;
                int variant = (int)((d >> 4) % OpenTree.Variants);
                Trees.Add(new OpenFarTree(new Vector3(x, y - 0.6f, z), 0.95f + 0.45f * ((d >> 24) & 255) / 255f, (pine ? 0 : OpenTree.Variants) + variant));
            }
    }
}
