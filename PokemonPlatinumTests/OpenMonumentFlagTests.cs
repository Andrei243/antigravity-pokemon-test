using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Monuments that change with the story, and the wooden north's pieces (plan 46 · CP23, its second sitting): Zugrava's
/// painted wall by its three flags, and the carved gate of Codrul Bătrân over the box that has always been its collision.
/// </summary>
public class OpenMonumentFlagTests
{
    private static string Places => Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", "carpathia", "places");

    private static OpenMap Laid(string key)
    {
        var map = new OpenMap("Carpathia", "carpathia");
        OpenPlaceFiles.Lay(map, key, OpenPlaceFiles.Read(File.ReadAllText(Path.Combine(Places, key + ".json")), $"places/{key}.json"));
        return map;
    }

    private static HashSet<string> Standing(OpenMap map, params string[] flags)
    {
        map.PlaceMonuments(f => flags.Contains(f));
        return map.Monuments.Where(m => !map.AbsentMonuments.Contains(m.Name)).Select(m => m.Name).ToHashSet();
    }

    [Fact]
    public void ZugravasWallShowsWhatTheStoryHasDoneToIt()
    {
        var map = Laid("zugrava");
        // Before Teodor: the ploughman's scene blank, the forest's painted, no roots
        var before = Standing(map);
        Assert.Contains("the ploughman's scene, blank", before);
        Assert.Contains("the old forest's scene", before);
        Assert.DoesNotContain("the old forest's scene, lifted", before);
        Assert.DoesNotContain("the roots at the wall's foot", before);
        // While he peels it, the forest's scene is lifted
        var peeled = Standing(map, "FLAG_CARPATHIA_WALL_LIFTED");
        Assert.Contains("the old forest's scene, lifted", peeled);
        Assert.DoesNotContain("the old forest's scene", peeled);
        // The roots hold it back
        Assert.Contains("the roots at the wall's foot", Standing(map, "FLAG_CARPATHIA_WALL_ROOTS"));
        // The stolen scene home again
        var whole = Standing(map, "FLAG_CARPATHIA_WALL_WHOLE");
        Assert.Contains("the ploughman's scene", whole);
        Assert.DoesNotContain("the ploughman's scene, blank", whole);
        // Exactly one panel stands in each frame, whatever the flags
        foreach (var flags in new[] { new string[0], new[] { "FLAG_CARPATHIA_WALL_LIFTED" }, new[] { "FLAG_CARPATHIA_WALL_WHOLE", "FLAG_CARPATHIA_WALL_LIFTED" } })
        {
            var standing = Standing(map, flags);
            Assert.Equal(1, standing.Count(n => n.StartsWith("the ploughman's scene")));
            Assert.Equal(1, standing.Count(n => n.StartsWith("the old forest's scene")));
        }
    }

    [Fact]
    public void AMonumentThatNoFlagNamesAlwaysStands()
    {
        var m = new OpenMonument("a fountain", OpenMonumentKind.Fountain, OpenBox.Metres("a fountain", 0, 0, 0, 2, 1, 2), PokemonPlatinumEngine.Data.Direction.Down);
        Assert.False(m.Flagged);
        Assert.True(m.IsPresent(_ => true));
        Assert.True(m.IsPresent(_ => false));
    }

    [Fact]
    public void TheCarvedGateStandsOverItsCollisionAndIsNoLongerABlock()
    {
        var map = Laid("codrul_batran");
        var gate = Assert.Single(map.Monuments, m => m.Kind == OpenMonumentKind.CarvedGate);
        var solid = map.Solids.Single(s => s.Name == "the carved gate in the old forest");
        // The solid lies wholly inside the gate's box, so it is the gate's collision and is not drawn as a block
        Assert.True(gate.Holds(solid), "the gate's box holds its solid");
        Assert.DoesNotContain(map.Buildings, b => b.Box == solid);
    }

    [Theory]
    [InlineData(OpenMonumentKind.FrescoScene, "the old forest's scene")]
    [InlineData(OpenMonumentKind.FrescoBlank, "a blank")]
    [InlineData(OpenMonumentKind.WallRoots, "roots")]
    [InlineData(OpenMonumentKind.CarvedGate, "the carved gate")]
    public void TheWoodenNorthsPiecesBuildWithoutTheGraphicsCard(OpenMonumentKind kind, string name)
    {
        var box = kind == OpenMonumentKind.CarvedGate ? OpenBox.Metres(name, 0, 0, 0, 8.4, 7.5, 4.4) : OpenBox.Metres(name, 0, 0, 0, 4, 3.7, 0.2);
        var mesh = new MeshBuilder();
        OpenMonumentArt.Build(new OpenMonument(name, kind, box, PokemonPlatinumEngine.Data.Direction.Down), new KitBuilder(new ArtSheet(), 1f), mesh, 0f);
        Assert.True(mesh.VertexCount > 0);
        // A few boxes each: a map's monuments are one mesh drawn whole every frame
        Assert.True(mesh.VertexCount < 4000, $"{kind}: {mesh.VertexCount} vertices");
    }

