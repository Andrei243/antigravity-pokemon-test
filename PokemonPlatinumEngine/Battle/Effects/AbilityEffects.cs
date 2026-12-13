using PokemonPlatinumEngine.Core;
using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Effects;

// What each ability does in battle, following Platinum (plan 06 · R7 completed the 123). AbilityDatabase pairs them
// with names and descriptions. Small building blocks first, then the abilities that need their own code. An ability
// whose whole effect is a bonus inside the damage formula (Technician, Guts, Thick Fat, Overgrow…) has no code here:
// DamageCalculator applies each by name in the original's own place and order. An ability that works only in the
// field (Pickup, Stench…) is a bare FlagEffect, so it counts as run; its field code goes by its name.

/// <summary>Can't be given one or more major status conditions (Immunity, Insomnia, Limber, Water Veil...).</summary>
internal sealed class StatusImmunity(params StatusCondition[] blocked) : BattleEffect
{
    public override bool BlocksStatus(Battler self, StatusCondition status) => blocked.Contains(status);
}

/// <summary>Moves of one type heal a quarter of its HP instead of hurting it (Volt Absorb, Water Absorb).</summary>
internal sealed class AbsorbType(PokemonType type) : BattleEffect
{
    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness)
    {
        if (move.Type != type || attacker == self) return false;
        var p = self.Pokemon!;
        // (under a Heal Block of the later rules the move is still taken in, and heals nothing: Ruleset.HealBlockStopsEveryHeal)
        if (p.CurrentHP >= p.MaxHP || ctx.HealBlocked(self)) ctx.Announce(Text.Of("battle.madeUseless", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self)), ("move", move.DisplayName)));
        else ctx.RestoreHp(self, p.MaxHP / 4, Text.Of("battle.restoredItsHp", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
        return true;
    }
}

/// <summary>Takes less from a super-effective hit, once the types have had their say (Filter, Solid Rock).</summary>
internal sealed class DamageShield(Func<Move, float, bool> applies, float factor) : BattleEffect
{
    public override float IncomingDamageMultiplier(Battler self, Battler attacker, Move move, float effectiveness) =>
        applies(move, effectiveness) ? factor : 1f;
}

/// <summary>A contact move against it may give the attacker a status (Static, Flame Body, Poison Point, Effect Spore).</summary>
internal sealed class ContactStatus(int chancePercent, params StatusCondition[] statuses) : BattleEffect
{
    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (!move.Data.MakesContact || !attacker.IsActive || attacker.Pokemon!.Status != StatusCondition.None) return;
        if (ctx.Random.Roll(RollKind.AbilityChance, 100) >= chancePercent) return;
        ctx.TryInflictStatus(attacker, statuses[ctx.Random.Roll(RollKind.AbilityPick, statuses.Length)], self);
    }
}

/// <summary>
/// Effect Spore. In Platinum it is a <see cref="ContactStatus"/> like Static: three times in ten, and then poison,
/// paralysis or sleep alike, two draws that are left exactly as they were. By the later rules
/// (<see cref="Ruleset.EffectSporeOutOfAHundred"/>; Showdown's <c>effectspore</c>) it does nothing to whoever powder
/// can't reach (a Grass type, a holder of Overcoat, a wearer of Safety Goggles: <c>runStatusImmunity('powder')</c>),
/// and one draw of a hundred gives sleep on 0 to 10, paralysis on 11 to 20 and poison on 21 to 29.
/// </summary>
internal sealed class EffectSpore : BattleEffect
{
    private static readonly ContactStatus Platinums = new(30, StatusCondition.Poison, StatusCondition.Paralyze, StatusCondition.Sleep);

    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (!ctx.Rules.EffectSporeOutOfAHundred)
        {
            Platinums.AfterHit(ctx, self, attacker, move, damage, critical);
            return;
        }
        if (!move.Data.MakesContact || !attacker.IsActive || attacker.Pokemon!.Status != StatusCondition.None) return;
        if (PowderCantReach(ctx, attacker)) return;
        int roll = ctx.Random.Roll(RollKind.AbilityChance, 100);
        if (roll >= 30) return;
        ctx.TryInflictStatus(attacker, roll < 11 ? StatusCondition.Sleep : roll < 21 ? StatusCondition.Paralyze : StatusCondition.Poison, self);
    }

    /// <summary>Whoever powder can't reach: a Grass type where the rules say so (Generation 6 on), Overcoat in force, Safety Goggles in force.</summary>
    private static bool PowderCantReach(IBattleContext ctx, Battler b) =>
        (ctx.Rules.GrassTypesIgnorePowder && b.HasType(PokemonType.Grass)) || b.Ability?.Name == "Overcoat" || BattleEffects.HoldEffectOf(b) == "SafetyGoggles";
}

