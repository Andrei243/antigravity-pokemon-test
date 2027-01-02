using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>What a cave is cut into (style guide, "Caves", "Kinds of cave").</summary>
internal enum CaveKind { Stone, Earth, Crystal, Ice, Sea, Fire, Hall, Moss, Ruin, Timber }

/// <summary>A cave's stone in its shades: its floor, the dark top of its rock with the lit edge, and the face of its walls.</summary>
internal sealed record CaveStone(
    Color Floor, Color Patch, Color Rim, Color Mark,
    Color Top, Color TopPatch, Color TopRim, Color TopMark,
    Color FaceTop, Color FaceLit, Color Face, Color FaceDeep, Color FaceCrack);

/// <summary>
/// The kinds of cave of the grid's regions and which cave is which (style guide, "Caves", "Kinds of cave"): the picture's
/// alone, by the cave's own key, never a tile, a rule or a word of the data. GPU-free.
/// </summary>
internal static class CaveKinds
{
    // The first of these a cave's key holds says what it is cut into; a cave none of them names is plain stone
    internal static readonly (string Part, CaveKind Kind)[] Table =
    {
        // Built things first, whatever stands in their names besides
        ("bell_tower", CaveKind.Timber),
        ("solaceon_ruins", CaveKind.Ruin), ("celestic_town_cave", CaveKind.Ruin), ("tanoby", CaveKind.Ruin), ("dotted_hole", CaveKind.Ruin),
        ("relic_", CaveKind.Ruin), ("underground_ruins", CaveKind.Ruin), ("abyssal_ruins", CaveKind.Ruin), ("mirage_tower", CaveKind.Ruin), ("sky_pillar", CaveKind.Ruin),
        ("sealed_chamber", CaveKind.Ruin), ("desert_ruins", CaveKind.Ruin), ("desert_underpass", CaveKind.Ruin), ("ancient_tomb", CaveKind.Ruin),
        ("iron_chamber", CaveKind.Ruin), ("rock_peak_chamber", CaveKind.Ruin), ("embedded_tower", CaveKind.Ruin), ("ruin_maniac", CaveKind.Earth),
        // Ice
        ("snowpoint_temple", CaveKind.Ice), ("ice_path", CaveKind.Ice), ("icefall_cave", CaveKind.Ice), ("seafoam", CaveKind.Ice), ("ice_room", CaveKind.Ice),
        ("iceberg_chamber", CaveKind.Ice), ("island_cave", CaveKind.Ice), ("twist_mountain", CaveKind.Ice), ("giant_chasm", CaveKind.Ice),
        // Fire
        ("mt_ember", CaveKind.Fire), ("ember_spa", CaveKind.Fire), ("fiery_path", CaveKind.Fire), ("magma_hideout", CaveKind.Fire), ("scorched_slab", CaveKind.Fire),
        ("terra_cave", CaveKind.Fire), ("stark_mountain", CaveKind.Fire), ("moltres_chamber", CaveKind.Fire), ("reversal_mountain", CaveKind.Fire),
        // The sea's
        ("whirl_islands", CaveKind.Sea), ("shoal_cave", CaveKind.Sea), ("seafloor_cavern", CaveKind.Sea), ("marine_cave", CaveKind.Sea), ("navel_rock", CaveKind.Sea),
        ("slowpoke_well", CaveKind.Sea), ("tohjo_falls", CaveKind.Sea), ("dragons_den", CaveKind.Sea), ("seaside_cave", CaveKind.Sea), ("wellspring_cave", CaveKind.Sea),
        ("clay_tunnel", CaveKind.Sea), ("cliff_", CaveKind.Sea), ("ravaged_path", CaveKind.Sea), ("abandoned_ship", CaveKind.Sea), ("castelia_sewers", CaveKind.Sea),
        // Crystals in the rock
        ("mt_coronet", CaveKind.Crystal), ("acuity_cavern", CaveKind.Crystal), ("valor_cavern", CaveKind.Crystal), ("verity_cavern", CaveKind.Crystal),
        ("cerulean_cave", CaveKind.Crystal), ("mt_moon", CaveKind.Crystal), ("mount_moon", CaveKind.Crystal), ("mount_silver_cave", CaveKind.Crystal),
        ("meteor_falls", CaveKind.Crystal), ("cave_of_origin", CaveKind.Crystal), ("chargestone_cave", CaveKind.Crystal), ("cave_of_being", CaveKind.Crystal),
        // Moss and roots
        ("union_cave", CaveKind.Moss), ("altering_cave", CaveKind.Moss), ("artisan_cave", CaveKind.Moss), ("lost_cave", CaveKind.Moss), ("southern_island", CaveKind.Moss),
        ("viridian_forest", CaveKind.Moss), ("dreamyard", CaveKind.Moss), ("guidance_chamber", CaveKind.Moss), ("mistralton_cave", CaveKind.Moss),
        // Kalos's and Alola's
        ("reflection_cave", CaveKind.Crystal), ("glittering_cave", CaveKind.Crystal), ("ten_carat_hill", CaveKind.Crystal), ("frost_cavern", CaveKind.Ice), ("mount_lanakila", CaveKind.Ice),
        ("seaward_cave", CaveKind.Sea), ("sea_spirits_den", CaveKind.Sea), ("verdant_cavern", CaveKind.Moss), ("terminus_cave", CaveKind.Earth), ("vast_poni_canyon", CaveKind.Earth), ("sandy_cave", CaveKind.Earth),
        ("ancient_poni_path", CaveKind.Ruin), ("chamber_of_emptiness", CaveKind.Ruin),
        // Halls before a League
        ("victory_road", CaveKind.Hall),
        // Earth and ore
        ("oreburgh_", CaveKind.Earth), ("iron_island", CaveKind.Earth), ("wayward_cave", CaveKind.Earth), ("underground", CaveKind.Earth), ("diglett", CaveKind.Earth),
        ("rock_tunnel", CaveKind.Earth), ("dunsparce_tunnel", CaveKind.Earth), ("rusturf_tunnel", CaveKind.Earth)
    };

