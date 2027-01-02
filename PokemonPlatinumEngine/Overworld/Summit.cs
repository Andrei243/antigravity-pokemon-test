using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// Which of the summits a map is: the temple as it stands, the one Giratina has torn, the two the orbs open, Dialga's and Palkia's;
/// and the Hall of Origin that hangs over them all, where the stair of light leads (style guide, "The Hall of Origin"). After them the
/// high places of other regions (style guide, "High places"): the Bell Tower's roof, the top of Sky Pillar and Mt. Silver's summit; and, as
/// far under the sea as they are over it, Lugia's cavern ("Lugia's cavern").
/// </summary>
internal enum SummitLook { Whole, Torn, Time, Space, Origin, Roof, Pillar, Silver, Deep }

/// <summary>
/// The temple on Mt. Coronet's summit (style guide, "Spear Pillar"): which maps it is, and the shape of its ruin. The original
/// blocks the tiles where its floor has broken away and round its columns; here the floor is gone from them, and the sea of clouds
/// shows through. Nothing that is walked on changes: a tile that was open is open at its height and one that was blocked is
/// blocked. GPU-free; the picture of it is <c>Graphics/SummitArt.cs</c>'s and its fellows'.
/// </summary>
internal sealed partial class Summit
{
    /// <summary>How many cells of the floor's outline a tile is across, and how many texels a cell is.</summary>
    public const int Cells = 8, CellTexels = 4;

    /// <summary>The temple's middle line, and the heart of its great wheel, in tiles.</summary>
    public const float AxisX = 31.5f, WheelZ = 22f;

    /// <summary>The plateau's first and last row, and the height it stands at; the two ledges before and behind it lie two lower.</summary>
    public const int North = 14, South = 48;
    public const float High = 3f, Low = 1f;

    /// <summary>
    /// The Hall of Origin, on the original's own plan: the heart of its round floor and how far that reaches, in tiles, and the height
    /// it hangs at; the landing at the foot of its stair, the middle of it and its two half axes; and the stair's first and last row.
    /// </summary>
    public const float HallZ = 30f, HallReach = 7.1f, HallHigh = 16f, LandingZ = 52.4f, LandingWide = 6.5f, LandingDeep = 3f;
    /// <inheritdoc cref="HallZ"/>
    public const int StairTop = 36, StairFoot = 50;

    /// <summary>The gate that stands beyond the ledge at the temple's head: the row of its foot.</summary>
    public const int GateRow = 8;

    private static readonly ConditionalWeakTable<Map, Summit> Plans = new();

    public SummitLook Look { get; }
    public int Width { get; }
    public int Height { get; }

    // What the floor still holds: 0 nothing, 1 a slab that has come away from it, 2 the floor itself
    private readonly byte[] held;

    public static SummitLook? LookOf(Map map) => map.Name switch
    {
        "SpearPillar" => SummitLook.Whole,
        "SpearPillarDistorted" => SummitLook.Torn,
        "SpearPillarDialga" => SummitLook.Time,
        "SpearPillarPalkia" => SummitLook.Space,
        "HallOfOrigin" => SummitLook.Origin,
        "BellTower_Roof" => SummitLook.Roof,
        "SkyPillar_Top" => SummitLook.Pillar,
        "MtSilverCave_Summit" => SummitLook.Silver,
        "WhirlIslands_LugiaCave" => SummitLook.Deep,
        _ => null
    };

    public static bool Is(Map map) => LookOf(map) != null;

    /// <summary>
    /// Whether a Pokémon that stands on a summit is one of those the temple was raised to: they are drawn there as large as the
    /// field's sprites go, three tiles and a half tall, where anywhere else of Sinnoh nothing stands over two; and so are Ho-Oh on its
    /// tower, Rayquaza on its pillar and Lugia in its pool.
    /// </summary>
    public static bool IsLord(string species) => species.StartsWith("Dialga", StringComparison.Ordinal) || species.StartsWith("Palkia", StringComparison.Ordinal)
        || species.StartsWith("Giratina", StringComparison.Ordinal) || species.StartsWith("Arceus", StringComparison.Ordinal)
        || species.StartsWith("Ho-Oh", StringComparison.Ordinal) || species.StartsWith("Rayquaza", StringComparison.Ordinal)
        || species.StartsWith("Lugia", StringComparison.Ordinal);

    /// <summary>The shape of a summit's ruin, worked out as its map was made; null for every other map.</summary>
    public static Summit? Of(Map map) => Plans.TryGetValue(map, out var plan) ? plan : null;

    /// <summary>What is left of the floor at a cell of the map's outline: 0 nothing, 1 a loose slab, 2 the floor.</summary>
    public int At(int cx, int cz) => cx < 0 || cz < 0 || cx >= Width * Cells || cz >= Height * Cells ? 0 : held[cz * Width * Cells + cx];

