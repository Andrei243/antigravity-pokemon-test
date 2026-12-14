using System;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A room's frame for the camera: its middle, its depth and its width in tiles (see <c>MapScene.RoomCenter</c>).</summary>
internal readonly record struct RoomFrame(Vector3 Center, int Depth, int Width)
{
    /// <summary>
    /// A room's frame worked out from its map alone, as <c>MapScene.AddInterior</c> lays it out (the camera's pick in a
    /// game with no scenes, plan 30 · FM11); a room whose scene is made has its own, which comes first.
    /// </summary>
    public static RoomFrame Of(Map map)
    {
        const int T = GroundBaker.ArtTile;
        int w = map.Width, h = map.Height;
        var (lx, by) = map.RoomCorner();
        int back = by * T, front = (h - 1) * T;
        var center = new Vector3((lx + w - 1) / 2f, 0.6f * MapScene.VerticalScaleOf(map), (back + front) / (2f * T) + 0.2f);
        return new RoomFrame(center, map.Height - by + 2, map.Width - 1 - lx);
    }
}

// Click to walk (plan 30 · FM11): the field's camera as the game's state has it, with no easing and no window, so a click
// finds the same tile whether the game is drawn or not
public sealed partial class WorldRenderer
{
    /// <summary>
    /// The camera the field is looked at through for this state of the game: the player's place, the ground under them
    /// as it stands (not eased), the rig's look and lens, a room's frame. In the shape of the canvas the click was read on
    /// (<paramref name="canvas"/>, 16 to 9 where none is named), never the shape the window has now: a recording made in a
    /// window of another shape finds the same tile played back headless.
    /// </summary>
    internal PickCamera PickCameraFor(Map map, Player player, AspectLayout? canvas = null)
    {
        var layout = canvas ?? AspectLayout.Standard;
        float px = player.PixelX / Player.TileSize + 0.5f, pz = player.PixelY / Player.TileSize + 0.5f;
        float groundY = Relief.Under(map, px, pz, player.HeightOn(map));
        RoomFrame? room = null;
        if (map.IsIndoors)
            room = scenes.TryGetValue(map.Name, out var scene) ? new RoomFrame(scene.RoomCenter, scene.RoomDepth, scene.RoomWidth) : RoomFrame.Of(map);
        var look = Camera.Look(new Vector2(px, pz));
        float aspect = layout.Aspect;
        var camera = BuildCamera(map, room, look.X, look.Y, groundY, aspect, layout);
        return new PickCamera(camera.Position, camera.Target, camera.FovY, aspect);
    }

    /// <summary>A room's frame as its made scene has it; null where none is made (the pick then works it out, <see cref="RoomFrame.Of"/>).</summary>
    internal RoomFrame? SceneRoomFrame(Map map) =>
        scenes.TryGetValue(map.Name, out var scene) ? new RoomFrame(scene.RoomCenter, scene.RoomDepth, scene.RoomWidth) : null;

    /// <summary>The tile under a point of the field's picture (0 to 1 from the top left), or null where no ground is.</summary>
    /// <param name="picture">0 to 1 of the canvas named, from its top left (the safe area's bars included).</param>
    internal (int X, int Y)? TileUnder(Map map, Player player, Vector2 picture, AspectLayout? canvas = null)
    {
        var camera = PickCameraFor(map, player, canvas);
        float start = Relief.Under(map, player.PixelX / Player.TileSize + 0.5f, player.PixelY / Player.TileSize + 0.5f, player.HeightOn(map));
        if (FieldPick.Ground(camera, picture, start, (x, z) => Relief.At(map, x, z)) is not { } ground) return null;
        var (tx, ty) = FieldPick.TileOf(ground);
        return tx >= 0 && ty >= 0 && tx < map.Width && ty < map.Height ? (tx, ty) : null;
    }

    /// <summary>Where click to walk is going (plan 30 · FM11), drawn as a ring on the ground; null for nowhere.</summary>
    public (int X, int Y)? WalkMark { get; set; }

    /// <summary>Where the walk's mark stands on the picture (0 to 1) and how wide half a tile is there, as the last frame drew it.</summary>
    public (Vector2 At, float HalfTile)? WalkMarkOnPicture { get; private set; }

    private void PlaceWalkMark(Map map, Raylib_cs.Camera3D camera)
    {
        WalkMarkOnPicture = null;
        if (WalkMark is not { } mark) return;
        float x = mark.X + 0.5f, z = mark.Y + 0.5f;
        var feet = new Vector3(x, Relief.At(map, x, z), z);
        var at = Raylib_cs.Raylib.GetWorldToScreenEx(feet, camera, width, height);
        var east = Raylib_cs.Raylib.GetWorldToScreenEx(feet + new Vector3(0.5f, 0f, 0f), camera, width, height);
        WalkMarkOnPicture = (new Vector2(at.X / width, at.Y / height), (east.X - at.X) / width);
    }
}
