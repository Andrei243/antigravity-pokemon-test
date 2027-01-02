using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>One piece of the field's wildlife to draw: a cell of <see cref="WildlifeArt"/>'s atlas a tile square, standing up or lying on the ground.</summary>
internal readonly record struct WildQuad(Vector3 At, int Cell, Color Tint, bool Flat = false, bool Mirrored = false, bool Glows = false, float Size = 1f);

/// <summary>What the wildlife is asked about: the map, the player's place on it, the hour, the weather, the season and the field's clock.</summary>
internal readonly record struct WildMoment(Map Map, float X, float Z, float Hour, FieldWeather Weather, double Now, Core.Season? Season, Func<float, float, float> Ground);

/// <summary>
/// What lives in the open field of the grid (style guide, "Livelier land", "What lives there"): butterflies, dragonflies,
/// fireflies, petals, leaves, embers, pollen, glints on snow, dust in a cave, a flock crossing overhead with its shadow, and
/// fish rising. Each is a pure function of the field's clock and of the square of land it belongs to (a hash of the place,
/// never <c>Dice</c>): nothing here is in the rules, the save or the state's hash, and it keeps no state. GPU-free.
/// </summary>
internal static class FieldWildlife
{
    public const float DayFrom = 7f, DayUntil = 18f, NightFrom = 20f, NightUntil = 4f;

    /// <summary>How far round the player anything is looked for, in tiles: a little past the picture's edges.</summary>
    public const int ReachX = 13, ReachNorth = 10, ReachSouth = 7;

    /// <summary>A flock crosses a stretch of land this wide and deep, about once in <see cref="FlockEvery"/> seconds, so many tiles a second and so many up.</summary>
    public const int FlockWide = 48, FlockDeep = 24;
    public const float FlockEvery = 28f, FlockPace = 6.5f, FlockHeight = 5f, FlockRun = 52f;

    /// <summary>A fish rises on a stretch of open water this many tiles square, about once in so many seconds.</summary>
    public const int FishSquare = 9;
    public const float FishEvery = 9f, LeapSeconds = 0.9f, LeapLength = 1.25f, LeapHeight = 1.1f;

    private static Color Rgb(int r, int g, int b, int a = 255) => new(r, g, b, a);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static readonly Color[] ButterflyTints = { Rgb(252, 248, 236), Rgb(252, 216, 92), Rgb(244, 150, 74), Rgb(150, 190, 252) };
    private static readonly Color[] DragonflyTints = { Rgb(92, 190, 224), Rgb(226, 104, 84), Rgb(120, 206, 130) };

    public static bool IsDay(float hour) => hour >= DayFrom && hour < DayUntil;
    public static bool IsNight(float hour) => hour >= NightFrom || hour < NightUntil;

    /// <summary>Whether an area is a wood: its battles are a forest's, or its key says so.</summary>
    public static bool IsForest(MapArea? area) => area != null && (area.BattleBackground == "Forest"
        || area.Key.Contains("forest", StringComparison.OrdinalIgnoreCase) || area.Key.Contains("woods", StringComparison.OrdinalIgnoreCase));

    private static bool IsGreen(TileType t) => t is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass;

    /// <summary>Everything about at a moment. Nothing indoors, in the void or on the sea floor.</summary>
    public static void Quads(in WildMoment at, List<WildQuad> into)
    {
        var map = at.Map;
        if (map.IsIndoors || map.IsVoid || map.IsUnderwater) return;
        if (map.IsCave) { CaveLife.Quads(at, into); return; }
        bool fair = at.Weather is FieldWeather.Clear or FieldWeather.Cloudy, day = IsDay(at.Hour), night = IsNight(at.Hour), winter = at.Season == Core.Season.Winter;
        var here = map.AreaAt((int)MathF.Floor(at.X), (int)MathF.Floor(at.Z));
        bool snowy = winter || here?.Snowbound == true;
        if (fair && day && !snowy) { Butterflies(at, into); Dragonflies(at, into); Pollen(at, into); }
        if (fair && night && !snowy) Fireflies(at, into);
        if (night) Watchers(at, into);
        if (snowy && day) Glints(at, into);
        if (at.Weather is FieldWeather.Clear or FieldWeather.Cloudy or FieldWeather.Ash) Drifting(at, here, into);
        if (fair && day) Flocks(at, into);
        Fish(at, into);
        if (fair && at.Hour is >= 4f and < 8.5f) Mist(at, into);
        if (!Core.Accessibility.ReduceMotion) TheDeep(at, into);
    }

    // ------------------------------------------------------------------ by day

    // The squares of land round the player, each with a hash of its own to choose by
    internal static IEnumerable<(int X, int Z)> Squares(WildMoment at, int size)
    {
        int x0 = (int)MathF.Floor((at.X - ReachX) / size), x1 = (int)MathF.Floor((at.X + ReachX) / size);
        int z0 = (int)MathF.Floor((at.Z - ReachNorth) / size), z1 = (int)MathF.Floor((at.Z + ReachSouth) / size);
        for (int z = z0; z <= z1; z++)
            for (int x = x0; x <= x1; x++)
                yield return (x, z);
    }

    private static void Butterflies(in WildMoment at, List<WildQuad> into)
    {
        foreach (var (sx, sz) in Squares(at, 3))
        {
            int tx = sx * 3 + (int)(Rand(sx, sz, 501) * 3), tz = sz * 3 + (int)(Rand(sx, sz, 502) * 3);
            if (!at.Map.InBounds(tx, tz)) continue;
            var ground = at.Map.GetGroundTile(tx, tz);
            if (!IsGreen(ground) || Rand(sx, sz, 503) > (ground == TileType.FlowerGrass ? 0.45f : 0.13f)) continue;
            float phase = Rand(sx, sz, 504) * MathF.Tau, t = (float)(at.Now % 3600.0);
            // A wandering loop round its spot, bobbing, its wings beating nine times a second and held open now and then
            float x = tx + 0.5f + 1.2f * MathF.Sin(t * 0.45f + phase) + 0.4f * MathF.Sin(t * 1.3f + phase * 2f);
            float z = tz + 0.5f + 0.9f * MathF.Cos(t * 0.37f + phase);
            float y = at.Ground(x, z) + 0.45f + 0.18f * MathF.Sin(t * 2.1f + phase);
            int beat = MathF.Sin(t * 0.8f + phase * 3f) > 0.75f ? 0 : (int)((t * 9f + phase * 3f) % 4f) switch { 0 => 0, 2 => 2, _ => 1 };
            into.Add(new WildQuad(new Vector3(x, y, z), WildlifeArt.Butterfly + beat, ButterflyTints[(int)(Rand(sx, sz, 505) * ButterflyTints.Length)], Mirrored: MathF.Cos(t * 0.45f + phase) < 0f));
        }
    }