/// <summary>Its stats can't be lowered by other Pokémon (all of them, or one).</summary>
internal sealed class StatGuard(StatType? only = null) : BattleEffect
{
    public override bool BlocksStatDrop(Battler self, StatType stat) => only == null || only == stat;
}

/// <summary>An ability with no effect beyond a flag the engine reads, and perhaps a line on entering.</summary>
internal sealed class FlagEffect : BattleEffect
{
    public bool NoCrits, NoRecoil, NoConfusion, NoFlinch, BreakAbilities, Unaware, Adaptability, Escapes, Anchored, NoRomance, FiveHits, KeepsHeldItem;
    public bool Loafs, Stalls, EatsEarly, PoisonHeals, Normalizes, Klutz, SlowStart, Unburden;
    public int CritBonus, SideEffectMultiplier = 1, PpPressure, SleepRate = 1;
    public float Accuracy = 1f;
    public PokemonType? Draws;

    /// <summary>Said as the holder comes in ("{0} breaks the mold!"); a {1} in it names the ability, and tells of it.</summary>
    public string? EntryLine;

    public override bool PreventsCriticalHits => NoCrits;
    public override bool PreventsRecoil => NoRecoil;
    public override bool BlocksConfusion => NoConfusion;
    public override bool BlocksFlinch => NoFlinch;
    public override bool IgnoresTargetAbility => BreakAbilities;
    public override bool AlwaysEscapes => Escapes;
    public override bool HoldsItsGround => Anchored;
    public override bool AlwaysHitsFiveTimes => FiveHits;
    public override bool KeepsItem => KeepsHeldItem;
    public override bool BlocksInfatuation => NoRomance;
    public override bool IgnoresOthersStatStages => Unaware;
    public override float? StabOverride => Adaptability ? 2f : null;
    public override int CritStageBonus => CritBonus;
    public override int SideEffectChanceMultiplier => SideEffectMultiplier;
    public override int ExtraPpUsed => PpPressure;
    public override int SleepCountdownRate => SleepRate;
    public override float AccuracyMultiplier(Battler self, Move move) => Accuracy;
    public override bool LoafsEveryOtherTurn => Loafs;
    public override bool MovesLast => Stalls;
    public override bool EatsBerriesEarly => EatsEarly;
    public override bool HealsWithPoison => PoisonHeals;
    public override bool NormalizesMoves => Normalizes;
    public override bool IgnoresHeldItem => Klutz;
    public override bool StartsSlow => SlowStart;
    public override bool SpeedsUpUnburdened => Unburden;
    public override bool DrawsMovesOf(PokemonType type) => Draws == type;

    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        if (EntryLine != null)
        {
            string line = Text.Of(EntryLine);
            ctx.Announce(string.Format(line, self.Name, line.Contains("{1}") ? ctx.AbilityOf(self) : null));
        }
    }
}

// ---------------------------------------------------------------- abilities with their own code

internal sealed class Intimidate : BattleEffect
{
    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        foreach (var foe in ctx.ActiveFoes(self).ToList())
        {
            ctx.Announce(Text.Of("battle.cutsAttack", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self)), ("foe", foe.Name)));
            int before = foe.Pokemon!.StatStages.GetValueOrDefault(StatType.Attack);
            ctx.ChangeStat(foe, StatType.Attack, -1, self, announceFailure: true);
            // An Adrenaline Orb answers it (plan 06 · R28a)
            LaterItems.Intimidated(ctx, foe, before);
        }
    }
}

