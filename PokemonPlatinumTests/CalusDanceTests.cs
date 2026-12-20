using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Toma Lemnaru's căluș (plan 46 · CP23, its second sitting): the figure drawn from its seed, steps danced on their beat,
/// a stumble, the timing assists, the screen; the gym's leader asking it is CarpathiaTests'.
/// </summary>
public class CalusDanceTests
{
    [Fact]
    public void AFigureIsItsSeedsAndNeverTheSameStepThreeTimesRunning()
    {
        var a = new CalusDance(7);
        Assert.Equal(a.Figure, new CalusDance(7).Figure);
        Assert.NotEqual(a.Figure, new CalusDance(8).Figure);
        foreach (uint seed in new uint[] { 1, 2, 3, 99, 12345 })
        {
            var f = new CalusDance(seed).Figure;
            Assert.Equal(CalusDance.Beats, f.Count);
            for (int i = 2; i < f.Count; i++) Assert.False(f[i] == f[i - 1] && f[i] == f[i - 2], $"seed {seed} step {i}");
        }
    }

    [Fact]
    public void ADancerWhoKnowsTheFigurePassesWithEveryStep()
    {
        var dance = new CalusDance(3);
        Assert.True(CalusDance.Play(dance));
        Assert.Equal(CalusDance.Beats, dance.Hits);
        Assert.Equal(0, dance.Misses);
    }

    [Fact]
    public void StandingStillMissesEveryStepAndWrongStepsMissToo()
    {
        var still = new CalusDance(3);
        while (!still.Over) still.Step(null);
        Assert.False(still.Passed);
        Assert.Equal(CalusDance.Beats, still.Misses);

        // The wrong way on every beat's own frame
        var wrong = new CalusDance(3);
        while (!wrong.Over)
        {
            var right = wrong.AutopilotStep();
            wrong.Step(right is { } r ? (r == CalusStep.Left ? CalusStep.Right : CalusStep.Left) : null);
        }
        Assert.Equal(0, wrong.Hits);
    }

    [Fact]
    public void AStepLateWithinTheWindowCountsAndOnePastItDoesNot()
    {
        int window = new CalusDance(3).WindowFrames;
        var late = new CalusDance(3);
        PressFirstAt(late, CalusDance.FrameOf(0) + window);
        Assert.Equal(CalusMark.Hit, late.Marks[0]);

        var tooLate = new CalusDance(3);
        PressFirstAt(tooLate, CalusDance.FrameOf(0) + window + 1);
        Assert.Equal(CalusMark.Missed, tooLate.Marks[0]);

        // A press with no window open is a stumble on the beat to come
        var early = new CalusDance(3);
        PressFirstAt(early, CalusDance.FrameOf(0) - window - 3);
        Assert.Equal(CalusMark.Missed, early.Marks[0]);
    }

    [Fact]
    public void AnAssistWidensTheWindowAndAutomaticDancesTheSteps()
    {
        Assert.True(new CalusDance(3, TimingAssist.Generous).WindowFrames > new CalusDance(3).WindowFrames);
        var auto = new CalusDance(3, TimingAssist.Automatic);
        while (!auto.Over) auto.Step(null);
        Assert.True(auto.Passed);
        Assert.Equal(CalusDance.Beats, auto.Hits);
    }

    [Fact]
    public void TheScreenDancesBriefStepsAndEnd()
    {
        var screen = new CalusScreen();
        screen.Open(new CalusDance(5));
        Assert.Equal(CalusPhase.Brief, screen.Phase);
        screen.Confirm();
        Assert.Equal(CalusPhase.Dancing, screen.Phase);
        screen.Autopilot = true;
        for (int i = 0; i < 2000 && screen.Phase == CalusPhase.Dancing; i++) screen.Advance(1f / 60f, null);
        Assert.Equal(CalusPhase.Over, screen.Phase);
        Assert.True(screen.Passed);
        screen.Confirm(); // too soon: the end stands a moment
        Assert.True(screen.IsActive);
        screen.Advance(CalusScreen.EndHold, null);
        screen.Confirm();
        Assert.False(screen.IsActive);

        // Back out of the brief: nothing danced
        var gave = new CalusScreen();
        gave.Open(new CalusDance(5));
        gave.Cancel();
        Assert.False(gave.IsActive);
        Assert.False(gave.Passed);
    }

    private static void PressFirstAt(CalusDance dance, int frame)
    {
        while (dance.Frame < frame) dance.Step(null);
        dance.Step(dance.Figure[0]);
    }
}
