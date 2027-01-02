using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// A chunk of an open map as the little relief map wants it (style guide, "Open world", "The little map"): half a metre
/// a texel, each with its colour, how high it stands in metres, and its marks: how deep the water over it (red), how much
/// of it is a wall with windows (green), whether it was built or grew (blue), and nothing at all there (alpha nought).
/// </summary>
internal sealed record MiniMapPage(Color[] Colours, float[] Heights, Color[] Marks);

/// <summary>What stands on an open map, by the chunk it stands in: read once a map, on the painter's worker.</summary>
internal sealed class MiniMapThings
{
    public readonly record struct Crown(float X, float Z, float Radius, float Height, bool Pointed, Color Colour);

    /// <summary>A thing with a footprint: where, how high over the ground its eaves are, how steeply its roof climbs and to what height at most, its colour, whether it has windows, whether it is round, and whether it is planted (its colour among leaves).</summary>
    public readonly record struct Block(float X0, float Z0, float X1, float Z1, float Bottom, float Top, float Pitch, float MostRoof, Color Colour, bool Windows, bool Round, bool Planted = false);

    private readonly Dictionary<(int, int), List<Crown>> crowns = new();
    private readonly Dictionary<(int, int), List<Block>> blocks = new();

    public IReadOnlyList<Crown> CrownsOf(int x, int z) => crowns.TryGetValue((x, z), out var l) ? l : Array.Empty<Crown>();
    public IReadOnlyList<Block> BlocksOf(int x, int z) => blocks.TryGetValue((x, z), out var l) ? l : Array.Empty<Block>();

    private static void Put<T>(Dictionary<(int, int), List<T>> into, float x0, float z0, float x1, float z1, T thing)
    {
        const float Side = MiniMapArt.ChunkMetres;
        for (int cz = (int)MathF.Floor(z0 / Side); cz <= (int)MathF.Floor(z1 / Side); cz++)
            for (int cx = (int)MathF.Floor(x0 / Side); cx <= (int)MathF.Floor(x1 / Side); cx++)
            {
                if (!into.TryGetValue((cx, cz), out var list)) into[(cx, cz)] = list = new List<T>();
                list.Add(thing);
            }
    }

    public static MiniMapThings Of(OpenMap map)
    {
        var things = new MiniMapThings();
        void Tree(float x, float z, OpenTreeKind kind, int variant, float size)
        {
            var shape = OpenWoodland.Of(map.Name, x, z, kind == OpenTreeKind.Pine, variant, size, null);
            var (colour, pointed, wide, tall) = Look(shape);
            float radius = wide * MathF.Max(0.7f, size), height = tall * size;
            Put(things.crowns, x - radius, z - radius, x + radius, z + radius, new Crown(x, z, radius, height, pointed, colour));
        }
        foreach (var t in map.Trees) Tree(t.X / 1000f, t.Z / 1000f, t.Kind, t.Variant, t.Scale);
        if (map.Land is { } land)
            foreach (var t in land.Woods) Tree(t.X / 1000f, t.Z / 1000f, t.Kind, t.Variant, t.Scale / 1000f);

        var built = new HashSet<OpenBox>();
        foreach (var b in map.Buildings)
        {
            built.Add(b.Box);
            things.Add(b.Box, RoofOf(map.Region, b), b.Kind is BuildingKind.Tower or BuildingKind.Lighthouse or BuildingKind.Chapel ? 1.5f : 0.75f,
                b.Kind is BuildingKind.Tower or BuildingKind.Lighthouse or BuildingKind.Chapel ? 9f : 3.2f, windows: true);
        }
        foreach (var m in map.Monuments)
        {
            if (m.Flagged || MonumentOf(m.Kind) is not { } look) continue;
            built.Add(m.Box);
            things.Add(m.Box, look.Colour, look.Pitch, look.MostRoof, look.Windows, look.Round,
                m.Kind is OpenMonumentKind.FlowerBed or OpenMonumentKind.Planter or OpenMonumentKind.Rosette or OpenMonumentKind.Sunflowers or OpenMonumentKind.VineRow);
        }
        // Whatever else is solid: a wall, a step, a block of stone
        foreach (var box in map.Solids)
        {
            if (box.Pillar || built.Contains(box)) continue;
            float w = (box.Max.X - box.Min.X) / 1000f, d = (box.Max.Z - box.Min.Z) / 1000f;
            // (a post, a lamp or a stone no bigger than a person is no mark on a map)
            if (w * d > 900f || MathF.Max(w, d) < 2f) continue;
            bool thin = MathF.Min(w, d) < 0.5f;
            things.Add(box, thin ? new Color(126, 96, 68, 255) : new Color(186, 180, 170, 255), 0f, 0f, windows: false);
        }
        return things;
    }