internal sealed class Download : BattleEffect
{
    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        var foes = ctx.ActiveFoes(self).ToList();
        if (foes.Count == 0) return;
        int def = foes.Sum(f => f.Pokemon!.GetEffectiveStat(StatType.Defense));
        int spDef = foes.Sum(f => f.Pokemon!.GetEffectiveStat(StatType.SpDefense));
        ctx.ChangeStat(self, def < spDef ? StatType.Attack : StatType.SpAttack, 1, self);
    }
}

/// <summary>
/// Trace (<c>SWITCH_IN_CHECK_STATE_TRACE</c>): the holder takes a foe's ability as it comes in, drawn between two
/// foes that have one it can take, never Forecast, Trace or Multitype; the ability taken acts on entry as its own
/// would, and is given back when the holder leaves.
/// </summary>
internal sealed class Trace : BattleEffect
{
    /// <summary>The foes whose ability the holder could take (<c>ChooseTraceTarget</c>).</summary>
    internal static List<Battler> Candidates(IBattleContext ctx, Battler self) =>
        ctx.ActiveFoes(self).Where(f => f.Pokemon!.AbilityName is { } a && a is not ("Forecast" or "Trace" or "Multitype")).ToList();

    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        if (self.Pokemon!.HeldItem?.Name == "Griseous Orb" || LaterItems.AbilityShielded(self)) return;
        var foes = Candidates(ctx, self);
        if (foes.Count == 0) return;
        var foe = foes.Count == 1 ? foes[0] : foes[ctx.Random.Roll(RollKind.AbilityPick, foes.Count)];
        var p = self.Pokemon;
        var o = self.Volatile.Original ??= new Original();
        if (!o.AbilityKept)
        {
            o.AbilityKept = true;
            o.AbilityName = p.AbilityName;
        }
        p.AbilityName = foe.Pokemon!.AbilityName;
        // The line tells of the ability in both places
        _ = ctx.AbilityOf(self);
        ctx.Announce(Text.Of("battle.traced", ("pokemon", self.Name), ("foe", foe.Name), ("ability", ctx.AbilityOf(foe))));
        // The ability taken acts on entry in its own phase of the same check, as the original's flags let it
    }
}

/// <summary>
/// Anticipation (<c>SWITCH_IN_CHECK_STATE_ANTICIPATION</c>): the holder shudders at a foe's damaging move that
/// would be super effective, or a one-hit knockout from a foe of its level or more, unless the move wouldn't
/// touch it at all; a few fixed-damage moves and the counters don't count (<c>sMovesCannotTriggerAnticipation</c>).
/// A move goes by the type its data gives it (Hidden Power is Normal), or by Normal for a foe with Normalize.
/// </summary>
internal sealed class Anticipation : BattleEffect
{
    private static readonly HashSet<string> Overlooked = new() { "40DamageFlat", "LevelDamageFlat", "RandomDamage1To150Level", "Counter", "MirrorCoat", "MetalBurst" };

    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        foreach (var foe in ctx.ActiveFoes(self))
        {
            bool normalizes = foe.Ability?.Effect is { NormalizesMoves: true };
            foreach (var move in foe.Pokemon!.Moves)
            {
                if (move.Category == MoveCategory.Status || Overlooked.Contains(move.Data.Effect ?? "")) continue;
                var typed = normalizes && move.Data.Type != PokemonType.Normal ? new Move(move.Data.OfType(PokemonType.Normal)) : new Move(move.Data);
                float effectiveness = DamageCalculator.Effectiveness(foe, self, typed, ctx.Rules);
                if (effectiveness == 0f) continue;
                bool ohko = move.Data.Effect == "OneHitKo" && self.Pokemon!.Level <= foe.Pokemon.Level;
                if (ohko || effectiveness > 1f)
                {
                    ctx.Announce(Text.Of("battle.shuddered", ("pokemon", self.Name)));
                    return;
                }
            }
        }
    }
}

