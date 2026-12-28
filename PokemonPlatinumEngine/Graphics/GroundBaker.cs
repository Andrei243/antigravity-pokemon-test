using System;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Pixel art for rooms at the field's 32 texels per tile (style guide, "Rooms"): the floor (planks or tiles, with
/// the walls' contact shade in two flat steps) and the walls (crown moulding, wallpaper, chair rail, panelled
/// wainscot, skirting). Outdoor ground is <see cref="PixelGround"/>. Also the shared tile lookup and hash noise
/// for the field builders. No GPU calls.
/// </summary>
internal static class GroundBaker
{
    public const int ArtTile = 32;

    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    // ------------------------------------------------------------------ floors

    private static readonly Color Plank = Rgb(210, 160, 108);
    private static readonly Color PlankLight = Rgb(220, 172, 120);
    private static readonly Color PlankDark = Rgb(198, 148, 98);
    private static readonly Color PlankGroove = Rgb(156, 112, 76);

    /// <summary>Paints a room's floor into one texture laid over the 3D floor.</summary>
    public static PixelCanvas BakeInterior(Map map) => BakeInterior(map, out _);

    /// <summary>The same, and the mask of the water on it: a Gym's pools move as the field's water does (none where its puzzle draws its own).</summary>
    public static PixelCanvas BakeInterior(Map map, out PixelCanvas? water)
    {
        water = null;
        PixelCanvas c;
        if (map.Interior == InteriorStyle.Street)
        {
            // A covered street (plan 22, wave 48: Join Avenue): the ground its tiles say, the street's paving, and pale
            // flagstones where a tile is plain floor, a wall's foot or a door's
            c = PixelGround.Bake(map, new TileWindow(0, 0, map.Width, map.Height), pad: 0, worldSeeds: false, out _);
            for (int ty = 0; ty < map.Height; ty++)
                for (int tx = 0; tx < map.Width; tx++)
                {
                    if (map.GetGroundTile(tx, ty) is not (TileType.Floor or TileType.Wall or TileType.Door)) continue;
                    for (int y = 0; y < ArtTile; y++)
                        for (int x = 0; x < ArtTile; x++)
                            c.SetRaw(tx * ArtTile + x, ty * ArtTile + y, FloorTexel(InteriorStyle.Street, tx * ArtTile + x, ty * ArtTile + y));
                }
        }
        else if (map.Interior == InteriorStyle.Gym)
        {
            // A Gym's floor is the ground its tiles say, as the field's is (lawn, flowers, paths, earth), and its hall's
            // own tiles where its tiles are floor, wall or door (a wall's shows at the foot of an inner wall with no face
            // to the south, a door's round the exit mat; style guide, "Gyms")
            c = PixelGround.Bake(map, new TileWindow(0, 0, map.Width, map.Height), pad: 0, worldSeeds: false, out water);
            if (map.Puzzle is PastoriaWater || RoomInTheRound.Is(map)) water = null;
            var hall = HallTiles(map.ArenaType, map.Hall);
            // (an imported Gym's paving and lawn are its import's word for "floor", but in a greenhouse; its ledges are a step in
            // the hall's own tiles)
            bool Laid(TileType t) => t is TileType.Floor or TileType.Wall or TileType.Door || map.IsStreamed && map.ArenaType != null
                && (t is TileType.Paving or TileType.LedgeDown || t is TileType.Grass or TileType.FlowerGrass && map.ArenaType is not (PokemonType.Grass or PokemonType.Bug));
            for (int ty = 0; ty < map.Height; ty++)
                for (int tx = 0; tx < map.Width; tx++)
                {
                    if (!Laid(map.GetGroundTile(tx, ty))) continue;
                    for (int y = 0; y < ArtTile; y++)
                        for (int x = 0; x < ArtTile; x++)
                            c.SetRaw(tx * ArtTile + x, ty * ArtTile + y, PalaceArt.IsPalace(map.Hall) ? PalaceArt.FloorTexel(map.Hall!.Value, tx * ArtTile + x, ty * ArtTile + y) : HallTexel(hall, tx * ArtTile + x, ty * ArtTile + y));
                }
            for (int ty = 0; ty < map.Height; ty++)
                for (int tx = 0; tx < map.Width; tx++)
                    if (map.IsStreamed && map.ArenaType != null && map.GetGroundTile(tx, ty) == TileType.LedgeDown)
                    {
                        // The step's lip catches the light, and its face under it is in shade
                        c.Rect(tx * ArtTile, ty * ArtTile + 14, ArtTile, 3, PixelCanvas.Light1(hall.A, 0.6f));
                        c.Rect(tx * ArtTile, ty * ArtTile + 17, ArtTile, 9, PixelCanvas.Shadow(hall.Grout, 0.1f));
                        c.Rect(tx * ArtTile, ty * ArtTile + 26, ArtTile, 3, PixelCanvas.Shadow(hall.Grout, 0.35f));
                    }
            // What is laid into the floors of Voioasa's palace, and the runners over them (plan 46 · CP26)
            if (PalaceArt.IsPalace(map.Hall)) PalaceArt.PaintInlays(c, map);
            // A slope of ice is streaked down its fall, so a ramp reads as one (the Snowpoint Gym's bowl)
            for (int ty = 0; ty < map.Height; ty++)
                for (int tx = 0; tx < map.Width; tx++)
                {
                    var (slopeX, slopeZ) = map.SlopeAt(tx, ty);
                    if (map.GetGroundTile(tx, ty) == TileType.Ice && (slopeX != 0f || slopeZ != 0f))
                        IceStreaks(c, tx, ty, alongX: MathF.Abs(slopeX) > MathF.Abs(slopeZ));
                }
        }
        else
        {
            c = new PixelCanvas(map.Width * ArtTile, map.Height * ArtTile);
            // A house's floor is laid in its own look, its rug on it (style guide, "Rooms", "Houses of their own")
            var house = HouseLooks.Of(map);
            var tiles = PublicFloors.TilesOf(map);
            for (int y = 0; y < c.Height; y++)
                for (int x = 0; x < c.Width; x++)
                    c.SetRaw(x, y, house != null ? HouseLooks.FloorTexel(house, x, y) : tiles is { } own ? PublicFloors.FloorTexel(own, x, y) : StoreArt.IsStore(map.Hall) ? StoreArt.FloorTexel(map.Hall!.Value, x, y) : FloorTexel(map.Interior, x, y));
            // A room with ice on its floor (the Trick House's eighth puzzle, whose floor slides) shows the ice where it is,
            // the field's own, over the room's floor: planks under a slide read as a floor that is walked
            if (HasIce(map))
            {
                var ground = PixelGround.Bake(map, new TileWindow(0, 0, map.Width, map.Height), pad: 0, worldSeeds: false, out _);
                for (int ty = 0; ty < map.Height; ty++)
                    for (int tx = 0; tx < map.Width; tx++)
                    {
                        if (map.GetGroundTile(tx, ty) != TileType.Ice) continue;
                        for (int y = 0; y < ArtTile; y++)
                            for (int x = 0; x < ArtTile; x++)
                                c.SetRaw(tx * ArtTile + x, ty * ArtTile + y, ground.Get(tx * ArtTile + x, ty * ArtTile + y));
                    }
            }
            else if (house != null) HouseLooks.PaintRug(c, map, house);
        }

        PublicFloors.PaintInlays(c, map);

        // The walls shade the floor beside them: two flat steps
        var (lx, by) = map.RoomCorner();
        int left = lx * ArtTile, right = (map.Width - 1) * ArtTile, top = by * ArtTile, bottom = (map.Height - 1) * ArtTile;
        foreach (var (from, depth, amount) in new[] { (0, 6, 0.22f), (6, 6, 0.11f) })
        {
            Pix.Shade(c, left, top + from, right - left, depth, amount);
            Pix.Shade(c, left + from, top + 12, depth, bottom - top - 12, amount);
            Pix.Shade(c, right - from - depth, top + 12, depth, bottom - top - 12, amount);
        }

        for (int tx = 0; tx < map.Width; tx++)
            if (map.GetGroundTile(tx, map.Height - 1) == TileType.Door) ExitMat(c, tx * ArtTile, (map.Height - 1) * ArtTile, map.Interior);
        // A gate house's doors are in its side walls: the mat lies on the floor inside each, pointing at it
        for (int ty = 0; ty < map.Height - 1; ty++)
        {
            if (map.GetGroundTile(0, ty) == TileType.Door) ExitMat(c, ArtTile, ty * ArtTile, map.Interior, -1);
            if (map.GetGroundTile(map.Width - 1, ty) == TileType.Door) ExitMat(c, (map.Width - 2) * ArtTile, ty * ArtTile, map.Interior, 1);
        }
        // A GBA spin's arrows and stops, painted on the floor (plan 19 · K7; style guide, "Rooms", "Spin arrows")
        if (map.HasSpinStops)
            for (int ty = 0; ty < map.Height; ty++)
                for (int tx = 0; tx < map.Width; tx++)
                    PixelGround.SpinMark(c, tx * ArtTile, ty * ArtTile, map.BehaviourAt(tx, ty));
        return c;
    }

