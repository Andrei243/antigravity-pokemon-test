using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>The open camera's mouse look and the stick turned by it: up goes the way the camera looks, right to its right.</summary>
public class OrbitCameraControlsTests
{
    [Fact]
    public void UpGoesTheWayTheCameraLooksAndRightToItsRight()
    {
        var camera = new OrbitCamera();
        // Looking south (yaw 0, +Z): up is south, right is west
        camera.Face(0);
        var (x, z) = camera.Steer(0, -1);
        Assert.Equal(0, x, 6); Assert.Equal(1, z, 6);
        (x, z) = camera.Steer(1, 0);
        Assert.Equal(-1, x, 6); Assert.Equal(0, z, 6);
        // Looking east (a quarter turn): up is east, right is south
        camera.Face(System.Math.PI / 2);
        (x, z) = camera.Steer(0, -1);
        Assert.Equal(1, x, 6); Assert.Equal(0, z, 6);
        (x, z) = camera.Steer(1, 0);
        Assert.Equal(0, x, 6); Assert.Equal(1, z, 6);
    }

    [Fact]
    public void TheMouseTurnsAndTipsTheCameraWithinLimits()
    {
        var camera = new OrbitCamera();
        camera.Face(0);
        camera.Look(0.5, 0);
        Assert.True(camera.Yaw > 5.5 || camera.Yaw < 0.1 + 6.3); // turned right: the yaw fell
        camera.Look(0, 100);
        Assert.Equal(OrbitCamera.MouseHighestPitch, camera.Pitch, 9);
        camera.Look(0, -100);
        Assert.Equal(OrbitCamera.MouseLowestPitch, camera.Pitch, 9);
    }

    [Fact]
    public void TheWheelBringsTheCameraNearerAndFartherWithinLimitsAndIsKeptFromPlaceToPlace()
    {
        var camera = new OrbitCamera();
        camera.Place(null, default, 0);
        Assert.Equal(OrbitCamera.Back, camera.Arm, 9);
        camera.Zoom(100);
        for (int i = 0; i < 120; i++) camera.Advance(1 / 60.0, 0, 0);
        Assert.Equal(OrbitCamera.NearestShare, camera.Zoomed, 6);
        camera.Reset(0);
        camera.Place(null, default, 0);
        Assert.Equal(OrbitCamera.Back * OrbitCamera.NearestShare, camera.Arm, 6);
        camera.Zoom(-100);
        for (int i = 0; i < 120; i++) camera.Advance(1 / 60.0, 0, 0);
        Assert.Equal(OrbitCamera.FarthestShare, camera.Zoomed, 6);
    }

    [Fact]
    public void ACapturedMousesButtonsArePressesAndItsPointerIsLeftOut()
    {
        var read = new InputFrame(1 / 60f, 0, ActionFrame.Press(GameAction.Run), Pointer: new PointerFrame(10, 20, PointerButtons.Click | PointerButtons.Inside, 0));
        var kept = CameraSteering.Buttons(read, new CapturedMouse(new Vector2(5, 3), 1, Click: true, Held: true, RightClick: true), GameAction.Menu);
        Assert.Equal(default, kept.Pointer);
        foreach (var action in new[] { GameAction.Confirm, GameAction.Menu, GameAction.Run }) Assert.NotEqual(0u, kept.Actions.Pressed & 1u << (int)action);
        // The button held on is A held down, and pressed no more
        kept = CameraSteering.Buttons(read with { Actions = ActionFrame.None }, new CapturedMouse(default, 0, false, Held: true, false), GameAction.Menu);
        Assert.Equal(0u, kept.Actions.Pressed);
        Assert.Equal(1u << (int)GameAction.Confirm, kept.Actions.Down);
    }

    [Fact]
    public void TheRightStickTurnsNothingInItsDeadZoneAndGentlyJustPastIt()
    {
        Assert.Equal(Vector2.Zero, CameraSteering.PastTheDeadZone(new Vector2(0.2f, 0.1f), 0.35f));
        Assert.InRange(CameraSteering.PastTheDeadZone(new Vector2(0.45f, 0f), 0.35f).X, 0.001f, 0.05f);
        Assert.Equal(1f, CameraSteering.PastTheDeadZone(new Vector2(1f, 0f), 0.35f).X, 4);
    }

    [Fact]
    public void TheCameraStaysWhereTheMouseLeftItWhenFollowingIsOff()
    {
        var camera = new OrbitCamera { FollowsPlayer = false };
        camera.Face(0);
        for (int i = 0; i < 600; i++) camera.Advance(0.05, 16384, 3);
        Assert.Equal(0, camera.Yaw, 9);
    }
}
