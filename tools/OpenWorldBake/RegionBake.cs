using System.Text.Json;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace OpenWorldBake;

/// <summary>
/// A region's bake (plan 32 · OW2): every chunk of its extent meshed by surface nets at half a metre (level 0) and
/// thinned twice (levels 1 and 2, decision 16), each with its cover, normals, apron, skirts and water, written as
/// <see cref="BakedChunk"/>s under <c>baked/</c> beside an index (<see cref="BakedIndexFile"/>). Each chunk is baked
/// alone and single-threaded; the chunks are baked side by side, which changes nothing of their bytes.
/// </summary>
public static class RegionBake
{
    /// <summary>Level 0's cell, in metres.</summary>
    public const double Cell = 0.5;

    /// <summary>Levels 1 and 2: how far each may stand off level 0, and whether the grasses (and the rocks) may be joined.</summary>
    public static readonly Thinning.Level[] Thinned = { new(0.06, false), new(0.3, true) };

    /// <summary>How far each level's skirts hang, in metres: the finest's only (decision 13); a thinned level hangs none.</summary>
    public static readonly double[] Skirts = { 0.5, 0, 0 };

    public static int Levels => Thinned.Length + 1;

    /// <summary>The region's chunks, as OpenMap.ChunkOf counts them, west to east and then north to south.</summary>
    public static IEnumerable<(int X, int Z)> ChunksOf(OpenWorldFile world)
    {
        var held = world.BakeRing is { } ring ? Held(world, ring) : null;
        for (int z = world.Chunks[1]; z <= world.Chunks[3]; z++)
            for (int x = world.Chunks[0]; x <= world.Chunks[2]; x++)
                if (held == null || held.Contains((x, z))) yield return (x, z);
    }

    /// <summary>
    /// The chunks a region whose <c>bakeRing</c> is given bakes (plan 34 · PD3, option b): those an area's polygon
    /// touches, by a look every two metres over each chunk and each polygon's corners, and every chunk within
    /// <paramref name="ring"/> of one, within the rectangle.
    /// </summary>
    public static HashSet<(int X, int Z)> Held(OpenWorldFile world, int ring)
    {
        var touched = new HashSet<(int X, int Z)>();
        foreach (var area in world.Areas)
        {
            var polygon = area.Polygon.Select(p => new P2(p[0], p[1])).ToList();
            foreach (var p in polygon) touched.Add(((int)Math.Floor(p.X / 32), (int)Math.Floor(p.Z / 32)));
            double x0 = polygon.Min(p => p.X), x1 = polygon.Max(p => p.X), z0 = polygon.Min(p => p.Z), z1 = polygon.Max(p => p.Z);
            for (int cz = (int)Math.Floor(z0 / 32); cz <= (int)Math.Floor(z1 / 32); cz++)
                for (int cx = (int)Math.Floor(x0 / 32); cx <= (int)Math.Floor(x1 / 32); cx++)
                {
                    if (touched.Contains((cx, cz))) continue;
                    bool hit = false;
                    for (int k = 0; k <= 16 && !hit; k++)
                        for (int i = 0; i <= 16 && !hit; i++)
                            hit = Flat.Inside(polygon, cx * 32 + i * 2, cz * 32 + k * 2);
                    if (hit) touched.Add((cx, cz));
                }
        }
        var held = new HashSet<(int X, int Z)>();
        foreach (var (x, z) in touched)
            for (int dz = -ring; dz <= ring; dz++)
                for (int dx = -ring; dx <= ring; dx++)
                {
                    int cx = x + dx, cz = z + dz;
                    if (cx >= world.Chunks[0] && cx <= world.Chunks[2] && cz >= world.Chunks[1] && cz <= world.Chunks[3]) held.Add((cx, cz));
                }
        return held;
    }

