using System;
using System.Numerics;
using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

// What the land does about what is no move of the moment (plan 50 · IP11): a giant's weight coming onto it and going again, and a
// blow sent turns ago that lands.
internal sealed partial class LandTouch
{
    /// <summary>A giant grows at a place: the ground cracks under it and a tremor runs out over the land, as it bursts.</summary>
    public void Grows(Vector3 local, float tall, float bursts, int seed)
    {
        float big = MathF.Min(3.2f, tall * 0.2f);
        for (int i = 0; i < 3; i++)
        {
            Thud(local, bursts + 0.05f + 0.1f * i, big * (0.8f + 0.25f * i), seed + i * 5, 16, 0.7f);
            if (rings.Count > 8) rings.RemoveAt(0);
            rings.Add(new Ring(OnLand(local), GroundAt(OnLand(local)), bursts + i * 0.16f, tall * 1.5f, seed + 20 + i));
        }
        for (int i = 0; i < 7; i++)
        {
            float a = i * 2.399f + seed;
            Lay(LandMarkKind.Crack, local + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * tall * 0.13f * (i % 3), 0.16f * tall * (0.7f + 0.5f * Rand(seed, i, 81)), a, bursts + 0.02f * i);
        }
        if (GroundAt(OnLand(local)) != LandGround.Water) Clods(local, tall * 0.22f, 11, bursts, seed + 60, 0.2f);
        Shaken(local, bursts, 9f, seed);
    }

    /// <summary>A giant falls in to its own size: the dust it stood in.</summary>
    public void Shrinks(Vector3 local, float tall, float falls, int seed)
    {
        for (int i = 0; i < 4; i++) Thud(local, falls + 0.12f * i, MathF.Min(2.8f, tall * 0.17f) * (1f - 0.15f * i), seed + i * 3, 14, 0.8f);
        Shaken(local, falls, 5f, seed);
    }

    /// <summary>A blow sent ahead lands (Future Sight, Doom Desire): a star's tears the ground open and burns it, a thought's only presses it.</summary>
    public void Lands(Vector3 local, float tall, float blow, bool star, int seed)
    {
        float big = 0.7f + 0.35f * tall;
        Thud(local, blow, big, seed, 16, 1f);
        Shaken(local, blow, 4f, seed);
        if (!star)
        {
            Lay(LandMarkKind.Trodden, local, big * 1.1f, 0.4f, blow);
            return;
        }
        for (int i = 0; i < 4; i++) Lay(LandMarkKind.Crack, local, big * (1.1f - 0.12f * i), i * 1.7f, blow);
        for (int i = 0; i < 5; i++)
        {
            float a = i * MathF.Tau / 5f;
            Lay(LandMarkKind.Burnt, local + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * big * 0.55f, big * 0.5f, a, blow);
        }
        if (rings.Count > 8) rings.RemoveAt(0);
        rings.Add(new Ring(OnLand(local), GroundAt(OnLand(local)), blow, 7f, seed + 9));
        if (GroundAt(OnLand(local)) != LandGround.Water) Clods(local, big * 0.9f, 10, blow, seed + 30, 0.2f);
    }
}
