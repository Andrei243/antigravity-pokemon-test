using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The floor of the temple on Mt. Coronet's summit (style guide, "Spear Pillar", "The floor"): one picture for the whole ruin,
/// painted by the map's own texels, so a chunk bakes its part of it alone. Worn slabs in courses, blue toward Dialga's side and
/// rose toward Palkia's; the great wheel under the altar with time in its west half and space in its east; the processional way;
/// snow in the lee of things; and no texel at all where the floor has broken away. And the light that lives in its carving
/// (<see cref="Glow"/>), which the renderer lays over it. GPU-free.
/// </summary>
internal static class SummitFloor
{
    private const int T = GroundBaker.ArtTile;
    private const float AxisX = Summit.AxisX * T, WheelY = Summit.WheelZ * T;

    /// <summary>The wheel's outermost ring, and the dark medallion's on the way to it, in texels; and the medallion's middle row.</summary>
    public const float WheelRadius = 190f, MedalRadius = 68f, MedalY = 44.5f * T;

    /// <summary>The ground the glow is painted for, in tiles: the plateau and its ledges.</summary>
    public const int GlowX = 22, GlowZ = 9, GlowWide = 19, GlowDeep = 45;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static Color Mix(Color a, Color b, float t) => PixelCanvas.Mix(a, b, Math.Clamp(t, 0f, 1f));
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static readonly Color[] Slabs = { Rgb(186, 185, 193), Rgb(175, 174, 187), Rgb(196, 194, 200), Rgb(165, 165, 180) };
    private static readonly Color Joint = Rgb(96, 98, 126), Edge = Rgb(204, 206, 216), Crack = Rgb(78, 80, 112);
    private static readonly Color Gold = Rgb(214, 186, 118), GoldDark = Rgb(150, 122, 78), Night = Rgb(62, 70, 116), NightLight = Rgb(84, 94, 146), NightDeep = Rgb(46, 52, 92);
    private static readonly Color TimeBase = Rgb(104, 134, 186), TimeLight = Rgb(146, 178, 222), SpaceBase = Rgb(184, 128, 168), SpaceLight = Rgb(222, 172, 204);
    private static readonly Color Snow = Rgb(192, 205, 228), SnowShade = Rgb(172, 184, 211);

    /// <summary>The light in the carving: Dialga's side, Palkia's, and where the two meet.</summary>
    public static readonly Color TimeGlow = Rgb(92, 190, 255), SpaceGlow = Rgb(255, 120, 214), HeartGlow = Rgb(255, 236, 190), TornGlow = Rgb(196, 84, 255);

    // ------------------------------------------------------------------ noise

    private static float Noise(float x, float y, int salt)
    {
        int ix = (int)MathF.Floor(x), iy = (int)MathF.Floor(y);
        float fx = x - ix, fy = y - iy;
        fx = fx * fx * (3f - 2f * fx);
        fy = fy * fy * (3f - 2f * fy);
        float a = Rand(ix, iy, salt), b = Rand(ix + 1, iy, salt), c = Rand(ix, iy + 1, salt), d = Rand(ix + 1, iy + 1, salt);
        return a + (b - a) * fx + (c - a + (a - b - c + d) * fx) * fy;
    }

    // ------------------------------------------------------------------ the bake

    /// <summary>The ground of a stretch of a summit's map, as <see cref="PixelGround.Bake(Map, TileWindow, int, bool, out PixelCanvas?)"/> gives every other's.</summary>
    public static PixelCanvas Bake(Map map, Summit plan, TileWindow window, int pad)
    {
        int ox = (window.X - pad) * T, oy = (window.Y - pad) * T, w = (window.Width + pad * 2) * T, h = (window.Height + pad * 2) * T;
        var c = new PixelCanvas(w, h);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                if (plan.AtTexel(ox + x, oy + y) is var held and not 0) c.SetRaw(x, y, At(plan, ox + x, oy + y, held));
                else c.SetRaw(x, y, new Color(0, 0, 0, 0));
        return c;
    }

