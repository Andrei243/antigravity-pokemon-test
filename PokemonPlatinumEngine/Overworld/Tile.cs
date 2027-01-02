using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

public enum TileType : byte
{
    Grass,
    FlowerGrass,
    TallGrass,
    Path,
    Water,
    LedgeDown,
    Tree,
    TreeTrunk,
    RoofRed,
    RoofBlue,
    Wall,
    Door,
    Floor,
    Signpost,
    PC,
    RoofGreen,

    // Ground kinds beyond lawn and path (drawn by PixelGround; plan 01 places them)
    Sand,
    Dirt,
    Snow,
    CaveFloor,

    // Terrain features (plan 01 · M3). A tile's type is what it looks like; what it does is its TileBehavior,
    // which on a hand-made map follows from the type (Map.BehaviourAt)
    /// <summary>A ledge hopped over westward.</summary>
    LedgeLeft,
    /// <summary>A ledge hopped over eastward.</summary>
    LedgeRight,
    /// <summary>Bare rock underfoot: the tops of cliffs and crags.</summary>
    Rock,
    Ice,
    /// <summary>The deck of a bridge or a boardwalk.</summary>
    Planks,
    Stairs,
    /// <summary>Marsh mud.</summary>
    Marsh,

    // The made ground of towns (plan 01 · M4)
    /// <summary>Stone slabs: the streets and squares of cities.</summary>
    Paving,
    /// <summary>The deck of Sunyshore's raised walkways: steel, set with solar panels.</summary>
    Walkway,

    // Caves (plan 01 · M5)
    /// <summary>The rock a cave is cut into: nobody walks on it, and it stands up from the floor as the cave's wall.</summary>
    CaveWall,
    /// <summary>The dark inside the mouth of a cave, as the open country shows it: a hollow at the foot of the rock.</summary>
    CaveMouth,

    // Forests (plan 01 · M6)
    /// <summary>The dark under the trees where a forest is entered (Eterna Forest, Floaroma Meadow).</summary>
    ForestMouth,

    // The east (plan 01 · M7)
    /// <summary>A puddle: shallow water walked through, which mirrors whoever stands in it (Route 212).</summary>
    Puddle,

    // The Distortion World (plan 01 · M8)
    /// <summary>Nothing at all: the drop the Distortion World's islands float over. No ground is drawn there and nobody walks into it.</summary>
    Void,
    /// <summary>The grey-violet stone of the Distortion World's islands.</summary>
    DistortionGround,
    /// <summary>
    /// A pale slab set into an island, where the Distortion World carries the player somewhere else: a slab that
    /// rises or sinks to another floor, a stone that ferries across the drop, the foot of a wall walked sideways.
    /// </summary>
    DistortionSlab,
    /// <summary>
    /// Kelp on the sea floor (plan 21 · H5; style guide, "The sea floor"): the floor's sand with fronds standing in it
    /// that sway like tall grass, where the GBA's seaweed is and wild Pokémon live.
    /// </summary>
    Kelp
}

/// <summary>What a map of the imported world is where nothing else is said (plan 01 · M5).</summary>
public enum MapSetting
{
    /// <summary>Open country under the sky: forest where no chunk says otherwise, lit by the time of day.</summary>
    Outdoors,
    /// <summary>The inside of a cave: rock where no chunk says otherwise, walls standing up from the floor, a light of its own.</summary>
    Cave,
    /// <summary>
    /// The Distortion World (plan 01 · M8): islands floating over nothing. Where nothing stands there is no ground at
    /// all, only the drop beneath the islands, which nobody walks into; the islands have a light of their own.
    /// </summary>
    Void,
    /// <summary>
    /// A room built from a layout of the world files (plan 18 · W7: a house of a GBA game, which keeps its rooms as
    /// maps of their own and not as models): wall where no chunk says otherwise and wherever no way in reaches, the
    /// room's open tiles floor where the import couldn't name their ground. Sinnoh's rooms are map files instead.
    /// </summary>
    Indoors,
    /// <summary>
    /// The sea floor under Hoenn's eastern routes (plan 21 · H5): reached by Dive from the tile of deep water above it,
    /// with the same coordinates. Rock where no chunk says otherwise, sand where the import couldn't name the floor,
    /// kelp on the seaweed; a light of its own whatever the hour (<c>ArtLook.UnderwaterFieldRig</c>), no weather.
    /// </summary>
    Underwater
}

