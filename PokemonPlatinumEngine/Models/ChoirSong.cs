using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models;

/// <summary>The three voices of Lavinia's chorus, as the stick cues them: the low voices left, the middle up, the high right.</summary>
public enum ChoirVoice { Low, Middle, High }

/// <summary>How a cue of the song went.</summary>
public enum ChoirMark { Waiting, Hit, Missed }

/// <summary>
/// Lavinia Cântărescu's trial (plan 46 · CP24, its second sitting; <c>docs/mechanics/rulings.md</c>, "The capital's
/// opera"; style guide, "The choir"): the player leads a chorus of Pokémon through a song, our own rhythm task. The
/// song is <see cref="Cues"/> entries at <see cref="Tempo"/> beats a minute, one on each of its beats but the rests
/// (every fourth bar's last beat, where the chorus breathes); each entry is one of the three voices, cued by the
/// stick's way pressed within <see cref="BeatWindow"/> of its beat (twice as long under a timing assist, and pressed
/// for the player under Automatic, since the trial is set against nobody). The chorus keeps in time while
/// <see cref="ToPass"/> entries are cued. GPU-free, thirty frames a second: <see cref="Step"/> a frame with the voice
/// cued in it (null for none), the song drawn from the seed, so a performance is a pure function of its seed and the
/// presses.
/// </summary>
public sealed class ChoirSong
{
    public const int FramesPerSecond = 30;
    /// <summary>The song's beats a minute: a slow, singing time.</summary>
    public const double Tempo = 96;
    /// <summary>The beats of the song, rests counted.</summary>
    public const int Beats = 32;
    /// <summary>The entries cued: every beat but the four rests.</summary>
    public const int Cues = Beats - Beats / 8;
    /// <summary>The entries it takes for the chorus to keep in time.</summary>
    public const int ToPass = 21;
    /// <summary>How far off its beat an entry still counts, in seconds (doubled under a timing assist).</summary>
    public const float BeatWindow = 0.14f;
    /// <summary>The bar of four beats Lavinia beats in before the first entry.</summary>
    public const int CountIn = 4;

    public TimingAssist Assist { get; }
    /// <summary>The song: a voice to a beat, or null for a rest.</summary>
    public IReadOnlyList<ChoirVoice?> Song => song;
    /// <summary>How each beat went (a rest stays <see cref="ChoirMark.Waiting"/>).</summary>
    public IReadOnlyList<ChoirMark> Marks => marks;
    public int Frame { get; private set; }
    public int Hits { get; private set; }
    public int Misses { get; private set; }
    public bool Over { get; private set; }
    public bool Passed => Over && Hits >= ToPass;

    private readonly ChoirVoice?[] song = new ChoirVoice?[Beats];
    private readonly ChoirMark[] marks = new ChoirMark[Beats];

    /// <summary>Whether a beat is one of the song's rests: the last of every second bar.</summary>
    public static bool IsRest(int beat) => beat % 8 == 7;

    public ChoirSong(uint seed, TimingAssist assist = TimingAssist.Off)
    {
        Assist = assist;
        uint s = seed | 1u;
        uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
        // The melody walks among the voices: mostly a step to a neighbour or the same again, now and then a leap from
        // one end to the other, never the same voice four times running
        int at = (int)(Next() % 3);
        for (int i = 0; i < Beats; i++)
        {
            if (IsRest(i)) { song[i] = null; continue; }
            int next;
            do
            {
                uint r = Next() % 10;
                next = r < 3 ? at : r < 8 ? at + (Next() % 2 == 0 ? 1 : -1) : 2 - at;
                next = Math.Clamp(next, 0, 2);
            }
            while (i >= 3 && song[i - 1] is { } a && song[i - 2] is { } b && song[i - 3] is { } c && (int)a == next && (int)b == next && (int)c == next);
            at = next;
            song[i] = (ChoirVoice)next;
        }
    }

