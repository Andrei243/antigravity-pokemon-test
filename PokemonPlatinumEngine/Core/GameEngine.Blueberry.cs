using System;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Blueberry Points in the game (plan 34 · PD11, its second session): a battle in the Terarium is written down as it ends
/// (<see cref="BlueberryPoints"/>), and the field's toast says so once the field is the player's again. Nothing is drawn.
/// </summary>
public partial class GameEngine
{
    private int pointsToTell;

    private void BlueberryPointsAfterBattle(BattleEngine fought)
    {
        if (fought.Kind != BattleKind.Normal) return;
        pointsToTell += BlueberryPoints.Add(flow.Story,
            BlueberryPoints.For(fought.Result, fought.IsTrainerBattle, fought.Core.IsRaid, flow.Open?.Map.Name,
                fought.Trainers.Any(t => t.Id.StartsWith(BlueberryPoints.Students, StringComparison.Ordinal))));
    }

    private void TellTheBlueberryPoints()
    {
        if (pointsToTell == 0 || !gameStarted) return;
        if (flow.State != GameState.Overworld || ScriptRunning || flow.Toast.Visible) return;
        int told = pointsToTell;
        pointsToTell = 0;
        ShowNotification(Text.Of("blueberry.points", ("n", told), ("all", flow.Story.Var(BlueberryPoints.Variable))));
    }
}