/// <summary>
/// The field's cameras, as Platinum's map headers name them (<c>sCameraTypes</c> in the original's
/// <c>src/overlay005/field_camera.c</c>): how far away, how steeply and how widely the field is looked at.
/// </summary>
public enum FieldCamera
{
    /// <summary>666.9 units away, pitched 59.05°, 16.18° of view: the overworld.</summary>
    Default,
    /// <summary>574.6 units away, pitched 63.26°, 19.0° of view: caves.</summary>
    Cave,
    /// <summary>515.5 units away, pitched 54.66°, 20.92° of view: Floaroma Meadow, Eterna Forest, Amity Square.</summary>
    ZoomedIn,
    /// <summary>866.6 units away, pitched 73.11°, 12.67° of view: the outside of Mt. Coronet's south face.</summary>
    CoronetSouth,
    /// <summary>662.9 units away, pitched 70.47°, 19.7° of view: the great room inside Stark Mountain, seen from high over it.</summary>
    StarkMountain,
    /// <summary>
    /// 760 units away, pitched 48°, 17° of view: the Driftveil Drawbridge (plan 22 · U6, part b; Black 2's camera 9),
    /// lower and further off than the overworld's, so the sea under the deck shows beside it.
    /// </summary>
    Drawbridge,
    /// <summary>
    /// 520 units away, pitched 50°, 20° of view: the outdoors of a region whose people are grown (plan 30 · FM6,
    /// decision 3; style guide, "Scale in a grown region"), lower so a tall body isn't a column of foreshortened head,
    /// the ground across about what Platinum's shows. Every outdoor place of such a region whose own header names no
    /// camera has it (<c>World</c>'s builder); an area may name it as <c>Kalos</c>.
    /// </summary>
    Kalos,
    /// <summary>
    /// 500 units away, pitched 46°, 22° of view: Alola's outdoors once its people are grown (the user's switch of
    /// 2026-11-12; style guide, "Scale in a grown region", "Alola's camera"), lower and nearer than Kalos's, so the
    /// islands' sea and far shore show past the player. An area may name it as <c>Alola</c>.
    /// </summary>
    Alola,
    /// <summary>
    /// 540 units away, pitched 52°, 22° of view: the temple on Mt. Coronet's summit, lower and wider than the overworld's so
    /// its columns stand up and the sea of clouds shows round it (style guide, "Spear Pillar"). The original's own is lower still
    /// and far nearer (316.5 units, 33.76° of view), which our stretched uprights don't bear.
    /// </summary>
    SpearPillar
}

/// <summary>
/// What the air of a place does to its light, beyond the hour and the weather (plan 01 · M10, part b; style guide,
/// "Climates"): a volcano's ash and heat, the cold of a temple of ice. Named by an area's overlay.
/// </summary>
public enum AreaClimate
{
    Temperate,
    /// <summary>Stark Mountain: a sun dimmed and reddened by ash outdoors, rock lit from below by its own heat inside.</summary>
    Volcanic,
    /// <summary>Snowpoint Temple: stone and ice under a cold, blue light.</summary>
    Frozen,
    /// <summary>Resolution Cave (plan 23): rock lit green by the cells drifting out of its cracks. Nothing outdoors.</summary>
    Verdant
}

/// <summary>Which kind of tree fills a map's forests: Sinnoh's layered pines or round broadleaf trees.</summary>
public enum TreeStyle
{
    Round,
    Pine
}

/// <summary>
/// The stage a battle is fought on (plan 04 · G8). Outdoors the ground under the player picks it (water, sand,
/// snow, a cave floor); a map can name its own (a forest, a gym, the League's rooms).
/// </summary>
public enum BattleArena
{
    Grass,
    Forest,
    Cave,
    Water,
    Snow,
    Sand,
    Indoors,
    /// <summary>A gym hall, themed on its leader's type.</summary>
    Gym,
    /// <summary>A room of the Pokémon League: an Elite Four member's type, or the Champion's room.</summary>
    League,
    /// <summary>The sea floor (plan 21 · H5): sand and kelp under the water, a light of its own.</summary>
    Underwater,
    /// <summary>
    /// A city's street (plan 22, wave 48): flagstones under a row of buildings, for a battle begun on paving where the
    /// area's header names a city's background.
    /// </summary>
    City,
    /// <summary>
    /// The sky (plan 14 · B2): a sky battle's stage, platforms of cloud over a sea of cloud, wherever it is met. No map
    /// names it; a sky trainer's battle sets it.
    /// </summary>
    Sky,
    /// <summary>
    /// A Team Star base's yard (plan 34 · PD5): a dirt yard before the crew's black tent, painted pads, crates and
    /// floodlights. No map names it; a boss's battle (a trainer whose format is "starmobile") sets it.
    /// </summary>
    StarBase,
    /// <summary>
    /// Mt. Coronet's summit (style guide, "Spear Pillar"): the temple's broken floor over a sea of clouds, its columns and
    /// its gate, in the colours of whichever of the four summits it is. The four overlays name it.
    /// </summary>
    Summit,
    /// <summary>The Distortion World: islands of basalt hung in the void, a light of their own.</summary>
    Distortion
}

/// <summary>How a town's houses are built (style guide, "Buildings"); public buildings look the same everywhere.</summary>
public enum Architecture
{
    /// <summary>Plank walls with timber posts (Twinleaf).</summary>
    Timber,
    /// <summary>Plaster over a stone base (Sandgem).</summary>
    Plaster,
    /// <summary>Brick and panel blocks with flat roofs (Jubilife).</summary>
    City,
    /// <summary>White clapboard (Pallet).</summary>
    Clapboard,

