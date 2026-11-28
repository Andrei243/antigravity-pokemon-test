using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>Where the café's shift stands: its card, the counter, asking to give up, the shift's end.</summary>
public enum CafeOrdersPhase { Intro, Shift, ConfirmQuit, Result }

/// <summary>
/// The café of orders on its screen (plan 42 · PS10; style guide, "The tray"): a shift of <see cref="CafeOrders"/> run
/// sixty frames a second, the shelf's ten pieces in two rows of five with CLEAR THE TRAY under them. Its steps take no
/// input of their own (<see cref="Move"/>, <see cref="Confirm"/>, <see cref="Cancel"/>, <see cref="Frame"/>), so tests
/// and the harness drive it; the pointer's indices are the shelf's tiles. A shift given up pays nothing.
/// </summary>
public sealed class CafeOrdersScreen : IPointable
{
    private const float AppearTime = 0.35f;
    private const int MostFramesPerUpdate = 4;

    /// <summary>The shelf's pieces, then CLEAR THE TRAY.</summary>
    public const int Pieces = 10, ClearIndex = 10;

    private float owed;
    private int column;

    public bool IsActive { get; private set; }
    public CafeOrdersPhase Phase { get; private set; }
    public CafeOrders? Shift { get; private set; }
    public Cafe? Cafe { get; private set; }

    /// <summary>The team's Pokémon that may come to the counter: their names on screen and their species.</summary>
    public IReadOnlyList<(string Name, string Species)> Team { get; private set; } = Array.Empty<(string, string)>();

    public int Cursor { get; private set; }

    /// <summary>The answer under the cursor of a question: 0 START or YES, 1 LEAVE or NO.</summary>
    public int Choice { get; private set; }

    public float Age { get; private set; }

    /// <summary>What is said under the counter now.</summary>
    public string Line { get; private set; } = "";

    /// <summary>Whether the shift was worked to its end, not left or given up.</summary>
    public bool Played { get; private set; }

    /// <summary>The tips of a shift worked to its end, or −1 for one left or given up.</summary>
    public int Outcome => Played ? Shift?.Tips ?? 0 : -1;

    public void Open(Cafe cafe, CafeOrders shift, IReadOnlyList<(string Name, string Species)> team)
    {
        Cafe = cafe;
        Shift = shift;
        Team = team;
        Cursor = 0;
        column = 0;
        Choice = 0;
        Age = 0f;
        owed = 0f;
        Played = false;
        Phase = CafeOrdersPhase.Intro;
        Line = Text.Of("cafe.orders.line.intro", ("customers", CafeOrders.Customers));
        IsActive = true;
        AudioManager.PlaySound("menu_open");
    }

    public void Close()
    {
        if (!IsActive) return;
        IsActive = false;
        AudioManager.PlaySound("menu_close");
    }

    /// <summary>The customer's name on screen.</summary>
    public string GuestName
    {
        get
        {
            if (Shift == null) return "";
            var guest = Shift.Guest;
            if (guest.IsPokemon && guest.Member < Team.Count) return Team[guest.Member].Name;
            int regular = Math.Max(0, guest.Regular);
            return Text.Of($"cafe.orders.regular.{regular}");
        }
    }

    /// <summary>A piece's name on screen.</summary>
    public static string PieceName(CafePiece piece)
    {
        string tag = piece.ToString().ToLowerInvariant();
        return Text.Of($"cafe.orders.piece.{tag}");
    }

    /// <summary>A drink's or a dish's name on screen.</summary>
    public static string ItemName(CafeItem item)
    {
        string id = item.Id;
        return item.IsDish ? Text.Of($"cafe.orders.dish.{id}") : Text.Of($"cafe.drink.{id}");
    }

    public void Move(int dx, int dy)
    {
        if (!IsActive || (dx == 0 && dy == 0)) return;
        if (Phase is CafeOrdersPhase.Intro or CafeOrdersPhase.ConfirmQuit)
        {
            Choice = 1 - Choice;
            AudioManager.PlaySound("cursor");
            return;
        }
        if (Phase != CafeOrdersPhase.Shift) return;
        int row = Cursor == ClearIndex ? 2 : Cursor / 5;
        if (Cursor != ClearIndex) column = Cursor % 5;
        if (dy != 0) row = ((row + dy) % 3 + 3) % 3;
        if (dx != 0 && row < 2) column = ((column + dx) % 5 + 5) % 5;
        Cursor = row == 2 ? ClearIndex : row * 5 + column;
        AudioManager.PlaySound("cursor");
    }

    /// <summary>The A button: START or LEAVE; the piece under the cursor laid, or the tray cleared; YES or NO; the end put away.</summary>
    public void Confirm()
    {
        if (!IsActive) return;
        switch (Phase)
        {
            case CafeOrdersPhase.Intro:
                if (Choice == 1)
                {
                    Close();
                    return;
                }
                Phase = CafeOrdersPhase.Shift;
                SayArrival();
                AudioManager.PlaySound("select");
                break;
            case CafeOrdersPhase.Shift:
                if (Cursor == ClearIndex)
                {
                    Shift!.ClearTray();
                    AudioManager.PlaySound("cancel");
                }
                else Lay((CafePiece)Cursor);
                break;
            case CafeOrdersPhase.ConfirmQuit:
                if (Choice == 0) Close();
                else
                {
                    Phase = CafeOrdersPhase.Shift;
                    AudioManager.PlaySound("cancel");
                }
                break;
            case CafeOrdersPhase.Result:
                Close();
                break;
        }
    }

