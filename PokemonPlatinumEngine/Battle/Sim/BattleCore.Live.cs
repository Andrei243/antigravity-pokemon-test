using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>Why a Pokémon can't be told a move on the clock now (<see cref="BattleCore.LiveRefusalOf"/>).</summary>
public enum LiveRefusal
{
    None,
    /// <summary>Nobody stands there to use it.</summary>
    Down,
    Frozen, Recharging, Loafing,
    /// <summary>It is in the middle of another move (a rampage, an uproar, Rollout).</summary>
    Held,
    /// <summary>What refuses a move in a turn refuses it here (<see cref="BattleCore.WhyNotMove"/>, PP aside).</summary>
    ByTheRules,
    /// <summary>A move with no row in the clock's table (<see cref="LiveMoves"/>): none of the era's Pokémon learn it.</summary>
    NotOnTheClock,
    /// <summary>The move hasn't come back yet.</summary>
    Cooldown,
    /// <summary>The Pokémon is winding up, side-stepping, stunned, or on its way back into its ball.</summary>
    Busy
}

/// <summary>What a move that landed on the clock came to, which is what a Mega gauge is filled by (plan 49 · LB5).</summary>
internal enum LiveGave
{
    /// <summary>It failed, met nobody, or did nothing to whoever it met.</summary>
    Nothing,
    /// <summary>It gave something: a condition, a stat, a screen.</summary>
    AGift,
    /// <summary>It struck somebody.</summary>
    ABlow
}

/// <summary>Something of a battle on the clock that goes by a rule's time: which rule, where, whose, and how much of it there is.</summary>
internal readonly record struct Running(Timed Rule, Place At, object? Whose, int Count);

// A battle on the clock (plan 49 · LB1): what Battle/Live/LiveBattle asks of the rules in place of a course of turns.
// It owns the clock, the arena and who does what when; here a move that lands is carried out by the one way a move is
// (Resolve), a thing from the bag, a switch and a run likewise, and what counts in turns runs by its own seconds: what is
// there now (RunningNow) is timed outside, and what has come due (RunDue) runs through the very steps of a turn's end, each
// of which asks Due whether it is its time. Turn is the tick. None of it changes a battle of turns: with no clock everything
// is due, always.
public sealed partial class BattleCore
{
    private LiveTimes? clock;

    /// <summary>The battle is fought on the clock (plan 49), with no turns and nobody asked anything.</summary>
    public bool IsLive => clock != null;

    /// <summary>What has come to its time, while <see cref="RunDue"/> runs it; null in a battle of turns, where everything has.</summary>
    private HashSet<(Timed, Place)>? due;

    /// <summary>The move being carried out landed with its target out of its shape: it reaches nobody but its user.</summary>
    private bool outOfTheShape;

    /// <summary>The tick each side's Pokémon last took a move's damage and last used a move.</summary>
    private readonly int[] struckAt = new int[2], actedAt = new int[2];

    /// <summary>The tick the move landing now was told at (Focus Punch loses its focus by a hit since).</summary>
    private int liveTold;

    /// <summary>The move landing now is at full force, paid for from its side's gauge.</summary>
    private bool liveForced;

    /// <summary>Whether a move has come back, for a Pokémon about to use another than it was told (<see cref="LiveIgnores"/>).</summary>
    private Func<Move, bool>? liveIsBack;

    /// <summary>Whom a fit of paralysis or of love has just taken, until the driver has asked (<see cref="LiveSeized"/>).</summary>
    private readonly HashSet<Place> seized = new();

    /// <summary>Whom a Smack Down has just brought out of the air, or whose rampage is just over, until the driver has asked (<see cref="LiveCutShort"/>).</summary>
    private readonly HashSet<Place> cutShort = new();

    /// <summary>Moves put further off by Spite or a Grudge, until the driver has taken them (<see cref="LiveSetBacks"/>).</summary>
    private readonly List<(Place Who, MoveData Move, int Ticks)> setBacks = new();

    private static readonly Place WholeField = new(BattleSide.Player, 0);

    /// <summary>What an amount of damage comes to: as it is in a turn, and on the clock at its share (<see cref="LiveNumbers.DamageShare"/>).</summary>
    private int OnTheClock(int damage) => IsLive ? LiveNumbers.Shared(damage) : damage;

    /// <summary>The attacks each Pokémon has seen come to nothing on another that stood in their shape: an ability, an item or a rule of the move's own has kept them off (<see cref="LiveTouches"/>).</summary>
    private readonly HashSet<(Pokemon User, MoveData Move, Pokemon On)> comesToNothing = new();

    /// <summary>Neither of the two standing can do anything to the other, and both struggle (<see cref="LiveDeadlock"/>).</summary>
    public bool IsDeadlocked { get; private set; }

    private bool Due(Timed rule, Place at) => clock == null || (due != null && due.Contains((rule, at)));
    private bool Due(Timed rule, Battler b) => Due(rule, b.Place);
    private bool Due(Timed rule, BattleSide side) => Due(rule, new Place(side, 0));
    private bool Due(Timed rule) => Due(rule, WholeField);

    private static Timed BiteOf(StatusCondition status) => status switch
    {
        StatusCondition.Burn => Timed.Burn,
        StatusCondition.Toxic => Timed.Toxic,
        _ => Timed.Poison
    };

    // ---------------------------------------------------------------- beginning

    /// <summary>
    /// Opens the battle on the clock in place of <see cref="Start"/>: the lines, the send-outs and what acts on entry, as
    /// a battle of turns opens. Refused for whatever the clock has no rules for: Platinum's rules, two a side, a facility,
    /// a link battle, a staged one, a kind of its own but a Rogue Mega's.
    /// </summary>
    internal void OpenLive(LiveTimes times)
    {
        if (course != null || IsLive) throw new InvalidOperationException("The battle has already started");
        if (KeptOffTheClock(Rules, Format, Partner != null, Frontier || Link || Palace || TurnLimit > 0, Staged || WatchTurns > 0 || FleeAfterTurns > 0, Kind))
            throw new ArgumentException("The clock has no rules for this battle: it is one against one, by the modern rules, with no terms of its own");
        if (rng is not BattleRandom) throw new ArgumentException("A battle on the clock is given its generator: its seed is half its record");

        clock = times;
        Field.LiveTicks = times.Of;
        speedOrder = BySpeed();
        Intro();
        Drain(ItemsAfterTheEntry());
    }