    private static Color At(Summit plan, int x, int y, int held)
    {
        switch (plan.Look)
        {
            case SummitLook.Roof: return PagodaArt.Floor(plan, x, y);
            case SummitLook.Pillar: return HighArt.PillarFloor(plan, x, y, held);
            case SummitLook.Silver: return HighArt.SilverFloor(plan, x, y);
            case SummitLook.Deep: return CavernArt.Floor(plan, x, y);
        }
        // (the Hall of Origin's floor is another one altogether, and where it is glass there is no texel of it: the renderer lays it)
        if (plan.Look == SummitLook.Origin) return OriginArt.Floor(plan, x, y, out var laidThere) ? laidThere : new Color(0, 0, 0, 0);
        float dx = x + 0.5f - AxisX, side = Math.Clamp(dx / 200f, -1f, 1f);
        if (Stair(x, y) is { } step) return step;
        var stone = Slab(x, y, held, out bool seam);
        // Time's side is a little bluer, space's a little rosier, more the further from the line where the two meet
        stone = Mix(stone, side < 0f ? TimeBase : SpaceBase, MathF.Abs(side) * 0.26f);
        bool laid = false;
        if (held == 2 && Inlay(x, y, out var inlay)) { stone = inlay; laid = true; }

        // Worn in broad patches, pitted here and there, and cracked where the mountain has moved
        float wear = Noise(x / 46f, y / 46f, 5201) * 0.65f + Noise(x / 15f, y / 15f, 5203) * 0.35f;
        if (wear < 0.34f) stone = Mix(stone, Joint, 0.13f);
        else if (wear > 0.68f) stone = Mix(stone, Edge, 0.16f);
        if (!seam && Rand(x / 2, y / 2, 5205) < 0.012f) stone = Mix(stone, Joint, 0.3f);
        if (Cracked(plan, x, y)) stone = plan.Look == SummitLook.Torn ? Rgb(70, 40, 104) : Mix(stone, Crack, laid ? 0.7f : 0.9f);
        else if (Cracked(plan, x - 1, y - 1)) stone = Mix(stone, Edge, 0.35f);

        // Snow blown into the lee: against the broken edges, and in drifts where the wind drops it
        int rim = Rim(plan, x, y);
        float drift = Noise(x / 38f + 9f, y / 30f, 5207) * 0.7f + Noise(x / 11f, y / 9f, 5209) * 0.3f;
        float lie = drift + (rim < 9 ? 0.15f - rim * 0.012f : 0f) - Swept(x, y) + (Rand(x, y, 5208) - 0.5f) * 0.03f;
        if (plan.Look != SummitLook.Torn && lie > 0.72f) stone = lie > 0.76f ? Snow : SnowShade;

        // The broken edge: lit where it faces the light, in its own shade where it turns from it
        if (plan.AtTexel(x, y + 1) == 0 || plan.AtTexel(x, y + 2) == 0) return Mix(stone, Edge, 0.75f);
        if (plan.AtTexel(x - 1, y) == 0 || plan.AtTexel(x, y - 1) == 0) return Mix(stone, Edge, 0.5f);
        if (plan.AtTexel(x + 1, y) == 0 || plan.AtTexel(x + 2, y) == 0) return Mix(stone, Joint, 0.55f);
        return stone;
    }

    // How far off the floor's edge a texel lies, looked for a cell at a time out to eleven texels
    private static int Rim(Summit plan, int x, int y)
    {
        for (int d = 3; d <= 11; d += 4)
            if (plan.AtTexel(x - d, y) == 0 || plan.AtTexel(x + d, y) == 0 || plan.AtTexel(x, y - d) == 0 || plan.AtTexel(x, y + d) == 0) return d;
        return 99;
    }

    // How far a texel is kept clear of snow, as if it were still swept: the wheel, the medallion and the way, and less and less past them
    private static float Swept(int x, int y)
    {
        float dx = x + 0.5f - AxisX, dy = y + 0.5f - WheelY, my = y + 0.5f - MedalY;
        float off = MathF.Min(MathF.Abs(dx) - 50f, MathF.Min(MathF.Sqrt(dx * dx + dy * dy) - WheelRadius, MathF.Sqrt(dx * dx + my * my) - MedalRadius));
        return 0.3f * Math.Clamp(1f - off / 26f, 0f, 1f);
    }

