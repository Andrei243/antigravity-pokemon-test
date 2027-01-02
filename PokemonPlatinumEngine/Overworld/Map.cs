using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// A named part of a large map: a town or a route of the imported world. It has the name, the music, the wild
/// Pokémon and the look that a small map has for the whole of itself.
/// </summary>
public sealed class MapArea
{
    /// <summary>The area's key in the world files: <c>twinleaf_town</c>.</summary>
    public string Key { get; init; } = "";
    public string DisplayName { get; set; } = "";
    public string BgmTrack { get; set; } = "";

    /// <summary>False for an area that is drawn as scenery but not yet built: nobody can walk into it.</summary>
    public bool Open { get; set; }

    /// <summary>
    /// A place whose wild Pokémon stand in sight whatever the options' WILD POKéMON row says (plan 38 · EX6, plan 23 ·
    /// Z22: a place's own rule). Nothing of the world files sets it yet; a map file's <c>wildVisible</c> sets
    /// <see cref="Map.WildVisible"/>, which a place with no area asks.
    /// </summary>
    public bool WildVisible { get; set; }

    /// <summary>A zone of the Z-A Royale (plan 23 · Z23): by night its challengers stand in it and the Royale's panel shows.</summary>
    public bool RoyaleZone { get; set; }

    public TreeStyle? Trees { get; set; }

    /// <summary>What falls or hangs in the air here.</summary>
    public FieldWeather Weather { get; set; }

    /// <summary>
    /// For the five places whose weather follows Platinum's calendar (plan 01 · M7): the weather of each day of a
    /// leap year, from the first of January (<see cref="Weathers.CalendarDay"/>). Null for every other area.
    /// </summary>
    public IReadOnlyList<FieldWeather>? Calendar { get; init; }

    /// <summary>The area's weather on a day: the calendar's, where it follows one.</summary>
    public FieldWeather WeatherOn(DateTime day) => Calendar is { Count: 366 } days ? days[Weathers.CalendarDay(day)] : Weather;

    /// <summary>
    /// Stretches of the area with weather or music of their own (plan 21 · H4: Route 111's desert, Route 113's ash), in
    /// tiles of the map; the first that holds a tile wins. Empty for nearly every area.
    /// </summary>
    public List<Data.OverlayZone> Zones { get; } = new();

    /// <summary>The zone a tile of the area lies in, or null.</summary>
    public Data.OverlayZone? ZoneAt(int x, int y)
    {
        foreach (var zone in Zones) if (zone.Holds(x, y)) return zone;
        return null;
    }

    /// <summary>The weather over a tile of the area on a day: its zone's, where it has one, else the area's.</summary>
    public FieldWeather WeatherAt(int x, int y, DateTime day) =>
        ZoneAt(x, y) is { Weather: { } weather } ? Weathers.Of(weather) : WeatherOn(day);

    /// <summary>Snow country: more of its open ground is snow than lawn, so snow lies on its trees too.</summary>
    public bool Snowbound { get; set; }

    /// <summary>What the air of the place does to its light (plan 01 · M10, part b): a volcano's ash and heat, a temple's cold.</summary>
    public AreaClimate Climate { get; init; }

    /// <summary>Its wild Pokémon may call for help (plan 14 · B5): its overlay's <c>callsForHelp</c>.</summary>
    public bool CallsForHelp { get; init; }

    /// <summary>Butterflies by day and fireflies after dark fly in its air (plan 23 · Z17, life): its overlay's <c>airLife</c>.</summary>
    public bool AirLife { get; init; }

    /// <summary>A ball may be thrown here from the field at a wild Pokémon in sight (plan 23 · Z18, <see cref="Overworld.FieldCatch"/>): its overlay's <c>fieldCatch</c>.</summary>
    public bool FieldCatch { get; init; }

    /// <summary>Its alphas walk from the start, not only after the region's Hall of Fame (plan 23 · Z18: Hisui's; its overlay's <c>alphas.fromStart</c>).</summary>
    public bool AlphasFromStart { get; init; }

    public Architecture? Architecture { get; set; }
    public BattleArena? Arena { get; set; }

    /// <summary>
    /// The original's battle background for the area (<c>Plain</c>, <c>Forest</c>, <c>City</c>, <c>Mountain</c>,
    /// <c>Snow</c>, <c>Cave1</c>…), which with the tile underfoot picks the ground a battle is fought on
    /// (plan 06 · R6: Camouflage, Nature Power, Secret Power). Empty where the world files give none.
    /// </summary>
    public string BattleBackground { get; set; } = "";
    public List<string> EvolutionSites { get; } = new();

    /// <summary>What the original's header calls the place: <c>Town</c>, <c>Outdoors</c>, <c>Cave</c>, <c>Indoors</c>, <c>PokemonCenter</c> or <c>Underground</c>.</summary>
    public string Kind { get; init; } = "";

    public bool IsTown => Kind == "Town";
    public bool IsCave => Kind == "Cave";

    /// <summary>What the header lets the player do here (plan 02 · S2): ride the Bicycle, use an Escape Rope (and Dig), fly away (and Teleport).</summary>
    public bool BikeAllowed { get; init; }
    public bool EscapeRopeAllowed { get; init; }
    public bool FlyAllowed { get; init; }

    /// <summary>
    /// The map Dive goes down onto from this area's dark water, and the map coming up from this area's sea floor
    /// comes up onto (plan 21 · H5; the GBA's <c>dive</c> and <c>emerge</c> connections, <c>WorldAreaFile.Dive</c> and
    /// <c>Emerge</c>, which name the area below or above): tile for tile, the same tile there. Null where there is
    /// none, or where that area isn't open yet.
    /// </summary>
    public string? Dive { get; init; }
    public string? Emerge { get; init; }

    /// <summary>
    /// Where Dive goes down to, and coming up comes up onto, from anywhere in an area that has no floor or sea laid tile
    /// for tile under or over it (plan 21 · H8, part b; Emerald's <c>setdivewarp</c> in a map's own script, kept by the
    /// overlay's <c>diveTo</c> and <c>emergeTo</c>): Sootopolis City's harbour and the pool under its crater, the
    /// Seafloor Cavern's mouth and the pool under the sea that leads into it. Null where the area has none, or where that
    /// place isn't open yet. A tile-for-tile <see cref="Dive"/> or <see cref="Emerge"/> is asked first.
    /// </summary>
    public Data.MapSpot? DiveSpot { get; init; }
    public Data.MapSpot? EmergeSpot { get; init; }

    /// <summary>
    /// Tiles of the area's floor that come up somewhere of their own and not at <see cref="EmergeSpot"/> (plan 21 · H12,
    /// part a: the Sealed Chamber's last tile, which comes up in the chamber above), by tile of the area's matrix.
    /// </summary>
    public Dictionary<(int X, int Y), Data.MapSpot> EmergeAt { get; } = new();

    /// <summary>
    /// The map a cracked floor of the area drops whoever walks onto it to, tile for tile (plan 21 · H8, part c: Sky Pillar's
    /// floors, Emerald's <c>setholewarp</c> in each floor's own script, kept by the overlay's <c>holeTo</c>); null for none.
    /// </summary>
    public string? HoleTo { get; init; }

    /// <summary>The wild Pokémon of the area's grass and caves, and Platinum's rate for them (see <see cref="EncounterSteps"/>).</summary>
    public List<WildEncounterEntry> WildEncounters { get; } = new();
    public int LandRate { get; set; }

    /// <summary>
    /// What other moments put in some of the land's slots (plan 06 · R13; <see cref="EncounterSlots"/>): the day's
    /// and the night's two (slots 2 and 3), a swarm's two (slots 0 and 1) and the Poké Radar's four (slots 4, 5, 10
    /// and 11). Empty where the area has no grass.
    /// </summary>
    public List<string> DaySlots { get; } = new();
    public List<string> NightSlots { get; } = new();
    public List<string> SwarmSlots { get; } = new();

    /// <summary>The species a swarm puts in the water's first slot and in the rods' slots (plan 20 · J13, part c; HeartGold's); null for none.</summary>
    public string? SurfSwarm { get; set; }
    public string? FishSwarm { get; set; }
    public List<string> RadarSlots { get; } = new();

    /// <summary>The two species the Pokégear's Hoenn Sound and Sinnoh Sound bring into slots 2 and 3, and 4 and 5 (plan 20 · J3).</summary>
    public List<string> HoennSounds { get; } = new();
    public List<string> SinnohSounds { get; } = new();

    /// <summary>Whether the original's header puts the area in Kanto (HeartGold's <c>regionNo</c>, plan 20, part q): the radio's Kanto station.</summary>
    public bool InKanto { get; set; }

    /// <summary>
    /// Our own species once the National Pokédex is had (plan 03 · D12a, an overlay's <c>national</c>): two for the
    /// grass's slots 8 and 9, and one for the Super Rod's slot 3. Empty where the area adds none.
    /// </summary>
    public List<string> NationalSlots { get; } = new();
    public List<string> NationalSuperRod { get; } = new();

    /// <summary>
    /// Our own species past level 100 (plan 03 · D15, an overlay's <c>ours</c>): up to two for the grass's slots 10 and
    /// 11, one for the water's slot 4 and one for the Super Rod's slot 4, each at its own levels. Empty where none live.
    /// </summary>
    public List<OursSlot> OursLand { get; } = new();
    public List<OursSlot> OursSurf { get; } = new();
    public List<OursSlot> OursSuperRod { get; } = new();

    /// <summary>The alphas the area's overlay lists (plan 10 · F10, <see cref="Alphas"/>): met in its tall grass once the region's Hall of Fame is entered; empty for every area of Platinum's own.</summary>
    public List<OursSlot> AlphaLand { get; } = new();

    /// <summary>
    /// What each game in the console's second slot puts in the grass's slots 8 and 9 (plan 08 · P23, the original's
    /// <c>ruby</c>, <c>sapphire</c>, <c>emerald</c>, <c>firered</c> and <c>leafgreen</c>, <c>WildEncounters_ReplaceDualSlotEncounters</c>);
    /// null where the area has no grass.
    /// </summary>
    public DualSlotTables? DualSlot { get; set; }

    /// <summary>The wild Pokémon met surfing on the area's water, and the rate for them.</summary>
    public List<WildEncounterEntry> WaterEncounters { get; } = new();
    public int WaterRate { get; set; }

    /// <summary>Shellos and Gastrodon are met here in the east sea's colours, and the Unown in this table's letters (plan 06 · R10).</summary>
    public bool EastSea { get; init; }
    public int UnownTable { get; init; }

    /// <summary>The wild Pokémon hooked with each rod (by <see cref="FishingRod"/>), and each rod's rate (plan 02 · S2).</summary>
    public List<WildEncounterEntry>[] RodEncounters { get; } = { new(), new(), new() };
    public int[] RodRates { get; } = new int[3];

    /// <summary>
    /// The wild Pokémon found under a rock smashed here, and the rate for them (plan 21 · H4; Emerald's
    /// <c>rock_smash_mons</c>, five slots weighted as the water's). Empty in every place of Platinum's.
    /// </summary>
    public List<WildEncounterEntry> RockSmashEncounters { get; } = new();
    public int RockSmashRate { get; set; }

    /// <summary>The area's Headbutt trees and their tables (plan 38 · EX4; HeartGold's); null where it has none.</summary>
    public AreaHeadbuttTrees? Headbutt { get; set; }

    /// <summary>The slots the Johto Safari Zone's objects bring (plan 38 · EX8; HeartGold's); empty everywhere else.</summary>
    public List<Models.SafariSlot> SafariSlots { get; } = new();

    /// <summary>
    /// Black 2's tables beside the grass's and the water's (plan 22 · U4; <c>WorldAreaFile.DarkGrass</c> and its
    /// kin): the dark grass's, the grass that shakes, the water that ripples and a rod cast into it. Empty in every
    /// place of the other regions. The dark grass's is met on its tiles; the other three are met on the day's patches
    /// (plan 38 · EX11, <see cref="UnovaSpecialGrass"/>): shaking grass and ripples through the step's own roll, a cave's
    /// dust clouds and a bridge's shadows on the step onto them.
    /// </summary>
    public List<WildEncounterEntry> DarkGrassEncounters { get; } = new();
    public int DarkGrassRate { get; set; }
    public List<WildEncounterEntry> ShakingGrassEncounters { get; } = new();
    public int ShakingGrassRate { get; set; }
    public List<WildEncounterEntry> RipplingWaterEncounters { get; } = new();
    public int RipplingWaterRate { get; set; }
    public List<WildEncounterEntry> RipplingRodEncounters { get; } = new();
    public int RipplingRodRate { get; set; }

    /// <summary>
    /// The tables of the seasons after spring where they differ (plan 22 · U4; <c>WorldAreaFile.Seasons</c>), each
    /// whole. Empty for an area whose wild Pokémon are the same all year, which is every area but some of Unova's.
    /// </summary>
    public Dictionary<Core.Season, WildTables> SeasonTables { get; } = new();

    /// <summary>
    /// The grass's other tables, picked by a variable of the story (plan 21 · H12, part k: Emerald's Altering Cave,
    /// <see cref="WorldAreaFile.LandSets"/>): set n is met while <see cref="EncounterMoment.LandSet"/> is n, set 0 being
    /// <see cref="WildEncounters"/> itself. Empty everywhere else.
    /// </summary>
    public List<List<WildEncounterEntry>> LandSets { get; } = new();

