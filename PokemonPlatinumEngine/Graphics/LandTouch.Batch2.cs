using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the land does about the second batch's moves (plan 50 · IP6): a wind raised by a pose, the ground under the new poses, a blast that tears it open.</summary>
internal sealed partial class LandTouch
{
    /// <summary>What a pose of the second batch does to the ground, and the wind one of any batch may raise.</summary>
    private void PosedMore(BodyAct act, Vector3 home, Vector3 toward, ActorSize me)
    {
        float big = MathF.Sqrt(me.Tall);
        switch (act.Stage?.Pose)
        {
            case LandPose.Twirl:
                Thud(home, act.Start + 0.74f, 0.34f * big, act.Seed, 8);
                break;
            case LandPose.Flare:
                Thud(home, act.Start + 0.38f, 0.5f * big, act.Seed, 11, 0.6f);
                Lay(LandMarkKind.Trodden, home, 0.4f * me.Tall + 0.2f, 0f, act.Start + 0.38f);
                break;
            case LandPose.Melt when GroundAt(OnLand(home)) != LandGround.Water:
                Lay(LandMarkKind.Soaked, home, 0.5f * me.Tall + 0.25f, 0f, act.Start + 0.3f, 6f);
                break;
        }
        if (act.Stage is { Gale: true })
        {
            var on = GroundAt(OnLand(home));
            var (colour, carries) = Carried(PokemonType.Normal, on);
            gusts.Add(new Gust(OnLand(home - toward * 2f), frame.Way(toward), frame.Way(new Vector3(-toward.Z, 0f, toward.X)), act.Start + 0.1f, 1.5f, colour, carries, act.Seed));
            if (gusts.Count > 3) gusts.RemoveAt(0);
            Shaken(home + toward * frame.Length * 0.5f, act.Start + 0.4f, 3f, act.Seed);
        }
    }

    /// <summary>The powder a lump of snow comes down in: white about it as it falls, blown off it as it lands.</summary>
    private static void Powder(int seed, in LandSolid lump, float since, FxList fx)
    {
        float share = 1f - Smooth(0.1f, 0.9f, since), grown = 1f + MathF.Max(0f, since) * 1.6f;
        if (share <= 0.02f) return;
        for (int i = 0; i < 5; i++)
        {
            var off = new Vector3(Rand(seed, i, 121) - 0.5f, 0.35f * Rand(seed, i, 122), Rand(seed, i, 123) - 0.5f);
            fx.Sprite(FxShape.Smoke, lump.At + off * lump.Size * 1.1f * grown, lump.Size * 0.7f * grown, Fx.Fade(new Raylib_cs.Color(250, 252, 255, 255), 0.8f * share), FxBlend.Alpha, i * 2f + lump.Turn, depth: true);
        }
    }

    /// <summary>A ridge heaved up out of the ground from the one to the other, as high as a knee, there as the blow lands.</summary>
    private void Ploughed(BodyAct act, Vector3 home, Vector3 toward, Vector3 across, float length)
    {
        int lumps = Math.Clamp((int)(length / 0.26f), 8, 30);
        bool wet = GroundAt(OnLand(home)) == LandGround.Water;
        for (int i = 0; i < lumps; i++)
        {
            float s = 0.7f + (length - 1f) * (i + 0.5f) / lumps, when = act.Start + 0.2f + (act.Blow - act.Start - 0.2f) * (i + 0.5f) / lumps;
            var at = home + toward * s + across * ((Rand(act.Seed, i, 151) - 0.5f) * 0.5f);
            if (!wet) Throw(3, at - Vector3.UnitY * 0.5f, at, default, when, 0.14f, 0.24f + 0.22f * Rand(act.Seed, i, 152), act.Seed + 100 + i);
            if (i % 2 == 0) Thud(at, when, wet ? 0.55f : 0.45f, act.Seed + 20 + i, 6, 1.1f);
        }
    }

    /// <summary>What breaks out of a body tears the land about it open: a scorched bowl with its clods, cracks running out of it, and a ring of dust over the hill.</summary>
    private void Blasted(BodyAct act, Vector3 home, float wide)
    {
        int seed = act.Seed;
        for (int i = 0; i < 9; i++)
        {
            float a = i * MathF.Tau / 9f + Rand(seed, i, 101), far = wide * (0.25f + 0.55f * Rand(seed, i, 102));
            var at = home + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far;
            Lay(LandMarkKind.Burnt, at, 0.45f * wide, a, act.Blow + 0.02f * i);
            if (i % 3 == 0) Lay(LandMarkKind.Crack, home + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * wide * 0.9f, 0.45f * wide, a, act.Blow + 0.05f);
            if (i % 2 == 0) Thud(at, act.Blow + 0.03f * i, 0.42f * wide, seed + i, 8, 1.6f);
        }
        Lay(LandMarkKind.Burnt, home, 0.7f * wide, 0f, act.Blow);
        if (GroundAt(OnLand(home)) != LandGround.Water) Clods(home, wide * 0.8f, 12, act.Blow, seed + 90, 0.3f);
        if (rings.Count > 8) rings.RemoveAt(0);
        rings.Add(new Ring(OnLand(home), GroundAt(OnLand(home)), act.Blow, wide * 3.2f, seed));
        Shaken(home, act.Blow, 1.2f * wide, seed);
    }
}

/// <summary>The colours of a wave called up over the land: its depth, what its crest is lifted by, and its foam.</summary>
internal readonly record struct WaveTint(Vector3 Deep, Vector3 Lift, Vector3 Foam)
{
    public static readonly WaveTint
        Water = new(new(28, 104, 176), new(60, 90, 60), new(240, 250, 255)),
        Mud = new(new(96, 70, 44), new(50, 38, 24), new(206, 186, 152)),
        Sludge = new(new(84, 34, 112), new(66, 40, 62), new(214, 160, 232)),
        Sand = new(new(176, 140, 84), new(50, 44, 30), new(240, 222, 176)),
        // (out of the deepest sea: hardly blue at all, and little foam on it, IP8)
        Abyss = new(new(10, 22, 52), new(22, 44, 74), new(126, 164, 196));

    public Raylib_cs.Color Spray => new((int)Foam.X, (int)Foam.Y, (int)Foam.Z, 255);

    public static WaveTint Of(BodyAct act) => act.Move == "Abyssal Current" ? Abyss : act.Type == PokemonType.Poison ? Sludge : act.Move == "Thousand Waves" ? Sand : act.Type == PokemonType.Ground || act.Move == "Muddy Water" ? Mud : Water;
}
