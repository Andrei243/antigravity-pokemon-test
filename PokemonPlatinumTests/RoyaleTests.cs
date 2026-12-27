using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using Xunit;
using static PokemonPlatinumTests.CoreScenario;

namespace PokemonPlatinumTests;

/// <summary>The Z-A Royale's rules (plan 23 · Z23; docs/mechanics/rulings.md, "The Z-A Royale").</summary>
public class RoyaleTests
{
    private static readonly DateTime Night = new(2026, 12, 14);

    [Fact]
    public void EachRanksThresholdIsTwentyMoreThanTheLast()
    {
        Assert.Equal('Z', Royale.Letter(0));
        Assert.Equal('A', Royale.Letter(25));
        Assert.Equal(100, Royale.Threshold(0));
        Assert.Equal(600, Royale.Threshold(25));
        for (int rank = 1; rank < Royale.Ranks; rank++)
        {
            Assert.Equal(Royale.Threshold(rank - 1) + 20, Royale.Threshold(rank));
            Assert.Equal((char)(Royale.Letter(rank - 1) - 1), Royale.Letter(rank));
        }
    }

    [Theory]
    [InlineData(0)]
    [InlineData(1)]
    [InlineData(2)]
    public void AWritenRanksThresholdGivesItsTicketOnceAndNoSooner(int rank)
    {
        var story = new StoryState();
        story.SetVar(Royale.RankVar, rank);
        var royale = new Royale();
        royale.Begin(Night);
        int n = 0;
        while (story.Var(Royale.PointsVar) + Royale.PointsFor(1) < Royale.Threshold(rank))
        {
            Assert.False(royale.Win(story, $"royale_{++n:00}", 1, cardMet: false).Ticket);
            Assert.Equal(0, story.Var(Royale.TicketVar));
        }
        Assert.True(royale.Win(story, $"royale_{++n:00}", 1, cardMet: false).Ticket);
        Assert.Equal(1, story.Var(Royale.TicketVar));
        Assert.True(story.Var(Royale.PointsVar) >= Royale.Threshold(rank));
        Assert.False(royale.Win(story, $"royale_{++n:00}", 1, cardMet: false).Ticket);
    }

    [Fact]
    public void NoTicketIsGivenAtRankA()
    {
        var story = new StoryState();
        story.SetVar(Royale.RankVar, Royale.Ranks - 1);
        story.SetVar(Royale.PointsVar, 10_000);
        var royale = new Royale();
        royale.Begin(Night);
        Assert.False(royale.Win(story, "royale_01", 3, cardMet: true).Ticket);
        Assert.Equal(0, story.Var(Royale.TicketVar));
    }

    [Fact]
    public void AWinIsWorthItsTiersPointsAndTheCardsBonus()
    {
        var story = new StoryState();
        var royale = new Royale();
        royale.Begin(Night);
        Assert.Equal(new RoyaleWin(20, 0, 20, false), royale.Win(story, "royale_01", 1, cardMet: false));
        Assert.Equal(new RoyaleWin(30, 20, 70, false), royale.Win(story, "royale_02", 2, cardMet: true));
        Assert.Equal(new RoyaleWin(40, 0, 110, true), royale.Win(story, "royale_03", 3, cardMet: false));
        Assert.True(royale.BeatenTonight("royale_02"));
        // Beaten for the night only: the story never hears of them
        Assert.False(story.HasDefeated("royale_02"));
    }

    [Fact]
    public void ANightIsTheDateItBeganOn()
    {
        Assert.Equal(Night, Royale.NightOf(Night.AddHours(22)));
        Assert.Equal(Night, Royale.NightOf(Night.AddDays(1).AddHours(2)));
        Assert.Equal(Night.AddDays(1), Royale.NightOf(Night.AddDays(1).AddHours(20)));
        Assert.NotEqual(Royale.CardOf(Night), Royale.CardOf(Night.AddDays(1)));
        Assert.Equal(Royale.CardOf(Night), Royale.CardOf(Night.AddDays(3)));
    }

