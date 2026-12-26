using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The fourth pass over the grid's regions (style guide, "Great halls", "Street lamps", "Cities by night"): the looks of hideouts,
/// works, museums, offices, stores, game corners and stations, and the lamps of the towns whose maps have none.
/// </summary>
public class GreatHallsTests
{
    [Fact]
    public void EveryPartNamesARoomThatWearsItsLookAndEveryLookIsWorn()
    {
        var rooms = MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m.IsIndoors).ToList();
        var worn = new HashSet<string>();
        foreach (var room in rooms) if (HouseLooks.Of(room) is { } look && HouseLooks.IsHall(look)) worn.Add(look.Name);
        foreach (var (part, look) in HouseLooks.GreatHalls)
            Assert.True(rooms.Any(r => r.Name.Contains(part, StringComparison.Ordinal) && HouseLooks.Of(r) == look), $"no room of '{part}' is a {look.Name}");
        Assert.Equal(HouseLooks.Halls.Select(l => l.Name).Order(), worn.Order());
    }

    [Fact]
    public void AGreatHallHasNoRugAndItsFloorAndWallsAreCleanAndTheSameEveryTime()
    {
        foreach (var look in HouseLooks.Halls)
        {
            Assert.Equal(RugWeave.None, look.Weave);
            Assert.True(HouseLooks.IsHall(look));
            foreach (var paint in new Func<int, int, Color>[] { (x, y) => HouseLooks.FloorTexel(look, x, y), (x, y) => HouseLooks.PaperTexel(look, x % 16, Math.Min(y, 41)) })
            {
                // No more than one texel in a hundred stands alone, a colour none of its eight neighbours has
                int alone = 0;
                for (int y = 1; y < 127; y++)
                    for (int x = 1; x < 127; x++)
                    {
                        var c = paint(x, y);
                        Assert.Equal(c, paint(x, y));
                        bool any = false;
                        for (int j = -1; j <= 1 && !any; j++) for (int i = -1; i <= 1 && !any; i++) any = (i != 0 || j != 0) && paint(x + i, y + j).Equals(c);
                        if (!any) alone++;
                    }
                Assert.True(alone < 160, $"{look.Name}: {alone} texels stand alone");
            }
        }
    }

    [Fact]
    public void AHallsPaperMeetsItselfEverySixteenTexels()
    {
        foreach (var look in HouseLooks.Halls)
            for (int y = 0; y < 42; y++)
                for (int x = 0; x < 16; x++) Assert.Equal(HouseLooks.PaperTexel(look, x, y), HouseLooks.PaperTexel(look, x + 16, y));
    }

    private static readonly string[] Regions = { "Sinnoh", "Kanto", "Johto", "Hoenn" };

    [Fact]
    public void ATownsLampsStandOnWhatIsInTheWayAlready()
    {
        int lamps = 0;
        foreach (var region in Regions)
        {
            var map = MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);
            var found = StreetLights.In(map, new TileWindow(0, 0, map.Width, map.Height));
            lamps += found.Count;
            Assert.True(found.Count >= 10, $"{region}: {found.Count} lamps");
            foreach (var l in found)
            {
                Assert.True(map.IsSolid(l.X, l.Y), $"{region}: a lamp on open ground at {l.X},{l.Y}");
                Assert.True(map.AreaAt(l.X, l.Y)!.IsTown);
                Assert.Null(map.GetWarpAt(l.X, l.Y));
            }
            // Never two side by side
            foreach (var a in found) Assert.DoesNotContain(found, b => b != a && Math.Abs(a.X - b.X) + Math.Abs(a.Y - b.Y) < 3);
        }
        Assert.True(lamps > 100, $"{lamps} lamps in all");
    }

    [Fact]
    public void ChunksAgreeAboutTheLampsBetweenThem()
    {
        var map = MapDatabase.Get(RegionDatabase.Get("Kanto").OverworldMap!);
        var whole = StreetLights.In(map, new TileWindow(0, 0, map.Width, map.Height)).ToHashSet();
        var parts = new HashSet<StreetLights.Light>();
        for (int y = 0; y < map.Height; y += 32)
            for (int x = 0; x < map.Width; x += 32)
                if (map.Areas.Any(a => a.IsTown && map.AreaAt(Math.Min(x + 16, map.Width - 1), Math.Min(y + 16, map.Height - 1)) == a) || whole.Any(l => l.X / 32 == x / 32 && l.Y / 32 == y / 32))
                    parts.UnionWith(StreetLights.In(map, new TileWindow(x, y, 32, 32)));
        Assert.Equal(whole.OrderBy(l => l.Y).ThenBy(l => l.X), parts.OrderBy(l => l.Y).ThenBy(l => l.X));
    }

    [Fact]
    public void NobodyLightsARoomACaveOrAnOpenRegion()
    {
        foreach (var name in new[] { "PokemonCenter", "PlayerHouse", "OreburghGate1F" })
        {
            var map = MapDatabase.Get(name);
            Assert.Empty(StreetLights.In(map, new TileWindow(0, 0, map.Width, map.Height)));
        }
    }
}
