using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using PokemonPlatinumEngine.Overworld;
using TownArchitecture = PokemonPlatinumEngine.Overworld.Architecture;

namespace PokemonPlatinumEngine.Data;

/// <summary>
/// What a tile of the imported world looks like: what its ground is made of, or what stands on it. The tile's
/// <see cref="TileBehavior"/> says what it does; this says what to draw there.
/// </summary>
public enum TerrainCover
{
    Unknown,
    Grass,
    Flowers,
    TallGrass,
    /// <summary>Bare earth, a sandy track, gravel.</summary>
    Path,
    /// <summary>The made ground of towns and cities: flagstones, tiles, asphalt.</summary>
    Paving,
    Sand,
    /// <summary>Bare rock underfoot.</summary>
    Rock,
    CaveFloor,
    Snow,
    Ice,
    Marsh,
    Water,
    /// <summary>The planks of a bridge or a pier.</summary>
    Bridge,
    Steps,
    Tree,
    /// <summary>A rock face.</summary>
    Cliff,
    /// <summary>A rock standing on the ground or in water.</summary>
    Boulder,
    /// <summary>A fence, a railing, a low wall.</summary>
    Fence,
    /// <summary>Under one of the chunk's props: a building, usually.</summary>
    Building,
    /// <summary>A street lamp.</summary>
    Lamp,
    /// <summary>The deck of a raised walkway of steel and solar panels (Sunyshore).</summary>
    Walkway,
    /// <summary>A broad-leaved tree, where an area's forests are not Sinnoh's pines (the Battle Zone).</summary>
    Broadleaf,
    /// <summary>The dark in the mouth of a cave: blocked where it is the hole in the rock, open where it is the way in.</summary>
    CaveMouth,
    /// <summary>The dark under the trees where a forest is entered: blocked where it is the shade beyond, open where it is the way in.</summary>
    ForestMouth,
    /// <summary>A puddle, walked through (plan 01 · M7): told by its behaviour, whatever its texture.</summary>
    Puddle
}

/// <summary>The one-character codes of <see cref="TerrainCover"/> in chunk files.</summary>
public static class TerrainCoverCodes
{
    private static readonly (TerrainCover Cover, char Code)[] Table =
    {
        (TerrainCover.Unknown, '?'), (TerrainCover.Grass, '.'), (TerrainCover.Flowers, '*'), (TerrainCover.TallGrass, 'w'),
        (TerrainCover.Path, ':'), (TerrainCover.Paving, '='), (TerrainCover.Sand, ','), (TerrainCover.Rock, 'r'),
        (TerrainCover.CaveFloor, 'c'), (TerrainCover.Snow, '^'), (TerrainCover.Ice, 'i'), (TerrainCover.Marsh, 'm'),
        (TerrainCover.Water, '~'), (TerrainCover.Bridge, 'b'), (TerrainCover.Steps, 's'), (TerrainCover.Tree, 'T'),
        (TerrainCover.Cliff, 'C'), (TerrainCover.Boulder, 'R'), (TerrainCover.Fence, 'F'), (TerrainCover.Building, 'B'),
        (TerrainCover.Lamp, 'L'), (TerrainCover.Walkway, 'W'), (TerrainCover.Broadleaf, 'O'), (TerrainCover.CaveMouth, 'M'),
        (TerrainCover.ForestMouth, 'E'), (TerrainCover.Puddle, 'p')
    };

    public static char CodeOf(TerrainCover cover) => Table.First(e => e.Cover == cover).Code;

    public static TerrainCover Parse(char code)
    {
        foreach (var (cover, c) in Table)
            if (c == code) return cover;
        throw new InvalidDataException($"Unknown terrain cover code '{code}'.");
    }

    public static IEnumerable<TerrainCover> All => Table.Select(e => e.Cover);
}

/// <summary>
/// One 32×32-tile chunk of the imported world (<c>chunks/NNN.json</c>). Rows run north to south, tiles west to
/// east. <c>tools/MapImporter</c> writes these files; <c>docs/data-files.md</c> describes them.
/// </summary>
public sealed class WorldChunkFile
{
    public const int Tiles = 32;

    public int Id { get; set; }

    /// <summary>What each tile does: two hexadecimal digits per tile, a <see cref="TileBehavior"/> value.</summary>
    public List<string> Behaviours { get; set; } = new();

    /// <summary>Blocked tiles: '#' is solid, '.' is open.</summary>
    public List<string> Solid { get; set; } = new();

    /// <summary>What each tile looks like: one <see cref="TerrainCoverCodes"/> character per tile.</summary>
    public List<string> Cover { get; set; } = new();

    /// <summary>The ground's height, as rectangles of flat or sloping ground; see <see cref="HeightPlate"/>.</summary>
    public List<HeightPlate> Heights { get; set; } = new();

    public List<ChunkProp> Props { get; set; } = new();

    /// <summary>
    /// The area of each tile, where a chunk holds more than one (plan 18 · W6: a Game Boy Advance map is not cut to
    /// the chunks' grid): one character a tile from <see cref="AreaCodes"/>, an index into the matrix's
    /// <see cref="WorldMatrixFile.AreaKeys"/>, and <see cref="NoArea"/> where the tile is the cell's own area. Left
    /// out, as on every chunk of Sinnoh, when the whole chunk is its cell's area.
    /// </summary>
    public List<string>? Areas { get; set; }

    /// <summary>The characters of <see cref="Areas"/>, the first for the matrix's first area: 89 areas at most.</summary>
    public const string AreaCodes = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,./:;<=>?@[]^_{|}~";

    public const char NoArea = '-';

    public static char AreaCode(int index) => index >= 0 && index < AreaCodes.Length
        ? AreaCodes[index]
        : throw new ArgumentOutOfRangeException(nameof(index), $"A chunk can name {AreaCodes.Length} areas, not {index + 1}.");

    /// <summary>The index into the matrix's areas of a tile's own area, or null where it is the cell's.</summary>
    public int? AreaIndexAt(int x, int z)
    {
        if (Areas == null || Areas[z][x] == NoArea) return null;
        int i = AreaCodes.IndexOf(Areas[z][x], StringComparison.Ordinal);
        return i >= 0 ? i : throw new InvalidDataException($"Chunk {Id}: areas row {z} has '{Areas[z][x]}' at tile {x}.");
    }

    public TileBehavior BehaviourAt(int x, int z) =>
        (TileBehavior)byte.Parse(Behaviours[z].AsSpan(x * 2, 2), NumberStyles.HexNumber, CultureInfo.InvariantCulture);

    public bool SolidAt(int x, int z) => Solid[z][x] == '#';

    public TerrainCover CoverAt(int x, int z) => TerrainCoverCodes.Parse(Cover[z][x]);

    /// <summary>
    /// The height of the ground at a point (in tiles from the chunk's north-west corner) for a walker who is at
    /// height <paramref name="from"/>: where plates overlap, as under a bridge, the nearest one. Null where the
    /// chunk has no ground.
    /// </summary>
    public float? HeightAt(float x, float z, float from = 0f)
    {
        float? best = null;
        foreach (var plate in Heights)
        {
            if (!plate.Contains(x, z)) continue;
            float h = plate.HeightAt(x, z);
            if (best == null || MathF.Abs(h - from) < MathF.Abs(best.Value - from)) best = h;
        }
        return best;
    }

    /// <summary>Checks the grids' sizes and codes, so a damaged file stops loading with its fault named.</summary>
    public void Validate()
    {
        void Rows(List<string> rows, string layer, int width)
        {
            if (rows.Count != Tiles || rows.Any(r => r.Length != width))
                throw new InvalidDataException($"Chunk {Id}: {layer} must be {Tiles} rows of {width} characters.");
        }
        Rows(Behaviours, "behaviours", Tiles * 2);
        Rows(Solid, "solid", Tiles);
        Rows(Cover, "cover", Tiles);
        if (Areas != null)
        {
            Rows(Areas, "areas", Tiles);
            for (int z = 0; z < Tiles; z++)
                for (int x = 0; x < Tiles; x++) AreaIndexAt(x, z);
        }
        for (int z = 0; z < Tiles; z++)
            for (int x = 0; x < Tiles; x++)
            {
                if (!byte.TryParse(Behaviours[z].AsSpan(x * 2, 2), NumberStyles.HexNumber, CultureInfo.InvariantCulture, out _))
                    throw new InvalidDataException($"Chunk {Id}: behaviours row {z} has '{Behaviours[z].Substring(x * 2, 2)}' at tile {x}.");
                if (Solid[z][x] != '#' && Solid[z][x] != '.')
                    throw new InvalidDataException($"Chunk {Id}: solid row {z} has '{Solid[z][x]}' at tile {x}; use '#' or '.'.");
                TerrainCoverCodes.Parse(Cover[z][x]);
            }
    }
}

/// <summary>
/// A rectangle of ground and the plane it lies in, in tiles from the chunk's north-west corner: the ground is
/// <see cref="Height"/> tiles high at the rectangle's north-west corner and rises by <see cref="SlopeX"/> per tile
/// eastward and <see cref="SlopeZ"/> per tile southward. Flat ground has no slopes; stairs and ramps have one.
/// </summary>
[JsonConverter(typeof(OneLine<HeightPlate>))]
public sealed class HeightPlate
{
    public float X { get; set; }
    public float Z { get; set; }
    public float Width { get; set; }
    public float Depth { get; set; }
    public float Height { get; set; }
    public float SlopeX { get; set; }
    public float SlopeZ { get; set; }

    public bool Contains(float x, float z) => x >= X && x <= X + Width && z >= Z && z <= Z + Depth;

    public float HeightAt(float x, float z) => Height + (x - X) * SlopeX + (z - Z) * SlopeZ;
}

/// <summary>
/// Something standing on a chunk: a building, a signboard, a piece of furniture. <see cref="Model"/> is the
/// original's id for it and <see cref="Name"/> its short name, which is how the game decides what to build there;
/// the box is the space it takes, in tiles (heights in tiles too), from the chunk's north-west corner.
/// </summary>
[JsonConverter(typeof(OneLine<ChunkProp>))]
public sealed class ChunkProp
{
    public int Model { get; set; }
    public string Name { get; set; } = "";

    /// <summary>The prop's own origin, usually the middle of its base.</summary>
    public float X { get; set; }
    public float Y { get; set; }
    public float Z { get; set; }

    /// <summary>The north-west corner of the space it takes, and that space's size.</summary>
    public float BoxX { get; set; }
    public float BoxZ { get; set; }
    public float Width { get; set; }
    public float Depth { get; set; }
    public float Height { get; set; }
}

