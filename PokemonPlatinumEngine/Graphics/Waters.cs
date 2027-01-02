using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.CompilerServices;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a body of water is (style guide, "Livelier land", "Seas, lakes and beaches"). The water's program has a row of colours for each, in this order.</summary>
internal enum WaterKind : byte
{
    /// <summary>As the field's water always was: a room's pool, a cave's lake, a hand-made map.</summary>
    Plain,
    Sea,
    /// <summary>A warm sea: Hoenn's, Alola's and the Sevii Islands'.</summary>
    Tropic,
    /// <summary>A lake, a pond, a river away from its mouth.</summary>
    Fresh,
    /// <summary>A lake in snow country.</summary>
    Cold,
    Marsh,
    /// <summary>The sea under the Distortion World's islands.</summary>
    Abyss
}

/// <summary>
/// What the grid regions' water is and what lies under it (style guide, "Livelier land", "Seas, lakes and beaches"): which
/// kind each tile of it is and how far off the shore, worked out once a map, and the weed, coral and stones of its bed, laid
/// texel by texel from the place alone, so that a chunk draws what its neighbour does. Only the picture: what is swum, what
/// is caught and what a current carries are the map's. GPU-free.
/// </summary>
internal static class Waters
{
    private const int T = GroundBaker.ArtTile;

    /// <summary>How far off the shore is still told apart, in tiles.</summary>
    public const int MostOff = 12;

    // The sea is water this far from every shore, in a body this large or one that runs off the map, and whatever lies
    // within so many tiles of that by water: a river's upper reaches are fresh
    private const int OpenWater = 4, SeaSize = 1500, MouthReach = 34;

    private sealed record Table(int Width, int Height, byte[] Kind, byte[] Off);
    private static readonly ConditionalWeakTable<Map, Table?[]> Known = new();

    /// <summary>Forgets a map's water: the story or the season has laid other ground on it.</summary>
    public static void Forget(Map map) => Known.Remove(map);

    /// <summary>Whether a map's water is told apart at all: the imported country, never a room, a cave, the void or the sea floor.</summary>
    public static bool On(Map map) => map.IsStreamed && !map.IsIndoors && !map.IsCave && !map.IsUnderwater;

    private static Table? Of(Map map)
    {
        if (!On(map)) return null;
        // (worked out by whichever chunk's bake asks first, the others waiting for it)
        var held = Known.GetValue(map, static _ => new Table?[1]);
        lock (held) return held[0] ??= WorkOut(map);
    }

    /// <summary>What the water on a tile is; past the map's edge, what it is at the edge.</summary>
    public static WaterKind KindAt(Map map, int x, int y) =>
        Of(map) is { } t ? (WaterKind)t.Kind[Math.Clamp(y, 0, t.Height - 1) * t.Width + Math.Clamp(x, 0, t.Width - 1)] : WaterKind.Plain;

    /// <summary>
    /// What the water at a texel of the map is: its tile's kind, but where two kinds meet (a river and the sea it runs into)
    /// the line between them wanders, up to two thirds of a tile either way.
    /// </summary>
    public static WaterKind KindOf(Map map, int px, int py)
    {
        int tx = (int)MathF.Floor(px / (float)T), ty = (int)MathF.Floor(py / (float)T);
        var here = KindAt(map, tx, ty);
        if (here == WaterKind.Plain || KindAt(map, tx - 1, ty) == here && KindAt(map, tx + 1, ty) == here && KindAt(map, tx, ty - 1) == here && KindAt(map, tx, ty + 1) == here) return here;
        float ax = (SoftCanvas.Noise(px / 26f, py / 22f, 2213) - 0.5f) * 1.3f, ay = (SoftCanvas.Noise(px / 24f, py / 25f, 2214) - 0.5f) * 1.3f;
        var there = KindAt(map, (int)MathF.Floor(px / (float)T + ax), (int)MathF.Floor(py / (float)T + ay));
        return there == WaterKind.Plain ? here : there;
    }

