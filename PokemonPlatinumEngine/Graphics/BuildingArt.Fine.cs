using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a piece of a façade is, where the open world builds it as a thing of its own (style guide, "Open world", "Façades in relief").</summary>
internal enum ReliefKind
{
    Wall, Base, Post, Cornice, StoreyLine, Window, Sash, Shop, Ribbon, Arched, Slit, Attic, Shutter, FlowerBox, Sill, Balcony, WoodDoor, DoubleDoor, GlassDoor, Lantern, Lettering
}

/// <summary>A piece of a façade in texels of its canvas (x from its left, y down from its top), with the light its glass has after dark.</summary>
internal readonly record struct ReliefPiece(ReliefKind Kind, int X, int Y, int W, int H, byte Light = 255, Color Colour = default, WallKind Wall = WallKind.Plaster, bool Rich = false, string? Text = null);

/// <summary>
/// The painters as the open world has them (style guide, "Open world", "Façades in relief"): while a list is laid for
/// it, a painter that would paint a wall, a window, a door or a moulding says instead what it is and where, so the
/// façades keep the one layout they have, and <see cref="FineFacade"/> builds each piece in the round. What is only
/// painted (a sign, a plaque, a screen) still is, on a canvas with nothing behind it. And the materials at eight times
/// the field's texels, for walls and roofs one stands before. GPU-free.
/// </summary>
internal static partial class BuildingArt
{
    [ThreadStatic] private static List<ReliefPiece>? relief;

    /// <summary>What a painter paints, and the pieces it would have painted.</summary>
    public static (PixelCanvas Painted, List<ReliefPiece> Pieces) InRelief(int width, int height, Action<PixelCanvas> paint)
    {
        var pieces = new List<ReliefPiece>();
        var canvas = new PixelCanvas(width, height);
        relief = pieces;
        try { paint(canvas); }
        finally { relief = null; }
        return (canvas, pieces);
    }

    private static bool Say(ReliefKind kind, int x, int y, int w, int h, byte light = 255, Color colour = default, WallKind wall = WallKind.Plaster, bool rich = false, string? text = null)
    {
        if (relief == null) return false;
        relief.Add(new ReliefPiece(kind, x, y, w, h, light, colour, wall, rich, text));
        return true;
    }

    /// <summary>Whether a wall has a material of its own at the fine size; a painted church's fresco is one picture and stays it.</summary>
    public static bool HasFineWall(WallKind kind) => kind != WallKind.Fresco;

    /// <summary>The colour of a wall's mouldings, its corner stones and its windows' surrounds.</summary>
    public static Tone TrimOf(WallKind wall) => wall switch
    {
        WallKind.Brick => Tone.Of(226, 210, 188),
        WallKind.Stone or WallKind.OldStone => StoneAlt,
        WallKind.PaleStone => PaleStone,
        WallKind.Metal => Metal,
        WallKind.DarkPanel => DarkPanel,
        WallKind.Panel => Panel,
        WallKind.Render => RenderStone,
        WallKind.Ornate => Ornate,
        WallKind.Painted => Tone.Of(246, 242, 232),
        WallKind.Planks or WallKind.Boards or WallKind.Log => Timber,
        WallKind.DarkLog => DarkLog,
        WallKind.HalfTimber => Beam,
        WallKind.Clapboard => Tone.Of(248, 246, 240),
        _ => Tone.Of(232, 222, 202)
    };

    public static Tone FrameTone => Tone.Of(246, 243, 234);
    public static Tone DoorTone => DoorWood;
    public static Tone IronTone => Iron;
    public static Tone SteelTone => Steel;
    public static Tone GraniteTone => Granite;
    public static Tone StoneTone => Stone;
    public static Tone DadoTone => DadoBlue;
    public static Tone BeamTone => Beam;

    // ------------------------------------------------------------------ materials at the fine size

