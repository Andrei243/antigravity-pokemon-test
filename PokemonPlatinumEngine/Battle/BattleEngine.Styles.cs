using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;

namespace PokemonPlatinumEngine.Battle;

// Hisui's battle styles on screen (plan 23 · Z19; style guide, "Battle panels", "The STYLE button"): in a battle that offers
// them the move menu's item button is the STYLE button (no later mechanic is offered there), turning from none to STRONG to
// AGILE and back; a move chosen with a style armed is used in it where the rules let it, and the cards of moves that can't
// be (not mastered, too few PP) are greyed while one is armed.
public partial class BattleEngine
{
    /// <summary>The style armed for the move to be chosen next.</summary>
    public MoveStyle StyleArmed { get; private set; }

    /// <summary>This battle offers the battle styles (Hisui's): the item button is the STYLE button.</summary>
    public bool StylesOffered => !IsLink && core.Styles;

    /// <summary>The Pokémon whose moves are being chosen could use one of them in a style now.</summary>
    public bool CanStyleNow =>
        StylesOffered && core.Request is ActionRequest && !playingTheLog && MenuBattler.Pokemon != null && core.AnyStyleNow(InCore(MenuBattler));

    /// <summary>The move in this slot of the menu's Pokémon could be used in a style now.</summary>
    public bool CanStyleMove(int slot) => CanStyleNow && core.CanUseInStyle(InCore(MenuBattler), slot);

    /// <summary>The STYLE button: none, STRONG, AGILE and none again; false (and disarmed) where no move can be used in a style.</summary>
    public bool ToggleStyle()
    {
        if (!CanStyleNow)
        {
            StyleArmed = MoveStyle.None;
            return false;
        }
        StyleArmed = StyleArmed switch { MoveStyle.None => MoveStyle.Strong, MoveStyle.Strong => MoveStyle.Agile, _ => MoveStyle.None };
        return true;
    }

    /// <summary>A move chosen with a style armed is used in it, where the move can be.</summary>
    private BattleChoice WithStyleArmed(BattleChoice choice)
    {
        var armed = StyleArmed;
        StyleArmed = MoveStyle.None;
        if (armed == MoveStyle.None || choice.Kind != ChoiceKind.Fight || choice.Move < 0 || !CanStyleMove(choice.Move)) return choice;
        if (choice.Mega || choice.ZMove || choice.UltraBurst || choice.Dynamax || choice.Terastallize || choice.Tale != null || choice.Mask != null || choice.Rotation != 0) return choice;
        return choice with { Style = armed };
    }

    /// <summary>A style's line on screen: its sound.</summary>
    private void ShowStyle(BattleEvent happening)
    {
        if (happening is StyleUsed used) Sound(used.Style == MoveStyle.Strong ? "select" : "cursor", used.Place.Side);
    }
}
