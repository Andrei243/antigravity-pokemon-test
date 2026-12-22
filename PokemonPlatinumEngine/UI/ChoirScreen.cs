using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.UI;

/// <summary>Where the choir's screen is.</summary>
public enum ChoirPhase { Brief, Singing, Over }

/// <summary>
/// Lavinia's trial on a screen of its own (plan 46 · CP24, its second sitting; style guide, "The choir"): the brief, the
/// song a frame at a time and how it went. GPU-free: <see cref="Confirm"/>, <see cref="Cancel"/> and
/// <see cref="Advance"/> take the voice cued as a plain value.
/// </summary>
public sealed class ChoirScreen
{
    /// <summary>How long the end stands before it may be put away.</summary>
    public const float EndHold = 0.6f;

    public bool IsActive { get; private set; }
    public ChoirPhase Phase { get; private set; }
    public float PhaseTime { get; private set; }
    public ChoirSong? Song { get; private set; }
    public bool Passed => Song?.Passed == true;
    /// <summary>The autopilot's baton (a tool's: the harness's shots).</summary>
    public bool Autopilot { get; set; }
    /// <summary>What the frames of the last <see cref="Advance"/> brought: an entry cued, an entry missed.</summary>
    public ChoirMark Happened { get; private set; }
    /// <summary>Seconds since the last entry was marked, how, and which voice it was (for the singers' flash).</summary>
    public float SinceMark { get; private set; } = 99f;
    public ChoirMark LastMark { get; private set; }
    public ChoirVoice LastVoice { get; private set; }

    private float carry;
    private ChoirVoice? held;

    public void Open(ChoirSong song)
    {
        Song = song;
        IsActive = true;
        Autopilot = false;
        SinceMark = 99f;
        Happened = ChoirMark.Waiting;
        Begin(ChoirPhase.Brief);
    }

    private void Begin(ChoirPhase phase)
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
            case ChoirPhase.Brief: Begin(ChoirPhase.Singing); break;
            case ChoirPhase.Over when PhaseTime >= EndHold: IsActive = false; break;
        }
    }

    /// <summary>Back: out of the brief (the trial not led), the song given up, or the end put away.</summary>
    public void Cancel()
    {
        switch (Phase)
        {
            case ChoirPhase.Brief: IsActive = false; break;
            case ChoirPhase.Singing: Begin(ChoirPhase.Over); break;
            case ChoirPhase.Over: IsActive = false; break;
        }
    }

    /// <summary>
    /// The screen's time moved on: the song stepped a frame for each thirtieth of a second, the voice cued in this time
    /// handed to the first of them.
    /// </summary>
    public void Advance(float dt, ChoirVoice? cued)
    {
        Happened = ChoirMark.Waiting;
        if (!IsActive || Song is not { } song) return;
        PhaseTime += dt;
        SinceMark += dt;
        if (Phase != ChoirPhase.Singing) return;
        held ??= cued;
        carry += dt;
        const float frame = 1f / ChoirSong.FramesPerSecond;
        while (carry >= frame && !song.Over)
        {
            carry -= frame;
            var voice = Autopilot ? song.AutopilotCue() : held;
            held = null;
            int beat = song.OpenBeat;
            var mark = song.Step(voice);
            if (mark != ChoirMark.Waiting)
            {
                Happened = mark;
                LastMark = mark;
                SinceMark = 0f;
                if (beat >= 0 && song.Song[beat] is { } v) LastVoice = v;
            }
        }
        if (song.Over) Begin(ChoirPhase.Over);
    }
}
