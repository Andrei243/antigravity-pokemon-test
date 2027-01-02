using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the top of Sky Pillar and Mt. Silver's summit are painted with (style guide, "High places"): the pillar's courts of warm old
/// stone with the serpent of jade inlaid, and its wall going down into the clouds; the mountain's snow, its trodden path, its rock and
/// its ice; and a sheet of what moves there: pennants, a camp fire, the wind, falling stars, the lights of the north. Our own, GPU-free.
/// </summary>
internal static class HighArt
{
    private const int T = GroundBaker.ArtTile;
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
    private static readonly Color Clear = new(0, 0, 0, 0);
    private static readonly int[] Bayer = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
    private static float Dither(int x, int y) => (Bayer[(y & 3) * 4 + (x & 3)] + 0.5f) / 16f;
    private static int Mod(int a, int n) => (a % n + n) % n;

    private static float Noise(float x, float y, int salt, int around = 0)
    {
        int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y);
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3f - 2f * fx);
        fy = fy * fy * (3f - 2f * fy);
        int W(int v) => around > 0 ? Mod(v, around) : v;
        float a = Rand(W(ix), iy, salt), b = Rand(W(ix + 1), iy, salt), c = Rand(W(ix), iy + 1, salt), d = Rand(W(ix + 1), iy + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
    }

    // ------------------------------------------------------------------ Sky Pillar

    /// <summary>The pillar's stone, warm with the sun of a hundred centuries.</summary>
    public static readonly Tone Sand = Tone.Of(210, 170, 130, 238, 208, 168, 156, 112, 96);
    private static readonly Color SandDeep = Rgb(96, 64, 74), Moss = Rgb(146, 146, 100);
    public static readonly Tone Jade = Tone.Of(38, 138, 92, 104, 206, 138, 18, 82, 74);
    public static readonly Tone Brass = Tone.Of(214, 174, 86, 250, 224, 142, 140, 96, 58);
    /// <summary>The light in the serpent, and in the two stones it lies between.</summary>
    public static readonly Color JadeGlow = Rgb(96, 255, 176), RubyGlow = Rgb(255, 104, 72), SapphireGlow = Rgb(84, 168, 255);

    /// <summary>The serpent's coil in the upper court: its heart in tiles, and its reach in texels.</summary>
    public const float CoilX = 14.5f, CoilZ = 6.1f, CoilReach = 108f;

    /// <summary>The ground the pillar's light is painted for, in tiles.</summary>
    public const int GlowX = 7, GlowZ = 2, GlowWide = 15, GlowDeep = 17;

    private enum Laid { None, Groove, Scale, ScaleLight, ScaleDark, Brass, BrassLight, Eye, Ruby, RubyLight, Sapphire, SapphireLight }

    private static Laid Inlay(int x, int y)
    {
        float dx = x + 0.5f - CoilX * T, dy = y + 0.5f - CoilZ * T, r = MathF.Sqrt(dx * dx + dy * dy);
        if (r < CoilReach)
        {
            // The coil: a body two turns and three quarters long, thick in the middle of its length and thin at its tail
            float a = MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f;
            for (int k = 0; k < 3; k++)
            {
                float turns = a + k;
                if (turns > 2.86f) break;
                float middle = 26f + turns * 27f, body = turns < 0.14f ? 0f : 10.5f * MathF.Min(1f, (2.9f - turns) / 1.1f);
                float off = r - middle;
                if (MathF.Abs(off) > body + 2.4f) continue;
                if (MathF.Abs(off) > body) return MathF.Abs(off) > body + 1.2f ? Laid.Groove : Laid.Brass;
                // scales in rows along it, a line of brass down its back with a fin at every few
                float along = turns * MathF.Tau * middle;
                int row = (int)MathF.Floor(along / 7f);
                float u = along / 7f - row, v = (off + body) / 5f + (row & 1) * 0.5f, f = v - MathF.Floor(v);
                if (MathF.Abs(off) < 1f) return Laid.BrassLight;
                if (row % 6 == 0 && off > 0f) return u < 0.35f ? Laid.BrassLight : Laid.Brass;
                float dome = (f - 0.5f) * (f - 0.5f) * 2.2f + u * u * 0.5f;
                return u > 0.8f || dome > 0.72f ? Laid.ScaleDark : dome < 0.2f ? Laid.ScaleLight : Laid.Scale;
            }
            // Its head, at the heart of the coil: a long jaw, two horns swept back, an eye of brass
            float hx = dx + 1f, hy = dy - 2f;
            float skull = MathF.Abs(hx) - (hy < -14f ? 0f : hy < 8f ? 10f - MathF.Max(0f, -hy - 2f) * 0.45f : 10f - (hy - 8f) * 0.62f);
            if (hy is > -16f and < 23f && skull < 0f)
                return skull > -1.3f ? Laid.Brass : MathF.Abs(MathF.Abs(hx) - 4.6f) < 1.5f && MathF.Abs(hy - 3f) < 2.3f ? Laid.Eye : MathF.Abs(hx) < 0.9f ? Laid.BrassLight : hx < 0f ? Laid.ScaleLight : Laid.Scale;
            float horn = MathF.Abs(MathF.Abs(hx) - (6f - (hy + 6f) * 0.62f));
            if (hy is > -22f and < -5f && horn < 2.2f) return horn < 1f ? Laid.BrassLight : Laid.Brass;
            if (r is > 24f and < 26f) return Laid.Groove;
            return Laid.None;
        }
        // The lower court: a ring of brass, and in it the three of the old tale: the land red and the sea blue, each with the other's
        // heart in it, and between them, holding them apart, the serpent of the sky
        float mx = x + 0.5f - Summit.PillarX * T, my = y + 0.5f - 11.95f * T, q = MathF.Sqrt(mx * mx + my * my * 2.1f), d = MathF.Sqrt(mx * mx + my * my);
        if (q is > 104f and < 106f || q is > 112f and < 114f) return Laid.Groove;
        if (q is >= 106f and <= 112f)
        {
            float beads = (MathF.Atan2(mx, my) / MathF.Tau + 1f) * 54f % 1f;
            return beads < 0.16f ? Laid.Groove : beads < 0.5f ? Laid.BrassLight : Laid.Brass;
        }
        if (d < 47f)
        {
            if (d > 45.6f) return Laid.Groove;
            if (d > 42f) return (MathF.Atan2(mx, my) / MathF.Tau + 1f) * 36f % 1f < 0.5f ? Laid.BrassLight : Laid.Brass;
            if (d > 40.8f) return Laid.Groove;
            // (the line between the two: half a circle one way, half a circle the other)
            float up = MathF.Sqrt((mx * mx) + (my + 20.4f) * (my + 20.4f)), low = MathF.Sqrt((mx * mx) + (my - 20.4f) * (my - 20.4f));
            bool east = my < 0f ? mx > 0f || up < 20.4f : mx > 0f && low > 20.4f;
            float edge = my < 0f ? mx <= 0f ? MathF.Abs(up - 20.4f) : 99f : mx > 0f ? MathF.Abs(low - 20.4f) : 99f;
            if (edge < 3.4f)
            {
                if (edge > 2.5f) return Laid.Groove;
                int scale = (int)MathF.Floor((my + 60f) / 3.5f);
                return edge < 0.7f ? Laid.BrassLight : (scale & 1) == 0 ? Laid.ScaleLight : Laid.Scale;
            }
            foreach (var (cy, h) in new[] { (-20.4f, up), (20.4f, low) })
                if (h < 6.6f) return h > 5.2f ? Laid.Brass : cy < 0f ? mx + my + 20.4f < -2f ? Laid.RubyLight : Laid.Ruby : mx + my - 20.4f < -2f ? Laid.SapphireLight : Laid.Sapphire;
            // flames in the red, waves in the blue
            float wave = east ? my + 2.4f * MathF.Sin(mx / 3.4f) : mx + 2.6f * MathF.Sin(my / 3.8f) + my * 0.2f;
            bool light = Mod((int)MathF.Floor(wave), 9) < 3;
            return east ? light ? Laid.SapphireLight : Laid.Sapphire : light ? Laid.RubyLight : Laid.Ruby;
        }
        return Laid.None;
    }

    public static Color PillarFloor(Summit plan, int x, int y, int held)
    {
        // Great slabs laid in rings in the upper court and in courses below it, worn and split
        float dx = x + 0.5f - CoilX * T, dy = y + 0.5f - CoilZ * T, r = MathF.Sqrt(dx * dx + dy * dy);
        bool seam;
        int stone;
        if (r < CoilReach + 6f && held == 2)
        {
            int ring = (int)(r / 27f);
            float n = 6f + ring * 6f, a = (MathF.Atan2(dx, -dy) / MathF.Tau + 1f) * n + ring * 0.37f, f = a - MathF.Floor(a);
            seam = r % 27f < 1.1f || f * MathF.Tau * r / n < 1.2f;
            stone = ring * 40 + Mod((int)MathF.Floor(a), (int)n);
        }
        else
        {
            int course = (int)MathF.Floor(y / 24f), run = x + Mod(course * 19, 40), wide = 34 + 6 * (course & 1);
            seam = Mod(y, 24) == 0 || Mod(run, wide) == 0;
            stone = course * 97 + run / wide;
        }
        float tone = Rand(stone, 3, 6301), wear = Noise(x / 38f, y / 38f, 6303) * 0.6f + Noise(x / 11f, y / 11f, 6305) * 0.4f;
        var col = Mix(Sand.Base, tone < 0.5f ? Sand.Dark : Sand.Light, MathF.Abs(tone - 0.5f) * 0.55f);
        if (wear > 0.64f) col = Mix(col, Sand.Light, 0.35f); else if (wear < 0.36f) col = Mix(col, Sand.Dark, 0.26f);
        if (Rand(x, y, 6307) < 0.012f) col = Mix(col, SandDeep, 0.4f);
        var laid = held == 2 ? Inlay(x, y) : Laid.None;
        // (here and there a piece of the inlay has been lost)
        if (laid is not (Laid.None or Laid.Groove) && Noise(x / 9f, y / 9f, 6309) < 0.07f) laid = Laid.Groove;
        col = laid switch
        {
            Laid.Groove => SandDeep,
            Laid.Scale => Mix(Jade.Base, col, 0.1f),
            Laid.ScaleLight => Jade.Light,
            Laid.ScaleDark => Jade.Dark,
            Laid.Brass => Mix(Brass.Base, Brass.Dark, 0.25f),
            Laid.BrassLight => Brass.Light,
            Laid.Eye => Rgb(255, 232, 120),
            Laid.Ruby => Rgb(170, 50, 52),
            Laid.RubyLight => Rgb(214, 92, 66),
            Laid.Sapphire => Rgb(44, 78, 156),
            Laid.SapphireLight => Rgb(84, 142, 208),
            _ => seam ? Mix(SandDeep, Moss, Noise(x / 21f, y / 21f, 6311) > 0.6f ? 0.55f : 0f) : col
        };
        // Cracks that run through stone and inlay alike
        float split = MathF.Abs(Noise(x / 29f, y / 29f, 6313) - 0.5f) + 0.02f * Rand(x / 2, y / 2, 6315);
        if (split < 0.014f && Noise(x / 70f, y / 70f, 6317) > 0.48f) col = Mix(SandDeep, col, 0.15f);
        if (laid == Laid.None && !seam && Noise(x / 17f, y / 13f, 6319) > 0.84f) col = Mix(col, Moss, 0.16f + 0.24f * Dither(x, y));
        // The stair down, in the south face of the wall between the courts
        int hx = x - 16 * T, hy = y - 13 * T;
        if (hx is >= -5 and < T + 5 && hy is >= 10 and < 2 * T)
        {
            bool frame = hx is < 0 or >= T || hy < 16;
            if (frame) return hx is -5 or T + 4 || hy == 10 ? SandDeep : hx is -4 || hy == 11 ? Brass.Light : hx is -1 or T || hy == 15 ? SandDeep : hy % 16 == 0 ? SandDeep : Mix(Sand.Base, Sand.Light, 0.5f);
            int step = (2 * T - 1 - hy) / 8, v = (2 * T - 1 - hy) % 8;
            return Mix(v == 7 ? Sand.Light : v == 0 ? SandDeep : Sand.Base, Rgb(26, 16, 30), Math.Clamp(step * 0.19f, 0f, 0.96f));
        }
        return Rimmed(plan, x, y, col, Sand.Light, SandDeep);
    }

    // The broken edge of a floor: lit where it is turned to the light, dark where it is turned away
    private static Color Rimmed(Summit plan, int x, int y, Color col, Color light, Color dark)
    {
        for (int d = 1; d <= 3; d++)
        {
            if (plan.AtTexel(x - d, y) == 0 || plan.AtTexel(x, y - d) == 0) return d < 3 ? Mix(col, light, d == 1 ? 0.8f : 0.4f) : col;
            if (plan.AtTexel(x + d, y) == 0 || plan.AtTexel(x, y + d) == 0) return Mix(col, dark, d == 1 ? 0.65f : 0.3f);
        }
        return col;
    }

    /// <summary>The light in the pillar's inlay, for the renderer to lay over it.</summary>
    public static PixelCanvas PillarGlow(Summit plan)
    {
        var c = new PixelCanvas(GlowWide * T, GlowDeep * T);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int wx = x + GlowX * T, wy = y + GlowZ * T;
                var laid = plan.AtTexel(wx, wy) == 2 && Noise(wx / 9f, wy / 9f, 6309) >= 0.07f ? Inlay(wx, wy) : Laid.None;
                c.SetRaw(x, y, laid switch
                {
                    Laid.Scale => JadeGlow with { A = 90 },
                    Laid.ScaleLight => JadeGlow with { A = 190 },
                    Laid.BrassLight => Rgb(190, 255, 190) with { A = 150 },
                    Laid.Eye => Rgb(255, 248, 190),
                    Laid.RubyLight => RubyGlow with { A = 210 },
                    Laid.Ruby => RubyGlow with { A = 110 },
                    Laid.SapphireLight => SapphireGlow with { A = 210 },
                    Laid.Sapphire => SapphireGlow with { A = 110 },
                    _ => Clear
                });
            }
        return c;
    }

    /// <summary>
    /// The pillar's wall under its broken top: courses of great blocks between buttresses, a frieze of the serpent in jade, holes the
    /// wind has worn, and its foot going out in the air so far down.
    /// </summary>
    public static PixelCanvas PillarWall()
    {
        var c = new PixelCanvas(SummitArt.CliffWide, SummitArt.CliffDeep);
        var haze = Rgb(150, 178, 220);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float point = 176f + 44f * Noise(x / 32f, 0f, 6321, c.Width / 32);
                if (y > point || (point - y) / 26f < Dither(x, y)) { c.SetRaw(x, y, Clear); continue; }
                int course = y / 18, v = y % 18, run = (x + course * 16) % c.Width, block = run / 32, u = run % 32;
                var body = Mix(Sand.Base, Sand.Dark, 0.25f + 0.5f * Rand(block, course, 6323));
                var col = v == 17 || u == 31 ? SandDeep : v == 0 || u == 0 ? Mix(body, Sand.Light, 0.5f) : v == 16 || u == 30 ? Mix(body, SandDeep, 0.4f) : body;
                if (Noise(x / 8f, y / 7f, 6325, c.Width / 8) > 0.8f) col = Mix(col, SandDeep, 0.45f);
                // a buttress every four blocks
                int b = x % 128;
                if (b < 22) col = b is 0 or 21 ? SandDeep : v == 17 ? Mix(SandDeep, Sand.Dark, 0.3f) : b < 5 ? Sand.Light : b < 15 ? Mix(Sand.Base, Sand.Light, 0.25f) : Mix(Sand.Base, Sand.Dark, 0.7f);
                if (y is >= 26 and < 48 && b >= 22)
                {
                    float wave = 37f + 5.5f * MathF.Sin(x / 128f * MathF.Tau * 2f), off = y - wave;
                    col = y is 26 or 47 ? SandDeep : y is 27 or 46 ? Brass.Base : MathF.Abs(off) < 3.4f ? MathF.Abs(off) < 0.8f ? Brass.Light : off < 0f ? Jade.Light : Jade.Base : MathF.Abs(off) < 4.6f ? Jade.Dark : Mix(SandDeep, Sand.Dark, 0.45f);
                }
                if (y < 5) col = y == 0 ? Sand.Light : y == 4 ? SandDeep : Mix(Sand.Base, Sand.Light, 0.3f);
                c.SetRaw(x, y, Mix(col, haze, Math.Clamp((y - 56f) / 150f, 0f, 0.8f)));
            }
        return c;
    }

    /// <summary>The rough underside of a piece of the court that has come away.</summary>
    public static PixelCanvas PillarRoot()
    {
        var c = new PixelCanvas(SummitArt.RootWide, SummitArt.RootDeep);
        var grey = SummitArt.Root();
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                var g = grey.Get(x, y);
                float l = (g.R + g.G + g.B) / 765f;
                c.SetRaw(x, y, g.A == 0 ? Clear : l > 0.62f ? Mix(Sand.Base, Sand.Light, (l - 0.62f) * 4f) : Mix(SandDeep, Sand.Base, l * 1.5f - 0.1f));
            }
        return c;
    }

    /// <summary>A block of the pillar's stone from the front, and its top.</summary>
    public static void PaintBlock(PixelCanvas c, bool carved)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Sand);
        for (int x = 2; x < c.Width - 2; x++)
            for (int y = 2; y < c.Height - 2; y++)
            {
                if (carved && c.Height > 10)
                {
                    float wave = c.Height / 2f + (c.Height / 2f - 5f) * MathF.Sin(x / 24f * MathF.Tau), off = y - wave;
                    if (MathF.Abs(off) < 2.2f) { c.SetRaw(x, y, off < -0.8f ? Jade.Light : Jade.Base); continue; }
                }
                if (x % 30 == 29) c.SetRaw(x, y, SandDeep);
                else if (Rand(x, y, 6331) < 0.03f) c.SetRaw(x, y, Mix(Sand.Base, Sand.Dark, 0.6f));
            }
    }

    public static void PaintBlockTop(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int rim = Math.Min(Math.Min(x, y), Math.Min(c.Width - 1 - x, c.Height - 1 - y));
                c.SetRaw(x, y, rim == 0 ? Sand.Light : x % 30 == 29 ? SandDeep : rim is 5 or 6 && c.Height > 30 ? rim == 5 ? SandDeep : Jade.Base : rim > 9 && c.Height > 30 && MathF.Abs(y - c.Height / 2f - 3.5f * MathF.Sin(x / 5.4f)) < 1.6f ? y < c.Height / 2f + 3.5f * MathF.Sin(x / 5.4f) ? Brass.Light : Brass.Base : Noise(x / 6f, y / 6f, 6333) > 0.66f ? Mix(Sand.Light, Moss, 0.25f) : Mix(Sand.Base, Sand.Light, 0.25f + 0.2f * Rand(x / 30, 1, 6335)));
            }
    }

    /// <summary>A serpent's head of stone on a neck that rises out of the floor, looking left (turned about for the other side), a jewel in its brow.</summary>
    public const int SerpentWide = 46, SerpentHigh = 62;

    public static void PaintSerpent(PixelCanvas c, bool turned)
    {
        for (int y = 0; y < c.Height; y++)
            for (int xx = 0; xx < c.Width; xx++)
            {
                int x = turned ? c.Width - 1 - xx : xx;
                Color? col = null;
                // the neck: an S from a square foot
                float v = (c.Height - 1 - y) / (float)c.Height, mid = 29f - 7f * MathF.Sin(v * 3.4f), half = 9f - 3.2f * v;
                float off = x + 0.5f - mid;
                if (y > 14 && MathF.Abs(off) < half)
                    col = MathF.Abs(off) > half - 1.1f ? SandDeep : off < -half * 0.2f ? (y / 4 & 1) == 0 ? Sand.Light : Sand.Base : (y / 4 & 1) == 0 ? Mix(Sand.Base, Sand.Dark, 0.4f) : Sand.Dark;
                if (y > 14 && off > half - 4f && off < half + 2.5f && y % 9 < 5) col = Jade.Base;
                // the skull: a long muzzle to the left, brow and horn
                float hx = x + 0.5f - 20f, hy = y + 0.5f - 14f;
                float top = hx < -4f ? -2.5f - (hx + 18f) * 0.28f : -7.5f, low = hx < 6f ? 6.5f + hx * 0.1f : 8f;
                if (hx is > -18f and < 13f && hy > top && hy < low)
                {
                    col = hy < top + 1.2f ? Sand.Light : hy > low - 1.2f ? SandDeep : hy is > 2f and < 3.4f && hx < 3f ? SandDeep : hx < -2f ? Mix(Sand.Base, Sand.Light, 0.3f) : Sand.Base;
                    float ex = hx - 1f, ey = hy + 2.2f;
                    if (ex * ex + ey * ey * 1.6f < 7f) col = ex * ex + ey * ey < 2.4f ? Rgb(220, 255, 220) : Jade.Light;
                }
                float horn = hy + 7f + (hx - 6f) * 0.34f;
                if (hx is > 4f and < 26f && MathF.Abs(horn) < 2.8f - (hx - 4f) * 0.1f) col = horn < 0f ? Brass.Light : Brass.Base;
                float fin = hy - 4f - (hx - 8f) * 0.6f;
                if (hx is > 8f and < 19f && MathF.Abs(fin) < 2.4f - (hx - 8f) * 0.15f) col = Jade.Dark;
                if (y >= c.Height - 7 && x is > 13 and < 45) col = y == c.Height - 7 ? Sand.Light : y == c.Height - 1 ? SandDeep : Sand.Dark;
                c.SetRaw(xx, y, col ?? Clear);
            }
    }

    /// <summary>A hoop of a stone serpent's body, out of the floor and into it again, fins of jade along its back.</summary>
    public const int HoopWide = 38, HoopHigh = 30;

    public static void PaintHoop(PixelCanvas c, bool turned)
    {
        for (int y = 0; y < c.Height; y++)
            for (int xx = 0; xx < c.Width; xx++)
            {
                int x = turned ? c.Width - 1 - xx : xx;
                float dx = x + 0.5f - 19f, dy = c.Height - y - 0.5f, r = MathF.Sqrt(dx * dx + dy * dy * 0.72f), a = MathF.Atan2(dx, dy);
                Color? col = null;
                if (r is > 7.5f and < 17f)
                {
                    float across = (r - 7.5f) / 9.5f;
                    int ring = (int)MathF.Floor((a + 4f) * 7f);
                    col = across is < 0.1f or > 0.9f ? SandDeep : across > 0.58f ? (ring & 1) == 0 ? Sand.Light : Mix(Sand.Light, Sand.Base, 0.5f) : across > 0.3f ? (ring & 1) == 0 ? Sand.Base : Mix(Sand.Base, Sand.Dark, 0.5f) : Sand.Dark;
                    if (MathF.Abs(across - 0.66f) < 0.09f) col = Jade.Base;
                }
                else if (r < 20.5f && r >= 17f && MathF.Floor((a + 4f) * 4.2f) % 2 == 0f && MathF.Abs(a) < 1.25f) col = r > 19.4f ? Jade.Dark : a < 0f ? Jade.Light : Jade.Base;
                c.SetRaw(xx, y, col ?? Clear);
            }
    }

    // ------------------------------------------------------------------ Mt. Silver

    private static readonly Color SnowLight = Rgb(208, 219, 238), Snow = Rgb(188, 202, 228), SnowShade = Rgb(156, 173, 211), SnowDeep = Rgb(120, 138, 188);
    private static readonly Color[] Crag = { Rgb(150, 158, 186), Rgb(112, 118, 150), Rgb(84, 86, 120), Rgb(60, 58, 92) };
    private static readonly Color[] Ice = { Rgb(214, 240, 252), Rgb(150, 206, 238), Rgb(92, 152, 208), Rgb(54, 96, 164) };

    /// <summary>Where the camp fire burns beside the head of the path, in tiles.</summary>
    public const float FireX = 33.2f, FireZ = 13.0f;

    public static Color SilverFloor(Summit plan, int x, int y)
    {
        float tx = (x + 0.5f) / T, tz = (y + 0.5f) / T, away = tx - Summit.SilverX, off = MathF.Max(0f, MathF.Abs(away) - 1.5f);
        bool east = away > 0f;
        float reach = Summit.SilverReach(tz, east), t = off / reach;
        if (tz < 5f) t = MathF.Max(t, (5f - tz) / 3.6f);
        if (tz > Summit.SilverMouth + 0.6f) t = MathF.Max(t, (tz - Summit.SilverMouth - 0.6f) / 3.6f);
        // (the mountain goes out into the clouds in a scatter of texels)
        if (t > 0.74f && (t - 0.74f) / 0.3f > Dither(x, y)) return Clear;

        // Snow laid in drifts, ribbed by the wind that comes over the ridge from the west
        float drift = Noise(x / 54f, y / 40f, 6401) * 0.62f + Noise(x / 19f, y / 15f, 6403) * 0.38f;
        float rib = MathF.Sin((x * 0.9f + y * 0.42f + 20f * Noise(x / 36f, y / 30f, 6405)) / 5.2f);
        float light = drift * 1.25f - 0.28f + rib * 0.1f + (east ? -0.34f : 0.14f) * Math.Clamp(off * 0.7f, 0f, 1f) + (Dither(x, y) - 0.5f) * 0.14f;
        var col = light > 0.52f ? SnowLight : light > 0.24f ? Snow : light > 0.02f ? SnowShade : SnowDeep;

        // Rock where it is too steep for the snow to lie, in facets that lean with the ridge
        float steep = Math.Clamp(off / 2.2f, 0f, 1f) * (0.45f + 0.55f * t), bare = Noise(x / 27f, y / 21f, 6407) * 0.64f + Noise(x / 9f, y / 8f, 6409) * 0.36f;
        if (off > 0.35f && bare < 0.16f + 0.42f * steep)
        {
            float facet = Noise((x + y * (east ? -0.5f : 0.5f)) / 11f, y / 19f, 6411);
            int k = Math.Clamp((int)(facet * 4.4f + (east ? 0.9f : -0.5f)), 0, 3);
            col = Crag[k];
            if (bare > 0.10f + 0.42f * steep) col = Mix(Crag[3], SnowDeep, 0.35f);
            if (Noise(x / 13f, y / 16f, 6413) > 0.72f) col = Ice[Math.Clamp((int)(facet * 4f), 0, 3)];
        }
        // The path: trodden, its edges banked, the prints of everyone who has come up it
        if (tz is >= Summit.SilverHead and < Summit.SilverMouth + 1 && off <= 0f && (tz - Summit.SilverHead) / 1.7f > Dither(x, y))
        {
            float rim = 1.5f - MathF.Abs(away) + 0.34f * (Noise(away < 0f ? 1f : 5f, y / 17f, 6427) - 0.5f), wander = 5f * MathF.Sin(y / 46f) + 4f * Noise(0f, y / 30f, 6415);
            if (rim > 0.14f) col = Mix(col, Snow, 0.55f);
            if (rim < 0.16f + 0.1f * Noise(0f, y / 9f, 6417) && Noise(away < 0f ? 3f : 7f, y / 21f, 6429) > 0.3f + 0.3f * Dither(x, y)) col = away < 0f ? SnowLight : SnowShade;
            for (int line = 0; line < 2; line++)
            {
                float wx = x + 0.5f - Summit.SilverX * T - wander - (line == 0 ? -16f : 13f);
                int step = (int)MathF.Floor((y + line * 7) / 11f), v = Mod(y + line * 7, 11);
                float foot = (step & 1) == 0 ? -4f : 3f;
                if (MathF.Abs(wx - foot) < 2.1f && v is >= 2 and < 8) col = v == 2 || wx - foot > 1.1f ? SnowDeep : SnowShade;
                else if (MathF.Abs(wx - foot) < 2.1f && v == 8) col = SnowLight;
            }
            // Steps cut where it climbs
            if (tz is >= 13f and < 15f)
            {
                int v = Mod(y, 8);
                col = v == 0 ? SnowLight : v == 6 ? SnowShade : v == 7 ? SnowDeep : Mix(Snow, Ice[1], 0.18f + 0.12f * Rand(x / 9, y / 8, 6419));
            }
        }
        // Bare ground round the fire, wet and dark, with a ring of melting snow
        float fx = (tx - FireX) * 0.86f, fz = tz - FireZ + 0.1f, fire = MathF.Sqrt(fx * fx + fz * fz) + 0.13f * (Noise(x / 7f, y / 7f, 6421) - 0.5f);
        if (fire < 0.98f && off > 0f) col = fire < 0.72f ? Rand(x / 2, y / 2, 6423) < 0.2f ? Rgb(96, 82, 84) : Rgb(74, 62, 70) : fire < 0.8f ? Rgb(104, 106, 134) : SnowShade;
        // The cave's mouth, a hole in the snow with stones set round it
        float hx = tx - 30.5f, hz = (tz - Summit.SilverMouth - 0.48f) * 1.05f, hole = MathF.Sqrt(hx * hx + hz * hz);
        if (hole < 0.66f)
        {
            if (hole < 0.46f) col = Mix(Rgb(16, 14, 34), Rgb(48, 48, 84), Math.Clamp((hz + 0.3f) * 0.9f, 0f, 1f));
            else
            {
                float a = (MathF.Atan2(hx, hz) / MathF.Tau + 1f) * 9f, f = a - MathF.Floor(a);
                col = f < 0.1f || hole > 0.63f ? Crag[3] : hz < 0f && hole > 0.55f ? SnowLight : Crag[Math.Clamp((int)(Rand((int)a % 9, 1, 6425) * 2.4f) + (hx > 0f ? 1 : 0), 0, 3)];
            }
        }
        return col;
    }

    /// <summary>The mountain's side where the ridge breaks off toward the south: ribs of rock hung with ice, going down into the haze.</summary>
    public static PixelCanvas SilverCliff()
    {
        var c = new PixelCanvas(SummitArt.CliffWide, SummitArt.CliffDeep);
        var haze = Rgb(168, 186, 224);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float point = 60f + 70f * Noise(x / 32f, 0f, 6431, c.Width / 32);
                if (y > point || (point - y) / 30f < Dither(x, y)) { c.SetRaw(x, y, Clear); continue; }
                float facet = Noise((x + 5f * Noise(0f, y / 15f, 6433)) / 16f, y / 46f, 6435, c.Width / 16) * 0.6f + Noise(x / 8f, y / 20f, 6437, c.Width / 8) * 0.4f;
                var col = Crag[Math.Clamp((int)(facet * 4.6f), 0, 3)];
                float hang = 8f + 30f * MathF.Max(0f, Noise(x / 4f, 0f, 6439, c.Width / 4) - 0.35f);
                if (y < hang) col = y < 4 ? SnowLight : Ice[Math.Clamp((int)(y / hang * 3f + facet), 0, 3)];
                c.SetRaw(x, y, Mix(col, haze, Math.Clamp((y - 20f) / 110f, 0f, 0.8f)));
            }
        return c;
    }

    /// <summary>The mountain's own head: three spires of rock leaning together, sheathed in ice and hung with snow.</summary>
    public const int CragWide = 196, CragHigh = 158;

    public static void PaintCrag(PixelCanvas c)
    {
        (float X, float Top, float Half, float Lean, int Salt)[] spires = { (56f, 46f, 44f, -7f, 1), (150f, 34f, 46f, 9f, 2), (100f, 4f, 60f, 3f, 3), (27f, 88f, 29f, -4f, 4), (177f, 94f, 25f, 5f, 5) };
        for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) c.SetRaw(x, y, Clear);
        foreach (var (sx, top, half, lean, salt) in spires)
            for (int y = (int)top; y < c.Height; y++)
            {
                float v = (y - top) / (c.Height - top), mid = sx + lean * (1f - v);
                // (broken down in steps: a shelf, then a face, on either side by itself)
                float Reach(int side) => half * (0.05f + 0.95f * MathF.Pow(v, 0.86f)) + (4f + 5f * v) * (Noise(y / 13f, salt * 3f + side * 17f, 6441) - 0.5f) + 3f * (Noise(y / 4f, salt * 5f + side * 11f, 6455) - 0.5f);
                float west = Reach(0), east = Reach(1);
                // The ridge that parts its lit face from the dark one wanders down it, a lesser one on each face
                float ridge = mid + 2f + (y - top) * 0.05f * (salt % 2 == 0 ? 1f : -1f) + 12f * v * (Noise(y / 15f, salt * 7f, 6443) - 0.5f) + 3f * (Noise(y / 5f, salt * 9f, 6457) - 0.5f);
                for (int x = Math.Max(0, (int)(mid - west)); x < c.Width && x + 0.5f < mid + east; x++)
                {
                    bool lit = x + 0.5f < ridge;
                    float across = lit ? (ridge - x) / MathF.Max(1f, ridge - mid + west) : (x - ridge) / MathF.Max(1f, mid + east - ridge), run = x + (lit ? 0.62f : -0.62f) * (y - top);
                    // ribs of rock that come down off the ridge, each with a lit side and a dark
                    float rib = run / 11f + 0.9f * Noise(x / 16f, y / 12f, 6445 + salt), f = rib - MathF.Floor(rib), gully = Noise(run / 8f, y / 34f, 6447 + salt);
                    int k = lit ? f < 0.52f ? 0 : 1 : f < 0.34f ? 1 : f < 0.72f ? 2 : 3;
                    var col = Crag[k];
                    // snow lies in the gullies and on the head of it, thinner the lower and the steeper
                    float snow = 0.86f - 0.72f * v + (gully - 0.5f) * 1.5f - (lit ? 0f : 0.2f) - 0.22f * across;
                    if (snow > 0.34f) col = lit ? gully > 0.72f ? SnowLight : Snow : SnowShade;
                    else if (snow > 0.24f) col = lit ? SnowShade : SnowDeep;
                    // and ice where water came down a cleft and stayed
                    else if (Noise(run / 6f, salt * 13f, 6451) > 0.74f && v > 0.24f) col = Ice[lit ? (x + y / 7) % 5 == 0 ? 0 : 1 : (x + y / 6) % 5 == 0 ? 1 : 2];
                    if (x < mid - west + 1.2f && lit) col = Mix(col, SnowLight, 0.5f);
                    if (x + 0.5f > mid + east - 1.3f) col = Mix(col, Crag[3], 0.75f);
                    c.SetRaw(x, y, col);
                }
            }
        // Its foot is buried: a drift laid against it, high where the wind turns, that runs out to nothing at either side
        for (int x = 0; x < c.Width; x++)
        {
            float u = (x + 0.5f) / c.Width, high = (6f + 15f * Noise(x / 21f, 1f, 6459) + 4f * Noise(x / 7f, 2f, 6463)) * MathF.Min(1f, MathF.Min(u, 1f - u) * 7f), foot = 3.5f * Noise(x / 13f, 3f, 6465) + 5f * MathF.Max(0f, 1f - MathF.Min(u, 1f - u) * 9f);
            for (int y = (int)(c.Height - high); y < c.Height; y++)
            {
                float d = y - (c.Height - high);
                c.SetRaw(x, y, c.Height - y <= foot ? Clear : d < 1.5f ? SnowLight : d < 6f + 4f * (Dither(x, y) - 0.5f) ? Snow : Mix(Snow, SnowShade, u > 0.55f ? 0.8f : 0.35f));
            }
            for (int y = (int)(c.Height - foot); y < c.Height; y++) c.SetRaw(x, y, Clear);
        }
    }

    /// <summary>The tent: a dome of red and white cloth, snow on its shoulder, light in its door.</summary>
    public const int TentWide = 74, TentHigh = 46;

    public static void PaintTent(PixelCanvas c)
    {
        Color red = Rgb(206, 62, 52), redDark = Rgb(142, 34, 46), redLight = Rgb(234, 104, 82), cloth = Rgb(226, 222, 220), clothDark = Rgb(168, 164, 184);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float dx = (x + 0.5f - c.Width / 2f) / (c.Width / 2f - 1f), v = (c.Height - y - 0.5f) / (c.Height - 1f), dome = dx * dx + v * v * 0.98f;
                if (dome > 1f) { c.SetRaw(x, y, Clear); continue; }
                float seam = dx / MathF.Sqrt(MathF.Max(0.02f, 1f - v * v * 0.98f));
                int panel = (int)MathF.Floor(seam * 2.5f + 2.5f);
                var col = panel % 2 == 0 ? dx < -0.2f ? redLight : dx < 0.45f ? red : redDark : dx < 0.3f ? cloth : clothDark;
                if (MathF.Abs(seam * 2.5f + 2.5f - MathF.Round(seam * 2.5f + 2.5f)) < 0.05f) col = redDark;
                float door = MathF.Abs(dx + 0.04f) * 2.5f + v * 1.28f;
                if (door < 0.92f) col = door > 0.84f ? redDark : Mix(Rgb(255, 208, 124), Rgb(190, 96, 70), v * 1.4f);
                if (v > 0.66f && dx < 0.5f && Noise(x / 8f, y / 7f, 6461) + (v - 0.66f) * 1.6f > 0.62f) col = dx < 0f ? SnowLight : SnowShade;
                if (dome > 0.94f) col = Mix(col, redDark, 0.7f);
                if (v < 0.07f) col = (x / 5 & 1) == 0 ? Snow : SnowShade;
                c.SetRaw(x, y, col);
            }
    }

    /// <summary>A pole by the path: weathered wood bound with cloth, snow on its head.</summary>
    public static void PaintPole(PixelCanvas c)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int u = x - (c.Width - 5) / 2;
                Color? col = u is < 0 or > 4 ? null : u is 0 or 4 ? Rgb(66, 44, 48) : u == 1 ? Rgb(178, 136, 104) : u == 2 ? Rgb(140, 98, 78) : Rgb(104, 70, 64);
                if (y < 4) col = u is >= -1 and <= 5 && (y > 0 || u is >= 1 and <= 3) ? y < 3 ? SnowLight : SnowShade : null;
                if (y is >= 9 and < 15 && u is >= 0 and <= 4) col = y is 9 or 14 ? Rgb(150, 34, 46) : Rgb(214, 64, 54);
                if (y > c.Height - 4 && (u is >= -2 and <= 6)) col = y == c.Height - 3 && u is < 0 or > 4 ? SnowLight : Snow;
                c.SetRaw(x, y, col ?? Clear);
            }
    }

    /// <summary>The fire's logs and the stones about it.</summary>
    public static void PaintHearth(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                Color? col = null;
                float dx = x + 0.5f - w / 2f;
                float one = y - (h - 8f) - dx * 0.34f, two = y - (h - 8f) + dx * 0.34f;
                if (MathF.Abs(dx) < 11f && MathF.Abs(one) < 2.4f) col = one < -1f ? Rgb(150, 92, 66) : Rgb(92, 50, 50);
                if (MathF.Abs(dx) < 11f && MathF.Abs(two) < 2.4f) col = two < -1f ? Rgb(170, 106, 72) : Rgb(108, 60, 54);
                if (MathF.Abs(dx) < 5f && y > h - 11 && y < h - 5) col = (x + y) % 3 == 0 ? Rgb(255, 176, 74) : Rgb(226, 92, 46);
                for (int k = 0; k < 5; k++)
                {
                    float sx = dx - (k - 2) * 6.4f, sy = y - (h - 3.5f - (k is 0 or 4 ? 2f : 0f));
                    if (sx * sx * 0.8f + sy * sy < 8.5f) col = sx + sy < -1.5f ? Crag[0] : sx + sy < 1.5f ? Crag[1] : Crag[2];
                }
                c.SetRaw(x, y, col ?? Clear);
            }
    }

    // ------------------------------------------------------------------ the sheet

    public const int SheetWide = 400, SheetHigh = 224;
    public const int PennantFrames = 4, FlameFrames = 8;
    /// <summary>A pennant flying, in greys for its colour; a knot of the cord they hang from; a tongue of fire.</summary>
    public static SummitPiece Pennant(int frame) => new(frame * 15, 0, 14, 19);
    public static readonly SummitPiece Knot = new(62, 0, 2, 2);
    public static SummitPiece Flame(int frame) => new(70 + frame * 23, 0, 22, 34);
    /// <summary>A stroke of wind, a star falling, a stretch of the lights of the north.</summary>
    public static readonly SummitPiece Gust = new(0, 40, 128, 7), Meteor = new(130, 40, 96, 58), Aurora = new(0, 100, 256, 120);
    /// <summary>A flake of snow driven by the wind, and a scale of jade light.</summary>
    public static readonly SummitPiece Flake = new(64, 4, 3, 3), Scale = new(260, 0, 9, 9);

    public static PixelCanvas Sheet()
    {
        var c = new PixelCanvas(SheetWide, SheetHigh);
        for (int y = 0; y < SheetHigh; y++) for (int x = 0; x < SheetWide; x++) c.SetRaw(x, y, Clear);
        static Color Grey(float g, float a = 1f) { byte v = (byte)(Math.Clamp(g, 0f, 1f) * 255f); return new(v, v, v, (byte)(Math.Clamp(a, 0f, 1f) * 255f)); }
        for (int f = 0; f < PennantFrames; f++)
        {
            var at = Pennant(f);
            for (int y = 0; y < at.H; y++)
            {
                float v = y / (float)(at.H - 1), blow = 3.6f * v * MathF.Sin(f / (float)PennantFrames * MathF.Tau + v * 3f) + 2.5f * v;
                for (int x = 0; x < at.W; x++)
                {
                    float dx = x + 0.5f - 5.5f - blow;
                    if (MathF.Abs(dx) > 4.6f || v > 0.86f && MathF.Abs(dx) < (v - 0.86f) * 26f) continue;
                    float fold = MathF.Sin(f / (float)PennantFrames * MathF.Tau + v * 5f + dx * 0.5f);
                    c.SetRaw(at.X + x, at.Y + y, Grey(y == 0 ? 0.7f : y is 7 or 8 or 11 && MathF.Abs(dx) < 2.6f ? 0.58f : fold > 0.3f ? 1f : fold > -0.4f ? 0.86f : 0.7f));
                }
            }
        }
        for (int y = 0; y < 2; y++) for (int x = 0; x < 2; x++) c.SetRaw(Knot.X + x, Knot.Y + y, Rgb(70, 52, 66));
        for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) if (x == 1 || y == 1) c.SetRaw(Flake.X + x, Flake.Y + y, Color.White);
        for (int f = 0; f < FlameFrames; f++)
        {
            var at = Flame(f);
            float phase = f / (float)FlameFrames * MathF.Tau;
            for (int y = 0; y < at.H; y++)
                for (int x = 0; x < at.W; x++)
                {
                    float v = 1f - (y + 0.5f) / at.H, dx = x + 0.5f - at.W / 2f - 2.6f * v * MathF.Sin(phase + v * 4f);
                    float high = 0.92f + 0.1f * MathF.Sin(phase * 2f), half = 9.4f * MathF.Pow(MathF.Max(0f, 1f - v / high), 0.72f) * MathF.Min(1f, 0.45f + v * 3.4f);
                    // (two small tongues beside the great one)
                    float side = MathF.Abs(MathF.Abs(x + 0.5f - at.W / 2f) - 6.5f), little = 2.8f * MathF.Max(0f, 1f - v / (0.4f + 0.16f * MathF.Sin(phase + (x < at.W / 2 ? 0f : 2.5f))));
                    float d = MathF.Min(half < 0.3f ? 9f : MathF.Abs(dx) / half, little < 0.5f ? 9f : side / little);
                    if (d > 1f) continue;
                    float heat = (1f - d) * 0.9f + (1f - v) * 0.5f;
                    c.SetRaw(at.X + x, at.Y + y, heat > 0.95f ? Rgb(255, 246, 196) : heat > 0.66f ? Rgb(255, 206, 92) : heat > 0.36f ? Rgb(250, 138, 48) : Rgb(212, 66, 44));
                }
        }
        for (int y = 0; y < Gust.H; y++)
            for (int x = 0; x < Gust.W; x++)
            {
                float u = x / (float)Gust.W, mid = 3f + 1.8f * MathF.Sin(u * 5f), a = MathF.Sin(MathF.PI * u) * MathF.Max(0f, 1f - MathF.Abs(y - mid) * 0.85f);
                if (a > 0.04f) c.SetRaw(Gust.X + x, Gust.Y + y, Grey(1f, a));
            }
        for (int y = 0; y < Meteor.H; y++)
            for (int x = 0; x < Meteor.W; x++)
            {
                // (it falls toward the lower left, its tail behind it)
                float u = (x + 0.5f) / Meteor.W, line = (1f - u) * (Meteor.H - 5f) + 1f, off = MathF.Abs(y - line), a = (1f - u) * (1f - u) * MathF.Max(0f, 1f - off * (0.4f + 1.1f * u));
                float hx = x - 3f, hy = y - (Meteor.H - 6f), head = hx * hx + hy * hy;
                if (head < 12f) a = MathF.Max(a, 1f - head / 14f);
                if (a > 0.04f) c.SetRaw(Meteor.X + x, Meteor.Y + y, Grey(1f, a));
            }
        for (int y = 0; y < Scale.H; y++)
            for (int x = 0; x < Scale.W; x++)
            {
                float dx = x - 4f, v = y / 8f, half = 4.2f * MathF.Sqrt(MathF.Max(0f, 1f - v * v));
                if (MathF.Abs(dx) <= half) c.SetRaw(Scale.X + x, Scale.Y + y, Grey(dx < 0f ? 1f : 0.74f));
            }
        // The lights: rays of every length on a fold that comes round again, bright at the foot and going out above
        for (int x = 0; x < Aurora.W; x++)
        {
            float ray = 0.55f * Noise(x / 8f, 1f, 6471, Aurora.W / 8) + 0.45f * Noise(x / 2f, 2f, 6473, Aurora.W / 2), foot = 12f + 9f * MathF.Sin(x / (float)Aurora.W * MathF.Tau * 2f);
            for (int y = 0; y < Aurora.H; y++)
            {
                float up = Aurora.H - 1 - y - foot;
                float a = up < 0f ? MathF.Exp(up / 2.6f) * 0.8f : MathF.Exp(-up / (18f + 62f * ray));
                a *= 0.35f + 0.65f * ray;
                a *= MathF.Min(1f, y / 22f);
                a = MathF.Floor(a * 12f + Dither(x, y)) / 12f;
                if (a > 0.02f) c.SetRaw(Aurora.X + x, Aurora.Y + y, Grey(1f, a));
            }
        }
        return c;
    }
}