    [Fact]
    public void ANightsDrawIsTheSameEveryTimeAndAnotherTheNextNight()
    {
        var table = RoyaleTable.Default;
        var tonight = Ids(Royale.Draw(Night, 0, table));
        Assert.Equal(tonight, Ids(Royale.Draw(Night, 0, table)));
        Assert.All(tonight, Assert.NotNull);
        // Over a week of nights at least one is another; every one draws a challenger of its own slot
        Assert.Contains(Enumerable.Range(1, 7), d => !Ids(Royale.Draw(Night.AddDays(d), 0, table)).SequenceEqual(tonight));
        Assert.NotEqual(tonight, Ids(Royale.Draw(Night.AddDays(1), 0, table)));
        var drawn = Royale.Draw(Night, 0, table);
        for (int i = 0; i < table.Slots.Count; i++) Assert.Equal(table.Slots[i], drawn[i]!.Slot);
        // A rank past Y draws from the stronger band
        Assert.All(Royale.Draw(Night, 2, table), c => Assert.True(c!.FromRank <= 2 && 2 <= c.ToRank));
    }

    private static List<string?> Ids(List<RoyaleChallenger?> drawn) => drawn.Select(c => c?.Trainer.Id).ToList();

    [Fact]
    public void TheTablesChallengersAreTheErasAndWellFormed()
    {
        var table = RoyaleTable.Default;
        var dex = PokemonDatabase.Everyone().Where(s => s.DexNumbers.ContainsKey("lumiose-city") == true).Select(s => s.Name).ToHashSet();
        Assert.NotEmpty(dex);
        Assert.Equal(table.Challengers.Count, table.Challengers.Select(c => c.Trainer.Id).Distinct().Count());
        foreach (var c in table.Challengers)
        {
            Assert.True(Royale.IsChallenger(c.Trainer.Id), c.Trainer.Id);
            Assert.Contains(c.Slot, table.Slots);
            Assert.InRange(c.Tier, 1, 3);
            Assert.NotEmpty(c.Trainer.Party);
            Assert.All(c.Trainer.Party, m => Assert.Contains(m.Species, dex));
            Assert.Null(TrainerDatabase.Get(c.Trainer.Id));
        }
        // Every slot has someone at every rank
        for (int rank = 0; rank < Royale.Ranks; rank++)
            Assert.All(Royale.Draw(Night, rank, table), Assert.NotNull);
        Assert.False(Royale.IsChallenger("royale_vert_1"));
        Assert.False(Royale.IsChallenger("za_promotion_y"));
    }

    [Fact]
    public void TheCardIsScoredFromTheBattlesLog()
    {
        // Bidoof against a Magikarp that can only Splash: no hit taken, one type, over in a turn or two
        var core = Wild(Of(Gender.Male, "Bidoof", 30, "Tackle"), Of(Gender.Male, "Magikarp", 5, "Splash"));
        for (int t = 0; t < 10 && core.Result == BattleResult.None; t++) Turn(core);
        Assert.Equal(BattleResult.PlayerVictory, core.Result);
        Assert.True(Royale.Score(core.Log, core.Turn, RoyaleCard.NoHitTaken));
        Assert.True(Royale.Score(core.Log, core.Turn, RoyaleCard.OneType));
        Assert.True(Royale.Score(core.Log, core.Turn, RoyaleCard.WithinThreeTurns));
        Assert.False(Royale.Score(core.Log, 4, RoyaleCard.WithinThreeTurns));

        // A Magikarp that Tackles back: a hit taken
        var hurt = Wild(Of(Gender.Male, "Bidoof", 8, "Tackle"), Of(Gender.Male, "Magikarp", 12, "Tackle"));
        for (int t = 0; t < 30 && hurt.Result == BattleResult.None; t++) Turn(hurt);
        Assert.False(Royale.Score(hurt.Log, hurt.Turn, RoyaleCard.NoHitTaken));

        // Two of no type in common
        var two = Wild(Of(Gender.Male, "Bidoof", 5, "Growl"), Of(Gender.Male, "Magikarp", 30, "Splash"), bench: Of(Gender.Male, "Pikachu", 40, "Thunder Shock"));
        Turn(two);
        SwitchTo(two, 1);
        for (int t = 0; t < 10 && two.Result == BattleResult.None; t++) Turn(two);
        Assert.False(Royale.Score(two.Log, two.Turn, RoyaleCard.OneType));
    }

