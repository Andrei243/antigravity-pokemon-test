using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The wooden north's pieces (plan 46 · CP23, its second sitting; style guide, "Open world", "Monuments", "The wooden
/// north"): Zugrava's painted wall as panels a hand proud of the church's front (a tale on its deep blue, or the same
/// frame gone to bare plaster), the roots that climb out of the wall's foot, and the carved gate in Codrul Bătrân. All
/// our own: the spirit of the north's painted churches and carved gates, no real church or gate copied.
/// </summary>
internal static partial class OpenMonumentArt
{
    // The painted wall's colours (style guide, "The wooden north")
    private static readonly Color FrescoBlue = new(46, 82, 146, 255);
    private static readonly Color FrescoBlueDeep = new(30, 56, 108, 255);
    private static readonly Color FrescoOchre = new(150, 64, 42, 255);
    private static readonly Color FrescoOchreLight = new(188, 104, 66, 255);
    private static readonly Color FrescoGold = new(222, 182, 92, 255);
    private static readonly Color FrescoSkin = new(226, 186, 150, 255);
    private static readonly Color FrescoWhite = new(236, 230, 214, 255);
    private static readonly Color FrescoGreen = new(84, 120, 72, 255);
    private static readonly Color FrescoRed = new(176, 48, 42, 255);
    private static readonly Color Plaster = new(214, 204, 184, 255);
    private static readonly Color PlasterShade = new(184, 172, 150, 255);
    private static readonly Color RootBark = new(96, 70, 44, 255);
    private static readonly Color RootLight = new(132, 100, 66, 255);
    // The carved gate's oak and shingles
    private static readonly Color Oak = new(120, 84, 56, 255);
    private static readonly Color OakLight = new(156, 116, 80, 255);
    private static readonly Color OakDark = new(78, 54, 36, 255);
    private static readonly Color Shingle = new(112, 96, 80, 255);
    private static readonly Color ShingleDark = new(74, 62, 52, 255);

    /// <summary>
    /// Which tale a painted scene shows, by its name: one whose name speaks of the forest the old forest, of a plough the
    /// ploughman, anything else three haloed saints (so the wall's scene and its twin of another flag show the same).
    /// </summary>
    internal static int SceneOf(string name) =>
        name.Contains("forest", StringComparison.OrdinalIgnoreCase) ? 0 : name.Contains("plough", StringComparison.OrdinalIgnoreCase) ? 1 : 2;

    /// <summary>How high over the ground a painted panel's foot is, in metres: the wall's plinth shows under it.</summary>
    private const float FrescoFoot = 0.5f;

    private sealed partial class Mason
    {
        // ---------------------------------------------------------------- the painted wall

        /// <summary>The panel's frame and edges: red ochre with a lighter line along its top.</summary>
        private Art FrescoFrame() => kit.Face("mon.w.frame", 8, 8, c =>
        {
            c.Rect(0, 0, 8, 8, FrescoOchre);
            c.HLine(0, 0, 8, FrescoOchreLight);
            c.HLine(0, 7, 8, PixelCanvas.Shadow(FrescoOchre, 0.25f));
        });

        /// <summary>
        /// A painted scene: a panel a hand proud of the wall from <see cref="FrescoFoot"/> to its box's top, its front a
        /// tale on the deep blue (<see cref="SceneOf"/>), its edges the frame's ochre.
        /// </summary>
        public void FrescoScene(int scene) => Panel(FrescoArt(w, h - FrescoFoot, scene));

        /// <summary>The same panel with its scene lifted away: bare plaster in the frame, a ghost of the outlines.</summary>
        public void FrescoBlank() => Panel(BlankArt(w, h - FrescoFoot));

        private void Panel(Art front)
        {
            float hw = w / 2f, hd = MathF.Min(d / 2f, 0.12f);
            var frame = FrescoFrame();
            Box(-hw, hw, FrescoFoot, MathF.Max(FrescoFoot + 0.4f, h), -hd, hd, front, frame, frame, White, back: frame, bottom: true);
        }

