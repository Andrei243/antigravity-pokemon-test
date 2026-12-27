using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Vasile's round-up (plan 46 · CP21; rulings, "Carpathia's trials in the open"): the lambs' rules on the region's own
/// land, a shepherd who knows the work bringing all of them home with time to spare, and the drive in the whole game with
/// no window: begun by his script, giving the field nothing else to do, given up, lost and won.
/// </summary>
[Collection("Recordings")]
public class FlockDriveTests
{
    private static readonly Held<OpenMap> Land = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single());

    private static OpenPos Far => OpenPos.FromMetres(-200, 70, 58);

    private static double Middle(FlockDrive drive) => drive.NearestOnTheRoad(
        drive.Lambs.Average(l => l.Pos.MetresX), drive.Lambs.Average(l => l.Pos.MetresZ)).Along;

    [Fact]
    public void LeftAloneTheLambsStayTogetherInTheMeadow()
    {
        var drive = new FlockDrive(Land.Value.Ground);
        double before = Middle(drive);
        for (int i = 0; i < 20 * OpenClock.TicksPerSecond; i++) drive.Tick(Far, runs: false);
        Assert.Equal(0, drive.Home);
        Assert.InRange(Middle(drive), before - 8, before + 8);
        Assert.All(drive.Lambs, l => Assert.True(l.Body.Grounded));
        Assert.Equal(FlockDrive.Seconds - 20, drive.SecondsLeft);
    }

    [Fact]
    public void ALambGoesAwayFromWhoeverComesNearAndBoltsFromWhoeverRunsAtIt()
    {
        var drive = new FlockDrive(Land.Value.Ground);
        double before = Middle(drive);
        // Behind them, below on the road, at a walker's distance
        var behind = OpenPos.FromMetres(-51, 72, 58);
        for (int i = 0; i < 5 * OpenClock.TicksPerSecond; i++) drive.Tick(behind, runs: false);
        Assert.True(Middle(drive) > before + 1, "the flock didn't go up the road");
        Assert.All(drive.Lambs, l => Assert.Equal(0, l.Bolting));

        var one = drive.Lambs[0];
        drive.Tick(OpenPos.FromMetres(one.Pos.MetresX - 1.5, one.Pos.MetresY, one.Pos.MetresZ), runs: true);
        Assert.True(drive.Startled);
        Assert.True(one.Bolting > 0);
    }

    [Fact]
    public void ACartComesDownTheRoadAndStopsForWhoeverStandsBeforeIt()
    {
        var drive = new FlockDrive(Land.Value.Ground);
        var cart = drive.Carts[1];
        double from = cart.Along;
        for (int i = 0; i < OpenClock.TicksPerSecond; i++) drive.Tick(Far, runs: false);
        Assert.Equal(from - FlockDrive.CartPace, cart.Along, 2);
        double held = cart.Along;
        var (x, z, wx, wz) = drive.AlongTheRoad(held);
        var before = OpenPos.FromMetres(x - wx * 2, cart.Pony.MetresY, z - wz * 2);
        for (int i = 0; i < OpenClock.TicksPerSecond; i++) drive.Tick(before, runs: false);
        Assert.True(cart.Held);
        Assert.Equal(held, cart.Along, 6);
        // The last of them hasn't set off yet
        Assert.Equal(drive.Carts.Max(c => c.Along), drive.Carts[2].Along);
        Assert.True(drive.Carts[2].Waits > 0);
    }

    [Fact]
    public void TheClockRunOutLosesAndNothingMovesAfterIt()
    {
        var drive = new FlockDrive(Land.Value.Ground);
        drive.GiveUp();
        Assert.True(drive.Lost);
        var stood = drive.Lambs.Select(l => l.Pos).ToArray();
        drive.Tick(drive.Lambs[0].Pos, runs: true);
        Assert.Equal(stood, drive.Lambs.Select(l => l.Pos));
    }

    [Fact]
    public void AShepherdWhoKnowsTheWorkBringsThemAllHomeWithTimeToSpareTheSameEveryTime()
    {
        (int Left, long Sum) Drive()
        {
            var land = Land.Value;
            var drive = new FlockDrive(land.Ground);
            var shepherd = new OpenPlayer(land.Marker(FlockDrive.Start)!.Pos, 0);
            while (!drive.Over)
            {
                shepherd.Step(land, drive.Autopilot(shepherd.Pos), MovementGrants.None);
                double pace = Math.Sqrt(shepherd.Pos.GroundDistanceSquared(shepherd.Before)) / 1000 * OpenClock.TicksPerSecond;
                drive.Tick(shepherd.Pos, pace > 3);
            }
            Assert.True(drive.Won, $"{drive.Home} home; the rest at {string.Join(", ", drive.Lambs.Where(l => !l.Home).Select(l => l.Pos))}");
            return (drive.TicksLeft, drive.Lambs.Sum(l => (long)l.Pos.X * 31 + l.Pos.Z));
        }
        var once = Drive();
        Assert.True(once.Left > FlockDrive.Seconds * OpenClock.TicksPerSecond / 4, $"only {once.Left} ticks to spare");
        Assert.Equal(once, Drive());
    }

    private static void Frames(GameEngine engine, int frames, ActionFrame? first = null)
    {
        for (int f = 0; f < frames; f++)
        {
            InputManager.Feed(f == 0 && first != null ? first : ActionFrame.None);
            engine.Update(1f / 60f);
        }
        InputManager.Feed(null);
    }

    [Fact]
    public void InTheGameTheDriveHasTheFieldAndTheMenuButtonGivesItUp()
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            var map = engine.OpenMapNamed("Carpathia")!;
            game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
            game.PlaceOpen(map, FlockDrive.Start);
            Frames(engine, 2);
            Assert.Null(game.Flock);
            game.Story.SetVar(FlockDrive.Var, FlockDrive.Under);
            Frames(engine, 2);
            Assert.NotNull(game.Flock);
            Assert.Empty(game.OpenWild!.All);

            // Given up: no start menu, his word, back before him in his gym, and asked for again
            Frames(engine, 1, ActionFrame.Press(GameAction.Menu));
            Assert.Null(game.Flock);
            Assert.False(game.StartMenu.IsActive);
            for (int i = 0; i < 60 && (engine.ScriptRunning || game.OpenField != null); i++) Frames(engine, 20, ActionFrame.Press(GameAction.Confirm));
            Assert.Equal("ColtulVantului_Gym", game.Map.Name);
            Assert.Equal(0, game.Story.Var(FlockDrive.Var));

            // Put down elsewhere, a drive under way is none
            game.PlaceOpen(map, FlockDrive.Start);
            game.Story.SetVar(FlockDrive.Var, FlockDrive.Under);
            Frames(engine, 2);
            Assert.NotNull(game.Flock);
            game.PlaceOpen(map, "coltul_square");
            Assert.Null(game.Flock);
            Assert.Equal(0, game.Story.Var(FlockDrive.Var));
        }, region: "Carpathia");
    }
}