    /// <summary>What a cave is cut into.</summary>
    public static CaveKind Of(Map map)
    {
        string key = map.Name;
        foreach (var area in map.Areas)
            if (area.Key.Length > 0) { key = area.Key; break; }
        return OfKey(key);
    }

    /// <summary>The same by the key of its area.</summary>
    public static CaveKind OfKey(string key)
    {
        foreach (var (part, kind) in Table)
            if (key.Contains(part, StringComparison.OrdinalIgnoreCase)) return kind;
        return CaveKind.Stone;
    }

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Dictionary<CaveKind, CaveStone> Stones = new()
    {
        [CaveKind.Stone] = new(Rgb(112, 100, 104), Rgb(130, 118, 120), Rgb(74, 66, 80), Rgb(82, 72, 84), Rgb(40, 35, 46), Rgb(46, 40, 52), Rgb(104, 94, 110), Rgb(30, 26, 36),
            Rgb(202, 192, 188), Rgb(166, 156, 156), Rgb(136, 126, 132), Rgb(98, 90, 102), Rgb(64, 57, 72)),
        [CaveKind.Earth] = new(Rgb(142, 112, 86), Rgb(160, 129, 100), Rgb(94, 72, 58), Rgb(108, 83, 64), Rgb(46, 35, 32), Rgb(54, 42, 37), Rgb(132, 102, 78), Rgb(34, 25, 24),
            Rgb(220, 184, 142), Rgb(184, 146, 110), Rgb(152, 117, 88), Rgb(108, 81, 65), Rgb(72, 53, 47)),
        [CaveKind.Crystal] = new(Rgb(100, 104, 134), Rgb(116, 122, 154), Rgb(64, 66, 98), Rgb(74, 78, 112), Rgb(32, 33, 56), Rgb(38, 40, 66), Rgb(102, 112, 164), Rgb(24, 23, 42),
            Rgb(186, 198, 234), Rgb(146, 158, 202), Rgb(112, 122, 166), Rgb(78, 84, 126), Rgb(50, 52, 86)),
        [CaveKind.Ice] = new(Rgb(150, 176, 206), Rgb(170, 196, 222), Rgb(106, 134, 174), Rgb(124, 150, 188), Rgb(50, 68, 102), Rgb(58, 78, 114), Rgb(164, 196, 230), Rgb(38, 52, 82),
            Rgb(226, 238, 250), Rgb(192, 216, 240), Rgb(150, 184, 220), Rgb(106, 142, 190), Rgb(74, 106, 156)),
        [CaveKind.Sea] = new(Rgb(94, 114, 118), Rgb(110, 132, 132), Rgb(58, 76, 88), Rgb(68, 88, 98), Rgb(26, 39, 50), Rgb(32, 47, 58), Rgb(88, 126, 134), Rgb(19, 29, 38),
            Rgb(172, 202, 194), Rgb(130, 162, 158), Rgb(98, 128, 130), Rgb(68, 94, 102), Rgb(44, 64, 76)),
        [CaveKind.Fire] = new(Rgb(104, 92, 94), Rgb(120, 106, 104), Rgb(62, 52, 58), Rgb(76, 64, 68), Rgb(36, 29, 34), Rgb(43, 34, 39), Rgb(112, 84, 80), Rgb(26, 20, 25),
            Rgb(190, 164, 156), Rgb(148, 126, 124), Rgb(114, 97, 100), Rgb(78, 65, 72), Rgb(48, 38, 46)),
        [CaveKind.Hall] = new(Rgb(130, 122, 116), Rgb(148, 140, 130), Rgb(82, 74, 74), Rgb(96, 87, 84), Rgb(42, 38, 46), Rgb(49, 44, 52), Rgb(164, 142, 106), Rgb(31, 27, 35),
            Rgb(232, 216, 182), Rgb(194, 178, 150), Rgb(160, 145, 127), Rgb(114, 101, 97), Rgb(76, 66, 71)),
        [CaveKind.Moss] = new(Rgb(100, 106, 90), Rgb(116, 124, 100), Rgb(62, 68, 60), Rgb(76, 82, 68), Rgb(31, 39, 36), Rgb(38, 48, 42), Rgb(98, 122, 88), Rgb(22, 28, 27),
            Rgb(188, 200, 154), Rgb(146, 158, 122), Rgb(112, 122, 100), Rgb(78, 88, 76), Rgb(50, 58, 54)),
        [CaveKind.Ruin] = new(Rgb(168, 143, 107), Rgb(182, 157, 120), Rgb(118, 97, 72), Rgb(134, 111, 82), Rgb(52, 42, 36), Rgb(60, 49, 41), Rgb(162, 135, 96), Rgb(38, 30, 27),
            Rgb(232, 206, 160), Rgb(200, 172, 128), Rgb(170, 142, 104), Rgb(122, 100, 77), Rgb(84, 67, 56)),
        [CaveKind.Timber] = new(Rgb(118, 78, 50), Rgb(130, 88, 57), Rgb(74, 46, 32), Rgb(88, 56, 38), Rgb(48, 30, 26), Rgb(56, 35, 30), Rgb(150, 104, 62), Rgb(35, 21, 20),
            Rgb(214, 158, 92), Rgb(178, 120, 70), Rgb(146, 92, 56), Rgb(100, 61, 41), Rgb(62, 37, 29))
    };

