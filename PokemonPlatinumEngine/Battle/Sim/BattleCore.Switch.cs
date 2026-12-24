using PokemonPlatinumEngine.Core;
using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

// Coming onto the field and leaving it: a switch (with Pursuit catching whoever leaves), what lies in wait for the
// one that comes in (Toxic Spikes, Spikes, Stealth Rock), what acts on entry, being dragged out by Roar, leaving by
// one's own move (U-turn, Baton Pass, Healing Wish), and the replacement of whoever fainted.
public sealed partial class BattleCore
{
    /// <summary>Puts a Pokémon in a place on the field.</summary>
    private void SendIn(Battler place, Pokemon pokemon)
    {
        place.Pokemon = pokemon;
        OnEntered(place);
    }

    /// <param name="opening">It is one of the first out, so the battle's first turn is its first: afterwards a Pokémon's first turn is the one after it came in.</param>
    private void OnEntered(Battler place, bool opening = false)
    {
        place.ClearVolatile();
        place.Pokemon!.ResetStatStages();
        place.Pokemon.ToxicCounter = 0;
        CountFrom(place, opening);
        place.FoughtAgainst.Clear();
        foreach (var foe in EnemySlots.Where(b => b.IsActive))
            foreach (var mine in PlayerSlots.Where(b => b.IsActive)) foe.FoughtAgainst.Add(mine.Pokemon!);
        // The player's own that took part, for what a battle leaves on them (Burmy's cloak)
        if (place.IsPlayerSide && place.Trainer == null) sentOut.Add(place.Pokemon);
        // Illusion's disguise (plan 06 · R27b)
        TakeTheIllusion(place);
        // The Battle Palace knows whether it comes in at half its HP or less (plan 14 · B9)
        EnteredThePalace(place);
    }

    /// <summary>
    /// The turns a Pokémon's time on the field counts from (the original's <c>fakeOutTurnNumber</c>,
    /// <c>slowStartTurnNumber</c> and <c>truant</c>, set as it comes in): Fake Out works on its first turn alone,
    /// Slow Start counts five from it and Truant acts on it; and whether it came in holding an item, for Unburden.
    /// </summary>
    private void CountFrom(Battler place, bool opening = false)
    {
        var v = place.Volatile;
        v.EnteredOnTurn = Turn;
        v.FirstTurn = opening || IsLive ? Turn : Turn + 1;
        v.SlowStartTurn = v.FirstTurn;
        v.TruantParity = v.FirstTurn & 1;
        v.CanUnburden = place.Pokemon?.HeldItem != null;
        // Whatever its move came to before is forgotten as it comes in (Stomping Tantrum; Showdown's clearVolatile)
        if (place.Pokemon != null) failedOnTurn.Remove(place.Pokemon);
    }

    /// <summary>
    /// What a Pokémon takes with it from the others when it leaves or faints (<c>BattleSystem_UpdateAfterSwitch</c>,
    /// <c>BattleSystem_CleanupFaintedMon</c>): whoever it bound is free and whoever loved it no longer does; and,
    /// unless it passes the baton, whoever it trapped or took aim at is let go.
    /// </summary>
    /// <returns>
    /// What it tells whoever shows the battle: a love that ends here has no line of its own (plan 09 · L2), so the
    /// caller puts these on the line that tells of the leaving, or lets them stand in the log by themselves.
    /// </returns>
    private List<BattleEvent> LetGoOf(Battler leaving, bool passesTheBaton = false)
    {
        var told = new List<BattleEvent>();
        foreach (var other in AllBattlers.Where(b => b != leaving))
        {
            var v = other.Volatile;
            if (v.BoundBy == leaving.Place)
            {
                v.BoundBy = null;
                v.BindTurns = 0;
            }
            if (v.InLoveWith == leaving.Place)
            {
                v.InLoveWith = null;
                if (other.IsActive) told.Add(Passing(other));
            }
            if (passesTheBaton) continue;
            if (v.TrappedBy == leaving.Place) v.TrappedBy = null;
            if (v.OctolockedBy == leaving.Place) v.OctolockedBy = null;
            if (v.LockedOnBy == leaving.Place)
            {
                v.LockedOnBy = null;
                v.LockOnTurns = 0;
            }
        }
        return told;
    }

