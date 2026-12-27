using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// The painted crosses of Șindrilești's cemetery (plan 46 · CP23; style guide, "Open world", "Monuments", "The wooden
/// north"): an oak cross under a little gabled roof, painted blue all over, with a picture of the life of whoever lies
/// under it and some lines of writing, over a bed of flowers. Eight lives, by the name's last digit. Our own: the spirit
/// of the north's painted cemeteries, no real cross, picture or epitaph copied. GPU-free.
/// </summary>
internal static partial class OpenMonumentArt
{
    /// <summary>How many lives the crosses tell; a cross's is its name's last digit, 1 to 8 (anything else the first).</summary>
    public const int Lives = 8;

    /// <summary>Which life a painted cross tells, by its name.</summary>
    internal static int LifeOf(string name) => DigitOf(name) % Lives;

    private static readonly Color CrossBlue = new(44, 92, 168, 255);
    private static readonly Color CrossBlueDeep = new(28, 62, 122, 255);
    private static readonly Color CrossSky = new(126, 178, 216, 255);
    private static readonly Color CrossRed = new(192, 52, 44, 255);
    private static readonly Color CrossYellow = new(240, 198, 78, 255);
    private static readonly Color CrossWhite = new(244, 238, 222, 255);
    private static readonly Color CrossGreen = new(70, 138, 78, 255);
    private static readonly Color CrossBrown = new(108, 72, 46, 255);
    private static readonly Color CrossInk = new(38, 34, 48, 255);

    private sealed partial class Mason
    {
        /// <summary>
        /// A painted cross at the back of its box, looking the way it faces: a post with its painted picture and its lines
        /// under it, arms with a flower on each end, a gable of shingled boards over them, and before it a bed of earth in
        /// a kerb of split logs, planted with flowers.
        /// </summary>
        public void PaintedCross(int life)
        {
            // No two of a row stand quite as tall
            float high = Math.Clamp(h, 1.7f, 2.4f) - 0.05f * (life * 5 % 4), back = -d / 2f + 0.2f, half = 0.045f;
            float arms = high - 0.56f, apex = high, eaves = high - 0.36f, reach = MathF.Min(0.46f, w / 2f - 0.1f);
            var blue = CrossEdgeArt();
            var post = CrossPostArt(0);
            // The post, its foot in the ground, and the arms across it a hair proud
            Box(-0.13f, 0.13f, -0.3f, high - 0.12f, back - half, back + half, post, blue, blue, White, back: CrossPostArt(1));
            var arm = CrossArmArt();
            Box(-reach, reach, arms - 0.09f, arms + 0.09f, back - half - 0.008f, back + half + 0.008f, arm, blue, blue, White, back: arm, bottom: true);
            // A round flower on each arm's end and where they cross
            foreach (float x in new[] { -reach, 0f, reach }) Plate(x, arms, x == 0f ? 0.17f : 0.14f, back, half + 0.022f, CrossFlowerArt(x == 0f), blue);
            // The picture, a board of its own on the post, and the writing under it
            Box(-0.27f, 0.27f, 0.66f, 1.2f, back - half - 0.012f, back + half + 0.03f, CrossLifeArt(life), blue, blue, White, back: CrossPostArt(1), bottom: true);
            Box(-0.24f, 0.24f, 0.2f, 0.63f, back - half - 0.006f, back + half + 0.018f, CrossLinesArt(life), blue, blue, White, back: CrossPostArt(1), bottom: true);
            // The gable: two boards of shingles leaning together over the arms, a painted edge along their front
            var shingles = LapArt();
            var edge = CrossGableArt();
            float ox = reach + 0.13f, z0 = back - 0.17f, z1 = back + 0.2f;
            foreach (int s in new[] { 1, -1 })
            {
                var n = Vector3.Normalize(new Vector3(s * (apex - eaves), ox, 0));
                Vector3 f0 = new(s * ox, eaves, z1), b0 = new(s * ox, eaves, z0), f1 = new(0, apex, z1), b1 = new(0, apex, z0), down = new(0, -0.065f, 0);
                if (s > 0) { QPart(f0, b0, b1, f1, shingles, 0f, 0.3f, 0f, 0.5f, White, n); QPart(b0 + down, f0 + down, f1 + down, b1 + down, shingles, 0f, 0.3f, 0f, 0.5f, new Color(120, 120, 120, 255), -n); }
                else { QPart(b0, f0, f1, b1, shingles, 0f, 0.3f, 0f, 0.5f, White, n); QPart(f0 + down, b0 + down, b1 + down, f1 + down, shingles, 0f, 0.3f, 0f, 0.5f, new Color(120, 120, 120, 255), -n); }
                if (s > 0)
                {
                    Q(f1 + down, f0 + down, f0, f1, edge, White, Vector3.UnitZ);
                    Q(b0 + down, b1 + down, b1, b0, edge, White, -Vector3.UnitZ);
                }
                else
                {
                    Q(f0 + down, f1 + down, f1, f0, edge, White, Vector3.UnitZ);
                    Q(b1 + down, b0 + down, b0, b1, edge, White, -Vector3.UnitZ);
                }
                Q(s > 0 ? f0 + down : b0 + down, s > 0 ? b0 + down : f0 + down, s > 0 ? b0 : f0, s > 0 ? f0 : b0, edge, White, new Vector3(s, 0, 0));
            }
            // The bed before it, when its box has the room: a kerb of split logs round dark earth, and flowers
            float front = d / 2f - 0.06f, near = back + 0.14f;
            if (front - near < 0.5f) return;
            var log = CTimberArt();
            float bed = MathF.Min(0.42f, w / 2f - 0.08f);
            foreach (float x in new[] { -bed, bed }) Bar(new Vector3[] { new(x, 0.05f, near), new(x, 0.05f, front) }, 0.065f, log);
            Bar(new Vector3[] { new(-bed - 0.04f, 0.055f, front), new(bed + 0.04f, 0.055f, front) }, 0.068f, log);
            var earth = CrossEarthArt();
            const float top = 0.1f;
            Q(new(-bed, top, front), new(bed, top, front), new(bed, top, near), new(-bed, top, near), earth, White, Vector3.UnitY);
            var rolls = new Rolls(life * 7 + 3);
            for (int i = 0; i < 30; i++)
            {
                float x = rolls.In(-bed + 0.07f, bed - 0.07f), z = rolls.In(near + 0.05f, front - 0.08f), a = i * 2.4f, tall = rolls.In(0.07f, 0.13f);
                var right = new Vector3(MathF.Cos(a), 0, MathF.Sin(a)) * 0.1f;
                Card(new Vector3(x, top + tall * 0.8f, z), right, new Vector3(0, tall, 0), TuftArt(i % 3), White, Vector3.UnitY);
                if (i % 2 == 0)
                    Card(new Vector3(x + rolls.In(-0.04f, 0.04f), top + tall * 1.7f, z), new Vector3(0.05f, 0, 0), new Vector3(0, 0.035f, -0.04f), BlossomArt((i / 2 + life) % 2), White, Vector3.UnitY);
            }
        }

