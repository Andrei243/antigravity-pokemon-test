using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// The battle rules among the leads of the bug hunt of 2026-12-05 that turned out real
/// (<c>docs/bug-hunt-2026-12-05.md</c>, 2.11 and the leads left at the end of section 3): each test says the right
/// answer, which is Pokémon Showdown's at the importer's pinned commit (<c>data/moves.ts</c>, <c>data/abilities.ts</c>,
/// <c>data/items.ts</c>), on the rules alone. All of them are rules of the later games: Platinum has none of these moves
/// and abilities.
/// </summary>
public class BattleLeadsTests
{
    private static readonly Ruleset Modern = Ruleset.Modern;

    private static Pokemon[] TwoBidoof() => new[] { Mon("Bidoof", 50), Mon("Bidoof", 50) };

    // ---------------------------------------------------------------- Stone Axe, Ceaseless Edge

    [Theory]
    [InlineData("Stone Axe")]
    [InlineData("Ceaseless Edge")]
    public void WhatAnAxeOrAnEdgeLeavesLiesRoundItsUsersFoesWhoeverItHit(string move)
    {
        // stoneaxe and ceaselessedge: "for (const side of source.side.foeSidesWithConditions()) side.addSideCondition(…)".
        // Aimed at the user's own partner in a double battle, the stones lay round the user's own side
        var core = Doubles(new[] { Mon("Scyther", 50, move), Mon("Snorlax", 50) }, TwoBidoof(), rules: Modern);

        DoubleTurn(core, (Mine, 0, Mine2), (Mine2, 0, null), (Foe, 0, null), (Foe2, 0, null));

        var (ours, theirs) = (core.Field.Side(BattleSide.Player), core.Field.Side(BattleSide.Enemy));
        Assert.False(ours.StealthRock);
        Assert.Equal(0, ours.Spikes);
        Assert.Equal(move == "Stone Axe", theirs.StealthRock);
        Assert.Equal(move == "Stone Axe" ? 0 : 1, theirs.Spikes);
    }

    // ---------------------------------------------------------------- Toxic Debris

    [Fact]
    public void ToxicDebrisStruckByItsPartnerScattersTheSpikesRoundTheFoes()
    {
        // toxicdebris: "const side = source.isAlly(target) ? source.side.foe : source.side". It did nothing at all
        var core = Doubles(new[] { Mon("Machop", 50, "Tackle"), With(Mon("Glimmora", 50), ability: "Toxic Debris") }, TwoBidoof(), rules: Modern);

        DoubleTurn(core, (Mine, 0, Mine2), (Mine2, 0, null), (Foe, 0, null), (Foe2, 0, null));

        Assert.Equal(1, core.Field.Side(BattleSide.Enemy).ToxicSpikes);
        Assert.Equal(0, core.Field.Side(BattleSide.Player).ToxicSpikes);
    }

    [Fact]
    public void ToxicDebrisStruckByAFoeStillScattersThemRoundThatFoe()
    {
        var core = Doubles(new[] { With(Mon("Glimmora", 50), ability: "Toxic Debris"), Mon("Snorlax", 50) },
            new[] { Mon("Machop", 50, "Tackle"), Mon("Bidoof", 50) }, rules: Modern);

        DoubleTurn(core, (Mine, 0, null), (Mine2, 0, null), (Foe, 0, Mine), (Foe2, 0, null));

        Assert.Equal(1, core.Field.Side(BattleSide.Enemy).ToxicSpikes);
        Assert.Equal(0, core.Field.Side(BattleSide.Player).ToxicSpikes);
    }

    // ---------------------------------------------------------------- an Intimidate and a Substitute

    [Theory]
    [InlineData("Guard Dog")]
    [InlineData("Mirror Armor")]
    public void AnIntimidateAsksNothingOfAFoeBehindASubstitute(string ability)
    {
        // intimidate's onStart: "if (target.volatiles['substitute']) this.add('-immune', target); else this.boost(…)".
        // No change is tried at all: Guard Dog raises nothing, Mirror Armor turns nothing back, and an Adrenaline Orb,
        // which answers a change tried (onAfterBoost), stays in its holder's hand
        var foe = With(Mon("Corviknight", 50, "Substitute"), ability: ability, item: "Adrenaline Orb");
        var gyarados = With(Mon("Gyarados", 50), ability: "Intimidate");
        var core = Against(new[] { Mon("Bidoof", 50), gyarados }, new[] { foe }, rules: Modern);
        Turn(core);
        Assert.True(core.At(Foe).HasSubstitute);

        SwitchTo(core, 1);

        Assert.Equal(0, foe.StatStages.GetValueOrDefault(StatType.Attack));
        Assert.Equal(0, gyarados.StatStages.GetValueOrDefault(StatType.Attack));
        Assert.Equal(0, foe.StatStages.GetValueOrDefault(StatType.Speed));
        Assert.Equal("Adrenaline Orb", foe.HeldItem?.Name);
    }

    // ---------------------------------------------------------------- a shape on screen

