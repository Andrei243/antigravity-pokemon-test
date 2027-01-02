using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the land does about the fourth batch's moves (plan 50 · IP8): cracks under a blow, a rift, stones that burn as they fall, what a pose leaves about whoever it is cast on.</summary>
internal sealed partial class LandTouch
{
    /// <summary>A pose stamps the ground its user stands on, or is lifted off it; and frost, soot or a wet lies where it was cast.</summary>
    private void PosedOfTheFourth(BodyAct act, Vector3 home, Vector3 toward, ActorSize me)
    {
        float big = MathF.Sqrt(me.Tall);
        switch (act.Stage?.Pose)
        {
            case LandPose.Plant:
                Thud(home, act.Start + 0.3f, 0.6f * big + 0.1f, act.Seed, 13, 0.7f);
                Lay(LandMarkKind.Crack, home, 0.45f * me.Tall + 0.3f, 0.5f, act.Start + 0.3f);
                break;
            case LandPose.Rise:
                for (int i = 0; i < 4; i++) Thud(home, act.Start + 0.12f + 0.16f * i, 0.3f * big, act.Seed + i, 6, 0.5f);
                break;
        }
        if (act.Stage?.Lays is not { } left) return;
        var data = MoveDatabase.Get(act.Move);
        bool own = data?.Target is MoveTarget.User or MoveTarget.UserSide;
        var at = own ? home : home + toward * frame.Length;
        for (int i = 0; i < 9; i++)
        {
            float a = i * 2.4f, far = 0.34f * MathF.Sqrt(i) * (own ? 0.55f + 0.35f * me.Tall : 1.1f);
            Lay(left, at + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far, 0.4f + 0.15f * Rand(act.Seed, i, 161), a, act.Start + 0.45f + 0.05f * i, left == LandMarkKind.Soaked ? 8f : 12f);
        }
    }

    /// <summary>What a blow of the fourth batch's does to the ground beside what its way does.</summary>
    private void ActedOfTheFourth(BodyAct act, Vector3 home, Vector3 foeHome, Vector3 toward, Vector3 across, ActorSize foe)
    {
        if (act.Stage is not { } stage) return;
        int seed = act.Seed;
        if (stage.Cracks > 0f && act.Lands)
        {
            for (int i = 0; i < 5; i++)
            {
                float a = i * MathF.Tau / 5f + Rand(seed, i, 162), far = i == 0 ? 0f : stage.Cracks * 0.55f;
                Lay(LandMarkKind.Crack, foeHome + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far, stage.Cracks * (i == 0 ? 0.9f : 0.55f), a, act.LastBlow + 0.02f * i);
            }
            Thud(foeHome, act.LastBlow, 0.7f * stage.Cracks, seed + 71, 14, 1.1f);
            if (GroundAt(OnLand(foeHome)) != LandGround.Water) Clods(foeHome, 0.5f * stage.Cracks + foe.HalfWidth, 7, act.LastBlow, seed + 130, 0.1f);
            Shaken(foeHome, act.LastBlow, 2.5f, seed);
        }
        if (stage.Rifts)
        {
            // It opens from under its user's feet to its foe and past it, thrown up on both lips
            int count = Math.Clamp((int)(frame.Length / 0.42f), 8, 20);
            bool wet = GroundAt(OnLand(home)) == LandGround.Water;
            for (int i = 0; i < count; i++)
            {
                float s = 0.5f + (frame.Length + 0.9f) * i / (count - 1f), when = act.Start + 0.25f + (act.Blow - act.Start - 0.25f) * i / (count - 1f), bends = 0.3f * MathF.Sin(i * 1.9f + seed);
                var at = home + toward * s + across * bends;
                Lay(LandMarkKind.Crack, at, 0.75f, MathF.Atan2(toward.X, toward.Z) + 0.5f * MathF.Sin(i * 2.7f), when);
                if (wet) { if (i % 2 == 0) Thud(at, when, 0.5f, seed + 140 + i, 6, 1.3f); continue; }
                float lip = (i % 2 == 0 ? 0.42f : -0.42f) * (0.8f + 0.4f * Rand(seed, i, 163));
                Throw(3, at - Vector3.UnitY * 0.3f, at + across * lip, default, when + 0.1f, 0.2f, 0.2f + 0.2f * Rand(seed, i, 164), seed + 150 + i);
                if (i % 2 == 0) Thud(at, when, 0.4f, seed + 140 + i, 6, 1.2f);
            }
        }
    }

    /// <summary>A boulder breaks on whoever it strikes: seven pieces of it, thrown out from half its height, a good part of them on past the foe.</summary>
    private void Broken(Vector3 hit, float size, float when, Vector3 toward, int seed)
    {
        for (int i = 0; i < 7; i++)
        {
            float a = i * MathF.Tau / 7f + 0.6f * Rand(seed, i, 166), far = size * (0.55f + 0.7f * Rand(seed, i, 167));
            var out_ = new Vector3(MathF.Cos(a), 0f, MathF.Sin(a));
            Throw(i % 3, hit + Vector3.UnitY * size * 0.45f + out_ * size * 0.2f, hit + out_ * far + toward * size * 0.35f, out_ * 0.4f, when + 0.3f + 0.12f * Rand(seed, i, 168), 0.3f + 0.12f * Rand(seed, i, 168), size * (0.2f + 0.14f * Rand(seed, i, 169)), seed + 240 + i);
        }
        Thud(hit, when, 0.55f * size, seed + 72, 14, 1.2f, default, LandGround.Stone);
    }

    /// <summary>The way a spine or a rivet points as it flies and as it lies; null for what tumbles.</summary>
    private static float? Points(in Flying s) => s.Shape is LandSolids.Spine or LandSolids.Rivet ? MathF.Atan2(s.Hit.X - s.From.X, s.Hit.Z - s.From.Z) : null;

    /// <summary>The fire a stone trails that comes down burning, and what of it is left as it strikes.</summary>
    private static void Burns(int seed, in LandSolid stone, Vector3 back, float since, FxList fx)
    {
        float share = 1f - Smooth(0f, 0.5f, since);
        if (share <= 0.02f) return;
        var fire = MoveFx.ColorsOf(PokemonType.Fire);
        for (int i = 0; i < 6; i++)
        {
            // (behind it the way it came, up and back toward the one that threw it)
            float u = (i + Rand(seed, i, 165)) / 6f;
            var at = stone.At + (since < 0f ? back * stone.Size * (0.2f + 2.4f * u) : Vector3.UnitY * stone.Size * (0.3f + 0.5f * u));
            fx.Sprite(FxShape.Flame, at, stone.Size * (0.62f - 0.4f * u), Fx.Fade(i % 2 == 0 ? fire.Main : new Color(255, 176, 48, 255), 0.9f * share * (1f - 0.5f * u)), FxBlend.Alpha, depth: true);
        }
        fx.Sprite(FxShape.Glow, stone.At, stone.Size * 0.9f, Fx.Fade(fire.Main, 0.35f * share));
    }
}
