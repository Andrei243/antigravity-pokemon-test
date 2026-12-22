using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

// Click to walk (plan 30 · FM11; style guide, "The pointer"): in a region that moves in eight ways or freely, a click on the
// field's ground walks the player there by the field's own steps. The tile is found from the game's own camera with no
// window (WorldRenderer.TileUnder, FieldPick), the way by Policy.Route (ClickWalk), and the steps are given as a script's
// steering gives them, or as the stick in a free region; any key or the stick, a menu, a scene or a door stops it.
public partial class GameEngine
{
    private ClickWalk? clickWalk;

    /// <summary>Whether a click on the field may walk the player now: a free or eight-way region's grid, nothing under way.</summary>
    internal bool ClickWalkAllowed =>
        gameStarted && flow.State == GameState.Overworld && !flow.StartMenu.IsActive && !ScriptRunning && !flow.PoketchView.InHand
        && flow.Open == null && MovementHere.Directions != MovementDirections.Four && Steering == null && Stick == null;

    /// <summary>
    /// A click on the field at a point of the picture (the safe area's layout units, which run into the bars round it
    /// on a canvas of another shape): the walk there begun, or the cancel sound where no way leads. The tile is found
    /// through the canvas the click was read on (<paramref name="canvas"/>, 16:9 where none is named), never the window's
    /// shape now, so a recording finds it again anywhere. True when a walk was begun.
    /// </summary>
    internal bool ClickOnTheField(Vector2 layout, AspectLayout? canvas = null)
    {
        if (!ClickWalkAllowed) return false;
        var shape = canvas ?? AspectLayout.Standard;
        var picture = PictureOfClick(layout, shape);
        var player = flow.Player;
        var tile = world.TileUnder(flow.Map, player, picture, shape);
        var (x, y) = player.Heading;
        var walk = tile is { } t ? ClickWalk.To(flow.Map, x, y, WalkerNow(), t.X, t.Y) : null;
        if (walk == null)
        {
            StopClickWalk(ClickWalkEnd.NoWay);
            AudioManager.PlaySound("cancel");
            return false;
        }
        clickWalk = walk;
        world.WalkMark = walk.Goal;
        return true;
    }

    /// <summary>A point of the safe area's layout as a share (0 to 1) of the whole canvas it stands in, bars included.</summary>
    internal static Vector2 PictureOfClick(Vector2 layout, AspectLayout canvas) =>
        new((layout.X + canvas.PadX) / canvas.CanvasWidth, (layout.Y + canvas.PadY) / canvas.CanvasHeight);

    private Walker WalkerNow()
    {
        var player = flow.Player;
        return new Walker(player.Mode, player.HeightOn(flow.Map), false, player.FastGear, player.Moves, false, player.Bike);
    }

    /// <summary>The walk under way, if any (for tests and the harness).</summary>
    internal ClickWalk? ClickWalkNow => clickWalk;

    /// <summary>Why the last walk ended (arrived, steered, lost the way, interrupted, no way), for tests and the harness.</summary>
    internal ClickWalkEnd? ClickWalkEnded { get; private set; }

    private void StopClickWalk(ClickWalkEnd why)
    {
        if (clickWalk != null) ClickWalkEnded = why;
        clickWalk = null;
        world.WalkMark = null;
    }

    /// <summary>Whether the player is steering of their own accord this frame: a direction held or the stick tilted.</summary>
    private static bool PlayerSteers() =>
        InputManager.IsActionDown(GameAction.Up) || InputManager.IsActionDown(GameAction.Down)
        || InputManager.IsActionDown(GameAction.Left) || InputManager.IsActionDown(GameAction.Right)
        || InputManager.GetStick().LengthSquared() > 0.04f;

    /// <summary>
    /// A frame of the walk (from the field's movement, where no tool steers): the next step given, or the walk stopped.
    /// True when it moved the player this frame.
    /// </summary>
    private bool FollowTheClick(float dt)
    {
        if (clickWalk is not { } walk) return false;
        if (PlayerSteers() || MovementHere.Directions == MovementDirections.Four)
        {
            StopClickWalk(ClickWalkEnd.Steered);
            return false;
        }
        var player = flow.Player;
        var (x, y) = player.MovesFreely(flow.Map) ? (player.GridX, player.GridY) : player.Heading;
        if (walk.Next(flow.Map, x, y, WalkerNow(), dt) is not { } way)
        {
            StopClickWalk(walk.Arrived ? ClickWalkEnd.Arrived : ClickWalkEnd.LostTheWay);
            return false;
        }
        bool run = InputManager.IsActionDown(GameAction.Run);
        if (player.MovesFreely(flow.Map))
        {
            // From the body's centre at the centre of the next tile, as the bot steers (Autoplayer.Walk)
            var (dx, dy) = FieldMovement.Delta(way);
            var aim = new Vector2(FreeMovement.CentreOf(player.GridX + dx) - player.SubX, FreeMovement.CentreOf(player.GridY + dy) - player.SubY);
            player.SteerFreely(dt, flow.Map, aim == Vector2.Zero ? new Vector2(dx, dy) : Vector2.Normalize(aim), run, MeetInTheField, HandleWarp, OnStep);
        }
        else player.Advance(dt, flow.Map, way, run, MeetInTheField, HandleWarp, OnStep);
        return true;
    }