    public static CaveStone StoneOf(CaveKind kind) => Stones[kind];

    /// <summary>The light a cave's own things throw on the rock round them.</summary>
    public static Color GlowOf(CaveKind kind) => kind switch
    {
        CaveKind.Crystal => Rgb(96, 128, 250), CaveKind.Ice => Rgb(120, 190, 250), CaveKind.Sea => Rgb(60, 190, 190), CaveKind.Moss => Rgb(110, 220, 120),
        CaveKind.Fire => Rgb(250, 110, 40), CaveKind.Stone => Rgb(150, 110, 240), _ => Rgb(255, 170, 80)
    };

    // ------------------------------------------------------------------ what stands in one

    /// <summary>What stands on a cave's rock and at the foot of its walls: a cell of <see cref="CaveArt.Things"/>.</summary>
    internal enum Thing { Spire, Spires, Stubs, Rubble, Cluster, Shards, Caps, Fern, Bones, Torch, Pebbles }

    /// <summary>A thing standing somewhere in a cave: which, at a place on the map (x its left edge; it is a tile wide and one and a half tall), which way round, and whether it glows.</summary>
    internal readonly record struct Standing(Thing Thing, float X, float Z, bool Mirrored, bool Glows);

    /// <summary>What a kind of cave has on its rock, by how likely each is, and what it has at the foot of its walls.</summary>
    private static (Thing Thing, float Share)[] OnRock(CaveKind kind) => kind switch
    {
        CaveKind.Crystal => new[] { (Thing.Cluster, 0.35f), (Thing.Stubs, 0.25f), (Thing.Spire, 0.2f), (Thing.Spires, 0.2f) },
        CaveKind.Ice => new[] { (Thing.Cluster, 0.45f), (Thing.Spires, 0.25f), (Thing.Stubs, 0.3f) },
        CaveKind.Sea => new[] { (Thing.Stubs, 0.35f), (Thing.Spire, 0.25f), (Thing.Spires, 0.25f), (Thing.Cluster, 0.15f) },
        CaveKind.Fire => new[] { (Thing.Stubs, 0.35f), (Thing.Rubble, 0.35f), (Thing.Spire, 0.3f) },
        CaveKind.Moss => new[] { (Thing.Fern, 0.55f), (Thing.Rubble, 0.2f), (Thing.Stubs, 0.25f) },
        CaveKind.Hall => new[] { (Thing.Stubs, 0.35f), (Thing.Rubble, 0.35f), (Thing.Spires, 0.3f) },
        CaveKind.Earth => new[] { (Thing.Rubble, 0.6f), (Thing.Stubs, 0.4f) },
        CaveKind.Ruin => new[] { (Thing.Rubble, 1f) },
        CaveKind.Timber => Array.Empty<(Thing, float)>(),
        _ => new[] { (Thing.Stubs, 0.4f), (Thing.Spires, 0.3f), (Thing.Spire, 0.15f), (Thing.Rubble, 0.15f) }
    };

