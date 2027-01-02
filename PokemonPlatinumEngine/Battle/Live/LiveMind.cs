using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Battle.Sim.Ai;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>
/// How well a Pokémon of a battle on the clock is led (plan 49 · LB3): the ticks until it reads a wind-up, how many in a
/// hundred of those it stands in it does something about, how far a move's worth is clouded as it picks one (hundredths),
/// the ticks it waits between two moves, and whether it is called back from a bad matchup and runs when hurt.
/// The numbers are <see cref="LiveNumbers"/>'.
/// </summary>
public readonly record struct LiveTemper(int Notices, int Evades, int Clouded, int WaitsLeast, int WaitsMost, bool Switches, bool Flees)
{
    /// <summary>The temper of whoever stands in a place of a battle: a wild Pokémon's, an alpha's (a Rogue Mega's too), a trainer's, or a Leader's and their like's.</summary>
    public static LiveTemper Of(BattleCore core, Place place)
    {
        var b = core.At(place);
        var p = b.Pokemon ?? throw new ArgumentException("Nobody stands there");
        int byLevel = LiveNumbers.EvadesBase + p.Level / LiveNumbers.LevelsPerEvade;
        LiveTemper Led((int Notices, int Evades, int Clouded, int Least, int Most) row, bool switches = false, bool flees = false) =>
            new(row.Notices, Math.Min(LiveNumbers.EvadesMost, byLevel + row.Evades), row.Clouded, row.Least, row.Most, switches, flees);

        if (b.Trainer is { } trainer)
            return Led(BattleMeeting.ClassRow(trainer.TrainerClass) is MeetingRow.Trainer or MeetingRow.GalacticGrunt ? LiveNumbers.TrainersMind : LiveNumbers.MastersMind, switches: true);
        if (place.Side == BattleSide.Player) return Led(LiveNumbers.TrainersMind, switches: true);
        if (p.IsAlpha || core.Kind == BattleKind.Rogue) return Led(LiveNumbers.AlphasMind);
        return Led(LiveNumbers.WildsMind, flees: !p.Species.Legendary && OpenWildKinds.Game.For(p.Species.Name).Temperament == OpenTemperament.Shy);
    }
}

/// <summary>
/// The game's mind for the other side of a battle on the clock (plan 49 · LB3): it closes to the reach of the move it
/// has picked, circles while all are away, picks by a score of the trainer AI's own reckoning (<see cref="AiThinking"/>:
/// its damage, its chart, its routines for what would be wasted) against the time the move takes and how likely it is to be walked
/// out of, gets out of the shapes it reads, is called back as the turn-based AI's switching routine says, and, being shy
/// and hurt, makes for the edge of the arena.
/// <para>
/// Whatever it leaves to chance is a <see cref="RollKind.AiChoice"/> on the battle's generator, asked once for each thing
/// that happens (a wind-up read, a move picked, a hit taken) and never once a tick. It keeps what it is about between
/// ticks, for one battle at a time: a replay is given a new one, or the same, which begins again with the battle.
/// </para>
/// </summary>
public sealed class LiveMind : ILiveMind
{
    private readonly Place me, other;
    private readonly LiveTemper? given;

    /// <summary>It walks its Pokémon itself. The player's side doesn't: a move told there brings the Pokémon to its reach.</summary>
    private readonly bool walks;

    private LiveBattle? battle;
    private Pokemon? mine, theirs;
    private LiveTemper temper;

    /// <summary>The move picked (its slot from nought, −1 for Struggle) and until when it is tried for; <see cref="None"/> with none picked.</summary>
    private int picked, pickedUntil;
    private const int None = -2;

    /// <summary>The next look at its moves, the way it circles and when it thinks again of that.</summary>
    private int looksAt, side, turnsAt;

    /// <summary>Its own move under way, and until when each of its moves is left alone for having come to nothing.</summary>
    private LiveAct? own;
    private readonly int[] leaves = new int[4];

    private LiveAct? coming, weighed;
    private bool evades, fleeing, wantsOut;
    private int hadHp;

    /// <summary>The least the foe across from it has had, and since when that hasn't gone down.</summary>
    private int foesLeast, stuckSince;

