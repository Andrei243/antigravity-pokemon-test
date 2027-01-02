using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the land does about the sixth batch's moves (plan 50 · IP10): what breaks up out of it in a row, and what stands up out of it.</summary>
internal sealed partial class LandTouch
{
    private void ActedOfTheSixth(BodyAct act, Vector3 home, Vector3 foeHome, Vector3 toward, Vector3 across, ActorSize foe)
    {
        if (act.Stage is not { } stage) return;
        int seed = act.Seed;
        bool wet = GroundAt(OnLand(home)) == LandGround.Water;
        if (stage.Ranks != null)
            for (int i = 0; i < LandWonders.MostBlades; i++)
            {
                var (along, aside, tall, when) = LandWonders.BladeOf(act, i, frame.Length, foe.HalfWidth);
                var at = home + toward * along + across * aside;
                if (i % 2 == 0) Thud(at, when, 0.3f + 0.2f * tall, seed + 320 + i, 6, 1.1f);
                if (!wet && i % 3 == 0) Throw(3, at, at + across * (aside >= 0f ? 0.6f : -0.6f), default, when + 0.35f, 0.35f, 0.16f, seed + 340 + i);
            }
        if (stage.Spouts > 0f)
        {
            var spot = act.Lands ? foeHome : foeHome + across * (1.2f + foe.HalfWidth);
            LandGround? of = act.Type == PokemonType.Water ? LandGround.Water : null;
            for (int i = 0; i < 4; i++) Thud(spot, act.Blow + 0.12f * i, 0.7f + 0.1f * stage.Spouts, seed + 360 + i, 12, 1.5f, default, of);
            Shaken(spot, act.Blow, 2.5f, seed);
        }
        if (stage.Dome > 0f)
        {
            var spot = act.Way == ActWay.Call ? home : act.Lands ? foeHome : foeHome + across * (1.2f + foe.HalfWidth);
            if (rings.Count > 8) rings.RemoveAt(0);
            rings.Add(new Ring(OnLand(spot), GroundAt(OnLand(spot)), act.Blow, stage.Dome * 2.6f, seed));
            Shaken(spot, act.Blow, 1.2f * stage.Dome, seed);
        }
        if (stage.Dragons > 0)
            for (int i = 0; i < 6; i++) Thud(home + toward * frame.Length * (i + 0.5f) / 6f, act.Blow - 0.42f + 0.07f * i, 0.4f, seed + 380 + i, 6, 0.9f);
    }
}