    // The rest of Sinnoh (plan 01 · M4): each follows the models of its town
    /// <summary>Brick under rust-brown roofs: a mining town (Oreburgh).</summary>
    Brick,
    /// <summary>White boards, rose roofs and flowers at every window (Floaroma).</summary>
    Cottage,
    /// <summary>Plaster between dark beams under steep moss-green roofs: old towns (Eterna, Celestic).</summary>
    HalfTimber,
    /// <summary>Warm plaster with shutters under hipped plum roofs (Hearthome).</summary>
    Townhouse,
    /// <summary>Dark boards under straw-coloured roofs: farmhouses (Solaceon).</summary>
    Farm,
    /// <summary>Cut stone under grey roofs (Veilstone).</summary>
    Stone,
    /// <summary>Boards under hipped reed-green roofs (Pastoria).</summary>
    Marsh,
    /// <summary>Brick under slate-blue roofs: a port (Canalave).</summary>
    Harbour,
    /// <summary>Logs under roofs deep in snow (Snowpoint).</summary>
    Snow,
    /// <summary>White walls under flat or orange roofs with solar panels (Sunyshore).</summary>
    Seaside,
    /// <summary>White boards under hipped turquoise roofs: the lakeside hotel and the Battle Zone's villas.</summary>
    Resort,

    // Kanto (plan 19): each town's own way of building, a row of the style guide's "Buildings" first
    /// <summary>Logs under evergreen gable roofs with shutters and a chimney: the town at the forest's edge (Viridian, plan 19 · K2).</summary>
    Evergreen,
    /// <summary>Pale cut stone under hipped slate-brown roofs with a chimney: the stone-grey city under the mountain (Pewter, plan 19 · K3).</summary>
    Granite,
    /// <summary>White clapboard under cerulean-blue gable roofs with flower boxes: the city of the river and the bridge (Cerulean, plan 19 · K4).</summary>
    Riverside,
    /// <summary>Stucco under vermilion gable roofs with a chimney: the port of glowing sunsets (Vermilion, plan 19 · K5).</summary>
    Portside,
    /// <summary>Plaster under hipped lilac roofs with shutters: the quiet town of the tower (Lavender, plan 19 · K5).</summary>
    Lilac,
    /// <summary>Boards under fuchsia gable roofs with flower boxes: the warm town of the Safari Zone and the ninja's Gym (Fuchsia, plan 19 · K6).</summary>
    Wildwood,

    // Johto (plan 20): each town's own way of building, a row of the style guide's "Buildings" first
    /// <summary>White plaster under slate-blue gable roofs with a chimney: the windy town by the sea (New Bark, plan 20 · J2).</summary>
    Breeze,
    /// <summary>Warm boards under terracotta hip roofs with shutters: the town where the sea meets the cherry trees (Cherrygrove, plan 20 · J2).</summary>
    Bayside,
    /// <summary>Dark boards under hipped tile roofs of slate: the old towns of temples and lanterns (Violet, plan 20 · J2's first rows).</summary>
    OldTimber,
    /// <summary>Logs under dark-brown gable roofs with a chimney: the old town of charcoal smoke and Slowpoke at the forest's edge (Azalea, plan 20 · J5).</summary>
    Woodland,
    /// <summary>Brick under gold hipped roofs with shutters: the great city of the Radio Tower and the Department Store (Goldenrod, plan 20 · J5, part b).</summary>
    Boulevard,
    /// <summary>Dark planks under deep red-brown hipped roofs of tile: the old city of the two towers and the dancers (Ecruteak, plan 20 · J5, part b).</summary>
    Heritage,
    /// <summary>White plaster under red gable roofs with shutters: the port of the lighthouse and the ship (Olivine, plan 20 · J8).</summary>
    Seaport,
    /// <summary>Pale stone under sea-green gable roofs with a chimney: the island town of the pharmacy and the fighters (Cianwood, plan 20 · J8).</summary>
    Cliffside,
    /// <summary>Dark logs under moss-green hipped roofs with a chimney: the small mountain town of the souvenir shop and the ice Gym (Mahogany, plan 20 · J10).</summary>
    Upland,
    /// <summary>Grey cut stone under dragon-blue gable roofs with shutters and a chimney: the walled city of the dragon tamers (Blackthorn, plan 20 · J10).</summary>
    Dragonstone,

    // Hoenn (plan 21): each town's own way of building, a row of the style guide's "Buildings" first
    /// <summary>Boards under leaf-green gable roofs with a chimney and flower boxes: the little town where the grass starts (Littleroot, plan 21 · H1).</summary>
    Sapling,
    /// <summary>White clapboard under sky-blue hip roofs with shutters: the crossroads town between the routes (Oldale, plan 21 · H1).</summary>
    Meadow,
    /// <summary>Plaster under ochre hip roofs with a chimney: the quiet city of the Gym by the pond (Petalburg, plan 21 · H1).</summary>
    Parkside,
    /// <summary>Pale cut stone under brick-red gable roofs with a chimney: the stone city of Devon and the school (Rustboro, plan 21 · H2, part b).</summary>
    Quarry,
    /// <summary>Weathered boards under straw hip roofs with shutters: the fishermen's island of sand (Dewford, plan 21 · H3).</summary>
    Islet,
    /// <summary>Stucco under sea-teal gable roofs with shutters and flower boxes: the busy port of the market and the museum (Slateport, plan 21 · H3).</summary>
    Wharf,