    private static (Thing Thing, float Share)[] AtFoot(CaveKind kind) => kind switch
    {
        CaveKind.Crystal or CaveKind.Ice => new[] { (Thing.Shards, 0.6f), (Thing.Pebbles, 0.4f) },
        CaveKind.Sea => new[] { (Thing.Caps, 0.45f), (Thing.Pebbles, 0.4f), (Thing.Shards, 0.15f) },
        CaveKind.Moss => new[] { (Thing.Caps, 0.4f), (Thing.Fern, 0.45f), (Thing.Pebbles, 0.15f) },
        CaveKind.Earth => new[] { (Thing.Pebbles, 0.7f), (Thing.Bones, 0.1f), (Thing.Caps, 0.2f) },
        CaveKind.Ruin => new[] { (Thing.Pebbles, 0.85f), (Thing.Bones, 0.15f) },
        CaveKind.Timber => Array.Empty<(Thing, float)>(),
        CaveKind.Stone => new[] { (Thing.Pebbles, 0.55f), (Thing.Caps, 0.35f), (Thing.Bones, 0.1f) },
        _ => new[] { (Thing.Pebbles, 0.9f), (Thing.Bones, 0.1f) }
    };

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static Thing Pick((Thing Thing, float Share)[] from, float roll)
    {
        foreach (var (thing, share) in from)
        {
            if (roll < share) return thing;
            roll -= share;
        }
        return from[^1].Thing;
    }

