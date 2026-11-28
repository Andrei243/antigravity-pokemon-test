using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Models.LinkRooms;

public enum FallingKind { Ripe, Golden, Rotten }

/// <summary>A berry of a race: when it leaves the bough, how long it falls, its column (0 left, 1 middle, 2 right) and what it is.</summary>
public readonly record struct FallingBerry(int Spawn, int Fall, int Column, FallingKind Kind)
{
    /// <summary>The frame it reaches the heads.</summary>
    public int Arrive => Spawn + Fall;
}

/// <summary>
/// The berry race (plan 42 · PS9; an idea from the link game of FireRed and Emerald with a Dodrio, our own numbers,
/// rulings "The link rooms' games, played alone"): an <see cref="AthlonEvent"/> of kind
/// <see cref="AthlonEventKind.Berries"/>, which no course of the dome names. Four Dodrio catch the same berries as they
/// fall in three columns, each with its three heads: left and right raise a side head, up or the button the middle one.
/// A raised head takes the first berry that reaches it within its frames (the player's doubled by the timing assist, held
/// to Generous); a peck that takes nothing rests the heads a moment (less by Speed); a rotten berry scores nothing and
/// stuns the Dodrio (less by Skill). Holding an arrow is one peck. The berries grow quicker and thicker to the end.
/// Pure: a function of its seed and the player's inputs.
/// </summary>
public sealed class BerryRace : AthlonEvent
{
    public const int Seconds = 45, Columns = 3;

    /// <summary>The frames a head stays raised, under no assist.</summary>
    public const int PeckFrames = 7;

    public const int RipePoints = 10, GoldenPoints = 30;

    /// <summary>One player's Dodrio.</summary>
    public sealed class Pecker
    {
        /// <summary>The column of the raised head, meaningful while <see cref="Peck"/> is above nought.</summary>
        public int Head = 1;
        public int Peck, Rest, Stun;
        public int Score, Ripe, Golden, Rotten, Pecks, Empty;
        /// <summary>The next berry still to reach the heads.</summary>
        public int Next;
        public int LastCatchFrame = -1000;
        public FallingKind LastCatch;
        public bool[] Taken = Array.Empty<bool>();
        internal int Wanted = -1;
        // A player of ours's plan for the berry coming
        internal int PlanBerry = -1, PlanFrame;
        internal bool PlanPeck;
    }

    private readonly Pecker[] peckers = new Pecker[AthlonRun.TeamCount];
    private readonly List<FallingBerry> berries = new();

    /// <summary>The help with the player's pecks (plan 12 · Q24), held to Generous: the race is scored against others.</summary>
    public TimingAssist Assist { get; set; }

    public BerryRace(IReadOnlyList<AthlonTeam> teams, int seed) : base(AthlonEventKind.Berries, teams, seed)
    {
        // The race's berries, the same for all four, drawn on the race's own generator before anyone thinks
        for (int at = 15; ; )
        {
            float on = (float)at / Length;
            int fall = 48 - (int)(20 * on);
            if (at + fall >= Length) break;
            double drawn = Rng.NextDouble();
            var kind = drawn < 1.0 / 6 ? FallingKind.Rotten : drawn < 1.0 / 4 ? FallingKind.Golden : FallingKind.Ripe;
            berries.Add(new FallingBerry(at, fall, Rng.Next(Columns), kind));
            at += Math.Max(12, 24 - (int)(12 * on));
        }
        for (int t = 0; t < peckers.Length; t++) peckers[t] = new Pecker { Taken = new bool[berries.Count] };
    }

    public override int Length => Seconds * FramesPerSecond;
    public override AthleteStat Leans => AthleteStat.Skill;
    public IReadOnlyList<Pecker> Peckers => peckers;
    public IReadOnlyList<FallingBerry> Berries => berries;

    public AthleteStats StatsOf(int team) => Teams[team].Athletes.Count > 0 ? Teams[team].Athletes[0].Stats : new AthleteStats(3, 3, 3, 3, 3);

