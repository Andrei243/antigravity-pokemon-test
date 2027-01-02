using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP11: what lasts in a battle on the land (<see cref="LandField"/>) and the giants there
/// (<see cref="LandGiants"/>, the director's shots of them), on floors built of boxes with no window.
/// </summary>
public class LandLastTests
{
    private static readonly BattleFrame Frame = new(new Vector3(0, 0, -3.5f), new Vector3(0, 0, 3.5f), (_, _) => 0f);
    private static readonly LandStanding Own = new(Frame.Feet(BattleSide.Player), 1f, 0.5f), Foe = new(Frame.Feet(BattleSide.Enemy), 1.4f, 0.7f);

    private static FxList Drawn(FieldLook look, float time)
    {
        var fx = new FxList();
        LandField.Emit(look, time, Own, Foe, fx);
        return fx;
    }

    private static List<LandRelic> Relics(FieldLook look, float time)
    {
        var into = new List<LandRelic>();
        LandField.Solids(look, time, Own, Foe, Frame, into);
        return into;
    }

    /// <summary>Everything a side or the field can have is seen there, within its cap, the same twice, and gone once it is over.</summary>
    [Fact]
    public void EverythingThatLiesThereIsSeenAndGoes()
    {
        void Holds(string what, Action<FieldLook, bool> set)
        {
            var look = new FieldLook();
            set(look, true);
            look.Advance(1.5f);
            int most = 0;
            for (float time = 0f; time < 6f; time += 0.19f)
            {
                var fx = Drawn(look, time);
                most = Math.Max(most, fx.Count + Relics(look, time).Count);
                Assert.InRange(fx.Count, 0, LandField.MostOfOne);
                Assert.Equal(0f, fx.Flash);
                Assert.Equal(0f, fx.Shake);
                foreach (var q in fx.Quads) Assert.True(float.IsFinite(q.Center.X + q.Center.Y + q.Center.Z) && q.Center.Y > BattleFrame.Floor - 0.5f, $"{what}: a {q.Shape} at {q.Center}");
                Assert.Equal(fx.Quads.Select(q => (q.Center, q.Size)), Drawn(look, time).Quads.Select(q => (q.Center, q.Size)));
            }
            Assert.True(most >= 4, $"{what}: {most} pieces");
            set(look, false);
            look.Advance(BattleAnimator.FieldFadeTime + 0.1f);
            Assert.Equal(0, Drawn(look, 1f).Count + Relics(look, 1f).Count);
        }
        foreach (var kind in Enum.GetValues<SideCondition>()) Holds(kind.ToString(), (look, up) => look.Set(BattleSide.Player, kind, up ? 1 : 0));
        foreach (var kind in Enum.GetValues<FieldCondition>()) Holds(kind.ToString(), (look, up) => look.Set(kind, up));
        foreach (var kind in Enum.GetValues<PlaceCondition>())
        {
            var look = new FieldLook();
            look.Set(new Place(BattleSide.Enemy, 0), kind, true);
            look.Advance(1.5f);
            Assert.True(Drawn(look, 1f).Count >= 3);
        }
    }

    /// <summary>Each layer of Spikes is as many caltrops again, lying on the land and about the side that has them.</summary>
    [Fact]
    public void ALayerOfSpikesIsNineCaltropsMore()
    {
        for (int layers = 1; layers <= 3; layers++)
        {
            var look = new FieldLook();
            look.Set(BattleSide.Enemy, SideCondition.Spikes, layers);
            look.Advance(2f);
            var lie = Relics(look, 3f);
            Assert.Equal(layers * LandField.PerLayer, lie.Count);
            Assert.All(lie, c => Assert.InRange(c.At.Y, 0f, 0.3f));
            Assert.All(lie, c => Assert.True(Vector3.Distance(c.At with { Y = 0 }, Frame.Foe) < 4.2f));
        }
    }

    /// <summary>A weather on the ground about the two: none of it with no share of it left, and it holds its cap.</summary>
    [Fact]
    public void AWeatherOnTheGroundGoesWithItsShare()
    {
        foreach (var weather in Enum.GetValues<BattleWeather>())
        {
            var fx = new FxList();
            LandField.Weather(weather, 0f, 1f, 7f, fx);
            Assert.Equal(0, fx.Count);
            LandField.Weather(weather, 1f, 1f, 7f, fx);
            Assert.InRange(fx.Count, 0, LandField.MostOfOne);
        }
    }

    // ------------------------------------------------------------------ giants

    private static OpenMap Floor(params OpenBox[] more)
    {
        var map = new OpenMap("GiantFloor", "Test");
        map.Add(OpenBox.Metres("floor", -120, -1, -120, 120, 0, 120));
        foreach (var box in more) map.Add(box);
        return map;
    }

    private static BattlePlace PlaceOn(OpenMap map, bool grows = false) =>
        BattleGround.Find(map, new BattleAsk(OpenPos.FromMetres(0, 0, 0), OpenPos.FromMetres(0, 0, 1), 1, 1) { OwnMayGrow = grows, FoeMayGrow = grows }).Place!;

