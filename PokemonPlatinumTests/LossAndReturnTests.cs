using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.Frontier;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// The seventeenth pass over the game itself (found 2026-12-22): a loss wakes at the last Pokémon Center of any region,
/// with a way out in reach; Fly, Teleport and a Pokémon Center's door work in the open regions; a save that couldn't be
/// written is told and never quit after; a place's own script isn't lost under one its first step began; and the Battle
/// Salon holds the team as it was entered. Whole games with no window, on seeded dice, so they run with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class LossAndReturnTests
{
    private const float Frame = 1f / 60f;

    private static void Run(GameEngine engine, int frames, ActionFrame? frame = null)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(frame ?? ActionFrame.None);
            engine.Update(Frame);
        }
        InputManager.Feed(null);
    }

    // Read on, a press every eight frames, until something holds
    private static bool ReadOn(GameEngine engine, Func<bool> done, int most = 60 * 40)
    {
        for (int f = 0; f < most; f++)
        {
            if (done()) return true;
            Run(engine, 1, f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
        }
        return done();
    }

    // ------------------------------------------------------------------ after a loss

    // Whether one of a room's ways out can be walked to from a tile
    private static bool CanLeave(Map map, int x, int y)
    {
        var seen = new HashSet<(int, int)> { (x, y) };
        var next = new Queue<(int X, int Y)>();
        next.Enqueue((x, y));
        while (next.Count > 0)
        {
            var (cx, cy) = next.Dequeue();
            foreach (var (dx, dy) in new[] { (0, 1), (0, -1), (1, 0), (-1, 0) })
            {
                int nx = cx + dx, ny = cy + dy;
                if (!map.InBounds(nx, ny)) continue;
                if (map.GetWarpAt(nx, ny) != null) return true;
                if (map.IsSolid(nx, ny) || !seen.Add((nx, ny))) continue;
                next.Enqueue((nx, ny));
            }
        }
        return false;
    }

    [Fact]
    public void ALossInAnyRegionWakesInItsLastPokemonCenterWithTheWayOutInReach()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var wrong = new List<string>();
            int places = 0, regions = 0;
            foreach (var region in RegionDatabase.All)
            {
                var spawns = SpawnLocations.In(region.Id)
                    .Where(s => s.Room.Length > 0 && MapDatabase.MapNames.Contains(s.Room) && !(region.Id == RegionDatabase.Sinnoh && s.Id == SpawnLocations.PalParkLobby)).ToList();
                if (spawns.Count > 0) regions++;
                foreach (var spawn in spawns)
                {
                    places++;
                    game.State = GameState.Overworld;
                    game.Map = MapDatabase.Get(spawn.Room);
                    game.Story.SetVar(SpawnLocations.VariableOf(region.Id), spawn.Id);
                    engine.WhiteOut();
                    var (x, y) = (game.Player.GridX, game.Player.GridY);
                    string at = $"{region.Id} {spawn.Area}: {game.Map.Name} {x},{y}";
                    if (game.Map.Name != spawn.Room) wrong.Add($"{at}, not {spawn.Room}");
                    else if (game.Map.IsSolid(x, y)) wrong.Add($"{at} is blocked");
                    else if (game.Map.GetNpcAt(x, y) is { } someone) wrong.Add($"{at} is {someone.Name}'s");
                    else if (!CanLeave(game.Map, x, y)) wrong.Add($"{at} has no way out");
                }
            }
            Assert.True(wrong.Count == 0, $"{wrong.Count} of {places}: {string.Join("; ", wrong.Take(40))}");
            Assert.True(regions >= 10 && places > 100, $"{regions} regions, {places} places");
            // At home in Sinnoh it is the original's own tile, the cushion beside Mom's
            game.Map = MapDatabase.Get("PlayerHouse");
            game.Story.SetVar(SpawnLocations.Variable, 0);
            engine.WhiteOut();
            Assert.Equal(("PlayerHouse", 8, 8), (game.Map.Name, game.Player.GridX, game.Player.GridY));
        });
    }

    [Theory]
    [InlineData("Lumiose", "LumioseZA_PokemonCenter")]
    [InlineData("Kanto", "ViridianCity_PokemonCenter_1F")]
    public void TheTeamIsSeenToWhereItWakes(string regionId, string room)
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var spawn = SpawnLocations.In(regionId).Single(s => s.Room == room);
            game.Map = MapDatabase.Get(room);
            game.Story.SetVar(SpawnLocations.VariableOf(regionId), spawn.Id);
            game.Party.Members[0].CurrentHP = 0;
            engine.WhiteOut();
            Assert.Equal(room, game.Map.Name);
            Assert.True(ReadOn(engine, () => !engine.ScriptRunning && game.State == GameState.Overworld), "The waking never ended.");
            Assert.Equal(game.Party.Members[0].MaxHP, game.Party.Members[0].CurrentHP);
        });
    }

    // ------------------------------------------------------------------ the open regions

    private static OpenMap Carpathia(GameEngine engine)
    {
        var game = engine.Drive;
        Headless.PastTheOpening(engine);
        foreach (var name in RegionDatabase.Get(RegionDatabase.Carpathia)!.BadgeNames) game.Story.GiveBadge(RegionDatabase.Carpathia, name);
        var flier = new Pokemon(PokemonDatabase.Get("Staraptor")!, 50);
        flier.Moves.Clear();
        flier.Moves.Add(new Move(MoveDatabase.Get("Fly")));
        flier.Moves.Add(new Move(MoveDatabase.Get("Teleport")));
        game.Party.Add(flier);
        // The last room left is the region's own, as it is in any game there
        var home = MapDatabase.Get("VatraNucului_PlayersHouse_1F");
        var at = SaveData.ArrivalIn(home, MapDatabase.TryGet)!;
        game.Place(home, at.X, at.Y, at.Facing);
        return engine.OpenMapNamed("Carpathia")!;
    }

    [Fact]
    public void GoingIntoAPokemonCenterOfAnOpenRegionMakesItThePlaceToComeBackTo()
    {
        Headless.Play(engine =>
        {
            var map = Carpathia(engine);
            var game = engine.Drive;
            var door = map.Doors.Single(d => d.Room == "Ochisoara_PokemonCenter");
            var step = map.Marker(door.Out)!;
            game.PlaceOpen(map, step.Name);
            Run(engine, 5);
            // From the doorstep straight at the door
            var (sin, cos) = Math.SinCos(Math.Atan2(door.Shape.Middle.X - step.Pos.X, door.Shape.Middle.Z - step.Pos.Z));
            for (int f = 0; f < 60 * 8 && engine.InOpenField; f++) Run(engine, 1, ActionFrame.Stick((sbyte)Math.Round(sin * 127), (sbyte)Math.Round(cos * 127)));
            Run(engine, 120);
            Assert.Equal("Ochisoara_PokemonCenter", game.Map.Name);
            int id = SpawnLocations.In(RegionDatabase.Carpathia).Single(s => s.Room == "Ochisoara_PokemonCenter").Id;
            Assert.Equal(id, game.Story.Var(SpawnLocations.VariableOf(RegionDatabase.Carpathia)));
        }, region: RegionDatabase.Carpathia);
    }

    [Fact]
    public void FlyAndTeleportAreUsedOutInAnOpenRegionAndNotUnderItsRock()
    {
        Headless.Play(engine =>
        {
            var map = Carpathia(engine);
            var game = engine.Drive;
            var town = SpawnLocations.In(RegionDatabase.Carpathia).Single(s => s.Area == "ochisoara");
            game.Story.Set(town.ArrivalFlag);
            game.Story.SetVar(SpawnLocations.VariableOf(RegionDatabase.Carpathia), town.Id);
            bool Roofed(OpenMarker m) => OpenUnderRock.Overhead(map.Ground, OpenVec.Of(OpenCrossings.CentreOf(m.Pos)));
            var towns = SpawnLocations.In(RegionDatabase.Carpathia).Select(s => s.Area).ToHashSet();
            var road = map.Markers.First(m => map.AreaAt(m.Pos) is { } a && !towns.Contains(a.Key) && !Roofed(m));

            game.PlaceOpen(map, road.Name);
            Run(engine, 5);
            game.UseFieldMove(FieldMove.Fly, 1);
            Assert.True(game.State == GameState.FlyMap, $"Fly at {road.Name}: {game.State}, {game.PartyScreen.Message}");
            game.TownMapScreen.Cancel();
            Run(engine, 30);

            game.State = GameState.Overworld;
            game.PartyScreen.Message = null;
            game.UseFieldMove(FieldMove.Teleport, 1);
            Assert.True(engine.ScriptRunning, $"Teleport at {road.Name}: {game.PartyScreen.Message}");
            Assert.True(ReadOn(engine, () => !engine.ScriptRunning && game.State == GameState.Overworld && map.AreaAt(game.OpenPlayer!.Pos)?.Key == "ochisoara"),
                $"Teleport ends in {map.AreaAt(game.OpenPlayer!.Pos)?.Key}, open {engine.InOpenField}, {game.Map.Name}");
            Assert.True(engine.InOpenField);

            // Under rock neither is
            if (map.Markers.FirstOrDefault(Roofed) is { } cave)
            {
                game.PlaceOpen(map, cave.Name);
                Run(engine, 5);
                game.UseFieldMove(FieldMove.Fly, 1);
                Assert.NotEqual(GameState.FlyMap, game.State);
                Assert.NotNull(game.PartyScreen.Message);
            }
        }, region: RegionDatabase.Carpathia);
    }

    [Fact]
    public void ACrossingOutOfAnOpenRegionLeavesItsFieldBehind()
    {
        Headless.Play(engine =>
        {
            var map = Carpathia(engine);
            var game = engine.Drive;
            game.PlaceOpen(map, map.Markers.First().Name);
            Run(engine, 5);
            Assert.True(engine.InOpenField);
            game.TravelTo(RegionDatabase.Sinnoh);
            Run(engine, 240);
            Assert.Equal(RegionDatabase.Sinnoh, RegionDatabase.RegionOfMap(game.Map.Name)!.Id);
            Assert.False(engine.InOpenField, "The player stands in Sinnoh and the picture, the keys and the rules are Carpathia's.");
        }, region: RegionDatabase.Carpathia);
    }

    [Fact]
    public void SomeoneAScriptHidInAnOpenMapIsGoneAtOnceAndBackWhenItIsComeToAgain()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var map = OpenWorldPeopleTests.LabWithPeople();
            game.AddOpenMap(map);
            string marker = map.Markers.First().Name;
            game.PlaceOpen(map, marker);
            Run(engine, 5);
            var person = map.People.First(p => p.Present && p.HiddenBy == null && p.ShownBy == null);
            game.UseScripts(ScriptLibrary.FromSources((person.Place, $"script Away\n  hide {person.Key}\n  wait 0.2\n  setvar VAR_TEST_AWAY 1\n  end\n")));
            Assert.True(engine.StartScript("Away", file: person.Place));
            Run(engine, 30);
            Assert.Equal(1, game.Story.Var("VAR_TEST_AWAY"));
            Assert.False(person.Present, $"{person.Key} still stands there after the script has said they left.");
            Run(engine, 60);
            Assert.False(person.Present);
            // Come to again, with no flag of theirs set: there they are
            game.PlaceOpen(map, marker);
            Run(engine, 5);
            Assert.True(person.Present, $"{person.Key} stays away until the game is started again.");
        });
    }

    // ------------------------------------------------------------------ a save that can't be written

    [Fact]
    public void ASaveThatCantBeWrittenIsToldAndTheGameIsNotLeft()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            Run(engine, 5);
            // A folder where the save's own temporary file goes: nothing can be written there
            Directory.CreateDirectory(game.SaveFile + ".tmp");
            Assert.False(game.Save());

            game.ChooseFromStartMenu(StartMenuChoice.SaveAndQuit);
            Assert.False(engine.QuitRequested, "SAVE AND QUIT left with nothing saved.");
            Assert.Equal(Text.Of("engine.notSaved"), game.Toast.Message);

            game.ChooseFromStartMenu(StartMenuChoice.Save);
            Assert.Equal(GameState.SaveMenu, game.State);
            Run(engine, 30);
            Run(engine, 1, ActionFrame.Press(GameAction.Confirm));
            Run(engine, 2);
            Assert.False(game.SaveScreen.Saved, "The panel said the game was saved.");
            Run(engine, 60);
            Assert.Equal(GameState.Overworld, game.State);

            // A facility's own save says so to its script
            game.UseScripts(ScriptLibrary.FromSources(("common", """
                script Keep
                  frontier save
                  setvar VAR_TEST_SAVED RESULT
                  addvar VAR_TEST_SAVED 10
                  end
                """)));
            Assert.True(engine.StartScript("Keep"));
            Run(engine, 30);
            Assert.Equal(10, game.Story.Var("VAR_TEST_SAVED"));
        });
    }

    // ------------------------------------------------------------------ a place's own script

    [Fact]
    public void APlacesOwnScriptRunsThoughTheStepIntoItEndedARepel()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            var game = engine.Drive;
            var sinnoh = MapDatabase.Get("Sinnoh");
            // The step from Twinleaf Town onto Route 201
            var (x, y) = Enumerable.Range(96, 40).SelectMany(cx => Enumerable.Range(850, 40).Select(cy => (X: cx, Y: cy)))
                .First(t => sinnoh.AreaAt(t.X, t.Y)?.Key == "twinleaf_town" && sinnoh.AreaAt(t.X, t.Y - 1)?.Key == "route_201"
                    && sinnoh.IsWalkable(t.X, t.Y) && sinnoh.IsWalkable(t.X, t.Y - 1));
            game.UseScripts(ScriptLibrary.FromSources(
                ("route_201", """
                    script OnEnter
                      addvar VAR_TEST_ENTERED 1
                      end
                    """),
                ("common", """
                    script RepelWoreOff
                      addvar VAR_TEST_REPEL 1
                      text "The Repel's effect wore off..."
                      end
                    """)));
            game.Place(sinnoh, x, y, Direction.Up);
            game.EnterArea();
            game.Flow.EncounterAids.RepelSteps = 1;
            game.Player.Encounters.Reset();
            for (int f = 0; f < 60 && game.Player.GridY == y; f++) Run(engine, 1, new ActionFrame(1u << (int)GameAction.Up, 0));
            Assert.True(ReadOn(engine, () => !engine.ScriptRunning && game.State == GameState.Overworld && game.Story.Var("VAR_TEST_REPEL") == 1, 60 * 6));
            Run(engine, 10);
            Assert.Equal((1, 1), (game.Story.Var("VAR_TEST_REPEL"), game.Story.Var("VAR_TEST_ENTERED")));
        });
    }

    // ------------------------------------------------------------------ the Battle Salon

    [Fact]
    public void TheBattleSalonLeavesTheTeamAsItWasEntered()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine, level: 50);
            var game = engine.Drive;
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Luxray")!, 50));
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Mewtwo")!, 50));
            game.Story.Set(StoryState.PokedexFlag);
            engine.Settings.BoxesAnywhere = RulesDefault.On;
            engine.Settings.PartyTools = RulesDefault.On;
            // No script of the room's own: the attendant's welcome is FrontierTests'
            game.UseScripts(ScriptLibrary.FromSources(("common", "script Nothing\n  end\n")));
            game.Place(MapDatabase.Get("BattleTowerBattleSalon"), 8, 5, Direction.Down);
            game.State = GameState.Overworld;

            List<StartMenuChoice> Offered()
            {
                Run(engine, 2);
                Run(engine, 1, ActionFrame.Press(GameAction.Menu));
                var menu = game.StartMenu;
                Assert.True(menu.IsActive, "The start menu didn't open.");
                var offered = new List<StartMenuChoice>();
                for (int i = 0; i < menu.EntryCount; i++)
                {
                    menu.SelectedIndex = i;
                    var choice = menu.Confirm();
                    if (choice != StartMenuChoice.None) offered.Add(choice);
                    if (menu.AskingToQuit) menu.Cancel();
                    if (!menu.IsActive) menu.Open();
                }
                menu.Hide();
                return offered;
            }

            // With no challenge the room is a room like any other
            var before = Offered();
            Assert.Contains(StartMenuChoice.Bag, before);
            Assert.Contains(StartMenuChoice.Save, before);
            Assert.Contains(StartMenuChoice.Boxes, before);

            game.Flow.Tower = BattleTowerChallenge.Begin(game.Frontier, TowerMode.Multi);
            game.Flow.Tower.Enter(game.Party, new[] { 0, 1 });
            var during = Offered();
            Assert.Equal(new[] { StartMenuChoice.Pokemon, StartMenuChoice.Trainer, StartMenuChoice.Options }, during.Where(c => c is not (StartMenuChoice.Requests or StartMenuChoice.Phone)));

            // A Pokémon's menu is its summary and the way out of it
            game.ChooseFromStartMenu(StartMenuChoice.Pokemon);
            Run(engine, 1);
            game.PartyScreen.Confirm(game.Party);
            Assert.Equal(new[] { PartyActionKind.Summary, PartyActionKind.Cancel }, game.PartyScreen.Actions!.Select(a => a.Kind));
            game.PartyScreen.Cancel();
            Run(engine, 1, ActionFrame.Press(GameAction.Run));
            Assert.Null(game.PartyScreen.SwapSourceIndex);
            game.PartyScreen.Close();
            game.State = GameState.Overworld;
            Run(engine, 2);

            // And nothing is saved there, by the menu's way out or the window's
            game.ChooseFromStartMenu(StartMenuChoice.SaveAndQuit);
            Assert.False(engine.QuitRequested);
            Assert.False(File.Exists(game.SaveFile));
            game.RequestClose();
            Assert.DoesNotContain(CloseChoice.SaveAndQuit, game.ClosePrompt.Answers);
        });
    }

    // ------------------------------------------------------------------ a run without the later mechanics

    [Fact]
    public void ARunWithoutTheLaterMechanicsIsWithoutThemAtTheFrontierToo()
    {
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine, level: 50);
            var game = engine.Drive;
            game.Flow.Run = RunRules.Normal with { NoLaterMechanics = true };
            var foe = new Trainer { Id = "test_frontier", Name = "Vera", TrainerClass = "Ace Trainer" };
            foe.Party.Add(new Pokemon(PokemonDatabase.Get("Staravia")!, 50));
            engine.StartFrontierBattle(game.Party, new[] { foe }, null, doubles: false);
            for (int f = 0; f < 60 * 20 && game.State != GameState.Battle; f++) Run(engine, 1);
            Assert.True(game.Battle!.Core.LaterMechanicsBarred, "A Frontier battle let both sides use what the run is without.");
        });
    }
}