    /// <summary>
    /// Whether a battle stays in turns, for want of rules on the clock: Platinum's rules, anything but one against one, a
    /// facility's, a link battle, one with terms of its own or of a kind of its own. Whoever makes a battle asks it first
    /// (<see cref="BattleSetup.KeptInTurns"/>), and <see cref="OpenLive"/> refuses by it.
    /// </summary>
    internal static bool KeptOffTheClock(Ruleset rules, BattleFormat format, bool partner, bool facility, bool terms, BattleKind kind) =>
        !rules.ModernDamageFormula || format != BattleFormat.Single || partner || facility || terms || kind is not (BattleKind.Normal or BattleKind.Rogue);

    /// <summary>The clock moves on: what is noted from here on is noted with this tick.</summary>
    internal void AtTick(int tick) => Turn = tick;

    /// <summary>Something of the clock's own goes into the log, in its place among what the rules write.</summary>
    internal void Note(BattleEvent happening) => Emit(happening);

    /// <summary>
    /// Carries steps out to their end, whoever leaves in the middle of them (U-turn, an Eject Button) replaced by the
    /// first of their team able to come in: the clock doesn't stop to ask.
    /// </summary>
    private void Drain(IEnumerable<BattleRequest> steps)
    {
        foreach (var asked in steps)
        {
            if (asked is not ReplacementRequest { Place: var place }) throw new InvalidOperationException($"Nothing on the clock answers {asked}");
            answer = new[] { BattleChoice.Switch(place, FirstAble(place)) };
        }
    }

    /// <summary>The first of a place's team, in its order, that can come in; −1 with nobody left.</summary>
    internal int FirstAble(Place place) => Enumerable.Range(0, At(place).Roster?.Count ?? 0).FirstOrDefault(i => CanSendIn(At(place), i), -1);

    // ---------------------------------------------------------------- moves

    /// <summary>Whether a move takes a turn to get ready in a battle of turns, which on the clock comes before its wind-up. Bide's and Sky Drop's two turns are of their own making.</summary>
    internal static bool TakesATurnToGetReady(MoveData move) => EffectOf(move).Charge != null || move.Effect is "Bide" or "SkyDrop";

    /// <summary>Whether a move as its user makes it is meant for the Pokémon across the field, who then has to be in its shape (a Ghost's Curse is, anyone else's not; Bide comes out all round).</summary>
    internal bool LiveIsAimed(Place who, Move move) => LiveShapes.IsAimed(EffectOf(move.Data).TargetFor(At(who), move.Target)) || move.Data.Effect == "Bide";

    /// <summary>
    /// Where a roll for accuracy was, on the clock: how wide a move's shape is at the Pokémon across the field, in
    /// hundredths, by everything the roll went by (<see cref="HitRateOf"/>: stages, abilities, items, fog, Gravity, the
    /// sun over a Thunder), the move's own accuracy aside, which its wind-up has paid for; and whether it can't miss (Lock-On, No Guard,
    /// a Thunder in the rain), when the shape goes after its target. A Micle Berry's fifth is used up by it. A foe that is
    /// winding up hasn't moved yet, as a Zoom Lens asks.
    /// </summary>
    internal (int Width, bool Sure) LiveAimOf(Place who, Move move, bool foeWindsUp)
    {
        var user = At(who);
        var target = At(new Place(Other(who.Side), 0));
        if (!target.IsActive) return (100, false);
        target.MovedThisTurn = !foeWindsUp;
        var use = new MoveUse { User = user, Move = move, Effect = EffectOf(move.Data) };
        bool sure = CannotMiss(user, target) || use.Effect.SureUnder(Field.WeatherInEffect)
            || (move.Category == MoveCategory.Status && move.Data.InflictStatus == StatusCondition.Toxic && user.HasType(PokemonType.Poison));
        if (move.Accuracy <= 0 || !use.Effect.RollsAccuracy) return (100, sure);
        int width = HitRateOf(use, target, 100 * use.Effect.AccuracyUnder(Field.WeatherInEffect, move.Accuracy) / move.Accuracy);
        user.Volatile.MicleBerry = false;
        return (Math.Clamp(width, LiveNumbers.Narrowest, LiveNumbers.Widest), sure);
    }

    /// <summary>Whether the Pokémon in a place is where a move from across the field can't come at it: up in the air, underground (Earthquake follows it there).</summary>
    internal bool LiveIsAway(Place who, Move move) => At(who) is { IsElsewhere: true } b
        && !EffectOf(move.Data).FollowsTo(b.Volatile.Elsewhere) && !CannotMiss(At(new Place(Other(who.Side), 0)), b);

    /// <summary>
    /// What the wind-up of a move told now comes to, in hundredths, by what in a turn would put it before or after the
    /// other's: an ability's priority (Prankster, Gale Wings), a Quick Claw, a Custap Berry, a Quick Draw; Stall, a Lagging
    /// Tail. The move's own priority is in its row.
    /// </summary>
    internal int LiveHaste(Place who, Move move)
    {
        var user = At(who);
        string? hold = BattleEffects.HoldEffectOf(user);
        if (hold == "SometimesPriority") speedRolls[Number(user)] = rng.Roll(RollKind.Speed, 65536);
        var act = new Act { Choice = BattleChoice.Fight(who, user.Pokemon!.Moves.IndexOf(move)), User = user, Actor = user.Pokemon, Move = move };
        ItemsInTheOrder(act);
        user.Volatile.ItemWentOff = false;
        if (act.MovesFirst && hold == "SometimesPriority") Emit(Moment(user, BattleMoment.HeldItem));
        if (act.MovesFirst && hold == "PinchPriority")
        {
            Say(Text.Of("battle.letItMoveFirst", ("user", user.Name), ("item", ItemAtWork(user))));
            ConsumeItem(user);
        }
        int more = PriorityOf(act) - move.Priority;
        if (act.MovesFirst || more > 0) return LiveNumbers.Hastened;
        return act.Lags || more < 0 || Has(user, "Stall") ? LiveNumbers.Lagged : 100;
    }

