using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// Kitakami's pieces (plan 34 · PD10; style guide, "Monuments", "Kitakami"), our own: the boards the valley's old tale is
/// painted on, the three stones of Loyalty Plaza in their paper masks, the lines of festival lanterns, the bus and its
/// shelter, and the apples of the orchards' trees.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly Color MossTimber = new(98, 70, 50, 255);
    private static readonly Color MossTimberLight = new(136, 102, 72, 255);
    private static readonly Color MossTimberDark = new(66, 46, 36, 255);
    private static readonly Color Thatch = new(178, 150, 96, 255);
    private static readonly Color ThatchDark = new(134, 108, 64, 255);
    private static readonly Color BoardPaper = new(236, 224, 192, 255);
    private static readonly Color BoardInk = new(58, 48, 52, 255);
    private static readonly Color OldStone = new(138, 138, 128, 255);
    private static readonly Color OldStoneLight = new(170, 170, 156, 255);
    private static readonly Color OldStoneDark = new(98, 100, 94, 255);
    private static readonly Color StoneMoss = new(104, 126, 78, 255);
    private static readonly Color BusCream = new(238, 230, 206, 255);
    private static readonly Color BusTeal = new(46, 128, 122, 255);

    private sealed partial class Mason
    {
        private Art MossTimberArt() => kit.Face("mon.k.timber", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, MossTimber);
            c.VLine(1, 0, 16, MossTimberLight);
            c.VLine(6, 0, 16, MossTimberDark);
            c.VLine(12, 0, 16, MossTimberDark);
        });

        private Art ThatchArt() => kit.Face("mon.k.thatch", 32, 16, c =>
        {
            c.Rect(0, 0, 32, 16, Thatch);
            for (int x = 0; x < 32; x += 3) c.VLine(x, 0, 16, ThatchDark);
            for (int x = 1; x < 32; x += 6) c.VLine(x, 3, 9, PixelCanvas.Light1(Thatch, 0.25f));
            c.HLine(0, 5, 32, ThatchDark);
            c.HLine(0, 11, 32, ThatchDark);
            c.HLine(0, 15, 32, PixelCanvas.Shadow(ThatchDark, 0.3f));
        });

        /// <summary>A little gabled roof of thatch along x between two heights, its undersides and gables closed.</summary>
        private void ThatchRoof(float hx, float hz, float eave, float ridge)
        {
            var straw = ThatchArt();
            var wood = MossTimberArt();
            var nf = Vector3.Normalize(new Vector3(0, hz, ridge - eave));
            var nb = Vector3.Normalize(new Vector3(0, hz, -(ridge - eave)));
            var under = PixelCanvas.Shadow(White, 0.35f);
            const float thick = 0.12f;
            Q(new(-hx, eave, hz), new(hx, eave, hz), new(hx, ridge, 0), new(-hx, ridge, 0), straw, White, nf);
            Q(new(hx, eave, -hz), new(-hx, eave, -hz), new(-hx, ridge, 0), new(hx, ridge, 0), straw, White, nb);
            Q(new(hx, eave - thick, hz), new(-hx, eave - thick, hz), new(-hx, ridge - thick, 0), new(hx, ridge - thick, 0), wood, under, -nf);
            Q(new(-hx, eave - thick, -hz), new(hx, eave - thick, -hz), new(hx, ridge - thick, 0), new(-hx, ridge - thick, 0), wood, under, -nb);
            Q(new(-hx, eave - thick, hz), new(hx, eave - thick, hz), new(hx, eave, hz), new(-hx, eave, hz), straw, PixelCanvas.Shadow(White, 0.2f), Vector3.UnitZ);
            Q(new(hx, eave - thick, -hz), new(-hx, eave - thick, -hz), new(-hx, eave, -hz), new(hx, eave, -hz), straw, PixelCanvas.Shadow(White, 0.2f), -Vector3.UnitZ);
            foreach (float x in new[] { -hx, hx })
            {
                var n = x < 0 ? -Vector3.UnitX : Vector3.UnitX;
                foreach (float z in new[] { -hz, hz })
                {
                    Vector3 a = new(x, eave - thick, z), b = new(x, ridge - thick, 0), c = new(x, ridge, 0), e = new(x, eave, z);
                    if (z > 0 == x > 0) Q(a, b, c, e, straw, White, n);
                    else Q(b, a, e, c, straw, White, n);
                }
            }
        }

        /// <summary>
        /// A tale board: two posts, a wide panel of paper-pale boards under a little roof of thatch, and on it a scene of the
        /// valley's old tale in flat ink: three masks over a village (0), the mountain with a figure under it (1), a mask alone
        /// among apple boughs (2), by where it stands.
        /// </summary>
        public void TaleBoard(int scene)
        {
            float hw = MathF.Max(1.1f, w / 2f - 0.15f);
            var wood = MossTimberArt();
            foreach (float x in new[] { -hw, hw }) Box(x - 0.08f, x + 0.08f, -0.3f, 2.3f, -0.08f, 0.08f, wood, wood, wood, White);
            var panel = kit.Face($"mon.k.tale{scene}", 64, 36, c =>
            {
                c.Rect(0, 0, 64, 36, MossTimberDark);
                c.Rect(2, 2, 60, 32, BoardPaper);
                for (int x = 14; x < 62; x += 12) c.VLine(x, 2, 32, PixelCanvas.Shadow(BoardPaper, 0.12f));
                void Mask(int mx, int my, Color face, Color mark)
                {
                    c.Disc(mx, my, 5.5f, BoardInk);
                    c.Disc(mx, my, 4.5f, face);
                    c.Rect(mx - 3, my - 1, 2, 1, BoardInk);
                    c.Rect(mx + 2, my - 1, 2, 1, BoardInk);
                    c.Rect(mx - 1, my + 2, 3, 1, mark);
                }
                Color teal = new(70, 150, 128, 255), red = new(188, 62, 52, 255), blue = new(74, 110, 170, 255), gold = new(212, 160, 62, 255);
                if (scene == 0)
                {
                    // Three helpers over the village's roofs
                    for (int i = 0; i < 3; i++) Mask(16 + i * 16, 12, i == 0 ? blue : i == 1 ? gold : red, BoardInk);
                    for (int i = 0; i < 4; i++)
                    {
                        int hx = 8 + i * 13;
                        for (int k = 0; k < 5; k++) c.HLine(hx + 4 - k, 22 + k, 2 * k + 1, BoardInk);
                        c.Rect(hx + 1, 27, 7, 5, PixelCanvas.Mix(BoardInk, BoardPaper, 0.35f));
                    }
                }
                else if (scene == 1)
                {
                    // The mountain, and one small figure at its foot
                    for (int k = 0; k < 24; k++) c.HLine(32 - k, 6 + k, 2 * k + 1, PixelCanvas.Mix(new Color(92, 104, 128, 255), BoardPaper, k / 60f));
                    c.HLine(29, 6, 7, blue);
                    c.HLine(28, 7, 9, blue);
                    c.Rect(9, 24, 3, 7, BoardInk);
                    Mask(10, 21, teal, red);
                    c.HLine(2, 31, 60, new Color(120, 146, 92, 255));
                }
                else
                {
                    // The mask alone, apple boughs either side
                    Mask(32, 17, teal, red);
                    foreach (int s in new[] { -1, 1 })
                        for (int i = 0; i < 6; i++)
                        {
                            int bx = 32 + s * (11 + i * 3), by = 26 - i * 2;
                            c.Rect(Math.Min(bx, bx + s * 2), by, 3, 1, MossTimber);
                            c.Rect(bx, by - 3, 3, 2, new Color(98, 140, 78, 255));
                            if (i % 2 == 0) c.Rect(bx, by + 1, 2, 2, red);
                        }
                }
            });
            Box(-hw + 0.08f, hw - 0.08f, 0.75f, 2.0f, -0.05f, 0.05f, panel, wood, wood, White, back: wood, bottom: true);
            ThatchRoof(hw + 0.35f, 0.55f, 2.15f, 2.62f);
        }

        /// <summary>
        /// One of Loyalty Plaza's three stones: a rounded old stone shoulder-high on a square foot, moss up one side, a rope round
        /// it and a paper mask hung on its face, the three told apart by the mask's colour.
        /// </summary>
        public void GuardianStone(int which)
        {
            float height = MathF.Min(MathF.Max(1.4f, h), 2.4f), r = MathF.Min(0.62f, MathF.Min(w, d) / 2f);
            var rough = kit.Face("mon.k.stone", 32, 32, c =>
            {
                c.Rect(0, 0, 32, 32, OldStone);
                for (int i = 0; i < 70; i++)
                {
                    int x = i * 13 % 32, y = i * 7 % 32;
                    c.SetRaw(x, y, i % 3 == 0 ? OldStoneLight : OldStoneDark);
                    if (i % 4 == 0) c.HLine(x, y, Math.Min(3, 32 - x), i % 8 == 0 ? OldStoneLight : OldStoneDark);
                }
                for (int x = 0; x < 32; x++) for (int y = 24 + x * 5 % 4; y < 32; y++) c.SetRaw(x, y, y % 3 == 0 ? PixelCanvas.Shadow(StoneMoss, 0.25f) : StoneMoss);
            });
            Box(-r - 0.25f, r + 0.25f, -0.3f, 0.28f, -r - 0.2f, r + 0.2f, rough, rough, rough, PixelCanvas.Shadow(White, 0.1f));
            // (each leans and swells its own way, so the three read as three)
            float belly = which == 0 ? 1.12f : which == 1 ? 0.88f : 1f;
            Lathe(0, 0, new[] { (r * 0.92f, 0.28f), (r * belly, height * 0.4f), (r * 0.86f, height * 0.72f), (r * 0.5f, height * 0.93f), (0.04f, height) }, 9, rough, White, which * 0.4f);
            var rope = kit.Face("mon.k.rope", 16, 4, c =>
            {
                c.Rect(0, 0, 16, 4, new Color(222, 208, 170, 255));
                for (int x = 0; x < 16; x += 4) { c.SetRaw(x, 3, ThatchDark); c.SetRaw(x + 1, 2, ThatchDark); c.SetRaw(x + 2, 1, ThatchDark); c.SetRaw(x + 3, 0, ThatchDark); }
            });
            Lathe(0, 0, new[] { (r * (belly + 0.92f) / 2f + 0.03f, height * 0.34f), (r * belly + 0.05f, height * 0.42f) }, 9, rope, White, which * 0.4f);
            Color[] faces = { new(74, 110, 170, 255), new(212, 160, 62, 255), new(188, 62, 82, 255) };
            var mask = kit.Face($"mon.k.mask{which}", 16, 16, c =>
            {
                for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                c.Disc(7.5f, 8f, 7.4f, BoardInk);
                c.Disc(7.5f, 8f, 6.4f, faces[which % 3]);
                c.Rect(3, 6, 3, 2, BoardPaper);
                c.Rect(10, 6, 3, 2, BoardPaper);
                c.Rect(4, 6, 1, 2, BoardInk);
                c.Rect(11, 6, 1, 2, BoardInk);
                if (which == 0) { c.Rect(5, 11, 6, 1, BoardInk); c.Rect(7, 9, 2, 1, BoardInk); }
                else if (which == 1) { c.Rect(6, 11, 4, 2, BoardInk); c.Rect(2, 3, 3, 1, BoardInk); c.Rect(11, 3, 3, 1, BoardInk); }
                else { c.HLine(4, 11, 8, BoardInk); c.SetRaw(4, 10, BoardInk); c.SetRaw(11, 10, BoardInk); c.Rect(7, 2, 2, 2, new Color(240, 210, 120, 255)); }
            });
            float mr = 0.3f, my = height * 0.66f, mz = r * 0.98f;
            var tilt = Vector3.Normalize(new Vector3(0, 0.25f, 1));
            Q(new(-mr, my - mr, mz + 0.06f), new(mr, my - mr, mz + 0.06f), new(mr, my + mr, mz - 0.08f), new(-mr, my + mr, mz - 0.08f), mask, White, tilt);
        }

        /// <summary>
        /// A line of festival lanterns along the box's width: a post at each end, a cord between them that sags, and paper lanterns
        /// hung on it, red and white by turns, lit after dark.
        /// </summary>
        public void LanternLine()
        {
            float hw = w / 2f, top = MathF.Min(MathF.Max(3f, h), 4.2f), sag = MathF.Min(0.6f, w * 0.05f);
            var wood = MossTimberArt();
            foreach (float x in new[] { -hw + 0.07f, hw - 0.07f }) Box(x - 0.07f, x + 0.07f, -0.4f, top + 0.15f, -0.07f, 0.07f, wood, wood, wood, White);
            int n = Math.Max(2, (int)MathF.Round(w / 1.5f));
            float Y(float x) => top - sag * (1 - x / hw * (x / hw));
            var cord = IronArt();
            for (int i = 0; i < n; i++)
            {
                float a = -hw + w * i / n, b = -hw + w * (i + 1) / n;
                Q(new(a, Y(a) - 0.02f, 0), new(b, Y(b) - 0.02f, 0), new(b, Y(b) + 0.02f, 0), new(a, Y(a) + 0.02f, 0), cord, White, Vector3.UnitZ);
                Q(new(b, Y(b) - 0.02f, 0), new(a, Y(a) - 0.02f, 0), new(a, Y(a) + 0.02f, 0), new(b, Y(b) + 0.02f, 0), cord, White, -Vector3.UnitZ);
                float x = (a + b) / 2f, y = Y(x) - 0.12f;
                var paper = LanternPaper(i % 2 == 0);
                Lathe(x, 0, new[] { (0.1f, y - 0.52f), (0.2f, y - 0.4f), (0.22f, y - 0.24f), (0.19f, y - 0.08f), (0.1f, y) }, 7, paper, White);
                Lathe(x, 0, new[] { (0.1f, y), (0.09f, y + 0.06f) }, 7, IronArt(), White);
                Lathe(x, 0, new[] { (0.07f, y - 0.58f), (0.1f, y - 0.52f) }, 7, IronArt(), White);
            }
        }

        private Art LanternPaper(bool red) => kit.Face(red ? "mon.k.lantern.r" : "mon.k.lantern.w", 8, 16, c =>
        {
            var paper = red ? new Color(214, 70, 48, 255) : new Color(248, 236, 200, 255);
            c.Rect(0, 0, 8, 16, paper);
            Pix.Lit(c, 0, 0, 8, 16, ArtSheet.PublicLight);
            for (int y = 3; y < 16; y += 4) c.HLine(0, y, 8, PixelCanvas.Shadow(paper, 0.25f));
        });

        /// <summary>A country bus stop: a lean-to of dark timber open at its front, a bench along its back wall and a round sign on a post beside it.</summary>
        public void BusShelter()
        {
            float hw = w / 2f - 0.5f, hd = MathF.Min(d / 2f, 1.2f), top = 2.35f;
            var wood = MossTimberArt();
            var wall = kit.Face("mon.k.shelter", 48, 32, c =>
            {
                c.Rect(0, 0, 48, 32, MossTimberLight);
                for (int x = 0; x < 48; x += 6) c.VLine(x, 0, 32, MossTimberDark);
                c.Rect(17, 6, 14, 10, BoardPaper);
                for (int y = 8; y < 15; y += 2) c.HLine(19, y, 10, PixelCanvas.Mix(BoardInk, BoardPaper, 0.4f));
            });
            Box(-hw, hw, -0.2f, top, -hd, -hd + 0.1f, wall, wood, wood, White, back: wood);
            foreach (float x in new[] { -hw, hw - 0.1f }) Box(x, x + 0.1f, -0.2f, top, -hd + 0.1f, hd * 0.35f, wood, wall, wood, White);
            foreach (float x in new[] { -hw, hw - 0.12f }) Box(x, x + 0.12f, -0.2f, top, hd - 0.12f, hd, wood, wood, wood, White);
            Box(-hw + 0.1f, hw - 0.1f, 0.4f, 0.48f, -hd + 0.1f, -hd + 0.55f, wood, wood, wood, White, bottom: true);
            // The roof leans to the back
            var straw = ThatchArt();
            float o = 0.3f, back = top + 0.05f, front = top + 0.5f;
            var n = Vector3.Normalize(new Vector3(0, 2 * hd + 2 * o, -(front - back)));
            Q(new(-hw - o, front, hd + o), new(hw + o, front, hd + o), new(hw + o, back, -hd - o), new(-hw - o, back, -hd - o), straw, White, n);
            Q(new(hw + o, front - 0.12f, hd + o), new(-hw - o, front - 0.12f, hd + o), new(-hw - o, back - 0.12f, -hd - o), new(hw + o, back - 0.12f, -hd - o), wood, PixelCanvas.Shadow(White, 0.35f), -n);
            Q(new(-hw - o, front - 0.12f, hd + o), new(hw + o, front - 0.12f, hd + o), new(hw + o, front, hd + o), new(-hw - o, front, hd + o), straw, White, Vector3.UnitZ);
            Q(new(hw + o, back - 0.12f, -hd - o), new(-hw - o, back - 0.12f, -hd - o), new(-hw - o, back, -hd - o), new(hw + o, back, -hd - o), straw, White, -Vector3.UnitZ);
            foreach (float x in new[] { -hw - o, hw + o })
            {
                var side = x < 0 ? -Vector3.UnitX : Vector3.UnitX;
                Vector3 fl = new(x, front - 0.12f, hd + o), fh = new(x, front, hd + o), bl = new(x, back - 0.12f, -hd - o), bh = new(x, back, -hd - o);
                if (x < 0) Q(bl, fl, fh, bh, straw, White, side); else Q(fl, bl, bh, fh, straw, White, side);
            }
            // The sign
            float sx = hw + 0.32f, sz = hd - 0.1f;
            Box(sx - 0.03f, sx + 0.03f, -0.2f, 2.3f, sz - 0.03f, sz + 0.03f, IronArt(), IronArt(), IronArt(), White);
            var disc = kit.Face("mon.k.stop", 16, 16, c =>
            {
                for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                c.Disc(7.5f, 7.5f, 7.5f, BusCream);
                c.Disc(7.5f, 7.5f, 6.2f, BusTeal);
                c.Rect(4, 5, 8, 5, BusCream);
                c.Rect(5, 6, 2, 2, BusTeal);
                c.Rect(8, 6, 3, 2, BusTeal);
                c.SetRaw(5, 10, BusCream); c.SetRaw(10, 10, BusCream);
            });
            Q(new(sx - 0.3f, 2.1f, sz + 0.05f), new(sx + 0.3f, 2.1f, sz + 0.05f), new(sx + 0.3f, 2.7f, sz + 0.05f), new(sx - 0.3f, 2.7f, sz + 0.05f), disc, White, Vector3.UnitZ);
            Q(new(sx + 0.3f, 2.1f, sz - 0.05f), new(sx - 0.3f, 2.1f, sz - 0.05f), new(sx - 0.3f, 2.7f, sz - 0.05f), new(sx + 0.3f, 2.7f, sz - 0.05f), disc, White, -Vector3.UnitZ);
        }

        /// <summary>A road tunnel's mouth: a front of old dressed stone set against the hill, a round-headed opening dark in it, a coping along its top.</summary>
        public void TunnelMouth()
        {
            float hw = w / 2f, hd = d / 2f, top = h;
            int tw = Tx(w), th = Tx(h), half = (int)(tw * 0.3f), spring = th - (int)(2.9f * T);
            var front = kit.Face($"mon.k.tunnel.{tw}.{th}", tw, th, c =>
            {
                for (int y = 0; y < th; y++)
                    for (int x = 0; x < tw; x++)
                    {
                        int row = y / 9, brick = (x + row % 2 * 8) / 16;
                        bool joint = y % 9 == 0 || (x + row % 2 * 8) % 16 == 0;
                        var tone = ((row * 7 + brick * 5) % 4) switch { 0 => OldStoneLight, 1 => PixelCanvas.Mix(OldStone, OldStoneDark, 0.3f), _ => OldStone };
                        c.SetRaw(x, y, joint ? OldStoneDark : tone);
                        // the opening: a half round over straight sides, a ring of voussoirs about it
                        float dx = x + 0.5f - tw / 2f, dy = y < spring ? spring - y : 0;
                        float r = y < spring ? MathF.Sqrt(dx * dx + dy * dy) : MathF.Abs(dx);
                        if (r < half) c.SetRaw(x, y, PixelCanvas.Mix(new Color(20, 20, 26, 255), new Color(46, 46, 54, 255), Math.Clamp((r / half - 0.75f) * 4f, 0f, 1f)));
                        else if (r < half + 8)
                        {
                            int wedge = y < spring ? (int)((MathF.Atan2(dx, dy) + 4) * 7f) : y / 9;
                            c.SetRaw(x, y, r > half + 7 ? OldStoneDark : wedge % 2 == 0 ? OldStoneLight : PixelCanvas.Mix(OldStoneLight, OldStone, 0.6f));
                        }
                        else if (y > th - 14 + (x * 5) % 5 && (x * 3 + y) % 4 != 0) c.SetRaw(x, y, StoneMoss);
                    }
            });
            var side = kit.Face("mon.k.tunnel.side", 16, 16, c => { c.Rect(0, 0, 16, 16, OldStone); c.HLine(0, 0, 16, OldStoneDark); c.HLine(0, 8, 16, OldStoneDark); });
            Box(-hw, hw, 0, top, -hd, hd, front, side, side, White, back: side);
            Box(-hw - 0.25f, hw + 0.25f, top, top + 0.35f, -hd - 0.1f, hd + 0.2f, side, side, side, PixelCanvas.Shadow(White, 0.08f), bottom: true);
        }

        /// <summary>The country bus, its length along the box's width: cream over teal, a row of windows lit after dark, its nose at the right.</summary>
        public void CountryBus()
        {
            float hw = w / 2f, hd = MathF.Min(d / 2f, 1.25f), floor = 0.42f, top = MathF.Min(MathF.Max(2.6f, h), 3.2f);
            int tw = Tx(2 * hw), th = Tx(top - floor);
            Art Side(bool door) => kit.Face($"mon.k.bus.{tw}.{(door ? 1 : 0)}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, BusCream);
                int belt = th * 11 / 20;
                c.Rect(0, belt, tw, th - belt, BusTeal);
                c.HLine(0, belt, tw, new Color(232, 190, 84, 255));
                c.HLine(0, th - 1, tw, PixelCanvas.Shadow(BusTeal, 0.4f));
                c.HLine(0, 0, tw, PixelCanvas.Light1(BusCream, 0.4f));
                int bays = Math.Max(3, tw / 18), bw = tw / bays;
                for (int i = 0; i < bays; i++)
                {
                    int x = i * bw + 2;
                    bool isDoor = door && i == bays - 1;
                    c.Rect(x, 5, bw - 4, (isDoor ? th - 3 : belt - 2) - 5, Iron);
                    c.Rect(x + 1, 6, bw - 6, (isDoor ? th - 4 : belt - 3) - 6, new Color(150, 186, 200, 255));
                    Pix.Lit(c, x + 1, 6, bw - 6, (isDoor ? th - 4 : belt - 3) - 6, ArtSheet.HomeLight);
                    if (isDoor) c.VLine(x + bw / 2 - 2, 6, th - 10, Iron);
                }
            });
            var nose = kit.Face("mon.k.bus.nose", 40, th, c =>
            {
                c.Rect(0, 0, 40, th, BusCream);
                int belt = th * 11 / 20;
                c.Rect(0, belt, 40, th - belt, BusTeal);
                c.HLine(0, belt, 40, new Color(232, 190, 84, 255));
                c.Rect(3, 6, 34, belt - 9, Iron);
                c.Rect(4, 7, 32, belt - 11, new Color(150, 186, 200, 255));
                Pix.Lit(c, 4, 7, 32, belt - 11, ArtSheet.HomeLight);
                c.Rect(12, 1, 16, 4, BoardInk);
                foreach (int x in new[] { 4, 31 })
                {
                    c.Rect(x, belt + 4, 5, 4, new Color(252, 238, 180, 255));
                    Pix.Lit(c, x, belt + 4, 5, 4, ArtSheet.PublicLight);
                }
                c.Rect(2, th - 4, 36, 3, new Color(196, 200, 204, 255));
            });
            var roof = kit.Face("mon.k.bus.roof", 32, 16, c => { c.Rect(0, 0, 32, 16, BusCream); for (int x = 0; x < 32; x += 8) c.VLine(x, 0, 16, PixelCanvas.Shadow(BusCream, 0.15f)); });
            var dark = kit.Face("mon.k.bus.under", 4, 4, c => c.Rect(0, 0, 4, 4, new Color(38, 38, 42, 255)));
            Box(-hw, hw, floor, top, -hd, hd, Side(true), nose, roof, White, back: Side(false));
            Box(-hw + 0.1f, hw - 0.1f, 0.2f, floor, -hd + 0.12f, hd - 0.12f, dark, dark, null, White);
            Box(-hw + 0.5f, hw - 0.5f, top, top + 0.12f, -hd + 0.25f, hd - 0.25f, roof, roof, roof, PixelCanvas.Shadow(White, 0.06f));
            foreach (float x in new[] { -hw + 1.2f, hw - 1.3f })
                foreach (float side in new[] { -1f, 1f }) Wheel(x, 0.42f, side * hd, side, dark);
        }

        /// <summary>A wheel of twelve flats standing on a side, its hub outward.</summary>
        private void Wheel(float x, float r, float z, float side, Art tyre)
        {
            var hub = kit.Face("mon.k.hub", 4, 4, c => c.Rect(0, 0, 4, 4, new Color(178, 182, 186, 255)));
            for (int i = 0; i < 12; i++)
            {
                float a0 = MathF.Tau * i / 12, a1 = MathF.Tau * (i + 1) / 12;
                Vector3 P(float a, float k, float zz) => new(x + MathF.Cos(a) * k, r + MathF.Sin(a) * k, zz);
                float outer = z + side * 0.05f, inner = z - side * 0.22f;
                var n = new Vector3(MathF.Cos((a0 + a1) / 2), MathF.Sin((a0 + a1) / 2), 0);
                if (side > 0) Q(P(a0, r, outer), P(a0, r, inner), P(a1, r, inner), P(a1, r, outer), tyre, White, n);
                else Q(P(a0, r, inner), P(a0, r, outer), P(a1, r, outer), P(a1, r, inner), tyre, White, n);
                foreach (var (k0, k1, art) in new[] { (r * 0.5f, r, tyre), (0f, r * 0.5f, hub) })
                {
                    if (side > 0) Q(P(a0, k0, outer), P(a0, k1, outer), P(a1, k1, outer), P(a1, k0, outer), art, White, Vector3.UnitZ);
                    else Q(P(a1, k0, outer), P(a1, k1, outer), P(a0, k1, outer), P(a0, k0, outer), art, White, -Vector3.UnitZ);
                }
            }
        }

        /// <summary>
        /// The apples of a round tree: some twenty on the lower two thirds of its crown and a few in the grass under it. The tree is
        /// the place's own (<c>trees</c>, <c>round</c>); the box's width is its crown's, 5.25 m at size one.
        /// </summary>
        public void Apples(int seed)
        {
            float s = w / 5.25f, cy = 5.05f * s, rx = 2.5f * s, ry = 1.85f * s;
            var red = kit.Face("mon.k.apple.r", 8, 8, c => { c.Rect(0, 0, 8, 8, new Color(206, 46, 40, 255)); c.Rect(1, 1, 3, 2, new Color(240, 122, 92, 255)); c.HLine(0, 7, 8, new Color(142, 26, 34, 255)); });
            var gold = kit.Face("mon.k.apple.g", 8, 8, c => { c.Rect(0, 0, 8, 8, new Color(226, 176, 62, 255)); c.Rect(1, 1, 3, 2, new Color(250, 224, 140, 255)); c.HLine(0, 7, 8, new Color(168, 118, 40, 255)); });
            uint n = (uint)(seed * 2654435761u + 77u);
            float Next() { n ^= n << 13; n ^= n >> 17; n ^= n << 5; return (n & 0xffff) / 65536f; }
            void Apple(float x, float y, float z, float r) =>
                Lathe(x, z, new[] { (r * 0.35f, y - r), (r, y - r * 0.2f), (r * 0.75f, y + r * 0.7f), (r * 0.1f, y + r * 0.8f) }, 5, Next() < 0.18f ? gold : red, White, Next() * 3f);
            for (int i = 0; i < 20; i++)
            {
                float a = MathF.Tau * (i / 20f) * 7 + Next() * 0.5f, up = -0.75f + 1.15f * Next(), k = MathF.Sqrt(1 - up * up);
                Apple(MathF.Cos(a) * rx * k, cy + up * ry, MathF.Sin(a) * rx * k, 0.13f + 0.03f * Next());
            }
            for (int i = 0; i < 4; i++)
            {
                float a = Next() * MathF.Tau, k = (0.35f + 0.5f * Next()) * rx;
                Apple(MathF.Cos(a) * k, 0.1f, MathF.Sin(a) * k, 0.12f);
            }
        }
    }

    /// <summary>Which of a kind's few looks a piece of Kitakami's wears, told by its name's last digit (one alone: the first).</summary>
    private static int LookOf(string name) => name.Length > 0 && char.IsDigit(name[^1]) ? (name[^1] - '0' + 2) % 3 : 0;
}
