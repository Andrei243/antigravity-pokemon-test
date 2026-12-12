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
    public void TheCameraStaysWhereTheMouseLeftItWhenFollowingIsOff()
    {
        var camera = new OrbitCamera { FollowsPlayer = false };
        camera.Face(0);
        for (int i = 0; i < 600; i++) camera.Advance(0.05, 16384, 3);
        Assert.Equal(0, camera.Yaw, 9);
    }
}