    /// <summary>Whether a tile is a cave's rock: nothing walked, built or read.</summary>
    internal static bool IsRock(Map map, int x, int y) => map.InBounds(x, y) && map.GetGroundTile(x, y) == TileType.CaveWall && map.IsSolid(x, y)
        && !FieldMovement.IsRockFace(map.BehaviourAt(x, y));

    /// <summary>Whether a tile is open floor of a cave's own ground.</summary>
    internal static bool IsFloor(Map map, int x, int y) => map.InBounds(x, y) && !map.IsSolid(x, y) && map.GetGroundTile(x, y) is TileType.CaveFloor or TileType.Rock or TileType.Dirt;

    /// <summary>
    /// What stands on a tile of a cave, or null (style guide, "Caves", "What stands in a cave"). On the rock only where nobody
    /// walks for three tiles north of it, whom it would hide; at the foot of a wall only what is lower than a shoe's top;
    /// and a torch on a wall of the halls that have them, every sixth tile along.
    /// </summary>
    public static Standing? On(Map map, CaveKind kind, int x, int y)
    {
        if (IsRock(map, x, y))
        {
            // They stand in clumps, a few tiles across with bare rock between
            float roll = Rand(x, y, 701);
            if (roll > 0.42f || roll > (SoftCanvas.Noise(x / 4.3f, y / 3.7f, 706) - 0.52f) * 1.5f) return null;
            var kinds = OnRock(kind);
            if (kinds.Length == 0) return null;
            for (int up = 1; up <= 3; up++) if (map.InBounds(x, y - up) && !IsRock(map, x, y - up)) return null;
            var thing = Pick(kinds, Rand(x, y, 702));
            return new Standing(thing, OnGrid(x + (Rand(x, y, 704) - 0.5f) * 0.5f), OnGrid(y + 0.5f + (Rand(x, y, 705) - 0.5f) * 0.6f), Rand(x, y, 703) < 0.5f, thing == Thing.Cluster);
        }
        if (!IsFloor(map, x, y) || !IsRock(map, x, y - 1) || map.WarpsAt(x, y).Any()) return null;
        if (HasTorch(map, kind, x, y)) return new Standing(Thing.Torch, x, y + 0.03f, false, true);
        var foot = AtFoot(kind);
        if (foot.Length == 0 || Rand(x, y, 711) > 0.3f) return null;
        var small = Pick(foot, Rand(x, y, 712));
        return new Standing(small, OnGrid(x + (Rand(x, y, 713) - 0.5f) * 0.5f), y + 0.14f, Rand(x, y, 714) < 0.5f, small is Thing.Shards or Thing.Caps);
    }

    private static float OnGrid(float at) => MathF.Round(at * 32f) / 32f;

    /// <summary>Whether a torch burns on the wall north of a floor tile: in a League's hall and in the ruins, every sixth tile along, where the wall stands its full height.</summary>
    public static bool HasTorch(Map map, CaveKind kind, int x, int y)
    {
        if (kind is not (CaveKind.Hall or CaveKind.Ruin or CaveKind.Timber) || ((x * 7 + y * 3) % 6 + 6) % 6 != 2) return false;
        if (!IsRock(map, x, y - 1) || !map.InBounds(x, y) || map.IsSolid(x, y) || map.WarpsAt(x, y).Any() || map.WarpsAt(x, y - 1).Any()) return false;
        return Relief.At(map, x + 0.5f, y - 0.5f) - Relief.At(map, x + 0.5f, y + 0.5f) >= 1.4f;
    }
}

/// <summary>The caves' art: the natural face of each kind's walls and what stands in it (style guide, "Caves"). GPU-free.</summary>
internal static class CaveArt
{
    public const int Cell = 32, CellTall = 48;

