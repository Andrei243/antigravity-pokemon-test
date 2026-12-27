using System;
using System.Collections.Generic;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The pictures of what travels over the old regions (style guide, "Livelier land", "What travels"): the balloons, the airship,
/// the plane, the boats, the cable car's cabin, the lanterns and the tumbleweed, on one sheet, 32 texels to the tile, seen from
/// the side and heading east. GPU-free.
/// </summary>
internal static class SkyArt
{
    public const int Width = 512, Height = 384;

    /// <summary>A piece of the sheet, in texels.</summary>
    internal readonly record struct Piece(int X, int Y, int W, int H)
    {
        public Rectangle Source(bool turned = false) => turned ? new Rectangle(X + W, Y, -W, H) : new Rectangle(X, Y, W, H);
        public float Wide => W / 32f;
        public float High => H / 32f;
    }

    public const int Liveries = 4;
    public static Piece Balloon(int livery) => new(livery * 80, 0, 80, 112);
    public static readonly Piece Airship = new(0, 112, 192, 88), Plane = new(192, 112, 112, 48), Sail = new(320, 0, 64, 80), Sail2 = new(384, 0, 64, 80), Fisher = new(448, 0, 64, 64),
        Steamer = new(304, 112, 128, 64), SteamerLit = new(0, 264, 128, 64), Cabin = new(432, 112, 40, 48), Lantern = new(472, 112, 20, 24), Candle = new(492, 112, 20, 24),
        BalloonShade = new(192, 160, 72, 44), AirshipShade = new(0, 200, 176, 44), PlaneShade = new(192, 208, 112, 72), Rotor = new(448, 64, 12, 28);
    public static Piece Weed(int frame) => new(320 + frame * 28, 80, 28, 28);
    public static Piece Whirl(int frame) => new(320 + frame * 40, 184, 40, 76);
    public const int WeedFrames = 4, WhirlFrames = 4;

    /// <summary>Where the airship's lit side stands in its picture: a field of lamps, so many to a row.</summary>
    public static readonly Piece Board = new(64, 26, 84, 21);
    public const int BoardColumns = 28, BoardRows = 7;

    /// <summary>The funnel's mouth of the steamer, the balloon's burner and the airship's rotors, in texels from their pieces' corners.</summary>
    public static readonly (int X, int Y) Funnel = (52, 10), Burner = (40, 90), RotorAt = (62, 76), RotorAt2 = (134, 76);

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static readonly Color Ink = Rgb(58, 48, 74);

    private static readonly (Color A, Color B, Color Band)[] Cloths =
    {
        (Rgb(232, 86, 78), Rgb(252, 240, 220), Rgb(252, 206, 92)),
        (Rgb(74, 140, 222), Rgb(250, 214, 96), Rgb(250, 246, 236)),
        (Rgb(92, 184, 116), Rgb(250, 246, 226), Rgb(240, 130, 84)),
        (Rgb(166, 108, 214), Rgb(250, 172, 200), Rgb(250, 238, 214))
    };

