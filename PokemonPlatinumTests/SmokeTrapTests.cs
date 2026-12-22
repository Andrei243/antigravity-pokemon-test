using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.Underground;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// The hand that wipes a smoke trap away keeps every press (found 2026-12-22, the fifteenth pass): the trap runs thirty
/// frames a second under a picture of sixty, and a press on a frame the trap sat out was dropped, half of them. A whole
/// game with no window, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class SmokeTrapTests
{
    [Fact]
    public void APressMovesTheHandWhicheverFrameItFallsOn()
    {
        const float frame = 1f / 60f;
        Dice.Seed(5);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.StartNewGame();
        try
        {
            var game = engine.Drive;
            InTheField(game);
            // (the first frame of a game is the arrival's, which no trap has)
            for (int f = 0; f < 5; f++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(frame);
            }
            var moved = new List<int>();
            // Pressed on the first frame after the trap springs, and on each of the three after it
            for (int late = 0; late < 4; late++)
            {
                game.SpringTrap(UndergroundDatabase.TrapId("TRAP_SMOKE"));
                Assert.Equal(TrapFamily.Smoke, game.Trap!.Family);
                int from = game.Trap.HandX;
                for (int f = 0; f < 8; f++)
                {
                    InputManager.Feed(f == late ? ActionFrame.Press(GameAction.Left) : ActionFrame.None);
                    engine.Update(frame);
                }
                moved.Add(from - game.Trap!.HandX);
            }
            Assert.Equal(new[] { 2, 2, 2, 2 }, moved);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    // In the field with nothing under way, so the trap has the frames
    private static void InTheField(GameEngine.Driver game)
    {
        PokemonPlatinumEngine.Story.StoryMigration.PastTheOpening(game.Story, PokemonPlatinumEngine.Story.ScriptLibrary.Default);
        game.State = GameState.Overworld;
    }
}
