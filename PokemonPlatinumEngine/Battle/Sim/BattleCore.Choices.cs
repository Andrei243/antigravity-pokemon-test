using PokemonPlatinumEngine.Core;
using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

// What may be chosen (the original's BattleSystem_CheckInvalidMoves, BattleSystem_CanUseMove, Battler_IsTrapped and
// Battler_IsTrappedMsg). A menu asks WhyNot before it hands a choice over; Submit refuses what it would refuse.
public sealed partial class BattleCore
{
    /// <summary>The move a choice names: one of its own by position, Struggle, or the move it is held to.</summary>
    private Move MoveFor(Battler user, int index)
    {
        var moves = user.Pokemon!.Moves;
        if (index == BattleChoice.HeldMove)
        {
            var held = user.Volatile.LockedMove ?? StruggleData;
            return moves.FirstOrDefault(m => m.Data == held) ?? new Move(held);
        }
        return index >= 0 && index < moves.Count ? moves[index] : new Move(StruggleData);
    }

    /// <summary>
    /// The moves a Pokémon can pick this turn. Whoever asks may hand over the screen's battler for a place: the
    /// answer is about the Pokémon the rules have there. None left means Struggle.
    /// </summary>
    public List<Move> UsableMoves(Battler b)
    {
        var mine = At(b.Place);
        return mine.Pokemon!.Moves.Where(m => WhyNotMove(mine, m) == null).ToList();
    }

