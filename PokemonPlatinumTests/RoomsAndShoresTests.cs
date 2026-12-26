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
/// The third pass over the grid's regions (style guide, "Public rooms", "The air of a room", "Livelier land"): what is laid into
/// the floors of Centers, laboratories and Gyms, what moves in a room's air, moths, mist and whoever floats by, and the shores.
/// </summary>
public class RoomsAndShoresTests
{
    private static IEnumerable<Map> Rooms(InteriorStyle style) => MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m.IsIndoors && m.Interior == style && !RoomInTheRound.Is(m));

    private static WildMoment At(Map map, float x, float z, double now, float hour = 12f) => new(map, x, z, hour, FieldWeather.Clear, now, null, (a, b) => Relief.At(map, a, b));

    [Fact]
    public void ACentersBallLiesOnOpenFloorBeforeItsCounter()
    {
        int found = 0, asked = 0;
        foreach (var map in Rooms(InteriorStyle.PokemonCenter).Where(m => !m.Name.Contains("2F") && !m.Name.Contains("B1F")))
        {
            asked++;
            if (PublicFloors.BallOf(map) is not { } ball) continue;
            found++;
            for (int y = (int)(ball.Y - ball.Radius); y < ball.Y + ball.Radius; y++)
                for (int x = (int)(ball.X - ball.Radius); x < ball.X + ball.Radius; x++)
                {
                    Assert.False(map.IsSolid(x, y), $"{map.Name}: the ball lies under something at {x},{y}");
                    Assert.Null(map.GetWarpAt(x, y));
                }
        }
        Assert.True(found > asked * 2 / 3, $"{found} of {asked} Centers have their ball");
    }

    [Fact]
    public void AGymsCourtIsOpenLevelFloorAndAPuzzlesFloorIsItsOwn()
    {
        int courts = 0;
        foreach (var map in Rooms(InteriorStyle.Gym))
        {
            if (PublicFloors.CourtOf(map) is not { } at) continue;
            courts++;
            Assert.Null(map.Puzzle);
            Assert.True(at.Width is >= 5 and <= 11 && at.Height is >= 4 and <= 8, $"{map.Name}: a court of {at.Width} by {at.Height}");
            float level = Relief.At(map, at.X + 0.5f, at.Y + 0.5f);
            for (int y = at.Y; y < at.Y + at.Height; y++)
                for (int x = at.X; x < at.X + at.Width; x++)
                {
                    Assert.False(map.IsSolid(x, y), $"{map.Name}: the court runs under something at {x},{y}");
                    Assert.Equal(level, Relief.At(map, x + 0.5f, y + 0.5f));
                }
        }
        Assert.True(courts >= 8, $"{courts} courts");
        Assert.Null(PublicFloors.CourtOf(MapDatabase.Get("EternaGym")));
    }

    [Fact]
    public void AGymsPoolsMoveAndAPuzzlesWaterIsThePuzzles()
    {
        GroundBaker.BakeInterior(MapDatabase.Get("CeruleanCity_Gym"), out var pool);
        Assert.NotNull(pool);
        int wet = 0;
        for (int y = 0; y < pool!.Height; y += 4) for (int x = 0; x < pool.Width; x += 4) if (pool.Get(x, y).A > 0) wet++;
        Assert.True(wet > 200, $"{wet} wet texels in sixteen");
        GroundBaker.BakeInterior(MapDatabase.Get("PastoriaGym"), out var own);
        Assert.Null(own);
        GroundBaker.BakeInterior(MapDatabase.Get("PokemonCenter"), out var none);
        Assert.Null(none);
    }

    [Fact]
    public void ARoomsAirIsTheSameHoweverOftenItIsAskedAndStaysOverItsFloor()
    {
        int some = 0;
        foreach (var name in new[] { "CeruleanCity_Gym", "VermilionCity_Gym", "CinnabarIsland_Gym", "SnowpointGym", "Ecruteak_Gym", "Violet_Gym", "PlayerHouse", "OldChateau", "PokemonTower_2F", "PokemonCenter" })
        {
            var map = MapDatabase.Get(name);
            for (int i = 0; i < 20; i++)
            {
                var at = At(map, map.Width / 2f, map.Height / 2f, 5 + i * 2.3);
                List<WildQuad> first = new(), again = new();
                RoomLife.Quads(at, first);
                RoomLife.Quads(at, again);
                Assert.Equal(first, again);
                Assert.True(first.Count <= 60, $"{name}: {first.Count} pieces in its air");
                some += first.Count;
            }
        }
        Assert.True(some > 400, $"{some} pieces in all");
        // Nothing in a room that is stood in, and none of it out of doors
        foreach (var map in MapDatabase.MapNames.Select(MapDatabase.Get).Where(RoomInTheRound.Is).Take(20)) Assert.False(RoomLife.Lives(map));
        Assert.False(RoomLife.Lives(MapDatabase.Get("Sinnoh")));
    }

    [Fact]
    public void AGymsLightsKeepToItsFloor()
    {
        int lit = 0;
        foreach (var map in Rooms(InteriorStyle.Gym))
        {
            var spots = new List<RoomLife.Spot>();
            for (int i = 0; i < 12; i++) RoomLife.Spots(map, i * 3.1, spots);
            if (spots.Count == 0) continue;
            lit++;
            var (left, back) = map.RoomCorner();
            foreach (var s in spots) Assert.True(s.X > left && s.X < map.Width - 1 && s.Z > back && s.Z < map.Height - 1, $"{map.Name}: a light at {s.X},{s.Z}");
        }
        Assert.True(lit >= 15, $"{lit} Gyms lit");
    }

    [Fact]
    public void MothsComeAfterDarkAndMistLiesOnWaterAtDawn()
    {
        var sinnoh = MapDatabase.Get("Sinnoh");
        var lamp = sinnoh.Props.First(p => p.Type == PropType.LampPost);
        var lamps = new List<(float, float)> { (lamp.X + 0.5f, lamp.Y + 0.5f) };
        var moths = new List<WildQuad>();
        FieldWildlife.Moths(At(sinnoh, lamp.X, lamp.Y + 2, 9, 22f), lamps, moths);
        Assert.InRange(moths.Count, 2, 3);
        moths.Clear();
        FieldWildlife.Moths(At(sinnoh, lamp.X, lamp.Y + 2, 9, 22f) with { Weather = FieldWeather.Rain }, lamps, moths);
        Assert.Empty(moths);

        // A tile of the sea with nothing but water round it
        (int X, int Y) sea = default;
        for (int y = 600; y < 950 && sea == default; y += 3)
            for (int x = 100; x < 900 && sea == default; x += 3)
                if (Enumerable.Range(-6, 13).All(d => sinnoh.InBounds(x + d, y + d) && sinnoh.GetGroundTile(x + d, y + d) == TileType.Water && sinnoh.GetGroundTile(x - d, y + d) == TileType.Water)) sea = (x, y);
        Assert.NotEqual(default, sea);
        bool Misty(float hour) => Enumerable.Range(0, 20).Any(i => { var into = new List<WildQuad>(); FieldWildlife.Quads(At(sinnoh, sea.X, sea.Y, i * 4.0, hour), into); return into.Any(q => q.Cell == WildlifeArt.Mist); });
        Assert.True(Misty(6f));
        Assert.False(Misty(13f));
    }

    [Fact]
    public void WhoFloatsByComesAtTheirHoursAndHeedsNobody()
    {
        var sinnoh = MapDatabase.Get("Sinnoh");
        int Seen(float hour)
        {
            int n = 0;
            for (int i = 0; i < 60; i++)
            {
                List<Critter> who = new();
                List<WildQuad> quads = new();
                FieldCritters.Floaters(At(sinnoh, 200, 800, i * 5.0, hour), "Sinnoh", who, quads);
                Assert.Equal(who.Count, quads.Count);   // a shadow to each
                Assert.All(who, c => Assert.Equal("Drifloon", c.Species));
                n += who.Count;
            }
            return n;
        }
        Assert.True(Seen(19f) > 10);
        Assert.Equal(0, Seen(11f));
    }

    [Fact]
    public void AShoreMeetsItselfAcrossChunks()
    {
        // A beach and a lawn by the water in Sinnoh: the same shore baked in two windows, the ground and the water's mask alike
        var sinnoh = MapDatabase.Get("Sinnoh");
        foreach (var shore in new[] { TileType.Sand, TileType.Grass })
        {
        (int X, int Y) at = default;
        for (int y = 4; y < sinnoh.Height - 4 && at == default; y++)
            for (int x = 4; x < sinnoh.Width - 4 && at == default; x++)
                if (sinnoh.GetGroundTile(x, y) == shore && sinnoh.GetGroundTile(x + 1, y) == shore && sinnoh.GetGroundTile(x, y + 1) == TileType.Water && sinnoh.GetGroundTile(x + 1, y + 1) == TileType.Water) at = (x, y);
        Assert.NotEqual(default, at);
        var one = PixelGround.Bake(sinnoh, new TileWindow(at.X - 7, at.Y - 6, 14, 12), 2, true, out var water1);
        var two = PixelGround.Bake(sinnoh, new TileWindow(at.X - 3, at.Y - 3, 8, 8), 2, true, out var water2);
        for (int y = 0; y < 8 * 32; y++)
            for (int x = 0; x < 8 * 32; x++)
            {
                Assert.Equal(one.Get(x + 4 * 32, y + 3 * 32), two.Get(x, y));
                Assert.Equal(water1!.Get(x + 4 * 32, y + 3 * 32).A, water2!.Get(x, y).A);
            }
        }
    }
}
