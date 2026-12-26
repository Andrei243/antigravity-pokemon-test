using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Battle.Sim.Ai;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>
/// How the opponents choose, and the player's partner in a tag battle (plan 06 · R9): Platinum's trainer AI,
/// written from the decompilation's <c>trainer_ai.c</c> and AI script. A trainer's Pokémon first asks whether to
/// switch or to use one of its trainer's items (<c>TrainerAI_PickCommand</c>), and otherwise scores its moves with
/// the routines its trainer thinks with (<see cref="AiThinking"/>) and uses the best, a tie broken by chance. In a
/// double battle it scores them against each of the other three on the field and aims at the best (<c>TrainerAI_MainDoubles</c>).
/// A wild Pokémon picks one of the moves it can use at random, as in the original; a roaming one thinks with the
/// roaming routine, which runs. After a faint the next Pokémon is the one the original's
/// <c>BattleAI_PostKOSwitchIn</c> picks. Every roll is the battle's own, so a battle against the AI replays.
/// </summary>
public sealed class TrainerAi : IBattleController
{
    public static TrainerAi Instance { get; } = new();

    public BattleChoice ChooseAction(BattleCore battle, Battler mine) => WithTheLaterMechanics(battle, mine, Choose(battle, mine));

    /// <summary>
    /// The later mechanics laid over the move chosen (plan 06 · R20 to R23, and their sense of when, R30; the user's
    /// decision of 2026-10-31): a trainer who can Mega Evolve the Pokémon does so with the move at once, and a Necrozma
    /// that can Ultra Burst does so at once. A Z-Move is used only where it is worth it (<see cref="ZMoveWorthIt"/>): a
    /// damaging move at least neutral against its target, or a status move whose Z-Power helps. A Dynamax is kept for
    /// the trainer's last able Pokémon, or for its ace (the highest level of its team) on its first turn in
    /// (<see cref="DynamaxNow"/>); a Mega Dynamax with the Mega Max Band keeps its rule of R20c, the first turn it can. A
    /// Terastallization is made where the Tera Type turns a weakness to the foe's last move seen into a resistance or a
    /// neutral hit, or on the trainer's last able Pokémon (<see cref="TeraNow"/>). Nothing is drawn for any of it, so what
    /// the AI chose and every roll it made are what they were; with no item, under rules without the mechanic or under a
    /// run with no later mechanics (<see cref="BattleCore.LaterMechanicsBarred"/>, which every <c>Can…</c> asks), nothing changes.
    /// </summary>
    private static BattleChoice WithTheLaterMechanics(BattleCore battle, Battler mine, BattleChoice choice)
    {
        // A move chosen with a turn of a rotation battle's turntable goes alone (plan 14 · B7)
        if (choice.Kind != ChoiceKind.Fight || choice.Move == BattleChoice.HeldMove || choice.Rotation != 0) return choice;
        if (battle.CanMegaEvolve(mine)) choice = choice with { Mega = true };
        if (battle.CanUltraBurst(mine)) choice = choice with { UltraBurst = true };
        if (choice.Move >= 0 && battle.CanUseZMove(mine, choice.Move) && ZMoveWorthIt(battle, mine, choice)) choice = choice with { ZMove = true };
        // A Mega Dynamax (plan 06 · R20c) with the Mega Evolution, the first turn it can
        if (choice.Move >= 0 && choice.Mega && battle.CanMegaDynamax(mine)) choice = choice with { Dynamax = true };
        // And a Dynamax (plan 06 · R22) where none of those was chosen, with a move of its own, on the last or the ace; with
        // the Mega Max Band it is kept for a Pokémon that can still Mega Evolve (R20c), unless this one is a Mega already
        if (choice.Move >= 0 && !choice.Mega && !choice.ZMove && !choice.UltraBurst && battle.CanDynamax(mine)
            && (mine.Pokemon?.FormData?.Kind == FormKind.Mega || !battle.KeepsDynamaxForAMega(mine)) && DynamaxNow(battle, mine))
            choice = choice with { Dynamax = true };
        // And Terastallization (plan 06 · R23) where none of those was chosen, with any move, when it helps
        if (choice.Kind == ChoiceKind.Fight && !choice.Mega && !choice.ZMove && !choice.UltraBurst && !choice.Dynamax
            && battle.CanTerastallize(mine) && TeraNow(battle, mine))
            choice = choice with { Terastallize = true };
        // And a tale (plan 46 · CP11), with any move: its best where it helps its side more than the foe's, or an answer
        // to the other side's tale where that one hurts it
        if (choice.Kind == ChoiceKind.Fight && TaleNow(battle, mine) is { } tale) choice = choice with { Tale = tale };
        // And a mask (plan 46 · CP13), where nothing that changes the Pokémon was chosen, on the last or the ace
        if (choice.Kind == ChoiceKind.Fight && !choice.Mega && !choice.UltraBurst && !choice.Dynamax && !choice.Terastallize
            && MaskNow(battle, mine) is { } mask)
            choice = choice with { Mask = mask };
        return choice;
    }

    /// <summary>
    /// The winter mask to put on now, if any (plan 46 · CP13; drawing nothing): only on the trainer's last able Pokémon or
    /// its ace, the first turn it stands on the field (any turn for the last). Of the masks held: the goat where a foe on the
    /// field has a stat raised, the bear where an ally stands beside it, the horse where another of the team could come in
    /// and this one isn't the ace, and else the stag; and where the one wanted isn't held, the first held in the dances' order.
    /// </summary>
    internal static string? MaskNow(BattleCore battle, Battler mine)
    {
        var masks = battle.MasksToWear(mine);
        if (masks.Count == 0) return null;
        bool last = LastStanding(mine);
        if (!last && !(IsAce(mine) && mine.Volatile.FirstTurn >= battle.Turn)) return null;
        var wanted = new List<string>();
        if (battle.ActiveFoes(mine).Any(f => f.Pokemon!.StatStages.Values.Any(v => v > 0))) wanted.Add(WinterMasks.Goat);
        if (battle.AllBattlers.Any(b => b != mine && b.Side == mine.Side && b.IsActive)) wanted.Add(WinterMasks.Bear);
        if (!last && !IsAce(mine)) wanted.Add(WinterMasks.Horse);
        wanted.Add(WinterMasks.Stag);
        return wanted.FirstOrDefault(masks.Contains) ?? masks[0];
    }

