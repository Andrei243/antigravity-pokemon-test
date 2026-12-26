using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What moves in the air of the grid regions' rooms (style guide, "Rooms", "The air of a room"): dust in the light under a
/// house's windows, and in a Gym the breath of its own type, with the lights that play over its floor. As
/// <see cref="FieldWildlife"/>, a pure function of the field's clock and the place. GPU-free.
/// </summary>
internal static class RoomLife
{
    private static Color Rgb(int r, int g, int b, int a = 255) => new(r, g, b, a);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>Whether a room has any of this: one of the grid regions', lit, and no palace of its own art.</summary>
    public static bool Lives(Map map) => map.IsIndoors && !map.IsDark && !RoomInTheRound.Is(map) && !PalaceArt.IsPalace(map.Hall);

    /// <summary>The colour a type's Gym is lit in.</summary>
    public static Color LightOf(PokemonType? type) => type switch
    {
        PokemonType.Fire => Rgb(255, 128, 56), PokemonType.Water => Rgb(90, 170, 255), PokemonType.Grass => Rgb(150, 236, 110), PokemonType.Electric => Rgb(255, 226, 96),
        PokemonType.Ice => Rgb(170, 226, 255), PokemonType.Psychic => Rgb(240, 130, 226), PokemonType.Ghost => Rgb(150, 100, 236), PokemonType.Poison => Rgb(200, 96, 226),
        PokemonType.Dragon => Rgb(110, 120, 255), PokemonType.Dark => Rgb(130, 110, 170), PokemonType.Fairy => Rgb(255, 170, 214), PokemonType.Fighting => Rgb(255, 150, 104),
        PokemonType.Bug => Rgb(196, 230, 96), PokemonType.Flying => Rgb(176, 216, 255), PokemonType.Ground => Rgb(236, 190, 120), PokemonType.Rock => Rgb(230, 206, 170),
        PokemonType.Steel => Rgb(196, 214, 236), _ => Rgb(255, 238, 200)
    };

    public static void Quads(in WildMoment at, List<WildQuad> into)
    {
        if (!Lives(at.Map)) return;
        if (at.Map.Interior == InteriorStyle.Gym && at.Map.ArenaType is { } type) Breath(at, type, into);
        else if (at.Map.Interior == InteriorStyle.House) HallAir(at, HouseLooks.Of(at.Map)?.Name, into);
        else if (HouseLooks.Of(at.Map) is { } look) HallAir(at, look.Name, into);
    }

    // The air of a house by its look, or of a great hall (style guide, "Rooms", "Great halls")
    private static void HallAir(in WildMoment at, string? look, List<WildQuad> into)
    {
        switch (look)
        {
            case "Gloom": Wisps(at, Rgb(168, 140, 236), 7, into); break;
            // Sparks off the machines and steam that rises between them
            case "Works":
                Breath(at, PokemonType.Electric, into);
                Rising(at, 5, WildlifeArt.Mist, Rgb(236, 242, 246, 70), 0.3f, 1.9f, into);
                break;
            case "Tides": Rising(at, 6, WildlifeArt.Mist, Rgb(214, 234, 248, 60), 0.26f, 1.7f, into); break;
            case "Hideout": Falling(at, 12, WildlifeArt.Mote, Rgb(236, 150, 130, 130), 0.07f, 0.25f, into); break;
            case "Arcade": Breath(at, PokemonType.Fairy, into); break;
            default: WindowDust(at, into); break;
        }
    }

    // A piece of the air over a room's own floor, or null where there is none under it
    private static (float X, float Z, float Floor)? Over(in WildMoment at, int i, int salt, double driftX, double driftZ)
    {
        const float wide = 26f, deep = 18f;
        var (x, z) = FieldWildlife.Anchored(at, Rand(i, 1, salt) * wide + driftX, Rand(i, 2, salt) * deep + driftZ, wide, deep);
        int tx = (int)MathF.Floor(x), tz = (int)MathF.Floor(z);
        var (left, back) = at.Map.RoomCorner();
        if (tx < left || tz < back || tx >= at.Map.Width - 1 || tz >= at.Map.Height - 1 || at.Map.GetGroundTile(tx, tz) is TileType.Wall or TileType.Void) return null;
        return (x, z, at.Ground(x, z));
    }

