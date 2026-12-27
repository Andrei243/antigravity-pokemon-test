using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The air of a waterfall, a desert and a snowfield (style guide, "Livelier land", "What the land does"): the spray at a fall's
/// foot with a rainbow in it by day, whirls of dust and tumbleweeds over the dry sand, and whirls of snow. Each is a pure function
/// of the field's clock and of the place, never <c>Dice</c>, and the picture's alone. GPU-free.
/// </summary>
internal static class LandAirs
{
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    // ------------------------------------------------------------------ waterfalls

    /// <summary>A waterfall: the tiles its foot lies on from west to east, the row it falls into, and how many rows it comes down.</summary>
    internal readonly record struct Fall(int X0, int X1, int Foot, int Tall)
    {
        public int Wide => X1 - X0 + 1;
        public float Middle => (X0 + X1 + 1) / 2f;
    }

    private static readonly ConditionalWeakTable<Map, Dictionary<(int, int), Fall[]>> FallsByMap = new();

    /// <summary>The waterfalls whose foot begins in one chunk of a map: looked for once.</summary>
    public static Fall[] FallsIn(Map map, int cx, int cz)
    {
        var known = FallsByMap.GetOrCreateValue(map);
        if (known.TryGetValue((cx, cz), out var falls)) return falls;
        var found = new List<Fall>();
        bool Falls(int x, int z) => map.InBounds(x, z) && map.BehaviourAt(x, z) == TileBehavior.Waterfall;
        // (one under a bridge or a built floor is not seen)
        bool Foot(int x, int z) => Falls(x, z) && !Falls(x, z + 1) && map.DeckAt(x, z) == null && map.InBounds(x, z + 1) && map.DeckAt(x, z + 1) == null;
        for (int z = cz * Map.ChunkTiles; z < (cz + 1) * Map.ChunkTiles; z++)
            for (int x = cx * Map.ChunkTiles; x < (cx + 1) * Map.ChunkTiles; x++)
            {
                if (!Foot(x, z) || Foot(x - 1, z)) continue;
                int east = x, tall = 1;
                while (Foot(east + 1, z)) east++;
                while (Falls(x, z - tall)) tall++;
                found.Add(new Fall(x, east, z, tall));
            }
        return known[(cx, cz)] = found.ToArray();
    }

    /// <summary>The waterfalls about the player.</summary>
    public static IEnumerable<Fall> FallsNear(Map map, float px, float pz)
    {
        int x0 = (int)MathF.Floor((px - 18f) / Map.ChunkTiles), x1 = (int)MathF.Floor((px + 18f) / Map.ChunkTiles);
        int z0 = (int)MathF.Floor((pz - 14f) / Map.ChunkTiles), z1 = (int)MathF.Floor((pz + 14f) / Map.ChunkTiles);
        for (int z = z0; z <= z1; z++)
            for (int x = x0; x <= x1; x++)
                foreach (var fall in FallsIn(map, x, z))
                    if (fall.X1 > px - 17f && fall.X0 < px + 17f && MathF.Abs(fall.Foot - pz) < 13f) yield return fall;
    }

    /// <summary>The spray where a fall comes down: puffs that swell and rise from its foot, and drops thrown up out of it.</summary>
    public static void Spray(in WildMoment at, List<WildQuad> into)
    {
        foreach (var fall in FallsNear(at.Map, at.X, at.Z))
        {
            float vs = MapScene.VerticalScaleOf(at.Map), foot = at.Ground(fall.Middle, fall.Foot + 1.3f), front = fall.Foot + 1.12f;
            int puffs = Math.Min(14, 2 + fall.Wide * 2);
            for (int i = 0; i < puffs; i++)
            {
                double beat = at.Now * (0.42 + 0.16 * Rand(i, fall.X0, 1301)) + Rand(i, fall.Foot, 1302);
                int n = (int)(Math.Floor(beat) % 100000);
                float u = (float)(beat - Math.Floor(beat)), x = fall.X0 + fall.Wide * Rand(n, i * 7 + fall.X0, 1303);
                into.Add(new WildQuad(new Vector3(x, foot - 0.12f + 0.75f * u * vs * 0.5f, front + 0.25f * Rand(n, i, 1304)), WildlifeArt.Mist, new Color(236, 246, 255, (int)(205f * MathF.Sin(MathF.PI * MathF.Min(1f, u * 1.15f)))), Size: 1f + 0.9f * u));
            }
            for (int i = 0; i < Math.Min(8, 1 + fall.Wide); i++)
            {
                double beat = at.Now * 1.5 + Rand(i, fall.X0 + fall.Foot, 1305);
                int n = (int)(Math.Floor(beat) % 100000);
                float u = (float)(beat - Math.Floor(beat)), x = fall.X0 + fall.Wide * Rand(n, i * 5 + fall.X0, 1306) + (Rand(n, i, 1307) - 0.5f) * 1.2f * u;
                into.Add(new WildQuad(new Vector3(x, foot - 0.2f + (2.4f * u - 2.5f * u * u) * (0.5f + 0.4f * Rand(n, i, 1308)) * vs, front + 0.3f), WildlifeArt.Drop, new Color(226, 244, 255, 220), Size: 0.8f));
            }
        }
    }

