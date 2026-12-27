using System;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The Raven's Keep from inside (plan 46 · CP25; style guide, "Rooms in the round", "The Raven's Keep"): its halls of
/// coursed stone under black beams, Team Zenith's sunbursts hung over the ravens, clocks with no hands and iron wheels of
/// candles; its roof, open to the sky, with the battlements, two turrets and the land far below; and the Stilling machine,
/// a brass orrery hung with mirrors, whole and broken. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly RoomLook KeepRoom = new("keep", Hue(112, 78, 52), Hue(66, 44, 30), Hue(146, 138, 122), Hue(96, 90, 80), Hue(146, 30, 38), Hue(240, 232, 208), Hue(172, 164, 146), Hue(70, 70, 78));

    /// <summary>Whether a room is one of the keep's, and whether it is its roof.</summary>
    internal static bool IsKeep(Map map) => map.Hall is HallStyle.Keep or HallStyle.KeepRoof;
    internal static bool IsKeepRoof(Map map) => map.Hall == HallStyle.KeepRoof;

    /// <summary>What an orrery's prop is called whole and broken: its <see cref="Prop.Model"/>.</summary>
    internal const string OrreryWhole = "whole", OrreryBroken = "broken";

    /// <summary>How far below the battlements the plateau lies, in metres, and how far off the picture's mountains stand.</summary>
    private const float LandBelow = 24f, MountainsAt = 78f;

    /// <summary>Where the horizon lies on the picture from the roof, as a share of its height from the top.</summary>
    internal const float RoofHorizon = 0.31f;

    /// <summary>The light on the roof at an hour: the field's, its haze pushed out to the mountains, under the open world's sky.</summary>
    internal static LightRig RoofRig(float hour)
    {
        var rig = ArtLook.FieldRig(hour, indoors: false);
        var sky = OpenLook.Open(hour).Sky;
        // (the clouds under the field's glow: a grey under white, or they burn out)
        sky = sky with { CloudTint = PixelCanvas.Shadow(sky.CloudTint, 0.16f) };
        return rig with { Sky = sky, Background = sky.Horizon, FogNear = 30f, FogFar = 130f, CloudShade = 0f, Post = rig.Post with { TiltShift = 0f, Dof = 0f } };
    }

    /// <summary>The roof's edge in place of walls: the battlements on three sides, a turret at each back corner, the canvas over the desk, and what is seen past them.</summary>
    private static void BuildKeepRoof(KitBuilder kit, float left, float right, float back, float front)
    {
        var m = new Mason(kit, right - left, front - back, WallTop);
        m.RoofEdge();
        var at = Matrix4x4.CreateTranslation((left + right) / 2f, 0, (back + front) / 2f);
        kit.Solid.Append(m.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * at);
        var far = new Mason(kit, right - left, front - back, WallTop);
        far.LandBelowTheRoof();
        kit.Flat.Append(far.Mesh, Matrix4x4.CreateScale(1f, kit.VS, 1f) * at);
    }

    private sealed partial class Mason
    {
        private static readonly Color Brass = Hue(214, 170, 82), BrassDeep = Hue(150, 108, 50), BrassPale = Hue(246, 216, 140), Mirror = Hue(206, 228, 240);

        // ---------------------------------------------------------------- the halls

        /// <summary>A length of the keep's wall, its foot along the x axis: a plinth, coursed stone, a string course, and between iron brackets of candles Zenith's cloths.</summary>
        private void KeepWall()
        {
            float hw = w / 2f;
            var stone = CastleTone();
            const float patch = 4f;
            for (float x = -hw; x < hw - 0.01f; x += patch)
            {
                float run = MathF.Min(patch, hw - x);
                QPart(new(x, 0, 0), new(x + run, 0, 0), new(x + run, WallTop, 0), new(x, WallTop, 0), KeepStone(), 0f, run / patch, 0f, 1f, White, new Vector3(0, 0.1f, 1));
            }
            Pillow(-hw, hw, 0, 0.34f, 0, 0.09f, 0.03f, stone, White);
            Pillow(-hw, hw, 2.86f, 2.98f, 0, 0.07f, 0.025f, stone, White);
            int bays = Math.Max(1, (int)MathF.Round(w / 2.8f));
            float bay = w / bays;
            for (int i = 0; i < bays; i++)
            {
                float mid = -hw + bay * (i + 0.5f);
                if (i % 2 == 1 || bays < 3) Sunburst(mid, 2.78f, 0.86f, 1.62f, 0.05f);
                if (i > 0) Bracket(-hw + bay * i);
            }
        }

        /// <summary>One colour of the castle's dressed stone.</summary>
        private Art CastleTone() => Enamel(Hue(158, 150, 132));

        /// <summary>Zenith's cloth on the wall: white, a gold sun of sixteen rays, a gold fringe, hung from a brass rod.</summary>
        private void Sunburst(float cx, float top, float wide, float tall, float z)
        {
            var cloth = SunCloth();
            const int folds = 6;
            for (int i = 0; i < folds; i++)
            {
                float u0 = (float)i / folds, u1 = (float)(i + 1) / folds;
                float Z(float u) => z + 0.018f * MathF.Sin(u * MathF.PI * 5f) + 0.02f;
                var n = Vector3.Normalize(new Vector3(-(Z(u1) - Z(u0)) / (wide / folds), 0.05f, 1));
                float x0 = cx + (u0 - 0.5f) * wide, x1 = cx + (u1 - 0.5f) * wide;
                QPart(new(x0, top - tall, Z(u0)), new(x1, top - tall, Z(u1)), new(x1, top, Z(u1)), new(x0, top, Z(u0)), cloth, u0, u1, 0f, 1f, White, n);
            }
            Rod(new(cx - wide / 2 - 0.08f, top, z + 0.03f), new(cx + wide / 2 + 0.08f, top, z + 0.03f), 0.022f, 0.022f, 8, Enamel(Brass), White, true);
        }

        /// <summary>An iron bracket on the wall with a tray of three candles.</summary>
        private void Bracket(float x)
        {
            var iron = Enamel(Hue(52, 52, 60));
            Pillow(x - 0.05f, x + 0.05f, 1.5f, 1.9f, 0, 0.03f, 0.01f, iron, White);
            Bar(new Vector3[] { new(x, 1.55f, 0.03f), new(x, 1.52f, 0.14f), new(x, 1.62f, 0.24f), new(x, 1.76f, 0.25f) }, 0.014f, iron);
            Round(x, 0.25f, new[] { (0.02f, 1.75f), (0.13f, 1.78f), (0.14f, 1.8f), (0f, 1.79f) }, 14, iron, White);
            foreach (var (dx, dz, tall) in new[] { (0f, 0.04f, 0.17f), (-0.07f, -0.03f, 0.12f), (0.07f, -0.03f, 0.1f) }) Candle(x + dx, 1.79f, 0.25f + dz, tall);
        }

        /// <summary>A stub of wax and its flame.</summary>
        private void Candle(float x, float y, float z, float tall)
        {
            Round(x, z, new[] { (0.024f, y), (0.022f, y + tall), (0f, y + tall) }, 8, Enamel(Hue(244, 236, 214)), White);
            Round(x, z, new[] { (0.004f, y + tall), (0.018f, y + tall + 0.03f), (0.012f, y + tall + 0.06f), (0f, y + tall + 0.1f) }, 7, FlameArt(), White);
        }

        private Art FlameArt() => Lay("keep.flame", 8, 32, (_, y) => { var c = y < 14 ? Hue(255, 176, 72) : Hue(255, 236, 168); return new Color(c.R, c.G, c.B, ArtSheet.PublicLight); });

        /// <summary>Black beams under boards, and a cartwheel of iron with eight candles on its chain.</summary>
        private void KeepCeiling()
        {
            float hw = w / 2f, hd = d / 2f;
            var board = Grain(Hue(84, 58, 40)); var beam = Grain(Hue(58, 40, 30)); var iron = Enamel(Hue(48, 48, 56));
            for (float x = -hw; x < hw - 0.01f; x += 1f)
                QPart(new(x, WallTop, -hd), new(MathF.Min(hw, x + 1f), WallTop, -hd), new(MathF.Min(hw, x + 1f), WallTop, hd), new(x, WallTop, hd), board, 0, 1, 0, 1, White, new Vector3(0f, 0.6f, 0.8f));
            int n = Math.Max(2, (int)(w / 1.9f));
            for (int i = 0; i <= n; i++) { float x = -hw + 0.13f + i * (w - 0.26f) / n; Pillow(x - 0.11f, x + 0.11f, WallTop - 0.26f, WallTop, -hd, hd, 0.02f, beam, White); }
            Pillow(-hw, hw, WallTop - 0.5f, WallTop - 0.2f, -0.17f, 0.17f, 0.03f, beam, White);
            foreach (float cx in w > 9 ? new[] { -w * 0.25f, w * 0.25f } : new[] { 0f })
            {
                const float y = WallTop - 1.02f, r = 0.62f;
                Bar(new Vector3[] { new(cx, WallTop - 0.4f, 0), new(cx, y + 0.42f, 0) }, 0.014f, iron);
                Hoop(new(cx, y, 0), r, Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2), 0.03f, iron);
                for (int i = 0; i < 8; i++)
                {
                    float a = MathF.Tau * i / 8;
                    var p = new Vector3(cx + MathF.Sin(a) * r, y, MathF.Cos(a) * r);
                    if (i % 2 == 0) { Bar(new Vector3[] { new(cx, y + 0.42f, 0), p }, 0.009f, iron); Rod(p, new(cx, y, 0), 0.016f, 0.016f, 5, iron, White); }
                    Candle(p.X, y + 0.02f, p.Z, 0.13f);
                }
            }
        }

        /// <summary>A round clock of the keep's: brass, its hours all there and its hands taken off.</summary>
        private void HandlessClock(float cx, float cy, float r, float z)
        {
            var face = new Mason(kit, 1, 1, 1);
            face.Round(0, 0, new[] { (r * 1.1f, 0f), (r * 1.18f, 0.03f), (r * 1.12f, 0.06f), (r, 0.065f), (r * 0.98f, 0.045f) }, 28, Enamel(Brass), White, 7);
            face.Disc(0, 0, r * 0.99f, 0.046f, 28, ClockFace(true, hands: false), White);
            Mesh.Append(face.Mesh, Matrix4x4.CreateRotationX(MathF.PI / 2) * Matrix4x4.CreateTranslation(cx, cy, z));
        }

        private Art SunCloth() => Lay("keep.sun", 128, 240, (x, y) =>
        {
            float fx = x - 63.5f, fy = y - 96f, q = MathF.Sqrt(fx * fx + fy * fy), a = MathF.Atan2(fy, fx);
            var cloth = Hue(244, 240, 228); var gold = Hue(214, 166, 62); var deep = Hue(166, 118, 40);
            int e = Math.Min(x, 127 - x);
            if (y > 222) return x % 8 < 5 ? gold : new Color((byte)0, (byte)0, (byte)0, (byte)0);
            float ray = 26f + 24f * MathF.Max(0f, MathF.Cos(a * 16f)) * (0.72f + 0.28f * MathF.Cos(a * 8f));
            var c = e is > 5 and < 10 || y is > 6 and < 11 or > 206 and < 212 ? gold : q < 17 ? q > 14 ? deep : gold : q is > 20 and < 23 ? gold : q > 25 && q < ray ? gold : cloth;
            return Tint(c, ((x / 2) + (y / 2)) % 2 == 0 ? 1.01f : 0.95f);
        });

        /// <summary>Four metres of the keep's wall: dressed blocks in courses of their own heights, worn at the arrises, darker with smoke toward the beams.</summary>
        private Art KeepStone()
        {
            const int wide = 4 * 96; int high = (int)(WallTop * 96) / 4 * 4;
            return Lay("keep.wall", wide, high, (x, y) => StoneAt(x, y, wide, 34, 301, 1.02f - 0.2f * MathF.Max(0f, 1f - y / 90f)));
        }

        /// <summary>A course of stones at a texel: joints, a lit upper arris, a tone to each block and the grain of the rock.</summary>
        private static Color StoneAt(int x, int y, int wide, int course, uint seed, float light)
        {
            int row = y / course, iy = y % course;
            // (each course has blocks of one to one and a half courses' length, stepped by its own number)
            int blocks = wide / (course * (row % 3 == 1 ? 3 : 2)), len = wide / Math.Max(1, blocks), off = (int)(Dice(row, 1, seed) * len);
            int col = (x + off) % wide / len, ix = (x + off) % wide % len;
            float joint = MathF.Min(MathF.Min(ix, len - 1 - ix), MathF.Min(iy, course - 1 - iy)) - 1.6f * Haze(x, y, 7, 55, 55, seed + 1);
            var tone = PixelCanvas.Mix(Hue(150, 143, 128), Hue(176, 164, 140), Dice(col, row, seed + 2));
            float f = light * (0.9f + 0.16f * Haze(x, y, 11, 35, 33, seed + 3) + 0.08f * (Haze(x, y, 3, 128, 120, seed + 4) - 0.5f));
            if (joint < 0.9f) return Tint(Hue(116, 108, 94), f);
            if (iy < 5 || ix < 4) f *= 1.07f; else if (iy > course - 6) f *= 0.9f;
            return Tint(tone, f);
        }

        /// <summary>Four metres square of flagstones, large and worn, no two alike.</summary>
        private Art KeepFlags() => Lay("keep.flags", 4 * Fine, 4 * Fine, (x, y) => Tint(StoneAt(x, y, 4 * Fine, 64, 331, 0.98f), 1.02f));

        // ---------------------------------------------------------------- the roof

        /// <summary>The battlements on the west, the north and the east, the two back turrets, cressets on the corners and the canvas over the desk.</summary>
        public void RoofEdge()
        {
            float hw = w / 2f, hd = d / 2f;
            var stone = CastleTone();
            const float wall = 0.78f, thick = 0.5f, tooth = 0.72f;
            void Run(Vector3 a, Vector3 b, Vector3 inward)
            {
                var way = Vector3.Normalize(b - a); float len = Vector3.Distance(a, b);
                var o = -inward * thick;
                float turn = MathF.Atan2(inward.X, inward.Z);
                var part = new Mason(kit, len, thick, wall);
                for (float x = -len / 2; x < len / 2 - 0.01f; x += 4f)
                {
                    float run = MathF.Min(4f, len / 2 - x);
                    part.QPart(new(x, 0, 0), new(x + run, 0, 0), new(x + run, wall, 0), new(x, wall, 0), KeepStone(), 0, run / 4f, 1 - wall / WallTop, 1, White, Vector3.UnitZ);
                }
                part.Pillow(-len / 2, len / 2, wall - 0.03f, wall + 0.07f, -thick - 0.05f, 0.06f, 0.03f, stone, White);
                int n = Math.Max(2, (int)MathF.Round(len / 1.35f));
                for (int i = 0; i < n; i++)
                {
                    float x = -len / 2 + len * (i + 0.5f) / n;
                    part.Pillow(x - 0.37f, x + 0.37f, wall + 0.05f, wall + tooth, -thick, 0.02f, 0.03f, ToothArt(), White);
                    part.Pillow(x - 0.42f, x + 0.42f, wall + tooth - 0.02f, wall + tooth + 0.09f, -thick - 0.05f, 0.07f, 0.035f, stone, White);
                }
                Mesh.Append(part.Mesh, Matrix4x4.CreateRotationY(turn) * Matrix4x4.CreateTranslation((a + b) / 2f));
            }
            Run(new(-hw, 0, -hd), new(hw, 0, -hd), Vector3.UnitZ);
            Run(new(-hw, 0, -hd), new(-hw, 0, hd), Vector3.UnitX);
            Run(new(hw, 0, -hd), new(hw, 0, hd), -Vector3.UnitX);
            foreach (float s in new[] { -1f, 1f })
            {
                float x = s * (hw + 0.42f), z = -hd - 0.42f;
                Round(x, z, new[] { (1.0f, -0.6f), (1.0f, 2.35f), (1.16f, 2.5f), (1.16f, 2.78f), (1.0f, 2.8f) }, 20, KeepStone(), White, 5);
                Round(x, z, new[] { (1.28f, 2.76f), (0.72f, 3.9f), (0.04f, 5.2f) }, 20, TileArt(), White, 5);
                Orb(new(x, 5.26f, z), new(0.09f, 0.12f, 0.09f), 10, 8, Enamel(Brass), White);
            }
            // A cresset on the wall either side, its fire lit after dark
            foreach (float s in new[] { -1f, 1f }) Cresset(s * (hw + 0.24f), wall + tooth + 0.05f, hd * 0.3f);
            // The canvas over Zenovie's desk: four poles, a striped cloth sagging between them
            float x0 = -hw + 0.12f, x1 = -hw + 2.15f, z0 = hd - 2.75f, z1 = hd - 1.1f;
            var pole = Grain(Hue(112, 78, 52));
            foreach (float px in new[] { x0, x1 }) foreach (float pz in new[] { z0, z1 }) Rod(new(px, 0, pz), new(px, pz == z0 ? 2.1f : 1.86f, pz), 0.03f, 0.025f, 7, pole, White, true);
            const int cells = 6;
            Vector3 C(int i, int k) { float u = (float)i / cells, v = (float)k / cells; return new(x0 - 0.08f + (x1 - x0 + 0.16f) * u, 2.12f - 0.24f * v - 0.16f * MathF.Sin(u * MathF.PI) * MathF.Sin(v * MathF.PI), z0 - 0.08f + (z1 - z0 + 0.16f) * v); }
            for (int i = 0; i < cells; i++)
                for (int k = 0; k < cells; k++)
                {
                    var up = Vector3.Normalize(Vector3.Cross(C(i, k + 1) - C(i, k), C(i + 1, k) - C(i, k)));
                    QPart(C(i, k + 1), C(i + 1, k + 1), C(i + 1, k), C(i, k), CanvasArt(), (float)i / cells, (i + 1f) / cells, (float)k / cells, (k + 1f) / cells, White, up);
                }
        }

        private Art ToothArt() => Lay("keep.tooth", 96, 96, (x, y) => StoneAt(x, y, 96, 32, 351, 1.03f));
        private Art CanvasArt() => Lay("keep.canvas", 128, 128, (x, y) => Tint(x / 16 % 2 == 0 ? Hue(244, 238, 220) : Hue(222, 178, 84), ((x / 2) + (y / 2)) % 2 == 0 ? 1.01f : 0.95f));

        /// <summary>An iron basket of coals: four bars, a rim and tongues of fire, lit as lamps are.</summary>
        private void Cresset(float x, float y, float z, float size = 1f)
        {
            var iron = Enamel(Hue(48, 48, 56));
            Rod(new(x, y - 0.1f, z), new(x, y + 0.34f * size, z), 0.035f * size, 0.035f * size, 6, iron, White);
            for (int i = 0; i < 6; i++)
            {
                float a = MathF.Tau * i / 6, c = MathF.Sin(a), s = MathF.Cos(a);
                Bar(new Vector3[] { new(x + c * 0.05f * size, y + 0.32f * size, z + s * 0.05f * size), new(x + c * 0.2f * size, y + 0.42f * size, z + s * 0.2f * size), new(x + c * 0.24f * size, y + 0.68f * size, z + s * 0.24f * size) }, 0.014f * size, iron);
            }
            Hoop(new(x, y + 0.62f * size, z), 0.235f * size, Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2), 0.016f * size, iron);
            Orb(new(x, y + 0.48f * size, z), new Vector3(0.18f, 0.1f, 0.18f) * size, 10, 6, Enamel(Hue(58, 44, 40)), White);
            foreach (var (dx, dz, r, tall) in new[] { (0f, 0f, 0.13f, 0.62f), (0.08f, 0.04f, 0.09f, 0.42f), (-0.08f, 0.03f, 0.08f, 0.46f), (0.01f, -0.09f, 0.08f, 0.38f) })
                Round(x + dx * size, z + dz * size, new[] { (r * 0.7f * size, y + 0.5f * size), (r * size, y + (0.5f + tall * 0.3f) * size), (r * 0.55f * size, y + (0.5f + tall * 0.65f) * size), (0f, y + (0.5f + tall) * size) }, 9, FlameArt(), White);
        }

        /// <summary>A cresset on a bracket out of a wall at <paramref name="wall"/>, the wall facing the way of <paramref name="side"/> (+z or −z).</summary>
        private void WallCresset(float x, float y, float wall, float side)
        {
            var iron = Enamel(Hue(48, 48, 56));
            float z = wall + side * 0.42f;
            Bar(new Vector3[] { new(x, y - 0.35f, wall), new(x, y - 0.2f, wall + side * 0.2f), new(x, y + 0.2f, z) }, 0.03f, iron);
            Pillow(x - 0.09f, x + 0.09f, y - 0.5f, y + 0.1f, wall - 0.03f, wall + 0.03f, 0.012f, iron, White);
            Cresset(x, y, z, 1.35f);
        }

        // ---------------------------------------------------------------- the crag

        /// <summary>
        /// A face of the raven's crag (style guide, "The castle on the raven's crag"): the rock split down its joints into
        /// leaning prisms of five and six sides, two deep, broken off at their own heights on slanted tops, with the stumps of
        /// those that have fallen at the foot. It is laid on the land's own rock and is no way up it.
        /// </summary>
        public void CragFace(int seed)
        {
            var luck = new Rolls(seed);
            var rock = CragArt();
            foreach (var (row, tall, out_) in new[] { (0, 1f, 0.12f), (1, 0.66f, 0.5f), (2, 0.2f, 0.86f) })
            {
                float x = -w / 2f + luck.In(0f, 0.6f);
                while (x < w / 2f)
                {
                    float r = luck.In(0.62f, 1.25f) * (row == 2 ? 0.7f : 1f);
                    // (toward either end the face dies into the land, and here and there it has fallen away)
                    float end = MathF.Min(1f, 0.35f + 1.6f * MathF.Min(x + w / 2f, w / 2f - x) / (w * 0.5f));
                    float top = h * tall * luck.In(0.72f, 1f) * end;
                    if (luck.Next() > (row == 0 ? 0.04f : row == 1 ? 0.24f : 0.5f))
                        Prism(new(x, 0, -d / 2f + d * out_ + luck.In(-0.25f, 0.25f)), r, top, ref luck, rock);
                    x += r * luck.In(1.15f, 1.5f);
                }
            }
        }

        // One prism of jointed rock: its own sides, a lean of its own, a slanted top, a shoulder part of the way up
        private void Prism(Vector3 foot, float r, float top, ref Rolls luck, Art art)
        {
            int sides = luck.Next() < 0.5f ? 5 : 6;
            var ring = new Vector2[sides];
            float turn = luck.In(0f, MathF.Tau);
            for (int i = 0; i < sides; i++) { float a = turn + MathF.Tau * (i + luck.In(-0.22f, 0.22f)) / sides; ring[i] = new Vector2(MathF.Sin(a), MathF.Cos(a)) * r * luck.In(0.86f, 1.08f); }
            var lean = new Vector2(luck.In(-0.035f, 0.035f), luck.In(-0.06f, 0.0f));
            var slant = new Vector2(luck.In(-0.32f, 0.32f), luck.In(-0.1f, 0.38f));
            float u0 = luck.In(0f, 0.6f), shade = luck.In(0.93f, 1.05f);
            var tint = Tint(Hue(240, 240, 240), shade);
            Vector3 P(int i, float y, float wide) { var q = ring[i % sides] * wide; return foot + new Vector3(q.X + lean.X * y, y, q.Y + lean.Y * y); }
            float Head(int i) { var q = ring[i % sides]; return top - Vector2.Dot(q, slant); }
            float shoulder = top * luck.In(0.35f, 0.7f), step = luck.In(0.86f, 0.97f);
            for (int i = 0; i < sides; i++)
            {
                void Side(Vector3 bl, Vector3 br, Vector3 tr, Vector3 tl)
                {
                    var n = Vector3.Normalize(Vector3.Cross(br - bl, tl - bl));
                    float wide = Vector3.Distance(bl, br) / 5f, v0 = 1f - MathF.Min(0.98f, tl.Y / 9f), v1 = 1f - bl.Y / 9f;
                    QPart(bl, br, tr, tl, art, u0, MathF.Min(1f, u0 + wide), MathF.Max(0f, v0), v1, tint, n);
                }
                Side(P(i, 0, 1.04f), P(i + 1, 0, 1.04f), P(i + 1, shoulder, 1f), P(i, shoulder, 1f));
                Side(P(i, shoulder, step), P(i + 1, shoulder, step), P(i + 1, Head(i + 1), step * 0.96f), P(i, Head(i), step * 0.96f));
                // The shoulder's ledge and the top's fan
                Q(P(i, shoulder, 1f), P(i + 1, shoulder, 1f), P(i + 1, shoulder, step), P(i, shoulder, step), art, tint, Vector3.UnitY);
                var up = Vector3.Normalize(new Vector3(slant.X, 1, slant.Y));
                var uv = new Vector2(art.X + art.Width * 0.5f, art.Y + art.Height * 0.4f); var du = new Vector2(art.Width * 0.09f, art.Height * 0.09f);
                Vector2 T(int k) => uv + ring[k % sides] / r * du;
                Mesh.Tri(foot + new Vector3(lean.X * top, top, lean.Y * top), P(i, Head(i), step * 0.96f), P(i + 1, Head(i + 1), step * 0.96f), uv, T(i), T(i + 1), up, up, up, tint, tint, tint);
            }
        }

        private Art CragArt() => Lay("crag.rock", 256, 256, (x, y) =>
        {
            float bed = Haze(x * 0.25f, y + 5f * Haze(x, y, 30, 9, 9, 401), 7, 10, 38, 402), grain = Haze(x, y, 4, 64, 64, 403), crack = MathF.Abs(Haze(x, y, 26, 10, 10, 404) - 0.5f);
            var c = PixelCanvas.Mix(Hue(136, 129, 124), Hue(176, 167, 154), bed);
            c = PixelCanvas.Mix(c, Hue(150, 124, 98), 0.4f * Smooth(0.6f, 0.85f, Haze(x, y, 44, 6, 6, 405)));
            return Tint(c, (0.88f + 0.2f * grain) * (crack < 0.006f ? 0.84f : 1f));
        });

        /// <summary>What lies past the battlements: the terrace far under the wall with its road and its stone faces, woods, and two walls of mountains.</summary>
        public void LandBelowTheRoof()
        {
            const float wide = 78f;
            var grass = Lay("keep.land", 512, 512, (x, y) =>
            {
                float wood = Haze(x, y, 38, 13, 13, 371) * 0.7f + Haze(x, y, 11, 46, 46, 372) * 0.3f, road = MathF.Abs(x - 256 - 46 * MathF.Sin(y * 0.014f) - (y - 256) * 0.2f);
                if (road < 5f) return Hue(196, 180, 146);
                if (wood > 0.58f) return Tint(Hue(58, 98, 58), 0.86f + 0.4f * Haze(x, y, 4, 128, 128, 373));
                return Tint(PixelCanvas.Mix(Hue(116, 152, 78), Hue(150, 166, 92), Haze(x, y, 22, 23, 23, 374)), 0.95f + 0.1f * Haze(x, y, 5, 102, 102, 375));
            });
            Q(new(-wide, -LandBelow, 6), new(wide, -LandBelow, 6), new(wide, -LandBelow, -MountainsAt), new(-wide, -LandBelow, -MountainsAt), grass, White, Vector3.UnitY);
            // The stone faces along the terrace's edge, as they are seen from up here: seven grey heads
            var rock = Enamel(Hue(168, 160, 146));
            foreach (var (x, z, tall) in new[] { (20f, -30f, 7f), (28f, -36f, 5f), (36f, -33f, 6f), (45f, -42f, 5f), (-14f, -48f, 6f), (-26f, -44f, 5f), (8f, -56f, 6f) })
            {
                Orb(new(x, -LandBelow + tall * 0.55f, z), new(tall * 0.24f, tall * 0.5f, tall * 0.22f), 12, 9, rock, White);
                Orb(new(x, -LandBelow + tall * 0.5f, z + tall * 0.2f), new(tall * 0.05f, tall * 0.14f, tall * 0.08f), 8, 6, rock, White);
            }
            Range(MountainsAt * 0.86f, 13f, 391, Hue(112, 128, 108), Hue(148, 146, 134), "near");
            Range(MountainsAt, 24f, 392, Hue(140, 152, 164), Hue(188, 194, 200), "far");
        }

        // A wall of mountains round the north: a sheet on an arc whose top is their skyline, creased by its own noise
        private void Range(float away, float tall, uint seed, Color foot, Color head, string key)
        {
            const int steps = 180; const float reach = 1.3f; // radians either side of north
            var art = Lay("keep.range." + key, 1024, 160, (x, y) =>
            {
                float up = 1f - y / 159f, crease = Haze(x + y * 0.7f, y * 0.5f, 17, 64, 9, seed + 3) * 0.7f + Haze(x + y * 0.8f, y * 0.5f, 6, 180, 26, seed + 4) * 0.3f;
                return Tint(PixelCanvas.Mix(foot, head, Math.Clamp(up * 1.3f, 0f, 1f)), 0.8f + 0.34f * crease);
            });
            float Ridge(int i)
            {
                float x = i * 1024f / steps;
                return 0.16f + 0.84f * (0.5f * Haze(x, 0, 90, 12, 1, seed) + 0.32f * Haze(x, 0, 34, 31, 1, seed + 1) + 0.18f * Haze(x, 0, 11, 94, 1, seed + 2));
            }
            Vector3 P(int i, float up) { float a = -reach + 2 * reach * i / steps; return new(MathF.Sin(a) * away, -LandBelow + (tall + LandBelow) * up, -MathF.Cos(a) * away); }
            for (int i = 0; i < steps; i++)
            {
                float r0 = Ridge(i), r1 = Ridge(i + 1);
                // A slope that falls to the east is in the light's shade (its lean taken over a few steps, or every step is a pleat)
                Vector3 N(int k) => Vector3.Normalize(new Vector3((Ridge(k - 5) - Ridge(k + 5)) * 1.6f, 0.6f, 0.6f));
                Vector3 n = N(i), n1 = N(i + 1);
                Vector2 T(int k, float up) => new(art.X + 0.5f + (art.Width - 1) * k / (float)steps, art.Y + 0.5f + (art.Height - 1) * (1f - up));
                Mesh.Tri(P(i, 0), P(i + 1, 0), P(i + 1, r1), T(i, 0), T(i + 1, 0), T(i + 1, r1), n, n1, n1, White, White, White);
                Mesh.Tri(P(i, 0), P(i + 1, r1), P(i, r0), T(i, 0), T(i + 1, r1), T(i, r0), n, n1, n, White, White, White);
            }
        }

        // ---------------------------------------------------------------- the Stilling machine

        /// <summary>A ring of round bar about a point, turned by <paramref name="turn"/> from lying in the x-y plane; all of it, or from one angle to another.</summary>
        private void Hoop(Vector3 at, float radius, Quaternion turn, float thick, Art art, float from = 0f, float to = MathF.Tau)
        {
            int n = Math.Max(3, (int)(40 * (to - from) / MathF.Tau));
            var points = new Vector3[n + 1];
            for (int i = 0; i <= n; i++) { float a = from + (to - from) * i / n; points[i] = at + Vector3.Transform(new Vector3(MathF.Cos(a), MathF.Sin(a), 0) * radius, turn); }
            // (a closed ring's two ends meet: the frame there is turned the same way by going one point past)
            Bar(points, thick, art);
        }

        // A round mirror on a ring, facing out along the way it stands
        private void MirrorOn(Vector3 at, Vector3 facing, float r)
        {
            var back = Enamel(Brass); var glass = Lay("keep.mirror", 32, 32, (x, y) => { float t = (x + y) / 62f; var c = PixelCanvas.Mix(Mirror, White, MathF.Max(0f, 1f - MathF.Abs(t - 0.4f) * 5f)); return c; });
            facing = Vector3.Normalize(facing);
            Rod(at - facing * 0.03f, at + facing * 0.02f, r, r, 14, back, White, true);
            Rod(at + facing * 0.02f, at + facing * 0.03f, r * 0.86f, r * 0.84f, 14, glass, White, true);
        }

        /// <summary>
        /// The orrery on its dais (style guide, "The Raven's Keep"): two brass standards with their gears, four rings one
        /// within another, each hung with mirrors and wide enough for a horse to stand inside, and a gilt sun held at the
        /// top of its noon. Broken, the outer ring stands cracked open, the others lie sprung over the dais among their
        /// mirrors, and the sun has come down.
        /// </summary>
        public void Orrery(bool broken)
        {
            var brass = Enamel(Brass); var deep = Enamel(BrassDeep); var pale = Enamel(BrassPale); var stone = CastleTone(); var iron = Enamel(Hue(58, 58, 66));
            // The dais: two steps of stone, a brass rim with the hours let into it
            Round(0, 0, new[] { (1.62f, 0f), (1.62f, 0.09f), (1.5f, 0.1f), (1.48f, 0.19f), (0f, 0.19f) }, 40, stone, White, 10);
            Hoop(new(0, 0.2f, 0), 1.42f, Quaternion.CreateFromAxisAngle(Vector3.UnitX, MathF.PI / 2), 0.03f, brass);
            for (int i = 0; i < 12; i++) { float a = MathF.Tau * i / 12; Rod(new(MathF.Sin(a) * 1.2f, 0.195f, MathF.Cos(a) * 1.2f), new(MathF.Sin(a) * 1.36f, 0.195f, MathF.Cos(a) * 1.36f), i % 3 == 0 ? 0.034f : 0.02f, i % 3 == 0 ? 0.034f : 0.02f, 6, deep, White, true); }
            const float hub = 1.78f;
            // The standards, west and east, each with its train of gears
            foreach (float s in new[] { -1f, 1f })
            {
                float x = s * 1.62f;
                Pillow(x - 0.2f, x + 0.2f, 0, 0.34f, -0.26f, 0.26f, 0.04f, deep, White);
                Limb(new[] { (new Vector3(x, 0.3f, 0), 0.11f), (new Vector3(x + s * 0.05f, 0.95f, 0), 0.08f), (new Vector3(x, hub, 0), 0.1f) }, 12, brass, White);
                foreach (var (y, z, r, teeth) in new[] { (0.62f, 0.2f, 0.24f, 14), (1.02f, 0.24f, 0.17f, 10), (1.32f, 0.2f, 0.13f, 8) }) Gear(new(x - s * 0.02f, y, z), r, teeth, broken && r < 0.15f ? iron : pale);
                Orb(new(x, hub, 0), new(0.15f, 0.15f, 0.15f), 14, 10, pale, White);
            }
            Quaternion Tilt(float x, float y, float z) => Quaternion.CreateFromYawPitchRoll(y, x, z);
            void Mirrors(Vector3 at, float r, Quaternion q, int count, float size, float first = 0.3f)
            {
                for (int i = 0; i < count; i++)
                {
                    float a = first + MathF.Tau * i / count;
                    var on = Vector3.Transform(new Vector3(MathF.Cos(a), MathF.Sin(a), 0), q);
                    MirrorOn(at + on * r, Vector3.Normalize(on + Vector3.UnitY * 0.4f + Vector3.UnitZ * 0.5f), size);
                }
            }
            var middle = new Vector3(0, hub, 0);
            if (!broken)
            {
                var outer = Tilt(0.16f, 0f, 0f);
                Hoop(middle, 1.56f, outer, 0.055f, brass); Hoop(middle, 1.47f, outer, 0.018f, deep); Mirrors(middle, 1.56f, outer, 10, 0.17f);
                var second = Tilt(0.2f, 0.95f, 0.1f); Hoop(middle, 1.4f, second, 0.045f, pale); Mirrors(middle, 1.4f, second, 7, 0.14f, 0.7f);
                var third = Tilt(0.1f, -0.9f, -0.2f); Hoop(middle, 1.28f, third, 0.04f, brass); Mirrors(middle, 1.28f, third, 6, 0.12f, 0.1f);
                var level = Tilt(MathF.PI / 2 - 0.3f, 0.2f, 0f); Hoop(middle, 1.5f, level, 0.04f, deep); Mirrors(middle, 1.5f, level, 8, 0.12f, 0.2f);
                // The sun at the top of its noon, held by an arm from the outer ring
                Rod(middle + new Vector3(0, 1.5f, 0.26f), middle + new Vector3(0, 1.98f, 0.34f), 0.03f, 0.022f, 7, deep, White);
                SunBall(middle + new Vector3(0, 2.16f, 0.36f), 0.24f, lit: true);
            }
            else
            {
                // The outer ring cracked open at its head
                var outer = Tilt(0.1f, 0.12f, 0.1f);
                Hoop(middle, 1.56f, outer, 0.055f, brass, MathF.PI * 0.62f, MathF.PI * 2.3f); Mirrors(middle, 1.56f, outer, 4, 0.17f, 2.4f);
                // One hung askew from the east standard, two sprung flat over the dais
                Hoop(new(0.55f, 0.92f, -0.35f), 1.3f, Tilt(1.12f, 0.3f, 0.5f), 0.045f, pale, 0.4f, MathF.PI * 1.7f);
                Hoop(new(-0.35f, 0.27f, 0.5f), 1.2f, Tilt(MathF.PI / 2 - 0.05f, 0f, 0f), 0.04f, brass, 0.9f, MathF.PI * 1.9f);
                Hoop(new(0.3f, 0.3f, 0.2f), 1.36f, Tilt(MathF.PI / 2 + 0.07f, 0f, 0f), 0.04f, deep, 2.2f, MathF.PI * 2.5f);
                foreach (var (x, z, r) in new[] { (-1.0f, 0.9f, 0.16f), (0.9f, 1.15f, 0.14f), (0.2f, 0.75f, 0.12f), (-0.4f, 1.3f, 0.13f), (1.25f, 0.4f, 0.12f), (-1.3f, 0.1f, 0.14f) })
                    MirrorOn(new(x, 0.23f, z), new Vector3(x * 0.2f, 1f, 0.15f), r);
                SunBall(new(-0.75f, 0.36f, -0.4f), 0.24f, lit: false);
                // Grigore's apron, folded over the wreck
                Pillow(0.36f, 0.86f, 0.32f, 0.4f, 0.66f, 1.0f, 0.03f, Weave(Hue(122, 82, 50)), White);
            }
        }

        // A gilt ball with twelve rays, alight while it is held at noon
        private void SunBall(Vector3 at, float r, bool lit)
        {
            var gold = lit ? GlowEnamel(Hue(255, 214, 110)) : Enamel(Hue(196, 150, 66));
            Orb(at, new(r, r, r), 18, 12, gold, White);
            for (int i = 0; i < 12; i++)
            {
                float a = MathF.Tau * i / 12, reach = i % 2 == 0 ? 1.75f : 1.42f; var on = new Vector3(MathF.Cos(a), MathF.Sin(a), 0);
                Rod(at + on * r * 0.94f, at + on * r * reach, 0.045f, 0.004f, 5, gold, White);
            }
        }

        // A toothed wheel standing in the x-y plane
        private void Gear(Vector3 at, float r, int teeth, Art art)
        {
            Rod(at - Vector3.UnitZ * 0.035f, at + Vector3.UnitZ * 0.035f, r, r, 20, art, White, true);
            Rod(at + Vector3.UnitZ * 0.03f, at + Vector3.UnitZ * 0.07f, r * 0.3f, r * 0.26f, 10, Enamel(BrassDeep), White, true);
            for (int i = 0; i < teeth; i++)
            {
                float a = MathF.Tau * i / teeth; var on = new Vector3(MathF.Cos(a), MathF.Sin(a), 0);
                Rod(at + on * r * 0.95f, at + on * (r + 0.045f), 0.028f, 0.02f, 4, art, White, true);
            }
        }
    }
}
