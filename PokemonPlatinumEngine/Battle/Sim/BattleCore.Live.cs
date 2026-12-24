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
    Asleep, Frozen, Recharging, Loafing,
    /// <summary>It is in the middle of another move (a rampage, an uproar, Rollout).</summary>
    Held,
    /// <summary>What refuses a move in a turn refuses it here (<see cref="BattleCore.WhyNotMove"/>, PP aside).</summary>
    ByTheRules,
    /// <summary>A move the clock has no way of its own for yet (<see cref="BattleCore.NotOnTheClock"/>).</summary>
    NotOnTheClock,
    /// <summary>The move hasn't come back yet.</summary>
    Cooldown,
    /// <summary>The Pokémon is winding up, side-stepping, stunned, or on its way back into its ball.</summary>
    Busy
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

    /// <summary>The tick each place's Pokémon last took a move's damage and last used a move, by the place's number.</summary>
    private readonly int[] struckAt = new int[2], actedAt = new int[2];

    private static readonly Place WholeField = new(BattleSide.Player, 0);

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
        if (!Rules.ModernDamageFormula) throw new ArgumentException("A battle on the clock is fought by the modern rules alone");
        if (Format != BattleFormat.Single || Partner != null) throw new ArgumentException("A battle on the clock is one against one");
        if (Frontier || Link || Palace || TurnLimit > 0 || Staged || WatchTurns > 0 || FleeAfterTurns > 0 || Kind is not (BattleKind.Normal or BattleKind.Rogue))
            throw new ArgumentException("A battle with terms of its own is fought in turns");
        if (rng is not BattleRandom) throw new ArgumentException("A battle on the clock is given its generator: its seed is half its record");

        clock = times;
        Field.LiveTicks = times.Of;
        speedOrder = BySpeed();
        Intro();
        Drain(ItemsAfterTheEntry());
    }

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

    /// <summary>
    /// Moves the clock has no way of its own for yet: those that use another move, which would land with no shape of its
    /// own; those a turn's order is made of; and the one-hit knockouts, whose whole cost is the roll the clock doesn't
    /// make. Plan 49 · LB2's table gives each a row or leaves it here.
    /// </summary>
    internal static readonly HashSet<string> NotOnTheClock = new()
    {
        "CallRandomMove", "CopyMove", "UseRandomLearnedMoveSleep", "UseRandomAllyMove", "UseLastUsedMove", "UseMoveFirst", "NaturePower", "Instruct",
        "Bide", "SkyDrop", "ShellTrap", "OneHitKo"
    };

    /// <summary>Whom a move is meant for as its user makes it (a Ghost's Curse), and whether in turns it takes one to get ready.</summary>
    internal (MoveTarget Target, bool GetsReady) LiveAim(Place who, Move move)
    {
        var effect = EffectOf(move.Data);
        return (effect.TargetFor(At(who), move.Target), effect.Charge != null);
    }

    /// <summary>
    /// Whether the Pokémon in a place may use a move now, the clock's own reasons aside. Which conditions stop it here is
    /// the least there is (asleep, frozen, recharging, loafing): what they do on the clock is plan 49 · LB2's.
    /// </summary>
    internal LiveRefusal LiveRefusalOf(Place who, Move move)
    {
        var b = At(who);
        if (!b.IsActive) return LiveRefusal.Down;
        var v = b.Volatile;
        // (Snore and the moves that thaw their user among the rest, until LB2 says what they do here)
        if (b.Pokemon!.Status == StatusCondition.Sleep) return LiveRefusal.Asleep;
        if (b.Pokemon.Status == StatusCondition.Freeze) return LiveRefusal.Frozen;
        if (v.Recharging) return LiveRefusal.Recharging;
        if (Loafs(b)) return LiveRefusal.Loafing;
        if (b.IsHeldToItsMove) return v.LockedMove == move.Data ? LiveRefusal.None : LiveRefusal.Held;
        if (move.Data.Effect is { } effect && NotOnTheClock.Contains(effect)) return LiveRefusal.NotOnTheClock;
        // No PP is spent on the clock and none is asked for (plan 49's decision 6)
        if (move.Data == StruggleData) return b.Pokemon.Moves.Any(m => WhyNotMove(b, m, ignorePp: true) == null) ? LiveRefusal.ByTheRules : LiveRefusal.None;
        return WhyNotMove(b, move, ignorePp: true) == null ? LiveRefusal.None : LiveRefusal.ByTheRules;
    }

    /// <summary>
    /// A move lands: it is carried out by <see cref="Resolve"/>, as in a turn, on whoever its shape found
    /// (<paramref name="reaches"/>: the Pokémon across the field stood in it), and what follows an action follows it.
    /// A move that is its user's or the field's own needs nobody in its way. <paramref name="windingUp"/> is the move the
    /// Pokémon across the field is getting ready, which is what "still to act" comes to (Sucker Punch, a flinch).
    /// </summary>
    internal void LiveUse(Place who, Move move, bool reaches, Move? windingUp)
    {
        var user = At(who);
        var actor = user.Pokemon;
        var v = user.Volatile;
        var across = At(new Place(Other(who.Side), 0));
        BeginLiveAction();
        user.MovedThisTurn = true;
        across.MovedThisTurn = windingUp == null;
        if (windingUp != null && across.IsActive)
            waiting.Add(new Act { Choice = BattleChoice.Fight(across.Place, across.Pokemon!.Moves.IndexOf(windingUp), who), User = across, Actor = across.Pokemon, Move = windingUp, Target = user });

        ForgetTheLastUse(user);
        PaysForTheRush(user);
        if (move.Data.Effect != "RaiseAtkWhenHit") v.Rage = false;
        v.DestinyBond = false;
        v.Grudge = false;

        var effect = EffectOf(move.Data);
        // What a move does of getting ready was its wind-up: it lands as the strike of its second turn
        var use = new MoveUse { User = user, Move = move, Effect = effect, Strikes = effect.Charge != null, MoveBefore = v.LastMove };
        bool aimed = LiveShapes.IsAimed(effect.TargetFor(user, move.Target));
        use.Targets = aimed ? new List<Battler> { across } : ResolveTargets(user, move, null);
        if (user.IsPlayerSide && move.Data != StruggleData) Evolution.CountMoveUse(user.Pokemon!, move.Name);
        RememberTheMove(user, move, aimed ? across : null);

        outOfTheShape = aimed && !reaches;
        // (a move that is no hit goes about it in a way of its own, which may not ask whether it got there, and shows itself landing)
        if (outOfTheShape && (effect.Does != null || move.Category == MoveCategory.Status)) LandsOnNothing(use);
        else Drain(Resolve(use, move, goesOn: false));
        outOfTheShape = false;

        if (actor != null && failedOnTurn.TryGetValue(actor, out int failed) && failed != Turn) failedOnTurn.Remove(actor);
        foreach (var hit in use.Hits.Where(h => h.Touched && h.Dealt > 0 && h.Target != user)) struckAt[(int)hit.Target.Side] = Turn;
        if (user.Pokemon == actor)
        {
            user.Turn.Acted = true;
            actedAt[(int)who.Side] = Turn;
        }
        EndLiveAction();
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
    private void EndLiveAction()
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
        Unlock(b);
        b.Turn.MoveFailed = true;
        if (b.Pokemon != null) failedOnTurn[b.Pokemon] = Turn;
    }

    // ---------------------------------------------------------------- the trainer's hands

    /// <summary>Something from the bag, or a run; what refuses it in a turn refuses it here, and is handed back.</summary>
    internal string? LiveAct(BattleChoice choice)
    {
        if (choice.Kind is not (ChoiceKind.Item or ChoiceKind.Run)) throw new ArgumentException($"{choice.Kind} is no act of the trainer's hands");
        if (WhyNot(choice) is { } refusal) return refusal;
        BeginLiveAction();
        var act = ToAct(choice);
        if (choice.Kind == ChoiceKind.Item) ExecuteItemUse(act.User, act);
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
            }
            if (p.Status != StatusCondition.None) yield return Of(Timed.Affection);
            if (b.IsConfused) yield return Of(Timed.Confusion, b.ConfusionTurns);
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

    /// <summary>What in turns is counted as its Pokémon tries to move: a sleep, a freeze's roll, a confusion, a recharge.</summary>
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
