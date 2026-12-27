using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Furniture and wall decorations for rooms (style guide, "Rooms"): boxes whose every visible face is painted
/// pixel art, with plants and vases as sprites on cards. Measured in texels from the north-west corner of the
/// prop's first tile: x east, z south, heights in screen rows. No GPU calls.
/// </summary>
internal static class PropModels
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Tone Wood = Tone.Of(184, 126, 78);
    private static readonly Tone WoodLight = Tone.Of(214, 160, 104);
    private static readonly Tone WoodDark = Tone.Of(128, 86, 56);
    private static readonly Tone Enamel = Tone.Of(236, 238, 244, 250, 250, 252, 196, 200, 214);
    private static readonly Tone Cream = Tone.Of(236, 228, 208, 248, 242, 226, 200, 188, 164);
    private static readonly Tone Steel = Tone.Of(196, 200, 210, 226, 230, 238, 146, 152, 170);
    private static readonly Tone Casing = Tone.Of(186, 192, 210, 214, 220, 234, 138, 146, 170);
    private static readonly Tone Dark = Tone.Of(66, 68, 84, 98, 102, 122, 44, 44, 58);
    private static readonly Tone RedFabric = Tone.Of(214, 96, 84);
    private static readonly Tone BlueFabric = Tone.Of(116, 150, 216);
    private static readonly Tone CenterRed = Tone.Of(226, 92, 100);
    private static readonly Tone MartBlue = Tone.Of(80, 128, 216);
    private static readonly Tone LabBlue = Tone.Of(150, 160, 186);
    private static readonly Color Ink = Rgb(52, 44, 62);
    private static readonly Color ScreenBlue = Rgb(96, 166, 236);
    private static readonly Color ScreenDeep = Rgb(52, 110, 206);
    private static readonly Color ScreenLine = Rgb(190, 230, 252);
    private static readonly Color Leaf = Rgb(60, 146, 76);
    private static readonly Color LeafLight = Rgb(106, 196, 98);
    private static readonly Color LeafDark = Rgb(36, 110, 62);

    /// <summary>Height of a room's walls in texels.</summary>
    public const int WallHeight = 80;

    /// <summary>Height of a room's inner walls in texels: cut away like the front wall, down to the wainscot.</summary>
    public const int InnerWallHeight = 28;

    public static void Build(KitBuilder kit, Prop p, Map map)
    {
        kit.Origin = new Vector3(p.X, Relief.At(map, p.X + p.Width / 2f, p.Y + p.Depth / 2f), p.Y);
        int w = p.Width * 32, d = p.Depth * 32;
        // A room that is stood in has its furniture modelled (style guide, "Rooms in the round")
        if (kit.Sheet.FineBy > 1 && OpenWorld.OpenMonumentArt.BuildRoomPiece(kit, p, map)) return;
        // The museum's cases, the Game Corner's machines and the Villa's own pieces (plan 06 · R16b)
        if (PastimeArt.Builds(p))
        {
            PastimeArt.Build(kit, p, map);
            return;
        }
        // The workshop's workbench (plan 39 · CR1)
        if (WorkshopArt.Builds(p))
        {
            WorkshopArt.Build(kit, p, map);
            return;
        }
        // The Laurel Gallery's plinths (plan 41 · EG2)
        if (HubArt.Builds(p))
        {
            HubArt.Build(kit, p, map);
            return;
        }
        // The training hall's targets and mats (plan 36 · TR2)
        if (TrainingArt.Builds(p))
        {
            TrainingArt.Build(kit, p, map);
            return;
        }
        // The clothing floors' fittings (plan 47 · WD7a, second sitting)
        if (StoreArt.Builds(p))
        {
            StoreArt.Build(kit, p, map);
            return;
        }
        // The rooms of Voioasa's palace (plan 46 · CP26)
        if (PalaceArt.Builds(p))
        {
            PalaceArt.Build(kit, p, map);
            return;
        }
        // A secret base's decorations (plan 21 · H10)
        if (DecorationArt.Builds(p))
        {
            DecorationArt.Build(kit, p, map);
            return;
        }
        switch (p.Type)
        {
            // What has no furniture of its own is built as the towns build it: a Gym rebuilt to the original's plan
            // (plan 01 · M9) has hedges, trees in tubs, fountains and flower beds
            default: Landmarks.Add(kit, map, p, new MeshBuilder()); break;
            // (built of brass where the room is stood in, OpenMonumentArt.Keep; a dais alone in a doll's house)
            case PropType.Orrery: kit.Box(4, w * 32 - 4, 4, d * 32 - 4, 0, 6, kit.Face("orrery.dais", w * 32 - 8, d * 32 - 8, c => c.Rect(0, 0, w * 32 - 8, d * 32 - 8, new Color(206, 164, 80, 255))), kit.Face("orrery.edge", w * 32 - 8, 6, c => c.Rect(0, 0, w * 32 - 8, 6, new Color(150, 108, 50, 255)))); break;
            case PropType.Table: Table(kit, w, d, map.Interior == InteriorStyle.House); break;
            case PropType.Chair: Chair(kit, p, map); break;
            case PropType.Sofa: Sofa(kit, p, map, w, d); break;
            case PropType.Bookshelf: Bookshelf(kit); break;
            case PropType.Television: Television(kit); break;
            case PropType.Plant: kit.Sprite(kit.Face("plant", 28, 46, PaintPlant), 16, 18); break;
            case PropType.Fridge: Fridge(kit); break;
            case PropType.KitchenCounter: Kitchen(kit, stove: false); break;
            case PropType.Stove: Kitchen(kit, stove: true); break;
            case PropType.Stairs: Stairs(kit, d); break;
            case PropType.Counter: Counter(kit, w, d, map.Interior == InteriorStyle.PokemonCenter, StoreArt.IsStore(map.Hall) ? StoreArt.Of(map.Hall) : null); break;
            case PropType.HealingMachine: HealingMachine(kit); break;
            case PropType.Bench: Bench(kit, w); break;
            case PropType.StoreShelf: StoreShelf(kit, w, againstWall: p.Y <= map.RoomCorner().Back); break;
            case PropType.LabDesk: LabDesk(kit, w); break;
            case PropType.Bed: Bed(kit, d); break;
            case PropType.Computer: BuildPc(kit, p.X, p.Y, IsTerminal(map, p.X, p.Y)); break;
            case PropType.LabMachine: LabMachine(kit, d, facesEast: p.X <= map.RoomCorner().Left, facesWest: p.X + p.Width >= map.Width - 1); break;
            case PropType.Rug: Rug(kit, w, d, map.Interior == InteriorStyle.PokemonCenter); break;
            case PropType.Window: Window(kit, w, HouseLooks.Of(map)); break;
            // A winner's painting hung in the Lilycove Museum's gallery (plan 21 · H11, part f) is the contest's own
            case PropType.Painting when p.Model.StartsWith("contest:", StringComparison.Ordinal): HoennArt.ContestPainting(kit, p.Model); break;
            case PropType.Painting: kit.Card(3, 29, 32.5f, 40, 60, kit.Face("painting", 26, 20, PaintPainting)); break;
            // A flag over a base's PC (plan 43 · LF8): a pole and a pennant, its colour the home's rank's or a neighbour's
            case PropType.HomeFlag: kit.Card(4, 28, 32.5f, 42, 64, kit.Face($"homeflag.{p.Model}", 24, 22, c => PaintHomeFlag(c, p.Model))); break;
            case PropType.Clock: kit.Card(8, 24, 32.5f, 50, 66, kit.Face("clock", 16, 16, PaintClock)); break;
            // The rocks of the Oreburgh Gym's ledges (plan 02 · S5) are the boulders of the field
            case PropType.Boulder:
            {
                bool mirrored = (p.X * 7 + p.Y * 3) % 2 == 1;
                kit.Sprite(kit.Face(mirrored ? "boulder.mirrored" : "boulder", 36, 30, c => OutdoorProps.PaintBoulder(c, mirrored)), 16, 19);
                break;
            }
            // A Gym's statues by its door (plan 02 · S5) are the statues the world's towns have
            case PropType.Statue: Landmarks.Add(kit, map, p, new MeshBuilder()); break;
            case PropType.WallEmblem:
                kit.Card(1, 31, 32.5f, 36, 66, kit.Face("emblem", 30, 30, c => BuildingArt.BallRoundel(c, 0, 0, 30)));
                break;
            // Eterna City's rooms (plan 02 · S6): the Team Galactic building's stairs at the sides of its floors, the
            // cycle shop's bicycles, a bin, and boxes stacked in a storeroom
            // (of wood in a house, plan 01 · M11; of steel anywhere else)
            case PropType.SideStairsUp: SideStairsUp(kit, w, d, east: false, wood: map.Interior == InteriorStyle.House); break;
            case PropType.SideStairsDown: SideStairsDown(kit, w, d, west: false, wood: map.Interior == InteriorStyle.House); break;
            case PropType.SideStairsUpEast: SideStairsUp(kit, w, d, east: true, wood: map.Interior == InteriorStyle.House); break;
            case PropType.SideStairsDownWest: SideStairsDown(kit, w, d, west: true, wood: map.Interior == InteriorStyle.House); break;
            case PropType.Headstone: kit.Sprite(kit.Face("headstone", 22, 30, PaintHeadstone), 16, 20); break;
            case PropType.Tomb: kit.Sprite(kit.Face("tomb", 54, 50, PaintTomb), 32, 40); break;
            case PropType.Bicycle: kit.Sprite(kit.Face("bicycle", 58, 36, PaintBicycle), w / 2f, d / 2f + 10); break;
            case PropType.TrashCan: TrashCan(kit); break;
            // The wardrobe at home and a boutique's rails (plan 11 · C10)
            case PropType.Wardrobe: Wardrobe(kit); break;
            case PropType.ClothesRack: kit.Sprite(kit.Face($"clothesrack.{w}", w - 4, 44, c => PaintClothesRack(c, w - 4)), w / 2f, d / 2f + 4); break;
            case PropType.Crates: Boxes(kit, p); break;
            // The Poffin House's tables (plan 06 · R14c)
            case PropType.CookingTable: CookingTable(kit, w, d); break;
            // Team Galactic's headquarters (plan 02 · S11, part b): the warp panels in its floors and the laboratory's tanks
            case PropType.WarpPanel: WarpPanel(kit, wayOut: false); break;
            case PropType.WarpPanelOut: WarpPanel(kit, wayOut: true); break;
            case PropType.Tank: Tank(kit, w, d); break;
            // The Zero Lab's great machine (plan 34 · PD8), Celio's painted as a card of a room
            case PropType.NetworkMachine: kit.Sprite(kit.Face("networkmachine", SeviiArt.MachineWidth, SeviiArt.MachineHeight, SeviiArt.PaintNetworkMachine), w / 2f, d / 2f + 8); break;
            // The S.S. Aqua's engines (plan 20 · J15, part s): a tile of machinery, its sides shown where floor is beside it
            case PropType.ShipEngine: ShipEngine(kit, map, p.X, p.Y); break;
            // The seats of the rooms rebuilt to the original's plans (plan 01 · M11): walked onto, never in the way
            case PropType.Cushion: Cushion(kit); break;
            case PropType.FlowerStand: FlowerStand(kit, p); break;
            // A lift (plan 02 · S13, the Vista Lighthouse): its car open in the shaft, and the indicator inside it
            case PropType.LiftCar: LiftCar(kit); break;
            case PropType.LiftIndicator: kit.Card(4, 28, 32.5f, 46, 58, kit.Held(LiftLights, 24, 12, SetPieces.IndicatorFrames, PaintLiftIndicator)); break;
            // Books piled on the floor (plan 01 · M11, part c)
            case PropType.BookPile:
            {
                int turn = BookPileTurn(p.X, p.Y);
                kit.Sprite(kit.Face($"bookpile.{turn}", BookPileWidth, BookPileHeight, c => PaintBookPile(c, turn)), 16, 21);
                break;
            }
            // A vending machine (plan 01 · M11, part d: the Department Store's roof)
            case PropType.VendingMachine: VendingMachine(kit); break;
            // A Mart's wall of shelves (plan 01 · M11, the last rooms)
            case PropType.WallShelf: WallShelf(kit, w); break;
            // The Trainers' School's blackboard (plan 01 · M11, the last rooms)
            case PropType.Blackboard: Blackboard(kit, w); break;
        }
    }

    private static readonly Color Amber = Rgb(250, 190, 70);

    /// <summary>
    /// A lift's car standing open in the south face of its shaft (style guide, "Rooms": a lift): a plate of ribbed
    /// steel on the floor with a sill of black and yellow stripes along its open edge, between two dark jambs as high
    /// as an inner wall is cut, the east one with the call button.
    /// </summary>
    private static void LiftCar(KitBuilder kit)
    {
        const int jamb = 4, h = InnerWallHeight;
        var plate = kit.Face("lift.car.plate", 32 - 2 * jamb, 32, c =>
        {
            c.Rect(0, 0, c.Width, c.Height, Steel.Base);
            for (int y = 3; y < c.Height - 4; y += 4) c.HLine(2, y, c.Width - 4, Steel.Dark);
            for (int y = 4; y < c.Height - 4; y += 4) c.HLine(2, y, c.Width - 4, Steel.Light);
            // The sill along the open edge, striped as a lift platform's edge is
            for (int y = c.Height - 3; y < c.Height; y++)
                for (int x = 0; x < c.Width; x++)
                    c.Set(x, y, (x + y) / 4 % 2 == 0 ? Rgb(236, 190, 52) : Rgb(40, 40, 50));
        });
        kit.Decal(jamb, 32 - jamb, 0, 32, 0.004f, plate);
        var side = kit.Face("lift.car.jamb.side", jamb, h, c => Pix.Raised(c, 0, 0, jamb, h, Dark));
        var front = kit.Face("lift.car.jamb", jamb, h, c => Pix.Raised(c, 0, 0, jamb, h, Dark));
        var button = kit.Face("lift.car.jamb.button", jamb, h, c =>
        {
            Pix.Raised(c, 0, 0, jamb, h, Dark);
            c.Rect(1, 9, 2, 2, Amber);
        });
        var top = kit.Face("lift.car.jamb.top", jamb, jamb, c => c.Rect(0, 0, jamb, jamb, Dark.Dark));
        kit.Box(0, jamb, 32 - jamb, 32, 0, h, top, front, null, side);
        kit.Box(32 - jamb, 32, 32 - jamb, 32, 0, h, top, button, side, null);
    }

    /// <summary>The held face of a lift's indicator (plan 09 · L12; <see cref="MapScene.Hold"/>).</summary>
    public const string LiftLights = "lift.indicator";

    private static readonly Color AmberDim = Rgb(132, 100, 46);

    /// <summary>
    /// The indicator in a lift's car, in one of its frames (<see cref="SetPieces.IndicatorFrame"/>; style guide,
    /// "Rooms", "Machines at work"): a dark panel with an arrow up and an arrow down, both dim at rest; on a ride the
    /// arrow of the way it goes is lit and drawn at its place, a texel further on its way, or two.
    /// </summary>
    internal static void PaintLiftIndicator(PixelCanvas c, int frame)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Dark);
        bool up = frame is >= 1 and <= SetPieces.IndicatorSteps, down = frame > SetPieces.IndicatorSteps;
        int rise = up ? frame - 1 : 0, fall = down ? frame - 1 - SetPieces.IndicatorSteps : 0;
        Color upLamp = up ? Amber : AmberDim, downLamp = down ? Amber : AmberDim;
        // An arrow up on the left and an arrow down on the right, each five texels wide and three tall with a stem
        for (int i = 0; i < 3; i++)
        {
            c.HLine(6 - i, 3 + i - rise, 1 + 2 * i, upLamp);
            c.HLine(17 - (2 - i), 6 + i + fall, 1 + 2 * (2 - i), downLamp);
        }
        c.Rect(5, 6 - rise, 3, 3, upLamp);
        c.Rect(16, 3 + fall, 3, 3, downLamp);
    }

    /// <summary>
    /// A seat one walks onto (style guide, "Rooms"): a square cushion 20 texels across and 5 high in the sofa's red,
    /// a seam two texels in from its edge and a button at its middle.
    /// </summary>
    private static void Cushion(KitBuilder kit)
    {
        const int s = 20, at = (32 - s) / 2, h = 5;
        var top = kit.Face("cushion.top", s, s, c =>
        {
            TopFace(c, RedFabric);
            Pix.Border(c, 2, 2, s - 4, s - 4, RedFabric.Dark);
            c.Rect(s / 2 - 1, s / 2 - 1, 2, 2, RedFabric.Dark);
            c.Set(s / 2 - 1, s / 2 - 1, RedFabric.Light);
        });
        var front = kit.Face("cushion.front", s, h, c => Edge(c, RedFabric));
        var side = kit.Face("cushion.side", s, h, c => Edge(c, Tone.Of(RedFabric.Dark)));
        kit.Box(at, at + s, at + 1, at + 1 + s, 0, h, top, front, side, side);
    }

    private static readonly Color[] Blooms = { Rgb(226, 72, 72), Rgb(250, 214, 76), Rgb(240, 140, 180), Rgb(246, 246, 250), Rgb(110, 150, 230), Rgb(240, 150, 70) };

    /// <summary>
    /// A stand of potted flowers on each tile (style guide, "Rooms"): two wooden steps, three pots on the lower and
    /// two on the upper, the blooms' colours dealt round by the tile.
    /// </summary>
    private static void FlowerStand(KitBuilder kit, Prop p)
    {
        for (int ty = 0; ty < p.Depth; ty++)
            for (int tx = 0; tx < p.Width; tx++)
            {
                int turn = ((p.X + tx) * 5 + (p.Y + ty) * 3) % Blooms.Length;
                var art = kit.Face($"flowerstand.{turn}", 30, 44, c => PaintFlowerStand(c, turn));
                kit.Sprite(art, tx * 32 + 16, ty * 32 + 20);
            }
    }

    /// <summary>A flower stand, 30 by 44: its blooms take their colours in turn from <paramref name="turn"/> on.</summary>
    public static void PaintFlowerStand(PixelCanvas c, int turn)
    {
        var clay = Tone.Of(196, 110, 72);
        void Pot(int x, int y, Color bloom)
        {
            // The bloom, a tuft of leaf under it, and the pot they stand in: flat shapes, no lone texel
            c.Rect(x + 1, y, 4, 4, bloom);
            c.Rect(x + 2, y + 1, 2, 2, PixelCanvas.Shadow(bloom, 0.22f));
            c.Rect(x, y + 4, 6, 3, Leaf);
            c.Rect(x + 1, y + 4, 4, 1, LeafLight);
            c.Rect(x, y + 7, 6, 5, clay.Base);
            c.Rect(x + 1, y + 7, 3, 1, clay.Light);
            c.Rect(x + 4, y + 8, 2, 4, clay.Dark);
        }
        // The upper step and its two pots, then the lower step in front of it with three
        c.Rect(3, 20, 24, 4, WoodLight.Base);
        // (the light and dark lines stop a texel short of the ends, so the outline round the step is one shade)
        c.Rect(4, 20, 22, 1, WoodLight.Light);
        c.Rect(4, 23, 22, 1, WoodLight.Dark);
        Pot(6, 8, Blooms[(turn + 3) % Blooms.Length]);
        Pot(18, 8, Blooms[(turn + 4) % Blooms.Length]);
        c.Rect(4, 24, 2, 14, WoodDark.Base); c.Rect(24, 24, 2, 14, WoodDark.Base);
        c.Rect(0, 38, 30, 4, Wood.Base);
        c.Rect(1, 38, 28, 1, Wood.Light);
        c.Rect(1, 41, 28, 1, Wood.Dark);
        Pot(2, 26, Blooms[turn]);
        Pot(12, 26, Blooms[(turn + 1) % Blooms.Length]);
        Pot(22, 26, Blooms[(turn + 2) % Blooms.Length]);
        c.Rect(1, 42, 2, 2, WoodDark.Base); c.Rect(27, 42, 2, 2, WoodDark.Base);
        Pix.Outline(c);
    }

    /// <summary>Width and height of a pile of books, in texels, and how many ways there are to pile one.</summary>
    public const int BookPileWidth = 26, BookPileHeight = 24, BookPileTurns = 5;

    private static readonly Color[] Covers = { Rgb(200, 66, 66), Rgb(66, 114, 200), Rgb(76, 160, 96), Rgb(230, 190, 76), Rgb(150, 96, 176) };

    /// <summary>Which way the pile on a tile is laid: by the tile, so two piles in a room are never the same.</summary>
    public static int BookPileTurn(int x, int y) => (x + y * 2) % BookPileTurns;

    /// <summary>
    /// A pile of books (style guide, "Rooms"): five lying flat one on another, each four texels thick, in the
    /// bookshelf's cover colours, the cream of its pages at one end. Their lengths, shifts and colours go by
    /// <paramref name="turn"/>.
    /// </summary>
    public static void PaintBookPile(PixelCanvas c, int turn)
    {
        int[] lengths = { 24, 20, 22, 18, 22 }, shifts = { 0, 2, 1, 4, 2 };
        for (int i = 0; i < 5; i++)
        {
            // From the floor up: the widest at the foot of the pile
            int length = lengths[(i + turn) % lengths.Length], x = 1 + shifts[(i * 2 + turn) % shifts.Length], y = BookPileHeight - 4 - i * 4;
            if (x + length > BookPileWidth - 1) x = BookPileWidth - 1 - length;
            var cover = Covers[(i * 2 + turn) % Covers.Length];
            bool pagesRight = (i + turn) % 2 == 0;
            c.Rect(x, y, length, 4, cover);
            c.HLine(x, y, length, PixelCanvas.Light1(cover, 0.35f));
            c.HLine(x, y + 3, length, PixelCanvas.Shadow(cover, 0.3f));
            // The pages show at one end, between the two boards of the cover
            c.Rect(pagesRight ? x + length - 3 : x, y + 1, 3, 2, Cream.Base);
        }
        Pix.Outline(c);
    }

    /// <summary>Width and height of a way on painted on a room's back wall, in texels.</summary>
    public const int DoorwayWidth = 28, DoorwayHeight = 54;

    /// <summary>
    /// A doorway through a house's back wall (style guide, "Rooms"): the dark of the room beyond in a frame of dark
    /// wood three texels wide under a lintel five deep.
    /// </summary>
    public static void PaintDoorway(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        var beyond = Rgb(30, 24, 30);
        Pix.Raised(c, 0, 0, w, h, WoodDark);
        c.Rect(3, 7, w - 6, h - 7, beyond);
        c.Rect(3, 7, w - 6, 2, PixelCanvas.Light1(beyond, 0.18f));
        c.VLine(3, 9, h - 9, PixelCanvas.Light1(beyond, 0.18f));
        c.VLine(w - 4, 9, h - 9, PixelCanvas.Light1(beyond, 0.1f));
        c.Rect(1, 1, w - 2, 5, Wood.Base);
        c.HLine(1, 1, w - 2, Wood.Light);
        c.HLine(1, 5, w - 2, WoodDark.Dark);
        c.HLine(3, h - 1, w - 6, WoodDark.Light);
    }

    /// <summary>
    /// A lift's doors in a back wall: two leaves of brushed steel shut on a dark seam in a steel frame, a floor light
    /// over the head and a lit call button beside the right jamb.
    /// </summary>
    public static void PaintLiftDoors(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        Pix.Raised(c, 0, 0, w, h, Casing);
        // The floor light over the head
        c.Rect(w / 2 - 5, 2, 10, 3, Dark.Base);
        c.Rect(w / 2 - 3, 3, 2, 1, Rgb(250, 214, 76));
        // The two leaves, each brushed top to bottom, and the seam between them
        int x0 = 3, x1 = w - 7, y0 = 8;
        c.Rect(x0, y0, x1 - x0, h - y0, Steel.Base);
        for (int x = x0 + 2; x < x1; x += 3) c.VLine(x, y0 + 1, h - y0 - 2, Steel.Light);
        c.HLine(x0, y0, x1 - x0, Steel.Dark);
        c.VLine((x0 + x1) / 2, y0, h - y0, Dark.Base);
        c.VLine((x0 + x1) / 2 - 1, y0, h - y0, Steel.Dark);
        // The call button on the jamb
        c.Rect(w - 5, h / 2 - 2, 3, 5, Dark.Base);
        c.Rect(w - 4, h / 2 - 1, 1, 2, Rgb(250, 214, 76));
        c.HLine(x0, h - 1, x1 - x0, Steel.Dark);
    }

    /// <summary>
    /// A warp panel (style guide, "Rooms": Team Galactic's rooms): a plate set into the middle of its tile, a texel
    /// proud of the floor, lit teal, or green for the way out.
    /// </summary>
    private static void WarpPanel(KitBuilder kit, bool wayOut)
    {
        const int s = GalacticArt.PanelSize, at = (32 - s) / 2;
        var top = kit.Face(wayOut ? "warppanel.out" : "warppanel", s, s, c => GalacticArt.PaintPanel(c, wayOut));
        var edge = kit.Face("warppanel.edge", s, 1, GalacticArt.PaintPanelEdge);
        kit.Box(at, at + s, at, at + s, 0, 1, top, edge);
    }

    /// <summary>
    /// A tank of the laboratory on its tiles (two by two): a steel foot, a cylinder of glass seen as three faces with
    /// the fluid and what hangs in it, and a steel cap.
    /// </summary>
    /// <summary>
    /// One tile of a ship's engines (plan 20 · J15, part s; style guide, "Rooms", "A ship's engines"): a casing of
    /// green-grey steel 40 texels tall, its sides where no engine stands beside it, a cylinder head on every tile's
    /// top and a pipe run along the top of the tiles in a row.
    /// </summary>
    private static void ShipEngine(KitBuilder kit, Map map, int x, int y)
    {
        bool Engine(int ex, int ey) => map.Props.Any(q => q.Type == PropType.ShipEngine && q.X == ex && q.Y == ey);
        bool s = !Engine(x, y + 1), wst = !Engine(x - 1, y), e = !Engine(x + 1, y);
        const int h = 40;
        var side = kit.Face("ship.engine.side", 32, h, PaintEngineSide);
        var top = kit.Face("ship.engine.top", 32, 32, PaintEngineTop);
        kit.Box(0, 32, 0, 32, 0, h, top, s ? side : null, wst ? side : null, e ? side : null);
        // A cylinder head standing on the casing, and a pipe along the row
        var head = kit.Face("ship.engine.head", 16, 10, c => Pix.Raised(c, 0, 0, 16, 10, Tone.Of(150, 160, 152)));
        var headTop = kit.Face("ship.engine.head.top", 16, 16, c =>
        {
            c.Rect(0, 0, 16, 16, Rgb(172, 182, 172));
            c.Disc(7.5f, 7.5f, 4f, Rgb(120, 128, 122));
            c.Disc(7.5f, 7.5f, 2f, Rgb(214, 96, 70));
        });
        kit.Box(8, 24, 8, 24, h, h + 10, headTop, head, head, head);
        var pipe = kit.Face("ship.engine.pipe", 32, 4, c => { c.Rect(0, 0, 32, 4, Rgb(196, 150, 70)); c.HLine(0, 0, 32, Rgb(232, 196, 112)); c.HLine(0, 3, 32, Rgb(140, 100, 48)); });
        kit.Box(0, 32, 26, 30, h, h + 4, pipe, pipe);
    }

    private static void PaintEngineSide(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        var casing = Tone.Of(96, 118, 108);
        Pix.Raised(c, 0, 0, w, h, casing);
        // A grille of vents, a gauge with its needle, a band of rivets under the top and a dark plinth
        for (int yy = 8; yy < 22; yy += 3) c.HLine(4, yy, 14, casing.Deep);
        c.Disc(25f, 13f, 4f, Rgb(232, 230, 214));
        c.Line(25, 13, 27, 10, Rgb(200, 54, 48));
        for (int xx = 2; xx < w - 2; xx += 5) c.Set(xx, 3, casing.Light);
        c.Rect(0, h - 6, w, 6, Rgb(52, 56, 60));
        c.HLine(0, h - 6, w, Rgb(232, 192, 62));
    }

    private static void PaintEngineTop(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        c.Rect(0, 0, w, h, Rgb(110, 132, 120));
        for (int i = 0; i < w; i += 8) c.VLine(i, 0, h, Rgb(96, 116, 106));
        c.HLine(0, 0, w, Rgb(140, 160, 148));
    }

    private static void Tank(KitBuilder kit, int w, int d)
    {
        const int foot = GalacticArt.TankFoot, glass = GalacticArt.TankGlass, cap = GalacticArt.TankCap;
        int tw = w - 8, td = d - 8;
        float x0 = 4, x1 = w - 4, z0 = 4, z1 = d - 4;
        var bandFront = kit.Face($"tank.band.{tw}x{foot}", tw, foot, GalacticArt.PaintTankBand);
        var bandSide = kit.Face($"tank.band.{td}x{foot}", td, foot, GalacticArt.PaintTankBand);
        kit.Box(x0, x1, z0, z1, 0, foot, null, bandFront, bandSide, bandSide);
        var front = kit.Face($"tank.glass.front.{tw - 4}", tw - 4, glass, c => GalacticArt.PaintTankGlass(c, front: true));
        var side = kit.Face($"tank.glass.side.{td - 4}", td - 4, glass, c => GalacticArt.PaintTankGlass(c, front: false));
        kit.Box(x0 + 2, x1 - 2, z0 + 2, z1 - 2, foot, foot + glass, null, front, side, side);
        var capFront = kit.Face($"tank.cap.{tw}x{cap}", tw, cap, GalacticArt.PaintTankBand);
        var capSide = kit.Face($"tank.cap.{td}x{cap}", td, cap, GalacticArt.PaintTankBand);
        var top = kit.Face($"tank.top.{tw}x{td}", tw, td, GalacticArt.PaintTankTop);
        kit.Box(x0, x1, z0, z1, foot + glass, foot + glass + cap, top, capFront, capSide, capSide);
    }

    /// <summary>
    /// A table as wide as its tiles under a cloth checked in red and cream, with a squat iron pot on a steel burner at
    /// its middle and a pale batter in the pot.
    /// </summary>
    private static void CookingTable(KitBuilder kit, int w, int d)
    {
        int tw = w - 6, td = d - 10;
        var cloth = Rgb(248, 240, 226);
        var check = Rgb(214, 102, 96);
        var top = kit.Face($"cookingtable.top.{tw}x{td}", tw, td, c =>
        {
            c.Rect(0, 0, tw, td, cloth);
            // Gingham: red bands each way, darker where they cross
            for (int x = 2; x < tw; x += 8) c.Rect(x, 0, 4, td, PixelCanvas.Mix(cloth, check, 0.55f));
            for (int y = 2; y < td; y += 8) c.Rect(0, y, tw, 4, PixelCanvas.Mix(cloth, check, 0.55f));
            for (int x = 2; x < tw; x += 8)
                for (int y = 2; y < td; y += 8) c.Rect(x, y, 4, 4, check);
            Pix.Border(c, 0, 0, tw, td, PixelCanvas.Shadow(check, 0.25f));
        });
        var hem = Tone.Of(214, 102, 96);
        var edge = kit.Face($"cookingtable.edge.{tw}", tw, 5, c => Edge(c, hem));
        var edgeSide = kit.Face($"cookingtable.edge.side.{td}", td, 5, c => Edge(c, hem));
        kit.Box(3, w - 3, 5, d - 5, 18, 23, top, edge, edgeSide, edgeSide);
        foreach (int x in new[] { 5, w - 8 })
            foreach (int z in new[] { 7, d - 10 })
                kit.Block("table.leg", WoodDark, x, x + 3, z, z + 3, 0, 18);

        // The burner and the pot on it, the batter showing in its mouth
        float cx = w / 2f, cz = d / 2f;
        kit.Block("cookingtable.burner", Steel, cx - 11, cx + 11, cz - 8, cz + 8, 23, 26);
        var potTop = kit.Face("cookingtable.pot.top", 22, 16, c =>
        {
            c.Rect(0, 0, 22, 16, Dark.Base);
            Pix.Border(c, 0, 0, 22, 16, Dark.Light);
            c.Rect(3, 3, 16, 10, Rgb(238, 214, 164));
            c.Rect(5, 4, 6, 2, Rgb(250, 238, 210));
            c.HLine(3, 12, 16, Rgb(214, 182, 128));
        });
        var potFront = kit.Face("cookingtable.pot.front", 22, 12, c =>
        {
            Pix.Raised(c, 0, 0, 22, 12, Dark);
            c.HLine(1, 2, 20, Dark.Light);
        });
        var potSide = kit.Face("cookingtable.pot.side", 16, 12, c => Pix.Raised(c, 0, 0, 16, 12, Dark));
        kit.Box(cx - 11, cx + 11, cz - 8, cz + 8, 26, 38, potTop, potFront, potSide, potSide);
    }

    // ------------------------------------------------------------------ Eterna City's rooms (plan 02 · S6)

    /// <summary>
    /// Steel steps climbing west from the foot of the flight (its east end) to the floor above, the full depth of the
    /// prop, with a rail along their open south side: eight steps of the prop's width, the last just under the top of
    /// the wall. <paramref name="east"/> turns it round, climbing east from its west end (the Lost Tower's).
    /// </summary>
    private static void SideStairsUp(KitBuilder kit, int w, int d, bool east, bool wood = false)
    {
        // A house's flight is its own wood; the key of every face says which, so the two never share one
        Tone Steel = wood ? WoodLight : PropModels.Steel, Casing = wood ? Wood : PropModels.Casing, Dark = wood ? WoodDark : PropModels.Dark;
        string of = wood ? ".wood" : "";
        const int steps = 8, rise = 8;
        int run = w / steps, z0 = 2, z1 = d - 4;
        var tread = kit.Face($"sidestairs.tread{of}.{z1 - z0}{(east ? ".east" : "")}", run, z1 - z0, c =>
        {
            c.Rect(0, 0, run, c.Height, Steel.Base);
            // A ribbed plate, light at the step's nosing on the edge the flight is climbed from
            for (int y = 2; y < c.Height - 1; y += 4) c.HLine(1, y, run - 2, Steel.Dark);
            c.VLine(east ? 0 : run - 1, 0, c.Height, Steel.Light);
            c.VLine(east ? run - 1 : 0, 0, c.Height, Steel.Dark);
        });
        for (int i = 0; i < steps; i++)
        {
            int x1 = east ? (i + 1) * run : w - i * run, top = (i + 1) * rise;
            var south = kit.Face($"sidestairs.south{of}.{top}", run, top, c => Pix.Raised(c, 0, 0, run, top, Casing));
            var riser = kit.Face($"sidestairs.riser{of}.{z1 - z0}x{top}", z1 - z0, top, c =>
            {
                Pix.Raised(c, 0, 0, z1 - z0, top, Casing);
                c.HLine(0, 0, z1 - z0, Steel.Light);
            });
            if (east) kit.Box(x1 - run, x1, z0, z1, 0, top, tread, south, riser, null);
            else kit.Box(x1 - run, x1, z0, z1, 0, top, tread, south, null, riser);
            // The rail climbs with the steps along the open side
            kit.Block("sidestairs.rail" + of, Dark, x1 - run, x1, z1, z1 + 2, top, top + 12);
        }
        if (east) kit.Block("sidestairs.newel" + of, Dark, 0, 3, z1 - 1, z1 + 3, 0, rise + 18);
        else kit.Block("sidestairs.newel" + of, Dark, w - 3, w, z1 - 1, z1 + 3, 0, rise + 18);
    }

    /// <summary>
    /// A stairwell going down eastward: a well in the floor whose steps sink into the dark the further east they go,
    /// with a rail round its open sides and a post at each corner. <paramref name="west"/> turns it round, going down
    /// westward from its head on the east (the Lost Tower's).
    /// </summary>
    private static void SideStairsDown(KitBuilder kit, int w, int d, bool west, bool wood = false)
    {
        Tone Steel = wood ? WoodLight : PropModels.Steel, Dark = wood ? WoodDark : PropModels.Dark;
        string of = wood ? ".wood" : "";
        const int steps = 7;
        int z0 = 2, z1 = d - 4;
        var well = kit.Face($"sidestairs.well{of}.{w}x{z1 - z0}{(west ? ".west" : "")}", w, z1 - z0, c =>
        {
            int run = w / steps;
            for (int i = 0; i < steps; i++)
            {
                // Each step lower and darker than the one before it, its nosing catching a little light
                float dark = 0.12f + 0.11f * i;
                var tone = PixelCanvas.Mix(Steel.Base, Rgb(30, 32, 44), dark);
                int x0 = i * run, x1 = i == steps - 1 ? w : x0 + run;
                if (west) (x0, x1) = (w - x1, w - x0);
                c.Rect(x0, 0, x1 - x0, c.Height, tone);
                c.VLine(west ? x1 - 1 : x0, 0, c.Height, PixelCanvas.Mix(Steel.Light, Rgb(30, 32, 44), dark));
                // A well one tile wide (the Pokémon Centers' escalators) has steps four texels wide: the shade lines
                // across a tread would be single texels there, so such a tread is left plain
                if (x1 - x0 - 3 >= 2)
                    for (int y = 3; y < c.Height - 1; y += 4) c.HLine(x0 + (west ? 1 : 2), y, x1 - x0 - 3, PixelCanvas.Shadow(tone, 0.25f));
            }
            c.HLine(0, 0, w, Dark.Dark);
            c.HLine(0, c.Height - 1, w, Dark.Dark);
        });
        kit.Decal(0, w, z0, z1, 0.004f, well);
        // The rail along the south side and across the far end; the head of the stairs is open
        int far = west ? 0 : w - 2;
        kit.Block("sidestairs.downrail" + of, Dark, west ? 0 : 2, west ? w - 2 : w, z1, z1 + 2, 16, 19);
        kit.Block("sidestairs.downrail.end" + of, Dark, far, far + 2, z0, z1, 16, 19);
        foreach (int x in west ? new[] { w - 4, w / 2 - 1, 1 } : new[] { 2, w / 2 - 1, w - 3 })
            kit.Block("sidestairs.post" + of, Dark, x, x + 2, z1, z1 + 2, 0, 16);
        kit.Block("sidestairs.post" + of, Dark, far, far + 2, z0, z0 + 2, 0, 16);
    }

    /// <summary>
    /// A tall wardrobe of dark wood, a tile wide and half a tile deep against the wall: two doors with brass knobs under
    /// a moulded top, and a drawer across its foot.
    /// </summary>
    private static void Wardrobe(KitBuilder kit)
    {
        const int h = 60;
        var front = kit.Face("wardrobe.front", 30, h, c =>
        {
            Pix.Raised(c, 0, 0, 30, h, WoodDark);
            // The cornice and the plinth
            c.Rect(0, 0, 30, 4, Wood.Base);
            c.HLine(0, 0, 30, Wood.Light);
            c.HLine(0, 4, 30, WoodDark.Dark);
            // The two doors, panelled, with a gap between them
            foreach (int x0 in new[] { 2, 16 })
            {
                Pix.Raised(c, x0, 6, 12, h - 20, Wood);
                c.Rect(x0 + 2, 9, 8, h - 26, WoodDark.Base);
                c.HLine(x0 + 2, 9, 8, WoodDark.Dark);
                c.VLine(x0 + 2, 9, h - 26, WoodDark.Dark);
            }
            c.VLine(15, 6, h - 20, WoodDark.Dark);
            // The knobs
            foreach (int x in new[] { 12, 17 })
            {
                c.Rect(x, h / 2 - 4, 2, 2, Rgb(232, 196, 96));
                c.Set(x, h / 2 - 4, Rgb(252, 236, 170));
            }
            // The drawer at the foot
            Pix.Raised(c, 2, h - 12, 26, 9, Wood);
            c.Rect(13, h - 8, 4, 1, Rgb(232, 196, 96));
        });
        var top = kit.Face("wardrobe.top", 30, 15, c => TopFace(c, Wood));
        var side = kit.Face("wardrobe.side", 15, h, c => Pix.Raised(c, 0, 0, 15, h, WoodDark));
        kit.Box(1, 31, 0, 15, 0, h, top, front, side, side);
    }

    /// <summary>
    /// A rail of clothes, side on, <paramref name="w"/> wide and 44 high: a chrome rail on two posts with feet, and
    /// shirts, jackets and dresses in many colours hanging from it on their hangers.
    /// </summary>
    public static void PaintClothesRack(PixelCanvas c, int w)
    {
        var chrome = Tone.Of(196, 202, 218);
        // The posts and their feet, the rail across the top
        foreach (int x in new[] { 1, w - 3 })
        {
            c.Rect(x, 4, 2, 38, chrome.Base);
            c.VLine(x, 4, 38, chrome.Light);
            c.Rect(x - 1, 41, 4, 2, chrome.Dark);
        }
        c.Rect(1, 3, w - 2, 2, chrome.Base);
        c.HLine(1, 3, w - 2, chrome.Light);

        // The garments, each a shape of its own a little apart from the next; colours and shapes taken in turn
        Color[] cloth = { Rgb(214, 60, 64), Rgb(62, 110, 208), Rgb(246, 200, 60), Rgb(78, 156, 96), Rgb(236, 136, 168), Rgb(46, 46, 58), Rgb(244, 244, 246), Rgb(140, 84, 160) };
        int n = Math.Max(1, (w - 8) / 7);
        for (int i = 0; i < n; i++)
        {
            int x = 5 + i * 7;
            var col = cloth[(i * 3 + w / 32) % cloth.Length];
            var shade = PixelCanvas.Shadow(col, 0.28f);
            // The hanger's hook and shoulders
            c.Set(x + 3, 5, chrome.Dark);
            c.HLine(x + 1, 6, 5, chrome.Dark);
            int length = (i % 3) switch { 0 => 18, 1 => 24, _ => 14 };
            c.Rect(x, 7, 7, length, col);
            c.VLine(x + 6, 7, length, shade);
            c.HLine(x, 7 + length - 1, 7, shade);
            c.VLine(x, 7, length, PixelCanvas.Light1(col, 0.3f));
            // A collar on the shirts, a seam down a dress
            if (i % 3 == 0) { c.Set(x + 2, 7, Rgb(250, 250, 252)); c.Set(x + 4, 7, Rgb(250, 250, 252)); }
            else if (i % 3 == 1) c.VLine(x + 3, 9, length - 3, shade);
        }
    }

    /// <summary>A bicycle standing on its kickstand, side on: a sprite 58 by 36.</summary>
    public static void PaintBicycle(PixelCanvas c)
    {
        var tyre = Rgb(44, 42, 56);
        var frame = Tone.Of(220, 64, 70);
        var chrome = Rgb(206, 212, 226);
        foreach (int cx in new[] { 13, 45 })
        {
            // A wheel: the tyre and the rim, open between the spokes
            const float cy = 24.5f, r = 11.5f;
            for (int y = 13; y < 36; y++)
                for (int x = cx - 11; x <= cx + 12; x++)
                {
                    float dx = x + 0.5f - (cx + 0.5f), dy = y + 0.5f - cy, dist = MathF.Sqrt(dx * dx + dy * dy);
                    if (dist <= r && dist > r - 2.5f) c.Set(x, y, tyre);
                    else if (dist <= r - 2.5f && dist > r - 3.5f) c.Set(x, y, chrome);
                }
            c.Line(cx - 7, 23, cx + 7, 26, chrome);
            c.Line(cx, 17, cx, 32, chrome);
            c.Line(cx - 6, 30, cx + 6, 19, chrome);
            c.Rect(cx - 1, 23, 3, 3, Dark.Base);
        }
        // The frame: from the back hub to the pedals and the saddle, across to the head tube and the front hub
        void Tube(int x0, int y0, int x1, int y1)
        {
            c.Line(x0, y0, x1, y1, frame.Base);
            c.Line(x0, y0 - 1, x1, y1 - 1, frame.Light);
            c.Line(x0, y0 + 1, x1, y1 + 1, frame.Dark);
        }
        Tube(13, 25, 27, 26);
        Tube(13, 25, 22, 12);
        Tube(22, 12, 27, 26);
        Tube(22, 12, 41, 12);
        Tube(27, 26, 41, 13);
        Tube(41, 10, 45, 25);
        // The saddle, the handlebars, the pedal and the chain ring
        c.Rect(17, 7, 10, 3, Dark.Base);
        c.HLine(17, 7, 10, Dark.Light);
        c.Rect(21, 10, 2, 3, chrome);
        c.Rect(39, 5, 3, 6, chrome);
        c.Rect(36, 4, 9, 2, Dark.Base);
        Pix.Disc(c, 24, 23, 7, chrome);
        c.Rect(24, 29, 6, 2, Dark.Base);
        // The kickstand
        c.Line(27, 27, 23, 35, Dark.Base);
        Pix.Outline(c);
    }

    /// <summary>
    /// Cardboard boxes on each tile a storeroom's pile covers, a smaller one on top of most (but never on a single
    /// box): indoors the crates of the world's yards are these, each standing within its own tile.
    /// </summary>
    private static void Boxes(KitBuilder kit, Prop p)
    {
        var card = Tone.Of(204, 164, 108);
        Art Top(int w, int d) => kit.Face($"box.top.{w}x{d}", w, d, c =>
        {
            TopFace(c, card);
            // A strip of tape along the lid's seam
            c.Rect(0, d / 2 - 2, w, 4, Rgb(226, 206, 160));
            c.HLine(0, d / 2 + 2, w, card.Dark);
        });
        Art Side(int w, int h) => kit.Face($"box.side.{w}x{h}", w, h, c =>
        {
            Pix.Raised(c, 0, 0, w, h, card);
            c.Rect(w / 2 - 2, 0, 4, Math.Min(6, h), Rgb(226, 206, 160));
        });
        for (int ty = 0; ty < p.Depth; ty++)
            for (int tx = 0; tx < p.Width; tx++)
            {
                int x = tx * 32, z = ty * 32;
                kit.Box(x + 3, x + 29, z + 5, z + 29, 0, 22, Top(26, 24), Side(26, 22), Side(24, 22), Side(24, 22));
                // A pile of one box stays low: whoever stands behind it is seen over it
                if (p.Width * p.Depth == 1 || ((p.X + tx) * 7 + (p.Y + ty) * 3) % 3 == 0) continue;
                kit.Box(x + 7, x + 25, z + 9, z + 25, 22, 38, Top(18, 16), Side(18, 16), Side(16, 16), Side(16, 16));
            }
    }

    /// <summary>A round bin of grey steel with a lid, waist high.</summary>
    // ------------------------------------------------------------------ the Lost Tower's graves (plan 02 · S7)

    private static readonly Tone Gravestone = Tone.Of(150, 150, 158, 184, 184, 192, 104, 104, 116);

    /// <summary>Clears the corners of a stone's head so it reads as rounded: <paramref name="r"/> texels each way.</summary>
    private static void RoundHead(PixelCanvas c, int x, int y, int w, int r)
    {
        for (int i = 0; i < r; i++)
            for (int j = 0; j < r - i; j++)
            {
                c.SetRaw(x + j, y + i, default);
                c.SetRaw(x + w - 1 - j, y + i, default);
            }
    }

    /// <summary>A headstone: weathered grey stone with a rounded head, a darker rim and one carved line (style guide, the Lost Tower).</summary>
    private static void PaintHeadstone(PixelCanvas c)
    {
        Pix.Raised(c, 1, 0, 20, 26, Gravestone);
        RoundHead(c, 1, 0, 20, 5);
        c.HLine(6, 10, 10, Gravestone.Dark);
        c.HLine(6, 11, 10, Gravestone.Light);
        // A plinth a little wider than the stone
        Pix.Raised(c, 0, 25, 22, 5, Tone.Of(124, 124, 134));
        Pix.Outline(c);
    }

    /// <summary>A tomb: a broad stone on a plinth, with a niche of flowers at its foot.</summary>
    private static void PaintTomb(PixelCanvas c)
    {
        Pix.Raised(c, 7, 0, 40, 38, Gravestone);
        RoundHead(c, 7, 0, 40, 8);
        c.HLine(16, 12, 22, Gravestone.Dark);
        c.HLine(16, 13, 22, Gravestone.Light);
        c.HLine(19, 18, 16, Gravestone.Dark);
        Pix.Raised(c, 0, 36, 54, 14, Tone.Of(124, 124, 134));
        // The niche, and the flowers left in it
        c.Rect(21, 28, 12, 8, Gravestone.Dark);
        foreach (var (x, col) in new[] { (23, Rgb(232, 120, 150)), (26, Rgb(250, 236, 140)), (29, Rgb(200, 150, 232)) })
        {
            c.VLine(x + 1, 31, 5, LeafDark);
            c.Rect(x, 29, 3, 2, col);
        }
        Pix.Outline(c);
    }

    private static void TrashCan(KitBuilder kit)
    {
        var body = kit.Face("trashcan", 22, 30, c =>
        {
            Pix.Raised(c, 0, 4, 22, 26, Steel);
            for (int x = 3; x < 20; x += 4) c.VLine(x, 7, 20, Steel.Dark);
            Pix.Raised(c, 0, 0, 22, 5, Casing);
            c.Rect(8, 0, 6, 2, Dark.Base);
            Pix.Outline(c);
        });
        kit.Sprite(body, 16, 22);
    }

    // ------------------------------------------------------------------ kitchen

    private static void Fridge(KitBuilder kit)
    {
        var front = kit.Face("fridge.front", 26, 58, c =>
        {
            Pix.Raised(c, 0, 0, 26, 58, Enamel);
            // The freezer door above, the fridge door below, each with a handle
            c.HLine(1, 18, 24, Enamel.Dark);
            c.HLine(1, 19, 24, Enamel.Light);
            foreach (var (y, h) in new[] { (6, 8), (24, 14) })
            {
                c.VLine(20, y, h, Steel.Light);
                c.VLine(21, y, h, Steel.Dark);
            }
            c.Rect(1, 53, 24, 4, Steel.Dark);
            c.HLine(1, 53, 24, Steel.Base);
        });
        var top = kit.Face("fridge.top", 26, 22, c => TopFace(c, Enamel));
        var side = kit.Face("fridge.side", 22, 58, c => Pix.Raised(c, 0, 0, 22, 58, Tone.Of(Enamel.Dark)));
        kit.Box(3, 29, 0, 22, 0, 58, top, front, side, side);
    }

    public const int VendingWidth = 26, VendingHeight = 60;

    /// <summary>The colours of the three drinks a vending machine holds, row by row: water, soda and lemonade.</summary>
    public static readonly Raylib_cs.Color[] VendingCans = { Pix.Rgb(86, 150, 226), Pix.Rgb(88, 190, 120), Pix.Rgb(236, 206, 84) };

    /// <summary>
    /// The front of a vending machine (style guide, "Rooms"): a lit window with three rows of cans over three
    /// buttons and the flap the can drops behind.
    /// </summary>
    public static void PaintVendingFront(PixelCanvas c)
    {
        var body = Tone.Of(76, 128, 216);
        Pix.Raised(c, 0, 0, VendingWidth, VendingHeight, body);
        // The window: glass that lights after dark, then the cans on its shelves
        c.Rect(3, 5, VendingWidth - 6, 28, Pix.Rgb(214, 232, 246));
        Pix.Lit(c, 3, 5, VendingWidth - 6, 28, ArtSheet.PublicLight);
        for (int row = 0; row < 3; row++)
        {
            int y = 7 + row * 9;
            for (int x = 5; x < VendingWidth - 6; x += 4)
            {
                c.Rect(x, y, 3, 6, VendingCans[row]);
                c.HLine(x, y, 3, Pix.Rgb(244, 246, 250));
            }
            c.HLine(3, y + 7, VendingWidth - 6, body.Dark);
        }
        // Its frame, painted over the glass
        c.HLine(2, 4, VendingWidth - 4, body.Dark);
        c.HLine(2, 33, VendingWidth - 4, body.Light);
        c.VLine(2, 4, 30, body.Dark);
        c.VLine(VendingWidth - 3, 4, 30, body.Light);
        // Three buttons, one to a drink, and the flap at the foot
        for (int i = 0; i < 3; i++) c.Rect(5 + i * 6, 37, 4, 3, VendingCans[i]);
        c.Rect(4, 46, VendingWidth - 8, 8, Dark.Base);
        c.HLine(4, 46, VendingWidth - 8, Dark.Dark);
        c.HLine(5, 53, VendingWidth - 10, Dark.Light);
    }

    private static void VendingMachine(KitBuilder kit)
    {
        var body = Tone.Of(76, 128, 216);
        var front = kit.Face("vending.front", VendingWidth, VendingHeight, PaintVendingFront);
        var top = kit.Face("vending.top", VendingWidth, 20, c => TopFace(c, body));
        var side = kit.Face("vending.side", 20, VendingHeight, c => Pix.Raised(c, 0, 0, 20, VendingHeight, Tone.Of(body.Dark)));
        kit.Box(3, 3 + VendingWidth, 2, 22, 0, VendingHeight, top, front, side, side);
    }

    /// <summary>A kitchen unit a tile wide: cupboards under a worktop with a sink, or an oven under a hob.</summary>
    private static void Kitchen(KitBuilder kit, bool stove)
    {
        string name = stove ? "stove" : "kitchen";
        var front = kit.Face(name + ".front", 32, 27, c =>
        {
            Pix.Raised(c, 0, 0, 32, 27, Cream);
            if (stove)
            {
                // Knobs, a handle bar and the oven's dark glass
                foreach (int x in new[] { 5, 11, 19, 25 }) c.Rect(x, 2, 2, 2, Dark.Base);
                c.Rect(5, 6, 22, 2, Steel.Base);
                c.HLine(5, 6, 22, Steel.Light);
                Pix.Sunken(c, 4, 10, 24, 12, Dark);
                c.HLine(7, 13, 8, Dark.Light);
            }
            else
            {
                foreach (int x in new[] { 2, 17 })
                {
                    Pix.Raised(c, x, 3, 13, 19, Tone.Of(Cream.Dark));
                    Pix.Sunken(c, x + 2, 5, 9, 15, Tone.Of(Cream.Dark));
                }
                c.Rect(12, 10, 2, 5, Steel.Dark);
                c.Rect(18, 10, 2, 5, Steel.Dark);
            }
            c.Rect(1, 24, 30, 2, Cream.Dark);
        });
        var side = kit.Face("kitchen.side", 20, 27, c => Pix.Raised(c, 0, 0, 20, 27, Tone.Of(Cream.Dark)));
        kit.Box(0, 32, 0, 20, 0, 27, null, front, side, side);

        var top = kit.Face(name + ".top", 32, 22, c =>
        {
            TopFace(c, Steel);
            if (stove)
            {
                c.Rect(3, 3, 26, 15, Dark.Base);
                foreach (var (x, y) in new[] { (5, 4), (20, 4), (5, 11), (20, 11) })
                {
                    Pix.Disc(c, x, y, 6, Dark.Light);
                    Pix.Disc(c, x + 1, y + 1, 4, Dark.Dark);
                }
            }
            else
            {
                // A sink with its tap against the wall
                Pix.Sunken(c, 6, 5, 20, 12, Tone.Of(150, 160, 180));
                c.Rect(15, 9, 2, 2, Dark.Base);
                c.Rect(14, 1, 4, 3, Steel.Light);
                c.Rect(15, 4, 2, 4, Steel.Light);
            }
        });
        var edge = kit.Face("worktop.front", 32, 3, c => Edge(c, Steel));
        var edgeSide = kit.Face("worktop.side", 22, 3, c => Edge(c, Steel));
        kit.Box(0, 32, 0, 22, 27, 30, top, edge, edgeSide, edgeSide);
    }

    // ------------------------------------------------------------------ living room

    /// <summary>Frames of a television's programmes, two a second: the hillside, the sea, the weather.</summary>
    public const int TelevisionFrames = 12;

    /// <summary>
    /// A television's front, 22 by 20, playing (style guide, "Rooms", "Houses of their own"): something yellow hopping over a
    /// sunny hillside, a sail crossing the sea at dusk, and a map with the weather going over it, two seconds of each.
    /// </summary>
    public static void PaintTelevision(PixelCanvas c, int frame)
    {
        Pix.Raised(c, 0, 0, 22, 20, Dark);
        int at = frame % 4;
        switch (frame / 4)
        {
            case 0:
            {
                int x = 4 + at * 3, up = at % 2 * 2;
                c.Rect(2, 2, 18, 8, Rgb(128, 196, 250));
                c.Rect(2, 10, 18, 5, Rgb(98, 184, 110));
                Pix.Disc(c, x, 7 - up, 6, Rgb(250, 214, 76));
                c.Rect(x, 5 - up, 2, 3, Rgb(250, 214, 76));
                c.Rect(x + 4, 5 - up, 2, 3, Rgb(250, 214, 76));
                break;
            }
            case 1:
            {
                int x = 13 - at * 3;
                c.Rect(2, 2, 18, 7, Rgb(250, 190, 140));
                c.Rect(2, 9, 18, 6, Rgb(66, 116, 176));
                c.Rect(2, 9, 18, 1, Rgb(250, 224, 176));
                for (int i = 0; i < 4; i++) c.Rect(x + 2, 4 + i, 1 + i, 1, Rgb(250, 248, 240));
                c.Rect(x, 8, 6, 2, Rgb(130, 66, 56));
                break;
            }
            default:
            {
                int x = 3 + at * 2;
                c.Rect(2, 2, 18, 13, Rgb(120, 176, 206));
                c.Rect(6, 5, 10, 8, Rgb(126, 190, 116));
                c.Rect(4, 8, 6, 5, Rgb(126, 190, 116));
                c.Rect(x, 4, 8, 3, Rgb(250, 250, 252));
                c.Rect(x + 2, 3, 4, 1, Rgb(250, 250, 252));
                for (int i = 0; i < 3; i++) c.Rect(x + 1 + i * 3, 8 + at % 2, 1, 2, Rgb(66, 100, 196));
                break;
            }
        }
        c.Rect(16, 17, 2, 1, Rgb(98, 220, 120));
        c.Rect(12, 17, 2, 1, Dark.Light);
    }

    private static void Television(KitBuilder kit)
    {
        var stand = kit.Face("tv.stand", 26, 14, c =>
        {
            Pix.Raised(c, 0, 0, 26, 14, Wood);
            Pix.Sunken(c, 3, 3, 20, 8, Wood);
            c.Rect(12, 6, 2, 2, WoodLight.Light);
        });
        var standTop = kit.Face("tv.stand.top", 26, 16, c => TopFace(c, WoodLight));
        var standSide = kit.Face("tv.stand.side", 16, 14, c => Pix.Raised(c, 0, 0, 16, 14, WoodDark));
        kit.Box(3, 29, 2, 18, 0, 14, standTop, stand, standSide, standSide);

        var screen = kit.Frames("tv.front", 22, 20, TelevisionFrames, 2f, PaintTelevision);
        var setTop = kit.Face("tv.top", 22, 10, c => TopFace(c, Dark));
        var setSide = kit.Face("tv.side", 10, 20, c => Pix.Raised(c, 0, 0, 10, 20, Dark));
        kit.Box(5, 27, 4, 14, 14, 34, setTop, screen, setSide, setSide);
    }

    private static void Bookshelf(KitBuilder kit)
    {
        var front = kit.Face("bookshelf.front", 30, 52, c =>
        {
            Pix.Raised(c, 0, 0, 30, 52, WoodDark);
            c.Rect(2, 2, 26, 48, Rgb(74, 52, 44));
            Color[] spines = { Rgb(200, 66, 66), Rgb(66, 114, 200), Rgb(76, 160, 96), Rgb(230, 190, 76), Rgb(150, 96, 176), Rgb(236, 232, 220) };
            int[] widths = { 3, 2, 4, 3, 3, 2, 4, 3, 2, 3 }, heights = { 12, 14, 11, 13, 12, 14, 10, 13 };
            for (int shelf = 0; shelf < 3; shelf++)
            {
                int floor = 17 + shelf * 16;
                c.HLine(2, floor, 26, WoodDark.Light);
                c.HLine(2, floor + 1, 26, WoodDark.Dark);
                int x = 3;
                for (int i = 0; x + widths[(i + shelf * 3) % widths.Length] <= 27; i++)
                {
                    int bw = widths[(i + shelf * 3) % widths.Length], bh = heights[(i * 3 + shelf) % heights.Length];
                    var col = spines[(i * 2 + shelf * 5 + i / 3) % spines.Length];
                    c.Rect(x, floor - bh, bw, bh, col);
                    c.VLine(x, floor - bh, bh, PixelCanvas.Light1(col, 0.35f));
                    c.HLine(x, floor - bh + 3, bw, PixelCanvas.Shadow(col, 0.3f));
                    // Now and then a gap where a book has been taken out
                    x += bw + ((i + shelf) % 4 == 3 ? 2 : 0);
                }
            }
        });
        var top = kit.Face("bookshelf.top", 30, 14, c => TopFace(c, Wood));
        var side = kit.Face("bookshelf.side", 14, 52, c => Pix.Raised(c, 0, 0, 14, 52, WoodDark));
        kit.Box(1, 31, 0, 14, 0, 52, top, front, side, side);
    }

    /// <summary>A table as wide as its tiles and as deep: one tile deep, or a square table of two by two.</summary>
    private static void Table(KitBuilder kit, int w, int d, bool home)
    {
        int tw = w - 6, td = d - 10;
        var top = kit.Face(td == 22 ? $"table.top.{tw}.{home}" : $"table.top.{tw}x{td}.{home}", tw, td, c =>
        {
            TopFace(c, WoodLight);
            for (int y = 7; y < td - 2; y += 7) c.HLine(1, y, tw - 2, WoodLight.Dark);
            if (home)
            {
                // A lace runner down the middle
                c.Rect(8, td / 2 - 6, tw - 16, 12, Rgb(250, 246, 236));
                Pix.Border(c, 8, td / 2 - 6, tw - 16, 12, Rgb(226, 214, 196));
            }
            else
            {
                // An open book and a sheet of notes
                c.Rect(7, 6, 12, 9, Rgb(250, 250, 250));
                c.VLine(13, 6, 9, Rgb(200, 204, 216));
                c.HLine(8, 8, 4, Rgb(160, 166, 184));
                c.HLine(8, 11, 4, Rgb(160, 166, 184));
                c.HLine(15, 9, 3, Rgb(160, 166, 184));
                c.Rect(tw - 17, 8, 9, 8, Rgb(244, 238, 216));
                c.HLine(tw - 15, 11, 5, Rgb(170, 160, 140));
            }
        });
        var edge = kit.Face($"table.edge.{tw}", tw, 3, c => Edge(c, WoodLight));
        var edgeSide = kit.Face(td == 22 ? "table.edge.side" : $"table.edge.side.{td}", td, 3, c => Edge(c, Wood));
        kit.Box(3, w - 3, 5, d - 5, 20, 23, top, edge, edgeSide, edgeSide);
        foreach (int x in new[] { 5, w - 8 })
            foreach (int z in new[] { 7, d - 10 })
                kit.Block("table.leg", WoodDark, x, x + 3, z, z + 3, 0, 20);
        if (home) kit.Sprite(kit.Face("vase", 12, 16, PaintVase), w / 2f, d / 2f, 23);
    }

    private static void Chair(KitBuilder kit, Prop p, Map map)
    {
        kit.Block("chair.seat", WoodLight, 9, 23, 10, 24, 12, 14);
        foreach (int x in new[] { 9, 21 })
            foreach (int z in new[] { 10, 22 })
                kit.Block("chair.leg", WoodDark, x, x + 2, z, z + 2, 0, 12);

        // The back is on the side away from the table next to it
        bool TableAt(int x, int y) => map.Props.Exists(o => o.Type == PropType.Table && o.Covers(x, y));
        if (TableAt(p.X + 1, p.Y)) kit.Block("chair.back", Wood, 9, 11, 10, 24, 14, 28);
        else if (TableAt(p.X - 1, p.Y)) kit.Block("chair.back", Wood, 21, 23, 10, 24, 14, 28);
        else if (TableAt(p.X, p.Y - 1)) kit.Block("chair.back", Wood, 9, 23, 22, 24, 14, 28);
        else kit.Block("chair.back", Wood, 9, 23, 10, 12, 14, 28);
    }

    private static void Sofa(KitBuilder kit, Prop p, Map map, int w, int d)
    {
        var shade = Tone.Of(RedFabric.Dark);
        kit.Block("sofa.base", shade, 3, w - 3, 3, d - 3, 0, 9);

        // Two seat cushions with a seam between them
        int cw = w - 6, cd = d - 6;
        var cushions = kit.Face($"sofa.cushions.{cw}x{cd}", cw, cd, c =>
        {
            TopFace(c, RedFabric);
            if (cd > cw) { c.HLine(1, cd / 2, cw - 2, RedFabric.Dark); c.HLine(1, cd / 2 + 1, cw - 2, RedFabric.Light); }
            else { c.VLine(cw / 2, 1, cd - 2, RedFabric.Dark); c.VLine(cw / 2 + 1, 1, cd - 2, RedFabric.Light); }
        });
        var cushionFront = kit.Face($"sofa.cushion.front.{cw}", cw, 4, c => Edge(c, RedFabric));
        var cushionSide = kit.Face($"sofa.cushion.side.{cd}", cd, 4, c => Edge(c, RedFabric));
        kit.Box(3, w - 3, 3, d - 3, 9, 13, cushions, cushionFront, cushionSide, cushionSide);

        // The back stands against the wall the sofa is beside; the arms close its two ends
        bool west = p.X <= 1, east = p.X + p.Width >= map.Width - 1;
        if (west) kit.Block("sofa.back", RedFabric, 3, 9, 3, d - 3, 0, 26);
        else if (east) kit.Block("sofa.back", RedFabric, w - 9, w - 3, 3, d - 3, 0, 26);
        else kit.Block("sofa.back", RedFabric, 3, w - 3, 3, 9, 0, 26);
        if (west || east)
        {
            kit.Block("sofa.arm", RedFabric, 3, w - 3, 3, 8, 0, 18);
            kit.Block("sofa.arm", RedFabric, 3, w - 3, d - 8, d - 3, 0, 18);
        }
        else
        {
            kit.Block("sofa.arm", RedFabric, 3, 8, 3, d - 3, 0, 18);
            kit.Block("sofa.arm", RedFabric, w - 8, w - 3, 3, d - 3, 0, 18);
        }
    }

    /// <summary>Eight wooden steps climbing toward the back wall, with a newel post at the foot.</summary>
    private static void Stairs(KitBuilder kit, int d)
    {
        const int steps = 8;
        int run = d / steps;
        var tread = kit.Face("stairs.tread", 26, run, c =>
        {
            c.Rect(0, 0, 26, run, WoodLight.Base);
            c.HLine(0, run - 1, 26, WoodLight.Light);
            c.HLine(0, 0, 26, WoodLight.Dark);
        });
        var riser = kit.Face("stairs.riser", 26, 9, c => Pix.Raised(c, 0, 0, 26, 9, Wood));
        for (int i = 0; i < steps; i++)
        {
            int z1 = d - i * run, top = (i + 1) * 9;
            var side = kit.Face($"stairs.side.{top}", run, top, c => Pix.Raised(c, 0, 0, run, top, WoodDark));
            kit.Box(3, 29, z1 - run, z1, 0, top, tread, null, side, null);
            kit.Box(3, 29, z1 - run, z1, top - 9, top, null, riser);
            // A banister that climbs with the steps (and stops under the top of the wall)
            kit.Block("stairs.rail", WoodDark, 29, 31, z1 - run, z1, top, Math.Min(top + 16, WallHeight - 2));
        }
        kit.Block("stairs.newel", WoodDark, 1, 4, d - 4, d - 1, 0, 30);
    }

    // ------------------------------------------------------------------ shops and Centers

    /// <summary>A service counter: a panelled body in the building's colour under a pale top with a tray on it.</summary>
    private static void Counter(KitBuilder kit, int w, int d, bool center, StoreArt.Palette? store = null)
    {
        // A clothing floor's counter takes its finish's colour (plan 47 · WD7a, second sitting)
        var accent = store?.Accent ?? (center ? CenterRed : MartBlue);
        string name = store != null ? $"counter.{store.Name}" : center ? "counter.center" : "counter.mart";
        bool lengthwise = d > w;
        int x0 = lengthwise ? 5 : 1, x1 = w - x0, z0 = lengthwise ? 1 : 5, z1 = d - z0;

        Art Panel(int width, bool emblem) => kit.Face($"{name}.panel.{width}.{emblem}", width, 24, c =>
        {
            Pix.Raised(c, 0, 0, width, 24, accent);
            c.Rect(1, 13, width - 2, 2, Rgb(250, 250, 252));
            c.Rect(1, 21, width - 2, 2, accent.Dark);
            for (int x = 16; x < width - 4; x += 32) { c.VLine(x, 1, 20, accent.Dark); c.VLine(x + 1, 1, 20, accent.Light); }
            if (emblem) BuildingArt.BallRoundel(c, width / 2 - 8, 3, 16);
        });
        kit.Box(x0, x1, z0, z1, 0, 24, null, Panel(x1 - x0, center && !lengthwise), Panel(z1 - z0, false), Panel(z1 - z0, false));

        int tw = x1 - x0 + 4, td = z1 - z0 + 4;
        var top = kit.Face($"{name}.top.{tw}x{td}", tw, td, c =>
        {
            TopFace(c, Enamel);
            // A tray where things are handed over
            if (lengthwise) Pix.Sunken(c, 6, td / 2 - 10, tw - 12, 20, Tone.Of(Enamel.Dark));
            else Pix.Sunken(c, tw / 2 - 16, 6, 32, td - 12, Tone.Of(Enamel.Dark));
        });
        var edge = kit.Face($"{name}.edge.{tw}", tw, 3, c => Edge(c, Enamel));
        var edgeSide = kit.Face($"{name}.edge.{td}", td, 3, c => Edge(c, Enamel));
        kit.Box(x0 - 2, x1 + 2, z0 - 2, z1 + 2, 24, 27, top, edge, edgeSide, edgeSide);
    }

    /// <summary>
    /// The held faces of a Pokémon Center's machine (plan 09 · L12; <see cref="MapScene.Hold"/>): its tray, which
    /// shows the balls a healing lays on it, and the console's front, whose screen changes while it works.
    /// </summary>
    public const string HealerTray = "healer.top", HealerFront = "healer.front";

    /// <summary>
    /// The machine behind a Center's counter (style guide, "Rooms", "Machines at work"): a tray of six sockets over a
    /// console, empty until a healing lays the team's balls on it and lights them.
    /// </summary>
    private static void HealingMachine(KitBuilder kit)
    {
        var front = kit.Held(HealerFront, 28, 28, 2, PaintHealerFront);
        var top = kit.Held(HealerTray, 28, 22, SetPieces.TrayFrames, PaintHealerTray);
        var side = kit.Face("healer.side", 22, 28, c => Pix.Raised(c, 0, 0, 22, 28, Tone.Of(Casing.Dark)));
        kit.Box(2, 30, 0, 22, 0, 28, top, front, side, side);
    }

    /// <summary>The console's front: its screen with three lines of text at rest, and a white cross on a brighter blue while the machine works.</summary>
    internal static void PaintHealerFront(PixelCanvas c, int frame)
    {
        Pix.Raised(c, 0, 0, 28, 28, Casing);
        Screen(c, 3, 4, 14, 10);
        if (frame == 1)
        {
            // (The cross stands in the screen's upper half: the counter before the machine hides the rest)
            c.Rect(3, 4, 14, 10, Rgb(150, 206, 250));
            c.Rect(9, 5, 2, 4, Rgb(250, 250, 252));
            c.Rect(7, 6, 6, 2, Rgb(250, 250, 252));
        }
        c.Rect(20, 5, 2, 2, Rgb(236, 70, 70));
        c.Rect(23, 5, 2, 2, Rgb(250, 208, 70));
        c.Rect(20, 9, 2, 2, Rgb(98, 220, 120));
        Pix.Sunken(c, 3, 18, 22, 6, Casing);
    }

    /// <summary>
    /// The tray in one of its frames (<see cref="SetPieces.TrayFrame"/>): six sockets in two rows of three, a ball in
    /// each of the first so many from the back row's left, and with the balls lit the tray's floor turned to light.
    /// </summary>
    internal static void PaintHealerTray(PixelCanvas c, int frame)
    {
        var (balls, lit) = SetPieces.OnTray(frame);
        TopFace(c, Casing);
        Pix.Sunken(c, 2, 2, 24, 18, lit ? Tone.Of(206, 236, 250) : Tone.Of(Casing.Dark));
        for (int i = 0; i < SetPieces.MostBalls; i++)
        {
            int x = 4 + i % 3 * 7, y = 4 + i / 3 * 8;
            if (i >= balls)
            {
                // An empty socket: a dimple with a darker lip along its top
                Pix.Disc(c, x, y, 6, Rgb(104, 112, 138));
                c.HLine(x + 1, y, 4, Rgb(80, 86, 110));
                continue;
            }
            Pix.Disc(c, x, y, 6, Ink);
            c.Rect(x + 1, y + 1, 4, 2, lit ? Rgb(255, 150, 130) : Rgb(236, 64, 56));
            c.Rect(x + 1, y + 3, 4, 2, lit ? Rgb(255, 252, 230) : Rgb(250, 250, 252));
        }
    }

    /// <summary>A waiting-room bench: a cushioned seat and back on steel legs.</summary>
    private static void Bench(KitBuilder kit, int w)
    {
        foreach (int x in new[] { 6, w - 9 }) kit.Block("bench.leg", Steel, x, x + 3, 12, 20, 0, 9);
        int sw = w - 6;
        var seat = kit.Face($"bench.seat.{sw}", sw, 16, c =>
        {
            TopFace(c, BlueFabric);
            c.VLine(sw / 2, 1, 14, BlueFabric.Dark);
            c.VLine(sw / 2 + 1, 1, 14, BlueFabric.Light);
        });
        var seatFront = kit.Face($"bench.seat.front.{sw}", sw, 4, c => Edge(c, BlueFabric));
        var seatSide = kit.Face("bench.seat.side", 16, 4, c => Edge(c, BlueFabric));
        kit.Box(3, w - 3, 8, 24, 9, 13, seat, seatFront, seatSide, seatSide);

        var back = kit.Face($"bench.back.{sw}", sw, 14, c =>
        {
            Pix.Raised(c, 0, 0, sw, 14, BlueFabric);
            c.VLine(sw / 2, 1, 12, BlueFabric.Dark);
            c.VLine(sw / 2 + 1, 1, 12, BlueFabric.Light);
        });
        var backTop = kit.Face($"bench.back.top.{sw}", sw, 3, c => TopFace(c, BlueFabric));
        var backSide = kit.Face("bench.back.side", 3, 14, c => Pix.Raised(c, 0, 0, 3, 14, BlueFabric));
        kit.Box(3, w - 3, 5, 8, 13, 27, backTop, back, backSide, backSide);
    }

    /// <summary>A shop shelf: three rows of goods in a steel frame.</summary>
    private static void StoreShelf(KitBuilder kit, int w, bool againstWall)
    {
        int sw = w - 2, z0 = againstWall ? 0 : 6, z1 = againstWall ? 20 : 26;
        var front = ShelfFront(kit, sw);
        var top = kit.Face($"shelf.top.{sw}", sw, z1 - z0, c => TopFace(c, Steel));
        var side = kit.Face($"shelf.side.{z1 - z0}", z1 - z0, 44, c => Pix.Raised(c, 0, 0, z1 - z0, 44, Tone.Of(Steel.Dark)));
        kit.Box(1, w - 1, z0, z1, 0, 44, top, front, side, side);
    }

    /// <summary>
    /// Shelves hung on the back wall (style guide, "Rooms": a wall of shelves): the store shelf's front six texels
    /// proud of the wall its row is, over the floor before it.
    /// </summary>
    private static void WallShelf(KitBuilder kit, int w)
    {
        const int proud = 6;
        int sw = w - 2;
        var top = kit.Face($"shelf.wall.top.{sw}", sw, proud, c => TopFace(c, Steel));
        var side = kit.Face("shelf.wall.side", proud, 44, c => Pix.Raised(c, 0, 0, proud, 44, Tone.Of(Steel.Dark)));
        kit.Box(1, w - 1, 32, 32 + proud, 0, 44, top, ShelfFront(kit, sw), side, side);
    }

    /// <summary>
    /// A blackboard on the back wall (style guide, "Rooms": a blackboard): dark green in a wooden frame with a ledge,
    /// three rows of chalk on it, over the tiles it is read from.
    /// </summary>
    private static void Blackboard(KitBuilder kit, int w)
    {
        const int high = 30;
        int bw = w;
        var art = kit.Face($"blackboard.{bw}", bw, high, c =>
        {
            var frame = Tone.Of(Rgb(150, 104, 66));
            var board = Rgb(46, 92, 74);
            var chalk = Rgb(226, 232, 220);
            // The frame, and under it the ledge the chalk lies on
            Pix.Raised(c, 0, 0, bw, high - 4, frame);
            Pix.Raised(c, 0, high - 4, bw, 4, frame);
            c.Rect(2, 2, bw - 4, high - 8, board);
            c.HLine(2, 2, bw - 4, PixelCanvas.Shadow(board, 0.25f));
            c.VLine(2, 2, high - 8, PixelCanvas.Shadow(board, 0.25f));
            // Writing: three rows, each a run of words of different lengths
            for (int row = 0; row < 3; row++)
            {
                int y = 6 + row * 6, x = 6 + row * 2;
                for (int word = 0; ; word++)
                {
                    int length = 6 + (word * 7 + row * 5) % 9;
                    if (x + length > bw - 6) break;
                    c.Rect(x, y, length, 2, chalk);
                    x += length + 4;
                }
            }
            // A stick of chalk and the duster on the ledge
            c.Rect(8, high - 3, 6, 2, chalk);
            c.Rect(bw - 20, high - 3, 10, 2, Rgb(96, 110, 150));
        });
        kit.Card(0, w, 32.5f, 36, 36 + high, art);
    }

    /// <summary>The front of a shelf of goods: a steel frame, three boards, and boxes, tins and bottles in clusters of a kind.</summary>
    private static Art ShelfFront(KitBuilder kit, int sw) =>
        kit.Face($"shelf.front.{sw}", sw, 44, c =>
        {
            Pix.Raised(c, 0, 0, sw, 44, Steel);
            c.Rect(2, 2, sw - 4, 40, Rgb(86, 92, 112));
            Color[] goods = { Rgb(232, 84, 84), Rgb(84, 150, 232), Rgb(250, 206, 76), Rgb(120, 200, 110), Rgb(236, 236, 240), Rgb(170, 104, 200) };
            for (int shelf = 0; shelf < 3; shelf++)
            {
                int floor = 14 + shelf * 13;
                c.HLine(2, floor, sw - 4, Steel.Light);
                c.HLine(2, floor + 1, sw - 4, Steel.Dark);
                for (int i = 0; 3 + i * 6 + 5 <= sw - 3; i++)
                {
                    // Boxes, tins and bottles in clusters of a kind
                    int kind = (i / 2 + shelf) % 3, x = 3 + i * 6;
                    var col = goods[(i / 2 * 2 + shelf * 3) % goods.Length];
                    int h = kind == 0 ? 9 : kind == 1 ? 6 : 10, bw = kind == 2 ? 3 : 5;
                    c.Rect(x, floor - h, bw, h, col);
                    c.HLine(x, floor - h, bw, PixelCanvas.Light1(col, 0.4f));
                    c.VLine(x + bw - 1, floor - h + 1, h - 1, PixelCanvas.Shadow(col, 0.3f));
                    if (kind == 2) c.Rect(x + 1, floor - h - 2, 1, 2, PixelCanvas.Shadow(col, 0.3f));
                    else if (h >= 9) c.Rect(x + 1, floor - h + 3, bw - 2, 3, Rgb(250, 250, 252));
                }
            }
        });

    // ------------------------------------------------------------------ laboratories

    /// <summary>A long desk: drawers either side of a knee hole, a pale top with a monitor, a keyboard and papers.</summary>
    private static void LabDesk(KitBuilder kit, int w)
    {
        int bw = w - 2;
        var front = kit.Face($"labdesk.front.{bw}", bw, 22, c =>
        {
            Pix.Raised(c, 0, 0, bw, 22, LabBlue);
            foreach (int x in new[] { 2, bw - 30 })
                for (int row = 0; row < 3; row++)
                {
                    Pix.Sunken(c, x, 2 + row * 6, 28, 6, LabBlue);
                    c.Rect(x + 12, 4 + row * 6, 4, 2, Steel.Light);
                }
            if (bw > 80) c.Rect(34, 3, bw - 68, 18, LabBlue.Deep);
        });
        var side = kit.Face("labdesk.side", 22, 22, c => Pix.Raised(c, 0, 0, 22, 22, Tone.Of(LabBlue.Dark)));
        kit.Box(1, w - 1, 5, 27, 0, 22, null, front, side, side);

        int tw = w + 2;
        var top = kit.Face($"labdesk.top.{tw}", tw, 26, c =>
        {
            TopFace(c, Enamel);
            // A blotter, loose papers, a book, and a keyboard in front of the monitor
            Pix.Raised(c, 10, 8, 26, 14, Tone.Of(96, 168, 120));
            c.Rect(42, 6, 10, 13, Rgb(250, 250, 250));
            c.HLine(44, 9, 6, Rgb(160, 166, 184));
            c.HLine(44, 12, 6, Rgb(160, 166, 184));
            c.HLine(44, 15, 4, Rgb(160, 166, 184));
            if (tw > 100)
            {
                Pix.Raised(c, 58, 9, 12, 9, Tone.Of(200, 66, 66));
                Pix.Raised(c, tw - 46, 16, 26, 7, Steel);
                for (int x = tw - 44; x < tw - 22; x += 3) c.Rect(x, 18, 2, 3, Steel.Dark);
            }
        });
        var edge = kit.Face($"labdesk.edge.{tw}", tw, 3, c => Edge(c, Enamel));
        var edgeSide = kit.Face("labdesk.edge.side", 26, 3, c => Edge(c, Enamel));
        kit.Box(-1, w + 1, 3, 29, 22, 25, top, edge, edgeSide, edgeSide);

        if (w > 100) Monitor(kit, w - 44, 7, 25);
    }

    /// <summary>A tall cabinet of instruments two tiles deep; its console faces into the room.</summary>
    private static void LabMachine(KitBuilder kit, int d, bool facesEast, bool facesWest)
    {
        int cd = d - 4;
        Art Console(int width) => kit.Face($"machine.console.{width}", width, 56, c =>
        {
            Pix.Raised(c, 0, 0, width, 56, Casing);
            // A screen of readings, rows of lamps, then a keyboard shelf and vents
            Pix.Sunken(c, 4, 4, width - 8, 18, Tone.Of(40, 52, 70));
            int[] bars = { 14, 9, 17, 6, 12 };
            for (int i = 0; i < bars.Length; i++) c.HLine(7, 7 + i * 3, Math.Min(bars[i], width - 14), Rgb(110, 230, 150));
            Color[] lamps = { Rgb(236, 70, 70), Rgb(250, 208, 70), Rgb(98, 220, 120), Rgb(96, 160, 240) };
            for (int i = 0; 5 + i * 5 + 3 <= width - 4; i++) c.Rect(5 + i * 5, 26, 3, 2, lamps[i % lamps.Length]);
            Pix.Raised(c, 4, 32, width - 8, 7, Steel);
            for (int x = 6; x + 3 <= width - 5; x += 4) c.Rect(x, 34, 3, 3, Steel.Dark);
            for (int y = 43; y < 52; y += 3) c.HLine(5, y, width - 10, Casing.Dark);
        });
        Art Plain(int width) => kit.Face($"machine.plain.{width}", width, 56, c =>
        {
            Pix.Raised(c, 0, 0, width, 56, Casing);
            for (int y = 8; y < 20; y += 3) c.HLine(4, y, width - 8, Casing.Dark);
        });
        var top = kit.Face($"machine.top.{cd}", 26, cd, c =>
        {
            TopFace(c, Casing);
            Pix.Sunken(c, 5, 6, 16, cd - 12, Tone.Of(Casing.Dark));
        });

        Art south = facesEast || facesWest ? Plain(26) : Console(26);
        Art west = facesWest ? Console(cd) : Plain(cd), east = facesEast ? Console(cd) : Plain(cd);
        kit.Box(3, 29, 2, d - 2, 0, 56, top, south, west, east);
    }

    /// <summary>A computer on a small desk, for PC tiles.</summary>
    /// <summary>
    /// A bed (style guide, "Rooms"): a wooden frame and headboard, a cream pillow, the sheet turned back over a blue
    /// blanket quilted in lines, its head against the north wall.
    /// </summary>
    private static void Bed(KitBuilder kit, int d)
    {
        int length = d - 4;
        var top = kit.Face($"bed.top.{length}", 26, length, c =>
        {
            TopFace(c, BlueFabric);
            Pix.Raised(c, 4, 3, 18, 9, Cream);
            c.Rect(1, 14, 24, 4, Cream.Light);
            c.HLine(1, 17, 24, Cream.Dark);
            for (int y = 25; y < length - 3; y += 8) c.HLine(2, y, 22, BlueFabric.Dark);
        });
        var foot = kit.Face("bed.foot", 26, 14, c =>
        {
            Pix.Raised(c, 0, 0, 26, 14, Wood);
            c.Rect(1, 1, 24, 6, BlueFabric.Base);
            c.HLine(1, 6, 24, BlueFabric.Dark);
        });
        var side = kit.Face($"bed.side.{length}", length, 14, c =>
        {
            Pix.Raised(c, 0, 0, length, 14, WoodDark);
            c.Rect(1, 1, length - 2, 6, BlueFabric.Dark);
        });
        kit.Box(3, 29, 3, 3 + length, 0, 14, top, foot, side, side);
        var head = kit.Face("bed.head", 28, 26, c =>
        {
            Pix.Raised(c, 0, 0, 28, 26, WoodDark);
            Pix.Sunken(c, 4, 4, 20, 14, WoodDark);
        });
        var headTop = kit.Face("bed.head.top", 28, 3, c => TopFace(c, Wood));
        var headSide = kit.Face("bed.head.side", 3, 26, c => Pix.Raised(c, 0, 0, 3, 26, WoodDark));
        kit.Box(2, 30, 0, 3, 0, 26, headTop, head, headSide, headSide);
    }

    /// <summary>
    /// The held face of the screen of the PC on a tile (plan 09 · L12; <see cref="MapScene.Hold"/>): each PC that is
    /// used has a screen of its own, so switching one on leaves the others dark.
    /// </summary>
    public static string PcScreen(int tx, int ty) => $"{PcScreenPrefix}{tx}.{ty}";

    /// <summary>What every used PC's screen is keyed by, before its tile.</summary>
    public const string PcScreenPrefix = "pc.screen.";

    /// <summary>Whether the PC on a tile is one somebody uses (a terminal stands on it): its screen is dark until it is switched on.</summary>
    public static bool IsTerminal(Map map, int tx, int ty)
    {
        foreach (var npc in map.Everyone)
            if (npc.IsPCTerminal && npc.GridX == tx && npc.GridY == ty) return true;
        return false;
    }

    /// <param name="terminal">A PC that is used: its screen is a held face, dark until a script switches it on. Any other computer keeps its lit screen.</param>
    public static void BuildPc(KitBuilder kit, int tx, int ty, bool terminal = false)
    {
        kit.Origin = new Vector3(tx, 0, ty);
        var front = kit.Face("pc.desk.front", 28, 15, c => Pix.Raised(c, 0, 0, 28, 15, Wood));
        var top = kit.Face("pc.desk.top", 28, 24, c =>
        {
            TopFace(c, WoodLight);
            Pix.Raised(c, 6, 14, 16, 7, Steel);
            for (int x = 8; x < 20; x += 3) c.Rect(x, 16, 2, 3, Steel.Dark);
        });
        var side = kit.Face("pc.desk.side", 24, 15, c => Pix.Raised(c, 0, 0, 24, 15, WoodDark));
        kit.Box(2, 30, 0, 24, 0, 15, top, front, side, side);
        Monitor(kit, 7, 3, 15, terminal ? PcScreen(tx, ty) : null);
    }

    private static void Monitor(KitBuilder kit, float x, float z, float y, string? held = null)
    {
        var front = held != null
            ? kit.Held(held, 18, 16, SetPieces.PcFrames, PaintMonitor)
            : kit.Face("monitor.front", 18, 16, c => PaintMonitor(c, SetPieces.PcLit));
        var top = kit.Face("monitor.top", 18, 8, c => TopFace(c, Casing));
        var side = kit.Face("monitor.side", 8, 16, c => Pix.Raised(c, 0, 0, 8, 16, Tone.Of(Casing.Dark)));
        kit.Box(x, x + 18, z, z + 8, y, y + 16, top, front, side, side);
    }

    /// <summary>
    /// A monitor's front in one of a PC's three frames (style guide, "Rooms", "Machines at work"): dark, with a line
    /// of reflection and a red lamp; starting, a bright line across the deep blue and an amber lamp; on, the lit
    /// screen with its three lines of text and a green lamp.
    /// </summary>
    internal static void PaintMonitor(PixelCanvas c, int frame)
    {
        Pix.Raised(c, 0, 0, 18, 16, Casing);
        switch (frame)
        {
            case SetPieces.PcDark:
                c.Rect(1, 1, 16, 12, Dark.Base);
                c.Rect(2, 2, 14, 10, Rgb(36, 40, 58));
                for (int i = 0; i < 3; i++) c.Rect(3 + i * 2, 5 - i, 2, 1, Rgb(58, 64, 88));
                c.Rect(14, 13, 2, 2, Rgb(170, 70, 70));
                break;
            case SetPieces.PcStarting:
                c.Rect(1, 1, 16, 12, Dark.Base);
                c.Rect(2, 2, 14, 10, ScreenDeep);
                c.HLine(2, 7, 14, ScreenLine);
                c.Rect(14, 13, 2, 2, Amber);
                break;
            default:
                Screen(c, 2, 2, 14, 10);
                c.Rect(14, 13, 2, 2, Rgb(98, 220, 120));
                break;
        }
    }

    // ------------------------------------------------------------------ floor and walls

    private static void Rug(KitBuilder kit, int w, int d, bool center)
    {
        int rw = w - 6, rd = d - 6;
        var art = kit.Face($"rug.{center}.{rw}x{rd}", rw, rd, c =>
        {
            var field = center ? Rgb(236, 120, 130) : Rgb(196, 76, 60);
            var trim = center ? Rgb(250, 236, 238) : Rgb(236, 196, 110);
            var deep = PixelCanvas.Shadow(field, 0.25f);
            c.Rect(0, 0, rw, rd, field);
            Pix.Border(c, 0, 0, rw, rd, deep);
            c.Rect(3, 3, rw - 6, 2, trim);
            c.Rect(3, rd - 5, rw - 6, 2, trim);
            c.Rect(3, 3, 2, rd - 6, trim);
            c.Rect(rw - 5, 3, 2, rd - 6, trim);
            if (center)
            {
                BuildingArt.BallRoundel(c, rw / 2 - 13, rd / 2 - 13, 26);
                return;
            }
            // A stepped diamond in the middle and a small one in each corner
            for (int i = 0; i < 12; i += 2)
            {
                c.Rect(rw / 2 - 2 - i * 2, rd / 2 - 12 + i, 4 + i * 4, 2, trim);
                c.Rect(rw / 2 - 2 - i * 2, rd / 2 + 10 - i, 4 + i * 4, 2, trim);
            }
            for (int i = 0; i < 6; i += 2)
            {
                c.Rect(rw / 2 - 2 - i * 2, rd / 2 - 6 + i, 4 + i * 4, 2, field);
                c.Rect(rw / 2 - 2 - i * 2, rd / 2 + 4 - i, 4 + i * 4, 2, field);
            }
            foreach (int x in new[] { 9, rw - 13 })
                foreach (int y in new[] { 9, rd - 13 })
                {
                    c.Rect(x + 1, y, 2, 4, trim);
                    c.Rect(x, y + 1, 4, 2, trim);
                }
        });
        kit.Decal(3, w - 3, 3, d - 3, 0.006f, art);
    }

    /// <summary>
    /// A window in the back wall: two panes that show the sky (and turn to its colour as the day goes), curtains
    /// tied back at the sides, a rod above and a sill below.
    /// </summary>
    private static void Window(KitBuilder kit, int w, HouseLook? house)
    {
        int fw = w - 12;
        var art = kit.Face(house == null ? $"window.{fw}" : $"window.{fw}.{house.Name}", fw, 38, c =>
        {
            var frame = Rgb(250, 248, 240);
            var shade = Rgb(206, 206, 216);
            c.Rect(0, 3, fw, 35, frame);
            c.VLine(fw - 1, 3, 35, shade);
            int pane = (fw - 6) / 2;
            foreach (int x in new[] { 2, 4 + pane })
            {
                for (int py = 0; py < 31; py++)
                    for (int px = 0; px < pane; px++)
                    {
                        // The sky by day: paler toward the horizon, with the frame's shadow at the top
                        var sky = py == 0 || px == 0 ? Rgb(120, 176, 232) : py < 12 ? Rgb(150, 204, 246) : py < 22 ? Rgb(178, 220, 250) : Rgb(206, 234, 252);
                        c.SetRaw(x + px, 5 + py, new Color(sky.R, sky.G, sky.B, ArtSheet.HomeLight));
                    }
                c.HLine(x, 19, pane, frame);
                c.HLine(x, 20, pane, shade);
            }

            // Curtains gathered to each side, and the rod they hang from
            var cloth = house != null ? Tone.Of(house.Curtain) : Tone.Of(236, 208, 168);
            for (int py = 0; py < 31; py++)
            {
                int span = py < 20 ? 9 - py / 4 : 4 + (py - 20) / 3;
                for (int i = 0; i < span; i++)
                {
                    var col = i == span - 1 ? cloth.Dark : i % 3 == 1 ? cloth.Light : cloth.Base;
                    c.SetRaw(2 + i, 5 + py, col);
                    c.SetRaw(fw - 3 - i, 5 + py, col);
                }
            }
            c.Rect(0, 0, fw, 2, WoodDark.Base);
            c.HLine(0, 0, fw, WoodDark.Light);
        });
        kit.Card(6, w - 6, 32.5f, 28, 66, art);
        kit.Block("window.sill", Tone.Of(250, 248, 240), 4, w - 4, 32, 35, 26, 28);
    }

    // ------------------------------------------------------------------ shared painting

    /// <summary>A face seen from above: the material with a light line where it meets the front and the left side.</summary>
    private static void TopFace(PixelCanvas c, Tone t)
    {
        c.Rect(0, 0, c.Width, c.Height, t.Base);
        c.HLine(0, c.Height - 1, c.Width, t.Light);
        c.VLine(0, 0, c.Height, t.Light);
        c.HLine(0, 0, c.Width, t.Dark);
        c.VLine(c.Width - 1, 0, c.Height, t.Dark);
    }

    /// <summary>The thin front of a slab: light above, dark below.</summary>
    private static void Edge(PixelCanvas c, Tone t)
    {
        for (int y = 0; y < c.Height; y++)
            c.HLine(0, y, c.Width, y == 0 ? t.Light : y == c.Height - 1 ? t.Dark : t.Base);
    }

    /// <summary>A computer screen: blue, deeper toward the foot, with three lines of text.</summary>
    private static void Screen(PixelCanvas c, int x, int y, int w, int h)
    {
        c.Rect(x - 1, y - 1, w + 2, h + 2, Dark.Base);
        c.Rect(x, y, w, h / 2, ScreenBlue);
        c.Rect(x, y + h / 2, w, h - h / 2, ScreenDeep);
        c.HLine(x + 2, y + 2, w - 6, ScreenLine);
        c.HLine(x + 2, y + 4, w - 4, ScreenLine);
        c.HLine(x + 2, y + 6, w - 8, ScreenLine);
    }

    /// <summary>A leafy plant in a terracotta pot: a sprite 28 by 46.</summary>
    public static void PaintPlant(PixelCanvas c)
    {
        // Leaves: three overlapping clumps, lightest on the upper left
        foreach (var (cx, cy, rx, ry) in new[] { (14f, 20f, 12f, 11f), (9f, 11f, 7f, 8f), (19f, 9f, 7f, 8f) })
            for (int y = (int)(cy - ry); y <= (int)(cy + ry); y++)
                for (int x = (int)(cx - rx); x <= (int)(cx + rx); x++)
                {
                    float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                    if (u * u + v * v > 1f) continue;
                    c.Set(x, y, u + v < -0.4f ? LeafLight : u + v > 0.55f ? LeafDark : Leaf);
                }
        foreach (var (x, y) in new[] { (7, 22), (15, 14), (20, 24), (11, 27) })
        {
            c.Rect(x, y, 3, 1, LeafDark);
            c.Rect(x + 1, y + 1, 3, 1, LeafDark);
        }

        // The pot, narrowing toward its foot, with a rim
        var clay = Tone.Of(196, 110, 72);
        for (int y = 32; y <= 44; y++)
        {
            int inset = (y - 32) / 5;
            for (int x = 6 + inset; x <= 21 - inset; x++)
                c.Set(x, y, x == 6 + inset ? clay.Light : x >= 19 - inset ? clay.Dark : clay.Base);
        }
        c.Rect(5, 30, 18, 3, clay.Base);
        c.HLine(5, 30, 18, clay.Light);
        c.HLine(5, 32, 18, clay.Dark);
        Pix.Outline(c);
    }

    /// <summary>A small vase of flowers for a table: a sprite 12 by 16.</summary>
    public static void PaintVase(PixelCanvas c)
    {
        var glaze = Tone.Of(96, 146, 214);
        c.Rect(4, 9, 4, 6, glaze.Base);
        c.VLine(4, 9, 6, glaze.Light);
        c.VLine(7, 9, 6, glaze.Dark);
        c.Rect(3, 11, 6, 3, glaze.Base);
        c.VLine(3, 11, 3, glaze.Light);
        c.Rect(5, 5, 2, 4, Leaf);
        c.Rect(2, 4, 2, 2, Leaf);
        c.Rect(8, 5, 2, 2, Leaf);
        foreach (var (x, y, col) in new[] { (4, 1, Rgb(236, 90, 110)), (1, 2, Rgb(250, 210, 76)), (7, 2, Rgb(252, 252, 252)) })
            c.Rect(x, y, 3, 3, col);
        Pix.Outline(c);
    }

    /// <summary>
    /// A flag over a base's PC (plan 43 · LF8; style guide, "Secret bases", "The flag over the PC"), 24 by 22: a dark
    /// pole along its left and a swallow-tailed pennant, white at the home's first rank, blue at its second, red at its
    /// third and gold at its fourth, with a pale star; a neighbour's is green.
    /// </summary>
    public static void PaintHomeFlag(PixelCanvas c, string which)
    {
        var cloth = which switch
        {
            "rank1" => Tone.Of(226, 222, 212),
            "rank2" => Tone.Of(78, 124, 196),
            "rank3" => Tone.Of(198, 72, 66),
            "rank4" => Tone.Of(226, 182, 66),
            _ => Tone.Of(92, 156, 84)
        };
        c.Rect(1, 0, 2, 22, Rgb(96, 70, 52));
        c.Rect(1, 0, 2, 2, Rgb(226, 190, 90));
        // Row by row, the fly's end notched into a swallow's tail
        for (int y = 3; y <= 14; y++)
        {
            int notch = Math.Max(0, 5 - (int)Math.Abs(y - 8.5f));
            c.HLine(3, y, 19 - notch, y == 3 ? cloth.Light : y == 14 ? cloth.Dark : cloth.Base);
        }
        // A pale star in the hoist's half
        var star = which == "rank1" ? Rgb(110, 118, 150) : Rgb(248, 244, 226);
        c.Rect(9, 6, 2, 6, star);
        c.Rect(7, 8, 6, 2, star);
        Pix.Outline(c);
    }

    /// <summary>A landscape in a gilt frame, 26 by 20.</summary>
    public static void PaintPainting(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, 26, 20, Tone.Of(198, 156, 86));
        c.Rect(2, 2, 22, 16, Rgb(150, 208, 248));
        c.Rect(2, 9, 22, 3, Rgb(206, 232, 250));
        Pix.Disc(c, 16, 3, 5, Rgb(250, 232, 130));
        // Two hills, the nearer one darker
        for (int x = 2; x < 24; x++)
        {
            int far = 12 - Math.Max(0, 5 - Math.Abs(x - 16)), near = 15 - Math.Max(0, 4 - Math.Abs(x - 7));
            c.VLine(x, far, 18 - far, Rgb(112, 174, 122));
            c.VLine(x, near, 18 - near, Rgb(78, 142, 96));
        }
        Pix.Shade(c, 2, 2, 22, 1, 0.2f);
    }

    /// <summary>A round wall clock, 16 across.</summary>
    public static void PaintClock(PixelCanvas c)
    {
        Pix.Disc(c, 0, 0, 16, WoodDark.Base);
        Pix.Disc(c, 2, 2, 12, Rgb(250, 248, 240));
        foreach (var (x, y, w, h) in new[] { (7, 2, 2, 2), (7, 12, 2, 2), (2, 7, 2, 2), (12, 7, 2, 2) }) c.Rect(x, y, w, h, Ink);
        c.Rect(7, 4, 2, 5, Ink);
        c.Rect(8, 8, 4, 1, Ink);
    }
}

