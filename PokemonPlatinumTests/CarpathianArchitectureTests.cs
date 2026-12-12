using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's seven ways of building (plan 46 · CP17; style guide, "Buildings"): each town's house and each kind of
/// its own (the castle, its keep, the two churches) builds without a GPU, seen from every side as the open world sees it,
/// and paints clean pixel art; the roofs' eyes glow as a home's window does; the new roof sheets are clean and repeat.
/// </summary>
public class CarpathianArchitectureTests
{
    private static readonly Architecture[] Towns =
    {
        Architecture.Plateau, Architecture.Castle, Architecture.Wooden, Architecture.Monastery,
        Architecture.Capital, Architecture.Delta, Architecture.Coast
    };

    private static BuildingInfo Sample(BuildingKind kind, Architecture town, int w = 6, int d = 5, int x = 10, int y = 10, float height = 0)
    {
        var b = new BuildingInfo { X0 = x, Y0 = y, X1 = x + w - 1, Y1 = y + d - 1, Kind = kind, Town = town, TownsRoof = true, Height = height, TallestRows = height > 0 ? 2400 : 0 };
        b.Doors.Add((x + w / 2, "open"));
        return b;
    }

    private static (KitBuilder Kit, BuildingStyle Style, Dictionary<Color, MeshBuilder> Roofs) Build(BuildingInfo b)
    {
        var style = BuildingArt.StyleOf(b, b.Town!.Value);
        var kit = new KitBuilder(new ArtSheet(), 1f);
        var roofs = new Dictionary<Color, MeshBuilder>();
        var targets = new BuildingTargets
        {
            RoofTiles = color => roofs.TryGetValue(color, out var roof) ? roof : roofs[color] = new MeshBuilder(),
            PublicLight = new MeshBuilder(), HomeLight = new MeshBuilder()
        };
        BuildingModels.Add(kit, b, style, targets, allSides: true);
        return (kit, style, roofs);
    }

    public static IEnumerable<object[]> Buildings()
    {
        foreach (var town in Towns) yield return new object[] { BuildingKind.House, town };
        yield return new object[] { BuildingKind.Hall, Architecture.Castle };
        yield return new object[] { BuildingKind.Tower, Architecture.Castle };
        yield return new object[] { BuildingKind.Chapel, Architecture.Wooden };
        yield return new object[] { BuildingKind.Chapel, Architecture.Monastery };
        // (CP24) The capital's domed hall and its palace
        yield return new object[] { BuildingKind.Hall, Architecture.Capital };
        yield return new object[] { BuildingKind.Mansion, Architecture.Capital };
    }

    [Theory]
    [MemberData(nameof(Buildings))]
    public void EachBuildsFromEverySideAndPaintsCleanly(BuildingKind kind, Architecture town)
    {
        var b = kind == BuildingKind.Tower ? Sample(kind, town, 4, 4, height: 11) : Sample(kind, town, kind == BuildingKind.House ? 6 : 10, kind == BuildingKind.House ? 5 : 8);
        var (kit, style, roofs) = Build(b);
        string what = $"{town} {kind}";
        Assert.True(kit.Solid.VertexCount > 0, $"{what} has no walls");
        foreach (var (key, art) in kit.Sheet.Faces)
        {
            var (opaque, colours, alone) = Cleanliness(art);
            Assert.True(alone <= Math.Max(6, opaque / 50), $"{what} {key}: {alone} of its {opaque} texels stand alone");
            Assert.True(colours <= 96, $"{what} {key}: {colours} colours");
            for (int y = 0; y < art.Height; y++)
                for (int x = 0; x < art.Width; x++)
                {
                    var col = art.Get(x, y);
                    Assert.False(col.A > 0 && col.R < 24 && col.G < 24 && col.B < 24, $"{what} {key}: near-black at ({x},{y})");
                }
        }
        var (min, max) = kit.Solid.Bounds();
        Assert.InRange(min.Y, -0.01f, 0.01f);
        if (style.Pitched) Assert.Contains(style.RoofColor, roofs.Keys);
        // Each is its own: no other kind of building of the game takes it
        if (kind != BuildingKind.House) Assert.NotEqual(BuildingArt.StyleOf(Sample(kind, Architecture.Timber), Architecture.Timber).Wall, style.Wall);
    }

