using System;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Plan 32's decision 17, as the user answered it on 2026-12-14: in an open map the stick steers by the camera, up
/// walking the way the camera looks and right to its right. The turn is made where the game's own window reads the
/// stick, before the frame is recorded (<c>Program.Main</c>, with <see cref="GameEngine.OpenStickYaw"/>), so the frame
/// the engine is handed, and every recording and report made of it, hold the stick in the world's ways (x east, y south)
/// and nothing of the rules, the hash or a replay ever reads the camera. A tool's or a test's engine (the playthrough
/// bot, the fuzzer, the scenarios) hands its frames in the world's ways as ever. GPU-free.
/// </summary>
public static class CameraSteering
{
    /// <summary>
    /// The frame with its stick turned by a camera looking along <paramref name="yaw"/> (the open camera's, in radians;
    /// null for none, which leaves the frame as it is): its tilt, or its direction keys as a full tilt
    /// (<see cref="InputManager.StickOf"/>), written as the tilt the rules read. The direction bits are left as they
    /// were, so whatever reads the keys (a menu's cursor) reads what was pressed.
    /// </summary>
    public static ActionFrame Turn(ActionFrame actions, double? yaw)
    {
        if (yaw is not { } y) return actions;
        var stick = InputManager.StickOf(actions);
        if (stick.X == 0f && stick.Y == 0f) return actions;
        var (x, z) = OrbitCamera.SteerAt(y, stick.X, stick.Y);
        sbyte tx = Tilt(x), tz = Tilt(z);
        // A tilt turned to nothing would be read as the keys' bits: keep the larger way a step
        if (tx == 0 && tz == 0)
        {
            if (Math.Abs(x) >= Math.Abs(z)) tx = (sbyte)Math.Sign(x);
            else tz = (sbyte)Math.Sign(z);
        }
        return actions with { MoveX = tx, MoveY = tz };
    }

    /// <summary>A frame of play with its actions turned as <see cref="Turn(ActionFrame, double?)"/> turns them.</summary>
    public static InputFrame Turn(InputFrame frame, double? yaw) =>
        yaw is null ? frame : frame with { Actions = Turn(frame.Actions, yaw) };

    private static sbyte Tilt(double share) =>
        (sbyte)Math.Clamp((int)Math.Round(share * StickReader.FullTilt, MidpointRounding.AwayFromZero), -StickReader.FullTilt, StickReader.FullTilt);
}
