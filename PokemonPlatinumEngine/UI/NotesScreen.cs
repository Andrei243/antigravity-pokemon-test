using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.UI;

/// <summary>
/// A professor's unfinished notes on their table (plan 46 · CP27, the chapters' A-1; style guide, "Menu screens", "A
/// professor's notes"): a page at a time, left and right turning it as the Book of Tales' do. Opened by a script's
/// <c>notes</c>, which hears whether the last page was reached (<see cref="ReachedTheLast"/>). Its logic takes no input
/// (<see cref="Open"/>, <see cref="Turn"/>, <see cref="Close"/>) and it touches no GPU, so a headless game may open it.
/// </summary>
public class NotesScreen
{
    private const float AppearTime = 0.3f;
    private float openAge;

    public bool IsActive { get; private set; }

    /// <summary>Whose notes are open (<see cref="ProfessorsNotes.Who"/>).</summary>
    public string Who { get; private set; } = "";

    /// <summary>The page open, from 0.</summary>
    public int Page { get; private set; }

    /// <summary>How many pages the notes have.</summary>
    public int Count => ProfessorsNotes.PageCount(Who);

    /// <summary>Whether the reader has turned to the last page since the notes were opened.</summary>
    public bool ReachedTheLast { get; private set; }

    /// <summary>How far the notes have come up, 0..1.</summary>
    public float Appear => Math.Clamp(openAge / AppearTime, 0f, 1f);

    public void Open(string who)
    {
        IsActive = true;
        Who = who;
        Page = 0;
        ReachedTheLast = Count <= 1;
        openAge = 0f;
        AudioManager.PlaySound("page");
    }

    public void Close() => IsActive = false;

    /// <summary>To the next page (+1) or the one before (−1), as far as the notes go.</summary>
    public void Turn(int way)
    {
        int next = Math.Clamp(Page + Math.Sign(way), 0, Math.Max(0, Count - 1));
        if (next == Page) return;
        Page = next;
        if (Page == Count - 1) ReachedTheLast = true;
        AudioManager.PlaySound("page");
    }

    /// <summary>The pointer (plan 12 · Q6): 0 the arrow to the page before, 1 the arrow to the next, where each is drawn.</summary>
    public int? HitTest(System.Numerics.Vector2 at)
    {
        if (!IsActive) return null;
        var (before, next) = ModernUi.BookArrows(GameEngine.VirtualWidth, GameEngine.VirtualHeight);
        if (Page > 0 && Kit.UiPointer.Inside(before, at)) return 0;
        if (Page < Count - 1 && Kit.UiPointer.Inside(next, at)) return 1;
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
        else if (InputManager.IsActionPressed(GameAction.Confirm) && Page < Count - 1) Turn(1);
        else if (InputManager.IsActionPressed(GameAction.Cancel) || InputManager.IsActionPressed(GameAction.Confirm))
        {
            Close();
            AudioManager.PlaySound("cancel");
        }
    }

    public void Draw(int screenWidth, int screenHeight)
    {
        if (!IsActive) return;
        ModernUi.DrawNotes(screenWidth, screenHeight, this, Appear);
    }
}
