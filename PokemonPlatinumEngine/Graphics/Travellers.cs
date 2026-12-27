using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// One picture of <see cref="SkyArt"/> to draw: the middle of its foot, how large (1 is a texel to the field's texel), its tint
/// with how much of it shows, turned to head west, or laid on the ground (a shadow, or its likeness in the water, which hangs
/// upside down from its foot). What glows isn't dimmed after dark; what is aloft is over everything there is, roofs too.
/// </summary>
internal readonly record struct TravelQuad(SkyArt.Piece Piece, Vector3 At, Color Tint, bool Turned = false, bool Flat = false, bool Mirrored = false, bool Glows = false, float Size = 1f, bool Aloft = false);

/// <summary>An airship over its city this frame, for the lamps on its side and the light it throws down.</summary>
internal readonly record struct AirshipView(Vector3 At, bool Turned, float Shown, int Seed);

/// <summary>
/// What travels over the old regions (style guide, "Livelier land", "What travels"): balloons over the land by day, an airship
/// over each great city, a plane over Unova, and boats on the open sea, each with its shadow or its wake. Each is a pure function
/// of the field's clock and of the stretch of land it belongs to, never <c>Dice</c>. The picture's alone: nobody meets, boards or
/// is stopped by any of it, and what comes over the player fades until it has passed. GPU-free.
/// </summary>
internal static class Travellers
{
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static Color White(float shown) => new(255, 255, 255, (int)(255f * Math.Clamp(shown, 0f, 1f)));
    private static Color Shade(float shown) => new(26, 34, 70, (int)(74f * Math.Clamp(shown, 0f, 1f)));

    /// <summary>How far east and north a shadow falls for each tile its owner is up, as a flock's.</summary>
    public const float ShadeEast = 0.75f, ShadeNorth = 0.52f;

    /// <summary>How far up the picture, in tiles of ground, whatever is so many units up is seen.</summary>
    internal static float Lift(float up) => up * 0.6f;

    /// <summary>
    /// How much of a thing in the air shows (1 all, 0.14 hardly any): it thins as its picture comes over the player's, so that it
    /// never hides who is played. Its foot, how high it is, and its picture's size in tiles.
    /// </summary>
    public static float Clear(in WildMoment at, float x, float z, float up, float wide, float high)
    {
        float middle = z - Lift(up) - high * 0.58f;
        float dx = MathF.Max(0f, MathF.Abs(x - at.X) - wide / 2f), dz = MathF.Max(0f, MathF.Abs(middle - (at.Z - 0.6f)) - high * 0.58f);
        float away = Math.Clamp((MathF.Sqrt(dx * dx + dz * dz) - 0.4f) / 2f, 0f, 1f);
        return 0.14f + 0.86f * away * away * (3f - 2f * away);
    }

