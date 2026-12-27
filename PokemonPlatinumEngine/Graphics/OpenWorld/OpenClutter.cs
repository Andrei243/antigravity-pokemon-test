using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>The kinds of undergrowth (style guide, "Open world", "Undergrowth"); a mesh each (<see cref="OpenTreeArt.Clutter"/>).</summary>
internal enum OpenClutterKind { Bush, FlowerBush, GorseBush, SnowBush, Fern, Stones, SnowStones, Ivy, Reeds, Mushrooms, Log, Agave, DuneGrass }

/// <summary>A piece of undergrowth on an open map's ground.</summary>
internal readonly record struct OpenClutterPiece(Vector3 At, OpenClutterKind Kind, float Yaw, float Scale);

/// <summary>
/// The undergrowth (2026-12-25; style guide, "Open world", "Undergrowth"): what stands between the trees, strewn over a
/// chunk's finest ground by its cover, its slope and the water beside it, in thickets with open meadow between them.
/// Crags and ivy stand only on faces nobody walks. Like the tufts it is the picture's alone: walked through, never in
/// the way, the same on every machine (<see cref="SplitMix.Mix"/> of the chunk and the triangle, never <c>Dice</c>),
/// worked out on the streamer's worker. GPU-free.
/// </summary>
internal static class OpenClutter
{
    /// <summary>How far from the eye it is drawn, and over how many of those metres it shrinks to nothing.</summary>
    public const float Reach = 82f, Fade = 18f;

    public static readonly int Kinds = Enum.GetValues<OpenClutterKind>().Length;

    /// <summary>How far apart thickets gather, in metres: between them the ground is nearly open.</summary>
    private const float Thicket = 15f;

    // What a square metre of each cover holds, in a thicket (half as much again in its heart, a twentieth in the open)
    private static readonly (OpenClutterKind Kind, float Density, float Least, float Most)[] grass =
        { (OpenClutterKind.Bush, 0.020f, 0.8f, 1.5f), (OpenClutterKind.FlowerBush, 0.012f, 0.7f, 1.2f), (OpenClutterKind.GorseBush, 0.008f, 0.8f, 1.4f), (OpenClutterKind.Stones, 0.010f, 0.7f, 1.3f) };
    private static readonly (OpenClutterKind, float, float, float)[] deep =
        { (OpenClutterKind.Fern, 0.050f, 0.8f, 1.5f), (OpenClutterKind.Bush, 0.022f, 0.9f, 1.7f), (OpenClutterKind.Mushrooms, 0.012f, 0.8f, 1.6f), (OpenClutterKind.Log, 0.004f, 0.8f, 1.2f), (OpenClutterKind.Stones, 0.008f, 0.8f, 1.5f) };
    private static readonly (OpenClutterKind, float, float, float)[] highland =
        { (OpenClutterKind.Stones, 0.026f, 0.8f, 1.9f), (OpenClutterKind.GorseBush, 0.022f, 0.7f, 1.3f), (OpenClutterKind.Bush, 0.006f, 0.6f, 1.0f) };
    private static readonly (OpenClutterKind, float, float, float)[] sand =
        { (OpenClutterKind.DuneGrass, 0.030f, 0.8f, 1.6f), (OpenClutterKind.Agave, 0.007f, 0.8f, 1.5f), (OpenClutterKind.Stones, 0.010f, 0.6f, 1.4f) };
    private static readonly (OpenClutterKind, float, float, float)[] snow =
        { (OpenClutterKind.SnowBush, 0.014f, 0.7f, 1.4f), (OpenClutterKind.SnowStones, 0.018f, 0.7f, 1.8f) };

    // A hillside's, too steep to walk: bushes and ferns everywhere on it, so it is never a bare green ramp
    private static readonly (OpenClutterKind, float, float, float)[] slope =
        { (OpenClutterKind.Bush, 0.034f, 0.9f, 1.9f), (OpenClutterKind.Fern, 0.044f, 0.9f, 1.8f), (OpenClutterKind.GorseBush, 0.018f, 0.8f, 1.5f), (OpenClutterKind.FlowerBush, 0.010f, 0.8f, 1.3f), (OpenClutterKind.Stones, 0.012f, 0.8f, 2.0f) };

