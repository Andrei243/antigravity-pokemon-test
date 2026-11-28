using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;

namespace PokemonPlatinumEngine.Graphics;

// A Tale Form waking (plan 46 · CP12; style guide, "A tale told on the field, and a Tale Form waking"): the tale's light
// winds up round the body as a page turning about it, the body is cast in that light and changes its shape inside it
// (BattleAnimator.TaleWakeSwapTime), a ring and the tale's own motes are thrown out and the Book's mark stands over the
// head. Our own, in the tale's colours (TaleFx.ColoursOf); a pure function of the cue's age and seed.
internal static partial class MoveFx
{
    /// <summary>The mote a tale's look is made of, which its waking throws out too.</summary>
    public static FxShape TaleMoteOf(string? tale) => tale switch
    {
        "zmeu" or "draco" => FxShape.Ember,
        "varcolac" => FxShape.Wisp,
        "solomonar" => FxShape.Drop,
        "dochia" => FxShape.Snowflake,
        "ielele" => FxShape.Note,
        "miorita" => FxShape.Star,
        "mumapadurii" => FxShape.Leaf,
        "uriasi" => FxShape.Rock,
        "sanziene" => FxShape.Petal,
        _ => FxShape.Spark
    };

    private static void TaleWake(in FxCtx c, FxList fx)
    {
        float t = c.Age;
        float h = c.FromSize, w = c.FromHalfWidth;
        var feet = c.FromFeet;
        var middle = c.From;
        const float S = BattleAnimator.TaleWakeSwapTime;
        var (body, light) = TaleFx.ColoursOf(c.Cue.Tale);
        var mote = TaleMoteOf(c.Cue.Tale);
        fx.Land(S);

        // The telling: three ribbons winding up round the body, the tale's motes circling with them, a ring at the feet
        float tell = Fx.Envelope(t, 0f, 0.15f, 0.65f, 0.9f);
        if (tell > 0f)
        {
            float reveal = Math.Clamp(t / 0.55f, 0f, 1f);
            for (int k = 0; k < 3; k++)
            {
                var helix = Helix(feet, h, w * 0.8f + h * 0.08f, w * 0.6f + h * 0.05f, 1.1f, 1.5f, k * MathF.Tau / 3f + t * 4f, reveal);
                RoundRibbon(fx, helix, feet.Z, h * 0.06f, Fx.Fade(body, tell * 0.7f), FxBlend.Alpha);
                RoundRibbon(fx, helix, feet.Z, h * 0.022f, Fx.Fade(light, tell * 0.8f), FxBlend.Add);
            }
            for (int i = 0; i < 8; i++)
            {
                float u = (t * 0.9f + Fx.Rand(c.Seed, i, 411)) % 1f;
                float a = Fx.Rand(c.Seed, i, 412) * MathF.Tau + t * 3f;
                float r = w * 0.85f + h * 0.06f;
                var p = feet + new Vector3(MathF.Cos(a) * r, h * 1.05f * u, MathF.Sin(a) * r * 0.6f);
                fx.Sprite(mote, p, h * 0.08f, Fx.Fade(light, tell * MathF.Sin(u * MathF.PI)), FxBlend.Alpha, a, depth: MathF.Sin(a) < 0f);
            }
            fx.Flat(FxShape.Ring, feet + Vector3.UnitY * h * 0.03f, Vector3.UnitY, (w + h * 0.3f) * (1.35f - 0.45f * reveal), Fx.Fade(body, tell * 0.8f), FxBlend.Alpha);
        }

        // The waking as the shape changes: a ring facing the lens and the tale's motes thrown out
        Fx.Shockwave(fx, t, middle, Vector3.Zero, S, 0.5f, h * 1.4f, Fx.Fade(light, 0.9f));
        for (int i = 0; i < 12; i++)
        {
            float k = (t - S) / (0.5f + 0.15f * Fx.Rand(c.Seed, i, 413));
            if (k < 0f || k > 1f) continue;
            var p = middle + Fx.Direction(c.Seed, i + 60) * h * 0.95f * Fx.EaseOut(k);
            fx.Sprite(mote, p, h * 0.09f * (1f - 0.4f * k), Fx.Fade(i % 2 == 0 ? light : body, 1f - k * k), FxBlend.Alpha, k * 3f + i);
        }

        // The Book's mark over the head: two pages open from a spine
        float mark = Fx.Envelope(t, S, S + 0.1f, S + 0.4f, S + 0.55f);
        if (mark > 0f)
        {
            var at = feet + Vector3.UnitY * h * 1.15f;
            float r = h * 0.18f;
            fx.Sprite(FxShape.Glow, at, r * 2.2f, Fx.Fade(light, mark * 0.45f), FxBlend.Alpha);
            fx.Sprite(FxShape.Leaf, at + new Vector3(-r * 0.5f, 0f, 0f), r * 1.1f, Fx.Fade(light, mark), FxBlend.Alpha, MathF.PI * 0.5f);
            fx.Sprite(FxShape.Leaf, at + new Vector3(r * 0.5f, 0f, 0f), r * 1.1f, Fx.Fade(light, mark), FxBlend.Alpha, -MathF.PI * 0.5f);
            fx.Sprite(FxShape.Dot, at, r * 0.35f, Fx.Fade(body, mark), FxBlend.Alpha);
        }
    }

    /// <summary>What the body shows through a waking: the tale's light, from 0.25 s, whole by 0.65 s, held to 0.85 s, gone by 1.25 s.</summary>
    private static (Color Color, float Amount) TaleCast(EffectCue cue) =>
        (TaleFx.ColoursOf(cue.Tale).Light, 0.92f * Fx.Envelope(cue.Age, 0.25f, 0.65f, 0.85f, 1.25f));
}