    [Fact]
    public void TheTownsAreBuiltAsTheStyleGuideSays()
    {
        BuildingStyle House(Architecture town) => BuildingArt.StyleOf(Sample(BuildingKind.House, town), town);
        Assert.True(House(Architecture.Plateau).Gear.HasFlag(RoofGear.Eyes));
        Assert.Equal(BuildingArt.ShingleRoof, House(Architecture.Wooden).RoofColor);
        Assert.Equal(BuildingArt.ShingleRoof, House(Architecture.Monastery).RoofColor);
        Assert.Equal(BuildingArt.ReedRoof, House(Architecture.Delta).RoofColor);
        Assert.Equal(RoofShape.Flat, House(Architecture.Coast).Roof);
        Assert.True(BuildingArt.StyleOf(Sample(BuildingKind.Chapel, Architecture.Wooden), Architecture.Wooden).Gear.HasFlag(RoofGear.Needle));
        Assert.True(BuildingArt.StyleOf(Sample(BuildingKind.Chapel, Architecture.Monastery), Architecture.Monastery).Gear.HasFlag(RoofGear.Drum));
        Assert.True(BuildingArt.StyleOf(Sample(BuildingKind.Hall, Architecture.Castle), Architecture.Castle).Gear.HasFlag(RoofGear.Turrets));
        Assert.Equal(WallKind.Render, BuildingArt.StyleOf(Sample(BuildingKind.Tower, Architecture.Castle), Architecture.Castle).Wall);
        // (CP24) The capital's domed hall has its cupola of patina over a flat roof, and its palace is ornate stucco
        var hall = BuildingArt.StyleOf(Sample(BuildingKind.Hall, Architecture.Capital), Architecture.Capital);
        Assert.True(hall.Gear.HasFlag(RoofGear.Cupola));
        Assert.Equal(RoofShape.Flat, hall.Roof);
        var (_, _, cupolaRoofs) = Build(Sample(BuildingKind.Hall, Architecture.Capital, 12, 10));
        Assert.Contains(BuildingArt.SnowRoof, cupolaRoofs.Keys);
        Assert.Equal(WallKind.Ornate, BuildingArt.StyleOf(Sample(BuildingKind.Mansion, Architecture.Capital), Architecture.Capital).Wall);

        // The plateau's houses are painted a pastel by where they stand, the same front and side, and not all alike
        var tints = Enumerable.Range(0, 10).Select(i => BuildingArt.StyleOf(Sample(BuildingKind.House, Architecture.Plateau, x: i * 9, y: i * 3), Architecture.Plateau).WallTint).ToList();
        Assert.All(tints, t => Assert.NotNull(t));
        Assert.True(tints.Distinct().Count() >= 3);
    }

    [Fact]
    public void ThePlateausRoofsHaveEyesThatGlowInTheEvening()
    {
        var (kit, _, _) = Build(Sample(BuildingKind.House, Architecture.Plateau, 8, 6));
        var eyes = kit.Sheet.Faces.Where(f => f.Key.StartsWith("roofeye")).Select(f => f.Canvas).ToList();
        Assert.Single(eyes);
        int lit = 0, cut = 0;
        for (int y = 0; y < eyes[0].Height; y++)
            for (int x = 0; x < eyes[0].Width; x++)
            {
                var col = eyes[0].Get(x, y);
                if (col.A == ArtSheet.HomeLight) lit++;
                if (col.A == 0) cut++;
            }
        Assert.True(lit >= 20, $"only {lit} texels of the eye's slit glow");
        Assert.True(cut > 0, "the eye is cut out round its lid");
    }

    [Fact]
    public void TheNewRoofSheetsRepeatAndAreClean()
    {
        foreach (var roof in new[] { BuildingArt.ShingleRoof, BuildingArt.ReedRoof })
        {
            var sheet = BuildingArt.RoofTiles(roof);
            Assert.Equal((64, 64), (sheet.Width, sheet.Height));
            var (opaque, _, alone) = Cleanliness(sheet);
            Assert.Equal(64 * 64, opaque);
            Assert.True(alone <= opaque / 50, $"{alone} texels stand alone");
            // Not the tiles of another roof
            Assert.NotEqual(BuildingArt.RoofTiles(new Color(176, 78, 52, 255)).Get(3, 3), sheet.Get(3, 3));
        }
    }

    private static (int Opaque, int Colours, int Alone) Cleanliness(PixelCanvas c)
    {
        int isolated = 0, opaque = 0;
        var colours = new HashSet<(byte, byte, byte)>();
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                if (!c.IsOpaque(x, y)) continue;
                opaque++;
                var col = c.Get(x, y);
                colours.Add((col.R, col.G, col.B));
                bool alone = true;
                for (int dy = -1; dy <= 1 && alone; dy++)
                    for (int dx = -1; dx <= 1 && alone; dx++)
                    {
                        if (dx == 0 && dy == 0) continue;
                        var n = c.Get(x + dx, y + dy);
                        if (c.IsOpaque(x + dx, y + dy) && n.R == col.R && n.G == col.G && n.B == col.B) alone = false;
                    }
                if (alone) isolated++;
            }
        return (opaque, colours.Count, isolated);
    }
}
