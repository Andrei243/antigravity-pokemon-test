using System;
using System.IO;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// A season's covers of a baked chunk at a level (plan 46 · CP16; <c>docs/data-files.md</c>, "Open worlds", "Season
/// swaps"): what <c>tools/OpenWorldBake</c> writes beside a chunk where a season of its region's descriptions
/// (<c>world.json</c>'s <c>seasons</c>) gives some of its vertices another cover than the year's, a cover to each of the
/// chunk's vertices, under <c>baked/seasons/&lt;season&gt;/&lt;level&gt;/&lt;x&gt;_&lt;z&gt;.covers</c>. Covers alone: a
/// season moves no vertex, so the chunk's collision, water and paths are the year's. GPU-free; the bytes are the same on
/// any machine.
/// </summary>
public static class BakedSeasonCovers
{
    /// <summary>The format's number, the file's fifth byte.</summary>
    public const byte Format = 1;

    private static ReadOnlySpan<byte> Magic => "OWCV"u8;

    /// <summary>A season's name in a file's path and in <c>world.json</c>: <c>spring</c>, <c>summer</c>, <c>autumn</c>, <c>winter</c>.</summary>
    public static string NameOf(Season season) => season.ToString().ToLowerInvariant();

    /// <summary>The file's name in a region's <c>baked</c> folder: <c>seasons/winter/0/-2_1.covers</c>.</summary>
    public static string FileName(Season season, int chunkX, int chunkZ, int level) => $"seasons/{NameOf(season)}/{level}/{chunkX}_{chunkZ}.covers";

    /// <summary>A season's covers of a chunk as the file holds them: "OWCV", the format, the chunk, its level, then a byte a vertex.</summary>
    public static byte[] Bytes(int chunkX, int chunkZ, int level, OpenCover[] covers)
    {
        using var stream = new MemoryStream();
        using (var w = new BinaryWriter(stream, System.Text.Encoding.UTF8, leaveOpen: true))
        {
            w.Write(Magic);
            w.Write(Format);
            w.Write7BitEncodedInt64(Zig(chunkX));
            w.Write7BitEncodedInt64(Zig(chunkZ));
            w.Write7BitEncodedInt(level);
            w.Write7BitEncodedInt(covers.Length);
            foreach (var c in covers) w.Write((byte)c);
        }
        return stream.ToArray();
    }

    /// <summary>Reads a season's covers of a chunk; another format, another chunk or a count that isn't the chunk's vertices' is refused.</summary>
    public static OpenCover[] Read(Stream stream, BakedChunk chunk)
    {
        using var r = new BinaryReader(stream, System.Text.Encoding.UTF8, leaveOpen: true);
        Span<byte> magic = stackalloc byte[4];
        if (r.Read(magic) != 4 || !magic.SequenceEqual(Magic)) throw new InvalidDataException("not a season's covers (no OWCV)");
        byte format = r.ReadByte();
        if (format != Format) throw new InvalidDataException($"a season's covers of format {format}, not {Format}: bake the region again");
        int x = checked((int)Unzig(r.Read7BitEncodedInt64())), z = checked((int)Unzig(r.Read7BitEncodedInt64()));
        int level = r.Read7BitEncodedInt(), count = r.Read7BitEncodedInt();
        if (x != chunk.ChunkX || z != chunk.ChunkZ || level != chunk.Level)
            throw new InvalidDataException($"a season's covers of chunk {x},{z} level {level}, read for {chunk.ChunkX},{chunk.ChunkZ} level {chunk.Level}");
        if (count != chunk.VertexCount)
            throw new InvalidDataException($"a season's covers of {count} vertices for chunk {x},{z} level {level} of {chunk.VertexCount}: bake the region again");
        var covers = new OpenCover[count];
        for (int i = 0; i < count; i++) covers[i] = (OpenCover)r.ReadByte();
        return covers;
    }

    /// <summary>A chunk with other covers, everything else its own (the same arrays).</summary>
    public static BakedChunk With(BakedChunk chunk, OpenCover[] covers) => new()
    {
        ChunkX = chunk.ChunkX, ChunkZ = chunk.ChunkZ, Level = chunk.Level, ErrorMm = chunk.ErrorMm,
        Positions = chunk.Positions, Normals = chunk.Normals, Covers = covers, Indices = chunk.Indices,
        GroundTriangles = chunk.GroundTriangles, ApronTriangles = chunk.ApronTriangles, Water = chunk.Water
    };

    /// <summary>
    /// A chunk as a season has it: with that season's covers where the bake under <paramref name="folder"/> has a file
    /// of them, else itself (no season, or a chunk the season leaves as the year's).
    /// </summary>
    public static BakedChunk Apply(string folder, BakedChunk chunk, Season? season)
    {
        if (season is not { } s) return chunk;
        string path = Path.Combine(folder, FileName(s, chunk.ChunkX, chunk.ChunkZ, chunk.Level));
        if (!File.Exists(path)) return chunk;
        using var stream = File.OpenRead(path);
        return With(chunk, Read(stream, chunk));
    }

    private static long Zig(long value) => (value << 1) ^ (value >> 63);
    private static long Unzig(long value) => (long)((ulong)value >> 1) ^ -(value & 1);
}
