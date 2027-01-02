using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A whirl that comes up out of the land round its foe and shuts it in (plan 50 · IP6; <see cref="LandStage.Rooted"/>):
/// Fire Spin's flames, Sand Tomb's sand, half as high again as whoever stands in it and no wider than it needs. Pure in
/// the act and the battle's clock. GPU-free.
/// </summary>
internal static class LandWhirl
{
    /// <summary>How long it stands about its foe once the blow has landed, seconds.</summary>
    public const float Stands = 0.78f;

    public static void Emit(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        float share = BattleActor.Smooth(act.Blow - 0.3f, act.Blow, time) * (1f - BattleActor.Smooth(act.Blow + Stands - 0.3f, act.Blow + Stands, time));
        if (share <= 0.02f) return;
        var foe = act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
        float h = places.Height(foe, 0), round = MathF.Max(0.45f * h, places.HalfWidth(foe, 0) * 1.15f) + 0.2f, tall = 1.5f * h * share, t = time - act.Start;
        var foot = (places.Feet(foe, 0) + (act.Lands ? Vector3.Zero : BattleActor.Across(act.Side) * 2.5f)) with { Y = BattleFrame.Floor };
        var col = MoveFx.ColorsOf(act.Type);
        bool fire = act.Type == PokemonType.Fire;
        const int pieces = 66;
        for (int i = 0; i < pieces; i++)
        {
            // Each climbs as it goes round, quicker below than above
            float u = (Fx.Rand(act.Seed, i, 111) + t * 0.75f) % 1f, a = i * 2.399f + t * (9f - 3f * u), wide = round * (0.9f + 0.35f * u) * (0.92f + 0.16f * Fx.Rand(act.Seed, i, 112));
            var at = foot + Vector3.UnitY * (tall * u + 0.06f) + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * wide;
            float seen = share * MathF.Min(1f, MathF.Min(u * 6f, (1f - u) * 2.6f)), big = h * (0.13f + 0.08f * Fx.Rand(act.Seed, i, 113));
            // (light added over a bright field is only white: most of the flames are matter, and a few of them shine)
            if (fire && i % 4 == 0) fx.Sprite(FxShape.Ember, at, big * 0.8f, Fx.Fade(col.Light, 0.8f * seen), depth: true);
            else if (fire) fx.Sprite(FxShape.Flame, at, big * (1.35f - 0.5f * u), Fx.Fade(Fx.Mix(i % 3 == 0 ? new Color(255, 176, 48, 255) : new Color(255, 104, 24, 255), new Color(176, 34, 16, 255), u), 0.92f * seen), FxBlend.Alpha, depth: true);
            else if (i % 3 == 0) fx.Sprite(FxShape.Dot, at, h * 0.028f, Fx.Fade(new Color(150, 116, 66, 255), seen), FxBlend.Alpha, depth: true);
            else fx.Streak(FxShape.Smoke, at, new Vector3(-MathF.Sin(a), 0.15f, MathF.Cos(a)), big * 0.62f, 2.6f, Fx.Fade(i % 2 == 0 ? new Color(232, 206, 146, 255) : new Color(196, 162, 104, 255), 0.62f * seen), FxBlend.Alpha, depth: true);
        }
        if (fire) fx.Sprite(FxShape.Glow, foot + Vector3.UnitY * tall * 0.4f, h * 0.9f, Fx.Fade(col.Main, 0.3f * share));
    }
}
