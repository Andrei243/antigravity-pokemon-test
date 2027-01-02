using PokemonPlatinumEngine.OpenWorld;
using Body = PokemonPlatinumEngine.OpenWorld.OpenBody;

namespace OpenWorldBake;

/// <summary>What a bake of the navigation mesh found, as counts (plan 32 · OW4): what the baker prints.</summary>
public sealed class NavReport
{
    public int Triangles, Walkable, Steps, Steep, Columns, Spans, Swum, Unclear, Walled, Polygons, Portals, StepLinks, DropLinks, SwimLinks, Untaken, Pieces, Largest;

    /// <summary>The mount's links (plan 34 · PD2), made only for a region that is ridden.</summary>
    public int HopLinks, HighJumpLinks, ClimbLinks, GlideLinks;

    public override string ToString() =>
        $"{Triangles} triangles of level 0 and the boxes' tops: {Walkable} walkable ({Steps} of them a steep band no higher than a step), {Steep} too steep or facing down; "
        + $"{Columns} columns of {NavBake.Cell} m with {Spans} places a body stands ({Swum} of them swum), {Unclear} under something lower than a body, {Walled} nearer a wall than a body's radius; "
        + $"{Polygons} polygons, {Portals} shared edges each way, {StepLinks} steps, {DropLinks} drops and {SwimLinks} swims off the mesh ({Untaken} more the body does not take); "
        + $"{Pieces} pieces joined by walking and drops, the largest {Largest} polygons"
        + (HopLinks + HighJumpLinks + ClimbLinks + GlideLinks > 0
            ? $"; the mount's {HopLinks} hops, {HighJumpLinks} high jumps, {ClimbLinks} climbs and {GlideLinks} glides" : "");
}

/// <summary>
/// The navigation mesh's bake (plan 32, "The navigation mesh"; OW4), from level 0's own ground of every chunk and the
/// tops of the map's boxes, as Recast bakes one from a collision mesh:
/// <list type="number">
/// <item>Each triangle is <b>walked</b> where the capsule stands on it without sliding (under 40°, or a steep band no
/// higher than a step, as <see cref="Body.IsAStep"/> takes it), and <b>passed</b> where it is walked or lies
/// under water deeper than the body swims.</item>
/// <item>On the world's own grid of <see cref="Cell"/> columns, every walked triangle (or one under water that is swum)
/// that a column's middle meets is a <b>span</b>, a place a body stands, where it has its clearance there: nothing over
/// the feet lower than its height, nothing nearer its three spheres than its radius but walkable ground, as its pushes
/// take it. A column may hold several (a cave's floor under a hill's top): the mesh is layered.</item>
/// <item>A span is joined to the span of the next column east and south whose triangle is come to from its own through
/// passed triangles nearby (the surface itself, never a guess by heights).</item>
/// <item>The joined spans are covered by rectangles of up to <see cref="MostCells"/> columns a side within one chunk, all
/// swum or none, row by row from the north-west: each a polygon, exactly convex on the ground; the edges two share are
/// links each way.</item>
/// <item>From each span's side that joins nothing, probes past it look for ground a step up or any drop down, open at the
/// knees and the head and with nothing over the landing: a link off the mesh (a kerb stepped, a ledge dropped, a way
/// down only), if the game's own body takes it (<see cref="Takes"/>).</item>
/// </list>
/// Every loop goes in the grid's order or the collision mesh's keys, and the one step shared among threads (the links
/// tried) asks each link by itself, so the same chunks bake the same bytes on any machine.
/// </summary>
public static class NavBake
{
    /// <summary>A column's side, in metres: level 0's own cell.</summary>
    public const double Cell = 0.5;

    /// <summary>A polygon's side at most, in columns (4 m): what bounds how far its fan's heights stand off its ground.</summary>
    public const int MostCells = 8;

    /// <summary>How far past a span's side the probes look for ground, in metres.</summary>
    public static readonly double[] Probes = { 0.6, 1.0, 1.6, 2.5, 4.0 };

    /// <summary>The longest drop a link is made for, in metres.</summary>
    public const double MostDrop = 20;

    /// <summary>How many triangles a join of two spans may pass through.</summary>
    private const int MostHops = 8;

    private const int CellMm = 500;
    private const int ChunkCells = OpenMap.ChunkSide / CellMm;

    // The collision mesh's keys, as OpenGround makes them (a chunk's triangle, then a box's after every chunk's)
    private const long BoxKeys = 1L << 62;

    // A triangle as it is worked with, made from what Tris keeps of it
    private readonly struct Tri(OpenVec a, OpenVec b, OpenVec c, bool walked, bool facesUp)
    {
        public readonly bool Walked = walked, FacesUp = facesUp;
        public OpenVec Normal => OpenVec.Cross(b - a, c - a).Normalized();
        public OpenVec Centre => (a + b + c) * (1.0 / 3);
        public double MinX => Math.Min(a.X, Math.Min(b.X, c.X));
        public double MaxX => Math.Max(a.X, Math.Max(b.X, c.X));
        public double MinZ => Math.Min(a.Z, Math.Min(b.Z, c.Z));
        public double MaxZ => Math.Max(a.Z, Math.Max(b.Z, c.Z));

        /// <summary>The height of the triangle's plane over x, z.</summary>
        public double PlaneAt(double x, double z)
        {
            var normal = Normal;
            return a.Y - (normal.X * (x - a.X) + normal.Z * (z - a.Z)) / normal.Y;
        }
    }

    /// <summary>
    /// The triangles of the whole region's collision: 24 million of them in Carpathia, so each is kept as its three
    /// corners' numbers and a byte, and its neighbours in one array for all (kept as an object each, with lists and
    /// dictionaries beside them, they came to more than ten gigabytes).
    /// </summary>
    private sealed class Tris
    {
        private const byte UpFlag = 1, WalkedFlag = 2, PassedFlag = 4;
        private readonly List<OpenPos> points = new();
        private readonly List<(int A, int B, int C)> corners = new();
        private readonly List<byte> flags = new();
        private readonly Dictionary<(int X, int Z), int> firstOfChunk = new();
        private readonly List<int> firstOfBox = new();
        private Dictionary<OpenPos, int>? numbered = new();
        private int[] nextFrom = Array.Empty<int>(), next = Array.Empty<int>();

        public int Count => corners.Count;

        /// <summary>The triangles added from here on are a chunk's, in its own order.</summary>
        public void BeginChunk(int x, int z) => firstOfChunk[(x, z)] = Count;

        /// <summary>The two triangles added after it are the next box's top; none for one that has no top.</summary>
        public void BeginBox(bool top) => firstOfBox.Add(top ? Count : -1);

        public void Add(OpenPos a, OpenPos b, OpenPos c)
        {
            corners.Add((Number(a), Number(b), Number(c)));
            flags.Add(0);
        }