    /// <summary>
    /// Why a move can't be picked, in the original's order of reasons: disabled, the same move twice under a
    /// Torment, a taunt, sealed, Gravity, kept from healing, an Encore, a Choice item, no PP. Null when it can.
    /// </summary>
    public string? WhyNotMove(Battler b, Move move, bool ignorePp = false, bool asZMove = false, bool heedHealBlock = true)
    {
        var mine = At(b.Place);
        var v = mine.Volatile;
        var data = move.Data;
        // A Dynamaxed Pokémon's moves are its Max Moves, held back by less (plan 06 · R22)
        if (v.Dynamaxed) return WhyNotMaxMove(mine, move, ignorePp);
        if (v.Disabled == data) return Text.Of("battle.isDisabled", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (v.Tormented && v.LastMove == data) return Text.Of("battle.cantUseTheSame", ("pokemon", mine.Name));
        // The original keeps back the moves of power 0 in its table: the status moves (a move of variable power is 1 there)
        if (v.TauntTurns > 0 && move.Category == MoveCategory.Status) return Text.Of("battle.cantUseAfterThe", ("pokemon", mine.Name), ("move", move.DisplayName));
        // The later moves that keep a move back (plan 06 · R25): Throat Chop a sound move, and Belch until a berry is eaten
        if (ThroatChopped(mine, data)) return Text.Of("battle.cantUseBecauseOfThroatChop", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (data.Effect == "Belch" && !ateBerry.Contains(mine.Pokemon!)) return Text.Of("battle.isDisabled", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (CantUseTwice(mine, data)) return Text.Of("battle.cantUseTwiceInARow", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (IsSealed(mine, data)) return Text.Of("battle.cantUseTheSealed", ("pokemon", mine.Name), ("move", move.DisplayName));
        // A locked heart's moves come back one by one (plan 44 · SD1)
        if (SealedByTheLock(mine, move) is { } lockSealed) return lockSealed;
        // A sky battle refuses the moves that need the ground (plan 14 · B2)
        if (NotInTheAir(mine, move) is { } grounded) return grounded;
        if (Field.Gravity && FailsUnderGravity(data)) return Text.Of("battle.cantUseBecauseOf", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (heedHealBlock && v.HealBlockTurns > 0 && !asZMove && HealBlockStops(data)) return Text.Of("battle.cantUseWhileIt", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (v.Encored != null && v.Encored != data && mine.Pokemon!.Moves.Any(m => m.Data == v.Encored))
            return Text.Of("battle.canOnlyUseAfter", ("pokemon", mine.Name), ("move", v.Encored.DisplayName));
        if (mine.ChoiceLock != null && mine.ChoiceLock != move && mine.Pokemon!.Moves.Contains(mine.ChoiceLock) && BattleEffects.Of(mine).Any(e => e.LocksMoveChoice))
            return Text.Of("battle.canOnlyUse", ("pokemon", mine.Name), ("move", mine.ChoiceLock.DisplayName));
        if (!ignorePp && move.CurrentPP <= 0) return Text.Of("battle.thereNoPpLeft");
        return null;
    }

    /// <summary>Why a choice can't be made; null when it can. A Pokémon held to a move isn't asked, so it has no choices to refuse.</summary>
    public string? WhyNot(BattleChoice choice)
    {
        var b = At(choice.Who);
        if (!b.IsActive) return Text.Of("battle.thereIsNoPokemon");
        // Only a Pokémon of the Battle Palace hesitates over what it chose (plan 14 · B9)
        if (choice.Falters && (!Palace || choice.Kind != ChoiceKind.Fight)) return Text.Of("battle.venue.noHesitating");
        // A move chosen for a Pokémon behind the front of a rotation battle's turntable (plan 14 · B7)
        if (choice.Rotation != 0) return WhyNotRotation(choice);
        // A Mega Evolution goes with a move and where the rules let it (plan 06 · R20)
        if (choice.Mega && (choice.Kind != ChoiceKind.Fight || choice.Move == BattleChoice.HeldMove)) return Text.Of("battle.cantMegaEvolve", ("pokemon", b.Name));
        if (choice.Mega && WhyNotMega(b) is { } noMega) return noMega;
        // So do a Z-Move and an Ultra Burst (plan 06 · R21)
        if (WhyNotZ(choice, b) is { } noZ) return noZ;
        // And a Dynamax (plan 06 · R22)
        if (choice.Dynamax && WhyNotDynamaxChoice(choice, b) is { } noDynamax) return noDynamax;
        // And a Terastallization (plan 06 · R23)
        if (choice.Terastallize && WhyNotTeraChoice(choice, b) is { } noTera) return noTera;
        // And a tale (plan 46 · CP11)
        if (choice.Tale != null && WhyNotTaleChoice(choice, b) is { } noTale) return noTale;
        // And a mask (plan 46 · CP13)
        if (choice.Mask != null && WhyNotMaskChoice(choice, b) is { } noMask) return noMask;
        // And a battle style (plan 23 · Z19)
        if (choice.Style != MoveStyle.None && WhyNotStyleChoice(choice, b) is { } noStyle) return noStyle;
        switch (choice.Kind)
        {
            case ChoiceKind.Fight:
                if (Kind is BattleKind.Safari or BattleKind.PalPark) return Text.Of("battle.thereNoPokemonOf");
                if (choice.Move == BattleChoice.HeldMove) return b.IsHeldToItsMove ? null : Text.Of("battle.isntInTheMiddle", ("pokemon", b.Name));
                var moves = b.Pokemon!.Moves;
                if (choice.Move < 0 || choice.Move >= moves.Count)
                    return UsableMoves(b).Count == 0 ? null : Text.Of("battle.stillHasMovesIt", ("pokemon", b.Name));
                // A move chosen to Dynamax with is held to what keeps a Max Move back (plan 06 · R22)
                var noMove = choice.Dynamax ? WhyNotMaxMove(b, moves[choice.Move]) : WhyNotMove(b, moves[choice.Move], asZMove: choice.ZMove);
                // And in a triple battle a move aimed at one Pokémon is aimed within its user's reach (plan 14 · B6)
                if (noMove == null && IsTriple && choice.Target is { } aimed && moves[choice.Move].Data.Target == MoveTarget.Selected
                    && !GetsTo(b, At(aimed), moves[choice.Move].Data))
                    return Text.Of("battle.isOutOfReach", ("pokemon", At(aimed).Pokemon?.DisplayName ?? ""));
                return noMove;

            case ChoiceKind.Shift:
                // Only a Pokémon at an end of a triple battle's side moves to the centre (plan 14 · B6)
                return CanShift(b) ? null : Text.Of("battle.cantShift", ("pokemon", b.Name));

            case ChoiceKind.Switch:
                if (Kind is BattleKind.Safari or BattleKind.PalPark) return Text.Of("battle.thereNoPokemonOfYours");
                // A raider fights with the one they came with (plan 33 · GL3)
                if (IsRaid) return RaidSwitchRefusal;
                if (!CanSendIn(b, choice.SwitchTo)) return Text.Of("battle.thatPokemonCantBe");
                // At Battle Style Shift's offer nothing holds it: the original opens the team with nothing barred
                // (BtlCmd_ChoosePokemonMenu), and whatever bound it fell with the foe
                if (Request is SwitchOfferRequest offered && offered.Place == choice.Who) return null;
                // A Battle Royal's Pokémon stay out until they fall (plan 14 · B13)
                if (IsRoyal && Request is not ReplacementRequest) return Text.Of("battle.royalNoSwitching");
                // A bout of the Battle Arena is fought to its end by the two in it (plan 14 · B9)
                if (TurnLimit > 0 && Request is not ReplacementRequest) return Text.Of("battle.venue.noSwitching");
                return TrapOn(b, forRunning: false);

            case ChoiceKind.Stay:
                return Request is SwitchOfferRequest offer && offer.Place == choice.Who ? null : Text.Of("battle.nothingIsBeingOffered");

            case ChoiceKind.Forfeit:
                return Link ? null : Text.Of("battle.noThereNoRunning");

            case ChoiceKind.Run:
                // A link battle is given up, never run from (plan 28 · I4)
                if (Link) return Text.Of("battle.noThereNoRunning");
                // In the Battle Frontier RUN gives the match up, whatever holds the Pokémon
                if (Frontier && IsTrainerBattle) return null;
                if (CannotFlee && b.IsPlayerSide) return Text.Of(IsRogue ? "battle.rogueNoRunning" : "battle.thereNoRunningFrom");
                if (Kind is BattleKind.Safari or BattleKind.PalPark) return null;
                // A run that may not run from a wild Pokémon (plan 13 · V5)
                if (Restrictions is { NoRunning: true } && b.IsPlayerSide && !IsTrainerBattle) return Text.Of("battle.runNoRunning");
                return IsTrainerBattle ? null : TrapOn(b, forRunning: true);

            case ChoiceKind.Bait or ChoiceKind.Mud:
                return Kind == BattleKind.Safari && !EmeraldSafari ? null : Text.Of("battle.thereNothingToThrow");

            // Hoenn's Safari Zone has POKéBLOCK and GO NEAR in their place (plan 21 · H11, part e)
            case ChoiceKind.Pokeblock:
                return EmeraldSafari && choice.Block != null ? null : Text.Of("battle.thereNothingToThrow");
            case ChoiceKind.GoNear:
                return EmeraldSafari ? null : Text.Of("battle.thereNothingToThrow");

            // A loose Pokémon of the player's is calmed (plan 44 · SD1)
            case ChoiceKind.Calm:
                return WhyNotCalm(b);

            case ChoiceKind.Item:
                return WhyNotItem(b, choice);
        }
        return null;
    }

    /// <summary>
    /// What keeps a Pokémon from leaving, as a line; null when nothing does. A Shed Shell lets its holder switch
    /// whatever holds it; a Smoke Ball and Run Away let theirs run. Otherwise: a binding move, Mean Look and its
    /// like, its own roots, and a foe's Shadow Tag, Arena Trap (for those on the ground) or Magnet Pull (for
    /// Steel types).
    /// </summary>
    private string? TrapOn(Battler b, bool forRunning)
    {
        var effects = BattleEffects.Of(b).ToList();
        if (forRunning ? effects.Any(e => e.AlwaysEscapes) : effects.Any(e => e.SlipsAway)) return null;
        if (Rules.GhostTypesCantBeTrapped && b.HasType(PokemonType.Ghost)) return null;

        // Muma Pădurii's forest holds the teller's foes (plan 46 · CP11)
        if (TaleHolds(b, forRunning) is { } held) return held;
        bool onTheGround = IsOnTheGround(b);
        foreach (var foe in ActiveFoes(b))
        {
            if (foe.Ability?.Effect is { } trap && trap.Traps(foe, b, onTheGround))
                return Text.Of("battle.preventsEscapeWith", ("foe", foe.Name), ("ability", foe.Ability.DisplayName));
        }
        var v = b.Volatile;
        // Fairy Lock holds everyone for the turn after it (plan 06 · R25)
        // No Retreat and Octolock hold it too (plan 06 · R26)
        // And Commander's two (plan 06 · R27b)
        if (v.BindTurns > 0 || v.TrappedBy != null || v.Ingrained || Turn <= fairyLockUntil || v.LiftedBy != null || HeldByALaterMove(b) || InTheCommand(b))
            return forRunning ? Text.Of("battle.cantEscape") : Text.Of("battle.cantBeCalledBack", ("pokemon", b.Name));
        return null;
    }

    /// <summary>Whether a Pokémon may be switched out by choice this turn.</summary>
    public bool CanSwitchOut(Battler b) => TrapOn(At(b.Place), forRunning: false) == null;

    /// <summary>
    /// On the ground, as Spikes, Toxic Spikes and Arena Trap ask (<c>BattlerIsGrounded</c>): not a Flying type,
    /// not floating by Levitate or Magnet Rise; or weighed down by an Iron Ball or by Gravity all the same.
    /// </summary>
    private static bool IsOnTheGround(Battler b) => DamageCalculator.IsGrounded(b);
}
