using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a shot of a battle on the land is of.</summary>
internal enum LandSubject
{
    /// <summary>The whole line from behind the player's Pokémon: the menu's shot, which the player may turn.</summary>
    Menu,
    Own, Foe,
    /// <summary>The player, the foe's trainer, and the player beside their Pokémon.</summary>
    Player, Trainer, Winners,
    /// <summary>From behind the player as they throw, and a ball lying before the foe's place.</summary>
    Throw, Ball,
    /// <summary>A move under way: whoever goes to its foe over the land, or the whole line where something comes over it (plan 50 · IP4).</summary>
    Act
}

/// <summary>A frame of a battle on the land as its director is told of it: who stands there and how big, and whether the player is choosing.</summary>
/// <param name="Actor">The bodies that really move, whose way the camera goes with (plan 50 · IP4); null for none.</param>
/// <param name="OwnTall">How tall the two are drawn, giant or not, for the menu's shot.</param>
internal readonly record struct LandMoment(BattleAnimator Anim, FxPlaces Places, float OwnTall, float FoeTall, bool Choosing, bool HasTrainer, float Seconds, BattleActor? Actor = null)
{
    /// <summary>Everybody of a battle of several (plan 50 · IP12); null for one against one.</summary>
    public LandCrowd? Crowd { get; init; }
}

/// <summary>
/// The camera of a battle on the land (plan 50 · IP3; style guide, "A battle on the land"). <b>What</b> is filmed, and when,
/// is the stage's own director's (<see cref="BattleCamera.Direct"/>, as Classic films it): the attacker and the cut to its
/// target, a critical hit's punch-in, a send-out, a ball, a faint, a trainer's line. <b>From where</b> is the land's: a few
/// ways round whoever it is, in the order they are liked, each let down onto the land, and the first that has room with
/// nobody before them is taken (<see cref="BattleShots.First"/>); where none has, the menu's. The camera keeps to one side
/// of the line wherever it can, so nobody changes hands from one shot to the next. GPU-free: a function of what it is told.
/// </summary>
internal sealed partial class LandDirector(BattlePlace whole, OpenGround ground)
{
    // The line that is filmed: the battle's, or of several the one between the two a shot is of (plan 50 · IP12)
    private BattlePlace place = whole;

    /// <summary>How tall a person stands for a shot's sake, and how far out from their middle, metres.</summary>
    public const double PersonTall = 1.65, PersonWide = 0.3;

    /// <summary>How near a camera's move may go by somebody before it is a cut instead, metres; the furthest it is moved at all; and the furthest it is moved to an attacker, whose shot is over in a quarter of a second.</summary>
    public const double MoveClear = 0.6, MostMove = 5, MostToAnAttacker = 1.2;

    /// <summary>How quickly the menu's camera comes back from where the player turned it, once they have chosen, a second.</summary>
    private const double TurnsBack = 7;

    // The ways round somebody, radians off the way to the other, on the camera's own side of the line; less than nought on its other side
    private static readonly double[] FoeWays = { 0.42, 0.75, 1.1, 0.2, 1.5, -0.42, -0.75, -1.1 };
    private static readonly double[] OwnBehind = { Math.PI - 0.85, Math.PI - 0.5, Math.PI - 1.25, 1.3, -(Math.PI - 0.85), -(Math.PI - 1.25) };
    private static readonly double[] OwnBefore = { 0.95, 1.35, 0.6, 1.7, -0.95, -1.35, Math.PI - 0.85 };
    private static readonly double[] PersonBefore = { 0.5, 0.2, 0.9, -0.3, -0.7, 1.3 };

    /// <summary>What is filmed now, by the stage's name for it, and of whom.</summary>
    public ShotKind Kind { get; private set; } = ShotKind.Intro;
    public LandSubject Subject { get; private set; }

    /// <summary>The camera as it stands, moved toward <see cref="Wanted"/> or cut to it.</summary>
    public BattleShot Current { get; private set; }
    public BattleShot Wanted { get; private set; }

    /// <summary>How far the player has turned the menu's shot, radians to the right and higher (decision 6).</summary>
    public double Yaw { get; private set; }
    public double Pitch { get; private set; }

    /// <summary>Shots looked for, for a tool to print: how many were asked of the land, and how often none had room.</summary>
    public int Asked { get; private set; }
    public int NoRoom { get; private set; }