    [Fact]
    public void AGiantIsTwelveToEighteenMetresAndStandsBackFromItsTrainer()
    {
        Assert.Equal(12f, LandGiants.TallOf(0.6f));
        Assert.Equal(18f, LandGiants.TallOf(5f));
        var map = Floor();
        var place = PlaceOn(map);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var giant = LandGiants.Fit(place, map.Ground, side, 1f, 0.3f, 0.5f);
            Assert.Equal(LandGiants.TallOf(1f), giant.Tall);
            var middle = LandGiants.MiddleOf(place, side, giant.Back);
            var (own, other) = side == BattleSide.Player ? (place.Own, place.Foe) : (place.Foe, place.Own);
            // Its front is behind its own place, and behind the trainer's half step
            Assert.True((middle - other).Length - giant.Reach > (own - other).Length + LandGiants.BehindItsTrainer);
        }
    }

    /// <summary>Where a wall stands in the room it wants it is smaller, and the finder asked for a giant turns the line away from it.</summary>
    [Fact]
    public void AGiantIsAsTallAsThereIsRoomFor()
    {
        var map = Floor(OpenBox.Metres("wall", -60, 0, -14, 60, 30, -12));
        var place = PlaceOn(map);
        Assert.True(LandGiants.Fit(place, map.Ground, BattleSide.Player, 1f, 0.3f, 0.5f).Tall < LandGiants.TallOf(1f));
        var asked = PlaceOn(map, grows: true);
        Assert.Equal(LandGiants.TallOf(1f), LandGiants.Fit(asked, map.Ground, BattleSide.Player, 1f, 0.3f, 0.5f).Tall);
        Assert.Equal(LandGiants.TallOf(1f), LandGiants.Fit(asked, map.Ground, BattleSide.Enemy, 1f, 0.3f, 0.5f).Tall);
    }

    /// <summary>Nobody who may grow is asked for by every battle there was before: its place is the one it had.</summary>
    [Fact]
    public void ABattleWithNoBandStandsWhereItDid()
    {
        var map = Floor();
        var (with, without) = (PlaceOn(map, grows: true), PlaceOn(map));
        Assert.Equal(without.Own, with.Own);
        Assert.Equal(without.Foe, with.Foe);
    }

    /// <summary>The growth goes by the stage's own moments: its own size, then a giant, and back.</summary>
    [Fact]
    public void AGrowthIsTheStagesOwnEase()
    {
        var v = new CombatantView();
        Assert.Equal(0f, LandGiants.Grown(v, true), 4);
        v.Dynamaxed = true;
        Assert.Equal(1f, LandGiants.Grown(v, true), 4);
        Assert.Equal(1f, LandGiants.Grown(v, false), 4);
        v.GiantAge = BattleAnimator.DynamaxGrowStart;
        Assert.Equal(0f, LandGiants.Grown(v, true), 3);
    }

    /// <summary>The shot of a giant holds its feet and its head between the boxes and the top, and nobody's side is cut off.</summary>
    [Fact]
    public void TheShotOfAGiantHoldsAllOfIt()
    {
        var points = LandGiants.Points(new OpenVec(0, 0, -12), 14, 5).Concat(LandGiants.Points(new OpenVec(0, 0, 3.5), 1, 0.5)).ToList();
        foreach (double angle in new[] { 0.3, 1.0, 1.5, 2.4 })
        {
            var shot = LandGiants.Frame(points, new OpenVec(Math.Sin(angle), 0, Math.Cos(angle)), (_, _) => 0);
            var look = (shot.Target - shot.Eye).Normalized();
            var right = OpenVec.Cross(look, new OpenVec(0, 1, 0)).Normalized();
            var up = OpenVec.Cross(right, look);
            double half = Math.Tan(shot.Lens * Math.PI / 360);
            foreach (var p in points)
            {
                var way = p - shot.Eye;
                double far = OpenVec.Dot(way, look);
                Assert.True(far > 0);
                Assert.InRange(OpenVec.Dot(way, up) / far / half, LandGiants.Foot - 0.08, 1);
                Assert.InRange(OpenVec.Dot(way, right) / far / half / (16.0 / 9), -1, 1);
            }
        }
    }

    /// <summary>Whoever strikes a giant goes on to its feet, and the line waits no longer for it.</summary>
    [Fact]
    public void ARunnerGoesOnToAGiantsFeetInTheSameTime()
    {
        (float Lead, float Contact) Runs(float beyond)
        {
            var actor = new BattleActor(Frame);
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) actor.Measure(side, ActorSize.Typical(1f));
            actor.Beyond[(int)BattleSide.Enemy] = beyond;
            float lead = actor.Begin(new MoveShown("Tackle", PokemonType.Normal, MoveCategory.Physical, new Place(BattleSide.Player, 0), new Place(BattleSide.Enemy, 0), false, false, false, false), 0f, 1f, 1f);
            return (lead, actor.LastBegun!.Contact);
        }
        var (lead, contact) = Runs(0f);
        var (giants, further) = Runs(4f);
        Assert.Equal(lead, giants);
        Assert.Equal(contact + 4f, further, 3);
    }

    /// <summary>Every hold that bites at a turn's end names a move there is, and no other moment does.</summary>
    [Fact]
    public void EveryHoldNamesItsMove()
    {
        foreach (var moment in Enum.GetValues<BattleMoment>())
            if (LandDirector.HeldBy(moment) is { } move) Assert.NotNull(MoveDatabase.Get(move));
        Assert.Null(LandDirector.HeldBy(BattleMoment.Poisoned));
    }

    /// <summary>A Mega Evolution is seen close on the land, and at the menu the camera is the menu's.</summary>
    [Fact]
    public void WhoChangesIsSeenClose()
    {
        var anim = new BattleAnimator();
        anim.Cue(new EffectCue { Kind = CueKind.Mega, Move = "Transform", FromSide = BattleSide.Player, ToSide = BattleSide.Player });
        Assert.Equal(LandSubject.Own, LandDirector.What(anim, new FxPlaces(), false, false, true).Subject);
        Assert.Equal(LandSubject.Menu, LandDirector.What(anim, new FxPlaces(), true, false, true).Subject);
    }
}
