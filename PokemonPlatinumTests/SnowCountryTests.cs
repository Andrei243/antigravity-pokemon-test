using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>Where the grid's snow country lies and what snow does there (style guide, "Livelier land", "Snow country").</summary>
public class SnowCountryTests
{
    private static Map The(string name)
    {
        var map = MapDatabase.Get(name)!;
        Assert.Equal(name, map.Name);
        return map;
    }

    [Theory]
    [InlineData("MtCoronetOutsideNorth")]
    [InlineData("MtCoronetOutsideSouth")]
    public void TheOpenFacesOfMtCoronetAreWhiteAllOver(string name)
    {
        var map = The(name);
        Assert.Contains(map.Areas, a => a.Snowbound);
        Assert.Equal(SnowCountry.Share.All, SnowCountry.In(map, new TileWindow(0, 0, Map.ChunkTiles, Map.ChunkTiles)));
        Assert.True(SnowCountry.On(map, 20, 20));
    }

    [Fact]
    public void TheLowlandsHaveNoneAndNeitherHasARoomACaveOrTheSummit()
    {
        var sinnoh = The("Sinnoh");
        var twinleaf = sinnoh.AreaBounds("twinleaf_town")!.Value;
        Assert.Equal(SnowCountry.Share.None, SnowCountry.In(sinnoh, new TileWindow(twinleaf.X, twinleaf.Y, Map.ChunkTiles, Map.ChunkTiles)));
        foreach (string name in new[] { "SnowpointPokemonCenter", "MtCoronet6F", "SpearPillar" })
            Assert.Equal(SnowCountry.Share.None, SnowCountry.In(The(name), new TileWindow(0, 0, 8, 8)));
    }

    [Fact]
    public void SnowHasAnEdgeThatIsTheSameFromWhateverChunkItIsAsked()
    {
        var map = The("Sinnoh");
        var route = map.AreaBounds("route_217")!.Value;
        // Along a row well past the route, from white into green: both are there, and asking again says the same
        int y = route.Y + route.Height / 2;
        var row = Enumerable.Range(route.X - 70, route.Width + 140).Where(x => x >= 0 && x < map.Width).Select(x => SnowCountry.On(map, x, y)).ToArray();
        Assert.Contains(true, row);
        Assert.Contains(false, row);
        Assert.Equal(row, Enumerable.Range(route.X - 70, route.Width + 140).Where(x => x >= 0 && x < map.Width).Select(x => SnowCountry.At(map, x + 0.5f, y + 0.5f)).ToArray());
    }

    [Fact]
    public void ACliffsBrowIsWhiteAndItsFootIsStone()
    {
        var face = SnowCountry.Cap(Crags.Face());
        for (int x = 0; x < face.Width; x++) Assert.Equal(SnowCountry.Lit, face.Get(x, 0));
        int stone = Enumerable.Range(0, face.Width).Count(x => face.Get(x, face.Height - 1) is var c && c.B <= c.R + 12);
        Assert.True(stone > face.Width / 2, $"{stone} of {face.Width} texels of the foot are stone");
    }

    [Fact]
    public void ItSnowsWhereAnAreaSaysSnow() => Assert.Equal(FieldWeather.Snow, Weathers.Of("Snow"));
}