    private bool begun, chosen;
    private EffectCue? lastCue, shotCue;
    private (ShotKind Kind, LandSubject Subject, float Tall, float Other, (int, int) Two)? shotOf;
    private BattleShot shotKept;
    private (float Own, float Foe, double Yaw, double Pitch)? menuOf;
    private BattleShot menuKept;

    /// <summary>The menu's camera turned by the player's hand: kept until they have chosen.</summary>
    public void Turn(double yaw, double pitch)
    {
        Yaw = OrbitCamera.Angle(Yaw + yaw);
        Pitch = Math.Clamp(Pitch + pitch, -0.6, 1.0);
    }

    /// <summary>The menu's shot for two heights, not turned.</summary>
    public BattleShot Menu(float own, float foe) => BattleShots.MenuAt(whole, ground, own, foe);

    private BattleShot MenuNow(float own, float foe)
    {
        var key = (own, foe, Yaw, Pitch);
        if (menuOf != key) (menuOf, menuKept) = (key, BattleShots.MenuAt(whole, ground, own, foe, Yaw, Pitch));
        return menuKept;
    }

    /// <summary>A frame of the camera.</summary>
    public BattleShot Update(in LandMoment given)
    {
        var m = given;
        if (m.Choosing) chosen = true;
        else if (Yaw != 0 || Pitch != 0)
        {
            double left = Math.Exp(-TurnsBack * Math.Max(0, m.Seconds));
            (Yaw, Pitch) = Math.Abs(Yaw) + Math.Abs(Pitch) < 0.01 ? (0, 0) : (Yaw * left, Pitch * left);
        }
        var (kind, subject, cue) = What(m.Anim, m.Places, m.Choosing, m.HasTrainer, chosen);
        // (of several it is the two a shot is of who are filmed, along their own line)
        (int Own, int Foe) two = default;
        if (m.Crowd is { } crowd) m = Between(crowd, two = WhoOf(m.Anim, crowd, subject, cue), m);
        // A body on its way has the camera with it, but for a critical hit's own shot; the punch the stage gives its signature
        // moves would cut it off just as it arrives (plan 50 · IP4)
        if (!m.Choosing && kind is not (ShotKind.Critical or ShotKind.Faint or ShotKind.SendOut) && m.Actor?.Staged(m.Anim.Time) is { } act)
        {
            if (WithTheAct(act, m) is { } goes)
            {
                (shotOf, shotCue, lastTwo) = (null, null, two);
                Current = Wanted = goes;
                (begun, Kind, Subject, lastCue) = (true, FromTheSide(act) ? ShotKind.Wide : ShotKind.Chase, LandSubject.Act, cue);
                return Current;
            }
            // Whoever stands its ground is seen setting itself before anything leaves it
            if (cue == null && m.Anim.Time < act.Blow) (kind, subject) = (ShotKind.Attacker, act.Side == BattleSide.Player ? LandSubject.Own : LandSubject.Foe);
        }
        var shot = MenuHere(m);
        if (subject != LandSubject.Menu)
        {
            var side = subject is LandSubject.Own or LandSubject.Winners ? BattleSide.Player : BattleSide.Enemy;
            var key = (kind, subject, TallFor(side, m), TallFor(side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player, m), two);
            if (shotOf != key || !ReferenceEquals(shotCue, cue))
            {
                (shotOf, shotCue) = (key, cue);
                Asked++;
                if (subject is LandSubject.Own or LandSubject.Foe && GiantOn(side) is { } giant) shotKept = OfAGiant(side, giant, kind);
                else if (BattleShots.First(ground, place.Height, place.Houses, Ways(kind, subject, m.Places), Others(subject, m)) is { } found) shotKept = found;
                else
                {
                    NoRoom++;
                    shotKept = shot;
                }
            }
            shot = shotKept;
        }
        else (shotOf, shotCue) = (null, null);

        bool cut = !begun || kind != Kind && kind is (ShotKind.Critical or ShotKind.Punch)
            || cue != null && ReferenceEquals(cue, lastCue) && subject != Subject
            || two != lastTwo && subject != LandSubject.Menu
            || (Wanted.Eye - shot.Eye).Length > 1e-6 && CutsTo(shot, m, kind is ShotKind.Attacker or ShotKind.Push && kind != Kind ? MostToAnAttacker : MostMove);
        Current = cut ? shot : Eased(Current, shot, 1 - Math.Exp(-Math.Max(0, m.Seconds) / BattleCamera.Smoothing));
        (begun, Kind, Subject, Wanted, lastCue, lastTwo) = (true, kind, subject, shot, cue, two);
        return Current;
    }

