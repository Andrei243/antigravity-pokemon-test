using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// A café's card (plan 43 · LF9; style guide, "Menu screens", "The café's card"): the café's name, its ten stamps, those
/// given filled, and the tenth's gift once it is given. A or B puts it away. The logic takes no input but what it is
/// handed; <see cref="Update"/> reads the keys.
/// </summary>
public sealed class CafeCardScreen
{
    public bool IsActive { get; private set; }

    /// <summary>The café shown, by its id.</summary>
    public string Cafe { get; private set; } = "";

    public int Stamps { get; private set; }
    public bool Gifted { get; private set; }

    /// <summary>The card of a café, with what its card holds.</summary>
    public void Open(string cafe, CafeCard? card)
    {
        Cafe = cafe;
        Stamps = card?.Stamps ?? 0;
        Gifted = card?.Gifted ?? false;
        IsActive = true;
    }

    public void Close() => IsActive = false;

    /// <summary>A frame of the game: the keys read.</summary>
    public void Update()
    {
        if (!IsActive) return;
        if (InputManager.IsActionPressed(GameAction.Confirm) || InputManager.IsActionPressed(GameAction.Cancel)
            || InputManager.IsActionPressed(GameAction.Menu)) Close();
    }
}
