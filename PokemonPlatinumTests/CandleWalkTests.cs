using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Ecaterina's trial (plan 46 · CP25; rulings, "The candle walk"): the candle's rules, the halls they are played in, a way
/// through that a careful walker has and a runner hasn't, and that way walked in the whole game with no window.
/// </summary>
[Collection("Recordings")]
public class CandleWalkTests
{
    private static Map Halls() => MapDatabase.Fresh()(CandleWalk.MapName);

    private static readonly Direction[] Ways = { Direction.Up, Direction.Left, Direction.Right, Direction.Down };

    // Where the candle is taken up, and the row before the altar
    private const int StartX = 8, StartY = 24, AltarY = 3;

    private static StoryState Alight()
    {
        var story = new StoryState();
        CandleWalk.Light(story);
        return story;
    }

    [Fact]
    public void AStepBurnsTheFlameARunMoreAndATreeLightsItAgain()
    {
        var story = Alight();
        Assert.Equal(CandleWalk.Outcome.Burns, CandleWalk.Step(story, 8, 24, ran: false));
        Assert.Equal(CandleWalk.Full - 1, story.Var(CandleWalk.FlameVar));
        CandleWalk.Step(story, 8, 24, ran: true);
        Assert.Equal(CandleWalk.Full - CandleWalk.Walked - CandleWalk.Ran, story.Var(CandleWalk.FlameVar));
        var (tx, ty) = CandleWalk.Trees[0];
        Assert.Equal(CandleWalk.Outcome.Relit, CandleWalk.Step(story, tx, ty + 1, ran: true));
        Assert.Equal(CandleWalk.Full, story.Var(CandleWalk.FlameVar));
        Assert.True(CandleWalk.ReachOf(CandleWalk.Full) > CandleWalk.ReachOf(1));
    }

    [Fact]
    public void OneOfTheDeadBesideTheCandleTakesABreathAndTheHallsAreEmptyForAWhile()
    {
        var story = Alight();
        var dead = CandleWalk.TheDead[0];
        // Beside where it will be after the step
        var (x, y) = dead.At(1);
        Assert.Equal(CandleWalk.Outcome.Breathed, CandleWalk.Step(story, x, y + 1, ran: false));
        Assert.Equal(CandleWalk.Full - 1 - CandleWalk.Breath, story.Var(CandleWalk.FlameVar));
        for (int i = 1; i <= CandleWalk.EmptySteps; i++)
        {
            Assert.True(CandleWalk.IsEmpty(story));
            var (nx, ny) = dead.At(1 + i);
            Assert.Equal(CandleWalk.Outcome.Burns, CandleWalk.Step(story, nx, ny + 1, ran: false));
        }
        Assert.False(CandleWalk.IsEmpty(story));

        story.SetVar(CandleWalk.FlameVar, 1);
        Assert.Equal(CandleWalk.Outcome.Out, CandleWalk.Step(story, StartX, StartY, ran: false));
        Assert.Equal(0, story.Var(CandleWalk.FlameVar));
    }

    [Fact]
    public void TheHallsHoldWhatTheRulesSay()
    {
        var map = Halls();
        foreach (var (x, y) in CandleWalk.Trees)
        {
            Assert.True(map.IsSolid(x, y), $"the candle-tree at {x}, {y} is walked through");
            Assert.Contains(map.Props, p => p.X == x && p.Y == y && p.Model == "candles");
        }
        foreach (var dead in CandleWalk.TheDead)
        {
            var npc = map.FindPerson(dead.Id);
            Assert.NotNull(npc);
            Assert.Equal(dead.At(0), (npc!.GridX, npc.GridY));
            // Nobody is walked into: they float over the height a step reaches
            Assert.True(npc.Level >= FieldMovement.StepLimit);
            int length = System.Math.Abs(dead.ToX - dead.FromX) + System.Math.Abs(dead.ToY - dead.FromY);
            for (int s = 0; s <= length; s++)
            {
                var (x, y) = dead.At(s);
                Assert.False(map.IsSolid(x, y), $"{dead.Id} floats into a wall at {x}, {y}");
            }
        }
    }

    [Fact]
    public void AWalkerHasAWayToTheAltarAndARunnerByTheShortestWayHasNone()
    {
        var map = Halls();
        var way = Solve(map);
        Assert.NotNull(way);
        // By hand it is no stroll: whoever goes the shortest way at a run is blown out
        var story = Alight();
        var outcome = CandleWalk.Outcome.Burns;
        foreach (var (x, y) in Shortest(map))
            if ((outcome = CandleWalk.Step(story, x, y, ran: true)) == CandleWalk.Outcome.Out) break;
        Assert.Equal(CandleWalk.Outcome.Out, outcome);
    }

    [Fact]
    public void TheWayWalkedInTheGameLightsTheChapelAndAFlameLetGoSendsBackToEcaterina() =>
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            var way = Solve(Halls())!;

