using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The rooms of the open regions, modelled (style guide, "Rooms in the round"): every one is built, the same each time, and stays light.</summary>
public class RoomsInTheRoundTests
{
    private readonly ITestOutputHelper output;

    public RoomsInTheRoundTests(ITestOutputHelper output) => this.output = output;

    private static IEnumerable<Map> Rooms() => MapDatabase.MapNames.Select(MapDatabase.Get).Where(RoomInTheRound.Is).OrderBy(m => m.Name, StringComparer.Ordinal);

    private static (ArtSheet Sheet, KitBuilder Kit) Build(Map map)
    {
        var sheet = new ArtSheet { FineBy = 4, Span = 1024 };
        var kit = new KitBuilder(sheet, 1f);
        var (left, back) = map.RoomCorner();
        if (OpenMonumentArt.HasShell(map))
        {
            OpenMonumentArt.BuildRoomShell(kit, map, left, map.Width - 1, back, map.Height - 1, map.Height - 1, map.Height - 1);
            OpenMonumentArt.BuildRoomFloor(kit, map, (_, _) => true, (_, _) => false);
        }
        foreach (var prop in map.Props) OpenMonumentArt.BuildRoomPiece(kit, prop, map);
        kit.Finish();
        return (sheet, kit);
    }

    [Fact]
    public void EveryRoomIsBuiltAndStaysLight()
    {
        var rooms = Rooms().ToList();
        Assert.True(rooms.Count > 100, $"only {rooms.Count} rooms");
        var rows = new List<(string Name, int Triangles, int Height)>();
        foreach (var map in rooms)
        {
            var (sheet, kit) = Build(map);
            rows.Add((map.Name, (kit.Solid.VertexCount + kit.Flat.VertexCount) / 3, sheet.Height));
        }
        foreach (var r in rows.OrderByDescending(r => r.Triangles).Take(8)) output.WriteLine($"{r.Name}: {r.Triangles} triangles, sheet 1024x{r.Height}");
        output.WriteLine($"the tallest sheet {rows.MaxBy(r => r.Height)}");
        // (four texels a texel: a sheet past 4,096 rows would pass the card's 16,384)
        Assert.All(rows, r => Assert.InRange(r.Height, 1, 2048));
        Assert.All(rows, r => Assert.InRange(r.Triangles, 0, 320_000));
    }

    [Theory]
    [InlineData("CaboPoco_PlayersHouse_1F")]
    [InlineData("Postwick_PlayersHouse_1F")]
    [InlineData("VatraNucului_PlayersHouse_2F")]
    [InlineData("Motostoke_Boutique")]
    public void ARoomIsTheSameEveryTime(string name)
    {
        var map = MapDatabase.Get(name);
        Assert.Equal(name, map.Name);
        var (sheet, kit) = Build(map); var (again, kitAgain) = Build(map);
        Assert.Equal(kit.Solid.VertexCount, kitAgain.Solid.VertexCount);
        var a = sheet.ToCanvas(); var b = again.ToCanvas();
        Assert.Equal((a.Width, a.Height), (b.Width, b.Height));
        for (int y = 0; y < a.Height; y += 7) for (int x = 0; x < a.Width; x += 5) Assert.Equal(a.Get(x, y), b.Get(x, y));
    }
}
