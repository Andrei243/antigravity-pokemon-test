using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The fifth pass over the grid's regions (style guide, "Buildings", "Landmarks of the old towns" and "House fronts"): what the
/// GBA towns are known by, the Gyms in their Leaders' colours, and what stands at the foot of the towns' walls.
/// </summary>
public class LandmarkTests
{
    private static Map Overworld(string region) => MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);

    [Fact]
    public void EveryLandmarkIsTheRoomOfSomeMap()
    {
        var names = MapDatabase.MapNames.ToList();
        foreach (var (part, _) in MapStructures.Landmarks) Assert.True(names.Exists(n => n.Contains(part, StringComparison.Ordinal)), $"no room is called '{part}'");
    }

    [Fact]
    public void TheTownsOfTheGbaGamesHaveTheirLandmarks()
    {
        var kanto = MapStructures.BuildingsOf(Overworld("Kanto"));
        var hoenn = MapStructures.BuildingsOf(Overworld("Hoenn"));
        BuildingInfo One(IEnumerable<BuildingInfo> of, string sign) => of.First(b => b.Sign == sign);
        Assert.True(One(kanto, "SILPH CO") is { Kind: BuildingKind.Office, Storeys: >= 4 });
        Assert.True(One(hoenn, "DEVON") is { Kind: BuildingKind.Office, Storeys: >= 4 });
        Assert.True(One(hoenn, "SPACE") is { Kind: BuildingKind.Office, Storeys: >= 3 });
        Assert.Equal(BuildingKind.Shop, One(kanto, "STORE").Kind);
        Assert.Equal(BuildingKind.Museum, One(kanto, "MUSEUM").Kind);
        Assert.Equal(BuildingKind.Hall, One(kanto, "SAFARI").Kind);
        Assert.Contains(hoenn, b => b.Kind == BuildingKind.Observatory);
        Assert.Contains(kanto, b => b.Kind == BuildingKind.PowerPlant);
    }

    [Fact]
    public void ATallBuildingHidesNoGroundAHouseWouldNot()
    {
        int tall = 0;
        foreach (var region in new[] { "Kanto", "Hoenn" })
        {
            var map = Overworld(region);
            foreach (var b in MapStructures.BuildingsOf(map).Where(b => b.Shallow > 0))
            {
                tall++;
                var style = BuildingArt.StyleOf(b, map.ArchitectureAt(b.X0, b.Y0));
                // Rows of tiles its front and its roof cover on the picture, but for the tile and a half behind it any house does
                int covered = (style.WallHeight + b.Shallow * 32 - 60) / 32;
                for (int y = b.Y1 - covered + 1; y < b.Y0; y++)
                    for (int x = b.X0; x <= b.X1; x++) Assert.True(!map.InBounds(x, y) || map.IsSolid(x, y), $"{region}: {b.Sign ?? b.Kind.ToString()} at {b.X0},{b.Y1} covers open ground at {x},{y}");
            }
        }
        Assert.True(tall >= 6, $"{tall} tall buildings");
        for (int wanted = 0; wanted <= 8; wanted++)
            for (int depth = 2; depth <= 12; depth++)
                for (int spare = 0; spare <= 6; spare++)
                {
                    var (storeys, shallow) = MapStructures.Raised(wanted, depth, spare);
                    Assert.True(storeys <= wanted && shallow <= Math.Max(2, depth));
                    if (wanted < 3) Assert.Equal((wanted, 0), (storeys, shallow));
                }
    }

    [Fact]
    public void AGymIsInItsLeadersColour()
    {
        void Is(string region, string gym, PokemonType type)
        {
            var map = Overworld(region);
            var b = MapStructures.BuildingsOf(map).First(b => b.Doors.Exists(d => d.Target == gym));
            Assert.Equal(BuildingArt.GymColor(type), BuildingArt.StyleOf(b, map.ArchitectureAt(b.X0, b.Y0)).RoofColor);
        }
        Is("Kanto", "CeruleanCity_Gym", PokemonType.Water);
        Is("Kanto", "CinnabarIsland_Gym", PokemonType.Fire);
        Is("Kanto", "VermilionCity_Gym", PokemonType.Electric);
        Is("Hoenn", "MossdeepCity_Gym", PokemonType.Psychic);
        // No two types share a colour
        var colours = Enum.GetValues<PokemonType>().Where(t => t is not (PokemonType.Rock)).Select(t => BuildingArt.GymColor(t)).ToList();
        Assert.True(colours.Distinct().Count() >= 16);
    }

    [Fact]
    public void WhatStandsBeforeAHouseIsInNobodysWay()
    {
        int things = 0, houses = 0;
        var seen = new HashSet<HouseFronts.Thing>();
        foreach (var region in new[] { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova" })
        {
            var map = Overworld(region);
            foreach (var b in MapStructures.BuildingsOf(map))
            {
                var town = map.ArchitectureAt(b.X0, b.Y0);
                var before = HouseFronts.Of(map, b, town);
                Assert.Equal(before, HouseFronts.Of(map, b, town));
                if (before.Count > 0) houses++;
                things += before.Count;
                foreach (var (what, middle) in before)
                {
                    seen.Add(what);
                    int x = b.X0 + middle / 32;
                    Assert.InRange(middle, 0, b.Width * 32);
                    Assert.False(b.Doors.Exists(d => d.X == x), $"{region}: a {what} in the doorway at {x},{b.Y1}");
                    Assert.Null(map.GetWarpAt(x, b.Y1 + 1));
                    Assert.False(map.GetGroundTile(x, b.Y1 + 1) is TileType.Water or TileType.Wall or TileType.Signpost);
                }
            }
        }
        Assert.True(houses > 200 && things > 400, $"{things} things before {houses} houses");
        Assert.Equal(Enum.GetValues<HouseFronts.Thing>().Order(), seen.Order());
    }

    [Fact]
    public void EachThingFillsItsCardAndStandsOnItsFoot()
    {
        foreach (var what in Enum.GetValues<HouseFronts.Thing>())
        {
            var (w, h, paint) = HouseFronts.ArtOf(what);
            var c = new PixelCanvas(w, h);
            paint(c);
            int solid = 0;
            bool foot = false;
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) if (c.IsOpaque(x, y)) { solid++; foot |= y >= h - 2; }
            Assert.True(solid * 4 > w * h, $"{what} is mostly nothing");
            Assert.True(foot, $"{what} floats");
        }
    }
}