/// <summary>
/// A grid of chunks (<c>matrices/NNN.json</c>): the overworld is matrix 0; a cave floor or the inside of a
/// building is a small matrix of its own.
/// </summary>
public sealed class WorldMatrixFile
{
    public const int NoChunk = -1;

    public int Id { get; set; }
    public int Width { get; set; }
    public int Height { get; set; }

    /// <summary>Chunk ids, one row of the grid per string, separated by spaces; <c>-</c> where there is none.</summary>
    public List<string> Chunks { get; set; } = new();

    /// <summary>The area each chunk belongs to (an index into <see cref="AreaKeys"/>), in the same layout; left
    /// out when the whole matrix belongs to the one area that uses it.</summary>
    public List<string>? Areas { get; set; }

    /// <summary>The areas the grid refers to.</summary>
    public List<string>? AreaKeys { get; set; }

    /// <summary>How high each chunk sits, in half tiles, in the same layout; left out when all sit at zero.</summary>
    public List<string>? Altitudes { get; set; }

    /// <summary>
    /// The chunks another season lays in place of the matrix's own (plan 22 · U2, part b; Black 2's chunks the
    /// decompilation names by season, <c>autumn04_20</c>, <c>winter05_04</c>): each a grid in the layout of
    /// <see cref="Chunks"/>, <c>-</c> wherever the matrix's own chunk serves. The matrix's own chunks are spring's.
    /// Left out where one chunk serves all four seasons, so no other region's files change; laid by the season since
    /// plan 22 · U4 (<c>World.SeasonalSwaps</c>, <c>Map.ApplySeason</c>) (<see cref="ChunkAt(int, int, string)"/>).
    /// </summary>
    public List<MatrixSeason>? Seasons { get; set; }

    public int ChunkAt(int x, int y) => Cell(Chunks, x, y) is "-" ? NoChunk : int.Parse(Cell(Chunks, x, y), CultureInfo.InvariantCulture);

    /// <summary>The chunk at a cell in a season (<c>Summer</c>, <c>Autumn</c>, <c>Winter</c>; anything else is spring's): the season's own where it has one, the matrix's otherwise.</summary>
    public int ChunkAt(int x, int y, string? season)
    {
        if (Seasons?.Find(s => string.Equals(s.Season, season, StringComparison.OrdinalIgnoreCase)) is { } own
            && Cell(own.Chunks, x, y) is var cell and not "-")
            return int.Parse(cell, CultureInfo.InvariantCulture);
        return ChunkAt(x, y);
    }

    public string? AreaAt(int x, int y) =>
        Areas == null || AreaKeys == null || Cell(Areas, x, y) is "-" ? null : AreaKeys[int.Parse(Cell(Areas, x, y), CultureInfo.InvariantCulture)];

    public int AltitudeAt(int x, int y) => Altitudes == null ? 0 : int.Parse(Cell(Altitudes, x, y), CultureInfo.InvariantCulture);

    private string Cell(List<string> rows, int x, int y)
    {
        if (x < 0 || y < 0 || x >= Width || y >= Height) throw new ArgumentOutOfRangeException(nameof(x), $"Matrix {Id} has no cell {x},{y}.");
        var cells = rows[y].Split(' ', StringSplitOptions.RemoveEmptyEntries);
        if (cells.Length != Width) throw new InvalidDataException($"Matrix {Id}: row {y} has {cells.Length} cells, expected {Width}.");
        return cells[x];
    }

    /// <summary>One row of a grid as it is stored: cells padded to one width, so the rows line up.</summary>
    public static string Row(IEnumerable<string> cells, int cellWidth)
    {
        var row = new StringBuilder();
        foreach (string cell in cells)
        {
            if (row.Length > 0) row.Append(' ');
            row.Append(cell.PadLeft(cellWidth));
        }
        return row.ToString();
    }
}

/// <summary>One season's chunks of a matrix (plan 22 · U2, part b): <see cref="WorldMatrixFile.Seasons"/>.</summary>
public sealed class MatrixSeason
{
    /// <summary><c>Summer</c>, <c>Autumn</c> or <c>Winter</c>: spring's chunks are the matrix's own.</summary>
    public string Season { get; set; } = "";

    /// <summary>Chunk ids in the matrix's layout, <c>-</c> where the matrix's own chunk serves.</summary>
    public List<string> Chunks { get; set; } = new();
}

/// <summary>
/// One area (<c>areas/&lt;key&gt;.json</c>): a town, a route, a cave floor, a room. It says which matrix it lies on,
/// what it is called and how it behaves, and lists what is placed on it. Positions are tiles of its matrix (for
/// the overworld: tiles of the whole region).
/// </summary>
public sealed class WorldAreaFile
{
    /// <summary>The area's key: <c>twinleaf_town</c>.</summary>
    public string Key { get; set; } = "";

    /// <summary>The original's number for the area; warps and saved positions in the original's data use it.</summary>
    public int Index { get; set; }

    /// <summary>The name a player sees.</summary>
    public string Name { get; set; } = "";

    public int Matrix { get; set; }

    /// <summary>Town, Outdoors, Cave, Indoors, PokemonCenter or Underground.</summary>
    public string Kind { get; set; } = "";

    /// <summary>The style of the sign that names the area on arrival: City, Town, Route, Cave, Forest, Water, Park, Lake, Indoors or None.</summary>
    public string Sign { get; set; } = "";

    public string Weather { get; set; } = "";
    public string Camera { get; set; } = "";
    public string BattleBackground { get; set; } = "";

    /// <summary>The roles of the area's music by day and by night, as the original names them (a checklist for plan 05).</summary>
    public string DayMusic { get; set; } = "";
    public string NightMusic { get; set; } = "";

    /// <summary>The name of the area's table of wild Pokémon; left out when it has none.</summary>
    public string? Encounters { get; set; }

    public bool Bike { get; set; }
    public bool Running { get; set; }
    public bool EscapeRope { get; set; }
    public bool Fly { get; set; }

    /// <summary>
    /// The wild Pokémon of the area's grass, one per slot of the original's table; the slots are met 20, 20, 10,
    /// 10, 10, 10, 5, 5, 4, 4, 1 and 1 times in a hundred (<see cref="LandSlotWeights"/>). Left out when it has none.
    /// </summary>
    public List<AreaEncounter>? Land { get; set; }

    /// <summary>Platinum's rate for the land table: see <c>EncounterSteps</c>. Left out with the table.</summary>
    public int? LandRate { get; set; }

    public static readonly int[] LandSlotWeights = { 20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1 };

    /// <summary>
    /// The grass's other tables where the original has several for one place and picks by a variable (Emerald's Altering
    /// Cave, <c>VAR_ALTERING_CAVE_WILD_SET</c>; plan 21 · H12, part k): the second table first, each with
    /// <see cref="Land"/>'s rate and weights. Left out everywhere else.
    /// </summary>
    public List<List<AreaEncounter>>? LandSets { get; set; }

    /// <summary>
    /// The two species the day (10:00 to 19:59) and the night (20:00 to 3:59) put in slots 2 and 3 of <see cref="Land"/>,
    /// whose own are the morning's (plan 06 · R13; the original's <c>day</c> and <c>night</c>,
    /// <c>WildEncounters_ReplaceTimedEncounters</c>). Left out with the land table.
    /// </summary>
    public List<string>? Day { get; set; }
    public List<string>? Night { get; set; }

    /// <summary>The two species a swarm here puts in slots 0 and 1 (the original's <c>swarms</c>); left out with the land table.</summary>
    public List<string>? Swarm { get; set; }

    /// <summary>
    /// The species a swarm puts in the first slot of the water (HeartGold's <c>surfSwarm</c>) and in the rods' slots
    /// (<c>fishSwarm</c>; plan 20 · J13, part c); null where the area has none. Johto's alone.
    /// </summary>
    public string? SurfSwarm { get; set; }
    public string? FishSwarm { get; set; }

    /// <summary>The four species the Poké Radar's hard shake puts in slots 4, 5, 10 and 11 (the original's <c>radar</c>); left out with the land table.</summary>
    public List<string>? Radar { get; set; }

    /// <summary>
    /// The two species each game in the console's second slot puts in slots 8 and 9 (plan 08 · P23; the original's
    /// <c>ruby</c>, <c>sapphire</c>, <c>emerald</c>, <c>firered</c> and <c>leafgreen</c>); left out with the land table.
    /// </summary>
    public DualSlotTables? DualSlot { get; set; }

    /// <summary>
    /// The wild Pokémon met surfing on the area's water: five slots, met 60, 30, 5, 4 and 1 times in a hundred
    /// (<see cref="WaterSlotWeights"/>), each with a range of levels. Left out when it has none.
    /// </summary>
    public List<AreaEncounter>? Water { get; set; }
    public int? WaterRate { get; set; }

    public static readonly int[] WaterSlotWeights = { 60, 30, 5, 4, 1 };

    /// <summary>
    /// The wild Pokémon hooked with each rod (plan 02 · S2): five slots each with a range of levels, and the rod's
    /// rate, the chance in a hundred that anything bites at all. The Old Rod's slots bite as often as the water's;
    /// the Good and Super Rods' 40, 40, 15, 4 and 1 times in a hundred (<see cref="RodSlotWeights"/>,
    /// <c>GetRodEncounterSlot</c>). Left out where the rod catches nothing.
    /// </summary>
    public List<AreaEncounter>? OldRod { get; set; }
    public int? OldRodRate { get; set; }
    public List<AreaEncounter>? GoodRod { get; set; }
    public int? GoodRodRate { get; set; }
    public List<AreaEncounter>? SuperRod { get; set; }
    public int? SuperRodRate { get; set; }

    public static readonly int[] RodSlotWeights = { 40, 40, 15, 4, 1 };

    /// <summary>
    /// Shellos and Gastrodon are met here in the east sea's colours (plan 06 · R10; the original's
    /// <c>rate_form0</c> and <c>rate_form1</c>): east of Mt. Coronet. Left out in the west.
    /// </summary>
    public bool? EastSea { get; set; }

    /// <summary>Which of the original's Unown tables the Unown met here come from, from 1 (<see cref="Models.FormRules.UnownTables"/>); left out for the first.</summary>
    public int? UnownTable { get; set; }

