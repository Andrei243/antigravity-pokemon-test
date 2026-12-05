using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Platinum's own numbers where every later game has another (<c>docs/bug-hunt-2026-12-05.md</c>, section 3; rulings,
/// "The bug hunt's fixes", "Section 3"): each rule under both sets of rules, on the rules alone. Platinum's side is the
/// decompilation's (<c>sWeightToPower</c>, <c>HpRestoreSpicy</c>, <c>BattleSystem_TriggerEffectOnSwitch</c>, the
/// abilities' own checks) and must stay as it was; the modern side is Pokémon Showdown's at the importer's pinned
/// commit (<c>data/moves.ts</c>, <c>data/items.ts</c>, <c>data/abilities.ts</c>). The dice are fixed on the faces
/// where the two part.
/// </summary>
public class LaterRulesTests
{
    private static readonly Ruleset Platinum = Ruleset.Platinum, Modern = Ruleset.Modern;

    private static List<string> Opening(BattleCore core) => Lines(core.TakeLog());

    /// <summary>What the foe lost to the first move of the player's Pokémon, nothing left to chance.</summary>
    private static int Took(Pokemon mine, Pokemon foe, Ruleset rules)
    {
        var core = Wild(mine, foe, rules: rules);
        int before = foe.CurrentHP;
        Turn(core);
        return before - foe.CurrentHP;
    }

    // ---------------------------------------------------------------- Low Kick and Grass Knot

    [Theory]
    // (kg, Platinum's power, the later games')
    [InlineData(9.9f, 20, 20)]
    [InlineData(10.0f, 20, 40)]
    [InlineData(10.1f, 40, 40)]
    [InlineData(24.9f, 40, 40)]
    [InlineData(25.0f, 40, 60)]
    [InlineData(25.1f, 60, 60)]
    [InlineData(50.0f, 60, 80)]
    [InlineData(99.9f, 80, 80)]
    [InlineData(100.0f, 80, 100)]
    [InlineData(100.1f, 100, 100)]
    [InlineData(199.9f, 100, 100)]
    [InlineData(200.0f, 100, 120)]
    [InlineData(200.1f, 120, 120)]
    public void AWeightBandEndsAtItsMarkInPlatinumAndBeginsThereEverywhereElse(float kg, int platinum, int modern)
    {
        // sWeightToPower is read with ">= the weight" (battle_script.c and trainer_ai.c alike): 100, 250, 500, 1000 and
        // 2000 tenths of a kilogram are the last weight of their band. Showdown's lowkick asks "weight >= 100" and so
        // on: there they are the first of the next
        Assert.Equal(platinum, BattleCore.WeightPower(kg, Platinum));
        Assert.Equal(modern, BattleCore.WeightPower(kg, Modern));
    }

    [Fact]
    public void LowKickHitsAVenusaurOfExactlyAHundredKilosWithEightyInPlatinumAndAHundredAfter()
    {
        // Venusaur weighs 100.0 kg. In Platinum that is Submission's 80; by the later rules Cross Chop's 100 (no
        // critical hit, the strongest roll, nothing misses: the moves differ in nothing else that reaches the target)
        Assert.Equal(100f, PokemonDatabase.Get("Venusaur")!.Weight);
        Assert.Equal(Took(Mon("Machamp", 50, "Submission"), Mon("Venusaur", 50), Platinum), Took(Mon("Machamp", 50, "Low Kick"), Mon("Venusaur", 50), Platinum));
        Assert.Equal(Took(Mon("Machamp", 50, "Cross Chop"), Mon("Venusaur", 50), Modern), Took(Mon("Machamp", 50, "Low Kick"), Mon("Venusaur", 50), Modern));
        // And the two answers are not one: the modern hit is the stronger band's
        Assert.NotEqual(Took(Mon("Machamp", 50, "Submission"), Mon("Venusaur", 50), Modern), Took(Mon("Machamp", 50, "Low Kick"), Mon("Venusaur", 50), Modern));
    }

