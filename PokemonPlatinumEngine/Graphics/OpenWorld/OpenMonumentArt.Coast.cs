using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The coast's and the delta's pieces (plan 46, the CP fixes; style guide, "Open world", "Monuments", "The coast and the
/// delta"): Pescărușa's old casino in the capital's limestone under a flat roof and a patina dome, its harbour (a quay
/// wall of grey stone, a timber jetty, iron bollards, fishing boats afloat) and the delta's reeds and the Ielele's ring
/// trodden in the meadow. Our own: no real building or boat copied. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    // The harbour's grey stone, its weed and the boats' colours (style guide, "The coast and the delta")
    private static readonly Color QuayStone = new(148, 144, 136, 255);
    private static readonly Color QuayLight = new(184, 180, 170, 255);
    private static readonly Color QuayShade = new(102, 98, 92, 255);
    private static readonly Color Weed = new(58, 78, 52, 255);
    private static readonly Color Plank = new(132, 98, 66, 255);
    private static readonly Color PlankLight = new(166, 130, 90, 255);
    private static readonly Color PlankDark = new(84, 60, 40, 255);
    private static readonly Color HullGreen = new(44, 92, 58, 255);
    private static readonly Color HullWhite = new(232, 230, 220, 255);
    private static readonly Color HullRed = new(168, 52, 42, 255);
    private static readonly Color Reed = new(138, 170, 84, 255);
    private static readonly Color ReedLight = new(192, 206, 120, 255);
    private static readonly Color ReedDry = new(212, 194, 132, 255);
    private static readonly Color Cattail = new(104, 66, 40, 255);
    private static readonly Color SignBlue = new(38, 66, 104, 255);
    private static readonly Color Gilt = new(222, 186, 92, 255);

    /// <summary>The kinds that stand on their box's bottom rather than on the ground found under them (in or over water).</summary>
    private static bool StandsOnItsBox(OpenMonumentKind kind) =>
        kind is OpenMonumentKind.QuayWall or OpenMonumentKind.Jetty or OpenMonumentKind.Boat or OpenMonumentKind.LairFront or OpenMonumentKind.TerariumDome or OpenMonumentKind.ReedTower or OpenMonumentKind.CragFace
            || OfTheCaves(kind);

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- the casino

        /// <summary>The old casino: two storeys of the limestone (a rusticated ground storey of arched windows, a tall one of
        /// arched windows over it, every pane lit after dark), a projecting centre with its door and a blue sign band in gilt
        /// letters, a flat roof behind a cornice and a balustrade, and a patina dome on a drum of round windows over the
        /// centre, a lantern on top.</summary>
        public void Casino()
        {
            float hw = w / 2f, hd = d / 2f;
            const float ground = 5f, first = 5.2f;
            float body = ground + first;
            float centre = MathF.Min(6f, hw * 0.32f);
            const float forward = 1.6f;
            var storeys = new[] { new Storey(ground, Opening.Arched, true), new Storey(first, Opening.TallArched, false) };
            // The body: its front either side of the centre, set back from the box's front by the centre's projection, its
            // sides and its back
            float wing = hw - centre, front = hd - forward;
            var wingFace = Facade($"casinowing{(int)wing}", wing, body, storeys, MathF.Max(2, MathF.Round(wing / 3.3f)));
            var sideFace = Facade($"casinoside{(int)(front + hd)}", front + hd, body, storeys, MathF.Max(3, MathF.Round((front + hd) / 3.4f)));
            var backFace = Facade($"casinoback{(int)w}", w, body, storeys, MathF.Max(4, MathF.Round(w / 3.6f)));
            Box(-hw, -centre, 0, body, -hd, front, wingFace, null, null, White, back: Flat(1, 1));
            Box(centre, hw, 0, body, -hd, front, wingFace, null, null, White, back: Flat(1, 1));
            Q(new(-hw, 0, -hd), new(-hw, 0, front), new(-hw, body, front), new(-hw, body, -hd), sideFace, White, -Vector3.UnitX);
            Q(new(hw, 0, front), new(hw, 0, -hd), new(hw, body, -hd), new(hw, body, front), sideFace, White, Vector3.UnitX);
            Q(new(hw, 0, -hd), new(-hw, 0, -hd), new(-hw, body, -hd), new(hw, body, -hd), backFace, White, -Vector3.UnitZ);
            // The flat roof behind its cornice and balustrade
            Box(-hw, hw, body - 0.01f, body, -hd, front, null, null, RoofArt(), White);
            Cornice(-hw - 0.3f, hw + 0.3f, body, body + 0.6f, -hd - 0.3f, front + 0.3f);
            Balustrade(-hw, hw, body + 0.6f, -hd, front, 1.0f);
            // The projecting centre: a storey and a half higher, its door, the sign band over the door
            float centreTop = body + 1.6f;
            var centreFace = Facade("casinocentre", 2 * centre, body, new[]
            {
                new Storey(ground, Opening.Arched, true, Door: true), new Storey(first, Opening.TallArched, false)
            }, 3);
            var centreSide = Ashlar(forward + 0.5f, centreTop);
            Box(-centre, centre, 0, body, front - 0.5f, hd, centreFace, centreSide, null, White, back: null);
            // The sign: a blue band in a stone frame, the name in gilt letters
            const string name = "CAZINOU";
            var sign = kit.Face("mon.casino.sign", Tx(2 * centre), Tx(1.6f), c =>
            {
                int tw = Tx(2 * centre), th = Tx(1.6f);
                c.Rect(0, 0, tw, th, Stone);
                c.HLine(0, 0, tw, StoneLight);
                c.HLine(0, th - 1, tw, StoneShade);
                c.Rect(4, 4, tw - 8, th - 8, SignBlue);
                int scale = Math.Max(1, Math.Min((th - 12) / Pix.TextHeight, (tw - 16) / Math.Max(1, Pix.TextWidth(name))));
                int x = (tw - Pix.TextWidth(name, scale)) / 2, y = (th - Pix.TextHeight * scale) / 2;
                Pix.Text(c, x + 1, y + 1, name, PixelCanvas.Shadow(SignBlue, 0.4f), scale);
                Pix.Text(c, x, y, name, Gilt, scale);
            });
            Box(-centre, centre, body, centreTop, front - 0.5f, hd, sign, Ashlar(forward + 0.5f, centreTop - body), Flat(1, 1), White, back: null);
            Cornice(-centre - 0.35f, centre + 0.35f, centreTop, centreTop + 0.55f, front - 0.6f, hd + 0.35f);
            // The dome on its drum over the centre, a little back from the front
            float cz = front - MathF.Min(5f, d * 0.22f);
            float r = MathF.Min(4.2f, centre * 0.75f);
            float drum0 = body + 0.6f, drumTop = drum0 + 3.4f;
            Lathe(0, cz, new[] { (r, drum0), (r, drumTop) }, 20, DrumArt(2 * MathF.PI * r / 20f, drumTop - drum0), White);
            Lathe(0, cz, new[] { (r + 0.35f, drumTop), (r + 0.35f, drumTop + 0.5f) }, 20, CorniceArt(2 * MathF.PI * (r + 0.35f) / 20f, 0.5f), White);
            var rings = new (float, float)[9];
            for (int i = 0; i < rings.Length; i++)
            {
                float t = MathF.PI / 2f * i / (rings.Length - 1);
                rings[i] = (MathF.Max(0.7f, (r + 0.15f) * MathF.Cos(t)), drumTop + 0.5f + r * 1.15f * MathF.Sin(t));
            }
            Lathe(0, cz, rings, 20, DomeArt(), White);
            float lantern = drumTop + 0.5f + r * 1.15f;
            Lathe(0, cz, new[] { (0.7f, lantern - 0.1f), (0.7f, lantern + 1.3f) }, 8, LanternArt(), White);
            Lathe(0, cz, new[] { (0.9f, lantern + 1.3f), (0.15f, lantern + 2.1f), (0.04f, lantern + 2.6f) }, 8, DomeArt(), White);
        }

        /// <summary>A flat roof's top: the limestone's leads, grey and seamed.</summary>
        private Art RoofArt() => kit.Face("mon.casino.roof", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, new Color(150, 150, 146, 255));
            for (int x = 0; x < 16; x += 8) c.VLine(x, 0, 16, new Color(118, 118, 114, 255));
            c.HLine(0, 7, 16, new Color(170, 170, 164, 255));
        });

        // ---------------------------------------------------------------- the harbour

        /// <summary>Courses of the harbour's grey stone (0.6 m, blocks 1 to 1.6 m), the bottom <paramref name="weedM"/> metres green with weed.</summary>
        private Art QuayFace(string key, float wM, float hM, float weedM, bool rings)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.q.{key}.{tw}x{th}.{(rings ? 1 : 0)}", tw, th, c =>
            {
                int course = (int)(0.6f * T);
                uint s = (uint)(tw * 977 + th * 31 + key.Length);
                uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
                int weedRow = th - Tx(weedM);
                for (int y = th; y > 0; y -= course)
                {
                    int top = Math.Max(0, y - course);
                    int x = -(int)(Next() % (uint)course);
                    while (x < tw)
                    {
                        int len = (int)(1.0f * T) + (int)(Next() % (uint)(0.6f * T));
                        int bx = Math.Max(0, x), bw = Math.Min(tw, x + len - 1) - bx;
                        if (bw > 0)
                        {
                            int j = (int)(Next() % 13) - 6;
                            var tone = new Color((byte)Math.Clamp(QuayStone.R + j, 0, 255), (byte)Math.Clamp(QuayStone.G + j, 0, 255), (byte)Math.Clamp(QuayStone.B + j, 0, 255), (byte)255);
                            if (top >= weedRow) tone = PixelCanvas.Mix(tone, Weed, 0.7f);
                            else if (y > weedRow - 6) tone = PixelCanvas.Mix(tone, Weed, 0.35f);
                            c.Rect(bx, top, bw, y - top - 1, tone);
                            c.HLine(bx, top, bw, PixelCanvas.Mix(tone, QuayLight, 0.5f));
                            c.HLine(bx, y - 2, bw, PixelCanvas.Mix(tone, QuayShade, 0.5f));
                        }
                        x += len;
                    }
                    c.HLine(0, y - 1, tw, QuayShade);
                }
                if (!rings) return;
                // Iron mooring rings every eight metres a metre under the coping, and a ladder of iron rungs in the middle
                for (int rx = (int)(4 * T); rx < tw - 8; rx += (int)(8 * T))
                {
                    int ry = Tx(1.0f);
                    for (int a = 0; a < 16; a++)
                    {
                        float t = MathF.Tau * a / 16;
                        c.SetRaw(rx + (int)MathF.Round(MathF.Cos(t) * 3), ry + 3 + (int)MathF.Round(MathF.Sin(t) * 3), Iron);
                    }
                    c.Rect(rx - 1, ry - 1, 3, 2, Iron);
                }
                int lx = tw / 2;
                c.VLine(lx - 6, 0, th, Iron);
                c.VLine(lx + 6, 0, th, Iron);
                for (int ly = 4; ly < th; ly += 5) c.HLine(lx - 6, ly, 13, PixelCanvas.Light1(Iron, 0.15f));
            });
        }

        /// <summary>A quay wall along its box's width: grey stone from its box's bottom (under the water) to its top, weed
        /// along its foot, rings and a ladder on its front (the sea's side), a coping of lighter stone standing out over it.</summary>
        public void QuayWall()
        {
            float hw = w / 2f, hd = d / 2f;
            float top = MathF.Max(1f, h - 0.3f);
            var front = QuayFace("front", w, top, MathF.Min(top, 1.6f), rings: true);
            var end = QuayFace("end", d, top, MathF.Min(top, 1.6f), rings: false);
            // Its top flagged in big slabs, level with the town behind it
            var flags = kit.Face("mon.q.flags", 32, 32, c =>
            {
                c.Rect(0, 0, 32, 32, QuayStone);
                for (int y = 0; y < 32; y += 16)
                {
                    c.HLine(0, y, 32, QuayShade);
                    for (int x = (y / 16) * 12; x < 32; x += 24) c.VLine(x, y, 16, QuayShade);
                }
                c.SetRaw(5, 6, QuayLight); c.SetRaw(21, 23, QuayLight); c.SetRaw(27, 4, QuayShade);
            });
            Box(-hw, hw, 0, top, -hd, hd, front, end, flags, White, back: null);
            // The coping: a kerb of dressed stone along the front edge, a little proud of the face, lit on top
            var cope = kit.Face("mon.q.cope", 16, 8, c =>
            {
                c.Rect(0, 0, 16, 8, QuayLight);
                c.HLine(0, 0, 16, PixelCanvas.Light1(QuayLight, 0.3f));
                c.HLine(0, 7, 16, QuayShade);
                c.VLine(15, 0, 8, QuayShade);
            });
            Box(-hw, hw, top, top + 0.3f, hd - 0.7f, hd + 0.15f, cope, cope, cope, White, bottom: true);
        }

        /// <summary>A jetty: a deck of planks at its box's top on rows of piles down to its box's bottom, its edges framed.</summary>
        public void Jetty()
        {
            float hw = w / 2f, hd = d / 2f;
            const float deck = 0.25f;
            float top = h;
            var planks = kit.Face("mon.q.planks", 32, 32, c =>
            {
                for (int y = 0; y < 32; y += 4)
                {
                    var tone = (y / 4) % 3 == 0 ? PlankLight : (y / 4) % 3 == 1 ? Plank : PixelCanvas.Mix(Plank, PlankDark, 0.25f);
                    c.Rect(0, y, 32, 3, tone);
                    c.HLine(0, y + 3, 32, PlankDark);
                    c.SetRaw((y * 7) % 31, y + 1, PlankDark);
                }
            });
            var beam = kit.Face("mon.q.beam", 16, 8, c =>
            {
                c.Rect(0, 0, 16, 8, Plank);
                c.HLine(0, 0, 16, PlankLight);
                c.HLine(0, 7, 16, PlankDark);
            });
            // The deck with its planks across the jetty's length, and its edge beams
            Box(-hw, hw, top - deck, top, -hd, hd, beam, beam, planks, White, bottom: true);
            // Piles every three metres or so along both edges, tarred and green at the water
            var pile = kit.Face("mon.q.pile", 8, 32, c =>
            {
                c.Rect(0, 0, 8, 32, PlankDark);
                c.VLine(1, 0, 32, Plank);
                c.Rect(0, 22, 8, 10, PixelCanvas.Mix(PlankDark, Weed, 0.6f));
            });
            int n = Math.Max(2, (int)MathF.Round(w / 3f) + 1);
            for (int i = 0; i < n; i++)
            {
                float x = -hw + 0.2f + i * (w - 0.4f) / (n - 1);
                foreach (float z in new[] { -hd + 0.2f, hd - 0.2f })
                    Box(x - 0.16f, x + 0.16f, 0, top - deck, z - 0.16f, z + 0.16f, pile, pile, null, White);
            }
        }

        /// <summary>An iron bollard on a dressed stone: a waisted post with a cap, for the boats' ropes.</summary>
        public void Bollard()
        {
            Lathe(0, 0, new[] { (0.24f, -0.1f), (0.24f, 0.08f) }, 8, Flat(1, 1), White);
            Lathe(0, 0, new[] { (0.17f, 0.08f), (0.13f, 0.45f), (0.16f, 0.55f), (0.24f, 0.62f), (0.22f, 0.7f), (0.04f, 0.74f) }, 10, IronArt(), White);
        }

        /// <summary>A fishing boat afloat: its waterline on its box's bottom, a hull of planks in blue under a white band and a
        /// red rail, pointed at both ends, its floor and thwarts inside, a short mast; its length along its box's width.</summary>
        public void Boat()
        {
            float half = w / 2f - 0.1f, beam = MathF.Min(d / 2f - 0.1f, half * 0.34f);
            const float keel = -0.45f, rail = 0.75f, floor = -0.1f;
            const int stations = 10;
            var hull = kit.Face("mon.q.hull", 16, 32, c =>
            {
                c.Rect(0, 0, 16, 32, HullGreen);
                for (int y = 4; y < 32; y += 6) c.HLine(0, y, 16, PixelCanvas.Shadow(HullGreen, 0.25f));
                c.Rect(0, 0, 16, 9, HullWhite);
                c.HLine(0, 8, 16, PixelCanvas.Shadow(HullWhite, 0.3f));
                c.Rect(0, 0, 16, 2, HullRed);
                c.Rect(0, 27, 16, 5, PixelCanvas.Mix(HullGreen, Weed, 0.5f));
            });
            var inside = kit.Face("mon.q.inside", 16, 16, c =>
            {
                for (int y = 0; y < 16; y += 4) { c.Rect(0, y, 16, 3, Plank); c.HLine(0, y + 3, 16, PlankDark); }
            });
            float B(float t) => beam * MathF.Pow(MathF.Max(0f, MathF.Sin(MathF.PI * t)), 0.55f);
            for (int i = 0; i < stations; i++)
            {
                float t0 = (float)i / stations, t1 = (float)(i + 1) / stations;
                float x0 = -half + 2 * half * t0, x1 = -half + 2 * half * t1;
                float b0 = B(t0), b1 = B(t1);
                // The ends rise a little: the sheer
                float s0 = rail + 0.25f * MathF.Pow(2 * t0 - 1, 2), s1 = rail + 0.25f * MathF.Pow(2 * t1 - 1, 2);
                float k0 = keel * (0.4f + 0.6f * MathF.Sin(MathF.PI * t0)), k1 = keel * (0.4f + 0.6f * MathF.Sin(MathF.PI * t1));
                foreach (float side in new[] { 1f, -1f })
                {
                    var p00 = new Vector3(x0, k0, 0); var p10 = new Vector3(x1, k1, 0);
                    var p01 = new Vector3(x0, s0, side * b0); var p11 = new Vector3(x1, s1, side * b1);
                    var n = Vector3.Normalize(new Vector3(0, -0.25f, side));
                    // Outside, then the inside of the same plank in shade
                    if (side > 0) { Q(p00, p10, p11, p01, hull, White, n); Q(p10, p00, p01, p11, inside, PixelCanvas.Shadow(White, 0.3f), -n); }
                    else { Q(p10, p00, p01, p11, hull, White, n); Q(p00, p10, p11, p01, inside, PixelCanvas.Shadow(White, 0.3f), -n); }
                    // The rail on the gunwale
                    var r0 = p01 + new Vector3(0, 0.07f, 0); var r1 = p11 + new Vector3(0, 0.07f, 0);
                    if (side > 0) Q(p01, p11, r1, r0, inside, new Color(168, 52, 42, 255), Vector3.UnitZ * side);
                    else Q(p11, p01, r0, r1, inside, new Color(168, 52, 42, 255), Vector3.UnitZ * side);
                }
                // The floor of planks
                float fb0 = b0 * 0.8f, fb1 = b1 * 0.8f;
                Q(new(x0, floor, fb0), new(x1, floor, fb1), new(x1, floor, -fb1), new(x0, floor, -fb0), inside, PixelCanvas.Shadow(White, 0.15f), Vector3.UnitY);
            }
            // Two thwarts and a short mast
            foreach (float x in new[] { -half * 0.35f, half * 0.3f })
            {
                float bt = B((x + half) / (2 * half)) * 0.95f;
                Box(x - 0.15f, x + 0.15f, rail - 0.25f, rail - 0.15f, -bt, bt, inside, inside, inside, White, bottom: true);
            }
            Lathe(-half * 0.35f, 0, new[] { (0.07f, rail - 0.15f), (0.05f, rail + 2.4f) }, 6, WoodArt(), White);
        }

        // ---------------------------------------------------------------- the delta

        /// <summary>A reed's card: blades of green and dry straw and a few brown cattails, cut out of the art.</summary>
        private Art ReedArt(int look) => kit.Face($"mon.d.reed{look}", 32, 64, c =>
        {
            uint s = (uint)(look * 7919 + 13);
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            for (int i = 0; i < 16; i++)
            {
                int foot = 2 + (int)(Next() % 28);
                int topY = 4 + (int)(Next() % 26);
                int lean = (int)(Next() % 9) - 4;
                var col = (Next() % 4) switch { 0 => ReedDry, 1 => ReedLight, _ => Reed };
                c.Line(foot, 63, foot + lean, topY, col);
                if (i % 3 == 0) c.Line(foot + 1, 63, foot + lean + 1, topY + 2, PixelCanvas.Shadow(col, 0.2f));
                if (i % 8 == 0)
                {
                    // A cattail at the stem's top
                    int cx = foot + lean;
                    c.Rect(cx - 1, topY + 2, 3, 7, Cattail);
                    c.SetRaw(cx - 1, topY + 2, PixelCanvas.Light1(Cattail, 0.3f));
                }
            }
        });

        /// <summary>A bed of reeds over the ellipse in its box: clumps on a jittered grid, each three crossed cards, both sides drawn.</summary>
        public void Reeds()
        {
            float rx = w / 2f, rz = d / 2f;
            const float step = 1.1f;
            uint s = (uint)(Math.Round(w * 97) + Math.Round(d * 13) + 7);
            uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
            float R() => (Next() % 1000) / 1000f;
            for (float z = -rz; z <= rz; z += step)
                for (float x = -rx; x <= rx; x += step)
                {
                    float px = x + (R() - 0.5f) * step * 0.8f, pz = z + (R() - 0.5f) * step * 0.8f;
                    float e = (px * px) / (rx * rx) + (pz * pz) / (rz * rz);
                    if (e > 1f || R() > 0.6f) continue;
                    float height = 1.2f + R() * 0.9f * (1f - e * 0.5f), half = 0.55f + R() * 0.25f;
                    var art = ReedArt((int)(Next() % 3));
                    var tint = PixelCanvas.Mix(White, new Color(226, 232, 200, 255), R() * 0.4f);
                    float a0 = R() * MathF.PI;
                    for (int k = 0; k < 3; k++)
                    {
                        float a = a0 + k * MathF.PI / 3f;
                        var along = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * half;
                        var n = new Vector3(-MathF.Sin(a), 0, MathF.Cos(a));
                        var b0 = new Vector3(px, -0.05f, pz) - along; var b1 = new Vector3(px, -0.05f, pz) + along;
                        var up = new Vector3(0, height, 0);
                        Q(b0, b1, b1 + up, b0 + up, art, tint, n);
                        Q(b1, b0, b0 + up, b1 + up, art, tint, -n);
                    }
                }
        }

        /// <summary>The Ielele's ring: a band of reeds trodden flat and pale on the ellipse in its box (laid 3 cm over the
        /// ground, cut out of its art inside and out), small white mushrooms round its rim.</summary>
        public void FairyRing()
        {
            float r = MathF.Min(w, d) / 2f;
            float inner = MathF.Max(0.2f, 1f - 1.6f / r);
            var band = kit.Face($"mon.d.ring.{(int)(inner * 100)}", 64, 64, c =>
            {
                for (int y = 0; y < 64; y++)
                    for (int x = 0; x < 64; x++)
                    {
                        float dx = (x + 0.5f - 32) / 32f, dy = (y + 0.5f - 32) / 32f, rr = MathF.Sqrt(dx * dx + dy * dy);
                        if (rr > 1f || rr < inner) continue;
                        // Trodden straw lying round the ring, light and dark in short strokes along it
                        float ang = MathF.Atan2(dy, dx);
                        int stroke = (int)(ang * 20 + rr * 9) & 3;
                        var col = stroke switch { 0 => ReedDry, 1 => PixelCanvas.Mix(ReedDry, ReedLight, 0.5f), 2 => PixelCanvas.Light1(ReedDry, 0.25f), _ => PixelCanvas.Mix(ReedDry, Reed, 0.35f) };
                        c.SetRaw(x, y, col);
                    }
            });
            Disc(0, 0, r, 0.03f, 32, band, White);
            // The mushrooms on its rim
            int count = Math.Max(8, (int)(MathF.Tau * r / 1.3f));
            for (int i = 0; i < count; i++)
            {
                float a = MathF.Tau * (i + 0.5f) / count + MathF.Sin(i * 1.7f) * 0.08f;
                float mr = r * (i % 2 == 0 ? 1.02f : inner * 0.97f);
                float mx = MathF.Sin(a) * mr, mz = MathF.Cos(a) * mr;
                Lathe(mx, mz, new[] { (0.035f, 0f), (0.03f, 0.12f) }, 5, Flat(1, 1), White);
                Lathe(mx, mz, new[] { (0.11f, 0.11f), (0.08f, 0.17f), (0.01f, 0.19f) }, 6, Flat(1, 1), White);
            }
        }
    }
}