        private int Number(OpenPos p)
        {
            if (numbered!.TryGetValue(p, out int id)) return id;
            points.Add(p);
            return numbered[p] = points.Count - 1;
        }

        public Tri this[int id]
        {
            get
            {
                var (a, b, c) = corners[id];
                return new Tri(OpenVec.Of(points[a]), OpenVec.Of(points[b]), OpenVec.Of(points[c]), (flags[id] & WalkedFlag) != 0, (flags[id] & UpFlag) != 0);
            }
        }

        public void Mark(int id, bool facesUp, bool walked, bool passed) =>
            flags[id] = (byte)((facesUp ? UpFlag : 0) | (walked ? WalkedFlag : 0) | (passed ? PassedFlag : 0));

        /// <summary>The triangle a face of the collision is, by its key; false for one that isn't here (a box's side, a trunk's).</summary>
        public bool TryFind(long key, out int id)
        {
            id = -1;
            if (key >= BoxKeys)
            {
                long box = (key - BoxKeys) / 12, own = (key - BoxKeys) % 12;
                if (own > 1 || box >= firstOfBox.Count || firstOfBox[(int)box] < 0) return false;
                id = firstOfBox[(int)box] + (int)own;
                return true;
            }
            if (!firstOfChunk.TryGetValue(((int)((key >> 24) & 0x7FFFF) - (1 << 18), (int)(key >> 43) - (1 << 18)), out int first)) return false;
            id = first + (int)(key & 0xFFFFFF);
            return true;
        }

        /// <summary>The passed triangles a passed one shares an edge with, lowest first (one it shares two edges with, twice).</summary>
        public ReadOnlySpan<int> Next(int id) => next.AsSpan(nextFrom[id], nextFrom[id + 1] - nextFrom[id]);

        /// <summary>Finds every triangle's neighbours, once all are added and marked.</summary>
        public void Join()
        {
            numbered = null;
            // Every passed triangle's edges, those of one edge put side by side
            int passed = flags.Count(f => (f & PassedFlag) != 0);
            var edges = new long[passed * 3];
            var of = new int[passed * 3];
            int n = 0;
            void Edge(int id, int a, int b)
            {
                edges[n] = (long)Math.Min(a, b) << 32 | (uint)Math.Max(a, b);
                of[n++] = id;
            }
            for (int id = 0; id < Count; id++)
            {
                if ((flags[id] & PassedFlag) == 0) continue;
                var (a, b, c) = corners[id];
                Edge(id, a, b);
                Edge(id, b, c);
                Edge(id, c, a);
            }
            Array.Sort(edges, of);
            nextFrom = new int[Count + 1];
            for (int pass = 0; pass < 2; pass++)
            {
                for (int i = 0, end; i < n; i = end)
                {
                    for (end = i + 1; end < n && edges[end] == edges[i]; end++) { }
                    for (int p = i; p < end; p++)
                        for (int q = i; q < end; q++)
                        {
                            if (p == q) continue;
                            // First how many each has, then each put in its place, the ends moving back to the starts
                            if (pass == 0) nextFrom[of[p]]++;
                            else next[--nextFrom[of[p]]] = of[q];
                        }
                }
                if (pass > 0) break;
                int total = 0;
                for (int id = 0; id <= Count; id++) nextFrom[id] = total += nextFrom[id];
                next = new int[total];
            }
            for (int id = 0; id < Count; id++) Array.Sort(next, nextFrom[id], nextFrom[id + 1] - nextFrom[id]);
        }
    }

    private sealed class Span
    {
        public int Id, I, K, Tri, Polygon = -1, East = -1, South = -1, West = -1, North = -1;
        public double Y, Feet;
        public bool Swim;
        public int Surface = BakedChunk.NoWater;
    }