        /// <summary>A round board of twelve sides standing upright about (x, y), its art on both its faces, its rim in <paramref name="rim"/>.</summary>
        private void Plate(float x, float y, float r, float z, float half, Art art, Art rim)
        {
            const int sides = 12;
            var uv = new Vector2(art.X + art.Width / 2f, art.Y + art.Height / 2f);
            foreach (int s in new[] { 1, -1 })
                for (int i = 0; i < sides; i++)
                {
                    float a0 = MathF.Tau * i / sides, a1 = MathF.Tau * (i + 1) / sides;
                    Vector2 c0 = new(MathF.Cos(a0), MathF.Sin(a0)), c1 = new(MathF.Cos(a1), MathF.Sin(a1));
                    Vector3 mid = new(x, y, z + s * half), p0 = new(x + c0.X * r, y + c0.Y * r, z + s * half), p1 = new(x + c1.X * r, y + c1.Y * r, z + s * half);
                    Vector2 At(Vector2 c) => uv + new Vector2(s * c.X * art.Width, -c.Y * art.Height) * 0.48f;
                    var n = new Vector3(0, 0, s);
                    if (s > 0) Mesh.Tri(mid, p0, p1, uv, At(c0), At(c1), n, n, n, White, White, White);
                    else Mesh.Tri(mid, p1, p0, uv, At(c1), At(c0), n, n, n, White, White, White);
                    if (s < 0) continue;
                    var away = Vector3.Normalize(new Vector3(c0.X + c1.X, c0.Y + c1.Y, 0));
                    Vector3 depth = new(0, 0, -2 * half);
                    Q(p0, p0 + depth, p1 + depth, p1, rim, White, away);
                }
        }

