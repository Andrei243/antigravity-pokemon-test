using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A small Pokémon about its business on the picture: where it is, which it is, how it stands, and the ground under it.</summary>
internal readonly record struct Critter(Vector3 At, string Species, int Facing, int Frame, bool Moving, float Floor);

/// <summary>
/// Small Pokémon at their business (style guide, "Livelier land"): here and there a few of a species of the region that
/// lives on that ground stand about, hopping a step now and then, and are off as someone comes near: birds into the air, the
/// rest at a run. The picture's alone: they are never spoken to, met, in the way or saved, and where they are is a hash of
/// the land, never <c>Dice</c>. All this keeps is who has been startled, and that is forgotten with the place. GPU-free.
/// </summary>
internal sealed class FieldCritters
{
    /// <summary>One group at most to a stretch of land this many tiles wide and deep, on about half of them.</summary>
    public const int Wide = 13, Deep = 11;
    public const float Share = 0.55f;

    /// <summary>How near someone comes before they are off, how long a bird is in sight after that and a runner, and when a group may be back.</summary>
    public const float StartleTiles = 3.1f, FlightSeconds = 1.7f, RunSeconds = 0.75f, BackAfter = 25f, BackBeyond = 15f;

    private enum Home { None, Green, City, Beach, Snow, Marsh }

    /// <summary>A species that stands about somewhere, whether it flies off, and its colour on the wing.</summary>
    internal readonly record struct Kin(string Species, bool Flies = false, uint Wing = 0xB09C8C);

    private sealed record Folk(Kin[] Day, Kin[] Night, Kin[] City, Kin[] Beach, Kin[] Snow, Kin[] Marsh, string[] Fish);

    private static readonly Kin Starly = new("Starly", true, 0xB4A8A2), Wingull = new("Wingull", true, 0xF2F6FC), Pidgey = new("Pidgey", true, 0xDCB284),
        Hoothoot = new("Hoothoot", true, 0xC09468), Taillow = new("Taillow", true, 0x7488D0), Pidove = new("Pidove", true, 0xB0B4BE);

    // Who lives where, region by region: each in its own region's Pokédex
    private static readonly Dictionary<string, Folk> Regions = new(StringComparer.OrdinalIgnoreCase)
    {
        ["Sinnoh"] = new(new[] { Starly, new("Bidoof"), Starly, new("Buneary") }, new Kin[] { Hoothoot, new("Kricketot") }, new[] { Starly }, new[] { Wingull, new("Shellos") },
            new Kin[] { new("Swinub"), new("Snover") }, new Kin[] { new("Wooper") }, new[] { "Magikarp", "Finneon" }),
        ["Kanto"] = new(new[] { Pidgey, new("Rattata"), Pidgey, new("Jigglypuff") }, new Kin[] { new("Oddish"), new("Rattata") }, new[] { Pidgey }, new Kin[] { new("Krabby") },
            Array.Empty<Kin>(), new Kin[] { new("Psyduck") }, new[] { "Magikarp", "Goldeen" }),
        ["Johto"] = new(new[] { Pidgey, new("Sentret"), Pidgey, new("Hoppip") }, new Kin[] { Hoothoot }, new[] { Pidgey }, new Kin[] { new("Krabby"), Wingull },
            new Kin[] { new("Swinub") }, new Kin[] { new("Wooper") }, new[] { "Magikarp", "Goldeen" }),
        ["Hoenn"] = new(new[] { Taillow, new("Zigzagoon") }, new Kin[] { new("Poochyena"), new("Oddish") }, new[] { Taillow }, new[] { Wingull },
            Array.Empty<Kin>(), new Kin[] { new("Lotad") }, new[] { "Magikarp", "Goldeen" }),
        ["Unova"] = new(new[] { Pidove, new("Patrat"), Pidove, new("Minccino") }, new Kin[] { new("Purrloin"), new("Patrat") }, new[] { Pidove }, new[] { Wingull },
            new Kin[] { new("Cubchoo") }, new Kin[] { new("Tympole") }, new[] { "Magikarp", "Basculin" })
    };

    /// <summary>Every species that may stand about or leap in a region, for a test to hold against the data.</summary>
    internal static IEnumerable<(string Region, string Species)> Everyone()
    {
        foreach (var (region, folk) in Regions)
        {
            foreach (var kin in new[] { folk.Day, folk.Night, folk.City, folk.Beach, folk.Snow, folk.Marsh }.SelectMany(k => k)) yield return (region, kin.Species);
            foreach (var fish in folk.Fish) yield return (region, fish);
        }
    }

