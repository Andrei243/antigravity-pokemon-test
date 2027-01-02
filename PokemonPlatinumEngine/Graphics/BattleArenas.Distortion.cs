using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The Distortion World's own stage (style guide, "Arenas (G8)", "The Distortion World's stage"): two islands of basalt hung
/// in the void, others far and near about them at every angle, and nothing beneath.
/// </summary>
internal static partial class BattleArenas
{
    private static readonly Color Basalt = Rgb(70, 74, 92), BasaltHead = Rgb(112, 117, 136), BasaltPale = Rgb(148, 154, 172);

    private static void DistortionWorld(MeshBatches batches)
    {
        var top = SoftTextures.LandTop("void", Rgb(172, 178, 194), Rgb(132, 137, 156), Rgb(92, 95, 116), SoftTextures.Grain.Cracks);
        Platforms(batches, top, Rgb(104, 108, 128), baseY: -0.55f);
        var near = batches.For(SceneTextures.White);
        var far = Backdrop(batches);
        // The ground each of the two stands on
        Causeway(near, Enemy, EnemyRadius * 2.15f, 9f, 11, hole: EnemyRadius * 0.9f);
        Causeway(near, Player, PlayerRadius * 1.75f, 9f, 12, hole: PlayerRadius * 0.9f);
        foreach (var (by, off, size, violet) in new[]
        {
            (Enemy, new Vector2(-1.5f, -0.75f) * EnemyRadius, 0.8f, false), (Enemy, new Vector2(1.55f, -0.5f) * EnemyRadius, 1f, true), (Player, new Vector2(-1.3f, -0.55f) * PlayerRadius, 0.62f, false)
        })
            Crystals(batches, by + new Vector3(off.X, -0.55f, off.Y), size, violet ? Rgb(190, 120, 255) : Rgb(92, 226, 216), (int)(off.X * 3f) + 9);

        // Stones that lead from one to the other, and splinters hanging about them
        for (int i = 1; i <= 4; i++)
        {
            var at = Vector3.Lerp(Player, Enemy, 0.3f + 0.11f * i) + new Vector3(1.4f * MathF.Sin(i * 2.1f), -0.5f - 0.25f * MathF.Sin(i * 1.7f), 0f);
            Causeway(near, at, 0.85f, 2.2f, 20 + i);
        }
        for (int i = 0; i < 26; i++)
        {
            var at = new Vector3(-20f + 36f * Rand(i, 1, 171), -2.4f + 7.5f * Rand(i, 2, 171), -16f + 24f * Rand(i, 3, 171));
            if (!Clear(at.X, at.Z, 2.4f) || MathF.Abs(at.X - Mid(at.Z)) < 2.6f) continue;
            Splinter(near, at, 0.16f + 0.3f * Rand(i, 4, 171), i);
        }

        // Islands behind the field and to its sides: as they should hang, on their heads, on their sides
        (float X, float Y, float Z, float R, int Way)[] isles =
        {
            (-19f, -1.5f, -20f, 5.2f, 0), (15f, 1.2f, -24f, 4.4f, 0), (1f, 4.6f, -36f, 5.4f, 2), (-34f, 6f, -40f, 7f, 0), (30f, 8.5f, -44f, 6.4f, 2),
            (-8f, 11f, -58f, 7.4f, 0), (16f, -4f, -52f, 8f, 1), (-27f, -7f, -10f, 5f, 3), (23f, -5f, -8f, 4.6f, 0), (-52f, -2f, -62f, 10f, 2), (48f, 1f, -66f, 9f, 0), (-16f, 14f, -76f, 9f, 2)
        };
        for (int i = 0; i < isles.Length; i++)
        {
            var (x, y, z, r, way) = isles[i];
            var island = new MeshBuilder();
            Causeway(island, Vector3.Zero, r, r * 1.5f, 40 + i, spacing: 0.86f + r * 0.05f);
            if (way == 0 && i % 2 == 0) Ruin(island, r, i);
            var turn = Matrix4x4.CreateRotationZ(way * MathF.PI / 2f + 0.1f * (Rand(i, 5, 172) - 0.5f)) * Matrix4x4.CreateTranslation(x, y, z);
            far.Append(island, turn);
        }
    }

