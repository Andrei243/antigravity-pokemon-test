using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 43 · LF7 in the whole game with no window: the bedroom in Twinleaf Town keeps what was set down in it after a
/// save and a continue, laid in the way where it blocks, and the way into the home is drawn at the spot of Sinnoh its
/// door stands at and nowhere else. Shares the dice, the save folder and the databases, so it runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class HomeGameTests
{
    private const float Frame = 1f / 60f;

    private static GameEngine Headless()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        return engine;
    }

    private static void Until(GameEngine engine, Func<bool> done, string what, int most = 60 * 120)
    {
        for (int f = 0; f < most; f++)
        {
            if (done()) return;
            InputManager.Feed(ActionFrame.None);
            engine.Update(Frame);
        }
        Assert.Fail($"Waited {most / 60} seconds of game time for {what}; the game is in {engine.Drive.State}.");
    }

    // The confirm button pressed as frames until something is so: questions answered yes, lines read, FIGHT chosen
    private static void Pressing(GameEngine engine, Func<bool> done, string what)
    {
        for (int f = 0; f < 60 * 600; f++)
        {
            if (done()) return;
            InputManager.Feed(f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(Frame);
        }
        Assert.Fail($"Waited ten minutes of game time for {what}; the game is in {engine.Drive.State}.");
    }

    [Fact]
    public void ANeighbourIsVisitedAndBeatenAndTheHomeRisesToItsSecondRank()
    {
        string folder = Path.Combine(Path.GetTempPath(), "neighbour-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(43);
            var engine = Headless();
            var game = engine.Drive;
            engine.NewGameRegion = "Sinnoh";
            engine.StartNewGame();
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            var lead = new Pokemon(PokemonDatabase.Get("Garchomp")!, 100);
            lead.Moves.Clear();
            lead.Moves.Add(new Move(MoveDatabase.Get("Dragon Claw")!));
            game.Party.Add(lead);
            game.State = GameState.Overworld;
            var sinnohRegion = RegionDatabase.Get(RegionDatabase.Sinnoh)!;
            var sinnoh = MapDatabase.Get("Sinnoh");

            // With no home there is nobody
            Assert.Empty(game.NeighboursIn(sinnohRegion));

            var own = sinnoh.SecretBaseSpots.OrderBy(s => s.Key.X).ThenBy(s => s.Key.Y).First();
            game.SecretBaseSet(new SecretBaseSave { Id = own.Value, Map = "Sinnoh", X = own.Key.X, Y = own.Key.Y, OutX = own.Key.X, OutY = own.Key.Y + 1 });
            var today = game.NeighboursIn(sinnohRegion);
            Assert.Equal(Neighbours.Most, today.Count);
            Assert.DoesNotContain(today, n => (n.Spot.X, n.Spot.Y) == (own.Key.X, own.Key.Y));
            // Two flags had already, so the one won here makes the second rank
            game.HomeFlags.Load(new HomeFlagsSave { Flags = 2 });

            // Their spot faced: visited
            var neighbour = today.First(n => n.Spot.Map == "Sinnoh");
            var (before, facing) = Before(sinnoh, neighbour.Spot.X, neighbour.Spot.Y);
            game.Place(sinnoh, before.X, before.Y, facing);
            game.TrainersLookOnArrival = false;
            game.Interact();
            Pressing(engine, () => game.Map.Name == neighbour.Room.Map && game.State == GameState.Overworld, "the neighbour's home");
            var person = Assert.Single(game.Map.NPCs, n => n.Script == FieldScripts.Neighbour);
            Assert.Equal(neighbour.Person.Name, person.Name);
            Assert.Contains(game.Map.Props, p => p.Type == PropType.HomeFlag && p.Model == "neighbour");
            Assert.Contains(game.Map.Props, p => p.Type == PropType.Decoration);
            Assert.Equal(RegionDatabase.Sinnoh, engine.Here.Id);

            // Saved and continued inside: the same neighbour, in the same room, the door back to their spot
            Assert.True(game.Save());
            var again = Headless();
            again.ContinueGame(game.SaveSlot);
            Until(again, () => again.Drive.State == GameState.Overworld, "the continued game");
            Assert.Equal(neighbour.Room.Map, again.Drive.Map.Name);
            Assert.Equal(neighbour.Person.Name, Assert.Single(again.Drive.Map.NPCs, n => n.Script == FieldScripts.Neighbour).Name);
            Assert.Equal(2, again.Drive.HomeFlags.Flags);
            Assert.Equal("Sinnoh", again.Drive.Map.Warps.First().TargetMap);

            // Spoken to, battled and beaten: their flag taken, gone from over their PC
            engine = again;
            game = engine.Drive;
            person = Assert.Single(game.Map.NPCs, n => n.Script == FieldScripts.Neighbour);
            var (stand, toThem) = Before(game.Map, person.GridX, person.GridY);
            game.Place(game.Map, stand.X, stand.Y, toThem);
            game.Interact();
            Pressing(engine, () => game.HomeFlags.Flags == 3 && game.State == GameState.Overworld && game.ScriptNow == null, "the neighbour beaten");
            Assert.Equal((2, 20), (game.HomeFlags.Rank, game.HomeFlags.Pieces));
            Assert.DoesNotContain(game.Map.Props, p => p.Type == PropType.HomeFlag);

            // Their PC is theirs: no decorating there
            Assert.Equal(0, engine.SecretBaseAct("pc"));

            // Home: the second rank's flag over the PC, and the home holds twenty
            var home = MapDatabase.Get(game.SecretBase!.Layout!.Map);
            Assert.Equal(1, engine.SecretBaseAct("enter"));
            Pressing(engine, () => game.Map.Name == home.Name && game.State == GameState.Overworld, "the player's home");
            Assert.Contains(game.Map.Props, p => p.Type == PropType.HomeFlag && p.Model == "rank2");
            Assert.DoesNotContain(game.Map.NPCs, n => n.Script == FieldScripts.Neighbour);
            Assert.Equal(1, engine.SecretBaseAct("pc"));
            Assert.Equal(20, game.Decoration.Session.Room.Limit);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    // A walkable tile beside another, and the way to face it from there
    private static ((int X, int Y), Direction) Before(Map map, int x, int y)
    {
        foreach (var (dx, dy, way) in new[] { (0, 1, Direction.Up), (0, -1, Direction.Down), (1, 0, Direction.Left), (-1, 0, Direction.Right) })
            if (map.IsWalkable(x + dx, y + dy) && map.GetWarpAt(x + dx, y + dy) == null)
                return ((x + dx, y + dy), way);
        throw new InvalidOperationException($"Nowhere to stand beside {x},{y} on {map.Name}.");
    }

    [Fact]
    public void TheBedroomKeepsItsPiecesAndTheWayInStandsAtTheHomesSpot()
    {
        string folder = Path.Combine(Path.GetTempPath(), "home-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(43);
            var engine = Headless();
            var game = engine.Drive;
            engine.StartNewGame();
            SecretBases.Add(game.Decorations, DecorationDatabase.IdOf("Pikachu Doll"));
            SecretBases.Add(game.Decorations, DecorationDatabase.IdOf("Ball Poster"));
            game.State = GameState.Overworld;

            // The bedroom: a doll on the floor, laid in the way
            var bedroom = MapDatabase.Get("PlayerHouse2F");
            var floor = Bedrooms.FloorOf(bedroom, RegionDatabase.Sinnoh);
            var at = floor.Floor.Where(t => !floor.KeptClear.Contains(t)).OrderBy(t => t.Item2).ThenBy(t => t.Item1).First();
            game.Bedrooms[RegionDatabase.Sinnoh] = new List<PlacedDecoration> { new() { Slot = 0, X = at.Item1, Y = at.Item2 } };
            Bedrooms.MarkOut(game.Decorations, game.SecretBase, game.Bedrooms);
            game.Place(bedroom, 4, 6, Direction.Up);
            game.LayOutBedroom(bedroom);
            Assert.Contains(bedroom.Props, p => p.Type == PropType.Decoration && (p.X, p.Y) == at);
            Assert.True(bedroom.IsSolid(at.Item1, at.Item2));

            // The home's door on a spot of Sinnoh's: the way in is drawn there as the map is come to
            var sinnoh = MapDatabase.Get("Sinnoh");
            var spot = sinnoh.SecretBaseSpots.First();
            game.SecretBaseSet(new SecretBaseSave { Id = spot.Value, Map = "Sinnoh", X = spot.Key.X, Y = spot.Key.Y, OutX = spot.Key.X, OutY = spot.Key.Y + 1 });
            game.Place(sinnoh, spot.Key.X, spot.Key.Y + 1, Direction.Up);
            game.KeepTheBaseEntrance();
            // (beside the day's neighbours' ways in, which a pennant tells apart: plan 43 · LF8)
            var entrance = Assert.Single(sinnoh.Props, p => p.Type == PropType.BaseEntrance && !p.Model.EndsWith(Landmarks.NeighbourEnding));
            Assert.Equal(game.NeighboursIn(RegionDatabase.Get(RegionDatabase.Sinnoh)!).Count(n => n.Spot.Map == "Sinnoh"),
                sinnoh.Props.Count(p => p.Type == PropType.BaseEntrance && p.Model.EndsWith(Landmarks.NeighbourEnding)));
            Assert.Equal((spot.Key.X, spot.Key.Y), (entrance.X, entrance.Y));
            Assert.Equal(SecretBaseLayouts.Of(spot.Value)!.Kind.ToString(), entrance.Model);
            // ... and nowhere once the home has no door
            game.SecretBaseSet(null);
            game.KeepTheBaseEntrance();
            Assert.DoesNotContain(sinnoh.Props, p => p.Type == PropType.BaseEntrance);

            // Saved and continued: the bedroom as it was, its doll out of the PC
            game.Place(bedroom, 4, 6, Direction.Up);
            Assert.True(game.Save());
            int slot = game.SaveSlot;
            var again = Headless();
            again.ContinueGame(slot);
            Until(again, () => again.Drive.State == GameState.Overworld, "the continued game");
            var kept = Assert.Single(again.Drive.Bedrooms[RegionDatabase.Sinnoh]);
            Assert.Equal(at, (kept.X, kept.Y));
            Assert.True(again.Drive.Decorations[0].Out);
            Assert.False(again.Drive.Decorations[1].Out);
            Assert.Contains(again.Drive.Map.Props, p => p.Type == PropType.Decoration && (p.X, p.Y) == at);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }
}
