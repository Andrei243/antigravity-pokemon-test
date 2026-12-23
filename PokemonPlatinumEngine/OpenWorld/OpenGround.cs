using System;
using System.Collections.Generic;
using System.Linq;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// A solid box of an open map (plan 32 · OW3, "the boxes of buildings and props come from the kit"): its corners in
/// millimetres, upright and lined up with the axes. OW5's places lay the kit's buildings and props as these; OW3's
/// tests build their corridors, kerbs and walls of them. Its top is ground like any, its sides walls.
/// </summary>
public sealed record OpenBox(string Name, OpenPos Min, OpenPos Max)
{
    /// <summary>Whether the mount climbs the box's sides (plan 30 · FM12, plan 34 · PD2): a placed cliff, or a test's.</summary>
    public bool Climbable { get; init; }

    /// <summary>
    /// Whether the box is a post of four walls and no top or bottom (a tree's solid trunk, <see cref="OpenTrunks"/>):
    /// nothing stands on it, and its triangles keep the numbers a box's would, its top's and bottom's left unused.
    /// </summary>
    public bool Pillar { get; init; }

    public OpenBox Checked()
    {
        if (Min.X >= Max.X || Min.Y >= Max.Y || Min.Z >= Max.Z) throw new ArgumentException($"the box {Name} has no inside: {Min} to {Max}");
        return this;
    }

    /// <summary>A box from its corners in metres.</summary>
    public static OpenBox Metres(string name, double x0, double y0, double z0, double x1, double y1, double z1) =>
        new OpenBox(name, OpenPos.FromMetres(x0, y0, z0), OpenPos.FromMetres(x1, y1, z1)).Checked();
}

/// <summary>
/// Water laid over an open map by hand (plan 32 · OW3): a rectangle on the ground and its surface's height, in
/// millimetres, beside the water the baker baked into each chunk (OW5's water volumes are these). Where two stand over
/// one place the higher surface is the water's.
/// </summary>
public sealed record OpenWaterBox(string Name, int MinX, int MinZ, int MaxX, int MaxZ, int Level)
{
    public bool Holds(double x, double z) =>
        x * OpenPos.PerMetre >= MinX && x * OpenPos.PerMetre <= MaxX && z * OpenPos.PerMetre >= MinZ && z * OpenPos.PerMetre <= MaxZ;

    /// <summary>A rectangle in metres, x0 to x1 east and z0 to z1 south, with its surface at <paramref name="level"/>.</summary>
    public static OpenWaterBox Metres(string name, double x0, double z0, double x1, double z1, double level) =>
        new(name, OpenPos.Millimetres(x0), OpenPos.Millimetres(z0), OpenPos.Millimetres(x1), OpenPos.Millimetres(z1), OpenPos.Millimetres(level));
}

/// <summary>
/// What the capsule is collided with in an open map (plan 32, "Collision"; OW3): level 0's own ground of each baked
/// chunk (its first <see cref="BakedChunk.GroundTriangles"/>, never the apron or the skirts), read the first time a
/// query comes near it, and the map's solid boxes, each made twelve triangles facing out. Kept in metres in double
/// from their millimetres, in squares of 2 m for the queries. Single-threaded and ours: nothing is answered by a
/// physics engine (decision 2).
/// <para>
/// <b>The answers never hang on the order chunks were read in.</b> Every triangle has a key of its own, its chunk's
/// row, column and number in the chunk (a box's after every chunk's), each square keeps its triangles in the keys'
/// order, and a query reads every chunk whose triangles could reach it before it looks, so a game continued from a
/// save, which reads its chunks in another order, is answered as the game it was saved from. Where two answers tie
/// (two floors at one height, two walls as deep) the first in that order wins.
/// </para>
/// <para>
/// <b>At most <see cref="MostChunks"/> chunks are kept</b> (unless whoever makes it asks for more): past that the one furthest from what is asked is let go
/// as another is read, and read again if it is come back to. Whole, Carpathia's ground is 24 million triangles and more
/// than five gigabytes, which a long walk through the region came to. By the paragraph above no answer changes; a
/// triangle's index is good until a query somewhere else.
/// </para>
/// GPU-free.
/// </summary>
public sealed class OpenGround
{
    /// <summary>The side of a square of the index, in metres.</summary>
    public const double Square = 2.0;

    /// <summary>How far a chunk's own ground reaches past its east and south borders, in metres (the row it shares with the neighbours there).</summary>
    private const double Reach = 1.0;

