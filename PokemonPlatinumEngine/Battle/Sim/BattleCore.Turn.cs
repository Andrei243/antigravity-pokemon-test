using PokemonPlatinumEngine.Core;
using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

// The end of a turn, in the original's order (BattleControllerPlayer_CheckFieldConditions, _CheckMonConditions and
// _CheckSideConditions): first what the two sides and the sky have (screens run down, a Wish comes true, the
// weather passes), then each Pokémon from the fastest to the slowest with everything that is its own, then what
// was sent ahead (Future Sight, a perish count) and Trick Room. Whoever is brought to nothing faints at once,
// before the next thing happens.
// Each step asks Due first (plan 49 · LB1): in a turn everything is due, always; in a battle on the clock only what
// has come to its own time (BattleCore.Live.cs). A new step of a turn's end is a value of Timed, its seconds in
// LiveTimes and a line of RunningNow: with no Due it would run whenever anything else's time came. (A Dynamax's steps
// and the masks' have none: neither is to be had on the clock.)
public sealed partial class BattleCore
{
    /// <summary>Someone on the field is making an uproar: nobody can sleep.</summary>
    private bool UproarIsOn => AllBattlers.Any(b => b.IsActive && b.Volatile.UproarTurns > 0);

    private static string Starts(BattleWeather weather) => weather switch
    {
        BattleWeather.Rain => Text.Of("battle.itStartedToRain"),
        BattleWeather.Sandstorm => Text.Of("battle.aSandstormKickedUp"),
        BattleWeather.Sun => Text.Of("battle.theSunlightTurnedHarsh"),
        BattleWeather.Hail => Text.Of("battle.itStartedToHail"),
        BattleWeather.Snow => Text.Of("battle.itStartedToSnow"),
        BattleWeather.HarshSun => Text.Of("battle.theSunlightTurnedExtremelyHarsh"),
        BattleWeather.HeavyRain => Text.Of("battle.aHeavyRainBegan"),
        BattleWeather.StrongWinds => Text.Of("battle.mysteriousStrongWinds"),
        _ => Text.Of("battle.theFogIsDeep")
    };

    private static string GoesOn(BattleWeather weather) => weather switch
    {
        BattleWeather.Rain => Text.Of("battle.rainContinuesToFall"),
        BattleWeather.Sandstorm => Text.Of("battle.theSandstormRages"),
        BattleWeather.Sun => Text.Of("battle.theSunlightIsStrong"),
        BattleWeather.Hail => Text.Of("battle.hailContinuesToFall"),
        BattleWeather.Snow => Text.Of("battle.snowContinuesToFall"),
        BattleWeather.HarshSun => Text.Of("battle.theSunlightIsExtremelyHarsh"),
        BattleWeather.HeavyRain => Text.Of("battle.theRainIsHeavy"),
        BattleWeather.StrongWinds => Text.Of("battle.theWindsBlowOn"),
        _ => Text.Of("battle.theFogIsDeep")
    };

    private static string Stops(BattleWeather weather) => weather switch
    {
        BattleWeather.Rain => Text.Of("battle.theRainStopped"),
        BattleWeather.Sandstorm => Text.Of("battle.theSandstormSubsided"),
        BattleWeather.Sun => Text.Of("battle.theSunlightFaded"),
        BattleWeather.Snow => Text.Of("battle.theSnowStopped"),
        BattleWeather.HarshSun => Text.Of("battle.theHarshSunlightFaded"),
        BattleWeather.HeavyRain => Text.Of("battle.theHeavyRainLifted"),
        BattleWeather.StrongWinds => Text.Of("battle.theStrongWindsDissipated"),
        _ => Text.Of("battle.theHailStopped")
    };

    /// <summary>
    /// A battle opens under the sky of the place it is fought in, and that sky stays (the original's
    /// <c>subscript_overworld_*</c>); a place that bends the order of things gives it five turns of Trick Room.
    /// </summary>
    private void OpenUnderTheSky()
    {
        if (Conditions.Weather != BattleWeather.None) SetWeather(Rules.Sky(Conditions.Weather), 0, Starts(Rules.Sky(Conditions.Weather)));
        if (Conditions.TrickRoom)
        {
            Field.TrickRoomTurns = 5;
            Say(Text.Of("battle.theDimensionsBecameDistorted")).With(new FieldConditionChanged(FieldCondition.TrickRoom, Up: true));
        }
    }