    /// <summary>A fine material's side in its own texels, and how many of the field's it covers (three metres).</summary>
    public const int FineSide = 512, FineCovers = 64;
    private const int Fine = FineSide / FineCovers;

    /// <summary>Smooth noise from 0 to 1 that repeats at the material's edge, <paramref name="cells"/> to a side.</summary>
    private static float Soft(int x, int y, int cells, uint seed, int cellsY = 0)
    {
        if (cellsY == 0) cellsY = cells;
        float fx = x * cells / (float)FineSide, fy = y * cellsY / (float)FineSide;
        int ix = (int)fx, iy = (int)fy;
        float tx = fx - ix, ty = fy - iy;
        tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
        float N(int a, int b) => (Core.SplitMix.Mix(seed, (uint)(a % cells), (uint)(b % cellsY)) & 0xFFFF) / 65535f;
        float top = N(ix, iy) * (1 - tx) + N(ix + 1, iy) * tx, low = N(ix, iy + 1) * (1 - tx) + N(ix + 1, iy + 1) * tx;
        return top * (1 - ty) + low * ty;
    }

    private static float Chance(int a, int b, uint seed) => (Core.SplitMix.Mix(seed, (uint)a, (uint)b) & 0xFFFF) / 65535f;

    private static Color Lit(Color c, float f) => new((byte)Math.Clamp(c.R * f, 0, 255), (byte)Math.Clamp(c.G * f, 0, 255), (byte)Math.Clamp(c.B * f, 0, 255), (byte)255);

    private static float Edge(float at, float width) => Math.Clamp(at / width, 0f, 1f);

    /// <summary>
    /// A wall's material: <see cref="FineSide"/> square, repeating, its foot at the bottom, so its courses are where the
    /// field's are (bricks eight texels by four, blocks sixteen by eight). Each brick, block and board has a shade, a lit
    /// upper edge and a shaded lower one of its own, and its joints lie deeper.
    /// </summary>
    public static PixelCanvas FineWall(WallKind kind, Color? tint)
    {
        var c = new PixelCanvas(FineSide, FineSide);
        Parallel.For(0, FineSide, y =>
        {
            int up = FineSide - 1 - y;
            for (int x = 0; x < FineSide; x++) c.SetRaw(x, y, FineTexel(kind, tint, x, up));
        });
        return c;
    }

