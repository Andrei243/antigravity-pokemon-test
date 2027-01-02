using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The stage of a battle on Mt. Coronet's summit (style guide, "Spear Pillar", "The stage"): the temple's floor broken off at its
/// edge over the sea of clouds, both platforms laid with the great wheel, its columns in two rows toward the gate, and what never
/// fell floating about it. One stage for the four summits, each in the colours of its own sky. GPU-free until it is uploaded.
/// </summary>
internal static partial class BattleArenas
{
    private static void SummitStage(MeshBatches batches, SummitLook look)
    {
        if (look == SummitLook.Origin)
        {
            OriginStage(batches);
            return;
        }
        var (fold, crest, west, east) = look switch
        {
            SummitLook.Torn => (Rgb(74, 48, 112), Rgb(158, 116, 196), SummitFloor.TornGlow, SummitFloor.TornGlow),
            SummitLook.Time => (Rgb(62, 104, 170), Rgb(166, 206, 240), SummitFloor.TimeGlow, SummitFloor.TimeGlow),
            SummitLook.Space => (Rgb(146, 88, 158), Rgb(240, 186, 222), SummitFloor.SpaceGlow, SummitFloor.SpaceGlow),
            _ => (Rgb(126, 158, 210), Rgb(226, 234, 247), SummitFloor.TimeGlow, SummitFloor.SpaceGlow)
        };
        CloudSea(batches, fold, crest);

        // ------------------------------------------------------------ the floor: slabs laid in squares, broken off in a ragged round
        var slab = batches.For(SoftTextures.Land("summit", Rgb(186, 185, 194), Rgb(206, 204, 210), Rgb(150, 150, 168), Rgb(168, 170, 188), 0.25f, SoftTextures.Grain.Cracks), MeshPass.Ground);
        var side = Backdrop(batches);
        const float size = 2.5f, gap = 0.035f;
        Color stoneDark = Rgb(96, 94, 122), stone = Rgb(150, 148, 168), blue = Rgb(214, 226, 250), rose = Rgb(250, 222, 240);
        for (int i = -16; i <= 12; i++)
            for (int j = -14; j <= 15; j++)
            {
                float x = (i + 0.5f) * size - 2f, z = (j + 0.5f) * size + 4f;
                float dx = (x + 3f) / 17.5f, dz = (z - 5f) / 19f, off = MathF.Sqrt(dx * dx + dz * dz) + 0.12f * (Rand(i, j, 5601) - 0.5f);
                // (a bridge of it runs on to the gate)
                bool way = MathF.Abs(x + 2f) < size && z < 0f && z > -33f;
                float drop = 0f;
                if (off > 1f && !way)
                {
                    if (off > 1.34f || Rand(i, j, 5603) > 0.55f - (off - 1f)) continue;
                    drop = (off - 1f) * 9f * (0.4f + Rand(i, j, 5605));
                }
                float y = -drop - 0.05f * Rand(i, j, 5607), half = size / 2f - gap, thick = drop > 0f ? 0.5f : 0.7f;
                var tint = Mix(x < -2f ? blue : rose, Color.White, 1f - Math.Clamp(MathF.Abs(x + 2f) / 14f, 0f, 1f) * 0.9f);
                float worn = 0.88f + 0.12f * Rand(i, j, 5609);
                tint = new Color((int)(tint.R * worn), (int)(tint.G * worn), (int)(tint.B * worn), 255);
                Vector3 a = new(x - half, y, z + half), b = new(x + half, y, z + half), c = new(x + half, y, z - half), d = new(x - half, y, z - half);
                slab.Quad(a, b, c, d, new(a.X / 4f, a.Z / 4f), new(b.X / 4f, b.Z / 4f), new(c.X / 4f, c.Z / 4f), new(d.X / 4f, d.Z / 4f), tint, Vector3.UnitY);
                // (what the joints are bedded in, so that no light comes up through the floor)
                if (off < 1f || way)
                    side.Quad(new(x - size / 2f, -0.11f, z + size / 2f), new(x + size / 2f, -0.11f, z + size / 2f), new(x + size / 2f, -0.11f, z - size / 2f), new(x - size / 2f, -0.11f, z - size / 2f),
                        default, default, default, default, Rgb(104, 103, 130), Vector3.UnitY);
                // Its four sides, going down into shade, and under a slab at the edge the rock it was laid on
                var under = new Vector3(0f, -thick, 0f);
                foreach (var (p, q, n) in new[] { (a, b, Vector3.UnitZ), (b, c, Vector3.UnitX), (c, d, -Vector3.UnitZ), (d, a, -Vector3.UnitX) })
                    side.Quad(p + under, q + under, q, p, default, default, default, default, stoneDark, stone, n);
                if (off > 0.8f || way)
                    side.Lathe(new Vector3(x, y - thick, z), new[] { new Vector2(0.02f, -1.2f - 2.6f * Rand(i, j, 5611)), new Vector2(half * 0.55f, -0.7f), new Vector2(half * 1.12f, 0f) }, 7, k => k == 0 ? Rgb(64, 62, 96) : stoneDark);
            }
        // The way to the gate: a dark ribbon with a gold line down each side
        foreach (float edge in new[] { -1f, 1f })
        {
            float x = -2f + edge * 1.65f;
            Ribbon(x, 0.34f, 0.028f, Rgb(64, 72, 120));
            Ribbon(x + 0.37f, 0.06f, 0.034f, Rgb(224, 196, 128));
            Ribbon(x - 0.37f, 0.06f, 0.034f, Rgb(224, 196, 128));
        }
        void Ribbon(float x, float half, float y, Color colour)
        {
            for (float z = 22.9f; z > -31f; z -= 1.25f)
                side.Quad(new(x - half, y, z), new(x + half, y, z), new(x + half, y, z - 1.22f), new(x - half, y, z - 1.22f), default, default, default, default, colour, Vector3.UnitY);
        }
        // Diamonds down both ribbons, time's and space's, and gold chevrons between them that point to the gate
        void Inlay(Color colour, float y, params (float X, float Z)[] at)
        {
            for (int k = 1; k + 1 < at.Length; k++)
                side.Tri(new(at[0].X, y, at[0].Z), new(at[k].X, y, at[k].Z), new(at[k + 1].X, y, at[k + 1].Z), default, default, default, colour, Vector3.UnitY);
        }
        for (float z = 22.2f; z > -31f; z -= 1.25f)
            foreach (float edge in new[] { -1f, 1f })
            {
                float x = -2f + edge * 1.65f;
                Inlay(edge < 0f ? Rgb(146, 206, 246) : Rgb(246, 178, 222), 0.04f, (x - 0.15f, z), (x, z + 0.3f), (x + 0.15f, z), (x, z - 0.3f));
            }
        for (float z = 19.5f; z > -31f; z -= 4.2f)
        {
            Inlay(Rgb(224, 196, 128), 0.03f, (-2f, z - 1.1f), (-2f, z - 0.35f), (-1f, z + 0.65f));
            Inlay(Rgb(206, 176, 108), 0.03f, (-2f, z - 1.1f), (-3f, z + 0.65f), (-2f, z - 0.35f));
        }

        Platforms(batches, SceneTextures.SummitWheel, Rgb(206, 180, 120));
        // The light in the carving, round each of them
        foreach (var (center, rad) in Discs())
            Halo(batches, SoftTextures.GlowRing, center + new Vector3(0f, 0.05f, 0f), rad * 1.34f, Mix(center.X < -2f ? west : east, Rgb(20, 20, 40), 0.2f), flat: true);

        // ------------------------------------------------------------ columns
        var shaft = batches.For(SceneTextures.White);
        (float X, float Z, float High, bool Whole)[] columns =
        {
            (-9.4f, -6.5f, 7.4f, true), (5.8f, -7f, 7.4f, true), (-9.8f, -13.5f, 8f, true), (6.2f, -14f, 4.6f, false), (-10f, -20.5f, 8.4f, true), (6.4f, -21f, 8.4f, true),
            (-13.6f, 0.5f, 3.4f, false), (10.4f, 1f, 5.2f, false), (-15.6f, 9f, 8f, true), (11.4f, 9.5f, 3f, false)
        };
        int n1 = 0;
        foreach (var (x, z, high, whole) in columns)
        {
            SummitShaft(shaft, new Vector3(x, 0f, z), 0.72f, high, whole, n1++);
            if (!whole) continue;
            // A spearhead of crystal over it, and its light
            var glow = x < -2f ? west : east;
            var at = new Vector3(x, high + 1.75f, z);
            Crystal(shaft, at, 0.34f, 0.95f, Mix(glow, Color.White, 0.25f), glow);
            Halo(batches, SceneTextures.LampGlow, at with { Z = z + 0.1f }, 2f, Mix(glow, Rgb(20, 20, 40), 0.35f));
            Halo(batches, SceneTextures.LightPool, new Vector3(x, 0.06f, z), 2.6f, Mix(glow, Rgb(20, 20, 40), 0.5f), flat: true);
        }
        // One lies where it fell, in drums
        for (int i = 0; i < 3; i++) Drum(shaft, new Vector3(6.2f + i * 2.1f, 0.66f, -2.4f - i * 0.75f + 0.25f * (i % 2)), 0.66f, 1.8f, 0.34f + 0.1f * i);

        // ------------------------------------------------------------ the gate, and what floats
        float gate = 7.2f, wide = gate * SummitArt.GateWide / SummitArt.GateHigh;
        var far = new Vector3(-2f, -0.1f, -33.5f);
        Card(batches.For(SceneTextures.SummitGateSoft, MeshPass.Ground), far, wide, gate, 0f, 0f, 1f, 1f, Color.White);
        if (look != SummitLook.Whole)
        {
            float mouth = gate * SummitArt.MouthWide / SummitArt.GateHigh, y = gate * (SummitArt.GateHigh - SummitArt.GateMiddle.Y) / SummitArt.GateHigh - mouth / 2f;
            Card(batches.For(SceneTextures.SummitMouthSoft, MeshPass.Ground), far + new Vector3(0f, y, -0.15f), mouth, mouth, 0f, 0f, 1f, 1f, Mix(west, Color.White, 0.3f));
        }
        var afloat = batches.For(SceneTextures.SummitAfloatSoft, MeshPass.Ground);
        (int Kind, float X, float Y, float Z, float High)[] islets =
        {
            (0, -19f, -3.4f, -17f, 8.4f), (1, 14.5f, -2.6f, -18f, 6.6f), (2, -15f, 2.6f, -36f, 5f), (1, 11f, 3.4f, -42f, 7f), (0, 27f, 0.4f, -44f, 13f), (0, -34f, 0.8f, -46f, 14f), (2, 20f, 0.5f, -12f, 4f), (2, -24f, 1f, -4f, 4.4f),
            (1, -28f, 7f, -60f, 9f), (2, 16f, 9f, -62f, 6f)
        };
        foreach (var (kind, x, y, z, high) in islets)
        {
            var p = SummitArt.Islets[kind];
            const float w = SummitArt.AfloatWide, h = SummitArt.AfloatHigh;
            Card(afloat, new Vector3(x, y, z), high * p.W / p.H, high, p.X / w, p.Y / h, (p.X + p.W) / w, (p.Y + p.H) / h, Mix(Color.White, crest, Math.Clamp((-z - 10f) / 90f, 0f, 0.55f)));
        }
        // Other summits out of the clouds, along the horizon
        var range = batches.For(SceneTextures.SummitPeaksSoft, MeshPass.Ground);
        for (int i = 0; i < 9; i++)
        {
            var p = SummitArt.Peaks[i % 3];
            float high = 15f + 9f * Rand(i, 1, 5621), x = -92f + i * 23f + 8f * Rand(i, 2, 5621), z = -84f - 14f * Rand(i, 3, 5621);
            float u0 = p.X / (float)SummitArt.PeaksWide, v0 = (p.Y - SummitArt.Peaks[0].Y) / (float)SummitArt.PeaksHigh;
            Card(range, new Vector3(x, -5f, z), high * p.W / p.H, high, u0, v0, u0 + p.W / (float)SummitArt.PeaksWide, v0 + p.H / (float)SummitArt.PeaksHigh, Mix(Color.White, crest, 0.45f));
        }
    }

