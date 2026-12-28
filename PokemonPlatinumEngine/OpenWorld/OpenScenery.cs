using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>The two kinds of tree the open world draws (plan 32 · OW9): the battle's soft pine and its round tree.</summary>
public enum OpenTreeKind
{
    Pine,
    Round
}

/// <summary>
/// A tree of an open map (plan 32 · OW9; style guide, "Open world", "Trees"): where its foot stands on the ground, in
/// millimetres (x and z; its height is the ground's there: the highest ground facing up, or, where <see cref="Y"/> is
/// given, the ground nearest that height), its kind, its size (thousandths of its kind's own), which of its kind's
/// <see cref="Variants"/> shapes it is, and how it is turned (65,536ths). Scenery: the capsule walks through it ("OW9 as
/// built" says why), unless its place gives it a <see cref="Trunk"/> (plan 32, after OW10: a region that wants a forest
/// one walks round), which <see cref="OpenTrunks"/> makes a pillar of the collision. GPU-free.
/// </summary>
public readonly record struct OpenTree(int X, int Z, int? Y, OpenTreeKind Kind, int Size, int Variant, int Yaw)
{
    /// <summary>Whether its trunk is solid: the capsule and everyone of the map walk round it (<see cref="OpenTrunks"/>).</summary>
    public bool Trunk { get; init; }

    /// <summary>How many shapes each kind of tree has (each a seed of the soft tree's own).</summary>
    public const int Variants = 3;

    /// <summary>The largest size a tree may have, in thousandths of its kind's own.</summary>
    public const int Largest = 4000;

    /// <summary>The size as a factor.</summary>
    public float Scale => Size / 1000f;
}

/// <summary>
/// A grove of an open map (plan 32 · OW9): a polygon on the ground filled with trees on a jittered grid of
/// <see cref="Spacing"/> millimetres (laid on the world's own grid, so two groves side by side never crowd their
/// border), each cell holding a tree <see cref="Fill"/> thousandths of the time, a pine <see cref="Pines"/> thousandths
/// of the time and a round tree otherwise, sized between <see cref="MinSize"/> and <see cref="MaxSize"/>. Every choice is
/// <see cref="SplitMix.Mix"/> of the grove's seed and the cell, so a grove is the same trees on every machine and in
/// every run, whoever asks first. Where <see cref="Trunks"/> holds, each of its trees has a solid trunk. GPU-free.
/// </summary>
public sealed record OpenGrove(string Name, IReadOnlyList<(int X, int Z)> Polygon, int Spacing, int Fill, int Pines, int MinSize, int MaxSize, int Seed,
    bool Trunks = false)
{
    /// <summary>The grove's trees, row by row from the north-west.</summary>
    public List<OpenTree> Trees()
    {
        var trees = new List<OpenTree>();
        if (Polygon.Count < 3 || Spacing <= 0) return trees;
        int x0 = int.MaxValue, z0 = int.MaxValue, x1 = int.MinValue, z1 = int.MinValue;
        foreach (var (x, z) in Polygon) { x0 = Math.Min(x0, x); z0 = Math.Min(z0, z); x1 = Math.Max(x1, x); z1 = Math.Max(z1, z); }
        int c0 = FloorDiv(x0, Spacing), c1 = FloorDiv(x1, Spacing), r0 = FloorDiv(z0, Spacing), r1 = FloorDiv(z1, Spacing);
        uint seed = (uint)Seed ^ SplitMix.Fnv(Name);
        for (int r = r0; r <= r1; r++)
            for (int c = c0; c <= c1; c++)
            {
                uint h = SplitMix.Mix(seed, (uint)c, (uint)r);
                if ((h & 1023) * 1000 >= (uint)Fill * 1024) continue;
                uint g = SplitMix.Mix(seed ^ 0x5bd1e995u, (uint)c, (uint)r);
                // Somewhere in the middle seven tenths of the cell, so no two trees of neighbouring cells touch
                int x = c * Spacing + (int)((150 + (g & 1023) * 700 / 1024) * (long)Spacing / 1000);
                int z = r * Spacing + (int)((150 + ((g >> 10) & 1023) * 700 / 1024) * (long)Spacing / 1000);
                if (!OpenPolygons.Holds(Polygon, x, z)) continue;
                var kind = ((h >> 10) & 1023) * 1000 < (uint)Pines * 1024 ? OpenTreeKind.Pine : OpenTreeKind.Round;
                int size = MinSize + (int)(((g >> 20) & 1023) * (long)(MaxSize - MinSize) / 1023);
                int variant = (int)((h >> 20) % OpenTree.Variants);
                int yaw = (int)(SplitMix.Mix(seed ^ 0x27d4eb2du, (uint)c, (uint)r) & 0xFFFF);
                trees.Add(new OpenTree(x, z, null, kind, size, variant, yaw) { Trunk = Trunks });
            }
        return trees;
    }

    private static int FloorDiv(int value, int by)
    {
        int q = value / by;
        return value % by != 0 && value < 0 ? q - 1 : q;
    }
}

