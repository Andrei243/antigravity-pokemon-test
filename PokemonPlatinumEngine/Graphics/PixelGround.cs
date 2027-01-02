using System;
using System.Collections.Generic;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The HD-2D look's ground: deliberate pixel art at the field's 32 texels per tile, shown point-filtered. Every
/// detail is a placed cluster (tuft marks, pebbles, flowers, rounded path edges with a one-texel rim); light
/// and shade come in two or three flat steps instead of per-texel noise. Water is part of it: the bake also
/// produces a mask of the water's surface and how far each texel is from the shore, which the water shader
/// turns into depth bands, foam and wave marks.
/// </summary>
internal static class PixelGround
{
    private const int T = GroundBaker.ArtTile;

    private static readonly Color Grass = new(104, 190, 98, 255);
    private static readonly Color GrassLight = new(120, 200, 102, 255);
    private static readonly Color Tuft = new(70, 150, 82, 255);
    private static readonly Color TuftTip = new(160, 222, 122, 255);
    private static readonly Color Forest = new(58, 126, 82, 255);
    private static readonly Color TallGround = new(48, 124, 70, 255);
    private static readonly Color Path = new(222, 204, 160, 255);
    private static readonly Color PathLight = new(236, 222, 186, 255);
    private static readonly Color PathShade = new(214, 186, 132, 255);
    // Trodden patches of a path, one step darker than it (style guide, "Ground")
    private static readonly Color PathWorn = new(216, 196, 150, 255);
    private static readonly Color PathRim = new(166, 140, 104, 255);
    private static readonly Color[] RoadColours = { Path, PathWorn };
    private static readonly Color Stone = new(168, 160, 150, 255);
    private static readonly Color StoneLight = new(208, 202, 192, 255);
    private static readonly Color Sand = new(226, 209, 158, 255);
    private static readonly Color SandLight = new(236, 221, 176, 255);
    // Sand the water has wetted, along a beach (style guide, "Livelier land")
    private static readonly Color SandWet = new(198, 178, 132, 255);

    // Water: the bank that shows where land lies to the north, and the bed under the surface
    private static readonly Color BankTop = new(124, 116, 116, 255);
    private static readonly Color BankBase = new(88, 84, 98, 255);
    private static readonly Color SandBankTop = new(196, 178, 134, 255);
    private static readonly Color SandBankBase = new(150, 134, 108, 255);
    private static readonly Color WaterBed = new(58, 118, 190, 255);

    /// <summary>How many texels of bank show below a north shore.</summary>
    public const int BankDepth = 5;

    /// <summary>The mask's red channel is the shore distance in texels times this (so 63 texels and beyond read as 252).</summary>
    public const int MaskScale = 4;

    /// <summary>The radius, in texels, that a boulder standing in water keeps dry around its middle.</summary>
    public const int RockFootprint = 11;

    /// <summary>A ground other than lawn and path: flat base, lighter patches, a darker rim where it meets other ground.</summary>
    /// <param name="RimWidth">How many texels wide the rim is: one, but for the top of a cave's rock, whose lit edge is two.</param>
    private readonly record struct Kind(TileType Type, Color Base, Color Patch, Color Rim, Color Mark, int Salt, int RimWidth = 1);

    private static readonly Kind[] Kinds =
    {
        new(TileType.Sand, new(226, 209, 158, 255), new(236, 221, 176, 255), new(196, 177, 128, 255), new(204, 185, 132, 255), 71),
        new(TileType.Dirt, new(176, 136, 96, 255), new(194, 156, 112, 255), new(138, 102, 70, 255), new(146, 108, 74, 255), 72),
        new(TileType.Snow, new(186, 204, 232, 255), new(196, 212, 238, 255), new(150, 172, 214, 255), new(168, 188, 224, 255), 73),
        new(TileType.CaveFloor, new(112, 100, 104, 255), new(130, 118, 120, 255), new(74, 66, 80, 255), new(82, 72, 84, 255), 74),
        new(TileType.Rock, new(170, 161, 149, 255), new(186, 177, 163, 255), new(120, 111, 113, 255), new(110, 103, 108, 255), 75),
        new(TileType.Ice, new(150, 200, 236, 255), new(172, 214, 242, 255), new(112, 166, 216, 255), new(232, 246, 255, 255), 76),
        new(TileType.Marsh, new(124, 106, 86, 255), new(140, 122, 98, 255), new(90, 76, 66, 255), new(98, 112, 108, 255), 77),
        // The top of a cave's wall: the dark of rock nobody stands on, darker lit than the floor is in shade, with a lit
        // edge where it ends (style guide, "Caves")
        new(TileType.CaveWall, new(40, 35, 46, 255), new(46, 40, 52, 255), new(104, 94, 110, 255), new(30, 26, 36, 255), 78, RimWidth: 2),
        // The dark inside the mouth of a cave, seen from the open country
        new(TileType.CaveMouth, new(24, 20, 30, 255), new(30, 26, 38, 255), new(12, 10, 18, 255), new(18, 16, 26, 255), 79),
        // The dark under the trees where a forest is entered
        new(TileType.ForestMouth, new(34, 40, 30, 255), new(42, 50, 36, 255), new(20, 24, 18, 255), new(28, 34, 24, 255), 80),
        // A puddle: the sky dimmed by the mud under it, a rim of wet earth (style guide, "Puddles")
        new(TileType.Puddle, new(112, 142, 170, 255), new(138, 168, 194, 255), new(92, 80, 68, 255), new(196, 218, 232, 255), 81),
        // The sea floor's bed of weed, where the kelp stands: the seabed's sand darkened and greened by it (style
        // guide, "The sea floor"; plan 21 · H5). It goes before the Distortion World's stone, which stays the last
        new(TileType.Kelp, new(150, 156, 112, 255), new(166, 170, 124, 255), new(108, 120, 84, 255), new(92, 112, 76, 255), 83),
        // The grey-violet stone of the Distortion World's islands (style guide, "The Distortion World")
        new(TileType.DistortionGround, new(142, 142, 166, 255), new(151, 151, 175, 255), new(106, 104, 132, 255), new(66, 60, 90, 255), 82)
    };

    // Livelier land (style guide): moss on rock near what is green, standing water in a marsh
    private static readonly Color Moss = new(126, 158, 96, 255), MossLight = new(146, 178, 106, 255);
    private static readonly Color Pool = new(92, 116, 124, 255), PoolSky = new(122, 148, 158, 255), PoolRim = new(84, 72, 62, 255);

    // From the threshold of a cave's mouth, or of the way into a forest, inwards: each shade to so many texels in, then
    // the kind's own dark, so that it reads as a way in and not as a hole
    private static readonly (int To, Color Rock, Color Leaves)[] MouthSteps =
    {
        (5, new(92, 84, 86, 255), new(70, 102, 62, 255)), (11, new(62, 56, 64, 255), new(52, 78, 50, 255)), (18, new(40, 35, 44, 255), new(42, 56, 38, 255))
    };

    // A cave's floor and the top of its rock in the shades of what it is cut into (style guide, "Caves", "Kinds of cave")
    private static readonly Dictionary<CaveKind, Kind[]> CaveGrounds = Enum.GetValues<CaveKind>().ToDictionary(kind => kind, kind =>
    {
        var s = CaveKinds.StoneOf(kind);
        return Kinds.Select(k => k.Type switch
        {
            TileType.CaveFloor => k with { Base = s.Floor, Patch = s.Patch, Rim = s.Rim, Mark = s.Mark },
            TileType.CaveWall => k with { Base = s.Top, Patch = s.TopPatch, Rim = s.TopRim, Mark = s.TopMark },
            _ => k
        }).ToArray();
    });

    // The open country's rock and bare earth in a region's own stone and earth (style guide, "Livelier land", "A region's own land")
    private static readonly Dictionary<string, Kind[]> LandGrounds = Lands.All.ToDictionary(l => l.Key, l => Kinds.Select(k => k.Type switch
    {
        TileType.Rock => k with { Base = Lands.Stone(l, k.Base), Patch = Lands.Stone(l, k.Patch), Rim = Lands.Stone(l, k.Rim), Mark = Lands.Stone(l, k.Mark) },
        TileType.Dirt => k with { Base = l.Earth.Dirt, Patch = l.Earth.Light, Rim = l.Earth.Strata, Mark = l.Earth.Strata },
        _ => k
    }).ToArray());

    // The Distortion World's rock is its own basalt (style guide, "The Distortion World")
    private static readonly Kind[] VoidGrounds = Kinds.Select(k => k.Type == TileType.Rock
        ? k with { Base = new(72, 68, 96, 255), Patch = new(82, 78, 108, 255), Rim = new(140, 136, 176, 255), Mark = new(46, 42, 66, 255) } : k).ToArray();

    // Standing water on a cave's floor, the sky's light gone from it; and the glow in the cracks of a cave of fire
    private static readonly Color CavePool = new(70, 92, 120, 255), CavePoolLight = new(98, 124, 152, 255), Ember = new(255, 132, 48, 204), EmberEdge = new(150, 62, 44, 255);
    private static readonly Color RockMoss = new(52, 78, 52, 255), RockMossLight = new(70, 102, 60, 255), Rime = new(96, 124, 170, 255), RimeLight = new(132, 164, 208, 255), Ore = new(206, 152, 78, 255), GemLight = new(140, 164, 246, 255);

    // The ice of the Snowpoint Gym's floor, which is what lies under its snow and the hall's tiles (plan 01 · M9, part 2b)
    private static readonly Color IceBase = Kinds.First(k => k.Type == TileType.Ice).Base;

    // A slab set into an island of the Distortion World where a way somewhere is
    private static readonly Color Slab = new(176, 176, 200, 255);
    private static readonly Color SlabLight = new(204, 198, 218, 255);
    private static readonly Color SlabDark = new(118, 108, 138, 255);
    private static readonly Color SlabJoint = new(76, 68, 94, 255);
    private static readonly Color SlabMark = new(150, 250, 238, (int)ArtSheet.PublicLight);

    // Built ground, painted tile for tile with straight edges: paving, bridge decks, walkways and stairs
    private static readonly Color Paving = new(204, 206, 214, 255);
    private static readonly Color PavingAlt = new(194, 198, 208, 255);
    private static readonly Color PavingJoint = new(168, 172, 188, 255);
    private static readonly Color Kerb = new(150, 154, 172, 255);
    private static readonly Color KerbLight = new(226, 228, 234, 255);
    private static readonly Color Deck = new(176, 184, 196, 255);
    private static readonly Color DeckLight = new(206, 212, 222, 255);
    private static readonly Color DeckDark = new(124, 132, 150, 255);
    private static readonly Color Solar = new(52, 96, 170, 255);
    private static readonly Color SolarLine = new(110, 160, 224, 255);
    private static readonly Color SolarGlint = new(200, 228, 255, 255);
    private static readonly Color Plank = new(178, 134, 92, 255);
    private static readonly Color PlankLight = new(192, 150, 104, 255);
    private static readonly Color PlankPale = new(202, 162, 116, 255), PlankDeep = new(168, 123, 84, 255);
    private static readonly Color PlankGroove = new(126, 90, 62, 255);
    // How long a deck's boards are, in texels
    private const int PlankLength = 52;
    private static readonly Color PlankNail = new(96, 70, 52, 255);
    private static readonly Color PlankRail = new(104, 74, 54, 255);
    private static readonly Color Tread = new(184, 178, 170, 255);
    private static readonly Color TreadNose = new(214, 210, 204, 255);
    private static readonly Color TreadShade = new(122, 116, 124, 255);

    public static PixelCanvas Bake(Map map, int margin, IReadOnlyList<BuildingInfo> buildings) => Bake(map, margin, buildings, out _);

    /// <param name="waterMask">
    /// Null when the map has no water. Otherwise a canvas the size of the ground: alpha marks the water's surface,
    /// red is the distance to the shore in texels times <see cref="MaskScale"/>.
    /// </param>
    public static PixelCanvas Bake(Map map, int margin, IReadOnlyList<BuildingInfo> buildings, out PixelCanvas? waterMask) =>
        Bake(map, new TileWindow(-margin, -margin, map.Width + margin * 2, map.Height + margin * 2), pad: 0, worldSeeds: false, out waterMask);

    /// <summary>How many tiles round a chunk are baked with it and cut off again: the reach of the furthest thing that
    /// shapes a texel, which is the shore distance the water mask counts up to (63 texels).</summary>
    public const int ChunkPad = 2;

    /// <summary>
    /// Bakes the ground under a rectangle of a map's tiles. For a chunk of a streamed map, <paramref name="pad"/>
    /// tiles round it are baked too and cut off, and the noise and the scattered details are seeded by the map's
    /// own tile coordinates (<paramref name="worldSeeds"/>), so the chunk meets its neighbours without a seam.
    /// </summary>
    public static PixelCanvas Bake(Map map, TileWindow window, int pad, bool worldSeeds, out PixelCanvas? waterMask) =>
        Bake(map, window, pad, worldSeeds, null, out waterMask);

