using System;
using System.Numerics;
using PokemonPlatinumEngine.Graphics;

namespace PokemonPlatinumEngine.Core;

// The mouse in the open regions (the user's word, 2026-12-27; rulings, "The mouse in the open regions"): while the player
// is out in one, on foot, riding, talking or watching a scene, there is no arrow on the picture and the camera turns with
// every move of the mouse, no button held. The game's own window alone does it (SteersByTheCamera), before the frame is
// recorded, as the stick is turned by the camera there: the buttons go into the frame as the presses they stand for and the
// mouse itself is left out of it, so the rules, a recording and a replay know nothing of the mouse or of the camera.
public partial class GameEngine
{
    /// <summary>How far one count of the mouse turns the camera at the options' middle speed, in radians.</summary>
    public const double MouseTurn = 0.0016;

    /// <summary>How fast the pad's right stick, pushed whole, turns the camera round and tips it, in radians a second.</summary>
    public const double StickTurn = 2.6, StickTip = 1.5;

    /// <summary>
    /// Whether the mouse is the camera's now: outdoors or in a room of an open region, with nothing on the screen that is
    /// pointed at. Null while the picture closes and opens, which leaves it as it was (a door is no reason for an arrow).
    /// </summary>
    internal bool? MouseIsTheCameras
    {
        get
        {
            if (!SteersByTheCamera || !WindowFocused || !gameStarted) return false;
            if (flow.State == GameState.Transition) return null;
            if (closePrompt.IsOpen || DevConsole.IsOpen || flow.PoketchView.InHand) return false;
            if (flow.Open == null && (flow.Map == null || !RoomInTheRound.Is(flow.Map))) return false;
            return flow.State switch
            {
                GameState.Overworld => !flow.StartMenu.IsActive,
                GameState.Dialogue => !flow.Choice.IsOpen,
                _ => false
            };
        }
    }

    /// <summary>
    /// A frame the window has read, made ready to be kept and played (<c>Program.Main</c>): the mouse taken or given back,
    /// the camera turned by it and by the pad's right stick, its buttons made the presses they stand for, and the stick
    /// turned by the camera (<see cref="CameraSteering"/>).
    /// </summary>
    public InputFrame ByTheWindow(InputFrame frame)
    {
        if (MouseIsTheCameras is { } wanted && wanted != InputManager.MouseCaptured)
        {
            InputManager.CaptureMouse(wanted);
            pointer.Hide();
        }
        bool turns = flow.Open != null && openCamera.Looking == null && flow.State is GameState.Overworld or GameState.Dialogue && !flow.StartMenu.IsActive;
        if (InputManager.MouseCaptured)
        {
            var mouse = InputManager.ReadCapturedMouse();
            if (turns)
            {
                double speed = MouseTurn * Math.Clamp(Settings.MouseCamera, 1, 10) / 5.0;
                openCamera.Look(mouse.Moved.X * speed, mouse.Moved.Y * speed);
                openCamera.Zoom(mouse.Wheel);
            }
            frame = CameraSteering.Buttons(frame, mouse, flow.State == GameState.Overworld && !ScriptRunning ? GameAction.Menu : GameAction.Cancel);
        }
        TurnTheLandCameraByHand(frame);
        if (turns && SteersByTheCamera && InputManager.ReadRightStick() is var stick && stick != Vector2.Zero)
            openCamera.Look(stick.X * StickTurn * frame.Dt, stick.Y * StickTip * frame.Dt);
        frame = CameraSteering.Turn(frame, OpenStickYaw);
        return frame with { Actions = EaseTheStick(frame.Actions, frame.Dt) };
    }

    private readonly StickEase stickEase = new();

    /// <summary>
    /// The stick eased as a body's weight would have it (<see cref="StickEase"/>; rulings, "A body's weight in the open
    /// regions"): while the player is out on their feet, a mount or a bike in an open map and the field is theirs; a Leader's
    /// trial, a climb, a swim, a glide and a fall have paces and ways of their own, and are left as they are.
    /// </summary>
    internal ActionFrame EaseTheStick(ActionFrame frame, float dt)
    {
        if (flow.Open is not { } open || flow.State != GameState.Overworld || ScriptRunning || flow.StartMenu.IsActive || flow.Fishing != null || CarriedByTheTrial
            || open.Player.Body is not { Stance: OpenWorld.OpenStance.Standing } body)
        {
            stickEase.Reset();
            return frame;
        }
        bool dashes = (open.Player.RideGrants & OpenWorld.MovementGrants.Dash) != 0;
        var (pace, runPace) = body.Mounted ? (OpenWorld.OpenBody.TrotSpeed, dashes ? OpenWorld.OpenBody.SprintSpeed : OpenWorld.OpenBody.TrotSpeed)
            : body.Cycling ? (OpenWorld.OpenBody.BikeSpeed, OpenWorld.OpenBody.BikeBoostSpeed)
            : (OpenWorld.OpenBody.WalkSpeed, OpenWorld.OpenBody.RunSpeed);
        return stickEase.Next(frame, dt, new StickBody(body.Mounted || body.Cycling, pace, runPace, OpenWorld.OpenYaw.Radians(body.Yaw)));
    }

    internal sealed partial class Driver
    {
        /// <summary>A stick eased as the game's own window eases it (<see cref="GameEngine.EaseTheStick"/>): a tool that shows how a body moves as a player sees it.</summary>
        public ActionFrame EaseTheStick(ActionFrame frame, float dt) => game.EaseTheStick(frame, dt);
    }
}
