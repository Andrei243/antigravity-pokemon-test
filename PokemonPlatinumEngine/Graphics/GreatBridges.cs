using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Unova's great bridges (style guide, "Livelier land", "Great bridges"): the road on their decks, the towers and cables that
/// stand along their north side, and the steel arches under them, in place of the boards every other bridge is laid with. Only
/// the picture, by the map's name; where one walks on them is the map's. What is painted is GPU-free.
/// </summary>
internal static class GreatBridges
{
    internal enum Look { Drawbridge, Marvelous, Tubeline }

    private const int T = GroundBaker.ArtTile;

    /// <summary>How many tiles stand between two towers, and as many texels.</summary>
    public const int Span = 16;
    private const int SpanTexels = Span * T;

    /// <summary>How tall the towers and the cables' panels are, in texels.</summary>
    public const int TowerHeight = 176;

    /// <summary>What a great bridge is, by its map's name; null for every other map.</summary>
    public static Look? Of(Map map) => map.Name switch
    {
        "DriftveilDrawbridge" => Look.Drawbridge,
        "MarvelousBridge" => Look.Marvelous,
        "TubelineBridge" => Look.Tubeline,
        _ => null
    };

    /// <summary>A bridge's deck: whether it runs east and west, and the first and the last of its rows (or columns) across.</summary>
    internal readonly record struct Deck(bool EastWest, int First, int Last)
    {
        public int Width => Last - First + 1;
    }

    private static readonly ConditionalWeakTable<Map, Deck?[]> Decks = new();

    private static bool IsDeck(Map map, int x, int y) => map.InBounds(x, y) && map.GetGroundTile(x, y) == TileType.Planks;

    /// <summary>
    /// The deck of a great bridge: the rows (or the columns) most of whose tiles, along the longer way of the map, are boards.
    /// </summary>
    public static Deck DeckOf(Map map)
    {
        var held = Decks.GetValue(map, static _ => new Deck?[1]);
        lock (held)
        {
            if (held[0] is { } known) return known;
            bool eastWest = map.Width > map.Height;
            int along = eastWest ? map.Width : map.Height, across = eastWest ? map.Height : map.Width, first = -1, last = -1;
            for (int a = 0; a < across; a++)
            {
                int boards = 0;
                for (int l = 0; l < along; l++) if (eastWest ? IsDeck(map, l, a) : IsDeck(map, a, l)) boards++;
                if (boards * 3 < along) continue;
                if (first < 0) first = a;
                last = a;
            }
            var deck = new Deck(eastWest, Math.Max(0, first), Math.Max(0, last));
            held[0] = deck;
            return deck;
        }
    }

    // ------------------------------------------------------------------ the road

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Color Asphalt = Rgb(104, 108, 122), AsphaltWorn = Rgb(110, 114, 128), AsphaltDark = Rgb(98, 102, 116), Line = Rgb(226, 226, 222), LineYellow = Rgb(232, 186, 84);
    private static readonly Color Tread = Rgb(160, 168, 182), TreadLight = Rgb(184, 192, 204), TreadDark = Rgb(126, 134, 150);
    private static readonly Color Pale = Rgb(184, 191, 206), PaleAlt = Rgb(174, 182, 199), PaleJoint = Rgb(146, 156, 178), PaleLight = Rgb(204, 210, 222);
    private static readonly Color Grate = Rgb(120, 128, 142), GrateDark = Rgb(84, 92, 108), GrateLight = Rgb(146, 154, 168);
    private static readonly Color Rail = Rgb(196, 202, 212), Sleeper = Rgb(92, 78, 70), Ballast = Rgb(128, 122, 122), BallastDark = Rgb(108, 102, 104), Hazard = Rgb(240, 196, 72), HazardDark = Rgb(58, 56, 62);

    /// <summary>The steel a bridge is built of.</summary>
    internal static Tone SteelOf(Look look) => look switch
    {
        Look.Drawbridge => Tone.Of(new Color(196, 80, 62, 255)),
        Look.Marvelous => Tone.Of(new Color(206, 214, 228, 255)),
        _ => Tone.Of(new Color(112, 128, 152, 255))
    };

