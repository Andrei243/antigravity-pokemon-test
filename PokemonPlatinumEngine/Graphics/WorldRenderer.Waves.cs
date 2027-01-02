using System;
using System.Collections.Generic;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The Distortion World's stone, answering whoever walks it (style guide, "The Distortion World", "The stone answers").</summary>
public sealed partial class WorldRenderer
{
    private readonly Dictionary<(int X, int Z), (byte X, byte Y, byte Long)[]> seams = new();
    private Map? seamsOf;

    // Each wave is a ring of light that runs out through the seams between the stones, and dies as it goes
    private void DrawTheWaves(Map map, Camera3D camera)
    {
        if (!map.IsVoid || NoVoidLife || walls is { Turned: true } || Life.Waves.Count == 0) return;
        if (seamsOf != map)
        {
            seams.Clear();
            seamsOf = map;
        }
        const float wide = 0.55f, texel = 1f / GroundBaker.ArtTile;
        float pitchDeg = MapScene.PitchOf(map);
        // (Giratina's own room answers in its red)
        float red = Distortion.SkyOf(map.Name).Red;
        var light = PixelCanvas.Mix(new Color(96, 246, 232, 255), new Color(255, 96, 128, 255), red);
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.SetBlendMode(BlendMode.Additive);
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        foreach (var wave in Life.Waves)
        {
            float r = (float)(Life.Now - wave.Born) * FieldLife.WavePace, left = 1f - r / wave.Reach;
            if (left <= 0f || r < 0f) continue;
            int x0 = (int)MathF.Floor(wave.X - r - wide), x1 = (int)MathF.Floor(wave.X + r + wide), z0 = (int)MathF.Floor(wave.Z - r - wide), z1 = (int)MathF.Floor(wave.Z + r + wide);
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    if (!map.InBounds(x, z) || x >= map.FloorWidth) continue;
                    // (only tiles the ring is on)
                    float nx = Math.Clamp(wave.X, x, x + 1f) - wave.X, nz = Math.Clamp(wave.Z, z, z + 1f) - wave.Z;
                    float fx = MathF.Max(MathF.Abs(x - wave.X), MathF.Abs(x + 1f - wave.X)), fz = MathF.Max(MathF.Abs(z - wave.Z), MathF.Abs(z + 1f - wave.Z));
                    if (nx * nx + nz * nz > (r + wide) * (r + wide) || fx * fx + fz * fz < (r - wide) * (r - wide)) continue;
                    var type = map.GetGroundTile(x, z);
                    bool rock = type == TileType.Rock;
                    if (!rock && type != TileType.DistortionGround) continue;
                    if (!seams.TryGetValue((x, z), out var runs)) seams[(x, z)] = runs = Distortion.SeamsOf(x, z, rock);
                    float y = Relief.At(map, x + 0.5f, z + 0.5f) + 0.012f;
                    foreach (var (sx, sy, along) in runs)
                    {
                        float ax = x + sx * texel, az = z + sy * texel, mx = ax + along * texel * 0.5f - wave.X, mz = az + texel * 0.5f - wave.Z;
                        float off = MathF.Abs(MathF.Sqrt(mx * mx + mz * mz) - r);
                        if (off >= wide) continue;
                        // (in four steps, as everything there is)
                        float lit = MathF.Ceiling((1f - off / wide) * MathF.Min(1f, left * 1.6f) * 4f) / 4f;
                        float bx = ax + along * texel, bz = az + texel;
                        Rlgl.CheckRenderBatchLimit(4);
                        Rlgl.Begin(DrawMode.Quads);
                        Rlgl.Color4ub((byte)(light.R * lit), (byte)(light.G * lit), (byte)(light.B * lit), 255);
                        Rlgl.Vertex3f(Straighten(camera, pitchDeg, ax, y, bz), y, bz);
                        Rlgl.Vertex3f(Straighten(camera, pitchDeg, bx, y, bz), y, bz);
                        Rlgl.Vertex3f(Straighten(camera, pitchDeg, bx, y, az), y, az);
                        Rlgl.Vertex3f(Straighten(camera, pitchDeg, ax, y, az), y, az);
                        Rlgl.End();
                    }
                }
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        Rlgl.EnableDepthMask();
    }
}