    /// <summary>
    /// Stops a walk that what happened has made pointless: a menu, another screen (a line said, a battle), another map. A
    /// script that runs in the field and says nothing (a place's arrival on a border crossed) only holds the walk.
    /// </summary>
    private void KeepTheClickWalk()
    {
        if (clickWalk == null) return;
        if (flow.State != GameState.Overworld || flow.StartMenu.IsActive || flow.PoketchView.InHand
            || !string.Equals(clickWalk.MapName, flow.Map.Name, System.StringComparison.OrdinalIgnoreCase))
            StopClickWalk(ClickWalkEnd.Interrupted);
    }

    internal sealed partial class Driver
    {
        /// <summary>A click on the field at a point of the picture (layout units), as the pointer's click there (plan 30 · FM11).</summary>
        public bool ClickOnTheField(Vector2 layout, AspectLayout? canvas = null) => game.ClickOnTheField(layout, canvas);
        public ClickWalk? ClickWalk => game.ClickWalkNow;
        public ClickWalkEnd? ClickWalkEnded => game.ClickWalkEnded;
        /// <summary>A room's frame worked out from its map and as its scene has it (the harness holds the two together).</summary>
        public (Graphics.RoomFrame Of, Graphics.RoomFrame? Scene) RoomFrames => (Graphics.RoomFrame.Of(game.flow.Map), game.world.SceneRoomFrame(game.flow.Map));
        /// <summary>The tile under a point of the picture (0 to 1), by the game's own camera.</summary>
        public (int X, int Y)? TileUnder(Vector2 picture, AspectLayout? canvas = null) => game.world.TileUnder(game.flow.Map, game.flow.Player, picture, canvas);
        public (Vector2 At, float HalfTile)? WalkMarkOnPicture => game.world.WalkMarkOnPicture;
        /// <summary>Where a tile's middle stands on the picture (0 to 1 of the canvas named, 16:9 where none is), by the same camera a click is found with.</summary>
        public Vector2? PictureOf(int x, int y, AspectLayout? canvas = null)
        {
            var map = game.flow.Map;
            float cx = x + 0.5f, cz = y + 0.5f;
            return FieldPick.OnPicture(game.world.PickCameraFor(map, game.flow.Player, canvas), new Vector3(cx, Graphics.Relief.At(map, cx, cz), cz));
        }

        /// <summary>A share of the canvas (0 to 1) as a point of the safe area's layout, as the pointer reads one there.</summary>
        public static Vector2 LayoutOf(Vector2 picture, AspectLayout canvas) =>
            new(picture.X * canvas.CanvasWidth - canvas.PadX, picture.Y * canvas.CanvasHeight - canvas.PadY);
    }
}

public partial class GameEngine
{
    /// <summary>
    /// The ring on the tile a walk is going to (plan 30 · FM11; style guide, "The pointer"): white, 3 thick, rimmed in Ink,
    /// half a tile wide there, pulsing a tenth larger and smaller once a second, with a dot in its middle.
    /// </summary>
    private void DrawWalkMark()
    {
        if (clickWalk == null || flow.Open != null || world.WalkMarkOnPicture is not { } mark) return;
        // (a share of the whole canvas, which the 2D pass's safe area is set inside: bars included on another shape)
        var canvas = Graphics.Canvas2D.Layout;
        var at = new Vector2(mark.At.X * canvas.CanvasWidth - canvas.PadX, mark.At.Y * canvas.CanvasHeight - canvas.PadY);
        float r = mark.HalfTile * canvas.CanvasWidth * (1f + 0.1f * System.MathF.Sin((float)Graphics.FrameClock.Now * System.MathF.PI * 2f));
        if (r < 4f) return;
        UI.Kit.UiShapes.Ring(at, r, 7f, UI.ModernUi.Ink);
        UI.Kit.UiShapes.Ring(at, r, 3f, Raylib_cs.Color.White);
        UI.Kit.UiShapes.Circle(at, 4f, UI.ModernUi.Ink);
        UI.Kit.UiShapes.Circle(at, 2.5f, Raylib_cs.Color.White);
    }
}

/// <summary>How a walk to a tile clicked ended (plan 30 · FM11).</summary>
public enum ClickWalkEnd { Arrived, Steered, LostTheWay, Interrupted, NoWay }