/// <summary>
/// How a solid of an open map is built (plan 32 · OW9; style guide, "Open world", "Buildings"): the kit's building of
/// that kind, in a town's way of building (a house's walls and roof; public buildings look the same everywhere), its
/// storeys (nought for its style's own), the way its front and door face (<see cref="Direction.Down"/> is south) and the
/// name over its door. It stands over the box the capsule collides with (<see cref="Box"/>), drawn at the kit's
/// <c>OpenBuildingKit.MetresPerTile</c>. Drawing only; GPU-free.
/// </summary>
public sealed record OpenBuilding(OpenBox Box, BuildingKind Kind, Architecture Town, int Storeys, Direction Faces, string? Sign = null, string? Name = null);

/// <summary>The kinds of monument (plan 46 · CP24; style guide, "Open world", "Monuments"): new ones at the end.</summary>
public enum OpenMonumentKind
{
    TriumphalArch,
    Opera,
    Palace,
    Fountain,
    Lamp,
    Bench,
    FlowerBed,
    Rosette,
    Kiosk,
    // (plan 46 · CP25, its second sitting: the castle on the raven's crag and its hamlet; style guide, "Monuments")
    /// <summary>A castle's keep: a tower of rubble under a machicolated, battlemented parapet, corner turrets and a hip roof.</summary>
    CastleKeep,
    /// <summary>A castle's hall and chapel: buttressed walls with pointed windows under a steep pitched roof, a belfry on its ridge.</summary>
    CastleHall,
    /// <summary>A stretch of curtain wall, its battlements on its front (the side it faces, outward).</summary>
    CurtainWall,
    /// <summary>A gatehouse: two square towers either side of a pointed arch, the portcullis raised in it.</summary>
    Gatehouse,
    /// <summary>A round tower of a castle's walls under a conical roof.</summary>
    CastleTower,
    /// <summary>A village well: a stone kerb, two posts, a windlass and a little roof.</summary>
    Well,
    /// <summary>A farm cart with a load of hay, its shafts down.</summary>
    Cart,
    /// <summary>A run of post-and-rail fence along its box's length.</summary>
    Fence,
    /// <summary>A haystack round a pole.</summary>
    Haystack,
    // (plan 46 · CP27: the Dacian sanctuary, Piatra Steagului; style guide, "Monuments")
    /// <summary>A ring of short andesite posts on the ellipse inside its box, a low kerb round their foot.</summary>
    StoneCircle,
    /// <summary>A round disc of andesite laid flat, its face cut into rays round a middle stone: the sanctuary's sun.</summary>
    SunDisc,
    /// <summary>A low andesite block carved with the draco banner's wolf and serpent and a spiral: a tale read from its front.</summary>
    CarvedBlock,
    // (plan 46, the CP fixes: Pescărușa's casino and harbour, the delta's reeds; style guide, "Monuments", "The coast and the delta")
    /// <summary>The old casino: two storeys of limestone under a flat roof and balustrade, a projecting centre with its sign, a patina dome on a drum.</summary>
    Casino,
    /// <summary>A quay wall of grey stone from its box's bottom (under the water) to its top, its front (the sea's side) with rings and a ladder.</summary>
    QuayWall,
    /// <summary>A timber jetty: a deck of planks at its box's top on piles down to its box's bottom.</summary>
    Jetty,
    /// <summary>An iron bollard on a dressed stone.</summary>
    Bollard,
    /// <summary>A fishing boat afloat, its waterline on its box's bottom, its length along its box's width.</summary>
    Boat,
    /// <summary>A bed of reeds over the ellipse in its box.</summary>
    Reeds,
    /// <summary>A ring of reeds trodden flat on the ellipse in its box, mushrooms round its rim: the Ielele's dancing place.</summary>
    FairyRing,
    // (the towns made fuller, 2026-12-19: Galar's villages and Paldea's towns; style guide, "Monuments", "Town pieces")
    /// <summary>A dry-stone wall along its box's width, its height the box's (at most 1.4 m), a row of upright coping stones on top.</summary>
    StoneWall,
    /// <summary>A clipped hedge along its box's width, as high as the box (at most 2 m), its top rounded off.</summary>
    Hedge,
    /// <summary>A market stall: a trestle of crates of produce under a striped awning on four posts, its front the shoppers' side.</summary>
    MarketStall,
    /// <summary>An arcade along its box's width: a row of round arches in a whitewashed front, a tiled roof back to a wall of shopfronts.</summary>
    Arcade,
    /// <summary>A station clock: a dark green iron post with a drum of four faces on top.</summary>
    StationClock,
    /// <summary>A fingerpost: a white post with three arms pointing different ways and a cap.</summary>
    Signpost,
    /// <summary>A washing line along its box's width between two posts, cloths of many colours pegged on it.</summary>
    WashingLine,
    /// <summary>A planter: a square box of terracotta and a clipped shrub in it (a tree stands in one where the file puts a tree).</summary>
    Planter,
    // (plan 46 · CP23, its second sitting: the wooden north; style guide, "Monuments", "The wooden north")
    /// <summary>A painted scene of a church's wall: a panel standing a hand proud of the wall, a frame of red ochre round a tale painted on a deep blue ground.</summary>
    FrescoScene,
    /// <summary>The same panel with its scene gone: bare plaster in the frame, only the ghost of the figures' outlines left.</summary>
    FrescoBlank,
    /// <summary>Thin roots climbing out of a wall's foot over its box's front, gripping what is painted there.</summary>
    WallRoots,
    /// <summary>A carved gate of the wooden north: three oak posts carved with rope twist and suns, a beam over them, a row of little openings under a steep roof of shingles, the leaves shut.</summary>
    CarvedGate,
    // (plan 33 · GL8: the Isle of Armor; style guide, "Monuments", "The Isle of Armor")
    /// <summary>The Master Dojo's gate: two lacquered posts one walks between, a head beam with lifted ends under a narrow tiled roof, a gilded disc on its tie beam.</summary>
    DojoGate,
    /// <summary>A post to train on: timber bound with straw, a padded head and two short arms.</summary>
    TrainingPost,
    /// <summary>The Tower of Darkness: five storeys narrowing upward, near-black walls under dark red tiled eaves, a carved fist over its shut door.</summary>
    TowerOfDarkness,
    /// <summary>The Tower of Waters: its twin in pale stone under sea-blue tiles, an open hand over the door.</summary>
    TowerOfWaters,
    /// <summary>The Master Dojo: a long low hall of plaster between dark posts, paper doors in its middle, a deep roof of green tiles with a gabled upper part, a lacquered board over the door.</summary>
    DojoHall,

