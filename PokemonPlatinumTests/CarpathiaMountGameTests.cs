using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's pony in the whole game with no window (plan 46 · CP21): in a game begun in Carpathia and on its open
/// map, the Mount key is refused until the pony is lent and gets on once it is, at the foot of Route 4; and a game
/// begun elsewhere and put down on Carpathia's open map goes by the open map's region too, never by the grid map it
/// was put down from. It seeds the dice, so it runs with the recordings, alone.
/// </summary>
[Collection("Recordings")]
public class CarpathiaMountGameTests
{
    private const float Frame = 1f / 60f;

    private static void Press(GameEngine engine, GameAction action)
    {
        InputManager.Feed(ActionFrame.Press(action));
        engine.Update(Frame);
        InputManager.Feed(ActionFrame.None);
        engine.Update(Frame);
        InputManager.Feed(null);
    }

    private static void RidesThePony(GameEngine engine)
    {
        var game = engine.Drive;
        var open = engine.OpenMapNamed("Carpathia");
        Assert.NotNull(open);
        game.PlaceOpen(open!, "route_4_foot");
        for (int f = 0; f < 10; f++) engine.Update(Frame);
        Assert.Equal(OpenStance.Standing, game.OpenPlayer!.Body.Stance);

        // No pony lent yet
        Assert.Equal(MountRefusal.NoMount, game.WhyNotMount);
        Press(engine, GameAction.Mount);
        Assert.False(game.OpenMounted);

        game.Story.Set(MountRules.CarpathiaPonyFlag);
        Assert.Equal(MountRefusal.None, game.WhyNotMount);
        Press(engine, GameAction.Mount);
        Assert.True(game.OpenMounted);
        Press(engine, GameAction.Mount);
        Assert.False(game.OpenMounted);
    }

    [Fact]
    public void AGameBegunInCarpathiaRidesThePonyOnceLent() =>
        Headless.Play(RidesThePony, region: RegionDatabase.Carpathia);

    [Fact]
    public void AGameBegunElsewhereRidesThePonyOnCarpathiasOpenMap() =>
        Headless.Play(engine =>
        {
            Headless.PastTheOpening(engine);
            RidesThePony(engine);
        });
}
