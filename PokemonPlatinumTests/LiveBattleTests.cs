using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;
using Written = PokemonPlatinumTests.Golden.BattleText;

namespace PokemonPlatinumTests;

/// <summary>
/// Battles on the clock (plan 49 · LB1): the driver over the core's one way of carrying out a move. What a move does is
/// the core's and tested there; here is where it lands and on whom, what each rule's own seconds are, coming and going,
/// and that a seed and the ticks are the whole battle. The bodies are put where a test needs them.
/// </summary>
public partial class LiveBattleTests
{
    /// <summary>A second, in ticks.</summary>
    private const int S = LiveTimes.TicksPerSecond;

    private static Pokemon Modern(string species, int level, params string[] moves)
    {
        var p = new Pokemon(PokemonDatabase.Get(species)!.Under(Ruleset.Modern), level, Gender.Male, Nature.Hardy, false);
        p.Moves.Clear();
        foreach (var name in moves) p.Moves.Add(new Move(MoveDatabase.Get(name)!.Under(Ruleset.Modern)));
        if (moves.Length == 0) p.Moves.Add(new Move(Idle));
        // Nothing of its own happens unless the test is about it
        p.AbilityName = "Run Away";
        return p;
    }

    /// <summary>A mind that does what it is told tick by tick.</summary>
    private sealed class Told(Func<LiveBattle, LiveOrder> think) : ILiveMind
    {
        public LiveOrder Think(LiveBattle battle) => think(battle);
    }

    /// <summary>Two minds' stand-in for a whole fight: a move that is ready, a circle walked, a side-step now and then, all on the battle's own dice.</summary>
    private sealed class Restless : ILiveMind
    {
        private int side = 1;
        public LiveOrder Think(LiveBattle b)
        {
            var mine = b.Core.At(LiveBattle.Foe);
            if (!mine.IsActive) return default;
            int Roll(int faces) => b.Core.Random.Roll(RollKind.AiChoice, faces);
            if (b.Tick % 40 == 0) side = Roll(2) == 0 ? 1 : -1;
            var way = b.FoeBody.At.WayTo(b.MyBody.At, new(0, 1000));
            LivePoint? dodge = b.MyBody.Act is { } coming && coming.Told == b.Tick - 8 && coming.Holds(b.FoeBody.At, b.FoeBody.Radius) && Roll(3) == 0 ? coming.WayOut(b.FoeBody.At) : null;
            var ready = Enumerable.Range(0, mine.Pokemon!.Moves.Count).Where(i => b.WhyNot(LiveBattle.Foe, i) == LiveRefusal.None).ToList();
            return new(new(way.Z * side, -way.X * side), b.FoeBody.Ordered == 0 && ready.Count > 0 && Roll(10) == 0 ? ready[Roll(ready.Count)] + 1 : 0, dodge);
        }
    }

    private static LiveBattle Live(Pokemon[] mine, Pokemon[] theirs, bool trainer = false, BattleRandom? rolls = null, ILiveMind? mind = null, BattleWeather sky = BattleWeather.None, LiveArena? arena = null)
    {
        var party = new Party();
        foreach (var p in mine) party.Add(p);
        var vera = new Trainer { Id = "ace", Name = "Vera", TrainerClass = "Ace Trainer", PrizeMoney = 100 };
        if (trainer) foreach (var p in theirs) vera.Party.Add(p);
        return new LiveBattle(new CoreSetup
        {
            PlayerParty = party, WildPokemon = trainer ? new() : theirs.ToList(), Trainers = trainer ? new() { vera } : new(), Random = rolls ?? Calm(), Rules = Ruleset.Modern,
            Conditions = new BattleConditions { Weather = sky }, PlayerName = "Lucas"
        }, arena, mind);
    }

    private static LiveBattle Live(Pokemon mine, Pokemon foe, BattleRandom? rolls = null, ILiveMind? mind = null, BattleWeather sky = BattleWeather.None) =>
        Live(new[] { mine }, new[] { foe }, rolls: rolls, mind: mind, sky: sky);

    private static void Run(LiveBattle b, int ticks, Func<int, LiveInput>? play = null)
    {
        for (int i = 0; i < ticks; i++) b.Step(play?.Invoke(b.Tick) ?? default);
    }

    /// <summary>Ticks until something is so, and how many it took.</summary>
    private static int Until(LiveBattle b, Func<bool> so, int most = 60 * S)
    {
        int from = b.Tick;
        while (!so())
        {
            Assert.True(b.Tick - from < most, $"it never came to it in {most / S} s:\n{string.Join("\n", Written.Written(b.Core).TakeLast(40))}");
            b.Step();
        }
        return b.Tick - from;
    }

    private static void Tell(LiveBattle b, int move = 1)
    {
        b.Step(new() { Move = move });
        Until(b, () => b.MyBody.Act != null, 5 * S);
    }

    private static List<T> Of<T>(LiveBattle b) where T : BattleEvent => b.Core.Log.OfType<T>().ToList();

    // ---------------------------------------------------------------- the whole battle

    /// <summary>A player's hands for a minute, from a generator of the test's own.</summary>
    private static List<LiveInput> Hands(int seed, int ticks)
    {
        var hands = new Random(seed);
        var inputs = new List<LiveInput>();
        sbyte x = 0, z = 0;
        for (int i = 0; i < ticks; i++)
        {
            if (i % 25 == 0) (x, z) = ((sbyte)hands.Next(-100, 101), (sbyte)hands.Next(-100, 101));
            int does = hands.Next(200);
            inputs.Add(new()
            {
                StickX = x, StickZ = z, Move = does < 12 ? 1 + does % 4 : 0, Dodge = does is >= 12 and < 16, Switch = does is >= 16 and < 18 ? 1 + hands.Next(3) : 0,
                Item = does == 18 ? "Super Potion" : null, Target = does == 19 && hands.Next(4) == 0
            });
        }
        return inputs;
    }