    /// <summary>Whether confusion sends the move a Pokémon is about to wind up astray, told as it does, and to which side; 0 when it goes where it is meant to.</summary>
    internal int LiveStrays(Place who)
    {
        var b = At(who);
        if (!b.IsConfused || rng.Roll(RollKind.ConfusionSelfHit, Rules.ConfusionSelfHitOdds) != 0) return 0;
        Say(Text.Of("battle.isConfused", ("user", b.Name))).With(new Confused(who)).With(Moment(b, BattleMoment.Confused));
        return rng.Roll(RollKind.Pick, 2) == 0 ? 1 : -1;
    }

    /// <summary>
    /// A move that gets ready first begins to (<see cref="BeginCharge"/>: up into the air, a Skull Bash's Defense, a
    /// Meteor Beam's Sp. Atk). False when there is nothing to wait for: any other move, a Solar Beam in the sun, a Power Herb.
    /// </summary>
    internal bool LiveGathers(Place who, Move move)
    {
        var user = At(who);
        var v = user.Volatile;
        var use = new MoveUse { User = user, Move = move, Effect = EffectOf(move.Data) };
        bool waits = false;
        BeginLiveAction();
        if (use.Effect.Charge is { } charge)
        {
            waits = !SkipsTheCharge(use, charge);
            if (waits) BeginCharge(use, charge);
        }
        else if (move.Data.Effect == "Bide")
        {
            // One stretch of taking it, and then what it took given back (BattleCore.Effects.cs, Bide's last turn)
            v.Charging = waits = true;
            v.LockedMove = move.Data;
            v.BideTurns = 1;
            v.BideDamage = 0;
            Say(Text.Of("battle.isStoringEnergy", ("user", user.Name))).With(Shown(user, user, move, null));
        }
        else if (move.Data.Effect == "SkyDrop")
        {
            // It carries nobody here: it goes up alone and comes down on whoever is under it, as a Fly does
            v.Charging = waits = true;
            v.LockedMove = move.Data;
            v.Elsewhere = Elsewhere.InTheAir;
            Say(string.Format(Text.Of("battle.flewUpHigh"), user.Name)).With(new Lunged(who, MoveCategory.Status)).With(new Charging(who, move.Data.Name)).With(new Vanished(who));
        }
        else if (move.Data.Effect == "HitLastWhiffIfHit") Say(Text.Of("battle.isTighteningItsFocus", ("user", user.Name)));
        EndLiveAction();
        return waits;
    }

    /// <summary>Whether a move uses another in its place (Metronome): which one is settled as it is told, so that what is wound up is the other's.</summary>
    internal static bool LiveCalls(MoveData move) => move.Effect is "CallRandomMove" or "CopyMove" or "UseRandomLearnedMoveSleep" or "UseRandomAllyMove" or "UseLastUsedMove" or "UseMoveFirst" or "NaturePower";

    /// <summary>
    /// A move that uses another is told: its line, the move it comes to, by the rules it goes by in a turn, and what that
    /// one's damage is multiplied by in tenths (Me First). Null when it comes to nothing. Me First and Copycat read what
    /// the other side is winding up (<paramref name="windingUp"/>) and what was last used.
    /// </summary>
    internal (MoveData Move, int Tenths)? LiveCall(Place who, Move move, Move? windingUp)
    {
        var user = At(who);
        var across = At(new Place(Other(who.Side), 0));
        ForgetTheLastUse(user);
        RememberTheMove(user, move, null);
        Say(Text.Of("battle.used", ("user", user.Name), ("move", move.DisplayName))).With(new Lunged(who, MoveCategory.Status)).With(Shown(user, user, move, null));
        var picked = move.Data.Effect switch
        {
            "CallRandomMove" => PickForMetronome(user),
            "CopyMove" => PickForMirrorMove(user),
            "UseRandomLearnedMoveSleep" => PickForSleepTalk(user),
            "UseRandomAllyMove" => PickForAssist(user),
            "UseLastUsedMove" => PickForCopycat(user),
            "UseMoveFirst" => windingUp == null ? null : PickForMeFirst(across, windingUp),
            _ => MoveDatabase.Get(Ground.Move)
        };
        if (picked != null && move.Data.Effect == "NaturePower") Say(Text.Of("battle.turnedInto", ("move", move.DisplayName), ("newMove", picked.DisplayName)));
        if (picked != null && !CalledIntoAHealBlock(user, picked)) return (picked, move.Data.Effect == "UseMoveFirst" ? 15 : 10);
        if (picked == null) Fails();
        failedNow = false;
        failedOnTurn[user.Pokemon!] = Turn;
        lastMoveShown = move.Data;
        return null;
    }

    /// <summary>
    /// Whether the Pokémon in a place may use a move now, the clock's own reasons aside. Sleep stops nothing here: a
    /// sleeper is drowsy (<see cref="LiveBattle"/>), so Snore and Sleep Talk go off and everything else does too. A freeze stops
    /// all but a move that thaws its user.
    /// </summary>
    internal LiveRefusal LiveRefusalOf(Place who, Move move)
    {
        var b = At(who);
        if (!b.IsActive) return LiveRefusal.Down;
        var v = b.Volatile;
        if (b.Pokemon!.Status == StatusCondition.Freeze && !move.Data.ThawsUser) return LiveRefusal.Frozen;
        if (v.Recharging) return LiveRefusal.Recharging;
        if (Loafs(b)) return LiveRefusal.Loafing;
        if (b.IsHeldToItsMove) return v.LockedMove == move.Data ? LiveRefusal.None : LiveRefusal.Held;
        if (!LiveMoves.Has(move.Data)) return LiveRefusal.NotOnTheClock;
        // As with no PP left in a turn, which is what ends such a battle there
        if (IsDeadlocked) return move.Data == StruggleData ? LiveRefusal.None : LiveRefusal.ByTheRules;
        // No PP is spent on the clock and none is asked for (plan 49's decision 6); one that knows nothing the clock has struggles
        if (move.Data == StruggleData) return b.Pokemon.Moves.Any(m => LiveMoves.Has(m.Data) && WhyNotMove(b, m, ignorePp: true) == null) ? LiveRefusal.ByTheRules : LiveRefusal.None;
        return WhyNotMove(b, move, ignorePp: true) == null ? LiveRefusal.None : LiveRefusal.ByTheRules;
    }

