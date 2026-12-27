using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's songs where the game asks for them (plan 46): every open area's is there and long enough, the plain and the
/// gorge have their own, and the two trials' songs keep the trials' own time, by day and by night, and are played from
/// the count-in until the screen is left.
/// </summary>
[Collection("Shared clocks and dice")]
public class CarpathiaSongTests
{
    [Fact]
    public void EveryOpenAreaPlaysASongThatIsThereAndThePlainAndTheGorgeHaveTheirOwn()
    {
        var areas = OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single().Areas;
        foreach (var area in areas)
        {
            var song = MusicLibrary.Get(area.Music!);
            Assert.True(song != null, $"{area.Key} asks for {area.Music}");
            Assert.True(song.Loops && song.LoopDuration() >= 25, area.Music);
        }
        string? Of(string key) => areas.Single(a => a.Key == key).Music;
        foreach (var key in new[] { "carpathia_route_13", "carpathia_route_12", "fierbatoarea" }) Assert.Equal("carpathia/campia", Of(key));
        Assert.Equal("carpathia/portile_de_arama", Of("portile_de_arama"));
        // The wooden north's three (CP23's third sitting): the village's with the roads to it, the old forest's, the monastery's
        foreach (var key in new[] { "carpathia_route_7", "sindrilesti", "carpathia_route_8" }) Assert.Equal("carpathia/sindrilesti", Of(key));
        Assert.Equal("carpathia/codrul_batran", Of("codrul_batran"));
        Assert.Equal("carpathia/zugrava", Of("zugrava"));
    }

    [Theory]
    [InlineData("carpathia/sindrilesti")]
    [InlineData("carpathia/codrul_batran")]
    [InlineData("carpathia/zugrava")]
    public void ASongOfTheNorthHasANightOfItsOwnAndLoopsOnWholeBars(string id)
    {
        var song = MusicLibrary.Get(id)!;
        Assert.True(song.HasNight, id);
        Assert.Equal(4 * Song.TicksPerQuarter, song.LoopTick); // one bar before the loop
        Assert.Equal(0, (song.EndTick - song.LoopTick) % (4 * Song.TicksPerQuarter));
    }

    [Theory]
    [InlineData(GameEngine.CalusSong, CalusDance.Tempo, CalusDance.CountIn, CalusDance.Beats)]
    [InlineData(GameEngine.ChoirMusic, ChoirSong.Tempo, ChoirSong.CountIn, ChoirSong.Beats)]
    public void ATrialsSongKeepsTheTrialsOwnTime(string id, double tempo, int countIn, int beats)
    {
        var song = MusicLibrary.Get(id)!;
        Assert.Equal(tempo, song.Tempo);
        // One arrangement: a night's slower tempo would part the beats from the steps
        Assert.False(song.HasNight);
        // The count-in stands before the loop, and nothing of the trial falls past the first time round
        Assert.Equal(countIn * Song.TicksPerQuarter, song.LoopTick);
        Assert.True(song.EndTick - song.LoopTick >= beats * Song.TicksPerQuarter);
    }

    [Fact]
    public void TheChorusSingsOnEveryEntryAndBreathesOnEveryRest()
    {
        var voices = MusicLibrary.Get(GameEngine.ChoirMusic)!.Tracks.Where(t => t.Instrument.Name == "choir").ToList();
        Assert.Equal(4, voices.Count);
        for (int beat = 0; beat < ChoirSong.Beats; beat++)
        {
            int tick = (beat + ChoirSong.CountIn) * Song.TicksPerQuarter;
            Assert.All(voices, v => Assert.Equal(!ChoirSong.IsRest(beat), v.Notes.Any(n => n.Tick == tick)));
            if (ChoirSong.IsRest(beat)) Assert.All(voices, v => Assert.DoesNotContain(v.Notes, n => n.Tick <= tick && n.Tick + n.Length > tick));
        }
    }

    [Fact]
    public void ATrialPlaysItsSongFromTheCountInAndTheFieldsComesBackAsItIsLeft() =>
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            string field = game.Map.BgmTrack!;

            game.CalusScreen.Open(new CalusDance(5));
            Trial(GameState.Calus, GameEngine.CalusSong);
            game.ChoirScreen.Open(new ChoirSong(5));
            Trial(GameState.Choir, GameEngine.ChoirMusic);

            void Trial(GameState state, string song)
            {
                game.State = state;
                AudioManager.SetHeard(null);
                Step(ActionFrame.None);
                Assert.DoesNotContain(song, AudioManager.Heard); // the brief is read over the field's own song
                Step(ActionFrame.Press(GameAction.Confirm));
                Assert.Contains(song, AudioManager.Heard);
                AudioManager.SetHeard(null);
                Step(ActionFrame.None);
                Step(ActionFrame.Press(GameAction.Cancel)); // given up
                Step(ActionFrame.None);
                Assert.Empty(AudioManager.Heard);           // its song goes on under the end's card
                Step(ActionFrame.Press(GameAction.Cancel)); // and left
                Assert.Equal(GameState.Overworld, game.State);
                Assert.Contains(field, AudioManager.Heard);
            }

            void Step(ActionFrame keys)
            {
                InputManager.Feed(keys);
                engine.Update(1f / 60f);
            }
        }, region: "Carpathia");
}
