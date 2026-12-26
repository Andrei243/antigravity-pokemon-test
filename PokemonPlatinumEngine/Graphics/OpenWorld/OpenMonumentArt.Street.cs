using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The street's furniture (2026-12-26; style guide, "Monuments", "The street's furniture"): what stands closest to the
/// player in a town, made again once the picture was sharp enough to show it: round things are round (a normal a corner,
/// <see cref="Mason.Round"/>), a shrub and a bed of flowers are leaves and blossoms cut out of cards, water falls in
/// separate arcs, and a stall's goods are heaped. A few hundred triangles a piece at most.
/// </summary>
internal static partial class OpenMonumentArt
{
    private sealed partial class Mason
    {
        /// <summary>A stream of numbers from nought to one, the same for the same seed.</summary>
        private struct Rolls
        {
            private uint s;
            public Rolls(int seed) => s = (uint)seed * 2654435761u | 1u;
            public float Next()
            {
                s ^= s << 13; s ^= s >> 17; s ^= s << 5;
                return (s >> 8) / 16777216f;
            }
            public float In(float a, float b) => a + (b - a) * Next();
        }

        /// <summary>
        /// A surface of revolution shaded round: rings of (radius, height) from the bottom up, a corner between two
        /// rings eased unless it is sharper than fifty degrees, the art laid once to every <paramref name="per"/> flats
        /// (and back again, so it has no seam) and once up the whole.
        /// </summary>
        private void Round(float cx, float cz, (float R, float Y)[] rings, int sides, Art art, Color tint, int per = 4)
        {
            int n = rings.Length - 1;
            var slope = new float[n];
            var at = new float[n + 1];
            for (int i = 0; i < n; i++)
            {
                float dr = rings[i + 1].R - rings[i].R, dy = rings[i + 1].Y - rings[i].Y;
                slope[i] = MathF.Atan2(-dr, dy);
                at[i + 1] = at[i] + MathF.Sqrt(dr * dr + dy * dy);
            }
            float Eased(int own, int other)
            {
                if (other < 0 || other >= n) return slope[own];
                float by = MathF.IEEERemainder(slope[other] - slope[own], MathF.Tau);
                return MathF.Abs(by) > 0.87f ? slope[own] : slope[own] + by / 2f;
            }
            for (int i = 0; i < n; i++)
            {
                float s0 = Eased(i, i - 1), s1 = Eased(i, i + 1);
                float v0 = art.Y + art.Height * (1f - at[i] / at[n]), v1 = art.Y + art.Height * (1f - at[i + 1] / at[n]);
                for (int k = 0; k < sides; k++)
                {
                    float a0 = MathF.Tau * k / sides, a1 = MathF.Tau * (k + 1) / sides;
                    float U(int side) { float t = (float)(side % (2 * per)) / per; return art.X + art.Width * (t > 1f ? 2f - t : t); }
                    float u0 = U(k), u1 = U(k + 1);
                    Vector3 P(float a, (float R, float Y) q) => new(cx + MathF.Sin(a) * q.R, q.Y, cz + MathF.Cos(a) * q.R);
                    Vector3 N(float a, float s) => new(MathF.Sin(a) * MathF.Cos(s), MathF.Sin(s), MathF.Cos(a) * MathF.Cos(s));
                    var (bl, br, tr, tl) = (P(a0, rings[i]), P(a1, rings[i]), P(a1, rings[i + 1]), P(a0, rings[i + 1]));
                    if (rings[i].R > 0.001f) Mesh.Tri(bl, br, tr, new(u0, v0), new(u1, v0), new(u1, v1), N(a0, s0), N(a1, s0), N(a1, s1), tint, tint, tint);
                    if (rings[i + 1].R > 0.001f) Mesh.Tri(bl, tr, tl, new(u0, v0), new(u1, v1), new(u0, v1), N(a0, s0), N(a1, s1), N(a0, s1), tint, tint, tint);
                }
            }
        }

