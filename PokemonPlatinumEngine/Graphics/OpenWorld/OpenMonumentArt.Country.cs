using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The country's pieces (2026-12-26; style guide, "Monuments", "Along the roads"): what stands beside a road between
/// two towns, where there was only grass: a windmill, a wind turbine, an old watchtower fallen in, a wayside shrine,
/// rows of vines, a patch of sunflowers, bales, beehives, a woodpile, a picnic table and a scarecrow. Our own designs,
/// round where the things are round, their leaves and flowers cut out of cards as the street's are.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>A small number of a piece's own from where it stands, so that no two of a kind are one another's copy.</summary>
    private static int SeedOf(float x, float z) => Math.Abs((int)MathF.Round(x * 31f) + (int)MathF.Round(z * 17f)) % 997;

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- the great ones

        /// <summary>A windmill: a tapering tower (whitewashed, or of dark boards where <paramref name="wooden"/>), a cap that turns, four sails of lattice and cloth on its front.</summary>
        public void Windmill(bool wooden)
        {
            float r = MathF.Min(w, d) / 2f - 0.4f, top = 7.6f;
            var wall = wooden ? BoardWallArt() : LimewashArt();
            var stone = RubbleArt();
            Round(0, 0, new[] { (r + 0.22f, -0.4f), (r + 0.2f, 0.7f), (r + 0.04f, 0.8f) }, 20, stone, White, 5);
            Round(0, 0, new[] { (r, 0.7f), (r * 0.9f, 3.4f), (r * 0.8f, top) }, 20, wall, White, 5);
            Round(0, 0, new[] { (r * 0.8f, top - 0.05f), (r * 0.92f, top + 0.05f), (r * 0.94f, top + 0.25f), (r * 0.6f, top + 1.7f), (r * 0.2f, top + 2.8f), (0f, top + 3.0f) }, 20, LapArt(), White, 5);
            Round(0, 0, new[] { (0.06f, top + 2.9f), (0.06f, top + 3.3f), (0.14f, top + 3.4f), (0f, top + 3.55f) }, 8, IronArt(), White, 4);
            // Its door in the front, two windows up the tower, each a plate just proud of the round wall
            var wood = PlankArt();
            float Wall(float y) => r * (1f - 0.2f * Math.Clamp((y - 0.7f) / (top - 0.7f), 0f, 1f));
            Box(-0.62f, 0.62f, 0, 2.25f, Wall(0.8f) - 0.25f, Wall(0.8f) + 0.12f, stone, stone, stone, White);
            Box(-0.45f, 0.45f, 0, 2.05f, Wall(0.8f), Wall(0.8f) + 0.16f, MillDoorArt(), wood, wood, White);
            foreach (float y in new[] { 3.4f, 5.4f })
            {
                float z = Wall(y);
                Box(-0.36f, 0.36f, y, y + 0.95f, z - 0.3f, z + 0.06f, stone, stone, stone, White);
                Box(-0.24f, 0.24f, y + 0.12f, y + 0.83f, z - 0.2f, z + 0.09f, MillWindowArt(), stone, stone, White);
            }
            // The shaft and the sails: four stocks, each with its lattice to one side and cloth over two thirds of it
            float hub = top + 0.75f, out_ = r * 0.8f + 1.0f;
            Bar(new Vector3[] { new(0, hub, 0), new(0, hub, out_ + 0.25f) }, 0.17f, wood);
            float length = MathF.Min(5.9f, hub - 1.2f);
            var lattice = LatticeArt();
            for (int i = 0; i < 4; i++)
            {
                float a = 0.42f + MathF.PI / 2f * i;
                var along = new Vector3(MathF.Sin(a), MathF.Cos(a), 0);
                var side = new Vector3(along.Y, -along.X, 0);
                var from = new Vector3(0, hub, out_);
                Bar(new[] { from, from + along * length }, 0.075f, wood);
                // Pitched a little to the wind
                var pitched = Vector3.Normalize(side + new Vector3(0, 0, -0.18f));
                var n = Vector3.Normalize(new Vector3(0.18f * side.X, 0.18f * side.Y, 1f));
                Card(from + along * (length * 0.58f) + pitched * 0.62f, pitched * 0.62f, along * (length * 0.41f), lattice, White, n);
            }
        }

        /// <summary>A wind turbine: a slim white tower, its housing and three long blades.</summary>
        public void WindTurbine()
        {
            var paint = kit.Face("mon.k.white", 32, 32, c =>
            {
                for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) c.SetRaw(x, y, PixelCanvas.Mix(new Color(236, 240, 242, 255), new Color(200, 208, 214, 255), (y / 31f) * 0.55f));
            });
            float top = MathF.Max(18f, h - 13f);
            Round(0, 0, new[] { (1.35f, -0.4f), (1.35f, 0.25f), (0.98f, 0.3f), (0.86f, top * 0.4f), (0.52f, top) }, 18, paint, White, 9);
            Box(-0.34f, 0.34f, 0.3f, 2.1f, 0.6f, 1.04f, MillDoorArt(), paint, paint, new Color(206, 214, 220, 255));
            Bar(new Vector3[] { new(0, top + 0.25f, -1.7f), new(0, top + 0.3f, -0.6f), new(0, top + 0.3f, 1.1f) }, 0.62f, paint);
            var hub = new Vector3(0, top + 0.3f, 1.35f);
            Bar(new[] { hub - new Vector3(0, 0, 0.3f), hub, hub + new Vector3(0, 0, 0.45f) }, 0.4f, paint);
            for (int i = 0; i < 3; i++)
            {
                float a = 0.5f + MathF.Tau * i / 3f;
                var along = new Vector3(MathF.Sin(a), MathF.Cos(a), 0);
                var side = new Vector3(along.Y, -along.X, 0);
                // A blade: a kite section that swells near its root and thins to its tip
                (float T, float W, float K)[] cuts = { (0.4f, 0.24f, 0.22f), (2.0f, 0.62f, 0.2f), (6.5f, 0.42f, 0.11f), (11.6f, 0.12f, 0.03f) };
                for (int k = 0; k + 1 < cuts.Length; k++)
                {
                    Vector3[] Cut((float T, float W, float K) q) => new[]
                    {
                        hub + along * q.T - side * q.W * 0.45f, hub + along * q.T + new Vector3(0, 0, q.K), hub + along * q.T + side * q.W, hub + along * q.T - new Vector3(0, 0, q.K)
                    };
                    var (p, q) = (Cut(cuts[k]), Cut(cuts[k + 1]));
                    for (int j = 0; j < 4; j++)
                    {
                        int m = (j + 1) % 4;
                        var mid = (p[j] + p[m]) / 2f - (hub + along * cuts[k].T);
                        var n = Vector3.Normalize(mid - along * Vector3.Dot(mid, along));
                        // (Wound by the way it looks)
                        var cross = Vector3.Cross(p[m] - p[j], q[j] - p[j]);
                        if (Vector3.Dot(cross, n) > 0) Q(p[j], p[m], q[m], q[j], paint, White, n); else Q(p[m], p[j], q[j], q[m], paint, White, n);
                    }
                }
            }
        }

        /// <summary>An old watchtower fallen in: a ring of rubble broken from its full height down to nothing, its doorway, and stones about its foot.</summary>
        public void OldTower(int seed)
        {
            const int sides = 28;
            float r = MathF.Min(w, d) / 2f - 0.8f, thick = 0.75f, full = MathF.Max(4.5f, h);
            var rolls = new Rolls(seed + 11);
            var stone = RubbleArt();
            float turn = rolls.In(0f, MathF.Tau);
            var tops = new float[sides];
            for (int i = 0; i < sides; i++)
            {
                float t = 0.5f + 0.5f * MathF.Cos(MathF.Tau * i / sides - turn);
                tops[i] = MathF.Round((0.5f + full * MathF.Pow(t, 1.5f) * rolls.In(0.86f, 1f)) / 0.35f) * 0.35f;
            }
            for (int i = 0; i < sides; i++)
            {
                float a0 = MathF.Tau * i / sides, a1 = MathF.Tau * (i + 1) / sides, am = (a0 + a1) / 2f;
                bool door = i is 0 or sides - 1;                  // the doorway looks out of the front
                float low = door ? 2.3f : -0.5f, high = tops[i];
                if (door && high < 3f) continue;
                Vector3 P(float a, float q, float y) => new(MathF.Sin(a) * q, y, MathF.Cos(a) * q);
                var n = new Vector3(MathF.Sin(am), 0, MathF.Cos(am));
                float u0 = i % 4 / 4f, u1 = u0 + 0.25f;
                for (float y = low; y < high; y += 2.4f)
                {
                    float y1 = MathF.Min(high, y + 2.4f), v = 1f - (y1 - y) / 2.4f;
                    QPart(P(a0, r, y), P(a1, r, y), P(a1, r, y1), P(a0, r, y1), stone, u0, u1, v, 1f, White, n);
                    QPart(P(a1, r - thick, y), P(a0, r - thick, y), P(a0, r - thick, y1), P(a1, r - thick, y1), stone, u0, u1, v, 1f, new Color(206, 206, 206, 255), -n);
                }
                QPart(P(a0, r, high), P(a1, r, high), P(a1, r - thick, high), P(a0, r - thick, high), stone, u0, u1, 0f, 0.3f, White, Vector3.UnitY);
                if (door) QPart(P(a0, r - thick, low), P(a1, r - thick, low), P(a1, r, low), P(a0, r, low), stone, u0, u1, 0f, 0.3f, new Color(150, 150, 150, 255), -Vector3.UnitY);
                // The broken ends of the wall, where it steps up to its neighbour
                float next = tops[(i + 1) % sides];
                bool doorNext = (i + 1) % sides is 0 or sides - 1;
                if (MathF.Abs(next - high) > 0.05f && !door && !doorNext)
                {
                    float lo = MathF.Min(next, high), hi = MathF.Max(next, high);
                    var t = new Vector3(MathF.Cos(a1), 0, -MathF.Sin(a1)) * (next > high ? -1f : 1f);
                    if (next > high) QPart(P(a1, r - thick, lo), P(a1, r, lo), P(a1, r, hi), P(a1, r - thick, hi), stone, 0f, 0.3f, 0f, 0.4f, White, t);
                    else QPart(P(a1, r, lo), P(a1, r - thick, lo), P(a1, r - thick, hi), P(a1, r, hi), stone, 0f, 0.3f, 0f, 0.4f, White, t);
                }
            }
            // The doorway's jambs
            foreach (int s in new[] { 1, -1 })
            {
                float a = MathF.Tau / sides * s;
                Vector3 P(float q, float y) => new(MathF.Sin(a) * q, y, MathF.Cos(a) * q);
                var n = new Vector3(-s * MathF.Cos(a), 0, s * MathF.Sin(a));
                if (s > 0) QPart(P(r, -0.5f), P(r - thick, -0.5f), P(r - thick, 2.3f), P(r, 2.3f), stone, 0f, 0.3f, 0f, 1f, White, n);
                else QPart(P(r - thick, -0.5f), P(r, -0.5f), P(r, 2.3f), P(r - thick, 2.3f), stone, 0f, 0.3f, 0f, 1f, White, n);
            }
            // Fallen stones on the low side, and what has rooted on the wall's top
            for (int i = 0; i < 11; i++)
            {
                float a = turn + MathF.PI + rolls.In(-1.3f, 1.3f), q = r + rolls.In(-1.6f, 0.7f), s = rolls.In(0.16f, 0.36f);
                float x = MathF.Sin(a) * q, z = MathF.Cos(a) * q;
                Box(x - s, x + s, -0.2f, s * rolls.In(0.8f, 1.5f), z - s * 0.8f, z + s * 0.8f, stone, stone, stone, White);
            }
            for (int i = 0; i < 16; i++)
            {
                int k = (int)(rolls.Next() * sides) % sides;
                if (tops[k] < 0.8f || k is 0 or sides - 1) continue;
                float a = MathF.Tau * (k + 0.5f) / sides;
                var n = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                var side = new Vector3(n.Z, 0, -n.X);
                float s = rolls.In(0.3f, 0.5f);
                for (int j = 0; j < 3; j++)
                    Card(n * (r + 0.05f - j * 0.02f) + side * rolls.In(-0.2f, 0.2f) + new Vector3(0, tops[k] + 0.05f - j * s * 1.1f, 0), side * s, Vector3.Normalize(Vector3.UnitY + n * -0.12f) * s, TuftArt((i + j) % 3), new Color(214, 214, 190, 255), Vector3.Normalize(n + Vector3.UnitY * 0.6f));
            }
        }

        // ---------------------------------------------------------------- the small ones

        /// <summary>A dry-stone wall along the box's width: field stones in rough courses, leaning in a little as they rise, and a row of stones on edge along the top, each its own.</summary>
        public void StoneWall()
        {
            var stone = RubbleArt();
            float hw = w / 2f, high = MathF.Min(h, 1.3f) - 0.2f, foot = MathF.Min(d / 2f, 0.36f), head = foot * 0.72f;
            var rolls = new Rolls((int)(w * 7f + h * 100f));
            for (float x = -hw; x < hw - 0.01f; x += 2.6f)
            {
                float x1 = MathF.Min(hw, x + 2.6f), u = (x1 - x) / 2.6f, v = high / 2.6f;
                var lean = Vector3.Normalize(new Vector3(0, foot - head, high));
                QPart(new(x, -0.3f, foot), new(x1, -0.3f, foot), new(x1, high, head), new(x, high, head), stone, 0f, u, 0.5f - v * 0.5f, 0.5f + v * 0.5f + 0.1f, White, lean);
                QPart(new(x1, -0.3f, -foot), new(x, -0.3f, -foot), new(x, high, -head), new(x1, high, -head), stone, 0f, u, 0.5f - v * 0.5f, 0.5f + v * 0.5f + 0.1f, White, lean with { Z = -lean.Z });
            }
            foreach (int s in new[] { 1, -1 })
            {
                Vector3 a = new(hw * s, -0.3f, foot * s), b = new(hw * s, -0.3f, -foot * s), c = new(hw * s, high, -head * s), e = new(hw * s, high, head * s);
                QPart(a, b, c, e, stone, 0f, foot, 0.1f, 0.1f + high / 2.6f, White, new(s, 0, 0));
            }
            // The coping: stones set on edge, leaning on one another
            for (float x = -hw; x < hw - 0.05f;)
            {
                float wide = MathF.Min(hw - x, rolls.In(0.13f, 0.24f)), tall = rolls.In(0.13f, 0.23f), deep = head * rolls.In(0.92f, 1.12f), lean = rolls.In(0.01f, 0.06f), u = rolls.In(0f, 0.8f), tuck = 0.72f;
                byte t = (byte)rolls.In(196, 255);
                var tone = new Color(t, t, (byte)(t * 0.97f), (byte)255);
                float a = x + 0.008f, b = x + wide - 0.008f, y0 = high - 0.03f, y1 = high + tall;
                Vector3 f0 = new(a, y0, deep), f1 = new(b, y0, deep), g0 = new(a + lean, y1, deep * tuck), g1 = new(b + lean, y1, deep * tuck);
                Vector3 b0 = f0 with { Z = -deep }, b1 = f1 with { Z = -deep }, h0 = g0 with { Z = -deep * tuck }, h1 = g1 with { Z = -deep * tuck };
                QPart(f0, f1, g1, g0, stone, u, u + 0.09f, 0.3f, 0.4f, tone, Vector3.Normalize(new Vector3(0, 0.3f, 1f)));
                QPart(b1, b0, h0, h1, stone, u, u + 0.09f, 0.3f, 0.4f, tone, Vector3.Normalize(new Vector3(0, 0.3f, -1f)));
                QPart(g0, g1, h1, h0, stone, u, u + 0.09f, 0.4f, 0.6f, tone, Vector3.UnitY);
                QPart(b0, f0, g0, h0, stone, u, u + 0.2f, 0.4f, 0.5f, tone, -Vector3.UnitX);
                QPart(f1, b1, h1, g1, stone, u, u + 0.2f, 0.4f, 0.5f, tone, Vector3.UnitX);
                x += wide;
            }
            // Tufts at its foot, where nobody mows
            for (int i = 0; i < (int)(w * 1.6f); i++)
            {
                float s = rolls.In(0.12f, 0.22f), side = i % 2 == 0 ? 1f : -1f;
                Card(new Vector3(rolls.In(-hw, hw), s * 0.7f, side * (foot + 0.04f)), new Vector3(s, 0, 0), new Vector3(0, s, side * 0.05f), TuftArt(i % 3), new Color(226, 230, 200, 255), Vector3.Normalize(new Vector3(0, 1f, side)));
            }
        }

        /// <summary>A fence of split rails: posts cut to a point and three rails between them, none quite straight.</summary>
        public void Fence()
        {
            float hw = w / 2f;
            var rolls = new Rolls((int)(w * 13f + h * 100f));
            var bark = BarkArt();
            var split = PlankArt();
            int bays = Math.Max(1, (int)MathF.Round(w / 2f));
            for (int i = 0; i <= bays; i++)
            {
                float x = Math.Clamp(-hw + i * w / bays, -hw + 0.06f, hw - 0.06f), lean = rolls.In(-0.03f, 0.03f), high = rolls.In(1.05f, 1.2f);
                Round(x, 0, new[] { (0.075f, -0.3f), (0.07f, high - 0.12f), (0.0f, high + 0.03f) }, 8, bark, White, 4);
                if (i == bays) break;
                float next = Math.Clamp(-hw + (i + 1) * w / bays, -hw + 0.06f, hw - 0.06f);
                foreach (float y in new[] { 0.3f, 0.6f, 0.9f })
                {
                    float a = y + rolls.In(-0.035f, 0.035f), b = y + rolls.In(-0.035f, 0.035f), sag = rolls.In(0f, 0.035f), t = 0.045f, z = 0.07f + lean;
                    Vector3 p = new(x - 0.12f, a, z), q = new(next + 0.12f, b, z), m = (p + q) / 2f - new Vector3(0, sag, 0);
                    foreach (var (from, to) in new[] { (p, m), (m, q) })
                    {
                        var up = new Vector3(0, t, 0);
                        var back = new Vector3(0, 0, -0.045f);
                        Q(from - up, to - up, to + up, from + up, split, White, Vector3.UnitZ);
                        Q(to - up + back, from - up + back, from + up + back, to + up + back, split, White, -Vector3.UnitZ);
                        Q(from + up, to + up, to + up + back, from + up + back, split, White, Vector3.UnitY);
                    }
                }
            }
        }

        /// <summary>A fingerpost: a white post with a cap, three painted arms cut to a point, each its own way and height.</summary>
        public void Signpost()
        {
            var board = kit.Face("mon.k.finger", 96, 20, c =>
            {
                var rolls = new Rolls(61);
                for (int y = 0; y < 20; y++)
                    for (int x = 0; x < 96; x++)
                    {
                        // (Cut to a point at its end, a line round the edge, a word nobody can read from the road)
                        float point = 95f - MathF.Abs(y - 9.5f) * 0.95f;
                        if (x > point) { c.SetRaw(x, y, new Color(96, 66, 42, 0)); continue; }
                        bool rim = x < 2 || y is < 2 or > 17 || x > point - 2.5f;
                        float grain = MathF.Sin((y + 1.2f * MathF.Sin(x * 0.08f)) * 1.9f) * 0.5f + 0.5f;
                        c.SetRaw(x, y, rim ? new Color(98, 64, 40, 255) : PixelCanvas.Mix(new Color(188, 138, 88, 255), new Color(160, 110, 68, 255), grain * 0.7f));
                    }
                for (int x = 9; x < 74;)
                {
                    int wide = 3 + (int)rolls.In(0, 3), low = rolls.Next() < 0.3f ? 5 : 7;
                    if (rolls.Next() < 0.86f)
                        for (int y = low; y < 13; y++)
                            for (int i = 0; i < wide; i++)
                                if (i == 0 || y == 12 && rolls.Next() < 0.7f || y == low && rolls.Next() < 0.6f || i == wide - 1 && rolls.Next() < 0.6f) c.SetRaw(x + i, y, new Color(58, 38, 26, 255));
                    x += wide + 2;
                }
            });
            var post = kit.Face("mon.k.post", 16, 64, c =>
            {
                for (int y = 0; y < 64; y++) for (int x = 0; x < 16; x++) c.SetRaw(x, y, PixelCanvas.Mix(new Color(158, 112, 72, 255), new Color(112, 76, 48, 255), (MathF.Sin(x * 1.4f + MathF.Sin(y * 0.12f)) * 0.5f + 0.5f) * 0.6f + (y > 52 ? 0.25f : 0f)));
            });
            Round(0, 0, new[] { (0.1f, -0.3f), (0.085f, 0.1f), (0.075f, 2.45f), (0.11f, 2.48f), (0.11f, 2.54f), (0.06f, 2.6f), (0.075f, 2.68f), (0f, 2.76f) }, 10, post, White, 5);
            float[] ways = { 0.35f, 2.5f, 4.4f };
            for (int i = 0; i < 3; i++)
            {
                var out_ = new Vector3(MathF.Sin(ways[i]), 0, MathF.Cos(ways[i]));
                var side = new Vector3(out_.Z, 0, -out_.X);
                float y = 2.2f - i * 0.27f;
                foreach (int s in new[] { 1, -1 })
                {
                    var at = side * (0.085f * s);
                    Vector3 a = out_ * -0.12f + at + new Vector3(0, y, 0), b = out_ * 0.82f + at + new Vector3(0, y, 0), up = new(0, 0.21f, 0);
                    if (s > 0) QPart(b, a, a + up, b + up, board, 1f, 0f, 0f, 1f, White, side);
                    else QPart(a, b, b + up, a + up, board, 0f, 1f, 0f, 1f, White, -side);
                }
            }
        }

        /// <summary>A wayside shrine: a carved oak post under a little roof of shingles, a sun cut in its board, a lantern lit and flowers at its foot.</summary>
        public void WayShrine()
        {
            var oak = CarvedOakArt();
            var wood = CTimberArt();
            Box(-0.55f, 0.55f, -0.3f, 0.22f, -0.55f, 0.55f, RubbleArt(), RubbleArt(), RubbleArt(), White);
            Box(-0.13f, 0.13f, 0.2f, 2.9f, -0.13f, 0.13f, oak, oak, wood, White);
            Box(-0.62f, 0.62f, 1.75f, 2.0f, -0.09f, 0.09f, oak, oak, wood, White, bottom: true);
            Box(-0.42f, 0.42f, 2.0f, 2.72f, -0.06f, 0.11f, ShrineSunArt(), wood, wood, White, back: wood);
            foreach (float s in new[] { -1f, 1f })
                Bar(new Vector3[] { new(s * 0.56f, 2.0f, 0), new(s * 0.52f, 2.4f, 0), new(s * 0.56f, 2.82f, 0) }, 0.045f, wood);
            var shingles = LapArt();
            const float eave = 2.72f, ridge = 3.35f, half = 0.62f, long_ = 0.95f;
            foreach (int s in new[] { 1, -1 })
            {
                var n = Vector3.Normalize(new Vector3(0, half, s * (ridge - eave)));
                Vector3 a = new(-long_ * s, eave, half * s), b = new(long_ * s, eave, half * s), c = new(long_ * s, ridge, 0), e = new(-long_ * s, ridge, 0);
                Q(a, b, c, e, shingles, White, n);
                Q(b, a, e, c, wood, new Color(150, 150, 150, 255), -n);
            }
            Round(0.42f, 0.22f, new[] { (0f, 1.42f), (0.07f, 1.45f), (0.075f, 1.65f), (0.03f, 1.72f), (0f, 1.73f) }, 8, LampGlassArt(), White, 4);
            Bar(new Vector3[] { new(0.42f, 1.73f, 0.22f), new(0.42f, 1.86f, 0.12f) }, 0.012f, IronArt());
            var rolls = new Rolls(5);
            for (int i = 0; i < 16; i++)
            {
                float a = i * 2.4f, q = rolls.In(0.3f, 0.62f);
                Card(new Vector3(MathF.Sin(a) * q, 0.3f + rolls.In(0f, 0.12f), MathF.Cos(a) * q), new Vector3(0.09f, 0, 0), new Vector3(0, 0.05f, -0.075f), i % 3 == 0 ? TuftArt(i % 3) : BlossomArt(i % 2), White, Vector3.UnitY);
            }
        }

        /// <summary>A row of vines on wires: posts, two walls of leaves with gaps between plants, bunches of grapes under them.</summary>
        public void VineRow(int seed)
        {
            var rolls = new Rolls(seed + 3);
            var wood = CTimberArt();
            float hw = w / 2f;
            int posts = Math.Max(2, (int)(w / 2.6f) + 1);
            for (int i = 0; i < posts; i++)
            {
                float x = -hw + 0.1f + i * (w - 0.2f) / (posts - 1);
                Box(x - 0.045f, x + 0.045f, -0.3f, 1.55f, -0.045f, 0.045f, wood, wood, wood, White);
            }
            foreach (float y in new[] { 0.75f, 1.35f }) Bar(new Vector3[] { new(-hw + 0.1f, y, 0), new(hw - 0.1f, y, 0) }, 0.01f, IronArt());
            int plants = Math.Max(2, (int)(w / 1.05f));
            for (int i = 0; i < plants; i++)
            {
                float x = -hw + (i + 0.5f) * w / plants;
                Bar(new Vector3[] { new(x, -0.2f, 0), new(x + rolls.In(-0.06f, 0.06f), 0.35f, 0.02f), new(x + rolls.In(-0.1f, 0.1f), 0.78f, 0) }, 0.035f, wood);
                for (int k = 0; k < 15; k++)
                {
                    float s = rolls.In(0.2f, 0.29f), side = k % 2 == 0 ? 1f : -1f, y = rolls.In(0.72f, 1.6f);
                    var n = Vector3.Normalize(new Vector3(rolls.In(-0.5f, 0.5f), rolls.In(0.1f, 0.8f), side));
                    var right = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, n));
                    byte tone = (byte)(190 + rolls.In(0f, 60f));
                    Card(new Vector3(x + rolls.In(-0.5f, 0.5f), y, side * rolls.In(0.04f, 0.2f)), right * s, Vector3.Cross(n, right) * s, TuftArt(k % 3), new Color(tone, tone, (byte)(tone * 0.85f), (byte)255), Vector3.Normalize(n + Vector3.UnitY * 0.5f));
                }
                for (int k = 0; k < 3; k++)
                    Card(new Vector3(x + rolls.In(-0.4f, 0.4f), rolls.In(0.62f, 0.85f), (k % 2 == 0 ? 1f : -1f) * 0.17f), new Vector3(0.085f, 0, 0), new Vector3(0, 0.13f, 0), GrapeArt(), White, Vector3.UnitY);
            }
        }

        /// <summary>A patch of sunflowers: stems in uneven rows, two crossed cards of leaves to each and a great head all turned the same way.</summary>
        public void Sunflowers(int seed)
        {
            var rolls = new Rolls(seed + 7);
            const float step = 0.78f;
            int nx = Math.Max(1, (int)(w / step)), nz = Math.Max(1, (int)(d / step));
            var stalk = StalkArt();
            var head = SunflowerArt();
            var face = Vector3.Normalize(new Vector3(0.25f, 0.45f, 1f));
            var right = Vector3.Normalize(Vector3.Cross(Vector3.UnitY, face));
            var up = Vector3.Cross(face, right);
            for (int i = 0; i < nx; i++)
                for (int k = 0; k < nz; k++)
                {
                    if (rolls.Next() < 0.06f) continue;
                    float x = (i + 0.5f) * w / nx - w / 2f + rolls.In(-0.2f, 0.2f), z = (k + 0.5f) * d / nz - d / 2f + rolls.In(-0.2f, 0.2f);
                    float high = rolls.In(1.15f, 1.75f), a = rolls.In(0f, MathF.PI), s = rolls.In(0.23f, 0.32f);
                    var s0 = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * 0.34f;
                    var s1 = new Vector3(-s0.Z, 0, s0.X);
                    byte tone = (byte)(200 + rolls.In(0f, 55f));
                    var tint = new Color(tone, tone, tone, (byte)255);
                    Card(new Vector3(x, high / 2f - 0.05f, z), s0, new Vector3(0, high / 2f, 0), stalk, tint, Vector3.UnitY);
                    Card(new Vector3(x, high / 2f - 0.05f, z), s1, new Vector3(0, high / 2f, 0), stalk, tint, Vector3.UnitY);
                    Card(new Vector3(x, high, z) + face * 0.06f, right * s, up * s, head, White, Vector3.Normalize(face + Vector3.UnitY * 0.4f));
                }
        }

        /// <summary>A round bale of straw lying on its side.</summary>
        public void HayBale()
        {
            const int sides = 20;
            float r = MathF.Min(0.78f, MathF.Min(h / 2f, d / 2f)), hw = MathF.Min(0.7f, w / 2f);
            var straw = StrawArt();
            var end = BaleEndArt();
            for (int i = 0; i < sides; i++)
            {
                float a0 = MathF.Tau * i / sides, a1 = MathF.Tau * (i + 1) / sides;
                Vector3 N(float a) => new(0, MathF.Sin(a), MathF.Cos(a));
                Vector3 P(float x, float a) => new(x, r - 0.06f + MathF.Sin(a) * r, MathF.Cos(a) * r);
                float u0 = i % 5 / 5f, u1 = u0 + 0.2f;
                Vector2 T(float u, float v) => new(straw.X + straw.Width * u, straw.Y + straw.Height * v);
                Mesh.Tri(P(-hw, a0), P(hw, a0), P(hw, a1), T(u0, 0), T(u0, 1), T(u1, 1), N(a0), N(a0), N(a1), White, White, White);
                Mesh.Tri(P(-hw, a0), P(hw, a1), P(-hw, a1), T(u0, 0), T(u1, 1), T(u1, 0), N(a0), N(a1), N(a1), White, White, White);
                foreach (float s in new[] { 1f, -1f })
                {
                    var c = new Vector3(s * hw, r - 0.06f, 0);
                    Vector2 E(float a) => new(end.X + end.Width * (0.5f + 0.5f * MathF.Cos(a)), end.Y + end.Height * (0.5f - 0.5f * MathF.Sin(a)));
                    var mid = new Vector2(end.X + end.Width / 2f, end.Y + end.Height / 2f);
                    var n = new Vector3(s, 0, 0);
                    if (s > 0) Mesh.Tri(c, P(hw, a1), P(hw, a0), mid, E(a1), E(a0), n, n, n, White, White, White);
                    else Mesh.Tri(c, P(-hw, a0), P(-hw, a1), mid, E(a0), E(a1), n, n, n, White, White, White);
                }
            }
        }

        /// <summary>A picnic table: a top of planks on crossed legs, a bench either side, a cloth and somebody's lunch.</summary>
        public void PicnicTable()
        {
            var wood = PlankArt();
            float hw = MathF.Min(1.0f, w / 2f);
            for (int i = 0; i < 5; i++) { float z = -0.36f + i * 0.18f; Box(-hw, hw, 0.72f, 0.76f, z - 0.08f, z + 0.08f, wood, wood, wood, White, bottom: true); }
            foreach (float s in new[] { -1f, 1f })
            {
                for (int i = 0; i < 2; i++) { float z = s * (0.68f + i * 0.15f); Box(-hw, hw, 0.42f, 0.46f, z - 0.065f, z + 0.065f, wood, wood, wood, White, bottom: true); }
                float x = s * (hw - 0.3f);
                Bar(new Vector3[] { new(x, 0, 0.72f), new(x, 0.72f, 0.2f) }, 0.04f, wood);
                Bar(new Vector3[] { new(x, 0, -0.72f), new(x, 0.72f, -0.2f) }, 0.04f, wood);
                Bar(new Vector3[] { new(x, 0.4f, -0.8f), new(x, 0.4f, 0.8f) }, 0.035f, wood);
            }
            var cloth = kit.Face("mon.k.cloth", 48, 48, c =>
            {
                for (int y = 0; y < 48; y++) for (int x = 0; x < 48; x++)
                    {
                        int k = (x / 6 % 2) + (y / 6 % 2);
                        c.SetRaw(x, y, k == 0 ? new Color(246, 242, 232, 255) : k == 1 ? new Color(228, 138, 130, 255) : new Color(204, 60, 58, 255));
                    }
            });
            Box(-0.5f, 0.5f, 0.762f, 0.768f, -0.46f, 0.46f, cloth, cloth, cloth, White);
            foreach (float s in new[] { 1f, -1f }) Q(new(-0.5f * s, 0.55f, 0.465f * s), new(0.5f * s, 0.55f, 0.465f * s), new(0.5f * s, 0.768f, 0.46f * s), new(-0.5f * s, 0.768f, 0.46f * s), cloth, White, new(0, 0, s));
            Round(-0.2f, 0.05f, new[] { (0.13f, 0.77f), (0.17f, 0.86f), (0.18f, 0.95f), (0.15f, 0.95f) }, 12, BasketArt(), White, 3);
            Produce(-0.32f, -0.08f, 0.9f, -0.06f, 0.16f, new[] { new Color(214, 60, 48, 255), new Color(232, 176, 60, 255) }, 4);
            Round(0.22f, -0.1f, new[] { (0.06f, 0.77f), (0.065f, 0.95f), (0.025f, 1.02f), (0.028f, 1.08f), (0f, 1.09f) }, 10, kit.Face("mon.k.bottle", 8, 8, c => c.Rect(0, 0, 8, 8, new Color(70, 128, 96, 255))), White, 5);
            Round(0.2f, 0.2f, new[] { (0.12f, 0.77f), (0.13f, 0.785f), (0f, 0.79f) }, 12, CarvedStone(), White, 6);
        }

        /// <summary>Beehives: painted boxes on a low stand, each a colour of its own under a tin lid.</summary>
        public void Beehives(int seed)
        {
            var wood = CTimberArt();
            var board = kit.Face("mon.k.hive", 48, 48, c =>
            {
                for (int y = 0; y < 48; y++) for (int x = 0; x < 48; x++)
                    {
                        bool gap = y is 23 or 24, slot = y is > 40 and < 44 && x is > 12 and < 36;
                        c.SetRaw(x, y, slot ? new Color(36, 28, 24, 255) : gap ? new Color(150, 150, 150, 255) : y % 24 == 1 ? White : new Color(232, 232, 232, 255));
                    }
            });
            Color[] paint = { new(108, 158, 196, 255), new(232, 196, 92, 255), new(226, 232, 226, 255), new(142, 178, 118, 255), new(206, 122, 92, 255) };
            int count = Math.Max(1, (int)(w / 0.95f));
            Box(-w / 2f, w / 2f, 0.16f, 0.26f, -0.3f, 0.3f, wood, wood, wood, White, bottom: true);
            for (int i = 0; i < count; i++)
            {
                float x = -w / 2f + (i + 0.5f) * w / count;
                foreach (float s in new[] { -0.22f, 0.22f }) Box(x + s - 0.04f, x + s + 0.04f, -0.2f, 0.16f, -0.24f, 0.24f, wood, wood, null, White);
                var tone = paint[(i * 2 + seed) % paint.Length];
                Box(x - 0.29f, x + 0.29f, 0.26f, 0.98f, -0.27f, 0.27f, board, board, null, tone);
                Box(x - 0.33f, x + 0.33f, 0.98f, 1.05f, -0.31f, 0.32f, IronArt(), IronArt(), kit.Face("mon.k.tin", 8, 8, c => c.Rect(0, 0, 8, 8, new Color(176, 184, 190, 255))), White, bottom: true);
                Box(x - 0.2f, x + 0.2f, 0.3f, 0.32f, 0.27f, 0.4f, wood, wood, wood, White, bottom: true);
            }
        }

        /// <summary>A woodpile: split logs laid in rows between two posts under a lean of boards.</summary>
        public void WoodPile(int seed)
        {
            var rolls = new Rolls(seed + 17);
            var bark = BarkArt();
            var cut = LogEndArt();
            var wood = CTimberArt();
            float hw = w / 2f - 0.12f;
            const float r = 0.115f;
            int rows = 6;
            for (int y = 0; y < rows; y++)
            {
                int n = (int)((2f * hw - (y % 2) * r) / (r * 2f));
                for (int i = 0; i < n; i++)
                {
                    float x = -hw + r + (y % 2) * r + i * 2f * r, cy = r * 0.9f + y * r * 1.74f, q = r * rolls.In(0.86f, 1.04f), half = rolls.In(0.36f, 0.44f);
                    byte tone = (byte)(205 + rolls.In(0f, 50f));
                    var tint = new Color(tone, tone, tone, (byte)255);
                    foreach (float s in new[] { 1f, -1f })
                        Q(new(x - q * s, cy - q, half * s), new(x + q * s, cy - q, half * s), new(x + q * s, cy + q, half * s), new(x - q * s, cy + q, half * s), cut, tint, new(0, 0, s));
                    if (y == rows - 1) Bar(new Vector3[] { new(x, cy, -half), new(x, cy, half) }, q, bark);
                }
            }
            // What shows between the ends, dark, and the pile's own ends
            float top = r * 0.9f + (rows - 1) * r * 1.74f + r * 0.4f;
            Box(-hw, hw, 0, top, -0.33f, 0.33f, kit.Face("mon.k.dark", 4, 4, c => c.Rect(0, 0, 4, 4, new Color(40, 30, 24, 255))), bark, bark, White);
            foreach (float s in new[] { -1f, 1f })
                foreach (float z in new[] { -0.42f, 0.42f }) Box(s * (hw + 0.06f) - 0.05f, s * (hw + 0.06f) + 0.05f, -0.2f, z < 0 ? 1.5f : 1.75f, z - 0.05f, z + 0.05f, wood, wood, wood, White);
            var n2 = Vector3.Normalize(new Vector3(0, 1f, -0.24f));
            var shingles = LapArt();
            Vector3 a = new(-hw - 0.25f, 1.82f, 0.62f), b = new(hw + 0.25f, 1.82f, 0.62f), c2 = new(hw + 0.25f, 1.5f, -0.62f), e = new(-hw - 0.25f, 1.5f, -0.62f);
            Q(a, b, c2, e, shingles, White, n2);
            Q(b, a, e, c2, wood, new Color(150, 150, 150, 255), -n2);
        }

        /// <summary>A scarecrow: a crossed pole in an old coat with straw at its cuffs, a sack for a head and a wide hat.</summary>
        public void Scarecrow()
        {
            var wood = CTimberArt();
            var straw = StrawArt();
            var coat = kit.Face("mon.k.coat", 32, 32, c =>
            {
                var rolls = new Rolls(3);
                for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++)
                    {
                        bool patch = x is > 18 and < 27 && y is > 17 and < 26;
                        var tone = patch ? new Color(176, 92, 62, 255) : new Color(72, 92, 122, 255);
                        c.SetRaw(x, y, PixelCanvas.Mix(tone, new Color(40, 44, 56, 255), rolls.In(0f, 0.22f) + (y > 28 ? 0.2f : 0f)));
                    }
            });
            var sack = kit.Face("mon.k.sack", 32, 32, c =>
            {
                for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) c.SetRaw(x, y, PixelCanvas.Mix(new Color(214, 184, 134, 255), new Color(180, 146, 98, 255), (x + y) % 2 * 0.3f + y / 64f));
            });
            Box(-0.045f, 0.045f, -0.3f, 1.5f, -0.045f, 0.045f, wood, wood, wood, White);
            Bar(new Vector3[] { new(-0.85f, 1.36f, 0), new(0.85f, 1.42f, 0) }, 0.035f, wood);
            Round(0, 0, new[] { (0.3f, 0.62f), (0.25f, 0.95f), (0.23f, 1.25f), (0.2f, 1.44f), (0.08f, 1.52f) }, 12, coat, White, 6);
            foreach (float s in new[] { -1f, 1f })
            {
                Bar(new Vector3[] { new(s * 0.12f, 1.38f, 0), new(s * 0.45f, 1.37f, 0), new(s * 0.72f, 1.32f, 0) }, 0.095f, coat);
                for (int k = 0; k < 3; k++) Bar(new Vector3[] { new(s * 0.7f, 1.33f, 0), new(s * 0.92f, 1.24f + k * 0.06f, (k - 1) * 0.07f) }, 0.018f, straw);
            }
            Round(0, 0, new[] { (0.09f, 1.5f), (0.16f, 1.58f), (0.18f, 1.7f), (0.15f, 1.84f), (0f, 1.9f) }, 12, sack, White, 6);
            foreach (float s in new[] { -1f, 1f }) Box(s * 0.065f - 0.02f, s * 0.065f + 0.02f, 1.7f, 1.745f, 0.15f, 0.185f, IronArt(), IronArt(), IronArt(), White);
            Round(0, 0, new[] { (0.36f, 1.8f), (0.35f, 1.83f), (0.17f, 1.86f), (0.15f, 2.03f), (0.05f, 2.12f), (0f, 2.13f) }, 14, straw, new Color(232, 214, 176, 255), 7);
            Round(0, 0, new[] { (0f, 1.79f), (0.36f, 1.8f) }, 14, straw, new Color(150, 136, 110, 255), 7);
        }

        // ---------------------------------------------------------------- the art

        /// <summary>A field of soft blots from a seed, -1 to 1 about, for walls that aren't one flat tone.</summary>
        private static float[] Clouds(int wide, int high, int count, float r0, float r1, int seed)
        {
            var rolls = new Rolls(seed);
            var f = new float[wide * high];
            for (int i = 0; i < count; i++)
            {
                float cx = rolls.In(0, wide), cy = rolls.In(0, high), r = rolls.In(r0, r1), k = rolls.In(-1f, 1f);
                for (int y = Math.Max(0, (int)(cy - r)); y < Math.Min(high, cy + r); y++)
                    for (int x = (int)(cx - r); x < cx + r; x++)
                    {
                        float q = 1f - ((x - cx) * (x - cx) + (y - cy) * (y - cy)) / (r * r);
                        if (q > 0f) f[y * wide + (x % wide + wide) % wide] += k * q * q;
                    }
            }
            return f;
        }

        private Art LimewashArt() => kit.Face("mon.k.lime", 128, 160, c =>
        {
            var f = Clouds(128, 160, 70, 8, 30, 71);
            for (int y = 0; y < 160; y++)
                for (int x = 0; x < 128; x++)
                {
                    float k = f[y * 128 + x];
                    var tone = PixelCanvas.Mix(new Color(240, 236, 226, 255), k > 0 ? new Color(250, 248, 242, 255) : new Color(214, 206, 192, 255), Math.Clamp(MathF.Abs(k) * 0.5f, 0f, 0.7f));
                    // Rain's streaks from the eaves and the ground's dust at the foot
                    float streak = Smooth(0.55f, 1f, MathF.Sin(x * 0.9f) * MathF.Sin(x * 0.23f + 1f)) * Smooth(60f, 0f, y);
                    tone = PixelCanvas.Mix(tone, new Color(170, 158, 140, 255), streak * 0.35f + Smooth(126f, 160f, y) * 0.35f);
                    c.SetRaw(x, y, tone);
                }
        });

        private Art BoardWallArt() => kit.Face("mon.k.boards", 128, 160, c =>
        {
            var f = Clouds(128, 160, 60, 6, 22, 73);
            for (int y = 0; y < 160; y++)
                for (int x = 0; x < 128; x++)
                {
                    int board = x / 8;
                    float grain = MathF.Sin(x * 2.3f + MathF.Sin(y * 0.06f + board * 1.7f) * 1.6f) * 0.5f + 0.5f, own = (board * 37 % 11) / 11f;
                    var tone = PixelCanvas.Mix(new Color(124, 88, 60, 255), new Color(82, 58, 42, 255), grain * 0.4f + own * 0.45f);
                    tone = PixelCanvas.Mix(tone, new Color(146, 136, 122, 255), Math.Clamp(f[y * 128 + x] * 0.5f, 0f, 0.45f));
                    c.SetRaw(x, y, x % 8 == 0 ? new Color(44, 32, 26, 255) : x % 8 == 1 ? PixelCanvas.Light1(tone, 0.14f) : tone);
                }
        });

        /// <summary>Field stones in rough courses: each round-cornered, a tone of its own, deep mortar between.</summary>
        private Art RubbleArt() => kit.Face("mon.k.rubble", 128, 128, c =>
        {
            var rolls = new Rolls(19);
            var f = Clouds(128, 128, 60, 6, 20, 77);
            c.Rect(0, 0, 128, 128, new Color(92, 84, 72, 255));
            for (int y = 0; y < 128;)
            {
                int high = Math.Min(128 - y, 9 + (int)rolls.In(0, 8));
                if (128 - y - high < 6) high = 128 - y;
                for (int x = 0; x < 128;)
                {
                    int wide = Math.Min(128 - x, 11 + (int)rolls.In(0, 17));
                    if (128 - x - wide < 8) wide = 128 - x;
                    float own = rolls.Next(), warm = rolls.Next(), corner = rolls.In(2.5f, 4.5f);
                    var tone = PixelCanvas.Mix(PixelCanvas.Mix(new Color(150, 142, 126, 255), new Color(196, 186, 164, 255), own), new Color(176, 146, 108, 255), warm < 0.2f ? 0.4f : 0f);
                    for (int py = 0; py < high; py++)
                        for (int px = 0; px < wide; px++)
                        {
                            float ex = MathF.Max(0f, MathF.Max(corner + 0.8f - px, px - (wide - 1 - corner - 0.8f))), ey = MathF.Max(0f, MathF.Max(corner + 0.8f - py, py - (high - 1 - corner - 0.8f)));
                            float q = MathF.Sqrt(ex * ex + ey * ey);
                            if (q > corner) continue;
                            float lit = Smooth(corner * 0.4f, corner, q);
                            var t = py < high / 2 ? PixelCanvas.Light1(tone, 0.16f * lit) : PixelCanvas.Shadow(tone, 0.34f * lit);
                            float k = f[(y + py) * 128 + x + px];
                            c.SetRaw(x + px, y + py, PixelCanvas.Mix(t, k > 0.4f ? new Color(124, 130, 84, 255) : new Color(120, 112, 98, 255), Math.Clamp(MathF.Abs(k) * 0.28f, 0f, 0.35f)));
                        }
                    x += wide;
                }
                y += high;
            }
        });

        private Art LapArt() => kit.Face("mon.k.shingle", 128, 96, c =>
        {
            var rolls = new Rolls(27);
            for (int row = 0; row < 8; row++)
            {
                int x = -(int)rolls.In(0, 9);
                while (x < 128)
                {
                    int wide = 7 + (int)rolls.In(0, 5), drop = (int)rolls.In(0, 3);
                    var tone = PixelCanvas.Mix(new Color(116, 92, 74, 255), new Color(152, 140, 126, 255), rolls.Next());
                    for (int py = 0; py < 12; py++)
                        for (int px = 0; px < wide; px++)
                        {
                            if (x + px is < 0 or >= 128) continue;
                            bool foot = py >= 10 - drop + 1;
                            var t = px == 0 || foot ? new Color(56, 44, 38, 255) : PixelCanvas.Shadow(tone, 0.4f * Smooth(5f, 0f, py) + (px * 5 % 3 == 0 ? 0.08f : 0f));
                            c.SetRaw(x + px, row * 12 + py, t);
                        }
                    x += wide;
                }
            }
        });

        private Art MillDoorArt() => kit.Face("mon.k.door", 40, 80, c =>
        {
            for (int y = 0; y < 80; y++)
                for (int x = 0; x < 40; x++)
                {
                    float grain = MathF.Sin(x * 1.9f + MathF.Sin(y * 0.09f + x / 8) * 1.2f) * 0.5f + 0.5f;
                    var tone = PixelCanvas.Mix(new Color(66, 112, 146, 255), new Color(44, 78, 108, 255), grain * 0.5f);
                    bool strap = y is > 12 and < 17 or > 60 and < 65;
                    c.SetRaw(x, y, strap ? (y is 13 or 61 ? new Color(96, 96, 100, 255) : new Color(48, 48, 54, 255)) : x % 8 == 0 ? new Color(28, 48, 66, 255) : x % 8 == 1 ? PixelCanvas.Light1(tone, 0.2f) : tone);
                }
            c.Disc(33, 40, 2, new Color(214, 184, 110, 255));
        });

        private Art MillWindowArt() => kit.Face("mon.k.window", 24, 36, c =>
        {
            for (int y = 0; y < 36; y++)
                for (int x = 0; x < 24; x++)
                {
                    bool frame = x is < 2 or > 21 or 11 or 12 || y is < 2 or > 33 or 17 or 18;
                    if (frame) c.SetRaw(x, y, new Color(96, 74, 56, 255));
                    else c.SetRaw(x, y, new Color((byte)(104 + (x + y) % 9 * 3), (byte)146, (byte)168, ArtSheet.HomeLight));
                }
        });

        /// <summary>A sail: a frame with its bars, cloth reefed over its outer two thirds, nothing between the bars elsewhere.</summary>
        private Art LatticeArt() => kit.Face("mon.k.sail", 40, 160, c =>
        {
            for (int y = 0; y < 160; y++)
                for (int x = 0; x < 40; x++)
                {
                    bool bar = x is < 3 or > 36 || y % 13 < 2 || y > 157, cloth = y < 118 && x is > 5 and < 35;
                    var wood = new Color((byte)(126 - x % 3 * 8), (byte)86, (byte)56, (byte)255);
                    if (cloth && !(y % 13 < 1))
                    {
                        float fold = MathF.Sin(y * 0.48f) * 0.5f + 0.5f;
                        c.SetRaw(x, y, PixelCanvas.Mix(new Color(244, 238, 222, 255), new Color(206, 196, 174, 255), fold * 0.6f));
                    }
                    else c.SetRaw(x, y, bar ? wood : new Color(120, 90, 60, 0));
                }
        });

        private Art CarvedOakArt() => kit.Face("mon.k.oak", 24, 96, c =>
        {
            for (int y = 0; y < 96; y++)
                for (int x = 0; x < 24; x++)
                {
                    float grain = MathF.Sin(x * 1.7f + MathF.Sin(y * 0.1f)) * 0.5f + 0.5f;
                    var tone = PixelCanvas.Mix(new Color(150, 102, 62, 255), new Color(112, 72, 44, 255), grain * 0.5f);
                    // A twisted rope down it with teeth either side
                    float rope = MathF.Abs(x - 11.5f), twist = (x + y) % 8;
                    if (rope < 4.5f) tone = twist < 2 ? new Color(74, 46, 30, 255) : PixelCanvas.Light1(tone, 0.22f);
                    else if (rope is > 6f and < 10f && (y % 8) < (rope - 5f) * 1.6f) tone = new Color(82, 52, 34, 255);
                    c.SetRaw(x, y, tone);
                }
        });

        private Art ShrineSunArt() => kit.Face("mon.k.shrinesun", 72, 60, c =>
        {
            for (int y = 0; y < 60; y++)
                for (int x = 0; x < 72; x++)
                {
                    float dx = x - 35.5f, dy = y - 29.5f, q = MathF.Sqrt(dx * dx + dy * dy), a = MathF.Atan2(dy, dx);
                    bool edge = x is < 3 or > 68 || y is < 3 or > 56;
                    float ray = MathF.Abs(MathF.Sin(a * 6f));
                    var ground = PixelCanvas.Mix(new Color(48, 82, 128, 255), new Color(34, 58, 96, 255), q / 46f);
                    c.SetRaw(x, y, edge ? new Color(120, 78, 46, 255)
                        : q < 9f ? PixelCanvas.Mix(new Color(250, 214, 110, 255), new Color(222, 150, 52, 255), q / 9f)
                        : q < 11f ? new Color(150, 84, 36, 255)
                        : q < 23f - 8f * (1f - ray) ? new Color(236, 184, 78, 255)
                        : (x * 7 + y * 13) % 97 == 0 ? new Color(246, 240, 214, 255) : ground);
                }
        });

        private Art GrapeArt() => kit.Face("mon.k.grapes", 16, 24, c =>
        {
            for (int y = 0; y < 24; y++) for (int x = 0; x < 16; x++) c.SetRaw(x, y, new Color(84, 44, 104, 0));
            for (int row = 0; row < 6; row++)
                for (int i = 0; i < 4 - row / 2; i++)
                {
                    float cx = 8 - (3 - row / 2) * 2f + i * 4f + row % 2, cy = 4 + row * 3.2f;
                    for (int y = 0; y < 24; y++)
                        for (int x = 0; x < 16; x++)
                        {
                            float q = MathF.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy));
                            if (q < 2.7f) c.SetRaw(x, y, q < 1.1f && x < cx && y < cy ? new Color(176, 136, 196, 255) : PixelCanvas.Mix(new Color(112, 62, 138, 255), new Color(58, 28, 78, 255), q / 2.7f));
                        }
                }
        });

        private Art StalkArt() => kit.Face("mon.k.stalk", 40, 96, c =>
        {
            for (int y = 0; y < 96; y++) for (int x = 0; x < 40; x++) c.SetRaw(x, y, new Color(82, 124, 52, 0));
            for (int y = 2; y < 96; y++) for (int x = 18; x < 22; x++) c.SetRaw(x, y, x == 18 ? new Color(134, 172, 84, 255) : new Color(88, 130, 56, 255));
            foreach (var (at, s) in new[] { (22, 1), (32, -1), (46, 1), (56, -1), (70, 1), (78, -1) })
                for (int y = 0; y < 96; y++)
                    for (int x = 0; x < 40; x++)
                    {
                        // A heart of a leaf that hangs out from the stem
                        float t = (x - 19.5f) * s / 18f;
                        if (t is < 0f or > 1f) continue;
                        float mid = at - 5f * MathF.Sin(t * 2.2f) + 9f * t * t, half = 8.5f * MathF.Sin(MathF.PI * MathF.Pow(t, 0.62f)), q = MathF.Abs(y - mid);
                        if (q < half) c.SetRaw(x, y, q < 0.8f ? new Color(168, 194, 104, 255) : PixelCanvas.Mix(new Color(112, 156, 66, 255), new Color(66, 106, 44, 255), q / half * 0.6f + (y > mid ? 0.3f : 0f)));
                    }
        });

        private Art SunflowerArt() => kit.Face("mon.k.sunflower", 48, 48, c =>
        {
            for (int y = 0; y < 48; y++)
                for (int x = 0; x < 48; x++)
                {
                    float px = x - 23.5f, py = y - 23.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    float p0 = MathF.Pow(MathF.Abs(MathF.Cos(a * 8f)), 0.6f), p1 = MathF.Pow(MathF.Abs(MathF.Sin(a * 8f)), 0.6f);
                    float edge0 = 13f + 10.5f * p0, edge1 = 12f + 9f * p1;
                    if (q < 10.5f)
                    {
                        bool seed = ((int)(q * 1.3f + a * 3.2f) + (int)(q * 1.3f - a * 3.2f + 40f)) % 2 == 0;
                        c.SetRaw(x, y, PixelCanvas.Mix(seed ? new Color(98, 58, 28, 255) : new Color(66, 38, 22, 255), new Color(150, 98, 40, 255), Smooth(6f, 10.5f, q) * 0.6f));
                    }
                    else if (q < edge0) c.SetRaw(x, y, PixelCanvas.Mix(new Color(232, 150, 26, 255), new Color(255, 212, 56, 255), Smooth(10f, 17f, q) * (0.5f + 0.5f * p0)));
                    else if (q < edge1) c.SetRaw(x, y, new Color(224, 154, 30, 255));
                    else c.SetRaw(x, y, new Color(244, 190, 44, 0));
                }
        });

        private Art StrawArt() => kit.Face("mon.k.straw", 96, 64, c =>
        {
            var rolls = new Rolls(33);
            c.Rect(0, 0, 96, 64, new Color(176, 134, 66, 255));
            for (int i = 0; i < 620; i++)
            {
                float x = rolls.In(0, 96), y = rolls.In(0, 64), a = rolls.In(-0.35f, 0.35f), length = rolls.In(6, 16);
                var tone = PixelCanvas.Mix(new Color(150, 108, 50, 255), new Color(242, 212, 132, 255), rolls.Next());
                for (float t = 0; t < length; t += 0.7f)
                    c.SetRaw(((int)(x + MathF.Cos(a) * t) % 96 + 96) % 96, Math.Clamp((int)(y + MathF.Sin(a) * t), 0, 63), tone);
            }
        });

        private Art BaleEndArt() => kit.Face("mon.k.bale", 64, 64, c =>
        {
            var rolls = new Rolls(35);
            for (int y = 0; y < 64; y++)
                for (int x = 0; x < 64; x++)
                {
                    float px = x - 31.5f, py = y - 31.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    float coil = MathF.Sin(q * 1.25f - a + rolls.In(-0.5f, 0.5f)) * 0.5f + 0.5f;
                    c.SetRaw(x, y, PixelCanvas.Mix(new Color(150, 108, 50, 255), new Color(236, 204, 124, 255), coil * 0.75f + rolls.In(0f, 0.2f)));
                }
        });

        private Art BarkArt() => kit.Face("mon.k.bark", 48, 32, c =>
        {
            var rolls = new Rolls(37);
            for (int y = 0; y < 32; y++) for (int x = 0; x < 48; x++) c.SetRaw(x, y, PixelCanvas.Mix(new Color(112, 82, 60, 255), new Color(70, 50, 38, 255), (MathF.Sin(y * 1.6f + MathF.Sin(x * 0.2f) * 2f) * 0.5f + 0.5f) * 0.7f + rolls.In(0f, 0.2f)));
        });

        private Art LogEndArt() => kit.Face("mon.k.logend", 32, 32, c =>
        {
            for (int y = 0; y < 32; y++)
                for (int x = 0; x < 32; x++)
                {
                    float px = x - 15.5f, py = y - 15.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    if (q > 15.3f) c.SetRaw(x, y, new Color(90, 64, 46, 0));
                    else if (q > 13f) c.SetRaw(x, y, new Color(92, 66, 48, 255));
                    else
                    {
                        float ring = MathF.Sin(q * 2.1f + MathF.Sin(a * 3f) * 0.5f) * 0.5f + 0.5f;
                        bool crack = MathF.Abs(MathF.Sin(a * 1.5f + 0.4f)) < 0.05f && q > 4f;
                        c.SetRaw(x, y, crack ? new Color(110, 76, 48, 255) : PixelCanvas.Mix(new Color(222, 180, 126, 255), new Color(182, 134, 84, 255), ring * 0.6f));
                    }
                }
        });

        private Art BasketArt() => kit.Face("mon.k.basket", 32, 16, c =>
        {
            for (int y = 0; y < 16; y++) for (int x = 0; x < 32; x++) c.SetRaw(x, y, (x / 4 + y / 3) % 2 == 0 ? new Color(196, 144, 82, 255) : new Color(144, 98, 52, 255));
        });
    }
}