    /// <summary>
    /// The tale to tell now, if any (plan 46 · CP11; like R30's <see cref="TeraNow"/>, worked out on the battle's own
    /// numbers and drawing nothing): with no tale over the field, the trainer's tale worth most to its side, where it is
    /// worth more to it than to the foe's (<see cref="TaleWorth"/>); with the other side's tale told, the same, but only
    /// where that tale is worth less than nothing to it. Ties go to the tale learned first.
    /// </summary>
    internal static string? TaleNow(BattleCore battle, Battler mine)
    {
        var tales = battle.TalesToTell(mine);
        if (tales.Count == 0) return null;
        if (battle.Field.Tale is { } told && (told.Teller == mine.Side || TaleWorth(battle, mine.Side, told.Rule, told.Teller) >= 0)) return null;
        string? best = null;
        int most = 0;
        foreach (var id in tales)
        {
            if (battle.TaleTable.Get(id) is not { } rule) continue;
            int worth = TaleWorth(battle, mine.Side, rule);
            if (worth > most) (best, most) = (id, worth);
        }
        return best;
    }

    /// <summary>
    /// What a tale is worth to a side over the other, in rough hundredths of power: the moves it favours on the field
    /// (theirs counted against), the weather it brings by the moves and types it helps and wears, and a Pokémon of the
    /// side that would wake to it. Accuracy cuts both ways alike and counts for nothing.
    /// </summary>
    internal static int TaleWorth(BattleCore battle, BattleSide side, TaleRule rule, BattleSide? teller = null)
    {
        int worth = 0;
        // Whose tale it is, for the two that favour their teller (the Draco's banner, Muma Pădurii's hold): the side's own unless said
        var by = teller ?? side;
        foreach (var b in battle.AllBattlers.Where(b => b.IsActive && b.Pokemon != null))
        {
            int sign = b.Side == side ? 1 : -1;
            var p = b.Pokemon!;
            foreach (var move in p.Moves.Where(m => m.Data.Category != MoveCategory.Status))
            {
                if (rule.Boost is { } boost && boost.Favours(move.Type, move.Data.Flags)) worth += sign * (boost.Percent - 100);
                if (rule.Weather is BattleWeather.Rain) worth += sign * (move.Type == PokemonType.Water ? 50 : move.Type == PokemonType.Fire ? -50 : 0);
                if (rule.Weather is BattleWeather.Sun) worth += sign * (move.Type == PokemonType.Fire ? 50 : move.Type == PokemonType.Water ? -50 : 0);
            }
            // Hail and snow: what isn't Ice is worn or kept down, what is stands firm
            if (rule.Weather is BattleWeather.Hail or BattleWeather.Snow) worth += sign * (b.HasType(PokemonType.Ice) ? 25 : -25);
            if (b.Side == side && rule.FormFor(p.Species.Name) is { } form && p.Species.Form(form) != null && p.Form != form) worth += 50;
            worth += sign * LaterTaleWorth(battle, b, rule, b.Side == by);
        }
        // The forest's hold is worth a hit to its teller
        if (rule.HoldsFoes) worth += by == side ? 30 : -30;
        return worth;
    }

    /// <summary>
    /// What the tales of CP11's second session are worth for one Pokémon on the field, to its own side (rough hundredths
    /// of power, as <see cref="TaleWorth"/>): a heal doubled by its healing and draining moves and its berry; stats kept by
    /// its moves that lower its own; a held item kept; a weight over its foes; a Grass type's heal; a strength owed by the
    /// team behind it; a rising banner by its damaging moves, its teller's alone.
    /// </summary>
    private static int LaterTaleWorth(BattleCore battle, Battler b, TaleRule rule, bool tellers)
    {
        var p = b.Pokemon!;
        int worth = 0;
        var attacks = p.Moves.Where(m => m.Data.Category != MoveCategory.Status).ToList();
        if (rule.Healing > 100)
            worth += p.Moves.Count(m => m.Data.HealPercent > 0 || m.Data.DrainPercent > 0) * (rule.Healing - 100) / 4
                + (p.HeldItem?.Pocket == ItemPocket.Berries ? 25 : 0);
        if (rule.NoStatFalls)
            worth += p.Moves.Count(m => m.Data.StatChangeTargetSelf && m.Data.StatStageAmount < 0) * 30 + p.StatStages.Values.Count(v => v > 0) * 20;
        if (rule.ItemsTwice && p.HeldItem?.Pocket == ItemPocket.Berries) worth += 30;
        if (rule.Heavier > 100 && battle.ActiveFoes(b).Any())
            worth += battle.ActiveFoes(b).Count(f => BattleCore.WeightOf(b) > BattleCore.WeightOf(f)) * attacks.Count * (rule.Heavier - 100) / 2;
        if (rule.GrassHeals > 0 && b.HasType(PokemonType.Grass)) worth += 25;
        if (rule.FallenStrength > 0) worth += Math.Max(0, TeamOf(b).Count(m => !m.IsFainted && !m.IsEgg) - 1) * 10;
        if (rule.Rising > 0 && tellers) worth += attacks.Count * rule.Rising * 3;
        return worth;
    }

    /// <summary>The trainer's team as the battle has it (the Pokémon itself for one with no roster).</summary>
    private static IReadOnlyList<Pokemon> TeamOf(Battler mine) =>
        mine.Roster?.Members ?? (mine.Pokemon != null ? new List<Pokemon> { mine.Pokemon } : new List<Pokemon>());

    /// <summary>The Pokémon is the last of its trainer's team able to fight.</summary>
    internal static bool LastStanding(Battler mine) =>
        mine.Pokemon != null && TeamOf(mine).Count(p => !p.IsFainted && !p.IsEgg) <= 1;

    /// <summary>The Pokémon is its trainer's ace: none of the team is of a higher level (R30).</summary>
    internal static bool IsAce(Battler mine) =>
        mine.Pokemon is { } p && TeamOf(mine).All(other => other.Level <= p.Level);

    /// <summary>Whom the move is aimed at: the choice's target, else the first foe on the field.</summary>
    private static Battler? TargetOf(BattleCore battle, Battler mine, BattleChoice choice) =>
        choice.Target is { } place && place.Side != mine.Side ? battle.At(place) : battle.ActiveFoes(mine).FirstOrDefault();

    /// <summary>A type's hit on a Pokémon's types as the battle's chart has it.</summary>
    private static float Against(BattleCore battle, PokemonType attack, IReadOnlyList<PokemonType> types) =>
        TypeChart.GetEffectiveness(attack, types[0], types.Count > 1 ? types[1] : null, battle.Rules, battle.Field.Inverse);