    /// <summary>Paints a tile of a great bridge's deck, at <paramref name="ox"/>, <paramref name="oy"/> of a canvas.</summary>
    public static void PaintDeck(PixelCanvas c, int ox, int oy, Map map, int tx, int ty)
    {
        if (Of(map) is not { } look) return;
        var deck = DeckOf(map);
        int wide = deck.Width * T;
        for (int y = 0; y < T; y++)
            for (int x = 0; x < T; x++)
            {
                int along = deck.EastWest ? tx * T + x : ty * T + y, across = deck.EastWest ? (ty - deck.First) * T + y : (tx - deck.First) * T + x;
                c.SetRaw(ox + x, oy + y, DeckAt(look, along, Math.Clamp(across, 0, wide - 1), wide));
            }
    }

    /// <summary>The colour of a great bridge's deck: so many texels along it, and so many from its first edge of <paramref name="wide"/>.</summary>
    internal static Color DeckAt(Look look, int along, int across, int wide)
    {
        int edge = Math.Min(across, wide - 1 - across);
        bool near = across < wide / 2;
        var steel = SteelOf(look);
        int spanAt = ((along % SpanTexels) + SpanTexels) % SpanTexels;
        // The girder along each edge, riveted
        const int girder = 14;
        if (edge < girder)
        {
            if (edge == 0) return steel.Deep;
            if (edge == girder - 1) return steel.Dark;
            if (edge == (near ? 1 : girder - 2)) return steel.Light;
            if (look == Look.Marvelous && edge is 6 or 7) return along % 32 < 24 ? new Color((byte)126, (byte)214, (byte)255, ArtSheet.PublicLight) : steel.Dark;
            if (along % 8 == 3 && edge is 4 or 10) return steel.Dark;
            if (along % 64 == 0) return steel.Dark;
            return steel.Base;
        }
        // A toothed joint across the whole road, half way between two towers
        if (look != Look.Tubeline && spanAt is >= SpanTexels / 2 - 3 and < SpanTexels / 2 + 3)
        {
            int at = spanAt - SpanTexels / 2 + 3;
            if (at is 0 or 5) return TreadDark;
            return across / 3 % 2 == 0 == at < 3 ? TreadLight : Rgb(70, 74, 88);
        }
        float worn = SoftCanvas.Noise(along / 60f, across / 24f, 2301);
        switch (look)
        {
            case Look.Drawbridge:
            {
                // A footway of tread plate on each side, a kerb, and the road between them
                const int foot = girder + 30;
                if (edge < foot)
                {
                    if (edge >= foot - 3) return edge == foot - 3 ? TreadLight : TreadDark;
                    if (along % 48 == 0 || edge == girder) return TreadDark;
                    int u = (along + edge) % 8, v = (along - edge + 4096) % 8;
                    return u < 1 && v is > 1 and < 6 || v < 1 && u is > 1 and < 6 ? TreadLight : Tread;
                }
                int road = across - foot, roadWide = wide - foot * 2, mid = Math.Abs(road * 2 - roadWide + 1);
                if (road is 3 or 4 || roadWide - 1 - road is 3 or 4) return LineYellow;
                if (mid <= 4 && along % 40 < 22) return Line;
                return worn > 0.66f ? AsphaltWorn : worn < 0.26f ? AsphaltDark : Asphalt;
            }
            case Look.Marvelous:
            {
                // Pale slabs two tiles long, and down the middle the dark channel its trains once ran in, lit
                int mid = Math.Abs(across * 2 - wide + 1);
                if (mid < 30) return mid is > 18 and < 24 ? along % 24 < 18 ? new Color((byte)126, (byte)214, (byte)255, ArtSheet.PublicLight) : Rgb(74, 88, 116) : mid >= 27 ? PaleJoint : mid < 6 && along % 16 < 8 ? Rgb(92, 106, 136) : Rgb(74, 88, 116);
                int row = (across - girder) / 40;
                int slab = (along + row * 32) / 64, inSlab = (along + row * 32) % 64, down = (across - girder) % 40;
                if (inSlab == 0 || down == 0) return PaleJoint;
                if (inSlab == 1 || down == 1) return PaleLight;
                return GroundBaker.Rand01(slab, row, 2302) < 0.35f ? PaleAlt : Pale;
            }
            default:
            {
                // A track on each side, behind a line of yellow, and gratings between them
                int track = edge - girder;
                if (track < 72)
                {
                    if (track is >= 14 and < 18 or >= 54 and < 58) return track is 14 or 54 ? PaleLight : track is 17 or 57 ? TreadDark : Rail;
                    if (track is > 6 and < 66 && along % 20 < 8) return along % 20 == 0 ? Rgb(112, 96, 84) : Sleeper;
                    return SoftCanvas.Noise(along / 3f, across / 3f, 2303) > 0.6f ? BallastDark : Ballast;
                }
                if (track < 82) return (along + track) % 16 < 8 ? Hazard : HazardDark;
                if (track == 82) return TreadDark;
                int plate = along % 96;
                if (plate < 2 || (across - wide / 2 + 960) % 64 < 1) return GrateDark;
                if (plate is > 6 and < 90 && (across - wide / 2 + 960) % 64 is > 5 and < 60) return along % 6 < 2 ? GrateDark : along % 6 == 2 ? GrateLight : Grate;
                return Tread;
            }
        }
    }