    /// <summary>
    /// The mesh of a region's level-0 chunks (each <see cref="BakedChunk.Level"/> 0), with the map's boxes and its water
    /// laid by hand, and the solid trunks of <paramref name="trees"/> (<see cref="OpenTrunks"/>), pillars after the boxes as
    /// the game's collision has them. <paramref name="report"/>, if given, is filled with what was found. With
    /// <paramref name="mount"/> (a region that is ridden, plan 34 · PD2) the mount's links are made too (<see cref="MountLinks"/>).
    /// </summary>
    public static OpenNavMesh Build(IEnumerable<BakedChunk> level0, IEnumerable<OpenBox>? boxes = null, IEnumerable<OpenWaterBox>? waters = null,
        NavReport? report = null, IEnumerable<OpenTree>? trees = null, bool mount = false)
    {
        report ??= new NavReport();
        var chunks = level0.OrderBy(c => c.ChunkZ).ThenBy(c => c.ChunkX).ToList();
        var byChunk = new Dictionary<(int, int), BakedChunk>();
        foreach (var chunk in chunks)
        {
            if (chunk.Level != 0) throw new ArgumentException($"chunk {chunk.ChunkX},{chunk.ChunkZ} is level {chunk.Level}: the navigation is baked from level 0");
            if (!byChunk.TryAdd((chunk.ChunkX, chunk.ChunkZ), chunk)) throw new ArgumentException($"chunk {chunk.ChunkX},{chunk.ChunkZ} given twice");
        }
        var boxList = boxes?.ToList() ?? new List<OpenBox>();
        // Every step below goes over the region in rows from its west side to its east: the ground of five rows of chunks is
        // kept, what a row and the furthest look past its side ask, or each row would read its chunks again
        int widest = chunks.Count == 0 ? 0 : chunks.Max(c => c.ChunkX) - chunks.Min(c => c.ChunkX) + 1;
        var ground = new OpenGround((x, z) => byChunk.GetValueOrDefault((x, z)), boxList, waters, trees, Math.Max(OpenGround.MostChunks, 5 * widest));

        // ---------------------------------------------------------------- the triangles, and which are walked and passed
        var tris = new Tris();
        foreach (var chunk in chunks)
        {
            tris.BeginChunk(chunk.ChunkX, chunk.ChunkZ);
            for (int t = 0; t < chunk.GroundTriangles; t++)
                tris.Add(chunk.Vertex(chunk.Indices[t * 3]), chunk.Vertex(chunk.Indices[t * 3 + 1]), chunk.Vertex(chunk.Indices[t * 3 + 2]));
        }
        for (int i = 0; i < boxList.Count; i++)
        {
            // A pillar has no top (a trunk's post, OpenTrunks): nothing walks on it
            tris.BeginBox(!boxList[i].Pillar);
            if (boxList[i].Pillar) continue;
            // A box's top, as OpenGround makes it: its first two triangles
            var lo = boxList[i].Min; var hi = boxList[i].Max;
            OpenPos P(int k) => new((k & 1) == 0 ? lo.X : hi.X, (k & 2) == 0 ? lo.Y : hi.Y, (k & 4) == 0 ? lo.Z : hi.Z);
            tris.Add(P(2), P(6), P(7));
            tris.Add(P(2), P(7), P(3));
        }
        report.Triangles = tris.Count;
        for (int id = 0; id < tris.Count; id++)
        {
            var t = tris[id];
            var (normal, centre) = (t.Normal, t.Centre);
            if (!(normal.Y >= OpenGround.FacesUpY)) { report.Steep++; continue; }
            bool walked = normal.Y >= OpenGround.WalkableY;
            if (!walked && StepBand(ground, normal, centre)) { walked = true; report.Steps++; }
            if (walked) report.Walkable++;
            else report.Steep++;
            tris.Mark(id, true, walked, walked || ground.WaterAt(centre.X, centre.Z) is { } surface && surface - centre.Y > Body.SwimDepth);
        }

        // Triangles that share an edge, both passed
        tris.Join();

        // ---------------------------------------------------------------- the spans, column by column
        int i0 = chunks.Count == 0 ? 0 : chunks.Min(c => c.ChunkX) * ChunkCells, i1 = chunks.Count == 0 ? -1 : (chunks.Max(c => c.ChunkX) + 1) * ChunkCells - 1;
        int k0 = chunks.Count == 0 ? 0 : chunks.Min(c => c.ChunkZ) * ChunkCells, k1 = chunks.Count == 0 ? -1 : (chunks.Max(c => c.ChunkZ) + 1) * ChunkCells - 1;
        var spans = new List<Span>();
        var cells = new Dictionary<(int, int), List<int>>();
        var near = new List<int>();
        double[] spheres = { Body.StepUp + Body.Radius, (Body.StepUp + Body.Height) / 2, Body.Height - Body.Radius };
        for (int k = k0; k <= k1; k++)
            for (int i = i0; i <= i1; i++)
            {
                if (!byChunk.ContainsKey((FloorDiv(i, ChunkCells), FloorDiv(k, ChunkCells)))) continue;
                report.Columns++;
                double x = (i + 0.5) * Cell, z = (k + 0.5) * Cell;
                var column = ground.Column(x, z);
                double? water = ground.WaterAt(x, z);
                foreach (var (y, index) in column)
                {
                    if (!tris.TryFind(ground[index].Key, out int id)) continue;
                    var t = tris[id];
                    if (!t.FacesUp) continue;
                    // Swum where the water is deeper than the body wades anywhere in the column (the capsule refuses a
                    // step into deep water wherever it falls), waded only where it is shallower all over
                    bool swim = water is { } w && (w - y > Body.SwimDepth || DeepestIn(ground, x, z, y) > Body.SwimDepth - 0.02);
                    if (!swim && !t.Walked) continue;
                    double feet = swim ? water!.Value - Body.SwimDepth : y;
                    if (cells.TryGetValue((i, k), out var here) && here.Any(s => Math.Abs(spans[s].Feet - feet) < 0.1)) continue;
                    // Its clearance: nothing over the feet lower than the body, no wall nearer than its radius
                    bool covered = false;
                    foreach (var (yy, _) in column)
                        if (yy > feet + 0.02 && yy <= feet + Body.Height) { covered = true; break; }
                    if (covered) { report.Unclear++; continue; }
                    // The whole column is the body's to stand anywhere in: clear by its radius and half a column, and
                    // walked ground (or water swum) under each of its corners, so a path along a polygon's edge never
                    // grazes a wall or stands on a face that slides
                    if (Walled(ground, near, spheres, x, feet, z, Body.Radius + Cell / 2)) { report.Walled++; continue; }
                    if (!swim && !CornersWalked(ground, tris, x, z, feet)) { report.Walled++; continue; }
                    var span = new Span { Id = spans.Count, I = i, K = k, Tri = id, Y = y, Feet = feet, Swim = swim, Surface = swim ? OpenPos.Millimetres(water!.Value) : BakedChunk.NoWater };
                    spans.Add(span);
                    if (here == null) cells[(i, k)] = here = new List<int>();
                    here.Add(span.Id);
                    report.Spans++;
                    if (swim) report.Swum++;
                }
            }

        // ---------------------------------------------------------------- spans joined east and south through the surface
        var visited = new Dictionary<int, int>();
        var frontier = new Queue<int>();
        bool Joined(Span a, Span b)
        {
            if (Math.Abs(a.Feet - b.Feet) > 0.75) return false;
            if (a.Tri == b.Tri) return true;
            double minX = Math.Min(a.I, b.I) * Cell - Cell, maxX = (Math.Max(a.I, b.I) + 1) * Cell + Cell;
            double minZ = Math.Min(a.K, b.K) * Cell - Cell, maxZ = (Math.Max(a.K, b.K) + 1) * Cell + Cell;
            double lowY = Math.Min(a.Y, b.Y) - 0.75, highY = Math.Max(a.Y, b.Y) + 0.75;
            visited.Clear(); frontier.Clear();
            visited[a.Tri] = 0; frontier.Enqueue(a.Tri);
            while (frontier.Count > 0)
            {
                int t = frontier.Dequeue();
                int hops = visited[t];
                if (hops >= MostHops) continue;
                foreach (int n in tris.Next(t))
                {
                    if (visited.ContainsKey(n)) continue;
                    var nt = tris[n];
                    if (nt.MaxX < minX || nt.MinX > maxX || nt.MaxZ < minZ || nt.MinZ > maxZ || nt.Centre.Y < lowY || nt.Centre.Y > highY) continue;
                    if (n == b.Tri) return true;
                    visited[n] = hops + 1;
                    frontier.Enqueue(n);
                }
            }
            return false;
        }
        foreach (var s in spans)
        {
            foreach (var (di, dk) in new[] { (1, 0), (0, 1) })
            {
                if (!cells.TryGetValue((s.I + di, s.K + dk), out var there)) continue;
                int best = -1;
                double nearest = double.MaxValue;
                foreach (int o in there)
                {
                    var t = spans[o];
                    if ((di == 1 ? t.West : t.North) >= 0) continue;
                    double d = Math.Abs(t.Feet - s.Feet);
                    if (d < nearest && Joined(s, t)) { nearest = d; best = o; }
                }
                if (best < 0) continue;
                if (di == 1) { s.East = best; spans[best].West = s.Id; }
                else { s.South = best; spans[best].North = s.Id; }
            }
        }

        // ---------------------------------------------------------------- rectangles of joined spans: the polygons
        var rects = new List<(int I, int K, int W, int H, Span[,] Spans)>();
        for (int k = k0; k <= k1; k++)
            for (int i = i0; i <= i1; i++)
            {
                if (!cells.TryGetValue((i, k), out var here)) continue;
                foreach (int start in here)
                {
                    var s = spans[start];
                    if (s.Polygon >= 0) continue;
                    int cx = FloorDiv(i, ChunkCells), cz = FloorDiv(k, ChunkCells);
                    bool Fits(Span t, int ii, int kk) => t.Polygon < 0 && t.Swim == s.Swim && FloorDiv(ii, ChunkCells) == cx && FloorDiv(kk, ChunkCells) == cz;
                    var row = new List<Span> { s };
                    while (row.Count < MostCells && row[^1].East >= 0 && Fits(spans[row[^1].East], i + row.Count, k))
                    {
                        row.Add(spans[row[^1].East]);
                        if (!Flat(new List<List<Span>> { row })) { row.RemoveAt(row.Count - 1); break; }
                    }
                    var rowsOf = new List<List<Span>> { row };
                    while (rowsOf.Count < MostCells)
                    {
                        var above = rowsOf[^1];
                        var next = new List<Span>();
                        foreach (var a in above)
                        {
                            if (a.South < 0) break;
                            var b = spans[a.South];
                            if (!Fits(b, a.I, k + rowsOf.Count) || next.Count > 0 && next[^1].East != b.Id) break;
                            next.Add(b);
                        }
                        if (next.Count != above.Count) break;
                        rowsOf.Add(next);
                        if (!Flat(rowsOf)) { rowsOf.RemoveAt(rowsOf.Count - 1); break; }
                    }
                    int w = row.Count, h = rowsOf.Count;
                    var grid = new Span[w, h];
                    for (int r = 0; r < h; r++)
                        for (int c = 0; c < w; c++)
                        {
                            grid[c, r] = rowsOf[r][c];
                            grid[c, r].Polygon = rects.Count;
                        }
                    rects.Add((i, k, w, h, grid));
                }
            }
        report.Polygons = rects.Count;

        var vertexOf = new Dictionary<OpenPos, int>();
        var vertices = new List<OpenPos>();
        int Vertex(OpenPos p)
        {
            if (vertexOf.TryGetValue(p, out int id)) return id;
            vertexOf[p] = vertices.Count;
            vertices.Add(p);
            return vertices.Count - 1;
        }
        // A corner's height: the plane of the span in the corner's column, held within a step of the span's own height
        double GroundAt(Span s, double x, double z) => Math.Clamp(tris[s.Tri].PlaneAt(x, z), s.Y - Body.StepUp, s.Y + Body.StepUp);
        var polygons = new List<OpenNavPolygon>();
        foreach (var (ri, rk, w, h, grid) in rects)
        {
            double x0 = ri * Cell, x1 = (ri + w) * Cell, z0 = rk * Cell, z1 = (rk + h) * Cell;
            var corners = new[]
            {
                Vertex(OpenPos.FromMetres(x0, GroundAt(grid[0, 0], x0, z0), z0)),
                Vertex(OpenPos.FromMetres(x1, GroundAt(grid[w - 1, 0], x1, z0), z0)),
                Vertex(OpenPos.FromMetres(x1, GroundAt(grid[w - 1, h - 1], x1, z1), z1)),
                Vertex(OpenPos.FromMetres(x0, GroundAt(grid[0, h - 1], x0, z1), z1))
            };
            double hx = (x0 + x1) / 2, hz = (z0 + z1) / 2;
            var middle = grid[Math.Min(w / 2, w - 1), Math.Min(h / 2, h - 1)];
            var first = grid[0, 0];
            polygons.Add(new OpenNavPolygon
            {
                Id = polygons.Count, ChunkX = FloorDiv(ri, ChunkCells), ChunkZ = FloorDiv(rk, ChunkCells), Corners = corners,
                Hub = OpenPos.FromMetres(hx, GroundAt(middle, hx, hz), hz), Swim = first.Swim,
                Surface = first.Swim ? grid.Cast<Span>().Max(s => s.Surface) : BakedChunk.NoWater
            });
        }

        // ---------------------------------------------------------------- links across the sides two polygons share
        var shared = new SortedDictionary<(int, int), (double Lo, double Hi, double YLo, double YHi, bool AlongZ)>();
        void Share(Span a, Span b, bool alongZ)
        {
            int p = a.Polygon, q = b.Polygon;
            if (p == q) return;
            // The cell side between them: x fixed and z from lo to hi, or z fixed and x from lo to hi
            double lo = alongZ ? a.K * Cell : a.I * Cell, hi = lo + Cell, y = (a.Y + b.Y) / 2;
            var key = p < q ? (p, q) : (q, p);
            if (shared.TryGetValue(key, out var s))
                shared[key] = (Math.Min(s.Lo, lo), Math.Max(s.Hi, hi), lo < s.Lo ? y : s.YLo, hi > s.Hi ? y : s.YHi, alongZ);
            else shared[key] = (lo, hi, y, y, alongZ);
        }
        foreach (var s in spans)
        {
            if (s.East >= 0) Share(s, spans[s.East], alongZ: true);
            if (s.South >= 0) Share(s, spans[s.South], alongZ: false);
        }
        var links = new List<OpenNavLink>();
        var joinedPolygons = new HashSet<(int, int)>();
        foreach (var ((p, q), (lo, hi, ylo, yhi, alongZ)) in shared)
        {
            // Where the side lies: east of p's rectangle or south of it (either way round: p may be the east or south one)
            var rp = rects[p]; var rq = rects[q];
            double fixedAt = alongZ ? Math.Max(rp.I, rq.I) * Cell : Math.Max(rp.K, rq.K) * Cell;
            var a = alongZ ? OpenPos.FromMetres(fixedAt, ylo, lo) : OpenPos.FromMetres(lo, ylo, fixedAt);
            var b = alongZ ? OpenPos.FromMetres(fixedAt, yhi, hi) : OpenPos.FromMetres(hi, yhi, fixedAt);
            links.Add(new OpenNavLink(p, q, a, b, polygons[q].Swim ? OpenNavFlags.Swim : OpenNavFlags.Walk, false, default));
            links.Add(new OpenNavLink(q, p, a, b, polygons[p].Swim ? OpenNavFlags.Swim : OpenNavFlags.Walk, false, default));
            joinedPolygons.Add((p, q)); joinedPolygons.Add((q, p));
            report.Portals++;
        }

        // ---------------------------------------------------------------- links off the mesh: steps and drops
        // Each pair of polygons keeps its shortest few: the body tries them, and the first it really takes is the link
        var tries = new SortedDictionary<(int, int), List<(double Length, OpenNavLink Link, OpenPos Start)>>();
        foreach (var s in spans)
        {
            foreach (var (dx, dz, joined) in new[] { (1, 0, s.East), (-1, 0, s.West), (0, 1, s.South), (0, -1, s.North) })
            {
                if (joined >= 0) continue;
                double mx = (s.I + 0.5 + dx * 0.5) * Cell, mz = (s.K + 0.5 + dz * 0.5) * Cell;
                foreach (double reach in Probes)
                {
                    double px = mx + dx * reach, pz = mz + dz * reach;
                    if (Landing(ground, tris, s.Feet, px, pz) is not { } landFeet) continue;
                    // The span the landing is in: its column's, at the landing's height
                    int pi = (int)Math.Floor(px / Cell), pk = (int)Math.Floor(pz / Cell);
                    if (!cells.TryGetValue((pi, pk), out var there)) continue;
                    int q = -1;
                    double nearest = 0.3;
                    foreach (int o in there)
                        if (Math.Abs(spans[o].Feet - landFeet) < nearest) { nearest = Math.Abs(spans[o].Feet - landFeet); q = spans[o].Polygon; }
                    if (q < 0 || q == s.Polygon) continue;
                    double dy = landFeet - s.Feet;
                    bool drop = dy < -Body.SnapDown;
                    if (!Open(ground, mx, s.Feet, mz, dx, dz, reach, landFeet, drop)) continue;
                    var flags = (drop ? OpenNavFlags.Drop : OpenNavFlags.Walk) | (polygons[q].Swim ? OpenNavFlags.Swim : OpenNavFlags.None);
                    var from = OpenPos.FromMetres(mx, s.Feet, mz);
                    var link = new OpenNavLink(s.Polygon, q, from, from, flags, true, OpenPos.FromMetres(px, landFeet, pz));
                    double length = Math.Sqrt(reach * reach + dy * dy);
                    if (!joinedPolygons.Contains((s.Polygon, q)))
                    {
                        if (!tries.TryGetValue((s.Polygon, q), out var some)) tries[(s.Polygon, q)] = some = new();
                        int place = some.Count;
                        while (place > 0 && length < some[place - 1].Length - 1e-9) place--;
                        if (place < MostTries)
                        {
                            some.Insert(place, (length, link, OpenPos.FromMetres((s.I + 0.5) * Cell, s.Feet, (s.K + 0.5) * Cell)));
                            if (some.Count > MostTries) some.RemoveAt(MostTries);
                        }
                    }
                    break;
                }
            }
        }
        var off = new SortedDictionary<(int, int), (double Length, OpenNavLink Link)>();
        foreach (var (pair, taken) in Tried(tries, () => new OpenGround((x, z) => byChunk.GetValueOrDefault((x, z)), boxList, waters, trees, 24), report))
            off[pair] = taken;
        foreach (var (_, (_, link)) in off)
        {
            links.Add(link);
            if ((link.Flags & OpenNavFlags.Drop) != 0) report.DropLinks++;
            else if ((link.Flags & OpenNavFlags.Swim) != 0) report.SwimLinks++;
            else report.StepLinks++;
        }
        if (mount) links.AddRange(MountLinks(ground, tris, spans, cells, polygons, joinedPolygons, off, report));
        links.Sort((x, y) => x.From != y.From ? x.From.CompareTo(y.From) : x.To != y.To ? x.To.CompareTo(y.To)
            : x.OffMesh != y.OffMesh ? x.OffMesh.CompareTo(y.OffMesh) : ((byte)x.Flags).CompareTo((byte)y.Flags));

        var mesh = new OpenNavMesh(vertices, polygons, links);
        (report.Pieces, report.Largest) = Pieces(mesh);
        return mesh;
    }

