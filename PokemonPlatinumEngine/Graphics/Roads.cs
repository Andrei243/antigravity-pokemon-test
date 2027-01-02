using System;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What the coming and going of a road leaves in it (style guide, "Livelier land", "Roads"): the ruts of carts along its middle
/// with grass between them, stones, the tracks of a Pokémon that crossed it, and turf that has come through where a stretch of bare
/// ground is wide. Painted into the ground as it is baked, over a path's own colours alone; a pure function of the place. GPU-free.
/// </summary>
internal static class Roads
{
    private const int T = GroundBaker.ArtTile;

    /// <summary>A road is this many tiles across, at least and at most, and at least so many longer than it is broad; wider ground is a square, where nothing keeps to one line.</summary>
    public const int LeastWide = 2, MostWide = 5, Longer = 3;

    private const int Look = 8;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);
    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static readonly Color Rut = Rgb(210, 190, 144), RutDeep = Rgb(196, 174, 128), Track = Rgb(202, 181, 136);
    private static readonly Color Rim = Rgb(166, 140, 104);
    private static readonly Color Stone = Rgb(190, 182, 168), StoneLight = Rgb(216, 210, 198), StoneDark = Rgb(150, 138, 122);

    /// <summary>How a road runs through a tile of path: whether from north to south, and the line of its middle in tiles, across it; null where the ground is no road.</summary>
    public static (bool Down, float Middle)? Way(Map map, int x, int y)
    {
        int Run(int dx, int dy)
        {
            int n = 0;
            while (n < Look && GroundBaker.TypeAt(map, x + dx * (n + 1), y + dy * (n + 1)) == TileType.Path) n++;
            return n;
        }
        if (GroundBaker.TypeAt(map, x, y) != TileType.Path) return null;
        int west = Run(-1, 0), east = Run(1, 0), north = Run(0, -1), south = Run(0, 1);
        int wide = west + east + 1, deep = north + south + 1;
        if (wide is >= LeastWide and <= MostWide && deep >= wide + Longer) return (true, x - west + wide / 2f);
        if (deep is >= LeastWide and <= MostWide && wide >= deep + Longer) return (false, y - north + deep / 2f);
        return null;
    }

    /// <summary>Half the breadth of the turf between a road's ruts, in texels, at a texel along it: nothing for long stretches.</summary>
    internal static float Strip(int along, float middle)
    {
        float grown = SoftCanvas.Noise(along / 58f, middle * 3.1f, 1613);
        return grown < 0.5f ? -1f : MathF.Min(4.5f, (grown - 0.5f) * 26f) * (0.62f + 0.6f * SoftCanvas.Noise(along / 5f, middle * 5.3f, 1614));
    }

    /// <summary>Where a tuft of grass stands on a tile of a road or a square, in tiles: on the turf that has come through; null where there is none.</summary>
    public static (float X, float Z)? Tuft(Map map, int x, int y)
    {
        if (HasTurf(map, x, y)) { var (tx, ty, _) = TurfOf(x, y); return (x + (16 + tx) / (float)T, y + (18 + ty) / (float)T); }
        if (Way(map, x, y) is not { } way || Rand(x, y, 1617) > 0.5f || Cold(map, x, y)) return null;
        int along = (way.Down ? y : x) * T + 6 + (int)(Rand(x, y, 1618) * 20f);
        if (Strip(along, way.Middle) < 2.6f) return null;
        float line = way.Middle + (SoftCanvas.Noise(along / 74f, way.Middle * 1.7f, 1611) - 0.5f) * 12f / T;
        var (px, pz) = way.Down ? (line, along / (float)T) : (along / (float)T, line + 0.06f);
        return (int)px == x && (int)pz == y ? (px, pz) : null;
    }

    // Whether turf has come through on a tile: wide bare ground out of town
    private static bool HasTurf(Map map, int x, int y)
    {
        if (Rand(x, y, 1621) >= 0.045f) return false;
        var (ax, ay) = Beyond.Nearest(map, x, y);
        return map.AreaAt(ax, ay) is not ({ IsTown: true } or { Snowbound: true }) && Wide(map, x, y, 2);
    }

    // Whether a tile lies in snow country: what lies between its road's ruts is snow, and nothing green stands in it
    private static bool Cold(Map map, int x, int y)
    {
        var (ax, ay) = Beyond.Nearest(map, x, y);
        return map.AreaAt(ax, ay)?.Snowbound == true;
    }

    private static readonly Color SnowBrow = new(232, 240, 250, 255), SnowLie = new(214, 224, 242, 255), SnowFoot = new(178, 190, 218, 255);

    // How far off its tile's middle a patch of turf lies, and how large it is, in texels
    private static (int X, int Y, float Radius) TurfOf(int x, int y) => ((int)((Rand(x, y, 1623) - 0.5f) * 14f), (int)((Rand(x, y, 1624) - 0.5f) * 14f), 9f + 8f * Rand(x, y, 1622));

    /// <summary>Paints it into a baked stretch of ground whose first texel is the tile given.</summary>
    /// <param name="path">The path's own colours, over which alone anything is laid.</param>
    public static void Paint(PixelCanvas c, Map map, int originX, int originY, int tw, int th, SeasonPalette season, Color[] path)
    {
        bool Bare(int x, int y)
        {
            if (!c.InBounds(x, y)) return false;
            var at = c.Get(x, y);
            foreach (var own in path) if (own.R == at.R && own.G == at.G && own.B == at.B) return true;
            return false;
        }
        void Set(int x, int y, Color col) { if (Bare(x, y)) c.SetRaw(x, y, col); }
        // What is worn into a region's own track is that track's colour, as much darker as the field's own ruts are than its path
        Color Worn(Color ours) => path[0] is { R: 222, G: 204, B: 160 } ? ours : new((byte)(path[0].R * ours.R / 222), (byte)(path[0].G * ours.G / 204), (byte)(path[0].B * ours.B / 160), (byte)255);
        Color Rut = Worn(Roads.Rut), RutDeep = Worn(Roads.RutDeep), Track = Worn(Roads.Track);

        // The turf first, the ruts next to it and what lies on top last. Each is asked of a tile further round than the canvas, so
        // that whatever reaches over its edge is the same in the chunk beside it
        for (int ty = -1; ty <= th; ty++)
            for (int tx = -1; tx <= tw; tx++)
            {
                int mx = tx + originX, my = ty + originY;
                if (GroundBaker.TypeAt(map, mx, my) != TileType.Path) continue;
                if (HasTurf(map, mx, my)) Turfed(c, tx * T + 16, ty * T + 16, mx, my, season, Bare);
            }
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
                if (Way(map, tx + originX, ty + originY) is { } way) Ruts(tx, ty, way.Down, way.Middle);
        for (int ty = -1; ty <= th; ty++)
            for (int tx = -1; tx <= tw; tx++)
            {
                int mx = tx + originX, my = ty + originY;
                if (GroundBaker.TypeAt(map, mx, my) != TileType.Path) continue;
                if (Rand(mx, my, 1631) < 0.13f) Pebble(tx * T + 6 + (int)(Rand(mx, my, 1632) * 20f), ty * T + 6 + (int)(Rand(mx, my, 1633) * 20f), 2 + (int)(Rand(mx, my, 1634) * 2.4f));
                if (Rand(mx, my, 1641) < 0.03f && Wide(map, mx, my, 1)) Tracks(tx * T + 16, ty * T + 16, mx, my);
            }

        // Two ruts a cart's width apart, never quite straight, that fade and come again, with grass here and there between them
        void Ruts(int tx, int ty, bool down, float middle)
        {
            bool cold = Cold(map, tx + originX, ty + originY);
            for (int i = 0; i < T; i++)
            {
                int along = (down ? ty + originY : tx + originX) * T + i;
                float bend = (SoftCanvas.Noise(along / 74f, middle * 1.7f, 1611) - 0.5f) * 12f;
                float line = (middle - (down ? originX : originY)) * T + bend;
                for (int side = -1; side <= 1; side += 2)
                {
                    float worn = SoftCanvas.Noise(along / 46f, middle * 2.3f + side, 1612);
                    if (worn < 0.32f) continue;
                    int from = (int)MathF.Round(line + side * 9f) - 1, wide = worn > 0.5f ? 4 : 2;
                    for (int k = 0; k < wide; k++)
                    {
                        // (a tile paints its own rows and columns alone, whoever's rut runs through them)
                        int across = from + k, x = down ? across : tx * T + i, y = down ? ty * T + i : across;
                        if (across < 0 || (down ? across / T : across / T) != (down ? tx : ty)) continue;
                        Set(x, y, wide == 4 && k == 0 ? RutDeep : Rut);
                    }
                }
                // and the turf between them, bright along its north and dark along its foot
                float half = Strip(along, middle);
                for (int k = -6; k <= 6; k++)
                {
                    int across = (int)MathF.Round(line) + k;
                    if (across < 0 || across / T != (down ? tx : ty) || MathF.Abs(k) > half) continue;
                    int x = down ? across : tx * T + i, y = down ? ty * T + i : across;
                    bool foot = down ? Strip(along + 1, middle) < MathF.Abs(k) || Strip(along + 2, middle) < MathF.Abs(k) : k + 2 > half, brow = down ? Strip(along - 1, middle) < MathF.Abs(k) : k - 1 < -half;
                    Set(x, y, cold ? foot ? SnowFoot : brow ? SnowBrow : SnowLie : foot ? season.Tufts[0] : brow ? season.GrassLight : season.Grass);
                }
            }
        }

        // A stone half in the ground, lit from the upper left
        void Pebble(int x, int y, int r)
        {
            for (int dy = -r + 1; dy <= r - 1; dy++)
                for (int dx = -r; dx <= r; dx++)
                {
                    if (dx * dx + dy * dy * 1.7f > r * r + 0.6f) continue;
                    Set(x + dx, y + dy, dx + dy * 2 <= -r ? StoneLight : dy == r - 1 || dx + dy >= r ? StoneDark : Stone);
                }
        }

        // The tracks of a Pokémon that crossed here: seven or eight prints, left and right by turns
        void Tracks(int x, int y, int mx, int my)
        {
            float turn = Rand(mx, my, 1642) * MathF.Tau, sx = MathF.Cos(turn), sy = MathF.Sin(turn);
            int prints = 6 + (int)(Rand(mx, my, 1643) * 3f);
            for (int i = 0; i < prints; i++)
            {
                float step = (i - prints / 2f) * 7f, aside = i % 2 == 0 ? 2.6f : -2.6f;
                int px = (int)MathF.Round(x + sx * step - sy * aside), py = (int)MathF.Round(y + (sy * step + sx * aside) * 0.9f);
                // (a pad and two toes)
                for (int dy = 0; dy < 3; dy++) for (int dx = 0; dx < 3; dx++) if (dy == 1 || (dy == 0 ? dx != 1 : dx == 1)) Set(px + dx, py + dy, Track);
            }
        }
    }

    // Whether bare ground lies so many tiles round one on every side
    private static bool Wide(Map map, int x, int y, int round)
    {
        for (int dy = -round; dy <= round; dy++)
            for (int dx = -round; dx <= round; dx++)
                if (GroundBaker.TypeAt(map, x + dx, y + dy) != TileType.Path) return false;
        return true;
    }

    // Turf come through: a ragged patch in the lawn's own green, dark along its foot, with a few blades on it
    private static void Turfed(PixelCanvas c, int x, int y, int mx, int my, SeasonPalette season, Func<int, int, bool> bare)
    {
        var (offX, offY, r) = TurfOf(mx, my);
        x += offX;
        y += offY;
        bool In(int dx, int dy)
        {
            float turn = MathF.Atan2(dy * 1.35f, dx), edge = r * (0.5f + 0.8f * SoftCanvas.Noise(mx * 3.1f + MathF.Cos(turn) * 2.6f + 9f, my * 2.7f + MathF.Sin(turn) * 2.6f + 9f, 1625));
            return dx * dx + dy * dy * 1.8f <= edge * edge;
        }
        int reach = (int)(r * 1.3f) + 2;
        for (int dy = -reach; dy <= reach; dy++)
            for (int dx = -reach; dx <= reach; dx++)
            {
                if (!bare(x + dx, y + dy)) continue;
                if (!In(dx, dy))
                {
                    // (ringed as a lawn is where it meets a path)
                    if (In(dx - 1, dy) || In(dx + 1, dy) || In(dx, dy - 1) || In(dx, dy + 1)) c.SetRaw(x + dx, y + dy, Rim);
                    continue;
                }
                bool foot = !In(dx, dy + 1) || !In(dx, dy + 2), brow = !In(dx, dy - 1);
                int wx = (mx * T + dx) / 3, wy = (my * T + dy) / 3;
                c.SetRaw(x + dx, y + dy, foot ? season.Tufts[0] : brow ? season.GrassLight : Rand(wx, wy, 1626) < 0.16f ? season.Tufts[1] : season.Grass);
            }
    }
}
