using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What fills a square (2026-12-27; style guide, "Open world", "Squares"): a café's terrace under its parasols, a ring of
/// lamps strung from a mast, a clipped garden, a column of posters, a long pool with its jets, and the kerb and earth
/// round every tree that stands in paving. Low enough to see over but for the mast, and light: a few thousand triangles
/// the largest. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>How far apart a terrace's tables stand, in metres, and how far a chair is from its table's middle.</summary>
    internal const float TablesApart = 3f, ChairOut = 0.74f;

    /// <summary>
    /// A terrace's tables, in its own frame (x along its front, z toward its front), and each one's chairs as turns round
    /// it: what the picture stands and what whoever sits there asks (<see cref="OpenTownsfolk"/>). A table's solid is
    /// 1.8 m a side round its place.
    /// </summary>
    internal static IEnumerable<(Vector2 At, float[] Chairs)> Tables(float width, float depth)
    {
        int across = Math.Max(1, (int)((width - 1f) / TablesApart)), deep = Math.Max(1, (int)(depth / TablesApart));
        for (int k = 0; k < deep; k++)
            for (int i = 0; i < across; i++)
            {
                int n = k * across + i, chairs = 2 + (n * 7 + across) % 3;
                float turn = (n * 0.83f + 0.4f) % 1.5f;
                var round = new float[chairs];
                for (int c = 0; c < chairs; c++) round[c] = turn + MathF.Tau * c / chairs;
                yield return (new Vector2((i - (across - 1) / 2f) * TablesApart, (k - (deep - 1) / 2f) * TablesApart), round);
            }
    }

    /// <summary>The kerb, the earth and the few flowers round the foot of a tree that stands in paving.</summary>
    internal static void BuildTreePit(KitBuilder kit, MeshBuilder into, Vector3 foot, float scale, int seed)
    {
        float half = Math.Clamp(0.62f + 0.18f * scale, 0.7f, 1.35f);
        var mason = new Mason(kit, half * 2f, half * 2f, 0.3f);
        mason.TreePit(half, seed);
        into.Append(mason.Mesh, Matrix4x4.CreateTranslation(foot));
    }

    private sealed partial class Mason
    {
        /// <summary>A handful of leaves and blossoms about a point: a basket, a tree's foot, a pot.</summary>
        private void Posy(Vector3 at, float r, int leaves, int blossoms, int seed, int colour = -1)
        {
            var rolls = new Rolls(seed);
            for (int i = 0; i < leaves + blossoms; i++)
            {
                bool leaf = i < leaves;
                float a = i * 2.39996f + seed, q = MathF.Sqrt((i % Math.Max(1, leaf ? leaves : blossoms) + 0.5f) / (leaf ? leaves : blossoms));
                var n = Vector3.Normalize(new Vector3(MathF.Sin(a) * q * 1.2f + rolls.In(-0.3f, 0.3f), 1f, MathF.Cos(a) * q * 1.2f + rolls.In(-0.3f, 0.3f)));
                var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitZ, n));
                var up = Vector3.Cross(n, side);
                float size = leaf ? rolls.In(0.13f, 0.2f) : rolls.In(0.07f, 0.1f);
                var p = at + new Vector3(MathF.Sin(a) * q * r, (leaf ? 0.03f : rolls.In(0.09f, 0.16f)) - q * q * r * 0.15f, MathF.Cos(a) * q * r);
                Card(p, side * size, up * size, leaf ? TuftArt(i % 3) : BlossomArt(colour >= 0 ? colour : (i + seed) % 4), White, Vector3.Normalize(n + Vector3.UnitY));
            }
        }

        /// <summary>A box of leaves clipped square, tufts standing out of its top and sides so no edge of it is a line.</summary>
        private void Clipped(float x0, float x1, float y0, float y1, float z0, float z1, int seed)
        {
            var leaves = kit.Face("mon.p.clipped", 64, 64, c =>
            {
                var rolls = new Rolls(63);
                c.Rect(0, 0, 64, 64, new Color(46, 88, 42, 255));
                for (int i = 0; i < 1100; i++)
                {
                    int x = (int)rolls.In(0, 63), y = (int)rolls.In(0, 63);
                    c.Rect(x, y, 2, 1, PixelCanvas.Mix(new Color(38, 74, 36, 255), new Color(116, 164, 72, 255), rolls.Next() * rolls.Next()));
                }
            });
            Box(x0, x1, y0, y1, z0, z1, leaves, leaves, leaves, White);
            var rolls = new Rolls(seed + 3);
            float lx = x1 - x0, lz = z1 - z0, hy = y1 - y0;
            int count = (int)((lx + lz) * 7f);
            for (int i = 0; i < count; i++)
            {
                // Along the top's rim and over it, a little of every tuft inside
                bool along = rolls.Next() < lx / (lx + lz);
                float s = rolls.Next(), o = rolls.In(-1f, 1f);
                float x = along ? x0 + lx * s : (x0 + x1) / 2f + o * lx / 2f, z = along ? (z0 + z1) / 2f + o * lz / 2f : z0 + lz * s;
                var n = Vector3.Normalize(new Vector3(along ? 0f : o * 0.7f, 1f, along ? o * 0.7f : 0f));
                var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitZ, n));
                float size = rolls.In(0.11f, 0.17f);
                byte shade = (byte)rolls.In(196f, 255f);
                Card(new Vector3(x, y1 - 0.01f - (1f - n.Y) * hy * 0.2f, z), side * size, Vector3.Cross(n, side) * size, TuftArt(i % 3), new Color(shade, shade, shade, (byte)255), n);
            }
        }

        /// <summary>One gore of a cloth stretched between points, seen from over and under.</summary>
        private void Gore(Vector3 a, Vector3 b, Vector3 top, Art cloth, Color tint)
        {
            var n = Vector3.Normalize(Vector3.Cross(b - a, top - a));
            if (n.Y < 0f) n = -n;
            Vector2 T(float s, float t) => new(cloth.X + cloth.Width * s, cloth.Y + cloth.Height * t);
            Mesh.Tri(a, b, top, T(0, 1), T(1, 1), T(.5f, 0), n, n, n, tint, tint, tint);
            var under = Dim(tint, 0.66f);
            Mesh.Tri(b, a, top, T(1, 1), T(0, 1), T(.5f, 0), -n, -n, -n, under, under, under);
        }

        // ---------------------------------------------------------------- the pieces

        /// <summary>A café's terrace: round marble tables under parasols striped in the café's colour, bent-iron chairs, cups on the cloths, flowers along its two sides and a board with the day's list at its front.</summary>
        public void CafeTerrace(Color colour)
        {
            Art marble = Slab(Hue(236, 232, 224)), iron = Sheen(Hue(44, 58, 52)), cloth = ClothArt(), pale = Plain(), cup = Sheen(Hue(250, 248, 242)), wood = TopGrain(Hue(150, 98, 58));
            var second = Hue(248, 242, 228);
            int n = 0;
            foreach (var (at, chairs) in Tables(w, d))
            {
                float x = at.X, z = at.Y;
                // The table
                Round(x, z, new[] { (0.2f, 0f), (0.19f, 0.03f), (0.05f, 0.06f), (0.03f, 0.12f), (0.03f, 0.7f) }, 10, iron, White, 5);
                Round(x, z, new[] { (0.37f, 0.7f), (0.4f, 0.715f), (0.4f, 0.74f), (0.385f, 0.75f), (0f, 0.75f) }, 18, marble, White, 9);
                for (int c = 0; c < Math.Min(2, chairs.Length); c++)
                {
                    float a = chairs[c], cx = x + MathF.Sin(a) * 0.23f, cz = z + MathF.Cos(a) * 0.23f;
                    Round(cx, cz, new[] { (0.07f, 0.752f), (0.075f, 0.762f), (0.02f, 0.764f) }, 8, cup, White, 4);
                    Round(cx, cz, new[] { (0.022f, 0.762f), (0.04f, 0.8f), (0.043f, 0.83f), (0.036f, 0.83f), (0f, 0.815f) }, 8, cup, n % 2 == 0 ? White : Hue(236, 214, 190), 4);
                }
                // The parasol: a pole through the table, ten gores in two colours with a hem that hangs
                Rod(new(x, 0.75f, z), new(x, 2.78f, z), 0.022f, 0.02f, 7, pale, second);
                Ball(x, 2.8f, z, 0.045f, colour);
                const int gores = 10;
                const float reach = 1.42f, eave = 2.2f, peak = 2.72f;
                float turn = n * 0.31f;
                for (int g = 0; g < gores; g++)
                {
                    float a0 = turn + MathF.Tau * g / gores, a1 = turn + MathF.Tau * (g + 1) / gores;
                    var tint = g % 2 == 0 ? colour : second;
                    Vector3 a = new(x + MathF.Sin(a0) * reach, eave, z + MathF.Cos(a0) * reach), b = new(x + MathF.Sin(a1) * reach, eave, z + MathF.Cos(a1) * reach);
                    Gore(a, b, new(x, peak, z), cloth, tint);
                    // (the hem: a flap scalloped to a point in its middle)
                    var hem = new Vector3(0, -0.17f, 0);
                    var way = Vector3.Normalize(new Vector3(MathF.Sin((a0 + a1) / 2f), 0.1f, MathF.Cos((a0 + a1) / 2f)));
                    Vector3 low = (a + b) / 2f + hem;
                    Vector2 mid = new(cloth.X + cloth.Width / 2f, cloth.Y + cloth.Height / 2f);
                    var (l, r) = (Vector3.Lerp(a, b, 0.22f) + hem * 0.8f, Vector3.Lerp(a, b, 0.78f) + hem * 0.8f);
                    var dim = Dim(tint, 0.86f);
                    foreach (var (p, q, s) in new[] { (a, l, b), (l, low, r), (l, r, b) })
                    {
                        Mesh.Tri(p, q, s, mid, mid, mid, way, way, way, dim, dim, dim);
                        Mesh.Tri(q, p, s, mid, mid, mid, -way, -way, -way, dim, dim, dim);
                    }
                }
                foreach (float a in chairs) Chair(x + MathF.Sin(a) * ChairOut, z + MathF.Cos(a) * ChairOut, a, iron, colour);
                n++;
            }
            // The two sides: long boxes of flowers
            float hw = w / 2f - 0.05f, hd = d / 2f - 0.2f;
            foreach (float s in new[] { -1f, 1f })
            {
                float x0 = s < 0 ? -hw : hw - 0.36f, x1 = x0 + 0.36f;
                Box(x0, x1, -0.05f, 0.44f, -hd, hd, wood, wood, null, White);
                Box(x0 + 0.04f, x1 - 0.04f, 0.3f, 0.4f, -hd + 0.04f, hd - 0.04f, null, null, EarthArt(), White);
                int pots = Math.Max(2, (int)(hd * 2f / 0.42f));
                for (int i = 0; i < pots; i++) Posy(new((x0 + x1) / 2f, 0.42f, -hd + 0.2f + (hd * 2f - 0.4f) * i / (pots - 1)), 0.17f, 4, 5, i * 5 + (int)(w * 3), (i / 2 + (s < 0 ? 0 : 1)) % 4);
            }
            // The day's list, chalked on a board that stands like a tent before the terrace
            float bx = -w / 2f + 0.85f, bz = d / 2f - 0.45f;
            var list = Lay("cafe.list", 64, 96, (x, y) =>
            {
                if (x < 5 || x > 58 || y < 5 || y > 90) return Hue(150, 98, 58);
                bool head = y is > 13 and < 21 && x is > 14 and < 50 && (x / 3 + y / 4) % 3 != 0;
                bool line = y > 30 && y < 84 && y % 9 is 3 or 4 && y > 30 && y < 84 && x > 11 && x < 24 + (int)(Dice(y / 9, 1, 71) * 16) || y > 30 && y < 84 && y % 9 is 3 or 4 && x is > 47 and < 54 && y > 30 && y < 84;
                return head ? Hue(250, 214, 120) : line ? Hue(232, 236, 230) : Hue(42, 58, 52);
            });
            foreach (float s in new[] { 1f, -1f })
            {
                Vector3 r = new(0.27f * s, 0, 0), b0 = new(bx, 0.02f, bz + 0.2f * s), t0 = new(bx, 0.94f, bz + 0.03f * s);
                Q(b0 - r, b0 + r, t0 + r, t0 - r, list, White, Vector3.Normalize(new Vector3(0, 0.18f, s)));
                Q(b0 + r, b0 - r, t0 - r, t0 + r, wood, Dim(0.6f), Vector3.Normalize(new Vector3(0, -0.18f, -s)));
            }
        }

        /// <summary>A café's chair: a round seat, four splayed legs and a back bent out of one bar, looking at the middle of its table; <paramref name="a"/> is its turn round it.</summary>
        private void Chair(float x, float z, float a, Art iron, Color cushion)
        {
            Vector3 outward = new(MathF.Sin(a), 0, MathF.Cos(a)), side = new(outward.Z, 0, -outward.X), at = new(x, 0, z);
            Round(x, z, new[] { (0.19f, 0.43f), (0.205f, 0.445f), (0.2f, 0.462f), (0f, 0.466f) }, 10, Plain(), cushion, 5);
            foreach (float s in new[] { -1f, 1f })
                foreach (float o in new[] { -1f, 1f })
                    Rod(at + side * (0.13f * s) + outward * (0.13f * o) + Vector3.UnitY * 0.44f, at + side * (0.19f * s) + outward * (0.2f * o), 0.012f, 0.011f, 4, iron, White);
            Vector3 B(float s, float y, float back) => at + side * s + outward * (0.17f + back) + Vector3.UnitY * y;
            Bar(new[] { B(-0.17f, 0.45f, 0f), B(-0.18f, 0.72f, 0.05f), B(-0.11f, 0.87f, 0.08f), B(0f, 0.905f, 0.09f), B(0.11f, 0.87f, 0.08f), B(0.18f, 0.72f, 0.05f), B(0.17f, 0.45f, 0f) }, 0.012f, iron);
            Bar(new[] { B(-0.08f, 0.45f, 0f), B(-0.075f, 0.68f, 0.045f), B(0f, 0.78f, 0.06f), B(0.075f, 0.68f, 0.045f), B(0.08f, 0.45f, 0f) }, 0.008f, iron);
        }

        /// <summary>A mast with lines of lamps and pennants to a ring of posts round it, each post with its basket of flowers: a roof of lights over whoever walks under.</summary>
        public void Festoon(Color colour)
        {
            float ring = MathF.Min(w, d) / 2f - 0.25f, top = MathF.Max(5f, h), low = MathF.Min(3.7f, top * 0.6f);
            Art stone = Slab(Hue(200, 192, 178)), iron = Sheen(Hue(46, 60, 58)), lamp = GlowEnamel(Hue(255, 226, 164)), cord = Plain(), basket = ClayArt();
            var second = Hue(248, 240, 222);
            Round(0, 0, new[] { (0.62f, -0.1f), (0.62f, 0.2f), (0.56f, 0.26f), (0.42f, 0.3f), (0.42f, 0.62f), (0.36f, 0.7f), (0.2f, 0.74f) }, 16, stone, White, 4);
            Round(0, 0, new[] { (0.13f, 0.7f), (0.11f, 0.95f), (0.14f, 1.02f), (0.085f, 1.1f), (0.07f, top - 0.5f), (0.12f, top - 0.42f), (0.12f, top - 0.32f), (0.05f, top - 0.26f) }, 12, iron, White, 6);
            Ball(0, top - 0.1f, 0, 0.17f, Hue(226, 184, 84));
            const int posts = 8, spans = 8;
            for (int i = 0; i < posts; i++)
            {
                float a = MathF.Tau * (i + 0.5f) / posts;
                Vector3 foot = new(MathF.Sin(a) * ring, 0, MathF.Cos(a) * ring), head = foot + Vector3.UnitY * low;
                Round(foot.X, foot.Z, new[] { (0.15f, -0.05f), (0.15f, 0.1f), (0.09f, 0.18f), (0.055f, 0.34f), (0.045f, low) }, 8, iron, White, 4);
                Ball(foot.X, low + 0.05f, foot.Z, 0.075f, Hue(226, 184, 84));
                // Its basket, on a hoop two metres up
                var inward = Vector3.Normalize(new Vector3(-foot.X, 0, -foot.Z)); var hung = foot + inward * 0.34f + Vector3.UnitY * 2.15f;
                Bar(new[] { foot + Vector3.UnitY * 2.75f, foot + inward * 0.2f + Vector3.UnitY * 2.9f, hung + Vector3.UnitY * 0.62f }, 0.014f, iron);
                Rod(hung + Vector3.UnitY * 0.62f, hung + Vector3.UnitY * 0.05f, 0.006f, 0.006f, 3, cord, Hue(70, 70, 66));
                Round(hung.X, hung.Z, new[] { (0.03f, 1.95f), (0.15f, 2.02f), (0.21f, 2.16f), (0.19f, 2.17f), (0f, 2.14f) }, 10, basket, White, 5);
                Posy(hung, 0.2f, 6, 9, i * 17 + 5, i % 4);
                // The line up to the mast, and the one on to the next post
                float b = MathF.Tau * (i + 1.5f) / posts;
                Strung(head, new Vector3(0, top - 0.37f, 0), 0.55f, spans, i % 2 == 0 ? colour : second, i % 2 == 0 ? second : colour, cord, lamp);
                Strung(head, new Vector3(MathF.Sin(b) * ring, low, MathF.Cos(b) * ring), 0.4f, 6, colour, second, cord, lamp);
            }
        }

        /// <summary>A cord hung between two points with a lamp at each joint and a pennant between every two.</summary>
        private void Strung(Vector3 a, Vector3 b, float sag, int spans, Color first, Color second, Art cord, Art lamp)
        {
            Vector3 P(float t) => Vector3.Lerp(a, b, t) - Vector3.UnitY * (sag * 4f * t * (1f - t));
            var way = Vector3.Normalize(new Vector3(b.X - a.X, 0, b.Z - a.Z)); var n = new Vector3(way.Z, 0, -way.X);
            Vector2 uv = new(cord.X + cord.Width / 2f, cord.Y + cord.Height / 2f);
            for (int i = 0; i < spans; i++)
            {
                Vector3 p = P((float)i / spans), q = P((float)(i + 1) / spans);
                Rod(p, q, 0.009f, 0.009f, 3, cord, Hue(62, 62, 58));
                Vector3 l = Vector3.Lerp(p, q, 0.3f), r = Vector3.Lerp(p, q, 0.7f), tip = Vector3.Lerp(p, q, 0.5f) - Vector3.UnitY * 0.34f;
                var tint = i % 2 == 0 ? first : second;
                Mesh.Tri(l, tip, r, uv, uv, uv, n, n, n, tint, tint, tint);
                Mesh.Tri(r, tip, l, uv, uv, uv, -n, -n, -n, tint, tint, tint);
                if (i > 0) Orb(p - Vector3.UnitY * 0.07f, new Vector3(0.055f, 0.075f, 0.055f), 6, 4, lamp, White);
            }
        }

        /// <summary>A clipped garden: a stone kerb, a low hedge round it, flowers in bands of one colour each, a clipped cone in every corner and a stone urn of flowers in its middle.</summary>
        public void Parterre()
        {
            float hw = w / 2f, hd = d / 2f;
            Art stone = Slab(Hue(204, 196, 180)), earth = EarthArt(), carved = CarvedStone();
            foreach (float s in new[] { -1f, 1f })
            {
                Box(-hw, hw, -0.15f, 0.2f, s < 0 ? -hd : hd - 0.22f, s < 0 ? -hd + 0.22f : hd, stone, stone, stone, White);
                Box(s < 0 ? -hw : hw - 0.22f, s < 0 ? -hw + 0.22f : hw, -0.15f, 0.2f, -hd + 0.22f, hd - 0.22f, null, stone, stone, White);
                Clipped(-hw + 0.3f, hw - 0.3f, 0f, 0.5f, s < 0 ? -hd + 0.3f : hd - 0.68f, s < 0 ? -hd + 0.68f : hd - 0.3f, 7 + (int)s);
                Clipped(s < 0 ? -hw + 0.3f : hw - 0.68f, s < 0 ? -hw + 0.68f : hw - 0.3f, 0f, 0.5f, -hd + 0.68f, hd - 0.68f, 11 + (int)s);
            }
            Box(-hw + 0.2f, hw - 0.2f, 0f, 0.12f, -hd + 0.2f, hd - 0.2f, null, null, earth, White);
            // The bands: ring after ring in from the hedge, a colour each
            float inX = hw - 0.95f, inZ = hd - 0.95f, urn = MathF.Min(1.15f, MathF.Min(inX, inZ) * 0.55f);
            var rolls = new Rolls((int)(w * 31 + d * 7));
            int bands = Math.Max(1, (int)((MathF.Min(inX, inZ) - urn) / 0.5f));
            for (int k = 0; k < bands; k++)
            {
                float x = inX - k * 0.5f, z = inZ - k * 0.5f, round = 4f * (x + z);
                int count = Math.Min(90, (int)(round / 0.27f));
                for (int i = 0; i < count; i++)
                {
                    float at = (i + 0.5f) / count * round;
                    var p = at < 2 * x ? new Vector3(-x + at, 0, z) : at < 2 * x + 2 * z ? new Vector3(x, 0, z - (at - 2 * x)) : at < 4 * x + 2 * z ? new Vector3(x - (at - 2 * x - 2 * z), 0, -z) : new Vector3(-x, 0, -z + (at - 4 * x - 2 * z));
                    // (the corners are the cones')
                    if (MathF.Abs(p.X) > inX - 0.75f && MathF.Abs(p.Z) > inZ - 0.75f) continue;
                    p += new Vector3(rolls.In(-0.08f, 0.08f), 0, rolls.In(-0.08f, 0.08f));
                    var n = Vector3.Normalize(new Vector3(rolls.In(-0.4f, 0.4f), 1f, rolls.In(-0.4f, 0.4f)));
                    var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitZ, n)); var up = Vector3.Cross(n, side);
                    float leaf = rolls.In(0.14f, 0.2f), petal = rolls.In(0.085f, 0.115f);
                    if (i % 2 == 0) Card(p + Vector3.UnitY * 0.2f, side * leaf, up * leaf, TuftArt(i % 3), White, Vector3.UnitY);
                    Card(p + Vector3.UnitY * rolls.In(0.28f, 0.36f), side * petal, up * petal, BlossomArt((k + (int)w) % 4), White, Vector3.Normalize(n + Vector3.UnitY));
                }
            }
            if (MathF.Min(hw, hd) > 1.9f)
                foreach (float x in new[] { -1f, 1f })
                    foreach (float z in new[] { -1f, 1f }) Cone(x * (inX - 0.3f), z * (inZ - 0.3f), 0.42f, 1.35f, 5 + (int)(x * 2 + z));
            Round(0, 0, new[] { (urn * 0.62f, 0f), (urn * 0.62f, 0.26f), (urn * 0.5f, 0.32f), (urn * 0.26f, 0.44f), (urn * 0.22f, 0.66f), (urn * 0.34f, 0.76f), (urn * 0.72f, 0.94f), (urn * 0.86f, 1.12f), (urn * 0.95f, 1.16f), (urn * 0.95f, 1.24f), (urn * 0.84f, 1.24f), (urn * 0.8f, 1.16f) }, 20, carved, White, 5);
            Disc(0, 0, urn * 0.82f, 1.17f, 16, earth, White);
            Posy(new(0, 1.2f, 0), urn * 0.85f, 16, 26, 91);
        }

        /// <summary>A clipped cone of leaves: a dark heart with tufts laid over it like scales.</summary>
        private void Cone(float x, float z, float r, float high, int seed)
        {
            var heart = kit.Face("mon.s.heart", 16, 16, c => c.Rect(0, 0, 16, 16, new Color(38, 74, 36, 255)));
            Round(x, z, new[] { (r * 0.5f, 0.05f), (r * 0.86f, 0.22f), (r * 0.8f, 0.4f), (0.05f, high - 0.04f), (0f, high) }, 10, heart, White, 5);
            var rolls = new Rolls(seed);
            const int tufts = 38;
            for (int i = 0; i < tufts; i++)
            {
                float t = 1f - MathF.Sqrt((i + 0.5f) / tufts), a = i * 2.39996f, q = r * (1f - t) * 0.98f + 0.03f;
                var n = Vector3.Normalize(new Vector3(MathF.Sin(a), r / high, MathF.Cos(a)));
                var side = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, n)); var up = Vector3.Cross(n, side);
                up = Vector3.Normalize(up + n * 0.45f);
                float size = rolls.In(0.12f, 0.17f) * (1f - t * 0.35f);
                byte shade = (byte)(186 + 60 * t + rolls.In(-14f, 9f));
                Card(new Vector3(x + MathF.Sin(a) * q, 0.18f + t * (high - 0.22f), z + MathF.Cos(a) * q), side * size, up * size, TuftArt(i % 3), new Color(shade, shade, shade, (byte)255), n);
            }
        }

        /// <summary>A column of posters: an iron foot, a drum with three bills pasted round it, and a hood with a gilt knob.</summary>
        public void PosterColumn(Color colour)
        {
            float r = MathF.Min(MathF.Min(w, d) / 2f, 0.75f), top = MathF.Max(2.6f, MathF.Min(h, 3.6f));
            Art iron = Sheen(Dim(colour, 0.62f)), paper = Plain(), glow = GlowEnamel(Hue(255, 236, 188));
            Round(0, 0, new[] { (r, -0.1f), (r, 0.16f), (r * 0.92f, 0.24f), (r * 0.86f, 0.5f), (r * 0.9f, 0.56f) }, 20, iron, White, 5);
            Round(0, 0, new[] { (r * 0.84f, 0.5f), (r * 0.84f, top - 0.75f) }, 20, paper, Hue(226, 218, 200), 5);
            Round(0, 0, new[] { (r * 0.87f, top - 0.78f), (r * 0.87f, top - 0.6f) }, 20, glow, White, 5);
            Round(0, 0, new[] { (r * 0.9f, top - 0.62f), (r * 1.08f, top - 0.56f), (r * 1.1f, top - 0.48f), (r * 0.98f, top - 0.38f), (r * 0.7f, top - 0.2f), (r * 0.3f, top - 0.08f), (0.06f, top - 0.04f) }, 20, iron, White, 5);
            Ball(0, top + 0.02f, 0, 0.08f, Hue(226, 184, 84));
            float y0 = 0.68f, y1 = top - 0.9f;
            for (int k = 0; k < 3; k++)
            {
                var bill = Bill(k);
                const int parts = 5;
                float from = MathF.Tau * k / 3f - 0.86f, step = 1.72f / parts, q = r * 0.85f + 0.004f;
                for (int i = 0; i < parts; i++)
                {
                    float a0 = from + step * i, a1 = a0 + step; Vector3 P(float a, float y) => new(MathF.Sin(a) * q, y, MathF.Cos(a) * q);
                    var n = new Vector3(MathF.Sin((a0 + a1) / 2f), 0, MathF.Cos((a0 + a1) / 2f));
                    QPart(P(a0, y0), P(a1, y0), P(a1, y1), P(a0, y1), bill, (float)i / parts, (float)(i + 1) / parts, 0f, 1f, White, n);
                }
            }
        }

        /// <summary>A bill of ours: a bandstand under stars, hills at sunrise, a cup that steams.</summary>
        private Art Bill(int look) => Lay("bill." + look, 144, 176, (x, y) =>
        {
            float u = (x - 71.5f) / 72f, v = y / 175f;
            if (x < 5 || x > 138 || y < 5 || y > 170) return Hue(246, 240, 224);
            // (words are bars at this size: a heading and two lines)
            bool Word(int top, int tall, int half) => y >= top && y < top + tall && MathF.Abs(x - 71.5f) < half && (x + y / 40 * 7) % 13 > 2;
            switch (look)
            {
                case 0:
                {
                    var night = PixelCanvas.Mix(Hue(34, 38, 84), Hue(150, 74, 112), Smooth(0.2f, 0.85f, v));
                    if (Word(18, 13, 52) || Word(150, 6, 40)) return Hue(252, 224, 140);
                    float roof = 0.5f + 0.28f * MathF.Abs(u) * MathF.Abs(u) * 2.2f;
                    if (MathF.Abs(u) < 0.62f && v > roof && v < 0.62f) return ((int)MathF.Floor((u + 1f) * 9f) & 1) == 0 ? Hue(222, 66, 62) : Hue(250, 238, 216);
                    if (v is >= 0.62f and < 0.78f && MathF.Abs(u) < 0.56f) return MathF.Abs(MathF.IEEERemainder(u, 0.22f)) < 0.018f ? Hue(250, 238, 216) : PixelCanvas.Mix(Hue(255, 214, 130), night, 0.35f);
                    if (v is >= 0.78f and < 0.83f && MathF.Abs(u) < 0.62f) return Hue(250, 238, 216);
                    return Dice(x / 3, y / 3, 17) > 0.985f && v < 0.46f ? Hue(255, 246, 214) : night;
                }
                case 1:
                {
                    if (Word(20, 12, 46) || Word(152, 6, 48)) return Hue(255, 250, 236);
                    float sun = MathF.Sqrt(u * u + (v - 0.46f) * (v - 0.46f) * 5.9f);
                    float far = 0.55f + 0.05f * MathF.Sin(u * 5f + 1f), near = 0.68f + 0.06f * MathF.Sin(u * 3.4f + 2.6f), close = 0.8f + 0.03f * MathF.Sin(u * 4.2f);
                    if (v > close) return Hue(30, 92, 84);
                    if (v > near) return Hue(56, 138, 104);
                    if (v > far) return Hue(118, 178, 128);
                    return sun < 0.34f ? Hue(255, 244, 206) : PixelCanvas.Mix(Hue(255, 186, 96), Hue(236, 98, 84), Smooth(0f, 0.5f, 0.5f - v));
                }
                default:
                {
                    if (Word(18, 14, 54) || Word(148, 6, 34) || Word(158, 5, 46)) return Hue(70, 42, 34);
                    float cup = 0.33f - 0.12f * Smooth(0.5f, 0.78f, v);
                    if (v is > 0.5f and < 0.76f && MathF.Abs(u) < cup) return u < -cup * 0.4f ? Hue(214, 226, 226) : Hue(250, 250, 246);
                    float ring = MathF.Sqrt((u - 0.33f) * (u - 0.33f) + (v - 0.6f) * (v - 0.6f) * 5.9f);
                    if (ring is > 0.1f and < 0.16f && u > 0.28f) return Hue(250, 250, 246);
                    if (v is > 0.76f and < 0.8f && MathF.Abs(u) < 0.5f) return Hue(250, 250, 246);
                    foreach (float s in new[] { -0.14f, 0f, 0.14f }) if (v is > 0.3f and < 0.47f && MathF.Abs(u - s - 0.04f * MathF.Sin(v * 40f)) < 0.016f) return Hue(250, 236, 214);
                    return PixelCanvas.Mix(Hue(236, 176, 92), Hue(214, 128, 66), v);
                }
            }
        });

        /// <summary>A long pool: a broad low rim to sit on, clear water, and jets down its middle.</summary>
        public void LongPool()
        {
            float hw = w / 2f, hd = d / 2f;
            const float rim = 0.42f, wide = 0.46f;
            Art stone = Slab(Hue(208, 202, 190)), tiles = Lay("pool.tiles", 64, 32, (x, y) => x % 16 == 0 || y % 16 == 0 ? Hue(196, 214, 214) : (x / 16 + y / 16) % 2 == 0 ? Hue(44, 122, 150) : Hue(70, 158, 176)), water = PoolArt();
            foreach (float s in new[] { -1f, 1f })
            {
                Pillow(-hw, hw, -0.1f, rim, s < 0 ? -hd : hd - wide, s < 0 ? -hd + wide : hd, 0.05f, stone, White);
                Pillow(s < 0 ? -hw : hw - wide, s < 0 ? -hw + wide : hw, -0.1f, rim, -hd + 0.03f, hd - 0.03f, 0.05f, stone, White);
                // (the inner faces are tiled)
                Vector3 a = new(-hw + wide - 0.01f, 0.02f, s * (hd - wide + 0.01f)), b = new(hw - wide + 0.01f, 0.02f, s * (hd - wide + 0.01f)), up = new(0, rim - 0.07f, 0);
                if (s > 0) Q(b, a, a + up, b + up, tiles, White, -Vector3.UnitZ); else Q(a, b, b + up, a + up, tiles, White, Vector3.UnitZ);
            }
            float iw = hw - wide, id = hd - wide;
            int nx = Math.Max(1, (int)MathF.Round(iw)), nz = Math.Max(1, (int)MathF.Round(id));
            for (int i = 0; i < nx; i++)
                for (int k = 0; k < nz; k++)
                {
                    float x0 = -iw + 2f * iw * i / nx, x1 = -iw + 2f * iw * (i + 1) / nx, z0 = -id + 2f * id * k / nz, z1 = -id + 2f * id * (k + 1) / nz;
                    // (every other square mirrored, so its rings meet)
                    float u0 = i % 2, v0 = k % 2;
                    QPart(new(x0, 0.3f, z1), new(x1, 0.3f, z1), new(x1, 0.3f, z0), new(x0, 0.3f, z0), water, 0.15f + 0.7f * u0, 0.85f - 0.7f * u0, 0.15f + 0.7f * v0, 0.85f - 0.7f * v0, White, Vector3.UnitY);
                }
            bool long_ = w >= d;
            float run = (long_ ? iw : id) - 0.9f;
            int jets = Math.Max(1, (int)(run * 2f / 1.9f) + 1);
            for (int i = 0; i < jets; i++)
            {
                float t = jets == 1 ? 0f : -run + 2f * run * i / (jets - 1), high = 1.15f + 0.75f * MathF.Cos((float)(jets == 1 ? 0f : t / run) * MathF.PI / 2f);
                Jet(long_ ? t : 0f, long_ ? 0f : t, 0.3f, high);
            }
        }

        /// <summary>A jet of water: a white plume of three cards crossed, broader and torn at its head, with foam at its foot.</summary>
        private void Jet(float x, float z, float foot, float high)
        {
            var plume = kit.Face("mon.p.plume", 48, 96, c =>
            {
                var rolls = new Rolls(87);
                for (int y = 0; y < 96; y++)
                    for (int x_ = 0; x_ < 48; x_++)
                    {
                        float t = 1f - y / 95f, px = MathF.Abs(x_ - 23.5f) / 23.5f;
                        // The column goes up narrow, opens like a plume and falls back round itself in drops
                        float column = 0.1f + 0.1f * t, fall = 0.26f + 0.6f * MathF.Pow(MathF.Max(0f, MathF.Sin(MathF.PI * MathF.Min(1f, t * 0.86f + 0.2f))), 0.6f) * (1f - 0.45f * t);
                        float torn = MathF.Sin(x_ * 1.7f + MathF.Sin(y * 0.2f) * 2f) * 0.5f + 0.5f;
                        bool wet = px < column && t < 0.93f || px < fall && torn > 0.55f + 0.35f * px && rolls.Next() > 0.3f && t < 0.97f - px * 0.35f;
                        var tone = PixelCanvas.Mix(new Color(196, 230, 242, 255), new Color(252, 255, 255, 255), Math.Clamp(1.2f - px * 1.4f, 0f, 1f));
                        c.SetRaw(x_, y, wet ? tone : new Color((byte)226, (byte)242, (byte)248, (byte)0));
                    }
            });
            for (int i = 0; i < 3; i++)
            {
                float a = MathF.PI * i / 3f + x * 0.7f + z * 0.4f;
                Card(new Vector3(x, foot + high / 2f, z), new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * (high * 0.27f), Vector3.UnitY * (high / 2f), plume, White, Vector3.UnitY);
            }
            float f = 0.24f + high * 0.12f;
            Q(new(x - f, foot + 0.012f, z + f), new(x + f, foot + 0.012f, z + f), new(x + f, foot + 0.012f, z - f), new(x - f, foot + 0.012f, z - f), FoamArt(), White, Vector3.UnitY);
        }

        /// <summary>A tree's place in the paving: a square kerb, dark earth, and a few leaves and flowers in its corners.</summary>
        public void TreePit(float half, int seed)
        {
            var stone = CarvedStone();
            const float wide = 0.13f, high = 0.11f;
            foreach (float s in new[] { -1f, 1f })
            {
                Box(-half, half, -0.12f, high, s < 0 ? -half : half - wide, s < 0 ? -half + wide : half, stone, stone, stone, White);
                Box(s < 0 ? -half : half - wide, s < 0 ? -half + wide : half, -0.12f, high, -half + wide, half - wide, null, stone, stone, White);
            }
            float e = half - wide + 0.01f;
            Q(new(-e, 0.06f, e), new(e, 0.06f, e), new(e, 0.06f, -e), new(-e, 0.06f, -e), EarthArt(), White, Vector3.UnitY);
            for (int i = 0; i < 4; i++)
            {
                float a = MathF.PI / 4f + MathF.PI / 2f * i;
                Posy(new(MathF.Sin(a) * e * 0.95f, 0.08f, MathF.Cos(a) * e * 0.95f), 0.2f, 3, i % 2 == seed % 2 ? 4 : 1, seed + i * 3, (seed + i / 2) % 4);
            }
        }

        /// <summary>Woven cloth: a fine weave with a seam down each side.</summary>
        private Art ClothArt() => Lay("cloth.gore", 32, 32, (x, y) =>
        {
            float v = 0.95f + 0.05f * ((x + y) & 1) - (x is 0 or 31 ? 0.1f : 0f) - 0.05f * Dice(x, y, 5);
            byte b = (byte)(255 * MathF.Min(1f, v));
            return new Color(b, b, b, (byte)255);
        });
    }
}