    private (int Own, int Foe) lastTwo;

    /// <summary>The camera put somewhere at once (the end of the way in): it goes on from there.</summary>
    public void Put(BattleShot shot)
    {
        Current = Wanted = shot;
        begun = true;
    }

    private BattleShot Eased(BattleShot from, BattleShot to, double t)
    {
        if ((to.Eye - from.Eye).Length < 1e-4 && (to.Target - from.Target).Length < 1e-4) return to;
        var eye = from.Eye + (to.Eye - from.Eye) * t;
        // (a straight way between two places goes through the hump between them)
        eye = eye with { Y = Math.Max(eye.Y, place.Height(eye.X, eye.Z) + BattleShots.OverLand * 0.7) };
        return new BattleShot(eye, from.Target + (to.Target - from.Target) * t, from.Lens + (to.Lens - from.Lens) * t);
    }

    // ------------------------------------------------------------------ with a body that goes there (plan 50 · IP4)

    // The act the camera is with, the side of the line it goes on (0: neither has room, and the act is seen as a shot of the stage's is), and where a wide shot stands
    private (BodyAct Act, int Side, BattleShot Wide)? with;

    /// <summary>
    /// The camera going with an act: beside a body on its way to its foe and a little behind it, coming round to its side as
    /// it arrives; or from the side over the whole line, for what comes over the land. Null where the act stands its ground
    /// (<see cref="ActWay.Shoot"/>, <see cref="ActWay.Throw"/>), or where neither side of the line has room.
    /// </summary>
    private BattleShot? WithTheAct(BodyAct act, in LandMoment m)
    {
        if (act.Stage is { Rooted: true } || act.Stage is not { Across: true } && (act.Way is ActWay.Shoot or ActWay.Throw or ActWay.Self || act.Way == ActWay.Call && act.Call == CalledUp.Burst)) return null;
        if (m.Anim.Time > act.LastBlow + act.Holds + 0.75f) return null;
        // (with a giant there, the shot that holds them both: one beside a runner would look at its toes, plan 50 · IP11)
        if (AnyGiant) return UnderAGiant(act, m) ?? MenuHere(m);
        if (with is not { } on || !ReferenceEquals(on.Act, act)) with = on = Settle(act, m);
        if (on.Side == 0) return null;
        return FromTheSide(act) ? on.Wide : Beside(act, m, m.Anim.Time, on.Side).Shot;
    }

    /// <summary>Whether an act is seen from the side, the whole line of it: what comes or reaches over the land, and what lies over both (IP6, IP7).</summary>
    private static bool FromTheSide(BodyAct act) => act.Way is ActWay.Call or ActWay.Lash || act.Stage is { Across: true };

    private (BodyAct, int, BattleShot) Settle(BodyAct act, in LandMoment m)
    {
        Asked++;
        if (FromTheSide(act))
        {
            // (from the side that has room, as the finder said)
            var wide = BattleShots.SideAt(whole, ground, m.OwnTall, m.FoeTall);
            return (act, 1, wide);
        }
        int best = 0;
        double most = BattleShots.RoomAtLeast;
        foreach (int side in new[] { place.CameraSide, -place.CameraSide })
        {
            double least = 1;
            for (int i = 0; i <= 4; i++)
            {
                var (from, clear) = Beside(act, m, act.Start + (act.Blow - act.Start) * i / 4f, side);
                // (of several, somebody who only stands there is not to stand before it)
                if (m.Crowd is { } crowd && Crowded(crowd, m).Any(b => b.Who is not (LandSubject.Own or LandSubject.Foe) && BattleShots.PastSomebody(from.Eye, from.Target, b.Body) < 0.35)) clear = Math.Min(clear, 0.7);
                least = Math.Min(least, clear);
            }
            if (least >= BattleShots.RoomEnough) return (act, side, default);
            if (least > most) (best, most) = (side, least);
        }
        if (best == 0) NoRoom++;
        return (act, best, default);
    }