    /// <summary>
    /// The same, in a season's look (plan 22 · U3; style guide, "Seasons"): the lawn, its tufts and flowers, the forest
    /// floor and the tall grass's ground in the season's palette. No season, or spring, is the field's own, texel for texel.
    /// </summary>
    public static PixelCanvas Bake(Map map, TileWindow window, int pad, bool worldSeeds, Core.Season? season, out PixelCanvas? waterMask)
    {
        // The temple on Mt. Coronet's summit has a floor of its own, painted as one picture (style guide, "Spear Pillar")
        if (Summit.Of(map) is { } summit)
        {
            waterMask = null;
            return SummitFloor.Bake(map, summit, window, 0);
        }
        // Snow country is drawn as winter is (style guide, "Livelier land", "Snow country"); a chunk its edge goes through is
        // baked both ways, and each texel is of the one or the other
        if (season == null && worldSeeds && SnowCountry.In(map, window) is var lying && lying != SnowCountry.Share.None)
        {
            if (lying == SnowCountry.Share.All) return BakeIn(map, window, pad, worldSeeds, Core.Season.Winter, out waterMask);
            var open = BakeIn(map, window, pad, worldSeeds, null, out waterMask);
            var white = BakeIn(map, window, pad, worldSeeds, Core.Season.Winter, out _);
            System.Threading.Tasks.Parallel.For(0, open.Height, y =>
            {
                for (int x = 0; x < open.Width; x++)
                    if (!SameColor(open.Get(x, y), white.Get(x, y)) && SnowCountry.At(map, window.X + (x + 0.5f) / T, window.Y + (y + 0.5f) / T)) open.SetRaw(x, y, white.Get(x, y));
            });
            return open;
        }
        return BakeIn(map, window, pad, worldSeeds, season, out waterMask);
    }

    private static PixelCanvas BakeIn(Map map, TileWindow window, int pad, bool worldSeeds, Core.Season? season, out PixelCanvas? waterMask)
    {
        // A region's own land (style guide, "Livelier land", "A region's own land"): its green, its tracks, its earth and its stone
        var land = Lands.Of(map);
        var palette = Lands.GreenOf(map, season);
        var (Path, PathLight, PathWorn, PathRim) = land?.Path ?? (PixelGround.Path, PixelGround.PathLight, PixelGround.PathWorn, PixelGround.PathRim);
        var RoadColours = land == null ? PixelGround.RoadColours : new[] { Path, PathWorn };
        int tw = window.Width + pad * 2, th = window.Height + pad * 2;
        int w = tw * T, h = th * T;
        // The map tile under the canvas's first tile
        int originX = window.X - pad, originY = window.Y - pad;
        int seedX = worldSeeds ? originX : 0, seedY = worldSeeds ? originY : 0;
        // In a cave a ledge is a ridge of rock on the cave's floor, not of lawn. In the Distortion World the void is
        // never seen, so the islands' stone runs on into it, and their edges are where the undersides hang
        bool cave = map.IsCave, nothing = map.IsVoid;
        // What a natural cave is cut into gives its floor and its rock their shades
        CaveKind? hewn = cave && !map.IsIndoors && map.CaveLook == CaveLook.Rock ? CaveKinds.Of(map) : null;
        var Kinds = nothing ? VoidGrounds : hewn is { } hewnOf ? CaveGrounds[hewnOf] : land != null ? LandGrounds[land.Key] : PixelGround.Kinds;
        var CaveFloorBase = Kinds[KindOf(TileType.CaveFloor)].Base;
        bool damp = hewn is CaveKind.Sea or CaveKind.Moss, fiery = hewn == CaveKind.Fire;
        // A Gym floored with ice (the Snowpoint Gym's) has ice under everything, as a cave has its floor
        bool icy = map.Interior == InteriorStyle.Gym && map.ArenaType == Data.PokemonType.Ice;
        // And a hall floored with sand (Bertha's room of the League) has sand under everything: no lawn shows where the
        // rounded corners of its rock meet
        // and the sea floor has sand under everything (plan 21 · H5)
        bool dusty = (map.Interior == InteriorStyle.Gym && map.ArenaType == Data.PokemonType.Ground) || map.IsUnderwater;
        TileType? TypeAt(int tx, int ty)
        {
            var type = GroundBaker.TypeAt(map, tx + originX, ty + originY);
            if (nothing && type is TileType.Void or TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Tree or TileType.TreeTrunk or TileType.LedgeDown or TileType.LedgeLeft or TileType.LedgeRight) return TileType.DistortionGround;
            return cave && type is TileType.LedgeDown or TileType.LedgeLeft or TileType.LedgeRight ? TileType.CaveFloor : type;
        }
        bool IsBuilding(int tx, int ty) => MapStructures.IsBuildingTile(map, tx + originX, ty + originY);
        bool open = !cave && !nothing && !icy && !dusty && !map.IsIndoors;
        // How a region paves its towns: Kalos in fans of setts, Alola in split stone (style guide, "Livelier land", "Paving")
        var setts = open ? Setts.Of(Data.RegionDatabase.RegionOfMap(map.Name)?.Id) : Setts.Kind.None;
        // A building stands on the ground beside it (style guide, "Livelier land", "No lawn where there is none"): its walls
        // are set a little into its tiles, and lawn showed there as a green line along a house in a paved street
        TileType? FootOf(int tx, int ty)
        {
            foreach (var (dx, dy) in new[] { (-1, 0), (1, 0), (0, 1), (0, -1) })
            {
                if (IsBuilding(tx + dx, ty + dy)) continue;
                return TypeAt(tx + dx, ty + dy) is { } n && n is TileType.Path or TileType.Paving or TileType.Sand or TileType.Dirt or TileType.Snow or TileType.Rock ? n : null;
            }
            return null;
        }
        // Bare ground runs on under the paving or the stairs it meets, or its rounded corner would show lawn between the two:
        // but where lawn is near, since the corner is the lawn's there
        bool RunsUnder(int tx, int ty, Func<int, int, bool> bare)
        {
            if (!open || TypeAt(tx, ty) is not (TileType.Paving or TileType.Stairs)) return false;
            bool beside = false;
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    if (TypeAt(tx + dx, ty + dy) is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Tree or TileType.TreeTrunk) return false;
                    beside |= bare(tx + dx, ty + dy);
                }
            return beside;
        }
        bool IsPath(int tx, int ty)
        {
            var t = TypeAt(tx, ty);
            if (IsBuilding(tx, ty)) return open && FootOf(tx, ty) == TileType.Path;
            if (t is TileType.Path or TileType.Floor or TileType.PC) return true;
            if (t != TileType.Signpost) return false;
            int paths = 0;
            foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                if (TypeAt(tx + dx, ty + dy) == TileType.Path) paths++;
            return paths >= 2;
        }