    public static int RestFrames(AthleteStats s) => 12 - s.Speed;
    public static int StunFrames(AthleteStats s) => 48 - 4 * s.Skill;

    /// <summary>The frames a team's head stays raised: the player's doubled by the assist.</summary>
    public int Window(int team) => team == 0 ? (int)TimingAssists.Window(PeckFrames, TimingAssists.Scored(Assist)) : PeckFrames;

    /// <summary>The column the arrows or the button ask for, or -1: left before right, then up or the button.</summary>
    public static int ColumnOf(AthlonInput input) => input.Dx < 0 ? 0 : input.Dx > 0 ? 2 : input.Dy < 0 || input.Tap ? 1 : -1;

    public static AthlonInput InputFor(int column) => column switch
    {
        0 => new AthlonInput(Dx: -1),
        2 => new AthlonInput(Dx: 1),
        _ => new AthlonInput(Dy: -1)
    };

    protected override void Play(AthlonInput[] inputs)
    {
        for (int t = 0; t < peckers.Length; t++) Peck(t, peckers[t], inputs[t]);
    }

    private void Peck(int team, Pecker p, AthlonInput input)
    {
        if (p.Stun > 0) p.Stun--;
        if (p.Rest > 0) p.Rest--;
        // A peck begins as an arrow goes down (or the button is pressed), never while it is held
        int wanted = ColumnOf(input);
        bool asked = wanted >= 0 && (wanted != p.Wanted || (input.Tap && wanted == 1));
        p.Wanted = wanted;
        if (asked && p.Stun == 0 && p.Peck == 0 && p.Rest == 0)
        {
            p.Head = wanted;
            p.Peck = Window(team);
            p.Pecks++;
        }

        bool caught = false;
        while (p.Next < berries.Count && berries[p.Next].Arrive <= Frames)
        {
            var berry = berries[p.Next];
            if (!caught && p.Peck > 0 && p.Head == berry.Column)
            {
                caught = true;
                p.Taken[p.Next] = true;
                p.Peck = 0;
                p.LastCatchFrame = Frames;
                p.LastCatch = berry.Kind;
                switch (berry.Kind)
                {
                    case FallingKind.Ripe: p.Ripe++; p.Score += RipePoints; break;
                    case FallingKind.Golden: p.Golden++; p.Score += GoldenPoints; break;
                    default: p.Rotten++; p.Stun = StunFrames(StatsOf(team)); break;
                }
            }
            p.Next++;
        }
        if (!caught && p.Peck > 0 && --p.Peck == 0)
        {
            p.Empty++;
            p.Rest = RestFrames(StatsOf(team));
        }
    }

    protected override AthlonInput Think(int team, float knack, Random rng)
    {
        var p = peckers[team];
        if (p.Next >= berries.Count) return AthlonInput.None;
        var berry = berries[p.Next];
        if (p.PlanBerry != p.Next)
        {
            // Whether to peck at it (a careless player pecks at a rotten one now and then, and lets a good one by), and
            // how many frames before it lands
            p.PlanBerry = p.Next;
            p.PlanPeck = berry.Kind == FallingKind.Rotten ? rng.NextDouble() < (1f - knack) * 0.6f : rng.NextDouble() >= (1f - knack) * 0.4f;
            int lead = (int)MathF.Round(3f + Wobble(rng) * (1f - knack) * 14f);
            p.PlanFrame = berry.Arrive - Math.Clamp(lead, -2, 11);
        }
        if (!p.PlanPeck || Frames < p.PlanFrame) return AthlonInput.None;
        p.PlanPeck = false;
        return InputFor(berry.Column);
    }

    public override int Points(int team) => peckers[team].Score;

    /// <summary>The four by score, best first (ties to the earlier team).</summary>
    public IReadOnlyList<int> Ranking => Enumerable.Range(0, peckers.Length).OrderByDescending(t => peckers[t].Score).ThenBy(t => t).ToList();

    /// <summary>The player's place, 1 to 4.</summary>
    public int PlayerPlace => Ranking.ToList().IndexOf(0) + 1;
}