    /// <summary>How far past a span's side the mount's jumps and climbs look for the ground above, in metres.</summary>
    public static readonly double[] RiseProbes = { 0.6, 1.0, 1.6, 2.5 };

    /// <summary>How far out a glide's landing is looked for, in metres: past the drops' probes, as far as the glide reaches.</summary>
    public static readonly double[] GlideProbes = { 6, 9, 12, 16, 20 };

    /// <summary>The highest face a climb is made up, in metres over its foot.</summary>
    public const double MostClimb = 40;

    /// <summary>The least a glide drops, in metres: under it a drop does as well.</summary>
    public const double LeastGlide = 2;

    /// <summary>
    /// The mount's links (plan 34 · PD2; rulings, "The mount on the open world"), from each side of a span on the ground
    /// that joins nothing, one of each kind at most, each a way only a mounted body takes and none where walking or a
    /// step already goes:
    /// <list type="bullet">
    /// <item>a <b>hop</b> (<see cref="OpenNavFlags.Jump"/>) onto walked ground over a step and no more than
    /// <see cref="Body.HopHeight"/> over the feet, a <b>high jump</b> (<see cref="OpenNavFlags.HighJump"/>) onto ground up to
    /// <see cref="Body.HighJumpHeight"/>, the nearest the probes find, open over the takeoff and the landing;</item>
    /// <item>a <b>climb</b> (<see cref="OpenNavFlags.Climb"/>) where the face before the side is climbable
    /// (<see cref="OpenGround.Climbable"/>) every half metre from the knees to the top, onto the walked ground just past
    /// its top;</item>
    /// <item>a <b>glide</b> (<see cref="OpenNavFlags.Glide"/>) off the side to the furthest landing of
    /// <see cref="GlideProbes"/> at least <see cref="LeastGlide"/> under the feet that the glide reaches (the trot's speed
    /// over the sink, with a fifth to spare), its way clear.</item>
    /// </list>
    /// A way down a face is a drop, which every body has. Swimming spans make none.
    /// </summary>
    private static List<OpenNavLink> MountLinks(OpenGround ground, Tris tris, List<Span> spans,
        Dictionary<(int, int), List<int>> cells, List<OpenNavPolygon> polygons, HashSet<(int, int)> joined,
        SortedDictionary<(int, int), (double Length, OpenNavLink Link)> steps, NavReport report)
    {
        var found = new SortedDictionary<(int, int, byte), (double Length, OpenNavLink Link)>();
        var near = new List<int>();
        void Keep(OpenNavLink link, double length, bool longest = false)
        {
            if (joined.Contains((link.From, link.To)) || steps.ContainsKey((link.From, link.To))) return;
            var key = (link.From, link.To, (byte)link.Flags);
            if (!found.TryGetValue(key, out var best) || (longest ? length > best.Length + 1e-9 : length < best.Length - 1e-9)) found[key] = (length, link);
        }
        int PolygonOf(double x, double z, double feet, bool swim)
        {
            int pi = (int)Math.Floor(x / Cell), pk = (int)Math.Floor(z / Cell);
            if (!cells.TryGetValue((pi, pk), out var there)) return -1;
            int q = -1;
            double nearest = 0.3;
            foreach (int o in there)
                if (spans[o].Swim == swim && Math.Abs(spans[o].Feet - feet) < nearest) { nearest = Math.Abs(spans[o].Feet - feet); q = spans[o].Polygon; }
            return q;
        }
        foreach (var s in spans)
        {
            if (s.Swim) continue;
            double cx = (s.I + 0.5) * Cell, cz = (s.K + 0.5) * Cell;
            foreach (var (dx, dz, side) in new[] { (1, 0, s.East), (-1, 0, s.West), (0, 1, s.South), (0, -1, s.North) })
            {
                if (side >= 0) continue;
                double mx = cx + dx * Cell / 2, mz = cz + dz * Cell / 2;
                var from = OpenPos.FromMetres(mx, s.Feet, mz);

                // A hop or a high jump up
                foreach (double reach in RiseProbes)
                {
                    double px = mx + dx * reach, pz = mz + dz * reach;
                    if (Above(ground, s.Feet + Body.HighJumpHeight, px, pz) is not { } top || top <= s.Feet + Body.StepUp + 1e-6) continue;
                    int q = PolygonOf(px, pz, top, swim: false);
                    if (q < 0 || q == s.Polygon) continue;
                    if (!Clear(ground, cx, cz, s.Feet, top + Body.Height) || !Open(ground, mx, s.Feet, mz, dx, dz, reach, top, drop: false)) continue;
                    var flags = top - s.Feet <= Body.HopHeight ? OpenNavFlags.Jump : OpenNavFlags.HighJump;
                    Keep(new OpenNavLink(s.Polygon, q, from, from, flags, true, OpenPos.FromMetres(px, top, pz)), reach);
                    break;
                }

                // A climb up a climbable face
                if (ClimbableAhead(ground, near, mx, s.Feet + 0.8, mz, dx, dz) is { } face)
                    foreach (double reach in RiseProbes)
                    {
                        double px = mx + dx * (face + reach), pz = mz + dz * (face + reach);
                        if (Above(ground, s.Feet + MostClimb, px, pz) is not { } top || top <= s.Feet + Body.HighJumpHeight) continue;
                        int q = PolygonOf(px, pz, top, swim: false);
                        if (q < 0 || q == s.Polygon) continue;
                        bool whole = true;
                        for (double h = s.Feet + 1.3; h < top - 0.3 && whole; h += 0.5)
                            whole = ClimbableAhead(ground, near, mx, h, mz, dx, dz) is not null;
                        if (!whole) break;
                        Keep(new OpenNavLink(s.Polygon, q, from, from, OpenNavFlags.Climb, true, OpenPos.FromMetres(px, top, pz)), top - s.Feet);
                        break;
                    }

                // A glide off a height, as far as it reaches
                for (int g = GlideProbes.Length - 1; g >= 0; g--)
                {
                    double reach = GlideProbes[g];
                    double px = mx + dx * reach, pz = mz + dz * reach;
                    if (Landing(ground, tris, s.Feet, px, pz) is not { } land) continue;
                    double fall = s.Feet - land;
                    if (fall < LeastGlide || reach > fall * Body.TrotSpeed / Body.GlideSink * 0.8) continue;
                    int q = PolygonOf(px, pz, land, swim: false);
                    if (q < 0) q = PolygonOf(px, pz, land, swim: true);
                    if (q < 0 || q == s.Polygon) continue;
                    if (!GlideClear(ground, mx, s.Feet, mz, px, land, pz)) continue;
                    var flags = OpenNavFlags.Glide | (polygons[q].Swim ? OpenNavFlags.Swim : OpenNavFlags.None);
                    Keep(new OpenNavLink(s.Polygon, q, from, from, flags, true, OpenPos.FromMetres(px, land, pz)), reach, longest: true);
                    break;
                }
            }
        }
        var links = new List<OpenNavLink>();
        foreach (var (_, (_, link)) in found)
        {
            if ((link.Flags & OpenNavFlags.Jump) != 0) report.HopLinks++;
            else if ((link.Flags & OpenNavFlags.HighJump) != 0) report.HighJumpLinks++;
            else if ((link.Flags & OpenNavFlags.Climb) != 0) report.ClimbLinks++;
            else report.GlideLinks++;
            links.Add(link);
        }
        return links;
    }

