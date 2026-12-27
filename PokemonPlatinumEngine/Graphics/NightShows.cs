using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What a town puts on after dark (style guide, "Livelier land", "Shows by night"): fireworks over the places the great towns
/// show off, and paper lanterns let go into the sky in the old ones, with candles set on their water. Each is a pure function of
/// the field's clock and of the place, never <c>Dice</c>, and the picture's alone. GPU-free.
/// </summary>
internal static class NightShows
{
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    // ------------------------------------------------------------------ fireworks

    /// <summary>A town's show comes round once in so many seconds and lasts so many, from eight in the evening until midnight.</summary>
    public const float ShowEvery = 96f, ShowLasts = 38f, FinaleFrom = 31f, From = 20f, Until = 24f;

    /// <summary>A shell climbs for so long and burns for so long after it bursts.</summary>
    public const float Climb = 0.9f, Burns = 2f;

    internal enum BurstKind { Peony, Ring, Willow, Twin }

    /// <summary>A shell: where it bursts (up in units over the ground it is let off from), its age since it was let off, its kind, its two colours and a number of its own.</summary>
    internal readonly record struct Shell(float X, float Up, float Z, float Age, BurstKind Kind, Color A, Color B, int Seed)
    {
        public bool Climbing => Age < Climb;
        /// <summary>How far its burst is from done, 0 to 1.</summary>
        public float Burst => Math.Clamp((Age - Climb) / Burns, 0f, 1f);
        /// <summary>How brightly it lights the land: a flash as it bursts, then dying away.</summary>
        public float Light => Age < Climb ? 0f : MathF.Pow(1f - Burst, 2.2f);
    }

    private static readonly Color[] Fire = { new(255, 64, 64, 255), new(255, 176, 48, 255), new(70, 226, 104, 255), new(64, 156, 255, 255), new(184, 92, 255, 255), new(255, 96, 184, 255), new(255, 244, 206, 255) };

    /// <summary>Whether a town's show may be on at an hour, in a weather.</summary>
    public static bool Tonight(float hour, FieldWeather weather) => hour >= From && hour < Until && weather is (FieldWeather.Clear or FieldWeather.Cloudy) && !Core.Accessibility.ReduceMotion;

    /// <summary>How far a town's lights are down for its show, 0 to 1: they sink as it begins and come up after it.</summary>
    public static float Dimmed(float x, float z, double now)
    {
        double clock = now / ShowEvery + Rand((int)x * 131 + (int)z, 0, 1201);
        float t = (float)((clock - Math.Floor(clock)) * ShowEvery), end = ShowLasts + Climb + Burns;
        float u = Math.Clamp(MathF.Min(t / 1.5f, (end - t) / 2f), 0f, 1f);
        return u * u * (3f - 2f * u);
    }

    /// <summary>The shells in the air over a place at a moment: a couple at a time through the show, many at once at its end, and none until the next.</summary>
    public static void Shells(float x, float z, double now, List<Shell> into)
    {
        int own = (int)x * 131 + (int)z;
        double clock = now / ShowEvery + Rand(own, 0, 1201);
        int show = (int)(Math.Floor(clock) % 100000);
        float t = (float)((clock - Math.Floor(clock)) * ShowEvery);
        if (t > ShowLasts + Climb + Burns) return;
        // One let off every nine tenths of a second, and in the finale one every fifth
        for (int i = 0; ; i++)
        {
            float off = i * 0.9f, end = FinaleFrom;
            if (off >= end) off = end + (i - (int)MathF.Ceiling(end / 0.9f)) * 0.22f;
            if (off > ShowLasts || off > t) break;
            off -= 0.35f * Rand(show + own, i, 1202);
            float age = t - off;
            if (age < 0f || age >= Climb + Burns) continue;
            int seed = (show + own) % 4001 * 31 + i;
            float pick = Rand(seed, 1, 1203);
            var kind = pick < 0.42f ? BurstKind.Peony : pick < 0.62f ? BurstKind.Ring : pick < 0.8f ? BurstKind.Willow : BurstKind.Twin;
            int a = (int)(Rand(seed, 2, 1203) * Fire.Length), b = (a + 1 + (int)(Rand(seed, 3, 1203) * (Fire.Length - 1))) % Fire.Length;
            into.Add(new Shell(x + 12f * (Rand(seed, 4, 1203) - 0.5f), 2.3f + 2.3f * Rand(seed, 5, 1203), z - 0.5f + 4f * Rand(seed, 6, 1203), age, kind, kind == BurstKind.Willow ? Fire[1] : Fire[a], Fire[b], seed));
        }
    }