    /// <summary>Faints whoever has fallen; false when that ended the battle.</summary>
    private bool Settle()
    {
        ResolveFaints();
        return Result == BattleResult.None;
    }

    private void EndOfTurn()
    {
        speedOrder = BySpeed();
        if (FieldConditions() && PokemonConditions()) SideConditions();
        // A Dynamax counts its turns and ends at its third (plan 06 · R22; Showdown's endTurn)
        DynamaxRunsDown();
        // A loose Pokémon hurts itself (plan 44 · SD1): nothing where nobody is loose
        if (Result == BattleResult.None && AllBattlers.Any(b => b.Volatile.Loose && Due(Timed.Loose, b))) LooseBites();
    }

    // ---------------------------------------------------------------- the sides and the sky

    private bool FieldConditions()
    {
        var sides = new[] { BattleSide.Player, BattleSide.Enemy };
        // Each line that wears something off takes its look off the field (plan 25 · Y2)
        foreach (var side in sides) if (Due(Timed.Reflect, side) && RunsOut(ref Field.Side(side).ReflectTurns)) Say(Text.Of("battle.reflectWoreOff", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.Reflect));
        foreach (var side in sides) if (Due(Timed.LightScreen, side) && RunsOut(ref Field.Side(side).LightScreenTurns)) Say(Text.Of("battle.lightScreenWoreOff", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.LightScreen));
        foreach (var side in sides) if (Due(Timed.Mist, side) && RunsOut(ref Field.Side(side).MistTurns)) Say(Text.Of("battle.mistWoreOff", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.Mist));
        foreach (var side in sides) if (Due(Timed.Safeguard, side) && RunsOut(ref Field.Side(side).SafeguardTurns)) Say(Text.Of("battle.isNoLongerProtected", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.Safeguard));
        foreach (var side in sides) if (Due(Timed.Tailwind, side) && RunsOut(ref Field.Side(side).TailwindTurns)) Say(Text.Of("battle.tailwindPeteredOut", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.Tailwind));
        foreach (var side in sides) if (Due(Timed.LuckyChant, side) && RunsOut(ref Field.Side(side).LuckyChantTurns)) Say(Text.Of("battle.luckyChantWoreOff", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.LuckyChant));
        foreach (var side in sides) if (Due(Timed.AuroraVeil, side) && RunsOut(ref Field.Side(side).AuroraVeilTurns)) Say(Text.Of("battle.auroraVeilWoreOff", ("team", TeamOf(side, true)))).With(Now(side, SideCondition.AuroraVeil));

        // A Wish comes true for whoever stands where it was made
        foreach (var b in speedOrder)
        {
            var place = Field.At(b.Place);
            if (!Due(Timed.Wish, b) || !RunsOut(ref place.WishTurns)) continue;
            var wished = new PlaceConditionChanged(b.Place, PlaceCondition.Wish, Up: false);
            if (!b.IsActive)
            {
                // Nobody stands there: the Wish is lost with no line, and the screen is told between lines
                Emit(wished);
                continue;
            }
            Say(Text.Of("battle.wishCameTrue", ("wishFrom", place.WishFrom))).With(wished);
            var p = b.Pokemon!;
            if (b.Volatile.HealBlockTurns > 0) Say(Text.Of("battle.wasKeptFromHealing", ("user", b.Name)));
            else if (p.CurrentHP >= p.MaxHP) Say(Text.Of("battle.hpIsFull", ("user", b.Name)));
            else RestoreHp(b, Formulas.Divide(p.MaxHP, 2), Text.Of("battle.regainedHealth", ("user", b.Name)));
        }

        // The weather: it runs down unless it is there to stay, and passes over everyone
        if (Due(Timed.Weather) && Field.Weather is not (BattleWeather.None or BattleWeather.Fog) && !Field.WeatherLasts && --Field.WeatherTurns <= 0)
        {
            Say(Stops(Field.Weather)).With(new WeatherChanged(BattleWeather.None));
            Field.Weather = BattleWeather.None;
            Field.WeatherTurns = 0;
            // The sun gone sets Booster Energy going (plan 06 · R28b)
            BoostersWake();
        }
        else if (Due(Timed.WeatherWear) && Field.Weather != BattleWeather.None)
        {
            Say(GoesOn(Field.Weather)).With(new WeatherContinues(Field.Weather));
            if (!WeatherPasses()) return false;
        }

        if (Due(Timed.Gravity) && Field.GravityTurns > 0 && --Field.GravityTurns == 0) Say(Text.Of("battle.gravityReturnedToNormal")).With(new FieldConditionChanged(FieldCondition.Gravity, Up: false));

        // The terrain runs down (plan 06 · R19b; Showdown's onFieldResidual, after the weather)
        if (Due(Timed.Terrain) && Field.Terrain is { } terrain && Field.TerrainTurns > 0 && --Field.TerrainTurns == 0) EndTerrain(terrain);
        // And a tale (plan 46 · CP11)
        if (Due(Timed.Tale)) TaleRunsDown();
        return true;
    }