    // Kanto again (plan 19 · K6, part b), at the enum's end so no other value moves
    /// <summary>Plaster under celadon-green hip roofs with flower boxes: the rainbow city of the department store (Celadon, plan 19 · K6, part b).</summary>
    Jade,
    /// <summary>Brick under saffron-gold gable roofs with shutters: the great city at Kanto's heart, home of Silph Co. (Saffron, plan 19 · K6, part b).</summary>
    Uptown,
    /// <summary>Pale cut stone under cinnabar-red hip roofs with a chimney: the volcanic island of the lab and the burned mansion (Cinnabar, plan 19 · K6, part b).</summary>
    Cinder,
    /// <summary>Stucco under electric-yellow hip roofs with shutters: the city of bright lights and electric power (Mauville, plan 21 · H3, part b).</summary>
    Dynamo,
    /// <summary>Plaster under moss-green gable roofs with a chimney and flower boxes: the quiet town of clean air (Verdanturf, plan 21 · H3, part b).</summary>
    Glade,
    /// <summary>Logs under rust-red gable roofs with a chimney and shutters: the farming town under the falling ash (Fallarbor, plan 21 · H4, part a).</summary>
    Hayloft,
    /// <summary>White stucco under sea-turquoise hip roofs with shutters: the warm port of the first Sevii Island (One Island, plan 19 · K7).</summary>
    Isle,
    /// <summary>White clapboard under ember-orange gable roofs with a chimney and shutters: the hot-spring town on the volcano's slope (Lavaridge, plan 21 · H4, part b).</summary>
    Spa,
    /// <summary>Weathered boards under leaf-green gable roofs with shutters: the city of houses built in the treetops (Fortree, plan 21 · H6).</summary>
    Treetop,
    /// <summary>White stucco under sky-blue hip roofs with shutters and flower boxes: the flowering island city of the Space Center (Mossdeep, plan 21 · H8).</summary>
    Starward,
    /// <summary>Pale stone under deep sea-blue hip roofs with shutters: the white city cut into an old crater's terraces round its harbour (Sootopolis, plan 21 · H8, part b).</summary>
    Crater,
    /// <summary>Logs under straw-gold gable roofs with shutters: the town of houses on rafts of logs moored out at sea (Pacifidlog, plan 21 · H8, part c).</summary>
    Raft,
    /// <summary>Pale stone under rose hip roofs with flower boxes: the city of flowers on the terraces at the League's foot (Ever Grande, plan 21 · H9).</summary>
    Bloomstone,

    // Unova (plan 22): each town's own way of building, a row of the style guide's "Buildings" first
    /// <summary>White stucco under slate-teal gable roofs with shutters: the town on the hill over the outlook (Aspertia, plan 22 · U5).</summary>
    Hillside,
    /// <summary>Boards under rust-orange gable roofs with a chimney and flower boxes: the quiet town under its bell tower (Floccesy, plan 22 · U5).</summary>
    Bellfield,
    /// <summary>Dark brick under violet-grey gable roofs with a chimney: the harbour and works town of the complex and the club (Virbank, plan 22 · U5, part b).</summary>
    Dockyard,
    /// <summary>Glass and pale stone in towers of stages stepping in, under flat roofs: the city of skyscrapers on the bay (Castelia, plan 22 · U5, part c).</summary>
    Metropolis,
    /// <summary>White clapboard under cherry-red gable roofs with shutters: the city of the amusement park, the stadiums and the Gear Station (Nimbasa, plan 22 · U6).</summary>
    Funfair,
    /// <summary>Red brick under slate-blue gable roofs with a chimney: the port of warehouses, the market and the Cold Storage (Driftveil, plan 22 · U6, part b).</summary>
    Storehouse,
    /// <summary>Weathered boards under rust-red gable roofs with a chimney: the quiet town of the turntable at the end of the Gear Station's line (Anville, plan 22 · U6, part c).</summary>
    Railyard,
    /// <summary>Cream plaster under aviation-orange hip roofs with flower boxes: the airfield town of the runway, the hangars and the greenhouses (Mistralton, plan 22 · U7).</summary>
    Airfield,
    /// <summary>Pale panels under dragon-violet hip roofs with ribbon windows: the modern city of the Dragon Gym and its mayor (Opelucid, plan 22 · U8, part b).</summary>
    Skyline,
    /// <summary>White boards under lagoon-aqua gable roofs with flower boxes: the city of houses on stilts over the calm sea (Humilau, plan 22 · U8, part b).</summary>
    Stilts,