    // ------------------------------------------------------------------ what stands along it

    /// <summary>How high the cable hangs over the deck's edge so many texels from a tower, along a span.</summary>
    internal static int CableAt(int along)
    {
        float u = along / (float)SpanTexels * 2f - 1f;
        return 26 + (int)MathF.Round((TowerHeight - 44) * u * u);
    }

    /// <summary>
    /// The north side's panel over one tile of a span: the cable and its hangers, a railing at the foot, and at a span's two
    /// ends half a tower. 32 by <see cref="TowerHeight"/>, clear where nothing is.
    /// </summary>
    internal static void PaintSpan(PixelCanvas c, Look look, int tile)
    {
        var s = SteelOf(look);
        var cable = look == Look.Marvelous ? Tone.Of(new Color(150, 170, 200, 255)) : Tone.Of(new Color(120, 60, 58, 255));
        int bottom = TowerHeight - 1;
        void Put(int x, int up, Color color) { if (x is >= 0 and < T && up >= 0 && up <= bottom) c.SetRaw(x, bottom - up, color); }
        for (int x = 0; x < T; x++)
        {
            int along = tile * T + x, h = CableAt(along);
            // The hangers first, then the cable over them (no thinner where it is steep)
            if (along % 16 == 8) for (int up = 9; up < h; up++) Put(x, up, cable.Base);
            int next = CableAt(Math.Min(SpanTexels - 1, along + 1)), low = Math.Min(h, next), high = Math.Max(h, next);
            for (int up = low - 1; up <= high + 1; up++) Put(x, up, up == high + 1 ? cable.Light : up == low - 1 ? cable.Dark : cable.Base);
            // A string of lamps on it, one to a hanger
            if (along % 32 is 7 or 8 or 9) for (int up = h + 2; up < h + 5; up++) Put(x, up, new Color((byte)255, (byte)232, (byte)176, ArtSheet.PublicLight)); 
            // The railing
            for (int up = 0; up < 11; up++)
                if (up is 10 or 9 || up == 5 || along % 16 is 0 or 1) Put(x, up, up == 10 ? s.Light : along % 16 == 1 && up < 9 ? s.Dark : s.Base);
        }
        // A tower: two legs with braces between them, a cap, and a lamp on it
        int from = tile == 0 ? 0 : tile == Span - 1 ? T : int.MinValue;
        if (from == int.MinValue) return;
        for (int x = 0; x < T; x++)
        {
            int off = tile == 0 ? x : x - T, out4 = off < 0 ? -off - 1 : off;   // texels from the tower's middle
            for (int up = 0; up < TowerHeight; up++)
            {
                if (look == Look.Marvelous)
                {
                    // One slender pylon, narrower toward its top, with a line of light up its face
                    int half = 11 - up * 6 / TowerHeight;
                    if (out4 >= half) continue;
                    Put(x, up, out4 < 2 && up is > 14 and < 166 && up % 20 < 15 ? new Color((byte)126, (byte)214, (byte)255, ArtSheet.PublicLight) : out4 == half - 1 ? off < 0 ? s.Light : s.Dark : up % 40 == 0 ? s.Dark : s.Base);
                    continue;
                }
                bool leg = out4 is >= 9 and < 16, cap = up >= TowerHeight - 12 && out4 < 18;
                int cell = up % 34;
                bool brace = out4 < 9 && (cell < 4 || Math.Abs(cell - 4 - (off < 0 ? 9 + off : 9 + off) * 30 / 18) < 2 || Math.Abs(33 - cell - (9 + off) * 30 / 18) < 2) && up < TowerHeight - 12;
                if (cap) Put(x, up, up == TowerHeight - 1 ? s.Light : up == TowerHeight - 12 ? s.Deep : up >= TowerHeight - 8 && out4 < 3 ? new Color((byte)255, (byte)92, (byte)72, ArtSheet.PublicLight) : s.Base);
                else if (leg) Put(x, up, out4 == (off < 0 ? 15 : 9) ? s.Light : out4 == (off < 0 ? 9 : 15) ? s.Dark : up % 12 == 5 && out4 == 12 ? s.Dark : s.Base);
                else if (brace) Put(x, up, cell == 3 ? s.Light : cell == 0 ? s.Deep : s.Dark);
            }
        }
    }

