using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 32's decision 17, as the user answered it on 2026-12-14: in an open map the stick steers by the camera, up
/// walking the way the camera looks. The turn is made where the game's own window reads the stick
/// (<see cref="CameraSteering"/>), before the frame is kept, so the frame and its recording hold the stick in the
/// world's ways and the rules never read the camera.
/// </summary>
public class CameraSteeringTests
{
    private static readonly double LooksEast = System.Math.PI / 2, LooksSouth = 0, LooksNorth = System.Math.PI;

    [Fact]
    public void UpWalksTheWayTheCameraLooksAndRightToItsRight()
    {
        // Up, at a camera looking east, is east (+X)
        var up = CameraSteering.Turn(ActionFrame.Stick(0, -127), LooksEast);
        Assert.Equal(127, up.MoveX);
        Assert.Equal(0, up.MoveY);
        // Right, at the same camera, is south (+Z)
        var right = CameraSteering.Turn(ActionFrame.Stick(127, 0), LooksEast);
        Assert.Equal(0, right.MoveX);
        Assert.Equal(127, right.MoveY);
        // A camera looking south: up is south, right is west
        Assert.Equal((0, 127), Tilt(CameraSteering.Turn(ActionFrame.Stick(0, -127), LooksSouth)));
        Assert.Equal((-127, 0), Tilt(CameraSteering.Turn(ActionFrame.Stick(127, 0), LooksSouth)));
        // A camera looking north is the world's own ways
        Assert.Equal((64, -100), Tilt(CameraSteering.Turn(ActionFrame.Stick(64, -100), LooksNorth)));
    }

    [Fact]
    public void TheKeysAreTurnedAsAFullTiltAndTheirBitsAreLeftForTheMenus()
    {
        // The up key alone, at a camera looking east: a full tilt east, and the up key still held for whatever reads it
        var keys = ActionFrame.None.Next(new[] { GameAction.Up });
        var turned = CameraSteering.Turn(keys, LooksEast);
        Assert.Equal((127, 0), Tilt(turned));
        Assert.True(turned.IsDown(GameAction.Up));
        Assert.False(turned.IsDown(GameAction.Right));
        Assert.Equal(keys.Down, turned.Down);
        Assert.Equal(keys.Pressed, turned.Pressed);
        // and the stick as the rules read it is east at a full tilt
        var stick = InputManager.StickOf(turned);
        Assert.Equal(1f, stick.X, 3);
        Assert.Equal(0f, stick.Y, 3);
    }

    [Fact]
    public void NothingHeldStaysNothingAndNoCameraLeavesTheFrameAsItIs()
    {
        Assert.Equal(ActionFrame.None, CameraSteering.Turn(ActionFrame.None, LooksEast));
        var pressed = ActionFrame.Press(GameAction.Confirm);
        Assert.Equal(pressed, CameraSteering.Turn(pressed, LooksEast));
        var stick = ActionFrame.Stick(30, -90);
        Assert.Equal(stick, CameraSteering.Turn(stick, null));
    }

    [Fact]
    public void ASmallTiltIsNeverTurnedIntoNone()
    {
        // A tilt of one, turned by an eighth: both axes would round to nought, which the rules would read as the keys' bits
        for (int k = 0; k < 16; k++)
        {
            double yaw = k * System.Math.PI / 8 + 0.1;
            var turned = CameraSteering.Turn(new ActionFrame(0, 0) { MoveX = 1, MoveY = 0 }, yaw);
            Assert.False(turned.MoveX == 0 && turned.MoveY == 0, $"at {yaw:0.00} the tilt came to nothing");
        }
    }

    [Fact]
    public void AFullTiltTurnedStaysAFullTilt()
    {
        for (int k = 0; k < 64; k++)
        {
            double yaw = k * System.Math.PI / 32 + 0.013;
            var turned = CameraSteering.Turn(ActionFrame.Stick(0, -127), yaw);
            double length = System.Math.Sqrt(turned.MoveX * turned.MoveX + turned.MoveY * turned.MoveY);
            Assert.InRange(length, 126.0, 127.5);
            // and its way is the camera's to within a step of the stick's
            var (x, z) = OrbitCamera.SteerAt(yaw, 0, -1);
            Assert.InRange(System.Math.Abs(turned.MoveX / 127.0 - x) + System.Math.Abs(turned.MoveY / 127.0 - z), 0, 0.012);
        }
    }

    [Fact]
    public void AnInputFrameIsTurnedInItsActionsAlone()
    {
        var frame = new InputFrame(1f / 60f, 1234, ActionFrame.Stick(0, -127), WindowEvents.Unfocused);
        var turned = CameraSteering.Turn(frame, LooksEast);
        Assert.Equal(frame.Dt, turned.Dt);
        Assert.Equal(frame.UtcTicks, turned.UtcTicks);
        Assert.Equal(frame.Window, turned.Window);
        Assert.Equal((127, 0), Tilt(turned.Actions));
        Assert.Equal(frame, CameraSteering.Turn(frame, null));
    }

    private static (int X, int Y) Tilt(ActionFrame frame) => (frame.MoveX, frame.MoveY);
}