        bool SoftShore(int tx, int ty)
        {
            float? level = null;
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    int x = tx + dx + originX, y = ty + dy + originY;
                    if (!map.InBounds(x, y) || IsBuilding(tx + dx, ty + dy) || map.DeckAt(x, y) != null || map.BehaviourAt(x, y) == TileBehavior.Waterfall) return false;
                    if (TypeAt(tx + dx, ty + dy) is not (TileType.Water or TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Sand or TileType.Dirt or TileType.Snow or TileType.Marsh or TileType.Path or TileType.Tree)) return false;
                    float at = Relief.At(map, x + 0.5f, y + 0.5f);
                    if (level is { } first && MathF.Abs(at - first) > 0.2f) return false;
                    level ??= at;
                }
            return true;
        }

        var path = Mask(tw, th, (x, y) => IsPath(x, y) || RunsUnder(x, y, IsPath), blur: 5);
        var water = Mask(tw, th, (x, y) => GroundBaker.IsWaterAt(map, x + originX, y + originY), blur: 8);
        var forest = nothing ? null : Mask(tw, th, (x, y) => TypeAt(x, y) is TileType.Tree or TileType.TreeTrunk, blur: 10);
        var tall = Mask(tw, th, (x, y) => TypeAt(x, y) == TileType.TallGrass, blur: 3);
        var walls = Mask(tw, th, IsBuilding, blur: 6);

        // A signpost stands on the ground of the tiles beside it: on rock among rock, on sand on a beach. (Two
        // neighbours of one kind decide, as for a path and for paving.)
        TileType? GroundAt(int tx, int ty)
        {
            var t = TypeAt(tx, ty);
            if (open && IsBuilding(tx, ty)) return FootOf(tx, ty) ?? t;
            if (t != TileType.Signpost) return t;
            TileType? n0 = TypeAt(tx + 1, ty), n1 = TypeAt(tx - 1, ty), n2 = TypeAt(tx, ty + 1), n3 = TypeAt(tx, ty - 1);
            foreach (var n in new[] { n0, n1, n2, n3 })
            {
                if (n is null or TileType.Signpost) continue;
                int same = (n0 == n ? 1 : 0) + (n1 == n ? 1 : 0) + (n2 == n ? 1 : 0) + (n3 == n ? 1 : 0);
                if (same >= 2) return n;
            }
            return t;
        }

        // Only the kinds this map uses get a mask
        var kindMasks = new float[]?[Kinds.Length];
        for (int k = 0; k < Kinds.Length; k++)
        {
            var type = Kinds[k].Type;
            bool used = false;
            for (int ty = 0; ty < th && !used; ty++)
                for (int tx = 0; tx < tw && !used; tx++)
                    used = TypeAt(tx, ty) == type;
            bool Bare(int x, int y) => GroundAt(x, y) == type;
            if (used) kindMasks[k] = Mask(tw, th, (x, y) => Bare(x, y) || type is TileType.Sand or TileType.Dirt or TileType.Snow or TileType.Rock && RunsUnder(x, y, Bare), blur: type == TileType.Puddle ? 10 : 5);
        }

        // The edges of the open country's ground wander (style guide, "Livelier land", "Crags and the edges of woods"): a path's, a
        // beach's, a patch of earth's or snow's, the tall grass's and a wood's, by a few texels either way
        if (open)
        {
            Wander(path, w, h, seedX, seedY, 871);
            // A shore wanders where soft ground meets the water at its level, never at the foot of a cliff, a wall or a jetty
            if (water != null)
                Wander(water, w, h, seedX, seedY, 879, Mask(tw, th, (x, y) => SoftShore(x, y), blur: 6));
            Wander(forest, w, h, seedX, seedY, 873);
            Wander(tall, w, h, seedX, seedY, 875);
            for (int k = 0; k < Kinds.Length; k++)
                if (Kinds[k].Type is TileType.Sand or TileType.Dirt or TileType.Snow or TileType.Marsh or TileType.Puddle) Wander(kindMasks[k], w, h, seedX, seedY, 877);
        }
        // Turf on the tops of rock nobody walks on
        // (and the snow that lies there in winter)
        var turf = open && kindMasks[KindOf(TileType.Rock)] != null
            ? Mask(tw, th, (x, y) => Crags.IsTop(map, x + originX, y + originY) && (palette.Snow ? Crags.Holds(map.AreaAt(x + originX, y + originY)) : Crags.Grows(map.AreaAt(x + originX, y + originY))), blur: palette.Snow ? 4 : 7) : null;

        // Moss grows on rock in the open, near what is green (style guide, "Livelier land"): not in a cave, nor where
        // snow lies or a place's air is ash, heat or frost
        bool rocky = kindMasks[KindOf(TileType.Rock)] != null;
        var green = open && rocky && !palette.Snow
            ? Mask(tw, th, (x, y) => TypeAt(x, y) is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Tree or TileType.TreeTrunk
                && map.AreaAt(x + originX, y + originY) is null or { Snowbound: false, Climate: AreaClimate.Temperate }, blur: 14) : null;
        var moss = new FbmRun(421);
        var pool = new FbmRun(423);
        // How many texels a tile of a mouth lies in from its threshold on each side, or a great many where that side is shut
        var mouths = open && (kindMasks[KindOf(TileType.CaveMouth)] ?? kindMasks[KindOf(TileType.ForestMouth)]) != null
            ? MouthDepths(map, tw, th, originX, originY, TypeAt) : null;

        var c = new PixelCanvas(w, h);
        bool Inside(float[] m, int x, int y) => x >= 0 && y >= 0 && x < w && y < h && m[y * w + x] >= 0.5f;
        bool Edge(float[] m, int x, int y) => !Inside(m, x - 1, y) || !Inside(m, x + 1, y) || !Inside(m, x, y - 1) || !Inside(m, x, y + 1);
        // (a rim two texels wide: the texels a step further in as well, and those at a corner)
        bool Edge2(float[] m, int x, int y) => Edge(m, x, y) || !Inside(m, x - 2, y) || !Inside(m, x + 2, y) || !Inside(m, x, y - 2) || !Inside(m, x, y + 2)
            || !Inside(m, x - 1, y - 1) || !Inside(m, x + 1, y - 1) || !Inside(m, x - 1, y + 1) || !Inside(m, x + 1, y + 1);
        // (A mask is null where none of its tiles is in the window: most chunks have no water, or no tall grass, or no building)

        // The noise of the lawn and of each kind of ground, each keeping the cell it is in from texel to texel
        var lawn = new FbmRun(11);
        // The lawn's deeper patches and a path's worn ones, each a noise of its own (style guide, "Ground")
        var lawnDeep = new FbmRun(91);
        var worn = new FbmRun(93);
        var grassDeep = PixelCanvas.Mix(palette.Grass, palette.Forest, 0.3f);
        var patches = new FbmRun[Kinds.Length];
        for (int k = 0; k < Kinds.Length; k++) patches[k] = new FbmRun(Kinds[k].Salt);

        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int i = y * w + x;
                float gx = x / (float)T + seedX, gy = y / (float)T + seedY;

                // Lawn: flat base with clean-edged lighter patches (in the Distortion World, its stone; in a cave, its
                // floor, which shows where the rounded corners of the rock and of a way out leave a gap between them)
                var col = nothing ? Kinds[^1].Base : cave ? CaveFloorBase : icy ? IceBase : dusty ? Sand
                    : lawn.At(gx / 3.5f, gy / 3.5f) > 0.6f ? palette.GrassLight : lawnDeep.At(gx / 4.5f, gy / 4.5f) > 0.64f ? grassDeep : palette.Grass;
                if (forest != null && forest[i] >= 0.5f) col = palette.Forest;
                if (tall != null && tall[i] >= 0.5f) col = open && lawn.At(gx / 3.5f, gy / 3.5f) > 0.54f ? PixelCanvas.Mix(palette.TallGround, palette.Grass, 0.3f) : palette.TallGround;

                // Stepped contact shade along walls
                float wall = walls != null ? walls[i] : 0f;
                if (wall > 0.02f && wall < 0.5f) col = PixelCanvas.Mix(col, new Color(30, 70, 50, 255), wall > 0.2f ? 0.28f : 0.14f);

                // Two bare grounds that meet and have both wandered off from one another leave no lawn between them: the one
                // there is more of goes on to the other (-1 the path, -2 no such gap)
                int gap = -2;
                if (open)
                {
                    float most = path != null ? path[i] : 0f, all = most;
                    int lead = -1;
                    for (int k = 0; k < Kinds.Length; k++)
                        if (kindMasks[k] is { } m && m[i] > 0f) { all += m[i]; if (m[i] > most) (most, lead) = (m[i], k); }
                    // (and a beach runs on to the water that has drawn back from it)
                    if (water != null) all += water[i];
                    if (most is > 0.05f and < 0.5f && all > 0.5f && all - most > 0.08f) gap = lead;
                }

                bool sandy = false;
                for (int k = 0; k < Kinds.Length; k++)
                {
                    var mask = kindMasks[k];
                    if (mask == null) continue;
                    if (Kinds[k].Type == TileType.Sand && mask[i] > 0.25f) sandy = true;
                    if (gap == k) { col = Kinds[k].Base; continue; }
                    if (mask[i] < 0.5f) continue;
                    // (sand has no rim against a path either)
                    bool rim = (Kinds[k].RimWidth > 1 ? Edge2(mask, x, y) : Edge(mask, x, y)) && !(open && Kinds[k].Type == TileType.Sand && path != null && path[i] > 0.25f);
                    col = rim ? Kinds[k].Rim
                        : patches[k].At(gx / 3f, gy / 3f) > 0.58f ? Kinds[k].Patch : Kinds[k].Base;
                    if (rim) continue;
                    // (the Distortion World's stone is broken into plates and its rock into the heads of columns)
                    if (nothing && Kinds[k].Type == TileType.Rock) { col = Distortion.Top(x + seedX * T, y + seedY * T); continue; }
                    if (nothing && Kinds[k].Type == TileType.DistortionGround) { col = Distortion.Floor(x + seedX * T, y + seedY * T); continue; }
                    if (Kinds[k].Type == TileType.Rock && turf != null && turf[i] > 0.55f)
                    {
                        float lies = pool.At(gx / 2.6f, gy / 2.6f) + (SoftCanvas.Noise(gx * 2.6f, gy * 2.6f, 881) - 0.5f) * 0.18f
                            + (GroundBaker.Rand01((x + seedX * T) / 2, (y + seedY * T) / 2, 883) - 0.5f) * 0.022f - (1f - MathF.Min(1f, turf[i])) * 0.5f;
                        if (palette.Snow)
                        {
                            lies += 0.21f;
                            if (lies > 0.57f) col = lies < 0.585f ? SnowCountry.Edge : lies < 0.606f ? SnowCountry.Shade : lawn.At(gx / 3.5f, gy / 3.5f) > 0.56f ? SnowCountry.Lit : SnowCountry.Lies;
                        }
                        else if (lies > 0.57f) col = lies > 0.7f ? palette.GrassLight : lies > 0.592f ? PixelCanvas.Mix(palette.Grass, palette.Forest, 0.18f) : PixelCanvas.Mix(palette.Forest, col, 0.4f);
                    }
                    if (Kinds[k].Type == TileType.Rock && green != null && green[i] > 0.02f)
                    {
                        float grown = moss.At(gx / 1.8f, gy / 1.8f) + 0.3f * MathF.Min(1f, green[i] * 2f);
                        if (grown > 0.8f) col = MossLight;
                        else if (grown > 0.72f) col = Moss;
                    }
                    else if (Kinds[k].Type == TileType.Marsh && open && mask[i] > 0.9f)
                    {
                        float soaked = pool.At(gx / 2.1f, gy / 2.1f);
                        if (soaked > 0.6f) col = soaked > 0.7f ? PoolSky : soaked > 0.625f ? Pool : PoolRim;
                    }
                    else if (hewn is { } within && Kinds[k].Type == TileType.CaveWall && mask[i] > 0.9f)
                    {
                        // What grows or shines on the dark of the rock: moss, rime, veins of fire, gems and ore two texels across
                        // (what grows has a ragged edge: each two texels of it a little sooner or later than its neighbours)
                        int ax = x + seedX * T, ay = y + seedY * T;
                        float lies = pool.At(gx / 2.1f, gy / 2.1f);
                        if (within is CaveKind.Moss or CaveKind.Ice) lies += (GroundBaker.Rand01(ax / 2, ay / 2, 689) - 0.5f) * 0.07f + (SoftCanvas.Noise(gx * 2.6f, gy * 2.6f, 691) - 0.5f) * 0.16f;
                        if (within == CaveKind.Moss) { if (lies > 0.6f) col = lies > 0.7f ? RockMossLight : lies > 0.62f ? RockMoss : Kinds[k].Mark; }
                        else if (within == CaveKind.Ice) { if (lies > 0.6f) col = lies > 0.7f ? RimeLight : Rime; }
                        else if (fiery)
                        {
                            // Veins that open and close along their way, dark for long stretches between
                            float vein = MathF.Abs(lies - 0.5f), open1 = (moss.At(gx / 3.4f, gy / 3.4f) - 0.5f) * 0.09f;
                            if (vein < MathF.Min(0.006f, open1)) col = Ember; else if (vein < MathF.Min(0.016f, open1 * 2.2f)) col = EmberEdge;
                        }
                        else if (within is CaveKind.Crystal or CaveKind.Earth && GroundBaker.Rand01(ax / 2, ay / 2, 687) < (lies - 0.52f) * 0.14f)
                            col = within == CaveKind.Earth ? Ore : GemLight;
                    }
                    else if ((damp || fiery) && Kinds[k].Type == TileType.CaveFloor && mask[i] > 0.85f)
                    {
                        float soaked = pool.At(gx / 2.1f, gy / 2.1f);
                        if (damp && soaked > 0.64f) col = soaked > 0.72f ? CavePoolLight : soaked > 0.655f ? CavePool : Kinds[k].Rim;
                        // The cracks of a cave of fire glow from beneath: a line where the noise is at its middle, broken along its way
                        if (fiery && moss.At(gx / 2.6f, gy / 2.6f) > 0.46f)
                        {
                            float vein = MathF.Abs(soaked - 0.5f);
                            if (vein < 0.006f) col = Ember; else if (vein < 0.018f) col = EmberEdge;
                        }
                    }
                    else if (mouths != null && Kinds[k].Type is TileType.CaveMouth or TileType.ForestMouth)
                    {
                        int depth = MouthDepth(mouths, tw, x, y);
                        foreach (var (to, stone, leaves) in MouthSteps)
                            if (depth < to) { col = Kinds[k].Type == TileType.CaveMouth ? stone : leaves; break; }
                    }
                }

                if (gap == -1) col = Path;
                else if (path != null && path[i] >= 0.5f)
                {
                    // Rounded path with a one-texel rim, a light inner line on the lit (north/west) side and flat shade patches
                    col = worn.At(gx / 2.6f, gy / 2.6f) > 0.62f ? PathWorn : Path;
                    bool inner = !Inside(path, x - 2, y) || !Inside(path, x, y - 2);
                    // (no rim where it runs out into a beach: a line across the sand)
                    if (sandy && open) { }
                    else if (Edge(path, x, y)) col = PathRim;
                    else if (inner) col = PathLight;
                }

                // A band of stones (or sand, on beaches and past the map's edge) around water
                float wm = water != null ? water[i] : 0f;
                if (wm > 0.3f && wm < 0.5f)
                {
                    bool inMap = map.InBounds(x / T + originX, y / T + originY);
                    col = inMap && !sandy ? Stone : open ? SandWet : Sand;
                }
                else if (sandy && open && wm > 0.05f && wm <= 0.3f && SameColor(col, Sand) | SameColor(col, SandLight)) col = SandWet;
                c.SetRaw(x, y, col);
            }

        // Placed details
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                var t = TypeAt(tx, ty);
                int ox = tx * T, oy = ty * T;
                // What is scattered on a tile is chosen by the tile's seed, not by where it lies on this canvas
                int sx = tx + seedX, sy = ty + seedY;
                if (IsPath(tx, ty)) Pebbles(c, path!, w, ox, oy, sx, sy);
                else if (t == TileType.FlowerGrass) Flowers(c, palette, ox, oy, sx, sy);
                else if (t is TileType.Grass or TileType.Tree or TileType.TreeTrunk or TileType.LedgeDown or TileType.LedgeLeft or TileType.LedgeRight
                    && !IsBuilding(tx, ty)) Tufts(c, palette, path, water, w, ox, oy, sx, sy, flowers: t == TileType.Grass);
                else
                {
                    for (int k = 0; k < Kinds.Length; k++)
                        if (t == Kinds[k].Type && kindMasks[k] is { } marks) KindMarks(c, Kinds[k], marks, w, ox, oy, sx, sy);
                }
                ShoreStones(c, water, w, ox, oy, sx, sy);
            }

        // A region's pebbles and the stones round its water are of its own stone (every one of them, whatever is baked beside
        // it: asked only near water, a pebble at the reach of a pond was grey in one chunk and tan in the next)
        if (land != null)
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    var old = c.Get(x, y);
                    if (SameColor(old, Stone) || SameColor(old, StoneLight)) c.SetRaw(x, y, Lands.Stone(land, old));
                }

        // Round a cave's water the stones are the cave's own
        if (hewn is { } round && water != null)
        {
            var s = CaveKinds.StoneOf(round);
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    if (water[y * w + x] <= 0f) continue;
                    var old = c.Get(x, y);
                    if (SameColor(old, Stone)) c.SetRaw(x, y, s.Patch);
                    else if (SameColor(old, StoneLight)) c.SetRaw(x, y, s.FaceLit);
                }
        }

        // (Without water there is only the canvas's own outermost texel to paint, which a chunk's border cuts off)
        waterMask = water != null || pad == 0 ? PaintWater(c, map, originX, originY, water ?? new float[w * h], w, h) : null;

        // The Distortion World's islands end raggedly over the nothing they hang in, and where a sea lies under them in the
        // same pale line, with no stones of this world's shores along it
        if (nothing && water != null)
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    float shore = water[y * w + x];
                    if (shore > 0.3f && GroundBaker.TypeAt(map, x / T + originX, y / T + originY) is not (TileType.Water or TileType.Void))
                        c.SetRaw(x, y, shore >= 0.5f ? new Color(0, 0, 0, 0) : shore > 0.42f ? Distortion.Brink : Distortion.BrinkTop);
                }
        if (nothing)
            for (int ty = 0; ty < th; ty++)
                for (int tx = 0; tx < tw; tx++)
                {
                    bool Hollow(int dx, int dy) => GroundBaker.TypeAt(map, tx + originX + dx, ty + originY + dy) == TileType.Void;
                    if (!Hollow(0, 0)) Distortion.Fray(c, tx * T, ty * T, tx + originX, ty + originY, GroundBaker.TypeAt(map, tx + originX, ty + originY) == TileType.Rock, Hollow);
                }

        // Decks and stairs are built things: whole tiles with straight edges, laid over whatever the masks rounded
        bool great = GreatBridges.Of(map) != null;
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                var t = TypeAt(tx, ty);
                if (t == TileType.Planks && great)
                {
                    // Unova's great bridges carry a road (style guide, "Great bridges")
                    GreatBridges.PaintDeck(c, tx * T, ty * T, map, tx + originX, ty + originY);
                }
                else if (t == TileType.Planks)
                {
                    bool Deck(int dx, int dy) => TypeAt(tx + dx, ty + dy) == TileType.Planks;
                    // A deck runs the way it is longer through this tile; its boards lie across that
                    int Run(int dx, int dy)
                    {
                        int n = 0;
                        while (n < 64 && TypeAt(tx + dx * (n + 1), ty + dy * (n + 1)) == TileType.Planks) n++;
                        return n;
                    }
                    bool runsEastWest = Run(-1, 0) + Run(1, 0) > Run(0, -1) + Run(0, 1);
                    PaintPlanks(c, tx * T, ty * T, tx + seedX, ty + seedY, runsEastWest, Deck(-1, 0), Deck(1, 0), Deck(0, -1), Deck(0, 1));
                }
                else if (t == TileType.Stairs)
                {
                    bool Flight(int dx, int dy) => TypeAt(tx + dx, ty + dy) == TileType.Stairs;
                    var (slopeX, slopeZ) = map.SlopeAt(tx + originX, ty + originY);
                    PaintStairs(c, tx * T, ty * T, slopeX, slopeZ, Flight(-1, 0), Flight(1, 0), Flight(0, -1), Flight(0, 1));
                    // (cut from the region's own stone)
                    if (land != null) for (int y = ty * T; y < ty * T + T; y++) for (int x = tx * T; x < tx * T + T; x++) c.SetRaw(x, y, Lands.Stone(land, c.Get(x, y)));
                }
                else if (t == TileType.DistortionSlab)
                {
                    PaintSlab(c, tx * T, ty * T);
                }
                else if (t == TileType.Walkway)
                {
                    bool Deck(int dx, int dy) => TypeAt(tx + dx, ty + dy) is TileType.Walkway or TileType.Planks or TileType.Stairs or TileType.Paving;
                    PaintWalkway(c, tx * T, ty * T, Deck(-1, 0), Deck(1, 0), Deck(0, -1), Deck(0, 1));
                }
                else
                {
                    // Paving runs on under what stands in it (a signpost, a building's foot) and ends in a kerb
                    // against any other ground
                    bool Paved(int dx, int dy)
                    {
                        var n = TypeAt(tx + dx, ty + dy);
                        return n is null or TileType.Paving or TileType.Stairs or TileType.Planks or TileType.Walkway or TileType.Signpost || IsBuilding(tx + dx, ty + dy)
                            // (nor has it one along rock whose edge is broken, into which it runs on: a kerb there stood off the rock's foot)
                            || worldSeeds && n is TileType.Rock or TileType.Snow or TileType.CaveWall && Ridges.Broken(map, tx + dx + originX, ty + dy + originY);
                    }
                    bool paving = t == TileType.Paving || open && IsBuilding(tx, ty) && FootOf(tx, ty) == TileType.Paving;
                    if (t == TileType.Signpost)
                    {
                        int beside = 0;
                        foreach (var (dx, dy) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
                            if (TypeAt(tx + dx, ty + dy) == TileType.Paving) beside++;
                        paving = beside >= 2;
                    }
                    if (paving) PaintPaving(c, tx * T, ty * T, tx + seedX, ty + seedY, Paved(-1, 0), Paved(1, 0), Paved(0, -1), Paved(0, 1),
                        open ? PavingLook.Of(map.AreaAt(tx + originX, ty + originY)?.Key, setts) : null);
                }
            }
        // Where rock is broken along its edges the ground beside it goes on, and each terrace is a step lighter
        bool ridges = worldSeeds && Ridges.On(map);
        if (ridges && open) PaintRidges(c, map, originX, originY, tw, th, palette, Kinds, null, null, land);
        // Where the ground drops away its brink catches the light, and the ground at the foot of a face lies in its shade
        if (open && map.HasRelief) PaintBrinks(c, map, originX, originY, tw, th, land, palette);
        // What is laid into the towns' squares and before their doors, and the wind's ripples over sand and snow
        if (open && worldSeeds)
        {
            Roads.Paint(c, map, originX, originY, tw, th, palette, RoadColours);
            TownGround.Paint(c, map, originX, originY, tw, th);
        }
        // A cave that is a building is built, tile for tile with straight edges, as decks and paving are (plan 20, wave 77;
        // style guide, "Caves that are built"): its floor, its sound floor and the top of its rock in its own look
        if (cave && map.CaveLook != CaveLook.Rock)
            for (int ty = 0; ty < th; ty++)
                for (int tx = 0; tx < tw; tx++)
                    if (GroundAt(tx, ty) is TileType built && built is TileType.CaveFloor or TileType.Paving or TileType.CaveWall)
                        BuiltArt.PaintGround(c, tx * T, ty * T, tx + originX, ty + originY, map.CaveLook, built);
        // The floors of ruins are flagstones and a timber tower's are boards, tile for tile (style guide, "Caves", "Kinds of cave")
        // and what the original lays in tiles in any other is flagged in the cave's own stone
        if (hewn is { } floors)
            for (int ty = 0; ty < th; ty++)
                for (int tx = 0; tx < tw; tx++)
                    if (GroundAt(tx, ty) is TileType laid && (laid == TileType.Paving || laid == TileType.CaveFloor && floors is CaveKind.Ruin or CaveKind.Timber))
                    {
                        if (floors is not (CaveKind.Ruin or CaveKind.Timber)) BuiltArt.PaintFlags(c, tx * T, ty * T, tx + originX, ty + originY, CaveKinds.StoneOf(floors));
                        else if (hewn == CaveKind.Ruin) BuiltArt.PaintGround(c, tx * T, ty * T, tx + originX, ty + originY, CaveLook.Ruins, laid);
                        else BuiltArt.PaintBoards(c, tx * T, ty * T, tx + originX, ty + originY, laid == TileType.Paving);
                    }
        // (a cave's rock is broken once its floors are laid, so that they too run on into it)
        if (ridges && !open) PaintRidges(c, map, originX, originY, tw, th, palette, Kinds, Kinds[KindOf(TileType.CaveWall)].Rim, Kinds[KindOf(TileType.CaveFloor)].Rim);
        // A GBA spin's arrows and stops, painted on the floor (plan 19 · K7; style guide, "Rooms", "Spin arrows")
        if (map.HasSpinStops)
            for (int ty = 0; ty < th; ty++)
                for (int tx = 0; tx < tw; tx++)
                {
                    int mx = tx + originX, my = ty + originY;
                    if (map.InBounds(mx, my)) SpinMark(c, tx * T, ty * T, map.BehaviourAt(mx, my));
                }
        if (pad == 0) return c;

        // Only the window is kept; a chunk whose only water was in the border has none
        int cut = pad * T, keepW = window.Width * T, keepH = window.Height * T;
        var kept = waterMask?.Crop(cut, cut, keepW, keepH);
        bool wet = false;
        if (kept != null)
            for (int y = 0; y < keepH && !wet; y++)
                for (int x = 0; x < keepW && !wet; x++)
                    wet = kept.Get(x, y).A > 0;
        waterMask = wet ? kept : null;
        return c.Crop(cut, cut, keepW, keepH);
    }

    // ------------------------------------------------------------------ the Distortion World

    /// <summary>
    /// A slab set into one of the Distortion World's islands where a way somewhere is (style guide, "The Distortion
    /// World"): a square of pale stone a texel inside a dark joint, lit along its top and left and shaded along its
    /// bottom and right, with a mark like a four-pointed star in its middle.
    /// </summary>
    internal static void PaintSlab(PixelCanvas c, int ox, int oy)
    {
        c.Rect(ox, oy, T, T, SlabJoint);
        c.Rect(ox + 2, oy + 2, T - 4, T - 4, Slab);
        c.HLine(ox + 2, oy + 2, T - 4, SlabLight);
        c.VLine(ox + 2, oy + 2, T - 4, SlabLight);
        c.Rect(ox + 2, oy + T - 4, T - 4, 2, SlabDark);
        c.Rect(ox + T - 4, oy + 2, 2, T - 4, SlabDark);
        int mx = ox + T / 2, my = oy + T / 2;
        for (int i = -7; i <= 7; i++)
        {
            int width = Math.Max(1, (7 - Math.Abs(i)) / 3);
            for (int k = -width; k < width; k++) { c.SetRaw(mx + k, my + i, SlabMark); c.SetRaw(mx + i, my + k, SlabMark); }
        }
        c.Rect(mx - 1, my - 1, 2, 2, SlabDark);
    }

    // ------------------------------------------------------------------ paving and walkways

    /// <summary>
    /// One tile of a city's paving: four slabs with a joint along each one's east and south edge, one slab in
    /// four a shade darker (chosen by the slab's place in the world), and a kerb along every side where the
    /// paving ends (<paramref name="west"/> and the rest say where it goes on).
    /// </summary>
    /// <param name="look">How the place's paving is laid out (style guide, "Livelier land"); null is plain slabs, a room's.</param>
    internal static void PaintPaving(PixelCanvas c, int ox, int oy, int seedX, int seedY, bool west, bool east, bool north, bool south, PavingLook? look = null)
    {
        if (look is { Ancient: true }) PaintAncient(c, ox, oy, seedX, seedY);
        else if (look is { Laid: not Setts.Kind.None }) Setts.Paint(c, ox, oy, seedX, seedY, look.Laid, look.Course);
        else PaintSlabs(c, ox, oy, seedX, seedY, look);

        if (!north) { c.Rect(ox, oy, T, 2, Kerb); c.HLine(ox, oy + 2, T, KerbLight); }
        if (!south) { c.Rect(ox, oy + T - 2, T, 2, Kerb); c.HLine(ox, oy + T - 3, T, KerbLight); }
        if (!west) { c.Rect(ox, oy, 2, T, Kerb); c.VLine(ox + 2, oy, T, KerbLight); }
        if (!east) { c.Rect(ox + T - 2, oy, 2, T, Kerb); c.VLine(ox + T - 3, oy, T, KerbLight); }
    }

    /// <summary>
    /// How a place's paving is laid out (style guide, "Livelier land"): the stone of its courses, one of six muted tones by
    /// the area's key, or the ancient floor of Spear Pillar and the Hall of Origin.
    /// </summary>
    internal sealed record PavingLook(Color Course, bool Ancient = false, Setts.Kind Laid = Setts.Kind.None)
    {
        /// <summary>Every so many tiles a course runs each way.</summary>
        public const int Every = 6;

        private static readonly PavingLook[] Courses =
        {
            new(new Color(204, 194, 176, 255)), new(new Color(180, 188, 204, 255)), new(new Color(206, 190, 184, 255)),
            new(new Color(188, 200, 188, 255)), new(new Color(204, 192, 200, 255)), new(new Color(180, 198, 206, 255))
        };

        private static readonly PavingLook Old = new(new Color(170, 160, 164, 255), Ancient: true);

        public static PavingLook Of(string? area, Setts.Kind laid) => laid == Setts.Kind.None ? Of(area) : Of(area) with { Laid = laid };

        public static PavingLook Of(string? area)
        {
            if (string.IsNullOrEmpty(area)) return Courses[1];
            if (area.StartsWith("spear_pillar", StringComparison.OrdinalIgnoreCase) || area.Equals("hall_of_origin", StringComparison.OrdinalIgnoreCase)) return Old;
            // (a hash of its letters that is the same from run to run)
            uint h = 2166136261;
            foreach (char letter in area) h = (h ^ letter) * 16777619;
            return Courses[(h >> 8) % (uint)Courses.Length];
        }
    }

    private static int Mod(int a, int n) => ((a % n) + n) % n;

    private static void PaintSlabs(PixelCanvas c, int ox, int oy, int seedX, int seedY, PavingLook? look)
    {
        const int slab = 16, each = T / slab;
        for (int j = 0; j < each; j++)
            for (int i = 0; i < each; i++)
            {
                int sx = seedX * each + i, sy = seedY * each + j, x0 = ox + i * slab, y0 = oy + j * slab;
                bool alt = GroundBaker.Rand01(sx, sy, 191) < 0.25f;
                bool runsDown = look != null && Mod(sx, PavingLook.Every * each) == 0, runsAcross = look != null && Mod(sy, PavingLook.Every * each) == 0;
                bool course = runsDown || runsAcross;
                var stone = course ? alt ? PixelCanvas.Mix(look!.Course, PavingJoint, 0.18f) : look!.Course : alt ? PavingAlt : Paving;
                for (int y = 0; y < slab; y++)
                    for (int x = 0; x < slab; x++)
                        c.SetRaw(x0 + x, y0 + y, x == slab - 1 || y == slab - 1 ? PavingJoint : stone);
                if (look == null) continue;
                if (runsDown && runsAcross)
                {
                    // Where two courses cross, a lozenge of the paving's own pale stone
                    for (int y = -5; y <= 5; y++)
                        for (int x = -5; x <= 5; x++)
                            if (Math.Abs(x) + Math.Abs(y) is var d && d <= 5) c.SetRaw(x0 + 7 + x, y0 + 7 + y, d == 5 ? Kerb : KerbLight);
                }
                else if (!course && GroundBaker.Rand01(sx, sy, 193) < 1f / 16f) Crack(c, x0 + 3, y0 + 3 + (int)(GroundBaker.Rand01(sx, sy, 194) * 5), PavingJoint, sx, sy);
            }
    }

    // A crack across a slab, six to ten texels, one of four: stepping down or up, with a branch or without
    private static void Crack(PixelCanvas c, int x, int y, Color colour, int seedX = 0, int seedY = 0)
    {
        int length = 6 + (int)(GroundBaker.Rand01(seedX, seedY, 198) * 5), run = 2 + (int)(GroundBaker.Rand01(seedX, seedY, 199) * 3);
        int way = GroundBaker.Rand01(seedX, seedY, 200) < 0.5f ? 1 : -1, from = way > 0 ? y : y + 3;
        for (int i = 0; i < length; i++) c.SetRaw(x + i, from + way * (i / run), colour);
        if (GroundBaker.Rand01(seedX, seedY, 201) < 0.5f) return;
        int at = length / 2;
        for (int i = 1; i <= 2; i++) c.SetRaw(x + at, from + way * (at / run) + way * i, colour);
    }

    /// <summary>One tile of an ancient floor: a slab 32 texels square, worn, with a carved line round every fourth and a crack here and there.</summary>
    private static void PaintAncient(PixelCanvas c, int ox, int oy, int seedX, int seedY)
    {
        Color pale = new(206, 200, 196, 255), worn = new(194, 187, 186, 255), joint = new(160, 152, 158, 255), carved = new(170, 160, 164, 255);
        var stone = GroundBaker.Rand01(seedX, seedY, 195) < 0.35f ? worn : pale;
        for (int y = 0; y < T; y++)
            for (int x = 0; x < T; x++)
                c.SetRaw(ox + x, oy + y, x == T - 1 || y == T - 1 ? joint : stone);
        c.HLine(ox, oy, T - 1, PixelCanvas.Light1(stone, 0.35f));
        if (Mod(seedX + seedY * 2, 4) == 0)
        {
            // A carved square with its corners cut, and a small one within it
            for (int i = 7; i <= T - 9; i++) { c.SetRaw(ox + i, oy + 5, carved); c.SetRaw(ox + i, oy + T - 7, carved); c.SetRaw(ox + 5, oy + i, carved); c.SetRaw(ox + T - 7, oy + i, carved); }
            c.SetRaw(ox + 6, oy + 6, carved); c.SetRaw(ox + T - 8, oy + 6, carved); c.SetRaw(ox + 6, oy + T - 8, carved); c.SetRaw(ox + T - 8, oy + T - 8, carved);
            for (int y = -4; y <= 4; y++)
                for (int x = -4; x <= 4; x++)
                    if (Math.Abs(x) + Math.Abs(y) == 4) c.SetRaw(ox + 15 + x, oy + 15 + y, carved);
        }
        else if (GroundBaker.Rand01(seedX, seedY, 196) < 0.2f)
        {
            Crack(c, ox + 4 + (int)(GroundBaker.Rand01(seedX, seedY, 202) * 12), oy + 6 + (int)(GroundBaker.Rand01(seedX, seedY, 197) * 16), joint, seedX, seedY);
        }
    }

    // ------------------------------------------------------------------ brinks and mouths (style guide, "Livelier land")

    private static int KindOf(TileType type)
    {
        for (int k = 0; k < Kinds.Length; k++) if (Kinds[k].Type == type) return k;
        throw new ArgumentOutOfRangeException(nameof(type));
    }

    /// <summary>
    /// For each tile of a mouth, how many texels lie between its south, west and east side and the open ground beyond the
    /// mouth's last tile that way: a great many where that way ends in rock or trees. Null for every other tile.
    /// </summary>
    private static (int South, int West, int East)?[] MouthDepths(Map map, int tw, int th, int originX, int originY, Func<int, int, TileType?> typeAt)
    {
        const int shut = 10000;
        var depths = new (int, int, int)?[tw * th];
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                if (typeAt(tx, ty) is not (TileType.CaveMouth or TileType.ForestMouth)) continue;
                int Way(int dx, int dy)
                {
                    for (int n = 1; n <= 3; n++)
                    {
                        if (typeAt(tx + dx * n, ty + dy * n) is TileType.CaveMouth or TileType.ForestMouth) continue;
                        int mx = tx + dx * n + originX, my = ty + dy * n + originY;
                        return map.InBounds(mx, my) && !map.IsSolid(mx, my) ? (n - 1) * T : shut;
                    }
                    return shut;
                }
                depths[ty * tw + tx] = (Way(0, 1), Way(-1, 0), Way(1, 0));
            }
        return depths;
    }

    private static int MouthDepth((int South, int West, int East)?[] mouths, int tw, int x, int y)
    {
        // (a texel the mask's rounded edge gives to the mouth beyond its own tiles is at the threshold)
        if (mouths[y / T * tw + x / T] is not { } at) return 0;
        return Math.Min(at.South + T - 1 - y % T, Math.Min(at.West + x % T, at.East + T - 1 - x % T));
    }

    /// <summary>How far the ground drops from a tile to the next for its edge to be a brink: what a slope no longer takes up.</summary>
    public const float BrinkDrop = 0.7f;

    /// <summary>
    /// Where the ground drops away, two texels of light along the brink (south, east and west) or of shade (north, whose
    /// face is never seen); and at the foot of a face to the north the ground in its shade, in two flat steps.
    /// </summary>
    private static void PaintBrinks(PixelCanvas c, Map map, int originX, int originY, int tw, int th, Land? land, SeasonPalette green0)
    {
        Color rockLight = Lands.Stone(land, new(214, 206, 192, 255)), rockLit = Lands.Stone(land, new(194, 185, 170, 255)), rockShade = Lands.Stone(land, new(116, 108, 112, 255));
        Color lawnLight = new(168, 226, 128, 255), lawnLit = new(134, 206, 110, 255), lawnShade = new(72, 146, 82, 255);
        // (over a region's own green the brink is that green's)
        // (and a brink under snow is snow's)
        if (green0.Snow) (lawnLight, lawnLit, lawnShade) = (new(216, 228, 246, 255), new(204, 218, 241, 255), new(140, 160, 200, 255));
        else if (land?.Green != null && ReferenceEquals(green0, land.Green)) (lawnLight, lawnLit, lawnShade) = (green0.Tufts[3], PixelCanvas.Light1(green0.GrassLight, 0.12f), green0.Tufts[0]);
        var foot = new Color(30, 60, 66, 255);
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                int mx = tx + originX, my = ty + originY;
                if (!map.InBounds(mx, my) || Relief.Deck(map, mx, my) != null || GroundBaker.IsWaterAt(map, mx, my)) continue;
                var type = map.GetGroundTile(mx, my);
                if (type is TileType.Stairs or TileType.CaveMouth or TileType.ForestMouth or TileType.Void) continue;
                var (nw, ne, sw, se) = Relief.Corners(map, mx, my);
                (float NW, float NE, float SW, float SE) To(int dx, int dy) => map.InBounds(mx + dx, my + dy) ? Relief.Corners(map, mx + dx, my + dy) : (nw, ne, sw, se);
                var n = To(0, -1); var s = To(0, 1); var e = To(1, 0); var w = To(-1, 0);
                int ox = tx * T, oy = ty * T;
                bool green = type is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass or TileType.Tree or TileType.TreeTrunk;
                // (rock with broken edges has its brinks along them: PaintRidges; and the shade at a face's foot begins where the face stands)
                var above = Ridges.CutOf(map, mx, my - 1);
                bool falls = MathF.Min(n.SW - nw, n.SE - ne) >= BrinkDrop;
                if (falls)
                    for (int x = 0; x < T; x++)
                        for (int y = 0, back = above.Any ? Ridges.SouthCut(above, x) : 0; y + back < 7; y++)
                            c.SetRaw(ox + x, oy + y, PixelCanvas.Mix(c.Get(ox + x, oy + y), foot, y + back < 3 ? 0.28f : 0.14f));
                if (Ridges.Broken(map, mx, my)) continue;
                void Put(int x, int y, int row)
                {
                    var under = c.Get(ox + x, oy + y);
                    c.SetRaw(ox + x, oy + y, type == TileType.Rock ? row == 0 ? rockLight : rockLit : green ? row == 0 ? lawnLight : lawnLit : PixelCanvas.Light1(under, row == 0 ? 0.5f : 0.25f));
                }
                if (MathF.Min(sw - s.NW, se - s.NE) >= BrinkDrop) for (int x = 0; x < T; x++) { Put(x, T - 1, 0); Put(x, T - 2, 1); }
                if (MathF.Min(ne - e.NW, se - e.SW) >= BrinkDrop) for (int y = 0; y < T; y++) { Put(T - 1, y, 0); Put(T - 2, y, 1); }
                if (MathF.Min(nw - w.NE, sw - w.SE) >= BrinkDrop) for (int y = 0; y < T; y++) { Put(0, y, 0); Put(1, y, 1); }
                if (MathF.Min(nw - n.SW, ne - n.SE) >= BrinkDrop)
                    for (int y = 0; y < 2; y++)
                        for (int x = 0; x < T; x++)
                            c.SetRaw(ox + x, oy + y, type == TileType.Rock ? rockShade : green ? lawnShade : PixelCanvas.Shadow(c.Get(ox + x, oy + y), 0.3f));
            }
    }

    /// <summary>
    /// The broken edges of rock (<see cref="Ridges"/>; style guide, "Livelier land", "Mountains"): the ground beside a tile goes on into
    /// the cells that are gone, in the shade of the face over it, or a shelf of wet rock where that ground is water; the brink follows
    /// the edge as it is; and every terrace is a little lighter than the one it stands on. In a cave the brink is the lit rim of its rock.
    /// </summary>
    private static void PaintRidges(PixelCanvas c, Map map, int originX, int originY, int tw, int th, SeasonPalette palette, Kind[] kinds, Color? caveRim, Color? caveFoot, Land? land = null)
    {
        Color rockLight = Lands.Stone(land, new(214, 206, 192, 255)), rockLit = Lands.Stone(land, new(194, 185, 170, 255)), rockShade = Lands.Stone(land, new(116, 108, 112, 255)), foot = new(30, 60, 66, 255);
        Color wet = Lands.Stone(land, new(124, 116, 120, 255)), wetDark = Lands.Stone(land, new(98, 92, 102, 255)), wetLit = Lands.Stone(land, new(150, 144, 146, 255));
        var (Path, PathLight, _, PathRim) = land?.Path ?? (PixelGround.Path, PixelGround.PathLight, PixelGround.PathWorn, PixelGround.PathRim);
        const int N = Ridges.Cells, S = Ridges.CellTexels;
        // The ground right beside the rock, whose own edge wandered off from it: what showed between the two (rock, lawn, a path's
        // rim) ran round every rock as a ring once its edge was broken. It is that ground up to the rock's foot
        var stone = kinds[KindOf(caveRim == null ? TileType.Rock : TileType.CaveWall)];
        var lawnDeep = PixelCanvas.Mix(palette.Grass, palette.Forest, 0.3f);
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                int mx = tx + originX, my = ty + originY;
                if (!map.InBounds(mx, my) || Ridges.IsRock(map, mx, my) || GroundBaker.IsWaterAt(map, mx, my) || map.DeckAt(mx, my) != null) continue;
                var type = map.GetGroundTile(mx, my);
                Color? ownRim = null;
                Color? plain = type == TileType.Path ? Path : type is TileType.Grass or TileType.FlowerGrass ? palette.Grass : type == TileType.TallGrass ? palette.TallGround
                    : Array.FindIndex(kinds, k => k.Type == type) is var kind and >= 0 ? kinds[kind].Base : null;
                if (plain is not { } own) continue;
                if (Array.FindIndex(kinds, k => k.Type == type) is var mine and >= 0) ownRim = kinds[mine].Rim;
                bool green = type is TileType.Grass or TileType.FlowerGrass or TileType.TallGrass;
                bool Foreign(Color at) => SameColor(at, stone.Base) || SameColor(at, stone.Patch) || SameColor(at, stone.Rim) || SameColor(at, stone.Mark) || SameColor(at, PathRim) || SameColor(at, PathLight) || ownRim is { } line && SameColor(at, line)
                    || !green && (SameColor(at, palette.Grass) || SameColor(at, palette.GrassLight) || SameColor(at, lawnDeep) || SameColor(at, palette.Forest));
                foreach (var (dx, dy) in new[] { (0, -1), (-1, 0), (1, 0), (0, 1) })
                {
                    if (!Ridges.Broken(map, mx + dx, my + dy)) continue;
                    const int band = 10;
                    for (int along = 0; along < T; along++)
                        for (int deep = 0; deep < band; deep++)
                        {
                            int x = tx * T + (dy != 0 ? along : dx < 0 ? deep : T - 1 - deep), y = ty * T + (dy < 0 ? deep : dy > 0 ? T - 1 - deep : along);
                            if (!Foreign(c.Get(x, y))) continue;
                            int further = 2 * band - 1 - deep;
                            var from = c.Get(tx * T + (dy != 0 ? along : dx < 0 ? further : T - 1 - further), ty * T + (dy < 0 ? further : dy > 0 ? T - 1 - further : along));
                            c.SetRaw(x, y, Foreign(from) ? own : from);
                        }
                }
            }
        // First what lies in the cells that are gone, from the ground as it was painted; then the lines, over it
        for (int pass = 0; pass < 2; pass++)
            for (int ty = 0; ty < th; ty++)
                for (int tx = 0; tx < tw; tx++)
                {
                    int mx = tx + originX, my = ty + originY, ox = tx * T, oy = ty * T;
                    if (!Ridges.IsRock(map, mx, my)) continue;
                    var cut = Ridges.CutOf(map, mx, my);
                    if (pass == 0)
                    {
                        if (Ridges.TerracesAt(map, mx, my) is var up and > 0)
                            for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) c.SetRaw(ox + x, oy + y, PixelCanvas.Light1(c.Get(ox + x, oy + y), 0.075f * up));
                        if (!cut.Any) continue;
                        for (int y = 0; y < T; y++)
                            for (int x = 0; x < T; x++)
                            {
                                if (!cut.Has(x / S, y / S)) continue;
                                int side = cut.Side(x / S, y / S);
                                var (nx, ny) = side switch { 1 => (mx + 1, my), 2 => (mx - 1, my), 3 => (mx, my - 1), _ => (mx, my + 1) };
                                if (GroundBaker.IsWaterAt(map, nx, ny))
                                {
                                    // (a shelf the waves wash, darker toward the rock)
                                    float r = GroundBaker.Rand01((mx * T + x) / 2, (my * T + y) / 2, 1421);
                                    c.SetRaw(ox + x, oy + y, r < 0.16f ? wetDark : r > 0.86f ? wetLit : wet);
                                    continue;
                                }
                                // As in a mirror stood on the tile's own side
                                var (fromX, fromY) = side switch { 1 => (ox + 2 * T - 1 - x, oy + y), 2 => (ox - 1 - x, oy + y), 3 => (ox + x, oy - 1 - y), _ => (ox + x, oy + 2 * T - 1 - y) };
                                if (c.InBounds(fromX, fromY)) c.SetRaw(ox + x, oy + y, c.Get(fromX, fromY));
                            }
                        continue;
                    }
                    if (!Ridges.Broken(map, mx, my)) continue;
                    // The shade under a face: seven texels down from it
                    if (cut.Any && caveRim == null)
                        for (int x = 0; x < T; x++)
                            for (int y = 0, since = 99; y < T; y++)
                            {
                                if (!cut.Has(x / S, y / S)) { since = 0; continue; }
                                if (since < 7) c.SetRaw(ox + x, oy + y, PixelCanvas.Mix(c.Get(ox + x, oy + y), foot, since < 3 ? 0.28f : 0.14f));
                                since++;
                            }
                    var own = Relief.Corners(map, mx, my);
                    // Whether a cell is one gone from the tile's north side: the edge toward it is the dark one of the rock's far side
                    bool Behind(int column, int row) => column is >= 0 and < N && cut.Has(column, row) && cut.Side(column, row) == 3;
                    // Whether the cell beside one is lower than the tile: gone, or past the tile's side where the ground falls away
                    bool Lower(int column, int row)
                    {
                        if (column is >= 0 and < N && row is >= 0 and < N) return cut.Has(column, row);
                        int nx = mx + (column < 0 ? -1 : column >= N ? 1 : 0), ny = my + (row < 0 ? -1 : row >= N ? 1 : 0);
                        if (!map.InBounds(nx, ny)) return false;
                        var other = Ridges.CutOf(map, nx, ny);
                        int inX = (column + N) % N, inY = (row + N) % N;
                        if (other.Any && other.Has(inX, inY)) return own.NW - other.Low(inX, inY) >= BrinkDrop;
                        return own.NW - Relief.At(map, nx + (inX + 0.5f) / N, ny + (inY + 0.5f) / N) >= BrinkDrop;
                    }
                    bool rock = map.GetGroundTile(mx, my) == TileType.Rock;
                    void Line(int x, int y, int row)
                    {
                        var under = c.Get(ox + x, oy + y);
                        c.SetRaw(ox + x, oy + y, caveRim is { } rim ? rim : rock ? row == 0 ? rockLight : rockLit : PixelCanvas.Light1(under, row == 0 ? 0.5f : 0.25f));
                    }
                    for (int row = 0; row < N; row++)
                        for (int column = 0; column < N; column++)
                        {
                            if (cut.Has(column, row)) continue;
                            int x0 = column * S, y0 = row * S;
                            if (Lower(column, row - 1))
                                for (int k = 0; k < 2; k++) for (int i = 0; i < S; i++)
                                    c.SetRaw(ox + x0 + i, oy + y0 + k, caveRim ?? (rock ? rockShade : PixelCanvas.Shadow(c.Get(ox + x0 + i, oy + y0 + k), 0.3f)));
                            if (Lower(column, row + 1)) for (int i = 0; i < S; i++) { Line(x0 + i, y0 + S - 2, 1); Line(x0 + i, y0 + S - 1, 0); }
                            void Upright(int next, int outer, int inner)
                            {
                                if (!Lower(next, row)) return;
                                bool far = caveRim == null && Behind(next, row);
                                for (int i = 0; i < S; i++)
                                {
                                    if (far) { c.SetRaw(ox + outer, oy + y0 + i, rock ? rockShade : PixelCanvas.Shadow(c.Get(ox + outer, oy + y0 + i), 0.3f)); continue; }
                                    Line(inner, y0 + i, 1); Line(outer, y0 + i, 0);
                                }
                            }
                            Upright(column + 1, x0 + S - 1, x0 + S - 2);
                            Upright(column - 1, x0, x0 + 1);
                        }
                }
        // The line a cave's floor ends in runs along the rock's foot as it now is
        if (caveFoot is not { } dark) return;
        bool Stands(int x, int y)
        {
            int mx = (int)MathF.Floor(x / (float)T) + originX, my = (int)MathF.Floor(y / (float)T) + originY;
            return Ridges.IsRock(map, mx, my) && !Ridges.CutOf(map, mx, my).Has((x % T + T) % T / S, (y % T + T) % T / S);
        }
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                int mx = tx + originX, my = ty + originY, ox = tx * T, oy = ty * T;
                if (!map.InBounds(mx, my) || GroundBaker.IsWaterAt(map, mx, my)) continue;
                bool rock = Ridges.IsRock(map, mx, my);
                if (rock ? !Ridges.CutOf(map, mx, my).Any : !(Ridges.Broken(map, mx, my - 1) || Ridges.Broken(map, mx - 1, my) || Ridges.Broken(map, mx + 1, my)) || map.DeckAt(mx, my) != null) continue;
                for (int y = 0; y < T; y++)
                    for (int x = 0; x < T; x++)
                    {
                        // (only the outermost texels of a cell can touch what stands beside it)
                        if (x % S is not (0 or S - 1) && y % S != 0 || !rock && x is not (0 or T - 1) && y != 0) continue;
                        if (rock && Stands(ox + x, oy + y)) continue;
                        if (Stands(ox + x, oy + y - 1) || Stands(ox + x - 1, oy + y) || Stands(ox + x + 1, oy + y)) c.SetRaw(ox + x, oy + y, dark);
                    }
            }
    }

    /// <summary>
    /// One tile of a raised walkway: a steel deck with a solar panel set into it, its cells eight texels square,
    /// and a dark edge along the sides where the deck ends.
    /// </summary>
    internal static void PaintWalkway(PixelCanvas c, int ox, int oy, bool west, bool east, bool north, bool south)
    {
        c.Rect(ox, oy, T, T, Deck);
        c.Rect(ox + 4, oy + 4, T - 8, T - 8, Solar);
        for (int i = 4; i <= T - 4; i += 8)
        {
            c.VLine(ox + i, oy + 4, T - 8, SolarLine);
            c.HLine(ox + 4, oy + i, T - 8, SolarLine);
        }
        // One glint across the panel's upper left cell
        for (int i = 0; i < 4; i++) c.SetRaw(ox + 6 + i, oy + 10 - i, SolarGlint);
        c.HLine(ox + 3, oy + 3, T - 6, DeckLight);
        c.VLine(ox + 3, oy + 3, T - 6, DeckLight);

        if (!north) c.HLine(ox, oy, T, DeckDark);
        if (!south) c.Rect(ox, oy + T - 2, T, 2, DeckDark);
        if (!west) c.VLine(ox, oy, T, DeckDark);
        if (!east) c.VLine(ox + T - 1, oy, T, DeckDark);
    }

    // ------------------------------------------------------------------ water

    /// <summary>
    /// Paints the shore's rim, the bank under north shores and the bed, and returns the mask of the water's
    /// surface with each texel's distance from the shore (null if there is no water).
    /// </summary>
    private static PixelCanvas? PaintWater(PixelCanvas c, Map map, int originX, int originY, float[] water, int w, int h)
    {
        var surface = new bool[w * h];
        bool any = false;
        var land = Lands.Of(map);
        var shoreLight = map.IsCave && !map.IsIndoors && map.CaveLook == CaveLook.Rock ? CaveKinds.StoneOf(CaveKinds.Of(map)).FaceLit : Lands.Stone(land, StoneLight);
        Color BankTop = Lands.Stone(land, PixelGround.BankTop), BankBase = Lands.Stone(land, PixelGround.BankBase);
        bool IsWater(int x, int y) => x < 0 || y < 0 || x >= w || y >= h || water[y * w + x] >= 0.5f;

        // The beaches of the sea (style guide, "Seas, lakes and beaches"): the sand runs down into the water with no rim and no
        // bank, for the waves to wash over
        int acrossTiles = (w + T - 1) / T, downTiles = (h + T - 1) / T;
        var beaches = new bool[acrossTiles * downTiles];
        bool anyBeach = false;
        for (int ty = 0; ty < downTiles; ty++)
            for (int tx = 0; tx < acrossTiles; tx++)
                anyBeach |= beaches[ty * acrossTiles + tx] = Waters.IsBeach(map, tx + originX, ty + originY);
        bool Beach(int tx, int ty) => tx >= 0 && ty >= 0 && tx < acrossTiles && ty < downTiles && beaches[ty * acrossTiles + tx];
        bool ByBeach(int tx, int ty)
        {
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                    if (Beach(tx + dx, ty + dy)) return true;
            return false;
        }
        // A texel of land that is a beach's: on its tile, or the rounded corner of it that lies on the water's
        bool Sandy(int x, int y) => Beach(x / T, y / T) || GroundBaker.IsWaterAt(map, x / T + originX, y / T + originY) && ByBeach(x / T, y / T);

        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int i = y * w + x;
                if (water[i] < 0.5f)
                {
                    if (anyBeach && Sandy(x, y)) continue;
                    // The last texel of land before the water catches the light
                    if (IsWater(x, y + 1) || IsWater(x, y - 1) || IsWater(x - 1, y) || IsWater(x + 1, y))
                        c.SetRaw(x, y, SameColor(c.Get(x, y), Sand) || SameColor(c.Get(x, y), SandWet) ? SandLight : shoreLight);
                    continue;
                }

                int rows = 0;
                for (int d = 1; d <= BankDepth && rows == 0; d++)
                    if (!IsWater(x, y - d)) rows = d;
                if (rows > 0 && !(anyBeach && Sandy(x, y - rows)))
                {
                    bool sand = SameColor(c.Get(x, y - rows), SandLight) || SameColor(c.Get(x, y - rows), Sand) || SameColor(c.Get(x, y - rows), SandWet);
                    c.SetRaw(x, y, rows <= 2 ? (sand ? SandBankTop : BankTop) : (sand ? SandBankBase : BankBase));
                    continue;
                }
                c.SetRaw(x, y, WaterBed);
                surface[i] = true;
                any = true;
            }
        if (!any) return null;

        // Boulders and stacks of rock standing in the water keep a dry patch under them, so foam laps round each one
        foreach (var prop in map.Props)
        {
            if (prop.Type is not (PropType.Boulder or PropType.SeaStack)) continue;
            int cx = (int)((prop.X - originX + prop.Width / 2f) * T), cy = (int)((prop.Y - originY + prop.Depth / 2f) * T);
            if (cx < 0 || cy < 0 || cx >= w || cy >= h || !surface[cy * w + cx]) continue;
            // A stack's foot is the size of its lower tier (Landmarks.SeaStack); a boulder's a round patch
            bool stack = prop.Type == PropType.SeaStack;
            int rx = stack ? prop.Width * T / 2 - 6 : RockFootprint, ry = stack ? prop.Depth * T / 2 - 4 : RockFootprint;
            for (int y = cy - ry; y <= cy + ry; y++)
                for (int x = cx - rx; x <= cx + rx; x++)
                {
                    if (x < 0 || y < 0 || x >= w || y >= h) continue;
                    if (stack)
                    {
                        float sx = (x - cx) / (float)rx, sy = (y - cy) / (float)ry;
                        if (sx * sx + sy * sy > 1f) continue;
                    }
                    else
                    {
                        float dx = x - cx, dy = (y - cy) * 1.3f;
                        if (dx * dx + dy * dy > RockFootprint * RockFootprint) continue;
                    }
                    surface[y * w + x] = false;
                    c.SetRaw(x, y, BankBase);
                }
        }

        var distance = ShoreDistance(surface, w, h);
        var mask = new PixelCanvas(w, h);
        bool told = Waters.On(map);
        var bed = told ? Waters.Bed(map, originX * T, originY * T, distance, w, h) : null;
        // What holds for a whole tile of water: its current, its kind and whether a beach is near
        var greens = new int[acrossTiles * downTiles];
        for (int ty = 0; ty < downTiles; ty++)
            for (int tx = 0; tx < acrossTiles; tx++)
            {
                int mx = originX + tx, my = originY + ty, current = CurrentCode(map, mx, my);
                greens[ty * acrossTiles + tx] = Waters.Green(current, anyBeach && current == 0 && ByBeach(tx, ty), WaterKind.Plain);
            }
        // (how far out it is, two texels by two at a time)
        for (int y = 0; y < h; y += 2)
            for (int x = 0; x < w; x += 2)
            {
                int band = -1, kind = 0;
                for (int by = y; by < Math.Min(h, y + 2); by++)
                    for (int bx = x; bx < Math.Min(w, x + 2); bx++)
                    {
                        int i = by * w + bx;
                        if (!surface[i]) continue;
                        if (band < 0)
                        {
                            band = told && distance[i] > 40f ? Waters.BandAt(map, originX * T + x, originY * T + y) : 0;
                            kind = told ? (int)Waters.KindOf(map, originX * T + x, originY * T + y) : 0;
                        }
                        int lies = bed?[i] ?? 0, green = greens[by / T * acrossTiles + bx / T] + kind;
                        // (nothing lies in a current's way)
                        mask.SetRaw(bx, by, new Color(Math.Min(252, (int)MathF.Round(distance[i] * MaskScale)), green, Waters.Blue(band, green >= 32 ? 0 : lies), 255));
                    }
            }

        // The sand a wave washes over: how far from the water, in the red again, under an alpha that is no water's
        if (anyBeach)
        {
            var dry = new bool[w * h];
            for (int i = 0; i < dry.Length; i++) dry[i] = !surface[i];
            var up = ShoreDistance(dry, w, h);
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    int i = y * w + x;
                    if (surface[i] || up[i] > SwashReach || !Sandy(x, y)) continue;
                    mask.SetRaw(x, y, new Color((int)MathF.Round(up[i] * MaskScale), (int)Waters.KindAt(map, originX + x / T, originY + y / T), 0, SwashAlpha));
                }
        }
        return mask;
    }

    /// <summary>How far up a beach a wave ever washes, in texels, and the alpha that marks that sand in the water's mask (under a half: no water's).</summary>
    public const int SwashReach = 20, SwashAlpha = 96;

    /// <summary>
    /// What the water's mask carries in its green for a tile (style guide, "Water", "Strong current"): the way a current
    /// carries a surfer (1 east, 2 west, 3 north, 4 south, in the green's upper three bits), nought for still water.
    /// </summary>
    public static int CurrentCode(Map map, int x, int y) => !map.InBounds(x, y) ? 0 : map.BehaviourAt(x, y) switch
    {
        TileBehavior.CurrentEast => 1,
        TileBehavior.CurrentWest => 2,
        TileBehavior.CurrentNorth => 3,
        TileBehavior.CurrentSouth => 4,
        _ => 0
    };

    /// <summary>Whether a texel is a kind of ground's own plain colour, with nothing on it: its base or its lighter patch.</summary>
    internal static bool IsPlain(Color c, TileType type)
    {
        var kind = Kinds[KindOf(type)];
        return SameColor(c, kind.Base) || SameColor(c, kind.Patch);
    }

    private static bool SameColor(Color a, Color b) => a.R == b.R && a.G == b.G && a.B == b.B;

    /// <summary>
    /// For every texel of <paramref name="surface"/>, the distance in texels to the nearest texel outside it
    /// (0 outside), by a two-pass 3-4 chamfer.
    /// </summary>
    internal static float[] ShoreDistance(bool[] surface, int w, int h)
    {
        const int far = 1 << 20;
        var d = new int[w * h];
        for (int i = 0; i < d.Length; i++) d[i] = surface[i] ? far : 0;

        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                int i = y * w + x;
                if (d[i] == 0) continue;
                int v = d[i];
                if (x > 0) v = Math.Min(v, d[i - 1] + 3);
                if (y > 0)
                {
                    v = Math.Min(v, d[i - w] + 3);
                    if (x > 0) v = Math.Min(v, d[i - w - 1] + 4);
                    if (x < w - 1) v = Math.Min(v, d[i - w + 1] + 4);
                }
                d[i] = v;
            }
        for (int y = h - 1; y >= 0; y--)
            for (int x = w - 1; x >= 0; x--)
            {
                int i = y * w + x;
                if (d[i] == 0) continue;
                int v = d[i];
                if (x < w - 1) v = Math.Min(v, d[i + 1] + 3);
                if (y < h - 1)
                {
                    v = Math.Min(v, d[i + w] + 3);
                    if (x < w - 1) v = Math.Min(v, d[i + w + 1] + 4);
                    if (x > 0) v = Math.Min(v, d[i + w - 1] + 4);
                }
                d[i] = v;
            }

        var result = new float[w * h];
        for (int i = 0; i < d.Length; i++) result[i] = d[i] / 3f;
        return result;
    }

    // ------------------------------------------------------------------ decks and stairs

    /// <summary>
    /// One tile of a deck: boards eight texels wide laid across the way one walks (so north to south on a deck
    /// that runs east to west), every third a shade lighter, with a nail at each end and a rail line along the
    /// deck's long sides where they are open.
    /// </summary>
    internal static void PaintPlanks(PixelCanvas c, int ox, int oy, int seedX, int seedY, bool runsEastWest, bool west, bool east, bool north, bool south)
    {
        for (int y = 0; y < T; y++)
            for (int x = 0; x < T; x++)
            {
                // Along a board, and across the boards (counted from the map's corner, so boards carry on from tile to tile)
                int along = runsEastWest ? y : x, across = runsEastWest ? seedX * T + x : seedY * T + y;
                int board = Math.DivRem(across, 8, out int inBoard);
                if (inBoard < 0) { inBoard += 8; board--; }
                // Each board is of its own wood, and ends somewhere along the deck where the next begins, a nail on either side
                int far = (runsEastWest ? seedY * T + y : seedX * T + x) + (int)(GroundBaker.Rand01(board, 3, 1651) * PlankLength);
                int piece = Math.DivRem(far, PlankLength, out int inPiece);
                if (inPiece < 0) { inPiece += PlankLength; piece--; }
                float wood = GroundBaker.Rand01(board, piece, 1652);
                Color col = inBoard == 7 ? PlankGroove
                    : inPiece == 0 ? PlankRail
                    : inPiece is 3 or 4 or PlankLength - 4 or PlankLength - 3 && inBoard is 3 ? PlankNail
                    : wood < 0.3f ? PlankLight : wood < 0.46f ? PlankPale : wood < 0.64f ? PlankDeep : Plank;
                c.SetRaw(ox + x, oy + y, col);
            }

        if (runsEastWest)
        {
            if (!north) for (int x = 0; x < T; x++) c.SetRaw(ox + x, oy, PlankRail);
            if (!south) for (int x = 0; x < T; x++) c.SetRaw(ox + x, oy + T - 1, PlankRail);
        }
        else
        {
            if (!west) for (int y = 0; y < T; y++) c.SetRaw(ox, oy + y, PlankRail);
            if (!east) for (int y = 0; y < T; y++) c.SetRaw(ox + T - 1, oy + y, PlankRail);
        }
    }

    /// <summary>
    /// One tile of stairs: treads eight texels deep across the way the flight climbs, each with a light nose on
    /// the edge that faces downhill and the riser's shade beyond it. A flight with no slope of its own (a few
    /// steps drawn on flat ground) is taken to climb northward.
    /// </summary>
    internal static void PaintStairs(PixelCanvas c, int ox, int oy, float slopeX, float slopeZ, bool west, bool east, bool north, bool south)
    {
        bool climbsNorthSouth = MathF.Abs(slopeZ) >= MathF.Abs(slopeX);
        // Whether the downhill edge of each tread is the one with the larger coordinate (south, or east)
        bool noseLast = climbsNorthSouth ? slopeZ <= 0f : slopeX < 0f;
        for (int y = 0; y < T; y++)
            for (int x = 0; x < T; x++)
            {
                int inTread = (climbsNorthSouth ? y : x) % 8;
                if (!noseLast) inTread = 7 - inTread;
                c.SetRaw(ox + x, oy + y, inTread == 7 ? TreadShade : inTread == 6 ? TreadNose : Tread);
            }

        // A dark line down each open side of the flight
        if (climbsNorthSouth)
        {
            if (!west) for (int y = 0; y < T; y++) c.SetRaw(ox, oy + y, TreadShade);
            if (!east) for (int y = 0; y < T; y++) c.SetRaw(ox + T - 1, oy + y, TreadShade);
        }
        else
        {
            if (!north) for (int x = 0; x < T; x++) c.SetRaw(ox + x, oy, TreadShade);
            if (!south) for (int x = 0; x < T; x++) c.SetRaw(ox + x, oy + T - 1, TreadShade);
        }
    }

    // ------------------------------------------------------------------ spin arrows

    private static readonly Color SpinPaint = new(236, 196, 96, 255);
    private static readonly Color SpinRim = new(96, 64, 40, 255);

    /// <summary>
    /// A GBA spin's mark on one tile (style guide, "Rooms", "Spin arrows"): a chevron the way an arrow tile sends whoever
    /// steps on it, 16 texels wide and 12 deep, rimmed on its trailing edge; a ring with a dot for a stop tile.
    /// </summary>
    internal static void SpinMark(PixelCanvas c, int ox, int oy, TileBehavior behaviour)
    {
        if (behaviour == TileBehavior.Spinner)
        {
            for (int y = 0; y < T; y++)
                for (int x = 0; x < T; x++)
                {
                    float d = MathF.Sqrt((x - 15.5f) * (x - 15.5f) + (y - 15.5f) * (y - 15.5f));
                    if (d is >= 5f and < 7f) c.SetRaw(ox + x, oy + y, d < 6f ? SpinPaint : SpinRim);
                    else if (d < 2f) c.SetRaw(ox + x, oy + y, SpinPaint);
                }
            return;
        }
        (int dx, int dy) = behaviour switch
        {
            TileBehavior.SlideEast => (1, 0),
            TileBehavior.SlideWest => (-1, 0),
            TileBehavior.SlideNorth => (0, -1),
            TileBehavior.SlideSouth => (0, 1),
            _ => (0, 0)
        };
        if (dx == 0 && dy == 0) return;
        // In the arrow's own frame: u runs the way it points, v across it. A chevron of two strokes four texels thick,
        // its point at u = +6 and its arms back to u = -6 at v = ±8; the rim is the texel behind each stroke
        for (int y = 0; y < T; y++)
            for (int x = 0; x < T; x++)
            {
                int px = x - 16, py = y - 16;
                int u = px * dx + py * dy, v = Math.Abs(px * dy - py * dx);
                if (v > 8 || u < -11 || u > 6) continue;
                // The stroke's front edge: u = 6 - 1.5 v
                float front = 6f - v * 1.5f;
                if (u <= front && u > front - 4f) c.SetRaw(ox + x, oy + y, SpinPaint);
                else if (u <= front - 4f && u > front - 5f) c.SetRaw(ox + x, oy + y, SpinRim);
            }
    }

    // ------------------------------------------------------------------ placed details

    /// <summary>Two or three little "v" tufts per tile on a jittered grid, dark with a light tip.</summary>
    private static void Tufts(PixelCanvas c, SeasonPalette season, float[]? path, float[]? water, int w, int ox, int oy, int tx, int ty, bool flowers = false)
    {
        // A wild flower on one plain lawn tile in five, under the tufts (style guide, "Ground"): one blossom as a
        // flower bed's; none where snow lies, on a path or by water
        if (flowers && !season.Snow && season.Flowers.Length >= 3 && SoftCanvas.Rand(tx, ty, 91) < 0.2f)
        {
            int fx = ox + 5 + (int)(SoftCanvas.Rand(tx, ty, 92) * (T - 12)), fy = oy + 6 + (int)(SoftCanvas.Rand(tx, ty, 93) * (T - 12));
            bool Clear(int px, int py) => !(path != null && path[py * w + px] > 0.3f) && !(water != null && water[py * w + px] > 0.1f);
            if (Clear(fx - 2, fy - 1) && Clear(fx + 2, fy + 2))
            {
                float kind = SoftCanvas.Rand(tx, ty, 94);
                var (petal, shade) = season.Flowers[kind < 0.6f ? 0 : kind < 0.8f ? 2 : 1];
                var leaf = new Color(60, 146, 76, 255);
                c.SetRaw(fx - 2, fy + 2, leaf); c.SetRaw(fx + 2, fy + 2, leaf);
                c.SetRaw(fx, fy - 1, petal); c.SetRaw(fx - 1, fy, petal); c.SetRaw(fx + 1, fy, petal); c.SetRaw(fx, fy + 1, shade);
                c.SetRaw(fx, fy, new Color(250, 196, 64, 255));
            }
        }
        // The season's darkest and lightest shades of a tuft (the field's own Tuft and TuftTip with none)
        Color Tuft = season.Tufts[0], TuftTip = season.Tufts[3];
        int count = 2 + (SoftCanvas.Rand(tx, ty, 21) < 0.4f ? 1 : 0);
        for (int k = 0; k < count; k++)
        {
            int x = ox + 4 + (int)(SoftCanvas.Rand(tx, ty, 22 + k) * (T - 10));
            int y = oy + 6 + (int)(SoftCanvas.Rand(tx, ty, 26 + k) * (T - 10));
            if ((path != null && path[y * w + x] > 0.3f) || (water != null && water[y * w + x] > 0.1f)) continue;
            // Left and right blades leaning out, a taller middle blade
            c.SetRaw(x - 2, y - 1, Tuft); c.SetRaw(x - 1, y, Tuft); c.SetRaw(x - 2, y - 2, TuftTip);
            c.SetRaw(x, y, Tuft); c.SetRaw(x, y - 1, Tuft); c.SetRaw(x, y - 2, Tuft); c.SetRaw(x, y - 3, TuftTip);
            c.SetRaw(x + 1, y, Tuft); c.SetRaw(x + 2, y - 1, Tuft); c.SetRaw(x + 2, y - 2, TuftTip);
        }
    }

    private static void Pebbles(PixelCanvas c, float[] path, int w, int ox, int oy, int tx, int ty)
    {
        if (SoftCanvas.Rand(tx, ty, 31) > 0.5f) return;
        int x = ox + 6 + (int)(SoftCanvas.Rand(tx, ty, 32) * (T - 12));
        int y = oy + 6 + (int)(SoftCanvas.Rand(tx, ty, 33) * (T - 12));
        c.SetRaw(x, y, StoneLight); c.SetRaw(x + 1, y, Stone);
        c.SetRaw(x, y + 1, Stone); c.SetRaw(x + 1, y + 1, Stone);
        c.SetRaw(x, y + 2, PathShade); c.SetRaw(x + 1, y + 2, PathShade);
        if (SoftCanvas.Rand(tx, ty, 34) < 0.5f)
        {
            c.SetRaw(x + 5, y + 3, StoneLight);
            c.SetRaw(x + 5, y + 4, PathShade);
        }
    }

    /// <summary>Flower-bed tiles: four flowers with four petals, a centre and two leaves each.</summary>
    private static void Flowers(PixelCanvas c, SeasonPalette season, int ox, int oy, int tx, int ty)
    {
        var leaf = new Color(60, 146, 76, 255);
        // The season's three kinds: most of the first, a few of the second and third (white, red and yellow with none)
        var kinds = season.Flowers;
        for (int k = 0; k < 4; k++)
        {
            int x = ox + 6 + (k % 2) * 14 + (int)(SoftCanvas.Rand(tx, ty, 41 + k) * 6);
            int y = oy + 6 + (k / 2) * 14 + (int)(SoftCanvas.Rand(tx, ty, 45 + k) * 6);
            float r = SoftCanvas.Rand(tx, ty, 49 + k);
            var petal = r < 0.15f ? kinds[1].Petal : r < 0.25f ? kinds[2].Petal : kinds[0].Petal;
            var petalShade = r < 0.25f ? PixelCanvas.Shadow(petal, 0.25f) : kinds[0].Shade;
            c.SetRaw(x - 2, y + 2, leaf); c.SetRaw(x + 2, y + 2, leaf); c.SetRaw(x, y + 2, leaf);
            c.SetRaw(x, y - 1, petal); c.SetRaw(x - 1, y, petal); c.SetRaw(x + 1, y, petal); c.SetRaw(x, y + 1, petalShade);
            c.SetRaw(x, y, new Color(250, 196, 64, 255));
        }
    }

    /// <summary>A row of rounded stones where the pond's stone band meets the water.</summary>
    private static void ShoreStones(PixelCanvas c, float[]? water, int w, int ox, int oy, int tx, int ty)
    {
        if (water == null) return;
        for (int k = 0; k < 6; k++)
        {
            int x = ox + k * 5 + 2, y = oy + (int)(SoftCanvas.Rand(tx, ty, 60 + k) * T);
            int i = y * w + x;
            if (i < 0 || i >= water.Length || water[i] <= 0.35f || water[i] >= 0.47f) continue;
            if (!SameColor(c.Get(x, y), Stone)) continue;
            c.SetRaw(x, y, StoneLight); c.SetRaw(x + 1, y, Stone); c.SetRaw(x, y + 1, Stone); c.SetRaw(x + 1, y + 1, new Color(128, 120, 112, 255));
        }
    }

    /// <summary>The marks of sand (ripple arcs), dirt (clods), snow (drift lines), rock (cracks), ice (glints), marsh (wet patches) and cave floors (cracks and pebbles).</summary>
    private static void KindMarks(PixelCanvas c, Kind kind, float[] mask, int w, int ox, int oy, int tx, int ty)
    {
        for (int k = 0; k < 2; k++)
        {
            if (SoftCanvas.Rand(tx, ty, kind.Salt * 10 + k) > 0.7f) continue;
            int x = ox + 3 + (int)(SoftCanvas.Rand(tx, ty, kind.Salt * 10 + 2 + k) * (T - 12));
            int y = oy + 3 + k * 14 + (int)(SoftCanvas.Rand(tx, ty, kind.Salt * 10 + 4 + k) * 8);
            if (mask[y * w + x] < 0.75f || mask[(y + 3) * w + x + 6] < 0.75f) continue;

            switch (kind.Type)
            {
                case TileType.Sand:
                    // A ripple: a shallow arc with its ends dipped
                    c.SetRaw(x, y + 1, kind.Mark);
                    for (int d = 1; d <= 4; d++) c.SetRaw(x + d, y, kind.Mark);
                    c.SetRaw(x + 5, y + 1, kind.Mark);
                    break;
                case TileType.Dirt:
                    c.SetRaw(x, y, kind.Patch); c.SetRaw(x + 1, y, kind.Mark);
                    c.SetRaw(x, y + 1, kind.Mark); c.SetRaw(x + 1, y + 1, kind.Mark);
                    c.SetRaw(x + 4, y + 2, kind.Mark); c.SetRaw(x + 5, y + 2, kind.Mark);
                    break;
                case TileType.Snow:
                    for (int d = 0; d < 3; d++) c.SetRaw(x + d, y, kind.Mark);
                    c.SetRaw(x + 3, y + 1, kind.Mark); c.SetRaw(x + 4, y + 1, kind.Mark);
                    break;
                case TileType.Rock:
                    // A crack: a bent line with a light chip beside it
                    c.SetRaw(x, y, kind.Mark); c.SetRaw(x + 1, y + 1, kind.Mark); c.SetRaw(x + 2, y + 1, kind.Mark);
                    c.SetRaw(x + 3, y + 2, kind.Mark);
                    if (k == 0) c.SetRaw(x + 4, y + 3, kind.Mark);
                    c.SetRaw(x + 2, y, new Color(208, 204, 200, 255));
                    break;
                case TileType.Ice:
                    // A glint: a short diagonal stroke
                    c.SetRaw(x + 2, y, kind.Mark); c.SetRaw(x + 1, y + 1, kind.Mark); c.SetRaw(x, y + 2, kind.Mark);
                    if (k == 1) { c.SetRaw(x + 5, y, kind.Mark); c.SetRaw(x + 4, y + 1, kind.Mark); }
                    break;
                case TileType.Puddle:
                    // A glint: a short stroke, or a ring two texels across
                    if (k == 0) { c.SetRaw(x, y, kind.Mark); c.SetRaw(x + 1, y, kind.Mark); c.SetRaw(x + 2, y, kind.Mark); }
                    else { c.SetRaw(x + 1, y, kind.Mark); c.SetRaw(x, y + 1, kind.Mark); c.SetRaw(x + 2, y + 1, kind.Mark); c.SetRaw(x + 1, y + 2, kind.Mark); }
                    break;
                case TileType.Kelp:
                    // A holdfast: a dark knot with two roots splayed from it
                    c.SetRaw(x + 1, y, kind.Mark); c.SetRaw(x + 2, y, kind.Mark);
                    c.SetRaw(x, y + 1, kind.Mark); c.SetRaw(x + 3, y + 1, kind.Mark);
                    break;
                case TileType.Marsh:
                    // A wet patch: a flat oval with one light texel
                    for (int d = 1; d <= 3; d++) c.SetRaw(x + d, y, kind.Mark);
                    for (int d = 0; d <= 4; d++) c.SetRaw(x + d, y + 1, kind.Mark);
                    for (int d = 1; d <= 3; d++) c.SetRaw(x + d, y + 2, kind.Mark);
                    c.SetRaw(x + 1, y + 1, new Color(150, 168, 164, 255));
                    break;
                case TileType.CaveWall:
                    // A crack and nothing else: the pale pebbles are the floor's, and on the rock's top read as more floor
                    c.SetRaw(x, y, kind.Mark); c.SetRaw(x + 1, y + 1, kind.Mark); c.SetRaw(x + 2, y + 1, kind.Mark);
                    c.SetRaw(x + 3, y + 2, kind.Mark);
                    if (k == 0) { c.SetRaw(x + 4, y + 2, kind.Mark); c.SetRaw(x + 4, y + 3, kind.Mark); }
                    break;
                default:
                    if (k == 0)
                    {
                        c.SetRaw(x, y, kind.Mark); c.SetRaw(x + 1, y + 1, kind.Mark); c.SetRaw(x + 2, y + 1, kind.Mark);
                        c.SetRaw(x + 3, y + 2, kind.Mark); c.SetRaw(x + 4, y + 2, kind.Mark); c.SetRaw(x + 4, y + 3, kind.Mark);
                    }
                    else
                    {
                        var pebble = new Color(150, 140, 140, 255);
                        c.SetRaw(x, y, pebble); c.SetRaw(x + 1, y, pebble);
                        c.SetRaw(x, y + 1, kind.Mark); c.SetRaw(x + 1, y + 1, kind.Mark);
                    }
                    break;
            }
        }
    }

    // ------------------------------------------------------------------ noise

    /// <summary>
    /// One octave of <see cref="SoftCanvas.Noise"/> for texels visited one after another: a cell of the noise is
    /// a hundred texels across, so the four values at its corners are kept until a texel leaves it instead of
    /// being hashed again for each. The value is the same, bit for bit.
    /// </summary>
    internal struct NoiseRun(int salt)
    {
        private int cellX = int.MinValue, cellY = int.MinValue;
        private float a, b, c, d;

        public float At(float x, float y)
        {
            int x0 = (int)MathF.Floor(x), y0 = (int)MathF.Floor(y);
            if (x0 != cellX || y0 != cellY)
            {
                cellX = x0;
                cellY = y0;
                a = SoftCanvas.Rand(x0, y0, salt);
                b = SoftCanvas.Rand(x0 + 1, y0, salt);
                c = SoftCanvas.Rand(x0, y0 + 1, salt);
                d = SoftCanvas.Rand(x0 + 1, y0 + 1, salt);
            }
            float fx = x - x0, fy = y - y0;
            fx = fx * fx * (3 - 2 * fx);
            fy = fy * fy * (3 - 2 * fy);
            return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
        }
    }

    /// <summary><see cref="SoftCanvas.Fbm"/> for texels visited one after another (see <see cref="NoiseRun"/>).</summary>
    internal struct FbmRun(int salt)
    {
        private NoiseRun broad = new(salt), fine = new(salt + 1);

        public float At(float x, float y) => broad.At(x, y) * 0.65f + fine.At(x * 2f, y * 2f) * 0.35f;
    }

    // ------------------------------------------------------------------ masks

    /// <summary>
    /// Tile flags upsampled to texels and blurred twice with a box of <paramref name="blur"/> texels; null when
    /// no tile is flagged, which is a mask of nothing.
    /// </summary>
    internal static float[]? Mask(int tw, int th, Func<int, int, bool> on, int blur)
    {
        int w = tw * T, h = th * T;
        float[]? m = null;
        for (int ty = 0; ty < th; ty++)
            for (int tx = 0; tx < tw; tx++)
            {
                if (!on(tx, ty)) continue;
                m ??= new float[w * h];
                for (int y = 0; y < T; y++)
                    Array.Fill(m, 1f, (ty * T + y) * w + tx * T, T);
            }
        if (m == null) return null;
        // The blur's second buffer is kept from mask to mask: each is five megabytes for a chunk
        var tmp = blurScratch;
        if (tmp == null || tmp.Length < w * h) blurScratch = tmp = new float[w * h];
        for (int pass = 0; pass < 2; pass++)
        {
            BoxBlur(m, tmp, w, h, blur, horizontal: true);
            BoxBlur(tmp, m, w, h, blur, horizontal: false);
        }
        return m;
    }

    /// <summary>
    /// Makes a mask's edge wander: where it is neither in nor out, a noise of the place moves it up to some three texels either
    /// way, so that what it bounds has a natural edge. Whole tiles inside and outside stay as they are.
    /// </summary>
    private static void Wander(float[]? mask, int w, int h, int seedX, int seedY, int salt) => Wander(mask, w, h, seedX, seedY, salt, null, all: true);

    /// <summary>The same only where another mask allows it, by how far it does.</summary>
    private static void Wander(float[]? mask, int w, int h, int seedX, int seedY, int salt, float[]? where, bool all = false)
    {
        if (mask == null || !all && where == null) return;
        for (int y = 0; y < h; y++)
        {
            float gy = y / (float)T + seedY;
            int row = y * w;
            for (int x = 0; x < w; x++)
            {
                float at = mask[row + x];
                if (at is < 0.02f or > 0.98f) continue;
                float gx = x / (float)T + seedX;
                float noise = SoftCanvas.Noise(gx * 1.6f, gy * 1.6f, salt) * 0.6f + SoftCanvas.Noise(gx * 4.3f, gy * 4.3f, salt + 1) * 0.4f;
                // (none at the middle of the slope's ends, or a break would show there)
                float share = where == null ? 1f : MathF.Max(0f, where[row + x] * 2f - 1f);
                mask[row + x] = at + (noise - 0.5f) * 1.15f * share * MathF.Min(1f, (0.5f - MathF.Abs(at - 0.5f)) * 5f);
            }
        }
    }

    [ThreadStatic] private static float[]? blurScratch;

    /// <summary>
    /// One pass of a box blur, along the rows or down the columns: each texel becomes the mean of the 2r+1 round
    /// it on its line (the line's ends repeat past its edges), kept as a running sum. Down the columns the sums
    /// of all of them are carried side by side, so that memory is read a row at a time: a chunk's masks are most
    /// of what baking its ground costs, and a column at a time they cost five times as much.
    /// </summary>
    private static void BoxBlur(float[] src, float[] dst, int w, int h, int r, bool horizontal)
    {
        float inv = 1f / (r * 2 + 1);
        if (horizontal)
        {
            int last = w - 1;
            for (int y = 0; y < h; y++)
            {
                int row = y * w;
                float sum = 0f;
                for (int k = -r; k <= r; k++) sum += src[row + Math.Clamp(k, 0, last)];
                for (int k = 0; k < w; k++)
                {
                    dst[row + k] = sum * inv;
                    sum += src[row + Math.Min(k + r + 1, last)] - src[row + Math.Max(k - r, 0)];
                }
            }
            return;
        }

        var sums = new float[w];
        int bottom = h - 1;
        for (int k = -r; k <= r; k++)
        {
            int row = Math.Clamp(k, 0, bottom) * w;
            for (int x = 0; x < w; x++) sums[x] += src[row + x];
        }
        for (int k = 0; k < h; k++)
        {
            int row = k * w, add = Math.Min(k + r + 1, bottom) * w, drop = Math.Max(k - r, 0) * w;
            for (int x = 0; x < w; x++)
            {
                dst[row + x] = sums[x] * inv;
                sums[x] += src[add + x] - src[drop + x];
            }
        }
    }
}
