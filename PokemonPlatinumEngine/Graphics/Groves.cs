using System;
using System.Collections.Generic;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a place's broad-leaved trees wear in place of the field's green (style guide, "Livelier land", "Groves").</summary>
internal enum Grove { None, Blossom, Maple, Ginkgo }

/// <summary>
/// The places whose trees have a colour of their own (style guide, "Livelier land"), and the greens a wood's drifts lean
/// toward. The picture's alone; GPU-free.
/// </summary>
internal static class Groves
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The areas with a grove, by their keys. A region with seasons has none: its seasons colour its trees.</summary>
    internal static readonly IReadOnlyDictionary<string, Grove> Areas = new Dictionary<string, Grove>(StringComparer.OrdinalIgnoreCase)
    {
        ["cherrygrove"] = Grove.Blossom, ["floaroma_town"] = Grove.Blossom, ["floaroma_meadow"] = Grove.Blossom,
        ["amity_square"] = Grove.Blossom, ["celadon_city"] = Grove.Blossom, ["celadon"] = Grove.Blossom,
        ["ecruteak"] = Grove.Maple, ["bellchime_tower"] = Grove.Maple, ["route_37"] = Grove.Maple, ["route_38"] = Grove.Maple, ["route_42"] = Grove.Maple,
        ["saffron_city"] = Grove.Ginkgo, ["saffron"] = Grove.Ginkgo
    };

    public static Grove Of(string? area) => area != null && Areas.TryGetValue(area, out var grove) ? grove : Grove.None;

    /// <summary>How many of a grove's trees wear its colour: never all of them.</summary>
    public static float ShareOf(Grove grove) => grove switch { Grove.Maple => 0.75f, Grove.None => 0f, _ => 0.6f };

    /// <summary>The two ends of a grove's crowns' tint.</summary>
    public static (Color From, Color To) CrownOf(Grove grove) => grove switch
    {
        Grove.Blossom => (Rgb(255, 156, 192), Rgb(255, 198, 220)),
        Grove.Maple => (Rgb(238, 92, 46), Rgb(250, 164, 62)),
        _ => (Rgb(236, 196, 74), Rgb(250, 220, 110))
    };

    /// <summary>The green a drift of a wood leans toward where the noise is high, and where it is low; and how far at most.</summary>
    public static readonly Color Warm = Rgb(134, 200, 88), Cool = Rgb(62, 156, 120);
    public const float Lean = 0.45f, DriftTiles = 7f;

    /// <summary>A crown's tint where the sun falls on it: half way to a pale warm green, or for a colour of its own to that colour in full light.</summary>
    public static Color Sunlit(Color tint) => tint.G > tint.R ? PixelCanvas.Mix(tint, Rgb(176, 248, 150), 0.6f) : PixelCanvas.Light1(tint, 0.35f);

    /// <summary>A tree's green leaned by the wood's drift at its tile; only a green one leans.</summary>
    public static Color Drifted(Color tint, int x, int y)
    {
        if (tint.G <= tint.R || tint.B > tint.G) return tint;
        float n = SoftCanvas.Noise(x / DriftTiles, y / DriftTiles, 401) * 2f - 1f;
        return PixelCanvas.Mix(tint, n > 0f ? Warm : Cool, MathF.Min(1f, MathF.Abs(n) * 1.4f) * Lean);
    }
}
