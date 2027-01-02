using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using Raylib_cs;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 50 · IP12: several on a side in a battle on the land, GPU-free on floors built of boxes: where they stand
/// (<see cref="BattleRows"/>, <see cref="BattleGround"/>), the menu's shot of them all, a move between two of them
/// (<see cref="LandPair"/>, <see cref="LandRanks"/>, <see cref="BattleActor.Echoes"/>) and who only looks on
/// (<see cref="LandOnlookers"/>). One against one is held to what it was.
/// </summary>
public class LandManyTests
{
    private static OpenMap Floor(params OpenBox[] more)
    {
        var map = new OpenMap("ManyFloor", "Test");
        map.Add(OpenBox.Metres("floor", -80, -1, -80, 80, 0, 80));
        foreach (var box in more) map.Add(box);
        return map;
    }

    private static BattleAsk Asked(double[]? own, double[]? foe) =>
        new(OpenPos.FromMetres(0, 0, 0), OpenPos.FromMetres(0, 0, 1), own?.Max() ?? 1, foe?.Max() ?? 1) { OwnRow = own, FoeRow = foe };

    private static BattlePlace Found(OpenMap map, BattleAsk ask)
    {
        var search = BattleGround.Find(map, ask);
        Assert.True(search.Place != null, $"no place: {search.Fault}");
        return search.Place!;
    }

    public static IEnumerable<object[]> Sides() => new[]
    {
        new object[] { new[] { 1.0, 1.0 }, new[] { 1.0, 1.0 } }, new object[] { new[] { 0.3, 2.5 }, new[] { 5.0, 0.6 } }, new object[] { new[] { 1.0 }, new[] { 0.5, 0.5, 0.5, 0.5, 0.5 } },
        new object[] { new[] { 1.0, 2.1, 1.2, 2.0 }, new[] { 2.1 } }, new object[] { new[] { 1.0, 1.5, 0.8 }, new[] { 1.0, 1.5, 0.8 } }
    };

    /// <summary>Nobody of a row stands in another's room, the first of each side on the side its box is, and no row is wider than it may be.</summary>
    [Theory]
    [MemberData(nameof(Sides))]
    public void EverybodyOfARowHasRoom(double[] own, double[] foe)
    {
        foreach (var (row, player) in new[] { (own, true), (foe, false) })
        {
            var at = BattleRows.Of(row, player);
            Assert.Equal(row.Length, at.Count);
            if (row.Length == 1) { Assert.Equal((0.0, 0.0), at[0]); continue; }
            Assert.Equal(player ? -1 : 1, Math.Sign(at[0].Right));
            Assert.Equal(0, at[0].Right + at[^1].Right, 6);
            Assert.InRange(Math.Abs(at[0].Right - at[^1].Right), 0, BattleRows.Widest + 1e-6);
            for (int i = 1; i < at.Count; i++) Assert.True(Math.Abs(at[i].Right - at[i - 1].Right) > 1.0, $"{i - 1} and {i} are {Math.Abs(at[i].Right - at[i - 1].Right):0.00} m apart");
            Assert.All(at, p => Assert.True(p.Back >= 0));
        }
        // One that calls stays where it was met, and whoever comes stands beside it
        Assert.Equal(0.0, BattleRows.Of(new[] { 1.0, 1.0 }, false, calls: true)[0].Right);
    }

    /// <summary>The place has a spot on the ground for everybody, the same twice, and one against one is asked to the bit as it was.</summary>
    [Theory]
    [MemberData(nameof(Sides))]
    public void ThePlaceHasASpotForEverybody(double[] own, double[] foe)
    {
        var map = Floor();
        var ask = Asked(own, foe);
        var (place, again) = (Found(map, ask), Found(map, ask));
        Assert.Equal(own.Length, place.Owns.Count);
        Assert.Equal(foe.Length, place.Foes.Count);
        Assert.Equal(place.Owns, again.Owns);
        Assert.Equal(place.Foes, again.Foes);
        Assert.True(place.Many);
        foreach (var at in place.Owns.Concat(place.Foes).Append(place.Trainer))
            Assert.Equal(0, at.Y, 6);
        var ((mx, mz), (x, z)) = ((place.Owns.Average(p => p.X), place.Owns.Average(p => p.Z)), (place.Foe.X, place.Foe.Z));
        Assert.True(Math.Sqrt((mx - x) * (mx - x) + (mz - z) * (mz - z)) > 5);

        var alone = Found(map, Asked(null, null));
        var asked = Found(map, new BattleAsk(OpenPos.FromMetres(0, 0, 0), OpenPos.FromMetres(0, 0, 1), 1, 1));
        Assert.Equal((asked.Own, asked.Foe, asked.Trainer, asked.HalfWidth, asked.Cost), (alone.Own, alone.Foe, alone.Trainer, alone.HalfWidth, alone.Cost));
        Assert.False(alone.Many);
    }

