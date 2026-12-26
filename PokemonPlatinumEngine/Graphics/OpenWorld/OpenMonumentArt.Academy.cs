using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The front of Mesagoza's academy (2026-12-26; style guide, "Monuments", "The academy's front"): what makes a long plain
/// hall the city's crown, our own and laid over the hall's façade (which stays the buildings' kit's): a gate tower with
/// a deep arch before the door, a round window with the academy's own mark, a clock, a glazed dome and its lantern; a
/// round tower at each corner under a tiled cone; long banners between them.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly Color Glaze = new(226, 122, 44, 255);
    private static readonly Color GlazeDeep = new(168, 72, 32, 255);
    private static readonly Color GlazeBlue = new(44, 82, 140, 255);

    private sealed partial class Mason
    {
        public void AcademyFront()
        {
            var stone = CarvedStone();
            float hw = w / 2f, wall = d / 2f - 0.6f, porch = wall + 1.9f;
            const float gate = 4.7f, arch = 2.0f, spring = 3.3f, first = 6.1f, second = 11.6f, third = 15.9f;

            // The gate: two piers and the arch between them, deep enough to walk under, the hall's own door behind
            foreach (int s in new[] { -1, 1 })
            {
                float a = s < 0 ? -gate : arch, b = s < 0 ? -arch : gate;
                StoneBox(a, b, -0.3f, first, wall - 0.4f, porch);
                Cornice(a - 0.12f, b + 0.12f, -0.3f, 0.75f, wall - 0.4f, porch + 0.12f);
                Column(s * (gate - 0.75f), porch + 0.45f, 0f, first - 0.9f, 0.34f);
                Column(s * (arch + 0.62f), porch + 0.45f, 0f, first - 0.9f, 0.34f);
            }
            const int flats = 14;
            for (int i = 0; i < flats; i++)
            {
                float a0 = MathF.PI * i / flats, a1 = MathF.PI * (i + 1) / flats;
                Vector3 p0 = new(MathF.Cos(a0) * arch, spring + MathF.Sin(a0) * arch, porch), p1 = new(MathF.Cos(a1) * arch, spring + MathF.Sin(a1) * arch, porch);
                Vector3 back = new(0, 0, wall - 0.4f - porch);
                var plain = Flat(1, 1);
                // The spandrel over it, the ring of stones round it and its soffit
                Q(p1, p0, new(p0.X, first, porch), new(p1.X, first, porch), plain, White, Vector3.UnitZ);
                Vector3 o0 = new(MathF.Cos(a0) * (arch + 0.55f), spring + MathF.Sin(a0) * (arch + 0.55f), porch + 0.1f), o1 = new(MathF.Cos(a1) * (arch + 0.55f), spring + MathF.Sin(a1) * (arch + 0.55f), porch + 0.1f);
                var lift = new Vector3(0, 0, 0.1f);
                Q(p1 + lift, p0 + lift, o0, o1, plain, i % 2 == 0 ? White : new Color(222, 178, 140, 255), Vector3.UnitZ);
                Q(p0 + back, p0 + lift, p1 + lift, p1 + back, plain, new Color(196, 190, 180, 255), -Vector3.Normalize(new Vector3(MathF.Cos((a0 + a1) / 2f), MathF.Sin((a0 + a1) / 2f), 0)));
            }
            Cornice(-gate - 0.35f, gate + 0.35f, first, first + 0.75f, wall - 3f, porch + 0.95f);

            // The storey of the round window, and the clock's over it
            const float mid = gate - 0.5f, top = gate - 1.1f;
            StoneBox(-mid, mid, first + 0.75f, second, wall - 3.4f, porch - 0.3f);
            foreach (int s in new[] { -1, 1 }) Column(s * (mid - 0.45f), porch, first + 0.75f, second - 0.1f, 0.3f);
            Plaque(0, (first + second) / 2f + 0.45f, porch - 0.26f, 1.95f, EmblemArt());
            Cornice(-mid - 0.35f, mid + 0.35f, second, second + 0.6f, wall - 3.8f, porch + 0.25f);
            float front = porch - 0.8f, deep = wall - 3.6f;
            StoneBox(-top, top, second + 0.6f, third, deep, front);
            Plaque(0, (second + third) / 2f + 0.3f, front + 0.04f, 1.25f, ClockArt());
            foreach (int s in new[] { -1, 1 }) Column(s * (top - 0.4f), front + 0.2f, second + 0.6f, third - 0.1f, 0.24f);
            Cornice(-top - 0.4f, top + 0.4f, third, third + 0.6f, deep - 0.4f, front + 0.5f);

            // The dome, ribbed in two glazes, and its lantern
            float cz = (deep + front) / 2f, r = MathF.Min(top, (front - deep) / 2f) * 0.96f, y = third + 0.6f;
            Round(0, cz, new[] { (r, y), (r, y + 0.9f), (r + 0.16f, y + 1.0f), (r + 0.16f, y + 1.2f) }, 28, stone, White, 7);
            y += 1.2f;
            Round(0, cz, new[] { (r + 0.02f, y), (r * 0.98f, y + r * 0.28f), (r * 0.88f, y + r * 0.58f), (r * 0.68f, y + r * 0.86f), (r * 0.42f, y + r * 1.06f), (r * 0.2f, y + r * 1.14f) }, 32, RibbedGlaze(), White, 4);
            float ly = y + r * 1.13f;
            Round(0, cz, new[] { (0.75f, ly), (0.62f, ly + 0.2f), (0.55f, ly + 0.25f), (0.55f, ly + 1.6f), (0.78f, ly + 1.7f), (0.78f, ly + 1.85f) }, 14, stone, White, 7);
            Round(0, cz, new[] { (0.76f, ly + 1.85f), (0.5f, ly + 2.4f), (0.12f, ly + 3.2f), (0.05f, ly + 3.4f) }, 14, RibbedGlaze(), White, 2);
            Finial(0, ly + 3.35f, cz, 1f);

            // The corner towers
            foreach (int s in new[] { -1, 1 })
            {
                float x = s * (hw - 1.6f), z = wall - 1.3f;
                const float tr = 2.4f, high = 11.4f;
                Round(x, z, new[] { (tr + 0.25f, -0.4f), (tr + 0.25f, 0.9f), (tr + 0.05f, 1.1f), (tr, 1.15f), (tr, 5.7f), (tr + 0.18f, 5.8f), (tr + 0.18f, 6.05f), (tr, 6.15f), (tr, high - 0.6f), (tr + 0.35f, high - 0.15f), (tr + 0.45f, high), (tr + 0.45f, high + 0.3f) }, 24, stone, White, 6);
                for (int i = 0; i < 8; i++)
                {
                    float a = MathF.Tau * i / 8f;
                    if (MathF.Cos(a) < -0.3f) continue;
                    foreach (float foot in new[] { 2.1f, 7.1f }) TowerWindow(x, z, tr, a, foot);
                }
                Round(x, z, new[] { (tr + 0.6f, high + 0.25f), (tr * 0.8f, high + 2.1f), (tr * 0.42f, high + 4.6f), (0.08f, high + 7.2f) }, 24, ScaleTiles(), White, 4);
                Finial(x, high + 7.1f, z, 0.8f);
            }

            // Banners down the hall's front, the academy's two colours by turns
            float from = gate + 2.4f, to = hw - 5.6f;
            for (int i = 0; i < 3; i++)
                foreach (int s in new[] { -1, 1 })
                {
                    float x = s * (from + (to - from) * i / 2f), z = wall + 0.78f;
                    Bar(new Vector3[] { new(x - 0.72f, 4.55f, z), new(x + 0.72f, 4.55f, z) }, 0.035f, BronzeArt());
                    var cloth = BannerArt(i % 2);
                    for (int k = 0; k < 6; k++)
                    {
                        float y1 = 4.52f - k * 0.62f, y0 = y1 - 0.62f, wave0 = 0.06f * MathF.Sin((k + 1) * 1.3f), wave1 = 0.06f * MathF.Sin(k * 1.3f);
                        var n = Vector3.Normalize(new Vector3(0, (wave1 - wave0) * -0.9f, 1f));
                        QPart(new(x - 0.56f, y0, z + wave0), new(x + 0.56f, y0, z + wave0), new(x + 0.56f, y1, z + wave1), new(x - 0.56f, y1, z + wave1), cloth, 0f, 1f, k / 6f, (k + 1) / 6f, White, n);
                    }
                }
        }

        /// <summary>A round panel on a front, in a moulded ring.</summary>
        private void Plaque(float x, float y, float z, float r, Art art)
        {
            const int flats = 32;
            var tc = new Vector2(art.X + art.Width / 2f, art.Y + art.Height / 2f);
            var half = new Vector2(art.Width / 2f, art.Height / 2f) * 0.97f;
            var plain = Flat(1, 1);
            for (int i = 0; i < flats; i++)
            {
                float a0 = MathF.Tau * i / flats, a1 = MathF.Tau * (i + 1) / flats;
                Vector3 At(float a, float q, float lift) => new(x + MathF.Cos(a) * q, y + MathF.Sin(a) * q, z + lift);
                Vector2 Uv(float a) => tc + new Vector2(MathF.Cos(a), -MathF.Sin(a)) * half;
                Mesh.Tri(At(0, 0, 0.03f), At(a0, r, 0.03f), At(a1, r, 0.03f), tc, Uv(a0), Uv(a1), Vector3.UnitZ, Vector3.UnitZ, Vector3.UnitZ, White, White, White);
                var outward = new Vector3(MathF.Cos((a0 + a1) / 2f), MathF.Sin((a0 + a1) / 2f), 0);
                Q(At(a0, r, 0.03f), At(a0, r + 0.12f, 0.2f), At(a1, r + 0.12f, 0.2f), At(a1, r, 0.03f), plain, White, Vector3.Normalize(Vector3.UnitZ - outward));
                Q(At(a0, r + 0.12f, 0.2f), At(a0, r + 0.32f, 0f), At(a1, r + 0.32f, 0f), At(a1, r + 0.12f, 0.2f), plain, White, Vector3.Normalize(Vector3.UnitZ + outward));
            }
        }

        private void Finial(float x, float y, float z, float k) =>
            Round(x, z, new[] { (0.05f * k, y), (0.05f * k, y + 0.3f * k), (0.2f * k, y + 0.45f * k), (0.26f * k, y + 0.65f * k), (0.18f * k, y + 0.85f * k), (0.05f * k, y + 1f * k), (0.03f * k, y + 1.7f * k), (0f, y + 1.8f * k) }, 10, GiltArt(), White, 5);

        private void TowerWindow(float cx, float cz, float r, float a, float foot)
        {
            var n = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
            var side = new Vector3(n.Z, 0, -n.X);
            var at = new Vector3(cx, foot, cz) + n * (r + 0.02f);
            Q(at - side * 0.5f, at + side * 0.5f, at + side * 0.5f + new Vector3(0, 2.6f, 0), at - side * 0.5f + new Vector3(0, 2.6f, 0), LancetArt(), White, n);
            // Its sill, standing proud
            var sill = Flat(1, 1);
            Vector3 b0 = at - side * 0.62f + n * 0.16f - new Vector3(0, 0.16f, 0), b1 = at + side * 0.62f + n * 0.16f - new Vector3(0, 0.16f, 0), up = new(0, 0.16f, 0);
            Q(b0, b1, b1 + up, b0 + up, sill, White, n);
            Q(b0 + up, b1 + up, b1 + up - n * 0.2f, b0 + up - n * 0.2f, sill, White, Vector3.UnitY);
        }

        private Art GiltArt() => kit.Face("mon.a.gilt", 8, 8, c => c.Rect(0, 0, 8, 8, Gilt));

        /// <summary>Overlapping round-ended tiles in the academy's orange, here and there a deeper one.</summary>
        private Art ScaleTiles() => kit.Face("mon.a.scales", 64, 160, c =>
        {
            var rolls = new Rolls(61);
            c.Rect(0, 0, 64, 160, GlazeDeep);
            for (int row = 19; row >= 0; row--)
                for (int i = -1; i < 8; i++)
                {
                    int x0 = i * 8 + (row % 2) * 4, y0 = row * 8;
                    var tone = PixelCanvas.Mix(Glaze, GlazeDeep, rolls.In(0f, 0.55f));
                    for (int y = 0; y < 12; y++)
                        for (int x = 0; x < 8; x++)
                        {
                            float px = x - 3.5f, py = y - 8f;
                            if (y > 8 && px * px + py * py > 14f) continue;
                            int X = ((x0 + x) % 64 + 64) % 64, Yy = y0 + y;
                            if (Yy >= 160) continue;
                            bool rim = y >= 7 && px * px + py * py > 8f || x is 0 or 7;
                            c.SetRaw(X, Yy, rim ? PixelCanvas.Shadow(tone, 0.35f) : y < 3 ? PixelCanvas.Shadow(tone, 0.18f) : x is 2 or 3 ? PixelCanvas.Light1(tone, 0.2f) : tone);
                        }
                }
        });

        /// <summary>A dome's glaze: orange tiles between ribs of blue.</summary>
        private Art RibbedGlaze() => kit.Face("mon.a.ribs", 48, 96, c =>
        {
            for (int y = 0; y < 96; y++)
                for (int x = 0; x < 48; x++)
                {
                    bool rib = x is < 5 or > 43;
                    int row = y / 6, shift = row % 2 * 3;
                    bool joint = y % 6 == 0 || (x + shift) % 6 == 0;
                    var tone = rib ? GlazeBlue : PixelCanvas.Mix(Glaze, GlazeDeep, ((row * 7 + (x + shift) / 6 * 5) % 9) / 14f);
                    c.SetRaw(x, y, joint && !rib ? PixelCanvas.Shadow(tone, 0.35f) : rib && x is 1 or 45 ? PixelCanvas.Light1(tone, 0.35f) : tone);
                }
        });

        /// <summary>The academy's mark, our own: an open book under a rising sun of twelve rays, on blue glass in a gilt ring.</summary>
        private Art EmblemArt() => kit.Face("mon.a.emblem", 128, 128, c =>
        {
            var night = new Color(38, 62, 112, 255);
            var page = new Color(248, 240, 220, 255);
            for (int y = 0; y < 128; y++)
                for (int x = 0; x < 128; x++)
                {
                    float px = (x - 63.5f) / 63.5f, py = (y - 63.5f) / 63.5f, q = MathF.Sqrt(px * px + py * py);
                    var tone = PixelCanvas.Mix(new Color(72, 122, 178, 255), night, Smooth(0.1f, 0.95f, q));
                    if (q > 0.86f) tone = q > 0.95f ? GlazeDeep : Gilt;
                    else
                    {
                        float sy = py + 0.02f, sq = MathF.Sqrt(px * px + sy * sy), a = MathF.Atan2(-sy, px);
                        bool ray = sq is > 0.36f and < 0.74f && MathF.Abs(MathF.IEEERemainder(a, MathF.PI / 6f)) * sq < 0.075f * (0.80f - sq) / 0.44f + 0.012f;
                        if (sy < 0.06f && (sq < 0.29f || ray)) tone = sq < 0.29f ? new Color(250, 176, 62, 255) : Gilt;
                        // The book: two leaves falling from the spine, lines on them
                        float ax = MathF.Abs(px), roof = 0.13f - 0.07f * MathF.Sin(MathF.Min(1f, ax / 0.62f) * MathF.PI), floor = roof + 0.40f;
                        if (ax < 0.62f && py > roof && py < floor + 0.05f)
                            tone = py > floor ? GlazeDeep : ax < 0.018f ? PixelCanvas.Shadow(page, 0.45f) : ax is > 0.1f and < 0.54f && MathF.Abs(MathF.IEEERemainder(py - roof, 0.085f)) < 0.014f && py - roof > 0.05f && floor - py > 0.05f ? PixelCanvas.Shadow(page, 0.38f) : PixelCanvas.Shadow(page, 0.22f * MathF.Max(0f, 1f - ax / 0.16f));
                    }
                    c.SetRaw(x, y, tone);
                }
        });

        /// <summary>A clock of twelve marks at ten past ten, its face lit after dark.</summary>
        private Art ClockArt() => kit.Face("mon.a.clock", 96, 96, c =>
        {
            var face = new Color(250, 244, 226, 255);
            var ink = new Color(44, 40, 52, 255);
            for (int y = 0; y < 96; y++)
                for (int x = 0; x < 96; x++)
                {
                    float px = (x - 47.5f) / 47.5f, py = (y - 47.5f) / 47.5f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(px, -py);
                    bool mark = q is > 0.68f and < 0.86f && MathF.Abs(MathF.IEEERemainder(a, MathF.Tau / 12f)) * q < 0.035f;
                    bool Hand(float at, float length, float wide) { float dx = MathF.Sin(at), dy = -MathF.Cos(at), t = px * dx + py * dy, s = MathF.Abs(px * dy - py * dx); return t > -0.1f && t < length && s < wide * (1.15f - t / length * 0.6f); }
                    var tone = q > 0.93f ? Gilt : mark || q < 0.07f || Hand(MathF.Tau * 10.17f / 12f, 0.46f, 0.055f) || Hand(MathF.Tau * 10f / 60f, 0.7f, 0.038f) ? ink : face;
                    c.SetRaw(x, y, tone);
                }
        });

        /// <summary>A tall window with a round head in a stone frame, leaded panes lit from inside after dark.</summary>
        private Art LancetArt() => kit.Face("mon.a.lancet", 32, 84, c =>
        {
            for (int y = 0; y < 84; y++)
                for (int x = 0; x < 32; x++)
                {
                    float px = x - 15.5f, over = 15f - y, q = over > 0 ? MathF.Sqrt(px * px + over * over) : MathF.Abs(px);
                    if (q > 15.8f) { c.SetRaw(x, y, new Color(Stone.R, Stone.G, Stone.B, (byte)0)); continue; }
                    if (q > 11.5f || y > 80) { c.SetRaw(x, y, q > 14.5f ? StoneShade : StoneLight); continue; }
                    bool lead = x is 15 or 16 || y % 13 == 0;
                    var pane = PixelCanvas.Mix(new Color(74, 112, 156, 255), new Color(154, 192, 214, 255), Smooth(-0.6f, 1f, MathF.Sin(x * 0.35f + y * 0.16f)));
                    c.SetRaw(x, y, lead ? new Color(52, 54, 64, 255) : q > 10.3f ? PixelCanvas.Shadow(pane, 0.4f) : new Color(pane.R, pane.G, pane.B, ArtSheet.HomeLight));
                }
        });

        /// <summary>A long banner in one of the academy's two colours, a gilt hem, the sun of its mark, its foot cut to two points.</summary>
        private Art BannerArt(int look) => kit.Face($"mon.a.banner{look}", 40, 152, c =>
        {
            var cloth = look == 0 ? new Color(206, 92, 36, 255) : new Color(92, 58, 138, 255);
            for (int y = 0; y < 152; y++)
                for (int x = 0; x < 40; x++)
                {
                    float px = x - 19.5f, py = y - 34f, q = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px);
                    if (y > 134 + MathF.Abs(px) * 0.85f) { c.SetRaw(x, y, new Color(cloth.R, cloth.G, cloth.B, (byte)0)); continue; }
                    bool hem = x is < 3 or > 36 || y > 129 + MathF.Abs(px) * 0.85f, sun = q < 7f || q is > 8.5f and < 14.5f && MathF.Abs(MathF.IEEERemainder(a, MathF.PI / 6f)) * q < 1.5f;
                    bool bar = y is > 60 and < 64 or > 68 and < 70;
                    var tone = PixelCanvas.Shadow(cloth, 0.10f + 0.10f * MathF.Sin(x * 0.5f));
                    c.SetRaw(x, y, hem || sun || bar && x is > 5 and < 34 ? Gilt : tone);
                }
        });
    }
}
