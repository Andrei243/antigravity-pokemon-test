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

    [Fact]
    public void ToxicDebrisStruckByARivalOfItsOwnSideInARoyalScattersThemRoundThatSide()
    {
        // In a Battle Royal the three others share one side and are each other's foes (BattleCore.AreFoes), so a rival's
        // hit scatters the spikes round the attacker's side as a foe's does: Showdown's free-for-all rule, as far as a
        // shared side allows (rulings.md, "The Battle Royal"). Before the second pass it scattered nothing.
        var party = new Party();
        party.Add(Idling(Mon("Snorlax", 50)));
        Trainer Rival(string name, Pokemon p)
        {
            var t = new Trainer { Id = "royal_" + name, Name = name, TrainerClass = "Ace Trainer", PrizeMoney = 100 };
            t.Party.Add(p);
            return t;
        }
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, Format = BattleFormat.Royal, Random = Calm(), Rules = Modern, PlayerName = "Lucas",
            EnemyController = new Aimed(Foe, Foe2),
            Trainers = new List<Trainer>
            {
                Rival("ana", Mon("Machop", 50, "Tackle")),
                Rival("bo", Idling(With(Mon("Glimmora", 50), ability: "Toxic Debris"))),
                Rival("cy", Idling(Mon("Snorlax", 50)))
            }
        });
        core.Start();
        core.Submit(BattleChoice.Fight(Mine, core.At(Mine).Pokemon!.Moves.Count - 1));

        Assert.True(core.AreFoes(core.At(Foe), core.At(Foe2)));
        Assert.Equal(1, core.Field.Side(BattleSide.Enemy).ToxicSpikes);
        Assert.Equal(0, core.Field.Side(BattleSide.Player).ToxicSpikes);
    }

    /// <summary>The others of a Royal as a test wants them: one aims its first move at another, the rest sit the turn out.</summary>
    private sealed class Aimed(Place from, Place at) : IBattleController
    {
        public BattleChoice ChooseAction(BattleCore battle, Battler mine) =>
            mine.Place == from ? BattleChoice.Fight(mine.Place, 0, at) : BattleChoice.Fight(mine.Place, mine.Pokemon!.Moves.Count - 1);

        public int ChooseReplacement(BattleCore battle, Battler place) => -1;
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

    // The moves a Heal Block keeps back. Platinum's are its own list of fourteen (battle_lib.c's sMovesAffectedByHealBlock:
    // the drains are not on it, and they hit and only heal nothing); the later games' are every move flagged heal
    // (data/moves.ts' healblock: onDisableMove, onBeforeMove), the drains among them, but for a Z-Move or a Max Move
    // (!move.isZ && !move.isMax). And a heal of another asks that other's Heal Block (onTryHeal), whoever heals.

    /// <summary>A wild battle with a Z-Ring and a Dynamax Band, under the modern rules.</summary>
    private static BattleCore Powered(Pokemon mine, Pokemon foe)
    {
        var party = new Party();
        party.Add(mine);
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { foe }, Random = Calm(), Rules = Modern,
            PlayerController = null, EnemyController = null, PlayerName = "Lucas", ZRing = true, DynamaxBand = true
        });
        core.Start();
        return core;
    }

    [Theory]
    [InlineData("Recover", false, true)]
    [InlineData("Recover", true, true)]
    [InlineData("Giga Drain", false, false)]
    [InlineData("Giga Drain", true, true)]
    [InlineData("Dream Eater", false, false)]
    [InlineData("Dream Eater", true, true)]
    [InlineData("Shore Up", true, true)]
    [InlineData("Strength Sap", true, true)]
    [InlineData("Purify", true, true)]
    [InlineData("Parabolic Charge", true, true)]
    [InlineData("Heal Pulse", true, true)]
    [InlineData("Leech Seed", true, false)]
    [InlineData("Pain Split", true, false)]
    [InlineData("Soft-Boiled", true, true)]
    [InlineData("Soft-Boiled", false, true)]
    [InlineData("Rest", true, true)]
    [InlineData("Rest", false, true)]
    [InlineData("Milk Drink", true, true)]
    [InlineData("Milk Drink", false, true)]
    [InlineData("Morning Sun", true, true)]
    [InlineData("Morning Sun", false, true)]
    [InlineData("Synthesis", true, true)]
    [InlineData("Synthesis", false, true)]
    [InlineData("Moonlight", true, true)]
    [InlineData("Moonlight", false, true)]
    [InlineData("Swallow", true, true)]
    [InlineData("Swallow", false, true)]
    [InlineData("Heal Order", true, true)]
    [InlineData("Heal Order", false, true)]
    [InlineData("Slack Off", true, true)]
    [InlineData("Slack Off", false, true)]
    [InlineData("Roost", true, true)]
    [InlineData("Roost", false, true)]
    [InlineData("Lunar Dance", true, true)]
    [InlineData("Lunar Dance", false, true)]
    [InlineData("Healing Wish", true, true)]
    [InlineData("Healing Wish", false, true)]
    [InlineData("Wish", true, true)]
    [InlineData("Wish", false, true)]
    public void UnderTheModernRulesAHealBlockKeepsBackEveryMoveTheLaterGamesCallAHeal(string move, bool modern, bool keptBack)
    {
        var bidoof = Mon("Bidoof", 50, move);
        var core = Wild(bidoof, Idling(Mon("Snorlax", 50)), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Assert.Equal(keptBack, core.WhyNotMove(core.At(Mine), bidoof.Moves[0]) != null);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void UnderTheModernRulesADrainBlockedThisTurnIsNotUsedAtAll(bool modern)
    {
        // The foe's Heal Block lands first; Platinum's Giga Drain still hits and heals nothing, the later games' is refused
        var bidoof = Mon("Bidoof", 50, "Giga Drain");
        bidoof.CurrentHP = 50;
        var alakazam = Mon("Alakazam", 50, "Heal Block");
        var core = Wild(bidoof, alakazam, rules: modern ? Modern : Ruleset.Platinum);
        var said = Turn(core);
        Assert.Equal(50, bidoof.CurrentHP);
        if (modern)
        {
            Assert.Contains("Bidoof can't use Giga Drain while it is kept from healing!", said);
            Assert.Equal(alakazam.MaxHP, alakazam.CurrentHP);
        }
        else Assert.True(alakazam.CurrentHP < alakazam.MaxHP);
    }

    [Fact]
    public void UnderTheModernRulesAHealBlockedPokemonMayStillUseAHealingMoveAsAZMove()
    {
        var roserade = With(Mon("Roserade", 50, "Giga Drain"), item: "Grassium Z");
        var core = Powered(roserade, Idling(Mon("Snorlax", 50)));
        core.At(Mine).Volatile.HealBlockTurns = 5;
        Assert.NotNull(core.WhyNot(BattleChoice.Fight(Mine, 0)));
        Assert.Null(core.WhyNot(BattleChoice.Fight(Mine, 0) with { ZMove = true }));
        core.Submit(BattleChoice.Fight(Mine, 0) with { ZMove = true }, BattleChoice.Fight(Foe, 0));
        Assert.Contains("Roserade used Bloom Doom!", Lines(core.TakeLog()));
    }

    [Fact]
    public void UnderTheModernRulesAHealBlockedPokemonMayStillUseAHealingMoveAsAMaxMove()
    {
        var roserade = Mon("Roserade", 50, "Recover");
        roserade.DynamaxLevel = 10;
        var core = Powered(roserade, Idling(Mon("Snorlax", 50)));
        core.At(Mine).Volatile.HealBlockTurns = 5;
        core.Submit(BattleChoice.Fight(Mine, 0) with { Dynamax = true }, BattleChoice.Fight(Foe, 0));
        Assert.Contains("Roserade used Max Guard!", Lines(core.TakeLog()));
    }

    [Fact]
    public void EveryMoveTheModernHealBlockKeepsBackIsAMoveOfTheData()
    {
        foreach (var name in PokemonPlatinumEngine.Battle.Effects.LaterAbilities.Healing)
            Assert.True(MoveDatabase.Get(name) != null, name);
    }

    [Fact]
    public void GMaxFinaleDoesNotHealAHealBlockedAlly()
    {
        // gmaxfinale: this.heal(pokemon.maxhp / 6, pokemon, source, move) for each of the side, which the ally's own
        // Heal Block turns down; the user, not blocked, is healed
        var alcremie = Mon("Alcremie", 50, "Dazzling Gleam");
        alcremie.DynamaxLevel = 10;
        alcremie.GigantamaxFactor = true;
        alcremie.CurrentHP = 60;
        var snorlax = Idling(Mon("Snorlax", 50));
        snorlax.CurrentHP = 100;
        var party = new Party();
        party.Add(alcremie);
        party.Add(snorlax);
        var trainer = new Trainer { Id = "ace", Name = "Vera", TrainerClass = "Ace Trainer", PrizeMoney = 100, DoubleBattle = true };
        trainer.Party.Add(Idling(Mon("Snorlax", 50)));
        trainer.Party.Add(Idling(Mon("Snorlax", 50)));
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, Trainers = new List<Trainer> { trainer }, Format = BattleFormat.Double, Random = Calm(), Rules = Modern,
            PlayerController = null, EnemyController = null, PlayerName = "Lucas", DynamaxBand = true
        });
        core.Start();
        core.At(Mine2).Volatile.HealBlockTurns = 5;
        core.Submit(BattleChoice.Fight(Mine, 0) with { Dynamax = true }, BattleChoice.Fight(Mine2, 0), BattleChoice.Fight(Foe, 0), BattleChoice.Fight(Foe2, 0));
        var said = Lines(core.TakeLog());
        Assert.Contains("Alcremie used G-Max Finale!", said);
        Assert.Contains("Alcremie regained health!", said);
        Assert.DoesNotContain("Snorlax regained health!", said);
        Assert.Equal(100, snorlax.CurrentHP);
    }

    [Fact]
    public void FloralHealingDoesNotHealAHealBlockedTarget()
    {
        // floralhealing: this.heal() turned down by the target's onTryHeal, so "-fail"
        var blissey = Idling(Mon("Blissey", 50));
        var core = Wild(Mon("Comfey", 50, "Floral Healing"), blissey, rules: Modern);
        blissey.CurrentHP = 100;
        core.At(Foe).Volatile.HealBlockTurns = 5;
        Turn(core);
        Assert.Equal(100, blissey.CurrentHP);
    }

    [Fact]
    public void PollenPuffDoesNotHealAHealBlockedAlly()
    {
        // healblock's onTryHeal: an ally's Pollen Puff is turned down, as its user's own Heal Block turns it down (onTryMove)
        var ally = Idling(Mon("Snorlax", 50));
        var core = Doubles(new[] { Mon("Ribombee", 50, "Pollen Puff"), ally }, new[] { Idling(Mon("Snorlax", 50)), Idling(Mon("Snorlax", 50)) }, rules: Modern);
        ally.CurrentHP = 100;
        core.At(Mine2).Volatile.HealBlockTurns = 5;
        DoubleTurn(core, (Mine, 0, Mine2), (Mine2, 0, null), (Foe, 0, null), (Foe2, 0, null));
        Assert.Equal(100, ally.CurrentHP);
    }

    // A move one move calls (Sleep Talk, Assist, Copycat) under a Heal Block. Platinum's calling moves never draw a move
    // the block keeps back (Move_CanBeMetronomed, BtlCmd_TrySleepTalk's check of the usable moves), so with nothing
    // else to draw they fail. Showdown draws it all the same and stops it as it starts: healblock's onModifyMove, the
    // one its own onBeforeMove can't reach, since a called move is used without a BeforeMove (data/moves.ts).

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void UnderTheModernRulesSleepTalkDrawsAHealBlockedRestAndIsStopped(bool modern)
    {
        var snorlax = Mon("Snorlax", 50, "Sleep Talk", "Rest");
        snorlax.Status = StatusCondition.Sleep;
        snorlax.SleepTurns = 5;
        snorlax.CurrentHP = 100;
        var core = Wild(snorlax, Idling(Mon("Blastoise", 50)), rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        var said = Turn(core);
        if (modern) InOrder(said, "Snorlax used Sleep Talk!", "Snorlax can't use Rest while it is kept from healing!");
        else InOrder(said, "Snorlax used Sleep Talk!", "But it failed!");
        Assert.DoesNotContain("Snorlax used Rest!", said);
        Assert.Equal(100, snorlax.CurrentHP);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void UnderTheModernRulesAssistDrawsAHealBlockedMoveAndIsStopped(bool modern)
    {
        var machamp = Mon("Machamp", 50, "Assist");
        machamp.CurrentHP = 100;
        var core = Wild(machamp, Idling(Mon("Blastoise", 50)), rules: modern ? Modern : Ruleset.Platinum, bench: Mon("Chansey", 50, "Soft-Boiled"));
        core.At(Mine).Volatile.HealBlockTurns = 5;
        var said = Turn(core);
        if (modern) InOrder(said, "Machamp used Assist!", "Machamp can't use Soft-Boiled while it is kept from healing!");
        else InOrder(said, "Machamp used Assist!", "But it failed!");
        Assert.Equal(100, machamp.CurrentHP);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void UnderTheModernRulesCopycatCopiesAHealBlockedRecoverAndIsStopped(bool modern)
    {
        // The faster Alakazam recovers first; the slow, blocked Snorlax copies it
        var snorlax = Mon("Snorlax", 50, "Copycat");
        snorlax.CurrentHP = 100;
        var alakazam = Mon("Alakazam", 50, "Recover");
        alakazam.CurrentHP = 50;
        var core = Wild(snorlax, alakazam, rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        var said = Turn(core);
        if (modern) InOrder(said, "Foe Alakazam used Recover!", "Snorlax used Copycat!", "Snorlax can't use Recover while it is kept from healing!");
        else InOrder(said, "Foe Alakazam used Recover!", "Snorlax used Copycat!", "But it failed!");
        Assert.Equal(100, snorlax.CurrentHP);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void UnderTheModernRulesASnatchedRecoverIsStoppedByTheSnatchersHealBlock(bool modern)
    {
        // Snatch goes first and takes the foe's Recover; the snatcher's block stops it as it starts (UseAs)
        var snorlax = Mon("Snorlax", 50, "Snatch");
        snorlax.CurrentHP = 100;
        var alakazam = Mon("Alakazam", 50, "Recover");
        alakazam.CurrentHP = 50;
        var core = Wild(snorlax, alakazam, rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        var said = Turn(core);
        InOrder(said, "Snorlax used Snatch!", "Snorlax snatched Foe Alakazam's move!");
        if (modern)
        {
            InOrder(said, "Snorlax snatched Foe Alakazam's move!", "Snorlax can't use Recover while it is kept from healing!");
            Assert.Equal(100, snorlax.CurrentHP);
        }
        Assert.Equal(50, alakazam.CurrentHP);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void UnderTheModernRulesMeFirstOnADrainIsStoppedByItsUsersHealBlock(bool modern)
    {
        // The faster Alakazam copies the slow Snorlax's Giga Drain; under the modern rules its block stops the copy (CallMove)
        var alakazam = Mon("Alakazam", 50, "Me First");
        alakazam.CurrentHP = 50;
        var snorlax = Mon("Snorlax", 50, "Giga Drain");
        var core = Wild(alakazam, snorlax, rules: modern ? Modern : Ruleset.Platinum);
        core.At(Mine).Volatile.HealBlockTurns = 5;
        int before = snorlax.CurrentHP;
        var said = Turn(core);
        if (modern)
        {
            InOrder(said, "Alakazam used Me First!", "Alakazam can't use Giga Drain while it is kept from healing!", "Foe Snorlax used Giga Drain!");
            Assert.Equal(before, snorlax.CurrentHP);
        }
        else Assert.True(snorlax.CurrentHP < before);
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
