using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A slab of the Distortion World carrying the player: where its middle is on the map, the drawn height of its top, the
/// drawn height the camera keeps to, and the tile it has left a hole in, or null.
/// </summary>
internal readonly record struct CarryingSlab(float X, float Z, float Top, float Camera, (int X, int Y)? Hole);

public sealed partial class WorldRenderer
{
    /// <summary>The slab under the player while one carries them (style guide, "The Distortion World", "Slabs that carry"), set each frame by the game; null on every other.</summary>
    internal CarryingSlab? Slab { get; set; }

    // The hole a slab has sunk out of, and the slab
    private void DrawSlab(Map map, Camera3D camera, LightRig rig)
    {
        if (Slab is not { } slab || walls is { Turned: true }) return;
        float pitchDeg = MapScene.PitchOf(map), vs = MapScene.VerticalScaleOf(map);
        void Flat(float x, float z, float y, float half, Rectangle src, Vector2 sheet) => LayFlat(camera, pitchDeg, x, z, y, half, src, sheet, slabTint);
        if (slab.Hole is { } hole)
        {
            Rlgl.DrawRenderBatchActive();
            if (Gl.DrawOverDepth(true))
            {
                Raylib.BeginShaderMode(shaders.Hole);
                Flat(hole.X + 0.5f, hole.Y + 0.5f, slab.Camera + 0.01f, 0.5f, new Rectangle(0, 0, 1, 1), Vector2.One);
                Raylib.EndShaderMode();
                Rlgl.DrawRenderBatchActive();
                Gl.DrawOverDepth(false);
            }
        }
        var sheet = SceneTextures.DistortionRaft;
        slabTint = Dimmed(Color.White, 0.45f + 0.55f * Brightness(rig));
        Rlgl.SetTexture(sheet.Id);
        Flat(slab.X, slab.Z, slab.Top, 0.5f, new Rectangle(0, 0, 32, 32), new Vector2(sheet.Width, sheet.Height));
        Rlgl.SetTexture(0);
        float high = DistortionArt.RaftFace / 32f;
        DrawUpright(sheet, new Rectangle(0, 32, 32, DistortionArt.RaftFace), slab.X, slab.Z + 0.5f, slab.Top - high * vs, 1f, high * vs, slabTint, camera, pitchDeg);
        Rlgl.DrawRenderBatchActive();
    }

    private Color slabTint = Color.White;

    // A square of a sheet lying flat at a height, straightened as the ground is
    private void LayFlat(Camera3D camera, float pitchDeg, float x, float z, float y, float half, Rectangle src, Vector2 sheet, Color tint)
    {
        float x0 = Straighten(camera, pitchDeg, x - half, y, z), x1 = Straighten(camera, pitchDeg, x + half, y, z);
        float u0 = src.X / sheet.X, v0 = src.Y / sheet.Y, u1 = (src.X + src.Width) / sheet.X, v1 = (src.Y + src.Height) / sheet.Y;
        Rlgl.Begin(DrawMode.Quads);
        Rlgl.Color4ub(tint.R, tint.G, tint.B, tint.A);
        Rlgl.TexCoord2f(u0, v1); Rlgl.Vertex3f(x0, y, z + half);
        Rlgl.TexCoord2f(u1, v1); Rlgl.Vertex3f(x1, y, z + half);
        Rlgl.TexCoord2f(u1, v0); Rlgl.Vertex3f(x1, y, z - half);
        Rlgl.TexCoord2f(u0, v0); Rlgl.Vertex3f(x0, y, z - half);
        Rlgl.End();
    }
}
