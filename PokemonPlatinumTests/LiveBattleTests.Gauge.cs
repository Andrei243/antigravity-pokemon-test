using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using Written = PokemonPlatinumTests.Golden.BattleText;

namespace PokemonPlatinumTests;

/// <summary>
/// The Mega gauge of a battle on the clock and what is told at full force from it (plan 49 · LB5, decision 9), and the two
/// things LB5 brought onto the clock with it: a Pokémon that won't do as it is told and a locked heart.
/// </summary>
public partial class LiveBattleTests
{
    private static LiveBattle Gauged(Pokemon[] mine, Pokemon[] theirs, bool keyStone = true, bool foeStone = false, bool trainer = false, ILiveMind? mind = null, RunTerms? terms = null,
        BattleConditions? conditions = null, BattleRandom? rolls = null)
    {
        var party = new Party();
        foreach (var p in mine) party.Add(p);
        var vera = new Trainer { Id = "ace", Name = "Vera", TrainerClass = "Ace Trainer", PrizeMoney = 100, KeyStone = foeStone };
        if (trainer) foreach (var p in theirs) vera.Party.Add(p);
        return new LiveBattle(new CoreSetup
        {
            PlayerParty = party, WildPokemon = trainer ? new() : theirs.ToList(), Trainers = trainer ? new() { vera } : new(), Random = rolls ?? Calm(), Rules = Ruleset.Modern,
            Conditions = conditions ?? new BattleConditions(), PlayerName = "Lucas", KeyStone = keyStone, Restrictions = terms
        }, null, mind);
    }

    private static Pokemon AStonesLucario(params string[] moves)
    {
        var p = Modern("Lucario", 60, moves.Length == 0 ? new[] { "Aura Sphere", "Swords Dance" } : moves);
        p.HeldItem = ItemDatabase.Get("Lucarionite");
        return p;
    }

    private static LiveGauge GaugeOf(LiveBattle b) => b.GaugeOf(LiveBattle.Mine)!;

    private static bool WasSaid(LiveBattle b, string key, Pokemon who) => Of<Said>(b).Any(s => Narration.For(s.Text, BattleSide.Player).Contains(Text.Of(key, ("pokemon", who.DisplayName))));

    [Fact]
    public void WhatLandsFillsTheGaugeAndWhatComesToNothingDoesNot()
    {
        var b = Gauged(new[] { AStonesLucario() }, new[] { Modern("Snorlax", 100) });
        Assert.Equal(0, GaugeOf(b).Filled);
        Tell(b);
        Until(b, () => Of<Landed>(b).Count == 1);
        Assert.Equal(LiveNumbers.GaugeByABlow, GaugeOf(b).Filled);
        Tell(b, 2);
        Until(b, () => Of<Landed>(b).Count == 2);
        Assert.Equal(LiveNumbers.GaugeByABlow + LiveNumbers.GaugeByAGift, GaugeOf(b).Filled);

        // A Normal move on a Ghost lands and does nothing
        b = Gauged(new[] { Modern("Snorlax", 60, "Body Slam") }, new[] { Modern("Dusknoir", 60) });
        Tell(b);
        Until(b, () => Of<Landed>(b).Count == 1);
        Assert.Equal(0, GaugeOf(b).Filled);
    }

    [Fact]
    public void AFullGaugeMegaEvolvesWithTheNextMoveAndTheMegaEndsWithIt()
    {
        var mine = AStonesLucario();
        var b = Gauged(new[] { mine }, new[] { Modern("Snorlax", 100) });
        b.Step(new() { Gauge = true });
        Assert.Equal(LivePower.None, b.Armed);
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        b.Step(new() { Gauge = true });
        Assert.Equal(LivePower.Mega, b.Armed);
        Assert.Null(mine.Form);
        Tell(b);
        Assert.Equal("Lucario-Mega", mine.Form);
        Assert.Same(mine, GaugeOf(b).Mega);
        Assert.Equal(LivePower.None, b.Armed);
        Assert.Contains(Of<Said>(b), s => s.Shows.OfType<MegaEvolved>().Any());
        // It only drains while there is a Mega, whatever lands
        int took = Until(b, () => mine.Form == null, 25 * S);
        Assert.InRange(took, LiveNumbers.GaugeFull - 5, LiveNumbers.GaugeFull);
        Assert.Equal(0, GaugeOf(b).Filled);
        Assert.Null(GaugeOf(b).Mega);
        Assert.Equal("Run Away", mine.AbilityName);
        Assert.True(WasSaid(b, "battle.megaOver", mine));

        // Full again it may again: once a battle is a battle of turns' rule
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        Assert.True(b.MayMegaEvolve(LiveBattle.Mine));
    }