    /// <summary>The same at a texel of the map (32 to a tile).</summary>
    public int AtTexel(int x, int z) => At(x < 0 ? -1 : x / CellTexels, z < 0 ? -1 : z / CellTexels);

    private static uint Hash(int x, int z, uint salt) => SplitMix.Hash(x * 7919 + z, salt);
    private static float Rand(int x, int z, uint salt) => (Hash(x, z, salt) >> 8) * (1f / 16777216f);

    /// <summary>The height a row of the temple lies at where nobody walks: the plateau's, or a ledge's.</summary>
    private static float LevelOf(int z) => z is >= North and <= South ? High : Low;

    /// <summary>
    /// Breaks the floor away from a summit's map (its builder's last step): every blocked tile that no column stands on or near
    /// becomes nothing, but for the slabs along the edge that hang on.
    /// </summary>
    public static void Shape(Map map)
    {
        if (LookOf(map) is not { } look || !map.HasRelief) return;
        if (IsAbroad(look))
        {
            ShapeAbroad(map, look);
            return;
        }
        var plan = new Summit(map, look);
        for (int z = 0; z < map.Height; z++)
            for (int x = 0; x < map.Width; x++)
            {
                if (!map.IsSolid(x, z)) continue;
                bool any = false;
                for (int i = 0; i < Cells * Cells && !any; i++) any = plan.At(x * Cells + i % Cells, z * Cells + i / Cells) != 0;
                var type = map.GetGroundTile(x, z);
                // (the way in stays the dark it is)
                if (type == TileType.CaveMouth && map.GetWarpAt(x, z) != null && look != SummitLook.Origin) continue;
                map.SetGroundTile(x, z, any ? TileType.Paving : TileType.Void, isSolid: true);
                map.SetHeight(x, z, look == SummitLook.Origin ? HallLevel(z) : LevelOf(z));
            }
        Plans.AddOrUpdate(map, plan);
    }

    private Summit(Map map, SummitLook look)
    {
        Look = look;
        Width = map.Width;
        Height = map.Height;
        int w = Width * Cells, h = Height * Cells;
        held = new byte[w * h];
        if (IsAbroad(look))
        {
            reached = Reached(map);
            wet = Wet(map);
            HoldAbroad(map);
            if (look == SummitLook.Deep) SetStones();
            return;
        }
        if (look == SummitLook.Origin)
        {
            Hall(map);
            return;
        }

        // The tiles the floor still has: what is walked, what a column stands on and its foot, the tear's own floor, and the gate's
        var kept = new bool[Width, Height];
        for (int z = 0; z < Height; z++)
            for (int x = 0; x < Width; x++)
                kept[x, z] = !map.IsSolid(x, z) || Stands(map, x, z) || Within(map, x, z) || Gate(x, z) || Stairwell(x, z);

        for (int cz = 0; cz < h; cz++)
            for (int cx = 0; cx < w; cx++)
            {
                int x = cx / Cells, z = cz / Cells;
                if (kept[x, z]) held[cz * w + cx] = (byte)(map.IsSolid(x, z) && Nibbled(kept, cx, cz) ? 0 : 2);
            }

        // The slabs that have come away along the edge and hang there: whole ones a tile across, and halves between them, fewer the
        // further out they are, their corners gone
        Slabs(kept, Cells, near => near switch { 1 => 0.17f, 2 => 0.12f, 3 => 0.06f, _ => 0f }, 5101);
        Slabs(kept, Cells / 2, near => near switch { 1 => 0.045f, 2 => 0.05f, 3 => 0.035f, 4 => 0.02f, _ => 0f }, 5103);
    }

    // The height a row of the hall lies at beside what is walked: the round floor's, or the landing's
    private static float HallLevel(int z) => z < StairTop + 2 ? HallHigh : Low;

    // The Hall of Origin: a round floor, the stair that climbs to it and the landing at its foot, each whole to a smooth edge; no slab
    // of it has ever come away
    private void Hall(Map map)
    {
        int w = Width * Cells;
        for (int cz = 0; cz < Height * Cells; cz++)
            for (int cx = 0; cx < w; cx++)
            {
                float x = (cx + 0.5f) / Cells, z = (cz + 0.5f) / Cells, dx = x - AxisX, dz = z - HallZ;
                float a = MathF.Abs(dx) / LandingWide, b = MathF.Abs(z - LandingZ) / LandingDeep;
                // (beside the stair's head the round floor stops where the stair begins: what is walked is never at two heights)
                bool round = dx * dx + dz * dz < HallReach * HallReach && z < StairTop + 2;
                if (!map.IsSolid(cx / Cells, cz / Cells) || round || z > StairFoot + 1 && a * a * a + b * b * b < 1f) held[cz * w + cx] = 2;
            }
    }