    // (plan 34 · PD10: Kitakami; style guide, "Monuments", "Kitakami")
    /// <summary>A tale board: a wide painted panel between two posts under a little roof of thatch, a scene of the valley's old tale by its name's last digit.</summary>
    TaleBoard,

    /// <summary>One of Loyalty Plaza's three stones: a rounded mossy stone with a rope round it and a paper mask on its face, by its name's last digit.</summary>
    GuardianStone,

    /// <summary>Festival lanterns on a sagging cord along its box's width, a post at each end, lit after dark.</summary>
    LanternLine,

    /// <summary>A country bus stop: a lean-to of dark timber with a bench, open at its front, a round sign beside it.</summary>
    BusShelter,

    /// <summary>The country bus, its length along its box's width, its nose at the right of its front.</summary>
    CountryBus,

    /// <summary>The apples of a round tree the place's file stands at the same spot; the box's width is the crown's (5.25 m at size one).</summary>
    Apples,

    /// <summary>Kitakami Hall: the dojo hall's long low build under wine-red tiles, three masks and its name on the board over the doors.</summary>
    MaskHall,

    /// <summary>A road tunnel's mouth: a front of dressed stone against the hill with a dark round-headed opening in it.</summary>
    TunnelMouth,

    /// <summary>A Max Mushroom: a fat pale stalk under a wide cap with red whirls, two small ones at its foot.</summary>
    MaxMushroom,
    /// <summary>A handful of fallen Galarica twigs, green and forked, a red berry or two on them.</summary>
    GalaricaTwigs,
    /// <summary>A Vespiquen's nest hung on a great trunk: combs of wax in three swelling tiers, honey running down under it.</summary>
    HoneyNest,

