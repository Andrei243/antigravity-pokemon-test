using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Core.Autoplay;

/// <summary>How long the battles of one kind and level were (<see cref="TwoMinds.Lengths"/>): in seconds the mean, what one in ten was under, the median and what one in ten was over; the moves that landed in each; and in a hundred, of the landings those on the foe, side-stepped and walked out of, and of the battles those fled and not over.</summary>
public sealed record LiveLength(string Kind, int Level, int Battles, double Mean, double Tenth, double Median, double Ninetieth, double Landings, int OnTheFoe, int SideStepped, int Walked, int Fled, int Open);

/// <summary>
/// Whole battles in real time between two of the game's own minds (plan 49 · LB3, LB6), GPU-free, from a seed: what the
/// tests judge the minds by, and what the table of lengths in <c>docs/mechanics/rulings.md</c> is written from by the
/// harness's <c>live lengths</c>. Two of the city's Pokémon, or two teams, with what they know by their level.
/// </summary>
public static class TwoMinds
{
    /// <summary>The kinds a table of lengths has, how many stand on each side and whether they are trainers'.</summary>
    public static readonly (string Kind, int Each, bool Trainer)[] Kinds = { ("wild", 1, false), ("trainer of one", 1, true), ("trainer of three", 3, true) };

    public static readonly int[] Levels = { 15, 30, 50, 80 };

    private static readonly Lazy<List<PokemonSpecies>> City = new(() => PokemonDatabase.GetAll().Where(s => s.DexNumbers != null && s.DexNumbers.ContainsKey("lumiose-city"))
        .OrderBy(s => s.DexNumber).Select(s => s.Under(Ruleset.Modern)).ToList());

    /// <summary>One of the city's Pokémon at a level, with what it knows by it.</summary>
    public static Pokemon OfTheCity(Random draw, int level)
    {
        while (true)
        {
            var p = new Pokemon(City.Value[draw.Next(City.Value.Count)], level, (uint)draw.Next(), new BattleRandom((uint)draw.Next()));
            var moves = p.Moves.Select(m => new Move(m.Data.Under(Ruleset.Modern))).ToList();
            p.Moves.Clear();
            p.Moves.AddRange(moves);
            // (a stage that knows nothing but Harden is nobody's battle)
            if (p.Moves.Any(m => m.Category != MoveCategory.Status)) return p;
        }
    }

    /// <summary>What a seed's battle begins from.</summary>
    public static CoreSetup Setup(int seed, int level, int each = 1, bool trainer = false)
    {
        var draw = new Random(seed * 1000 + level);
        List<Pokemon> Team() => Enumerable.Range(0, each).Select(_ => OfTheCity(draw, level)).ToList();
        var mine = Team();
        var theirs = Team();
        var party = new Party();
        foreach (var p in mine) party.Add(p);
        var vera = new Trainer { Id = "ace", Name = "Vera", TrainerClass = "Ace Trainer", PrizeMoney = 100 };
        if (trainer) foreach (var p in theirs) vera.Party.Add(p);
        return new CoreSetup
        {
            PlayerParty = party, WildPokemon = trainer ? new() : theirs, Trainers = trainer ? new() { vera } : new(), Random = new BattleRandom((uint)seed), Rules = Ruleset.Modern,
            Conditions = new BattleConditions(), PlayerName = "Lucas"
        };
    }

    public static LiveBattle Battle(int seed, int level, int each = 1, bool trainer = false) => new(Setup(seed, level, each, trainer), mind: new LiveMind());

    /// <summary>Plays the player's side by the pilot until the battle is over or has gone on for so many ticks.</summary>
    public static void Fight(LiveBattle b, uint pilot, int most)
    {
        var hands = new LivePilot(pilot);
        while (!b.IsOver && b.Tick < most) b.Step(hands.Play(b));
    }

    /// <summary>How long so many battles of a kind and level are, each given five minutes; <paramref name="unended"/> is told of the ones that needed more.</summary>
    public static LiveLength Lengths((string Kind, int Each, bool Trainer) kind, int level, int many = 200, Action<int, LiveBattle>? unended = null)
    {
        const int s = LiveTimes.TicksPerSecond;
        var seconds = new List<double>();
        int landed = 0, on = 0, stepped = 0, walked = 0, fled = 0, open = 0;
        for (int seed = 1; seed <= many; seed++)
        {
            var b = Battle(seed, level, kind.Each, kind.Trainer);
            Fight(b, (uint)seed + 9000, 300 * s);
            if (!b.IsOver)
            {
                open++;
                unended?.Invoke(seed, b);
            }
            if (b.Core.Result == BattleResult.EnemyFled) fled++;
            seconds.Add(b.Tick / (double)s);
            foreach (var happening in b.Core.Log)
                switch (happening)
                {
                    case Landed landing:
                        landed++;
                        if (landing.OnTheFoe) on++;
                        break;
                    case Dodged dodged:
                        if (dodged.SideStepped) stepped++;
                        else walked++;
                        break;
                }
        }
        seconds.Sort();
        int Share(int of) => of * 100 / Math.Max(1, landed);
        return new(kind.Kind, level, many, seconds.Average(), seconds[many / 10], seconds[many / 2], seconds[many * 9 / 10], landed / (double)many, Share(on), Share(stepped), Share(walked), fled * 100 / many, open * 100 / many);
    }
}