    /// <summary>
    /// The wild Pokémon a rock smashed with Rock Smash lets out (plan 18 · W7: the GBA games' <c>rock_smash_mons</c>,
    /// five slots met 60, 30, 5, 4 and 1 times in a hundred; HeartGold's two, 90 and 10) and the chance in a hundred
    /// that one does. Platinum has no such table; the common script's <c>rocksmash</c> rolls it (plan 20 · J9,
    /// <see cref="Overworld.Map.SmashRock"/>).
    /// </summary>
    public List<AreaEncounter>? RockSmash { get; set; }
    public int? RockSmashRate { get; set; }

    /// <summary>
    /// The area's Headbutt trees and what lives in them (plan 38 · EX4; HeartGold's <c>files/arc/headbutt.json</c>):
    /// three tables of six slots and the trees, each the tiles it stands on. Left out where the area has none.
    /// </summary>
    public AreaHeadbutt? Headbutt { get; set; }

    /// <summary>
    /// The slots the Safari Zone's objects bring to one of its areas (plan 38 · EX8; HeartGold's <c>bonus_mons</c> of
    /// <c>files/arc/safari_enc.json</c>): each for a way (<c>land</c>, <c>water</c>, <c>oldRod</c>, <c>goodRod</c>,
    /// <c>superRod</c>), in the order the k-th of a way takes that way's slot k once open
    /// (<see cref="Models.SafariObjects"/>). Left out everywhere but the Johto Safari Zone's twelve areas.
    /// </summary>
    public List<AreaSafariSlot>? SafariSlots { get; set; }

    /// <summary>
    /// The two species the Pokégear's Hoenn Sound and Sinnoh Sound bring into the grass (plan 20 · J3; HeartGold's
    /// <c>hoenn</c> and <c>sinnoh</c>, <c>EncSlotArray_Update_HoennSinnohSounds</c>: the first into slots 2 and 3, the
    /// second into 4 and 5). Left out where the area has none.
    /// </summary>
    public List<string>? HoennSounds { get; set; }
    public List<string>? SinnohSounds { get; set; }

    /// <summary>
    /// The region the original's own header gives the area (plan 20, part q: HeartGold's <c>regionNo</c>), where a game
    /// keeps more than one region in one world: <c>Kanto</c> for HeartGold's Kanto, left out for its Johto and for every
    /// other game. The Pokégear's radio asks it for the Kanto station.
    /// </summary>
    public string? HomeRegion { get; set; }

    /// <summary>
    /// For a GBA map with a sea floor under it (plan 18 · W7, the original's <c>dive</c> and <c>emerge</c>
    /// connections): the area Dive goes down into from its deep water, and the area surfacing from its sea floor comes
    /// up into, tile for tile. A join of every such tile, so no warp of <see cref="Warps"/>; plan 21's Dive reads it.
    /// </summary>
    public string? Dive { get; set; }
    public string? Emerge { get; set; }

    /// <summary>
    /// Black 2's tables beside the grass's and the water's (plan 22 · U2), each of the slots and rate of its own: the
    /// dark grass's twelve, where two wild Pokémon may come at once; the twelve of a patch of grass that shakes; the
    /// five of a patch of water that ripples, surfed and fished. The dark grass's is met on its tiles since plan 22 · U4 (<c>MapArea.TablesFor</c>); the other three wait for plan 10 · F12's
    /// patches. Left out where the area has none.
    /// </summary>
    public List<AreaEncounter>? DarkGrass { get; set; }
    public int? DarkGrassRate { get; set; }
    public List<AreaEncounter>? ShakingGrass { get; set; }
    public int? ShakingGrassRate { get; set; }
    public List<AreaEncounter>? RipplingWater { get; set; }
    public int? RipplingWaterRate { get; set; }
    public List<AreaEncounter>? RipplingRod { get; set; }
    public int? RipplingRodRate { get; set; }

    /// <summary>
    /// The other seasons' tables of an area whose wild Pokémon change with the season (plan 22 · U2; Black 2's
    /// <c>spring</c>, <c>summer</c>, <c>autumn</c> and <c>winter</c>): the area's own fields are spring's, and each
    /// season after it that differs is here, whole. Left out for an area whose Pokémon are the same all year, and met
    /// in their season since plan 22 · U4 (<c>MapArea.TablesFor</c>).
    /// </summary>
    public List<AreaSeason>? Seasons { get; set; }

    public List<AreaWarp> Warps { get; set; } = new();
    public List<AreaObject> Objects { get; set; } = new();
    public List<AreaSign> Signs { get; set; } = new();
    public List<AreaTrigger> Triggers { get; set; } = new();
}

/// <summary>One season's wild Pokémon of an area whose tables change with the season (plan 22 · U2): <see cref="WorldAreaFile.Seasons"/>.</summary>
public sealed class AreaSeason
{
    /// <summary><c>Summer</c>, <c>Autumn</c> or <c>Winter</c>: spring's tables are the area's own.</summary>
    public string Season { get; set; } = "";
    public List<AreaEncounter>? Land { get; set; }
    public int? LandRate { get; set; }
    public List<AreaEncounter>? DarkGrass { get; set; }
    public int? DarkGrassRate { get; set; }
    public List<AreaEncounter>? ShakingGrass { get; set; }
    public int? ShakingGrassRate { get; set; }
    public List<AreaEncounter>? Water { get; set; }
    public int? WaterRate { get; set; }
    public List<AreaEncounter>? RipplingWater { get; set; }
    public int? RipplingWaterRate { get; set; }
    public List<AreaEncounter>? SuperRod { get; set; }
    public int? SuperRodRate { get; set; }
    public List<AreaEncounter>? RipplingRod { get; set; }
    public int? RipplingRodRate { get; set; }
}

/// <summary>
/// An area's Headbutt trees (plan 38 · EX4): HeartGold's three tables (the common, the rare and the secret, six slots
/// each, every slot a range of levels) and the trees, each its tiles in the map's own tiles as <c>"x,z"</c> separated
/// by spaces. A secret tree gives the secret table alone; which of the other two a plain tree gives is
/// <see cref="Overworld.HeadbuttTrees"/>'s.
/// </summary>
public sealed class AreaHeadbutt
{
    public List<AreaEncounter> Common { get; set; } = new();
    public List<AreaEncounter> Rare { get; set; } = new();
    public List<AreaEncounter>? Secret { get; set; }
    public List<string> Trees { get; set; } = new();
    public List<string>? SecretTrees { get; set; }
}

/// <summary>
/// A slot the Safari Zone's objects bring (plan 38 · EX8): its way, its species (the morning's, with the day's and the
/// night's where they differ), its level and what it asks of the area's objects, every need met.
/// </summary>
public sealed class AreaSafariSlot
{
    public string Way { get; set; } = "";
    public string Species { get; set; } = "";
    public string? Day { get; set; }
    public string? Night { get; set; }
    public int Level { get; set; }
    public List<AreaSafariNeed> Needs { get; set; } = new();
}

/// <summary>What a slot of <see cref="AreaSafariSlot"/> asks: so many points of a kind (<c>Plains</c>, <c>Forest</c>, <c>Peak</c>, <c>Water</c>).</summary>
[JsonConverter(typeof(OneLine<AreaSafariNeed>))]
public sealed class AreaSafariNeed
{
    public string Kind { get; set; } = "";
    public int Count { get; set; }
}

/// <summary>One slot of an area's table of wild Pokémon.</summary>
[JsonConverter(typeof(OneLine<AreaEncounter>))]
public sealed class AreaEncounter
{
    public string Species { get; set; } = "";
    public int Level { get; set; }

    /// <summary>For a slot with a range of levels (water), its top; <see cref="Level"/> is then its bottom.</summary>
    public int? MaxLevel { get; set; }

    /// <summary>
    /// How often in a hundred the slot is met, where it isn't what its place in the table says (plan 18 · W7: the
    /// GBA's Old Rod's two slots, 70 and 30, and its Good Rod's three, 60, 20 and 20); left out where it is.
    /// </summary>
    public int? Weight { get; set; }

    /// <summary>
    /// The species this slot gives by day and by night where it isn't <see cref="Species"/>, which is then the
    /// morning's (plan 20 · J2: HeartGold gives each of the grass's slots a species for each time of day,
    /// <c>EncounterSlots.Grass</c> puts the time's in its slot); left out where the slot is the same all day, as every
    /// slot of Sinnoh's is, whose time of day is <see cref="WorldAreaFile.Day"/> and <see cref="WorldAreaFile.Night"/>.
    /// </summary>
    public string? Day { get; set; }
    public string? Night { get; set; }

    /// <summary>
    /// The form the slot's species is met in where it isn't the base one, named as <c>species.json</c> names it
    /// (<c>Rattata-Alola</c>: plan 23, Alola's wild Pokémon); <c>GameEngine.MakeWild</c> puts the Pokémon in it. A name
    /// that is no form of the species (the species' own, for its base form) leaves it as it is. Left out for the base form.
    /// </summary>
    public string? Form { get; set; }
}

/// <summary>
/// Platinum's weather calendar (<c>sYearlyWeather</c> in the original's <c>src/field_overworld_weather.c</c>; plan 01
/// · M7): the five places whose header names the calendar instead of a weather, and for each day of a leap year,
/// from the first of January, the weather of each of them, by the names the headers use (<c>Raining</c>,
/// <c>HeavySnow</c>). Written by the map importer.
/// </summary>
public sealed class WorldCalendarFile
{
    public const string FileName = "calendar.json";

    /// <summary>The places by the weather their headers name (<c>Route212South</c>, <c>Route213</c>...).</summary>
    public List<string> Places { get; set; } = new();

    /// <summary>366 rows, the 29th of February among them, each with a weather for every place in order.</summary>
    public List<List<string>> Days { get; set; } = new();
}

/// <summary>
/// Where a region's wild Pokémon live, for the Pokédex's area page (<c>world/&lt;region&gt;/habitats.json</c>,
/// written by <c>tools/MapImporter</c>): every area with wild Pokémon, open or not, and a coarse picture of the
/// overworld to show them on, one character per chunk.
/// </summary>
public sealed class WorldHabitatsFile
{
    public const string FileName = "habitats.json";

    /// <summary>
    /// The overworld's matrix, one row per string and one character per chunk: <c>~</c> mostly water, <c>.</c>
    /// land, <c>T</c> a town or a city, and a space where there is no chunk.
    /// </summary>
    public List<string> Map { get; set; } = new();

    public List<HabitatArea> Areas { get; set; } = new();
}

