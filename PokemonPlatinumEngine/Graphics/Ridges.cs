using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.CompilerServices;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The shape of the grid regions' rock (style guide, "Livelier land", "Mountains"): it climbs in terraces away from where people
/// walk, and its edges are broken, cell by cell, where the import's are the straight sides of tiles. Only what is drawn: the
/// heights, the walls and the ways of the map are what they were, no rock comes nearer to a tile that is walked, and none
/// climbs so high that it hides ground behind it that could be seen before. The same every time it is asked. GPU-free.
/// </summary>
internal static class Ridges
{
    /// <summary>A tile's edge is broken in cells of this many texels, so many to a tile's side.</summary>
    public const int CellTexels = 4, Cells = 32 / CellTexels;

    /// <summary>A terrace is this much higher than the one before it (more than a slope takes up, so each has a face), and there are this many at the most.</summary>
    public const float Terrace = 0.9f;
    public const int MostTerraces = 4;

    /// <summary>How far in from the edge, in tiles, an edge is broken at the most: a quarter, and a little more at a corner.</summary>
    public const int DeepestCut = 2;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    // How many terraces up each tile is, plus one (nought: not asked yet). Bakes ask on several threads: whoever writes a tile
    // twice writes the same
    private static readonly ConditionalWeakTable<Map, byte[]> Steps = new();

    /// <summary>Forgets a map's terraces: the story or the season has laid other ground on it.</summary>
    public static void Forget(Map map) => Steps.Remove(map);

    /// <summary>Whether a map's rock is shaped at all: the imported country and the natural caves, never a room, a building's cave, the void or the sea floor.</summary>
    public static bool On(Map map) => map.HasRelief && map.IsStreamed && !map.IsIndoors && !map.IsVoid && !map.IsUnderwater && map.CaveLook == CaveLook.Rock && !Summit.Is(map);

    /// <summary>Whether a tile is rock that nobody walks on, with nothing built over it.</summary>
    public static bool IsRock(Map map, int x, int y) => map.InBounds(x, y) && map.IsSolid(x, y)
        && (map.IsCave ? map.GetGroundTile(x, y) == TileType.CaveWall : map.GetGroundTile(x, y) is TileType.Rock or TileType.Snow) && map.DeckAt(x, y) == null
        && !FieldMovement.IsRockFace(map.BehaviourAt(x, y));

    // ------------------------------------------------------------------ terraces

    /// <summary>How much higher than the map has it a tile's rock is drawn.</summary>
    public static float Rise(Map map, int x, int y) => On(map) ? TerracesAt(map, x, y) * Terrace : 0f;

    /// <summary>How many terraces up a tile is: none for the first two rows from any edge, and none in a cave, whose rock is the dark over the floor.</summary>
    public static int TerracesAt(Map map, int x, int y)
    {
        if (map.IsCave || !map.InBounds(x, y) || !IsRock(map, x, y)) return 0;
        var steps = Steps.GetValue(map, static m => new byte[m.Width * m.Height]);
        ref byte known = ref steps[y * map.Width + x];
        if (known == 0) known = (byte)(1 + Climb(map, x, y));
        return known - 1;
    }

    private static int Climb(Map map, int x, int y)
    {
        // How far the nearest tile is that is no such rock, up to where it no longer matters
        int deep = 1;
        for (; deep <= MostTerraces + 1; deep++)
        {
            bool all = true;
            for (int d = -deep; d <= deep && all; d++)
                all = IsRock(map, x + d, y - deep) && IsRock(map, x + d, y + deep) && IsRock(map, x - deep, y + d) && IsRock(map, x + deep, y + d);
            if (!all) break;
        }
        if (deep < 3) return 0;
        // As high as its distance from the edge lets it, by a noise a few tiles across: peaks and saddles, not a pyramid
        int climb = Math.Min(deep - 2, 1 + (int)(SoftCanvas.Noise(x / 3.7f, y / 3.1f, 1401) * (MostTerraces + 0.6f)));
        // and never so high that it hides what lies behind it: the ground to the north is seen over it from the field's camera,
        // six tenths of a tile further off for every unit it is higher
        float own = Relief.Unshaped(map, x, y);
        for (int north = 1; north <= 9 && climb > 0; north++)
        {
            if (!map.InBounds(x, y - north)) break;
            if (IsRock(map, x, y - north)) continue;
            while (climb > 0 && (own + climb * Terrace - Relief.Unshaped(map, x, y - north)) * 0.6f > north - 1 + 0.15f) climb--;
            break;
        }
        return climb;
    }