    private void Add(OpenBox box, Color colour, float pitch, float mostRoof, bool windows, bool round = false, bool planted = false)
    {
        float x0 = box.Min.X / 1000f, z0 = box.Min.Z / 1000f, x1 = box.Max.X / 1000f, z1 = box.Max.Z / 1000f;
        Put(blocks, x0, z0, x1, z1, new Block(x0, z0, x1, z1, box.Min.Y / 1000f, box.Max.Y / 1000f, pitch, mostRoof, colour, windows, round, planted));
    }

    /// <summary>What a shape of tree is from above: its colour, whether it is pointed, how wide and how tall it stands at its kind's own size.</summary>
    private static (Color, bool, float, float) Look(OpenTreeShape shape) => shape switch
    {
        OpenTreeShape.PineA or OpenTreeShape.PineB or OpenTreeShape.PineC => (new Color(52, 112, 78, 255), true, 1.7f, 6.2f),
        OpenTreeShape.Spruce => (new Color(42, 98, 82, 255), true, 1.6f, 7.2f),
        OpenTreeShape.SnowPine => (new Color(214, 230, 238, 255), true, 1.7f, 6.2f),
        OpenTreeShape.Cypress => (new Color(46, 100, 62, 255), true, 1.1f, 7.5f),
        OpenTreeShape.Copper => (new Color(150, 62, 58, 255), false, 2.1f, 5.2f),
        OpenTreeShape.Maple => (new Color(206, 88, 48, 255), false, 2.0f, 5.0f),
        OpenTreeShape.Golden => (new Color(224, 176, 62, 255), false, 2.0f, 5.0f),
        OpenTreeShape.Blossom => (new Color(240, 170, 196, 255), false, 2.0f, 4.6f),
        OpenTreeShape.Birch => (new Color(138, 190, 84, 255), false, 1.7f, 5.4f),
        OpenTreeShape.Olive => (new Color(142, 160, 108, 255), false, 1.8f, 4.0f),
        OpenTreeShape.Umbrella => (new Color(70, 132, 74, 255), false, 2.5f, 5.6f),
        OpenTreeShape.Palm => (new Color(104, 168, 78, 255), false, 1.9f, 5.4f),
        OpenTreeShape.Oak => (new Color(84, 142, 62, 255), false, 2.6f, 5.8f),
        _ => (new Color(86, 152, 70, 255), false, 2.1f, 5.0f)
    };

    private static Color RoofOf(string region, OpenBuilding b)
    {
        switch (b.Kind)
        {
            case BuildingKind.PokemonCenter: return new Color(226, 74, 70, 255);
            case BuildingKind.PokeMart: return new Color(62, 124, 220, 255);
            case BuildingKind.Gym: return new Color(232, 164, 52, 255);
            case BuildingKind.League: return new Color(118, 86, 168, 255);
            case BuildingKind.Lab: return new Color(196, 210, 222, 255);
        }
        int x = b.Box.Min.X / OpenPos.PerMetre, z = b.Box.Min.Z / OpenPos.PerMetre;
        var info = new BuildingInfo { X0 = x, Y0 = z, X1 = x + 4, Y1 = z + 4, Kind = b.Kind, Town = b.Town, Storeys = b.Storeys, TownsRoof = true };
        var roof = HouseColours.Of(BuildingArt.StyleOf(info, b.Town), region, b.Kind, b.Town, x, z).RoofColor;
        return new Color(roof.R, roof.G, roof.B, (byte)255);
    }

    private readonly record struct Shape(Color Colour, float Pitch, float MostRoof, bool Windows, bool Round);