    /// <summary>The shot beside a body on its way at a moment, let down onto the land, and how much of its way out was clear.</summary>
    private (BattleShot Shot, double Clear) Beside(BodyAct act, in LandMoment m, float time, int side)
    {
        bool own = act.Side == BattleSide.Player;
        var from = own ? place.Own : place.Foe;
        var way = own ? place.Way : place.Way * -1;
        var aside = new OpenVec(-place.Way.Z, 0, place.Way.X) * side;
        double mine = m.Places.Height(act.Side, 0), theirs = m.Places.Height(own ? BattleSide.Enemy : BattleSide.Player, 0);
        var (along, up, share) = m.Actor!.Progress(act, time);
        // After the blow the picture stays where it landed while its user goes home
        if (share >= 1f) (along, up) = m.Actor.Progress(act, act.Blow) is var there ? (there.Along, there.Up * Math.Max(0f, 1f - (time - act.LastBlow) * 3f)) : default;
        else if (act.Way == ActWay.Burrow) along = act.Contact * BattleActor.Smooth(act.Under ? 0f : 0.35f, 1f, share);
        // (one that seizes its foe is there before the blow; and a foe that is thrown up has room over it, IP7)
        float arrives = act.Toss > 0f ? 1f - act.Toss / (act.Blow - act.Start) : 1f;
        double k = Math.Min(1, share), near = BattleActor.Smooth(0.45f * arrives, arrives, (float)k), thrown = act.Lands ? (act.Stage?.Lifts ?? 0f) * BattleActor.Smooth(0.2f * arrives, arrives, (float)k) : 0;
        // (and the picture comes down with it)
        if (act.Toss > 0f) thrown *= 1 - 0.65 * BattleActor.Smooth(arrives + 0.6f * (1f - arrives), 1f, (float)k);
        double meets = along + (place.Length - along) * 0.5;
        double at = along + 0.5 * mine + (meets - along - 0.5 * mine) * near;
        double both = place.Length - along + 0.75 * (mine + theirs);
        // (as wide a picture as the two take up at the end, as tall a one as whoever is in it)
        double high = Math.Max(1.4, Math.Max(mine * 2.4, (Math.Max(mine, theirs) * 1.55 + 0.5) * near)) + up * (act.Stage is { Soars: > 0f } ? 1.2 : 0.75) + thrown * 0.95;
        // (room to spare, and wider again as its user goes home out of the middle of it)
        high = Math.Max(high, both * 0.72 * near) * 1.22 * (1 + 0.35 * BattleActor.Smooth(0.15f, 0.75f, time - act.LastBlow - act.Holds));
        double far = Math.Max(BattleShots.Nearest, high / (2 * Math.Tan(BattleShots.SideLens * Math.PI / 360)));
        double behind = 0.95 - 0.7 * near, lift = 0.2 + 0.08 * Math.Clamp(1.2 - mine, 0, 1);
        var focus = On(from + way * at, place) + new OpenVec(0, (mine * (1 - near) + Math.Max(mine, theirs) * near) * 0.45 + up * 0.5 + thrown * 0.45 - high * 0.1, 0);
        var out_ = aside * Math.Cos(behind) - way * Math.Sin(behind);
        var shot = new BattleShot(focus + out_ * (far * Math.Cos(lift)) + new OpenVec(0, far * Math.Sin(lift), 0), focus, BattleShots.SideLens);
        return BattleShots.LetDown(ground, place.Height, place.Houses, shot, focus);
    }

    // Whether the way to a shot is a cut: too far, through the land or a wall, or by somebody's face
    private bool CutsTo(BattleShot to, in LandMoment m, double most)
    {
        var way = to.Eye - Current.Eye;
        double far = way.Length;
        if (far < 0.05) return false;
        if (far > most || ground.Raycast(Current.Eye, way * (1 / far), far) != null) return true;
        foreach (var body in Bodies(m)) if (BattleShots.PastSomebody(Current.Eye, to.Eye, body.Body) < MoveClear) return true;
        return false;
    }

    // ------------------------------------------------------------------ what is filmed