    /// <summary>
    /// The tables met in a season (plan 22 · U4): the season's own where the area has them, the area's own otherwise,
    /// which are spring's and those of every place without seasons (<paramref name="season"/> null).
    /// </summary>
    public WildTables TablesFor(Core.Season? season) =>
        season is { } s && SeasonTables.TryGetValue(s, out var own) ? own : new WildTables
        {
            Land = WildEncounters, LandRate = LandRate, Water = WaterEncounters, WaterRate = WaterRate,
            SuperRod = RodEncounters[(int)FishingRod.Super], SuperRodRate = RodRates[(int)FishingRod.Super],
            DarkGrass = DarkGrassEncounters, DarkGrassRate = DarkGrassRate,
            ShakingGrass = ShakingGrassEncounters, ShakingGrassRate = ShakingGrassRate,
            RipplingWater = RipplingWaterEncounters, RipplingWaterRate = RipplingWaterRate,
            RipplingRod = RipplingRodEncounters, RipplingRodRate = RipplingRodRate
        };
}

/// <summary>
/// One season's wild Pokémon of an area (plan 22 · U4; <see cref="MapArea.TablesFor"/>): the land's, the water's, the
/// Super Rod's and Black 2's own three, each with its rate. The Old and Good Rods are the area's all year (Black 2 has
/// one rod).
/// </summary>
public sealed class WildTables
{
    public IReadOnlyList<WildEncounterEntry> Land { get; init; } = Array.Empty<WildEncounterEntry>();
    public int LandRate { get; init; }
    public IReadOnlyList<WildEncounterEntry> Water { get; init; } = Array.Empty<WildEncounterEntry>();
    public int WaterRate { get; init; }
    public IReadOnlyList<WildEncounterEntry> SuperRod { get; init; } = Array.Empty<WildEncounterEntry>();
    public int SuperRodRate { get; init; }
    public IReadOnlyList<WildEncounterEntry> DarkGrass { get; init; } = Array.Empty<WildEncounterEntry>();
    public int DarkGrassRate { get; init; }
    public IReadOnlyList<WildEncounterEntry> ShakingGrass { get; init; } = Array.Empty<WildEncounterEntry>();
    public int ShakingGrassRate { get; init; }
    public IReadOnlyList<WildEncounterEntry> RipplingWater { get; init; } = Array.Empty<WildEncounterEntry>();
    public int RipplingWaterRate { get; init; }
    public IReadOnlyList<WildEncounterEntry> RipplingRod { get; init; } = Array.Empty<WildEncounterEntry>();
    public int RipplingRodRate { get; init; }
}

public class Map
{
    /// <summary>Tiles along each side of a chunk of a streamed map.</summary>
    public const int ChunkTiles = 32;

    public string Name { get; set; } = "Twinleaf Town";
    public string DisplayName { get; set; } = "Twinleaf Town";
    public string BgmTrack { get; set; } = "";
    public InteriorStyle Interior { get; set; } = InteriorStyle.None;
    public bool IsIndoors => Interior != InteriorStyle.None;

    /// <summary>How a cave that is a building is built (plan 20, wave 77: the Burned Tower's timbers, the Ruins of Alph's stone); rock for every other.</summary>
    public CaveLook CaveLook { get; set; } = CaveLook.Rock;

    /// <summary>
    /// What a room's inner walls are (plan 20 · J15, part s; style guide, "Rooms", "Partitions of their own"): its own
    /// wall cut to the wainscot unless its catalogue gives it another look (the Goldenrod Gym's hedges, the S.S. Aqua's
    /// bulkheads). Only drawing reads it.
    /// </summary>
    public PartitionLook Partitions { get; set; } = PartitionLook.Wall;

    /// <summary>
    /// Stretches of a room's inner walls that stand for something else than the rest (plan 20 · J15, part u: the table in
    /// the middle of the S.S. Aqua's mess among its bulkheads), each a rectangle of tiles and its look. Only drawing reads it.
    /// </summary>
    public IReadOnlyList<PartitionPatch> PartitionPatches { get; set; } = Array.Empty<PartitionPatch>();

    /// <summary>The look of the inner wall at a tile: a patch's where one covers it, the room's own otherwise.</summary>
    public PartitionLook PartitionAt(int x, int y)
    {
        foreach (var patch in PartitionPatches)
            if (patch.Covers(x, y)) return patch.Look;
        return Partitions;
    }

    /// <summary>
    /// Where a room's floor begins: the first column and the first row with anything but wall on them, above the
    /// front wall's row. Its side wall stands west of the one and its back wall north of the other. The rooms made
    /// by hand begin at (1, 2); a room rebuilt to the original's plan begins where the original's floor does, so its
    /// people stand on the original's tiles. Wall tiles inside that are the room's own inner walls. A door in a side
    /// wall (a gate house's) is part of that wall.
    /// </summary>
    public (int Left, int Back) RoomCorner()
    {
        int left = Width, back = Height;
        for (int y = 0; y < Height - 1; y++)
            for (int x = 0; x < Width; x++)
            {
                if (groundLayer[y * Width + x] is TileType.Wall || x == 0 && groundLayer[y * Width + x] == TileType.Door) continue;
                left = Math.Min(left, x);
                back = Math.Min(back, y);
            }
        return left < Width ? (left, back) : (1, 2);
    }

    /// <summary>True for maps with a sizeable body of water (not a garden pond): battles there have a lake behind them.</summary>
    public bool HasLake => groundLayer.Count(t => t == TileType.Water) >= 40;

    /// <summary>
    /// Whether a battle that starts at a tile has a lake behind it. A small map is judged as a whole; on a map of
    /// the imported world only the water within sight counts, and a pond is anything smaller than 64 tiles.
    /// </summary>
    public bool HasLakeNear(int x, int y)
    {
        if (!IsStreamed) return HasLake;
        const int reach = 14;
        int water = 0;
        for (int ty = Math.Max(0, y - reach); ty <= Math.Min(Height - 1, y + reach); ty++)
            for (int tx = Math.Max(0, x - reach); tx <= Math.Min(Width - 1, x + reach); tx++)
                if (groundLayer[ty * Width + tx] == TileType.Water) water++;
        return water >= 64;
    }

    public TreeStyle Trees { get; set; } = TreeStyle.Round;

    /// <summary>
    /// What the map is where nothing else is said (plan 01 · M5): open country, or the inside of a cave, whose
    /// rock stands up as walls and which no sky lights and no weather reaches.
    /// </summary>
    public MapSetting Setting { get; set; } = MapSetting.Outdoors;
    public bool IsCave => Setting == MapSetting.Cave;

    /// <summary>The Distortion World (plan 01 · M8): islands over nothing, a light of their own, no weather.</summary>
    public bool IsVoid => Setting == MapSetting.Void;

    /// <summary>The walls and ceilings that are walked on here (the Distortion World's), laid out flat east of the floors; null everywhere else.</summary>
    public Gravity? Gravity { get; set; }

    /// <summary>The width of the map without the walls laid out flat beside it (<see cref="Gravity"/>): the map's own everywhere else.</summary>
    public int FloorWidth => Gravity?.FloorWidth ?? Width;

    /// <summary>The sea floor (plan 21 · H5): swum along after a dive, a light of its own whatever the hour, no weather.</summary>
    public bool IsUnderwater => Setting == MapSetting.Underwater;

    /// <summary>The map Dive goes down onto from this tile (plan 21 · H5), or null where the sea here has no floor that is open.</summary>
    public string? DiveAt(int x, int y) => DiveTargetAt(x, y)?.Map;

    /// <summary>The map coming up from this tile of the sea floor comes up onto (plan 21 · H5), or null.</summary>
    public string? EmergeAt(int x, int y) => EmergeTargetAt(x, y)?.Map;

    /// <summary>
    /// The map and tile Dive goes down onto from this tile: the same tile of the floor laid under it, or the area's one
    /// place below where its floor is no map of the sea's (plan 21 · H8, part b: <see cref="MapArea.DiveSpot"/>), or null.
    /// </summary>
    public Data.MapSpot? DiveTargetAt(int x, int y) => AreaAt(x, y) switch
    {
        { Open: true, Dive: { } below } => new Data.MapSpot(below, x, y),
        { Open: true, DiveSpot: { } spot } => spot,
        _ => null
    };

    /// <summary>
    /// Where a walker on this tile falls to: the same tile of the floor below, where the tile is a cracked floor of an area
    /// whose overlay names one (<see cref="MapArea.HoleTo"/>); null anywhere else.
    /// </summary>
    public Data.MapSpot? HoleTargetAt(int x, int y) =>
        BehaviourAt(x, y) is TileBehavior.CrackedFloor or TileBehavior.Hole && AreaAt(x, y) is { HoleTo: { } below } ? new Data.MapSpot(below, x, y) : null;

    /// <summary>
    /// Whether this tile is a hole already broken through to the floor below (plan 21 · H12, part c: Sky Pillar cracked all
    /// over, Emerald's <c>MB_CRACKED_FLOOR_HOLE</c>), which drops even a rider, where a cracked floor bears one.
    /// </summary>
    public bool IsOpenHole(int x, int y) => BehaviourAt(x, y) == TileBehavior.Hole && HoleTargetAt(x, y) != null;

    /// <summary>The map and tile coming up from this tile of the sea floor comes up onto, as <see cref="DiveTargetAt"/> goes down.</summary>
    public Data.MapSpot? EmergeTargetAt(int x, int y) => AreaAt(x, y) switch
    {
        { Open: true } area when area.EmergeAt.TryGetValue((x, y), out var own) => own,
        { Open: true, Emerge: { } above } => new Data.MapSpot(above, x, y),
        { Open: true, EmergeSpot: { } spot } => spot,
        _ => null
    };

    /// <summary>The camera the field is looked at with here, as the area's header in the original names it.</summary>
    public FieldCamera Camera { get; set; } = FieldCamera.Default;

    /// <summary>Whether the map's wild Pokémon stand in sight whatever the options say (plan 38 · EX6: a hideaway; a map file's <c>wildVisible</c>).</summary>
    public bool WildVisible { get; set; }

    /// <summary>Whether wild Pokémon stand in sight at a tile by the place's own rule: its area's, or the map's where it has none.</summary>
    public bool WildVisibleAt(int x, int y) => AreaAt(x, y) is { } area ? area.WildVisible : WildVisible;

    /// <summary>
    /// A place with no light of its own: nothing shows but a circle round the player until a Pokémon lights it
    /// with Flash (the original's <c>DarkFlash</c> weather, which only Wayward Cave has).
    /// </summary>
    public bool IsDark { get; set; }

    /// <summary>
    /// How far round the player a dark place is seen, in tiles to where nothing is: a cave's is <see cref="Darkness.Reach"/>;
    /// Dewford's Gym widens it as its trainers fall (<see cref="DewfordLights"/>, plan 21 · H3).
    /// </summary>
    public float DarkReach { get; set; } = Darkness.Reach;

    /// <summary>
    /// Whether Flash has lit this dark place (plan 02 · S2): the game keeps it from <see cref="FieldMoveRules.FlashFlag"/>
    /// for the map the player is on. A dark map that isn't lit is covered (<see cref="Darkness.Covers"/>).
    /// </summary>
    public bool Lit { get; set; }

    /// <summary>
    /// Whether Flash lifts this place's dark (plan 14 · B10): true everywhere but the Battle Pyramid's floors, whose dark
    /// is the Pyramid's own and only widens as battles are won (<see cref="Models.Frontier.BattlePyramidChallenge.Light"/>).
    /// </summary>
    public bool FlashLifts { get; set; } = true;

    /// <summary>
    /// Whether Defog has blown the fog away here: fog then reads as clear weather (<see cref="WeatherAt"/>), as the
    /// original sets the field's weather to clear. The game keeps it from <see cref="FieldMoveRules.DefogFlag"/>.
    /// </summary>
    public bool FogLifted { get; set; }

    /// <summary>
    /// The Gym's puzzle, for a Gym rebuilt to the original's plan (plan 01 · M9): the flower clock, the dark rooms'
    /// doors, the punching bags, the water. Null everywhere else.
    /// </summary>
    public GymPuzzle? Puzzle { get; set; }

    /// <summary>
    /// The place's own word on movement (plan 30 · FM1: its <c>world.json</c> entry's <c>movement</c>), laid over the
    /// region's by <c>GameEngine.MovementHere</c>; null, the region's.
    /// </summary>
    public Data.RegionMovement? Movement { get; set; }

    // ------------------------------------------------------------------ areas of a large map

    private MapArea?[]? areaGrid;
    private readonly List<MapArea> areas = new();

    /// <summary>See <see cref="MapStructures.BuildingsOf"/>.</summary>
    internal List<BuildingInfo>? BuildingCache;

    /// <summary>
    /// The buildings of a map of the imported world, each standing in for one of the original's models
    /// (<see cref="WorldMapBuilder"/>); null on a hand-made map, whose buildings are found from its tiles.
    /// </summary>
    public List<BuildingInfo>? PlacedBuildings { get; set; }

    /// <summary>
    /// True for a map of the imported world: it is too large to draw whole, so it is drawn a chunk at a time,
    /// and its name, music and wild Pokémon change from area to area.
    /// </summary>
    public bool IsStreamed => areaGrid != null;

    public int ChunkColumns => (Width + ChunkTiles - 1) / ChunkTiles;
    public int ChunkRows => (Height + ChunkTiles - 1) / ChunkTiles;

    public IReadOnlyList<MapArea> Areas => areas;

