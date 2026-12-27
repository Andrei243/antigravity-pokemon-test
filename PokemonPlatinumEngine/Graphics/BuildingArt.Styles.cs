using System;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Which style a building gets (style guide, "Style per town" and "Kinds of building"): a house follows its
/// town, a public building looks the same wherever it stands, and a building of the imported world brings its
/// storeys, its sign and its porch with it.
/// </summary>
internal static partial class BuildingArt
{
    /// <summary>The roof "colour" that stands for snow lying on it: <see cref="RoofTiles"/> gives the snow sheet for it.</summary>
    public static readonly Color SnowRoof = Rgb(226, 234, 246);

    /// <summary>The roof "colour" of sheet metal: <see cref="RoofTiles"/> gives ribbed sheets for it.</summary>
    public static readonly Color MetalRoof = Rgb(150, 160, 176);

    private static readonly Color FlatGrey = Rgb(170, 176, 190);

    /// <summary>The stone of a castle's merlons: its wall's, a little paler where the light catches the parapet.</summary>
    public static readonly Tone MerlonStone = Tone.Of(170, 166, 168, 198, 194, 192, 122, 118, 130);

    /// <summary>The rose of the Ribbon Syndicate's roof and canopy (plan 01 · M10).</summary>
    public static readonly Color RibbonRose = Rgb(214, 104, 150);
    private static readonly Color Teal = Rgb(52, 166, 138), Red = Rgb(214, 82, 66);

    /// <summary>The steel blue of Castelia City's towers' bands (plan 22 · U5, part c).</summary>
    public static readonly Color MetropolisBlue = Rgb(86, 120, 168);

    /// <summary>The Battle Frontier's colours (plan 01 · M10, part b): the Tower's blue, the Castle's violet, the Factory's orange, the Arcade's magenta, the Hall's gold.</summary>
    public static readonly Color FrontierBlue = Rgb(58, 92, 170), CastleViolet = Rgb(124, 98, 170), FactoryOrange = Rgb(232, 140, 52),
        ArcadeMagenta = Rgb(214, 92, 150), HallGold = Rgb(214, 170, 72);

    /// <summary>The band of Alola's geothermal power plant (plan 23).</summary>
    public static readonly Color PlantOrange = Rgb(214, 104, 52);

    private static Color TileRoof(TileType roof) => roof switch
    {
        TileType.RoofRed => Red,
        TileType.RoofBlue => Rgb(70, 118, 214),
        _ => Teal
    };

    /// <summary>The colour of a Gym: its leader's type.</summary>
    public static Color GymColor(PokemonType? type) => type switch
    {
        PokemonType.Rock => Rgb(150, 128, 100),
        PokemonType.Grass => Rgb(92, 170, 96),
        PokemonType.Ghost => Rgb(124, 98, 170),
        PokemonType.Fighting => Rgb(204, 96, 72),
        PokemonType.Water => Rgb(72, 140, 214),
        PokemonType.Steel => Rgb(138, 150, 170),
        PokemonType.Ice => Rgb(126, 200, 220),
        PokemonType.Electric => Rgb(236, 196, 64),
        PokemonType.Poison => Rgb(150, 92, 178),
        PokemonType.Bug => Rgb(168, 184, 64),
        PokemonType.Fire => Rgb(222, 92, 54),
        PokemonType.Psychic => Rgb(220, 104, 160),
        PokemonType.Ground => Rgb(190, 134, 78),
        PokemonType.Dragon => Rgb(84, 88, 186),
        PokemonType.Flying => Rgb(128, 160, 220),
        PokemonType.Normal => Rgb(178, 164, 140),
        PokemonType.Dark => Rgb(86, 78, 96),
        PokemonType.Fairy => Rgb(236, 150, 190),
        _ =>Rgb(150, 128, 100)
    };

    // A Gym's type: what its building says, else its Leader's, read from the room behind its door
    private static PokemonType? LeadersType(BuildingInfo b)
    {
        if (b.Theme != null) return b.Theme;
        foreach (var (_, target) in b.Doors)
            if (target != null && Data.MapDatabase.Get(target) is { IsIndoors: true } room && room.ArenaType is { } type) return type;
        return null;
    }

    /// <summary>The colour of a hall's roof and entrance, by what it is.</summary>
    private static Color HallColor(string? sign) => sign switch
    {
        "CONTEST" => Rgb(214, 92, 150),
        "PAL PARK" => Rgb(96, 168, 104),
        "MARSH" => Rgb(116, 156, 84),
        "RIBBONS" => RibbonRose,
        "SAFARI" => Rgb(104, 150, 72),
        "TENT" => Rgb(206, 82, 66),
        _ => Rgb(214, 170, 72)
    };