    private static void Breath(in WildMoment at, PokemonType type, List<WildQuad> into)
    {
        float clock = (float)(at.Now % 3600.0);
        var light = LightOf(type);
        switch (type)
        {
            case PokemonType.Electric:
                // Sparks that jump and are gone: each place has one a little under every two seconds
                for (int i = 0; i < 14; i++)
                {
                    double beat = at.Now / 1.7 + Rand(i, 3, 921);
                    int n = (int)(Math.Floor(beat) % 100000);
                    float t = (float)(beat - Math.Floor(beat)) * 1.7f;
                    if (t > 0.22f || Rand(n, i, 922) > 0.7f || Over(at, n * 17 + i, 923, 0, 0) is not { } spot) continue;
                    into.Add(new WildQuad(new Vector3(spot.X, spot.Floor + 0.1f + 1.1f * Rand(n, i, 924), spot.Z), WildlifeArt.Bolt + (t < 0.11f ? 0 : 1), Rgb(255, 255, 255), Mirrored: Rand(n, i, 925) < 0.5f, Glows: true));
                }
                break;
            case PokemonType.Water:
                Rising(at, 16, WildlifeArt.Bubble, Rgb(214, 240, 255, 190), 0.42f, 2.3f, into);
                break;
            case PokemonType.Poison:
                Rising(at, 14, WildlifeArt.Bubble, Rgb(214, 130, 240, 200), 0.34f, 1.8f, into);
                break;
            case PokemonType.Fire:
                Rising(at, 20, WildlifeArt.Mote, Rgb(255, 150, 60), 0.6f, 2.4f, into, glows: true);
                break;
            case PokemonType.Dragon:
                Rising(at, 16, WildlifeArt.Mote, Rgb(130, 140, 255), 0.4f, 2.4f, into, glows: true);
                break;
            case PokemonType.Ice:
                Falling(at, 24, WildlifeArt.Flake, Rgb(236, 246, 255, 235), 0.34f, 0.25f, into);
                break;
            case PokemonType.Grass or PokemonType.Bug:
                Falling(at, 10, WildlifeArt.Leaf, type == PokemonType.Bug ? Rgb(200, 206, 96) : Rgb(150, 208, 104), 0.3f, 0.5f, into, frames: 2);
                Falling(at, 8, WildlifeArt.Mote, Rgb(255, 240, 170, 150), 0.1f, 0.3f, into);
                break;
            case PokemonType.Flying:
                Falling(at, 12, WildlifeArt.Feather, Rgb(250, 252, 255), 0.24f, 0.8f, into, frames: 1);
                break;
            case PokemonType.Fairy or PokemonType.Psychic:
                for (int i = 0; i < 16; i++)
                {
                    if (Over(at, i, 931, at.Now * 0.08, 0) is not { } spot) continue;
                    float pulse = MathF.Max(0f, MathF.Sin(clock * 1.3f + i * 1.9f));
                    if (pulse < 0.05f) continue;
                    into.Add(new WildQuad(new Vector3(spot.X, spot.Floor + 0.2f + 1.6f * Rand(i, 4, 931) + 0.12f * MathF.Sin(clock * 0.8f + i), spot.Z), WildlifeArt.Spark, new Color(light.R, light.G, light.B, (byte)(200f * pulse)), Glows: true));
                }
                break;
            case PokemonType.Ghost or PokemonType.Dark:
                Wisps(at, light, 9, into);
                break;
            default:
                Falling(at, 14, WildlifeArt.Mote, new Color(light.R, light.G, light.B, (byte)130), 0.08f, 0.2f, into);
                break;
        }
    }

    private static void Rising(in WildMoment at, int count, int cell, Color tint, float pace, float high, List<WildQuad> into, bool glows = false)
    {
        float clock = (float)(at.Now % 3600.0);
        for (int i = 0; i < count; i++)
        {
            float rise = (float)((Rand(i, 3, 941) + at.Now * pace / high) % 1.0);
            int round = (int)(Math.Floor(Rand(i, 3, 941) + at.Now * pace / high) % 10000);
            if (Over(at, i + round * 31, 942, 0, 0) is not { } spot) continue;
            float show = MathF.Sin(rise * MathF.PI);
            into.Add(new WildQuad(new Vector3(spot.X + 0.12f * MathF.Sin(clock * 2f + i * 1.7f), spot.Floor + rise * high - (cell == WildlifeArt.Bubble ? 0f : 0f), spot.Z), cell, tint with { A = (byte)(tint.A * show) }, Glows: glows));
        }
    }

    private static void Falling(in WildMoment at, int count, int cell, Color tint, float pace, float sway, List<WildQuad> into, int frames = 1)
    {
        float clock = (float)(at.Now % 3600.0);
        const float high = 2.6f;
        for (int i = 0; i < count; i++)
        {
            double fall = Rand(i, 3, 951) + at.Now * pace / high;
            float t = (float)(fall - Math.Floor(fall));
            int round = (int)(Math.Floor(fall) % 10000);
            if (Over(at, i + round * 37, 952, 0, 0) is not { } spot) continue;
            float show = MathF.Min(1f, MathF.Min(t, 1f - t) * 7f);
            into.Add(new WildQuad(new Vector3(spot.X + sway * MathF.Sin(clock * 1.1f + i * 2.3f), spot.Floor + high * (1f - t), spot.Z), cell + (frames > 1 ? (int)((clock * 2f + i) % frames) : 0), tint with { A = (byte)(tint.A * show) }, Mirrored: i % 2 == 0));
        }
    }