    /// <summary>A rainbow's five bands from its rim in, and how much of it is seen at the most.</summary>
    public static readonly Color[] Bow = { new(255, 110, 110, 255), new(255, 190, 96, 255), new(250, 240, 130, 255), new(120, 226, 150, 255), new(120, 176, 255, 255) };
    public const float BowMost = 0.46f, BowBand = 0.19f;

    /// <summary>How strongly a fall's rainbow is seen: by day in clear weather, over a fall two tiles wide or three tall in the open, coming and going slowly.</summary>
    public static float BowAt(in Fall fall, bool cave, float hour, FieldWeather weather, double now) =>
        cave || weather != FieldWeather.Clear || hour < 7f || hour > 17.5f || fall.Wide < 2 && fall.Tall < 3 ? 0f
        : BowMost * (Core.Accessibility.ReduceMotion ? 0.8f : 0.72f + 0.28f * MathF.Sin((float)(now % 3600.0) * 0.3f + fall.X0));

    /// <summary>How far across a fall's rainbow reaches from its middle, in tiles.</summary>
    public static float BowReach(in Fall fall) => Math.Clamp(1.5f + fall.Wide * 0.35f, 2f, 4.2f);

    // ------------------------------------------------------------------ dry sand and snow

    internal enum DryKind { None, Dust, Snow }

    private static readonly ConditionalWeakTable<Map, Dictionary<(int, int), DryKind>> DryByMap = new();

    /// <summary>Whether a chunk of a map is desert or snowfield: an eighth of it that ground at the least and no less than its lawn, and for sand hardly any water near, or it is a beach.</summary>
    public static DryKind DryOf(Map map, int cx, int cz)
    {
        var known = DryByMap.GetOrCreateValue(map);
        if (known.TryGetValue((cx, cz), out var kind)) return kind;
        int sand = 0, snow = 0, water = 0, lawn = 0, all = 0;
        for (int z = cz * Map.ChunkTiles; z < (cz + 1) * Map.ChunkTiles; z += 2)
            for (int x = cx * Map.ChunkTiles; x < (cx + 1) * Map.ChunkTiles; x += 2)
            {
                if (!map.InBounds(x, z)) continue;
                all++;
                switch (map.GetGroundTile(x, z))
                {
                    case TileType.Sand: sand++; break;
                    case TileType.Snow: snow++; break;
                    case TileType.Water: water++; break;
                    case TileType.Grass or TileType.FlowerGrass or TileType.TallGrass: lawn++; break;
                }
            }
        return known[(cx, cz)] = all == 0 ? DryKind.None : snow > all * 0.125f && snow >= lawn ? DryKind.Snow : sand > all * 0.125f && sand >= lawn && water < all * 0.03f ? DryKind.Dust : DryKind.None;
    }

    private static DryKind DryAt(Map map, float x, float z)
    {
        int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
        if (!map.InBounds(tx, tz) || map.IsSolid(tx, tz)) return DryKind.None;
        var ground = map.GetGroundTile(tx, tz);
        if (ground is not (TileType.Sand or TileType.Snow)) return DryKind.None;
        var kind = DryOf(map, tx / Map.ChunkTiles, tz / Map.ChunkTiles);
        return kind == DryKind.Dust && ground == TileType.Sand || kind == DryKind.Snow && ground == TileType.Snow ? kind : DryKind.None;
    }

    /// <summary>A stretch of dry land this wide has a whirl on it once in so many seconds, for so long.</summary>
    public const int WhirlSquare = 13;
    public const float WhirlEvery = 24f, WhirlLasts = 11f;

    /// <summary>A tumbleweed rolls along a row of this many tiles, at this pace, east with the wind.</summary>
    public const int WeedRun = 30, WeedRows = 6;
    public const float WeedPace = 2.7f;

