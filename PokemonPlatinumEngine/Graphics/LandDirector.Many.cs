using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>One of several as the camera is told of them: where their place is, whether they stand there, and, grown, where a giant's middle is. Metres.</summary>
internal readonly record struct LandOne(BattleSide Side, int Slot, bool There, OpenVec Spot, LandGiant? Giant, OpenVec Middle, float Tall, float HalfWidth);

/// <summary>Everybody of a battle of several on the land, for its director (plan 50 · IP12).</summary>
internal sealed record LandCrowd(LandRanks Ranks, IReadOnlyList<LandOne> Ones, bool HasPartner, bool HasSecond)
{
    public LandOne? One(BattleSide side, int slot) => Ones.Where(o => o.Side == side && o.Slot == slot).Select(o => (LandOne?)o).FirstOrDefault();
}

/// <summary>
/// The camera among several (plan 50 · IP12; style guide, "Several on a side"). What is filmed is said as ever; whom of several
/// it is of is read here, and the shot is then the one of two alone, along the line between them, with everybody else kept out from before
/// it. At the menu, and where something comes over the whole field, everybody is in the picture.
/// </summary>
internal sealed partial class LandDirector
{
    private readonly OpenVec?[] middles = new OpenVec?[2];

    private OpenVec MiddleOf(BattleSide side, LandGiant giant) => middles[(int)side] ?? LandGiants.MiddleOf(place, side, giant.Back);

    private static int SlotOf(BattleAnimator anim, BattleSide side, Func<CombatantView, bool> who)
    {
        for (int i = 0; i < anim.SlotsOf(side); i++) if (who(anim[side, i])) return i;
        return -1;
    }

    /// <summary>Which place of each side a shot is of.</summary>
    internal static (int Own, int Foe) WhoOf(BattleAnimator anim, LandCrowd crowd, LandSubject subject, EffectCue? cue)
    {
        int own = Math.Max(0, SlotOf(anim, BattleSide.Player, v => v.Present)), foe = Math.Max(0, SlotOf(anim, BattleSide.Enemy, v => v.Present));
        if (cue != null)
        {
            if (cue.FromSide == BattleSide.Player) own = cue.FromSlot; else foe = cue.FromSlot;
            if (cue.ToSide == BattleSide.Player) own = cue.ToSlot; else foe = cue.ToSlot;
            return (own, foe);
        }
        bool Comes(CombatantView v) => v.SendOutAge is >= 0f and < BattleAnimator.SendOutTime - 0.1f;
        bool Falls(CombatantView v) => v is { FaintAge: >= 0f, FaintDelay: <= 0f };
        int of;
        switch (subject)
        {
            case LandSubject.Own:
                if ((of = SlotOf(anim, BattleSide.Player, Falls)) >= 0 || (of = SlotOf(anim, BattleSide.Player, Comes)) >= 0) own = of;
                break;
            case LandSubject.Foe:
                if (anim.Ball is { } thrown) foe = thrown.Slot;
                else if ((of = SlotOf(anim, BattleSide.Enemy, Falls)) >= 0 || (of = SlotOf(anim, BattleSide.Enemy, Comes)) >= 0) foe = of;
                break;
            case LandSubject.Throw or LandSubject.Ball:
                foe = anim.Ball?.Slot ?? foe;
                break;
            case LandSubject.Trainer:
                foe = crowd.HasSecond && (anim.Speaking is { Second: true, LeaveAge: < 0f } || anim.Call is { Side: BattleSide.Enemy, Slot: > 0 }) ? 1 : 0;
                break;
            case LandSubject.Player or LandSubject.Winners:
                own = crowd.HasPartner && anim.Call is { Side: BattleSide.Player, Slot: > 0 } ? 1 : subject == LandSubject.Winners ? own : 0;
                break;
        }
        return (own, foe);
    }