/// <summary>
/// The species of the five games a Game Boy Advance cartridge in the DS's second slot can be (plan 08 · P23): the two each
/// puts in the grass's slots 8 and 9. A game with no list of its own (the area's are all the same filler) is null.
/// </summary>
public sealed class DualSlotTables
{
    public List<string>? Ruby { get; set; }
    public List<string>? Sapphire { get; set; }
    public List<string>? Emerald { get; set; }
    public List<string>? FireRed { get; set; }
    public List<string>? LeafGreen { get; set; }

    /// <summary>The two species of a game; null for none (no game in the slot) or a game this area has no list for.</summary>
    public List<string>? Of(Core.SlotTwoGame game) => game switch
    {
        Core.SlotTwoGame.Ruby => Ruby,
        Core.SlotTwoGame.Sapphire => Sapphire,
        Core.SlotTwoGame.Emerald => Emerald,
        Core.SlotTwoGame.FireRed => FireRed,
        Core.SlotTwoGame.LeafGreen => LeafGreen,
        _ => null
    };
}

/// <summary>
/// <summary>
/// One area's wild Pokémon by the way they are met: in its grass or cave at each of Platinum's times of day, on its
/// water and with each rod. Swarms, the Poké Radar and the species a second game in the console calls up
/// (<see cref="DualSlotTables"/>) are left out, as the original's Pokédex leaves them out of its area page.
/// </summary>
public sealed class HabitatArea
{
    public string Key { get; set; } = "";
    public string Name { get; set; } = "";

    /// <summary>
    /// The chunks of the overworld the area is shown on, <c>"x,y"</c> each, separated by spaces: an outdoor area's
    /// own, or the entrances that lead into a cave or a building. Empty for a place no warp reaches (an island
    /// reached by boat).
    /// </summary>
    public string Cells { get; set; } = "";

    public List<string>? Morning { get; set; }
    public List<string>? Day { get; set; }
    public List<string>? Night { get; set; }
    public List<string>? Surf { get; set; }
    public List<string>? OldRod { get; set; }
    public List<string>? GoodRod { get; set; }
    public List<string>? SuperRod { get; set; }

    /// <summary>The species that fall out of the area's Headbutt trees (plan 38 · EX4; HeartGold's), every table's.</summary>
    public List<string>? Headbutt { get; set; }

    /// <summary>In the hand-written special file only (plan 08 · P12): the species met here in a way of their own, and that way in words.</summary>
    public List<string>? Special { get; set; }
    public string? How { get; set; }
}

/// <summary>
/// Platinum's tables of wild Pokémon that belong to no one area's header (plan 06 · R13; the original's
/// <c>encdata_ex</c> archive, written by <c>tools/MapImporter --data</c> into <c>world/&lt;region&gt;/encounters.json</c>):
/// the honey trees', the Great Marsh's daily Pokémon, the Trophy Garden's and Feebas's tiles.
/// </summary>
public sealed class WorldEncountersFile
{
    public const string FileName = "encounters.json";

    /// <summary>What comes to a honey tree, six slots to each group (<c>encounters_honey_tree.json</c>): the common, the uncommon and the rare (Munchlax).</summary>
    public HoneyTreeTables HoneyTrees { get; set; } = new();

    /// <summary>
    /// The Great Marsh's daily Pokémon (<c>encounters_great_marsh_lookout.json</c>): 32 species each, one drawn for
    /// each of its six areas by the day's number, from <see cref="GreatMarshTables.Local"/> before the National
    /// Pokédex and from <see cref="GreatMarshTables.National"/> after.
    /// </summary>
    public GreatMarshTables GreatMarsh { get; set; } = new();

    /// <summary>The sixteen species Mr. Backlot can bring to his Trophy Garden (<c>encounters_trophy_garden.json</c>'s <c>daily_encounters</c>).</summary>
    public List<string> TrophyGarden { get; set; } = new();

    /// <summary>Where Feebas lives: the tiles of a lake fished with any rod (the original's <c>elusive_rod_encounter</c>).</summary>
    public FeebasTiles Feebas { get; set; } = new();

    /// <summary>
    /// The places swarms come to, in the original's order (<see cref="Overworld.Swarms.Areas"/>), each with its name
    /// and the species that swarms there (its table's first <c>swarms</c> species, <c>Swarm_GetMapIdAndSpecies</c>):
    /// what is told of the day's swarm, open place or not.
    /// </summary>
    public List<SwarmPlace> Swarms { get; set; } = new();

    /// <summary>
    /// The outbreaks a region's own game announces (plan 38 · EX1): Emerald's television outbreak, one row each of
    /// <c>sPokeOutbreakSpeciesList</c>, written by <c>tools/MapImporter --game emerald --data</c>; left out everywhere else.
    /// Rows of our own for the region are in <see cref="WorldOutbreaksFile"/>.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<OutbreakRow>? Outbreaks { get; set; }
}

/// <summary>
/// One outbreak a region can have a day (plan 38 · EX1): a species met in the tall grass of one place, at a level of its
/// own and with moves of its own where the game that wrote the row gave them, in <see cref="Share"/> of a hundred of the
/// place's meetings.
/// </summary>
[JsonConverter(typeof(OneLine<OutbreakRow>))]
public sealed class OutbreakRow
{
    /// <summary>The place's key, as its area file names it.</summary>
    public string Area { get; set; } = "";

    public string Species { get; set; } = "";

    /// <summary>The level it is met at; 0 leaves the levels of the slots it takes the place of.</summary>
    public int Level { get; set; }

    /// <summary>The moves it knows (Emerald's give four); left out to leave the Pokémon the moves its level gives.</summary>
    public List<string>? Moves { get; set; }

    /// <summary>How many meetings in a hundred (Emerald's television outbreak: 50). The slots of the grass it takes are the first whose weights come to it.</summary>
    public int Share { get; set; } = 50;
}

/// <summary>
/// The outbreaks of our own that a region adds to its game's (plan 38 · EX1), written by hand: <c>outbreaks.json</c> beside
/// the region's world files. Hoenn's holds the Surskit rows, which Emerald's television never announces.
/// </summary>
public sealed class WorldOutbreaksFile
{
    public const string FileName = "outbreaks.json";

    public List<OutbreakRow> Rows { get; set; } = new();
}

/// <summary>
/// The day's visitor a scan may call up (plan 38 · EX2, <see cref="Overworld.Visitors"/>): a species of another region's
/// Pokédex, met for an hour in the tall grass of the first of its <see cref="Places"/> with no outbreak that day, at levels
/// written as the region's own game writes them (mapped as a slot's are in a region the game crossed into).
/// </summary>
[JsonConverter(typeof(OneLine<VisitorRow>))]
public sealed class VisitorRow
{
    /// <summary>The day of the week it calls on, by its English name ("Sunday").</summary>
    [DataRequired] public string Day { get; set; } = "";

    [DataRequired] public string Species { get; set; } = "";

    /// <summary>The places it may be met in, in order: the first with no outbreak that day is its own.</summary>
    [DataRequired] public List<string> Places { get; set; } = new();

    public int MinLevel { get; set; }
    public int MaxLevel { get; set; }
}

/// <summary>
/// A region's visitors (plan 38 · EX2), written by hand and read strictly: <c>visitors.json</c> beside the region's world
/// files, a row for each day of the week.
/// </summary>
public sealed class WorldVisitorsFile
{
    public const string FileName = "visitors.json";

    public List<VisitorRow> Rows { get; set; } = new();
}

[JsonConverter(typeof(OneLine<SwarmPlace>))]
public sealed class SwarmPlace
{
    public string Area { get; set; } = "";
    public string Name { get; set; } = "";
    public string Species { get; set; } = "";

    /// <summary>How the swarm is met (plan 20 · J13, part c; HeartGold's table keeps a way beside each place): <c>surf</c> or <c>fish</c>; null for the grass or the cave floor.</summary>
    public string? Way { get; set; }
}

public sealed class HoneyTreeTables
{
    public List<string> Common { get; set; } = new();
    public List<string> Uncommon { get; set; } = new();
    public List<string> Rare { get; set; } = new();
}

public sealed class GreatMarshTables
{
    public List<string> Local { get; set; } = new();
    public List<string> National { get; set; } = new();
}

/// <summary>
/// Feebas's lake: the area, the species and every tile of the lake the original divides among four groups (in
/// its own order, which is what the day's number picks from), <c>"x,z"</c> in tiles of the area's matrix, separated
/// by spaces.
/// </summary>
public sealed class FeebasTiles
{
    public string Area { get; set; } = "";
    public string Species { get; set; } = "";
    public string Tiles { get; set; } = "";
}

/// <summary>
/// The list of what is built so far of an imported region (<c>world/&lt;region&gt;/world.json</c>, written by
/// hand): the maps the game makes from its matrices, and the areas that are open to walk in. Every other area
/// whose chunks are present is scenery. <c>tools/MapImporter --data</c> reads this file to know which chunks,
/// matrices and areas to write beside it.
/// </summary>
public sealed class WorldIndexFile
{
    [DataRequired] public string Region { get; set; } = "";

    /// <summary>
    /// The region's houses are drawn into its tiles, not placed as models (plan 18 · W7: a GBA game's), so the
    /// builder finds each at its door (<see cref="WorldMapBuilder.BuildingsAtDoors"/>). Left out for Sinnoh.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool BuildingsAtDoors { get; set; }

    public List<WorldMapEntry> Maps { get; set; } = new();
    public List<string> Areas { get; set; } = new();

    /// <summary>Parts of a map the original leaves out until the story reveals them (plan 01 · M8: the Spring Path).</summary>
    public List<WorldHiddenPlace> Hidden { get; set; } = new();

    /// <summary>
    /// Chunks of a map the original puts others in place of once the story reveals a place (plan 01 · M10, part b:
    /// Route 224's four, which open the way onto the Seabreak Path).
    /// </summary>
    public List<WorldSwap> Swaps { get; set; } = new();
}

/// <summary>
/// Chunks of a map that are others once a story variable holds the original's number for a place
/// (<see cref="Overworld.Map.SwappedPlace"/>): the original writes other chunks into those cells of the matrix as the
/// map loads (<c>MapMatrix_RevealSeabreakPath</c>). The areas, their people, warps and signs stay as they are: only
/// the ground and what stands on it changes. <c>tools/MapImporter --data</c> writes the chunks named here too, though
/// no matrix holds them.
/// </summary>
public sealed class WorldSwap
{
    public string Map { get; set; } = "Sinnoh";
    public string Var { get; set; } = "";
    public int Value { get; set; }

