using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Trainer Card's portrait in a grown region (plan 30): the plate takes the player's grown bust, rendered offscreen
/// with a window alone and never waited for, in place of a field sprite; so does a chibi region's, whose field alone is chibi.
/// With no window the card opens and draws nothing of the GPU (the key fuzzer once crashed on the card's portrait).
/// </summary>
[Collection("Shared clocks and dice")]
public class GrownCardPortraitTests
{
    private static void Play(string region, Action<GameEngine> play)
    {
        string folder = Path.Combine(Path.GetTempPath(), "grownportrait-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(12);
            var engine = new GameEngine(new GameSettings { Muted = true });
            engine.InitializeHeadless();
            engine.PeopleStayPut = true;
            engine.NewGameRegion = region;
            engine.StartNewGame();
            StoryMigration.PastTheOpening(engine.Drive.Story, ScriptLibrary.Default);
            engine.Drive.State = GameState.Overworld;
            play(engine);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            PlayerIdentity.InRegion(RegionDatabase.First);
            PlayerIdentity.SetRival(null);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void EveryRegionsCardAsksForAGrownBust()
    {
        Play(RegionDatabase.Kalos, engine =>
        {
            var card = engine.Drive.CardNow;
            Assert.True(card.Grown);
            // No window: no bust is made, and the plate stands empty
            Assert.Null(card.Bust);
        });
        Play(RegionDatabase.First.Id, engine =>
        {
            var card = engine.Drive.CardNow;
            // Off the field everyone is drawn full grown, a chibi region's too (GameEngine.StageKit)
            Assert.True(card.Grown);
            Assert.Null(card.Bust);
        });
    }

    [Fact]
    public void TheCardOpensWithNoWindowInAGrownRegion()
    {
        Play(RegionDatabase.Kalos, engine =>
        {
            var game = engine.Drive;
            game.ChooseFromStartMenu(PokemonPlatinumEngine.UI.StartMenuChoice.Trainer);
            Assert.Equal(GameState.TrainerCard, game.State);
            for (int f = 0; f < 30; f++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
            }
            InputManager.Feed(ActionFrame.Press(GameAction.Cancel));
            engine.Update(1f / 60f);
            Assert.Equal(GameState.Overworld, game.State);
        });
    }
}