    /// <summary>The frame as it is between two of them: the act under way, if there is one, has its own two.</summary>
    private LandMoment Between(LandCrowd crowd, (int Own, int Foe) two, in LandMoment m)
    {
        LandPair? pair = null;
        BodyAct? latest = null;
        if (!m.Choosing)
            foreach (var one in crowd.Ranks.Pairs)
                if (one.Actor.Staged(m.Anim.Time) is { } act && (latest == null || act.Blow > latest.Blow)) (pair, latest) = (one, act);
        pair ??= crowd.Ranks.Of(two.Own, two.Foe);
        place = pair.Place;
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var who = crowd.One(side, pair.SlotOf(side));
            Giants[(int)side] = who?.Giant;
            middles[(int)side] = who?.Giant != null ? who.Value.Middle : null;
        }
        return m with { Places = pair.Places, Actor = pair.Actor, OwnTall = crowd.One(BattleSide.Player, pair.Own)?.Tall ?? m.OwnTall, FoeTall = crowd.One(BattleSide.Enemy, pair.Foe)?.Tall ?? m.FoeTall };
    }

    private IEnumerable<(LandSubject Who, BattleBody Body)> Crowded(LandCrowd crowd, LandMoment m)
    {
        foreach (var o in crowd.Ones)
        {
            if (!o.There) continue;
            // (one beside whoever is filmed is somebody else, and is not to stand before them)
            bool filmed = (place.Own - o.Spot).Length < 0.05 || (place.Foe - o.Spot).Length < 0.05;
            var who = !filmed ? LandSubject.Act : o.Side == BattleSide.Player ? LandSubject.Own : LandSubject.Foe;
            yield return (who, o.Giant is { } g ? new BattleBody(o.Middle, g.Tall, Math.Max(g.HalfWidth, g.Reach * 0.6)) : new BattleBody(o.Spot, o.Tall, Math.Max(0.2f * o.Tall, o.HalfWidth)));
        }
        yield return (LandSubject.Player, new BattleBody(On(whole.Trainer, whole), PersonTall, PersonWide));
        if (crowd.HasPartner) yield return (LandSubject.Act, new BattleBody(On(whole.Partner, whole), PersonTall, PersonWide));
        if (m.HasTrainer) yield return (LandSubject.Trainer, new BattleBody(On(place.FoeTrainer, whole), PersonTall, PersonWide));
        if (crowd.HasSecond) yield return (LandSubject.Act, new BattleBody(On((place.FoeTrainer - whole.FoeTrainer).Length < 0.05 ? whole.FoeSecond : whole.FoeTrainer, whole), PersonTall, PersonWide));
    }

    // ------------------------------------------------------------------ giants among several

    private (string Of, double Yaw, double Pitch, BattleShot Shot)? crowdMenu;
    private static readonly double[] BehindTwo = { 0.62, 0.8, 0.45, 1.0, -0.62, -0.8, -0.45, 1.25, -1.25 };

    /// <summary>The menu's shot with a giant among several: low and looking up, with all of them in it.</summary>
    private BattleShot MenuOfACrowd(LandCrowd crowd)
    {
        string of = string.Join(",", crowd.Ones.Select(o => $"{o.There}{o.Giant}{o.Tall}"));
        if (crowdMenu is { } kept && kept.Of == of && kept.Yaw == Yaw && kept.Pitch == Pitch) return kept.Shot;
        var points = new List<OpenVec>();
        var seen = new List<OpenVec>();
        var large = new List<OpenVec>();
        foreach (var o in crowd.Ones)
        {
            if (!o.There) continue;
            if (o.Giant is { } g)
            {
                points.AddRange(LandGiants.Points(o.Middle, g.Tall, Math.Max(g.HalfWidth, g.Reach * 0.7)));
                large.Add(o.Middle + new OpenVec(0, g.Tall * 0.45, 0));
                large.Add(o.Middle + new OpenVec(0, g.Tall * 0.8, 0));
                continue;
            }
            points.AddRange(LandGiants.Points(o.Spot, o.Tall, o.Tall * 0.5));
            seen.Add(o.Spot + new OpenVec(0, o.Tall * 0.6, 0));
        }
        points.AddRange(LandGiants.Points(On(whole.Trainer, whole), PersonTall, PersonWide));
        seen.Add(On(whole.Trainer, whole) + new OpenVec(0, 1, 0));
        var filmed = place;
        place = whole;
        bool mine = crowd.Ones.Any(o => o.Side == BattleSide.Player && o.Giant != null);
        // (two giants side by side are seen side by side from further behind, and one behind the other from beside them)
        bool pairs = crowd.Ones.Where(o => o.There && o.Giant != null).GroupBy(o => o.Side).Any(g => g.Count() > 1);
        var ways = (mine ? pairs ? BehindTwo : BesideOnesOwn.Select(a => a * LeftHandOf(BattleSide.Player)) : UpAtTheFoe).Select(a => Turned(whole.Way * -1, a + Yaw));
        var shot = Yaw == 0 && Pitch == 0 ? LandGiants.First(whole, ground, points, ways, seen, large)
            : BattleShots.LetDown(ground, whole.Height, whole.Houses, LandGiants.Frame(points, ways.First(), whole.Height, LandGiants.EyeHigh + Math.Max(0, Pitch) * 20), seen[0]).Shot;
        place = filmed;
        crowdMenu = (of, Yaw, Pitch, shot);
        return shot;
    }

    // ------------------------------------------------------------------ under a giant's Max Move (plan 50 · IP12)

    /// <summary>How long before a Max Move lands the camera is at whoever it lands on, seconds.</summary>
    private const float BeforeItLands = 0.16f;

    // Ways to look from behind whoever it lands on up at the giant, radians off the line
    // (whoever is struck to the left of the picture first: the player's box has its foot on the right, and the foe's its head on the left)
    private static readonly double[] FromBehindTheStruck = { 0.5, 0.3, 0.75, 1.05, -0.5, -0.3, -0.75, -1.05 };
    private (BodyAct Act, BattleShot Shot)? under;

    /// <summary>
    /// A Max Move as it lands, from behind whoever it lands on: they and what comes down on them near the camera, and the giant that
    /// sent it over them. Before that, and where the two are both giants, the shot that holds everybody: null.
    /// </summary>
    private BattleShot? UnderAGiant(BodyAct act, in LandMoment m)
    {
        var struck = act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        if (GiantOn(act.Side) is not { } giant || GiantOn(struck) != null || act.Way == ActWay.Self || MoveDatabase.Get(act.Move)?.Kind is not (MoveKind.MaxMove or MoveKind.GMaxMove)) return null;
        if (m.Anim.Time < act.Blow - BeforeItLands) return null;
        if (under is { } kept && ReferenceEquals(kept.Act, act)) return kept.Shot;
        var at = On(struck == BattleSide.Player ? place.Own : place.Foe, place);
        // (room over them and round them for what comes down)
        var points = LandGiants.Points(at, Math.Max(m.Places.Height(struck, 0), 3.4), 2.2).ToList();
        points.AddRange(LandGiants.Points(MiddleOf(act.Side, giant), giant.Tall * 0.85, giant.HalfWidth * 0.7));
        var away = struck == BattleSide.Enemy ? place.Way : place.Way * -1;
        double left = whole.CameraSide * (struck == BattleSide.Enemy ? -1 : 1);
        var shot = LandGiants.First(whole, ground, points, FromBehindTheStruck.Select(a => Turned(away, a * left)), new[] { at + new OpenVec(0, 1, 0) }, Array.Empty<OpenVec>(), 1.4);
        under = (act, shot);
        return shot;
    }
}