    /// <summary>
    /// A flag in place of the variable (plan 19 · K6, part b): the chunks lie in their cells while it is set. FireRed
    /// changes a map's whole layout by a flag (<c>setmaplayoutindex</c>: the Seafoam Islands' calm water once
    /// <c>FLAG_STOPPED_SEAFOAM_B3F_CURRENT</c> is set), and the GBA reader writes the other layout's chunks.
    /// </summary>
    public string? Flag { get; set; }

    public List<WorldSwapCell> Cells { get; set; } = new();
}

/// <summary>One cell of a matrix, by its column and row, and the chunk that lies there once the swap is made.</summary>
[JsonConverter(typeof(OneLine<WorldSwapCell>))]
public sealed class WorldSwapCell
{
    public int ChunkX { get; set; }
    public int ChunkY { get; set; }
    public int Chunk { get; set; }
}

/// <summary>
/// Chunks of a map that are forest until a story variable holds the original's number for them
/// (<see cref="Overworld.Map.HiddenPlace"/>): the original swaps the Spring Path's four for forest until then.
/// </summary>
public sealed class WorldHiddenPlace
{
    public string Map { get; set; } = "Sinnoh";
    public string Var { get; set; } = "";
    public int Value { get; set; }

    /// <summary>The first chunk's column and row, and how many chunks across and down.</summary>
    public int ChunkX { get; set; }
    public int ChunkY { get; set; }
    public int ChunksWide { get; set; } = 1;
    public int ChunksHigh { get; set; } = 1;
}

/// <summary>One map the game makes from a matrix: the overworld, or a place that is a matrix of its own.</summary>
public sealed class WorldMapEntry
{
    /// <summary>The map's name in the game: what warps and saves refer to.</summary>
    public string Name { get; set; } = "";
    public int Matrix { get; set; }

    /// <summary>For a matrix that doesn't say which area each chunk belongs to: the area it all is.</summary>
    public string? Area { get; set; }

    /// <summary>The kind of tree that fills its forests where an area doesn't say.</summary>
    public TreeStyle Trees { get; set; } = TreeStyle.Pine;

    /// <summary>What the map is when nothing else is said: open country under the sky, or the inside of a cave.</summary>
    public MapSetting Setting { get; set; } = MapSetting.Outdoors;

    /// <summary>
    /// Tiles a cave is come to by other than a warp (plan 06 · R16a: the Underground, which only the Explorer Kit leads
    /// into): its floor is found from them as it is from a way in.
    /// </summary>
    public List<int[]>? Arrivals { get; set; }

    /// <summary>
    /// Tiles of every chunk the map is come to by, as <see cref="Arrivals"/> (the Underground: whoever digs down lands
    /// on one of four tiles of the chunk below, and its tunnels are several systems that don't join one another).
    /// </summary>
    public List<int[]>? ArrivalsInEveryChunk { get; set; }

    /// <summary>
    /// The Gym puzzle of a room the map is (<see cref="Overworld.GymPuzzle.Create"/>), as a map file names one: plan 21 · H6,
    /// Fortree's rotating gates, which the import knows nothing of, since Emerald keeps them in code.
    /// </summary>
    public string? Puzzle { get; set; }

    /// <summary>
    /// A bridge over the sea (plan 22 · U6, part b: the Driftveil Drawbridge, whose import is a deck and nothing round it):
    /// how many tiles the sea lies under the deck. Every blocked tile nobody named is the sea at that depth, every other
    /// tile a deck over it at its own height, but for the tiles within <see cref="WorldMapBuilder.Abutment"/> of a way
    /// in, which stay ground at the deck's height (style guide, "Relief", "A bridge over the sea"). Left out, no sea.
    /// </summary>
    public float? SeaBelow { get; set; }

    /// <summary>
    /// With <see cref="SeaBelow"/>: the sea is only what the original draws nothing on, and the deck's tiles go on doing what the
    /// import has them do (the Marvelous and the Tubeline Bridge, whose ends stand on land), so a battle on the bridge is
    /// fought on the place's own ground and not on the water's.
    /// </summary>
    public bool DryDeck { get; set; }

    /// <summary>
    /// The place's own word on movement inside a free region (plan 30 · FM1: a Gym puzzle, a minigame kept on the grid,
    /// <c>{ "directions": "Four" }</c>; a place where the region's modes are barred, <c>{ "modes": [] }</c>), which wins
    /// over the region's there (<see cref="RegionMovement.Under"/>). Left out, the region's.
    /// </summary>
    public RegionMovement? Movement { get; set; }
}

/// <summary>
/// What the game adds to an imported area (<c>overlays/&lt;key&gt;.json</c>, written by hand): our music, the look of
/// its houses and trees, where its doors lead, and which of the original's people stand there and what they say
/// in our own words. A re-import never touches these files. An area without one is silent scenery.
/// </summary>
public sealed class WorldOverlayFile
{
    public string Area { get; set; } = "";
    public string? BgmTrack { get; set; }
    /// <summary>What the place is called, where the original gives its map no name of its own (the Underground).</summary>
    public string? Name { get; set; }
    public TreeStyle? Trees { get; set; }
    /// <summary>How its fences and walls are built, where no building says (a building follows its model).</summary>
    public TownArchitecture? Architecture { get; set; }

    /// <summary>
    /// What the air of the place does to its light (plan 01 · M10, part b; style guide, "Climates"): <c>Volcanic</c> on and
    /// in Stark Mountain, <c>Frozen</c> in Snowpoint Temple. Left out, the hour and the weather alone light it.
    /// </summary>
    public AreaClimate? Climate { get; set; }

    /// <summary>
    /// The place's wild Pokémon may call for help (plan 14 · B5; Sun and Moon's SOS battles): each one met alone is fought
    /// as a <see cref="Battle.BattleFormat.Sos"/>, under rules that have calls. No area of Sinnoh sets it (plan 14, decision 1).
    /// </summary>
    public bool? CallsForHelp { get; set; }

    /// <summary>
    /// Small life in the place's air (plan 23 · Z17, life; style guide, "Life", "Life in a village's air"): butterflies over
    /// its grass by day and fireflies after dark, round the player. Left out, the air is empty.
    /// </summary>
    public bool? AirLife { get; set; }

    /// <summary>
    /// The place's wild Pokémon stand in sight whatever the options' WILD POKéMON row says (plan 23 · Z18: Hisui's open
    /// areas, <see cref="Overworld.MapArea.WildVisible"/>), on any open ground of it but a way out, as a hideaway's do.
    /// </summary>
    public bool? WildVisible { get; set; }

    /// <summary>
    /// The area is a zone of the Z-A Royale (plan 23 · Z23, <see cref="Overworld.MapArea.RoyaleZone"/>): by night its
    /// challengers stand in it and the Royale's panel shows over the field. The Lumiose era's districts.
    /// </summary>
    public bool? RoyaleZone { get; set; }

    /// <summary>
    /// A ball may be thrown from the field at a wild Pokémon in sight here, with no battle (plan 23 · Z18,
    /// <see cref="Overworld.FieldCatch"/>): the Let's Go key, facing it. Hisui's open areas; Lumiose's Wild Zones later.
    /// </summary>
    public bool? FieldCatch { get; set; }

    public BattleArena? BattleArena { get; set; }

    /// <summary>
    /// A room built from a layout that is a Gym's hall (plan 19 · K4): the type of its Leader, which makes the room a
    /// <see cref="InteriorStyle.Gym"/> whose floor and walls are that type's hall, as a Gym rebuilt from the original's plan
    /// takes them (<c>Map.ArenaType</c>; style guide, "Gyms"). Left out, a room is the kind its name says.
    /// </summary>
    public PokemonType? ArenaType { get; set; }

    /// <summary>
    /// A room built from a layout whose look its name doesn't say (plan 22, wave 48): <c>Street</c> for Join Avenue's
    /// covered street of shopfronts. Left out, a room is the kind its name (or its <see cref="ArenaType"/>) says.
    /// </summary>
    public InteriorStyle? Interior { get; set; }

    /// <summary>
    /// A room built from a layout that is a hall of the League with no type of its own (plan 19's last notes: Kanto's
    /// Champion's room and Hall of Fame): <c>Champion</c>, <c>HallOfFame</c> or <c>League</c>, which makes it a
    /// <see cref="InteriorStyle.Gym"/> of that hall's stone (<c>Map.Hall</c>), as a map file's <c>hall</c> does.
    /// </summary>
    public HallStyle? Hall { get; set; }

    /// <summary>
    /// A Gym's hall whose walks stand over the dark (plan 22, wave 48: the Nimbasa Gym's runway): what the room's ways
    /// don't reach and what the original draws nothing on is nothing (<c>TileType.Void</c>), not wall, as the Sunyshore
    /// Gym's gears stand over it.
    /// </summary>
    public bool OverTheDark { get; set; }

    /// <summary>
    /// A cave that is a building (plan 20, wave 77): <c>Charred</c> for the Burned Tower's timbers, <c>Ruins</c> for the
    /// Ruins of Alph's dressed stone. Left out, a cave is rock (<see cref="Overworld.CaveLook.Rock"/>).
    /// </summary>
    public CaveLook? CaveLook { get; set; }
    public List<string>? EvolutionSites { get; set; }

    /// <summary>Where the area's warps lead among the hand-made maps, by the warp's number in the area file.</summary>
    public List<OverlayDoor>? Doors { get; set; }

    /// <summary>Warps (by number) with nothing behind them yet: their doors stay shut.</summary>
    public List<int>? Locked { get; set; }

    /// <summary>
    /// Warps (by number) that are there only for part of the story (plan 02 · S10): where the original keeps two warps
    /// on the same tiles and moves one of them away by script (a lakefront's way into the lake as it is before Team
    /// Galactic comes, and into the lake as it is after), each says the flag it is there until, or from.
    /// </summary>
    public List<OverlaySwitch>? Switches { get; set; }

    /// <summary>
    /// The walls and ceilings of the Distortion World that are walked on (<see cref="Overworld.Gravity"/>; docs/data-files.md,
    /// "Walls walked on"), each laid out flat east of the floors, and the steps that lead onto them.
    /// </summary>
    public List<OverlayWall>? Walls { get; set; }

    /// <inheritdoc cref="Walls"/>
    public List<OverlayTurn>? Turns { get; set; }

    /// <summary>Ways out the original doesn't have: onto a neighbouring map that isn't imported yet.</summary>
    public List<OverlayExit>? Exits { get; set; }

    /// <summary>
    /// Which of the original's people and things appear, by their id in the area file, and who they are here.
    /// Anyone not listed stays away until the story brings them.
    /// </summary>
    public Dictionary<string, OverlayPerson>? People { get; set; }