    /// <summary>The undergrowth of a chunk at its finest level; none at a thinned one.</summary>
    public static List<OpenClutterPiece> Of(BakedChunk chunk)
    {
        var pieces = new List<OpenClutterPiece>();
        if (chunk.Level != 0) return pieces;
        uint seed = SplitMix.Mix(0xbb67ae85u, (uint)chunk.ChunkX, (uint)chunk.ChunkZ);
        // Which way round the ground's triangles are wound: the first level one says which side is up
        float wound = 0f;
        for (int t = 0; t < chunk.GroundTriangles && wound == 0f; t++)
        {
            var (a, b, c) = Corners(chunk, t);
            var n = Vector3.Cross(b - a, c - a);
            if (MathF.Abs(n.Y) > 0.95f * n.Length() && n.Length() > 1e-4f) wound = MathF.Sign(n.Y);
        }
        if (wound == 0f) wound = 1f;
        for (int t = 0; t < chunk.GroundTriangles; t++)
        {
            var cover = chunk.Covers[chunk.Indices[t * 3]];
            if (OpenCovers.FamilyOf(cover) != OpenCovers.FamilyOf(chunk.Covers[chunk.Indices[t * 3 + 1]]) || OpenCovers.FamilyOf(cover) != OpenCovers.FamilyOf(chunk.Covers[chunk.Indices[t * 3 + 2]])) continue;
            var (a, b, c) = Corners(chunk, t);
            var cross = Vector3.Cross(b - a, c - a) * wound;
            float area = cross.Length() * 0.5f;
            if (area < 1e-6f) continue;
            float up = cross.Y / (2f * area);
            uint h = SplitMix.Mix(seed, (uint)t, 0x51u);
            float roll = (h & 0xFFFFFF) / (float)0x1000000 / area, share = ((h >> 24) & 0xFF) / 255f;
            uint g = SplitMix.Mix(seed, (uint)t, 0x52u);
            float u = (g & 0x3FF) / 1023f, v = ((g >> 10) & 0x3FF) / 1023f, yaw = ((g >> 20) & 0x3FF) / 1023f * MathF.Tau;
            if (u + v > 1f) { u = 1f - u; v = 1f - v; }
            var at = a + (b - a) * u + (c - a) * v;

            if (up is < 0.45f and > -0.25f)
            {
                // A face: ivy hanging down it, never on rock the mount climbs
                if (cover is not (OpenCover.Rock or OpenCover.RockDark)) continue;
                var n = cross / (2f * area);
                float outward = MathF.Atan2(n.X, n.Z);
                float ivy = Drift(at.X + at.Y * 0.31f, at.Z - at.Y * 0.47f, 11f, 0x77u) - 0.60f;
                if (ivy > 0f && roll < 0.13f * ivy) pieces.Add(new OpenClutterPiece(at + n * 0.05f, OpenClutterKind.Ivy, outward, 0.55f + 2.2f * MathF.Min(0.4f, ivy) + 0.6f * share));
                continue;
            }
            bool steep = up < 0.76f;
            if (up < 0.50f || steep && cover is not (OpenCover.Grass or OpenCover.GrassLight or OpenCover.GrassDeep or OpenCover.Highland)) continue;
            var table = steep ? slope : cover switch
            {
                OpenCover.Grass or OpenCover.GrassLight => grass,
                OpenCover.GrassDeep => deep,
                OpenCover.Highland => highland,
                OpenCover.Sand => sand,
                OpenCover.Snow => snow,
                _ => null
            };
            if (table == null) continue;
            int water = Shore(chunk, at);
            if (water > 0) continue;                        // under it
            if (water == 0 && cover is not (OpenCover.Snow or OpenCover.Sand))
            {
                if (roll < 0.16f) pieces.Add(new OpenClutterPiece(at - new Vector3(0, 0.05f, 0), OpenClutterKind.Reeds, yaw, 0.7f + 0.6f * share));
                continue;
            }
            float drift = Drift(at.X, at.Z, Thicket, 0x33u), much = (steep ? 0.45f : 0.06f) + 1.5f * Math.Clamp((drift - 0.56f) / 0.2f, 0f, 1f), sum = 0f;
            foreach (var (kind, density, least, most) in table)
            {
                sum += density * much;
                if (roll >= sum) continue;
                pieces.Add(new OpenClutterPiece(at - new Vector3(0, 0.03f, 0), kind, yaw, least + (most - least) * share));
                break;
            }
        }
        return pieces;
    }

    /// <summary>How large a piece is drawn at a distance from the eye.</summary>
    public static float Shown(float distance) => distance >= Reach ? 0f : Math.Clamp((Reach - distance) / Fade, 0f, 1f);