    private static LiveBattle AMinute(uint seed)
    {
        Pokemon Made(string species, uint personality, params string[] moves)
        {
            var p = new Pokemon(PokemonDatabase.Get(species)!.Under(Ruleset.Modern), 50, personality, new BattleRandom(personality));
            p.Moves.Clear();
            foreach (var m in moves) p.Moves.Add(new Move(MoveDatabase.Get(m)!.Under(Ruleset.Modern)));
            return p;
        }
        return Live(new[]
        {
            Made("Meganium", 11, "Body Slam", "Razor Leaf", "Reflect", "Toxic"), Made("Emboar", 12, "Flare Blitz", "Flamethrower", "Will-O-Wisp", "Protect"),
            Made("Feraligatr", 13, "Aqua Jet", "Surf", "Ice Fang", "Rain Dance")
        }, new[]
        {
            Made("Raichu", 21, "Quick Attack", "Thunderbolt", "Thunder Wave", "Discharge"), Made("Tyranitar", 22, "Rock Slide", "Crunch", "Stealth Rock", "Outrage"),
            Made("Garchomp", 23, "Earthquake", "Dragon Claw", "Swords Dance", "U-turn")
        }, trainer: true, rolls: new BattleRandom(seed), mind: new Restless());
    }

    [Fact]
    public void ASeedAndTheTicksAreTheWholeBattle()
    {
        foreach (uint seed in new uint[] { 1, 71, 4024 })
        {
            var inputs = Hands((int)seed, 60 * S);
            var (first, second) = (AMinute(seed), AMinute(seed));
            foreach (var input in inputs) first.Step(input);
            foreach (var input in inputs) second.Step(input);
            Assert.Equal(Written.Written(first.Core), Written.Written(second.Core));
            Assert.True(Of<Landed>(first).Count > 8, $"only {Of<Landed>(first).Count} moves landed in a minute");

            // And its record, played on a battle just begun
            var again = AMinute(seed);
            Assert.Equal(seed, first.Record.Seed);
            again.Play(first.Record);
            Assert.Equal(Written.Written(first.Core), Written.Written(again.Core));
            Assert.Equal(first.Tick, again.Tick);
        }
    }

    [Fact]
    public void BattlesOnTheClockComeToTheirEndAndNothingIsWrittenAfterIt()
    {
        int ended = 0;
        for (uint seed = 1; seed <= 25; seed++)
        {
            var b = AMinute(seed);
            var hands = Hands((int)seed + 1000, 240 * S);
            foreach (var input in hands) b.Step(input);
            if (!b.IsOver) continue;
            ended++;
            Assert.IsType<Ended>(b.Core.Log[^1]);
        }
        Assert.True(ended >= 20, $"only {ended} of 25 battles ended in four minutes");
    }

    [Fact]
    public void AnyPokemonWithAnyMovesAbilityAndItemFightsOnTheClock()
    {
        // Two hundred battles of three against three drawn from the whole of the modern data, the moves from the clock's table: nothing the rules do in a
        // turn stops the clock, and everyone stays whole and on the disc
        var species = PokemonDatabase.Everyone().Where(s => s.DexNumber >= 1).OrderBy(s => s.DexNumber).Select(s => s.Under(Ruleset.Modern)).ToList();
        var moves = MoveDatabase.GetAll().Where(LiveMoves.Has).OrderBy(m => m.Name, StringComparer.Ordinal).Select(m => m.Under(Ruleset.Modern)).ToList();
        var items = ItemDatabase.GetAll().Where(i => i.HoldEffect != null).OrderBy(i => i.Name, StringComparer.Ordinal).ToList();
        var abilities = AbilityDatabase.GetAll().Select(a => a.Name).OrderBy(n => n, StringComparer.Ordinal).ToList();
        int landed = 0, ended = 0;
        for (int seed = 1; seed <= 200; seed++)
        {
            var draw = new Random(seed);
            Pokemon Drawn()
            {
                var p = new Pokemon(species[draw.Next(species.Count)], draw.Next(30, 81), (uint)draw.Next(), new BattleRandom((uint)draw.Next()));
                p.Moves.Clear();
                while (p.Moves.Count < 4) p.Moves.Add(new Move(moves[draw.Next(moves.Count)]));
                if (draw.Next(2) == 0) p.HeldItem = items[draw.Next(items.Count)];
                // One in two has any ability of the table, ours among them
                if (draw.Next(2) == 0) p.AbilityName = abilities[draw.Next(abilities.Count)];
                return p;
            }
            var b = Live(new[] { Drawn(), Drawn(), Drawn() }, new[] { Drawn(), Drawn(), Drawn() }, trainer: true, rolls: new BattleRandom((uint)seed), mind: new Restless());
            foreach (var input in Hands(seed, 60 * S))
            {
                // Tells more often than the hands do, so that more is used
                int told = input.Move == 0 && b.MyBody.Ordered == 0 && b.Tick % 6 == 0 ? 1 + b.Tick / 6 % 4 : input.Move;
                b.Step(input with { Move = told });
                foreach (var place in new[] { LiveBattle.Mine, LiveBattle.Foe })
                {
                    var p = b.Core.At(place).Pokemon!;
                    Assert.InRange(p.CurrentHP, 0, p.MaxHP);
                    Assert.True(b.BodyOf(place).At.DistanceTo(default) <= b.Arena.Radius);
                }
            }
            landed += Of<Landed>(b).Count;
            if (b.IsOver) ended++;
        }
        Assert.True(landed > 200 * 15, $"only {landed} moves landed");
        Assert.True(ended > 50, $"only {ended} battles ended within the minute");
    }