        /// <summary>The painted front: an ochre border, the blue ground, a strip of earth, and one of three tales in figures.</summary>
        private Art FrescoArt(float wM, float hM, int scene)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.w.fresco.{scene}.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, FrescoOchre);
                c.Rect(2, 2, tw - 4, th - 4, FrescoBlue);
                // The blue deepens toward the top, in two bands a texel apart
                c.Rect(2, 2, tw - 4, Math.Max(1, th / 6), FrescoBlueDeep);
                // A gold line inside the border, and the earth the figures stand on
                c.HLine(3, 3, tw - 6, FrescoGold);
                int ground = th - 3 - Math.Max(3, th / 7);
                c.Rect(2, ground, tw - 4, th - 2 - ground, FrescoGreen);
                c.HLine(2, ground, tw - 4, PixelCanvas.Light1(FrescoGreen, 0.25f));
                switch (scene)
                {
                    case 0:
                        // The old forest: three trees of life, a figure walking among them
                        for (int i = 0; i < 3; i++) Tree(c, tw * (i * 2 + 1) / 6, ground, th / 2);
                        Figure(c, tw / 2 + tw / 12, ground, th * 2 / 5, FrescoWhite, halo: false);
                        break;
                    case 1:
                        // The ploughman: a figure behind a plough and an ox, the sun over them
                        Figure(c, tw / 3, ground, th * 2 / 5, FrescoRed, halo: false);
                        c.FlatEllipse(tw * 0.62f, ground - th * 0.12f, tw * 0.12f, th * 0.09f, OakLight);
                        c.Line(tw / 3 + 2, ground - 2, tw * 55 / 100, ground - th / 8, OakDark);
                        Sun(c, tw * 0.8f, th * 0.24f, Math.Max(2f, th * 0.07f));
                        break;
                    default:
                        // Three saints in a row, haloed
                        for (int i = 0; i < 3; i++)
                            Figure(c, tw * (i * 2 + 1) / 6, ground, th / 2, i == 1 ? FrescoRed : FrescoWhite, halo: true);
                        break;
                }
            });
        }

        /// <summary>The panel bare: plaster with a texel's shade round it and the faint lines of where figures were.</summary>
        private Art BlankArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Tx(hM);
            return kit.Face($"mon.w.blank.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, FrescoOchre);
                c.Rect(2, 2, tw - 4, th - 4, Plaster);
                c.HLine(2, 2, tw - 4, PlasterShade);
                c.VLine(2, 2, th - 4, PlasterShade);
                var ghost = PixelCanvas.Mix(Plaster, PlasterShade, 0.55f);
                int ground = th - 3 - Math.Max(3, th / 7);
                for (int i = 0; i < 3; i++)
                {
                    int x = tw * (i * 2 + 1) / 6;
                    c.VLine(x - 2, ground - th / 3, th / 3, ghost);
                    c.VLine(x + 2, ground - th / 3, th / 3, ghost);
                    c.SetRaw(x, ground - th / 3 - 3, ghost);
                }
                // A few flecks of the blue still holding at the edges
                uint s = (uint)(tw * 977 + th) | 1u;
                uint Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
                for (int i = 0; i < tw / 4; i++)
                {
                    int x = 2 + (int)(Next() % (uint)Math.Max(1, tw - 4)), y = Next() % 2 == 0 ? 3 + (int)(Next() % 3) : th - 4 - (int)(Next() % 3);
                    c.SetRaw(x, y, FrescoBlue);
                }
            });
        }

        /// <summary>A standing figure in the painters' way: a robe tapering to the ground, a face, perhaps a gold halo.</summary>
        private static void Figure(PixelCanvas c, int x, int foot, int tall, Color robe, bool halo)
        {
            int head = Math.Max(2, tall / 6);
            int top = foot - tall;
            c.FlatTri(x - tall / 5f, foot, x + tall / 5f, foot, x, top + head * 1.6f, robe);
            c.FlatTri(x - tall / 5f, foot, x, foot, x, top + head * 1.6f, PixelCanvas.Shadow(robe, 0.2f));
            if (halo) c.Disc(x, top + head, head + 1.5f, FrescoGold);
            c.Disc(x, top + head, head, FrescoSkin);
            c.SetRaw(x - 1, top + head, OakDark);
            c.SetRaw(x + 1, top + head, OakDark);
        }

        /// <summary>A tree of life: a trunk and three tiers of round leaves.</summary>
        private static void Tree(PixelCanvas c, int x, int foot, int tall)
        {
            c.VLine(x, foot - tall, tall, OakDark);
            for (int t = 0; t < 3; t++)
            {
                float y = foot - tall + tall * (0.15f + 0.25f * t);
                float r = tall * (0.1f + 0.05f * t);
                c.FlatEllipse(x, y, r * 1.3f, r, FrescoGreen);
                c.SetRaw(x - (int)r / 2, (int)y, PixelCanvas.Light1(FrescoGreen, 0.35f));
            }
        }

        /// <summary>A painted sun: a gold disc with rays a texel long.</summary>
        private static void Sun(PixelCanvas c, float x, float y, float r)
        {
            c.Disc(x, y, r, FrescoGold);
            for (int i = 0; i < 8; i++)
            {
                float a = MathF.Tau * i / 8;
                c.SetRaw((int)MathF.Round(x + MathF.Cos(a) * (r + 1.5f)), (int)MathF.Round(y + MathF.Sin(a) * (r + 1.5f)), FrescoGold);
            }
        }

        /// <summary>
        /// Roots out of the wall's foot: seven thin roots climbing over the box's front from the ground, each forking once
        /// and curling as it goes, laid a hair in front of what is painted there.
        /// </summary>
        public void WallRoots(float seat)
        {
            float hw = w / 2f, front = d / 2f;
            var bark = kit.Face("mon.w.root", 8, 8, cv =>
            {
                cv.Rect(0, 0, 8, 8, RootBark);
                cv.VLine(2, 0, 8, RootLight);
                cv.VLine(6, 0, 8, PixelCanvas.Shadow(RootBark, 0.3f));
            });
            uint s = (uint)(MathF.Abs(seat) * 1000f) | 1u;
            float Next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (s % 1000u) / 1000f; }
            const int roots = 7;
            for (int r = 0; r < roots; r++)
            {
                float x = -hw + w * (r + 0.5f) / roots + (Next() - 0.5f) * 0.3f;
                float reach = h * (0.55f + 0.4f * Next());
                Root(x, 0f, reach, 0.07f, Next() * MathF.Tau, front, bark);
                // A fork two fifths of the way up, thinner, leaning out
                float fy = reach * 0.4f;
                Root(x + MathF.Sin(fy * 2f) * 0.08f, fy, reach * 0.45f, 0.045f, Next() * MathF.Tau, front + 0.005f, bark, lean: (r % 2 == 0 ? -1f : 1f) * 0.35f);
            }
        }

        /// <summary>One root: segments a quarter metre long, swaying on a sine, thinning as they climb.</summary>
        private void Root(float x, float y0, float reach, float width, float phase, float z, Art bark, float lean = 0f)
        {
            const float step = 0.25f;
            int segments = Math.Max(2, (int)MathF.Ceiling(reach / step));
            float px = x, py = y0;
            for (int i = 0; i < segments; i++)
            {
                float t = (i + 1f) / segments;
                float ny = y0 + reach * t;
                float nx = x + lean * reach * t + MathF.Sin(phase + t * 5f) * 0.12f;
                float half = width * (1f - 0.6f * t) / 2f;
                var along = Vector2.Normalize(new Vector2(nx - px, ny - py));
                var side = new Vector2(along.Y, -along.X) * half; // to the right as it climbs, so the quad faces the front (the other way round it is culled)
                Q(new(px - side.X, py - side.Y, z), new(px + side.X, py + side.Y, z),
                    new(nx + side.X, ny + side.Y, z), new(nx - side.X, ny - side.Y, z), bark, White, Vector3.UnitZ);
                px = nx;
                py = ny;
            }
        }

        // ---------------------------------------------------------------- the carved gate

        /// <summary>
        /// The carved gate: three oak posts (the small door's between the left two, the cart's between the right two) sunk
        /// into the ground, a beam over them, a row of little arched openings over the beam, a steep roof of shingles
        /// overhanging all round with its gables; the leaves shut, boards with a carved rope along their top.
        /// </summary>
        public void CarvedGate()
        {
            float hw = w / 2f, hd = d / 2f;
            const float post = 0.24f, sink = 0.4f;
            float roofTop = MathF.Max(4.5f, h), beamY = roofTop - 2.3f, beam = 0.35f, row = 0.5f, eaves = beamY + beam + row;
            float left = -hw + post, right = hw - post, middle = left + (right - left) * 0.34f;
            var postFront = PostArt(beamY + sink);
            var postSide = OakFace(beamY + sink, "postside");
            var top = OakFace(1, "top");
            foreach (float x in new[] { left, middle, right })
                Box(x - post, x + post, -sink, beamY, -post, post, postFront, postSide, top, White, back: postFront);
            // The beam, carved with a rope along its front, and the row of little openings over it
            Box(-hw, hw, beamY, beamY + beam, -hd * 0.7f, hd * 0.7f, RopeArt(w, beam), OakFace(beam, "beamend"), top, White, bottom: true);
            Box(-hw + 0.05f, hw - 0.05f, beamY + beam, eaves, -hd * 0.55f, hd * 0.55f, OpeningsArt(w, row), OakFace(row, "rowend"), null, White);
            // The leaves, shut: boards between the posts
            float leaf = 0.05f;
            var smallDoor = BoardsArt(middle - left - 2 * post, beamY - 0.1f);
            var cartDoor = BoardsArt(right - middle - 2 * post, beamY - 0.1f);
            Box(left + post, middle - post, 0.05f, beamY - 0.05f, -leaf, leaf, smallDoor, null, null, White, back: smallDoor);
            Box(middle + post, right - post, 0.05f, beamY - 0.05f, -leaf, leaf, cartDoor, null, null, White, back: cartDoor);
            // The roof: two steep slopes of shingles from the eaves out past the posts to the ridge, and the gables
            float ox = hw + 0.45f, oz = hd + 0.55f, eaveY = eaves - 0.15f;
            var shingles = ShingleArt();
            var nFront = Vector3.Normalize(new Vector3(0, oz, roofTop - eaveY));
            var nBack = Vector3.Normalize(new Vector3(0, oz, -(roofTop - eaveY)));
            Q(new(-ox, eaveY, oz), new(ox, eaveY, oz), new(ox, roofTop, 0), new(-ox, roofTop, 0), shingles, White, nFront);
            Q(new(ox, eaveY, -oz), new(-ox, eaveY, -oz), new(-ox, roofTop, 0), new(ox, roofTop, 0), shingles, White, nBack);
            // The slopes' undersides, in shade, seen from beneath the eaves
            var under = OakFace(1, "under");
            var shade = PixelCanvas.Shadow(White, 0.4f);
            Q(new(ox, eaveY, oz), new(-ox, eaveY, oz), new(-ox, roofTop - 0.02f, 0), new(ox, roofTop - 0.02f, 0), under, shade, -nBack);
            Q(new(-ox, eaveY, -oz), new(ox, eaveY, -oz), new(ox, roofTop - 0.02f, 0), new(-ox, roofTop - 0.02f, 0), under, shade, -nFront);
            var gable = OakFace(roofTop - eaveY, "gable");
            foreach (float x in new[] { -hw + 0.02f, hw - 0.02f })
            {
                var n = x < 0 ? -Vector3.UnitX : Vector3.UnitX;
                var a = new Vector3(x, eaveY + 0.1f, x < 0 ? hd * 0.55f : -hd * 0.55f);
                var b = new Vector3(x, eaveY + 0.1f, x < 0 ? -hd * 0.55f : hd * 0.55f);
                var apex = new Vector3(x, roofTop - 0.1f, 0);
                Mesh.Tri(a, b, apex, new(gable.X, gable.Y + gable.Height), new(gable.X + gable.Width, gable.Y + gable.Height), new(gable.X + gable.Width / 2f, gable.Y),
                    n, n, n, White, White, White);
            }
            // A ridge board along the top
            Box(-ox, ox, roofTop - 0.04f, roofTop + 0.1f, -0.08f, 0.08f, OakFace(1, "ridge"), OakFace(1, "ridge"), top, White);
        }

        /// <summary>Plain oak, its grain running up, sized to its height.</summary>
        private Art OakFace(float hM, string what)
        {
            int th = Math.Min(Tx(hM), 96);
            return kit.Face($"mon.w.oak.{what}.{th}", 8, th, c =>
            {
                c.Rect(0, 0, 8, th, Oak);
                c.VLine(2, 0, th, OakLight);
                c.VLine(5, 0, th, PixelCanvas.Mix(Oak, OakDark, 0.5f));
                c.VLine(7, 0, th, OakDark);
            });
        }

        /// <summary>A post's carved front: a rope twisted round it near its foot and its top, a sun in a ring between them and a tree of life above that.</summary>
        private Art PostArt(float hM)
        {
            int th = Tx(hM);
            const int tw = 8;
            return kit.Face($"mon.w.post.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, Oak);
                c.VLine(0, 0, th, OakDark);
                c.VLine(tw - 1, 0, th, OakDark);
                // The rope: diagonal strands cut a texel deep, a band at the top and one above the ground's line
                void Rope(int y0, int y1)
                {
                    for (int y = y0; y < y1; y++)
                        for (int x = 1; x < tw - 1; x++)
                            if ((x + y) % 3 == 0) c.SetRaw(x, y, OakDark);
                            else if ((x + y) % 3 == 1) c.SetRaw(x, y, OakLight);
                }
                Rope(2, Math.Min(th, 10));
                int foot = th - Tx(0.4f) - 10;
                if (foot > 12) Rope(foot, foot + 8);
                // The sun in its ring, two fifths of the way down
                int sy = th * 2 / 5;
                c.Disc(3.5f, sy, 3f, OakDark);
                c.Disc(3.5f, sy, 2f, OakLight);
                c.SetRaw(3, sy, OakDark);
                c.SetRaw(4, sy, OakDark);
                // A tree of life above it: a stem and paired leaves
                for (int y = 12; y < sy - 5; y++)
                {
                    c.SetRaw(3, y, OakDark);
                    if (y % 4 == 0) { c.SetRaw(1, y - 1, OakDark); c.SetRaw(2, y, OakDark); c.SetRaw(5, y, OakDark); c.SetRaw(6, y - 1, OakDark); }
                }
            });
        }

        /// <summary>The beam's front: a twisted rope the whole width.</summary>
        private Art RopeArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Math.Max(4, Tx(hM));
            return kit.Face($"mon.w.rope.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, Oak);
                c.HLine(0, 0, tw, OakLight);
                c.HLine(0, th - 1, tw, OakDark);
                for (int y = 1; y < th - 1; y++)
                    for (int x = 0; x < tw; x++)
                        if ((x + y) % 4 == 0) c.SetRaw(x, y, OakDark);
                        else if ((x + y) % 4 == 1) c.SetRaw(x, y, OakLight);
            });
        }

        /// <summary>The row of little openings under the roof: round-headed holes, dark inside, a texel of oak between.</summary>
        private Art OpeningsArt(float wM, float hM)
        {
            int tw = Tx(wM), th = Math.Max(5, Tx(hM));
            return kit.Face($"mon.w.openings.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, Oak);
                c.HLine(0, th - 1, tw, OakDark);
                for (int x = 2; x + 3 < tw; x += 5)
                {
                    c.Rect(x, 3, 3, th - 4, PixelCanvas.Shadow(OakDark, 0.5f));
                    c.SetRaw(x + 1, 2, PixelCanvas.Shadow(OakDark, 0.5f));
                }
            });
        }

        /// <summary>The leaves' boards: upright planks with dark joints, a carved rope along their top.</summary>
        private Art BoardsArt(float wM, float hM)
        {
            int tw = Math.Max(4, Tx(wM)), th = Math.Max(8, Tx(hM));
            return kit.Face($"mon.w.boards.{tw}.{th}", tw, th, c =>
            {
                c.Rect(0, 0, tw, th, PixelCanvas.Mix(Oak, OakLight, 0.25f));
                for (int x = 0; x < tw; x += 4) c.VLine(x, 0, th, OakDark);
                for (int y = 1; y < 5; y++)
                    for (int x = 0; x < tw; x++)
                        if ((x + y) % 3 == 0) c.SetRaw(x, y, OakDark);
                // A sun cut in the middle of the leaf
                c.Disc(tw / 2f, th * 0.35f, Math.Min(tw, th) * 0.12f, OakDark);
                c.Disc(tw / 2f, th * 0.35f, Math.Min(tw, th) * 0.08f, OakLight);
            });
        }

        /// <summary>The roof's shingles: rows of small rounded wooden tiles, grey with weather.</summary>
        private Art ShingleArt() => kit.Face("mon.w.shingles", 32, 32, c =>
        {
            c.Rect(0, 0, 32, 32, Shingle);
            for (int y = 0; y < 32; y += 4)
            {
                c.HLine(0, y + 3, 32, ShingleDark);
                for (int x = (y / 4 % 2) * 2; x < 32; x += 4)
                {
                    c.VLine(x, y, 3, ShingleDark);
                    c.SetRaw(x + 2, y + 2, PixelCanvas.Light1(Shingle, 0.2f));
                }
            }
        });
    }
}
