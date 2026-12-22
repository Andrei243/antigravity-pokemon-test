using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The town pieces (2026-12-19, Galar's villages and Paldea's towns made fuller; style guide, "Monuments", "Town pieces"):
/// what fills a street between its buildings, all our own: dry-stone walls and clipped hedges for a village of the
/// downs, market stalls, arcades, planters and washing lines for a hill town of the south, a station clock and
/// fingerposts for both. Each is a few boxes, since a map's buildings and monuments are one mesh drawn whole every frame.
/// </summary>
internal static partial class OpenMonumentArt
{
    private static readonly Color DryStone = new(150, 142, 124, 255);
    private static readonly Color DryStoneLight = new(186, 178, 156, 255);
    private static readonly Color DryStoneDark = new(104, 98, 86, 255);
    private static readonly Color Moss = new(104, 120, 70, 255);
    private static readonly Color HedgeLeaf = new(54, 98, 46, 255);
    private static readonly Color HedgeLight = new(86, 136, 62, 255);
    private static readonly Color HedgeDark = new(34, 68, 34, 255);
    private static readonly Color Whitewash = new(240, 232, 214, 255);
    private static readonly Color WhitewashShade = new(206, 194, 170, 255);
    private static readonly Color Terracotta = new(188, 98, 62, 255);
    private static readonly Color TerracottaDark = new(140, 66, 44, 255);
    private static readonly Color RailGreen = new(40, 74, 58, 255);

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- the downs

        /// <summary>A dry-stone wall: stones laid in rough courses along the width, a row of upright coping stones on its top.</summary>
        public void StoneWall()
        {
            float hw = w / 2f, height = MathF.Min(MathF.Max(0.6f, h), 1.4f), hd = MathF.Min(d / 2f, 0.35f);
            float body = height - 0.18f;
            var face = DryStoneFace(w, body);
            var end = DryStoneFace(2 * hd, body);
            Box(-hw, hw, -0.1f, body, -hd, hd, face, end, Flat(1, 1), White);
            // The coping: upright stones, a little narrower, darker on top
            var cope = kit.Face("mon.t.coping", 32, 8, c =>
            {
                c.Rect(0, 0, 32, 8, DryStoneDark);
                for (int x = 0; x < 32; x += 3)
                {
                    c.VLine(x, 0, 8, PixelCanvas.Shadow(DryStoneDark, 0.3f));
                    c.Rect(x + 1, 1, 1, 5, DryStone);
                }
            });
            Box(-hw, hw, body, height, -hd + 0.06f, hd - 0.06f, cope, cope, cope, White);
        }