    // (plan 47 · WD7c: what lies in a field to be picked up; style guide, "Monuments", "Finds")
    /// <summary>A Poké Ball on the ground with something in it, at its box's middle: laid by a place's person whose look is <c>ItemBall</c>, never by hand.</summary>
    ItemBall,
    // (plan 33 · GL9: the Crown Tundra; style guide, "Monuments", "The Crown Tundra")
    /// <summary>The wooden king of Freezington's square: a small robed figure carved from one trunk, a splintered stub on its head, on two steps.</summary>
    KingStatue,
    /// <summary>A sealed temple of frost-grey blocks, a shut door in its front, the hollows over it by its name's last digit (1 rock, 2 ice, 3 iron, 4 split).</summary>
    TitanTemple,
    /// <summary>The great red-leaved tree over Ballimere Lake; the box's width is its crown's.</summary>
    GreatTree,
    /// <summary>An old grave, one of three shapes by its name's last digit.</summary>
    Gravestone,
    /// <summary>The Crown Shrine: steps, six columns of which two are broken, an empty seat facing its front.</summary>
    PeakShrine,
    /// <summary>The Max Lair's front: an arch of dark rock with steel shutters shut across it, lit red after dark.</summary>
    LairFront,
    /// <summary>A snowman in a scarf, its colour by its name's last digit.</summary>
    Snowman,
    // (plan 34 · PD11: the Terarium; style guide, "Monuments", "The Terarium")
    /// <summary>The dome over the Terarium: ribs of pale steel from the wall's top to a ring at the crown, lamps where its hoops meet them.</summary>
    TerariumDome,
    /// <summary>The mast that makes the dome's weather: a tapering column with three hoops of lit panels.</summary>
    ClimateMast,
    /// <summary>A pillar at a biome's way in, its globe in the biome's colour by its name's last digit (1 savanna, 2 coast, 3 canyon, 4 snow).</summary>
    BiomePillar,
    /// <summary>A battle court's floor: blue with white lines and a ring, a low lamp at each corner.</summary>
    BattleCourt,
    /// <summary>A ring to fly through on a post, lit after dark.</summary>
    RingBeacon,
    /// <summary>A palm, its height the box's.</summary>
    Palm,
    /// <summary>A flat-topped tree of the savanna, its crown the box's width.</summary>
    FlatTopTree,
    /// <summary>A bush of red peppers, one of sour berries or a low grey herb, by its name's last digit (1 to 3).</summary>
    SpiceBush,
    /// <summary>A torch on an iron post.</summary>
    Torch,
    /// <summary>Blue crystals full of electricity, lit from inside.</summary>
    ChargedStone,
    /// <summary>The front of Mesagoza's academy, laid over the hall's façade: a gate tower with a deep arch, a round window and a clock under a glazed dome, a round tower at each end of the box, banners between.</summary>
    AcademyFront,
    /// <summary>A windmill of four sails on its front, whitewashed, or of dark boards where its name says "wooden".</summary>
    Windmill,
    /// <summary>A white wind turbine, its tower as tall as its box but for thirteen metres of blade.</summary>
    WindTurbine,
    /// <summary>An old round watchtower fallen in on one side, its doorway in its front.</summary>
    OldTower,
    /// <summary>A wayside shrine: a carved oak post under a little roof, a sun on its board, a lantern.</summary>
    WayShrine,
    /// <summary>A row of vines on wires along the box's width.</summary>
    VineRow,
    /// <summary>A patch of sunflowers over the whole box, their heads turned the way it faces.</summary>
    Sunflowers,
    /// <summary>A round bale of straw on its side.</summary>
    HayBale,
    /// <summary>A picnic table with its benches, a cloth and a lunch.</summary>
    PicnicTable,
    /// <summary>A row of painted beehives on a stand.</summary>
    Beehives,
    /// <summary>Split logs stacked under a lean of shingles.</summary>
    WoodPile,
    /// <summary>A scarecrow in an old coat.</summary>
    Scarecrow,
    // (2026-12-27: the towns' own landmarks; style guide, "Open world", "Landmarks")
    /// <summary>A whitewashed belfry with three bells and a dome of blue tiles.</summary>
    BellTower,
    /// <summary>A giant olive on a cradle of oak (Cortondo's).</summary>
    GreatOlive,
    /// <summary>A sunflower of iron and coloured glass with two little ones (Artazon's).</summary>
    SunflowerStatue,
    /// <summary>A white mast with screens and rings of light (Levincia's).</summary>
    SignalTower,
    /// <summary>Basins one under another, tiled, with a jar at their head (Cascarrafa's).</summary>
    WaterStair,
    /// <summary>A ship's anchor on a plinth, its chain round it.</summary>
    AnchorStone,
    /// <summary>A gold coin stood on edge (Medali's).</summary>
    GreatCoin,
    /// <summary>A potter's kiln of brick, its door aglow (Alfornada's).</summary>
    BottleKiln,
    /// <summary>An eight-sided bandstand, its roof striped in a colour of its place's own.</summary>
    Bandstand,
    /// <summary>A brick tower with brass wheels meshing on its front (Motostoke's).</summary>
    GearTower,
    /// <summary>A knight in bronze on a tall plinth.</summary>
    KnightStatue,
    /// <summary>A market cross: steps, eight arches and a crown of stone.</summary>
    MarketCross,
    /// <summary>Five great mushrooms grown together, alight after dark (Ballonlea's).</summary>
    GreatMushrooms,
    /// <summary>A tall clock tower with four lit dials and a spire.</summary>
    ClockTower,
    /// <summary>A mine's headframe with its winding wheels and cage (Ocna Adâncă's).</summary>
    Headframe,
    // (the squares filled, 2026-12-27; style guide, "Open world", "Squares")
    /// <summary>A café's terrace: tables and chairs under parasols in its place's own colour, flowers down its sides.</summary>
    CafeTerrace,
    /// <summary>A mast with lines of lamps and pennants to a ring of posts: walked under.</summary>
    Festoon,
    /// <summary>A clipped garden: a kerb, a low hedge, bands of flowers, cones and an urn.</summary>
    Parterre,
    /// <summary>A column with three bills pasted round it.</summary>
    PosterColumn,
    /// <summary>A long pool with a rim to sit on and jets down its middle.</summary>
    LongPool,
    // (plan 46 · CP19, its owed trials)
    /// <summary>One of the delta's reed towers: a shaft walled in reeds under a deck of planks, three metres of its box over the deck for the post its bell hangs from.</summary>
    ReedTower,
    // (plan 46 · CP23, its third sitting)
    /// <summary>A painted cross of the wooden north's cemetery: the life of whoever lies there in a picture, a gable over it, a bed of flowers before it; eight lives by its name's last digit.</summary>
    PaintedCross,