/// <summary>
/// Forewarn (<c>SWITCH_IN_CHECK_STATE_FOREWARN</c>): the holder is told the foes' strongest move. A move of variable
/// power counts as 80, a counter as 120 and a one-hit knockout as 150; a tie is a coin; with no damaging move among
/// them, any move of a foe.
/// </summary>
internal sealed class Forewarn : BattleEffect
{
    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        var foes = ctx.ActiveFoes(self).ToList();
        if (foes.Count == 0) return;
        Move? strongest = null;
        int best = 0;
        foreach (var foe in foes)
        {
            foreach (var move in foe.Pokemon!.Moves)
            {
                int power = move.Power;
                if (power == 0 && move.Category != MoveCategory.Status)
                    power = move.Data.Effect switch { "OneHitKo" => 150, "Counter" or "MirrorCoat" or "MetalBurst" => 120, _ => 80 };
                if (power > best || (power == best && power > 0 && ctx.Random.Roll(RollKind.AbilityPick, 2) == 1))
                {
                    best = power;
                    strongest = move;
                }
            }
        }
        if (strongest == null)
        {
            var foe = foes[ctx.Random.Roll(RollKind.AbilityPick, foes.Count)];
            var moves = foe.Pokemon!.Moves;
            if (moves.Count == 0) return;
            strongest = moves[ctx.Random.Roll(RollKind.AbilityPick, moves.Count)];
        }
        ctx.Announce(Text.Of("battle.alertedItTo", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self)), ("move", strongest.DisplayName)));
    }
}

/// <summary>Frisk (<c>SWITCH_IN_CHECK_STATE_FRISK</c>): the holder names a foe's item as it comes in, one of two at a coin.</summary>
internal sealed class Frisk : BattleEffect
{
    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        var holders = ctx.ActiveFoes(self).Where(f => f.Pokemon!.HeldItem != null).ToList();
        if (holders.Count == 0) return;
        var foe = holders.Count == 1 ? holders[0] : holders[ctx.Random.Roll(RollKind.AbilityPick, 2)];
        ctx.Announce(Text.Of("battle.friskedAndFoundIts", ("pokemon", self.Name), ("foe", foe.Name), ("item", ctx.ItemOf(foe))));
    }
}

/// <summary>Slow Start: the holder's Attack and Speed are halved for its first five turns, which the battle counts (<see cref="BattleEffect.StartsSlow"/>).</summary>
internal sealed class SlowStart : BattleEffect
{
    public override bool StartsSlow => true;
    public override void OnEntry(IBattleContext ctx, Battler self) => ctx.Announce(Text.Of("battle.cantGetGoingYet", ("pokemon", self.Name)));
}

/// <summary>Color Change (<c>BattleSystem_TriggerAbilityOnHit</c>): the holder becomes the type of the damaging move that hit it, while it stands and isn't that type already; not Struggle.</summary>
internal sealed class ColorChange : BattleEffect
{
    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (!self.IsActive || damage <= 0 || move.Category == MoveCategory.Status || move.Data == BattleCore.StruggleData || self.HasType(move.Type)) return;
        self.Volatile.Types = new List<PokemonType> { move.Type };
        ctx.Announce(Text.Of("battle.transformedIntoTheType", ("user", self.Name), ("pick", move.Type)));
    }
}

/// <summary>Aftermath: whoever knocks the holder out with a contact move loses a quarter of its HP, unless anyone on the field has Damp or it has Magic Guard.</summary>
internal sealed class Aftermath : BattleEffect
{
    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (self.Pokemon!.CurrentHP > 0 || !move.Data.MakesContact || !attacker.IsActive || attacker == self || ctx.AnyoneHas("Damp")) return;
        ctx.LoseHp(attacker, Formulas.Divide(attacker.Pokemon!.MaxHP, 4), Text.Of("battle.isHurtBy2", ("attacker", attacker.Name), ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
    }
}

/// <summary>Cute Charm: three times in ten a contact move's user falls in love with the holder, if the genders allow.</summary>
internal sealed class CuteCharm : BattleEffect
{
    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (!move.Data.MakesContact || !attacker.IsActive || !self.IsActive || attacker == self || attacker.Volatile.InLoveWith != null) return;
        if (ctx.Random.Roll(RollKind.AbilityChance, 100) >= 30) return;
        ctx.Infatuate(attacker, self);
    }
}

