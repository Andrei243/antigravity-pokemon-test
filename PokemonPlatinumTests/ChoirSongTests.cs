using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Lavinia Cântărescu's choir (plan 46 · CP24, its second sitting): the song drawn from its seed with its rests,
/// entries cued on their beat, coming in early, the timing assists, the screen; the gym's leader asking it is
/// CarpathiaTests'.
/// </summary>
public class ChoirSongTests
{
    [Fact]
    public void ASongIsItsSeedsWithItsRestsAndNeverOneVoiceFourTimesRunning()
    {
        var a = new ChoirSong(7);
        Assert.Equal(a.Song, new ChoirSong(7).Song);
        Assert.NotEqual(a.Song, new ChoirSong(8).Song);
        foreach (uint seed in new uint[] { 1, 2, 3, 99, 12345 })
        {
            var s = new ChoirSong(seed).Song;
            Assert.Equal(ChoirSong.Beats, s.Count);
            Assert.Equal(ChoirSong.Cues, s.Count(v => v != null));
            for (int i = 0; i < s.Count; i++) Assert.Equal(ChoirSong.IsRest(i), s[i] == null);
            for (int i = 3; i < s.Count; i++)
                Assert.False(s[i] != null && s[i] == s[i - 1] && s[i] == s[i - 2] && s[i] == s[i - 3], $"seed {seed} beat {i}");
            Assert.Equal(3, s.Where(v => v != null).Distinct().Count());
        }
    }

    [Fact]
    public void AConductorWhoKnowsTheSongCuesEveryEntry()
    {
        var song = new ChoirSong(3);
        Assert.True(ChoirSong.Play(song));
        Assert.Equal(ChoirSong.Cues, song.Hits);
        Assert.Equal(0, song.Misses);
        Assert.Equal(1f, song.InTime);
    }

    [Fact]
    public void StandingStillMissesEveryEntryAndTheWrongVoiceMissesToo()
    {
        var still = new ChoirSong(3);
        while (!still.Over) still.Step(null);
        Assert.False(still.Passed);
        Assert.Equal(ChoirSong.Cues, still.Misses);

        var wrong = new ChoirSong(3);
        while (!wrong.Over)
        {
            var right = wrong.AutopilotCue();
            wrong.Step(right is { } r ? (r == ChoirVoice.Low ? ChoirVoice.High : ChoirVoice.Low) : null);
        }
        Assert.Equal(0, wrong.Hits);
    }

    [Fact]
    public void AnEntryLateWithinTheWindowCountsAndOnePastItOrInARestDoesNot()
    {
        int first = FirstEntry(new ChoirSong(3));
        int window = new ChoirSong(3).WindowFrames;
        var late = new ChoirSong(3);
        CueAt(late, ChoirSong.FrameOf(first) + window, first);
        Assert.Equal(ChoirMark.Hit, late.Marks[first]);

        var tooLate = new ChoirSong(3);
        CueAt(tooLate, ChoirSong.FrameOf(first) + window + 1, first);
        Assert.Equal(ChoirMark.Missed, tooLate.Marks[first]);

        // A voice cued in the first rest comes in early on the entry after it
        var song = new ChoirSong(3);
        CueAt(song, ChoirSong.FrameOf(7), 8);
        Assert.Equal(ChoirMark.Missed, song.Marks[8]);
        Assert.Equal(ChoirMark.Waiting, song.Marks[7]);
    }

    [Fact]
    public void AnAssistWidensTheWindowAndAutomaticCuesTheEntries()
    {
        Assert.True(new ChoirSong(3, TimingAssist.Generous).WindowFrames > new ChoirSong(3).WindowFrames);
        var auto = new ChoirSong(3, TimingAssist.Automatic);
        while (!auto.Over) auto.Step(null);
        Assert.True(auto.Passed);
        Assert.Equal(ChoirSong.Cues, auto.Hits);
    }

    [Fact]
    public void TheScreenLeadsBriefSongAndEnd()
    {
        var screen = new ChoirScreen();
        screen.Open(new ChoirSong(5));
        Assert.Equal(ChoirPhase.Brief, screen.Phase);
        screen.Confirm();
        Assert.Equal(ChoirPhase.Singing, screen.Phase);
        screen.Autopilot = true;
        bool sawAHit = false;
        for (int i = 0; i < 3000 && screen.Phase == ChoirPhase.Singing; i++)
        {
            screen.Advance(1f / 60f, null);
            // The first entry cued is the song's first, and the singers who rise are its voice
            if (screen.Happened == ChoirMark.Hit && !sawAHit)
            {
                sawAHit = true;
                Assert.Equal(screen.Song!.Song[FirstEntry(screen.Song)], screen.LastVoice);
            }
        }
        Assert.True(sawAHit);
        Assert.Equal(ChoirPhase.Over, screen.Phase);
        Assert.True(screen.Passed);
        screen.Confirm(); // too soon: the end stands a moment
        Assert.True(screen.IsActive);
        screen.Advance(ChoirScreen.EndHold, null);
        screen.Confirm();
        Assert.False(screen.IsActive);

        var gave = new ChoirScreen();
        gave.Open(new ChoirSong(5));
        gave.Cancel();
        Assert.False(gave.IsActive);
        Assert.False(gave.Passed);
    }

    private static int FirstEntry(ChoirSong song)
    {
        for (int b = 0; b < ChoirSong.Beats; b++)
            if (song.Song[b] != null) return b;
        return -1;
    }

    private static void CueAt(ChoirSong song, int frame, int beat)
    {
        while (song.Frame < frame) song.Step(null);
        song.Step(song.Song[beat]);
    }
}