    /// <summary>The other side's mind. With no <paramref name="temper"/> each Pokémon has its own (<see cref="LiveTemper.Of"/>).</summary>
    public LiveMind(LiveTemper? temper = null) : this(LiveBattle.Foe, temper) { }

    internal LiveMind(Place me, LiveTemper? temper)
    {
        this.me = me;
        other = me == LiveBattle.Foe ? LiveBattle.Mine : LiveBattle.Foe;
        walks = me == LiveBattle.Foe;
        given = temper;
    }

    /// <summary>It has had enough and is making for the edge.</summary>
    public bool IsFleeing => fleeing;

    public LiveOrder Think(LiveBattle b)
    {
        if (battle != b) (battle, mine, theirs, coming, weighed) = (b, null, null, null, null);
        var core = b.Core;
        var self = core.At(me);
        if (!self.IsActive)
        {
            mine = null;
            return default;
        }
        var body = b.BodyOf(me);
        if (mine != self.Pokemon) TakeUp(b, self);

        // What happened since the last tick
        var now = b.BodyOf(other).Act;
        bool struck = coming != null && coming != now && mine!.CurrentHP < hadHp, foeIsNew = core.At(other).IsActive && core.At(other).Pokemon != theirs;
        (coming, hadHp) = (now, mine!.CurrentHP);
        if (foeIsNew) theirs = core.At(other).Pokemon;
        if (foeIsNew || theirs != null && theirs.CurrentHP < foesLeast) (foesLeast, stuckSince) = (theirs!.CurrentHP, b.Tick);
        if (struck || foeIsNew) wantsOut = temper.Switches;
        if (struck && temper.Flees && !fleeing && mine.CurrentHP * 100 < mine.MaxHP * LiveNumbers.FleesUnder) fleeing = Roll(100) < LiveNumbers.FleesOdds;

        // What it gave that came to nothing isn't given again for a while: the turn-based AI has no word for many of the later moves
        if (own is { } spent && body.Act != spent)
        {
            if (spent.Move.Category == MoveCategory.Status && spent.Slot is >= 0 and < 4 && core.LiveFailedSince(me, spent.LandsAt)) leaves[spent.Slot] = b.Tick + LiveNumbers.LeavesAFailure;
            own = null;
        }
        own ??= body.Act;

        // In the middle of a move there is nothing to say; the wait for the next begins as it is over
        if (body.Act != null)
        {
            picked = None;
            looksAt = Math.Max(looksAt, b.Tick + Wait());
            return default;
        }
        if (wantsOut && b.Tick >= body.SwitchReady && b.Tick >= body.HeldUntil && body.Calling < 0)
        {
            wantsOut = false;
            if (TrainerAi.SwitchOnTheClock(core, self) is >= 0 and var next) return new(Switch: next + 1);
        }
        // Getting nowhere, it gives way to another of its team: no PP runs out here to end what neither can win
        if (temper.Switches && b.Tick - stuckSince > LiveNumbers.Patience && core.At(other).IsActive)
        {
            stuckSince = b.Tick;
            int instead = TrainerAi.Instance.ChooseReplacement(core, self);
            if (core.CanSendIn(self, instead)) return new(Switch: instead + 1);
        }

        var (order, stays) = Evade(b, body);
        if (order is { } gone) return gone;
        if (fleeing && core.LiveMayFlee(me)) return new(Walk: b.BodyOf(other).At.WayTo(body.At, body.Facing), Flee: true);
        if (!core.At(other).IsActive) return default;
        return Attack(b, self, body, stays);
    }

    private int Roll(int faces) => battle!.Core.Random.Roll(RollKind.AiChoice, faces);

    private void TakeUp(LiveBattle b, Battler self)
    {
        mine = self.Pokemon!;
        temper = given ?? LiveTemper.Of(b.Core, me);
        picked = None;
        hadHp = mine.CurrentHP;
        own = null;
        stuckSince = b.Tick;
        Array.Clear(leaves);
        fleeing = wantsOut = false;
        waits = -1;
        looksAt = b.Tick + Wait();
        side = 1;
        turnsAt = 0;
    }