    /// <summary>The steepest the capsule stands on without sliding, as the walkable navigation takes it: 40° (cos 40° ≈ 0.766).</summary>
    public const double WalkableY = 0.766;

    /// <summary>What faces up at all: a face whose normal is below this is a wall or a ceiling, never stood on (decision 14).</summary>
    public const double FacesUpY = 0.05;

    /// <summary>A triangle of the ground: its corners and its normal in metres, its bounds on the ground and its key.</summary>
    public readonly record struct Triangle(OpenVec A, OpenVec B, OpenVec C, OpenVec Normal, long Key,
        double MinX, double MinY, double MinZ, double MaxX, double MaxY, double MaxZ)
    {
        public bool Walkable => Normal.Y >= WalkableY;
        public bool FacesUp => Normal.Y >= FacesUpY;
    }

    private readonly Func<int, int, BakedChunk?>? chunks;
    private readonly HashSet<(int, int)> read = new();
    private int stamp;

    /// <summary>
    /// The most chunks whose triangles are kept at once: a block of eleven by eleven, some 350 m a side, wider than
    /// anything the field asks about round the player.
    /// </summary>
    public const int MostChunks = 128;

    /// <summary>How many this ground keeps: <see cref="MostChunks"/>, or more for a tool that goes over a wide region row by row.</summary>
    private readonly int most;

    // The triangles in lots, a chunk's to a lot and the boxes' in lots of their own, so a chunk is let go whole. A
    // triangle's index is its lot's number and its own in the lot.
    private sealed class Lot(int capacity)
    {
        public readonly List<Triangle> Triangles = new(capacity);
        public readonly List<int> Marks = new(capacity);
        public readonly List<bool> Climbables = new(capacity);
    }

    private const int LotBits = 18, LotSize = 1 << LotBits;
    private readonly List<Lot?> lots = new();
    private readonly Stack<int> freeLots = new();
    private readonly Dictionary<(int X, int Z), int> lotOfChunk = new();
    private int boxLot = -1;

    private int NewLot(int capacity)
    {
        var lot = new Lot(capacity);
        if (freeLots.TryPop(out int free))
        {
            lots[free] = lot;
            return free;
        }
        if (lots.Count >= 1 << (31 - LotBits)) throw new InvalidOperationException("the ground has more lots of triangles than its indices can number");
        lots.Add(lot);
        return lots.Count - 1;
    }

    private void ClearMarks()
    {
        foreach (var lot in lots)
            if (lot != null)
                for (int i = 0; i < lot.Marks.Count; i++) lot.Marks[i] = 0;
    }

    /// <summary>Whether this query has met a triangle already, noting that it has now.</summary>
    private bool Marked(int index)
    {
        var marks = lots[index >> LotBits]!.Marks;
        int own = index & (LotSize - 1);
        if (marks[own] == stamp) return true;
        marks[own] = stamp;
        return false;
    }

    private Triangle At(int index) => lots[index >> LotBits]!.Triangles[index & (LotSize - 1)];
    private readonly Dictionary<(int, int), List<int>> squares = new();
    private readonly Dictionary<(int, int), int[]> water = new();
    private readonly List<OpenWaterBox> waterBoxes = new();

    /// <summary>
    /// The ground of a map: level 0 of each chunk as <paramref name="level0"/> gives it (null where the map has none),
    /// and the boxes. Either may be empty. The trunks of <paramref name="trees"/> that have them (<see cref="OpenTrunks"/>)
    /// are pillars after every box, their feet found on the ground and the boxes before them.
    /// </summary>
    public OpenGround(Func<int, int, BakedChunk?>? level0, IEnumerable<OpenBox>? boxes = null, IEnumerable<OpenWaterBox>? waters = null,
        IEnumerable<OpenTree>? trees = null, int most = MostChunks)
    {
        this.most = Math.Max(1, most);
        chunks = level0;
        long key = BoxKeys;
        foreach (var box in boxes ?? Enumerable.Empty<OpenBox>())
        {
            AddBox(box.Checked(), key, box.Climbable, box.Pillar);
            key += 12;
        }
        waterBoxes.AddRange(waters ?? Enumerable.Empty<OpenWaterBox>());
        if (trees != null)
        {
            Trunks = OpenTrunks.Pillars(trees, this);
            foreach (var pillar in Trunks)
            {
                AddBox(pillar.Checked(), key, false, true);
                key += 12;
            }
        }
        HasAnything = chunks != null || TrianglesRead > 0 || waterBoxes.Count > 0;
    }

