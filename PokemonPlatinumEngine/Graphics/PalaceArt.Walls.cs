using System;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What hangs on the back walls of Voioasa's palace (plan 46 · CP26; style guide, "The palace's rooms"): one kind of
/// prop, <see cref="PropType.PalaceHanging"/>, on the wall's row like a painting, its look by the name its map file gives.
/// </summary>
internal static partial class PalaceArt
{
    /// <summary>Every hanging by its name, with how many tiles wide it is; the painted vault is as wide as it is given.</summary>
    public static readonly (string Name, int Width)[] Hangings =
    {
        ("crest", 2), ("tapestry.moon", 3), ("tapestry.dance", 3), ("tapestry.fairies", 3), ("tapestry.giant", 3), ("window.moon", 1), ("window.dawn", 1),
        ("towel", 1), ("wreath", 1), ("plates", 2), ("canopy", 3), ("portrait", 1), ("vault", 0)
    };

    private const float WallAt = 32.5f;

    private static void Hang(KitBuilder kit, Prop p, int w)
    {
        void Card(string name, int wide, int from, int tall, Action<PixelCanvas> paint, float z = WallAt)
        {
            float x0 = MathF.Round((w - wide) / 2f);
            kit.Card(x0, x0 + wide, z, from, from + tall, kit.Face($"palace.{name}", wide, tall, paint));
        }
        switch (p.Model)
        {
            case "" or "crest": Card("crest", 52, 30, 44, PaintCrest); break;
            case "tapestry.moon": Card("tapestry.moon", 90, 30, 44, PaintMoonTapestry); break;
            case "tapestry.dance": Card("tapestry.dance", 90, 32, 40, PaintDanceTapestry); break;
            case "tapestry.fairies": Card("tapestry.fairies", 90, 30, 44, PaintFairies); break;
            case "tapestry.giant": Card("tapestry.giant", 90, 30, 44, PaintGiant); break;
            case "window.moon": Card("window.moon", 26, 14, 46, c => PaintWindow(c, night: true)); break;
            case "window.dawn": Card("window.dawn", 26, 14, 46, c => PaintWindow(c, night: false)); break;
            case "towel": Card("towel", 26, 30, 42, PaintTowel); break;
            case "wreath": Card("wreath", 28, 38, 28, PaintWreath); break;
            case "plates": Card("plates", 58, 34, 36, PaintPlates); break;
            case "canopy": Card("canopy", 92, 4, 76, PaintCanopy); break;
            case "portrait":
                int who = (p.X * 3 + p.X / 8) % 4;
                Card($"portrait.{who}", 26, 34, 36, c => PaintPortrait(c, who));
                break;
            case "vault": Card($"vault.{w}", w, 59, 20, PaintVault, WallAt - 0.2f); break;
            default: throw new InvalidOperationException($"Nothing that hangs in the palace is called '{p.Model}'.");
        }
    }

    /// <summary>A weaving's edge: a dark selvage, a border of teeth in two colours, and a fringe below.</summary>
    private static void Weave(PixelCanvas c, Color field, Color teeth, Color ground, Color edge)
    {
        int w = c.Width, h = c.Height - 4;
        c.Rect(0, 0, w, h, edge);
        c.Rect(1, 1, w - 2, h - 2, ground);
        for (int x = 1; x < w - 1; x++)
        {
            int k = x % 6, up = k < 3 ? k + 1 : 6 - k;
            c.VLine(x, 1, up, teeth);
            c.VLine(x, h - 1 - up, up, teeth);
        }
        for (int y = 5; y < h - 5; y++)
        {
            int k = y % 6, up = k < 3 ? k + 1 : 6 - k;
            c.HLine(1, y, up, teeth);
            c.HLine(w - 1 - up, y, up, teeth);
        }
        c.Rect(5, 5, w - 10, h - 10, edge);
        c.Rect(6, 6, w - 12, h - 12, field);
        for (int x = 1; x < w - 1; x += 3) c.Rect(x, h, 2, 4, x % 2 == 0 ? teeth : ground);
    }

