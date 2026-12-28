using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// The castle's own song (plan 46 · CP25's owed song): the open area of Cetatea Corbului and the keep's floors and roof
/// play it, not the coast's nor the town's, and it has a night of its own.
/// </summary>
[Collection("Shared clocks and dice")]
public class CarpathiaCastleSongTests
{
    private const string Song_ = "carpathia/cetatea_corbului";

    [Fact]
    public void TheCastleAndItsKeepPlayTheCastlesSong()
    {
        var area = OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single().Areas.Single(a => a.Key == "cetatea_corbului");
        Assert.Equal(Song_, area.Music);
        foreach (var floor in new[] { "Keep1F", "Keep2F", "Keep3F", "KeepRoof" })
            Assert.Equal(Song_, MapDatabase.Get($"CetateaCorbului_{floor}").BgmTrack);
    }

    [Fact]
    public void TheCastlesSongHasANightOfItsOwnAndLoopsOnWholeBars()
    {
        var song = MusicLibrary.Get(Song_)!;
        Assert.True(song.HasNight);
        Assert.True(song.Loops && song.LoopDuration() >= 25);
        Assert.Equal(4 * Song.TicksPerQuarter, song.LoopTick);
        Assert.Equal(0, (song.EndTick - song.LoopTick) % (4 * Song.TicksPerQuarter));
    }
}