    /// <summary>A town's house. <paramref name="roof"/> is the roof a hand-made map gives it; null takes the town's own.</summary>
    private static BuildingStyle House(Architecture town, Color? roof)
    {
        BuildingStyle Pitched(WallKind wall, Color own, RoofShape shape = RoofShape.Gable) =>
            new() { Wall = wall, Roof = shape, RoofColor = roof ?? own, Accent = roof ?? own, Home = true };

        return town switch
        {
            Architecture.City => new BuildingStyle
            {
                Wall = WallKind.Brick, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 2, Window = WindowKind.Sash,
                Home = true, Accent = roof ?? Rgb(74, 96, 150), Gear = RoofGear.Vents
            },
            Architecture.Plaster => Pitched(WallKind.Plaster, Red) with { Chimney = true, FlowerBoxes = true },
            Architecture.Clapboard => Pitched(WallKind.Clapboard, Red) with { Chimney = true, Shutters = true, FlowerBoxes = true },
            Architecture.Brick => Pitched(WallKind.Brick, Rgb(92, 94, 108)) with { Chimney = true },
            Architecture.Cottage => Pitched(WallKind.Clapboard, Rgb(226, 112, 140)) with { Shutters = true, FlowerBoxes = true },
            Architecture.HalfTimber => Pitched(WallKind.HalfTimber, Rgb(86, 128, 96)) with { Chimney = true },
            Architecture.Townhouse => Pitched(WallKind.Plaster, Rgb(150, 98, 150), RoofShape.Hip) with { Shutters = true },
            Architecture.Farm => Pitched(WallKind.Boards, Rgb(206, 170, 96)) with { Chimney = true },
            Architecture.Stone => Pitched(WallKind.Stone, Rgb(112, 124, 150)),
            Architecture.Marsh => Pitched(WallKind.Planks, Rgb(116, 156, 84), RoofShape.Hip) with { FlowerBoxes = true },
            Architecture.Harbour => Pitched(WallKind.Brick, Rgb(84, 104, 140)) with { Chimney = true },
            Architecture.Snow => Pitched(WallKind.Log, SnowRoof) with { Chimney = true, Accent = Rgb(96, 110, 140) },
            Architecture.Seaside => Pitched(WallKind.Stucco, Rgb(240, 150, 70), RoofShape.Hip) with { Gear = RoofGear.Solar },
            Architecture.Resort => Pitched(WallKind.Clapboard, Rgb(64, 170, 180), RoofShape.Hip) with { Shutters = true },
            Architecture.Evergreen => Pitched(WallKind.Log, Rgb(48, 116, 82)) with { Chimney = true, Shutters = true },
            Architecture.Granite => Pitched(WallKind.PaleStone, Rgb(122, 104, 86), RoofShape.Hip) with { Chimney = true },
            Architecture.Riverside => Pitched(WallKind.Clapboard, Rgb(62, 118, 196)) with { FlowerBoxes = true },
            Architecture.Portside => Pitched(WallKind.Stucco, Rgb(204, 78, 52)) with { Chimney = true },
            Architecture.Lilac => Pitched(WallKind.Plaster, Rgb(142, 112, 178), RoofShape.Hip) with { Shutters = true },
            Architecture.Wildwood => Pitched(WallKind.Boards, Rgb(198, 72, 142)) with { FlowerBoxes = true },
            Architecture.Breeze => Pitched(WallKind.Plaster, Rgb(78, 104, 150)) with { Chimney = true, FlowerBoxes = true },
            Architecture.Bayside => Pitched(WallKind.Boards, Rgb(196, 104, 72), RoofShape.Hip) with { Shutters = true },
            Architecture.OldTimber => Pitched(WallKind.Planks, Rgb(72, 80, 104), RoofShape.Hip),
            Architecture.Woodland => Pitched(WallKind.Log, Rgb(104, 72, 52)) with { Chimney = true },
            Architecture.Boulevard => Pitched(WallKind.Brick, Rgb(206, 164, 64), RoofShape.Hip) with { Shutters = true },
            Architecture.Heritage => Pitched(WallKind.Planks, Rgb(122, 58, 48), RoofShape.Hip),
            Architecture.Seaport => Pitched(WallKind.Plaster, Rgb(184, 66, 56)) with { Shutters = true },
            Architecture.Cliffside => Pitched(WallKind.PaleStone, Rgb(64, 132, 112)) with { Chimney = true },
            Architecture.Upland => Pitched(WallKind.Log, Rgb(94, 116, 70), RoofShape.Hip) with { Chimney = true },
            Architecture.Dragonstone => Pitched(WallKind.Stone, Rgb(52, 86, 132)) with { Chimney = true, Shutters = true },
            Architecture.Sapling => Pitched(WallKind.Boards, Rgb(112, 170, 76)) with { Chimney = true, FlowerBoxes = true },
            Architecture.Meadow => Pitched(WallKind.Clapboard, Rgb(92, 150, 206), RoofShape.Hip) with { Shutters = true },
            Architecture.Parkside => Pitched(WallKind.Plaster, Rgb(196, 150, 72), RoofShape.Hip) with { Chimney = true },
            Architecture.Quarry => Pitched(WallKind.PaleStone, Rgb(176, 82, 62)) with { Chimney = true },
            Architecture.Islet => Pitched(WallKind.Boards, Rgb(198, 164, 104), RoofShape.Hip) with { Shutters = true },
            Architecture.Wharf => Pitched(WallKind.Stucco, Rgb(52, 138, 150)) with { Shutters = true, FlowerBoxes = true },
            Architecture.Jade => Pitched(WallKind.Plaster, Rgb(112, 170, 138), RoofShape.Hip) with { FlowerBoxes = true },
            Architecture.Uptown => Pitched(WallKind.Brick, Rgb(222, 164, 44)) with { Shutters = true },
            Architecture.Cinder => Pitched(WallKind.PaleStone, Rgb(176, 56, 44), RoofShape.Hip) with { Chimney = true },
            Architecture.Dynamo => Pitched(WallKind.Stucco, Rgb(220, 182, 64), RoofShape.Hip) with { Shutters = true },
            Architecture.Glade => Pitched(WallKind.Plaster, Rgb(96, 140, 82)) with { Chimney = true, FlowerBoxes = true },
            Architecture.Hayloft => Pitched(WallKind.Log, Rgb(160, 74, 52)) with { Chimney = true, Shutters = true },
            Architecture.Isle => Pitched(WallKind.Stucco, Rgb(46, 150, 160), RoofShape.Hip) with { Shutters = true },
            Architecture.Spa => Pitched(WallKind.Clapboard, Rgb(214, 112, 48)) with { Chimney = true, Shutters = true },
            Architecture.Treetop => Pitched(WallKind.Boards, Rgb(84, 138, 70)) with { Shutters = true },
            Architecture.Starward => Pitched(WallKind.Stucco, Rgb(86, 150, 214), RoofShape.Hip) with { Shutters = true, FlowerBoxes = true },
            Architecture.Hillside => Pitched(WallKind.Stucco, Rgb(70, 104, 122)) with { Shutters = true },
            Architecture.Bellfield => Pitched(WallKind.Boards, Rgb(196, 112, 58)) with { Chimney = true, FlowerBoxes = true },
            Architecture.Dockyard => Pitched(WallKind.Brick, Rgb(104, 82, 124)) with { Chimney = true },
            // Castelia's few low buildings are panel blocks under flat roofs (its towers are BuildingKind.Tower's)
            Architecture.Metropolis => new BuildingStyle
            {
                Wall = WallKind.Panel, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 2, Window = WindowKind.Ribbon,
                Home = true, Accent = roof ?? MetropolisBlue, Gear = RoofGear.Vents
            },
            // Nimbasa's houses (plan 22 · U6): white clapboard under cherry-red gables with shutters, the funfair's colours
            Architecture.Funfair => Pitched(WallKind.Clapboard, Rgb(222, 64, 88)) with { Shutters = true },
            // Driftveil's (plan 22 · U6, part b): red brick under slate-blue gables with a chimney, the port's warehouses
            Architecture.Storehouse => Pitched(WallKind.Brick, Rgb(70, 96, 128)) with { Chimney = true },
            // Anville's (plan 22 · U6, part c): weathered boards under rust-red gables with a chimney, the railway town
            Architecture.Railyard => Pitched(WallKind.Boards, Rgb(150, 70, 48)) with { Chimney = true },
            // Mistralton's (plan 22 · U7): cream plaster under aviation-orange hips with flower boxes, the airfield town
            Architecture.Airfield => Pitched(WallKind.Plaster, Rgb(238, 134, 50), RoofShape.Hip) with { FlowerBoxes = true },
            // Opelucid's (plan 22 · U8, part b): pale panels under dragon-violet hips with ribbon windows, the modern city
            Architecture.Skyline => Pitched(WallKind.Panel, Rgb(104, 84, 164), RoofShape.Hip) with { Window = WindowKind.Ribbon },
            // Humilau's: white boards under lagoon-aqua gables with flower boxes, the houses on stilts over the sea
            Architecture.Stilts => Pitched(WallKind.Clapboard, Rgb(52, 176, 186)) with { FlowerBoxes = true },
            // Kalos (plan 23 · Z1): Vaniville's cream stucco under slate-blue gables, Aquacorde's pale stone under terracotta hips
            Architecture.Hamlet => Pitched(WallKind.Stucco, Rgb(78, 96, 134)) with { Shutters = true, FlowerBoxes = true },
            Architecture.Canalside => Pitched(WallKind.PaleStone, Rgb(190, 96, 64), RoofShape.Hip) with { Shutters = true, FlowerBoxes = true },
            // Lumiose (plan 23 · Z2): blocks of cream stone three storeys high under steep slate roofs, with sash windows,
            // iron balconies and chimneys, the city of boulevards
            Architecture.Lumiose => Pitched(WallKind.PaleStone, Rgb(76, 86, 108), RoofShape.Hip) with
            {
                Storeys = 3, Window = WindowKind.Sash, Balconies = true, Steep = true, Chimney = true, Accent = roof ?? Rgb(44, 52, 70)
            },
            // Cyllage (plan 23 · Z2, second part): white stucco under sun-baked ochre hips with shutters and flower boxes,
            // the seaside town of terraces on the cliffs
            Architecture.Cyllage => Pitched(WallKind.Stucco, Rgb(204, 142, 66), RoofShape.Hip) with { Shutters = true, FlowerBoxes = true },
            // Alola (plan 23 · Z5): Iki Town's weathered boards under thatch-brown hips, Hau'oli's pastel clapboard under coral hips
            Architecture.Islander => Pitched(WallKind.Boards, Rgb(146, 112, 70), RoofShape.Hip) with { Shutters = true },
            Architecture.Shoreline => Pitched(WallKind.Clapboard, Rgb(226, 120, 104), RoofShape.Hip) with { FlowerBoxes = true },
            Architecture.Crater =>Pitched(WallKind.PaleStone, Rgb(46, 96, 168), RoofShape.Hip) with { Shutters = true },
            Architecture.Raft => Pitched(WallKind.Log, Rgb(206, 166, 92)) with { Shutters = true },
            Architecture.Bloomstone => Pitched(WallKind.PaleStone, Rgb(190, 92, 132), RoofShape.Hip) with { FlowerBoxes = true },
            // Unova's old roads (plan 22 · U10, part h)
            Architecture.Seabreeze => Pitched(WallKind.Plaster, Rgb(62, 140, 120)) with { Chimney = true, FlowerBoxes = true },
            Architecture.Plaza => Pitched(WallKind.Stucco, Rgb(176, 72, 56), RoofShape.Hip) with { Shutters = true },
            Architecture.Teahouse => Pitched(WallKind.Brick, Rgb(54, 104, 72), RoofShape.Hip) with { Shutters = true, FlowerBoxes = true },
            Architecture.Gallery => Pitched(WallKind.Brick, Rgb(156, 66, 46)) with { Chimney = true },
            Architecture.Mire => Pitched(WallKind.Planks, Rgb(108, 116, 100), RoofShape.Hip) with { Chimney = true },
            // Hisui (plan 23 · Z17): Jubilife Village's half-timbered houses under slate-grey gables
            Architecture.Hisuian => Pitched(WallKind.HalfTimber, Rgb(84, 90, 104)) with { Shutters = true, Chimney = true },
            // Black City's blocks: Castelia's panel blocks in the dark, their ribbon windows lit
            Architecture.Nightfall => new BuildingStyle
            {
                Wall = WallKind.DarkPanel, Roof = RoofShape.Flat, RoofColor = Rgb(66, 62, 82), Storeys = 2, Window = WindowKind.Ribbon, Band = true,
                Home = true, Accent = roof ?? Rgb(52, 48, 72), Gear = RoofGear.Vents
            },
            // Galar (plan 33 · GL1): grey field stone under dark slate gables, a chimney and flower boxes, the cottages of
            // the far south, at the open world's metre scale
            Architecture.Galar => Pitched(WallKind.Stone, Rgb(70, 76, 92)) with { Chimney = true, FlowerBoxes = true },
            // The hub (plan 41 · EG1): warm pale stone under harbour-blue gables with shutters and flower boxes
            Architecture.Crossroads => Pitched(WallKind.PaleStone, Rgb(52, 98, 156)) with { Shutters = true, FlowerBoxes = true },
            // Paldea (plan 34 · PD1): whitewashed stucco under terracotta tiles, shutters and flower boxes, the villages and the old
            // city of the sunny south-west, at the open world's metre scale
            Architecture.Paldea => Pitched(WallKind.Stucco, Rgb(186, 92, 58), RoofShape.Hip) with { Shutters = true, FlowerBoxes = true },
            // Carpathia (plan 46 · CP17; style guide, the towns' rows): the plateau's painted walls under steep gables with
            // eyes, the castle village's render, the north's dark logs under shingles, the monastery villages' white walls
            // under deep shingle hips, the capital's ornate stucco under zinc patina, the delta's whitewash under reed
            // thatch, and the coast's resort blocks
            Architecture.Plateau => Pitched(WallKind.Painted, Rgb(176, 78, 52)) with { Steep = true, Gear = RoofGear.Eyes },
            Architecture.Castle => Pitched(WallKind.Render, CastleRoof) with { Steep = true, Chimney = true },
            Architecture.Wooden => Pitched(WallKind.DarkLog, ShingleRoof) with { Steep = true, Chimney = true },
            Architecture.Monastery => Pitched(WallKind.Stucco, ShingleRoof, RoofShape.Hip) with { DeepEaves = true, Shutters = true, Accent = roof ?? Rgb(52, 92, 168) },
            Architecture.Capital => Pitched(WallKind.Ornate, Rgb(104, 130, 124), RoofShape.Hip) with
            {
                Storeys = 3, Window = WindowKind.Sash, Chimney = true, Accent = roof ?? Rgb(70, 90, 88)
            },
            Architecture.Delta => Pitched(WallKind.Whitewash, ReedRoof, RoofShape.Hip) with { DeepEaves = true, Shutters = true, Accent = roof ?? Rgb(56, 112, 196) },
            Architecture.Coast => new BuildingStyle
            {
                Wall = WallKind.Stucco, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 4, Window = WindowKind.Sash, Balconies = true,
                Band = true, Home = true, Accent = roof ?? Rgb(46, 132, 178), Gear = RoofGear.Vents
            },
            // The Lumiose era (plan 23 · Z21): Lumiose's blocks rebuilt, pale stone under steep verdigris hips with a band of
            // new render and iron balconies
            Architecture.LumioseRebuilt => Pitched(WallKind.PaleStone, Rgb(86, 140, 124), RoofShape.Hip) with
            {
                Storeys = 3, Window = WindowKind.Sash, Balconies = true, Steep = true, Band = true, Accent = roof ?? Rgb(52, 92, 84)
            },
            _ => Pitched(WallKind.Planks, Teal) with { Chimney = true, Shutters = true, FlowerBoxes = true }
        };
    }