    // Kalos (plan 23 · Z1): drawn by hand, each town's own way of building, a row of the style guide's "Buildings" first
    /// <summary>Cream stucco under slate-blue gable roofs with shutters and flower boxes: the quiet hamlet in the woods where the journey begins (Vaniville, plan 23 · Z1).</summary>
    Hamlet,
    /// <summary>Warm pale stone under terracotta hip roofs with shutters and flower boxes: the riverside town of the bridge and the café (Aquacorde, plan 23 · Z1).</summary>
    Canalside,
    /// <summary>
    /// Cream stone of three storeys under steep slate roofs, sash windows, iron balconies and chimneys: the city of
    /// boulevards round its tower of light (Lumiose, plan 23 · Z2).
    /// </summary>
    Lumiose,
    /// <summary>White stucco under sun-baked ochre hip roofs with shutters and flower boxes: the seaside town of terraces on the cliffs (Cyllage, plan 23 · Z2, second part).</summary>
    Cyllage,

    // Alola (plan 23 · Z5): drawn by hand, each place's own way of building, a row of the style guide's "Buildings" first
    /// <summary>Weathered boards under deep thatch-brown hip roofs with shutters: the island village on its hill and the homes along Route 1 (Iki Town, plan 23 · Z5).</summary>
    Islander,
    /// <summary>Pastel clapboard under coral hip roofs with flower boxes: the city of the beaches and shops (Hau'oli, plan 23 · Z5).</summary>
    Shoreline,

    // Unova's old roads (plan 22 · U10, part h): each town's own way of building, a row of the style guide's "Buildings" first
    /// <summary>White plaster under sea-green gable roofs with a chimney and flower boxes: the quiet village by the sea where journeys begin (Nuvema).</summary>
    Seabreeze,
    /// <summary>Honey stucco under brick-red hip roofs with shutters: the hill town round its square (Accumula).</summary>
    Plaza,
    /// <summary>Red brick under bottle-green hip roofs with shutters and flower boxes: the city of the café and the Trainers' School (Striaton).</summary>
    Teahouse,
    /// <summary>Dark brick under rust-red gable roofs with a chimney: the warehouses turned into studios and a museum (Nacrene).</summary>
    Gallery,
    /// <summary>Weathered planks under moss-grey hip roofs with a chimney: the town on the marsh under the tower (Icirrus).</summary>
    Mire,
    /// <summary>Dark panel blocks under flat roofs with ribbon windows lit all night: the city that never sleeps (Black City).</summary>
    Nightfall,

    // Hisui (plan 23 · Z17): drawn by hand, a row of the style guide's "Buildings" first
    /// <summary>Dark timber frames over white plaster under steep slate-grey gables with shutters: the Galaxy Team's village inside its palisade (Jubilife Village, plan 23 · Z17).</summary>
    Hisuian,
    // Galar (plan 33 · GL1): built on the open world's engine at metre scale, a row of the style guide's "Buildings" first
    /// <summary>Grey field stone under dark slate gable roofs with a chimney and flower boxes: the farming village and the little station town of the far south (Postwick, Wedgehurst).</summary>
    Galar,
    // The hub (plan 41 · EG1): drawn by hand, a row of the style guide's "Buildings" first
    /// <summary>Warm pale stone under harbour-blue gable roofs with shutters and flower boxes: the harbour town between the regions (the hub).</summary>
    Crossroads,
    // Paldea (plan 34 · PD1): built on the open world's engine at metre scale, a row of the style guide's "Buildings" first
    /// <summary>Whitewashed stucco under terracotta tile roofs with shutters and flower boxes: the villages and the old city of the sunny south-west (Cabo Poco, Los Platos, Mesagoza).</summary>
    Paldea,

    // Carpathia (plan 46 · CP17): seven ways of building after Romania's own, each a row of the style guide's "Buildings"
    // first; the region's places (CP18 on) name them, and the harness's `carpathia` mode shows each
    /// <summary>Painted plaster, a pastel to a house, under steep terracotta gables whose roofs have eyes: the walled towns of the plateau (after Sibiu, Brașov, Sighișoara).</summary>
    Plateau,
    /// <summary>Lime render with the stone showing through, under steep brown-red gables: the village under the castle on its crag (after Bran, Râșnov).</summary>
    Castle,
    /// <summary>Dark logs under steep gables of wooden shingles: the wooden north and its needle-spired churches (after Maramureș).</summary>
    Wooden,
    /// <summary>White stucco with blue shutters under hips of shingles with deep eaves: the villages round the painted monasteries (after Bucovina).</summary>
    Monastery,
    /// <summary>Ornate stucco of three storeys under steep hips of zinc patina: the capital's belle-époque boulevards (after Bucharest).</summary>
    Capital,
    /// <summary>Whitewash over a blue dado under hips of reed thatch with deep eaves: the fishermen's houses of the delta.</summary>
    Delta,
    /// <summary>White stucco blocks of four storeys with balconies under flat roofs: the resort along the beach (after the Black Sea coast).</summary>
    Coast,