    /// <summary>What a monument is from above; null for what lies flat, hangs or is too small to be a mark on a map.</summary>
    private static Shape? MonumentOf(OpenMonumentKind kind) => kind switch
    {
        OpenMonumentKind.Haystack or OpenMonumentKind.HayBale => new(new Color(232, 196, 92, 255), 1.6f, 2f, false, true),
        OpenMonumentKind.Fountain => new(new Color(120, 196, 226, 255), 0f, 0f, false, true),
        OpenMonumentKind.Well => new(new Color(176, 74, 60, 255), 1f, 1f, false, true),
        OpenMonumentKind.MarketStall or OpenMonumentKind.Kiosk or OpenMonumentKind.PicnicTable => new(new Color(236, 120, 96, 255), 0.4f, 0.6f, false, false),
        OpenMonumentKind.Hedge or OpenMonumentKind.VineRow or OpenMonumentKind.Reeds => new(new Color(74, 134, 66, 255), 0f, 0f, false, false),
        OpenMonumentKind.Sunflowers => new(new Color(240, 196, 48, 255), 0f, 0f, false, false),
        OpenMonumentKind.FlowerBed or OpenMonumentKind.Planter or OpenMonumentKind.Rosette => new(new Color(232, 128, 168, 255), 0f, 0f, false, false),
        OpenMonumentKind.Fence => new(new Color(126, 92, 62, 255), 0f, 0f, false, false),
        OpenMonumentKind.StoneWall or OpenMonumentKind.CurtainWall or OpenMonumentKind.QuayWall => new(new Color(178, 172, 162, 255), 0f, 0f, false, false),
        OpenMonumentKind.Jetty or OpenMonumentKind.Boat or OpenMonumentKind.Cart or OpenMonumentKind.WoodPile => new(new Color(156, 112, 72, 255), 0f, 0f, false, false),
        OpenMonumentKind.CastleKeep or OpenMonumentKind.CastleHall or OpenMonumentKind.Gatehouse => new(new Color(150, 72, 60, 255), 1.1f, 7f, true, false),
        OpenMonumentKind.CastleTower or OpenMonumentKind.OldTower or OpenMonumentKind.BellTower or OpenMonumentKind.GearTower or OpenMonumentKind.SignalTower
            or OpenMonumentKind.TowerOfDarkness or OpenMonumentKind.TowerOfWaters => new(new Color(138, 76, 70, 255), 1.8f, 9f, true, true),
        OpenMonumentKind.Opera or OpenMonumentKind.Palace or OpenMonumentKind.Casino or OpenMonumentKind.AcademyFront or OpenMonumentKind.Arcade
            or OpenMonumentKind.TriumphalArch or OpenMonumentKind.DojoHall or OpenMonumentKind.MaskHall or OpenMonumentKind.PeakShrine
            or OpenMonumentKind.TitanTemple or OpenMonumentKind.Bandstand => new(new Color(206, 178, 138, 255), 0.8f, 5f, true, false),
        OpenMonumentKind.Windmill or OpenMonumentKind.WindTurbine => new(new Color(240, 236, 226, 255), 1.4f, 5f, true, true),
        OpenMonumentKind.TerariumDome => new(new Color(150, 222, 232, 255), 0.9f, 30f, true, true),
        OpenMonumentKind.GreatTree or OpenMonumentKind.GreatOlive or OpenMonumentKind.FlatTopTree or OpenMonumentKind.Palm => new(new Color(82, 148, 72, 255), 0.8f, 4f, false, true),
        OpenMonumentKind.StoneCircle or OpenMonumentKind.CarvedBlock or OpenMonumentKind.GuardianStone or OpenMonumentKind.AnchorStone
            or OpenMonumentKind.KingStatue or OpenMonumentKind.SunflowerStatue or OpenMonumentKind.BottleKiln => new(new Color(196, 192, 182, 255), 1f, 2f, false, true),
        OpenMonumentKind.CountryBus => new(new Color(228, 92, 74, 255), 0f, 0f, true, false),
        _ => null
    };
}

/// <summary>
/// The painter of the little relief map (style guide, "Open world", "The little map"): a chunk of an open map's bake laid
/// from above into a <see cref="MiniMapPage"/>, with the trees, houses, walls and water that stand on it, each as high as
/// it is, so the map's shader can stand the land up in the round. Under rock a page is painted below a ceiling: what
/// stands over it is left out, and where there is no floor the rock itself stands as the walls. GPU-free.
/// </summary>
internal static class MiniMapArt
{
    /// <summary>A chunk's side in metres, and in texels of its page.</summary>
    public const int ChunkMetres = 32, Texels = 64;

