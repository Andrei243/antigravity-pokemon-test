using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// The high places of other regions (style guide, "High places"): the Bell Tower's roof over Ecruteak City, the top of Sky Pillar and
/// Mt. Silver's summit. Their files say only which tiles are walked; here each is given the shape of what it is, and the heights of the
/// ground nobody walks: the pagoda's roof falling away on four sides, the broken court the pillar ends in, the mountain's own ridge.
/// As on Mt. Coronet nothing that is walked moves: an open tile stays open at its height, a blocked one blocked.
/// </summary>
internal sealed partial class Summit
{
    /// <summary>Whether a look is a high place of another region than Sinnoh.</summary>
    public static bool IsAbroad(SummitLook look) => look >= SummitLook.Roof;

    /// <summary>Whether this is one of them.</summary>
    public bool Abroad => IsAbroad(Look);

    /// <summary>The middle of the Bell Tower's roof in tiles, half the width of the floor on it, and how far its eaves reach along a side and at a corner.</summary>
    public const float RoofX = 15.5f, RoofZ = 15.5f, RoofFloor = 4.5f, RoofSide = 8.8f, RoofCorner = 10.1f;

    /// <summary>The stair through the roof's south side: its column, and the row of its foot.</summary>
    public const int RoofStairX = 15, RoofStairFoot = 24;

    /// <summary>The two courts of Sky Pillar's top: the middle line of both, the heart of the upper one, where Rayquaza lies, and the heart of the lower.</summary>
    public const float PillarX = 14.5f, PillarZ = 6.6f, PillarCourtZ = 12.6f;

    /// <summary>The middle line of Mt. Silver's ridge, the row its path ends on, and the row of the cave's mouth it begins at.</summary>
    public const float SilverX = 30.5f;
    /// <inheritdoc cref="SilverX"/>
    public const int SilverHead = 10, SilverMouth = 36;

    /// <summary>Lugia's cavern: the middle line of it all, the heart of the pool where it rests, and the heart of the basin on the islet before it.</summary>
    public const float DeepX = 16.5f, DeepZ = 17.6f, BasinZ = 30.5f;

    /// <summary>What stands out of the cavern's water: where, and which; from ten on it is a crystal.</summary>
    public IReadOnlyList<(float X, float Z, int Kind)> Stones => stones;
    private readonly List<(float X, float Z, int Kind)> stones = new();

    // Which tiles are water anyone can ride over
    private readonly bool[,] wet = new bool[0, 0];

    private static bool[,] Wet(Map map)
    {
        var water = new bool[map.Width, map.Height];
        for (int z = 0; z < map.Height; z++)
            for (int x = 0; x < map.Width; x++)
                water[x, z] = map.IsDeepWater(x, z) || map.GetGroundTile(x, z) == TileType.Water;
        return water;
    }

    /// <summary>Whether a tile that can be come to is dry ground.</summary>
    public bool Dry(int x, int z) => Walked(x, z) && !wet[x, z];

