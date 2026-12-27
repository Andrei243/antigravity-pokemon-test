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
/// The sixth pass over the grid's regions (style guide, "Livelier land", "Squares and door paths" and "Garlands"): what is laid
/// into the towns' ground, and what is strung between their lamps.
/// </summary>
public class TownGroundTests
{
    private static readonly string[] Regions = { "Sinnoh", "Kanto", "Johto", "Hoenn", "Unova" };
    private static Map Overworld(string region) => MapDatabase.Get(RegionDatabase.Get(region).OverworldMap!);

    [Fact]
    public void ARoundLiesOnOpenGroundOfOneTown()
    {
        var designs = new HashSet<TownGround.Design>();
        foreach (var region in Regions)
        {
            var map = Overworld(region);
            var rounds = TownGround.Of(map).Rounds;
            Assert.True(rounds.Count >= 4, $"{region}: {rounds.Count} rounds");
            foreach (var r in rounds)
            {
                designs.Add(r.What);
                var town = map.AreaAt((int)r.X, (int)r.Y);
                Assert.True(town!.IsTown);
                float level = Relief.At(map, r.X, r.Y);
                for (int y = (int)MathF.Floor(r.Y - r.Radius); y <= (int)(r.Y + r.Radius); y++)
                    for (int x = (int)MathF.Floor(r.X - r.Radius); x <= (int)(r.X + r.Radius); x++)
                    {
                        Assert.False(map.IsSolid(x, y), $"{region}: the round at {r.X},{r.Y} runs under something at {x},{y}");
                        Assert.True(map.GetGroundTile(x, y) is TileType.Path or TileType.Dirt or TileType.Sand or TileType.Paving);
                        Assert.Equal(level, Relief.At(map, x + 0.5f, y + 0.5f), 1);
                    }
                Assert.DoesNotContain(rounds, o => o != r && MathF.Abs(o.X - r.X) + MathF.Abs(o.Y - r.Y) < o.Radius + r.Radius);
            }
        }
        Assert.Equal(3, designs.Count);
    }

    [Fact]
    public void SteppingStonesLeadFromADoorAndChalkLiesOnPaving()
    {
        foreach (var region in Regions)
        {
            var map = Overworld(region);
            var laid = TownGround.Of(map);
            Assert.True(laid.Slabs.Count > 100, $"{region}: {laid.Slabs.Count} stones");
            var doors = MapStructures.BuildingsOf(map).SelectMany(b => b.Doors.Select(d => (d.X, b.Y1))).ToHashSet();
            foreach (var s in laid.Slabs)
            {
                int x = s.X / 32, y = s.Y / 32;
                Assert.False(map.IsSolid(x, y));
                Assert.True(Enumerable.Range(1, 5).Any(up => doors.Contains((x, y - up))), $"{region}: a stone at {x},{y} leads from no door");
                Assert.True(s.X % 32 + s.Width <= 32 && s.Y % 32 + s.Height <= 32);
            }
            foreach (var k in laid.Chalks) for (int j = 0; j < (k.What == 0 ? 3 : 1); j++) Assert.Equal(TileType.Paving, map.GetGroundTile(k.X, k.Y + j));
        }
    }

    [Fact]
    public void TheGroundIsTheSameWhicheverChunkItIsBakedWith()
    {
        // A square with its round, and a beach with its ripples
        foreach (var (region, what) in new[] { ("Johto", TownGround.Design.Raked), ("Johto", TownGround.Design.Shells), ("Kanto", TownGround.Design.Compass) })
        {
            var map = Overworld(region);
            var r = TownGround.Of(map).Rounds.First(r => r.What == what);
            int x = (int)r.X, y = (int)r.Y;
            var one = PixelGround.Bake(map, new TileWindow(x - 6, y - 6, 12, 12), 2, true, out _);
            var two = PixelGround.Bake(map, new TileWindow(x - 1, y - 2, 6, 7), 2, true, out _);
            for (int ty = 0; ty < 7 * 32; ty++) for (int tx = 0; tx < 6 * 32; tx++) Assert.Equal(one.Get(tx + 5 * 32, ty + 4 * 32), two.Get(tx, ty));
        }
    }

    [Fact]
    public void ARoundIsPaintedInBlocksOfTwo()
    {
        foreach (var what in Enum.GetValues<TownGround.Design>())
        {
            var r = new TownGround.Round(4, 4, 3.5f, what, 7);
            var ground = new Color(220, 200, 160, 255);
            int laid = 0;
            for (int y = 0; y < 256; y += 2)
                for (int x = 0; x < 256; x += 2)
                {
                    var c = TownGround.RoundTexel(r, x, y, ground);
                    if (c != null) laid++;
                    Assert.Equal(c, TownGround.RoundTexel(r, x + 1, y, ground));
                    Assert.Equal(c, TownGround.RoundTexel(r, x, y + 1, ground));
                }
            Assert.True(laid > 100, $"{what}: {laid}");
        }
    }

    private static List<(float X, float Z)> LampsOf(Map map) => map.Props.Where(p => p.Type == PropType.LampPost).Select(p => (p.X + 0.5f, p.Y + 0.5f))
        .Concat(StreetLights.In(map, new TileWindow(0, 0, map.Width, map.Height)).Select(l => (l.X + 0.5f + l.Aside, l.Y + 0.5f))).ToList();

    [Fact]
    public void AGarlandHangsBetweenTwoLampsWithNothingTallInItsWay()
    {
        int all = 0, pennants = 0;
        foreach (var region in Regions)
        {
            var map = Overworld(region);
            var lamps = LampsOf(map);
            var found = Garlands.Between(map, lamps);
            Assert.Equal(found, Garlands.Between(map, lamps));
            all += found.Count;
            pennants += found.Count(g => g.Pennants);
            foreach (var g in found)
            {
                Assert.Contains((g.X0, g.Z0), lamps);
                Assert.Contains((g.X1, g.Z1), lamps);
                Assert.InRange(g.X1 - g.X0, 2.9f, 9.2f);
                Assert.True(map.AreaAt((int)g.X0, (int)g.Z0)!.IsTown);
                for (float x = g.X0 + 0.5f; x < g.X1; x += 0.5f) Assert.False(map.GetGroundTile((int)x, (int)(g.Z0 + (g.Z1 - g.Z0) * (x - g.X0) / (g.X1 - g.X0))) is TileType.Tree or TileType.Wall);
            }
        }
        Assert.True(all > 80 && pennants > 20 && pennants < all, $"{all} garlands, {pennants} with pennants");
    }

    [Fact]
    public void AGarlandsKnotsStayOverEverybodysHead()
    {
        const float vs = 1.94f;
        foreach (float length in new[] { 2.9f, 5f, 9.2f })
            for (int i = 0; i < 20; i++)
            {
                var g = new Garlands.Garland(10, 5, 10 + length, 6, 33, true);
                List<Garlands.Knot> one = new(), two = new();
                Garlands.Knots(g, i * 0.7, 2f, vs, one);
                Garlands.Knots(g, i * 0.7, 2f, vs, two);
                Assert.Equal(one, two);
                Assert.True(one.Count <= 27);
                Assert.Equal(Garlands.Nothing, one[0].Hangs);
                Assert.Contains(one, k => k.Hangs == Garlands.Bulb);
                // A person's card stands forty rows and a little
                Assert.All(one, k => Assert.True(k.At.Y - 2f > 41f / 32f * vs, $"a garland {length} long hangs at {(k.At.Y - 2f) / vs * 32f} rows"));
            }
    }
}
