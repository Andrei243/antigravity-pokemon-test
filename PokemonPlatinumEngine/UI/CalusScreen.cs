using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.UI;

/// <summary>Where the căluș's screen is.</summary>
public enum CalusPhase { Brief, Dancing, Over }

/// <summary>
/// Toma's trial on a screen of its own (plan 46 · CP23, its second sitting; style guide, "The căluș"): the brief, the
/// dance a frame at a time and how it went. GPU-free: <see cref="Confirm"/>, <see cref="Cancel"/> and
/// <see cref="Advance"/> take the step pressed as a plain value.
/// </summary>
public sealed class CalusScreen
{
    /// <summary>How long the end stands before it may be put away.</summary>
    public const float EndHold = 0.6f;

    public bool IsActive { get; private set; }
    public CalusPhase Phase { get; private set; }
    public float PhaseTime { get; private set; }
    public CalusDance? Dance { get; private set; }
    public bool Passed => Dance?.Passed == true;
    /// <summary>The autopilot's feet (a tool's: the harness's shots).</summary>
    public bool Autopilot { get; set; }
    /// <summary>What the frames of the last <see cref="Advance"/> brought: a step danced, a step missed.</summary>
    public CalusMark Happened { get; private set; }
    /// <summary>Seconds since the last step was marked, and how (for the stamp's flash).</summary>
    public float SinceMark { get; private set; } = 99f;
    public CalusMark LastMark { get; private set; }

    private float carry;
    private CalusStep? held;

    public void Open(CalusDance dance)
    {
        Dance = dance;
        IsActive = true;
        Autopilot = false;
        SinceMark = 99f;
        Happened = CalusMark.Waiting;
        Begin(CalusPhase.Brief);
    }

    private void Begin(CalusPhase phase)
    {
        Phase = phase;
        PhaseTime = 0f;
        carry = 0f;
        held = null;
    }

    public void Confirm()
    {
        switch (Phase)
        {
            case CalusPhase.Brief: Begin(CalusPhase.Dancing); break;
            case CalusPhase.Over when PhaseTime >= EndHold: IsActive = false; break;
        }
    }

    /// <summary>Back: out of the brief (the trial not danced), the dance given up, or the end put away.</summary>
    public void Cancel()
    {
        switch (Phase)
        {
            case CalusPhase.Brief: IsActive = false; break;
            case CalusPhase.Dancing: Begin(CalusPhase.Over); break;
            case CalusPhase.Over: IsActive = false; break;
        }
    }

    /// <summary>
    /// The screen's time moved on: the dance stepped a frame for each thirtieth of a second, the step pressed in this
    /// time handed to the first of them.
    /// </summary>
    public void Advance(float dt, CalusStep? pressed)
    {
        Happened = CalusMark.Waiting;
        if (!IsActive || Dance is not { } dance) return;
        PhaseTime += dt;
        SinceMark += dt;
        if (Phase != CalusPhase.Dancing) return;
        held ??= pressed;
        carry += dt;
        const float frame = 1f / CalusDance.FramesPerSecond;
        while (carry >= frame && !dance.Over)
        {
            carry -= frame;
            var step = Autopilot ? dance.AutopilotStep() : held;
            held = null;
            var mark = dance.Step(step);
            if (mark != CalusMark.Waiting)
            {
                Happened = mark;
                LastMark = mark;
                SinceMark = 0f;
            }
        }
        if (dance.Over) Begin(CalusPhase.Over);
    }
}