    public static PixelCanvas Atlas()
    {
        var c = new PixelCanvas(Width, Height);
        for (int i = 0; i < Liveries; i++) PaintBalloon(c, Balloon(i), Cloths[i].A, Cloths[i].B, Cloths[i].Band);
        PaintAirship(c, Airship);
        PaintPlane(c, Plane);
        PaintSail(c, Sail, Rgb(250, 246, 234), Rgb(232, 92, 82), Rgb(150, 96, 62));
        PaintSail(c, Sail2, Rgb(244, 216, 160), Rgb(84, 142, 206), Rgb(232, 236, 244));
        PaintFisher(c, Fisher);
        PaintSteamer(c, Steamer);
        PaintCabin(c, Cabin);
        PaintLantern(c, Lantern);
        PaintCandle(c, Candle);
        for (int i = 0; i < WeedFrames; i++) PaintWeed(c, Weed(i), i);
        for (int i = 0; i < WhirlFrames; i++) PaintWhirl(c, Whirl(i), i);
        foreach (var piece in new[] { Balloon(0), Balloon(1), Balloon(2), Balloon(3), Airship, Plane, Sail, Sail2, Fisher, Steamer, Cabin, Lantern, Candle, Weed(0), Weed(1), Weed(2), Weed(3) })
            Outline(c, piece);
        PaintPortholes(c, SteamerLit);
        // The shadows, laid on the ground: seen from above, in one tone with a softer rim
        Shade(c, BalloonShade, (u, v) => u * u + v * v);
        Shade(c, AirshipShade, (u, v) => MathF.Min(MathF.Pow(MathF.Abs(u), 2.6f) + v * v * 1.5f, u < -0.62f ? MathF.Max(MathF.Abs(u + 0.8f) / 0.15f, MathF.Abs(v) / 0.98f) : 9f));
        Shade(c, PlaneShade, (u, v) => MathF.Min(MathF.Min(MathF.Pow(MathF.Abs(u), 4f) + v * v * 60f, MathF.Max(MathF.Abs(u - 0.08f + MathF.Abs(v) * 0.22f) / 0.14f, MathF.Abs(v) / 0.98f)),
            MathF.Max(MathF.Abs(u + 0.84f + MathF.Abs(v) * 0.2f) / 0.09f, MathF.Abs(v) / 0.36f)));
        // A rotor's blur: a thin tall disc
        for (int y = 0; y < Rotor.H; y++)
            for (int x = 0; x < Rotor.W; x++)
            {
                float u = (x + 0.5f - Rotor.W / 2f) / (Rotor.W / 2f), v = (y + 0.5f - Rotor.H / 2f) / (Rotor.H / 2f), d = u * u + v * v;
                if (d < 1f) c.SetRaw(Rotor.X + x, Rotor.Y + y, new Color(240, 244, 252, d > 0.7f ? 150 : 84));
            }
        return c;
    }

    // Three flat steps of one colour by how it is turned to the light, which falls from the upper left
    private static Color Lit(Color c, float light) => light > 0.55f ? PixelCanvas.Light1(c, 0.3f) : light > -0.12f ? c : light > -0.55f ? PixelCanvas.Shadow(c, 0.2f) : PixelCanvas.Shadow(c, 0.36f);

