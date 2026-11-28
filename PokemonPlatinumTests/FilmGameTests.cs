using System;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Ai;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;
using Xunit;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// The film desk in the whole game with no window (plan 43 · LF10): a recording cut into a film of cuts with a title,
/// a song and a caption at the desk, shown and kept there, then watched from the Vs. Recorder's FILMS tab, with the
/// story, the team, the money and the Pokédex as they were. The game shares the dice, the clocks, the input and the
/// save folder with the whole process, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class FilmGameTests
{
    private const float Frame = 1f / 60f;
    private static readonly DateTime Day = new(2026, 11, 28);

    [Fact]
    public void ARecordedBattleIsCutAtTheDeskAndWatchedFromTheVsRecordersFilmsTab()
    {
        string folder = Path.Combine(Path.GetTempPath(), "film-game-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(43);
            GameClock.FixedDate = Day;
            var engine = new GameEngine(new GameSettings { Muted = true });
            engine.InitializeHeadless();
            engine.PeopleStayPut = true;
            var game = engine.Drive;
            engine.NewGameRegion = "Sinnoh";
            engine.StartNewGame();
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 20));
            game.Bag.AddItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!, 1);
            game.State = GameState.Overworld;
            game.ReplaysFolder = Path.Combine(folder, "replays");
            game.FilmsFolder = Path.Combine(folder, "films");
            Record().WriteTo(game.ReplaysFolder);
            // The picker's first group is the Pokémon seen
            game.Pokedex.SeenSpecies.Add(PokemonDatabase.Get("Turtwig")!.DexNumber);

            // In Jubilife TV's lobby, beside Editor Sprocket, who opens the desk when asked
            game.Place(MapDatabase.Get("JubilifeTV1F"), 3, 17, Direction.Right);
            for (int f = 0; f < 30; f++) Run(engine, ActionFrame.None);
            Assert.Equal(GameState.Overworld, game.State);
            game.Interact();
            Until(engine, () => game.State == GameState.FilmDesk, "the desk, the editor's lines read", press: true);

            int revision = game.Story.Revision, money = game.Money, seen = game.Pokedex.SeenCount, hp = game.Party.Members[0].CurrentHP;
            int experience = game.Party.Members[0].CurrentExp;

            // The desk: the recording chosen, two turns cut, a caption on the first through the phrase picker
            var desk = game.FilmDesk;
            Press(engine, GameAction.Confirm);
            Assert.Equal(FilmDeskPhase.Cut, desk.Phase);
            Assert.True(desk.Offered.Count >= 2);
            Press(engine, GameAction.Down);
            Press(engine, GameAction.Down);
            Press(engine, GameAction.Confirm);
            Assert.Equal(1, desk.CutCount);
            Press(engine, GameAction.Right);
            Assert.Equal(GameState.Phrases, game.State);
            for (int i = 0; i < 12 && game.State == GameState.Phrases; i++) Press(engine, GameAction.Confirm);
            Assert.Equal(GameState.FilmDesk, game.State);
            Assert.NotNull(desk.CaptionOf(desk.Offered[0].Turn));
            // The story never hears of a caption
            Assert.Equal(revision, game.Story.Revision);

            desk.PointAt(desk.Offered.Count + 1);
            Press(engine, GameAction.Confirm);
            Assert.Equal(2, desk.CutCount);

            // PREVIEW shows the film and comes back to the desk
            desk.PointAt(desk.Offered.Count + 2);
            Press(engine, GameAction.Confirm);
            Until(engine, () => game.State == GameState.Battle, "the film");
            var shown = game.Battle!;
            Assert.NotNull(shown.Reel);
            Until(engine, () => game.State == GameState.FilmDesk, "the desk after the film", 60 * 600);
            Assert.True(shown.Reel!.Done && !shown.WatchBroke);
            Assert.Equal(2, shown.Reel.Shown.Count);
            Assert.Equal(2, desk.CutCount);

            // KEEP writes it, and the script would hear of one film
            desk.PointAt(desk.Offered.Count + 3);
            Press(engine, GameAction.Confirm);
            Assert.Equal(1, desk.Kept);
            var kept = Assert.Single(ReplayListScreen.ReadFilms(game.FilmsFolder));
            Assert.True(kept.Playable);
            Press(engine, GameAction.Cancel);
            Press(engine, GameAction.Cancel);
            // The script goes on with what was kept
            Until(engine, () => game.State == GameState.Dialogue, "the editor's word");
            Assert.Contains("shelf", game.Dialogue.CurrentLine);
            Until(engine, () => game.State == GameState.Overworld && !engine.ScriptRunning, "the editor's goodbye", press: true);

            // From the Vs. Recorder: the FILMS tab, the film watched to its end, and the list again
            game.UseFieldItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
            Assert.Equal(GameState.ReplayList, game.State);
            Assert.True(game.ReplayList.HasFilms);
            Press(engine, GameAction.Right);
            Assert.True(game.ReplayList.OnFilms);
            Press(engine, GameAction.Confirm);
            Until(engine, () => game.State == GameState.Battle, "the film from the list");
            var watched = game.Battle!;
            Until(engine, () => game.State == GameState.ReplayList, "the list again", 60 * 600);
            Assert.True(watched.Reel!.Done);
            Assert.Equal(kept.Film!.Battle.Result, watched.Result);

            Assert.Equal(revision, game.Story.Revision);
            Assert.Equal(money, game.Money);
            Assert.Equal(seen, game.Pokedex.SeenCount);
            Assert.Equal(hp, game.Party.Members[0].CurrentHP);
            Assert.Equal(experience, game.Party.Members[0].CurrentExp);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            GameClock.FixedDate = null;
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    // A battle of its own under the rules the game is played by, and its recording
    private static BattleRecordFile Record()
    {
        var mine = new Party();
        mine.Add(Mon("Monferno", 20, "Ember", "Mach Punch", "Taunt"));
        var trainer = new Trainer { Id = "film_game_test", Name = "Tristan", TrainerClass = "Youngster", PrizeMoney = 64, Ai = AiFlags.Basic };
        trainer.Party.Add(Mon("Shinx", 14, "Tackle", "Leer"));
        trainer.Party.Add(Mon("Budew", 15, "Absorb", "Stun Spore"));
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = mine, Inventory = new Inventory(), Pokedex = new Pokedex(), Trainers = { trainer },
            Random = new BattleRandom(20261128), Rules = Ruleset.Current, PlayerName = "Lucas"
        });
        Settle(battle);
        for (int turn = 0; turn < 60 && !battle.IsBattleOver; turn++)
        {
            battle.SelectMove(0);
            Settle(battle);
        }
        Assert.True(battle.IsBattleOver);
        return battle.RecordFile(Day)!;
    }

    private static void Run(GameEngine engine, ActionFrame frame)
    {
        InputManager.Feed(frame);
        engine.Update(Frame);
    }

    // A press, and a frame with nothing held after it
    private static void Press(GameEngine engine, GameAction action)
    {
        Run(engine, ActionFrame.Press(action));
        Run(engine, ActionFrame.None);
    }

    private static void Until(GameEngine engine, Func<bool> done, string what, int most = 60 * 120, bool press = false)
    {
        for (int f = 0; f < most; f++)
        {
            if (done()) return;
            Run(engine, press && f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
        }
        Assert.Fail($"Waited {most / 60} seconds of game time for {what}; the game is in {engine.Drive.State}.");
    }
}
