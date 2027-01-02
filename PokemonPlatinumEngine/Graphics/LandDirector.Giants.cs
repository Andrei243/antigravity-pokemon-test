using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The camera on the land where somebody is a giant or changes (plan 50 · IP11; style guide, "Giants on the land"): low over the
/// grass and looking up, with both the giant and whoever is small in the picture; and the close shots of a Mega Evolution, a
/// Terastallization and whoever is held at a turn's end, which the stage sees well enough from its one place.
/// </summary>
internal sealed partial class LandDirector
{
    /// <summary>Who of the two stands giant, or is growing into one or out of one, by side: told by the picture each frame, as it was worked out once for who stands there.</summary>
    public LandGiant?[] Giants { get; } = new LandGiant?[2];

    private LandGiant? GiantOn(BattleSide side) => Giants[(int)side];
    private bool AnyGiant => Giants[0] != null || Giants[1] != null;

    private (LandGiant? Own, LandGiant? Foe, float OwnTall, float FoeTall, double Yaw, double Pitch)? giantMenuOf;
    private BattleShot giantMenu;
    private ((LandGiant?, LandGiant?, float, float) Of, OpenVec Way)? giantWay;

    // Ways to look at the two from, radians round from straight behind the player's own, on the camera's side of the line (less than nought on the other)
    private static readonly double[] UpAtTheFoe = { 0.34, 0.45, 0.55, 0.2, 0.08, -0.2, -0.34, -0.45, -0.55, 0.7, 0.85, -0.7, -0.85 };
    private static readonly double[] BesideOnesOwn = { 1.25, 1.0, 1.5, 0.75, -1.25, -1.0, -1.5, 1.85, -1.85 };
    // And at one giant alone, off the way it faces
    private static readonly double[] BeforeAGiant = { 0.5, 0.8, 0.25, 1.15, -0.5, -0.8, -1.15, 1.6, -1.6 };

    private OpenVec Turned(OpenVec way, double angle) => way * Math.Cos(angle) + Aside * Math.Sin(angle);

    // The player's box stands at the picture's foot on the right, so what is small is kept to its left: the camera on the left hand of
    // whoever is a giant, its front to the left of the picture and its trainer and its foe before it there
    private double LeftHandOf(BattleSide side) => side == BattleSide.Player ? -place.CameraSide : place.CameraSide;

    /// <summary>The menu's shot: the land's own, or with a giant on either side one that holds both.</summary>
    private BattleShot MenuHere(in LandMoment m)
    {
        if (m.Crowd is { } crowd) return crowd.Ones.Any(o => o.Giant != null) ? MenuOfACrowd(crowd) : MenuNow(m.OwnTall, m.FoeTall);
        if (!AnyGiant) return MenuNow(m.OwnTall, m.FoeTall);
        var (own, foe) = (GiantOn(BattleSide.Player), GiantOn(BattleSide.Enemy));
        var key = (own, foe, m.OwnTall, m.FoeTall, Yaw, Pitch);
        if (giantMenuOf == key) return giantMenu;
        var points = new List<OpenVec>();
        void Add(BattleSide side, OpenVec at, float tall)
        {
            if (GiantOn(side) is { } giant) points.AddRange(LandGiants.Points(LandGiants.MiddleOf(place, side, giant.Back), giant.Tall, Math.Max(giant.HalfWidth, giant.Reach * 0.7)));
            else points.AddRange(LandGiants.Points(On(at, place), tall, tall * 0.5));
        }
        Add(BattleSide.Player, place.Own, m.OwnTall);
        Add(BattleSide.Enemy, place.Foe, m.FoeTall);
        points.AddRange(LandGiants.Points(On(place.Trainer, place), PersonTall, PersonWide));
        var about = BattleShots.TurnedAbout(place.Own, place.Foe);
        // Whoever is small is to be seen, and not only to be in the picture
        var seen = new List<OpenVec> { On(place.Trainer, place) + new OpenVec(0, 1, 0) };
        if (own == null) seen.Insert(0, On(place.Own, place) + new OpenVec(0, m.OwnTall * 0.6, 0));
        if (foe == null) seen.Insert(0, On(place.Foe, place) + new OpenVec(0, m.FoeTall * 0.6, 0));
        var large = new List<OpenVec>();
        foreach (var (side, giant) in new[] { (BattleSide.Player, own), (BattleSide.Enemy, foe) }) if (giant is { } there) large.AddRange(Bulk(side, there));
        BattleShot Found() => LandGiants.First(place, ground, points, (own == null ? UpAtTheFoe : BesideOnesOwn.Select(a => a * LeftHandOf(BattleSide.Player))).Select(a => Turned(place.Way * -1, a)), seen, large);
        BattleShot shot;
        if (Yaw == 0 && Pitch == 0) shot = Found();
        else
        {
            // Turned by the player's hand it goes round all of them and frames them afresh from there: round the two places alone a
            // giant well behind its own would be swung out of the picture
            var of = (own, foe, m.OwnTall, m.FoeTall);
            if (giantWay is not { } kept || kept.Of != of)
                giantWay = kept = (of, ((Found().Eye - new OpenVec(points.Average(p => p.X), 0, points.Average(p => p.Z))) with { Y = 0 }).Normalized());
            double c = Math.Cos(Yaw), d = Math.Sin(Yaw);
            var from = new OpenVec(kept.Way.X * c + kept.Way.Z * d, 0, kept.Way.Z * c - kept.Way.X * d);
            shot = BattleShots.LetDown(ground, place.Height, place.Houses, LandGiants.Frame(points, from, place.Height, LandGiants.EyeHigh + Math.Max(0, Pitch) * 20), seen[0]).Shot;
        }
        (giantMenuOf, giantMenu) = (key, shot);
        return shot;
    }