    private static bool Cracked(Summit plan, int x, int y)
    {
        // (a crack runs where two slow noises cross a middle line, and only in the parts that have moved)
        float line = MathF.Abs(Noise(x / 58f, y / 58f, 5211) + 0.22f * (Noise(x / 13f, y / 13f, 5213) - 0.5f) - 0.5f);
        bool torn = plan.Look == SummitLook.Torn;
        float moved = Noise(x / 120f + 3f, y / 120f, 5215) + (torn ? Near(x, y) * 0.5f : 0f);
        return line < (torn ? 0.013f : 0.0075f) && moved > (torn ? 0.42f : 0.57f);
    }

    // How near the tear a texel is: 1 in its middle, 0 eight tiles off
    private static float Near(int x, int y)
    {
        float dx = x - AxisX, dy = y - 25.4f * T;
        return MathF.Max(0f, 1f - MathF.Sqrt(dx * dx + dy * dy) / (8f * T));
    }

    // ------------------------------------------------------------------ slabs

    // A slab's stone with its bevel: laid in squares two tiles across, each cut one of five ways
    private static Color Slab(int x, int y, int held, out bool seam)
    {
        const int big = T * 2;
        int px = x + 16, bx = px / big, by = y / big, lx = px % big, ly = y % big;
        int cut = (int)(Rand(bx, by, 5221) * 6f), w = big, h = big, sx = 0, sy = 0;
        switch (cut)
        {
            case 0: break;
            case 1: h = T; sy = ly / T; break;
            case 2: w = T; sx = lx / T; break;
            case 3: if (lx < T) { w = T; } else { w = h = T; sx = 1; sy = ly / T; } break;
            case 4: if (ly < T) { h = T; } else { w = h = T; sy = 1; sx = lx / T; } break;
            default: w = h = T; sx = lx / T; sy = ly / T; break;
        }
        int ix = lx - sx * T, iy = ly - sy * T;
        var tone = Slabs[(int)(Rand(bx * 4 + sx, by * 4 + sy, 5223) * Slabs.Length)];
        if (held == 1) tone = Mix(tone, Joint, 0.12f);
        seam = ix >= w - 1 || iy >= h - 1;
        if (seam) return Joint;
        if (iy == 0 || ix == 0) return Mix(tone, Edge, 0.7f);
        if (ix == w - 2 || iy == h - 2) return Mix(tone, Joint, 0.28f);
        return tone;
    }

    // ------------------------------------------------------------------ steps

    // The two flights, whose treads run across the way, and the stair down into the mountain before the south ledge
    private static Color? Stair(int x, int y)
    {
        float dx = x + 0.5f - AxisX;
        int z = y / T;
        if (z is 12 or 13 or 49 or 50 && MathF.Abs(dx) < T * 1.5f)
        {
            // (each flight climbs toward the plateau, its noses lit)
            int n = y % 8;
            bool up = z < 20;
            int from = up ? 7 - n : n;
            var tread = MathF.Abs(dx) > T * 1.5f - 6f ? Rgb(134, 141, 168) : MathF.Abs(dx) < 12f ? Mix(Gold, Slabs[1], 0.45f) : Slabs[(y / 8) % 2 == 0 ? 0 : 2];
            return from switch { 0 => Mix(tread, Edge, 0.9f), 1 => Mix(tread, Edge, 0.5f), 6 => Mix(tread, Joint, 0.55f), 7 => Joint, _ => tread };
        }
        if (z < 54 || z > 56) return null;
        float half = MathF.Abs(dx);
        int down = y - 54 * T;
        if (half > T * 1.5f || down >= 2 * T + 8)
        {
            // The coping round it
            bool inner = half < T * 1.5f + 2f || down == 2 * T + 8;
            return inner ? Edge : half < T * 1.5f + 12f || down < 2 * T + 20 ? (((half < T * 1.5f + 12f ? y : x) / 20) % 2 == 0 ? Slabs[2] : Slabs[0]) : null;
        }
        float dark = down / (2f * T);
        int step = down % 9;
        var stone = Mix(Slabs[1], Rgb(20, 22, 44), 0.25f + dark * 0.95f);
        if (half > T * 1.5f - 5f) return Mix(stone, Rgb(20, 22, 44), 0.5f);
        return step switch { 0 => Mix(stone, Edge, 0.45f * (1f - dark)), 8 or 7 => Mix(stone, Rgb(12, 12, 30), 0.6f), _ => stone };
    }