    // The Lumiose era (plan 23 · Z21): drawn from Z2's city, a row of the style guide's "Buildings" first
    /// <summary>Pale stone of three storeys with a band of new render under steep verdigris hips: Lumiose rebuilt (the Lumiose era, plan 23 · Z21).</summary>
    LumioseRebuilt
}

/// <summary>Visual theme for indoor maps; <see cref="None"/> means the map is outdoors.</summary>
public enum InteriorStyle
{
    None,
    House,
    PokemonCenter,
    PokeMart,
    Lab,
    /// <summary>
    /// A Gym rebuilt to the original's plan (plan 01 · M9): its floor is the ground its tiles say (a lawn, flowers,
    /// paths, earth, a hall's own tiles) and its walls are in its leader's colours (<see cref="Map.ArenaType"/>).
    /// </summary>
    Gym,
    /// <summary>A museum's hall of pale stone, its exhibits under glass (plan 06 · R16b; style guide, "Fossils, the Game Corner, the Villa and Pal Park").</summary>
    Museum,
    /// <summary>The Game Corner: a red carpet, midnight walls and a band of gold bulbs (plan 06 · R16b).</summary>
    GameHall,
    /// <summary>
    /// A covered street of shops (plan 22, wave 48: Join Avenue): its floor the ground its tiles say (the street's
    /// paving) as a Gym's is, its walls and the blocks of its shops shopfronts (style guide, "Rooms").
    /// </summary>
    Street,
    /// <summary>
    /// A wooden tower's floor (plan 20, wave 77: Sprout Tower): dark polished boards, walls of timber and paper screens,
    /// and the gaps the original leaves between its floors open onto the dark under a rail of timber, its floors standing
    /// on posts and beams; its swaying pillar drawn apart (style guide, "Rooms", "A wooden tower").
    /// </summary>
    Tower,
    /// <summary>
    /// A hall of raised walkways over the dark (plan 20, wave 77: the Violet Gym, Falkner's): pale boards railed in
    /// timber on trestles, walls of the sky's blue over timber (style guide, "Rooms", "Walkways over the dark").
    /// </summary>
    Aerie,
    /// <summary>
    /// A Battle Tent's canvas (plan 21: Hoenn's three tents): packed sand underfoot and walls of red and cream stripes
    /// (style guide, "Rooms", "A Battle Tent").
    /// </summary>
    Tent,
    /// <summary>
    /// A sports ground under the sky (plan 42 · PS5: Nimbasa City's gridiron, baseball and football fields): turf mown in
    /// broad stripes of two greens underfoot and walls of padded green over concrete, the stands' rail (style guide,
    /// "Rooms", "A sports ground").
    /// </summary>
    Field,
    /// <summary>
    /// A hard court (plan 42 · PS5: Nimbasa City's tennis court): its surface of blue-green in two close tones, the same
    /// walls as a field's (style guide, "Rooms", "A sports ground").
    /// </summary>
    Court,
    /// <summary>
    /// A secret base's room in its kind's own look (plan 43 · LF7; style guide, "Secret bases"): a cave of red, brown, blue
    /// or yellow rock, a hollow tree, a den of grass. Each a floor and walls of their own; the room's plan is Emerald's.
    /// </summary>
    DenRedCave,
    DenBrownCave,
    DenBlueCave,
    DenYellowCave,
    DenTree,
    DenShrub,
}

/// <summary>
/// How a cave that is no cave is built (plan 20, wave 77; an overlay's <c>caveLook</c>; style guide, "Caves", "Caves that
/// are built"): its floor, the top of its rock and the faces between its levels. <see cref="Rock"/> is every cave's.
/// </summary>
public enum CaveLook
{
    /// <summary>Rock: every cave's own look.</summary>
    Rock,
    /// <summary>A tower burned down to its timbers (the Burned Tower): charred boards, ash and burnt beams.</summary>
    Charred,
    /// <summary>Dressed stone (the Ruins of Alph's chambers and hall): flagstones, ashlar and carved steles.</summary>
    Ruins,
}

