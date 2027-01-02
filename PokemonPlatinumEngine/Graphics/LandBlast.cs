using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What breaks out of a body over the land (plan 50 · IP6; <see cref="LandStage.Blast"/>), beside its recipe, which was
/// drawn for a platform: a dome of fire that rolls out over the ground and goes up in smoke (Explosion), or a fountain of
/// what is molten that comes down again round it (Lava Plume). Pure in the act and the battle's clock. GPU-free.
/// </summary>
internal static class LandBlast
{
    public static void Emit(BodyAct act, float time, FxPlaces places, FxList fx)
    {
        if (act.Stage is not { Blast: > 0f } torn) return;
        float age = time - act.Blow + 0.04f;
        if (age is < 0f or > 0.8f) return;
        // (one that breaks out under the foe is told by its own word, IP8)
        var foot = places.Feet(torn.Vents ? act.Side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player : act.Side, 0) with { Y = BattleFrame.Floor };
        float wide = torn.Blast * MathF.Min(1.5f, 0.6f + 0.4f * places.Height(act.Side, 0)), k = age / 0.8f;
        var col = MoveFx.ColorsOf(PokemonType.Fire);
        if (act.Type == PokemonType.Fire || torn.Vents)
        {
            // Thrown up, each drop its own way, and down again
            for (int i = 0; i < 46; i++)
            {
                float a = Fx.Rand(act.Seed, i, 131) * MathF.Tau, far = wide * (0.5f + 1.3f * Fx.Rand(act.Seed, i, 132)), up = 2.2f + 2.4f * Fx.Rand(act.Seed, i, 133), t = age * (0.95f + 0.35f * Fx.Rand(act.Seed, i, 134));
                float high = 1.6f * up * t - 6.8f * t * t;
                if (high < 0f) continue;
                var at = foot + new Vector3(MathF.Cos(a), 0f, MathF.Sin(a)) * far * t / 0.8f + Vector3.UnitY * high;
                fx.Sprite(i % 3 == 0 ? FxShape.Ember : FxShape.Drop, at, 0.09f + 0.09f * Fx.Rand(act.Seed, i, 135), Fx.Fade(i % 3 == 0 ? col.Light : i % 3 == 1 ? new Color(255, 112, 26, 255) : new Color(196, 44, 14, 255), 1f - k * k), FxBlend.Alpha, 0f, depth: true);
            }
            fx.Sprite(FxShape.Glow, foot + Vector3.UnitY * 0.5f, wide * 1.2f, Fx.Fade(col.Main, 0.6f * (1f - k)));
            return;
        }
        float out_ = Fx.EaseOut(MathF.Min(1f, age / 0.42f));
        for (int i = 0; i < 64; i++)
        {
            // A dome's worth of directions, evenly
            float y = (i + 0.5f) / 64f, a = i * 2.399f, flat = MathF.Sqrt(1f - y * y);
            var way = new Vector3(MathF.Cos(a) * flat, y * 0.8f, MathF.Sin(a) * flat);
            var at = foot + way * wide * (0.35f + 0.85f * out_) * (0.85f + 0.3f * Fx.Rand(act.Seed, i, 141)) + Vector3.UnitY * (0.25f + 1.1f * k * k * y);
            float size = wide * (0.16f + 0.2f * out_) * (0.8f + 0.4f * Fx.Rand(act.Seed, i, 142)), burns = 1f - BattleActor.Smooth(0.12f, 0.5f, age + 0.12f * y);
            fx.Sprite(FxShape.Smoke, at, size * 1.25f, Fx.Fade(Fx.Mix(new Color(66, 58, 54, 255), new Color(255, 142, 40, 255), burns), 0.72f * (1f - BattleActor.Smooth(0.45f, 0.8f, age))), FxBlend.Alpha, a + age, depth: true);
            if (i % 2 == 0 && burns > 0.05f) fx.Sprite(FxShape.Flame, at, size, Fx.Fade(i % 4 == 0 ? col.Light : col.Main, 0.85f * burns), depth: true);
        }
        fx.Sprite(FxShape.Glow, foot + Vector3.UnitY * wide * 0.4f, wide * 1.7f, Fx.Fade(new Color(255, 196, 96, 255), 0.75f * (1f - BattleActor.Smooth(0f, 0.4f, age))));
    }
}
