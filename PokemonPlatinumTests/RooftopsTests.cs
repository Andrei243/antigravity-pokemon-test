using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The eleventh pass over the grid's regions (style guide, "Buildings", "Rooftops"): what the roofs of its towns carry, and the
/// birds that sit on their ridges.
/// </summary>
public class RooftopsTests
{
    private readonly ITestOutputHelper output;
    public RooftopsTests(ITestOutputHelper output) => this.output = output;

    private static readonly string[] Regions = { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova" };

    private static IEnumerable<(string Region, BuildingInfo B, BuildingStyle Style, Architecture Town, float VS)> Buildings(params string[] regions)
    {
        foreach (string region in regions)
        {
            var map = MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);
            float vs = MapScene.VerticalScaleOf(map);
            foreach (var b in MapStructures.BuildingsOf(map))
            {
                var town = map.ArchitectureAt(b.X0, b.Y0);
                yield return (region, b, BuildingArt.StyleOf(b, town), town, vs);
            }
        }
    }

    private static BuildingTargets Targets(MeshBuilder tiles) => new() { RoofTiles = _ => tiles, PublicLight = new MeshBuilder(), HomeLight = new MeshBuilder() };

    [Fact]
    public void EveryTownsRoofsCarrySomethingAndEveryThingIsSomewhere()
    {
        var seen = new Dictionary<Rooftops.Thing, int>();
        foreach (string region in Regions)
        {
            int bare = 0, all = 0;
            foreach (var (_, b, style, town, vs) in Buildings(region))
            {
                var on = Rooftops.Of(b, style, town, vs);
                // The same every time it is asked
                Assert.Equal(on, Rooftops.Of(b, style, town, vs));
                all++;
                if (on.Count == 0) bare++;
                foreach (var thing in on) seen[thing.What] = seen.GetValueOrDefault(thing.What) + 1;
            }
            output.WriteLine($"{region}: {all} buildings, {bare} with bare roofs");
            Assert.True(bare < all * 0.45f, $"{region}: {bare} of {all} roofs carry nothing");
        }
        output.WriteLine(string.Join(", ", seen.OrderByDescending(s => s.Value).Select(s => $"{s.Key} {s.Value}")));
        foreach (var what in Enum.GetValues<Rooftops.Thing>()) Assert.True(seen.ContainsKey(what), $"no roof carries a {what}");
    }

    [Fact]
    public void WhatStandsOnASlopeStandsWithinItAndOutOfTheSignsWay()
    {
        int dormers = 0;
        foreach (var (region, b, style, town, vs) in Buildings(Regions))
        {
            if (BuildingModels.SlopeOf(b, style, vs) is not { } slope) continue;
            string where = $"{region} {b.X0},{b.Y0} {b.Kind}";
            var on = Rooftops.Of(b, style, town, vs);
            var windows = on.Where(o => o.What is Rooftops.Thing.Dormer or Rooftops.Thing.Skylight).ToList();
            foreach (var w in windows)
            {
                float half = (w.What == Rooftops.Thing.Dormer ? Rooftops.DormerWidth : Rooftops.SkylightWidth) / 2f;
                Assert.True(w.Down <= slope.Length && w.Down >= 12, $"{where}: a {w.What} {w.Down} down a slope of {slope.Length}");
                Assert.True(w.X - half >= slope.West(w.Down) - 0.5f && w.X + half <= slope.East(w.Down) + 0.5f, $"{where}: a {w.What} at {w.X} hangs over the hip");
                foreach (var other in windows.Where(o => o != w && o.Down == w.Down)) Assert.True(MathF.Abs(other.X - w.X) > half * 2, $"{where}: two windows in one place");
                foreach (var chimney in on.Where(o => o.What == Rooftops.Thing.Chimney)) Assert.True(w.Down < slope.Length - 20 || w.X + half <= chimney.X || w.X - half >= chimney.X + 12, $"{where}: a window before the chimney");
                dormers++;
            }
            // Tiles put in new lie on the roof's own: whole tiles from its middle, whole rows from its ridge
            foreach (var p in on.Where(o => o.What is Rooftops.Thing.NewTiles or Rooftops.Thing.OldTiles or Rooftops.Thing.Moss))
            {
                Assert.Equal(0f, MathF.Abs((p.X - Rooftops.PatchWidth / 2f - slope.Middle) % 8f), 0.001f);
                Assert.Equal(0f, p.Down % 16f, 0.001f);
                Assert.True(p.X - Rooftops.PatchWidth / 2f > slope.West(p.Down) && p.X + Rooftops.PatchWidth / 2f < slope.East(p.Down) && p.Down + Rooftops.PatchLength <= slope.Length, $"{where}: tiles past the roof's edge");
            }
        }
        Assert.True(dormers > 300, $"{dormers} windows in the roofs of five regions");
    }

