using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// What stands in Sinnoh's towns besides buildings (style guide, "Props"): fountains, ships, wind turbines,
/// statues, honey trees, cargo, coal, hedges, columns and the rest, each placed by a model of the imported
/// world and as large as that model's tiles. Small things are sprites on upright cards like the street
/// furniture; ships, hedges and columns are boxes with every face painted. No GPU calls.
/// </summary>
internal static partial class Landmarks
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Tone Stone = Tone.Of(176, 172, 170, 198, 194, 190, 124, 120, 130);
    private static readonly Tone PaleStone = Tone.Of(214, 210, 204, 232, 230, 224, 160, 156, 162);
    private static readonly Tone Wood = Tone.Of(188, 134, 84, 216, 166, 110, 140, 96, 64);
    private static readonly Tone DarkWood = Tone.Of(124, 84, 58, 156, 110, 76, 92, 62, 48);
    private static readonly Tone Iron = Tone.Of(72, 74, 92, 106, 110, 130, 48, 48, 64);
    private static readonly Tone Hull = Tone.Of(240, 242, 246, 252, 252, 255, 196, 202, 220);
    private static readonly Tone HullBand = Tone.Of(58, 108, 214, 110, 156, 240, 40, 76, 160);
    private static readonly Tone Funnel = Tone.Of(214, 72, 62, 240, 120, 100, 160, 48, 56);
    private static readonly Tone Bronze = Tone.Of(98, 150, 138, 140, 190, 172, 62, 104, 104);
    private static readonly Color Leaf = Rgb(60, 146, 76), LeafLight = Rgb(106, 196, 98), LeafDark = Rgb(36, 110, 62);
    private static readonly Color Water = Rgb(74, 144, 222), WaterLight = Rgb(150, 206, 246), WaterDark = Rgb(46, 104, 186);
    private static readonly Color Snow = Rgb(226, 234, 246), SnowShade = Rgb(188, 202, 230);
    private static readonly Color Glass = Rgb(170, 218, 246);
    private static readonly Tone Steel = Tone.Of(118, 128, 150, 160, 170, 190, 78, 86, 110);
    private static readonly Color Belt = Rgb(58, 56, 68), BeltJoint = Rgb(40, 38, 50), CoalLump = Rgb(30, 30, 40), CoalGlint = Rgb(120, 120, 136);

    /// <summary>
    /// Whether a Johto Gym's statue is the east one of the pair by the door (plan 20, part r): another of the pair
    /// stands west of it on the same row or the next, so it is turned to look west, toward the way in.
    /// </summary>
    internal static bool GymStatueFacesWest(Map map, Prop prop) =>
        map.Props.Exists(o => !ReferenceEquals(o, prop) && o.Type == PropType.Statue && o.Model == prop.Model && o.X < prop.X && Math.Abs(o.Y - prop.Y) <= 1);

    /// <summary>Rows of art in a tile of real height: how tall something that stands <c>h</c> tiles is drawn.</summary>
    private static int Rows(KitBuilder kit, float tiles, int least, int most) =>
        Math.Clamp((int)MathF.Round(tiles * GroundBaker.ArtTile / kit.VS), least, most);

    /// <summary>
    /// Builds one prop of the world's models; the kit's origin is the north-west corner of its tiles, on the
    /// ground. False for a type that isn't one of these.
    /// </summary>
    public static bool Add(KitBuilder kit, Map map, Prop prop, MeshBuilder lamplight)
    {
        int w = prop.Width * 32, d = prop.Depth * 32;
        bool snowy = map.ArchitectureAt(prop.X, prop.Y) == Architecture.Snow;
        // Jubilife Village's life (plan 23 · Z17, life: Landmarks.Village.cs)
        if (AddVillage(kit, prop, w, d)) return true;
        switch (prop.Type)
        {
            case PropType.Fountain:
            {
                int size = Math.Min(w - 8, 112);
                kit.Sprite(kit.Frames($"fountain.{size}", size, size * 3 / 4 + 22, MovingFrames, 6f, (c, frame) => PaintFountain(c, size, frame)), w / 2f, d - 10);
                return true;
            }
            case PropType.Boat:
                Boat(kit, w, d);
                return true;
            case PropType.Wreck:
                HoennArt.Wreck(kit, w, d);
                return true;
            case PropType.PokeblockFeeder:
                kit.Sprite(kit.Face("hoenn.feeder", 24, 34, HoennArt.PaintFeeder), 16, d - 12);
                return true;
            case PropType.ShipCabin:
                HoennArt.ShipCabin(kit, map, prop);
                return true;
            case PropType.Whirlpool:
                Whirlpool(kit, w, d);
                return true;
            case PropType.WindTurbine:
            {
                int rows = Rows(kit, prop.Height, 110, 150);
                kit.Sprite(kit.Frames($"turbine.{rows}", 96, rows + 44, MovingFrames, 6f, (c, frame) => PaintTurbine(c, rows, frame)), w / 2f, d / 2f + 6);
                return true;
            }
            case PropType.Statue:
            {
                bool grand = prop.Width >= 3;
                float cx = w / 2f, cz = d / 2f + 4;
                // A plinth no wider than its tiles: a Gym's statue by the door has one tile (plan 02 · S5)
                float plinth = MathF.Min(22, w / 2f - 2), top = MathF.Min(15, plinth - 7);
                kit.Block("statue.plinth", Stone, cx - plinth, cx + plinth, cz - 16, cz + 16, 0, 8);
                kit.Block("statue.plinth2", PaleStone, cx - top, cx + top, cz - 10, cz + 10, 8, grand ? 22 : 14);
                // A Johto Gym's pair by its door (HeartGold's object01; plan 20, part r) face the way in between them: the
                // figure looks east, so the one east of the door is turned to look west
                bool turned = !grand && prop.Model == "object01" && GymStatueFacesWest(map, prop);
                kit.Sprite(kit.Face(grand ? "statue.figure" : turned ? "statue.small.west" : "statue.small", grand ? 40 : 28, grand ? 52 : 36,
                    c => { PaintStatue(c); if (turned) c.MirrorHorizontal(); }), cx, cz, grand ? 22 : 14);
                return true;
            }
            case PropType.HoneyTree:
                kit.Sprite(kit.Face("honeytree", 76, 96, PaintHoneyTree), w / 2f, d / 2f + 8);
                return true;
            case PropType.Crates:
                kit.Sprite(kit.Face("crates", 44, 40, PaintCrates), w / 2f, d / 2f + 8);
                return true;
            // Hisui's base camps (plan 23 · Z18): a tent seen from its door, and the fire the camp keeper rests the team by
            case PropType.GrandTree:
                kit.Sprite(kit.Face("hisui.grandtree", GrandTreeWidth, GrandTreeHeight, PaintGrandTree), w / 2f, d - 4);
                return true;
            case PropType.ArenaPost:
                kit.Sprite(kit.Face("hisui.arenapost", ArenaPostWidth, ArenaPostHeight, PaintArenaPost), w / 2f, d / 2f + 8);
                return true;
            // A Wild Zone's gate post (plan 23 · Z22)
            case PropType.ZonePost:
                kit.Sprite(kit.Face("lumiose.zonepost", ZonePostWidth, ZonePostHeight, PaintZonePost), w / 2f, d / 2f + 8);
                return true;
            case PropType.CampTent:
                kit.Sprite(kit.Face("hisui.tent", TentWidth, TentHeight, PaintCampTent), w / 2f, d - 12);
                return true;
            case PropType.Campfire:
                kit.Sprite(kit.Frames("hisui.campfire", 28, 30, MovingFrames, 8f, PaintCampfire), w / 2f, d / 2f + 6);
                return true;
            case PropType.CoalHeap:
            {
                int width = Math.Clamp(w - 8, 40, 88);
                kit.Sprite(kit.Face($"coal.{width}", width, 34, c => PaintCoal(c)), w / 2f, d / 2f + 10);
                return true;
            }
            case PropType.Hedge:
            {
                var top = kit.Face($"hedge.top.{w - 6}x{d - 10}{(snowy ? ".snow" : "")}", w - 6, Math.Max(8, d - 10), c => PaintHedge(c, top: true, snowy));
                var front = kit.Face($"hedge.front.{w - 6}", w - 6, 20, c => PaintHedge(c, top: false, snow: false));
                var side = kit.Face($"hedge.side.{Math.Max(8, d - 10)}", Math.Max(8, d - 10), 20, c => PaintHedge(c, top: false, snow: false));
                kit.Box(3, w - 3, 6, Math.Max(14, d - 4), 0, 20, top, front, side, side);
                return true;
            }
            case PropType.FlowerBed:
            {
                // A kerb of pale stone round a bed of flowers, knee high
                int bw = w - 6, bd = Math.Max(10, d - 10);
                var top = kit.Face($"flowerbed.top.{bw}x{bd}", bw, bd, PaintFlowerBed);
                var front = kit.Face($"flowerbed.front.{bw}", bw, 12, c => Pix.Raised(c, 0, 0, c.Width, c.Height, PaleStone));
                var side = kit.Face($"flowerbed.side.{bd}", bd, 12, c => Pix.Raised(c, 0, 0, c.Width, c.Height, PaleStone));
                kit.Box(3, w - 3, 6, 6 + bd, 0, 12, top, front, side, side);
                return true;
            }
            case PropType.Column:
                Column(kit, prop, w, d);
                return true;
            case PropType.Topiary:
                kit.Sprite(kit.Face("topiary", 30, 58, PaintTopiary), w / 2f, d / 2f + 6);
                return true;
            case PropType.Cairn:
                kit.Sprite(kit.Face("cairn", 34, 38, PaintCairn), w / 2f, d / 2f + 8);
                return true;
            case PropType.Billboard:
                kit.Sprite(kit.Face("billboard", 48, 60, PaintBillboard), w / 2f, d / 2f + 4);
                return true;
            case PropType.BaseEntrance:
                // The way into the player's home at its spot (plan 43 · LF7), its foot on the tile's south edge
                kit.Sprite(kit.Face($"baseentrance.{prop.Model}", 30, 34, c => PaintBaseEntrance(c, prop.Model)), w / 2f, d - 2);
                return true;
            case PropType.PhotoSpot:
                // A photo spot's plate (plan 43 · LF4): a low post with a camera on its face
                kit.Sprite(kit.Face("photospot", 26, 30, PaintPhotoSpot), w / 2f, d / 2f + 4);
                return true;
            case PropType.PosterWall:
                // The film studio's poster wall (plan 42 · PS4, part b): four posters in warm reds on a hoarding
                kit.Sprite(kit.Face("posterwall", 92, 60, PaintPosterWall), w / 2f, d / 2f + 4);
                return true;
            case PropType.Outcrop:
            {
                int width = Math.Min(w - 6, 480), height = Rows(kit, MathF.Min(prop.Height, 8f), 60, 130);
                kit.Sprite(kit.Face($"outcrop.{width}x{height}", width, height, c => PaintOutcrop(c)), w / 2f, d - 12);
                return true;
            }
            case PropType.Mast:
            {
                int rows = Rows(kit, prop.Height, 90, 170);
                kit.Sprite(kit.Face($"mast.{rows}", 30, rows, c => PaintLatticeMast(c)), w / 2f, d / 2f + 6);
                return true;
            }
            case PropType.Drums:
                {
                // Never wider than its tiles: a drum kit on one tile of a Unova room is the tile's width (plan 22 · U10)
                int dw = Math.Min(42, w);
                kit.Sprite(kit.Face(dw == 42 ? "drums" : $"drums.{dw}", dw, 40, PaintDrums), w / 2f, d / 2f + 8);
            }
                return true;
            case PropType.PrismTower:
            {
                // Lumiose City's tower (plan 23 · Z2): four stages of steel lattice, each narrower than the one under it, a
                // band of lit glass round the foot of each, a crown of light and a spire on top
                PrismTower(kit, w, d);
                return true;
            }
            case PropType.Conveyor:
                Conveyor(kit, map, prop);
                return true;
            case PropType.Gantry:
                Gantry(kit, prop);
                return true;
            case PropType.OreHeap:
            {
                int width = Math.Clamp(w - 8, 40, 88);
                kit.Sprite(kit.Face($"ore.{width}", width, 34, c => PaintOre(c)), w / 2f, d / 2f + 10);
                return true;
            }
            case PropType.Headframe:
            {
                int width = Math.Clamp(w - 8, 48, 96), rows = Rows(kit, prop.Height, 110, 200);
                kit.Sprite(kit.Face($"headframe.{width}x{rows}", width, rows, c => PaintHeadframe(c)), w / 2f, d / 2f + 8);
                return true;
            }
            case PropType.LiftBase:
                LiftBase(kit, w, d);
                return true;
            case PropType.Drawbridge:
                Drawbridge(kit, map, prop);
                return true;
            case PropType.Tram:
                Tram(kit, w, d);
                return true;
            case PropType.Binoculars:
                kit.Sprite(kit.Face("binoculars", 20, 44, PaintBinoculars), w / 2f, d / 2f + 6);
                return true;
            case PropType.Pavilion:
                Pavilion(kit, w, d);
                return true;
            case PropType.SeaStack:
                SeaStack(kit, prop, w, d, Lands.Of(map));
                return true;
            case PropType.Snowdrift:
            {
                int width = Math.Clamp(w - 4, 30, 92);
                kit.Sprite(kit.Face($"drift.{width}", width, 22, c => PaintSnowdrift(c)), w / 2f, d / 2f + 8);
                return true;
            }
            case PropType.Rift:
            {
                int rows = Rows(kit, prop.Height, 70, 170);
                bool palkia = prop.Model.EndsWith("_p", StringComparison.Ordinal);
                kit.Sprite(kit.Face($"rift.{(palkia ? "p" : "d")}.{rows}", 36, rows, c => PaintRift(c, palkia)), w / 2f, d / 2f + 6);
                return true;
            }
            case PropType.RiftShadow:
                RiftShadow(kit, w, d);
                return true;
            case PropType.Container:
                Container(kit, prop, w, d);
                return true;
            case PropType.GrandFountain:
                GrandFountain(kit, w, d);
                return true;
            case PropType.Pool:
                Pool(kit, w, d);
                return true;
            // The post-game's places (plan 01 · M10, part b; Landmarks.PostGame.cs)
            case PropType.Lava:
                Lava(kit, w, d);
                return true;
            case PropType.Crater:
                Crater(kit, prop, w, d);
                return true;
            case PropType.Booth:
                Booth(kit, map, prop, w, d);
                return true;
            case PropType.ScaleModel:
                ScaleModel(kit, w, d);
                return true;
            case PropType.TrainerStatue:
                TrainerStatue(kit, w, d);
                return true;
            case PropType.Colossus:
                Colossus(kit, w, d);
                return true;
            // Amity Square (plan 06 · R16c; Landmarks.Amity.cs)
            case PropType.RuinHut:
                RuinHut(kit, map, prop, w, d);
                return true;
            case PropType.ReceptionDesk:
                ReceptionDesk(kit, map, prop, w, d);
                return true;
            // Unova's (plan 22 · U7; Landmarks.Unova.cs)
            case PropType.Airplane:
                Airplane(kit, w, d);
                return true;
            case PropType.ChargeStone:
                ChargeStone(kit, w, d, lamplight);
                return true;
        }
        return false;
    }

    // ------------------------------------------------------------------ the north and the end (plan 01 · M8)

    private static readonly Color Wet = Rgb(96, 98, 118), WetDark = Rgb(70, 72, 92);
    private static readonly Color Thrift = Rgb(120, 190, 104), ThriftDark = Rgb(76, 146, 88), ThriftBloom = Rgb(232, 150, 186);

    /// <summary>
    /// A stack of rock standing in the sea (Sunyshore City), built like the relief's rock: a wide foot, wet where the
    /// waves break on it, a body over its west side and a taller crown over its east, each set back from the one
    /// under it so the outline steps in unevenly as weathered rock does, and a boulder broken off at the foot. The
    /// crown is grown over with sea grass and clumps of pink flowers. The water's own foam laps round its foot
    /// (<see cref="PixelGround"/> keeps the tiles under it dry).
    /// </summary>
    private static void SeaStack(KitBuilder kit, Prop prop, int w, int d, Land? land)
    {
        int rows = Rows(kit, MathF.Min(prop.Height, 7f), 60, 150);
        int foot = rows * 2 / 5, body = rows * 3 / 4;
        int x0 = 6, x1 = Math.Max(x0 + 40, w - 6), z0 = 10, z1 = Math.Max(z0 + 32, d - 4);
        int bw = x1 - x0, bd = z1 - z0;
        StackTier(kit, x0, x1 - bw / 6, z0, z1, 0, foot, wet: 12, grass: false, land);
        StackTier(kit, x0 + bw / 10, x0 + bw * 2 / 3, z0 + bd / 8, z1 - bd * 3 / 10, foot, body, wet: 0, grass: false, land);
        StackTier(kit, x0 + bw * 2 / 5, x1 - bw / 6 - bw / 12, z0 + bd / 20, z1 - bd * 9 / 20, foot, rows, wet: 0, grass: true, land);
        // The boulder: low, wet to its top, off the foot's south-east corner
        StackTier(kit, x1 - bw / 4, x1, z1 - bd / 3, z1, 0, Math.Max(10, foot / 2), wet: 10, grass: false, land);
    }

    /// <summary>One block of a sea stack, every face painted at its size: rock faces, and a top of bare rock or of sea grass.</summary>
    private static void StackTier(KitBuilder kit, int x0, int x1, int z0, int z1, int y0, int y1, int wet, bool grass, Land? land)
    {
        int bw = x1 - x0, bd = z1 - z0, h = y1 - y0;
        var front = kit.Face($"stack.face.{bw}x{h}.{wet}", bw, h, c => { PaintStackFace(c, wet); Lands.Recut(land, c); });
        var side = kit.Face($"stack.face.{bd}x{h}.{wet}", bd, h, c => { PaintStackFace(c, wet); Lands.Recut(land, c); });
        var top = kit.Face($"stack.{(grass ? "cap" : "top")}.{bw}x{bd}", bw, bd, c => { PaintStackTop(c, grass); if (!grass) Lands.Recut(land, c); });
        kit.Box(x0, x1, z0, z1, y0, y1, top, front, side, side, front);
    }

    /// <summary>A face of a sea stack: the relief's rock face tiled across it, and the <paramref name="wet"/> rows at its foot darkened by the sea.</summary>
    public static void PaintStackFace(PixelCanvas c, int wet)
    {
        var rock = NatureArt.RockFace();
        wet = Math.Min(wet, c.Height);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                var col = rock.Get(x % rock.Width, y % rock.Height);
                if (y >= c.Height - wet)
                    col = y == c.Height - wet ? WetDark : (col.R + col.G + col.B) / 3 < 130 ? WetDark : Wet;
                c.SetRaw(x, y, col);
            }
    }

    /// <summary>
    /// The top of a sea stack's block: weathered rock, mottled and cracked, with a light rim and the white of the
    /// gulls that perch there; or a cap of sea grass with a ragged edge over the rock, tufts of darker grass and
    /// clumps of pink flowers where chance puts them (the same every time: chance here is the texel's place).
    /// </summary>
    public static void PaintStackTop(PixelCanvas c, bool grass)
    {
        int w = c.Width, h = c.Height;
        var rock = Tone.Of(158, 152, 150, 176, 170, 166, 112, 106, 116);
        var mottle = Rgb(146, 140, 140);
        var crack = Rgb(118, 112, 120);
        var guano = Rgb(226, 224, 216);
        Pix.Raised(c, 0, 0, w, h, rock);
        float R(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);
        for (int y = 2; y < h - 2; y++)
            for (int x = 2; x < w - 2; x++)
            {
                if (R(x / 3, y / 3, 61) < 0.22f) c.SetRaw(x, y, mottle);
                if (!grass && R(x, y, 67) < 0.004f) c.Rect(x, y, 2, 1, guano);
            }
        // A few cracks, each a short crooked run
        int cracks = Math.Max(1, w * h / 900);
        for (int i = 0; i < cracks; i++)
        {
            int cx = 4 + (int)(R(i, 1, 71) * (w - 8)), cy = 4 + (int)(R(i, 2, 71) * (h - 8));
            for (int step = 0; step < 9 && cx > 1 && cx < w - 2 && cy > 1 && cy < h - 2; step++)
            {
                c.SetRaw(cx, cy, crack);
                cx += 1;
                cy += R(i, step, 73) < 0.5f ? 0 : R(i, step, 79) < 0.5f ? 1 : -1;
            }
        }
        if (!grass) return;

        // The grass keeps two texels off the rock's rim, more where its ragged edge bites in
        for (int y = 2; y < h - 2; y++)
            for (int x = 2; x < w - 2; x++)
            {
                int edge = Math.Min(Math.Min(x, w - 1 - x), Math.Min(y, h - 1 - y));
                int bite = 2 + (int)(R(x / 2, y / 2, 83) * 3);
                if (edge < bite) continue;
                c.SetRaw(x, y, edge == bite ? ThriftDark : R(x / 2, y / 2, 89) < 0.18f ? ThriftDark : Thrift);
            }
        // Clumps of flowers, a few texels each
        int clumps = Math.Max(2, w * h / 140);
        for (int i = 0; i < clumps; i++)
        {
            int fx = 6 + (int)(R(i, 3, 97) * (w - 13)), fy = 6 + (int)(R(i, 4, 97) * (h - 13));
            c.Rect(fx, fy, 2, 1, ThriftBloom);
            c.Rect(fx + 2, fy + 1, 1, 1, ThriftBloom);
            c.Rect(fx - 1, fy + 1, 1, 1, ThriftBloom);
            c.Rect(fx, fy + 2, 2, 1, ThriftDark);
        }
    }

    /// <summary>
    /// A drift of snow banked against a wall, filling its canvas: a long low heap in the roof's snow and its shades,
    /// with drift lines along it, outlined in the deepest of them.
    /// </summary>
    public static void PaintSnowdrift(PixelCanvas c)
    {
        var light = Rgb(226, 234, 246);
        var mid = Rgb(204, 216, 238);
        var shade = Rgb(176, 192, 226);
        int w = c.Width, h = c.Height;
        Lump(c, w * 0.42f, h - 1f, w * 0.4f, h - 4f, light, mid, shade, h - 1f);
        Lump(c, w * 0.72f, h - 1f, w * 0.27f, h * 0.62f, light, mid, shade, h - 1f);
        for (int x = (int)(w * 0.18f); x < w * 0.66f; x += 11) c.Rect(x, h / 2 + (x / 11 % 2) * 3, 6, 1, shade);
        Pix.Outline(c);
    }

    /// <summary>
    /// A rift torn in the air, filling a canvas 36 texels wide: a jagged slit of the Distortion World's dark, widest in
    /// its middle and wandering a texel or two as it goes, edged in a band of light (Dialga's steel blue, or
    /// Palkia's pearl pink) that burns after dark, with sparks of the same light beside it.
    /// </summary>
    public static void PaintRift(PixelCanvas c, bool palkia)
    {
        var core = Rgb(48, 34, 66);
        var swirl = Rgb(84, 58, 112);
        var edge = palkia ? Rgb(236, 168, 212) : Rgb(150, 198, 240);
        var edgeDark = palkia ? Rgb(196, 110, 168) : Rgb(96, 140, 214);
        int w = c.Width, h = c.Height, mid = w / 2;
        for (int y = 2; y < h - 2; y++)
        {
            float t = (y - 2f) / (h - 5f);
            int half = (int)MathF.Round(MathF.Sin(t * MathF.PI) * 11f) + (y / 5 % 3 == 1 ? 1 : 0);
            int centre = mid + (y / 9 % 4) switch { 0 => 0, 1 => 2, 2 => 1, _ => -2 };
            if (half < 1) half = 1;
            for (int x = centre - half - 2; x <= centre + half + 1; x++)
            {
                int from = x - (centre - half);
                Color col = x < centre - half || x > centre + half - 1 ? edge
                    : from == 0 || x == centre + half - 1 ? edgeDark
                    : (y + from) % 7 == 0 ? swirl
                    : core;
                c.SetRaw(x, y, col);
            }
        }
        // The light of the edge burns after dark; sparks of it beside the rift
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                if (c.Get(x, y) is var col && col.A > 0 && (col.Equals(edge) || col.Equals(edgeDark))) c.SetRaw(x, y, col with { A = ArtSheet.PublicLight });
        foreach (var (x, y) in new[] { (4, h / 4), (w - 6, h / 3), (5, h * 2 / 3), (w - 5, h * 3 / 4) })
        {
            c.Rect(x, y, 2, 2, edge with { A = ArtSheet.PublicLight });
        }
        Pix.Outline(c);
    }

    /// <summary>
    /// The dark a rift casts on the floor beneath it: a ragged pit of the Distortion World's violets lying flat on the
    /// ground, darkest in its middle, with a wisp of its dark rising from it.
    /// </summary>
    private static void RiftShadow(KitBuilder kit, int w, int d)
    {
        int pw = Math.Max(24, w - 8), pd = Math.Max(24, d - 8);
        var pit = kit.Face($"rift.pit.{pw}x{pd}", pw, pd, PaintRiftPit);
        kit.Decal(4, 4 + pw, 4, 4 + pd, 0.02f, pit);
        kit.Sprite(kit.Face("rift.wisp", 28, 30, PaintRiftWisp), w / 2f, d / 2f + 4);
    }

    /// <summary>The pit a rift casts: rings of violet, each a little darker and its edge broken, out to a ragged rim.</summary>
    public static void PaintRiftPit(PixelCanvas c)
    {
        Color[] rings = { Rgb(112, 92, 140), Rgb(84, 64, 112), Rgb(64, 46, 88), Rgb(48, 34, 66) };
        float cx = c.Width / 2f, cy = c.Height / 2f;
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float u = (x + 0.5f - cx) / cx, v = (y + 0.5f - cy) / cy;
                // The rim is ragged: a little nearer or further by the angle, in steps
                float angle = MathF.Atan2(v, u);
                float reach = 0.92f + 0.06f * ((int)((angle + MathF.PI) * 4f) % 3) / 2f;
                float r = MathF.Sqrt(u * u + v * v) / reach;
                if (r > 1f) continue;
                int ring = Math.Clamp((int)((1f - r) * 6f), 0, rings.Length - 1);
                c.SetRaw(x, y, rings[ring]);
            }
    }

    /// <summary>A wisp of the Distortion World's dark rising from a rift's pit, in three violets.</summary>
    public static void PaintRiftWisp(PixelCanvas c)
    {
        var light = Rgb(132, 104, 168);
        var mid = Rgb(96, 72, 128);
        var dark = Rgb(66, 48, 92);
        int w = c.Width, h = c.Height;
        Lump(c, w * 0.5f, h - 2f, w * 0.36f, h * 0.3f, light, mid, dark, h - 1f);
        Lump(c, w * 0.42f, h * 0.55f, w * 0.18f, h * 0.24f, light, mid, dark);
        Lump(c, w * 0.6f, h * 0.28f, w * 0.12f, h * 0.18f, light, mid, dark);
        Pix.Outline(c);
    }

    // ------------------------------------------------------------------ the east and the sea (plan 01 · M7)

    private static readonly Tone Hazard = Tone.Of(236, 190, 52, 250, 214, 96, 186, 140, 36);
    private static readonly Tone TramGreen = Tone.Of(70, 140, 92, 104, 176, 120, 46, 100, 66);
    private static readonly Tone WhiteWood = Tone.Of(232, 234, 236, 248, 248, 250, 186, 190, 200);
    private static readonly Tone Turquoise = Tone.Of(64, 170, 180, 110, 204, 210, 40, 120, 136);

    /// <summary>The steel platform at the foot of a lift: knee high, ribbed on top, edged black and yellow.</summary>
    private static void LiftBase(KitBuilder kit, int w, int d)
    {
        int x0 = 6, x1 = Math.Max(x0 + 24, w - 6), z0 = 6, z1 = Math.Max(z0 + 20, d - 6), h = 14;
        var top = kit.Face($"lift.top.{x1 - x0}x{z1 - z0}", x1 - x0, z1 - z0, c =>
        {
            c.Rect(0, 0, c.Width, c.Height, Steel.Base);
            for (int y = 4; y < c.Height - 4; y += 4) c.HLine(4, y, c.Width - 8, Steel.Light);
            HazardEdge(c, 0, 0, c.Width, c.Height, 3);
        });
        var front = kit.Face($"lift.front.{x1 - x0}", x1 - x0, h, c => { Pix.Raised(c, 0, 0, c.Width, c.Height, Steel); HazardStripes(c, 0, 2, c.Width, 5); });
        var side = kit.Face($"lift.side.{z1 - z0}", z1 - z0, h, c => { Pix.Raised(c, 0, 0, c.Width, c.Height, Steel); HazardStripes(c, 0, 2, c.Width, 5); });
        kit.Box(x0, x1, z0, z1, 0, h, top, front, side, side);
    }

    private static void HazardStripes(PixelCanvas c, int x, int y, int w, int h)
    {
        for (int py = 0; py < h; py++)
            for (int px = 0; px < w; px++)
                c.SetRaw(x + px, y + py, (px + py) / 4 % 2 == 0 ? Hazard.Base : Rgb(40, 40, 50));
    }

    private static void HazardEdge(PixelCanvas c, int x, int y, int w, int h, int thick)
    {
        HazardStripes(c, x, y, w, thick);
        HazardStripes(c, x, y + h - thick, w, thick);
        HazardStripes(c, x, y, thick, h);
        HazardStripes(c, x + w - thick, y, thick, h);
    }

    /// <summary>
    /// A leaf of a drawbridge, over the planks the ground already shows: a steel truss along either edge of the
    /// deck, and at the end on the bank a portal of two posts and a beam, with the counterweight hanging from it.
    /// The deck is found on the map (the planks under the leaf's box), and its bank is the end that isn't water.
    /// </summary>
    private static void Drawbridge(KitBuilder kit, Map map, Prop prop)
    {
        int minX = int.MaxValue, maxX = int.MinValue, minZ = int.MaxValue, maxZ = int.MinValue;
        for (int z = 0; z < prop.Depth; z++)
            for (int x = 0; x < prop.Width; x++)
                if (map.InBounds(prop.X + x, prop.Y + z) && map.GetGroundTile(prop.X + x, prop.Y + z) == TileType.Planks)
                {
                    minX = Math.Min(minX, x); maxX = Math.Max(maxX, x);
                    minZ = Math.Min(minZ, z); maxZ = Math.Max(maxZ, z);
                }
        // (Where no planks lie under it, the whole of its box is the deck)
        if (minX > maxX) (minX, maxX, minZ, maxZ) = (0, prop.Width - 1, 0, prop.Depth - 1);
        float x0 = minX * 32, x1 = (maxX + 1) * 32, zn = minZ * 32 + 3, zs = (maxZ + 1) * 32 - 3;
        int length = (int)(x1 - x0);
        var truss = kit.Face($"bridge.truss.{length}", length, 16, PaintTruss);
        var trussTop = kit.Face($"bridge.truss.top.{length}", length, 4, c => c.Rect(0, 0, c.Width, c.Height, Steel.Light));
        var trussEnd = kit.Face("bridge.truss.end", 4, 16, c => Pix.Raised(c, 0, 0, 4, 16, Steel));
        kit.Box(x0, x1, zn - 2, zn + 2, 0, 16, trussTop, truss, trussEnd, trussEnd, truss);
        kit.Box(x0, x1, zs - 2, zs + 2, 0, 16, trussTop, truss, trussEnd, trussEnd, truss);

        // The bank end: the side of the deck whose next tile west or east isn't water
        int midZ = prop.Y + (minZ + maxZ) / 2;
        bool westBank = !map.IsDeepWater(prop.X + minX - 1, midZ) || map.IsDeepWater(prop.X + maxX + 1, midZ);
        float xh = westBank ? x0 + 6 : x1 - 6;
        kit.Block("bridge.post", Steel, xh - 4, xh + 4, zn - 4, zn + 4, 0, 64);
        kit.Block("bridge.post", Steel, xh - 4, xh + 4, zs - 4, zs + 4, 0, 64);
        kit.Block("bridge.beam", Steel, xh - 4, xh + 4, zn - 4, zs + 4, 56, 64);
        kit.Block("bridge.weight", Iron, xh - 7, xh + 7, (zn + zs) / 2f - 10, (zn + zs) / 2f + 10, 32, 52);
    }

    /// <summary>A truss 16 rows tall: a chord along the top and the foot, posts every 16 texels and a diagonal in each bay; the rest open.</summary>
    public static void PaintTruss(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        c.Rect(0, 0, w, 3, Steel.Light);
        c.Rect(0, h - 3, w, 3, Steel.Dark);
        for (int x = 0; x < w; x += 16)
        {
            c.Rect(x, 0, 2, h, Steel.Base);
            for (int i = 0; i < h - 6; i++)
            {
                int dx = x + 2 + i * 14 / (h - 6);
                if (dx < w) c.SetRaw(dx, 3 + i, Steel.Dark);
            }
        }
        c.Rect(w - 2, 0, 2, h, Steel.Base);
    }

    /// <summary>
    /// The Great Marsh's tram: two rails on sleepers the length of its tiles (north and south, or east and
    /// west), and the car at the end nearer the gate, south or east: green boards with an open side and a pale roof.
    /// </summary>
    private static void Tram(KitBuilder kit, int w, int d)
    {
        bool northSouth = d >= w;
        int span = northSouth ? d : w;
        var rails = kit.Face($"tram.rails.{(northSouth ? "ns" : "ew")}.{span}", northSouth ? 28 : span, northSouth ? span : 28, c => PaintRails(c, northSouth));
        if (northSouth) kit.Decal(w / 2f - 14, w / 2f + 14, 0, d, 0.01f, rails);
        else kit.Decal(0, w, d / 2f - 14, d / 2f + 14, 0.01f, rails);

        int cw = northSouth ? 44 : 80, cd = northSouth ? 80 : 44;
        float cx0 = northSouth ? w / 2f - cw / 2f : w - cw - 6, cz0 = northSouth ? d - cd - 6 : d / 2f - cd / 2f;
        var roof = kit.Face($"tram.roof.{cw}x{cd}", cw, cd, c => { Pix.Raised(c, 0, 0, c.Width, c.Height, PaleStone); c.Rect(2, c.Height / 2, c.Width - 4, 1, PaleStone.Dark); });
        var front = kit.Face($"tram.side.{cw}", cw, 30, c => PaintTramSide(c));
        var side = kit.Face($"tram.side.{cd}", cd, 30, c => PaintTramSide(c));
        kit.Box(cx0, cx0 + cw, cz0, cz0 + cd, 4, 34, roof, front, side, side, front);
    }

    private static void PaintRails(PixelCanvas c, bool northSouth)
    {
        int across = northSouth ? c.Width : c.Height, along = northSouth ? c.Height : c.Width;
        void At(int a, int b, Color col) { if (northSouth) c.SetRaw(b, a, col); else c.SetRaw(a, b, col); }
        for (int a = 0; a < along; a++)
        {
            bool sleeper = a % 8 < 3;
            for (int b = 0; b < across; b++)
            {
                if (b == 5 || b == 6 || b == across - 7 || b == across - 6) At(a, b, b % 2 == 1 ? Steel.Light : Steel.Dark);
                else if (sleeper && b > 1 && b < across - 2) At(a, b, DarkWood.Base);
            }
        }
    }

    /// <summary>A side of the tram's car: green boards below, an opening with two pillars above, wheels at the foot.</summary>
    public static void PaintTramSide(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        Pix.Raised(c, 0, 12, w, h - 12, TramGreen);
        for (int x = 4; x < w; x += 8) c.VLine(x, 13, h - 14, TramGreen.Dark);
        c.Rect(0, 0, w, 3, TramGreen.Light);
        foreach (int x in new[] { 0, w / 2 - 1, w - 3 }) c.Rect(x, 0, 3, 12, TramGreen.Base);
        foreach (int x in new[] { 6, w - 14 })
        {
            Pix.Disc(c, x, h - 8, 8, Iron.Base);
            Pix.Disc(c, x + 2, h - 6, 4, Iron.Light);
        }
    }

    /// <summary>A coin viewer on a post, 20 by 44: a grey head with two eyepieces on a column on a foot.</summary>
    public static void PaintBinoculars(PixelCanvas c)
    {
        c.Rect(7, 16, 6, 24, Steel.Base);
        c.VLine(7, 16, 24, Steel.Light);
        c.Rect(4, 39, 12, 4, Steel.Dark);
        Pix.Raised(c, 2, 4, 16, 12, Steel);
        Pix.Disc(c, 3, 6, 6, Iron.Base);
        Pix.Disc(c, 11, 6, 6, Iron.Base);
        Pix.Disc(c, 4, 7, 4, Glass);
        Pix.Disc(c, 12, 7, 4, Glass);
        Pix.Outline(c);
    }

    /// <summary>An open shelter of the Hotel Grand Lake: a pale floor, four white posts and a turquoise roof.</summary>
    private static void Pavilion(KitBuilder kit, int w, int d)
    {
        int x0 = 12, x1 = Math.Max(x0 + 40, w - 12), z0 = 12, z1 = Math.Max(z0 + 36, d - 10);
        kit.Block("pavilion.floor", PaleStone, x0 - 4, x1 + 4, z0 - 4, z1 + 4, 0, 4);
        foreach (var (px, pz) in new[] { (x0, z0), (x1 - 6, z0), (x0, z1 - 6), (x1 - 6, z1 - 6) })
            kit.Block("pavilion.post", WhiteWood, px, px + 6, pz, pz + 6, 4, 48);
        int rw = x1 - x0 + 16, rd = z1 - z0 + 16;
        var roof = kit.Face($"pavilion.roof.{rw}x{rd}", rw, rd, c =>
        {
            c.Rect(0, 0, rw, rd, Turquoise.Base);
            for (int y = 3; y < rd; y += 5) c.HLine(0, y, rw, Turquoise.Dark);
            c.Rect(rw / 2 - 2, 0, 4, rd, Turquoise.Light);
            Pix.Border(c, 0, 0, rw, rd, Turquoise.Dark);
        });
        var eave = kit.Face($"pavilion.eave.{rw}", rw, 8, c => { Pix.Raised(c, 0, 0, c.Width, c.Height, Turquoise); c.HLine(0, 7, c.Width, WhiteWood.Base); });
        var eaveSide = kit.Face($"pavilion.eave.{rd}", rd, 8, c => { Pix.Raised(c, 0, 0, c.Width, c.Height, Turquoise); c.HLine(0, 7, c.Width, WhiteWood.Base); });
        kit.Box(x0 - 8, x1 + 8, z0 - 8, z1 + 8, 48, 56, roof, eave, eaveSide, eaveSide, eave);
    }

    /// <summary>A heap of iron ore: the coal heap's shape in the rust of ore, with grey glints.</summary>
    public static void PaintOre(PixelCanvas c)
    {
        var light = Rgb(186, 132, 108);
        var mid = Rgb(150, 96, 78);
        var dark = Rgb(118, 72, 62);
        int w = c.Width, h = c.Height;
        Lump(c, w * 0.45f, h - 2f, w * 0.44f, h - 6f, light, mid, dark, h - 2f);
        Lump(c, w * 0.76f, h - 1f, w * 0.22f, h * 0.5f, light, mid, dark, h - 2f);
        foreach (var (x, y) in new[] { (0.3f, 0.5f), (0.5f, 0.3f), (0.62f, 0.62f), (0.2f, 0.75f), (0.8f, 0.8f) })
            c.Rect((int)(w * x), (int)(h * y), 2, 1, Rgb(176, 176, 188));
        Pix.Outline(c);
    }

    /// <summary>
    /// The headframe over a mine's shaft, filling its canvas: two lattice legs leaning in to a platform, a
    /// cross-brace every 16 rows, and the winding wheel on top with its cable down the middle.
    /// </summary>
    public static void PaintHeadframe(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        int r = Math.Max(8, w / 6), top = 2 * r + 6;
        int topL = w / 2 - w / 5, topR = w / 2 + w / 5;
        int Lx(int y) => 2 + (topL - 2) * (h - 1 - y) / (h - 1 - top);
        int Rx(int y) => w - 5 - (w - 5 - topR) * (h - 1 - y) / (h - 1 - top);
        for (int y = top; y < h; y++)
        {
            c.Rect(Lx(y), y, 3, 1, Steel.Light);
            c.Rect(Rx(y), y, 3, 1, Steel.Base);
            int row = (h - 1 - y) % 16;
            if (row == 0) c.Rect(Lx(y), y, Rx(y) - Lx(y) + 3, 2, Steel.Base);
            else if (y < h - 2)
            {
                // A brace two texels thick from one leg to the other in each bay
                int dx = Lx(y) + 3 + row * (Rx(y) - Lx(y) - 5) / 16;
                c.Rect(dx, y, 2, 1, Steel.Dark);
            }
        }
        c.Rect(topL - 4, top - 3, topR - topL + 11, 4, Steel.Dark);
        // The wheel: a ring with four spokes, and the cable down the shaft
        int cx = w / 2, cy = r + 2;
        for (int y = -r; y <= r; y++)
            for (int x = -r; x <= r; x++)
            {
                int dd = x * x + y * y;
                if (dd <= r * r && dd >= (r - 3) * (r - 3)) c.SetRaw(cx + x, cy + y, Iron.Base);
                else if (dd < (r - 3) * (r - 3) && (x == 0 || y == 0)) c.SetRaw(cx + x, cy + y, Iron.Light);
            }
        Pix.Disc(c, cx - 2, cy - 2, 4, Iron.Dark);
        c.VLine(cx + r - 2, cy, h - cy - 1, Iron.Dark);
        Pix.Outline(c);
    }

    // ------------------------------------------------------------------ boxes

    /// <summary>
    /// A ship lying along its box: a white hull with a blue band, a planked deck inside a rail, a cabin with
    /// a row of windows and a red funnel.
    /// </summary>
    private static void Boat(KitBuilder kit, int w, int d)
    {
        bool northSouth = d > w;
        int x0 = 10, x1 = w - 10, z0 = 10, z1 = d - 8, deckY = 16;
        var deck = kit.Face($"boat.deck.{x1 - x0}x{z1 - z0}", x1 - x0, z1 - z0, c => PaintDeck(c, northSouth));
        var stern = kit.Face($"boat.hull.{x1 - x0}", x1 - x0, deckY, PaintHull);
        var flank = kit.Face($"boat.hull.{z1 - z0}", z1 - z0, deckY, PaintHull);
        kit.Box(x0, x1, z0, z1, 0, deckY, deck, stern, flank, flank);

        // The cabin stands toward the stern on a ship lying north and south, amidships otherwise; a boat too
        // small for one is an open hull
        int cw = northSouth ? x1 - x0 - 36 : (x1 - x0) / 2, cd = northSouth ? (z1 - z0) / 3 : z1 - z0 - 44;
        if (cw < 28 || cd < 24) return;
        int cx0 = (x0 + x1 - cw) / 2, cz0 = northSouth ? z1 - cd - 44 : (z0 + z1 - cd) / 2 - 4;
        var roof = kit.Face($"boat.roof.{cw}x{cd}", cw, cd, c => { Pix.Raised(c, 0, 0, c.Width, c.Height, Hull); c.Rect(3, 3, c.Width - 6, c.Height - 6, Hull.Dark); });
        var cabin = kit.Face($"boat.cabin.{cw}", cw, 22, PaintCabin);
        var cabinSide = kit.Face($"boat.cabin.{cd}", cd, 22, PaintCabin);
        kit.Box(cx0, cx0 + cw, cz0, cz0 + cd, deckY, deckY + 22, roof, cabin, cabinSide, cabinSide);

        var funnel = kit.Face("boat.funnel", 14, 24, c =>
        {
            Pix.Raised(c, 0, 0, 14, 24, Funnel);
            Pix.Raised(c, 0, 0, 14, 5, Iron);
            c.Rect(0, 9, 14, 3, Hull.Base);
        });
        var funnelTop = kit.Face("boat.funnel.top", 14, 14, c => { Pix.Raised(c, 0, 0, 14, 14, Iron); c.Rect(3, 3, 8, 8, Rgb(40, 40, 54)); });
        float fx = cx0 + cw / 2f - 7, fz = cz0 + cd / 2f - 7;
        kit.Box(fx, fx + 14, fz, fz + 14, deckY + 22, deckY + 46, funnelTop, funnel, funnel, funnel);
    }

    private static void PaintHull(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Hull);
        c.Rect(0, c.Height - 6, c.Width, 6, HullBand.Base);
        c.HLine(0, c.Height - 6, c.Width, HullBand.Light);
        c.HLine(0, c.Height - 1, c.Width, HullBand.Dark);
        // Portholes a tile apart
        for (int x = 14; x + 5 < c.Width; x += 32)
        {
            Pix.Disc(c, x, 3, 5, Iron.Base);
            Pix.Disc(c, x + 1, 4, 3, Glass);
        }
    }

    /// <summary>The deck seen from above: planks running the ship's length inside a white rail, the corners rounded off.</summary>
    private static void PaintDeck(PixelCanvas c, bool northSouth)
    {
        int w = c.Width, h = c.Height;
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                // Cut the four corners off: eight texels at the bow's end, four at the stern's
                int cut = (northSouth ? y < h / 2 : x < w / 2) ? 8 : 4;
                int fromX = Math.Min(x, w - 1 - x), fromY = Math.Min(y, h - 1 - y);
                if (fromX + fromY < cut) continue;
                bool rail = fromX < 3 || fromY < 3 || fromX + fromY < cut + 3;
                int plank = northSouth ? x : y;
                c.SetRaw(x, y, rail ? (fromX == 2 || fromY == 2 ? Hull.Dark : Hull.Base) : plank % 8 == 7 ? Wood.Dark : plank / 8 % 3 == 1 ? Wood.Light : Wood.Base);
            }
    }

    private static void PaintCabin(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Hull);
        for (int x = 6; x + 10 <= c.Width - 4; x += 14)
        {
            c.Rect(x, 5, 10, 8, Iron.Base);
            for (int py = 0; py < 6; py++)
                for (int px = 0; px < 8; px++)
                    c.SetRaw(x + 1 + px, 6 + py, new Color(Glass.R, Glass.G, Glass.B, ArtSheet.PublicLight));
        }
        c.Rect(0, c.Height - 4, c.Width, 2, HullBand.Base);
    }

    // ------------------------------------------------------------------ the mine's conveyors

    /// <summary>The rows from the ground to the underside of a conveyor's deck: clear of whoever walks beneath.</summary>
    public const int BeltUnder = 62;

    /// <summary>The rows from the ground to the belt itself.</summary>
    public const int BeltTop = 68;

    /// <summary>
    /// A conveyor, tile by tile along its run: a steel deck twenty texels wide with the belt moving on it, and
    /// under each tile that is blocked a lattice pier down to the ground. Over open tiles it is a span.
    /// </summary>
    private static void Conveyor(KitBuilder kit, Map map, Prop prop)
    {
        bool northSouth = prop.Depth >= prop.Width;
        int tiles = northSouth ? prop.Depth : prop.Width;
        var belt = kit.Frames(northSouth ? "conveyor.belt.ns" : "conveyor.belt.ew", northSouth ? 20 : 32, northSouth ? 32 : 20, MovingFrames, 6f,
            (c, frame) => PaintBelt(c, northSouth, frame));
        var beam = kit.Face("conveyor.beam.32", 32, BeltTop - BeltUnder, PaintBeam);
        var end = kit.Face("conveyor.beam.20", 20, BeltTop - BeltUnder, PaintBeam);
        var pier = kit.Face("conveyor.pier", 16, BeltUnder, PaintPier);
        for (int i = 0; i < tiles; i++)
        {
            int at = i * 32;
            bool first = i == 0, last = i == tiles - 1;
            if (northSouth)
            {
                kit.Box(6, 26, at, at + 32, BeltUnder, BeltTop, belt, last ? end : null, beam, beam, first ? end : null);
                if (map.InBounds(prop.X, prop.Y + i) && map.IsSolid(prop.X, prop.Y + i)) kit.Box(8, 24, at + 8, at + 24, 0, BeltUnder, null, pier, pier, pier);
            }
            else
            {
                kit.Box(at, at + 32, 6, 26, BeltUnder, BeltTop, belt, beam, first ? end : null, last ? end : null);
                if (map.InBounds(prop.X + i, prop.Y) && map.IsSolid(prop.X + i, prop.Y)) kit.Box(at + 8, at + 24, 8, 24, 0, BeltUnder, null, pier, pier, pier);
            }
        }
    }

    /// <summary>
    /// What carries a conveyor over open ground: a row of frames, each two lattice legs with a beam across
    /// under the belt. A prop one tile each way is a pier standing alone, with a steel cap.
    /// </summary>
    private static void Gantry(KitBuilder kit, Prop prop)
    {
        var pier = kit.Face("conveyor.pier", 16, BeltUnder, PaintPier);
        if (prop.Width == 1 && prop.Depth == 1)
        {
            kit.Box(8, 24, 8, 24, 0, BeltUnder, null, pier, pier, pier);
            kit.Block("conveyor.cap", Steel, 6, 26, 6, 26, BeltUnder, BeltTop);
            return;
        }

        // Legs east and west of the way through (three tiles wide), or north and south of it (three deep)
        bool across = prop.Width == 3;
        int frames = across ? prop.Depth : prop.Width;
        var beam = kit.Face("conveyor.cross.80", 80, 8, PaintBeam);
        var beamEnd = kit.Face("conveyor.cross.8", 8, 8, PaintBeam);
        for (int i = 0; i < frames; i++)
        {
            int at = i * 32;
            if (across)
            {
                kit.Box(8, 24, at + 8, at + 24, 0, BeltUnder, null, pier, pier, pier);
                kit.Box(72, 88, at + 8, at + 24, 0, BeltUnder, null, pier, pier, pier);
                kit.Box(8, 88, at + 12, at + 20, BeltUnder - 8, BeltUnder, beam, beam, beamEnd, beamEnd);
            }
            else
            {
                kit.Box(at + 8, at + 24, 8, 24, 0, BeltUnder, null, pier, pier, pier);
                kit.Box(at + 8, at + 24, 72, 88, 0, BeltUnder, null, pier, pier, pier);
                kit.Box(at + 12, at + 20, 8, 88, BeltUnder - 8, BeltUnder, null, beamEnd, beam, beam);
            }
        }
    }

    /// <summary>
    /// A conveyor's belt from above, running along the canvas's longer side: steel edges, dark rubber with a
    /// joint every sixteen texels and a lump of coal riding between the joints, all moving four texels a frame.
    /// </summary>
    public static void PaintBelt(PixelCanvas c, bool northSouth, int frame = 0)
    {
        int across = northSouth ? c.Width : c.Height, along = northSouth ? c.Height : c.Width;
        void Set(int a, int b, Color col) => c.SetRaw(northSouth ? b : a, northSouth ? a : b, col);
        for (int a = 0; a < along; a++)
        {
            int moved = ((a - frame * 4) % 16 + 16) % 16;
            for (int b = 0; b < across; b++)
            {
                bool edge = b < 3 || b >= across - 3;
                Set(a, b, edge ? (b == 0 || b == across - 1 ? Steel.Dark : b == 1 || b == across - 2 ? Steel.Light : Steel.Base) : moved == 0 ? BeltJoint : Belt);
            }
            // The coal: a lump five texels long between each pair of joints
            if (moved is >= 6 and <= 10)
            {
                int width = moved is 6 or 10 ? 4 : 6, from = across / 2 - width / 2;
                for (int b = from; b < from + width; b++) Set(a, b, CoalLump);
                if (moved == 7) Set(a, from + 1, CoalGlint);
            }
        }
    }

    /// <summary>A steel beam from the side: light along its top, dark along its foot, a rivet every eight texels.</summary>
    public static void PaintBeam(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, Steel);
        if (c.Height >= 5)
            for (int x = 3; x < c.Width - 1; x += 8) c.SetRaw(x, c.Height / 2, Steel.Dark);
    }

    /// <summary>
    /// A lattice pier, sixteen texels wide: two steel posts with braces crossing between them every sixteen rows.
    /// What lies between is cut out, so the ground shows through.
    /// </summary>
    public static void PaintPier(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        for (int y = 0; y < h; y++)
        {
            for (int x = 0; x < 3; x++)
            {
                c.SetRaw(x, y, x == 0 ? Steel.Light : x == 2 ? Steel.Dark : Steel.Base);
                c.SetRaw(w - 1 - x, y, x == 0 ? Steel.Dark : x == 2 ? Steel.Light : Steel.Base);
            }
            // Braces: a rung every sixteen rows and a diagonal either way between rungs
            int row = (h - 1 - y) % 16;
            if (row == 0 || y == 0)
                for (int x = 3; x < w - 3; x++) c.SetRaw(x, y, Steel.Base);
            else
            {
                int d = 3 + row * (w - 7) / 15;
                c.SetRaw(d, y, Steel.Dark);
                c.SetRaw(w - 1 - d, y, Steel.Dark);
            }
        }
    }

    /// <summary>Three steel drums, two before and one behind, 42 by 40: blue, rust and blue, each with two bands.</summary>
    public static void PaintDrums(PixelCanvas c)
    {
        var blue = Tone.Of(78, 112, 168, 122, 156, 206, 52, 76, 126);
        var rust = Tone.Of(170, 96, 64, 206, 134, 96, 122, 66, 52);
        void Drum(int x, int y, Tone tone)
        {
            const int w = 18, h = 22;
            // The lid, seen from a little above, then the side with a band under the lid and one above the foot
            c.Rect(x + 2, y, w - 4, 6, tone.Light);
            c.Rect(x, y + 2, w, 3, tone.Light);
            c.Rect(x, y + 5, w, h - 5, tone.Base);
            c.Rect(x, y + 5, 2, h - 5, tone.Light);
            c.Rect(x + w - 3, y + 5, 3, h - 5, tone.Dark);
            c.HLine(x, y + 9, w, tone.Dark);
            c.HLine(x, y + h - 5, w, tone.Dark);
            c.HLine(x + 1, y + h - 1, w - 2, tone.Dark);
            c.Rect(x + 6, y + 2, 3, 2, tone.Dark);
        }
        Drum(12, 1, blue);
        Drum(1, 17, rust);
        Drum(22, 17, blue);
        Pix.Outline(c);
    }

    /// <summary>A column on a square base, as tall as its model; a fallen one lies along its tiles.</summary>
    private static void Column(KitBuilder kit, Prop prop, int w, int d)
    {
        if (prop.Width >= 4)
        {
            // Fallen: a drum lying east to west
            var along = kit.Face($"column.fallen.{w - 12}", w - 12, 22, c => PaintShaft(c, lying: true));
            var end = kit.Face("column.end", 24, 22, c => { Pix.Raised(c, 0, 0, 24, 22, PaleStone); Pix.Disc(c, 6, 5, 12, PaleStone.Dark); });
            var over = kit.Face($"column.over.{w - 12}", w - 12, 24, c => PaintShaft(c, lying: true));
            kit.Box(6, w - 6, d / 2f - 12, d / 2f + 12, 0, 22, over, along, end, end);
            return;
        }

        int rows = Rows(kit, prop.Height, 44, 190);
        float cx = w / 2f, cz = d / 2f + 2;
        kit.Block("column.base", PaleStone, cx - 15, cx + 15, cz - 15, cz + 15, 0, 7);
        var shaft = kit.Face($"column.shaft.{rows}", 22, rows, c => PaintShaft(c, lying: false));
        // A broken column ends in the break; a whole one in a capital
        bool broken = prop.Model.Contains("colum05") || prop.Model.Contains("colum06");
        var top = kit.Face(broken ? "column.break" : "column.top", 22, 22, c =>
        {
            Pix.Raised(c, 0, 0, 22, 22, PaleStone);
            if (broken) { c.Rect(4, 4, 14, 14, PaleStone.Dark); c.Rect(6, 6, 6, 5, PaleStone.Base); }
        });
        kit.Box(cx - 11, cx + 11, cz - 11, cz + 11, 7, 7 + rows, top, shaft, shaft, shaft);
        if (!broken) kit.Block("column.capital", PaleStone, cx - 15, cx + 15, cz - 15, cz + 15, 7 + rows, 13 + rows);
    }

    /// <summary>A fluted shaft: flutes three texels wide with a light and a dark edge, and a joint every 24 rows.</summary>
    private static void PaintShaft(PixelCanvas c, bool lying)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                int across = lying ? y : x, along = lying ? x : y;
                int flute = across % 4;
                var col = along % 24 == 23 ? PaleStone.Dark : flute == 0 ? PaleStone.Light : flute == 3 ? PaleStone.Dark : PaleStone.Base;
                c.SetRaw(x, y, col);
            }
    }

    /// <summary>
    /// A clipped hedge: tufts of leaves laid over one another a row at a time, each a small dome lit on its upper left and
    /// shaded under its foot; its front a tone darker than its top, with the light along the brim between them.
    /// </summary>
    private static void PaintHedge(PixelCanvas c, bool top, bool snow)
    {
        int w = c.Width, h = c.Height;
        var foot = Rgb(30, 84, 56);
        var (lit, mid, dark) = snow ? (Color.White, Snow, SnowShade) : top ? (LeafLight, Rgb(78, 168, 84), LeafDark) : (Rgb(70, 156, 80), Rgb(48, 128, 68), foot);
        c.Rect(0, 0, w, h, dark);
        for (int row = 0, y = -2; y < h; y += 4, row++)
            for (int col = 0, x = row % 2 * 4 - 4; x < w; x += 8, col++)
            {
                int cx = x + 4 + (int)(GroundBaker.Rand01(col, row, 671) * 3f) - 1, cy = y + 3;
                for (int dy = -3; dy <= 3; dy++)
                    for (int dx = -5; dx <= 5; dx++)
                    {
                        if (dx * dx / 25f + dy * dy / 10f > 1f || cx + dx < 0 || cx + dx >= w || cy + dy < 0 || cy + dy >= h) continue;
                        c.SetRaw(cx + dx, cy + dy, dy <= -1 && dx <= 1 && dx >= -3 ? lit : dy >= 2 || dy == 1 && dx >= 3 ? dark : mid);
                    }
            }
        // (what is left of a tuft under two others can be a single texel: it takes the colour beside it)
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                var own = c.Get(x, y);
                bool alone = true;
                for (int dy = -1; dy <= 1 && alone; dy++)
                    for (int dx = -1; dx <= 1 && alone; dx++)
                        if ((dx != 0 || dy != 0) && x + dx >= 0 && x + dx < w && y + dy >= 0 && y + dy < h && c.Get(x + dx, y + dy) is var n && (n.R, n.G, n.B) == (own.R, own.G, own.B)) alone = false;
                if (alone) c.SetRaw(x, y, c.Get(x > 0 ? x - 1 : x + 1, y));
            }
        if (top)
        {
            c.HLine(0, h - 1, w, snow ? SnowShade : LeafLight);
            c.VLine(0, 0, h, snow ? Color.White : LeafLight);
            return;
        }
        c.HLine(0, 0, w, LeafLight);
        c.HLine(0, h - 1, w, foot);
    }

    /// <summary>The top of a flower bed: a rim of the kerb round dark soil set with flowers in rows, red, yellow, white and pink by turns.</summary>
    private static void PaintFlowerBed(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        c.Rect(0, 0, w, h, PaleStone.Base);
        c.Rect(2, 2, w - 4, h - 4, Rgb(96, 70, 52));
        c.HLine(0, 0, w, PaleStone.Light);
        c.HLine(0, h - 1, w, PaleStone.Dark);
        Color[] petals = { Rgb(232, 76, 86), Rgb(246, 210, 76), Rgb(248, 246, 240), Rgb(240, 140, 186) };
        int row = 0;
        for (int y = 4; y + 3 <= h - 2; y += 5, row++)
            for (int x = 4 + (row % 2) * 3; x + 4 <= w - 2; x += 6)
            {
                // Each flower two texels square, its leaves two wide under it: nothing a texel on its own
                var petal = petals[(x / 6 + row) % petals.Length];
                c.Rect(x, y, 2, 2, petal);
                c.Rect(x + 1, y + 2, 2, 1, Leaf);
            }
    }

    // ------------------------------------------------------------------ sprites

    /// <summary>A three-toned lump: light on the upper left, dark on the lower right and along its foot.</summary>
    private static void Lump(PixelCanvas c, float cx, float cy, float rx, float ry, Color light, Color mid, Color dark, float flatBelow = float.MaxValue)
    {
        for (int y = (int)(cy - ry); y <= (int)MathF.Min(cy + ry, flatBelow); y++)
            for (int x = (int)(cx - rx); x <= (int)(cx + rx); x++)
            {
                float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                if (u * u + v * v > 1f) continue;
                c.Set(x, y, u + v * 1.2f < -0.4f ? light : u + v * 0.8f > 0.5f || v > 0.62f ? dark : mid);
            }
    }

    /// <summary>
    /// A fountain seen from a little above, <paramref name="size"/> across: a round basin of pale stone with
    /// water in the pond's blues, two ripple rings, and a jet on a pedestal in the middle.
    /// </summary>
    /// <summary>How many frames a fountain and a turbine move in (style guide, "Life").</summary>
    public const int MovingFrames = 4;

    /// <summary>
    /// A fountain, <paramref name="frame"/> of four: the rings in its basin travel outward, the top of its jet
    /// bobs a texel, and drops fall away from it to both sides.
    /// </summary>
    public static void PaintFountain(PixelCanvas c, int size, int frame = 0)
    {
        int w = c.Width, h = c.Height;
        float cx = w / 2f, ry = size * 0.3f, rx = size / 2f - 1, cy = h - ry - 12;

        // The basin's wall: the rim's ellipse dropped by ten rows
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float u = (x + 0.5f - cx) / rx;
                if (MathF.Abs(u) > 1f) continue;
                float edge = cy + ry * MathF.Sqrt(1f - u * u);
                if (y + 0.5f > edge && y + 0.5f <= edge + 10f)
                    c.Set(x, y, y + 0.5f > edge + 8f ? PaleStone.Dark : u < -0.55f ? PaleStone.Light : u > 0.55f ? PaleStone.Dark : PaleStone.Base);
            }

        // The rim, the water inside it, and the rings round where the jet falls
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                float dist = u * u + v * v;
                if (dist > 1f) continue;
                float inner = (x + 0.5f - cx) / (rx - 6), innerV = (y + 0.5f - cy) / (ry - 4);
                float within = inner * inner + innerV * innerV;
                if (within > 1f) { c.Set(x, y, v < -0.2f ? PaleStone.Light : PaleStone.Base); continue; }
                // Three rings a third of the way apart, each a quarter of that further out with every frame
                float phase = (within - 0.08f - 0.085f * frame) / 0.34f;
                bool ring = within > 0.08f && within < 0.86f && phase - MathF.Floor(phase) < 0.24f;
                c.Set(x, y, ring ? WaterLight : within > 0.86f && v < 0 ? WaterDark : Water);
            }

        // The pedestal and the jet: a column of white with pale blue sides, spreading at the top
        int px = (int)cx;
        c.Rect(px - 4, (int)cy - 10, 8, 12, PaleStone.Base);
        c.VLine(px - 4, (int)cy - 10, 12, PaleStone.Light);
        c.VLine(px + 3, (int)cy - 10, 12, PaleStone.Dark);
        c.Rect(px - 6, (int)cy - 12, 12, 3, PaleStone.Light);
        int jetTop = Math.Max(3, (int)cy - 44) + frame % 2;
        for (int y = jetTop; y < (int)cy - 12; y++)
        {
            int spread = y < jetTop + 8 ? 4 - (y - jetTop) / 3 : 1;
            c.Rect(px - spread, y, spread * 2, 1, WaterLight);
            c.Rect(px - 1, y, 2, 1, Color.White);
        }
        // Two drops to each side, half a cycle apart, falling away from the jet's top
        for (int drop = 0; drop < 2; drop++)
        {
            int fallen = (frame + drop * 2) % MovingFrames;
            c.Rect(px - 7 - fallen, jetTop + 5 + fallen * 5, 3, 2, WaterLight);
            c.Rect(px + 5 + fallen, jetTop + 7 + fallen * 5, 3, 2, WaterLight);
        }
        Pix.Outline(c);
    }

    /// <summary>
    /// A wind turbine: a white tower <paramref name="rows"/> tall narrowing to its top, a nacelle and three
    /// blades, turned thirty degrees with each of its four frames (the fourth step brings the next blade round).
    /// </summary>
    public static void PaintTurbine(PixelCanvas c, int rows, int frame = 0)
    {
        int w = c.Width, h = c.Height, mid = w / 2, hub = h - rows;
        var white = Tone.Of(214, 218, 228, 234, 236, 242, 170, 178, 200);
        for (int y = hub; y < h; y++)
        {
            int half = 3 + (y - hub) * 2 / rows;
            c.Rect(mid - half, y, half * 2, 1, white.Base);
            c.Set(mid - half, y, white.Light);
            c.Rect(mid + half - 2, y, 2, 1, white.Dark);
        }
        c.Rect(mid - 7, h - 4, 14, 4, Stone.Base);
        c.HLine(mid - 7, h - 4, 14, Stone.Light);

        // Blades a third of a turn apart, the first straight up in the first frame; each tapers from five texels to two
        void Blade(float degrees)
        {
            float angle = degrees * MathF.PI / 180f, dx = MathF.Sin(angle), dy = -MathF.Cos(angle);
            for (int i = 4; i < 43; i++)
            {
                int thick = i < 12 ? 5 : i < 30 ? 4 : 2;
                int x = (int)MathF.Round(mid + dx * i - thick / 2f), y = (int)MathF.Round(hub + dy * i - thick / 2f);
                c.Rect(x, y, thick, thick, white.Base);
                // Its upper edge catches the light
                c.Set(x, y, white.Light);
            }
        }
        for (int blade = 0; blade < 3; blade++) Blade(frame * 30f + blade * 120f);
        Pix.Disc(c, mid - 5, hub - 5, 10, white.Dark);
        Pix.Disc(c, mid - 3, hub - 3, 6, white.Light);
        Pix.Outline(c);
    }

    /// <summary>
    /// A statue's figure in green bronze, our own: a long-necked creature rearing on its hind legs, wings
    /// half open, in three flat shades.
    /// </summary>
    public static void PaintStatue(PixelCanvas c)
    {
        float s = c.Width / 40f;
        void Part(float cx, float cy, float rx, float ry) => Lump(c, cx * s, cy * s, rx * s, ry * s, Bronze.Light, Bronze.Base, Bronze.Dark);
        Part(20, 36, 9, 10);        // haunches
        Part(21, 26, 7, 9);         // chest
        Part(24, 15, 4, 8);         // neck
        Part(27, 8, 6, 4);          // head
        Part(10, 22, 7, 5);         // a wing
        Part(31, 25, 5, 4);         // the other, behind
        Part(13, 44, 4, 6);         // hind legs
        Part(26, 45, 4, 5);
        Part(8, 40, 6, 3);          // tail
        c.Rect((int)(31 * s), (int)(6 * s), 2, 2, Bronze.Dark);
        Pix.Outline(c);
    }

    /// <summary>
    /// A honey tree, 76 by 96: a broad crown in a warmer green than the forest's, on a thick trunk with a patch
    /// of honey.
    /// </summary>
    public static void PaintHoneyTree(PixelCanvas c)
    {
        var bark = Rgb(116, 80, 54);
        var barkDark = Rgb(86, 58, 42);
        var leaf = Rgb(150, 190, 84);
        var light = Rgb(196, 220, 104);
        var deep = Rgb(104, 150, 70);
        var honey = Rgb(236, 176, 64);

        c.Rect(31, 58, 14, 36, bark);
        c.VLine(31, 58, 36, Rgb(146, 104, 70));
        c.Rect(42, 58, 3, 36, barkDark);
        c.Rect(27, 92, 22, 3, barkDark);
        c.Rect(34, 70, 7, 9, honey);
        c.Rect(35, 79, 3, 4, honey);
        c.VLine(34, 70, 9, Rgb(250, 214, 110));

        void Clump(float cx, float cy, float rx, float ry) => Lump(c, cx, cy, rx, ry, light, leaf, deep);
        Clump(38, 34, 30, 26);
        Clump(18, 40, 16, 15);
        Clump(58, 42, 16, 15);
        Clump(28, 18, 18, 15);
        Clump(50, 20, 17, 15);
        Clump(38, 50, 22, 12);
        Pix.Outline(c);
    }

    /// <summary>Two wooden crates and one on top, 44 by 40.</summary>
    public static void PaintCrates(PixelCanvas c)
    {
        void Crate(int x, int y, int w, int h)
        {
            Pix.Raised(c, x, y, w, h, Wood);
            Pix.Border(c, x + 2, y + 2, w - 4, h - 4, DarkWood.Base);
            for (int i = 0; i < Math.Min(w, h) - 6; i += 2) c.Rect(x + 3 + i, y + 3 + i, 2, 1, DarkWood.Base);
        }
        Crate(1, 20, 20, 19);
        Crate(22, 18, 21, 21);
        Crate(11, 2, 19, 18);
        Pix.Outline(c);
    }

    /// <summary>A heap of coal: one mound and a shoulder in three flat darks with glints of two texels.</summary>
    public static void PaintCoal(PixelCanvas c)
    {
        var light = Rgb(104, 102, 112);
        var mid = Rgb(74, 72, 84);
        var dark = Rgb(54, 52, 66);
        int w = c.Width, h = c.Height;
        Lump(c, w * 0.45f, h - 2f, w * 0.44f, h - 6f, light, mid, dark, h - 2f);
        Lump(c, w * 0.76f, h - 1f, w * 0.22f, h * 0.5f, light, mid, dark, h - 2f);
        foreach (var (x, y) in new[] { (0.3f, 0.5f), (0.5f, 0.3f), (0.62f, 0.62f), (0.2f, 0.75f), (0.8f, 0.8f) })
            c.Rect((int)(w * x), (int)(h * y), 2, 1, Rgb(150, 150, 164));
        Pix.Outline(c);
    }

    /// <summary>A clipped cone of leaves on a short trunk, 30 by 58.</summary>
    public static void PaintTopiary(PixelCanvas c)
    {
        c.Rect(13, 48, 4, 9, DarkWood.Base);
        c.VLine(16, 48, 9, DarkWood.Dark);
        for (int y = 2; y < 50; y++)
        {
            int half = 1 + (y - 2) * 13 / 48;
            for (int x = 15 - half; x < 15 + half; x++)
                c.Set(x, y, x < 15 - half / 3 ? LeafLight : x >= 15 + half / 3 ? LeafDark : Leaf);
        }
        for (int y = 12; y < 48; y += 9) c.Rect(11, y, 5, 1, LeafDark);
        Pix.Outline(c);
    }

    /// <summary>Three worked stones one on another, 34 by 38.</summary>
    public static void PaintCairn(PixelCanvas c)
    {
        Pix.Raised(c, 2, 24, 30, 13, Stone);
        Pix.Raised(c, 6, 12, 22, 12, PaleStone);
        Pix.Raised(c, 10, 2, 14, 10, Stone);
        c.Rect(12, 16, 10, 1, Stone.Dark);
        c.Rect(12, 19, 7, 1, Stone.Dark);
        Pix.Outline(c);
    }

    /// <summary>A board 44 wide on two posts, pale with three dark lines, 48 by 60.</summary>
    public static void PaintBillboard(PixelCanvas c)
    {
        foreach (int x in new[] { 8, 37 })
        {
            c.Rect(x, 30, 3, 30, DarkWood.Base);
            c.VLine(x, 30, 30, DarkWood.Light);
        }
        Pix.Raised(c, 2, 2, 44, 30, DarkWood);
        Pix.Raised(c, 5, 5, 38, 24, Tone.Of(236, 226, 196));
        c.Rect(10, 11, 28, 2, DarkWood.Base);
        c.Rect(10, 16, 22, 2, DarkWood.Base);
        c.Rect(10, 21, 16, 2, DarkWood.Base);
        Pix.Outline(c);
    }

    /// <summary>What a neighbour's way in is called after its kind, in a prop's <c>Model</c> (plan 43 · LF8).</summary>
    public const string NeighbourEnding = "+neighbour";

    /// <summary>
    /// The way into the player's home at its spot (plan 43 · LF7; style guide, "Secret bases", "The way in at a spot"):
    /// a cave's dark mouth under an arch of its rock, a tree's dark hollow under a fringe of vines, a parting in a bush's
    /// leaves over the dark. The kind is a <c>SecretBaseKind</c>'s name.
    /// </summary>
    public static void PaintBaseEntrance(PixelCanvas c, string kind)
    {
        // A neighbour's way in (plan 43 · LF8) is the same, with a small green pennant on a pole at its right
        if (kind.EndsWith(NeighbourEnding, StringComparison.Ordinal))
        {
            PaintBaseEntrance(c, kind[..^NeighbourEnding.Length]);
            // Low on the card's left edge, flying out over the dark mouth, so neither a tree's canopy over the card's top
            // nor a roof beside it hides it (w117)
            c.Rect(3, 20, 2, 14, Rgb(96, 70, 52));
            for (int y = 0; y < 7; y++) c.HLine(5, 21 + y, 5 - Math.Abs(y - 3), Rgb(92, 176, 84));
            return;
        }
        var dark = Rgb(30, 24, 28);
        Tone rock = kind switch
        {
            "RedCave" => Tone.Of(176, 96, 78),
            "BrownCave" => Tone.Of(156, 116, 82),
            "BlueCave" => Tone.Of(106, 128, 168),
            "YellowCave" => Tone.Of(206, 178, 104),
            "Tree" => Tone.Of(124, 86, 58),
            _ => Tone.Of(74, 128, 58)
        };
        if (kind == "Shrub")
        {
            // Leaves parted over the dark: an oval of dark in a ring of leaf blocks
            c.FlatEllipse(15, 22, 13, 11, rock.Base);
            c.FlatEllipse(15, 24, 8, 8, dark);
            for (int i = 0; i < 9; i++) c.Rect(3 + i * 3, 11 + (i % 2) * 2, 3, 3, i % 3 == 0 ? rock.Light : rock.Dark);
            Pix.Outline(c);
            return;
        }
        // An arch: the rock (or the bark) round a mouth of dark, rounded at its head
        c.FlatEllipse(15, 18, 14, 15, rock.Base);
        c.Rect(1, 18, 28, 16, rock.Base);
        c.FlatEllipse(15, 20, 9, 10, dark);
        c.Rect(6, 20, 19, 14, dark);
        c.VLine(2, 18, 16, rock.Light);
        c.VLine(27, 18, 16, rock.Dark);
        if (kind == "Tree")
            // A fringe of vines hanging over the hollow's head
            for (int x = 7; x < 24; x += 3) c.VLine(x, 10, 6 + x % 4, Rgb(70, 130, 62));
        else
            // Two cracks in the rock beside the mouth
            { c.VLine(4, 22, 4, rock.Dark); c.VLine(25, 12, 5, rock.Dark); }
        Pix.Outline(c);
    }

    /// <summary>
    /// A photo spot's plate (plan 43 · LF4; style guide, "Props"): a short dark post and on it a cream plate tilted to
    /// the eye with a camera drawn on it in the post's wood, a red dot for its lamp.
    /// </summary>
    public static void PaintPhotoSpot(PixelCanvas c)
    {
        c.Rect(11, 16, 4, 14, DarkWood.Base);
        c.VLine(11, 16, 14, DarkWood.Light);
        Pix.Raised(c, 1, 1, 24, 17, DarkWood);
        Pix.Raised(c, 3, 3, 20, 13, Tone.Of(236, 226, 196));
        c.Rect(7, 7, 12, 7, DarkWood.Base);
        c.Rect(10, 5, 5, 2, DarkWood.Base);
        c.Rect(11, 9, 4, 3, Tone.Of(236, 226, 196).Base);
        c.Rect(16, 8, 2, 1, Tone.Of(214, 70, 70).Base);
        Pix.Outline(c);
    }

    /// <summary>
    /// The film studio's poster wall (plan 42 · PS4, part b; style guide, "The film studio", "The posters"): a hoarding
    /// of dark wood on three posts with the studio's four films painted on it in warm reds, each a poster lit from its
    /// top as a stage is (a crimson ground warming to orange), its film's emblem in cream and a gold band at its foot:
    /// an empty seat, a clock at its gilded hour, a letter sealed in green, a bolt over a pass.
    /// </summary>
    public static void PaintPosterWall(PixelCanvas c)
    {
        foreach (int x in new[] { 6, 44, 82 })
        {
            c.Rect(x, 44, 4, 16, DarkWood.Base);
            c.VLine(x, 44, 16, DarkWood.Light);
        }
        Pix.Raised(c, 0, 2, 92, 46, DarkWood);
        var cream = Tone.Of(244, 228, 196).Base;
        var gold = Tone.Of(226, 176, 72);
        for (int i = 0; i < 4; i++)
        {
            int px = 4 + i * 22, py = 5, pw = 18, ph = 39;
            // the ground: deep crimson at the foot warming to a lit orange at the top, in bands of three rows
            for (int y = 0; y < ph; y++)
            {
                float t = y / (float)(ph - 1);
                int r = (int)(232 - 92 * t), g = (int)(108 - 82 * t), b = (int)(64 - 30 * t);
                c.Rect(px, py + y / 3 * 3, pw, Math.Min(3, ph - y / 3 * 3), Rgb(r, g, b));
            }
            // a spotlight's pale ring behind the emblem
            c.Rect(px + 4, py + 6, 10, 1, Rgb(250, 168, 104));
            int ex = px + 9, ey = py + 16;
            switch (i)
            {
                case 0: // The Empty Seat: a theatre's chair, nobody in it
                    c.Rect(ex - 4, ey - 6, 8, 7, cream);
                    c.Rect(ex - 5, ey + 1, 10, 3, cream);
                    c.Rect(ex - 4, ey + 4, 2, 4, cream);
                    c.Rect(ex + 2, ey + 4, 2, 4, cream);
                    c.Rect(ex - 3, ey - 5, 6, 5, Rgb(150, 38, 40));
                    break;
                case 1: // The Gilded Hour: a clock face at a minute to the hour
                    for (int dy = -6; dy <= 6; dy++)
                        for (int dx = -6; dx <= 6; dx++)
                        {
                            int d = dx * dx + dy * dy;
                            if (d <= 36) c.Set(ex + dx, ey + dy, d >= 25 ? gold.Base : cream);
                        }
                    c.Rect(ex, ey - 5, 1, 5, Rgb(60, 30, 30));
                    c.Rect(ex - 3, ey, 3, 1, Rgb(60, 30, 30));
                    break;
                case 2: // Letters in the Fog: a letter sealed in green ink
                    c.Rect(ex - 6, ey - 4, 12, 9, cream);
                    for (int k = 0; k < 6; k++) { c.Set(ex - 6 + k, ey - 4 + k, Rgb(196, 170, 140)); c.Set(ex + 5 - k, ey - 4 + k, Rgb(196, 170, 140)); }
                    c.Rect(ex - 1, ey + 1, 3, 3, Rgb(64, 150, 92));
                    break;
                default: // Thunder at Marlowe Pass: a bolt over two peaks
                    for (int k = 0; k < 6; k++) { c.Rect(ex - 7 + k, ey + 7 - k, 1, k + 1, Rgb(96, 40, 44)); c.Rect(ex + 6 - k, ey + 7 - k, 1, k + 1, Rgb(96, 40, 44)); }
                    c.Rect(ex, ey - 7, 3, 2, gold.Base);
                    c.Rect(ex - 1, ey - 5, 3, 2, gold.Base);
                    c.Rect(ex - 2, ey - 3, 5, 1, gold.Base);
                    c.Rect(ex, ey - 2, 3, 2, gold.Base);
                    c.Rect(ex - 1, ey, 2, 3, gold.Base);
                    break;
            }
            // the title's gold band, its letters three dark strokes
            Pix.Raised(c, px + 1, py + ph - 9, pw - 2, 6, gold);
            c.Rect(px + 3, py + ph - 7, 4, 1, Rgb(96, 40, 32));
            c.Rect(px + 8, py + ph - 7, 6, 1, Rgb(96, 40, 32));
            c.Rect(px + 5, py + ph - 5, 8, 1, Rgb(96, 40, 32));
        }
        Pix.Outline(c);
    }

    /// <summary>
    /// A mass of rock filling its canvas: three peaks of different heights in the boulders' shades, with a
    /// ledge line every ten rows.
    /// </summary>
    public static void PaintOutcrop(PixelCanvas c)
    {
        var light = Rgb(196, 192, 190);
        var mid = Rgb(150, 146, 150);
        var dark = Rgb(104, 100, 112);
        int w = c.Width, h = c.Height;
        Lump(c, w * 0.5f, h - 1f, w * 0.49f, h * 0.62f, light, mid, dark, h - 1f);
        Lump(c, w * 0.3f, h * 0.55f, w * 0.22f, h * 0.5f, light, mid, dark, h - 1f);
        Lump(c, w * 0.62f, h * 0.45f, w * 0.2f, h * 0.44f, light, mid, dark, h - 1f);
        for (int y = h - 10; y > h / 3; y -= 10)
            for (int x = 6; x < w - 14; x += 22)
            {
                int at = x + (y / 10 % 2) * 9;
                if (c.IsOpaque(at, y) && c.IsOpaque(at + 9, y)) c.Rect(at, y, 9, 1, Rgb(74, 70, 86));
            }
        Pix.Outline(c);
    }

    /// <summary>A lattice mast filling its canvas, with a red light on top that burns all night.</summary>
    public static void PaintLatticeMast(PixelCanvas c)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        for (int y = 6; y < h; y++)
        {
            int half = 2 + (y - 6) * (mid - 3) / (h - 6);
            c.Rect(mid - half, y, 2, 1, Iron.Light);
            c.Rect(mid + half - 2, y, 2, 1, Iron.Base);
            if (y % 10 == 0) c.Rect(mid - half, y, half * 2, 2, Iron.Base);
        }
        c.Rect(mid - 2, 0, 4, 6, Rgb(236, 70, 70));
        Pix.Lit(c, mid - 2, 0, 4, 6, ArtSheet.PublicLight);
        Pix.Outline(c);
    }

    /// <summary>
    /// Lumiose City's tower (plan 23 · Z2; style guide, "Props"): four boxes of steel lattice stacked, each narrower than
    /// the one under it, with a crown of light and a spire, centred on its tiles.
    /// </summary>
    private static void PrismTower(KitBuilder kit, int w, int d)
    {
        // Redrawn in plan 23 · Z2's second part (style guide, "Props"): from the field's steep camera a tall dark lattice
        // read as a black block off the top of the picture. Four short stages, each narrower and shorter than the one under
        // it, so the camera sees a stepped pyramid of bright decks with a lit wall under each, the whole about four and a
        // half tiles high, so it stands whole in the picture with the player a tile or two from its foot
        float cx = w / 2f, cz = d / 2f;
        (float Half, float Y0, float Y1)[] stages = { (64, 0, 40), (50, 40, 74), (36, 74, 102), (22, 102, 122) };
        foreach (var (half, y0, y1) in stages)
        {
            int side = (int)(half * 2), tall = (int)(y1 - y0);
            var face = kit.Face($"prismtower.wall.{side}x{tall}", side, tall, c => PaintTowerLattice(c));
            var top = kit.Face($"prismtower.deck.{side}", side, side, c => PaintTowerDeck(c));
            kit.Box(cx - half, cx + half, cz - half, cz + half, y0, y1, top, face, face, face, face);
        }
        var crown = kit.Face("prismtower.crown2", 24, 8, c =>
        {
            c.Rect(0, 0, 24, 8, Rgb(232, 176, 84));
            c.Rect(2, 2, 20, 4, Rgb(250, 226, 150));
            Pix.Lit(c, 0, 0, 24, 8, ArtSheet.PublicLight);
        });
        kit.Box(cx - 12, cx + 12, cz - 12, cz + 12, 122, 130, crown, crown, crown, crown, crown);
        kit.Sprite(kit.Face("prismtower.spire2", 6, 18, c =>
        {
            c.Rect(2, 6, 2, 12, Rgb(214, 222, 236));
            c.Rect(0, 0, 6, 6, Rgb(250, 226, 150));
            Pix.Lit(c, 0, 0, 6, 6, ArtSheet.PublicLight);
        }), cx, cz, 130);
    }

    /// <summary>
    /// A wall of a stage of Lumiose's tower: lit glass between pale steel mullions, a pale steel post at each corner, and a
    /// band of gold light under the deck above (plan 23 · Z2, second part; style guide, "Props").
    /// </summary>
    public static void PaintTowerLattice(PixelCanvas c)
    {
        var steel = Tone.Of(176, 188, 210, 214, 222, 236, 128, 142, 170);
        int w = c.Width, h = c.Height;
        // The glass, lit, its panes crossed by mullions every eight texels and a transom every ten rows
        c.Rect(0, 0, w, h, Rgb(176, 224, 244));
        Pix.Lit(c, 0, 0, w, h, ArtSheet.PublicLight);
        for (int x = 6; x < w - 4; x += 8) c.Rect(x, 0, 2, h, steel.Light);
        for (int y = 10; y < h - 2; y += 10) c.Rect(0, y, w, 2, steel.Base);
        // The band of gold light under the deck
        int band = Math.Min(6, h / 6);
        c.Rect(0, 0, w, band, Rgb(250, 226, 150));
        Pix.Lit(c, 0, 0, w, band, ArtSheet.PublicLight);
        // The corner posts and the plinth
        c.Rect(0, 0, 3, h, steel.Light);
        c.Rect(w - 3, 0, 3, h, steel.Base);
        c.Rect(0, h - 3, w, 3, steel.Dark);
    }

    /// <summary>The deck on top of a stage of Lumiose's tower: pale steel plate, its rim lit gold.</summary>
    public static void PaintTowerDeck(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        c.Rect(0, 0, w, h, Rgb(226, 230, 240));
        // Seams of the plate
        for (int y = 8; y < h - 4; y += 8) c.Rect(4, y, w - 8, 1, Rgb(204, 210, 224));
        // The lit rim
        c.Rect(0, 0, w, 3, Rgb(250, 226, 150));
        c.Rect(0, h - 3, w, 3, Rgb(250, 226, 150));
        c.Rect(0, 0, 3, h, Rgb(250, 226, 150));
        c.Rect(w - 3, 0, 3, h, Rgb(250, 226, 150));
        Pix.Lit(c, 0, 0, w, 3, ArtSheet.PublicLight);
        Pix.Lit(c, 0, h - 3, w, 3, ArtSheet.PublicLight);
        Pix.Lit(c, 0, 0, 3, h, ArtSheet.PublicLight);
        Pix.Lit(c, w - 3, 0, 3, h, ArtSheet.PublicLight);
    }

    // ------------------------------------------------------------------ the Battle Zone (plan 01 · M10)

    /// <summary>The four colours a container comes in: rust, sea green, ochre and slate blue.</summary>
    private static readonly Tone[] ContainerPaint =
    {
        Tone.Of(176, 84, 62, 206, 118, 90, 126, 56, 54),
        Tone.Of(62, 138, 128, 98, 172, 158, 40, 98, 104),
        Tone.Of(206, 160, 70, 232, 194, 108, 152, 112, 58),
        Tone.Of(84, 110, 156, 118, 144, 186, 56, 76, 122)
    };

    /// <summary>How tall a container stands, in rows of art.</summary>
    public const int ContainerRows = 62;

    /// <summary>Which of the four colours a container standing on a tile is painted.</summary>
    public static int ContainerPaintAt(int x, int y) => ((x * 7 + y * 13) % ContainerPaint.Length + ContainerPaint.Length) % ContainerPaint.Length;

    /// <summary>
    /// A shipping container (the Fight Area's quay): a box of corrugated steel as large as its tiles, in one of four
    /// colours by where it stands, framed in a darker shade of itself with a casting at each corner. Its south end
    /// has the doors.
    /// </summary>
    private static void Container(KitBuilder kit, Prop prop, int w, int d)
    {
        int paint = ContainerPaintAt(prop.X, prop.Y);
        var tone = ContainerPaint[paint];
        int x0 = 3, x1 = w - 3, z0 = 6, z1 = d - 4, h = ContainerRows;
        var top = kit.Face($"container.top.{paint}.{x1 - x0}x{z1 - z0}", x1 - x0, z1 - z0, c => PaintContainerTop(c, tone));
        var doors = kit.Face($"container.doors.{paint}.{x1 - x0}", x1 - x0, h, c => PaintContainerDoors(c, tone, ContainerMarks[paint]));
        var side = kit.Face($"container.side.{paint}.{z1 - z0}", z1 - z0, h, c => PaintContainerSide(c, tone));
        kit.Box(x0, x1, z0, z1, 0, h, top, doors, side, side);
    }

    /// <summary>A container's frame: a border three texels wide in the paint's dark, and a steel casting in each corner.</summary>
    private static void ContainerFrame(PixelCanvas c, Tone tone)
    {
        int w = c.Width, h = c.Height;
        for (int i = 0; i < 3; i++) Pix.Border(c, i, i, w - 2 * i, h - 2 * i, i == 0 ? tone.Deep : tone.Dark);
        c.HLine(1, 1, w - 2, tone.Base);
        foreach (var (cx, cy) in new[] { (0, 0), (w - 5, 0), (0, h - 5), (w - 5, h - 5) })
        {
            c.Rect(cx, cy, 5, 5, Iron.Base);
            c.Rect(cx + 1, cy + 1, 3, 3, Iron.Light);
            c.Rect(cx + 2, cy + 2, 1, 1, Iron.Dark);
        }
    }

    /// <summary>A side of a container: upright ribs four texels apart, lit on their left and dark on their right.</summary>
    public static void PaintContainerSide(PixelCanvas c, int paint) => PaintContainerSide(c, ContainerPaint[paint]);

    private static void PaintContainerSide(PixelCanvas c, Tone tone)
    {
        int w = c.Width, h = c.Height;
        for (int x = 0; x < w; x++)
        {
            int rib = x % 4;
            c.VLine(x, 0, h, rib == 0 ? tone.Light : rib == 3 ? tone.Dark : tone.Base);
        }
        // The foot is scuffed and in the shade of the ribs above it
        Pix.Shade(c, 0, h - 8, w, 8, 0.12f);
        ContainerFrame(c, tone);
    }

    /// <summary>
    /// The door end of a container: two leaves of the same ribbed steel, each with two locking bars from top to
    /// bottom and a handle on its inner bar, a seam between them and stencilled letters on the left leaf.
    /// </summary>
    public static void PaintContainerDoors(PixelCanvas c, int paint) => PaintContainerDoors(c, ContainerPaint[paint], ContainerMarks[paint]);

    /// <summary>What is stencilled on a container of each colour: the quay's letters and the line's.</summary>
    private static readonly string[] ContainerMarks = { "FA RD", "FA SG", "FA OC", "FA SB" };

    private static void PaintContainerDoors(PixelCanvas c, Tone tone, string text)
    {
        int w = c.Width, h = c.Height, mid = w / 2;
        for (int x = 0; x < w; x++)
        {
            int rib = x % 8;
            c.VLine(x, 0, h, rib == 0 ? tone.Light : rib == 7 ? tone.Dark : tone.Base);
        }
        Pix.Shade(c, 0, h - 8, w, 8, 0.12f);
        c.VLine(mid - 1, 3, h - 6, tone.Deep);
        c.VLine(mid, 3, h - 6, tone.Light);
        foreach (int leaf in new[] { 0, 1 })
        {
            int lx0 = leaf == 0 ? 3 : mid + 1, lx1 = leaf == 0 ? mid - 1 : w - 3, span = lx1 - lx0;
            foreach (int bar in new[] { lx0 + span / 3, lx0 + span * 2 / 3 })
            {
                c.VLine(bar, 5, h - 10, Steel.Light);
                c.VLine(bar + 1, 5, h - 10, Steel.Dark);
                // The cams that grip the frame, top and bottom, and a keeper halfway
                c.Rect(bar - 1, 4, 4, 3, Steel.Base);
                c.Rect(bar - 1, h - 8, 4, 3, Steel.Base);
                c.Rect(bar - 1, h / 2 - 1, 4, 2, Steel.Dark);
            }
            // The handle, on the bar nearer the seam
            int inner = leaf == 0 ? lx0 + span * 2 / 3 : lx0 + span / 3;
            c.Rect(leaf == 0 ? inner - 7 : inner + 2, h * 3 / 5, 7, 2, Steel.Light);
            c.Rect(leaf == 0 ? inner - 7 : inner + 8, h * 3 / 5, 1, 5, Steel.Base);
        }
        // Stencilled letters high on the left leaf, as every container carries
        if (Pix.TextWidth(text) + 12 < mid)
        {
            int tx = 8, ty = 9;
            c.Rect(tx - 2, ty - 2, Pix.TextWidth(text) + 4, Pix.TextHeight + 4, tone.Dark);
            Pix.Text(c, tx, ty, text, Rgb(238, 238, 232));
        }
        ContainerFrame(c, tone);
    }

    /// <summary>A container's roof from above: ribs across it, lit along its south and west edges.</summary>
    public static void PaintContainerTop(PixelCanvas c, int paint) => PaintContainerTop(c, ContainerPaint[paint]);

    private static void PaintContainerTop(PixelCanvas c, Tone tone)
    {
        int w = c.Width, h = c.Height;
        var roof = Tone.Of(PixelCanvas.Light1(tone.Base, 0.1f));
        for (int x = 0; x < w; x++)
        {
            int rib = x % 8;
            c.VLine(x, 0, h, rib == 0 ? roof.Light : rib == 7 ? roof.Dark : roof.Base);
        }
        ContainerFrame(c, tone);
        c.HLine(5, h - 1, w - 10, tone.Light);
        c.VLine(0, 5, h - 10, tone.Light);
    }

    /// <summary>
    /// The fountain in a pool before the Battle Frontier's gate: a square plinth of pale stone standing in the
    /// pool's water, a second step on it, and on that the town fountain's round basin and jet.
    /// </summary>
    private static void GrandFountain(KitBuilder kit, int w, int d)
    {
        // The plinth is the three tiles the world blocks in the middle of the model's box
        float cx = w / 2f, cz = d / 2f;
        float half = MathF.Min(46, MathF.Min(w, d) / 2f - 4);
        kit.Block("grandfountain.plinth", Stone, cx - half, cx + half, cz - half + 4, cz + half, 0, 10);
        float step = MathF.Round(half * 0.7f);
        kit.Block("grandfountain.step", PaleStone, cx - step, cx + step, cz - step + 4, cz + step - 4, 10, 18);
        int size = (int)(step * 2) - 6;
        kit.Sprite(kit.Frames($"fountain.{size}", size, size * 3 / 4 + 22, MovingFrames, 6f, (c, frame) => PaintFountain(c, size, frame)), cx, cz + step - 8, 18);
    }

    private static readonly Tone PoolTile = Tone.Of(224, 226, 222, 244, 246, 242, 170, 176, 188);

    /// <summary>How wide a pool's kerb is and how high it stands, in texels.</summary>
    public const int PoolKerb = 6;

    /// <summary>
    /// A swimming pool of the Resort Area, as large as its tiles: a kerb of pale tiles round water in the pond's
    /// blues, lane lines, a ladder at its south-east corner, and a parasol over a deckchair at its north-east.
    /// </summary>
    private static void Pool(KitBuilder kit, int w, int d)
    {
        int x0 = 4, x1 = w - 4, z0 = 6, z1 = d - 4;
        var top = kit.Face($"pool.top.{x1 - x0}x{z1 - z0}", x1 - x0, z1 - z0, PaintPool);
        var front = kit.Face($"pool.kerb.{x1 - x0}", x1 - x0, PoolKerb, PaintPoolKerb);
        var side = kit.Face($"pool.kerb.{z1 - z0}", z1 - z0, PoolKerb, PaintPoolKerb);
        kit.Box(x0, x1, z0, z1, 0, PoolKerb, top, front, side, side);
        // The parasol stands on the kerb's north-east corner, its deckchair in its shade
        kit.Sprite(kit.Face("pool.parasol", 46, 58, PaintParasol), x1 - 14, z0 + 8, PoolKerb);
    }

    /// <summary>The pool from above: its kerb of tiles, the water with the kerb's shade along its north and west, lane lines and a ladder.</summary>
    public static void PaintPool(PixelCanvas c)
    {
        int w = c.Width, h = c.Height, kerb = PoolKerb;
        // The kerb: square tiles six texels across with dark joints
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                c.SetRaw(x, y, x % 6 == 5 || y % 6 == 5 ? PoolTile.Dark : x % 6 == 0 || y % 6 == 0 ? PoolTile.Light : PoolTile.Base);
        int wx0 = kerb, wy0 = kerb, ww = w - 2 * kerb, wh = h - 2 * kerb;
        c.Rect(wx0, wy0, ww, wh, Water);
        // The kerb's shade lies on the water along its north and west sides; the far side catches the light
        c.Rect(wx0, wy0, ww, 3, WaterDark);
        c.Rect(wx0, wy0, 3, wh, WaterDark);
        c.HLine(wx0 + 3, wy0 + wh - 1, ww - 3, WaterLight);
        // Lane lines: pale dashes four texels long
        for (int lane = 1; lane <= 3; lane++)
        {
            int lx = wx0 + ww * lane / 4;
            for (int y = wy0 + 6; y + 4 < wy0 + wh - 4; y += 8) c.Rect(lx, y, 1, 4, WaterLight);
        }
        // Ripples
        for (int i = 0; i < ww * wh / 260; i++)
        {
            int rx = wx0 + 5 + (i * 37 + 11) % Math.Max(1, ww - 12), ry = wy0 + 6 + (i * 23 + 7) % Math.Max(1, wh - 10);
            c.Rect(rx, ry, 3, 1, WaterLight);
        }
        // The ladder: two steel rails over the kerb's south side near its east corner, and rungs into the water
        int ladder = w - kerb - 14;
        foreach (int rail in new[] { ladder, ladder + 6 })
        {
            c.Rect(rail, h - kerb - 8, 2, kerb + 6, Steel.Light);
            c.Rect(rail + 1, h - kerb - 8, 1, kerb + 6, Steel.Dark);
        }
        for (int rung = h - kerb - 6; rung < h - kerb; rung += 3) c.HLine(ladder + 2, rung, 4, Steel.Base);
        Pix.Border(c, 0, 0, w, h, PoolTile.Dark);
        Pix.Border(c, wx0 - 1, wy0 - 1, ww + 2, wh + 2, PoolTile.Dark);
    }

    /// <summary>The kerb's upright face: one course of pale tiles.</summary>
    public static void PaintPoolKerb(PixelCanvas c)
    {
        Pix.Raised(c, 0, 0, c.Width, c.Height, PoolTile);
        for (int x = 5; x < c.Width; x += 6) c.VLine(x, 1, c.Height - 2, PoolTile.Dark);
    }

    /// <summary>
    /// A parasol over a deckchair: eight gores, turquoise and white by turns, seen a little from above on a white
    /// pole, and under it a chair of white slats with a turquoise towel.
    /// </summary>
    public static void PaintParasol(PixelCanvas c)
    {
        int w = c.Width, h = c.Height;
        float cx = w / 2f;
        // The deckchair: a sloping back and a seat on short legs
        int seatY = h - 9;
        c.Rect((int)cx - 15, seatY, 22, 3, WhiteWood.Base);
        c.HLine((int)cx - 15, seatY, 22, WhiteWood.Light);
        for (int i = 0; i < 9; i++) c.Rect((int)cx - 16 - i / 3, seatY - 1 - i, 3, 2, i % 3 == 0 ? WhiteWood.Dark : WhiteWood.Base);
        c.Rect((int)cx - 13, seatY + 3, 2, 5, WhiteWood.Dark);
        c.Rect((int)cx + 4, seatY + 3, 2, 5, WhiteWood.Dark);
        c.Rect((int)cx - 8, seatY - 1, 10, 2, Turquoise.Base);
        c.HLine((int)cx - 8, seatY - 1, 10, Turquoise.Light);
        // The pole
        c.Rect((int)cx + 1, 16, 2, h - 18, WhiteWood.Base);
        c.VLine((int)cx + 2, 16, h - 18, WhiteWood.Dark);
        // The canopy: a flattened dome, its gores fanning from the crown
        float px = cx + 2, py = 15, rx = w / 2f - 3, ry = 13;
        for (int y = 0; y < 30; y++)
            for (int x = 0; x < w; x++)
            {
                float u = (x + 0.5f - px) / rx, v = (y + 0.5f - py) / ry;
                if (u * u + v * v > 1f) continue;
                // The underside shows as a darker lip along the near edge
                bool lip = v > 0 && u * u + (v - 0.18f) * (v - 0.18f) / 0.72f > 1f;
                int gore = (int)MathF.Floor((MathF.Atan2(v - 0.25f, u) + MathF.PI) / (MathF.PI / 4f));
                var tone = gore % 2 == 0 ? Turquoise : WhiteWood;
                c.Set(x, y, lip ? tone.Dark : v < -0.35f ? tone.Light : tone.Base);
            }
        c.Rect((int)px - 1, (int)(py - ry) - 2, 2, 3, WhiteWood.Light);
        Pix.Outline(c);
    }
}