    /// <summary>Says which area a chunk belongs to (and makes this a streamed map).</summary>
    public void SetArea(int chunkX, int chunkY, MapArea area)
    {
        areaGrid ??= new MapArea?[ChunkColumns * ChunkRows];
        if (chunkX < 0 || chunkY < 0 || chunkX >= ChunkColumns || chunkY >= ChunkRows) return;
        areaGrid[chunkY * ChunkColumns + chunkX] = area;
        if (!areas.Contains(area)) areas.Add(area);
    }

    /// <summary>
    /// Says which area one tile belongs to, where it isn't its chunk's (plan 18 · W6: a Game Boy Advance map is not
    /// cut to the chunks' grid). A map none of whose chunks says so (Sinnoh's) keeps no grid of tiles at all.
    /// </summary>
    public void SetTileArea(int x, int y, MapArea area)
    {
        if (!InBounds(x, y)) return;
        tileAreas ??= new MapArea?[Width * Height];
        tileAreas[y * Width + x] = area;
        if (!areas.Contains(area)) areas.Add(area);
    }

    private MapArea?[]? tileAreas;

    /// <summary>The area a tile lies in; null on a small map, which is one place.</summary>
    public MapArea? AreaAt(int x, int y)
    {
        if (areaGrid == null || !InBounds(x, y)) return null;
        if (tileAreas != null && tileAreas[y * Width + x] is { } own) return own;
        return areaGrid[y / ChunkTiles * ChunkColumns + x / ChunkTiles];
    }

    public MapArea? FindArea(string key) => areas.FirstOrDefault(a => string.Equals(a.Key, key, StringComparison.OrdinalIgnoreCase));

    /// <summary>The tiles an area's chunks span, or null if the map has no such area.</summary>
    public (int X, int Y, int Width, int Height)? AreaBounds(string key)
    {
        if (areaGrid == null || FindArea(key) is not { } area) return null;
        int x0 = int.MaxValue, y0 = int.MaxValue, x1 = -1, y1 = -1;
        for (int cy = 0; cy < ChunkRows; cy++)
            for (int cx = 0; cx < ChunkColumns; cx++)
            {
                if (areaGrid[cy * ChunkColumns + cx] != area) continue;
                x0 = Math.Min(x0, cx); x1 = Math.Max(x1, cx);
                y0 = Math.Min(y0, cy); y1 = Math.Max(y1, cy);
            }
        if (x1 >= 0)
        {
            x0 *= ChunkTiles; y0 *= ChunkTiles;
            x1 = (x1 + 1) * ChunkTiles - 1;
            y1 = (y1 + 1) * ChunkTiles - 1;
        }
        // The tiles of an area that lies on other areas' chunks (a Game Boy Advance map's edge)
        if (tileAreas != null)
            for (int i = 0; i < tileAreas.Length; i++)
            {
                if (tileAreas[i] != area) continue;
                int x = i % Width, y = i / Width;
                x0 = Math.Min(x0, x); x1 = Math.Max(x1, x);
                y0 = Math.Min(y0, y); y1 = Math.Max(y1, y);
            }
        if (x1 < 0) return null;
        return (x0, y0, x1 - x0 + 1, y1 - y0 + 1);
    }

    /// <summary>The name of the place a tile is in: its area's, or the map's own.</summary>
    public string DisplayNameAt(int x, int y) =>
        Core.PlayerIdentity.Fill(AreaAt(x, y)?.DisplayName is { Length: > 0 } name ? name : DisplayName);

    /// <summary>
    /// <see cref="DisplayNameAt"/> as the chosen language writes it (plan 17 · N4): what a sign over the field, a shop's
    /// title and a save's card show. <see cref="DisplayNameAt"/> stays the identifier a Pokémon is "met at" and a save keeps.
    /// </summary>
    public string ShownNameAt(int x, int y)
    {
        string english = AreaAt(x, y)?.DisplayName is { Length: > 0 } name ? name : DisplayName;
        return Core.PlayerIdentity.Fill(Data.LocalNames.PlaceShown(ScriptFileAt(x, y), english));
    }

    public string BgmTrackAt(int x, int y) => AreaAt(x, y) is { } area
        ? area.ZoneAt(x, y)?.BgmTrack is { Length: > 0 } zoned ? zoned : area.BgmTrack is { Length: > 0 } track ? track : BgmTrack
        : BgmTrack;

    /// <summary>The stretch of its area a tile lies in that has weather or music of its own (plan 21 · H4), or null.</summary>
    public Data.OverlayZone? ZoneAt(int x, int y) => AreaAt(x, y)?.ZoneAt(x, y);

    /// <summary>
    /// The kind of tree on a tile: its area's, or, where the area names none (the forest that fills the world between
    /// its places), the chunk's own (the Battle Zone's filler forest is broad-leaved, plan 01 · M10), or the map's.
    /// </summary>
    public TreeStyle TreesAt(int x, int y) =>
        AreaAt(x, y)?.Trees ?? (chunkTrees != null && InBounds(x, y) ? chunkTrees[y / ChunkTiles * ChunkColumns + x / ChunkTiles] : null) ?? Trees;

    private TreeStyle?[]? chunkTrees;

    /// <summary>Says what kind of tree a chunk of scenery grows, where its area doesn't.</summary>
    public void SetChunkTrees(int chunkX, int chunkY, TreeStyle trees)
    {
        if (chunkX < 0 || chunkY < 0 || chunkX >= ChunkColumns || chunkY >= ChunkRows) return;
        chunkTrees ??= new TreeStyle?[ChunkColumns * ChunkRows];
        chunkTrees[chunkY * ChunkColumns + chunkX] = trees;
    }

    /// <summary>The weather of a small map as a whole (a map of the world has it by area: <see cref="WeatherAt"/>).</summary>
    public FieldWeather Weather { get; set; }

    /// <summary>
    /// The field's clock as the game last told it (seconds), which Emerald's abnormal weather turns by
    /// (<see cref="Weathers.Alternating"/>; plan 21 · H8, part b). The game sets it every frame from the field's life
    /// (<c>FieldLife.Now</c>), so the turns stop with the field under a battle or a menu; nought, the downpour.
    /// </summary>
    public double WeatherClock { get; set; }

    /// <summary>What falls or hangs in the air over a tile; in a room and a cave only fog hangs (the Lost Tower's top floor).</summary>
    /// <summary>A weather a developer's command lays over the whole map (plan 16 · T17, the console's <c>weather</c>); null for the place's own.</summary>
    public FieldWeather? WeatherOverride { get; set; }

    public FieldWeather WeatherAt(int x, int y)
    {
        if (WeatherOverride is { } over) return over;
        if (IsIndoors) return Weather == FieldWeather.Fog && !FogLifted ? FieldWeather.Fog : FieldWeather.Clear;
        // The calendar follows the computer's date, as the original follows the DS's
        var weather = AreaAt(x, y) is { } area ? area.WeatherAt(x, y, Core.GameClock.Today) : Weather;
        // The titans' clash takes the downpour and the drought by turns (plan 21 · H8, part b)
        weather = Weathers.Alternating(weather, WeatherClock);
        if (weather == FieldWeather.Fog && FogLifted) return FieldWeather.Clear;
        if (IsVoid) return FieldWeather.Clear;
        return IsCave && weather != FieldWeather.Fog ? FieldWeather.Clear : weather;
    }

    public Architecture ArchitectureAt(int x, int y) => AreaAt(x, y)?.Architecture ?? Architecture;

    public IReadOnlyList<string> EvolutionSitesAt(int x, int y) => AreaAt(x, y) is { } area ? area.EvolutionSites : EvolutionSites;

    /// <summary>The stage this map's battles are fought on; null lets the map decide (a room, or the ground under the player).</summary>
    public BattleArena? Arena { get; set; }

    /// <summary>For a gym or the League: the type the stage is themed on (in the League, null is the Champion's room).</summary>
    public PokemonType? ArenaType { get; set; }

    /// <summary>The look of a hall with no type of its own (a room of the League, plan 01 · M9, part 2d); null for every other map.</summary>
    public HallStyle? Hall { get; set; }

    /// <summary>
    /// The column the Champion's carpet begins in, where the hall was built from another game's layout (plan 19's last
    /// notes: Kanto's, whose way on is not where Sinnoh's is); null for the original's own column, 7.
    /// </summary>
    public int? HallCarpetX { get; set; }

    /// <summary>
    /// How many Poké Balls lie on the Hall of Fame's machine (plan 02 · S14): the game sets it from the machine's own
    /// set piece as the room's script plays it (plan 09 · L12: anim halloffame), and the room's pieces draw one in
    /// each socket.
    /// </summary>
    public int MachineBalls { get; set; }

    /// <summary>Whether the balls on the Hall of Fame's machine are lit now (plan 09 · L12): the machine's own piece says, as it plays.</summary>
    public bool MachineLit { get; set; }

    /// <summary>
    /// The special places this map has that some Pokémon evolve at when they level up there: "Moss Rock",
    /// "Ice Rock", "Magnetic Field", "Stone Arch" (the names the evolutions in species.json use).
    /// </summary>
    public List<string> EvolutionSites { get; set; } = new();

    /// <summary>
    /// The stage for a battle that starts with the player on (<paramref name="x"/>, <paramref name="y"/>):
    /// rooms are indoors unless the map names its stage; outdoors water, sand, snow and cave floors under the
    /// player win over the map's own stage, which is grass if it names none.
    /// </summary>
    public BattleArena ArenaAt(int x, int y)
    {
        if (IsIndoors) return Arena ?? BattleArena.Indoors;
        var named = AreaAt(x, y)?.Arena ?? Arena;
        if (named is BattleArena.Gym or BattleArena.League) return named.Value;
        // On a high place of another region, or the lake under the Whirl Islands, on that place's own (style guide, "High places")
        if (Summit.LookOf(this) is { } high && Summit.IsAbroad(high)) return named ?? BattleArena.Summit;
        // On the sea floor a battle is fought on the sea floor's own stage whatever the seabed is (plan 21 · H5)
        if (IsUnderwater) return named ?? BattleArena.Underwater;
        // and in the Distortion World among its islands
        if (IsVoid) return named ?? BattleArena.Distortion;
        if (InBounds(x, y))
        {
            switch (GetGroundTile(x, y))
            {
                case TileType.Water: return BattleArena.Water;
                case TileType.Sand: return BattleArena.Sand;
                case TileType.Snow: return BattleArena.Snow;
                case TileType.CaveFloor: return BattleArena.Cave;
                // A city's or a town's paving, where the area's header names a city's background and its overlay no
                // stage of its own, is a street (plan 22, wave 48: Nimbasa's plaza had been a meadow)
                case TileType.Paving or TileType.Stairs when named == null && AreaAt(x, y)?.BattleBackground == "City": return BattleArena.City;
            }
        }
        return named ?? BattleArena.Grass;
    }

    /// <summary>How the houses of this town are built.</summary>
    public Architecture Architecture { get; set; } = Architecture.Timber;

    /// <summary>
    /// What kind of building covers a tile, where the map says so. Other buildings are told by where their door
    /// leads (see <see cref="MapStructures.FindBuildings"/>).
    /// </summary>
    public Dictionary<(int X, int Y), BuildingKind> BuildingKinds { get; } = new();

    /// <summary>The plates a hand-made map's heights were laid from (<see cref="MapFile.LayHeights"/>), kept so its file is written back as it was.</summary>
    public List<HeightPlate> Plates { get; } = new();

    /// <summary>The behaviours a hand-made map's file gives its tiles beyond what their look says, kept so the file is written back as it was.</summary>
    public List<MapFile.BehaviourRecord> BehaviourPatches { get; } = new();
    public int Width { get; }
    public int Height { get; }

    private readonly TileType[] groundLayer;
    private readonly TileType?[] overheadLayer;
    private readonly bool[] solidGrid;

    // ------------------------------------------------------------------ what each tile does, and how high it lies

    // A tile that has no behaviour of its own takes the one its type implies
    private const TileBehavior Implied = (TileBehavior)0xFF;
    private TileBehavior[]? behaviours;
    private float[]? heights, slopesX, slopesZ, decks;

    /// <summary>
    /// What a tile does: one of Platinum's tile behaviours. A map of the world carries the original's value for
    /// every tile; on a hand-made map a tile does what its type implies (tall grass, water, a ledge, ice) unless
    /// <see cref="SetBehaviour"/> has said otherwise. <see cref="FieldMovement"/> holds the rules.
    /// </summary>
    public TileBehavior BehaviourAt(int x, int y)
    {
        if (!InBounds(x, y)) return TileBehavior.None;
        int i = y * Width + x;
        if (behaviours != null && behaviours[i] != Implied) return behaviours[i];
        return groundLayer[i] switch
        {
            TileType.TallGrass => TileBehavior.TallGrass,
            TileType.Water => TileBehavior.Sea,
            TileType.LedgeDown => TileBehavior.LedgeSouth,
            TileType.LedgeLeft => TileBehavior.LedgeWest,
            TileType.LedgeRight => TileBehavior.LedgeEast,
            TileType.Door => TileBehavior.Door,
            TileType.Sand => TileBehavior.Sand,
            TileType.CaveFloor => TileBehavior.CaveFloor,
            TileType.Snow => TileBehavior.ShallowSnow,
            TileType.Ice => TileBehavior.Ice,
            TileType.Marsh => TileBehavior.Mud,
            TileType.Puddle => TileBehavior.Puddle,
            _ => TileBehavior.None
        };
    }

    public void SetBehaviour(int x, int y, TileBehavior behaviour)
    {
        if (!InBounds(x, y)) return;
        if (behaviours == null)
        {
            behaviours = new TileBehavior[Width * Height];
            Array.Fill(behaviours, Implied);
        }
        behaviours[y * Width + x] = behaviour;
        if (behaviour == TileBehavior.Spinner) HasSpinStops = true;
    }

