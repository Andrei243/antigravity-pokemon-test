using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The lamps the grid's towns are lit by where their maps have none (style guide, "Livelier land", "Street lamps"): the imports of
/// the GBA games know no lamp, and Sinnoh's villages have few. One stands on a post of a fence or a low wall that looks onto
/// open ground, or beside a signpost: both are in the way already, so nobody's path changes. The picture's alone, and the same
/// every run. GPU-free.
/// </summary>
internal static class StreetLights
{
    /// <summary>A lamp on the tile it stands on, whether it is a paper lantern on a wooden post rather than iron, and how far east of the tile's middle it stands (beside a signpost, on its open side).</summary>
    internal readonly record struct Light(int X, int Y, bool Lantern, float Aside);

    // A town is parted into squares of this many tiles, with one lamp at most in each, off its rim so no two stand side by side
    private const int Square = 7, Rim = 1;

    // Towns lit by paper lanterns, by a part of their area's key
    private static readonly string[] Lanterns = { "ecruteak", "violet", "azalea", "blackthorn", "mahogany", "cherrygrove", "fortree", "lavender", "pacifidlog", "celestic", "solaceon", "lacunosa", "fallarbor" };

    private static readonly HashSet<string> Lit = new(StringComparer.OrdinalIgnoreCase) { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova", "Kalos", "Alola" };

    /// <summary>The lamps on a map's tiles from <paramref name="within"/>, which hands over the tiles its fences and low walls stand on.</summary>
    public static List<Light> In(Map map, TileWindow within, IEnumerable<(int X, int Y)> fenced, IEnumerable<Prop> lampPosts)
    {
        var found = new List<Light>();
        if (map.IsIndoors || map.IsCave || !Lit.Contains(RegionDatabase.RegionOfMap(map.Name)?.Id ?? "")) return found;
        var own = new List<(int X, int Y)>();
        foreach (var p in lampPosts) if (within.X - 16 <= p.X && p.X < within.Right + 16 && within.Y - 16 <= p.Y && p.Y < within.Bottom + 16) own.Add((p.X, p.Y));
        var best = new Dictionary<(int, int), (float Pick, int X, int Y, bool Sign)>();
        foreach (var (x, y) in fenced) Try(x, y, sign: false);
        // (and beside a signpost, where a square has no fence)
        for (int y = Math.Max(0, within.Y - Square); y < Math.Min(map.Height, within.Bottom + Square); y++)
            for (int x = Math.Max(0, within.X - Square); x < Math.Min(map.Width, within.Right + Square); x++)
                if (map.GetGroundTile(x, y) == TileType.Signpost && !MapStructures.IsWallSign(map, x, y)) Try(x, y, sign: true);
        void Try(int x, int y, bool sign)
        {
            // (a square is looked at whole wherever the window ends in it, so chunks agree about it)
            int sx = x / Square, sy = y / Square, lx = x % Square, ly = y % Square;
            if ((sx + 1) * Square <= within.X || sx * Square >= within.Right || (sy + 1) * Square <= within.Y || sy * Square >= within.Bottom) return;
            if (lx < Rim || ly < Rim || lx >= Square - Rim || ly >= Square - Rim) return;
            if (map.AreaAt(x, y) is not { IsTown: true } || !LooksOut(map, x, y)) return;
            if (own.Exists(p => Math.Abs(p.X - x) + Math.Abs(p.Y - y) < 9)) return;
            float pick = GroundBaker.Rand01(x, y, 861) + (sign ? 0f : 1f);
            if (!best.TryGetValue((sx, sy), out var now) || pick > now.Pick) best[(sx, sy)] = (pick, x, y, sign);
        }
        foreach (var (_, x, y, sign) in best.Values)
            if (within.Contains(x, y)) found.Add(new Light(x, y, HasLanterns(map.AreaAt(x, y)?.Key), !sign ? 0f : map.InBounds(x + 1, y) && map.IsSolid(x + 1, y) ? -0.34f : 0.34f));
        found.Sort((a, b) => a.Y != b.Y ? a.Y.CompareTo(b.Y) : a.X.CompareTo(b.X));
        return found;
    }

    /// <summary>The same with the map's own fences and lamps.</summary>
    public static List<Light> In(Map map, TileWindow within)
    {
        Prop[] props;
        lock (map.Props) props = map.Props.ToArray();
        var fenced = new HashSet<(int, int)>();
        var posts = new List<Prop>();
        foreach (var p in props)
        {
            if (p.Type == PropType.LampPost) posts.Add(p);
            if (p.Type is not (PropType.Fence or PropType.LowWall)) continue;
            for (int y = p.Y; y < p.Y + p.Depth; y++) for (int x = p.X; x < p.X + p.Width; x++) fenced.Add((x, y));
        }
        return In(map, within, fenced, posts);
    }

    internal static bool HasLanterns(string? key) => key != null && Array.Exists(Lanterns, part => key.Contains(part, StringComparison.OrdinalIgnoreCase));

    // Open ground beside it that is walked, and nobody's way over the fence's own tile
    private static bool LooksOut(Map map, int x, int y)
    {
        if (!map.IsSolid(x, y) || map.GetGroundTile(x, y) == TileType.Water || map.GetWarpAt(x, y) != null) return false;
        foreach (var (dx, dy) in new[] { (0, 1), (-1, 0), (1, 0), (0, -1) })
            if (map.InBounds(x + dx, y + dy) && !map.IsSolid(x + dx, y + dy)
                && map.GetGroundTile(x + dx, y + dy) is TileType.Paving or TileType.Path or TileType.Dirt or TileType.Grass or TileType.FlowerGrass or TileType.Sand or TileType.Planks or TileType.Walkway or TileType.Snow) return true;
        return false;
    }
}
