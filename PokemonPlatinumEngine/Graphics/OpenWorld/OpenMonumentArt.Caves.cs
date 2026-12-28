using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What stands in Carpathia's two great caves (plan 46 · CP22, the second sitting; style guide, "Open world", "Monuments",
/// "The caves"): the salt mine's lanterns, rails, tub, crystals, the lift's shaft, the wheel's stand and the light hung
/// over the lake; its foundry's hearth and chains; and the ice cave's spires, curtains and columns. All ours. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>The kinds that stand in a cave: on their box's bottom, since the ground found under them from above is the hill's.</summary>
    internal static bool OfTheCaves(OpenMonumentKind kind) => kind is >= OpenMonumentKind.MineLantern and <= OpenMonumentKind.IceSpires;

    /// <summary>How far the light a thing of the caves throws on the floor round it reaches, in metres; nought for one that throws none.</summary>
    internal static float FloorLight(OpenMonumentKind kind) => kind switch
    {
        OpenMonumentKind.MineLantern => 4.2f,
        OpenMonumentKind.ForgeHearth => 5.5f,
        _ => 0f
    };

    private sealed partial class Mason
    {
        private static readonly Color MineOak = Hue(122, 90, 62), MineIron = Hue(88, 84, 88), SaltPale = Hue(206, 198, 196), SaltPink = Hue(214, 184, 178);

        /// <summary>Clear ice: streaks of pale and dark drawn down it, whiter toward the tip.</summary>
        private Art IceArt() => Lay("cave.ice", 96, 192, (x, y) =>
        {
            float streak = Haze(x, y * 0.16f, 7, 14, 5, 611), body = Haze(x, y, 26, 4, 8, 612);
            var c = PixelCanvas.Mix(Hue(112, 152, 188), Hue(170, 204, 226), Math.Clamp(streak * 0.8f + body * 0.35f, 0f, 1f));
            c = PixelCanvas.Mix(c, Hue(224, 240, 248), Math.Clamp((streak - 0.70f) * 3f, 0f, 0.85f) + 0.22f * (1f - y / 191f));
            return c;
        });

        /// <summary>A salt crystal's face: cloudy, a paler rim where it is broken.</summary>
        private Art SaltArt(Color tone) => Lay("cave.salt." + Hex(tone), 64, 64, (x, y) =>
        {
            int rim = Math.Min(Math.Min(x, 63 - x), Math.Min(y, 63 - y));
            return Tint(tone, 0.86f + 0.20f * Haze(x, y, 13, 5, 5, 621) + (rim < 3 ? 0.16f : 0f));
        });

        private Art EmberArt() => Lay("cave.ember", 96, 64, (x, y) =>
        {
            float hot = Haze(x, y, 8, 12, 8, 631);
            var c = PixelCanvas.Mix(Hue(196, 62, 30), Hue(255, 206, 104), Math.Clamp((hot - 0.30f) * 1.9f, 0f, 1f));
            return hot < 0.27f ? Hue(58, 44, 46) : new Color(c.R, c.G, c.B, ArtSheet.PublicLight);
        });

        /// <summary>A block turned and tilted about its middle, every face the art's.</summary>
        private void Lump(Vector3 at, Vector3 half, float yaw, float tilt, Art art, Color tint)
        {
            var turn = Matrix4x4.CreateRotationX(tilt) * Matrix4x4.CreateRotationZ(tilt * 0.6f) * Matrix4x4.CreateRotationY(yaw);
            Vector3 P(float x, float y, float z) => at + Vector3.TransformNormal(new Vector3(x, y, z) * half, turn);
            void Face(Vector3 n, Vector3 u, Vector3 v) =>
                Q(P(n.X - u.X - v.X, n.Y - u.Y - v.Y, n.Z - u.Z - v.Z), P(n.X + u.X - v.X, n.Y + u.Y - v.Y, n.Z + u.Z - v.Z),
                  P(n.X + u.X + v.X, n.Y + u.Y + v.Y, n.Z + u.Z + v.Z), P(n.X - u.X + v.X, n.Y - u.Y + v.Y, n.Z - u.Z + v.Z), art, tint, Vector3.TransformNormal(n, turn));
            Face(Vector3.UnitZ, Vector3.UnitX, Vector3.UnitY); Face(-Vector3.UnitZ, -Vector3.UnitX, Vector3.UnitY);
            Face(Vector3.UnitX, -Vector3.UnitZ, Vector3.UnitY); Face(-Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            Face(Vector3.UnitY, Vector3.UnitX, -Vector3.UnitZ);
        }

        private static float Roll(int seed, int k, uint salt) => Dice(seed * 97 + k, seed, salt);

        /// <summary>A miners' lantern on a post of oak in a foot of cut salt, an arm and a strut holding it out to the front.</summary>
        public void MineLantern()
        {
            Art oak = Grain(MineOak), iron = Enamel(MineIron);
            Pillow(-0.24f, 0.24f, -0.10f, 0.26f, -0.24f, 0.24f, 0.03f, SaltArt(SaltPale), White);
            Beam(new(0, 0.2f, 0), new(0, h, 0), 0.062f, oak, White);
            Beam(new(0, h - 0.18f, -0.08f), new(0, h - 0.18f, 0.52f), 0.042f, oak, White);
            Beam(new(0, h - 0.56f, 0.04f), new(0, h - 0.22f, 0.36f), 0.030f, oak, Dim(0.9f));
            float y = h - 0.62f;
            Rod(new(0, y + 0.26f, 0.44f), new(0, h - 0.18f, 0.44f), 0.012f, 0.012f, 5, iron, White);
            Round(0, 0.44f, new[] { (0.125f, y - 0.17f), (0.125f, y - 0.13f), (0.05f, y - 0.12f) }, 10, iron, White);
            Round(0, 0.44f, new[] { (0.085f, y - 0.13f), (0.105f, y), (0.085f, y + 0.13f) }, 10, GlowEnamel(Hue(255, 214, 138)), White);
            Round(0, 0.44f, new[] { (0.135f, y + 0.12f), (0.10f, y + 0.20f), (0.03f, y + 0.27f) }, 10, iron, White);
            for (int i = 0; i < 4; i++) { float a = MathF.PI / 2 * i + 0.4f; Rod(new(MathF.Sin(a) * 0.115f, y - 0.14f, 0.44f + MathF.Cos(a) * 0.115f), new(MathF.Sin(a) * 0.115f, y + 0.14f, 0.44f + MathF.Cos(a) * 0.115f), 0.009f, 0.009f, 4, iron, White); }
        }

        /// <summary>A narrow tramway along its box: sleepers sunk in the salt and two iron rails, low enough to walk over.</summary>
        public void MineRails()
        {
            Art oak = Grain(MineOak), iron = Enamel(Hue(120, 116, 118));
            float half = d / 2f, gauge = MathF.Min(0.42f, w / 2f - 0.12f);
            int n = Math.Max(2, (int)(d / 0.72f));
            for (int i = 0; i < n; i++) { float z = -half + d * (i + 0.5f) / n; Pillow(-gauge - 0.2f, gauge + 0.2f, -0.05f, 0.035f, z - 0.085f, z + 0.085f, 0.015f, oak, Dim(0.86f + 0.14f * Dice(i, 3, 641))); }
            foreach (float x in new[] { -gauge, gauge }) Pillow(x - 0.028f, x + 0.028f, 0.02f, 0.085f, -half, half, 0.012f, iron, White);
        }

        /// <summary>A tub on its rails, heaped with cut salt.</summary>
        public void MineTub()
        {
            Art iron = Enamel(MineIron), oak = Grain(MineOak); float hw = w / 2f - 0.12f, hd = d / 2f - 0.15f, rim = h * 0.62f;
            Pillow(-hw * 0.7f, hw * 0.7f, 0.26f, 0.36f, -hd * 0.9f, hd * 0.9f, 0.02f, oak, White);
            foreach (float s in new[] { -1f, 1f })
            {
                // Sides that lean out, in boards under an iron rim
                Q(new(s * hw * 0.72f, 0.34f, s * hd * 0.8f), new(s * hw * 0.72f, 0.34f, -s * hd * 0.8f), new(s * hw, rim, -s * hd), new(s * hw, rim, s * hd), oak, White, Vector3.Normalize(new(s, -0.3f, 0)));
                Q(new(-s * hw * 0.72f, 0.34f, s * hd * 0.8f), new(s * hw * 0.72f, 0.34f, s * hd * 0.8f), new(s * hw, rim, s * hd), new(-s * hw, rim, s * hd), oak, Dim(0.92f), Vector3.Normalize(new(0, -0.3f, s)));
                Pillow(s * hw - 0.04f, s * hw + 0.04f, rim - 0.05f, rim + 0.04f, -hd - 0.04f, hd + 0.04f, 0.02f, iron, White);
                Pillow(-hw, hw, rim - 0.05f, rim + 0.04f, s * hd - 0.04f, s * hd + 0.04f, 0.02f, iron, White);
                foreach (float z in new[] { -hd * 0.5f, hd * 0.5f }) Rod(new(s * 0.40f, 0.21f, z), new(s * 0.50f, 0.21f, z), 0.17f, 0.17f, 14, iron, White, true);
            }
            Orb(new(0, rim - 0.04f, 0), new(hw * 0.94f, h - rim, hd * 0.94f), 14, 8, SaltArt(SaltPale), White);
            for (int i = 0; i < 7; i++) Lump(new((Dice(i, 1, 651) - 0.5f) * hw * 1.2f, h - 0.16f - 0.1f * Dice(i, 2, 651), (Dice(i, 3, 651) - 0.5f) * hd * 1.2f), new(0.07f + 0.07f * Dice(i, 4, 651)), i * 1.3f, 0.5f, SaltArt(i % 3 == 0 ? SaltPink : SaltPale), White);
        }

        /// <summary>A cluster of salt crystals: cubes grown into one another, the tallest in the middle, some of them rose.</summary>
        public void SaltCrystals(int seed)
        {
            Art pale = SaltArt(SaltPale), pink = SaltArt(SaltPink); float reach = MathF.Min(w, d) / 2f;
            for (int i = 0; i < 19; i++)
            {
                float a = i * 2.4f + Roll(seed, i, 661) * 0.8f, r = i == 0 ? 0f : reach * (0.30f + 0.62f * Roll(seed, i, 662));
                float size = i == 0 ? h * 0.22f : h * (0.07f + 0.13f * Roll(seed, i, 663)) * (1.3f - r / reach * 0.6f);
                size = MathF.Min(size, reach - r * 0.6f);
                Lump(new(MathF.Sin(a) * r, size * (0.5f + 0.35f * Roll(seed, i, 664)), MathF.Cos(a) * r), new(size, size * (1.2f + 1.3f * (1f - r / reach)), size), a, 0.12f + 0.42f * Roll(seed, i, 665), Roll(seed, i, 666) < 0.28f ? pink : pale, Dim(0.92f + 0.08f * Roll(seed, i, 667)));
            }
        }

        /// <summary>The light over the salt lake: a ring of lamps and a smaller one under it, hung by chains from the roof at its box's top.</summary>
        public void SaltChandelier()
        {
            Art iron = Enamel(MineIron), glow = GlowEnamel(Hue(255, 226, 164)); float r = MathF.Min(w, d) / 2f - 0.2f;
            void Ring(float y, float q, int lamps)
            {
                const int n = 36;
                for (int i = 0; i < n; i++) { float a0 = MathF.Tau * i / n, a1 = MathF.Tau * (i + 1) / n; Rod(new(MathF.Sin(a0) * q, y, MathF.Cos(a0) * q), new(MathF.Sin(a1) * q, y, MathF.Cos(a1) * q), 0.055f, 0.055f, 6, iron, White); }
                for (int i = 0; i < lamps; i++)
                {
                    float a = MathF.Tau * i / lamps; var p = new Vector3(MathF.Sin(a) * q, y, MathF.Cos(a) * q);
                    Rod(p, p - new Vector3(0, 0.22f, 0), 0.016f, 0.016f, 5, iron, White);
                    Orb(p - new Vector3(0, 0.40f, 0), new(0.15f, 0.21f, 0.15f), 10, 7, glow, White);
                }
            }
            Ring(1.7f, r, 14); Ring(0.62f, r * 0.55f, 8);
            for (int i = 0; i < 6; i++)
            {
                float a = MathF.Tau * i / 6; var p = new Vector3(MathF.Sin(a) * r, 1.7f, MathF.Cos(a) * r);
                Rod(p, new(0, 5.2f, 0), 0.026f, 0.026f, 5, iron, White); Rod(p, new(p.X * 0.55f, 0.62f, p.Z * 0.55f), 0.018f, 0.018f, 5, iron, White);
            }
            Rod(new(0, 5.2f, 0), new(0, h, 0), 0.05f, 0.05f, 7, iron, White); Orb(new(0, 5.2f, 0), new(0.18f), 10, 6, iron, White);
        }

        /// <summary>The shaft of the mine's lift: four legs braced from the floor to the roof, guides for the cage, a landing halfway, a railing round its foot open to the front, and the winding wheel at its head.</summary>
        public void LiftShaft()
        {
            Art oak = Grain(MineOak), iron = Enamel(MineIron); float hw = w / 2f - 0.14f, hd = d / 2f - 0.14f, head = h - 0.9f;
            foreach (float x in new[] { -hw, hw }) foreach (float z in new[] { -hd, hd }) { Beam(new(x, -0.2f, z), new(x, h, z), 0.12f, oak, White); Pillow(x - 0.26f, x + 0.26f, -0.1f, 0.22f, z - 0.26f, z + 0.26f, 0.03f, SaltArt(SaltPale), White); }
            int floors = Math.Max(3, (int)(head / 2.9f)); float step = head / floors;
            for (int k = 1; k <= floors; k++)
            {
                float y = k * step, y0 = y - step;
                foreach (float z in new[] { -hd, hd }) Beam(new(-hw, y, z), new(hw, y, z), 0.075f, oak, White);
                foreach (float x in new[] { -hw, hw }) { Beam(new(x, y, -hd), new(x, y, hd), 0.075f, oak, White); Beam(new(x, y0, -hd), new(x, y, hd), 0.05f, oak, Dim(0.9f)); Beam(new(x, y0, hd), new(x, y, -hd), 0.05f, oak, Dim(0.9f)); }
                // (the front is braced from the second floor up: the cage is walked into under it)
                if (k > 1) { Beam(new(-hw, y0, hd), new(hw, y, hd), 0.05f, oak, Dim(0.9f)); }
                Beam(new(-hw, y0, -hd), new(hw, y, -hd), 0.05f, oak, Dim(0.9f)); Beam(new(hw, y0, -hd), new(-hw, y, -hd), 0.05f, oak, Dim(0.9f));
            }
            foreach (float x in new[] { -0.92f, 0.92f }) Beam(new(x, 0, 0), new(x, head, 0), 0.05f, iron, White);
            float r = MathF.Min(0.62f, hd * 0.6f);
            for (int i = 0; i < 24; i++) { float a0 = MathF.Tau * i / 24, a1 = MathF.Tau * (i + 1) / 24; Rod(new(0, head + MathF.Cos(a0) * r, MathF.Sin(a0) * r), new(0, head + MathF.Cos(a1) * r, MathF.Sin(a1) * r), 0.06f, 0.06f, 6, iron, White); if (i % 4 == 0) Rod(new(0, head, 0), new(0, head + MathF.Cos(a0) * r, MathF.Sin(a0) * r), 0.035f, 0.03f, 5, iron, White); }
            Rod(new(-hw, head, 0), new(hw, head, 0), 0.07f, 0.07f, 8, iron, White);
        }

        /// <summary>What the mine's wheel turns on: two leaning frames of oak and iron before and behind it, joined at the foot, their bearings at its axle.</summary>
        public void WheelStand()
        {
            Art oak = Grain(MineOak), iron = Enamel(MineIron); float hd = d / 2f - 0.2f, foot = w / 2f - 0.2f, axle = h - 0.35f;
            foreach (float s in new[] { -1f, 1f })
            {
                foreach (float x in new[] { -1f, 1f }) { Beam(new(x * foot, 0, s * hd), new(x * 0.18f, axle, s * (hd - 0.12f)), 0.15f, oak, White, 0.10f); Pillow(x * foot - 0.4f, x * foot + 0.4f, -0.1f, 0.3f, s * hd - 0.32f, s * hd + 0.32f, 0.04f, SaltArt(SaltPale), White); }
                foreach (float t in new[] { 0.28f, 0.60f }) { float x = foot + (0.18f - foot) * t; Beam(new(-x, axle * t, s * hd), new(x, axle * t, s * hd), 0.075f, oak, White); }
                Rod(new(0, axle, s * (hd - 0.32f)), new(0, axle, s * (hd + 0.14f)), 0.24f, 0.24f, 14, iron, White, true);
            }
            foreach (float x in new[] { -foot, foot }) Beam(new(x, 0.42f, -hd), new(x, 0.42f, hd), 0.08f, oak, White);
            // The steps up to the lowest car
            for (int i = 0; i < 3; i++) Pillow(-0.8f, 0.8f, 0f, 0.12f + i * 0.12f, hd - 0.1f - (i + 1) * 0.24f, hd - 0.1f - i * 0.24f, 0.02f, oak, White);
        }

        /// <summary>The Stillers' forge: a hearth of blackened stone with its embers alight under an iron hood and a pipe to the roof, a bellows beside it, and an anvil before it with a link still on it.</summary>
        public void ForgeHearth()
        {
            Art stone = Slab(Hue(92, 84, 84)), iron = Enamel(Hue(66, 64, 72)), oak = Grain(Hue(96, 68, 48)), ember = EmberArt(); float hw = w / 2f - 0.1f, back = -d / 2f + 0.1f, front = back + MathF.Min(1.7f, d * 0.5f);
            Pillow(-hw, hw, -0.1f, 0.78f, back, front, 0.05f, stone, White);
            Pillow(-hw * 0.72f, hw * 0.72f, 0.74f, 0.80f, back + 0.3f, front - 0.22f, 0.02f, ember, White);
            foreach (float s in new[] { -1f, 1f }) Pillow(s * hw - (s > 0 ? 0.26f : 0f), s * hw + (s > 0 ? 0f : 0.26f), 0.7f, 1.12f, back, front, 0.04f, stone, Dim(0.94f));
            // The hood, leaning back to its pipe
            float y0 = 1.95f, y1 = 2.75f, mid = (back + front) / 2f;
            Vector3 A(float x, float z, float y) => new(x, y, z);
            float hz = (front - back) / 2f;
            foreach (float s in new[] { -1f, 1f })
            {
                Q(A(-s * hw, mid + s * hz, y0), A(s * hw, mid + s * hz, y0), A(s * 0.3f, mid + s * 0.3f, y1), A(-s * 0.3f, mid + s * 0.3f, y1), iron, White, Vector3.Normalize(new(0, 0.6f, s)));
                Q(A(s * hw, mid + s * hz, y0), A(s * hw, mid - s * hz, y0), A(s * 0.3f, mid - s * 0.3f, y1), A(s * 0.3f, mid + s * 0.3f, y1), iron, Dim(0.9f), Vector3.Normalize(new(s, 0.6f, 0)));
                Beam(new(s * (hw - 0.08f), 1.1f, front - 0.08f), new(s * (hw - 0.08f), y0, front - 0.08f), 0.045f, iron, White);
            }
            Rod(new(0, y1 - 0.05f, mid), new(0, h, mid), 0.24f, 0.24f, 12, iron, White);
            // The anvil on its stump, a glowing link across it, and a hammer left on its head
            float az = front + 1.05f;
            Rod(new(0, 0, az), new(0, 0.46f, az), 0.30f, 0.27f, 12, oak, White, true);
            Pillow(-0.13f, 0.13f, 0.44f, 0.66f, az - 0.11f, az + 0.11f, 0.03f, iron, White); Pillow(-0.42f, 0.36f, 0.64f, 0.84f, az - 0.13f, az + 0.13f, 0.03f, iron, White); Rod(new(0.34f, 0.76f, az), new(0.66f, 0.79f, az), 0.10f, 0.02f, 10, iron, White, true);
            for (int i = 0; i < 12; i++) { float a0 = MathF.Tau * i / 12, a1 = MathF.Tau * (i + 1) / 12; Rod(new(-0.08f + MathF.Cos(a0) * 0.17f, 0.875f, az + MathF.Sin(a0) * 0.09f), new(-0.08f + MathF.Cos(a1) * 0.17f, 0.875f, az + MathF.Sin(a1) * 0.09f), 0.032f, 0.032f, 6, ember, White); }
        }

        /// <summary>A rack the Stillers left behind: two trestles, a beam, and lengths of braided chain hung over it that crackle no longer, one of them on the floor in a coil.</summary>
        public void ChainRack(int seed)
        {
            Art oak = Grain(MineOak), brass = Enamel(Hue(196, 154, 78)), iron = Enamel(Hue(104, 108, 124)); float hw = w / 2f - 0.15f, top = h - 0.12f;
            foreach (float s in new[] { -1f, 1f }) foreach (float z in new[] { -0.34f, 0.34f }) Beam(new(s * hw, 0, z), new(s * hw, top, 0), 0.055f, oak, White);
            Beam(new(-hw - 0.1f, top, 0), new(hw + 0.1f, top, 0), 0.06f, oak, White);
            void Link(Vector3 at, float turn, float tilt, Art art)
            {
                var m = Matrix4x4.CreateRotationZ(tilt) * Matrix4x4.CreateRotationY(turn);
                Vector3 E(float a) => at + Vector3.TransformNormal(new Vector3(MathF.Cos(a) * 0.055f, MathF.Sin(a) * 0.095f, 0), m);
                for (int i = 0; i < 8; i++) Rod(E(MathF.Tau * i / 8), E(MathF.Tau * (i + 1) / 8), 0.019f, 0.019f, 5, art, White);
            }
            int hangs = Math.Max(2, (int)(hw * 2 / 0.42f));
            for (int k = 0; k < hangs; k++)
            {
                float x = -hw + 0.24f + (hw * 2 - 0.48f) * k / (hangs - 1), reach = top * (0.52f + 0.36f * Roll(seed, k, 671));
                foreach (float side in new[] { -0.075f, 0.075f })
                    for (float y = top - 0.04f; y > top - reach; y -= 0.15f) Link(new(x, y, side), ((int)(y / 0.15f) % 2) * MathF.PI / 2f, 0f, k % 3 == 1 ? brass : iron);
            }
            for (int i = 0; i < 26; i++) { float a = i * 0.52f, r = 0.16f + i * 0.011f; Link(new(hw * 0.35f + MathF.Cos(a) * r, 0.04f + (i % 2) * 0.03f, 0.55f + MathF.Sin(a) * r * 0.7f), -a, MathF.PI / 2f, i % 3 == 1 ? brass : iron); }
        }

        /// <summary>
        /// Ice grown in a cave: spires standing in a drift of it ("hanging" in the name turns them to hang from its box's
        /// top, "column" makes one great column from floor to roof with spires at its foot). Each is knotted where one
        /// winter's water froze over another's.
        /// </summary>
        public void IceSpires(int seed, bool hanging, bool column)
        {
            Art ice = IceArt(); float reach = MathF.Min(w, d) / 2f;
            void Spire(float x, float z, float r, float tall, uint salt)
            {
                const int rings = 9;
                var line = new (float R, float Y)[rings + 1];
                for (int i = 0; i <= rings; i++)
                {
                    float t = (float)i / rings, knot = 0.84f + 0.32f * Dice(seed * 31 + i, (int)(x * 100) + (int)(z * 77), salt);
                    line[i] = (i == rings ? 0.012f : r * MathF.Pow(1f - t, 0.72f) * knot, hanging ? h - tall * t : tall * t - 0.12f);
                }
                // (rings go from the bottom up, whichever end is the tip)
                if (hanging) Array.Reverse(line);
                Round(x, z, line, 11, ice, White, 5);
            }
            if (column)
            {
                float r = reach * 0.52f;
                var line = new (float R, float Y)[15];
                for (int i = 0; i < line.Length; i++)
                {
                    float t = (float)i / (line.Length - 1), waist = 0.62f + 1.15f * MathF.Pow(MathF.Abs(2f * t - 1f), 2.6f);
                    line[i] = (r * waist * (0.90f + 0.20f * Dice(seed, i, 681)), -0.15f + (h + 0.3f) * t);
                }
                Round(0, 0, line, 18, ice, White, 6);
            }
            int n = column ? 9 : Math.Clamp((int)(w * d * 1.5f), 5, 13);
            for (int i = 0; i < n; i++)
            {
                float a = i * 2.399f + Roll(seed, i, 682), q = column ? reach * (0.62f + 0.30f * Roll(seed, i, 683)) : reach * MathF.Sqrt((i + 0.15f) / n) * 0.94f;
                float tall = column ? h * (0.10f + 0.16f * Roll(seed, i, 684)) : h * (1f - 0.62f * q / reach) * (0.62f + 0.38f * Roll(seed, i, 684));
                Spire(MathF.Sin(a) * q * (w / 2f / reach), MathF.Cos(a) * q * (d / 2f / reach), MathF.Max(0.05f, tall * (hanging ? 0.085f : 0.125f) + 0.03f), tall, 685);
            }
            // The drift it all stands in
            if (!hanging) Orb(new(0, -0.05f, 0), new(w / 2f * 0.96f, 0.24f, d / 2f * 0.96f), 18, 7, ice, Dim(0.98f));
        }
    }
}
