using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What moves in a cave (style guide, "Caves", "What moves in a cave"): the flames of its torches, water dripping from its
/// roof, bats crossing, glints on its crystals, spores over its caps, embers over a floor of fire, dust, and the daylight that
/// falls in at its mouths and through its roof. As <see cref="FieldWildlife"/>, each is a pure function of the field's clock
/// and of the place it belongs to (a hash of it, never <c>Dice</c>) and keeps no state. GPU-free.
/// </summary>
internal static class CaveLife
{
    /// <summary>A stretch of cave this wide and deep has a colony of bats, which crosses it about once in <see cref="BatsEvery"/> seconds.</summary>
    public const int BatsWide = 26, BatsDeep = 16;
    public const float BatsEvery = 19f, BatPace = 5.2f, BatHeight = 2.7f, BatRun = 34f;

    /// <summary>One drip at most to a stretch of so many tiles, how long a drop falls and how long its ring lasts.</summary>
    public const int DripSquare = 5, SkylightSquare = 9;
    public const float DripFall = 0.55f, DripRing = 0.66f, DripHeight = 3.6f;

    private static Color Rgb(int r, int g, int b, int a = 255) => new(r, g, b, a);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>Everything moving round the player in a cave at a moment.</summary>
    public static void Quads(in WildMoment at, List<WildQuad> into)
    {
        var map = at.Map;
        var kind = CaveKinds.Of(map);
        // A cave that is built (the Ruins of Alph, the Burned Tower) has its dust and nothing else
        bool natural = map.CaveLook == CaveLook.Rock;
        Air(at, natural ? kind : CaveKind.Stone, into);
        if (!natural) return;
        Standing(at, kind, into);
        Drips(at, kind, into);
        if (!Core.Accessibility.ReduceMotion) Bats(at, kind, into);
    }

    // ------------------------------------------------------------------ what stands there

    // Flames on the torches, a glint now and then on a crystal, spores rising from the caps
    private static void Standing(in WildMoment at, CaveKind kind, List<WildQuad> into)
    {
        float vs = MapScene.VerticalScaleOf(at.Map);
        var glow = CaveKinds.GlowOf(kind);
        int x0 = (int)MathF.Floor(at.X) - FieldWildlife.ReachX, z0 = (int)MathF.Floor(at.Z) - FieldWildlife.ReachNorth;
        for (int z = z0; z <= z0 + FieldWildlife.ReachNorth + FieldWildlife.ReachSouth; z++)
            for (int x = x0; x <= x0 + 2 * FieldWildlife.ReachX; x++)
            {
                if (CaveKinds.On(at.Map, kind, x, z) is not { Glows: true } it) continue;
                float foot = at.Ground(x + 0.5f, z + 0.5f), middle = it.X + 0.5f, own = Rand(x, z, 731);
                switch (it.Thing)
                {
                    case CaveKinds.Thing.Torch:
                    {
                        float up = foot + CaveArt.TorchBowl / 32f * vs;
                        int frame = (int)((at.Now * 8.0 + own * 3.0) % 3.0);
                        into.Add(new WildQuad(new Vector3(middle, up - 0.28f * vs, it.Z + 0.01f), WildlifeArt.Halo, Rgb(255, 150, 60, 120 + (int)(30f * MathF.Sin((float)(at.Now % 3600.0) * 9f + own * 6f))), Glows: true));
                        into.Add(new WildQuad(new Vector3(middle, up, it.Z + 0.02f), WildlifeArt.Flame + frame, Rgb(255, 255, 255), Mirrored: own > 0.5f, Glows: true));
                        break;
                    }
                    case CaveKinds.Thing.Cluster or CaveKinds.Thing.Shards:
                    {
                        // A twinkle that wanders over the crystals, one in a few seconds
                        double clock = at.Now / 2.6 + own * 7.0;
                        int n = (int)(Math.Floor(clock) % 100000);
                        float t = (float)(clock - Math.Floor(clock)) * 2.6f;
                        if (t > 0.4f || Rand(n, x * 131 + z, 732) > 0.6f) break;
                        float tall = it.Thing == CaveKinds.Thing.Cluster ? 0.75f : 0.05f;
                        into.Add(new WildQuad(new Vector3(middle + (Rand(n, x * 131 + z, 733) - 0.5f) * 0.5f, foot + (tall * Rand(n, x * 131 + z, 734) - 0.3f) * vs, it.Z + 0.03f),
                            WildlifeArt.Spark, Rgb(255, 255, 255, (int)(230f * MathF.Sin(t / 0.4f * MathF.PI))), Glows: true));
                        break;
                    }
                    default:
                        for (int i = 0; i < 2; i++)
                        {
                            float rise = (float)((at.Now * 0.16 + own + i * 0.5) % 1.0);
                            float sway = 0.18f * MathF.Sin(rise * 9f + own * 6f + i * 2f);
                            into.Add(new WildQuad(new Vector3(middle + sway, foot + 0.3f + rise * 1.5f, it.Z + 0.02f), WildlifeArt.Mote,
                                new Color(glow.R, glow.G, glow.B, (byte)(200f * MathF.Sin(rise * MathF.PI))), Glows: true));
                        }
                        break;
                }
            }
    }

