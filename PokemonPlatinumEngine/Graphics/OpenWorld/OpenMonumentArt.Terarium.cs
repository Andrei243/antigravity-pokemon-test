using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The Terarium's pieces (plan 34 · PD11; style guide, "Monuments", "The Terarium"), our own: the ribs of the dome over
/// everything, the mast that makes its weather, a pillar in each biome's colours, a battle court's floor, the ring a flying
/// lesson goes by, palms, the savanna's flat-topped trees, and the two caves' charged stones and torches.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly Color DomeSteel = new(206, 218, 230, 255);
    private static readonly Color DomeSteelLight = new(236, 243, 248, 255);
    private static readonly Color DomeSteelDark = new(146, 162, 184, 255);
    private static readonly Color DomeLamp = new(198, 236, 255, 255);
    private static readonly Color AcademyBlue = new(58, 84, 156, 255);
    private static readonly Color PalmBark = new(158, 128, 92, 255);
    private static readonly Color PalmBarkDark = new(116, 90, 64, 255);
    private static readonly Color PalmLeaf = new(84, 156, 84, 255);
    private static readonly Color PalmLeafLight = new(140, 200, 104, 255);
    private static readonly Color PalmLeafDark = new(52, 112, 70, 255);
    private static readonly Color ThornBark = new(132, 104, 80, 255);
    private static readonly Color ThornLeaf = new(146, 156, 82, 255);
    private static readonly Color ThornLeafLight = new(182, 188, 104, 255);
    private static readonly Color ThornLeafDark = new(104, 116, 62, 255);
    private static readonly Color Charge = new(74, 142, 232, 255);
    private static readonly Color ChargeLight = new(170, 218, 255, 255);
    private static readonly Color ChargeDark = new(44, 78, 156, 255);

    /// <summary>A biome's colour by its pillar's last digit: 1 the savanna's gold, 2 the coast's blue, 3 the canyon's rust, 4 the snow's white.</summary>
    internal static Color BiomeColor(int digit) => digit switch
    {
        2 => new(64, 156, 214, 255),
        3 => new(198, 100, 58, 255),
        4 => new(224, 238, 248, 255),
        _ => new(228, 178, 64, 255)
    };

    private sealed partial class Mason
    {
        private Art SteelArt() => kit.Face("mon.b.steel", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, DomeSteel);
            c.VLine(0, 0, 16, DomeSteelDark);
            c.VLine(1, 0, 16, DomeSteelLight);
            c.VLine(15, 0, 16, DomeSteelDark);
            c.HLine(0, 15, 16, DomeSteelDark);
        });

        private Art LampArt(string key, Color colour) => kit.Face("mon.b.lamp." + key, 8, 8, c =>
        {
            c.Rect(0, 0, 8, 8, colour);
            c.HLine(0, 0, 8, PixelCanvas.Light1(colour, 0.35f));
            Pix.Lit(c, 0, 0, 8, 8, ArtSheet.PublicLight);
        });

        /// <summary>A square beam from one point to another, its four long faces drawn.</summary>
        private void Beam(Vector3 a, Vector3 b, float half, Art art, Color tint, float halfEnd = -1f)
        {
            if (halfEnd < 0) halfEnd = half;
            var along = Vector3.Normalize(b - a);
            var u = Vector3.Cross(along, MathF.Abs(along.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY);
            u = Vector3.Normalize(u);
            var v = Vector3.Cross(along, u);
            foreach (var n in new[] { u, v, -u, -v })
            {
                var s = Vector3.Cross(along, n);
                Q(a + (n - s) * half, a + (n + s) * half, b + (n + s) * halfEnd, b + (n - s) * halfEnd, art, tint, n);
            }
        }

        /// <summary>
        /// The dome over the Terarium: sixteen ribs of pale steel from the wall's top to a ring at the crown, four hoops between
        /// them and a lamp where they meet. The box's width is the dome's across, its foot the wall's top.
        /// </summary>
        public void Dome()
        {
            const int Ribs = 16, Steps = 9;
            float radius = MathF.Min(w, d) / 2f, high = h;
            var steel = SteelArt();
            var lamp = LampArt("dome", DomeLamp);
            Vector3 At(float turn, float t) => new(MathF.Sin(turn) * radius * MathF.Cos(t * MathF.PI / 2f), high * MathF.Sin(t * MathF.PI / 2f),
                MathF.Cos(turn) * radius * MathF.Cos(t * MathF.PI / 2f));
            const float Crown = 0.9f;
            for (int i = 0; i < Ribs; i++)
            {
                // (half a step off the diagonals, or a rib's shadow lies the length of a road out of the plaza)
                float a = MathF.Tau * (i + 0.5f) / Ribs;
                for (int s = 0; s < Steps; s++) Beam(At(a, Crown * s / Steps), At(a, Crown * (s + 1) / Steps), 0.6f, steel, White);
                foreach (int hoop in new[] { 2, 4, 6, 8 })
                {
                    float t = Crown * hoop / Steps;
                    for (int k = 0; k < 2; k++) Beam(At(a + MathF.Tau * k / (Ribs * 2), t), At(a + MathF.Tau * (k + 1) / (Ribs * 2), t), 0.42f, steel, White);
                    var p = At(a, t);
                    Box(p.X - 0.9f, p.X + 0.9f, p.Y - 2.2f, p.Y - 0.7f, p.Z - 0.9f, p.Z + 0.9f, lamp, lamp, lamp, White, bottom: true);
                }
                for (int k = 0; k < 2; k++) Beam(At(a + MathF.Tau * k / (Ribs * 2), Crown), At(a + MathF.Tau * (k + 1) / (Ribs * 2), Crown), 1.1f, steel, White);
            }
        }

        /// <summary>The mast that makes the dome's weather: a tapering white column on a round foot, three hoops of lit panels up it, a ball at its top.</summary>
        public void ClimateMast()
        {
            float high = MathF.Max(6f, h), r = MathF.Min(w, d) / 2f;
            var steel = SteelArt();
            var lit = LampArt("mast", DomeLamp);
            var blue = kit.Face("mon.b.blue", 8, 8, c => { c.Rect(0, 0, 8, 8, AcademyBlue); c.HLine(0, 0, 8, PixelCanvas.Light1(AcademyBlue, 0.3f)); });
            Lathe(0, 0, new[] { (r, -0.3f), (r, 0.35f), (r * 0.62f, 0.8f), (r * 0.34f, 2f) }, 12, steel, White);
            Lathe(0, 0, new[] { (r * 0.34f, 2f), (r * 0.12f, high - 1.2f) }, 10, steel, White);
            for (int i = 0; i < 3; i++)
            {
                float y = high * (0.42f + 0.2f * i), hoop = r * (1.1f - 0.24f * i);
                Lathe(0, 0, new[] { (hoop * 0.55f, y - 0.34f), (hoop, y - 0.16f) }, 12, blue, White);
                Lathe(0, 0, new[] { (hoop, y - 0.16f), (hoop, y + 0.3f) }, 12, lit, White);
                Lathe(0, 0, new[] { (hoop, y + 0.3f), (hoop * 0.3f, y + 0.5f) }, 12, steel, White);
            }
            Lathe(0, 0, new[] { (0.12f, high - 1.2f), (r * 0.3f, high - 0.85f), (r * 0.34f, high - 0.5f), (r * 0.2f, high - 0.12f), (0.02f, high) }, 10, lit, White);
        }

        /// <summary>A pillar at a biome's way in: a square foot, a slim steel post and a globe in the biome's colour, lit after dark.</summary>
        public void BiomePillar(int digit)
        {
            var colour = BiomeColor(digit);
            var steel = SteelArt();
            var band = kit.Face($"mon.b.band.{digit}", 16, 16, c =>
            {
                c.Rect(0, 0, 16, 16, colour);
                c.Rect(0, 0, 16, 2, PixelCanvas.Light1(colour, 0.35f));
                c.Rect(0, 13, 16, 3, PixelCanvas.Shadow(colour, 0.3f));
                for (int x = 2; x < 16; x += 5) c.Rect(x, 5, 3, 5, PixelCanvas.Mix(colour, White, 0.55f));
            });
            var globe = LampArt("globe" + digit, colour);
            Box(-0.5f, 0.5f, -0.4f, 0.5f, -0.5f, 0.5f, band, band, steel, White);
            Box(-0.2f, 0.2f, 0.5f, 2.3f, -0.2f, 0.2f, steel, steel, steel, White);
            Box(-0.32f, 0.32f, 1.9f, 2.3f, -0.32f, 0.32f, band, band, band, White, bottom: true);
            Lathe(0, 0, new[] { (0.16f, 2.3f), (0.42f, 2.52f), (0.5f, 2.82f), (0.4f, 3.12f), (0.02f, 3.32f) }, 10, globe, White);
        }

        /// <summary>A battle court: a floor of the academy's blue a hand over the ground, its edge, its halves and its ring in white, a low lamp at each corner.</summary>
        public void BattleCourt()
        {
            float hw = w / 2f, hd = d / 2f;
            const float y = 0.05f;
            int tw = Tx(w), th = Tx(d);
            var floor = kit.Face($"mon.b.court.{tw}.{th}", tw, th, c =>
            {
                var ground = PixelCanvas.Mix(AcademyBlue, DomeSteel, 0.45f);
                c.Rect(0, 0, tw, th, ground);
                for (int gx = 0; gx < tw; gx += 32) c.VLine(gx, 0, th, PixelCanvas.Shadow(ground, 0.1f));
                for (int gy = 0; gy < th; gy += 32) c.HLine(0, gy, tw, PixelCanvas.Shadow(ground, 0.1f));
                int m = 10;
                foreach (int k in new[] { 0, 1, 2 })
                {
                    c.HLine(m, m + k, tw - 2 * m, DomeSteelLight); c.HLine(m, th - 1 - m - k, tw - 2 * m, DomeSteelLight);
                    c.VLine(m + k, m, th - 2 * m, DomeSteelLight); c.VLine(tw - 1 - m - k, m, th - 2 * m, DomeSteelLight);
                    c.HLine(m, th / 2 - 1 + k, tw - 2 * m, DomeSteelLight);
                }
                float ring = MathF.Min(tw, th) * 0.17f;
                for (int py = 0; py < th; py++)
                    for (int px = 0; px < tw; px++)
                    {
                        float at = MathF.Sqrt((px - tw / 2f) * (px - tw / 2f) + (py - th / 2f) * (py - th / 2f));
                        if (at < ring * 0.3f) c.SetRaw(px, py, DomeSteelLight);
                        else if (MathF.Abs(at - ring) < 2f || MathF.Abs(at - ring * 0.42f) < 1.2f) c.SetRaw(px, py, at < ring * 0.7f ? AcademyBlue : DomeSteelLight);
                    }
            });
            var steel = SteelArt();
            Box(-hw, hw, -0.3f, y, -hd, hd, steel, steel, floor, White);
            var lit = LampArt("court", DomeLamp);
            foreach (float x in new[] { -hw + 0.2f, hw - 0.2f })
                foreach (float z in new[] { -hd + 0.2f, hd - 0.2f })
                {
                    Box(x - 0.15f, x + 0.15f, 0, 0.5f, z - 0.15f, z + 0.15f, steel, steel, steel, White);
                    Box(x - 0.12f, x + 0.12f, 0.5f, 0.72f, z - 0.12f, z + 0.12f, lit, lit, lit, White);
                }
        }

        /// <summary>A ring to fly through, on a post: the hoop of sixteen flats in the academy's blue and white by turns, lit after dark.</summary>
        public void RingBeacon()
        {
            float top = MathF.Max(3.4f, h), r = MathF.Min(1.5f, w / 2f), cy = top - r;
            var steel = SteelArt();
            Box(-0.4f, 0.4f, -0.4f, 0.25f, -0.4f, 0.4f, steel, steel, steel, White);
            Beam(new(0, 0.2f, 0), new(0, cy - r, 0), 0.1f, steel, White);
            Art white = LampArt("ring", DomeLamp), blue = LampArt("ring.b", AcademyBlue);
            for (int i = 0; i < 16; i++)
            {
                float a = MathF.Tau * i / 16, b = MathF.Tau * (i + 1) / 16;
                Beam(new(MathF.Sin(a) * r, cy + MathF.Cos(a) * r, 0), new(MathF.Sin(b) * r, cy + MathF.Cos(b) * r, 0), 0.13f, i % 4 < 2 ? white : blue, White);
            }
        }

        /// <summary>A palm: a leaning ringed trunk and nine fronds that rise and hang, each a blade cut out of its art. The box's height is the tree's.</summary>
        public void Palm()
        {
            float high = MathF.Max(4f, h) * 0.86f, lean = high * 0.16f;
            var bark = kit.Face("mon.b.palm.bark", 16, 16, c =>
            {
                c.Rect(0, 0, 16, 16, PalmBark);
                for (int y = 0; y < 16; y += 4) { c.HLine(0, y, 16, PalmBarkDark); c.HLine(0, y + 1, 16, PixelCanvas.Light1(PalmBark, 0.2f)); }
            });
            var frond = kit.Face("mon.b.palm.frond", 64, 24, c =>
            {
                for (int y = 0; y < 24; y++)
                    for (int x = 0; x < 64; x++)
                    {
                        // Leaflets off a rib along the middle, shorter to the tip, a gap between every two
                        float reach = 11.5f * MathF.Sin(MathF.PI * MathF.Min(1f, 0.16f + x / 70f));
                        float off = MathF.Abs(y - 11.5f);
                        bool leaf = off < 1.2f || off < reach && (x + (int)(off * 0.8f)) % 5 != 0;
                        c.SetRaw(x, y, !leaf ? new Color(0, 0, 0, 0) : off < 1.2f ? PalmLeafDark : (x + (int)off) % 5 == 1 ? PalmLeafLight : PalmLeaf);
                    }
            });
            Vector3 On(float t) => new(lean * t * t, high * t, 0);
            for (int i = 0; i < 5; i++) Beam(On(i / 5f) - (i == 0 ? new Vector3(0, 0.4f, 0) : Vector3.Zero), On((i + 1) / 5f), 0.2f - 0.02f * i, bark, White, 0.18f - 0.02f * i);
            var head = On(1f);
            float length = MathF.Min(3.2f, MathF.Max(2f, w * 0.5f));
            for (int i = 0; i < 9; i++)
            {
                float a = MathF.Tau * (i + 0.3f * (i % 2)) / 9f, up = i % 3 == 0 ? 0.75f : 0.4f;
                var outward = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                var side = Vector3.Cross(Vector3.UnitY, outward) * 0.62f;
                Vector3 p0 = head, p1 = head + outward * length * 0.5f + new Vector3(0, up, 0), p2 = head + outward * length + new Vector3(0, up - 1.5f, 0);
                foreach (var (from, to, u0, u1) in new[] { (p0, p1, 0f, 0.5f), (p1, p2, 0.5f, 1f) })
                {
                    var n = Vector3.Normalize(Vector3.Cross(to - from, side));
                    if (n.Y < 0) n = -n;
                    // Both sides, the art's length along the frond
                    Frond(from, to, side, frond, u0, u1, n, false);
                    Frond(from, to, side, frond, u0, u1, -n, true);
                }
            }
            Lathe(head.X, head.Z, new[] { (0.1f, head.Y - 0.35f), (0.3f, head.Y - 0.15f), (0.12f, head.Y + 0.1f) }, 6, bark, PixelCanvas.Shadow(White, 0.15f));
        }

        private void Frond(Vector3 from, Vector3 to, Vector3 side, Art a, float u0, float u1, Vector3 n, bool under)
        {
            float x0 = a.X + a.Width * u0, x1 = a.X + a.Width * u1, y0 = a.Y, y1 = a.Y + a.Height;
            var tint = under ? PixelCanvas.Shadow(White, 0.25f) : White;
            // Wound so that its face is the side its normal is on, whichever way the frond runs
            bool flip = Vector3.Dot(Vector3.Cross(to - from, side), n) < 0;
            if (flip) Mesh.Quad(from + side, to + side, to - side, from - side, new(x0, y1), new(x1, y1), new(x1, y0), new(x0, y0), tint, n);
            else Mesh.Quad(from - side, to - side, to + side, from + side, new(x0, y0), new(x1, y0), new(x1, y1), new(x0, y1), tint, n);
        }

        /// <summary>A tree of the savanna: a trunk that forks into four boughs under a wide flat crown in three plates. The box's width is the crown's.</summary>
        public void FlatTopTree()
        {
            float high = MathF.Max(3.6f, h), r = MathF.Min(w, d) / 2f;
            var bark = kit.Face("mon.b.thorn.bark", 16, 16, c =>
            {
                c.Rect(0, 0, 16, 16, ThornBark);
                for (int x = 0; x < 16; x += 5) c.VLine(x, 0, 16, PixelCanvas.Shadow(ThornBark, 0.3f));
                c.VLine(2, 0, 16, PixelCanvas.Light1(ThornBark, 0.25f));
            });
            var leaves = kit.Face("mon.b.thorn.leaf", 32, 32, c =>
            {
                c.Rect(0, 0, 32, 32, ThornLeaf);
                for (int i = 0; i < 90; i++)
                {
                    int x = i * 13 % 32, y = i * 29 % 32;
                    c.SetRaw(x, y, i % 3 == 0 ? ThornLeafDark : ThornLeafLight);
                    c.SetRaw((x + 1) % 32, y, i % 3 == 0 ? ThornLeafDark : ThornLeafLight);
                }
            });
            float fork = high * 0.45f, eave = high * 0.74f;
            Beam(new(0, -0.4f, 0), new(0.1f * r, fork, 0), 0.26f, bark, White, 0.2f);
            for (int i = 0; i < 4; i++)
            {
                float a = MathF.Tau * i / 4 + 0.5f;
                Beam(new(0.1f * r, fork - 0.1f, 0), new(MathF.Sin(a) * r * 0.55f, eave + 0.1f, MathF.Cos(a) * r * 0.55f), 0.15f, bark, White, 0.08f);
            }
            foreach (var (x, z, size, y) in new[] { (0f, 0f, 1f, eave), (-0.3f * r, 0.24f * r, 0.62f, eave + high * 0.09f), (0.34f * r, -0.2f * r, 0.56f, eave + high * 0.12f) })
            {
                float rr = r * size;
                Lathe(x, z, new[] { (rr * 0.3f, y - 0.05f), (rr * 0.92f, y + 0.1f), (rr, y + 0.32f), (rr * 0.72f, y + 0.66f), (0.05f, y + 0.8f) }, 12, leaves, White);
            }
        }

        /// <summary>What Crispin sends one out for, by its name's last digit: a bush of red peppers (1) or sour yellow berries (2), or a low grey herb (3).</summary>
        public void SpiceBush(int which)
        {
            float high = MathF.Max(0.6f, h), r = MathF.Min(w, d) / 2f;
            Color leaf = which == 3 ? new(142, 156, 148, 255) : PalmLeaf, light = which == 3 ? new(186, 198, 186, 255) : PalmLeafLight, dark = which == 3 ? new(98, 112, 112, 255) : PalmLeafDark;
            Color fruit = which switch { 1 => new(216, 52, 40, 255), 2 => new(240, 214, 78, 255), _ => new(170, 142, 196, 255) };
            var leaves = kit.Face($"mon.b.spice.{which}", 32, 32, c =>
            {
                c.Rect(0, 0, 32, 32, leaf);
                for (int i = 0; i < 110; i++) c.Rect(i * 13 % 31, i * 29 % 31, 2, 1, i % 3 == 0 ? dark : light);
            });
            foreach (var (x, z, size) in new[] { (0f, 0f, 1f), (-0.5f * r, 0.36f * r, 0.6f), (0.52f * r, 0.2f * r, 0.66f) })
                Lathe(x, z, new[] { (r * 0.5f * size, -0.1f), (r * 0.72f * size, high * 0.35f * size), (r * 0.6f * size, high * 0.74f * size), (0.03f, high * size) }, 9, leaves, White, x);
            // The fruit, hung over the leaves: long peppers, round berries, the herb's little violet flowers
            var ripe = kit.Face($"mon.b.fruit.{which}", 4, 4, c => { c.Rect(0, 0, 4, 4, fruit); c.Rect(0, 0, 2, 1, PixelCanvas.Light1(fruit, 0.4f)); });
            for (int i = 0; i < 16; i++)
            {
                float a = MathF.Tau * (i * 7 % 16) / 16f, v = 0.3f + 0.5f * (i * 5 % 16) / 16f, out_ = r * (0.74f - 0.22f * v) + 0.02f, y = high * v;
                float half = which == 1 ? 0.035f : 0.05f, tall = which == 1 ? 0.2f : 0.1f;
                float fx = MathF.Sin(a) * out_, fz = MathF.Cos(a) * out_;
                Box(fx - half, fx + half, y - tall, y, fz - half, fz + half, ripe, ripe, ripe, White, bottom: true);
            }
        }

        /// <summary>A torch: an iron post with a bowl at a man's height and a flame of three tongues, lit always.</summary>
        public void Torch()
        {
            var iron = IronArt();
            // Hot and pale at its heart, red where a tongue ends, with licks of the one running up into the other
            var flame = kit.Face("mon.b.flame", 32, 64, c =>
            {
                for (int y = 0; y < 64; y++)
                    for (int x = 0; x < 32; x++)
                    {
                        float lick = 0.09f * MathF.Sin(x * MathF.Tau / 16f + y * 0.16f) + 0.05f * MathF.Sin(x * MathF.Tau / 8f - y * 0.31f);
                        float up = Math.Clamp(1f - y / 63f + lick, 0f, 1f);
                        Color deep = new(214, 62, 24, 255), red = new(240, 112, 36, 255), gold = new(255, 176, 62, 255), pale = new(255, 236, 160, 255);
                        c.Rect(x, y, 1, 1, up > 0.72f ? PixelCanvas.Mix(red, deep, (up - 0.72f) / 0.28f)
                            : up > 0.38f ? PixelCanvas.Mix(gold, red, (up - 0.38f) / 0.34f) : PixelCanvas.Mix(pale, gold, up / 0.38f));
                    }
                Pix.Lit(c, 0, 0, 32, 64, ArtSheet.OwnLight);
            });
            Box(-0.24f, 0.24f, -0.3f, 0.12f, -0.24f, 0.24f, iron, iron, iron, White);
            Beam(new(0, 0.1f, 0), new(0, 1.35f, 0), 0.05f, iron, White);
            foreach (float y in new[] { 0.16f, 0.72f, 1.22f }) Lathe(0, 0, new[] { (0.05f, y - 0.03f), (0.085f, y), (0.05f, y + 0.03f) }, 12, iron, White);
            Lathe(0, 0, new[] { (0.05f, 1.25f), (0.15f, 1.34f), (0.25f, 1.48f), (0.29f, 1.62f), (0.31f, 1.63f), (0.29f, 1.65f), (0.2f, 1.58f) }, 16, iron, White);
            // Seven tongues, each a drop of fire drawn up to a point that leans its own way
            for (int i = 0; i < 7; i++)
            {
                float a = MathF.Tau * i / 6f + 0.4f, out_ = i == 6 ? 0f : 0.105f, wide = i == 6 ? 0.135f : 0.085f + 0.018f * (i * 2 % 3), top = i == 6 ? 0.86f : 0.42f + 0.13f * (i * 3 % 4);
                Vector3 At(float t)
                {
                    float sway = t * t * 0.09f;
                    return new(MathF.Sin(a) * out_ * (1f - 0.35f * t) + sway * MathF.Sin(i * 2.1f + t * 3.4f), 1.57f + top * t, MathF.Cos(a) * out_ * (1f - 0.35f * t) + sway * MathF.Cos(i * 1.7f + t * 3.1f));
                }
                const int steps = 9, sides = 9;
                float Round(float t) => wide * MathF.Pow(1f - t, 0.8f) * (0.62f + 1.5f * t * (1f - t) * (1f + (1f - t)));
                for (int k = 0; k < steps; k++)
                {
                    float t0 = k / (float)steps, t1 = (k + 1) / (float)steps;
                    Vector3 p0 = At(t0), p1 = At(t1);
                    float r0 = Round(t0), r1 = Round(t1);
                    for (int j = 0; j < sides; j++)
                    {
                        float b0 = MathF.Tau * j / sides, b1 = MathF.Tau * (j + 1) / sides, bm = (b0 + b1) / 2f;
                        Vector3 R(float b) => new(MathF.Sin(b), 0f, MathF.Cos(b));
                        QPart(p0 + R(b0) * r0, p0 + R(b1) * r0, p1 + R(b1) * r1, p1 + R(b0) * r1, flame, j / (float)sides, (j + 1) / (float)sides, 1f - t1, 1f - t0, White, R(bm));
                    }
                }
            }
        }

        /// <summary>A stone full of electricity: five blue crystals leaning out of one foot, the longest the box's height, lit from inside.</summary>
        public void ChargedStone()
        {
            float high = MathF.Max(1.2f, h), r = MathF.Min(w, d) / 2f;
            var glow = kit.Face("mon.b.charge", 16, 32, c =>
            {
                for (int y = 0; y < 32; y++) c.HLine(0, y, 16, PixelCanvas.Mix(ChargeLight, ChargeDark, y / 40f));
                c.VLine(3, 0, 32, ChargeLight);
                c.VLine(12, 0, 32, Charge);
                Pix.Lit(c, 0, 0, 16, 32, ArtSheet.OwnLight);
            });
            for (int i = 0; i < 5; i++)
            {
                float a = MathF.Tau * i / 5f, tall = i == 0 ? high : high * (0.45f + 0.12f * (i * 2 % 4)), lean = i == 0 ? 0.05f : 0.55f;
                var foot = new Vector3(MathF.Sin(a) * r * 0.35f, -0.3f, MathF.Cos(a) * r * 0.35f);
                var neck = foot + new Vector3(MathF.Sin(a) * r * lean, tall * 0.8f, MathF.Cos(a) * r * lean);
                var tip = foot + new Vector3(MathF.Sin(a) * r * lean * 1.2f, tall + 0.3f, MathF.Cos(a) * r * lean * 1.2f);
                float half = i == 0 ? r * 0.3f : r * 0.2f;
                Beam(foot, neck, half, glow, White, half * 0.9f);
                Beam(neck, tip, half * 0.9f, glow, PixelCanvas.Light1(White, 0f), 0.01f);
            }
        }
    }
}