/// <summary>
/// The look of a hall that isn't a Gym Leader's (plan 01 · M9, part 2d): a room of the League that has no type of
/// its own. A room of <see cref="InteriorStyle.Gym"/> with one takes its floor tiles, its walls and the face its
/// floors stand on from it, not from <see cref="Map.ArenaType"/> (style guide, "The League's rooms").
/// </summary>
public enum HallStyle
{
    /// <summary>The League's own stone: the passages between the rooms of the Elite Four, with their lifts.</summary>
    League,
    /// <summary>The Champion's room: white and gold.</summary>
    Champion,
    /// <summary>The Hall of Fame and the hallway to it: dark polished stone that mirrors whoever walks on it.</summary>
    HallOfFame,
    /// <summary>
    /// A store's clothing floor in its own finish (plan 47 · WD7a, second sitting; style guide, "Rooms", "The clothing
    /// floors"): set by a map file's <c>hall</c> on a room of <see cref="InteriorStyle.PokeMart"/>, whose floor, walls,
    /// counters and garments on show it colours; the room stays a Poké Mart in everything else. Veilstone's cool stone
    /// and wood.
    /// </summary>
    StoreStone,
    /// <summary>Celadon's bright city: white and mint tiles, a white wall with a band of the town's green.</summary>
    StoreBright,
    /// <summary>Goldenrod's warm brick and brass: honey parquet, a wall of brick over dark wood with a brass rail.</summary>
    StoreBrass,
    /// <summary>Lilycove's sea blue and white: white and pale blue tiles in a wave border, a white wall over sea blue.</summary>
    StoreSea,
    /// <summary>Motostoke's wool and iron (plan 47 · WD7c): broad oak boards, a wall of bottle green in a windowpane check over mahogany, brass.</summary>
    StoreWool,
    /// <summary>Mesagoza's whitewash and clay (plan 47 · WD7c): terracotta tiles with a blue one where four meet, a white wall over blue painted tiles.</summary>
    StoreClay,
    /// <summary>
    /// The rooms of Carpathia's League in Voioasa's palace (plan 46 · CP26; style guide, "The palace's rooms"), each a look
    /// of its own that wins over the type its battle stage is themed on: the hall's red damask and carved stone.
    /// </summary>
    PalaceHall,
    /// <summary>Costache's: midnight and silver, a month of moons in dark oak.</summary>
    PalaceNight,
    /// <summary>Ion's: a dance floor of scrubbed boards under stitched whitewash.</summary>
    PalaceDance,
    /// <summary>Rodica's: a meadow indoors, a ring of bedstraw in the grass.</summary>
    PalaceMeadow,
    /// <summary>Dumitru's: cracked mud under walls of clay in beds.</summary>
    PalaceMud,
    /// <summary>The throne room: the dawn in gold and rose stone, the cloth of state.</summary>
    PalaceThrone,
    /// <summary>The room where Carpathia keeps its Champions: dark green marble that mirrors, walnut and gold.</summary>
    PalaceFame,
    /// <summary>
    /// The Raven's Keep over Cetatea Corbului (plan 46 · CP25; style guide, "Rooms in the round", "The Raven's Keep"): coursed
    /// stone under black beams, Team Zenith's cloths and clocks with no hands. The room stays a <see cref="InteriorStyle.Lab"/>
    /// in everything else.
    /// </summary>
    Keep,
    /// <summary>The keep's roof: battlements in place of walls, the sky and the plateau past them, lit as the open field is.</summary>
    KeepRoof
}

public class Warp
{
    private int sourceX, sourceY;
    private static int moves;

    /// <summary>
    /// How often any warp has been put on a tile or moved to another: with a map's list of warps' own count of
    /// changes, what tells the map that its warps by tile are out of date (plan 01 · M12).
    /// </summary>
    public static int Moves => System.Threading.Volatile.Read(ref moves);

    public int SourceX
    {
        get => sourceX;
        set
        {
            sourceX = value;
            System.Threading.Interlocked.Increment(ref moves);
        }
    }

    public int SourceY
    {
        get => sourceY;
        set
        {
            sourceY = value;
            System.Threading.Interlocked.Increment(ref moves);
        }
    }
    public string TargetMap { get; set; } = string.Empty;
    public int TargetX { get; set; }
    public int TargetY { get; set; }
    public Direction TargetFacing { get; set; } = Direction.Down;

    /// <summary>
    /// A way onto the Cycling Road (plan 02 · S2): only a rider is let through, and comes out unable to get off
    /// the Bicycle until the next warp.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool CyclistsOnly { get; set; }

    /// <summary>
    /// A door locked until the story sets this flag (plan 02 · S6: the Valley Windworks' door, opened with the Works
    /// Key): its tile stands in the way until then, and can be read. Null for a door that is always open.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? OpenedBy { get; set; }

    /// <summary>
    /// A way that is there only until the story sets this flag (plan 02 · S10): the original moves a warp off its
    /// tiles by script where two of them share the tiles (the way into a lake that is one map before Team Galactic
    /// comes and another after). Null for a way that is always there.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? Until { get; set; }

    /// <summary>A way that is there only once the story has set this flag: the other of two that share their tiles.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? From { get; set; }

    /// <summary>
    /// Whether the story has this way shut for now (<see cref="Until"/>, <see cref="From"/>; kept up to date by
    /// <see cref="Map.ApplyDoors"/>): nobody is taken through it, and the other way on its tile is the one taken.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool Shut { get; set; }
}

/// <summary>
/// An item nobody can see, found by looking at its tile (plan 02): the item, how many, and the story flag set once
/// it has been found, after which nothing is there. <see cref="Range"/> is from how many tiles away the original's
/// Dowsing Machine notices it. A <see cref="Buried"/> one (plan 23, Alola's Stoutland) is dug up only by someone riding
/// Stoutland (<see cref="StoutlandSearch"/>).
/// </summary>
public sealed record HiddenItem(string Item, int Count, string Flag, int Range = 0, bool Buried = false);