    [Fact]
    public void AMegaCalledBackStopsTheGaugeUntilItIsOutAgain()
    {
        var mine = AStonesLucario();
        var other = Modern("Snorlax", 60, "Body Slam");
        var b = Gauged(new[] { mine, other }, new[] { Modern("Snorlax", 100) });
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        b.Step(new() { Gauge = true });
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        b.Step(new() { Switch = 2 });
        Until(b, () => b.Core.At(LiveBattle.Mine).Pokemon == other);
        int left = GaugeOf(b).Filled;
        Run(b, 5 * S, _ => new() { Move = 1 });
        Assert.Equal(left, GaugeOf(b).Filled);
        Assert.Equal("Lucario-Mega", mine.Form);
        b.Step(new() { Switch = 1 });
        Until(b, () => b.Core.At(LiveBattle.Mine).Pokemon == mine);
        Run(b, S);
        Assert.True(GaugeOf(b).Filled < left);
    }

    [Fact]
    public void AMegaThatFallsIsItselfAgainOnceItHasLeft()
    {
        var mine = AStonesLucario();
        var b = Gauged(new[] { mine, Modern("Snorlax", 60) }, new[] { Modern("Snorlax", 100) });
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        b.Step(new() { Gauge = true });
        Tell(b);
        mine.CurrentHP = 1;
        // (nobody thinks for the foe, so its blow is landed by hand)
        b.Core.LiveUse(LiveBattle.Foe, new Move(MoveDatabase.Get("Earthquake")!.Under(Ruleset.Modern)), true, null, b.Tick);
        Assert.True(mine.IsFainted);
        Until(b, () => b.Core.At(LiveBattle.Mine) is { IsActive: true } now && now.Pokemon != mine, 10 * S);
        b.Step();
        Assert.Null(mine.Form);
        Assert.Null(GaugeOf(b).Mega);
    }

    [Fact]
    public void AMasteredMoveAtFullForceDoesAQuarterMoreAndTakesAThirdOfTheGauge()
    {
        int Taken(bool forced, bool mastered = true)
        {
            var mine = Modern("Garchomp", 80, "Earthquake");
            mine.Moves[0].Mastered = mastered;
            var foe = Modern("Snorlax", 100);
            var b = Gauged(new[] { mine }, new[] { foe }, keyStone: false);
            GaugeOf(b).Fill(LiveNumbers.GaugeFull);
            if (forced) b.Step(new() { Gauge = true });
            Assert.Equal(forced && mastered ? LivePower.Force : LivePower.None, b.Armed);
            Tell(b);
            Assert.Equal(forced && mastered, b.MyBody.Act!.Force);
            Until(b, () => Of<Landed>(b).Count == 1);
            Assert.Equal(forced && mastered ? LiveNumbers.GaugeFull - LiveNumbers.GaugeOfAForce : LiveNumbers.GaugeFull, GaugeOf(b).Filled);
            Assert.Equal(forced && mastered, WasSaid(b, "battle.fullForce", mine));
            return foe.MaxHP - foe.CurrentHP;
        }
        int plain = Taken(false), more = Taken(true);
        Assert.InRange(more, plain * 122 / 100, plain * 128 / 100);
        Assert.Equal(plain, Taken(true, mastered: false));
    }

    [Fact]
    public void WhatAForcedMoveBringsLastsAQuarterLongerAndOneThatBringsNothingLongerIsFree()
    {
        int Lasts(bool forced)
        {
            var mine = Modern("Meganium", 60, "Reflect");
            mine.Moves[0].Mastered = true;
            var b = Gauged(new[] { mine }, new[] { Modern("Snorlax", 60) });
            GaugeOf(b).Fill(LiveNumbers.GaugeFull);
            if (forced) b.Step(new() { Gauge = true });
            Tell(b);
            Until(b, () => b.Core.Field.Side(BattleSide.Player).ReflectTurns > 0);
            int lasted = Until(b, () => b.Core.Field.Side(BattleSide.Player).ReflectTurns == 0);
            Assert.Equal(forced ? LiveNumbers.GaugeFull - LiveNumbers.GaugeOfAForce : LiveNumbers.GaugeFull, GaugeOf(b).Filled);
            return lasted;
        }
        Assert.Equal(15 * S, Lasts(false));
        Assert.Equal(15 * S * 125 / 100, Lasts(true), tolerance: 2);

        var dancer = Modern("Meganium", 60, "Swords Dance");
        dancer.Moves[0].Mastered = true;
        var free = Gauged(new[] { dancer }, new[] { Modern("Snorlax", 60) });
        GaugeOf(free).Fill(LiveNumbers.GaugeOfAForce);
        free.Step(new() { Gauge = true });
        Tell(free);
        Until(free, () => Of<Landed>(free).Count == 1);
        Assert.Equal(LiveNumbers.GaugeOfAForce, GaugeOf(free).Filled);
    }

