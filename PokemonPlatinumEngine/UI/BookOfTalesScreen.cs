using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// The Book of Tales (plan 46 · CP11; style guide, "Menu screens", "The Book of Tales"): the tales learned, one to a page
/// in the order the table has them, each with its story and what it does when told; left and right turn the page, as
/// the Journal's do. Opened from the bag or the item button. Its logic takes no input (<see cref="Turn"/>, <see cref="Close"/>),
/// so tests and the harness drive it, and it touches no GPU, so a headless game may open it.
/// </summary>
public class BookOfTalesScreen
{
    private const float AppearTime = 0.3f;
    private float openAge;

    public bool IsActive { get; private set; }

    /// <summary>The tales learned, by id, as the Book was opened.</summary>
    public IReadOnlyList<string> Tales { get; private set; } = Array.Empty<string>();

    /// <summary>The page open, from the first tale (0).</summary>
    public int Page { get; private set; }

    /// <summary>The tale on the open page, or null for a Book with none.</summary>
    public string? Current => Page < Tales.Count ? Tales[Page] : null;

    /// <summary>How far the Book has come up, 0..1.</summary>
    public float Appear => Math.Clamp(openAge / AppearTime, 0f, 1f);

    /// <summary>
    /// Who wakes to each tale, as the Book was opened (plan 46 · CP12): the species bound to the tale by the names the
    /// Pokédex has them by (an unseen one is null), in the table's order. A tale with none has no entry.
    /// </summary>
    public IReadOnlyDictionary<string, IReadOnlyList<string?>> Wakers { get; private set; } = new Dictionary<string, IReadOnlyList<string?>>();

    /// <summary>Who wakes to the tale on the open page, or none.</summary>
    public IReadOnlyList<string?> WakersNow => Current != null && Wakers.TryGetValue(Current, out var who) ? who : Array.Empty<string?>();

    public void Open(IReadOnlyList<string> tales, IReadOnlyDictionary<string, IReadOnlyList<string?>>? wakers = null)
    {
        IsActive = true;
        Tales = tales;
        Wakers = wakers ?? new Dictionary<string, IReadOnlyList<string?>>();
        Page = 0;
        openAge = 0f;
        AudioManager.PlaySound("page");
    }

    public void Close() => IsActive = false;

    /// <summary>To the next page (+1) or the one before (−1), as far as the tales learned go.</summary>
    public void Turn(int way)
    {
        int next = Math.Clamp(Page + Math.Sign(way), 0, Math.Max(0, Tales.Count - 1));
        if (next == Page) return;
        Page = next;
        AudioManager.PlaySound("page");
    }

    /// <summary>The pointer (plan 12 · Q6): 0 the arrow to the page before, 1 the arrow to the next, where each is drawn.</summary>
    public int? HitTest(System.Numerics.Vector2 at)
    {
        if (!IsActive) return null;
        var (before, next) = ModernUi.BookArrows(GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        if (Page > 0 && Kit.UiPointer.Inside(before, at)) return 0;
        if (Page < Tales.Count - 1 && Kit.UiPointer.Inside(next, at)) return 1;
        return null;
    }

    /// <summary>Hovering an arrow changes nothing: the pages turn on a click alone.</summary>
    public void PointAt(int index) { }

    /// <summary>A click on an arrow turns the page.</summary>
    public bool Press(int index)
    {
        Turn(index == 0 ? -1 : 1);
        return true;
    }

    public void Update(float dt = 1f / 60f)
    {
        if (!IsActive) return;
        openAge += dt;
        if (InputManager.IsActionPressed(GameAction.Left)) Turn(-1);
        else if (InputManager.IsActionPressed(GameAction.Right)) Turn(1);
        else if (InputManager.IsActionPressed(GameAction.Cancel) || InputManager.IsActionPressed(GameAction.Confirm))
        {
            Close();
            AudioManager.PlaySound("cancel");
        }
    }

    public void Draw(int screenWidth, int screenHeight)
    {
        if (!IsActive) return;
        ModernUi.DrawBookOfTales(screenWidth, screenHeight, this, Appear);
    }
}