    /// <summary>
    /// Whether any tile is a GBA spin's stop tile (<see cref="TileBehavior.Spinner"/>): on such a map a slide goes on
    /// over plain floor until one (<see cref="FieldMovement.Spins"/>; plan 19 · K5, part b, the Rocket Hideout).
    /// </summary>
    public bool HasSpinStops { get; private set; }

    /// <summary>
    /// Whether water is one level to a surfer here (plan 19 · K6, part b): on a map of a GBA game, whose water's elevation
    /// is "any level", a surfer goes from water to water whatever heights its banks give it (<see cref="FieldMovement.Step"/>).
    /// </summary>
    public bool WaterIsOneLevel { get; set; }

    /// <summary>True once any tile has been given a height: the map has relief to draw and to walk.</summary>
    public bool HasRelief => heights != null;

    /// <summary>
    /// The height of the map's lowlands, which the field draws at zero (Sinnoh's is one tile, in the original's
    /// numbers). Heights are walked as the map gives them; only the drawing is measured from here.
    /// </summary>
    public float GroundLevel { get; set; }

    /// <summary>A tile's rise per tile eastward and southward: zero on flat ground, something on stairs and ramps.</summary>
    public (float X, float Z) SlopeAt(int x, int y)
    {
        if (slopesX == null || !InBounds(x, y)) return (0f, 0f);
        return (slopesX[y * Width + x], slopesZ![y * Width + x]);
    }

    /// <summary>The height of the ground at the middle of a tile, in tiles (0 on a map without relief).</summary>
    public float HeightAt(int x, int y) => heights != null && InBounds(x, y) ? heights[y * Width + x] : 0f;

    /// <summary>
    /// The height of the ground at any point of a tile: flat, or on stairs and ramps the plane through the tile's
    /// middle that rises by its slopes per tile eastward and southward.
    /// </summary>
    public float HeightAt(int x, int y, float fx, float fz)
    {
        if (heights == null || !InBounds(x, y)) return 0f;
        int i = y * Width + x;
        float h = heights[i];
        if (slopesX != null) h += (fx - 0.5f) * slopesX[i] + (fz - 0.5f) * slopesZ![i];
        return h;
    }

    /// <summary>Sets a tile's ground: its height at the tile's middle and, for stairs and ramps, its rise per tile eastward and southward.</summary>
    public void SetHeight(int x, int y, float height, float slopeX = 0f, float slopeZ = 0f)
    {
        if (!InBounds(x, y)) return;
        heights ??= new float[Width * Height];
        int i = y * Width + x;
        heights[i] = height;
        if (slopeX == 0f && slopeZ == 0f && slopesX == null) return;
        slopesX ??= new float[Width * Height];
        slopesZ ??= new float[Width * Height];
        slopesX[i] = slopeX;
        slopesZ[i] = slopeZ;
    }

    /// <summary>Whether the map has any deck at all: most have none, and whoever asks about decks every frame asks this first.</summary>
    public bool HasDecks => decks != null;

    /// <summary>The height of a bridge's deck over a tile, or null where there is none. The ground runs on underneath.</summary>
    public float? DeckAt(int x, int y)
    {
        if (decks == null || !InBounds(x, y)) return null;
        float deck = decks[y * Width + x];
        return float.IsNaN(deck) ? null : deck;
    }

    public void SetDeck(int x, int y, float height)
    {
        if (!InBounds(x, y)) return;
        if (decks == null)
        {
            decks = new float[Width * Height];
            Array.Fill(decks, float.NaN);
        }
        decks[y * Width + x] = height;
    }

    /// <summary>
    /// What someone coming from a height stands on at a tile: the deck of a bridge or the ground under it,
    /// whichever is nearer to where they were, as Platinum chooses between overlapping plates.
    /// </summary>
    public (float Height, bool OnDeck) SurfaceAt(int x, int y, float from)
    {
        float ground = HeightAt(x, y);
        if (DeckAt(x, y) is { } deck && MathF.Abs(deck - from) < MathF.Abs(ground - from)) return (deck, true);
        return (ground, false);
    }

    /// <summary>
    /// The height someone coming onto a tile from a height stands at: the ground or a bridge's deck, or a floor a Gym's
    /// puzzle lays over the tile where that is what carries them (the Canalave Gym's floors; <see cref="FieldMovement.Step"/>'s rule).
    /// </summary>
    public float FootingAt(int x, int y, float from)
    {
        var (height, _) = SurfaceAt(x, y, from);
        if (Puzzle?.FloorAt(x, y, from) is { } floor && floor > height && MathF.Abs(floor - from) < MathF.Abs(height - from)) return floor;
        return height;
    }

    /// <summary>
    /// Who and what is on the map now, in the order they were put on it: a list that also keeps them by where they
    /// stand (<see cref="PeopleList"/>, plan 01 · M12), so asking who is on a tile never looks at everyone.
    /// </summary>
    public PeopleList NPCs { get; } = new();

    /// <summary>
    /// People the story keeps off the map for now: a flag hides them, or a script sent them away (plan 02 · S1).
    /// They are neither seen nor in the way, so whatever asks <see cref="NPCs"/> goes on as if they weren't there.
    /// </summary>
    public List<NPC> Absent { get; } = new();

    /// <summary>Everyone the map has, on it or off it.</summary>
    public IEnumerable<NPC> Everyone => NPCs.Concat(Absent);

    private int peopleCounted;

    /// <summary>Puts everyone where the story has them, on the map or off it, each back in their own place in the list.</summary>
    public void ApplyPresence(Func<string, bool> flagSet)
    {
        // The stretches whose weather or song lasts only while a flag is set (plan 21 · H8, part b) follow the story too
        foreach (var area in areas)
            foreach (var zone in area.Zones)
                if (zone.While != null) zone.Follow(flagSet);

        // Nothing to do is the usual case, and then the lists are left alone and nothing is made
        bool settled = true;
        foreach (var npc in NPCs)
        {
            // Someone seen only by a flag (Faraway Island's Mew in the grass, plan 21 · H12, part k)
            if (npc.SeenBy != null) npc.OutOfSight = !flagSet(npc.SeenBy);
            if (npc.Order < 0) npc.Order = peopleCounted++;
            if (settled && !npc.IsPresent(flagSet)) settled = false;
        }
        foreach (var npc in Absent)
        {
            if (npc.Order < 0) npc.Order = peopleCounted++;
            if (settled && npc.IsPresent(flagSet)) settled = false;
        }
        if (settled) return;

        var everyone = Everyone.ToList();
        everyone.Sort((a, b) => a.Order.CompareTo(b.Order));
        NPCs.Clear();
        Absent.Clear();
        foreach (var npc in everyone)
        {
            if (npc.IsPresent(flagSet)) NPCs.Add(npc);
            else Absent.Add(npc);
        }
    }

    /// <summary>
    /// Locks and unlocks the doors that wait for the story (<see cref="Warp.OpenedBy"/>): a locked door's tile stands
    /// in the way like a wall, an open one is walked into as ever. And shuts the ways the story has moved on from or
    /// has not yet come to (<see cref="Warp.Until"/>, <see cref="Warp.From"/>, plan 02 · S10), so that the other way
    /// on their tile is the one taken.
    /// </summary>
    public void ApplyDoors(Func<string, bool> flagSet)
    {
        foreach (var warp in Warps)
        {
            if (warp.OpenedBy is { } flag) SetSolid(warp.SourceX, warp.SourceY, !flagSet(flag));
            if (warp.Until != null || warp.From != null)
                warp.Shut = (warp.Until is { } until && flagSet(until)) || (warp.From is { } from && !flagSet(from));
        }
        ShutLoneWays();
        // and opens the holes a boulder has filled (plan 22 · U6, part c)
        foreach (var (tile, filled) in FilledHoles) SetSolid(tile.X, tile.Y, !flagSet(filled));
        // and lays the dark water the story lays only for a while, or the sea it was (plan 21 · H12, part e)
        foreach (var (tile, (flag, was)) in FlaggedDarkWater) SetBehaviour(tile.X, tile.Y, flagSet(flag) ? TileBehavior.DiveWater : was);
    }

    /// <summary>
    /// Tiles of sea that are dark water only while a flag is set, with the behaviour each has otherwise (plan 21 · H12, part
    /// e: an overlay's <c>darkWater</c>, the Marine Cave's ways down). The builder lays them dark; <see cref="ApplyDoors"/>
    /// follows the story.
    /// </summary>
    public Dictionary<(int X, int Y), (string Flag, TileBehavior Was)> FlaggedDarkWater { get; } = new();

    /// <summary>
    /// A way the story switches that shares its tile with no other (plan 02 · S12: the hole behind Mt. Coronet's cave
    /// painting, which is there only once the painting is broken) is a wall while it is shut, and open ground to walk
    /// into once it isn't. Where two ways share a tile, one of them is always open, and the tile stays as it is.
    /// </summary>
    public void ShutLoneWays()
    {
        foreach (var warp in Warps)
        {
            if (warp.Until == null && warp.From == null) continue;
            bool lone = !Warps.Any(other => other != warp && other.SourceX == warp.SourceX && other.SourceY == warp.SourceY);
            if (lone) SetSolid(warp.SourceX, warp.SourceY, warp.Shut);
        }
    }

    /// <summary>Forgets who a script showed or hid by itself, and the faces and gestures it gave: from here on the flags decide again.</summary>
    public void ForgetForced()
    {
        foreach (var npc in Everyone)
        {
            npc.Forced = null;
            // So is a face a script had them hold, and a gesture under way (plan 11 · C11), and a stance (C7)
            npc.StopActing();
            npc.Posed = null;
        }
    }

    /// <summary>
    /// Someone of the map by what scripts call them (<see cref="NPC.Key"/>) or, failing that, by their name, on
    /// the map or off it. A map of the world has a "clown_1" in more than one town, so a script's names mean the
    /// people of its own place: with <paramref name="place"/> (an area's key) given, nobody of another area is
    /// found, whatever they are called.
    /// </summary>
    public NPC? FindPerson(string name, string? place = null)
    {
        NPC? byName = null;
        foreach (var npc in Everyone)
        {
            if (place != null && npc.ScriptFile != null && !string.Equals(npc.ScriptFile, place, StringComparison.OrdinalIgnoreCase)) continue;
            if (string.Equals(npc.Key, name, StringComparison.OrdinalIgnoreCase)) return npc;
            if (byName == null && string.Equals(npc.Name, name, StringComparison.OrdinalIgnoreCase)) byName = npc;
        }
        return byName;
    }

    /// <summary>Tiles that start a script when stepped on (plan 02 · S1).</summary>
    public List<StepTrigger> Triggers { get; } = new();

    /// <summary>The triggers that cover a tile, in the order the map has them.</summary>
    public IEnumerable<StepTrigger> TriggersAt(int x, int y) => Triggers.Where(t => t.Covers(x, y));

    /// <summary>Signboards that run a script of their own instead of only being read, by their tile.</summary>
    public Dictionary<(int X, int Y), string> SignScripts { get; } = new();

    /// <summary>Items hidden in the ground, by their tile (plan 02).</summary>
    public Dictionary<(int X, int Y), HiddenItem> HiddenItems { get; } = new();

    /// <summary>
    /// Tiles that run a script when faced (plan 01 · M8): the original's read events that aren't signposts, such as
    /// an inscription in a cave or a pillar. The script is the place's own.
    /// </summary>
    public Dictionary<(int X, int Y), string> TileScripts { get; } = new();

    /// <summary>
    /// The tiles a field move works a puzzle of the place on (plan 21 · H12, part a; Emerald's braille: Dig, Rock Smash or
    /// Flash used where the player stands), by the tile stood on: the move and the script of the place that carries it out.
    /// </summary>
    public Dictionary<(int X, int Y), (FieldMove Move, string Script)> BrailleSpots { get; } = new();

    /// <summary>
    /// The spots a secret base is made at (plan 21 · H10: a GBA game's trees, shrubs and indents in rock), by their tile,
    /// each with its base's id (<c>Models.SecretBaseLayouts</c>): Secret Power faced at one opens the base.
    /// </summary>
    public Dictionary<(int X, int Y), int> SecretBaseSpots { get; } = new();

    /// <summary>
    /// Tiles a pushed boulder falls into (plan 02 · S12; the original's <c>sBoulderFallLocations</c>, the Distortion
    /// World's): a boulder may be pushed onto one whatever stands there (<see cref="FieldMovement.CanPush"/>), and when
    /// it comes to rest on it the tile's script runs, the boulder its subject. The script is the place's own.
    /// </summary>
    public Dictionary<(int X, int Y), string> BoulderPits { get; } = new();

    /// <summary>
    /// The tiles of a hole a pushed boulder fills (plan 22 · U6, part c: Black 2's holes in the Relic Passage, the
    /// behaviour StrengthHole), each with the flag that says it is filled: a wall until then and open ground from then
    /// on, as <see cref="ApplyDoors"/> keeps them. The hole's own tiles are pits (<see cref="BoulderPits"/>) whose
    /// script sets the flag as the boulder comes to rest.
    /// </summary>
    public Dictionary<(int X, int Y), string> FilledHoles { get; } = new();

    /// <summary>The file a place's scripts are written in: its area's key on a map of the world, the map's name otherwise.</summary>
    public string ScriptFileAt(int x, int y) => InBounds(x, y) && AreaAt(x, y) is { Key.Length: > 0 } area ? area.Key : Name;

