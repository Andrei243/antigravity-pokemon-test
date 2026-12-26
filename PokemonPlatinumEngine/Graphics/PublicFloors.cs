using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The floors of the grid regions' public rooms (style guide, "Rooms", "Public rooms"): each region's own tiles in its
/// Pokémon Centers and Marts, a ball laid into the floor before a Center's counter and in a laboratory, a line round the room,
/// and a battle court on a Gym's open floor. The picture's alone. GPU-free.
/// </summary>
internal static class PublicFloors
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>A region's tiles: two close tones, whether they are laid as boards, and how many texels square they are.</summary>
    internal readonly record struct Tiles(Color A, Color B, bool Boards, int Square);

    private static readonly Dictionary<string, (Tiles Center, Tiles Mart)> Regions = new(StringComparer.OrdinalIgnoreCase)
    {
        ["Kanto"] = (new(Rgb(250, 242, 224), Rgb(236, 222, 196), false, 32), new(Rgb(240, 240, 230), Rgb(218, 224, 220), false, 32)),
        ["Johto"] = (new(Rgb(226, 192, 146), Rgb(214, 178, 132), true, 8), new(Rgb(218, 186, 142), Rgb(206, 172, 128), true, 8)),
        ["Hoenn"] = (new(Rgb(236, 248, 246), Rgb(204, 232, 232), false, 16), new(Rgb(232, 246, 250), Rgb(200, 226, 240), false, 16)),
        ["Unova"] = (new(Rgb(236, 236, 240), Rgb(218, 220, 230), false, 32), new(Rgb(230, 234, 240), Rgb(208, 214, 226), false, 32)),
        ["Kalos"] = (new(Rgb(248, 240, 248), Rgb(232, 218, 236), false, 16), new(Rgb(240, 238, 250), Rgb(220, 218, 240), false, 16)),
        ["Alola"] = (new(Rgb(250, 238, 208), Rgb(240, 222, 182), false, 32), new(Rgb(246, 238, 214), Rgb(230, 222, 190), false, 32))
    };

    /// <summary>The tiles of a room, or null for Sinnoh's own, a room that is stood in, and any that is no Center or Mart.</summary>
    public static Tiles? TilesOf(Map map)
    {
        if (map.Interior is not (InteriorStyle.PokemonCenter or InteriorStyle.PokeMart) || map.Hall != null || RoomInTheRound.Is(map)) return null;
        return Regions.TryGetValue(RegionDatabase.RegionOfMap(map.Name)?.Id ?? "", out var own) ? map.Interior == InteriorStyle.PokemonCenter ? own.Center : own.Mart : null;
    }

    public static Color FloorTexel(Tiles tiles, int x, int y)
    {
        if (tiles.Boards)
        {
            // Pale polished boards, as a house's are laid
            int row = y / 8, along = x + row * 23 % 56, board = along / 56, j = along % 56;
            if (y % 8 == 7 || j == 0) return PixelCanvas.Shadow(tiles.B, 0.2f);
            return GroundBaker.Rand01(board, row, 911) < 0.4f ? tiles.B : tiles.A;
        }
        int s = tiles.Square, lx = x % s, ly = y % s;
        var tile = (x / s + y / s) % 2 == 0 ? tiles.A : tiles.B;
        return lx == s - 1 || ly == s - 1 ? PixelCanvas.Shadow(tiles.B, 0.15f) : lx == 0 || ly == 0 ? PixelCanvas.Light1(tile, 0.35f) : tile;
    }

    // ------------------------------------------------------------------ what is laid into a floor

    /// <summary>Lays into a public room's floor what belongs there; nothing in a house, a room that is stood in, a palace or a league's hall.</summary>
    public static void PaintInlays(PixelCanvas floor, Map map)
    {
        if (RoomInTheRound.Is(map) || map.Hall != null) return;
        switch (map.Interior)
        {
            case InteriorStyle.PokemonCenter:
                Border(floor, map, Rgb(232, 120, 126));
                if (BallOf(map) is { } ball) Ball(floor, ball.X, ball.Y, ball.Radius, Rgb(238, 146, 148), Rgb(252, 248, 244), Rgb(190, 104, 114));
                break;
            case InteriorStyle.PokeMart:
                Border(floor, map, Rgb(110, 156, 226));
                break;
            // (a great hall that the data calls a house: its line, a band of warning stripes in a works)
            case InteriorStyle.House or InteriorStyle.Lab when HouseLooks.Of(map) is { } hall && HouseLooks.IsHall(hall):
                Border(floor, map, HouseLooks.LineOf(hall).Line, HouseLooks.LineOf(hall).Stripe);
                break;
            case InteriorStyle.Lab:
                Border(floor, map, Rgb(150, 164, 196));
                if (BallOf(map) is { } mark) Ball(floor, mark.X, mark.Y, mark.Radius, Rgb(196, 206, 226), Rgb(244, 246, 250), Rgb(142, 154, 186));
                break;
            // (a Gym the data calls a house: Aspertia's schoolhouse)
            case InteriorStyle.Gym or InteriorStyle.House when CourtOf(map) is { } court:
                Court(floor, court, map.Interior == InteriorStyle.House ? Rgb(250, 244, 230) : GroundBaker.CourtLine(map.ArenaType));
                break;
        }
    }

    /// <summary>Open floor a person walks on with nothing standing there.</summary>
    private static bool[,] OpenFloor(Map map)
    {
        var (left, back) = map.RoomCorner();
        var open = new bool[map.Width, map.Height];
        for (int y = back; y < map.Height - 1; y++)
            for (int x = left; x < map.Width - 1; x++)
                open[x, y] = map.GetGroundTile(x, y) is TileType.Floor or TileType.Paving && !map.IsSolid(x, y) && map.GetWarpAt(x, y) == null
                    && map.BehaviourAt(x, y) is TileBehavior.None;
        foreach (var p in map.Props)
            if (p.Type is not (PropType.Window or PropType.Painting or PropType.Clock))
                for (int y = Math.Max(0, p.Y); y < Math.Min(map.Height, p.Y + p.Depth); y++)
                    for (int x = Math.Max(0, p.X); x < Math.Min(map.Width, p.X + p.Width); x++) open[x, y] = false;
        return open;
    }

    /// <summary>
    /// Where a room's ball is laid: on a square of open floor three tiles wide, before the nurse in a Pokémon Center and
    /// nearest the middle of a laboratory. In tiles, its middle and its radius; null where no such square is open.
    /// </summary>
    public static (float X, float Y, float Radius)? BallOf(Map map)
    {
        var (left, back) = map.RoomCorner();
        float wantX = (left + map.Width - 1) / 2f, wantY = (back + map.Height - 1) / 2f + 1f;
        if (map.Interior == InteriorStyle.PokemonCenter)
        {
            // Before the nurse, or before the middle of the counter where an import doesn't say who she is
            if (map.Everyone.FirstOrDefault(n => n.IsHealingNurse) is { } nurse) (wantX, wantY) = (nurse.GridX + 0.5f, nurse.GridY + 4.5f);
            else if (map.Props.Where(p => p.Type is PropType.Counter or PropType.HealingMachine).OrderByDescending(p => p.Width).FirstOrDefault() is { } counter)
                (wantX, wantY) = (counter.X + counter.Width / 2f, counter.Y + counter.Depth + 2f);
            else return null;
        }
        var open = OpenFloor(map);
        foreach (int size in new[] { 4, 3 })
        {
            (float X, float Y, float Radius)? best = null;
            float near = size == 4 ? 2.1f : 5f;
            for (int y = back; y + size <= map.Height - 1; y++)
                for (int x = left; x + size <= map.Width - 1; x++)
                {
                    float away = MathF.Abs(x + size / 2f - wantX) * 1.6f + MathF.Abs(y + size / 2f - wantY);
                    if (away >= near) continue;
                    bool all = true;
                    for (int j = 0; j < size && all; j++) for (int i = 0; i < size && all; i++) all = open[x + i, y + j];
                    if (all) (near, best) = (away, (x + size / 2f, y + size / 2f, size / 2f - 0.2f));
                }
            if (best != null) return best;
        }
        return null;
    }

    private static void Ball(PixelCanvas c, float tx, float ty, float radius, Color upper, Color lower, Color line)
    {
        const int tile = GroundBaker.ArtTile;
        float cx = tx * tile, cy = ty * tile, r = radius * tile;
        for (int y = (int)(cy - r); y <= cy + r; y++)
            for (int x = (int)(cx - r); x <= cx + r; x++)
            {
                if (x < 0 || y < 0 || x >= c.Width || y >= c.Height) continue;
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy, d = MathF.Sqrt(dx * dx + dy * dy);
                if (d > r) continue;
                float ring = r * 0.3f;
                var col = d > r - 3f || MathF.Abs(dy) < 3f && d > ring || d <= ring && d > ring - 3f ? line : d <= ring ? lower : dy < 0 ? upper : lower;
                // Laid into the tiles: their joints show through it, faintly
                var under = c.Get(x, y);
                c.SetRaw(x, y, PixelCanvas.Mix(col, under, 0.22f));
            }
    }

    // A line two texels wide round the room, half a tile in from its walls, broken where the floor isn't open
    private static void Border(PixelCanvas c, Map map, Color line, Color? stripe = null)
    {
        const int tile = GroundBaker.ArtTile, inset = 11;
        var (left, back) = map.RoomCorner();
        bool Floor(int x, int y) => map.InBounds(x, y) && map.GetGroundTile(x, y) is not (TileType.Wall or TileType.Void or TileType.Door) && y < map.Height - 1 && y >= back && x >= left && x < map.Width - 1;
        for (int ty = back; ty < map.Height - 1; ty++)
            for (int tx = left; tx < map.Width - 1; tx++)
            {
                if (!Floor(tx, ty)) continue;
                bool n = Floor(tx, ty - 1), s = Floor(tx, ty + 1), w = Floor(tx - 1, ty), e = Floor(tx + 1, ty);
                int x0 = tx * tile, y0 = ty * tile, from = w ? 0 : inset, to = e ? tile : tile - inset;
                void Along(int x, int y, int width, int height)
                {
                    // (a band of warning stripes, eight texels of each, or the line)
                    for (int j = 0; j < height; j++) for (int i = 0; i < width; i++) c.SetRaw(x + i, y + j, PixelCanvas.Mix(stripe is { } other && (x + i + y + j) / 8 % 2 == 0 ? other : line, c.Get(x + i, y + j), stripe != null ? 0.25f : 0.35f));
                }
                int wide = stripe != null ? 4 : 2;
                if (!n) Along(x0 + from, y0 + inset, to - from, wide);
                if (!s) Along(x0 + from, y0 + tile - inset - wide, to - from, wide);
                int top = n ? 0 : inset + wide, bottom = s ? tile : tile - inset - wide;
                if (!w) Along(x0 + inset, y0 + top, wide, bottom - top);
                if (!e) Along(x0 + tile - inset - wide, y0 + top, wide, bottom - top);
            }
    }

    // ------------------------------------------------------------------ a Gym's court

    /// <summary>
    /// A Gym's battle court: the largest rectangle of its open floor, at least five tiles by four and at most eleven by eight, in
    /// tiles; none where a puzzle has the floor or it lies at several heights.
    /// </summary>
    public static (int X, int Y, int Width, int Height)? CourtOf(Map map)
    {
        if (map.Interior != InteriorStyle.Gym && !(map.Interior == InteriorStyle.House && map.Name.EndsWith("_Gym", StringComparison.Ordinal)) || map.Hall != null || map.Puzzle != null || map.HasSpinStops) return null;
        var open = OpenFloor(map);
        (int X, int Y, int Width, int Height)? best = null;
        int most = 0;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (!open[x, y]) continue;
                float level = Relief.At(map, x + 0.5f, y + 0.5f);
                int wide = int.MaxValue;
                for (int h = 1; h <= 8 && y + h <= map.Height; h++)
                {
                    int w = 0;
                    while (w < Math.Min(11, wide) && x + w < map.Width && open[x + w, y + h - 1] && Relief.At(map, x + w + 0.5f, y + h - 0.5f) == level) w++;
                    wide = Math.Min(wide, w);
                    if (wide < 5) break;
                    if (h >= 4 && wide * h > most) (most, best) = (wide * h, (x, y, wide, h));
                }
            }
        return best;
    }

    private static void Court(PixelCanvas c, (int X, int Y, int Width, int Height) at, Color line)
    {
        const int tile = GroundBaker.ArtTile, inset = 10, thick = 3;
        int x0 = at.X * tile + inset, y0 = at.Y * tile + inset, w = at.Width * tile - 2 * inset, h = at.Height * tile - 2 * inset;
        float cx = x0 + w / 2f, cy = y0 + h / 2f, r = MathF.Min(w, h) * 0.24f;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float dx = x0 + x + 0.5f - cx, dy = y0 + y + 0.5f - cy, d = MathF.Sqrt(dx * dx + dy * dy);
                bool edge = x < thick || y < thick || x >= w - thick || y >= h - thick, middle = MathF.Abs(dy) < thick / 2f && d > r;
                bool ring = d <= r && d > r - thick, eye = d <= r * 0.36f && d > r * 0.36f - thick, bar = MathF.Abs(dy) < thick / 2f && d <= r && d > r * 0.36f;
                // Each trainer's box at its end
                bool box = MathF.Abs(dx) < w * 0.16f && (y >= 14 && y < 14 + thick || y >= h - 14 - thick && y < h - 14) || (MathF.Abs(MathF.Abs(dx) - w * 0.16f) < thick / 2f && (y < 14 + thick || y >= h - 14 - thick));
                if (!(edge || middle || ring || eye || bar || box)) continue;
                c.SetRaw(x0 + x, y0 + y, PixelCanvas.Mix(line, c.Get(x0 + x, y0 + y), 0.25f));
            }
    }
}