    // Its belly and its head
    private IEnumerable<OpenVec> Bulk(BattleSide side, LandGiant giant)
    {
        var feet = MiddleOf(side, giant);
        yield return feet + new OpenVec(0, giant.Tall * 0.45, 0);
        yield return feet + new OpenVec(0, giant.Tall * 0.8, 0);
        foreach (double off in new[] { -0.7, 0.7 }) yield return feet + new OpenVec(0, giant.Tall * 0.5, 0) + Aside * (off * giant.HalfWidth) + place.Way * (off * giant.Reach);
    }

    /// <summary>A giant alone, from before it and low; its trainer at its feet where it is growing.</summary>
    private BattleShot OfAGiant(BattleSide side, LandGiant giant, ShotKind kind)
    {
        bool own = side == BattleSide.Player;
        var feet = MiddleOf(side, giant);
        var points = LandGiants.Points(feet, giant.Tall, Math.Max(giant.HalfWidth, giant.Reach * 0.7)).ToList();
        if (kind == ShotKind.Giant) points.AddRange(LandGiants.Points(On(own ? place.Trainer : place.FoeTrainer, place), PersonTall, PersonWide));
        var front = On(own ? place.Own : place.Foe, place);
        return LandGiants.First(place, ground, points, BeforeAGiant.Select(a => Turned(own ? place.Way : place.Way * -1, a * LeftHandOf(side))), new[] { front + new OpenVec(0, 1.6, 0) }, Bulk(side, giant).ToList(), 1.2);
    }

    /// <summary>How tall a side is for a shot's sake: a giant as tall as it will be, or its shot would be looked for again every frame it grows.</summary>
    private float TallFor(BattleSide side, in LandMoment m) => GiantOn(side) is { } giant ? giant.Tall : m.Places.Height(side, 0);

    /// <summary>A giant as somebody who may stand before the camera.</summary>
    private BattleBody? GiantBody(BattleSide side) =>
        GiantOn(side) is { } g ? new BattleBody(MiddleOf(side, g), g.Tall, Math.Max(g.HalfWidth, g.Reach * 0.6)) : null;

    /// <summary>
    /// What changes somebody or has hold of them as its line is read, which the stage films from its one place: seen close here,
    /// where from behind the player's Pokémon it is seven metres off or half under the box. Null for nothing of the kind.
    /// </summary>
    private static (ShotKind, LandSubject, EffectCue?)? Changing(BattleAnimator anim)
    {
        for (int i = anim.Cues.Count - 1; i >= 0; i--)
        {
            var c = anim.Cues[i];
            bool held = c.Kind == CueKind.Moment && HeldBy(c.Moment) != null;
            if (!held && c.Kind is not (CueKind.Mega or CueKind.UltraBurst or CueKind.Tera) || c.Age > c.Length - 0.1f) continue;
            return (ShotKind.Self, c.ToSide == BattleSide.Player ? LandSubject.Own : LandSubject.Foe, c);
        }
        return null;
    }

    /// <summary>The move whose hold bites at a turn's end, by its moment; null for a moment that is no hold.</summary>
    public static string? HeldBy(BattleMoment moment) => moment switch
    {
        BattleMoment.Bind => "Bind", BattleMoment.Wrap => "Wrap", BattleMoment.FireSpin => "Fire Spin", BattleMoment.MagmaStorm => "Magma Storm",
        BattleMoment.Clamp => "Clamp", BattleMoment.Whirlpool => "Whirlpool", BattleMoment.SandTomb => "Sand Tomb", _ => null
    };
}