    [Fact]
    public void WhoHasAGauge()
    {
        var wild = new[] { Modern("Snorlax", 60) };
        var b = Gauged(new[] { AStonesLucario() }, wild);
        Assert.NotNull(b.GaugeOf(LiveBattle.Mine));
        Assert.Null(b.GaugeOf(LiveBattle.Foe));
        // A trainer with no Key Stone has nothing to spend one on
        Assert.Null(Gauged(new[] { AStonesLucario() }, wild, trainer: true).GaugeOf(LiveBattle.Foe));
        Assert.NotNull(Gauged(new[] { AStonesLucario() }, wild, trainer: true, foeStone: true).GaugeOf(LiveBattle.Foe));
        // Nor has anyone in a run with none of the later mechanics
        Assert.Null(Gauged(new[] { AStonesLucario() }, wild, terms: new RunTerms(NoLaterMechanics: true)).GaugeOf(LiveBattle.Mine));
        // With no Key Stone of one's own a full gauge is for full force alone
        b = Gauged(new[] { AStonesLucario() }, wild, keyStone: false);
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        Assert.False(b.MayMegaEvolve(LiveBattle.Mine));
        Assert.Empty(b.CouldArm());
    }

    [Fact]
    public void ATrainersMindMegaEvolvesWithItsNextMoveOnceItsGaugeIsFull()
    {
        var foe = AStonesLucario("Aura Sphere", "Metal Claw");
        var b = Gauged(new[] { Modern("Snorlax", 100) }, new[] { foe }, trainer: true, foeStone: true, mind: new LiveMind(), rolls: new BattleRandom(5));
        b.GaugeOf(LiveBattle.Foe)!.Fill(LiveNumbers.GaugeFull);
        Until(b, () => foe.Form == "Lucario-Mega", 20 * S);
        Assert.Same(foe, b.GaugeOf(LiveBattle.Foe)!.Mega);
    }

    [Fact]
    public void ABattleWithItsGaugeSpentPlaysBackFromItsRecord()
    {
        LiveBattle Begin()
        {
            var mine = AStonesLucario("Aura Sphere", "Metal Claw", "Swords Dance");
            foreach (var m in mine.Moves) m.Mastered = true;
            return Gauged(new[] { mine }, new[] { Modern("Snorlax", 100, "Lick") }, mind: new LiveMind(), rolls: new BattleRandom(77));
        }
        // (the first of a few pilots whose minute and a half comes to a full gauge: which one does moves with any number of the clock's)
        LiveBattle Played(uint seed)
        {
            var b = Begin();
            var pilot = new LivePilot(seed);
            for (int i = 0; i < 90 * S && !b.IsOver; i++) b.Step(pilot.Play(b));
            return b;
        }
        var first = Enumerable.Range(9, 12).Select(seed => Played((uint)seed)).First(b => b.Record.Ticks.Any(t => t.Gauge));
        var again = Begin();
        again.Play(first.Record);
        Assert.Equal(Written.Written(first.Core), Written.Written(again.Core));
    }

    // ---------------------------------------------------------------- whoever won't do as it is told