    /// <summary>
    /// Whether the Pokémon in a place has an attack that can hurt the one across from it: a move with damage of its own that
    /// it may use, that the other's types let through and that hasn't been seen to come to nothing on it. Nothing is rolled
    /// and nothing happens by asking.
    /// </summary>
    internal bool LiveTouches(Place who)
    {
        return At(who).Pokemon is { } p && p.Moves.Any(m => LiveTouches(who, m));
    }

    /// <summary>The same of one of its moves.</summary>
    internal bool LiveTouches(Place who, Move move)
    {
        var (user, foe) = (At(who), At(new Place(Other(who.Side), 0)));
        return user.Pokemon is { } p && foe.Pokemon is { } other && move.Data != StruggleData && move.Category != MoveCategory.Status && LiveMoves.Has(move.Data)
            && WhyNotMove(user, move, ignorePp: true) == null && DamageCalculator.Effectiveness(user, foe, move, Rules) > 0f && !comesToNothing.Contains((p, move.Data, other));
    }

    /// <summary>
    /// Whether the two that stand against each other are left to struggle, asked by the driver once they have done one
    /// another no harm for long (<see cref="LiveTimes.Deadlock"/>) and for as long as they stand there from then on: they
    /// are while neither has an attack that touches the other. It is said as it begins.
    /// </summary>
    internal void LiveDeadlock(bool asked)
    {
        var (mine, foe) = (At(new Place(BattleSide.Player, 0)), At(new Place(BattleSide.Enemy, 0)));
        bool now = asked && mine.IsActive && foe.IsActive && !LiveTouches(mine.Place) && !LiveTouches(foe.Place);
        if (now && !IsDeadlocked) Say(Text.Of("battle.neitherCanHurtTheOther"));
        IsDeadlocked = now;
    }

    /// <summary>
    /// A move lands: it is carried out by <see cref="Resolve"/>, as in a turn, on whoever its shape found
    /// (<paramref name="reaches"/>: the Pokémon across the field stood in it), and what follows an action follows it.
    /// A move that is its user's or the field's own needs nobody in its way. <paramref name="windingUp"/> is the move the
    /// Pokémon across the field is getting ready, which is what "still to act" comes to (Sucker Punch, a flinch);
    /// <paramref name="told"/> the tick this one was told; <paramref name="caller"/> the move that came to this one (<see cref="LiveCall"/>), and
    /// what it multiplies its damage by; <paramref name="forced"/> a move at full force (plan 49 · LB5).
    /// </summary>
    /// <returns>What it came to.</returns>
    internal LiveGave LiveUse(Place who, Move move, bool reaches, Move? windingUp, int told, Move? caller = null, int tenths = 10, bool forced = false)
    {
        var user = At(who);
        var actor = user.Pokemon;
        var v = user.Volatile;
        var across = At(new Place(Other(who.Side), 0));
        BeginLiveAction();
        liveTold = told;
        user.MovedThisTurn = true;
        across.MovedThisTurn = windingUp == null;
        if (windingUp != null && across.IsActive)
            waiting.Add(new Act { Choice = BattleChoice.Fight(across.Place, across.Pokemon!.Moves.IndexOf(windingUp), who), User = across, Actor = across.Pokemon, Move = windingUp, Target = user });

        ForgetTheLastUse(user);
        PaysForTheRush(user);
        if (actor!.Status == StatusCondition.Freeze && move.Data.ThawsUser)
        {
            actor.Status = StatusCondition.None;
            Say(Text.Of("battle.meltedTheIce", ("user", user.Name), ("move", move.DisplayName))).With(new StatusChanged(who, StatusCondition.None));
        }
        if (move.Data.Effect != "RaiseAtkWhenHit") v.Rage = false;
        v.DestinyBond = false;
        v.Grudge = false;

        var effect = EffectOf(move.Data);
        // What a move does of getting ready was its wind-up: it lands as the strike of its second turn
        var use = new MoveUse { User = user, Move = move, Effect = effect, Strikes = effect.Charge != null, MoveBefore = v.LastMove, Called = caller != null, DamageTenths = tenths };
        bool aimed = LiveIsAimed(who, move);
        use.Targets = aimed ? new List<Battler> { across } : ResolveTargets(user, move, null);
        if (caller == null)
        {
            if (user.IsPlayerSide && move.Data != StruggleData) Evolution.CountMoveUse(user.Pokemon!, move.Name);
            RememberTheMove(user, move, aimed ? across : null);
        }
        // (what it went up with is over, whoever it comes down on)
        if (move.Data.Effect == "SkyDrop") v.Lifting = across.Place;
        bool slept = across.IsActive && across.Pokemon!.Status == StatusCondition.Sleep;
        var sleeper = across.Pokemon;
        int had = sleeper?.CurrentHP ?? 0;

        outOfTheShape = aimed && !reaches;
        liveForced = forced;
        // (a move that is no hit goes about it in a way of its own, which may not ask whether it got there, and shows itself landing)
        if (outOfTheShape && (effect.Does != null || move.Category == MoveCategory.Status)) LandsOnNothing(use);
        else Drain(Resolve(use, caller ?? move, goesOn: move.Data.Effect == "Bide"));
        bool lost = outOfTheShape;
        outOfTheShape = liveForced = false;
        // A move another came to holds nobody to it (an Outrage, a Rollout): there is no telling it again
        if (caller != null && user.Pokemon == actor && !v.Recharging)
        {
            v.RampageTurns = v.UproarTurns = 0;
            Unlock(user);
        }

        // An attack that found its target and did nothing to it, with no guard up to say why, is known for it (LiveTouches)
        if (aimed && reaches && caller == null && move.Category != MoveCategory.Status && actor != null && sleeper != null)
        {
            if (sleeper.CurrentHP < had || use.Hits.Any(h => h.Strikes > 0)) comesToNothing.Remove((actor, move.Data, sleeper));
            else if (!use.Hits.Any(h => h.Protected || h.OutOfReach)) comesToNothing.Add((actor, move.Data, sleeper));
        }

        if (actor != null && failedOnTurn.TryGetValue(actor, out int before) && before != Turn) failedOnTurn.Remove(actor);
        foreach (var hit in use.Hits.Where(h => h.Touched && h.Dealt > 0 && h.Target != user)) struckAt[(int)hit.Target.Side] = Turn;
        // A hit wakes a sleeper, once everything that asks whether it slept has had its answer
        if (slept && across.Pokemon == sleeper && across.IsActive && sleeper!.Status == StatusCondition.Sleep && use.Hits.Any(h => h.Target == across && h.Touched && h.Dealt > 0))
            WakeUp(across, "battle.wokeUp");
        if (user.Pokemon == actor)
        {
            user.Turn.Acted = true;
            actedAt[(int)who.Side] = Turn;
        }
        bool failed = lost || actor == null || failedOnTurn.TryGetValue(actor, out int failedAt) && failedAt == Turn, struck = sleeper != null && sleeper.CurrentHP < had || use.Hits.Any(h => h.Target != user && h.Strikes > 0);
        EndLiveAction();
        return move.Category == MoveCategory.Status ? failed ? LiveGave.Nothing : LiveGave.AGift : struck && !lost ? LiveGave.ABlow : LiveGave.Nothing;
    }