    private static void Card(MeshBuilder b, Vector3 foot, float wide, float high, float u0, float v0, float u1, float v1, Color tint)
    {
        float half = wide / 2f;
        b.Quad(foot + new Vector3(-half, 0f, 0f), foot + new Vector3(half, 0f, 0f), foot + new Vector3(half, high, 0f), foot + new Vector3(-half, high, 0f),
            new(u0, v1), new(u1, v1), new(u1, v0), new(u0, v0), tint, Vector3.Normalize(new Vector3(0f, 0.5f, 1f)));
    }

    // The sea of clouds under the stage: a sheet of it, and heaps that rise out of it all the way to the horizon
    private static void CloudSea(MeshBatches batches, Color fold, Color crest)
    {
        var sheet = batches.For(SoftTextures.Ground("summitsea", Rgb(206, 208, 218), Rgb(244, 245, 250), Rgb(168, 172, 190), Rgb(222, 224, 234), 0.35f), MeshPass.Ground);
        const int rings = 12, segments = 48;
        const float radius = 130f, depth = -8f;
        for (int r = 0; r < rings; r++)
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * MathF.Tau / segments, a1 = (s + 1) * MathF.Tau / segments, r0 = radius * r / rings, r1 = radius * (r + 1) / rings;
                Vector3 P(float rr, float a) => new(MathF.Cos(a) * rr, depth, MathF.Sin(a) * rr - 4f);
                Vector2 T(Vector3 p) => new(p.X / 26f, p.Z / 26f);
                var p00 = P(r0, a0); var p01 = P(r0, a1); var p10 = P(r1, a0); var p11 = P(r1, a1);
                sheet.Tri(p00, p11, p10, T(p00), T(p11), T(p10), crest, Vector3.UnitY);
                sheet.Tri(p00, p01, p11, T(p00), T(p01), T(p11), crest, Vector3.UnitY);
            }
        var swell = Backdrop(batches);
        for (int i = 0; i < 74; i++)
        {
            float a = i * 2.399f, r = 12f + 1.45f * i, x = MathF.Cos(a) * r * 1.15f - 4f, z = MathF.Sin(a) * r - 8f, size = 3.6f + 3.4f * Rand(i, 1, 5631) + r * 0.06f;
            StageLand.Cloud(swell, new Vector3(x, -8.8f - size * 0.1f, z), size, 190 + i, fold, crest, 1f);
        }
    }

    // A fluted shaft in drums on two steps: whole, with its head on, or broken off
    private static void SummitShaft(MeshBuilder b, Vector3 at, float r, float high, bool whole, int seed, bool pearly = false)
    {
        Color light = pearly ? Rgb(246, 240, 248) : Rgb(216, 215, 224), body = pearly ? Rgb(218, 206, 232) : Rgb(184, 184, 200), dark = pearly ? Rgb(160, 140, 200) : Rgb(126, 126, 156);
        void Step(float half, float y0, float y1)
        {
            Vector3 lo = at + new Vector3(-half, y0, -half), hi = at + new Vector3(half, y1, half);
            b.Box(lo, hi, body);
            b.Quad(new(lo.X, hi.Y + 0.004f, hi.Z), new(hi.X, hi.Y + 0.004f, hi.Z), new(hi.X, hi.Y + 0.004f, lo.Z), new(lo.X, hi.Y + 0.004f, lo.Z), default, default, default, default, light, Vector3.UnitY);
        }
        Step(r * 1.62f, 0f, 0.26f);
        Step(r * 1.34f, 0.26f, 0.5f);
        const int flutes = 18, steps = flutes * 2;
        float foot = 0.5f, top = whole ? high - 0.62f : high;
        int drums = Math.Max(1, (int)MathF.Round((top - foot) / 1.5f));
        for (int d = 0; d < drums; d++)
        {
            float y0 = foot + (top - foot) * d / drums, y1 = foot + (top - foot) * (d + 1) / drums, seam = 0.05f;
            float R(float y) => r * (1f - 0.13f * (y - foot) / MathF.Max(1f, high));
            float shade = 0.94f + 0.06f * Rand(seed, d, 5641);
            bool band = whole && d == drums - 2;
            for (int s = 0; s < steps; s++)
            {
                float a0 = s * MathF.Tau / steps, a1 = (s + 1) * MathF.Tau / steps;
                float i0 = s % 2 == 0 ? 1f : 0.9f, i1 = s % 2 == 0 ? 0.9f : 1f;
                Vector3 P(float a, float rr, float y) => at + new Vector3(MathF.Sin(a) * rr, y, MathF.Cos(a) * rr);
                float mid = (a0 + a1) / 2f, lean = s % 2 == 0 ? 0.42f : -0.42f;
                var normal = Vector3.Normalize(new Vector3(MathF.Sin(mid + lean), 0.1f, MathF.Cos(mid + lean)));
                // (a broken one ends in teeth)
                float t0 = d == drums - 1 && !whole ? y1 - 0.9f * Rand(seed, s / 3, 5643) : y1 - seam, t1 = d == drums - 1 && !whole ? y1 - 0.9f * Rand(seed, (s + 1) % steps / 3, 5643) : y1 - seam;
                var lo = MeshBuilder.Scale(band ? Rgb(70, 78, 128) : s % 2 == 0 ? body : dark, shade);
                var hi = MeshBuilder.Scale(band ? Rgb(84, 92, 148) : s % 2 == 0 ? light : body, shade);
                b.Quad(P(a0, R(y0) * i0, y0), P(a1, R(y0) * i1, y0), P(a1, R(t1) * i1, t1), P(a0, R(t0) * i0, t0), default, default, default, default, lo, hi, normal);
                if (d < drums - 1 || whole)
                    b.Quad(P(a0, R(y1) * 0.88f, y1 - seam), P(a1, R(y1) * 0.88f, y1 - seam), P(a1, R(y1) * 0.88f, y1), P(a0, R(y1) * 0.88f, y1), default, default, default, default, band ? Rgb(224, 196, 128) : Rgb(92, 90, 124), normal);
                else
                    b.Tri(P(a0, R(t0) * i0, t0), P(a1, R(t1) * i1, t1), at + new Vector3(0f, y1 - 0.95f, 0f), Vector2.Zero, Vector2.Zero, Vector2.Zero, s % 4 < 2 ? light : body, Vector3.UnitY);
            }
        }
        if (!whole) return;
        b.Lathe(at, new[] { new Vector2(r * 0.9f, top), new Vector2(r * 1.02f, top + 0.08f), new Vector2(r * 1.34f, top + 0.3f) }, 24, i => i == 0 ? Rgb(224, 196, 128) : body);
        Step(r * 1.5f, top + 0.3f, high);
    }

    private static void Drum(MeshBuilder b, Vector3 at, float r, float along, float lean)
    {
        const int steps = 32;
        var (cos, sin) = (MathF.Cos(lean), MathF.Sin(lean));
        Vector3 P(float a, float rr, float t) => at + new Vector3(t * cos - MathF.Sin(a) * rr * sin, MathF.Cos(a) * rr, t * sin + MathF.Sin(a) * rr * cos);
        for (int s = 0; s < steps; s++)
        {
            float a0 = s * MathF.Tau / steps, a1 = (s + 1) * MathF.Tau / steps, i0 = s % 2 == 0 ? 1f : 0.9f, i1 = s % 2 == 0 ? 0.9f : 1f, half = along / 2f;
            var colour = s % 2 == 0 ? Rgb(206, 205, 216) : Rgb(146, 146, 172);
            b.Quad(P(a1, r * i1, -half), P(a1, r * i1, half), P(a0, r * i0, half), P(a0, r * i0, -half), default, default, default, default, colour);
            foreach (float end in new[] { -half, half })
                b.Tri(P(a0, r * i0, end), P(a1, r * i1, end), P(0f, 0f, end), Vector2.Zero, Vector2.Zero, Vector2.Zero, Rgb(176, 175, 192), new Vector3(cos * end, 0f, sin * end));
        }
    }

    // A crystal like a spear's head, of six faces
    private static void Crystal(MeshBuilder b, Vector3 at, float r, float half, Color light, Color deep)
    {
        for (int i = 0; i < 6; i++)
        {
            float a0 = i * MathF.Tau / 6f, a1 = (i + 1) * MathF.Tau / 6f;
            Vector3 p = at + new Vector3(MathF.Sin(a0) * r, -half * 0.28f, MathF.Cos(a0) * r), q = at + new Vector3(MathF.Sin(a1) * r, -half * 0.28f, MathF.Cos(a1) * r);
            var face = i % 2 == 0 ? light : Mix(light, deep, 0.5f);
            var outward = new Vector3(MathF.Sin((a0 + a1) / 2f), 0.3f, MathF.Cos((a0 + a1) / 2f));
            b.Tri(p, q, at + new Vector3(0f, half, 0f), Vector2.Zero, Vector2.Zero, Vector2.Zero, face, outward);
            b.Tri(q, p, at + new Vector3(0f, -half * 0.8f, 0f), Vector2.Zero, Vector2.Zero, Vector2.Zero, Mix(face, deep, 0.5f), outward);
        }
    }
}