    /// <summary>What Baton Pass carries over, taken from a place as its Pokémon leaves it.</summary>
    private sealed record Baton(Volatiles State, Dictionary<StatType, int> Stages, int ConfusionTurns);

    private Baton? Withdraw(Battler place, bool passesTheBaton = false)
    {
        foreach (var e in BattleEffects.Of(place)) e.OnWithdraw(place);
        // Whoever loved it no longer does, and no line says so: the event stands by itself (plan 09 · L2)
        foreach (var told in LetGoOf(place, passesTheBaton)) Emit(told);
        var baton = passesTheBaton
            ? new Baton(place.Volatile.Passed(), new Dictionary<StatType, int>(place.Pokemon!.StatStages), place.ConfusionTurns)
            : null;
        // A Dynamax ends as its Pokémon leaves (plan 06 · R22; Showdown's dynamax onBeforeSwitchOut)
        Undynamax(place, said: false);
        ComeBack(place);
        // A Palafin that leaves in its Zero Form will be back as a hero (plan 06 · R19b)
        LeavesAHero(place);
        Revert(place);
        place.ClearVolatile();
        place.Pokemon!.ResetStatStages();
        place.Pokemon.ToxicCounter = 0;
        // The strong weather goes with the last who could bring it (plan 06 · R19b)
        CheckStrongWeather(place);
        return baton;
    }

    /// <summary>
    /// Puts back what a move changed for the battle (plan 06 · R5), as the original does by rebuilding a Pokémon's
    /// battle data from its party data whenever it comes in: its species and shape (Transform), its stats (Power
    /// Trick, Transform), its ability (Role Play, Skill Swap, Worry Seed, Transform) and its moves (Mimic,
    /// Transform). Sketch is for good and is left alone; a knocked-off item comes back only with the battle's end.
    /// </summary>
    private static void Revert(Battler place)
    {
        if (place.Volatile.Original is not { } o || place.Pokemon is not { } p) return;
        if (o.Species != null)
        {
            p.Species = o.Species;
            p.Form = o.Form;
        }
        if (o.NicknameGiven) p.Nickname = o.Nickname!;
        if (o.StatsKept)
        {
            p.Attack = o.Attack;
            p.Defense = o.Defense;
            p.SpAttack = o.SpAttack;
            p.SpDefense = o.SpDefense;
            p.Speed = o.Speed;
        }
        if (o.AbilityKept) p.AbilityName = o.AbilityName;
        if (o.Moves != null)
        {
            p.Moves.Clear();
            foreach (var (data, pp, ups) in o.Moves) p.Moves.Add(new Move(data, pp, ups));
        }
        else if (o.MoveSlots != null)
        {
            foreach (var (slot, (data, pp, ups)) in o.MoveSlots)
                if (slot < p.Moves.Count) p.Moves[slot] = new Move(data, pp, ups);
        }
        place.Volatile.Original = null;
    }

    /// <summary>What a move is about to change for the battle is kept the first time, so <see cref="Revert"/> can put it back.</summary>
    private static Original Keep(Battler place) => place.Volatile.Original ??= new Original();

    private void TakeUp(Battler place, Baton baton)
    {
        place.Volatile = baton.State;
        CountFrom(place);
        place.ConfusionTurns = baton.ConfusionTurns;
        foreach (var (stat, stage) in baton.Stages) place.Pokemon!.StatStages[stat] = stage;
    }