    private static Color FineTexel(WallKind kind, Color? tint, int x, int up)
    {
        float grain = Soft(x, up, 128, 11) * 0.6f + Soft(x, up, 256, 12) * 0.4f, blotch = Soft(x, up, 6, 13) * 0.6f + Soft(x, up, 17, 14) * 0.4f;
        switch (kind)
        {
            case WallKind.Brick:
            {
                int row = up / (4 * Fine), r = up % (4 * Fine), along = (x + row % 2 * 4 * Fine) % FineSide, brick = along / (8 * Fine), b = along % (8 * Fine);
                // A joint three texels wide, the brick's rim rounded into it
                float inside = MathF.Min(MathF.Min(r - 3, 4 * Fine - 1 - r), MathF.Min(b - 1.5f, 8 * Fine - 1.5f - b)) + (grain - 0.5f) * 2.4f;
                if (inside < 0f) return Lit(new Color(206, 190, 170, 255), 0.72f + 0.2f * grain + 0.08f * MathF.Min(1f, r / 3f));
                float own = Chance(brick, row, 21), hue = Chance(brick, row, 22);
                var body = PixelCanvas.Mix(Brick.Base, hue < 0.5f ? new Color(158, 78, 62, 255) : new Color(212, 138, 104, 255), hue < 0.5f ? 0.75f * (1f - hue * 2f) : (hue - 0.5f) * 1.1f);
                float light = 0.95f + 0.18f * own + 0.14f * (grain - 0.5f) * 2f + (r > 4 * Fine - 5 ? 0.12f : r < 7 ? -0.14f : 0f) * (1f - Edge(inside - 1f, 6f) * 0.3f);
                return Lit(body, light * (0.8f + 0.2f * Edge(inside, 3f)));
            }
            case WallKind.Stone or WallKind.OldStone or WallKind.PaleStone or WallKind.Ornate:
            {
                var (main, alt) = kind switch { WallKind.OldStone => (OldStone, OldStoneAlt), WallKind.PaleStone => (PaleStone, PaleStoneAlt), WallKind.Ornate => (Ornate, Ornate), _ => (Ashlar, AshlarAlt) };
                int row = up / (8 * Fine), r = up % (8 * Fine), along = (x + row % 2 * 8 * Fine) % FineSide, block = along / (16 * Fine), b = along % (16 * Fine);
                bool rough = kind is WallKind.Stone or WallKind.OldStone;
                float wander = rough ? (Soft(x, up, 40, 23) - 0.5f) * 7f : (grain - 0.5f) * 1.5f;
                float inside = MathF.Min(MathF.Min(r, 8 * Fine - 1 - r), MathF.Min(b, 16 * Fine - 1 - b)) - 2f + wander;
                if (inside < 0f) return Lit(main.Dark, 0.80f + 0.2f * grain);
                float own = Chance(block, row, 24);
                var body = own < 0.3f ? PixelCanvas.Mix(main.Base, alt.Base, 0.6f) : main.Base;
                float bevel = Edge(inside, rough ? 9f : 5f);
                float light = 1.02f + 0.09f * (own - 0.5f) * 2f * (kind == WallKind.Ornate ? 0.3f : 1f) + (grain - 0.5f) * (rough ? 0.24f : 0.12f) + (blotch - 0.5f) * 0.12f
                    + (1f - bevel) * (r > 4 * Fine ? 0.16f : -0.20f);
                if (rough && Soft(x, up, 90, 25) > 0.82f) light -= 0.10f;
                return Lit(body, light);
            }
            case WallKind.Planks or WallKind.Boards or WallKind.Clapboard:
            {
                var t = kind == WallKind.Planks ? Planks : kind == WallKind.Boards ? Boards : Clapboard;
                int row = up / (8 * Fine), r = up % (8 * Fine), from = (int)(Chance(row, 3, 31) * FineSide), along = (x + from) % FineSide, board = along / 256, b = along % 256;
                float fibre = Soft((x + row * 91) % FineSide, up, 9, 32, 128) * 0.65f + Soft((x + row * 57) % FineSide, up, 24, 33, 256) * 0.35f;
                float own = Chance(board, row, 34);
                // Each board laps the one below: its foot stands out and throws a shade on it
                float light = 0.90f + 0.12f * own + (fibre - 0.5f) * (kind == WallKind.Clapboard ? 0.10f : 0.34f) + 0.07f * r / (8f * Fine);
                if (r < 3) light *= 0.50f; else if (r < 6) light *= 1.12f; else if (r > 8 * Fine - 9) light *= 0.74f + 0.03f * (8 * Fine - r);
                if (b < 2) light *= 0.55f; else if (b < 4) light *= 1.08f;
                int nail = Math.Min(b, 256 - b);
                if (nail is > 9 and < 14 && r is > 12 and < 17 or > 9 and < 14 && nail < 14 && r is > 44 and < 49) light *= 0.62f;
                return Lit(t.Base, light);
            }
            case WallKind.Log or WallKind.DarkLog:
            {
                var t = kind == WallKind.Log ? Log : DarkLog;
                int row = up / (8 * Fine), r = up % (8 * Fine);
                float around = (r + 0.5f) / (8f * Fine) * 2f - 1f, round = MathF.Sqrt(MathF.Max(0f, 1f - around * around));
                float fibre = Soft((x + row * 131) % FineSide, up, 7, 35, 128) * 0.7f + Soft(x, up, 30, 36, 256) * 0.3f;
                float light = 0.46f + 0.52f * round + 0.20f * MathF.Max(0f, around) * round + (fibre - 0.5f) * 0.30f;
                if (MathF.Abs(around) > 0.93f) light *= 0.55f;
                return Lit(t.Base, light * (0.94f + 0.12f * Chance(row, 1, 37)));
            }
            case WallKind.Panel or WallKind.DarkPanel:
            {
                var t = kind == WallKind.Panel ? Panel : DarkPanel;
                int r = up % (16 * Fine), b = x % (32 * Fine);
                float inside = MathF.Min(MathF.Min(r, 16 * Fine - 1 - r), MathF.Min(b, 32 * Fine - 1 - b));
                if (inside < 2.5f) return Lit(t.Dark, 0.72f);
                float light = 0.97f + (blotch - 0.5f) * 0.06f + (grain - 0.5f) * 0.03f + (inside < 5f ? (r > 8 * Fine ? 0.09f : -0.10f) : 0f);
                return Lit(t.Base, light);
            }
            case WallKind.Metal:
            {
                float wave = MathF.Sin(x * MathF.Tau / (4f * Fine));
                return Lit(Metal.Base, 0.95f + wave * 0.15f + (blotch - 0.5f) * 0.12f + (grain - 0.5f) * 0.05f);
            }
            default:
            {
                // Plaster in its colour: floated by hand, a little uneven, weathered in patches, with a crack here and there
                var body = kind switch
                {
                    WallKind.Stucco => Stucco.Base, WallKind.Painted => tint ?? PaintedTints[0], WallKind.Render => Render.Base,
                    WallKind.Whitewash => Whitewash.Base, WallKind.HalfTimber => BeamPlaster, _ => Plaster.Base
                };
                float sweep = Soft((x + (int)(18f * MathF.Sin(up * MathF.Tau / 256f)) + FineSide) % FineSide, up, 10, 41, 40);
                float light = 1.06f + (sweep - 0.5f) * 0.075f + (blotch - 0.5f) * 0.07f + (grain - 0.5f) * 0.07f;
                float crack = MathF.Abs(Soft(x, up, 5, 42) - 0.5f + (Soft(x, up, 38, 43) - 0.5f) * 0.10f);
                if (crack < 0.0035f && Soft(x, up, 4, 44) > 0.62f) light *= 0.86f;
                return Lit(body, light);
            }
        }
    }