    /// <summary>A secret base's cave floor's three colours (plan 43 · LF7), null for any other room's look.</summary>
    private static (Color Light, Color Dark, Color Pebble)? Den(InteriorStyle style) => style switch
    {
        InteriorStyle.DenRedCave => (Rgb(196, 128, 100), Rgb(184, 116, 90), Rgb(150, 86, 66)),
        InteriorStyle.DenBrownCave => (Rgb(188, 152, 112), Rgb(176, 140, 102), Rgb(138, 104, 72)),
        InteriorStyle.DenBlueCave => (Rgb(150, 170, 196), Rgb(138, 158, 186), Rgb(100, 118, 148)),
        InteriorStyle.DenYellowCave => (Rgb(226, 206, 140), Rgb(214, 194, 128), Rgb(176, 152, 92)),
        InteriorStyle.DenTree or InteriorStyle.DenShrub => (default, default, default),
        _ => null
    };

    private static bool HasIce(Map map)
    {
        for (int ty = 0; ty < map.Height; ty++)
            for (int tx = 0; tx < map.Width; tx++)
                if (map.GetGroundTile(tx, ty) == TileType.Ice) return true;
        return false;
    }

    private static Color FloorTexel(InteriorStyle style, int x, int y)
    {
        if (style == InteriorStyle.House)
        {
            // Planks 8 wide running east-west, their joints staggered row by row; whole planks vary in tone
            int row = y / 8, along = x + row * 23 % 56, plank = along / 56, j = along % 56;
            if (y % 8 == 7 || j == 0) return PlankGroove;
            uint pick = Hash(plank, row, 601) % 5;
            var tone = pick == 0 ? PlankLight : pick == 1 ? PlankDark : Plank;
            // A short line of grain on about one plank in three
            int grain = 12 + (int)(Hash(plank, row, 602) % 24);
            if (Hash(plank, row, 603) % 3 == 0 && y % 8 == 3 && j >= grain && j < grain + 7) return PixelCanvas.Shadow(tone, 0.1f);
            return tone;
        }

        if (style is InteriorStyle.Tower or InteriorStyle.Aerie)
        {
            // A wooden tower's dark polished boards running east and west; the Violet Gym's pale boards running north and
            // south, the way its walkways lead to Falkner. Boards 8 wide, joints staggered, whole boards vary in tone
            bool tower = style == InteriorStyle.Tower;
            int across = tower ? y : x, along0 = tower ? x : y;
            int row = across / 8, along = along0 + row * 23 % 48, board = along / 48, j = along % 48;
            var (light, mid, dark, groove) = tower
                ? (Rgb(160, 108, 68), Rgb(148, 98, 60), Rgb(136, 90, 54), Rgb(92, 60, 38))
                : (Rgb(224, 198, 152), Rgb(214, 186, 140), Rgb(202, 174, 128), Rgb(158, 126, 88));
            if (across % 8 == 7 || j == 0) return groove;
            uint pick = Hash(board, row, tower ? 611 : 621) % 5;
            return pick == 0 ? light : pick == 1 ? dark : mid;
        }

        if (Den(style) is { } den)
        {
            // A secret base's floor by its kind (plan 43 · LF7): a cave's packed earth, a hollow tree's heartwood, a den's woven grass
            if (style == InteriorStyle.DenTree)
            {
                int col = x / 8, along = y + col * 19 % 48, board = along / 48, j = along % 48;
                if (x % 8 == 7 || j == 0) return Rgb(120, 84, 52);
                var wood = Hash(board, col, 661) % 3 == 0 ? Rgb(164, 118, 72) : Rgb(176, 128, 80);
                return Hash(board, col, 662) % 4 == 0 && j is >= 20 and <= 27 && (x % 8 is 2 or 5 || j is 20 or 27) ? PixelCanvas.Shadow(wood, 0.16f) : wood;
            }
            if (style == InteriorStyle.DenShrub)
            {
                bool weave = (x / 4 + y / 4) % 2 == 0;
                if ((weave ? x : y) % 4 == 0 && Hash(x / 2, y / 2, 663) % 3 == 0) return Rgb(108, 138, 66);
                return weave ? Rgb(150, 180, 96) : Rgb(138, 168, 86);
            }
            if (Hash(x / 2, y, 664) % 70 == 0) return den.Pebble;
            return Hash(x / 8, y / 8, 665) % 3 == 0 ? den.Dark : den.Light;
        }

        if (style == InteriorStyle.Tent)
        {
            // A Battle Tent's packed sand: two close tones in patches of eight, a darker grain in pairs of texels, so none stands alone
            if (Hash(x / 2, y, 631) % 90 == 0) return Rgb(184, 156, 112);
            return Hash(x / 8, y / 8, 632) % 3 == 0 ? Rgb(214, 188, 142) : Rgb(222, 198, 154);
        }

        if (style == InteriorStyle.Field)
        {
            // A sports ground's turf: stripes two tiles wide mown the two ways, a darker blade in pairs of texels now and then
            bool light = x / 64 % 2 == 0;
            var (mown, against) = (Rgb(98, 166, 78), Rgb(86, 150, 68));
            var tone = light ? mown : against;
            return Hash(x / 2, y / 2, 641) % 23 == 0 ? PixelCanvas.Shadow(tone, 0.12f) : tone;
        }

        if (style == InteriorStyle.Court)
        {
            // A hard court: blue-green in two close tones in patches of eight, a lighter fleck in pairs of texels
            var tone = Hash(x / 8, y / 8, 651) % 3 == 0 ? Rgb(74, 132, 128) : Rgb(80, 140, 134);
            return Hash(x / 2, y / 2, 652) % 41 == 0 ? PixelCanvas.Light1(tone, 0.2f) : tone;
        }

        if (style == InteriorStyle.GameHall)
        {
            // The Game Corner's carpet: deep red, a small gold lozenge in the middle of every tile, a darker seam between them
            int cx = x % 32, cy = y % 32, away = Math.Abs(cx - 16) + Math.Abs(cy - 16);
            if (away <= 3) return away == 3 ? Rgb(178, 132, 52) : Rgb(226, 182, 80);
            return cx == 0 || cy == 0 ? Rgb(126, 34, 50) : (cx + cy) % 4 == 0 ? Rgb(158, 50, 66) : Rgb(150, 44, 60);
        }
        var (a, b) = style switch
        {
            InteriorStyle.Museum => (Rgb(226, 222, 212), Rgb(214, 208, 196)),
            InteriorStyle.PokemonCenter => (Rgb(250, 242, 232), Rgb(240, 214, 212)),
            InteriorStyle.PokeMart => (Rgb(230, 238, 246), Rgb(206, 220, 236)),
            InteriorStyle.Street => (Rgb(226, 220, 204), Rgb(212, 204, 186)),
            _ => (Rgb(240, 242, 246), Rgb(222, 226, 234))
        };
        // Tiles 16 square in two close tones: a grout line on the right and at the foot, a light edge on the left and top
        var tile = (x / 16 + y / 16) % 2 == 0 ? a : b;
        int lx = x % 16, ly = y % 16;
        return lx == 15 || ly == 15 ? PixelCanvas.Shadow(b, 0.15f) : lx == 0 || ly == 0 ? PixelCanvas.Light1(tile, 0.35f) : tile;
    }