    private static void Dragonflies(in WildMoment at, List<WildQuad> into)
    {
        foreach (var (sx, sz) in Squares(at, 5))
        {
            if (Rand(sx, sz, 511) > 0.5f) continue;
            int tx = sx * 5 + (int)(Rand(sx, sz, 512) * 5), tz = sz * 5 + (int)(Rand(sx, sz, 513) * 5);
            if (!at.Map.InBounds(tx, tz) || !IsWetland(at.Map, tx, tz)) continue;
            // It hangs still, then darts to another spot of its own in a quarter of a second
            const double hang = 2.2;
            double clock = at.Now + Rand(sx, sz, 514) * hang;
            int leg = (int)(Math.Floor(clock / hang) % 100000);
            float u = MathF.Min(1f, (float)(clock / hang - Math.Floor(clock / hang)) * (float)hang / 0.25f);
            u = u * u * (3f - 2f * u);
            (float X, float Z) Spot(int n) => (tx + 0.5f + (Rand(n, sx * 31 + sz, 515) - 0.5f) * 2.4f, tz + 0.5f + (Rand(n, sx * 31 + sz, 516) - 0.5f) * 1.8f);
            var (ax, az) = Spot(leg);
            var (bx, bz) = Spot(leg + 1);
            float x = ax + (bx - ax) * u, z = az + (bz - az) * u;
            into.Add(new WildQuad(new Vector3(x, at.Ground(x, z) + 0.4f, z), WildlifeArt.Dragonfly + (int)(at.Now * 24.0 % 2.0),
                DragonflyTints[(int)(Rand(sx, sz, 517) * DragonflyTints.Length)], Mirrored: bx < ax));
        }
    }

    // Marsh, or fresh water beside something green
    private static bool IsWetland(Map map, int x, int z)
    {
        var t = map.GetGroundTile(x, z);
        if (t == TileType.Marsh) return true;
        if (t != TileType.Water) return false;
        bool green = false;
        for (int dz = -2; dz <= 2; dz++)
            for (int dx = -2; dx <= 2; dx++)
            {
                if (!map.InBounds(x + dx, z + dz)) continue;
                var near = map.GetGroundTile(x + dx, z + dz);
                if (near == TileType.Sand) return false;
                green |= IsGreen(near) || near == TileType.Marsh;
            }
        return green;
    }

    /// <summary>
    /// A piece that hangs or drifts in a box of air anchored to the land: the same piece stands where it is as the player
    /// walks through it, and one that leaves the box on one side has come in on the other.
    /// </summary>
    internal static (float X, float Z) Anchored(in WildMoment at, double x, double z, float wide, float deep)
    {
        x += Math.Round((at.X - x) / wide) * wide;
        double middle = at.Z - 1.5;
        z += Math.Round((middle - z) / deep) * deep;
        return ((float)x, (float)z);
    }

    private const float BoxWide = 27f, BoxDeep = 18f;

    private static void Pollen(in WildMoment at, List<WildQuad> into)
    {
        for (int i = 0; i < 16; i++)
        {
            var (x, z) = Anchored(at, Rand(i, 1, 521) * BoxWide + at.Now * (0.18 + 0.12 * Rand(i, 2, 521)), Rand(i, 3, 521) * BoxDeep + 0.5 * Math.Sin(at.Now * 0.3 + i), BoxWide, BoxDeep);
            int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
            if (!at.Map.InBounds(tx, tz) || !IsGreen(at.Map.GetGroundTile(tx, tz))) continue;
            float pulse = 0.5f + 0.5f * MathF.Sin((float)(at.Now % 3600.0) * (0.9f + 0.5f * Rand(i, 4, 521)) + i * 1.7f);
            float y = at.Ground(x, z) + 0.5f + 1.3f * Rand(i, 5, 521) + 0.15f * MathF.Sin((float)(at.Now % 3600.0) * 0.6f + i);
            into.Add(new WildQuad(new Vector3(x, y, z), WildlifeArt.Mote, Rgb(255, 246, 196, (int)(190f * pulse * pulse))));
        }
    }

    // ------------------------------------------------------------------ after dark, snow, caves

    private static void Fireflies(in WildMoment at, List<WildQuad> into)
    {
        foreach (var (sx, sz) in Squares(at, 4))
            for (int i = 0; i < 2; i++)
            {
                if (Rand(sx, sz, 531 + i) > 0.7f) continue;
                int tx = sx * 4 + (int)(Rand(sx, sz, 533 + i) * 4), tz = sz * 4 + (int)(Rand(sx, sz, 535 + i) * 4);
                if (!at.Map.InBounds(tx, tz) || !(IsGreen(at.Map.GetGroundTile(tx, tz)) || at.Map.GetGroundTile(tx, tz) == TileType.Marsh)) continue;
                float phase = Rand(sx, sz, 537 + i) * MathF.Tau, t = (float)(at.Now % 3600.0);
                float x = tx + 0.5f + 0.9f * MathF.Sin(t * 0.21f + phase), z = tz + 0.5f + 0.9f * MathF.Cos(t * 0.17f + phase * 1.7f);
                float y = at.Ground(x, z) + 0.2f + 0.35f * MathF.Sin(t * 0.5f + phase);
                // It lights and goes dark in its own time, dark a third of it
                float pulse = Math.Clamp(0.35f + 0.85f * MathF.Sin(t * 1.4f + phase * 2f), 0f, 1f);
                if (pulse <= 0f) continue;
                into.Add(new WildQuad(new Vector3(x, y, z), WildlifeArt.Halo, Rgb(196, 240, 110, (int)(170f * pulse)), Glows: true));
                into.Add(new WildQuad(new Vector3(x, y - 0.03f, z + 0.01f), WildlifeArt.Mote, Rgb(244, 255, 190, (int)(250f * pulse)), Glows: true));
            }
    }

    /// <summary>How long a pair of eyes looks out of a wood before others do elsewhere, in seconds, and how near whoever comes may be before they are gone, in tiles.</summary>
    internal const float WatchSeconds = 11f, WatchersFlee = 2.6f;