    /// <summary>The trees' trunks made pillars of the collision (<see cref="OpenTrunks"/>), after the boxes; none where no tree has one.</summary>
    public IReadOnlyList<OpenBox> Trunks { get; } = Array.Empty<OpenBox>();

    /// <summary>A map's ground: its land's level 0, its boxes and water, and its trees' solid trunks.</summary>
    public static OpenGround Of(OpenMap map) =>
        new(map.Land is { } land ? (x, z) => land.Chunk(x, z, 0) : null, map.Solids, map.Waters, map.Trees)
        { baked = map.Land is { } whole ? whole.Has : null };

    private Func<int, int, bool>? baked;

    /// <summary>
    /// Whether a column lies past the baked land (plan 33 · GL8: an island's sea runs on to the horizon as a picture, and
    /// a body afloat stops where the bake does): no chunk of the land there and no water laid by hand. Never for a ground
    /// with no baked land.
    /// </summary>
    public bool PastTheLand(double x, double z) =>
        baked is { } has && !has(ChunkOf(x), ChunkOf(z)) && !waterBoxes.Exists(b => b.Holds(x, z));

    /// <summary>Whether there is any ground at all: a map with none (OW1's empty maps) is a place to stand, not to fall through.</summary>
    public bool HasAnything { get; }

    /// <summary>The triangles kept now (boxes' and chunks').</summary>
    public int TrianglesRead { get; private set; }

    /// <summary>The chunks whose triangles are kept now.</summary>
    public int ChunksKept => lotOfChunk.Count;

    // A box's triangles come after every chunk's
    private const long BoxKeys = 1L << 62;

    private static long KeyOf(int chunkX, int chunkZ, int t) =>
        ((((long)(chunkZ + (1 << 18)) << 19) | (long)(chunkX + (1 << 18))) << 24) | (long)t;

    private void AddBox(OpenBox box, long key, bool climbable, bool pillar)
    {
        var lo = OpenVec.Of(box.Min);
        var hi = OpenVec.Of(box.Max);
        OpenVec P(int i) => new((i & 1) == 0 ? lo.X : hi.X, (i & 2) == 0 ? lo.Y : hi.Y, (i & 4) == 0 ? lo.Z : hi.Z);
        // Each face counter-clockwise seen from outside, two triangles each
        int[][] faces =
        {
            new[] { 2, 6, 7, 3 },   // top (+y)
            new[] { 0, 1, 5, 4 },   // bottom (−y)
            new[] { 4, 5, 7, 6 },   // south (+z)
            new[] { 0, 2, 3, 1 },   // north (−z)
            new[] { 1, 3, 7, 5 },   // east (+x)
            new[] { 0, 4, 6, 2 },   // west (−x)
        };
        for (int face = 0; face < faces.Length; face++)
        {
            var f = faces[face];
            // A pillar's top and bottom are left out, their numbers unused
            if (pillar && face < 2)
            {
                key += 2;
                continue;
            }
            if (boxLot < 0 || lots[boxLot]!.Triangles.Count + 2 > LotSize) boxLot = NewLot(12);
            Add(boxLot, P(f[0]), P(f[1]), P(f[2]), key++, climbable);
            Add(boxLot, P(f[0]), P(f[2]), P(f[3]), key++, climbable);
        }
    }

    private void Add(int lotNumber, OpenVec a, OpenVec b, OpenVec c, long key, bool climbable)
    {
        var normal = OpenVec.Cross(b - a, c - a).Normalized();
        var t = new Triangle(a, b, c, normal, key,
            Math.Min(a.X, Math.Min(b.X, c.X)), Math.Min(a.Y, Math.Min(b.Y, c.Y)), Math.Min(a.Z, Math.Min(b.Z, c.Z)),
            Math.Max(a.X, Math.Max(b.X, c.X)), Math.Max(a.Y, Math.Max(b.Y, c.Y)), Math.Max(a.Z, Math.Max(b.Z, c.Z)));
        var lot = lots[lotNumber]!;
        int index = lotNumber << LotBits | lot.Triangles.Count;
        lot.Triangles.Add(t);
        lot.Marks.Add(0);
        lot.Climbables.Add(climbable);
        TrianglesRead++;
        for (int z = Cell(t.MinZ); z <= Cell(t.MaxZ); z++)
            for (int x = Cell(t.MinX); x <= Cell(t.MaxX); x++)
            {
                if (!squares.TryGetValue((x, z), out var list)) squares[(x, z)] = list = new List<int>();
                list.Add(index);
                unsorted.Add((x, z));
            }
    }