        // ---------------------------------------------------------------- the paint

        /// <summary>The boards' edges: the blue, darker toward the grain.</summary>
        private Art CrossEdgeArt() => kit.Face("mon.x.edge", 16, 16, c =>
        {
            for (int y = 0; y < 16; y++) for (int x = 0; x < 16; x++) c.SetRaw(x, y, PixelCanvas.Mix(CrossBlueDeep, CrossBlue, 0.35f + 0.25f * MathF.Sin(x * 1.3f + y * 0.2f)));
        });

        /// <summary>The post: the blue in its white and red border, a vine of flowers up its middle (0), or plain with the vine alone for its back (1).</summary>
        private Art CrossPostArt(int side) => kit.Face($"mon.x.post{side}", 40, 320, c =>
        {
            Ground(c, 40, 320);
            if (side == 0) Border(c, 40, 320);
            for (int y = 0; y < 320; y += 2)
            {
                float x = 20 + MathF.Sin(y * 0.09f) * 6f;
                AaPaint.Ellipse(c, new Vector2(x, y), 1.1f, 1.6f, CrossGreen);
            }
            for (int i = 0; i < 9; i++)
            {
                float y = 18 + i * 35, x = 20 + MathF.Sin(y * 0.09f) * 6f;
                Bloom(c, new Vector2(x, y), 5.5f, i % 3 == 0 ? CrossYellow : i % 3 == 1 ? CrossRed : CrossWhite);
                AaPaint.Ellipse(c, new Vector2(x + 7, y + 12), 3.4f, 1.8f, CrossGreen);
                AaPaint.Ellipse(c, new Vector2(x - 7, y + 20), 3.4f, 1.8f, CrossGreen);
            }
        });

        /// <summary>The arms: a wave of white and a row of dots between red lines.</summary>
        private Art CrossArmArt() => kit.Face("mon.x.arm", 160, 32, c =>
        {
            Ground(c, 160, 32);
            Border(c, 160, 32);
            for (int x = 8; x < 152; x++) AaPaint.Ellipse(c, new Vector2(x, 16 + MathF.Sin(x * 0.2f) * 5f), 1f, 1.1f, CrossWhite);
            for (int i = 0; i < 9; i++) AaPaint.Ellipse(c, new Vector2(8 + i * 18, 16 - MathF.Sin((8 + i * 18) * 0.2f) * 3f), 2f, 2f, i % 2 == 0 ? CrossYellow : CrossRed);
        });

        /// <summary>A round flower of eight petals; the middle one of the cross a sun.</summary>
        private Art CrossFlowerArt(bool sun) => kit.Face(sun ? "mon.x.sun" : "mon.x.flower", 56, 56, c =>
        {
            Ground(c, 56, 56);
            var middle = new Vector2(28, 28);
            AaPaint.Ellipse(c, middle, 27, 27, CrossWhite);
            AaPaint.Ellipse(c, middle, 24.5f, 24.5f, sun ? CrossRed : CrossBlueDeep);
            for (int i = 0; i < 8; i++)
            {
                float a = MathF.Tau * i / 8;
                var at = middle + new Vector2(MathF.Cos(a), MathF.Sin(a)) * 14f;
                if (sun) AaPaint.Line(c, middle, middle + (at - middle) * 1.5f, 4.5f, CrossYellow);
                else AaPaint.Ellipse(c, at, 6.4f, 6.4f, i % 2 == 0 ? CrossRed : CrossYellow);
            }
            AaPaint.Ellipse(c, middle, 9.5f, 9.5f, CrossYellow);
            AaPaint.Ellipse(c, middle, 5f, 5f, sun ? CrossWhite : CrossRed);
        });

        /// <summary>The gable's front edge: red with yellow teeth.</summary>
        private Art CrossGableArt() => kit.Face("mon.x.gable", 96, 12, c =>
        {
            c.Rect(0, 0, 96, 12, CrossRed);
            for (int i = 0; i < 12; i++) AaPaint.Polygon(c, new Vector2[] { new(i * 8, 12), new(i * 8 + 8, 12), new(i * 8 + 4, 4) }, CrossYellow);
        });