    /// <summary>
    /// A chunk's three levels as ChunkMeshes (what --seams and the pictures read), the finest first; with a
    /// <paramref name="coverLand"/> (a season's land, plan 46 · CP16) every level's covers that land's, its shape and its
    /// thinning the year's, so a season moves no vertex.
    /// </summary>
    public static ChunkMesh[] Meshes(TerrainWorld land, OpenWorldFile world, int x, int z, TerrainWorld? coverLand = null)
    {
        int cx = x - world.Chunks[0], cz = z - world.Chunks[1];
        var net = SurfaceNets.Net(land, cx, cz, Cell);
        var finest = SurfaceNets.Finish(land, net, 0, Skirts[0]);
        int n = net.VertexCount;
        var normals = new D3[n];
        for (int v = 0; v < n; v++) normals[v] = new D3(finest.Normals[v * 3], finest.Normals[v * 3 + 1], finest.Normals[v * 3 + 2]);
        var meshes = new ChunkMesh[Levels];
        // (the thinning goes by the year's covers, so a season's levels are the year's triangles)
        var thinned = Thinning.Thin(net, finest.Covers[..n], Thinned);
        if (coverLand != null) finest = SurfaceNets.Finish(coverLand, net, 0, Skirts[0]);
        var covers = finest.Covers[..n];
        meshes[0] = finest;
        for (int l = 0; l < thinned.Count; l++)
        {
            var (chunk, source) = thinned[l];
            // A thinned level keeps the finest's border rows, so it meets a neighbour of any level on the very same
            // vertices: it needs no apron and no skirts (the finest keeps both, which a neighbour's thinned border
            // rows lie exactly under)
            chunk = new RawChunk
            {
                ChunkX = chunk.ChunkX, ChunkZ = chunk.ChunkZ, Cell = chunk.Cell, N = chunk.N,
                Positions = chunk.Positions, Cells = chunk.Cells, Ground = chunk.Ground, Apron = new List<int>()
            };
            meshes[l + 1] = SurfaceNets.Finish(land, chunk, l + 1, Skirts[l + 1],
                source.Select(s => normals[s]).ToArray(), source.Select(s => covers[s]).ToArray(), Thinned[l].MaxError);
        }
        return meshes;
    }

    /// <summary>
    /// A chunk's level 0 alone as the game loads it (plan 32 · OW3): what the capsule collides with, without the
    /// thinning of the far levels; the same bytes as <see cref="Chunk"/>'s first.
    /// </summary>
    public static BakedChunk Finest(TerrainWorld land, OpenWorldFile world, int x, int z)
    {
        int cx = x - world.Chunks[0], cz = z - world.Chunks[1];
        var net = SurfaceNets.Net(land, cx, cz, Cell);
        return ToBaked(SurfaceNets.Finish(land, net, 0, Skirts[0]), x, z, WaterOf(land, x, z));
    }

    /// <summary>A chunk's three levels as the game loads them.</summary>
    public static BakedChunk[] Chunk(TerrainWorld land, OpenWorldFile world, int x, int z)
    {
        var water = WaterOf(land, x, z);
        return Meshes(land, world, x, z).Select(m => ToBaked(m, x, z, water)).ToArray();
    }

    /// <summary>
    /// A season's covers of a chunk's three levels (plan 46 · CP16): each level's vertices' covers under the season's land,
    /// or null for a level whose covers are the year's (<paramref name="year"/>) to the last.
    /// </summary>
    public static OpenCover[]?[] SeasonCovers(TerrainWorld land, TerrainWorld seasonLand, OpenWorldFile world, int x, int z, BakedChunk[] year)
    {
        var meshes = Meshes(land, world, x, z, seasonLand);
        var found = new OpenCover[]?[meshes.Length];
        for (int l = 0; l < meshes.Length; l++)
            if (!meshes[l].Covers.AsSpan().SequenceEqual(year[l].Covers)) found[l] = meshes[l].Covers;
        return found;
    }

    static BakedChunk ToBaked(ChunkMesh mesh, int x, int z, int[] water)
    {
        var normals = new sbyte[mesh.Normals.Length];
        for (int i = 0; i < normals.Length; i++) normals[i] = (sbyte)Math.Clamp(Math.Round(mesh.Normals[i] * 127.0, MidpointRounding.AwayFromZero), -127, 127);
        return new BakedChunk
        {
            ChunkX = x, ChunkZ = z, Level = mesh.Lod, ErrorMm = Mm.Of(mesh.Error),
            Positions = mesh.Positions, Normals = normals, Covers = mesh.Covers, Indices = mesh.Indices,
            GroundTriangles = mesh.GroundTriangles, ApronTriangles = mesh.ApronTriangles, Water = water
        };
    }

