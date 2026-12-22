using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Lavinia's trial in the game (plan 46 · CP24, its second sitting; style guide, "The choir"): a script's
/// <c>choir go</c> opens the choir's screen, the voices cued by the stick's left, up and right, and the script hears 1 as
/// it is left with the chorus kept in time and 0 otherwise. Nothing of the player's is in it. A game with no window
/// leads it at once by the autopilot.
/// </summary>
public partial class GameEngine
{
    /// <summary>A song begun; its melody is drawn from <see cref="Dice"/>, or a tool's seed.</summary>
    internal void OpenChoir(uint? seed = null)
    {
        flow.ScriptAnswer = 0;
        var song = new ChoirSong(seed ?? (uint)Dice.New().Next(), Settings.TimingAssist);
        if (IsHeadless)
        {
            flow.ScriptAnswer = ChoirSong.Play(song) ? 1 : 0;
            return;
        }
        flow.ChoirScreen.Open(song);
        flow.State = GameState.Choir;
    }

    /// <summary>The song the chorus sings: a bar counting in, then a chord to a beat, at the trial's tempo day and night.</summary>
    internal const string ChoirMusic = "carpathia/corul";

    private void UpdateChoir(float dt)
    {
        var screen = flow.ChoirScreen;
        var before = screen.Phase;
        if (InputManager.IsActionPressed(GameAction.Cancel)) screen.Cancel();
        else if (InputManager.IsActionPressed(GameAction.Confirm)) screen.Confirm();
        // Its song cuts in on the frame the count-in begins, or the entries and the beat would part
        if (before == ChoirPhase.Brief && screen.Phase == ChoirPhase.Singing) AudioManager.PlayMusic(ChoirMusic, immediate: true);
        ChoirVoice? cued =
            InputManager.IsActionPressed(GameAction.Left) ? ChoirVoice.Low
            : InputManager.IsActionPressed(GameAction.Up) ? ChoirVoice.Middle
            : InputManager.IsActionPressed(GameAction.Right) ? ChoirVoice.High
            : null;
        screen.Advance(dt, cued);
        if (screen.Happened == ChoirMark.Hit) AudioManager.PlaySound("select");
        else if (screen.Happened == ChoirMark.Missed) AudioManager.PlaySound("bump");

        if (!screen.IsActive)
        {
            flow.ScriptAnswer = screen.Passed ? 1 : 0;
            flow.State = GameState.Overworld;
            PlayFieldMusic();
        }
    }

    private void DrawChoir() => ModernUi.DrawChoir(VirtualWidth, VirtualHeight, flow.ChoirScreen);

    internal sealed partial class Driver
    {
        /// <summary>Lavinia's choir on its screen (plan 46 · CP24), and a song opened on a tool's seed.</summary>
        public ChoirScreen ChoirScreen => game.flow.ChoirScreen;
        public void OpenChoir(uint seed) => game.OpenChoir(seed);
    }
}