    // ------------------------------------------------------------------ inlays

    private static bool Inlay(int x, int y, out Color c)
    {
        float dx = x + 0.5f - AxisX, dy = y + 0.5f - WheelY, r = MathF.Sqrt(dx * dx + dy * dy);
        if (r < WheelRadius) { c = Wheel(dx, dy, r); return true; }
        float my = y + 0.5f - MedalY, m = MathF.Sqrt(dx * dx + my * my);
        if (m < MedalRadius) { c = Medal(dx, my, m); return true; }
        return Way(x, y, dx, out c) || Frieze(x, y, out c);
    }

    /// <summary>The great wheel by itself, as wide as asked for, its edges smoothed: what a battle's platforms are laid with.</summary>
    public static PixelCanvas WheelPicture(int wide)
    {
        var c = new PixelCanvas(wide, wide);
        System.Threading.Tasks.Parallel.For(0, wide, y =>
        {
            for (int x = 0; x < wide; x++)
            {
                float r0 = 0f, g0 = 0f, b0 = 0f;
                for (int k = 0; k < 9; k++)
                {
                    float dx = (x + (k % 3 + 0.5f) / 3f - wide / 2f) * 2f * WheelRadius / wide, dy = (y + (k / 3 + 0.5f) / 3f - wide / 2f) * 2f * WheelRadius / wide;
                    var p = Wheel(dx, dy, MathF.Min(189.9f, MathF.Sqrt(dx * dx + dy * dy)));
                    (r0, g0, b0) = (r0 + p.R, g0 + p.G, b0 + p.B);
                }
                c.SetRaw(x, y, new Color((byte)(r0 / 9f), (byte)(g0 / 9f), (byte)(b0 / 9f), (byte)255));
            }
        });
        return c;
    }

    private static Color Ring(float r, float from, float to) => r - from < 1f ? GoldDark : to - r < 1f ? Mix(Gold, Edge, 0.5f) : Gold;