    /// <summary>
    /// The water over a chunk, a level for each 2 m cell: the surface of the highest body over the cell's middle,
    /// where it stands over the land at the cell's middle or any of its corners.
    /// </summary>
    public static int[] WaterOf(TerrainWorld land, int x, int z)
    {
        const int cells = BakedChunk.WaterCells;
        double side = 32.0 / cells;
        var water = new int[cells * cells];
        Array.Fill(water, BakedChunk.NoWater);
        if (land.Water.Count == 0) return water;
        for (int k = 0; k < cells; k++)
            for (int i = 0; i < cells; i++)
            {
                double wx = x * 32.0 + (i + 0.5) * side, wz = z * 32.0 + (k + 0.5) * side;
                if (land.WaterAt(wx, wz) is not { } level) continue;
                // A lake in a cave lies where the carve's air is just under its surface
                if (land.Water.OfType<Lake>().Any(l => l.Cave && l.LevelAt(wx, wz) == level))
                {
                    if (land.Field(new D3(wx, level - 0.2, wz)) > 0) water[k * cells + i] = Mm.Of(level);
                    continue;
                }
                double lowest = land.Height(wx, wz);
                foreach (var (dx, dz) in new[] { (-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5) })
                    lowest = Math.Min(lowest, land.Height(wx + dx * side, wz + dz * side));
                if (level > lowest) water[k * cells + i] = Mm.Of(level);
            }
        return water;
    }

    /// <summary>
    /// The solid boxes and the water laid by hand in a region's places (<c>places/*.json</c>, plan 32 · OW5), every map's
    /// in the maps' order: what the navigation mesh is baked with beside the land, as the capsule collides with them.
    /// </summary>
    public static (List<OpenBox> Solids, List<OpenWaterBox> Waters) PlacedOf(RegionDescription description)
    {
        if (!Directory.Exists(Path.Combine(description.Folder, OpenPlaceFiles.Folder))) return (new(), new());
        var maps = OpenPlaceFiles.LoadRegion(description.Folder, withLand: false);
        return (maps.SelectMany(m => m.Solids).ToList(), maps.SelectMany(m => m.Waters).ToList());
    }

    /// <summary>
    /// The trees of a region's places that have solid trunks (<see cref="OpenTrunks"/>), every map's in the maps' order:
    /// the navigation mesh is baked round them as the capsule collides with them. None for a region whose trees are all scenery.
    /// </summary>
    public static List<OpenTree> TrunksOf(RegionDescription description)
    {
        if (!Directory.Exists(Path.Combine(description.Folder, OpenPlaceFiles.Folder))) return new();
        return OpenPlaceFiles.LoadRegion(description.Folder, withLand: false).SelectMany(m => m.Trees).Where(t => t.Trunk).ToList();
    }

    /// <summary>
    /// Every file of the bake, by its path under <c>baked/</c> (<c>index.json</c> and <c>&lt;level&gt;/&lt;x&gt;_&lt;z&gt;.chunk</c>),
    /// with its bytes; only the chunks <paramref name="only"/> keeps, if given (the index still lists them all). With
    /// every chunk, the navigation mesh too (<c>navmesh.bin</c>, plan 32 · OW4, with the places' solids and water since
    /// OW6), what its bake found in <paramref name="navReport"/>.
    /// </summary>
    public static SortedDictionary<string, byte[]> Files(RegionDescription description, Func<int, int, bool>? only = null, NavReport? navReport = null)
    {
        var world = description.World;
        var land = description.Land();
        var chunks = ChunksOf(world).ToList();
        var baked = new BakedChunk[chunks.Count][];
        // The seasons' lands (plan 46 · CP16), in the year's order; none for a region whose descriptions name none
        var seasons = RegionDescription.SeasonNames.Where(n => world.Seasons?.ContainsKey(n) == true).Select(n => (Name: n, Land: description.Land(n))).ToList();
        var seasonal = new OpenCover[]?[chunks.Count][][];
        Parallel.For(0, chunks.Count, i =>
        {
            var (x, z) = chunks[i];
            if (only != null && !only(x, z)) return;
            baked[i] = Chunk(land, world, x, z);
            seasonal[i] = seasons.Select(s => SeasonCovers(land, s.Land, world, x, z, baked[i])).ToArray();
        });
        var files = new SortedDictionary<string, byte[]>(StringComparer.Ordinal);
        for (int i = 0; i < chunks.Count; i++)
            if (baked[i] != null)
            {
                foreach (var chunk in baked[i]) files[BakedChunk.FileName(chunk.ChunkX, chunk.ChunkZ, chunk.Level)] = chunk.Bytes();
                // Level 0 is all the navigation asks for below: the rest has become its bytes
                baked[i] = new[] { baked[i][0] };
            }
        // A season's covers beside the chunks it changes, and the index's list of them
        SortedDictionary<string, List<int[]>>? seasonIndex = seasons.Count > 0 ? new(StringComparer.Ordinal) : null;
        for (int s = 0; s < seasons.Count; s++)
        {
            var season = Enum.Parse<PokemonPlatinumEngine.Core.Season>(seasons[s].Name, ignoreCase: true);
            var listed = new List<int[]>();
            for (int i = 0; i < chunks.Count; i++)
            {
                if (seasonal[i] == null) continue;
                bool any = false;
                for (int l = 0; l < seasonal[i][s].Length; l++)
                    if (seasonal[i][s][l] is { } covers)
                    {
                        files[BakedSeasonCovers.FileName(season, chunks[i].X, chunks[i].Z, l)] = BakedSeasonCovers.Bytes(chunks[i].X, chunks[i].Z, l, covers);
                        any = true;
                    }
                seasonal[i][s] = null!;
                if (any) listed.Add(new[] { chunks[i].X, chunks[i].Z });
            }
            seasonIndex![seasons[s].Name] = listed;
        }
        // The navigation mesh (plan 32 · OW4) is the whole region's: baked only with every chunk, after them, on one thread
        // with the places' solids and water laid by hand (plan 32 · OW6: a house's block is walked round, never through)
        if (only == null)
        {
            var (solids, waters) = PlacedOf(description);
            files[OpenNavMesh.FileName] = NavBake.Build(baked.Select(b => b[0]), solids, waters, report: navReport, trees: TrunksOf(description), mount: world.Mount).Bytes();
        }
        // The wild land's woods, on one thread; a region that asks for none has no such file
        if (world.Wilds is { Woods: > 0 } wild) files[OpenWoods.FileName] = OpenWoods.Bytes(WildWoods.Of(land, wild, chunks.ToHashSet()));
        var index = new BakedIndexFile
        {
            Format = BakedChunk.Format,
            Region = world.Region,
            ChunkSide = OpenMap.ChunkSide,
            CellMm = Mm.Of(Cell),
            LevelErrorsMm = new[] { 0 }.Concat(Thinned.Select(t => Mm.Of(t.MaxError))).ToList(),
            Chunks = chunks.Select(c => new[] { c.X, c.Z }).ToList(),
            Source = description.Source,
            Seasons = seasonIndex
        };
        files["index.json"] = System.Text.Encoding.UTF8.GetBytes(JsonSerializer.Serialize(index, GameDataFiles.Json) + "\n");
        return files;
    }