    /// <summary>Counts a turn off; true when that was the last.</summary>
    private static bool RunsOut(ref int turns) => turns > 0 && --turns == 0;

    /// <summary>
    /// <c>BtlCmd_EndOfTurnWeatherEffect</c>, for each Pokémon from the fastest: a sandstorm wears at whatever isn't
    /// Rock, Steel or Ground and hail at whatever isn't Ice, a sixteenth of its HP, unless it is under the ground
    /// or the water or its ability shelters it; then what its ability makes of the weather.
    /// </summary>
    private bool WeatherPasses()
    {
        var weather = Field.WeatherInEffect;
        if (weather == BattleWeather.None) return true;
        // Only a sandstorm and hail itself wear: snow, which the rules otherwise read as hail, hurts nobody (plan 06 · R19b)
        var sky = Field.SkyInEffect;
        foreach (var b in speedOrder.ToList())
        {
            if (!b.IsActive) continue;
            var effects = BattleEffects.Of(b).ToList();
            bool hidden = b.Volatile.Elsewhere is Elsewhere.Underground or Elsewhere.Underwater;
            bool wears = sky switch
            {
                BattleWeather.Sandstorm => !b.HasType(PokemonType.Rock) && !b.HasType(PokemonType.Steel) && !b.HasType(PokemonType.Ground),
                BattleWeather.Hail => !b.HasType(PokemonType.Ice),
                _ => false
            };
            if (wears && !hidden && !effects.Any(e => e.ShelteredFrom(weather) || e.PreventsIndirectDamage))
                LoseHp(b, Formulas.Divide(b.Pokemon!.MaxHP, 16), weather == BattleWeather.Sandstorm ? Text.Of("battle.isBuffetedByThe", ("pokemon", b.Name)) : Text.Of("battle.isPeltedByThe", ("pokemon", b.Name)));
            // Under the ground or the water only the rain still reaches it
            if (b.IsActive && (!hidden || weather == BattleWeather.Rain)) foreach (var e in effects) e.UnderTheWeather(this, b, weather);
            if (!Settle()) return false;
        }
        return true;
    }

    // ---------------------------------------------------------------- each Pokémon