    // Somebody looks out from under the trees after dark: two points that blink, glance aside, and are gone when one comes near
    private static void Watchers(in WildMoment at, List<WildQuad> into)
    {
        int x0 = (int)MathF.Floor(at.X), z0 = (int)MathF.Floor(at.Z);
        for (int z = z0 - ReachNorth; z <= z0 + ReachSouth; z++)
            for (int x = x0 - ReachX; x <= x0 + ReachX; x++)
            {
                if (!IsTree(at.Map, x, z) || IsTree(at.Map, x, z + 1) || !IsTree(at.Map, x, z - 1) || !at.Map.InBounds(x, z + 1)) continue;
                double own = at.Now + Rand(x, z, 1541) * WatchSeconds;
                int turn = (int)(Math.Floor(own / WatchSeconds) % 100000);
                if (Rand(x + turn * 37, z + turn * 11, 1542) > 0.1f) continue;
                float t = (float)(own % WatchSeconds);
                float seen = Math.Clamp(MathF.Min(t - 1f, WatchSeconds - 1f - t) / 0.4f, 0f, 1f) * Math.Clamp((MathF.Max(MathF.Abs(at.X - x - 0.5f), MathF.Abs(at.Z - z - 1f)) - WatchersFlee) / 0.6f, 0f, 1f);
                float blink = (t + Rand(x, z, 1543) * 3f) % 2.9f;
                if (seen <= 0f || blink < 0.14f || blink is > 0.3f and < 0.4f && turn % 2 == 0) continue;
                float aside = (int)((t + Rand(x, z, 1544) * 5f) / 1.7f) % 3 - 1;
                float cx = x + 0.3f + 0.4f * Rand(x, z, 1545) + aside / 32f, cz = z + 1.01f, y = at.Ground(cx, z + 1.02f) + 0.56f + 0.2f * Rand(x, z, 1546);
                float kind = Rand(x + turn, z, 1547);
                var tint = kind < 0.5f ? Rgb(255, 210, 96) : kind < 0.85f ? Rgb(196, 255, 150) : Rgb(255, 150, 120);
                into.Add(new WildQuad(new Vector3(cx, y, cz), WildlifeArt.Halo, tint with { A = (byte)(46f * seen) }, Glows: true));
                for (int eye = -1; eye <= 1; eye += 2)
                    into.Add(new WildQuad(new Vector3(cx + eye * 3f / 32f, y, cz + 0.01f), WildlifeArt.Mote, tint with { A = (byte)(255f * seen) }, Glows: true));
            }
    }

    private static bool IsTree(Map map, int x, int z) => map.InBounds(x, z) && map.GetGroundTile(x, z) is TileType.Tree or TileType.TreeTrunk;

    private static void Glints(in WildMoment at, List<WildQuad> into)
    {
        int x0 = (int)MathF.Floor(at.X), z0 = (int)MathF.Floor(at.Z);
        for (int z = z0 - ReachNorth; z <= z0 + ReachSouth; z++)
            for (int x = x0 - ReachX; x <= x0 + ReachX; x++)
            {
                if (Rand(x, z, 541) > 0.12f || !at.Map.InBounds(x, z)) continue;
                var t = at.Map.GetGroundTile(x, z);
                if (t != TileType.Snow && !(at.Season == Core.Season.Winter && t == TileType.Grass)) continue;
                // Each catches the sun for a third of a second every four or five
                double beat = (at.Now + Rand(x, z, 542) * 9.0) % (3.6 + Rand(x, z, 543) * 2.0);
                if (beat > 0.36) continue;
                float px = x + Rand(x, z, 544), pz = z + Rand(x, z, 545);
                into.Add(new WildQuad(new Vector3(px, at.Ground(px, pz) - 0.3f, pz), beat is > 0.1 and < 0.26 ? WildlifeArt.Spark : WildlifeArt.Mote, Rgb(255, 255, 255, 230)));
            }
    }

    // ------------------------------------------------------------------ what drifts through a place's air

    private enum Drift { None, Petal, Maple, Ginkgo, Leaf, Ember }

    private static Drift DriftOf(MapArea? area, Core.Season? season)
    {
        if (area == null) return Drift.None;
        if (area.Climate == AreaClimate.Volcanic) return Drift.Ember;
        if (season == Core.Season.Autumn) return Drift.Maple;
        if (season == Core.Season.Winter || area.Snowbound) return Drift.None;
        var grove = season == null ? Groves.Of(area.Key) : Grove.None;
        return grove switch { Grove.Blossom => Drift.Petal, Grove.Maple => Drift.Maple, Grove.Ginkgo => Drift.Ginkgo, _ => IsForest(area) ? Drift.Leaf : Drift.None };
    }

    private static void Drifting(in WildMoment at, MapArea? here, List<WildQuad> into)
    {
        var kind = DriftOf(here, at.Season);
        if (kind == Drift.None) return;
        int count = kind switch { Drift.Petal => 34, Drift.Leaf => 9, Drift.Ember => 26, _ => 24 };
        const float tall = 5f, lies = 1.2f;
        for (int i = 0; i < count; i++)
        {
            float own = Rand(i, 6, 561);
            var (x, z) = Anchored(at, Rand(i, 1, 561) * BoxWide + at.Now * (0.9 + 0.7 * own), Rand(i, 2, 561) * BoxDeep + at.Now * 0.3, BoxWide, BoxDeep);
            float fall = 0.55f + 0.35f * Rand(i, 3, 561), t = (float)(at.Now % 3600.0);
            float down = (float)((Rand(i, 4, 561) * (tall + lies) + at.Now * fall) % (tall + lies));
            int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
            if (!at.Map.InBounds(tx, tz) || DriftOf(at.Map.AreaAt(tx, tz), at.Season) != kind) continue;
            float ground = at.Ground(x, z);
            if (kind == Drift.Ember)
            {
                // Embers rise and go out
                float up = down / (tall + lies);
                into.Add(new WildQuad(new Vector3(x + 0.3f * MathF.Sin(t * 1.7f + i), ground + up * 3.4f, z), WildlifeArt.Mote, Rgb(255, (int)(190 - 110 * up), 70, (int)(235f * (1f - up))), Glows: true));
                continue;
            }
            float height = MathF.Max(0f, tall - down), sway = height > 0f ? 0.35f * MathF.Sin(t * 1.9f + i * 1.3f) : 0f;
            // (what has come to rest lies a moment, then is gone in two steps)
            int alpha = height > 0f ? 255 : down - tall < lies * 0.6f ? 220 : 110;
            bool turned = height > 0f && (int)(t * 3f + i) % 2 == 0;
            Color tint = kind switch
            {
                Drift.Petal => own < 0.5f ? Rgb(255, 196, 216, alpha) : Rgb(255, 226, 236, alpha),
                Drift.Maple => own < 0.5f ? Rgb(232, 92, 52, alpha) : Rgb(246, 156, 66, alpha),
                Drift.Ginkgo => Rgb(250, 212, 88, alpha),
                _ => Rgb(150, 206, 104, alpha)
            };
            int cell = kind == Drift.Petal ? WildlifeArt.Petal + (turned ? 1 : 0) : WildlifeArt.Leaf + (turned ? 1 : 0);
            into.Add(new WildQuad(new Vector3(x + sway, ground + height, z), cell, tint));
        }
    }

    // ------------------------------------------------------------------ a flock overhead