    // A file another program has open for the moment (git looking the tree over, a virus scan) is tried again for a while:
    // one refused write lost ten minutes of a region's bake (2026-12-27)
    private static void WriteOne(string path, byte[] bytes)
    {
        for (int left = 40; ; left--)
            try { File.WriteAllBytes(path, bytes); return; }
            catch (IOException) when (left > 0) { System.Threading.Thread.Sleep(250); }
    }

    /// <summary>Writes a bake's files under <paramref name="baked"/>, and takes away any chunk file there the bake has none of.</summary>
    public static void Write(string baked, SortedDictionary<string, byte[]> files, bool partial = false)
    {
        Directory.CreateDirectory(baked);
        foreach (var (name, bytes) in files)
        {
            string path = Path.Combine(baked, name);
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            if (!File.Exists(path) || !File.ReadAllBytes(path).AsSpan().SequenceEqual(bytes)) WriteOne(path, bytes);
        }
        if (partial) return;
        foreach (string stale in ExistingChunkFiles(baked).Where(f => !files.ContainsKey(f))) File.Delete(Path.Combine(baked, stale));
    }

    /// <summary>Where the files under <paramref name="baked"/> differ from a bake's, a line each; none where they are the same.</summary>
    public static List<string> Differences(string baked, SortedDictionary<string, byte[]> files, bool partial = false)
    {
        var found = new List<string>();
        foreach (var (name, bytes) in files)
        {
            string path = Path.Combine(baked, name);
            if (!File.Exists(path)) found.Add($"{name}: not baked");
            else if (!File.ReadAllBytes(path).AsSpan().SequenceEqual(bytes)) found.Add($"{name}: differs from what the descriptions bake");
        }
        if (!partial)
            foreach (string stale in ExistingChunkFiles(baked).Where(f => !files.ContainsKey(f))) found.Add($"{stale}: baked, but no chunk of the region's");
        return found;
    }

    // (a season's covers too, plan 46 · CP16: a season that no longer changes a chunk leaves no file behind)
    static IEnumerable<string> ExistingChunkFiles(string baked) =>
        Directory.Exists(baked)
            ? Directory.GetFiles(baked, "*.chunk", SearchOption.AllDirectories).Concat(Directory.GetFiles(baked, "*.covers", SearchOption.AllDirectories)).Select(f => Path.GetRelativePath(baked, f).Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal)
            : Enumerable.Empty<string>();
}