    /// <summary>The phases of the original's switch-in check, in its order, and the abilities each is for.</summary>
    private static readonly (EntryCheck Flag, string[] Abilities)[] EntryPhases =
    {
        (EntryCheck.Trace, new[] { "Trace" }),
        (EntryCheck.WeatherAbility, new[] { "Drizzle", "Sand Stream", "Drought", "Snow Warning", "Noonday", "Eclipse" }),
        (EntryCheck.Intimidate, new[] { "Intimidate" }),
        (EntryCheck.Download, new[] { "Download" }),
        (EntryCheck.Anticipation, new[] { "Anticipation" }),
        (EntryCheck.Forewarn, new[] { "Forewarn" }),
        (EntryCheck.Frisk, new[] { "Frisk" }),
        (EntryCheck.SlowStart, new[] { "Slow Start" }),
        (EntryCheck.MoldBreaker, new[] { "Mold Breaker" }),
        (EntryCheck.Pressure, new[] { "Pressure" })
    };

    /// <summary>
    /// <c>BattleSystem_TriggerEffectOnSwitch</c>: what acts on entry, phase by phase (Trace, the weather
    /// abilities, Intimidate, Download, Anticipation, Forewarn, Frisk, Slow Start, Mold Breaker, Pressure, the
    /// shape the weather or an item gives, the held item), over everyone from the fastest, each once per stay on
    /// the field (<see cref="Volatiles.Announced"/>). The original runs it as the Pokémon come in, after every
    /// move and at the start of every turn, so an ability gained by a Transform acts then, and Slow Start's five
    /// turns end at a turn's start.
    /// </summary>
    private void SwitchInChecks()
    {
        if (Result != BattleResult.None) return;
        // In the Great Marsh and Pal Park nobody is sent out: no ability has anyone to act on
        if (Kind is BattleKind.Safari or BattleKind.PalPark) return;
        var order = BySpeed();
        // Neutralizing Gas gone: said before the abilities it held act (plan 06 · R27b)
        GasGoes();
        // Primal Reversion before anything acts on entry (plan 06 · R20)
        PrimalReversions(order);
        // A Z-Power's heal waiting for whoever comes in (plan 06 · R21)
        HealReplacements();
        foreach (var (flag, abilities) in EntryPhases)
        {
            foreach (var b in order)
            {
                if (!b.IsActive || b.Ability is not { } ability || !abilities.Contains(ability.Name)) continue;
                var v = b.Volatile;
                if (flag == EntryCheck.SlowStart)
                {
                    // Said once as it comes in; and once more in the turn its five turns are up
                    if ((v.Announced & flag) == 0 && Turn <= v.SlowStartTurn)
                    {
                        v.Announced |= flag;
                        ability.Effect?.OnEntry(this, b);
                    }
                    if (!v.SlowStartEnded && (IsLive ? Field.TurnsSince(v.SlowStartTurn, Timed.SlowStart) >= 5 : Turn - v.SlowStartTurn == 5))
                    {
                        v.SlowStartEnded = true;
                        Say(Text.Of("battle.finallyGotGoing", ("pokemon", b.Name)));
                    }
                    continue;
                }
                if ((v.Announced & flag) != 0) continue;
                // Trace waits for a foe it can take an ability from
                if (flag == EntryCheck.Trace && (b.Pokemon!.HeldItem?.Name == "Griseous Orb" || Trace.Candidates(this, b).Count == 0)) continue;
                v.Announced |= flag;
                ability.Effect?.OnEntry(this, b);
                if (Result != BattleResult.None) return;
            }
        }

        // An Amulet Coin or Luck Incense on the field doubles the prize (SWITCH_IN_CHECK_STATE_AMULET_COIN)
        CheckAmuletCoin();
        CheckShapes(order);

        foreach (var b in order)
        {
            if (!b.IsActive) continue;
            var v = b.Volatile;
            // An ability of a later generation that acts on entry has no phase of its own and goes here
            if ((v.Announced & EntryCheck.Other) == 0 && b.Ability is { } ability && !EntryPhases.Any(p => p.Abilities.Contains(ability.Name)))
            {
                v.Announced |= EntryCheck.Other;
                ability.Effect?.OnEntry(this, b);
            }
            if ((v.Announced & EntryCheck.Item) == 0)
            {
                v.Announced |= EntryCheck.Item;
                BattleEffects.ItemOf(b)?.OnEntry(this, b);
                CheckConditionHooks(b, null);
            }
            if (Result != BattleResult.None) return;
        }
        // Commander (plan 06 · R27b)
        Commanders();
    }