    /// <summary>
    /// Objects of the area file left out for now, by id: an item on a ledge reached only through a place that
    /// isn't open yet, which would lie where nobody can get to it.
    /// </summary>
    public List<string>? HeldBack { get; set; }

    /// <summary>
    /// The wild Pokémon of ours the area adds once the National Pokédex is had (plan 03 · D12a): Diamond's and
    /// Pearl's species that Platinum's tables leave out, in the slots a second game in the console filled in the
    /// original. Left out where the area adds none.
    /// </summary>
    public OverlayNational? National { get; set; }

    /// <summary>
    /// The species of our own past level 100 the area holds once the region's Hall of Fame is entered (plan 03 · D15,
    /// design B): the grass's slots 10 and 11, the water's slot 4 and the Super Rod's slot 4. Left out where it holds none.
    /// </summary>
    public OverlayOurs? Ours { get; set; }

    /// <summary>The area's alphas (plan 10 · F10): a rare larger Pokémon of its tall grass after the Hall of Fame; only the post-game zone has any.</summary>
    public OverlayAlphas? Alphas { get; set; }

    /// <summary>What the area's signposts and mailboxes say, by their id in the area file.</summary>
    public Dictionary<string, string>? Signs { get; set; }

    /// <summary>Signposts that run a script of the area's file instead of only being read, by their id in the area file.</summary>
    public Dictionary<string, string>? SignScripts { get; set; }

    /// <summary>
    /// Tiles read by facing them (the original's "bg events": an inscription, a pillar), by the number of the
    /// original's script they run: every such tile of the area runs our script of that name (plan 01 · M8).
    /// </summary>
    public Dictionary<string, string>? Read { get; set; }

    /// <summary>
    /// Which of the area's triggers start a script, by the trigger's number in the area file. The tiles, the
    /// variable and its value are the original's; the script is ours. A trigger not listed does nothing.
    /// </summary>
    public List<OverlayTrigger>? Triggers { get; set; }

    /// <summary>People of our own, placed in tiles of the area's matrix.</summary>
    public List<MapFile.NpcRecord>? Npcs { get; set; }

    /// <summary>Street furniture of our own, placed in tiles of the area's matrix.</summary>
    public List<MapFile.PropRecord>? Props { get; set; }

    /// <summary>
    /// Tiles read by facing them that the original keeps as objects nobody sees (plan 02 · S12: a portal of the
    /// Distortion World, a pit a boulder might fit, a painting on a wall), each with the script of the area's file it
    /// runs, in tiles of the area's matrix.
    /// </summary>
    public List<OverlayTileScript>? ReadAt { get; set; }

    /// <summary>
    /// Tiles a pushed boulder falls into (plan 02 · S12; the original's <c>sBoulderFallLocations</c>): a boulder may be
    /// pushed onto one whatever stands there, and coming to rest on it runs the tile's script, the boulder its subject.
    /// </summary>
    public List<OverlayTileScript>? Pits { get; set; }

    /// <summary>
    /// Holes a pushed boulder fills (plan 22 · U6, part c: Black 2's in the Relic Passage, the behaviour StrengthHole): a
    /// wall until the flag that says the hole is filled, which the pit's script on the hole's own tiles sets, and open
    /// ground from then on (<see cref="Overworld.Map.FilledHoles"/>).
    /// </summary>
    public List<OverlayHole>? Holes { get; set; }

    /// <summary>
    /// Stretches of the area with weather or music of their own (plan 21 · H4), in tiles of the area's matrix: where the
    /// original sets the weather by script, by the player's row or column (Emerald's <c>setweather</c> in Route 111's desert
    /// and Route 113's ash), and changes the song with it. The first zone a tile is in wins; outside every zone the area's
    /// own weather and music hold.
    /// </summary>
    public List<OverlayZone>? Zones { get; set; }

    /// <summary>
    /// Where Dive goes down to from anywhere in the area, and coming up comes up onto from anywhere on its floor, where
    /// the original names one place by the map's own script (plan 21 · H8, part b; Emerald's <c>setdivewarp</c>): the
    /// area's floor is then no map laid tile for tile under it. Left out, the area file's <c>dive</c> and <c>emerge</c>.
    /// </summary>
    public OverlaySpot? DiveTo { get; set; }
    public OverlaySpot? EmergeTo { get; set; }

    /// <summary>
    /// Tiles of the area's sea floor that come up somewhere other than <see cref="EmergeTo"/> (plan 21 · H12, part a;
    /// Emerald's Sealed Chamber, whose <c>OnDive</c> script surfaces the one tile at its end into the chamber above and the
    /// rest to Route 134): each a tile of the area's matrix and the place coming up from it comes up onto.
    /// </summary>
    public List<OverlayEmerge>? EmergeAt { get; set; }

    /// <summary>
    /// Tiles where a field move works a puzzle of the area's own (plan 21 · H12, part a; Emerald's braille: Dig at the
    /// Sealed Chamber's wall, Rock Smash in the Desert Ruins, Flash in the Ancient Tomb): the move chosen in the party
    /// menu on the tile runs the area's script in place of the move's usual one, whatever the move would say of the place.
    /// </summary>
    public List<OverlayBraille>? Braille { get; set; }

    /// <summary>
    /// Spots where the player's home opens (plan 43 · LF7; a home that goes with the player): a blocked tile of the map
    /// with open ground before it, of a kind (<c>RedCave</c>, <c>BrownCave</c>, <c>BlueCave</c>, <c>YellowCave</c>,
    /// <c>Tree</c>, <c>Shrub</c>) and the room of that kind it would make (1 to 4), as Hoenn's area files' spots are.
    /// Hoenn keeps Emerald's own.
    /// </summary>
    public List<OverlayBaseSpot>? BaseSpots { get; set; }

    /// <summary>
    /// The map a cracked floor of the area drops whoever walks onto it to, onto the same tile (plan 21 · H8, part c; Emerald's
    /// <c>setholewarp</c>: Sky Pillar's fourth floor down to its third). Left out, a cracked floor is walked like any other.
    /// </summary>
    public string? HoleTo { get; set; }

    /// <summary>
    /// The field's camera for the place where its header names one this game has no reading of (plan 22 · U6, part b:
    /// Black 2's camera 9 over the Driftveil Drawbridge is <c>Drawbridge</c>), by the names
    /// <see cref="WorldMapBuilder.CameraOf"/> knows. Left out, the area file's own camera.
    /// </summary>
    public string? Camera { get; set; }

    /// <summary>
    /// Stretches of the area's sea that are dark water, which Dive goes down from, only while their flag (<c>while</c>) is set
    /// (plan 21 · H12, part e; Emerald's abnormal weather lays deep water by setmetatile over the Marine Cave's passages on
    /// Routes 105, 125 and 129). A map fresh from the builder has them all, as a door the story opens is open there; the
    /// game keeps them with <see cref="Overworld.Map.ApplyDoors"/>. Only the rectangle and the flag of each are read.
    /// </summary>
    public List<OverlayZone>? DarkWater { get; set; }

    /// <summary>
    /// Tiles of the area laid as the open water beside them (plan 22 · U10, the last part): where Black 2's channel joins two
    /// stretches of its water only at a corner (Route 20's stream into the Cave of Being's pond), a blocked corner of the
    /// bank the field can't pass. Only the rectangle of each is read; the water's behaviour and height are the nearest
    /// open water's.
    /// </summary>
    public List<OverlayZone>? Water { get; set; }
}

/// <summary>A tile of an imported area (its key, and a tile of its matrix), facing a way (<see cref="WorldOverlayFile.DiveTo"/>).</summary>
[JsonConverter(typeof(OneLine<OverlaySpot>))]
public sealed class OverlaySpot
{
    public string Area { get; set; } = "";
    public int X { get; set; }
    public int Z { get; set; }
    public Direction Facing { get; set; } = Direction.Down;
}

/// <summary>A tile of an area's sea floor and where coming up from it leads (<see cref="WorldOverlayFile.EmergeAt"/>).</summary>
[JsonConverter(typeof(OneLine<OverlayEmerge>))]
public sealed class OverlayEmerge
{
    public int X { get; set; }
    public int Z { get; set; }
    public OverlaySpot To { get; set; } = new();
}

/// <summary>A spot where the player's home opens (<see cref="WorldOverlayFile.BaseSpots"/>): its tile, its kind and its room of that kind.</summary>
[JsonConverter(typeof(OneLine<OverlayBaseSpot>))]
public sealed class OverlayBaseSpot
{
    public int X { get; set; }
    public int Z { get; set; }
    public string Kind { get; set; } = "";
    public int Room { get; set; } = 1;

    /// <summary>The base's id the spot makes (Emerald's numbering: the room's group in the tens, a spot of ours in the ones); 0 for a kind that is none.</summary>
    public int Id => Enum.TryParse<Models.SecretBaseKind>(Kind, out var kind) && kind != Models.SecretBaseKind.None && Room is >= 1 and <= 4
        ? (((int)kind - 1) * 4 + Room - 1) * 10 + 9 : 0;
}

/// <summary>A tile a field move works a puzzle on, and the script of the area's file it runs (<see cref="WorldOverlayFile.Braille"/>).</summary>
[JsonConverter(typeof(OneLine<OverlayBraille>))]
public sealed class OverlayBraille
{
    public int X { get; set; }
    public int Z { get; set; }
    /// <summary>The field move, by its name in the move data (<c>Dig</c>, <c>Rock Smash</c>, <c>Flash</c>).</summary>
    public string Move { get; set; } = "";
    public string Script { get; set; } = "";
}

/// <summary>
/// A stretch of an area with its own weather or music (<see cref="WorldOverlayFile.Zones"/>): a rectangle of tiles of the
/// area's matrix, from <c>x</c>, <c>z</c>, <c>width</c> tiles across and <c>depth</c> down.
/// </summary>
[JsonConverter(typeof(OneLine<OverlayZone>))]
public sealed class OverlayZone
{
    public int X { get; set; }
    public int Z { get; set; }
    public int Width { get; set; } = 1;
    public int Depth { get; set; } = 1;
    /// <summary>The weather's name as the headers give it (<c>Sandstorm</c>, <c>SlowAshfall</c>); left out, the area's.</summary>
    public string? Weather { get; set; }
    /// <summary>The song played there; left out, the area's.</summary>
    public string? BgmTrack { get; set; }