    /// <summary>
    /// An island of basalt: columns packed side by side, their heads uneven and lower toward the edge, their feet hanging into
    /// the void, the longest under the middle.
    /// </summary>
    /// <param name="hole">How far from the middle the heads are kept under the platform that lies there.</param>
    private static void Causeway(MeshBuilder b, Vector3 middle, float radius, float hang, int seed, float spacing = 0.74f, float hole = 0f)
    {
        float row = spacing * 0.866f;
        int reach = (int)(radius / row) + 1;
        for (int j = -reach; j <= reach; j++)
            for (int i = -reach; i <= reach; i++)
            {
                float x = (i + ((j & 1) == 0 ? 0f : 0.5f)) * spacing, z = j * row, away = MathF.Sqrt(x * x + z * z);
                float edge = radius * (0.8f + 0.32f * SoftCanvas.Noise(x / 2.4f + 20f, z / 2.4f + 20f, 173 + seed));
                if (away > edge) continue;
                float u = away / radius, rough = Rand(i, j, 174 + seed);
                float head = away < hole ? -0.06f : -0.1f - 0.9f * u * u * (0.4f + 0.6f * rough) + (u > 0.55f && rough > 0.84f ? 0.55f * (rough - 0.6f) : 0f);
                float length = hang * MathF.Pow(MathF.Max(0.05f, 1f - u * 0.85f), 0.8f) * (0.45f + 0.75f * Rand(i, j, 175 + seed));
                // (only what can be seen: a column within the island shows its head alone)
                float shown = u < 0.45f && hang > 3f ? MathF.Min(length, 0.8f) : length;
                float shade = 0.86f + 0.24f * Rand(i, j, 176 + seed);
                b.Cylinder(middle + new Vector3(x, head - shown, z), spacing * (shown < length ? 0.53f : 0.44f), spacing * 0.545f, shown, 6, MeshBuilder.Scale(Basalt, shade), cap: true,
                    capColor: MeshBuilder.Scale(rough > 0.8f ? BasaltPale : BasaltHead, shade));
            }
    }

    private static void Splinter(MeshBuilder b, Vector3 at, float size, int seed)
    {
        float lean = Rand(seed, 6, 177) * 0.9f - 0.45f;
        var shard = new MeshBuilder();
        shard.Cylinder(Vector3.Zero, size * 0.42f, size * 0.5f, size * (1.2f + Rand(seed, 7, 177)), 6, Basalt, cap: true, capColor: BasaltPale);
        shard.Cylinder(new Vector3(0f, -size * 0.9f, 0f), 0.01f, size * 0.42f, size * 0.9f, 6, MeshBuilder.Scale(Basalt, 0.8f), cap: false);
        b.Append(shard, Matrix4x4.CreateRotationZ(lean) * Matrix4x4.CreateRotationX(lean * 0.6f) * Matrix4x4.CreateTranslation(at));
    }

    // What was built on a far island once: pillars in a ring, a few broken short
    private static void Ruin(MeshBuilder b, float r, int seed)
    {
        for (int i = 0; i < 6; i++)
        {
            float a = i * MathF.Tau / 6f + seed, high = r * (Rand(seed, i, 178) < 0.35f ? 0.25f : 0.8f);
            var foot = new Vector3(MathF.Cos(a) * r * 0.52f, -0.35f, MathF.Sin(a) * r * 0.52f);
            b.Cylinder(foot, r * 0.085f, r * 0.07f, high, 8, BasaltHead, cap: true, capColor: BasaltPale);
            if (high > r * 0.5f) b.Cylinder(foot + new Vector3(0f, high, 0f), r * 0.11f, r * 0.11f, r * 0.06f, 8, BasaltPale, cap: true, capColor: BasaltPale);
        }
    }

    // Round the wide arena of a battle in real time: the same islands at every side, hung lower and higher
    private static void LiveVoid(MeshBatches batches, int side, float edge)
    {
        var far = Backdrop(batches);
        for (int i = 0; i < 5; i++)
        {
            int seed = side * 31 + i;
            float a = -MathF.PI / 4f + (i + 0.5f) * MathF.PI / 10f, away = edge + 5f + 14f * Rand(seed, 1, 179) + (i % 2) * 10f, r = 3f + 3.2f * Rand(seed, 2, 179);
            var island = new MeshBuilder();
            Causeway(island, Vector3.Zero, r, r * 1.4f, 60 + seed, spacing: 0.9f + r * 0.05f);
            if (i % 2 == 0) Ruin(island, r, seed);
            far.Append(island, Matrix4x4.CreateRotationZ(Rand(seed, 3, 179) < 0.3f ? MathF.PI : 0f) * Matrix4x4.CreateTranslation(MathF.Sin(a) * away, -4f + 11f * Rand(seed, 4, 179), -MathF.Cos(a) * away));
        }
    }
}