    [Fact]
    public void AWallInARowsRoomSlidesItAndAPartnerNeedsSomewhereToStand()
    {
        var map = Floor(OpenBox.Metres("wall", 2, 0, -20, 3, 3, 20));
        Assert.Equal(0, Found(map, new BattleAsk(OpenPos.FromMetres(0, 0, 0), OpenPos.FromMetres(0, 0, 1), 0.5, 0.5)).Slid);
        var place = Found(map, Asked(new[] { 2.0, 2.0 }, new[] { 2.0, 2.0 }) with { OwnHasPartner = true, FoeHasTrainer = true, FoeHasSecond = true });
        Assert.True(place.Slid > 0 || place.Turned > 0);
        foreach (var at in place.Owns.Concat(place.Foes).Concat(new[] { place.Trainer, place.Partner, place.FoeTrainer, place.FoeSecond })) Assert.False(at.X is > 2 and < 3, $"{at} is in the wall");
        Assert.True((place.Trainer - place.Partner).Length > 2);
        Assert.True((place.FoeTrainer - place.FoeSecond).Length > 1);
    }

    /// <summary>At the menu everybody is in the picture, over the message box and past the boxes.</summary>
    [Theory]
    [MemberData(nameof(Sides))]
    public void TheMenusShotHasEverybodyInIt(double[] own, double[] foe)
    {
        var map = Floor();
        var place = Found(map, Asked(own, foe));
        var shot = BattleShots.MenuAt(place, map.Ground, own.Max(), foe.Max());
        Assert.True(shot.Eye.Y > 0.4);
        var ahead = Vector3.Normalize(V(shot.Target) - V(shot.Eye));
        var right = Vector3.Normalize(Vector3.Cross(ahead, Vector3.UnitY));
        var up = Vector3.Cross(right, ahead);
        float half = MathF.Tan((float)shot.Lens * MathF.PI / 360f);
        void Seen(OpenVec feet, double tall, string who)
        {
            foreach (double high in new[] { 0, BattleAsk.InField(tall) })
            {
                var to = V(feet) + Vector3.UnitY * (float)high - V(shot.Eye);
                float depth = Vector3.Dot(to, ahead), x = Vector3.Dot(to, right) / depth / (half * 16 / 9), y = Vector3.Dot(to, up) / depth / half;
                Assert.True(depth > 1 && MathF.Abs(x) < 0.9f && y is > -0.62f and < 0.75f, $"{who} at {high:0.0} m: ({x:0.00}, {y:0.00}), {depth:0.0} m off");
            }
        }
        for (int i = 0; i < own.Length; i++) Seen(place.Owns[i], own[i], $"the player's {i}");
        for (int i = 0; i < foe.Length; i++) Seen(place.Foes[i], foe[i], $"the foe {i}");
        static Vector3 V(OpenVec v) => new((float)v.X, (float)v.Y, (float)v.Z);
    }

    private static BattleLand Land(OpenMap map, BattlePlace place) => new(place, map.Ground, PokemonPlatinumEngine.Overworld.FieldWeather.Clear);