    private static Color Wheel(float dx, float dy, float r)
    {
        float turn = MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f;
        if (r >= 186f) return Ring(r, 186f, 190f);
        if (r >= 183f) return NightDeep;
        if (r >= 160f)
        {
            // The band of glyphs, between two fine lines
            if (r is >= 180.5f or < 162.5f) return NightLight;
            return GlyphAt(dx, dy, r, out _) ? Mix(NightLight, Edge, 0.5f) : Mix(Night, NightDeep, r is > 178f or < 165f ? 0.5f : 0f);
        }
        if (r >= 157f) return NightDeep;
        if (r >= 153f) return Ring(r, 153f, 157f);
        if (r >= 118f)
        {
            // Twenty-four spearheads standing out all round, each lit on one face and dark on the other
            float f = turn * 24f % 1f, in1 = (r - 118f) / 35f, half = MathF.Abs(f - 0.5f) * 2f;
            bool west = dx < 0f;
            if (half < (1f - in1) * 0.94f) return f < 0.5f ? Mix(Slabs[2], Edge, 0.6f) : Mix(Slabs[3], west ? TimeBase : SpaceBase, 0.35f);
            return half < (1f - in1) * 0.94f + 0.12f ? NightDeep : west ? Mix(TimeBase, Night, 0.55f) : Mix(SpaceBase, Night, 0.55f);
        }
        if (r >= 114f) return Ring(r, 114f, 118f);
        if (r < 36f) return Heart(dx, dy, r);
        // Time and space wound about one another: the line between them goes round two lesser circles
        float up = MathF.Sqrt(dx * dx + (dy + 57f) * (dy + 57f)), low = MathF.Sqrt(dx * dx + (dy - 57f) * (dy - 57f));
        bool time = up < 57f || low >= 57f && dx < 0f;
        float line = MathF.Min(dy < 0f ? MathF.Abs(up - 57f) : 99f, dy >= 0f ? MathF.Abs(low - 57f) : 99f);
        if (up < 19f || low < 19f)
        {
            // Each keeps an eye of the other
            float e = MathF.Min(up, low);
            bool blue = low < up;
            return e > 16f ? Ring(e, 16f, 19f) : e > 13f ? NightDeep : Mix(blue ? TimeLight : SpaceLight, Color.White, e < 5f ? 0.55f : 0.1f);
        }
        if (line < 2.2f) return line < 1f ? Mix(Gold, Edge, 0.4f) : GoldDark;
        if (time)
        {
            // Time: the face of a clock, its hours and its minutes
            float ticks = turn * 60f % 1f, hours = turn * 12f % 1f;
            if (r > 102f) return ticks < 0.22f ? TimeLight : Mix(TimeBase, Night, 0.25f);
            if (r > 99.5f) return TimeLight;
            if (MathF.Abs(hours - 0.5f) < 1.2f / (r * MathF.Tau / 12f)) return Mix(TimeBase, TimeLight, 0.7f);
            return (int)(r / 13f) % 2 == 0 ? TimeBase : Mix(TimeBase, Night, 0.18f);
        }
        // Space: pearls laid over one another like scales
        {
            const float size = 22f;
            int row = (int)MathF.Floor((dy + 400f) / (size * 0.5f));
            float best = 99f;
            for (int k = 0; k <= 1; k++)
            {
                int q = row + k;
                float cy = (q + 1) * size * 0.5f - 400f, shift = q % 2 * size * 0.5f, cx = MathF.Round((dx - shift) / size) * size + shift;
                float d = MathF.Sqrt((dx - cx) * (dx - cx) + (dy - cy) * (dy - cy));
                if (d < size * 0.52f) { best = d; if (k == 1) break; }
            }
            return best > 90f ? SpaceBase : best > size * 0.44f ? SpaceLight : best is > 4f and < 5.4f ? Mix(SpaceBase, SpaceLight, 0.6f) : Mix(SpaceBase, Night, 0.1f + best / size * 0.2f);
        }
    }

    // The wheel's heart: a star of eight spearheads round a jewel
    private static Color Heart(float dx, float dy, float r)
    {
        if (r >= 32.5f) return Ring(r, 32.5f, 36f);
        if (r >= 30.5f) return NightDeep;
        if (r < 8f) return r > 6.2f ? GoldDark : Mix(Rgb(236, 244, 255), HeartGlow, (dx + dy) > 1f ? 0.5f : 0f);
        float turn = MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f, f = turn * 8f % 1f, half = MathF.Abs(f - 0.5f) * 2f;
        bool great = (int)(turn * 8f) % 2 == 0;
        float tip = great ? 30f : 22f, in1 = (r - 8f) / (tip - 8f);
        if (in1 < 1f && half < (1f - in1) * 0.9f) return f < 0.5f ? Mix(Gold, Edge, 0.7f) : Gold;
        return Mix(Night, NightDeep, half * 0.6f);
    }

    // The medallion on the way: a dark stone with six claws closing on it, and nobody has written whose it is
    private static Color Medal(float dx, float dy, float r)
    {
        if (r >= 64f) return Ring(r, 64f, 68f);
        if (r >= 61f) return NightDeep;
        float turn = MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f, f = turn * 6f % 1f, half = MathF.Abs(f - 0.5f) * 2f;
        var ground = Rgb(70, 64, 92);
        if (r > 22f)
        {
            float in1 = (61f - r) / 39f, lean = f - 0.5f + 0.1f * MathF.Sin(in1 * 3f);
            if (MathF.Abs(lean) * 2f < (1f - in1) * 0.5f) return lean < 0f ? Rgb(150, 132, 120) : Rgb(112, 92, 92);
            return half > 0.95f ? Rgb(52, 46, 74) : ((int)(r / 9f) % 2 == 0 ? ground : Mix(ground, NightDeep, 0.2f));
        }
        return r > 19f ? GoldDark : r > 9f ? Rgb(44, 38, 64) : r > 7f ? GoldDark : Rgb(150, 44, 66);
    }

