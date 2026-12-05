using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// A move taken in place of another in the middle of a battle is kept by the battle's record (found 2026-12-05). The
/// answer to "which move should be forgotten?" is no choice of the rules': the screen asks it on a wanted move and
/// changed both copies of the Pokémon itself, so a record of the seed and the answers knew nothing of it, and played
/// again (the Vs. Recorder's file fought headless or watched, a suspended battle caught up) every later use of that
/// place was the move forgotten. The record now names each by its wanted move's place among the battle's.
/// </summary>
public class LearnedMoveRecordTests
{
    // A Turtwig a point short of level 9, where it learns Absorb, knowing four moves; a trainer whose first Pokémon
    // falls to anything and whose second stands a while
    private static (Party Party, Trainer Trainer) Sides()
    {
        var turtwig = Mon("Turtwig", 8, "Tackle", "Withdraw", "Growl", "Leer");
        turtwig.CurrentExp = Pokemon.GetExpForLevel(9, turtwig.Species.GrowthRate) - 1;
        var party = new Party();
        party.Add(turtwig);
        var bidoof = Mon("Bidoof", 2, "Growl");
        bidoof.CurrentHP = 1;
        var trainer = new Trainer { Id = "ace", Name = "Vera", TrainerClass = "Ace Trainer", PrizeMoney = 100 };
        trainer.Party.Add(bidoof);
        trainer.Party.Add(Mon("Geodude", 12, "Harden"));
        return (party, trainer);
    }

    private static BattleCore Core()
    {
        var (party, trainer) = Sides();
        return new BattleCore(new CoreSetup
        {
            PlayerParty = party, Trainers = new List<Trainer> { trainer }, Random = Steady(5), Rules = Ruleset.Platinum,
            PlayerController = null, EnemyController = null, PlayerName = "Lucas"
        });
    }

    [Fact]
    public void ARecordPlaysAMoveTakenInBattleWhereItWasTaken()
    {
        var first = Core();
        first.Start();
        first.Submit(BattleChoice.Fight(Mine, 0), BattleChoice.Fight(Foe, 0));
        var wanted = Assert.Single(first.Log.OfType<MoveWanted>());
        Assert.Equal("Absorb", wanted.Move);
        // The screen's question answered: Tackle is forgotten for it
        first.Learn(0, wanted.Pokemon, 0, wanted.Move);
        if (first.Request is ReplacementRequest replace) first.Submit(BattleChoice.Switch(replace.Place, 1));
        for (int turn = 0; turn < 3 && first.Result == BattleResult.None; turn++)
            first.Submit(BattleChoice.Fight(Mine, 0), BattleChoice.Fight(Foe, 0));
        Assert.Contains("Turtwig used Absorb!", Lines(first.Log));

        var record = first.Record!;
        Assert.Equal(new LearnedMove(0, 0), Assert.Single(record.Learned!));

        var again = Core();
        again.Replay(record);
        Assert.Equal(Lines(first.Log), Lines(again.Log));
        Assert.Equal(record.Learned, again.Record!.Learned);

        // Without what the record keeps of it the same answers are another battle: the place still holds Tackle
        var without = Core();
        without.Replay(record with { Learned = null });
        Assert.Contains("Turtwig used Tackle!", Lines(without.Log).Skip(Lines(first.Log).IndexOf("Turtwig used Absorb!")));
        Assert.DoesNotContain("Turtwig used Absorb!", Lines(without.Log));
    }

    [Fact]
    public void ABattleInWhichNoMoveWasTakenKeepsNoneAndAWantedMoveGivenUpHasNoEntry()
    {
        var core = Core();
        core.Start();
        core.Submit(BattleChoice.Fight(Mine, 0), BattleChoice.Fight(Foe, 0));
        Assert.Single(core.Log.OfType<MoveWanted>());
        Assert.Null(core.Record!.Learned);
        // A place the Pokémon doesn't have is no move forgotten
        core.Learn(0, core.At(Mine).Pokemon!, 7, "Absorb");
        Assert.Null(core.Record!.Learned);
    }

    // ------------------------------------------------------------------ through the screen

    private static BattleEngine Screen()
    {
        var (party, trainer) = Sides();
        return new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), Trainers = new List<Trainer> { trainer },
            Random = Steady(5), Rules = Ruleset.Platinum, PlayerName = "Lucas"
        });
    }

    /// <summary>Plays the battle to its end: the first move every turn, and the question of a wanted move answered by forgetting the first.</summary>
    private static void Play(BattleEngine battle)
    {
        for (int i = 0; i < 4000 && !battle.IsBattleOver; i++)
        {
            if (battle.IsLearningMove) battle.ChooseLearn(0);
            else if (battle.HUD.MenuState is BattleMenuState.Message or BattleMenuState.LearnMove) battle.ConfirmMessage();
            else if (battle.HUD.MenuState == BattleMenuState.Main) battle.SelectMove(0);
            battle.Update(1f / 60f);
        }
        Assert.True(battle.IsBattleOver);
    }

    [Fact]
    public void TheRecordersFileReplaysWatchesAndCatchesUpWithTheMoveTaken()
    {
        var battle = Screen();
        Play(battle);
        Assert.Equal("Absorb", battle.PlayerParty.Members[0].Moves[0].Name);
        var lines = Lines(battle.Core.Log);
        Assert.Contains("Turtwig used Absorb!", lines);

        // The Vs. Recorder's file keeps it, through its text and back
        var file = battle.RecordFile(new DateTime(2026, 12, 5))!;
        var learned = Assert.Single(file.Learned!);
        Assert.Equal((0, 0), (learned.Wanted, learned.Slot));
        var read = BattleRecordFile.Read(file.Serialize()).File!;
        Assert.Equal((0, 0), (read.Learned![0].Wanted, read.Learned[0].Slot));

        // Fought again with no screen, from the file alone
        Assert.Equal(lines, Lines(read.Replay().Log));

        // Watched: nobody is asked, and the move is taken as it was
        var watched = BattleEngine.ForReplay(read);
        for (int i = 0; i < 20000 && !watched.IsBattleOver && !watched.WatchBroke; i++) watched.Watch(1f / 10f, fast: true, leave: false);
        Assert.False(watched.WatchBroke);
        Assert.Equal(lines, Lines(watched.Core.Log));
        Assert.Equal("Absorb", watched.PlayerParty.Members[0].Moves[0].Name);

        // A suspended battle taken up: caught up from the record, the Pokémon holds the move it took
        var taken = Screen();
        Assert.True(taken.CatchUp(file.Record.Answers, file.Record.Learned));
        Assert.Equal(lines, Lines(taken.Core.Log));
        Assert.Equal("Absorb", taken.PlayerParty.Members[0].Moves[0].Name);
        Assert.Equal(file.Record.Learned, taken.Core.Record!.Learned);

        // A file from before the answer was kept has none, and reads as it always did
        var old = BattleRecordFile.Read(file.Serialize()).File!;
        old.Learned = null;
        Assert.DoesNotContain("learned", old.Serialize(), StringComparison.OrdinalIgnoreCase);
        Assert.Null(old.Record.Learned);
    }
}