    private static void PaintBalloon(PixelCanvas c, Piece at, Color a, Color b, Color band)
    {
        const float middle = 40f, crown = 37f, widest = 37f;
        for (int y = 1; y <= 82; y++)
        {
            float half = y <= crown ? widest * MathF.Sqrt(MathF.Max(0f, 1f - (crown - y) / crown * ((crown - y) / crown))) : 7f + (widest - 7f) * MathF.Pow(MathF.Cos((y - crown) / (82f - crown) * MathF.PI / 2f), 0.82f);
            for (int x = (int)MathF.Ceiling(middle - half); x < middle + half; x++)
            {
                float u = Math.Clamp((x + 0.5f - middle) / half, -1f, 1f), round = MathF.Asin(u), v = (y - crown) / 46f;
                // Ten gores to the side in view, turn about; a band round the widest part with lozenges on it
                int gore = (int)MathF.Floor((round / MathF.PI + 0.5f) * 10f);
                var col = gore % 2 == 0 ? a : b;
                if (y is >= 40 and <= 52)
                {
                    float along = ((round / MathF.PI + 0.5f) * 10f) % 1f - 0.5f;
                    col = y is 40 or 52 ? PixelCanvas.Shadow(a, 0.25f) : MathF.Abs(along) * 9f + MathF.Abs(y - 46) < 4.6f ? a : band;
                }
                c.SetRaw(at.X + x, at.Y + y, Lit(col, -0.72f * u - 0.62f * v - 0.1f));
            }
        }
        // The skirt's hem, the ropes and the basket with who rides in it
        for (int x = 33; x < 47; x++) { c.SetRaw(at.X + x, at.Y + 82, PixelCanvas.Shadow(band, 0.2f)); c.SetRaw(at.X + x, at.Y + 83, PixelCanvas.Shadow(band, 0.34f)); }
        foreach (int side in new[] { -1, 1 })
            for (int i = 0; i < 13; i++) c.SetRaw(at.X + 40 + side * (6 + i / 6) - (side > 0 ? 1 : 0), at.Y + 84 + i, Rgb(116, 90, 74));
        void Rider(int x, Color skin, Color hair) { c.Rect(at.X + x, at.Y + 90, 6, 7, skin); c.Rect(at.X + x, at.Y + 89, 6, 3, hair); c.Rect(at.X + x, at.Y + 90, 1, 5, hair); c.Rect(at.X + x + 2, at.Y + 93, 1, 2, Ink); c.Rect(at.X + x + 4, at.Y + 93, 1, 2, Ink); }
        Rider(33, Rgb(248, 208, 176), Rgb(110, 70, 50)); Rider(41, Rgb(238, 190, 156), Rgb(62, 58, 88));
        for (int y = 97; y <= 109; y++)
        {
            int inset = (y - 97) / 5;
            for (int x = 30 + inset; x < 50 - inset; x++)
            {
                bool rim = y is 97 or 98;
                var wicker = rim ? Rgb(150, 98, 60) : ((x + (y / 2 % 2) * 2) / 2) % 2 == 0 ? Rgb(206, 156, 98) : Rgb(182, 130, 80);
                c.SetRaw(at.X + x, at.Y + y, x > 44 - inset ? PixelCanvas.Shadow(wicker, 0.22f) : wicker);
            }
        }
        foreach (int x in new[] { 31, 47 }) { c.Rect(at.X + x, at.Y + 101, 2, 6, Rgb(236, 222, 188)); c.Rect(at.X + x, at.Y + 107, 2, 1, Rgb(196, 176, 140)); }
    }

    private static void PaintAirship(PixelCanvas c, Piece at)
    {
        Color cream = Rgb(236, 238, 246), stripe = Rgb(224, 82, 92), navy = Rgb(44, 50, 92);
        // The tail's fins, behind the hull and on it
        void Fin(int from, int tipY, int rootY)
        {
            int step = Math.Sign(rootY - tipY), rows = Math.Abs(rootY - tipY);
            for (int i = 0; i <= rows; i++)
            {
                int y = tipY + i * step, x0 = from + (rows - i) / 5, x1 = from + 17 + i * 13 / Math.Max(1, rows);
                for (int x = x0; x < x1; x++) c.SetRaw(at.X + x, at.Y + y, x < x0 + 5 ? PixelCanvas.Shadow(stripe, 0.18f) : step > 0 ? stripe : PixelCanvas.Shadow(stripe, 0.26f));
            }
        }
        Fin(4, 2, 24); Fin(4, 71, 48);
        for (int y = 6; y <= 66; y++)
            for (int x = 6; x < 190; x++)
            {
                float u = (x + 0.5f - 104f) / (x < 104 ? 98f : 85f), v = (y + 0.5f - 36f) / 30f, body = MathF.Pow(MathF.Abs(u), 2.5f) + v * v;
                if (body >= 1f) continue;
                var col = v is > 0.5f and < 0.68f ? stripe : v >= 0.68f ? PixelCanvas.Mix(cream, stripe, 0.35f) : cream;
                // (its seams, a texel deeper; its nose a cap of the stripe's colour)
                if (u > 0.86f) col = stripe;
                var shown = Lit(col, -0.9f * v - 0.16f);
                if ((x - 104) % 22 == 0) shown = PixelCanvas.Shadow(shown, 0.1f);
                c.SetRaw(at.X + x, at.Y + y, shown);
            }
        // The near fin, on the hull
        for (int i = 0; i < 8; i++) for (int x = 6 + i / 3; x < 40 - i; x++) c.SetRaw(at.X + x, at.Y + 33 + i, i < 2 ? PixelCanvas.Light1(stripe, 0.2f) : i > 5 ? PixelCanvas.Shadow(stripe, 0.24f) : stripe);
        // The board of lamps on its side
        for (int y = -2; y < Board.H + 2; y++)
            for (int x = -2; x < Board.W + 2; x++)
                c.SetRaw(at.X + Board.X + x, at.Y + Board.Y + y, x < 0 || y < 0 || x >= Board.W || y >= Board.H ? Rgb(120, 126, 160) : x % 3 == 2 || y % 3 == 2 ? navy : Rgb(58, 66, 112));
        // The gondola under it, its windows lit, and the two engines on their arms
        for (int y = 65; y <= 78; y++)
        {
            int inset = y > 74 ? (y - 74) * 2 : 0;
            for (int x = 76 + inset; x < 122 - inset / 2; x++)
            {
                bool glass = y is >= 68 and <= 72 && (x - 78) % 7 < 5 && x < 118;
                c.SetRaw(at.X + x, at.Y + y, glass ? (y == 68 || (x - 78) % 7 == 0 ? Rgb(255, 246, 206) : Rgb(250, 214, 120)) : y < 67 ? Rgb(120, 126, 160) : y > 74 ? Rgb(150, 156, 188) : Rgb(208, 212, 228));
            }
        }
        foreach (int x in new[] { 64, 126 })
        {
            c.Rect(at.X + x + 4, at.Y + 64, 2, 8, Rgb(120, 126, 160));
            for (int y = 71; y <= 78; y++) for (int i = 0; i < 14; i++) if (!(y is 71 or 78 && i is 0 or 13)) c.SetRaw(at.X + x - 2 + i, at.Y + y, y < 74 ? Rgb(226, 228, 240) : y < 77 ? Rgb(176, 182, 208) : Rgb(136, 142, 176));
        }
    }