    /// <summary>
    /// Whether the Z-Move of the move chosen is worth spending the trainer's one Z-Power on (R30): a damaging move only
    /// where it is at least neutral against its target; a status move only where its Z-Power helps the user now: a stat
    /// raised that is under +2, a heal under half its HP, a fall of a stat cleared, a critical-hit boost, a redirection in
    /// a battle with others on the field, a fainted teammate restored. A move with no Z-Power of its own is not worth it.
    /// </summary>
    internal static bool ZMoveWorthIt(BattleCore battle, Battler mine, BattleChoice choice)
    {
        if (mine.Pokemon is not { } p || choice.Move < 0 || choice.Move >= p.Moves.Count) return false;
        var data = p.Moves[choice.Move].Data;
        if (data.Category != MoveCategory.Status)
            return TargetOf(battle, mine, choice) is { Pokemon: not null } target && Against(battle, data.Type, target.Types) >= 1f;
        if (data.ZBonus is not { } bonus) return false;
        if (bonus.Stats is { Length: > 0 } stats && bonus.Stages > 0)
            return stats.Any(s => p.StatStages.GetValueOrDefault(s) < 2);
        return bonus.Effect switch
        {
            "Heal" => p.CurrentHP * 2 < p.MaxHP,
            "ClearNegativeBoost" => p.StatStages.Values.Any(v => v < 0),
            "Crit2" => true,
            "Redirect" => !battle.IsSingle,
            "HealReplacement" => TeamOf(mine).Any(other => other != p && other.IsFainted && !other.IsEgg),
            "Curse" => mine.HasType(PokemonType.Ghost) ? p.CurrentHP * 2 < p.MaxHP : p.StatStages.GetValueOrDefault(StatType.Attack) < 2,
            _ => false
        };
    }

    /// <summary>Whether to Dynamax now (R30): on the trainer's last able Pokémon, or on its ace on its first turn in.</summary>
    internal static bool DynamaxNow(BattleCore battle, Battler mine) =>
        LastStanding(mine) || IsAce(mine) && mine.Volatile.FirstTurn >= battle.Turn;

    /// <summary>
    /// Whether to Terastallize now (R30): where the Tera Type turns a hit of the foe's last move the AI has seen (its
    /// <see cref="AiMemory"/>), super-effective on the Pokémon's own types, into a resisted or a neutral one; or on the
    /// trainer's last able Pokémon. A Stellar Tera Type keeps the types it had, so it turns no weakness.
    /// </summary>
    internal static bool TeraNow(BattleCore battle, Battler mine)
    {
        if (mine.Pokemon is not { } p) return false;
        if (LastStanding(mine)) return true;
        var tera = p.TeraType;
        if (tera.IsStellar) return false;
        foreach (var foe in battle.ActiveFoes(mine))
        {
            var seen = battle.AiMemory.MovesSeen(foe);
            if (seen.Count == 0 || seen[^1] is not { } last || last.Category == MoveCategory.Status) continue;
            if (Against(battle, last.Type, mine.Types) > 1f && Against(battle, last.Type, new[] { tera.Type }) <= 1f) return true;
        }
        return false;
    }

    private static BattleChoice Choose(BattleCore battle, Battler mine)
    {
        var memory = battle.AiMemory;
        memory.CatchUp(battle);
        if (FlagsOf(battle, mine) is not { } flags) return Wild(battle, mine);
        // The catching lesson goes as the original's screens drive it: one move, then the ball, whatever the HP left
        // (Task_PlayerShowMoveSelectMenu sets BattleSystem_SetCatchingTutorialLowHP once a move is chosen)
        if (battle.Kind == BattleKind.CatchingLesson && mine.IsPlayerSide && mine.Volatile.LastMove != null) return Escape(battle, mine);

        // TrainerAI_PickCommand: a trainer's Pokémon (or the player's partner) may switch or use an item instead
        if (battle.IsTrainerBattle || mine.IsPlayerSide)
        {
            if (ShouldSwitch(battle, mine)) return BattleChoice.Switch(mine.Place, SwitchTarget(battle, mine));
            if (ShouldUseItem(battle, mine) is { } item) return BattleChoice.UseItem(mine.Place, item);
        }
        // A rotation battle turns to whichever of its three has the best move against the front (plan 14 · B7)
        if (battle.IsRotation) return Rotating(battle, mine, flags);
        // A triple battle is thought through as a double is, over every place in reach (plan 14 · B6)
        // A Battle Royal too, over everyone else on the field (plan 14 · B13)
        return battle.IsDouble || battle.IsTriple || battle.IsRoyal ? Doubles(battle, mine, flags) : Singles(battle, mine, flags);
    }

    /// <summary>
    /// A rotation battle (plan 14 · B7; a rule of ours, since Platinum's AI never rotated): the Pokémon of the three on
    /// the turntable whose best move scores highest against the foe in front (<see cref="RotationScore"/>) is turned to,
    /// the one in front where it scores as well as any, and its move is then chosen as a single battle's is, with the
    /// turntable turned for the asking and back. Nothing is drawn for the turn itself.
    /// </summary>
    private static BattleChoice Rotating(BattleCore battle, Battler mine, AiFlags flags)
    {
        var foe = battle.ActiveFoes(mine).FirstOrDefault();
        int way = 0;
        if (foe != null && !mine.IsHeldToItsMove && !mine.Volatile.Dynamaxed)
        {
            int best = RotationScore(battle, mine.Pokemon!, mine, foe);
            foreach (int turn in new[] { 1, -1 })
            {
                if (battle.RotatesIn(mine, turn) is not { IsFainted: false } behind) continue;
                int score = RotationScore(battle, behind, mine, foe);
                if (score > best) (best, way) = (score, turn);
            }
        }
        if (way == 0) return Singles(battle, mine, flags);
        var chosen = battle.WithRotated(mine, way, () => Singles(battle, mine, flags));
        return chosen.Kind == ChoiceKind.Fight && chosen.Move != BattleChoice.HeldMove && battle.WhyNot(chosen with { Rotation = way }) == null
            ? chosen with { Rotation = way } : Singles(battle, mine, flags);
    }

    /// <summary>
    /// How well a Pokémon of the turntable would do against the foe in front (plan 14 · B7): its best damaging move with
    /// PP left, by power, the battle's type chart against the foe's types and the same-type bonus, in tenths.
    /// </summary>
    internal static int RotationScore(BattleCore battle, Pokemon who, Battler place, Battler foe)
    {
        int best = 0;
        var types = foe.Types;
        foreach (var move in who.Moves)
        {
            if (move.Category == MoveCategory.Status || move.Power <= 1 || move.CurrentPP <= 0) continue;
            float chart = TypeChart.GetEffectiveness(move.Type, types[0], types.Count > 1 ? types[1] : null, battle.Rules, battle.Field.Inverse);
            float same = who.PrimaryType == move.Type || who.SecondaryType == move.Type ? 1.5f : 1f;
            best = Math.Max(best, (int)(move.Power * chart * same * 10f));
        }
        return best;
    }

    public int ChooseReplacement(BattleCore battle, Battler place)
    {
        battle.AiMemory.CatchUp(battle);
        // The slot a switch was decided on, if it can still come in; otherwise as after a faint
        if (battle.AiMemory.SwitchedTo.TryGetValue(place.Place, out int slot) && slot is >= 0 and < 6 && battle.CanSendIn(place, slot))
        {
            battle.AiMemory.SwitchedTo.Remove(place.Place);
            return slot;
        }
        battle.AiMemory.SwitchedTo.Remove(place.Place);
        int picked = PostKoSwitchIn(battle, place);
        if (picked < 0) picked = Enumerable.Range(0, place.Roster?.Count ?? 0).FirstOrDefault(i => battle.CanSendIn(place, i), -1);
        return picked;
    }