    // The squares given triangles since they were last put in the keys' order (every key is its own, so the order is whole)
    private readonly HashSet<(int, int)> unsorted = new();

    private void SortIfNeeded()
    {
        if (unsorted.Count == 0) return;
        foreach (var square in unsorted) squares[square].Sort((p, q) => At(p).Key.CompareTo(At(q).Key));
        unsorted.Clear();
    }

    /// <summary>
    /// Lets go of the chunk furthest from the chunks a query is about to look at, never one of those; false when only
    /// those are kept (a query wider than the most kept reads all it needs).
    /// </summary>
    private bool LetTheFurthestGo(int cx0, int cz0, int cx1, int cz1)
    {
        (int X, int Z)? furthest = null;
        long far = 0;
        foreach (var (x, z) in lotOfChunk.Keys)
        {
            long dx = Math.Max(0, Math.Max(cx0 - x, x - cx1)), dz = Math.Max(0, Math.Max(cz0 - z, z - cz1));
            if (dx * dx + dz * dz is var d && d > far) (furthest, far) = ((x, z), d);
        }
        if (furthest is not { } chunk) return false;
        int number = lotOfChunk[chunk];
        var lot = lots[number]!;
        var touched = new HashSet<(int, int)>();
        foreach (var t in lot.Triangles)
            for (int z = Cell(t.MinZ); z <= Cell(t.MaxZ); z++)
                for (int x = Cell(t.MinX); x <= Cell(t.MaxX); x++) touched.Add((x, z));
        foreach (var square in touched)
        {
            var list = squares[square];
            list.RemoveAll(i => i >> LotBits == number);
            if (list.Count > 0) continue;
            squares.Remove(square);
            unsorted.Remove(square);
        }
        TrianglesRead -= lot.Triangles.Count;
        lots[number] = null;
        freeLots.Push(number);
        lotOfChunk.Remove(chunk);
        read.Remove(chunk);
        water.Remove(chunk);
        return true;
    }

    private static int Cell(double v) => (int)Math.Floor(v / Square);
    private static int ChunkOf(double v) => (int)Math.Floor(v / (OpenMap.ChunkSide / (double)OpenPos.PerMetre));

    /// <summary>Reads every chunk whose ground could lie between two corners on the ground, before anything there is asked.</summary>
    private void ReadAround(double x0, double z0, double x1, double z1)
    {
        if (chunks == null) return;
        int cx0 = ChunkOf(x0 - Reach), cx1 = ChunkOf(x1), cz0 = ChunkOf(z0 - Reach), cz1 = ChunkOf(z1);
        for (int cz = cz0; cz <= cz1; cz++)
            for (int cx = cx0; cx <= cx1; cx++)
            {
                if (!read.Add((cx, cz))) continue;
                if (chunks(cx, cz) is not { } chunk) continue;
                while (lotOfChunk.Count >= most && LetTheFurthestGo(cx0, cz0, cx1, cz1)) { }
                if (chunk.Level != 0) throw new InvalidOperationException($"the ground of chunk {cx},{cz} must be level 0, not {chunk.Level}");
                if (chunk.GroundTriangles > LotSize) throw new InvalidOperationException($"chunk {cx},{cz} has {chunk.GroundTriangles} triangles, more than the {LotSize} a lot numbers");
                int lot = lotOfChunk[(cx, cz)] = NewLot(chunk.GroundTriangles);
                for (int t = 0; t < chunk.GroundTriangles; t++)
                {
                    int ia = chunk.Indices[t * 3], ib = chunk.Indices[t * 3 + 1], ic = chunk.Indices[t * 3 + 2];
                    // Climbable where two corners of three are painted so (plan 30 · FM12)
                    int painted = (chunk.Covers[ia] == OpenCover.ClimbableRock ? 1 : 0) + (chunk.Covers[ib] == OpenCover.ClimbableRock ? 1 : 0)
                        + (chunk.Covers[ic] == OpenCover.ClimbableRock ? 1 : 0);
                    Add(lot, OpenVec.Of(chunk.Vertex(ia)), OpenVec.Of(chunk.Vertex(ib)), OpenVec.Of(chunk.Vertex(ic)), KeyOf(cx, cz, t), painted >= 2);
                }
                if (chunk.HasWater) water[(cx, cz)] = chunk.Water;
            }
    }