    private static void PaintPlane(PixelCanvas c, Piece at)
    {
        Color white = Rgb(240, 242, 250), blue = Rgb(70, 120, 200);
        // The far wing, the body, the tail and the near wing
        for (int i = 0; i < 13; i++) for (int x = 52 - i; x < 74 - i * 5 / 4; x++) c.SetRaw(at.X + x, at.Y + 16 - i, PixelCanvas.Shadow(white, 0.3f));
        for (int i = 0; i < 17; i++) for (int x = 4 + i / 5; x < 17 + i * 2 / 3; x++) c.SetRaw(at.X + x, at.Y + 3 + i, x < 9 + i / 4 ? PixelCanvas.Shadow(blue, 0.2f) : blue);
        for (int y = 14; y <= 32; y++)
            for (int x = 4; x < 108; x++)
            {
                float v = (y + 0.5f - 23.5f) / 9.4f, u = x < 34 ? (34 - x) / 32f : x > 88 ? (x - 88) / 20f : 0f;
                // (its tail tapers up, its nose is round)
                float middle = x < 34 ? -0.45f * u : 0f, half = MathF.Sqrt(MathF.Max(0f, 1f - u * u * (x < 34 ? 0.72f : 1f)));
                if (MathF.Abs(v - middle) >= half) continue;
                var col = v is > 0.22f and < 0.48f ? blue : v >= 0.48f ? Rgb(196, 202, 222) : white;
                c.SetRaw(at.X + x, at.Y + y, Lit(col, -0.8f * v));
            }
        for (int x = 38; x < 86; x += 6) c.Rect(at.X + x, at.Y + 19, 3, 3, Rgb(72, 92, 140));
        c.Rect(at.X + 94, at.Y + 18, 8, 4, Rgb(96, 168, 224)); c.Rect(at.X + 94, at.Y + 18, 3, 1, Rgb(214, 240, 252));
        for (int i = 0; i < 17; i++) for (int x = 46 - i; x < 72 - i * 5 / 4; x++) c.SetRaw(at.X + x, at.Y + 27 + i, i < 2 ? PixelCanvas.Light1(white, 0.2f) : i > 13 ? blue : Rgb(222, 226, 240));
        foreach (int i in new[] { 4, 11 }) c.Rect(at.X + 60 - i, at.Y + 28 + i, 14, 4, Rgb(150, 158, 190));
        for (int i = 0; i < 6; i++) for (int x = 8 - i / 2; x < 20 - i; x++) c.SetRaw(at.X + x, at.Y + 21 + i, Rgb(222, 226, 240));
    }