    // The ring of rocks that shuts the pool in, one to every blocked tile beside its water, and a few things further out in the lake
    private void SetStones()
    {
        for (int z = 0; z < 24; z++)
            for (int x = 0; x < Width; x++)
            {
                if (Walked(x, z) || At(x * Cells + 4, z * Cells + 4) != 0) continue;
                bool beside = false;
                foreach (var (dx, dz) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) }) beside |= Walked(x + dx, z + dz) && wet[x + dx, z + dz];
                // (the south side of the pool is the islet's own shore)
                if (!beside || z > 22 && MathF.Abs(x + 0.5f - DeepX) < 1.2f) continue;
                int kind = Hash(x, z, 6121) % 7 == 0 ? 10 + (int)(Hash(x, z, 6123) % 3) : (int)(Hash(x, z, 6125) % 4);
                // (they bow outward, as the falls behind them do, and here and there another stands behind)
                float aside = x + 0.5f - DeepX, bow = MathF.Abs(aside) > 4f ? MathF.Sign(aside) * (0.5f * MathF.Sin(MathF.PI * Math.Clamp((z - 13f) / 10f, 0f, 1f)) + 0.34f * Rand(x, z, 6127)) : 0.24f * (Rand(x, z, 6127) - 0.5f);
                float back = z < 13 ? -0.45f * Rand(x, z, 6141) : 0f;
                stones.Add((x + 0.5f + bow, z + 0.72f + 0.24f * (Rand(x, z, 6129) - 0.5f) + back, kind));
                if (z < 23 && Hash(x, z, 6143) % 5 < 2) stones.Add((x + 0.5f + bow + (MathF.Abs(aside) > 4f ? MathF.Sign(aside) * (0.9f + 0.5f * Rand(x, z, 6145)) : 0.5f), z + 0.72f - (z < 13 ? 0.9f : 0.3f), (int)(Hash(x, z, 6147) % 4)));
            }
        foreach (var stone in new[] { (7.9f, 21.6f, 11), (25.4f, 22.4f, 10), (8.6f, 23.1f, 1), (24.1f, 24.2f, 3), (2.1f, 30.6f, 12), (30.9f, 25.4f, 10), (24.6f, 35.1f, 11), (25.6f, 35.9f, 0), (7.9f, 31.3f, 2), (29.6f, 34.4f, 1), (1.4f, 23.4f, 0), (31.2f, 20.8f, 2) })
            stones.Add(stone);
    }

    // Which tiles anyone can come to from a way in
    private readonly bool[,] reached = new bool[0, 0];

    /// <summary>Whether a tile of a high place is one that can be come to on foot.</summary>
    public bool Walked(int x, int z) => x >= 0 && z >= 0 && x < reached.GetLength(0) && z < reached.GetLength(1) && reached[x, z];

    /// <summary>How far a point is from the nearest tile that is walked, in tiles; nought on one.</summary>
    public float FromWalked(float x, float z, int within = 7)
    {
        int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
        float best = 99f;
        for (int dz = -within; dz <= within; dz++)
            for (int dx = -within; dx <= within; dx++)
            {
                if (!Walked(tx + dx, tz + dz) || wet[tx + dx, tz + dz]) continue;
                float ax = MathF.Max(0f, MathF.Max(tx + dx - x, x - (tx + dx + 1))), az = MathF.Max(0f, MathF.Max(tz + dz - z, z - (tz + dz + 1)));
                best = MathF.Min(best, ax * ax + az * az);
            }
        return best >= 99f ? 99f : MathF.Sqrt(best);
    }

    private static bool[,] Reached(Map map)
    {
        var seen = new bool[map.Width, map.Height];
        var todo = new Queue<(int X, int Z)>();
        foreach (var warp in map.Warps)
            if (map.InBounds(warp.SourceX, warp.SourceY) && !seen[warp.SourceX, warp.SourceY])
            {
                seen[warp.SourceX, warp.SourceY] = true;
                todo.Enqueue((warp.SourceX, warp.SourceY));
            }
        while (todo.Count > 0)
        {
            var (x, z) = todo.Dequeue();
            foreach (var (dx, dz) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
            {
                int nx = x + dx, nz = z + dz;
                if (!map.InBounds(nx, nz) || seen[nx, nz] || map.IsSolid(nx, nz)) continue;
                seen[nx, nz] = true;
                todo.Enqueue((nx, nz));
            }
        }
        return seen;
    }

    /// <summary>How far the eaves reach from the middle of the roof, by how near a corner (0 in the middle of a side, 1 at the corner): a pagoda's, drawn out to points.</summary>
    public static float Eaves(float corner) => RoofSide + (RoofCorner - RoofSide) * corner * corner * corner;

    /// <summary>How far under the floor a point of the roof lies, given how far beyond the floor's edge it is and how near a corner: the corners turn up.</summary>
    public static float RoofFall(float beyond, float corner)
    {
        float t = Math.Clamp(beyond / 5f, 0f, 1.2f), c = corner * corner;
        return 0.6251f * beyond - 1.15f * c * c * t * t;
    }

    /// <summary>How far under its floor the Bell Tower's roof lies at a point of the map: nothing on the floor itself.</summary>
    public static float RoofDown(float x, float z)
    {
        float ax = MathF.Abs(x - RoofX), az = MathF.Abs(z - RoofZ), m = MathF.Max(ax, az), beyond = MathF.Max(0f, m - RoofFloor);
        return beyond <= 0f ? 0f : RoofFall(beyond, MathF.Min(ax, az) / m);
    }

    private static float Smooth(float x, float z, uint salt)
    {
        int ix = (int)MathF.Floor(x), iz = (int)MathF.Floor(z);
        float fx = x - ix, fz = z - iz;
        fx = fx * fx * (3f - 2f * fx);
        fz = fz * fz * (3f - 2f * fz);
        float a = Rand(ix, iz, salt), b = Rand(ix + 1, iz, salt), c = Rand(ix, iz + 1, salt), d = Rand(ix + 1, iz + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fz;
    }

    /// <summary>How far to either side of its path Mt. Silver's ridge goes before the clouds have it, at a row, in tiles.</summary>
    public static float SilverReach(float z, bool east) => 3.1f + 2.3f * Smooth(z / 3.4f, east ? 11f : 3f, 6101) + (z < SilverHead + 3 ? 1.5f * Math.Clamp((SilverHead + 3 - z) / 4f, 0f, 1f) : 0f);

    private void HoldAbroad(Map map)
    {
        int w = Width * Cells;
        for (int cz = 0; cz < Height * Cells; cz++)
            for (int cx = 0; cx < w; cx++)
            {
                float x = (cx + 0.5f) / Cells, z = (cz + 0.5f) / Cells;
                if (Look == SummitLook.Deep ? Dry(cx / Cells, cz / Cells) || !Walked(cx / Cells, cz / Cells) && Holds(x, z, cx, cz) : Walked(cx / Cells, cz / Cells) || Holds(x, z, cx, cz)) held[cz * w + cx] = 2;
            }
        if (Look != SummitLook.Pillar) return;
        // Pieces of the court that have come away and hang beside it
        var kept = new bool[Width, Height];
        for (int z = 0; z < Height; z++)
            for (int x = 0; x < Width; x++)
                for (int i = 0; i < Cells * Cells && !kept[x, z]; i++) kept[x, z] = At(x * Cells + i % Cells, z * Cells + i / Cells) != 0;
        Slabs(kept, Cells, near => near switch { 1 => 0.045f, 2 => 0.06f, 3 => 0.04f, _ => 0f }, 6103);
        Slabs(kept, Cells / 2, near => near switch { 1 => 0.02f, 2 => 0.03f, 3 => 0.02f, _ => 0f }, 6105);
    }

    private bool Holds(float x, float z, int cx, int cz)
    {
        switch (Look)
        {
            case SummitLook.Roof:
            {
                // (the picture of the roof has its edge to the texel; a cell is kept wherever any of it may lie)
                float ax = MathF.Abs(x - RoofX), az = MathF.Abs(z - RoofZ), m = MathF.Max(ax, az), n = m < 0.01f ? 0f : MathF.Min(ax, az) / m;
                return m < Eaves(n) + 0.15f;
            }
            case SummitLook.Pillar:
            {
                float from = FromWalked(x, z, 2);
                // (broken to whole cells, deeper here and there)
                return from < 0.62f + 0.5f * Rand(cx / 3, cz / 3, 6107) - (Rand(cx / 7, cz / 7, 6109) < 0.16f ? 0.4f : 0f);
            }
            case SummitLook.Deep:
            {
                // (the islet: its two courts worn round, its steps with a shoulder of rock to either side, and under the basin whole)
                if (MathF.Abs(x - DeepX) < 2f && MathF.Abs(z - BasinZ) < 2f) return true;
                // (and the way out goes on into the rock)
                if (MathF.Abs(x - DeepX) < 1.5f && z is >= 38.5f and < 41.5f) return true;
                float from = FromWalked(x, z, 1);
                bool steps = z is >= 23.2f and < 26f or >= 35f and < 37f;
                return from < (steps ? 0.5f + 0.16f * Rand(cx / 3, cz / 3, 6131) : 0.66f + 0.34f * Rand(cx / 3, cz / 3, 6133) + 0.3f * (Smooth(x / 2.1f, z / 2.1f, 6135) - 0.5f));
            }
            default:
            {
                if (z is < 1.2f || z > SilverMouth + 4.5f) return false;
                float off = MathF.Max(0f, MathF.Abs(x - SilverX) - 1.5f);
                bool east = x > SilverX;
                float reach = SilverReach(z, east);
                // (round at the head of it, and round again under the cave's mouth)
                if (z < 6f) reach = MathF.Min(reach, 6.4f * MathF.Sqrt(MathF.Max(0f, 1f - (6f - z) * (6f - z) / 23f)) - 1.5f);
                if (z > SilverMouth) reach = MathF.Min(reach, 5.2f * MathF.Sqrt(MathF.Max(0f, 1f - (z - SilverMouth) * (z - SilverMouth) / 20f)) - 1.5f);
                return off < reach + 0.7f * (Rand(cx / 2, cz / 2, 6111) - 0.5f);
            }
        }
    }

    // The height the ground lies at on a tile nobody walks
    private float LevelAbroad(Map map, int x, int z)
    {
        switch (Look)
        {
            case SummitLook.Roof:
            {
                return 5f - RoofDown(x + 0.5f, z + 0.5f);
            }
            case SummitLook.Pillar:
                return 1f;
            case SummitLook.Deep:
                return z is >= 26 and < 35 ? 3f : z is 24 or 25 or 35 or 36 ? map.HeightAt((int)DeepX, z) : 1f;
            default:
            {
                int row = Math.Clamp(z, SilverHead, SilverMouth);
                float path = map.HeightAt((int)SilverX, row), off = MathF.Max(0f, MathF.Abs(x + 0.5f - SilverX) - 1.5f);
                float fall = 0.12f + 0.56f * off + 0.3f * (Rand(x, z, 6113) - 0.5f);
                if (off <= 0f) fall = 0f;
                // The summit itself rises over the head of the path, and under the cave's mouth the mountain falls away
                float dx = x + 0.5f - SilverX - 0.3f, dz = z + 0.5f - 5.4f, rise = z < SilverHead ? 2.1f * MathF.Exp(-(dx * dx * 0.8f + dz * dz) / 9.5f) : 0f;
                if (z < 5) fall += 0.5f * (5 - z);
                if (z > SilverMouth) fall += 0.62f * (z - SilverMouth);
                return path - fall + rise;
            }
        }
    }

    private static void ShapeAbroad(Map map, SummitLook look)
    {
        var plan = new Summit(map, look);
        // (each is looked at through the summits' own lens, which takes in what lies round it)
        map.Camera = FieldCamera.SpearPillar;
        var heights = new float[map.Width, map.Height];
        for (int z = 0; z < map.Height; z++)
            for (int x = 0; x < map.Width; x++)
                if (!plan.Walked(x, z)) heights[x, z] = plan.LevelAbroad(map, x, z);
        for (int z = 0; z < map.Height; z++)
            for (int x = 0; x < map.Width; x++)
            {
                if (plan.Walked(x, z)) continue;
                bool any = false;
                for (int i = 0; i < Cells * Cells && !any; i++) any = plan.At(x * Cells + i % Cells, z * Cells + i / Cells) != 0;
                map.SetGroundTile(x, z, any ? TileType.Paving : TileType.Void, isSolid: map.IsSolid(x, z));
                // (the cavern's water lies level wherever it is)
                map.SetHeight(x, z, any || look != SummitLook.Deep ? heights[x, z] : 1f);
            }
        Plans.AddOrUpdate(map, plan);
    }
}