    [Theory]
    [InlineData(120, 3, true)]
    [InlineData(121, 4, false)]
    public void TheThreeTurnCardIsMetByAWinInTheThirdTurnAndNotTheFourth(int foeHp, int turnWon, bool met)
    {
        // Dragon Rage takes 40 every turn from a Magikarp that only Splashes: 120 HP fall in the third turn, 121 in the
        // fourth. BattleCore.Turn counts the turns finished, so a win in the fourth reads 3, and "3 <= 3" met the card
        // a turn late (the bug hunt's thirteenth pass)
        var foe = Of(Gender.Male, "Magikarp", 100, "Splash");
        foe.CurrentHP = foeHp;
        var core = Wild(Of(Gender.Male, "Dratini", 30, "Dragon Rage"), foe, Calm());
        int turns = 0;
        while (core.Result == BattleResult.None && turns < 10) { Turn(core); turns++; }
        Assert.Equal(BattleResult.PlayerVictory, core.Result);
        Assert.Equal(turnWon, turns);
        Assert.Equal(met, Royale.Score(core.Log, core.Turn, RoyaleCard.WithinThreeTurns));
    }

    [Fact]
    public void TheNightAndItsBeatenGoRoundTheSave()
    {
        var royale = new Royale();
        Assert.Null(royale.ToSave());
        royale.Begin(Night);
        royale.Win(new StoryState(), "royale_04", 1, false);
        var back = new Royale();
        back.Load(royale.ToSave());
        Assert.Equal(Night, back.Night);
        Assert.True(back.BeatenTonight("royale_04"));
        // A new night forgets the last one's beaten
        Assert.True(back.Begin(Night.AddDays(1)));
        Assert.False(back.BeatenTonight("royale_04"));
    }
}

/// <summary>The Royale in a whole game (plan 23 · Z23): the zones by day and by night, a challenger beaten, and the save.</summary>
[Collection("Shared clocks and dice")]
public class RoyaleGameTests
{
    private const float Frame = 1f / 60f;
    private static readonly DateTime Day = new(2026, 12, 14);

    private static (GameEngine Engine, GameEngine.Driver Game) Begin()
    {
        Dice.Seed(41);
        // (in turns, which these battles are played out by: in real time they are LiveEraTests')
        var engine = new GameEngine(new GameSettings { Muted = true, Battles = BattlesChoice.TurnBased });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        var game = engine.Drive;
        engine.NewGameRegion = RegionDatabase.Lumiose;
        engine.StartNewGame();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Garchomp")!, 60));
        game.State = GameState.Overworld;
        game.TrainersLookOnArrival = false;
        return (engine, game);
    }

    private static void End()
    {
        InputManager.Feed(null);
        Dice.Seed(null);
        GameClock.Fixed = null;
        GameClock.FixedDate = null;
        Ruleset.Use(RulesPreset.Platinum);
    }

    private static void Run(GameEngine engine, ActionFrame frame)
    {
        InputManager.Feed(frame);
        engine.Update(Frame);
    }

    private static List<NPC> Slots(Map city) =>
        city.Everyone.Where(n => n.Key?.StartsWith(GameEngine.RoyaleSlotPrefix) == true && n.Key != "royale_judge").ToList();

    [Fact]
    public void NobodyStandsInTheZonesByDayAndTheNightsDrawByNight()
    {
        try
        {
            var (engine, game) = Begin();
            // After the engine has applied its options, which set the clock
            GameClock.FixedDate = Day;
            GameClock.Fixed = TimeOfDay.Day;
            var city = MapDatabase.Get(Royale.MapName);
            game.Place(city, 60, 110, Direction.Down);
            Run(engine, ActionFrame.None);
            Assert.False(game.Story.Has(Royale.NightFlag));
            Assert.Equal(4, Slots(city).Count);
            Assert.DoesNotContain(city.NPCs, n => Slots(city).Contains(n));

            GameClock.Fixed = TimeOfDay.Night;
            for (int f = 0; f < 3; f++) Run(engine, ActionFrame.None);
            Assert.True(game.Story.Has(Royale.NightFlag));
            var standing = Slots(city).Where(n => city.NPCs.Contains(n)).ToList();
            Assert.Equal(4, standing.Count);
            var drawn = Royale.Draw(Day, 0, RoyaleTable.Default).Select(c => c!.Trainer.Id).ToList();
            Assert.Equal(drawn, Slots(city).Select(n => n.TrainerData!.Id).ToList());
            Assert.All(standing, n => Assert.NotEmpty(n.TrainerData!.Party.Members));
            Assert.All(standing, n => Assert.Equal(RoyaleTable.Default.ById(n.TrainerData!.Id)!.Trainer.Name, n.TrainerData!.Name));
            Assert.NotNull(engine.RoyalePanelNow());
        }
        finally { End(); }
    }

