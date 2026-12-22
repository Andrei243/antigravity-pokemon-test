using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The Isle of Armor's pieces (plan 33 · GL8; style guide, "Monuments", "The Isle of Armor"), our own: the dojo's gate, two
/// lacquered posts under a beam with lifted ends and a gilded disc, which stands wherever the dojo's ground begins, and the
/// straw-bound post its students train on.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly Color Lacquer = new(168, 54, 40, 255);
    private static readonly Color LacquerLight = new(204, 86, 60, 255);
    private static readonly Color LacquerDark = new(112, 34, 30, 255);
    private static readonly Color GateTile = new(62, 68, 78, 255);
    private static readonly Color GateTileLight = new(94, 102, 112, 255);
    private static readonly Color Straw = new(206, 176, 108, 255);
    private static readonly Color StrawDark = new(156, 124, 70, 255);
    private static readonly Color HallPlaster = new(234, 224, 200, 255);
    private static readonly Color HallTimber = new(88, 58, 42, 255);
    private static readonly Color DojoGilt = new(228, 184, 84, 255);

    private sealed partial class Mason
    {
        /// <summary>
        /// The dojo's gate, one passes under between its two posts: each on a dark stone shoe, a tie beam through them, and a
        /// head beam whose ends lift, under a narrow roof of dark tiles, a gilded disc with a fist's four knuckles at its middle.
        /// </summary>
        public void DojoGate()
        {
            float hw = w / 2f, top = MathF.Max(3.8f, h), post = 0.24f, sink = 0.5f;
            float left = -hw + 0.7f, right = hw - 0.7f, tieY = top - 1.35f, headY = top - 0.75f;
            var stone = Ashlar(0.8f, 0.4f);
            foreach (float x in new[] { left, right })
            {
                Box(x - 0.42f, x + 0.42f, -sink, 0.34f, -0.42f, 0.42f, stone, stone, Flat(1, 1), PixelCanvas.Shadow(White, 0.35f));
                Lathe(x, 0, new[] { (post, 0.34f), (post * 0.9f, headY) }, 8, LacquerArt(headY), White, MathF.PI / 8);
            }
            var tie = LacquerBeam(right - left + 1f, 0.3f);
            Box(left - 0.5f, right + 0.5f, tieY, tieY + 0.3f, -0.12f, 0.12f, tie, LacquerBeam(0.24f, 0.3f), tie, White, bottom: true);
            // The head beam: level between the posts, its ends lifted past them
            float lift = 0.32f, thick = 0.34f, hd = 0.2f;
            var head = LacquerBeam(right - left, thick);
            Box(left, right, headY, headY + thick, -hd, hd, head, null, null, White, bottom: false);
            var under = PixelCanvas.Shadow(White, 0.35f);
            Q(new(left, headY, -hd), new(right, headY, -hd), new(right, headY, hd), new(left, headY, hd), head, under, -Vector3.UnitY);
            Slanted(left, -hw, headY, headY + thick, lift, -hd, hd, LacquerBeam(left + hw, thick), under);
            Slanted(right, hw, headY, headY + thick, lift, -hd, hd, LacquerBeam(hw - right, thick), under);
            // The roof: two slopes of dark tiles over the beam, following its lift at the ends
            var tiles = GateTiles();
            float eave = headY + thick, ridge = eave + 0.34f, oz = 0.62f;
            void Roof(float xa, float xb, float ya, float yb)
            {
                var n1 = Vector3.Normalize(new Vector3(0, oz, 0.34f));
                var n2 = Vector3.Normalize(new Vector3(0, oz, -0.34f));
                Q(new(xa, eave + ya - 0.05f, oz), new(xb, eave + yb - 0.05f, oz), new(xb, ridge + yb, 0), new(xa, ridge + ya, 0), tiles, White, n1);
                Q(new(xb, eave + yb - 0.05f, -oz), new(xa, eave + ya - 0.05f, -oz), new(xa, ridge + ya, 0), new(xb, ridge + yb, 0), tiles, White, n2);
                Q(new(xb, eave + yb - 0.05f, oz), new(xa, eave + ya - 0.05f, oz), new(xa, eave + ya, 0), new(xb, eave + yb, 0), tiles, under, -Vector3.UnitY);
                Q(new(xa, eave + ya - 0.05f, -oz), new(xb, eave + yb - 0.05f, -oz), new(xb, eave + yb, 0), new(xa, eave + ya, 0), tiles, under, -Vector3.UnitY);
            }
            Roof(left, right, 0, 0);
            Roof(-hw - 0.2f, left, lift + 0.03f, 0);
            Roof(right, hw + 0.2f, 0, lift + 0.03f);
            // The disc on the tie beam's middle, seen from both sides
            var disc = kit.Face("mon.a.disc", 24, 24, c =>
            {
                c.Disc(11.5f, 11.5f, 11f, LacquerDark);
                c.Disc(11.5f, 11.5f, 9.5f, DojoGilt);
                for (int i = 0; i < 4; i++) c.Rect(6 + i * 3, 7, 2, 5, LacquerDark);
                c.Rect(6, 13, 11, 4, LacquerDark);
            });
            float r = 0.46f, my = tieY + 0.15f;
            Box(-r, r, my - r, my + r, 0.121f, 0.16f, disc, null, null, White, back: null);
            Q(new(r, my - r, -0.16f), new(-r, my - r, -0.16f), new(-r, my + r, -0.16f), new(r, my + r, -0.16f), disc, White, -Vector3.UnitZ);
        }

        /// <summary>A beam's lifted end from x (where it meets the level part) out to xEnd, its far end raised.</summary>
        private void Slanted(float x, float xEnd, float y0, float y1, float lift, float z0, float z1, Art face, Color under)
        {
            bool outRight = xEnd > x;
            Vector3 A(float y, float z) => new(x, y, z);
            Vector3 B(float y, float z) => new(xEnd, y + lift, z);
            if (outRight)
            {
                Q(A(y0, z1), B(y0, z1), B(y1, z1), A(y1, z1), face, White, Vector3.UnitZ);
                Q(B(y0, z0), A(y0, z0), A(y1, z0), B(y1, z0), face, White, -Vector3.UnitZ);
                Q(B(y0, z1), B(y0, z0), B(y1, z0), B(y1, z1), face, White, Vector3.UnitX);
                Q(A(y0, z0), B(y0, z0), B(y0, z1), A(y0, z1), face, under, -Vector3.UnitY);
            }
            else
            {
                Q(B(y0, z1), A(y0, z1), A(y1, z1), B(y1, z1), face, White, Vector3.UnitZ);
                Q(A(y0, z0), B(y0, z0), B(y1, z0), A(y1, z0), face, White, -Vector3.UnitZ);
                Q(B(y0, z0), B(y0, z1), B(y1, z1), B(y1, z0), face, White, -Vector3.UnitX);
                Q(B(y0, z0), A(y0, z0), A(y0, z1), B(y0, z1), face, under, -Vector3.UnitY);
            }
        }

        /// <summary>A post the dojo's students train on: a timber bound with straw rope, a padded head and two short arms.</summary>
        public void TrainingPost()
        {
            float height = MathF.Min(MathF.Max(1.5f, h), 2.2f);
            var wood = OakFace(height, "post");
            Lathe(0, 0, new[] { (0.13f, -0.3f), (0.12f, height) }, 6, wood, White);
            var straw = kit.Face("mon.a.straw", 16, 24, c =>
            {
                c.Rect(0, 0, 16, 24, Straw);
                for (int y = 0; y < 24; y += 3) c.HLine(0, y, 16, StrawDark);
                for (int x = 0; x < 16; x += 4) for (int y = 1 + x / 4 % 3; y < 24; y += 6) c.SetRaw(x, y, PixelCanvas.Light1(Straw, 0.4f));
            });
            Lathe(0, 0, new[] { (0.2f, height * 0.42f), (0.24f, height * 0.5f), (0.24f, height * 0.72f), (0.2f, height * 0.8f) }, 8, straw, White);
            Lathe(0, 0, new[] { (0.13f, height * 0.88f), (0.2f, height * 0.93f), (0.18f, height * 1.02f), (0.02f, height * 1.06f) }, 8, straw, White);
            var arm = OakFace(0.1f, "arm");
            Box(-0.52f, 0.52f, height * 0.6f, height * 0.6f + 0.09f, 0.18f, 0.27f, arm, arm, arm, White, bottom: true);
            Box(0.18f, 0.27f, height * 0.34f, height * 0.34f + 0.09f, -0.05f, 0.5f, arm, arm, arm, White, bottom: true);
        }

        /// <summary>A Max Mushroom of the Warm-Up Tunnel: a fat pale stalk, a wide cap of cream with red whirls lit a little after dark, two small ones at its foot.</summary>
        public void MaxMushroom()
        {
            float high = MathF.Max(0.6f, h), r = MathF.Min(w, d) * 0.46f;
            var stalk = kit.Face("mon.a.shroom.stalk", 8, 16, c =>
            {
                c.Rect(0, 0, 8, 16, new Color(236, 224, 204, 255));
                c.VLine(2, 0, 16, new Color(250, 242, 228, 255));
                c.VLine(6, 0, 16, new Color(200, 180, 156, 255));
            });
            var cap = kit.Face("mon.a.shroom.cap", 32, 24, c =>
            {
                c.Rect(0, 0, 32, 24, new Color(240, 222, 196, 255));
                // two bands of red that wind up the cap, a paler edge along each
                for (int x = 0; x < 32; x++)
                    foreach (int start in new[] { 0, 12 })
                    {
                        int y = (start + x * 12 / 32) % 24;
                        for (int k = 0; k < 6; k++) c.SetRaw(x, (y + k) % 24, k == 0 ? new Color(238, 120, 104, 255) : k == 5 ? new Color(150, 32, 44, 255) : new Color(204, 52, 60, 255));
                    }
                c.HLine(0, 23, 32, new Color(206, 178, 146, 255));
            });
            var gills = kit.Face("mon.a.shroom.gills", 16, 16, c => { c.Rect(0, 0, 16, 16, new Color(206, 178, 146, 255)); for (int x = 0; x < 16; x += 3) c.VLine(x, 0, 16, new Color(166, 134, 108, 255)); });
            void One(float cx, float cz, float s)
            {
                float t = high * s, cr = r * s;
                Lathe(cx, cz, new[] { (cr * 0.42f, -0.12f), (cr * 0.34f, t * 0.3f), (cr * 0.3f, t * 0.56f) }, 8, stalk, White);
                Lathe(cx, cz, new[] { (cr * 0.3f, t * 0.56f), (cr, t * 0.5f) }, 10, gills, White);
                Lathe(cx, cz, new[] { (cr, t * 0.5f), (cr * 0.98f, t * 0.64f), (cr * 0.74f, t * 0.86f), (cr * 0.36f, t * 0.98f), (0.01f, t) }, 10, cap, White);
            }
            One(0, 0, 1f);
            One(r * 0.95f, r * 0.5f, 0.42f);
            One(-r * 0.7f, r * 0.85f, 0.3f);
        }

        /// <summary>Galarica twigs where they fell: a handful of thin forked sticks lying across one another, still green, a red berry at a fork here and there.</summary>
        public void GalaricaTwigs(int seed)
        {
            var bark = kit.Face("mon.a.twig", 16, 4, c => { c.Rect(0, 0, 16, 4, new Color(96, 132, 64, 255)); c.HLine(0, 0, 16, new Color(150, 184, 92, 255)); c.HLine(0, 3, 16, new Color(62, 88, 48, 255)); });
            var berry = kit.Face("mon.a.twig.berry", 4, 4, c => { c.Rect(0, 0, 4, 4, new Color(206, 52, 56, 255)); c.SetRaw(1, 1, new Color(250, 190, 180, 255)); });
            float half = MathF.Min(w, d) * 0.46f;
            void Stick(Vector3 a, Vector3 b, float t)
            {
                var along = Vector3.Normalize(b - a);
                var side = Vector3.Normalize(Vector3.Cross(along, Vector3.UnitY)) * t;
                var up = Vector3.UnitY * t * 1.6f;
                Q(a + side, b + side, b + up, a + up, bark, White, Vector3.Normalize(side + up));
                Q(b - side, a - side, a + up, b + up, bark, White, Vector3.Normalize(up - side));
            }
            for (int i = 0; i < 6; i++)
            {
                float turn = MathF.PI * i / 6f + (((seed * 31 + i * 17) % 13 + 13) % 13) * 0.05f, reach = half * (0.72f + 0.06f * (i % 4)), y = 0.02f + 0.035f * i;
                var way = new Vector3(MathF.Cos(turn), 0, MathF.Sin(turn));
                var a = -way * reach + Vector3.UnitY * y;
                var b = way * reach + Vector3.UnitY * (y + 0.05f);
                Stick(a, b, 0.03f);
                var fork = Vector3.Lerp(a, b, 0.62f);
                var off = Vector3.Normalize(way + new Vector3(-way.Z, 0.35f, way.X) * (i % 2 == 0 ? 0.8f : -0.8f));
                Stick(fork, fork + off * reach * 0.5f, 0.02f);
                if (i % 2 == 0) Lathe(fork.X, fork.Z, new[] { (0.01f, y + 0.03f), (0.05f, y + 0.08f), (0.01f, y + 0.13f) }, 6, berry, White);
            }
        }

        /// <summary>A Vespiquen's nest on a great trunk: the trunk itself, three swelling tiers of comb round its upper part, each with a row of dark cells, and honey run down the bark under them.</summary>
        public void HoneyNest()
        {
            float high = MathF.Max(5f, h), r = MathF.Min(w, d) * 0.47f;
            var trunk = kit.Face("mon.a.nest.trunk", 32, 64, c =>
            {
                c.Rect(0, 0, 32, 64, new Color(112, 82, 56, 255));
                for (int x = 0; x < 32; x += 4) { c.VLine(x, 0, 64, new Color(76, 54, 38, 255)); c.VLine(x + 1, 0, 64, new Color(142, 108, 74, 255)); }
                foreach (int x in new[] { 5, 13, 22 }) { int run = 26 + x; c.Rect(x, 0, 3, run, new Color(232, 164, 40, 255)); c.VLine(x, 0, run, new Color(252, 214, 104, 255)); c.Rect(x - 1, run - 3, 5, 4, new Color(232, 164, 40, 255)); }
            });
            var comb = kit.Face("mon.a.nest.comb", 48, 24, c =>
            {
                c.Rect(0, 0, 48, 24, new Color(236, 184, 72, 255));
                c.HLine(0, 0, 48, new Color(252, 222, 130, 255));
                c.HLine(0, 23, 48, new Color(170, 112, 36, 255));
                for (int row = 0; row < 3; row++)
                    for (int x = (row % 2) * 4; x < 48; x += 8) { c.Rect(x + 1, 3 + row * 7, 5, 5, new Color(140, 84, 28, 255)); c.Rect(x + 2, 4 + row * 7, 3, 3, new Color(84, 48, 22, 255)); }
            });
            Lathe(0, 0, new[] { (r * 0.62f, -0.4f), (r * 0.42f, high * 0.12f), (r * 0.34f, high * 0.45f) }, 9, trunk, White);
            Lathe(0, 0, new[] { (r * 0.34f, high * 0.45f), (r * 0.4f, high) }, 9, trunk, White);
            for (int t = 0; t < 3; t++)
            {
                float y0 = high * (0.46f + 0.16f * t), y1 = y0 + high * 0.15f, wide = r * (0.78f + (t == 1 ? 0.22f : 0f));
                Lathe(0, 0, new[] { (r * 0.4f, y0 - high * 0.02f), (wide, y0 + high * 0.03f), (wide, y1 - high * 0.03f), (r * 0.4f, y1 + high * 0.01f) }, 10, comb, White);
            }
        }

        /// <summary>
        /// The Master Dojo's hall: one storey of plaster panels between dark posts on a stone footing, its front a row of
        /// paper screens lit after dark with the doors in the middle, under a deep skirt of green tiles whose corners lift and
        /// a gabled roof standing on it, a lacquered board with the fist over the door and gilded ends to the ridge. Kitakami's hall
        /// of masks (plan 34 · PD10) is of the same carpenters' making under wine-red tiles, three masks on its board.
        /// </summary>
        public void DojoHall(bool festival = false)
        {
            float hw = w / 2f - 1.3f, hd = d / 2f - 1.3f, high = MathF.Max(7f, h);
            float foot = 0.3f, eaves = high * 0.42f, mid = high * 0.66f, ridge = high * 0.97f;
            StoneBox(-hw - 0.25f, hw + 0.25f, -0.8f, foot, -hd - 0.25f, hd + 0.25f, PixelCanvas.Shadow(White, 0.2f));
            Box(-hw, hw, foot, eaves + 0.3f, -hd, hd, HallFace(2 * hw, eaves + 0.3f - foot, front: true), HallFace(2 * hd, eaves + 0.3f - foot, front: false), null, White, back: HallFace(2 * hw, eaves + 0.3f - foot, front: false));
            Color green = festival ? new(116, 46, 50, 255) : new(58, 92, 78, 255);
            var tiles = kit.Face(festival ? "mon.k.hall.tile" : "mon.a.hall.tile", 128, 24, c =>
            {
                c.Rect(0, 0, 128, 24, green);
                for (int x = 0; x < 128; x += 4) { c.VLine(x, 0, 24, PixelCanvas.Shadow(green, 0.35f)); c.VLine(x + 2, 0, 24, PixelCanvas.Light1(green, 0.22f)); }
                for (int y = 7; y < 24; y += 8) c.HLine(0, y, 128, PixelCanvas.Shadow(green, 0.25f));
                c.HLine(0, 23, 128, PixelCanvas.Shadow(green, 0.5f));
            });
            var timber = kit.Face("mon.a.hall.under", 8, 8, c => { c.Rect(0, 0, 8, 8, HallTimber); c.VLine(1, 0, 8, PixelCanvas.Shadow(HallTimber, 0.4f)); c.VLine(5, 0, 8, PixelCanvas.Light1(HallTimber, 0.15f)); });
            // The skirt: a slope a side from the eaves in to the upper roof's foot, the corners lifted
            float iw = hw * 0.8f, id = hd * 0.62f, ow = hw + 1.3f, od = hd + 1.3f, up = 0.4f;
            for (int side = 0; side < 4; side++)
            {
                var turn = Matrix4x4.CreateRotationY(MathF.PI / 2 * side);
                bool along = side % 2 == 0;
                float ox = along ? ow : od, oz = along ? od : ow, nx = along ? iw : id, nz = along ? id : iw, wx = along ? hw : hd, wz = along ? hd : hw;
                Vector3 V(float x, float y, float z) => Vector3.Transform(new Vector3(x, y, z), turn);
                var n = Vector3.TransformNormal(Vector3.Normalize(new Vector3(0, oz - nz, mid - eaves)), turn);
                float bend = ox * 0.72f, inner = nx * 0.72f;
                Q(V(-ox, eaves + up, oz), V(-bend, eaves, oz), V(-inner, mid, nz), V(-nx, mid, nz), tiles, White, n);
                Q(V(-bend, eaves, oz), V(0, eaves, oz), V(0, mid, nz), V(-inner, mid, nz), tiles, White, n);
                Q(V(0, eaves, oz), V(bend, eaves, oz), V(inner, mid, nz), V(0, mid, nz), tiles, White, n);
                Q(V(bend, eaves, oz), V(ox, eaves + up, oz), V(nx, mid, nz), V(inner, mid, nz), tiles, White, n);
                Q(V(ox, eaves + up - 0.07f, oz), V(-ox, eaves + up - 0.07f, oz), V(-wx, eaves + 0.2f, wz), V(wx, eaves + 0.2f, wz), timber, PixelCanvas.Shadow(White, 0.3f), -Vector3.UnitY);
                Q(V(-bend, eaves - 0.1f, oz - 0.02f), V(bend, eaves - 0.1f, oz - 0.02f), V(bend, eaves, oz), V(-bend, eaves, oz), timber, White, Vector3.TransformNormal(Vector3.UnitZ, turn));
            }
            // The upper roof: two slopes to the ridge, past the gables at its ends
            float gx = iw + 0.5f, gz = id + 0.35f, foot2 = mid - 0.12f;
            var nf = Vector3.Normalize(new Vector3(0, gz, ridge - foot2));
            var nb = Vector3.Normalize(new Vector3(0, gz, -(ridge - foot2)));
            foreach (var (xa, xb) in new[] { (-gx, 0f), (0f, gx) })
            {
                Q(new(xa, foot2, gz), new(xb, foot2, gz), new(xb, ridge, 0), new(xa, ridge, 0), tiles, White, nf);
                Q(new(xb, foot2, -gz), new(xa, foot2, -gz), new(xa, ridge, 0), new(xb, ridge, 0), tiles, White, nb);
            }
            var gable = kit.Face("mon.a.hall.gable", 64, 32, c =>
            {
                c.Rect(0, 0, 64, 32, HallPlaster);
                for (int x = 0; x < 64; x += 8) c.Rect(x, 0, 2, 32, HallTimber);
                c.Rect(0, 28, 64, 4, HallTimber);
                c.Disc(31.5f, 18f, 5f, DojoGilt);
            });
            foreach (float x in new[] { -iw, iw })
            {
                var n = x < 0 ? -Vector3.UnitX : Vector3.UnitX;
                Vector3 a = new(x, foot2, x < 0 ? -id : id), b = new(x, foot2, x < 0 ? id : -id), top = new(x, ridge - 0.12f, 0);
                Mesh.Tri(a, b, top, new(gable.X, gable.Y + gable.Height), new(gable.X + gable.Width, gable.Y + gable.Height), new(gable.X + gable.Width / 2f, gable.Y), n, n, n, White, White, White);
                // the roof's own underside past the gable
                float outX = x < 0 ? -gx : gx;
                Q(new(outX, foot2, gz), new(x, foot2, gz), new(x, ridge - 0.05f, 0), new(outX, ridge - 0.05f, 0), timber, PixelCanvas.Shadow(White, 0.3f), x < 0 ? -nf : -nf);
                Q(new(x, foot2, -gz), new(outX, foot2, -gz), new(outX, ridge - 0.05f, 0), new(x, ridge - 0.05f, 0), timber, PixelCanvas.Shadow(White, 0.3f), -nb);
            }
            var cap = kit.Face(festival ? "mon.k.hall.ridge" : "mon.a.hall.ridge", 16, 8, c => { c.Rect(0, 0, 16, 8, PixelCanvas.Shadow(green, 0.3f)); c.HLine(0, 0, 16, PixelCanvas.Light1(green, 0.2f)); });
            Box(-gx, gx, ridge - 0.1f, ridge + 0.24f, -0.2f, 0.2f, cap, cap, cap, White);
            var gilt = kit.Face("mon.a.hall.gilt", 4, 4, c => c.Rect(0, 0, 4, 4, DojoGilt));
            foreach (float x in new[] { -gx, gx }) Lathe(x, 0, new[] { (0.24f, ridge), (0.3f, ridge + 0.3f), (0.12f, ridge + 0.6f), (0.02f, ridge + 0.85f) }, 6, gilt, White);
            // The board over the doors
            var board = kit.Face(festival ? "mon.k.hall.board" : "mon.a.hall.board", 96, 28, c =>
            {
                c.Rect(0, 0, 96, 28, HallTimber);
                c.Rect(2, 2, 92, 24, Lacquer);
                if (festival)
                {
                    Pix.Text(c, 38, 6, "KITAKAMI", DojoGilt);
                    Pix.Text(c, 50, 16, "HALL", DojoGilt);
                    Color[] masks = { new(74, 110, 170, 255), new(212, 160, 62, 255), new(188, 62, 82, 255) };
                    for (int i = 0; i < 3; i++) { c.Disc(9 + i * 9, 13.5f, 4f, BoardInk); c.Disc(9 + i * 9, 13.5f, 3f, masks[i]); c.SetRaw(8 + i * 9, 13, BoardInk); c.SetRaw(10 + i * 9, 13, BoardInk); }
                    return;
                }
                Pix.Text(c, 24, 11, "MASTER DOJO", DojoGilt);
                for (int i = 0; i < 4; i++) c.Rect(8 + i * 3, 8, 2, 4, DojoGilt);
                c.Rect(8, 13, 11, 5, DojoGilt);
            });
            Box(-1.9f, 1.9f, eaves - 0.62f, eaves + 0.46f, od + 0.02f, od + 0.12f, board, timber, timber, White, back: timber);
        }

        /// <summary>A side of the hall: plaster between posts every two metres under a head beam; the front all paper screens in frames, its middle bays the doors.</summary>
        private Art HallFace(float wM, float hM, bool front)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.a.hall.{(front ? "front" : "side")}.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, HallPlaster);
                int bays = Math.Max(1, (int)MathF.Round(wM / 2f)) | 1, middle = bays / 2;
                for (int b = 0; b < bays; b++)
                {
                    int x0 = b * tw / bays, x1 = (b + 1) * tw / bays;
                    if (front && b != 0 && b != bays - 1)
                    {
                        // A paper screen, lit after dark, in a grid of thin laths; the middle one is the doors, their panels lower
                        int top = th / 5, bottom = b == middle ? th - 2 : th - th / 4;
                        for (int y = top; y < bottom; y++) for (int x = x0 + 5; x < x1 - 2; x++) c.SetRaw(x, y, new Color((byte)250, (byte)240, (byte)214, ArtSheet.HomeLight));
                        for (int x = x0 + 5; x < x1 - 2; x += Math.Max(4, (x1 - x0) / 6)) c.VLine(x, top, bottom - top, HallTimber);
                        for (int y = top; y < bottom; y += 8) c.HLine(x0 + 5, y, x1 - x0 - 7, HallTimber);
                        if (b == middle) { c.Rect((x0 + x1) / 2 - 1, top, 3, bottom - top, HallTimber); c.Rect(x0 + 4, th - 14, x1 - x0 - 5, 12, PixelCanvas.Light1(HallTimber, 0.15f)); }
                        else c.Rect(x0 + 4, bottom, x1 - x0 - 5, th - bottom, PixelCanvas.Light1(HallTimber, 0.1f));
                    }
                    else if (!front && b % 3 == 1)
                    {
                        c.Rect(x0 + 10, th / 3, x1 - x0 - 16, th / 4, HallTimber);
                        for (int y = th / 3 + 2; y < th / 3 + th / 4 - 2; y++) for (int x = x0 + 12; x < x1 - 8; x++) if (x % 4 != 0) c.SetRaw(x, y, new Color((byte)250, (byte)240, (byte)214, ArtSheet.HomeLight));
                    }
                    c.Rect(x0, 0, 4, th, HallTimber);
                    c.VLine(x0 + 1, 0, th, PixelCanvas.Light1(HallTimber, 0.25f));
                }
                c.Rect(tw - 4, 0, 4, th, HallTimber);
                c.Rect(0, 0, tw, th / 9, HallTimber);
                c.HLine(0, th / 9, tw, PixelCanvas.Shadow(HallPlaster, 0.3f));
                c.Rect(0, th - 5, tw, 5, HallTimber);
            });
        }

        /// <summary>
        /// One of the two towers a student of the dojo is sent up: five storeys, each narrower than the one under it, on a
        /// stepped plinth, their eaves deep and their corners lifted, a slit of light in each face, a mast on the top. Darkness
        /// is near-black under dark red tiles with a fist over its door, Waters pale stone under sea-blue ones with an open hand.
        /// </summary>
        public void TowerOfTheFist(bool waters)
        {
            const int storeys = 5;
            Color wall = waters ? new(196, 206, 214, 255) : new(54, 50, 60, 255);
            Color trim = waters ? new(96, 140, 178, 255) : new(128, 42, 36, 255);
            Color tile = waters ? new(48, 104, 158, 255) : new(112, 32, 34, 255);
            Color glow = waters ? new(168, 226, 248, 255) : new(248, 176, 92, 255);
            string of = waters ? "w" : "d";
            float half = MathF.Min(w, d) / 2f, high = MathF.Max(18f, h);
            float plinth = 1.1f, mast = high * 0.12f, body = high - plinth - mast;
            var tiles = kit.Face($"mon.a.tower.tile.{of}", 64, 16, c =>
            {
                c.Rect(0, 0, 64, 16, tile);
                for (int x = 0; x < 64; x += 4) { c.VLine(x, 0, 16, PixelCanvas.Shadow(tile, 0.35f)); c.VLine(x + 2, 0, 16, PixelCanvas.Light1(tile, 0.25f)); }
                c.HLine(0, 15, 64, PixelCanvas.Shadow(tile, 0.5f));
            });
            var under = kit.Face($"mon.a.tower.under.{of}", 8, 8, c => { c.Rect(0, 0, 8, 8, PixelCanvas.Shadow(trim, 0.45f)); c.VLine(1, 0, 8, PixelCanvas.Shadow(trim, 0.2f)); c.VLine(5, 0, 8, PixelCanvas.Shadow(trim, 0.2f)); });
            // The plinth, two steps, its lowest course sunk where the rock falls away
            for (int s = 0; s < 2; s++)
            {
                float r = half * (0.98f - 0.08f * s);
                StoneBox(-r, r, s == 0 ? -1.2f : plinth * 0.5f, plinth * 0.5f * (s + 1), -r, r, PixelCanvas.Mix(White, wall, waters ? 0.2f : 0.6f));
            }
            float y = plinth;
            for (int s = 0; s < storeys; s++)
            {
                float r = half * (0.78f - 0.105f * s), tall = body / storeys * (1.16f - 0.08f * s), roof = tall * 0.3f, walls = tall - roof;
                int storey = s;
                var front = FistStorey(of, storey, 2 * r, walls, wall, trim, glow, door: storey == 0, waters);
                var side = FistStorey(of, storey, 2 * r, walls, wall, trim, glow, door: false, waters);
                Box(-r, r, y, y + walls, -r, r, front, side, null, White, back: side);
                // The eaves: a skirt of four slopes from the wall's top out past it, their corners lifted
                float next = s + 1 < storeys ? half * (0.78f - 0.105f * (s + 1)) : 0.05f, reach = r + 1.15f - 0.1f * s;
                float ye = y + walls - 0.12f, yt = y + tall, up = 0.34f;
                for (int k = 0; k < 4; k++)
                {
                    var turn = Matrix4x4.CreateRotationY(MathF.PI / 2 * k);
                    Vector3 V(float x, float yy, float z) => Vector3.Transform(new Vector3(x, yy, z), turn);
                    var n = Vector3.TransformNormal(Vector3.Normalize(new Vector3(0, reach - next, yt - ye)), turn);
                    float mid = reach * 0.55f;
                    // three pieces across, the outer two rising to their corners
                    Q(V(-reach, ye + up, reach), V(-mid, ye, reach), V(-next * 0.55f, yt, next), V(-next, yt, next), tiles, White, n);
                    Q(V(-mid, ye, reach), V(mid, ye, reach), V(next * 0.55f, yt, next), V(-next * 0.55f, yt, next), tiles, White, n);
                    Q(V(mid, ye, reach), V(reach, ye + up, reach), V(next, yt, next), V(next * 0.55f, yt, next), tiles, White, n);
                    Q(V(reach, ye + up - 0.06f, reach), V(-reach, ye + up - 0.06f, reach), V(-r, y + walls - 0.35f, r), V(r, y + walls - 0.35f, r), under, White, -Vector3.UnitY);
                }
                y += tall;
            }
            var pole = kit.Face($"mon.a.tower.mast.{of}", 4, 16, c => { c.Rect(0, 0, 4, 16, DojoGilt); c.VLine(3, 0, 16, PixelCanvas.Shadow(DojoGilt, 0.4f)); });
            Lathe(0, 0, new[] { (0.16f, y - 0.4f), (0.1f, y + mast * 0.6f), (0.02f, y + mast) }, 6, pole, White);
            foreach (float t in new[] { 0.15f, 0.32f, 0.48f }) Lathe(0, 0, new[] { (0.1f, y + mast * t), (0.36f - t * 0.3f, y + mast * (t + 0.03f)), (0.1f, y + mast * (t + 0.08f)) }, 8, pole, White);
        }

        /// <summary>A storey's face: its wall between corner posts and beams, a slit window lit after dark either side of its middle, and on the ground the shut door under its sign.</summary>
        private Art FistStorey(string of, int storey, float wM, float hM, Color wall, Color trim, Color glow, bool door, bool waters)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.a.tower.{of}.{storey}.{(door ? 1 : 0)}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, wall);
                for (int yy = 8; yy < th; yy += 8)
                {
                    c.HLine(0, yy, tw, PixelCanvas.Shadow(wall, 0.18f));
                    for (int x = (yy / 8 % 2) * 8; x < tw; x += 16) c.VLine(x, yy - 8, 8, PixelCanvas.Shadow(wall, 0.12f));
                }
                void Beam(int x, int yy, int ww, int hh)
                {
                    c.Rect(x, yy, ww, hh, trim);
                    c.HLine(x, yy, ww, PixelCanvas.Light1(trim, 0.3f));
                    c.HLine(x, yy + hh - 1, ww, PixelCanvas.Shadow(trim, 0.35f));
                }
                Beam(0, 0, tw, 6);
                Beam(0, th - 5, tw, 5);
                c.Rect(0, 0, 5, th, trim); c.Rect(tw - 5, 0, 5, th, trim);
                int cx = tw / 2;
                int winTop = Math.Max(10, th / 4), winH = Math.Max(10, th / 3), off = tw / 4;
                foreach (int x in new[] { cx - off, cx + off })
                {
                    c.Rect(x - 4, winTop - 2, 8, winH + 4, trim);
                    for (int yy = 0; yy < winH; yy++) for (int xx = -2; xx < 2; xx++) c.SetRaw(x + xx, winTop + yy, new Color(glow.R, glow.G, glow.B, ArtSheet.PublicLight));
                    c.HLine(x - 2, winTop + winH / 2, 4, trim);
                }
                if (!door) return;
                int dw = Math.Max(20, tw / 7), dh = Math.Min(th - 14, dw * 3 / 2), dx = cx - dw / 2, dy = th - dh;
                c.Rect(dx - 4, dy - 4, dw + 8, dh + 4, trim);
                c.Rect(dx, dy, dw, dh, PixelCanvas.Shadow(wall, waters ? 0.35f : 0.15f));
                c.VLine(cx, dy, dh, PixelCanvas.Shadow(wall, 0.7f));
                // The carving: a fist, or an open hand
                var gold = DojoGilt;
                int my = dy + dh * 2 / 5;
                if (waters)
                {
                    c.Rect(cx - 5, my, 10, 7, gold);
                    for (int i = 0; i < 4; i++) c.Rect(cx - 5 + i * 3 - (i > 1 ? 1 : 0), my - 8 + (i is 0 or 3 ? 2 : 0), 2, 8, gold);
                    c.Rect(cx + 5, my - 2, 2, 5, gold);
                }
                else
                {
                    for (int i = 0; i < 4; i++) c.Rect(cx - 6 + i * 3, my - 3, 2, 5, gold);
                    c.Rect(cx - 6, my + 3, 11, 5, gold);
                }
            });
        }

        private Art LacquerArt(float hM)
        {
            int th = Math.Min(Tx(hM), 128);
            return kit.Face($"mon.a.lacquer.{th}", 8, th, c =>
            {
                c.Rect(0, 0, 8, th, Lacquer);
                c.VLine(2, 0, th, LacquerLight);
                c.VLine(6, 0, th, LacquerDark);
                c.Rect(0, th - 6, 8, 6, GateTile);
            });
        }

        private Art LacquerBeam(float wM, float hM)
        {
            int tw = Math.Min(Math.Max(4, Tx(wM)), 256), th = Math.Max(4, Tx(hM));
            return kit.Face($"mon.a.beam.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, Lacquer);
                c.HLine(0, 0, tw, LacquerLight);
                c.HLine(0, th - 1, tw, LacquerDark);
            });
        }

        private Art GateTiles() => kit.Face("mon.a.tiles", 64, 12, c =>
        {
            c.Rect(0, 0, 64, 12, GateTile);
            for (int x = 0; x < 64; x += 4) { c.VLine(x, 0, 12, PixelCanvas.Shadow(GateTile, 0.35f)); c.VLine(x + 2, 0, 12, GateTileLight); }
            c.HLine(0, 11, 64, PixelCanvas.Shadow(GateTile, 0.5f));
        });
    }
}