    /// <summary>The two tones of a Gym hall's floor tiles, in its leader's colours (style guide, "Gyms").</summary>
    private static (Color A, Color B, Color Grout) HallTiles(PokemonType? theme, HallStyle? hall) => hall switch
    {
        // The League's rooms that have no type (style guide, "The League's rooms"): its own slate, the Champion's
        // marble, the Hall of Fame's dark polished stone
        HallStyle.League => (Rgb(128, 140, 172), Rgb(116, 128, 160), Rgb(76, 86, 116)),
        HallStyle.Champion => (Rgb(228, 226, 216), Rgb(212, 210, 200), Rgb(168, 160, 140)),
        HallStyle.HallOfFame => (Rgb(58, 60, 84), Rgb(50, 52, 76), Rgb(32, 34, 52)),
        _ => HallTiles(theme)
    };

    private static (Color A, Color B, Color Grout) HallTiles(PokemonType? theme) => theme switch
    {
        // The rooms of the Elite Four: Aaron's mossy stone, Bertha's sandstone, Flint's basalt, Lucian's violet
        PokemonType.Bug => (Rgb(150, 176, 120), Rgb(138, 164, 110), Rgb(96, 120, 80)),
        PokemonType.Ground => (Rgb(214, 186, 140), Rgb(202, 172, 126), Rgb(150, 122, 86)),
        PokemonType.Fire => (Rgb(92, 74, 78), Rgb(80, 64, 70), Rgb(50, 40, 46)),
        PokemonType.Psychic => (Rgb(170, 140, 206), Rgb(156, 126, 194), Rgb(104, 80, 146)),
        // Veilstone's dojo: boards of pale wood; the Pastoria Gym's pool deck: white and pale blue
        PokemonType.Fighting => (Rgb(214, 172, 118), Rgb(200, 156, 104), Rgb(150, 108, 72)),
        PokemonType.Water => (Rgb(234, 242, 248), Rgb(206, 226, 240), Rgb(150, 182, 210)),
        // The Hearthome Gym's halls: dark slate in purple and plum
        PokemonType.Ghost => (Rgb(92, 78, 118), Rgb(80, 66, 104), Rgb(52, 42, 70)),
        PokemonType.Rock or PokemonType.Steel => (Rgb(176, 160, 142), Rgb(162, 146, 128), Rgb(118, 104, 92)),
        // The Snowpoint Gym's: frosted tiles of pale blue
        PokemonType.Ice => (Rgb(222, 234, 246), Rgb(206, 222, 240), Rgb(150, 176, 212)),
        // The Sunyshore Gym's: plates of steel, a power station's floor
        PokemonType.Electric => (Rgb(150, 160, 182), Rgb(138, 148, 170), Rgb(92, 100, 124)),
        // The Gyms of the later regions (style guide, "Rooms", "Public rooms"): a poisoner's plum, a dragon's lapis, a flier's sky,
        // a fairy's rose, a dark hall's slate, a greenhouse's moss
        PokemonType.Poison => (Rgb(184, 158, 196), Rgb(170, 142, 184), Rgb(118, 92, 134)),
        PokemonType.Dragon => (Rgb(134, 148, 196), Rgb(120, 134, 184), Rgb(76, 86, 136)),
        PokemonType.Flying => (Rgb(226, 238, 248), Rgb(208, 226, 242), Rgb(154, 182, 212)),
        PokemonType.Fairy => (Rgb(248, 226, 236), Rgb(240, 208, 224), Rgb(204, 156, 180)),
        PokemonType.Dark => (Rgb(116, 112, 128), Rgb(104, 100, 116), Rgb(66, 62, 78)),
        PokemonType.Grass => (Rgb(196, 208, 166), Rgb(182, 196, 152), Rgb(126, 142, 100)),
        _ => (Rgb(236, 232, 214), Rgb(222, 216, 196), Rgb(172, 164, 140))
    };

