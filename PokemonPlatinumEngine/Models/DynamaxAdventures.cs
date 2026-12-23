using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary><c>Data/world/galar/adventures.json</c>: what the Max Lair lends and holds, all ours (plan 33 · GL9). Read strictly.</summary>
public sealed class AdventureFile
{
    /// <summary>The species lent at the lair's desk, and met in its dens on the way down.</summary>
    [DataRequired] public List<string> Rentals { get; set; } = new();
    /// <summary>The legends asleep at the bottom, each kept once a game.</summary>
    [DataRequired] public List<string> Legends { get; set; } = new();
}

/// <summary>
/// A Dynamax Adventure of the Crown Tundra's Max Lair (plan 33 · GL9, its second session; <c>docs/mechanics/rulings.md</c>,
/// "The Max Lair"): a Pokémon lent out of three, three dens on the way down with a choice of two each time, and a legend at the
/// bottom, each a Max Raid (<see cref="BattleFormat.Raid"/>) beside three other trainers with Pokémon of the lair's. What is
/// felled is caught, may be traded for the one in hand, and one of the haul is taken home. The Pokémon in hand keeps the HP
/// a raid left it, and rests a little between two. Everything is fought at the lair's own level and nothing of the
/// player's own team goes in. Every draw is on the generator the caller hands over. GPU-free.
/// </summary>
public sealed class DynamaxAdventure
{
    /// <summary>The level of everything but the legend, and the legend's.</summary>
    public const int Level = 65, LegendLevel = 70;

    /// <summary>The raids of an adventure: three dens and the legend.</summary>
    public const int Raids = 4;

    /// <summary>The stars of each raid, in order.</summary>
    public static readonly int[] Stars = { 2, 3, 3, 4 };

    /// <summary>The Dynite Ore a raid won is worth, and what a whole adventure adds.</summary>
    public const int OrePerRaid = 2, OreForTheLegend = 4;

    private static AdventureFile? lair;

    /// <summary>The lair's file (the game's, or a test's).</summary>
    public static AdventureFile Lair
    {
        get => lair ??= GameDataFiles.Load<AdventureFile>("world/galar/adventures.json", strict: true);
        set => lair = value;
    }

    /// <summary>The story flag a legend taken home sets: it is asleep in the lair no longer.</summary>
    public static string LegendFlag(string species) => "FLAG_GALAR_LAIR_" + new string(species.ToUpperInvariant().Select(c => char.IsLetterOrDigit(c) ? c : '_').ToArray());

    /// <summary>
    /// The legend asleep at the bottom today, by the day's number and the adventures begun, and never the dice: one that hasn't been
    /// taken home yet, or any of them once all have. The first adventure's is the first of the file (Suicune, whom Peonia is
    /// looking for).
    /// </summary>
    public static string LegendToday(uint day, int begun, Func<string, bool> has)
    {
        var legends = Lair.Legends;
        if (begun == 0) return legends[0];
        var left = legends.Where(l => !has(LegendFlag(l))).ToList();
        if (left.Count == 0) left = legends;
        return left[new SplitMix(SplitMix.Mix(SplitMix.Fnv("lair/legend"), day, (uint)begun)).Int(left.Count)];
    }

    private readonly Random rng;

    /// <summary>The legend at the bottom.</summary>
    public string Legend { get; }

    /// <summary>The three species lent at the desk.</summary>
    public IReadOnlyList<string> Offered { get; }

    /// <summary>The Pokémon in the player's hands, alone in a party of its own; null until one is taken.</summary>
    public Party? Team { get; private set; }

    /// <summary>The three who come along, each with one Pokémon of the lair's.</summary>
    public IReadOnlyList<Trainer> Raiders { get; }

    /// <summary>The raids won so far.</summary>
    public int Won { get; private set; }

    /// <summary>The two dens of the next choice (one, the legend's, at the bottom).</summary>
    public IReadOnlyList<string> Ways { get; private set; } = Array.Empty<string>();

    /// <summary>What waits in the den chosen.</summary>
    public Pokemon? Boss { get; private set; }

    // The same as it was met: the raid Dynamaxes it and fells it, and what is caught is this
    private Pokemon? asMet;

    /// <summary>What has been caught, in order.</summary>
    public IReadOnlyList<Pokemon> Haul => haul;
    private readonly List<Pokemon> haul = new();

    /// <summary>A raid has been lost: the way down is over, and the haul is still the player's to choose from.</summary>
    public bool Over { get; private set; }