    [Fact]
    public void WhatStandsOnAFlatRoofStandsInsideItsParapet()
    {
        int things = 0;
        foreach (var (region, b, style, town, vs) in Buildings(Regions))
        {
            if (style.Pitched || b.Forecourt) continue;
            var (x0, x1, z0, z1) = Rooftops.Deck(b, style);
            var on = Rooftops.Of(b, style, town, vs);
            foreach (var t in on)
            {
                Assert.True(t.X >= x0 + 12 && t.X <= x1 - 12 && t.Down >= z0 + 6 && t.Down <= z1 - 6, $"{region} {b.X0},{b.Y0} {b.Kind}: a {t.What} at {t.X},{t.Down} of {x0}..{x1}, {z0}..{z1}");
                foreach (var other in on) if (other != t) Assert.True(MathF.Abs(other.X - t.X) > 34 || MathF.Abs(other.Down - t.Down) > 26, $"{region} {b.X0},{b.Y0}: a {t.What} on a {other.What}");
                things++;
            }
        }
        Assert.True(things > 200, $"{things} things on flat roofs");
    }

    [Theory]
    [InlineData(BuildingKind.House, Architecture.Plaster)]
    [InlineData(BuildingKind.House, Architecture.Townhouse)]
    [InlineData(BuildingKind.PokemonCenter, Architecture.Plaster)]
    [InlineData(BuildingKind.Hall, Architecture.Skyline)]
    [InlineData(BuildingKind.Gym, Architecture.Snow)]
    public void TheSlopeIsTheOneTheRoofIsBuiltWith(BuildingKind kind, Architecture town)
    {
        const float vs = 1.94f;
        foreach (var (w, d) in new[] { (4, 3), (7, 5), (12, 8) })
        {
            var b = new BuildingInfo { X0 = 40, Y0 = 60, X1 = 40 + w - 1, Y1 = 60 + d - 1, Kind = kind, TownsRoof = true, Theme = PokemonType.Water };
            b.Doors.Add((40 + w / 2, "Somewhere"));
            var style = BuildingArt.StyleOf(b, town);
            if (BuildingModels.SlopeOf(b, style, vs) is not { } slope) { Assert.False(style.Pitched); continue; }
            var tiles = new MeshBuilder();
            BuildingModels.Add(new KitBuilder(new ArtSheet(), vs), b, style, Targets(tiles));
            var (min, max) = tiles.Bounds();
            const float t = KitBuilder.Texel;
            Assert.Equal(slope.RidgeY * t * vs, max.Y, 0.01f);
            Assert.Equal(slope.EaveY * t * vs, MathF.Max(min.Y, slope.EaveY * t * vs), 0.01f);
            Assert.Equal((b.Y0 + slope.EaveZ * t), max.Z, 0.01f);
            Assert.Equal((b.X0 + slope.X0 * t, b.X0 + slope.X1 * t), (min.X, max.X));
        }
    }

    [Fact]
    public void NothingOnARoofHidesMoreOfTheStreetBehindThanAChimneysSmoke()
    {
        foreach (var (region, b, style, town, vs) in Buildings(Regions))
        {
            var kit = new KitBuilder(new ArtSheet(), vs) { Origin = new Vector3(b.X0, 0f, b.Y0) };
            var tiles = new MeshBuilder();
            Rooftops.Add(kit, b, style, town, _ => tiles);
            if (kit.Solid.VertexCount == 0) continue;
            var (min, max) = kit.Solid.Bounds();
            float roof = (BuildingModels.SlopeOf(b, style, vs)?.RidgeY ?? style.WallHeight) * KitBuilder.Texel * vs;
            Assert.True(max.Y <= roof + 48 * KitBuilder.Texel * vs, $"{region} {b.X0},{b.Y0} {b.Kind}: {(max.Y - roof) / (KitBuilder.Texel * vs):0} rows over its roof");
            Assert.True(min.X >= b.X0 - 0.6f && max.X <= b.X1 + 1.6f && max.Z <= b.Y1 + 1.6f, $"{region} {b.X0},{b.Y0} {b.Kind}: it hangs over its walls, {min.X - b.X0:0.00} to {max.X - b.X1 - 1:0.00} and {max.Z - b.Y1 - 1:0.00} ({string.Join(", ", Rooftops.Of(b, style, town, vs))})");
            // All of it is art of the building's own sheet, and no roof brings more than a couple of thousand corners
            Assert.True(kit.Solid.VertexCount + tiles.VertexCount < 2500, $"{region} {b.X0},{b.Y0} {b.Kind}: {kit.Solid.VertexCount} corners");
        }
    }