    /// <summary>How many texels over its foot a torch's bowl is, where its flame stands.</summary>
    public const int TorchBowl = 23;
    public static readonly int Cells = Enum.GetValues<CaveKinds.Thing>().Length;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    /// <summary>
    /// The face of a natural cave's walls, as large as <see cref="NatureArt.RockFace"/> and laid as it is: boulders and slabs
    /// of uneven size pressed together, each lit along its top and left and shaded at its foot, dark seams between them. It
    /// repeats every two tiles along and every forty-eight rows down under its cap.
    /// </summary>
    public static PixelCanvas Face(CaveKind kind)
    {
        const int w = 32 * NatureArt.RockFaceTiles, cap = NatureArt.FaceCap, body = NatureArt.FaceBody, h = cap + body;
        var s = CaveKinds.StoneOf(kind);
        var c = new PixelCanvas(w, h);
        // The seeds of the slabs: a column every thirteen texels or so, a course every twelve rows, each pushed about
        const int cols = 4, rows = 5;
        float stepX = w / (float)cols, stepY = body / (float)rows;
        (float X, float Y) Seed(int col, int row)
        {
            int cc = ((col % cols) + cols) % cols, rr = ((row % rows) + rows) % rows;
            return ((col + 0.5f + (rr % 2) * 0.5f + (Rand(cc, rr, 721) - 0.5f) * 0.7f) * stepX, (row + 0.5f + (Rand(cc, rr, 722) - 0.5f) * 0.6f) * stepY);
        }
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                // The cap is the last sixteen rows of the body over again, so a face of any height joins
                float py = y < cap ? y - cap + body : y - cap;
                int col0 = (int)MathF.Floor(x / stepX), row0 = (int)MathF.Floor(py / stepY);
                float best = 1e9f, second = 1e9f, bx = 0, by = 0;
                int bc = 0, br = 0;
                for (int row = row0 - 2; row <= row0 + 2; row++)
                    for (int col = col0 - 2; col <= col0 + 2; col++)
                    {
                        var (sx, sy) = Seed(col, row);
                        // Slabs lie broader than they are tall
                        float dx = (x - sx) * 0.6f, dy = (py - sy) * 1.1f, d = MathF.Sqrt(dx * dx + dy * dy);
                        if (d < best) { second = best; best = d; bx = x - sx; by = py - sy; bc = ((col % cols) + cols) % cols; br = ((row % rows) + rows) % rows; }
                        else if (d < second) second = d;
                    }
                float seam = second - best;
                Color col1;
                if (y == 0) col1 = s.FaceTop;
                else
                {
                    float tone = Rand(bc, br, 723);
                    var body1 = tone < 0.35f ? PixelCanvas.Mix(s.Face, s.FaceDeep, 0.3f) : tone > 0.75f ? PixelCanvas.Mix(s.Face, s.FaceLit, 0.25f) : s.Face;
                    // Dark only where a slab overhangs the one under it; beside its neighbours a thin seam, and its top catches the light
                    if (seam < 1.3f && by > 1.5f) col1 = s.FaceCrack;
                    else if (seam < 3.4f && by > 1f) col1 = s.FaceDeep;
                    else if (seam < 0.9f) col1 = s.FaceDeep;
                    else if (seam < 3f && by < -1.5f) col1 = s.FaceLit;
                    else col1 = body1;
                }
                c.SetRaw(x, y, col1);
            }
        return c;
    }

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>
    /// What stands in a kind of cave, a cell of 32 by 48 to each <see cref="CaveKinds.Thing"/>, its foot on the cell's last row:
    /// spires of the cave's own stone, broken rock, crystals, caps, ferns, bones and a torch's bracket.
    /// </summary>
    public static PixelCanvas Things(CaveKind kind)
    {
        var s = CaveKinds.StoneOf(kind);
        var c = new PixelCanvas(Cell * Cells, CellTall);
        int ox = 0;
        void Dot(int x, int y, Color col) { if (x is >= 0 and < Cell && y is >= 0 and < CellTall) c.SetRaw(ox + x, y, col); }
        // A stalagmite: a blunt cone that flares into the rock at its foot, lit down its left, dark down its right, wet at its tip
        void Spire(int middle, int tall, float foot)
        {
            for (int up = 0; up < tall; up++)
            {
                float t = up / (float)tall, half = 1.2f + (foot - 1.2f) * (0.45f * MathF.Pow(1f - t, 5f) + 0.55f * (1f - t)), lean = 0.6f * MathF.Sin(up * 0.23f + middle);
                int y = CellTall - 1 - up;
                for (int x = (int)MathF.Ceiling(middle + lean - half); x <= middle + lean + half; x++)
                {
                    float u = (x - middle - lean) / half;
                    Dot(x, y, t > 0.93f || u < -0.4f ? s.FaceLit : u > 0.72f ? s.FaceCrack : u > 0.2f ? s.FaceDeep : s.Face);
                }
            }
            Dot(middle, CellTall - tall, s.FaceTop); Dot(middle + 1, CellTall - tall, s.FaceTop);
        }
        void Boulder(int middle, int y, int half, int tall)
        {
            for (int up = 0; up < tall; up++)
            {
                float v = up / (float)tall, wide = half * MathF.Sqrt(MathF.Max(0.05f, 1f - v * v));
                for (int x = (int)MathF.Ceiling(middle - wide); x <= middle + wide; x++)
                {
                    float u = (x - middle) / wide;
                    Dot(x, y - up, u + (1f - v) * 0.7f < -0.05f || v > 0.8f ? s.FaceLit : u > 0.45f || v < 0.18f ? s.FaceDeep : s.Face);
                }
            }
        }
        // A crystal: a prism standing or leaning, its left face light, its right dark, its tip cut
        var (gemLight, gem, gemDark) = kind switch
        {
            CaveKind.Ice => (Rgb(240, 250, 255), Rgb(176, 222, 250), Rgb(112, 168, 226)),
            CaveKind.Sea => (Rgb(196, 250, 236), Rgb(92, 206, 196), Rgb(44, 138, 150)),
            CaveKind.Stone => (Rgb(236, 214, 255), Rgb(172, 128, 238), Rgb(108, 74, 180)),
            CaveKind.Fire => (Rgb(255, 214, 150), Rgb(248, 132, 62), Rgb(178, 62, 44)),
            _ => (Rgb(214, 232, 255), Rgb(116, 158, 250), Rgb(66, 94, 200))
        };
        void Crystal(float foot, float lean, int tall, float half)
        {
            for (int up = 0; up < tall; up++)
            {
                float t = up / (float)tall, x0 = foot + lean * up, w0 = t < 0.72f ? half : half * (1f - (t - 0.72f) / 0.28f);
                for (int x = (int)MathF.Ceiling(x0 - w0); x <= x0 + w0; x++)
                    Dot(x, CellTall - 1 - up, x < x0 - w0 * 0.25f ? gemLight : x < x0 + w0 * 0.35f ? gem : gemDark);
            }
        }
        foreach (var thing in Enum.GetValues<CaveKinds.Thing>())
        {
            ox = (int)thing * Cell;
            switch (thing)
            {
                case CaveKinds.Thing.Spire: Spire(14, 34, 10f); Spire(25, 11, 5.5f); break;
                case CaveKinds.Thing.Spires: Spire(20, 27, 8f); Spire(9, 18, 7f); Spire(27, 9, 4.5f); break;
                case CaveKinds.Thing.Stubs: Spire(11, 12, 8f); Spire(22, 8, 7f); break;
                case CaveKinds.Thing.Rubble: Boulder(12, 47, 10, 13); Boulder(24, 47, 7, 8); Boulder(17, 38, 6, 8); break;
                case CaveKinds.Thing.Cluster:
                    Crystal(9f, -0.22f, 20, 3.2f); Crystal(24f, 0.24f, 18, 3f); Crystal(13f, -0.06f, 31, 4f); Crystal(20f, 0.08f, 36, 4.2f); Crystal(16f, 0f, 14, 3f);
                    break;
                case CaveKinds.Thing.Shards: Crystal(10f, -0.2f, 8, 1.8f); Crystal(14f, 0f, 12, 2.2f); Crystal(18f, 0.22f, 7, 1.6f); break;
                case CaveKinds.Thing.Caps:
                {
                    // Three caps on pale stems, each a dome with a lit crown and spots
                    var (capLight, cap, capDark) = kind == CaveKind.Sea ? (Rgb(170, 250, 240), Rgb(70, 196, 200), Rgb(38, 126, 146)) : kind == CaveKind.Moss ? (Rgb(206, 250, 170), Rgb(112, 206, 108), Rgb(58, 136, 82)) : (Rgb(236, 208, 255), Rgb(172, 120, 226), Rgb(108, 72, 160));
                    foreach (var (mx, tall, half) in new[] { (8, 7, 4), (17, 11, 5), (25, 6, 3) })
                    {
                        for (int up = 0; up < tall; up++) { Dot(mx, 47 - up, Rgb(226, 220, 206)); Dot(mx + 1, 47 - up, Rgb(176, 168, 160)); }
                        for (int up = 0; up < half; up++)
                            for (int x = -half + up; x <= half - up + 1; x++) Dot(mx + x, 47 - tall - up, up == 0 ? capDark : x < 0 ? capLight : cap);
                    }
                    break;
                }
                case CaveKinds.Thing.Fern:
                {
                    var (light, leaf, dark) = (Rgb(150, 206, 112), Rgb(92, 158, 84), Rgb(54, 106, 68));
                    for (int blade = 0; blade < 7; blade++)
                    {
                        float lean = (blade - 3) / 3f;
                        int tall = 14 - Math.Abs(blade - 3) * 2;
                        for (int up = 0; up < tall; up++)
                        {
                            float x = 16 + lean * (up * 0.75f + up * up * 0.03f);
                            var col = blade % 2 == 0 ? leaf : dark;
                            Dot((int)x, 47 - up, col); Dot((int)x + 1, 47 - up, up > tall / 2 ? light : col);
                        }
                    }
                    break;
                }
                case CaveKinds.Thing.Bones:
                {
                    var (bone, shade) = (Rgb(228, 220, 200), Rgb(166, 156, 142));
                    for (int x = 7; x <= 20; x++) { Dot(x, 45, bone); Dot(x, 46, shade); }
                    foreach (int x in new[] { 6, 21 }) { Dot(x, 44, bone); Dot(x, 45, bone); Dot(x, 46, bone); Dot(x, 47, shade); }
                    for (int x = 12; x <= 25; x += 3) { Dot(x, 43, bone); Dot(x + 1, 42, bone); Dot(x + 1, 43, shade); Dot(x, 44, shade); }
                    break;
                }
                case CaveKinds.Thing.Torch:
                {
                    // An iron bracket on the wall, its bowl at two thirds of the cell's height; the flame is drawn alive over it
                    var (iron, ironLight, ironDark) = (Rgb(86, 84, 98), Rgb(142, 140, 156), Rgb(50, 48, 60));
                    for (int y = 27; y <= 37; y++) { Dot(15, y, ironLight); Dot(16, y, iron); Dot(17, y, ironDark); }
                    for (int x = 11; x <= 21; x++) { Dot(x, 25, ironLight); Dot(x, 26, x < 16 ? iron : ironDark); }
                    for (int x = 13; x <= 19; x++) Dot(x, 27, x < 16 ? iron : ironDark);
                    for (int x = 13; x <= 19; x++) { Dot(x, 24, Rgb(255, 196, 92)); }
                    break;
                }
                default:
                    foreach (var (x, y) in new[] { (6, 45), (12, 46), (17, 44), (23, 46), (27, 45) })
                    {
                        Dot(x, y, s.FaceLit); Dot(x + 1, y, s.Face); Dot(x + 2, y, s.FaceDeep);
                        Dot(x, y + 1, s.Face); Dot(x + 1, y + 1, s.FaceDeep); Dot(x + 2, y + 1, s.FaceDeep);
                    }
                    break;
            }
        }
        return c;
    }
}