    // A hull seen from its side: its sheer, its strakes, and the line of weed and foam it sits in
    private static void Hull(PixelCanvas c, Piece at, int x0, int x1, int top, int foot, Color side, Color rail, int bow = 7, int stern = 3)
    {
        int rows = foot - top;
        for (int y = 0; y <= rows; y++)
        {
            float t = y / (float)rows;
            int from = x0 + (int)(stern * t * t), to = x1 - (int)(bow * t);
            for (int x = from; x < to; x++)
            {
                int sheer = x > x1 - 14 ? (x - (x1 - 14)) / 5 : 0;
                c.SetRaw(at.X + x, at.Y + top + y - sheer, y <= 1 ? rail : y >= rows - 1 ? PixelCanvas.Shadow(side, 0.42f) : y % 4 == 0 ? PixelCanvas.Shadow(side, 0.14f) : y < rows / 2 ? side : PixelCanvas.Shadow(side, 0.24f));
            }
        }
    }

    private static void PaintSail(PixelCanvas c, Piece at, Color cloth, Color stripe, Color hull)
    {
        c.Rect(at.X + 27, at.Y + 4, 2, 60, Rgb(128, 90, 64));
        // The mainsail bellies out behind the mast, the jib before it
        for (int y = 0; y < 48; y++)
        {
            float t = y / 47f;
            int back = 26 - (int)(21f * MathF.Pow(t, 0.8f) + 2.4f * MathF.Sin(t * MathF.PI));
            for (int x = back; x < 27; x++)
            {
                var col = y is >= 28 and < 36 ? stripe : cloth;
                c.SetRaw(at.X + x, at.Y + 8 + y, x > 23 ? PixelCanvas.Shadow(col, 0.16f) : x < back + 3 ? PixelCanvas.Light1(col, 0.24f) : col);
            }
            int front = 29 + (int)(23f * MathF.Pow(t, 0.92f) + 2f * MathF.Sin(t * MathF.PI));
            if (y >= 5) for (int x = 30; x < front; x++) c.SetRaw(at.X + x, at.Y + 8 + y, x > front - 4 ? PixelCanvas.Shadow(cloth, 0.2f) : x < 33 ? PixelCanvas.Shadow(cloth, 0.1f) : cloth);
        }
        c.Rect(at.X + 5, at.Y + 57, 24, 2, Rgb(150, 108, 76));
        // A pennant at the masthead, and somebody at the tiller
        for (int i = 0; i < 4; i++) c.Rect(at.X + 18 + i, at.Y + 2 + i / 2, 9 - i, 1, stripe);
        c.Rect(at.X + 10, at.Y + 61, 6, 6, Rgb(248, 208, 176)); c.Rect(at.X + 10, at.Y + 59, 6, 3, Rgb(86, 66, 60)); c.Rect(at.X + 9, at.Y + 66, 8, 4, stripe);
        Hull(c, at, 4, 60, 68, 78, hull, PixelCanvas.Light1(hull, 0.34f));
    }