    // (plan 46 · CP25, the castle's owed looks)
    /// <summary>A face of jointed rock laid against a crag: columns of blocks across its box, broken off at their own heights; its box's foot goes into the ground.</summary>
    CragFace,

    // (plan 46 · CP22, its second sitting: the salt mine and the ice cave; style guide, "Monuments", "The caves". Each stands on its box's bottom)
    /// <summary>A miners' lantern on an oak post, held out to its front, lit at every hour under the rock.</summary>
    MineLantern,
    /// <summary>A narrow tramway along its box's depth, low enough to walk over.</summary>
    MineRails,
    /// <summary>A tub on its wheels, heaped with cut salt.</summary>
    MineTub,
    /// <summary>A cluster of salt crystals.</summary>
    SaltCrystals,
    /// <summary>Two rings of lamps hung by chains from the roof at its box's top.</summary>
    SaltChandelier,
    /// <summary>The mine lift's braced shaft with its winding wheel; the cage is a thing that moves.</summary>
    LiftShaft,
    /// <summary>The two frames the mine's great wheel turns between, their bearings a hand under its box's top; the wheel is a thing that moves.</summary>
    WheelStand,
    /// <summary>The Stillers' forge: a hearth with its embers under a hood, and an anvil before it.</summary>
    ForgeHearth,
    /// <summary>A rack of braided chains, and one in a coil before it.</summary>
    ChainRack,
    /// <summary>Ice grown in a cave: spires from the floor; "hanging" in its name, from its box's top; "column", one great column from floor to roof.</summary>
    IceSpires
}