    /// <summary>A move between two of several is the move between two alone along their own line: it arrives, goes smoothly, and brings its user home.</summary>
    [Fact]
    public void AMoveGoesBetweenTheTwoItIsOf()
    {
        var map = Floor();
        var land = Land(map, Found(map, Asked(new[] { 1.0, 1.5 }, new[] { 1.2, 2.0 })));
        foreach (var (from, to) in new[] { (0, 0), (0, 1), (1, 0), (1, 1) })
            foreach (string move in new[] { "Tackle", "Body Slam", "Flamethrower", "Rock Slide", "Dig" })
            {
                land.Ranks.Of(from, to).Actor.Clear(BattleSide.Player);
                float time = 50f * (from * 2 + to + 1) + move.Length;
                var shown = new MoveShown(move, PokemonType.Normal, MoveDatabase.Get(move)!.Category, new Place(BattleSide.Player, from), new Place(BattleSide.Enemy, to), false, false, false, false);
                float lead = land.Begin(new[] { shown }, time, p => 1f, null, _ => false, 1, out var act);
                Assert.NotNull(act);
                var pair = land.Ranks.Of(from, to);
                Assert.Same(act, pair.Actor.LastBegun);
                Assert.Equal(act!.Blow - BattleAnimator.ImpactTime - time, lead, 4);
                Assert.Null(LandChecks.Arrives(pair.Actor, act));
                Assert.Null(LandChecks.GoesSmoothly(pair.Actor, BattleSide.Player, act.Start, act.Home + 0.05f));
                // Its own two ends are the two's spots on the land
                Assert.True(Vector3.Distance(pair.Frame.World(pair.Frame.Feet(BattleSide.Player)), land.Ranks.Spot(BattleSide.Player, from)) < 0.02f);
                Assert.True(Vector3.Distance(pair.Frame.World(pair.Frame.Feet(BattleSide.Enemy)), land.Ranks.Spot(BattleSide.Enemy, to)) < 0.02f);
            }
    }

    /// <summary>A move on several strikes all of them at one moment, and its user acts once.</summary>
    [Fact]
    public void AMoveOnSeveralStrikesThemTogether()
    {
        var map = Floor();
        var land = Land(map, Found(map, Asked(null, new[] { 0.6, 0.6, 0.6, 0.6, 0.6 })));
        var shown = Enumerable.Range(0, 5).Select(i => new MoveShown("Rock Slide", PokemonType.Rock, MoveCategory.Physical, new Place(BattleSide.Player, 0), new Place(BattleSide.Enemy, i), i == 3, false, false, false)).ToList();
        land.Begin(shown, 10f, p => 0.6f, null, _ => false, 1, out var act);
        Assert.NotNull(act);
        Assert.Single(land.Ranks.Pairs, p => p.Actor.ActOf(BattleSide.Player, act!.Blow) != null);
        for (int i = 0; i < 5; i++)
        {
            var actor = land.Ranks.Of(0, i).Actor;
            if (i > 0) Assert.Equal(act!.Blow, actor.EchoOf(BattleSide.Player, act.Blow)!.Blow);
            Assert.Equal(i != 3, actor.StirredAt(BattleSide.Enemy, act!.Blow + 0.05f) >= 0f);
        }
    }

    /// <summary>Whoever sets off waits for another's blow to have landed, and for its target to be home from what it did to somebody else; never more than so long.</summary>
    [Fact]
    public void NobodySetsOffBeforeTheLastBlowHasLanded()
    {
        var map = Floor();
        var land = Land(map, Found(map, Asked(new[] { 1.0, 1.0 }, new[] { 1.0, 1.0 })));
        MoveShown Shown(BattleSide side, int from, int to) => new("Tackle", PokemonType.Normal, MoveCategory.Physical, new Place(side, from), new Place(side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player, to), false, false, false, false);
        land.Begin(new[] { Shown(BattleSide.Player, 0, 0) }, 5f, _ => 1f, null, _ => false, 1, out var first);
        land.Begin(new[] { Shown(BattleSide.Enemy, 1, 1) }, first!.Blow, _ => 1f, null, _ => false, 1, out var second);
        Assert.InRange(second!.Start, first.Blow + 0.25f, first.Blow + BattleActor.MostWait + 0.01f);
    }