    public List<Prop> Props { get; } = new();
    public TrackedList<Warp> Warps { get; } = new();
    public List<WildEncounterEntry> WildEncounters { get; } = new();
    public Dictionary<(int X, int Y), string> Signboards { get; } = new();

    /// <summary>Where a signboard is found in the translation files: its id in the area's file, or <c>x,y</c> on a hand-made map (plan 17 · N4).</summary>
    public Dictionary<(int X, int Y), string> SignKeys { get; } = new();

    private readonly Random rng = Core.Dice.New();

    public Map(int width, int height)
    {
        Width = width;
        Height = height;
        groundLayer = new TileType[width * height];
        overheadLayer = new TileType?[width * height];
        solidGrid = new bool[width * height];

        for (int i = 0; i < groundLayer.Length; i++)
        {
            groundLayer[i] = TileType.Grass;
        }
    }

    public bool InBounds(int x, int y) => x >= 0 && x < Width && y >= 0 && y < Height;

    public TileType GetGroundTile(int x, int y) => groundLayer[y * Width + x];

    public void SetGroundTile(int x, int y, TileType type, bool isSolid = false)
    {
        if (!InBounds(x, y)) return;
        int idx = y * Width + x;
        groundLayer[idx] = type;
        solidGrid[idx] = isSolid;
    }

    public TileType? GetOverheadTile(int x, int y) => overheadLayer[y * Width + x];

    /// <summary>Whether the tile itself blocks movement (walls, water, furniture), ignoring NPCs.</summary>
    public bool IsSolid(int x, int y) => solidGrid[y * Width + x];

    /// <summary>
    /// The first and last columns with any open tile on them, or null where every tile blocks. A cave of one chunk whose
    /// floor is a small room in the chunk's corner (the Ruins of Alph's chambers) is framed on these, not on the chunk.
    /// </summary>
    public (int Min, int Max)? OpenColumns()
    {
        int min = Width, max = -1;
        for (int y = 0; y < Height; y++)
            for (int x = 0; x < Width; x++)
                if (!solidGrid[y * Width + x]) { if (x < min) min = x; if (x > max) max = x; }
        return max < 0 ? null : (min, max);
    }

    public void SetOverheadTile(int x, int y, TileType type)
    {
        if (!InBounds(x, y)) return;
        overheadLayer[y * Width + x] = type;
    }

    // Where each obstacle stood when the map was made, to put a pushed boulder back
    private readonly Dictionary<NPC, (int X, int Y)> obstacleHomes = new();

    /// <summary>Puts an obstacle that a field move clears on a tile: an object of the map, like an item's ball (plan 02 · S2).</summary>
    public NPC AddObstacle(PropType obstacle, int x, int y)
    {
        var thing = new NPC
        {
            Name = obstacle switch { PropType.CutTree => "Tree", PropType.CrackedRock => "Rock", _ => "Boulder" },
            NpcType = NPC.TypeOf(obstacle),
            GridX = x,
            GridY = y
        };
        Add(thing);
        return thing;
    }

    /// <summary>Someone or something of the map; an obstacle has the tile it stands on kept, to be put back there (<see cref="ResetObstacles"/>).</summary>
    public void Add(NPC npc)
    {
        NPCs.Add(npc);
        if (npc.IsObstacle || npc.IsIceBlock) obstacleHomes[npc] = (npc.GridX, npc.GridY);
    }

    /// <summary>
    /// Puts every boulder (and block of ice) that was pushed back where it stood, as the original's objects are when their map is
    /// loaded again: the game does it when the player comes to another place.
    /// </summary>
    /// <param name="player">Where the player stands: a boulder whose own tile they have stepped onto stays where it was
    /// pushed, as does one whose tile someone else stands on. The step into another area that sends the boulders home
    /// can end on such a tile, a step past the area's border, and the boulder came down on the player
    /// (docs/bug-hunt-2026-12-05.md, 2.11).</param>
    public void ResetObstacles((int X, int Y)? player = null)
    {
        foreach (var (thing, (x, y)) in obstacleHomes)
        {
            if ((thing.GridX, thing.GridY) != (x, y)
                && ((x, y) == player || NPCs.At(x, y) is { } there && there != thing && !obstacleHomes.ContainsKey(there))) continue;
            (thing.GridX, thing.GridY) = (x, y);
            thing.StepOffsetX = thing.StepOffsetY = 0f;
        }
    }

    /// <summary>
    /// The boulders and blocks of ice that stand somewhere else than they first did, four numbers each (where it first stood,
    /// where it stands): what a save keeps of them, as the original's keeps its map's objects. Null while none does.
    /// </summary>
    public List<int>? PushedObstacles()
    {
        List<int>? pushed = null;
        foreach (var (thing, (x, y)) in obstacleHomes)
            if ((thing.GridX, thing.GridY) != (x, y)) (pushed ??= new List<int>()).AddRange(new[] { x, y, thing.GridX, thing.GridY });
        return pushed;
    }

    /// <summary>Puts what <see cref="PushedObstacles"/> told back where it had been pushed.</summary>
    public void PushObstaclesBack(IReadOnlyList<int> pushed)
    {
        for (int i = 0; i + 3 < pushed.Count; i += 4)
            foreach (var (thing, home) in obstacleHomes)
                if (home == (pushed[i], pushed[i + 1])) (thing.GridX, thing.GridY) = (pushed[i + 2], pushed[i + 3]);
    }

    /// <summary>Places furniture or decoration; furniture makes the tiles it covers solid.</summary>
    public Prop AddProp(PropType type, int x, int y, int width = 1, int depth = 1)
    {
        var prop = new Prop { Type = type, X = x, Y = y, Width = width, Depth = depth };
        Props.Add(prop);
        if (prop.IsSolid)
        {
            for (int ty = y; ty < y + depth; ty++)
                for (int tx = x; tx < x + width; tx++)
                    SetSolid(tx, ty, true);
        }
        return prop;
    }

    /// <summary>A counter or a table one talks across: a room's own, or a tile of the world that the original marks as one (Amity Square's gates).</summary>
    public bool IsCounter(int x, int y) => Props.Any(p => p.IsCounter && p.Covers(x, y)) || (behaviours != null && BehaviourAt(x, y) == TileBehavior.Counter);

    /// <summary>The piece of furniture that gives a stance on a tile (a seat or a bed, plan 11 · C7), or null for none.</summary>
    public Prop? SeatAt(int x, int y) => Props.FirstOrDefault(p => Seats.StanceOn(p.Type) != null && p.Covers(x, y));

    /// <summary>The seat or bed under someone, looked for again only once they have moved (the props of a map are many).</summary>
    public Prop? SeatUnder(NPC npc)
    {
        if (npc.SeatLookup is { } last && last.X == npc.GridX && last.Y == npc.GridY) return last.Seat;
        var seat = SeatAt(npc.GridX, npc.GridY);
        npc.SeatLookup = (npc.GridX, npc.GridY, seat);
        return seat;
    }

    /// <summary>
    /// How someone is set (plan 11 · C7; style guide, "Characters", "Stances"): as a script posed them, else as their
    /// file gives, else as the furniture under them seats or lays them, else standing. Someone in the middle of a step
    /// stands, whatever they step over.
    /// </summary>
    public Stance StanceOf(NPC npc)
    {
        if (npc.Posed is { } posed) return posed;
        if (npc.Stance is { } given) return given;
        // Someone on open deep water swims (plan 11 · C8), stepping or not
        if (Seats.SwimsAt(this, npc)) return Stance.Swim;
        if (npc.StepOffsetX != 0f || npc.StepOffsetY != 0f) return Stance.Stand;
        return SeatUnder(npc) is { } seat ? Seats.StanceOn(seat.Type) ?? Stance.Stand : Stance.Stand;
    }

    // ------------------------------------------------------------------ places the story reveals (plan 01 · M8)

    /// <summary>
    /// A part of the region the original leaves out until the story reveals it: the Spring Path, whose chunks
    /// are forest (<c>MapMatrix_RevealSpringPath</c>) until a variable holds the original's number for it. The map
    /// is built with the place in it and keeps a copy of everything that stands there; hiding it makes its tiles
    /// forest, of no area, with nothing on them, and revealing it puts the copy back.
    /// </summary>
    public sealed class HiddenPlace
    {
        public string Var { get; init; } = "";
        public int Value { get; init; }

        /// <summary>The tiles it covers: whole chunks.</summary>
        public int X { get; init; }
        public int Y { get; init; }
        public int Width { get; init; }
        public int Height { get; init; }

        /// <summary>Whether the map shows forest there now.</summary>
        public bool Hidden { get; internal set; }

        internal TileType[] Ground = Array.Empty<TileType>();
        internal TileType?[] Overhead = Array.Empty<TileType?>();
        internal bool[] Solid = Array.Empty<bool>();
        internal TileBehavior[]? Behaviours;
        internal float[]? Heights, SlopesX, SlopesZ, Decks;
        internal MapArea?[] AreaCells = Array.Empty<MapArea?>();
        internal MapArea?[]? TileAreas;
        internal List<Warp> Warps = new();
        internal List<Prop> Props = new();
        internal List<NPC> People = new();
        internal List<StepTrigger> Triggers = new();
        internal List<KeyValuePair<(int X, int Y), string>> Signboards = new(), SignScripts = new(), TileScripts = new();
        internal List<KeyValuePair<(int X, int Y), HiddenItem>> HiddenItems = new();

        public bool Covers(int x, int y) => x >= X && y >= Y && x < X + Width && y < Y + Height;
    }

    public List<HiddenPlace> HiddenPlaces { get; } = new();

    /// <summary>Keeps a copy of the chunks given (in chunks, from their top left one) as a place the story reveals; shown until <see cref="ApplyHiddenPlaces"/> hides it.</summary>
    public HiddenPlace AddHiddenPlace(string variable, int value, int chunkX, int chunkY, int chunksWide, int chunksHigh)
    {
        int x0 = chunkX * ChunkTiles, y0 = chunkY * ChunkTiles;
        int w = Math.Min(chunksWide * ChunkTiles, Width - x0), h = Math.Min(chunksHigh * ChunkTiles, Height - y0);
        var place = new HiddenPlace { Var = variable, Value = value, X = x0, Y = y0, Width = w, Height = h };
        T[] Copy<T>(T[] all)
        {
            var part = new T[w * h];
            for (int y = 0; y < h; y++) Array.Copy(all, (y0 + y) * Width + x0, part, y * w, w);
            return part;
        }
        place.Ground = Copy(groundLayer);
        place.Overhead = Copy(overheadLayer);
        place.Solid = Copy(solidGrid);
        place.Behaviours = behaviours != null ? Copy(behaviours) : null;
        place.Heights = heights != null ? Copy(heights) : null;
        place.SlopesX = slopesX != null ? Copy(slopesX) : null;
        place.SlopesZ = slopesZ != null ? Copy(slopesZ) : null;
        place.Decks = decks != null ? Copy(decks) : null;
        place.TileAreas = tileAreas != null ? Copy(tileAreas) : null;
        place.AreaCells = new MapArea?[chunksWide * chunksHigh];
        for (int cy = 0; cy < chunksHigh; cy++)
            for (int cx = 0; cx < chunksWide; cx++)
                place.AreaCells[cy * chunksWide + cx] = areaGrid?[(chunkY + cy) * ChunkColumns + chunkX + cx];
        place.Warps.AddRange(Warps.Where(wp => place.Covers(wp.SourceX, wp.SourceY)));
        place.Props.AddRange(Props.Where(pr => place.Covers(pr.X, pr.Y)));
        place.People.AddRange(Everyone.Where(n => place.Covers(n.GridX, n.GridY)));
        place.Triggers.AddRange(Triggers.Where(t => place.Covers(t.X, t.Y)));
        place.Signboards.AddRange(Signboards.Where(kv => place.Covers(kv.Key.X, kv.Key.Y)));
        place.SignScripts.AddRange(SignScripts.Where(kv => place.Covers(kv.Key.X, kv.Key.Y)));
        place.TileScripts.AddRange(TileScripts.Where(kv => place.Covers(kv.Key.X, kv.Key.Y)));
        place.HiddenItems.AddRange(HiddenItems.Where(kv => place.Covers(kv.Key.X, kv.Key.Y)));
        HiddenPlaces.Add(place);
        return place;
    }

    /// <summary>
    /// Hides or reveals each of the map's hidden places as the story's variables say. Returns the places whose
    /// ground changed, so whatever was drawn of them can be made again.
    /// </summary>
    public List<HiddenPlace> ApplyHiddenPlaces(Func<string, int> variable)
    {
        var changed = new List<HiddenPlace>();
        foreach (var place in HiddenPlaces)
        {
            bool hide = variable(place.Var) != place.Value;
            if (hide == place.Hidden) continue;
            if (hide) Hide(place); else Reveal(place);
            place.Hidden = hide;
            BuildingCache = null;
            changed.Add(place);
        }
        return changed;
    }

