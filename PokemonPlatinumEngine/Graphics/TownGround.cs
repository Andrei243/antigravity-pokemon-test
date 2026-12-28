using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What is laid into the ground of the grid's towns and beaches (style guide, "Livelier land", "Squares and door paths"): a round
/// of paving, of raked gravel or of shells in a town's wide bare squares, stepping stones from the doors, children's chalk on a
/// city's paving, and the wind's ripples over sand and snow. All of it is painted, stops nobody, and is the same every run and
/// whichever chunk it is baked with. GPU-free.
/// </summary>
internal static class TownGround
{
    internal enum Design { Compass, Raked, Shells }

    /// <summary>A round laid in a square: its middle and its radius in tiles.</summary>
    internal readonly record struct Round(float X, float Y, float Radius, Design What, int Seed);

    /// <summary>A stepping stone, in texels of the map.</summary>
    internal readonly record struct Slab(int X, int Y, int Width, int Height);

    /// <summary>A child's drawing in chalk on the paving, its north-west tile and which it is: a hopscotch three tiles long, a sun, a ball.</summary>
    internal readonly record struct Chalk(int X, int Y, int What);

    /// <summary>A towel spread on a beach, its north-west corner in texels of the map and which of four it is.</summary>
    internal readonly record struct Towel(int X, int Y, int Look);

    /// <summary>An iron lid in a great city's street, by its tile, and whether steam rises from it.</summary>
    internal readonly record struct Lid(int X, int Y, bool Steams);

    internal sealed record Laid(IReadOnlyList<Round> Rounds, IReadOnlyList<Slab> Slabs, IReadOnlyList<Chalk> Chalks, IReadOnlyList<Towel> Towels, IReadOnlyList<Lid> Lids);

    private const int T = GroundBaker.ArtTile;
    private const int LeastSquare = 5, MostSquare = 9, PavedSquare = 8, ChalkSquare = 14, LidSquare = 9;

