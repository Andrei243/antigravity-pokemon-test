using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The room itself, stood in (style guide, "Rooms in the round"): its floor of boards or tiles, its walls with a dado
/// that stands proud of the plaster, a skirting, a rail and a crown moulded, a ceiling carried by beams, and lamps. And
/// every surface the rooms' furniture wears (wood, lacquer, glaze, cloth). GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>The height of a stood-in room's walls, in metres (<see cref="RoomInTheRound.WallHeight"/>).</summary>
    private const float WallTop = RoomInTheRound.WallHeight / 32f;

    /// <summary>Whether a room's shell is built here: every one but a Gym's hall, a tower's and a cave's, which have looks of their own.</summary>
    internal static bool HasShell(Map map) => map.Interior is InteriorStyle.House or InteriorStyle.PokemonCenter or InteriorStyle.Lab or InteriorStyle.PokeMart && !StoreArt.IsStore(map.Hall) && !PalaceArt.IsPalace(map.Hall);

    /// <summary>Lays the floor, tile by tile where <paramref name="floor"/> says there is one, a hair over the baked one.</summary>
    internal static void BuildRoomFloor(KitBuilder kit, Map map, Func<int, int, bool> floor, Func<int, int, bool> mat)
    {
        var mason = new Mason(kit, 1, 1, 1);
        mason.RoomFloor(LookOfRoom(map), map, floor, mat);
        kit.Flat.Append(mason.Mesh, Matrix4x4.Identity);
    }

    /// <summary>The walls round the floor from (<paramref name="left"/>, <paramref name="back"/>), each side wall to its own end, the ceiling and the lamps; in tiles.</summary>
    internal static void BuildRoomShell(KitBuilder kit, Map map, float left, float right, float back, float front, float westEnd, float eastEnd)
    {
        if (IsKeepRoof(map)) { BuildKeepRoof(kit, left, right, back, front); return; }
        var k = LookOfRoom(map);
        void Wall(float length, float turn, Vector3 at)
        {
            var m = new Mason(kit, length, 1, WallTop);
            m.RoomWall(k, map.Interior);
            kit.Flat.Append(m.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateRotationY(turn) * Matrix4x4.CreateTranslation(at));
        }
        Wall(right - left, 0f, new((left + right) / 2f, 0, back));
        Wall(westEnd - back, MathF.PI / 2, new(left, 0, (back + westEnd) / 2f));
        Wall(eastEnd - back, -MathF.PI / 2, new(right, 0, (back + eastEnd) / 2f));
        var over = new Mason(kit, right - left, front - back, WallTop);
        over.RoomCeiling(k, map.Interior);
        kit.Flat.Append(over.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateTranslation((left + right) / 2f, 0, (back + front) / 2f));
    }

    private sealed partial class Mason
    {
        /// <summary>Texels of its own a room's art has to a metre.</summary>
        private const int Fine = 128;

        public void RoomFloor(RoomLook k, Map map, Func<int, int, bool> floor, Func<int, int, bool> mat)
        {
            const int patch = 4;
            var art = FloorArt(k, map.Interior);
            var doormat = MatArt(k, map.Interior == InteriorStyle.PokemonCenter);
            for (int y = 0; y < map.Height; y++)
                for (int x = 0; x < map.Width; x++)
                {
                    if (mat(x, y))
                        Q(new(x + 0.03f, 0.011f, y + 0.97f), new(x + 0.97f, 0.011f, y + 0.97f), new(x + 0.97f, 0.011f, y + 0.08f), new(x + 0.03f, 0.011f, y + 0.08f), doormat, White, Vector3.UnitY);
                    if (!floor(x, y) && !mat(x, y)) continue;
                    float u = (float)(x % patch) / patch, v = (float)(y % patch) / patch;
                    QPart(new(x, 0.005f, y + 1), new(x + 1, 0.005f, y + 1), new(x + 1, 0.005f, y), new(x, 0.005f, y), art, u, u + 1f / patch, v, v + 1f / patch, White, Vector3.UnitY);
                }
        }

        /// <summary>A length of wall facing +z, its foot along the x axis: plaster or paper, then what stands proud of it.</summary>
        public void RoomWall(RoomLook k, InteriorStyle style, int along = 0)
        {
            if (k.Key == "keep") { KeepWall(); return; }
            const float patch = 4f, dado = 1.02f;
            var art = WallArt(k, style);
            for (float x = -w / 2f; x < w / 2f - 0.01f; x += patch)
            {
                float run = MathF.Min(patch, w / 2f - x);
                QPart(new(x, 0, 0), new(x + run, 0, 0), new(x + run, WallTop, 0), new(x, WallTop, 0), art, (along & 3) / patch, (along & 3) / patch + run / patch, 0f, 1f, White, new Vector3(0, 0.1f, 1));
            }
            bool wood = style == InteriorStyle.House;
            Art trim = wood ? Grain(k.Key == "carpathia" ? k.Wood : k.WoodDark) : Enamel(Hue(250, 249, 246)), body = wood && k.Key == "galar" ? Grain(k.WoodDark) : wood ? trim : Enamel(PixelCanvas.Mix(k.Accent, White, 0.35f));
            float hw = w / 2f;
            // Skirting, rail and crown, each two mouldings
            Pillow(-hw, hw, 0, 0.14f, 0, 0.035f, 0.01f, trim, White);
            Pillow(-hw, hw, 0.13f, 0.17f, 0, 0.022f, 0.01f, trim, White);
            Pillow(-hw, hw, dado, dado + 0.055f, 0, 0.05f, 0.016f, trim, White);
            Pillow(-hw, hw, dado - 0.035f, dado + 0.005f, 0, 0.028f, 0.01f, trim, White);
            Pillow(-hw, hw, WallTop - 0.1f, WallTop, 0, 0.13f, 0.03f, trim, White);
            Pillow(-hw, hw, WallTop - 0.17f, WallTop - 0.09f, 0, 0.07f, 0.02f, trim, White);
            // A dado of panels, but where the region tiles or paints it
            if (wood && k.Key != "galar") return;
            int panels = Math.Max(1, (int)MathF.Round(w / 0.8f));
            float pw = w / panels;
            for (int i = 0; i < panels; i++)
            {
                float x0 = -hw + i * pw + 0.07f, x1 = -hw + (i + 1) * pw - 0.07f;
                Pillow(x0, x1, 0.25f, 0.92f, 0, 0.03f, 0.012f, body, White);
                Pillow(x0 + 0.075f, x1 - 0.075f, 0.325f, 0.845f, 0.016f, 0.042f, 0.012f, body, Hue(244, 244, 244));
            }
        }

        public void RoomCeiling(RoomLook k, InteriorStyle style)
        {
            if (k.Key == "keep") { KeepCeiling(); return; }
            float hw = w / 2f, hd = d / 2f;
            var plaster = PlasterArt(style == InteriorStyle.House ? Hue(240, 230, 212) : Hue(246, 246, 248));
            for (float x = -hw; x < hw - 0.01f; x += 4f)
                for (float z = -hd; z < hd - 0.01f; z += 4f)
                {
                    float rx = MathF.Min(4f, hw - x), rz = MathF.Min(4f, hd - z);
                    QPart(new(x, WallTop, z), new(x + rx, WallTop, z), new(x + rx, WallTop, z + rz), new(x, WallTop, z + rz), plaster, 0, rx / 4f, 0, rz / 4f, White, new Vector3(0f, 0.6f, 0.8f));
                }
            if (style == InteriorStyle.House)
            {
                // Joists across a pair of great beams
                var beam = Grain(k.WoodDark);
                int n = Math.Max(2, (int)(w / 1.3f));
                for (int i = 0; i <= n; i++) { float x = -hw + 0.1f + i * (w - 0.2f) / n; Pillow(x - 0.06f, x + 0.06f, WallTop - 0.13f, WallTop, -hd, hd, 0.012f, beam, White); }
                foreach (float z in new[] { -hd * 0.33f, hd * 0.33f }) Pillow(-hw, hw, WallTop - 0.34f, WallTop - 0.1f, z - 0.11f, z + 0.11f, 0.02f, beam, White);
            }
            int across = Math.Max(1, (int)((w + 3f) / 7f)), along = Math.Max(1, (int)((d + 2f) / 6f));
            for (int i = 0; i < across; i++)
                for (int j = 0; j < along; j++)
                {
                    float x = -hw + w * (2 * i + 1) / (2 * across), z = -hd + d * (2 * j + 1) / (2 * along);
                    if (style == InteriorStyle.House)
                    {
                        Bar(new Vector3[] { new(x, WallTop - 0.1f, z), new(x, WallTop - 0.62f, z) }, 0.008f, IronArt());
                        Round(x, z, new[] { (0.31f, WallTop - 0.9f), (0.315f, WallTop - 0.88f), (0.24f, WallTop - 0.76f), (0.07f, WallTop - 0.64f), (0.03f, WallTop - 0.6f), (0f, WallTop - 0.59f) }, 24, k.Key == "galar" ? Enamel(k.Metal) : Glazed(k.Fabric), White, 6);
                        Glow(x, WallTop - 0.86f, z, 0.1f);
                    }
                    else
                    {
                        // A round panel of light
                        Round(x, z, new[] { (0.5f, WallTop - 0.07f), (0.52f, WallTop - 0.05f), (0.52f, WallTop) }, 28, Enamel(k.Metal), White, 7);
                        for (int s = 0; s < 28; s++)
                        {
                            float a0 = MathF.Tau * s / 28, a1 = MathF.Tau * (s + 1) / 28; var g = GlowArt(); var uv = new Vector2(g.X + g.Width / 2f, g.Y + g.Height / 2f);
                            Mesh.Tri(new(x, WallTop - 0.072f, z), new(x + MathF.Sin(a1) * 0.5f, WallTop - 0.07f, z + MathF.Cos(a1) * 0.5f), new(x + MathF.Sin(a0) * 0.5f, WallTop - 0.07f, z + MathF.Cos(a0) * 0.5f), uv, uv, uv, Vector3.UnitY, Vector3.UnitY, Vector3.UnitY, White, White, White);
                        }
                    }
                }
        }

        private void Glow(float x, float y, float z, float r)
        {
            var rings = new (float, float)[7];
            for (int i = 0; i < 7; i++) { float a = -MathF.PI / 2 + MathF.PI * i / 6f; rings[i] = (MathF.Max(0f, MathF.Cos(a) * r), y + MathF.Sin(a) * r); }
            Round(x, z, rings, 14, GlowArt(), White, 4);
        }

        // ---------------------------------------------------------------- surfaces

        private static string Hex(Color c) => $"{c.R:x2}{c.G:x2}{c.B:x2}";

        /// <summary>Soft noise from nought to one: cells of <paramref name="cell"/> texels, repeating after <paramref name="wide"/> by <paramref name="high"/> of them.</summary>
        private static float Haze(float x, float y, float cell, int wide, int high, uint seed)
        {
            float fx = x / cell, fy = y / cell; int ix = (int)MathF.Floor(fx), iy = (int)MathF.Floor(fy);
            float tx = fx - ix, ty = fy - iy; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
            float N(int a, int b) => (Core.SplitMix.Mix(seed, (uint)(((a % wide) + wide) % wide), (uint)(((b % high) + high) % high)) & 0xFFFF) / 65535f;
            return (N(ix, iy) * (1 - tx) + N(ix + 1, iy) * tx) * (1 - ty) + (N(ix, iy + 1) * (1 - tx) + N(ix + 1, iy + 1) * tx) * ty;
        }

        private static float Dice(int a, int b, uint seed) => (Core.SplitMix.Mix(seed, (uint)a, (uint)b) & 0xFFFF) / 65535f;

        private static Color Tint(Color c, float f) => f <= 1f ? new((byte)(c.R * f), (byte)(c.G * f), (byte)(c.B * f), c.A) : PixelCanvas.Mix(c, Hue(255, 250, 238), Math.Clamp(f - 1f, 0f, 1f));

        // What the rooms' surfaces are painted with, kept from room to room: a room's door opens on them ready
        private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, PixelCanvas> painted = new();
        private const int MostPainted = 260;

        private Art Lay(string key, int width, int height, Func<int, int, Color> at)
        {
            if (!painted.TryGetValue(key, out var canvas))
            {
                var fresh = new PixelCanvas(width, height);
                System.Threading.Tasks.Parallel.For(0, height, y => { for (int x = 0; x < width; x++) fresh.SetRaw(x, y, at(x, y)); });
                if (painted.Count >= MostPainted) painted.Clear();
                painted[key] = canvas = fresh;
            }
            return kit.Sheet.LayFine("room." + key, canvas);
        }

        private Art Plain() => Lay("plain", 16, 16, (_, _) => White);

        /// <summary>The colour of wood at a point: long grain with a few rings opened by a slow wave, darker pores.</summary>
        private static Color WoodAt(Color wood, float x, float y, uint seed)
        {
            float wave = Haze(x, y * 3f, 96, 64, 64, seed) * 16f, ring = MathF.Sin((y + wave) * 0.42f) * 0.5f + 0.5f, fine = Haze(x * 0.12f, y, 2.2f, 512, 512, seed + 1), pore = Haze(x * 0.05f, y, 1.3f, 512, 512, seed + 2);
            float f = 0.93f + 0.1f * ring - 0.1f * (fine - 0.5f) - (pore > 0.8f ? 0.12f * (pore - 0.8f) * 5f : 0f) + 0.1f * (Haze(x, y, 60, 64, 64, seed + 3) - 0.5f);
            return Tint(wood, f);
        }

        private Art Grain(Color wood) => Lay("grain." + Hex(wood), 256, 48, (x, y) => WoodAt(wood, x, y, 71));

        /// <summary>A table's top: four boards side by side, a hair of shadow between them.</summary>
        private Art TopGrain(Color wood) => Lay("top." + Hex(wood), 256, 192, (x, y) =>
        {
            int board = y / 48, in_ = y % 48;
            var c = Tint(WoodAt(wood, x + board * 97, y, 80u + (uint)board), 0.97f + 0.07f * Dice(board, 3, 5));
            return in_ < 2 ? Tint(c, 0.72f) : in_ == 2 ? Tint(c, 1.08f) : c;
        });

        /// <summary>Paint, enamel or steel: one colour with the faintest cloud in it.</summary>
        private Art Enamel(Color colour) => Lay("lacquer." + Hex(colour), 64, 64, (x, y) => Tint(colour, 0.985f + 0.03f * Haze(x, y, 16, 4, 4, 9)));

        /// <summary>A glaze: deeper toward its foot, its lip pale where the colour ran thin.</summary>
        private Art Glazed(Color colour) => Lay("glaze." + Hex(colour), 64, 96, (x, y) =>
        {
            float t = y / 95f;
            return Tint(colour, (t < 0.08f ? 1.28f - t * 2.4f : 1.07f - 0.24f * t) + 0.05f * (Haze(x, y, 11, 6, 9, 17) - 0.5f));
        });

        private Art Slab(Color colour) => Lay("slab." + Hex(colour), 256, 128, (x, y) =>
        {
            float vein = MathF.Abs(MathF.Sin(x * 0.024f + Haze(x, y, 40, 8, 8, 21) * 5f + y * 0.018f));
            return Tint(colour, 0.99f + 0.04f * (Haze(x, y, 6, 64, 64, 22) - 0.5f) - 0.1f * MathF.Max(0f, 0.09f - vein) / 0.09f);
        });

        /// <summary>Woven cloth: threads over and under.</summary>
        private Art Weave(Color colour) => Lay("weave." + Hex(colour), 128, 128, (x, y) =>
        {
            bool over = ((x / 2) + (y / 2)) % 2 == 0;
            return Tint(colour, (over ? 1.03f : 0.93f) + 0.07f * (Haze(x, y, 18, 7, 7, 31) - 0.5f));
        });

        private Art PipingArt(RoomLook k) => Enamel(k.FabricPale);
        private Art GreenArt() => Lay("green", 16, 16, (_, _) => Hue(84, 132, 62));

        /// <summary>A region's own small pattern, for a cushion, a bench's pad or a runner: glazed stars, a tartan, cross-stitch.</summary>
        private static Color PatternAt(RoomLook k, float x, float y)
        {
            // x and y in cells, the pattern repeating at every one
            float fx = x - MathF.Floor(x), fy = y - MathF.Floor(y), px = fx * 2 - 1, py = fy * 2 - 1;
            switch (k.Key)
            {
                case "galar":
                {
                    var b = k.AccentDeep;
                    float a = MathF.Abs(fx - 0.5f), c = MathF.Abs(fy - 0.5f);
                    if (a < 0.17f) b = PixelCanvas.Mix(b, k.Fabric, 0.62f);
                    if (c < 0.17f) b = PixelCanvas.Mix(b, k.Fabric, 0.62f);
                    if (MathF.Abs(a - 0.33f) < 0.02f || MathF.Abs(c - 0.33f) < 0.02f) b = PixelCanvas.Mix(b, Hue(232, 200, 110), 0.7f);
                    return b;
                }
                case "carpathia":
                {
                    // Stitches on a grid of sixteen: a diamond with hooks
                    int i = (int)(fx * 16), j = (int)(fy * 16); int di = Math.Abs(2 * i - 15), dj = Math.Abs(2 * j - 15), s = di + dj;
                    bool on = s is >= 12 and <= 15 || s <= 5 || (di >= 11 && dj >= 11 && s <= 26) || (di <= 1 && dj > 13);
                    float sx = fx * 16 - i - 0.5f, sy = fy * 16 - j - 0.5f;
                    bool cross = MathF.Abs(MathF.Abs(sx) - MathF.Abs(sy)) < 0.24f;
                    return on ? cross ? k.Fabric : PixelCanvas.Mix(k.Fabric, k.FabricPale, 0.25f) : k.FabricPale;
                }
                case "paldea":
                {
                    float r = MathF.Sqrt(px * px + py * py), a = MathF.Atan2(py, px), star = 0.5f + 0.26f * MathF.Cos(a * 8f) * 0.5f;
                    if (r < 0.17f) return Hue(240, 184, 70);
                    if (r < star) return k.Accent;
                    if (r < star + 0.09f) return Hue(248, 242, 226);
                    float corner = 1.42f - MathF.Abs(px) * 0.71f - MathF.Abs(py) * 0.71f;
                    return corner < 0.3f ? Hue(224, 140, 66) : Hue(248, 242, 226);
                }
                default:
                {
                    float stripe = MathF.Abs(fy - 0.5f);
                    return stripe < 0.12f ? Hue(250, 250, 252) : k.Fabric;
                }
            }
        }

        private Art Folk(RoomLook k) => Lay("folk." + k.Key, 128, 128, (x, y) =>
        {
            var c = PatternAt(k, x / 64f, y / 64f);
            return Tint(c, (((x / 2) + (y / 2)) % 2 == 0 ? 1.01f : 0.95f));
        });

        private Art Runner(RoomLook k) => Lay("runner." + k.Key, 512, 96, (x, y) => RunnerAt(k, x, y));
        private Art RunnerEnd(RoomLook k) => Lay("runnerend." + k.Key, 96, 52, (x, y) => y > 40 ? x % 6 < 3 ? k.FabricPale : new Color((byte)0, (byte)0, (byte)0, (byte)0) : RunnerAt(k, y + 8, x));

        private static Color RunnerAt(RoomLook k, int x, int y)
        {
            int e = Math.Min(y, 95 - y);
            var c = e < 6 ? k.FabricPale : e < 9 ? k.Fabric : e < 13 ? k.FabricPale : PatternAt(k, x / 70f, (y - 13) / 70f);
            return Tint(c, ((x / 2) + (y / 2)) % 2 == 0 ? 1.01f : 0.95f);
        }

        private Art CurtainCloth(RoomLook k) => Lay("curtain." + k.Key, 128, 256, (x, y) =>
        {
            var ground = k.Key switch { "galar" => k.Fabric, "carpathia" => Hue(248, 244, 232), "paldea" => Hue(246, 222, 170), _ => k.FabricPale };
            var c = y > 205 && y < 238 ? PatternAt(k, x / 32f, (y - 206) / 32f) : y is > 198 and < 203 or > 241 and < 246 ? k.Fabric : ground;
            return Tint(c, ((x / 2) + (y / 2)) % 2 == 0 ? 1.01f : 0.96f);
        });

        private Art QuiltArt(RoomLook k) => Lay("quilt." + k.Key, 256, 256, (x, y) =>
        {
            int i = x / 64, j = y / 64; float fx = x % 64 / 64f, fy = y % 64 / 64f, seam = MathF.Min(MathF.Min(fx, 1 - fx), MathF.Min(fy, 1 - fy));
            var c = (i + j) % 2 == 0 ? PatternAt(k, fx, fy) : (i * 3 + j) % 4 < 2 ? k.Accent : k.FabricPale;
            return Tint(c, 0.8f + 0.24f * MathF.Min(1f, seam * 9f));
        });

        private Art RugArt(RoomLook k, int wide, int deep, bool center)
        {
            int px = Math.Min(wide * 96, 960) / 4 * 4, py = Math.Min(deep * 96, 960) / 4 * 4;
            return Lay($"rug.{k.Key}.{center}.{wide}x{deep}", px, py, (x, y) =>
            {
                int e = Math.Min(Math.Min(x, px - 1 - x), Math.Min(y, py - 1 - y));
                Color c;
                if (center)
                {
                    float rx = x - px / 2f, ry = y - py / 2f, r = MathF.Sqrt(rx * rx + ry * ry), big = MathF.Min(px, py) * 0.33f;
                    c = e < 8 ? k.AccentDeep : e < 20 ? k.FabricPale : k.Fabric;
                    if (r < big + 6) c = k.FabricPale;
                    if (r < big) c = MathF.Abs(ry) < big * 0.1f || r < big * 0.3f && r > big * 0.2f ? Hue(72, 56, 68) : r <= big * 0.2f ? White : ry < 0 ? Hue(214, 60, 68) : Hue(250, 248, 248);
                }
                else
                {
                    var ground = k.Key switch { "galar" => k.Fabric, "carpathia" => Hue(120, 34, 40), "paldea" => Hue(186, 84, 58), _ => k.Accent };
                    c = e < 6 ? k.AccentDeep : e < 12 ? k.FabricPale : e < 44 ? PatternAt(k, (e == Math.Min(y, py - 1 - y) ? x : y) / 32f, (e - 12) / 32f) : e < 50 ? k.FabricPale : ground;
                    if (e >= 50)
                    {
                        // A field of small medallions round a great one
                        float rx = MathF.Abs(x - px / 2f) / (px / 2f - 50), ry = MathF.Abs(y - py / 2f) / (py / 2f - 50), q = rx + ry;
                        if (q < 0.62f) c = q > 0.56f ? k.FabricPale : q > 0.48f ? k.AccentDeep : PatternAt(k, (x - px / 2f) / 48f + 0.5f, (y - py / 2f) / 48f + 0.5f);
                        else if (((x / 24) + (y / 24)) % 2 == 0 && MathF.Abs(x % 24 - 11.5f) + MathF.Abs(y % 24 - 11.5f) < 5f) c = k.FabricPale;
                    }
                }
                return Tint(c, (y / 2 % 2 == 0 ? 1.0f : 0.92f) + 0.06f * (Haze(x, y, 9, 128, 128, 41) - 0.5f));
            });
        }

        private Art FringeArt(RoomLook k) => Lay("fringe." + k.Key, 256, 16, (x, _) => x % 8 < 4 ? Tint(k.FabricPale, x % 4 == 0 ? 0.86f : 1f) : new Color((byte)0, (byte)0, (byte)0, (byte)0));

        private Art MatArt(RoomLook k, bool center) => Lay($"mat.{k.Key}.{center}", 128, 120, (x, y) =>
        {
            int e = Math.Min(Math.Min(x, 127 - x), Math.Min(y, 119 - y));
            float rx = x - 63.5f, ry = y - 59.5f, r = MathF.Sqrt(rx * rx + ry * ry);
            var c = e < 5 ? Tint(k.AccentDeep, 0.8f) : e < 10 ? k.FabricPale : k.Accent;
            if (center) { if (r < 41) c = r > 37 ? Hue(60, 46, 58) : MathF.Abs(ry) < 4 || r is < 13 and > 9 ? Hue(60, 46, 58) : r <= 9 ? White : ry < 0 ? Hue(222, 66, 72) : Hue(248, 246, 246); }
            else if (e >= 16) c = PatternAt(k, (x - 16) / 48f, (y - 12) / 48f);
            return Tint(c, 0.9f + 0.14f * Dice(x / 2, y, 51));
        });

        private Art FloorArt(RoomLook k, InteriorStyle style) => k.Key == "keep" ? KeepFlags() : Lay($"floor.{k.Key}.{style}", 4 * Fine, 4 * Fine, (x, y) =>
        {
            const int side = 4 * Fine;
            if (style is InteriorStyle.House or InteriorStyle.PokeMart)
            {
                // Boards a seventh of a metre wide, each its own, their ends staggered
                var wood = k.Key switch { "galar" => Hue(142, 94, 60), "carpathia" => Hue(208, 166, 116), _ => Hue(190, 132, 82) };
                const int board = 32; int row = y / board, in_ = y % board, off = (int)(Dice(row, 1, 61) * 256), at = (x + off) % side, one = at / 256, along = at % 256;
                var c = Tint(WoodAt(wood, x + row * 131 + one * 57, in_ + row * 40, 62u + (uint)(row * 2 + one)), 0.92f + 0.16f * Dice(row, one, 63));
                if (in_ < 2 || along < 2) return Tint(c, 0.62f);
                if (in_ == 2 || along == 2) return Tint(c, 1.07f);
                return along is > 7 and < 11 && (in_ is > 6 and < 10 || in_ is > 22 and < 26) ? Tint(c, 0.7f) : c;
            }
            // Polished tiles half a metre square, a cloud in each, set close
            const int tile = 64; int tx = x / tile, ty = y / tile, ix = x % tile, iy = y % tile;
            var pale = style == InteriorStyle.PokemonCenter ? Hue(248, 240, 234) : Hue(236, 240, 246); var other = style == InteriorStyle.PokemonCenter ? Hue(242, 218, 212) : Hue(220, 228, 240);
            var t = Tint((tx + ty) % 2 == 0 ? pale : other, 0.975f + 0.03f * Dice(tx, ty, 65) + 0.05f * (Haze(x, y, 21, side / 21, side / 21, 66) - 0.5f));
            int edge = Math.Min(Math.Min(ix, tile - 1 - ix), Math.Min(iy, tile - 1 - iy));
            return edge < 1 ? Tint(t, 0.8f) : edge == 1 ? Tint(t, 1.03f) : t;
        });

        /// <summary>Four metres of a wall from its crown to its foot: the plaster, the paper and what the region lays on its dado.</summary>
        private Art WallArt(RoomLook k, InteriorStyle style)
        {
            if (k.Key == "keep") return KeepStone();
            const int wide = 4 * 96; int high = (int)(WallTop * 96) / 4 * 4;
            return Lay($"wall.{k.Key}.{style}", wide, high, (x, y) =>
            {
                float up = (high - y) / 96f, cloud = 0.05f * (Haze(x, y, 24, 16, 32, 71) - 0.5f) + 0.02f * (Haze(x, y, 3, 128, 128, 72) - 0.5f);
                if (style != InteriorStyle.House)
                {
                    var wall = style == InteriorStyle.PokemonCenter ? Hue(252, 238, 232) : style == InteriorStyle.Lab ? Hue(236, 240, 246) : k.Key == "galar" ? Hue(226, 224, 206) : Hue(248, 234, 208);
                    return Tint(up < 1.02f ? PixelCanvas.Mix(k.Accent, White, 0.35f) : wall, 1f + cloud);
                }
                switch (k.Key)
                {
                    case "paldea":
                        if (up < 1.02f)
                        {
                            // Glazed tiles a sixth of a metre square
                            const int t = 24; int ix = x % t, iy = y % t; bool joint = ix == 0 || iy == 0;
                            var c = PatternAt(k, x / (float)t, y / (float)t);
                            return joint ? Hue(206, 198, 180) : Tint(c, 0.98f + (ix == 1 || iy == 1 ? 0.12f : 0f) + 0.05f * Dice(x / t, y / t, 73));
                        }
                        return Tint(Hue(248, 232, 200), 1f + cloud * 1.8f);
                    case "galar":
                    {
                        // Paper: stripes a hand wide, a sprig in every other
                        if (up < 1.02f) return Tint(k.WoodDark, 0.9f);
                        int band = x / 32; var paper = band % 2 == 0 ? Hue(150, 176, 146) : Hue(164, 188, 158);
                        float sx = x % 64 - 16, sy = (y + (x / 64 % 2) * 40) % 80 - 40, r = MathF.Sqrt(sx * sx + sy * sy), a = MathF.Atan2(sy, sx);
                        if (r < 5.5f + 2.2f * MathF.Cos(a * 5)) return Tint(r < 2.2f ? Hue(236, 204, 120) : Hue(232, 196, 186), 1f + cloud);
                        if (sy is > 5 and < 19 && MathF.Abs(sx - MathF.Sin(sy * 0.3f) * 2f) < 1.1f || (sy is > 8 and < 14) && MathF.Abs(sx) < 5.5f - MathF.Abs(sy - 11) * 1.7f) return Tint(Hue(92, 128, 96), 1f + cloud);
                        return Tint(x % 32 == 0 ? Tint(paper, 0.93f) : paper, 1f + cloud);
                    }
                    default:
                        // Whitewash over a blue foot, a band of cross-stitch under the ceiling
                        if (up < 1.02f) return Tint(k.Accent, 0.98f + cloud * 2f);
                        if (up is > 3.0f and < 3.34f) return PatternAt(k, x / 32f, (up - 3.0f) * 96f / 32f);
                        if (up is > 2.95f and < 2.975f or > 3.365f and < 3.39f) return k.Fabric;
                        return Tint(Hue(248, 244, 234), 1f + cloud * 1.8f);
                }
            });
        }

        private Art PlasterArt(Color colour) => Lay("plaster." + Hex(colour), 256, 256, (x, y) => Tint(colour, 0.97f + 0.06f * (Haze(x, y, 32, 8, 8, 81) - 0.5f) + 0.02f * (Haze(x, y, 4, 64, 64, 82) - 0.5f)));

        private Art GlowArt() => Lay("glow", 16, 16, (_, _) => new Color((byte)255, (byte)240, (byte)200, ArtSheet.PublicLight));

        /// <summary>The sky beyond a window: paler to the horizon, a few clouds, hills; dark after dark as every home's glass is.</summary>
        private Art SkyArt() => Lay("sky", 128, 128, (x, y) =>
        {
            float t = y / 127f, cloud = Haze(x, y * 2.2f, 26, 5, 11, 91) * 0.7f + Haze(x, y * 2.2f, 11, 12, 26, 92) * 0.3f, hill = 104 - 9 * MathF.Sin(x * 0.045f + 0.6f) - 4 * MathF.Sin(x * 0.11f);
            var c = PixelCanvas.Mix(Hue(116, 178, 236), Hue(214, 236, 250), t * 1.1f);
            c = PixelCanvas.Mix(c, Hue(252, 253, 255), Smooth(0.52f, 0.76f, cloud) * 0.9f);
            if (y > hill) c = PixelCanvas.Mix(Hue(142, 184, 140), Hue(104, 154, 100), Math.Clamp((y - hill) / 24f, 0, 1));
            return new Color(c.R, c.G, c.B, ArtSheet.HomeLight);
        });

        private Art SpineArt() => Lay("spine", 16, 96, (x, y) =>
        {
            float px = (x - 7.5f) / 8f, f = 1.02f - 0.42f * px * px; bool band = y is 12 or 13 or 16 or 78 or 79 or 82, label = y is > 26 and < 44 && x is > 2 and < 13;
            var c = Tint(Hue(244, 244, 244), f);
            return band ? Hue(255, 226, 150) : label ? Tint(Hue(255, 246, 214), y is 32 or 37 ? 0.7f : f) : c;
        });
        private Art PagesArt() => Lay("pages", 16, 16, (x, _) => x % 3 == 0 ? Hue(214, 204, 182) : Hue(246, 240, 224));
        private Art PaperArt() => Lay("paper", 64, 80, (x, y) => y % 9 is 4 or 5 && x > 8 && x < 40 + (int)(Dice(y / 9, 2, 95) * 18) && y > 8 && y < 74 ? Hue(128, 136, 156) : Hue(250, 249, 244));
        private Art KeysArt() => Lay("keys", 80, 28, (x, y) => x % 8 < 6 && y % 7 < 5 ? Hue(236, 238, 242) : Hue(120, 126, 140));
        private Art BottleArt() => Lay("bottle", 32, 64, (x, y) => y < 9 ? Hue(236, 236, 240) : y is > 30 and < 52 ? (y is 38 or 39 or 44 ? Hue(190, 190, 200) : Hue(252, 252, 252)) : Tint(Hue(236, 236, 236), x is > 6 and < 10 ? 1.2f : 0.96f));
        private Art PacketArt() => Lay("packet", 48, 64, (x, y) => y < 6 || y > 58 ? Hue(214, 214, 214) : (x - 24) * (x - 24) + (y - 30) * (y - 30) < 150 ? Hue(255, 250, 236) : y is > 46 and < 52 && x is > 8 and < 40 ? Hue(255, 250, 236) : Hue(240, 240, 240));
        private Art TinArt() => Lay("tin", 64, 64, (x, y) => y < 5 || y > 58 ? Hue(208, 212, 220) : y is > 22 and < 42 ? Hue(255, 252, 240) : Tint(Hue(238, 238, 238), 1f - 0.1f * ((x / 3) % 2)));
        private Art FlaskArt() => Lay("flask", 32, 64, (x, y) => y < 34 ? Hue(226, 240, 246) : Tint(Hue(232, 232, 232), x is > 8 and < 12 ? 1.25f : 1f));
        private Art HobArt() => Lay("hob", 48, 48, (_, y) => y % 12 < 5 ? Hue(84, 86, 96) : Hue(40, 40, 48));
        private Art BasinArt() => Lay("basin", 96, 64, (x, y) =>
        {
            int e = Math.Min(Math.Min(x, 95 - x), Math.Min(y, 63 - y)); float r = MathF.Sqrt((x - 48) * (x - 48) + (y - 30) * (y - 30));
            return r < 5 ? Hue(70, 74, 84) : PixelCanvas.Mix(Hue(112, 120, 134), Hue(178, 186, 198), Math.Clamp(e / 22f, 0, 1));
        });
        private Art CrustArt() => Lay("crust", 64, 32, (x, y) => (x + y / 3) % 17 < 3 && y < 14 ? Hue(246, 214, 156) : Tint(Hue(206, 142, 74), 0.9f + 0.24f * Haze(x, y, 8, 8, 4, 97)));
        private Art LeafArt() => Lay("leaf", 32, 64, (x, y) => Math.Abs(x - 15.5f) < 1.3f ? Hue(150, 190, 104) : Tint(Hue(92, 146, 68), 0.94f + ((y + Math.Abs(x - 16)) % 8 < 1 ? 0.12f : 0f)));
        private Art BroadLeafArt() => Lay("broadleaf", 64, 128, (x, y) =>
        {
            float a = MathF.Abs(x - 31.5f); bool vein = (y + a * 0.9f) % 18 < 1.6f;
            return a < 1.8f ? Hue(166, 204, 122) : vein ? Hue(110, 164, 88) : Tint(PixelCanvas.Mix(Hue(64, 124, 64), Hue(40, 92, 56), a / 32f), 1f + 0.08f * (Haze(x, y, 14, 5, 10, 98) - 0.5f));
        });
        private Art SwordArt() => Lay("sword", 32, 128, (x, y) =>
        {
            float a = MathF.Abs(x - 15.5f);
            return a > 12.5f ? Hue(214, 208, 110) : (y + (int)(4 * MathF.Sin(x * 0.7f))) % 15 < 5 ? Hue(104, 150, 98) : Hue(52, 98, 66);
        });
        private Art WickerArt() => Lay("wicker", 64, 64, (x, y) => ((x / 8 + y / 6) % 2 == 0) ? Tint(Hue(202, 158, 98), 1f - 0.12f * MathF.Abs(y % 6 - 2.5f) / 3f) : Tint(Hue(164, 120, 70), 1f - 0.12f * MathF.Abs(x % 8 - 3.5f) / 4f));
        private Art CrateArt() => Lay("crate", 96, 96, (x, y) =>
        {
            bool rail = y < 14 || y > 81, brace = !rail && MathF.Abs(x - y) < 8; int plank = x / 16;
            var c = rail || brace ? WoodAt(Hue(186, 134, 84), x, y, 101) : WoodAt(Hue(160, 110, 68), y, x, 102u + (uint)plank);
            return !rail && !brace && x % 16 < 1 || y is 14 or 81 ? Tint(c, 0.62f) : c;
        });

        private Art EmblemBall() => Lay("emblem", 128, 128, (x, y) =>
        {
            float rx = x - 63.5f, ry = y - 63.5f, r = MathF.Sqrt(rx * rx + ry * ry);
            if (r > 62) return new Color((byte)0, (byte)0, (byte)0, (byte)0);
            if (r > 56 || MathF.Abs(ry) < 6 || r is < 20 and > 13) return Hue(56, 46, 60);
            var c = r <= 13 ? Hue(252, 252, 254) : ry < 0 ? Hue(226, 62, 66) : Hue(248, 248, 250);
            return Tint(c, 1.05f - 0.16f * (ry + rx * 0.4f + 60) / 120f);
        });

        private Art DialArt() => Lay("dial", 128, 128, (x, y) =>
        {
            float rx = x - 63.5f, ry = y - 63.5f, r = MathF.Sqrt(rx * rx + ry * ry), a = MathF.Atan2(rx, -ry);
            float hour = MathF.Abs(MathF.IEEERemainder(a, MathF.Tau / 12)) * r;
            bool mark = r is > 47 and < 57 && hour < 1.9f;
            bool Hand(float at, float length, float thick) { float along = rx * MathF.Sin(at) - ry * MathF.Cos(at), off = MathF.Abs(rx * MathF.Cos(at) + ry * MathF.Sin(at)); return along > -6 && along < length && off < thick; }
            return Hand(-1.05f, 30, 2.6f) || Hand(1.05f, 44, 1.8f) || r < 4 ? Hue(52, 44, 48) : mark ? Hue(96, 72, 56) : Hue(250, 246, 234);
        });

        /// <summary>What a screen shows: a till's sum, a page of notes, an instrument's trace, an oven's dark glass, a hillside on television.</summary>
        private Art ScreenArt(int kind) => Lay("screen" + kind, 128, 80, (x, y) =>
        {
            Color On(int r, int g, int b) => new((byte)r, (byte)g, (byte)b, ArtSheet.PublicLight);
            switch (kind)
            {
                case 0: return y < 18 ? On(94, 150, 214) : y % 14 is > 3 and < 8 && x > 12 && x < 60 + (int)(Dice(y / 14, 1, 111) * 50) ? On(120, 136, 162) : On(236, 242, 250);
                case 1: return x < 30 ? On(56, 84, 128) : y % 11 is > 3 and < 7 && x > 40 && x < 64 + (int)(Dice(y / 11, 4, 112) * 52) ? On(126, 206, 178) : On(28, 44, 70);
                case 2:
                {
                    float line = 40 - 20 * MathF.Sin(x * 0.11f) * MathF.Exp(-MathF.Pow((x - 64) / 34f, 2)) - 3 * MathF.Sin(x * 0.5f);
                    return MathF.Abs(y - line) < 1.8f ? On(150, 246, 190) : x % 16 == 0 || y % 16 == 0 ? On(38, 72, 74) : On(20, 42, 48);
                }
                case 3: return Tint(Hue(58, 50, 52), 0.8f + 0.5f * Smooth(0.2f, 0.9f, 1 - MathF.Abs(x - y - 30) / 60f));
                default:
                {
                    float hill = 52 - 10 * MathF.Sin(x * 0.05f); float sx = x - 92, sy = y - 20;
                    return sx * sx + sy * sy < 110 ? On(255, 236, 150) : y > hill ? On(106, 178, 96) : PixelCanvas.Mix(On(110, 180, 240), On(206, 234, 252), y / 60f);
                }
            }
        });

        /// <summary>A painting: the region's own land in broad strokes, a vase of flowers, or a child's drawing.</summary>
        private Art PictureArt(RoomLook k, int kind) => Lay($"picture.{k.Key}.{kind}", 160, 120, (x, y) =>
        {
            float stroke = 0.94f + 0.12f * Haze(x * 0.5f, y, 3, 60, 60, 121);
            if (kind == 2)
            {
                float r = MathF.Sqrt((x - 80) * (x - 80) + (y - 66) * (y - 66));
                bool ear = y is > 12 and < 42 && (MathF.Abs(x - 52 + (y - 40) * 0.3f) < 5 || MathF.Abs(x - 108 - (y - 40) * 0.3f) < 5);
                return MathF.Abs(r - 34) < 2.2f || ear ? Hue(90, 70, 60) : r < 34 ? (MathF.Abs(MathF.Abs(x - 80) - 13) < 3 && MathF.Abs(y - 60) < 3 ? Hue(60, 50, 50) : MathF.Abs(MathF.Abs(x - 80) - 24) < 5 && MathF.Abs(y - 74) < 5 ? Hue(232, 92, 80) : Hue(250, 216, 88)) : Hue(252, 250, 242);
            }
            if (kind == 1)
            {
                Color c = PixelCanvas.Mix(Hue(216, 196, 168), Hue(170, 146, 122), y / 120f);
                if (y > 86) c = Hue(140, 96, 66);
                float vx = x - 80, vy = y - 84; if (vx * vx / 300 + vy * vy / 420 < 1) c = Tint(k.Accent, 1.15f - (vx + 18) / 60f);
                for (int i = 0; i < 11; i++)
                {
                    float a = i * 2.4f, q = 8 + 3.4f * i, fx = x - 80 - MathF.Sin(a) * q, fy = y - 42 - MathF.Cos(a) * q * 0.62f, r = MathF.Sqrt(fx * fx + fy * fy);
                    if (r < 9.5f + 2 * MathF.Cos(MathF.Atan2(fy, fx) * 5)) c = r < 3 ? Hue(120, 70, 40) : Tint(i % 3 == 0 ? Hue(226, 92, 82) : i % 3 == 1 ? Hue(248, 206, 104) : Hue(244, 238, 226), 1.05f - r * 0.02f);
                }
                return Tint(c, stroke);
            }
            float far = 58 - 13 * MathF.Sin(x * 0.042f + 1) - 7 * MathF.Sin(x * 0.11f), near = 82 - 9 * MathF.Sin(x * 0.03f + 2.4f);
            Color land = k.Key switch { "galar" => Hue(112, 160, 92), "carpathia" => Hue(84, 128, 84), _ => Hue(206, 174, 92) }, hills = k.Key switch { "paldea" => Hue(182, 120, 86), _ => Hue(116, 138, 158) };
            Color s = PixelCanvas.Mix(Hue(126, 176, 220), Hue(250, 226, 190), y / 62f);
            if (y > far) s = PixelCanvas.Mix(hills, Hue(226, 214, 200), Math.Clamp((y - far) / 40f, 0, 1));
            if (y > near) s = Tint(land, 1.05f - (y - near) / 110f);
            float hx = x - 112, hy = y - near - 2; if (hy is > -14 and < 6 && MathF.Abs(hx) < 11) s = Hue(246, 238, 220); if (hy is > -23 and <= -14 && MathF.Abs(hx) < (hy + 23) * 1.6f) s = Hue(190, 84, 60);
            return Tint(s, stroke);
        });

        private Art FolkDoor(RoomLook k) => Lay("folkdoor", 96, 256, (x, y) =>
        {
            int e = Math.Min(Math.Min(x, 95 - x), Math.Min(y, 255 - y));
            if (e < 6) return k.Accent; if (e < 9) return k.FabricPale;
            // A tree of flowers climbing from a heart, on green-blue paint
            float px = MathF.Abs(x - 47.5f), py = y; var c = Hue(44, 92, 112);
            float stem = 1.6f; if (px < stem && y is > 40 and < 220) c = Hue(120, 168, 90);
            for (int i = 0; i < 5; i++)
            {
                float cy = 58 + i * 36, bend = cy + 14 - px * 0.5f; if (px < 27 && MathF.Abs(py - bend) < 1.5f) c = Hue(120, 168, 90);
                float dx = px - 27, dy = py - cy, r = MathF.Sqrt(dx * dx + dy * dy); if (r < 9 + 2.4f * MathF.Cos(MathF.Atan2(dy, dx) * 5)) c = r < 3.4f ? Hue(244, 206, 96) : i % 2 == 0 ? Hue(214, 66, 62) : Hue(248, 240, 224);
            }
            return Tint(c, 0.97f + 0.05f * Haze(x, y, 7, 14, 37, 131));
        });
    }
}
