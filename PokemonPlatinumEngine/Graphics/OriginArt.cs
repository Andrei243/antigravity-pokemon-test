using System;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What is painted for the Hall of Origin (style guide, "The Hall of Origin"): its round floor of glass and pearl with the eighteen
/// gems, the stair of light that climbs to it and the landing at the stair's foot, the crystals that hang under them, its pillars, the
/// halo at its head and the plates that go round it. Our own, and GPU-free.
/// </summary>
internal static class OriginArt
{
    private const int T = GroundBaker.ArtTile;
    private const float AxisX = Summit.AxisX * T, HeartY = Summit.HallZ * T, Reach = Summit.HallReach * T;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    public static readonly Tone Pearl = Tone.Of(218, 214, 230, 246, 242, 250, 168, 162, 200);
    public static readonly Tone Gold = Tone.Of(232, 196, 116, 255, 236, 176, 170, 124, 72);
    private static readonly Color Deep = Rgb(62, 54, 112), DeepLight = Rgb(98, 86, 158);

    /// <summary>The light of the hall, and the eighteen that go round it, in the order of the types.</summary>
    public static readonly Color Light = Rgb(255, 232, 176);
    public const int Plates = 18;
    private static readonly string[] Types =
    {
        "Normal", "Fire", "Water", "Electric", "Grass", "Ice", "Fighting", "Poison", "Ground", "Flying", "Psychic", "Bug", "Rock", "Ghost", "Dragon", "Dark", "Steel", "Fairy"
    };
    /// <summary>A plate's colour: its type's, a little lighter, since it gives light.</summary>
    public static Color Hue(int plate) => Mix(Palette.GetTypeColor(Types[(plate % Plates + Plates) % Plates]), Color.White, 0.16f);

    private static readonly int[] Bayer = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
    private static float Dither(int x, int y) => (Bayer[(y & 3) * 4 + (x & 3)] + 0.5f) / 16f;

