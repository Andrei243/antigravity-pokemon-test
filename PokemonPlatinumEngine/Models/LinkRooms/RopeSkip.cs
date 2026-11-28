using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models.LinkRooms;

/// <summary>
/// The skipping game (plan 42 · PS9; an idea from FireRed's and Emerald's link game, our own numbers, rulings "The link
/// rooms' games, played alone"): an <see cref="AthlonEvent"/> of kind <see cref="AthlonEventKind.Rope"/>, which no course
/// of the dome names. Two turn a rope whose turns quicken, and four Pokémon in a row jump it. A press jumps, once a turn
/// (so a press made too soon is the turn's jump all the same), and the rope is cleared if it passes while the jump lasts,
/// frames by Jump; the player's alone are doubled by the timing assist, held to Generous
/// (<see cref="TimingAssists.Scored"/>). A miss by anyone ends the run. A turn cleared scores ten, and one all four
/// jumped in the middle of their window more, growing while such turns follow one another. The score is shared. Pure: a
/// function of its seed and the player's inputs.
/// </summary>
public sealed class RopeSkip : AthlonEvent
{
    /// <summary>The first turn's frames, the fewest a turn comes down to (one fewer each turn), and the most turns of a run.</summary>
    public const int FirstTurn = 40, QuickestTurn = 18, MostTurns = 100;

    /// <summary>The frames the rope lies still after a miss before the run is over, so the miss is seen.</summary>
    public const int MissFrames = 36;

    /// <summary>The most seconds a run lasts.</summary>
    public const int Seconds = 90;

    /// <summary>How near the middle of its jump a press must put the rope to count as in time with the others.</summary>
    public const int SweetReach = 2;

    /// <summary>The turns at the start in which nobody of ours misses.</summary>
    public const int SafeTurns = 8;

    public const int TurnPoints = 10, TogetherStep = 10, MostTogetherSteps = 3;

    /// <summary>One of the four in the row.</summary>
    public sealed class Jumper
    {
        /// <summary>The frame of this turn's jump, or -1 with the turn's jump still to be made.</summary>
        public int JumpFrame = -1;
        /// <summary>The frame of the last jump and how long it lasts, for the picture.</summary>
        public int LastJump = -1000, AirLength;
        public int Cleared, Sweet;
        public bool Missed;
        // A player of ours's plan for this turn: how many frames before the pass it presses, or -1 to miss it
        internal int PlanTurn = -1, PlanLead;
    }

    private readonly Jumper[] jumpers = new Jumper[AthlonRun.TeamCount];
    private int turnStart, brokenAt;

    /// <summary>The help with the player's press (plan 12 · Q24), held to Generous: the score stands on a board.</summary>
    public TimingAssist Assist { get; set; }

    /// <summary>The turn under way, from 0.</summary>
    public int Turn { get; private set; }

    /// <summary>The turns all four cleared.</summary>
    public int Turns { get; private set; }

    public int Score { get; private set; }

    /// <summary>The turns all four jumped in time with one another, those in a row now, and the longest such row.</summary>
    public int TogetherTurns { get; private set; }
    public int Streak { get; private set; }
    public int BestStreak { get; private set; }

    /// <summary>The frame the last turn all jumped together ended on, for the picture.</summary>
    public int LastTogetherFrame { get; private set; } = -1000;

    /// <summary>Whether someone has missed, which ends the run.</summary>
    public bool Broken { get; private set; }

    public RopeSkip(IReadOnlyList<AthlonTeam> teams, int seed) : base(AthlonEventKind.Rope, teams, seed)
    {
        for (int t = 0; t < jumpers.Length; t++) jumpers[t] = new Jumper();
    }

    public override int Length => Seconds * FramesPerSecond;
    public override AthleteStat Leans => AthleteStat.Jump;
    public IReadOnlyList<Jumper> Jumpers => jumpers;
    protected override bool Finished => Broken ? Frames > brokenAt + MissFrames : Turn >= MostTurns;

    /// <summary>How many frames a turn takes.</summary>
    public static int PeriodOf(int turn) => Math.Max(QuickestTurn, FirstTurn - turn);

    /// <summary>The frame on which the rope passes the feet in the turn under way (it is judged as that frame is played).</summary>
    public int PassFrame => turnStart + PeriodOf(Turn) - 1;

    /// <summary>How far round the turn under way the rope is, 0 just past the feet to 1 passing them again.</summary>
    public float Phase => Broken ? 1f : Math.Clamp((float)(Frames - turnStart) / PeriodOf(Turn), 0f, 1f);

    public AthleteStats StatsOf(int team) => Teams[team].Athletes.Count > 0 ? Teams[team].Athletes[0].Stats : new AthleteStats(3, 3, 3, 3, 3);

    public static int AirFrames(AthleteStats s) => 8 + s.Jump;

    /// <summary>The frames a jump of a team's covers: its air, the player's doubled by the assist.</summary>
    public int Window(int team) => team == 0
        ? (int)TimingAssists.Window(AirFrames(StatsOf(0)), TimingAssists.Scored(Assist))
        : AirFrames(StatsOf(team));

    protected override void Play(AthlonInput[] inputs)
    {
        if (Broken) return;
        for (int t = 0; t < jumpers.Length; t++)
        {
            var j = jumpers[t];
            if (!inputs[t].Tap || j.JumpFrame >= 0) continue;
            j.JumpFrame = j.LastJump = Frames;
            j.AirLength = Window(t);
        }
        if (Frames < PassFrame) return;

        bool all = true, together = true;
        for (int t = 0; t < jumpers.Length; t++)
        {
            var j = jumpers[t];
            int lead = Frames - j.JumpFrame;
            if (j.JumpFrame < 0 || lead >= Window(t))
            {
                j.Missed = true;
                all = together = false;
                continue;
            }
            j.Cleared++;
            if (Math.Abs(lead - AirFrames(StatsOf(t)) / 2) <= SweetReach) j.Sweet++;
            else together = false;
        }
        if (!all)
        {
            Broken = true;
            brokenAt = Frames;
            Streak = 0;
            return;
        }
        Turns++;
        Score += TurnPoints;
        if (together)
        {
            Streak++;
            TogetherTurns++;
            BestStreak = Math.Max(BestStreak, Streak);
            Score += TogetherStep * Math.Min(Streak, MostTogetherSteps);
            LastTogetherFrame = Frames;
        }
        else Streak = 0;
        Turn++;
        turnStart = Frames + 1;
        foreach (var j in jumpers) j.JumpFrame = -1;
    }

    protected override AthlonInput Think(int team, float knack, Random rng)
    {
        var j = jumpers[team];
        if (Broken || j.JumpFrame >= 0) return AthlonInput.None;
        if (j.PlanTurn != Turn)
        {
            // Where in its jump it means the rope to pass: the middle, off by more the less well it plays; past the
            // first turns now and then not at all, more often as the run goes on
            j.PlanTurn = Turn;
            int air = AirFrames(StatsOf(team));
            j.PlanLead = Math.Clamp((int)MathF.Round(air / 2 + Wobble(rng) * (1f - knack) * 18f), 0, air - 1);
            double slip = Turn < SafeTurns ? 0.0 : (1f - knack) * 0.0045 * (Turn - SafeTurns + 1);
            if (rng.NextDouble() < slip) j.PlanLead = -1;
        }
        return j.PlanLead >= 0 && PassFrame - Frames <= j.PlanLead ? new AthlonInput(Tap: true) : AthlonInput.None;
    }

    /// <summary>The run's score, which all four share.</summary>
    public override int Points(int team) => Score;
}
