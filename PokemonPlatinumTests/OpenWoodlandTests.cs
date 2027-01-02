using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>Which tree stands where in the open maps, and what colour a street's houses are (style guide, "Kinds of tree", "Houses of a street").</summary>
public class OpenWoodlandTests
{
    [Fact]
    public void EveryKindOfTreeIsWholeAndStandsOnItsRoot()
    {
        foreach (var shape in Enum.GetValues<OpenTreeShape>())
        {
            var mesh = OpenTreeArt.Tree(shape, OpenSeasonLook.Default);
            Assert.InRange(mesh.VertexCount / 3, 200, 800);
            Assert.All(mesh.Vertices, v => Assert.True(float.IsFinite(v.X + v.Y + v.Z), $"{shape}: {v}"));
            Assert.InRange(mesh.Vertices.Max(v => v.Y), 3f, 7.5f);
            // (a pine's lowest boughs hang into the ground, by three quarters of a metre at most)
            Assert.True(mesh.Vertices.Min(v => v.Y) is >= -0.8f and <= 0.05f, $"{shape}: its lowest point is {mesh.Vertices.Min(v => v.Y)}");
        }
    }

    [Theory]
    [InlineData("Paldea")]
    [InlineData("Galar")]
    [InlineData("Carpathia")]
    [InlineData("Kitakami")]
    public void AWoodIsMostlyOneKindWithOthersInItAndTheSameEveryTime(string map)
    {
        var kinds = new HashSet<OpenTreeShape>();
        int alike = 0, asked = 0;
        for (int i = 0; i < 2000; i++)
        {
            float x = i % 50 * 23f - 500f, z = i / 50 * 29f - 500f;
            var one = OpenWoodland.Of(map, x, z, false, i % 3, 1f, OpenCover.Grass);
            Assert.Equal(one, OpenWoodland.Of(map, x, z, false, i % 3, 1f, OpenCover.Grass));
            kinds.Add(one);
            asked++;
            if (OpenWoodland.Of(map, x + 4f, z, false, i % 3, 1f, OpenCover.Grass) == one) alike++;
        }
        Assert.True(kinds.Count >= 5, $"{kinds.Count} kinds");
        Assert.InRange(alike / (float)asked, 0.3f, 0.9f);
    }

    [Fact]
    public void ABeachHasPalmsTheSnowItsPinesAndAnUnnamedMapItsOwnTrees()
    {
        Assert.Equal(OpenTreeShape.Palm, OpenWoodland.Of("Paldea", 10f, 20f, false, 1, 1f, OpenCover.Sand));
        Assert.Equal(OpenTreeShape.SnowPine, OpenWoodland.Of("Paldea", 10f, 20f, true, 1, 1f, OpenCover.Snow));
        Assert.Equal(OpenTreeShape.Oak, OpenWoodland.Of("Carpathia", 10f, 20f, false, 1, 1.8f, OpenCover.Grass));
        Assert.Equal(OpenTreeShape.RoundB, OpenWoodland.Of("OpenLab", 10f, 20f, false, 1, 1f, OpenCover.Sand));
        Assert.Equal(OpenTreeShape.PineC, OpenWoodland.Of("OpenLab", 10f, 20f, true, 2, 1f, OpenCover.Grass));
    }

    [Fact]
    public void AStreetsHousesDifferAndAPublicBuildingNeverDoes()
    {
        var style = BuildingArt.StyleOf(new BuildingInfo { Kind = BuildingKind.House, Town = Architecture.Paldea, Model = "house" }, Architecture.Paldea);
        var walls = Enumerable.Range(0, 60).Select(i => HouseColours.Of(style, "Paldea", BuildingKind.House, Architecture.Paldea, i * 14, 30)).ToArray();
        Assert.True(walls.Select(w => w.WallTint).Distinct().Count() >= 5);
        Assert.All(walls, w => Assert.Equal(WallKind.Painted, w.Wall));
        Assert.Equal(style, HouseColours.Of(style, "Paldea", BuildingKind.PokemonCenter, Architecture.Paldea, 14, 30));
    }
}