    private const float TexelMetres = (float)ChunkMetres / Texels;

    /// <summary>A page's colours for ground nobody has baked: the mist beyond the map.</summary>
    public static readonly Color Mist = new(182, 200, 176, 255);

    private static readonly Color SolidRock = new(86, 78, 84, 255);

    /// <param name="chunk">The bake at its finest, or null where the region has none there.</param>
    /// <param name="ceiling">Under rock, the height in metres nothing over which is painted; null in the open.</param>
    /// <param name="level">The height a texel with nothing in it stands at.</param>
    public static MiniMapPage Paint(BakedChunk? chunk, int cx, int cz, MiniMapThings? things, float? ceiling, float level)
    {
        const int N = Texels * Texels;
        var colours = new Color[N];
        var heights = new float[N];
        var marks = new Color[N];
        if (chunk == null)
        {
            Array.Fill(colours, Mist);
            Array.Fill(heights, level);
            return new MiniMapPage(colours, heights, marks);
        }

        var cover = new OpenCover[N];
        var highest = new float[N];
        Array.Fill(heights, float.NegativeInfinity);
        Array.Fill(highest, float.NegativeInfinity);
        float west = cx * ChunkMetres, north = cz * ChunkMetres;
        float top = ceiling ?? float.PositiveInfinity;
        for (int t = 0; t < chunk.GroundTriangles; t++)
        {
            int ia = chunk.Indices[3 * t], ib = chunk.Indices[3 * t + 1], ic = chunk.Indices[3 * t + 2];
            if (chunk.Normals[3 * ia + 1] + chunk.Normals[3 * ib + 1] + chunk.Normals[3 * ic + 1] <= 6) continue;
            float ax = (chunk.Positions[3 * ia] / 1000f - west) / TexelMetres, az = (chunk.Positions[3 * ia + 2] / 1000f - north) / TexelMetres;
            float bx = (chunk.Positions[3 * ib] / 1000f - west) / TexelMetres, bz = (chunk.Positions[3 * ib + 2] / 1000f - north) / TexelMetres;
            float dx = (chunk.Positions[3 * ic] / 1000f - west) / TexelMetres, dz = (chunk.Positions[3 * ic + 2] / 1000f - north) / TexelMetres;
            float area = (bx - ax) * (dz - az) - (bz - az) * (dx - ax);
            if (MathF.Abs(area) < 1e-5f) continue;
            float ay = chunk.Positions[3 * ia + 1] / 1000f, by = chunk.Positions[3 * ib + 1] / 1000f, dy = chunk.Positions[3 * ic + 1] / 1000f;
            int x0 = Math.Max(0, (int)MathF.Floor(MathF.Min(ax, MathF.Min(bx, dx)) - 0.5f)), x1 = Math.Min(Texels - 1, (int)MathF.Ceiling(MathF.Max(ax, MathF.Max(bx, dx)) - 0.5f));
            int z0 = Math.Max(0, (int)MathF.Floor(MathF.Min(az, MathF.Min(bz, dz)) - 0.5f)), z1 = Math.Min(Texels - 1, (int)MathF.Ceiling(MathF.Max(az, MathF.Max(bz, dz)) - 0.5f));
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    float px = x + 0.5f, pz = z + 0.5f;
                    float wa = ((bx - px) * (dz - pz) - (bz - pz) * (dx - px)) / area;
                    float wb = ((dx - px) * (az - pz) - (dz - pz) * (ax - px)) / area;
                    float wc = 1f - wa - wb;
                    if (wa < -0.002f || wb < -0.002f || wc < -0.002f) continue;
                    float y = wa * ay + wb * by + wc * dy;
                    int i = z * Texels + x;
                    if (y > highest[i]) highest[i] = y;
                    if (y <= heights[i] || y > top) continue;
                    heights[i] = y;
                    cover[i] = chunk.Covers[wa >= wb && wa >= wc ? ia : wb >= wc ? ib : ic];
                }
        }