    [Fact]
    public void GrassKnotGoesByTheSameBands()
    {
        // Magikarp weighs 10.0 kg: the last weight of Platinum's 20, the first of the later 40. A Venusaur of level
        // 15 against a Magikarp of level 100, so that neither hit takes all it has
        Assert.Equal(10f, PokemonDatabase.Get("Magikarp")!.Weight);
        Assert.Equal(20, BattleCore.WeightPower(PokemonDatabase.Get("Magikarp")!.Weight, Platinum));
        Assert.Equal(40, BattleCore.WeightPower(PokemonDatabase.Get("Magikarp")!.Weight, Modern));
        var sturdy = Mon("Magikarp", 100);
        int light = Took(Mon("Venusaur", 15, "Grass Knot"), sturdy, Platinum);
        Assert.True(sturdy.CurrentHP > 0);
        sturdy = Mon("Magikarp", 100);
        int heavier = Took(Mon("Venusaur", 15, "Grass Knot"), sturdy, Modern);
        Assert.True(sturdy.CurrentHP > 0);
        Assert.True(heavier > light, $"40 power should hit harder than 20: {heavier} against {light}");
    }

    // ---------------------------------------------------------------- the five flavour berries

    private static Pokemon Holding(string species, int hp, string? ability = null)
    {
        var p = With(Mon(species, 50), ability, "Figy Berry");
        p.CurrentHP = hp;
        return p;
    }

    [Fact]
    public void AFlavourBerryIsEatenAtHalfForAnEighthInPlatinum()
    {
        // HpRestoreSpicy with the item's parameter, 8: Snorlax's 220 at half, 110, has 220 / 8 = 27 back
        var snorlax = Holding("Snorlax", 110);
        Assert.Equal(220, snorlax.MaxHP);
        Turn(Wild(snorlax, Mon("Magikarp", 50), rules: Platinum));
        Assert.Null(snorlax.HeldItem);
        Assert.Equal(110 + 27, snorlax.CurrentHP);
    }

    [Fact]
    public void AFlavourBerryWaitsForAQuarterAndGivesAThirdBackByTheLaterRules()
    {
        // Showdown's figyberry: "hp <= maxhp / 4", then heal(baseMaxhp / 3). At half, and a point over a quarter, it
        // is kept; at a quarter, 55 of 220, it gives 220 / 3 = 73 back
        var atHalf = Holding("Snorlax", 110);
        Turn(Wild(atHalf, Mon("Magikarp", 50), rules: Modern));
        Assert.NotNull(atHalf.HeldItem);
        Assert.Equal(110, atHalf.CurrentHP);

        var justOver = Holding("Snorlax", 56);
        Turn(Wild(justOver, Mon("Magikarp", 50), rules: Modern));
        Assert.NotNull(justOver.HeldItem);

        var atAQuarter = Holding("Snorlax", 55);
        var said = Turn(Wild(atAQuarter, Mon("Magikarp", 50), rules: Modern));
        Assert.Null(atAQuarter.HeldItem);
        Assert.Equal(55 + 73, atAQuarter.CurrentHP);
        Assert.Contains("Snorlax restored its health using its Figy Berry!", said);
    }

    [Fact]
    public void GluttonyEatsAFlavourBerryAtHalfByTheLaterRules()
    {
        // "(hp <= maxhp / 2 && hasAbility('gluttony'))": at half with Gluttony, and still a third back
        var snorlax = Holding("Snorlax", 110, ability: "Gluttony");
        Turn(Wild(snorlax, Mon("Magikarp", 50), rules: Modern));
        Assert.Null(snorlax.HeldItem);
        Assert.Equal(110 + 73, snorlax.CurrentHP);
        // A point over half it waits, Gluttony or not
        var over = Holding("Snorlax", 111, ability: "Gluttony");
        Turn(Wild(over, Mon("Magikarp", 50), rules: Modern));
        Assert.NotNull(over.HeldItem);
    }