    /// <summary>A triangle by its index in what was read (the index a query gives back).</summary>
    public Triangle this[int index] => At(index);

    /// <summary>
    /// Whether the mount climbs a triangle once granted (plan 30 · FM12): a chunk's where two of its corners are painted
    /// <see cref="OpenCover.ClimbableRock"/>, a box's where the box is <see cref="OpenBox.Climbable"/>. Only its steep
    /// faces are climbed; this says nothing of whether it is steep.
    /// </summary>
    public bool Climbable(int index) => lots[index >> LotBits]!.Climbables[index & (LotSize - 1)];

    /// <summary>
    /// The lowest face turned down over a column between two heights, in metres, or null (plan 30 · FM12: what stops a
    /// jump's rise, the inside of a roof or the rock over a cave).
    /// </summary>
    public double? Underside(double x, double z, double bottom, double top)
    {
        ReadAround(x, z, x, z);
        SortIfNeeded();
        if (!squares.TryGetValue((Cell(x), Cell(z)), out var list)) return null;
        double? best = null;
        foreach (int i in list)
        {
            var t = At(i);
            if (t.Normal.Y > -FacesUpY) continue;
            if (x < t.MinX - 1e-9 || x > t.MaxX + 1e-9 || z < t.MinZ - 1e-9 || z > t.MaxZ + 1e-9) continue;
            if (OpenTriangles.HeightIn(x, z, t.A, t.B, t.C) is not { } y) continue;
            if (y < bottom - 1e-9 || y > top + 1e-9) continue;
            if (best == null || y < best) best = y;
        }
        return best;
    }

    /// <summary>
    /// The triangles near a column, each once, in the order of the squares (north to south, west to east) and of the
    /// keys within each: those whose squares lie within <paramref name="reach"/> metres of x, z. Into a list of the
    /// caller's, which is cleared first.
    /// </summary>
    public void Near(double x, double z, double reach, List<int> into)
    {
        into.Clear();
        ReadAround(x - reach, z - reach, x + reach, z + reach);
        SortIfNeeded();
        int x0 = Cell(x - reach), x1 = Cell(x + reach), z0 = Cell(z - reach), z1 = Cell(z + reach);
        if (++stamp == int.MaxValue) { stamp = 1; ClearMarks(); }
        for (int cz = z0; cz <= z1; cz++)
            for (int cx = x0; cx <= x1; cx++)
                if (squares.TryGetValue((cx, cz), out var list))
                    foreach (int t in list)
                    {
                        if (Marked(t)) continue;
                        into.Add(t);
                    }
    }

    /// <summary>
    /// The highest ground facing up at a column between two heights, and its triangle's index: what the capsule
    /// stands on, steep or not (decision 14). A face turned down (a ceiling, the inside of the rock) is never stood on.
    /// With <paramref name="boxes"/> false the land alone is asked, not what is placed on it.
    /// </summary>
    public (double Y, int Triangle)? Footing(double x, double z, double top, double bottom, bool walkableOnly = false, bool boxes = true)
    {
        ReadAround(x, z, x, z);
        SortIfNeeded();
        if (!squares.TryGetValue((Cell(x), Cell(z)), out var list)) return null;
        (double Y, int Triangle)? best = null;
        foreach (int i in list)
        {
            var t = At(i);
            if (walkableOnly ? !t.Walkable : !t.FacesUp) continue;
            if (!boxes && t.Key >= BoxKeys) continue;
            if (x < t.MinX - 1e-9 || x > t.MaxX + 1e-9 || z < t.MinZ - 1e-9 || z > t.MaxZ + 1e-9) continue;
            if (t.MinY > top + 1e-9 || t.MaxY < bottom - 1e-9) continue;
            if (OpenTriangles.HeightIn(x, z, t.A, t.B, t.C) is not { } y) continue;
            if (y > top + 1e-9 || y < bottom - 1e-9) continue;
            if (best == null || y > best.Value.Y) best = (y, i);
        }
        return best;
    }

