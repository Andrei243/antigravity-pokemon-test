using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The towns' own landmarks (style guide, "Open world", "Landmarks"): one thing in each town that no other has, seen over
/// its roofs or met in its square. All ours. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- shapes

        /// <summary>A round bar from one point to another.</summary>
        private void Rod(Vector3 a, Vector3 b, float r0, float r1, int sides, Art art, Color tint, bool capped = false)
        {
            var way = Vector3.Normalize(b - a);
            var u = Vector3.Normalize(Vector3.Cross(way, MathF.Abs(way.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY)); var v = Vector3.Cross(way, u);
            Vector3 N(int i) { float q = MathF.Tau * i / sides; return u * MathF.Cos(q) + v * MathF.Sin(q); }
            for (int i = 0; i < sides; i++)
            {
                Vector3 n0 = N(i), n1 = N(i + 1); float t0 = MathF.Abs(1f - 2f * i / sides), t1 = MathF.Abs(1f - 2f * (i + 1) / sides);
                Vector2 T(float s, float t) => new(art.X + 0.5f + (art.Width - 1) * s, art.Y + 0.5f + (art.Height - 1) * t);
                Mesh.Tri(a + n0 * r0, a + n1 * r0, b + n1 * r1, T(t0, 1), T(t1, 1), T(t1, 0), n0, n1, n1, tint, tint, tint);
                Mesh.Tri(a + n0 * r0, b + n1 * r1, b + n0 * r1, T(t0, 1), T(t1, 0), T(t0, 0), n0, n1, n0, tint, tint, tint);
                if (!capped) continue;
                Mesh.Tri(b, b + n0 * r1, b + n1 * r1, T(.5f, .5f), T(t0, 0), T(t1, 0), way, way, way, tint, tint, tint);
                Mesh.Tri(a, a + n1 * r0, a + n0 * r0, T(.5f, .5f), T(t1, 1), T(t0, 1), -way, -way, -way, tint, tint, tint);
            }
        }

        /// <summary>A swelling body along a line of points, each with its radius: a limb, a trunk, a horn.</summary>
        private void Limb((Vector3 P, float R)[] line, int sides, Art art, Color tint)
        {
            for (int i = 0; i + 1 < line.Length; i++) { Rod(line[i].P, line[i + 1].P, line[i].R, line[i + 1].R, sides, art, tint); if (i > 0) Orb(line[i].P, new Vector3(line[i].R), 8, 5, art, tint); }
            Orb(line[^1].P, new Vector3(line[^1].R), 10, 6, art, tint);
            Orb(line[0].P, new Vector3(line[0].R), 10, 6, art, tint);
        }

        /// <summary>An egg of any proportions, its art wrapped round it.</summary>
        private void Orb(Vector3 c, Vector3 r, int around, int rings, Art art, Color tint)
        {
            Vector3 D(int i, int k) { float b = MathF.PI * i / rings, a = MathF.Tau * k / around; return new(MathF.Sin(a) * MathF.Sin(b), MathF.Cos(b), MathF.Cos(a) * MathF.Sin(b)); }
            Vector2 T(int i, int k) => new(art.X + 0.5f + (art.Width - 1) * (1f - MathF.Abs(1f - 2f * k / around)), art.Y + 0.5f + (art.Height - 1) * (float)i / rings);
            Vector3 N(Vector3 q) => Vector3.Normalize(new Vector3(q.X / r.X, q.Y / r.Y, q.Z / r.Z));
            for (int i = 0; i < rings; i++)
                for (int k = 0; k < around; k++)
                {
                    Vector3 p0 = D(i, k), p1 = D(i + 1, k), p2 = D(i + 1, k + 1), p3 = D(i, k + 1);
                    if (i + 1 < rings) Mesh.Tri(c + p0 * r, c + p1 * r, c + p2 * r, T(i, k), T(i + 1, k), T(i + 1, k + 1), N(p0), N(p1), N(p2), tint, tint, tint);
                    if (i > 0) Mesh.Tri(c + p0 * r, c + p2 * r, c + p3 * r, T(i, k), T(i + 1, k + 1), T(i, k + 1), N(p0), N(p2), N(p3), tint, tint, tint);
                    else if (i + 1 >= rings) continue;
                }
        }

        /// <summary>A square shaft with its corners broken, its four faces the art's.</summary>
        private void Shaft(float half, float y0, float y1, Art face, Color tint, float half1 = -1f)
        {
            if (half1 < 0f) half1 = half;
            for (int i = 0; i < 4; i++)
            {
                float a = MathF.PI / 2 * i; var n = new Vector3(MathF.Sin(a), 0, MathF.Cos(a)); var s = new Vector3(n.Z, 0, -n.X);
                var tilt = Vector3.Normalize(n + Vector3.UnitY * ((half - half1) / MathF.Max(0.01f, y1 - y0)));
                Q((n - s) * half + Vector3.UnitY * y0, (n + s) * half + Vector3.UnitY * y0, (n + s) * half1 + Vector3.UnitY * y1, (n - s) * half1 + Vector3.UnitY * y1, face, tint, tilt);
            }
        }

        /// <summary>A course round a square shaft: a slab with soft edges.</summary>
        private void Course(float half, float y0, float y1, Art art, Color tint) => Pillow(-half, half, y0, y1, -half, half, MathF.Min(0.08f, (y1 - y0) * 0.45f), art, tint);

        private Spot Side(int i, float half)
        {
            float a = MathF.PI / 2 * i; var n = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
            return new Spot(n * half, new Vector3(n.Z, 0, -n.X), n, Vector3.UnitY);
        }

        /// <summary>A bell hung from a beam.</summary>
        private void Bell(float x, float y, float z, float r)
        {
            var bronze = Sheen(Hue(176, 132, 62));
            Round(x, z, new[] { (r * 1.02f, y - r * 1.5f), (r * 0.98f, y - r * 1.42f), (r * 0.74f, y - r * 1.05f), (r * 0.62f, y - r * 0.6f), (r * 0.5f, y - r * 0.18f), (r * 0.26f, y), (0f, y + 0.02f) }, 16, bronze, White, 8);
            Ball(x, y - r * 1.45f, z, r * 0.18f, Hue(74, 66, 58));
            Rod(new(x, y, z), new(x, y + r * 0.5f, z), 0.05f, 0.05f, 6, bronze, White);
        }

        /// <summary>Four clock faces on a square stage.</summary>
        private void Dials(float half, float y, float r, Art dial, Art rim)
        {
            for (int i = 0; i < 4; i++) { var s = Side(i, half); Stud(s, 0, y, r + 0.16f, 0f, 0.14f, rim); Stud(s, 0, y, r, 0f, 0.18f, dial, picture: true); }
        }

        private Art Bricks(Color tone) => Lay("land.bricks." + Hex(tone), 256, 256, (x, y) =>
        {
            int row = y / 16, col = (x + row % 2 * 16) / 32; float ex = (x + row % 2 * 16) % 32, ey = y % 16;
            if (ex < 2 || ey < 2) return Tint(Hue(196, 184, 166), 0.86f + 0.14f * Haze(x, y, 7, 37, 37, 201));
            return Tint(tone, 0.8f + 0.34f * Dice(col % 8, row, 202) + 0.12f * (Haze(x, y, 6, 43, 43, 203) - 0.5f) + (ey < 4 ? 0.06f : ey > 13 ? -0.06f : 0f));
        });

        private Art Limed(Color tone) => Lay("land.lime." + Hex(tone), 128, 256, (x, y) => Tint(tone, 0.95f + 0.09f * (Haze(x, y, 24, 6, 11, 205) - 0.5f) + 0.05f * (Haze(x, y, 5, 26, 52, 206) - 0.5f) - (y > 200 ? 0.16f * (y - 200) / 56f * Haze(x, y, 12, 11, 22, 207) : 0f)));

        private Art ClockFace(bool roman, bool hands = true) => Lay("land.dial" + roman + (hands ? "" : ".bare"), 160, 160, (x, y) =>
        {
            float fx = x - 79.5f, fy = y - 79.5f, q = MathF.Sqrt(fx * fx + fy * fy), a = MathF.Atan2(fx, -fy); if (a < 0) a += MathF.Tau;
            Color face = new((byte)250, (byte)244, (byte)226, ArtSheet.PublicLight), ink = Hue(46, 40, 44);
            if (q > 76) return Hue(186, 148, 72);
            float hour = MathF.Abs(MathF.IEEERemainder(a, MathF.Tau / 12)) * q, minute = MathF.Abs(MathF.IEEERemainder(a, MathF.Tau / 60)) * q;
            if (q is > 54 and < 70 && hour < (MathF.Abs(MathF.IEEERemainder(a, MathF.PI / 2)) < 0.1f ? 4f : 2.4f)) return ink;
            if (q is > 71 and < 74.5f && minute < 1.2f) return ink;
            // The hands at ten past ten, as every clock in a shop window
            bool Hand(float at, float reach, float wide) { float c = MathF.Cos(a - at) * q, s = MathF.Abs(MathF.Sin(a - at)) * q; return c > -10 && c < reach && s < wide * (1f - 0.6f * MathF.Max(0, c) / reach); }
            if (q < 6 || hands && (Hand(5.32f, 40, 4.6f) || Hand(1.05f, 62, 3.6f))) return ink;
            return face;
        });

        // ---------------------------------------------------------------- the landmarks

        /// <summary>A whitewashed belfry of Paldea's: a tall lime-washed shaft, an open stage with its bells, a little dome of blue tiles.</summary>
        public void BellTower()
        {
            float half = MathF.Min(w, d) / 2f - 0.35f, stage = h * 0.62f, open = h * 0.2f;
            Art lime = Limed(Hue(246, 240, 226)), stone = Slab(Hue(206, 188, 156)), blue = Sheen(Hue(44, 92, 150)), gilt = Sheen(Hue(222, 184, 88));
            Course(half + 0.3f, -0.5f, 0.7f, stone, White);
            Shaft(half, 0.6f, stage, lime, White);
            for (int i = 0; i < 4; i++)
            {
                var s = Side(i, half);
                foreach (float x in new[] { -half + 0.02f, half - 0.42f }) for (int k = 0; 0.7f + k * 0.62f < stage - 0.5f; k++) On(s, k % 2 == 0 ? x : x + (x < 0 ? 0 : 0.12f), (k % 2 == 0 ? x + 0.4f : x + (x < 0 ? 0.28f : 0.4f)), 0.72f + k * 0.62f, 1.26f + k * 0.62f, 0f, 0.05f, stone, White);
                if (i != 0) ArchedLight(s, 0.3f, stage * 0.5f, stage * 0.5f + 0.9f, LitGlass(), stone, White, 0.14f);
            }
            var front = Side(0, half);
            ArchedLight(front, 0.62f, 0.1f, 1.7f, Grain(Hue(104, 66, 42)), stone, White, 0.24f);
            ArchedLight(front, 0.3f, stage * 0.46f, stage * 0.46f + 0.9f, LitGlass(), stone, White, 0.14f);
            Stud(front, 0, stage - 1.35f, 0.85f, 0f, 0.12f, stone); Stud(front, 0, stage - 1.35f, 0.72f, 0f, 0.16f, ClockFace(true), picture: true);
            Course(half + 0.28f, stage - 0.05f, stage + 0.28f, stone, White);
            // The open stage: four piers, an arch between each two, three bells
            float y1 = stage + open;
            foreach (float x in new[] { -1f, 1f }) foreach (float z in new[] { -1f, 1f }) { float px = x * (half - 0.32f), pz = z * (half - 0.32f); Pillow(px - 0.32f, px + 0.32f, stage + 0.2f, y1 + 0.1f, pz - 0.32f, pz + 0.32f, 0.04f, lime, White); }
            for (int i = 0; i < 4; i++)
            {
                var s = Side(i, half - 0.02f); float q = half - 0.64f;
                for (int k = 0; k < 10; k++)
                {
                    float a0 = MathF.PI * k / 10, a1 = MathF.PI * (k + 1) / 10, ys = y1 - q * 0.92f;
                    Vector3 P(float a, float o) => s[MathF.Cos(a) * q, ys + MathF.Sin(a) * q * 0.8f, o];
                    Q(P(a1, 0), P(a0, 0), s[MathF.Cos(a0) * q, y1 + 0.05f, 0], s[MathF.Cos(a1) * q, y1 + 0.05f, 0], lime, White, s.Out);
                    Q(P(a0, 0), P(a1, 0), P(a1, -0.5f), P(a0, -0.5f), lime, Dim(0.75f), -s.Rise);
                }
            }
            Rod(new(-half + 0.3f, y1 - 0.35f, 0), new(half - 0.3f, y1 - 0.35f, 0), 0.09f, 0.09f, 6, Grain(Hue(94, 64, 44)), White);
            Bell(0, y1 - 0.45f, 0, 0.55f); Bell(-half * 0.52f, y1 - 0.4f, 0, 0.32f); Bell(half * 0.52f, y1 - 0.4f, 0, 0.32f);
            Course(half + 0.34f, y1, y1 + 0.34f, stone, White);
            float dome = half * 0.92f, dy = y1 + 0.34f;
            Round(0, 0, new[] { (dome, dy), (dome, dy + 0.4f) }, 8, lime, White, 4);
            var rings = new (float, float)[9]; for (int i = 0; i < 9; i++) { float a = MathF.PI / 2 * i / 8; rings[i] = (MathF.Cos(a) * dome * 1.04f + 0.02f, dy + 0.4f + MathF.Sin(a) * dome * 0.95f); }
            Round(0, 0, rings, 16, blue, White, 4);
            for (int i = 0; i < 8; i++) { float a = MathF.Tau * i / 8; for (int k = 0; k < 8; k++) Rod(new(MathF.Sin(a) * rings[k].Item1, rings[k].Item2, MathF.Cos(a) * rings[k].Item1), new(MathF.Sin(a) * rings[k + 1].Item1, rings[k + 1].Item2, MathF.Cos(a) * rings[k + 1].Item1), 0.05f, 0.05f, 5, Sheen(Hue(238, 232, 214)), White); }
            Finial(0, dy + 0.3f + dome * 0.95f, 0, 0.9f);
        }

        /// <summary>Cortondo's olive: as big as a cottage, rolled up on to a cradle of oak beams, a wreath of leaves over it.</summary>
        public void GreatOlive()
        {
            float r = MathF.Min(w, d) / 2f - 0.4f;
            Art skin = Lay("land.olive", 256, 128, (x, y) => { float f = Haze(x, y, 30, 9, 5, 211), s = Haze(x, y, 4, 64, 32, 212); var c = Tint(Hue(122, 146, 44), 0.86f + 0.3f * f + (s > 0.8f ? 0.12f : 0f)); return new Color(c.R, c.G, c.B, ArtSheet.Sheen); });
            Art oak = Grain(Hue(134, 94, 56)), stone = Slab(Hue(198, 184, 156)), leaf = LeafArt();
            Round(0, 0, new[] { (r + 0.35f, -0.4f), (r + 0.35f, 0.3f), (r + 0.2f, 0.42f), (0f, 0.42f) }, 24, stone, White, 6);
            float cy = 0.42f + r * 0.92f;
            foreach (float a in new[] { 0.7f, 2.44f, 3.84f, 5.58f })
            {
                var o = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                Beam(o * (r * 1.02f) + Vector3.UnitY * 0.4f, o * (r * 0.9f) + Vector3.UnitY * (cy - r * 0.18f), 0.13f, oak, White);
                Beam(o * (r * 0.25f) + Vector3.UnitY * 0.5f, o * (r * 1.02f) + Vector3.UnitY * 0.72f, 0.12f, oak, White);
            }
            Orb(new(0, cy, 0), new(r * 0.94f, r * 0.8f, r * 0.8f), 28, 16, skin, White);
            // The hole its stone left, stuffed with red pepper
            Stud(new Spot(new Vector3(r * 0.9f, cy, 0), -Vector3.UnitZ, Vector3.UnitX, Vector3.UnitY), 0, 0, r * 0.26f, -0.1f, 0.08f, Sheen(Hue(206, 58, 40)));
            // Its stalk and leaves
            Limb(new[] { (new Vector3(-r * 0.88f, cy + 0.05f, 0), 0.12f), (new Vector3(-r * 1.0f, cy + r * 0.45f, 0.1f), 0.09f), (new Vector3(-r * 0.8f, cy + r * 0.95f, 0.2f), 0.06f) }, 7, Grain(Hue(112, 92, 58)), White);
            for (int i = 0; i < 7; i++) Blade(new Vector3(-r * 0.95f + i * 0.05f, cy + r * (0.3f + 0.1f * i), 0.1f), i * 1.9f, 1.1f, 0.5f, 0.24f, leaf, White);
            Lettered(new Spot(new Vector3(0, 0, r + 0.33f), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY), "CORTONDO", 0f, -0.02f, 0.34f, r * 1.4f, Grain(Hue(96, 64, 40)), 0.05f);
        }

        /// <summary>Artazon's sculpture: a sunflower of iron and coloured glass looking up over the roofs, two little ones beside it.</summary>
        public void SunflowerStatue()
        {
            Art green = Sheen(Hue(66, 128, 74)), stone = Slab(Hue(224, 214, 194)), seeds = Lay("land.seeds", 128, 128, (x, y) =>
            {
                float fx = x - 63.5f, fy = y - 63.5f, q = MathF.Sqrt(fx * fx + fy * fy), a = MathF.Atan2(fy, fx); float s = MathF.Sin(a * 13 + q * 0.42f) * MathF.Sin(a * 21 - q * 0.33f);
                var c = Tint(Hue(122, 74, 36), 0.8f + 0.5f * MathF.Max(0f, s) + 0.2f * q / 64f); return new Color(c.R, c.G, c.B, ArtSheet.Sheen);
            });
            float r = MathF.Min(w, d) / 2f;
            Round(0, 0, new[] { (r, -0.4f), (r, 0.45f), (r - 0.12f, 0.55f), (r - 0.5f, 0.55f), (r - 0.55f, 0.95f), (0f, 0.95f) }, 28, stone, White, 7);
            void Flower(Vector3 foot, float high, float head, float yaw, float nod)
            {
                var out_ = new Vector3(MathF.Sin(yaw), 0, MathF.Cos(yaw));
                Vector3 mid = foot + Vector3.UnitY * high * 0.55f - out_ * high * 0.06f, neck = foot + Vector3.UnitY * high;
                Limb(new[] { (foot, head * 0.13f), (mid, head * 0.11f), (neck, head * 0.09f) }, 10, green, White);
                foreach (var (t, a) in new[] { (0.3f, 1.3f), (0.42f, -1.5f), (0.6f, 0.9f) }) Blade(Vector3.Lerp(foot, neck, t), yaw + a, head * 1.15f, head * 0.4f, head * 0.34f, green, White);
                var face = Vector3.Normalize(out_ * MathF.Cos(nod) + Vector3.UnitY * MathF.Sin(nod)); var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, face));
                var s = new Spot(neck + face * head * 0.18f, side, face, Vector3.Cross(face, side));
                for (int ring = 0; ring < 2; ring++)
                    for (int i = 0; i < 16; i++)
                    {
                        float a = MathF.Tau * (i + ring * 0.5f) / 16, q0 = head * 0.42f, q1 = head * (ring == 0 ? 1.08f : 0.94f), wide = head * 0.17f, o = ring * 0.07f * head;
                        var dir = s.Right * MathF.Cos(a) + s.Rise * MathF.Sin(a); var lat = Vector3.Cross(s.Out, dir);
                        Vector3 b0 = s.At + dir * q0 + s.Out * o, tip = s.At + dir * q1 + s.Out * (o - head * 0.1f), m = s.At + dir * (q0 + q1) * 0.52f + s.Out * (o + head * 0.05f);
                        var glass = Sheen((i + ring) % 3 == 0 ? Hue(246, 158, 36) : Hue(252, 200, 48));
                        Vector2 T(float u, float v) => new(glass.X + glass.Width * (0.1f + 0.8f * u), glass.Y + glass.Height * (0.1f + 0.8f * v));
                        foreach (float e in new[] { -1f, 1f })
                        {
                            Vector3 p0 = b0 + lat * e * wide * 0.5f, p1 = m + lat * e * wide - s.Out * head * 0.04f; var n = Vector3.Normalize(s.Out + lat * e * 0.45f);
                            void Two(Vector3 A, Vector3 B, Vector3 C) { bool turn = Vector3.Dot(Vector3.Cross(B - A, C - A), n) < 0; if (turn) (B, C) = (C, B); Mesh.Tri(A, B, C, T(0, 0), T(1, 0), T(1, 1), n, n, n, White, White, White); Mesh.Tri(A, C, B, T(0, 0), T(1, 1), T(1, 0), -n, -n, -n, Dim(0.8f), Dim(0.8f), Dim(0.8f)); }
                            Two(b0, p0, p1); Two(b0, p1, m); Two(m, p1, tip);
                        }
                    }
                Stud(s, 0, 0, head * 0.5f, -head * 0.14f, head * 0.16f, seeds, picture: true);
                Stud(s, 0, 0, head * 0.56f, -head * 0.16f, head * 0.08f, green);
            }
            Flower(new(0, 0.9f, 0), h * 0.66f, h * 0.2f, 0f, 0.45f);
            Flower(new(-r * 0.5f, 0.9f, 0.3f), h * 0.36f, h * 0.11f, -0.6f, 0.3f);
            Flower(new(r * 0.5f, 0.9f, 0.4f), h * 0.28f, h * 0.1f, 0.5f, 0.35f);
        }

        /// <summary>Levincia's signal tower: a white mast in three legs with screens and rings of light that burn all night.</summary>
        public void SignalTower()
        {
            float r = MathF.Min(w, d) / 2f - 0.3f, top = h * 0.8f;
            Art white = Sheen(Hue(238, 240, 246)), dark = Sheen(Hue(52, 56, 78)), stone = Slab(Hue(188, 190, 200));
            Round(0, 0, new[] { (r + 0.2f, -0.4f), (r + 0.2f, 0.35f), (r, 0.5f), (0f, 0.5f) }, 24, stone, White, 6);
            for (int i = 0; i < 3; i++)
            {
                float a = MathF.Tau * i / 3 + MathF.PI / 3; var o = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                Limb(new[] { (o * r * 0.86f + Vector3.UnitY * 0.4f, 0.3f), (o * r * 0.44f + Vector3.UnitY * h * 0.3f, 0.24f), (o * 0.34f + Vector3.UnitY * h * 0.62f, 0.2f), (o * 0.12f + Vector3.UnitY * top, 0.14f) }, 12, white, White);
            }
            Rod(new(0, 0.4f, 0), new(0, top, 0), 0.36f, 0.22f, 12, dark, White);
            Rod(new(0, top, 0), new(0, h, 0), 0.12f, 0.03f, 8, white, White);
            Orb(new(0, h, 0), new(0.18f), 10, 6, GlowEnamel(Hue(255, 92, 92)), White);
            Color[] lights = { Hue(88, 226, 255), Hue(255, 222, 74), Hue(255, 118, 206), Hue(120, 255, 176) };
            for (int i = 0; i < 4; i++)
            {
                float y = h * (0.3f + 0.13f * i), q = r * (0.92f - 0.17f * i);
                Round(0, 0, new[] { (q - 0.16f, y - 0.02f), (q, y - 0.08f), (q + 0.06f, y + 0.06f), (q, y + 0.2f), (q - 0.16f, y + 0.14f), (q - 0.16f, y - 0.02f) }, 28, GlowEnamel(lights[i]), White, 7);
                for (int k = 0; k < 6; k++) { float a = MathF.Tau * k / 6; var o = new Vector3(MathF.Sin(a), 0, MathF.Cos(a)); Rod(new Vector3(0, y + 0.06f, 0) + o * 0.2f, new Vector3(0, y + 0.06f, 0) + o * (q - 0.1f), 0.035f, 0.035f, 5, white, White); }
            }
            // Three screens at its foot
            for (int i = 0; i < 3; i++)
            {
                float a = MathF.Tau * i / 3; var o = new Vector3(MathF.Sin(a), 0, MathF.Cos(a)); var s = new Spot(o * r * 0.62f, new Vector3(o.Z, 0, -o.X), o, Vector3.UnitY);
                On(s, -1.25f, 1.25f, 1.7f, 3.5f, -0.1f, 0.12f, dark, White);
                Q(s[-1.15f, 1.8f, 0.14f], s[1.15f, 1.8f, 0.14f], s[1.15f, 3.4f, 0.14f], s[-1.15f, 3.4f, 0.14f], StreamArt(i), White, s.Out);
                foreach (float x in new[] { -0.8f, 0.8f }) Rod(s[x, 0.4f, 0], s[x, 1.8f, 0], 0.07f, 0.07f, 6, dark, White);
            }
        }

        /// <summary>What a screen shows: our own drawings of a bolt, a wave and a face of two dots on bands of colour.</summary>
        private Art StreamArt(int kind) => Lay("land.stream" + kind, 184, 128, (x, y) =>
        {
            float t = (x + y * 0.7f) / 270f; Color a = kind == 0 ? Hue(60, 40, 140) : kind == 1 ? Hue(18, 96, 150) : Hue(206, 60, 130), b = kind == 0 ? Hue(230, 80, 180) : kind == 1 ? Hue(70, 226, 214) : Hue(255, 196, 70);
            var c = PixelCanvas.Mix(a, b, t); float fx = x - 92, fy = y - 56;
            if (kind == 0) { bool up = fy < 6 && fy > -40 && fx > -fy * 0.45f - 16 && fx < -fy * 0.45f + 10, dn = fy >= -6 && fy < 44 && fx > -fy * 0.45f - 4 && fx < -fy * 0.45f + 20 - fy * 0.35f; if (up || dn) c = Hue(255, 236, 90); }
            if (kind == 1 && MathF.Abs(fy - MathF.Sin(x * 0.09f) * 18) < 5 + 3 * MathF.Sin(x * 0.03f)) c = Hue(250, 252, 255);
            if (kind == 2) { float q = MathF.Sqrt(fx * fx + fy * fy); if (q < 42) c = Hue(255, 244, 214); foreach (float s in new[] { -15f, 15f }) if ((fx - s) * (fx - s) + (fy + 6) * (fy + 6) * 0.5f < 30) c = Hue(50, 40, 60); if (q is > 18 and < 23 && fy > 8) c = Hue(50, 40, 60); }
            if (y > 106) c = x % 46 < 34 && y is > 111 and < 119 ? Hue(255, 255, 255) : Dim(a, 0.6f);
            return new Color(c.R, c.G, c.B, ArtSheet.PublicLight);
        });

        /// <summary>Cascarrafa's stair of basins: water let down from a tall jar through three shells of stone into a pool.</summary>
        public void WaterStair()
        {
            float r = MathF.Min(w, d) / 2f - 0.1f;
            Art stone = Slab(Hue(226, 206, 170)), tile = Lay("land.zellige", 128, 64, (x, y) => { int cx = x / 16, cy = y / 16; float fx = MathF.Abs(x % 16 - 7.5f), fy = MathF.Abs(y % 16 - 7.5f); bool star = fx + fy < 7f; var c = star ? (cx + cy) % 2 == 0 ? Hue(28, 106, 160) : Hue(40, 156, 160) : (cx + cy) % 2 == 0 ? Hue(246, 240, 222) : Hue(232, 190, 92); return new Color(c.R, c.G, c.B, ArtSheet.Sheen); }), pool = PoolArt();
            Round(0, 0, new[] { (r, -0.4f), (r, 0.2f), (r - 0.06f, 0.25f), (r - 0.06f, 0.72f) }, 32, tile, White, 2);
            Round(0, 0, new[] { (r - 0.06f, 0.72f), (r + 0.06f, 0.78f), (r + 0.06f, 0.9f), (r - 0.42f, 0.9f), (r - 0.42f, 0.5f) }, 32, stone, White, 8);
            Disc(0, 0, r - 0.4f, 0.68f, 32, pool, White);
            float[] at = { h * 0.26f, h * 0.45f, h * 0.62f }, wide = { r * 0.68f, r * 0.47f, r * 0.29f };
            Round(0, 0, new[] { (0.8f, 0.5f), (0.6f, 0.9f), (0.5f, h * 0.62f), (0.3f, h * 0.64f) }, 14, tile, White, 2);
            for (int i = 0; i < 3; i++)
            {
                Round(0, 0, new[] { (0.5f, at[i] - 0.55f), (wide[i] * 0.55f, at[i] - 0.4f), (wide[i] * 0.9f, at[i] - 0.14f), (wide[i], at[i] + 0.06f), (wide[i] - 0.06f, at[i] + 0.14f), (wide[i] - 0.2f, at[i] + 0.06f), (0f, at[i]) }, 28, stone, White, 7);
                Disc(0, 0, wide[i] - 0.18f, at[i] + 0.07f, 24, pool, White);
                float below = i == 0 ? 0.7f : at[i - 1] + 0.1f, reach = i == 0 ? MathF.Min(r - 0.8f, wide[0] + 0.85f) : MathF.Min(wide[i - 1] - 0.3f, wide[i] + 0.5f);
                Arcs(12 - i * 3, wide[i] - 0.02f, at[i] + 0.12f, reach, below, 0.2f, 0.34f);
            }
            Round(0, 0, new[] { (0.16f, h * 0.62f), (0.34f, h * 0.68f), (0.48f, h * 0.78f), (0.42f, h * 0.88f), (0.18f, h * 0.94f), (0.24f, h * 0.99f), (0.14f, h * 0.99f) }, 16, Sheen(Hue(38, 112, 164)), White, 8);
            Arcs(6, 0.2f, h * 0.985f, wide[2] - 0.3f, at[2] + 0.1f, 0.08f, 0.14f);
        }

        /// <summary>A ship's anchor on a plinth of quarried stone, its chain run round it.</summary>
        public void AnchorStone()
        {
            Art iron = Sheen(Hue(58, 66, 80)), stone = Slab(Hue(178, 176, 170));
            float k = h / 5f;
            Pillow(-w / 2, w / 2, -0.4f, 0.4f, -d / 2, d / 2, 0.08f, stone, White); Pillow(-w * 0.36f, w * 0.36f, 0.35f, 1.0f, -d * 0.32f, d * 0.32f, 0.08f, stone, Dim(0.94f));
            Vector3 foot = new(0, 1.15f, 0), head = new(0, h - 0.5f * k, 0);
            Rod(foot, head, 0.2f * k, 0.15f * k, 10, iron, White);
            Rod(new(-0.95f * k, h - 1.15f * k, 0), new(0.95f * k, h - 1.15f * k, 0), 0.11f * k, 0.11f * k, 8, iron, White, true);
            foreach (float s in new[] { -1f, 1f })
            {
                Ball(s * 0.98f * k, h - 1.15f * k, 0, 0.17f * k, Hue(58, 66, 80));
                var line = new (Vector3, float)[7]; for (int i = 0; i < 7; i++) { float a = MathF.PI / 2 * 0.86f * i / 6; line[i] = (new Vector3(s * MathF.Sin(a) * 1.5f * k, 1.1f + (1f - MathF.Cos(a)) * 1.55f * k + 0.1f, 0), (0.24f - 0.018f * i) * k); }
                Limb(line, 10, iron, White);
                var tip = line[6].Item1;
                Pillow(tip.X - 0.3f * k, tip.X + 0.3f * k, tip.Y - 0.06f, tip.Y + 0.62f * k, -0.09f * k, 0.09f * k, 0.05f, iron, White);
            }
            for (int i = 0; i < 16; i++) { float a0 = MathF.Tau * i / 16, a1 = MathF.Tau * (i + 1) / 16; Rod(new(MathF.Cos(a0) * 0.34f * k, h - 0.3f * k + MathF.Sin(a0) * 0.34f * k, 0), new(MathF.Cos(a1) * 0.34f * k, h - 0.3f * k + MathF.Sin(a1) * 0.34f * k, 0), 0.075f * k, 0.075f * k, 6, iron, White); }
            // The chain, link by link, round the shank and down over the step
            for (int i = 0; i < 26; i++)
            {
                float a = i * 0.5f, y = h - 1.3f * k - i * (h - 1.3f * k - 1.1f) / 26f, q = (0.3f + i * 0.012f) * k;
                Vector3 p = new(MathF.Sin(a) * q, y, MathF.Cos(a) * q), n = new(MathF.Cos(a), -0.35f, -MathF.Sin(a));
                Rod(p - n * 0.13f, p + n * 0.13f, i % 2 == 0 ? 0.075f : 0.05f, i % 2 == 0 ? 0.075f : 0.05f, 6, Sheen(Hue(96, 100, 110)), White, true);
            }
        }

        /// <summary>Medali's coin: a wheel of gold as tall as a house stood on edge between two paws of stone.</summary>
        public void GreatCoin()
        {
            float r = (h - 0.7f) / 2f, thick = MathF.Min(0.42f, d * 0.22f);
            Art stone = Slab(Hue(220, 208, 184)), gold = Sheen(Hue(228, 182, 70)), pale = Sheen(Hue(250, 222, 132)), face = Lay("land.coin", 192, 192, (x, y) =>
            {
                float fx = x - 95.5f, fy = y - 95.5f, q = MathF.Sqrt(fx * fx + fy * fy), a = MathF.Atan2(fy, fx); Color gilt = Hue(232, 188, 78), deep = Hue(186, 134, 44), lit = Hue(252, 226, 140); Color c = Tint(gilt, 0.95f + 0.08f * Haze(x, y, 18, 11, 11, 221));
                if (q > 88) c = lit; else if (q > 84) c = deep;
                else if (q is > 70 and < 80 && MathF.Abs(MathF.IEEERemainder(a, MathF.Tau / 48)) * q < 2.4f) c = deep;
                else if (q < 64)
                {
                    // Five olives round a star
                    float w5 = MathF.IEEERemainder(a + MathF.PI / 2, MathF.Tau / 5), star = 24f * (1f - 0.62f * MathF.Abs(w5) / (MathF.PI / 5));
                    if (q < star) c = w5 > 0 ? lit : deep;
                    float v5 = MathF.IEEERemainder(a - MathF.PI / 2, MathF.Tau / 5), ox = MathF.Cos(v5) * q - 46, oy = MathF.Sin(v5) * q; float o = ox * ox / 170f + oy * oy / 90f; if (o < 1f) c = ox + oy < -2 ? lit : o > 0.72f ? deep : Hue(214, 166, 60);
                }
                return new Color(c.R, c.G, c.B, ArtSheet.Sheen);
            });
            Pillow(-w / 2, w / 2, -0.4f, 0.42f, -d / 2, d / 2, 0.07f, stone, White); Pillow(-w * 0.4f, w * 0.4f, 0.38f, 0.75f, -d * 0.38f, d * 0.38f, 0.07f, stone, White);
            foreach (float s in new[] { -1f, 1f }) Pillow(s * r * 0.5f - 0.35f, s * r * 0.5f + 0.35f, 0.6f, 1.5f, -d * 0.3f, d * 0.3f, 0.16f, stone, White);
            float cy = 0.72f + r;
            foreach (float s in new[] { 1f, -1f }) { var side = new Spot(new Vector3(0, 0, 0), Vector3.UnitX * s, Vector3.UnitZ * s, Vector3.UnitY); Stud(side, 0, cy, r * 0.94f, 0f, thick, face, picture: true); }
            const int flats = 40;
            for (int i = 0; i < flats; i++)
            {
                float a0 = MathF.Tau * i / flats, a1 = MathF.Tau * (i + 1) / flats, am = (a0 + a1) / 2; Vector3 P(float a, float q, float z) => new(MathF.Cos(a) * q, cy + MathF.Sin(a) * q, z); var n = new Vector3(MathF.Cos(am), MathF.Sin(am), 0); float t = thick * 1.25f;
                Q(P(a0, r, t), P(a0, r, -t), P(a1, r, -t), P(a1, r, t), i % 2 == 0 ? gold : pale, White, n);
                Q(P(a0, r * 0.9f, t), P(a0, r, t), P(a1, r, t), P(a1, r * 0.9f, t), pale, White, Vector3.UnitZ); Q(P(a0, r, -t), P(a0, r * 0.9f, -t), P(a1, r * 0.9f, -t), P(a1, r, -t), pale, White, -Vector3.UnitZ);
                Q(P(a0, r * 0.9f, thick * 0.9f), P(a0, r * 0.9f, t), P(a1, r * 0.9f, t), P(a1, r * 0.9f, thick * 0.9f), gold, Dim(0.85f), -n); Q(P(a0, r * 0.9f, -t), P(a0, r * 0.9f, -thick * 0.9f), P(a1, r * 0.9f, -thick * 0.9f), P(a1, r * 0.9f, -t), gold, Dim(0.85f), -n);
            }
        }

        /// <summary>Alfornada's kiln: a bottle of brick with an iron door aglow, pots drying round its foot.</summary>
        public void BottleKiln()
        {
            float r = MathF.Min(w, d) / 2f - 0.5f;
            Art brick = Bricks(Hue(190, 104, 66)), stone = Slab(Hue(170, 158, 142)), iron = Sheen(Hue(74, 70, 72)), fire = GlowEnamel(Hue(255, 148, 52));
            Round(0, 0, new[] { (r + 0.22f, -0.4f), (r + 0.22f, 0.42f), (r + 0.08f, 0.52f) }, 24, stone, White, 6);
            (float, float)[] body = { (r + 0.08f, 0.5f), (r + 0.1f, h * 0.16f), (r * 0.98f, h * 0.28f), (r * 0.8f, h * 0.42f), (r * 0.56f, h * 0.56f), (r * 0.4f, h * 0.7f), (r * 0.35f, h * 0.86f), (r * 0.36f, h * 0.93f) };
            for (int i = 0; i + 1 < body.Length; i++) Lathe(0, 0, new[] { body[i], body[i + 1] }, 20, brick, Dim(1f - 0.05f * MathF.Max(0, i - 3)));
            foreach (float y in new[] { h * 0.17f, h * 0.3f, h * 0.57f }) { float q = 0; for (int i = 0; i + 1 < body.Length; i++) if (y >= body[i].Item2 && y <= body[i + 1].Item2) q = body[i].Item1 + (body[i + 1].Item1 - body[i].Item1) * (y - body[i].Item2) / (body[i + 1].Item2 - body[i].Item2); Round(0, 0, new[] { (q, y - 0.12f), (q + 0.07f, y - 0.08f), (q + 0.05f, y + 0.08f), (q - 0.04f, y + 0.12f) }, 20, iron, White, 5); }
            Round(0, 0, new[] { (r * 0.35f, h * 0.92f), (r * 0.48f, h * 0.945f), (r * 0.48f, h), (r * 0.3f, h), (r * 0.26f, h * 0.9f) }, 20, brick, Dim(0.85f), 5);
            var s = new Spot(new Vector3(0, 0, r + 0.02f), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            ArchedLight(s, 0.55f, 0.6f, 1.35f, fire, stone, White, 0.3f);
            for (int i = 0; i < 5; i++) On(s, -0.5f + i * 0.23f, -0.42f + i * 0.23f, 0.6f, 1.85f, 0.02f, 0.12f, iron, White);
            Color[] glaze = { Hue(196, 112, 70), Hue(62, 128, 156), Hue(232, 220, 196), Hue(150, 74, 52), Hue(96, 142, 96) };
            for (int i = 0; i < 9; i++)
            {
                float a = 0.55f + i * 0.62f, q = r + 0.34f + 0.1f * (i % 2), k = 0.75f + 0.35f * Dice(i, 3, 231); float x = MathF.Sin(a) * q, z = MathF.Cos(a) * q;
                Round(x, z, new[] { (0.13f * k, 0f), (0.25f * k, 0.16f * k), (0.29f * k, 0.36f * k), (0.2f * k, 0.58f * k), (0.11f * k, 0.66f * k), (0.16f * k, 0.74f * k), (0.1f * k, 0.74f * k) }, 12, Sheen(glaze[i % 5]), White, 6);
            }
        }

        /// <summary>A bandstand: an eight-sided floor with a rail of iron, slim posts and a bell of a roof in stripes, lamps under its eave.</summary>
        public void Bandstand(Color colour)
        {
            float r = MathF.Min(w, d) / 2f - 0.45f, floor = 0.75f, eave = h * 0.56f;
            Art stone = Slab(Hue(196, 188, 174)), iron = Sheen(Hue(232, 230, 222)), boards = TopGrain(Hue(170, 126, 80)), roofA = Sheen(colour), roofB = Sheen(Hue(244, 238, 222)), gilt = Sheen(Hue(222, 184, 88));
            Lathe(0, 0, new[] { (r + 0.2f, -0.4f), (r + 0.2f, floor - 0.12f) }, 8, stone, White, MathF.PI / 8); Lathe(0, 0, new[] { (r + 0.34f, floor - 0.12f), (r + 0.34f, floor) }, 8, stone, White, MathF.PI / 8);
            Lathe(0, 0, new[] { (r + 0.34f, floor), (0.01f, floor + 0.005f) }, 8, boards, White, MathF.PI / 8);
            for (int i = 0; i < 3; i++) Pillow(-1.0f, 1.0f, -0.3f, floor * (3 - i) / 4f, r - 0.2f, r + 0.38f + i * 0.0f + 0.0f, 0.03f, stone, White);
            Vector3 Post(int i) { float a = MathF.Tau * i / 8 + MathF.PI / 8; return new(MathF.Sin(a) * r, 0, MathF.Cos(a) * r); }
            for (int i = 0; i < 8; i++)
            {
                Vector3 a = Post(i), b = Post(i + 1), up = Vector3.UnitY;
                Rod(a + up * floor, a + up * eave, 0.075f, 0.06f, 8, iron, White); Ball(a.X, floor + 0.95f, a.Z, 0.12f, Hue(222, 184, 88));
                if (i != 7)
                {
                    foreach (float y in new[] { floor + 0.12f, floor + 0.85f }) Rod(a + up * y, b + up * y, 0.035f, 0.035f, 6, iron, White);
                    for (int k = 1; k < 9; k++) { var p = Vector3.Lerp(a, b, k / 9f); Rod(p + up * (floor + 0.12f), p + up * (floor + 0.85f), 0.018f, 0.018f, 4, iron, White); }
                }
                // A bracket either side of each post, and a lamp in each bay
                foreach (var to in new[] { b, Post(i + 7) }) { var way = Vector3.Normalize(to - a); Vector3 last = a + up * (eave - 0.8f); for (int k = 1; k <= 5; k++) { float t = MathF.PI / 2 * k / 5; var p = a + way * (0.75f * (1f - MathF.Cos(t))) + up * (eave - 0.8f + 0.75f * MathF.Sin(t)); Rod(last, p, 0.03f, 0.03f, 5, iron, White); last = p; } }
                var mid = (a + b) / 2f; Rod(mid + up * eave, mid + up * (eave - 0.28f), 0.012f, 0.012f, 4, iron, White); Orb(mid + up * (eave - 0.4f), new(0.13f, 0.16f, 0.13f), 10, 6, GlowEnamel(Hue(255, 232, 178)), White);
            }
            // The roof: a bell of sixteen stripes, a frill at its hem and a gilt vane
            (float R, float Y)[] bell = { (r + 0.5f, eave), (r * 0.98f, eave + h * 0.07f), (r * 0.7f, eave + h * 0.15f), (r * 0.42f, eave + h * 0.25f), (r * 0.2f, eave + h * 0.34f), (0.1f, eave + h * 0.38f) };
            for (int i = 0; i < 16; i++)
                for (int k = 0; k + 1 < bell.Length; k++)
                {
                    float a0 = MathF.Tau * i / 16 - MathF.PI / 16, a1 = a0 + MathF.Tau / 16; var art = i % 2 == 0 ? roofA : roofB; Vector3 P(float a, (float R, float Y) q) => new(MathF.Sin(a) * q.R, q.Y, MathF.Cos(a) * q.R);
                    var n = Vector3.Normalize(new Vector3(MathF.Sin((a0 + a1) / 2) * (bell[k + 1].Y - bell[k].Y), bell[k].R - bell[k + 1].R, MathF.Cos((a0 + a1) / 2) * (bell[k + 1].Y - bell[k].Y)));
                    Q(P(a0, bell[k]), P(a1, bell[k]), P(a1, bell[k + 1]), P(a0, bell[k + 1]), art, White, n); Q(P(a1, bell[k]), P(a0, bell[k]), P(a0, bell[k + 1]), P(a1, bell[k + 1]), roofB, Dim(0.62f), -n);
                    if (k == 0) { var hem = new Vector3(0, -0.3f, 0); var o = new Vector3(MathF.Sin((a0 + a1) / 2), 0, MathF.Cos((a0 + a1) / 2)); Vector3 m = P((a0 + a1) / 2, bell[0]) + hem, l = P(a0, bell[0]), q = P(a1, bell[0]), dn = new(0, -0.12f, 0); Q(l + dn, q + dn, q, l, art, White, o); Q(q + dn, l + dn, l, q, art, Dim(0.8f), -o); Mesh.Tri(l + dn, m, q + dn, new(art.X + 2, art.Y + 2), new(art.X + 4, art.Y + 6), new(art.X + 6, art.Y + 2), o, o, o, White, White, White); Mesh.Tri(l + dn, q + dn, m, new(art.X + 2, art.Y + 2), new(art.X + 6, art.Y + 2), new(art.X + 4, art.Y + 6), -o, -o, -o, Dim(0.8f), Dim(0.8f), Dim(0.8f)); }
                }
            Finial(0, bell[^1].Y - 0.1f, 0, 0.7f);
            _ = gilt;
        }

        /// <summary>Motostoke's gear tower: soot-dark brick with great brass wheels meshing on its front, a clock over them and steam pipes up its side.</summary>
        public void GearTower()
        {
            float half = MathF.Min(w, d) / 2f - 0.7f, top = h * 0.8f;
            Art brick = Bricks(Hue(150, 78, 58)), stone = Slab(Hue(186, 176, 160)), brass = Sheen(Hue(206, 154, 66)), copper = Sheen(Hue(186, 104, 66)), iron = Sheen(Hue(64, 62, 68));
            Course(half + 0.3f, -0.5f, 0.8f, stone, White);
            for (int i = 0; i < 4; i++) Shaft(half, 0.7f + (top - 0.7f) * i / 4, 0.7f + (top - 0.7f) * (i + 1) / 4, brick, Dim(0.9f + 0.03f * i));
            foreach (float y in new[] { top * 0.36f, top * 0.7f }) Course(half + 0.14f, y, y + 0.24f, stone, White);
            for (int i = 0; i < 4; i++) { var s = Side(i, half); foreach (float x in new[] { -half - 0.06f, half - 0.44f }) On(s, x, x + 0.5f, 0.7f, top, 0f, 0.12f, stone, White); if (i > 0) { ArchedLight(s, 0.5f, 1.6f, 2.7f, LitGlass(), stone, White, 0.2f); ArchedLight(s, 0.42f, top * 0.44f, top * 0.44f + 1.1f, LitGlass(), stone, White, 0.18f); } }
            Dials(half + 0.02f, top - 1.55f, 1.05f, ClockFace(false), brass);
            var front = Side(0, half);
            // The wheels: a great one, one it drives and a small quick one, tooth between tooth
            Cog(front, -half * 0.22f, top * 0.43f, 1.35f, 22, 0.18f, brass, iron); Cog(front, half * 0.62f, top * 0.43f + 1.42f, 0.78f, 13, 0.18f, copper, iron); Cog(front, half * 0.6f, top * 0.43f - 1.3f, 0.6f, 10, 0.18f, brass, iron);
            Cog(Side(1, half), 0, top * 0.24f + 2.6f, 0.9f, 15, 0.14f, copper, iron);
            // Pipes up its left side, and a door
            for (int i = 0; i < 3; i++) { float z = -half * 0.5f + i * 0.5f, x = -half - 0.3f; Rod(new(x, -0.2f, z), new(x, top * (0.55f + 0.14f * i), z), 0.13f, 0.13f, 8, i == 1 ? brass : copper, White); Rod(new(x, top * (0.55f + 0.14f * i), z), new(-half + 0.1f, top * (0.55f + 0.14f * i) + 0.3f, z), 0.13f, 0.13f, 8, i == 1 ? brass : copper, White); for (float y = 1; y < top * 0.5f; y += 1.6f) Round(x, z, new[] { (0.13f, y - 0.07f), (0.2f, y - 0.05f), (0.2f, y + 0.05f), (0.13f, y + 0.07f) }, 8, iron, White, 4); }
            ArchedLight(front, 0.6f, 0.1f, 1.75f, Grain(Hue(84, 54, 40)), stone, White, 0.22f);
            // Its head: a cornice, a crown of brass and a steep cap of slate with a whistle on it
            Course(half + 0.42f, top, top + 0.36f, stone, White);
            for (int i = 0; i < 4; i++) { var s = Side(i, half + 0.3f); for (int k = 0; k < 5; k++) { float x = -half + (2 * half) * (k + 0.5f) / 5; On(s, x - 0.2f, x + 0.2f, top + 0.34f, top + 0.85f, -0.16f, 0f, brass, White); } }
            Shaft(half - 0.12f, top + 0.3f, h - 0.7f, Lay("land.slate", 128, 128, (x, y) => { int row = y / 12, col = (x + row % 2 * 8) / 16; return y % 12 < 1 || (x + row % 2 * 8) % 16 < 1 ? Hue(46, 50, 62) : Tint(Hue(84, 92, 110), 0.85f + 0.3f * Dice(col % 8, row, 241)); }), White, 0.24f);
            Rod(new(0, h - 0.8f, 0), new(0, h, 0), 0.24f, 0.16f, 10, brass, White, true);
        }

        /// <summary>A toothed wheel on a wall: a rim, teeth, spokes and a boss.</summary>
        private void Cog(Spot s, float x, float y, float r, int teeth, float o, Art metal, Art axle)
        {
            const float deep = 0.2f; int n = teeth * 4; Vector3 P(float a, float q, float z) => s[x + MathF.Cos(a) * q, y + MathF.Sin(a) * q, z];
            for (int i = 0; i < n; i++)
            {
                float a0 = MathF.Tau * i / n, a1 = MathF.Tau * (i + 1) / n, inner = r * 0.74f, q = i % 4 < 2 ? r + 0.1f + r * 0.05f : r; var way = s.Right * MathF.Cos((a0 + a1) / 2) + s.Rise * MathF.Sin((a0 + a1) / 2);
                Q(P(a0, inner, o + deep), P(a0, q, o + deep), P(a1, q, o + deep), P(a1, inner, o + deep), metal, White, s.Out);
                Q(P(a0, q, o + deep), P(a0, q, o), P(a1, q, o), P(a1, q, o + deep), metal, Dim(0.88f), way); Q(P(a1, inner, o + deep), P(a1, inner, o), P(a0, inner, o), P(a0, inner, o + deep), metal, Dim(0.7f), -way);
                if (i % 4 == 0 || i % 4 == 2) { float a = a0, t = i % 4 == 0 ? -1 : 1; var side = (s.Right * -MathF.Sin(a) + s.Rise * MathF.Cos(a)) * t; var c = new[] { P(a, r, o), P(a, r, o + deep), P(a, r + 0.1f + r * 0.05f, o + deep), P(a, r + 0.1f + r * 0.05f, o) }; if (t > 0) Q(c[1], c[0], c[3], c[2], metal, Dim(0.8f), side); else Q(c[0], c[1], c[2], c[3], metal, Dim(0.8f), side); }
            }
            int spokes = r > 1 ? 6 : 4;
            for (int i = 0; i < spokes; i++) { float a = MathF.Tau * i / spokes + 0.3f; Rod(P(a, r * 0.12f, o + deep * 0.5f), P(a, r * 0.78f, o + deep * 0.5f), 0.08f * MathF.Max(0.8f, r), 0.06f * MathF.Max(0.8f, r), 6, metal, White); }
            Stud(s, x, y, r * 0.24f, 0f, o + deep + 0.06f, metal); Stud(s, x, y, r * 0.11f, 0f, o + deep + 0.14f, axle);
        }

        /// <summary>A knight in bronze on a tall plinth: a shield on one arm, a sword held up, a cloak behind.</summary>
        public void KnightStatue(string words)
        {
            Art stone = Slab(Hue(190, 184, 172)), bronze = Lay("land.bronze", 64, 64, (x, y) => { float g = Haze(x, y, 14, 5, 5, 251); var c = PixelCanvas.Mix(Hue(112, 92, 62), Hue(88, 136, 118), Math.Clamp((g - 0.45f) * 1.9f, 0f, 0.85f)); return new Color(c.R, c.G, c.B, ArtSheet.Sheen); });
            float b = MathF.Min(w, d) / 2f, top = h * 0.42f, k = (h - top) / 3.4f;
            Course(b, -0.4f, 0.3f, stone, White); Course(b * 0.86f, 0.25f, 0.6f, stone, White); Shaft(b * 0.66f, 0.55f, top - 0.3f, stone, White, b * 0.6f); Course(b * 0.74f, top - 0.34f, top, stone, White);
            Lettered(Side(0, b * 0.64f), words, 0f, top * 0.48f, 0.42f, b * 1.2f, Sheen(Hue(92, 70, 46)), 0.05f);
            Vector3 V(float x, float y, float z) => new(x * k, top + y * k, z * k);
            // Legs apart, a mailed skirt, a breastplate, a helm with its crest
            foreach (float s in new[] { -1f, 1f })
            {
                Limb(new[] { (V(s * 0.24f, 0.12f, s * 0.12f), 0.13f * k), (V(s * 0.21f, 0.52f, s * 0.1f + 0.03f), 0.13f * k), (V(s * 0.16f, 1.0f, 0), 0.17f * k) }, 9, bronze, White);
                Orb(V(s * 0.25f, 0.08f, s * 0.12f + 0.1f), new Vector3(0.12f, 0.09f, 0.22f) * k, 10, 6, bronze, White);
                Orb(V(s * 0.4f, 1.72f, 0), new Vector3(0.2f, 0.16f, 0.2f) * k, 10, 6, bronze, White);
            }
            Round(0, 0, new[] { (0.42f * k, top + 0.78f * k), (0.38f * k, top + 0.95f * k), (0.29f * k, top + 1.15f * k), (0.33f * k, top + 1.4f * k), (0.38f * k, top + 1.62f * k), (0.3f * k, top + 1.8f * k), (0.12f * k, top + 1.9f * k) }, 14, bronze, White, 7);
            Orb(V(0, 2.1f, 0.02f), new Vector3(0.2f, 0.24f, 0.22f) * k, 14, 9, bronze, White);
            Pillow(-0.15f * k, 0.15f * k, top + 2.05f * k, top + 2.12f * k, 0.18f * k, 0.25f * k, 0.01f, Sheen(Hue(36, 34, 36)), White);
            for (int i = 0; i < 6; i++) { float a = -0.5f + i * 0.42f; Orb(V(0, 2.12f + MathF.Cos(a) * 0.27f, -MathF.Sin(a) * 0.26f), new Vector3(0.05f, 0.12f, 0.12f) * k, 8, 5, bronze, Dim(1f)); }
            // The sword arm up, the blade over it
            Limb(new[] { (V(-0.42f, 1.7f, 0), 0.12f * k), (V(-0.72f, 1.95f, 0.1f), 0.1f * k), (V(-0.68f, 2.38f, 0.16f), 0.09f * k) }, 9, bronze, White);
            Rod(V(-0.68f, 2.25f, 0.16f), V(-0.68f, 2.6f, 0.16f), 0.04f * k, 0.04f * k, 6, bronze, White); Pillow((-0.68f - 0.2f) * k, (-0.68f + 0.2f) * k, top + 2.56f * k, top + 2.62f * k, 0.12f * k, 0.2f * k, 0.01f, bronze, White);
            Rod(V(-0.68f, 2.6f, 0.16f), V(-0.68f, 3.4f, 0.16f), 0.065f * k, 0.01f, 4, Sheen(Hue(198, 190, 160)), White);
            // The shield arm, a round-footed shield before it with a ball's band
            Limb(new[] { (V(0.42f, 1.7f, 0), 0.12f * k), (V(0.56f, 1.38f, 0.16f), 0.1f * k), (V(0.4f, 1.2f, 0.36f), 0.09f * k) }, 9, bronze, White);
            var shield = new Spot(V(0.42f, 0, 0.44f), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            Stud(shield, 0, 1.18f * k, 0.44f * k, 0f, 0.07f * k, bronze); Stud(shield, 0, 1.18f * k, 0.37f * k, 0f, 0.1f * k, Medallion(Hue(120, 104, 70)), picture: true);
            // The cloak
            const int rows = 6, cols = 8;
            Vector3 C(int i, int j) { float t = i / (float)rows, u = j / (float)cols * 2 - 1; return V(u * (0.36f + 0.22f * t) + 0.12f * t, 1.78f - 1.55f * t, -0.2f - 0.34f * t + 0.07f * MathF.Cos(u * 7f) * t - 0.1f * (1 - u * u)); }
            for (int i = 0; i < rows; i++) for (int j = 0; j < cols; j++) { Vector3 p = C(i + 1, j), q = C(i + 1, j + 1), r2 = C(i, j + 1), r1 = C(i, j); var n = Vector3.Normalize(Vector3.Cross(q - p, r1 - p)); if (n.Z < 0) n = -n; Q(p, q, r2, r1, bronze, Dim(0.85f), n); Q(q, p, r1, r2, bronze, White, -n); }
        }

        /// <summary>A market cross: worn steps, eight slender arches and a crown of stone with a lantern in it.</summary>
        public void MarketCross()
        {
            float r = MathF.Min(w, d) / 2f; Art stone = Slab(Hue(196, 184, 158)), old = Slab(Hue(168, 158, 136));
            for (int i = 0; i < 3; i++) Lathe(0, 0, new[] { (r - i * 0.34f, i == 0 ? -0.4f : i * 0.22f), (r - i * 0.34f, 0.22f + i * 0.22f), (r - i * 0.34f - 0.4f, 0.22f + i * 0.22f) }, 8, i % 2 == 0 ? old : stone, White, MathF.PI / 8);
            float q = r - 1.35f, y0 = 0.6f, eave = h * 0.42f;
            Lathe(0, 0, new[] { (r - 0.9f, 0.655f), (0.01f, 0.66f) }, 8, stone, White, MathF.PI / 8);
            for (int i = 0; i < 8; i++)
            {
                float a = MathF.Tau * i / 8 + MathF.PI / 8, b = a + MathF.Tau / 8; Vector3 A = new(MathF.Sin(a) * q, 0, MathF.Cos(a) * q), B = new(MathF.Sin(b) * q, 0, MathF.Cos(b) * q), up = Vector3.UnitY;
                Rod(A + up * y0, A + up * (eave + 0.2f), 0.15f, 0.12f, 8, stone, White); Round(A.X, A.Z, new[] { (0.24f, y0), (0.24f, y0 + 0.22f), (0.15f, y0 + 0.32f) }, 8, old, White, 4);
                Rod(A + up * (eave + 0.1f), A * 1.02f + up * (eave + 1.05f), 0.13f, 0.02f, 6, stone, White);
                var m = (A + B) / 2f; Vector3 last = A + up * (eave - 0.7f); for (int k = 1; k <= 8; k++) { float t = k / 8f; var p = Vector3.Lerp(A, B, t) + up * (eave - 0.7f + 0.75f * (1f - MathF.Pow(MathF.Abs(2 * t - 1), 1.7f))); Rod(last, p, 0.07f, 0.07f, 5, stone, White); last = p; }
                var o = Vector3.Normalize(m); Q(A + up * eave, B + up * eave, B + up * (eave + 0.42f), A + up * (eave + 0.42f), stone, White, o); Q(B + up * eave, A + up * eave, A + up * (eave + 0.42f), B + up * (eave + 0.42f), stone, Dim(0.7f), -o);
                // A flying rib up to the lantern
                last = A + up * (eave + 0.4f); for (int k = 1; k <= 6; k++) { float t = k / 6f; var p = A * (1f - 0.78f * t) + up * (eave + 0.4f + h * 0.24f * MathF.Sin(t * MathF.PI / 2)); Rod(last, p, 0.09f, 0.08f, 6, stone, White); last = p; }
            }
            Lathe(0, 0, new[] { (q + 0.1f, eave + 0.42f), (0.3f, eave + h * 0.2f) }, 8, old, Dim(0.95f), MathF.PI / 8);
            Rod(new(0, y0, 0), new(0, eave + 0.6f, 0), 0.3f, 0.22f, 10, stone, White);
            float ly = eave + h * 0.24f + 0.3f; Lathe(0, 0, new[] { (q * 0.3f, ly), (q * 0.34f, ly + 0.25f) }, 8, stone, White); Lathe(0, 0, new[] { (q * 0.22f, ly + 0.25f), (q * 0.22f, ly + 0.95f) }, 8, GlowEnamel(Hue(255, 226, 164)), White); Lathe(0, 0, new[] { (q * 0.36f, ly + 0.95f), (q * 0.36f, ly + 1.08f), (0.06f, h - 0.5f) }, 8, stone, White);
            Finial(0, h - 0.7f, 0, 0.55f);
        }

        /// <summary>Ballonlea's great mushrooms: five of them grown together, their gills and spots alight after dark.</summary>
        public void GreatMushrooms()
        {
            float r = MathF.Min(w, d) / 2f;
            Art stalk = Lay("land.stalk", 64, 128, (x, y) => Tint(Hue(238, 226, 214), 0.84f + 0.2f * Haze(x, y * 0.12f, 4, 16, 8, 261) + 0.06f * (y < 40 ? 1 : 0)));
            void Cap(float x, float z, float high, float wide, Color tone, Color glow, float lean, float way)
            {
                Vector3 foot = new(x, -0.2f, z), dir = new(MathF.Sin(way) * lean, 0, MathF.Cos(way) * lean), head = new Vector3(x, high, z) + dir;
                Limb(new[] { (foot, wide * 0.26f), (Vector3.Lerp(foot, head, 0.3f) + dir * 0.02f, wide * 0.17f), (Vector3.Lerp(foot, head, 0.7f) - dir * 0.1f, wide * 0.13f), (head, wide * 0.15f) }, 12, stalk, White);
                var skin = Lay("land.cap." + Hex(tone), 192, 96, (px, py) =>
                {
                    float best = 9; for (int i = 0; i < 16; i++) { float cx = Dice(i, 1, 262) * 192, cy = 16 + Dice(i, 2, 262) * 66, q = 5 + 7 * Dice(i, 3, 262), dx = MathF.Abs(px - cx), dy = (py - cy) * 1.1f; best = MathF.Min(best, MathF.Sqrt(dx * dx + dy * dy) / q); }
                    var c = Tint(tone, 0.78f + 0.4f * (1f - py / 96f) + 0.08f * (Haze(px, py, 12, 16, 8, 263) - 0.5f)); return best < 1f ? new Color(glow.R, glow.G, glow.B, ArtSheet.PublicLight) : new Color(c.R, c.G, c.B, ArtSheet.Sheen);
                });
                (float, float)[] top = { (wide, head.Y - wide * 0.08f), (wide * 1.02f, head.Y + wide * 0.04f), (wide * 0.92f, head.Y + wide * 0.24f), (wide * 0.7f, head.Y + wide * 0.44f), (wide * 0.38f, head.Y + wide * 0.58f), (0f, head.Y + wide * 0.62f) };
                Round(head.X, head.Z, top, 24, skin, White, 12);
                var gills = Lay("land.gills." + Hex(glow), 96, 32, (px, py) => { float t = py / 31f; var c = Dim(glow, (px % 6 < 2 ? 0.62f : 0.95f) * (0.7f + 0.3f * t)); return new Color(c.R, c.G, c.B, ArtSheet.PublicLight); });
                Round(head.X, head.Z, new[] { (wide * 0.14f, head.Y - wide * 0.02f), (wide * 0.6f, head.Y + wide * 0.02f), (wide, head.Y - wide * 0.08f) }.Reverse_(), 24, gills, White, 3);
                // The ring round its neck
                float ny = head.Y * 0.7f; var np = Vector3.Lerp(foot, head, 0.72f); Round(np.X, np.Z, new[] { (wide * 0.3f, ny - 0.18f), (wide * 0.14f, ny + 0.05f), (wide * 0.12f, ny + 0.12f) }, 16, stalk, Dim(0.96f), 4);
            }
            Cap(-r * 0.12f, -r * 0.16f, h * 0.7f, r * 0.62f, Hue(186, 62, 142), Hue(255, 188, 240), 0.2f, 0.4f);
            Cap(r * 0.46f, r * 0.12f, h * 0.44f, r * 0.42f, Hue(98, 82, 196), Hue(176, 214, 255), 0.35f, 1.4f);
            Cap(-r * 0.5f, r * 0.3f, h * 0.33f, r * 0.34f, Hue(48, 148, 158), Hue(166, 255, 226), 0.3f, -1.0f);
            Cap(r * 0.1f, r * 0.55f, h * 0.2f, r * 0.24f, Hue(214, 84, 120), Hue(255, 214, 196), 0.1f, 0.2f);
            Cap(r * 0.56f, -r * 0.45f, h * 0.24f, r * 0.24f, Hue(48, 148, 158), Hue(166, 255, 226), 0.2f, 2.2f);
            for (int i = 0; i < 12; i++) { float a = i * 2.4f, q = r * (0.35f + 0.5f * Dice(i, 7, 264)); Orb(new(MathF.Sin(a) * q, 0.02f, MathF.Cos(a) * q), new Vector3(0.35f, 0.16f, 0.35f) * (0.7f + Dice(i, 8, 264)), 10, 5, Lay("land.moss", 32, 32, (x, y) => Tint(Hue(74, 126, 66), 0.8f + 0.4f * Haze(x, y, 4, 8, 8, 265))), White); }
        }

        /// <summary>A tall clock tower: a panelled shaft of pale stone, a stage of four lit dials, a belfry and a spire with four turrets.</summary>
        public void ClockTower(Color roof, bool hands = true)
        {
            float half = MathF.Min(w, d) / 2f - 0.4f, dial = h * 0.6f, belfry = dial + half * 2.1f; Art stone = Slab(Hue(214, 200, 168)), pale = Limed(Hue(232, 220, 190)), gilt = Sheen(Hue(222, 184, 88)), dark = Sheen(roof), glass = LitGlass();
            Course(half + 0.4f, -0.5f, 0.6f, stone, White); Course(half + 0.2f, 0.5f, 1.3f, stone, White);
            Shaft(half, 1.2f, dial, pale, White);
            for (int i = 0; i < 4; i++)
            {
                var s = Side(i, half); float step = 0.92f * half * 2 / 4;
                for (int k = 0; k <= 4; k++) On(s, -half + (half * 2 - 0.26f) * k / 4, -half + (half * 2 - 0.26f) * k / 4 + 0.26f, 1.2f, dial, 0f, k is 0 or 4 ? 0.2f : 0.12f, stone, White);
                for (int f = 0; f < 4; f++) { float y = 1.8f + (dial - 2.6f) * f / 4f, tall = (dial - 2.6f) / 4f - 0.8f; On(s, -half, half, y + tall + 0.35f, y + tall + 0.6f, 0f, 0.16f, stone, White); for (int k = 0; k < 4; k++) if (f > 0 || i != 0 || k is 0 or 3) { float x = -half + 0.13f + (half * 2 - 0.26f) * (k + 0.5f) / 4; Q(s[x - step * 0.26f, y + 0.2f, 0.03f], s[x + step * 0.26f, y + 0.2f, 0.03f], s[x + step * 0.26f, y + tall, 0.03f], s[x - step * 0.26f, y + tall, 0.03f], glass, White, s.Out); } }
            }
            ArchedLight(Side(0, half + 0.02f), MathF.Min(0.8f, half * 0.42f), 0.1f, 2.0f, Grain(Hue(80, 54, 42)), stone, White, 0.26f);
            Course(half + 0.34f, dial, dial + 0.3f, stone, White); Shaft(half + 0.14f, dial + 0.25f, belfry, stone, White); Dials(half + 0.14f, (dial + 0.25f + belfry) / 2f, half * 0.8f, ClockFace(true, hands), gilt);
            foreach (float x in new[] { -1f, 1f }) foreach (float z in new[] { -1f, 1f }) { float p = half + 0.1f; Rod(new(x * p, dial, z * p), new(x * p, belfry + 0.9f, z * p), 0.24f, 0.24f, 8, stone, White); Round(x * p, z * p, new[] { (0.34f, belfry + 0.85f), (0.3f, belfry + 1.05f), (0.04f, belfry + 2.4f) }, 8, dark, White, 4); Ball(x * p, belfry + 2.45f, z * p, 0.09f, Hue(222, 184, 88)); }
            Course(half + 0.42f, belfry, belfry + 0.32f, stone, White);
            float b1 = belfry + half * 1.0f; for (int i = 0; i < 4; i++) { var s = Side(i, half - 0.2f); for (int k = 0; k < 3; k++) { float x = (k - 1) * half * 0.56f; ArchedLight(s, half * 0.17f, belfry + 0.4f, b1 - half * 0.35f, GlowEnamel(Hue(255, 224, 160)), stone, White, 0.12f); _ = x; } }
            Shaft(half - 0.22f, belfry + 0.3f, b1, stone, White); Course(half + 0.1f, b1, b1 + 0.24f, stone, White);
            Shaft(half, b1 + 0.2f, b1 + (h - b1) * 0.34f, dark, White, half * 0.5f); Course(half * 0.56f, b1 + (h - b1) * 0.34f, b1 + (h - b1) * 0.34f + 0.2f, gilt, White); Shaft(half * 0.46f, b1 + (h - b1) * 0.34f + 0.18f, h - 0.6f, dark, White, 0.06f);
            for (int i = 0; i < 4; i++) { var s = Side(i, half * 0.8f); Pillow(s.At.X - 0.3f, s.At.X + 0.3f, b1 + 0.4f, b1 + 1.2f, s.At.Z - 0.3f, s.At.Z + 0.3f, 0.05f, GlowEnamel(Hue(255, 224, 160)), White); }
            Finial(0, h - 0.8f, 0, 0.7f);
        }

        /// <summary>Ocna Adâncă's headframe: raked legs of timber and iron with the winding wheels at its head and a cage hung in it.</summary>
        public void Headframe()
        {
            Art oak = Grain(Hue(108, 78, 54)), iron = Sheen(Hue(84, 78, 76)), stone = Slab(Hue(168, 164, 156)); float hw = w / 2f - 0.5f, hd = d / 2f - 0.5f, top = h - 1.3f;
            Pillow(-w / 2, w / 2, -0.5f, 0.35f, -d / 2, d / 2, 0.06f, stone, White);
            Vector3 L(float x, float z, float t) => Vector3.Lerp(new(x * hw, 0.3f, z * hd), new(x * hw * 0.42f, top, z * hd * 0.45f - hd * 0.1f), t);
            foreach (float x in new[] { -1f, 1f }) foreach (float z in new[] { -1f, 1f }) Beam(L(x, z, 0), L(x, z, 1), 0.17f, oak, White);
            for (int k = 1; k < 5; k++)
            {
                float t = k / 5f, u = (k - 1) / 5f;
                foreach (float z in new[] { -1f, 1f }) { Beam(L(-1, z, t), L(1, z, t), 0.1f, oak, White); Beam(L(-1, z, u), L(1, z, t), 0.07f, oak, Dim(0.92f)); Beam(L(1, z, u), L(-1, z, t), 0.07f, oak, Dim(0.92f)); }
                foreach (float x in new[] { -1f, 1f }) { Beam(L(x, -1, t), L(x, 1, t), 0.1f, oak, White); Beam(L(x, -1, u), L(x, 1, t), 0.07f, oak, Dim(0.92f)); }
            }
            Pillow(-hw * 0.6f, hw * 0.6f, top - 0.1f, top + 0.16f, -hd * 0.75f, hd * 0.55f, 0.04f, oak, White);
            foreach (float x in new[] { -hw * 0.24f, hw * 0.24f })
            {
                var s = new Spot(new Vector3(x, 0, -hd * 0.1f), -Vector3.UnitZ, Vector3.UnitX, Vector3.UnitY); float r = MathF.Min(1.25f, hd * 0.6f), y = top + 0.3f; const int n = 28;
                for (int i = 0; i < n; i++) { float a0 = MathF.Tau * i / n, a1 = MathF.Tau * (i + 1) / n; Rod(s[MathF.Cos(a0) * r, y + MathF.Sin(a0) * r, 0], s[MathF.Cos(a1) * r, y + MathF.Sin(a1) * r, 0], 0.09f, 0.09f, 6, iron, White); if (i % 4 == 0) Rod(s[0, y, 0], s[MathF.Cos(a0) * r, y + MathF.Sin(a0) * r, 0], 0.045f, 0.035f, 5, iron, White); }
                Rod(s[0, y, -0.3f], s[0, y, 0.3f], 0.12f, 0.12f, 8, iron, White, true); Rod(s[r, y, 0], s[r * 0.9f, 2.7f, 0], 0.025f, 0.025f, 4, iron, White);
            }
            // The cage, and a lamp in it
            Pillow(-0.8f, 0.8f, 2.5f, 2.66f, -1.3f, 0.3f, 0.03f, iron, White); Pillow(-0.8f, 0.8f, 0.36f, 0.5f, -1.3f, 0.3f, 0.03f, iron, White);
            for (int i = 0; i < 7; i++) foreach (float z in new[] { -1.28f, 0.28f }) Rod(new(-0.76f + i * 0.253f, 0.45f, z), new(-0.76f + i * 0.253f, 2.55f, z), 0.025f, 0.025f, 4, iron, White);
            Orb(new(0, 2.25f, -0.5f), new(0.14f, 0.18f, 0.14f), 8, 6, GlowEnamel(Hue(255, 214, 140)), White);
            // Tubs of salt waiting by it
            foreach (var (x, z) in new[] { (-hw * 0.62f, hd * 0.7f), (hw * 0.55f, hd * 0.78f) }) { Pillow(x - 0.5f, x + 0.5f, 0.55f, 1.15f, z - 0.36f, z + 0.36f, 0.05f, iron, White); Orb(new(x, 1.12f, z), new(0.46f, 0.26f, 0.32f), 12, 6, Lay("land.salt", 32, 32, (px, py) => Tint(Hue(236, 230, 228), 0.84f + 0.24f * Dice(px / 2, py / 2, 271))), White); foreach (float q in new[] { -0.3f, 0.3f }) foreach (float zz in new[] { z - 0.38f, z + 0.3f }) Rod(new(x + q, 0.5f, zz), new(x + q, 0.5f, zz + 0.08f), 0.16f, 0.16f, 10, iron, White, true); }
        }
    }

    /// <summary>A place's own colour for a bandstand's stripes or a spire's slates.</summary>
    private static Color StripeOf(string name) =>
        name.Contains("snow") ? Hue(74, 132, 172) : name.Contains("green") ? Hue(66, 132, 88) : name.Contains("slate") ? Hue(70, 82, 104) : name.Contains("red") ? Hue(178, 58, 52) : name.Contains("copper") ? Hue(92, 146, 130) : Hue(58, 92, 156);

    private static T[] Reverse_<T>(this T[] these) { var to = (T[])these.Clone(); Array.Reverse(to); return to; }
}