    // ------------------------------------------------------------------ the air

    private static void Air(in WildMoment at, CaveKind kind, List<WildQuad> into)
    {
        const float wide = 30f, deep = 20f;
        bool embers = kind == CaveKind.Fire;
        for (int i = 0; i < 12; i++)
        {
            var (x, z) = FieldWildlife.Anchored(at, Rand(i, 1, 551) * wide + at.Now * 0.09, Rand(i, 2, 551) * deep, wide, deep);
            float t = (float)((Rand(i, 3, 551) * 1.8 + at.Now * (embers ? 0.34 : 0.07)) % 1.8);
            float y = at.Ground(x, z) + (embers ? 0.1f + t * 1.3f : 1.9f - t), pulse = 0.5f + 0.5f * MathF.Sin((float)(at.Now % 3600.0) * (embers ? 3.1f : 0.7f) + i * 2.1f);
            var tint = kind switch
            {
                CaveKind.Fire => Rgb(255, 148, 60, (int)((1f - t / 1.8f) * (120f + 120f * pulse))),
                CaveKind.Ice => Rgb(232, 244, 255, (int)(190f * pulse)),
                CaveKind.Timber or CaveKind.Ruin => Rgb(255, 220, 156, (int)(130f * pulse)),
                CaveKind.Moss => Rgb(196, 236, 160, (int)(130f * pulse)),
                _ => Rgb(214, 204, 196, (int)(110f * pulse))
            };
            into.Add(new WildQuad(new Vector3(x + (embers ? 0.25f * MathF.Sin(t * 4f + i) : 0f), y, z), WildlifeArt.Mote, tint, Glows: embers));
        }
    }

    // ------------------------------------------------------------------ water from the roof

    private static float DripShare(CaveKind kind) => kind switch
    {
        CaveKind.Sea => 0.85f, CaveKind.Moss => 0.7f, CaveKind.Crystal or CaveKind.Stone => 0.45f, CaveKind.Ice => 0.35f, CaveKind.Earth or CaveKind.Hall => 0.2f, _ => 0f
    };

    private static void Drips(in WildMoment at, CaveKind kind, List<WildQuad> into)
    {
        float share = DripShare(kind);
        if (share <= 0f) return;
        foreach (var (sx, sz) in FieldWildlife.Squares(at, DripSquare))
        {
            if (Rand(sx, sz, 741) > share) continue;
            int tx = sx * DripSquare + (int)(Rand(sx, sz, 742) * DripSquare), tz = sz * DripSquare + (int)(Rand(sx, sz, 743) * DripSquare);
            if (!at.Map.InBounds(tx, tz)) continue;
            bool water = at.Map.GetGroundTile(tx, tz) == TileType.Water;
            if (!water && !CaveKinds.IsFloor(at.Map, tx, tz)) continue;
            // Its own beat, three to six seconds
            double every = 3.0 + 3.0 * Rand(sx, sz, 744);
            float t = (float)((at.Now / every + Rand(sx, sz, 745)) % 1.0 * every), x = tx + 0.25f + 0.5f * Rand(sx, sz, 746), z = tz + 0.3f + 0.4f * Rand(sx, sz, 747), floor = at.Ground(x, z);
            if (t < DripFall)
            {
                float fallen = t / DripFall;
                into.Add(new WildQuad(new Vector3(x, floor + DripHeight * (1f - fallen * fallen), z), WildlifeArt.Drop, Rgb(196, 226, 255, 230)));
            }
            else if (t < DripFall + DripRing)
            {
                int frame = Math.Min(2, (int)((t - DripFall) / DripRing * 3f));
                into.Add(new WildQuad(new Vector3(x, floor + 0.03f, z), WildlifeArt.Ring + frame, Rgb(206, 232, 255, frame == 2 ? 80 : 160), Flat: true));
            }
        }
    }

    // ------------------------------------------------------------------ bats

