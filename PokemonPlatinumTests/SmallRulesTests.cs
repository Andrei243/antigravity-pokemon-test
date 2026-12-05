using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Small rules that gave the wrong answer until the bug hunt of 2026-12-05 (<c>docs/bug-hunt-2026-12-05.md</c>, 2.6,
/// 2.3 to 2.5, 2.9, 2.10 and the sleeper of 2.11): each test says the right answer, from the original where it has one.
/// </summary>
public class SmallRulesTests
{
    private static Pokemon Egg(string species = "Togepi")
    {
        var egg = new Pokemon(PokemonDatabase.Get(species)!, 1, Gender.Male, Nature.Hardy, false);
        egg.IsEgg = true;
        return egg;
    }

    // ---------------------------------------------------------------- LEAD_FRIENDSHIP with an Egg in front

    [Theory]
    [InlineData(255, "good")]
    [InlineData(20, "bad")]
    public void TheLeadsFriendshipIsTheFirstNonEggs(int friendship, string said)
    {
        // The original's GetFirstNonEggInParty: an Egg keeps the cycles left to its hatching where a Pokémon keeps its
        // friendship, and six scripts read the variable (the fan clubs' raters among them)
        var library = ScriptLibrary.FromSources(("test", """
            script S
              if var LEAD_FRIENDSHIP >= 150 goto Good
              say "bad"
              end
            label Good
              say "good"
            """), ("common", ""));
        var host = new HeadlessScriptHost();
        var egg = Egg();
        egg.Friendship = friendship >= 150 ? 10 : 200; // its cycles: the opposite of what the Pokémon behind it feels
        var behind = Mon("Turtwig", 20);
        behind.Friendship = friendship;
        host.Party.Add(egg);
        host.Party.Add(behind);
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.First(s => s.File == "test"), null, null);
        runner.RunToEnd();
        Assert.Equal(said, host.Transcript.Select(t => t.Text).Last());
    }

    [Fact]
    public void ATeamOfEggsAloneHasNoLeadsFriendship()
    {
        var library = ScriptLibrary.FromSources(("test", """
            script S
              if var LEAD_FRIENDSHIP == 0 goto None
              say "some"
              end
            label None
              say "none"
            """), ("common", ""));
        var host = new HeadlessScriptHost();
        var egg = Egg();
        egg.Friendship = 40;
        host.Party.Add(egg);
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.First(s => s.File == "test"), null, null);
        runner.RunToEnd();
        Assert.Equal("none", host.Transcript.Select(t => t.Text).Last());
    }

    // ---------------------------------------------------------------- an Egg knows no field move (2.11's lead)

    private static Pokemon EggWith(string move)
    {
        var egg = Egg("Bidoof");
        egg.Moves.Clear();
        egg.Moves.Add(new Move(MoveDatabase.Get(move)));
        return egg;
    }

    [Fact]
    public void AnEggOpensNoWayInTheField()
    {
        // ScrCmd_FindPartySlotWithMove passes an Egg by ("if (Pokemon_GetValue(mon, MON_DATA_IS_EGG, NULL) != FALSE)
        // continue;"), and an Egg knows moves from the start: its species' first ones and what its parents hand down
        // (in Platinum's daycare.c its father's HM moves too, so an Egg could carry Surf itself)
        var party = new Party();
        party.Add(EggWith("Surf"));
        Assert.Equal(PokemonPlatinumEngine.Overworld.FieldMoves.None, PokemonPlatinumEngine.Overworld.FieldMovement.MovesOf(party));
        Assert.Null(PokemonPlatinumEngine.Overworld.FieldMoveRules.Knower(party, PokemonPlatinumEngine.Overworld.FieldMove.Surf));

        // The Pokémon behind it is the one that knows it
        var bibarel = Mon("Bibarel", 30, "Surf");
        party.Add(bibarel);
        Assert.True(PokemonPlatinumEngine.Overworld.FieldMovement.MovesOf(party).HasFlag(PokemonPlatinumEngine.Overworld.FieldMoves.Surf));
        Assert.Same(bibarel, PokemonPlatinumEngine.Overworld.FieldMoveRules.Knower(party, PokemonPlatinumEngine.Overworld.FieldMove.Surf));
    }

    [Fact]
    public void AScriptsKnowsPassesAnEggBy()
    {
        var library = ScriptLibrary.FromSources(("test", """
            script S
              if knows "Cut" goto Able
              say "nobody"
              end
            label Able
              say "somebody"
            """), ("common", ""));
        var host = new HeadlessScriptHost();
        host.Party.Add(EggWith("Cut"));
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.First(s => s.File == "test"), null, null);
        runner.RunToEnd();
        Assert.Equal("nobody", host.Transcript.Select(t => t.Text).Last());
    }

    // ---------------------------------------------------------------- a raider's Quick Claw

    [Fact]
    public void AQuickClawOnTheThirdRaiderDoesNotBreakTheTurnsOrder()
    {
        // A raid's side has four places, numbered 0, 2, 4 and 6, and every place draws a number for the turn: the
        // raiders hold nothing of their own, so a claw reaches the third only by changing hands (Trick, Bestow)
        var allies = Raids.Allies(Raids.Den("rolling_1")!, 7, 1, 40);
        Assert.True(allies.Count >= 2);
        allies[1].Party.Members[0].HeldItem = ItemDatabase.Get("Quick Claw"); // PlayerSlots[2], place number 4
        var party = new Party();
        party.Add(Mon("Rillaboom", 60, "Wood Hammer"));
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(),
            WildPokemon = { Mon("Onix", 40, "Rock Slide") },
            Random = new BattleRandom(33001), Rules = Ruleset.Modern, Format = BattleFormat.Raid,
            Raid = new RaidTerms(3, allies), PlayerName = "Victor"
        });
        Assert.True(battle.Core.IsRaid);
        for (int i = 0; i < 6000 && !battle.IsBattleOver; i++)
        {
            if (battle.HUD.MenuState == BattleMenuState.Message) battle.ConfirmMessage();
            else battle.SelectMove(0);
            battle.Update(1f / 60f);
        }
        Assert.True(battle.IsBattleOver);
    }

    // ---------------------------------------------------------------- Nincada's shell

    [Fact]
    public void AShedinjaIsItsNincadasInEverythingTheOriginalsCopyKeeps()
    {
        // evolution.c: the shell is Pokemon_Copy of the Pokémon with its species, ball, item, markings, ribbons,
        // nickname, condition, Mail and capsule changed, and nothing else
        var nincada = Mon("Nincada", 20, "Scratch", "Harden");
        nincada.OriginalTrainer = new TrainerMark("Mindy", 12345, PlayerLook.Girl);
        nincada.Region = "Hoenn";
        nincada.Met("Route 116", new DateTime(2026, 5, 4));
        nincada.Pokerus = 0x21;
        nincada.Cool = 30;
        nincada.Sheen = 12;
        nincada.Marks = 5;
        nincada.Moves[0].PPUps = 2;
        var party = new Party();
        party.Add(nincada);
        var bag = new Inventory();
        bag.AddItem(ItemDatabase.Get("Poké Ball")!, 2);
        var context = new EvolutionContext { Party = party, Bag = bag };
        var outcome = Evolution.Evolve(nincada, Evolution.Find(nincada, EvolutionTrigger.LevelUp, context)!, context);

        var shell = outcome.Shed;
        Assert.NotNull(shell);
        Assert.Equal("Shedinja", shell!.Species.Name);
        Assert.Equal(nincada.OriginalTrainer, shell.OriginalTrainer);
        Assert.Equal("Hoenn", shell.Region);
        Assert.Equal(("Route 116", nincada.MetLevel, nincada.MetDate), (shell.MetLocation, shell.MetLevel, shell.MetDate));
        Assert.Equal(0x21, shell.Pokerus);
        Assert.Equal((30, 12), (shell.Cool, shell.Sheen));
        Assert.Equal(nincada.Personality, shell.Personality);
        Assert.Equal(2, shell.Moves[0].PPUps);
        // What the original takes away, and what a new Pokémon has of its own
        Assert.Equal(0, shell.Marks);
        Assert.Equal("Poké Ball", shell.Ball);
        Assert.NotSame(nincada, shell);
        Assert.Equal(Guid.Empty, shell.Id);
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
    }

    // ---------------------------------------------------------------- CopyStateFrom and PP Ups

    [Fact]
    public void CopyStateFromTakesThePpUpsOfAMoveKeptInItsPlace()
    {
        var a = Mon("Bidoof", 5, "Tackle");
        var b = a.Clone();
        b.Moves[0].PPUps = 3;
        b.Moves[0].CurrentPP = b.Moves[0].MaxPP;
        var kept = a.Moves[0];
        a.CopyStateFrom(b);
        Assert.Same(kept, a.Moves[0]);
        Assert.Equal(3, a.Moves[0].PPUps);
        Assert.Equal(b.Moves[0].MaxPP, a.Moves[0].CurrentPP);
    }

    // ---------------------------------------------------------------- a sleeper saved and loaded

    [Fact]
    public void ASleepersTurnsLeftAreKeptByTheSave()
    {
        var p = Mon("Snorlax", 30, "Tackle");
        p.Status = StatusCondition.Sleep;
        p.SleepTurns = 4;
        var saved = SavedPokemonData.FromPokemon(p);
        var back = saved.ToPokemon();
        Assert.Equal(StatusCondition.Sleep, back.Status);
        Assert.Equal(4, back.SleepTurns);
        Assert.Contains("\"sleepTurns\": 4", GameDataFiles.Serialize(saved));
    }

    [Fact]
    public void OneThatIsNotAsleepWritesNoTurnsAndAnOlderSavesSleeperReadsAsBefore()
    {
        var awake = Mon("Snorlax", 30, "Tackle");
        awake.SleepTurns = 3; // left over from a sleep cured outside a battle's own bookkeeping
        var saved = SavedPokemonData.FromPokemon(awake);
        Assert.Equal(0, saved.SleepTurns);
        Assert.DoesNotContain("sleepTurns", GameDataFiles.Serialize(saved), StringComparison.OrdinalIgnoreCase);

        // A save from before the field was kept has none: its sleeper has no turns left, as it always read
        var old = SavedPokemonData.FromPokemon(Mon("Snorlax", 30, "Tackle"));
        old.Status = (int)StatusCondition.Sleep;
        Assert.Equal(0, old.ToPokemon().SleepTurns);
        // ... and a file that says more turns than any sleep lasts is cut to it
        old.SleepTurns = 200;
        Assert.Equal(7, old.ToPokemon().SleepTurns);
    }

    // ---------------------------------------------------------------- the wallet's top

    [Fact]
    public void TheWalletStopsAtTheOriginalsTop()
    {
        Assert.Equal(999_999, Wallet.Most);
        Assert.Equal(999_999, Wallet.Add(999_990, 500));
        Assert.Equal(999_999, Wallet.Add(999_999, int.MaxValue));
        Assert.Equal(0, Wallet.Add(100, -500));
        Assert.Equal(1_500, Wallet.Add(1_000, 500));
        Assert.Equal(999_999, Wallet.Held(5_000_000));
        Assert.Equal(0, Wallet.Held(-3));
        Assert.Equal(Wallet.Most, MomSavings.Most);
    }

    [Fact]
    public void AScriptsGiftOfMoneyStopsAtTheWalletsTop()
    {
        var library = ScriptLibrary.FromSources(("test", """
            script S
              givemoney 600000
              givemoney 600000
            """), ("common", ""));
        var host = new HeadlessScriptHost { Money = 3000 };
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.First(s => s.File == "test"), null, null);
        runner.RunToEnd();
        Assert.Equal(Wallet.Most, host.Money);
    }

    // ---------------------------------------------------------------- the Metronome item under the modern rules (2.3)

    [Fact]
    public void AMetronomesBonusBeginsWithTheSecondUseInARowUnderTheModernRules()
    {
        // Showdown's metronome item: dmgMod [4096, 4915, 5734, 6553, 7372, 8192] by the uses in a row before this one.
        // The count was read one behind: the second use had no bonus and the item stopped a step short of twice
        var machamp = With(Mon("Machamp", 50, "Tackle"), item: "Metronome");
        var blastoise = Idling(Mon("Blastoise", 50));
        var core = Wild(machamp, blastoise, Calm(), Ruleset.Modern);
        var dealt = new List<int>();
        for (int use = 0; use < 7; use++)
        {
            blastoise.CurrentHP = blastoise.MaxHP;
            Turn(core);
            dealt.Add(blastoise.MaxHP - blastoise.CurrentHP);
        }
        int[] steps = { 4096, 4915, 5734, 6553, 7372, 8192, 8192 };
        for (int use = 0; use < 7; use++)
            Assert.Equal((int)Formulas.RoundHalfDown((long)dealt[0] * steps[use]), dealt[use]);
        Assert.True(dealt[1] > dealt[0], $"the second use in a row dealt {dealt[1]} after {dealt[0]}");
        Assert.Equal(dealt[0] * 2, dealt[5]);
    }

    [Fact]
    public void UnderPlatinumsRulesAMetronomeAddsATenthAUseAsItDid()
    {
        // BattleSystem_CalcMoveDamage: damage * (10 + count) / 10, the count nought on the first use and ten at most
        var machamp = With(Mon("Machamp", 50, "Tackle"), item: "Metronome");
        var blastoise = Idling(Mon("Blastoise", 50));
        var core = Wild(machamp, blastoise, Calm(), Ruleset.Platinum);
        var dealt = new List<int>();
        for (int use = 0; use < 12; use++)
        {
            blastoise.CurrentHP = blastoise.MaxHP;
            Turn(core);
            dealt.Add(blastoise.MaxHP - blastoise.CurrentHP);
        }
        for (int use = 0; use < 12; use++)
            Assert.Equal(dealt[0] * (10 + Math.Min(use, 10)) / 10, dealt[use]);
    }

    // ---------------------------------------------------------------- Speed Boost on the turn its holder came in (2.4)

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void SpeedBoostWaitsOutTheTurnItsHolderWasSwitchedInOn(bool modern)
    {
        // battle_lib.c, BattleSystem_TriggerTurnEndAbility: no rise while fakeOutTurnNumber == totalTurns + 1, which
        // BattleSystem_UpdateAfterSwitch sets as a Pokémon is switched in; Showdown's speedboost asks activeTurns
        var rules = modern ? Ruleset.Modern : Ruleset.Platinum;
        var yanmega = With(Idling(Mon("Yanmega", 50)), ability: "Speed Boost");
        var core = Wild(Idling(Mon("Bulbasaur", 50)), Idling(Mon("Blastoise", 50)), Calm(), rules, bench: new[] { yanmega });
        SwitchTo(core, 1);
        Assert.Equal(0, yanmega.StatStages.GetValueOrDefault(StatType.Speed));
        Turn(core);
        Assert.Equal(1, yanmega.StatStages.GetValueOrDefault(StatType.Speed));
        Turn(core);
        Assert.Equal(2, yanmega.StatStages.GetValueOrDefault(StatType.Speed));
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void SpeedBoostRisesOnTheFirstTurnOfTheOneThatLedAndOfOneSentInForAFallenOne(bool modern)
    {
        var rules = modern ? Ruleset.Modern : Ruleset.Platinum;
        // The one that led: its entry turn is the battle's first, and the turn's end raises it
        var lead = With(Idling(Mon("Yanmega", 50)), ability: "Speed Boost");
        var core = Wild(lead, Idling(Mon("Blastoise", 50)), Calm(), rules);
        Turn(core);
        Assert.Equal(1, lead.StatStages.GetValueOrDefault(StatType.Speed));

        // One sent in for a fallen Pokémon comes in once the turn's end is past (BattleSystem_CleanupFaintedMon set the
        // place's turn as the other fell), and the end of the turn after it, its first, raises it
        var fallen = Idling(Mon("Bulbasaur", 5));
        fallen.CurrentHP = 1;
        var next = With(Idling(Mon("Yanmega", 50)), ability: "Speed Boost");
        core = Wild(fallen, Mon("Blastoise", 50, "Tackle"), Calm(), rules, bench: new[] { next });
        Turn(core);
        SendIn(core, 1);
        Assert.Equal(0, next.StatStages.GetValueOrDefault(StatType.Speed));
        Turn(core);
        Assert.Equal(1, next.StatStages.GetValueOrDefault(StatType.Speed));
    }

    // ---------------------------------------------------------------- Synchronize and bad poison (2.5)

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void SynchronizeGivesPlainPoisonBackForBadPoisonUnderPlatinumsRulesAlone(bool modern)
    {
        // BattleSystem_SynchronizeStatus runs subscript_poison for MON_CONDITION_ANY_POISON; from Generation 5 the bad
        // poison itself comes back. Blissey is Normal: neither Poison nor Steel, so it can be poisoned
        var alakazam = With(Idling(Mon("Alakazam", 50)), ability: "Synchronize");
        var blissey = Mon("Blissey", 50, "Toxic");
        var core = Wild(alakazam, blissey, Calm(), modern ? Ruleset.Modern : Ruleset.Platinum);
        Turn(core);
        Assert.Equal(StatusCondition.Toxic, alakazam.Status);
        Assert.Equal(modern ? StatusCondition.Toxic : StatusCondition.Poison, blissey.Status);
    }

    [Fact]
    public void SynchronizeStillGivesABurnAParalysisAndPlainPoisonBackAsTheyAre()
    {
        foreach (var (move, status) in new[] { ("Will-O-Wisp", StatusCondition.Burn), ("Thunder Wave", StatusCondition.Paralyze), ("Poison Powder", StatusCondition.Poison) })
        {
            var alakazam = With(Idling(Mon("Alakazam", 50)), ability: "Synchronize");
            var blissey = Mon("Blissey", 50, move);
            Turn(Wild(alakazam, blissey, Calm(), Ruleset.Platinum));
            Assert.Equal(status, alakazam.Status);
            Assert.Equal(status, blissey.Status);
        }
    }
}