    private bool PokemonConditions()
    {
        foreach (var b in speedOrder.ToList())
        {
            if (!b.IsActive) continue;
            var p = b.Pokemon!;
            var v = b.Volatile;
            bool guarded = BattleEffects.Of(b).Any(e => e.PreventsIndirectDamage);
            int drain = BattleEffects.Of(b).Select(e => e.DrainHundredths).DefaultIfEmpty(100).Max();

            // Grassy Terrain gives a sixteenth back to whoever stands on it (plan 06 · R19b; before the roots and
            // Leftovers, as Showdown's residual order 5.2 has it)
            // A sea of fire burns first (plan 06 · R25's leftovers; Showdown's residual order 5.1)
            if (b.IsActive && Due(Timed.SeaOfFireBurn, b)) SeaOfFireBurns(b);
            // And the G-Max Moves' fires, vines, rocks and waters (plan 06 · R22; Showdown's residual order 5.1)
            if (b.IsActive) GMaxBurns(b);
            if (b.IsActive && Due(Timed.TerrainHeal, b)) GrassyTerrainHeals(b);
            // And Muma Pădurii's forest, a Grass type's (plan 46 · CP11)
            if (b.IsActive && Due(Timed.TaleHeal, b)) TaleForestHeals(b);

            // Roots and a ring of water give a sixteenth back
            // The roots have a moment of their own (subscript_ingrain_heal); the ring of water plays the heal's (plan 25 · Y3)
            foreach (var (has, line, roots) in new[] { (v.Ingrained, "battle.absorbedNutrientsWithIts", true), (v.AquaRing, "battle.veilOfWaterRestored", false) })
            {
                if (!has || !Due(Timed.Roots, b) || p.CurrentHP >= p.MaxHP) continue;
                if (v.HealBlockTurns > 0) Say(Text.Of("battle.wasKeptFromHealing", ("user", b.Name)));
                else RestoreHp(roots ? Marked(b, BattleMoment.Ingrain) : b, Formulas.Divide(p.MaxHP, 16) * drain / 100, string.Format(Text.Of(line), b.Name));
            }

            // Its ability, then its item twice over, as the original has it: a berry it is time for
            // (BattleSystem_TriggerHeldItem), then Leftovers or Black Sludge (BattleSystem_TriggerLeftovers)
            if (Due(Timed.Ability, b)) b.Ability?.Effect?.AtEndOfTurn(this, b);
            // The stag's mask leads its side's dance (plan 46 · CP13)
            if (b.IsActive) StagLeads(b);
            if (b.IsActive) ItemEffectOf(b)?.OnConditionChanged(this, b, null);
            if (b.IsActive && Due(Timed.Item, b)) ItemEffectOf(b)?.AtEndOfTurn(this, b);
            Digest(turnEnd: true);
            // A Pokémon of the player's that loves it may shake off its condition for its sake (plan 10 · F7)
            if (b.IsActive && Due(Timed.Affection, b)) ShakesOffForTheTrainer(b);

            // Leech Seed: an eighth of its HP goes to whoever stands where the seeder stood
            if (b.IsActive && Due(Timed.LeechSeed, b) && v.SeededBy is { } to && At(to).IsActive && !guarded)
            {
                var taker = At(to);
                int taken = Math.Min(p.CurrentHP, OnTheClock(Formulas.Divide(p.MaxHP, 8)));
                LoseHp(Marked(b, BattleMoment.LeechSeed, taker), taken, Text.Of("battle.healthIsSappedBy", ("pokemon", b.Name)), direct: false, counted: true);
                int given = taken * BattleEffects.Of(taker).Select(e => e.DrainHundredths).DefaultIfEmpty(100).Max() / 100;
                if (BattleEffects.Of(b).Any(e => e.HurtsDrainers)) LoseHp(taker, given, Text.Of("battle.suckedUpTheLiquid", ("user", taker.Name)), direct: false, counted: true);
                else if (taker.Volatile.HealBlockTurns == 0 && taker.Pokemon!.CurrentHP < taker.Pokemon.MaxHP)
                    RestoreHp(taker, given, Text.Of("battle.tookInTheSapped", ("pokemon", taker.Name)));
            }

            if (b.IsActive && Due(BiteOf(p.Status), b))
            {
                // Poison Heal (subscript_poison_damage): an eighth back instead, unless it is at full HP
                bool poisonHeals = p.Status is StatusCondition.Poison or StatusCondition.Toxic && !guarded && Has(b, "Poison Heal");
                switch (p.Status)
                {
                    case StatusCondition.Poison:
                        if (poisonHeals) PoisonHeal(b);
                        else LoseHp(Marked(b, BattleMoment.Poisoned), Formulas.Divide(p.MaxHP, 8), Text.Of("battle.isHurtByPoison", ("pokemon", b.Name)));
                        break;
                    case StatusCondition.Toxic:
                        p.ToxicCounter = Math.Min(15, p.ToxicCounter + 1);
                        if (poisonHeals) PoisonHeal(b);
                        else LoseHp(Marked(b, BattleMoment.Poisoned), Formulas.Divide(p.MaxHP, 16) * p.ToxicCounter, Text.Of("battle.isHurtByPoison", ("pokemon", b.Name)));
                        break;
                    case StatusCondition.Burn:
                        LoseHp(Marked(b, BattleMoment.Burned), Formulas.Divide(p.MaxHP, Rules.BurnDamageDivisor), Text.Of("battle.isHurtByIts", ("pokemon", b.Name)));
                        break;
                }
            }

            // A nightmare lasts as long as the sleep does
            if (b.IsActive && Due(Timed.Nightmare, b) && v.Nightmare)
            {
                if (p.Status == StatusCondition.Sleep) LoseHp(Marked(b, BattleMoment.Nightmare), Formulas.Divide(p.MaxHP, 4), Text.Of("battle.isLockedInA", ("pokemon", b.Name)));
                else v.Nightmare = false;
            }

            if (b.IsActive && Due(Timed.Curse, b) && v.Cursed) LoseHp(Marked(b, BattleMoment.Curse), Formulas.Divide(p.MaxHP, 4), Text.Of("battle.isAfflictedByThe", ("pokemon", b.Name)));

            // A binding move wears at it until its count is done, and the last count is the one that frees
            if (b.IsActive && Due(Timed.Bind, b) && v.BindTurns > 0)
            {
                if (--v.BindTurns > 0) LoseHp(Marked(b, BindMoment(v.BindingMove)), Formulas.Divide(p.MaxHP, v.BindDivisor > 0 ? v.BindDivisor : Rules.BindDamageDivisor), Text.Of("battle.isHurtBy", ("pokemon", b.Name), ("bindingMove", v.BindingMove)));
                else
                {
                    Say(Text.Of("battle.wasFreedFrom", ("pokemon", b.Name), ("bindingMove", v.BindingMove)));
                    v.BoundBy = null;
                }
            }

            // Octolock squeezes after the binding moves (plan 06 · R26; Showdown's residual order 14)
            // Salt Cure beside them (plan 06 · R26b; order 13), Syrup Bomb after Octolock (order 14)
            if (b.IsActive && Due(Timed.SaltCure, b)) SaltCures(b);
            if (b.IsActive && Due(Timed.Octolock, b)) Octolocked(b);
            if (b.IsActive && Due(Timed.Syrup, b)) Syrupy(b);

            // Bad Dreams across the field wears at a sleeper
            if (b.IsActive && Due(Timed.BadDreams, b) && p.Status == StatusCondition.Sleep && !guarded && ActiveFoes(b).Any(foe => Has(foe, "Bad Dreams")))
                LoseHp(b, Formulas.Divide(p.MaxHP, 8), Text.Of("battle.isTormented", ("pokemon", b.Name)));

            if (b.IsActive && Due(Timed.Uproar, b) && v.UproarTurns > 0)
            {
                foreach (var sleeper in AllBattlers.Where(o => o.IsActive && o.Pokemon!.Status == StatusCondition.Sleep && !Has(o, "Soundproof")).ToList())
                    WakeUp(sleeper, "battle.theUproarWokeUp");
                v.UproarTurns--;
                if (b.Turn.MoveFailed || v.UproarTurns == 0)
                {
                    v.UproarTurns = 0;
                    if (!b.IsHeldToItsMove) v.LockedMove = null;
                    Say(Text.Of("battle.calmedDown", ("pokemon", b.Name)));
                    if (IsLive) cutShort.Add(b.Place);
                }
                else Say(Text.Of("battle.isMakingAnUproar", ("pokemon", b.Name)));
            }

            // A rampage ends in confusion, unless it was cut short
            if (b.IsActive && Due(Timed.Rampage, b) && v.RampageTurns > 0)
            {
                v.RampageTurns--;
                if (b.Turn.MoveFailed) v.RampageTurns = 0;
                else if (v.RampageTurns == 0 && !b.IsConfused) Confuse(b, null, false, By.Other, Text.Of("battle.becameConfusedDueTo", ("pokemon", b.Name)));
                if (v.RampageTurns == 0 && !b.IsHeldToItsMove) v.LockedMove = null;
                if (IsLive && v.RampageTurns == 0) cutShort.Add(b.Place);
            }

            if (b.IsActive && Due(Timed.Disable, b) && v.Disabled != null)
            {
                if (p.Moves.All(m => m.Data != v.Disabled)) v.DisableTurns = 0;
                if (v.DisableTurns > 0) v.DisableTurns--;
                else
                {
                    v.Disabled = null;
                    Say(Text.Of("battle.isDisabledNoMore", ("pokemon", b.Name)));
                }
            }

            if (b.IsActive && Due(Timed.Encore, b) && v.Encored != null)
            {
                var encored = p.Moves.FirstOrDefault(m => m.Data == v.Encored);
                if (encored == null || (encored.CurrentPP == 0 && !IsLive)) v.EncoreTurns = 0;
                if (v.EncoreTurns > 0) v.EncoreTurns--;
                else
                {
                    v.Encored = null;
                    Say(Text.Of("battle.encoreEnded", ("pokemon", b.Name)));
                }
            }

            if (Due(Timed.LockOn, b) && RunsOut(ref v.LockOnTurns)) v.LockedOnBy = null;
            if (Due(Timed.Charge, b) && v.ChargeTurns > 0) v.ChargeTurns--;
            if (b.IsActive)
            {
                if (Due(Timed.Taunt, b) && RunsOut(ref v.TauntTurns)) Say(Text.Of("battle.tauntWoreOff", ("pokemon", b.Name)));
                if (Due(Timed.MagnetRise, b) && RunsOut(ref v.MagnetRiseTurns)) Say(Text.Of("battle.magnetismWoreOff", ("pokemon", b.Name)));
                if (Due(Timed.HealBlock, b) && RunsOut(ref v.HealBlockTurns)) Say(Text.Of("battle.canHealAgain", ("pokemon", b.Name)));
                if (Due(Timed.Embargo, b) && RunsOut(ref v.EmbargoTurns)) Say(Text.Of("battle.canUseItemsAgain", ("pokemon", b.Name)));
                if (Due(Timed.Telekinesis, b) && RunsOut(ref v.TelekinesisTurns)) Say(Text.Of("battle.wasFreedFromTheTelekinesis", ("pokemon", b.Name)));

                // A yawn's sleep arrives
                if (Due(Timed.Yawn, b) && RunsOut(ref v.YawnTurns)) TryInflictStatus(b, StatusCondition.Sleep, null, false, By.Other);
            }

            // Its berries look at what the turn left it with, and an orb does its harm last
            CheckConditionHooks(b, null);
            if (b.IsActive && Due(Timed.ItemHarm, b)) ItemEffectOf(b)?.AfterTheTurn(this, b);

            // The shapes the turn's end decides (plan 06 · R19b: Zen Mode, Schooling, Shields Down, Hunger Switch)
            if (b.IsActive && Due(Timed.Shape, b)) ShapeAtTurnEnd(b);

            if (!Settle()) return false;
        }
        return true;
    }

