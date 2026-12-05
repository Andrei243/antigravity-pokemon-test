using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>What the air of an open map is like in a frame, as <see cref="OpenLife"/> needs it: where the camera is, the frame's clock, the hour, the weather, how far under rock, and the season's say.</summary>
internal readonly record struct OpenAir(Vector3 Eye, double Time, float Hour, FieldWeather Weather, float CaveShare, bool Flowers, bool Winter,
    Vector3 Forward = default);

/// <summary>
/// What lives in the open world's air (style guide, "Open world", "Life in the air"): butterflies over the grass, birds
/// circling high up and seeds on the wind by day, fireflies after dark. Our own, so that a meadow is never a still
/// picture. Each piece is a pure function of where it is, the hour, the weather, the season and the frame's clock, as
/// <see cref="OpenWeatherFx"/>'s are: the land is cut into squares, a square's number (<see cref="SplitMix.Mix"/> of its
/// place) says whether anything lives there and how, and the clock moves it round its loop. Nothing of it is in the
/// rules, the save or the hash, and it never draws from <c>Dice</c>. GPU-free.
/// </summary>
internal static class OpenLife
{
    /// <summary>The squares butterflies, birds and fireflies are found by, in metres, and how far from the camera each is drawn, with the last metres it fades over.</summary>
    public const float ButterflySquare = 10f, ButterflyReach = 40f, ButterflyFade = 8f;
    public const float BirdSquare = 180f, BirdReach = 460f, BirdFade = 80f;
    public const float FireflySquare = 8f, FireflyReach = 30f, FireflyFade = 6f;

    /// <summary>The seeds on the wind: how many, and the box round the camera they come round in.</summary>
    public const int Seeds = 100;
    public const float SeedsAcross = 30f, SeedsTall = 12f, SeedsNearest = 1.8f;

    /// <summary>Nothing is nearer the camera than this, nor on ground steeper than this many degrees.</summary>
    public const float Nearest = 1.2f, Steepest = 30f;

    /// <summary>The most pieces a frame can come to.</summary>
    public const int MostPieces = 900;

    /// <summary>The butterflies' colours, one to a square.</summary>
    public static readonly Color[] Wings =
    {
        new(240, 240, 232, 255), new(246, 216, 96, 255), new(238, 152, 70, 255), new(156, 190, 242, 255)
    };

    public static readonly Color Bird = new(44, 48, 58, 255), Seed = new(252, 250, 240, 178), Firefly = new(214, 255, 120, 255);

    /// <summary>Chimney smoke: how many chimneys smoke at once (the nearest), within how far, how many puffs each, a puff's seconds and its colour at its fullest.</summary>
    public const int SmokingChimneys = 12, Puffs = 8;
    public const float SmokeReach = 160f, PuffLife = 6.4f;
    public static readonly Color Smoke = new(190, 192, 200, 190);

    /// <summary>A butterfly is a few flat shapes: nearer the camera than this it is not drawn, and it comes in over as far again.</summary>
    public const float ButterflyNearest = 4f;

    /// <summary>How much of the day's light there is at an hour: nought until 05:00, whole from 06:30 to 18:30, nought again from 20:30.</summary>
    public static float Daylight(float hour)
    {
        hour = ((hour % 24f) + 24f) % 24f;
        if (hour < 12f) return Smooth((hour - 5f) / 1.5f);
        return 1f - Smooth((hour - 18.5f) / 2f);
    }

    /// <summary>How much of what lives by day is shown at an hour, and of what lives by night.</summary>
    public static float ByDay(float hour) => Smooth((Daylight(hour) - 0.3f) / 0.4f);
    public static float ByNight(float hour) => 1f - Smooth((Daylight(hour) - 0.05f) / 0.3f);

