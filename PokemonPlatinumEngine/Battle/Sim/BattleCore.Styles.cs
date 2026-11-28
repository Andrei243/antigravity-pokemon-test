using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

// Battle styles (plan 23 · Z19, Hisui's; our own numbers, docs/mechanics/rulings.md, "Battle styles"). A choice of a move
// may carry a style (BattleChoice.Style), refused by WhyNotStyle where it can't be: a battle whose conditions offer none
// (BattleConditions.Styles: the game sets it in Hisui alone), rules without BattleStyles, a move not mastered
// (Move.Mastered), a move that would be anything else as well (a Mega Evolution, a Z-Move, a Max Move, a Tera, a tale, a
// mask), Struggle, a move it is held to, or one with too few PP to pay the style's extra. In the strong style the move hits
// with three tenths more power (MoveUse.Boost, which both damage formulas read) and comes after the other moves of its
// priority, as a Lagging Tail's holder does; in the agile style it hits with three tenths less and comes before them, as a
// Quick Claw's does. Either costs a PP more. A battle with no style chosen never comes here, draws nothing more and is
// what it was to the bit, so the golden battles stand; the trainer AI chooses none.
public sealed partial class BattleCore
{
    /// <summary>A strong move's power in tenths, and an agile one's (ours).</summary>
    public const int StrongTenths = 13, AgileTenths = 7;

    /// <summary>The PP a style costs beyond the move's own.</summary>
    public const int StylePp = 1;

    /// <summary>This battle offers the battle styles: fought in Hisui (<see cref="BattleConditions.Styles"/>) under rules that have them.</summary>
    public bool Styles => Rules.BattleStyles && Conditions.Styles;

    /// <summary>
    /// Why the Pokémon in a place can't use <paramref name="move"/> in <paramref name="style"/>; null when it can (and for
    /// no style). Nothing of the move's own rules (its PP, a Taunt): <see cref="WhyNotMove"/> asks those.
    /// </summary>
    public string? WhyNotStyle(Battler b, Move move, MoveStyle style)
    {
        if (style == MoveStyle.None) return null;
        var mine = At(b.Place);
        if (!Styles) return Text.Of("battle.style.notHere");
        if (move.Data == StruggleData || mine.Pokemon == null || !mine.Pokemon.Moves.Contains(move)) return Text.Of("battle.style.cant", ("pokemon", mine.Name));
        if (!move.Mastered) return Text.Of("battle.style.notMastered", ("pokemon", mine.Name), ("move", move.DisplayName));
        if (move.CurrentPP < 1 + StylePp) return Text.Of("battle.style.noPp", ("move", move.DisplayName));
        return null;
    }

    /// <summary>A choice with a style: a move of its own, chosen by itself, and where <see cref="WhyNotStyle"/> lets it.</summary>
    private string? WhyNotStyleChoice(BattleChoice choice, Battler b)
    {
        if (choice.Style == MoveStyle.None) return null;
        if (choice.Kind != ChoiceKind.Fight || choice.Move == BattleChoice.HeldMove || choice.Move < 0 || choice.Rotation != 0 || choice.Falters
            || choice.Mega || choice.ZMove || choice.UltraBurst || choice.Dynamax || choice.Terastallize || choice.Tale != null || choice.Mask != null
            || At(choice.Who).Volatile.Dynamaxed)
            return Text.Of("battle.style.cant", ("pokemon", b.Name));
        var moves = At(choice.Who).Pokemon!.Moves;
        if (choice.Move >= moves.Count) return Text.Of("battle.style.cant", ("pokemon", b.Name));
        return WhyNotStyle(b, moves[choice.Move], choice.Style);
    }

    /// <summary>The styles the Pokémon in a place could use the move in its <paramref name="slot"/> in now (what the move menu's STYLE button turns through).</summary>
    public bool CanUseInStyle(Battler b, int slot)
    {
        var mine = At(b.Place);
        if (!Styles || mine.Pokemon is not { } p || slot < 0 || slot >= p.Moves.Count || mine.Volatile.Dynamaxed) return false;
        return WhyNotStyle(mine, p.Moves[slot], MoveStyle.Strong) == null;
    }

    /// <summary>Whether any of the moves of the Pokémon in a place could be used in a style now.</summary>
    public bool AnyStyleNow(Battler b)
    {
        var mine = At(b.Place);
        if (!Styles || mine.Pokemon is not { } p) return false;
        for (int i = 0; i < p.Moves.Count; i++)
            if (CanUseInStyle(mine, i)) return true;
        return false;
    }

    /// <summary>A style puts its move first or last among moves of its priority, as a Quick Claw or a Lagging Tail does (and with them).</summary>
    private void StyleInTheOrder(Act act)
    {
        if (act.Choice is not { Kind: ChoiceKind.Fight, Style: not MoveStyle.None } c || act.Move == null || act.Choice.Move == BattleChoice.HeldMove) return;
        if (c.Style == MoveStyle.Agile) act.MovesFirst = true;
        else act.Lags = true;
    }

    /// <summary>
    /// The move used in its style, once it is paid for: the style's extra PP, its line with its event, and its power.
    /// Nothing where it can't be after all (the move turned into another under an Encore, its user Dynamaxed meanwhile).
    /// </summary>
    private void UseInStyle(MoveUse use, Act act)
    {
        var style = act.Choice.Style;
        var user = use.User;
        var moves = user.Pokemon!.Moves;
        if (style == MoveStyle.None || !Styles || act.Choice.Move < 0 || act.Choice.Move >= moves.Count || moves[act.Choice.Move] != use.Move || !use.Move.Mastered) return;
        use.Move.CurrentPP = System.Math.Max(0, use.Move.CurrentPP - StylePp);
        Say(Text.Of(style == MoveStyle.Strong ? "battle.style.strong" : "battle.style.agile", ("pokemon", user.Name))).With(new StyleUsed(user.Place, style));
        use.Boost = use.Boost * (style == MoveStyle.Strong ? StrongTenths : AgileTenths) / 10;
    }
}