    [Fact]
    public void WhatTheClockHasNoRulesForIsRefused()
    {
        CoreSetup Setup(Ruleset rules, bool frontier = false, Random? dice = null)
        {
            var party = new Party();
            party.Add(Modern("Bidoof", 20, "Tackle"));
            return new() { PlayerParty = party, WildPokemon = new() { Modern("Starly", 20) }, Rules = rules, Frontier = frontier, Random = dice ?? Calm() };
        }
        Assert.Throws<ArgumentException>(() => new LiveBattle(Setup(Ruleset.Platinum)));
        Assert.Throws<ArgumentException>(() => new LiveBattle(Setup(Ruleset.Modern, frontier: true)));
        Assert.Throws<ArgumentException>(() => new LiveBattle(Setup(Ruleset.Modern, dice: new Random(1))));
        var live = new LiveBattle(Setup(Ruleset.Modern));
        Assert.Throws<InvalidOperationException>(() => live.Core.Start());
        Assert.Null(live.Core.Record);
        Assert.Null(live.Core.Request);
    }

    // ---------------------------------------------------------------- where a move lands

    [Fact]
    public void AMoveLandsOnWhoStandsInItsShape()
    {
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Meganium", 50, "Razor Leaf"), foe);
        Tell(b);
        var act = b.MyBody.Act!;
        Assert.Equal(LiveShape.Line, act.Shape.Shape);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(act.LandsAt, b.Tick);
        Assert.True(foe.CurrentHP < foe.MaxHP);
        Assert.True(Assert.Single(Of<Landed>(b)).OnTheFoe);
        // It is told as a turn tells it, the damage on the line's own impact
        var line = Assert.Single(b.Core.Log.OfType<Said>(), s => s.OnImpact.OfType<Struck>().Any());
        Assert.Contains("Razor Leaf", line.Text);
        Assert.False(line.Shows.OfType<MoveShown>().Single().Missed);
        // And it costs no PP, but its time away
        Assert.Equal(b.Core.At(LiveBattle.Mine).Pokemon!.Moves[0].MaxPP, b.Core.At(LiveBattle.Mine).Pokemon!.Moves[0].CurrentPP);
        Assert.Equal(act.Shape.Cooldown, Assert.Single(Of<Cooldown>(b)).Ticks);
        b.Step();
        Run(b, LiveTimes.Recovers);
        Assert.Equal(LiveRefusal.Cooldown, b.WhyNot(LiveBattle.Mine, 0));
        Until(b, () => b.WhyNot(LiveBattle.Mine, 0) == LiveRefusal.None);
        Assert.Equal(act.LandsAt + act.Shape.Cooldown, b.Tick);
    }

    [Fact]
    public void WhoWalksOutOfTheShapeIsNotHit()
    {
        var foe = Modern("Snorlax", 50);
        // It walks across the line from the moment it is laid
        var b = Live(Modern("Meganium", 50, "Razor Leaf"), foe, mind: new Told(b => new(Walk: b.MyBody.Act is { } laid ? laid.WayOut(b.FoeBody.At) : default)));
        Tell(b);
        // (a Snorlax is too wide to walk out from the middle of it in time, so it stands just inside its edge)
        var laid = b.MyBody.Act!;
        b.FoeBody.At = laid.From.Along(laid.Way, 600).Along(laid.WayOut(b.FoeBody.At), laid.Shape.Half + b.FoeBody.Radius - 10);
        Assert.True(laid.Holds(b.FoeBody.At, b.FoeBody.Radius));
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
        Assert.False(Assert.Single(Of<Landed>(b)).OnTheFoe);
        Assert.False(Assert.Single(Of<Dodged>(b)).SideStepped);
        var line = Assert.Single(b.Core.Log.OfType<Said>(), s => s.Shows.OfType<MoveShown>().Any());
        Assert.True(line.Shows.OfType<MoveShown>().Single().Missed);
        Assert.Empty(line.OnImpact);
    }