        /// <summary>A bar bent through points, <paramref name="r"/> thick, of six flats shaded round.</summary>
        private void Bar(Vector3[] points, float r, Art art)
        {
            const int sides = 6;
            Vector3 Along(int i) => Vector3.Normalize(points[Math.Min(i + 1, points.Length - 1)] - points[Math.Max(i - 1, 0)]);
            for (int i = 0; i + 1 < points.Length; i++)
            {
                (Vector3 A, Vector3 B) Frame(Vector3 t)
                {
                    var a = Vector3.Normalize(Vector3.Cross(t, MathF.Abs(t.X) < 0.9f ? Vector3.UnitX : Vector3.UnitY));
                    return (a, Vector3.Cross(t, a));
                }
                var (a0, b0) = Frame(Along(i));
                var (a1, b1) = Frame(Along(i + 1));
                for (int k = 0; k < sides; k++)
                {
                    float x = MathF.Tau * k / sides, y = MathF.Tau * (k + 1) / sides;
                    Vector3 n0 = a0 * MathF.Cos(x) + b0 * MathF.Sin(x), n1 = a0 * MathF.Cos(y) + b0 * MathF.Sin(y);
                    Vector3 m0 = a1 * MathF.Cos(x) + b1 * MathF.Sin(x), m1 = a1 * MathF.Cos(y) + b1 * MathF.Sin(y);
                    Vector2 uv = new(art.X + art.Width / 2f, art.Y + art.Height / 2f);
                    Vector3 p0 = points[i] + n0 * r, p1 = points[i] + n1 * r, q1 = points[i + 1] + m1 * r, q0 = points[i + 1] + m0 * r;
                    Mesh.Tri(p0, p1, q1, uv, uv, uv, n0, n1, m1, White, White, White);
                    Mesh.Tri(p0, q1, q0, uv, uv, uv, n0, m1, m0, White, White, White);
                }
            }
        }

        /// <summary>A card cut out of its art, seen from both sides and lit as <paramref name="light"/> says on both.</summary>
        private void Card(Vector3 middle, Vector3 right, Vector3 up, Art art, Color tint, Vector3 light)
        {
            Vector3 bl = middle - right - up, br = middle + right - up, tr = middle + right + up, tl = middle - right + up;
            Q(bl, br, tr, tl, art, tint, light);
            Mesh.Quad(br, bl, tl, tr, new(art.X + art.Width, art.Y + art.Height), new(art.X, art.Y + art.Height), new(art.X, art.Y), new(art.X + art.Width, art.Y), tint, light);
        }

        /// <summary>A clipped shrub: a round dark heart under tufts of leaves set over it like scales, darker toward its foot.</summary>
        private void Shrub(Vector3 middle, float r, float high, int tufts, int seed)
        {
            var heart = kit.Face("mon.s.heart", 16, 16, c => c.Rect(0, 0, 16, 16, new Color(38, 74, 36, 255)));
            var rings = new (float, float)[7];
            for (int i = 0; i < 7; i++)
            {
                float a = -1.25f + 2.82f * i / 6f;
                rings[i] = (MathF.Max(0f, MathF.Cos(a)) * r * 0.88f, middle.Y + MathF.Sin(a) * high * 0.88f);
            }
            Round(middle.X, middle.Z, rings, 12, heart, White);
            var rolls = new Rolls(seed);
            for (int i = 0; i < tufts; i++)
            {
                float y = 1f - 1.7f * (i + 0.5f) / tufts, a = i * 2.39996f + rolls.In(-0.2f, 0.2f), flat = MathF.Sqrt(MathF.Max(0f, 1f - y * y));
                var n = new Vector3(MathF.Sin(a) * flat, y, MathF.Cos(a) * flat);
                var side = Vector3.Normalize(Vector3.Cross(MathF.Abs(n.Y) > 0.95f ? Vector3.UnitX : Vector3.UnitY, n));
                var up = Vector3.Cross(n, side);
                // Each leans out at its top, and is turned a little about the way it looks
                float lean = rolls.In(0.25f, 0.65f), turn = rolls.In(-0.6f, 0.6f), size = r * rolls.In(0.27f, 0.38f);
                up = Vector3.Normalize(up * MathF.Cos(lean) + n * MathF.Sin(lean));
                var (s, t) = (side * MathF.Cos(turn) + up * MathF.Sin(turn), up * MathF.Cos(turn) - side * MathF.Sin(turn));
                byte shade = (byte)Math.Clamp(178 + 77 * (y * 0.5f + 0.5f) - rolls.In(0f, 34f), 0, 255);
                Card(middle + new Vector3(n.X * r, n.Y * high, n.Z * r) * 0.95f, s * size, t * size, TuftArt(i % 3), new Color(shade, shade, shade, (byte)255), n);
            }
        }

