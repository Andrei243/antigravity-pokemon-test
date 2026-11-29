using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A frenzied Noble's fight (plan 23 · Z19; style guide, "Life", "A Noble's frenzy"): the engine hands the fight that plays
/// (<see cref="Noble"/>, a <see cref="NobleFight"/>, a function of its own time) and this turns it into cells of the life
/// atlas no other block needs: a ring of gold under the Noble while it is in its frenzy; through the wind-up the line it
/// will charge along, rings lying on the ground from its feet to the charge's end, deepening from gold to red as the
/// charge comes; dust thrown up behind it as it charges; three stars wheeling over its head while it is stunned; and the
/// balm in flight, an amber drop. GPU-free.
/// </summary>
internal sealed partial class FieldLife
{
    /// <summary>The fight playing now: set by the engine each frame, null when none plays.</summary>
    public NobleFight? Noble { get; set; }

    /// <summary>How far apart the wind-up's rings lie, in tiles; how high over the ground the stunned Noble's stars wheel.</summary>
    public const float NobleRingStep = 0.9f, NobleStarsOver = 2.8f;

    private static readonly Color NobleGold = Rgb(255, 208, 92), NobleRed = Rgb(232, 64, 44), BalmAmber = Rgb(255, 176, 64), NobleDust = Rgb(214, 196, 160);

    /// <summary>
    /// The Noble's fight's quads now, lying on the ground and standing up, at the heights <paramref name="groundAt"/> gives
    /// (the tile's middle in world units). <paramref name="stretch"/> is the map's stretch of upright things
    /// (<c>MapScene.VerticalScaleOf</c>), so the stars' height over its feet is measured as its sprite is.
    /// </summary>
    public void NobleQuads(Func<float, float, float> groundAt, List<LifeQuad> flat, List<LifeQuad> upright, float stretch = 1f)
    {
        if (Noble is not { } fight || fight.Phase == NoblePhase.Calmed) return;
        float nx = fight.At.X + 0.5f, nz = fight.At.Y + 0.5f;
        float pulse = 0.5f + 0.5f * MathF.Sin(fight.Time * 5f);
        // The frenzy's ring under it, brighter as it pulses
        flat.Add(new LifeQuad(new Vector3(nx, groundAt(nx, nz) + 0.02f, nz), 2.4f, 2.4f, Ring, NobleGold with { A = (byte)(120 + 100 * pulse) }));

        if (fight.Phase == NoblePhase.Winding)
        {
            var from = fight.ChargeFrom + new Vector2(0.5f);
            var to = fight.ChargeTo + new Vector2(0.5f);
            float length = Vector2.Distance(from, to);
            float share = fight.PhaseShare;
            var colour = Mix(NobleGold, NobleRed, share);
            // The rings come out from its feet as the wind-up goes on, the whole line laid by the half
            float laid = length * MathF.Min(1f, share * 2f);
            for (float d = NobleRingStep; d <= laid + 0.01f; d += NobleRingStep)
            {
                var at = Vector2.Lerp(from, to, length < 0.01f ? 0f : d / length);
                flat.Add(new LifeQuad(new Vector3(at.X, groundAt(at.X, at.Y) + 0.02f, at.Y), 1.3f, 1.3f, Ring, colour with { A = (byte)(150 + 100 * share) }));
            }
        }
        else if (fight.Phase == NoblePhase.Charging)
        {
            // Dust thrown up behind it, along the way it has come
            var from = fight.ChargeFrom + new Vector2(0.5f);
            var here = new Vector2(nx, nz);
            float gone = Vector2.Distance(from, here);
            for (float d = 0.6f; d < gone; d += 0.8f)
            {
                var at = Vector2.Lerp(here, from, d / MathF.Max(0.01f, gone));
                float rise = 0.15f + 0.1f * (d % 1.6f);
                upright.Add(new LifeQuad(new Vector3(at.X, groundAt(at.X, at.Y) + rise, at.Y), 0.7f, 0.7f, Puff, NobleDust with { A = (byte)Math.Clamp(220 - 50 * d, 40, 220) }));
            }
        }
        else if (fight.Phase == NoblePhase.Stunned)
        {
            // Three stars wheeling over its head
            float turn = fight.Time * 4f;
            for (int i = 0; i < 3; i++)
            {
                float a = turn + i * MathF.Tau / 3f;
                float sx = nx + 0.55f * MathF.Cos(a), sz = nz + 0.2f * MathF.Sin(a);
                upright.Add(new LifeQuad(new Vector3(sx, groundAt(nx, nz) + NobleStarsOver * stretch, sz), 0.45f, 0.45f, Star, NobleGold));
            }
        }

        // The balm in flight
        if (fight.BalmAt() is var (balm, height))
        {
            float bx = balm.X + 0.5f, bz = balm.Y + 0.5f;
            upright.Add(new LifeQuad(new Vector3(bx, groundAt(bx, bz) + height, bz), 0.5f, 0.5f, Drop, BalmAmber));
        }
    }

    private static Color Mix(Color a, Color b, float t) => new(
        (byte)(a.R + (b.R - a.R) * t), (byte)(a.G + (b.G - a.G) * t), (byte)(a.B + (b.B - a.B) * t), (byte)255);
}