    /// <summary>
    /// What stands between the camera and the player bows out of the way: a bush, a log or an agave whose middle comes
    /// within a metre and a bit of the line from the one to the other shrinks into the ground, whole again as it is passed.
    /// </summary>
    public static float Aside(in OpenClutterPiece piece, Vector3 eye, Vector3 feet)
    {
        if (piece.Kind is not (OpenClutterKind.Bush or OpenClutterKind.FlowerBush or OpenClutterKind.GorseBush or OpenClutterKind.SnowBush or OpenClutterKind.Agave or OpenClutterKind.Reeds or OpenClutterKind.Log)) return 1f;
        float ax = feet.X - eye.X, az = feet.Z - eye.Z, along = ax * ax + az * az;
        // (past the player's feet, or with the camera straight overhead, it hides nobody)
        if (along < 0.25f || along > 400f) return 1f;
        float t = ((piece.At.X - eye.X) * ax + (piece.At.Z - eye.Z) * az) / along;
        if (t is < -0.15f or > 0.97f) return 1f;
        float off = MathF.Sqrt((piece.At.X - eye.X - ax * t) * (piece.At.X - eye.X - ax * t) + (piece.At.Z - eye.Z - az * t) * (piece.At.Z - eye.Z - az * t));
        float wide = 0.55f * piece.Scale, s = Math.Clamp((off - wide) / 0.7f, 0f, 1f);
        // Eased along the line too, so none leaps up as the player passes it
        float end = Math.Clamp((t - 0.85f) / 0.12f, 0f, 1f);
        return MathF.Max(s * s * (3f - 2f * s), end);
    }

    /// <summary>A smooth noise of the place, nought to one, a hill of it some <paramref name="wide"/> metres across: where a thicket or a cliff's ivy gathers and how it thins to its edge.</summary>
    private static float Drift(float x, float z, float wide, uint salt)
    {
        static float Of(float x, float z, uint salt)
        {
            float fx = MathF.Floor(x), fz = MathF.Floor(z), u = x - fx, v = z - fz;
            u = u * u * (3f - 2f * u); v = v * v * (3f - 2f * v);
            float At(int i, int k) => (SplitMix.Mix(salt, (uint)((int)fx + i), (uint)((int)fz + k)) & 0xFFFF) / 65535f;
            return (At(0, 0) * (1f - u) + At(1, 0) * u) * (1f - v) + (At(0, 1) * (1f - u) + At(1, 1) * u) * v;
        }
        return 0.7f * Of(x / wide, z / wide, salt) + 0.3f * Of(x / wide * 2.7f, z / wide * 2.7f, salt + 1u);
    }

    // 1 under water, 0 on the shore just over it, −1 away from any
    private static int Shore(BakedChunk chunk, Vector3 at)
    {
        float side = OpenMap.ChunkSide / (float)OpenPos.PerMetre, cell = side / BakedChunk.WaterCells;
        int i = Math.Clamp((int)MathF.Floor((at.X - chunk.ChunkX * side) / cell), 0, BakedChunk.WaterCells - 1), k = Math.Clamp((int)MathF.Floor((at.Z - chunk.ChunkZ * side) / cell), 0, BakedChunk.WaterCells - 1);
        int found = -1;
        for (int dk = -1; dk <= 1; dk++)
            for (int di = -1; di <= 1; di++)
            {
                int ci = i + di, ck = k + dk;
                if (ci < 0 || ck < 0 || ci >= BakedChunk.WaterCells || ck >= BakedChunk.WaterCells) continue;
                int level = chunk.WaterAt(ci, ck);
                if (level == BakedChunk.NoWater) continue;
                float over = at.Y - level / (float)OpenPos.PerMetre;
                if (over < -0.12f) return 1;
                if (over < 0.55f) found = 0;
            }
        return found;
    }

    private static (Vector3, Vector3, Vector3) Corners(BakedChunk c, int t) => (Pos(c, c.Indices[t * 3]), Pos(c, c.Indices[t * 3 + 1]), Pos(c, c.Indices[t * 3 + 2]));

    private static Vector3 Pos(BakedChunk c, int v) =>
        new(c.Positions[v * 3] / (float)OpenPos.PerMetre, c.Positions[v * 3 + 1] / (float)OpenPos.PerMetre, c.Positions[v * 3 + 2] / (float)OpenPos.PerMetre);
}
