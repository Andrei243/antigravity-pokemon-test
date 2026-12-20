using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models;

/// <summary>A step of the căluș, as the stick gives it: a stamp to either side, a leap and a heel click.</summary>
public enum CalusStep { Left, Right, Leap, Click }

/// <summary>How a beat of the dance went.</summary>
public enum CalusMark { Waiting, Hit, Missed }

/// <summary>
/// Toma Lemnaru's trial (plan 46 · CP23, its second sitting; <c>docs/mechanics/rulings.md</c>, "Carpathia's wooden
/// north"; style guide, "The căluș"): the căluș danced on the stick, our own rhythm task. Toma calls a figure of
/// <see cref="Beats"/> steps at <see cref="Tempo"/> beats a minute, a step on every beat; each is danced by the stick's
/// way pressed within <see cref="BeatWindow"/> of its beat (twice as long under a timing assist, and pressed for the
/// player under Automatic, since the trial is set against nobody). The figure passes with <see cref="ToPass"/> steps
/// danced. GPU-free, thirty frames a second: <see cref="Step"/> a frame with the step pressed in it (null for none), the
/// figure drawn from the seed, so a dance is a pure function of its seed and the presses.
/// </summary>
public sealed class CalusDance
{
    public const int FramesPerSecond = 30;
    /// <summary>The dance's beats a minute: a quick căluș.</summary>
    public const double Tempo = 120;
    /// <summary>The steps of a figure.</summary>
    public const int Beats = 24;
    /// <summary>The steps it takes to pass.</summary>
    public const int ToPass = 18;
    /// <summary>How far off its beat a step still counts, in seconds (doubled under a timing assist).</summary>
    public const float BeatWindow = 0.12f;
    /// <summary>The bar of four beats Toma counts in before the first step.</summary>
    public const int CountIn = 4;

    public TimingAssist Assist { get; }
    /// <summary>The figure Toma calls, a step to a beat.</summary>
    public IReadOnlyList<CalusStep> Figure => figure;
    /// <summary>How each beat went.</summary>
    public IReadOnlyList<CalusMark> Marks => marks;
    public int Frame { get; private set; }
    public int Hits { get; private set; }
    public int Misses { get; private set; }
    public bool Over { get; private set; }
    public bool Passed => Over && Hits >= ToPass;

    private readonly CalusStep[] figure = new CalusStep[Beats];
    private readonly CalusMark[] marks = new CalusMark[Beats];

    public CalusDance(uint seed, TimingAssist assist = TimingAssist.Off)
    {
        Assist = assist;
        uint s = seed | 1u;
        uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
        // The figure: a stamp to either side mostly, a leap or a click now and then, never the same step three times running
        for (int i = 0; i < Beats; i++)
        {
            CalusStep step;
            do
            {
                uint r = Next() % 10;
                step = r < 4 ? CalusStep.Left : r < 8 ? CalusStep.Right : r < 9 ? CalusStep.Leap : CalusStep.Click;
            }
            while (i >= 2 && figure[i - 1] == step && figure[i - 2] == step);
            figure[i] = step;
        }
    }

    /// <summary>Frames between two beats.</summary>
    public static double FramesPerBeat => FramesPerSecond * 60.0 / Tempo;

    /// <summary>The frame of beat <paramref name="beat"/>'s middle (the count-in comes first).</summary>
    public static int FrameOf(int beat) => (int)Math.Round((beat + CountIn) * FramesPerBeat);

    /// <summary>Frames a step may come either side of its beat.</summary>
    public int WindowFrames => (int)Math.Round(TimingAssists.Window(BeatWindow, Assist) * FramesPerSecond);

    /// <summary>The frame the dance ends at: the last beat's window shut, and a beat more for the bow.</summary>
    public static int LastFrame => FrameOf(Beats) + (int)FramesPerBeat;

    /// <summary>The beat whose window is open at this frame, or -1.</summary>
    public int OpenBeat
    {
        get
        {
            int nearest = (int)Math.Round(Frame / FramesPerBeat) - CountIn;
            if (nearest < 0 || nearest >= Beats) return -1;
            return Math.Abs(Frame - FrameOf(nearest)) <= WindowFrames ? nearest : -1;
        }
    }

    /// <summary>One frame of the dance with the step pressed in it, if any. Says whether a beat was marked.</summary>
    public CalusMark Step(CalusStep? pressed)
    {
        if (Over) return CalusMark.Waiting;
        var result = CalusMark.Waiting;
        int open = OpenBeat;
        if (open >= 0 && marks[open] == CalusMark.Waiting)
        {
            bool windowOpen = Frame >= FrameOf(open) - WindowFrames;
            bool auto = TimingAssists.Pressed(false, windowOpen, Assist);
            var step = auto ? figure[open] : pressed;
            if (step is { } s)
            {
                result = s == figure[open] ? CalusMark.Hit : CalusMark.Missed;
                Mark(open, result);
            }
        }
        // A step pressed with no window open is a stumble on the beat to come, unless the assist makes the steps
        else if (pressed != null && TimingAssists.EarlyPressCounts(Assist) && NextWaiting() is int next and >= 0)
        {
            result = CalusMark.Missed;
            Mark(next, result);
        }
        // A window shut on a beat nobody danced
        for (int b = 0; b < Beats; b++)
            if (marks[b] == CalusMark.Waiting && Frame > FrameOf(b) + WindowFrames)
            {
                Mark(b, CalusMark.Missed);
                result = CalusMark.Missed;
            }
        Frame++;
        if (Frame >= LastFrame) Over = true;
        return result;
    }

    private int? NextWaiting()
    {
        for (int b = 0; b < Beats; b++)
            if (marks[b] == CalusMark.Waiting) return b;
        return null;
    }

    private void Mark(int beat, CalusMark mark)
    {
        marks[beat] = mark;
        if (mark == CalusMark.Hit) Hits++;
        else Misses++;
    }

    /// <summary>The dance played to its end by a dancer who presses each step on its beat (a headless game's, the harness's).</summary>
    public static bool Play(CalusDance dance)
    {
        while (!dance.Over) dance.Step(dance.AutopilotStep());
        return dance.Passed;
    }

    /// <summary>What a dancer who knows the figure presses this frame: the beat's step on its very frame.</summary>
    public CalusStep? AutopilotStep()
    {
        int nearest = (int)Math.Round(Frame / FramesPerBeat) - CountIn;
        return nearest >= 0 && nearest < Beats && Frame == FrameOf(nearest) && marks[nearest] == CalusMark.Waiting ? figure[nearest] : null;
    }
}