    /// <summary>The wait before the next move, rolled as the one before it is under way and the same until it is over.</summary>
    private int Wait()
    {
        if (waits < 0) waits = temper.WaitsLeast + Roll(temper.WaitsMost - temper.WaitsLeast + 1);
        return waits;
    }

    private int waits = -1;

    // ---------------------------------------------------------------- out of the way

    /// <summary>
    /// What it does about the move coming: each is weighed once, as it is read, and then it walks out if there is time and
    /// side-steps at the last if there isn't, or if the shape goes after it. The second answer is that it is out and does well not to walk back in.
    /// </summary>
    private (LiveOrder?, bool) Evade(LiveBattle b, LiveBody body)
    {
        if (coming is not { } act || act.Shape.Shape == LiveShape.Self) return (null, false);
        bool follows = act.Shape.Follows && act.AimsUntil == act.LandsAt;
        // One that still gets ready goes after it and has no place yet
        if (!follows && b.Tick < act.AimsUntil) return (null, false);
        if (weighed != act)
        {
            if (b.Tick < Math.Max(act.Told, follows ? act.Told : act.AimsUntil) + temper.Notices) return (null, false);
            weighed = act;
            evades = Roll(100) < temper.Evades;
        }
        if (!evades) return (null, false);

        int left = act.LandsAt - b.Tick, inside = act.Within(body.At, body.Radius);
        if (inside <= 0) return (null, true);
        var way = act.WayOut(body.At);
        // As it lands and not before: the step is a quarter of a second
        if (left <= LiveTimes.Dodge / 2 && b.Tick >= body.DodgeReady) return (new(Dodge: way), true);
        if (follows || !walks) return (null, false);
        // On foot if that will do, or toward the side-step that will
        return inside <= left * b.PaceOf(me) || body.DodgeReady <= act.LandsAt ? (new(Walk: way), true) : (null, false);
    }

    // ---------------------------------------------------------------- moves

    private LiveOrder Attack(LiveBattle b, Battler self, LiveBody body, bool stays)
    {
        if (body.Ordered > 0 && !walks) return default;
        if (picked != None && (b.Tick > pickedUntil || b.WhyNot(me, picked) is not (LiveRefusal.None or LiveRefusal.Busy))) picked = None;
        if (picked == None && b.Tick >= looksAt && b.WhyNot(me, 0) != LiveRefusal.Busy)
        {
            picked = Pick(b, self);
            pickedUntil = b.Tick + LiveTimes.OrderLapses;
            if (picked == None) looksAt = b.Tick + LiveNumbers.LooksAgain;
            else waits = -1;
        }

        int gap = body.At.DistanceTo(b.BodyOf(other).At);
        if (picked != None)
        {
            // (a frozen Pokémon tells what thaws it from where it stands)
            if (!walks || gap <= Near(b, body, picked) || self.Pokemon!.Status == StatusCondition.Freeze) return new(Move: Math.Max(1, picked + 1), Power: b.MayMegaEvolve(me) ? LivePower.Mega : LivePower.None);
            return stays ? default : new(Walk: body.At.WayTo(b.BodyOf(other).At, body.Facing));
        }
        // What it hasn't read or won't get out of finds it standing: only who means to get out does
        bool caught = coming is { } act && act.Holds(body.At, body.Radius);
        return walks && !stays && !caught ? new(Walk: Circle(b, body, gap)) : default;
    }

    /// <summary>With nothing to use it comes no nearer than the next of its moves to come back wants it, and goes round the other.</summary>
    private LivePoint Circle(LiveBattle b, LiveBody body, int gap)
    {
        if (b.Tick >= turnsAt)
        {
            side = Roll(2) == 0 ? 1 : -1;
            turnsAt = b.Tick + LiveNumbers.TurnsRoundLeast + Roll(LiveNumbers.TurnsRoundLeast);
        }
        int next = Enumerable.Range(0, mine!.Moves.Count).Where(i => mine.Moves[i].Category != MoveCategory.Status).OrderBy(i => b.ReadyAt(mine, i)).FirstOrDefault(-1);
        int stand = Math.Clamp(next < 0 ? LiveNumbers.StandsMost : Near(b, body, next), LiveNumbers.StandsLeast, LiveNumbers.StandsMost);
        var toFoe = body.At.WayTo(b.BodyOf(other).At, body.Facing);
        if (gap > stand + 40) return toFoe;
        // At a stroll, and never backing off: one that ran from everybody slower than itself would never be caught
        return new(toFoe.Z * side * LiveNumbers.Strolls / 100, -toFoe.X * side * LiveNumbers.Strolls / 100);
    }