    // ------------------------------------------------------------------ broken edges

    /// <summary>A tile whose edges are broken: which of its cells are gone (a bit to a cell, row by row from the north-west), and the drawn heights of the ground that shows there, by the side it belongs to.</summary>
    internal readonly record struct Cut(ulong Gone, ulong FromEast, ulong FromWest, ulong FromNorth, (float A, float B) South, (float A, float B) East, (float A, float B) West, (float A, float B) North)
    {
        public bool Any => Gone != 0;
        public bool Has(int column, int row) => (Gone >> (row * Cells + column) & 1) != 0;
        /// <summary>The side a cell that is gone shows the ground of: 0 the south, 1 the east, 2 the west, 3 the north.</summary>
        public int Side(int column, int row) => (FromEast >> (row * Cells + column) & 1) != 0 ? 1 : (FromWest >> (row * Cells + column) & 1) != 0 ? 2 : (FromNorth >> (row * Cells + column) & 1) != 0 ? 3 : 0;
        /// <summary>The height of the ground of one side at a point of the tile (nought to one, from its north-west corner): it runs on into the tile level with the side it comes from.</summary>
        public float Ground(int side, float across, float down) => side switch
        {
            1 => East.A + (East.B - East.A) * down,
            2 => West.A + (West.B - West.A) * down,
            3 => North.A + (North.B - North.A) * across,
            _ => South.A + (South.B - South.A) * across
        };
        /// <summary>The height of the ground in the middle of a cell that is gone.</summary>
        public float Low(int column, int row) => Ground(Side(column, row), (column + 0.5f) / Cells, (row + 0.5f) / Cells);
    }

    // What an edge is never broken over: a way in, a flight of stairs, a fall, a face that is climbed, a deck, a building, the void
    private static bool Plain(Map map, int x, int y)
    {
        if (!map.InBounds(x, y) || map.DeckAt(x, y) != null || MapStructures.IsBuildingTile(map, x, y)) return false;
        if (map.BehaviourAt(x, y) is TileBehavior.Waterfall or TileBehavior.WaterfallLip or TileBehavior.RockClimbNorthSouth or TileBehavior.RockClimbEastWest) return false;
        return map.GetGroundTile(x, y) is not (TileType.CaveMouth or TileType.ForestMouth or TileType.Stairs or TileType.Door or TileType.Void or TileType.Signpost
            or TileType.Planks or TileType.Walkway)
            // (every way there is at some point of the story, not only the one that is open now)
            && !map.WarpsAt(x, y).Any();
    }

    // How deep one cell of an edge is broken: a noise along the edge's own line, so that it runs on from tile to tile
    private static int Depth(int along, int line, int salt)
    {
        float n = SoftCanvas.Noise(along * 0.31f, line * 5.7f, salt);
        return n < 0.4f ? 0 : n < 0.68f ? 1 : 2;
    }

    // The tiles a thread has asked about lately: a bake asks for each several times over. Told apart by the map's own table, which
    // Forget throws away
    [ThreadStatic] private static Dictionary<int, Cut>? lately;
    [ThreadStatic] private static byte[]? latelyOf;

    /// <summary>How a tile's edges are broken: nothing gone where it is no such rock, or stands no higher than what is beside it.</summary>
    public static Cut CutOf(Map map, int x, int y)
    {
        if (!On(map) || !IsRock(map, x, y)) return default;
        var steps = Steps.GetValue(map, static m => new byte[m.Width * m.Height]);
        lately ??= new Dictionary<int, Cut>();
        if (latelyOf != steps || lately.Count > 8000) { lately.Clear(); latelyOf = steps; }
        if (!lately.TryGetValue(y * map.Width + x, out var cut)) lately[y * map.Width + x] = cut = Break(map, x, y);
        return cut;
    }

