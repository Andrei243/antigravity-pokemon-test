using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The zones of an open map's water (plan 32 · OW7's water zones; rulings, "Wild Pokémon that swim in the open maps"),
/// GPU-free, on the lab's pond: its Pokémon come out afloat by the rules of any zone and never leave the water, whatever
/// chases or frightens them; they heed only a body afloat and are met only by one in the water. Then every water zone the
/// regions have, on its own baked water.
/// </summary>
public class OpenWorldWaterTests
{
    private const int T = OpenClock.TicksPerSecond;

    /// <summary>The lab's pond as a zone of the water (the lab's own files have none).</summary>
    internal static OpenZone Pond(params OpenSlot[] slots) => new("pond_water", "lab_meadow",
        new (int, int)[] { (28_000, -50_000), (52_000, -50_000), (52_000, -26_000), (28_000, -26_000) }, -1_500, 0,
        slots.Length > 0 ? slots : new[] { new OpenSlot("Magikarp", 5, 9, 1) }, 6, 3) { Water = true };

    private static (OpenMap Map, OpenZone Zone) Lab(params OpenSlot[] slots)
    {
        var map = OpenWorldPeopleTests.LabWithPeople();
        var zone = Pond(slots);
        map.Add(zone);
        return (map, zone);
    }

    private static OpenPos On(OpenMap map, double x, double z) =>
        OpenPos.FromMetres(x, map.Ground.Footing(x, z, 20, -20, walkableOnly: true)!.Value.Y, z);

    /// <summary>The swum water nearest a place, in metres, within three of it.</summary>
    internal static OpenPos In(OpenMap map, double x, double z)
    {
        for (int r = 0; r <= 12; r++)
            for (int k = -r; k <= r; k++)
                for (int i = -r; i <= r; i++)
                    if (Math.Max(Math.Abs(i), Math.Abs(k)) == r && OpenWildField.Afloat(map, null, OpenPos.Millimetres(x + i * 0.25), OpenPos.Millimetres(z + k * 0.25)) is { } at) return at;
        throw new InvalidOperationException($"no swum water near {x}, {z}");
    }

