using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Click to walk (plan 30 · FM11): a click on the field's ground in a free region finds its tile by the game's own camera
/// with no window, walks there by the field's own steps, is stopped by a key, and does nothing in a four-way region.
/// Done when a Kalos town can be crossed with the mouse alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class ClickWalkTests
{
    private const float Frame = 1f / 60f;

    private static void Play(Action<GameEngine> play)
    {
        string folder = Path.Combine(Path.GetTempPath(), "clickwalk-" + Guid.NewGuid().ToString("N"));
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

    private static void Run(GameEngine engine, int frames)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(ActionFrame.None);
            engine.Update(Frame);
        }
    }

    // Past Kalos's opening, on the arrival town's ground, with whatever its arrival starts read through
    private static Map Down(GameEngine engine)
    {
        var game = engine.Drive;
        StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
        if (game.Party.Count == 0) game.Party.Add(new PokemonPlatinumEngine.Models.Pokemon(PokemonDatabase.Get("Froakie")!, 12));
        game.TrainersLookOnArrival = false;
        var kalos = MapDatabase.Get("Kalos");
        var arrival = RegionDatabase.Get(RegionDatabase.Kalos)!.ArrivalSpot!;
        game.Place(kalos, arrival.X, arrival.Y, Direction.Down);
        game.ArriveOnMap();
        for (int f = 0; f < 1200 && (game.ScriptNow != null || game.State != GameState.Overworld); f++)
        {
            InputManager.Feed(f % 2 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(Frame);
        }
        Assert.Null(game.ScriptNow);
        Run(engine, 30);
        return kalos;
    }

    // The tile a few steps off whose way is plain ground (no warp, no trigger, no grass), for a click to walk to
    private static bool Quiet(Map map, int x, int y) =>
        map.GetWarpAt(x, y) == null && !map.Triggers.Any(t => t.Covers(x, y)) && FreeMovement.Plain(map, x, y) && !TileBehaviors.HasEncounters(map.BehaviourAt(x, y));

    private static (int X, int Y)? PlainGoal(Map map, int x, int y, int reach)
    {
        var walker = new Walker(TravelMode.OnFoot, map.HeightAt(x, y));
        foreach (var (tx, ty) in PokemonPlatinumEngine.Core.Autoplay.Policy.Reachable(map, x, y, walker, reach)
                     .OrderByDescending(t => Math.Abs(t.X - x) + Math.Abs(t.Y - y)).ThenBy(t => t.Y).ThenBy(t => t.X))
        {
            if (Math.Abs(ty - y) > 3) continue;
            if (!Quiet(map, tx, ty)) continue;
            // The whole way plain: no grass to meet a wild Pokémon in, no trigger to start a scene
            var way = ClickWalk.To(map, x, y, walker, tx, ty);
            if (way == null || !way.Tiles.Skip(1).All(t => Quiet(map, t.X, t.Y))) continue;
            return (tx, ty);
        }
        return null;
    }

    [Fact]
    public void ATileIsFoundFromThePictureAndBackWithNoWindow()
    {
        Play(engine =>
        {
            var game = engine.Drive;
            Down(engine);
            int px = game.Player.GridX, py = game.Player.GridY;
            for (int dy = -3; dy <= 3; dy++)
                for (int dx = -6; dx <= 6; dx++)
                {
                    var on = game.PictureOf(px + dx, py + dy);
                    Assert.NotNull(on);
                    Assert.Equal((px + dx, py + dy), game.TileUnder(on!.Value));
                }
            // The player stands near the picture's middle
            var me = game.PictureOf(px, py)!.Value;
            Assert.InRange(me.X, 0.3f, 0.7f);
            Assert.InRange(me.Y, 0.3f, 0.8f);
        });
    }

    [Fact]
    public void AKalosTownIsCrossedWithTheMouseAlone()
    {
        Play(engine =>
        {
            var game = engine.Drive;
            var kalos = Down(engine);
            Assert.Equal(MovementDirections.Free, engine.MovementHere.Directions);
            int startX = game.Player.GridX, startY = game.Player.GridY;
            int walked = 0;
            for (int leg = 0; leg < 5; leg++)
            {
                var goal = PlainGoal(kalos, game.Player.GridX, game.Player.GridY, 7);
                Assert.NotNull(goal);
                var on = game.PictureOf(goal!.Value.X, goal.Value.Y)!.Value;
                // The pointer's own click, through the game's frame of the mouse
                game.Point(PointerFrame.Over(new Vector2(on.X * GameEngine.VirtualWidth, on.Y * GameEngine.VirtualHeight), PointerButtons.Moved | PointerButtons.Click));
                InputManager.Feed(ActionFrame.None);
                engine.Update(Frame);
                Assert.NotNull(game.ClickWalk);
                Assert.Equal(goal.Value, game.ClickWalk!.Goal);
                var walkTiles = game.ClickWalk.Tiles.ToList();
                for (int f = 0; f < 60 * 8 && game.ClickWalk != null; f++) Run(engine, 1);
                Assert.Null(game.ClickWalk);
                Assert.True(game.ClickWalkEnded == ClickWalkEnd.Arrived, $"the walk to {goal} ended {game.ClickWalkEnded} at {game.Player.GridX},{game.Player.GridY}, its tiles {string.Join(" ", walkTiles)}");
                Assert.Equal(goal.Value, (game.Player.GridX, game.Player.GridY));
                Assert.Equal(GameState.Overworld, game.State);
                walked += 1;
            }
            Assert.Equal(5, walked);
            Assert.True(Math.Abs(game.Player.GridX - startX) + Math.Abs(game.Player.GridY - startY) >= 6,
                $"the mouse took the player from {startX},{startY} only to {game.Player.GridX},{game.Player.GridY}");
        });
    }

    [Fact]
    public void AKeyStopsTheWalkAndAFourWayRegionTakesNoClick()
    {
        Play(engine =>
        {
            var game = engine.Drive;
            var kalos = Down(engine);
            var goal = PlainGoal(kalos, game.Player.GridX, game.Player.GridY, 7)!.Value;
            var on = game.PictureOf(goal.X, goal.Y)!.Value;
            var layout = new Vector2(on.X * GameEngine.VirtualWidth, on.Y * GameEngine.VirtualHeight);
            Assert.True(game.ClickOnTheField(layout));
            Run(engine, 4);
            InputManager.Feed(ActionFrame.Press(GameAction.Up));
            engine.Update(Frame);
            Assert.Null(game.ClickWalk);

            // The options' MOVEMENT row's Four ways: the click does nothing
            engine.RegionMovementOverride = RegionMovement.Grid;
            Run(engine, 30);
            Assert.False(game.ClickOnTheField(layout));
            Assert.Null(game.ClickWalk);
            engine.RegionMovementOverride = null;
        });
    }
}