        /// <summary>The bed's earth, dark and crumbled.</summary>
        private Art CrossEarthArt() => kit.Face("mon.x.earth", 64, 64, c =>
        {
            for (int y = 0; y < 64; y++)
                for (int x = 0; x < 64; x++)
                {
                    uint n = (uint)(x * 374761393 + y * 668265263);
                    n = (n ^ (n >> 13)) * 1274126177u;
                    c.SetRaw(x, y, PixelCanvas.Mix(new Color(74, 56, 42, 255), new Color(104, 80, 58, 255), (n >> 24) / 255f));
                }
        });

        /// <summary>
        /// The writing: a white board in a blue frame with six ragged lines of a hand-painted script, too small to be read
        /// from a picture: what the crosses say is the cross painter's to tell (Data/scripts/sindrilesti.txt).
        /// </summary>
        private Art CrossLinesArt(int life) => kit.Face($"mon.x.lines{life}", 96, 86, c =>
        {
            Ground(c, 96, 86);
            c.Rect(5, 5, 86, 76, CrossWhite);
            var rolls = new Rolls(life * 13 + 5);
            for (int line = 0; line < 6; line++)
            {
                float y = 14 + line * 11.5f, x = 11, end = rolls.In(66, 86);
                AaPaint.Ellipse(c, new Vector2(x + 1.5f, y), 2.4f, 3.4f, CrossRed); // a line's first letter in red
                x += 7;
                while (x < end)
                {
                    float word = rolls.In(5, 14);
                    for (float k = 0; k < word && x + k < end; k += 2.6f)
                        AaPaint.Line(c, new Vector2(x + k, y + 2.6f), new Vector2(x + k + rolls.In(-0.6f, 1.6f), y - rolls.In(1.2f, 3.6f)), 1.15f, CrossInk);
                    x += word + 4;
                }
            }
        });