    /// <summary>Whoever stands in a battle's way draws back to its edge and looks at it; whoever is far off or holds still for a scene is left alone; nobody is moved before it or after it.</summary>
    [Fact]
    public void OnlookersDrawBackAndLook()
    {
        var map = Floor();
        var place = Found(map, new BattleAsk(OpenPos.FromMetres(0, 0, 0), OpenPos.FromMetres(0, 0, 1), 1, 1));
        var kept = new LandOnlookers.Kept();
        var middle = new Vector3((float)place.Middle.X, 0, (float)place.Middle.Z);
        OpenFigure At(string key, Vector3 feet) => new(OpenFigureKind.Pokemon, key, "Lechonk", feet, 0.3f, Exclaiming: true, Height: 0.5f);
        for (int i = 0; i < 24; i++)
        {
            var was = At("wild:" + i, middle + new Vector3(MathF.Cos(i) * 0.15f * i, 0, MathF.Sin(i) * 0.25f * i));
            var before = LandOnlookers.Look(place, was, 0f, map.Ground, kept)!.Value;
            Assert.Equal(was.Feet, before.Feet);
            Assert.Equal(was.Yaw, before.Yaw, 4);
            var now = LandOnlookers.Look(place, was, 1f, map.Ground, kept)!.Value;
            Assert.False(LandOnlookers.IsInTheWay(place, now.Feet.X, now.Feet.Z), $"{i} stands at {now.Feet}");
            Assert.False(now.Exclaiming);
            var to = Vector3.Normalize(middle - now.Feet);
            Assert.True(Vector3.Dot(to, new Vector3(MathF.Sin(now.Yaw), 0, MathF.Cos(now.Yaw))) > 0.99f);
            Assert.Equal(now.Feet, LandOnlookers.Look(place, was, 1f, map.Ground, kept)!.Value.Feet);
        }
        var far = At("wild:far", middle + new Vector3(60, 0, 0));
        Assert.Equal(far with { Exclaiming = false }, LandOnlookers.Look(place, far, 1f, map.Ground, kept));
        // Somebody of the map who stands for good is turned and never moved
        var clerk = new OpenFigure(OpenFigureKind.Person, "person:clerk", "CLERK", middle + new Vector3(1, 0, 0), 0f);
        Assert.Equal(clerk.Feet, LandOnlookers.Look(place, clerk, 1f, map.Ground, kept)!.Value.Feet);
    }

    /// <summary>Under a giant's Max Move the camera is behind whoever it lands on, who is to the left of the picture with the giant over them.</summary>
    [Fact]
    public void AMaxMoveIsSeenLandingFromBehindWhoeverItLandsOn()
    {
        var map = Floor();
        var place = Found(map, new BattleAsk(OpenPos.FromMetres(0, 0, 0), OpenPos.FromMetres(0, 0, 1), 1, 1));
        var land = Land(map, place);
        var anim = new BattleAnimator();
        var (mine, theirs) = (new Pokemon(PokemonDatabase.Get("Shinx")!, 20, new Random(3)), new Pokemon(PokemonDatabase.Get("Bidoof")!, 20, new Random(4)));
        anim.Appear(BattleSide.Player, mine);
        anim.Appear(BattleSide.Enemy, theirs);
        for (float t = 0; t < 4f; t += 1 / 60f) anim.Update(1 / 60f, mine, theirs);
        var places = new FxPlaces();
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) for (int i = 0; i < BattleAnimator.MostSlots; i++) places.Set(side, i, land.Frame.Feet(side), 1f, 0.35f);
        land.Director.Giants[(int)BattleSide.Player] = LandGiants.Of(1f, 13f, 0.3f, 0.4f);
        land.Actor.Begin(new MoveShown("Max Strike", PokemonType.Normal, MoveCategory.Physical, new Place(BattleSide.Player, 0), new Place(BattleSide.Enemy, 0), false, false, false, false), anim.Time, 1f, 1f);
        var act = land.Actor.LastBegun!;
        while (anim.Time < act.Blow) anim.Update(1 / 60f, mine, theirs);
        var shot = land.Director.Update(new LandMoment(anim, places, 1f, 1f, false, false, 1 / 60f, land.Actor));
        Assert.Equal(LandSubject.Act, land.Director.Subject);
        double Along(OpenVec p) => (p.X - place.Own.X) * place.Way.X + (p.Z - place.Own.Z) * place.Way.Z;
        Assert.True(Along(shot.Eye) > place.Length, $"the camera is {Along(shot.Eye):0.0} m along a line of {place.Length:0.0}");
    }
}
