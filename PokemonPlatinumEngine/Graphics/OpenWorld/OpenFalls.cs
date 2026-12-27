using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.OpenWorld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The waterfalls of an open map (style guide, "Open world", "Waterfalls"): a place names the pool at a fall's foot
/// (<see cref="OpenAirKind.Waterfall"/>), and the sheet is laid down the cliff nearest it, whatever shape the bake gave
/// the rock: over the lip, clear of every ledge under it, into the pool. The mesh is worked out here from the ground's
/// heights alone (GPU-free, <see cref="Of"/>); the water's running is the program's. Drawing only: nothing of it is in the way.
/// </summary>
internal sealed class OpenFalls
{
    /// <summary>How wide a fall of size one is, how far from its pool its cliff may stand, and how far off a fall is drawn, metres.</summary>
    public const float Width = 5.5f, Farthest = 18f, Reach = 620f;

    /// <summary>How far out a fall is thrown at most: metres for the root of each metre it falls.</summary>
    private const float MostThrown = 1.35f;

    private const int Columns = 10;
    private const float Step = 0.5f;

    private readonly List<(Mesh Mesh, Vector3 Min, Vector3 Max)> falls = new();

    /// <summary>How many falls the map has that found their cliff.</summary>
    public int Count => falls.Count;

    public int Triangles { get; private set; }

    /// <summary>The falls of a map, made ready on the card (none for no map).</summary>
    public void Use(OpenMap? map)
    {
        foreach (var fall in falls) Gpu.Unload(fall.Mesh);
        falls.Clear();
        if (map == null) return;
        var ground = map.Ground;
        foreach (var spot in map.AirSpots)
        {
            if (spot.Kind != OpenAirKind.Waterfall) continue;
            var at = new Vector3((float)spot.At.MetresX, (float)spot.At.MetresY, (float)spot.At.MetresZ);
            if (Of(at, spot.Size, (x, z) => ground.Footing(x, z, 2000, -2000, boxes: false)?.Y is { } y ? (float)y : null) is not { } sheet) continue;
            var mesh = sheet.Pack();
            Gpu.Upload(ref mesh, "openfall");
            falls.Add((mesh, sheet.Min, sheet.Max));
        }
    }