/// <summary>Unit icosphere triangles, used for foliage.</summary>
internal static class Icosphere
{
    private static readonly Vector3[][] Levels = Build();

    private static Vector3[][] Build()
    {
        float t = (1f + MathF.Sqrt(5f)) / 2f;
        var v = new[]
        {
            new Vector3(-1, t, 0), new Vector3(1, t, 0), new Vector3(-1, -t, 0), new Vector3(1, -t, 0),
            new Vector3(0, -1, t), new Vector3(0, 1, t), new Vector3(0, -1, -t), new Vector3(0, 1, -t),
            new Vector3(t, 0, -1), new Vector3(t, 0, 1), new Vector3(-t, 0, -1), new Vector3(-t, 0, 1)
        };
        int[] f =
        {
            0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8,
            3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1
        };
        var level0 = new Vector3[f.Length];
        for (int i = 0; i < f.Length; i++) level0[i] = Vector3.Normalize(v[f[i]]);

        var level1 = new System.Collections.Generic.List<Vector3>();
        for (int i = 0; i < level0.Length; i += 3)
        {
            var a = level0[i]; var b = level0[i + 1]; var c = level0[i + 2];
            var ab = Vector3.Normalize(a + b); var bc = Vector3.Normalize(b + c); var ca = Vector3.Normalize(c + a);
            level1.AddRange(new[] { a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca });
        }
        return new[] { level0, level1.ToArray() };
    }

