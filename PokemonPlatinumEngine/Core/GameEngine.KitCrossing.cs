using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

// The body between kits (plan 30, the user's note to decision 4; style guide, "Grown characters", "The body between
// kits"): a crossing between a region whose people are chibi and one whose people are grown shows the player's body
// changing, on a stage of its own between the departure's fade and the arrival's. Every crossing goes through CrossTo,
// so the vessel, Fly between regions, a script's travel to and the hub all bring it.
public partial class GameEngine
{
    private (Region Region, MapSpot Spot)? kitCrossingTo;

    /// <summary>
    /// Whether a crossing into <paramref name="region"/> shows the change: the kits differ, a screen is there to show it
    /// and no scene is being hurried. A game with no screen crosses as it always did.
    /// </summary>
    private bool ShowsTheKitCrossing(Region region) =>
        KitCrossing.Shows(KitHere, RegionKitOverride ?? region.Kit, IsHeadless, skipPhase != SkipPhase.None);

    /// <summary>The scene begun: both bodies made while the picture is dark, then the stage.</summary>
    private void BeginKitCrossing(Region region, MapSpot spot)
    {
        var to = RegionKitOverride ?? region.Kit;
        string look = PlayerIdentity.Character;
        string from = CharacterStyle.InKit(look, KitHere), into = CharacterStyle.InKit(look, to);
        CharacterModels.Preload(new[] { from, into });
        kitCrossingTo = (region, spot);
        StartTransition(GameState.KitCrossing, () =>
        {
            // Both rigs made behind the dark, so the stage never waits a frame for one
            CharacterModels.Get(from, renderContext.Shaders);
            CharacterModels.Get(into, renderContext.Shaders);
            flow.KitCrossingScreen.Begin(from, into, to == CharacterKit.Grown,
                Text.Of("kitCrossing.into", ("region", ModernUi.PhotoRegionName(region.Id))));
        });
    }

    /// <summary>The scene is over: the arrival as every crossing has it.</summary>
    private void FinishKitCrossing()
    {
        if (kitCrossingTo is not { } crossing)
        {
            StartTransition(GameState.Overworld, null);
            return;
        }
        kitCrossingTo = null;
        ArriveAcrossTheBorder(crossing.Region, crossing.Spot);
    }

    internal sealed partial class Driver
    {
        /// <summary>The body between kits' screen (plan 30), for the harness's shots and tests.</summary>
        public KitCrossingScreen KitCrossing => game.flow.KitCrossingScreen;
    }
}

/// <summary>When a crossing shows the body between kits (plan 30): GPU-free, so tests hold it.</summary>
public static class KitCrossing
{
    public static bool Shows(CharacterKit from, CharacterKit to, bool headless, bool hurried) =>
        from != to && !headless && !hurried;
}