        /// <summary>The picture: whoever lies here at what they did, in the flat bright way of a village painter, under a red and white border.</summary>
        private Art CrossLifeArt(int life) => kit.Face($"mon.x.life{life}", 112, 112, c =>
        {
            for (int y = 0; y < 112; y++) c.Rect(0, y, 112, 1, PixelCanvas.Mix(CrossSky, CrossWhite, y / 150f));
            var hill = new Vector2(life % 2 == 0 ? 30 : 84, 118);
            AaPaint.Ellipse(c, hill, 74, 44, new Color(132, 176, 98, 255));
            c.Rect(0, 88, 112, 24, CrossGreen);
            AaPaint.Ellipse(c, new Vector2(life % 2 == 0 ? 92 : 20, 22), 8, 8, CrossYellow);
            switch (life)
            {
                case 0: // the shepherd: a crook, two sheep
                    Sheep(c, 78, 86); Sheep(c, 96, 94);
                    Someone(c, 40, 94, CrossBrown, hat: CrossInk);
                    AaPaint.Line(c, new Vector2(58, 94), new Vector2(58, 44), 2.2f, CrossBrown);
                    AaPaint.Arc(c, new Vector2(54, 44), 4, 5, MathF.PI, MathF.Tau, 2.2f, CrossBrown);
                    break;
                case 1: // the weaver at her loom
                    c.Rect(58, 40, 40, 52, CrossBrown);
                    c.Rect(63, 45, 30, 40, CrossWhite);
                    for (int i = 0; i < 5; i++) c.Rect(63, 47 + i * 8, 30, 4, i % 2 == 0 ? CrossRed : CrossBlueDeep);
                    Someone(c, 38, 94, CrossRed, scarf: CrossRed);
                    AaPaint.Line(c, new Vector2(46, 66), new Vector2(62, 62), 3.4f, CrossWhite);
                    break;
                case 2: // the fiddler, and a jug by his foot
                    Someone(c, 54, 94, CrossInk, hat: CrossGreen);
                    AaPaint.Ellipse(c, new Vector2(66, 60), 6, 4.2f, new Color(186, 98, 44, 255));
                    AaPaint.Line(c, new Vector2(70, 58), new Vector2(84, 50), 2.4f, CrossBrown);
                    AaPaint.Line(c, new Vector2(56, 70), new Vector2(80, 44), 1.3f, CrossInk);
                    AaPaint.Ellipse(c, new Vector2(86, 90), 6, 8, CrossRed); c.Rect(84, 76, 5, 8, CrossRed);
                    break;
                case 3: // the baker: an oven and her loaves
                    AaPaint.Ellipse(c, new Vector2(82, 78), 24, 26, CrossWhite); c.Rect(58, 80, 48, 12, CrossWhite);
                    AaPaint.Ellipse(c, new Vector2(82, 82), 11, 12, CrossInk); AaPaint.Ellipse(c, new Vector2(82, 87), 8, 5, new Color(238, 122, 40, 255));
                    Someone(c, 32, 94, CrossBlue, scarf: CrossYellow);
                    for (int i = 0; i < 3; i++) AaPaint.Ellipse(c, new Vector2(44 + i * 9, 95 - i % 2 * 4), 5.5f, 3.6f, new Color(204, 142, 70, 255));
                    break;
                case 4: // the carver, his gate half done
                    c.Rect(66, 30, 7, 62, CrossBrown); c.Rect(94, 30, 7, 62, CrossBrown); c.Rect(60, 28, 46, 8, CrossBrown);
                    AaPaint.Ellipse(c, new Vector2(83.5f, 52), 9, 9, CrossYellow); AaPaint.Ellipse(c, new Vector2(83.5f, 52), 5, 5, CrossBrown);
                    Someone(c, 36, 94, CrossBrown, hat: CrossYellow);
                    AaPaint.Line(c, new Vector2(46, 64), new Vector2(60, 54), 3.2f, CrossWhite);
                    AaPaint.Line(c, new Vector2(56, 60), new Vector2(64, 48), 2.6f, CrossInk);
                    break;
                case 5: // the beekeeper and three hives
                    for (int i = 0; i < 3; i++)
                    {
                        var at = new Vector2(64 + i * 17, 84 + i % 2 * 5);
                        AaPaint.Ellipse(c, at, 8, 11, CrossYellow); AaPaint.Ellipse(c, at + new Vector2(0, 5), 2.4f, 2.4f, CrossInk);
                        AaPaint.Ellipse(c, at + new Vector2(-4, -20 - i * 4), 2f, 1.4f, CrossInk); AaPaint.Ellipse(c, at + new Vector2(7, -14), 2f, 1.4f, CrossInk);
                    }
                    Someone(c, 36, 94, CrossGreen, scarf: CrossWhite);
                    break;
                case 6: // the carter: a cart and a load of hay
                    AaPaint.Ellipse(c, new Vector2(78, 62), 24, 15, CrossYellow); c.Rect(54, 66, 48, 8, CrossBrown);
                    foreach (int x in new[] { 64, 92 }) { AaPaint.Ellipse(c, new Vector2(x, 84), 10, 10, CrossRed); AaPaint.Ellipse(c, new Vector2(x, 84), 6.5f, 6.5f, CrossGreen); AaPaint.Ellipse(c, new Vector2(x, 84), 2.4f, 2.4f, CrossRed); }
                    Someone(c, 32, 94, CrossRed, hat: CrossInk);
                    AaPaint.Line(c, new Vector2(42, 72), new Vector2(54, 70), 2.4f, CrossBrown);
                    break;
                default: // the grandmother asleep under her tree, a cat beside her
                    c.Rect(76, 46, 8, 46, CrossBrown);
                    AaPaint.Ellipse(c, new Vector2(80, 38), 26, 20, CrossGreen);
                    for (int i = 0; i < 6; i++) AaPaint.Ellipse(c, new Vector2(62 + i * 7, 32 + i * 5 % 14), 2.8f, 2.8f, CrossRed);
                    Someone(c, 48, 94, CrossInk, scarf: CrossRed);
                    AaPaint.Ellipse(c, new Vector2(22, 90), 8, 5, CrossInk); AaPaint.Ellipse(c, new Vector2(15, 84), 4, 4, CrossInk);
                    break;
            }
            Border(c, 112, 112);
        });

        /// <summary>The blue every board is painted first, brushed.</summary>
        private static void Ground(PixelCanvas c, int w, int h)
        {
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) c.SetRaw(x, y, PixelCanvas.Mix(CrossBlue, CrossBlueDeep, 0.12f + 0.1f * MathF.Sin(x * 0.9f + MathF.Sin(y * 0.11f) * 2f)));
        }

        /// <summary>A border of white with red dots along a board's edges.</summary>
        private static void Border(PixelCanvas c, int w, int h)
        {
            c.Rect(0, 0, w, 5, CrossWhite); c.Rect(0, h - 5, w, 5, CrossWhite); c.Rect(0, 0, 5, h, CrossWhite); c.Rect(w - 5, 0, 5, h, CrossWhite);
            for (int x = 4; x < w; x += 8) { AaPaint.Ellipse(c, new Vector2(x, 2.5f), 1.7f, 1.7f, CrossRed); AaPaint.Ellipse(c, new Vector2(x, h - 2.5f), 1.7f, 1.7f, CrossRed); }
            for (int y = 10; y < h - 4; y += 8) { AaPaint.Ellipse(c, new Vector2(2.5f, y), 1.7f, 1.7f, CrossRed); AaPaint.Ellipse(c, new Vector2(w - 2.5f, y), 1.7f, 1.7f, CrossRed); }
        }