    private void Hide(HiddenPlace place)
    {
        for (int y = place.Y; y < place.Y + place.Height; y++)
            for (int x = place.X; x < place.X + place.Width; x++)
            {
                int i = y * Width + x;
                groundLayer[i] = IsCave ? TileType.CaveWall : IsVoid ? TileType.Void : TileType.Tree;
                overheadLayer[i] = null;
                solidGrid[i] = true;
                if (behaviours != null) behaviours[i] = Implied;
                if (heights != null) heights[i] = GroundLevel;
                if (slopesX != null) slopesX[i] = slopesZ![i] = 0f;
                if (decks != null) decks[i] = float.NaN;
            }
        int columns = place.Width / ChunkTiles, rows = place.Height / ChunkTiles;
        if (areaGrid != null)
            for (int cy = 0; cy < rows; cy++)
                for (int cx = 0; cx < columns; cx++)
                    areaGrid[(place.Y / ChunkTiles + cy) * ChunkColumns + place.X / ChunkTiles + cx] = null;
        if (tileAreas != null)
            for (int y = place.Y; y < place.Y + place.Height; y++)
                for (int x = place.X; x < place.X + place.Width; x++) tileAreas[y * Width + x] = null;
        Warps.RemoveAll(place.Warps.Contains);
        // under the list's lock: a chunk may be baking on a worker meanwhile (OutdoorProps.Add takes a copy under it)
        lock (Props) Props.RemoveAll(place.Props.Contains);
        NPCs.RemoveAll(place.People.Contains);
        Absent.RemoveAll(place.People.Contains);
        Triggers.RemoveAll(place.Triggers.Contains);
        foreach (var kv in place.Signboards) Signboards.Remove(kv.Key);
        foreach (var kv in place.SignScripts) SignScripts.Remove(kv.Key);
        foreach (var kv in place.TileScripts) TileScripts.Remove(kv.Key);
        foreach (var kv in place.HiddenItems) HiddenItems.Remove(kv.Key);
    }

    private void Reveal(HiddenPlace place)
    {
        int w = place.Width;
        void Put<T>(T[] part, T[] all)
        {
            for (int y = 0; y < place.Height; y++) Array.Copy(part, y * w, all, (place.Y + y) * Width + place.X, w);
        }
        Put(place.Ground, groundLayer);
        Put(place.Overhead, overheadLayer);
        Put(place.Solid, solidGrid);
        if (place.Behaviours != null && behaviours != null) Put(place.Behaviours, behaviours);
        if (place.Heights != null && heights != null) Put(place.Heights, heights);
        if (place.SlopesX != null && slopesX != null) { Put(place.SlopesX, slopesX); Put(place.SlopesZ!, slopesZ!); }
        if (place.Decks != null && decks != null) Put(place.Decks, decks);
        int columns = place.Width / ChunkTiles, rows = place.Height / ChunkTiles;
        if (areaGrid != null)
            for (int cy = 0; cy < rows; cy++)
                for (int cx = 0; cx < columns; cx++)
                    areaGrid[(place.Y / ChunkTiles + cy) * ChunkColumns + place.X / ChunkTiles + cx] = place.AreaCells[cy * columns + cx];
        if (place.TileAreas != null && tileAreas != null) Put(place.TileAreas, tileAreas);
        Warps.AddRange(place.Warps);
        lock (Props) Props.AddRange(place.Props);
        // Whoever the flags hide goes back among the absent at the next presence check
        NPCs.AddRange(place.People);
        Triggers.AddRange(place.Triggers);
        foreach (var kv in place.Signboards) Signboards[kv.Key] = kv.Value;
        foreach (var kv in place.SignScripts) SignScripts[kv.Key] = kv.Value;
        foreach (var kv in place.TileScripts) TileScripts[kv.Key] = kv.Value;
        foreach (var kv in place.HiddenItems) HiddenItems[kv.Key] = kv.Value;
    }

    // ------------------------------------------------------------------ chunks the story swaps (plan 01 · M10, part b)

    /// <summary>
    /// Chunks of the map that are others once the story reveals a place: the original writes four other chunks into
    /// Route 224's cells of the matrix (<c>MapMatrix_RevealSeabreakPath</c>) once a variable holds its number for the
    /// Seabreak Path, and the way onto the path lies across the sea from then on. The map keeps both grounds of each
    /// cell, as it was built and as it is after the swap (<see cref="AddSwappedPlace"/>), and
    /// <see cref="ApplySwappedPlaces"/> lays down the one the story is at. The areas, and whoever and whatever the
    /// areas' files stand there, are the same either way, as in the original, whose events know nothing of chunks.
    /// </summary>
    public sealed class SwappedPlace
    {
        public string Var { get; init; } = "";
        public int Value { get; init; }

        /// <summary>A flag in place of the variable (plan 19 · K6, part b): swapped while it is set.</summary>
        public string? Flag { get; init; }

        /// <summary>
        /// A season in place of the story (plan 22 · U4: Unova's chunks of summer, autumn and winter): the cells lie in
        /// the season's chunks while the field is in it (<see cref="ApplySeason"/>), and the story never moves them.
        /// </summary>
        public Core.Season? Season { get; init; }

        /// <summary>The cells swapped, by chunk column and row.</summary>
        public IReadOnlyList<(int X, int Y)> Cells { get; init; } = Array.Empty<(int, int)>();

        /// <summary>Whether the map shows the swapped chunks now.</summary>
        public bool Swapped { get; internal set; }

        internal ChunkGround[] Before = Array.Empty<ChunkGround>(), After = Array.Empty<ChunkGround>();

        public bool Covers(int x, int y) => Cells.Contains((x / ChunkTiles, y / ChunkTiles));
    }

    /// <summary>
    /// Whether a tile the map's own ground blocks is open ground once a swap of the story's is laid (plan 21 · H12, part c:
    /// Steven's cave's mouth, which Meteor Falls' first room opens only after the Hall of Fame): a way out onto it lands
    /// there only when the swap is made, as the original's way does.
    /// </summary>
    public bool OpenOnceSwapped(int x, int y)
    {
        foreach (var place in SwappedPlaces)
        {
            if (place.Season != null) continue;
            for (int i = 0; i < place.Cells.Count; i++)
            {
                var (cx, cy) = place.Cells[i];
                if (x / ChunkTiles != cx || y / ChunkTiles != cy) continue;
                int x0 = cx * ChunkTiles, y0 = cy * ChunkTiles, w = Math.Min(ChunkTiles, Width - x0);
                if (!place.After[i].Solid[(y - y0) * w + x - x0]) return true;
            }
        }
        return false;
    }

    /// <summary>The ground of one chunk and what stands on it by the world's models: what a swap changes.</summary>
    internal sealed class ChunkGround
    {
        public TileType[] Ground = Array.Empty<TileType>();
        public TileType?[] Overhead = Array.Empty<TileType?>();
        public bool[] Solid = Array.Empty<bool>();
        public TileBehavior[]? Behaviours;
        public float[]? Heights, SlopesX, SlopesZ, Decks;
        public List<Prop> Props = new();
    }

    public List<SwappedPlace> SwappedPlaces { get; } = new();

    private ChunkGround CopyChunk(int chunkX, int chunkY)
    {
        int x0 = chunkX * ChunkTiles, y0 = chunkY * ChunkTiles;
        int w = Math.Min(ChunkTiles, Width - x0), h = Math.Min(ChunkTiles, Height - y0);
        T[] Copy<T>(T[] all)
        {
            var part = new T[w * h];
            for (int y = 0; y < h; y++) Array.Copy(all, (y0 + y) * Width + x0, part, y * w, w);
            return part;
        }
        return new ChunkGround
        {
            Ground = Copy(groundLayer), Overhead = Copy(overheadLayer), Solid = Copy(solidGrid),
            Behaviours = behaviours != null ? Copy(behaviours) : null,
            Heights = heights != null ? Copy(heights) : null,
            SlopesX = slopesX != null ? Copy(slopesX) : null,
            SlopesZ = slopesZ != null ? Copy(slopesZ) : null,
            Decks = decks != null ? Copy(decks) : null,
            Props = Props.Where(p => p.X >= x0 && p.Y >= y0 && p.X < x0 + w && p.Y < y0 + h).ToList()
        };
    }

    private void PutChunk(int chunkX, int chunkY, ChunkGround from)
    {
        int x0 = chunkX * ChunkTiles, y0 = chunkY * ChunkTiles;
        int w = Math.Min(ChunkTiles, Width - x0), h = Math.Min(ChunkTiles, Height - y0);
        void Put<T>(T[]? part, T[]? all)
        {
            if (part == null || all == null) return;
            for (int y = 0; y < h; y++) Array.Copy(part, y * w, all, (y0 + y) * Width + x0, w);
        }
        Put(from.Ground, groundLayer);
        Put(from.Overhead, overheadLayer);
        Put(from.Solid, solidGrid);
        Put(from.Behaviours, behaviours);
        Put(from.Heights, heights);
        Put(from.SlopesX, slopesX);
        Put(from.SlopesZ, slopesZ);
        Put(from.Decks, decks);
        lock (Props)
        {
            Props.RemoveAll(p => p.X >= x0 && p.Y >= y0 && p.X < x0 + w && p.Y < y0 + h);
            Props.AddRange(from.Props);
        }
    }

    /// <summary>
    /// Keeps both grounds of the cells given: this map's own, as it was built, and those of <paramref name="swapped"/>,
    /// the same map built with the swap's chunks in those cells (<see cref="Data.WorldMapBuilder.BuildSwapped"/>). The
    /// map goes on showing its own until <see cref="ApplySwappedPlaces"/> lays the others down. A building of the
    /// world's models isn't swapped: a swap of chunks one stands on is refused.
    /// </summary>
    public SwappedPlace AddSwappedPlace(string variable, int value, IEnumerable<(int X, int Y)> cells, Map swapped, string? flag = null)
    {
        if (swapped.Width != Width || swapped.Height != Height) throw new ArgumentException("The swapped map is not this map's size.", nameof(swapped));
        var place = new SwappedPlace { Var = variable, Value = value, Flag = flag, Cells = cells.ToList() };
        // A building of the world's models isn't swapped, so the swap may lie on one only where the same one stands in both (plan 22 ·
        // U8: Opelucid City's ice changes the ground round its buildings and not the buildings)
        List<(int, int, int, int, string, BuildingKind)> BuiltAt(Map on, int cx, int cy) => (on.PlacedBuildings ?? new())
            .Where(bd => bd.X0 / ChunkTiles <= cx && bd.X1 / ChunkTiles >= cx && bd.Y0 / ChunkTiles <= cy && bd.Y1 / ChunkTiles >= cy)
            .Select(bd => (bd.X0, bd.Y0, bd.X1, bd.Y1, bd.Model, bd.Kind)).OrderBy(bd => bd).ToList();
        foreach (var c in place.Cells)
            if (!BuiltAt(this, c.X, c.Y).SequenceEqual(BuiltAt(swapped, c.X, c.Y)))
                throw new InvalidOperationException($"{Name}: a building stands on chunks that {variable} swaps, which a swap doesn't carry.");
        place.Before = place.Cells.Select(c => CopyChunk(c.X, c.Y)).ToArray();
        place.After = place.Cells.Select(c => swapped.CopyChunk(c.X, c.Y)).ToArray();
        SwappedPlaces.Add(place);
        return place;
    }

    /// <summary>
    /// Lays down, for each of the map's swapped places, the chunks the story's variables say are there. Returns the
    /// places whose ground changed, so whatever was drawn of them can be made again.
    /// </summary>
    public List<SwappedPlace> ApplySwappedPlaces(Func<string, int> variable, Func<string, bool>? flag = null)
    {
        var changed = new List<SwappedPlace>();
        // Every place that goes back is put back before any is laid, so two swaps of one cell that take turns (plan 21 ·
        // H12, part d: New Mauville's blue barriers and its green ones) never leave the one going over the one coming
        for (int pass = 0; pass < 2; pass++)
            foreach (var place in SwappedPlaces)
            {
                // A season's chunks are the season's to lay (plan 22 · U4), never the story's
                if (place.Season != null) continue;
                bool swap = place.Flag != null ? flag?.Invoke(place.Flag) == true : variable(place.Var) == place.Value;
                if (swap == place.Swapped || swap != (pass == 1)) continue;
                for (int i = 0; i < place.Cells.Count; i++)
                    PutChunk(place.Cells[i].X, place.Cells[i].Y, swap ? place.After[i] : place.Before[i]);
                place.Swapped = swap;
                BuildingCache = null;
                changed.Add(place);
            }
        return changed;
    }

    /// <summary>
    /// Keeps a season's ground of the cells given beside the map's own, which is spring's (plan 22 · U4; Black 2's
    /// chunks named by season, <see cref="Data.WorldMatrixFile.Seasons"/>): <paramref name="swapped"/> is the map built
    /// with the season's chunks in those cells. A cell whose buildings of the world's models differ between the two is
    /// left as it is, since a swap doesn't carry a building; one whose buildings are the same changes its ground alone.
    /// Null when no cell is left.
    /// </summary>
    public SwappedPlace? AddSeasonalPlace(Core.Season season, IEnumerable<(int X, int Y)> cells, Map swapped)
    {
        if (swapped.Width != Width || swapped.Height != Height) throw new ArgumentException("The season's map is not this map's size.", nameof(swapped));
        // The buildings that reach into a cell, by where they stand and what they are
        List<(int, int, int, int, string, BuildingKind)> Built(Map on, (int X, int Y) c) => (on.PlacedBuildings ?? new())
            .Where(b => b.X0 / ChunkTiles <= c.X && b.X1 / ChunkTiles >= c.X && b.Y0 / ChunkTiles <= c.Y && b.Y1 / ChunkTiles >= c.Y)
            .Select(b => (b.X0, b.Y0, b.X1, b.Y1, b.Model, b.Kind)).OrderBy(b => b).ToList();
        // A cell whose buildings are the same in both is only ground that changes (Route 20's ranch gate stands in autumn too)
        var kept = cells.Where(c => Built(this, c).SequenceEqual(Built(swapped, c))).ToList();
        if (kept.Count == 0) return null;
        var place = new SwappedPlace { Var = "", Season = season, Cells = kept };
        place.Before = kept.Select(c => CopyChunk(c.X, c.Y)).ToArray();
        place.After = kept.Select(c => swapped.CopyChunk(c.X, c.Y)).ToArray();
        SwappedPlaces.Add(place);
        return place;
    }