    /// <summary>
    /// What a Pokémon thinks with: its trainer's flags (the tag strategy added in a double battle), the roaming
    /// routine for a roamer, the catching lesson's for its helper; null for a wild Pokémon, which doesn't think.
    /// </summary>
    internal static AiFlags? FlagsOf(BattleCore battle, Battler mine)
    {
        AiFlags flags;
        if (battle.Kind == BattleKind.CatchingLesson && mine.IsPlayerSide) flags = AiFlags.CatchTutorial;
        else if (mine.Trainer != null) flags = mine.Trainer.Ai;
        // A reference team a tool hands a trainer of its own (plan 13 · V15, CoreSetup.PlayerTrainer)
        else if (mine.IsPlayerSide && battle.PlayerTrainer is { } own) flags = own.Ai;
        else if (battle.Kind == BattleKind.Roamer && !mine.IsPlayerSide) return AiFlags.Roaming;
        else return null;
        if (battle.IsDouble) flags |= AiFlags.TagStrategy;
        return flags;
    }

    // ================================================================ moves

    /// <summary>
    /// <c>TrainerAI_MainSingles</c>: the move of the highest score against the Pokémon across the field, a tie
    /// broken by chance; running if the script said so.
    /// </summary>
    private static BattleChoice Singles(BattleCore battle, Battler mine, AiFlags flags)
    {
        var defender = battle.ActiveFoes(mine).FirstOrDefault() ?? battle.SlotsOf(Other(mine.Side))[0];
        battle.AiMemory.RecordLastMove(defender);
        var look = new AiThinking(battle, battle.AiMemory, mine, defender, flags);
        look.Think();
        if (look.Escaped) return Escape(battle, mine);

        var moves = mine.Pokemon!.Moves;
        var best = new List<int> { 0 };
        for (int i = 1; i < moves.Count; i++)
        {
            if (look.Scores[i] == look.Scores[best[0]]) best.Add(i);
            else if (look.Scores[i] > look.Scores[best[0]]) best = new List<int> { i };
        }
        int slot = best[battle.Random.Roll(RollKind.AiChoice, best.Count)];
        return Usable(battle, mine, slot, look.Scores, defender.Place);
    }

    /// <summary>
    /// <c>TrainerAI_MainDoubles</c>: the moves scored against each of the other three on the field (a move on its
    /// partner counts only if it scored 100 or more), the best move against each, then the best target, ties
    /// broken by chance. Acupressure aimed at the player's side and a Curse that isn't a Ghost's are used on itself.
    /// </summary>
    private static BattleChoice Doubles(BattleCore battle, Battler mine, AiFlags flags)
    {
        var others = battle.AllBattlers.OrderBy(b => b.Place.Number).ToList();
        // In a triple battle only the places in its reach, while any foe is (plan 14 · B6)
        bool anyInReach = battle.ActiveFoes(mine).Any(f => battle.InReach(mine, f));
        var bestOf = new Dictionary<Battler, (int Slot, int Score)>();
        int[]? lastScores = null;
        foreach (var target in others)
        {
            if (target == mine || target.Pokemon == null || target.Pokemon.CurrentHP == 0 || (anyInReach && !battle.InReach(mine, target)))
            {
                bestOf[target] = (-1, -1);
                continue;
            }
            if (battle.AreFoes(mine, target)) battle.AiMemory.RecordLastMove(target);
            var look = new AiThinking(battle, battle.AiMemory, mine, target, flags);
            look.Think();
            if (look.Escaped) return Escape(battle, mine);

            var moves = mine.Pokemon!.Moves;
            var best = new List<int> { 0 };
            for (int i = 1; i < moves.Count; i++)
            {
                if (look.Scores[i] == look.Scores[best[0]]) best.Add(i);
                else if (look.Scores[i] > look.Scores[best[0]]) best = new List<int> { i };
            }
            int slot = best[battle.Random.Roll(RollKind.AiChoice, best.Count)];
            int score = look.Scores[best[0]];
            // A move on its own partner is only worth it scored at 100 or more
            if (!battle.AreFoes(mine, target) && score < 100) score = -1;
            bestOf[target] = (slot, score);
            lastScores = look.Scores;
        }

        int top = bestOf.Values.Max(v => v.Score);
        var tied = others.Where(b => bestOf[b].Score == top).ToList();
        var chosen = tied[battle.Random.Roll(RollKind.AiChoice, tied.Count)];
        int moveSlot = bestOf[chosen].Slot;
        if (moveSlot < 0) return BattleChoice.Fight(mine.Place, -1);

        var move = mine.Pokemon!.Moves[moveSlot].Data;
        var aim = chosen.Place;
        if (move.Target == MoveTarget.UserOrAlly && (battle.IsRoyal ? battle.AreFoes(mine, chosen) : chosen.Side == BattleSide.Player)) aim = mine.Place;
        if (move.Name == "Curse" && !mine.HasType(PokemonType.Ghost)) aim = mine.Place;
        return Usable(battle, mine, moveSlot, lastScores ?? new int[4], aim);
    }

    /// <summary>
    /// The chosen move as a choice. The original never refuses its own pick; this one can't hand the rules a move
    /// they forbid, so a move that can't be used gives way to the best that can, or to Struggle.
    /// </summary>
    private static BattleChoice Usable(BattleCore battle, Battler mine, int slot, int[] scores, Place? aim)
    {
        var moves = mine.Pokemon!.Moves;
        var usable = battle.UsableMoves(mine);
        if (usable.Count == 0) return BattleChoice.Fight(mine.Place, -1);
        if (slot >= moves.Count || !usable.Contains(moves[slot]))
            slot = Enumerable.Range(0, moves.Count).Where(i => usable.Contains(moves[i])).OrderByDescending(i => scores[i]).First();
        var target = moves[slot].Target == MoveTarget.Selected || moves[slot].Target == MoveTarget.UserOrAlly ? aim : null;
        return BattleChoice.Fight(mine.Place, slot, target);
    }

    /// <summary>The script said to run: a Pokémon of the other side flees; the catching lesson's helper stops attacking and throws its ball.</summary>
    private static BattleChoice Escape(BattleCore battle, Battler mine) =>
        mine.IsPlayerSide && battle.Kind == BattleKind.CatchingLesson ? BattleChoice.UseItem(mine.Place, "Poké Ball") : BattleChoice.Run(mine.Place);

