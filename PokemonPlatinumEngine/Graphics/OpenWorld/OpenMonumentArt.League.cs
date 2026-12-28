using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The Pokémon League's house of an open region (style guide, "Open world", "Centers, Gyms and stadiums"): two wings of
/// glass between white fins under one violet shell, and between them a gatehouse with a great arch of glass, the ball
/// over it, a gilded turret at each side and a dome of violet and gold. Like the rest of a town's great buildings it
/// fills its box to the edge and has its door where the map's is. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static bool IsLeague(OpenBuilding b) => b.Kind == BuildingKind.Hall && b.Sign == "LEAGUE";

    private sealed partial class Mason
    {
        public void League(string sign)
        {
            Color violet = Hue(96, 66, 150);
            const float set = 1.3f, r = 1.8f, skin = 0.55f;
            float hw = w / 2f, hd = d / 2f, mz = -set / 2f, hdIn = hd - set / 2f, eave = h * 0.60f;
            Art white = Slab(Hue(240, 236, 228)), trim = Sheen(Hue(246, 244, 240)), gilt = Sheen(Hue(222, 180, 84)), accent = Sheen(violet), dark = Sheen(Dim(violet, 0.62f)), stone = Slab(Hue(158, 152, 156)), glass = LitGlass();

            // The wings: a foot of granite, two storeys of glass parted by white fins, a white belt between the storeys
            Rim[] face = Outline(hw, hdIn, r, -skin, mz);
            Ring(hw, hdIn, r, -skin - 0.1f, 0.03f, -Drop, 0.62f, stone, White, mz);
            float total = face[^1].S, belt = 0.62f + (eave - 0.62f) * 0.5f;
            int bays = Math.Max(12, (int)MathF.Round(total / 1.75f));
            for (int i = 0; i < bays; i++)
            {
                float s0 = total * i / bays, s1 = total * (i + 1) / bays;
                Spot a = SpotAt(face, s0), b = SpotAt(face, s1);
                var n = Vector3.Normalize(a.Out + b.Out);
                foreach (var (y0, y1) in new[] { (0.62f, belt), (belt, eave) })
                    Q(a.At + Vector3.UnitY * y0, b.At + Vector3.UnitY * y0, b.At + Vector3.UnitY * y1, a.At + Vector3.UnitY * y1, glass, i % 3 == 1 ? Dim(0.93f) : White, n);
                // A fin: narrow, deep, a gilded foot and a gilded head
                On(a, -0.11f, 0.11f, 0.62f, eave, 0f, skin - 0.05f, trim, White);
                On(a, -0.16f, 0.16f, 0.6f, 0.82f, 0f, skin, gilt, White);
                On(a, -0.16f, 0.16f, eave - 0.36f, eave - 0.2f, 0f, skin, gilt, White);
            }
            Ring(hw, hdIn, r, -skin - 0.05f, -skin + 0.2f, belt - 0.2f, belt + 0.2f, trim, White, mz);
            // Their head: a white moulding, a band of violet, a line of gold
            Ring(hw, hdIn, r, -skin - 0.1f, 0.05f, eave - 0.08f, eave + 0.2f, trim, White, mz);
            Ring(hw, hdIn, r, -skin - 0.1f, -0.04f, eave + 0.2f, eave + 0.72f, accent, White, mz);
            Ring(hw, hdIn, r, -skin - 0.1f, 0.16f, eave + 0.72f, eave + 0.9f, gilt, White, mz);
            // One shell over both, ribbed in gold
            float from = eave + 0.9f, rise = MathF.Max(1.2f, h * 0.17f), deep = MathF.Min(hw, hdIn) * 0.7f;
            const int steps = 8;
            (float In, float Y) Shell(int i) { float a = MathF.PI / 2 * i / steps; return (0.05f - deep * (1f - MathF.Cos(a)), from + rise * MathF.Sin(a)); }
            for (int i = 0; i < steps; i++)
            {
                var (g0, y0) = Shell(i); var (g1, y1) = Shell(i + 1);
                float Lean(int k) => MathF.Atan2(deep * MathF.Sin(MathF.PI / 2 * k / steps), rise * MathF.Cos(MathF.PI / 2 * k / steps) + 1e-3f);
                Skin(Outline(hw, hdIn, r, g0, mz), y0, Outline(hw, hdIn, r, g1, mz), y1, Mesh, dark, White, White, Lean(i), Lean(i + 1));
            }
            var (gt, yt) = Shell(steps);
            Lid(Outline(hw, hdIn, r, gt, mz), yt, mz, Mesh, dark, White);

            // The gatehouse, to the box's front
            float px = DoorX, half = MathF.Min(5.3f, hw * 0.42f), ph = h * 0.84f, zf = hd - 0.02f, zb = -hd + 0.4f;
            var block = new Spot(new Vector3(px, 0, zf), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY);
            Box(px - half, px + half, -Drop, ph, zb, zf, white, white, trim, White, back: white);
            Pillow(px - half - 0.1f, px + half + 0.1f, -Drop, 0.62f, zb, zf + 0.12f, 0.05f, stone, White);
            Pillow(px - half - 0.3f, px + half + 0.3f, ph, ph + 0.28f, zb - 0.1f, zf + 0.34f, 0.07f, trim, White);
            Pillow(px - half - 0.08f, px + half + 0.08f, ph + 0.28f, ph + 0.72f, zb, zf + 0.1f, 0.05f, accent, White);
            Pillow(px - half - 0.2f, px + half + 0.2f, ph + 0.72f, ph + 0.86f, zb, zf + 0.22f, 0.05f, gilt, White);
            // A turret at each of its front corners, a gilded cap on it
            foreach (float x in new[] { px - half, px + half })
            {
                float tz = zf - 0.82f, q = 0.84f, top = ph + 1.0f;
                Lathe(x, tz, new[] { (q + 0.14f, -Drop), (q + 0.14f, 0.62f), (q, 0.72f), (q, top) }, 20, white, White);
                foreach (float y in new[] { eave * 0.5f, eave + 0.2f, top }) Lathe(x, tz, new[] { (q, y - 0.05f), (q + 0.16f, y + 0.02f), (q + 0.16f, y + 0.2f), (q, y + 0.27f) }, 20, gilt, White);
                for (int k = -1; k <= 1; k++)
                {
                    float a = k * 0.72f + (x < px ? -0.5f : 0.5f);
                    var way = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                    var slit = new Spot(new Vector3(x, 0, tz) + way * (q - 0.02f), new Vector3(way.Z, 0, -way.X), way, Vector3.UnitY);
                    On(slit, -0.12f, 0.12f, eave + 0.8f, top - 0.6f, 0f, 0.05f, GlowEnamel(Hue(255, 232, 182)), White);
                }
                Dome(x, tz, q + 0.1f, top + 0.27f, 1.25f, accent, gilt, 8);
            }
            // The great arch: glass from the ground to its fan, two more bars in it, the doors in its foot
            float arch = MathF.Min(half - 2.1f, 3.05f), spring = MathF.Min(ph - arch - 2.55f, 4.7f);
            ArchedLight(block, arch, 0f, spring, glass, trim, White, 0.4f);
            foreach (float x in new[] { -arch * 0.5f, arch * 0.5f }) On(block, x - 0.045f, x + 0.045f, 0f, spring + arch * 0.85f, 0f, 0.09f, trim, White);
            On(block, -arch, arch, spring * 0.62f, spring * 0.62f + 0.09f, 0f, 0.09f, trim, White);
            SlidingDoors(px, zf + 0.05f, 1.3f, 2.5f, Hue(206, 210, 216), violet);
            // A canopy over them, the name standing on it, warm light under it
            float reach = 1.5f, cy = 2.86f;
            Pillow(px - 2.5f, px + 2.5f, cy, cy + 0.24f, zf - 0.1f, zf + reach, 0.08f, trim, White);
            Pillow(px - 2.56f, px + 2.56f, cy + 0.08f, cy + 0.16f, zf - 0.1f, zf + reach + 0.06f, 0.03f, gilt, White);
            Box(px - 2.3f, px + 2.3f, cy - 0.03f, cy - 0.01f, zf + 0.1f, zf + reach - 0.2f, GlowEnamel(Hue(255, 240, 206)), GlowEnamel(Hue(255, 240, 206)), white, White, bottom: true);
            foreach (float x in new[] { px - 2.3f, px + 2.3f }) Lathe(x, zf + reach - 0.22f, new[] { (0.09f, 0f), (0.09f, cy) }, 10, gilt, White);
            Lettered(new Spot(new Vector3(px, 0, zf + reach - 0.42f), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY), sign, 0f, cy + 0.24f, 1.05f, 4.6f, dark, 0.2f);
            // The ball over the arch in its ring of gold
            float by = MathF.Min(ph - 1.05f, spring + arch + 1.45f);
            Stud(block, 0, by, 1.34f, 0f, 0.16f, gilt);
            HalfBall(block, 1.02f, by);
            // Banners between the arch and the turrets
            foreach (float x in new[] { px - (arch + 0.4f + half - 0.95f) / 2f, px + (arch + 0.4f + half - 0.95f) / 2f })
            {
                float wide = MathF.Min(0.52f, (half - 0.95f - arch - 0.4f) / 2f - 0.05f), top = ph - 0.55f;
                if (wide < 0.25f) continue;
                On(new Spot(new Vector3(x, 0, zf), Vector3.UnitX, Vector3.UnitZ, Vector3.UnitY), -wide - 0.1f, wide + 0.1f, top, top + 0.08f, 0.08f, 0.36f, gilt, White);
                Drape(x - wide, x + wide, 2.2f, top, zf + 0.24f, 2, 0.05f, BannerCloth(violet), White);
            }
            // The dome over the gatehouse on a drum of lit glass
            float cz = (zb + zf) / 2f, dr = MathF.Min(half - 0.9f, (zf - zb) / 2f - 0.55f), foot = ph + 0.86f;
            Lathe(px, cz, new[] { (dr + 0.35f, foot), (dr + 0.35f, foot + 0.22f), (dr, foot + 0.24f) }, 32, trim, White);
            Lathe(px, cz, new[] { (dr - 0.04f, foot + 0.2f), (dr - 0.04f, foot + 1.0f) }, 32, GlowEnamel(Hue(255, 232, 182)), White);
            for (int k = 0; k < 16; k++)
            {
                float a = MathF.Tau * k / 16f;
                var way = new Vector3(MathF.Sin(a), 0, MathF.Cos(a));
                On(new Spot(new Vector3(px, 0, cz) + way * (dr - 0.08f), new Vector3(way.Z, 0, -way.X), way, Vector3.UnitY), -0.09f, 0.09f, foot + 0.2f, foot + 1.0f, 0f, 0.14f, trim, White);
            }
            Lathe(px, cz, new[] { (dr, foot + 0.96f), (dr + 0.24f, foot + 1.0f), (dr + 0.24f, foot + 1.18f), (dr, foot + 1.24f) }, 32, gilt, White);
            Dome(px, cz, dr + 0.08f, foot + 1.24f, dr * 0.86f, accent, gilt, 16);

            // Beds of green before the wings, where they stand back
            foreach (var (a, b) in new[] { (-hw, px - half - 1.0f), (px + half + 1.0f, hw) })
                if (b - a > 0.8f)
                {
                    Box(a, b, -Drop, 0.5f, hd - set, hd, stone, stone, stone, White);
                    Greenery(a + 0.18f, b - 0.18f, hd - set + 0.12f, hd - 0.18f, 0.92f, (int)(a * 5), Hue(196, 132, 226));
                }
            Apron(px, hd, half * 2f, 3.6f);
            Spill(px, hd, 7f, 4.6f);
            Spill(-hw * 0.64f, hd, hw * 0.6f, 2.6f); Spill(hw * 0.64f, hd, hw * 0.6f, 2.6f);
        }

        /// <summary>A dome smooth to the light, <paramref name="ribs"/> of gold up it and a gilded finial on it.</summary>
        private void Dome(float cx, float cz, float r, float y, float high, Art skin, Art gilt, int ribs)
        {
            const int rings = 8, flats = 32;
            var mid = new Vector2(skin.X + skin.Width / 2f, skin.Y + skin.Height / 2f);
            // (it swells a little past its foot before it closes, and comes to a point)
            (float R, float Y) At(float t) => (r * (MathF.Cos(t * MathF.PI / 2f) + 0.10f * MathF.Sin(t * MathF.PI)), y + high * (MathF.Sin(t * MathF.PI / 2f) * 0.86f + 0.14f * t * t));
            Vector3 P(float a, float t, float grow = 0f) { var (q, py) = At(t); return new(cx + MathF.Sin(a) * (q + grow), py + grow * t, cz + MathF.Cos(a) * (q + grow)); }
            Vector3 N(float a, float t)
            {
                var (q0, y0) = At(MathF.Max(0f, t - 0.04f)); var (q1, y1) = At(MathF.Min(1f, t + 0.04f));
                return Vector3.Normalize(new Vector3(MathF.Sin(a) * (y1 - y0), q0 - q1, MathF.Cos(a) * (y1 - y0)));
            }
            for (int i = 0; i < rings; i++)
                for (int k = 0; k < flats; k++)
                {
                    float t0 = (float)i / rings, t1 = (i + 1f) / rings, a0 = MathF.Tau * k / flats, a1 = MathF.Tau * (k + 1) / flats;
                    Vector3 bl = P(a0, t0), br = P(a1, t0), tr = P(a1, t1), tl = P(a0, t1);
                    Mesh.Tri(bl, br, tr, mid, mid, mid, N(a0, t0), N(a1, t0), N(a1, t1), White, White, White);
                    if (i + 1 < rings) Mesh.Tri(bl, tr, tl, mid, mid, mid, N(a0, t0), N(a1, t1), N(a0, t1), White, White, White);
                }
            float half = MathF.Min(0.075f, r * 0.05f);
            for (int k = 0; k < ribs; k++)
                for (int i = 0; i < rings; i++)
                {
                    float a = MathF.Tau * (k + 0.5f) / ribs, t0 = (float)i / rings, t1 = (i + 1f) / rings;
                    var side = new Vector3(MathF.Cos(a), 0, -MathF.Sin(a));
                    Vector3 b0 = P(a, t0, 0.06f), b1 = P(a, t1, 0.06f);
                    float n0 = half * (1f - 0.6f * t0), n1 = half * (1f - 0.6f * t1);
                    Q(b0 - side * n0, b0 + side * n0, b1 + side * n1, b1 - side * n1, gilt, White, N(a, (t0 + t1) / 2f));
                }
            float tip = y + high, f = MathF.Max(0.10f, r * 0.10f);
            Lathe(cx, cz, new[] { (f * 1.3f, tip - f * 0.8f), (f * 0.6f, tip + f * 0.4f), (f * 1.15f, tip + f * 1.3f), (f * 1.15f, tip + f * 1.9f), (f * 0.4f, tip + f * 2.7f), (0.01f, tip + f * 7f) }, 12, gilt, White);
        }
    }
}
