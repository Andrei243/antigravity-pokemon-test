using System;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What a stood-in room has beside its furniture (style guide, "Rooms in the round"): its inner walls and doorways, its
/// stairs, what hangs along its walls, and the clothing floors' rails, mannequins, hats and shoes. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>One tile's face of a wall inside the room, its foot from (<paramref name="x"/>, <paramref name="z"/>) along <paramref name="turn"/>: the whole height, or cut down to its rail.</summary>
    internal static void BuildInnerWall(KitBuilder kit, Map map, float x, float z, float turn, bool high, int along)
    {
        var m = new Mason(kit, 1, 1, WallTop);
        if (high) m.RoomWall(LookOfRoom(map), map.Interior, along); else m.LowWall(LookOfRoom(map), map.Interior, along);
        kit.Flat.Append(m.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateRotationY(turn) * Matrix4x4.CreateTranslation(x, 0, z));
    }

    /// <summary>The cap over a low inner wall's tile.</summary>
    internal static void BuildInnerCap(KitBuilder kit, Map map, int tx, int ty)
    {
        var m = new Mason(kit, 1, 1, 1);
        m.LowCap(LookOfRoom(map), map.Interior);
        kit.Flat.Append(m.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateTranslation(tx + 0.5f, 0, ty + 0.5f));
    }

    /// <summary>A way on through a wall that faces the room: a cased opening, or a lift's two leaves.</summary>
    internal static void BuildDoorway(KitBuilder kit, Map map, float x, float z, bool lift)
    {
        var m = new Mason(kit, 1, 1, 1);
        m.Doorway(LookOfRoom(map), lift);
        kit.Solid.Append(m.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateTranslation(x, 0, z));
    }

    /// <summary>What hangs along a house's two side walls over its furniture: plates, a cloth on a rod, a picture, a piece every three tiles or so.</summary>
    internal static void HangInTheRoom(KitBuilder kit, Map map, float left, float right, float back, float westEnd, float eastEnd)
    {
        var k = LookOfRoom(map);
        for (int side = 0; side < 2; side++)
        {
            int n = 0;
            for (float z = back + 2f; z + 0.6f < (side == 0 ? westEnd : eastEnd); z += 2.75f, n++)
            {
                var m = new Mason(kit, 1, 1, 1);
                m.Hanging(k, (n + side) % 3, n + side * 5);
                kit.Solid.Append(m.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * Matrix4x4.CreateRotationY(side == 0 ? MathF.PI / 2 : -MathF.PI / 2) * Matrix4x4.CreateTranslation(side == 0 ? left : right, 0, z));
            }
        }
    }

    /// <summary>The pieces that are not a home's: stairs and the clothing floors' fittings.</summary>
    private static bool BuildFitting(Mason mason, Prop p, Map map, RoomLook look, int seed)
    {
        var pal = StoreArt.Of(map.Hall);
        switch (p.Type)
        {
            case PropType.SideStairsUp: mason.StairsUp(look, east: false); return true;
            case PropType.SideStairsUpEast: mason.StairsUp(look, east: true); return true;
            case PropType.SideStairsDown: mason.StairsDown(look, west: false); return true;
            case PropType.SideStairsDownWest: mason.StairsDown(look, west: true); return true;
            case PropType.GarmentRail: mason.GarmentRail(pal, seed); return true;
            case PropType.Mannequin: mason.Mannequin(pal, seed); return true;
            case PropType.HatStand: mason.HatStand(pal, seed); return true;
            case PropType.FoldedShelf: mason.FoldedWall(pal, seed); return true;
            case PropType.ShoeDisplay: mason.ShoeSteps(pal, seed); return true;
            case PropType.WallShelf: mason.HungShelf(look, seed); return true;
            case PropType.BookPile: mason.Books(look, seed); return true;
            case PropType.VendingMachine: mason.Vending(look); return true;
            case PropType.WallEmblem when map.Interior == InteriorStyle.PokemonCenter: mason.WallBall(); return true;
            case PropType.Orrery: mason.Orrery(p.Model == OrreryBroken); return true;
            default: return false;
        }
    }

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- walls inside the room

        private const float Rail = PropModels.InnerWallHeight / 32f;

        public void LowWall(RoomLook k, InteriorStyle style, int along)
        {
            var art = WallArt(k, style);
            float u = (along & 3) / 4f, top = MathF.Min(1f, Rail / WallTop);
            QPart(new(-0.5f, 0, 0), new(0.5f, 0, 0), new(0.5f, Rail, 0), new(-0.5f, Rail, 0), art, u, u + 0.25f, 1f - top, 1f, White, new Vector3(0, 0.1f, 1));
            Pillow(-0.5f, 0.5f, 0, 0.14f, 0, 0.035f, 0.01f, k.Key == "keep" ? CastleTone() : style == InteriorStyle.House ? Grain(k.WoodDark) : Enamel(Hue(250, 249, 246)), White);
        }

        public void LowCap(RoomLook k, InteriorStyle style) =>
            Pillow(-0.53f, 0.53f, Rail - 0.03f, Rail + 0.04f, -0.53f, 0.53f, 0.014f, k.Key == "keep" ? CastleTone() : style == InteriorStyle.House ? Grain(k.WoodDark) : Enamel(Hue(250, 249, 246)), White);

        public void Doorway(RoomLook k, bool lift)
        {
            var trim = lift ? Enamel(k.Metal) : Grain(k.WoodDark);
            const float hw = 0.44f, top = 2.05f;
            Q(new(-hw, 0, 0.012f), new(hw, 0, 0.012f), new(hw, top, 0.012f), new(-hw, top, 0.012f), lift ? Enamel(PixelCanvas.Mix(k.Metal, White, 0.3f)) : HallwayArt(), White, Vector3.UnitZ);
            foreach (float s in new[] { -1f, 1f })
            {
                Pillow(s * hw - 0.055f, s * hw + 0.055f, 0, top + 0.05f, 0, 0.09f, 0.016f, trim, White);
                if (lift) Pillow(s < 0 ? -hw + 0.05f : 0.006f, s < 0 ? -0.006f : hw - 0.05f, 0.01f, top, 0.01f, 0.03f, 0.006f, Enamel(PixelCanvas.Mix(k.Metal, White, 0.35f)), White);
            }
            Pillow(-hw - 0.1f, hw + 0.1f, top + 0.03f, top + 0.16f, 0, 0.11f, 0.02f, trim, White);
            Pillow(-hw, hw, 0, 0.025f, 0, 0.12f, 0.008f, trim, White);
        }

        /// <summary>The next room seen through a doorway: its floor going back into warm shade.</summary>
        private Art HallwayArt() => Lay("hallway", 88, 204, (x, y) =>
        {
            float px = MathF.Abs(x - 43.5f) / 44f, floor = 150 + 54 * px;
            var c = y > floor ? PixelCanvas.Mix(Hue(150, 104, 66), Hue(70, 46, 36), Math.Clamp((204 - y) / 54f, 0, 1)) : PixelCanvas.Mix(Hue(150, 124, 98), Hue(58, 44, 42), Math.Clamp(1.05f - px, 0, 1) * 0.9f);
            return Tint(c, 0.97f + 0.05f * Haze(x, y, 12, 8, 17, 141));
        });

        // ---------------------------------------------------------------- stairs

        /// <summary>A flight of eight steps up along the back wall: treads with a nosing, a closed string, turned balusters under a handrail.</summary>
        public void StairsUp(RoomLook k, bool east)
        {
            float x0 = -w / 2f, zb = -d / 2f + 0.04f, zf = d / 2f - 0.12f;
            const int steps = 8; const float rise = 0.25f;
            float run = w / steps;
            var tread = TopGrain(k.Wood); var body = Grain(k.Wood); var dark = Grain(k.WoodDark);
            float X(float along) => east ? x0 + along : -x0 - along;          // along, from the foot
            void Piece(float a, float b, float y0, float y1, float z0, float z1, float r, Art art) => Pillow(MathF.Min(X(a), X(b)), MathF.Max(X(a), X(b)), y0, y1, z0, z1, r, art, White);
            for (int i = 0; i < steps; i++)
            {
                float a = i * run, top = (i + 1) * rise;
                Piece(a + 0.01f, a + run, 0, top - 0.02f, zb, zf - 0.02f, 0.004f, Enamel(PixelCanvas.Mix(k.FabricPale, White, 0.4f)));
                Piece(a - 0.03f, a + run, top - 0.045f, top, zb, zf + 0.03f, 0.014f, tread);
                // Two balusters a step
                for (int b = 0; b < 2; b++)
                {
                    float at = a + run * (0.28f + 0.5f * b);
                    float rail = top + 0.78f + rise * (0.28f + 0.5f * b) - rise * 0.3f;
                    Round(X(at), zf - 0.03f, new[] { (0.016f, top), (0.022f, top + 0.08f), (0.013f, top + 0.16f), (0.02f, top + 0.4f), (0.013f, rail - 0.02f), (0.013f, rail) }, 8, Enamel(PixelCanvas.Mix(k.FabricPale, White, 0.5f)), White, 3);
                }
            }
            // The string under the steps' ends, panelled, then the handrail and its newel
            for (int i = 0; i < steps; i++) { float a = i * run, top = (i + 1) * rise; if (top > 0.5f) Piece(a + 0.02f, a + run - 0.02f, 0.12f, top - 0.14f, zf - 0.03f, zf + 0.004f, 0.012f, body); }
            Piece(0, w, 0, 0.1f, zf - 0.03f, zf + 0.012f, 0.008f, dark);
            Bar(new Vector3[] { new(X(0.02f), 0.98f, zf - 0.03f), new(X(w - 0.02f), 0.98f + rise * (w - 0.04f) / run, zf - 0.03f) }, 0.036f, dark);
            float nx = X(-0.02f);
            Pillow(nx - 0.05f, nx + 0.05f, 0, 1.08f, zf - 0.08f, zf + 0.02f, 0.012f, dark, White);
            Ball(nx, 1.13f, zf - 0.03f, 0.06f, k.WoodDark);
        }

        /// <summary>The head of a flight down: steps sinking into the dark behind a balustrade.</summary>
        public void StairsDown(RoomLook k, bool west)
        {
            float hw = w / 2f, zb = -d / 2f + 0.04f, zf = d / 2f - 0.14f;
            var art = Lay($"well.{Hex(k.Wood)}.{west}", 224, 96, (x, y) =>
            {
                int at = west ? 223 - x : x; int step = at / 32, in_ = at % 32;
                var c = Tint(WoodAt(k.Wood, y, x, 150u + (uint)step), 0.95f - 0.12f * step);
                return y < 4 ? Tint(c, 0.6f) : in_ < 3 ? Tint(c, 1.18f) : Tint(c, 1f - 0.35f * MathF.Max(0f, in_ - 20) / 12f);
            });
            Q(new(-hw, 0.012f, zf), new(hw, 0.012f, zf), new(hw, 0.012f, zb), new(-hw, 0.012f, zb), art, White, Vector3.UnitY);
            var dark = Grain(k.WoodDark); var pale = Enamel(PixelCanvas.Mix(k.FabricPale, White, 0.5f));
            float far = west ? -hw + 0.04f : hw - 0.04f, head = west ? hw - 0.06f : -hw + 0.06f;
            Pillow(-hw, hw, 0, 0.05f, zf - 0.02f, zf + 0.06f, 0.01f, dark, White);
            Bar(new Vector3[] { new(head, 0.92f, zf + 0.02f), new(far, 0.92f, zf + 0.02f), new(far, 0.92f, zb) }, 0.034f, dark);
            int n = Math.Max(3, (int)(w / 0.18f));
            for (int i = 1; i < n; i++) Baluster(head + (far - head) * i / n, zf + 0.02f, pale);
            for (int i = 1; i < 5; i++) Baluster(far, zf + (zb - zf) * i / 5f, pale);
            foreach (float x in new[] { head, far }) { Pillow(x - 0.045f, x + 0.045f, 0, 0.98f, zf - 0.025f, zf + 0.065f, 0.012f, dark, White); Ball(x, 1.02f, zf + 0.02f, 0.05f, k.WoodDark); }
        }

        private void Baluster(float x, float z, Art art) => Round(x, z, new[] { (0.018f, 0.04f), (0.024f, 0.12f), (0.013f, 0.2f), (0.022f, 0.46f), (0.013f, 0.8f), (0.013f, 0.9f) }, 8, art, White, 3);

        // ---------------------------------------------------------------- on the walls

        /// <summary>A piece on a wall whose foot is the x axis, facing +z.</summary>
        public void Hanging(RoomLook k, int kind, int seed)
        {
            if (kind == 0)
            {
                foreach (var (x, y, r) in new[] { (0f, 2.32f, 0.24f), (-0.27f, 1.86f, 0.2f), (0.27f, 1.86f, 0.2f) })
                {
                    var plate = new Mason(kit, 1, 1, 1);
                    plate.Round(0, 0, new[] { (r * 0.5f, 0f), (r * 0.96f, 0.045f), (r, 0.052f), (r * 0.95f, 0.05f), (r * 0.62f, 0.02f) }, 26, Glazed(k.FabricPale), White, 6);
                    plate.Disc(0, 0, r * 0.93f, 0.048f, 26, PlateArt(k), White);
                    Mesh.Append(plate.Mesh, Matrix4x4.CreateRotationX(MathF.PI / 2) * Matrix4x4.CreateTranslation(x, y, 0.005f));
                }
                return;
            }
            if (kind == 1)
            {
                Bar(new Vector3[] { new(-0.52f, 2.55f, 0.07f), new(0.52f, 2.55f, 0.07f) }, 0.016f, Grain(k.WoodDark));
                foreach (float s in new[] { -1f, 1f }) Ball(s * 0.54f, 2.55f, 0.07f, 0.03f, k.Metal);
                Drape(-0.45f, 0.45f, 1.5f, 2.55f, 0.06f, 3, 0.012f, HungCloth(k), White);
                return;
            }
            var frame = Grain(k.Key == "carpathia" ? k.WoodDark : Hue(190, 146, 74));
            Q(new(-0.5f, 1.72f, 0.02f), new(0.5f, 1.72f, 0.02f), new(0.5f, 2.42f, 0.02f), new(-0.5f, 2.42f, 0.02f), PictureArt(k, seed % 2), White, Vector3.UnitZ);
            foreach (float s in new[] { -1f, 1f }) Pillow(s * 0.5f - 0.04f, s * 0.5f + 0.04f, 1.68f, 2.46f, 0, 0.055f, 0.018f, frame, White);
            Pillow(-0.5f, 0.5f, 1.68f, 1.76f, 0, 0.055f, 0.018f, frame, White);
            Pillow(-0.5f, 0.5f, 2.38f, 2.46f, 0, 0.055f, 0.018f, frame, White);
        }

        private Art PlateArt(RoomLook k) => Lay("plate." + k.Key, 128, 128, (x, y) =>
        {
            float rx = (x - 63.5f) / 64f, ry = (y - 63.5f) / 64f, r = MathF.Sqrt(rx * rx + ry * ry), a = MathF.Atan2(ry, rx);
            if (r is > 0.9f or > 0.68f and < 0.73f) return k.Accent;
            if (r > 0.73f) return MathF.Cos(a * 14) > 0.3f ? k.Fabric : k.FabricPale;
            float petal = 0.36f + 0.2f * MathF.Cos(a * 6);
            return r < 0.13f ? Hue(240, 190, 80) : r < petal ? k.Accent : r < petal + 0.05f ? k.AccentDeep : k.FabricPale;
        });

        private Art HungCloth(RoomLook k) => Lay("hung." + k.Key, 192, 224, (x, y) =>
        {
            if (y > 210) return x % 8 < 4 ? k.FabricPale : new Color((byte)0, (byte)0, (byte)0, (byte)0);
            int e = Math.Min(Math.Min(x, 191 - x), Math.Min(y, 210 - y));
            var c = e < 6 ? k.AccentDeep : e < 11 ? k.FabricPale : e < 16 ? k.Fabric : PatternAt(k, (x - 16) / 53.4f, (y - 16) / 53.4f);
            return Tint(c, y / 2 % 2 == 0 ? 1f : 0.93f);
        });

        // ---------------------------------------------------------------- shops

        /// <summary>A Pokémon Center's mark over its counter: a shallow dome of enamel in a rim of steel.</summary>
        public void WallBall()
        {
            var m = new Mason(kit, 1, 1, 1);
            m.Round(0, 0, new[] { (0.44f, 0f), (0.47f, 0.03f), (0.46f, 0.07f), (0.42f, 0.08f) }, 36, Enamel(Hue(214, 218, 226)), White, 9);
            m.Disc(0, 0, 0.425f, 0.078f, 36, EmblemBall(), White);
            Mesh.Append(m.Mesh, Matrix4x4.CreateRotationX(MathF.PI / 2) * Matrix4x4.CreateTranslation(0, 1.95f, d / 2f));
        }

        public void HungShelf(RoomLook k, int seed)
        {
            var goods = new Mason(kit, w, d, 1);
            goods.RoomGoods(k, seed, wall: true);
            Mesh.Append(goods.Mesh, Matrix4x4.CreateScale(1, 1, 0.45f) * Matrix4x4.CreateTranslation(0, 0, d - d * 0.225f - 0.03f));
        }

        public void Books(RoomLook k, int seed)
        {
            var rolls = new Rolls(seed); float y = 0;
            Color[] tones = { k.Fabric, k.Accent, Hue(214, 170, 78), k.AccentDeep, Hue(96, 128, 92) };
            for (int i = 0; i < 6; i++)
            {
                var b = new Mason(kit, 1, 1, 1); float s = rolls.In(0.13f, 0.17f), t = rolls.In(0.035f, 0.06f);
                b.Pillow(-s, s, 0.004f, t - 0.004f, -s * 0.74f, s * 0.74f, 0.003f, PagesArt(), White);
                b.Pillow(-s - 0.008f, s + 0.008f, 0, 0.007f, -s * 0.78f, s * 0.78f, 0.003f, Plain(), tones[i % 5]);
                b.Pillow(-s - 0.008f, s + 0.008f, t - 0.007f, t, -s * 0.78f, s * 0.78f, 0.003f, Plain(), tones[i % 5]);
                b.Pillow(-s - 0.01f, -s + 0.002f, 0, t, -s * 0.78f, s * 0.78f, 0.004f, Plain(), tones[i % 5]);
                Mesh.Append(b.Mesh, Matrix4x4.CreateRotationY(rolls.In(-0.4f, 0.4f)) * Matrix4x4.CreateTranslation(rolls.In(-0.03f, 0.03f), y, rolls.In(-0.03f, 0.03f)));
                y += t;
            }
        }

        public void Vending(RoomLook k)
        {
            float back = -d / 2f + 0.03f, front = back + 0.7f;
            Pillow(-0.43f, 0.43f, 0.04f, 1.86f, back, front, 0.04f, Enamel(k.Fabric), White);
            Q(new(-0.35f, 0.86f, front + 0.002f), new(0.35f, 0.86f, front + 0.002f), new(0.35f, 1.7f, front + 0.002f), new(-0.35f, 1.7f, front + 0.002f), Enamel(Hue(236, 242, 250)), White, Vector3.UnitZ);
            for (int r = 0; r < 3; r++) for (int i = 0; i < 5; i++) Round(-0.27f + i * 0.135f, front + 0.02f, new[] { (0.04f, 0.92f + r * 0.27f), (0.04f, 1.08f + r * 0.27f), (0.02f, 1.12f + r * 0.27f), (0f, 1.12f + r * 0.27f) }, 10, TinArt(), new[] { Hue(226, 84, 74), Hue(74, 134, 214), Hue(244, 196, 74), Hue(92, 172, 110), Hue(162, 104, 196) }[(i + r) % 5], 3);
            Pillow(-0.3f, 0.3f, 0.3f, 0.52f, front - 0.01f, front + 0.02f, 0.01f, Enamel(Hue(52, 54, 64)), White);
            Pillow(0.16f, 0.33f, 0.6f, 0.78f, front, front + 0.02f, 0.008f, Enamel(k.Metal), White);
        }

        private Art Knit(Color c) => Weave(c);

        /// <summary>A shirt, a coat or a dress on its hanger, seen edge-on to <paramref name="turn"/>.</summary>
        private void Garment(float x, float y, float z, float turn, int kind, Color c)
        {
            var g = new Mason(kit, 1, 1, 1);
            float len = kind switch { 0 => 0.52f, 1 => 0.78f, _ => 0.72f }, hem = kind == 2 ? 0.25f : 0.19f;
            // Shoulders sloping from the hook, the cloth flat and a little full
            var outline = new[] { (-0.2f, -0.05f), (-0.04f, 0f), (0.04f, 0f), (0.2f, -0.05f), (0.19f, -0.2f), (hem, -len), (-hem, -len), (-0.19f, -0.2f) };
            var art = Knit(c);
            foreach (float s in new[] { 1f, -1f })
                for (int i = 1; i + 1 < outline.Length; i++)
                {
                    Vector3 V(int j) => new(outline[j].Item1, outline[j].Item2, s * (0.022f + (outline[j].Item2 < -0.15f ? 0.016f : 0f)));
                    Vector2 T(int j) => new(art.X + art.Width * (outline[j].Item1 + 0.26f) / 0.52f, art.Y + art.Height * -outline[j].Item2 / 0.8f);
                    var n = Vector3.Normalize(new Vector3(outline[i].Item1, 0.1f, s));
                    if (s > 0) g.Mesh.Tri(V(0), V(i + 1), V(i), T(0), T(i + 1), T(i), n, n, n, White, White, White);
                    else g.Mesh.Tri(V(0), V(i), V(i + 1), T(0), T(i), T(i + 1), n, n, n, White, White, White);
                }
            for (int i = 0; i < outline.Length; i++)
            {
                var (ax, ay) = outline[i]; var (bx, by) = outline[(i + 1) % outline.Length];
                float za = 0.022f + (ay < -0.15f ? 0.016f : 0f), zb = 0.022f + (by < -0.15f ? 0.016f : 0f);
                var n = Vector3.Normalize(new Vector3(-(by - ay), bx - ax, 0)); 
                g.Q(new(ax, ay, za), new(ax, ay, -za), new(bx, by, -zb), new(bx, by, zb), art, White, n);
            }
            foreach (float s in new[] { -1f, 1f }) if (kind != 2) g.Bar(new Vector3[] { new(s * 0.18f, -0.08f, 0), new(s * 0.235f, -0.3f, 0), new(s * 0.24f, -0.5f, 0) }, 0.034f, art);
            if (kind == 1) for (int b = 0; b < 4; b++) g.Ball(0, -0.18f - b * 0.13f, 0.04f, 0.012f, Hue(244, 236, 214));
            g.Bar(new Vector3[] { new(0, 0, 0), new(0, 0.05f, 0), new(0.02f, 0.075f, 0), new(0, 0.095f, 0) }, 0.005f, Enamel(Hue(170, 174, 182)));
            Mesh.Append(g.Mesh, Matrix4x4.CreateRotationY(turn) * Matrix4x4.CreateTranslation(x, y, z));
        }

        public void GarmentRail(StoreArt.Palette pal, int seed)
        {
            var steel = Enamel(pal.Metal.Base);
            float hw = MathF.Max(0.36f, w / 2f - 0.18f); const float top = 1.42f;
            foreach (float s in new[] { -1f, 1f })
            {
                Bar(new Vector3[] { new(s * hw, 0.05f, 0), new(s * hw, top, 0) }, 0.018f, steel);
                Bar(new Vector3[] { new(s * hw, 0.05f, -0.24f), new(s * hw, 0.05f, 0.24f) }, 0.02f, steel);
                Ball(s * hw, top + 0.01f, 0, 0.028f, pal.Metal.Light);
            }
            Bar(new Vector3[] { new(-hw, top, 0), new(hw, top, 0) }, 0.016f, steel);
            Bar(new Vector3[] { new(-hw, 0.16f, 0), new(hw, 0.16f, 0) }, 0.012f, steel);
            int n = Math.Max(5, (int)(hw * 2 / 0.13f));
            for (int i = 0; i < n; i++) Garment(-hw + 0.1f + i * (2 * hw - 0.2f) / (n - 1), top - 0.1f, 0, MathF.PI / 2 - 0.34f + 0.12f * MathF.Sin(i * 2.1f + seed), (i / 2 + seed) % 3, pal.Cloth[(i / 2 + seed) % pal.Cloth.Length]);
        }

        public void Mannequin(StoreArt.Palette pal, int seed)
        {
            var linen = Weave(Hue(236, 226, 208)); var top = Knit(pal.Cloth[seed % pal.Cloth.Length]); var low = Knit(pal.Cloth[(seed + 3) % pal.Cloth.Length]);
            Round(0, 0, new[] { (0.21f, 0f), (0.215f, 0.02f), (0.04f, 0.05f), (0.02f, 0.08f), (0.02f, 0.8f) }, 20, Grain(pal.Wood.Base), White, 5);
            // A dressmaker's form, wider than it is deep: hips, waist, chest, shoulders, neck and its turned cap
            void Form((float R, float Y)[] rings, Art art, float grow)
            {
                var f = new Mason(kit, 1, 1, 1);
                var all = new (float, float)[rings.Length]; for (int i = 0; i < rings.Length; i++) all[i] = (rings[i].R + grow, rings[i].Y);
                f.Round(0, 0, all, 22, art, White, 5);
                Mesh.Append(f.Mesh, Matrix4x4.CreateScale(1, 1, 0.68f));
            }
            Form(new[] { (0.05f, 1.36f), (0.055f, 1.45f), (0.05f, 1.47f), (0f, 1.475f) }, linen, 0f);
            Ball(0, 1.5f, 0, 0.034f, pal.Wood.Base);
            Form(new[] { (0.165f, 0.8f), (0.15f, 0.92f), (0.135f, 0.99f), (0.16f, 1.12f), (0.19f, 1.22f), (0.2f, 1.29f), (0.15f, 1.35f), (0.06f, 1.38f) }, top, 0.012f);
            if (seed % 3 != 1) Form(new[] { (0.3f, 0.36f), (0.295f, 0.38f), (0.22f, 0.66f), (0.165f, 0.93f), (0.15f, 0.95f) }, low, 0.012f);
            else Form(new[] { (0.17f, 0.62f), (0.185f, 0.7f), (0.165f, 0.9f), (0.15f, 0.95f) }, low, 0.018f);
            foreach (float s in new[] { -1f, 1f }) Bar(new Vector3[] { new(s * 0.17f, 1.3f, 0), new(s * 0.235f, 1.18f, 0), new(s * 0.25f, 0.98f, 0.02f) }, 0.05f, top);
            // A scarf, or a belt
            if (seed % 2 == 0) Round(0, 0, new[] { (0.075f, 1.35f), (0.1f, 1.37f), (0.095f, 1.42f), (0.065f, 1.43f) }, 18, Knit(pal.Cloth[(seed + 5) % pal.Cloth.Length]), White, 5);
            else Form(new[] { (0.152f, 0.935f), (0.158f, 0.945f), (0.158f, 0.975f), (0.152f, 0.985f) }, Enamel(Hue(92, 60, 44)), 0.02f);
        }

        public void HatStand(StoreArt.Palette pal, int seed)
        {
            var wood = Grain(pal.Wood.Base);
            Round(0, 0, new[] { (0.2f, 0f), (0.205f, 0.025f), (0.05f, 0.06f), (0.024f, 0.1f), (0.03f, 0.7f), (0.022f, 1.5f), (0.03f, 1.53f), (0f, 1.55f) }, 18, wood, White, 5);
            for (int i = 0; i < 5; i++)
            {
                float a = i * 2.51f, y = 0.78f + i * 0.17f; var c = pal.Cloth[(seed + i * 2) % pal.Cloth.Length]; var band = pal.Cloth[(seed + i * 2 + 3) % pal.Cloth.Length];
                float x = i == 4 ? 0 : MathF.Sin(a) * 0.23f, z = i == 4 ? 0 : MathF.Cos(a) * 0.23f; if (i == 4) y = 1.5f;
                Bar(new Vector3[] { new(0, y - 0.06f, 0), new(x, y, z) }, 0.012f, wood);
                bool wide = i % 2 == 0;
                Round(x, z, new[] { (wide ? 0.2f : 0.13f, y), (wide ? 0.202f : 0.132f, y + 0.008f), (0.1f, y + 0.016f), (0.098f, y + 0.06f), (0.085f, y + 0.105f), (0.05f, y + 0.12f), (0f, y + 0.112f) }, 20, Knit(c), White, 5);
                Round(x, z, new[] { (0.101f, y + 0.016f), (0.103f, y + 0.02f), (0.102f, y + 0.044f), (0.099f, y + 0.046f) }, 20, Knit(band), White, 5);
            }
        }

        public void FoldedWall(StoreArt.Palette pal, int seed)
        {
            float hw = w / 2f - 0.03f, back = d / 2f, front = back + 0.3f; const float high = 1.9f;
            var wood = Grain(pal.Wood.Base); var inside = Grain(pal.Wood.Dark);
            Q(new(-hw, 0, back + 0.01f), new(hw, 0, back + 0.01f), new(hw, high, back + 0.01f), new(-hw, high, back + 0.01f), inside, White, Vector3.UnitZ);
            int cols = Math.Max(1, (int)MathF.Round(2 * hw / 0.46f)); float cw = 2 * hw / cols;
            for (int i = 0; i <= cols; i++) Pillow(-hw + i * cw - 0.014f, -hw + i * cw + 0.014f, 0, high, back, front, 0.005f, wood, White);
            const int rows = 5;
            for (int r = 0; r <= rows; r++) Pillow(-hw, hw, r * high / rows - (r == 0 ? 0 : 0.014f), r * high / rows + (r == 0 ? 0.08f : 0.014f), back, front, 0.005f, wood, White);
            var rolls = new Rolls(seed);
            for (int r = 0; r < rows; r++)
                for (int i = 0; i < cols; i++)
                {
                    int n = 2 + (int)(rolls.Next() * 4); float y = r * high / rows + (r == 0 ? 0.082f : 0.016f), cx = -hw + (i + 0.5f) * cw;
                    for (int s = 0; s < n; s++, y += 0.046f) Pillow(cx - cw * 0.38f, cx + cw * 0.38f, y, y + 0.045f, back + 0.04f, front - 0.025f, 0.02f, Knit(pal.Cloth[(seed + r * cols + i + (s / 2) * 3) % pal.Cloth.Length]), White);
                }
        }

        public void ShoeSteps(StoreArt.Palette pal, int seed)
        {
            float hw = w / 2f - 0.08f, back = -d / 2f + 0.12f; var wood = Grain(pal.Wood.Base);
            for (int s = 0; s < 3; s++)
            {
                float z = back + s * 0.27f, y = 0.62f - s * 0.2f;
                Pillow(-hw, hw, 0, y, z, z + 0.27f, 0.012f, wood, White);
                int n = Math.Max(1, (int)(2 * hw / 0.3f));
                for (int i = 0; i < n; i++) foreach (float f in new[] { -0.052f, 0.052f }) Shoe(-hw + (i + 0.5f) * 2 * hw / n + f, y, z + 0.13f, pal.Cloth[(seed + i * 2 + s * 3) % pal.Cloth.Length]);
            }
        }

        private void Shoe(float x, float y, float z, Color c)
        {
            Pillow(x - 0.042f, x + 0.042f, y, y + 0.02f, z - 0.105f, z + 0.11f, 0.009f, Plain(), Hue(246, 242, 232));
            Pillow(x - 0.039f, x + 0.039f, y + 0.014f, y + 0.066f, z - 0.02f, z + 0.105f, 0.03f, Weave(c), White);
            Pillow(x - 0.037f, x + 0.037f, y + 0.014f, y + 0.105f, z - 0.1f, z + 0.02f, 0.026f, Weave(c), White);
            for (int i = 0; i < 3; i++) Bar(new Vector3[] { new(x - 0.024f, y + 0.085f - i * 0.012f, z + 0.015f + i * 0.022f), new(x + 0.024f, y + 0.085f - i * 0.012f, z + 0.015f + i * 0.022f) }, 0.005f, Plain());
        }
    }
}
