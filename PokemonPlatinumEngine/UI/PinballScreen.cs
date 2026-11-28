using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models.Cabinets;
using PokemonPlatinumEngine.UI.Kit;

namespace PokemonPlatinumEngine.UI;

/// <summary>Where the pinball table stands: its card, the game, asking to give up, the game's end.</summary>
public enum PinballPhase { Intro, Play, ConfirmQuit, Result }

/// <summary>
/// The arcade's pinball table (plan 42 · PS10; style guide, "The pinball table"): a game of <see cref="Pinball"/> stepped
/// sixty times a second. The left and right arrows (or the shoulder buttons) hold the flippers and the A button pulls the
/// plunger when the ball waits. <see cref="Step"/> and the other steps take no input of their own, so tests and the
/// harness drive it. A game given up pays nothing.
/// </summary>
public sealed class PinballScreen : IPointable
{
    private const float AppearTime = 0.35f;
    /// <summary>The most frames of the table one update plays, so a long frame never runs away.</summary>
    private const int MostStepsPerUpdate = 4;

    private float owed;
    /// <summary>A pull of the plunger not yet taken by a step: an update may run none (a fast frame limit, an uneven frame).</summary>
    private bool plungerPulled;

    public bool IsActive { get; private set; }
    public PinballPhase Phase { get; private set; }
    public Pinball? Table { get; private set; }

    /// <summary>The best score before this game.</summary>
    public int Best { get; private set; }

    /// <summary>The answer under the cursor of a question: 0 PLAY or YES, 1 LEAVE or NO.</summary>
    public int Choice { get; private set; }

    public float Age { get; private set; }

    /// <summary>What the table says now.</summary>
    public string Line { get; private set; } = "";

    /// <summary>Whether the game was played to its last ball, not left or given up.</summary>
    public bool Played { get; private set; }

    /// <summary>The coins the game won (nothing unless it was played out).</summary>
    public int Outcome => Played ? Table?.Coins ?? 0 : 0;

    public int Score => Table?.Score ?? 0;

    public void Open(uint seed, IReadOnlyList<string> seen, int best)
    {
        Table = new Pinball(seed, seen);
        Best = best;
        Choice = 0;
        Age = 0f;
        owed = 0f;
        plungerPulled = false;
        Played = false;
        Phase = PinballPhase.Intro;
        Line = Text.Of("cabinet.pinball.line.intro", ("balls", Pinball.Balls));
        IsActive = true;
        AudioManager.PlaySound("menu_open");
    }

    public void Close()
    {
        if (!IsActive) return;
        IsActive = false;
        AudioManager.PlaySound("menu_close");
    }

    /// <summary>One frame of the table with what is held, its sounds and its line.</summary>
    public PinballEvent Step(PinballInput input)
    {
        if (!IsActive || Phase != PinballPhase.Play || Table is not { } table) return PinballEvent.None;
        var events = table.Step(input);
        if ((events & PinballEvent.Flip) != 0) AudioManager.PlaySound("cursor");
        if ((events & PinballEvent.Launched) != 0)
        {
            AudioManager.PlaySound("select");
            Line = Text.Of("cabinet.pinball.line.launched");
        }
        if ((events & PinballEvent.Bumper) != 0) AudioManager.PlaySound("hit_normal");
        if ((events & (PinballEvent.Lane | PinballEvent.Spinner | PinballEvent.Target)) != 0) AudioManager.PlaySound("coin_land");
        if ((events & PinballEvent.SpeciesShown) != 0 && table.Shown is { } species)
            Line = Text.Of("cabinet.pinball.line.shown", ("name", Data.LocalNames.Species(species)));
        if ((events & PinballEvent.Bonus) != 0)
        {
            AudioManager.PlaySound("hit_super");
            Line = Text.Of("cabinet.pinball.line.bonus", ("points", Pinball.BonusScore.ToString("N0")));
        }
        if ((events & PinballEvent.Drain) != 0)
        {
            AudioManager.PlaySound("error");
            if (table.Over) ToResult();
            else Line = Text.Of("cabinet.pinball.line.drain", ("balls", table.BallsLeft));
        }
        return events;
    }