    public DynamaxAdventure(string legend, Random rng, bool withPeonia)
    {
        this.rng = rng;
        Legend = legend;
        var pool = Lair.Rentals.ToList();
        Offered = Draw(pool, 3);
        var raiders = Models.Raids.Galar.Raiders.ToList();
        var three = new List<Trainer>();
        for (int i = 0; i < 3; i++)
        {
            var species = Draw(pool, 1)[0];
            RaiderFile? raider = null;
            if (i > 0 || !withPeonia)
            {
                raider = raiders[rng.Next(raiders.Count)];
                raiders.Remove(raider);
            }
            var party = new Party();
            party.Add(Make(species, Level));
            three.Add(new Trainer
            {
                Id = raider == null ? "raider_peonia" : "raider_" + raider.Name.ToLowerInvariant().Replace(' ', '_'),
                Name = raider?.Name ?? "Peonia",
                TrainerClass = "Pokémon Trainer",
                Party = party,
                Look = raider == null ? "peonia" : raider.Look,
                Ai = Battle.Sim.Ai.AiFlags.Basic | Battle.Sim.Ai.AiFlags.EvalAttack | Battle.Sim.Ai.AiFlags.Expert
            });
        }
        Raiders = three;
    }

    private List<string> Draw(List<string> from, int count)
    {
        var drawn = new List<string>();
        for (int i = 0; i < count && from.Count > 0; i++)
        {
            int at = rng.Next(from.Count);
            drawn.Add(from[at]);
            from.RemoveAt(at);
        }
        return drawn;
    }

    private Pokemon Make(string species, int level) => new(PokemonDatabase.Get(species) ?? throw new InvalidOperationException($"there is no species '{species}' (adventures.json)"), level, rng);

    /// <summary>The Pokémon offered at that place (0 to 2) is taken along.</summary>
    public void Take(int offered)
    {
        Team = new Party();
        Team.Add(Make(Offered[offered], Level));
    }

    /// <summary>The next choice is come to: two dens of different species, or the legend's alone. False when the way down is over.</summary>
    public bool GoOn()
    {
        if (Over || Won >= Raids) return false;
        Boss = null;
        Ways = Won == Raids - 1 ? new List<string> { Legend } : Draw(Lair.Rentals.Except(haul.Select(p => p.Species.Name)).ToList(), 2);
        return true;
    }

    /// <summary>The type a den's light is the colour of: its Pokémon's first.</summary>
    public PokemonType TypeOf(int way) => PokemonDatabase.Get(Ways[Math.Clamp(way, 0, Ways.Count - 1)])!.PrimaryType;

    /// <summary>A den is chosen: what waits in it.</summary>
    public void Enter(int way)
    {
        string species = Ways[Math.Clamp(way, 0, Ways.Count - 1)];
        Boss = Make(species, species == Legend ? LegendLevel : Level);
        asMet = Boss.Clone();
    }

    /// <summary>The raid's terms: its stars, and the three who came along, whole again.</summary>
    public RaidTerms Terms
    {
        get
        {
            foreach (var p in Raiders.SelectMany(r => r.Party.Members)) p.HealFull();
            return new RaidTerms(Stars[Math.Min(Won, Raids - 1)], Raiders);
        }
    }

    /// <summary>How the raid went: won, the boss is caught, as it was met; lost, the way down is over.</summary>
    public void Fought(bool won, string ball = "Dream Ball")
    {
        if (!won)
        {
            Over = true;
            return;
        }
        Won++;
        asMet!.Ball = ball;
        haul.Add(asMet);
    }

    /// <summary>The Pokémon just caught takes the place of the one in hand.</summary>
    public void Swap()
    {
        if (haul.Count == 0 || Team == null) return;
        Team.Clear();
        Team.Add(haul[^1].Clone());
    }

    /// <summary>A rest between two dens: half its HP back, its PP and its condition whole; one that fell stands again on half.</summary>
    public void Rest()
    {
        if (Team?.Members.FirstOrDefault() is not { } p) return;
        int hp = Math.Min(p.MaxHP, p.CurrentHP + p.MaxHP / 2);
        p.HealFull();
        p.CurrentHP = hp;
    }

    /// <summary>The Dynite Ore the way down has earned.</summary>
    public int Ore => Won * OrePerRaid + (Won >= Raids ? OreForTheLegend : 0);
}