    /// <summary>The cream the plateau's clock tower is painted.</summary>
    private static readonly Color PlateauTower = new(224, 204, 164, 255);

    /// <summary>The width of an entrance block that carries a name: room for the letters at double size.</summary>
    private static int PortalFor(string? text, int least = 52) => text == null ? least : Math.Max(least, Pix.TextWidth(text, 2) + 12);

    /// <summary>The style of a building: public buildings look the same in every town, houses follow the town.</summary>
    public static BuildingStyle StyleOf(BuildingInfo b, Architecture mapTown, bool grown = false) =>
        grown ? BaseStyleOf(b, mapTown) with { Grown = true } : BaseStyleOf(b, mapTown);

    private static BuildingStyle BaseStyleOf(BuildingInfo b, Architecture mapTown)
    {
        var town = b.Town ?? mapTown;
        bool placed = b.Model.Length > 0;
        // A hand-made map colours its houses' roofs by its roof tiles; a building of the world follows its town
        var house = House(town, placed || b.TownsRoof ? null : TileRoof(b.RoofTile));
        bool snowy = placed && town == Architecture.Snow;

        var shop = new BuildingStyle { Wall = WallKind.Plaster, Roof = RoofShape.Hip, Window = WindowKind.Shop, GlassDoor = true, Portal = 52 };
        var block = new BuildingStyle { Wall = WallKind.Panel, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 2, Window = WindowKind.Ribbon, GlassDoor = true };
        var brickBlock = new BuildingStyle
        {
            Wall = WallKind.Brick, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Sash,
            Balconies = true, Home = true, Accent = Rgb(74, 96, 150), Gear = RoofGear.Vents
        };

        var style = b.Kind switch
        {
            BuildingKind.PokemonCenter => shop with { RoofColor = snowy ? SnowRoof : Rgb(238, 104, 58), Sign = SignKind.Center, Accent = Rgb(226, 72, 62) },
            BuildingKind.PokeMart => shop with { RoofColor = snowy ? SnowRoof : Rgb(66, 122, 222), Sign = SignKind.Mart, Accent = Rgb(58, 108, 214) },
            // The plateau's lab and its clock tower are in the town's own style (plan 46; style guide, "Kinds of building"):
            // a painted house under the steep eyed gable with the lab's sign, and a cream tower with a clock and a steep cap
            BuildingKind.Lab when town == Architecture.Plateau => House(Architecture.Plateau, null) with
            {
                Home = false, Sign = SignKind.Lab, Portal = 52, GlassDoor = true, Chimney = true, Accent = Rgb(36, 150, 172)
            },
            BuildingKind.Lab => shop with { RoofColor = Rgb(48, 178, 198), Sign = SignKind.Lab, Accent = Rgb(36, 150, 172) },
            BuildingKind.School => new BuildingStyle
            {
                Wall = WallKind.Brick, Roof = RoofShape.Gable, RoofColor = Rgb(92, 110, 156), Window = WindowKind.Sash,
                Sign = SignKind.School, Portal = 84, Accent = Rgb(74, 96, 150), Chimney = true
            },
            // The head offices of the old regions, found at their doors: towers of glass and pale panels, a band and a mast
            BuildingKind.Office when b.TownsRoof && b.Sign is "SILPH CO" or "DEVON" or "SPACE" => block with
            {
                Band = true, Accent = b.Sign switch { "SILPH CO" => Rgb(58, 122, 196), "DEVON" => Rgb(196, 92, 62), _ => Rgb(66, 82, 150) },
                Gear = b.Sign == "SPACE" ? RoofGear.Dish | RoofGear.Mast | RoofGear.Vents : RoofGear.Vents | RoofGear.Skylight | RoofGear.Mast
            },
            BuildingKind.Office => block with { Sign = SignKind.Poketch, Accent = Rgb(40, 150, 150), Gear = RoofGear.Vents | RoofGear.Skylight },
            BuildingKind.TvStation => block with { Storeys = 3, Sign = SignKind.Tv, Accent = Rgb(214, 72, 96), Gear = RoofGear.Vents | RoofGear.Mast | RoofGear.Dish },
            BuildingKind.Terminal => block with { Sign = SignKind.Globe, Accent = Rgb(70, 136, 232), Gear = RoofGear.Globe | RoofGear.Skylight },
            BuildingKind.Apartments => town switch
            {
                Architecture.Brick => brickBlock with { Balconies = false, Accent = Rgb(92, 94, 108) },
                Architecture.Townhouse => brickBlock with { Wall = WallKind.Plaster, Accent = Rgb(150, 98, 150) },
                // Black City's dark blocks are its houses' slate, three storeys high (plan 22 · U10, the last part)
                Architecture.Nightfall => house with { Storeys = 3 },
                _ => brickBlock
            },

            // Castelia's Gym is flat on top as the city's blocks are: its block runs deep behind the front, and a hip roof
            // over it was a slope of tiles as wide as the street
            BuildingKind.Gym when town == Architecture.Metropolis => shop with
            {
                Roof = RoofShape.Flat, RoofColor = GymColor(LeadersType(b)), Accent = PixelCanvas.Shadow(GymColor(LeadersType(b)), 0.12f),
                Sign = SignKind.Text, SignText = "GYM", Portal = 84, Gear = RoofGear.Vents
            },
            BuildingKind.Gym => shop with
            {
                RoofColor = snowy ? SnowRoof : GymColor(LeadersType(b)), Accent = PixelCanvas.Shadow(GymColor(LeadersType(b)), 0.12f),
                Sign = SignKind.Text, SignText = "GYM", Portal = 84
            },
            // The lodges either side of the Battle Frontier's gate: pale stone under the Frontier's blue
            BuildingKind.Gate when b.Model == "d32_s05" => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Hip, RoofColor = FrontierBlue, Window = WindowKind.Shop, Accent = FrontierBlue
            },
            BuildingKind.Gate => new BuildingStyle
            {
                Wall = WallKind.Stone, Roof = RoofShape.Hip, RoofColor = Rgb(104, 146, 122), Window = WindowKind.Shop,
                GlassDoor = true, Accent = Rgb(84, 124, 104)
            },
            BuildingKind.Museum => block with { Wall = WallKind.Stone, Window = WindowKind.Arched, Accent = Rgb(120, 98, 84), Gear = RoofGear.Skylight },
            BuildingKind.Library => brickBlock with { Balconies = false, Home = false, GlassDoor = true, Accent = Rgb(84, 104, 140) },
            // A shop is its town's house with its name over the door; a store of several storeys is a block
            // (and Black City's market stalls are its slate with a shop's glass, plan 22 · U10, the last part)
            BuildingKind.Shop when town == Architecture.Nightfall => house with { Home = false, GlassDoor = true, Window = WindowKind.Shop },
            // A game corner under a roof of magenta, a department store with a band to each storey
            BuildingKind.Shop when b.Sign == "GAMES" => shop with { RoofColor = ArcadeMagenta, Accent = PixelCanvas.Shadow(ArcadeMagenta, 0.12f), Portal = 84 },
            BuildingKind.Shop when b.TownsRoof && b.Sign == "STORE" => block with { Band = true, Accent = Rgb(214, 96, 72), Gear = RoofGear.Vents | RoofGear.Skylight },
            BuildingKind.Shop => b.Storeys >= 3
                ? block with { Accent = Rgb(214, 96, 72), Gear = RoofGear.Vents | RoofGear.Skylight }
                : house.Pitched ? house with { Home = false, Portal = 52, Chimney = false } : block with { Accent = house.Accent },
            BuildingKind.Hotel => House(Architecture.Resort, null) with { Home = false, Portal = 52, GlassDoor = true },
            // The Ribbon Syndicate is the Resort's white boards under a roof of its own rose, with a veranda across its front
            BuildingKind.Hall when b.Sign == "RIBBONS" => House(Architecture.Resort, null) with
            {
                Home = false, Portal = 84, GlassDoor = true, Window = WindowKind.Shop, Shutters = false, Veranda = true,
                RoofColor = RibbonRose, Accent = PixelCanvas.Shadow(RibbonRose, 0.1f)
            },
            // The Battle Frontier's four halls, each its own (style guide, "Kinds of building"): a keep of grey stone
            // behind battlements with a turret at each front corner; a great hall of pale stone under gold; a works of
            // sheet metal with its stacks and a band of orange; and a white hall of glass with a band of magenta
            // The station of Nimbasa's Ferris wheel (style guide, "The great wheel"): one low storey under a flat roof the wheel stands on
            BuildingKind.Hall when b.Model == FerrisWheel.Model => block with
            {
                Wall = WallKind.PaleStone, Storeys = 1, Window = WindowKind.Shop, Band = true, Accent = Rgb(214, 84, 128), Portal = 84
            },
            BuildingKind.Hall when b.Model == "d32_s01" => new BuildingStyle
            {
                Wall = WallKind.Stone, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Slit, Band = true,
                Accent = CastleViolet, Gear = RoofGear.Battlements | RoofGear.Turrets
            },
            BuildingKind.Hall when b.Model == "d32_s02" => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Hip, RoofColor = HallGold, Storeys = 2, Window = WindowKind.Arched, GlassDoor = true,
                Portal = 84, Accent = PixelCanvas.Shadow(HallGold, 0.1f)
            },
            BuildingKind.Hall when b.Model is "d32_s03" or "d31_s02" => new BuildingStyle
            {
                // (Dark panels, not sheet metal: a ribbon of glass and a band across metal's ribs leave rows of lone texels)
                Wall = WallKind.DarkPanel, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Ribbon, SlidingDoor = true,
                Band = true, Accent = FactoryOrange, Gear = RoofGear.Vents | RoofGear.Stack
            },
            BuildingKind.Hall when b.Model == "d32_s04" => block with
            {
                Storeys = 3, Window = WindowKind.Shop, Band = true, Accent = ArcadeMagenta, Gear = RoofGear.Skylight | RoofGear.Globe
            },
            // Carpathia's castle on its crag (plan 46 · CP17): the village's render four storeys high under a steep hip of its
            // brown-red tiles, arched windows, a tower at each front corner under a cap of the same tiles, no entrance block
            BuildingKind.Hall when town == Architecture.Castle => new BuildingStyle
            {
                Wall = WallKind.Render, Roof = RoofShape.Hip, Steep = true, RoofColor = CastleRoof, Storeys = 4, Window = WindowKind.Slit,
                Accent = CastleRoof, Gear = RoofGear.Turrets
            },
            // Carpathia's capital (plan 46 · CP24): its domed hall (Voioasa's opera), ornate stucco three storeys high under a
            // flat roof with the cupola over its middle, arched windows and the patina's band
            BuildingKind.Hall when town == Architecture.Capital => new BuildingStyle
            {
                Wall = WallKind.Ornate, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Arched, GlassDoor = true,
                Band = true, Portal = 84, Accent = Rgb(70, 90, 88), Gear = RoofGear.Cupola
            },
            BuildingKind.Hall => shop with { RoofColor = HallColor(b.Sign), Accent = PixelCanvas.Shadow(HallColor(b.Sign), 0.1f), Portal = 84 },
            // Carpathia's churches (plan 46 · CP17): the wooden north's of logs under a steep shingle gable with its belfry
            // and needle spire, and the painted monastery's fresco under a steep shingle hip with its drum tower
            BuildingKind.Chapel when town == Architecture.Wooden => new BuildingStyle
            {
                Wall = WallKind.DarkLog, Roof = RoofShape.Gable, Steep = true, PitchDegrees = 36f, DeepEaves = true, RoofColor = ShingleRoof, Storeys = 2, Window = WindowKind.Arched,
                Accent = ShingleRoof, Gear = RoofGear.Needle
            },
            BuildingKind.Chapel when town == Architecture.Monastery => new BuildingStyle
            {
                Wall = WallKind.Fresco, Roof = RoofShape.Hip, Steep = true, PitchDegrees = 30f, DeepEaves = true, RoofColor = ShingleRoof, Storeys = 2,
                Window = WindowKind.None, Accent = Rgb(52, 92, 168), Gear = RoofGear.Drum
            },
            BuildingKind.Chapel => new BuildingStyle
            {
                Wall = WallKind.Stone, Roof = RoofShape.Gable, RoofColor = Rgb(92, 104, 140), Storeys = 2, Window = WindowKind.Arched,
                RoseWindow = true, Steep = true, Gear = RoofGear.Spire, Accent = Rgb(92, 104, 140)
            },
            BuildingKind.Temple => new BuildingStyle
            {
                Wall = WallKind.OldStone, Roof = RoofShape.Flat, RoofColor = SnowRoof, Storeys = 2, Window = WindowKind.Arched,
                Accent = Rgb(120, 124, 142)
            },
            BuildingKind.Shrine => new BuildingStyle
            {
                Wall = WallKind.Boards, Roof = RoofShape.Hip, RoofColor = Rgb(120, 74, 66), Window = WindowKind.None,
                DeepEaves = true, Accent = Rgb(120, 74, 66)
            },
            // The Battle Tower: pale stone, four stages as wide as nine tiles stepping in, a band of the Frontier's blue
            // round each and arched windows that burn all night, a lantern room on the last and a cap of blue slate
            BuildingKind.Tower when b.Model == "d31_s01" => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Flat, RoofColor = FrontierBlue, Window = WindowKind.Arched, GlassDoor = true,
                Band = true, Accent = FrontierBlue, Shaft = 288, StageCount = 4, Gear = RoofGear.Beacon
            },
            // Castelia City's skyscrapers (plan 22 · U5, part c): a ground stage of pale panels as wide as the block, a
            // shaft of three stages stepping in, ribbon windows that burn all night and a band of steel blue round each
            // stage's top, and a flat top with vents, no cap
            BuildingKind.Tower when town == Architecture.Metropolis => new BuildingStyle
            {
                Wall = WallKind.Panel, Roof = RoofShape.Flat, RoofColor = FlatGrey, Window = WindowKind.Ribbon, GlassDoor = true,
                Band = true, Accent = MetropolisBlue, Shaft = 160, StageCount = 3, FlatTop = true, Gear = RoofGear.Vents
            },
            // The Black Tower (plan 22 · U10, the last part): Castelia's shaft in Black City's slate under its night grey
            BuildingKind.Tower when town == Architecture.Nightfall => new BuildingStyle
            {
                Wall = WallKind.DarkPanel, Roof = RoofShape.Flat, RoofColor = Rgb(66, 62, 82), Window = WindowKind.Ribbon, GlassDoor = true,
                Band = true, Accent = Rgb(52, 48, 72), Shaft = 160, StageCount = 3, FlatTop = true, Gear = RoofGear.Vents
            },
            // The castle's keep (plan 46 · CP17): render, slit windows, a cap of the village's brown-red tiles (before
            // Lavender's, which takes every tower with no model, as an open map's are)
            BuildingKind.Tower when town == Architecture.Castle => new BuildingStyle
            {
                Wall = WallKind.Render, Roof = RoofShape.Flat, RoofColor = CastleRoof, Window = WindowKind.Slit, Accent = CastleRoof, StageCount = 2
            },
            BuildingKind.Tower when town == Architecture.Plateau => new BuildingStyle
            {
                Wall = WallKind.Painted, WallTint = PlateauTower, Roof = RoofShape.Flat, RoofColor = Rgb(176, 78, 52), Window = WindowKind.Arched,
                Accent = Rgb(176, 78, 52), Band = true, Steep = true, StageCount = 2, Gear = RoofGear.Clock
            },
            // Lavender Town's Pokémon Tower (plan 19 · K5): grey stone under a lilac cap, the town's own colour, its narrow
            // windows arched as a chapel's
            BuildingKind.Tower when string.IsNullOrEmpty(b.Model) => new BuildingStyle
            {
                Wall = WallKind.OldStone, Roof = RoofShape.Flat, RoofColor = Rgb(142, 112, 178), Window = WindowKind.Arched,
                Accent = Rgb(142, 112, 178), Band = true
            },
            BuildingKind.Tower => new BuildingStyle { Wall = WallKind.Stone, Roof = RoofShape.Flat, RoofColor = Rgb(92, 104, 140), Window = WindowKind.Slit, Accent = Rgb(92, 104, 140) },
            BuildingKind.Lighthouse => new BuildingStyle { Wall = WallKind.Stucco, Roof = RoofShape.Flat, RoofColor = Red, Window = WindowKind.Slit, Accent = Rgb(214, 72, 62) },
            // An observatory (style guide, "Kinds of building"): a low storey of pale stone with a slate band; its drum and
            // white dome are BuildingModels.Dome's
            BuildingKind.Observatory => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Flat, RoofColor = FlatGrey, Window = WindowKind.Arched, Band = true,
                Accent = Rgb(112, 126, 148)
            },
            BuildingKind.Factory => new BuildingStyle
            {
                Wall = WallKind.Metal, Roof = RoofShape.Flat, RoofColor = FlatGrey, Window = WindowKind.None, SlidingDoor = true,
                Accent = Rgb(88, 104, 132), Gear = b.Model == "d4_s01" ? RoofGear.Vents | RoofGear.Stack : RoofGear.Vents
            },
            // Snowpoint's harbour has a storehouse of logs under snow, with barn doors and a loft door with a hoist over them
            BuildingKind.Warehouse => new BuildingStyle
            {
                Wall = snowy ? WallKind.Log : WallKind.Metal, Roof = RoofShape.Gable, RoofColor = snowy ? SnowRoof : MetalRoof,
                Window = WindowKind.None, SlidingDoor = true, Loft = snowy, Accent = Rgb(88, 104, 132)
            },
            // The capital's palace (plan 46 · CP24): ornate stucco three storeys high under the patina's hip, arched windows
            BuildingKind.Mansion when town == Architecture.Capital => new BuildingStyle
            {
                Wall = WallKind.Ornate, Roof = RoofShape.Hip, RoofColor = Rgb(104, 130, 124), Storeys = 3, Window = WindowKind.Arched,
                GlassDoor = true, Portal = 84, Accent = Rgb(70, 90, 88)
            },
            BuildingKind.Mansion => new BuildingStyle
            {
                // The Old Chateau in Eterna Forest is the same house gone to ruin: a roof of dark slate
                Wall = WallKind.Plaster, Roof = RoofShape.Hip, RoofColor = b.Model == "d3_s01" ? Rgb(62, 58, 76) : Rgb(88, 98, 126), Storeys = 2,
                Window = WindowKind.Arched, Portal = 84, Accent = b.Model == "d3_s01" ? Rgb(84, 70, 92) : Rgb(88, 98, 126)
            },
            BuildingKind.Galactic => new BuildingStyle
            {
                Wall = WallKind.DarkPanel, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Slit, GlassDoor = true,
                Band = true, Sign = SignKind.Galactic, Accent = Rgb(232, 204, 76),
                Gear = b.Model == "c7_s03" ? RoofGear.Spikes | RoofGear.Dish : RoofGear.Spikes
            },
            // Johto's League on the Indigo Plateau (plan 20 · J10, part b): one building, its Center within
            BuildingKind.League when b.Model == "pke_league" => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Hip, RoofColor = Rgb(176, 52, 60), Storeys = 2, Window = WindowKind.Arched,
                GlassDoor = true, Sign = SignKind.Text, SignText = "LEAGUE", Portal = 84, Accent = Rgb(214, 178, 84)
            },
            // Hoenn's League at the top of Ever Grande City (plan 21 · H9): a hall of pale stone with its Center inside,
            // found at its door, under a deep blue hip roof with its name over the door
            // Unova's League on its plaza (plan 22 · U12): a hall of pale stone stepped back in two tiers, violet's band and accent,
            // its name over glass doors (style guide, "Kinds of building")
            BuildingKind.League when b.Model == "c09_league" => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Arched, GlassDoor = true,
                Band = true, Sign = SignKind.Text, SignText = "LEAGUE", Portal = 84, Accent = Rgb(98, 74, 150), Tiers = 2
            },
            BuildingKind.League when town == Architecture.Bloomstone => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Hip, RoofColor = Rgb(52, 84, 160), Storeys = 2, Window = WindowKind.Arched,
                GlassDoor = true, Sign = SignKind.Text, SignText = "LEAGUE", Portal = 84, Accent = Rgb(214, 178, 84)
            },
            BuildingKind.League => new BuildingStyle
            {
                Wall = WallKind.PaleStone, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 3, Window = WindowKind.Arched, GlassDoor = true,
                Band = true, Sign = SignKind.Center, Accent = Rgb(196, 60, 70), Tiers = 2
            },
            // Alola's Battle Tree (plan 23): a hall of logs grown into a great tree, its trunk round the door and its crown
            // over the roof (style guide, "Kinds of building")
            BuildingKind.BattleTree => new BuildingStyle
            {
                Wall = WallKind.Log, Roof = RoofShape.Flat, RoofColor = Rgb(62, 128, 68), Storeys = 2, Window = WindowKind.Arched,
                Accent = Rgb(116, 80, 54), Gear = RoofGear.GreatTree
            },
            // Alola's geothermal power plant on Blush Mountain: pale panels with a band of plant orange, its name on the
            // cornice, pipes along its front and its roof, and a cooling tower and two stacks toward the roof's front
            // (RoofGear.Cooling: the Battle Factory's stacks stand at the back, out of the field's sight from the door)
            BuildingKind.PowerPlant => new BuildingStyle
            {
                Wall = WallKind.Panel, Roof = RoofShape.Flat, RoofColor = FlatGrey, Storeys = 2, Window = WindowKind.Ribbon, SlidingDoor = true,
                Band = true, Accent = PlantOrange, Sign = SignKind.Text, SignText = "POWER PLANT",
                Gear = RoofGear.Vents | RoofGear.Pipes | RoofGear.Cooling
            },
            _ => house
        };
        // The plateau's painted walls: a pastel to a house, by where it stands
        if (style.Wall == WallKind.Painted && style.WallTint == null) style = style with { WallTint = PaintedTint(b.X0, b.Y0) };

        // Storeys: what the model's catalogue entry says; else by how tall the model stands; else the style's own
        // (a tower's stages stand on a ground stage of one storey)
        int storeys = b.Kind is BuildingKind.Tower or BuildingKind.Lighthouse ? 1
            : b.Storeys > 0 ? b.Storeys
            : b.Height <= 0f ? style.Storeys
            : style.Pitched ? (b.Height >= 5.4f ? Math.Max(2, style.Storeys) : style.Storeys)
            : Math.Clamp(1 + (int)MathF.Round((b.Height - 3.8f) / 1.95f), 1, 6);

        // A wing is the same walls and roof, plain: no entrance, no name, nothing on its roof but vents
        if (b.Annex)
            return style with
            {
                Storeys = 1, Sign = SignKind.None, SignText = null, Portal = 0, Chimney = false, RoseWindow = false, Tiers = 0,
                Gear = style.Gear & RoofGear.Vents, SlidingDoor = false
            };

        string? text = b.Sign ?? style.SignText;
        // An office is the Pokétch Company's unless the catalogue names it otherwise (plan 20 · J15, part l: Silph Co.'s
        // head office had worn the Pokétch Company's name)
        var sign = text != null && style.Sign == SignKind.None ? SignKind.Text
            : b.Sign != null && style.Sign == SignKind.Poketch ? SignKind.Text
            : style.Sign;
        int portal = style.Portal;
        if (portal > 0 && sign == SignKind.Text) portal = Math.Min(PortalFor(text, portal), FrontWidth(b) - 8);
        return style with { Storeys = storeys, SignText = text, Sign = sign, Portal = portal };
    }
}