    private static readonly Color Streak = Rgb(206, 232, 250), StreakShade = Rgb(124, 176, 222);

    /// <summary>
    /// Streaks down a slope of ice (style guide, "Gyms"): five light lines a texel wide along the way the slope falls,
    /// six to twelve texels long, each with a blue line of shade beside it, placed by the tile's own seed.
    /// </summary>
    private static void IceStreaks(PixelCanvas c, int tx, int ty, bool alongX)
    {
        for (int i = 0; i < 5; i++)
        {
            int across = 3 + (int)(Hash(tx, ty, 700 + i) % 26), start = 2 + (int)(Hash(tx, ty, 710 + i) % 14);
            int length = 6 + (int)(Hash(tx, ty, 720 + i) % 7);
            for (int d = 0; d < length && start + d < ArtTile - 2; d++)
            {
                int ox = tx * ArtTile, oy = ty * ArtTile;
                if (alongX)
                {
                    c.SetRaw(ox + start + d, oy + across, Streak);
                    c.SetRaw(ox + start + d, oy + across + 1, StreakShade);
                }
                else
                {
                    c.SetRaw(ox + across, oy + start + d, Streak);
                    c.SetRaw(ox + across + 1, oy + start + d, StreakShade);
                }
            }
        }
    }

    private static Color HallTexel((Color A, Color B, Color Grout) hall, int x, int y)
    {
        // Squares of 16 in two tones, a grout line at the right and the foot, a light edge at the left and the top
        var tile = (x / 16 + y / 16) % 2 == 0 ? hall.A : hall.B;
        int lx = x % 16, ly = y % 16;
        return lx == 15 || ly == 15 ? hall.Grout : lx == 0 || ly == 0 ? PixelCanvas.Light1(tile, 0.3f) : tile;
    }

    /// <summary>The mat at a room's door, with an arrow pointing out: down through the front wall, or west (-1) or
    /// east (1) through a side wall.</summary>
    private static void ExitMat(PixelCanvas c, int ox, int oy, InteriorStyle style, int sideways = 0)
    {
        var mat = Tone.Of(style == InteriorStyle.PokeMart ? Rgb(80, 132, 220) : Rgb(212, 76, 76));
        c.Rect(ox + 2, oy + 3, 28, 24, mat.Deep);
        Pix.Raised(c, ox + 3, oy + 4, 26, 22, mat);
        if (sideways == 0)
        {
            c.Rect(ox + 14, oy + 8, 4, 7, Color.White);
            for (int i = 0; i < 5; i++) c.HLine(ox + 11 + i, oy + 15 + i, 10 - i * 2, Color.White);
            return;
        }
        // The same arrow turned on its side: a shaft of 7 by 4 and a head of five columns narrowing to its point
        int shaft = sideways < 0 ? ox + 17 : ox + 8;
        c.Rect(shaft, oy + 13, 7, 4, Color.White);
        for (int i = 0; i < 5; i++)
            c.Rect(sideways < 0 ? ox + 16 - i : ox + 15 + i, oy + 10 + i, 1, 10 - i * 2, Color.White);
    }

    // ------------------------------------------------------------------ walls