    // ---------------------------------------------------------------- what was sent ahead

    private void SideConditions()
    {
        // Future Sight and Doom Desire land where they were aimed, on whoever stands there now
        foreach (var b in speedOrder.ToList())
        {
            var place = Field.At(b.Place);
            if (!Due(Timed.Ahead, b) || !RunsOut(ref place.DoomTurns)) continue;
            var move = place.DoomMove!;
            var arrived = new PlaceConditionChanged(b.Place, PlaceState.AheadAs(move), Up: false);
            if (!b.IsActive)
            {
                // Nobody stands there: the attack is lost with no line, and the screen is told between lines (plan 25 · Y2)
                Emit(arrived);
                continue;
            }
            var took = Say(Text.Of("battle.tookTheAttack2", ("pokemon", b.Name), ("move", move.DisplayName))).With(arrived);

            // Its accuracy is rolled now, by the stages of whoever stands where it was sent from
            var sender = At(place.DoomFrom);
            int rate = move.Accuracy <= 0 ? 100 : Formulas.HitRate(move.Accuracy,
                sender.IsActive ? sender.Pokemon!.StatStages.GetValueOrDefault(StatType.Accuracy) : 0,
                b.Pokemon!.StatStages.GetValueOrDefault(StatType.Evasion));
            // (on the clock no move rolls for its accuracy: plan 49's decision 5)
            if (b.Turn.Protecting || (!IsLive && rng.Roll(RollKind.Accuracy, 100) >= rate))
            {
                Say(Text.Of("battle.butItFailed"));
                continue;
            }
            // It lands with its own move's effect, from the place it was sent from (plan 25 · Y3)
            took.With(new AheadLanded(move.Name, move.Type, move.Category, place.DoomFrom, b.Place));
            LandAhead(b, place.DoomDamage);
            if (!Settle()) return;
        }

        // Echo Pouch's sound strikes again (plan 46 · CP10)
        if (!EchoesLand()) return;

        // A perish count falls; at nothing its Pokémon faints
        foreach (var b in speedOrder.ToList())
        {
            if (!b.IsActive || !Due(Timed.Perish, b) || b.Volatile.PerishCount < 0) continue;
            int count = b.Volatile.PerishCount;
            Say(Text.Of("battle.perishCountFellTo", ("pokemon", b.Name), ("count", count)));
            if (count == 0)
            {
                b.Volatile.PerishCount = -1;
                b.Pokemon!.CurrentHP = 0;
                Emit(new HpChanged(b.Place, 0, Healed: false));
            }
            else b.Volatile.PerishCount = count - 1;
            if (!Settle()) return;
        }

        // A rainbow, a sea of fire and a swamp run down before the rooms (plan 06 · R25's leftovers; Showdown's order 26)
        PledgesRunDown();
        // And the G-Max Moves' four (plan 06 · R22; Showdown's order 26.11)
        GMaxRunDown();
        if (Due(Timed.TrickRoom) && Field.TrickRoomTurns > 0 && --Field.TrickRoomTurns == 0)
            Say(Text.Of("battle.theTwistedDimensionsReturned")).With(new FieldConditionChanged(FieldCondition.TrickRoom, Up: false));
        // Wonder Room and Magic Room run down with Trick Room (plan 06 · R25; Showdown's residual order 27)
        RoomsRunDown();
    }