        FillTheGaps(heights, highest, cover);
        for (int z = 0; z < Texels; z++)
            for (int x = 0; x < Texels; x++)
            {
                int i = z * Texels + x;
                uint grain = SplitMix.Mix(0x3A71u, (uint)(cx * Texels + x), (uint)(cz * Texels + z));
                if (float.IsNegativeInfinity(heights[i]))
                {
                    // No floor: under rock the rock itself, as high as what was cut away; in the open a hole nobody sees
                    heights[i] = ceiling ?? level;
                    colours[i] = ceiling != null ? Tint(SolidRock, 0.94f + 0.12f * (grain & 255) / 255f) : Mist;
                    marks[i] = new Color(0, 0, 255, ceiling != null ? 255 : 0);
                    continue;
                }
                var colour = CoverColour(cover[i], grain);
                // A road's edge, a shade darker where it meets what it runs through
                if (cover[i] is OpenCover.Path or OpenCover.Paving && Edge(cover, heights, x, z)) colour = Tint(colour, 0.86f);
                float deep = 0f;
                int surface = chunk.WaterAt(x * BakedChunk.WaterCells / Texels, z * BakedChunk.WaterCells / Texels);
                if (surface != BakedChunk.NoWater && surface / 1000f <= top && surface / 1000f - heights[i] > 0.02f)
                {
                    deep = surface / 1000f - heights[i];
                    heights[i] = surface / 1000f;
                    colour = WaterColour(deep, colour);
                }
                colours[i] = colour;
                marks[i] = new Color((byte)(deep > 0f ? Math.Clamp((int)(deep * 60f) + 24, 24, 255) : 0), (byte)0, (byte)0, (byte)255);
            }

        if (things == null) return new MiniMapPage(colours, heights, marks);
        var floor = (float[])heights.Clone();
        foreach (var b in things.BlocksOf(cx, cz)) Lay(b);
        foreach (var c in things.CrownsOf(cx, cz)) Grow(c);
        return new MiniMapPage(colours, heights, marks);

        // (what stands under a roof of rock is its own; what stands on the hill over it isn't there)
        bool Hidden(int i) => ceiling != null && highest[i] > top + 0.5f;