    // The processional way, from the head of the south steps to the wheel and from the wheel to the gate
    private static bool Way(int x, int y, float dx, out Color c)
    {
        c = default;
        float half = MathF.Abs(dx);
        int z = y / T;
        if (half > 48f || z is < 10 or > 53) return false;
        if (half >= 44f) { c = half >= 47f ? GoldDark : Gold; return true; }
        if (half >= 41f) { c = NightDeep; return true; }
        if (half >= 33f)
        {
            // A ribbon of small lozenges down each side
            int n = y % 16 - 8;
            float a = half - 37f;
            c = MathF.Abs(a) + MathF.Abs(n + 0.5f) * 0.8f < 4.2f ? dx < 0f ? TimeLight : SpaceLight : Night;
            return true;
        }
        if (half >= 31.5f) { c = NightDeep; return true; }
        if (Chevron(y, dx, out float deep)) { c = deep < 1.6f ? GoldDark : dx < 0f ? Mix(Gold, Edge, 0.5f) : Gold; return true; }
        return false;
    }

    // A spearhead on the way, pointing to the gate: how deep within it a texel lies
    private static bool Chevron(int y, float dx, out float deep)
    {
        int n = y % 64;
        float half = MathF.Abs(dx);
        // (its point at row 14, its barbs at row 44, the notch between them at row 34)
        float wide = (n - 14) * 0.62f;
        deep = MathF.Min(wide - half, n > 34 ? half - (n - 34) * 1.55f : 99f);
        return n is >= 14 and <= 45 && half <= wide && half < 18.6f && (n <= 34 || half >= (n - 34) * 1.55f);
    }

    // A band of keys that once ran round the whole plateau, and now only where its edge still stands
    private static bool Frieze(int x, int y, out Color c)
    {
        c = default;
        int west = x - (23 * T + 3), east = 40 * T - 4 - x, across = Math.Min(west < 0 ? 99 : west, east < 0 ? 99 : east);
        if (y < Summit.North * T || y >= (Summit.South + 1) * T || across > 23) return false;
        if (across is 0 or 1 or 22 or 23) { c = across is 0 or 23 ? GoldDark : Gold; return true; }
        int u = (across - 2) / 4, v = y / 4 % 7;
        // A key: a spiral of squares five by seven
        bool on = v == 6 || u == 0 && v < 6 || v == 0 || u == 4 && v is 0 or 1 or 2 or 3 or 4 || v == 4 && u >= 2 || u == 2 && v is 2 or 3 or 4;
        c = on ? west >= 0 && west <= 23 ? TimeLight : SpaceLight : Night;
        return true;
    }

    // ------------------------------------------------------------------ glyphs

    private const int GlyphsRound = 24;

    private static bool GlyphAt(float dx, float dy, float r, out int kind)
    {
        float turn = MathF.Atan2(dx, -dy) / MathF.Tau + 0.5f, f = turn * GlyphsRound;
        kind = (int)f;
        float u = (f - kind - 0.5f) * (MathF.Tau * 171.5f / GlyphsRound), v = 171.5f - r;
        return Glyph(kind * 5 % 11, u, v, 7f);
    }