    /// <summary>
    /// Lays down a season's chunks where the map has any, and spring's everywhere it had another season's (plan 22 ·
    /// U4): spring and null are the map's own. Returns the places whose ground changed. Every season is put back before
    /// the one asked for is laid, so two seasons that change one cell never leave a mix of both.
    /// </summary>
    public List<SwappedPlace> ApplySeason(Core.Season? season)
    {
        var changed = new List<SwappedPlace>();
        foreach (var place in SwappedPlaces)
        {
            if (place.Season == null || !place.Swapped || place.Season == season) continue;
            for (int i = 0; i < place.Cells.Count; i++) PutChunk(place.Cells[i].X, place.Cells[i].Y, place.Before[i]);
            place.Swapped = false;
            changed.Add(place);
        }
        foreach (var place in SwappedPlaces)
        {
            if (place.Season == null || place.Swapped || place.Season != season) continue;
            for (int i = 0; i < place.Cells.Count; i++) PutChunk(place.Cells[i].X, place.Cells[i].Y, place.After[i]);
            place.Swapped = true;
            changed.Add(place);
        }
        if (changed.Count > 0) BuildingCache = null;
        return changed;
    }

    /// <summary>The season whose chunks the map shows now (plan 22 · U4); null where it shows its own, spring's.</summary>
    public Core.Season? SeasonLaid => SwappedPlaces.FirstOrDefault(p => p.Season != null && p.Swapped)?.Season;

    public void SetSolid(int x, int y, bool isSolid)
    {
        if (InBounds(x, y))
        {
            solidGrid[y * Width + x] = isSolid;
        }
    }

    /// <summary>
    /// Whether someone on foot can stand on a tile: it isn't blocked, nobody is on it, and it is neither a ledge
    /// nor water deep enough to need Surf. Whether a step onto it can be taken from a given place and height is
    /// <see cref="FieldMovement.Step"/>'s to say.
    /// </summary>
    public bool IsWalkable(int x, int y)
    {
        if (!InBounds(x, y)) return false;
        int idx = y * Width + x;

        if (solidGrid[idx]) return false;

        if (NPCs.At(x, y) != null) return false;

        var behaviour = BehaviourAt(x, y);
        if (FieldMovement.LedgeDirection(behaviour) != null) return false;
        if (TileBehaviors.IsSurfable(behaviour) && DeckAt(x, y) == null) return false;

        return true;
    }

    /// <summary>A ledge that is hopped over, whichever way it faces.</summary>
    public bool IsLedge(int x, int y) => FieldMovement.LedgeDirection(BehaviourAt(x, y)) != null;

    public bool IsTallGrass(int x, int y) => BehaviourAt(x, y) is TileBehavior.TallGrass or TileBehavior.VeryTallGrass or TileBehavior.DarkGrass or TileBehavior.VeryTallDarkGrass;

    /// <summary>Black 2's dark grass (plan 22 · U4), where the area's own table of it is met and two may come at once.</summary>
    public bool IsDarkGrass(int x, int y) => BehaviourAt(x, y) is TileBehavior.DarkGrass or TileBehavior.VeryTallDarkGrass;

    /// <summary>
    /// The chance in a hundred that a Pokémon met in dark grass comes with a second (plan 22 · U4). Our own number until
    /// a session reads Black 2's from the decompilation's field code (<c>docs/mechanics/rulings.md</c>, "Seasons in Unova").
    /// </summary>
    public const int DarkGrassPairChance = 10;

    /// <summary>
    /// Whether a Pokémon just met at a tile comes with a second as dark grass's do (plan 22 · U4): only on dark grass of
    /// an area with a table of it, and only to a player with two able to fight. Nothing is drawn anywhere else, so no
    /// other place's chance moves.
    /// </summary>
    public static bool DarkGrassPairs(Map map, int x, int y, int ableToFight, Random rng) =>
        ableToFight >= 2 && map.IsDarkGrass(x, y) && map.AreaAt(x, y) is { } area
        && (area.DarkGrassEncounters.Count > 0 || area.SeasonTables.Values.Any(t => t.DarkGrass.Count > 0))
        && rng.Next(100) < DarkGrassPairChance;

    /// <summary>Water deep enough to need Surf.</summary>
    public bool IsDeepWater(int x, int y) => TileBehaviors.IsSurfable(BehaviourAt(x, y));

    /// <summary>
    /// The way a tile leads now, found by the tile's own list (plan 01 · M12). Where the story keeps more than two ways
    /// on one tile (plan 02 · S15, part c: Mt. Coronet's way out onto its summit, which is Spear Pillar as it stands,
    /// the torn pillar, Dialga's or Palkia's), a way that is there from a flag takes the tile from one that is only
    /// there until another: the original moves the one warp it has decided on onto the tile and the rest away.
    /// </summary>
    public Warp? GetWarpAt(int x, int y)
    {
        if (!WarpsByTile().TryGetValue((x, y), out var here)) return null;
        Warp? found = null;
        foreach (var warp in here)
        {
            if (warp.Shut) continue;
            if (warp.From != null) return warp;
            found ??= warp;
        }
        return found;
    }

    /// <summary>
    /// Every way a tile leads at some point of the story, shut or not: two warps share a tile where the place behind
    /// it changes with the story (<see cref="Warp.Until"/>, <see cref="Warp.From"/>).
    /// </summary>
    public IEnumerable<Warp> WarpsAt(int x, int y) => WarpsByTile().TryGetValue((x, y), out var here) ? here : Array.Empty<Warp>();

    // The warps by the tile they are on, in the list's order (plan 01 · M12): made the first time a tile is asked
    // about and again whenever the list has changed or a warp has been moved, which is as the map is built and when
    // the story reveals a place. It is made whole and then put in its place, so a chunk being prepared on another
    // thread reads the old one or the new, never half of either.
    private Dictionary<(int X, int Y), Warp[]>? warpsByTile;
    private (int Version, int Moves) warpsStamp = (-1, -1);

    private Dictionary<(int X, int Y), Warp[]> WarpsByTile()
    {
        var stamp = (Warps.Version, Warp.Moves);
        var index = warpsByTile;
        if (index != null && warpsStamp == stamp) return index;

        var lists = new Dictionary<(int X, int Y), List<Warp>>();
        foreach (var warp in Warps)
        {
            if (!lists.TryGetValue((warp.SourceX, warp.SourceY), out var here)) lists[(warp.SourceX, warp.SourceY)] = here = new List<Warp>(1);
            here.Add(warp);
        }
        index = new Dictionary<(int X, int Y), Warp[]>(lists.Count);
        foreach (var (tile, here) in lists) index[tile] = here.ToArray();
        warpsStamp = stamp;
        return warpsByTile = index;
    }

    public string? GetSignboardAt(int x, int y)
    {
        return Signboards.TryGetValue((x, y), out var text) ? text : null;
    }

    public NPC? GetNpcAt(int x, int y) => NPCs.At(x, y);

    /// <summary>
    /// Someone walking behind the player (plan 02 · S6, <see cref="Overworld.Follower"/>): spoken to like anyone, but
    /// never in the player's way, so walking back into them swaps the two round.
    /// </summary>
    public NPC? Follower { get; set; }

    /// <summary>
    /// Whoever stands on a tile at about a height: someone on a bridge's deck is not in the way of anyone on the
    /// ground under it, nor the other way round.
    /// </summary>
    public NPC? NpcIn(int x, int y, float height) =>
        NPCs.At(x, y, (Map: this, Height: height), static (n, at) => MathF.Abs((n.Level ?? at.Map.HeightAt(n.GridX, n.GridY)) - at.Height) < FieldMovement.StepLimit);

    /// <summary>
    /// Wild tables laid over the areas' own (plan 13 · V15: Remix's in a Remix run, which the engine sets on every map
    /// as such a game starts, loads and arrives somewhere); null, the default, keeps every area's own. Asked first by
    /// <see cref="WildAt"/> and <see cref="Fish"/>, so the grass, the water, the rods, Sweet Scent and the Great Marsh all
    /// read it. A table of its own is met as it is written: no time of day, swarm, radar or slot of the National Pokédex
    /// is laid into it, those being the area's own table's (docs/mechanics/rulings.md, "Remix").
    /// </summary>
    public IWildTables? Tables { get; set; }

    /// <summary>Platinum's rate for a small map's own wild Pokémon (see <see cref="EncounterSteps"/>).</summary>
    public int EncounterRate { get; set; } = 30;

    /// <summary>
    /// The wild Pokémon that live at a tile, on its land or in its water, with the place's rate for them: its
    /// area's on a map of the world, the map's own otherwise (a small map has no water table). At a moment
    /// (<see cref="EncounterMoment"/>) the grass's slots are the moment's: the time of day's, a swarm's, the Trophy
    /// Garden's and the Great Marsh's species in their places (plan 06 · R13, <see cref="EncounterSlots"/>).
    /// </summary>
    public (IReadOnlyList<WildEncounterEntry> Table, int Rate) WildAt(int x, int y, bool water = false, EncounterMoment? moment = null)
    {
        if (AreaAt(x, y) is { } area)
        {
            // The season's tables where the area has them, and on dark grass its own (plan 22 · U4); every other place
            // is met from its own, as ever
            var tables = area.TablesFor(moment?.Season);
            // Tables laid over the area's own (plan 13 · V15, Remix): met as written, at the area's own rate
            if (Tables is { } over && (water ? over.Water(area.Key) : over.Land(area.Key)) is { } laid)
                return (laid, water ? tables.WaterRate : tables.LandRate);
            if (water) return (EncounterSlots.Surf(area, tables.Water, moment), tables.WaterRate);
            bool dark = tables.DarkGrass.Count > 0 && IsDarkGrass(x, y);
            var land = dark ? tables.DarkGrass : tables.Land;
            // A place with several tables for its grass meets the one the story's variable names (plan 21 · H12, part k)
            if (!dark && moment?.LandSet is int set && set > 0 && set <= area.LandSets.Count) land = area.LandSets[set - 1];
            return (moment == null ? land : EncounterSlots.Grass(area, moment, land), dark ? tables.DarkGrassRate : tables.LandRate);
        }
        if (water) return (Array.Empty<WildEncounterEntry>(), 0);
        // Unova's reserve (plan 38 · EX9) is a map of ours with grounds of its own, each with the slots its objects open
        return Name == Models.UnovaReserve.ZoneMap ? (Models.UnovaReserve.Table(x, y, moment), EncounterRate) : (WildEncounters, EncounterRate);
    }

    /// <summary>
    /// What bites a rod cast into the water at a tile (plan 02 · S2): the rod's rate decides whether anything does
    /// (<c>WildEncounters_TryFishingEncounter</c>), then one of its five slots by weight, as for the water, with the
    /// lead's ability having its say (Keen Eye and Intimidate, but never a Repel). On one of the day's Feebas tiles
    /// every slot is Feebas, one time in two (plan 06 · R13, <see cref="Feebas"/>). Null when nothing will bite; a
    /// small map's water has nothing in it.
    /// </summary>
    public WildEncounterEntry? Fish(int x, int y, FishingRod rod, WildLead? lead = null, EncounterMoment? moment = null)
    {
        if (AreaAt(x, y) is not { } area) return null;
        IReadOnlyList<WildEncounterEntry> table = area.RodEncounters[(int)rod];
        int rate = area.RodRates[(int)rod];
        // The Super Rod's of the season, where the area's change with it (plan 22 · U4)
        if (rod == FishingRod.Super && moment?.Season is { } season && area.SeasonTables.TryGetValue(season, out var tables))
            (table, rate) = (tables.SuperRod, tables.SuperRodRate);
        // A rod cast into a ripple (plan 38 · EX11) always bites with the area's rippling rod table
        if (moment?.SpecialDay is uint special && area.RipplingRodEncounters.Count > 0
            && UnovaSpecialGrass.KindAt(this, x, y, special, true) == SpecialKind.Rippling)
        {
            // The data's rate is 1 everywhere (a flag, not a chance): a ripple always has its fish, as a shaking patch its Pokémon
            return WildEncounterRules.Meet(area.RipplingRodEncounters, water: true, lead is { } ripple ? ripple with { RepelLevel = null } : null, rng);
        }
        // A rod's table laid over the area's own (plan 13 · V15, Remix): met as written, at the area's own rate
        if (Tables?.Rod(area.Key, rod) is { } laid)
        {
            if (laid.Count == 0 || rate <= 0 || rng.Next(100) >= rate) return null;
            return WildEncounterRules.Meet(laid, water: true, lead is { } own ? own with { RepelLevel = null } : null, rng);
        }
        if (table.Count == 0 || rate <= 0 || rng.Next(100) >= rate) return null;
        if (rod == FishingRod.Super) table = EncounterSlots.SuperRod(area, table, moment);
        table = EncounterSlots.Rod(area, rod, table, moment);
        var feebas = SpecialEncounterTables.Sinnoh.Feebas;
        if (moment?.State is { } state && feebas.Area == area.Key
            && Feebas.Bites(SpecialEncounterTables.FeebasTiles, state.DailyNumber, x, y, rng))
            table = Overworld.Feebas.Table(feebas.Species, table);
        // Route 119's Feebas, Hoenn's own (plan 38 · EX4): six tiles of its water a day, one cast in two onto one
        else if (moment?.State is { } hoennState && area.Key == HoennFeebas.Area
            && RegionDatabase.RegionOfMap(Name)?.Id == RegionDatabase.Hoenn
            && HoennFeebas.Bites(HoennFeebas.WaterOf(this), hoennState.DailyNumber, x, y, rng))
            table = HoennFeebas.Table(table);
        // Within an hour's rift's reach the rod hooks its water species (plan 38 · EX5)
        if (moment?.Rift is { Water.Count: > 0 } rift) table = Rifts.Water(table, rift);
        return WildEncounterRules.Meet(table, water: true, lead is { } first ? first with { RepelLevel = null } : null, rng);
    }