        private Art DryStoneFace(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.t.drystone.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, DryStoneDark);
                uint s = (uint)(tw * 7919 + th * 104729) | 1u;
                uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
                for (int y = 0; y < th; y += 4)
                {
                    int x = -(int)(Next() % 6);
                    while (x < tw)
                    {
                        int len = 4 + (int)(Next() % 6), tall = 3 + (int)(Next() % 2);
                        var col = (Next() % 5) switch { 0 => DryStoneLight, 1 => Moss, 2 => PixelCanvas.Mix(DryStone, DryStoneDark, 0.3f), _ => DryStone };
                        c.Rect(x, y, len - 1, tall - 1, col);
                        c.HLine(x, y, len - 1, PixelCanvas.Light1(col, 0.3f));
                        x += len;
                    }
                }
            });
        }

        /// <summary>A clipped hedge: a box of leaves as long as the width, its top rounded off by a second narrower box.</summary>
        public void Hedge()
        {
            float hw = w / 2f, height = MathF.Min(MathF.Max(0.8f, h), 2f), hd = MathF.Min(d / 2f, 0.6f);
            var face = LeafFace(w, height);
            var end = LeafFace(2 * hd, height);
            var top = LeafFace(w, 2 * hd);
            Box(-hw, hw, -0.1f, height - 0.2f, -hd, hd, face, end, null, White);
            Box(-hw + 0.08f, hw - 0.08f, height - 0.2f, height, -hd + 0.12f, hd - 0.12f, face, end, top, White);
            // The shoulders between the two, sloped so the top reads round
            Q(new(-hw, height - 0.2f, hd), new(hw, height - 0.2f, hd), new(hw - 0.08f, height - 0.08f, hd - 0.12f), new(-hw + 0.08f, height - 0.08f, hd - 0.12f), top, White, Vector3.Normalize(new Vector3(0, 1, 1)));
            Q(new(hw, height - 0.2f, -hd), new(-hw, height - 0.2f, -hd), new(-hw + 0.08f, height - 0.08f, -hd + 0.12f), new(hw - 0.08f, height - 0.08f, -hd + 0.12f), top, White, Vector3.Normalize(new Vector3(0, 1, -1)));
        }

        private Art LeafFace(float wM, float hM)
        {
            int tw = Math.Min(Tx(wM), 256), th = Math.Min(Tx(hM), 64);
            return kit.Face($"mon.t.leaves.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, HedgeLeaf);
                uint s = (uint)(tw * 31 + th * 17) | 1u;
                uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
                for (int i = 0; i < tw * th / 5; i++)
                {
                    int x = (int)(Next() % (uint)tw), y = (int)(Next() % (uint)th);
                    c.Rect(x, y, 2, 1, Next() % 3 == 0 ? HedgeDark : HedgeLight);
                }
            });
        }

        /// <summary>A station clock: a fluted iron post in the railway's green, a drum of four white faces with hands, a finial.</summary>
        public void StationClock()
        {
            var green = kit.Face("mon.t.railgreen", 8, 8, c => { c.Rect(0, 0, 8, 8, RailGreen); c.VLine(1, 0, 8, PixelCanvas.Light1(RailGreen, 0.3f)); });
            Lathe(0, 0, new[] { (0.26f, 0f), (0.26f, 0.3f), (0.14f, 0.8f), (0.09f, 1.0f) }, 8, green, White);
            Lathe(0, 0, new[] { (0.085f, 1.0f), (0.07f, 3.0f) }, 6, green, White);
            var face = kit.Face("mon.t.clockface", 24, 24, c =>
            {
                c.Rect(0, 0, 24, 24, RailGreen);
                c.Disc(11.5f, 11.5f, 10.5f, new Color(246, 242, 228, 255));
                for (int i = 0; i < 12; i++)
                {
                    float a = MathF.Tau * i / 12;
                    c.SetRaw((int)MathF.Round(11.5f + MathF.Sin(a) * 9f), (int)MathF.Round(11.5f - MathF.Cos(a) * 9f), Iron);
                }
                c.Line(12, 12, 12, 5, Iron);
                c.Line(12, 12, 17, 14, Iron);
            });
            float y0 = 3.0f, y1 = 3.7f, r = 0.35f;
            Box(-r, r, y0, y1, -r, r, face, face, green, White, back: face, bottom: true);
            Lathe(0, 0, new[] { (r + 0.05f, y1), (0.08f, y1 + 0.3f), (0.02f, y1 + 0.55f) }, 8, green, White);
        }

        /// <summary>A fingerpost: a white post, three arms at different heights pointing three ways, a round cap.</summary>
        public void Signpost()
        {
            var paint = kit.Face("mon.t.signwhite", 8, 8, c => { c.Rect(0, 0, 8, 8, Whitewash); c.VLine(0, 0, 8, WhitewashShade); });
            var arm = kit.Face("mon.t.signarm", 32, 8, c =>
            {
                c.Rect(0, 0, 32, 8, Whitewash);
                c.HLine(0, 7, 32, WhitewashShade);
                // Lettering too small to read: dark strokes in a row
                for (int x = 4; x < 28; x += 3) c.Rect(x, 3, 2, 2, new Color(40, 40, 46, 255));
            });
            Box(-0.07f, 0.07f, -0.2f, 2.6f, -0.07f, 0.07f, paint, paint, paint, White);
            Lathe(0, 0, new[] { (0.1f, 2.6f), (0.1f, 2.68f), (0.02f, 2.78f) }, 6, paint, White);
            (float Y, float Turn)[] arms = { (2.3f, 0f), (2.0f, 2.1f), (1.7f, -1.9f) };
            foreach (var (y, turn) in arms)
            {
                var dir = new Vector3(MathF.Cos(turn), 0, MathF.Sin(turn));
                var side = new Vector3(-dir.Z, 0, dir.X) * 0.03f;
                var a = dir * 0.07f; var b = dir * 0.85f; var up = new Vector3(0, 0.2f, 0); var low = new Vector3(0, y, 0);
                Q(low + a + side, low + b + side, low + b + side + up, low + a + side + up, arm, White, Vector3.Normalize(side));
                Q(low + b - side, low + a - side, low + a - side + up, low + b - side + up, arm, White, -Vector3.Normalize(side));
                Q(low + a + side + up, low + b + side + up, low + b - side + up, low + a - side + up, paint, White, Vector3.UnitY);
            }
        }

        // ---------------------------------------------------------------- the south

        /// <summary>A market stall: a trestle and crates of produce, four posts, an awning striped in one of four colours sloping to the front.</summary>
        public void MarketStall()
        {
            float hw = MathF.Min(w / 2f, 2f) - 0.1f, hd = MathF.Min(d / 2f, 1.3f) - 0.1f;
            int look = Math.Abs((int)(w * 13 + d * 7)) % 4;
            var wood = CTimberArt();
            foreach (float x in new[] { -hw, hw })
                foreach (float z in new[] { -hd, hd })
                    Box(x - 0.05f, x + 0.05f, 0, z > 0 ? 2.25f : 2.6f, z - 0.05f, z + 0.05f, wood, wood, wood, White);
            // The trestle, its front board, and the crates on it
            Box(-hw + 0.1f, hw - 0.1f, 0.8f, 0.9f, -hd + 0.2f, hd - 0.1f, wood, wood, wood, White, bottom: true);
            Box(-hw + 0.1f, hw - 0.1f, 0.15f, 0.8f, hd - 0.14f, hd - 0.1f, wood, wood, null, White);
            Color[][] goods =
            {
                new[] { new Color(214, 54, 44, 255), new Color(236, 120, 40, 255), new Color(240, 200, 60, 255) },
                new[] { new Color(96, 156, 60, 255), new Color(170, 60, 120, 255), new Color(240, 220, 150, 255) },
                new[] { new Color(240, 160, 60, 255), new Color(200, 40, 50, 255), new Color(120, 170, 70, 255) },
            };
            int crates = Math.Max(2, (int)((2 * hw - 0.2f) / 0.75f));
            float cw = (2 * hw - 0.3f) / crates;
            for (int i = 0; i < crates; i++)
            {
                var g = goods[(i + look) % goods.Length];
                var fruit = kit.Face($"mon.t.goods{(i + look) % goods.Length}", 16, 16, c =>
                {
                    c.Rect(0, 0, 16, 16, PixelCanvas.Shadow(g[0], 0.4f));
                    for (int y = 0; y < 16; y += 3)
                        for (int x = (y / 3) % 2 * 2; x < 16; x += 4)
                        {
                            var col = g[(x / 4 + y / 3) % g.Length];
                            c.Rect(x, y, 3, 3, col);
                            c.SetRaw(x, y, PixelCanvas.Light1(col, 0.45f));
                        }
                });
                float x0 = -hw + 0.15f + i * cw;
                Box(x0, x0 + cw - 0.05f, 0.9f, 1.12f, -hd + 0.25f, hd - 0.2f, wood, wood, null, White);
                Box(x0 + 0.03f, x0 + cw - 0.08f, 1.12f, 1.18f, -hd + 0.28f, hd - 0.23f, null, null, fruit, White);
            }
            // The awning: a striped cloth from high at the back to low at the front, its edge hanging as a frill
            Color[] stripes = { new(196, 46, 44, 255), new(40, 110, 160, 255), new(46, 130, 84, 255), new(222, 150, 30, 255) };
            var cloth = stripes[look];
            var awning = kit.Face($"mon.t.awning{look}", 32, 16, c =>
            {
                for (int x = 0; x < 32; x++) c.VLine(x, 0, 16, (x / 4) % 2 == 0 ? cloth : new Color(246, 240, 226, 255));
            });
            float back = 2.6f, front = 2.25f, over = 0.35f;
            var nrm = Vector3.Normalize(new Vector3(0, 2 * hd, back - front));
            Q(new(-hw - 0.15f, front, hd + over), new(hw + 0.15f, front, hd + over), new(hw + 0.15f, back, -hd - 0.1f), new(-hw - 0.15f, back, -hd - 0.1f), awning, White, nrm);
            Q(new(hw + 0.15f, front, hd + over), new(-hw - 0.15f, front, hd + over), new(-hw - 0.15f, back, -hd - 0.1f), new(hw + 0.15f, back, -hd - 0.1f), awning, PixelCanvas.Shadow(White, 0.3f), -nrm);
            var frill = kit.Face($"mon.t.frill{look}", 32, 4, c =>
            {
                for (int x = 0; x < 32; x++) c.VLine(x, 0, (x % 4 == 1 || x % 4 == 2) ? 4 : 3, (x / 4) % 2 == 0 ? cloth : new Color(246, 240, 226, 255));
            });
            Box(-hw - 0.15f, hw + 0.15f, front - 0.25f, front, hd + over - 0.01f, hd + over, frill, null, null, White);
        }

        /// <summary>An arcade: round arches in a whitewashed front, a tiled lean-to roof over the walk, a back wall of shopfronts.</summary>
        public void Arcade()
        {
            float hw = w / 2f, hd = d / 2f, height = MathF.Min(MathF.Max(3.6f, h), 5f);
            float roofAt = height - 0.6f;
            int bays = Math.Max(1, (int)MathF.Round(w / 3.2f));
            int tw = Tx(w), th = Tx(roofAt);
            // The front: whitewash with each bay's arch cut out of it
            var front = kit.Face($"mon.t.arcade.{tw}.{th}.{bays}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, Whitewash);
                c.HLine(0, 0, tw, WhitewashShade);
                c.Rect(0, th - 3, tw, 3, WhitewashShade);
                float bay = tw / (float)bays;
                int pier = Math.Max(5, (int)(bay * 0.18f));
                int spring = th - Tx(2.4f), r = (int)((bay - pier) / 2f);
                for (int b = 0; b < bays; b++)
                {
                    int x0 = (int)(b * bay) + pier / 2, x1 = (int)((b + 1) * bay) - pier / 2;
                    float cx = (x0 + x1) / 2f;
                    for (int y = 0; y < th - 1; y++)
                        for (int x = x0; x < x1; x++)
                        {
                            bool open = y >= spring || (y >= spring - r && MathF.Pow(x - cx + 0.5f, 2) + MathF.Pow(y - spring, 2) <= r * r);
                            if (open) c.SetRaw(x, y, new Color(0, 0, 0, 0));
                        }
                    // the arch's voussoirs, a thin band of shade round its head
                    for (int i = 0; i <= 24; i++)
                    {
                        float a = MathF.PI * i / 24;
                        int x = (int)MathF.Round(cx - MathF.Cos(a) * (r + 1)), y = (int)MathF.Round(spring - MathF.Sin(a) * (r + 1));
                        if (x >= 0 && x < tw && y >= 0) c.SetRaw(x, y, WhitewashShade);
                    }
                }
            });
            var plain = kit.Face("mon.t.whitewash", 8, 8, c => { c.Rect(0, 0, 8, 8, Whitewash); c.SetRaw(3, 4, WhitewashShade); });
            Box(-hw, hw, -0.1f, roofAt, hd - 0.4f, hd, front, plain, plain, White, back: front);
            // The back wall's shopfronts: dark doorways and windows under small awnings, each bay its own colour
            int bh = Tx(roofAt);
            var shops = kit.Face($"mon.t.shopfronts.{tw}.{bh}.{bays}", tw, bh, c =>
            {
                c.Rect(0, 0, tw, bh, PixelCanvas.Mix(Whitewash, Terracotta, 0.12f));
                Color[] cloths = { new(196, 46, 44, 255), new(40, 110, 160, 255), new(46, 130, 84, 255), new(222, 150, 30, 255) };
                float bay = tw / (float)bays;
                for (int b = 0; b < bays; b++)
                {
                    int cx = (int)((b + 0.5f) * bay);
                    int doorW = Tx(1.1f), doorH = Tx(2.2f);
                    c.Rect(cx - doorW / 2, bh - doorH, doorW, doorH, new Color(70, 50, 40, 255));
                    c.Rect(cx - doorW / 2 + 2, bh - doorH + 2, doorW - 4, doorH / 2, new Color((byte)232, (byte)196, (byte)120, ArtSheet.PublicLight));
                    var cl = cloths[b % cloths.Length];
                    for (int x = cx - doorW; x < cx + doorW; x++) c.VLine(x, bh - doorH - 8, 6, (x / 3) % 2 == 0 ? cl : Whitewash);
                }
            });
            Box(-hw, hw, -0.1f, roofAt, -hd, -hd + 0.3f, shops, plain, null, White, back: plain);
            // The floor of the walk under it, and the tiled roof from the back wall down to the front's top
            var tiles = TileArt();
            var nrm = Vector3.Normalize(new Vector3(0, d, height - roofAt));
            Q(new(-hw - 0.2f, roofAt, hd + 0.35f), new(hw + 0.2f, roofAt, hd + 0.35f), new(hw + 0.2f, height, -hd), new(-hw - 0.2f, height, -hd), tiles, White, nrm);
            Q(new(hw + 0.2f, roofAt, hd + 0.35f), new(-hw - 0.2f, roofAt, hd + 0.35f), new(-hw - 0.2f, height, -hd), new(hw + 0.2f, height, -hd), plain, PixelCanvas.Shadow(White, 0.4f), -nrm);
        }

        /// <summary>A planter: a square terracotta box, a rim of darker clay, a round clipped shrub in its soil.</summary>
        public void Planter()
        {
            float r = MathF.Min(MathF.Min(w, d) / 2f, 1.2f);
            var clay = kit.Face("mon.t.clay", 16, 16, c =>
            {
                c.Rect(0, 0, 16, 16, Terracotta);
                c.HLine(0, 0, 16, TerracottaDark);
                c.HLine(0, 15, 16, TerracottaDark);
                c.VLine(0, 0, 16, PixelCanvas.Light1(Terracotta, 0.2f));
            });
            var soil = kit.Face("mon.t.soil", 8, 8, c => { c.Rect(0, 0, 8, 8, new Color(84, 60, 44, 255)); c.SetRaw(2, 3, new Color(110, 84, 60, 255)); });
            Box(-r, r, -0.1f, 0.6f, -r, r, clay, clay, null, White);
            Box(-r + 0.08f, r - 0.08f, 0.52f, 0.55f, -r + 0.08f, r - 0.08f, null, null, soil, White);
            var leaves = LeafFace(1, 1);
            Lathe(0, 0, new[] { (r * 0.55f, 0.5f), (r * 0.8f, 0.85f), (r * 0.7f, 1.25f), (r * 0.3f, 1.5f), (0.04f, 1.56f) }, 10, leaves, White);
        }

        /// <summary>A washing line: two posts at the width's ends, a line between them, cloths of many colours pegged along it.</summary>
        public void WashingLine()
        {
            float hw = w / 2f;
            var wood = CTimberArt();
            foreach (float x in new[] { -hw + 0.06f, hw - 0.06f })
                Box(x - 0.05f, x + 0.05f, -0.2f, 1.95f, -0.05f, 0.05f, wood, wood, wood, White);
            Box(-hw, hw, 1.86f, 1.88f, -0.01f, 0.01f, IronArt(), IronArt(), IronArt(), White);
            Color[] colours = { new(244, 242, 236, 255), new(70, 110, 170, 255), new(200, 70, 70, 255), new(232, 200, 90, 255), new(120, 170, 120, 255), new(244, 242, 236, 255) };
            int n = Math.Max(2, (int)(w / 0.85f));
            float step = (w - 0.4f) / n;
            for (int i = 0; i < n; i++)
            {
                var col = colours[(i * 5 + (int)(w * 3)) % colours.Length];
                var cloth = kit.Face($"mon.t.cloth{(i * 5 + (int)(w * 3)) % colours.Length}", 8, 8, c => { c.Rect(0, 0, 8, 8, col); c.HLine(0, 0, 8, PixelCanvas.Shadow(col, 0.2f)); });
                float x0 = -hw + 0.25f + i * step, x1 = x0 + step * (0.55f + 0.3f * ((i * 7) % 3) / 2f);
                float drop = 0.55f + 0.25f * ((i * 3) % 4) / 3f;
                Q(new(x0, 1.86f - drop, 0.01f), new(x1, 1.86f - drop, 0.01f), new(x1, 1.86f, 0.01f), new(x0, 1.86f, 0.01f), cloth, White, Vector3.UnitZ);
                Q(new(x1, 1.86f - drop, -0.01f), new(x0, 1.86f - drop, -0.01f), new(x0, 1.86f, -0.01f), new(x1, 1.86f, -0.01f), cloth, PixelCanvas.Shadow(White, 0.15f), -Vector3.UnitZ);
            }
        }
    }
}