    [Fact]
    public void TheArtOfTheRoofsIsCleanPixelArt()
    {
        var painted = new HashSet<string>();
        int moving = 0;
        foreach (var (_, b, style, town, vs) in Buildings(Regions))
        {
            var kit = new KitBuilder(new ArtSheet(), vs);
            Rooftops.Add(kit, b, style, town, _ => new MeshBuilder());
            foreach (var (key, art) in kit.Sheet.Faces)
            {
                if (!painted.Add(key)) continue;
                var (opaque, colours, alone) = WorldModelTests.Cleanliness(art);
                Assert.True(opaque > 0, $"{key} is empty");
                Assert.True(alone <= Math.Max(6, opaque / 50), $"{key}: {alone} of its {opaque} texels stand alone");
                Assert.True(colours <= 40, $"{key}: {colours} colours");
            }
            foreach (var (key, _, frames, rate) in kit.Sheet.Moving)
            {
                if (!painted.Add(key + "/moves")) continue;
                moving++;
                Assert.True(rate is > 0 and <= 12, $"{key} at {rate} frames a second");
                // It does move: no two frames that follow one another are all the same picture through the whole loop
                bool moves = false;
                for (int f = 1; f < frames.Length && !moves; f++)
                    for (int y = 0; y < frames[0].Height && !moves; y++)
                        for (int x = 0; x < frames[0].Width; x++)
                            if (!frames[f].Get(x, y).Equals(frames[0].Get(x, y))) { moves = true; break; }
                Assert.True(moves, $"{key} stands still");
            }
        }
        Assert.True(moving >= 6, $"{moving} faces that move");
    }

    [Fact]
    public void TheWindowsInARoofBurnAsTheHousesOwn()
    {
        int lit = 0;
        foreach (var (_, b, style, town, vs) in Buildings("Kanto"))
        {
            var kit = new KitBuilder(new ArtSheet(), vs);
            Rooftops.Add(kit, b, style, town, _ => new MeshBuilder());
            byte light = BuildingArt.WindowLight(b, style);
            foreach (var (key, art) in kit.Sheet.Faces)
            {
                if (!key.StartsWith("roof.dormer.") && !key.StartsWith("roof.skylight.") || key.StartsWith("roof.dormer.slope")) continue;
                int texels = 0;
                for (int y = 0; y < art.Height; y++) for (int x = 0; x < art.Width; x++) if (art.Get(x, y).A == light) texels++;
                Assert.True(texels > 60, $"{key}: {texels} lit texels");
                lit++;
            }
        }
        Assert.True(lit > 20);
    }

    // ------------------------------------------------------------------ the birds

    private static readonly FieldCritters.Ridge[] Street = Enumerable.Range(0, 60).Select(i => new FieldCritters.Ridge(100 + i % 6 * 4, 103 + i % 6 * 4, 5f, 100 + i / 6 * 1.7f)).ToArray();

    private static List<Critter> Sitting(string region, float hour, double now, FieldWeather weather = FieldWeather.Clear)
    {
        var into = new List<Critter>();
        var map = MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);
        FieldCritters.Perched(new WildMoment(map, 111, 107, hour, weather, now, null, (_, _) => 0f), region, Street, into);
        return into;
    }

    [Fact]
    public void BirdsSitOnTheRidgesAndNowhereElse()
    {
        foreach (string region in Regions)
        {
            var birds = Sitting(region, 11f, 40);
            Assert.True(birds.Count is > 8 and < 90, $"{region}: {birds.Count} birds on {Street.Length} ridges");
            Assert.Equal(birds, Sitting(region, 11f, 40));
            for (double now = 0; now < 40; now += 0.37)
                foreach (var bird in Sitting(region, 11f, now))
                    Assert.Contains(Street, r => r.Z == bird.At.Z && bird.At.X >= r.West && bird.At.X <= r.East + 0.4f && bird.At.Y >= r.Top && bird.At.Y < r.Top + 0.2f);
            foreach (var bird in birds) Assert.NotNull(PokemonDatabase.Get(bird.Species));
        }
    }

    [Fact]
    public void AfterDarkOnlyWhoFliesByNightAndNobodyInTheRain()
    {
        Assert.Empty(Sitting("Kanto", 23f, 10));
        var owls = Sitting("Johto", 23f, 10);
        Assert.NotEmpty(owls);
        Assert.All(owls, o => Assert.Equal("Hoothoot", o.Species));
        Assert.Empty(Sitting("Sinnoh", 11f, 10, FieldWeather.Rain));
    }

    [Fact]
    public void ABirdHopsAlongItsRidgeAndNeverJumps()
    {
        var before = Sitting("Sinnoh", 11f, 100);
        int hopped = 0;
        for (double now = 100 + 1 / 60.0; now < 130; now += 1 / 60.0)
        {
            var after = Sitting("Sinnoh", 11f, now);
            Assert.Equal(before.Count, after.Count);
            for (int i = 0; i < after.Count; i++)
            {
                float step = Vector3.Distance(before[i].At, after[i].At);
                Assert.True(step < 0.35f, $"a bird went {step:0.00} tiles in a sixtieth of a second");
                if (after[i].Moving) hopped++;
            }
            before = after;
        }
        Assert.True(hopped > 20);
    }
}
