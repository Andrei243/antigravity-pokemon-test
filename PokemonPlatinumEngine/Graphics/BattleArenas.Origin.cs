using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The stage of a battle in the Hall of Origin (style guide, "The Hall of Origin", "The stage"): a round of pearl bedded in gold that
/// hangs among the stars, both platforms laid with the hall's own floor, its pillars whole, the halo standing behind and the wheel of
/// stars behind that, with the eighteen colours turning over them all. GPU-free until it is uploaded.
/// </summary>
internal static partial class BattleArenas
{
    private static void OriginStage(MeshBatches batches)
    {
        Color gold = Rgb(226, 190, 112), goldDark = Rgb(150, 108, 70), pearl = Rgb(238, 232, 244), pearlDark = Rgb(168, 150, 204), night = Rgb(58, 46, 126);
        CloudSea(batches, Rgb(74, 50, 128), Rgb(226, 166, 190));

        // ------------------------------------------------------------ the floor: pearl in gold, cut in rings about the middle of the field
        var slab = batches.For(SoftTextures.Land("origin", Rgb(228, 222, 238), Rgb(240, 235, 246), Rgb(214, 206, 230), Rgb(246, 242, 250), 0.4f, SoftTextures.Grain.Drift), MeshPass.Ground);
        var side = Backdrop(batches);
        var middle = new Vector3(-2.6f, 0f, 3f);
        float[] rings = { 3.2f, 6.1f, 9.2f, 12.4f, 15.6f, 18.6f };
        int[] cuts = { 12, 18, 24, 36, 36 };
        Vector3 On(float r, float a, float y) => middle + new Vector3(MathF.Sin(a) * r, y, -MathF.Cos(a) * r * 1.06f);
        for (int k = 0; k < cuts.Length; k++)
        {
            int n = cuts[k], parts = 72 / n;
            for (int i = 0; i < n; i++)
            {
                float from = i * MathF.Tau / n, span = MathF.Tau / n, r0 = rings[k], r1 = rings[k + 1];
                // (every other slab of one ring is of the night, with a star in it)
                bool dark = k == 2 && i % 2 == 0;
                var tint = dark ? night : Mix(pearl, Rgb(206, 190, 236), 0.55f * Rand(i, k, 5701));
                for (int p = 0; p < parts; p++)
                {
                    float a0 = from + span * p / parts, a1 = from + span * (p + 1) / parts;
                    Vector3 a = On(r0, a0, 0f), b = On(r0, a1, 0f), c = On(r1, a1, 0f), d = On(r1, a0, 0f);
                    slab.Quad(a, b, c, d, new(a.X / 7f, a.Z / 7f), new(b.X / 7f, b.Z / 7f), new(c.X / 7f, c.Z / 7f), new(d.X / 7f, d.Z / 7f), tint, Vector3.UnitY);
                    // (the gold between them lies on the slabs, a hair up: let in between them it was a groove, and grew a shade of its own)
                    side.Quad(On(r1 - 0.055f, a0, 0.009f), On(r1 - 0.055f, a1, 0.009f), On(r1 + 0.055f, a1, 0.009f), On(r1 + 0.055f, a0, 0.009f), default, default, default, default, gold, Vector3.UnitY);
                }
                side.Quad(On(r0, from + 0.055f / r0, 0.009f), On(r1, from + 0.055f / r1, 0.009f), On(r1, from - 0.055f / r1, 0.009f), On(r0, from - 0.055f / r0, 0.009f), default, default, default, default, gold, Vector3.UnitY);
                if (!dark) continue;
                float ma = from + span / 2f, mr = (r0 + r1) / 2f;
                var heart = On(mr, ma, 0.012f);
                var (u, v) = (new Vector3(MathF.Cos(ma), 0f, MathF.Sin(ma)), new Vector3(MathF.Sin(ma), 0f, -MathF.Cos(ma)));
                for (int s = 0; s < 4; s++)
                {
                    var tip = s % 2 == 0 ? v * 1.2f : u * 0.7f;
                    if (s >= 2) tip = -tip;
                    var beside = s % 2 == 0 ? u * 0.13f : v * 0.13f;
                    side.Tri(heart + beside, heart + tip, heart - beside, default, default, default, gold, Vector3.UnitY);
                }
                Halo(batches, SceneTextures.LightPool, heart + new Vector3(0f, 0.03f, 0f), 1.1f, Rgb(120, 92, 44), flat: true);
            }
        }
        // The egg of the floor in the middle of it
        {
            var egg = batches.For(SceneTextures.OriginFloorSoft, MeshPass.Ground);
            const int n = 48;
            for (int i = 0; i < n; i++)
            {
                float a0 = i * MathF.Tau / n, a1 = (i + 1) * MathF.Tau / n;
                Vector2 T(float a) => new(0.5f + 0.49f * MathF.Sin(a), 0.5f - 0.49f * MathF.Cos(a));
                egg.Tri(middle, On(rings[0], a1, 0f), On(rings[0], a0, 0f), new(0.5f, 0.5f), T(a1), T(a0), Color.White, Vector3.UnitY);
            }
        }
        // A raised kerb round the whole, and the crystal that hangs under its edge
        const int around = 72;
        for (int i = 0; i < around; i++)
        {
            float a0 = i * MathF.Tau / around, a1 = (i + 1) * MathF.Tau / around, r = rings[^1];
            var outward = Vector3.Normalize(On(1f, (a0 + a1) / 2f, 0f) - middle);
            side.Quad(On(r, a0, 0.16f), On(r, a1, 0.16f), On(r + 0.7f, a1, 0.16f), On(r + 0.7f, a0, 0.16f), default, default, default, default, i % 4 == 0 ? gold : pearl, Vector3.UnitY);
            side.Quad(On(r, a1, 0f), On(r, a0, 0f), On(r, a0, 0.16f), On(r, a1, 0.16f), default, default, default, default, goldDark, -outward);
            side.Quad(On(r + 0.7f, a0, -0.5f), On(r + 0.7f, a1, -0.5f), On(r + 0.7f, a1, 0.16f), On(r + 0.7f, a0, 0.16f), default, default, default, default, goldDark, gold, outward);
            if (i % 2 == 0) Crystal(side, On(r + 0.1f, a0, -1.2f - 1.4f * Rand(i, 1, 5703)), 0.55f, 1.6f + 1.2f * Rand(i, 2, 5703), Mix(pearlDark, Color.White, 0.3f), Rgb(84, 64, 160));
            // (a gem of each of the eighteen colours set in it)
            if (i % 4 == 2)
            {
                var hue = OriginArt.Hue(i / 4);
                var at = On(r + 0.35f, a0, 0.17f);
                side.Lathe(at, new[] { new Vector2(0.24f, 0f), new Vector2(0.16f, 0.1f), new Vector2(0.02f, 0.14f) }, 10, j => j == 0 ? hue : Mix(hue, Color.White, 0.5f));
                Halo(batches, SceneTextures.LightPool, at + new Vector3(0f, 0.05f, 0f), 0.9f, Mix(hue, Rgb(20, 20, 40), 0.35f), flat: true);
            }
        }

        Platforms(batches, SceneTextures.OriginFloorSoft, gold);
        foreach (var (center, rad) in Discs())
            Halo(batches, SoftTextures.GlowRing, center + new Vector3(0f, 0.05f, 0f), rad * 1.34f, Rgb(150, 112, 50), flat: true);

        // ------------------------------------------------------------ pillars, every one of them whole
        var shaft = batches.For(SceneTextures.White);
        int seed = 40;
        foreach (var (x, z) in new[] { (-9.6f, -8.5f), (5.2f, -9f), (-12.6f, -3f), (9f, -3.4f), (-14.4f, 4.6f), (11.4f, 4.4f) })
        {
            const float high = 7.6f;
            SummitShaft(shaft, new Vector3(x, 0f, z), 0.72f, high, whole: true, seed++, pearly: true);
            var at = new Vector3(x, high + 1.25f, z);
            Crystal(shaft, at, 0.3f, 0.7f, Rgb(255, 246, 214), Rgb(240, 190, 100));
            Halo(batches, SceneTextures.LampGlow, at with { Z = z + 0.1f }, 2.3f, Rgb(200, 160, 90));
            Halo(batches, SceneTextures.LightPool, new Vector3(x, 0.06f, z), 2.6f, Rgb(140, 106, 50), flat: true);
        }

        // ------------------------------------------------------------ the halo, the eighteen colours about it, and the wheel of stars
        var far = new Vector3(-2f, 0.7f, -47f);
        const float wide = 8.6f;
        Card(batches.For(SceneTextures.OriginHaloSoft, MeshPass.Ground), far, wide, wide, 0f, 0f, 1f, 1f, Color.White);
        Halo(batches, SceneTextures.LampGlow, far + new Vector3(0f, wide / 2f, -0.6f), 7.5f, Rgb(190, 130, 84));
        // (the wheel of its rim is of light too)
        Halo(batches, SceneTextures.OriginHaloSoft, far + new Vector3(0f, wide / 2f, 0.1f), wide / 2f, Rgb(110, 84, 40));
        for (int k = 0; k < OriginArt.Plates; k++)
        {
            float a = (k + 0.5f) / OriginArt.Plates * MathF.Tau, x = far.X + MathF.Sin(a) * 15.5f, y = far.Y + wide / 2f + 0.4f - MathF.Cos(a) * 3.6f, z = far.Z - 2f - 6f * MathF.Cos(a);
            var hue = OriginArt.Hue(k);
            Crystal(shaft, new Vector3(x, y, z), 0.55f, 1.15f, Mix(hue, Color.White, 0.25f), hue);
            Halo(batches, SceneTextures.LampGlow, new Vector3(x, y, z + 0.6f), 2f, Mix(hue, Rgb(20, 20, 40), 0.45f));
        }
        Halo(batches, SceneTextures.OriginWheelSoft, new Vector3(-30f, 15f, -112f), 46f, Rgb(214, 206, 255));
    }
}