    private static readonly HashSet<string> Regions = new(StringComparer.OrdinalIgnoreCase) { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova", "Kalos", "Alola" };
    // The great cities, whose streets have drains under them
    private static readonly string[] Cities =
    {
        "castelia_city", "nimbasa_city", "driftveil_city", "virbank_city", "black_city", "opelucid_city", "saffron_city", "celadon_city", "goldenrod", "jubilife_city", "veilstone_city",
        "hearthome_city", "canalave_city", "mauville_city", "rustboro_city", "slateport_city", "lilycove_city", "lumiose_city", "hauoli_city"
    };
    private static readonly ConditionalWeakTable<Map, Laid> known = new();
    private static readonly Laid Nothing = new(Array.Empty<Round>(), Array.Empty<Slab>(), Array.Empty<Chalk>(), Array.Empty<Towel>(), Array.Empty<Lid>());

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>What is laid into a map's towns, worked out once.</summary>
    public static Laid Of(Map map) => known.GetValue(map, WorkOut);

    private static bool IsBare(TileType t) => t is TileType.Path or TileType.Dirt or TileType.Sand;

    private static Laid WorkOut(Map map)
    {
        if (map.IsIndoors || map.IsCave || map.IsVoid || map.IsUnderwater || !Regions.Contains(RegionDatabase.RegionOfMap(map.Name)?.Id ?? "")) return Nothing;
        var stood = new HashSet<(int, int)>();
        Prop[] props;
        lock (map.Props) props = map.Props.ToArray();
        foreach (var p in props) for (int y = p.Y; y < p.Y + p.Depth; y++) for (int x = p.X; x < p.X + p.Width; x++) stood.Add((x, y));
        var ways = map.Warps.Select(w => (w.SourceX, w.SourceY)).ToHashSet();
        bool Open(int x, int y) => map.InBounds(x, y) && !map.IsSolid(x, y) && !stood.Contains((x, y)) && !ways.Contains((x, y));

        var slabs = new List<Slab>();
        foreach (var b in MapStructures.BuildingsOf(map))
        {
            if (b.Annex || b.Forecourt || b.Porch.Count > 0 || b.Kind is BuildingKind.Gate or BuildingKind.Warehouse or BuildingKind.Factory) continue;
            foreach (var (x, target) in b.Doors)
            {
                if (target == null) continue;
                float level = map.InBounds(x, b.Y1 + 1) ? Relief.At(map, x + 0.5f, b.Y1 + 1.5f) : 0f;
                int bare = 0;
                for (int y = b.Y1 + 1; y <= b.Y1 + 5 && Open(x, y); y++)
                {
                    var t = map.GetGroundTile(x, y);
                    if (t is not (TileType.Grass or TileType.FlowerGrass) && !IsBare(t) || IsBare(t) && ++bare > 2 || MathF.Abs(Relief.At(map, x + 0.5f, y + 0.5f) - level) > 0.02f) break;
                    int lean = (int)(Rand(x, y, 951) * 5) - 2, lean2 = (int)(Rand(x, y, 952) * 5) - 2;
                    // (the first lies clear of the doorstep)
                    slabs.Add(new Slab(x * T + 5 + lean, y * T + (y == b.Y1 + 1 ? 8 : 2), 21, y == b.Y1 + 1 ? 10 : 12));
                    slabs.Add(new Slab(x * T + 7 + lean2, y * T + 20, 18, 10));
                }
            }
        }

        // The widest squares of bare or paved open ground in each town, by the side of the largest one that ends on each tile
        var side = new int[map.Width * map.Height];
        var paved = new bool[map.Width * map.Height];
        var best = new Dictionary<string, List<(int Side, int X, int Y, bool Paved)>>();
        for (int y = 1; y < map.Height; y++)
            for (int x = 1; x < map.Width; x++)
            {
                if (map.AreaAt(x, y) is not { IsTown: true } area) continue;
                var t = map.GetGroundTile(x, y);
                bool stone = t == TileType.Paving;
                if (!stone && !IsBare(t) || !Open(x, y)) continue;
                int i = y * map.Width + x;
                paved[i] = stone;
                float level = Relief.At(map, x + 0.5f, y + 0.5f);
                bool Like(int j, int nx, int ny) => side[j] > 0 && paved[j] == stone && MathF.Abs(Relief.At(map, nx + 0.5f, ny + 0.5f) - level) < 0.02f;
                side[i] = Like(i - 1, x - 1, y) && Like(i - map.Width, x, y - 1) && Like(i - map.Width - 1, x - 1, y - 1)
                    ? Math.Min(MostSquare, 1 + Math.Min(side[i - 1], Math.Min(side[i - map.Width], side[i - map.Width - 1]))) : 1;
                if (side[i] < (stone ? PavedSquare : LeastSquare)) continue;
                if (!best.TryGetValue(area.Key, out var list)) best[area.Key] = list = new();
                list.Add((side[i], x, y, stone));
            }
        var rounds = new List<Round>();
        foreach (var (key, squares) in best.OrderBy(b => b.Key, StringComparer.Ordinal))
        {
            int own = 0;
            foreach (var s in squares.OrderByDescending(s => s.Side).ThenBy(s => Rand(s.X, s.Y, 953)))
            {
                float r = s.Side / 2f - (s.Paved ? 1.2f : 0.55f), cx = s.X + 1 - s.Side / 2f, cy = s.Y + 1 - s.Side / 2f;
                if (rounds.Exists(o => MathF.Abs(o.X - cx) + MathF.Abs(o.Y - cy) < 14f)) continue;
                var ground = map.GetGroundTile(s.X, s.Y);
                rounds.Add(new Round(cx, cy, r, s.Paved ? Design.Compass : ground == TileType.Sand ? Design.Shells : StreetLights.HasLanterns(key) ? Design.Raked : Design.Compass, s.X * 31 + s.Y));
                if (++own == 3) break;
            }
        }

        var chalks = new List<Chalk>();
        for (int sy = 0; sy < map.Height / ChalkSquare; sy++)
            for (int sx = 0; sx < map.Width / ChalkSquare; sx++)
            {
                if (Rand(sx, sy, 955) > 0.4f) continue;
                int x = sx * ChalkSquare + (int)(Rand(sx, sy, 956) * (ChalkSquare - 3)), y = sy * ChalkSquare + (int)(Rand(sx, sy, 957) * (ChalkSquare - 3)), what = (int)(Rand(sx, sy, 958) * 3f) % 3;
                if (map.AreaAt(x, y) is not { IsTown: true }) continue;
                bool all = true;
                for (int j = 0; j < (what == 0 ? 3 : 1) && all; j++) all = Open(x, y + j) && map.GetGroundTile(x, y + j) == TileType.Paving;
                if (all && !rounds.Exists(r => MathF.Abs(r.X - x) < r.Radius + 2 && MathF.Abs(r.Y - y) < r.Radius + 3)) chalks.Add(new Chalk(x, y, what));
            }
        // Towels where people lie by the sea: one to a stretch of sand six tiles by five, on four stretches in ten
        var towels = new List<Towel>();
        for (int sy = 0; sy < map.Height / 5; sy++)
            for (int sx = 0; sx < map.Width / 6; sx++)
            {
                if (Rand(sx, sy, 971) > 0.4f) continue;
                int x = sx * 6 + (int)(Rand(sx, sy, 972) * 5), y = sy * 5 + (int)(Rand(sx, sy, 973) * 3);
                bool all = true, sea = false;
                for (int j = 0; j < 2 && all; j++) for (int i = 0; i < 2 && all; i++) all = Open(x + i, y + j) && map.GetGroundTile(x + i, y + j) == TileType.Sand && MathF.Abs(Relief.At(map, x + i + 0.5f, y + j + 0.5f) - Relief.At(map, x + 0.5f, y + 0.5f)) < 0.02f;
                for (int d = 2; d <= 8 && all && !sea; d++) foreach (var (dx, dy) in new[] { (d, 0), (-d, 0), (0, d), (0, -d) }) sea |= map.InBounds(x + dx, y + dy) && map.IsDeepWater(x + dx, y + dy);
                if (all && sea && !rounds.Exists(r => MathF.Abs(r.X - x) < r.Radius + 2 && MathF.Abs(r.Y - y) < r.Radius + 2)) towels.Add(new Towel(x * T + 6 + (int)(Rand(sx, sy, 974) * 26), y * T + 6 + (int)(Rand(sx, sy, 975) * 10), (int)(Rand(sx, sy, 976) * 4) % 4));
            }
        // Iron lids in a city's streets, one to a stretch nine tiles by nine at the most, in the middle of three tiles of paving by three
        var lids = new List<Lid>();
        for (int sy = 0; sy < map.Height / LidSquare; sy++)
            for (int sx = 0; sx < map.Width / LidSquare; sx++)
            {
                if (Rand(sx, sy, 981) > 0.62f) continue;
                int x = sx * LidSquare + 1 + (int)(Rand(sx, sy, 982) * (LidSquare - 2)), y = sy * LidSquare + 1 + (int)(Rand(sx, sy, 983) * (LidSquare - 2));
                if (map.AreaAt(x, y) is not { } area || !Array.Exists(Cities, c => area.Key.StartsWith(c, StringComparison.OrdinalIgnoreCase))) continue;
                bool all = true;
                for (int j = -1; j <= 1 && all; j++) for (int i = -1; i <= 1 && all; i++) all = Open(x + i, y + j) && map.GetGroundTile(x + i, y + j) == TileType.Paving && MathF.Abs(Relief.At(map, x + i + 0.5f, y + j + 0.5f) - Relief.At(map, x + 0.5f, y + 0.5f)) < 0.02f;
                if (all && !rounds.Exists(r => MathF.Abs(r.X - x) < r.Radius + 2 && MathF.Abs(r.Y - y) < r.Radius + 2) && !chalks.Exists(k => Math.Abs(k.X - x) < 3 && Math.Abs(k.Y - y) < 4)) lids.Add(new Lid(x, y, Rand(sx, sy, 984) < 0.5f));
            }
        return new Laid(rounds, slabs, chalks, towels, lids);
    }

    // ------------------------------------------------------------------ painting

    internal const int LidSize = 24;

    /// <summary>A texel of an iron lid, or null beyond its rim: a ring, a grid of raised squares, lit from the north-west.</summary>
    internal static Color? LidTexel(int x, int y)
    {
        float dx = x + 0.5f - LidSize / 2f, dy = y + 0.5f - LidSize / 2f, d = MathF.Sqrt(dx * dx + dy * dy);
        if (d > 12f) return null;
        if (d > 11f) return Rgb(96, 100, 116);
        if (d > 9f) return dx + dy < 0f ? Rgb(164, 170, 184) : Rgb(120, 126, 142);
        if (d > 8f) return Rgb(84, 88, 104);
        return (x % 4, y % 4) switch { (0, _) or (_, 0) => Rgb(92, 97, 112), (1, _) or (_, 1) => Rgb(150, 156, 171), _ => Rgb(128, 134, 150) };
    }

    internal const int TowelWidth = 22, TowelLength = 40;

    /// <summary>A texel of a towel: stripes across it or down it in two colours, a fringe at both ends, and the shade it throws on the sand along its east side and its foot.</summary>
    internal static Color? TowelTexel(int look, int x, int y)
    {
        var (a, b) = look switch { 0 => (Rgb(226, 98, 92), Rgb(240, 232, 220)), 1 => (Rgb(82, 146, 208), Rgb(238, 236, 228)), 2 => (Rgb(242, 188, 84), Rgb(226, 126, 84)), _ => (Rgb(102, 178, 154), Rgb(240, 236, 222)) };
        if (x >= TowelWidth - 2 || y >= TowelLength - 2) return x >= 2 && y >= 2 ? Rgb(196, 162, 120) : null;
        if (y is 0 or TowelLength - 3) return x % 3 == 2 ? null : b;
        bool stripe = look % 2 == 0 ? (y / 5) % 2 == 0 : x is >= 3 and < 6 or >= 9 and < 12 or >= 15 and < 18;
        var col = stripe ? a : b;
        return x == 0 || y == 1 ? PixelCanvas.Light1(col, 0.25f) : col;
    }

    /// <summary>Lays it into a baked stretch of ground whose first texel is the map tile given.</summary>
    public static void Paint(PixelCanvas c, Map map, int originX, int originY, int tw, int th)
    {
        Ripples(c, map, originX, originY, tw, th);
        var laid = Of(map);
        int x0 = originX * T, y0 = originY * T, w = tw * T, h = th * T;
        foreach (var r in laid.Rounds)
        {
            int left = (int)((r.X - r.Radius) * T) - 2, top = (int)((r.Y - r.Radius) * T) - 2, right = (int)((r.X + r.Radius) * T) + 2, bottom = (int)((r.Y + r.Radius) * T) + 2;
            if (right < x0 || left >= x0 + w || bottom < y0 || top >= y0 + h) continue;
            for (int y = Math.Max(top, y0); y < Math.Min(bottom, y0 + h); y++)
                for (int x = Math.Max(left, x0); x < Math.Min(right, x0 + w); x++)
                {
                    var now = map.GetGroundTile(x / T, y / T);
                    if (!IsBare(now) && now != TileType.Paving) continue;
                    if (RoundTexel(r, x, y, c.Get(x - x0, y - y0)) is { } col) c.SetRaw(x - x0, y - y0, col);
                }
        }
        foreach (var lid in laid.Lids)
            for (int y = 0; y < LidSize; y++)
                for (int x = 0; x < LidSize; x++)
                {
                    int px = lid.X * T + 4 + x - x0, py = lid.Y * T + 4 + y - y0;
                    if (px >= 0 && py >= 0 && px < w && py < h && LidTexel(x, y) is { } col) c.SetRaw(px, py, col);
                }
        foreach (var t in laid.Towels)
        {
            if (t.X + TowelWidth < x0 || t.X >= x0 + w || t.Y + TowelLength < y0 || t.Y >= y0 + h) continue;
            for (int y = 0; y < TowelLength; y++)
                for (int x = 0; x < TowelWidth; x++)
                    if (TowelTexel(t.Look, x, y) is { } col && t.X + x >= x0 && t.X + x < x0 + w && t.Y + y >= y0 && t.Y + y < y0 + h) c.SetRaw(t.X + x - x0, t.Y + y - y0, col);
        }
        foreach (var s in laid.Slabs)
        {
            if (s.X + s.Width < x0 || s.X >= x0 + w || s.Y + s.Height + 2 < y0 || s.Y >= y0 + h) continue;
            if (map.GetGroundTile(s.X / T, s.Y / T) is not (TileType.Grass or TileType.FlowerGrass) && !IsBare(map.GetGroundTile(s.X / T, s.Y / T))) continue;
            Stone(c, s, x0, y0);
        }
        foreach (var k in laid.Chalks)
            if (k.X * T < x0 + w && k.X * T + T > x0 && k.Y * T < y0 + h && k.Y * T + 3 * T > y0) Draw(c, k, x0, y0);
    }

    private static readonly Tone Flag = Tone.Of(new Color(198, 190, 176, 255));
    private static readonly Color[] Accents = { Rgb(178, 92, 76), Rgb(84, 116, 162), Rgb(98, 138, 100), Rgb(196, 152, 78) };

    /// <summary>A texel of a round, or null where the ground shows: in blocks of two, so none stands alone.</summary>
    internal static Color? RoundTexel(Round r, int x, int y, Color ground)
    {
        float dx = (x / 2 * 2 + 1) - r.X * T, dy = (y / 2 * 2 + 1) - r.Y * T, d = MathF.Sqrt(dx * dx + dy * dy), R = r.Radius * T;
        if (d > R) return null;
        float turn = (MathF.Atan2(dy, dx) / MathF.Tau + 1f) % 1f;
        // How far along a ring of n blocks: which block, and how many texels from its joint
        (int Block, float In) Along(float at, int n) { float f = turn * n; return ((int)f % n, (f - MathF.Floor(f)) * MathF.Tau * at / n); }
        switch (r.What)
        {
            case Design.Raked:
            {
                // Gravel raked in rings round a stone, small stones round its rim
                if (d > R - 7f)
                {
                    var (block, along) = Along(R - 3.5f, Math.Max(12, (int)(MathF.Tau * R / 15f)));
                    if (along > 9f || Rand(block, r.Seed, 961) < 0.2f) return null;
                    return along < 3f || d > R - 2f ? Rgb(132, 130, 136) : Rgb(172, 170, 172);
                }
                if (d < 13f) return d > 10.5f ? Rgb(116, 118, 122) : dx + dy < -5f ? Rgb(192, 192, 194) : Rgb(160, 162, 166);
                if (d < 18f) return Rgb(116, 150, 92);
                float ring = d % 10f;
                return ring < 2f ? PixelCanvas.Shadow(ground, 0.2f) : ring < 4f ? PixelCanvas.Light1(ground, 0.34f) : PixelCanvas.Light1(ground, 0.12f);
            }
            case Design.Shells:
            {
                // A ring of shells pressed into the sand, a starfish in the middle
                if (d > R - 12f)
                {
                    int n = Math.Max(10, (int)(MathF.Tau * R / 22f));
                    float f = (MathF.Floor(turn * n) + 0.5f) / n * MathF.Tau, sx = MathF.Cos(f) * (R - 6f) - dx, sy = MathF.Sin(f) * (R - 6f) - dy, away = MathF.Sqrt(sx * sx + sy * sy);
                    if (away > 5.5f) return null;
                    bool pink = (int)(turn * n) % 3 == 0;
                    return away > 3.9f ? (pink ? Rgb(206, 140, 136) : Rgb(196, 184, 160)) : pink ? Rgb(246, 200, 190) : Rgb(252, 248, 236);
                }
                float reach = 0.5f + 0.5f * MathF.Cos((turn - 0.75f) * 5f * MathF.Tau), arm = 8f + 9f * reach * reach;
                return d < arm ? d > arm - 2.2f ? Rgb(190, 84, 66) : d < 4f || reach > 0.93f && d < arm - 5f ? Rgb(252, 188, 138) : Rgb(238, 128, 92) : null;
            }
            default:
            {
                var accent = Accents[r.Seed % Accents.Length];
                Color Cut(int salt, int block, float along, bool joint) => joint || along < 2f ? Flag.Dark : Rand(block, salt + r.Seed % 97, 963) switch { < 0.25f => PixelCanvas.Shadow(Flag.Base, 0.08f), > 0.8f => Flag.Light, _ => Flag.Base };
                if (d > R - 3f) return PixelCanvas.Shadow(Flag.Dark, 0.14f);
                if (d > R - 17f) { var (block, along) = Along(R - 10f, Math.Max(12, (int)(MathF.Tau * R / 24f))); return Cut(1, block, along, false); }
                if (d > R - 21f) return accent;
                // The compass: four long points and four short ones, each half lit and half in shade
                float inner = R - 24f;
                foreach (var (from, count, length, broad) in new[] { (0f, 4, inner * 0.94f, 0.2f), (0.125f, 4, inner * 0.6f, 0.26f) })
                {
                    float part = ((turn - from) * count % 1f + 1.5f) % 1f - 0.5f, angle = part / count * MathF.Tau, u = d * MathF.Cos(angle), v = d * MathF.Sin(angle);
                    if (u > 0f && u < length && MathF.Abs(v) < (length - u) * broad && MathF.Abs(v) <= u * 0.95f + 1f) return v < 0f ? PixelCanvas.Light1(accent, 0.3f) : PixelCanvas.Shadow(accent, 0.12f);
                }
                int row = (int)(d / 18f);
                var (stone, into) = Along((row + 0.5f) * 18f, Math.Max(4, (int)(MathF.Tau * (row + 0.5f) * 18f / 26f)));
                return Cut(row + 3, stone + row * 41, into, d % 18f < 2f);
            }
        }
    }

    private static void Stone(PixelCanvas c, Slab s, int x0, int y0)
    {
        uint own = (uint)(Rand(s.X, s.Y, 965) * 100f);
        var face = own < 30 ? PixelCanvas.Shadow(Flag.Base, 0.07f) : Flag.Base;
        for (int y = 0; y < s.Height + 2; y++)
            for (int x = 0; x < s.Width; x++)
            {
                int cut = Math.Min(x / 2, (s.Width - 1 - x) / 2) + Math.Min(y / 2, Math.Max(0, (s.Height - 1 - y) / 2));
                bool shade = y >= s.Height;
                if (cut < 1 || shade && (x < 2 || x >= s.Width - 2)) continue;
                int px = s.X + x - x0, py = s.Y + y - y0;
                if (px < 0 || py < 0 || px >= c.Width || py >= c.Height) continue;
                var col = shade ? PixelCanvas.Shadow(c.Get(px, py), 0.28f) : y < 2 ? Flag.Light : y >= s.Height - 2 ? Flag.Dark : face;
                if (!shade && own > 70 && x is >= 3 and < 8 && y >= s.Height - 6 && y < s.Height - 2) col = Rgb(142, 168, 112);
                c.SetRaw(px, py, col);
            }
    }

    private static void Draw(PixelCanvas c, Chalk k, int x0, int y0)
    {
        Color white = Rgb(250, 250, 252), pink = Rgb(250, 164, 190), yellow = Rgb(252, 226, 120), blue = Rgb(140, 190, 246);
        void Dot(int x, int y, Color col)
        {
            for (int j = 0; j < 2; j++)
                for (int i = 0; i < 2; i++)
                {
                    int px = k.X * T + x + i - x0, py = k.Y * T + y + j - y0;
                    if (px >= 0 && py >= 0 && px < c.Width && py < c.Height) c.SetRaw(px, py, PixelCanvas.Mix(c.Get(px, py), col, 0.78f));
                }
        }
        void Box(int x, int y, int w, int h, Color col) { for (int i = 0; i < w; i += 2) { Dot(x + i, y, col); Dot(x + i, y + h - 2, col); } for (int j = 2; j < h - 2; j += 2) { Dot(x, y + j, col); Dot(x + w - 2, y + j, col); } }
        switch (k.What)
        {
            case 0:
                // Hopscotch: one, one, two, one, two
                Box(10, 80, 14, 14, white); Box(10, 64, 14, 16, pink); Box(2, 48, 14, 16, white); Box(18, 48, 14, 16, yellow); Box(10, 32, 14, 16, blue); Box(2, 16, 14, 16, pink); Box(18, 16, 14, 16, white);
                break;
            case 1:
                for (int a = 0; a < 48; a++) { float f = a / 48f * MathF.Tau; Dot(16 + (int)(7 * MathF.Cos(f)) / 2 * 2, 16 + (int)(7 * MathF.Sin(f)) / 2 * 2, yellow); }
                for (int a = 0; a < 8; a++) for (int d = 10; d <= 13; d++) { float f = a / 8f * MathF.Tau; Dot(16 + (int)(d * MathF.Cos(f)) / 2 * 2, 16 + (int)(d * MathF.Sin(f)) / 2 * 2, yellow); }
                Dot(14, 14, white); Dot(20, 14, white); Dot(14, 18, pink); Dot(16, 20, pink); Dot(18, 20, pink); Dot(20, 18, pink);
                break;
            default:
                for (int a = 0; a < 72; a++) { float f = a / 72f * MathF.Tau; Dot(16 + (int)(11 * MathF.Cos(f)) / 2 * 2, 16 + (int)(11 * MathF.Sin(f)) / 2 * 2, f > MathF.PI ? pink : white); }
                for (int x = 6; x <= 26; x += 2) if (x is < 12 or > 20) Dot(x, 16, white);
                Box(12, 12, 10, 10, blue);
                break;
        }
    }

    // The wind's ripples: lines two texels deep that bend and break over a beach or a desert, and longer, softer ones over snow
    private static void Ripples(PixelCanvas c, Map map, int originX, int originY, int tw, int th)
    {
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                int mx = tx + originX, my = ty + originY;
                if (!map.InBounds(mx, my)) continue;
                var t = map.GetGroundTile(mx, my);
                bool sand = t == TileType.Sand;
                if (!sand && t != TileType.Snow) continue;
                for (int y = 0; y < T; y += 2)
                    for (int x = 0; x < T; x += 2)
                    {
                        int wx = mx * T + x, wy = my * T + y;
                        if (SoftCanvas.Noise(wx / 150f, wy / 110f, sand ? 971 : 973) < 0.47f) continue;
                        float bend = SoftCanvas.Noise(wx / 84f, wy / 84f, 975) * 7f;
                        float v = sand ? wy / 12f + 0.9f * MathF.Sin(wx / 31f + bend) : wy / 27f + 1.1f * MathF.Sin(wx / 62f + bend);
                        v -= MathF.Floor(v);
                        float crest = sand ? 0.18f : 0.11f;
                        if (v >= crest * 2f) continue;
                        for (int j = 0; j < 2; j++)
                            for (int i = 0; i < 2; i++)
                            {
                                var at = c.Get(tx * T + x + i, ty * T + y + j);
                                if (!PixelGround.IsPlain(at, sand ? TileType.Sand : TileType.Snow)) continue;
                                c.SetRaw(tx * T + x + i, ty * T + y + j, v < crest ? PixelCanvas.Shadow(at, sand ? 0.085f : 0.07f) : PixelCanvas.Light1(at, sand ? 0.26f : 0.5f));
                            }
                    }
            }
    }
}