    [Fact]
    public void ASideStepIsNotHitWhereverItIs()
    {
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Meganium", 50, "Razor Leaf"), foe,
            mind: new Told(b => new(Dodge: b.MyBody.Act is { } laid && laid.LandsAt - b.Tick == 4 ? laid.Way : null)));
        Tell(b);
        var act = b.MyBody.Act!;
        Until(b, () => b.MyBody.Act == null);
        // Straight along the line, so still in the shape, and in the middle of the step
        Assert.True(act.Holds(b.FoeBody.At, b.FoeBody.Radius));
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
        Assert.True(Assert.Single(Of<Dodged>(b)).SideStepped);
    }

    [Fact]
    public void AStatusMoveWithNobodyInItsShapeDoesNothing()
    {
        var foe = Modern("Snorlax", 50);
        // Poison Powder's circle (a condition by its fields) and Leech Seed's (an effect of its own) land where nobody is
        foreach (string move in new[] { "Poison Powder", "Leech Seed", "Taunt" })
        {
            var b = Live(Modern("Meganium", 50, move), foe);
            Tell(b);
            b.FoeBody.At = new(600, 0);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(StatusCondition.None, foe.Status);
            Assert.Null(b.Core.At(LiveBattle.Foe).Volatile.SeededBy);
            Assert.Equal(0, b.Core.At(LiveBattle.Foe).Volatile.TauntTurns);
            Assert.True(b.Core.Log.OfType<Said>().SelectMany(s => s.Shows).OfType<MoveShown>().Single().Missed);
        }
    }

    [Fact]
    public void NothingIsRolledForAccuracyAndTheStagesWidenAndNarrowTheShape()
    {
        // Every accuracy roll a miss, if one were made: Thunder's seventy in a hundred lands all the same
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Raichu", 50, "Thunder"), foe, rolls: Calm().Force(RollKind.Accuracy, 99));
        Tell(b);
        int plain = b.MyBody.Act!.Shape.Half;
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP);

        // Two stages of evasion: HitRates has 60 in a hundred for −2; one of accuracy: 133
        b.Core.At(LiveBattle.Foe).Pokemon!.StatStages[StatType.Evasion] = 2;
        Until(b, () => b.WhyNot(LiveBattle.Mine, 0) == LiveRefusal.None);
        Tell(b);
        Assert.Equal(plain * 60 / 100, b.MyBody.Act!.Shape.Half);
        Until(b, () => b.MyBody.Act == null);
        b.Core.At(LiveBattle.Foe).Pokemon!.StatStages[StatType.Evasion] = 0;
        b.Core.At(LiveBattle.Mine).Pokemon!.StatStages[StatType.Accuracy] = 1;
        Until(b, () => b.WhyNot(LiveBattle.Mine, 0) == LiveRefusal.None);
        Tell(b);
        Assert.Equal(plain * 133 / 100, b.MyBody.Act!.Shape.Half);
    }

    [Fact]
    public void AStrikeIsWalkedUpToAndLetGoOfTheFoeItIsUsedWhereItStands()
    {
        var b = Live(Modern("Emboar", 50, "Tackle"), Modern("Snorlax", 50));
        int apart = b.MyBody.At.DistanceTo(b.FoeBody.At);
        Tell(b);
        Assert.True(b.MyBody.At.DistanceTo(b.FoeBody.At) < apart / 2);
        Assert.True(b.MyBody.Act!.Holds(b.FoeBody.At, b.FoeBody.Radius));

        b = Live(Modern("Emboar", 50, "Tackle"), Modern("Snorlax", 50));
        b.Step(new() { Target = true });
        Assert.False(b.Locked);
        b.Step(new() { Move = 1 });
        Assert.NotNull(b.MyBody.Act);
        Assert.False(b.MyBody.Act.Holds(b.FoeBody.At, b.FoeBody.Radius));
    }

    [Fact]
    public void AnArenasBlocksAreWalkedRoundAndNobodyLeavesTheDisc()
    {
        var arena = new LiveArena(500, new[] { new LiveBlock(-100, 100, 80) });
        var b = Live(new[] { Modern("Emboar", 50) }, new[] { Modern("Snorlax", 50) }, arena: arena);
        Run(b, 10 * S, t => t < 5 * S ? new() { StickZ = -100 } : new() { StickX = -100, StickZ = 30 });
        Assert.True(b.Trainer.At.DistanceTo(default) <= 500 - b.Trainer.Radius);
        foreach (var body in new[] { b.Trainer, b.MyBody, b.FoeBody }) Assert.True(body.At.DistanceTo(new(-100, 100)) >= 80 + body.Radius - 2);
    }

    // ---------------------------------------------------------------- the trainer

    [Fact]
    public void AWildPokemonsMovesTakeTheTrainerInAndTheThirdStunsTheirPokemon()
    {
        var mine = Modern("Snorlax", 50, "Tackle");
        // Discharge's ring, three metres round a foe that stands between the two of them
        var b = Live(mine, Modern("Pikachu", 20, "Discharge"), mind: new Told(b => new(Move: 1)));
        b.Trainer.At = new(60, -120);
        b.FoeBody.At = default;
        // Its cooldown is 45 + 80 ticks: with the wind-up more than four seconds, so the third is past the six of the first
        int stunned = 0;
        for (int i = 0; i < 30 * S && Of<TrainerStruck>(b).Count < 3; i++)
        {
            b.Step();
            if (Of<TrainerStruck>(b).Any(t => t.Stuns)) stunned++;
        }
        Assert.Equal(new[] { 1, 2, 2 }, Of<TrainerStruck>(b).Select(t => t.Lately));
        Assert.Equal(0, stunned);

        // Quicker than that, the third within the six seconds stuns
        b = Live(mine, Modern("Pikachu", 20, "Discharge", "Discharge", "Discharge"), mind: new Told(b => new(Move: 1 + Of<Landed>(b).Count % 3)));
        b.Trainer.At = new(60, -120);
        b.FoeBody.At = default;
        Until(b, () => Of<TrainerStruck>(b).Any(t => t.Stuns));
        Assert.Equal(LiveRefusal.Busy, b.WhyNot(LiveBattle.Mine, 0));
        Assert.Equal(b.Tick + LiveTimes.Stun, b.MyBody.HeldUntil);

        // A trainer's Pokémon doesn't do it
        b = Live(new[] { mine }, new[] { Modern("Pikachu", 20, "Discharge") }, trainer: true, mind: new Told(b => new(Move: 1)));
        b.Trainer.At = new(60, -120);
        b.FoeBody.At = default;
        Run(b, 10 * S);
        Assert.Empty(Of<TrainerStruck>(b));
    }

    [Fact]
    public void TheHandsTakeABreathBetweenTwoThings()
    {
        var mine = Modern("Snorlax", 50);
        mine.CurrentHP = 20;
        var b = Live(mine, Modern("Starly", 20));
        b.Step(new() { Item = "Super Potion" });
        int healed = mine.CurrentHP;
        Assert.True(healed > 20);
        b.Step(new() { Item = "Super Potion" });
        Assert.Equal(healed, mine.CurrentHP);
        Run(b, LiveTimes.HandsFull);
        b.Step(new() { Item = "Super Potion" });
        Assert.True(mine.CurrentHP > healed);
        // What a turn refuses is refused with its own words, and takes no time
        Run(b, LiveTimes.HandsFull);
        b.Step(new() { Item = "Antidote" });
        Assert.NotNull(b.Refusal);
        Assert.True(b.HandsFreeAt <= b.Tick);
        b.Step(new() { Run = true });
        Assert.Equal(BattleResult.PlayerRan, b.Core.Result);
    }

    // ---------------------------------------------------------------- each rule its own seconds

    [Fact]
    public void ABurnBitesByItsOwnSecondsAndAPoisonByIts()
    {
        foreach (var (status, seconds, share) in new[] { (StatusCondition.Burn, 2, 16), (StatusCondition.Poison, 3, 8) })
        {
            var foe = Modern("Snorlax", 50);
            foe.Status = status;
            var b = Live(Modern("Meganium", 50), foe);
            // (everything that hurts comes to a share of itself on the clock)
            int bite = LiveNumbers.Shared(foe.MaxHP / share);
            Run(b, seconds * S - 1);
            Assert.Equal(foe.MaxHP, foe.CurrentHP);
            Run(b, 1);
            Assert.Equal(foe.MaxHP - bite, foe.CurrentHP);
            Run(b, seconds * S - 1);
            Assert.Equal(foe.MaxHP - bite, foe.CurrentHP);
            Run(b, 1);
            Assert.Equal(foe.MaxHP - bite * 2, foe.CurrentHP);
        }
    }

    [Fact]
    public void ATimeBeginsWithItsOwnThing()
    {
        // Poisoned at a tick of no roundness: the first bite is three seconds from there, not on anyone's beat
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Meganium", 50), foe);
        Run(b, 47);
        foe.Status = StatusCondition.Poison;
        b.Step();
        Assert.Equal(3 * S, Until(b, () => foe.CurrentHP < foe.MaxHP));
        // Cured and poisoned again it begins again
        foe.Status = StatusCondition.None;
        Run(b, 20);
        foe.CurrentHP = foe.MaxHP;
        foe.Status = StatusCondition.Poison;
        b.Step();
        Assert.Equal(3 * S, Until(b, () => foe.CurrentHP < foe.MaxHP));
    }

    [Fact]
    public void AReflectLastsFifteenSecondsAndEightTurnsOfOneTwentyFour()
    {
        foreach (var (item, seconds) in new[] { ((string?)null, 15), ("Light Clay", 24) })
        {
            var mine = Modern("Meganium", 50, "Reflect");
            if (item != null) mine.HeldItem = ItemDatabase.Get(item);
            var b = Live(mine, Modern("Snorlax", 50));
            Tell(b);
            Until(b, () => b.Core.Field.Side(BattleSide.Player).Reflect);
            Assert.Equal(seconds * S, Until(b, () => !b.Core.Field.Side(BattleSide.Player).Reflect));
        }
    }

    [Fact]
    public void ASkyLastsTwentySecondsAndWearsByItsOwn()
    {
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Golem", 50, "Sandstorm"), foe);
        Tell(b);
        Until(b, () => b.Core.Field.Weather == BattleWeather.Sandstorm);
        Assert.Equal(3 * S, Until(b, () => foe.CurrentHP < foe.MaxHP));
        Assert.Equal(foe.MaxHP - LiveNumbers.Shared(foe.MaxHP / 16), foe.CurrentHP);
        Assert.Equal(17 * S, Until(b, () => b.Core.Field.Weather == BattleWeather.None));
        // The place's own sky stays
        b = Live(Modern("Golem", 50), Modern("Snorlax", 50), sky: BattleWeather.Rain);
        Run(b, 40 * S);
        Assert.Equal(BattleWeather.Rain, b.Core.Field.Weather);
    }

    [Fact]
    public void NothingRunsWhenAnothersTimeComes()
    {
        // A tale told by an ability, a Reflect, a burn, a poison and Leftovers, each beside the others: every one keeps its own seconds
        var mine = Modern("Meganium", 50, "Reflect");
        mine.AbilityName = "Eclipse";
        mine.Status = StatusCondition.Burn;
        mine.HeldItem = ItemDatabase.Get("Leftovers");
        var foe = Modern("Snorlax", 80);
        foe.Status = StatusCondition.Poison;
        var b = Live(mine, foe);
        Assert.NotNull(b.Core.Field.Tale);
        int turns = b.Core.Field.Tale!.Turns, tale = 0, reflect = 0, up = 0;
        var (burnt, bitten) = (0, 0);
        int mineHad = mine.CurrentHP, foeHad = foe.CurrentHP;
        for (int i = 0; i < 23 * S; i++)
        {
            b.Step(new() { Move = i == 0 ? 1 : 0 });
            if (mine.CurrentHP < mineHad && b.Tick % (2 * S) == 0) burnt++;
            if (foe.CurrentHP < foeHad) { bitten++; Assert.Equal(0, b.Tick % (3 * S)); }
            (mineHad, foeHad) = (mine.CurrentHP, foe.CurrentHP);
            if (b.Core.Field.Side(BattleSide.Player).Reflect) { if (up == 0) up = b.Tick; }
            else if (up > 0 && reflect == 0) reflect = b.Tick - up;
            if (b.Core.Field.Tale == null && tale == 0) tale = b.Tick;
        }
        Assert.Equal(turns * 4 * S, tale);
        Assert.Equal(15 * S, reflect);
        Assert.Equal(7, bitten);
        Assert.True(burnt >= 7, $"burnt {burnt} times");
    }

    [Fact]
    public void ASleeperWakesByItsOwnSeconds()
    {
        var mine = Modern("Meganium", 50, "Tackle");
        mine.Status = StatusCondition.Sleep;
        mine.SleepTurns = 3;
        var b = Live(mine, Modern("Snorlax", 50));
        Assert.Equal(3 * LiveTimes.Default.Of(Timed.Sleep), Until(b, () => mine.Status == StatusCondition.None));
    }

    [Fact]
    public void AProtectHoldsForItsSecondAndAHalf()
    {
        var mine = Modern("Meganium", 50, "Protect");
        var b = Live(mine, Modern("Snorlax", 50, "Swift"));
        Tell(b);
        Until(b, () => b.Core.At(LiveBattle.Mine).Turn.Protecting);
        Assert.Equal(45, Until(b, () => !b.Core.At(LiveBattle.Mine).Turn.Protecting));

        // And while it holds it stops a move as it does in a turn
        b = Live(mine, Modern("Snorlax", 50, "Swift"), mind: new Told(b => new(Move: b.Tick == 20 ? 1 : 0)));
        Until(b, () => b.FoeBody.Act != null);
        int lands = b.FoeBody.Act!.LandsAt;
        Until(b, () => b.Tick == lands - 20);
        Tell(b);
        Until(b, () => Of<Landed>(b).Count == 2);
        Assert.Equal(mine.MaxHP, mine.CurrentHP);
        Assert.True(b.Core.Log.OfType<Said>().SelectMany(s => s.Shows).OfType<MoveShown>().Last().Blocked);
    }

    [Fact]
    public void ACounterGivesBackWhatItTookInTheLastThreeSeconds()
    {
        foreach (int late in new[] { 1, 4 })
        {
            var mine = Modern("Snorlax", 60, "Counter");
            var foe = Modern("Snorlax", 40, "Tackle");
            bool told = false;
            var b = Live(mine, foe, mind: new Told(_ => { var o = new LiveOrder(Move: told ? 0 : 1); told = true; return o; }));
            Until(b, () => mine.CurrentHP < mine.MaxHP);
            int took = mine.MaxHP - mine.CurrentHP;
            Run(b, (late - 1) * S);
            Tell(b);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(late == 1 ? took * 2 : 0, foe.MaxHP - foe.CurrentHP);
        }
    }

    [Fact]
    public void AFakeOutIsForTheFirstThreeSecondsOut()
    {
        foreach (var (waits, works) in new[] { (0, true), (3 * S, false) })
        {
            var foe = Modern("Snorlax", 50, "Solar Beam");
            var b = Live(Modern("Meowth", 50, "Fake Out"), foe);
            b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 150);
            Run(b, waits);
            Tell(b);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(works, foe.CurrentHP < foe.MaxHP);
        }
    }

    [Fact]
    public void AFlinchBreaksAWindUpAndNothingElse()
    {
        var foe = Modern("Snorlax", 50, "Solar Beam");
        var b = Live(Modern("Meowth", 50, "Fake Out"), foe, mind: new Told(b => new(Move: b.Tick == 1 ? 1 : 0)));
        b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 150);
        b.Step();
        // A turn of getting ready is a long wind-up
        Assert.True(b.FoeBody.Act!.Shape.Gathers > S);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Null(b.FoeBody.Act);
        Assert.Equal("Solar Beam", Assert.Single(Of<WindUpBroken>(b)).Move);
        Assert.Contains(Lines(b.Core.Log), l => l.Contains("flinched"));
        Assert.Equal(b.Tick + LiveTimes.Flinch, b.FoeBody.HeldUntil);

        // With nothing under way there is nothing to flinch from
        b = Live(Modern("Meowth", 50, "Fake Out"), foe);
        b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 150);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.DoesNotContain(Lines(b.Core.Log), l => l.Contains("flinched"));
    }

    [Fact]
    public void ASuckerPunchCatchesAWindUp()
    {
        foreach (bool winding in new[] { true, false })
        {
            var foe = Modern("Snorlax", 50, "Solar Beam");
            var b = Live(Modern("Meowth", 50, "Sucker Punch"), foe, mind: new Told(b => new(Move: winding && b.Tick == 1 ? 1 : 0)));
            b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 150);
            b.Step();
            Tell(b);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(winding, foe.CurrentHP < foe.MaxHP);
        }
    }

    [Fact]
    public void ARechargeAndARampageHoldTheirPokemon()
    {
        var b = Live(Modern("Snorlax", 50, "Hyper Beam", "Tackle"), Modern("Golem", 80));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(LiveRefusal.Recharging, b.WhyNot(LiveBattle.Mine, 1));
        Assert.Equal((int)(2.5 * S), Until(b, () => b.WhyNot(LiveBattle.Mine, 1) == LiveRefusal.None));

        // Two turns of an Outrage, two seconds each: that move and no other, at once again, and then confusion
        b = Live(Modern("Garchomp", 50, "Outrage", "Tackle"), Modern("Golem", 90), rolls: Calm().Force(RollKind.Duration, 0));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(LiveRefusal.Held, b.WhyNot(LiveBattle.Mine, 1));
        Run(b, LiveTimes.Recovers);
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 0));
        Assert.Equal(4 * S - LiveTimes.Recovers, Until(b, () => b.Core.At(LiveBattle.Mine).IsConfused));
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 1));
    }

    [Fact]
    public void AMoveTheEraDoesntLearnIsRefused()
    {
        var b = Live(Modern("Clefable", 50, "Instruct", "Tackle"), Modern("Golem", 50));
        Assert.Equal(LiveRefusal.NotOnTheClock, b.WhyNot(LiveBattle.Mine, 0));
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 1));
        b.Step(new() { Move = 1 });
        Run(b, 10);
        Assert.Null(b.MyBody.Act);
    }

    [Fact]
    public void ASpeedBoostComesByTheAbilitysOwnSeconds()
    {
        var mine = Modern("Yanma", 50);
        mine.AbilityName = "Speed Boost";
        var b = Live(mine, Modern("Snorlax", 50));
        Assert.Equal(4 * S, Until(b, () => mine.StatStages.GetValueOrDefault(StatType.Speed) == 1));
        Assert.Equal(4 * S, Until(b, () => mine.StatStages.GetValueOrDefault(StatType.Speed) == 2));
    }

    [Fact]
    public void EveryRuleHasSecondsAndAChangedTableChangesThem()
    {
        foreach (var rule in Enum.GetValues<Timed>())
        {
            Assert.InRange(LiveTimes.Seconds(rule), 1, 5);
            Assert.Equal(LiveTimes.Ticks(LiveTimes.Seconds(rule)), LiveTimes.Default.Of(rule));
        }
        Assert.Equal(15, new LiveTimes(new Dictionary<Timed, double> { [Timed.Poison] = 0.5 }).Of(Timed.Poison));
    }

    // ---------------------------------------------------------------- coming and going

    [Fact]
    public void ASwitchBreaksTheWindUpAndTheFoesLandsOnTheNewcomer()
    {
        var first = Modern("Meganium", 50, "Solar Beam");
        var second = Modern("Snorlax", 50, "Tackle");
        // A foe's ring of three metres, told just before the switch, is over whoever stands there as it lands
        var b = Live(new[] { first, second }, new[] { Modern("Raichu", 50, "Discharge") }, trainer: true, mind: new Told(b => new(Move: b.Tick == 30 ? 1 : 0)));
        b.FoeBody.At = new(0, 100);
        Tell(b);
        Until(b, () => b.FoeBody.Act != null);
        b.Step(new() { Switch = 2 });
        Assert.Null(b.MyBody.Act);
        Assert.Equal("Solar Beam", Assert.Single(Of<WindUpBroken>(b)).Move);
        Assert.Same(first, b.Core.At(LiveBattle.Mine).Pokemon);
        Assert.Equal(LiveTimes.Recall, Until(b, () => b.Core.At(LiveBattle.Mine).Pokemon == second));
        Until(b, () => b.FoeBody.Act == null);
        Assert.Equal(first.MaxHP, first.CurrentHP);
        Assert.True(second.CurrentHP < second.MaxHP);
        // Not again at once
        b.Step(new() { Switch = 1 });
        Assert.Equal(-1, b.MyBody.Calling);
        Run(b, LiveTimes.SwitchAgain);
        b.Step(new() { Switch = 1 });
        Assert.Equal(0, b.MyBody.Calling);
    }

    [Fact]
    public void TheFallenAreReplacedByTheirTrainersInTheirOwnTime()
    {
        // The foe's: a second and a half
        var foes = new[] { Modern("Starly", 5), Modern("Snorlax", 50) };
        var b = Live(new[] { Modern("Emboar", 60, "Flamethrower") }, foes, trainer: true);
        Tell(b);
        Until(b, () => foes[0].IsFainted);
        Assert.Equal(LiveTimes.FoeSends, Until(b, () => b.Core.At(LiveBattle.Foe).Pokemon == foes[1]));

        // The player's: whom they call, or the next of the team after five seconds
        foreach (int calls in new[] { 3, 0 })
        {
            var team = new[] { Modern("Starly", 5), Modern("Snorlax", 50), Modern("Golem", 50) };
            b = Live(team, new[] { Modern("Emboar", 60, "Flamethrower") }, mind: new Told(b => new(Move: b.Tick == 1 ? 1 : 0)));
            Until(b, () => team[0].IsFainted);
            Assert.False(b.IsOver);
            int took = 0;
            if (calls > 0) { b.Step(new() { Switch = calls }); took = 1; }
            took += Until(b, () => b.Core.At(LiveBattle.Mine).IsActive);
            Assert.Equal(calls > 0 ? LiveTimes.Recall : LiveTimes.PlayerSends, took);
            Assert.Same(team[calls > 0 ? 2 : 1], b.Core.At(LiveBattle.Mine).Pokemon);
        }
    }

    [Fact]
    public void AUTurnBringsTheNextOfTheTeamOutWithoutStoppingTheClock()
    {
        var team = new[] { Modern("Ledian", 50, "U-turn"), Modern("Snorlax", 50) };
        var b = Live(team, new[] { Modern("Golem", 50) });
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Same(team[1], b.Core.At(LiveBattle.Mine).Pokemon);
        Assert.Null(b.Core.Request);
        Assert.True(b.MyBody.At.DistanceTo(b.Trainer.At) < 250);
    }

    // ---------------------------------------------------------------- the share of damage, and two that can't hurt each other

    /// <summary>What a move took from a foe that does nothing, told once on the clock; and in a turn of the same two, both with nothing left to chance.</summary>
    private static (int Clock, int Turn) TakenBy(string move, string mine = "Lucario", string foe = "Snorlax", Action<Pokemon, Pokemon>? before = null)
    {
        Pokemon Mine() => Modern(mine, 50, move);
        var (a, b) = (Mine(), Modern(foe, 50));
        before?.Invoke(a, b);
        int had = b.CurrentHP;
        var live = Live(a, b);
        Tell(live);
        Until(live, () => live.MyBody.Act == null);
        var (c, d) = (Mine(), Modern(foe, 50));
        before?.Invoke(c, d);
        Turn(Wild(c, d, rules: Ruleset.Modern), 0, 0);
        return (had - b.CurrentHP, had - d.CurrentHP);
    }

    [Fact]
    public void AMovesDamageIsSixTenthsOfATurns()
    {
        foreach (var move in new[] { "Metal Claw", "Aura Sphere", "Night Slash", "Seismic Toss" })
        {
            var (clock, turn) = TakenBy(move);
            Assert.True(turn > 10, move);
            Assert.Equal(LiveNumbers.Shared(turn), clock);
        }
        Assert.Equal(60, LiveNumbers.DamageShare);
        Assert.Equal((0, 1, 1, 60), (LiveNumbers.Shared(0), LiveNumbers.Shared(1), LiveNumbers.Shared(2), LiveNumbers.Shared(100)));
    }

    [Fact]
    public void WhatIsAnOutcomeOrAPriceIsWhole()
    {
        // Half of what is left, down to its user's own, everything
        var (half, _) = TakenBy("Super Fang", "Raticate");
        Assert.Equal(Modern("Snorlax", 50).MaxHP / 2, half);
        var (down, _) = TakenBy("Endeavor", before: (a, _) => a.CurrentHP = 20);
        Assert.Equal(Modern("Snorlax", 50).MaxHP - 20, down);
        // A recoil goes by what was dealt, so it has had its share, and Struggle's price is a quarter as ever
        var mine = Modern("Tauros", 50, "Take Down");
        var foe = Modern("Snorlax", 50);
        var b = Live(mine, foe);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal((foe.MaxHP - foe.CurrentHP) / 4, mine.MaxHP - mine.CurrentHP);
        mine = Modern("Tauros", 50, "Instruct");
        b = Live(mine, Modern("Snorlax", 50));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(mine.MaxHP / 4, mine.MaxHP - mine.CurrentHP);
    }

    [Fact]
    public void TwoThatCantHurtEachOtherStruggleAfterHalfAMinute()
    {
        var (mine, foe) = (Modern("Snorlax", 50, "Body Slam", "Growl"), Modern("Gengar", 50, "Lick", "Shadow Ball"));
        var b = Live(new[] { mine, Modern("Lucario", 50, "Shadow Claw") }, new[] { foe });
        Run(b, LiveTimes.Deadlock);
        Assert.False(b.Core.IsDeadlocked);
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 0));
        Run(b, 1);
        Assert.True(b.Core.IsDeadlocked);
        Assert.True(b.Struggles(LiveBattle.Mine) && b.Struggles(LiveBattle.Foe));
        Assert.Single(Of<Said>(b), s => s.Text == PokemonPlatinumEngine.Core.Text.Of("battle.neitherCanHurtTheOther"));
        // Whatever it is told it struggles, which hurts both, and goes on until one of the two is another
        Tell(b, 2);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP && mine.CurrentHP == mine.MaxHP - mine.MaxHP / 4);
        Run(b, 10);
        Assert.True(b.Core.IsDeadlocked);
        b.Step(new() { Switch = 2 });
        Until(b, () => b.Core.At(LiveBattle.Mine).Pokemon != mine);
        Run(b, 1);
        Assert.False(b.Core.IsDeadlocked);
        Assert.Single(Of<Said>(b), s => s.Text == PokemonPlatinumEngine.Core.Text.Of("battle.neitherCanHurtTheOther"));
    }

    [Fact]
    public void ANewcomerThatChangesNothingDoesNotBeginTheCountAgain()
    {
        // Neither Snorlax's nor Blissey's Normal attacks touch a Ghost, nor the Ghost's theirs
        var b = Live(new[] { Modern("Snorlax", 50, "Body Slam"), Modern("Blissey", 50, "Tackle") }, new[] { Modern("Gengar", 50, "Lick") });
        Run(b, LiveTimes.Deadlock / 2);
        b.Step(new() { Switch = 2 });
        Run(b, LiveTimes.Deadlock / 2 + 2 * S);
        Assert.True(b.Core.IsDeadlocked);
    }


    [Fact]
    public void OneAttackThatWorksOrAnythingThatHurtsIsNoDeadlock()
    {
        // The foe's works, though it never uses it; and a poison that bites, though neither's attacks do
        var b = Live(Modern("Snorlax", 50, "Body Slam"), Modern("Gengar", 50, "Sludge Bomb"));
        Run(b, LiveTimes.Deadlock * 2);
        Assert.False(b.Core.IsDeadlocked);
        var foe = Modern("Gengar", 50, "Lick");
        foe.Status = StatusCondition.Burn;
        b = Live(Modern("Snorlax", 50, "Body Slam"), foe);
        Run(b, LiveTimes.Deadlock + S);
        Assert.False(b.Core.IsDeadlocked);
    }

    [Fact]
    public void AnAttackAnAbilityKeepsOffIsKnownForItOnceItHasBeenTried()
    {
        var foe = Modern("Bronzong", 50, "Growl");
        foe.AbilityName = "Levitate";
        var b = Live(Modern("Sandslash", 50, "Earthquake"), foe);
        Run(b, LiveTimes.Deadlock + S);
        Assert.False(b.Core.IsDeadlocked);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
        Run(b, 2);
        Assert.True(b.Core.IsDeadlocked);
    }

    [Fact]
    public void ACatchEndsABattleOnTheClock()
    {
        var foe = Modern("Starly", 5);
        var b = Live(new[] { Modern("Snorlax", 50) }, new[] { foe }, rolls: Calm().Force(RollKind.CatchShake, 0));
        b.Step(new() { Item = "Ultra Ball" });
        Assert.Equal(BattleResult.EnemyCaught, b.Core.Result);
        int events = b.Core.Log.Count;
        Run(b, S);
        Assert.Equal(events, b.Core.Log.Count);
    }
}