    /// <summary>
    /// What covers the ground a body stands on at a column between two heights (plan 32 · OW7: the battle's ground is
    /// read from it): the cover of the nearest corner of the footing's triangle, or null where the footing is a box's
    /// (a building, a placed solid) or there is none.
    /// </summary>
    public OpenCover? CoverUnder(double x, double z, double top, double bottom)
    {
        if (Footing(x, z, top, bottom) is not { } footing) return null;
        var t = At(footing.Triangle);
        if (t.Key >= BoxKeys || chunks == null) return null;
        int index = (int)(t.Key & 0xFFFFFF);
        int cx = (int)((t.Key >> 24) & 0x7FFFF) - (1 << 18), cz = (int)(t.Key >> 43) - (1 << 18);
        if (chunks(cx, cz) is not { } chunk) return null;
        OpenCover? best = null;
        double nearest = double.MaxValue;
        for (int k = 0; k < 3; k++)
        {
            int v = chunk.Indices[index * 3 + k];
            var corner = OpenVec.Of(chunk.Vertex(v));
            double d = (corner.X - x) * (corner.X - x) + (corner.Z - z) * (corner.Z - z);
            if (d < nearest) { nearest = d; best = chunk.Covers[v]; }
        }
        return best;
    }

    /// <summary>Every surface a vertical line through x, z meets, either way up, highest first, each height once.</summary>
    public List<(double Y, int Triangle)> Column(double x, double z)
    {
        ReadAround(x, z, x, z);
        SortIfNeeded();
        var hits = new List<(double Y, int Triangle)>();
        if (!squares.TryGetValue((Cell(x), Cell(z)), out var list)) return hits;
        foreach (int i in list)
        {
            var t = At(i);
            if (OpenTriangles.HeightIn(x, z, t.A, t.B, t.C) is { } y) hits.Add((y, i));
        }
        hits.Sort((p, q) => q.Y.CompareTo(p.Y) != 0 ? q.Y.CompareTo(p.Y) : At(p.Triangle).Key.CompareTo(At(q.Triangle).Key));
        for (int i = hits.Count - 1; i > 0; i--)
            if (hits[i - 1].Y - hits[i].Y < 1e-6) hits.RemoveAt(i);
        return hits;
    }

    /// <summary>The water's surface over a column (the baked water's 2 m cell, or a water box's), in metres, or null where there is none; the higher where two are.</summary>
    public double? WaterAt(double x, double z)
    {
        ReadAround(x, z, x, z);
        double? best = null;
        double side = OpenMap.ChunkSide / (double)OpenPos.PerMetre;
        int cx = ChunkOf(x), cz = ChunkOf(z);
        if (water.TryGetValue((cx, cz), out var cells))
        {
            int i = Math.Clamp((int)Math.Floor((x - cx * side) / (side / BakedChunk.WaterCells)), 0, BakedChunk.WaterCells - 1);
            int k = Math.Clamp((int)Math.Floor((z - cz * side) / (side / BakedChunk.WaterCells)), 0, BakedChunk.WaterCells - 1);
            int level = cells[k * BakedChunk.WaterCells + i];
            if (level != BakedChunk.NoWater) best = level / (double)OpenPos.PerMetre;
        }
        foreach (var box in waterBoxes)
            if (box.Holds(x, z) && (best == null || box.Level / (double)OpenPos.PerMetre > best)) best = box.Level / (double)OpenPos.PerMetre;
        return best;
    }

    /// <summary>The nearest hit of a ray within <paramref name="max"/> metres, either face, or null: a line of sight, the camera's arm.</summary>
    public double? Raycast(OpenVec origin, OpenVec dir, double max)
    {
        var end = origin + dir * max;
        double minX = Math.Min(origin.X, end.X), maxX = Math.Max(origin.X, end.X);
        double minZ = Math.Min(origin.Z, end.Z), maxZ = Math.Max(origin.Z, end.Z);
        ReadAround(minX, minZ, maxX, maxZ);
        SortIfNeeded();
        double? best = null;
        if (++stamp == int.MaxValue) { stamp = 1; ClearMarks(); }
        for (int cz = Cell(minZ - 0.01); cz <= Cell(maxZ + 0.01); cz++)
            for (int cx = Cell(minX - 0.01); cx <= Cell(maxX + 0.01); cx++)
            {
                if (!squares.TryGetValue((cx, cz), out var list)) continue;
                foreach (int i in list)
                {
                    if (Marked(i)) continue;
                    var t = At(i);
                    if (OpenTriangles.Ray(origin, dir, t.A, t.B, t.C) is { } hit && hit <= max && (best == null || hit < best)) best = hit;
                }
            }
        return best;
    }
}
