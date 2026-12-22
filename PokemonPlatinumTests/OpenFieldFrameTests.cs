using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// What the grid's field does each frame and each step, done in an open map too (found 2026-12-22, the sixteenth pass:
/// an open map's frame left all of it out, and what asks where the player stands was told the last room left): a scene
/// skipped by the hold goes on, the day turns, a Nuzlocke's catch is named, ground covered counts as steps, a Pokémon
/// come by is met where the player is, and a one-type run sends a picnic's Egg of another type to the PC. Whole games
/// with no window on the open test world, on seeded dice, so they run with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class OpenFieldFrameTests
{
    private const float Frame = 1f / 60f;

    private static readonly ScriptLibrary Scripts = ScriptLibrary.FromSources(
        ("lab_cave", """
            script Cavern
              addvar VAR_LAB_CAVE_RUNS 1
              end
            script Scene
              scene "Walk"
              text "Come along, then."
              walkto player cavern_east
              endscene
              end
            script Gift
              givepokemon "Starly" 5
              end
            """),
        ("common", """
            script HatchEgg
              text "Oh?"
              hatch
              end
            """));

    private static (GameEngine.Driver Game, OpenMap Map) Lab(GameEngine engine)
    {
        Headless.PastTheOpening(engine);
        var game = engine.Drive;
        game.UseScripts(Scripts);
        var map = OpenWorldPlacesTests.LabWithPlaces();
        game.AddOpenMap(map);
        game.AddRoom(OpenWorldPlacesTests.LabHouse());
        return (game, map);
    }

    private static void Run(GameEngine engine, int frames, ActionFrame? frame = null)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(frame ?? ActionFrame.None);
            engine.Update(Frame);
        }
        InputManager.Feed(null);
    }

    private static OpenPos On(OpenMap map, double x, double z) =>
        OpenPos.FromMetres(x, map.Ground.Footing(x, z, 20, -20, walkableOnly: true)!.Value.Y, z);

    [Fact]
    public void ASceneSkippedByTheHoldInAnOpenMapGoesOnToItsEnd()
    {
        Headless.Play(engine =>
        {
            var (game, map) = Lab(engine);
            engine.Settings.SkipScenes = SkipScenes.Any;
            game.PlaceOpen(map, "cavern_middle");
            Run(engine, 5);
            Assert.True(engine.StartScript("Scene", file: "lab_cave"));
            Run(engine, 10);
            game.SkipHeld = true;
            Run(engine, 80);
            game.SkipHeld = false;
            Run(engine, 60 * 10);
            Assert.False(engine.ScriptRunning, "The script never went on: the skip's dark had the field for good.");
            Assert.Equal(1, game.ScenesSkipped);
            var east = map.Marker("cavern_east")!.Pos;
            Assert.Equal((east.X, east.Z), (game.OpenPlayer!.Pos.X, game.OpenPlayer.Pos.Z));
            // And the field is the player's again
            var stood = game.OpenPlayer.Pos;
            Run(engine, 30, ActionFrame.Stick(-127, 0));
            Assert.NotEqual(stood, game.OpenPlayer.Pos);
        });
    }

    [Fact]
    public void ADayTurnsWhileThePlayerIsInAnOpenMap()
    {
        var day = GameClock.FixedDate;
        try
        {
            Headless.Play(engine =>
            {
                GameClock.FixedDate = new DateTime(2026, 12, 21);
                var (game, map) = Lab(engine);
                Run(engine, 5);
                game.PlaceOpen(map, "cavern_middle");
                Run(engine, 5);
                uint number = game.Encounters.DailyNumber;
                string felled = StoryState.DailyFlagPrefix + "TEST_DEN_FELLED";
                game.Story.Set(felled);
                GameClock.FixedDate = new DateTime(2026, 12, 22);
                Run(engine, 5);
                Assert.True(engine.InOpenField);
                Assert.NotEqual(number, game.Encounters.DailyNumber);
                Assert.False(game.Story.Has(felled));
            });
        }
        finally { GameClock.FixedDate = day; }
    }

    [Fact]
    public void WhatWaitsForTheFieldToComeBackIsSeenToInAnOpenMap()
    {
        Headless.Play(engine =>
        {
            var (game, map) = Lab(engine);
            game.PlaceOpen(map, "cavern_middle");
            Run(engine, 5);
            // A locked heart whose gauge has emptied opens
            var riolu = new Pokemon(PokemonDatabase.Get("Riolu")!, 20) { Lock = HeartLock.Locked("lock_test") with { Gauge = 0 } };
            game.Party.Add(riolu);
            Run(engine, 2);
            Assert.Null(riolu.Lock);
            Assert.Single(engine.HeartsOpened);
            for (int f = 0; f < 60 * 20 && game.State != GameState.Overworld; f++) Run(engine, 1, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);

            // The battle just fought is offered to the Vs. Recorder
            var party = new Party();
            party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 10));
            var fought = new BattleEngine(new BattleSetup
            {
                PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), Random = Scenario.Steady(), Rules = Ruleset.Modern,
                WildPokemon = new() { new Pokemon(PokemonDatabase.Get("Bidoof")!, 5) }
            });
            game.Flow.RecordOffered = fought.RecordFile(GameClock.Today);
            Assert.NotNull(game.Flow.RecordOffered);
            Run(engine, 2);
            Assert.Equal(GameState.Dialogue, game.State);
            Assert.True(game.Flow.RecordAsked);
            game.Flow.RecordOffered = null;
            game.Flow.RecordAsked = false;
            game.Flow.Dialogue.Close();
            game.State = GameState.Overworld;

            // A Nuzlocke's catch is named
            game.NameAfterBattle = game.Party.Members[0];
            Run(engine, 2);
            Assert.Equal(GameState.Nickname, game.State);
        });
    }

    [Fact]
    public void AGameContinuedInAnOpenMapMayBeSavedThere()
    {
        Headless.Play(engine =>
        {
            // (found 2026-12-22, the sixteenth pass: the arrival a continued game begins with was only ever ended by the
            // grid's frame, so nothing was autosaved out there and the close button offered no save until a door)
            var (game, map) = Lab(engine);
            Run(engine, 5);
            game.PlaceOpen(map, "cavern_middle");
            Run(engine, 5);
            Assert.True(game.Save());

            var later = new GameEngine(new GameSettings { Muted = true });
            later.InitializeHeadless();
            later.PeopleStayPut = true;
            later.Drive.AddOpenMap(map);
            later.ContinueGame(game.SaveSlot);
            for (int f = 0; f < 600 && later.Drive.State != GameState.Overworld; f++) Run(later, 1);
            Run(later, 5);
            Assert.True(later.InOpenField);
            later.Drive.RequestClose();
            Assert.Contains(PokemonPlatinumEngine.UI.CloseChoice.SaveAndQuit, later.Drive.ClosePrompt.Answers);
        });
    }

    [Fact]
    public void GroundCoveredInAnOpenMapCountsAsSteps()
    {
        Headless.Play(engine =>
        {
            var (game, map) = Lab(engine);
            var a = new Pokemon(PokemonDatabase.Get("Starly")!, 10, gender: Gender.Female);
            var b = new Pokemon(PokemonDatabase.Get("Starly")!, 10, gender: Gender.Male);
            var egg = Breeding.MakeEgg(a, b, 0x1234u, 1, new Random(3), Ruleset.Modern);
            egg.Friendship = 0;
            game.Party.Add(egg);
            int steps = game.Flow.Pastimes.Steps;
            game.PlaceOpen(map, On(map, 14, 22), OpenYaw.East);
            // Twenty-odd metres run east and west over the south meadow, over and over: an Egg with no cycles left hatches on
            // the step that ends its next cycle, 256 of them away at the most
            for (int lap = 0; lap < 60 && game.State == GameState.Overworld && !engine.ScriptRunning; lap++)
            {
                game.OpenWild?.Clear();
                for (int f = 0; f < 60 * 5 && game.State == GameState.Overworld && !engine.ScriptRunning; f++)
                {
                    if (f % 30 == 0) game.OpenWild?.Clear();
                    Run(engine, 1, ActionFrame.Stick((sbyte)(lap % 2 == 0 ? 127 : -127), 0));
                }
            }
            Assert.InRange(game.Flow.Pastimes.Steps - steps, 100, 600);
            for (int f = 0; f < 60 * 30 && egg.IsEgg; f++) Run(engine, 1, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            Assert.False(egg.IsEgg, "The Egg never hatched on the open map's ground.");
        });
    }

    [Fact]
    public void WhatIsComeByInAnOpenMapIsMetThereAndSpendsItsPlace()
    {
        Headless.Play(engine =>
        {
            var (game, map) = Lab(engine);
            game.Flow.Run = RunRules.NuzlockePreset with { GiftsCount = true };
            game.PlaceOpen(map, "cavern_middle");
            Run(engine, 5);
            var here = map.AreaAt(game.OpenPlayer!.Pos)!;
            Assert.True(engine.StartScript("Gift", file: "lab_cave"));
            for (int f = 0; f < 60 * 10 && engine.ScriptRunning; f++) Run(engine, 1, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            var starly = game.Party.Members.Single(p => p.Species.Name == "Starly");
            Assert.Equal(here.Name, starly.MetLocation);
            Assert.Contains(here.Key, game.Flow.RunState.AreasMet);
            Assert.DoesNotContain(game.Map.Name, game.Flow.RunState.AreasMet);
            // The save's card names the area too, not the last room left
            var save = game.BuildSave();
            Assert.Equal(here.Name, PokemonPlatinumEngine.UI.ModernUi.PlaceOf(save));
        });
    }

    [Fact]
    public void TheDelvesBoardAsksForSpeciesTheRandomisedRunCanRecruitAndEachSlotKeepsItsOwnTakes()
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            Headless.PastTheOpening(engine);
            game.Flow.Run = RunRules.Normal with { Random = new RandomizerOptions { Seed = 77 } };
            var random = Randomizer.For(game.Flow.Run)!;
            int asked = 0;
            for (uint day = 1; day < 60; day++)
            {
                game.Encounters.DailyNumber = day;
                var plain = PokemonPlatinumEngine.Models.Delve.DelveBoard.Of(day, 0);
                var board = engine.DelveBoardToday();
                for (int i = 0; i < plain.Count; i++)
                    if (plain[i].Species is { } species)
                    {
                        asked++;
                        Assert.Equal(random.Species(species), board[i].Species);
                    }
            }
            Assert.True(asked > 0);

            // The studio's best takes are the slot's own: another slot's game never overwrites them
            game.Flow.SaveSlot = 1;
            string first = engine.StudioTakePath("ghost");
            game.Flow.SaveSlot = 2;
            Assert.NotEqual(first, engine.StudioTakePath("ghost"));
        });
    }

    [Theory]
    [InlineData(PokemonType.Flying, false)]
    [InlineData(PokemonType.Water, true)]
    public void AOneTypeRunSendsAPicnicsEggOfAnotherTypeToThePc(PokemonType type, bool travels)
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            game.Flow.Run = RunRules.Normal with { Monotype = type };
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Gyarados")!, 30, gender: Gender.Female));
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Gyarados")!, 30, gender: Gender.Male));
            Assert.Equal(RegionDatabase.Paldea, engine.Here.Id);
            engine.OpenCamp();
            Assert.Equal(GameState.Camp, game.State);
            // An hour's picnic, packed up
            game.Camp.Advance(3600f);
            game.Camp.Cancel();
            Run(engine, 2);
            Assert.Equal(GameState.Overworld, game.State);
            var eggs = game.Party.Members.Concat(game.Boxes.All).Where(p => p.IsEgg).ToList();
            Assert.NotEmpty(eggs);
            Assert.All(eggs, e => Assert.Equal("Magikarp", e.Species.Name));
            Assert.Equal(travels, game.Party.Members.Any(p => p.IsEgg));
            // (those the team has no place for go to the PC in any run)
            if (!travels) Assert.All(eggs, e => Assert.Contains(e, game.Boxes.All));
        }, region: "Paldea");
    }
}