    /// <summary>
    /// <c>BattleSystem_TriggerFormChange</c>: Castform (with Forecast), Cherrim (whatever its ability) and Arceus
    /// (with Multitype) take the shape the weather or their item gives them, fastest first.
    /// </summary>
    private void CheckShapes(IEnumerable<Battler> order)
    {
        foreach (var b in order)
        {
            if (!b.IsActive) continue;
            string? line = b.Pokemon!.Species.Name == "Cherrim" ? Shapes.Cherrim(this, b) : b.Ability?.Effect?.ChangeShape(this, b);
            if (line != null) Say(line).With(Reshaping(b));
            // The later games' shapes taken on entry, once a stay (plan 06 · R19b)
            if (b.IsActive) ShapeOnEntry(b);
        }
    }

    private void ExecuteSwitch(Battler place, int partyIndex)
    {
        if (!CanSendIn(place, partyIndex)) return;
        var outgoing = place.Pokemon!;
        var incoming = place.Roster!.Members[partyIndex];
        var back = Say(Link ? SidedRecall(place, outgoing) : place.Trainer == null ? Text.Of("battle.comeBack", ("pokemon", outgoing.DisplayName)) : Text.Of("battle.withdrew", ("trainer", place.Trainer.FullTitle), ("pokemon", outgoing.DisplayName)));

        // A foe that chose Pursuit catches it on its way out
        if (!Pursue(place)) back.With(new Recalled(place.Place));
        else if (Result != BattleResult.None) return;
        else if (place.IsActive) Emit(new Recalled(place.Place));

        // Knocked out before it could leave: the Pokémon chosen comes in all the same
        if (!place.IsActive) ResolveFaints();
        if (Result != BattleResult.None) return;
        if (place.Pokemon == outgoing && place.IsActive) Withdraw(place);
        Emit(new Left(place.Place));
        Arrive(place, incoming, SentOutLine(place, incoming));
    }

    /// <summary>A Pokémon takes a place in the middle of things: its line, what lies in wait for it, then what it does on entry.</summary>
    private void Arrive(Battler place, Pokemon incoming, string line, Baton? baton = null, Action? beforeEntryEffects = null, bool fromBall = true)
    {
        SendIn(place, incoming);
        if (baton != null) TakeUp(place, baton);
        var said = Say(line);
        if (!place.IsPlayerSide) said.With(Seen.Of(incoming));
        // The line tells what the newcomer brings: a condition it already had, a confusion passed to it (plan 09 · L2).
        // An ally that answered a call comes out of no ball (plan 14 · B5)
        Bringing(said.With(new Entered(place.Place, incoming, FromBall: fromBall)), place);
        // A Substitute passed by Baton Pass comes in with the Pokémon it now stands for, on the line that sends it out
        if (baton != null && place.HasSubstitute) said.With(new SubstituteChanged(place.Place, Up: true));
        SentOutTheLast(place, said);
        Hazards(place);
        if (place.IsActive) beforeEntryEffects?.Invoke();
        ResolveFaints();
        SwitchInChecks();
    }

    // ---------------------------------------------------------------- Pursuit