    /// <summary>
    /// A story flag the zone holds only while it is set (plan 21 · H8, part b): where the original sets the weather by a
    /// map's script for part of the story (Emerald's abnormal weather over the eastern sea while
    /// <c>FLAG_SYS_WEATHER_CTRL</c> is set, Sootopolis City's while the titans clash). Left out, the zone always holds.
    /// The game keeps it with <see cref="Overworld.Map.ApplyPresence"/>.
    /// </summary>
    public string? While { get; set; }

    // A zone with a flag holds nothing until the story has been asked (a map nobody has laid out by the story yet)
    private bool awake;

    /// <summary>Wakes or lays the zone to rest by its flag, as the story stands (<see cref="While"/>).</summary>
    public void Follow(Func<string, bool> has) => awake = While == null || has(While);

    public bool Holds(int x, int z) => (While == null || awake) && x >= X && x < X + Width && z >= Z && z < Z + Depth;
}

/// <summary>Where one of an area's warps leads: a tile of a hand-made map.</summary>
[JsonConverter(typeof(OneLine<OverlayDoor>))]
public sealed class OverlayDoor
{
    public int Warp { get; set; }
    public string Map { get; set; } = "";
    public int X { get; set; }
    public int Y { get; set; }
    public Direction Facing { get; set; } = Direction.Up;

    /// <summary>A story flag the door stays locked until (plan 02 · S6); left out for a door that is always open.</summary>
    public string? OpenedBy { get; set; }
}

/// <summary>
/// An area's wild Pokémon of ours once the National Pokédex is had (plan 03 · D12a, <see cref="WorldOverlayFile.National"/>):
/// two species for the grass's slots 8 and 9 (met 4 times in a hundred each, at the slots' own levels), where the
/// original put the species a second game in the console called up; and one for the Super Rod's slot 3 (4 in a
/// hundred, at its levels). Each list may be left out.
/// </summary>
public sealed class OverlayNational
{
    public List<string>? Land { get; set; }
    public List<string>? SuperRod { get; set; }

    /// <summary>The grass's slots the two take, and the Super Rod's slot the one takes.</summary>
    public const int FirstLandSlot = 8, SuperRodSlot = 3;
}

/// <summary>
/// An area's species of our own past level 100 (plan 03 · D15, design B; <see cref="WorldOverlayFile.Ours"/>): at most
/// two for the grass's rarest slots, 10 and 11 (1 in 100 each), one for the water's slot 4 and one for the Super Rod's
/// slot 4 (1 in 100 each), each at its own levels (its evolution level to four above), never mapped, met only once the
/// region's Hall of Fame is entered (Sinnoh's once Kanto's is, <see cref="OursSlots.GateFlag"/>).
/// </summary>
public sealed class OverlayOurs
{
    public List<OursSlot>? Land { get; set; }
    public List<OursSlot>? Surf { get; set; }
    public List<OursSlot>? SuperRod { get; set; }

    /// <summary>The grass's slots the two take, the water's slot and the Super Rod's slot the one takes.</summary>
    public const int FirstLandSlot = 10, SurfSlot = 4, SuperRodSlot = 4;

    /// <summary>How many each list may hold.</summary>
    public const int MostOnLand = 2, MostOnWater = 1, MostOnRod = 1;
}

/// <summary>
/// An area's alphas (plan 10 · F10, <see cref="Overworld.Alphas"/>; <see cref="WorldOverlayFile.Alphas"/>): species of the games, each
/// with its own levels, written <c>["Machamp", 55, 57]</c>, one of which a step in the area's tall grass meets one time in a hundred
/// once the region's Hall of Fame is entered. At most three; only the post-game zone lists any.
/// </summary>
public sealed class OverlayAlphas
{
    public List<OursSlot>? Land { get; set; }

    /// <summary>Met from the start, not only once the region's Hall of Fame is entered (plan 23 · Z18: Hisui's, whose alphas walk its fields from the first day).</summary>
    public bool? FromStart { get; set; }

    /// <summary>How many the list may hold.</summary>
    public const int Most = 3;
}

/// <summary>A species of ours and the levels it is met at, written <c>["Ratchisel", 105, 109]</c>.</summary>
[JsonConverter(typeof(OursSlotConverter))]
public sealed record OursSlot(string Species, int MinLevel, int MaxLevel);

/// <summary>Reads and writes an <see cref="OursSlot"/> as an array of its three values.</summary>
public sealed class OursSlotConverter : JsonConverter<OursSlot>
{
    public override OursSlot Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options)
    {
        using var doc = JsonDocument.ParseValue(ref reader);
        var a = doc.RootElement;
        if (a.ValueKind != JsonValueKind.Array || a.GetArrayLength() != 3)
            throw new JsonException("A slot of ours is written [\"Species\", lowest level, highest level].");
        return new OursSlot(a[0].GetString() ?? "", a[1].GetInt32(), a[2].GetInt32());
    }

    public override void Write(Utf8JsonWriter writer, OursSlot value, JsonSerializerOptions options)
    {
        writer.WriteStartArray();
        writer.WriteStringValue(value.Species);
        writer.WriteNumberValue(value.MinLevel);
        writer.WriteNumberValue(value.MaxLevel);
        writer.WriteEndArray();
    }
}

/// <summary>
/// One of an area's warps that the story switches (plan 02 · S10): there only until a flag is set, or only once it is.
/// </summary>
[JsonConverter(typeof(OneLine<OverlaySwitch>))]
public sealed class OverlaySwitch
{
    public int Warp { get; set; }
    public string? Until { get; set; }
    public string? From { get; set; }
}

/// <summary>
/// One of an area's triggers given its script: the name of one in the area's script file, or a common one. It is the
/// original's trigger by its number (<see cref="Trigger"/>), or one of our own where the original has none: its tiles
/// (<see cref="X"/>, <see cref="Z"/>, <see cref="Width"/>, <see cref="Depth"/>, in tiles of the map) and the variable
/// and value it waits for, as an area file's are written.
/// </summary>
[JsonConverter(typeof(OneLine<OverlayTrigger>))]
public sealed class OverlayTrigger
{
    public int? Trigger { get; set; }
    public string Script { get; set; } = "";
    public int? X { get; set; }
    public int? Z { get; set; }
    public int Width { get; set; } = 1;
    public int Depth { get; set; } = 1;
    public string? Variable { get; set; }
    public int Value { get; set; }
}

/// <summary>A wall or a ceiling walked on, laid out flat (<see cref="WorldOverlayFile.Walls"/>).</summary>
public sealed class OverlayWall
{
    public GravitySide Side { get; set; }
    /// <summary>Its first column, east of the floors' chunks: what stands on it is placed by these tiles.</summary>
    public int X { get; set; }
    /// <summary>Its first row, which is the row of the floor beside it.</summary>
    public int Z { get; set; }
    /// <summary>The line of the floor it stands up at, in tiles from the west: a west wall stands where that column begins, an east wall likewise. Left out for a ceiling, which goes on from the wall named before it.</summary>
    public int? Edge { get; set; }
    /// <summary>Its rows, a character to a tile: <c>.</c> stone walked on, <c>#</c> rock, <c>~</c> water, a space nothing.</summary>
    public List<string> Plan { get; set; } = new();
}

/// <summary>A step that turns one's footing, and the way back (<see cref="WorldOverlayFile.Turns"/>).</summary>
[JsonConverter(typeof(OneLine<OverlayTurn>))]
public sealed class OverlayTurn
{
    public int X { get; set; }
    public int Z { get; set; }
    /// <summary>The way one steps from that tile.</summary>
    public Direction Way { get; set; }
    public int ToX { get; set; }
    public int ToZ { get; set; }
    /// <summary>The way one steps from the other tile to come back.</summary>
    public Direction Back { get; set; }
}

/// <summary>A tile of an imported area that leads onto a hand-made map.</summary>
[JsonConverter(typeof(OneLine<OverlayExit>))]
public sealed class OverlayExit
{
    public int X { get; set; }
    public int Z { get; set; }
    public string Map { get; set; } = "";
    public int ToX { get; set; }
    public int ToY { get; set; }
    public Direction Facing { get; set; } = Direction.Up;
    /// <summary>A story flag that keeps the way shut, a wall like a locked door, until a script sets it (plan 39 · CR1: the workshop's door); left out, the way is always open.</summary>
    public string? OpenedBy { get; set; }
}

/// <summary>A tile of an imported area and the script of the area's file it runs (<see cref="WorldOverlayFile.ReadAt"/>, <see cref="WorldOverlayFile.Pits"/>).</summary>
[JsonConverter(typeof(OneLine<OverlayTileScript>))]
public sealed class OverlayTileScript
{
    public int X { get; set; }
    public int Z { get; set; }
    public string Script { get; set; } = "";
}

/// <summary>A hole of an imported area that a pushed boulder fills, and the flag that says it is filled (<see cref="WorldOverlayFile.Holes"/>).</summary>
[JsonConverter(typeof(OneLine<OverlayHole>))]
public sealed class OverlayHole
{
    public int X { get; set; }
    public int Z { get; set; }
    public int Width { get; set; } = 1;
    public int Depth { get; set; } = 1;
    public string FilledBy { get; set; } = "";
}

/// <summary>Who one of the original's people is in our game. They stand where the area file puts them.</summary>
/// <summary>
/// A trainer of the imported world (plan 08 · P7): what they say before and after the battle, in our own words. Their
/// id, name, class, team, prize money and items are the trainer table's alone (<c>trainers.json</c>,
/// <see cref="TrainerDatabase.Fill"/>), found by the id the area file's object gives as its script, and how far they
/// see is the area file's (<see cref="AreaObject.Sight"/>).
/// </summary>
public sealed class OverlayTrainer
{
    /// <summary>
    /// Only for someone a script battles whose object in the area file names no trainer of its own (Jubilife City's
    /// grunts): the table's id.
    /// </summary>
    public string? Id { get; set; }

    public string DialogueBefore { get; set; } = string.Empty;
    public string DialogueAfter { get; set; } = string.Empty;
}

public sealed class OverlayPerson
{
    /// <summary>Only for people other data refers to (a trainer's id is their trainer record's).</summary>
    public string? Id { get; set; }
    public string Name { get; set; } = "";

    /// <summary>Which of our characters plays them; left out to go by the original's looks.</summary>
    public string? NpcType { get; set; }
    public List<string>? Dialog { get; set; }
    public bool? IsStarterBriefcase { get; set; }