    /// <summary>A move that is no hit with nobody in its shape: told, shown going past, and lost.</summary>
    private void LandsOnNothing(MoveUse use)
    {
        var user = use.User;
        var past = Say(Text.Of("battle.used", ("user", user.Name), ("move", use.Move.DisplayName))).With(new Lunged(user.Place, use.Move.Category));
        foreach (var t in use.Targets) past.With(Shown(user, t, use.Move, new MoveHit { Target = t, OutOfReach = true }));
        Say(Text.Of("battle.attackMissed", ("user", user.Name)));
        failedOnTurn[user.Pokemon!] = Turn;
        lastMoveShown = use.Move.Data;
        Unlock(user);
    }

    /// <summary>The marks a Pokémon's last use of a move left on it, which in turns go with the turn.</summary>
    private static void ForgetTheLastUse(Battler user)
    {
        var t = user.Turn;
        t.MoveFailed = t.AteBoosted = t.SheerForced = t.ParentalChild = t.HeadStrike = t.GemBoosted = t.PaddedTouch = false;
        user.Volatile.ItemWentOff = false;
    }

    /// <summary>What a turn does before each action.</summary>
    private void BeginLiveAction()
    {
        speedOrder = BySpeed();
        ejectPacks.Clear();
        mirrored.Clear();
        waiting.Clear();
    }

    /// <summary>What a turn does after each action.</summary>
    internal void EndLiveAction()
    {
        waiting.Clear();
        orderChanged = false;
        ranThisTurn = false;
        if (Result == BattleResult.None) ResolveFaints();
        if (Result == BattleResult.None) ItemsAfterTheAction();
        if (Result == BattleResult.None) SwitchInChecks();
        Drain(ItemsAfterTheEntry());
        WatchTheRed();
    }

    /// <summary>Whether a flinch has caught the Pokémon in a place, which is told and used up: its wind-up is broken.</summary>
    internal bool LiveFlinch(Place who)
    {
        var b = At(who);
        if (!b.Flinched) return false;
        b.Flinched = false;
        if (!b.IsActive) return false;
        Say(Text.Of("battle.flinched", ("user", b.Name)));
        LiveBroken(who);
        foreach (var e in BattleEffects.Of(b).ToList()) e.OnFlinch(this, b);
        return true;
    }

    /// <summary>A move never got to land: a rampage or an uproar it was part of is cut short, as by a turn lost.</summary>
    internal void LiveBroken(Place who)
    {
        var b = At(who);
        // (told again at once it lands, and nothing would be left to say that it was ever lost)
        b.Volatile.RampageTurns = 0;
        b.Volatile.UproarTurns = Math.Min(b.Volatile.UproarTurns, 1);
        Unlock(b);
        b.Turn.MoveFailed = true;
        if (b.Pokemon != null) failedOnTurn[b.Pokemon] = Turn;
    }

    /// <summary>A move aimed at nobody any more is spent: whatever its user was in the middle of for it is over, and it is back where it can be hit.</summary>
    internal void LiveSpent(Place who) => Unlock(At(who));

    /// <summary>Whether something that has come over a Pokémon since it told a move stops it (<see cref="KeptBack"/>), said as it does.</summary>
    internal bool LiveStopped(Place who, Move move) => At(who).IsActive && move.Data != StruggleData && KeptBack(At(who), move, asZMove: false);

    /// <summary>Whether a fit of paralysis or of love has just taken the Pokémon in a place, which is used up.</summary>
    internal bool LiveSeized(Place who) => seized.Remove(who);

    /// <summary>
    /// Whether what the Pokémon in a place was getting ready is over with what it was part of (a strike out of the air, the
    /// last of an Outrage), which is used up.
    /// </summary>
    internal bool LiveCutShort(Place who) => cutShort.Remove(who);

    /// <summary>
    /// Whether full force makes anything of a move: not of a share of what is left, a knock-out or what a blow gives back,
    /// which are whole on the clock whoever tells them, nor of a Bide.
    /// </summary>
    internal bool LiveForceTells(Move move) => !EffectOf(move.Data).WholeOnTheClock && move.Data.Effect != "Bide";

    /// <summary>The moves Spite and a Grudge have put further off since last asked, and by how long.</summary>
    internal List<(Place Who, MoveData Move, int Ticks)> LiveSetBacks()
    {
        var taken = setBacks.ToList();
        setBacks.Clear();
        return taken;
    }

    /// <summary>Whether a move has nothing left: never on the clock, where PP is neither spent nor asked for.</summary>
    private bool HasRunOut(Move move) => move.CurrentPP == 0 && !IsLive;

    private void SetBack(Battler b, Move move, double seconds)
    {
        setBacks.Add((b.Place, move.Data, LiveTimes.Ticks(seconds)));
        Say(Text.Of("battle.takesLongerToComeBack", ("target", b.Name), ("move", move.DisplayName)));
    }