    /// <summary>
    /// Adds an ellipsoid with smooth normals. Texture coordinates are projected along the dominant axis of each
    /// face (tileable foliage textures hide the seams); <paramref name="sway"/> lets the top move in the wind.
    /// </summary>
    /// <param name="foot">The colour of its underside, climbing to <paramref name="color"/> at its top (style guide, "Livelier land": a crown lit from above); null shades it a little below, as ever.</param>
    public static void Add(MeshBuilder b, Vector3 center, Vector3 radii, Color color, int level, float uvScale, float sway, float jitter = 0.08f, Color? foot = null)
    {
        var tris = Levels[level];
        for (int i = 0; i < tris.Length; i += 3)
        {
            var n0 = tris[i]; var n1 = tris[i + 1]; var n2 = tris[i + 2];
            Vector3 P(Vector3 n) => center + n * radii * (1f + (Noise(n) - 0.5f) * jitter * 2f);
            var p0 = P(n0); var p1 = P(n1); var p2 = P(n2);

            var faceN = n0 + n1 + n2;
            var an = Vector3.Abs(faceN);
            Vector2 UV(Vector3 p) => an.X >= an.Y && an.X >= an.Z ? new(p.Z * uvScale, -p.Y * uvScale)
                : an.Y >= an.Z ? new(p.X * uvScale, p.Z * uvScale)
                : new(p.X * uvScale, -p.Y * uvScale);

            // Darker underneath (less skylight), and sway weighted toward the top of the clump
            Color C(Vector3 n) => MeshBuilder.Sway(foot is { } under ? PixelCanvas.Mix(under, color, Smooth(n.Y * 0.5f + 0.5f)) : MeshBuilder.Scale(color, 0.78f + 0.22f * (n.Y * 0.5f + 0.5f)), sway * (n.Y * 0.5f + 0.5f));
            b.Tri(p0, p1, p2, UV(p0), UV(p1), UV(p2), n0, n1, n2, C(n0), C(n1), C(n2));
        }
    }

    private static float Smooth(float t) => t * t * (3f - 2f * t);

    private static float Noise(Vector3 n)
    {
        int x = (int)MathF.Round(n.X * 50f), y = (int)MathF.Round(n.Y * 50f), z = (int)MathF.Round(n.Z * 50f);
        return GroundBaker.Rand01(x * 31 + z, y, 77);
    }
}