    /// <summary>One spark of a burst: where its head and its tail are from the burst's middle, in tiles on the picture (x east, y up), its colour, and how brightly it burns.</summary>
    internal readonly record struct Spark(Vector2 Head, Vector2 Tail, Color Colour, float Bright, float Wide);

    /// <summary>The most sparks a burst has.</summary>
    public const int MostSparks = 60;

    /// <summary>The sparks of a shell now: its climb is one, with its tail; its burst a round of them thrown out, slowing and sinking as they die.</summary>
    public static void Sparks(Shell shell, List<Spark> into)
    {
        if (shell.Climbing)
        {
            // (from the ground up, slowing as it goes: the head ends at the burst's middle)
            float u = shell.Age / Climb, high = -shell.Up * (1f - u) * (1f - u), sway = 0.06f * MathF.Sin(shell.Age * 26f + shell.Seed);
            into.Add(new Spark(new Vector2(sway, high), new Vector2(-sway, MathF.Max(-shell.Up, high - 0.75f * (1f - u) - 0.1f)), new Color(255, 226, 160, 255), 0.9f, 0.05f));
            return;
        }
        float t = shell.Age - Climb, left = 1f - shell.Burst;
        int count = shell.Kind switch { BurstKind.Ring => 34, BurstKind.Willow => 36, _ => 56 };
        for (int i = 0; i < count; i++)
        {
            float turn = (i + 0.5f * Rand(shell.Seed, i, 1204)) / count * MathF.Tau, far = shell.Kind switch
            {
                BurstKind.Ring => 2.4f,
                BurstKind.Willow => 0.8f + 1.9f * Rand(shell.Seed, i, 1205),
                BurstKind.Twin => i % 2 == 0 ? 2.8f : 1.4f,
                _ => 0.6f + 2.4f * MathF.Sqrt(Rand(shell.Seed, i, 1205))
            };
            Vector2 At(float when)
            {
                float reach = far * (1f - MathF.Exp(-3.4f * when)), sink = (shell.Kind == BurstKind.Willow ? 0.55f : 0.24f) * when * when;
                return new Vector2(MathF.Cos(turn) * reach, MathF.Sin(turn) * reach * (shell.Kind == BurstKind.Ring ? 0.62f : 0.94f) - sink);
            }
            float trail = shell.Kind == BurstKind.Willow ? 0.4f : 0.2f;
            // (each goes out in its own time, the last of them flickering)
            float bright = Math.Clamp(left * 1.7f - 0.5f * Rand(shell.Seed, i, 1206), 0f, 1f);
            if (left < 0.45f && (int)(t * 15f + i * 1.7f) % 3 == 0) bright *= 0.35f;
            // (dim while they are all in one place, or the heart of it burns out to a blank)
            bright *= Math.Clamp(At(t).Length() / 1.3f, 0.06f, 0.9f);
            if (bright <= 0.02f) continue;
            into.Add(new Spark(At(t), At(MathF.Max(0f, t - trail)), i % 2 == 0 ? shell.A : shell.B, bright, 0.06f));
        }
    }

    // ------------------------------------------------------------------ lanterns

    /// <summary>The old towns let their lanterns go once in so many seconds, for so long; each is in the air for so long and rises so high.</summary>
    public const float LanternsEvery = 62f, LanternsFor = 36f, LanternLives = 17f, LanternRise = 7.5f;

    /// <summary>One in each square of land this many tiles across, at most.</summary>
    public const int LanternSquare = 4;

    /// <summary>Whether lanterns are let go in an area: a town lit by paper lanterns.</summary>
    public static bool LetsLanternsGo(MapArea? area) => area is { IsTown: true } && StreetLights.HasLanterns(area.Key);