/// <summary>
/// A monument of an open map (plan 46 · CP24; style guide, "Open world", "Monuments"): a piece of our own built over its
/// box, its front the way it faces (<see cref="Direction.Down"/> is south). Drawing only: a solid wholly inside its box
/// is its collision and is not drawn as a block. GPU-free.
/// </summary>
public sealed record OpenMonument(string Name, OpenMonumentKind Kind, OpenBox Box, Direction Faces)
{
    /// <summary>The flags that take it away or put it there (plan 46 · CP23, its second sitting), as a person's.</summary>
    public string? HiddenBy { get; init; }
    public string? ShownBy { get; init; }

    /// <summary>The place whose file lays it (an area's key); null for one a tool laid by itself.</summary>
    public string? Place { get; init; }

    /// <summary>Whether it changes with the story at all: one that doesn't is built with the rest and always drawn.</summary>
    public bool Flagged => HiddenBy != null || ShownBy != null;

    /// <summary>Whether it stands, the story's flags being what <paramref name="flagSet"/> says: as a person's (<c>NPC.IsPresent</c>).</summary>
    public bool IsPresent(Func<string, bool> flagSet) =>
        (HiddenBy == null || !flagSet(HiddenBy)) && (ShownBy == null || flagSet(ShownBy));

    /// <summary>Whether a solid lies wholly inside the monument's box (and so is the monument's, not drawn by itself).</summary>
    public bool Holds(OpenBox solid) =>
        solid.Min.X >= Box.Min.X && solid.Min.Y >= Box.Min.Y && solid.Min.Z >= Box.Min.Z
        && solid.Max.X <= Box.Max.X && solid.Max.Y <= Box.Max.Y && solid.Max.Z <= Box.Max.Z;
}

/// <summary>What a place of an open map has in its air besides what lives in every meadow (style guide, "Open world", "A place's own air"): new ones at the end.</summary>
public enum OpenAirKind
{
    /// <summary>A mud volcano's vent: steam off it and mud bubbling in it, at every hour and in every weather.</summary>
    Steam,
    /// <summary>Vultures circling a spot by day.</summary>
    Vultures,
    /// <summary>The early sun on a cliff: gold light on the spot in the first hours of the morning.</summary>
    MorningLight,
    /// <summary>A waterfall down the cliff nearest the spot, which is the middle of the pool at its foot: the sheet (<c>OpenFalls</c>) and its spray, at every hour.</summary>
    Waterfall,
    /// <summary>A fire in the open after dark (a cresset on the castle's walls): its glow, which flickers, and the sparks that go up off it. The basket and its flames are the monument's.</summary>
    Fire
}

/// <summary>
/// A spot of an open map with an air of its own (plan 46 · CP24, the looks' sitting: Fierbătoarea's vents, the vultures and
/// the morning sun at Porțile de Aramă's carved face), drawn by <c>OpenLife</c>: its name, its kind, where it is and its
/// size as a share of the kind's own. Drawing only: nothing of it is in the rules, the save or the hash. GPU-free.
/// </summary>
public sealed record OpenAirSpot(string Name, OpenAirKind Kind, OpenPos At, float Size);

/// <summary>
/// Solid trunks (plan 32, after OW10; style guide, "Open world", "Trees"): a tree whose place gives it a trunk is a
/// pillar of the collision, a square post of four walls and no top (so nothing stands on it and no tree's foot is found
/// on it), <see cref="HalfWidth"/> either side of its foot at size one, from <see cref="Under"/> under its foot to the
/// mount's high jump and a body over it, or <see cref="Over"/> times its size where that is more, its foot found as the trees' are drawn (the highest ground facing up, or the
/// ground nearest its height). The game's collision (<see cref="OpenGround"/>) and the baker's navigation mesh make them
/// the same way, after the map's own boxes, so a forest of them is walked round by the player, its people and its wild
/// Pokémon alike. A tree whose foot is on no ground has none. GPU-free.
/// </summary>
public static class OpenTrunks
{
    /// <summary>Half a trunk's side at size one, in millimetres: the drawn trunk's at the trees' 1.5 times the battle's.</summary>
    public const int HalfWidth = 220;

