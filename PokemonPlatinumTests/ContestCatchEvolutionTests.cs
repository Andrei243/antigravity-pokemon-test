using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// What a battle's end owes the field (found 2026-12-05): the Safari Game's balls, the Catching Show's catch and the
/// Bug-Catching Contest's balls and catch were kept in the callback that brings the field back, and a battle that ends
/// in an evolution never ran it (the field comes back from the evolution's scene). A contest is fought with one
/// Pokémon and a catch gives it EXP under the modern rules, so a level into an evolution lost the catch: it was in
/// neither the contest nor the team, and the Sport Balls thrown were given back. A whole game with no window, on
/// seeded dice, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class ContestCatchEvolutionTests
{
    private const float Frame = 1f / 60f;

    private static void Run(GameEngine engine, bool press = false)
    {
        InputManager.Feed(press ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
        engine.Update(Frame);
    }

    [Fact]
    public void AContestsCatchAndItsBallsAreKeptWhenTheBattleEndsInAnEvolution()
    {
        Dice.Seed(31);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = "Johto";
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            game.State = GameState.Overworld;
            // A Caterpie a point short of the level it evolves at: the catch's EXP takes it there
            var caterpie = PokemonDatabase.Get("Caterpie")!;
            var lead = new Pokemon(caterpie, 6);
            lead.CurrentExp = Pokemon.GetExpForLevel(7, caterpie.GrowthRate) - 1;
            game.Party.Clear();
            game.Party.Add(lead);
            game.Bag.AddItem(ItemDatabase.Get("Sport Ball")!, 20);
            game.Place(MapDatabase.Get(GameEngine.BugContestPark), 45, 52, Direction.Up);
            game.TrainersLookOnArrival = false;
            var contest = game.BugContest;
            Assert.True(contest.Start(game.Party, (int)DayOfWeek.Tuesday, nationalDex: false, new Random(1)));
            int balls = contest.Balls;
            Assert.Null(contest.Caught);

            game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Weedle", MinLevel = 12, MaxLevel = 12, Weight = 100 });
            for (int f = 0; f < 600 && game.State != GameState.Battle; f++) Run(engine);
            var battle = game.Battle!;
            Assert.Equal("Sport Ball", battle.OnlyBall);

            // Sport Balls thrown from the menu until one holds, the lines read on; then whatever follows the battle
            bool evolved = false;
            for (int f = 0; f < 60 * 240 && !(game.State == GameState.Overworld && battle.IsBattleOver && !engine.ScriptRunning); f++)
            {
                if (game.State == GameState.Evolution) evolved = true;
                if (game.State == GameState.Battle && !battle.IsBattleOver && battle.HUD.MenuState == BattleMenuState.Main && !battle.IsWaitingForConfirm)
                {
                    // The lead is kept on its feet, so the catch doesn't hang on how the maps' people moved the dice
                    lead.CurrentHP = lead.MaxHP;
                    lead.Status = StatusCondition.None;
                    battle.SelectMainMenuOption(1);
                }
                Run(engine, press: f % 8 == 0);
            }
            Assert.Equal(GameState.Overworld, game.State);
            Assert.NotNull(battle.Caught);
            Assert.True(evolved, "The catch's EXP was to take the lead into its evolution: the test checks nothing otherwise.");
            Assert.Equal("Metapod", lead.Species.Name);

            // The contest has its catch and has counted the balls thrown, as after a battle with no evolution
            Assert.Same(battle.Caught, contest.Caught);
            Assert.Equal(battle.SpecialBalls, contest.Balls);
            Assert.True(contest.Balls < balls, $"{contest.Balls} Sport Balls after a catch, {balls} before");
            Assert.DoesNotContain(battle.Caught, game.Party.Members);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            PlayerIdentity.InRegion(RegionDatabase.First);
        }
    }
}