    /// <summary>The fish that leaps in a region, or null where none is known.</summary>
    public static string? FishOf(string region, int pick) => Regions.TryGetValue(region, out var folk) ? folk.Fish[pick % folk.Fish.Length] : null;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static Home HomeOf(TileType type) => type switch
    {
        TileType.Grass or TileType.FlowerGrass or TileType.Path => Home.Green,
        TileType.Paving => Home.City,
        TileType.Sand => Home.Beach,
        TileType.Snow => Home.Snow,
        TileType.Marsh => Home.Marsh,
        _ => Home.None
    };

    private static Kin[] Of(Folk folk, Home home, bool night) => home switch
    {
        Home.Green => night ? folk.Night : folk.Day,
        // (nobody is about in a town after dark, nor on a beach)
        Home.City => night ? Array.Empty<Kin>() : folk.City,
        Home.Beach => night ? Array.Empty<Kin>() : folk.Beach,
        Home.Snow => night ? Array.Empty<Kin>() : folk.Snow,
        Home.Marsh => folk.Marsh,
        _ => Array.Empty<Kin>()
    };

    private sealed record Group(Kin Kin, float X, float Z, (int X, int Z)[] Members);

    private readonly Dictionary<(int X, int Z), Group?> groups = new();
    private readonly Dictionary<(int X, int Z), (double At, float Way)> startled = new();
    private Map? of;
    private bool atNight;

    /// <summary>Forgets who was startled and who stood where: another place, or people moved about by a scene.</summary>
    public void Clear()
    {
        groups.Clear();
        startled.Clear();
        of = null;
    }

    // The group of a stretch of land: its species by the ground it falls on, and a tile to each of them
    private static Group? Settle(Map map, Folk folk, int gx, int gz, bool night)
    {
        if (Rand(gx, gz, 601) > Share) return null;
        for (int attempt = 0; attempt < 4; attempt++)
        {
            int x = gx * Wide + (int)(Rand(gx, gz, 602 + attempt) * Wide), z = gz * Deep + (int)(Rand(gx, gz, 607 + attempt) * Deep);
            if (!Free(map, x, z)) continue;
            var home = HomeOf(map.GetGroundTile(x, z));
            var kin = Of(folk, home, night);
            if (kin.Length == 0) continue;
            var members = new List<(int X, int Z)> { (x, z) };
            int wanted = 2 + (int)(Rand(gx, gz, 612) * 3);
            for (int i = 0; i < 12 && members.Count < wanted; i++)
            {
                int mx = x + (int)(Rand(gx * 7 + i, gz, 613) * 5) - 2, mz = z + (int)(Rand(gx, gz * 7 + i, 614) * 4) - 1;
                if (members.Contains((mx, mz)) || !Free(map, mx, mz) || HomeOf(map.GetGroundTile(mx, mz)) != home || Relief.At(map, mx + 0.5f, mz + 0.5f) != Relief.At(map, x + 0.5f, z + 0.5f)) continue;
                members.Add((mx, mz));
            }
            if (members.Count < 2) continue;
            return new Group(kin[(int)(Rand(gx, gz, 615) * kin.Length)], x + 0.5f, z + 0.5f, members.ToArray());
        }
        return null;
    }

    // Open ground clear of people, signs, doors and whatever stands there
    private static bool Free(Map map, int x, int z)
    {
        if (!map.InBounds(x, z) || !map.IsWalkable(x, z) || map.DeckAt(x, z) != null) return false;
        for (int dz = -1; dz <= 1; dz++)
            for (int dx = -1; dx <= 1; dx++)
                if (map.GetWarpAt(x + dx, z + dz) != null || map.InBounds(x + dx, z + dz) && map.GetGroundTile(x + dx, z + dz) == TileType.Signpost) return false;
        return map.NPCs.Near(x, z, 2).Count == 0;
    }

    private static readonly Direction[] Ways = { Direction.Down, Direction.Left, Direction.Up, Direction.Right };

