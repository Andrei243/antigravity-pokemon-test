using System.Globalization;
using System.Text;

namespace OpenWorldBake;

/// <summary>
/// Where a region could bear a landmark, by the same maps the wild rule goes by (<see cref="Wilds"/>): a pool under a
/// high face for a waterfall, a quiet stretch of road for a rock arch, an empty flat for a stand of rock spires. It only
/// proposes (<c>--wilds</c> writes <c>sites_&lt;region&gt;.txt</c>, a line to a site): what is taken is written into the descriptions by hand.
/// </summary>
public static class Sites
{
    public static string Of(TerrainWorld land, double x0, double z0, int width, int depth, float[] away, float[] height, float[] top, float[] toThing, float[] toNarrow, float[] toShape)
    {
        var text = new StringBuilder();
        void Line(FormattableString s) => text.Append(s.ToString(CultureInfo.InvariantCulture)).Append('\n');
        int At(double x, double z) => Math.Clamp((int)Math.Round(z - z0), 0, depth - 1) * width + Math.Clamp((int)Math.Round(x - x0), 0, width - 1);
        var road = land.GradedRoads.SelectMany(r => r.Line.Samples.Select((p, i) => (p, r, i))).ToList();
        double ToRoad(double x, double z) => road.Count == 0 ? 1e9 : road.Min(s => Math.Sqrt((s.p.X - x) * (s.p.X - x) + (s.p.Z - z) * (s.p.Z - z)));

        // Falls: some metres before a high face, seen from a road and clear of everything
        var falls = new List<(double Score, double X, double Z, double Y, double Face)>();
        for (int j = 2; j < depth - 2; j += 2)
            for (int i = 2; i < width - 2; i += 2)
            {
                int k = j * width + i;
                double face = top[k] - height[k];
                if (away[k] is > -5 or < -6.5f || face < 9 || toThing[k] < 13 || toNarrow[k] < 12 || toShape[k] < 16) continue;
                double x = x0 + i, z = z0 + j, r = ToRoad(x, z);
                if (r is < 13 or > 70) continue;
                falls.Add((Math.Min(face, 26) - Math.Abs(r - 24) * 0.25 + Noise.Hash01(i, j, 91), x, z, height[k], face));
            }
        foreach (var f in Spread(falls, f => (f.X, f.Z), f => f.Score, 120)) Line($"fall {f.X:0} {f.Y:0.00} {f.Z:0} face {f.Face:0.0}");

        // Arches: over a road, both feet on ground level with it or in the hill beside it
        var arches = new List<(double Score, double X, double Z, double Y, double Dx, double Dz)>();
        foreach (var (p, r, i) in road)
        {
            var s = r.Line.Samples;
            if (i % 3 != 0 || i < 12 || i > s.Length - 13) continue;
            double tx = s[i + 4].X - s[i - 4].X, tz = s[i + 4].Z - s[i - 4].Z, l = Math.Sqrt(tx * tx + tz * tz);
            double dx = -tz / l, dz = tx / l;
            bool clear = toShape[At(p.X, p.Z)] > 20;
            double least = 1e9;
            for (int a = -16; a <= 16 && clear; a += 2) least = Math.Min(least, toThing[At(p.X + dx * a, p.Z + dz * a)]);
            double y = height[At(p.X, p.Z)];
            foreach (int side in new[] { -13, 13 }) clear &= Math.Abs(height[At(p.X + dx * side, p.Z + dz * side)] - y) < 2.5;
            if (!clear || least < 11) continue;
            arches.Add((Math.Min(least, 40) + 3 * Noise.Hash01((int)p.X, (int)p.Z, 92), p.X, p.Z, y, dx, dz));
        }
        foreach (var a in Spread(arches, a => (a.X, a.Z), a => a.Score, 170)) Line($"arch {a.X:0.0} {a.Y:0.00} {a.Z:0.0} across {a.Dx:0.000} {a.Dz:0.000}");

        // Spires: out on a wide floor, off the roads and the zones
        var spires = new List<(double Score, double X, double Z, double Y)>();
        for (int j = 4; j < depth - 4; j += 3)
            for (int i = 4; i < width - 4; i += 3)
            {
                int k = j * width + i;
                if (away[k] > -12 || toThing[k] < 15 || toNarrow[k] < 14 || toShape[k] < 18) continue;
                double x = x0 + i, z = z0 + j, r = ToRoad(x, z);
                if (r is < 12 or > 60) continue;
                spires.Add((Math.Min(toThing[k], 30) + 4 * Noise.Hash01(i, j, 93), x, z, height[k]));
            }
        foreach (var s in Spread(spires, s => (s.X, s.Z), s => s.Score, 90)) Line($"spires {s.X:0} {s.Y:0.00} {s.Z:0}");
        return text.ToString();
    }

    static IEnumerable<T> Spread<T>(List<T> found, Func<T, (double X, double Z)> at, Func<T, double> score, double apart)
    {
        var taken = new List<(double X, double Z)>();
        foreach (var f in found.OrderByDescending(score))
        {
            var p = at(f);
            if (taken.Any(t => (t.X - p.X) * (t.X - p.X) + (t.Z - p.Z) * (t.Z - p.Z) < apart * apart)) continue;
            taken.Add(p);
            yield return f;
        }
    }
}
