using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The Crown Tundra's pieces (plan 33 · GL9; style guide, "Monuments", "The Crown Tundra"), our own: the wooden king of
/// Freezington's square, the four sealed temples, the great red tree over Ballimere Lake, the old graves, the shrine on the
/// peak, the way into the Max Lair, and a snowman.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly Color FrostStone = new(122, 130, 144, 255);
    private static readonly Color FrostStoneLight = new(160, 170, 184, 255);
    private static readonly Color FrostStoneDark = new(84, 90, 106, 255);
    private static readonly Color CapSnow = new(222, 230, 240, 255);
    private static readonly Color CapSnowShade = new(182, 196, 216, 255);
    private static readonly Color KingWood = new(146, 108, 74, 255);
    private static readonly Color KingWoodLight = new(182, 142, 100, 255);
    private static readonly Color KingWoodDark = new(98, 70, 50, 255);
    private static readonly Color LairGlow = new(236, 92, 150, 255);
    private static readonly Color DynaRed = new(196, 58, 44, 255);
    private static readonly Color DynaGold = new(236, 146, 62, 255);

    private sealed partial class Mason
    {
        /// <summary>A face of frost-grey stone in courses, sized to it, snow caught along its joints.</summary>
        private Art FrostFace(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.t.stone.{tw}.{th}", tw, th, c =>
            {
                for (int y = 0; y < th; y++)
                    for (int x = 0; x < tw; x++)
                    {
                        int row = y / 11, along = x + row % 2 * 11, brick = along / 22;
                        bool joint = y % 11 == 0 || along % 22 == 0;
                        var tone = ((row * 5 + brick * 3) % 5) switch { 0 => FrostStoneLight, 1 => PixelCanvas.Mix(FrostStone, FrostStoneDark, 0.35f), _ => FrostStone };
                        c.SetRaw(x, y, joint ? (y % 11 == 0 && (x * 7 + row * 5) % 9 < 4 ? CapSnowShade : FrostStoneDark) : tone);
                    }
                c.HLine(0, 0, tw, CapSnowShade);
            });
        }

        private Art SnowTop() => kit.Face("mon.t.snow", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, CapSnow);
            for (int i = 0; i < 9; i++) c.SetRaw(i * 5 % 16, i * 11 % 16, CapSnowShade);
        });

        /// <summary>A block of frost stone with snow lying on its top.</summary>
        private void FrostBlock(float x0, float x1, float y0, float y1, float z0, float z1, bool snow = true)
        {
            Box(x0, x1, y0, y1, z0, z1, FrostFace(x1 - x0, y1 - y0), FrostFace(z1 - z0, y1 - y0), snow ? SnowTop() : FrostFace(x1 - x0, z1 - z0), White, bottom: y0 > 0.2f);
        }

        /// <summary>
        /// The wooden king: a small round-shouldered figure carved from one trunk in a long robe, one hand held out open, a broad
        /// quiet face, and on its head the splintered stub of something broken off long ago, on two steps of frost stone.
        /// </summary>
        public void KingStatue()
        {
            float high = MathF.Max(2.4f, h), hw = MathF.Min(w, d) / 2f, s = (high - 0.62f) / 2.2f;
            FrostBlock(-hw, hw, -0.4f, 0.28f, -hw, hw);
            FrostBlock(-hw * 0.7f, hw * 0.7f, 0.28f, 0.62f, -hw * 0.7f, hw * 0.7f);
            var wood = kit.Face("mon.t.king.wood", 32, 32, c =>
            {
                c.Rect(0, 0, 32, 32, KingWood);
                for (int x = 0; x < 32; x += 4) { c.VLine(x, 0, 32, KingWoodDark); c.VLine(x + 1, 0, 32, KingWoodLight); }
                foreach (var (x, y) in new[] { (6, 9), (21, 20), (14, 27) }) { c.Disc(x, y, 1.6f, KingWoodDark); c.SetRaw(x, y, KingWoodLight); }
            });
            var hem = kit.Face("mon.t.king.hem", 32, 8, c => { c.Rect(0, 0, 32, 8, KingWoodDark); for (int x = 1; x < 32; x += 6) { c.Rect(x, 2, 3, 4, KingWoodLight); } });
            const float b = 0.62f;
            float Y(float v) => b + v * s;
            // the robe, its carved hem, the shoulders and the head
            Lathe(0, 0, new[] { (0.62f * s, Y(0)), (0.58f * s, Y(0.2f)) }, 10, hem, White);
            Lathe(0, 0, new[] { (0.58f * s, Y(0.2f)), (0.42f * s, Y(0.7f)), (0.4f * s, Y(1.02f)), (0.2f * s, Y(1.22f)) }, 10, wood, White);
            Lathe(0, 0, new[] { (0.18f * s, Y(1.18f)), (0.4f * s, Y(1.34f)), (0.44f * s, Y(1.56f)), (0.34f * s, Y(1.8f)), (0.1f * s, Y(1.92f)) }, 10, wood, White);
            var face = kit.Face("mon.t.king.face", 24, 16, c =>
            {
                for (int y = 0; y < 16; y++) for (int x = 0; x < 24; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                foreach (int x in new[] { 4, 15 }) { c.HLine(x, 6, 5, KingWoodDark); c.HLine(x + 1, 7, 3, KingWoodDark); }
                c.VLine(12, 7, 4, KingWoodDark);
                c.HLine(9, 13, 6, KingWoodDark);
            });
            Q(new(-0.28f * s, Y(1.36f), 0.45f * s), new(0.28f * s, Y(1.36f), 0.45f * s), new(0.28f * s, Y(1.72f), 0.45f * s), new(-0.28f * s, Y(1.72f), 0.45f * s), face, White, Vector3.UnitZ);
            // the stub: a splintered ring where the crown was
            for (int i = 0; i < 5; i++)
            {
                float a = MathF.Tau * i / 5f, x = MathF.Sin(a) * 0.16f * s, z = MathF.Cos(a) * 0.16f * s;
                Lathe(x, z, new[] { (0.06f * s, Y(1.82f)), (0.045f * s, Y(1.98f + 0.05f * (i * 3 % 4))), (0.005f, Y(2.08f + 0.06f * (i * 3 % 4))) }, 4, wood, PixelCanvas.Light1(White, 0f), a);
            }
            // one sleeve hanging, the other held out with an open hand
            Box(-0.56f * s, -0.36f * s, Y(0.5f), Y(1.12f), -0.1f * s, 0.1f * s, wood, wood, wood, White, bottom: true);
            Box(0.3f * s, 0.5f * s, Y(0.92f), Y(1.1f), -0.08f * s, 0.62f * s, wood, wood, wood, White, bottom: true);
            Box(0.28f * s, 0.52f * s, Y(0.98f), Y(1.04f), 0.62f * s, 0.8f * s, wood, wood, wood, PixelCanvas.Light1(White, 0f), bottom: true);
            // snow on the head, the shoulders and the hand
            Lathe(0, 0, new[] { (0.36f * s, Y(1.79f)), (0.24f * s, Y(1.9f)), (0.02f, Y(1.95f)) }, 10, SnowTop(), White);
        }

        /// <summary>
        /// A sealed temple: a square house of great frost-stone blocks on a step, narrower at the top, a slab for a roof with snow on
        /// it, a shut door of one stone in its front between two posts, and over the door the pattern of hollows that tells the
        /// four apart: rock's rust-brown, ice's pale blue, iron's grey, and for the fourth two colours split down the middle.
        /// </summary>
        public void TitanTemple(int which)
        {
            float hw = w / 2f, hd = d / 2f, high = MathF.Max(4.5f, h);
            Color[] marks = { new(176, 98, 62, 255), new(150, 214, 236, 255), new(206, 210, 218, 255), new(238, 206, 74, 255) };
            var mark = marks[which % 4];
            FrostBlock(-hw, hw, -0.8f, 0.3f, -hd, hd);
            float a = hw - 0.7f, b = hd - 0.7f, body = high * 0.74f;
            FrostBlock(-a, a, 0.3f, body, -b, b, snow: false);
            FrostBlock(-a - 0.4f, a + 0.4f, body, body + 0.55f, -b - 0.4f, b + 0.4f);
            FrostBlock(-a * 0.66f, a * 0.66f, body + 0.55f, high, -b * 0.66f, b * 0.66f);
            // the posts and the lintel before the door
            foreach (float x in new[] { -1.55f, 0.95f }) FrostBlock(x, x + 0.6f, 0.3f, 3.0f, b, b + 0.55f, snow: false);
            FrostBlock(-1.8f, 1.8f, 3.0f, 3.5f, b, b + 0.65f);
            var door = kit.Face("mon.t.temple.door", 60, 86, c =>
            {
                c.Rect(0, 0, 60, 86, FrostStoneDark);
                c.Rect(2, 2, 56, 84, PixelCanvas.Mix(FrostStone, FrostStoneDark, 0.45f));
                c.VLine(30, 2, 84, FrostStoneDark);
                for (int y = 14; y < 84; y += 16) c.HLine(2, y, 56, FrostStoneDark);
                for (int i = 0; i < 26; i++) c.SetRaw(4 + i * 17 % 52, 6 + i * 29 % 76, FrostStoneLight);
            });
            Q(new(-0.95f, 0.3f, b + 0.08f), new(0.95f, 0.3f, b + 0.08f), new(0.95f, 3.0f, b + 0.08f), new(-0.95f, 3.0f, b + 0.08f), door, White, Vector3.UnitZ);
            // the hollows, lit a little after dark
            var dots = kit.Face($"mon.t.temple.dots{which % 4}", 64, 40, c =>
            {
                for (int y = 0; y < 40; y++) for (int x = 0; x < 64; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                (int X, int Y)[] at = (which % 4) switch
                {
                    0 => new[] { (32, 8), (16, 20), (48, 20), (32, 20), (32, 32) },
                    1 => new[] { (12, 20), (24, 12), (24, 28), (40, 12), (40, 28), (52, 20) },
                    2 => new[] { (14, 10), (32, 10), (50, 10), (14, 30), (32, 30), (50, 30) },
                    _ => new[] { (12, 12), (22, 20), (12, 28), (52, 12), (42, 20), (52, 28) }
                };
                foreach (var (x, y) in at)
                {
                    var colour = which % 4 == 3 && x > 32 ? new Color(206, 62, 52, 255) : mark;
                    c.Disc(x, y, 4.6f, FrostStoneDark);
                    c.Disc(x, y, 3.2f, colour);
                    Pix.Lit(c, x - 2, y - 2, 4, 4, ArtSheet.HomeLight);
                }
            });
            float my = MathF.Min(body - 1.3f, 3.55f);
            Q(new(-1.0f, my, b + 0.68f), new(1.0f, my, b + 0.68f), new(1.0f, my + 1.25f, b + 0.68f), new(-1.0f, my + 1.25f, b + 0.68f), dots, White, Vector3.UnitZ);
            FrostBlock(-1.15f, 1.15f, my - 0.05f, my + 1.35f, b, b + 0.64f);
        }

        /// <summary>
        /// The great tree over Ballimere Lake: a pale twisted trunk with four roots like buttresses, five boughs, and on them a wide
        /// flat-topped crown of red leaves in heaped rounds, gold where the light catches them, round red fruit under its edge.
        /// </summary>
        public void GreatTree()
        {
            float high = MathF.Max(9f, h), r = MathF.Min(w, d) / 2f, trunk = MathF.Min(1.5f, r * 0.2f), fork = high * 0.46f;
            var bark = kit.Face("mon.t.dyna.bark", 48, 64, c =>
            {
                c.Rect(0, 0, 48, 64, new Color(150, 122, 104, 255));
                for (int y = 0; y < 64; y++)
                    for (int k = 0; k < 6; k++) { int x = (k * 8 + y / 4) % 48; c.SetRaw(x, y, new Color(104, 80, 70, 255)); c.SetRaw((x + 1) % 48, y, new Color(184, 156, 134, 255)); }
            });
            var leaves = kit.Face("mon.t.dyna.leaves", 48, 48, c =>
            {
                c.Rect(0, 0, 48, 48, DynaRed);
                for (int i = 0; i < 210; i++)
                {
                    int x = i * 19 % 48, y = (i * 31 + i / 7) % 48;
                    var tone = i % 5 == 0 ? DynaGold : i % 2 == 0 ? PixelCanvas.Light1(DynaRed, 0.18f) : PixelCanvas.Shadow(DynaRed, 0.3f);
                    c.Rect(x, y, Math.Min(2, 48 - x), 1, tone);
                }
            });
            var fruit = kit.Face("mon.t.dyna.fruit", 8, 8, c => { c.Rect(0, 0, 8, 8, new Color(226, 74, 96, 255)); c.Rect(1, 1, 3, 2, new Color(252, 190, 190, 255)); Pix.Lit(c, 2, 4, 4, 2, ArtSheet.HomeLight); });
            Lathe(0, 0, new[] { (trunk * 1.5f, -0.8f), (trunk * 1.15f, 0.6f), (trunk * 0.82f, fork * 0.5f), (trunk * 0.9f, fork), (trunk * 0.5f, fork + 1.4f) }, 9, bark, White, 0.2f);
            for (int i = 0; i < 4; i++)
            {
                float a = MathF.Tau * i / 4f + 0.5f;
                Limb(new(MathF.Sin(a) * trunk * 0.7f, 1.5f, MathF.Cos(a) * trunk * 0.7f), new(MathF.Sin(a) * trunk * 2.3f, -0.4f, MathF.Cos(a) * trunk * 2.3f), 0.42f, 0.2f, bark);
            }
            for (int i = 0; i < 5; i++)
            {
                float a = MathF.Tau * i / 5f + 0.2f, out1 = r * 0.62f;
                Limb(new(0, fork - 0.4f, 0), new(MathF.Sin(a) * out1, high * 0.7f, MathF.Cos(a) * out1), 0.5f, 0.22f, bark);
            }
            // the crown: a round over each bough, one in the middle, all flat-topped
            void Crown(float cx, float cz, float rad, float y, float tall, float turn) =>
                Lathe(cx, cz, new[] { (rad * 0.3f, y - tall * 0.34f), (rad * 0.86f, y - tall * 0.2f), (rad, y + tall * 0.1f), (rad * 0.8f, y + tall * 0.42f), (rad * 0.4f, y + tall * 0.6f), (0.02f, y + tall * 0.66f) }, 9, leaves, White, turn);
            for (int i = 0; i < 5; i++)
            {
                float a = MathF.Tau * i / 5f + 0.2f, k = r * 0.58f;
                Crown(MathF.Sin(a) * k, MathF.Cos(a) * k, r * (0.42f + 0.03f * (i % 3)), high * (0.74f + 0.02f * (i % 2)), high * 0.24f, i * 0.7f);
                float f = r * 0.78f, fa = a + 0.35f;
                float fy = high * 0.65f;
                Lathe(MathF.Sin(fa) * f, MathF.Cos(fa) * f, new[] { (0.06f, fy - 0.3f), (0.3f, fy), (0.24f, fy + 0.22f), (0.03f, fy + 0.34f) }, 6, fruit, White);
            }
            Crown(0, 0, r * 0.56f, high * 0.82f, high * 0.28f, 0.3f);
        }

        /// <summary>A four-sided limb from one point to another, thinner at its far end.</summary>
        private void Limb(Vector3 from, Vector3 to, float r0, float r1, Art art)
        {
            var along = Vector3.Normalize(to - from);
            var side = Vector3.Normalize(Vector3.Cross(along, MathF.Abs(along.Y) > 0.9f ? Vector3.UnitX : Vector3.UnitY));
            var up = Vector3.Normalize(Vector3.Cross(side, along));
            Vector3[] n = { up, side, -up, -side };
            for (int i = 0; i < 4; i++)
            {
                Vector3 e0 = n[i], e1 = n[(i + 1) % 4];
                Vector3 p0 = from + e0 * r0, p1 = from + e1 * r0, p2 = to + e1 * r1, p3 = to + e0 * r1;
                var normal = Vector3.Normalize(e0 + e1);
                if (Vector3.Dot(Vector3.Cross(p1 - p0, p3 - p0), normal) > 0) Q(p0, p1, p2, p3, art, White, normal);
                else Q(p1, p0, p3, p2, art, White, normal);
            }
        }

        /// <summary>An old grave: a leaning slab, a round-headed one or a small stone post by its name's last digit, worn lines on its face, snow on its head.</summary>
        public void Gravestone(int which)
        {
            float high = MathF.Min(MathF.Max(0.8f, h), 1.7f), hw = MathF.Min(0.45f, w / 2f);
            var slab = kit.Face($"mon.t.grave{which % 3}", 24, 40, c =>
            {
                c.Rect(0, 0, 24, 40, FrostStone);
                c.VLine(0, 0, 40, FrostStoneLight); c.VLine(23, 0, 40, FrostStoneDark);
                for (int y = 10; y < 26; y += 5) c.HLine(5, y, 14 - (y * 3 + which * 5) % 6, FrostStoneDark);
                for (int x = 0; x < 24; x++) for (int y = 34 + x * 5 % 4; y < 40; y++) c.SetRaw(x, y, PixelCanvas.Mix(Lichen, FrostStone, 0.4f));
            });
            Box(-hw - 0.12f, hw + 0.12f, -0.3f, 0.14f, -0.3f, 0.3f, FrostFace(2 * hw, 0.4f), FrostFace(0.6f, 0.4f), SnowTop(), White);
            if (which % 3 == 2)
            {
                Lathe(0, 0, new[] { (hw * 0.62f, 0.1f), (hw * 0.5f, high * 0.8f), (hw * 0.62f, high * 0.84f), (0.04f, high) }, 6, slab, White);
                return;
            }
            Box(-hw, hw, 0.1f, high * (which % 3 == 1 ? 0.76f : 0.94f), -0.1f, 0.1f, slab, slab, SnowTop(), White);
            if (which % 3 == 1) Box(-hw * 0.7f, hw * 0.7f, high * 0.76f, high * 0.94f, -0.1f, 0.1f, slab, slab, SnowTop(), White);
            Box(-hw * (which % 3 == 1 ? 0.7f : 1f) - 0.03f, hw * (which % 3 == 1 ? 0.7f : 1f) + 0.03f, high * 0.94f, high, -0.13f, 0.13f, SnowTop(), SnowTop(), SnowTop(), White);
        }

        /// <summary>
        /// The shrine on the peak: three broad steps, a ring of six columns of which two are broken off, a lintel over the two at the
        /// back, and between them an empty stone seat facing the way up, all under snow.
        /// </summary>
        public void PeakShrine()
        {
            float hw = w / 2f, hd = d / 2f, high = MathF.Max(5f, h);
            for (int i = 0; i < 3; i++) FrostBlock(-hw + i * 0.6f, hw - i * 0.6f, i == 0 ? -0.8f : i * 0.24f, (i + 1) * 0.24f, -hd + i * 0.6f, hd - i * 0.6f);
            const float f = 0.72f;
            float cx = hw - 2.1f, cz = hd - 2.1f;
            (float X, float Z, float Tall)[] at = { (-cx, -cz, 1f), (cx, -cz, 1f), (-cx, 0, 1f), (cx, 0, 0.42f), (-cx, cz, 0.3f), (cx, cz, 1f) };
            foreach (var (x, z, tall) in at)
            {
                float top = f + (high - f - 0.7f) * tall;
                FrostBlock(x - 0.55f, x + 0.55f, f, f + 0.3f, z - 0.55f, z + 0.55f);
                Lathe(x, z, new[] { (0.4f, f + 0.3f), (0.34f, top) }, 8, FrostFace(1.1f, 3f), White);
                if (tall > 0.9f) FrostBlock(x - 0.52f, x + 0.52f, top, top + 0.26f, z - 0.52f, z + 0.52f);
                else Lathe(x, z, new[] { (0.34f, top), (0.2f, top + 0.14f), (0.02f, top + 0.05f) }, 8, SnowTop(), White);
            }
            FrostBlock(-cx - 0.8f, cx + 0.8f, high - 0.44f, high, -cz - 0.5f, -cz + 0.5f);
            // the seat, and the pale leaf carved on its back
            FrostBlock(-0.9f, 0.9f, f, f + 0.55f, -cz - 0.2f, -cz + 1.0f);
            FrostBlock(-0.9f, 0.9f, f + 0.55f, f + 2.2f, -cz - 0.2f, -cz + 0.15f);
            var leaf = kit.Face("mon.t.shrine.leaf", 32, 32, c =>
            {
                for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                Color green = new(126, 196, 170, 255);
                for (int k = 0; k < 13; k++) { int half = (int)(MathF.Sin(MathF.PI * k / 12f) * 5.4f); c.HLine(16 - half, 4 + k * 2, 2 * half + 1, green); c.HLine(16 - half, 5 + k * 2, 2 * half + 1, green); }
                c.VLine(16, 4, 26, new Color(70, 130, 120, 255));
                Pix.Lit(c, 14, 10, 5, 12, ArtSheet.HomeLight);
            });
            Q(new(-0.5f, f + 0.85f, -cz + 0.17f), new(0.5f, f + 0.85f, -cz + 0.17f), new(0.5f, f + 1.85f, -cz + 0.17f), new(-0.5f, f + 1.85f, -cz + 0.17f), leaf, White, Vector3.UnitZ);
        }

        /// <summary>
        /// The Max Lair's front: a rough arch of dark rock set against the cliff, steel shutters shut across its mouth with a red eye
        /// of the glow behind them down their middle, a lamp either side and a board with its name over it.
        /// </summary>
        public void LairFront()
        {
            float hw = w / 2f, hd = d / 2f, high = MathF.Max(5f, h);
            int tw = Tx(w), th = Tx(high);
            var rock = kit.Face($"mon.t.lair.{tw}.{th}", tw, th, c =>
            {
                Color dark = new(74, 66, 82, 255), light = new(112, 102, 122, 255), deep = new(50, 44, 58, 255);
                c.Rect(0, 0, tw, th, dark);
                uint s = 9133;
                uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
                for (int i = 0; i < tw * th / 40; i++)
                {
                    int x = (int)(Next() % (uint)tw), y = (int)(Next() % (uint)th), run = 2 + (int)(Next() % 6);
                    c.HLine(x, y, Math.Min(run, tw - x), i % 3 == 0 ? light : deep);
                }
                // the mouth: shutters under a round head, a frame of steel about them, the glow between them
                int half = (int)(tw * 0.27f), spring = th - (int)(2.6f * T);
                for (int y = 0; y < th; y++)
                    for (int x = 0; x < tw; x++)
                    {
                        float dx = x + 0.5f - tw / 2f, dy = y < spring ? (spring - y) * 1.15f : 0;
                        float r = MathF.Sqrt(dx * dx + dy * dy);
                        if (r > half + 5) continue;
                        if (r > half) c.SetRaw(x, y, (x + y) % 12 < 2 ? new Color(216, 222, 228, 255) : new Color(150, 156, 168, 255));
                        else if (MathF.Abs(dx) < 3.5f) c.SetRaw(x, y, MathF.Abs(dx) < 1.5f ? new Color(255, 190, 214, 255) : LairGlow);
                        else c.SetRaw(x, y, y % 8 == 0 ? new Color(70, 74, 88, 255) : new Color(112, 118, 134, 255));
                    }
                Pix.Lit(c, tw / 2 - 2, spring - half / 2, 4, th - spring + half / 2 - 2, ArtSheet.PublicLight);
            });
            var side = kit.Face("mon.t.lair.side", 32, 32, c => { c.Rect(0, 0, 32, 32, new Color(74, 66, 82, 255)); for (int i = 0; i < 40; i++) c.HLine(i * 13 % 29, i * 7 % 32, 3, i % 3 == 0 ? new Color(112, 102, 122, 255) : new Color(50, 44, 58, 255)); });
            Box(-hw, hw, -0.6f, high * 0.86f, -hd, hd, rock, side, SnowTop(), White, back: side);
            Box(-hw * 0.7f, hw * 0.66f, high * 0.86f, high, -hd, hd * 0.6f, side, side, SnowTop(), White, back: side);
            var board = kit.Face("mon.t.lair.board", 72, 16, c =>
            {
                c.Rect(0, 0, 72, 16, new Color(52, 46, 62, 255));
                c.Rect(1, 1, 70, 14, new Color(240, 236, 240, 255));
                Pix.Text(c, 13, 5, "MAX LAIR", new Color(178, 40, 96, 255));
            });
            float by = high * 0.86f - 0.85f;
            Box(-1.35f, 1.35f, by, by + 0.62f, hd, hd + 0.1f, board, side, side, White, bottom: true);
            var lamp = kit.Face("mon.t.lair.lamp", 8, 8, c => { c.Rect(0, 0, 8, 8, LairGlow); Pix.Lit(c, 1, 1, 6, 6, ArtSheet.PublicLight); });
            foreach (float x in new[] { -hw * 0.78f, hw * 0.78f })
            {
                Box(x - 0.06f, x + 0.06f, -0.3f, 2.1f, hd + 0.35f, hd + 0.47f, IronArt(), IronArt(), IronArt(), White);
                Lathe(x, hd + 0.41f, new[] { (0.1f, 2.1f), (0.2f, 2.25f), (0.2f, 2.45f), (0.05f, 2.62f) }, 6, lamp, White);
            }
        }

        /// <summary>A snowman: two balls and a head, coal eyes, a carrot, a scarf of the colour its place gives it, twigs for arms.</summary>
        public void Snowman(int seed)
        {
            float s = MathF.Min(MathF.Max(1f, h), 1.9f) / 1.7f;
            void Ball(float y, float r) => Lathe(0, 0, new[] { (r * 0.6f, y - r * 0.8f), (r * 0.96f, y - r * 0.3f), (r, y + r * 0.1f), (r * 0.7f, y + r * 0.72f), (0.02f, y + r) }, 9, SnowTop(), White);
            Ball(0.42f * s, 0.5f * s);
            Ball(1.0f * s, 0.36f * s);
            Ball(1.46f * s, 0.25f * s);
            Color[] scarves = { new(196, 62, 62, 255), new(66, 110, 180, 255), new(226, 172, 60, 255) };
            var scarf = kit.Face($"mon.t.scarf{seed % 3}", 16, 4, c => { c.Rect(0, 0, 16, 4, scarves[seed % 3]); for (int x = 0; x < 16; x += 4) c.VLine(x, 0, 4, PixelCanvas.Light1(scarves[seed % 3], 0.4f)); });
            Lathe(0, 0, new[] { (0.27f * s, 1.2f * s), (0.29f * s, 1.3f * s) }, 9, scarf, White);
            Box(0.08f * s, 0.22f * s, 0.85f * s, 1.24f * s, 0.32f * s, 0.37f * s, scarf, scarf, scarf, White, bottom: true);
            var coal = kit.Face("mon.t.coal", 4, 4, c => c.Rect(0, 0, 4, 4, new Color(40, 38, 46, 255)));
            var carrot = kit.Face("mon.t.carrot", 4, 4, c => c.Rect(0, 0, 4, 4, new Color(236, 130, 48, 255)));
            foreach (float x in new[] { -0.09f, 0.09f }) Box((x - 0.025f) * s, (x + 0.025f) * s, 1.5f * s, 1.55f * s, 0.2f * s, 0.25f * s, coal, coal, coal, White);
            Limb(new(0, 1.45f * s, 0.2f * s), new(0, 1.43f * s, 0.46f * s), 0.045f * s, 0.01f * s, carrot);
            foreach (float x in new[] { -1f, 1f }) Limb(new(x * 0.3f * s, 1.05f * s, 0), new(x * 0.72f * s, 1.28f * s, 0.05f), 0.025f * s, 0.015f * s, MossTimberArt());
        }
    }

    /// <summary>Which of a kind's looks a piece of the tundra's wears: its name's last digit less one (none: the first).</summary>
    private static int DigitOf(string name) => name.Length > 0 && char.IsDigit(name[^1]) ? Math.Max(0, name[^1] - '1') : 0;
}