    /// <summary>The highest walkable ground at x, z no higher than <paramref name="highest"/>, with nothing over it lower than a body; null where there is none, or water stands over it.</summary>
    private static double? Above(OpenGround ground, double highest, double x, double z)
    {
        double? roof = null;
        foreach (var (y, index) in ground.Column(x, z))
        {
            var face = ground[index];
            if (y > highest + 1e-6 || !face.FacesUp) { roof = y; continue; }
            if (!face.Walkable) return null;
            if (roof is { } r && r - y < Body.Height) return null;
            if (ground.WaterAt(x, z) is { } w && w > y) return null;
            return y;
        }
        return null;
    }

    /// <summary>Whether nothing stands over x, z between two heights (the takeoff's column, open to the jump's top).</summary>
    private static bool Clear(OpenGround ground, double x, double z, double feet, double top)
    {
        foreach (var (y, _) in ground.Column(x, z))
            if (y > feet + 0.02 && y <= top) return false;
        return true;
    }

    /// <summary>
    /// How far along dx, dz from x, z at height y the nearest face is, where it is a climbable face (steep, of
    /// <see cref="OpenGround.Climbable"/>) within a metre; null where none is.
    /// </summary>
    private static double? ClimbableAhead(OpenGround ground, List<int> near, double x, double y, double z, double dx, double dz)
    {
        if (ground.Raycast(new OpenVec(x, y, z), new OpenVec(dx, 0, dz), 1.0) is not { } hit) return null;
        var at = new OpenVec(x + dx * hit, y, z + dz * hit);
        ground.Near(at.X, at.Z, 0.2, near);
        foreach (int i in near)
        {
            var t = ground[i];
            if (t.Walkable || !ground.Climbable(i)) continue;
            var gap = OpenTriangles.ClosestPoint(at, t.A, t.B, t.C) - at;
            if (gap.X * gap.X + gap.Y * gap.Y + gap.Z * gap.Z < 0.05 * 0.05) return hit;
        }
        return null;
    }