internal sealed class Levitate : BattleEffect
{
    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness)
    {
        if (move.Type != PokemonType.Ground || move.Category == MoveCategory.Status) return false;
        // Gravity, its own roots or an Iron Ball bring it down
        if (DamageCalculator.IsHeldDown(self)) return false;
        // Thousand Arrows reaches it all the same (plan 06 · R25)
        if (DamageCalculator.HitsWhatFloats(move.Data)) return false;
        ctx.Announce(Text.Of("battle.makesGroundMovesMiss", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
        return true;
    }

    public override bool Levitates => true;
}

internal sealed class FlashFire : BattleEffect
{
    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness)
    {
        if (move.Type != PokemonType.Fire || attacker == self || self.Pokemon!.Status == StatusCondition.Freeze) return false;
        if (!self.FlashFire)
        {
            self.FlashFire = true;
            ctx.Announce(Text.Of("battle.raisedItsFirePower", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
        }
        else ctx.Announce(Text.Of("battle.madeUseless", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self)), ("move", move.DisplayName)));
        return true;
    }
}

internal sealed class MotorDrive : BattleEffect
{
    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness)
    {
        if (move.Type != PokemonType.Electric || attacker == self) return false;
        ctx.Announce(Text.Of("battle.tookInTheElectricity", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
        ctx.ChangeStat(self, StatType.Speed, 1, self, announceFailure: true);
        return true;
    }
}

internal sealed class WonderGuard : BattleEffect
{
    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness)
    {
        if (move.Category == MoveCategory.Status || effectiveness > 1f || attacker == self) return false;
        ctx.Announce(Text.Of("battle.avoidedDamageWith", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
        return true;
    }
}

internal sealed class Soundproof : BattleEffect
{
    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness)
    {
        if ((move.Data.Flags & MoveFlags.Sound) == 0 || attacker == self) return false;
        ctx.Announce(Text.Of("battle.blocks", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self)), ("move", move.DisplayName)));
        return true;
    }
}

/// <summary>Guts: a burn doesn't halve its attacks; the Attack bonus is in the damage formula by name.</summary>
internal sealed class Guts : BattleEffect
{
    public override bool IgnoresBurnPenalty => true;
}

/// <summary>Hustle: physical moves hit less often; the Attack bonus is in the damage formula by name.</summary>
internal sealed class Hustle : BattleEffect
{
    public override float AccuracyMultiplier(Battler self, Move move) => move.Category == MoveCategory.Physical ? 0.8f : 1f;
}

internal sealed class TintedLens : BattleEffect
{
    public override float DamageMultiplier(Battler self, Battler target, Move move, float effectiveness) =>
        effectiveness > 0f && effectiveness < 1f ? 2f : 1f;
}

/// <summary>Quick Feet: half as fast again with a condition, and paralysis doesn't slow it; both in the turn order by name.</summary>
internal sealed class QuickFeet : BattleEffect
{
    public override bool IgnoresParalysisSlowdown => true;
}

internal sealed class TangledFeet : BattleEffect
{
    public override float EvasionMultiplier(Battler self) => self.IsConfused ? 0.5f : 1f;
}

/// <summary>Simple: stat changes on the holder count double, in the formula by name and here for the rest.</summary>
internal sealed class SimpleEffect : BattleEffect
{
    public override int ScaleStatChange(int amount) => amount * 2;
}

internal sealed class RoughSkin : BattleEffect
{
    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (!move.Data.MakesContact || !attacker.IsActive || attacker == self) return;
        ctx.LoseHp(attacker, Math.Max(1, attacker.Pokemon!.MaxHP / 8), Text.Of("battle.hurt", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self)), ("attacker", attacker.Name)));
    }
}