    private Move MoveIn(int slot) => slot >= 0 && slot < mine!.Moves.Count ? mine.Moves[slot] : new Move(BattleCore.StruggleData);

    private int Near(LiveBattle b, LiveBody body, int slot) => b.ShapeOf(me, MoveIn(slot)).From(body.Radius, b.BodyOf(other).Radius);

    /// <summary>
    /// The move to use now of those that are back: what each is worth (<see cref="Worth"/>) times how likely it is to land, by the time it
    /// takes, clouded by a roll each. None when nothing back is worth using; one that none of its moves would be worth
    /// anything for uses any, as a wild Pokémon of a turn does.
    /// </summary>
    private int Pick(LiveBattle b, Battler self)
    {
        var core = b.Core;
        var moves = mine!.Moves;
        var ready = Enumerable.Range(0, Math.Min(4, moves.Count)).Where(i => b.WhyNot(me, i) == LiveRefusal.None).ToList();
        if (ready.Count == 0) return b.WhyNot(me, -1) == LiveRefusal.None ? -1 : None;
        if (self.IsHeldToItsMove) return ready[0];

        var foe = core.At(other);
        core.AiMemory.CatchUp(core);
        core.AiMemory.RecordLastMove(foe);
        var look = new AiThinking(core, core.AiMemory, self, foe, TrainerAi.FlagsOf(core, self) ?? AiFlags.Basic);
        look.Think();

        int best = None;
        long most = 0;
        var worths = Enumerable.Range(0, Math.Min(4, moves.Count)).Select(i => Worth(b, self, foe, look, i)).ToArray();
        foreach (int slot in ready)
        {
            var move = moves[slot];
            bool aimed = core.LiveIsAimed(me, move);
            // Nobody is under a shape while they are away or behind a guard, and it knows better than to try
            if (aimed && (core.LiveIsAway(other, move) || foe.Turn.Protecting)) continue;
            int time = Takes(b, move, out int landing);
            long score = (long)worths[slot] * (aimed ? landing : 100) * 100 / time * (100 - Roll(temper.Clouded + 1)) / 100;
            if (score <= most) continue;
            (best, most) = (slot, score);
        }
        // Nobody hurt for long: an attack it has been leaving alone as useless, and hasn't seen come to nothing, is tried after all
        if (b.Quiet > LiveNumbers.Patience && ready.Where(i => worths[i] <= 0 && core.LiveTouches(me, moves[i])).DefaultIfEmpty(None).First() is >= 0 and var untried) return untried;
        return best == None && worths.All(w => w <= 0) ? ready[Roll(ready.Count)] : best;
    }

    /// <summary>
    /// What a move takes from now until its user may do something else, in ticks (the walk to its reach, getting ready, the wind-up, its way), and how
    /// likely it is to find the other in its shape, in hundredths: less the longer it is there to be read, whatever getting ready it does
    /// first, since the shape is only laid then; nearly always for one that goes after its target, or at one that can't get away.
    /// </summary>
    private int Takes(LiveBattle b, Move move, out int landing)
    {
        var shape = b.ShapeOf(me, move);
        var (body, foe) = (b.BodyOf(me), b.BodyOf(other));
        int walk = Math.Max(0, body.At.DistanceTo(foe.At) - shape.From(body.Radius, foe.Radius)) / b.PaceOf(me);
        int gathers = b.Core.LiveWaits(move) ? shape.Gathers : 0, shown = shape.WindUp + shape.Travel;
        landing = shape.Follows ? LiveNumbers.LandsFollowing : Math.Max(LiveNumbers.LandsLeast, LiveNumbers.LandsAtOnce - shown * LiveNumbers.LandsLessASecond / LiveTimes.TicksPerSecond);
        int landsAt = b.Tick + walk + gathers + shown;
        if (foe.HeldUntil >= landsAt || foe.Act is { } act && act.LandsAt + LiveTimes.Recovers >= landsAt || b.Core.At(other).Pokemon?.Status == StatusCondition.Freeze)
            landing = LiveNumbers.LandsAtOnce;
        return walk + gathers + shown + LiveTimes.Recovers;
    }