    private static float Smooth(float t)
    {
        t = Math.Clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    private static float Unit(uint h, int shift) => ((h >> shift) & 0xFF) / 255f;

    /// <summary>An angle that has turned at <paramref name="rate"/> radians a second since the clock began, kept small in double so hours of clock don't jitter.</summary>
    private static float Turned(double time, double rate, float phase) => (float)((time * rate + phase) % (Math.PI * 2));

    /// <summary>
    /// The pieces of a frame into three lists of the caller's, cleared first: <paramref name="lit"/> (wings and bodies)
    /// and <paramref name="dots"/> (the seeds: round, soft at the rim, as wide as the piece says) are lit by the scene
    /// as the weather's pieces are, and <paramref name="glow"/> is round light added to the picture.
    /// <paramref name="ground"/> is the height of the first ground the sky meets over a place
    /// (<see cref="float.MinValue"/> where there is none) and <paramref name="water"/> the water's surface there, if any.
    /// </summary>
    public static void Pieces(in OpenAir air, Func<float, float, float> ground, Func<float, float, float?> water,
        List<WeatherPiece> lit, List<WeatherPiece> dots, List<WeatherPiece> glow, IReadOnlyList<Vector3>? chimneys = null,
        Func<float, float, bool>? grassy = null)
    {
        lit.Clear();
        dots.Clear();
        glow.Clear();
        float open = 1f - Math.Clamp(air.CaveShare, 0f, 1f);
        if (open <= 0.01f) return;
        // A fire is lit whatever falls: the chimneys smoke at every hour and in every weather
        if (chimneys != null) ChimneySmoke(air, open, chimneys, dots);
        // Nothing else lives in falling weather
        if (OpenWeatherFx.CountOf(air.Weather) > 0) return;
        float day = ByDay(air.Hour) * open, night = ByNight(air.Hour) * open;
        if (day > 0.01f)
        {
            if (air.Flowers) Butterflies(air, day, ground, water, grassy, lit);
            Birds(air, day, ground, lit);
            if (air.Flowers) SeedsOnTheWind(air, day, ground, dots);
        }
        if (night > 0.01f && !air.Winter) Fireflies(air, night, ground, water, grassy, glow);
        // Never more than the most: the nearest squares come last, so what is cut is the first found, far to the north-west
        if (lit.Count + dots.Count > MostPieces) lit.RemoveRange(0, Math.Min(lit.Count, lit.Count + dots.Count - MostPieces));
        if (lit.Count + dots.Count + glow.Count > MostPieces) glow.RemoveRange(0, Math.Min(glow.Count, lit.Count + dots.Count + glow.Count - MostPieces));
    }

    /// <summary>
    /// The ground under a square's own spot as a plane (its height there and its lean east and south, from three
    /// columns two metres apart), or null where the sky meets no ground, the ground is under water or it leans more
    /// than <see cref="Steepest"/>.
    /// </summary>
    private static (float Height, float East, float South)? Footing(float x, float z, Func<float, float, float> ground, Func<float, float, float?> water)
    {
        float here = ground(x, z);
        if (here <= float.MinValue / 2f) return null;
        if (water(x, z) is { } level && level > here - 0.05f) return null;
        float east = ground(x + 2f, z), south = ground(x, z + 2f);
        if (east <= float.MinValue / 2f || south <= float.MinValue / 2f) return null;
        float dx = (east - here) / 2f, dz = (south - here) / 2f;
        float steepest = MathF.Tan(Steepest * MathF.PI / 180f);
        if (dx * dx + dz * dz > steepest * steepest) return null;
        return (here, dx, dz);
    }

    /// <summary>How near the camera a thing is kept whichever way it looks, and how far off its way along the ground a thing may stand (its cosine, squared).</summary>
    public const float KeptNear = 12f, FlockKeptNear = 40f, FacedCosSquared = 0.117f;

    /// <summary>
    /// Whether the camera could be looking at a spot: within 70° of the way it looks along the ground, or within
    /// <paramref name="slack"/> of it. An air that names no way to look (a test's, a tool's) faces everything.
    /// </summary>
    public static bool Faces(in OpenAir air, float x, float z, float slack = KeptNear)
    {
        float fx = air.Forward.X, fz = air.Forward.Z, along2 = fx * fx + fz * fz;
        // (looking straight down it faces all round it)
        if (along2 < 0.04f) return true;
        float dx = x - air.Eye.X, dz = z - air.Eye.Z, far2 = dx * dx + dz * dz;
        if (far2 <= slack * slack) return true;
        float along = dx * fx + dz * fz;
        return along > 0f && along * along >= FacedCosSquared * far2 * along2;
    }

    private static Color Faded(Color c, float share) => new(c.R, c.G, c.B, (byte)Math.Clamp(c.A * share, 0f, 255f));

    private static float Shown(float distance, float reach, float fade) => Smooth((reach - distance) / fade);

    // ------------------------------------------------------------------ butterflies

    private static void Butterflies(in OpenAir air, float day, Func<float, float, float> ground, Func<float, float, float?> water,
        Func<float, float, bool>? grassy, List<WeatherPiece> into)
    {
        int x0 = (int)MathF.Floor((air.Eye.X - ButterflyReach) / ButterflySquare), x1 = (int)MathF.Floor((air.Eye.X + ButterflyReach) / ButterflySquare);
        int z0 = (int)MathF.Floor((air.Eye.Z - ButterflyReach) / ButterflySquare), z1 = (int)MathF.Floor((air.Eye.Z + ButterflyReach) / ButterflySquare);
        for (int cz = z0; cz <= z1; cz++)
            for (int cx = x0; cx <= x1; cx++)
            {
                uint h = SplitMix.Mix(0xB5297A4Du, (uint)cx, (uint)cz);
                // One square in two
                if ((h & 0xFF) >= 128) continue;
                float sx = (cx + 0.2f + 0.6f * Unit(h, 8)) * ButterflySquare, sz = (cz + 0.2f + 0.6f * Unit(h, 16)) * ButterflySquare;
                float away = MathF.Sqrt((sx - air.Eye.X) * (sx - air.Eye.X) + (sz - air.Eye.Z) * (sz - air.Eye.Z));
                float shown = Shown(away, ButterflyReach, ButterflyFade) * day;
                if (shown <= 0.01f) continue;
                if (!Faces(air, sx, sz) || (grassy != null && !grassy(sx, sz))) continue;
                if (Footing(sx, sz, ground, water) is not { } foot) continue;
                var colour = Faded(Wings[(int)((h >> 24) % (uint)Wings.Length)], shown);
                int count = 2 + (int)((h >> 20) % 3);
                for (int k = 0; k < count; k++)
                {
                    uint g = SplitMix.Mix(h, (uint)k, 0x51u);
                    float radius = 0.6f + 0.7f * Unit(g, 0);
                    // Round its loop every nine to sixteen seconds, either way
                    double rate = (0.4 + 0.3 * Unit(g, 8)) * ((g & 0x10000u) != 0 ? 1 : -1);
                    float turn = Turned(air.Time, rate, Unit(g, 17) * MathF.Tau);
                    float wobble = 1f + 0.3f * MathF.Sin(turn * 2f + k);
                    float dx = radius * wobble * MathF.Cos(turn), dz = radius * wobble * MathF.Sin(turn);
                    float up = 0.5f + 1.0f * Unit(g, 24) + 0.18f * MathF.Sin(Turned(air.Time, 1.9, k * 2.1f));
                    var at = new Vector3(sx + dx, foot.Height + foot.East * dx + foot.South * dz + up, sz + dz);
                    // Too near, its flat wings would be sheets of paper: it comes in from four metres to eight
                    float near = Smooth((Vector3.Distance(at, air.Eye) - ButterflyNearest) / ButterflyNearest);
                    if (near <= 0.01f) continue;
                    var own = Faded(colour, near);
                    // The way it flies is along its loop; its wings beat across that
                    var heading = Vector3.Normalize(new Vector3(-MathF.Sin(turn), 0f, MathF.Cos(turn)) * (rate < 0 ? -1f : 1f));
                    var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, heading));
                    float beat = MathF.Sin(Turned(air.Time, Math.PI * 2 * 8, k * 1.7f + Unit(g, 4) * 6f)) * (70f * MathF.PI / 180f);
                    var lift = Vector3.UnitY * MathF.Sin(beat);
                    float reach = MathF.Cos(beat);
                    into.Add(new WeatherPiece(at, at + (side * reach + lift) * 0.15f, 0.07f, own, 0.14f));
                    into.Add(new WeatherPiece(at, at + (-side * reach + lift) * 0.15f, 0.07f, own, 0.14f));
                }
            }
    }

    // ------------------------------------------------------------------ birds

    private static void Birds(in OpenAir air, float day, Func<float, float, float> ground, List<WeatherPiece> into)
    {
        int x0 = (int)MathF.Floor((air.Eye.X - BirdReach) / BirdSquare), x1 = (int)MathF.Floor((air.Eye.X + BirdReach) / BirdSquare);
        int z0 = (int)MathF.Floor((air.Eye.Z - BirdReach) / BirdSquare), z1 = (int)MathF.Floor((air.Eye.Z + BirdReach) / BirdSquare);
        for (int cz = z0; cz <= z1; cz++)
            for (int cx = x0; cx <= x1; cx++)
            {
                uint h = SplitMix.Mix(0x68E31DA4u, (uint)cx, (uint)cz);
                // One square in two
                if ((h & 1u) != 0) continue;
                float sx = (cx + 0.25f + 0.5f * Unit(h, 8)) * BirdSquare, sz = (cz + 0.25f + 0.5f * Unit(h, 16)) * BirdSquare;
                float radius = 30f + 25f * Unit(h, 4);
                float way = (h & 2u) != 0 ? 1f : -1f;
                // Nine metres a second round a circle of that radius
                double rate = 9.0 / radius * way;
                float lead = Turned(air.Time, rate, Unit(h, 12) * MathF.Tau);
                // (where its leader is now, not its square's spot: the loop is up to 110 m across)
                if (!Faces(air, sx + radius * MathF.Cos(lead), sz + radius * MathF.Sin(lead), FlockKeptNear)) continue;
                // Its height is the ground under its square's own spot and more, kept round the whole loop
                float under = ground(sx, sz);
                if (under <= float.MinValue / 2f) continue;
                float height = under + 48f + 32f * Unit(h, 24);
                int count = 3 + (int)((h >> 20) % 4);
                for (int k = 0; k < count; k++)
                {
                    // A "V": each bird 2.2 m behind and 1.6 m out from the one ahead, by turns to either side
                    int rank = (k + 1) / 2;
                    float out_ = rank * 1.6f * (k % 2 == 0 ? 1f : -1f);
                    float r = radius + out_;
                    float turn = lead - way * rank * 2.2f / radius;
                    var at = new Vector3(sx + r * MathF.Cos(turn), height + 0.4f * MathF.Sin(Turned(air.Time, 0.7, k * 1.3f)), sz + r * MathF.Sin(turn));
                    float away = Vector3.Distance(at, air.Eye);
                    float shown = Shown(away, BirdReach, BirdFade) * day;
                    if (shown <= 0.01f) continue;
                    var colour = Faded(Bird, shown);
                    var heading = new Vector3(-MathF.Sin(turn), 0f, MathF.Cos(turn)) * way;
                    var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, heading));
                    // Four seconds of beating, twice a second through 35°, then three with the wings held 6° up
                    double cycle = (air.Time + k * 0.37 + Unit(h, 2) * 7.0) % 7.0;
                    float beat = (cycle < 4.0 ? MathF.Sin((float)(cycle * Math.PI * 4)) * 35f : 6f) * MathF.PI / 180f;
                    var lift = Vector3.UnitY * MathF.Sin(beat);
                    float reach = MathF.Cos(beat);
                    into.Add(new WeatherPiece(at + heading * 0.25f, at - heading * 0.25f, 0.14f, colour, 0.06f));
                    into.Add(new WeatherPiece(at, at + (side * reach + lift) * 0.9f, 0.26f, colour, 0.05f));
                    into.Add(new WeatherPiece(at, at + (-side * reach + lift) * 0.9f, 0.26f, colour, 0.05f));
                }
            }
    }

    // ------------------------------------------------------------------ seeds on the wind

    private static float Rand(int i, int salt) => GroundBaker.Rand01(i, salt, 613);

    private static float Round(float value, float middle, float span)
    {
        float low = middle - span / 2f;
        float t = (value - low) % span;
        if (t < 0) t += span;
        return low + t;
    }

    private static void SeedsOnTheWind(in OpenAir air, float day, Func<float, float, float> ground, List<WeatherPiece> into)
    {
        var colour = Faded(Seed, day);
        for (int i = 0; i < Seeds; i++)
        {
            double t = air.Time + Rand(i, 4) * 20.0;
            float speed = 0.8f + 0.4f * Rand(i, 3);
            float x = (float)((Rand(i, 0) * SeedsAcross + 0.6 * speed * t) % SeedsAcross);
            float z = (float)((Rand(i, 2) * SeedsAcross + 0.15 * speed * t) % SeedsAcross);
            float y = Rand(i, 1) * SeedsTall + 0.3f * MathF.Sin(Turned(t, 0.5, i));
            x += 0.4f * MathF.Sin(Turned(t, 0.8, i * 1.3f));
            z += 0.4f * MathF.Cos(Turned(t, 0.6, i * 0.7f));
            var at = new Vector3(Round(x, air.Eye.X, SeedsAcross), Round(y, air.Eye.Y + 2f, SeedsTall), Round(z, air.Eye.Z, SeedsAcross));
            if (Vector3.DistanceSquared(at, air.Eye) < SeedsNearest * SeedsNearest) continue;
            if (!Faces(air, at.X, at.Z, 4f)) continue;
            if (at.Y < ground(at.X, at.Z) + 0.05f) continue;
            into.Add(new WeatherPiece(at + Vector3.UnitY * 0.0225f, at - Vector3.UnitY * 0.0225f, 0.045f, colour));
        }
    }

    // ------------------------------------------------------------------ chimney smoke

    [ThreadStatic] private static List<(float Away, Vector3 Top)>? nearest;

    private static void ChimneySmoke(in OpenAir air, float open, IReadOnlyList<Vector3> chimneys, List<WeatherPiece> into)
    {
        var near = nearest ??= new();
        near.Clear();
        foreach (var top in chimneys)
        {
            float away = Vector3.Distance(top, air.Eye);
            if (away < SmokeReach && Faces(air, top.X, top.Z)) near.Add((away, top));
        }
        if (near.Count == 0) return;
        near.Sort((a, b) => a.Away != b.Away ? a.Away.CompareTo(b.Away) : a.Top.X != b.Top.X ? a.Top.X.CompareTo(b.Top.X) : a.Top.Z.CompareTo(b.Top.Z));
        int count = Math.Min(near.Count, SmokingChimneys);
        // The furthest first, so the nearer puffs are drawn over them
        for (int c = count - 1; c >= 0; c--)
        {
            var (away, top) = near[c];
            float shown = Shown(away, SmokeReach, 30f) * open;
            // Each chimney's puffs are out of step with every other's, by where it stands
            float phase = (float)(((top.X * 0.37 + top.Z * 0.61) % 1.0 + 1.0) % 1.0) * PuffLife;
            for (int p = 0; p < Puffs; p++)
            {
                float age = (float)((air.Time + phase + p * (PuffLife / Puffs)) % PuffLife);
                float sway = 0.15f * MathF.Sin(age * 1.7f + p * 2.1f);
                var at = top + new Vector3(0.35f * age + sway, 0.1f + 0.9f * age, 0.1f * age + sway * 0.6f);
                float across = 0.5f + (2.0f - 0.5f) * (age / PuffLife);
                float strength = Smooth(age / 0.6f) * (1f - age / PuffLife) * shown;
                if (strength <= 0.01f) continue;
                into.Add(new WeatherPiece(at + Vector3.UnitY * across * 0.5f, at - Vector3.UnitY * across * 0.5f, across, Faded(Smoke, strength)));
            }
        }
    }

    // ------------------------------------------------------------------ fireflies

    private static void Fireflies(in OpenAir air, float night, Func<float, float, float> ground, Func<float, float, float?> water,
        Func<float, float, bool>? grassy, List<WeatherPiece> into)
    {
        int x0 = (int)MathF.Floor((air.Eye.X - FireflyReach) / FireflySquare), x1 = (int)MathF.Floor((air.Eye.X + FireflyReach) / FireflySquare);
        int z0 = (int)MathF.Floor((air.Eye.Z - FireflyReach) / FireflySquare), z1 = (int)MathF.Floor((air.Eye.Z + FireflyReach) / FireflySquare);
        for (int cz = z0; cz <= z1; cz++)
            for (int cx = x0; cx <= x1; cx++)
            {
                uint h = SplitMix.Mix(0x1B56C4E9u, (uint)cx, (uint)cz);
                if ((h & 0xFF) >= 128) continue;
                float sx = (cx + 0.2f + 0.6f * Unit(h, 8)) * FireflySquare, sz = (cz + 0.2f + 0.6f * Unit(h, 16)) * FireflySquare;
                float away = MathF.Sqrt((sx - air.Eye.X) * (sx - air.Eye.X) + (sz - air.Eye.Z) * (sz - air.Eye.Z));
                float shown = Shown(away, FireflyReach, FireflyFade) * night;
                if (shown <= 0.01f) continue;
                if (!Faces(air, sx, sz) || (grassy != null && !grassy(sx, sz))) continue;
                if (Footing(sx, sz, ground, water) is not { } foot) continue;
                int count = 4 + (int)((h >> 24) % 4);
                for (int k = 0; k < count; k++)
                {
                    uint g = SplitMix.Mix(h, (uint)k, 0x77u);
                    // On for 1.2 s of every 2.4 to 3.6 s, three tenths of a second coming on and going off
                    double period = 2.4 + 1.2 * Unit(g, 0);
                    double into_ = (air.Time + Unit(g, 8) * period) % period;
                    float lightUp = Smooth((float)(into_ / 0.3)) * (1f - Smooth((float)((into_ - 0.9) / 0.3)));
                    if (lightUp <= 0.02f) continue;
                    float radius = 0.4f + 0.5f * Unit(g, 16);
                    double rate = (0.25 + 0.25 * Unit(g, 24)) * ((g & 0x8u) != 0 ? 1 : -1);
                    float turn = Turned(air.Time, rate, k * 1.9f);
                    float dx = radius * MathF.Cos(turn) + 1.2f * (Unit(g, 4) - 0.5f) * 2f, dz = radius * MathF.Sin(turn * 1.3f) + 1.2f * (Unit(g, 12) - 0.5f) * 2f;
                    float up = 0.3f + 1.0f * Unit(g, 20) + 0.1f * MathF.Sin(Turned(air.Time, 0.9, k));
                    var at = new Vector3(sx + dx, foot.Height + foot.East * dx + foot.South * dz + up, sz + dz);
                    if (Vector3.DistanceSquared(at, air.Eye) < Nearest * Nearest) continue;
                    float strength = shown * lightUp;
                    // The light itself, and a halo a fifth as strong (each a round dot that fades to its rim: the renderer's)
                    into.Add(new WeatherPiece(at + Vector3.UnitY * 0.035f, at - Vector3.UnitY * 0.035f, 0.07f, Faded(Firefly, strength)));
                    into.Add(new WeatherPiece(at + Vector3.UnitY * 0.16f, at - Vector3.UnitY * 0.16f, 0.32f, Faded(Firefly, strength / 5f)));
                }
            }
    }
}