    private static float Noise(float x, float y, int salt)
    {
        int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y);
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3f - 2f * fx);
        fy = fy * fy * (3f - 2f * fy);
        float a = Rand(ix, iy, salt), b = Rand(ix + 1, iy, salt), c = Rand(ix, iy + 1, salt), d = Rand(ix + 1, iy + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
    }

    // ------------------------------------------------------------------ the floor

    /// <summary>The ground the glass and the light are painted for, in tiles.</summary>
    public const int LaidX = 24, LaidZ = 22, LaidWide = 15, LaidDeep = 34;

    /// <summary>What is pearl, gold or stone in the hall's floor; false where it is glass, through which the sky shows, and off its edge.</summary>
    public static bool Floor(Summit plan, int x, int y, out Color c)
    {
        c = default;
        if (plan.AtTexel(x, y) != 2) return false;
        float dx = x + 0.5f - AxisX, dy = y + 0.5f - HeartY;
        if (y / T >= Summit.StairTop && MathF.Abs(dx) < 48f && y / T <= Summit.StairFoot) return Stair(y, dx, out c);
        if (y / T < Summit.StairTop + 2) return Round(dx, dy, out c);
        return Landing(x, y, dx, out c);
    }

    private static Color Metal(float from, float at, float to) => at - from < 1f ? Gold.Dark : to - at < 1f ? Gold.Light : Gold.Base;

    private static bool Round(float dx, float dy, out Color c)
    {
        float r = MathF.Sqrt(dx * dx + dy * dy), turn = MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f;
        c = default;
        if (r < 92f) { c = Egg(dx, dy, r, turn); return true; }
        if (r < 96f) { c = Metal(92f, r, 96f); return true; }
        if (r < 182f)
        {
            // Twelve spearheads of pearl standing out of the middle, and glass between them, each pane with a thread of gold down it
            float f = turn * 12f % 1f, half = MathF.Abs(f - 0.5f) * 2f, far = (r - 96f) / 84f, wide = (1f - far) * 0.74f, rim = 2.1f / (r * MathF.Tau / 24f);
            if (half < wide - rim) { c = f < 0.5f ? Pearl.Light : Mix(Pearl.Base, Pearl.Dark, 0.35f); return true; }
            if (half < wide) { c = f < 0.5f ? Gold.Light : Gold.Dark; return true; }
            if (half > 1f - 0.5f * rim) { c = Gold.Base; return true; }
            if (MathF.Abs(r - 139f) < 1f) { c = Gold.Dark; return true; }
            return false;
        }
        if (r < 186f) { c = Metal(182f, r, 186f); return true; }
        if (r < 217f)
        {
            // The band of the eighteen gems, a lozenge of gold between each and the next
            float at = turn * Plates, f = at % 1f, u = (f - 0.5f) * (MathF.Tau * 201.5f / Plates), v = r - 201.5f, off = MathF.Sqrt(u * u + v * v);
            if (off < 9f)
            {
                var hue = Hue((int)at);
                c = off > 7.4f ? Mix(hue, Deep, 0.55f) : u + v < -5f ? Mix(hue, Color.White, 0.7f) : u - v * 0.4f < 0f ? Mix(hue, Color.White, 0.24f) : Mix(hue, Deep, 0.12f);
                return true;
            }
            if (off < 12f) { c = u - v < 0f ? Gold.Light : Gold.Dark; return true; }
            float w = MathF.Tau * 201.5f / Plates / 2f - MathF.Abs(u);
            if (w + MathF.Abs(v) * 0.7f < 6.5f) { c = w + MathF.Abs(v) * 0.7f < 4.6f ? Gold.Base : Gold.Dark; return true; }
            c = MathF.Abs(v) > 13.4f ? Pearl.Dark : (int)(v + 40f) % 9 == 0 ? Mix(Pearl.Base, Pearl.Dark, 0.3f) : Pearl.Base;
            return true;
        }
        if (r < 220f) { c = Deep; return true; }
        // Its rim: bright where it turns to the light
        c = r > 225.5f ? Gold.Dark : dx + dy < 0f ? Gold.Light : Gold.Base;
        return true;
    }

    // The heart of the floor: night stone, and in it what everything came out of, with the first light round it
    private static Color Egg(float dx, float dy, float r, float turn)
    {
        if (r > 88f) return Deep;
        if (r > 66f)
        {
            // Waves that go out from it, laid like scales
            float row = (r - 66f) / 7.4f, f = (turn * 36f + (int)row % 2 * 0.5f) % 1f, arc = row % 1f - 0.62f * MathF.Sqrt(MathF.Max(0f, 1f - (f * 2f - 1f) * (f * 2f - 1f)));
            return arc is > -0.1f and < 0.16f ? Gold.Base : (int)row % 2 == 0 ? Pearl.Base : Mix(Pearl.Base, Pearl.Dark, 0.32f);
        }
        if (r > 62f) return Metal(62f, r, 66f);
        float ex = dx / 21f, ey = (dy + 1f) / (dy < 0f ? 31f : 26f), e = MathF.Sqrt(ex * ex + ey * ey);
        if (e < 1f)
        {
            if (e > 0.9f) return dx + dy < 0f ? Gold.Light : Gold.Base;
            // (three bands go round it)
            float bow = dy + dx * dx * 0.012f;
            if (MathF.Abs(bow + 9f) < 1.6f || MathF.Abs(bow - 7f) < 1.6f) return Gold.Base;
            return ex + ey < -0.42f ? Color.White : ex + ey < 0.5f ? Pearl.Light : Mix(Pearl.Base, Gold.Light, 0.3f);
        }
        float ray = turn * 24f % 1f, side = MathF.Abs(ray - 0.5f) * 2f, tip = (int)(turn * 24f) % 2 == 0 ? 58f : 48f;
        if (r < tip && side < 0.62f * (tip - r) / 30f) return ray < 0.5f ? Gold.Light : Gold.Base;
        return Mix(Deep, DeepLight, 0.5f - 0.5f * r / 62f);
    }

    // A tread of glass with a nose of gold, two to a tile, between two rails of pearl
    private static bool Stair(int y, float dx, out Color c)
    {
        float half = MathF.Abs(dx);
        int v = y % 16;
        if (half >= 41f)
        {
            c = half >= 47f ? Pearl.Dark : half >= 43f ? (v == 15 ? Pearl.Dark : dx < 0f ? Pearl.Light : Pearl.Base) : half >= 42f ? Gold.Dark : Gold.Light;
            return true;
        }
        c = v == 12 ? Gold.Light : v is 13 or 14 ? Gold.Base : Gold.Dark;
        return v >= 12;
    }

    /// <summary>The ring at the stair's foot, where the way down into the mountain is: its middle, and how wide its light is.</summary>
    public const float RingZ = 53.35f, RingWide = 30f;

    private static bool Landing(int x, int y, float dx, out Color c)
    {
        float a = MathF.Abs(dx) / (Summit.LandingWide * T), b = MathF.Abs(y + 0.5f - Summit.LandingZ * T) / (Summit.LandingDeep * T), e = a * a * a + b * b * b;
        float ry = y + 0.5f - RingZ * T, r = MathF.Sqrt(dx * dx + ry * ry * 1.3f);
        c = default;
        if (r < RingWide + 8f)
        {
            c = r > RingWide + 4f ? Metal(RingWide + 4f, r, RingWide + 8f) : r > RingWide ? Deep : (int)(r / 5f) % 2 == 0 ? DeepLight : Mix(DeepLight, Light, 0.35f);
            return true;
        }
        if (e > 0.9f) { c = e > 0.97f ? Gold.Dark : b > 0.5f && y < Summit.LandingZ * T ? Gold.Light : Gold.Base; return true; }
        if (e > 0.72f) { c = e < 0.75f ? Gold.Dark : (x + y) % 20 == 0 ? Pearl.Dark : Pearl.Base; return true; }
        // Ribs that come out of the ring like the light of a small sun
        float turn = MathF.Atan2(dx, ry) / MathF.Tau * 28f % 1f;
        if (MathF.Abs(turn) < 1.5f / (r * MathF.Tau / 28f)) { c = Gold.Base; return true; }
        return false;
    }

    /// <summary>The glass, for the ground from <see cref="LaidX"/>, <see cref="LaidZ"/>: a pale veil with the light caught in it aslant, brighter where it meets the gold.</summary>
    public static PixelCanvas Glass(Summit plan)
    {
        var c = new PixelCanvas(LaidWide * T, LaidDeep * T);
        for (int py = 0; py < c.Height; py++)
            for (int px = 0; px < c.Width; px++)
            {
                int x = px + LaidX * T, y = py + LaidZ * T;
                c.SetRaw(px, py, new Color(0, 0, 0, 0));
                if (plan.AtTexel(x, y) != 2 || Floor(plan, x, y, out _)) continue;
                bool edge = Floor(plan, x - 1, y, out _) || Floor(plan, x, y - 1, out _), under = Floor(plan, x + 1, y, out _) || Floor(plan, x, y + 1, out _);
                int slant = (x + y * 2) % 150;
                float caught = Noise(x / 40f, y / 40f, 5701);
                bool streak = slant is > 20 and < 40 or > 47 and < 52 && caught > 0.32f;
                byte a = (byte)(edge ? 176 : under ? 120 : streak ? 92 : 58);
                c.SetRaw(px, py, edge ? new Color((byte)255, (byte)252, (byte)240, a) : under ? new Color((byte)120, (byte)104, (byte)190, a) : new Color((byte)214, (byte)222, (byte)255, a));
            }
        return c;
    }

    /// <summary>The light in the same ground: the gems, the gold, the egg, the noses of the treads and the ring at their foot.</summary>
    public static PixelCanvas Glow(Summit plan)
    {
        var c = new PixelCanvas(LaidWide * T, LaidDeep * T);
        for (int py = 0; py < c.Height; py++)
            for (int px = 0; px < c.Width; px++)
            {
                int x = px + LaidX * T, y = py + LaidZ * T;
                c.SetRaw(px, py, new Color(0, 0, 0, 0));
                if (!Floor(plan, x, y, out var on)) continue;
                float dx = x + 0.5f - AxisX, dy = y + 0.5f - HeartY, r = MathF.Sqrt(dx * dx + dy * dy), share = 0f;
                var hue = Light;
                bool gold = on.Equals(Gold.Base) || on.Equals(Gold.Light);
                if (y / T < Summit.StairTop || y / T < Summit.StairTop + 2 && MathF.Abs(dx) >= 48f)
                {
                    float at = (MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f) * Plates, u = (at % 1f - 0.5f) * (MathF.Tau * 201.5f / Plates), v = r - 201.5f;
                    if (u * u + v * v < 81f) (share, hue) = (1f, Hue((int)at));
                    else if (r < 62f) share = on.Equals(Color.White) || on.Equals(Pearl.Light) ? 0.9f : gold ? 0.75f : 0f;
                    else if (gold) share = 0.5f;
                }
                else if (y / T <= Summit.StairFoot) share = gold ? 0.75f : 0f;
                else
                {
                    float ry = y + 0.5f - RingZ * T, ring = MathF.Sqrt(dx * dx + ry * ry * 1.3f);
                    share = ring < RingWide ? 1f - 0.45f * ring / RingWide : gold ? 0.5f : 0f;
                }
                if (share > 0f) c.SetRaw(px, py, hue with { A = (byte)(share * 255f) });
            }
        return c;
    }

    // ------------------------------------------------------------------ under it

    /// <summary>What hangs under the hall's edge, laid as <see cref="SummitArt.Cliff"/> is: its side of pearl and gold, and crystals in two rows, each of three faces.</summary>
    public static PixelCanvas Curtain()
    {
        const int wide = SummitArt.CliffWide, deep = SummitArt.CliffDeep, each = 16;
        var c = new PixelCanvas(wide, deep);
        for (int y = 0; y < deep; y++)
            for (int x = 0; x < wide; x++)
            {
                c.SetRaw(x, y, new Color(0, 0, 0, 0));
                if (y < 12)
                {
                    c.SetRaw(x, y, y == 0 ? Gold.Light : y < 3 ? Gold.Base : y == 3 ? Gold.Dark : y == 11 ? Deep : x % 32 == 0 ? Pearl.Dark : y < 6 ? Pearl.Light : Pearl.Base);
                    continue;
                }
                foreach (int row in new[] { 0, 1 })
                {
                    int shifted = (x + row * each / 2) % wide, k = shifted / each;
                    float u = shifted % each + 0.5f - each / 2f, long1 = row == 0 ? 30f + 96f * MathF.Pow(Rand(k, 0, 5711), 1.6f) : 50f + 130f * MathF.Pow(Rand(k, 1, 5711), 1.4f);
                    float down = (y - 12f) / long1;
                    if (down >= 1f) continue;
                    float half = (row == 0 ? 7.4f : 8f) * (down < 0.72f ? 1f - 0.24f * down : (1f - down) / 0.28f * 0.83f);
                    if (MathF.Abs(u) > half) continue;
                    var body = u < -half * 0.34f ? Rgb(232, 232, 255) : u < half * 0.3f ? Rgb(186, 184, 236) : Rgb(132, 124, 200);
                    if (MathF.Abs(u + half * 0.34f) < 0.8f) body = Color.White;
                    if (MathF.Abs(u) > half - 1f) body = Rgb(104, 94, 172);
                    if (row == 1) body = Mix(body, Rgb(92, 78, 160), 0.45f);
                    body = Mix(body, Rgb(96, 74, 168), Math.Clamp((y - 40f) / 170f, 0f, 0.7f));
                    // (the longest go out in a scatter of texels)
                    if (down > 0.8f && (1f - down) / 0.2f < Dither(x, y)) continue;
                    c.SetRaw(x, y, body);
                    break;
                }
            }
        return c;
    }

    // ------------------------------------------------------------------ pillars

    /// <summary>Where the hall's pillars hang: across, the row they are level with, the row of the stair whose height their foot is at, and how many texels their shaft is tall.</summary>
    public static readonly (float X, float Z, float Level, int Rows)[] Pillars =
    {
        (26.9f, 49.4f, 49.4f, 92), (36.1f, 49.4f, 49.4f, 92), (26.9f, 45.4f, 45.4f, 92), (36.1f, 45.4f, 45.4f, 92), (26.9f, 41.4f, 41.4f, 92), (36.1f, 41.4f, 41.4f, 92),
        (28f, 21.4f, 30f, 128), (35f, 21.4f, 30f, 128), (24.6f, 23.2f, 30f, 120), (38.4f, 23.2f, 30f, 120), (22.3f, 26f, 30f, 112), (40.7f, 26f, 30f, 112)
    };

    /// <summary>A pillar's skin, twelve sides of eight texels: flutes of pearl, a ring of gold at every drum, a collar of night with the temple's signs.</summary>
    public static void PaintShaft(PixelCanvas c, int salt)
    {
        int h = c.Height, collar = (int)(h * 0.24f);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int u = x % SummitArt.SideWide, v = (h - 1 - y) % 31;
                var col = u == 0 ? Color.White : u is 1 or 7 ? Pearl.Light : u is 3 or 4 ? Mix(Pearl.Base, Pearl.Dark, 0.6f) : Pearl.Base;
                if (v is 29 or 30) col = v == 30 ? Gold.Light : Gold.Dark;
                int w = y - collar;
                if (w is >= 0 and < 20)
                {
                    col = w is 0 or 18 ? Gold.Light : w is 1 or 19 ? Gold.Dark : Deep;
                    if (w is > 2 and < 17 && SummitFloor.Glyph((x / 16 + salt) % 11, x % 16 - 7.5f, w - 9.5f, 5.6f)) col = Light;
                }
                c.SetRaw(x, y, col);
            }
    }

    /// <summary>A block of the hall's pearl seen from the front, a line of gold along its top; and from above.</summary>
    public static void PaintBlock(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Pearl);
        if (c.Height < 4) return;
        c.HLine(0, 0, c.Width, Gold.Light);
        c.HLine(0, 1, c.Width, Gold.Dark);
    }

    /// <inheritdoc cref="PaintBlock"/>
    public static void PaintTop(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int rim = Math.Min(Math.Min(x, y), Math.Min(c.Width - 1 - x, c.Height - 1 - y));
                c.SetRaw(x, y, rim == 0 ? Gold.Light : rim == 1 ? Gold.Dark : rim == 2 ? Pearl.Light : Pearl.Base);
            }
    }

    /// <summary>The crystals a pillar hangs by: seen from the front, its foot's width across.</summary>
    public const int HangWide = 44, HangDeep = 46;
    public static void PaintHang(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                c.SetRaw(x, y, new Color(0, 0, 0, 0));
                foreach (var (at, wide, tall) in new[] { (22f, 8f, 46f), (12f, 7f, 30f), (32f, 7f, 34f), (5f, 5f, 17f), (39f, 5f, 15f) })
                {
                    float u = x + 0.5f - at, down = y / tall, half = wide * (down < 0.5f ? 1f : (1f - down) * 2f);
                    if (down >= 1f || MathF.Abs(u) > half) continue;
                    c.SetRaw(x, y, MathF.Abs(u) > half - 1f ? Rgb(104, 94, 172) : MathF.Abs(u + half * 0.3f) < 0.8f ? Color.White : u < -half * 0.3f ? Rgb(232, 232, 255) : u < half * 0.35f ? Rgb(186, 184, 236) : Rgb(132, 124, 200));
                    break;
                }
            }
    }

    // ------------------------------------------------------------------ the sheet

    public const int SheetWide = 512, SheetHigh = 256;
    /// <summary>A plate, from seen full to seen edge on, in white and greys for its colour to be laid on.</summary>
    public const int PlateFrames = 6;
    public static SummitPiece Plate(int frame) => new(frame * 33, 0, 32, 42);
    public static readonly SummitPiece Star = new(200, 0, 17, 17), Spark = new(218, 0, 7, 7), Trail = new(226, 0, 5, 40), Beam = new(232, 0, 56, 200);

    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(SheetWide, SheetHigh);
        for (int y = 0; y < SheetHigh; y++) for (int x = 0; x < SheetWide; x++) c.SetRaw(x, y, new Color(0, 0, 0, 0));
        static Color Grey(float v, float a = 1f) => new((byte)(Math.Clamp(v, 0f, 1f) * 255f), (byte)(Math.Clamp(v, 0f, 1f) * 255f), (byte)(Math.Clamp(v, 0f, 1f) * 255f), (byte)(Math.Clamp(a, 0f, 1f) * 255f));
        for (int f = 0; f < PlateFrames; f++)
        {
            var p = Plate(f);
            float wide = 13f * MathF.Cos(f * MathF.PI / 2f / (PlateFrames - 1)) , edge = f == 0 ? 0f : 2.5f * MathF.Sin(f * MathF.PI / 2f / (PlateFrames - 1)) + 0.5f;
            for (int y = 0; y < p.H; y++)
                for (int x = 0; x < p.W; x++)
                {
                    float u = x + 0.5f - p.W / 2f, v = y + 0.5f - p.H / 2f, tall = 19f;
                    // A slab with its corners cut, its thickness to the right of it as it turns
                    float cut = MathF.Max(0f, MathF.Abs(v) - tall + 6f) * MathF.Max(0.15f, wide / 13f), face = wide - cut;
                    if (MathF.Abs(v) > tall) continue;
                    if (MathF.Abs(u) <= face)
                    {
                        float rim = MathF.Min((face - MathF.Abs(u)) / MathF.Max(0.3f, wide / 13f), tall - MathF.Abs(v));
                        c.SetRaw(p.X + x, p.Y + y, rim < 1.2f ? Grey(0.5f) : rim < 2.6f ? (u + v < 0f ? Grey(1f) : Grey(0.72f)) : rim < 3.6f ? Grey(0.6f) : u * 13f / MathF.Max(1f, wide) + v * 0.6f < -7f ? Grey(0.98f) : Grey(0.84f));
                    }
                    else if (u > 0f && u <= face + edge) c.SetRaw(p.X + x, p.Y + y, Grey(0.42f));
                }
        }
        // A star of four long points and four short, and a small one
        foreach (var (p, s) in new[] { (Star, 8f), (Spark, 3f) })
            for (int y = 0; y < p.H; y++)
                for (int x = 0; x < p.W; x++)
                {
                    float u = MathF.Abs(x - p.W / 2), v = MathF.Abs(y - p.H / 2), a = MathF.Max(0f, 1f - (u * v * 1.6f + MathF.Max(u, v) * 0.6f) / s);
                    if (MathF.Max(u, v) <= s && a > 0.08f) c.SetRaw(p.X + x, p.Y + y, Grey(1f, a > 0.72f ? 1f : a > 0.45f ? 0.75f : 0.4f));
                }
        for (int y = 0; y < Trail.H; y++)
            for (int x = 0; x < Trail.W; x++)
            {
                float u = MathF.Abs(x - 2f) / 2.5f, a = (1f - y / (float)Trail.H) * (1f - u);
                if (a > 0.06f) c.SetRaw(Trail.X + x, Trail.Y + y, Grey(1f, MathF.Floor(a * 5f) / 5f + 0.1f));
            }
        for (int y = 0; y < Beam.H; y++)
            for (int x = 0; x < Beam.W; x++)
            {
                float u = MathF.Abs(x + 0.5f - Beam.W / 2f) / (Beam.W / 2f), up = y / (float)Beam.H, a = MathF.Pow(1f - u, 1.5f) * MathF.Min(1f, up * 1.4f);
                float stepped = MathF.Floor(a * 7f + Dither(x, y)) / 7f;
                if (stepped > 0f) c.SetRaw(Beam.X + x, Beam.Y + y, Grey(1f, stepped * 0.8f));
            }
        return c;
    }

    /// <summary>The halo at the hall's head: how many frames a twelfth of its turn has, and how wide one is.</summary>
    public const int HaloFrames = 8, HaloWide = 208;

    /// <summary>A ring of gold that stands in the air, twelve spearheads round it and a finer ring within, a frame to an eighth of the way from one spearhead to the next.</summary>
    public static PixelCanvas Halo()
    {
        var c = new PixelCanvas(HaloWide * HaloFrames, HaloWide);
        for (int f = 0; f < HaloFrames; f++) PaintHalo(c, f * HaloWide, HaloWide, f / (float)HaloFrames, 1f);
        return c;
    }

    /// <summary>One moment of it by itself, as wide as asked for: what a battle's stage shows.</summary>
    public static PixelCanvas HaloPicture(int wide)
    {
        var c = new PixelCanvas(wide, wide);
        PaintHalo(c, 0, wide, 0f, HaloWide / (float)wide);
        return c;
    }

    private static void PaintHalo(PixelCanvas c, int left, int wide, float turned, float unit)
    {
        for (int y = 0; y < wide; y++)
            for (int x = 0; x < wide; x++)
            {
                c.SetRaw(left + x, y, new Color(0, 0, 0, 0));
                float dx = (x + 0.5f - wide / 2f) * unit, dy = (y + 0.5f - wide / 2f) * unit, r = MathF.Sqrt(dx * dx + dy * dy);
                if (r is < 50f or > 103f) continue;
                float turn = (MathF.Atan2(dx, -dy) / MathF.Tau + 1f) * 12f - turned, f = (turn % 1f + 1f) % 1f, half = MathF.Abs(f - 0.5f) * 2f;
                bool great = (int)MathF.Floor(turn + 24f) % 3 == 0, lit = dx + dy < 0f;
                Color? col = null;
                if (r is >= 70f and < 82f)
                    col = r < 71.2f || r >= 80.8f ? Gold.Dark : r is < 73f or >= 79f ? (lit ? Gold.Light : Gold.Base) : MathF.Abs(f - 0.0f) < 0.06f || f > 0.94f ? Rgb(255, 120, 130) : Mix(Gold.Light, Color.White, 0.55f);
                else if (r is >= 60f and < 62.4f) col = Mix(Gold.Light, Color.White, 0.4f);
                else if (r >= 82f)
                {
                    float tip = great ? 102f : 94f, in1 = (r - 82f) / (tip - 82f);
                    if (in1 < 1f && half < (1f - in1) * (great ? 0.62f : 0.44f)) col = f < 0.5f ? Gold.Light : Gold.Base;
                }
                else if (r is >= 62.4f and < 70f && half < 0.05f) col = Gold.Base;
                else if (r is >= 50f and < 60f && half < (r - 50f) / 10f * 0.2f) col = Mix(Gold.Light, Color.White, 0.3f);
                if (col is { } on) c.SetRaw(left + x, y, on);
            }
    }

    /// <summary>The round floor by itself, glass and all, as wide as asked for, its edges smoothed: what a battle's platforms are laid with.</summary>
    public static PixelCanvas FloorPicture(int wide)
    {
        var c = new PixelCanvas(wide, wide);
        System.Threading.Tasks.Parallel.For(0, wide, y =>
        {
            for (int x = 0; x < wide; x++)
            {
                float r0 = 0f, g0 = 0f, b0 = 0f;
                for (int k = 0; k < 9; k++)
                {
                    float dx = (x + (k % 3 + 0.5f) / 3f - wide / 2f) * 2f * Reach / wide, dy = (y + (k / 3 + 0.5f) / 3f - wide / 2f) * 2f * Reach / wide;
                    var p = Round(dx, dy, out var on) ? on : (dx + dy * 2f + 900f) % 150f is > 20f and < 40f ? Rgb(150, 148, 214) : Rgb(112, 106, 184);
                    (r0, g0, b0) = (r0 + p.R, g0 + p.G, b0 + p.B);
                }
                c.SetRaw(x, y, new Color((byte)(r0 / 9f), (byte)(g0 / 9f), (byte)(b0 / 9f), (byte)255));
            }
        });
        return c;
    }

    /// <summary>The wheel of stars behind a battle's stage, smooth and on black, as light to be added: two arms about a core of gold, seen leaning away.</summary>
    public static PixelCanvas WheelPicture(int wide)
    {
        var c = new PixelCanvas(wide, wide);
        System.Threading.Tasks.Parallel.For(0, wide, y =>
        {
            for (int x = 0; x < wide; x++)
            {
                float dx = (x + 0.5f) / wide * 2f - 1f, dy = ((y + 0.5f) / wide * 2f - 1f) * 1.9f, lean = MathF.Cos(0.3f), over = MathF.Sin(0.3f);
                (dx, dy) = (dx * lean + dy * over, dy * lean - dx * over);
                float r = MathF.Sqrt(dx * dx + dy * dy), a = MathF.Atan2(dy, dx), lr = MathF.Log(r * 9f + 1f);
                float arm = 0.5f + 0.5f * MathF.Cos(2f * a - lr * 4.2f), lump = 0.5f + 0.5f * MathF.Sin(a * 7f - lr * 9f) * MathF.Sin(a * 3f + lr * 15f), fine = GroundBaker.Rand01(x / 2, y / 2, 5711);
                float thick = (MathF.Pow(arm, 1.8f) + 0.1f) * (0.45f + 0.55f * lump) * MathF.Exp(-r * 2.6f) * Math.Clamp(r * 9f, 0f, 1f) * Math.Clamp((1f - r) * 4f, 0f, 1f);
                float core = MathF.Exp(-r * 16f) * 0.9f + MathF.Exp(-r * 6f) * 0.3f * Math.Clamp((1f - r) * 4f, 0f, 1f);
                float star = fine > 0.985f && r < 0.95f ? 0.5f * MathF.Exp(-r * 1.6f) * (0.3f + arm) : 0f;
                float t = Math.Clamp(r * 1.7f, 0f, 1f);
                var hue = t < 0.35f ? PixelCanvas.Mix(Rgb(255, 236, 196), Rgb(255, 166, 150), t / 0.35f) : PixelCanvas.Mix(Rgb(255, 166, 150), Rgb(104, 112, 255), (t - 0.35f) / 0.65f);
                float lit = Math.Clamp(thick * 1.25f + core + star, 0f, 1f);
                c.SetRaw(x, y, new Color((byte)(hue.R * lit), (byte)(hue.G * lit), (byte)(hue.B * lit), (byte)255));
            }
        });
        return c;
    }
}
