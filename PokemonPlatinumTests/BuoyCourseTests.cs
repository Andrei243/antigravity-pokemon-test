using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Nicoleta's boat course (plan 46 · CP19; rulings, "Carpathia's trials in the open"): the boat's own motion on the
/// harbour's water, the course sailed in time by somebody who knows it and not by somebody who only holds on, a buoy
/// counted on its arrow's side alone, and the course in the whole game with no window, on a grant that goes with it.
/// </summary>
[Collection("Recordings")]
public class BuoyCourseTests
{
    private static readonly Held<OpenMap> Land = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single());

    private static (BuoyCourse Course, OpenBody Body) OffTheJetty()
    {
        var start = Land.Value.Marker(BuoyCourse.Start)!;
        double yaw = OpenYaw.Radians(start.Yaw);
        return (new BuoyCourse(Math.Sin(yaw), Math.Cos(yaw)), new OpenBody(start.Pos, start.Yaw));
    }

    private static void Tick(BuoyCourse course, OpenBody body, OpenInput stick)
    {
        var before = body.Pos;
        body.Step(Land.Value.Ground, course.Steer(body, stick), BuoyCourse.Grants);
        course.After(before, body.Pos, body);
    }

    [Fact]
    public void TheBoatGathersWayRunsOnAndAnswersItsTillerOnlyWithWayOn()
    {
        var (course, body) = OffTheJetty();
        Tick(course, body, OpenInput.None);
        Assert.Equal(OpenStance.Swimming, body.Stance);
        // At rest it hardly turns; with way on it does
        double hx = course.Hx, hz = course.Hz;
        Tick(course, body, new OpenInput(-hz, hx));
        double still = Math.Asin(hx * course.Hz - hz * course.Hx) * OpenClock.TicksPerSecond;
        for (int i = 0; i < 2 * OpenClock.TicksPerSecond; i++) Tick(course, body, new OpenInput(course.Hx, course.Hz));
        Assert.InRange(course.Speed, BuoyCourse.AnswersAt, BuoyCourse.Fastest);
        (hx, hz) = (course.Hx, course.Hz);
        Tick(course, body, new OpenInput(-hz, hx));
        double going = Math.Asin(hx * course.Hz - hz * course.Hx) * OpenClock.TicksPerSecond;
        Assert.True(still < going * 0.6, $"{still:0.00} rad/s at rest, {going:0.00} under way");
        // Let go of, it runs on, losing way slowly; backed, it loses it quickly
        double speed = course.Speed;
        for (int i = 0; i < OpenClock.TicksPerSecond / 2; i++) Tick(course, body, OpenInput.None);
        Assert.InRange(course.Speed, speed * 0.85, speed);
        speed = course.Speed;
        for (int i = 0; i < OpenClock.TicksPerSecond / 2; i++) Tick(course, body, new OpenInput(-course.Hx, -course.Hz));
        Assert.True(course.Speed < speed - 1);
    }

    [Fact]
    public void LeftAloneTheEbbSetsItOutToSea()
    {
        var (course, body) = OffTheJetty();
        double x = body.Pos.MetresX;
        for (int i = 0; i < 4 * OpenClock.TicksPerSecond; i++) Tick(course, body, OpenInput.None);
        Assert.InRange(body.Pos.MetresX - x, BuoyCourse.EbbX * 3, BuoyCourse.EbbX * 5);
    }

    [Fact]
    public void ASailorWhoKnowsTheCourseIsInTimeTheSameEveryTimeAndOneWhoOnlyHoldsOnIsNot()
    {
        (int Left, OpenPos At, int Bumps) Sail()
        {
            var (course, body) = OffTheJetty();
            while (!course.Over) Tick(course, body, course.Autopilot(body.Pos));
            Assert.True(course.Won, $"at buoy {course.Next} of {BuoyCourse.Buoys.Count}, {body.Pos}");
            return (course.TicksLeft, body.Pos, course.Bumps);
        }
        var once = Sail();
        Assert.True(once.Left >= 8 * OpenClock.TicksPerSecond, $"only {once.Left} ticks to spare");
        Assert.Equal(0, once.Bumps);
        Assert.Equal(once, Sail());

        var (straight, held) = OffTheJetty();
        var ahead = new OpenInput(straight.Hx, straight.Hz);
        while (!straight.Over) Tick(straight, held, ahead);
        Assert.True(straight.Lost);
    }

    [Fact]
    public void ABuoyCountsOnTheSideItsArrowPointsToAlone()
    {
        var b = BuoyCourse.Buoys[0];
        OpenPos At(double across, double along) => OpenPos.FromMetres(b.X + b.Arrow.X * across + b.WayX * along, -1.1, b.Z + b.Arrow.Z * across + b.WayZ * along);
        foreach (var (across, counts) in new[] { (4.0, true), (-4.0, false), (BuoyCourse.Reach + 2, false) })
        {
            var course = new BuoyCourse(b.WayX, b.WayZ);
            course.After(At(across, -0.05), At(across, 0.05), new OpenBody(At(across, 0.05)));
            Assert.Equal(counts ? 1 : 0, course.Next);
            // (nor the wrong way past it)
            var back = new BuoyCourse(b.WayX, b.WayZ);
            back.After(At(across, 0.05), At(across, -0.05), new OpenBody(At(across, -0.05)));
            Assert.Equal(0, back.Next);
        }
    }

    [Fact]
    public void EveryBuoyFloatsWithDeepWaterOnItsArrowsSide()
    {
        var ground = Land.Value.Ground;
        foreach (var b in BuoyCourse.Buoys)
            for (double out_ = 0; out_ <= 5; out_ += 1)
            {
                double x = b.X + b.Arrow.X * out_, z = b.Z + b.Arrow.Z * out_;
                Assert.True(ground.WaterAt(x, z) is { } level && (ground.Footing(x, z, 50, -50, boxes: false)?.Y ?? -50) < level - OpenBody.SwimDepth && !ground.PastTheLand(x, z),
                    $"no deep water {out_} m out from the buoy at {b.X}, {b.Z}");
                Assert.DoesNotContain(BuoyCourse.Moored, m => x > m.X0 && x < m.X1 && z > m.Z0 && z < m.Z1);
            }
    }

    [Fact]
    public void WhatIsMooredIsTheHarboursOwn()
    {
        // (the class's rectangles are the place's jetty and boats, so a hull is held off what is drawn)
        var drawn = Land.Value.Monuments.Where(m => m.Place == "pescarusa" && m.Kind is OpenMonumentKind.Boat or OpenMonumentKind.Jetty)
            .Select(m => (m.Box.Min.X / 1000.0, m.Box.Min.Z / 1000.0, m.Box.Max.X / 1000.0, m.Box.Max.Z / 1000.0)).OrderBy(b => b).ToList();
        Assert.Equal(drawn, BuoyCourse.Moored.OrderBy(b => b).ToList());
    }

    [Fact]
    public void InTheGameItIsSailedOnNoBoatOfTheStorysAndTheClockRunOutPutsThePlayerBackBeforeNicoleta()
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            var map = engine.OpenMapNamed("Carpathia")!;
            game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
            Assert.False(game.Story.Has(OpenGrants.CarpathiaBoatFlag));
            void Frames(int n, ActionFrame? first = null)
            {
                for (int f = 0; f < n; f++)
                {
                    InputManager.Feed(f == 0 && first != null ? first : ActionFrame.None);
                    engine.Update(1f / 60f);
                }
                InputManager.Feed(null);
            }
            game.PlaceOpen(map, BuoyCourse.Start);
            game.Story.Set(BuoyCourse.WatchesFlag);
            game.Story.SetVar(BuoyCourse.Var, BuoyCourse.Under);
            Frames(4);
            Assert.NotNull(game.Buoys);
            Assert.Equal(OpenStance.Swimming, game.OpenField!.Player.Body.Stance);
            Frames(60 * BuoyCourse.Seconds + 10);
            Assert.Null(game.Buoys);
            for (int i = 0; i < 60 && (engine.ScriptRunning || game.OpenField != null); i++) Frames(20, ActionFrame.Press(GameAction.Confirm));
            Assert.Equal("Pescarusa_Gym", game.Map.Name);
            Assert.Equal(0, game.Story.Var(BuoyCourse.Var));
            Assert.False(game.Story.Has(BuoyCourse.WatchesFlag));

            // Put down elsewhere in the middle of one, the player walks, and is granted nothing
            game.PlaceOpen(map, BuoyCourse.Start);
            game.Story.SetVar(BuoyCourse.Var, BuoyCourse.Under);
            Frames(2);
            game.PlaceOpen(map, "pescarusa_square");
            Frames(2);
            Assert.Null(game.Buoys);
            Assert.Null(game.OpenField!.Player.Body.Carried);
            Assert.Equal(MovementGrants.None, game.OpenField.Grants);
            Assert.Equal(0, game.Story.Var(BuoyCourse.Var));
        }, region: "Carpathia");
    }
}