    private static void PaintFisher(PixelCanvas c, Piece at)
    {
        Color white = Rgb(214, 220, 234), red = Rgb(206, 84, 72);
        // A mast with its boom and a net hung from it, a wheelhouse, buoys along the rail
        c.Rect(at.X + 20, at.Y + 6, 2, 40, Rgb(120, 92, 76));
        for (int i = 0; i < 17; i++) c.SetRaw(at.X + 20 - i, at.Y + 12 + i / 2, Rgb(120, 92, 76));
        for (int y = 0; y < 18; y++) for (int x = 5; x < 20 - y / 3; x++) if ((x + y) % 4 == 0 || (x - y + 40) % 4 == 0) c.SetRaw(at.X + x, at.Y + 21 + y - (x - 5) / 2 + 3, Rgb(96, 150, 132));
        c.Rect(at.X + 32, at.Y + 24, 18, 22, white); c.Rect(at.X + 46, at.Y + 24, 4, 22, Rgb(180, 188, 212)); c.Rect(at.X + 30, at.Y + 21, 22, 4, red); c.Rect(at.X + 30, at.Y + 21, 22, 1, PixelCanvas.Light1(red, 0.3f));
        c.Rect(at.X + 35, at.Y + 28, 5, 6, Rgb(110, 176, 214)); c.Rect(at.X + 42, at.Y + 28, 5, 6, Rgb(110, 176, 214)); c.Rect(at.X + 35, at.Y + 28, 5, 1, Rgb(214, 240, 250)); c.Rect(at.X + 42, at.Y + 28, 5, 1, Rgb(214, 240, 250));
        c.Rect(at.X + 24, at.Y + 38, 6, 6, Rgb(248, 208, 176)); c.Rect(at.X + 24, at.Y + 36, 6, 3, Rgb(246, 204, 84)); c.Rect(at.X + 23, at.Y + 43, 8, 4, Rgb(246, 204, 84));
        Hull(c, at, 2, 62, 46, 61, Rgb(62, 118, 160), white, 9, 4);
        for (int x = 9; x < 48; x += 10) { Pix.Disc(c, at.X + x, at.Y + 49, 5, red); c.SetRaw(at.X + x + 1, at.Y + 50, Rgb(250, 190, 170)); }
    }

    private static void PaintSteamer(PixelCanvas c, Piece at)
    {
        Color white = Rgb(224, 229, 240), shade = Rgb(188, 196, 218), red = Rgb(214, 80, 74), glass = Rgb(96, 158, 206);
        // A funnel in two bands, the decks with their windows, a bridge, a mast before it
        c.Rect(at.X + 46, at.Y + 11, 13, 20, red); c.Rect(at.X + 55, at.Y + 11, 4, 20, PixelCanvas.Shadow(red, 0.24f)); c.Rect(at.X + 46, at.Y + 17, 13, 5, white); c.Rect(at.X + 46, at.Y + 10, 13, 3, Ink);
        c.Rect(at.X + 92, at.Y + 6, 2, 30, Rgb(150, 156, 180));
        for (int i = 0; i < 26; i++) c.SetRaw(at.X + 93 + i, at.Y + 8 + i, Rgb(150, 156, 180));
        c.Rect(at.X + 22, at.Y + 34, 76, 10, white); c.Rect(at.X + 32, at.Y + 25, 56, 10, white); c.Rect(at.X + 72, at.Y + 17, 18, 9, white);
        c.Rect(at.X + 20, at.Y + 33, 80, 2, shade); c.Rect(at.X + 30, at.Y + 24, 60, 2, shade); c.Rect(at.X + 70, at.Y + 16, 22, 2, shade);
        for (int x = 26; x < 94; x += 7) c.Rect(at.X + x, at.Y + 37, 4, 4, glass);
        for (int x = 36; x < 84; x += 7) c.Rect(at.X + x, at.Y + 28, 4, 4, glass);
        c.Rect(at.X + 75, at.Y + 20, 14, 4, glass); c.Rect(at.X + 75, at.Y + 20, 14, 1, Rgb(214, 238, 250));
        Hull(c, at, 6, 122, 44, 61, Rgb(56, 74, 124), white, 14, 6);
        for (int x = 18; x < 104; x += 9) { c.Rect(at.X + x, at.Y + 50, 3, 3, Rgb(250, 226, 150)); }
        c.Rect(at.X + 12, at.Y + 57, 96, 2, red);
    }

