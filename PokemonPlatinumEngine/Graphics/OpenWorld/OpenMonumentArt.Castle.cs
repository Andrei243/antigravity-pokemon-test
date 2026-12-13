using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The castle's monuments and its hamlet's (plan 46 · CP25, its second sitting; style guide, "Open world", "Monuments",
/// "The castle on the raven's crag"): a medieval castle of the Carpathians, our own (no real castle copied), in rubble
/// stone of the crag's own grey under roofs of the castle town's brown-red tiles, and the hamlet's well, cart, fences and
/// haystacks in timber. Every piece that stands on the crag's edge goes down a skirt of rubble into the rock under its
/// foot, so a wall on uneven ground never shows daylight under it.
/// </summary>
internal static partial class OpenMonumentArt
{
    // The castle's own colours (style guide, "The castle on the raven's crag")
    private static readonly Color Rubble0 = new(172, 164, 146, 255);
    private static readonly Color RubbleLight = new(206, 198, 178, 255);
    private static readonly Color RubbleShade = new(122, 114, 100, 255);
    private static readonly Color RubbleJoint = new(138, 130, 114, 255);
    private static readonly Color Damp = new(108, 116, 86, 255);
    private static readonly Color Tile = new(150, 66, 50, 255);
    private static readonly Color TileLight = new(184, 94, 66, 255);
    private static readonly Color TileDark = new(100, 42, 34, 255);
    private static readonly Color Timber = new(96, 66, 44, 255);
    private static readonly Color TimberLight = new(132, 96, 64, 255);
    private static readonly Color TimberDark = new(62, 42, 30, 255);
    private static readonly Color BannerRed = new(146, 30, 38, 255);
    private static readonly Color BannerDark = new(98, 20, 28, 255);
    private static readonly Color Raven = new(26, 22, 30, 255);
    private static readonly Color Gold = new(212, 168, 70, 255);
    private static readonly Color Hay = new(214, 182, 96, 255);
    private static readonly Color HayLight = new(238, 214, 138, 255);
    private static readonly Color HayDark = new(160, 128, 58, 255);
    private static readonly Color Window = new(40, 44, 58, 255);
    private static readonly Color WindowWarm = new(232, 196, 120, 255);

    /// <summary>How far a castle piece's rubble goes down under its foot.</summary>
    private const float SkirtDepth = 9f;

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- the castle's primitives

        /// <summary>A face's art: rubble courses, then whatever <paramref name="extra"/> paints over them (texel space, y down).</summary>
        private Art CastleFace(string key, float wM, float hM, Action<PixelCanvas, int, int>? extra = null, bool damp = true)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.c.{key}.{tw}x{th}", tw, th, c =>
            {
                PaintRubble(c, tw, th, Seed(key), damp);
                extra?.Invoke(c, tw, th);
            });
        }

        private static int Seed(string key)
        {
            // (a seed of the key's own letters: a string's hash changes from run to run)
            uint s = 2166136261u;
            foreach (char ch in key) { s ^= ch; s *= 16777619u; }
            return (int)(s & 0x7fffffff);
        }

        private static void PaintRubble(PixelCanvas c, int tw, int th, int seed, bool damp)
        {
            uint s = (uint)seed * 2654435761u + 977u;
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            c.Rect(0, 0, tw, th, RubbleJoint);
            int y = th;
            while (y > 0)
            {
                int course = 5 + (int)(Next() % 4);          // 0.3 to 0.5 m
                int top = Math.Max(0, y - course);
                int x = -(int)(Next() % 10);
                while (x < tw)
                {
                    int len = 7 + (int)(Next() % 13);         // 0.45 to 1.2 m
                    int bx = Math.Max(0, x), bw = Math.Min(tw, x + len - 1) - bx;
                    if (bw > 0)
                    {
                        int j = (int)(Next() % 21) - 10;
                        var tone = new Color((byte)Math.Clamp(Rubble0.R + j, 0, 255), (byte)Math.Clamp(Rubble0.G + j, 0, 255), (byte)Math.Clamp(Rubble0.B + j - 2, 0, 255), (byte)255);
                        // The foot of a wall darker and greener with damp
                        if (damp && y > th - 18) tone = PixelCanvas.Mix(tone, Damp, (y - (th - 18)) / 18f * 0.45f);
                        c.Rect(bx, top, bw, y - top - 1, tone);
                        c.HLine(bx, top, bw, PixelCanvas.Mix(tone, RubbleLight, 0.55f));
                        c.HLine(bx, y - 2, bw, PixelCanvas.Mix(tone, RubbleShade, 0.45f));
                        if (Next() % 5 == 0) c.Set(bx + (int)(Next() % (uint)Math.Max(1, bw)), top + 1 + (int)(Next() % (uint)Math.Max(1, y - top - 2)), PixelCanvas.Mix(tone, RubbleShade, 0.6f));
                    }
                    x += len;
                }
                y = top;
            }
        }

        /// <summary>An arrow slit, its splayed reveal lit on the left and dark on the right.</summary>
        private static void Slit(PixelCanvas c, int cx, int y0, int hpx)
        {
            c.Rect(cx - 2, y0 - 1, 5, hpx + 2, RubbleLight);
            c.Rect(cx - 1, y0, 3, hpx, RubbleShade);
            c.Rect(cx, y0 + 1, 1, hpx - 2, Raven);
            c.HLine(cx - 3, y0 + hpx + 1, 7, RubbleLight);
        }

        /// <summary>A pointed window lit after dark, its dressed surround and a mullion; <paramref name="yBottom"/> its sill.</summary>
        private static void PointedWindow(PixelCanvas c, int cx, int yBottom, int wpx, int hpx, bool pair = false)
        {
            int half = wpx / 2;
            // The surround
            for (int y = 0; y < hpx + 2; y++)
            {
                int hw = HalfAt(y, hpx + 2, half + 2);
                c.HLine(cx - hw, yBottom - y, hw * 2 + 1, RubbleLight);
            }
            // The glass
            for (int y = 0; y < hpx; y++)
            {
                int hw = HalfAt(y, hpx, half);
                for (int x = cx - hw; x <= cx + hw; x++)
                {
                    bool lead = (x - cx) % 3 == 0 && y % 4 == 0;
                    c.SetRaw(x, yBottom - 1 - y, new Color(lead ? Window.R : WindowWarm.R, lead ? Window.G : WindowWarm.G, lead ? Window.B : WindowWarm.B, ArtSheet.HomeLight));
                }
            }
            // By day the glass reads dark: the lit colour is the night's; a dark wash over the warm leaves its mark
            for (int y = 0; y < hpx; y++)
            {
                int hw = HalfAt(y, hpx, half);
                for (int x = cx - hw; x <= cx + hw; x++)
                {
                    var g = c.Get(x, yBottom - 1 - y);
                    c.SetRaw(x, yBottom - 1 - y, new Color((byte)(g.R * 0.32f + Window.R * 0.68f), (byte)(g.G * 0.32f + Window.G * 0.68f), (byte)(g.B * 0.32f + Window.B * 0.68f), g.A));
                }
            }
            if (pair || wpx >= 10) c.VLine(cx, yBottom - hpx + 2, hpx - 2, RubbleLight);
            c.HLine(cx - half - 3, yBottom, wpx + 7, RubbleLight);
            c.HLine(cx - half - 3, yBottom + 1, wpx + 7, RubbleShade);
        }

        /// <summary>The half width of a pointed arch's opening at a height <paramref name="y"/> of its <paramref name="h"/>.</summary>
        private static int HalfAt(int y, int h, int half)
        {
            int spring = h - half * 3 / 2;
            if (y < spring) return half;
            float t = (float)(y - spring) / Math.Max(1, h - spring);
            return Math.Max(0, (int)MathF.Round(half * MathF.Sqrt(Math.Max(0, 1 - t * t))));
        }

        /// <summary>A pointed door of planks with iron straps under dressed voussoirs; <paramref name="yBottom"/> the threshold.</summary>
        private static void PointedDoor(PixelCanvas c, int cx, int yBottom, int wpx, int hpx)
        {
            int half = wpx / 2;
            for (int y = 0; y < hpx + 3; y++)
            {
                int hw = HalfAt(y, hpx + 3, half + 3);
                c.HLine(cx - hw, yBottom - y, hw * 2 + 1, (y + hw) % 5 == 0 ? RubbleShade : RubbleLight);
            }
            for (int y = 0; y < hpx; y++)
            {
                int hw = HalfAt(y, hpx, half);
                for (int x = cx - hw; x <= cx + hw; x++)
                {
                    var col = (x - cx + 64) % 4 == 0 ? TimberDark : (x - cx + 64) % 4 == 1 ? TimberLight : Timber;
                    if (y == hpx / 4 || y == hpx * 3 / 5) col = new Color(52, 50, 54, 255);
                    c.SetRaw(x, yBottom - 1 - y, col);
                }
            }
            c.Set(cx + half - 3, yBottom - hpx * 2 / 5, Gold);
        }

        /// <summary>The raven's banner: red, a black raven on it, a gold border, its foot cut in a swallowtail.</summary>
        private Art BannerArt() => kit.Face("mon.c.banner", 24, 64, c =>
        {
            for (int y = 0; y < 64; y++)
                for (int x = 0; x < 24; x++)
                {
                    // the swallowtail
                    if (y > 52 && Math.Abs(x - 11.5f) < (y - 52) * 1.1f) continue;
                    var col = x < 2 || x > 21 || y < 2 ? Gold : (x + y) % 9 == 0 ? BannerDark : BannerRed;
                    c.SetRaw(x, y, col);
                }
            // The raven: a body, a wing raised, a head and its beak, our own
            c.FlatEllipse(12, 30, 5.5f, 4f, Raven);
            c.FlatTri(7, 28, 3, 16, 13, 26, Raven);
            c.FlatTri(13, 27, 19, 17, 17, 29, Raven);
            c.Disc(16.5f, 25f, 2.4f, Raven);
            c.FlatTri(18, 24, 22, 25.5f, 18, 26.5f, Raven);
            c.FlatTri(8, 32, 4, 38, 10, 34, Raven);
            c.SetRaw(17, 24, Gold);
            c.VLine(11, 34, 5, Raven); c.VLine(13, 34, 5, Raven);
        });

        private Art TileArt() => kit.Face("mon.c.tiles", 32, 32, c =>
        {
            // Rows of rounded tiles half a tile out of step, each lit on its left and dark at its foot
            for (int row = 0; row < 8; row++)
                for (int x = 0; x < 32; x++)
                {
                    int off = row % 2 == 0 ? 0 : 3;
                    int k = (x + off) % 6;
                    for (int y = row * 4; y < row * 4 + 4; y++)
                    {
                        var col = k == 0 ? TileDark : k == 1 ? TileLight : Tile;
                        if (y == row * 4 + 3) col = PixelCanvas.Mix(col, TileDark, 0.7f);
                        c.SetRaw(x, y, col);
                    }
                }
            c.SetRaw(5, 9, PixelCanvas.Mix(Tile, new Color(120, 110, 80, 255), 0.5f));
            c.SetRaw(22, 21, PixelCanvas.Mix(Tile, new Color(120, 110, 80, 255), 0.5f));
        });

        private Art CTimberArt() => kit.Face("mon.c.timber", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, Timber);
            c.VLine(0, 0, 16, TimberLight);
            c.VLine(5, 0, 16, TimberDark);
            c.VLine(11, 0, 16, TimberDark);
            c.HLine(0, 15, 16, TimberDark);
        });

        private Art CTopArt() => kit.Face("mon.c.top", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, PixelCanvas.Mix(Rubble0, RubbleLight, 0.25f));
            c.HLine(0, 7, 16, RubbleJoint);
            c.VLine(9, 0, 7, RubbleJoint);
            c.VLine(3, 8, 8, RubbleJoint);
            c.HLine(0, 15, 16, RubbleJoint);
        });

        /// <summary>A band of corbels under a parapet that stands out: stone brackets with the dark of the drop holes between.</summary>
        private Art CorbelArt(float wM) => kit.Face($"mon.c.corbels.{Tx(wM)}", Tx(wM), 12, c =>
        {
            int tw = Tx(wM);
            c.Rect(0, 0, tw, 12, Rubble0);
            c.HLine(0, 0, tw, RubbleLight);
            c.HLine(0, 3, tw, RubbleShade);
            for (int x = 0; x < tw; x += 8)
            {
                c.Rect(x + 4, 4, 4, 8, Raven);
                c.VLine(x, 4, 8, RubbleLight);
                c.VLine(x + 3, 4, 7, RubbleShade);
            }
        });

        /// <summary>A rubble box: each face's art sized to it, the top dressed stone.</summary>
        private void RubbleBox(float x0, float x1, float y0, float y1, float z0, float z1, string key, bool top = true)
        {
            Box(x0, x1, y0, y1, z0, z1, CastleFace(key + "f", x1 - x0, y1 - y0), CastleFace(key + "s", z1 - z0, y1 - y0), top ? CTopArt() : null, White);
        }

        /// <summary>A skirt of rubble from the foot down into the rock: four faces, no top.</summary>
        private void Skirt(float x0, float x1, float z0, float z1)
        {
            var f = CastleFace("skirtf", x1 - x0, SkirtDepth, damp: false);
            var s = CastleFace("skirts", z1 - z0, SkirtDepth, damp: false);
            Box(x0, x1, -SkirtDepth, 0.02f, z0, z1, f, s, null, PixelCanvas.Shadow(White, 0.08f));
        }

        /// <summary>Merlons along a line from (x0, z0) to (x1, z1) at height y: square teeth with the crenels between.</summary>
        private void Merlons(float x0, float z0, float x1, float z1, float y, float height = 0.9f, float thick = 0.45f, float width = 0.85f, float gap = 0.65f)
        {
            float len = MathF.Sqrt((x1 - x0) * (x1 - x0) + (z1 - z0) * (z1 - z0));
            int n = Math.Max(1, (int)MathF.Floor((len + gap) / (width + gap)));
            float step = n > 1 ? (len - width) / (n - 1) : 0;
            var dir = new Vector2((x1 - x0) / len, (z1 - z0) / len);
            var face = CastleFace("merlon", width, height, damp: false);
            var side = CastleFace("merlons", thick, height, damp: false);
            for (int i = 0; i < n; i++)
            {
                float t = n > 1 ? i * step + width / 2 : len / 2;
                float cx = x0 + dir.X * t, cz = z0 + dir.Y * t;
                // (axis-aligned: the castle's runs of merlons all go along x or z)
                bool alongX = MathF.Abs(dir.X) > MathF.Abs(dir.Y);
                float hx = alongX ? width / 2 : thick / 2, hz = alongX ? thick / 2 : width / 2;
                Box(cx - hx, cx + hx, y, y + height, cz - hz, cz + hz, alongX ? face : side, alongX ? side : face, CTopArt(), White);
            }
        }

        /// <summary>A hip roof of the castle's tiles from a rectangle at height y up by <paramref name="rise"/>, to a point if square.</summary>
        private void TiledHip(float x0, float x1, float z0, float z1, float y, float rise)
        {
            var roof = TileArt();
            float inset = MathF.Min(x1 - x0, z1 - z0) / 2f;
            float rx0 = x0 + inset, rx1 = x1 - inset, rz0 = z0 + inset, rz1 = z1 - inset;
            if (rx1 < rx0) rx0 = rx1 = (x0 + x1) / 2f;
            if (rz1 < rz0) rz0 = rz1 = (z0 + z1) / 2f;
            float yt = y + rise;
            Q(new(x0, y, z1), new(x1, y, z1), new(rx1, yt, rz1), new(rx0, yt, rz1), roof, White, Vector3.Normalize(new Vector3(0, inset, rise)));
            Q(new(x1, y, z0), new(x0, y, z0), new(rx0, yt, rz0), new(rx1, yt, rz0), roof, White, Vector3.Normalize(new Vector3(0, inset, -rise)));
            Q(new(x0, y, z0), new(x0, y, z1), new(rx0, yt, rz1), new(rx0, yt, rz0), roof, White, Vector3.Normalize(new Vector3(-rise, inset, 0)));
            Q(new(x1, y, z1), new(x1, y, z0), new(rx1, yt, rz0), new(rx1, yt, rz1), roof, White, Vector3.Normalize(new Vector3(rise, inset, 0)));
            // The eaves' underside, in shade
            Q(new(x0, y, z0), new(x1, y, z0), new(x1, y, z1), new(x0, y, z1), CTimberArt(), PixelCanvas.Shadow(White, 0.3f), -Vector3.UnitY);
        }

        /// <summary>A cone of the castle's tiles with a gilt ball on its point.</summary>
        private void TiledCone(float cx, float cz, float r, float y, float rise, int sides = 12)
        {
            Lathe(cx, cz, new[] { (r, y), (r * 0.55f, y + rise * 0.45f), (0.06f, y + rise) }, sides, TileArt(), White);
            Lathe(cx, cz, new[] { (0.02f, y + rise - 0.05f), (0.12f, y + rise + 0.08f), (0.02f, y + rise + 0.22f) }, 6, BronzeArt(), White);
            Disc(cx, cz, r, y, sides, CTimberArt(), PixelCanvas.Shadow(White, 0.3f));
        }

        /// <summary>A banner hung flat on a wall: <paramref name="n"/> the wall's outward normal (along x or z), the banner just off it.</summary>
        private void Banner(float cx, float cz, float yTop, float wM, float hM, Vector3 n)
        {
            var art = BannerArt();
            var off = n * 0.06f;
            var across = new Vector3(-n.Z, 0, n.X) * (wM / 2f);
            var at = new Vector3(cx, 0, cz) + off;
            Q(at - across + new Vector3(0, yTop - hM, 0), at + across + new Vector3(0, yTop - hM, 0), at + across + new Vector3(0, yTop, 0), at - across + new Vector3(0, yTop, 0), art, White, n);
            // Its pole across the top
            var pole = CTimberArt();
            Box(MathF.Min((at - across * 1.15f).X, (at + across * 1.15f).X) - 0.04f, MathF.Max((at - across * 1.15f).X, (at + across * 1.15f).X) + 0.04f, yTop - 0.05f, yTop + 0.05f,
                MathF.Min((at - across * 1.15f).Z, (at + across * 1.15f).Z) - 0.04f, MathF.Max((at - across * 1.15f).Z, (at + across * 1.15f).Z) + 0.04f, pole, pole, pole, White);
        }

        /// <summary>A flag on a pole standing from (x, y, z): both faces of the cloth, flying toward +x.</summary>
        private void Flag(float x, float y, float z, float pole = 3.2f)
        {
            var iron = IronArt();
            Box(x - 0.05f, x + 0.05f, y, y + pole, z - 0.05f, z + 0.05f, iron, iron, iron, White);
            var art = BannerArt();
            float top = y + pole - 0.1f, len = 2.0f, hgt = 1.15f;
            // A little ripple: the cloth in two panels at an angle
            var a = new Vector3(x + 0.05f, top - hgt, z);
            var b = new Vector3(x + len * 0.5f, top - hgt - 0.08f, z + 0.18f);
            var c = new Vector3(x + len, top - hgt - 0.12f, z - 0.05f);
            var up = new Vector3(0, hgt, 0);
            QPart(a, b, b + up, a + up, art, 0, 0.5f, 0, 0.82f, White, Vector3.UnitZ);
            QPart(b, c, c + up, b + up, art, 0.5f, 1f, 0, 0.82f, White, Vector3.UnitZ);
            QPart(b, a, a + up, b + up, art, 0.5f, 0, 0, 0.82f, PixelCanvas.Shadow(White, 0.15f), -Vector3.UnitZ);
            QPart(c, b, b + up, c + up, art, 1f, 0.5f, 0, 0.82f, PixelCanvas.Shadow(White, 0.15f), -Vector3.UnitZ);
        }

        /// <summary>A drum of rubble about (cx, cz) from y0 to y1, its flats' art chosen by their number.</summary>
        private void Drum(float cx, float cz, float r, float y0, float y1, int sides, Func<int, Art> art)
        {
            for (int i = 0; i < sides; i++)
            {
                float a0 = MathF.Tau * i / sides, a1 = MathF.Tau * (i + 1) / sides, am = (a0 + a1) / 2f;
                var n = new Vector3(MathF.Sin(am), 0, MathF.Cos(am));
                Vector3 P(float a, float y) => new(cx + MathF.Sin(a) * r, y, cz + MathF.Cos(a) * r);
                Q(P(a0, y0), P(a1, y0), P(a1, y1), P(a0, y1), art(i), White, n);
            }
        }

        /// <summary>Round merlons on a ring: teeth set round a parapet's top.</summary>
        private void RingMerlons(float cx, float cz, float r, float y, int count, float height = 0.8f)
        {
            float wth = MathF.Min(0.8f, MathF.Tau * r / count * 0.55f);
            var face = CastleFace("rmerlon", wth, height, damp: false);
            for (int i = 0; i < count; i++)
            {
                float a = MathF.Tau * (i + 0.5f) / count;
                var outv = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                var across = new Vector3(outv.Z, 0, -outv.X) * (wth / 2f);
                var o = new Vector3(cx, y, cz) + outv * r;
                var i0 = o - outv * 0.4f;
                var h = new Vector3(0, height, 0);
                Q(o + across, o - across, o - across + h, o + across + h, face, White, outv);
                Q(i0 - across, i0 + across, i0 + across + h, i0 - across + h, face, PixelCanvas.Shadow(White, 0.1f), -outv);
                Q(i0 + across, o + across, o + across + h, i0 + across + h, face, White, Vector3.Normalize(across));
                Q(o - across, i0 - across, i0 - across + h, o - across + h, face, White, -Vector3.Normalize(across));
                Q(o + across + h, o - across + h, i0 - across + h, i0 + across + h, CTopArt(), White, Vector3.UnitY);
            }
        }

        // ---------------------------------------------------------------- the castle

        /// <summary>The keep: a tall tower of rubble, its door on its front, slits and pointed windows, a machicolated parapet
        /// with battlements, a corbelled turret at each corner under a cone, a hip roof, the raven's banners and a flag.</summary>
        public void CastleKeep()
        {
            float hw = w / 2f, hd = d / 2f;
            float body = MathF.Max(12f, h - 5f);
            Skirt(-hw, hw, -hd, hd);
            var front = CastleFace("keepfront", w, body, (c, tw, th) =>
            {
                int cx = tw / 2;
                PointedDoor(c, cx, th - 1, 26, 44);
                Slit(c, cx, th - 76, 18);
                PointedWindow(c, cx, th - 112, 12, 26, pair: true);
                Slit(c, cx - 22, th - 150, 16); Slit(c, cx + 22, th - 150, 16);
                PointedWindow(c, cx, th - 176, 14, 30, pair: true);
                for (int x = 0; x < tw; x += 1) { c.SetRaw(x, th - 90, RubbleLight); c.SetRaw(x, th - 89, RubbleShade); }
            });
            var side = CastleFace("keepside", d, body, (c, tw, th) =>
            {
                foreach (int cx in new[] { tw / 4, tw * 3 / 4 })
                {
                    Slit(c, cx, th - 40, 18);
                    PointedWindow(c, cx, th - 120, 10, 22);
                    Slit(c, cx, th - 162, 16);
                }
                for (int x = 0; x < tw; x += 1) { c.SetRaw(x, th - 90, RubbleLight); c.SetRaw(x, th - 89, RubbleShade); }
            });
            var back = CastleFace("keepback", w, body, (c, tw, th) =>
            {
                Slit(c, tw / 2, th - 50, 18);
                PointedWindow(c, tw / 2, th - 130, 12, 26, pair: true);
                Slit(c, tw / 2, th - 176, 16);
                for (int x = 0; x < tw; x += 1) { c.SetRaw(x, th - 90, RubbleLight); c.SetRaw(x, th - 89, RubbleShade); }
            });
            Box(-hw, hw, 0, body, -hd, hd, front, side, null, White, back: back);
            // A plinth's batter at the foot, broken for the door in the middle of the front
            const float doorHalf = 1.05f;
            RubbleBox(-hw - 0.25f, -doorHalf, 0, 1.1f, -hd - 0.25f, hd + 0.25f, "keepplinthw");
            RubbleBox(doorHalf, hw + 0.25f, 0, 1.1f, -hd - 0.25f, hd + 0.25f, "keepplinthe");
            RubbleBox(-doorHalf, doorHalf, 0, 1.1f, -hd - 0.25f, -hd + 0.3f, "keepplinthb");
            // The machicolations: corbels, the parapet standing out over them, its battlements
            float o = 0.45f, py = body;
            float ox0 = -hw - o, ox1 = hw + o, oz0 = -hd - o, oz1 = hd + o;
            Box(ox0, ox1, py, py + 0.75f, oz0, oz1, CorbelArt(ox1 - ox0), CorbelArt(oz1 - oz0), null, White, bottom: false);
            Q(new(ox0, py, oz0), new(ox1, py, oz0), new(ox1, py, oz1), new(ox0, py, oz1), CTopArt(), PixelCanvas.Shadow(White, 0.35f), -Vector3.UnitY);
            RubbleBox(ox0, ox1, py + 0.75f, py + 1.3f, oz0, oz1, "keepparapet");
            Merlons(ox0 + 0.6f, oz1 - 0.22f, ox1 - 0.6f, oz1 - 0.22f, py + 1.3f);
            Merlons(ox0 + 0.6f, oz0 + 0.22f, ox1 - 0.6f, oz0 + 0.22f, py + 1.3f);
            Merlons(ox0 + 0.22f, oz0 + 0.6f, ox0 + 0.22f, oz1 - 0.6f, py + 1.3f);
            Merlons(ox1 - 0.22f, oz0 + 0.6f, ox1 - 0.22f, oz1 - 0.6f, py + 1.3f);
            // The hip roof inside the parapet
            float roofY = py + 1.1f;
            TiledHip(-hw + 0.1f, hw - 0.1f, -hd + 0.1f, hd - 0.1f, roofY, 6.2f);
            // The corner turrets on their corbels, each under a cone
            float tr = 0.95f;
            foreach (float sx in new[] { -1f, 1f })
                foreach (float sz in new[] { -1f, 1f })
                {
                    float tx = sx * (hw + o - 0.15f), tz = sz * (hd + o - 0.15f);
                    Lathe(tx, tz, new[] { (0.15f, py - 3.6f), (tr * 0.7f, py - 2.6f), (tr, py - 1.9f) }, 10, CastleFace("corbelcone", 0.7f, 1.7f, damp: false), White);
                    Drum(tx, tz, tr, py - 1.9f, py + 2.1f, 10, i => i % 5 == 2 ? CastleFace("turretslit", 0.6f, 4f, (c, tw, th) => Slit(c, tw / 2, th / 3, 14), false) : CastleFace("turret", 0.6f, 4f, damp: false));
                    TiledCone(tx, tz, tr + 0.18f, py + 2.1f, 3.6f, 10);
                }
            // The raven's banners down both sides, and the flag on the ridge
            Banner(-hw, 0, body - 1.6f, 1.3f, 3.6f, -Vector3.UnitX);
            Banner(hw, 0, body - 1.6f, 1.3f, 3.6f, Vector3.UnitX);
            float ridge = roofY + 6.2f;
            Flag(0, ridge - 0.3f, 0, 3.4f);
        }

        /// <summary>The hall and its chapel: rubble walls with buttresses between bays of pointed windows, a pointed door and a rose
        /// window in the front gable, a steep pitched roof of tiles with its ridge front to back, and a belfry on the ridge.</summary>
        public void CastleHall()
        {
            float hw = w / 2f, hd = d / 2f;
            const float wallH = 9f;
            float rise = MathF.Min(8.5f, hw * 1.3f);
            Skirt(-hw, hw, -hd, hd);
            int bays = Math.Max(2, (int)MathF.Round(d / 3.5f));
            var side = CastleFace($"hallside{bays}", d, wallH, (c, tw, th) =>
            {
                for (int b = 0; b < bays; b++)
                {
                    int cx = (int)((b + 0.5f) * tw / bays);
                    Slit(c, cx, th - 50, 14);
                    PointedWindow(c, cx, th - 68, 12, 58, pair: true);
                }
            });
            var front = CastleFace("hallfront", w, wallH, (c, tw, th) =>
            {
                int cx = tw / 2;
                PointedDoor(c, cx, th - 1, 32, 54);
                PointedWindow(c, cx - 34, th - 70, 12, 50, pair: true);
                PointedWindow(c, cx + 34, th - 70, 12, 50, pair: true);
                Slit(c, cx, th - 100, 18);
            });
            var back = CastleFace("hallback", w, wallH, (c, tw, th) =>
            {
                int cx = tw / 2;
                PointedWindow(c, cx, th - 50, 22, 76, pair: true);
            });
            Box(-hw, hw, 0, wallH, -hd, hd, front, side, null, White, back: back);
            // The gables, front and back: triangles of rubble, the front's with a rose window
            var gable = CastleFace("hallgable", w, rise, (c, tw, th) =>
            {
                int cx = tw / 2, cy = th * 3 / 5;
                c.Disc(cx, cy, 13, RubbleLight);
                c.Disc(cx, cy, 11, Window);
                for (int k = 0; k < 8; k++)
                {
                    float a = MathF.Tau * k / 8;
                    c.Line(cx, cy, cx + (int)(MathF.Cos(a) * 10), cy + (int)(MathF.Sin(a) * 10), RubbleLight);
                }
                Pix.Lit(c, cx - 11, cy - 11, 23, 23, ArtSheet.HomeLight);
                c.Disc(cx, cy, 2.5f, RubbleLight);
            }, damp: false);
            foreach (float z in new[] { hd, -hd })
            {
                float s = MathF.Sign(z);
                var a = new Vector3(-hw * s, wallH, z); var b = new Vector3(hw * s, wallH, z); var top = new Vector3(0, wallH + rise, z);
                Mesh.Tri(a, b, top, new(gable.X, gable.Y + gable.Height), new(gable.X + gable.Width, gable.Y + gable.Height), new(gable.X + gable.Width / 2f, gable.Y),
                    new Vector3(0, 0, s), new Vector3(0, 0, s), new Vector3(0, 0, s), White, White, White);
            }
            // The roof: two slopes from eaves standing out to the ridge, the tiles' art laid along them
            var roof = TileArt();
            float eave = hw + 0.5f, zf = hd + 0.45f, ridge = wallH + rise + 0.35f, ey = wallH - 0.3f;
            var nl = Vector3.Normalize(new Vector3(-rise, eave, 0));
            var nr = Vector3.Normalize(new Vector3(rise, eave, 0));
            Q(new(-eave, ey, -zf), new(-eave, ey, zf), new(0, ridge, zf), new(0, ridge, -zf), roof, White, nl);
            Q(new(eave, ey, zf), new(eave, ey, -zf), new(0, ridge, -zf), new(0, ridge, zf), roof, White, nr);
            // The verges' undersides at the gables
            Q(new(-eave, ey, zf), new(-eave, ey, -zf), new(0, ridge, -zf), new(0, ridge, zf), CTimberArt(), PixelCanvas.Shadow(White, 0.35f), -nl);
            Q(new(eave, ey, -zf), new(eave, ey, zf), new(0, ridge, zf), new(0, ridge, -zf), CTimberArt(), PixelCanvas.Shadow(White, 0.35f), -nr);
            // The buttresses between the bays, down both sides and at the corners of the front, each stepped at its top
            for (int b = 0; b <= bays; b++)
            {
                float z = -hd + b * d / bays;
                float z0 = Math.Clamp(z - 0.35f, -hd - 0.35f, hd - 0.35f), z1 = z0 + 0.7f;
                foreach (float sx in new[] { -1f, 1f })
                {
                    float x0 = sx < 0 ? -hw - 0.9f : hw, x1 = sx < 0 ? -hw : hw + 0.9f;
                    RubbleBox(x0, x1, -0.02f, 5.4f, z0, z1, "buttress");
                    float xs0 = sx < 0 ? -hw - 0.5f : hw, xs1 = sx < 0 ? -hw : hw + 0.5f;
                    RubbleBox(xs0, xs1, 5.4f, 8.2f, z0 + 0.05f, z1 - 0.05f, "buttress2");
                }
            }
            // The belfry on the ridge toward the back: an open timber lantern under a little spire
            float bz = -hd * 0.45f, by = ridge - 1.4f;
            var belfry = kit.Face("mon.c.belfry", 20, 28, c =>
            {
                c.Rect(0, 0, 20, 28, Timber);
                c.Rect(4, 6, 12, 16, Raven);
                c.Rect(9, 9, 2, 6, Gold);
                c.HLine(0, 0, 20, TimberLight);
                c.VLine(0, 0, 28, TimberLight);
                c.HLine(0, 27, 20, TimberDark);
            });
            Box(-0.7f, 0.7f, by, by + 3.0f, bz - 0.7f, bz + 0.7f, belfry, belfry, null, White);
            TiledHip(-0.95f, 0.95f, bz - 0.95f, bz + 0.95f, by + 3.0f, 3.4f);
            // The raven's banners either side of the door
            Banner(-hw * 0.62f, hd, 7.6f, 1.2f, 3.4f, Vector3.UnitZ);
            Banner(hw * 0.62f, hd, 7.6f, 1.2f, 3.4f, Vector3.UnitZ);
        }

        /// <summary>A stretch of curtain wall: rubble, arrow slits, a parapet and battlements along its front.</summary>
        public void CurtainWall()
        {
            float hw = w / 2f, hd = d / 2f;
            float top = MathF.Max(3.2f, h);
            float body = top - 0.9f;
            Skirt(-hw, hw, -hd, hd);
            int slits = Math.Max(1, (int)(w / 4.5f));
            var front = CastleFace($"wall{slits}", w, body, (c, tw, th) =>
            {
                for (int i = 0; i < slits; i++) Slit(c, (int)((i + 0.5f) * tw / slits), th - Tx(body - 0.6f), 16);
            });
            var inner = CastleFace("wallinner", w, body);
            var end = CastleFace("wallend", d, body);
            Box(-hw, hw, 0, body, -hd, hd, front, end, CTopArt(), White, back: inner);
            Merlons(-hw + 0.1f, hd - 0.22f, hw - 0.1f, hd - 0.22f, body);
        }

        /// <summary>The gatehouse: two square towers either side of a pointed arch, the portcullis up in it, battlements over
        /// the arch and a tiled hip on each tower, the raven's banner over the way in.</summary>
        public void Gatehouse()
        {
            float hw = w / 2f, hd = d / 2f;
            float pass = MathF.Min(3.6f, w * 0.42f) / 2f;
            float towerH = MathF.Max(8f, h - 3f), spring = 3.2f, crown = 4.6f, midTop = towerH - 1.6f;
            Skirt(-hw, hw, -hd, hd);
            foreach (float s in new[] { -1f, 1f })
            {
                float x0 = s < 0 ? -hw : pass, x1 = s < 0 ? -pass : hw;
                var face = CastleFace("gatetower", x1 - x0, towerH, (c, tw, th) =>
                {
                    Slit(c, tw / 2, th - 52, 18);
                    Slit(c, tw / 2, th - 110, 16);
                });
                var side = CastleFace("gatetowers", d, towerH, (c, tw, th) => Slit(c, tw / 2, th - 90, 16));
                Box(x0, x1, 0, towerH, -hd, hd, face, side, null, White);
                RubbleBox(x0 - 0.3f, x1 + 0.3f, towerH, towerH + 0.6f, -hd - 0.3f, hd + 0.3f, "gateparapet");
                Merlons(x0 - 0.1f, hd + 0.08f, x1 + 0.1f, hd + 0.08f, towerH + 0.6f, 0.85f, 0.4f, 0.7f, 0.5f);
                Merlons(x0 - 0.1f, -hd - 0.08f, x1 + 0.1f, -hd - 0.08f, towerH + 0.6f, 0.85f, 0.4f, 0.7f, 0.5f);
                TiledHip(x0 + 0.05f, x1 - 0.05f, -hd + 0.15f, hd - 0.15f, towerH + 0.5f, 3.2f);
            }
            // The block over the way, its front and back with the arch's point cut out under it, the soffit
            var arch = CastleFace("gatearch", 2 * pass, midTop - spring, (c, tw, th) =>
            {
                int archPx = Tx(crown - spring);
                for (int y = 0; y < archPx; y++)
                {
                    int half = (int)MathF.Round(tw / 2f * MathF.Sqrt(Math.Max(0, 1 - MathF.Pow((float)y / archPx, 2))));
                    for (int x = tw / 2 - half; x < tw / 2 + half; x++) c.SetRaw(x, th - 1 - y, new Color(0, 0, 0, 0));
                    if (half > 0) { c.SetRaw(tw / 2 - half - 1, th - 1 - y, RubbleLight); c.SetRaw(tw / 2 + half, th - 1 - y, RubbleLight); }
                }
                // The raven's shield over the arch
                int sx = tw / 2, sy = th - archPx - 22;
                for (int y = 0; y < 18; y++)
                {
                    int half = y < 10 ? 8 : (int)(8 * (1 - (y - 10) / 9f));
                    c.HLine(sx - half, sy + y, half * 2, y == 0 || Math.Abs(half) < 2 ? Gold : BannerRed);
                    c.SetRaw(sx - half, sy + y, Gold); c.SetRaw(sx + half - 1, sy + y, Gold);
                }
                c.FlatEllipse(sx, sy + 8, 3.5f, 2.6f, Raven);
                c.Disc(sx + 2.5f, sy + 5, 1.6f, Raven);
                c.FlatTri(sx - 3, sy + 7, sx - 6, sy + 2, sx, sy + 6, Raven);
            }, damp: false);
            Box(-pass, pass, spring, midTop, -hd, hd, arch, null, null, White);
            Box(-pass, pass, crown, crown + 0.01f, -hd, hd, null, null, CTimberArt(), PixelCanvas.Shadow(White, 0.4f), bottom: true);
            RubbleBox(-pass - 0.2f, pass + 0.2f, midTop, midTop + 0.5f, -hd - 0.15f, hd + 0.15f, "gatemid");
            Merlons(-pass, hd - 0.05f, pass, hd - 0.05f, midTop + 0.5f, 0.85f, 0.4f, 0.7f, 0.55f);
            Merlons(-pass, -hd + 0.05f, pass, -hd + 0.05f, midTop + 0.5f, 0.85f, 0.4f, 0.7f, 0.55f);
            // The passage's walls inside the towers, in shade
            var jamb = CastleFace("gatejamb", d, crown);
            Q(new(-pass, 0, hd), new(-pass, 0, -hd), new(-pass, crown, -hd), new(-pass, crown, hd), jamb, PixelCanvas.Shadow(White, 0.2f), Vector3.UnitX);
            Q(new(pass, 0, -hd), new(pass, 0, hd), new(pass, crown, hd), new(pass, crown, -hd), jamb, PixelCanvas.Shadow(White, 0.2f), -Vector3.UnitX);
            // The portcullis, raised: an iron grid with its teeth showing under the arch's crown
            var grid = kit.Face("mon.c.portcullis", 32, 16, c =>
            {
                for (int x = 1; x < 32; x += 5) { c.VLine(x, 0, 16, Iron); c.VLine(x + 1, 0, 14, Iron); c.SetRaw(x, 15, Iron); }
                for (int y = 2; y < 14; y += 5) { c.HLine(0, y, 32, Iron); c.HLine(0, y + 1, 32, PixelCanvas.Light1(Iron, 0.2f)); }
            });
            float gz = hd * 0.45f;
            Q(new(-pass, crown - 0.95f, gz), new(pass, crown - 0.95f, gz), new(pass, crown, gz), new(-pass, crown, gz), grid, White, Vector3.UnitZ);
            Q(new(pass, crown - 0.95f, gz), new(-pass, crown - 0.95f, gz), new(-pass, crown, gz), new(pass, crown, gz), grid, White, -Vector3.UnitZ);
        }

        /// <summary>A round tower of the walls: rubble with slits, a corbelled parapet with its merlons, a tall conical roof.</summary>
        public void CastleTower()
        {
            float r = MathF.Min(w, d) / 2f - 0.1f;
            float top = MathF.Max(6f, h);
            float body = top - 1.6f;
            const int sides = 12;
            float flat = MathF.Tau * r / sides;
            Drum(0, 0, r, -SkirtDepth, 0.02f, sides, _ => CastleFace("towerskirt", flat, SkirtDepth, damp: false));
            Drum(0, 0, r, 0, body, sides, i => i % 4 == 1
                ? CastleFace($"towerslit{(int)body}", flat, body, (c, tw, th) => { Slit(c, tw / 2, th - 50, 16); Slit(c, tw / 2, th - Tx(body - 1.5f), 14); })
                : CastleFace($"tower{(int)body}", flat, body));
            float ro = r + 0.3f;
            Lathe(0, 0, new[] { (r, body), (ro, body + 0.55f) }, sides, CastleFace("towercorbel", flat, 0.6f, damp: false), White);
            Drum(0, 0, ro, body + 0.55f, body + 1.0f, sides, _ => CastleFace("towerparapet", MathF.Tau * ro / sides, 0.45f, damp: false));
            RingMerlons(0, 0, ro, body + 1.0f, 10);
            TiledCone(0, 0, r + 0.05f, body + 0.7f, 2.2f * r + 1.6f, sides);
        }

        // ---------------------------------------------------------------- the hamlet

        /// <summary>The well: a round kerb of stone, the water dark in it, two posts and a windlass under a little shingled roof.</summary>
        public void Well()
        {
            float r = MathF.Min(MathF.Min(w, d) / 2f - 0.15f, 1.0f);
            const int sides = 12;
            Drum(0, 0, r, 0, 0.85f, sides, _ => CastleFace("wellkerb", MathF.Tau * r / sides, 0.85f, damp: false));
            Drum(0, 0, r - 0.22f, 0.85f, 0.25f, sides, _ => CastleFace("wellin", MathF.Tau * r / sides, 0.6f, damp: false));
            Lathe(0, 0, new[] { (r + 0.04f, 0.85f), (r - 0.24f, 0.88f) }, sides, CTopArt(), White);
            Disc(0, 0, r - 0.22f, 0.3f, sides, kit.Face("mon.c.wellwater", 16, 16, c => { c.Rect(0, 0, 16, 16, new Color(30, 44, 54, 255)); c.Disc(6, 6, 2, new Color(70, 96, 112, 255)); }), White);
            var wood = CTimberArt();
            foreach (float x in new[] { -r - 0.02f, r + 0.02f })
                Box(x - 0.08f, x + 0.08f, 0, 2.15f, -0.08f, 0.08f, wood, wood, wood, White);
            // The windlass and its rope down to a bucket
            Lathe(0, 0, new[] { (0.01f, 1.45f), (0.01f, 1.46f) }, 4, wood, White);
            Box(-r, r, 1.4f, 1.55f, -0.08f, 0.08f, wood, wood, wood, White);
            Box(-0.015f, 0.015f, 0.95f, 1.42f, -0.015f, 0.015f, IronArt(), IronArt(), IronArt(), White);
            Lathe(0.0f, 0.0f, new[] { (0.13f, 0.7f), (0.16f, 0.95f) }, 8, wood, White);
            // The roof: two slopes of shingles
            var roof = TileArt();
            float ry = 2.1f, rr = 0.7f, rw = r + 0.35f;
            // Two slopes from eaves at either side of the windlass up to a ridge over it, and their undersides in shade
            var top = ry + 0.75f;
            Q(new(-rw, ry, rr), new(rw, ry, rr), new(rw, top, 0), new(-rw, top, 0), roof, White, Vector3.Normalize(new Vector3(0, rr, 0.75f)));
            Q(new(rw, ry, -rr), new(-rw, ry, -rr), new(-rw, top, 0), new(rw, top, 0), roof, White, Vector3.Normalize(new Vector3(0, rr, -0.75f)));
            Q(new(rw, ry, rr), new(-rw, ry, rr), new(-rw, top, 0), new(rw, top, 0), wood, PixelCanvas.Shadow(White, 0.35f), Vector3.Normalize(new Vector3(0, -rr, -0.75f)));
            Q(new(-rw, ry, -rr), new(rw, ry, -rr), new(rw, top, 0), new(-rw, top, 0), wood, PixelCanvas.Shadow(White, 0.35f), Vector3.Normalize(new Vector3(0, -rr, 0.75f)));
        }

        /// <summary>A farm cart: a bed of planks on two spoked wheels, a load of hay, its shafts resting on the ground.</summary>
        public void Cart()
        {
            float hw = MathF.Min(w / 2f, 1.6f) - 0.2f, hd = MathF.Min(d / 2f, 0.9f) - 0.15f;
            var wood = CTimberArt();
            Box(-hw, hw, 0.62f, 0.78f, -hd, hd, wood, wood, wood, White, bottom: true);
            Box(-hw, hw, 0.78f, 1.1f, hd - 0.06f, hd, wood, wood, wood, White);
            Box(-hw, hw, 0.78f, 1.1f, -hd, -hd + 0.06f, wood, wood, wood, White);
            Box(-hw, -hw + 0.06f, 0.78f, 1.1f, -hd, hd, wood, wood, wood, White);
            // The hay heaped in the bed
            var hay = HayArt();
            Box(-hw + 0.08f, hw - 0.3f, 0.78f, 1.45f, -hd + 0.07f, hd - 0.07f, hay, hay, hay, White);
            Box(-hw + 0.3f, hw - 0.6f, 1.45f, 1.75f, -hd + 0.25f, hd - 0.25f, hay, hay, hay, White);
            // The wheels: spoked discs either side, and the axle
            var wheel = kit.Face("mon.c.wheel", 32, 32, c =>
            {
                for (int y = 0; y < 32; y++)
                    for (int x = 0; x < 32; x++)
                    {
                        float dx = x - 15.5f, dy = y - 15.5f, rr = MathF.Sqrt(dx * dx + dy * dy);
                        float a = MathF.Atan2(dy, dx);
                        bool rim = rr > 12.5f && rr < 15.6f, hub = rr < 3.5f;
                        bool spoke = rr < 13 && MathF.Abs(MathF.Sin(a * 4)) < 0.16f;
                        if (rim) c.SetRaw(x, y, rr > 14.6f ? Iron : Timber);
                        else if (hub) c.SetRaw(x, y, TimberDark);
                        else if (spoke) c.SetRaw(x, y, TimberLight);
                    }
            });
            float wr = 0.62f;
            foreach (float z in new[] { hd + 0.08f, -hd - 0.08f })
            {
                float s = MathF.Sign(z);
                var cpos = new Vector3(0.15f, wr, z);
                var tc = new Vector2(wheel.X + wheel.Width / 2f, wheel.Y + wheel.Height / 2f);
                const int n = 12;
                for (int i = 0; i < n; i++)
                {
                    float a0 = MathF.Tau * i / n, a1 = MathF.Tau * (i + 1) / n;
                    var p0 = cpos + new Vector3(MathF.Cos(a0) * wr, MathF.Sin(a0) * wr, 0);
                    var p1 = cpos + new Vector3(MathF.Cos(a1) * wr, MathF.Sin(a1) * wr, 0);
                    var t0 = tc + new Vector2(MathF.Cos(a0) * wheel.Width / 2f, -MathF.Sin(a0) * wheel.Height / 2f);
                    var t1 = tc + new Vector2(MathF.Cos(a1) * wheel.Width / 2f, -MathF.Sin(a1) * wheel.Height / 2f);
                    var nn = new Vector3(0, 0, s);
                    if (s > 0) Mesh.Tri(cpos, p0, p1, tc, t0, t1, nn, nn, nn, White, White, White);
                    else Mesh.Tri(cpos, p1, p0, tc, t1, t0, nn, nn, nn, White, White, White);
                    // and the other face of the wheel, for whoever sees it from the cart's side
                    if (s > 0) Mesh.Tri(cpos, p1, p0, tc, t1, t0, -nn, -nn, -nn, White, White, White);
                    else Mesh.Tri(cpos, p0, p1, tc, t0, t1, -nn, -nn, -nn, White, White, White);
                }
            }
            Box(0.1f, 0.2f, wr - 0.05f, wr + 0.05f, -hd - 0.1f, hd + 0.1f, wood, wood, wood, White);
            // The shafts, forward and down to the ground
            foreach (float z in new[] { hd - 0.15f, -hd + 0.15f })
            {
                var a = new Vector3(hw, 0.7f, z); var b = new Vector3(hw + 1.6f, 0.05f, z);
                var up = new Vector3(0, 0.09f, 0); var side = new Vector3(0, 0, 0.05f);
                Q(a + side, b + side, b + side + up, a + side + up, wood, White, Vector3.UnitZ);
                Q(b - side, a - side, a - side + up, b - side + up, wood, White, -Vector3.UnitZ);
                Q(a + up + side, b + up + side, b + up - side, a + up - side, wood, White, Vector3.Normalize(new Vector3(0.65f, 1.6f, 0)));
            }
        }

        private Art HayArt() => kit.Face("mon.c.hay", 32, 32, c =>
        {
            c.Rect(0, 0, 32, 32, Hay);
            uint s = 4711u;
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            for (int i = 0; i < 140; i++)
            {
                int x = (int)(Next() % 31), y = (int)(Next() % 31), len = 2 + (int)(Next() % 4);
                c.Line(x, y, x + len, y + (int)(Next() % 3) - 1, i % 3 == 0 ? HayDark : HayLight);
            }
        });

        /// <summary>A run of post-and-rail fence along the box's width: posts every two metres or so, two rails.</summary>
        public void Fence()
        {
            float hw = w / 2f;
            var wood = CTimberArt();
            int posts = Math.Max(2, (int)MathF.Round(w / 2f) + 1);
            for (int i = 0; i < posts; i++)
            {
                float x = -hw + 0.07f + i * (w - 0.14f) / (posts - 1);
                Box(x - 0.07f, x + 0.07f, -0.2f, 1.15f, -0.07f, 0.07f, wood, wood, wood, White);
            }
            foreach (float y in new[] { 0.45f, 0.9f })
                Box(-hw, hw, y, y + 0.1f, -0.03f, 0.03f, wood, wood, wood, White, bottom: true);
        }

        /// <summary>A haystack round its pole: a rounded cone of hay, the pole's end standing out of its top.</summary>
        public void Haystack()
        {
            float r = MathF.Min(w, d) / 2f - 0.1f;
            float top = MathF.Max(2.2f, MathF.Min(h, r * 2.4f));
            Lathe(0, 0, new[] { (r * 0.92f, -0.1f), (r, top * 0.25f), (r * 0.88f, top * 0.55f), (r * 0.5f, top * 0.85f), (0.12f, top) }, 12, HayArt(), White);
            var wood = CTimberArt();
            Box(-0.05f, 0.05f, top - 0.1f, top + 0.6f, -0.05f, 0.05f, wood, wood, wood, White);
        }
    }
}