    /// <summary>
    /// The face a house's upper level stands on (plan 01 · M11: the gallery of the Old Chateau's hall; style guide,
    /// "Rooms"): the wall's own chair rail along its top and its panelled wainscot below, a panel to every 16 texels
    /// across and every 24 down, so the body repeats whole. 32 by <see cref="NatureArt.FaceCap"/> +
    /// <see cref="NatureArt.FaceBody"/>.
    /// </summary>
    public static PixelCanvas RoomFace()
    {
        var c = new PixelCanvas(32, NatureArt.FaceCap + NatureArt.FaceBody);
        var wainscot = Tone.Of(178, 124, 82);
        var trim = Tone.Of(250, 244, 226);
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < 32; x++)
            {
                Color col;
                if (y < 4) col = y == 0 ? trim.Light : y == 3 ? trim.Dark : trim.Base;
                else if (y < NatureArt.FaceCap) col = y == NatureArt.FaceCap - 1 ? wainscot.Dark : y == 4 ? PixelCanvas.Shadow(wainscot.Base, 0.18f) : wainscot.Base;
                else
                {
                    int px = x % 16, py = (y - NatureArt.FaceCap) % 24;
                    col = px == 15 ? wainscot.Dark : px == 0 ? wainscot.Light
                        : py == 0 ? wainscot.Light : py == 23 ? wainscot.Dark
                        : px >= 3 && px <= 12 && py >= 3 && py <= 20
                            ? (px == 3 || py == 3 ? wainscot.Dark : px == 12 || py == 20 ? wainscot.Light : wainscot.Base)
                            : wainscot.Base;
                }
                c.SetRaw(x, y, col);
            }
        return c;
    }

    /// <summary>
    /// Paints one wall of a room, the full height of the canvas (80 texels) and as wide as the wall: crown
    /// moulding, wallpaper with a small motif, a chair rail, panelled wainscot and a skirting board.
    /// </summary>
    public static void PaintWall(PixelCanvas c, InteriorStyle style) => PaintWall(c, style, 0);

    /// <summary>
    /// A room's wall strip from <paramref name="from"/> rows below its top down to the skirting: a wall cut away
    /// part of the way up (a room's inner walls) shows only the lower part of it.
    /// </summary>
    public static void PaintWall(PixelCanvas c, InteriorStyle style, int from) => PaintWall(c, style, from, null);

    /// <summary>
    /// The same for a Gym, whose walls are in its leader's colours (<paramref name="theme"/>, the type its stage is
    /// themed on; style guide, "Gyms"): a greenhouse's green, a dark hall's violet, a dojo's wood, a pool's blue.
    /// </summary>
    public static void PaintWall(PixelCanvas c, InteriorStyle style, int from, PokemonType? theme) => PaintWall(c, style, from, theme, null);

    /// <summary>The same for a hall with a look of its own and no type (<paramref name="hall"/>: a room of the League; style guide, "The League's rooms").</summary>
    public static void PaintWall(PixelCanvas c, InteriorStyle style, int from, PokemonType? theme, HallStyle? hall, HouseLook? house = null)
    {
        var (paper, motif, wainscot, trim, skirting) = WallColours(style, theme, hall, house);

        const int crown = 6, rail = 48, panels = 52, skirt = 74;
        int w = c.Width, h = c.Height;
        for (int ry = 0; ry < h; ry++)
            for (int x = 0; x < w; x++)
            {
                int y = ry + from;
                Color col;
                if (y < crown) col = y == 0 ? trim.Light : y == crown - 1 ? trim.Dark : trim.Base;
                else if (y < rail)
                {
                    // Wallpaper: a four-texel motif on a grid 16 by 14, every other row of them half a step along
                    int row = (y - crown) / 14, my = (y - crown) % 14, mx = (x + row % 2 * 8) % 16;
                    if (house != null)
                        col = HouseLooks.PaperTexel(house, x, y - crown);
                    else if (PalaceArt.IsPalace(hall))
                        // Voioasa's palace: a paper of each room's own (plan 46 · CP26)
                        col = PalaceArt.PaperTexel(hall!.Value, x, y - crown);
                    else if (style == InteriorStyle.Tower)
                        // Paper screens: a lattice of timber two texels wide every sixteen across and fourteen down
                        col = x % 16 is 0 or 1 || my is 0 or 1 ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else if (style is InteriorStyle.DenRedCave or InteriorStyle.DenBrownCave or InteriorStyle.DenBlueCave or InteriorStyle.DenYellowCave)
                        // A cave's rock mottled in blocks of four, so no texel stands alone
                        col = Hash(x / 4, y / 4, 671) % 5 == 0 ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else if (style == InteriorStyle.DenTree)
                        // Inner bark in upright streaks two texels wide every twelve
                        col = x % 12 is 0 or 1 ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else if (style == InteriorStyle.DenShrub)
                        // Leaves in blocks of four
                        col = Hash(x / 4, y / 4, 672) % 4 == 0 ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else if (style == InteriorStyle.Tent)
                        // Canvas in upright stripes sixteen texels wide, the paper's cream and the motif's red
                        col = y == crown ? PixelCanvas.Shadow(x / 16 % 2 == 0 ? motif : paper, 0.14f) : x / 16 % 2 == 0 ? motif : paper;
                    else if (hall == HallStyle.StoreBrass)
                        // Goldenrod's brick: courses seven texels high, bricks sixteen long laid half along by turns, a mortar line between
                        col = (y - crown) % 7 == 6 || (x + (y - crown) / 7 % 2 * 8) % 16 == 15 ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : (y - crown) % 7 == 5 ? PixelCanvas.Shadow(paper, 0.1f) : paper;
                    else if (hall == HallStyle.StoreWool)
                        // Motostoke's cloth: a windowpane check, a line every sixteen across and fourteen down
                        col = x % 16 is 0 or 1 || my == 0 && y > crown ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else if (hall == HallStyle.StoreSea)
                        // Lilycove's waves: a crest of four texels and its fall on the wallpaper's own grid
                        col = (my == 7 && mx >= 3 && mx <= 6) || (my == 6 && mx >= 6 && mx <= 9) || (my == 7 && mx is 10) ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else if (style == InteriorStyle.Aerie)
                        // Clouds: a puff six texels wide and three high, on the wallpaper's own grid
                        col = (mx >= 5 && mx <= 10 && my == 7) || (mx >= 6 && mx <= 9 && my == 6) ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                    else
                        col = (mx is 7 or 8) && (my is 6 or 7) ? motif : y == crown ? PixelCanvas.Shadow(paper, 0.14f) : paper;
                }
                else if (y < panels) col = y == rail ? trim.Light : y == panels - 1 ? trim.Dark : trim.Base;
                else if (y < skirt)
                {
                    // Wainscot: a sunken panel in every 16 texels, between a joint and its light edge
                    int px = x % 16, py = y - panels;
                    col = px == 15 ? wainscot.Dark : px == 0 ? wainscot.Light
                        : py == 0 ? PixelCanvas.Shadow(wainscot.Base, 0.18f)
                        : px >= 3 && px <= 12 && py >= 3 && py <= 18
                            ? (px == 3 || py == 3 ? wainscot.Dark : px == 12 || py == 18 ? wainscot.Light : wainscot.Base)
                            : wainscot.Base;
                }
                else col = y == skirt ? skirting.Light : ry == h - 1 ? skirting.Dark : skirting.Base;
                c.SetRaw(x, ry, col);
            }
    }

    /// <summary>
    /// The top of a tile of a room's inner wall cut to the wainscot (style guide, "Rooms"): a cap of the wainscot's
    /// own colour in shade, with a rail of the room's trim two texels wide only along the sides that look onto the
    /// floor, so a wall of many tiles reads as one ledge. The frame's dark top inside the room read as navy furniture.
    /// </summary>
    public static void PaintInnerWallTop(PixelCanvas c, InteriorStyle style, PokemonType? theme, HallStyle? hall,
        bool north, bool south, bool west, bool east, HouseLook? house = null)
    {
        var (_, _, wainscot, trim, _) = WallColours(style, theme, hall, house);
        PaintCap(c, PixelCanvas.Shadow(wainscot.Base, 0.2f), trim, north, south, west, east);
    }

    /// <summary>
    /// The top of a block of wall that reaches the back wall (<see cref="MapScene.BackWallJog"/>; style guide,
    /// "Rooms"): the wall's paper cut through, in shade by a third, with the trim's rail along the sides that look
    /// onto the floor.
    /// </summary>
    public static void PaintJogTop(PixelCanvas c, InteriorStyle style, PokemonType? theme, HallStyle? hall,
        bool south, bool west, bool east, HouseLook? house = null)
    {
        var (paper, _, _, trim, _) = WallColours(style, theme, hall, house);
        PaintCap(c, PixelCanvas.Shadow(paper, 0.33f), trim, false, south, west, east);
    }

    /// <summary>A cap in one colour with a rail two texels wide along the sides given: the trim's light outermost, its base inside.</summary>
    private static void PaintCap(PixelCanvas c, Color fill, Tone trim, bool north, bool south, bool west, bool east)
    {
        int w = c.Width, h = c.Height;
        c.Rect(0, 0, w, h, fill);
        if (north) { c.HLine(0, 1, w, trim.Base); c.HLine(0, 0, w, trim.Light); }
        if (south) { c.HLine(0, h - 2, w, trim.Base); c.HLine(0, h - 1, w, trim.Light); }
        if (west) { c.VLine(1, 0, h, trim.Base); c.VLine(0, 0, h, trim.Light); }
        if (east) { c.VLine(w - 2, 0, h, trim.Base); c.VLine(w - 1, 0, h, trim.Light); }
    }

    /// <summary>A room's wall colours by its look: the paper, its motif, the wainscot, the trim (crown and chair rail) and the skirting.</summary>
    private static (Color Paper, Color Motif, Tone Wainscot, Tone Trim, Tone Skirting) WallColours(InteriorStyle style, PokemonType? theme, HallStyle? hall, HouseLook? house = null) =>
        house != null ? (house.Paper, house.Motif, house.Wainscot, house.Trim, house.Skirting) : style == InteriorStyle.Gym ? GymWall(theme, hall) : StoreArt.IsStore(hall) ? StoreArt.WallColours(hall!.Value) : style switch
        {
            InteriorStyle.PokemonCenter => (Rgb(250, 242, 240), Rgb(242, 214, 216), Tone.Of(232, 108, 116), Tone.Of(248, 248, 250), Tone.Of(150, 70, 84)),
            InteriorStyle.PokeMart => (Rgb(234, 242, 250), Rgb(214, 226, 242), Tone.Of(76, 128, 216), Tone.Of(248, 248, 250), Tone.Of(52, 84, 150)),
            InteriorStyle.Lab => (Rgb(238, 240, 244), Rgb(224, 228, 236), Tone.Of(150, 160, 186), Tone.Of(250, 250, 252), Tone.Of(96, 104, 128)),
            InteriorStyle.Museum => (Rgb(244, 236, 216), Rgb(230, 220, 196), Tone.Of(96, 84, 78), Tone.Of(250, 246, 232), Tone.Of(64, 56, 54)),
            InteriorStyle.GameHall => (Rgb(44, 48, 96), Rgb(226, 182, 80), Tone.Of(62, 70, 132), Tone.Of(226, 182, 80), Tone.Of(28, 30, 62)),
            // A covered street's shopfronts: cream stucco with a coral motif over a band of shop glass (plan 22, wave 48)
            InteriorStyle.Street => (Rgb(240, 230, 208), Rgb(226, 104, 92), Tone.Of(110, 168, 196), Tone.Of(226, 104, 92), Tone.Of(72, 86, 110)),
            // A wooden tower's paper screens in a lattice of timber over a wainscot of dark timber (plan 20, wave 77)
            InteriorStyle.Tower => (Rgb(236, 226, 200), Rgb(128, 86, 54), Tone.Of(110, 74, 48), Tone.Of(128, 86, 54), Tone.Of(70, 48, 34)),
            // The Violet Gym's sky with white clouds over a wainscot of timber
            InteriorStyle.Aerie => (Rgb(196, 222, 244), Rgb(246, 250, 255), Tone.Of(150, 108, 70), Tone.Of(240, 244, 250), Tone.Of(96, 68, 46)),
            // A Battle Tent's canvas: cream and red stripes, a rope-coloured rail over a hem of deep red canvas
            // A secret base's walls by its kind (plan 43 · LF7): a cave's rock, a hollow tree's inner bark, a den's leaves
            InteriorStyle.DenRedCave => (Rgb(176, 96, 78), Rgb(140, 72, 60), Tone.Of(150, 80, 64), Tone.Of(204, 130, 104), Tone.Of(100, 52, 44)),
            InteriorStyle.DenBrownCave => (Rgb(156, 116, 82), Rgb(122, 88, 60), Tone.Of(130, 96, 66), Tone.Of(190, 150, 108), Tone.Of(86, 62, 44)),
            InteriorStyle.DenBlueCave => (Rgb(106, 128, 168), Rgb(78, 98, 138), Tone.Of(84, 104, 144), Tone.Of(150, 172, 206), Tone.Of(54, 68, 100)),
            InteriorStyle.DenYellowCave => (Rgb(206, 178, 104), Rgb(170, 140, 74), Tone.Of(180, 150, 82), Tone.Of(232, 210, 140), Tone.Of(120, 96, 52)),
            InteriorStyle.DenTree => (Rgb(150, 104, 62), Rgb(118, 80, 48), Tone.Of(124, 86, 52), Tone.Of(186, 140, 92), Tone.Of(88, 60, 38)),
            InteriorStyle.DenShrub => (Rgb(98, 150, 74), Rgb(70, 118, 54), Tone.Of(84, 128, 62), Tone.Of(130, 180, 96), Tone.Of(56, 90, 44)),
            InteriorStyle.Tent => (Rgb(242, 228, 198), Rgb(200, 70, 60), Tone.Of(150, 50, 44), Tone.Of(214, 180, 120), Tone.Of(96, 64, 40)),
            // A sports ground's stands: pale concrete with a grey motif over a padded wall of deep green, a white rail
            InteriorStyle.Field or InteriorStyle.Court => (Rgb(214, 214, 206), Rgb(190, 192, 186), Tone.Of(46, 104, 70), Tone.Of(244, 244, 240), Tone.Of(32, 70, 50)),
            _ => (Rgb(246, 232, 200), Rgb(232, 212, 172), Tone.Of(178, 124, 82), Tone.Of(250, 244, 226), Tone.Of(120, 84, 58))
        };

    private static (Color Paper, Color Motif, Tone Wainscot, Tone Trim, Tone Skirting) GymWall(PokemonType? theme, HallStyle? hall) => hall switch
    {
        // The League's passages: navy with a motif and a rail of gold; the Champion's room: ivory and gold; the Hall of
        // Fame and its hallway: midnight with gold over deep violet
        HallStyle.League => (Rgb(58, 70, 112), Rgb(226, 190, 96), Tone.Of(84, 96, 138), Tone.Of(226, 190, 96), Tone.Of(38, 46, 76)),
        HallStyle.Champion => (Rgb(236, 230, 212), Rgb(222, 190, 104), Tone.Of(206, 178, 110), Tone.Of(250, 246, 232), Tone.Of(150, 120, 60)),
        HallStyle.HallOfFame => (Rgb(40, 44, 74), Rgb(214, 180, 92), Tone.Of(70, 60, 96), Tone.Of(214, 180, 92), Tone.Of(26, 26, 44)),
        not null when PalaceArt.IsPalace(hall) => PalaceArt.WallColours(hall.Value),
        _ => GymWall(theme)
    };

    private static (Color Paper, Color Motif, Tone Wainscot, Tone Trim, Tone Skirting) GymWall(PokemonType? theme) => theme switch
    {
        // The rooms of the Elite Four: leaf green over bark, clay over terracotta, deep red and brass over charcoal,
        // lilac over plum
        PokemonType.Bug => (Rgb(196, 222, 170), Rgb(170, 204, 146), Tone.Of(126, 98, 64), Tone.Of(244, 246, 226), Tone.Of(84, 64, 44)),
        PokemonType.Ground => (Rgb(222, 196, 150), Rgb(204, 174, 126), Tone.Of(170, 110, 70), Tone.Of(240, 226, 196), Tone.Of(110, 72, 48)),
        PokemonType.Fire => (Rgb(122, 50, 46), Rgb(226, 128, 60), Tone.Of(70, 58, 64), Tone.Of(226, 150, 70), Tone.Of(40, 32, 38)),
        PokemonType.Psychic => (Rgb(206, 186, 232), Rgb(236, 196, 238), Tone.Of(110, 76, 150), Tone.Of(246, 236, 250), Tone.Of(70, 48, 104)),
        // Eterna's greenhouse: pale green glass between white frames, over a wainscot of green-stained boards
        PokemonType.Grass => (Rgb(214, 238, 214), Rgb(190, 224, 192), Tone.Of(96, 156, 96), Tone.Of(250, 252, 248), Tone.Of(66, 112, 70)),
        PokemonType.Ghost => (Rgb(74, 58, 96), Rgb(96, 76, 124), Tone.Of(60, 44, 80), Tone.Of(148, 120, 176), Tone.Of(40, 30, 56)),
        PokemonType.Fighting => (Rgb(240, 226, 196), Rgb(224, 206, 170), Tone.Of(150, 98, 60), Tone.Of(196, 146, 96), Tone.Of(104, 66, 44)),
        PokemonType.Water => (Rgb(214, 234, 248), Rgb(188, 218, 242), Tone.Of(70, 130, 200), Tone.Of(248, 250, 254), Tone.Of(44, 88, 150)),
        PokemonType.Rock => (Rgb(196, 186, 170), Rgb(178, 168, 152), Tone.Of(132, 108, 86), Tone.Of(214, 206, 192), Tone.Of(94, 76, 62)),
        // Canalave's mine shaft: steel sheeting over a wainscot painted red
        PokemonType.Steel => (Rgb(164, 170, 182), Rgb(146, 152, 166), Tone.Of(176, 58, 50), Tone.Of(214, 220, 228), Tone.Of(90, 94, 106)),
        // Snowpoint's: frost white over a wainscot of glacier blue
        PokemonType.Ice => (Rgb(226, 236, 248), Rgb(204, 220, 242), Tone.Of(92, 142, 204), Tone.Of(244, 248, 254), Tone.Of(56, 92, 150)),
        // Sunyshore's: night blue with a motif and a rail of electric yellow, over a wainscot of steel
        PokemonType.Electric => (Rgb(54, 64, 104), Rgb(236, 206, 84), Tone.Of(118, 126, 148), Tone.Of(236, 206, 84), Tone.Of(40, 46, 70)),
        PokemonType.Poison => (Rgb(224, 208, 234), Rgb(204, 180, 220), Tone.Of(132, 86, 156), Tone.Of(246, 238, 250), Tone.Of(84, 52, 104)),
        PokemonType.Dragon => (Rgb(74, 88, 146), Rgb(214, 180, 96), Tone.Of(54, 62, 112), Tone.Of(214, 180, 96), Tone.Of(32, 36, 70)),
        PokemonType.Flying => (Rgb(206, 228, 246), Rgb(244, 250, 255), Tone.Of(126, 168, 214), Tone.Of(250, 252, 255), Tone.Of(80, 114, 164)),
        PokemonType.Fairy => (Rgb(252, 226, 238), Rgb(244, 192, 216), Tone.Of(226, 136, 176), Tone.Of(255, 250, 252), Tone.Of(162, 84, 124)),
        PokemonType.Dark => (Rgb(92, 88, 108), Rgb(116, 110, 134), Tone.Of(62, 58, 76), Tone.Of(196, 72, 82), Tone.Of(36, 34, 46)),
        _ => (Rgb(238, 240, 244), Rgb(224, 228, 236), Tone.Of(150, 160, 186), Tone.Of(250, 250, 252), Tone.Of(96, 104, 128))
    };

    /// <summary>The lighter of a Gym hall's two tiles.</summary>
    internal static Color HallTone(PokemonType? theme) => HallTiles(theme).A;

    /// <summary>What a Gym's court is lined in: its trim, or its wainscot where the trim is as light as the floor.</summary>
    internal static Color CourtLine(PokemonType? theme)
    {
        static float Light(Color c) => 0.3f * c.R + 0.59f * c.G + 0.11f * c.B;
        var (_, _, wainscot, trim, _) = GymWall(theme);
        return MathF.Abs(Light(trim.Base) - Light(HallTiles(theme).A)) > 34f ? trim.Base : wainscot.Base;
    }

    /// <summary>The dark top of a cut-away wall, with a paler line along its inner edge.</summary>
    public static void PaintWallTop(PixelCanvas c)
    {
        var cap = Tone.Of(62, 56, 74);
        c.Rect(0, 0, c.Width, c.Height, cap.Base);
        Pix.Border(c, 0, 0, c.Width, c.Height, cap.Light);
    }

    /// <summary>
    /// The dark top of a tile of a room's inner wall: the paler line only along the sides that look onto the floor,
    /// so a wall of many tiles reads as one.
    /// </summary>
    public static void PaintWallTop(PixelCanvas c, bool north, bool south, bool west, bool east)
    {
        var cap = Tone.Of(62, 56, 74);
        c.Rect(0, 0, c.Width, c.Height, cap.Base);
        if (north) c.HLine(0, 0, c.Width, cap.Light);
        if (south) c.HLine(0, c.Height - 1, c.Width, cap.Light);
        if (west) c.VLine(0, 0, c.Height, cap.Light);
        if (east) c.VLine(c.Width - 1, 0, c.Height, cap.Light);
    }

    // ------------------------------------------------------------------ shared lookups

    /// <summary>Tile type used for scenery outside the map: roads and water continue, everything else is forest.</summary>
    public static TileType? TypeAt(Map map, int x, int y)
    {
        if (map.InBounds(x, y)) return map.GetGroundTile(x, y);
        if (map.IsIndoors) return null;
        if (Beyond.GoesOn(map)) return Beyond.TypeAt(map, x, y);

        var edge = map.GetGroundTile(Math.Clamp(x, 0, map.Width - 1), Math.Clamp(y, 0, map.Height - 1));
        return edge switch
        {
            TileType.Path => TileType.Path,
            TileType.Water => TileType.Water,
            // Past its edge a cave is rock, as the open country is forest, and the Distortion World is nothing
            _ => map.IsCave ? TileType.CaveWall : map.IsVoid ? TileType.Void : TileType.Tree
        };
    }

    /// <summary>
    /// Whether water lies at a tile: open water, or the water a bridge's deck crosses, which runs on under the
    /// boards (the deck is drawn over it, and the river's shore is not broken by the bridge).
    /// </summary>
    public static bool IsWaterAt(Map map, int x, int y)
    {
        var type = TypeAt(map, x, y);
        return type == TileType.Water || (type is TileType.Planks or TileType.Walkway && map.InBounds(x, y) && (map.IsDeepWater(x, y) || type == TileType.Planks && GreatBridges.Of(map) != null && map.DeckAt(x, y) != null));
    }

    private static uint Hash(int x, int y, int salt)
    {
        unchecked
        {
            uint h = (uint)(x * 374761393 + y * 668265263 + salt * 1442695041);
            h = (h ^ (h >> 13)) * 1274126177u;
            return h ^ (h >> 16);
        }
    }

    public static float Rand01(int x, int y, int salt) => (Hash(x, y, salt) & 0xFFFF) / 65536f;
}