    // Pale lights that wander low over the floor of a haunted place, swelling and going out
    private static void Wisps(in WildMoment at, Color light, int count, List<WildQuad> into)
    {
        float clock = (float)(at.Now % 3600.0);
        for (int i = 0; i < count; i++)
        {
            if (Over(at, i, 961, at.Now * (0.1 + 0.08 * Rand(i, 5, 961)), 1.4 * Math.Sin(at.Now * 0.21 + i)) is not { } spot) continue;
            float swell = 0.5f + 0.5f * MathF.Sin(clock * 0.7f + i * 2.4f), y = spot.Floor + 0.35f + 0.5f * Rand(i, 4, 961) + 0.15f * MathF.Sin(clock * 1.2f + i);
            if (swell < 0.08f) continue;
            into.Add(new WildQuad(new Vector3(spot.X, y, spot.Z), WildlifeArt.Halo, new Color(light.R, light.G, light.B, (byte)(150f * swell)), Glows: true));
            into.Add(new WildQuad(new Vector3(spot.X, y, spot.Z + 0.01f), WildlifeArt.Mote, Rgb(246, 240, 255, (int)(235f * swell)), Glows: true));
        }
    }

    // Dust turning in the daylight that falls through a window
    private static void WindowDust(in WildMoment at, List<WildQuad> into)
    {
        if (at.Hour is < 6.5f or >= 18.5f) return;
        var map = at.Map;
        var (_, back) = map.RoomCorner();
        void Under(float x, float width, int seed, in WildMoment now, List<WildQuad> list)
        {
            for (int i = 0; i < 5; i++)
            {
                float t = (float)((Rand(seed, i, 971) + now.Now * 0.035) % 1.0), down = 1.9f * t;
                // The light leans east as it falls (MapScene.AddInterior's patch on the floor)
                float px = x + width * (0.15f + 0.7f * Rand(seed, i, 972)) + 0.7f * t + 0.08f * MathF.Sin((float)(now.Now % 3600.0) * 0.6f + i * 2f), pz = back + 0.15f + 1.9f * t * (0.4f + 0.6f * Rand(seed, i, 973));
                into.Add(new WildQuad(new Vector3(px, now.Ground(px, pz) + 1.9f - down, pz), WildlifeArt.Mote, Rgb(255, 240, 200, (int)(190f * MathF.Sin(t * MathF.PI)))));
            }
        }
        foreach (var p in map.Props)
            if (p.Type == PropType.Window && MathF.Abs(p.X - at.X) < FieldWildlife.ReachX) Under(p.X, p.Width, p.X, at, into);
        if (HouseLooks.Of(map) is { } look)
            foreach (var (what, x, width) in HouseLooks.OnTheWalls(map, look))
                if (what == HouseLooks.Hung.Window && MathF.Abs(x - at.X) < FieldWildlife.ReachX) Under(x, width, x, at, into);
    }

    // ------------------------------------------------------------------ a Gym's lights

    /// <summary>One of a Gym's lights: where its pool lies, how wide it is, and where it hangs.</summary>
    internal readonly record struct Spot(float X, float Z, float Wide, float FromX);

    /// <summary>
    /// The lights that play over a Gym's floor, three of them on slow loops of their own round its court (or its middle); none in
    /// a room with no type, one whose puzzle is its light, or with Reduce Motion on, where they stand still.
    /// </summary>
    public static void Spots(Map map, double now, List<Spot> into)
    {
        if (!Lives(map) || map.Interior != InteriorStyle.Gym || map.ArenaType == null || map.Puzzle is { }) return;
        var (left, back) = map.RoomCorner();
        float cx = (left + map.Width - 1) / 2f, cz = (back + map.Height - 1) / 2f, rx = (map.Width - 1 - left) * 0.32f, rz = (map.Height - 1 - back) * 0.3f;
        if (PublicFloors.CourtOf(map) is { } court) (cx, cz, rx, rz) = (court.X + court.Width / 2f, court.Y + court.Height / 2f, court.Width * 0.36f, court.Height * 0.32f);
        rx = MathF.Min(rx, 5f); rz = MathF.Min(rz, 3.6f);
        double t = Core.Accessibility.ReduceMotion ? 0.0 : now;
        for (int i = 0; i < 3; i++)
        {
            double turn = t * (0.31 + 0.07 * i) + i * 2.1;
            into.Add(new Spot(cx + rx * (float)Math.Sin(turn), cz + rz * (float)Math.Sin(turn * 1.7 + i), 1.35f, cx + (i - 1) * 2.4f));
        }
    }
}