    /// <summary>
    /// <c>BtlCmd_TryPursuit</c>: every foe still to act this turn that chose Pursuit (and isn't asleep or frozen)
    /// uses it now, at double power, on the Pokémon that is leaving. It costs its PP and is that foe's action for
    /// the turn. Returns whether anyone did.
    /// </summary>
    private bool Pursue(Battler leaving)
    {
        // On the clock a Pursuit wound up lands where it was laid, like any move (plan 49 · LB1)
        if (IsLive) return false;
        bool any = false;
        foreach (var act in waiting.ToList())
        {
            if (Result != BattleResult.None || !leaving.IsActive) break;
            var foe = act.User;
            if (act.Choice.Kind != ChoiceKind.Fight || foe.Side == leaving.Side || !foe.IsActive || foe.Pokemon != act.Actor) continue;
            if (foe.Pokemon!.Status is StatusCondition.Sleep or StatusCondition.Freeze || Loafs(foe)) continue;

            var move = act.Move!;
            if (foe.Volatile.Encored != null && foe.Pokemon.Moves.FirstOrDefault(m => m.Data == foe.Volatile.Encored) is { } encored) move = encored;
            if (move.Data.Effect != "HitBeforeSwitch" || move.CurrentPP <= 0) continue;

            waiting.Remove(act);
            any = true;
            move.CurrentPP -= Math.Min(move.CurrentPP, 1 + BattleEffects.Of(leaving).Sum(e => e.ExtraPpUsed));
            foe.MovedThisTurn = true;
            foe.Volatile.LastMove = move.Data;
            if (BattleEffects.Of(foe).Any(e => e.LocksMoveChoice)) foe.ChoiceLock = move;

            var use = new MoveUse { User = foe, Move = Normalized(foe, move), Own = move.Data, Effect = EffectOf(move.Data), Boost = 20 };
            use.Targets.Add(leaving);
            use.Line = Say(Text.Of("battle.used", ("user", foe.Name), ("move", move.DisplayName)));
            leaving.Turn.SubstituteHit = false;
            Strike(use);
        }
        return any;
    }

    // ---------------------------------------------------------------- what lies in wait

    /// <summary>
    /// <c>subscript_hazards_check</c>: Toxic Spikes and Spikes for a Pokémon on the ground, then Stealth Rock for
    /// anyone. Magic Guard walks through all three. A Poison type on the ground takes the Toxic Spikes away.
    /// </summary>
    private void Hazards(Battler b)
    {
        // Heavy-Duty Boots walk over all of it, but a Poison type takes the Toxic Spikes up all the same (plan 06 · R28a)
        if (WalksInBoots(b)) return;
        Hurts(b);
        // Sticky Web after the rest, which Magic Guard doesn't walk through (plan 06 · R19b)
        CaughtInTheWeb(b);
    }

    private void Hurts(Battler b)
    {
        if (!b.IsActive) return;
        var side = Field.Side(b.Side);
        if (BattleEffects.Of(b).Any(e => e.PreventsIndirectDamage)) return;

        if (IsOnTheGround(b))
        {
            if (side.ToxicSpikes > 0)
            {
                if (b.HasType(PokemonType.Poison))
                {
                    side.ToxicSpikes = 0;
                    Say(Text.Of("battle.thePoisonSpikesDisappeared", ("team", TeamOf(b.Side)))).With(Now(b.Side, SideCondition.ToxicSpikes));
                }
                else if (!side.Safeguard)
                {
                    TryInflictStatus(b, side.ToxicSpikes >= 2 ? StatusCondition.Toxic : StatusCondition.Poison, null, false, By.Other);
                }
            }
            if (side.Spikes > 0 && b.IsActive)
                LoseHp(b, Formulas.Divide(b.Pokemon!.MaxHP, (5 - side.Spikes) * 2), Text.Of("battle.isHurtByThe", ("pokemon", b.Name)));
        }

        if (side.StealthRock && b.IsActive)
        {
            // By how the Rock type does against its types, with nothing else counted: 1/8 at an even matchup
            var mon = b.Pokemon!;
            float matchup = TypeChart.GetEffectiveness(PokemonType.Rock, mon.PrimaryType, mon.SecondaryType, Rules, Field.Inverse);
            int divisor = matchup switch { >= 4f => 2, >= 2f => 4, >= 1f => 8, >= 0.5f => 16, > 0f => 32, _ => 0 };
            if (divisor > 0) LoseHp(b, Formulas.Divide(mon.MaxHP, divisor), Text.Of("battle.pointedStonesDugInto", ("pokemon", b.Name)));
        }
        // G-Max Steelsurge's steel, as Stealth Rock by the Steel type (plan 06 · R22)
        SteelsurgeBites(b);
    }