internal sealed class AngerPoint : BattleEffect
{
    public override void AfterHit(IBattleContext ctx, Battler self, Battler attacker, Move move, int damage, bool critical)
    {
        if (!critical || !self.IsActive) return;
        self.Pokemon!.StatStages[StatType.Attack] = 6;
        ctx.Announce(Text.Of("battle.maxedItsAttack", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
    }
}

internal sealed class Steadfast : BattleEffect
{
    public override void OnFlinch(IBattleContext ctx, Battler self) => ctx.ChangeStat(self, StatType.Speed, 1, self);
}

internal sealed class SpeedBoost : BattleEffect
{
    public override void AtEndOfTurn(IBattleContext ctx, Battler self)
    {
        // Not at the end of the turn its holder was switched in on (BattleSystem_TriggerTurnEndAbility asks
        // fakeOutTurnNumber != totalTurns + 1; Showdown's speedboost asks pokemon.activeTurns). Whoever led, or came
        // in for a fallen Pokémon once the turn was over, rises at the end of its first whole turn. Until 2026-12-05 a
        // Pokémon switched in was a stage faster before it had stood a turn
        if (self.Volatile.FirstTurn == ctx.Turn + 1) return;
        if (self.Pokemon!.StatStages.GetValueOrDefault(StatType.Speed) < 6) ctx.ChangeStat(self, StatType.Speed, 1, self);
    }
}

internal sealed class ShedSkin : BattleEffect
{
    public override void AtEndOfTurn(IBattleContext ctx, Battler self)
    {
        // 30 times in a hundred in Platinum, 33 from Generation 5 (Ruleset.ShedSkinChance)
        if (self.Pokemon!.Status != StatusCondition.None && ctx.Random.Roll(RollKind.AbilityChance, 100) < ctx.Rules.ShedSkinChance)
            ctx.CureStatus(self, Text.Of("battle.curedIts", ("pokemon", self.Name), ("item", ctx.AbilityOf(self)), ("condition", BattleText.StatusName(self.Pokemon.Status))));
    }
}

internal sealed class NaturalCure : BattleEffect
{
    public override void OnWithdraw(Battler self)
    {
        if (self.Pokemon!.Status != StatusCondition.Faint) self.Pokemon.Status = StatusCondition.None;
    }
}

internal sealed class Synchronize : BattleEffect
{
    public override void OnConditionChanged(IBattleContext ctx, Battler self, Battler? cause)
    {
        var status = self.Pokemon!.Status;
        if (cause == null || cause == self || !cause.IsActive || cause.Pokemon!.Status != StatusCondition.None) return;
        if (status is StatusCondition.Burn or StatusCondition.Paralyze or StatusCondition.Poison or StatusCondition.Toxic)
        {
            ctx.Announce(Text.Of("battle.sharesItsCondition", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
            // Platinum gives plain poison back for bad poison (BattleSystem_SynchronizeStatus: subscript_poison for
            // MON_CONDITION_ANY_POISON); from Generation 5 the bad poison itself comes back (Ruleset)
            if (status == StatusCondition.Toxic && !ctx.Rules.SynchronizeKeepsBadPoison) status = StatusCondition.Poison;
            ctx.TryInflictStatus(cause, status, self, announceFailure: true);
        }
    }
}

internal sealed class NoGuard : BattleEffect
{
    public override bool MovesNeverMiss => true;
}

internal sealed class Scrappy : BattleEffect
{
    public override bool HitsGhosts => true;
}

internal sealed class ShieldDust : BattleEffect
{
    public override bool BlocksSideEffects => true;
}

internal sealed class LiquidOoze : BattleEffect
{
    public override bool HurtsDrainers => true;
}

internal sealed class MagicGuard : BattleEffect
{
    public override bool PreventsIndirectDamage => true;
}

internal sealed class Sniper : BattleEffect
{
    public override float CriticalBoost => 1.5f;
}

/// <summary>Unburden: once the item it came in with is gone, its Speed doubles (<see cref="BattleEffect.SpeedsUpUnburdened"/>).</summary>
internal sealed class Unburden : BattleEffect
{
    public override bool SpeedsUpUnburdened => true;
}

// ---------------------------------------------------------------- shapes (plan 06 · R7)

/// <summary>Forecast (<c>BattleSystem_TriggerFormChange</c>): Castform takes the weather's shape and type in the sun, the rain and the hail, and its own back under any other sky or one that is ignored.</summary>
internal sealed class Forecast : BattleEffect
{
    public override string? ChangeShape(IBattleContext ctx, Battler self)
    {
        var p = self.Pokemon!;
        if (p.Species.Name != "Castform") return null;
        string? wanted = ctx.Field.WeatherInEffect switch
        {
            BattleWeather.Sun => "Castform-Sunny",
            BattleWeather.Rain => "Castform-Rainy",
            BattleWeather.Hail => "Castform-Snowy",
            _ => null
        };
        return Shapes.Take(self, wanted);
    }
}

/// <summary>
/// Multitype: Arceus is the type of the plate it holds, whatever is done to the plate's use (the original reads
/// the item itself). Its shape stays after the battle, as the original keeps a held plate's form in the party.
/// </summary>
internal sealed class Multitype : BattleEffect
{
    public override string? ChangeShape(IBattleContext ctx, Battler self)
    {
        var p = self.Pokemon!;
        if (p.Species.Name != "Arceus") return null;
        string? wanted = null;
        if (p.HeldItem?.HoldEffect is { } hold && hold.StartsWith("Arceus") && p.Species.Form("Arceus-" + hold["Arceus".Length..]) != null)
            wanted = "Arceus-" + hold["Arceus".Length..];
        if (p.Form == wanted) return null;
        // The shapes differ in type alone, so nothing is worked out again (a Ditto in Arceus's shape keeps its own HP)
        p.Form = wanted;
        return Text.Of("battle.transformed", ("pokemon", self.Name));
    }
}

/// <summary>
/// The shapes the weather gives (<c>BattleSystem_TriggerFormChange</c>). They differ from the species' own in
/// type and look alone, so the form is set and nothing is worked out again; a shape taken for the battle is kept
/// the first time (<c>Volatiles.Original</c>) and given back when the Pokémon leaves.
/// </summary>
internal static class Shapes
{
    public static string? Take(Battler self, string? form)
    {
        var p = self.Pokemon!;
        if (p.Form == form) return null;
        var o = self.Volatile.Original ??= new Original();
        if (o.Species == null)
        {
            o.Species = p.Species;
            o.Form = p.Form;
        }
        p.Form = form;
        return Text.Of("battle.transformed", ("pokemon", self.Name));
    }

    /// <summary>
    /// Cherrim blooms in the sun and closes under any other sky. The original asks only the species, not the
    /// ability: a Cherrim whose Flower Gift was taken or suppressed still changes with the weather.
    /// </summary>
    public static string? Cherrim(IBattleContext ctx, Battler self) =>
        Take(self, ctx.Field.WeatherInEffect == BattleWeather.Sun ? "Cherrim-Sunshine" : null);
}

// ---------------------------------------------------------------- the weather (plan 06 · R3)

/// <summary>
/// Drizzle, Drought, Sand Stream, Snow Warning: the weather comes in with the holder. Under Platinum's rules it
/// has no end of its own; under the modern ones it lasts as a move's does, longer with the weather's rock.
/// </summary>
internal sealed class WeatherBringer(BattleWeather weather, string rock, string line) : BattleEffect
{
    public override void OnEntry(IBattleContext ctx, Battler self)
    {
        int turns = ctx.Rules.AbilityWeatherTurns;
        if (turns > 0) turns += BattleEffects.Of(self).Sum(e => e.ExtraTurns(rock));
        // Snow Warning brings snow where hail is snow (plan 06 · R19b), and says so
        var sky = ctx.Rules.Sky(weather);
        string said = sky == weather ? line : "battle.broughtTheSnow";
        ctx.SetWeather(sky, turns, string.Format(Text.Of(said), self.Name, ctx.AbilityOf(self)));
    }
}

/// <summary>
/// Desolate Land, Primordial Sea, Delta Stream (plan 06 · R20, with the primal forms and Mega Rayquaza that have them;
/// Showdown's onStart): the strong weather comes in with the holder and lasts while one with the ability is on the
/// field (<see cref="IBattleContext.SetStrongWeather"/>, plan 06 · R19b).
/// </summary>
internal sealed class StrongWeatherBringer(BattleWeather weather) : BattleEffect
{
    public override void OnEntry(IBattleContext ctx, Battler self) => ctx.SetStrongWeather(self, weather);
}

/// <summary>Cloud Nine, Air Lock: while the holder is out the weather is there and does nothing.</summary>
internal sealed class WeatherBlind : BattleEffect
{
    public override bool IgnoresWeather => true;
}

/// <summary>Swift Swim, Chlorophyll: twice the Speed in their weather.</summary>
internal sealed class WeatherSpeed(BattleWeather weather) : BattleEffect
{
    public override float SpeedMultiplier(Battler self) => self.Field?.WeatherInEffect == weather ? 2f : 1f;
}

/// <summary>Sand Veil, Snow Cloak: harder to hit in their weather, and not hurt by it.</summary>
internal sealed class WeatherCloak(BattleWeather weather) : BattleEffect
{
    public override float EvasionMultiplier(Battler self) => self.Field?.WeatherInEffect == weather ? 0.8f : 1f;
    public override bool ShelteredFrom(BattleWeather from) => from == weather;
}

/// <summary>Rain Dish, Ice Body: a sixteenth of its HP back at each turn's end in their weather (and hail doesn't hurt Ice Body).</summary>
internal sealed class WeatherHealer(BattleWeather weather) : BattleEffect
{
    public override bool ShelteredFrom(BattleWeather from) => from == weather;

    public override void UnderTheWeather(IBattleContext ctx, Battler self, BattleWeather over)
    {
        var p = self.Pokemon!;
        if (over != weather || p.CurrentHP >= p.MaxHP || ctx.HealBlocked(self)) return;
        ctx.RestoreHp(self, Formulas.Divide(p.MaxHP, 16), Text.Of("battle.restoredALittleHp", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
    }
}

/// <summary>Water moves heal it by a quarter and rain by an eighth each turn; the sun takes an eighth each turn. Fire hurting it a quarter more is in the damage formula by name.</summary>
internal sealed class DrySkin : BattleEffect
{
    private readonly AbsorbType water = new(PokemonType.Water);

    public override bool AbsorbsMove(IBattleContext ctx, Battler self, Battler attacker, Move move, float effectiveness) =>
        water.AbsorbsMove(ctx, self, attacker, move, effectiveness);

    public override void UnderTheWeather(IBattleContext ctx, Battler self, BattleWeather over)
    {
        var p = self.Pokemon!;
        if (over == BattleWeather.Rain)
        {
            if (p.CurrentHP < p.MaxHP && !ctx.HealBlocked(self))
                ctx.RestoreHp(self, Formulas.Divide(p.MaxHP, 8), Text.Of("battle.tookInTheRain", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
        }
        else if (over == BattleWeather.Sun)
            ctx.LoseHp(self, Formulas.Divide(p.MaxHP, 8), Text.Of("battle.suffersInTheSun", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
    }
}

/// <summary>In the sun it loses an eighth of its HP each turn; its special moves being half as strong again is in the damage formula by name.</summary>
internal sealed class SolarPower : BattleEffect
{
    public override void UnderTheWeather(IBattleContext ctx, Battler self, BattleWeather over)
    {
        if (over == BattleWeather.Sun)
            ctx.LoseHp(self, Formulas.Divide(self.Pokemon!.MaxHP, 8), Text.Of("battle.isHurtByIts2", ("pokemon", self.Name), ("ability", ctx.AbilityOf(self))));
    }
}

/// <summary>Rain washes its status condition away at each turn's end.</summary>
internal sealed class Hydration : BattleEffect
{
    public override void UnderTheWeather(IBattleContext ctx, Battler self, BattleWeather over)
    {
        var status = self.Pokemon!.Status;
        if (over == BattleWeather.Rain && status is not (StatusCondition.None or StatusCondition.Faint))
            ctx.CureStatus(self, Text.Of("battle.curedIts", ("pokemon", self.Name), ("item", ctx.AbilityOf(self)), ("condition", BattleText.StatusName(status))));
    }
}

/// <summary>No status condition takes hold of it in the sun.</summary>
internal sealed class LeafGuard : BattleEffect
{
    public override bool BlocksStatus(Battler self, StatusCondition status) => self.Field?.WeatherInEffect == BattleWeather.Sun;
}

/// <summary>
/// Shadow Tag (anyone but another with Shadow Tag), Arena Trap (anyone on the ground), Magnet Pull (Steel types):
/// a foe can't be switched out or run while the holder is on the field.
/// </summary>
internal sealed class Trapper(string ability) : BattleEffect
{
    public override bool Traps(Battler self, Battler foe, bool foeOnTheGround) => ability switch
    {
        "Shadow Tag" => foe.Ability?.Name != "Shadow Tag",
        "Arena Trap" => foeOnTheGround,
        _ => foe.HasType(PokemonType.Steel)
    };
}