    /// <summary>How far off the shore a point is, in tiles, between the tiles' own middles; at most <see cref="MostOff"/>.</summary>
    public static float OffAt(Map map, float x, float y)
    {
        if (Of(map) is not { } t) return 0f;
        float fx = x - 0.5f, fy = y - 0.5f;
        int ix = (int)MathF.Floor(fx), iy = (int)MathF.Floor(fy);
        fx -= ix; fy -= iy;
        float At(int ax, int ay) => t.Off[Math.Clamp(ay, 0, t.Height - 1) * t.Width + Math.Clamp(ax, 0, t.Width - 1)] / 3f;
        return (At(ix, iy) * (1 - fx) + At(ix + 1, iy) * fx) * (1 - fy) + (At(ix, iy + 1) * (1 - fx) + At(ix + 1, iy + 1) * fx) * fy;
    }

    private static Table WorkOut(Map map)
    {
        int w = map.Width, h = map.Height;
        var kind = new byte[w * h];
        var off = new byte[w * h];
        const int far = MostOff * 3;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                // (a bridge or a pier leaves the water under it what it was)
                off[y * w + x] = GroundBaker.IsWaterAt(map, x, y) || map.IsDeepWater(x, y) ? (byte)far : (byte)0;

        // How far from the shore, three to a tile and four to a corner; past the map's edge the sea goes on
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int i = y * w + x, d = off[i];
                if (d == 0) continue;
                if (x > 0) d = Math.Min(d, off[i - 1] + 3);
                if (y > 0) d = Math.Min(d, off[i - w] + 3);
                if (x > 0 && y > 0) d = Math.Min(d, off[i - w - 1] + 4);
                if (x < w - 1 && y > 0) d = Math.Min(d, off[i - w + 1] + 4);
                off[i] = (byte)d;
            }
        for (int y = h - 1; y >= 0; y--)
            for (int x = w - 1; x >= 0; x--)
            {
                int i = y * w + x, d = off[i];
                if (d == 0) continue;
                if (x < w - 1) d = Math.Min(d, off[i + 1] + 3);
                if (y < h - 1) d = Math.Min(d, off[i + w] + 3);
                if (x < w - 1 && y < h - 1) d = Math.Min(d, off[i + w + 1] + 4);
                if (x > 0 && y < h - 1) d = Math.Min(d, off[i + w - 1] + 4);
                off[i] = (byte)d;
            }