    /// <summary>
    /// Someone who sees to the team: a nurse, or a mother at home (plan 19 · K1: a GBA game's house is a room of its
    /// import, with no map file to say so). A white-out wakes the player beside them.
    /// </summary>
    public bool? IsHealingNurse { get; set; }

    /// <summary>The script talking to them runs: one of the area's script file, or a common one. Left out, they do what they are.</summary>
    public string? Script { get; set; }

    /// <summary>
    /// A story flag that takes them off the map while it is set. Left out, it is the one the area file gives the
    /// object (the original's own); <c>""</c> for someone who stays whatever that flag says.
    /// </summary>
    public string? HiddenBy { get; set; }

    /// <summary>A story flag they wait for: they are on the map only while it is set.</summary>
    public string? ShownBy { get; set; }

    /// <summary>Someone who battles: their lines, and nothing else, since who they are is Platinum's (plan 08 · P7).</summary>
    public OverlayTrainer? Trainer { get; set; }

    /// <summary>For an item ball the overlay places itself (one whose script says what is in it): the item it holds.</summary>
    public string? Item { get; set; }

    /// <summary>
    /// Keeps them standing where the original has them move about (plan 02 · S6): someone a scene of ours walks
    /// from a tile it counts on.
    /// </summary>
    public bool Still { get; set; }

    /// <summary>How they are set where the furniture under them doesn't decide it (<see cref="Overworld.NPC.Stance"/>, plan 11 · C7).</summary>
    public Overworld.Stance? Stance { get; set; }

    /// <summary>
    /// The tile they stand on, where it isn't the one the area's file gives them (plan 06 · R16a: the Underground's
    /// hikers, whom the original stands by a table of its own code as the map is come to).
    /// </summary>
    public int[]? At { get; set; }

    /// <summary>
    /// A flag they are seen only while it is set (plan 21 · H12, part k: Faraway Island's Mew hiding in the grass,
    /// Emerald's <c>set_invisible</c>): unset, they are on the map, in the way and spoken to, and not drawn
    /// (<see cref="Overworld.NPC.OutOfSight"/>). Null for everyone else.
    /// </summary>
    public string? SeenBy { get; set; }

    /// <summary>
    /// For a Pokémon of the overlay's: how much larger than its field sprite it is drawn, from 1 to an alpha's 1.5
    /// (plan 23: Resolution Cave's Zygarde, a legendary that waits where it is met). Null for its own size.
    /// </summary>
    public float? Scale { get; set; }

    /// <summary>
    /// For someone the overlay makes a Pokémon (<c>npcType</c> <c>Pokemon</c>) whose looks the original sets by
    /// script: the species it stands as until one dresses it (plan 06 · R16c: Amity Square's <c>follower_mon</c>, the
    /// Pokémon of the team let out of its ball there).
    /// </summary>
    public string? Species { get; set; }

    /// <summary>
    /// How far above the floor under them they are drawn, in the room's drawn units, where the original lays them on furniture (plan 19 · K3:
    /// the three Poké Balls on Oak's table); left out, on the floor.
    /// </summary>
    public float? Level { get; set; }
}

/// <summary>A tile that leads elsewhere: to the warp numbered <see cref="ToWarp"/> of the area <see cref="To"/>.</summary>
[JsonConverter(typeof(OneLine<AreaWarp>))]
public sealed class AreaWarp
{
    public int X { get; set; }
    public int Z { get; set; }
    public string To { get; set; } = "";
    public int ToWarp { get; set; }

    /// <summary>
    /// True for a warp that is only where someone lands (plan 19 · K6, part b): a GBA game's floor below a hole
    /// (<see cref="Overworld.TileBehavior.Hole"/>) keeps a warp for each hole above it, on a tile that is no way
    /// anywhere, as the place its faller comes down; the original never takes it, since its tile's behaviour is none
    /// of a warp's. Its place is still counted among the area's warps, which the holes above name by number, and it
    /// leads nowhere. Left out, a warp like any other.
    /// </summary>
    public bool? Landing { get; set; }
}

/// <summary>A person or a thing standing on the area: what it looks like, how it moves and which script it runs.</summary>
[JsonConverter(typeof(OneLine<AreaObject>))]
public sealed class AreaObject
{
    public string Id { get; set; } = "";
    public string Looks { get; set; } = "";
    public string Movement { get; set; } = "";
    public int X { get; set; }
    public int Z { get; set; }
    public int Facing { get; set; }
    public int RangeX { get; set; }
    public int RangeZ { get; set; }

    /// <summary>
    /// How high the original stands it, in tiles; left out on the ground. Someone on a bridge's deck has the deck's
    /// height here, and the ground under them may be walked (or be a way into a cave, as under the Cycling Road).
    /// </summary>
    public int? Y { get; set; }

    /// <summary>
    /// For a trainer: how they watch for the player; left out for everyone else. The original's trainer type by name:
    /// <c>normal</c> looks the way they face, <see cref="ViewsAllDirections"/> every way at once, and the rest
    /// (<c>face_sides</c>, <c>face_clockwise</c>, <c>spin_counterclockwise</c>...) are how they turn while they wait,
    /// which the original's sight check reads as <c>normal</c> (<c>trainer_encounter.c</c>, <c>GetTrainerType</c>).
    /// </summary>
    public string? Trainer { get; set; }

    /// <summary>The <see cref="Trainer"/> of one who watches north, south, west and east at once (<c>TRAINER_TYPE_VIEW_ALL_DIRECTIONS</c>).</summary>
    public const string ViewsAllDirections = "view_all_directions";

    /// <summary>For a trainer: how many tiles ahead they see the player.</summary>
    public int? Sight { get; set; }

    /// <summary>The flag that hides the object while set; left out when it is always there.</summary>
    public string? HiddenBy { get; set; }

    /// <summary>For an item lying in its ball: the item, by the game's name for it, and how many when more than one.</summary>
    public string? Item { get; set; }
    public int? Count { get; set; }

    /// <summary>For a patch of soft soil: its number among the save's 128 berry patches (plan 06 · R14a).</summary>
    public int? Patch { get; set; }

    public string Script { get; set; } = "";
}

/// <summary>Something read or found by facing a tile: a signboard, a hidden item.</summary>
[JsonConverter(typeof(OneLine<AreaSign>))]
public sealed class AreaSign
{
    /// <summary>The <see cref="Type"/> of a sign that is an item nobody can see.</summary>
    public const int HiddenItem = 2;

    /// <summary>The <see cref="Type"/> of a sign that is read: its script says what it says (a GBA game's signposts, plan 19 · K1).</summary>
    public const int Read = 0;

    /// <summary>
    /// The <see cref="Type"/> of a secret base's spot (a GBA game's, plan 21 · H10): a tree, a shrub or an indent in a
    /// rock wall that Secret Power opens; its <see cref="Script"/> is the base's id (<c>SECRET_BASE_TREE1_1</c>).
    /// </summary>
    public const int SecretBase = 3;

    public int X { get; set; }
    public int Z { get; set; }
    public int Type { get; set; }
    public string Script { get; set; } = "";

    /// <summary>
    /// For a hidden item: the item by the game's name for it, how many when more than one, the flag set once it
    /// has been found, and from how many tiles away the original's Dowsing Machine notices it.
    /// </summary>
    public string? Item { get; set; }
    public int? Count { get; set; }
    public string? Flag { get; set; }
    public int? Range { get; set; }

    /// <summary>For a hidden item buried in the ground (plan 23, Alola): dug up only on a ridden Stoutland's back.</summary>
    public bool? Buried { get; set; }
}

/// <summary>A rectangle that starts a script when stepped on while a story variable has a value.</summary>
[JsonConverter(typeof(OneLine<AreaTrigger>))]
public sealed class AreaTrigger
{
    public int X { get; set; }
    public int Z { get; set; }
    public int Width { get; set; } = 1;
    public int Depth { get; set; } = 1;
    public string Script { get; set; } = "";
    public string Variable { get; set; } = "";
    public string Value { get; set; } = "";
}

/// <summary>
/// Writes a small record on one line, so a chunk's hundred height plates take a hundred lines instead of nine
/// hundred. Reading is the ordinary reading.
/// </summary>
public sealed class OneLine<T> : JsonConverter<T> where T : class, new()
{
    private static readonly JsonSerializerOptions Inner = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
        Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping,
        NumberHandling = JsonNumberHandling.AllowReadingFromString,
        Converters = { new JsonStringEnumConverter() }
    };

    public override T Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options)
    {
        using var doc = JsonDocument.ParseValue(ref reader);
        var value = new T();
        // Read strictly (plan 24 · X4, GameDataFiles.Strict), a key no property has is refused, case and all
        if (options.UnmappedMemberHandling == JsonUnmappedMemberHandling.Disallow && doc.RootElement.ValueKind == JsonValueKind.Object)
        {
            var known = typeof(T).GetProperties().Where(p => p.CanWrite)
                .Select(p => JsonNamingPolicy.CamelCase.ConvertName(p.Name)).ToHashSet(StringComparer.Ordinal);
            foreach (var key in doc.RootElement.EnumerateObject())
                if (!known.Contains(key.Name)) throw new UnknownKeyException(key.Name);
        }
        foreach (var property in typeof(T).GetProperties().Where(p => p.CanWrite))
        {
            string name = JsonNamingPolicy.CamelCase.ConvertName(property.Name);
            if (!doc.RootElement.TryGetProperty(name, out var element)) continue;
            try
            {
                property.SetValue(value, element.Deserialize(property.PropertyType, Inner));
            }
            catch (JsonException e)
            {
                // The serializer gives the path of the record; the field and what it couldn't take are said here
                throw new JsonException($"'{name}': {e.Message.Split(" Path: ")[0]}");
            }
        }
        return value;
    }

    public override void Write(Utf8JsonWriter writer, T value, JsonSerializerOptions options)
    {
        var text = new StringBuilder("{ ");
        bool first = true;
        foreach (var property in typeof(T).GetProperties().Where(p => p.CanRead && p.CanWrite))
        {
            object? field = property.GetValue(value);
            if (field == null) continue;
            if (!first) text.Append(", ");
            first = false;
            text.Append('"').Append(JsonNamingPolicy.CamelCase.ConvertName(property.Name)).Append("\": ");
            text.Append(JsonSerializer.Serialize(field, property.PropertyType, Inner));
        }
        text.Append(" }");
        // The writer puts raw values straight after one another, so each record brings its own line break
        if (writer.Options.Indented) text.Insert(0, "\n" + new string(' ', writer.CurrentDepth * 2));
        writer.WriteRawValue(text.ToString(), skipInputValidation: true);
    }
}