    /// <summary>Whether a glide's line from the takeoff to the landing passes through nothing at the knees and at the head.</summary>
    private static bool GlideClear(OpenGround ground, double x0, double y0, double z0, double x1, double y1, double z1)
    {
        foreach (double over in new[] { Body.StepUp + 0.2, Body.Height - 0.25 })
        {
            var a = new OpenVec(x0, y0 + over, z0);
            var b = new OpenVec(x1, y1 + over, z1);
            var way = b - a;
            double length = Math.Sqrt(way.X * way.X + way.Y * way.Y + way.Z * way.Z);
            if (ground.Raycast(a, way * (1 / length), length) is not null) return false;
        }
        foreach (var (yy, _) in ground.Column(x1, z1))
            if (yy > y1 + 0.05 && yy <= y1 + Body.Height) return false;
        return true;
    }

    private static int FloorDiv(int value, int by) => (int)Math.Floor(value / (double)by);

    /// <summary>How far a span may stand off the surface drawn between its rectangle's four corner spans, in metres.</summary>
    public const double MostBend = 0.1;

    /// <summary>
    /// Whether a rectangle of spans (rows north to south, each west to east) is flat enough to be one polygon: every
    /// span within <see cref="MostBend"/> of the surface between its corners' (bilinear), so a polygon's fan from its
    /// hub to its corners keeps to its ground on a ridge or in a hollow as on a slope.
    /// </summary>
    private static bool Flat(List<List<Span>> rows)
    {
        int h = rows.Count, w = rows[0].Count;
        double y00 = rows[0][0].Y, y10 = rows[0][w - 1].Y, y01 = rows[h - 1][0].Y, y11 = rows[h - 1][w - 1].Y;
        for (int r = 0; r < h; r++)
            for (int c = 0; c < w; c++)
            {
                double u = w > 1 ? c / (double)(w - 1) : 0, v = h > 1 ? r / (double)(h - 1) : 0;
                double expected = (y00 * (1 - u) + y10 * u) * (1 - v) + (y01 * (1 - u) + y11 * u) * v;
                if (Math.Abs(rows[r][c].Y - expected) > MostBend) return false;
            }
        return true;
    }