    /// <summary>
    /// Everyone about round the player at a moment, and the birds on the wing and the dust of whoever has just run
    /// (<paramref name="quads"/>). Nothing in a region with nobody named, indoors, in a cave, or in weather that isn't fair.
    /// </summary>
    public void Gather(in WildMoment at, string region, List<Critter> into, List<WildQuad> quads)
    {
        var map = at.Map;
        if (!Regions.TryGetValue(region, out var folk) || map.IsIndoors || map.IsCave || map.IsVoid || map.IsUnderwater) return;
        if (at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy or FieldWeather.Snow)) return;
        bool night = FieldWildlife.IsNight(at.Hour), arrived = of != map || atNight != night;
        if (arrived) { Clear(); of = map; atNight = night; }

        int x0 = (int)MathF.Floor((at.X - 15) / Wide), x1 = (int)MathF.Floor((at.X + 15) / Wide);
        int z0 = (int)MathF.Floor((at.Z - 12) / Deep), z1 = (int)MathF.Floor((at.Z + 9) / Deep);
        for (int gz = z0; gz <= z1; gz++)
            for (int gx = x0; gx <= x1; gx++)
            {
                var key = (gx, gz);
                if (!groups.TryGetValue(key, out var group))
                {
                    groups[key] = group = Settle(map, folk, gx, gz, night);
                    // Whoever would stand where the player arrives has gone before they come
                    if (group != null && Distance(group, at) < StartleTiles + 1.5f) startled[key] = (at.Now - 100.0, 1f);
                }
                if (group == null) continue;
                float near = Distance(group, at);
                if (startled.TryGetValue(key, out var fled))
                {
                    if (at.Now - fled.At > BackAfter && near > BackBeyond) startled.Remove(key);
                    else { Leaving(at, group, gx, gz, (float)Math.Min(100.0, at.Now - fled.At), fled.Way, into, quads); continue; }
                }
                else if (near < StartleTiles)
                {
                    startled[key] = (at.Now, group.X >= at.X ? 1f : -1f);
                    Leaving(at, group, gx, gz, 0f, group.X >= at.X ? 1f : -1f, into, quads);
                    continue;
                }
                for (int i = 0; i < group.Members.Length; i++)
                {
                    var (x, z, hop, way, moving) = Standing(group, i, gx, gz, at.Now);
                    float floor = at.Ground(x, z);
                    into.Add(new Critter(new Vector3(x, floor + hop, z), group.Kin.Species, CharacterSprites.FacingIndex(Player.YawOf(way)),
                        moving ? 1 : FieldSprites.FrameAt((float)(at.Now % 3600.0) + i * 0.7f), false, floor));
                }
            }