    private void Slabs(bool[,] kept, int block, Func<int, float> chance, uint salt)
    {
        int w = Width * Cells, across = Width * Cells / block, down = Height * Cells / block, per = Cells / block, reach = 4 * per;
        for (int bz = 0; bz < down; bz++)
            for (int bx = 0; bx < across; bx++)
            {
                if (kept[bx / per, bz / per] || Rand(bx, bz, salt) >= 0.2f) continue;
                int near = 99;
                for (int dz = -reach; dz <= reach; dz++)
                    for (int dx = -reach; dx <= reach; dx++)
                    {
                        int nx = bx + dx, nz = bz + dz;
                        if (nx < 0 || nz < 0 || nx >= across || nz >= down || !kept[nx / per, nz / per]) continue;
                        // (a slab belongs to the level it broke from)
                        if (LevelOf(nz / per) != LevelOf(bz / per)) continue;
                        near = Math.Min(near, Math.Max(Math.Abs(dx), Math.Abs(dz)));
                    }
                if (Rand(bx, bz, salt) >= chance(near)) continue;
                // (it stands clear of whatever is beside it)
                bool clear = true;
                for (int cz = bz * block - 1; cz <= (bz + 1) * block && clear; cz++)
                    for (int cx = bx * block - 1; cx <= (bx + 1) * block && clear; cx++) clear = At(cx, cz) != 1;
                if (!clear) continue;
                for (int cz = 0; cz < block; cz++)
                    for (int cx = 0; cx < block; cx++)
                    {
                        int side = Math.Min(cx, block - 1 - cx), end = Math.Min(cz, block - 1 - cz);
                        // (each corner is broken off as far as its own place says: a cell of it, or three)
                        float corner = Rand(bx * 2 + cx * 2 / block, bz * 2 + cz * 2 / block, salt + 1);
                        if (side + end < (int)(corner * (block > 4 ? 4f : 2f))) continue;
                        held[(bz * block + cz) * w + bx * block + cx] = 1;
                    }
            }
    }

    /// <summary>Whether something of the temple's stands on a tile (a column, a rift, the tear), or the great wheel is laid there.</summary>
    private static bool Stands(Map map, int x, int z)
    {
        float dx = MathF.Abs(x + 0.5f - AxisX) + 0.5f, dz = MathF.Abs(z + 0.5f - WheelZ) + 0.5f;
        if (dx * dx + dz * dz < 6.6f * 6.6f) return true;
        foreach (var prop in map.Props)
            if (prop.Type is PropType.Column or PropType.Rift or PropType.RiftShadow && prop.Covers(x, z)) return true;
        return false;
    }

    /// <summary>Whether a blocked tile lies within the nave, where the floor is whole: the columns' rubble, and the tear.</summary>
    private static bool Within(Map map, int x, int z)
    {
        if (x is < 26 or > 36 || z is < 20 or > South - 1) return false;
        int open = 0;
        for (int d = 1; d <= 6 && !(open == 15); d++)
        {
            if (!map.IsSolid(x - d, z)) open |= 1;
            if (!map.IsSolid(x + d, z)) open |= 2;
            if (!map.IsSolid(x, z - d)) open |= 4;
            if (!map.IsSolid(x, z + d)) open |= 8;
        }
        return open == 15;
    }

    private static bool Gate(int x, int z) => z is GateRow or GateRow + 1 && x is >= 27 and <= 35;

    private static bool Stairwell(int x, int z) => z is 54 or 55 or 56 && x is >= 29 and <= 33;

    // Whether a cell on the outside of a blocked tile that is kept has come away: a cell or two deep, by its place
    private static bool Nibbled(bool[,] kept, int cx, int cz)
    {
        int x = cx / Cells, z = cz / Cells;
        bool Gone(int tx, int tz) => tx < 0 || tz < 0 || tx >= kept.GetLength(0) || tz >= kept.GetLength(1) || !kept[tx, tz];
        int west = Gone(x - 1, z) ? cx % Cells : 99, east = Gone(x + 1, z) ? Cells - 1 - cx % Cells : 99;
        int north = Gone(x, z - 1) ? cz % Cells : 99, south = Gone(x, z + 1) ? Cells - 1 - cz % Cells : 99;
        int side = Math.Min(west, east), end = Math.Min(north, south);
        if (side < 3 && end < 3) return side + end < 1 + (int)(Rand(cx / 2, cz / 2, 5107) * 3f);
        if (side < 99) return side < (int)(Rand(x * 31 + (west < east ? 1 : 2), cz / 3, 5109) * 1.9f);
        return end < 99 && end < (int)(Rand(cx / 3, z * 31 + (north < south ? 1 : 2), 5111) * 1.6f);
    }
}