    /// <summary>The palace's arms: the sun and the moon over two mountains, a stag between them, on a shield under a crown.</summary>
    internal static void PaintCrest(PixelCanvas c)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        // Ribbons of oak behind it
        foreach (int side in new[] { -1, 1 })
            for (int i = 0; i < 5; i++)
            {
                int x = mid + side * (20 + i % 2 * 3), y = 12 + i * 6;
                c.FlatEllipse(x, y, 4, 3, i % 2 == 0 ? Gold.Base : Gold.Dark);
            }
        c.FlatPoly(Gold.Dark, mid - 17, 9, mid + 17, 9, mid + 17, 27, mid, h - 1, mid - 17, 27);
        c.FlatPoly(Gold.Light, mid - 16, 10, mid + 16, 10, mid + 16, 26, mid, h - 3, mid - 16, 26);
        c.FlatPoly(Rgb(52, 72, 134), mid - 14, 12, mid + 14, 12, mid + 14, 25, mid, h - 6, mid - 14, 25);
        c.FlatPoly(Crimson.Base, mid, 12, mid + 14, 12, mid + 14, 25, mid, h - 6);
        Disc(c, mid + 8, 17, 4, Gold.Light);
        Moon(c, mid - 8, 17, 4f, 0.2f, Rgb(222, 222, 230), Rgb(52, 72, 134));
        c.FlatPoly(Rgb(60, 104, 82), mid - 13, 28, mid - 6, 20, mid, 27, mid + 6, 20, mid + 13, 28, mid, 38);
        c.FlatPoly(Rgb(222, 226, 226), mid - 8, 23, mid - 6, 20, mid - 4, 23);
        c.FlatPoly(Rgb(222, 226, 226), mid + 4, 23, mid + 6, 20, mid + 8, 23);
        // The crown on it
        c.Rect(mid - 10, 5, 20, 4, Gold.Base);
        foreach (int x in new[] { -10, -4, 2, 8 }) c.Rect(mid + x, 2, 2, 3, Gold.Light);
        c.Rect(mid - 1, 0, 2, 5, Gold.Light);
        Pix.Outline(c, 0.5f);
    }

    /// <summary>The Vârcolac at the moon: a wolf leaping over a dark ridge, its jaws in the moon's edge, the month above.</summary>
    internal static void PaintMoonTapestry(PixelCanvas c)
    {
        var night = Rgb(34, 40, 82);
        Weave(c, night, Rgb(150, 156, 190), Rgb(72, 66, 106), Rgb(26, 24, 46));
        int foot = c.Height - 10;
        Disc(c, 63, 17, 9, Rgb(232, 214, 156));
        Disc(c, 61, 15, 4, Rgb(244, 232, 188));
        // The ridge
        c.FlatPoly(Rgb(24, 26, 52), 6, foot, 6, 30, 18, 27, 30, 31, 46, 28, 62, 32, 76, 29, 84, 31, 84, foot);
        // The wolf, nose to the moon
        var fur = Rgb(112, 112, 138);
        c.FlatPoly(fur, 24, 24, 34, 17, 45, 15, 50, 9, 52, 12, 56, 13, 55, 17, 49, 19, 46, 23, 34, 25, 28, 29);
        c.FlatPoly(fur, 24, 24, 13, 20, 12, 23, 24, 28);
        c.FlatPoly(fur, 44, 20, 53, 26, 51, 28, 42, 24);
        c.FlatPoly(fur, 29, 24, 21, 32, 24, 33, 33, 26);
        c.FlatPoly(Rgb(156, 156, 180), 34, 18, 45, 16, 49, 12, 48, 17, 36, 20);
        c.Rect(51, 13, 2, 1, Rgb(240, 90, 60));
        // Teeth marks: the bite out of the moon
        c.FlatPoly(night, 54, 12, 58, 14, 57, 17, 58, 20, 53, 20);
        foreach (var (x, y) in new[] { (14, 11), (27, 10), (38, 9), (77, 12), (80, 22) }) Star(c, x, y, 1, Rgb(196, 200, 224));
    }

    /// <summary>A dancer of the căluș seen from before, 20 rows high: hat, linen, red sash and bells at the knee.</summary>
    private static void Dancer(PixelCanvas c, int x, int y, bool leap)
    {
        int up = leap ? 2 : 0;
        c.Rect(x - 3, y - up, 6, 2, Rgb(46, 38, 44));
        c.Rect(x - 2, y - 2 - up, 4, 2, Rgb(46, 38, 44));
        c.Rect(x + 1, y - 3 - up, 2, 2, Thread);
        c.Rect(x - 2, y + 2 - up, 4, 3, Rgb(214, 162, 124));
        c.Rect(x - 3, y + 5 - up, 6, 6, Linen);
        c.Rect(x - 1, y + 5 - up, 2, 3, Thread);
        c.Rect(x - 3, y + 9 - up, 6, 2, Thread);
        c.Rect(x - 3, y + 11 - up, 2, 5, Linen);
        c.Rect(x + 1, y + 11 - up, 2, leap ? 3 : 5, Linen);
        c.Rect(x - 3, y + 15 - up, 2, 1, Gold.Base);
        c.Rect(x + 1, y + (leap ? 13 : 15) - up, 2, 1, Gold.Base);
        c.Rect(x - 4, y + 16 - up, 3, 2, Rgb(46, 38, 44));
        c.Rect(x + 1, y + (leap ? 14 : 16) - up, 3, 2, Rgb(46, 38, 44));
        // The stick in one hand
        c.Rect(x + 4, y + 3 - up, 1, 13, Walnut.Base);
    }

    /// <summary>The dance itself, woven: seven men in a row, arm to arm, every other one in the air.</summary>
    internal static void PaintDanceTapestry(PixelCanvas c)
    {
        Weave(c, Rgb(62, 84, 124), Thread, Rgb(216, 200, 164), Rgb(92, 44, 40));
        c.Rect(6, 26, c.Width - 12, 4, Rgb(92, 122, 84));
        for (int i = 0; i < 7; i++)
        {
            int x = 14 + i * 10 + i / 2;
            if (i < 6) c.Rect(x + 3, 15, 8, 2, Linen);
            Dancer(c, x, 10, i % 2 == 1);
        }
    }

    /// <summary>The Sânziene on their night: four girls in white going round in a meadow under the sun that stands still.</summary>
    internal static void PaintFairies(PixelCanvas c)
    {
        Weave(c, Rgb(150, 190, 190), Bedstraw, Rgb(110, 148, 88), Rgb(58, 82, 56));
        int w = c.Width;
        Disc(c, w / 2, 14, 7, Rgb(248, 222, 128));
        Ring(c, w / 2, 14, 9, 8, Rgb(232, 196, 92));
        c.FlatPoly(Rgb(98, 142, 108), 6, 34, 6, 22, 20, 17, 34, 23, 52, 18, 68, 24, 84, 18, 84, 34);
        c.FlatPoly(Rgb(118, 166, 86), 6, 34, 6, 27, 26, 25, 48, 28, 70, 25, 84, 28, 84, 34);
        for (int i = 0; i < 9; i++) c.Rect(9 + i * 9, 30 + i % 2 * 2, 2, 2, i % 3 == 0 ? Rgb(236, 232, 220) : Bedstraw);
        for (int i = 0; i < 4; i++)
        {
            int x = 18 + i * 18, y = 13 + (i is 1 or 2 ? 2 : 0);
            var hair = i % 2 == 0 ? Rgb(134, 82, 48) : Rgb(92, 58, 50);
            c.FlatPoly(hair, x - 3, y + 1, x + 4, y + 1, x + 5, y + 10, x - 4, y + 10);
            c.FlatPoly(Rgb(236, 230, 214), x - 1, y + 6, x + 2, y + 6, x + 6, y + 18, x - 5, y + 18);
            c.FlatPoly(Rgb(200, 196, 190), x + 1, y + 8, x + 2, y + 6, x + 6, y + 18, x + 3, y + 18);
            c.Rect(x - 1, y + 9, 4, 1, Thread);
            c.Rect(x - 1, y + 2, 3, 4, Rgb(228, 178, 142));
            c.Rect(x - 3, y, 7, 2, Bedstraw);
            c.Rect(x - 1, y, 2, 1, Rgb(92, 148, 74));
            if (i < 3) c.Line(x + 3, y + 8, x + 15, 13 + (i + 1 is 1 or 2 ? 2 : 0) + 8, Rgb(228, 178, 142));
        }
    }

    /// <summary>A giant of the Uriași stepping over the hills, a ploughman with his oxen in the palm of one hand.</summary>
    internal static void PaintGiant(PixelCanvas c)
    {
        Weave(c, Rgb(150, 178, 186), Rgb(150, 82, 58), Rgb(206, 172, 120), Rgb(88, 56, 48));
        c.FlatEllipse(20, 12, 9, 2.5f, Rgb(204, 214, 212));
        c.FlatEllipse(66, 9, 8, 2, Rgb(204, 214, 212));
        c.FlatPoly(Rgb(176, 136, 98), 6, 34, 6, 24, 18, 18, 30, 25, 44, 20, 60, 26, 74, 19, 84, 24, 84, 34);
        // The man, his head among the clouds: one leg on this side of the hills and one beyond
        var hide = Rgb(128, 84, 58);
        var skin = Rgb(206, 150, 112);
        c.FlatPoly(Linen, 36, 22, 42, 22, 38, 34, 32, 34);
        c.FlatPoly(LinenShade, 43, 22, 49, 22, 56, 30, 51, 32);
        c.Rect(30, 32, 9, 2, hide);
        c.FlatPoly(Rgb(134, 76, 50), 35, 14, 50, 14, 49, 23, 36, 23);
        c.FlatPoly(Rgb(170, 104, 66), 35, 14, 40, 14, 40, 23, 36, 23);
        c.Rect(36, 20, 13, 2, Thread);
        c.Rect(39, 8, 8, 7, skin);
        c.Rect(39, 12, 8, 3, Rgb(92, 66, 56));
        c.Rect(41, 10, 1, 2, Ink);
        c.Rect(44, 10, 1, 2, Ink);
        c.Rect(37, 7, 12, 2, Rgb(58, 46, 52));
        // An arm held out, and what stands on its hand: a plough, two oxen, the ploughman
        c.FlatPoly(Rgb(170, 104, 66), 49, 14, 64, 16, 64, 19, 49, 19);
        c.Rect(63, 16, 13, 3, skin);
        c.Rect(64, 12, 4, 3, Rgb(224, 214, 196));
        c.Rect(64, 15, 1, 1, Ink);
        c.Rect(67, 15, 1, 1, Ink);
        c.Rect(69, 12, 4, 3, Rgb(224, 214, 196));
        c.Rect(74, 11, 2, 5, Thread);
        c.Rect(74, 9, 2, 2, Ink);
        c.FlatPoly(Rgb(134, 76, 50), 35, 14, 28, 21, 30, 23, 37, 18);
        c.Rect(27, 20, 4, 4, skin);
        // The hills in front
        c.FlatPoly(Rgb(146, 110, 84), 6, 34, 6, 30, 22, 26, 31, 33, 56, 30, 70, 26, 84, 31, 84, 34);
        foreach (int x in new[] { 14, 72 })
        {
            c.FlatPoly(Rgb(140, 132, 126), x - 5, 32, x - 1, 26, x + 2, 26, x + 6, 32);
            c.Rect(x - 1, 25, 3, 2, Rgb(92, 88, 94));
        }
    }

    /// <summary>
    /// A tall window drawn up to a point, its glass leaded: the moon over a town by night, or the day coming up behind
    /// the ridge. The glass is marked as lit, so by day the light through it is the room's own.
    /// </summary>
    internal static void PaintWindow(PixelCanvas c, bool night)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        for (int y = 0; y < h - 4; y++)
            for (int x = 0; x < w; x++)
            {
                float t = MathF.Abs(x + 0.5f - mid) / mid, arch = Ogee(t);
                if (y < arch) continue;
                bool frame = y < arch + 2.5f || x < 3 || x >= w - 3 || y >= h - 7;
                if (frame)
                {
                    c.SetRaw(x, y, y < arch + 1f || x < 1 ? Stone.Light : x >= w - 1 || y >= h - 5 ? Stone.Dark : Stone.Base);
                    continue;
                }
                float up = (h - 7 - y) / (float)(h - 12);
                Color glass;
                if (night)
                {
                    glass = up > 0.62f ? Rgb(34, 46, 104) : up > 0.34f ? Rgb(50, 68, 134) : Rgb(74, 92, 156);
                    if ((x - mid - 2) * (x - mid - 2) + (y - 17) * (y - 17) < 22) glass = Rgb(240, 226, 170);
                    if (up < 0.12f + 0.05f * (x / 4 % 3)) glass = x % 5 == 2 && up is > 0.04f and < 0.1f ? Rgb(244, 190, 92) : Rgb(26, 30, 60);
                }
                else
                {
                    glass = up > 0.72f ? Rgb(86, 124, 190) : up > 0.5f ? Rgb(196, 138, 158) : up > 0.3f ? Rgb(238, 160, 104) : Rgb(248, 204, 120);
                    float dx = x + 0.5f - mid, dy = y - (h - 17);
                    if (dx * dx + dy * dy < 34) glass = Rgb(252, 234, 170);
                    if (up < 0.16f + 0.1f * MathF.Abs(MathF.Sin(x * 0.42f))) glass = Rgb(66, 58, 104);
                }
                c.SetRaw(x, y, new Color(glass.R, glass.G, glass.B, ArtSheet.PublicLight));
            }
        // The leads and the sill
        var lead = Rgb(52, 48, 62);
        for (int y = 8; y < h - 7; y++) c.SetRaw(mid, y, lead);
        foreach (int y in new[] { 20, 32 }) for (int x = 3; x < w - 3; x++) c.SetRaw(x, y, lead);
        c.Rect(0, h - 4, w, 4, Stone.Base);
        c.HLine(0, h - 4, w, Stone.Light);
        c.HLine(0, h - 1, w, Stone.Dark);
    }

    /// <summary>A linen towel hung over a painted plate, its two ends stitched in red.</summary>
    internal static void PaintTowel(PixelCanvas c)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        Disc(c, mid, 11, 9, Rgb(64, 98, 144));
        Disc(c, mid, 11, 7, Rgb(222, 210, 180));
        Disc(c, mid, 11, 3, Thread);
        foreach (int side in new[] { -1, 1 })
        {
            c.FlatPoly(Linen, mid, 0, mid + side * 12, 8, mid + side * 12, h - 3, mid + side * 5, h - 3, mid + side * 5, 10, mid, 4);
            int x0 = side < 0 ? mid - 12 : mid + 5;
            c.VLine(side < 0 ? mid - 6 : mid + 11, 10, h - 13, LinenShade);
            foreach (int y in new[] { h - 21, h - 8 }) c.Rect(x0, y, 7, 2, Thread);
            // A bird of stitches between the bands
            c.Rect(x0 + 1, h - 16, 5, 2, Thread);
            c.Rect(x0 + 3, h - 18, 1, 6, Thread);
            c.Rect(x0 + 2, h - 13, 3, 2, Rgb(46, 54, 92));
            for (int x = 0; x < 7; x += 2) c.Rect(x0 + x, h - 3, 1, 3, Linen);
        }
        Pix.Outline(c, 0.42f);
    }

    /// <summary>A crown of bedstraw and daisies as they are thrown on the roofs on Midsummer's eve.</summary>
    internal static void PaintWreath(PixelCanvas c)
    {
        int mid = c.Width / 2;
        Ring(c, mid, 13, 11, 6, Rgb(84, 134, 70));
        for (int i = 0; i < 18; i++)
        {
            float a = i * MathF.Tau / 18, r = i % 2 == 0 ? 9.5f : 7f;
            int x = mid + (int)MathF.Round(MathF.Cos(a) * r), y = 13 + (int)MathF.Round(MathF.Sin(a) * r);
            if (i % 6 == 1) { c.Rect(x - 1, y - 2, 3, 5, Rgb(232, 230, 216)); c.Rect(x - 2, y - 1, 5, 3, Rgb(232, 230, 216)); c.Rect(x - 1, y - 1, 2, 2, BedstrawShade); }
            else { c.Rect(x - 1, y - 1, 3, 3, BedstrawShade); c.Rect(x - 1, y - 1, 2, 2, Bedstraw); }
        }
        c.FlatPoly(Thread, mid - 1, 22, mid - 5, 28, mid - 2, 28, mid + 1, 23);
        c.FlatPoly(Crimson.Dark, mid, 22, mid + 4, 28, mid + 1, 28, mid - 1, 23);
        Pix.Outline(c, 0.45f);
    }

    /// <summary>The potter's plates, five on two rails: spirals, a sun, a rooster and rings in brown, green and cream slip.</summary>
    internal static void PaintPlates(PixelCanvas c)
    {
        int w = c.Width;
        foreach (int y in new[] { 17, 34 })
        {
            c.Rect(0, y, w, 2, Walnut.Base);
            c.HLine(0, y, w, Walnut.Light);
        }
        var cream = Rgb(226, 206, 164);
        var brown = Rgb(120, 62, 44);
        var green = Rgb(74, 122, 84);
        void Plate(int x, int y, int kind)
        {
            Disc(c, x, y, 8, kind % 2 == 0 ? brown : green);
            Disc(c, x, y, 6.5f, cream);
            switch (kind)
            {
                case 0:
                    for (float a = 0; a < 15f; a += 0.12f) c.SetRaw(x + (int)MathF.Round(MathF.Cos(a) * a * 0.36f), y + (int)MathF.Round(MathF.Sin(a) * a * 0.36f), brown);
                    break;
                case 1:
                    Star(c, x, y, 5, Rgb(196, 110, 50));
                    Disc(c, x, y, 2, brown);
                    break;
                case 2:
                    c.FlatPoly(brown, x - 4, y + 3, x - 5, y - 2, x - 1, y, x + 2, y - 4, x + 4, y - 3, x + 2, y + 3);
                    c.Rect(x + 1, y - 6, 3, 2, Thread);
                    c.Rect(x - 1, y + 3, 1, 3, brown);
                    break;
                case 3:
                    Ring(c, x, y, 5, 4, green);
                    Ring(c, x, y, 2.5f, 1.2f, brown);
                    break;
                default:
                    for (int i = -5; i <= 5; i++) c.Rect(x + i, y + (i % 4 is 0 or 1 or -3 or -4 ? 0 : 2) - 1, 1, 2, green);
                    break;
            }
        }
        Plate(10, 9, 0); Plate(29, 9, 2); Plate(48, 9, 1);
        Plate(19, 26, 3); Plate(39, 26, 4);
    }

    /// <summary>The cloth of state over the throne: crimson lined with gold, drawn aside in two falls from a crowned rail.</summary>
    internal static void PaintCanopy(PixelCanvas c)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        // The cloth behind, sewn with suns
        c.Rect(18, 14, w - 36, h - 14, Rgb(120, 30, 42));
        for (int y = 22; y < h - 6; y += 12)
            for (int x = 26 + y / 12 % 2 * 8; x < w - 24; x += 16) Star(c, x, y, 2, Gold.Dark);
        // The falls, held at the waist by a cord
        foreach (int side in new[] { -1, 1 })
        {
            float X(float k) => mid + side * k;
            c.FlatPoly(Crimson.Base, X(4), 12, X(44), 12, X(45), h, X(32), h, X(34), 46, X(22), 26);
            c.FlatPoly(Crimson.Light, X(30), 14, X(35), 14, X(40), 44, X(38), h, X(35), h, X(37), 44);
            c.FlatPoly(Crimson.Dark, X(41), 14, X(44), 14, X(45), h, X(42), h);
            c.FlatPoly(Crimson.Dark, X(14), 13, X(19), 13, X(34), 42, X(33), 46);
            c.Line((int)X(5), 13, (int)X(22), 27, Gold.Base);
            c.Line((int)X(22), 27, (int)X(34), 46, Gold.Base);
            c.Line((int)X(33), 46, (int)X(31), h - 1, Gold.Base);
            int cord = side < 0 ? mid - 44 : mid + 32;
            c.Rect(cord, 43, 12, 3, Gold.Base);
            c.HLine(cord, 43, 12, Gold.Light);
            c.Rect(side < 0 ? mid - 34 : mid + 32, 46, 2, 8, Gold.Base);
        }
        // The rail: scallops hung from it and a crown over the middle
        c.Rect(0, 8, w, 5, Gold.Base);
        c.HLine(0, 8, w, Gold.Light);
        c.HLine(0, 12, w, Gold.Dark);
        for (int x = 2; x < w - 8; x += 10)
        {
            c.FlatPoly(Crimson.Light, x, 13, x + 9, 13, x + 7, 18, x + 4.5f, 20, x + 2, 18);
            c.Rect(x + 4, 19, 2, 2, Gold.Light);
        }
        c.Rect(mid - 9, 4, 18, 4, Gold.Light);
        foreach (int x in new[] { -9, -3, 2, 7 }) c.Rect(mid + x, 0, 2, 4, Gold.Base);
    }

    /// <summary>One of the old kings and queens in a frame of gold: a crown, a face, a collar; four of them.</summary>
    internal static void PaintPortrait(PixelCanvas c, int who)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        Pix.Raised(c, 0, 0, w, h, Gold);
        c.Rect(2, 2, w - 4, h - 4, Gold.Dark);
        c.Rect(3, 3, w - 6, h - 6, who switch { 0 => Rgb(62, 84, 78), 1 => Rgb(96, 62, 66), 2 => Rgb(60, 66, 98), _ => Rgb(98, 80, 58) });
        var hair = who switch { 0 => Rgb(66, 48, 44), 1 => Rgb(150, 142, 138), 2 => Rgb(150, 96, 54), _ => Rgb(52, 44, 52) };
        var cloth = who switch { 0 => Crimson.Base, 1 => Rgb(52, 60, 104), 2 => Rgb(212, 200, 172), _ => Rgb(58, 96, 74) };
        bool queen = who is 2 or 3;
        // Shoulders and collar
        c.FlatPoly(cloth, 4, h - 3, 6, 25, 10, 22, 16, 22, 20, 25, 22, h - 3);
        c.Rect(9, 22, 8, 3, who == 1 ? Rgb(222, 214, 204) : Gold.Base);
        c.Rect(mid - 1, 26, 2, 4, Gold.Light);
        // Hair, face, crown
        c.Rect(queen ? 7 : 8, 10, queen ? 12 : 10, queen ? 14 : 8, hair);
        c.Rect(9, 11, 8, 10, Rgb(218, 176, 142));
        c.Rect(15, 11, 2, 10, Rgb(184, 138, 114));
        c.Rect(10, 14, 2, 2, Ink);
        c.Rect(14, 14, 2, 2, Ink);
        if (!queen)
        {
            c.Rect(9, 17, 8, 2, hair);
            if (who == 1) c.Rect(10, 18, 6, 5, hair);
        }
        else c.Rect(12, 18, 2, 1, Thread);
        c.Rect(8, 8, 10, 3, Gold.Base);
        foreach (int x in new[] { 8, 12, 16 }) c.Rect(x, 6, 2, 2, Gold.Light);
        // The plate under it
        c.Rect(mid - 5, h - 3, 10, 2, Gold.Light);
    }

    /// <summary>
    /// The foot of the painted ceiling where it comes down to the back wall: blue vaults between ribs of gold, the sun, the
    /// moon and the stars by turns in the cups of them, the evening red along the hills at their feet.
    /// </summary>
    internal static void PaintVault(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        const int bay = 48;
        int off = (w % bay) / 2;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int k = ((x - off) % bay + bay) % bay, i = (int)MathF.Floor((x - off) / (float)bay);
                float t = MathF.Abs(k + 0.5f - bay / 2f) / (bay / 2f), arch = h - 1 - (h - 4) * MathF.Sqrt(MathF.Max(0f, 1f - t * t));
                Color col;
                if (y == h - 1 || y == h - 2) col = y == h - 1 ? Gold.Dark : Gold.Light;
                else if (MathF.Abs(y - arch) < 1.6f || t > 0.97f) col = y < arch ? Gold.Light : Gold.Base;
                else if (y < arch) col = Rgb(176, 92, 74);
                else
                {
                    float hill = 4f + 2.4f * MathF.Sin((k + i * 11) * 0.33f);
                    col = h - 2 - y < hill ? Rgb(52, 66, 92) : h - 2 - y < hill + 3f ? Rgb(214, 124, 92) : y > h / 2 + 2 ? Rgb(76, 106, 172) : Rgb(48, 74, 144);
                }
                c.SetRaw(x, y, col);
            }
        for (int i = 0, x = off + bay / 2; x < w; x += bay, i++)
        {
            if (i % 3 == 0) { Disc(c, x, 10, 5, Gold.Light); Ring(c, x, 10, 7, 6, Gold.Base); }
            else if (i % 3 == 1) { foreach (var (dx, dy, r) in new[] { (0, 8, 3), (-9, 12, 1), (9, 12, 1) }) Star(c, x + dx, dy, r, Rgb(236, 224, 176)); }
            else Moon(c, x, 10, 5.5f, 0.2f, Rgb(226, 226, 232), Rgb(48, 74, 144));
        }
    }
}