    /// <summary>What is filmed now and of whom: the stage's director's word, read for the land.</summary>
    /// <param name="chosen">Whether the player has had a menu yet: until then the camera that swung in stays as their first Pokémon comes out before it.</param>
    public static (ShotKind Kind, LandSubject Subject, EffectCue? Cue) What(BattleAnimator anim, FxPlaces places, bool choosing, bool hasTrainer, bool chosen)
    {
        var (_, kind, cue) = BattleCamera.Direct(anim, places, choosing, CameraManners.Classic);
        static LandSubject Of(BattleSide side) => side == BattleSide.Player ? LandSubject.Own : LandSubject.Foe;
        switch (kind)
        {
            case ShotKind.Attacker or ShotKind.Self or ShotKind.Push when cue != null:
                return (kind, Of(cue.FromSide), cue);
            case ShotKind.Target or ShotKind.Critical or ShotKind.Punch or ShotKind.Orbit or ShotKind.React when cue != null:
                return (kind, Of(cue.ToSide), cue);
            case ShotKind.Follow or ShotKind.MaxMove when cue != null:
                // (what flies is left to cross the land: from its user, then on whom it lands)
                return cue.ShownAge < BattleCamera.CutTime ? (ShotKind.Attacker, Of(cue.FromSide), cue) : (ShotKind.Target, Of(cue.ToSide), cue);
            // (its trainer's call first: who calls is seen, and then what grows)
            case ShotKind.Giant when cue is { Kind: CueKind.Dynamax } && cue.Lead > 0f && cue.Age < cue.Lead + BattleAnimator.DynamaxGrowStart && (cue.ToSide == BattleSide.Player || hasTrainer):
                return (ShotKind.Trainer, cue.ToSide == BattleSide.Player ? LandSubject.Player : LandSubject.Trainer, null);
            // (fallen in, it is a speck where a giant stood: the menu's shot has it)
            case ShotKind.Giant when cue is { Kind: CueKind.DynamaxEnd } && cue.Age > BattleAnimator.DynamaxShrunk - 0.15f:
                return (ShotKind.Overview, LandSubject.Menu, null);
            case ShotKind.Giant when cue != null:
                return (kind, Of(cue.ToSide), cue);
            case ShotKind.Throw:
                return (kind, LandSubject.Throw, null);
            case ShotKind.Ball:
                return (kind, LandSubject.Foe, null);
            case ShotKind.BallClose:
                return (kind, LandSubject.Ball, null);
            case ShotKind.Trainer when hasTrainer:
                return (kind, LandSubject.Trainer, null);
            case ShotKind.SendOut:
                bool foes = SlotOf(anim, BattleSide.Enemy, v => v.SendOutAge is >= 0f and < BattleAnimator.SendOutTime - 0.1f) >= 0;
                if (foes) return (kind, LandSubject.Foe, null);
                return chosen ? (kind, LandSubject.Own, null) : (ShotKind.Overview, LandSubject.Menu, null);
            case ShotKind.Faint:
                bool own = SlotOf(anim, BattleSide.Player, v => v is { FaintAge: >= 0f, FaintDelay: <= 0f }) >= 0;
                return (kind, own ? LandSubject.Own : LandSubject.Foe, null);
        }
        if (choosing) return (ShotKind.Overview, LandSubject.Menu, null);
        if (Changing(anim) is { } changes) return changes;
        // The battle over, as its lines are read
        if (anim.ClosingAge >= 0f)
            switch (anim.Closing!.Value.Kind)
            {
                case BattleClosing.Won: return (ShotKind.Closing, anim[BattleSide.Player, 0].Present ? LandSubject.Winners : LandSubject.Player, null);
                case BattleClosing.Lost: return (ShotKind.Closing, LandSubject.Player, null);
                case BattleClosing.Caught when anim.Ball != null: return (ShotKind.BallClose, LandSubject.Ball, null);
            }
        // Whoever has a band of their own is met face to face as it opens, until their first Pokémon is out
        if (hasTrainer && anim.BossBattle && !chosen && anim.EnemyTrainer != null && anim.EnemyTrainerExit < 0f && !anim[BattleSide.Enemy, 0].Present)
            return (ShotKind.Opening, LandSubject.Trainer, null);
        return (ShotKind.Overview, LandSubject.Menu, null);
    }

    // ------------------------------------------------------------------ from where

    /// <summary>How much of the picture's height somebody is given, metres: so many times their own height, and less of it the taller they are.</summary>
    public static double FrameOf(double tall, double wide, double times) =>
        Math.Max(Math.Min(Math.Max(tall, 0.7) * times, tall * (times * 0.5) + 1.2 * times), wide * 2.1);

    /// <summary>How far down a shot of somebody looks, radians: further on the small, whom the grass would hide.</summary>
    public static double LiftOf(double tall) => 0.14 + 0.12 * Math.Clamp((1.2 - tall) / 0.6, 0, 1);

    private OpenVec Aside => new OpenVec(-place.Way.Z, 0, place.Way.X) * place.CameraSide;

    private static OpenVec On(OpenVec at, BattlePlace place) => at with { Y = place.Height(at.X, at.Z) };