    /// <summary>
    /// A wild Pokémon (<c>Task_TrainerShowMoveSelectMenu</c> outside a trainer battle): one of the moves it can use,
    /// each as likely, at a foe picked as the move's target would be.
    /// </summary>
    private static BattleChoice Wild(BattleCore battle, Battler mine) => WildChoice(battle, mine);

    /// <summary>A wild Pokémon's choice, which a raid's boss also makes for its second action (plan 33 · GL3).</summary>
    internal static BattleChoice WildChoice(BattleCore battle, Battler mine)
    {
        var moves = mine.Pokemon!.Moves;
        var usable = battle.UsableMoves(mine);
        if (usable.Count == 0) return BattleChoice.Fight(mine.Place, -1);
        var move = usable[battle.Random.Roll(RollKind.AiChoice, usable.Count)];
        int slot = moves.IndexOf(move);
        Place? target = null;
        // At one of the foes it faces, where there are several (a double, or the player facing a horde: plan 14 · B3)
        if (move.Target == MoveTarget.Selected && !battle.IsSingle)
        {
            // In a triple battle at one in its reach (plan 14 · B6)
            var foes = battle.ActiveFoes(mine).Where(f => battle.GetsTo(mine, f, move.Data)).ToList();
            if (foes.Count > 0) target = foes[battle.Random.Roll(RollKind.AiChoice, foes.Count)].Place;
        }
        return BattleChoice.Fight(mine.Place, slot, target);
    }

    // ================================================================ switching (TrainerAI_ShouldSwitch)

    /// <summary>
    /// <c>TrainerAI_ShouldSwitch</c>: never while held in (bound, Mean Look, rooted, a foe's Shadow Tag or Arena
    /// Trap, a Steel type facing Magnet Pull) or with nobody to switch to; otherwise to get away from a doomed perish
    /// count, from a foe's Wonder Guard it can't touch, from having only moves that don't affect the foes, to a party
    /// member that absorbs the move that hit it, to cure sleep with Natural Cure, and, failing a super-effective move
    /// of its own or a heavy boost, to a party member immune or resistant to the move that hit it that has a
    /// super-effective move.
    /// </summary>
    private static bool ShouldSwitch(BattleCore battle, Battler mine)
    {
        var v = mine.Volatile;
        // (No Retreat and Octolock hold it as Mean Look does: plan 06 · R26)
        if (v.BindTurns > 0 || v.TrappedBy != null || v.Ingrained || v.NoRetreat || v.OctolockedBy != null) return false;
        var foes = battle.SlotsOf(Other(mine.Side)).Where(b => b.Pokemon != null && !b.Pokemon.IsFainted).ToList();
        if (foes.Any(f => f.Ability?.Name is "Shadow Tag" or "Arena Trap")) return false;
        if (mine.HasType(PokemonType.Steel) && battle.AllBattlers.Any(b => b != mine && b.IsActive && b.Ability?.Name == "Magnet Pull")) return false;

        if (!Bench(battle, mine).Any()) return false;
        if (PerishSongKo(battle, mine)) return true;
        if (CannotDamageWonderGuard(battle, mine)) return true;
        if (OnlyIneffectiveMoves(battle, mine)) return true;
        if (HasAbsorbAbilityInParty(battle, mine)) return true;
        if (IsAsleepWithNaturalCure(battle, mine)) return true;
        if (HasSuperEffectiveMove(battle, mine, always: false, battle.Random)) return false;
        if (IsHeavilyStatBoosted(mine)) return false;
        if (PartyMemberWithSuperEffectiveMove(battle, mine, immune: true, odds: 2)) return true;
        if (PartyMemberWithSuperEffectiveMove(battle, mine, immune: false, odds: 3)) return true;
        return false;
    }

    /// <summary>
    /// The turn-based AI's switching routine asked on the clock (plan 49 · LB3), where a switch goes at once: the member to
    /// send in, by position, or −1 to stay. Nothing is left decided for later, which there is a turn's and here would be the next faint's.
    /// </summary>
    internal static int SwitchOnTheClock(BattleCore battle, Battler mine)
    {
        var memory = battle.AiMemory;
        memory.CatchUp(battle);
        memory.SwitchedTo.Remove(mine.Place);
        int slot = ShouldSwitch(battle, mine) ? SwitchTarget(battle, mine) : -1;
        memory.SwitchedTo.Remove(mine.Place);
        return slot;
    }

    /// <summary>The party slots a switch may go to: able to fight, not out, and not already picked by its partner.</summary>
    private static IEnumerable<int> Bench(BattleCore battle, Battler mine)
    {
        if (mine.Roster == null) return Enumerable.Empty<int>();
        if (battle.IsTriple)
        {
            // Not already picked by either of the others of its side (plan 14 · B6)
            var picked = TakenInATriple(battle, mine);
            return Enumerable.Range(0, mine.Roster.Count).Where(i => !picked.Contains(i) && battle.CanSendIn(mine, i));
        }
        var partner = battle.IsDouble ? battle.SlotsOf(mine.Side)[1 - mine.Slot] : null;
        int taken = partner != null && partner.Roster == mine.Roster && battle.AiMemory.SwitchedTo.TryGetValue(partner.Place, out int s) ? s : -1;
        return Enumerable.Range(0, mine.Roster.Count).Where(i => i != taken && battle.CanSendIn(mine, i));
    }

    /// <summary>The slot a decided switch goes to (6 in the original: as after a faint, else the first that can come in).</summary>
    private static int SwitchTarget(BattleCore battle, Battler mine)
    {
        int slot = battle.AiMemory.SwitchedTo.GetValueOrDefault(mine.Place, 6);
        if (slot == 6)
        {
            slot = PostKoSwitchIn(battle, mine);
            if (slot < 0) slot = Bench(battle, mine).FirstOrDefault(-1);
            battle.AiMemory.SwitchedTo[mine.Place] = slot;
        }
        return slot;
    }

    private static void Decide(BattleCore battle, Battler mine, int slot) => battle.AiMemory.SwitchedTo[mine.Place] = slot;

    /// <summary>
    /// <c>AI_PerishSongKO</c>: the perish count is at its last. (The count goes down at the turn's end, so the
    /// original never sees it at nothing and this never switches: kept so.)
    /// </summary>
    private static bool PerishSongKo(BattleCore battle, Battler mine)
    {
        if (mine.Volatile.PerishCount != 0) return false;
        Decide(battle, mine, 6);
        return true;
    }

