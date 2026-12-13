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

    // ---------------------------------------------------------------- Heal Block and held items

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesAHealBlockKeepsLeftoversFromHealing(bool modern)
    {
        // docs/bug-hunt-2026-12-05.md, section 3's end: Platinum's Heal Block asks nothing of a held item (no subscript
        // of an item's heal reads it), the later games' stops every heal but a Z-Power's (healblock: onTryHeal false)
        var snorlax = With(Mon("Snorlax", 50, "Growl"), item: "Leftovers");
        snorlax.CurrentHP = 100;
        var core = Wild(snorlax, Mon("Bidoof", 50, "Growl"), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(modern ? 100 : 100 + snorlax.MaxHP / 16, snorlax.CurrentHP);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesAHealBlockLeavesASitrusBerryUneaten(bool modern)
    {
        // sitrusberry: onTryEatItem asks TryHeal, which a Heal Block answers false, so the berry stays where it is
        var snorlax = With(Mon("Snorlax", 50, "Growl"), item: "Sitrus Berry");
        snorlax.CurrentHP = snorlax.MaxHP / 2 + 10;
        int hit = snorlax.CurrentHP - 20;
        var core = Wild(snorlax, Mon("Bidoof", 50, "Sonic Boom"), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        if (modern)
        {
            Assert.Equal("Sitrus Berry", snorlax.HeldItem?.Name);
            Assert.Equal(hit, snorlax.CurrentHP);
        }
        else
        {
            Assert.Null(snorlax.HeldItem);
            Assert.True(snorlax.CurrentHP > hit);
        }
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesAHealBlockKeepsBlackSludgeFromHealingAPoisonType(bool modern)
    {
        // blacksludge: heal(maxhp / 16) for a Poison type, which onTryHeal turns down under a Heal Block
        var muk = With(Mon("Muk", 50, "Growl"), item: "Black Sludge");
        muk.CurrentHP = 100;
        var core = Wild(muk, Mon("Bidoof", 50, "Growl"), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(modern ? 100 : 100 + muk.MaxHP / 16, muk.CurrentHP);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesAHealBlockKeepsAShellBellFromHealing(bool modern)
    {
        // shellbell: heal(damage / 8) after the hit, turned down the same way
        var snorlax = With(Mon("Snorlax", 50, "Sonic Boom"), item: "Shell Bell");
        snorlax.CurrentHP = 100;
        var core = Wild(snorlax, Mon("Snorlax", 50, "Growl"), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(modern ? 100 : 100 + 20 / 8, snorlax.CurrentHP);
    }

    [Fact]
    public void UnderTheModernRulesAHealBlockLeavesAFlavourBerryUneatenAndConfusesNobody()
    {
        // figyberry: onTryEatItem asks TryHeal first; uneaten, it neither heals nor confuses whoever dislikes it
        var snorlax = With(Mon("Snorlax", 50, "Growl"), item: "Figy Berry");
        snorlax.CurrentHP = snorlax.MaxHP / 4 + 10;
        int hit = snorlax.CurrentHP - 20;
        var core = Wild(snorlax, Mon("Bidoof", 50, "Sonic Boom"), rules: Modern);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal("Figy Berry", snorlax.HeldItem?.Name);
        Assert.Equal(hit, snorlax.CurrentHP);
        Assert.False(core.At(Mine).IsConfused);
    }

    [Fact]
    public void UnderTheModernRulesAHealBlockLeavesAnEnigmaBerryUneaten()
    {
        // enigmaberry: onHit asks TryHeal before it is eaten
        var snorlax = With(Mon("Snorlax", 50, "Growl"), item: "Enigma Berry");
        var core = Wild(snorlax, Mon("Machop", 50, "Rock Smash"), rules: Modern);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.True(snorlax.CurrentHP < snorlax.MaxHP);
        Assert.Equal("Enigma Berry", snorlax.HeldItem?.Name);
    }

    [Fact]
    public void ASitrusBerryKeptByAHealBlockIsEatenAsTheBlockWearsOff()
    {
        // The turn's end counts the Heal Block down before its berries look at the holder's HP (BattleCore.Turn.cs)
        var snorlax = With(Mon("Snorlax", 50, "Growl"), item: "Sitrus Berry");
        snorlax.CurrentHP = snorlax.MaxHP / 2 - 10;
        var core = Wild(snorlax, Mon("Bidoof", 50, "Growl"), rules: Modern);
        core.At(Mine).Volatile.HealBlockTurns = 1;
        Turn(core);
        Assert.Null(snorlax.HeldItem);
        Assert.Equal(snorlax.MaxHP / 2 - 10 + snorlax.MaxHP / 4, snorlax.CurrentHP);
    }

    [Fact]
    public void UnderTheModernRulesABerryPluckedByAHealBlockedPokemonIsGoneAndHealsNothing()
    {
        // pluck: the berry is taken and its Eat run on the user, whose heal a Heal Block turns down
        var starly = Mon("Starly", 50, "Pluck");
        starly.CurrentHP = 40;
        var core = Wild(starly, With(Mon("Snorlax", 50, "Growl"), item: "Sitrus Berry"), rules: Modern);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Null(core.At(Foe).Pokemon!.HeldItem);
        Assert.Equal(40, starly.CurrentHP);
    }

    // An ability's heal under a Heal Block. Platinum's asks nothing of an ability (no subscript of Water Absorb's, the
    // weather's or Poison Heal's reads BATTLEMON_HEAL_BLOCK_TURNS); the later games' turns down every this.heal()
    // (data/abilities.ts: Water Absorb, Volt Absorb, Dry Skin, Earth Eater, Rain Dish, Ice Body, Poison Heal,
    // Hospitality), while Regenerator's pokemon.heal() goes round it

    [Theory]
    [InlineData("Vaporeon", "Water Absorb", "Water Gun", false)]
    [InlineData("Vaporeon", "Water Absorb", "Water Gun", true)]
    [InlineData("Jolteon", "Volt Absorb", "Thunder Shock", false)]
    [InlineData("Jolteon", "Volt Absorb", "Thunder Shock", true)]
    [InlineData("Toxicroak", "Dry Skin", "Water Gun", false)]
    [InlineData("Toxicroak", "Dry Skin", "Water Gun", true)]
    [InlineData("Orthworm", "Earth Eater", "Mud-Slap", false)]
    [InlineData("Orthworm", "Earth Eater", "Mud-Slap", true)]
    public void UnderTheModernRulesAHealBlockLeavesAnAbsorbedMoveHarmlessAndHealingNothing(string species, string ability, string move, bool modern)
    {
        // waterabsorb: onTryHit returns null whatever this.heal() answers, so the move is still taken in
        var holder = With(Mon(species, 50, "Growl"), ability: ability);
        holder.CurrentHP = 60;
        var core = Wild(holder, Mon("Bidoof", 50, move), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(modern ? 60 : 60 + holder.MaxHP / 4, holder.CurrentHP);
    }

    [Theory]
    [InlineData("Ludicolo", "Rain Dish", BattleWeather.Rain, 16, false)]
    [InlineData("Ludicolo", "Rain Dish", BattleWeather.Rain, 16, true)]
    [InlineData("Spheal", "Ice Body", BattleWeather.Hail, 16, false)]
    [InlineData("Spheal", "Ice Body", BattleWeather.Hail, 16, true)]
    [InlineData("Toxicroak", "Dry Skin", BattleWeather.Rain, 8, false)]
    [InlineData("Toxicroak", "Dry Skin", BattleWeather.Rain, 8, true)]
    public void UnderTheModernRulesAHealBlockKeepsTheWeathersAbilitiesFromHealing(string species, string ability, BattleWeather sky, int share, bool modern)
    {
        var holder = With(Mon(species, 50, "Growl"), ability: ability);
        holder.CurrentHP = 100;
        var core = Wild(holder, Mon("Bidoof", 50, "Growl"), rules: modern ? Modern : Ruleset.Platinum, sky: sky);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(modern ? 100 : 100 + holder.MaxHP / share, holder.CurrentHP);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesAHealBlockedPoisonHealNeitherHurtsNorHeals(bool modern)
    {
        // poisonheal: onDamage heals and returns false, so the poison's damage is gone whether the heal is or not
        var gliscor = With(Mon("Gliscor", 50, "Growl"), ability: "Poison Heal");
        gliscor.CurrentHP = 100;
        gliscor.Status = StatusCondition.Poison;
        var core = Wild(gliscor, Mon("Bidoof", 50, "Growl"), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(modern ? 100 : 100 + gliscor.MaxHP / 8, gliscor.CurrentHP);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesHospitalityDoesNotHealAHealBlockedAlly(bool modern)
    {
        // hospitality: this.heal(ally.baseMaxhp / 4, ally, pokemon), which the ally's own Heal Block turns down
        var snorlax = Mon("Snorlax", 50, "Growl");
        snorlax.CurrentHP = 100;
        var core = Doubles(new[] { snorlax, Mon("Bidoof", 50, "Growl"), With(Mon("Sinistcha", 50, "Growl"), ability: "Hospitality") },
            new[] { Mon("Bidoof", 50, "Growl"), Mon("Bidoof", 50, "Growl") }, rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        core.Submit(BattleChoice.Fight(Mine, 0), BattleChoice.Switch(Mine2, 2), BattleChoice.Fight(Foe, 0), BattleChoice.Fight(Foe2, 0));
        Assert.Equal("Sinistcha", core.At(Mine2).Pokemon!.Species.Name);
        Assert.Equal(modern ? 100 : 100 + snorlax.MaxHP / 4, snorlax.CurrentHP);
    }

    [Fact]
    public void UnderTheModernRulesRegeneratorStillHealsAHealBlockedPokemonAsItLeaves()
    {
        // regenerator: pokemon.heal(), not this.heal(), so no onTryHeal is asked
        var slowbro = With(Mon("Slowbro", 50, "Growl"), ability: "Regenerator");
        slowbro.CurrentHP = 100;
        var core = Wild(slowbro, Mon("Bidoof", 50, "Growl"), rules: Modern, bench: Mon("Snorlax", 50, "Growl"));
        core.At(Mine).Volatile.HealBlockTurns = 5;
        SwitchTo(core, 1);
        Assert.Equal(100 + slowbro.MaxHP / 3, slowbro.CurrentHP);
    }

    // ---------------------------------------------------------------- what a record knows of species caught

    [Fact]
    public void AnSosBattlesRecordKnowsWhetherEveryAllyItCanBringWasCaught()
    {
        // docs/bug-hunt-2026-12-05.md, 2.11: a Repeat Ball reads whether the target's species was caught, and a record
        // (or a battle put down and taken up again) knew that only of the species that opened the battle. A Cubone's
        // call may bring a Marowak (its line) or a Kangaskhan (sos-allies.json's pair), and a totem's first call the
        // ally its aura names: a record must know of each, or the same throw at an ally replays as another catch rate.
        var caught = new HashSet<string> { "Marowak", "Kangaskhan", "Pikachu" };
        CoreSetup Setup(Pokemon wild, TotemAura? aura = null, BattleFormat format = BattleFormat.Sos)
        {
            var party = new Party();
            party.Add(Mon("Bidoof", 50));
            return new CoreSetup
            {
                PlayerParty = party, WildPokemon = new List<Pokemon> { wild }, Format = format, Random = Calm(), Rules = Modern,
                PlayerController = null, EnemyController = null, PlayerName = "Lucas",
                Conditions = new BattleConditions { HasCaught = s => caught.Contains(s.Name), TotemAura = aura }
            };
        }

        var again = BattleRecordFile.Opening(Setup(Mon("Cubone", 30))).ToSetup().Conditions;
        Assert.True(again.HasCaught(PokemonDatabase.Get("Marowak")!));
        Assert.True(again.HasCaught(PokemonDatabase.Get("Kangaskhan")!));
        Assert.False(again.HasCaught(PokemonDatabase.Get("Cubone")!));
        Assert.False(again.HasCaught(PokemonDatabase.Get("Pikachu")!));

        var totem = BattleRecordFile.Opening(Setup(Mon("Gumshoos", 30), new TotemAura(new[] { StatType.Defense }, Ally: "Pikachu"))).ToSetup().Conditions;
        Assert.True(totem.HasCaught(PokemonDatabase.Get("Pikachu")!));

        // A battle of one wild Pokémon that no call can join keeps only that one's, as before
        var single = Setup(Mon("Cubone", 30), format: BattleFormat.Single);
        Assert.Empty(BattleRecordFile.Opening(single).Conditions.Caught);
    }
}