    /// <summary>
    /// A roof's tiles at the fine size, in the rows of the field's (<see cref="RoofTiles"/>, eight texels each, half a tile
    /// out of step): round-backed clay with a rounded foot, each a shade of its own, in the shade of the row over it. Snow,
    /// sheet metal, shingles and reed are the field's own sheet made fine by a grain.
    /// </summary>
    public static PixelCanvas FineRoof(Color colour)
    {
        var c = new PixelCanvas(FineSide, FineSide);
        bool tiled = !colour.Equals(SnowRoof) && !colour.Equals(MetalRoof) && !colour.Equals(ShingleRoof) && !colour.Equals(ReedRoof);
        var sheet = tiled ? null : RoofTiles(colour);
        const int side = 8 * Fine;
        Parallel.For(0, FineSide, y =>
        {
            for (int x = 0; x < FineSide; x++)
            {
                float grain = Soft(x, y, 128, 51) * 0.6f + Soft(x, y, 256, 52) * 0.4f, blotch = Soft(x, y, 5, 53) * 0.55f + Soft(x, y, 19, 54) * 0.45f;
                if (sheet != null)
                {
                    c.SetRaw(x, y, Lit(sheet.Get(x / Fine, y / Fine), 0.93f + 0.14f * grain));
                    continue;
                }
                // A row's tiles hang over the next: from the top, y runs down the slope and a tile's round foot is at its end
                int row = y / side, r = y % side;
                (float Light, bool Hit) Tile(int rowOf, float down)
                {
                    int along = (x + (rowOf & 1) * side / 2) % FineSide, tile = along / side;
                    float a = (along % side + 0.5f) / side * 2f - 1f;
                    float foot = side * (0.86f + 0.22f * MathF.Sqrt(MathF.Max(0f, 1f - a * a))) + (Chance(tile, rowOf, 55) - 0.5f) * 5f;
                    if (down > foot || MathF.Abs(a) > 0.975f) return (0f, false);
                    float back = MathF.Sqrt(MathF.Max(0f, 1f - a * a * 0.85f)), own = Chance(tile, rowOf, 56);
                    float light = 0.60f + 0.36f * back - 0.10f * a + 0.22f * (own - 0.5f);
                    if (foot - down < 5f) light *= 1.14f - 0.05f * (foot - down);                   // the lit lip
                    return (light, true);
                }
                var (over, hit) = Tile((row + 7) % 8, r + side);
                float shade = 1f;
                if (!hit)
                {
                    var (own, here) = Tile(row, r);
                    over = here ? own : 0.36f;
                    // Just under the row above lies its shade
                    var (_, above) = Tile((row + 7) % 8, r + side - 11);
                    if (above) shade = 0.62f;
                }
                float light = over * shade + (grain - 0.5f) * 0.12f + (blotch - 0.5f) * 0.16f;
                var body = blotch > 0.66f ? PixelCanvas.Mix(colour, new Color(126, 128, 96, 255), (blotch - 0.66f) * 0.9f) : colour;
                c.SetRaw(x, y, Lit(body, light * 1.08f));
            }
        });
        return c;
    }

