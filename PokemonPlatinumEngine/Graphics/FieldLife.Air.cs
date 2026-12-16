using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Life in a village's air (plan 23 · Z17, life; style guide, "Life", "Life in a village's air"): where an area's overlay
/// says <c>airLife</c>, butterflies flutter over its grass by day and fireflies drift over it after dark, in fair weather,
/// round the player. Each is a pure function of the field's clock (<see cref="Now"/>), the hour and the square of land it
/// lives in, hashed by its place (never <c>Dice</c>, nothing in the rules, the save or the hash), so it costs no state and
/// draws a few quads of the life atlas: a leaf's cell for a butterfly's wings, a star's for a firefly, which glows
/// undimmed. GPU-free.
/// </summary>
internal sealed partial class FieldLife
{
    /// <summary>The squares of land the air is shared out in, in tiles; how far round the player they are looked at; how many may fly at once.</summary>
    public const int AirSquare = 4, AirReach = 3, MostInTheAir = 24;

    /// <summary>Butterflies fly from <see cref="ButterfliesFrom"/> to <see cref="ButterfliesUntil"/>; fireflies from <see cref="FirefliesFrom"/> to <see cref="FirefliesUntil"/> (across midnight).</summary>
    public const float ButterfliesFrom = 7f, ButterfliesUntil = 18f, FirefliesFrom = 20f, FirefliesUntil = 4f;

    private static readonly Color[] ButterflyTints = { Rgb(250, 246, 236), Rgb(250, 214, 92), Rgb(240, 150, 70), Rgb(170, 196, 250) };
    private static readonly Color FireflyTint = new(226, 250, 140, 230);

    /// <summary>Whether the hour is a butterfly's, a firefly's, or neither.</summary>
    public static bool ButterflyHour(float hour) => hour >= ButterfliesFrom && hour < ButterfliesUntil;
    public static bool FireflyHour(float hour) => hour >= FirefliesFrom || hour < FirefliesUntil;

    /// <summary>
    /// The air's life round (<paramref name="px"/>, <paramref name="pz"/>) at <paramref name="hour"/>, standing up, at the
    /// heights <paramref name="groundAt"/> gives; nothing outside an area whose air has life, in weather that isn't fair,
    /// between the two kinds' hours, or on a map indoors or in a cave.
    /// </summary>
    public void AirQuads(Map map, float px, float pz, float hour, FieldWeather weather, Func<float, float, float> groundAt, List<LifeQuad> upright)
    {
        if (map.IsIndoors || map.IsCave || weather != FieldWeather.Clear) return;
        bool butterflies = ButterflyHour(hour), fireflies = FireflyHour(hour);
        if (!butterflies && !fireflies) return;
        int sx0 = (int)MathF.Floor(px / AirSquare), sz0 = (int)MathF.Floor(pz / AirSquare), made = 0;
        for (int sz = sz0 - AirReach; sz <= sz0 + AirReach && made < MostInTheAir; sz++)
            for (int sx = sx0 - AirReach; sx <= sx0 + AirReach && made < MostInTheAir; sx++)
            {
                ulong h = SquareHash(sx, sz);
                // Butterflies in about one square in three, fireflies in about one in two (each square up to three)
                int count = butterflies ? (h % 3 == 0 ? 1 : 0) : (int)(h % 4) - 1;
                for (int i = 0; i < count && made < MostInTheAir; i++)
                {
                    ulong k = SquareHash(sx * 31 + i, sz * 17 - i);
                    // The spot it keeps to must be grass of an area whose air has life
                    int tx = sx * AirSquare + (int)(k % AirSquare), tz = sz * AirSquare + (int)(k / 7 % AirSquare);
                    if (!map.InBounds(tx, tz) || map.AreaAt(tx, tz) is not { AirLife: true }) continue;
                    if (map.GetGroundTile(tx, tz) is not (TileType.Grass or TileType.FlowerGrass or TileType.TallGrass)) continue;
                    float phase = (k >> 16) % 1000 / 1000f * MathF.Tau;
                    upright.Add(butterflies ? Butterfly(tx, tz, k, phase, groundAt) : Firefly(tx, tz, phase, groundAt));
                    made++;
                }
            }
    }

    private LifeQuad Butterfly(int tx, int tz, ulong k, float phase, Func<float, float, float> groundAt)
    {
        float t = (float)(Now % 600.0);
        // A wandering loop round its spot, a tile and a half across, bobbing as it flies
        float x = tx + 0.5f + 1.2f * MathF.Sin(t * 0.45f + phase) + 0.4f * MathF.Sin(t * 1.3f + phase * 2f);
        float z = tz + 0.5f + 0.9f * MathF.Cos(t * 0.37f + phase);
        float y = groundAt(x, z) + 0.55f + 0.18f * MathF.Sin(t * 2.1f + phase);
        // Its wings beat: the leaf's cell squeezed to a sliver and opened, in whole steps of a texel
        int beat = (int)((t * 9f + phase * 3f) % 4f);
        float width = beat switch { 0 => 0.4f, 1 => 0.28f, 2 => 0.1f, _ => 0.28f };
        var tint = ButterflyTints[(int)(k % (ulong)ButterflyTints.Length)];
        return new LifeQuad(new Vector3(x, y, z), width, 0.3f, Leaf + (int)(k >> 8) % 2, tint);
    }

    private LifeQuad Firefly(int tx, int tz, float phase, Func<float, float, float> groundAt)
    {
        float t = (float)(Now % 600.0);
        float x = tx + 0.5f + 0.9f * MathF.Sin(t * 0.21f + phase);
        float z = tz + 0.5f + 0.9f * MathF.Cos(t * 0.17f + phase * 1.7f);
        float y = groundAt(x, z) + 0.45f + 0.35f * MathF.Sin(t * 0.5f + phase);
        // It lights and goes dark in its own time: a slow pulse, dark a third of it
        float pulse = MathF.Sin(t * 1.4f + phase * 2f);
        byte alpha = (byte)Math.Clamp(60 + 200 * pulse, 0, 230);
        return new LifeQuad(new Vector3(x, y, z), 0.2f, 0.2f, Star, FireflyTint with { A = alpha }, Glows: true);
    }

    private static ulong SquareHash(int x, int z)
    {
        ulong h = (ulong)(uint)x * 0x9E3779B97F4A7C15UL ^ (ulong)(uint)z * 0xC2B2AE3D27D4EB4FUL ^ 0x5A17E5UL;
        h ^= h >> 31;
        h *= 0xBF58476D1CE4E5B9UL;
        h ^= h >> 29;
        return h;
    }
}
