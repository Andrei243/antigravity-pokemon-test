using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The open world's façades in relief (style guide, "Façades in relief"): built on the kit's own layout, and the grid's kit as it was.</summary>
public class FineFacadeTests
{
    private static (KitBuilder Kit, List<MeshBuilder> Walls, BuildingInfo Info) Build(BuildingKind kind, Architecture town, bool fine, int width = 7)
    {
        var info = new BuildingInfo { X0 = 40, Y0 = 60, X1 = 40 + width - 1, Y1 = 65, Kind = kind, Town = town, TownsRoof = true, Sign = "INN", Height = 12f };
        info.Doors.Add((43, "open"));
        var walls = new List<MeshBuilder>();
        var sheet = new ArtSheet();
        var kit = fine ? new KitBuilder(sheet, 1f) { FineWalls = (_, _) => { var m = new MeshBuilder(); walls.Add(m); return m; } } : new KitBuilder(sheet, 1f);
        var spare = new MeshBuilder();
        BuildingModels.Add(kit, info, BuildingArt.StyleOf(info, town), new BuildingTargets { RoofTiles = _ => spare, PublicLight = spare, HomeLight = spare }, 0f, allSides: true);
        return (kit, walls, info);
    }

    public static IEnumerable<object[]> Every() =>
        from kind in Enum.GetValues<BuildingKind>() from town in Enum.GetValues<Architecture>() select new object[] { kind, town };

    [Theory]
    [MemberData(nameof(Every))]
    public void EveryBuildingStandsInReliefWithinItsFootprint(BuildingKind kind, Architecture town)
    {
        var (kit, walls, info) = Build(kind, town, fine: true);
        var points = walls.Append(kit.Solid).Append(kit.Detail).SelectMany(m => m.Vertices).ToList();
        Assert.NotEmpty(points);
        Assert.All(points, p => Assert.True(float.IsFinite(p.X + p.Y + p.Z)));
        // Nothing of the relief wanders off the building: two tiles round it is the deepest porch, awning and eave there is
        Assert.All(walls.Append(kit.Detail).SelectMany(m => m.Vertices), p =>
        {
            Assert.InRange(p.X, info.X0 - 2f, info.X1 + 3f);
            Assert.InRange(p.Z, info.Y0 - 2f, info.Y1 + 3f);
        });
        // Every texel asked of the sheet is on it
        Assert.All(kit.Solid.TexCoords.Concat(kit.Detail.TexCoords), t =>
        {
            Assert.InRange(t.X, 0f, ArtSheet.Width);
            Assert.InRange(t.Y, 0f, kit.Sheet.Height);
        });
        Assert.InRange(points.Count / 3, 100, 60_000);
    }

    [Fact]
    public void AWallIsCutWhereItsWindowsAndItsDoorAre()
    {
        var (kit, walls, _) = Build(BuildingKind.House, Architecture.Plaster, fine: true);
        Assert.NotEmpty(walls);
        Assert.True(kit.Detail.VertexCount > 0);
        // Something stands in the wall and something out of it: the front is no longer one plane
        float front = 66f;
        Assert.Contains(kit.Solid.Vertices, p => p.Z < front - 0.08f && p.Z > front - 0.14f);
        Assert.Contains(kit.Detail.Vertices, p => p.Z > front + 0.04f);
    }

    [Fact]
    public void TheGridsKitIsPaintedAsItAlwaysWas()
    {
        var (kit, _, _) = Build(BuildingKind.House, Architecture.Plaster, fine: false);
        Assert.Equal(0, kit.Detail.VertexCount);
        Assert.DoesNotContain(kit.Sheet.Faces, f => f.Key.StartsWith("fine.", StringComparison.Ordinal));
        // Asking for a façade in relief leaves the painters painting afterwards
        var (painted, pieces) = BuildingArt.InRelief(64, 64, c => BuildingArt.PaintPorchFlank(c, BuildingArt.StyleOf(new BuildingInfo { Kind = BuildingKind.House }, Architecture.Plaster), 1));
        Assert.NotEmpty(pieces);
        var plain = new PixelCanvas(64, 64);
        BuildingArt.PaintPorchFlank(plain, BuildingArt.StyleOf(new BuildingInfo { Kind = BuildingKind.House }, Architecture.Plaster), 1);
        Assert.Equal(255, plain.Get(30, 20).A);
        Assert.Equal(0, painted.Get(30, 20).A);
    }

    [Theory]
    [InlineData("Brick")]
    [InlineData("Stone")]
    [InlineData("Planks")]
    [InlineData("Log")]
    [InlineData("Plaster")]
    [InlineData("Metal")]
    [InlineData("Panel")]
    public void AMaterialRepeatsWithNoSeamAndIsTheSameEveryTime(string material)
    {
        var kind = Enum.Parse<WallKind>(material);
        var c = BuildingArt.FineWall(kind, null);
        var again = BuildingArt.FineWall(kind, null);
        int Light(int x, int y) { var p = c.Get(x, y); return p.R + p.G + p.B; }
        const int side = BuildingArt.FineSide;
        double seam = 0, inside = 0;
        for (int y = 0; y < side; y++)
        {
            seam += Math.Abs(Light(side - 1, y) - Light(0, y));
            // (as far apart in the middle of a brick or a board as at its ends)
            inside += Enumerable.Range(1, 7).Max(k => Math.Abs(Light(k * 64 - 1, y) - Light(k * 64, y)));
            Assert.Equal(c.Get(17, y), again.Get(17, y));
            Assert.Equal(255, c.Get(33, y).A);
        }
        Assert.True(seam <= inside * 1.6 + side * 12, $"{kind}: {seam} across the seam, {inside} inside");
    }
}
