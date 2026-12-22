using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// A battle the story lets the player lose (<c>canlose</c>: the rival's first, the scientist's, a guardian too strong) is a loss
/// and no whiteout: nobody wakes in a Pokémon Center (found 2026-12-22, the sixteenth pass: the statistics page and its medals
/// counted one). A whole game with no window, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class LossCountTests
{
    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void OnlyALossThatWhitesOutIsCountedAsOne(bool mayLose)
    {
        Dice.Seed(83);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.StartNewGame();
        try
        {
            var game = engine.Drive;
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            game.State = GameState.Overworld;
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Magikarp")!, 2));
            Until(() => !engine.ScriptRunning, 5);
            engine.StartScript(ScriptParser.Parse("test", $"script L\n  wildbattle \"Garchomp\" 80 nofleeing{(mayLose ? " canlose" : "")}\n  end\n").Single());
            Until(() => game.State == GameState.Battle, 20);
            Until(() => game.State != GameState.Battle && game.State != GameState.Transition, 60);
            Assert.Equal(1, game.Statistics.Get(Statistics.WildLost));
            Assert.Equal(mayLose ? 0 : 1, game.Statistics.Get(Statistics.Whiteouts));

            void Until(Func<bool> done, float seconds)
            {
                for (int f = 0; f < seconds * 60 && !done(); f++)
                {
                    InputManager.Feed(f % 6 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
                    engine.Update(1f / 60f);
                }
                Assert.True(done());
            }
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }
}
