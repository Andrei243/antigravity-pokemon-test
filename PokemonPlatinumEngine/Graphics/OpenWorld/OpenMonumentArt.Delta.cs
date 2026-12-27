using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The delta's reed towers (plan 46 · CP19; style guide, "Open world", "Monuments", "The coast and the delta"): a tall
/// shaft walled with bundled reeds between four poles, a ladder up its front, a deck of planks on struts at its head with a
/// painted edge, and a bent post at one corner its bell hangs from. The bell itself is a thing that moves
/// (<see cref="OpenThings"/>), hung where <see cref="ReedTowerBell"/> says. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>How far a reed tower's box goes on over its deck, in metres: the post its bell hangs from.</summary>
    public const float ReedTowerHead = 3f;

    /// <summary>Where a reed tower's bell hangs, from the middle of its deck, in metres.</summary>
    public static readonly Vector3 ReedTowerBell = new(-1.85f, 2.42f, -1.85f);

    private sealed partial class Mason
    {
        public void ReedTower()
        {
            float deck = h - ReedTowerHead, half = MathF.Min(w, d) / 2f, shaft = half - 0.95f, under = deck - 0.3f;
            var reeds = ReedWall(shaft * 2f, under);
            // The shaft, a little wider at its foot
            float foot = shaft + 0.16f, head = shaft - 0.06f;
            for (int i = 0; i < 4; i++)
            {
                float a = MathF.PI / 2f * i;
                Vector3 P(float x, float y, float z) => new(x * MathF.Cos(a) + z * MathF.Sin(a), y, -x * MathF.Sin(a) + z * MathF.Cos(a));
                var n = Vector3.Normalize(P(0, (foot - head) / under, 1));
                Q(P(-foot, -0.4f, foot), P(foot, -0.4f, foot), P(head, under, head), P(-head, under, head), reeds, White, n);
                // The pole at its corner, standing proud, and the struts out to the deck's edge
                Pole(P(foot + 0.05f, -0.4f, foot + 0.05f), P(head + 0.05f, under, head + 0.05f), 0.11f);
                foreach (float x in new[] { -head, 0f, head }) Pole(P(x, under - 1.5f, head), P(x * 1.35f, under, half - 0.1f), 0.06f);
            }
            // Rope bands round it, as the art's, standing out a little
            int turns = Tx(shaft * 2f);
            var rope = kit.Face($"mon.d.rope.{turns}", turns, 4, c => { for (int x = 0; x < turns; x++) for (int y = 0; y < 4; y++) c.SetRaw(x, y, (x + y) % 4 == 0 ? Cattail : PixelCanvas.Mix(ReedDry, Cattail, 0.25f)); });
            for (float y = 2.2f; y < under - 1f; y += 3.0f)
            {
                float r = foot + (head - foot) * (y + 0.4f) / (under + 0.4f) + 0.05f;
                Box(-r, r, y, y + 0.16f, -r, r, rope, rope, null, White);
            }
            // The deck: planks, their edge in white and red, the thatch's fringe hung under it
            var planks = kit.Face("mon.d.deck", Tx(half * 2f), Tx(half * 2f), c =>
            {
                int tw = Tx(half * 2f);
                for (int y = 0; y < tw; y += 5)
                {
                    var tone = (y / 5 * 7 % 3) switch { 0 => PlankLight, 1 => Plank, _ => PixelCanvas.Mix(Plank, PlankLight, 0.5f) };
                    c.Rect(0, y, tw, 4, tone);
                    c.HLine(0, y + 4, tw, PlankDark);
                    c.VLine((y * 13 + 9) % tw, y, 4, PlankDark);
                }
                // A ring painted on it, to come down in
                for (int y = 0; y < tw; y++)
                    for (int x = 0; x < tw; x++)
                    {
                        float dx = x - tw / 2f + 0.5f, dy = y - tw / 2f + 0.5f, r = MathF.Sqrt(dx * dx + dy * dy) / tw;
                        if (r is > 0.30f and < 0.36f) c.SetRaw(x, y, (x + y) % 7 == 0 ? Plank : HullWhite);
                        else if (r < 0.06f) c.SetRaw(x, y, HullRed);
                    }
            });
            var edge = kit.Face("mon.d.edge", 48, 6, c =>
            {
                for (int x = 0; x < 48; x += 8) c.Rect(x, 0, 8, 6, x / 8 % 2 == 0 ? HullRed : HullWhite);
                c.HLine(0, 5, 48, PlankDark);
            });
            Box(-half, half, under, deck, -half, half, edge, edge, planks, White, bottom: true);
            var fringe = kit.Face("mon.d.fringe", 64, 16, c =>
            {
                uint s = 77;
                for (int x = 0; x < 64; x++)
                {
                    s ^= s << 13; s ^= s >> 17; s ^= s << 5;
                    var tone = (s % 3) switch { 0 => ReedDry, 1 => PixelCanvas.Shadow(ReedDry, 0.15f), _ => PixelCanvas.Mix(ReedDry, Cattail, 0.3f) };
                    // (under its ragged hem the same straw, wholly clear, so no pale line runs along the cut)
                    int long_ = 8 + (int)(s / 7 % 8);
                    for (int y = 0; y < 16; y++) c.SetRaw(x, y, y < long_ ? tone : new Color(tone.R, tone.G, tone.B, (byte)0));
                }
            });
            foreach (float s in new[] { -1f, 1f })
            {
                float o = half - 0.02f, y0 = under - 0.55f;
                Q(new(-o, y0, s * o), new(o, y0, s * o), new(o, under, s * o), new(-o, under, s * o), fringe, White, new(0, 0, s));
                Q(new(o, y0, s * o), new(-o, y0, s * o), new(-o, under, s * o), new(o, under, s * o), fringe, White, new(0, 0, -s));
                Q(new(s * o, y0, o), new(s * o, y0, -o), new(s * o, under, -o), new(s * o, under, o), fringe, White, new(s, 0, 0));
                Q(new(s * o, y0, -o), new(s * o, y0, o), new(s * o, under, o), new(s * o, under, -o), fringe, White, new(-s, 0, 0));
            }
            // The ladder up its front, a hand's breadth off the reeds
            float lz0 = foot + 0.22f, lz1 = head + 0.22f;
            foreach (float x in new[] { -0.28f, 0.28f }) Pole(new(x, -0.2f, lz0), new(x, under, lz1), 0.045f);
            for (float y = 0.25f; y < under - 0.1f; y += 0.42f)
            {
                float z = lz0 + (lz1 - lz0) * y / under;
                Pole(new(-0.3f, y, z), new(0.3f, y, z), 0.03f);
            }
            // The bell's post at the back corner, bent in over the deck
            float c0 = -(half - 0.28f);
            Pole(new(c0, deck, c0), new(c0 + 0.03f, deck + 2.1f, c0 + 0.03f), 0.075f);
            Pole(new(c0 + 0.03f, deck + 2.1f, c0 + 0.03f), new(ReedTowerBell.X - 0.12f, deck + 2.5f, ReedTowerBell.Z - 0.12f), 0.065f);
            Pole(new(ReedTowerBell.X - 0.12f, deck + 2.5f, ReedTowerBell.Z - 0.12f), new(ReedTowerBell.X + 0.25f, deck + 2.44f, ReedTowerBell.Z + 0.25f), 0.05f);
            Pole(new(c0, deck + 1.1f, c0), new(c0 + 0.75f, deck, c0), 0.04f);
            Pole(new(c0, deck + 1.1f, c0), new(c0, deck, c0 + 0.75f), 0.04f);
        }

        /// <summary>A round pole between two places, six flats, in the delta's bark.</summary>
        private void Pole(Vector3 a, Vector3 b, float r)
        {
            var art = kit.Face("mon.d.pole", 8, 32, c =>
            {
                c.Rect(0, 0, 8, 32, Plank);
                c.VLine(1, 0, 32, PlankLight); c.VLine(6, 0, 32, PlankDark);
                for (int y = 5; y < 32; y += 9) c.HLine(0, y, 8, PlankDark);
            });
            var way = Vector3.Normalize(b - a);
            var u = Vector3.Normalize(Vector3.Cross(way, MathF.Abs(way.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY));
            var v = Vector3.Cross(way, u);
            for (int i = 0; i < 6; i++)
            {
                float a0 = MathF.Tau * i / 6f, a1 = MathF.Tau * (i + 1) / 6f, am = (a0 + a1) / 2f;
                Vector3 O(float t) => (u * MathF.Cos(t) + v * MathF.Sin(t)) * r;
                Vector3 p0 = a + O(a0), p1 = a + O(a1), p2 = b + O(a1), p3 = b + O(a0), n = Vector3.Normalize(O(am));
                // (wound to face outward whichever way the pole runs)
                if (Vector3.Dot(Vector3.Cross(p1 - p0, p3 - p0), n) > 0) Q(p0, p1, p2, p3, art, White, n); else Q(p1, p0, p3, p2, art, White, n);
            }
        }

        /// <summary>A wall of bundled reeds: upright stems in five tones, bound with rope every metre and a half, a slot of a window high up.</summary>
        private Art ReedWall(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.d.reedwall.{tw}x{th}", tw, th, c =>
            {
                uint s = 4241;
                uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
                for (int x = 0; x < tw; x++)
                {
                    int bundle = x % 9;
                    var tone = (Next() % 5) switch { 0 => PixelCanvas.Mix(ReedDry, ReedLight, 0.4f), 1 => ReedDry, 2 => PixelCanvas.Mix(ReedDry, Cattail, 0.22f), 3 => PixelCanvas.Mix(ReedDry, Reed, 0.2f), _ => PixelCanvas.Shadow(ReedDry, 0.08f) };
                    if (bundle == 8) tone = PixelCanvas.Mix(Cattail, ReedDry, 0.25f); else if (bundle == 0) tone = PixelCanvas.Shadow(tone, 0.12f); else if (bundle == 3) tone = PixelCanvas.Light1(tone, 0.12f);
                    c.VLine(x, 0, th, tone);
                    for (int k = 0; k < th / 40; k++) { int y = (int)(Next() % (uint)th); c.VLine(x, y, Math.Min(6, th - y), PixelCanvas.Shadow(tone, 0.14f)); }
                }
                for (int y = th - Tx(0.8f); y > 0; y -= Tx(1.5f))
                {
                    c.HLine(0, y, tw, Cattail);
                    c.HLine(0, y + 1, tw, ReedDry);
                    c.HLine(0, y + 2, tw, PixelCanvas.Shadow(Cattail, 0.2f));
                }
                // The slot he watches from
                int wx = tw / 2 - 9, wy = Tx(2.6f);
                c.Rect(wx - 2, wy - 2, 22, 12, PlankDark);
                c.Rect(wx, wy, 18, 8, new Color(34, 30, 26, 255));
                c.HLine(wx - 3, wy + 10, 24, PlankLight);
            });
        }
    }
}