    // ---------------------------------------------------------------- made to leave, and leaving by a move

    /// <summary>Someone of the place's party could come in for the Pokémon standing there.</summary>
    private bool HasReplacement(Battler place) => place.Roster != null && Enumerable.Range(0, place.Roster.Count).Any(i => CanSendIn(place, i));

    /// <summary>
    /// Roar and Whirlwind's doing in a trainer battle (<c>BtlCmd_TryWhirlwind</c>): one of the target's party that
    /// can fight and isn't out, picked by chance, takes its place.
    /// </summary>
    private void DragOut(Battler target)
    {
        var bench = target.Roster == null ? new List<Pokemon>()
            : Enumerable.Range(0, target.Roster.Count).Where(i => CanSendIn(target, i)).Select(i => target.Roster.Members[i]).ToList();
        if (bench.Count == 0 || InTheCommand(target)) return;
        // A Dynamaxed Pokémon stands its ground (plan 06 · R22; Showdown's dynamax onDragOut)
        if (HoldsItsGroundDynamaxed(target)) return;
        var dragged = bench[rng.Roll(RollKind.DraggedOut, bench.Count)];

        Withdraw(target);
        Emit(new Recalled(target.Place));
        Emit(new Left(target.Place));
        Arrive(target, dragged, Text.Of("battle.wasDraggedOut", ("pokemon", Narration.Sided(target.Side, dragged.DisplayName, Text.Of("battle.foe", ("pokemon", dragged.DisplayName))))));
    }

    /// <summary>The party member that takes a place, asked of whoever chooses for its side; null when nobody can.</summary>
    private Pokemon? picked;

    private IEnumerable<BattleRequest> PickReplacement(Battler place)
    {
        picked = null;
        if (!HasReplacement(place)) yield break;

        int index;
        if (ControllerOf(place) is { } controller) index = controller.ChooseReplacement(this, place);
        // In the Battle Arena the next of the team comes in by itself (plan 14 · B9)
        else if (TurnLimit > 0) index = -1;
        else
        {
            yield return new ReplacementRequest(place.Place);
            index = answer[0].SwitchTo;
        }
        if (CanSendIn(place, index)) picked = place.Roster!.Members[index];
        // Whoever chooses must name someone who can come: the next able one otherwise
        else picked = NextFromRoster(place, SlotsOf(place.Side).Select(b => b.Pokemon).Concat(OnTheWheel(place.Side)));
    }

    /// <summary>A link battle's recall (plan 28 · I3): "Come back!" to the one recalling, "X withdrew" to the other player.</summary>
    private string SidedRecall(Battler place, Pokemon outgoing) => Narration.Sided(place.Side, Text.Of("battle.comeBack", ("pokemon", outgoing.DisplayName)),
        Text.Of("battle.withdrew", ("trainer", place.Trainer?.FullTitle ?? PlayerTitle), ("pokemon", outgoing.DisplayName)));

    /// <summary>A link battle's send-out (plan 28 · I3): "Go!" to the one sending, "X sent out" to the other player.</summary>
    private string SidedSendOut(Battler place, Pokemon incoming) => Narration.Sided(place.Side, Text.Of("battle.go", ("pokemon", ShownAs(place, incoming))),
        Text.Of("battle.sentOut", ("trainer", place.Trainer?.FullTitle ?? PlayerTitle), ("pokemon", ShownAs(place, incoming))));