    [Fact]
    public void SomeoneElsesPokemonOverTheLevelCommandedMayNotDoAsItIsTold()
    {
        var player = new TrainerMark("Lucas", 1, PlayerLook.Boy);
        LiveBattle Begin(bool traded)
        {
            var mine = Modern("Garchomp", 80, "Earthquake", "Dragon Claw");
            if (traded) mine.OriginalTrainer = new TrainerMark("Dawn", 2, PlayerLook.Girl);
            return Gauged(new[] { mine }, new[] { Modern("Snorlax", 100) }, conditions: new BattleConditions { Badges = 0, Player = player }, rolls: Calm().Force(RollKind.Obedience, 255));
        }
        var own = Begin(false);
        Tell(own);
        // It does nothing: no wind-up, no cooldown, and a second's stand
        var b = Begin(true);
        b.Step(new() { Move = 1 });
        Until(b, () => b.MyBody.HeldUntil > b.Tick, 5 * S);
        Assert.Null(b.MyBody.Act);
        Assert.Empty(Of<Cooldown>(b));
        Assert.Equal(LiveRefusal.Busy, b.WhyNot(LiveBattle.Mine, 0));
        Run(b, LiveTimes.Seized);
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 0));
    }

    [Fact]
    public void ALockedHeartBreaksLooseAndIsCalmedByTheTrainersHands()
    {
        var mine = Modern("Garchomp", 60, "Dragon Claw");
        mine.Lock = HeartLock.Locked("lock_test");
        // It breaks loose at the first move told, and ignores it
        var b = Gauged(new[] { mine }, new[] { Modern("Snorlax", 100) }, rolls: Calm().Force(RollKind.Lock, 0, 1));
        b.Step(new() { Move = 1 });
        Until(b, () => b.Core.At(LiveBattle.Mine).Volatile.Loose, 5 * S);
        Assert.Null(b.MyBody.Act);
        b.Step(new() { Calm = true });
        Assert.Null(b.Refusal);
        Assert.False(b.Core.At(LiveBattle.Mine).Volatile.Loose);
        Assert.True(b.HandsFreeAt > b.Tick);
        Run(b, LiveTimes.HandsFull);
        b.Step(new() { Calm = true });
        Assert.NotNull(b.Refusal);
    }

    // ---------------------------------------------------------------- the eighteenth pass (found 2027-01-02)

    [Fact]
    public void AnAbilityGivenBackAsTheMegaEndsDoesntActAgainAsOnEntry()
    {
        var mine = Holding(Able(Modern("Gyarados", 60, "Waterfall"), "Intimidate"), "Gyaradosite");
        var foe = Modern("Snorlax", 100);
        var b = Gauged(new[] { mine }, new[] { foe });
        Run(b, 2);
        Assert.Equal(-1, foe.StatStages[StatType.Attack]);
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        b.Step(new() { Gauge = true });
        Tell(b);
        Assert.Equal("Gyarados-Mega", mine.Form);
        Until(b, () => mine.Form == null, 25 * S);
        Run(b, S);
        Assert.Equal("Intimidate", mine.AbilityName);
        Assert.Equal(-1, foe.StatStages[StatType.Attack]);
    }

    [Fact]
    public void TheWindsAMegaBroughtGoWithIt()
    {
        var mine = Able(Modern("Rayquaza", 60, "Dragon Ascent"), "Air Lock");
        var b = Gauged(new[] { mine }, new[] { Modern("Snorlax", 100) });
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        b.Step(new() { Gauge = true });
        Tell(b);
        Assert.Equal("Rayquaza-Mega", mine.Form);
        Assert.Equal(BattleWeather.StrongWinds, b.Core.Field.Weather);
        Until(b, () => mine.Form == null, 25 * S);
        Assert.Equal(BattleWeather.None, b.Core.Field.Weather);
    }

    [Fact]
    public void AnAttackSentAheadAtFullForceDoesItsQuarterMore()
    {
        int Taken(bool forced)
        {
            var mine = Modern("Alakazam", 80, "Future Sight");
            mine.Moves[0].Mastered = true;
            var foe = Modern("Snorlax", 100);
            var b = Gauged(new[] { mine }, new[] { foe }, keyStone: false);
            GaugeOf(b).Fill(LiveNumbers.GaugeFull);
            if (forced) b.Step(new() { Gauge = true });
            Tell(b);
            Until(b, () => foe.CurrentHP < foe.MaxHP, 30 * S);
            Assert.Equal(forced ? LiveNumbers.GaugeFull - LiveNumbers.GaugeOfAForce : LiveNumbers.GaugeFull, GaugeOf(b).Filled);
            return foe.MaxHP - foe.CurrentHP;
        }
        int plain = Taken(false), more = Taken(true);
        Assert.InRange(more, plain * 120 / 100, plain * 130 / 100);
    }

    [Theory]
    [InlineData("Lucario", "Counter")]
    [InlineData("Lucario", "Super Fang")]
    [InlineData("Lucario", "Guillotine")]
    public void WhatForceWouldDoNothingForCantBeToldAtFullForce(string species, string move)
    {
        // What a blow gives back, a share of what is left and a knock-out aren't a quarter more of anything: it cost a third of the gauge for nothing
        var mine = Modern(species, 80, move);
        mine.Moves[0].Mastered = true;
        var b = Gauged(new[] { mine }, new[] { Modern("Snorlax", 100) }, keyStone: false);
        GaugeOf(b).Fill(LiveNumbers.GaugeFull);
        b.Step(new() { Gauge = true });
        Assert.Equal(LivePower.None, b.Armed);
    }
}
