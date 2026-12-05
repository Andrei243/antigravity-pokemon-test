using PokemonPlatinumEngine.Audio;

namespace PokemonPlatinumTests;

/// <summary>
/// The mixer's music after <c>music stop</c> (found 2026-12-05): a song asked for again while it fades out after a
/// stop is to play, and a stop asked while a fanfare plays holds once the fanfare is over. A scene skipped by the
/// hold runs its <c>music "x"</c>, <c>music stop</c> and <c>music area</c> in one frame, which is the first of the
/// two; the second brought a stopped song back under a fanfare's tail.
/// </summary>
public class MusicStopTests
{
    private static float Peak(float[] samples) => samples.Length == 0 ? 0f : samples.Max(MathF.Abs);

    private static AudioMixer Playing(out Song song)
    {
        var mixer = new AudioMixer(Synthesizer.DsRate);
        song = MusicLibrary.Get("sinnoh/twinleaf")!;
        mixer.Play(song, night: false, immediate: true);
        Assert.True(Peak(MixRateTests.Render(mixer, 1.0)) > 0.001f, "the song sounds to begin with");
        return mixer;
    }

    [Fact]
    public void ASongAskedForAgainWhileItFadesOutAfterAStopGoesOnPlaying()
    {
        var mixer = Playing(out var song);
        mixer.Stop();                       // a script's `music stop`
        mixer.Play(song, night: false);     // and its `music area` in the same frame (a scene skipped)
        MixRateTests.Render(mixer, 2.0);    // the fade-out's length and more
        Assert.True(Peak(MixRateTests.Render(mixer, 2.0)) > 0.001f, "the music has gone silent for good");
    }

    [Fact]
    public void ASongStoppedAndNotAskedForAgainStaysSilent()
    {
        var mixer = Playing(out _);
        mixer.Stop();
        MixRateTests.Render(mixer, 2.0);
        Assert.True(Peak(MixRateTests.Render(mixer, 2.0)) < 0.001f, "a stopped song is still heard");
    }

    [Fact]
    public void TheSameSongAskedForWhileItPlaysIsNotStartedAgain()
    {
        // What the early return is for: walking from one area to another of the same song restarts nothing
        var once = Playing(out var song);
        var twice = Playing(out _);
        twice.Play(song, night: false);
        Assert.Equal(MixRateTests.Render(once, 1.0), MixRateTests.Render(twice, 1.0));
    }

    [Fact]
    public void AStopDuringAFanfareLeavesSilenceAfterIt()
    {
        var mixer = Playing(out _);
        mixer.PlayFanfare(MusicLibrary.Get("common/fanfare_heal")!);
        MixRateTests.Render(mixer, 0.3);
        mixer.Stop();                       // `music stop` while the fanfare plays
        MixRateTests.Render(mixer, 8.0);    // the fanfare over, and its tail
        Assert.True(Peak(MixRateTests.Render(mixer, 2.0)) < 0.001f, "the stopped music came back after the fanfare");
    }

    [Fact]
    public void AStopJustBeforeAFanfareHoldsToo()
    {
        var mixer = Playing(out _);
        mixer.Stop();
        mixer.PlayFanfare(MusicLibrary.Get("common/fanfare_heal")!);
        MixRateTests.Render(mixer, 8.3);
        Assert.True(Peak(MixRateTests.Render(mixer, 2.0)) < 0.001f, "the stopped music came back after the fanfare");
    }

    [Fact]
    public void WithNoStopTheMusicComesBackAfterAFanfareAndASongAskedForDuringItStarts()
    {
        var mixer = Playing(out _);
        mixer.PlayFanfare(MusicLibrary.Get("common/fanfare_heal")!);
        MixRateTests.Render(mixer, 8.3);
        Assert.True(Peak(MixRateTests.Render(mixer, 2.0)) > 0.001f, "the music never came back after the fanfare");

        // A stop, then another song, all while a fanfare plays: the new song is what is heard afterwards
        mixer.PlayFanfare(MusicLibrary.Get("common/fanfare_heal")!);
        MixRateTests.Render(mixer, 0.3);
        mixer.Stop();
        mixer.Play(MusicLibrary.Get("sinnoh/sandgem")!, night: false);
        MixRateTests.Render(mixer, 8.0);
        Assert.True(Peak(MixRateTests.Render(mixer, 2.0)) > 0.001f, "the song asked for after the stop never started");
    }
}
