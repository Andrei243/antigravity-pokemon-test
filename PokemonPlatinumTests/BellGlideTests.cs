using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Pavel's bell glide (plan 46 · CP19; rulings, "Carpathia's trials in the open"): the towers where the rules have them,
/// every bell rung in time by somebody who knows the warm air and no tower come to without it, a fall taken back up from
/// for nothing but its time, and the glide in the whole game with no window, on a grant that is the trial's alone.
/// </summary>
[Collection("Recordings")]
public class BellGlideTests
{
    private static readonly Held<OpenMap> Land = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Carpathia)!).Single());

    private static (BellGlide Glide, OpenBody Body) OnTheFirstTower()
    {
        var start = Land.Value.Marker(BellGlide.Start)!;
        double yaw = OpenYaw.Radians(start.Yaw);
        return (new BellGlide(Math.Sin(yaw), Math.Cos(yaw)), new OpenBody(start.Pos, start.Yaw));
    }

    private static void Tick(BellGlide glide, OpenBody body, OpenInput stick)
    {
        body.Step(Land.Value.Ground, glide.Steer(body, stick), BellGlide.Grants);
        glide.After(body.Pos, body);
    }

    [Fact]
    public void EveryTowerOfTheRulesStandsInTheLandWithItsDeckToStandOn()
    {
        var map = Land.Value;
        var towers = map.Monuments.Where(m => m.Kind == OpenMonumentKind.ReedTower).ToList();
        Assert.Equal(BellGlide.Towers.Count, towers.Count);
        foreach (var t in BellGlide.Towers)
        {
            var m = Assert.Single(towers, m => Math.Abs((m.Box.Min.X + m.Box.Max.X) / 2000.0 - t.X) < 0.01 && Math.Abs((m.Box.Min.Z + m.Box.Max.Z) / 2000.0 - t.Z) < 0.01);
            Assert.Equal(t.Deck + 3, m.Box.Max.Y / 1000.0, 3);
            foreach (double dx in new[] { -BellGlide.HalfDeck + 0.1, 0, BellGlide.HalfDeck - 0.1 })
                foreach (double dz in new[] { -BellGlide.HalfDeck + 0.1, 0, BellGlide.HalfDeck - 0.1 })
                    Assert.Equal(t.Deck, map.Ground.Footing(t.X + dx, t.Z + dz, t.Deck + 1, t.Deck - 1)?.Y ?? double.NaN, 2);
        }
        Assert.Equal(BellGlide.Bells, BellGlide.Warm.Count);
        // The start is on the first deck, facing the second tower
        Assert.Equal(0, BellGlide.DeckUnder(map.Marker(BellGlide.Start)!.Pos));
    }

    [Fact]
    public void SomebodyWhoKnowsTheTowersRingsThemAllInTimeTheSameEveryTime()
    {
        (int Left, OpenPos At, int Falls) Fly()
        {
            var (glide, body) = OnTheFirstTower();
            while (!glide.Over) Tick(glide, body, glide.Autopilot(body.Pos, body));
            Assert.True(glide.Won, $"{glide.Rung} bells of {BellGlide.Bells}, at {body.Pos}, {glide.Falls} falls");
            return (glide.TicksLeft, body.Pos, glide.Falls);
        }
        var once = Fly();
        Assert.Equal(0, once.Falls);
        Assert.True(once.Left >= 25 * OpenClock.TicksPerSecond, $"only {once.Left} ticks to spare");
        Assert.Equal(once, Fly());
    }

    [Fact]
    public void NoTowerIsComeToWithoutTheWarmAir()
    {
        for (int i = 1; i < BellGlide.Towers.Count; i++)
        {
            var (a, b) = (BellGlide.Towers[i - 1], BellGlide.Towers[i]);
            double far = Math.Sqrt((a.X - b.X) * (a.X - b.X) + (a.Z - b.Z) * (a.Z - b.Z)) - 2 * BellGlide.HalfDeck * Math.Sqrt(2);
            // (the best a wing does in still air: its fastest, sinking all the way)
            double sinks = far / BellGlide.Fast * (OpenBody.GlideSink - BellGlide.WingLift);
            Assert.True(sinks > a.Deck - b.Deck, $"tower {i}: {far:0.0} m on, {sinks:0.0} m down in still air for a drop of {a.Deck - b.Deck:0.0}");
        }
    }

    [Fact]
    public void AFallCostsItsTimeAloneAndOnlyTheNextBellCounts()
    {
        var (glide, body) = OnTheFirstTower();
        // Off the edge with the wing shut
        while (glide.Falls == 0 && !glide.Over) Tick(glide, body, new OpenInput(1, 0, Run: true));
        Assert.True(glide.TakeBack);
        Assert.Equal(BellGlide.Towers[0], glide.Last);
        Assert.Equal(1, glide.Next);
        Assert.False(glide.Over);
        // A deck further on rings nothing: it is a fall like any other
        var third = BellGlide.Towers[2];
        var other = new OpenBody(OpenPos.FromMetres(third.X, third.Deck, third.Z));
        for (int i = 0; i <= BellGlide.DownTicks; i++) Tick(glide, other, OpenInput.None);
        Assert.Equal(2, glide.Falls);
        Assert.Equal(1, glide.Next);
        // The next one rings as it is come down on
        var second = BellGlide.Towers[1];
        var there = new OpenBody(OpenPos.FromMetres(second.X, second.Deck, second.Z));
        Tick(glide, there, OpenInput.None);
        Assert.Equal(1, glide.RangNow);
        Assert.Equal(1, glide.Rung);
    }

    [Fact]
    public void AnotherGlideIsUntouchedByTheWing()
    {
        var one = new OpenBody(OpenPos.FromMetres(1400, 40, 500));
        var other = new OpenBody(OpenPos.FromMetres(1400, 40, 500)) { Lift = 2, Carried = 7 };
        (other.Lift, other.Carried) = (0, null);
        for (int i = 0; i < 400; i++)
        {
            var input = new OpenInput(0.7, -0.4, i % 2 == 0, Jump: i == 20);
            one.Step(Land.Value.Ground, input, MovementGrants.Glide);
            other.Step(Land.Value.Ground, input, MovementGrants.Glide);
        }
        Assert.Equal(one.Micrometres, other.Micrometres);
    }

    [Fact]
    public void InTheGameTheGlideIsTheTrialsAloneAndAFallIsTakenBackUp()
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            var map = engine.OpenMapNamed("Carpathia")!;
            game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
            void Frames(int n, ActionFrame? held = null)
            {
                for (int f = 0; f < n; f++)
                {
                    InputManager.Feed(held ?? ActionFrame.None);
                    engine.Update(1f / 60f);
                }
                InputManager.Feed(null);
            }
            game.PlaceOpen(map, BellGlide.Start);
            game.Story.SetVar(BellGlide.Var, BellGlide.Under);
            Frames(3);
            Assert.NotNull(game.Bells);
            Assert.Equal(BellGlide.Grants, game.OpenField!.Grants);
            Assert.False(game.Story.Has(OpenGrants.CarpathiaGlideFlag));
            // Off the edge, and back on the deck a few seconds on
            for (int i = 0; i < 600 && game.Bells!.Falls == 0; i++) Frames(1, ActionFrame.Stick(127, 0));
            Assert.Equal(1, game.Bells!.Falls);
            Frames(60);
            Assert.False(game.BackUpTheTower);
            Assert.Equal(0, BellGlide.DeckUnder(game.OpenField!.Player.Pos));
            // The Menu button gives it up: back before Pavel, with nothing granted
            Frames(1, ActionFrame.Press(GameAction.Menu));
            for (int i = 0; i < 60 && (engine.ScriptRunning || game.OpenField != null); i++) { Frames(1, ActionFrame.Press(GameAction.Confirm)); Frames(20); }
            Assert.Equal("Plaureni_Gym", game.Map.Name);
            Assert.Equal(0, game.Story.Var(BellGlide.Var));
            game.PlaceOpen(map, BellGlide.Start);
            Frames(3);
            Assert.Null(game.Bells);
            Assert.Equal(MovementGrants.None, game.OpenField!.Grants);
        }, region: "Carpathia");
    }
}