    private static Cut Break(Map map, int x, int y)
    {
        var (nw, ne, sw, se) = Relief.Corners(map, x, y);
        // (a rock whose top slopes keeps its edges)
        if (MathF.Abs(nw - ne) > 0.02f || MathF.Abs(nw - sw) > 0.02f || MathF.Abs(nw - se) > 0.02f) return default;
        (bool Falls, float A, float B) Beyond(int dx, int dy)
        {
            if (!map.InBounds(x + dx, y + dy)) return (false, 0f, 0f);
            var o = Relief.Corners(map, x + dx, y + dy);
            var (a, b) = (dx, dy) switch { (0, 1) => (o.NW, o.NE), (1, 0) => (o.NW, o.SW), (-1, 0) => (o.NE, o.SE), _ => (o.SW, o.SE) };
            return (MathF.Min(nw - a, nw - b) >= PixelGround.BrinkDrop, a, b);
        }
        var s = Beyond(0, 1); var e = Beyond(1, 0); var w = Beyond(-1, 0); var n = Beyond(0, -1);
        bool south = s.Falls && Plain(map, x, y + 1), east = e.Falls && Plain(map, x + 1, y), west = w.Falls && Plain(map, x - 1, y), north = n.Falls && Plain(map, x, y - 1);
        if (!south && !east && !west && !north) return default;
        ulong gone = 0, fromEast = 0, fromWest = 0, fromNorth = 0;
        void Take(int column, int row, int side)
        {
            ulong bit = 1UL << (row * Cells + column);
            if ((gone & bit) != 0) return;
            gone |= bit;
            if (side == 1) fromEast |= bit; else if (side == 2) fromWest |= bit; else if (side == 3) fromNorth |= bit;
        }
        for (int i = 0; i < Cells; i++)
        {
            if (south) for (int k = Depth(x * Cells + i, y + 1, 1411); k > 0; k--) Take(i, Cells - k, 0);
            if (east) for (int k = Depth(y * Cells + i, x + 1, 1412); k > 0; k--) Take(Cells - k, i, 1);
            if (west) for (int k = Depth(y * Cells + i, x, 1413); k > 0; k--) Take(k - 1, i, 2);
            // (what is gone behind a rock is never seen itself: it is the rock's outline against the ground beyond that it breaks)
            if (north) for (int k = Depth(x * Cells + i, y, 1418); k > 0; k--) Take(i, k - 1, 3);
        }
        // A corner that stands out is broken off, more or less, where the ground round it is level
        void Corner(bool across, bool down, float a, float b, bool right, bool low, int side, int salt)
        {
            if (!across || !down || MathF.Abs(a - b) > 0.2f) return;
            int off = 2 + (int)(Rand(x, y, salt) * 2.99f);
            for (int row = 0; row < off; row++)
                for (int column = 0; column < off - row; column++) Take(right ? Cells - 1 - column : column, low ? Cells - 1 - row : row, side);
        }
        Corner(east, south, e.B, s.B, right: true, low: true, 0, 1414);
        Corner(west, south, w.B, s.A, right: false, low: true, 0, 1415);
        Corner(east, north, e.A, n.B, right: true, low: false, 1, 1416);
        Corner(west, north, w.A, n.A, right: false, low: false, 2, 1417);
        return new Cut(gone, fromEast, fromWest, fromNorth, (s.A, s.B), (e.A, e.B), (w.A, w.B), (n.A, n.B));
    }

    /// <summary>Whether a tile of rock has cells gone, or meets a tile that has some gone along their common side: its brinks then follow the cells.</summary>
    public static bool Broken(Map map, int x, int y)
    {
        if (!On(map) || !IsRock(map, x, y)) return false;
        if (CutOf(map, x, y).Any) return true;
        const ulong top = 0xFFUL, bottom = 0xFFUL << 56, left = 0x0101010101010101UL, right = left << 7;
        return (CutOf(map, x, y + 1).Gone & top) != 0 || (CutOf(map, x, y - 1).Gone & bottom) != 0 || (CutOf(map, x + 1, y).Gone & left) != 0 || (CutOf(map, x - 1, y).Gone & right) != 0;
    }

    /// <summary>How many texels a tile's south edge is broken in at a column of texels: how much further north the ground before it goes on.</summary>
    public static int SouthCut(in Cut cut, int texel)
    {
        int column = texel / CellTexels, rows = 0;
        while (rows < Cells && cut.Has(column, Cells - 1 - rows)) rows++;
        return rows * CellTexels;
    }
}