    [Theory]
    [InlineData(false, 8)]
    [InlineData(true, 3)]
    public void AFlavourBerryEatenThroughBugBiteGivesTheSameShare(bool modern, int share)
    {
        // EatBerry is the berry's own amount with no threshold: Scyther's 130 gets 130 / 8 = 16 or 130 / 3 = 43
        var scyther = Mon("Scyther", 50, "Bug Bite");
        scyther.CurrentHP = 30;
        var snorlax = With(Mon("Snorlax", 50), item: "Figy Berry");
        Turn(Wild(scyther, snorlax, rules: modern ? Modern : Platinum));
        Assert.Null(snorlax.HeldItem);
        Assert.Equal(30 + 130 / share, scyther.CurrentHP);
    }

    [Fact]
    public void ADynamaxedHoldersFlavourBerryGivesAThirdOfItsOwnHp()
    {
        // baseMaxhp / 3: a third of the HP before Dynamax (220: 73), not of the 440 it stands at, while the quarter
        // it waits for is the 440's (110)
        var snorlax = With(Mon("Snorlax", 50, "Splash"), item: "Figy Berry");
        snorlax.DynamaxLevel = 10;
        var party = new Party();
        party.Add(snorlax);
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { Mon("Magikarp", 50, "Splash") }, Random = Calm(), Rules = Modern,
            PlayerController = null, EnemyController = null, PlayerName = "Lucas", DynamaxBand = true
        });
        core.Start();
        core.Submit(BattleChoice.Fight(Mine, 0) with { Dynamax = true }, BattleChoice.Fight(Foe, 0));
        Assert.Equal(440, snorlax.MaxHP);
        Assert.NotNull(snorlax.HeldItem);
        snorlax.CurrentHP = 110;
        Turn(core);
        Assert.Null(snorlax.HeldItem);
        Assert.Equal(110 + 73, snorlax.CurrentHP);
    }

    // ---------------------------------------------------------------- Intimidate

    [Theory]
    [InlineData("Inner Focus")]
    [InlineData("Oblivious")]
    [InlineData("Own Tempo")]
    [InlineData("Scrappy")]
    public void FourAbilitiesKeepAnIntimidateOffByTheLaterRulesAndNoneInPlatinum(string ability)
    {
        // Platinum: nothing of theirs is asked, and the Attack falls a stage
        var old = With(Mon("Machamp", 50), ability: ability);
        Wild(old, With(Mon("Gyarados", 50), ability: "Intimidate"), rules: Platinum);
        Assert.Equal(-1, old.StatStages[StatType.Attack]);

        // From Generation 8 each has an onTryBoost that takes the Attack out of an Intimidate's change and says so
        var kept = With(Mon("Machamp", 50), ability: ability);
        var said = Opening(Wild(kept, With(Mon("Gyarados", 50), ability: "Intimidate"), rules: Modern));
        Assert.Equal(0, kept.StatStages.GetValueOrDefault(StatType.Attack));
        Assert.Contains($"Machamp's {ability} prevents its Attack from being lowered!", said);
    }

    [Fact]
    public void AnotherAbilityStillLosesAStageToAnIntimidateByTheLaterRules()
    {
        var machamp = With(Mon("Machamp", 50), ability: "Guts");
        Wild(machamp, With(Mon("Gyarados", 50), ability: "Intimidate"), rules: Modern);
        Assert.Equal(-1, machamp.StatStages[StatType.Attack]);
    }

    [Fact]
    public void AnAdrenalineOrbGoesOffThoughTheIntimidateWasKeptOff()
    {
        // Showdown's adrenalineorb: it "activates if Intimidate is blocked by an ability ... which deletes boost.atk"
        var machamp = With(Mon("Machamp", 50), ability: "Inner Focus", item: "Adrenaline Orb");
        Wild(machamp, With(Mon("Gyarados", 50), ability: "Intimidate"), rules: Modern);
        Assert.Equal(0, machamp.StatStages.GetValueOrDefault(StatType.Attack));
        Assert.Equal(1, machamp.StatStages.GetValueOrDefault(StatType.Speed));
        Assert.Null(machamp.HeldItem);
    }

    [Fact]
    public void BehindASubstituteItIsTheSubstituteThatAnswersAnIntimidate()
    {
        // Showdown's intimidate stops at "target.volatiles['substitute']" before any ability is asked
        var machamp = Idling(With(Mon("Machamp", 50, "Substitute"), ability: "Inner Focus"));
        var core = Against(new[] { machamp }, new[] { Mon("Magikarp", 50), With(Mon("Gyarados", 50), ability: "Intimidate") }, rules: Modern);
        Turn(core);
        core.Submit(BattleChoice.Fight(Mine, 1), BattleChoice.Switch(Foe, 1));
        var said = Lines(core.TakeLog());
        Assert.Equal(0, machamp.StatStages.GetValueOrDefault(StatType.Attack));
        Assert.Contains("But it failed!", said);
        Assert.DoesNotContain(said, s => s.Contains("prevents its Attack"));
    }

    // ---------------------------------------------------------------- Effect Spore

    private static Pokemon Spored(Pokemon attacker, Ruleset rules, int chance, int pick = 0)
    {
        var breloom = With(Mon("Breloom", 50), ability: "Effect Spore");
        Turn(Wild(attacker, breloom, rolls: Calm().Force(RollKind.AbilityChance, chance).Force(RollKind.AbilityPick, pick), rules: rules));
        return attacker;
    }

    [Theory]
    // One draw of a hundred: sleep under 11, paralysis under 21, poison under 30 (Showdown's effectspore)
    [InlineData(0, StatusCondition.Sleep)]
    [InlineData(10, StatusCondition.Sleep)]
    [InlineData(11, StatusCondition.Paralyze)]
    [InlineData(20, StatusCondition.Paralyze)]
    [InlineData(21, StatusCondition.Poison)]
    [InlineData(29, StatusCondition.Poison)]
    [InlineData(30, StatusCondition.None)]
    [InlineData(99, StatusCondition.None)]
    public void EffectSporeDrawsOnceOutOfAHundredByTheLaterRules(int roll, StatusCondition given)
    {
        // The second die is fixed on a face that would give something else in Platinum: it is never thrown here
        Assert.Equal(given, Spored(Mon("Machamp", 50, "Tackle"), Modern, roll, pick: given == StatusCondition.Poison ? 2 : 0).Status);
    }

    [Theory]
    // Three times in ten, then one of the three alike: poison, paralysis, sleep in the table's order
    [InlineData(10, 0, StatusCondition.Poison)]
    [InlineData(10, 1, StatusCondition.Paralyze)]
    [InlineData(29, 2, StatusCondition.Sleep)]
    [InlineData(30, 0, StatusCondition.None)]
    public void EffectSporeKeepsItsTwoDrawsInPlatinum(int chance, int pick, StatusCondition given)
    {
        Assert.Equal(given, Spored(Mon("Machamp", 50, "Tackle"), Platinum, chance, pick).Status);
    }

    [Fact]
    public void EffectSporeDoesNothingToWhoeverPowderCantReachByTheLaterRules()
    {
        // runStatusImmunity('powder'): a Grass type, Overcoat, Safety Goggles. The die is on sleep's first face
        Assert.Equal(StatusCondition.None, Spored(Mon("Sceptile", 50, "Pound"), Modern, 0).Status);
        Assert.Equal(StatusCondition.None, Spored(With(Mon("Machamp", 50, "Tackle"), ability: "Overcoat"), Modern, 0).Status);
        Assert.Equal(StatusCondition.None, Spored(With(Mon("Machamp", 50, "Tackle"), item: "Safety Goggles"), Modern, 0).Status);
        // In Platinum a Grass type is as open to it as anyone
        Assert.Equal(StatusCondition.Poison, Spored(Mon("Sceptile", 50, "Pound"), Platinum, 0).Status);
        // And a move that doesn't touch draws nothing under either
        Assert.Equal(StatusCondition.None, Spored(Mon("Machamp", 50, "Rock Throw"), Modern, 0).Status);
    }

    // ---------------------------------------------------------------- Shed Skin

    [Theory]
    // (the draw of a hundred, cured in Platinum, cured after)
    [InlineData(29, true, true)]
    [InlineData(30, false, true)]
    [InlineData(32, false, true)]
    [InlineData(33, false, false)]
    public void ShedSkinCuresThirtyTimesInAHundredInPlatinumAndThirtyThreeAfter(int roll, bool platinum, bool modern)
    {
        foreach (var (rules, cured) in new[] { (Platinum, platinum), (Modern, modern) })
        {
            var arbok = With(Mon("Arbok", 50), ability: "Shed Skin");
            arbok.Status = StatusCondition.Paralyze;
            Turn(Wild(arbok, Mon("Magikarp", 50), rolls: Calm().Force(RollKind.AbilityChance, roll), rules: rules));
            Assert.Equal(cured ? StatusCondition.None : StatusCondition.Paralyze, arbok.Status);
        }
    }

    // ---------------------------------------------------------------- Wonder Skin

    /// <summary>A Ninetales that knows one move as the modern rules have it (Will-O-Wisp's 85, where Platinum's is 75).</summary>
    private static Pokemon Knowing(string move)
    {
        var p = Mon("Ninetales", 50);
        p.Moves.Clear();
        p.Moves.Add(new Move(MoveDatabase.Get(move).Under(Modern)));
        return p;
    }

    private static Pokemon WonderSkinned(Pokemon user, int roll)
    {
        var venomoth = With(Mon("Venomoth", 50), ability: "Wonder Skin");
        Turn(Wild(user, venomoth, rolls: Calm().Force(RollKind.Accuracy, roll), rules: Modern));
        return venomoth;
    }

    [Fact]
    public void WonderSkinSetsAStatusMovesAccuracyToFifty()
    {
        // Showdown's wonderskin: "return 50". Thunder Wave's 90 is 50: the 50th face of a hundred hits, the 51st misses
        Assert.Equal(StatusCondition.Paralyze, WonderSkinned(Knowing("Thunder Wave"), 49).Status);
        Assert.Equal(StatusCondition.None, WonderSkinned(Knowing("Thunder Wave"), 50).Status);
    }

    [Fact]
    public void WhatElseHasASayInTheAccuracyIsWorkedOutOnTheFifty()
    {
        // A Wide Lens is a tenth more: 50 × 110 / 100 = 55. Until 2026-12-05 the finished rate was scaled instead:
        // Will-O-Wisp's 85 × 110 / 100 = 93, × 50 / 85 = 54, and the 55th face missed
        Assert.Equal(85, Knowing("Will-O-Wisp").Moves[0].Accuracy);
        Assert.Equal(StatusCondition.Burn, WonderSkinned(With(Knowing("Will-O-Wisp"), item: "Wide Lens"), 54).Status);
        Assert.Equal(StatusCondition.None, WonderSkinned(With(Knowing("Will-O-Wisp"), item: "Wide Lens"), 55).Status);
    }

    [Fact]
    public void WonderSkinLeavesADamagingMoveAndABreakerOfAbilitiesAlone()
    {
        // Mold Breaker goes past it: Will-O-Wisp's own 85
        Assert.Equal(StatusCondition.Burn, WonderSkinned(With(Knowing("Will-O-Wisp"), ability: "Mold Breaker"), 84).Status);
        Assert.Equal(StatusCondition.None, WonderSkinned(With(Knowing("Will-O-Wisp"), ability: "Mold Breaker"), 85).Status);
        // A move that does damage keeps its accuracy: Fire Blast's 85 hits on the 85th face
        var venomoth = WonderSkinned(Knowing("Fire Blast"), 84);
        Assert.True(venomoth.CurrentHP < venomoth.MaxHP);
    }
}
