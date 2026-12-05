using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// A room left for an open map opens on it as any way does (found 2026-12-05): the open field is entered at the
/// transition's midpoint, and it took the flow's state for the field's there, so the transition was over, the
/// picture cut from black to the field in one frame and what a transition's end does was never done. A whole game with
/// no window, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class OpenDoorFadeTests
{
    [Fact]
    public void ARoomsWayOutToAnOpenMapOpensOnItAsAnyWayDoes()
    {
        Headless.Play(engine =>
        {
            var map = OpenLabGame.Lay(engine);
            var game = engine.Drive;
            // (the lab's house again, so the test holds the room itself: a room of a name is the last one added)
            var house = OpenWorldPlacesTests.LabHouse();
            game.AddRoom(house);
            game.Place(house, 3, 6, Direction.Down);
            game.TrainersLookOnArrival = false;

            // A step south onto the way out, then the transition, frame by frame
            bool shut = false, opening = false;
            int openingFrames = 0;
            for (int f = 0; f < 600 && !(game.OpenField != null && game.State == GameState.Overworld); f++)
            {
                engine.Steering = game.OpenField == null && game.State == GameState.Overworld ? (Direction.Down, false) : null;
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
                if (game.State != GameState.Transition) continue;
                if (game.OpenField == null) shut = true;
                else
                {
                    // The field has been entered behind the dark, and the picture is still to open on it
                    opening = true;
                    openingFrames++;
                }
            }
            engine.Steering = null;
            Assert.True(shut, "The way out closes the picture first.");
            Assert.True(opening, "The picture opens on the open map: the transition isn't over as the field is entered.");
            Assert.True(openingFrames >= 5, $"The opening lasted {openingFrames} frames.");
            Assert.NotNull(game.OpenField);
            Assert.Equal(GameState.Overworld, game.State);
            Assert.Equal("OpenLab", game.OpenMap!.Name);
        });
    }
}