    /// <summary>
    /// What a rock smashed with Rock Smash at a tile lets out (plan 20 · J9): the area's <c>rockSmash</c> table at its
    /// rate in a hundred, then one of its slots by weight, as the land's are met (the lead's ability has its say, never
    /// a Repel). Null where nothing comes, and always in Sinnoh, whose areas have no such table.
    /// </summary>
    public WildEncounterEntry? SmashRock(int x, int y, WildLead? lead = null, Random? random = null) => SmashRockOn(x, y, lead, random);

    /// <summary>
    /// The Headbutt tree a tile is part of (plan 38 · EX4): the area whose list names the tile, the tree's number and
    /// whether it is a secret one; null where no area's trees take in the tile (a tree of the woods that holds nothing).
    /// The trees sit on areas' borders, so every area of the map is asked, the tile's own first.
    /// </summary>
    public (MapArea Area, int Tree, bool Secret)? HeadbuttTreeAt(int x, int y)
    {
        if (AreaAt(x, y) is { Headbutt: { } own } here && own.Tiles.TryGetValue((x, y), out var mine)) return (here, mine.Tree, mine.Secret);
        foreach (var area in areas)
            if (area.Headbutt is { } trees && trees.Tiles.TryGetValue((x, y), out var found)) return (area, found.Tree, found.Secret);
        return null;
    }

    /// <summary>
    /// What a Headbutt tree at a tile shakes out (plan 38 · EX4; <see cref="HeadbuttTrees.Shake"/>): null where the tile
    /// is part of no listed tree, or nothing falls. Draws only where a tree is.
    /// </summary>
    public WildEncounterEntry? ShakeHeadbuttTree(int x, int y, uint trainerNumber, WildLead? lead = null, Random? random = null) =>
        HeadbuttTreeAt(x, y) is var (area, tree, secret)
            ? HeadbuttTrees.Shake(area.Headbutt!, tree, secret, trainerNumber, random ?? rng, lead)
            : null;

    private WildEncounterEntry? SmashRockOn(int x, int y, WildLead? lead, Random? random)
    {
        if (AreaAt(x, y) is not { } area) return null;
        var roll = random ?? rng;
        if (area.RockSmashEncounters.Count == 0 || area.RockSmashRate <= 0 || roll.Next(100) >= area.RockSmashRate) return null;
        return WildEncounterRules.Meet(area.RockSmashEncounters, water: false, lead is { } first ? first with { RepelLevel = null } : null, roll);
    }

    /// <summary>
    /// What comes out from under a rock smashed at a tile (plan 21 · H4; Emerald's <c>RockSmashWildEncounter</c>): the
    /// area's rate decides whether anything does (<see cref="WildEncounterRules.RockSmashMeets"/>), then a slot weighted
    /// as the water's, its level drawn between the slot's two; nothing keeps it away. Null when the rock hid nothing,
    /// which is always so where the area has no such table.
    /// </summary>
    public WildEncounterEntry? SmashOut(int x, int y, WildLead? lead = null)
    {
        if (AreaAt(x, y) is not { } area || area.RockSmashEncounters.Count == 0) return null;
        if (!WildEncounterRules.RockSmashMeets(area.RockSmashRate, lead, rng)) return null;
        return WildEncounterRules.Meet(area.RockSmashEncounters, water: true, lead is { } first ? first with { RepelLevel = null } : null, rng, keptAway: false);
    }

    /// <summary>
    /// A room the Bicycle is ridden through (a map file's <c>bike</c>; plan 01 · M11, part d: the Cycling Road's gates).
    /// </summary>
    public bool BikeAllowed { get; set; }

    /// <summary>A room that refuses the start menu's BOXES (plan 12 · Q13; a map file's <c>noBoxLink</c>): the PC cannot be reached from it.</summary>
    public bool NoBoxLink { get; set; }

    /// <summary>
    /// Whether the Bicycle may be ridden at a tile: as its area's header says, and outdoors on a small map; in a room
    /// only where the room says so.
    /// </summary>
    public bool BikeAllowedAt(int x, int y) => AreaAt(x, y)?.BikeAllowed ?? (BikeAllowed || !IsIndoors);

    /// <summary>
    /// A wild Pokémon drawn out at once from the place's table, with no odds to meet first: Sweet Scent and Honey
    /// (plan 02 · S2, <c>WildEncounters_TrySweetScentEncounter</c>). Neither Keen Eye nor a Repel keeps it away, and a
    /// roamer where the player stands comes one time in two (plan 06 · R13). Null only where nothing lives.
    /// </summary>
    public WildEncounterEntry? DrawOutWild(int x, int y, bool water = false, WildLead? lead = null, EncounterMoment? moment = null)
    {
        var (table, _) = WildAt(x, y, water, moment);
        if (table.Count == 0) return null;
        if (moment is { Partner: false, State: { } state } && Roamers.MeetHere(state, AreaAt(x, y)?.Key, rng) is { } roamer)
            return RoamerMet(state, roamer);
        // Where the tall grass holds hordes, Sweet Scent always draws one out, as in X and Y (plan 14 · B4)
        if (HordeHere(x, y, water, AreaAt(x, y), moment) is { } hordes)
            return WildEncounterRules.Meet(hordes, false, lead, rng, keptAway: false);
        return AlphaOr(WildEncounterRules.Meet(table, water, lead, rng, keptAway: false), x, y, water, moment);
    }

    /// <summary>
    /// The hordes a tile may meet (plan 14 · B4): the moment's for its area, in tall grass, off the water, with nobody
    /// travelling along; null anywhere else.
    /// </summary>
    private IReadOnlyList<WildEncounterEntry>? HordeHere(int x, int y, bool water, MapArea? area, EncounterMoment? moment) =>
        !water && moment is { Partner: false, Hordes: { } hordes } && IsTallGrass(x, y) && hordes.At(area?.Key) is { Count: > 0 } rows
            ? rows : null;

    /// <summary>
    /// A wild Pokémon for a step onto a tile, or null: Platinum's odds for the step (<see cref="EncounterSteps.Meets"/>)
    /// at the place's rate, then one of the place's table by weight, with its level decided. The ability of the
    /// Pokémon at the head of the party has its say in each (<see cref="WildEncounterRules"/>). At a moment
    /// (<see cref="EncounterMoment"/>, plan 06 · R13) the table is the moment's, a shaking patch of the Poké Radar
    /// always meets its Pokémon, and a roamer where the player stands is met one time in two.
    /// </summary>
    /// <param name="thick">In grass taller than the walker, or on a Bicycle: more attempts get through.</param>
    /// <param name="lead">The Pokémon at the head of the party; left out, nothing shapes the meeting.</param>
    public WildEncounterEntry? RollWildEncounter(int x, int y, EncounterSteps steps, bool water = false, bool thick = false, WildLead? lead = null, EncounterMoment? moment = null)
    {
        // Unova's shaking grass and rippling water (plan 38 · EX11): the day's patch always has its Pokémon, from the area's special table
        if (moment?.SpecialDay is uint special && UnovaSpecialGrass.KindAt(this, x, y, special, water) is (SpecialKind.Shaking or SpecialKind.Rippling) and { } special2 && AreaAt(x, y) is { } patchArea
            && UnovaSpecialGrass.TableOf(patchArea, special2).Table is { Count: > 0 } patchTable)
        {
            moment.Radar?.Clear();
            return WildEncounterRules.Meet(patchTable, water, lead, rng);
        }
        var (table, rate) = WildAt(x, y, water, moment);
        if (table.Count == 0 || rate <= 0) return null;
        rate = WildEncounterRules.Rate(rate, lead, WeatherAt(x, y));
        // The radio's March and Lullaby (plan 20 · J3) and the encounters' or stealth's power (plan 39 · CR6) move the flat chance alike
        bool meets = steps.Meets(rate, thick, rng, moment?.Today,
            Models.Pokegear.RadioRateBonus(moment?.Radio ?? Models.RadioSong.None) + (moment?.PowerRate ?? 0));
        // A shaking patch always has its Pokémon (PokeRadar_ShouldDoRadarEncounter)
        var radar = moment?.Radar?.StepOnto(x, y);
        if (!meets && radar == null) return null;

        var area = AreaAt(x, y);
        // A roamer where the player stands, but never in a patch or beside a partner (TryEncounterRoamer); a Repel
        // keeps it away as it would anything of its level
        if (radar == null && moment is { Partner: false, State: { } state } && Roamers.MeetHere(state, area?.Key, rng) is { } roamer)
            return WildEncounterRules.RepelTurnsAway(lead, state.Roamers[roamer].Level) ? null : RoamerMet(state, roamer);

        if (radar is { } patch && moment?.Radar is { } chain && !water)
            return chain.Meet(table, area, patch, lead, this, x, y, moment.Height, rng);
        // A horde, one time in twenty in the tall grass of a place that holds them once its region's Hall of Fame is
        // entered (plan 14 · B4); the draw is made only there, so nothing else's chance moves
        var met = HordeHere(x, y, water, area, moment) is { } hordes && Hordes.Comes(rng)
            ? WildEncounterRules.Meet(hordes, false, lead, rng)
            : WildEncounterRules.Meet(table, water, lead, rng);
        met = AlphaOr(met, x, y, water, moment);
        // Any other Pokémon of the grass ends the Poké Radar's chain
        if (met != null && !water) moment?.Radar?.Clear();
        return met;
    }

    /// <summary>
    /// A meeting in the tall grass of an area that lists alphas may be an alpha instead (plan 10 · F10): one time in a hundred,
    /// once the region's Hall of Fame is entered, never beside a partner. Nothing is drawn anywhere else.
    /// </summary>
    private WildEncounterEntry? AlphaOr(WildEncounterEntry? met, int x, int y, bool water, EncounterMoment? moment) =>
        met != null && !water && moment is { Partner: false } m && AreaAt(x, y) is { AlphaLand.Count: > 0 } area && (m.AlphasOpen || area.AlphasFromStart) && IsTallGrass(x, y)
            ? Overworld.Alphas.Roll(area.AlphaLand, rng) ?? met
            : met;

    private static WildEncounterEntry RoamerMet(Models.SpecialEncounters state, int slot)
    {
        var roamer = state.Roamers[slot];
        return new WildEncounterEntry { SpeciesName = roamer.Species, MinLevel = roamer.Level, MaxLevel = roamer.Level, Roamer = slot };
    }

    /// <summary>
    /// A second Pokémon of the land's table beside one already met, as a partner's battles bring
    /// (<c>TryGenerateGrassEncounter_DoubleBattle</c>, plan 02 · S6): drawn as the first was, or null when the lead
    /// scared it off.
    /// </summary>
    public WildEncounterEntry? MeetAnother(int x, int y, WildLead? lead = null, EncounterMoment? moment = null)
    {
        var (table, _) = WildAt(x, y, moment: moment);
        return WildEncounterRules.Meet(table, false, lead, rng);
    }
}

/// <summary>
/// Platinum's odds that a step onto ground where Pokémon live meets one (<c>ShouldGetRandomEncounter</c> in the
/// decompilation). It keeps count of the attempts since the last battle or map change, because the first few of
/// them almost always fail.
/// </summary>
public sealed class EncounterSteps
{
    private int attempts;

    /// <summary>A wild battle has ended, or the map has changed: the next steps are nearly safe again.</summary>
    public void Reset() => attempts = 0;

    /// <summary>
    /// Whether this step meets a Pokémon. For the first steps after a reset (eight, less one for every ten of
    /// the place's rate) nineteen attempts in twenty fail outright. After that an attempt gets through four
    /// times in ten (seven in ten where <paramref name="thick"/>), and one that gets through succeeds as often
    /// as the place's <paramref name="rate"/> out of a hundred.
    /// </summary>
    /// <param name="today">The day, whose date may change the odds that an attempt gets through (<see cref="SpecialDates"/>); left out, it doesn't.</param>
    /// <param name="radio">What the Pokégear's radio adds to the share of attempts that get through (plan 20 · J3: the
    /// March 25, the Lullaby -25, as HeartGold adds them to its own share, <c>FieldSystem_EncounterRateRoll</c>);
    /// nought without it.</param>
    public bool Meets(int rate, bool thick, Random rng, DateTime? today = null, int radio = 0)
    {
        if (rate <= 0) return false;
        if (attempts < 8 - Math.Min(8, rate / 10))
        {
            attempts++;
            if (rng.Next(100) >= 5) return false;
        }
        int flat = thick ? 70 : 40;
        if (today is { } day) flat = Math.Min(100, SpecialDates.ModifyEncounterRate(flat, day));
        if (radio != 0) flat = Math.Clamp(flat + radio, 0, 100);
        return rng.Next(100) < flat && rng.Next(100) < rate;
    }
}