    private static void Flocks(in WildMoment at, List<WildQuad> into)
    {
        if (Core.Accessibility.ReduceMotion) return;
        int cx = (int)MathF.Floor(at.X / FlockWide), cz = (int)MathF.Floor(at.Z / FlockDeep);
        for (int z = cz - 1; z <= cz + 1; z++)
            for (int x = cx - 1; x <= cx + 1; x++)
            {
                double clock = at.Now / FlockEvery + Rand(x, z, 571);
                int n = (int)(Math.Floor(clock) % 100000);
                if (Rand(n, x * 131 + z, 572) > 0.6f) continue;
                float t = (float)((clock - Math.Floor(clock)) * FlockEvery) - 2f - 16f * Rand(n, x * 131 + z, 573);
                if (t < 0f || t > FlockRun / FlockPace) continue;
                bool west = Rand(n, x * 131 + z, 574) < 0.5f;
                float way = west ? -1f : 1f, lead = x * FlockWide + FlockWide / 2f + way * (t * FlockPace - FlockRun / 2f);
                float across = z * FlockDeep + Rand(n, x * 131 + z, 575) * FlockDeep - 0.6f * t;
                bool sea = at.Map.InBounds((int)at.X, (int)at.Z) && NearSea(at.Map, (int)at.X, (int)at.Z);
                Color tint = sea ? Rgb(246, 248, 252) : Rand(n, x * 131 + z, 576) < 0.5f ? Rgb(214, 190, 168) : Rgb(178, 188, 214);
                int birds = 5 + (int)(Rand(n, x * 131 + z, 577) * 3);
                float up = at.Ground(at.X, at.Z) + FlockHeight;
                for (int i = 0; i < birds; i++)
                {
                    int rank = (i + 1) / 2, side = i % 2 == 0 ? 1 : -1;
                    float bx = lead - way * (rank * 1.05f + 0.3f * Rand(n, i, 578)), bz = across + side * rank * 0.85f + 0.25f * Rand(n, i, 579);
                    if (MathF.Abs(bx - at.X) > ReachX + 6 || bz < at.Z - ReachNorth - 8 || bz > at.Z + ReachSouth + 8) continue;
                    float phase = Rand(n, i, 580), bob = 0.12f * MathF.Sin(t * 2.4f + phase * 6f);
                    // They beat their wings for a while and glide for a while
                    int wing = (t + phase * 1.4f) % 1.4f < 0.85f ? (int)((t * 11f + phase * 4f) % 4f) : 0;
                    into.Add(new WildQuad(new Vector3(bx, up + bob, bz), WildlifeArt.Bird + wing, tint, Mirrored: west));
                    // Its shadow runs over the ground, thrown up and to the right as every shadow is
                    float shx = bx + FlockHeight * 0.75f, shz = bz - FlockHeight * 0.52f;
                    into.Add(new WildQuad(new Vector3(shx, at.Ground(shx, shz) + 0.03f, shz), WildlifeArt.Bird + wing, Rgb(26, 34, 70, 84), Flat: true, Mirrored: west));
                }
            }
    }

    private static bool NearSea(Map map, int x, int z)
    {
        for (int dz = -8; dz <= 8; dz += 4)
            for (int dx = -8; dx <= 8; dx += 4)
                if (map.InBounds(x + dx, z + dz) && map.GetGroundTile(x + dx, z + dz) == TileType.Sand) return true;
        return false;
    }

    // ------------------------------------------------------------------ fish

    /// <summary>A fish's rise on a stretch of water: where, how long ago, which way it leaps, and whether it leaps at all.</summary>
    internal readonly record struct Rise(float X, float Z, float Age, bool Leaps, bool West, int Pick);

    /// <summary>The fish rising round the player now: on open water with none but water within two tiles.</summary>
    public static IEnumerable<Rise> Rises(WildMoment at)
    {
        foreach (var (sx, sz) in Squares(at, FishSquare))
        {
            double clock = at.Now / FishEvery + Rand(sx, sz, 591);
            int n = (int)(Math.Floor(clock) % 100000), key = sx * 131 + sz;
            if (Rand(n, key, 592) > 0.75f) continue;
            int tx = sx * FishSquare + (int)(Rand(n, key, 593) * FishSquare), tz = sz * FishSquare + (int)(Rand(n, key, 594) * FishSquare);
            bool open = true;
            for (int dz = -2; dz <= 2 && open; dz++)
                for (int dx = -2; dx <= 2 && open; dx++)
                    open = at.Map.InBounds(tx + dx, tz + dz) && at.Map.GetGroundTile(tx + dx, tz + dz) == TileType.Water;
            if (!open || MathF.Abs(tx - at.X) < 2.5f && MathF.Abs(tz - at.Z) < 2.5f) continue;
            float age = (float)((clock - Math.Floor(clock)) * FishEvery);
            if (age < 2.6f) yield return new Rise(tx + 0.5f, tz + 0.5f, age, Rand(n, key, 595) < 0.25f, Rand(n, key, 596) < 0.5f, n);
        }
    }