        // (the Distortion World's is all one water, and nothing of this world lies in it)
        if (map.IsVoid)
        {
            for (int i = 0; i < off.Length; i++) if (off[i] != 0) kind[i] = (byte)WaterKind.Abyss;
            return new Table(w, h, kind, off);
        }
        string region = RegionDatabase.RegionOfMap(map.Name)?.Id ?? "";
        var sea = IsWarm(map, region) ? WaterKind.Tropic : WaterKind.Sea;
        bool lake = map.Name.StartsWith("Lake", StringComparison.OrdinalIgnoreCase);
        var body = new List<int>();
        for (int start = 0; start < off.Length; start++)
        {
            if (off[start] == 0 || kind[start] != 0) continue;
            // One body of water, whole
            body.Clear();
            body.Add(start);
            kind[start] = (byte)WaterKind.Fresh;
            bool edge = false;
            int snow = 0, mud = 0, shore = 0;
            for (int n = 0; n < body.Count; n++)
            {
                int i = body[n], x = i % w, y = i / w;
                for (int k = 0; k < 4; k++)
                {
                    int nx = x + (k == 0 ? 1 : k == 1 ? -1 : 0), ny = y + (k == 2 ? 1 : k == 3 ? -1 : 0);
                    if (nx < 0 || ny < 0 || nx >= w || ny >= h) { edge = true; continue; }
                    int j = ny * w + nx;
                    if (off[j] == 0)
                    {
                        shore++;
                        var t = map.GetGroundTile(nx, ny);
                        if (t is TileType.Snow or TileType.Ice || map.AreaAt(nx, ny)?.Snowbound == true) snow++;
                        if (t == TileType.Marsh) mud++;
                    }
                    else if (kind[j] == 0) { kind[j] = (byte)WaterKind.Fresh; body.Add(j); }
                }
            }
            if (!lake && (edge || body.Count >= SeaSize))
            {
                // The open sea, and from it as far as salt water comes up a river
                var front = body.Where(i => off[i] >= OpenWater * 3).ToList();
                foreach (int i in front) kind[i] = (byte)sea;
                for (int reach = 0; reach < MouthReach + OpenWater && front.Count > 0; reach++)
                {
                    var next = new List<int>();
                    foreach (int i in front)
                    {
                        int x = i % w, y = i / w;
                        for (int k = 0; k < 4; k++)
                        {
                            int nx = x + (k == 0 ? 1 : k == 1 ? -1 : 0), ny = y + (k == 2 ? 1 : k == 3 ? -1 : 0);
                            if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
                            int j = ny * w + nx;
                            if (off[j] == 0 || kind[j] != (byte)WaterKind.Fresh) continue;
                            kind[j] = (byte)sea;
                            next.Add(j);
                        }
                    }
                    front = next;
                }
            }
            else if (shore > 0 && (snow * 2 > shore || mud * 2 > shore))
                foreach (int i in body) kind[i] = (byte)(snow * 2 > shore ? WaterKind.Cold : WaterKind.Marsh);
        }
        return new Table(w, h, kind, off);
    }

    private static readonly string[] SeviiIslands = { "OneIsland", "TwoIsland", "ThreeIsland", "FourIsland", "FiveIsland", "SixIsland", "SevenIsland" };

    /// <summary>Whether a map's sea is a warm one.</summary>
    private static bool IsWarm(Map map, string region) =>
        region.Equals("Hoenn", StringComparison.OrdinalIgnoreCase) || region.Equals("Alola", StringComparison.OrdinalIgnoreCase)
        || SeviiIslands.Any(i => map.Name.StartsWith(i, StringComparison.OrdinalIgnoreCase));

    // ------------------------------------------------------------------ what the mask carries

    /// <summary>What the mask's green says of a texel of water: the flow of its current (<see cref="PixelGround.CurrentCode"/>), whether a beach is near, and its kind.</summary>
    public static int Green(int current, bool beach, WaterKind kind) => current * 32 + (beach ? 8 : 0) + (int)kind;

    /// <summary>What the mask's blue says: how far off the shore, in <see cref="Bands"/> steps, and which of <see cref="BedColours"/> lies on the bed.</summary>
    public static int Blue(int band, int bed) => band * 64 + bed;

    /// <summary>The steps the open water darkens by, past the two tiles the shore's own distance tells.</summary>
    public const int Bands = 4;

    /// <summary>How far off the shore a texel is, in the steps of the open water: its edges wander.</summary>
    public static int BandAt(Map map, int px, int py)
    {
        float off = OffAt(map, px / (float)T, py / (float)T);
        if (off < 1.5f) return 0;
        off += (SoftCanvas.Noise(px / 90f, py / 70f, 2201) - 0.5f) * 3.4f + (SoftCanvas.Noise(px / 21f, py / 17f, 2202) - 0.5f) * 0.7f;
        return off < 3f ? 0 : off < 5.6f ? 1 : off < 9.4f ? 2 : 3;
    }

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The colours of what lies on the bed, as it would look out of the water; nought is the water's own colour. The program has the same list.</summary>
    public static readonly Color[] BedColours =
    {
        Rgb(0, 0, 0),
        Rgb(232, 220, 176), Rgb(188, 178, 146), // sand, and the shade of its ripples
        Rgb(34, 84, 74), Rgb(56, 116, 86), Rgb(98, 152, 100), // weed
        Rgb(82, 86, 104), Rgb(126, 130, 146), Rgb(172, 176, 184), // stones
        Rgb(178, 70, 106), Rgb(232, 112, 140), Rgb(252, 170, 176), // coral, rose
        Rgb(192, 98, 52), Rgb(240, 150, 78), Rgb(255, 200, 124), // coral, orange
        Rgb(104, 78, 160), Rgb(150, 116, 208), Rgb(194, 168, 240), // coral, violet
        Rgb(214, 78, 60), Rgb(255, 150, 112), // a starfish
        Rgb(84, 64, 56), Rgb(122, 94, 76), Rgb(158, 128, 100), // a sunken log
        Rgb(238, 240, 244), // a shell
        Rgb(188, 148, 58), Rgb(240, 210, 98), // coral, yellow
        Rgb(30, 78, 132), // a reef or a bed of weed too deep to tell
        Rgb(132, 232, 224), // a shoal of pale sand under a warm sea
        Rgb(204, 248, 238) // the light on the sand's ripples
    };

    private const int Deep = 26, Shoal = 27, Ripple = 28;

    // ------------------------------------------------------------------ the bed

    /// <summary>A thing lying on the bed, a letter to a texel ('.' is nothing), and which of <see cref="BedColours"/> each letter is.</summary>
    internal sealed record Lying(string[] Rows, int Dark, int Mid, int Light)
    {
        public int Width => Rows[0].Length;
        public int Height => Rows.Length;
        public int At(int x, int y) => Rows[y][x] switch { 'd' => Dark, 'm' => Mid, 'l' => Light, 's' => 23, _ => 0 };
    }

    private static readonly string[] Fan =
    {
        "...l..l...l..", ".l.m..ml.lm..", "..mm.lm..m..l", "l..dmm.lmm.lm", "mm..dm.mdlmd.", ".dmm.dmd.mm..", "..ddmmmmmd...", "....ddmdd....", ".....dmd.....", "......d......"
    };
    private static readonly string[] Brain =
    {
        "...llll...", ".llmlmmll.", "lmlmmlmmlm", "mmlmlmmlmm", "dmmmmlmmmd", ".dddmmddd."
    };
    private static readonly string[] Staghorn =
    {
        "l...l...l..", "m.l.m.l.m.l", "mlm.mlm.m.m", ".mml.mmlmlm", "..dmmdm.mm.", "...dmmmmd..", "....dmmd...", ".....dd...."
    };
    private static readonly string[] Tubes =
    {
        ".ll...ll.", "ldml.ldml", "dmm.ldmm.", "dmmldmmll", ".dmmdmmdm", "..dmmdmm.", "...ddddd."
    };
    private static readonly string[] Weed =
    {
        "l...l....l", "m..lm...lm", "dm.m..l.m.", ".dmm.lm.m.", "..dml.mmd.", ".m.dm.dm.l", ".dm.dmdmm.", "..ddmddd.."
    };
    private static readonly string[] WeedLow = { ".l...l.", "lm.l.m.", ".mmdlm.", ".dmmmd.", "..ddd.." };
    private static readonly string[] Stones =
    {
        "..llll.......", ".lmmmml..ll..", "lmmmmmd.lmml.", "dmmmmdddmmmmd", ".dddddd.dddd."
    };
    private static readonly string[] Stone = { ".lll..", "lmmmd.", "dmmmmd", ".dddd." };
    private static readonly string[] Star = { "..l..", ".lml.", "lmmml", ".mdm.", ".m.m." };
    private static readonly string[] Log =
    {
        "....................l.", ".llllllllll.....llll..", "lmmmmlmmmmmllllmmmmmm.", "dmmmmmmmmmmmmmmmmmmmmd", ".dddddddddddddd.dddd.."
    };
    private static readonly string[] Shell = { ".ss.", "slss", ".sl." };

    private static readonly Lying[] Reef =
    {
        new(Fan, 9, 10, 11), new(Brain, 12, 13, 14), new(Staghorn, 15, 16, 17), new(Tubes, 24, 25, 1), new(Fan, 15, 16, 17), new(Staghorn, 12, 13, 14), new(Brain, 9, 10, 11),
        new(Weed, 3, 4, 5)
    };
    private static readonly Lying[] OnSand = { new(Star, 18, 18, 19), new(Shell, 23, 23, 2), new(Stone, 6, 7, 8), new(WeedLow, 3, 4, 5), new(Brain, 24, 25, 1) };
    private static readonly Lying[] InSea = { new(Weed, 3, 4, 5), new(WeedLow, 3, 4, 5), new(Stones, 6, 7, 8), new(Weed, 3, 4, 5), new(Stone, 6, 7, 8), new(Star, 18, 18, 19) };
    private static readonly Lying[] InLake = { new(Weed, 3, 4, 5), new(WeedLow, 3, 4, 5), new(Stones, 6, 7, 8), new(Stone, 6, 7, 8), new(Log, 20, 21, 22) };
    private static readonly Lying[] InCold = { new(Stones, 6, 7, 8), new(Stone, 6, 7, 8), new(Stone, 6, 7, 8) };

    /// <summary>What may lie on the bed of a kind of water: where it gathers, and where it lies about alone.</summary>
    internal static (Lying[] Gathered, Lying[] Alone, float Share) Beds(WaterKind kind) => kind switch
    {
        WaterKind.Tropic => (Reef, OnSand, 0.3f),
        WaterKind.Sea => (InSea, InSea, 0.18f),
        WaterKind.Fresh => (InLake, InLake, 0.16f),
        WaterKind.Cold => (InCold, InCold, 0.14f),
        _ => (Array.Empty<Lying>(), Array.Empty<Lying>(), 0f)
    };

    // One thing to a cell of this many texels, and nothing nearer the shore than this
    private const int CellW = 20, CellH = 15, FromShore = 4, Furthest = 40;

    /// <summary>
    /// The bed's colours for the texels of a canvas whose north-west corner is (<paramref name="ox"/>, <paramref name="oy"/>) in
    /// texels of the map: an index of <see cref="BedColours"/> each. Only where <paramref name="distance"/>, in texels from the
    /// shore, says there is water enough, so a chunk needs no more of the map than two tiles round it.
    /// </summary>
    public static byte[] Bed(Map map, int ox, int oy, float[] distance, int w, int h)
    {
        var bed = new byte[w * h];
        if (Of(map) == null) return bed;
        static int Floor(int a, int b) => (int)MathF.Floor(a / (float)b);
        static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

        // Shoals and beds of weed far out, too deep to tell: patches of another shade, in the open water's own steps
        // (told for two texels by two at a time: a chunk of open sea is a million of them)
        for (int y = 0; y < h; y += 2)
            for (int x = 0; x < w; x += 2)
            {
                if (distance[y * w + x] < 40f) continue;
                int px = ox + x, py = oy + y;
                float n = SoftCanvas.Noise(px / 74f, py / 46f, 2203) * 0.7f + SoftCanvas.Noise(px / 19f, py / 13f, 2204) * 0.3f;
                if (n is > 0.27f and < 0.72f) continue;
                var kind = KindAt(map, Floor(px, T), Floor(py, T));
                if (kind is WaterKind.Plain or WaterKind.Marsh or WaterKind.Abyss || n <= 0.27f && kind != WaterKind.Tropic) continue;
                byte lies = n >= 0.72f ? (byte)Deep : (byte)Shoal;
                for (int by = y; by < Math.Min(h, y + 2); by++)
                    for (int bx = x; bx < Math.Min(w, x + 2); bx++) bed[by * w + bx] = lies;
            }

        for (int cy = Floor(oy, CellH) - 1; cy <= Floor(oy + h, CellH); cy++)
            for (int cx = Floor(ox, CellW) - 1; cx <= Floor(ox + w, CellW); cx++)
            {
                int mx = cx * CellW + CellW / 2, my = cy * CellH + CellH / 2;
                var (gathered, alone, share) = Beds(KindAt(map, Floor(mx, T), Floor(my, T)));
                if (gathered.Length == 0) continue;
                // Reefs and beds of weed lie together, with bare bed between them
                float here = SoftCanvas.Noise(mx / 130f, my / 100f, 2205);
                bool reef = here > 0.56f;
                if (Rand(cx, cy, 2206) >= (reef ? 0.86f : share)) continue;
                var from = reef ? gathered : alone;
                var what = from[(int)(Rand(cx, cy, 2207) * from.Length)];
                bool turned = Rand(cx, cy, 2208) < 0.5f;
                int x0 = cx * CellW + (int)(Rand(cx, cy, 2209) * Math.Max(1, CellW - what.Width + 6)) - ox, y0 = cy * CellH + (int)(Rand(cx, cy, 2210) * Math.Max(1, CellH - what.Height + 4)) - oy;
                bool fits = true;
                for (int y = 0; y < what.Height && fits; y++)
                    for (int x = 0; x < what.Width && fits; x++)
                    {
                        int tx = x0 + x, ty = y0 + y;
                        if (tx < 0 || ty < 0 || tx >= w || ty >= h) continue;
                        fits = distance[ty * w + tx] is >= FromShore and < Furthest;
                    }
                if (!fits) continue;
                for (int y = 0; y < what.Height; y++)
                    for (int x = 0; x < what.Width; x++)
                    {
                        int tx = x0 + x, ty = y0 + y, c = what.At(turned ? what.Width - 1 - x : x, y);
                        if (c != 0 && tx >= 0 && ty >= 0 && tx < w && ty < h) bed[ty * w + tx] = (byte)c;
                    }
            }

        // The sand's own ripples, where a beach goes on under the water
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                if (bed[y * w + x] != 0 || distance[y * w + x] is < 3f or > 30f) continue;
                int px = ox + x, py = oy + y;
                if (KindAt(map, Floor(px, T), Floor(py, T)) != WaterKind.Tropic) continue;
                float line = py + 5f * SoftCanvas.Noise(px / 23f, py / 40f, 2211) + 2.5f * MathF.Sin(px * 0.09f);
                float at = line / 7f - MathF.Floor(line / 7f);
                if (at < 0.15f && SoftCanvas.Noise(px / 17f, py / 9f, 2212) > 0.62f) bed[y * w + x] = Ripple;
            }
        return bed;
    }

    /// <summary>
    /// Whether a floe of ice may lie on a tile of water: in snow country, with water all round it and no current, and only
    /// where they have gathered.
    /// </summary>
    public static bool HasFloe(Map map, int x, int y)
    {
        if (!map.InBounds(x, y) || PixelGround.CurrentCode(map, x, y) != 0 || SoftCanvas.Noise(x / 5f, y / 4f, 2215) < 0.5f) return false;
        if (KindAt(map, x, y) is var kind && kind is WaterKind.Plain or WaterKind.Abyss || kind != WaterKind.Cold && map.AreaAt(x, y)?.Snowbound != true) return false;
        for (int dy = -1; dy <= 1; dy++)
            for (int dx = -1; dx <= 1; dx++)
                if (!GroundBaker.IsWaterAt(map, x + dx, y + dy) || map.InBounds(x + dx, y + dy) && (map.DeckAt(x + dx, y + dy) != null || map.BehaviourAt(x + dx, y + dy) == TileBehavior.Waterfall)) return false;
        return true;
    }

    /// <summary>Whether a tile is a beach of the sea: sand, on a level with the water, with nothing built on it.</summary>
    public static bool IsBeach(Map map, int x, int y)
    {
        if (!On(map) || GroundBaker.TypeAt(map, x, y) != TileType.Sand || map.InBounds(x, y) && map.DeckAt(x, y) != null) return false;
        for (int dy = -1; dy <= 1; dy++)
            for (int dx = -1; dx <= 1; dx++)
                if (GroundBaker.IsWaterAt(map, x + dx, y + dy) && KindAt(map, x + dx, y + dy) is WaterKind.Sea or WaterKind.Tropic) return true;
        return false;
    }
}