    /// <summary><c>AI_CannotDamageWonderGuard</c> (single battles): no super-effective move against Wonder Guard, but a party member with one: two times in three.</summary>
    private static bool CannotDamageWonderGuard(BattleCore battle, Battler mine)
    {
        if (battle.IsDouble) return false;
        var foe = battle.SlotsOf(Other(mine.Side))[0];
        if (foe.Pokemon == null || foe.Pokemon.AbilityName != "Wonder Guard") return false;
        if (mine.Pokemon!.Moves.Any(m => SuperEffective(battle, mine, foe, m.Data))) return false;
        foreach (int i in Bench(battle, mine))
        {
            var p = mine.Roster!.Members[i];
            foreach (var m in p.Moves)
            {
                if (SuperEffectiveFrom(battle, p, m.Data, foe) && battle.Random.Roll(RollKind.AiChoice, 3) < 2)
                {
                    Decide(battle, mine, i);
                    return true;
                }
            }
        }
        return false;
    }

    /// <summary>
    /// <c>AI_OnlyIneffectiveMoves</c>: every damaging move it has misses both foes for their types (and it has at
    /// least two): then a party member with a super-effective move against either, two times in three for each such
    /// move, or failing that one with a move that hits normally, half the time.
    /// </summary>
    private static bool OnlyIneffectiveMoves(BattleCore battle, Battler mine)
    {
        var foeSide = battle.SlotsOf(Other(mine.Side));
        var first = foeSide[0];
        var second = battle.IsDouble ? foeSide[1] : foeSide[0];
        int damaging = 0;
        foreach (var m in mine.Pokemon!.Moves)
        {
            if (AiThinking.PowerOf(m.Data) == 0) continue;
            damaging++;
            if (!Ineffective(battle, mine, first, m.Data)) return false;
            if (!Ineffective(battle, mine, second, m.Data)) return false;
        }
        if (damaging < 2) return false;

        foreach (int i in Bench(battle, mine))
        {
            var p = mine.Roster!.Members[i];
            foreach (var m in p.Moves.Where(m => AiThinking.PowerOf(m.Data) != 0))
            {
                if (first.Pokemon is { CurrentHP: > 0 } && SuperEffectiveFrom(battle, p, m.Data, first) && battle.Random.Roll(RollKind.AiChoice, 3) < 2)
                {
                    Decide(battle, mine, i);
                    return true;
                }
                if (second.Pokemon is { CurrentHP: > 0 } && SuperEffectiveFrom(battle, p, m.Data, second) && battle.Random.Roll(RollKind.AiChoice, 3) < 2)
                {
                    Decide(battle, mine, i);
                    return true;
                }
            }
        }
        foreach (int i in Bench(battle, mine))
        {
            var p = mine.Roster!.Members[i];
            foreach (var m in p.Moves.Where(m => AiThinking.PowerOf(m.Data) != 0))
            {
                if ((first.Pokemon is not { CurrentHP: > 0 } || PlainFrom(battle, p, m.Data, first)) && battle.Random.Roll(RollKind.AiChoice, 2) == 0)
                {
                    Decide(battle, mine, i);
                    return true;
                }
                if ((second.Pokemon is not { CurrentHP: > 0 } || PlainFrom(battle, p, m.Data, second)) && battle.Random.Roll(RollKind.AiChoice, 2) == 0)
                {
                    Decide(battle, mine, i);
                    return true;
                }
            }
        }
        return false;
    }

    /// <summary>
    /// <c>AI_HasSuperEffectiveMove</c>: one of its moves hits the Pokémon across from it (and in a double battle that
    /// one's partner) super effectively, nine times in ten for each such move unless <paramref name="always"/>.
    /// </summary>
    internal static bool HasSuperEffectiveMove(BattleCore battle, Battler mine, bool always, Random rng)
    {
        var foeSide = battle.SlotsOf(Other(mine.Side));
        var across = foeSide[battle.IsDouble ? mine.Slot : 0];
        foreach (var target in battle.IsDouble ? new[] { across, foeSide[1 - mine.Slot] } : new[] { across })
        {
            if (target.Pokemon == null || target.Pokemon.IsFainted) continue;
            foreach (var m in mine.Pokemon!.Moves)
                if (SuperEffective(battle, mine, target, m.Data) && (always || rng.Roll(RollKind.AiChoice, 10) != 0)) return true;
        }
        return false;
    }

    /// <summary>
    /// <c>AI_HasAbsorbAbilityInParty</c>: hit by a Fire, Water or Electric move it doesn't absorb itself, a party
    /// member with Flash Fire, Water Absorb or Volt Absorb comes in half the time (each looked at in turn); not two
    /// times in three when it has a super-effective move of its own.
    /// </summary>
    private static bool HasAbsorbAbilityInParty(BattleCore battle, Battler mine)
    {
        if (HasSuperEffectiveMove(battle, mine, always: true, battle.Random) && battle.Random.Roll(RollKind.AiChoice, 3) != 0) return false;
        if (mine.Volatile.LastHitMove is not { } hit || AiThinking.PowerOf(hit) == 0) return false;
        string? absorbs = hit.Type switch { PokemonType.Fire => "Flash Fire", PokemonType.Water => "Water Absorb", PokemonType.Electric => "Volt Absorb", _ => null };
        if (absorbs == null || mine.Ability?.Name == absorbs) return false;
        foreach (int i in Bench(battle, mine))
        {
            if (mine.Roster!.Members[i].AbilityName == absorbs && battle.Random.Roll(RollKind.AiChoice, 2) == 1)
            {
                Decide(battle, mine, i);
                return true;
            }
        }
        return false;
    }

    /// <summary>
    /// <c>AI_IsAsleepWithNaturalCure</c>: asleep with Natural Cure and at half its HP or more: switching to wake up,
    /// half the time when nothing has hit it yet or a status move did, then to a party member immune to or resisting
    /// what hit it that has a super-effective move, then half the time anyway.
    /// </summary>
    private static bool IsAsleepWithNaturalCure(BattleCore battle, Battler mine)
    {
        var p = mine.Pokemon!;
        if (p.Status != StatusCondition.Sleep || mine.Ability?.Name != "Natural Cure" || p.CurrentHP < p.MaxHP / 2) return false;
        var hit = mine.Volatile.LastHitMove;
        if (hit == null && battle.Random.Roll(RollKind.AiChoice, 2) == 1)
        {
            Decide(battle, mine, 6);
            return true;
        }
        if (AiThinking.PowerOf(hit) == 0 && battle.Random.Roll(RollKind.AiChoice, 2) == 1)
        {
            Decide(battle, mine, 6);
            return true;
        }
        if (PartyMemberWithSuperEffectiveMove(battle, mine, immune: true, odds: 1)) return true;
        if (PartyMemberWithSuperEffectiveMove(battle, mine, immune: false, odds: 1)) return true;
        if (battle.Random.Roll(RollKind.AiChoice, 2) == 1)
        {
            Decide(battle, mine, 6);
            return true;
        }
        return false;
    }

    /// <summary><c>AI_IsHeavilyStatBoosted</c>: four or more stages raised, all told.</summary>
    private static bool IsHeavilyStatBoosted(Battler mine) => mine.Pokemon!.StatStages.Values.Where(s => s > 0).Sum() >= 4;