    private string SentOutLine(Battler place, Pokemon incoming) =>
        Link ? SidedSendOut(place, incoming) : place.Trainer == null ? Text.Of("battle.go", ("pokemon", GoesOutAs(place, incoming))) : Text.Of("battle.sentOut", ("trainer", place.Trainer.FullTitle), ("pokemon", ShownAs(place, incoming)));

    /// <summary>
    /// A Pokémon leaves by its own move once the move is done: U-turn brings it back (Pursuit can catch it), Baton
    /// Pass hands its state on, and Healing Wish and Lunar Dance, having cost it everything, make whoever comes
    /// next whole. The replacement is picked there and then, in the middle of the turn.
    /// </summary>
    private IEnumerable<BattleRequest> Leave(MoveUse use)
    {
        if (use.Leaves == Leaving.No || Result != BattleResult.None) yield break;
        var place = use.User;
        bool wished = use.Leaves is Leaving.MakesAWish or Leaving.DancesAway;
        if (!wished && (!place.IsActive || !HasReplacement(place))) yield break;

        if (use.Leaves == Leaving.Returns)
        {
            // Whose Pokémon it is: a partner's goes back to the partner, not to the player beside them
            Say(Text.Of("battle.wentBackTo", ("pokemon", place.Name), ("trainer", place.Trainer?.Name ?? playerName)));
            if (Pursue(place))
            {
                if (Result != BattleResult.None) yield break;
                if (!place.IsActive)
                {
                    ResolveFaints();
                    yield break;
                }
            }
        }

        foreach (var request in PickReplacement(place)) yield return request;
        if (picked == null) yield break;
        var incoming = picked;

        Baton? baton = null;
        if (place.IsActive)
        {
            baton = use.Leaves == Leaving.ShedsItsTail ? HandOnTheDoll(place) : Withdraw(place, use.Leaves == Leaving.PassesTheBaton);
            Emit(new Recalled(place.Place));
            Emit(new Left(place.Place));
        }

        Arrive(place, incoming, SentOutLine(place, incoming), baton, beforeEntryEffects: !wished ? null : () =>
        {
            var p = place.Pokemon!;
            p.Status = StatusCondition.None;
            p.SleepTurns = 0;
            p.ToxicCounter = 0;
            if (use.Leaves == Leaving.DancesAway) foreach (var m in p.Moves) m.RestorePP();
            Emit(new StatusChanged(place.Place, StatusCondition.None));
            if (p.CurrentHP < p.MaxHP)
            {
                p.CurrentHP = p.MaxHP;
                Say(use.Leaves == Leaving.DancesAway ? Text.Of("battle.becameCloakedInMystical", ("pokemon", place.Name)) : Text.Of("battle.theHealingWishCame", ("pokemon", place.Name)))
                    .With(new HpChanged(place.Place, p.CurrentHP, Healed: true));
            }
            else Say(use.Leaves == Leaving.DancesAway ? Text.Of("battle.becameCloakedInMystical", ("pokemon", place.Name)) : Text.Of("battle.theHealingWishCame", ("pokemon", place.Name)));
        });
    }

    // ---------------------------------------------------------------- after a faint