    // The steamer's windows alone, lit: laid over it after dark
    private static void PaintPortholes(PixelCanvas c, Piece at)
    {
        Color glow = Rgb(255, 226, 140), pale = Rgb(255, 248, 210);
        void Window(int x, int y, int w, int h) { c.Rect(at.X + x, at.Y + y, w, h, glow); c.Rect(at.X + x, at.Y + y, w, 1, pale); }
        for (int x = 26; x < 94; x += 7) Window(x, 37, 4, 4);
        for (int x = 36; x < 84; x += 7) Window(x, 28, 4, 4);
        Window(75, 20, 14, 4);
        for (int x = 18; x < 104; x += 9) Window(x, 50, 3, 3);
    }

    private static void PaintCabin(PixelCanvas c, Piece at)
    {
        Color red = Rgb(222, 82, 70), glass = Rgb(124, 192, 226);
        // The grip on the cable and its arm, a round roof, windows right along, a body in two colours
        c.Rect(at.X + 14, at.Y + 1, 12, 4, Rgb(120, 124, 150)); c.Rect(at.X + 16, at.Y + 0, 3, 3, Rgb(196, 200, 220)); c.Rect(at.X + 21, at.Y + 0, 3, 3, Rgb(196, 200, 220)); c.Rect(at.X + 19, at.Y + 5, 3, 10, Rgb(120, 124, 150));
        for (int y = 14; y < 46; y++)
        {
            int inset = y < 18 ? (18 - y) * 2 : y > 42 ? (y - 42) * 2 : 0;
            for (int x = 2 + inset; x < 38 - inset; x++)
            {
                var col = y < 19 ? Rgb(244, 240, 228) : y is >= 21 and < 32 ? ((x - 5) % 10 < 8 && x is >= 5 and < 35 ? (x - 5) % 10 + (y - 21) is > 2 and < 6 ? Rgb(222, 244, 252) : glass : red) : y < 36 ? red : Rgb(250, 240, 214);
                c.SetRaw(at.X + x, at.Y + y, x > 33 - inset / 2 ? PixelCanvas.Shadow(col, 0.2f) : y > 41 ? PixelCanvas.Shadow(col, 0.16f) : col);
            }
        }
    }

    private static void PaintLantern(PixelCanvas c, Piece at)
    {
        // A paper lantern let go into the sky: wider at its top, lit from the flame at its mouth
        for (int y = 2; y < 21; y++)
        {
            float t = (y - 2) / 18f, half = 6.6f - 2f * t * t - (y < 4 ? 2f - (y - 2) : 0f);
            for (int x = (int)MathF.Ceiling(9.5f - half); x <= 9.5f + half; x++)
            {
                float side = MathF.Abs(x - 9.5f) / half, glow = 1f - 0.55f * side - 0.45f * (1f - t);
                c.SetRaw(at.X + x, at.Y + y, glow > 0.62f ? Rgb(255, 244, 190) : glow > 0.36f ? Rgb(255, 210, 120) : glow > 0.12f ? Rgb(250, 168, 78) : Rgb(226, 122, 62));
            }
        }
        c.Rect(at.X + 6, at.Y + 21, 8, 1, Rgb(150, 92, 58)); c.Rect(at.X + 9, at.Y + 20, 2, 2, Rgb(255, 255, 240));
    }

    private static void PaintCandle(PixelCanvas c, Piece at)
    {
        // A lantern set on the water: a square of paper on a little raft
        c.Rect(at.X + 4, at.Y + 8, 12, 11, Rgb(255, 214, 128)); c.Rect(at.X + 6, at.Y + 10, 8, 9, Rgb(255, 242, 188)); c.Rect(at.X + 4, at.Y + 7, 12, 2, Rgb(222, 122, 66)); c.Rect(at.X + 14, at.Y + 9, 2, 10, Rgb(246, 176, 92));
        c.Rect(at.X + 2, at.Y + 19, 16, 3, Rgb(150, 100, 66)); c.Rect(at.X + 2, at.Y + 19, 16, 1, Rgb(190, 138, 92));
    }

