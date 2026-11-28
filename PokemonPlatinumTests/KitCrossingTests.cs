using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// The body between kits (plan 30, the user's note to decision 4; style guide, "The body between kits"): the scene is a
/// function of time and one button, ends by itself, ends on the new body, and a game with no screen never waits on it.
/// </summary>
[Collection("Shared clocks and dice")]
public class KitCrossingTests
{
    [Fact]
    public void TheSceneEndsByItselfOnTheNewBody()
    {
        var screen = new KitCrossingScreen();
        screen.Begin("PLAYER", "PLAYER~Teen", grows: true, "Into Kalos");
        Assert.True(screen.IsActive);
        Assert.False(screen.Look().ShowsNew);
        bool sawNew = false, sawOldInChange = false;
        for (int f = 0; f < 60 * 10 && screen.IsActive; f++)
        {
            screen.Advance(1f / 60f);
            var look = screen.Look();
            if (screen.Phase == KitCrossingPhase.Change) { sawNew |= look.ShowsNew; sawOldInChange |= !look.ShowsNew; }
            if (screen.Phase >= KitCrossingPhase.Reveal) Assert.True(look.ShowsNew);
        }
        Assert.False(screen.IsActive);
        Assert.True(sawNew && sawOldInChange, "the change never took turns");
        Assert.InRange(screen.Time, KitCrossingScreen.TotalTime - 0.05f, KitCrossingScreen.TotalTime + 0.05f);
    }

    [Fact]
    public void TheChangesTurnsShortenAndEndOnTheNew()
    {
        for (int i = 1; i < KitCrossingScreen.Turns.Length; i++) Assert.True(KitCrossingScreen.Turns[i] < KitCrossingScreen.Turns[i - 1]);
        Assert.True(KitCrossingScreen.Turns.Sum() < KitCrossingScreen.ChangeTime);
        Assert.False(KitCrossingScreen.NewAt(0f));
        Assert.True(KitCrossingScreen.NewAt(KitCrossingScreen.ChangeTime - 0.01f));
    }

    [Fact]
    public void TheButtonGoesToTheRevealThenEnds()
    {
        var screen = new KitCrossingScreen();
        screen.Begin("DAWN~Teen", "DAWN", grows: false, "Into Unova");
        screen.Advance(0.3f);
        screen.Press();
        Assert.Equal(KitCrossingPhase.Reveal, screen.Phase);
        Assert.True(screen.Look().ShowsNew);
        screen.Press();
        Assert.False(screen.IsActive);
    }

    [Fact]
    public void OnlyACrossingBetweenKitsWithAScreenShowsIt()
    {
        Assert.True(KitCrossing.Shows(CharacterKit.Chibi, CharacterKit.Grown, headless: false, hurried: false));
        Assert.True(KitCrossing.Shows(CharacterKit.Grown, CharacterKit.Chibi, headless: false, hurried: false));
        Assert.False(KitCrossing.Shows(CharacterKit.Chibi, CharacterKit.Chibi, headless: false, hurried: false));
        Assert.False(KitCrossing.Shows(CharacterKit.Grown, CharacterKit.Grown, headless: false, hurried: false));
        Assert.False(KitCrossing.Shows(CharacterKit.Chibi, CharacterKit.Grown, headless: true, hurried: false));
        Assert.False(KitCrossing.Shows(CharacterKit.Chibi, CharacterKit.Grown, headless: false, hurried: true));
    }

    [Fact]
    public void AHeadlessCrossingBetweenKitsArrivesWithNoScene()
    {
        string folder = Path.Combine(Path.GetTempPath(), "kitcrossing-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(12);
            var engine = new GameEngine(new GameSettings { Muted = true });
            engine.InitializeHeadless();
            engine.PeopleStayPut = true;
            engine.NewGameRegion = RegionDatabase.Kalos;
            engine.StartNewGame();
            var game = engine.Drive;
            game.State = GameState.Overworld;
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            Assert.Equal(CharacterKit.Grown, engine.KitHere);
            game.TravelTo(RegionDatabase.Unova);
            bool sawScene = false;
            for (int f = 0; f < 600 && game.State != GameState.Overworld; f++)
            {
                sawScene |= game.State == GameState.KitCrossing;
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
            }
            Assert.False(sawScene);
            Assert.Equal(GameState.Overworld, game.State);
            Assert.Equal(RegionDatabase.Unova, engine.Here.Id);
            Assert.Equal(CharacterKit.Chibi, engine.KitHere);
            Assert.False(game.KitCrossing.IsActive);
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
}