    /// <summary>Frames between two beats.</summary>
    public static double FramesPerBeat => FramesPerSecond * 60.0 / Tempo;

    /// <summary>The frame of beat <paramref name="beat"/>'s middle (the count-in comes first).</summary>
    public static int FrameOf(int beat) => (int)Math.Round((beat + CountIn) * FramesPerBeat);

    /// <summary>Frames an entry may come either side of its beat.</summary>
    public int WindowFrames => (int)Math.Round(TimingAssists.Window(BeatWindow, Assist) * FramesPerSecond);

    /// <summary>The frame the song ends at: the last beat's window shut, and a beat more for the bow.</summary>
    public static int LastFrame => FrameOf(Beats) + (int)FramesPerBeat;

    /// <summary>The entry (never a rest) whose window is open at this frame, or -1.</summary>
    public int OpenBeat
    {
        get
        {
            int nearest = (int)Math.Round(Frame / FramesPerBeat) - CountIn;
            if (nearest < 0 || nearest >= Beats || IsRest(nearest)) return -1;
            return Math.Abs(Frame - FrameOf(nearest)) <= WindowFrames ? nearest : -1;
        }
    }

    /// <summary>One frame of the song with the voice cued in it, if any. Says whether an entry was marked.</summary>
    public ChoirMark Step(ChoirVoice? cued)
    {
        if (Over) return ChoirMark.Waiting;
        var result = ChoirMark.Waiting;
        int open = OpenBeat;
        if (open >= 0 && marks[open] == ChoirMark.Waiting)
        {
            bool windowOpen = Frame >= FrameOf(open) - WindowFrames;
            bool auto = TimingAssists.Pressed(false, windowOpen, Assist);
            var voice = auto ? song[open] : cued;
            if (voice is { } v)
            {
                result = v == song[open] ? ChoirMark.Hit : ChoirMark.Missed;
                Mark(open, result);
            }
        }
        // A voice cued with no window open (a rest among them) comes in early on the entry to come, unless the assist cues them
        else if (cued != null && TimingAssists.EarlyPressCounts(Assist) && NextWaiting() is int next and >= 0)
        {
            result = ChoirMark.Missed;
            Mark(next, result);
        }
        // A window shut on an entry nobody cued
        for (int b = 0; b < Beats; b++)
            if (!IsRest(b) && marks[b] == ChoirMark.Waiting && Frame > FrameOf(b) + WindowFrames)
            {
                Mark(b, ChoirMark.Missed);
                result = ChoirMark.Missed;
            }
        Frame++;
        if (Frame >= LastFrame) Over = true;
        return result;
    }

    private int? NextWaiting()
    {
        for (int b = 0; b < Beats; b++)
            if (!IsRest(b) && marks[b] == ChoirMark.Waiting) return b;
        return null;
    }

    private void Mark(int beat, ChoirMark mark)
    {
        marks[beat] = mark;
        if (mark == ChoirMark.Hit) Hits++;
        else Misses++;
    }

    /// <summary>The song led to its end by a conductor who cues each entry on its beat (a headless game's, the harness's).</summary>
    public static bool Play(ChoirSong song)
    {
        while (!song.Over) song.Step(song.AutopilotCue());
        return song.Passed;
    }

    /// <summary>What a conductor who knows the song cues this frame: the beat's voice on its very frame.</summary>
    public ChoirVoice? AutopilotCue()
    {
        int nearest = (int)Math.Round(Frame / FramesPerBeat) - CountIn;
        return nearest >= 0 && nearest < Beats && Frame == FrameOf(nearest) && marks[nearest] == ChoirMark.Waiting ? song[nearest] : null;
    }

    /// <summary>How in time the chorus sounds now, 0 to 1: the share of the entries so far that were cued.</summary>
    public float InTime => Hits + Misses == 0 ? 1f : Hits / (float)(Hits + Misses);
}