    /// <summary>
    /// What a move is worth if it lands, in hundredths of what the other has left: the trainer AI's damage for it, all of
    /// its hits together, a knockout half as much again; for one that does none, what it is for. The AI's own
    /// routines have their say on top (the trainer's, or the plainest for a wild Pokémon), and what they mark down as failing is worth nothing.
    /// </summary>
    private int Worth(LiveBattle b, Battler self, Battler foe, AiThinking look, int slot)
    {
        var move = mine!.Moves[slot];
        var data = move.Data;
        int say = look.Scores[slot] - 100;
        if (b.Core.LiveRefusalOf(me, move) != LiveRefusal.None || say <= LiveNumbers.WouldFail || leaves[slot] > b.Tick || foe.Pokemon is not { } p) return 0;

        int worth;
        if (data.Category == MoveCategory.Status) worth = Gives(b, self, data);
        else
        {
            if (look.Matchup(self, foe, data) == Eff.Immune) return 0;
            int damage = data.Effect switch
            {
                // A knockout is one, if the level lets it be
                "OneHitKo" => mine.Level >= p.Level && foe.Ability?.Name != "Sturdy" ? p.CurrentHP : 0,
                "HalveHp" => p.CurrentHP / 2,
                "SetHpEqualToUser" => Math.Max(0, p.CurrentHP - mine.CurrentHP),
                // Given back what was just taken, or nothing
                "Counter" => self.Turn.PhysicalTaken * 2,
                // Only against an attack that lands after it
                "HitFirstIfTargetAttacking" when coming is not { } act || act.Move.Category == MoveCategory.Status || act.LandsAt <= b.Tick + b.ShapeOf(me, move).WindUp => 0,
                "MirrorCoat" => self.Turn.SpecialTaken * 2,
                _ => look.DamageOnTheClock(data) * LiveMoves.HitsOf(data)
            };
            if (damage <= 0) return 0;
            worth = damage >= p.CurrentHP ? LiveNumbers.WorthAKnockout : damage * 100 / p.CurrentHP;
            // Its own life is a price until there is little of it left
            if (BattleCore.LiveCostsItsUser(data) && mine.CurrentHP * 3 > mine.MaxHP) worth /= 4;
        }
        return worth <= 0 ? 0 : Math.Max(1, worth + Math.Clamp(say, -5, 5) * LiveNumbers.WorthOfASay);
    }

    private static bool IsAGuard(MoveData move) => move.Effect is "Protect" or "SurviveWith1Hp" or "KingsShield" or "SpikyShield" or "WideGuard" or "QuickGuard" or "MatBlock" or "CraftyShield"
        or "BanefulBunker" or "Obstruct" or "SilkTrap" or "BurningBulwark" or "ApplyMagicCoat";