        void Lay(in MiniMapThings.Block b)
        {
            if (b.Bottom > top || b.Top - 0.25f < -1e5f) return;
            float wide = b.X1 - b.X0, deep = b.Z1 - b.Z0;
            float mx = (b.X0 + b.X1) / 2f, mz = (b.Z0 + b.Z1) / 2f;
            // (a thin thing is a texel wide at least, or it falls between two)
            float hx = MathF.Max(wide / 2f, TexelMetres * 0.55f), hz = MathF.Max(deep / 2f, TexelMetres * 0.55f);
            int x0 = Math.Max(0, (int)MathF.Floor((mx - hx - west) / TexelMetres)), x1 = Math.Min(Texels - 1, (int)MathF.Ceiling((mx + hx - west) / TexelMetres));
            int z0 = Math.Max(0, (int)MathF.Floor((mz - hz - north) / TexelMetres)), z1 = Math.Min(Texels - 1, (int)MathF.Ceiling((mz + hz - north) / TexelMetres));
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    float px = west + (x + 0.5f) * TexelMetres - mx, pz = north + (z + 0.5f) * TexelMetres - mz;
                    float inX = hx - MathF.Abs(px), inZ = hz - MathF.Abs(pz);
                    float inside = b.Round ? MathF.Min(hx, hz) * (1f - MathF.Sqrt(px * px / (hx * hx) + pz * pz / (hz * hz))) : MathF.Min(inX, inZ);
                    if (inside < 0f) continue;
                    int i = z * Texels + x;
                    if (Hidden(i) && b.Top > highest[i]) continue;
                    // What lies under the land, or hangs far over it, is not on the map
                    if (b.Top < floor[i] + 0.15f || b.Bottom > floor[i] + 6f) continue;
                    float roof = MathF.Min(b.Top, floor[i] + 60f) + MathF.Min(b.MostRoof, inside * b.Pitch);
                    if (roof <= heights[i]) continue;
                    heights[i] = roof;
                    // The ridge catches the light, the eaves are a shade darker
                    colours[i] = b.Planted && (SplitMix.Mix(0x91E5u, (uint)(cx * Texels + x), (uint)(cz * Texels + z)) & 3) < 2 ? new Color(96, 160, 78, 255)
                        : inside < TexelMetres && b.Pitch > 0f ? Tint(b.Colour, 0.84f) : b.Colour;
                    marks[i] = new Color((byte)0, (byte)(b.Windows ? 255 : 0), (byte)255, (byte)255);
                }
        }

        void Grow(in MiniMapThings.Crown c)
        {
            int x0 = Math.Max(0, (int)MathF.Floor((c.X - c.Radius - west) / TexelMetres)), x1 = Math.Min(Texels - 1, (int)MathF.Ceiling((c.X + c.Radius - west) / TexelMetres));
            int z0 = Math.Max(0, (int)MathF.Floor((c.Z - c.Radius - north) / TexelMetres)), z1 = Math.Min(Texels - 1, (int)MathF.Ceiling((c.Z + c.Radius - north) / TexelMetres));
            uint own = SplitMix.Mix(0x77C1u, (uint)(int)(c.X * 8f), (uint)(int)(c.Z * 8f));
            float shade = 0.9f + 0.2f * (own & 255) / 255f;
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    float px = west + (x + 0.5f) * TexelMetres - c.X, pz = north + (z + 0.5f) * TexelMetres - c.Z;
                    float away = MathF.Sqrt(px * px + pz * pz) / c.Radius;
                    if (away > 1f) continue;
                    int i = z * Texels + x;
                    if (Hidden(i)) continue;
                    float rise = c.Height * (c.Pointed ? 1f - 0.88f * away : 0.30f + 0.70f * MathF.Sqrt(1f - away * away));
                    if (floor[i] + rise <= heights[i]) continue;
                    heights[i] = floor[i] + rise;
                    colours[i] = Tint(c.Colour, shade * (1.10f - 0.26f * away));
                    marks[i] = new Color((byte)0, (byte)0, (byte)200, (byte)255);
                }
        }
    }

    /// <summary>
    /// A wall as good as upright covers no texel's middle, which left a pit a texel wide along a cliff and down a chunk's
    /// border: a texel nothing of the land was found over takes what its nearest neighbours are, a ring at a time. What is
    /// solid rock under a ceiling (the land is over it) isn't touched.
    /// </summary>
    private static void FillTheGaps(float[] heights, float[] highest, OpenCover[] cover)
    {
        var gaps = new System.Collections.Generic.List<int>();
        for (int i = 0; i < heights.Length; i++) if (float.IsNegativeInfinity(highest[i])) gaps.Add(i);
        var found = new System.Collections.Generic.List<(int At, float Height, OpenCover Cover)>();
        for (int ring = 0; ring < 6 && gaps.Count > 0; ring++)
        {
            found.Clear();
            foreach (int i in gaps)
            {
                int x = i % Texels, z = i / Texels, near = 0;
                float sum = 0f;
                var of = OpenCover.Grass;
                for (int dz = -1; dz <= 1; dz++)
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        if (x + dx < 0 || z + dz < 0 || x + dx >= Texels || z + dz >= Texels) continue;
                        int n = (z + dz) * Texels + x + dx;
                        if (float.IsNegativeInfinity(heights[n])) continue;
                        sum += heights[n];
                        if (near++ == 0) of = cover[n];
                    }
                if (near > 0) found.Add((i, sum / near, of));
            }
            if (found.Count == 0) break;
            foreach (var (at, height, of) in found) (heights[at], highest[at], cover[at]) = (height, height, of);
            gaps.RemoveAll(i => !float.IsNegativeInfinity(heights[i]));
        }
    }

    private static bool Edge(OpenCover[] cover, float[] heights, int x, int z)
    {
        var own = cover[z * Texels + x];
        for (int k = 0; k < 4; k++)
        {
            int nx = x + (k == 0 ? 1 : k == 1 ? -1 : 0), nz = z + (k == 2 ? 1 : k == 3 ? -1 : 0);
            if (nx < 0 || nz < 0 || nx >= Texels || nz >= Texels) continue;
            int n = nz * Texels + nx;
            if (!float.IsNegativeInfinity(heights[n]) && cover[n] is not (OpenCover.Path or OpenCover.Paving) && cover[n] != own) return true;
        }
        return false;
    }

    private static Color Tint(Color c, float by) => new((byte)Math.Clamp(c.R * by, 0f, 255f), (byte)Math.Clamp(c.G * by, 0f, 255f), (byte)Math.Clamp(c.B * by, 0f, 255f), c.A);

    private static Color WaterColour(float deep, Color bed)
    {
        var shallow = new Color(126, 214, 214, 255);
        var middle = new Color(66, 160, 216, 255);
        var far = new Color(38, 100, 176, 255);
        if (deep < 0.5f) return PixelCanvas.Mix(bed, shallow, 0.45f + deep * 0.9f);
        return deep < 2f ? PixelCanvas.Mix(shallow, middle, (deep - 0.5f) / 1.5f) : PixelCanvas.Mix(middle, far, Math.Min(1f, (deep - 2f) / 6f));
    }

    /// <summary>A cover in the little map's own colours, with a painter's grain.</summary>
    internal static Color CoverColour(OpenCover cover, uint grain)
    {
        float by = 0.96f + 0.08f * (grain & 255) / 255f;
        bool speck = (grain >> 8) % 23 == 0;
        var colour = cover switch
        {
            OpenCover.Grass => speck ? new Color(150, 206, 104, 255) : new Color(124, 190, 92, 255),
            OpenCover.GrassLight => speck ? new Color(246, 226, 132, 255) : new Color(150, 206, 108, 255),
            OpenCover.GrassDeep => speck ? new Color(112, 176, 92, 255) : new Color(88, 158, 82, 255),
            OpenCover.Path => new Color(234, 212, 164, 255),
            OpenCover.Rock or OpenCover.ClimbableRock => new Color(170, 158, 144, 255),
            OpenCover.RockDark => new Color(134, 126, 124, 255),
            OpenCover.CaveFloor => new Color(176, 156, 134, 255),
            OpenCover.Highland => new Color(178, 184, 128, 255),
            OpenCover.Sand => new Color(244, 226, 172, 255),
            OpenCover.Snow => new Color(240, 246, 252, 255),
            OpenCover.Mud => new Color(146, 124, 96, 255),
            OpenCover.Paving => new Color(216, 208, 196, 255),
            OpenCover.Salt => new Color(236, 226, 230, 255),
            OpenCover.Ice => new Color(192, 230, 244, 255),
            _ => new Color(190, 184, 150, 255)
        };
        return Tint(colour, by);
    }

    // The rim's ribbon -------------------------------------------------------------------------------------------------

    /// <summary>
    /// The ribbon round the little map in a region's own pattern (style guide, "The little map", "The rim"): nine rows of
    /// stitches, as long as one repeat of it, its ground and its threads. Our own: Carpathia's red and black cross stitch
    /// on linen, Paldea's glazed tiles, Galar's tartan, Kitakami's waves, the Terarium's hexagons, the islands' knots and ice.
    /// </summary>
    public static (string[] Rows, IReadOnlyDictionary<char, Color> Threads, Color Ground, Color Edge) RibbonOf(string map, string region)
    {
        static Color C(int r, int g, int b) => new((byte)r, (byte)g, (byte)b, (byte)255);
        return map switch
        {
            "Kitakami" => (Waves, new Dictionary<char, Color> { ['a'] = C(232, 236, 232), ['b'] = C(206, 66, 54) }, C(40, 62, 110), C(226, 190, 104)),
            "Terarium" => (Cells, new Dictionary<char, Color> { ['a'] = C(120, 232, 236), ['b'] = C(250, 252, 252) }, C(22, 74, 110), C(150, 222, 232)),
            "IsleOfArmor" => (Knots, new Dictionary<char, Color> { ['a'] = C(238, 210, 120), ['b'] = C(252, 246, 224) }, C(44, 104, 74), C(232, 200, 110)),
            "CrownTundra" => (Crystals, new Dictionary<char, Color> { ['a'] = C(120, 176, 226), ['b'] = C(70, 104, 176) }, C(234, 244, 252), C(150, 186, 222)),
            _ => region switch
            {
                "Carpathia" => (Stitches, new Dictionary<char, Color> { ['a'] = C(198, 36, 46), ['b'] = C(34, 28, 36) }, C(250, 244, 230), C(156, 30, 40)),
                "Paldea" => (Tiles, new Dictionary<char, Color> { ['a'] = C(40, 92, 178), ['b'] = C(240, 172, 58) }, C(250, 248, 240), C(232, 148, 46)),
                "Galar" => (Tartan, new Dictionary<char, Color> { ['a'] = C(30, 50, 96), ['b'] = C(246, 236, 214), ['c'] = C(236, 190, 80) }, C(176, 40, 62), C(226, 184, 92)),
                _ => (Knots, new Dictionary<char, Color> { ['a'] = C(240, 200, 96), ['b'] = C(255, 255, 255) }, C(52, 64, 96), C(226, 190, 104))
            }
        };
    }

    private static readonly string[] Stitches =
    {
        "b...b...b...b...b...b...",
        ".b.b.b.b.b.b.b.b.b.b.b.b",
        "..b....a....b...a.a...b.",
        "......aaa......aaaaa....",
        "..a..aa.aa..a...aaa...a.",
        "......aaa......aaaaa....",
        "..b....a....b...a.a...b.",
        ".b.b.b.b.b.b.b.b.b.b.b.b",
        "b...b...b...b...b...b..."
    };

    private static readonly string[] Tiles =
    {
        "aaaaaaaaaaaaaaaaaa",
        "a...b...aa..a.a..a",
        "a..bbb..aa.a.b.a.a",
        "a.bb.bb.aaa.bbb.aa",
        "abb.a.bbaa.bb.bb.a",
        "a.bb.bb.aaa.bbb.aa",
        "a..bbb..aa.a.b.a.a",
        "a...b...aa..a.a..a",
        "aaaaaaaaaaaaaaaaaa"
    };

    private static readonly string[] Tartan =
    {
        "aa..c..aaaa.b.aa",
        "aa..c..aaaa.b.aa",
        ".a.a.a.a.a.a.a.a",
        "bb..c..bbbb.b.bb",
        "cc.cccc.cccccc.c",
        "bb..c..bbbb.b.bb",
        ".a.a.a.a.a.a.a.a",
        "aa..c..aaaa.b.aa",
        "aa..c..aaaa.b.aa"
    };

    private static readonly string[] Waves =
    {
        "....aaaa....................",
        "..aa....aa.......bb.........",
        ".a..aaaa..a.....bbbb........",
        "a..a....a..a....bbbb....aaaa",
        "..a..aa..a..a....bb...aa....",
        ".a..a..a..a..aa.....aa..aaaa",
        "a..a.aa.a..a...aaaaa..aa....",
        "..a.a..a.a..aa......aa..aaaa",
        ".a.a.aa.a.a...aaaaaa..aa...."
    };

    private static readonly string[] Cells =
    {
        "..aaaa....aaaa..",
        ".a....a..a....a.",
        "a......aa......a",
        "a..bb..aa......a",
        "a..bb..aa..aa..a",
        "a......aa......a",
        "a......aa......a",
        ".a....a..a....a.",
        "..aaaa....aaaa.."
    };

    private static readonly string[] Knots =
    {
        "aaaaaaaaaaaaaaaa",
        "................",
        "..aaa......aaa..",
        ".a...a.bb.a...a.",
        "a..b..a..a..b..a",
        ".a...a.bb.a...a.",
        "..aaa......aaa..",
        "................",
        "aaaaaaaaaaaaaaaa"
    };

    private static readonly string[] Crystals =
    {
        "a.......a.......",
        ".a..b..a...a....",
        "..a.b.a...aaa...",
        "....b....a.a.a..",
        ".bbbbbbb..aba...",
        "....b....a.a.a..",
        "..a.b.a...aaa...",
        ".a..b..a...a....",
        "a.......a......."
    };

    /// <summary>The ribbon painted, a texel a stitch.</summary>
    public static (Color[] Texels, int Width, int Height) PaintRibbon(string map, string region)
    {
        var (rows, threads, ground, _) = RibbonOf(map, region);
        int w = rows[0].Length, h = rows.Length;
        var texels = new Color[w * h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                texels[y * w + x] = threads.TryGetValue(rows[y][x], out var thread) ? thread : ground;
        return (texels, w, h);
    }
}