    [Fact]
    public void AChallengerBeatenTonightIsBackTomorrowAndNeverBeatenForGood()
    {
        try
        {
            var (engine, game) = Begin();
            GameClock.FixedDate = Day;
            GameClock.Fixed = TimeOfDay.Night;
            var city = MapDatabase.Get(Royale.MapName);
            game.Place(city, 60, 110, Direction.Down);
            Run(engine, ActionFrame.None);
            var slot = Slots(city)[0];
            string id = slot.TrainerData!.Id;
            game.StartTrainerBattle(slot);
            BattleEngine? battle = null;
            for (int f = 0; f < 60 * 240 && (battle == null || game.State != GameState.Overworld || engine.ScriptRunning); f++)
            {
                battle ??= game.Battle;
                if (game.State == GameState.Battle && battle is { IsBattleOver: false } && battle.HUD.MenuState == BattleMenuState.Main)
                    battle.SelectMove(battle.PlayerPokemon.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status && m.Data.Power > 0));
                Run(engine, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            }
            Assert.Equal(BattleResult.PlayerVictory, battle!.Result);
            int tier = RoyaleTable.Default.ById(id)!.Tier;
            Assert.True(game.Story.Var(Royale.PointsVar) >= Royale.PointsFor(tier));
            Assert.True(slot.HasBattled);
            Assert.False(game.Story.HasDefeated(id));
            Assert.DoesNotContain(id, MapDatabase.DefeatedTrainerIds());
            var save = game.BuildSave();
            Assert.DoesNotContain(id, save.DefeatedTrainers);
            Assert.Equal(new[] { id }, save.Royale!.Beaten);

            // The next night the slot is drawn afresh and nobody there is beaten
            GameClock.FixedDate = Day.AddDays(1);
            for (int f = 0; f < 3; f++) Run(engine, ActionFrame.None);
            Assert.All(Slots(city), n => Assert.False(n.HasBattled));
            var drawn = Royale.Draw(Day.AddDays(1), 0, RoyaleTable.Default).Select(c => c!.Trainer.Id).ToList();
            Assert.Equal(drawn, Slots(city).Select(n => n.TrainerData!.Id).ToList());
            Assert.True(game.Story.Var(Royale.PointsVar) >= Royale.PointsFor(tier));
        }
        finally { End(); }
    }
    /// <summary>Plays whatever the field has started (a script, a battle) to its end, choosing a hurting move at each menu.</summary>
    private static BattleEngine? PlayOut(GameEngine engine, GameEngine.Driver game, bool weaken = false)
    {
        BattleEngine? battle = null;
        for (int f = 0; f < 60 * 240 && (game.State != GameState.Overworld || engine.ScriptRunning); f++)
        {
            battle ??= game.Battle;
            if (game.State == GameState.Battle && battle is { IsBattleOver: false } && battle.HUD.MenuState == BattleMenuState.Main)
            {
                // A long match is won by leaving each foe a single HP (as the harness does), so no faint of the player's asks who comes next
                if (weaken) foreach (var slot in battle.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                if (weaken && battle.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                if (weaken && battle.PlayerPokemon is { } lead) { lead.CurrentHP = lead.MaxHP; foreach (var m in lead.Moves) m.CurrentPP = m.MaxPP; }
                battle.SelectMove(battle.PlayerPokemon.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status && m.Data.Power > 0));
            }
            Run(engine, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
        }
        return battle;
    }

    [Fact]
    public void ALoadedSaveBringsBackItsOwnNightsBeaten()
    {
        try
        {
            var (engine, game) = Begin();
            GameClock.FixedDate = Day;
            GameClock.Fixed = TimeOfDay.Night;
            var city = MapDatabase.Get(Royale.MapName);
            game.Place(city, 60, 110, Direction.Down);
            Run(engine, ActionFrame.None);
            var (a, b) = (Slots(city)[0], Slots(city)[1]);
            game.StartTrainerBattle(a);
            Assert.Equal(BattleResult.PlayerVictory, PlayOut(engine, game)!.Result);
            var save = game.BuildSave();
            game.StartTrainerBattle(b);
            Assert.Equal(BattleResult.PlayerVictory, PlayOut(engine, game)!.Result);
            Assert.True(a.HasBattled && b.HasBattled);

            // The same night and rank, so only the load can tell the slots who was beaten
            game.ApplySave(save);
            game.State = GameState.Overworld;
            for (int f = 0; f < 3; f++) Run(engine, ActionFrame.None);
            Assert.True(a.HasBattled);
            Assert.False(b.HasBattled);
            Assert.Equal(save.StoryVariables![Royale.PointsVar], game.Story.Var(Royale.PointsVar));
        }
        finally { End(); }
    }

    [Fact]
    public void WithoutATicketTheJudgeOnlyExplains()
    {
        try
        {
            var (engine, game) = Begin();
            GameClock.FixedDate = Day;
            GameClock.Fixed = TimeOfDay.Night;
            var city = MapDatabase.Get(Royale.MapName);
            var judge = city.Everyone.Single(n => n.Key == "judge");
            game.Place(city, judge.GridX + 1, judge.GridY, Direction.Left);
            Run(engine, ActionFrame.None);
            game.Interact();
            Assert.Null(PlayOut(engine, game));
            Assert.Equal(0, game.Story.Var(Royale.RankVar));
        }
        finally { End(); }
    }

    /// <summary>Each promotion the judge sets and its prize (the first three and the first of plan 23 · Z24's); at A a ticket only gets a word.</summary>
    [Theory]
    [InlineData(0, "Rare Candy")]
    [InlineData(1, "PP Up")]
    [InlineData(2, "Lucky Egg")]
    [InlineData(3, "Hyper Potion")]
    [InlineData(25, null)]
    public void ATicketTakenToTheJudgeIsAPromotion(int rank, string? prize)
    {
        try
        {
            var (engine, game) = Begin();
            GameClock.FixedDate = Day;
            GameClock.Fixed = TimeOfDay.Night;
            var city = MapDatabase.Get(Royale.MapName);
            var judge = city.Everyone.Single(n => n.Key == "judge");
            game.Place(city, judge.GridX + 1, judge.GridY, Direction.Left);
            game.Story.SetVar(Royale.RankVar, rank);
            game.Story.SetVar(Royale.PointsVar, Royale.Threshold(rank));
            game.Story.SetVar(Royale.TicketVar, 1);
            Run(engine, ActionFrame.None);
            int had = prize == null ? 0 : game.Bag.GetQuantity(ItemDatabase.Get(prize)!);
            game.Interact();
            var battle = PlayOut(engine, game);
            if (prize == null)
            {
                Assert.Null(battle);
                Assert.Equal(rank, game.Story.Var(Royale.RankVar));
                Assert.Equal(1, game.Story.Var(Royale.TicketVar));
                return;
            }
            Assert.Equal(BattleResult.PlayerVictory, battle!.Result);
            Assert.Equal(rank + 1, game.Story.Var(Royale.RankVar));
            Assert.Equal(0, game.Story.Var(Royale.TicketVar));
            Assert.Equal(0, game.Story.Var(Royale.PointsVar));
            Assert.Equal(had + 1, game.Bag.GetQuantity(ItemDatabase.Get(prize)!));
            // The new rank draws its own night
            for (int f = 0; f < 3; f++) Run(engine, ActionFrame.None);
            var drawn = Royale.Draw(Day, rank + 1, RoyaleTable.Default).Select(c => c!.Trainer.Id).ToList();
            Assert.Equal(drawn, Slots(city).Select(n => n.TrainerData!.Id).ToList());
        }
        finally { End(); }
    }

    /// <summary>
    /// Every rank below A has its promotion written (plan 23 · Z24): a team of ours named za_promotion_<the next rank's
    /// letter>, and the judge's script battling it, so no ticket is ever given for a match nobody wrote.
    /// </summary>
    [Fact]
    public void EveryPromotionHasItsTeamAndItsMatch()
    {
        Assert.Equal(Royale.Ranks - 1, Royale.PromotionsWritten);
        string script = File.ReadAllText(Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "scripts", "za_centrico.txt"));
        const string letters = "ZYXWVUTSRQPONMLKJIHGFEDCBA";
        int lastTop = 0;
        for (int rank = 0; rank < Royale.PromotionsWritten; rank++)
        {
            string id = "za_promotion_" + char.ToLowerInvariant(letters[rank + 1]);
            var team = TrainerDatabase.Get(id);
            Assert.True(team != null, id + " has no team");
            Assert.Contains("as \"" + id + "\"", script);
            int top = team!.Party.Max(p => p.Level);
            Assert.True(top > lastTop, id + " is no stronger than the match before it");
            lastTop = top;
        }
    }

    /// <summary>
    /// The last match waits for the era's last Rogue Mega (plan 23 · Z24): with the Dragonite still loose the judge only
    /// says so; once it is calmed the match is fought and the promotion to A ends the era's story (LumioseHallOfFame).
    /// </summary>
    [Fact]
    public void ThePromotionToAEndsTheEra()
    {
        try
        {
            var (engine, game) = Begin();
            // A match of six: no switch offered at the foe's faints, which PlayOut would answer by switching to the one already out
            engine.Settings.BattleStyle = BattleStyle.Set;
            GameClock.FixedDate = Day;
            GameClock.Fixed = TimeOfDay.Night;
            var city = MapDatabase.Get(Royale.MapName);
            var judge = city.Everyone.Single(n => n.Key == "judge");
            game.Place(city, judge.GridX + 1, judge.GridY, Direction.Left);
            game.Story.SetVar(Royale.RankVar, 24);
            game.Story.SetVar(Royale.TicketVar, 1);
            Run(engine, ActionFrame.None);
            game.Interact();
            Assert.Null(PlayOut(engine, game));
            Assert.Equal(24, game.Story.Var(Royale.RankVar));
            Assert.False(game.Story.Has("LumioseHallOfFame"));

            game.Story.Set("FLAG_ZA_ROGUE_DRAGONITE_CALMED");
            game.Party.Clear();
            for (int k = 0; k < 6; k++) game.Party.Add(new Pokemon(PokemonDatabase.Get("Garchomp")!, 100));
            game.Place(city, judge.GridX + 1, judge.GridY, Direction.Left);
            Run(engine, ActionFrame.None);
            game.Interact();
            var battle = PlayOut(engine, game, weaken: true);
            Assert.Equal(BattleResult.PlayerVictory, battle!.Result);
            Assert.Equal(25, game.Story.Var(Royale.RankVar));
            Assert.True(game.Story.Has("LumioseHallOfFame"));
        }
        finally { End(); }
    }

    /// <summary>
    /// The era's level cap goes by the Royale's rank (plan 23 · Z24): its table has a cap for each of the 26 ranks, each the
    /// strongest of the promotion match out of that rank and A's its last, read by the rank and not by Badges; and in an era
    /// crossed into from Kalos the same caps are mapped by its levels.
    /// </summary>
    [Fact]
    public void TheErasCapGoesByTheRoyalesRank()
    {
        const string letters = "ZYXWVUTSRQPONMLKJIHGFEDCBA";
        var caps = LevelCaps.TableOf(RegionDatabase.Lumiose)!;
        Assert.Equal(Royale.Ranks, caps.Count);
        for (int rank = 0; rank < Royale.PromotionsWritten; rank++)
            Assert.Equal(TrainerDatabase.Get("za_promotion_" + char.ToLowerInvariant(letters[rank + 1]))!.Party.Max(p => p.Level), caps[rank]);
        Assert.Equal(caps[^2], caps[^1]);
        var capped = new RunRules { LevelCap = true };
        var story = new StoryState();
        Assert.Equal(caps[0], LevelCaps.For(capped, RegionDatabase.Lumiose, story));
        story.SetVar(Royale.RankVar, 10);
        Assert.Equal(caps[10], LevelCaps.For(capped, RegionDatabase.Lumiose, story));
        Assert.Equal(RegionDatabase.Get(RegionDatabase.Lumiose)!.Levels!.Map(caps[10]), LevelCaps.For(capped, RegionDatabase.Lumiose, story, crossed: true));
        // The era's end lifts it, as a Hall of Fame does
        story.Set("LumioseHallOfFame");
        Assert.Null(LevelCaps.For(capped, RegionDatabase.Lumiose, story));
    }
}
