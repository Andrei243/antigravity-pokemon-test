using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// A game saved in a room with a puzzle is taken up in the room as it was left (found 2026-12-22, the fifteenth pass): the
/// original keeps a Gym's moving pieces and a map's boulders in its save, and lays them out afresh only as the player
/// comes in. Ours kept nothing, so the next start found every room as it is first built, under whoever stood in it: on
/// one of the Blackthorn Gym's slabs once it had moved, that was lava, with no step to take. A whole game with no window,
/// so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class SavedPuzzleTests
{
    private static void InAGame(Action<GameEngine, GameEngine.Driver> play)
    {
        Dice.Seed(61);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.StartNewGame();
        try
        {
            StoryMigration.PastTheOpening(engine.Drive.Story, ScriptLibrary.Default);
            engine.Drive.State = GameState.Overworld;
            play(engine, engine.Drive);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    /// <summary>The game saved where it stands, and what the next start of the program does with it: the room as it is first built, then the save.</summary>
    private static void SaveAndStartAgain(GameEngine.Driver game, Action<SaveData>? asAnOlderGame = null)
    {
        var save = SaveManager.Read(SaveManager.Write(game.BuildSave()))!;
        asAnOlderGame?.Invoke(save);
        var map = game.Map;
        map.ResetObstacles();
        if (map.Puzzle is { } puzzle)
        {
            puzzle.Arrive(map, game.Story, new Random(1));
            // (the Hearthome Gym's doors keep where each leads in the puzzle itself, which here is still the first one)
            if (puzzle is not HearthomeDoors) map.Puzzle = GymPuzzle.Create(puzzle.Name);
            map.Puzzle!.Apply(map, game.Story);
        }
        game.ApplySave(save);
        Assert.Equal(map.Name, game.Map.Name);
    }

    private static IEnumerable<Direction> WaysOn(GameEngine.Driver game) =>
        new[] { Direction.Up, Direction.Down, Direction.Left, Direction.Right }.Where(way =>
            FieldMovement.Step(game.Map, game.Player.GridX, game.Player.GridY, way, new Walker(TravelMode.OnFoot, game.Player.HeightOn(game.Map))).Moves);

    /// <summary>The Blackthorn Gym's first slab sent somewhere with the player on it.</summary>
    private static BlackthornPlatforms RideASlab(GameEngine.Driver game)
    {
        var map = MapDatabase.Get("Blackthorn_Gym");
        var slabs = Assert.IsType<BlackthornPlatforms>(map.Puzzle);
        slabs.Reset();
        // (its two buttons that send it along: one of the ways is open, or it would lead nowhere)
        foreach (int x in new[] { 14, 12 })
        {
            Assert.True(slabs.Press(map, x, 75));
            var motion = slabs.Moving!;
            while (slabs.Moving != null) slabs.Update(1f / 30f);
            if (motion.Bumped) continue;
            game.Place(map, x + motion.DX * motion.Tiles, 75 + motion.DZ * motion.Tiles, Direction.Up);
            return slabs;
        }
        // Both ways shut as it lies: turned first, then sent along
        throw new Xunit.Sdk.XunitException("the first slab goes neither way");
    }

    [Fact]
    public void AGameSavedOnASlabThatHasMovedIsTakenUpOnIt() => InAGame((engine, game) =>
    {
        var before = RideASlab(game).Slabs.ToArray();
        Assert.NotEqual(BlackthornPlatforms.Layout, before);
        var (x, y) = (game.Player.GridX, game.Player.GridY);
        Assert.NotEmpty(WaysOn(game));

        SaveAndStartAgain(game);
        Assert.NotEmpty(WaysOn(game));
        Assert.Equal((x, y), (game.Player.GridX, game.Player.GridY));
        Assert.Equal(before, ((BlackthornPlatforms)game.Map.Puzzle!).Slabs);
    });

    /// <summary>
    /// The same with nothing stood in for: the game saved in its slot, and another begun in its place that continues it, the
    /// frames of its arrival played.
    /// </summary>
    [Fact]
    public void AGameSavedOnASlabIsContinuedOnItByTheNextStart()
    {
        var paths = SavePaths.Current;
        string folder = Path.Combine(Path.GetTempPath(), "saved-puzzle-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            int slot = 0;
            BlackthornPlatforms.Slab[] left = Array.Empty<BlackthornPlatforms.Slab>();
            (int X, int Y) stood = default;
            InAGame((engine, game) =>
            {
                left = RideASlab(game).Slabs.ToArray();
                stood = (game.Player.GridX, game.Player.GridY);
                Assert.True(game.Save());
                slot = game.SaveSlot;
            });

            Dice.Seed(62);
            var again = new GameEngine(new GameSettings { Muted = true });
            again.InitializeHeadless();
            Assert.Equal(BlackthornPlatforms.Layout, ((BlackthornPlatforms)MapDatabase.Get("Blackthorn_Gym").Puzzle!).Slabs);
            again.ContinueGame(slot);
            for (int f = 0; f < 240; f++)
            {
                InputManager.Feed(ActionFrame.None);
                again.Update(1f / 60f);
            }
            Assert.Equal(GameState.Overworld, again.Drive.State);
            Assert.Equal("Blackthorn_Gym", again.Drive.Map.Name);
            Assert.Equal(stood, (again.Drive.Player.GridX, again.Drive.Player.GridY));
            Assert.Equal(left, ((BlackthornPlatforms)again.Drive.Map.Puzzle!).Slabs);
            Assert.NotEmpty(WaysOn(again.Drive));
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

    /// <summary>
    /// A save from before the room was kept, made on a slab that had moved: the slabs are back where the room lays them out,
    /// so it wakes inside the Gym's door and not over the lava.
    /// </summary>
    [Fact]
    public void AnOlderSaveLeftOverTheLavaWakesInsideTheDoor() => InAGame((engine, game) =>
    {
        RideASlab(game);
        SaveAndStartAgain(game, save => save.Room = null);
        Assert.Equal(BlackthornPlatforms.Layout, ((BlackthornPlatforms)game.Map.Puzzle!).Slabs);
        Assert.NotEmpty(WaysOn(game));
        // ... where the way in from the city puts whoever takes it
        var spot = SaveData.ArrivalIn(game.Map, MapDatabase.TryGet)!;
        Assert.Equal((spot.X, spot.Y), (game.Player.GridX, game.Player.GridY));
    });

    /// <summary>
    /// Every room with a puzzle that is laid out afresh as the player comes in: something of it moved by its own rules, the
    /// game saved and the program begun again, and the room is as it was left.
    /// </summary>
    [Fact]
    public void EveryPuzzleIsTakenUpAsItWasLeft() => InAGame((engine, game) =>
    {
        var parted = new List<string>();
        int rooms = 0;
        foreach (var map in MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m.Puzzle != null).ToList())
        {
            map.Puzzle!.Arrive(map, game.Story, new Random(3));
            map.Puzzle.Apply(map, game.Story);
            string first = Tell(map);
            Stir(map);
            string left = Tell(map);
            if (left == "") continue;
            rooms++;
            Assert.True(first != left, $"nothing of {map.Name} was moved");
            var way = map.Warps[0];
            game.Place(map, way.SourceX, way.SourceY, Direction.Up);
            SaveAndStartAgain(game);
            if (Tell(game.Map) != left) parted.Add($"{map.Name}: left {left}, taken up {Tell(game.Map)}");
        }
        Assert.True(parted.Count == 0, string.Join("\n", parted));
        Assert.Equal(19, rooms);
    });

    /// <summary>What can be seen of a room's puzzle; nothing for one the story keeps, or that has nothing to move.</summary>
    private static string Tell(Map map) => map.Puzzle switch
    {
        BlackthornPlatforms p => string.Join(" ", p.Slabs),
        SunyshoreGears p => $"{p.State}",
        CanalaveLifts p => string.Join("", CanalaveLifts.Platforms.Select((_, i) => p.AtB(i) ? 1 : 0)),
        PastoriaWater p => $"{p.Pressed} {p.Level} {p.Floor}",
        HearthomeDoors p => $"{p.Correct} {p.Clue} " + string.Join(" ", p.Doors.Select(d => map.GetWarpAt(d.X, d.Y)?.TargetMap)),
        FortreeGates p => string.Join("", p.Gates.Select(g => g.Turn)),
        SootopolisIce p => $"{p.Count} " + string.Join(" ", p.Cracked.OrderBy(t => t)),
        CoumarinePoles p => $"{p.Down}",
        ShalourRails p => $"{p.Thrown}",
        SnowbelleTurntables p => string.Join("", p.States),
        SantaluneWeb p => $"{p.DewOnB}",
        VeilstoneBags or MossdeepTiles => string.Join(" ", map.Everyone.Select(n => $"{n.Name}:{n.GridX},{n.GridY},{n.Facing},{map.NPCs.Contains(n)}").OrderBy(t => t, StringComparer.Ordinal)),
        // What the story keeps (Eterna's clock), what the player's own height tells (the League's platforms), and a wall that never moves
        EternaClock or LeagueLift or CyllageWall => "",
        _ => throw new Xunit.Sdk.XunitException($"what the player can change of {map.Puzzle!.Name} is not told here: a save must keep it (GymPuzzle.Kept)")
    };

    /// <summary>Something of a room's puzzle moved, by what the player does there.</summary>
    private static void Stir(Map map)
    {
        switch (map.Puzzle)
        {
            case BlackthornPlatforms p:
                foreach (int x in new[] { 14, 12 })
                {
                    if (p.Slabs[0] != BlackthornPlatforms.Layout[0]) break;
                    p.Press(map, x, 75);
                    while (p.Moving != null) p.Update(1f / 30f);
                }
                break;
            case SunyshoreGears p: p.Press(SunyshoreGears.Button.Normal); p.Finish(); break;
            case CanalaveLifts p: p.Board(0); p.Finish(); p.Board(5); p.Finish(); break;
            case PastoriaWater p: p.Settle(PastoriaWater.Button.Blue); break;
            case HearthomeDoors p:
                p.Choose(map, p.Doors.First(d => d.Sign != p.Correct).Sign, (2, 4));
                break;
            case FortreeGates p:
                // Every step a gate gives way to, until one has turned
                string at = Tell(map);
                for (int y = 0; y < map.Height && Tell(map) == at; y++)
                    for (int x = 0; x < map.Width && Tell(map) == at; x++)
                        foreach (var way in new[] { Direction.Up, Direction.Right })
                            if (Tell(map) == at) p.Crossed(map, x, y, way);
                break;
            case SootopolisIce p:
                foreach (var (x, y) in Tiles(map).Where(t => map.BehaviourAt(t.X, t.Y) == TileBehavior.ThinIce).Take(9)) p.StepOn(map, x, y);
                p.Apply(map, new StoryState());
                break;
            case CoumarinePoles p: p.LetDown(); break;
            case ShalourRails p: p.Throw(); break;
            case SnowbelleTurntables p: p.Turn(1); break;
            case SantaluneWeb p: p.Shake(); break;
            case VeilstoneBags:
                // Kicked every way until a stack of tyres has fallen
                foreach (var bag in map.NPCs.Where(VeilstoneBags.IsBag).ToList())
                    foreach (var way in new[] { Direction.Up, Direction.Down, Direction.Left, Direction.Right })
                        if (VeilstoneBags.KickBag(map, bag, way).Toppled != null) return;
                break;
            case MossdeepTiles p:
                foreach (var colour in Enum.GetValues<MossdeepTiles.Colour>())
                    foreach (var (who, step, facing) in p.TurnsHere(colour, (x, y) => map.NPCs.At(x, y)))
                    {
                        p.Remember(who);
                        var (dx, dy) = FieldMovement.Delta(step);
                        (who.GridX, who.GridY, who.Facing) = (who.GridX + dx, who.GridY + dy, facing);
                    }
                break;
        }
    }

    private static IEnumerable<(int X, int Y)> Tiles(Map map) =>
        from y in Enumerable.Range(0, map.Height) from x in Enumerable.Range(0, map.Width) select (x, y);

    /// <summary>
    /// A boulder pushed aside stays where it was pushed, as the original's map objects do in its save: it was back on its
    /// own tile, which can be the very one the player has stepped onto behind it.
    /// </summary>
    [Fact]
    public void ABoulderPushedAsideIsThereWhenTheGameIsTakenUp() => InAGame((engine, game) =>
    {
        var cave = MapDatabase.Get("SandyCave");
        var boulder = cave.Everyone.Single(n => n.Obstacle == PropType.StrengthBoulder);
        var home = (boulder.GridX, boulder.GridY);
        // Pushed a tile up, the player stepping onto the one it left
        boulder.GridY--;
        game.Place(cave, home.GridX, home.GridY, Direction.Up);
        SaveAndStartAgain(game);
        Assert.Equal((home.GridX, home.GridY - 1), (boulder.GridX, boulder.GridY));
        // Another place come to, and it is home again, as ever
        cave.ResetObstacles();
        Assert.Equal(home, (boulder.GridX, boulder.GridY));
    });
}
