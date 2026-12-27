using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Viorica's sledge run (plan 46 · CP22; rulings, "Carpathia's trials in the open"): the sledge's own motion on the
/// region's land, the run made in time by a rider who knows it and not by one who only holds on, and the run in the whole
/// game with no window: begun by her script, its clock, and the player off the sledge at its end.
/// </summary>
[Collection("Recordings")]
public class SledgeRideTests
{
    private static readonly Held<OpenMap> Land = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single());

    private static (SledgeRide Ride, OpenBody Body) AtTheRim()
    {
        var start = Land.Value.Marker(SledgeRide.Start)!;
        double yaw = OpenYaw.Radians(start.Yaw);
        return (new SledgeRide(Math.Sin(yaw), Math.Cos(yaw)), new OpenBody(start.Pos, start.Yaw));
    }

    private static void Tick(SledgeRide ride, OpenBody body, OpenInput stick)
    {
        var before = body.Pos;
        body.Step(Land.Value.Ground, ride.Steer(body, stick));
        ride.After(before, body.Pos, body);
    }

    [Fact]
    public void AKickSetsItOffASlopeCarriesItAndItRunsOnByItself()
    {
        var (ride, body) = AtTheRim();
        // Left alone at the rim it stands
        for (int i = 0; i < OpenClock.TicksPerSecond; i++) Tick(ride, body, OpenInput.None);
        Assert.True(ride.Speed < 1);
        double fastest = 0;
        while (!ride.Over && ride.Next < 3)
        {
            Tick(ride, body, ride.Autopilot(body.Pos));
            fastest = Math.Max(fastest, ride.Speed);
        }
        // The slope takes it well past what a foot can kick, never past its fastest
        Assert.InRange(fastest, SledgeRide.KickedTo * 1.5, SledgeRide.Fastest);
        double speed = ride.Speed;
        for (int i = 0; i < OpenClock.TicksPerSecond; i++) Tick(ride, body, OpenInput.None);
        Assert.InRange(ride.Speed, speed * 0.6, speed);
    }

    [Fact]
    public void AFootAgainstTheWayBrakesAndAStickToTheSideTurnsWiderTheFasterItGoes()
    {
        var (ride, body) = AtTheRim();
        while (ride.Next < 3) Tick(ride, body, ride.Autopilot(body.Pos));
        double speed = ride.Speed;
        for (int i = 0; i < OpenClock.TicksPerSecond / 2; i++) Tick(ride, body, new OpenInput(-ride.Hx, -ride.Hz));
        Assert.True(ride.Speed < speed - 3);
        Assert.True(SledgeRide.TurnsFast < SledgeRide.TurnsSlow);
        double hx = ride.Hx, hz = ride.Hz;
        Tick(ride, body, new OpenInput(-hz, hx));
        double turned = Math.Asin(hx * ride.Hz - hz * ride.Hx) * OpenClock.TicksPerSecond;
        Assert.InRange(turned, SledgeRide.TurnsFast * 0.9, SledgeRide.TurnsSlow * 1.01);
    }

    [Fact]
    public void ARiderWhoKnowsTheRunIsInTimeTheSameEveryTimeAndOneWhoOnlyHoldsOnIsNot()
    {
        (int Left, OpenPos At, int Walls) Run()
        {
            var (ride, body) = AtTheRim();
            while (!ride.Over) Tick(ride, body, ride.Autopilot(body.Pos));
            Assert.True(ride.Won, $"at gate {ride.Next} of {SledgeRide.Gates.Count}, {body.Pos}");
            return (ride.TicksLeft, body.Pos, ride.Bumps);
        }
        var once = Run();
        Assert.True(once.Left >= 6 * OpenClock.TicksPerSecond, $"only {once.Left} ticks to spare");
        Assert.Equal(0, once.Walls);
        Assert.Equal(once, Run());

        var (straight, held) = AtTheRim();
        var ahead = new OpenInput(straight.Hx, straight.Hz);
        while (!straight.Over) Tick(straight, held, ahead);
        Assert.True(straight.Lost);
    }

    [Fact]
    public void EveryGateStandsOnOpenGroundWithItsPolesOnIt()
    {
        var ground = Land.Value.Ground;
        foreach (var gate in SledgeRide.Gates)
            foreach (int side in new[] { -1, 0, 1 })
                Assert.True(ground.Footing(gate.X - gate.WayZ * gate.Half * side, gate.Z + gate.WayX * gate.Half * side, gate.Y + 4, gate.Y - 6) != null,
                    $"nothing under the gate at {gate.X}, {gate.Z}, side {side}");
    }

    [Fact]
    public void AWalkersBodyIsUntouchedByTheSledgeItIsNotOn()
    {
        var start = Land.Value.Marker("brumari_square")!;
        var one = new OpenBody(start.Pos, 0);
        var other = new OpenBody(start.Pos, 0) { Carried = 9 };
        other.Carried = null;
        for (int i = 0; i < 240; i++)
        {
            one.Step(Land.Value.Ground, new OpenInput(0.6, 0.3, i > 120));
            other.Step(Land.Value.Ground, new OpenInput(0.6, 0.3, i > 120));
        }
        Assert.Equal(one.Micrometres, other.Micrometres);
    }

    [Fact]
    public void InTheGameTheClockRunOutPutsThePlayerBackBeforeVioricaOnFoot()
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            var map = engine.OpenMapNamed("Carpathia")!;
            game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
            void Frames(int n, ActionFrame? first = null)
            {
                for (int f = 0; f < n; f++)
                {
                    InputManager.Feed(f == 0 && first != null ? first : ActionFrame.None);
                    engine.Update(1f / 60f);
                }
                InputManager.Feed(null);
            }
            game.PlaceOpen(map, SledgeRide.Start);
            game.Story.Set(SledgeRide.WatchesFlag);
            game.Story.SetVar(SledgeRide.Var, SledgeRide.Under);
            Frames(2);
            Assert.NotNull(game.Sledge);
            Assert.NotNull(game.OpenField!.Player.Body.Carried);
            Frames(60 * SledgeRide.Seconds + 10);
            Assert.Null(game.Sledge);
            for (int i = 0; i < 60 && (engine.ScriptRunning || game.OpenField != null); i++) Frames(20, ActionFrame.Press(GameAction.Confirm));
            Assert.Equal("Brumari_Gym", game.Map.Name);
            Assert.Equal(0, game.Story.Var(SledgeRide.Var));
            Assert.False(game.Story.Has(SledgeRide.WatchesFlag));

            // Put down elsewhere in the middle of one, the player walks
            game.PlaceOpen(map, SledgeRide.Start);
            game.Story.SetVar(SledgeRide.Var, SledgeRide.Under);
            Frames(2);
            game.PlaceOpen(map, "brumari_square");
            Assert.Null(game.Sledge);
            Assert.Null(game.OpenField!.Player.Body.Carried);
            Assert.Equal(0, game.Story.Var(SledgeRide.Var));
        }, region: "Carpathia");
    }
}