    public static void Lanterns(in WildMoment at, List<TravelQuad> into, List<WildQuad> wild)
    {
        if (Core.Accessibility.ReduceMotion || !FieldWildlife.IsNight(at.Hour) || at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy)) return;
        Candles(at, into, wild);
        double clock = at.Now / LanternsEvery;
        int n = (int)(Math.Floor(clock) % 100000);
        float t = (float)((clock - Math.Floor(clock)) * LanternsEvery);
        int x0 = (int)MathF.Floor((at.X - FieldWildlife.ReachX - 5) / LanternSquare), x1 = (int)MathF.Floor((at.X + FieldWildlife.ReachX) / LanternSquare);
        int z0 = (int)MathF.Floor((at.Z - FieldWildlife.ReachNorth) / LanternSquare), z1 = (int)MathF.Floor((at.Z + FieldWildlife.ReachSouth + 6) / LanternSquare);
        for (int sz = z0; sz <= z1; sz++)
            for (int sx = x0; sx <= x1; sx++)
            {
                int key = sx * 131 + sz, tx = sx * LanternSquare + (int)(Rand(n, key, 1211) * LanternSquare), tz = sz * LanternSquare + (int)(Rand(n, key, 1212) * LanternSquare);
                if (!at.Map.InBounds(tx, tz)) continue;
                if (Rand(n, key, 1215) > 0.72f || at.Map.GetGroundTile(tx, tz) == TileType.Water || at.Map.IsSolid(tx, tz) || !LetsLanternsGo(at.Map.AreaAt(tx, tz))) continue;
                float age = t - LanternsFor * Rand(n, key, 1216);
                if (age < 0f || age > LanternLives) continue;
                // Up slowly at first, then with the wind, swaying; it dwindles as it goes and is gone among the stars
                float u = age / LanternLives, up = LanternRise * (0.35f * u + 0.65f * u * u) + 0.3f, x = tx + 0.5f + 3.4f * u * u + 0.28f * MathF.Sin(age * 0.9f + key), z = tz + 0.5f;
                float shown = MathF.Min(1f, MathF.Min(age / 0.8f, (LanternLives - age) / 4f)), size = 1f - 0.4f * u, flicker = 0.86f + 0.14f * MathF.Sin(age * 11f + key);
                var foot = new Vector3(x, at.Ground(tx + 0.5f, z) + up, z);
                into.Add(new TravelQuad(SkyArt.Lantern, foot, new Color(255, 255, 255, (int)(255f * shown)), Glows: true, Size: size));
                wild.Add(new WildQuad(foot with { Y = foot.Y + 0.2f, Z = z + 0.02f }, WildlifeArt.Halo, new Color(255, 186, 96, (int)(190f * shown * flicker)), Glows: true, Size: 1.9f * size));
            }
    }

    // On an old town's still water a candle in its paper, all night, drifting about its own spot
    private static void Candles(in WildMoment at, List<TravelQuad> into, List<WildQuad> wild)
    {
        const int square = 4;
        foreach (var (sx, sz) in FieldWildlife.Squares(at, square))
        {
            int x = sx * square + (int)(Rand(sx, sz, 1213) * square), z = sz * square + (int)(Rand(sx, sz, 1214) * square);
            if (Rand(sx, sz, 1217) > 0.7f || !at.Map.InBounds(x, z) || at.Map.GetGroundTile(x, z) != TileType.Water || at.Map.DeckAt(x, z) != null || !LetsLanternsGo(at.Map.AreaAt(x, z))) continue;
            float drift = (float)(at.Now % 3600.0) * 0.13f + sx * 3 + sz, cx = x + 0.5f + 0.35f * MathF.Sin(drift), cz = z + 0.5f + 0.25f * MathF.Cos(drift * 1.3f), water = at.Ground(cx, cz);
            into.Add(new TravelQuad(SkyArt.Candle, new Vector3(cx, water + 0.03f, cz + 0.02f), new Color(255, 190, 110, 90), Flat: true, Mirrored: true, Glows: true));
            into.Add(new TravelQuad(SkyArt.Candle, new Vector3(cx, water - 0.02f + 0.02f * MathF.Sin(drift * 9f), cz), Color.White, Glows: true));
            wild.Add(new WildQuad(new Vector3(cx, water + 0.1f, cz + 0.03f), WildlifeArt.Halo, new Color(255, 196, 110, 170), Glows: true, Size: 1.6f));
        }
    }
}
