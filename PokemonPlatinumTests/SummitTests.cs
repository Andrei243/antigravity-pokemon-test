using System;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>Mt. Coronet's summit (style guide, "Spear Pillar"): its floor broken away in the picture alone, its sky, its clock and its stage.</summary>
public class SummitTests
{
    public static TheoryData<string> Summits => new() { "SpearPillar", "SpearPillarDistorted", "SpearPillarDialga", "SpearPillarPalkia" };

    private static Map The(string name)
    {
        var map = MapDatabase.Get(name)!;
        Assert.Equal(name, map.Name);
        return map;
    }

    [Theory, MemberData(nameof(Summits))]
    public void EveryTileThatIsWalkedStandsOnAWholeFloor(string name)
    {
        var map = The(name);
        var plan = Summit.Of(map);
        Assert.NotNull(plan);
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (map.IsSolid(x, y) || map.GetWarpAt(x, y) != null) continue;
                Assert.NotEqual(TileType.Void, map.GetGroundTile(x, y));
                for (int i = 0; i < Summit.Cells * Summit.Cells; i++)
                    Assert.Equal(2, plan!.At(x * Summit.Cells + i % Summit.Cells, y * Summit.Cells + i / Summit.Cells));
            }
    }

    [Theory, MemberData(nameof(Summits))]
    public void WhereTheFloorIsGoneNobodyCanStand(string name)
    {
        var map = The(name);
        var plan = Summit.Of(map)!;
        int gone = 0;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (map.GetGroundTile(x, y) != TileType.Void) continue;
                gone++;
                Assert.True(map.IsSolid(x, y), $"{name} ({x}, {y}) is nothing and open");
            }
        Assert.True(gone > 200, $"{name}'s floor has hardly broken");
        Assert.Equal(0, plan.At(-1, 3));
        Assert.Equal(0, plan.At(plan.Width * Summit.Cells, 3));
    }

    [Fact]
    public void NoOtherMapHasASummitsShape()
    {
        Assert.Null(Summit.LookOf(The("MtCoronet6F")));
        Assert.Null(Summit.Of(The("MtCoronet6F")));
    }

    [Theory, MemberData(nameof(Summits))]
    public void ABattleThereIsFoughtOnTheSummitsOwnStage(string name)
    {
        var map = The(name);
        var spec = ArenaSpec.For(map, 31, 30);
        Assert.Equal(BattleArena.Summit, spec.Kind);
        Assert.Equal(Summit.LookOf(map), spec.Summit);
        Assert.True(spec.Outdoors);
    }

    [Fact]
    public void TheHallOfOriginIsWholeUnderWhoeverWalksItAndHasItsOwnSkyAndStage()
    {
        var map = The("HallOfOrigin");
        Assert.Equal(SummitLook.Origin, Summit.LookOf(map));
        var plan = Summit.Of(map)!;
        int walked = 0;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (map.IsSolid(x, y)) continue;
                walked++;
                for (int i = 0; i < Summit.Cells * Summit.Cells; i++)
                    Assert.Equal(2, plan.At(x * Summit.Cells + i % Summit.Cells, y * Summit.Cells + i / Summit.Cells));
            }
        Assert.True(walked > 40, $"{walked} tiles of the hall are walked");
        var spec = ArenaSpec.For(map, 31, 40);
        Assert.Equal(BattleArena.Summit, spec.Kind);
        Assert.Equal(SummitLook.Origin, spec.Summit);
        // The clouds are left behind as the stair is climbed, and the light never goes out
        Assert.Equal(0f, OriginSky.Risen(52f));
        Assert.Equal(1f, OriginSky.Risen(30f));
        for (double t = 0; t < 21; t += 0.1) Assert.InRange(OriginSky.Pulse(3f, t), 0.05f, 1.6f);
    }

    [Fact]
    public void TheCameraLooksUpAtTheTwoLordsAndDownAgainAtTheThird()
    {
        Assert.Equal(0f, SummitSky.LooksUp(System.Numerics.Vector3.Zero));
        Assert.True(SummitSky.LooksUp(System.Numerics.Vector3.UnitX) is > 0.5f and < 1.2f);
        Assert.Equal(0f, SummitSky.LooksUp(System.Numerics.Vector3.One));
    }

    [Fact]
    public void OnlyDialgasAirRunsBack()
    {
        foreach (var look in new[] { SummitLook.Whole, SummitLook.Torn, SummitLook.Space }) Assert.Equal(41.25, SummitSky.Clock(look, 41.25));
        bool back = false, still = false;
        double before = SummitSky.Clock(SummitLook.Time, 0);
        for (double t = 0.05; t < 64; t += 0.05)
        {
            double now = SummitSky.Clock(SummitLook.Time, t);
            back |= now < before - 1e-6;
            still |= Math.Abs(now - before) < 1e-9;
            Assert.True(Math.Abs(now - before) < 0.35, $"the clock jumped at {t:0.00}");
            before = now;
        }
        Assert.True(back && still);
    }

    [Fact]
    public void TheLightInTheFloorNeverGoesOutAndTheCameraLooksAheadOnlyAtTheHead()
    {
        for (double t = 0; t < 30; t += 0.1)
            for (float r = 0; r < 24; r += 3)
                Assert.InRange(SummitSky.Pulse(r, t, SummitLook.Whole), 0.2f, 1.2f);
        Assert.Equal(0f, SummitSky.Ahead(30f));
        Assert.Equal(0f, SummitSky.Ahead(21f));
        Assert.Equal(3.4f, SummitSky.Ahead(12f), 3);
        float last = 0f;
        for (float z = 21f; z > 11f; z -= 0.25f)
        {
            Assert.True(SummitSky.Ahead(z) >= last && SummitSky.Ahead(z) - last < 0.25f);
            last = SummitSky.Ahead(z);
        }
    }

    [Fact]
    public void TheSeaOfCloudsGoesFromHourToHourWithoutAJump()
    {
        foreach (var look in Enum.GetValues<SummitLook>())
        {
            var before = SummitSky.ColoursAt(0f, look);
            for (float h = 0.05f; h <= 24f; h += 0.05f)
            {
                var now = SummitSky.ColoursAt(h, look);
                Assert.True((now.Mid - before.Mid).Length() < 0.06f, $"{look} at {h:0.00}");
                before = now;
            }
        }
    }

    [Fact]
    public void TheSkyTurnsWithWhoeverComesThroughAndIsTheHoursWithNobody()
    {
        var day = SummitSky.ColoursAt(12f, SummitLook.Whole);
        Assert.Equal(day, SummitSky.Stormed(day, 12f, System.Numerics.Vector3.Zero));
        Assert.NotEqual(day, SummitSky.Stormed(day, 12f, System.Numerics.Vector3.UnitX));
        var shadow = SummitSky.Stormed(day, 12f, System.Numerics.Vector3.One);
        Assert.True((shadow.Mid - SummitSky.ColoursAt(12f, SummitLook.Torn).Mid).Length() < 0.1f);
        foreach (string lord in new[] { "Dialga", "Palkia-Origin", "Giratina-Origin", "Arceus" }) Assert.True(Summit.IsLord(lord));
        Assert.False(Summit.IsLord("Mesprit"));
    }

    [Fact]
    public void TheWindIsHeardThere() =>
        Assert.Contains(FieldAmbience.Around(The("SpearPillar"), 31, 30), l => l.Bed == PokemonPlatinumEngine.Audio.AmbienceBed.Wind);

    public static TheoryData<string, string> Abroad => new()
    {
        { "BellTower_Roof", nameof(SummitLook.Roof) }, { "SkyPillar_Top", nameof(SummitLook.Pillar) }, { "MtSilverCave_Summit", nameof(SummitLook.Silver) }, { "WhirlIslands_LugiaCave", nameof(SummitLook.Deep) }
    };

    [Theory, MemberData(nameof(Abroad))]
    public void AHighPlaceOfAnotherRegionIsWholeUnderWhoeverWalksItAndHasItsOwnStage(string name, string expected)
    {
        var map = The(name);
        var look = Enum.Parse<SummitLook>(expected);
        Assert.Equal(look, Summit.LookOf(map));
        Assert.True(Summit.IsAbroad(look));
        var plan = Summit.Of(map)!;
        int walked = 0;
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (!plan.Dry(x, y) || map.GetWarpAt(x, y) != null) continue;
                walked++;
                for (int i = 0; i < Summit.Cells * Summit.Cells; i++)
                    Assert.NotEqual(0, plan.At(x * Summit.Cells + i % Summit.Cells, y * Summit.Cells + i / Summit.Cells));
                var spec = ArenaSpec.For(map, x, y);
                Assert.Equal(BattleArena.Summit, spec.Kind);
                Assert.Equal(look, spec.Summit);
            }
        Assert.True(walked > 10, $"{walked} tiles of {name} are walked");
    }

    [Fact]
    public void LugiasCavernHasNoHour()
    {
        var noon = ArtLook.ArenaRig(new ArenaSpec(BattleArena.Summit) { Summit = SummitLook.Deep }, 12f);
        var night = ArtLook.ArenaRig(new ArenaSpec(BattleArena.Summit) { Summit = SummitLook.Deep }, 1f);
        Assert.Equal(noon.Light.SunColor, night.Light.SunColor);
        Assert.Equal(noon.FogColor, night.FogColor);
    }
}