    /// <summary>A steep face stood on as ground, as the capsule takes it at the face's middle (<see cref="Body.IsAStep"/>).</summary>
    private static bool StepBand(OpenGround ground, OpenVec n, OpenVec c) => Body.IsAStep(ground, n, c.X, c.Y, c.Z);

    /// <summary>Whether a body with its feet at x, y, z has a face that isn't walkable ground nearer one of its three spheres than its radius.</summary>
    private static bool Walled(OpenGround ground, List<int> near, double[] spheres, double x, double y, double z, double radius)
    {
        ground.Near(x, z, radius + 0.1, near);
        foreach (double above in spheres)
        {
            var centre = new OpenVec(x, y + above, z);
            foreach (int i in near)
            {
                var t = ground[i];
                if (t.Walkable) continue;
                if (centre.X + radius < t.MinX || centre.X - radius > t.MaxX || centre.Z + radius < t.MinZ || centre.Z - radius > t.MaxZ
                    || centre.Y + Body.Radius < t.MinY || centre.Y - Body.Radius > t.MaxY) continue;
                var away = centre - OpenTriangles.ClosestPoint(centre, t.A, t.B, t.C);
                // Measured along the ground: a sphere's radius up and down, the radius asked for across
                double across = away.X * away.X + away.Z * away.Z;
                if (across < (radius - 0.001) * (radius - 0.001) && Math.Abs(away.Y) < Body.Radius) return true;
            }
        }
        return false;
    }

    /// <summary>The deepest the water stands over the ground in the column round x, z (its corners, side middles and middle), ground near y; nought where there is none.</summary>
    private static double DeepestIn(OpenGround ground, double x, double z, double y)
    {
        double deepest = 0;
        for (int dz = -1; dz <= 1; dz++)
            for (int dx = -1; dx <= 1; dx++)
            {
                double cx = x + dx * (Cell / 2 - 0.01), cz = z + dz * (Cell / 2 - 0.01);
                if (ground.WaterAt(cx, cz) is not { } surface) continue;
                double bed = ground.Footing(cx, cz, y + Body.StepUp, y - 2)?.Y ?? y - 2;
                deepest = Math.Max(deepest, surface - bed);
            }
        return deepest;
    }

    /// <summary>
    /// Whether walked ground lies under the column round x, z, at its corners, the middles of its sides and its own
    /// middle, within a step over the feet or a snap under them: a hole in the land where a carve's shell is thinner
    /// than a cell (OW2's finding) is never stood over.
    /// </summary>
    private static bool CornersWalked(OpenGround ground, Tris tris, double x, double z, double feet)
    {
        foreach (var (dx, dz) in new[] { (-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1) })
        {
            // A hair inside the corner, so the face found is the column's own
            double cx = x + dx * (Cell / 2 - 0.01), cz = z + dz * (Cell / 2 - 0.01);
            bool found = false;
            foreach (var (y, index) in ground.Column(cx, cz))
            {
                if (y > feet + Body.StepUp + 1e-6) continue;
                if (y < feet - Body.SnapDown) break;
                if (tris.TryFind(ground[index].Key, out int id) && tris[id].Walked) { found = true; break; }
                if (ground[index].FacesUp) break;   // the highest ground there slides
            }
            if (!found) return false;
        }
        return true;
    }

    /// <summary>
    /// Where feet at <paramref name="feet"/> land at x, z: the highest ground there no more than a step over them and no
    /// more than <see cref="MostDrop"/> under them, walkable (never a steep band, whose foot slides) or under water deep
    /// enough to swim, and the feet's height on it; null where there is none, or what is highest there is neither.
    /// </summary>
    private static double? Landing(OpenGround ground, Tris tris, double feet, double x, double z)
    {
        double? water = ground.WaterAt(x, z);
        foreach (var (y, index) in ground.Column(x, z))
        {
            var face = ground[index];
            if (!face.FacesUp) continue;
            bool swim = water is { } w && w - y > Body.SwimDepth;
            double at = swim ? water!.Value - Body.SwimDepth : y;
            if (at > feet + Body.StepUp + 1e-6) continue;
            if (at < feet - MostDrop) return null;
            if (!swim && !face.Walkable) return null;
            return at;
        }
        return null;
    }

    /// <summary>How many ways between two polygons the body tries before there is none.</summary>
    public const int MostTries = 4;

    /// <summary>
    /// The first way of each pair that the game's own body takes (<see cref="Takes"/>). The probes say where a link could
    /// lead; whether a body a third of a metre round gets through the gap, and over the rim before the drop, only it can
    /// say (found 2027-01-02: one link in thirty led over a low lip whose near face slides, or between a table and its
    /// flower box). Every link is tried on its own, so the threads they are shared among change nothing of what comes out.
    /// </summary>
    private static List<((int, int) Pair, (double Length, OpenNavLink Link) Taken)> Tried(
        SortedDictionary<(int, int), List<(double Length, OpenNavLink Link, OpenPos Start)>> tries, Func<OpenGround> groundOf, NavReport report)
    {
        // (near one another together, so that each thread's ground stays a few chunks)
        var pairs = tries.OrderBy(t => FloorDiv(t.Value[0].Start.Z, OpenMap.ChunkSide)).ThenBy(t => FloorDiv(t.Value[0].Start.X, OpenMap.ChunkSide)).ThenBy(t => t.Key).ToArray();
        var taken = new (double Length, OpenNavLink Link)?[pairs.Length];
        const int lot = 256;
        Parallel.For(0, (pairs.Length + lot - 1) / lot, new ParallelOptions { MaxDegreeOfParallelism = Math.Max(1, Math.Min(6, Environment.ProcessorCount / 2)) }, groundOf, (l, _, ground) =>
        {
            for (int i = l * lot; i < Math.Min(pairs.Length, (l + 1) * lot); i++)
                foreach (var (length, link, start) in pairs[i].Value)
                    if (Takes(ground, start, link)) { taken[i] = (length, link); break; }
            return ground;
        }, _ => { });
        report.Untaken = taken.Count(t => t == null);
        return pairs.Zip(taken).Where(p => p.Second != null).Select(p => (p.First.Key, p.Second!.Value)).OrderBy(p => p.Key).ToList();
    }