    /// <summary>
    /// A sign of the temple's writing, our own: whether a point lies on its stroke, from its middle, <paramref name="size"/> the half
    /// of its height. Eleven signs; they say nothing.
    /// </summary>
    public static bool Glyph(int kind, float u, float v, float size)
    {
        float a = MathF.Abs(u), b = MathF.Abs(v), r = MathF.Sqrt(u * u + v * v), s = size, pen = MathF.Max(0.9f, size * 0.15f);
        bool Line(float d) => MathF.Abs(d) < pen;
        return kind switch
        {
            0 => Line((a + b - s) * 0.7f) || a + b < s * 0.35f,
            1 => b < s && (a < pen || v < -s * 0.1f && Line((a - (v + s) * 0.75f) * 0.8f)),
            2 => Line(r - s * 0.85f) || r < s * 0.3f,
            3 => b < s && Line((a - b) * 0.7f) && a < s || Line(b - s * 0.9f) && a < s * 0.9f,
            4 => a < s && Line(v - s * 0.55f * MathF.Sin(u / s * 4.4f)) || Line(r - s * 1.1f) && v < -s * 0.4f,
            5 => b < s && (Line(a - s * 0.7f) || a < pen && b < s * 0.55f),
            6 => r < s && (a < pen || Line(a * 0.5f - b * 0.87f) || Line(a * 0.5f + b * 0.87f)),
            7 => Line(MathF.Sqrt((a - s * 0.55f) * (a - s * 0.55f) + v * v) - s * 0.5f) || a < pen && v > s * 0.3f && v < s,
            8 => b < s && a < s * 0.9f && (Line(v + s * 0.85f) || a < pen || Line(v - s * 0.2f) && a < s * 0.55f),
            9 => Line(r - s * 0.9f) && v < s * 0.25f || a < pen && v > -s * 0.5f && v < s,
            _ => a < s && b < s && (Line(a + v - s * 0.2f) && v < s * 0.2f || Line(a - v - s * 0.45f) && v > -s * 0.45f || r < s * 0.2f)
        };
    }

    // ------------------------------------------------------------------ light

    /// <summary>
    /// The light in the carving, for the ground from <see cref="GlowX"/>, <see cref="GlowZ"/>: the glyphs, the eyes and the heart of
    /// the wheel, the spearheads of the way; on the torn summit, the cracks.
    /// </summary>
    public static PixelCanvas Glow(Summit plan)
    {
        var c = new PixelCanvas(GlowWide * T, GlowDeep * T);
        bool torn = plan.Look == SummitLook.Torn;
        for (int py = 0; py < c.Height; py++)
            for (int px = 0; px < c.Width; px++)
            {
                int x = px + GlowX * T, y = py + GlowZ * T;
                c.SetRaw(px, py, new Color(0, 0, 0, 0));
                if (plan.AtTexel(x, y) != 2) continue;
                float dx = x + 0.5f - AxisX, dy = y + 0.5f - WheelY, r = MathF.Sqrt(dx * dx + dy * dy), share = 0f;
                float mid = Math.Clamp(MathF.Abs(dx) / 40f, 0f, 1f);
                var hue = Mix(HeartGlow, dx < 0f ? TimeGlow : SpaceGlow, mid);
                if (plan.Look == SummitLook.Time) hue = Mix(hue, TimeGlow, 0.75f);
                if (plan.Look == SummitLook.Space) hue = Mix(hue, SpaceGlow, 0.75f);
                if (r is >= 162.5f and < 180.5f && GlyphAt(dx, dy, r, out _)) share = 1f;
                else if (r < 190f)
                {
                    float up = MathF.Sqrt(dx * dx + (dy + 57f) * (dy + 57f)), low = MathF.Sqrt(dx * dx + (dy - 57f) * (dy - 57f));
                    if (r < 6.2f) share = 1f;
                    else if (r < 30f && Heart(dx, dy, r) is var h && (h.R > 200)) share = 0.55f;
                    else if (up < 13f) (share, hue) = (up < 5f ? 1f : 0.6f, SpaceGlow);
                    else if (low < 13f) (share, hue) = (low < 5f ? 1f : 0.6f, TimeGlow);
                }
                else if (MathF.Abs(dx) < 19f && y / T is >= 10 and <= 53 && Stair(x, y) == null && !Inside(x, y) && Chevron(y, dx, out float deep)) share = deep < 1.6f ? 0.3f : 0.8f;
                if (torn)
                {
                    hue = TornGlow;
                    share *= 0.5f;
                    if (Cracked(plan, x, y)) share = 1f;
                    else if (Cracked(plan, x - 1, y) || Cracked(plan, x + 1, y) || Cracked(plan, x, y - 1) || Cracked(plan, x, y + 1)) share = MathF.Max(share, 0.45f);
                }
                if (share > 0f) c.SetRaw(px, py, hue with { A = (byte)(share * 255f) });
            }
        return c;

        static bool Inside(int x, int y)
        {
            float dx = x + 0.5f - AxisX, my = y + 0.5f - MedalY;
            return dx * dx + my * my < MedalRadius * MedalRadius;
        }
    }
}