    /// <summary>
    /// A pane as one stands before it: the sky and a line of far roofs on the glass over a dim room, curtains drawn back
    /// where a home has them, all marked with its light after dark. <paramref name="w"/> and <paramref name="h"/> are its own texels.
    /// </summary>
    public static PixelCanvas FineGlass(int w, int h, byte light, bool curtains, int seed)
    {
        var c = new PixelCanvas(w, h);
        bool shut = light == 255;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float u = x / (float)w, v = y / (float)h;
                float cloud = Soft((x * 3 + seed * 97) % FineSide, (y * 4 + seed * 31) % FineSide, 7, 61) * 0.6f + Soft((x * 3 + seed * 53) % FineSide, y * 4 % FineSide, 19, 62) * 0.4f;
                var sky = PixelCanvas.Mix(new Color(122, 184, 232, 255), new Color(226, 240, 250, 255), Math.Clamp((cloud - 0.42f) * 2.6f, 0f, 1f));
                var room = PixelCanvas.Mix(new Color(44, 54, 68, 255), new Color(74, 82, 92, 255), 1f - v);
                float skyline = 0.70f + 0.035f * MathF.Sin(u * 5f + seed) + 0.015f * MathF.Sin(u * 17f + seed * 2f);
                float seen = v < skyline ? 0.94f - 0.22f * v : 0.46f;
                var col = PixelCanvas.Mix(room, sky, shut ? seen * 0.7f : seen);
                float slant = u * 0.9f + v * 0.55f;
                if (slant is > 0.34f and < 0.46f or > 0.52f and < 0.56f) col = PixelCanvas.Mix(col, Color.White, 0.20f);
                if (curtains)
                {
                    float edge = 0.25f + 0.05f * MathF.Sin(v * 5f) - 0.09f * MathF.Max(0f, v - 0.45f), side = MathF.Min(u, 1f - u);
                    if (side < edge)
                    {
                        float fold = 0.84f + 0.16f * MathF.Sin(side * 74f);
                        col = PixelCanvas.Mix(Lit(new Color(240, 230, 208, 255), fold), col, 0.22f);
                    }
                }
                // The frame's shade along the top and the left
                float under = MathF.Min(Edge(y, h * 0.10f), Edge(x, w * 0.08f));
                col = Lit(col, (0.72f + 0.28f * under) * 1.14f);
                c.SetRaw(x, y, new Color(col.R, col.G, col.B, light));
            }
        return c;
    }

    /// <summary>A leaf of a door in wood, four texels to the field's one: a light of glass over sunken panels.</summary>
    public static PixelCanvas FineLeaf(int w, int h, byte light, Tone wood)
    {
        var c = new PixelCanvas(w, h);
        var glass = FineGlass(w, h / 3, light, false, 3);
        float rail = w * 0.13f;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float fibre = Soft(x * 5 % FineSide, y * 2 % FineSide, 128, 71, 7) - 0.5f;
                float l = 0.96f + fibre * 0.26f;
                float u = MathF.Min(x, w - 1 - x);
                // Three fields: the glass, and two panels under it
                float a = h * 0.07f, b = h * 0.34f, d = h * 0.41f, e = h * 0.64f, f = h * 0.70f, g = h * 0.94f;
                float In(float top, float low) => MathF.Min(u - rail, MathF.Min(y - top, low - y));
                float light1 = In(a, b), p1 = In(d, e), p2 = In(f, g);
                if (light1 >= 0f)
                {
                    bool bar = MathF.Abs(x - w / 2f) < w * 0.022f || MathF.Abs(y - (a + b) / 2f) < w * 0.022f;
                    if (light1 < 2f || bar) { c.SetRaw(x, y, Lit(wood.Base, light1 < 2f ? 0.55f : 0.9f)); continue; }
                    c.SetRaw(x, y, glass.Get(x, Math.Min(glass.Height - 1, (int)((y - a) / (b - a) * glass.Height))));
                    continue;
                }
                float p = MathF.Max(p1, p2);
                if (p >= 0f)
                {
                    float top = p1 >= 0f ? y - d : y - f, left = x - rail;
                    bool dark = MathF.Min(top, left) <= MathF.Min(p1 >= 0f ? e - y : g - y, w - rail - x);
                    if (p < 4f) l *= dark ? 0.62f : 1.22f; else if (p < 9f) l *= dark ? 0.86f : 1.06f;
                }
                if (u < 2f) l *= 0.7f;
                c.SetRaw(x, y, Lit(wood.Base, l));
            }
        return c;
    }

    /// <summary>A louvred shutter's leaf, four texels to the field's one.</summary>
    public static PixelCanvas FineShutter(int w, int h, Color colour)
    {
        var c = new PixelCanvas(w, h);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float u = MathF.Min(x, w - 1 - x), v = MathF.Min(y, h - 1 - y), l = 1f;
                bool rail = u < w * 0.16f || v < h * 0.05f || MathF.Abs(y - h * 0.5f) < h * 0.025f;
                if (rail) l = u < 1f || v < 1f ? 0.75f : 1.04f;
                else { float slat = y % 7 / 7f; l = 0.62f + 0.55f * slat; if (u < w * 0.16f + 1.5f) l *= 0.7f; }
                c.SetRaw(x, y, Lit(colour, l * (0.96f + 0.08f * Soft(x * 9 % FineSide, y * 3 % FineSide, 128, 81))));
            }
        return c;
    }

    /// <summary>An awning's cloth in stripes, its colour and white.</summary>
    public static PixelCanvas FineAwning(int w, int h, Color colour)
    {
        var c = new PixelCanvas(w, h);
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                bool white = x / 12 % 2 == 1;
                float hang = y > h - 9 ? 0.86f : 1f, scallop = MathF.Abs(x % 12 - 5.5f) / 6f;
                if (y > h - 1 - 5f * scallop * scallop * 1.2f) { c.SetRaw(x, y, new Color(0, 0, 0, 0)); continue; }
                c.SetRaw(x, y, Lit(white ? new Color(246, 242, 232, 255) : colour, hang * (0.95f + 0.06f * MathF.Sin(x * 0.52f))));
            }
        return c;
    }
}
