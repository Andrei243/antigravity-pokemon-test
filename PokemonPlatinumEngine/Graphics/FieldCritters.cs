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

    /// <summary>How low a swimmer lies in the water, in tiles of its height.</summary>
    public const float SwimSunk = 0.55f;

    private enum Home { None, Green, City, Beach, Snow, Marsh, Cave }

    /// <summary>A species that stands about somewhere, whether it flies off, and its colour on the wing.</summary>
    internal readonly record struct Kin(string Species, bool Flies = false, uint Wing = 0xB09C8C);

    private sealed record Folk(Kin[] Day, Kin[] Night, Kin[] City, Kin[] Beach, Kin[] Snow, Kin[] Marsh, string[] Fish, string[] Swim)
    {
        /// <summary>The cats and dogs of its towns after dark.</summary>
        public Kin[] Strays { get; init; } = Array.Empty<Kin>();

        /// <summary>Who drifts by overhead, and from which hour to which.</summary>
        public (string Species, float From, float Until)? Floats { get; init; }
    }

    private static readonly Kin Starly = new("Starly", true, 0xB4A8A2), Wingull = new("Wingull", true, 0xF2F6FC), Pidgey = new("Pidgey", true, 0xDCB284),
        Hoothoot = new("Hoothoot", true, 0xC09468), Taillow = new("Taillow", true, 0x7488D0), Pidove = new("Pidove", true, 0xB0B4BE),
        Fletchling = new("Fletchling", true, 0xE08A62), Pikipek = new("Pikipek", true, 0x8C94A4);

    // Who lives where, region by region: each in its own region's Pokédex
    private static readonly Dictionary<string, Folk> Regions = new(StringComparer.OrdinalIgnoreCase)
    {
        ["Sinnoh"] = new(new[] { Starly, new("Bidoof"), Starly, new("Buneary") }, new Kin[] { Hoothoot, new("Kricketot") }, new[] { Starly }, new[] { Wingull, new("Shellos") },
            new Kin[] { new("Swinub"), new("Snover") }, new Kin[] { new("Wooper") }, new[] { "Magikarp", "Finneon" }, new[] { "Tentacool", "Buizel", "Mantyke", "Remoraid" }) { Strays = new Kin[] { new("Glameow"), new("Stunky") }, Floats = ("Drifloon", 16.5f, 22f) },
        ["Kanto"] = new(new[] { Pidgey, new("Rattata"), Pidgey, new("Jigglypuff") }, new Kin[] { new("Oddish"), new("Rattata") }, new[] { Pidgey }, new Kin[] { new("Krabby") },
            Array.Empty<Kin>(), new Kin[] { new("Psyduck") }, new[] { "Magikarp", "Goldeen" }, new[] { "Tentacool", "Horsea", "Seel", "Staryu" }) { Strays = new Kin[] { new("Meowth"), new("Growlithe") }, Floats = ("Butterfree", 9f, 17f) },
        ["Johto"] = new(new[] { Pidgey, new("Sentret"), Pidgey, new("Hoppip") }, new Kin[] { Hoothoot }, new[] { Pidgey }, new Kin[] { new("Krabby"), Wingull },
            new Kin[] { new("Swinub") }, new Kin[] { new("Wooper") }, new[] { "Magikarp", "Goldeen" }, new[] { "Tentacool", "Chinchou", "Mantyke", "Horsea" }) { Strays = new Kin[] { new("Meowth"), new("Houndour") }, Floats = ("Hoppip", 8f, 17.5f) },
        ["Hoenn"] = new(new[] { Taillow, new("Zigzagoon") }, new Kin[] { new("Poochyena"), new("Oddish") }, new[] { Taillow }, new[] { Wingull },
            Array.Empty<Kin>(), new Kin[] { new("Lotad") }, new[] { "Magikarp", "Goldeen" }, new[] { "Wailmer", "Tentacool", "Spheal", "Luvdisc" }) { Strays = new Kin[] { new("Skitty"), new("Electrike") }, Floats = ("Swablu", 8f, 18f) },
        ["Unova"] = new(new[] { Pidove, new("Patrat"), Pidove, new("Minccino") }, new Kin[] { new("Purrloin"), new("Patrat") }, new[] { Pidove }, new[] { Wingull },
            new Kin[] { new("Cubchoo") }, new Kin[] { new("Tympole") }, new[] { "Magikarp", "Basculin" }, new[] { "Ducklett", "Frillish", "Alomomola" }) { Strays = new Kin[] { new("Purrloin"), new("Lillipup") }, Floats = ("Emolga", 8f, 18f) },
        ["Kalos"] = new(new[] { Fletchling, new("Bunnelby"), Fletchling, new("Skiddo") }, new Kin[] { Hoothoot, new("Espurr") }, new[] { Fletchling }, new[] { Wingull, new("Dwebble") },
            new Kin[] { new("Snover"), new("Cubchoo") }, new Kin[] { new("Goomy"), new("Quagsire") }, new[] { "Magikarp", "Goldeen" }, new[] { "Skrelp", "Mantyke", "Staryu", "Luvdisc" }) { Strays = new Kin[] { new("Espurr"), new("Furfrou") }, Floats = ("Flabébé", 8f, 18f) },
        ["Alola"] = new(new[] { Pikipek, new("Yungoos"), Pikipek, new("Bounsweet") }, new Kin[] { Hoothoot, new("Morelull") }, new[] { Pikipek }, new[] { Wingull, new("Crabrawler"), new("Sandygast") },
            new Kin[] { new("Snorunt"), new("Vanillite") }, new Kin[] { new("Psyduck") }, new[] { "Magikarp", "Wishiwashi" }, new[] { "Finneon", "Tentacool", "Mareanie", "Luvdisc" }) { Strays = new Kin[] { new("Rockruff"), new("Growlithe") }, Floats = ("Comfey", 8f, 18f) }
    };

    // Who stands about in a region's caves, by what the cave is cut into; a kind not named has the plain stone's
    private static readonly Dictionary<string, Dictionary<CaveKind, Kin[]>> Caves = new(StringComparer.OrdinalIgnoreCase)
    {
        ["Sinnoh"] = Dwell((CaveKind.Stone, "Geodude Bronzor"), (CaveKind.Earth, "Geodude Machop"), (CaveKind.Crystal, "Cleffa Chingling Geodude"), (CaveKind.Ice, "Swinub Snorunt"),
            (CaveKind.Sea, "Wooper Shellos"), (CaveKind.Fire, "Magby Geodude"), (CaveKind.Hall, "Machop Gible"), (CaveKind.Ruin, "Unown Bronzor")),
        ["Kanto"] = Dwell((CaveKind.Stone, "Geodude Cubone"), (CaveKind.Earth, "Diglett Sandshrew"), (CaveKind.Crystal, "Clefairy Paras"), (CaveKind.Ice, "Seel Swinub"),
            (CaveKind.Sea, "Psyduck Krabby"), (CaveKind.Fire, "Slugma Geodude"), (CaveKind.Hall, "Machop Cubone"), (CaveKind.Moss, "Paras"), (CaveKind.Ruin, "Unown")),
        ["Johto"] = Dwell((CaveKind.Stone, "Geodude Dunsparce Teddiursa"), (CaveKind.Earth, "Geodude Diglett"), (CaveKind.Crystal, "Clefairy Teddiursa"), (CaveKind.Ice, "Swinub"),
            (CaveKind.Sea, "Krabby Slowpoke Wooper"), (CaveKind.Fire, "Slugma"), (CaveKind.Hall, "Geodude Sandshrew"), (CaveKind.Moss, "Sandshrew Paras"), (CaveKind.Ruin, "Unown"), (CaveKind.Timber, "Gastly Rattata")),
        ["Hoenn"] = Dwell((CaveKind.Stone, "Makuhita Aron Sableye"), (CaveKind.Earth, "Whismur"), (CaveKind.Crystal, "Solrock Lunatone"), (CaveKind.Ice, "Spheal Snorunt"),
            (CaveKind.Sea, "Corphish Spheal"), (CaveKind.Fire, "Slugma Numel"), (CaveKind.Hall, "Aron Whismur Makuhita"), (CaveKind.Ruin, "Baltoy Sandshrew")),
        ["Unova"] = Dwell((CaveKind.Stone, "Roggenrola Timburr"), (CaveKind.Earth, "Drilbur Roggenrola"), (CaveKind.Crystal, "Joltik Ferroseed"), (CaveKind.Ice, "Cubchoo Vanillite"),
            (CaveKind.Sea, "Tympole Dwebble"), (CaveKind.Fire, "Roggenrola Dwebble"), (CaveKind.Moss, "Axew Roggenrola"), (CaveKind.Ruin, "Yamask Sandile")),
        ["Kalos"] = Dwell((CaveKind.Stone, "Roggenrola Makuhita"), (CaveKind.Earth, "Whismur Geodude"), (CaveKind.Crystal, "Carbink"), (CaveKind.Ice, "Bergmite Cubchoo"),
            (CaveKind.Sea, "Dwebble"), (CaveKind.Fire, "Solrock Geodude"), (CaveKind.Hall, "Whismur Axew"), (CaveKind.Moss, "Axew Ferroseed"), (CaveKind.Ruin, "Honedge Lunatone")),
        ["Alola"] = Dwell((CaveKind.Stone, "Roggenrola Sableye"), (CaveKind.Earth, "Diglett Geodude"), (CaveKind.Crystal, "Carbink"), (CaveKind.Ice, "Snorunt"),
            (CaveKind.Sea, "Psyduck Dewpider"), (CaveKind.Fire, "Cubone Geodude"), (CaveKind.Hall, "Roggenrola Carbink"), (CaveKind.Moss, "Morelull Fomantis"), (CaveKind.Ruin, "Mimikyu Gastly"))
    };

    private static Dictionary<CaveKind, Kin[]> Dwell(params (CaveKind Kind, string Species)[] who) =>
        who.ToDictionary(w => w.Kind, w => w.Species.Split(' ').Select(name => new Kin(name)).ToArray());

    /// <summary>Every species that may stand about or leap in a region, for a test to hold against the data.</summary>
    internal static IEnumerable<(string Region, string Species)> Everyone()
    {
        foreach (var (region, folk) in Regions)
        {
            foreach (var kin in new[] { folk.Day, folk.Night, folk.City, folk.Beach, folk.Snow, folk.Marsh, folk.Strays }.SelectMany(k => k)) yield return (region, kin.Species);
            if (folk.Floats is { } floats) yield return (region, floats.Species);
            foreach (var fish in folk.Fish.Concat(folk.Swim)) yield return (region, fish);
            foreach (var kin in Caves[region].Values.SelectMany(k => k)) yield return (region, kin.Species);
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
        TileType.CaveFloor => Home.Cave,
        _ => Home.None
    };

    private static Kin[] Of(Folk folk, Home home, bool night) => home switch
    {
        Home.Green => night ? folk.Night : folk.Day,
        // (nobody is about in a town after dark, nor on a beach)
        // (after dark a town belongs to its strays)
        Home.City => night ? folk.Strays : folk.City,
        Home.Beach => night ? Array.Empty<Kin>() : folk.Beach,
        Home.Snow => night ? Array.Empty<Kin>() : folk.Snow,
        Home.Marsh => folk.Marsh,
        _ => Array.Empty<Kin>()
    };

    private sealed record Group(Kin Kin, float X, float Z, (int X, int Z)[] Members, bool Swims = false);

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
    private static Group? Settle(Map map, Folk folk, Kin[] dwellers, int gx, int gz, bool night)
    {
        if (Rand(gx, gz, 601) > Share) return null;
        for (int attempt = 0; attempt < 4; attempt++)
        {
            int x = gx * Wide + (int)(Rand(gx, gz, 602 + attempt) * Wide), z = gz * Deep + (int)(Rand(gx, gz, 607 + attempt) * Deep);
            if (AllWater(map, x, z))
            {
                // Swimmers, a few tiles apart, where the water is wide
                var school = new List<(int X, int Z)> { (x, z) };
                for (int i = 0; i < 12 && school.Count < 3; i++)
                {
                    int mx = x + (int)(Rand(gx * 7 + i, gz, 613) * 7) - 3, mz = z + (int)(Rand(gx, gz * 7 + i, 614) * 5) - 2;
                    if (school.All(m => Math.Abs(m.X - mx) + Math.Abs(m.Z - mz) >= 2) && AllWater(map, mx, mz)) school.Add((mx, mz));
                }
                return new Group(new Kin(folk.Swim[(int)(Rand(gx, gz, 615) * folk.Swim.Length)]), x + 0.5f, z + 0.5f, school.ToArray(), Swims: true);
            }
            if (!Free(map, x, z)) continue;
            var home = HomeOf(map.GetGroundTile(x, z));
            var kin = home == Home.Cave ? dwellers : map.IsCave ? Array.Empty<Kin>() : Of(folk, home, night);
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

    // Open water with water all round it, nobody near and no deck over it
    private static bool AllWater(Map map, int x, int z)
    {
        if (map.IsCave) return false;
        for (int dz = -1; dz <= 1; dz++)
            for (int dx = -1; dx <= 1; dx++)
                if (!map.InBounds(x + dx, z + dz) || map.GetGroundTile(x + dx, z + dz) != TileType.Water || map.IsSolid(x + dx, z + dz) || map.DeckAt(x + dx, z + dz) != null) return false;
        return map.NPCs.Near(x, z, 2).Count == 0;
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
    /// (<paramref name="quads"/>). Nothing in a region with nobody named, indoors, in a cave that is built, or in weather that isn't fair.
    /// </summary>
    public void Gather(in WildMoment at, string region, List<Critter> into, List<WildQuad> quads)
    {
        var map = at.Map;
        if (!Regions.TryGetValue(region, out var folk) || map.IsIndoors || map.IsVoid || map.IsUnderwater || Overworld.Summit.Is(map)) return;
        var dwellers = Array.Empty<Kin>();
        if (map.IsCave)
        {
            if (map.CaveLook != CaveLook.Rock) return;
            var living = Caves[region];
            dwellers = living.TryGetValue(CaveKinds.Of(map), out var own) ? own : living[CaveKind.Stone];
        }
        else if (at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy or FieldWeather.Snow)) return;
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
                    groups[key] = group = Settle(map, folk, dwellers, gx, gz, night);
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
                if (group.Swims)
                {
                    for (int i = 0; i < group.Members.Length; i++)
                    {
                        // Round and about its own spot on a slow loop, low in the water, a ring behind it now and then
                        double turn = at.Now * (0.22 + 0.1 * Rand(gx * 31 + i, gz, 631)) + Rand(gx, gz * 31 + i, 632) * Math.Tau;
                        float x = group.Members[i].X + 0.5f + 0.75f * (float)Math.Cos(turn), z = group.Members[i].Z + 0.5f + 0.45f * (float)Math.Sin(turn), water = at.Ground(x, z);
                        float going = (float)-Math.Sin(turn), down = (float)Math.Cos(turn);
                        var way = MathF.Abs(going) > MathF.Abs(down) * 0.7f ? going > 0f ? Direction.Right : Direction.Left : down > 0f ? Direction.Down : Direction.Up;
                        into.Add(new Critter(new Vector3(x, water - SwimSunk + 0.04f * MathF.Sin((float)(at.Now % 3600.0) * 2.1f + i), z), group.Kin.Species, CharacterSprites.FacingIndex(Player.YawOf(way)),
                            FieldSprites.FrameAt((float)(at.Now % 3600.0) + i * 0.7f), false, float.NaN));
                        float ring = (float)((at.Now * 0.45 + Rand(gx, gz + i, 633)) % 1.0);
                        if (ring < 0.75f) quads.Add(new WildQuad(new Vector3(x, water + 0.03f, z + 0.06f), WildlifeArt.Ring + (int)(ring * 4f), new Color(218, 240, 255, (int)(170f * (1f - ring))), Flat: true));
                    }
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

    /// <summary>
    /// Someone drifting by overhead (style guide, "Livelier land"): one to three of a region's floaters cross a stretch of
    /// land at their hours in fair weather, three tiles up, swaying, their shadows under them. They keep to the air and heed nobody.
    /// </summary>
    public static void Floaters(in WildMoment at, string region, List<Critter> into, List<WildQuad> quads)
    {
        const int wide = 40, deep = 22;
        const float every = 34f, pace = 1.5f, run = 34f, high = 3.1f;
        if (!Regions.TryGetValue(region, out var folk) || folk.Floats is not { } floats || at.Hour < floats.From || at.Hour >= floats.Until) return;
        if (at.Map.IsCave || at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy) || Core.Accessibility.ReduceMotion) return;
        int cx = (int)MathF.Floor(at.X / wide), cz = (int)MathF.Floor(at.Z / deep);
        for (int z = cz - 1; z <= cz + 1; z++)
            for (int x = cx - 1; x <= cx + 1; x++)
            {
                double clock = at.Now / every + Rand(x, z, 661);
                int n = (int)(Math.Floor(clock) % 100000), key = x * 131 + z;
                float t = (float)((clock - Math.Floor(clock)) * every);
                if (Rand(n, key, 662) > 0.6f || t > run / pace) continue;
                bool west = Rand(n, key, 663) < 0.5f;
                float way = west ? -1f : 1f;
                int many = 1 + (int)(Rand(n, key, 664) * 3);
                for (int i = 0; i < many; i++)
                {
                    float own = Rand(n * 5 + i, key, 665), fx = x * wide + wide / 2f + way * (t * pace - run / 2f - i * 1.6f), fz = z * deep + Rand(n, key, 666) * deep + (i - 1) * 1.3f + 0.5f * MathF.Sin(t * 0.6f + own * 6f);
                    if (MathF.Abs(fx - at.X) > FieldWildlife.ReachX + 2 || fz < at.Z - FieldWildlife.ReachNorth - 3 || fz > at.Z + FieldWildlife.ReachSouth + 5) continue;
                    float ground = at.Ground(at.X, at.Z), up = high + 0.3f * own + 0.22f * MathF.Sin(t * 1.3f + own * 9f);
                    into.Add(new Critter(new Vector3(fx, ground + up, fz), floats.Species, CharacterSprites.FacingIndex(Player.YawOf(west ? Direction.Left : Direction.Right)), FieldSprites.FrameAt(t + own), false, float.NaN));
                    float sx = fx + up * 0.75f, sz = fz - up * 0.52f;
                    quads.Add(new WildQuad(new Vector3(sx, at.Ground(sx, sz) + 0.03f, sz), WildlifeArt.Mist, new Color(22, 30, 62, 110), Flat: true, Size: 0.8f));
                }
            }
    }

    /// <summary>A roof's ridge someone may sit on: its two ends along the picture, how high its top is and how far south it lies, all in the world's tiles.</summary>
    internal readonly record struct Ridge(float West, float East, float Top, float Z);

    /// <summary>
    /// Birds on the ridges of a town's roofs: on one in three of them one to three of the region's own, by day those that stand
    /// about in its streets and after dark whoever flies by night, each looking about and now and then hopping a little way along.
    /// They are out of anyone's reach, so nobody startles them. In heavy weather they are under somebody's eaves.
    /// </summary>
    public static void Perched(in WildMoment at, string region, IReadOnlyList<Ridge> ridges, List<Critter> into)
    {
        if (ridges.Count == 0 || !Regions.TryGetValue(region, out var folk) || at.Weather is not (FieldWeather.Clear or FieldWeather.Cloudy or FieldWeather.Snow)) return;
        bool night = FieldWildlife.IsNight(at.Hour);
        var birds = Array.FindAll(night ? folk.Night : folk.City.Length > 0 ? folk.City : folk.Day, k => k.Flies);
        if (birds.Length == 0) return;
        foreach (var ridge in ridges)
        {
            if (ridge.Z < at.Z - FieldWildlife.ReachNorth - 3 || ridge.Z > at.Z + FieldWildlife.ReachSouth + 4 || ridge.East < at.X - FieldWildlife.ReachX - 1 || ridge.West > at.X + FieldWildlife.ReachX + 1) continue;
            int rx = (int)MathF.Round(ridge.West * 4), rz = (int)MathF.Round(ridge.Z * 4);
            float length = ridge.East - ridge.West;
            if (length < 0.6f || Rand(rx, rz, 671) > (night ? 0.16f : 0.34f)) continue;
            var kin = birds[(int)(Rand(rx, rz, 672) * birds.Length) % birds.Length];
            int many = night ? 1 : Math.Min(1 + (int)(Rand(rx, rz, 673) * 3), (int)(length / 1.1f) + 1);
            for (int i = 0; i < many; i++)
            {
                // Its own stretch of the ridge; every so often a hop to another spot of it
                float from = ridge.West + length * i / many, span = MathF.Max(0f, length / many - 0.7f), stay = 7f + 6f * Rand(rx + i, rz, 674);
                double clock = at.Now / stay + Rand(rx + i, rz, 675);
                int n = (int)(Math.Floor(clock) % 100000);
                float t = (float)(clock - Math.Floor(clock)) * stay, hop = Math.Clamp(t / 0.35f, 0f, 1f);
                float Spot(int turn) => from + 0.35f + span * Rand(rx + i, turn * 7 + rz, 676);
                float was = Spot(n - 1), next = Spot(n), x = was + (next - was) * hop, up = hop < 1f ? 0.18f * MathF.Sin(hop * MathF.PI) : 0f;
                // (it faces the way it hops, then turns to look over the street)
                var facing = t < 1.4f ? (next < was ? Direction.Left : Direction.Right) : Rand(n, rx + i, 677) switch { < 0.55f => Direction.Down, < 0.75f => Direction.Left, _ => Direction.Right };
                into.Add(new Critter(new Vector3(x, ridge.Top + up, ridge.Z), kin.Species, CharacterSprites.FacingIndex(Player.YawOf(facing)), FieldSprites.FrameAt((float)(at.Now % 3600.0) + Rand(rx + i, rz, 678)), hop < 1f, float.NaN));
            }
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
        if (group.Swims)
        {
            // Under with a splash, and rings where it was
            for (int i = 0; i < group.Members.Length; i++)
            {
                float t = age - 0.09f * i, x = group.Members[i].X + 0.5f, z = group.Members[i].Z + 0.5f, water = at.Ground(x, z);
                if (t < 0.3f) into.Add(new Critter(new Vector3(x, water - SwimSunk - MathF.Max(0f, t) * 3.2f, z), group.Kin.Species, CharacterSprites.FacingIndex(Player.YawOf(way > 0f ? Direction.Right : Direction.Left)), 1, false, float.NaN));
                if (t is >= 0.05f and < 0.4f) quads.Add(new WildQuad(new Vector3(x, water, z + 0.05f), WildlifeArt.Splash + (t < 0.2f ? 0 : 1), new Color(236, 246, 255, 255)));
                if (t is >= 0.15f and < 1.4f) quads.Add(new WildQuad(new Vector3(x, water + 0.03f, z), WildlifeArt.Ring + Math.Min(2, (int)((t - 0.15f) / 0.42f)), new Color(214, 238, 255, (int)(210f * (1f - t / 1.4f))), Flat: true));
            }
            return;
        }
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