    /// <summary>How many PP more than its one a move aimed at the Pokémon in a place would cost in a turn (Pressure).</summary>
    internal int LivePressure(Place who) => At(who).IsActive ? BattleEffects.Of(At(who)).Sum(e => e.ExtraPpUsed) : 0;

    // ---------------------------------------------------------------- the gauge, and whoever won't do as it is told (plan 49 · LB5)

    /// <summary>
    /// Whether a side has a Mega gauge: the player under rules and a run that have Mega Evolution, whatever they carry,
    /// since a mastered move is told at full force from it as well; a trainer only with a Key Stone.
    /// </summary>
    internal bool LiveHasAGauge(BattleSide side) =>
        Rules.MegaEvolution && !LaterMechanicsBarred && (side == BattleSide.Player || At(new Place(side, 0)).Trainer is { KeyStone: true });

    /// <summary>The Pokémon in a place Mega Evolves, its gauge full (<see cref="LiveBattle.MayMegaEvolve"/>).</summary>
    internal void LiveMegaEvolve(Place who)
    {
        BeginLiveAction();
        MegaEvolve(At(who));
        EndLiveAction();
    }

    /// <summary>The gauge is empty: the Pokémon in a place is as it was before it Mega Evolved, its ability with it, which doesn't act again as on entry.</summary>
    internal void LiveMegaOver(Place who)
    {
        var b = At(who);
        BeginLiveAction();
        if (GiveBackMega(b.Pokemon!, b)) Say(Text.Of("battle.megaOver", ("pokemon", b.Name))).With(Reshaping(b));
        // (strong winds or a strong sun that came with the Mega's own ability go with it)
        CheckStrongWeather(null);
        EndLiveAction();
    }

    /// <summary>One that fell Mega Evolved and has left the field is as it was, with nothing said.</summary>
    internal void LiveMegaForgotten(Pokemon fallen) => GiveBackMega(fallen, null);

    /// <summary>One Pokémon's Mega Evolution given back before the battle's end, which <see cref="TakeForm"/> gave.</summary>
    private bool GiveBackMega(Pokemon p, Battler? stands)
    {
        if (!beforeMega.Remove(p, out var was)) return false;
        p.ChangeForm(was.Form);
        p.AbilityName = was.Ability;
        if (stands == null) return true;
        stands.Volatile.Types = null;
        stands.Volatile.AddedType = null;
        // What it did as it came in it has done: Mega Evolving had wiped the marks, and the foe was Intimidated again as each Mega ended
        foreach (var (done, _) in EntryPhases) stands.Volatile.Announced |= done;
        stands.Volatile.Announced |= EntryCheck.Other;
        if (stands.Volatile.Original is { } o)
        {
            if (o.AbilityKept) o.AbilityName = p.AbilityName;
            if (o.StatsKept) (o.Attack, o.Defense, o.SpAttack, o.SpDefense, o.Speed) = (p.Attack, p.Defense, p.SpAttack, p.SpDefense, p.Speed);
        }
        return true;
    }

    /// <summary>A move is told at full force, which is said as it is.</summary>
    internal void LiveForce(Place who) => Say(Text.Of("battle.fullForce", ("pokemon", At(who).Name))).With(new StyleUsed(who, MoveStyle.Strong));

    /// <summary>
    /// Whether the player's Pokémon won't do what it has just been told: someone else's over the level the player commands
    /// (<see cref="Disobeys"/>), or a locked heart that breaks loose (<see cref="Unruly"/>), each by its own rolls, once for
    /// each move told. It may come to another of its moves instead, of those that have come back.
    /// </summary>
    internal bool LiveIgnores(Place who, ref Move move, Func<Move, bool> isBack)
    {
        var user = At(who);
        if (user.IsHeldToItsMove || !user.IsPlayerSide || !LockedOfMine(user) && !Obedience.IsOutsider(user.Pokemon!, Conditions.Player)) return false;
        BeginLiveAction();
        Battler? target = null;
        liveIsBack = isBack;
        bool ignores = Disobeys(user, ref move, ref target) || Unruly(user, ref move, ref target);
        liveIsBack = null;
        if (ignores)
        {
            LiveBroken(who);
            user.Volatile.LastMove = null;
            lastMoveShown = null;
        }
        EndLiveAction();
        return ignores;
    }

    // ---------------------------------------------------------------- what a mind asks (plan 49 · LB3)

    /// <summary>Whether a move told now would wait to get ready first, as far as anyone can see: a Solar Beam doesn't in the sun. Nothing happens by asking.</summary>
    internal bool LiveWaits(Move move) => TakesATurnToGetReady(move.Data) && !(EffectOf(move.Data).Charge is { NotInTheSun: true } && Field.WeatherInEffect == BattleWeather.Sun);

    /// <summary>Whether the last move of the Pokémon in a place came to nothing, at or after a tick.</summary>
    internal bool LiveFailedSince(Place who, int tick) => At(who).Pokemon is { } p && failedOnTurn.TryGetValue(p, out int failed) && failed >= tick;

    /// <summary>Whether a move costs its user its life (Explosion).</summary>
    internal static bool LiveCostsItsUser(MoveData move) => EffectOf(move).SelfKo;

    /// <summary>Whether a wild Pokémon could run now: nothing binds it or holds it there (<see cref="Flee"/>).</summary>
    internal bool LiveMayFlee(Place who)
    {
        var b = At(who);
        return b.IsActive && !IsTrainerBattle && b.Volatile is { BindTurns: <= 0, TrappedBy: null, Ingrained: false, OctolockedBy: null } && TaleHolds(b, forRunning: true) == null;
    }

    /// <summary>A wild Pokémon runs, which ends the battle.</summary>
    internal void LiveFlee(Place who)
    {
        BeginLiveAction();
        Flee(At(who));
        EndLiveAction();
    }

    // ---------------------------------------------------------------- the trainer's hands

    /// <summary>Something from the bag, a run, or a loose Pokémon calmed; what refuses it in a turn refuses it here, and is handed back.</summary>
    internal string? LiveAct(BattleChoice choice)
    {
        if (choice.Kind is not (ChoiceKind.Item or ChoiceKind.Run or ChoiceKind.Calm)) throw new ArgumentException($"{choice.Kind} is no act of the trainer's hands");
        if (WhyNot(choice) is { } refusal) return refusal;
        BeginLiveAction();
        var act = ToAct(choice);
        if (choice.Kind == ChoiceKind.Item) ExecuteItemUse(act.User, act);
        else if (choice.Kind == ChoiceKind.Calm) CalmDown(act.User);
        else TryRun(act.User);
        EndLiveAction();
        return null;
    }