        /// <summary>A bed's flowers over an ellipse of a mound: leaves low, blossoms over them, one colour a drift.</summary>
        private void Flowers(float r, float foot, float rise, int leaves, int blossoms, int seed)
        {
            var rolls = new Rolls(seed);
            float Y(float q) => foot + rise * (1f - q * q);
            for (int i = 0; i < leaves + blossoms; i++)
            {
                bool leaf = i < leaves;
                float q = MathF.Sqrt((i % Math.Max(1, leaf ? leaves : blossoms) + 0.5f) / (leaf ? leaves : blossoms)), a = i * 2.39996f;
                var at = new Vector3(MathF.Sin(a) * q * r, Y(q) + (leaf ? 0.05f : rolls.In(0.13f, 0.22f)), MathF.Cos(a) * q * r);
                // Turned to the sky and a little outward, as a bed's flowers look
                var n = Vector3.Normalize(new Vector3(MathF.Sin(a) * q * 0.7f + rolls.In(-0.35f, 0.35f), leaf ? 0.55f : 1f, MathF.Cos(a) * q * 0.7f + rolls.In(-0.35f, 0.35f)));
                var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitZ, n));
                var up = Vector3.Cross(n, side);
                float size = leaf ? rolls.In(0.16f, 0.24f) : rolls.In(0.085f, 0.125f);
                // The colours in drifts: rings and thirds of the bed
                int drift = ((int)(q * 2.6f) + (int)(a / MathF.Tau * 3f + 100f) % 3 + (rolls.Next() < 0.12f ? 1 : 0)) % 4;
                Card(at, side * size, up * size, leaf ? TuftArt(i % 3) : BlossomArt(drift), White, Vector3.Normalize(n + Vector3.UnitY));
            }
        }

        // ---------------------------------------------------------------- the pieces

        /// <summary>The fountain: a round basin, a bowl on a turned stem with a smaller one over it, and water falling from both lips in arcs.</summary>
        public void Fountain()
        {
            float r = MathF.Min(w, d) / 2f;
            var stone = CarvedStone();
            Round(0, 0, new[] { (r + 0.06f, -0.1f), (r + 0.06f, 0.14f), (r - 0.04f, 0.2f), (r - 0.04f, 0.66f), (r + 0.1f, 0.74f), (r + 0.12f, 0.84f), (r + 0.04f, 0.92f), (r - 0.36f, 0.92f), (r - 0.42f, 0.86f), (r - 0.42f, 0.4f) }, 36, stone, White, 6);
            Disc(0, 0, r - 0.42f, 0.66f, 32, PoolArt(), White);
            Round(0, 0, new[] { (0.95f, 0.6f), (0.9f, 0.85f), (0.55f, 1.0f), (0.36f, 1.35f), (0.33f, 1.75f), (0.46f, 2.05f), (0.42f, 2.15f), (0.9f, 2.3f), (1.6f, 2.55f), (2.0f, 2.82f), (2.06f, 2.92f), (1.98f, 2.96f), (1.86f, 2.88f) }, 28, stone, White, 7);
            Disc(0, 0, 1.88f, 2.89f, 24, PoolArt(), White);
            Round(0, 0, new[] { (0.3f, 2.85f), (0.2f, 3.05f), (0.16f, 3.45f), (0.24f, 3.6f), (0.5f, 3.72f), (0.8f, 3.92f), (0.84f, 4.0f), (0.76f, 4.0f) }, 20, stone, White, 5);
            Disc(0, 0, 0.77f, 3.97f, 16, PoolArt(), White);
            Round(0, 0, new[] { (0.12f, 3.95f), (0.09f, 4.15f), (0.2f, 4.3f), (0.24f, 4.45f), (0.17f, 4.65f), (0.05f, 4.82f), (0f, 4.86f) }, 14, stone, White, 7);
            float land = MathF.Min(r - 0.75f, 2.75f);
            if (land > 2.2f) Arcs(14, 2.04f, 2.93f, land, 0.68f, 0.2f, 0.34f);
            Arcs(8, 0.83f, 3.99f, 1.35f, 2.91f, 0.1f, 0.17f);
        }

        /// <summary>Water leaving a lip in arcs: each two ribbons crossed, wider as it falls, and foam where it lands.</summary>
        private void Arcs(int count, float r0, float y0, float r1, float y1, float w0, float w1)
        {
            const int parts = 6;
            var fall = FallArt();
            var foam = FoamArt();
            for (int i = 0; i < count; i++)
            {
                float a = MathF.Tau * (i + 0.5f) / count;
                var outward = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                var side = new Vector3(outward.Z, 0, -outward.X);
                Vector3 At(float t) => outward * (r0 + (r1 - r0) * t) + new Vector3(0, y0 + 0.05f * MathF.Sin(t * 3f) * (1f - t) - (y0 - y1) * t * t, 0);
                for (int k = 0; k < parts; k++)
                {
                    float t0 = (float)k / parts, t1 = (float)(k + 1) / parts, h0 = w0 + (w1 - w0) * t0, h1 = w0 + (w1 - w0) * t1;
                    Vector3 p0 = At(t0), p1 = At(t1);
                    foreach (bool across in new[] { true, false })
                    {
                        // (The crossed one stands in the arc's own plane, so an arc seen from its side is still water)
                        var way = across ? side : Vector3.Normalize(Vector3.Cross(p1 - p0, side));
                        float share = across ? 1f : 0.45f;
                        var light = Vector3.UnitY; // (lit from above on every side: water is bright in its own shade)
                        Vector3 bl = p1 - way * h1 * share, br = p1 + way * h1 * share, tr = p0 + way * h0 * share, tl = p0 - way * h0 * share;
                        QPart(bl, br, tr, tl, fall, 0f, 1f, t0, t1, White, light);
                        QPart(br, bl, tl, tr, fall, 1f, 0f, t0, t1, White, light);
                    }
                }
                var end = At(1f) + new Vector3(0, 0.015f, 0);
                Q(end - side * w1 * 1.5f + outward * w1 * 1.5f, end + side * w1 * 1.5f + outward * w1 * 1.5f, end + side * w1 * 1.5f - outward * w1 * 1.5f, end - side * w1 * 1.5f - outward * w1 * 1.5f, foam, White, Vector3.UnitY);
            }
        }

        /// <summary>A lamp: a slim iron post with a moulded foot and a ring half way, a curled bracket and a lantern hung from it, its glass lit.</summary>
        public void Lamp()
        {
            var iron = IronArt();
            Round(0, 0, new[] { (0.19f, -0.05f), (0.19f, 0.1f), (0.14f, 0.16f), (0.12f, 0.42f), (0.14f, 0.48f), (0.08f, 0.6f), (0.055f, 0.95f), (0.075f, 1.0f), (0.045f, 1.06f), (0.038f, 3.3f), (0.06f, 3.34f), (0.05f, 3.4f), (0.02f, 3.52f), (0f, 3.6f) }, 10, iron, White, 5);
            Bar(new Vector3[] { new(0, 3.0f, 0), new(0, 3.2f, 0.09f), new(0, 3.38f, 0.24f), new(0, 3.44f, 0.4f), new(0, 3.4f, 0.5f) }, 0.018f, iron);
            Bar(new Vector3[] { new(0, 3.28f, 0.03f), new(0, 3.24f, 0.13f), new(0, 3.3f, 0.19f), new(0, 3.35f, 0.14f) }, 0.011f, iron);
            const float lz = 0.5f;
            Round(0, lz, new[] { (0.2f, 3.24f), (0.17f, 3.29f), (0.07f, 3.37f), (0.03f, 3.43f), (0f, 3.44f) }, 12, iron, White, 6);
            Lathe(0, lz, new[] { (0.105f, 2.88f), (0.16f, 3.24f) }, 6, LampGlassArt(), White);
            Round(0, lz, new[] { (0f, 2.78f), (0.03f, 2.8f), (0.05f, 2.84f), (0.12f, 2.86f), (0.115f, 2.9f) }, 12, iron, White, 6);
        }

        /// <summary>A bench: three slats to sit on and two to lean back against, on two bent iron frames with arms.</summary>
        public void Bench()
        {
            float hw = MathF.Min(1.0f, w / 2f);
            var wood = PlankArt();
            var iron = IronArt();
            for (int i = 0; i < 3; i++)
            {
                float z = -0.17f + i * 0.155f;
                Box(-hw, hw, 0.43f, 0.465f, z - 0.065f, z + 0.065f, wood, wood, wood, White, bottom: true);
            }
            for (int i = 0; i < 2; i++)
            {
                float y = 0.62f + i * 0.17f, z = -0.29f - i * 0.045f;
                Box(-hw, hw, y, y + 0.12f, z - 0.018f, z + 0.018f, wood, wood, wood, White, bottom: true);
            }
            foreach (float x in new[] { -hw + 0.16f, hw - 0.16f })
            {
                Bar(new Vector3[] { new(x, 0, 0.24f), new(x, 0.2f, 0.17f), new(x, 0.41f, 0.2f), new(x, 0.41f, -0.2f), new(x, 0.58f, -0.315f), new(x, 0.93f, -0.405f) }, 0.022f, iron);
                Bar(new Vector3[] { new(x, 0.41f, -0.18f), new(x, 0.2f, -0.17f), new(x, 0, -0.27f) }, 0.022f, iron);
                Bar(new Vector3[] { new(x, 0.41f, 0.2f), new(x, 0.58f, 0.25f), new(x, 0.67f, 0.2f), new(x, 0.68f, -0.28f) }, 0.018f, iron);
            }
        }

        /// <summary>A flower bed: a round stone kerb, earth, and flowers over a low mound.</summary>
        public void FlowerBed()
        {
            float r = MathF.Min(w, d) / 2f;
            Round(0, 0, new[] { (r, -0.1f), (r, 0.36f), (r - 0.05f, 0.44f), (r - 0.24f, 0.44f), (r - 0.29f, 0.38f), (r - 0.29f, 0.2f) }, 28, CarvedStone(), White, 7);
            float inner = r - 0.28f;
            Round(0, 0, new[] { (inner, 0.32f), (inner * 0.7f, 0.5f), (inner * 0.35f, 0.62f), (0f, 0.66f) }, 18, EarthArt(), White, 6);
            int size = (int)(inner * inner * 13f);
            Flowers(inner * 0.96f, 0.33f, 0.33f, Math.Clamp(size, 24, 70), Math.Clamp((int)(size * 1.7f), 40, 120), (int)(r * 100f));
        }

        /// <summary>A planter: a turned terracotta pot with a rolled lip, a clipped shrub in its earth and a few flowers round its foot.</summary>
        public void Planter()
        {
            float r = MathF.Min(MathF.Min(w, d) / 2f, 1.2f);
            var clay = ClayArt();
            Round(0, 0, new[] { (r * 0.62f, -0.1f), (r * 0.64f, 0.02f), (r * 0.72f, 0.06f), (r * 0.76f, 0.2f), (r * 0.9f, 0.46f), (r * 0.92f, 0.5f), (r * 1.0f, 0.52f), (r * 1.02f, 0.6f), (r * 0.98f, 0.66f), (r * 0.86f, 0.66f), (r * 0.84f, 0.5f) }, 24, clay, White, 6);
            Disc(0, 0, r * 0.86f, 0.58f, 16, EarthArt(), White);
            Flowers(r * 0.8f, 0.58f, 0.04f, 10, 18, 77);
            Shrub(new Vector3(0, 0.66f + r * 0.62f, 0), r * 0.66f, r * 0.72f, 64, 31);
        }

        /// <summary>Goods heaped in a crate: balls of three colours in rows, a few on top.</summary>
        private void Produce(float x0, float x1, float y, float z0, float z1, Color[] colours, int seed)
        {
            var rolls = new Rolls(seed + 1);
            var skin = kit.Face("mon.s.skin", 8, 8, c => c.Rect(0, 0, 8, 8, White));
            const float r = 0.075f;
            int nx = Math.Max(1, (int)((x1 - x0) / (r * 2f))), nz = Math.Max(1, (int)((z1 - z0) / (r * 2.6f)));
            var main = colours[(int)(rolls.Next() * colours.Length) % colours.Length];
            for (int layer = 0; layer < 2; layer++)
                for (int i = 0; i < nx - layer; i++)
                    for (int k = 0; k < nz - layer; k++)
                    {
                        if (layer == 1 && rolls.Next() < 0.45f) continue;
                        float x = x0 + (i + 0.5f + layer * 0.5f) * (x1 - x0) / nx + rolls.In(-0.01f, 0.01f), z = z0 + (k + 0.5f + layer * 0.5f) * (z1 - z0) / nz + rolls.In(-0.015f, 0.015f);
                        float low = y + layer * r * 1.2f;
                        var tone = PixelCanvas.Mix(main, colours[(i + k) % colours.Length], rolls.In(0f, 0.35f));
                        // Only what shows over the crate: the ball from its middle up
                        Round(x, z, new[] { (r, low), (r * 0.8f, low + r * 0.6f), (0f, low + r) }, 6, skin, tone, 3);
                    }
        }

        // ---------------------------------------------------------------- the art

        private static float Smooth(float a, float b, float x)
        {
            float t = Math.Clamp((x - a) / (b - a), 0f, 1f);
            return t * t * (3f - 2f * t);
        }

        /// <summary>A tuft of pointed leaves on nothing: some nine leaves round a stem, each with its midrib.</summary>
        private Art TuftArt(int look) => kit.Face($"mon.s.tuft{look}", 48, 48, c =>
        {
            var clear = new Color(58, 104, 46, 0);
            for (int y = 0; y < 48; y++) for (int x = 0; x < 48; x++) c.SetRaw(x, y, clear);
            var rolls = new Rolls(41 + look * 13);
            for (int i = 0; i < 13; i++)
            {
                float a = i < 9 ? MathF.Tau * i / 9f + rolls.In(-0.3f, 0.3f) : rolls.In(0f, MathF.Tau), from = i < 9 ? 9f : 1f;
                float dx = MathF.Cos(a), dy = MathF.Sin(a), length = i < 9 ? rolls.In(12f, 15f) : rolls.In(10f, 13f), wide = rolls.In(3.6f, 4.8f);
                var tone = PixelCanvas.Mix(new Color(48, 94, 40, 255), new Color(118, 166, 72, 255), i < 9 ? rolls.In(0.15f, 0.7f) : rolls.In(0.5f, 1f));
                for (int y = 0; y < 48; y++)
                    for (int x = 0; x < 48; x++)
                    {
                        float px = x - 23.5f, py = y - 23.5f, t = (px * dx + py * dy - from) / length, s = MathF.Abs(-px * dy + py * dx);
                        if (t is < 0f or > 1f) continue;
                        float half = wide * MathF.Sin(MathF.PI * MathF.Pow(t, 0.72f));
                        if (s > half) continue;
                        c.SetRaw(x, y, s < 0.7f ? PixelCanvas.Light1(tone, 0.22f) : PixelCanvas.Shadow(tone, 0.22f * s / MathF.Max(half, 0.1f)));
                    }
            }
        });

        /// <summary>A blossom of five petals with its heart, in one of four colours.</summary>
        private Art BlossomArt(int look) => kit.Face($"mon.s.blossom{look}", 32, 32, c =>
        {
            Color[] petals = { new(226, 52, 62, 255), new(250, 246, 236, 255), new(250, 200, 56, 255), new(206, 96, 196, 255) };
            Color[] hearts = { new(250, 206, 70, 255), new(246, 190, 50, 255), new(190, 96, 30, 255), new(252, 232, 140, 255) };
            var p = petals[look];
            for (int y = 0; y < 32; y++)
                for (int x = 0; x < 32; x++)
                {
                    float px = x - 15.5f, py = y - 15.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    float petal = MathF.Abs(MathF.Cos(a * 2.5f)), edge = 7.5f + 7f * MathF.Sqrt(petal);
                    if (q > edge) { c.SetRaw(x, y, new Color(p.R, p.G, p.B, (byte)0)); continue; }
                    c.SetRaw(x, y, q < 4f ? hearts[look] : PixelCanvas.Mix(PixelCanvas.Shadow(p, 0.32f), p, Smooth(3.5f, 11f, q) * (0.55f + 0.45f * petal)));
                }
        });

        /// <summary>Pale limestone, dressed: soft clouds of tone, a few pits, grime gathered low.</summary>
        private Art CarvedStone() => kit.Face("mon.s.carved", 96, 64, c =>
        {
            var rolls = new Rolls(5);
            var blots = new List<(float X, float Y, float R, float K)>();
            for (int i = 0; i < 46; i++) blots.Add((rolls.In(0, 96), rolls.In(0, 64), rolls.In(5, 16), rolls.In(-1f, 1f)));
            for (int y = 0; y < 64; y++)
                for (int x = 0; x < 96; x++)
                {
                    float k = 0f;
                    foreach (var b in blots) { float q = 1f - ((x - b.X) * (x - b.X) + (y - b.Y) * (y - b.Y)) / (b.R * b.R); if (q > 0f) k += b.K * q * q; }
                    var tone = PixelCanvas.Mix(Stone, k > 0 ? StoneLight : StoneShade, Math.Clamp(MathF.Abs(k) * 0.42f, 0f, 0.6f));
                    c.SetRaw(x, y, PixelCanvas.Mix(tone, StoneShade, Smooth(40f, 64f, y) * 0.35f + (rolls.Next() < 0.02f ? 0.4f : 0f)));
                }
        });

        /// <summary>Terracotta: warm clay with the turner's rings and a bloom of lime.</summary>
        private Art ClayArt() => kit.Face("mon.s.clay", 64, 64, c =>
        {
            var rolls = new Rolls(9);
            for (int y = 0; y < 64; y++)
            {
                float ring = rolls.In(-0.08f, 0.08f);
                for (int x = 0; x < 64; x++)
                {
                    float bloom = Smooth(0.35f, 1f, MathF.Sin(x * 0.17f + y * 0.05f) * 0.5f + MathF.Sin(y * 0.13f + x * 0.06f + 2f) * 0.5f);
                    var tone = PixelCanvas.Mix(Terracotta, TerracottaDark, 0.22f + ring + 0.25f * Smooth(44f, 64f, y));
                    c.SetRaw(x, y, PixelCanvas.Mix(tone, new Color(226, 176, 144, 255), bloom * 0.35f));
                }
            }
        });

        private Art EarthArt() => kit.Face("mon.s.earth", 32, 32, c =>
        {
            var rolls = new Rolls(21);
            for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) c.SetRaw(x, y, PixelCanvas.Mix(new Color(74, 52, 38, 255), new Color(112, 84, 60, 255), rolls.Next() * rolls.Next()));
        });

        /// <summary>A plank along the art's width: grain that wanders, worn pale at its edges.</summary>
        private Art PlankArt() => kit.Face("mon.s.plank", 96, 12, c =>
        {
            for (int y = 0; y < 12; y++)
                for (int x = 0; x < 96; x++)
                {
                    float grain = MathF.Sin((y + 1.4f * MathF.Sin(x * 0.07f)) * 2.1f) * 0.5f + 0.5f;
                    var tone = PixelCanvas.Mix(new Color(164, 110, 66, 255), new Color(118, 74, 44, 255), grain * 0.6f);
                    c.SetRaw(x, y, y is 0 or 11 ? PixelCanvas.Light1(tone, 0.18f) : tone);
                }
        });

        /// <summary>Still water in a bowl: clear blue, deeper to its middle, with bright rings broken by the falls.</summary>
        private Art PoolArt() => kit.Face("mon.s.pool", 96, 96, c =>
        {
            for (int y = 0; y < 96; y++)
                for (int x = 0; x < 96; x++)
                {
                    float px = (x - 47.5f) / 47.5f, py = (y - 47.5f) / 47.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    var tone = PixelCanvas.Mix(new Color(52, 122, 158, 255), new Color(112, 184, 204, 255), Smooth(0.1f, 1f, q));
                    float wave = MathF.Sin(q * 38f + MathF.Sin(a * 7f) * 1.3f) * MathF.Sin(a * 14f + q * 9f);
                    c.SetRaw(x, y, PixelCanvas.Mix(tone, new Color(226, 244, 248, 255), Smooth(0.45f, 0.95f, wave) * 0.7f));
                }
        });

        /// <summary>Falling water: a clear strand at the lip breaking into threads and drops lower down.</summary>
        private Art FallArt() => kit.Face("mon.s.fall", 24, 96, c =>
        {
            for (int y = 0; y < 96; y++)
                for (int x = 0; x < 24; x++)
                {
                    float t = y / 95f, px = (x - 11.5f) / 12f;
                    // Threads that part and join as they fall, each running out at a height of its own
                    float thread = MathF.Sin(x * 1.05f + MathF.Sin(y * 0.055f + 0.6f) * 1.1f) * 0.5f + 0.5f;
                    float ends = 0.72f + 0.28f * (MathF.Sin(MathF.Floor(x / 3f) * 12.9898f) * 0.5f + 0.5f);
                    bool wet = MathF.Abs(px) < 0.94f - 0.06f * thread && (t < 0.22f || thread > 0.75f * Smooth(0.2f, 0.95f, t) + 0.12f * MathF.Abs(px)) && t < ends + 0.1f;
                    var tone = PixelCanvas.Mix(new Color(176, 220, 236, 255), new Color(250, 254, 255, 255), Math.Clamp(thread * 0.75f + t * 0.4f, 0f, 1f));
                    c.SetRaw(x, y, wet ? tone : new Color((byte)200, (byte)230, (byte)240, (byte)0));
                }
        });

        private Art FoamArt() => kit.Face("mon.s.foam", 32, 32, c =>
        {
            var rolls = new Rolls(3);
            for (int y = 0; y < 32; y++)
                for (int x = 0; x < 32; x++)
                {
                    float px = (x - 15.5f) / 15.5f, py = (y - 15.5f) / 15.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    bool on = q < 0.5f + 0.2f * MathF.Sin(a * 5f) + rolls.In(-0.08f, 0.08f) || MathF.Abs(q - 0.85f - 0.05f * MathF.Sin(a * 3f)) < 0.05f;
                    c.SetRaw(x, y, new Color((byte)240, (byte)250, (byte)252, on ? (byte)255 : (byte)0));
                }
        });
    }
}
