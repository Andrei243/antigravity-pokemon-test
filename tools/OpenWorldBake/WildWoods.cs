using PokemonPlatinumEngine.OpenWorld;

namespace OpenWorldBake;

/// <summary>
/// The woods of a region's wild land (style guide, "Open world", "Wild land", "Woods"): trees on the green of the hills
/// nobody comes to, on their slopes, their ledges and along their rims, in stands with open turf between them, thickest
/// where they are seen from the ground come to. A jittered lattice and a hash of the place, so the same trees on every
/// machine; none stands within a few metres of ground that is come to or of anything that stands there.
/// </summary>
public static class WildWoods
{
    /// <summary>How near ground that is come to a tree may stand, and how near anything kept, in metres.</summary>
    public const double Off = 3.5, Clear = 5;

    /// <summary>The steepest ground a tree stands on (its normal's height) and how far from the floors the woods are whole; past it a third of them stand.</summary>
    public const double Steepest = 0.52, Whole = 85;

    /// <summary>The trees, only over the chunks that are baked: the land between them is the picture's own, at heights of its own and with forests of its own (<c>OpenBetween</c>), and a tree of the rule's hung in the air over it.</summary>
    public static List<OpenWildTree> Of(TerrainWorld land, WildsFile asked, IReadOnlySet<(int X, int Z)> baked)
    {
        var trees = new List<OpenWildTree>();
        if (land.Wilds is not { } wilds || asked.Woods <= 0) return trees;
        double side = Math.Sqrt(10000 / asked.Woods);
        var (x0, z0, x1, z1) = wilds.Bounds;
        for (int j = (int)Math.Floor(z0 / side); j * side < z1; j++)
            for (int i = (int)Math.Floor(x0 / side); i * side < x1; i++)
            {
                double x = (i + 0.5 + 0.84 * (Noise.Hash01(i, j, 7001) - 0.5)) * side, z = (j + 0.5 + 0.84 * (Noise.Hash01(i, j, 7002) - 0.5)) * side;
                if (x < x0 + 2 || z < z0 + 2 || x > x1 - 2 || z > z1 - 2) continue;
                const double chunk = OpenMap.ChunkSide / (double)OpenPos.PerMetre;
                if (!baked.Contains(((int)Math.Floor(x / chunk), (int)Math.Floor(z / chunk)))) continue;
                double away = wilds.Away(x, z), chance = Noise.Hash01(i, j, 7003);
                if (away < Off || wilds.FromKept(x, z) < Clear) continue;
                // Stands of them some forty metres across, thinning to their edges
                double stand = 0.75 * Noise.Smooth(x / 40, z / 40, 7004) + 0.25 * Noise.Smooth(x / 13, z / 13, 7005);
                double thick = Noise.SmoothStep(0.36, 0.56, stand) * (away > Whole ? 0.33 : 1);
                if (chance > thick) continue;
                var (h, norm) = land.Column(x, z);
                if (1 / norm < Steepest || land.WaterAt(x, z) is { } level && level > h - 0.3) continue;
                const double e = 0.5;
                double gx = (land.Height(x + e, z) - land.Height(x - e, z)) / (2 * e), gz = (land.Height(x, z + e) - land.Height(x, z - e)) / (2 * e);
                var cover = land.CoverAt(new D3(x, h, z), new D3(-gx / norm, 1 / norm, -gz / norm));
                if (cover is not (Cover.Grass or Cover.GrassLight or Cover.GrassDeep or Cover.Highland or Cover.Snow)) continue;
                // Pines by the stand, more of them the higher, and nothing else under snow
                double high = Noise.SmoothStep(12, 45, h - wilds.Floor(x, z));
                bool pine = cover == Cover.Snow || Noise.Smooth(x / 58, z / 58, 7006) * 0.8 + Noise.Hash01(i, j, 7007) * 0.2 < 0.2 + 0.6 * Math.Min(1, asked.Pines / 1000.0 + 0.45 * high);
                double size = 0.72 + 0.62 * Noise.Hash01(i, j, 7008) - 0.18 * high;
                trees.Add(new OpenWildTree(Mm.Of(x), Mm.Of(h - 0.12), Mm.Of(z), pine ? OpenTreeKind.Pine : OpenTreeKind.Round,
                    (int)(Noise.Hash01(i, j, 7009) * OpenTree.Variants), (int)Math.Round(size * 1000), (int)(Noise.Hash01(i, j, 7010) * (OpenYaw.Turn - 1))));
            }
        return trees;
    }
}