    /// <summary>
    /// <c>AI_HasPartyMemberWithSuperEffectiveMove</c>: a party member immune to (or, the second time, resisting) the
    /// last move that hit it, with a move super effective against whoever used it: one chance in <paramref name="odds"/>
    /// for each such move.
    /// </summary>
    private static bool PartyMemberWithSuperEffectiveMove(BattleCore battle, Battler mine, bool immune, int odds)
    {
        if (mine.Volatile.LastHitMove is not { } hit || mine.Volatile.LastHitMoveBy is not { } from) return false;
        if (AiThinking.PowerOf(hit) == 0) return false;
        var attacker = battle.At(from);
        if (attacker.Pokemon == null) return false;
        foreach (int i in Bench(battle, mine))
        {
            var p = mine.Roster!.Members[i];
            float against = Data.TypeChart.GetEffectiveness(hit.Type, p.PrimaryType, p.SecondaryType, battle.Rules, battle.Field.Inverse);
            bool fits = immune ? against == 0f : against > 0f && against < 1f;
            if (!fits) continue;
            foreach (var m in p.Moves)
            {
                if (SuperEffectiveFrom(battle, p, m.Data, attacker) && battle.Random.Roll(RollKind.AiChoice, odds) == 0)
                {
                    Decide(battle, mine, i);
                    return true;
                }
            }
        }
        return false;
    }

    /// <summary>A move of a Pokémon on the field against another, by the type chart the AI reads (<c>BattleSystem_ApplyTypeChart</c>).</summary>
    private static bool SuperEffective(BattleCore battle, Battler user, Battler target, MoveData move)
    {
        var look = new AiThinking(battle, battle.AiMemory, user, target, AiFlags.None, initialScores: false);
        look.TypeChart(user, target, move, look.AiMoveType(user, move), Eff.Neutral, out bool immune, out bool super, out _);
        return super && !immune;
    }

    /// <summary>A move doesn't affect a Pokémon on the field (an empty place counts as not affected).</summary>
    private static bool Ineffective(BattleCore battle, Battler user, Battler target, MoveData move)
    {
        if (target.Pokemon is not { CurrentHP: > 0 }) return true;
        var look = new AiThinking(battle, battle.AiMemory, user, target, AiFlags.None, initialScores: false);
        look.TypeChart(user, target, move, look.AiMoveType(user, move), Eff.Neutral, out bool immune, out _, out _);
        return immune;
    }

    /// <summary>A party member's move against a Pokémon on the field (<c>BattleSystem_CalcEffectiveness</c>): super effective.</summary>
    private static bool SuperEffectiveFrom(BattleCore battle, Pokemon p, MoveData move, Battler target) =>
        BenchEffect(battle, p, move, target) is var (immune, super, _) && super && !immune;

    /// <summary>A party member's move hits a Pokémon on the field neither better nor worse than normally.</summary>
    private static bool PlainFrom(BattleCore battle, Pokemon p, MoveData move, Battler target) =>
        BenchEffect(battle, p, move, target) is var (immune, super, weak) && !immune && !super && !weak;

    private static (bool Immune, bool Super, bool Weak) BenchEffect(BattleCore battle, Pokemon p, MoveData move, Battler target)
    {
        if (target.Pokemon == null || move == BattleCore.StruggleData) return (false, false, false);
        var stand = new Battler(Other(target.Side), 0) { Pokemon = p, Field = target.Field };
        var look = new AiThinking(battle, battle.AiMemory, stand, target, AiFlags.None, initialScores: false);
        // BattleSystem_CalcEffectiveness: a Pokémon on the bench has no STAB or items to count, only the matchup
        string? ability = p.AbilityName;
        string? theirs = ability == "Mold Breaker" ? null : target.Ability?.Name;
        var type = ability == "Normalize" ? PokemonType.Normal : look.AiMoveType(stand, move);
        if (theirs == "Levitate" && type == PokemonType.Ground && !battle.Field.Gravity && BattleEffects.HoldEffectOf(target) != "SpeedDownGrounded")
            return (true, false, false);
        bool super = false, weak = false, immune = false;
        foreach (var t in target.Types.Distinct())
        {
            float multiplier = Data.TypeChart.GetEffectiveness(type, t, null, battle.Rules, battle.Field.Inverse);
            if (multiplier == 0f)
            {
                if (t == PokemonType.Flying && type == PokemonType.Ground && (battle.Field.Gravity || BattleEffects.HoldEffectOf(target) == "SpeedDownGrounded")) continue;
                if (t == PokemonType.Ghost && ability == "Scrappy") continue;
                immune = true;
            }
            else if (multiplier > 1f) { if (weak) weak = false; else super = true; }
            else if (multiplier < 1f) { if (super) super = false; else weak = true; }
        }
        if (theirs == "Wonder Guard" && !super) immune = true;
        return (immune, super, weak);
    }

    // ================================================================ after a faint (BattleAI_PostKOSwitchIn)

    /// <summary>
    /// <c>BattleAI_PostKOSwitchIn</c>: against a foe picked as the original picks one, the party member whose types
    /// hit the foe's best (counting a single type twice) that also has a super-effective move; if none has, the one
    /// whose best move would hit hardest. −1 when nobody can come in. The original keeps its scores in bytes, so
    /// a high one wraps round: kept so.
    /// </summary>
    internal static int PostKoSwitchIn(BattleCore battle, Battler place)
    {
        if (place.Roster == null) return -1;
        var foes = battle.SlotsOf(Other(place.Side));
        // In a horde, the first of the foes still standing (plan 14 · B3)
        // In a horde, and in a triple battle (plan 14 · B6), the first of the foes still standing
        var defender = battle.IsDouble ? RandomOpponent(battle, place) : battle.IsHorde || battle.IsTriple ? foes.FirstOrDefault(f => f.IsActive) ?? foes[0] : foes[0];
        if (defender.Pokemon == null) return -1;
        var party = place.Roster.Members;
        var takenInATriple = battle.IsTriple ? TakenInATriple(battle, place) : null;
        var candidates = Enumerable.Range(0, party.Count).Where(i => battle.CanSendIn(place, i) && Taken(battle, place) != i && takenInATriple?.Contains(i) != true).ToList();
        var disregarded = new HashSet<int>();

        while (true)
        {
            int maxScore = 0, picked = -1;
            foreach (int i in candidates.Where(i => !disregarded.Contains(i)))
            {
                var p = party[i];
                var d1 = defender.Types[0];
                var d2 = defender.Types[^1];
                bool inverse = battle.Field.Inverse;
                byte score = (byte)(Matchup(p.PrimaryType, d1, d2, battle.Rules, inverse) + Matchup(p.SecondaryType ?? p.PrimaryType, d1, d2, battle.Rules, inverse));
                if (maxScore < score)
                {
                    maxScore = score;
                    picked = i;
                }
            }
            if (picked < 0) break;
            if (party[picked].Moves.Any(m => SuperEffectiveFrom(battle, party[picked], m.Data, defender))) return picked;
            disregarded.Add(picked);
        }

        // By the damage its moves would do, as if used by the one that fainted
        int best = 0, pick = -1;
        foreach (int i in candidates)
        {
            var p = party[i];
            var stand = new Battler(place.Side, place.Slot) { Pokemon = p, Field = place.Field };
            var look = new AiThinking(battle, battle.AiMemory, place.Pokemon == null ? stand : place, defender, AiFlags.None, initialScores: false);
            foreach (var m in p.Moves)
            {
                byte score = 0;
                if (AiThinking.PowerOf(m.Data) != 1) score = (byte)look.DamageOf(place.Pokemon == null ? stand : place, m.Data, 100);
                if (best < score)
                {
                    best = score;
                    pick = i;
                }
            }
        }
        return pick;
    }