    /// <summary>A Pokémon standing is called back and another of its team comes in.</summary>
    internal void LiveSwitch(Place who, int index)
    {
        BeginLiveAction();
        ExecuteSwitch(At(who), index);
        EndLiveAction();
    }

    /// <summary>Another of the team takes the place of one that fainted.</summary>
    internal void LiveSendIn(Place who, int index)
    {
        var place = At(who);
        if (place.IsActive || !CanSendIn(place, index)) return;
        var next = place.Roster!.Members[index];
        BeginLiveAction();
        Arrive(place, next, SentOutLine(place, next));
        EndLiveAction();
    }

    /// <summary>Whom a trainer of the other side sends in after a faint.</summary>
    internal int LivePick(Place who)
    {
        var place = At(who);
        int index = ControllerOf(place)?.ChooseReplacement(this, place) ?? -1;
        return CanSendIn(place, index) ? index : FirstAble(who);
    }

    // ---------------------------------------------------------------- what goes by its own time

    /// <summary>Everything on the field now that goes by a rule's time. Whoever keeps the clock starts a rule's time as it comes up here, and forgets it once it is gone.</summary>
    internal IEnumerable<Running> RunningNow()
    {
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var s = Field.Side(side);
            var at = new Place(side, 0);
            foreach (var (rule, count) in new[]
            {
                (Timed.Reflect, s.ReflectTurns), (Timed.LightScreen, s.LightScreenTurns), (Timed.AuroraVeil, s.AuroraVeilTurns), (Timed.Mist, s.MistTurns),
                (Timed.Safeguard, s.SafeguardTurns), (Timed.Tailwind, s.TailwindTurns), (Timed.LuckyChant, s.LuckyChantTurns), (Timed.Rainbow, s.RainbowTurns),
                (Timed.SeaOfFire, s.SeaOfFireTurns), (Timed.Swamp, s.SwampTurns), (Timed.Wish, Field.At(at).WishTurns), (Timed.Ahead, Field.At(at).DoomTurns),
                (Timed.Echo, echoes.Count(e => e.Target == at))
            })
                if (count > 0) yield return new(rule, at, null, count);
        }

        if (Field.Weather is not (BattleWeather.None or BattleWeather.Fog) && !Field.WeatherLasts) yield return new(Timed.Weather, WholeField, Field.Weather, Field.WeatherTurns);
        if (Field.Weather != BattleWeather.None) yield return new(Timed.WeatherWear, WholeField, Field.Weather, 1);
        foreach (var (rule, count) in new[]
        {
            (Timed.Terrain, Field.Terrain != null ? Field.TerrainTurns : 0), (Timed.TrickRoom, Field.TrickRoomTurns), (Timed.Gravity, Field.GravityTurns),
            (Timed.WonderRoom, Field.WonderRoomTurns), (Timed.MagicRoom, Field.MagicRoomTurns), (Timed.Tale, Field.Tale?.Turns ?? 0)
        })
            if (count > 0) yield return new(rule, WholeField, rule == Timed.Terrain ? Field.Terrain : rule == Timed.Tale ? Field.Tale!.Id : null, count);