    private void ToResult()
    {
        Played = true;
        Phase = PinballPhase.Result;
        Line = Text.Of("cabinet.pinball.line.over", ("score", Score.ToString("N0")), ("coins", Outcome));
    }

    public void Move(int dx, int dy)
    {
        if (!IsActive || (dx == 0 && dy == 0) || Phase is not (PinballPhase.Intro or PinballPhase.ConfirmQuit)) return;
        Choice = 1 - Choice;
        AudioManager.PlaySound("cursor");
    }

    public void Confirm()
    {
        if (!IsActive) return;
        switch (Phase)
        {
            case PinballPhase.Intro:
                if (Choice == 1)
                {
                    Close();
                    return;
                }
                Phase = PinballPhase.Play;
                Line = Text.Of("cabinet.pinball.line.plunger");
                AudioManager.PlaySound("select");
                break;
            case PinballPhase.ConfirmQuit:
                if (Choice == 0) Close();
                else
                {
                    Phase = PinballPhase.Play;
                    AudioManager.PlaySound("cancel");
                }
                break;
            case PinballPhase.Result:
                Close();
                break;
        }
    }

    public void Cancel()
    {
        if (!IsActive) return;
        switch (Phase)
        {
            case PinballPhase.Intro or PinballPhase.Result:
                Close();
                break;
            case PinballPhase.Play:
                plungerPulled = false;
                Phase = PinballPhase.ConfirmQuit;
                Choice = 1;
                AudioManager.PlaySound("select");
                break;
            case PinballPhase.ConfirmQuit:
                Phase = PinballPhase.Play;
                AudioManager.PlaySound("cancel");
                break;
        }
    }

    /// <summary>
    /// A frame of <paramref name="dt"/> seconds in play: the table stepped as often as sixty a second comes to, with the
    /// flippers held as they are. A pull of the plunger is kept until a step takes it.
    /// </summary>
    public void Advance(float dt, bool left, bool right, bool pulled)
    {
        if (!IsActive || Phase != PinballPhase.Play) return;
        plungerPulled |= pulled;
        owed = Math.Min(owed + dt * Pinball.Rate, MostStepsPerUpdate);
        while (owed >= 1f && Phase == PinballPhase.Play)
        {
            owed -= 1f;
            Step(new PinballInput(left, right, plungerPulled));
            plungerPulled = false;
        }
    }

    public void Update(float dt)
    {
        if (!IsActive) return;
        Age += dt;
        if (Phase == PinballPhase.Play)
        {
            if (InputManager.IsActionPressed(GameAction.Cancel))
            {
                Cancel();
                return;
            }
            bool left = InputManager.IsActionDown(GameAction.Left) || InputManager.IsActionDown(GameAction.PageLeft);
            bool right = InputManager.IsActionDown(GameAction.Right) || InputManager.IsActionDown(GameAction.PageRight);
            Advance(dt, left, right, InputManager.IsActionPressed(GameAction.Confirm));
            return;
        }
        if (InputManager.IsActionPressed(GameAction.Cancel)) Cancel();
        else if (InputManager.IsActionPressed(GameAction.Confirm)) Confirm();
        else Move(InputManager.Axis(GameAction.Left, GameAction.Right), InputManager.Axis(GameAction.Up, GameAction.Down));
    }

    // ------------------------------------------------------------------ the pointer: a question's buttons, a click for the plunger

    public int? HitTest(Vector2 at) => !IsActive ? null : Phase switch
    {
        PinballPhase.Intro or PinballPhase.ConfirmQuit => UiPointer.Hit(ModernUi.PromptButtons(GameEngine.VirtualWidth, GameEngine.VirtualHeight, 2), at),
        PinballPhase.Result => UiPointer.Anywhere,
        PinballPhase.Play when Table is { Waiting: true } => UiPointer.Anywhere,
        _ => null
    };

    public void PointAt(int index)
    {
        if (IsActive && Phase is PinballPhase.Intro or PinballPhase.ConfirmQuit && index is 0 or 1) Choice = index;
    }

    public void Draw(int screenWidth, int screenHeight)
    {
        if (!IsActive) return;
        ModernUi.DrawPinball(screenWidth, screenHeight, this, Math.Clamp(Age / AppearTime, 0f, 1f));
    }
}