    [Fact]
    public void TheScreenShowsAShapeAsItsLineHasItNotAsTheTurnLeftIt()
    {
        // docs/bug-hunt-2026-12-05.md, 2.11: a Reshaped event made the screen's Pokémon take the rules' shape, which is
        // a turn ahead. A Cramorant that caught its Arrokuda with Surf and spat it at the Snorlax that hit it later in
        // the turn was shown without its catch throughout; and a Pokémon reshaped before it fainted and was replaced in
        // the same turn took the shape of whoever came in after it
        var cramorant = With(Mon("Cramorant", 50, "Surf"), ability: "Gulp Missile");
        var battle = Battle(cramorant, Mon("Snorlax", 50, "Tackle"), rules: Modern);
        battle.SelectMove(0);
        string? atTheTackle = "never read";
        for (int i = 0; i < 400 && !battle.IsBattleOver; i++)
        {
            if (battle.HUD.MenuState is not (BattleMenuState.Message or BattleMenuState.LearnMove)) break;
            if (battle.IsWaitingForConfirm && battle.CurrentMessage.Contains("used Tackle")) atTheTackle = battle.PlayerPokemon.Form;
            battle.ConfirmMessage();
            battle.Update(1f / 60f);
        }
        Assert.Equal("Cramorant-Gulping", atTheTackle);
        Assert.Null(battle.PlayerPokemon.Form);
    }

    // ---------------------------------------------------------------- a Sitrus Berry and Dynamax

    [Fact]
    public void ADynamaxedHoldersSitrusBerryGivesAQuarterOfItsOwnHp()
    {
        // sitrusberry: "this.heal(pokemon.baseMaxhp / 4)": a quarter of the HP before Dynamax (220: 55), not of the 440
        // it stands at, while the half it waits for is the 440's
        var snorlax = With(Mon("Snorlax", 50, "Splash"), item: "Sitrus Berry");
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
        snorlax.CurrentHP = 200;

        Turn(core);

        Assert.Null(snorlax.HeldItem);
        Assert.Equal(200 + 55, snorlax.CurrentHP);
    }

    [Fact]
    public void ASitrusBerryFlungAtAGiantGivesAQuarterOfItsOwnHp()
    {
        // docs/bug-hunt-2026-12-05.md, section 3's end: the berry a Fling throws is eaten by its target, whose quarter
        // is of the HP before Dynamax as a held one's is (sitrusberry: heal(pokemon.baseMaxhp / 4)): 55 of the 220,
        // where it had reckoned by the 440 the giant stands at
        var snorlax = Mon("Snorlax", 50, "Tackle");
        snorlax.DynamaxLevel = 10;
        snorlax.CurrentHP = 100;
        var party = new Party();
        party.Add(snorlax);
        var steelix = With(Mon("Steelix", 50, "Fling"), item: "Sitrus Berry");
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { steelix }, Random = Calm(), Rules = Modern,
            PlayerController = null, EnemyController = null, PlayerName = "Lucas", DynamaxBand = true
        });
        core.Start();
        core.TakeLog();
        core.Submit(BattleChoice.Fight(Mine, 0) with { Dynamax = true }, BattleChoice.Fight(Foe, 0));

        Assert.Null(steelix.HeldItem);
        Assert.Equal(440, snorlax.MaxHP);
        var events = core.TakeLog().SelectMany(e => e is Said s ? s.Shows.Concat(s.OnImpact).Prepend(e) : new[] { e }).ToList();
        // The berry is eaten after the hit it came with: the HP the hit left, then the heal
        int hit = events.OfType<Struck>().Last(s => s.Place == Mine).Hp;
        var heal = events.OfType<HpChanged>().Last(h => h.Place == Mine);
        Assert.True(heal.Healed);
        Assert.Equal(hit + 55, heal.Hp);
    }

    [Fact]
    public void AnEnigmaBerryHeldByAGiantGivesAQuarterOfItsOwnHp()
    {
        // docs/bug-hunt-2026-12-05.md, section 3's end: the Enigma Berry's quarter, as a Sitrus Berry's, is of the HP
        // before Dynamax (enigmaberry: heal(target.baseMaxhp / 4)): 55 of the 220, where it had reckoned by the 440
        var snorlax = With(Mon("Snorlax", 50, "Tackle"), item: "Enigma Berry");
        snorlax.DynamaxLevel = 10;
        snorlax.CurrentHP = 100;
        var party = new Party();
        party.Add(snorlax);
        var machamp = Mon("Machamp", 50, "Karate Chop");
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { machamp }, Random = Calm(), Rules = Modern,
            PlayerController = null, EnemyController = null, PlayerName = "Lucas", DynamaxBand = true
        });
        core.Start();
        core.TakeLog();
        core.Submit(BattleChoice.Fight(Mine, 0) with { Dynamax = true }, BattleChoice.Fight(Foe, 0));

        Assert.Null(snorlax.HeldItem);
        Assert.Equal(440, snorlax.MaxHP);
        var events = core.TakeLog().SelectMany(e => e is Said s ? s.Shows.Concat(s.OnImpact).Prepend(e) : new[] { e }).ToList();
        int hit = events.OfType<Struck>().Last(s => s.Place == Mine).Hp;
        var heal = events.OfType<HpChanged>().Last(h => h.Place == Mine);
        Assert.True(heal.Healed);
        Assert.Equal(hit + 55, heal.Hp);
    }
}