    /// <summary>Two or three moths round each street lamp in sight, after dark in fair weather.</summary>
    public static void Moths(in WildMoment at, IReadOnlyList<(float X, float Z)> lamps, List<WildQuad> into)
    {
        if (at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy) || at.Season == Core.Season.Winter) return;
        float vs = MapScene.VerticalScaleOf(at.Map);
        foreach (var (x, z) in lamps)
        {
            if (MathF.Abs(x - at.X) > ReachX || z < at.Z - ReachNorth || z > at.Z + ReachSouth + 2) continue;
            int own = (int)x * 131 + (int)z;
            float lantern = at.Ground(x, z) + (OutdoorProps.LampHeight - 12) / 32f * vs;
            for (int i = 0; i < 2 + own % 2; i++)
            {
                double turn = at.Now * (2.1 + 0.9 * Rand(own, i, 901)) * (i % 2 == 0 ? 1 : -1) + Rand(own, i, 902) * Math.Tau;
                float round = 0.26f + 0.12f * MathF.Sin((float)(at.Now % 3600.0) * 1.7f + i * 2f);
                float mx = x + round * (float)Math.Cos(turn), my = lantern + 0.22f * vs * (float)Math.Sin(turn * 0.73 + i);
                into.Add(new WildQuad(new Vector3(mx, my - 5f / 32f * vs, z + 0.05f), WildlifeArt.Moth + (int)((at.Now * 11.0 + i) % 2.0), Rgb(255, 244, 214, 230), Glows: true));
            }
        }
    }

    // Mist lying on the water at dawn: soft shapes three tiles across and more, drifting east, thinning as the sun climbs
    private static void Mist(in WildMoment at, List<WildQuad> into)
    {
        float show = MathF.Min(1f, MathF.Min(at.Hour - 4f, 8.5f - at.Hour) / 1f);
        const int square = 4;
        foreach (var (sx, sz) in Squares(at, square))
        {
            if (Rand(sx, sz, 905) > 0.62f) continue;
            double drift = (at.Now * 0.05 + Rand(sx, sz, 906)) % 1.0;
            float x = sx * square + (float)drift * square * 1.6f, z = sz * square + Rand(sx, sz, 907) * square;
            int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
            if (!at.Map.InBounds(tx, tz) || at.Map.GetGroundTile(tx, tz) != TileType.Water || at.Map.DeckAt(tx, tz) != null) continue;
            float breath = MathF.Sin((float)drift * MathF.PI);
            into.Add(new WildQuad(new Vector3(x, at.Ground(x, z) + 0.09f, z), WildlifeArt.Mist, Rgb(244, 248, 255, (int)(84f * show * breath)), Flat: true, Size: 3.2f + 1.6f * Rand(sx, sz, 908)));
        }
    }

    /// <summary>A stretch of open sea this wide and deep has something large passing under it about once in so many seconds.</summary>
    public const int DeepWide = 22, DeepDeep = 14;
    public const float DeepEvery = 21f, DeepPace = 1.7f, DeepRun = 24f;

    // Something large under the open sea: its shadow, two tiles long and more, gliding by; and now and then a fin that cuts the surface
    private static void TheDeep(in WildMoment at, List<WildQuad> into)
    {
        var map = at.Map;
        bool Open(float x, float z, int round)
        {
            int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
            for (int dz = -round; dz <= round; dz++)
                for (int dx = -round; dx <= round; dx++)
                    if (!map.InBounds(tx + dx, tz + dz) || map.GetGroundTile(tx + dx, tz + dz) != TileType.Water || map.DeckAt(tx + dx, tz + dz) != null) return false;
            return true;
        }
        int cx = (int)MathF.Floor(at.X / DeepWide), cz = (int)MathF.Floor(at.Z / DeepDeep);
        for (int z = cz - 1; z <= cz + 1; z++)
            for (int x = cx - 1; x <= cx + 1; x++)
            {
                double clock = at.Now / DeepEvery + Rand(x, z, 891);
                int n = (int)(Math.Floor(clock) % 100000), key = x * 131 + z;
                float t = (float)((clock - Math.Floor(clock)) * DeepEvery);
                if (Rand(n, key, 892) > 0.75f || t > DeepRun / DeepPace) continue;
                bool west = Rand(n, key, 893) < 0.5f, fin = Rand(n, key, 894) < 0.35f;
                float way = west ? -1f : 1f, px = x * DeepWide + DeepWide / 2f + way * (t * DeepPace * (fin ? 1.5f : 1f) - DeepRun / 2f);
                float pz = z * DeepDeep + Rand(n, key, 895) * DeepDeep + 0.7f * MathF.Sin(t * 0.7f);
                if (MathF.Abs(px - at.X) > ReachX + 3 || pz < at.Z - ReachNorth - 4 || pz > at.Z + ReachSouth + 4) continue;
                // It comes up out of the dark and goes down into it where the water opens and closes
                float shown = Open(px, pz, 2) ? 1f : Open(px, pz, 1) ? 0.45f : 0f;
                shown *= MathF.Min(1f, MathF.Min(t, DeepRun / DeepPace - t) / 1.2f);
                if (shown <= 0.05f) continue;
                float water = at.Ground(px, pz);
                if (!fin)
                    into.Add(new WildQuad(new Vector3(px, water + 0.025f, pz), WildlifeArt.Deep, Rgb(10, 34, 96, (int)(120f * shown)), Flat: true, Mirrored: west, Size: 2.2f + 0.8f * Rand(n, key, 896)));
                else if (shown > 0.9f)
                {
                    float bob = 0.05f * MathF.Sin(t * 3f);
                    into.Add(new WildQuad(new Vector3(px, water - 0.06f + bob, pz), WildlifeArt.Fin, Rgb(255, 255, 255), Mirrored: west));
                    int frame = (int)(t * 5f) % 3;
                    into.Add(new WildQuad(new Vector3(px - way * 0.45f, water + 0.03f, pz + 0.05f), WildlifeArt.Ring + frame, Rgb(224, 242, 255, 150 - frame * 40), Flat: true));
                }
            }
    }

    private static void Fish(WildMoment at, List<WildQuad> into)
    {
        foreach (var rise in Rises(at))
        {
            float way = rise.West ? -1f : 1f;
            void Rings(float x, float age)
            {
                if (age is < 0f or > 1.5f) return;
                int frame = Math.Min(2, (int)(age / 0.5f));
                into.Add(new WildQuad(new Vector3(x, at.Ground(x, rise.Z) + 0.03f, rise.Z), WildlifeArt.Ring + frame, Rgb(214, 238, 255, frame == 2 ? 130 : 220), Flat: true));
            }
            void Splash(float x, float age)
            {
                if (age is < 0f or > 0.32f) return;
                into.Add(new WildQuad(new Vector3(x, at.Ground(x, rise.Z), rise.Z + 0.05f), WildlifeArt.Splash + (age < 0.16f ? 0 : 1), Rgb(236, 246, 255)));
            }
            if (!rise.Leaps) { Rings(rise.X, rise.Age); Rings(rise.X, rise.Age - 0.6f); continue; }
            float land = rise.X + way * LeapLength;
            Splash(rise.X, rise.Age); Rings(rise.X, rise.Age);
            Splash(land, rise.Age - LeapSeconds); Rings(land, rise.Age - LeapSeconds);
        }
    }
}

/// <summary>
/// The pixel art of the field's wildlife (style guide, "Livelier land"): cells of 32 texels, a tile each, eight to a row, in
/// whites and greys to be tinted. Whatever stands is drawn on its cell's foot. No GPU calls.
/// </summary>
internal static class WildlifeArt
{
    public const int Cell = 32, Columns = 8, Rows = 6;

    public const int Butterfly = 0, Dragonfly = 3, Petal = 5, Mote = 7, Bird = 8, Leaf = 12, Halo = 14, Spark = 15, Ring = 16, Splash = 19, Puff = 21, Cabin = 23,
        Flame = 24, Bat = 27, Drop = 29, Deep = 30, Fin = 31,
        Bolt = 32, Bubble = 34, Flake = 35, Feather = 36, Moth = 37, Mist = 39, Pools = 40, Shine = 44, Cells = 46;

    private static Color Grey(int v, int a = 255) => new(v, v, v, a);

