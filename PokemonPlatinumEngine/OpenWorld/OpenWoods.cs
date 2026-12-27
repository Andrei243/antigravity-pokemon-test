using System;
using System.Collections.Generic;
using System.IO;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>A tree of the wild land: its foot in millimetres, its kind and shape, its size in thousandths and its turn.</summary>
public readonly record struct OpenWildTree(int X, int Y, int Z, OpenTreeKind Kind, int Variant, int Scale, int Yaw);

/// <summary>
/// The woods of an open region's wild land (style guide, "Open world", "Wild land", "Woods"): the trees that stand on
/// the green of the hills nobody comes to, chosen by <c>tools/OpenWorldBake</c> and written beside the chunks as
/// <c>baked/woods.bin</c>. They are scenery and nothing else: no rule reads them, nobody comes to them, and a region
/// baked before there were any has none.
/// </summary>
public static class OpenWoods
{
    /// <summary>The file's name in a region's <c>baked</c> folder.</summary>
    public const string FileName = "woods.bin";

    /// <summary>The format's number, the file's first.</summary>
    public const int Format = 1;

    public static byte[] Bytes(IReadOnlyList<OpenWildTree> trees)
    {
        using var stream = new MemoryStream();
        using (var w = new BinaryWriter(stream))
        {
            w.Write(Format);
            w.Write(trees.Count);
            foreach (var t in trees)
            {
                w.Write(t.X); w.Write(t.Y); w.Write(t.Z);
                w.Write((byte)((int)t.Kind * 16 + t.Variant));
                w.Write((ushort)t.Scale); w.Write((ushort)t.Yaw);
            }
        }
        return stream.ToArray();
    }

    public static List<OpenWildTree> Read(byte[] bytes, string from = FileName)
    {
        using var r = new BinaryReader(new MemoryStream(bytes));
        int format = r.ReadInt32();
        if (format != Format) throw new InvalidDataException($"{from}: format {format}, not {Format}: bake the region again");
        int count = r.ReadInt32();
        var trees = new List<OpenWildTree>(count);
        for (int i = 0; i < count; i++)
        {
            int x = r.ReadInt32(), y = r.ReadInt32(), z = r.ReadInt32(), look = r.ReadByte();
            trees.Add(new OpenWildTree(x, y, z, (OpenTreeKind)(look / 16), look % 16, r.ReadUInt16(), r.ReadUInt16()));
        }
        return trees;
    }

    /// <summary>The woods of a <c>baked</c> folder; none where it holds no such file.</summary>
    public static IReadOnlyList<OpenWildTree> Of(string baked)
    {
        string path = Path.Combine(baked, FileName);
        return File.Exists(path) ? Read(File.ReadAllBytes(path), path) : Array.Empty<OpenWildTree>();
    }
}