        private static void Bloom(PixelCanvas c, Vector2 at, float r, Color petals)
        {
            for (int i = 0; i < 5; i++)
            {
                float a = MathF.Tau * i / 5 - 1.57f;
                AaPaint.Ellipse(c, at + new Vector2(MathF.Cos(a), MathF.Sin(a)) * r * 0.62f, r * 0.45f, r * 0.45f, petals);
            }
            AaPaint.Ellipse(c, at, r * 0.32f, r * 0.32f, petals.G > 180 ? CrossRed : CrossYellow);
        }

        private static void Sheep(PixelCanvas c, float x, float foot)
        {
            foreach (int leg in new[] { -4, 4 }) AaPaint.Line(c, new Vector2(x + leg, foot - 4), new Vector2(x + leg, foot + 2), 2f, CrossInk);
            AaPaint.Ellipse(c, new Vector2(x, foot - 8), 9, 6.4f, CrossWhite);
            AaPaint.Ellipse(c, new Vector2(x - 9, foot - 11), 3.6f, 3.2f, CrossInk);
        }

        /// <summary>A villager from head to foot, sixty texels tall: a white shirt, a waistcoat or an apron of <paramref name="wears"/>, a hat or a scarf.</summary>
        private static void Someone(PixelCanvas c, float x, float foot, Color wears, Color? hat = null, Color? scarf = null)
        {
            bool skirt = scarf != null;
            var skin = new Color(236, 192, 152, 255);
            if (skirt) AaPaint.Polygon(c, new Vector2[] { new(x - 6, foot - 32), new(x + 6, foot - 32), new(x + 12, foot - 3), new(x - 12, foot - 3) }, wears);
            else foreach (int s in new[] { -1, 1 }) AaPaint.Line(c, new Vector2(x + s * 3.5f, foot - 24), new Vector2(x + s * 4f, foot - 3), 6f, CrossWhite);
            foreach (int s in new[] { -1, 1 })
            {
                AaPaint.Ellipse(c, new Vector2(x + s * 4.4f, foot - 1.5f), 4, 2.4f, CrossInk);
                AaPaint.Line(c, new Vector2(x + s * 7, foot - 40), new Vector2(x + s * 11, foot - 26), 4.4f, CrossWhite);
                AaPaint.Ellipse(c, new Vector2(x + s * 11.4f, foot - 24), 2.3f, 2.3f, skin);
            }
            AaPaint.Ellipse(c, new Vector2(x, foot - 33), 8.4f, 11, CrossWhite);
            if (!skirt) { foreach (int s in new[] { -1, 1 }) AaPaint.Polygon(c, new Vector2[] { new(x + s * 2, foot - 42), new(x + s * 8.4f, foot - 40), new(x + s * 8.4f, foot - 24), new(x + s * 3, foot - 24) }, wears); }
            c.Rect((int)x - 8, (int)foot - 26, 17, 3, CrossRed);
            if (scarf is { } cloth) AaPaint.Ellipse(c, new Vector2(x, foot - 50), 8.6f, 9, cloth);
            AaPaint.Ellipse(c, new Vector2(x, foot - 49), 6.6f, 7, skin);
            foreach (int s in new[] { -1, 1 })
            {
                AaPaint.Ellipse(c, new Vector2(x + s * 2.6f, foot - 50), 0.95f, 1.3f, CrossInk);
                AaPaint.Ellipse(c, new Vector2(x + s * 4f, foot - 46.5f), 1.4f, 1f, new Color(226, 140, 118, 255));
            }
            AaPaint.Arc(c, new Vector2(x, foot - 47.5f), 2.4f, 2f, 0.3f, 2.84f, 1.1f, CrossRed);
            if (hat is { } felt) { AaPaint.Ellipse(c, new Vector2(x, foot - 55), 10.5f, 2.4f, felt); AaPaint.Ellipse(c, new Vector2(x, foot - 58), 6.2f, 4.8f, felt); }
        }
    }
}