    public static PixelCanvas Atlas()
    {
        var c = new PixelCanvas(Cell * Columns, Cell * Rows);
        (int X, int Y) At(int cell) => (cell % Columns * Cell, cell / Columns * Cell);
        void Dot(int cell, int x, int y, int tone) { var (ox, oy) = At(cell); if (x is >= 0 and < Cell && y is >= 0 and < Cell) c.SetRaw(ox + x, oy + y, Grey(tone)); }
        void Row(int cell, int x, int y, int length, int tone) { for (int i = 0; i < length; i++) Dot(cell, x + i, y, tone); }
        // A dark line round what is painted in a cell so far, so that it reads on any ground
        void Outline(int cell)
        {
            var (ox, oy) = At(cell);
            bool On(int x, int y) => x is >= 0 and < Cell && y is >= 0 and < Cell && c.IsOpaque(ox + x, oy + y);
            var rim = new List<(int X, int Y)>();
            for (int y = 0; y < Cell; y++)
                for (int x = 0; x < Cell; x++)
                    if (!On(x, y) && (On(x + 1, y) || On(x - 1, y) || On(x, y + 1) || On(x, y - 1))) rim.Add((x, y));
            foreach (var (x, y) in rim) Dot(cell, x, y, 72);
        }

        // Butterfly: wings spread, half shut and shut, round a dark body; heading right
        Row(0, 10, 18, 4, 255); Row(0, 17, 18, 4, 255); Row(0, 9, 19, 6, 255); Row(0, 16, 19, 6, 255); Row(0, 9, 20, 6, 236); Row(0, 16, 20, 6, 236);
        Row(0, 10, 21, 5, 216); Row(0, 16, 21, 5, 216); Row(0, 11, 22, 4, 216); Row(0, 16, 22, 4, 216); Row(0, 12, 23, 2, 190); Row(0, 17, 23, 2, 190);
        Row(1, 12, 17, 2, 255); Row(1, 17, 17, 2, 255); Row(1, 11, 18, 4, 255); Row(1, 16, 18, 4, 255); Row(1, 11, 19, 4, 236); Row(1, 16, 19, 4, 236);
        Row(1, 12, 20, 3, 216); Row(1, 16, 20, 3, 216); Row(1, 12, 21, 3, 200); Row(1, 16, 21, 3, 200); Row(1, 13, 22, 2, 190); Row(1, 16, 22, 2, 190);
        Row(2, 14, 15, 2, 236); Row(2, 14, 16, 3, 236); Row(2, 13, 17, 4, 216); Row(2, 13, 18, 4, 216); Row(2, 14, 19, 3, 200); Row(2, 14, 20, 2, 190);
        for (int f = 0; f < 3; f++) for (int y = 18; y <= 23; y++) Dot(f, 15, y, 66);
        for (int f = 0; f < 3; f++) Outline(f);

        // Dragonfly: a long body and two pairs of wings that blur between two places; heading right
        for (int f = 0; f < 2; f++)
        {
            int cell = Dragonfly + f;
            Row(cell, 8, 20, 12, 230); Row(cell, 8, 21, 11, 150); Row(cell, 20, 19, 3, 200); Row(cell, 20, 20, 3, 120);
            for (int i = 0; i < 6; i++)
            {
                Dot(cell, 17 - (f == 0 ? i / 2 : 0), 18 - i, 255); Dot(cell, 14 - (f == 0 ? i / 2 : 1), 18 - i, 255);
                Dot(cell, 18 - (f == 0 ? i / 2 : 0), 18 - i, 214); Dot(cell, 17 - (f == 0 ? 0 : i / 2), 22 + i * 2 / 3, 214); Dot(cell, 14 - (f == 0 ? 0 : i / 2), 22 + i * 2 / 3, 214);
            }
        }

        // A petal flat and on edge; a leaf flat and turned
        Row(Petal, 14, 27, 3, 255); Row(Petal, 13, 28, 5, 255); Row(Petal, 13, 29, 4, 236); Row(Petal, 14, 30, 2, 214);
        Row(Petal + 1, 16, 27, 2, 255); Row(Petal + 1, 15, 28, 2, 244); Row(Petal + 1, 14, 29, 2, 220);
        Row(Leaf, 13, 26, 5, 255); Row(Leaf, 12, 27, 7, 255); Row(Leaf, 12, 28, 7, 226); Row(Leaf, 13, 29, 5, 200); Row(Leaf, 11, 28, 1, 130); Row(Leaf, 14, 28, 4, 176);
        Row(Leaf + 1, 17, 25, 2, 255); Row(Leaf + 1, 16, 26, 3, 255); Row(Leaf + 1, 15, 27, 3, 236); Row(Leaf + 1, 14, 28, 3, 210); Row(Leaf + 1, 13, 29, 2, 180);

        // A mote; a glint; a soft halo in three steps
        Row(Mote, 15, 29, 2, 255); Row(Mote, 15, 30, 2, 255);
        for (int i = -4; i <= 4; i++) { Dot(Spark, 15 + i, 16, Math.Abs(i) > 2 ? 200 : 255); Dot(Spark, 15, 16 + i, Math.Abs(i) > 2 ? 200 : 255); }
        Row(Spark, 14, 15, 3, 255); Row(Spark, 14, 17, 3, 255);
        var (hx, hy) = At(Halo);
        for (int y = 0; y < Cell; y++)
            for (int x = 0; x < Cell; x++)
            {
                float d = MathF.Sqrt((x - 15.5f) * (x - 15.5f) + (y - 29.5f) * (y - 29.5f));
                if (y <= 31 && d < 9f) c.SetRaw(hx + x, hy + y, Grey(255, d < 3f ? 200 : d < 6f ? 110 : 46));
            }

        // A bird heading right, seen from above and behind: its body, and its wings at full stretch, part way, folded back
        // and part way again
        // (each row out from the body: where the wing begins along it and how broad it is there; broad and round, the tips
        // of the feathers dark, so that it is a bird and nothing with an engine)
        (int From, int Wide)[][] wings =
        {
            new[] { (12, 8), (12, 8), (12, 8), (12, 7), (13, 6), (13, 6), (13, 5), (12, 5), (11, 4), (10, 4), (9, 3) },
            new[] { (11, 9), (11, 8), (11, 8), (11, 7), (10, 6), (9, 5), (9, 3) },
            new[] { (11, 9), (10, 8), (9, 8), (8, 6), (7, 5), (7, 3) },
            new[] { (12, 8), (13, 8), (13, 7), (14, 6), (14, 5), (15, 4), (16, 3) }
        };
        for (int f = 0; f < 4; f++)
        {
            int cell = Bird + f;
            // The far wing up the picture and the near one down it, a shade darker
            for (int i = 0; i < wings[f].Length; i++)
            {
                var (from, wide) = wings[f][i];
                bool tip = i >= wings[f].Length - 2;
                Row(cell, from, 13 - i, wide, tip ? 150 : 226); Dot(cell, from, 13 - i, 150);
                Row(cell, from, 18 + i, wide, tip ? 134 : 200); Dot(cell, from, 18 + i, 134);
            }
            Row(cell, 11, 14, 9, 246); Row(cell, 9, 15, 13, 255); Row(cell, 9, 16, 13, 240); Row(cell, 11, 17, 9, 206);
            // A tail spread behind, a round head before, an eye and a beak
            Row(cell, 6, 14, 3, 190); Row(cell, 5, 15, 4, 200); Row(cell, 5, 16, 4, 190); Row(cell, 6, 17, 3, 170);
            Row(cell, 20, 13, 3, 255); Row(cell, 20, 14, 5, 255); Row(cell, 21, 15, 4, 255); Row(cell, 21, 16, 4, 236); Row(cell, 20, 17, 3, 214);
            Dot(cell, 23, 14, 40); Dot(cell, 25, 15, 120); Dot(cell, 26, 15, 120);
            Outline(cell);
        }

        // Rings on the water, three sizes, the widest broken; a splash's two frames; a puff's two
        for (int f = 0; f < 3; f++)
        {
            var (ox, oy) = At(Ring + f);
            float rx = 6f + f * 4f, ry = rx * 0.6f;
            for (int y = 0; y < Cell; y++)
                for (int x = 0; x < Cell; x++)
                {
                    float u = (x + 0.5f - 16f) / rx, v = (y + 0.5f - 16f) / ry, d = u * u + v * v, inner = (rx - 1.3f) / rx;
                    if (d > 1f || d < inner * inner || f == 2 && (Math.Abs(x - 16) < 3 || Math.Abs(y - 16) < 2)) continue;
                    c.SetRaw(ox + x, oy + y, Grey(255));
                }
        }
        foreach (var (x, y) in new[] { (15, 24), (16, 24), (15, 25), (16, 25), (12, 26), (19, 26), (13, 27), (18, 27), (14, 28), (17, 28), (15, 27), (16, 27) }) Dot(Splash, x, y, 255);
        Row(Splash, 12, 30, 8, 236); Row(Splash, 13, 29, 6, 255);
        foreach (var (x, y) in new[] { (10, 21), (21, 21), (13, 18), (18, 17), (15, 20), (8, 25), (23, 25) }) { Dot(Splash + 1, x, y, 255); Dot(Splash + 1, x, y + 1, 220); }
        Row(Splash + 1, 11, 30, 10, 214);
        // A cabin of the great wheel: a bar it hangs by, a round roof, a window right across, a body lit on its left
        Row(Cabin, 15, 2, 2, 120); Row(Cabin, 15, 3, 2, 120); Row(Cabin, 15, 4, 2, 120);
        Row(Cabin, 10, 5, 12, 255); Row(Cabin, 8, 6, 16, 255); Row(Cabin, 7, 7, 18, 255); Row(Cabin, 6, 8, 20, 236); Row(Cabin, 6, 9, 20, 176);
        for (int y = 10; y <= 17; y++) { Row(Cabin, 7, y, 18, 90); Dot(Cabin, 7, y, 236); Dot(Cabin, 24, y, 176); Dot(Cabin, 15, y, 214); Dot(Cabin, 16, y, 176); }
        for (int i = 0; i < 4; i++) { Dot(Cabin, 9 + i, 15 - i, 200); Dot(Cabin, 18 + i, 15 - i, 200); }
        for (int y = 18; y <= 27; y++) { Row(Cabin, 7, y, 18, y == 18 ? 255 : y == 22 ? 255 : 226); Row(Cabin, 21, y, 4, 186); }
        Row(Cabin, 8, 28, 16, 186); Row(Cabin, 10, 29, 12, 150);
        Outline(Cabin);
        for (int f = 0; f < 2; f++)
        {
            var (ox, oy) = At(Puff + f);
            int size = f == 0 ? 10 : 16;
            Pix.Disc(c, ox + (Cell - size) / 2, oy + Cell - size - 1, size, Grey(206));
            Pix.Disc(c, ox + (Cell - size) / 2, oy + Cell - size - 1, size - 3, Grey(255));
        }

        // A torch's flame in three frames, in its own colours: a tongue that leans and splits, yellow in it and white at its foot
        for (int f = 0; f < 3; f++)
        {
            var (ox, oy) = At(Flame + f);
            int tall = f == 1 ? 18 : 15;
            for (int up = 0; up < tall; up++)
            {
                float t = up / (float)tall, half = 4.6f * MathF.Sqrt(MathF.Max(0f, MathF.Sin(MathF.PI * (0.22f + 0.78f * t)))) * (1f - 0.35f * t);
                float middle = 15.5f + (f - 1) * 2.4f * t * t + 0.8f * MathF.Sin(up * 0.7f + f * 2f) * t;
                for (int x = (int)MathF.Ceiling(middle - half); x <= middle + half; x++)
                {
                    float u = MathF.Abs(x - middle) / MathF.Max(0.6f, half);
                    var col = u < 0.4f && t < 0.42f ? new Color(255, 250, 214, 255) : u < 0.62f && t < 0.72f ? new Color(255, 214, 96, 255) : new Color(250, 136, 48, 255);
                    c.SetRaw(ox + x, oy + Cell - 1 - up, col);
                }
            }
            // A spark torn off its tip
            c.SetRaw(ox + 13 + f * 3, oy + 8 + f, new Color(255, 190, 84, 255));
        }

        // A bat heading right, its wings up and down: a round body with two ears, each wing an arm and three scallops
        for (int f = 0; f < 2; f++)
        {
            int cell = Bat + f, way = f == 0 ? -1 : 1;
            for (int i = 0; i < 10; i++)
            {
                // How deep the wing hangs under its arm: scalloped, nothing at the tip
                int deep = Math.Max(1, (int)(6f * (1f - i / 10f)) + (i % 4 == 1 ? 2 : i % 4 == 2 ? 1 : 0)), arm = 16 + way * (i < 6 ? i : 6 + (i - 6) / 2) - (f == 0 ? 0 : 2);
                for (int d = 0; d < deep; d++) { Dot(cell, 13 - i, arm + d, d == 0 ? 236 : 176); Dot(cell, 19 + i, arm + d, d == 0 ? 255 : 196); }
            }
            Row(cell, 14, 13, 5, 230); Row(cell, 13, 14, 7, 255); Row(cell, 13, 15, 7, 246); Row(cell, 13, 16, 7, 226); Row(cell, 13, 17, 7, 206); Row(cell, 14, 18, 5, 186);
            Dot(cell, 14, 12, 230); Dot(cell, 18, 12, 230); Dot(cell, 14, 11, 206); Dot(cell, 18, 11, 206);
            Dot(cell, 17, 15, 48); Dot(cell, 19, 15, 48);
            Outline(cell);
        }

        // Something large seen from above through the water, heading right: a long body, two flippers, a fluke behind, soft at its rim
        {
            var (ox, oy) = At(Deep);
            for (int y = 0; y < Cell; y++)
                for (int x = 0; x < Cell; x++)
                {
                    float u = (x + 0.5f - 18f) / 12f, v = (y + 0.5f - 16f) / (4.6f - 1.6f * MathF.Max(0f, -u)), body1 = u * u + v * v;
                    float fin1 = MathF.Abs((x + 0.5f - 19f + MathF.Abs(y - 15.5f) * 0.55f) / 2.6f), out1 = MathF.Abs(y - 15.5f);
                    float tail = MathF.Abs(x + 0.5f - 4.5f + out1 * 0.5f) / 2.2f;
                    bool on = body1 < 1f || fin1 < 1f && out1 < 9.5f || tail < 1f && out1 < 6.5f;
                    if (on) c.SetRaw(ox + x, oy + y, Grey(255, body1 is < 1f and > 0.72f ? 200 : 255));
                }
        }

        // A fin over the surface, leaning back as it goes right, a line of foam at its foot
        for (int up = 0; up < 13; up++)
        {
            int from = 12 + (int)(up * 0.15f), to = 21 - (int)(up * 0.72f) + (up > 9 ? 0 : 0);
            for (int x = from; x <= Math.Max(from + 1, to); x++) { var (ox, oy) = At(Fin); c.SetRaw(ox + x, oy + 29 - up, x == from ? new Color(140, 170, 206, 255) : x >= to - 1 ? new Color(52, 78, 128, 255) : new Color(86, 116, 168, 255)); }
        }
        Row(Fin, 8, 30, 17, 255); Row(Fin, 10, 31, 12, 226); Row(Fin, 5, 31, 3, 255);

        // A spark's two frames, in its own colours: a bent line white at its heart
        foreach (var (f, points) in new[] { (0, new[] { (9, 9), (14, 14), (11, 17), (18, 23) }), (1, new[] { (20, 8), (16, 13), (20, 16), (13, 24) }) })
        {
            var (ox, oy) = At(Bolt + f);
            for (int i = 0; i + 1 < points.Length; i++)
            {
                var (x0, y0) = points[i];
                var (x1, y1) = points[i + 1];
                int steps = Math.Max(Math.Abs(x1 - x0), Math.Abs(y1 - y0));
                for (int s = 0; s <= steps; s++)
                {
                    int x = x0 + (x1 - x0) * s / steps, y = y0 + (y1 - y0) * s / steps;
                    c.SetRaw(ox + x - 1, oy + y, new Color(255, 214, 74, 255)); c.SetRaw(ox + x + 1, oy + y, new Color(255, 214, 74, 255)); c.SetRaw(ox + x, oy + y, new Color(255, 254, 226, 255));
                }
            }
        }
        // A bubble: a rim, a glint, next to nothing inside; a flake: six short arms; a feather: a curved quill with its vanes
        {
            var (ox, oy) = At(Bubble);
            for (int y = 0; y < 9; y++)
                for (int x = 0; x < 9; x++)
                {
                    float d = MathF.Sqrt((x - 4f) * (x - 4f) + (y - 4f) * (y - 4f));
                    if (d < 4.4f) c.SetRaw(ox + 12 + x, oy + 20 + y, Grey(255, d > 3.2f ? 255 : 60));
                }
            Row(Bubble, 14, 22, 2, 255); Row(Bubble, 14, 23, 1, 255);
        }
        Row(Flake, 13, 27, 5, 255); foreach (var (x, y) in new[] { (15, 25), (15, 26), (15, 28), (15, 29), (13, 25), (17, 25), (13, 29), (17, 29) }) Dot(Flake, x, y, 255);
        for (int i = 0; i < 11; i++) { int y = 28 - i / 2 - (i > 7 ? 1 : 0); Dot(Feather, 10 + i, y, 180); Dot(Feather, 10 + i, y - 1, 255); if (i is > 1 and < 10) Dot(Feather, 10 + i, y - 2, 255); if (i is > 2 and < 9) Dot(Feather, 10 + i, y + 1, 214); }
        // A moth's two frames; a breath of mist: three soft steps
        Row(Moth, 12, 26, 3, 255); Row(Moth, 17, 26, 3, 255); Row(Moth, 13, 27, 2, 226); Row(Moth, 17, 27, 2, 226); Dot(Moth, 15, 26, 150); Dot(Moth, 16, 26, 150); Dot(Moth, 15, 27, 120); Dot(Moth, 16, 27, 120);
        Row(Moth + 1, 13, 25, 2, 255); Row(Moth + 1, 17, 25, 2, 255); Dot(Moth + 1, 14, 26, 226); Dot(Moth + 1, 17, 26, 226); Dot(Moth + 1, 15, 26, 150); Dot(Moth + 1, 16, 26, 150); Dot(Moth + 1, 15, 27, 120); Dot(Moth + 1, 16, 27, 120);
        {
            var (ox, oy) = At(Mist);
            for (int y = 0; y < Cell; y++)
                for (int x = 0; x < Cell; x++)
                {
                    float u = (x - 15.5f) / 14f, v = (y - 15.5f) / 7.5f, d = MathF.Sqrt(u * u + v * v);
                    if (d < 1f) c.SetRaw(ox + x, oy + y, Grey(255, d < 0.5f ? 200 : d < 0.78f ? 130 : 60));
                }
        }

        // Four pools of rain: a dark, wet rim, the bank's shade along the north, the sky, and glints on it
        for (int f = 0; f < 4; f++)
        {
            var (ox, oy) = At(Pools + f);
            bool In(int x, int y)
            {
                float u = (x - 15.5f) / 13.2f, v = (y - 15.5f) / 8.2f, turn = MathF.Atan2(v, u);
                float edge = 0.76f + 0.16f * MathF.Sin(turn * 2f + f * 1.9f) + 0.14f * MathF.Sin(turn * 3f + f * 2.7f + 1f) + 0.06f * MathF.Sin(turn * 5f + f * 4.1f);
                return u * u + v * v < edge * edge;
            }
            for (int y = 0; y < Cell; y++)
                for (int x = 0; x < Cell; x++)
                {
                    if (!In(x, y)) continue;
                    bool rim = !In(x - 1, y) || !In(x + 1, y) || !In(x, y - 1) || !In(x, y + 1), shade = !In(x, y - 3);
                    bool glint = !rim && !shade && y % 3 == 0 && GroundBaker.Rand01(x / 5 + f * 9, y, 2521) < 0.2f;
                    c.SetRaw(ox + x, oy + y, rim ? Grey(96, 170) : glint ? Grey(255, 245) : shade ? Grey(158, 225) : Grey(218, 222));
                }
        }
        // What a lamp draws out over wet ground: a streak that thins and breaks toward its end, in two frames
        for (int f = 0; f < 2; f++)
        {
            var (ox, oy) = At(Shine + f);
            for (int y = 0; y < Cell; y++)
                for (int x = 0; x < Cell; x++)
                {
                    float v = y / (Cell - 1f), half = 4.6f * (1f - 0.55f * v), off = MathF.Abs(x - 15.5f + (GroundBaker.Rand01(y / 2, f, 2522) - 0.5f) * 3f);
                    if (off > half || v > 0.25f && GroundBaker.Rand01(y / 2, f, 2523) < v * 0.62f) continue;
                    c.SetRaw(ox + x, oy + y, Grey(255, (int)((off < half * 0.5f ? 190f : 96f) * (1f - v * 0.85f))));
                }
        }

        // A drop falling: a thin tail and a round foot
        Dot(Drop, 15, 25, 200); Dot(Drop, 15, 26, 230); Row(Drop, 15, 27, 2, 236); Row(Drop, 15, 28, 2, 255); Row(Drop, 15, 29, 2, 255);
        return c;
    }
}