    private static void Bats(in WildMoment at, CaveKind kind, List<WildQuad> into)
    {
        if (kind is CaveKind.Ice or CaveKind.Timber or CaveKind.Ruin) return;
        int cx = (int)MathF.Floor(at.X / BatsWide), cz = (int)MathF.Floor(at.Z / BatsDeep);
        for (int z = cz - 1; z <= cz + 1; z++)
            for (int x = cx - 1; x <= cx + 1; x++)
            {
                double clock = at.Now / BatsEvery + Rand(x, z, 751);
                int n = (int)(Math.Floor(clock) % 100000), key = x * 131 + z;
                if (Rand(n, key, 752) > 0.6f) continue;
                float t = (float)((clock - Math.Floor(clock)) * BatsEvery) - 1f - 10f * Rand(n, key, 753);
                if (t < 0f || t > BatRun / BatPace) continue;
                bool west = Rand(n, key, 754) < 0.5f;
                float way = west ? -1f : 1f, across = z * BatsDeep + Rand(n, key, 755) * BatsDeep, slant = (Rand(n, key, 756) - 0.5f) * 1.6f;
                int bats = 3 + (int)(Rand(n, key, 757) * 4);
                for (int i = 0; i < bats; i++)
                {
                    float own = Rand(n * 7 + i, key, 758), along = t * BatPace - BatRun / 2f - i * 0.8f - own * 0.6f;
                    float bx = x * BatsWide + BatsWide / 2f + way * along, bz = across + slant * t + 0.9f * MathF.Sin(t * 1.9f + i * 1.7f) + (own - 0.5f) * 1.6f;
                    if (MathF.Abs(bx - at.X) > FieldWildlife.ReachX + 3 || bz < at.Z - FieldWildlife.ReachNorth - 4 || bz > at.Z + FieldWildlife.ReachSouth + 4 || !at.Map.InBounds((int)MathF.Floor(bx), (int)MathF.Floor(bz))) continue;
                    float bob = 0.3f * MathF.Sin(t * 6.5f + own * 9f), ground = at.Ground(at.X, at.Z);
                    int wing = (int)((t * 9f + own * 5f) % 2f);
                    into.Add(new WildQuad(new Vector3(bx, ground + BatHeight + bob, bz), WildlifeArt.Bat + wing, Rgb(150, 156, 226), Mirrored: west));
                    into.Add(new WildQuad(new Vector3(bx, at.Ground(bx, bz) + 0.03f, bz), WildlifeArt.Bat + wing, Rgb(12, 12, 30, 74), Flat: true, Mirrored: west));
                }
            }
    }

    // ------------------------------------------------------------------ light from outside

    /// <summary>A way out of a cave into the open: the floor just inside it, and the way the light falls in.</summary>
    internal readonly record struct Mouth(float X, float Z, int InX, int InZ);

    /// <summary>The mouths of a cave: each of its ways that leads to a map in the open, with the open tile inside it.</summary>
    public static List<Mouth> MouthsOf(Map map)
    {
        var found = new List<Mouth>();
        if (!map.IsCave || map.IsVoid) return found;
        foreach (var warp in map.Warps)
        {
            if (warp.Shut || !MapDatabase.MapNames.Contains(warp.TargetMap)) continue;
            var to = MapDatabase.Get(warp.TargetMap);
            if (to.IsCave || to.IsIndoors || to.IsVoid || to.IsUnderwater) continue;
            // In from the south as a rule, then from the north and the sides
            foreach (var (dx, dz) in new[] { (0, -1), (0, 1), (1, 0), (-1, 0) })
            {
                int x = warp.SourceX + dx, z = warp.SourceY + dz;
                if (!map.InBounds(x, z) || map.IsSolid(x, z) || map.GetWarpAt(x, z) != null) continue;
                found.Add(new Mouth(warp.SourceX + 0.5f, warp.SourceY + 0.5f, dx, dz));
                break;
            }
        }
        return found;
    }

    /// <summary>The colour and strength of what falls in from outside at an hour: the sun's as in a wood, and the moon's after dark.</summary>
    public static (Vector3 Colour, float Strength) OutsideLight(float hour)
    {
        var (colour, strength) = WorldRenderer.ShaftLight(hour);
        return strength > 0f ? (colour, strength) : (new Vector3(0.52f, 0.66f, 1f), 0.15f);
    }

    /// <summary>
    /// The shafts of light through a cave's roof: on open floor with nothing but floor round it, one to a stretch of nine tiles
    /// at most and most often in a cave of moss, none in one that is built, burning or shut in ice.
    /// </summary>
    public static void Skylights(Map map, CaveKind kind, float px, float pz, double now, List<WorldRenderer.Shaft> into)
    {
        float share = kind switch { CaveKind.Moss => 0.7f, CaveKind.Sea => 0.45f, CaveKind.Crystal => 0.4f, CaveKind.Stone or CaveKind.Hall => 0.3f, _ => 0f };
        if (share <= 0f || map.CaveLook != CaveLook.Rock) return;
        const int size = SkylightSquare;
        for (int sz = (int)MathF.Floor((pz - 13) / size); sz <= (int)MathF.Floor((pz + 9) / size); sz++)
            for (int sx = (int)MathF.Floor((px - 15) / size); sx <= (int)MathF.Floor((px + 15) / size); sx++)
            {
                if (Rand(sx, sz, 761) > share) continue;
                for (int attempt = 0; attempt < 4; attempt++)
                {
                    int x = sx * size + (int)(Rand(sx, sz, 762 + attempt * 10) * size), z = sz * size + (int)(Rand(sx, sz, 763 + attempt * 10) * size);
                    bool open = true;
                    for (int dz = -1; dz <= 1 && open; dz++)
                        for (int dx = -1; dx <= 1 && open; dx++) open = CaveKinds.IsFloor(map, x + dx, z + dz);
                    if (!open) continue;
                    float beat = 0.8f + 0.2f * MathF.Sin((float)(now % 3600.0) * 0.27f + Rand(sx, sz, 764) * MathF.Tau);
                    into.Add(new WorldRenderer.Shaft(x + 0.5f, z + 0.5f, 1.9f + 1.1f * Rand(sx, sz, 765), beat));
                    break;
                }
            }
    }
}