    [Theory]
    [InlineData(OpenMonumentKind.Windmill, "the windmill", 7, 14, 7)]
    [InlineData(OpenMonumentKind.Windmill, "the wooden windmill", 7, 12, 7)]
    [InlineData(OpenMonumentKind.WindTurbine, "the turbine", 3, 36, 3)]
    [InlineData(OpenMonumentKind.OldTower, "the old tower", 6, 9, 6)]
    [InlineData(OpenMonumentKind.WayShrine, "the shrine", 1.4, 3.2, 1.4)]
    [InlineData(OpenMonumentKind.VineRow, "a row of vines", 12, 1.8, 0.9)]
    [InlineData(OpenMonumentKind.Sunflowers, "the sunflowers", 5.2, 2, 5.2)]
    [InlineData(OpenMonumentKind.HayBale, "a bale", 1.5, 1.4, 1.3)]
    [InlineData(OpenMonumentKind.PicnicTable, "the table", 2.2, 0.8, 1.8)]
    [InlineData(OpenMonumentKind.Beehives, "the hives", 4, 1.3, 1)]
    [InlineData(OpenMonumentKind.WoodPile, "the woodpile", 3, 1.6, 1.1)]
    [InlineData(OpenMonumentKind.Scarecrow, "the scarecrow", 1.6, 2.2, 0.6)]
    [InlineData(OpenMonumentKind.StoneWall, "a wall", 4, 1.1, 0.7)]
    [InlineData(OpenMonumentKind.Fence, "a fence", 4, 1.1, 0.4)]
    [InlineData(OpenMonumentKind.Signpost, "a fingerpost", 1.2, 2.6, 1.2)]
    [InlineData(OpenMonumentKind.PaintedCross, "a painted cross, a1", 1.1, 2.15, 2.2)]
    [InlineData(OpenMonumentKind.PaintedCross, "a painted cross, b8", 1.1, 2.15, 2.2)]
    public void WhatStandsAlongTheRoadsBuildsTheSameEveryTimeAndStaysLight(OpenMonumentKind kind, string name, double wide, double high, double deep)
    {
        MeshBuilder Built()
        {
            var mesh = new MeshBuilder();
            OpenMonumentArt.Build(new OpenMonument(name, kind, OpenBox.Metres(name, 0, 0, 0, wide, high, deep), PokemonPlatinumEngine.Data.Direction.Down), new KitBuilder(new ArtSheet(), 1f), mesh, 0f);
            return mesh;
        }
        var first = Built();
        Assert.True(first.VertexCount > 0);
        Assert.Equal(first.Vertices, Built().Vertices);
        Assert.All(first.Vertices, v => Assert.True(float.IsFinite(v.X + v.Y + v.Z)));
        // There are a thousand of them in the three regions: a sunflower patch, the heaviest, stays under a house's own count
        Assert.True(first.VertexCount < 12000, $"{kind}: {first.VertexCount} vertices");
        Assert.True(first.Vertices.Max(v => v.Y) > 0.4f, $"{kind} lies flat");
    }

    [Fact]
    public void TheRootsOnTheWallFaceWhoeverLooksAtIt()
    {
        // The monuments' pass leaves out faces seen from behind: wound the other way round, the roots were never drawn (2026-12-27)
        var mesh = new MeshBuilder();
        OpenMonumentArt.Build(new OpenMonument("roots", OpenMonumentKind.WallRoots, OpenBox.Metres("roots", 0, 0, 0, 4.6, 3.9, 0.24), PokemonPlatinumEngine.Data.Direction.Down), new KitBuilder(new ArtSheet(), 1f), mesh, 0f);
        for (int i = 0; i + 2 < mesh.VertexCount; i += 3)
        {
            var n = System.Numerics.Vector3.Cross(mesh.Vertices[i + 1] - mesh.Vertices[i], mesh.Vertices[i + 2] - mesh.Vertices[i]);
            Assert.True(n.Z > 0, $"triangle {i / 3} faces the wall");
        }
    }

    [Theory]
    [InlineData("a painted cross, a1", 0)]
    [InlineData("a painted cross, d8", 7)]
    [InlineData("a painted cross", 0)]
    public void APaintedCrossTellsTheLifeItsNameEndsOn(string name, int life) =>
        Assert.Equal(life, OpenMonumentArt.LifeOf(name));

    [Fact]
    public void TheCemeteryOfPaintedCrossesStandsByTheChurchAndTellsEveryLife()
    {
        var map = Laid("sindrilesti");
        var crosses = map.Monuments.Where(m => m.Kind == OpenMonumentKind.PaintedCross).ToList();
        Assert.True(crosses.Count >= 12, $"{crosses.Count} crosses");
        Assert.Equal(crosses.Count, crosses.Select(m => m.Name).Distinct().Count());
        Assert.Equal(Enumerable.Range(0, OpenMonumentArt.Lives), crosses.Select(m => OpenMonumentArt.LifeOf(m.Name)).Distinct().Order());
        var church = map.Solids.Single(s => s.Name == "the wooden church");
        foreach (var cross in crosses)
        {
            // Each is walked round: a solid of its own, inside its box, so that it isn't drawn as a block
            Assert.Single(map.Solids, s => s.Name == cross.Name && cross.Holds(s));
            // and none stands in the church or on another
            Assert.False(Overlap(cross.Box, church), cross.Name);
            Assert.DoesNotContain(crosses, o => o != cross && Overlap(cross.Box, o.Box));
        }

        static bool Overlap(OpenBox a, OpenBox b) =>
            a.Min.X < b.Max.X && b.Min.X < a.Max.X && a.Min.Z < b.Max.Z && b.Min.Z < a.Max.Z;
    }

    [Theory]
    [InlineData("the old forest's scene", 0)]
    [InlineData("the ploughman's scene", 1)]
    [InlineData("the ploughman's scene, blank", 1)]
    [InlineData("a saint", 2)]
    public void APaintedScenesTaleIsChosenByItsName(string name, int scene) =>
        Assert.Equal(scene, OpenMonumentArt.SceneOf(name));
}
