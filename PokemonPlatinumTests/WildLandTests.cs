using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Numerics;
using OpenWorldBake;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Data;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The wild land, its waterfalls and its arches (style guide, "Open world", "Wild land", "Waterfalls").</summary>
public class WildLandTests
{
    /// <summary>A cliff twenty metres high north of z = −8, level ground before it.</summary>
    private static float? Cliff(float x, float z) => z < -8f ? 20f : z < -6f ? 20f * (-6f - z) / 2f : 0f;

    [Fact]
    public void AFallRunsFromTheCliffsLipToItsPoolClearOfTheRock()
    {
        var sheet = OpenFalls.Of(Vector3.Zero, 1f, Cliff);
        Assert.NotNull(sheet);
        Assert.InRange(sheet!.Max.Y, 19f, 20.5f);
        Assert.InRange(sheet.Min.Y, -0.1f, 0.2f);
        for (int i = 0; i < sheet.Count; i++)
        {
            var p = sheet.Positions[i];
            // (its own first metre curls over the lip, and the froth lies on the pool)
            if (sheet.Uvs[i].X > 10f || sheet.Uvs[i].Y < 0.5f) continue;
            Assert.True(p.Y > Cliff(p.X, p.Z)!.Value - 0.01f, $"{p} is inside the rock");
        }
    }

    [Fact]
    public void NoCliffNoFall() => Assert.Null(OpenFalls.Of(Vector3.Zero, 1f, (_, _) => 0f));

    [Fact]
    public void EveryFallOfTheRegionsFindsItsCliff()
    {
        foreach (string region in new[] { "Paldea", "Galar" })
        {
            var map = OpenRegions.Load(RegionDatabase.Get(region)!)[0];
            var falls = map.AirSpots.Where(a => a.Kind == OpenAirKind.Waterfall).ToList();
            Assert.True(falls.Count >= 5, $"{region}: {falls.Count}");
            foreach (var f in falls)
            {
                var sheet = OpenFalls.Of(new Vector3((float)f.At.MetresX, (float)f.At.MetresY, (float)f.At.MetresZ), f.Size,
                    (x, z) => map.Ground.Footing(x, z, 2000, -2000, boxes: false)?.Y is { } y ? (float)y : null);
                Assert.True(sheet != null && sheet.Max.Y - sheet.Min.Y > 6f, $"{region} {f.Name}: no cliff");
                Assert.NotNull(map.Ground.WaterAt(f.At.MetresX, f.At.MetresZ));
            }
        }
    }

    [Fact]
    public void WildLandLeavesWhatStandsOnItWhereItWas()
    {
        var description = RegionDescription.Read(OpenRegions.FolderOf(RegionDatabase.Get("Galar")!)!);
        var land = description.Land();
        var wilds = land.Wilds!;
        Assert.NotNull(wilds);
        var points = OpenPlaceFiles.LoadRegion(description.Folder, withLand: false)
            .SelectMany(m => m.Markers.Select(k => k.Pos).Concat(m.People.Select(p => p.Home))).Select(p => (p.MetresX, p.MetresZ))
            .Concat(land.GradedRoads.SelectMany(r => r.Line.Samples).Where((_, i) => i % 7 == 0).Select(p => ((double)p.X, (double)p.Z))).ToList();
        var wild = points.Select(p => land.Height(p.Item1, p.Item2)).ToList();
        land.Wilds = null;
        var drawn = points.Select(p => land.Height(p.Item1, p.Item2)).ToList();
        for (int i = 0; i < points.Count; i++) Assert.True(Math.Abs(wild[i] - drawn[i]) < 0.05, $"{points[i]}: {drawn[i]:0.00} became {wild[i]:0.00}");
        land.Wilds = wilds;
        Assert.Empty(wilds.Judge(land, description.World.Mount).Lost);
    }
}