    /// <summary>How far the post reaches under the foot, and over it at size one, in millimetres (over even the mount's high jump).</summary>
    public const int Under = 300, Over = 3000;

    /// <summary>The pillars of the trees that have trunks, in the trees' order, their feet found on <paramref name="ground"/>.</summary>
    public static List<OpenBox> Pillars(IEnumerable<OpenTree> trees, OpenGround ground)
    {
        var pillars = new List<OpenBox>();
        foreach (var t in trees)
        {
            if (!t.Trunk) continue;
            double x = t.X / (double)OpenPos.PerMetre, z = t.Z / (double)OpenPos.PerMetre;
            var foot = t.Y is { } y
                ? ground.Footing(x, z, y / (double)OpenPos.PerMetre + 3, y / (double)OpenPos.PerMetre - 3)
                : ground.Footing(x, z, 2000, -2000);
            if (foot is not { } f) continue;
            int half = Math.Max(60, (int)((long)HalfWidth * t.Size / 1000));
            int footY = OpenPos.Millimetres(f.Y);
            int over = Math.Max(OpenPos.Millimetres(OpenBody.HighJumpHeight + OpenBody.Height), (int)((long)Over * t.Size / 1000));
            pillars.Add(new OpenBox($"trunk@{t.X},{t.Z}", new OpenPos(t.X - half, footY - Under, t.Z - half), new OpenPos(t.X + half, footY + over, t.Z + half)) { Pillar = true });
        }
        return pillars;
    }
}

/// <summary>An open map's scenery (plan 32 · OW9): its trees and its buildings' looks, in the order laid.</summary>
public sealed partial class OpenMap
{
    private readonly List<OpenTree> trees = new();
    private readonly List<OpenBuilding> buildings = new();

    /// <summary>The map's trees, single and of its groves, in the order laid.</summary>
    public IReadOnlyList<OpenTree> Trees => trees;

    /// <summary>The map's solids that are buildings, with how each is built; a solid not among them is drawn as a block of stone.</summary>
    public IReadOnlyList<OpenBuilding> Buildings => buildings;

    /// <summary>Adds a tree (one with a solid trunk makes the ground again the next time it is asked for, as a box does).</summary>
    public void Add(OpenTree tree)
    {
        trees.Add(tree);
        if (tree.Trunk) ground = null;
    }

    /// <summary>Adds a grove's trees.</summary>
    public void Add(OpenGrove grove)
    {
        trees.AddRange(grove.Trees());
        if (grove.Trunks) ground = null;
    }

    public void Add(OpenBuilding building) => buildings.Add(building);

    private readonly List<OpenMonument> monuments = new();

    /// <summary>The map's monuments (plan 46 · CP24), in the order laid.</summary>
    public IReadOnlyList<OpenMonument> Monuments => monuments;

    public void Add(OpenMonument monument) => monuments.Add(monument);

    private readonly List<OpenAirSpot> airSpots = new();

    /// <summary>The map's spots with an air of their own (plan 46 · CP24), in the order laid.</summary>
    public IReadOnlyList<OpenAirSpot> AirSpots => airSpots;

    public void Add(OpenAirSpot spot) => airSpots.Add(spot);

    private readonly HashSet<string> absentMonuments = new();

    /// <summary>The names of the flagged monuments that don't stand as the story is (plan 46 · CP23): what the drawing leaves out.</summary>
    public IReadOnlySet<string> AbsentMonuments => absentMonuments;

    /// <summary>Which flagged monuments stand, the story's flags being what <paramref name="flagSet"/> says (the engine asks whenever the story moves).</summary>
    public void PlaceMonuments(Func<string, bool> flagSet)
    {
        absentMonuments.Clear();
        foreach (var m in monuments)
            if (m.Flagged && !m.IsPresent(flagSet)) absentMonuments.Add(m.Name);
    }
}