    /// <summary>
    /// Whether a body that stands at <paramref name="start"/>, in the middle of the span a link leaves from, and walks
    /// straight for its landing comes to rest there, and so does one a hand's breadth to either side of it: nobody walks a
    /// path to the centimetre, and along a steep hillside there was one line that could be walked and none beside it.
    /// </summary>
    public static bool Takes(OpenGround ground, OpenPos start, in OpenNavLink link)
    {
        double dx = link.Land.X - start.X, dz = link.Land.Z - start.Z, far = Math.Sqrt(dx * dx + dz * dz);
        if (far < 1) return true;
        int sideX = (int)Math.Round(-dz / far * 200), sideZ = (int)Math.Round(dx / far * 200);
        return Comes(ground, start, link, 0, 0) && Comes(ground, start, link, sideX, sideZ) && Comes(ground, start, link, -sideX, -sideZ);
    }

    /// <summary>
    /// Whether the body comes to the landing from so many millimetres beside the start, aiming for it at every step as whoever
    /// follows a path does: there in the time the way takes and a little, and on the landing's own ground.
    /// </summary>
    private static bool Comes(OpenGround ground, OpenPos start, in OpenNavLink link, int besideX, int besideZ)
    {
        var grants = (link.Flags & OpenNavFlags.Swim) != 0 ? MovementGrants.Swim : MovementGrants.None;
        var body = new Body(new OpenPos(start.X + besideX, start.Y, start.Z + besideZ), 0);
        const double near = 120;
        double far = Math.Sqrt(body.Pos.GroundDistanceSquared(link.Land));
        // A quarter as long again as the way takes at a walk, and half a second; and never a third of a second with nothing
        // gained: a body that wears its way round a table's corner is one that is held there on another day
        int most = (int)((far / OpenPos.PerMetre / Body.WalkSpeed * 1.25 + 0.5) * Body.TicksPerSecond), gained = 0;
        double closest = double.MaxValue;
        for (int t = 0; ; t++)
        {
            double dx = link.Land.X - body.Pos.X, dz = link.Land.Z - body.Pos.Z, left = Math.Sqrt(dx * dx + dz * dz);
            if (left < near) break;
            if (left < closest - 5) (closest, gained) = (left, t);
            if (t >= most || t - gained > Body.TicksPerSecond / 3) return false;
            body.Step(ground, new OpenInput(dx / left, dz / left), grants);
        }
        // (in the air still, it comes down where it is)
        for (int t = 0; t < 4 * Body.TicksPerSecond && body.Stance == OpenStance.Falling; t++) body.Step(ground, OpenInput.None, grants);
        return Math.Abs(body.Pos.Y - link.Land.Y) < 750;
    }

    /// <summary>
    /// Whether the way from feet at x, y, z out along dx, dz for <paramref name="s"/> metres, and down (or up) to the
    /// feet there, is open: nothing across it at the knees or the head, and nothing in the column over the landing
    /// between it and the body's height over the higher of the two.
    /// </summary>
    /// <summary>Whether the way on the ground from x0, z0 to x1, z1 passes within a body's radius of a trunk's post standing between two heights.</summary>
    private static bool NearATrunk(IReadOnlyList<OpenBox> trunks, double x0, double z0, double x1, double z1, double low, double high)
    {
        double length = Math.Sqrt((x1 - x0) * (x1 - x0) + (z1 - z0) * (z1 - z0));
        int steps = Math.Max(1, (int)Math.Ceiling(length / 0.05));
        foreach (var post in trunks)
        {
            double minX = post.Min.MetresX, maxX = post.Max.MetresX, minZ = post.Min.MetresZ, maxZ = post.Max.MetresZ;
            if (post.Max.MetresY < low || post.Min.MetresY > high) continue;
            if (Math.Max(x0, x1) < minX - Body.Radius || Math.Min(x0, x1) > maxX + Body.Radius
                || Math.Max(z0, z1) < minZ - Body.Radius || Math.Min(z0, z1) > maxZ + Body.Radius) continue;
            for (int i = 0; i <= steps; i++)
            {
                double t = i / (double)steps, px = x0 + (x1 - x0) * t, pz = z0 + (z1 - z0) * t;
                double ox = Math.Max(0, Math.Max(minX - px, px - maxX)), oz = Math.Max(0, Math.Max(minZ - pz, pz - maxZ));
                if (ox * ox + oz * oz < Body.Radius * Body.Radius) return true;
            }
        }
        return false;
    }

    private static bool Open(OpenGround ground, double x, double y, double z, double dx, double dz, double s, double landing, bool drop)
    {
        double top = Math.Max(y, landing);
        foreach (double h in new[] { top + Body.StepUp + 0.1, top + Body.Height - 0.25 })
            if (ground.Raycast(new OpenVec(x, h, z), new OpenVec(dx, 0, dz), s) is not null) return false;
        double px = x + dx * s, pz = z + dz * s;
        // A row of trunks (OpenTrunks) stands closer than a body is wide, and the rays above pass between its posts: the
        // way over the ground keeps a body's radius off every post it passes (none where no tree has a trunk)
        if (ground.Trunks.Count > 0 && NearATrunk(ground.Trunks, x, z, px, pz, Math.Min(y, landing), top + Body.Height)) return false;
        foreach (var (yy, _) in ground.Column(px, pz))
            if (yy > landing + (drop ? 0.05 : 0.02) && yy <= top + Body.Height) return false;
        return true;
    }

    /// <summary>How many pieces the mesh falls into when walked and dropped through both ways (swims aside), and the largest's polygons.</summary>
    public static (int Pieces, int Largest) Pieces(OpenNavMesh mesh, OpenNavFlags allowed = OpenNavFlags.Walk | OpenNavFlags.Drop)
    {
        int n = mesh.Polygons.Count;
        var both = new List<int>[n];
        for (int i = 0; i < n; i++) both[i] = new List<int>();
        foreach (var l in mesh.Links)
            if ((l.Flags & ~allowed) == 0) { both[l.From].Add(l.To); both[l.To].Add(l.From); }
        var seen = new bool[n];
        int pieces = 0, largest = 0;
        for (int s = 0; s < n; s++)
        {
            if (seen[s]) continue;
            pieces++;
            int size = 0;
            var stack = new Stack<int>();
            stack.Push(s); seen[s] = true;
            while (stack.Count > 0)
            {
                size++;
                foreach (int m in both[stack.Pop()])
                    if (!seen[m]) { seen[m] = true; stack.Push(m); }
            }
            largest = Math.Max(largest, size);
        }
        return (pieces, largest);
    }
}