    /// <summary>How far under the deck the arch lies so many texels along a span, in texels.</summary>
    internal static int ArchAt(int along, int drop)
    {
        float u = along / (float)SpanTexels * 2f - 1f;
        return 22 + (int)MathF.Round((drop - 34) * u * u);
    }

    /// <summary>
    /// The south side's panel under one tile of a span: the girder's face, the arch under it with the posts it carries the road
    /// on, and at a span's two ends half a pier down to the water. 32 by <paramref name="drop"/>, clear where nothing is.
    /// </summary>
    internal static void PaintArch(PixelCanvas c, Look look, int tile, int drop)
    {
        var s = SteelOf(look);
        Tone stone = Tone.Of(new Color(150, 148, 160, 255));
        for (int x = 0; x < T; x++)
        {
            int along = tile * T + x, arch = ArchAt(along, drop), next = ArchAt(Math.Min(SpanTexels - 1, along + 1), drop);
            for (int y = 0; y < 14; y++) c.SetRaw(x, y, y == 0 ? s.Light : y >= 12 ? s.Deep : along % 8 == 3 && y is 3 or 9 ? s.Dark : along % 64 == 0 ? s.Dark : s.Base);
            // The posts and the braces between the road and the arch
            int post = along % 32;
            for (int y = 14; y < arch; y++)
            {
                if (post is 15 or 16 or 17) c.SetRaw(x, y, post == 15 ? s.Base : s.Dark);
                else if (arch > 34 && Math.Abs((y - 14) * 32 - (along / 32 % 2 == 0 ? post : 31 - post) * (arch - 14)) < 40) c.SetRaw(x, y, s.Deep);
            }
            int low = Math.Min(arch, next), high = Math.Max(arch, next) + 8;
            for (int y = low; y <= high && y < drop; y++) c.SetRaw(x, y, y <= low + 1 ? s.Light : y >= high - 2 ? s.Deep : s.Base);
            // The pier
            int out4 = tile == 0 ? x : tile == Span - 1 ? T - 1 - x : 99;
            if (out4 >= 24) continue;
            for (int y = 14; y < drop; y++)
            {
                int half = 17 + (y - 14) * 6 / drop;
                if (y < 24) half = 22;
                if (out4 >= half) continue;
                int course = (y - 14) / 12, joint = (along + (course % 2) * 12) % 24;
                c.SetRaw(x, y, y is 14 or 15 ? stone.Light : y == 23 ? stone.Deep : (y - 14) % 12 == 11 || joint == 0 ? stone.Dark : tile == Span - 1 && out4 == half - 1 ? stone.Light : tile == 0 && out4 >= half - 3 ? stone.Dark : stone.Base);
            }
        }
    }