    /// <summary>A piece laid on the tray, with its sound and line.</summary>
    public CafeLay Lay(CafePiece piece)
    {
        if (!IsActive || Phase != CafeOrdersPhase.Shift || Shift is not { } shift) return CafeLay.Nothing;
        var result = shift.Lay(piece);
        switch (result)
        {
            case CafeLay.Added:
                AudioManager.PlaySound("select");
                break;
            case CafeLay.Wrong:
                AudioManager.PlaySound("error");
                Line = Text.Of("cafe.orders.line.wrong");
                break;
            case CafeLay.Made:
                AudioManager.PlaySound("coin_land");
                Line = Text.Of("cafe.orders.line.made");
                break;
            case CafeLay.Served:
                AudioManager.PlaySound("coin_land");
                Line = Text.Of("cafe.orders.line.served", ("tip", shift.LastTip.ToString("N0")));
                if (shift.Over) ToResult();
                break;
        }
        return result;
    }

    /// <summary>One frame of the shift: the patience running, the next customer coming.</summary>
    public CafeTick Frame()
    {
        if (!IsActive || Phase != CafeOrdersPhase.Shift || Shift is not { } shift) return CafeTick.None;
        var tick = shift.Tick();
        if (tick == CafeTick.Left)
        {
            AudioManager.PlaySound("error");
            Line = Text.Of("cafe.orders.line.left");
        }
        else if (tick == CafeTick.Arrived) SayArrival();
        if (shift.Over && Phase == CafeOrdersPhase.Shift) ToResult();
        return tick;
    }

    private void SayArrival() => Line = Text.Of("cafe.orders.line.arrived", ("name", GuestName));

    private void ToResult()
    {
        var shift = Shift!;
        Played = true;
        Phase = CafeOrdersPhase.Result;
        Line = Text.Of("cafe.orders.line.over", ("served", shift.Served), ("tips", shift.Tips.ToString("N0")));
    }

    /// <summary>The B button: the tray cleared, or with it empty the question whether to leave; NO or LEAVE at a question; the end put away.</summary>
    public void Cancel()
    {
        if (!IsActive) return;
        switch (Phase)
        {
            case CafeOrdersPhase.Intro or CafeOrdersPhase.Result:
                Close();
                break;
            case CafeOrdersPhase.Shift when Shift!.Tray.Count > 0:
                Shift.ClearTray();
                AudioManager.PlaySound("cancel");
                break;
            case CafeOrdersPhase.Shift:
                Phase = CafeOrdersPhase.ConfirmQuit;
                Choice = 1;
                AudioManager.PlaySound("select");
                break;
            case CafeOrdersPhase.ConfirmQuit:
                Phase = CafeOrdersPhase.Shift;
                AudioManager.PlaySound("cancel");
                break;
        }
    }

    public void Update(float dt)
    {
        if (!IsActive) return;
        Age += dt;
        if (InputManager.IsActionPressed(GameAction.Cancel)) Cancel();
        else if (InputManager.IsActionPressed(GameAction.Confirm)) Confirm();
        else Move(InputManager.Axis(GameAction.Left, GameAction.Right), InputManager.Axis(GameAction.Up, GameAction.Down));
        if (Phase != CafeOrdersPhase.Shift)
        {
            owed = 0f;
            return;
        }
        owed = Math.Min(owed + dt * CafeOrders.Rate, MostFramesPerUpdate);
        while (owed >= 1f && Phase == CafeOrdersPhase.Shift)
        {
            owed -= 1f;
            Frame();
        }
    }

    // ------------------------------------------------------------------ the pointer: the shelf's tiles and a question's buttons

    public int? HitTest(Vector2 at)
    {
        if (!IsActive) return null;
        switch (Phase)
        {
            case CafeOrdersPhase.Shift:
                for (int i = 0; i <= ClearIndex; i++)
                {
                    var r = ModernUi.CafeShelfRect(i);
                    if (at.X >= r.X && at.X < r.X + r.Width && at.Y >= r.Y && at.Y < r.Y + r.Height) return i;
                }
                return null;
            case CafeOrdersPhase.Intro or CafeOrdersPhase.ConfirmQuit:
                return UiPointer.Hit(ModernUi.PromptButtons(GameEngine.VirtualWidth, GameEngine.VirtualHeight, 2), at);
            default:
                return UiPointer.Anywhere;
        }
    }

    public void PointAt(int index)
    {
        if (!IsActive) return;
        if (Phase == CafeOrdersPhase.Shift && index >= 0 && index <= ClearIndex) Cursor = index;
        else if (Phase is CafeOrdersPhase.Intro or CafeOrdersPhase.ConfirmQuit && index is 0 or 1) Choice = index;
    }

    public void Draw(int screenWidth, int screenHeight)
    {
        if (!IsActive) return;
        ModernUi.DrawCafeOrders(screenWidth, screenHeight, this, Math.Clamp(Age / AppearTime, 0f, 1f));
    }
}