    public static void Drylands(in WildMoment at, List<TravelQuad> into, List<WildQuad> wild)
    {
        if (Core.Accessibility.ReduceMotion || at.Map.IsCave) return;
        float vs = MapScene.VerticalScaleOf(at.Map);
        foreach (var (sx, sz) in FieldWildlife.Squares(at, WhirlSquare))
        {
            double clock = at.Now / WhirlEvery + Rand(sx, sz, 1311);
            int n = (int)(Math.Floor(clock) % 100000), key = sx * 131 + sz;
            float t = (float)((clock - Math.Floor(clock)) * WhirlEvery);
            if (t > WhirlLasts || Rand(n, key, 1312) > 0.7f) continue;
            float x = sx * WhirlSquare + 2f + Rand(n, key, 1313) * (WhirlSquare - 5f) + 0.42f * t + 0.8f * MathF.Sin(t * 0.8f + key), z = sz * WhirlSquare + 2f + Rand(n, key, 1314) * (WhirlSquare - 4f) + 0.7f * MathF.Cos(t * 0.6f + key);
            var kind = DryAt(at.Map, x, z);
            if (kind == DryKind.None) continue;
            float strong = MathF.Min(1f, MathF.Min(t / 1.5f, (WhirlLasts - t) / 2f)), foot = at.Ground(x, z);
            // (it keeps off whoever is played)
            strong *= Math.Clamp((MathF.Sqrt((x - at.X) * (x - at.X) + (z - at.Z) * (z - at.Z)) - 1.4f) / 1.2f, 0f, 1f);
            if (strong < 0.05f) continue;
            var tint = kind == DryKind.Dust ? new Color(226, 186, 118, 255) : new Color(255, 255, 255, 255);
            // The funnel, winding, and leaning about as it goes; a skirt of dust at its foot, and what it has picked up going round it
            float size = (kind == DryKind.Dust ? 1.05f : 0.85f) * (0.4f + 0.6f * strong), lean = 0.12f * MathF.Sin(t * 1.3f + key);
            into.Add(new TravelQuad(SkyArt.Whirl((int)(at.Now * 13.0 % SkyArt.WhirlFrames)), new Vector3(x + lean, foot - 0.06f, z), tint with { A = (byte)(245f * strong) }, Size: size, Glows: kind == DryKind.Snow && FieldWildlife.IsDay(at.Hour)));
            for (int i = 0; i < 6; i++)
            {
                float turn = t * 6.5f + i * MathF.Tau / 6f, out1 = 0.55f + 0.12f * (i % 3);
                wild.Add(new WildQuad(new Vector3(x + MathF.Cos(turn) * out1, foot - 0.3f, z + 0.05f + MathF.Sin(turn) * 0.3f), WildlifeArt.Puff + i % 2, tint with { A = (byte)(170f * strong) }, Size: 0.5f + 0.1f * (i % 3)));
                wild.Add(new WildQuad(new Vector3(x + MathF.Cos(turn * 1.2f) * (0.35f + 0.09f * i), foot + 0.28f * i * vs - 0.6f, z + 0.06f + 0.1f * MathF.Sin(turn * 1.2f)), WildlifeArt.Mote, PixelCanvas.Shadow(tint, kind == DryKind.Dust ? 0.45f : 0.2f) with { A = (byte)(240f * strong) }));
            }
        }
        // Tumbleweeds, one row in two
        int row0 = (int)MathF.Floor((at.Z - FieldWildlife.ReachNorth) / WeedRows), row1 = (int)MathF.Floor((at.Z + FieldWildlife.ReachSouth) / WeedRows);
        for (int row = row0; row <= row1; row++)
            for (int run = (int)MathF.Floor((at.X - FieldWildlife.ReachX) / WeedRun) - 1; run <= (int)MathF.Floor((at.X + FieldWildlife.ReachX) / WeedRun); run++)
            {
                double clock = at.Now * WeedPace / (WeedRun * 1.8) + Rand(run, row, 1321);
                int n = (int)(Math.Floor(clock) % 100000), key = run * 131 + row;
                float along = (float)((clock - Math.Floor(clock)) * WeedRun * 1.8);
                if (along > WeedRun || Rand(n, key, 1322) > 0.55f) continue;
                float x = run * WeedRun + along, z = (row + Rand(n, key, 1323)) * WeedRows + 0.5f * MathF.Sin(along * 0.35f);
                if (MathF.Abs(x - at.X) > FieldWildlife.ReachX + 1f || DryAt(at.Map, x, z) != DryKind.Dust || DryAt(at.Map, x + 0.6f, z) != DryKind.Dust || DryAt(at.Map, x - 0.6f, z) != DryKind.Dust) continue;
                if (MathF.Abs(x - at.X) < 1.1f && MathF.Abs(z - at.Z) < 1.1f) continue;
                float hop = 0.34f * MathF.Abs(MathF.Sin(along * 0.9f + key)), ground = at.Ground(x, z);
                into.Add(new TravelQuad(SkyArt.BalloonShade, new Vector3(x + 0.1f, ground + 0.03f, z - 0.05f), new Color(60, 40, 40, 90), Flat: true, Size: 0.34f - 0.1f * hop));
                into.Add(new TravelQuad(SkyArt.Weed((int)(along * 3.4f) % SkyArt.WeedFrames), new Vector3(x, ground - 0.04f + hop, z), Color.White, Size: 0.8f));
            }
    }
}