    /// <summary>The truss along a side of a bridge that runs north and south, a panel to a tile, seen end on: a low wall of steel.</summary>
    private const int TrussHeight = 22;

    /// <summary>Builds what stands along a great bridge on a stretch of its map: the panels of its two sides.</summary>
    public static void Add(KitBuilder kit, Map map, TileWindow within)
    {
        if (Of(map) is not { } look) return;
        var deck = DeckOf(map);
        if (!deck.EastWest)
        {
            var steel = SteelOf(look);
            for (int y = Math.Max(0, within.Y); y < Math.Min(map.Height, within.Bottom); y++)
                foreach (int x in new[] { deck.First, deck.Last })
                {
                    if (x < within.X || x >= within.Right || !IsDeck(map, x, y)) continue;
                    kit.Origin = new Vector3(x, LevelOf(map, x, y), y);
                    float at = x == deck.First ? 1 : 25;
                    kit.Block("great.chord", steel, at, at + 6, 0, 32, TrussHeight - 5, TrussHeight);
                    kit.Block("great.post", steel, at + 1, at + 5, 2, 7, 0, TrussHeight - 5);
                    kit.Block("great.brace", steel, at + 2, at + 4, 7, 32, 7, 10);
                    if (y % 8 != 0) continue;
                    // A lamp on a mast at every eighth tile
                    kit.Block("great.mast", steel, at + 1, at + 5, 12, 16, TrussHeight, TrussHeight + 40);
                    kit.Sprite(kit.Face("great.lamp", 13, 7, PaintLamp), at + 3, 16.5f, TrussHeight + 38);
                }
            return;
        }
        for (int x = Math.Max(0, within.X); x < Math.Min(map.Width, within.Right); x++)
        {
            int tile = ((x + Span / 2) % Span + Span) % Span;
            if (deck.First >= within.Y && deck.First < within.Bottom && IsDeck(map, x, deck.First))
            {
                kit.Origin = new Vector3(x, LevelOf(map, x, deck.First), deck.First);
                kit.Card(0, T, 7f, 0, TowerHeight, kit.Face($"great.span.{look}.{tile}", T, TowerHeight, c => PaintSpan(c, look, tile)));
            }
            if (deck.Last >= within.Y && deck.Last < within.Bottom && IsDeck(map, x, deck.Last))
            {
                float level = LevelOf(map, x, deck.Last), sea = Relief.At(map, x + 0.5f, deck.Last + 1.5f);
                int drop = (int)MathF.Round((level - sea) * T);
                if (drop < 48) continue;
                kit.Origin = new Vector3(x, level, deck.Last);
                kit.Card(0, T, 32.5f, -drop, 0, kit.Face($"great.arch.{look}.{tile}.{drop}", T, drop, c => PaintArch(c, look, tile, drop)));
            }
        }
    }

    private static void PaintLamp(PixelCanvas c)
    {
        c.Rect(1, 0, 11, 3, Rgb(92, 104, 126));
        c.HLine(1, 0, 11, Rgb(150, 162, 184));
        c.Rect(2, 3, 9, 3, Rgb(255, 232, 170));
        Pix.Lit(c, 2, 3, 9, 3, ArtSheet.PublicLight);
    }

    private static float LevelOf(Map map, int x, int y) => Relief.Deck(map, x, y) ?? Relief.At(map, x + 0.5f, y + 0.5f);
}