    /// <summary>
    /// A fall's sheet: its rows from a little way back over the lip down to the pool, each vertex's first texture
    /// coordinate how far across it lies (0 to 1) and its second how many metres down from the lip; then the froth on the
    /// pool, its first coordinate 10 and more. Null where no cliff of four metres or more stands near the pool.
    /// </summary>
    public static OpenVertices? Of(Vector3 pool, float size, Func<float, float, float?> height)
    {
        // The way to the cliff: where the ground first stands four metres over the pool
        float nearest = float.MaxValue; Vector2 way = default;
        for (int a = 0; a < 48; a++)
        {
            var dir = new Vector2(MathF.Cos(a * MathF.Tau / 48f), MathF.Sin(a * MathF.Tau / 48f));
            for (float d = 2f; d < MathF.Min(nearest, Farthest); d += Step)
                if (height(pool.X + dir.X * d, pool.Z + dir.Y * d) is { } h && h > pool.Y + 4f) { nearest = d; way = dir; break; }
        }
        if (nearest > Farthest) return null;
        var side = new Vector2(-way.Y, way.X);

        // Each column's ground going into the cliff, and the lip: the first crest within some metres behind the face
        const int samples = 60;
        var into = new float[Columns + 1, samples];
        for (int c = 0; c <= Columns; c++)
            for (int s = 0; s < samples; s++)
            {
                var p = new Vector2(pool.X, pool.Z) + side * ((c / (float)Columns - 0.5f) * Width * size) + way * (s * Step);
                into[c, s] = height(p.X, p.Y) ?? pool.Y;
            }
        int face = (int)(nearest / Step), crest = face;
        // The lip is the middle's own crest; the sheet is as wide as the rock that reaches it, so no side of it begins in the air
        var most = new float[Columns + 1];
        for (int c = 0; c <= Columns; c++)
        {
            most[c] = float.MinValue;
            for (int s = face; s < Math.Min(samples, face + 14); s++) most[c] = MathF.Max(most[c], into[c, s]);
        }
        float lip = MathF.Min(most[Columns / 2], MathF.Max(most[Columns / 2 - 2], most[Columns / 2 + 2])) - 0.15f;
        if (lip < pool.Y + 4f) return null;
        int first = Columns / 2, last = Columns / 2;
        while (first > 0 && most[first - 1] >= lip - 0.6f) first--;
        while (last < Columns && most[last + 1] >= lip - 0.6f) last++;
        if (last - first < 3) return null;
        for (int s = face; s < Math.Min(samples, face + 14); s++) if (into[Columns / 2, s] >= lip) { crest = s; break; }
        int rows = Math.Max(4, (int)MathF.Ceiling((lip - pool.Y) / 0.8f));
        var out_ = new float[Columns + 1, rows + 1];
        for (int c = 0; c <= Columns; c++)
        {
            float least = crest * Step - 0.75f;
            for (int r = 0; r <= rows; r++)
            {
                float level = lip + (pool.Y - lip) * r / rows, d = least + 0.75f;
                // (a bank lower than a person at one side of the pool is no ledge: it pulled the fall's foot out over the grass)
                for (int s = 0; s < samples; s++) if (into[c, s] >= MathF.Max(level - 1.7f, pool.Y + 1.7f) && level > pool.Y + 2.1f) { d = s * Step; break; }
                // It never runs back under a ledge: what fell clear of one stays clear
                least = MathF.Min(least, d - 0.75f);
                out_[c, r] = MathF.Max(least, 1f);
            }
        }
        // One leap from the lip: the flattest throw that clears every ledge under it, as falling water draws it. Kept to
        // the rock step by step it ran down the cliff in a zigzag
        float thrown = 0.28f;
        for (int c = first; c <= last; c++)
            for (int r = 1; r <= rows; r++)
            {
                float fell = (lip - pool.Y) * r / rows;
                if (lip - fell > pool.Y + 3f) thrown = MathF.Max(thrown, (out_[c, 0] - out_[c, r]) / MathF.Sqrt(fell));
            }
        thrown = MathF.Min(thrown, MostThrown);
        for (int c = 0; c <= Columns; c++)
            for (int r = 1; r <= rows; r++)
                out_[c, r] = MathF.Max(1f, MathF.Min(out_[c, r], out_[c, 0] - thrown * MathF.Sqrt((lip - pool.Y) * r / rows)));
        for (int pass = 0; pass < 3; pass++)
            for (int r = 0; r <= rows; r++)
            {
                float before = out_[0, r];
                for (int c = 1; c < Columns; c++) { float here = out_[c, r]; out_[c, r] = MathF.Min(here, (before + 2 * here + out_[c + 1, r]) / 4f); before = here; }
            }

        var sheet = new OpenVertices((rows + 3) * Columns * 6 + 200);
        Vector3 At(int c, float d, float y)
        {
            var p = new Vector2(pool.X, pool.Z) + side * ((c / (float)Columns - 0.5f) * Width * size) + way * d;
            return new Vector3(p.X, y, p.Y);
        }
        var facing = new Vector3(-way.X, 0.15f, -way.Y);
        void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector2 ua, Vector2 ub, Vector2 uc, Vector2 ud, Vector3 n)
        {
            sheet.Add(a, n, ua, Color.White); sheet.Add(b, n, ub, Color.White); sheet.Add(c, n, uc, Color.White);
            sheet.Add(a, n, ua, Color.White); sheet.Add(c, n, uc, Color.White); sheet.Add(d, n, ud, Color.White);
        }
        for (int c = first; c < last; c++)
        {
            float u0 = (c - first) / (float)(last - first), u1 = (c + 1 - first) / (float)(last - first);
            // It curls over the lip out of the rock
            Quad(At(c, out_[c, 0] + 1.1f, lip - 0.15f), At(c + 1, out_[c + 1, 0] + 1.1f, lip - 0.15f), At(c + 1, out_[c + 1, 0], lip), At(c, out_[c, 0], lip),
                new(u0, -1.1f), new(u1, -1.1f), new(u1, 0f), new(u0, 0f), Vector3.UnitY);
            for (int r = 0; r < rows; r++)
            {
                float y0 = lip + (pool.Y - lip) * r / rows, y1 = lip + (pool.Y - lip) * (r + 1) / rows;
                Quad(At(c, out_[c, r], y0), At(c + 1, out_[c + 1, r], y0), At(c + 1, out_[c + 1, r + 1], y1), At(c, out_[c, r + 1], y1),
                    new(u0, lip - y0), new(u1, lip - y0), new(u1, lip - y1), new(u0, lip - y1), facing);
            }
        }
        // The froth where it comes down
        float foot = out_[Columns / 2, rows], wide = Width * size * 0.75f;
        var middle = At(Columns / 2, foot, pool.Y + 0.05f);
        for (int k = 0; k < 20; k++)
        {
            float a0 = k * MathF.Tau / 20f, a1 = (k + 1) * MathF.Tau / 20f;
            Vector3 Rim(float a) => middle + new Vector3(side.X * MathF.Cos(a) * wide - way.X * MathF.Sin(a) * wide * 0.7f, 0f, side.Y * MathF.Cos(a) * wide - way.Y * MathF.Sin(a) * wide * 0.7f);
            sheet.Add(middle, Vector3.UnitY, new(20f, 0f), Color.White);
            sheet.Add(Rim(a0), Vector3.UnitY, new(20f + MathF.Cos(a0), MathF.Sin(a0)), Color.White);
            sheet.Add(Rim(a1), Vector3.UnitY, new(20f + MathF.Cos(a1), MathF.Sin(a1)), Color.White);
        }
        return sheet;
    }

    /// <summary>The falls in view, with the water's own light set.</summary>
    public void Draw(OpenView view, Vector3 eye, Material material)
    {
        Triangles = 0;
        if (falls.Count == 0) return;
        Rlgl.DisableBackfaceCulling();
        foreach (var (mesh, min, max) in falls)
        {
            if (Vector3.Distance(eye, (min + max) / 2f) > Reach || !view.Sees(min, max)) continue;
            Raylib.DrawMesh(mesh, material, Matrix4x4.Identity);
            Triangles += mesh.TriangleCount;
        }
        Rlgl.EnableBackfaceCulling();
    }

    public void Unload() => Use(null);
}
