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
    [InlineData("the old forest's scene", 0)]
    [InlineData("the ploughman's scene", 1)]
    [InlineData("the ploughman's scene, blank", 1)]
    [InlineData("a saint", 2)]
    public void APaintedScenesTaleIsChosenByItsName(string name, int scene) =>
        Assert.Equal(scene, OpenMonumentArt.SceneOf(name));
}