/// <summary>
/// Tiles that start a script when the player steps onto one of them (plan 02 · S1): a rectangle, the script, and
/// the state of the story it waits for. As in the original, a trigger goes by a variable: it fires only while the
/// variable has the value, and the script it starts moves the variable on so that it doesn't fire again.
/// </summary>
public sealed class StepTrigger
{
    public int X { get; set; }
    public int Y { get; set; }
    public int Width { get; set; } = 1;
    public int Depth { get; set; } = 1;

    /// <summary>The script's name, looked for in <see cref="ScriptFile"/> first and among the common ones second.</summary>
    public string Script { get; set; } = string.Empty;

    /// <summary>The file of the place the trigger belongs to; null on a hand-made map, whose name it is.</summary>
    public string? ScriptFile { get; set; }

    /// <summary>The variable it goes by; null for a trigger that fires every time.</summary>
    public string? Variable { get; set; }
    public int Value { get; set; }

    public bool Covers(int x, int y) => x >= X && x < X + Width && y >= Y && y < Y + Depth;
}

/// <summary>
/// A row of a place's table of wild Pokémon: a species, its levels and how often it comes up. What a step has met
/// (<see cref="Map.RollWildEncounter"/>) is a row of its own with the level decided, and the gender and nature
/// the lead's ability chose for it, if it chose any (<see cref="WildEncounterRules"/>).
/// </summary>
public class WildEncounterEntry
{
    public string SpeciesName { get; set; } = "Bidoof";
    public int MinLevel { get; set; } = 2;
    public int MaxLevel { get; set; } = 4;
    public int Weight { get; set; } = 10;

    /// <summary>
    /// The species the slot gives by day and by night where it isn't <see cref="SpeciesName"/>, the morning's (plan 20 ·
    /// J2: HeartGold's grass); null for a slot the same all day. <c>EncounterSlots.Grass</c> puts the time's in.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? DaySpecies { get; set; }
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? NightSpecies { get; set; }

    /// <summary>The form the slot's Pokémon is met in (an Alolan Rattata); null for the base form. Put on by <c>GameEngine.MakeWild</c>.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? FormName { get; set; }

    /// <summary>The gender Cute Charm chose for the Pokémon met; never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public Gender? Gender { get; set; }

    /// <summary>The nature Synchronize chose for the Pokémon met; never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public Nature? Nature { get; set; }

    /// <summary>The Pokémon met is shiny: a Poké Radar patch's sparkle (plan 06 · R13); never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool Shiny { get; set; }

    /// <summary>The Pokémon met is a roaming one, in this slot of the roamers (plan 06 · R13, <see cref="Roamers"/>); never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public int? Roamer { get; set; }

    /// <summary>The Pokémon met is an alpha (plan 10 · F10, <see cref="Alphas"/>): larger, with perfect IVs and an extra move; never in a table, only an area overlay's <c>alphas</c> makes one.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool Alpha { get; set; }

    /// <summary>The slot is a day's outbreak's (plan 38 · EX1, <see cref="Outbreaks"/>); never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool Outbreak { get; set; }

    /// <summary>The slot is an hour's rift's (plan 38 · EX5, <see cref="Rifts"/>): its Pokémon has a shiny roll more; never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool Rift { get; set; }

    /// <summary>The moves an outbreak of the game's own gives its Pokémon (Emerald's television outbreak); null leaves the moves its level gives. Never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public IReadOnlyList<string>? Moves { get; set; }

    /// <summary>
    /// How many of the slot's species come at once (plan 14 · B3): one, or a horde of up to five, each at a level of its
    /// own drawn from the slot's range, fought as a <see cref="Battle.BattleFormat.Horde"/>. No table of Platinum's has a
    /// horde; plan 14 · B4 puts the first in the new zone's (plan 03 · D12).
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public int Count { get; set; } = 1;

    /// <summary>The levels a horde's others were met at, drawn as the first's was (<c>WildEncounterRules.Meet</c>); never in a table.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public int[]? OthersLevels { get; set; }

    /// <summary>
    /// The Pokémon met may call for help (plan 14 · B5): it is fought as a <see cref="Battle.BattleFormat.Sos"/>, as every
    /// Pokémon met alone is in a place whose overlay says <c>callsForHelp</c>; never in a table.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool CallsForHelp { get; set; }

    /// <summary>
    /// A slot of our own species past level 100 (plan 03 · D15, design B, <see cref="OursSlots"/>): its levels are its
    /// own and the region's levels never map them (<c>GameEngine.LevelHere</c> is passed by); never in a table's file.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool Unmapped { get; set; }

    /// <summary><see cref="Count"/> as a file has it: left out for one, so the tables written before it don't change.</summary>
    [System.Text.Json.Serialization.JsonPropertyName("count")]
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public int? CountInFile
    {
        get => Count > 1 ? Count : null;
        set => Count = value ?? 1;
    }
}