    /// <summary>Fills the places of fainted Pokémon from the bench: trainers send theirs, the player picks. Whoever comes in meets what lies in wait, so this goes round until nobody is missing.</summary>
    private IEnumerable<BattleRequest> ReplaceFainted()
    {
        for (int round = 0; round < 12 && Result == BattleResult.None; round++)
        {
            var entered = new List<Battler>();

            // The foes first, each trainer's Pokémon picked as the AI picks after a faint
            foreach (var place in EnemySlots.Where(b => !b.IsActive && b.Roster != null))
            {
                foreach (var request in PickReplacement(place)) yield return request;
                if (picked == null) continue;
                var next = picked;
                // Battle Style Shift: the player may switch before it comes in (plan 08 · P1)
                foreach (var request in OfferSwitch(place, next)) yield return request;
                if (Result != BattleResult.None) yield break;
                entered.Add(place);
                SendIn(place, next);
                var sent = Bringing(Say(SentOutLine(place, next)).With(Seen.Of(next)).With(new Entered(place.Place, next, FromBall: true)), place);
                SentOutTheLast(place, sent);
            }

            // A raid's fallen raiders stand again, each with their own (plan 33 · GL3)
            if (round == 0) TheRaidersStandAgain(entered);
            // Then each empty place of the player's side (the partner's too), while there is anyone left to send
            foreach (var place in PlayerSlots.Where(b => !b.IsActive && !IsRaid))
            {
                foreach (var request in PickReplacement(place)) yield return request;
                if (picked == null) continue;
                var chosen = picked;
                entered.Add(place);
                SendIn(place, chosen);
                Bringing(Say(SentOutLine(place, chosen)).With(new Entered(place.Place, chosen, FromBall: true)), place);
            }

            if (entered.Count == 0) yield break;
            speedOrder = BySpeed();
            foreach (var place in speedOrder.Where(entered.Contains)) Hazards(place);
            ResolveFaints();
            if (Result != BattleResult.None) yield break;
            SwitchInChecks();
            ResolveFaints();
            // An Eject Pack and a Mirror Herb take up what the newcomers' coming in did (plan 06 · R28b)
            if (Result == BattleResult.None)
                foreach (var request in ItemsAfterTheEntry()) yield return request;
        }
    }

    /// <summary>
    /// Battle Style Shift (plan 08 · P1): the original's <c>BattleControllerPlayer_ReplaceFainted</c> loads
    /// <c>subscript_replace_fainted</c> with the offer when the style is Shift, the battle isn't a double, a link or
    /// the Frontier's (<c>BATTLE_TYPE_FORCED_SET_MODE</c>), the player's Pokémon still stands and someone could come
    /// in for it. The trainer's next Pokémon is picked first, the line asks, and a switch made there is played as
    /// <c>subscript_switch_pokemon</c> plays it (the recall, the newcomer out, what lies in wait for it, a faint)
    /// before the foe's Pokémon is sent out. Only for a player answered from outside, and only under
    /// <see cref="OffersSwitch"/>.
    /// </summary>
    private IEnumerable<BattleRequest> OfferSwitch(Battler foe, Pokemon upcoming)
    {
        if (!OffersSwitch || !IsSingle || IsRotation || !IsTrainerBattle || Frontier || foe.Trainer == null) yield break;
        var mine = PlayerSlots[0];
        if (!mine.IsActive || mine.Trainer != null || ControllerOf(mine) != null || !HasReplacement(mine)) yield break;

        Say(Text.Of("battle.hasComingOutNext", ("trainer", foe.Trainer.FullTitle), ("pokemon", upcoming.DisplayName)));
        yield return new SwitchOfferRequest(mine.Place, upcoming);
        var chosen = answer[0];
        if (chosen.Kind != ChoiceKind.Switch || !CanSendIn(mine, chosen.SwitchTo)) yield break;

        var outgoing = mine.Pokemon!;
        var incoming = mine.Roster!.Members[chosen.SwitchTo];
        Say(Text.Of("battle.comeBack", ("pokemon", outgoing.DisplayName))).With(new Recalled(mine.Place));
        Withdraw(mine);
        Emit(new Left(mine.Place));
        SendIn(mine, incoming);
        Bringing(Say(SentOutLine(mine, incoming)).With(new Entered(mine.Place, incoming, FromBall: true)), mine);
        Hazards(mine);
        ResolveFaints();
    }

    /// <summary>The next Pokémon of a place's roster that can fight and isn't already out.</summary>
    private static Pokemon? NextFromRoster(Battler place, IEnumerable<Pokemon?> exclude)
    {
        var used = exclude.Where(p => p != null).ToHashSet();
        return place.Roster?.Members.FirstOrDefault(p => !p.IsFainted && !used.Contains(p));
    }
}