        // A fish out of the water, half over its arc
        foreach (var rise in FieldWildlife.Rises(at))
        {
            if (!rise.Leaps || rise.Age > FieldWildlife.LeapSeconds || FishOf(region, rise.Pick) is not { } fish) continue;
            float u = rise.Age / FieldWildlife.LeapSeconds, way = rise.West ? -1f : 1f, x = rise.X + way * FieldWildlife.LeapLength * u;
            float water = at.Ground(x, rise.Z), up = FieldWildlife.LeapHeight * 4f * u * (1f - u);
            into.Add(new Critter(new Vector3(x, water + up - 0.35f, rise.Z), fish, CharacterSprites.FacingIndex(Player.YawOf(rise.West ? Direction.Left : Direction.Right)), u < 0.5f ? 0 : 1, false, float.NaN));
        }
    }

    // How near the player is to the nearest of them
    private static float Distance(Group group, in WildMoment at)
    {
        float best = float.MaxValue;
        foreach (var (x, z) in group.Members) best = MathF.Min(best, MathF.Max(MathF.Abs(x + 0.5f - at.X), MathF.Abs(z + 0.5f - at.Z)));
        return best;
    }

    /// <summary>
    /// Where one of a group stands: now and then it hops to another spot within two fifths of a tile of its own, looking
    /// the way it goes, and looks about between.
    /// </summary>
    private static (float X, float Z, float Hop, Direction Way, bool Moving) Standing(Group group, int i, int gx, int gz, double now)
    {
        const double slot = 1.7;
        int own = gx * 577 + gz * 31 + i;
        double clock = now / slot + Rand(own, i, 621);
        int n = (int)(Math.Floor(clock) % 1000000);
        bool Hops(int k) => Rand(k, own, 622) < 0.4f;
        (float X, float Z) Spot(int k)
        {
            // The spot it last hopped to, looked for no more than a few slots back
            for (int b = 0; b < 8; b++) if (Hops(k - b)) return ((Rand(k - b, own, 623) - 0.5f) * 0.8f, (Rand(k - b, own, 624) - 0.5f) * 0.7f);
            return (0f, 0f);
        }
        var (bx, bz) = Spot(n);
        float x = group.Members[i].X + 0.5f + bx, z = group.Members[i].Z + 0.5f + bz;
        var look = Ways[(int)(Rand(n, own, 625) * 4)];
        if (!Hops(n)) return (x, z, 0f, look, false);
        var (ax, az) = Spot(n - 1);
        float t = (float)((clock - Math.Floor(clock)) * slot) / 0.24f;
        if (t >= 1f) return (x, z, 0f, look, false);
        var way = MathF.Abs(bx - ax) > MathF.Abs(bz - az) ? bx > ax ? Direction.Right : Direction.Left : bz > az ? Direction.Down : Direction.Up;
        return (x + (ax - bx) * (1f - t), z + (az - bz) * (1f - t), 0.16f * 4f * t * (1f - t), way, true);
    }

    // The moments after they were startled: each a beat after the last
    private static void Leaving(in WildMoment at, Group group, int gx, int gz, float age, float way, List<Critter> into, List<WildQuad> quads)
    {
        if (age > FlightSeconds + 0.6f) return;
        for (int i = 0; i < group.Members.Length; i++)
        {
            float t = age - 0.03f - 0.07f * i;
            var (x, z, _, _, _) = Standing(group, i, gx, gz, at.Now);
            float floor = at.Ground(x, z);
            int facing = CharacterSprites.FacingIndex(Player.YawOf(way > 0f ? Direction.Right : Direction.Left));
            if (t <= 0f) { into.Add(new Critter(new Vector3(x, floor, z), group.Kin.Species, facing, 1, false, floor)); continue; }
            if (group.Kin.Flies)
            {
                if (t > FlightSeconds) continue;
                // Up and away, faster and faster, beating hard
                float fx = x + way * (1.6f * t + 3.4f * t * t), fz = z - (0.5f + 0.25f * i) * t, up = 0.25f + 1.9f * t + 0.7f * t * t;
                uint c = group.Kin.Wing;
                var tint = new Color((int)(c >> 16 & 255), (int)(c >> 8 & 255), (int)(c & 255), 255);
                if (t < 0.1f) { into.Add(new Critter(new Vector3(x, floor + 0.3f * t / 0.1f, z), group.Kin.Species, facing, 1, false, floor)); continue; }
                int wing = (int)((t * 15f + i) % 4f);
                quads.Add(new WildQuad(new Vector3(fx, floor + up - 0.45f, fz), WildlifeArt.Bird + wing, tint, Mirrored: way < 0f));
                float sx = fx + up * 0.75f, sz = fz - up * 0.52f;
                quads.Add(new WildQuad(new Vector3(sx, at.Ground(sx, sz) + 0.03f, sz), WildlifeArt.Bird + wing, new Color(26, 34, 70, 84), Flat: true, Mirrored: way < 0f));
                continue;
            }
            // At a run, and gone in a puff of dust
            if (t < RunSeconds)
            {
                float rx = x + way * 5.5f * t, rz = z - 0.6f * t * (i % 2 == 0 ? 1f : -1f);
                int tx = (int)MathF.Floor(rx), tz = (int)MathF.Floor(rz);
                if (at.Map.InBounds(tx, tz) && !at.Map.IsSolid(tx, tz))
                {
                    float under = at.Ground(rx, rz), hop = 0.12f * MathF.Abs(MathF.Sin(t * 18f));
                    into.Add(new Critter(new Vector3(rx, under + hop, rz), group.Kin.Species, facing, (int)(t * 12f) % 2, false, under));
                    if ((int)(t * 10f) % 3 == 0) quads.Add(new WildQuad(new Vector3(rx - way * 0.4f, under, rz), WildlifeArt.Puff, new Color(222, 212, 186, 190)));
                }
            }
            else if (t < RunSeconds + 0.3f)
            {
                float rx = x + way * 5.5f * RunSeconds, rz = z - 0.6f * RunSeconds * (i % 2 == 0 ? 1f : -1f);
                quads.Add(new WildQuad(new Vector3(rx, at.Ground(rx, rz), rz), WildlifeArt.Puff + (t < RunSeconds + 0.13f ? 0 : 1), new Color(222, 212, 186, t < RunSeconds + 0.2f ? 230 : 120)));
            }
        }
    }
}
