using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The Distortion World's walls and ceilings in the picture (style guide, "The Distortion World", "Where gravity turns"):
/// <see cref="GravityView"/> says where everything stands, and this has the scene, the people and the camera stand there.
/// </summary>
public sealed partial class WorldRenderer
{
    // The walls of the map drawn now, or null on a map with none; where its walls' chunks begin
    private GravityView? walls;
    private Map? wallsOf;
    private int wallsFrom = int.MaxValue;
    private float groundNow;

    /// <summary>How far the world is turned about the player in the last picture, in radians, for a tool.</summary>
    internal float WorldRoll => walls?.Roll ?? 0f;

    private static IEnumerable<(int X, int Y)> WallChunks(Map map)
    {
        foreach (var net in map.Gravity!.Nets)
            for (int y = net.Z / Map.ChunkTiles; y <= (net.Z + net.Rows - 1) / Map.ChunkTiles; y++) yield return (net.X / Map.ChunkTiles, y);
    }

    // Where the camera looks: at the player, who on a wall stands among the floors as they lie, up that wall
    private (float X, float Z) LookAlongTheWalls(Map map, Player? player, float px, float pz, float groundY)
    {
        groundNow = groundY;
        if (map.Gravity is not { } gravity)
        {
            if (walls != null) shaders.SetOverhead(null);
            (walls, wallsOf, wallsFrom) = (null, null, int.MaxValue);
            return (px, pz);
        }
        if (wallsOf != map || walls == null) (walls, wallsOf, wallsFrom) = (new GravityView(gravity, map.GroundLevel), map, gravity.FloorWidth);
        walls.Look(px, pz, groundY, (x, z) => Relief.At(map, x, z), player?.TurningOver);
        if (walls.Turned) easedGround = walls.Feet.Y;
        shaders.SetOverhead(walls.Turned ? walls.Feet.Y + 8f : null);
        return (walls.Feet.X, walls.Feet.Z);
    }

    // Has the next scene drawn where it stands, and says whether it is seen at all; what stands on its side beside the player
    // casts no shadow over the ground they have under them
    private bool StandsNow(MapScene scene, bool casting = false)
    {
        if (walls == null || scene.Chunk is not { } chunk) return true;
        int net = walls.NetInChunk(chunk.X / Map.ChunkTiles);
        SceneMeshes.Placed = net < 0 && !walls.Turned ? Matrix4x4.Identity : Matrix4x4.Transpose(walls.Of(net));
        return walls.Shows(net) && (!casting || walls.LiesFlat(net));
    }

    // The player behind a stone of the Distortion World, whose islands hang over one another: seen through it, in its colours
    private void DrawThePlayerThrough(Camera3D camera)
    {
        if (Slab is { Hole: not null }) return;
        foreach (var actor in actors)
        {
            if (actor.Who is not Player) continue;
            Rlgl.DrawRenderBatchActive();
            if (!Gl.DrawOnlyHidden(true)) return;
            Rlgl.DisableDepthMask();
            CharacterSprites.Through = new Color(150, 168, 236, 110);
            // (a little nearer the camera, so that the ground at their own feet hides nothing of them)
            var nearer = Vector3.Normalize(camera.Position - camera.Target) * 0.7f;
            CharacterSprites.DrawBillboard(context, actor.Rig, actor.Pose, actor.Yaw, InPlace(actor.Feet, true) + nearer, VerticalScale, CharacterPass.Color);
            CharacterSprites.Lean = 0f;
            CharacterSprites.Through = null;
            Rlgl.EnableDepthMask();
            Gl.DrawOnlyHidden(false);
        }
    }

    // Where someone's feet are in the picture; their card leans with what they stand on (CharacterSprites.Lean, put back after)
    private Vector3 InPlace(Vector3 feet, bool player = false)
    {
        if (walls == null) return feet;
        var (at, lean) = player ? walls.Player(new Vector2(0f, feet.Y - groundNow)) : walls.Place(feet);
        CharacterSprites.Lean = MathF.Abs(lean) < 0.002f ? 0f : lean;
        return at;
    }

    // A patch of shade on a floor that is turned
    private void LeaningBlob(Texture2D tex, Vector3 feet, float rx, float rz, bool player)
    {
        var (at, lean) = player ? walls!.Player(new Vector2(0f, 0.015f)) : walls!.Place(feet with { Y = feet.Y + 0.015f });
        var along = new Vector3(MathF.Cos(lean), MathF.Sin(lean), 0f) * rx;
        var south = new Vector3(0f, 0f, rz);
        Rlgl.CheckRenderBatchLimit(4);
        Rlgl.SetTexture(tex.Id);
        Rlgl.Begin(DrawMode.Quads);
        Rlgl.Color4ub(255, 255, 255, 255);
        void Corner(float u, float v, Vector3 p) { Rlgl.TexCoord2f(u, v); Rlgl.Vertex3f(p.X, p.Y, p.Z); }
        Corner(0, 1, at - along + south); Corner(1, 1, at + along + south); Corner(1, 0, at + along - south); Corner(0, 0, at - along - south);
        Rlgl.End();
    }
}