    private IEnumerable<BattleShot> Ways(ShotKind kind, LandSubject subject, FxPlaces places)
    {
        var own = On(place.Own, place);
        var foe = On(place.Foe, place);
        var player = On(place.Trainer, place);
        var way = place.Way;
        var back = way * -1;
        double times = kind switch { ShotKind.Critical or ShotKind.Punch => 2.1, ShotKind.SendOut or ShotKind.Faint or ShotKind.Giant => 3.4, ShotKind.Self => 2.8, _ => 3.0 };
        double Tall(BattleSide side) => places.Height(side, 0);
        double Wide(BattleSide side) => places.HalfWidth(side, 0);
        // (whoever throws the ball is in the picture with it, and not their legs alone: plan 50 · IP12)
        double WithWhoThrows(double frame) => kind == ShotKind.SendOut ? Math.Max(frame, PersonTall * 2.15) : frame;
        switch (subject)
        {
            case LandSubject.Foe:
                return FoeWays.Select(a => BattleShots.Close(foe, Tall(BattleSide.Enemy), back, Aside, a, WithWhoThrows(FrameOf(Tall(BattleSide.Enemy), Wide(BattleSide.Enemy), times)), LiftOf(Tall(BattleSide.Enemy))));
            case LandSubject.Own:
                bool behind = kind is ShotKind.Attacker or ShotKind.Push or ShotKind.SendOut;
                return (behind ? OwnBehind : OwnBefore).Select(a => BattleShots.Close(own, Tall(BattleSide.Player), way, Aside, a, WithWhoThrows(FrameOf(Tall(BattleSide.Player), Wide(BattleSide.Player), times)), LiftOf(Tall(BattleSide.Player))));
            case LandSubject.Trainer:
                return PersonBefore.Select(a => BattleShots.Close(On(place.FoeTrainer, place), PersonTall, back, Aside, a, PersonTall * 1.6, 0.08, 0.66));
            case LandSubject.Player:
                return PersonBefore.Select(a => BattleShots.Close(player, PersonTall, way, Aside, a, PersonTall * 1.7, 0.1, 0.62));
            case LandSubject.Winners:
            {
                var between = (own + player) * 0.5;
                double tall = Math.Max(PersonTall, Tall(BattleSide.Player)), apart = (own - player).Length + Wide(BattleSide.Player) + PersonWide;
                return PersonBefore.Select(a => BattleShots.Close(between, tall, way, Aside, a, Math.Max(tall * 2.1, apart * 1.35), 0.14, 0.42));
            }
            case LandSubject.Ball:
                return FoeWays.Select(a => BattleShots.Close(foe, 0.4, back, Aside, a, 1.5, 0.24, 0.3));
            default:
            {
                // Over the thrower's shoulder, the foe and the ball's whole way before it
                var at = foe + new OpenVec(0, Math.Min(Tall(BattleSide.Enemy) * 0.45, 1.8), 0);
                return new[] { 0.85, -0.85, 1.5, -1.5 }.Select(off => new BattleShot(player - way * 2.5 + Aside * off + new OpenVec(0, 1.95, 0), at, 42));
            }
        }
    }

    /// <summary>Everybody who stands there, and who they are to a shot.</summary>
    private IEnumerable<(LandSubject Who, BattleBody Body)> Bodies(LandMoment m) => m.Crowd is { } crowd ? Crowded(crowd, m) : BodiesOfTwo(m);

    private IEnumerable<(LandSubject Who, BattleBody Body)> BodiesOfTwo(LandMoment m)
    {
        BattleBody Of(BattleSide side, OpenVec at) => GiantBody(side) ?? new(On(at, place), m.Places.Height(side, 0), m.Places.HalfWidth(side, 0));
        if (m.Anim[BattleSide.Player, 0].Present) yield return (LandSubject.Own, Of(BattleSide.Player, place.Own));
        if (m.Anim[BattleSide.Enemy, 0].Present) yield return (LandSubject.Foe, Of(BattleSide.Enemy, place.Foe));
        yield return (LandSubject.Player, new BattleBody(On(place.Trainer, place), PersonTall, PersonWide));
        if (m.HasTrainer) yield return (LandSubject.Trainer, new BattleBody(On(place.FoeTrainer, place), PersonTall, PersonWide));
    }

    // (over the thrower's shoulder the thrower may stand at the picture's edge; nobody else is ever before a shot)
    private List<BattleBody> Others(LandSubject subject, LandMoment m) =>
        Bodies(m).Where(b => b.Who != subject && subject switch
        {
            LandSubject.Winners => b.Who is not (LandSubject.Own or LandSubject.Player),
            LandSubject.Throw or LandSubject.Ball => b.Who != LandSubject.Foe,
            _ => true
        }).Select(b => b.Body).ToList();
}