    private static void PaintWeed(PixelCanvas c, Piece at, int frame)
    {
        // A ball of dry twigs: arcs round its middle, turned a quarter of a step from frame to frame
        float turn = frame * MathF.PI / 2f / WeedFrames;
        for (int arc = 0; arc < 9; arc++)
        {
            float a = turn + arc * MathF.Tau / 9f, cx = 13.5f + MathF.Cos(a) * 4.6f, cy = 13.5f + MathF.Sin(a) * 4.6f, r = 5.4f + arc % 3;
            var twig = arc % 3 == 0 ? Rgb(196, 156, 100) : arc % 3 == 1 ? Rgb(160, 118, 74) : Rgb(126, 90, 60);
            for (int s = 0; s < 40; s++)
            {
                float b = a + s / 40f * MathF.PI * 1.5f - 1.2f, x = cx + MathF.Cos(b) * r, y = cy + MathF.Sin(b) * r;
                if ((x - 13.5f) * (x - 13.5f) + (y - 13.5f) * (y - 13.5f) > 144f) continue;
                c.SetRaw(at.X + (int)x, at.Y + (int)y, twig); c.SetRaw(at.X + (int)x + 1, at.Y + (int)y, twig);
            }
        }
    }

    // A whirl of dust or snow, in greys for a tint: a funnel narrow at its foot, bands winding up it a quarter turn on from frame to
    // frame, its rim torn
    private static void PaintWhirl(PixelCanvas c, Piece at, int frame)
    {
        float phase = frame * MathF.Tau / WhirlFrames;
        for (int y = 0; y < at.H; y++)
        {
            float up = 1f - y / (float)(at.H - 1), half = 2.6f + 14.5f * MathF.Pow(up, 1.5f), middle = 19.5f + (1.2f + 2.2f * up) * MathF.Sin(y * 0.13f + phase);
            for (int x = (int)MathF.Ceiling(middle - half); x <= middle + half; x++)
            {
                if (x < 0 || x >= at.W) continue;
                float u = (x - middle) / half, band = MathF.Sin(MathF.Asin(Math.Clamp(u, -1f, 1f)) * 1.6f + y * 0.42f + 1.1f * MathF.Sin(y * 0.19f) - phase) + 0.5f * (GroundBaker.Rand01(x / 3 + frame * 40, y / 2, 1332) - 0.5f);
                // (torn at its rim and thin at its top, by blocks of two texels)
                float torn = GroundBaker.Rand01(x / 2 + frame * 40, y / 2, 1331);
                if (MathF.Abs(u) > 0.8f && torn < 0.4f || up > 0.86f && torn < (up - 0.86f) * 6f) continue;
                int tone = MathF.Abs(u) > 0.86f ? 178 : band > 0.4f ? 255 : band > -0.45f ? 228 : 198;
                c.SetRaw(at.X + x, at.Y + y, new Color(tone, tone, tone, up > 0.75f ? 176 : 224));
            }
        }
    }

    // A dark line round what a piece holds, a texel thick, inside the piece's own rectangle
    private static void Outline(PixelCanvas c, Piece at)
    {
        bool On(int x, int y) => x >= 0 && y >= 0 && x < at.W && y < at.H && c.IsOpaque(at.X + x, at.Y + y);
        var rim = new List<(int X, int Y)>();
        for (int y = 0; y < at.H; y++)
            for (int x = 0; x < at.W; x++)
                if (!On(x, y) && (On(x + 1, y) || On(x - 1, y) || On(x, y + 1) || On(x, y - 1))) rim.Add((x, y));
        foreach (var (x, y) in rim) c.SetRaw(at.X + x, at.Y + y, Ink);
    }

    private static void Shade(PixelCanvas c, Piece at, Func<float, float, float> shape)
    {
        for (int y = 0; y < at.H; y++)
            for (int x = 0; x < at.W; x++)
            {
                float d = shape((x + 0.5f - at.W / 2f) / (at.W / 2f), (y + 0.5f - at.H / 2f) / (at.H / 2f));
                if (d < 1f) c.SetRaw(at.X + x, at.Y + y, new Color(255, 255, 255, d > 0.8f ? 130 : 255));
            }
    }
}