        foreach (var b in AllBattlers)
        {
            if (!b.IsActive) continue;
            var p = b.Pokemon!;
            var v = b.Volatile;
            var t = b.Turn;
            Running Of(Timed rule, int count = 1) => new(rule, b.Place, p, count);

            switch (p.Status)
            {
                case StatusCondition.Poison or StatusCondition.Toxic or StatusCondition.Burn: yield return Of(BiteOf(p.Status)); break;
                case StatusCondition.Sleep:
                    yield return Of(Timed.Sleep, p.SleepTurns);
                    if (v.Nightmare) yield return Of(Timed.Nightmare);
                    if (ActiveFoes(b).Any(foe => Has(foe, "Bad Dreams"))) yield return Of(Timed.BadDreams);
                    break;
                case StatusCondition.Freeze: yield return Of(Timed.Freeze); break;
                case StatusCondition.Paralyze when !BattleEffects.Of(b).Any(e => e.PreventsIndirectDamage): yield return Of(Timed.Fit); break;
            }
            if (p.Status != StatusCondition.None) yield return Of(Timed.Affection);
            if (b.IsConfused) yield return Of(Timed.Confusion, b.ConfusionTurns);
            if (v.InLoveWith != null) yield return Of(Timed.Love);
            if (v.Recharging) yield return Of(Timed.Recharge);
            if (v.Cursed) yield return Of(Timed.Curse);
            if (v.SeededBy != null) yield return Of(Timed.LeechSeed);
            if (v.BindTurns > 0) yield return Of(Timed.Bind, v.BindTurns);
            if (v.SaltCured) yield return Of(Timed.SaltCure);
            if (v.SyrupBombBy != null) yield return Of(Timed.Syrup, v.SyrupBombTurns);
            if (v.OctolockedBy != null) yield return Of(Timed.Octolock);
            if (v.Loose) yield return Of(Timed.Loose);
            if (v.Ingrained || v.AquaRing) yield return Of(Timed.Roots);
            if (Field.Terrain == FieldCondition.GrassyTerrain) yield return Of(Timed.TerrainHeal);
            if (Field.Tale != null) yield return Of(Timed.TaleHeal);
            if (Field.Side(b.Side).SeaOfFire) yield return Of(Timed.SeaOfFireBurn);
            if (b.Ability?.Effect != null) yield return new(Timed.Ability, b.Place, b.Ability, 1);
            if (ItemEffectOf(b) != null)
            {
                yield return new(Timed.Item, b.Place, p.HeldItem, 1);
                yield return new(Timed.ItemHarm, b.Place, p.HeldItem, 1);
            }
            yield return Of(Timed.Shape);
            if (Has(b, "Slow Start") && !v.SlowStartEnded) yield return Of(Timed.SlowStart);

            foreach (var (rule, count) in new[]
            {
                (Timed.Taunt, v.TauntTurns), (Timed.HealBlock, v.HealBlockTurns), (Timed.Embargo, v.EmbargoTurns), (Timed.MagnetRise, v.MagnetRiseTurns),
                (Timed.Telekinesis, v.TelekinesisTurns), (Timed.Yawn, v.YawnTurns), (Timed.LockOn, v.LockOnTurns), (Timed.Charge, v.ChargeTurns),
                (Timed.Rampage, v.RampageTurns), (Timed.Uproar, v.UproarTurns), (Timed.Encore, v.Encored != null ? v.EncoreTurns + 1 : 0),
                (Timed.Disable, v.Disabled != null ? v.DisableTurns + 1 : 0), (Timed.Perish, v.PerishCount + 1)
            })
                if (count > 0) yield return Of(rule, count);

            // What is true "this turn", for as long as its own seconds last
            if (t.Protecting || t.Enduring || t.Shield != Shield.None) yield return Of(Timed.Guard);
            if (t.MagicCoat || t.Snatching) yield return Of(Timed.Coat);
            if (t.Powdered || t.Electrified || t.HelpingHand || t.HeatingBeak || t.ShellTrap) yield return Of(Timed.Mark);
            if (t.Roosting) yield return Of(Timed.Roost);
            if (t.TookDamage || b.TookCriticalHit) yield return Of(Timed.Blow, struckAt[(int)b.Side]);
            if (t.Acted) yield return Of(Timed.Acted, actedAt[(int)b.Side]);
            if (t.StatsRaised || t.StatsLowered) yield return Of(Timed.StagesMoved);
            if (t.HeadsUsed) yield return Of(Timed.HeadsUsed);
        }
    }

    /// <summary>
    /// What has come to its time runs, in the order a turn's end has its steps in and through those very steps
    /// (<see cref="EndOfTurn"/>, each asking <see cref="Due(Timed, Place)"/>), however few of them it is.
    /// </summary>
    internal void RunDue(HashSet<(Timed, Place)> now)
    {
        if (now.Count == 0 || Result != BattleResult.None) return;
        BeginLiveAction();
        due = now;
        foreach (var b in speedOrder.ToList()) if (b.IsActive) HoldsItLess(b);
        EndOfTurn();
        foreach (var b in AllBattlers) ForgetTheMoment(b);
        due = null;
        EndLiveAction();
    }

    /// <summary>What in turns is counted as its Pokémon tries to move: a sleep, a freeze's roll, a confusion, a recharge, a fit.</summary>
    private void HoldsItLess(Battler b)
    {
        var p = b.Pokemon!;
        // A sleeper is in the middle of nothing (SetUpNextTurn)
        if (p.Status == StatusCondition.Sleep && b.Volatile.RampageTurns > 0) b.Turn.MoveFailed = true;
        if (Due(Timed.Sleep, b) && p.Status == StatusCondition.Sleep)
        {
            if (UproarIsOn && !Has(b, "Soundproof")) WakeUp(b, "battle.theUproarWokeUp");
            else
            {
                p.SleepTurns = Math.Max(0, p.SleepTurns - BattleEffects.Of(b).Select(e => e.SleepCountdownRate).DefaultIfEmpty(1).Max());
                if (p.SleepTurns == 0) WakeUp(b, "battle.wokeUp");
            }
        }
        if (Due(Timed.Freeze, b) && p.Status == StatusCondition.Freeze && rng.Roll(RollKind.Thaw, 5) == 0)
        {
            p.Status = StatusCondition.None;
            Say(Text.Of("battle.thawedOut", ("user", b.Name))).With(new StatusChanged(b.Place, StatusCondition.None));
        }
        if (Due(Timed.Confusion, b) && b.IsConfused && --b.ConfusionTurns <= 0)
            Say(Text.Of("battle.snappedOutOfConfusion", ("user", b.Name))).With(Passing(b));
        if (Due(Timed.Recharge, b) && b.Volatile.Recharging)
        {
            b.Volatile.Recharging = false;
            Unlock(b);
        }
        // Paralysis's one in four and love's one in two, rolled by their own seconds in place of at every move
        if (Due(Timed.Fit, b) && p.Status == StatusCondition.Paralyze && rng.Roll(RollKind.FullParalysis, 4) == 0)
        {
            Say(Text.Of("battle.isParalyzedItCant", ("user", b.Name))).With(Moment(b, BattleMoment.Paralyzed));
            seized.Add(b.Place);
        }
        if (Due(Timed.Love, b) && b.Volatile.InLoveWith is { } beloved && rng.Roll(RollKind.Infatuation, 2) == 0)
        {
            Say(Text.Of("battle.isInLoveWith", ("user", b.Name), ("beloved", At(beloved).Name))).With(Moment(b, BattleMoment.Infatuated));
            Say(Text.Of("battle.isImmobilizedByLove", ("user", b.Name)));
            seized.Add(b.Place);
        }
    }

    /// <summary>What was true "this turn" and has had its seconds.</summary>
    private void ForgetTheMoment(Battler b)
    {
        var t = b.Turn;
        if (Due(Timed.Guard, b))
        {
            t.Protecting = t.Enduring = false;
            t.Shield = Shield.None;
        }
        if (Due(Timed.Coat, b)) t.MagicCoat = t.Snatching = false;
        if (Due(Timed.Mark, b)) t.Powdered = t.Electrified = t.HelpingHand = t.HeatingBeak = t.ShellTrap = false;
        if (Due(Timed.Roost, b)) t.Roosting = false;
        if (Due(Timed.Acted, b)) t.Acted = false;
        if (Due(Timed.StagesMoved, b)) t.StatsRaised = t.StatsLowered = false;
        if (Due(Timed.HeadsUsed, b)) t.HeadsUsed = false;
        if (Due(Timed.Blow, b))
        {
            t.TookDamage = b.TookCriticalHit = false;
            Array.Clear(t.PhysicalFrom);
            Array.Clear(t.SpecialFrom);
            t.LastPhysicalFrom = t.LastSpecialFrom = t.LastHitFrom = null;
            t.LastDamage = t.PhysicalTaken = t.SpecialTaken = 0;
        }
    }
}
