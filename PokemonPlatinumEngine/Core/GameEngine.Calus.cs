using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Toma's trial in the game (plan 46 · CP23, its second sitting; style guide, "The căluș"): a script's <c>calus go</c>
/// opens the dance's screen, the steps danced by the stick's four ways, and the script hears 1 as it is left with the
/// figure danced and 0 otherwise. Nothing of the player's is in it. A game with no window dances it at once by the
/// autopilot.
/// </summary>
public partial class GameEngine
{
    /// <summary>A dance begun; its figure is drawn from <see cref="Dice"/>, or a tool's seed.</summary>
    internal void OpenCalus(uint? seed = null)
    {
        flow.ScriptAnswer = 0;
        var dance = new CalusDance(seed ?? (uint)Dice.New().Next(), Settings.TimingAssist);
        if (IsHeadless)
        {
            flow.ScriptAnswer = CalusDance.Play(dance) ? 1 : 0;
            return;
        }
        flow.CalusScreen.Open(dance);
        flow.State = GameState.Calus;
    }

    private void UpdateCalus(float dt)
    {
        var screen = flow.CalusScreen;
        if (InputManager.IsActionPressed(GameAction.Cancel)) screen.Cancel();
        else if (InputManager.IsActionPressed(GameAction.Confirm)) screen.Confirm();
        CalusStep? pressed =
            InputManager.IsActionPressed(GameAction.Left) ? CalusStep.Left
            : InputManager.IsActionPressed(GameAction.Right) ? CalusStep.Right
            : InputManager.IsActionPressed(GameAction.Up) ? CalusStep.Leap
            : InputManager.IsActionPressed(GameAction.Down) ? CalusStep.Click
            : null;
        screen.Advance(dt, pressed);
        if (screen.Happened == CalusMark.Hit) AudioManager.PlaySound("step_wood");
        else if (screen.Happened == CalusMark.Missed) AudioManager.PlaySound("bump");

        if (!screen.IsActive)
        {
            flow.ScriptAnswer = screen.Passed ? 1 : 0;
            flow.State = GameState.Overworld;
        }
    }

    private void DrawCalus() => ModernUi.DrawCalus(VirtualWidth, VirtualHeight, flow.CalusScreen);

    internal sealed partial class Driver
    {
        /// <summary>Toma's căluș on its screen (plan 46 · CP23), and a dance opened on a tool's seed.</summary>
        public CalusScreen CalusScreen => game.flow.CalusScreen;
        public void OpenCalus(uint seed) => game.OpenCalus(seed);
    }
}