    /// <summary>
    /// <c>BattleSystem_TypeMatchupMultiplier</c>: 40 put through the chart for one attacking type against two. The
    /// chart is the battle's own, so an inverse battle's is turned round (plan 14 · B1), as every sum the AI makes is.
    /// </summary>
    private static int Matchup(PokemonType attacking, PokemonType d1, PokemonType d2, Ruleset rules, bool inverse)
    {
        int mul = 40;
        mul = mul * (int)MathF.Round(Data.TypeChart.GetEffectiveness(attacking, d1, null, rules, inverse) * 10f) / 10;
        if (d2 != d1) mul = mul * (int)MathF.Round(Data.TypeChart.GetEffectiveness(attacking, d2, null, rules, inverse) * 10f) / 10;
        return mul;
    }

    /// <summary>The party slots the others of a triple battle's side, of the same team, have been decided on for (plan 14 · B6).</summary>
    private static HashSet<int> TakenInATriple(BattleCore battle, Battler place) =>
        battle.SlotsOf(place.Side).Where(o => o != place && o.Roster == place.Roster && battle.AiMemory.SwitchedTo.ContainsKey(o.Place))
            .Select(o => battle.AiMemory.SwitchedTo[o.Place]).ToHashSet();

    private static int Taken(BattleCore battle, Battler place)
    {
        var partner = battle.IsDouble ? battle.SlotsOf(place.Side)[1 - place.Slot] : null;
        return partner != null && partner.Roster == place.Roster && battle.AiMemory.SwitchedTo.TryGetValue(partner.Place, out int s) ? s : -1;
    }

    /// <summary><c>BattleSystem_RandomOpponent</c>: in a double battle one of the two foes by a coin, the other if that one is down.</summary>
    internal static Battler RandomOpponent(BattleCore battle, Battler attacker)
    {
        var foes = battle.SlotsOf(Other(attacker.Side));
        if (!battle.IsDouble) return foes[0];
        // The original's right-hand and left-hand foe, seen from the attacker's side
        var options = attacker.IsPlayerSide ? new[] { foes[1], foes[0] } : new[] { foes[0], foes[1] };
        int coin = battle.Random.Roll(RollKind.AiChoice, 2);
        var chosen = options[coin];
        return chosen.Pokemon is { CurrentHP: > 0 } ? chosen : options[coin ^ 1];
    }

    // ================================================================ items (TrainerAI_ShouldUseItem)

    /// <summary>
    /// <c>TrainerAI_ShouldUseItem</c>: the trainer's items looked at in order (the second only when two or fewer of
    /// its Pokémon are left, and so on): a Full Restore below a quarter of its HP, a medicine that heals HP below a
    /// quarter or when its whole amount would be used, one that cures a condition the Pokémon has, and after its
    /// first turn an X item or a Guard Spec. Never under an Embargo, and never the player's partner against a
    /// trainer. As in the original, once one item is picked every later item that is looked at goes too (the loop
    /// doesn't stop), and the last of them is the one used: kept so.
    /// </summary>
    private static string? ShouldUseItem(BattleCore battle, Battler mine)
    {
        if (mine.IsPlayerSide && battle.IsTrainerBattle) return null;
        // Nobody reaches for an item in a battle with none (plan 14 · B14)
        if (battle.NoBattleItems) return null;
        if (mine.Volatile.EmbargoTurns > 0) return null;
        if (mine.Trainer == null) return null;
        var items = battle.AiMemory.ItemsOf(mine.Trainer);
        int alive = mine.Roster?.Members.Count(p => !p.IsFainted) ?? 1;
        int count = mine.Trainer.Items.Count;
        var p = mine.Pokemon!;
        string? used = null;
        bool result = false;

        for (int i = 0; i < items.Count; i++)
        {
            if (i != 0 && alive > count - i + 1) continue;
            if (items[i] is not { } name || ItemDatabase.Get(name) is not { } item) continue;
            int Use(string key) => item.Use?.GetValueOrDefault(key) ?? 0;

            if (name == "Full Restore")
            {
                if (p.CurrentHP < p.MaxHP / 4 && p.CurrentHP > 0) result = true;
            }
            else if (item.Use?.ContainsKey("hpRestored") == true)
            {
                // The amount is a byte in the original's table: "all" and "half" read as 255 and 254
                int amount = (byte)Use("hpRestored");
                if (amount != 0 && p.CurrentHP > 0 && (p.CurrentHP < p.MaxHP / 4 || p.MaxHP - p.CurrentHP > amount)) result = true;
            }
            else if (Use("healSleep") != 0) { if (p.Status == StatusCondition.Sleep) result = true; }
            else if (Use("healPoison") != 0) { if (p.Status is StatusCondition.Poison or StatusCondition.Toxic) result = true; }
            else if (Use("healBurn") != 0) { if (p.Status == StatusCondition.Burn) result = true; }
            else if (Use("healFreeze") != 0) { if (p.Status == StatusCondition.Freeze) result = true; }
            else if (Use("healParalysis") != 0) { if (p.Status == StatusCondition.Paralyze) result = true; }
            else if (Use("healConfusion") != 0) { if (mine.IsConfused) result = true; }
            else if (mine.Volatile.FirstTurn - battle.Turn >= 0)
            {
                // Only on its first turn out: an X item, or a Guard Spec. with no Mist up (Dire Hit is none of these)
                if (Use("atkStages") != 0 || Use("defStages") != 0 || Use("spAtkStages") != 0 || Use("spDefStages") != 0 || Use("speedStages") != 0 || Use("accStages") != 0)
                    result = true;
                else if (Use("guardSpec") != 0 && !battle.Field.Side(mine.Side).Mist) result = true;
            }

            if (result)
            {
                used = name;
                items[i] = null;
            }
        }
        return used;
    }

    private static BattleSide Other(BattleSide side) => side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
}
