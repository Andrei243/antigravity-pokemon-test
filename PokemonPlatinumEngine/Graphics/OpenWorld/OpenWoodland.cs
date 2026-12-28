using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// Which tree stands where in an open map (style guide, "Open world", "Kinds of tree"). The files know two, a pine and a
/// round tree, with a shape's number; what each is drawn as is the picture's alone and a pure function of the map, the
/// place and what the file says: a wood is mostly one kind for some seventy metres, with a few others in it, by the
/// region's own mixture; a tree on a beach is a palm and one in the snow a pine laden with it. GPU-free.
/// </summary>
internal static class OpenWoodland
{
    private readonly record struct Mixture((OpenTreeShape Shape, float Share)[] Round, (OpenTreeShape Shape, float Share)[] Pine);

    // RoundA and PineA stand for the file's own three shapes
    private static readonly Dictionary<string, Mixture> mixtures = new()
    {
        ["Paldea"] = new(
            new[] { (OpenTreeShape.RoundA, 0.26f), (OpenTreeShape.Oak, 0.20f), (OpenTreeShape.Umbrella, 0.17f), (OpenTreeShape.Olive, 0.15f), (OpenTreeShape.Cypress, 0.09f), (OpenTreeShape.Blossom, 0.07f), (OpenTreeShape.Golden, 0.06f) },
            new[] { (OpenTreeShape.PineA, 0.56f), (OpenTreeShape.Umbrella, 0.24f), (OpenTreeShape.Cypress, 0.20f) }),
        ["Galar"] = new(
            new[] { (OpenTreeShape.RoundA, 0.28f), (OpenTreeShape.Oak, 0.30f), (OpenTreeShape.Birch, 0.22f), (OpenTreeShape.Copper, 0.08f), (OpenTreeShape.Blossom, 0.07f), (OpenTreeShape.Golden, 0.05f) },
            new[] { (OpenTreeShape.PineA, 0.52f), (OpenTreeShape.Spruce, 0.48f) }),
        ["Carpathia"] = new(
            new[] { (OpenTreeShape.RoundA, 0.32f), (OpenTreeShape.Oak, 0.22f), (OpenTreeShape.Birch, 0.26f), (OpenTreeShape.Blossom, 0.08f), (OpenTreeShape.Copper, 0.07f), (OpenTreeShape.Golden, 0.05f) },
            new[] { (OpenTreeShape.PineA, 0.42f), (OpenTreeShape.Spruce, 0.58f) }),
        ["IsleOfArmor"] = new(
            new[] { (OpenTreeShape.RoundA, 0.34f), (OpenTreeShape.Oak, 0.26f), (OpenTreeShape.Umbrella, 0.20f), (OpenTreeShape.Blossom, 0.08f), (OpenTreeShape.Golden, 0.06f), (OpenTreeShape.Maple, 0.06f) },
            new[] { (OpenTreeShape.PineA, 0.60f), (OpenTreeShape.Umbrella, 0.40f) }),
        ["CrownTundra"] = new(
            new[] { (OpenTreeShape.Birch, 0.52f), (OpenTreeShape.RoundA, 0.24f), (OpenTreeShape.Copper, 0.12f), (OpenTreeShape.Golden, 0.12f) },
            new[] { (OpenTreeShape.PineA, 0.36f), (OpenTreeShape.Spruce, 0.64f) }),
        ["Kitakami"] = new(
            new[] { (OpenTreeShape.RoundA, 0.28f), (OpenTreeShape.Maple, 0.30f), (OpenTreeShape.Blossom, 0.22f), (OpenTreeShape.Golden, 0.14f), (OpenTreeShape.Oak, 0.06f) },
            new[] { (OpenTreeShape.PineA, 0.60f), (OpenTreeShape.Umbrella, 0.18f), (OpenTreeShape.Spruce, 0.22f) }),
        ["Terarium"] = new(
            new[] { (OpenTreeShape.RoundA, 0.34f), (OpenTreeShape.Umbrella, 0.30f), (OpenTreeShape.Oak, 0.22f), (OpenTreeShape.Golden, 0.08f), (OpenTreeShape.Blossom, 0.06f) },
            new[] { (OpenTreeShape.PineA, 0.50f), (OpenTreeShape.Spruce, 0.50f) })
    };

    /// <summary>How far a wood of one kind goes, in metres.</summary>
    private const float Stand = 72f;

    /// <summary>The shape a tree is drawn as: <paramref name="cover"/> is the ground at its foot, <paramref name="size"/> its size as a factor.</summary>
    public static OpenTreeShape Of(string map, float x, float z, bool pine, int variant, float size, OpenCover? cover)
    {
        var own = (OpenTreeShape)((pine ? 0 : OpenTree.Variants) + Math.Clamp(variant, 0, OpenTree.Variants - 1));
        if (!mixtures.TryGetValue(map, out var mixture)) return own;
        if (cover == OpenCover.Snow) return OpenTreeShape.SnowPine;
        if (cover == OpenCover.Sand && !pine) return OpenTreeShape.Palm;
        // An old tree a village is known by stands broad, whatever grows round it
        if (!pine && size >= 1.45f) return OpenTreeShape.Oak;
        uint h = SplitMix.Mix(0x7E11u, (uint)(int)MathF.Round(x * 8f), (uint)(int)MathF.Round(z * 8f));
        float roll = (h & 0xFFFF) / 65536f, stray = ((h >> 16) & 0xFF) / 256f;
        // The wood's own kind, its border wandering
        float bend = 15f * MathF.Sin(z * 0.045f) + 9f * MathF.Sin(x * 0.081f + 1.3f), lean = 15f * MathF.Sin(x * 0.041f + 0.7f) + 9f * MathF.Sin(z * 0.077f);
        uint stand = SplitMix.Mix(pine ? 0x51A2u : 0x3C6Fu, (uint)(int)MathF.Floor((x + bend) / Stand), (uint)(int)MathF.Floor((z + lean) / Stand));
        var shape = Pick(pine ? mixture.Pine : mixture.Round, stray < 0.62f ? (stand & 0xFFFF) / 65536f : roll);
        return shape is OpenTreeShape.RoundA or OpenTreeShape.PineA ? own : shape;
    }

    private static OpenTreeShape Pick((OpenTreeShape Shape, float Share)[] among, float roll)
    {
        foreach (var (shape, share) in among) { if (roll < share) return shape; roll -= share; }
        return among[0].Shape;
    }
}