    private static readonly Held<OpenMap> Kitakami = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Paldea)!).Single(m => m.Name == "Kitakami"));

    /// <summary>The lake of Wistful Fields' own zone with one row of the test's (the lab's pond is four metres of swum water, too small for a chase).</summary>
    private static (OpenMap Map, OpenZone Zone) Lake(string species)
    {
        var map = Kitakami.Value;
        return (map, map.Zones.Single(z => z.Name == "wistful_lake") with { Slots = new[] { new OpenSlot(species, 20, 20, 1) } });
    }

    private static void Tick(OpenField field, int ticks, Action? after = null, OpenInput? input = null)
    {
        for (int i = 0; i < ticks; i++)
        {
            field.Player.Step(field.Map, input ?? OpenInput.None, field.Grants);
            field.StepTheRest();
            after?.Invoke();
        }
    }

    /// <summary>Every swimmer is over water deep enough, its place and its feet the water's.</summary>
    private static void AssertAfloat(OpenField field)
    {
        foreach (var w in field.Wild.All.Where(w => w.Swims))
        {
            double x = w.Pos.MetresX, z = w.Pos.MetresZ;
            Assert.True(field.Map.Ground.WaterAt(x, z) is not null, $"{w} is out of the water");
            double surface = field.Map.Ground.WaterAt(x, z)!.Value;
            double bed = field.Map.Ground.Footing(x, z, surface, double.NegativeInfinity)!.Value.Y;
            Assert.True(surface - bed >= OpenWildField.ShallowsAt - 0.002, $"{w} is in {surface - bed:0.00} m of water");
            Assert.True(w.Pos.Y < OpenPos.Millimetres(surface), $"{w} stands over the water");
        }
    }

    [Fact]
    public void AWaterZonesPokemonComeOutAfloatAndNeverLeaveTheWaterTheSameEveryRun()
    {
        List<string> Watch()
        {
            var (map, zone) = Lab();
            // On the bank south of the pond, facing away from it
            var field = new OpenField(map, On(map, 40, -20), OpenYaw.South);
            var seen = new List<string>();
            var known = new HashSet<int>();
            Tick(field, 90 * T, () =>
            {
                AssertAfloat(field);
                Assert.True(field.Wild.All.Count(w => w.Zone == zone) <= OpenWildField.TargetOf(zone));
                foreach (var w in field.Wild.All.Where(w => w.Swims))
                    if (known.Add(w.Id))
                        Assert.InRange(w.Home.GroundDistanceSquared(field.Player.Pos), (long)OpenWildField.SpawnNear * OpenWildField.SpawnNear, (long)OpenWildField.SpawnFar * OpenWildField.SpawnFar);
                seen.Add(string.Join(";", field.Wild.All));
            });
            Assert.Equal(OpenWildField.TargetOf(zone), field.Wild.All.Count(w => w.Zone == zone));
            // They swim about
            Assert.Contains(field.Wild.All, w => w.Swims && w.Pos.GroundDistanceSquared(w.Home) > 1_000_000);
            return seen;
        }
        Assert.Equal(Watch(), Watch());
    }

    [Theory]
    [InlineData("Gyarados", OpenWildMood.Charging)]
    [InlineData("Wooloo", OpenWildMood.Watching)]
    public void ASwimmerHeedsOnlyABodyAfloatAndLetsGoAsItLands(string species, OpenWildMood mood)
    {
        var (map, zone) = Lake(species);
        using var reading = new Reading();
        var bank = On(map, -110, 43);
        var field = new OpenField(map, bank, OpenYaw.North);
        // Some metres off the bank, facing the player there: it pays them no heed
        var wild = field.Wild.Put(map, zone, zone.Slots[0], 20, In(map, -110, 34), OpenYaw.South);
        Tick(field, 4 * T, () => { AssertAfloat(field); Assert.Equal(OpenWildMood.Roaming, wild.Mood); });
        Assert.Equal(-1, wild.NoticedAt);
        // In the water with it: a Gyarados charges into them, a curious one comes and watches
        var water = In(map, -110, 23);
        field.Player.Place(water, OpenYaw.South);
        wild.Body.Face(OpenTriangles.YawOf(water.X - wild.Pos.X, water.Z - wild.Pos.Z));
        bool did = false, met = false;
        Tick(field, 25 * T, () =>
        {
            AssertAfloat(field);
            did |= wild.Mood == mood;
            met |= wild.Pos.GroundDistanceSquared(field.Player.Pos) <= (long)OpenWildField.TouchReach * OpenWildField.TouchReach;
        });
        Assert.Equal(OpenStance.Swimming, field.Player.Body.Stance);
        Assert.True(did, $"{species} never came to {mood}: {wild}");
        Assert.Equal(mood == OpenWildMood.Charging, met);
        // Out on the bank again it lets go at the next tick
        field.Player.Place(bank, OpenYaw.South);
        Tick(field, 2);
        Assert.Equal(OpenWildMood.Roaming, wild.Mood);
    }

    [Fact]
    public void AShySwimmerFleesOverTheWaterAlone()
    {
        var (map, zone) = Lake("Starly");
        using var reading = new Reading();
        var field = new OpenField(map, In(map, -110, 22), OpenYaw.South);
        var wild = field.Wild.Put(map, zone, zone.Slots[0], 5, In(map, -110, 26), OpenYaw.North);
        bool fled = false;
        long farthest = 0;
        Tick(field, 15 * T, () =>
        {
            AssertAfloat(field);
            fled |= wild.Mood == OpenWildMood.Fleeing && wild.Walk != null;
            farthest = Math.Max(farthest, wild.Pos.GroundDistanceSquared(field.Player.Pos));
        });
        Assert.True(fled);
        Assert.True(farthest > 5_000L * 5_000, $"it got {Math.Sqrt(farthest)} mm away at most");
    }

    /// <summary>The regions' maps are everybody's: held while one is read.</summary>
    private sealed class Reading : IDisposable
    {
        public Reading() => System.Threading.Monitor.Enter(OpenRegions.Reading);
        public void Dispose() => System.Threading.Monitor.Exit(OpenRegions.Reading);
    }

    [Fact]
    public void ASwimmerIsMetOnlyByABodyInTheWater()
    {
        var (map, zone) = Lab();
        var field = new OpenField(map, On(map, 40, -20), OpenYaw.South);
        var at = In(map, 40, -38);
        var wild = field.Wild.Put(map, zone, zone.Slots[0], 5, at, OpenYaw.South);
        Assert.Null(field.Wild.Touching(at));
        Assert.Same(wild, field.Wild.Touching(at, inWater: true));
        Assert.True(OpenBattleGround.InWater(map, at, swimming: true));
        Assert.False(OpenBattleGround.InWater(map, On(map, 40, -20), swimming: false));
        // One of the land is met either way
        var bidoof = field.Wild.Put(map, map.Zones.Single(z => z.Name == "south_meadow"), new OpenSlot("Bidoof", 3, 3, 1), 3, On(map, 24, 22), OpenYaw.South);
        Assert.Same(bidoof, field.Wild.Touching(bidoof.Pos));
    }

    [Fact]
    public void NothingSwimsOutOrHeedsAnyoneWhileAScriptHasTheField()
    {
        var (map, zone) = Lab(new OpenSlot("Gyarados", 20, 20, 1));
        var field = new OpenField(map, In(map, 40, -38), OpenYaw.South) { WildMayAct = false };
        Tick(field, 30 * T);
        Assert.Empty(field.Wild.All);
        var wild = field.Wild.Put(map, zone, zone.Slots[0], 20, In(map, 41, -37), OpenYaw.North);
        Tick(field, 5 * T);
        Assert.Equal((OpenWildMood.Roaming, -1L, In(map, 41, -37)), (wild.Mood, wild.NoticedAt, wild.Pos));
    }

    [Fact]
    public void AWaterZoneIsReadStrictlyAndHasNoRustlingGrass()
    {
        const string Zone = """{ "zones": [ { "name": "z", "water": true, "polygon": [[0,0],[1,0],[1,1]], "slots": [ { "species": "Magikarp", "minLevel": 2, "maxLevel": 3 } ]EXTRA } ] }""";
        Assert.True(OpenPlaceFiles.Read(Zone.Replace("EXTRA", ""), "places/x.json").Zones.Single().Water);
        var e = Assert.Throws<InvalidDataException>(() => OpenPlaceFiles.Read(
            Zone.Replace("EXTRA", """, "rustle": [ { "species": "Bidoof", "minLevel": 2, "maxLevel": 3 } ]"""), "places/x.json"));
        Assert.Contains("rustle", e.Message);
    }

    [Fact]
    public void TheContentCheckWantsSwumWaterInAWaterZone()
    {
        var region = ContentCheck.GameContent.ReadOpenRegion(OpenWorldBakeTests.LabFolder, "lab", new List<ContentCheck.Finding>());
        var (map, _) = Lab();
        // The same on the dry meadow
        map.Add(Pond() with { Name = "dry_water", Polygon = new (int, int)[] { (8_000, 14_000), (40_000, 14_000), (40_000, 30_000), (8_000, 30_000) }, MinY = -5_000, MaxY = 5_000 });
        var house = OpenWorldPlacesTests.LabHouse();
        var found = new List<ContentCheck.Finding>();
        ContentCheck.OpenWorlds.CheckRegion(region with { Maps = new[] { map } }, n => n == house.Name ? house : null,
            ScriptLibrary.FromSources(("lab_cave", "script Cavern\n end\n"), ("common", "")), null, found);
        Assert.DoesNotContain(found, f => f.Name == "pond_water");
        Assert.Contains(found, f => f.Name == "dry_water" && f.What.Contains("swum", StringComparison.Ordinal));
    }

    [Fact]
    public void ASmallSwimmerShowsOverTheWaterAsALargeOneDoes()
    {
        // (style guide, "Open world": two fifths under, and never deeper than the player's own feet)
        Assert.Equal(0.36f, OpenFigures.Draught(0.9f), 3);
        Assert.Equal(1.1f, OpenFigures.Draught(3.5f), 3);
        foreach (float height in new[] { 0.35f, 0.9f, 2f, 3.5f }) Assert.True(OpenFigures.Draught(height) < height * 0.5f);
    }

    [Theory]
    [InlineData("Carpathia", "Carpathia", 7)]
    [InlineData("Paldea", "Kitakami", 4)]
    [InlineData("Paldea", "Paldea", 7)]
    [InlineData("Paldea", "Terarium", 3)]
    [InlineData("Galar", "Galar", 6)]
    [InlineData("Galar", "IsleOfArmor", 7)]
    [InlineData("Galar", "CrownTundra", 3)]
    public void EveryWaterZoneOfTheRegionsHasWaterItsPokemonComeOutIn(string region, string mapName, int least)
    {
        var map = OpenRegions.Load(RegionDatabase.Get(region)!).Single(m => m.Name == mapName);
        var zones = map.Zones.Where(z => z.Water).ToList();
        Assert.True(zones.Count >= least, $"{zones.Count} water zones");
        lock (OpenRegions.Reading)
            foreach (var zone in zones)
            {
                Assert.All(zone.Slots, s => Assert.True(PokemonDatabase.Get(s.Species) != null || PokemonDatabase.SpeciesOfForm(s.Species) != null, s.Species));
                int minX = zone.Polygon.Min(p => p.X), maxX = zone.Polygon.Max(p => p.X), minZ = zone.Polygon.Min(p => p.Z), maxZ = zone.Polygon.Max(p => p.Z);
                var swum = new List<OpenPos>();
                int columns = 0;
                for (int z = minZ + 500; z < maxZ; z += 2_000)
                    for (int x = minX + 500; x < maxX; x += 2_000)
                    {
                        columns++;
                        if (OpenWildField.Afloat(map, zone, x, z) is { } at) swum.Add(at);
                    }
                // A good share of what the zone draws its places from is water, so somebody comes out
                Assert.True(swum.Count >= 20 && swum.Count * 12 >= columns, $"{zone.Name}: {swum.Count} of {columns} columns are swum");
                // A minute afloat in it, at its farthest corner from its middle
                var middle = swum[swum.Count / 2];
                var field = new OpenField(map, swum.OrderByDescending(p => p.GroundDistanceSquared(middle)).First(p => p.GroundDistanceSquared(middle) < 30_000L * 30_000), 0) { Grants = MovementGrants.Swim };
                field.Player.Body.Face((OpenTriangles.YawOf(middle.X - field.Player.Pos.X, middle.Z - field.Player.Pos.Z) + OpenYaw.Turn / 2) % OpenYaw.Turn);
                bool came = false;
                Tick(field, 60 * T, () =>
                {
                    AssertAfloat(field);
                    came |= field.Wild.All.Any(w => w.Zone == zone);
                });
                Assert.True(came, $"nobody came out in {zone.Name}");
                // And it is fished from dry land somewhere (rulings, "Fishing in the open maps")
                if (zone.Fishing.Count > 0) Assert.True(FishedFrom(map, zone, swum) != null, $"no line cast from dry land comes down in {zone.Name}");
            }
    }

    /// <summary>A dry walkable place within a cast of a zone's water that a line cast from comes down in it, and the way to face; null where there is none.</summary>
    private static (OpenPos At, int Yaw)? FishedFrom(OpenMap map, OpenZone zone, List<OpenPos> swum)
    {
        foreach (var water in swum)
            for (int way = 0; way < 8; way++)
                for (double off = 1.5; off <= OpenFishing.Reach; off += 1)
                {
                    double x = water.MetresX - Math.Sin(way * Math.PI / 4) * off, z = water.MetresZ - Math.Cos(way * Math.PI / 4) * off;
                    double surface = map.Ground.WaterAt(water.MetresX, water.MetresZ)!.Value;
                    if (map.Ground.Footing(x, z, surface + OpenFishing.Drop, surface - 0.2, walkableOnly: true) is not { } ground) continue;
                    if (map.Ground.WaterAt(x, z) is { } wet && wet > ground.Y) continue;
                    var at = OpenPos.FromMetres(x, ground.Y, z);
                    if (OpenFishing.Cast(map, at, way * OpenYaw.Turn / 8)?.Zone == zone) return (at, way * OpenYaw.Turn / 8);
                }
        return null;
    }

    [Fact]
    public void ALineIsCastOffPescarusasQuayOverItsOwnEdge()
    {
        var map = OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single(m => m.Name == "Carpathia");
        lock (OpenRegions.Reading)
            Assert.Equal("pescarusa_sea", OpenFishing.Cast(map, OpenPos.FromMetres(1479.6, 4, 884), OpenYaw.East)?.Zone?.Name);
    }

    [Fact]
    public void TheAreaPageShowsAWaterZonesSpeciesAsMetSwimming()
    {
        var delfinel = Habitats.For("carpathia")!.Of("Delfinel");
        Assert.NotEmpty(delfinel);
        Assert.All(delfinel, h => Assert.Equal(HabitatWays.Surfing, h.Ways));
    }
}
