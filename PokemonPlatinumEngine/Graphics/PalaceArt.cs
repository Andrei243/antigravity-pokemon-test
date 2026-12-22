using System;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The rooms of Carpathia's League in Voioasa's palace (plan 46 · CP26; style guide, "The League's rooms", "The
/// palace's rooms"): the floor, the walls and the door of each of the seven (<see cref="HallStyle.PalaceHall"/> to
/// <see cref="HallStyle.PalaceFame"/>), and here in one file the surfaces; the furniture and what hangs on the walls are
/// <c>PalaceArt.Pieces.cs</c>'s and <c>PalaceArt.Walls.cs</c>'s. Our own drawing, after the carved stone, the weaving and
/// the painted churches of the country the region is drawn from. Placed shapes in flat shades; no GPU calls.
/// </summary>
internal static partial class PalaceArt
{
    private const int T = GroundBaker.ArtTile;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    internal static readonly Tone Gold = Tone.Of(214, 170, 82, 244, 214, 136, 160, 116, 54);
    internal static readonly Tone Walnut = Tone.Of(112, 72, 48, 146, 98, 66, 78, 48, 36);
    internal static readonly Tone Stone = Tone.Of(206, 192, 164, 226, 214, 188, 160, 144, 120);
    internal static readonly Tone Iron = Tone.Of(66, 66, 80, 102, 104, 120, 42, 42, 54);
    internal static readonly Tone Crimson = Tone.Of(160, 40, 46, 196, 66, 62, 112, 26, 38);
    internal static readonly Color Linen = Rgb(226, 216, 192), LinenShade = Rgb(190, 178, 156), Thread = Rgb(172, 40, 44), Ink = Rgb(40, 32, 44);
    internal static readonly Color Bedstraw = Rgb(238, 200, 62), BedstrawShade = Rgb(196, 150, 44);

    /// <summary>The key of the doors in a palace room's back wall, one to a way on: shut until its master is beaten (<see cref="MapScene.Hold"/>).</summary>
    public const string DoorPrefix = "palace.door.";

    public const int DoorWidth = 44, DoorHeight = 68;

    /// <summary>Whether a hall is one of the palace's rooms.</summary>
    public static bool IsPalace(HallStyle? hall) => hall is >= HallStyle.PalaceHall and <= HallStyle.PalaceFame;

    private static uint Hash(int x, int y, int salt)
    {
        unchecked
        {
            uint h = (uint)(x * 73856093) ^ (uint)(y * 19349663) ^ (uint)(salt * 83492791);
            h ^= h >> 13;
            h *= 0x5bd1e995;
            h ^= h >> 15;
            return h;
        }
    }

    // ------------------------------------------------------------------ the floors

    /// <summary>A room's plain floor, before anything is laid into it (style guide's table).</summary>
    public static Color FloorTexel(HallStyle hall, int x, int y)
    {
        switch (hall)
        {
            case HallStyle.PalaceNight:
            {
                // Dark oak in a herringbone: blocks of 8 by 24 laid by turns, a seam between
                int lane = x / 16, up = lane % 2 == 0 ? x % 16 : 15 - x % 16, along = y + up;
                int plank = (int)MathF.Floor(along / 8f);
                if (along % 8 == 7 || x % 16 == 0) return Rgb(44, 38, 54);
                return (Hash(lane, plank, 811) % 3) switch { 0 => Rgb(84, 68, 76), 1 => Rgb(74, 60, 72), _ => Rgb(94, 76, 80) };
            }
            case HallStyle.PalaceDance:
            {
                // A dance floor's scrubbed boards, eight texels wide, their ends every 48 to 96 texels
                int row = y / 8, at = (x + (int)(Hash(row, 0, 821) % 64)) % 80;
                if (y % 8 == 7 || at == 0) return Rgb(140, 100, 66);
                var tone = (Hash(row, (x + (int)(Hash(row, 0, 821) % 64)) / 80, 822) % 3) switch { 0 => Rgb(200, 156, 106), 1 => Rgb(188, 144, 96), _ => Rgb(208, 166, 116) };
                return y % 8 == 0 ? PixelCanvas.Light1(tone, 0.18f) : tone;
            }
            case HallStyle.PalaceMud:
            {
                // Dried mud: plates parted by cracks, the nearest of one seed to every 22 texels
                float first = 1e9f, second = 1e9f;
                int plate = 0;
                int cx = (int)MathF.Floor(x / 22f), cy = (int)MathF.Floor(y / 22f);
                for (int j = cy - 1; j <= cy + 1; j++)
                    for (int i = cx - 1; i <= cx + 1; i++)
                    {
                        float sx = i * 22 + 2 + Hash(i, j, 831) % 18, sy = j * 22 + 2 + Hash(i, j, 832) % 18;
                        float d = MathF.Sqrt((x - sx) * (x - sx) + (y - sy) * (y - sy));
                        if (d < first) { second = first; first = d; plate = (int)(Hash(i, j, 833) % 3); }
                        else if (d < second) second = d;
                    }
                if (second - first < 1.5f) return Rgb(92, 84, 82);
                var tone = plate switch { 0 => Rgb(152, 144, 134), 1 => Rgb(146, 138, 130), _ => Rgb(158, 150, 139) };
                return second - first < 3f ? PixelCanvas.Light1(tone, 0.12f) : tone;
            }
            case HallStyle.PalaceMeadow:
            {
                // Flags of river stone let into the grass
                int row = y / 16, along = x + row % 2 * 16;
                if (along % 32 == 31 || y % 16 == 15) return Rgb(116, 132, 92);
                return (Hash(along / 32, row, 841) % 2) == 0 ? Rgb(188, 182, 158) : Rgb(176, 170, 148);
            }
            case HallStyle.PalaceThrone:
                return Octagons(x, y, Rgb(212, 198, 172), Rgb(200, 184, 158), Rgb(150, 60, 58), Rgb(160, 138, 108));
            case HallStyle.PalaceFame:
                return Octagons(x, y, Rgb(52, 78, 72), Rgb(46, 70, 66), Rgb(190, 148, 74), Rgb(30, 46, 46));
            default:
                return Octagons(x, y, Rgb(204, 190, 166), Rgb(190, 176, 152), Rgb(104, 92, 98), Rgb(150, 134, 114));
        }
    }

    /// <summary>Octagons of two close tones 32 across with a small square of another stone where four of them meet.</summary>
    private static Color Octagons(int x, int y, Color a, Color b, Color key, Color grout)
    {
        int lx = x % 32, ly = y % 32;
        int dx = Math.Min(lx, 31 - lx), dy = Math.Min(ly, 31 - ly);
        if (dx + dy < 8) return dx + dy == 7 ? grout : key;
        if (lx == 31 || ly == 31) return grout;
        var tone = (x / 32 + y / 32) % 2 == 0 ? a : b;
        return lx == 0 || ly == 0 ? PixelCanvas.Light1(tone, 0.2f) : tone;
    }

    /// <summary>What is laid into a room's floor or over it: a runner, a roundel, a giant's footprint (style guide).</summary>
    public static void PaintInlays(PixelCanvas c, Map map)
    {
        var (left, back) = map.RoomCorner();
        int mid = (left + map.Width - 1) * T / 2, top = back * T, foot = (map.Height - 1) * T;
        switch (map.Hall)
        {
            case HallStyle.PalaceHall:
                Runner(c, mid - 46, top, 92, foot - top, Crimson, Rgb(44, 52, 92));
                break;
            case HallStyle.PalaceNight:
                MoonRoundel(c, mid, top + 146, 72);
                break;
            case HallStyle.PalaceDance:
                DanceRoundel(c, mid, top + 148, 84);
                break;
            case HallStyle.PalaceMeadow:
                FlowerRing(c, mid, top + 148, 82);
                break;
            case HallStyle.PalaceMud:
                Footprint(c, mid, top + 150);
                break;
            case HallStyle.PalaceThrone:
                Sunburst(c, mid, top + 176, 116);
                Runner(c, mid - 46, top, 92, foot - top, Crimson, Rgb(206, 158, 74));
                break;
            case HallStyle.PalaceFame:
                Sunburst(c, mid, top + 150, 92);
                Runner(c, mid - 38, top + 64, 76, foot - top - 64, Tone.Of(126, 34, 48), Rgb(206, 158, 74));
                break;
        }
    }

    /// <summary>
    /// A woven runner of the country's own kind: a dark border with a zigzag, and down the field a row of stepped
    /// lozenges, each in two colours by turns with a cross at its heart.
    /// </summary>
    private static void Runner(PixelCanvas c, int x0, int y0, int w, int h, Tone field, Color second)
    {
        var cream = Rgb(230, 208, 160);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int edge = Math.Min(x, w - 1 - x);
                Color col;
                if (edge < 2) col = field.Deep;
                else if (edge < 10)
                {
                    // The zigzag, a step of two texels
                    int wave = y / 2 % 8;
                    wave = wave < 4 ? wave : 7 - wave;
                    col = (edge - 2) / 2 == wave ? cream : second;
                }
                else if (edge < 12) col = field.Deep;
                else
                {
                    // Stepped lozenges 32 high in the field
                    int cy = y % 40 - 20, cx = x - w / 2, k = y / 40;
                    int away = Math.Abs(cx / 2 * 2) + Math.Abs(cy / 2 * 2);
                    int reach = 18;
                    if (away <= 4) col = cream;
                    else if (away <= 8) col = k % 2 == 0 ? second : field.Dark;
                    else if (away <= reach - 4) col = k % 2 == 0 ? field.Light : second;
                    else if (away <= reach) col = cream;
                    // Small hooks between them at the sides
                    else if (edge is >= 14 and < 20 && Math.Abs(Math.Abs(cy) - 20) < 5 && (edge < 16 || Math.Abs(Math.Abs(cy) - 20) < 2)) col = second;
                    else col = field.Base;
                }
                c.SetRaw(x0 + x, y0 + y, col);
            }
        // A fringe across the near end
        for (int x = 0; x < w; x += 4) c.Rect(x0 + x, y0 + h - 4, 2, 4, cream);
    }

    private static void Ring(PixelCanvas c, int cx, int cy, float outer, float inner, Color col)
    {
        for (int y = (int)(cy - outer) - 1; y <= cy + outer + 1; y++)
            for (int x = (int)(cx - outer) - 1; x <= cx + outer + 1; x++)
            {
                float d = MathF.Sqrt((x + 0.5f - cx) * (x + 0.5f - cx) + (y + 0.5f - cy) * (y + 0.5f - cy));
                if (d <= outer && d > inner) c.SetRaw(x, y, col);
            }
    }

    private static void Disc(PixelCanvas c, float cx, float cy, float r, Color col) => Ring(c, (int)cx, (int)cy, r, -1f, col);

    /// <summary>A moon at a point of its month, 0 new to 1 new again: lit from the right as it waxes.</summary>
    private static void Moon(PixelCanvas c, int cx, int cy, float r, float phase, Color lit, Color dark)
    {
        float edge = MathF.Cos(phase * MathF.Tau);
        for (int y = (int)(cy - r) - 1; y <= cy + r + 1; y++)
            for (int x = (int)(cx - r) - 1; x <= cx + r + 1; x++)
            {
                float u = (x + 0.5f - cx) / r, v = (y + 0.5f - cy) / r;
                if (u * u + v * v > 1f) continue;
                float limb = MathF.Sqrt(1f - v * v) * edge;
                bool on = phase < 0.5f ? u > limb : u < -limb;
                c.SetRaw(x, y, on ? lit : dark);
            }
    }

    /// <summary>A star of four points, five texels or nine across.</summary>
    private static void Star(PixelCanvas c, int x, int y, int reach, Color col)
    {
        for (int i = -reach; i <= reach; i++)
        {
            int thick = reach - Math.Abs(i) > reach / 2 ? 1 : 0;
            c.Rect(x + i, y - thick, 1, 1 + 2 * thick, col);
            c.Rect(x - thick, y + i, 1 + 2 * thick, 1, col);
        }
    }

    /// <summary>The night watchman's roundel: a month of moons round a crescent, silver and gold in midnight blue.</summary>
    private static void MoonRoundel(PixelCanvas c, int cx, int cy, int r)
    {
        var night = Rgb(30, 36, 72);
        Disc(c, cx, cy, r, Gold.Dark);
        Disc(c, cx, cy, r - 2, Rgb(22, 26, 54));
        Ring(c, cx, cy, r - 20, r - 22, Gold.Base);
        Disc(c, cx, cy, r - 22, night);
        for (int i = 0; i < 12; i++)
        {
            float a = -MathF.PI / 2 + i * MathF.Tau / 12;
            int x = cx + (int)MathF.Round(MathF.Cos(a) * (r - 11)), y = cy + (int)MathF.Round(MathF.Sin(a) * (r - 11));
            Moon(c, x, y, 6.5f, i / 12f, Rgb(214, 214, 226), Rgb(48, 54, 96));
        }
        // The great crescent, and a wolf's bite out of it
        Moon(c, cx, cy, 34, 0.18f, Rgb(226, 206, 146), night);
        Ring(c, cx, cy, 36, 35, Gold.Dark);
        foreach (var (sx, sy, n) in new[] { (-14, -14, 4), (-22, 8, 3), (-4, 16, 3), (-6, -2, 2) }) Star(c, cx + sx, cy + sy, n, Rgb(206, 208, 228));
    }

    /// <summary>The căluș ring: where the dancers go round, a band of red stitching, and at its middle an eight-pointed star.</summary>
    private static void DanceRoundel(PixelCanvas c, int cx, int cy, int r)
    {
        var red = Rgb(166, 46, 42);
        var deep = Rgb(112, 34, 38);
        for (int y = cy - r; y <= cy + r; y++)
            for (int x = cx - r; x <= cx + r; x++)
            {
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy, d = MathF.Sqrt(dx * dx + dy * dy);
                if (d > r) continue;
                float turn = (MathF.Atan2(dy, dx) / MathF.Tau + 1f) % 1f;
                if (d > r - 2 || (d <= r - 20 && d > r - 22)) c.SetRaw(x, y, deep);
                else if (d > r - 20)
                {
                    // Teeth of red and linen meeting along the band's middle
                    float k = turn * 36 % 1f, tooth = MathF.Abs(k - 0.5f) * 2f, up = (r - 2 - d) / 18f;
                    c.SetRaw(x, y, MathF.Abs(up - 0.5f) < 0.07f ? deep : (up < 0.5f ? up * 2f < tooth : (1f - up) * 2f < tooth) ? red : Rgb(222, 206, 172));
                }
                else if (d < 30)
                {
                    // The star: eight points, red and dark by halves
                    float k = turn * 8 % 1f, reach = 30f * (1f - 0.62f * (1f - MathF.Abs(k - 0.5f) * 2f));
                    if (d < 6) c.SetRaw(x, y, Rgb(222, 206, 172));
                    else if (d < reach) c.SetRaw(x, y, k < 0.5f ? red : deep);
                }
            }
        // The steps of the dance worn into the boards between: pairs of boot soles going round
        for (int i = 0; i < 10; i++)
        {
            float a = i * MathF.Tau / 10;
            float px = cx + MathF.Cos(a) * 46, py = cy + MathF.Sin(a) * 46;
            foreach (int side in new[] { -5, 5 })
            {
                float ax = px + MathF.Cos(a) * side, ay = py + MathF.Sin(a) * side;
                float fx = -MathF.Sin(a), fy = MathF.Cos(a);
                float step = side > 0 ? 3f : -3f;
                for (float k = -5; k <= 5; k += 0.5f)
                    for (float s = -1.6f; s <= 1.6f; s += 0.5f)
                        if (MathF.Abs(k + 1.5f) > 0.8f)
                            c.SetRaw((int)(ax + fx * (k + step) - fy * s), (int)(ay + fy * (k + step) + fx * s), Rgb(150, 108, 74));
            }
        }
    }

    /// <summary>The Sânziene's ring: a crown of yellow bedstraw lying in the grass, white daisies and leaves among it.</summary>
    private static void FlowerRing(PixelCanvas c, int cx, int cy, int r)
    {
        void Bloom(int x, int y, int kind)
        {
            if (kind < 6)
            {
                c.Rect(x - 1, y - 2, 3, 5, BedstrawShade);
                c.Rect(x - 2, y - 1, 5, 3, BedstrawShade);
                c.Rect(x - 1, y - 2, 3, 4, Bedstraw);
                c.Rect(x - 2, y - 1, 4, 2, Bedstraw);
                c.Rect(x - 1, y - 2, 2, 1, Rgb(248, 226, 120));
            }
            else if (kind < 8)
            {
                c.Rect(x - 1, y - 3, 3, 7, Rgb(232, 230, 216));
                c.Rect(x - 3, y - 1, 7, 3, Rgb(232, 230, 216));
                c.Rect(x - 1, y - 1, 3, 3, BedstrawShade);
            }
            else
            {
                c.Rect(x - 3, y, 6, 2, Rgb(64, 124, 64));
                c.Rect(x - 1, y - 2, 2, 5, Rgb(82, 146, 72));
            }
        }
        for (int i = 0; i < 230; i++)
        {
            float a = i * 2.399963f, off = ((Hash(i, 3, 851) % 100) / 100f - 0.5f) * 22f;
            Bloom(cx + (int)(MathF.Cos(a) * (r + off)), cy + (int)(MathF.Sin(a) * (r + off)), (int)(Hash(i, 5, 852) % 10));
        }
        // Loose heads blown across the middle
        for (int i = 0; i < 16; i++)
        {
            float a = i * 2.4f, d = 12 + Hash(i, 7, 853) % 44;
            Bloom(cx + (int)(MathF.Cos(a) * d), cy + (int)(MathF.Sin(a) * d), i % 5 == 0 ? 6 : 0);
        }
    }

    /// <summary>One footprint of a giant, pressed into the mud with its toes to the north: the Uriași walked here.</summary>
    private static void Footprint(PixelCanvas c, int cx, int cy)
    {
        var parts = new (float X, float Y, float Rx, float Ry)[]
        {
            (2, 56, 30, 30), (6, 22, 24, 34), (0, -22, 40, 32), (-26, -58, 14, 15), (-4, -68, 10, 11), (14, -66, 9, 10), (30, -58, 8, 9), (42, -46, 7, 8)
        };
        float Depth(float x, float y)
        {
            float best = -1f;
            foreach (var p in parts)
            {
                float u = (x - p.X) / p.Rx, v = (y - p.Y) / p.Ry;
                best = MathF.Max(best, 1f - MathF.Sqrt(u * u + v * v));
            }
            return best;
        }
        for (int y = -92; y <= 96; y++)
            for (int x = -54; x <= 60; x++)
            {
                float d = Depth(x, y);
                if (d <= -0.12f) continue;
                int px = cx + x, py = cy + y;
                var was = c.Get(px, py);
                // A rim of mud squeezed up round it, lit on the far side, and the print sunk in two steps
                if (d <= 0f) c.SetRaw(px, py, Depth(x, y + 3) > d ? Rgb(186, 177, 162) : Rgb(128, 118, 112));
                else if (d < 0.14f) c.SetRaw(px, py, Depth(x, y - 4) < d ? Rgb(88, 78, 78) : Rgb(134, 126, 118));
                else c.SetRaw(px, py, PixelCanvas.Mix(was, Rgb(92, 82, 80), 0.5f));
            }
        // Water stands in the heel
        for (int y = 44; y <= 72; y++)
            for (int x = -18; x <= 22; x++)
            {
                float u = (x - 2) / 20f, v = (y - 58) / 13f, k = u * u + v * v;
                if (k <= 1f) c.SetRaw(cx + x, cy + y, k > 0.8f ? Rgb(84, 92, 102) : y < 54 && x is > -8 and < 6 ? Rgb(168, 186, 194) : Rgb(112, 130, 142));
            }
    }

    /// <summary>The dawn in stone: sixteen rays of gold and rose about a ringed middle.</summary>
    private static void Sunburst(PixelCanvas c, int cx, int cy, int r)
    {
        for (int y = cy - r; y <= cy + r; y++)
            for (int x = cx - r; x <= cx + r; x++)
            {
                float dx = x + 0.5f - cx, dy = y + 0.5f - cy, d = MathF.Sqrt(dx * dx + dy * dy);
                if (d > r) continue;
                float turn = (MathF.Atan2(dy, dx) / MathF.Tau + 1f) % 1f, k = turn * 16 % 1f;
                bool longRay = (int)(turn * 16) % 2 == 0;
                float reach = (longRay ? r - 8 : r * 0.72f) * 1f;
                float half = 0.5f * (1f - (d - 20f) / (reach - 20f));
                if (d > r - 2) c.SetRaw(x, y, Gold.Dark);
                else if (d is > 18 and <= 20) c.SetRaw(x, y, Gold.Dark);
                else if (d <= 18) c.SetRaw(x, y, d < 10 ? Crimson.Base : Gold.Base);
                else if (d < reach && MathF.Abs(k - 0.5f) < half) c.SetRaw(x, y, k < 0.5f ? Gold.Light : longRay ? Gold.Base : Rgb(188, 96, 74));
            }
    }

    // ------------------------------------------------------------------ the walls

    /// <summary>A room's paper, motif, wainscot, trim and skirting.</summary>
    public static (Color Paper, Color Motif, Tone Wainscot, Tone Trim, Tone Skirting) WallColours(HallStyle hall) => hall switch
    {
        HallStyle.PalaceNight => (Rgb(38, 44, 84), Rgb(206, 196, 150), Tone.Of(62, 54, 80), Tone.Of(164, 170, 196), Tone.Of(34, 30, 48)),
        HallStyle.PalaceDance => (Rgb(224, 212, 186), Rgb(176, 46, 46), Tone.Of(70, 104, 142), Tone.Of(176, 46, 46), Tone.Of(46, 66, 96)),
        HallStyle.PalaceMeadow => (Rgb(186, 208, 176), Rgb(232, 196, 70), Tone.Of(108, 144, 84), Tone.Of(222, 206, 160), Tone.Of(70, 96, 60)),
        HallStyle.PalaceMud => (Rgb(196, 164, 122), Rgb(166, 112, 80), Tone.Of(140, 94, 70), Tone.Of(216, 194, 156), Tone.Of(92, 64, 54)),
        HallStyle.PalaceThrone => (Rgb(222, 206, 176), Rgb(204, 158, 80), Tone.Of(142, 48, 50), Tone.Of(212, 168, 84), Tone.Of(92, 32, 40)),
        HallStyle.PalaceFame => (Rgb(36, 72, 64), Rgb(196, 154, 78), Tone.Of(96, 62, 46), Tone.Of(212, 168, 84), Tone.Of(58, 38, 34)),
        _ => (Rgb(128, 40, 48), Rgb(156, 60, 62), Tone.Of(112, 72, 48), Tone.Of(208, 166, 88), Tone.Of(70, 44, 36))
    };

    /// <summary>
    /// A texel of a room's wall between the crown and the rail, in a pattern that repeats every sixteen texels across
    /// so any length of wall meets the next; <paramref name="y"/> counts from under the crown (0 to 41).
    /// </summary>
    public static Color PaperTexel(HallStyle hall, int x, int y)
    {
        var (paper, motif, _, _, _) = WallColours(hall);
        int mx = x % 16;
        if (y == 0) return PixelCanvas.Shadow(paper, 0.16f);
        switch (hall)
        {
            case HallStyle.PalaceNight:
            {
                // Stars of silver leaf, a large one and two small to a square of 16 by 21
                int my = y % 21;
                bool star = (mx == 8 && my is >= 4 and <= 10) || (my == 7 && mx is >= 5 and <= 11) || (mx is 7 or 9 && my is 6 or 8);
                bool small = (mx is 2 or 3 && my is 15 or 16) || (mx is 12 or 13 && my is 18 or 19);
                return star ? motif : small ? Rgb(120, 126, 164) : y > 32 ? Rgb(48, 54, 96) : paper;
            }
            case HallStyle.PalaceDance:
            {
                // Whitewash with a stitched border under the crown and another over the rail: crosses in a row between lines
                foreach (int at in new[] { 3, 32 })
                {
                    int my = y - at;
                    if (my is 0 or 8) return motif;
                    if (my is > 0 and < 8)
                    {
                        int a = Math.Abs(mx % 8 - 4), b = Math.Abs(my - 4);
                        if (a == b && a < 4 || a + b < 2) return motif;
                    }
                }
                return paper;
            }
            case HallStyle.PalaceMeadow:
            {
                // Stems with yellow heads, tall and short by turns, painted up from the rail
                int from = 41 - y;
                bool tall = mx is 4 or 5, low = mx is 12 or 13;
                if (tall && from is >= 0 and < 20 || low && from is >= 0 and < 12) return Rgb(122, 164, 96);
                if (from is >= 6 and < 8 && mx is >= 2 and <= 7 || from is >= 4 and < 6 && mx is >= 10 and <= 15) return Rgb(122, 164, 96);
                if (from is >= 20 and < 26 && mx is >= 2 and <= 7 && !(from is 20 or 25 && mx is 2 or 7)) return from < 22 ? BedstrawShade : motif;
                if (from is >= 12 and < 16 && mx is >= 10 and <= 15 && !(from is 12 or 15 && mx is 10 or 15)) return from < 13 ? BedstrawShade : motif;
                return y < 12 ? Rgb(196, 216, 206) : paper;
            }
            case HallStyle.PalaceMud:
            {
                // The hills cut open: beds of clay lying one on another, each with a gentle wave
                int wave = (int)MathF.Round(MathF.Sin(mx / 16f * MathF.Tau) * 1.6f), at = y + wave;
                return at switch
                {
                    < 8 => paper, < 10 => Rgb(222, 198, 156), < 18 => motif, < 20 => Rgb(136, 88, 66),
                    < 28 => Rgb(208, 178, 134), < 31 => Rgb(158, 146, 132), < 37 => Rgb(178, 128, 90), _ => Rgb(150, 104, 76)
                };
            }
            case HallStyle.PalaceThrone:
            {
                // Suns of gold leaf, each with its rays
                int my = (y + 3) % 20 - 10, dx = (x + (y + 3) / 20 % 2 * 8) % 16 - 8;
                int a = Math.Abs(dx), b = Math.Abs(my);
                if (a * a + b * b <= 6) return motif;
                return (a == 0 && b is 4 or 5) || (b == 0 && a is 4 or 5) || (a == b && a == 3) ? motif : paper;
            }
            case HallStyle.PalaceFame:
            {
                // A crown to every square, by halves
                int my = y % 14, dx = (x + y / 14 % 2 * 8) % 16;
                bool band = my is 8 or 9 && dx is >= 5 and <= 11, tips = my is 5 or 6 or 7 && dx is 5 or 8 or 11;
                return band || tips ? motif : paper;
            }
            default:
            {
                // Damask: a pointed leaf and its stalk, half a step along every other row
                int my = y % 21, dx = Math.Abs((x + y / 21 % 2 * 8) % 16 - 8);
                int wide = my is >= 2 and <= 12 ? my <= 7 ? (my - 1) / 2 + 1 : (13 - my) / 2 + 1 : 0;
                if (wide > 0 && dx <= wide) return dx == 0 ? Rgb(176, 84, 74) : motif;
                return my is 15 or 16 && dx is >= 2 and <= 4 || my is 13 or 14 or 17 && dx == 0 ? motif : paper;
            }
        }
    }

    // ------------------------------------------------------------------ the doors

    /// <summary>The stone a room's door is framed in.</summary>
    private static Tone FrameOf(HallStyle hall) => hall switch
    {
        HallStyle.PalaceNight => Tone.Of(132, 138, 168),
        HallStyle.PalaceDance => Tone.Of(126, 84, 56),
        HallStyle.PalaceMeadow => Tone.Of(196, 184, 148),
        HallStyle.PalaceMud => Tone.Of(170, 128, 92),
        HallStyle.PalaceFame or HallStyle.PalaceThrone => Gold,
        _ => Stone
    };

    /// <summary>How far under the frame's head the arch begins at a share of its half width: an ogee, round at the shoulders and drawn up to a point.</summary>
    private static float Ogee(float t) => 15f - 9f * MathF.Sqrt(MathF.Max(0f, 1f - t * t)) - 6f * (1f - t) * (1f - t) * (1f - t);

    /// <summary>
    /// A palace room's way on, <see cref="DoorWidth"/> by <see cref="DoorHeight"/>: a carved frame with a twisted column
    /// at each side under an arch drawn up to a point. Shut (frame 0), two leaves of walnut with iron straps; open
    /// (frame 1), the dark of the room beyond with a line of its light on the sill.
    /// </summary>
    public static void PaintDoor(PixelCanvas c, HallStyle hall, int frame)
    {
        var stone = FrameOf(hall);
        int w = c.Width, h = c.Height, mid = w / 2;
        // The frame: a slab with a crest over the arch, a moulding along its edge
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float t = MathF.Abs(x + 0.5f - mid) / (w / 2f);
                float crest = 3f + 7f * t * t - 3f * MathF.Max(0f, 1f - t * 5f);
                if (y < crest) continue;
                bool rim = y < crest + 2f || x < 1 || x >= w - 1;
                c.SetRaw(x, y, rim ? stone.Light : y < crest + 3f ? stone.Dark : stone.Base);
            }
        // The columns, turned like rope, on their bases and under their capitals
        foreach (int x0 in new[] { 2, w - 8 })
        {
            for (int y = 24; y < h - 5; y++)
                for (int x = 0; x < 6; x++)
                    c.SetRaw(x0 + x, y, ((x + y) % 6) switch { 0 => stone.Deep, 1 => stone.Dark, 2 or 3 => stone.Base, _ => stone.Light });
            c.Rect(x0 - 1, 20, 8, 4, stone.Light);
            c.HLine(x0 - 1, 23, 8, stone.Dark);
            c.Rect(x0 - 1, h - 5, 8, 5, stone.Light);
            c.HLine(x0 - 1, h - 5, 8, stone.Dark);
        }
        // A flower carved over the arch
        c.Rect(mid - 1, 4, 2, 4, stone.Deep);
        c.Rect(mid - 6, 9, 3, 2, stone.Dark);
        c.Rect(mid + 3, 9, 3, 2, stone.Dark);
        // The opening
        const int half = 13;
        for (int y = 8; y < h; y++)
            for (int x = mid - half; x < mid + half; x++)
            {
                float t = MathF.Abs(x + 0.5f - mid) / half, arch = 9f + Ogee(t);
                if (y < arch) continue;
                bool jamb = y < arch + 1.5f || t > 1f - 1.5f / half;
                Color col;
                // (the last row is the sill in either frame: a held face's rim must not change, the sheet repeats it all round)
                if (jamb || y == h - 1) col = stone.Deep;
                else if (frame == 1)
                    col = y >= h - 4 ? Rgb(120, 98, 70) : y >= h - 8 ? Rgb(44, 36, 44) : t > 0.72f ? Rgb(40, 34, 48) : Rgb(20, 18, 28);
                else
                {
                    // Boards of walnut, a seam between the leaves, straps with studs
                    int bx = x - (mid - half);
                    col = x == mid - 1 || x == mid ? Walnut.Deep : bx % 6 == 1 ? Walnut.Dark : bx % 6 == 2 ? Walnut.Light : Walnut.Base;
                    if (y is >= 32 and < 35 or >= 50 and < 53) col = y is 32 or 50 ? Iron.Light : bx % 6 == 4 && y is 33 or 51 ? Iron.Light : Iron.Base;
                }
                c.SetRaw(x, y, col);
            }
        if (frame == 0)
        {
            // Two rings to pull it by
            foreach (int x in new[] { mid - 5, mid + 2 })
            {
                c.Rect(x, 41, 3, 1, Gold.Light);
                c.Rect(x, 42, 1, 3, Gold.Base);
                c.Rect(x + 2, 42, 1, 3, Gold.Base);
                c.Rect(x, 45, 3, 1, Gold.Dark);
            }
        }
    }
}