    /// <summary>Damage worked out turns ago arrives (<c>subscript_future_sight_damage</c>): a Substitute takes it if there is one, and a Focus Sash or Band can hold against it.</summary>
    private void LandAhead(Battler b, int damage)
    {
        var v = b.Volatile;
        var p = b.Pokemon!;
        damage = OnTheClock(damage);
        if (b.HasSubstitute)
        {
            v.SubstituteHp = Math.Max(0, v.SubstituteHp - damage);
            var took = Say(Text.Of("battle.theSubstituteTookDamage", ("target", b.Name)));
            if (v.SubstituteHp == 0)
            {
                took.With(new SubstituteChanged(b.Place, Up: false));
                Say(Text.Of("battle.substituteFaded", ("target", b.Name)));
            }
            return;
        }

        int dealt = Math.Min(p.CurrentHP, damage);
        var notes = new List<BattleEvent>();
        if (dealt >= p.CurrentHP)
        {
            bool held = false;
            notes = Capture(() => held = BattleEffects.Of(b).Any(e => e.EnduresHit(this, b, dealt)));
            if (held) dealt = p.CurrentHP - 1;
        }
        p.CurrentHP -= dealt;
        if (v.BideTurns > 0) v.BideDamage += dealt;
        Emit(new Struck(b.Place, p.CurrentHP, Hard: false));
        Emit(new HitSounded(false));
        log.AddRange(notes);
        if (p.CurrentHP > 0 && dealt > 0 && v.Rage && p.StatStages.GetValueOrDefault(StatType.Attack) < 6)
        {
            int stage = p.StatStages.GetValueOrDefault(StatType.Attack) + 1;
            p.StatStages[StatType.Attack] = stage;
            Say(Text.Of("battle.rageIsBuilding", ("target", b.Name))).With(new StageChanged(b.Place, StatType.Attack, stage, Rose: true));
        }
        CheckConditionHooks(b, null);
    }

    // ---------------------------------------------------------------- between turns

    private void PoisonHeal(Battler b)
    {
        var p = b.Pokemon!;
        // (a Heal Block of the later rules turns the heal down, and the poison still does nothing: Ruleset.HealBlockStopsEveryHeal)
        if (p.CurrentHP < p.MaxHP && !HealBlocked(b)) RestoreHp(b, Formulas.Divide(p.MaxHP, 8), Text.Of("battle.restoredHpUsingIts", ("pokemon", b.Name), ("ability", AbilityOf(b))));
    }

    /// <summary><c>BattleSystem_SetupNextTurn</c>: a sleeper is in the middle of nothing.</summary>
    private void SetUpNextTurn()
    {
        foreach (var b in AllBattlers.Where(b => b.IsActive))
        {
            var v = b.Volatile;
            if (v.Recharging && v.RechargeTurn + 1 < Turn) v.Recharging = false;
            if (b.Pokemon!.Status != StatusCondition.Sleep) continue;
            if (v.Charging) Unlock(b);
            if (v.RampageTurns > 0)
            {
                v.RampageTurns = 0;
                if (!b.IsHeldToItsMove) v.LockedMove = null;
            }
        }
    }
}
