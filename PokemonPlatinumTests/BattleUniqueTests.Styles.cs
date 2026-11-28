using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Hisui's battle styles (plan 23 · Z19; docs/mechanics/rulings.md, "Battle styles"; our own numbers): a mastered move in
/// the strong style hits with 13 tenths of its power and comes after the other moves of its priority, in the agile style
/// with 7 tenths and before them; either costs a PP more; refused where the battle offers none, under Platinum's rules and
/// before the move is mastered; and a battle with styles replays as it was fought.
/// </summary>
public partial class BattleUniqueTests
{
    /// <summary>A wild battle under the modern rules in Hisui (its conditions offering the styles), both sides answered from outside.</summary>
    private static BattleCore Hisuian(Pokemon mine, Pokemon foe, BattleRandom? rolls = null, bool styles = true, Ruleset? rules = null, bool start = true)
    {
        var party = new Party();
        party.Add(mine);
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { foe }, Random = rolls ?? Calm(), Rules = rules ?? Ruleset.Modern,
            Conditions = new BattleConditions { Styles = styles }, PlayerController = null, EnemyController = null, PlayerName = "Akari"
        });
        if (start) core.Start();
        return core;
    }

    private static Pokemon Mastered(Pokemon p)
    {
        foreach (var m in p.Moves) m.Mastered = true;
        return p;
    }

    private static List<string> StyledTurn(BattleCore core, MoveStyle mine, int myMove = 0, int foeMove = 0, MoveStyle foe = MoveStyle.None)
    {
        core.Submit(BattleChoice.Fight(Mine, myMove) with { Style = mine }, BattleChoice.Fight(Foe, foeMove) with { Style = foe });
        return Lines(core.TakeLog());
    }

    [Theory]
    [InlineData(MoveStyle.Strong, 13)]
    [InlineData(MoveStyle.Agile, 7)]
    [InlineData(MoveStyle.None, 10)]
    public void AStyledMoveHitsWithItsStylesShareOfThePower(MoveStyle style, int tenths)
    {
        // Tackle's 40 in tenths: 52 strong, 28 agile; the damage is the formula's at that power (the strongest roll, no
        // critical hit), as both formulas read MoveUse.Boost
        var attacker = Mastered(Mon("Machamp", 50, "Tackle"));
        var target = Mon("Snorlax", 50, "Splash");
        int full = target.CurrentHP;
        var expected = DamageCalculator.Calculate(new Battler(BattleSide.Player, 0) { Pokemon = Mastered(Mon("Machamp", 50, "Tackle")) },
            new Battler(BattleSide.Enemy, 0) { Pokemon = Mon("Snorlax", 50, "Splash") }, attacker.Moves[0], Steady(), spread: false,
            rules: Ruleset.Modern, powerTenths: tenths).Damage;
        var said = StyledTurn(Hisuian(attacker, target), style);
        Assert.Equal(full - expected, target.CurrentHP);
        if (style == MoveStyle.Strong) Assert.Contains("Machamp puts all its strength into it!", said);
        if (style == MoveStyle.Agile) Assert.Contains("Machamp moves in quick and light!", said);
        if (style != MoveStyle.None) Assert.True(expected != DamageCalculator.Calculate(new Battler(BattleSide.Player, 0) { Pokemon = Mon("Machamp", 50, "Tackle") },
            new Battler(BattleSide.Enemy, 0) { Pokemon = Mon("Snorlax", 50, "Splash") }, attacker.Moves[0], Steady(), spread: false, rules: Ruleset.Modern).Damage);
    }

    [Fact]
    public void EachStyleCostsAPpMore()
    {
        var attacker = Mastered(Mon("Machamp", 50, "Tackle"));
        var core = Hisuian(attacker, Mon("Snorlax", 50, "Splash"));
        int pp = attacker.Moves[0].CurrentPP;
        StyledTurn(core, MoveStyle.Strong);
        Assert.Equal(pp - 2, attacker.Moves[0].CurrentPP);
        StyledTurn(core, MoveStyle.Agile);
        Assert.Equal(pp - 4, attacker.Moves[0].CurrentPP);
        StyledTurn(core, MoveStyle.None);
        Assert.Equal(pp - 5, attacker.Moves[0].CurrentPP);
    }

    [Fact]
    public void AnAgileMoveGoesBeforeAFasterFoesAndAStrongOneAfterASlowerFoes()
    {
        // Shuckle (Speed 10 at level 50: 5 base) and Jolteon (130 base) both use Tackle
        var slow = Mastered(Mon("Shuckle", 50, "Tackle"));
        var said = StyledTurn(Hisuian(slow, Mon("Jolteon", 50, "Tackle")), MoveStyle.Agile);
        InOrder(said, "Shuckle used Tackle!", "Foe Jolteon used Tackle!");

        var fast = Mastered(Mon("Jolteon", 50, "Tackle"));
        said = StyledTurn(Hisuian(fast, Mon("Shuckle", 50, "Tackle")), MoveStyle.Strong);
        InOrder(said, "Foe Shuckle used Tackle!", "Jolteon used Tackle!");

        // Priority still comes first: a Quick Attack goes before an agile Tackle
        said = StyledTurn(Hisuian(Mastered(Mon("Jolteon", 50, "Tackle")), Mon("Shuckle", 50, "Quick Attack")), MoveStyle.Agile);
        InOrder(said, "Foe Shuckle used Quick Attack!", "Jolteon used Tackle!");
    }

    [Fact]
    public void AStyleIsRefusedOutsideHisuiUnderPlatinumsRulesAndBeforeMastery()
    {
        var choice = BattleChoice.Fight(Mine, 0) with { Style = MoveStyle.Strong };
        // Sinnoh's battle: its conditions offer no styles
        var sinnoh = Hisuian(Mastered(Mon("Machamp", 50, "Tackle")), Mon("Snorlax", 50, "Splash"), styles: false);
        Assert.Equal("Battle styles can't be used here!", sinnoh.WhyNot(choice));
        // Platinum's rules have none, whatever the conditions say
        var platinum = Hisuian(Mastered(Mon("Machamp", 50, "Tackle")), Mon("Snorlax", 50, "Splash"), rules: Ruleset.Platinum);
        Assert.Equal("Battle styles can't be used here!", platinum.WhyNot(choice));
        Assert.False(platinum.Styles);
        // A move not mastered
        var green = Hisuian(Mon("Machamp", 50, "Tackle"), Mon("Snorlax", 50, "Splash"));
        Assert.Equal("Machamp hasn't mastered Tackle yet!", green.WhyNot(choice));
        Assert.Throws<System.ArgumentException>(() => green.Submit(choice, BattleChoice.Fight(Foe, 0)));
        // With a later mechanic beside it
        var mastered = Hisuian(Mastered(Mon("Machamp", 50, "Tackle")), Mon("Snorlax", 50, "Splash"));
        Assert.Null(mastered.WhyNot(choice));
        Assert.NotNull(mastered.WhyNot(choice with { Terastallize = true }));
        // And too few PP for the style's extra
        var tired = Mastered(Mon("Machamp", 50, "Tackle"));
        tired.Moves[0].CurrentPP = 1;
        Assert.Equal("There's not enough PP left to use Tackle in a style!", Hisuian(tired, Mon("Snorlax", 50, "Splash")).WhyNot(choice));
    }

    [Fact]
    public void ABattleWithStylesReplaysAsItWasFought()
    {
        static BattleCore Fresh(uint seed, bool start = true) => Hisuian(Mastered(Mon("Machamp", 50, "Tackle", "Karate Chop")), Mon("Snorlax", 50, "Tackle"), new BattleRandom(seed), start: start);
        var first = Fresh(77);
        StyledTurn(first, MoveStyle.Strong);
        StyledTurn(first, MoveStyle.Agile, myMove: 1);
        StyledTurn(first, MoveStyle.None);
        var record = first.Record!;
        Assert.True(record.Styles);
        Assert.Contains(record.Answers.SelectMany(a => a), c => c.Style == MoveStyle.Agile);
        var again = Fresh(77, start: false);
        again.Replay(record);
        Assert.Equal(Lines(first.Log), Lines(again.Log));
        Assert.Contains("Machamp moves in quick and light!", Lines(again.Log));

        // And through the Vs. Recorder's file: the conditions' flag and each answer's style are kept
        var file = new RecordedChoice { Style = MoveStyle.Strong, Kind = ChoiceKind.Fight, Move = 0 };
        Assert.Equal(MoveStyle.Strong, RecordedChoice.Of(file.ToChoice()).Style);
    }

    [Fact]
    public void MasteryComesTenLevelsPastTheMoveAndStaysThroughCopiesAndTheSave()
    {
        // Machamp learns Low Kick at 1: mastered at 11; a machine's move by level never
        var p = Mon("Machop", 10, "Low Kick", "Brick Break");
        Assert.Equal(0, Mastery.Learn(p));
        p.LevelTo(11);
        Assert.Equal(1, Mastery.Learn(p));
        Assert.True(p.Moves[0].Mastered);
        Assert.False(p.Moves[1].Mastered);
        Assert.True(p.Clone().Moves[0].Mastered);
        var copy = Mon("Machop", 11, "Low Kick", "Brick Break");
        copy.CopyStateFrom(p);
        Assert.True(copy.Moves[0].Mastered);
        var back = SavedPokemonData.FromPokemon(p).ToPokemon(Ruleset.Modern);
        Assert.True(back.Moves[0].Mastered);
        Assert.False(back.Moves[1].Mastered);
    }
}