    /// <summary>What a move that does no damage is worth now: health by what is missing, a guard only with something coming, stages less the more there are.</summary>
    private int Gives(LiveBattle b, Battler self, MoveData data)
    {
        int missing = 100 - mine!.CurrentHP * 100 / mine.MaxHP;
        // (a Heal Pulse is for somebody else, and there is nobody else here but the one it is fighting)
        if (data.HealPercent > 0 && LiveShapes.IsAimed(data.Target)) return 0;
        if (data.HealPercent > 0 || data.Effect is "HealHalfMoreInSun" or "HealHalfRemoveFlyingType" or "Rest" or "ShoreUp" or "HealIn3Turns" or "Swallow")
            return missing < LiveNumbers.HealsFrom ? 0 : missing * LiveNumbers.WorthOfHealth / 100;
        if (IsAGuard(data))
        {
            var body = b.BodyOf(me);
            int up = b.Tick + b.ShapeOf(me, new Move(data)).WindUp;
            return coming is { } act && act.LandsAt >= up && act.LandsAt < up + b.Times.Of(Timed.Guard) && act.Within(body.At, body.Radius) > 0 ? LiveNumbers.WorthOfAGuard : 0;
        }
        if (data.Effect is "DoNothing" or "FleeFromWildBattle" or "MakeGlobalTarget" or "BoostAllyPowerBy50Percent" or "AllySwitch" or "AfterYou" or "Quash" or "Coaching" or "AromaticMist") return 0;
        if (data.Effect is "FaintAndAtkSpAtkDown2" or "FaintAndFullHealNextMon") return missing > 75 ? LiveNumbers.WorthOfAGift : 0;
        if (data.InflictStatus != StatusCondition.None) return LiveNumbers.WorthOfACondition;
        if (data.StatChangeTargetSelf && data.StatStageAmount > 0) return Math.Max(1, LiveNumbers.WorthOfAGift - mine.StatStages.Values.Where(v => v > 0).Sum() * LiveNumbers.WorthLessAStage);
        return LiveNumbers.WorthOfAGift;
    }
}

/// <summary>
/// The player's hands played by a mind (plan 49 · LB3): the same mind for the player's Pokémon and a trainer who keeps
/// their distance, handed out as the <see cref="LiveInput"/> a player would give. Two minds fight with it in the tests, and
/// plan 49 · LB6's bot plays with it. It draws from a generator of its own and never from the battle's, which stands
/// where it stood: the record of a battle it played needs nothing of it.
/// </summary>
public sealed class LivePilot
{
    private readonly LiveMind mind;
    private uint dice;

    /// <summary>With no <paramref name="temper"/> it plays as a trainer does.</summary>
    public LivePilot(uint seed, LiveTemper? temper = null)
    {
        dice = seed;
        mind = new LiveMind(LiveBattle.Mine, temper);
    }

    /// <summary>What the player does in the tick to come.</summary>
    public LiveInput Play(LiveBattle battle)
    {
        if (battle.IsOver) return default;
        var rolls = (BattleRandom)battle.Core.Random;
        uint battles = rolls.StandAt(dice);
        try
        {
            var mine = battle.Core.At(LiveBattle.Mine);
            if (!mine.IsActive)
                return new() { Switch = battle.MyBody.Calling < 0 ? TrainerAi.Instance.ChooseReplacement(battle.Core, mine) + 1 : 0 };
            var order = mind.Think(battle);
            var way = order.Dodge ?? Walk(battle);
            return new() { StickX = (sbyte)(way.X / 10), StickZ = (sbyte)(way.Z / 10), Move = order.Move, Dodge = order.Dodge != null, Switch = order.Switch, Gauge = Arms(battle, mine, order.Move) };
        }
        finally
        {
            dice = rolls.StandAt(battles);
        }
    }

    /// <summary>Whether the gauge's button goes with a move: for a Mega Evolution as soon as there can be one, and for full force on an attack with nobody out who could Mega Evolve.</summary>
    private static bool Arms(LiveBattle b, Battler mine, int told)
    {
        if (told <= 0 || told > mine.Pokemon!.Moves.Count || b.Armed != LivePower.None) return false;
        var move = mine.Pokemon.Moves[told - 1];
        return b.MayMegaEvolve(LiveBattle.Mine) || move.Category != MoveCategory.Status && b.MayForce(LiveBattle.Mine, move) && b.Core.WhyNotMega(mine) != null;
    }

    /// <summary>The trainer's way: out of a wild Pokémon's shape, and otherwise about four and a half metres from it, their own Pokémon between the two.</summary>
    private static LivePoint Walk(LiveBattle b)
    {
        var trainer = b.Trainer;
        if (!b.Core.IsTrainerBattle && b.FoeBody.Act is { } act && act.Within(trainer.At, trainer.Radius) > 0) return act.WayOut(trainer.At);
        int gap = trainer.At.DistanceTo(b.FoeBody.At);
        var toFoe = trainer.At.WayTo(b.FoeBody.At, trainer.Facing);
        return gap > 500 ? toFoe : gap < 400 ? new(-toFoe.X, -toFoe.Z) : default;
    }
}