            // The flame at its last: one step, and the player is back before Ecaterina with nothing carried
            Enter(game, engine);
            game.Story.SetVar(CandleWalk.FlameVar, 1);
            Walk(engine, way[0]);
            Read(engine);
            Assert.Equal("CetateaCorbului_Gym", game.Map.Name);
            Assert.False(game.Story.Has(CandleWalk.CarriedFlag));

            Enter(game, engine);
            Assert.True(game.Map.IsDark);
            Assert.False(game.Map.FlashLifts);
            foreach (var step in way)
            {
                Walk(engine, step);
                if (game.ScriptNow != null) break;
                foreach (var dead in CandleWalk.TheDead)
                    Assert.Equal(dead.At(game.Story.Var(CandleWalk.StepsVar)), Tile(game.Map.FindPerson(dead.Id)!));
            }
            Read(engine);
            Assert.True(game.Story.Has(CandleWalk.CarriedFlag));
            Assert.Equal("CetateaCorbului_Gym", game.Map.Name);
        }, region: RegionDatabase.Carpathia);

    private static (int, int) Tile(NPC npc) => (npc.GridX, npc.GridY);

    private static void Enter(GameEngine.Driver game, GameEngine engine)
    {
        CandleWalk.Light(game.Story);
        game.Place(MapDatabase.Get(CandleWalk.MapName), StartX, StartY, Direction.Up);
        game.ArriveOnMap();
        engine.Update(1f / 60f);
    }

    private static void Walk(GameEngine engine, Direction way)
    {
        var game = engine.Drive;
        var (x, y) = Tile(game);
        game.Steering = (way, false);
        for (int f = 0; f < 120 && Tile(game) == (x, y) && game.ScriptNow == null; f++) engine.Update(1f / 60f);
        game.Steering = null;
        for (int f = 0; f < 20 && game.ScriptNow == null; f++) engine.Update(1f / 60f);
        Assert.True(Tile(game) != (x, y) || game.ScriptNow != null, $"no step {way} from {x}, {y}");
    }

    private static (int X, int Y) Tile(GameEngine.Driver game) => (game.Player.GridX, game.Player.GridY);

    private static void Read(GameEngine engine)
    {
        for (int f = 0; f < 60 * 40 && (engine.Drive.ScriptNow != null || engine.Drive.State != GameState.Overworld); f++)
        {
            InputManager.Feed(f % 12 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(1f / 60f);
        }
        InputManager.Feed(null);
    }

    /// <summary>The fewest steps at a walk that bring the candle to the altar still burning.</summary>
    private static List<Direction>? Solve(Map map)
    {
        var from = new Dictionary<(int, int, int, int, int), ((int, int, int, int, int) Before, Direction Way)>();
        var first = (StartX, StartY, 0, CandleWalk.Full, 0);
        var queue = new Queue<(int X, int Y, int Steps, int Flame, int Empty)>();
        queue.Enqueue(first);
        var story = new StoryState();
        while (queue.Count > 0)
        {
            var at = queue.Dequeue();
            if (at.Y == AltarY && at.X is >= 6 and <= 10)
            {
                var way = new List<Direction>();
                for (var s = at; s != first; s = from[s].Before) way.Add(from[s].Way);
                way.Reverse();
                return way;
            }
            if (at.Steps > 90) continue;
            foreach (var dir in Ways)
            {
                var (dx, dy) = FieldMovement.Delta(dir);
                int x = at.X + dx, y = at.Y + dy;
                if (y >= map.Height - 1 || map.IsSolid(x, y)) continue;
                story.SetVar(CandleWalk.FlameVar, at.Flame);
                story.SetVar(CandleWalk.StepsVar, at.Steps);
                story.SetVar(CandleWalk.EmptyVar, at.Empty);
                if (CandleWalk.Step(story, x, y, ran: false) == CandleWalk.Outcome.Out) continue;
                var next = (x, y, story.Var(CandleWalk.StepsVar), story.Var(CandleWalk.FlameVar), story.Var(CandleWalk.EmptyVar));
                if (next == first || !from.TryAdd(next, (at, dir))) continue;
                queue.Enqueue(next);
            }
        }
        return null;
    }

    private static List<(int X, int Y)> Shortest(Map map)
    {
        var from = new Dictionary<(int X, int Y), (int X, int Y)> { [(StartX, StartY)] = (StartX, StartY) };
        var queue = new Queue<(int X, int Y)>(new[] { (StartX, StartY) });
        while (queue.Count > 0)
        {
            var at = queue.Dequeue();
            if (at.Y == AltarY && at.X is >= 6 and <= 10)
            {
                var way = new List<(int, int)>();
                for (var s = at; s != (StartX, StartY); s = from[s]) way.Add(s);
                way.Reverse();
                return way;
            }
            foreach (var dir in Ways)
            {
                var (dx, dy) = FieldMovement.Delta(dir);
                var next = (X: at.X + dx, Y: at.Y + dy);
                if (next.Y < map.Height - 1 && !map.IsSolid(next.X, next.Y) && from.TryAdd(next, at)) queue.Enqueue(next);
            }
        }
        return new();
    }
}