    /// <summary>Everything travelling at a moment, the furthest north first; <paramref name="ships"/> takes the airships for what is lit on them.</summary>
    public static void Gather(in WildMoment at, string region, List<TravelQuad> into, List<AirshipView> ships, List<WildQuad> wild)
    {
        var map = at.Map;
        if (Core.Accessibility.ReduceMotion || map.IsIndoors || map.IsCave || map.IsVoid || map.IsUnderwater || at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy)) return;
        if (FieldWildlife.IsDay(at.Hour)) Balloons(at, into);
        if (region is "Unova" or "Kalos" && FieldWildlife.IsDay(at.Hour)) Planes(at, into);
        Airships(at, into, ships);
        Boats(at, into, wild);
    }

    // ------------------------------------------------------------------ the sky

    /// <summary>A balloon belongs to a stretch of land this wide and deep, crosses it at this pace on a run this long, so many units up, once in so many seconds.</summary>
    public const int BalloonWide = 46, BalloonDeep = 15;
    public const float BalloonEvery = 60f, BalloonPace = 1.15f, BalloonRun = 56f, BalloonUp = 5.6f;

    private static void Balloons(in WildMoment at, List<TravelQuad> into)
    {
        int cx = (int)MathF.Floor(at.X / BalloonWide), cz = (int)MathF.Floor(at.Z / BalloonDeep);
        for (int z = cz - 1; z <= cz + 1; z++)
            for (int x = cx - 1; x <= cx + 1; x++)
            {
                double clock = at.Now / BalloonEvery + Rand(x, z, 1101);
                int n = (int)(Math.Floor(clock) % 100000), key = x * 131 + z;
                float t = (float)((clock - Math.Floor(clock)) * BalloonEvery);
                if (Rand(n, key, 1102) > 0.22f || t > BalloonRun / BalloonPace) continue;
                // With the wind, which blows east, a little up and down and north as it goes
                float px = x * BalloonWide + BalloonWide / 2f + t * BalloonPace - BalloonRun / 2f, pz = z * BalloonDeep + Rand(n, key, 1103) * BalloonDeep - 0.07f * t;
                float up = BalloonUp + 1.6f * Rand(n, key, 1104) + 0.35f * MathF.Sin(t * 0.37f);
                if (MathF.Abs(px - at.X) > FieldWildlife.ReachX + 7f || pz < at.Z - 9f || pz > at.Z + 19f) continue;
                int livery = (int)(Rand(n, key, 1105) * SkyArt.Liveries);
                float ground = at.Ground(at.X, at.Z), shown = Clear(at, px, pz, up, SkyArt.Balloon(livery).Wide, SkyArt.Balloon(livery).High);
                float sx = px + (up + 2f) * ShadeEast, sz = pz - (up + 2f) * ShadeNorth;
                into.Add(new TravelQuad(SkyArt.BalloonShade, new Vector3(sx, at.Ground(sx, sz) + 0.03f, sz), Shade(1f), Flat: true));
                into.Add(new TravelQuad(SkyArt.Balloon(livery), new Vector3(px, ground + up, pz), White(shown), Aloft: true));
            }
    }

    /// <summary>A plane crosses a stretch this wide and deep at this pace on a run this long, so many units up.</summary>
    public const int PlaneWide = 84, PlaneDeep = 44;
    public const float PlaneEvery = 58f, PlanePace = 8.5f, PlaneRun = 110f, PlaneUp = 9f;

    private static void Planes(in WildMoment at, List<TravelQuad> into)
    {
        int cx = (int)MathF.Floor(at.X / PlaneWide), cz = (int)MathF.Floor(at.Z / PlaneDeep);
        for (int z = cz - 1; z <= cz + 1; z++)
            for (int x = cx - 1; x <= cx + 1; x++)
            {
                double clock = at.Now / PlaneEvery + Rand(x, z, 1111);
                int n = (int)(Math.Floor(clock) % 100000), key = x * 131 + z;
                float t = (float)((clock - Math.Floor(clock)) * PlaneEvery);
                if (Rand(n, key, 1112) > 0.5f || t > PlaneRun / PlanePace) continue;
                bool west = Rand(n, key, 1113) < 0.5f;
                float way = west ? -1f : 1f, px = x * PlaneWide + PlaneWide / 2f + way * (t * PlanePace - PlaneRun / 2f), pz = z * PlaneDeep + Rand(n, key, 1114) * PlaneDeep;
                if (MathF.Abs(px - at.X) > FieldWildlife.ReachX + 12f || pz < at.Z - 7f || pz > at.Z + 17f) continue;
                float ground = at.Ground(at.X, at.Z), shown = Clear(at, px, pz, PlaneUp, SkyArt.Plane.Wide, SkyArt.Plane.High);
                float sx = px + PlaneUp * ShadeEast, sz = pz - PlaneUp * ShadeNorth;
                into.Add(new TravelQuad(SkyArt.PlaneShade, new Vector3(sx, at.Ground(sx, sz) + 0.03f, sz), Shade(0.9f), Turned: west, Flat: true));
                into.Add(new TravelQuad(SkyArt.Plane, new Vector3(px, ground + PlaneUp, pz), White(shown), Turned: west, Aloft: true));
            }
    }

    // The cities an airship shows itself over, by a part of their areas' keys
    private static readonly string[] Great = { "jubilife", "hearthome", "veilstone", "sunyshore", "saffron", "celadon", "goldenrod", "rustboro", "slateport", "mauville", "lilycove", "castelia", "nimbasa", "driftveil" };

    /// <summary>A great city of a map: the middle of its land and half its width, in tiles.</summary>
    internal readonly record struct City(string Key, float X, float Z, float Half);

    private static readonly ConditionalWeakTable<Map, List<City>> CitiesByMap = new();

    /// <summary>The great cities of a map, each found once by the chunks its area takes.</summary>
    public static List<City> CitiesOf(Map map) => CitiesByMap.GetValue(map, static m =>
    {
        var boxes = new Dictionary<string, (int X0, int Z0, int X1, int Z1)>();
        for (int z = Map.ChunkTiles / 2; z < Math.Max(m.Height, Map.ChunkTiles / 2 + 1); z += Map.ChunkTiles)
            for (int x = Map.ChunkTiles / 2; x < Math.Max(m.Width, Map.ChunkTiles / 2 + 1); x += Map.ChunkTiles)
                if (m.InBounds(x, z) && m.AreaAt(x, z) is { IsTown: true } area && Array.Exists(Great, part => area.Key.Contains(part, StringComparison.OrdinalIgnoreCase)))
                    boxes[area.Key] = boxes.TryGetValue(area.Key, out var b) ? (Math.Min(b.X0, x), Math.Min(b.Z0, z), Math.Max(b.X1, x), Math.Max(b.Z1, z)) : (x, z, x, z);
        var found = new List<City>();
        foreach (var (key, b) in boxes) found.Add(new City(key, (b.X0 + b.X1) / 2f, (b.Z0 + b.Z1) / 2f, (b.X1 - b.X0 + Map.ChunkTiles) / 2f));
        found.Sort((p, q) => string.CompareOrdinal(p.Key, q.Key));
        return found;
    });

    /// <summary>An airship's pace, how far past its city it goes before it comes back, how long it is away, and how high it flies.</summary>
    public const float AirshipPace = 1.7f, AirshipPast = 20f, AirshipRest = 5f, AirshipUp = 6.4f;

    private static void Airships(in WildMoment at, List<TravelQuad> into, List<AirshipView> ships)
    {
        foreach (var city in CitiesOf(at.Map))
        {
            if (MathF.Abs(city.X - at.X) > city.Half + 40f || MathF.Abs(city.Z - at.Z) > 44f) continue;
            float run = 2f * (city.Half + AirshipPast), leg = run / AirshipPace;
            int own = (int)city.X * 131 + (int)city.Z;
            double clock = at.Now / (leg + AirshipRest) + Rand(own, 0, 1121);
            int n = (int)(Math.Floor(clock) % 100000);
            float t = (float)((clock - Math.Floor(clock)) * (leg + AirshipRest));
            if (t > leg) continue;
            // There one time and back the next, along another street
            bool west = n % 2 == 1;
            float px = city.X + (west ? 1f : -1f) * (run / 2f - t * AirshipPace), pz = city.Z + 2f + 11f * (Rand(n, own, 1122) - 0.3f), up = AirshipUp + 0.2f * MathF.Sin(t * 0.5f);
            if (MathF.Abs(px - at.X) > FieldWildlife.ReachX + 11f || pz < at.Z - 9f || pz > at.Z + 18f) continue;
            float ground = at.Ground(at.X, at.Z), shown = Clear(at, px, pz, up, SkyArt.Airship.Wide, SkyArt.Airship.High);
            float sx = px + (up + 1f) * ShadeEast, sz = pz - (up + 1f) * ShadeNorth;
            var foot = new Vector3(px, ground + up, pz);
            into.Add(new TravelQuad(SkyArt.AirshipShade, new Vector3(sx, at.Ground(sx, sz) + 0.03f, sz), Shade(1f), Turned: west, Flat: true));
            into.Add(new TravelQuad(SkyArt.Airship, foot, White(shown), Turned: west, Aloft: true));
            ships.Add(new AirshipView(foot, west, shown, own));
        }
    }

    // ------------------------------------------------------------------ the sea

    internal enum BoatKind { Sail, Sail2, Fisher, Steamer }

    /// <summary>A boat's lane: the row it keeps to and the two ends it goes between, all on open water.</summary>
    internal readonly record struct Lane(float West, float East, float Z, BoatKind Kind, int Seed)
    {
        public float Pace => Kind switch { BoatKind.Steamer => 1.5f, BoatKind.Fisher => 0.75f, _ => 1.05f };
    }

    /// <summary>One lane is looked for in each stretch of sea this wide and deep; it is this long at the least and at the most, and clear of any shore by so many tiles.</summary>
    public const int LaneWide = 40, LaneDeep = 15, LaneLeast = 15, LaneMost = 46, LaneClear = 2;
    public const float LaneRest = 6f;

    private static readonly ConditionalWeakTable<Map, Dictionary<(int, int), Lane?>> LanesByMap = new();

    /// <summary>The lane of a stretch of sea, or null where there is no room for one: looked for once.</summary>
    public static Lane? LaneOf(Map map, int sx, int sz)
    {
        var known = LanesByMap.GetOrCreateValue(map);
        if (known.TryGetValue((sx, sz), out var lane)) return lane;
        for (int attempt = 0; attempt < 4 && lane == null; attempt++)
        {
            int x = sx * LaneWide + (int)(Rand(sx, sz, 1131 + attempt * 10) * LaneWide), z = sz * LaneDeep + (int)(Rand(sx, sz, 1132 + attempt * 10) * LaneDeep);
            if (!Open(map, x, z, LaneClear)) continue;
            int west = x, east = x;
            while (x - west < LaneMost / 2 && Open(map, west - 1, z, LaneClear)) west--;
            while (east - x < LaneMost / 2 && Open(map, east + 1, z, LaneClear)) east++;
            if (east - west < LaneLeast) continue;
            float pick = Rand(sx, sz, 1133);
            lane = new Lane(west + 1f, east, z + 0.5f, east - west > 26 && pick < 0.34f ? BoatKind.Steamer : pick < 0.56f ? BoatKind.Fisher : pick < 0.8f ? BoatKind.Sail : BoatKind.Sail2, sx * 131 + sz);
        }
        known[(sx, sz)] = lane;
        return lane;
    }

    // Open sea all round a tile: water with nothing over it, no fall or whirlpool, nobody swimming there, and no lake of the story's
    private static bool Open(Map map, int x, int z, int round)
    {
        for (int dz = -round; dz <= round; dz++)
        {
            if (!map.InBounds(x, z + dz) || map.GetGroundTile(x, z + dz) != TileType.Water || map.DeckAt(x, z + dz) != null || map.GetNpcAt(x, z + dz) != null) return false;
            if (map.BehaviourAt(x, z + dz) is TileBehavior.Waterfall or TileBehavior.WaterfallLip or TileBehavior.Whirlpool) return false;
        }
        for (int dx = -round; dx <= round; dx++)
            if (!map.InBounds(x + dx, z) || map.GetGroundTile(x + dx, z) != TileType.Water || map.DeckAt(x + dx, z) != null) return false;
        return map.AreaAt(x, z)?.Key.Contains("lake", StringComparison.OrdinalIgnoreCase) != true;
    }

    /// <summary>Where a lane's boat is at a moment, which way it heads and how fast it goes (0 at rest): it goes to one end, lies there a while and comes back.</summary>
    public static (float X, bool West, float Speed) BoatAt(in Lane lane, double now)
    {
        float leg = (lane.East - lane.West) / lane.Pace;
        double cycle = 2.0 * (leg + LaneRest), t = (now + Rand(lane.Seed, 1, 1141) * cycle) % cycle;
        bool back = t >= leg + LaneRest;
        float u = Math.Clamp((float)(back ? t - leg - LaneRest : t) / leg, 0f, 1f);
        // (gathering way and losing it at each end)
        float along = u - MathF.Sin(u * MathF.Tau) / MathF.Tau * 0.85f, speed = u >= 1f ? 0f : 1f - 0.85f * MathF.Cos(u * MathF.Tau);
        return (back ? lane.East + (lane.West - lane.East) * along : lane.West + (lane.East - lane.West) * along, back, speed);
    }

    private static SkyArt.Piece PieceOf(BoatKind kind) => kind switch { BoatKind.Sail => SkyArt.Sail, BoatKind.Sail2 => SkyArt.Sail2, BoatKind.Fisher => SkyArt.Fisher, _ => SkyArt.Steamer };

    private static void Boats(in WildMoment at, List<TravelQuad> into, List<WildQuad> wild)
    {
        int x0 = (int)MathF.Floor((at.X - FieldWildlife.ReachX - LaneMost) / LaneWide), x1 = (int)MathF.Floor((at.X + FieldWildlife.ReachX + LaneMost) / LaneWide);
        int z0 = (int)MathF.Floor((at.Z - FieldWildlife.ReachNorth - 1) / LaneDeep), z1 = (int)MathF.Floor((at.Z + FieldWildlife.ReachSouth + 4) / LaneDeep);
        bool night = FieldWildlife.IsNight(at.Hour);
        for (int sz = z0; sz <= z1; sz++)
            for (int sx = x0; sx <= x1; sx++)
            {
                if (LaneOf(at.Map, sx, sz) is not { } lane) continue;
                var (x, west, speed) = BoatAt(lane, at.Now);
                var piece = PieceOf(lane.Kind);
                if (MathF.Abs(x - at.X) > FieldWildlife.ReachX + 5f || lane.Z < at.Z - FieldWildlife.ReachNorth - 1 || lane.Z > at.Z + FieldWildlife.ReachSouth + 4) continue;
                // Whoever surfs up to it sees it thin into the haze and go
                float away = MathF.Max(MathF.Abs(x - at.X) - piece.Wide / 2f, MathF.Abs(lane.Z - 0.6f - at.Z)), shown = Math.Clamp((away - 1.1f) / 1.4f, 0f, 1f);
                if (shown <= 0.02f) continue;
                float way = west ? -1f : 1f, water = at.Ground(x, lane.Z), roll = (float)(at.Now % 3600.0) * 1.25f + lane.Seed % 7;
                float foot = water - 0.12f + 0.045f * MathF.Sin(roll);
                // Its likeness in the water under it, and its wake: rings where it has been, wider and paler the longer ago
                into.Add(new TravelQuad(piece, new Vector3(x, water + 0.03f, lane.Z + 0.02f), new Color(120, 170, 216, (int)(58f * shown)), Turned: west, Flat: true, Mirrored: true));
                const double step = 0.21;
                const int puffs = 15;
                double last = Math.Floor(at.Now / step) * step;
                for (int k = 0; k < puffs; k++)
                {
                    double then = last - k * step;
                    var (wx, wake, ago) = BoatAt(lane, then);
                    if (ago < 0.35f) continue;
                    float age = (float)(at.Now - then) / (puffs * (float)step);
                    float stern = wx - (wake ? -1f : 1f) * piece.Wide * 0.4f;
                    // (a bed of foam, and a line of it running out to each side)
                    wild.Add(new WildQuad(new Vector3(stern, water + 0.035f, lane.Z + 0.04f), WildlifeArt.Mist, new Color(226, 244, 255, (int)(96f * shown * (1f - age))), Flat: true, Size: 0.9f + 0.5f * age));
                    for (int side = -1; side <= 1 && (long)Math.Round(then / step) % 2 == 0; side += 2)
                        wild.Add(new WildQuad(new Vector3(stern, water + 0.036f, lane.Z + 0.04f + side * (0.1f + 0.62f * age)), WildlifeArt.Mist, new Color(255, 255, 255, (int)(210f * shown * (1f - age))), Flat: true, Size: 0.42f));
                }
                if (speed > 0.5f)
                    wild.Add(new WildQuad(new Vector3(x + way * piece.Wide * 0.42f, water - 0.05f, lane.Z + 0.03f), WildlifeArt.Splash, new Color(240, 250, 255, (int)(190f * shown)), Size: 0.75f + 0.12f * MathF.Sin(roll * 5f)));
                into.Add(new TravelQuad(piece, new Vector3(x, foot, lane.Z), White(shown), Turned: west));
                if (night && lane.Kind == BoatKind.Steamer) into.Add(new TravelQuad(SkyArt.SteamerLit, new Vector3(x, foot, lane.Z + 0.01f), White(shown), Turned: west, Glows: true));
                if (lane.Kind == BoatKind.Steamer)
                    for (int i = 0; i < 5; i++)
                    {
                        // Its smoke: puffs that rise and stay behind
                        float puff = (float)((at.Now * 0.55 + i / 5.0) % 1.0), hx = x + (SkyArt.Funnel.X / 32f - piece.Wide / 2f) * way - way * puff * 1.6f * MathF.Min(1f, speed);
                        wild.Add(new WildQuad(new Vector3(hx, foot + (piece.High - SkyArt.Funnel.Y / 32f + puff * 1.5f) * MapScene.VerticalScaleOf(at.Map), lane.Z - 0.02f), WildlifeArt.Puff + (puff > 0.4f ? 1 : 0), new Color(214, 216, 228, (int)(170f * shown * (1f - puff))), Size: 0.5f + 0.6f * puff));
                    }
                if (night)
                    wild.Add(new WildQuad(new Vector3(x + way * (lane.Kind == BoatKind.Steamer ? 0.9f : 0.2f), foot + (lane.Kind == BoatKind.Steamer ? 1.1f : 0.5f) * MapScene.VerticalScaleOf(at.Map), lane.Z + 0.04f), WildlifeArt.Halo, new Color(255, 214, 130, (int)(230f * shown)), Glows: true, Size: 1.5f));
            }
    }
}
