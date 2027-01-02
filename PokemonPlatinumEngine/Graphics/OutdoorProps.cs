using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Street furniture (style guide, "Props"): lamps, mailboxes, planters, benches and signposts as pixel-art
/// sprites on upright cards, and fences as real posts and rails that join up from tile to tile. The sprites are
/// drawn seen from a little above with a one-texel outline, like the characters. No GPU calls.
/// </summary>
internal static class OutdoorProps
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    private static readonly Tone Iron = Tone.Of(62, 84, 86, 100, 128, 124, 40, 54, 62);
    private static readonly Tone Wood = Tone.Of(188, 134, 84, 216, 166, 110, 140, 96, 64);
    private static readonly Tone DarkWood = Tone.Of(124, 84, 58, 156, 110, 76, 92, 62, 48);
    private static readonly Tone FenceWood = Tone.Of(176, 128, 84, 208, 162, 110, 130, 90, 62);
    private static readonly Tone FenceWhite = Tone.Of(240, 236, 226, 252, 250, 244, 196, 196, 210);
    private static readonly Tone WallStone = Tone.Of(176, 172, 170, 198, 194, 190, 124, 120, 130);
    private static readonly Tone WallCap = Tone.Of(214, 210, 204, 232, 230, 224, 160, 156, 162);
    private static readonly Tone Red = Tone.Of(214, 72, 62, 240, 120, 100, 160, 48, 56);
    private static readonly Color LampGlass = Rgb(252, 240, 190);
    private static readonly Color Leaf = Rgb(60, 146, 76);
    private static readonly Color LeafLight = Rgb(106, 196, 98);
    private static readonly Color LeafDark = Rgb(36, 110, 62);

    /// <summary>Height of a street lamp in texels.</summary>
    public const int LampHeight = 78;

    /// <param name="lamplight">Where the lamps' pools and halos go: drawn additively after dark.</param>
    /// <param name="window">The tiles whose props are wanted: a chunk of a streamed map; null for the whole map.</param>
    public static void Add(KitBuilder kit, Map map, MeshBuilder lamplight, TileWindow? window = null)
    {
        var within = window ?? new TileWindow(0, 0, map.Width, map.Height);
        // A copy taken under the list's lock: a chunk bakes on a worker while the story may swap chunks on the main thread
        // (Map.Hide and Reveal), which changes the list meanwhile
        Prop[] props;
        lock (map.Props) props = map.Props.ToArray();
        // Fences and low walls join up with each other; a tile that is both is a wall
        var fenced = new Dictionary<(int, int), bool>();
        foreach (var prop in props)
        {
            if (prop.Type is not (PropType.Fence or PropType.LowWall)) continue;
            for (int y = prop.Y; y < prop.Y + prop.Depth; y++)
                for (int x = prop.X; x < prop.X + prop.Width; x++)
                    fenced[(x, y)] = prop.Type == PropType.LowWall || fenced.GetValueOrDefault((x, y));
        }
        foreach (var ((x, y), wall) in fenced)
            if (within.Contains(x, y)) Fence(kit, map, fenced, x, y, wall);

        // The lamps a town is lit by where its map has none, each on a post of its fences (style guide, "Livelier land", "Street lamps")
        foreach (var light in StreetLights.In(map, within, fenced.Keys, Array.FindAll(props, p => p.Type == PropType.LampPost)))
        {
            kit.Origin = new Vector3(light.X + light.Aside, Relief.At(map, light.X + 0.5f, light.Y + 0.5f), light.Y);
            if (light.Lantern) kit.Sprite(kit.Face("hisui.lantern", Landmarks.LanternWidth, LampHeight, Landmarks.PaintVillageLantern), 16, 16);
            else { StreetLamp(kit, lamplight, Lands.Of(map)); continue; }
            LampLight(kit, lamplight, LampHeight - Landmarks.LanternGlowDepth);
        }

        foreach (var prop in props)
        {
            if (!within.Contains(prop.X, prop.Y)) continue;
            // What stands in a secret base of the Underground is built as the rooms' furniture is (plan 06 · R16a)
            if (prop.Model.StartsWith(UndergroundArt.ModelPrefix, StringComparison.Ordinal))
            {
                UndergroundArt.Build(kit, prop, map);
                continue;
            }
            // An object an Owner has set down in the Johto Safari Zone (plan 38 · EX8)
            if (SafariArt.Builds(prop))
            {
                SafariArt.Build(kit, prop, map);
                continue;
            }
            kit.Origin = new Vector3(prop.X, Relief.At(map, prop.X + prop.Width / 2f, prop.Y + prop.Depth / 2f), prop.Y);
            switch (prop.Type)
            {
                // In Hisui's past a street lamp is a post with a paper lantern (plan 23 · Z17, life), never iron
                case PropType.LampPost when map.ArchitectureAt(prop.X, prop.Y) == Architecture.Hisuian:
                    kit.Sprite(kit.Face("hisui.lantern", Landmarks.LanternWidth, LampHeight, Landmarks.PaintVillageLantern), 16, 16);
                    LampLight(kit, lamplight, LampHeight - Landmarks.LanternGlowDepth);
                    break;
                case PropType.LampPost:
                    StreetLamp(kit, lamplight, Lands.Of(map));
                    break;
                case PropType.Mailbox:
                    kit.Sprite(kit.Face("mailbox", 16, 30, PaintMailbox), 16, 16);
                    break;
                // A café's table out in the street (plan 23 · Z1, Aquacorde's waterfront): a room's tables are its furniture
                case PropType.Table when !map.IsIndoors:
                    for (int i = 0; i < prop.Width; i++)
                        kit.Sprite(kit.Face("cafe_table", 28, 26, PaintCafeTable), 16 + 32 * i, 18);
                    break;
                case PropType.Planter:
                    kit.Sprite(kit.Face("planter", 30, 28, PaintPlanter), 16, 18);
                    break;
                case PropType.Bench when prop.Depth > prop.Width:
                    // Lying north and south: seen from its end
                    kit.Sprite(kit.Face("bench.side", 24, 62, PaintBenchSide), 16, prop.Depth * 32 - 4);
                    break;
                case PropType.Bench:
                    kit.Sprite(kit.Face("bench", 60, 32, PaintBench), prop.Width * 16, 14);
                    break;
                case PropType.CutTree:
                    kit.Sprite(kit.Face("cut_tree", 26, 40, PaintCutTree), 16, 20);
                    break;
                case PropType.CrackedRock:
                    kit.Sprite(kit.Face("cracked_rock", 30, 26, PaintCrackedRock), 16, 19);
                    break;
                case PropType.StrengthBoulder:
                    kit.Sprite(kit.Face("strength_boulder", 30, 30, PaintStrengthBoulder), 16, 20);
                    break;
                case PropType.Boulder:
                {
                    // In water a boulder stands on the bed, a little lower, inside its ring of foam
                    bool inWater = map.GetGroundTile(prop.X, prop.Y) == TileType.Water;
                    bool mirrored = (prop.X * 7 + prop.Y * 3) % 2 == 1;
                    // (in a cave it is of the cave's own stone; style guide, "Caves", "Kinds of cave")
                    CaveStone? hewn = map.IsCave && map.CaveLook == CaveLook.Rock ? CaveKinds.StoneOf(CaveKinds.Of(map)) : null;
                    // (and in the open country of the region's: "Livelier land", "A region's own land")
                    var land = Lands.Of(map);
                    var art = kit.Face(mirrored ? "boulder.mirrored" : "boulder", 36, 30, c => { PaintBoulder(c, mirrored, hewn); if (hewn == null) Lands.Recut(land, c); });
                    kit.Sprite(art, 16, 19, inWater ? -3 : 0);
                    break;
                }
                default:
                    Landmarks.Add(kit, map, prop, lamplight);
                    break;
            }
        }

        for (int ty = within.Y; ty < within.Bottom; ty++)
            for (int tx = within.X; tx < within.Right; tx++)
            {
                if (map.GetGroundTile(tx, ty) != TileType.Signpost || MapStructures.IsWallSign(map, tx, ty)) continue;
                kit.Origin = new Vector3(tx, Relief.At(map, tx + 0.5f, ty + 0.5f), ty);
                // In the Ruins of Alph what is read is a carved stele, not a signboard (plan 20, wave 77)
                if (map.CaveLook == CaveLook.Ruins) kit.Sprite(kit.Face("stele", 32, 36, BuiltArt.PaintStele), 16, 16);
                else if (Lands.Of(map) is { } own) kit.Sprite(kit.Face("signpost", 30, 30, c => PaintSignpost(c, own.Key)), 16, 16);
                else kit.Sprite(kit.Face("signpost", 30, 30, PaintSignpost), 16, 16);
            }
    }

    // ------------------------------------------------------------------ fences

    /// <summary>
    /// How a town fences its yards: in wood, in white-painted wood, or with iron railings; and where that would be plain wood, what a
    /// region has in its place (style guide, "Livelier land", "A region's own land"): bamboo, posts and a rope, a road's steel guard,
    /// a clipped hedge, driftwood hung with flowers.
    /// </summary>
    internal enum FenceKind { Wood, White, Iron, Bamboo, Rope, Guard, Hedge, Garland }

    internal static FenceKind FenceOf(Architecture town, Land? land) => FenceOf(town) is var kind && kind != FenceKind.Wood ? kind : land?.Key switch
    {
        "johto" => FenceKind.Bamboo, "hoenn" => FenceKind.Rope, "unova" => FenceKind.Guard, "kalos" => FenceKind.Hedge, "alola" => FenceKind.Garland, _ => FenceKind.Wood
    };

    internal static FenceKind FenceOf(Architecture town) => town switch
    {
        Architecture.Clapboard or Architecture.Cottage or Architecture.Resort => FenceKind.White,
        Architecture.City or Architecture.Brick or Architecture.Stone or Architecture.Townhouse or Architecture.Harbour
            or Architecture.Seaside or Architecture.Snow or Architecture.Capital or Architecture.Coast => FenceKind.Iron,
        _ => FenceKind.Wood
    };

    /// <summary>
    /// One tile of fence: a post in the middle and a pair of rails toward each neighbouring tile that is fenced
    /// too, so runs, corners and ends all come from the same rule. A low wall is a pier with an arm toward each
    /// such neighbour.
    /// </summary>
    private static void Fence(KitBuilder kit, Map map, Dictionary<(int, int), bool> fenced, int x, int y, bool wall)
    {
        kit.Origin = new Vector3(x, Relief.At(map, x + 0.5f, y + 0.5f), y);
        bool east = Joins(fenced, x, y, 1, 0), west = Joins(fenced, x, y, -1, 0), south = Joins(fenced, x, y, 0, 1), north = Joins(fenced, x, y, 0, -1);
        if (wall)
        {
            kit.Block("lowwall.pier", WallStone, 11, 21, 11, 21, 0, 12);
            kit.Block("lowwall.cap", WallCap, 10, 22, 10, 22, 12, 14);
            if (east) { kit.Block("lowwall.arm", WallStone, 21, 32, 12, 20, 0, 10); kit.Block("lowwall.top", WallCap, 21, 32, 11, 21, 10, 12); }
            if (west) { kit.Block("lowwall.arm", WallStone, 0, 11, 12, 20, 0, 10); kit.Block("lowwall.top", WallCap, 0, 11, 11, 21, 10, 12); }
            if (south) { kit.Block("lowwall.arm", WallStone, 12, 20, 21, 32, 0, 10); kit.Block("lowwall.top", WallCap, 11, 21, 21, 32, 10, 12); }
            if (north) { kit.Block("lowwall.arm", WallStone, 12, 20, 0, 11, 0, 10); kit.Block("lowwall.top", WallCap, 11, 21, 0, 11, 10, 12); }
            return;
        }

        var kind = FenceOf(map.ArchitectureAt(x, y), Lands.Of(map));
        if (kind is not (FenceKind.Wood or FenceKind.White or FenceKind.Iron))
        {
            OwnFence(kit, kind, x, y, east, west, south, north);
            return;
        }
        var tone = kind switch { FenceKind.White => FenceWhite, FenceKind.Iron => Iron, _ => FenceWood };
        string name = kind switch { FenceKind.White => "fence.white", FenceKind.Iron => "fence.iron", _ => "fence.wood" };
        // Iron railings are slighter than a wooden fence, and a little taller
        int half = kind == FenceKind.Iron ? 1 : 2, top = kind == FenceKind.Iron ? 20 : 17;
        int[] rails = kind == FenceKind.Iron ? new[] { 4, 16 } : new[] { 5, 11 };

        kit.Block(name + ".post", tone, 16 - half, 16 + half, 16 - half, 16 + half, 0, top);
        foreach (int railY in rails)
        {
            if (east) kit.Block(name + ".rail", tone, 16 + half, 32, 15, 17, railY, railY + 2);
            if (west) kit.Block(name + ".rail", tone, 0, 16 - half, 15, 17, railY, railY + 2);
            if (south) kit.Block(name + ".rail", tone, 15, 17, 16 + half, 32, railY, railY + 2);
            if (north) kit.Block(name + ".rail", tone, 15, 17, 0, 16 - half, railY, railY + 2);
        }
        if (kind != FenceKind.Iron) return;
        // Bars between the rails, every eight texels along each run
        foreach (int bar in new[] { 4, 12, 20, 28 })
        {
            if (bar > 16 ? east : west) kit.Block(name + ".bar", tone, bar - 1, bar + 1, 15, 17, 6, 16);
            if (bar > 16 ? south : north) kit.Block(name + ".bar", tone, 15, 17, bar - 1, bar + 1, 6, 16);
        }
    }

    private static readonly Tone BambooPole = Tone.Of(178, 178, 98, 214, 210, 132, 126, 126, 72), BambooPost = Tone.Of(118, 86, 62, 154, 118, 86, 82, 58, 48);
    private static readonly Tone DriftPost = Tone.Of(196, 170, 134, 226, 204, 170, 148, 122, 98), RopeTone = Tone.Of(222, 198, 150, 242, 224, 184, 172, 144, 104);
    private static readonly Tone GuardSteel = Tone.Of(196, 204, 214, 230, 236, 242, 138, 148, 164), GuardRed = Tone.Of(222, 74, 62, 250, 132, 108, 158, 44, 48);

    // A region's own fence over one tile: what joins it to each fenced neighbour runs from the middle to that side
    private static void OwnFence(KitBuilder kit, FenceKind kind, int x, int y, bool east, bool west, bool south, bool north)
    {
        // From one place to another along the run, so many texels across it, at a height
        void Run(string part, Tone tone, bool along, float from, float to, float across, float y0, float y1)
        {
            if (along) kit.Block(part, tone, from, to, 16 - across / 2, 16 + across / 2, y0, y1);
            else kit.Block(part, tone, 16 - across / 2, 16 + across / 2, from, to, y0, y1);
        }
        void Each(string part, Tone tone, float across, float y0, float y1)
        {
            if (east) Run(part, tone, true, 18, 32, across, y0, y1);
            if (west) Run(part, tone, true, 0, 14, across, y0, y1);
            if (south) Run(part, tone, false, 18, 32, across, y0, y1);
            if (north) Run(part, tone, false, 0, 14, across, y0, y1);
        }
        switch (kind)
        {
            case FenceKind.Bamboo:
                kit.Block("bamboo.post", BambooPost, 14, 18, 14, 18, 0, 18);
                Each("bamboo.rail", BambooPole, 2, 4, 6); Each("bamboo.rail", BambooPole, 2, 12, 14);
                foreach (int bar in new[] { 3, 9, 23, 29 })
                {
                    if (bar > 16 ? east : west) kit.Block("bamboo.bar", BambooPole, bar - 1, bar + 1, 15, 17, 0, 16);
                    if (bar > 16 ? south : north) kit.Block("bamboo.bar", BambooPole, 15, 17, bar - 1, bar + 1, 0, 16);
                }
                break;
            case FenceKind.Rope:
                kit.Block("rope.post", DriftPost, 14, 18, 14, 18, 0, 16);
                // Two ropes, each hanging a little between posts
                foreach (var (from, to, sag) in new[] { (18f, 25f, 1f), (25f, 32f, 2f) })
                    foreach (int at in new[] { 5, 12 })
                    {
                        if (east) Run("rope.line", RopeTone, true, from, to, 1, at - sag, at - sag + 2);
                        if (west) Run("rope.line", RopeTone, true, 32 - to, 32 - from, 1, at - sag, at - sag + 2);
                        if (south) Run("rope.line", RopeTone, false, from, to, 1, at - sag, at - sag + 2);
                        if (north) Run("rope.line", RopeTone, false, 32 - to, 32 - from, 1, at - sag, at - sag + 2);
                    }
                break;
            case FenceKind.Guard:
                kit.Block("guard.post", GuardSteel, 14, 18, 14, 18, 0, 13);
                Each("guard.rail", GuardSteel, 3, 7, 12);
                if (((x + y) % 2 + 2) % 2 == 0) kit.Block("guard.light", GuardRed, 14, 18, 17, 19, 8, 11);
                break;
            case FenceKind.Hedge:
            {
                // Clipped box: a block of leaves a third of a tile deep, running on from tile to tile
                void Box(float x0, float x1, float z0, float z1)
                {
                    int w = (int)(x1 - x0), d = (int)(z1 - z0);
                    var top = kit.Face($"hedge.top.{w}x{d}", w, d, c => PaintHedge(c, true));
                    var face = kit.Face($"hedge.face.{w}", w, 15, c => PaintHedge(c, false));
                    var side = kit.Face($"hedge.face.{d}", d, 15, c => PaintHedge(c, false));
                    kit.Box(x0, x1, z0, z1, 0, 15, top, face, side, side, face);
                }
                Box(west ? 0 : 10, east ? 32 : 22, 10, 22);
                if (north) Box(10, 22, 0, 10);
                if (south) Box(10, 22, 22, 32);
                break;
            }
            default:
                kit.Block("garland.post", DriftPost, 13, 18, 14, 18, 0, 17);
                Each("garland.rail", DriftPost, 3, 5, 8);
                Each("garland.rope", RopeTone, 1, 12, 13);
                // Flowers on the rope
                foreach (int at in new[] { 4, 10, 22, 28 })
                {
                    var petal = (((x * 3 + y * 5 + at / 6) % 3 + 3) % 3) switch { 0 => GuardRed, 1 => Tone.Of(250, 204, 82, 255, 236, 150, 206, 150, 52), _ => Tone.Of(246, 240, 246, 255, 255, 255, 204, 190, 214) };
                    if (at > 16 ? east : west) kit.Block($"garland.flower{petal.Base.G}", petal, at - 2, at + 2, 14, 18, 10, 14);
                    if (at > 16 ? south : north) kit.Block($"garland.flower{petal.Base.G}", petal, 14, 18, at - 2, at + 2, 10, 14);
                }
                break;
        }
    }

    /// <summary>The top or a face of a clipped hedge: leaves in clumps of two texels, a lit edge along the top and shade at the foot.</summary>
    internal static void PaintHedge(PixelCanvas c, bool top)
    {
        for (int y = 0; y < c.Height; y++)
            for (int x = 0; x < c.Width; x++)
            {
                float leaf = GroundBaker.Rand01(x / 2, y / 2, top ? 2421 : 2422);
                c.SetRaw(x, y, top ? leaf < 0.3f ? Rgb(134, 190, 104) : leaf > 0.86f ? Rgb(74, 136, 80) : Rgb(108, 170, 92)
                    : y < 2 ? Rgb(134, 190, 104) : y > c.Height - 3 ? Rgb(44, 92, 68) : leaf < 0.24f ? Rgb(104, 164, 90) : leaf > 0.7f ? Rgb(54, 110, 72) : Rgb(74, 136, 80));
            }
    }

    /// <summary>
    /// Whether a fenced tile's rails run on to its fenced neighbour. Where the world fences a band two tiles
    /// thick (the edge of Jubilife City's terrace), the two rows run side by side along the band and are not
    /// tied to each other at every tile: rails across a square of four fenced tiles are left out, unless the
    /// band is the longer that way.
    /// </summary>
    internal static bool Joins(Dictionary<(int, int), bool> fenced, int x, int y, int dx, int dy)
    {
        if (!fenced.ContainsKey((x + dx, y + dy))) return false;
        // The side step across the way the rail would run: is there a second row beside this one?
        int sx = dy != 0 ? 1 : 0, sy = dx != 0 ? 1 : 0;
        bool square = fenced.ContainsKey((x + sx, y + sy)) && fenced.ContainsKey((x + dx + sx, y + dy + sy))
            || fenced.ContainsKey((x - sx, y - sy)) && fenced.ContainsKey((x + dx - sx, y + dy - sy));
        if (!square) return true;

        int Run(int ax, int ay)
        {
            int n = 1;
            for (int i = 1; fenced.ContainsKey((x + ax * i, y + ay * i)); i++) n++;
            for (int i = 1; fenced.ContainsKey((x - ax * i, y - ay * i)); i++) n++;
            return n;
        }
        // The band runs the way its fenced tiles go on longest
        return Run(Math.Abs(dx), Math.Abs(dy)) > Run(sx, sy);
    }

    // ------------------------------------------------------------------ light

    /// <summary>A round pool of light at the lamp's foot and a soft halo round its lantern.</summary>
    // A street's lamp as the region has it (style guide, "Livelier land", "A region's own land"), all as tall as one another
    private static void StreetLamp(KitBuilder kit, MeshBuilder lamplight, Land? land)
    {
        var (wide, glow) = LampSize(land?.Key);
        kit.Sprite(kit.Face("lamp", wide, LampHeight, c => PaintLamp(c, land?.Key)), 16, 16);
        LampLight(kit, lamplight, LampHeight - glow);
    }

    /// <summary>How many texels wide a region's street lamp is and how far under its top it shines.</summary>
    internal static (int Wide, int Glow) LampSize(string? land) => land switch { "johto" => (18, 12), "hoenn" => (26, 15), "unova" => (32, 7), "kalos" => (30, 11), "alola" => (20, 8), _ => (16, 9) };

    private static void LampLight(KitBuilder kit, MeshBuilder lamplight, int haloAt = LampHeight - 9)
    {
        // The vertex colour scales the light: the pool is gentler than the glow texture's full strength
        const float pool = 1.9f, halo = 0.62f;
        var poolLevel = new Color(140, 140, 140, 255);
        var haloLevel = new Color(150, 150, 150, 255);
        var foot = kit.Origin + new Vector3(0.5f, 0.03f, 0.5f);
        // (a lamp on a fence's strip of lawn lights the paving before it)
        foreach (var beside in new[] { Vector3.Zero, Vector3.UnitZ, Vector3.UnitX, -Vector3.UnitX })
            if (kit.OnPale?.Invoke(foot.X + beside.X, foot.Z + beside.Z) == true) { poolLevel = kit.LightOn(foot + beside, poolLevel); break; }
        lamplight.Quad(foot + new Vector3(-pool, 0, pool), foot + new Vector3(pool, 0, pool), foot + new Vector3(pool, 0, -pool), foot + new Vector3(-pool, 0, -pool),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), poolLevel, Vector3.UnitY);

        var lantern = kit.At(16, haloAt, 17);
        float up = halo * kit.VS;
        lamplight.Quad(lantern + new Vector3(-halo, -up, 0), lantern + new Vector3(halo, -up, 0), lantern + new Vector3(halo, up, 0), lantern + new Vector3(-halo, up, 0),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), haloLevel, Vector3.UnitZ);
    }

    /// <summary>The light of a small lantern (a bridge's) whose glass is at a point of the kit's tile, in texels: a pool half as wide as a street lamp's and a halo.</summary>
    internal static void LanternLight(KitBuilder kit, MeshBuilder lamplight, float x, float z, float up)
    {
        const float pool = 1.15f, halo = 0.4f;
        var level = new Color(120, 120, 120, 255);
        var foot = kit.Origin + new Vector3(x / 32f, 0.05f, z / 32f);
        lamplight.Quad(foot + new Vector3(-pool, 0, pool), foot + new Vector3(pool, 0, pool), foot + new Vector3(pool, 0, -pool), foot + new Vector3(-pool, 0, -pool),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), level, Vector3.UnitY);
        var glass = kit.At(x, up, z + 1f);
        float high = halo * kit.VS;
        lamplight.Quad(glass + new Vector3(-halo, -high, 0), glass + new Vector3(halo, -high, 0), glass + new Vector3(halo, high, 0), glass + new Vector3(-halo, high, 0),
            new(0, 1), new(1, 1), new(1, 0), new(0, 0), level, Vector3.UnitZ);
    }

    // ------------------------------------------------------------------ sprites

    /// <summary>A street lamp: an iron post on a stepped foot with a four-sided lantern, 16 by 78.</summary>
    public static void PaintLamp(PixelCanvas c)
    {
        // Finial and the lantern's roof
        c.Rect(7, 1, 2, 2, Iron.Base);
        c.HLine(6, 3, 4, Iron.Light);
        c.HLine(5, 4, 6, Iron.Base);
        c.HLine(4, 5, 8, Iron.Dark);

        // Glass between two iron uprights; it burns all night
        c.Rect(5, 6, 6, 8, LampGlass);
        c.VLine(5, 6, 8, Color.White);
        Pix.Lit(c, 5, 6, 6, 8, ArtSheet.PublicLight);
        c.VLine(4, 6, 8, Iron.Base);
        c.VLine(11, 6, 8, Iron.Dark);
        c.HLine(4, 14, 8, Iron.Base);
        c.HLine(5, 15, 6, Iron.Dark);
        c.HLine(6, 16, 4, Iron.Dark);

        // Post with two collars, then the foot
        c.VLine(7, 17, 49, Iron.Light);
        c.VLine(8, 17, 49, Iron.Base);
        foreach (int y in new[] { 26, 58 })
        {
            c.HLine(6, y, 4, Iron.Light);
            c.HLine(6, y + 1, 4, Iron.Dark);
        }
        c.Rect(6, 66, 4, 4, Iron.Base);
        c.VLine(6, 66, 4, Iron.Light);
        c.Rect(5, 70, 6, 4, Iron.Base);
        c.VLine(5, 70, 4, Iron.Light);
        c.VLine(10, 70, 4, Iron.Dark);
        c.Rect(4, 74, 8, 4, Iron.Base);
        c.VLine(4, 74, 4, Iron.Light);
        c.VLine(11, 74, 4, Iron.Dark);
        c.HLine(4, 77, 8, Iron.Dark);
        Pix.Outline(c);
    }

    private static readonly Tone LampSteel = Tone.Of(150, 160, 178, 204, 212, 224, 98, 106, 128), LampNavy = Tone.Of(58, 66, 98, 104, 114, 152, 36, 40, 66), LampTeak = Tone.Of(124, 78, 56, 168, 114, 80, 84, 52, 44);
    private static readonly Tone LampBamboo = Tone.Of(206, 170, 98, 238, 208, 140, 150, 114, 66);

    /// <summary>
    /// A region's own street lamp, <see cref="LampSize"/> by <see cref="LampHeight"/>: a paper lantern under a little roof in Johto's
    /// cities, two glass floats in nets on driftwood in Hoenn, a road's steel mast with two flat heads in Unova, three globes on
    /// scrolled iron in Kalos, a torch of bamboo in Alola; the field's own everywhere else.
    /// </summary>
    internal static void PaintLamp(PixelCanvas c, string? land)
    {
        // A pole of so many texels from one height to another, lit down its left side
        void Pole(int x, int y0, int y1, int wide, Tone t) { c.Rect(x, y0, wide, y1 - y0, t.Base); c.VLine(x, y0, y1 - y0, t.Light); if (wide > 2) c.VLine(x + wide - 1, y0, y1 - y0, t.Dark); }
        void Lit(int x, int y, Color col) { if (c.InBounds(x, y)) c.SetRaw(x, y, col with { A = ArtSheet.PublicLight }); }
        void Globe(int cx, int cy, int r, Color plain, Color bright)
        {
            for (int y = -r; y <= r; y++) for (int x = -r; x <= r; x++) if (x * x + y * y <= r * r + 1) Lit(cx + x, cy + y, x + y < -r / 2 ? bright : plain);
        }
        switch (land)
        {
            case "johto":
                Pole(7, 22, 72, 4, LampTeak); Pole(5, 72, 78, 8, LampTeak); c.HLine(5, 72, 8, LampTeak.Light);
                foreach (int y in new[] { 34, 60 }) { c.HLine(6, y, 6, LampTeak.Light); c.HLine(6, y + 1, 6, LampTeak.Dark); }
                // The paper box in its frame, under a roof that flares
                c.Rect(4, 7, 10, 13, LampTeak.Base);
                for (int y = 8; y < 19; y++) for (int x = 5; x < 13; x++) if (x != 9 && y != 13) Lit(x, y, x == 5 || y == 8 ? Rgb(255, 250, 226) : Rgb(252, 234, 190));
                c.HLine(3, 20, 12, LampTeak.Dark); c.HLine(5, 21, 8, LampTeak.Dark);
                for (int row = 0; row < 5; row++) c.HLine(6 - row, 2 + row, 6 + row * 2, row == 0 ? Rgb(126, 132, 156) : row == 4 ? Rgb(52, 56, 78) : Rgb(86, 92, 118));
                c.Rect(8, 1, 2, 1, Rgb(126, 132, 156));
                break;
            case "hoenn":
                Pole(11, 4, 78, 4, DriftPost); c.Rect(10, 1, 6, 3, DriftPost.Light); c.Rect(9, 74, 8, 4, DriftPost.Dark);
                foreach (int y in new[] { 30, 31, 56, 57 }) c.HLine(11, y, 4, y % 2 == 0 ? RopeTone.Light : RopeTone.Dark);
                c.HLine(3, 6, 20, DriftPost.Light); c.HLine(3, 7, 20, DriftPost.Dark);
                foreach (int x in new[] { 5, 20 })
                {
                    c.VLine(x, 8, 2, RopeTone.Base);
                    Globe(x, 14, 4, Rgb(206, 240, 206), Rgb(246, 255, 238));
                    // (the net round the glass)
                    c.HLine(x - 4, 14, 9, RopeTone.Dark); c.HLine(x - 4, 15, 9, RopeTone.Dark);
                    c.Rect(x - 1, 8, 3, 2, RopeTone.Dark); c.Rect(x - 1, 19, 2, 3, RopeTone.Base);
                }
                break;
            case "unova":
                Pole(15, 4, 72, 2, LampSteel); c.VLine(16, 4, 68, LampSteel.Dark); Pole(14, 40, 72, 4, LampSteel); Pole(12, 72, 78, 8, Tone.Of(172, 170, 178));
                c.Rect(14, 48, 4, 3, GuardRed.Base);
                c.HLine(4, 4, 24, LampSteel.Light); c.HLine(4, 5, 24, LampSteel.Dark);
                foreach (int x in new[] { 1, 20 })
                {
                    c.Rect(x, 3, 11, 3, LampSteel.Base); c.HLine(x, 2, 11, LampSteel.Light); c.HLine(x, 5, 11, LampSteel.Dark);
                    for (int k = 1; k < 10; k++) { Lit(x + k, 6, Rgb(246, 250, 255)); Lit(x + k, 7, Rgb(222, 236, 255)); }
                }
                break;
            case "kalos":
                Pole(13, 16, 70, 3, LampNavy);
                foreach (int y in new[] { 26, 50, 62 }) { c.HLine(12, y, 5, LampNavy.Light); c.HLine(12, y + 1, 5, LampNavy.Dark); }
                Pole(11, 66, 72, 7, LampNavy); Pole(9, 72, 78, 11, LampNavy); c.HLine(9, 72, 11, LampNavy.Light);
                // Two arms that curl up to a globe each, and one globe over the middle
                foreach (int way in new[] { -1, 1 })
                    foreach (var (dx, y) in new[] { (1, 24), (2, 24), (3, 24), (4, 23), (5, 23), (6, 22), (7, 21), (8, 20), (8, 19), (3, 21), (4, 20), (3, 19) }) { c.SetRaw(14 + way * dx, y, LampNavy.Light); c.SetRaw(14 + way * dx, y + 1, LampNavy.Dark); }
                foreach (int x in new[] { 6, 22 }) { Globe(x, 14, 4, Rgb(255, 240, 206), Rgb(255, 253, 240)); c.HLine(x - 2, 18, 5, LampNavy.Light); c.HLine(x - 1, 9, 3, LampNavy.Base); }
                Globe(14, 7, 5, Rgb(255, 240, 206), Rgb(255, 253, 240)); c.HLine(11, 13, 7, LampNavy.Light); c.HLine(12, 14, 5, LampNavy.Base); c.HLine(12, 15, 5, LampNavy.Dark); c.Rect(13, 0, 3, 2, LampNavy.Base);
                break;
            case "alola":
                Pole(8, 18, 78, 4, LampBamboo);
                foreach (int y in new[] { 28, 40, 52, 64 }) { c.HLine(7, y, 6, LampBamboo.Light); c.HLine(7, y + 1, 6, LampBamboo.Dark); }
                // A woven bowl with a round flame of glass in it, and leaves tied under it
                for (int row = 0; row < 8; row++) for (int x = 3 + row / 2; x < 17 - row / 2; x++) c.SetRaw(x, 10 + row, row == 0 ? LampBamboo.Light : (x + row) % 3 == 0 ? LampBamboo.Dark : LampBamboo.Base);
                foreach (var (y, from, wide) in new[] { (0, 9, 1), (1, 9, 2), (2, 8, 3), (3, 8, 4), (4, 7, 6), (5, 6, 8), (6, 6, 8), (7, 5, 10), (8, 5, 10), (9, 6, 8) })
                    for (int k = 0; k < wide; k++) Lit(from + k, y, k > 1 && k < wide - 2 && y > 4 ? Rgb(255, 246, 190) : Rgb(255, 196, 92));
                foreach (var (x, y, lean) in new[] { (6, 18, -1), (12, 18, 1), (9, 19, 0) }) for (int k = 0; k < 6; k++) { c.SetRaw(x + lean * k / 2, y + k, k < 2 ? Rgb(126, 200, 96) : Rgb(72, 150, 80)); c.SetRaw(x + 1 + lean * k / 2, y + k, Rgb(48, 112, 72)); }
                break;
            default:
                PaintLamp(c);
                return;
        }
        Pix.Outline(c);
    }

    /// <summary>A red mailbox on a wooden post, with its flag up, 16 by 30.</summary>
    public static void PaintMailbox(PixelCanvas c)
    {
        // Post
        c.Rect(7, 14, 3, 16, DarkWood.Base);
        c.VLine(7, 14, 16, DarkWood.Light);
        c.VLine(9, 14, 16, DarkWood.Dark);

        // The box, rounded on top, with its door and slot
        c.Rect(3, 4, 10, 1, Red.Light);
        c.Rect(2, 5, 12, 9, Red.Base);
        c.VLine(2, 5, 9, Red.Light);
        c.VLine(13, 5, 9, Red.Dark);
        c.HLine(2, 13, 12, Red.Dark);
        Pix.Border(c, 4, 6, 8, 6, Red.Dark);
        c.HLine(5, 8, 6, Rgb(52, 44, 62));

        // Flag
        c.VLine(13, 1, 4, DarkWood.Dark);
        c.Rect(10, 1, 3, 2, Rgb(250, 210, 76));
        Pix.Outline(c);
    }

    /// <summary>A wooden tub with a clipped bush in flower, 30 by 28.</summary>
    /// <summary>
    /// A café's table in the street (plan 23 · Z1; style guide, "Props"): a round cream top with its rim in shade, a cup
    /// on it, on a dark iron stem and a cross of a foot.
    /// </summary>
    public static void PaintCafeTable(PixelCanvas c)
    {
        var top = Tone.Of(232, 222, 198, 248, 242, 226, 196, 182, 156);
        const float cx = 14f, cy = 6f, rx = 12.5f, ry = 5.5f;
        for (int y = 0; y <= 12; y++)
            for (int x = 1; x <= 27; x++)
            {
                float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                float r = u * u + v * v;
                if (r > 1f) continue;
                c.Set(x, y, r > 0.72f && v > 0f ? top.Dark : u + v < -0.6f ? top.Light : top.Base);
            }
        // The rim's edge, a texel of shade under the top
        for (int x = 4; x <= 24; x++) c.Set(x, 12, top.Dark);
        // A cup and its saucer
        c.Rect(15, 3, 4, 3, Rgb(250, 250, 250));
        c.Rect(19, 4, 1, 1, Rgb(250, 250, 250));
        c.HLine(14, 6, 6, Rgb(214, 214, 220));
        // The stem and the foot
        c.Rect(13, 13, 3, 10, Iron.Base);
        c.Rect(13, 13, 1, 10, Iron.Light);
        c.HLine(7, 23, 15, Iron.Dark);
        c.HLine(8, 24, 13, Iron.Dark);
    }

    public static void PaintPlanter(PixelCanvas c)
    {
        // The bush: a round clump in three greens, lightest on the upper left
        const float cx = 15f, cy = 9f, rx = 12f, ry = 8f;
        for (int y = 1; y <= 17; y++)
            for (int x = 2; x <= 27; x++)
            {
                float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                if (u * u + v * v > 1f) continue;
                c.Set(x, y, u + v < -0.45f ? LeafLight : u + v > 0.5f ? LeafDark : Leaf);
            }
        (int X, int Y, Color Col)[] blossoms =
        {
            (7, 5, Rgb(236, 84, 96)), (13, 3, Rgb(252, 252, 252)), (19, 5, Rgb(250, 210, 76)), (10, 9, Rgb(252, 252, 252)),
            (22, 10, Rgb(236, 84, 96)), (16, 11, Rgb(250, 210, 76)), (5, 10, Rgb(250, 210, 76))
        };
        foreach (var (x, y, col) in blossoms) c.Rect(x, y, 2, 2, col);

        // The tub: staves narrowing toward the foot, a pale rim and two iron bands
        for (int y = 16; y <= 26; y++)
        {
            int inset = (y - 16) / 4;
            for (int x = 4 + inset; x <= 25 - inset; x++)
                c.Set(x, y, (x - 4) % 4 == 3 ? Wood.Dark : x == 4 + inset ? Wood.Light : Wood.Base);
        }
        c.HLine(3, 15, 24, Wood.Light);
        c.HLine(4, 18, 22, Iron.Dark);
        c.HLine(5, 24, 20, Iron.Dark);
        Pix.Outline(c);
    }

    /// <summary>A park bench two tiles wide: slatted back and seat on iron ends, 60 by 32.</summary>
    public static void PaintBench(PixelCanvas c)
    {
        // Iron uprights behind the back, then three slats
        c.Rect(8, 2, 2, 14, Iron.Base);
        c.Rect(50, 2, 2, 14, Iron.Base);
        foreach (int y in new[] { 3, 7, 11 })
        {
            c.Rect(4, y, 52, 3, Wood.Base);
            c.HLine(4, y, 52, Wood.Light);
            c.HLine(4, y + 2, 52, Wood.Dark);
        }

        // The seat seen from above: two planks, lit, with a dark front edge
        foreach (int y in new[] { 16, 19 })
        {
            c.Rect(3, y, 54, 3, Wood.Light);
            c.HLine(3, y + 2, 54, Wood.Base);
        }
        c.HLine(3, 22, 54, Wood.Dark);

        // Arm rests and legs
        foreach (int x in new[] { 2, 55 })
        {
            c.Rect(x, 13, 3, 3, Iron.Light);
            c.Rect(x, 16, 3, 7, Iron.Base);
        }
        foreach (int x in new[] { 6, 51 })
        {
            c.Rect(x, 23, 3, 7, Iron.Base);
            c.VLine(x, 23, 7, Iron.Light);
            c.HLine(x - 1, 30, 5, Iron.Dark);
        }
        Pix.Outline(c);
    }

    /// <summary>
    /// A park bench lying north and south, seen from above its southern end, 24 by 62: the seat's slats running
    /// away from the eye, the back along its west side, iron ends.
    /// </summary>
    public static void PaintBenchSide(PixelCanvas c)
    {
        // The back: a dark rail along the west side
        c.Rect(2, 4, 4, 50, Wood.Dark);
        c.VLine(2, 4, 50, Wood.Base);
        // The seat: three slats lengthwise
        foreach (int x in new[] { 7, 11, 15 })
        {
            c.Rect(x, 6, 3, 48, Wood.Light);
            c.VLine(x + 2, 6, 48, Wood.Base);
        }
        c.VLine(18, 6, 48, Wood.Dark);
        // Iron ends and legs
        foreach (int y in new[] { 3, 52 })
        {
            c.Rect(2, y, 18, 3, Iron.Base);
            c.HLine(2, y, 18, Iron.Light);
        }
        foreach (int x in new[] { 3, 16 })
        {
            c.Rect(x, 55, 3, 6, Iron.Base);
            c.HLine(x - 1, 61, 5, Iron.Dark);
        }
        Pix.Outline(c);
    }

    /// <summary>The card an item's ball is painted on, and the ball's width on it (style guide, "Props").</summary>
    public const int ItemBallCard = 20, ItemBallSize = 18;

    /// <summary>
    /// An item lying on the ground: a Poké Ball 18 texels across on a card of 20 by 20. Red above with a lighter
    /// crescent on the upper left and a darker edge on the right, white below with its lower right in shade, a
    /// band two texels high across the middle and on it a white button in a ring of the band's colour.
    /// </summary>
    public static void PaintItemBall(PixelCanvas c)
    {
        var red = Rgb(218, 62, 58);
        var redLight = Rgb(244, 120, 104);
        var redDark = Rgb(170, 42, 56);
        var white = Rgb(240, 240, 236);
        var whiteShade = Rgb(198, 200, 214);
        var band = Rgb(58, 52, 72);

        const float middle = ItemBallCard / 2f, radius = ItemBallSize / 2f;
        for (int y = 0; y < ItemBallCard; y++)
            for (int x = 0; x < ItemBallCard; x++)
            {
                float u = (x + 0.5f - middle) / radius, v = (y + 0.5f - middle) / radius;
                if (u * u + v * v > 1f) continue;
                // The band is the two rows either side of the middle
                if (y == ItemBallCard / 2 - 1 || y == ItemBallCard / 2) c.Set(x, y, band);
                else if (v < 0f) c.Set(x, y, u + v * 1.1f < -0.72f ? redLight : u > 0.55f ? redDark : red);
                else c.Set(x, y, u + v > 0.62f ? whiteShade : white);
            }

        // The button: a ring of the band's colour, six texels across, round a white middle of four
        Pix.Disc(c, ItemBallCard / 2 - 3, ItemBallCard / 2 - 3, 6, band);
        Pix.Disc(c, ItemBallCard / 2 - 2, ItemBallCard / 2 - 2, 4, white);
        Pix.Outline(c);
    }

    /// <summary>
    /// A boulder with a smaller stone at its foot, 36 by 30: three flat shades, lightest on the upper left, with a
    /// crack running down from the top.
    /// </summary>
    public static void PaintBoulder(PixelCanvas c, bool mirrored, CaveStone? stone = null)
    {
        var light = stone?.FaceLit ?? Rgb(196, 192, 190);
        var mid = stone?.Face ?? Rgb(150, 146, 150);
        var dark = stone?.FaceDeep ?? Rgb(104, 100, 112);

        void Stone(float cx, float cy, float rx, float ry, float flatBelow)
        {
            for (int y = (int)(cy - ry); y <= (int)MathF.Min(cy + ry, flatBelow); y++)
                for (int x = (int)(cx - rx); x <= (int)(cx + rx); x++)
                {
                    float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                    if (u * u + v * v > 1f) continue;
                    c.Set(x, y, u + v * 1.2f < -0.4f ? light : u + v * 0.8f > 0.5f || v > 0.62f ? dark : mid);
                }
        }
        Stone(15f, 15f, 13f, 12f, 27f);
        Stone(28f, 23f, 6f, 5f, 27f);

        // The crack: short straight runs stepping to one side
        var crack = stone?.FaceCrack ?? Rgb(74, 70, 86);
        int x0 = 17;
        for (int y = 5; y <= 17; y++)
        {
            if (y is 9 or 13) x0++;
            c.Set(x0, y, crack);
            if (y is 9 or 13) c.Set(x0 - 1, y, crack);
        }
        if (mirrored) c.MirrorHorizontal();
        Pix.Outline(c);
    }

    /// <summary>
    /// The small tree that Cut removes, 26 by 40: a thin trunk and a round crown in the tall grass's greens, so
    /// it reads as a sapling beside the forest's trees.
    /// </summary>
    public static void PaintCutTree(PixelCanvas c)
    {
        var bark = Rgb(116, 80, 54);
        var barkDark = Rgb(86, 58, 42);
        var deep = Rgb(36, 110, 62);
        var leaf = Rgb(62, 150, 78);
        var light = Rgb(106, 196, 98);
        var tip = Rgb(170, 232, 130);

        c.Rect(11, 24, 4, 15, bark);
        c.VLine(14, 24, 15, barkDark);
        c.HLine(9, 38, 8, barkDark);

        // The crown: three clumps, each lit from the upper left
        void Clump(float cx, float cy, float rx, float ry)
        {
            for (int y = (int)(cy - ry); y <= (int)(cy + ry); y++)
                for (int x = (int)(cx - rx); x <= (int)(cx + rx); x++)
                {
                    float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry;
                    if (u * u + v * v > 1f) continue;
                    c.Set(x, y, u + v < -0.7f ? light : u + v > 0.55f ? deep : leaf);
                }
        }
        Clump(13f, 16f, 11f, 10f);
        Clump(8f, 11f, 6f, 6f);
        Clump(17f, 9f, 7f, 7f);
        c.HLine(5, 7, 3, tip);
        c.HLine(14, 3, 4, tip);
        Pix.Outline(c);
    }

    /// <summary>
    /// The rock that Rock Smash breaks, 30 by 26: brown where the boulders are grey, and split by cracks that
    /// run right across it.
    /// </summary>
    public static void PaintCrackedRock(PixelCanvas c)
    {
        var light = Rgb(204, 168, 126);
        var mid = Rgb(168, 128, 92);
        var dark = Rgb(122, 90, 70);
        var crack = Rgb(78, 56, 50);
        for (int y = 2; y <= 23; y++)
            for (int x = 1; x <= 28; x++)
            {
                float u = (x + 0.5f - 15f) / 14f, v = (y + 0.5f - 14f) / 12f;
                if (u * u + v * v > 1f || y > 23) continue;
                c.Set(x, y, u + v * 1.2f < -0.4f ? light : u + v * 0.8f > 0.5f || v > 0.6f ? dark : mid);
            }

        // Two cracks from the top that meet, and one branching off toward the foot
        int x0 = 11;
        for (int y = 3; y <= 13; y++)
        {
            if (y is 6 or 10) x0++;
            c.Set(x0, y, crack);
        }
        int x1 = 20;
        for (int y = 4; y <= 13; y++)
        {
            if (y is 7 or 9 or 12) x1--;
            c.Set(x1, y, crack);
        }
        for (int y = 13; y <= 21; y++) c.Set(15 + (y - 13) / 3, y, crack);
        c.HLine(7, 16, 4, crack);
        Pix.Outline(c);
    }

    /// <summary>
    /// A heap of broken stone, 30 by 20 (style guide, "Rubble"): three slabs leaning on one another in the cave rock's
    /// tones, the largest with two strokes of the painting it was part of.
    /// </summary>
    public static void PaintRubble(PixelCanvas c)
    {
        var light = Rgb(150, 138, 150);
        var mid = Rgb(118, 106, 122);
        var dark = Rgb(84, 74, 92);
        var edge = Rgb(58, 50, 66);
        var ochre = Rgb(196, 108, 64);

        // A slab: a slanted four-sided piece, lit along its top and shaded along its foot
        void Slab(int x0, int y0, int w, int h, int lean)
        {
            for (int y = 0; y < h; y++)
            {
                int shift = lean * (h - 1 - y) / Math.Max(1, h - 1);
                for (int x = 0; x < w; x++)
                    c.Set(x0 + x + shift, y0 + y, y == 0 ? light : y >= h - 2 || x >= w - 2 ? dark : mid);
            }
        }

        // The small one behind on the right, the tall one on the left, the broad one lying across the front
        Slab(18, 5, 8, 9, -2);
        Slab(3, 2, 11, 12, 3);
        Slab(8, 10, 17, 8, 2);
        // What is left of the painting on the tall slab: two strokes that met at a point
        for (int i = 0; i < 5; i++) c.Set(8 + i, 9 - i, ochre);
        c.HLine(9, 10, 4, ochre);
        // A crack across the broad slab, and chips at its foot
        for (int i = 0; i < 6; i++) c.Set(14 + i, 12 + i / 2, edge);
        c.Set(4, 17, mid);
        c.Set(5, 18, dark);
        c.Set(26, 17, mid);
        Pix.Outline(c);
    }

    /// <summary>
    /// A carved wall of the Ruins of Alph, 32 by 52 (style guide, "A carved wall of the Ruins of Alph"): the cave
    /// painting's slab in the Ruins' sandstone with its head squared off, carved with four rows of small signs of a script
    /// that is no letters of ours. The drawing is our own.
    /// </summary>
    public static void PaintUnownWall(PixelCanvas c)
    {
        var light = Rgb(176, 150, 112);
        var mid = Rgb(146, 122, 90);
        var dark = Rgb(108, 88, 66);
        var edge = Rgb(72, 58, 44);
        var cut = Rgb(88, 70, 52);
        var lip = Rgb(198, 176, 138);

        // The slab: a whole tile across but for its outline, its head squared off with its corners knocked back, lit
        // along its top and its left side and shaded down its right
        for (int y = 1; y <= 50; y++)
        {
            int corner = y switch { 1 => 2, 2 => 1, _ => 0 };
            int x0 = 1 + corner, x1 = 30 - corner;
            for (int x = x0; x <= x1; x++)
                c.Set(x, y, x >= x1 - 1 ? dark : x <= x0 + 1 || y <= 2 ? light : mid);
        }
        // The course it stands on, under a joint
        c.Rect(1, 45, 30, 6, dark);
        c.HLine(1, 44, 30, edge);
        c.HLine(2, 45, 27, mid);

        // Four rows of four carved signs, each a few strokes cut in shadow with their lower lip in light
        void Cut(int x, int y)
        {
            c.Set(x, y, cut);
            if (y + 1 <= 42) c.Set(x, y + 1, lip);
        }
        for (int row = 0; row < 4; row++)
            for (int col = 0; col < 4; col++)
            {
                int x = 5 + col * 6, y = 6 + row * 9;
                // (each row the signs of the one above it turned on by one, so no column repeats)
                switch ((col + row * 3) % 4)
                {
                    case 0: // a ring with a tick
                        Cut(x + 1, y); Cut(x + 2, y); Cut(x, y + 1); Cut(x + 3, y + 1); Cut(x, y + 2); Cut(x + 3, y + 2);
                        Cut(x + 1, y + 3); Cut(x + 2, y + 3); Cut(x + 2, y + 4); Cut(x + 2, y + 5);
                        break;
                    case 1: // two bars and a stem
                        for (int i = 0; i < 4; i++) { Cut(x + i, y); Cut(x + i, y + 4); }
                        Cut(x + 1, y + 1); Cut(x + 1, y + 2); Cut(x + 1, y + 3);
                        break;
                    case 2: // a cross with a foot
                        for (int i = 0; i < 4; i++) Cut(x + i, y + 2);
                        for (int i = 0; i < 6; i++) Cut(x + 2, y + i);
                        Cut(x + 3, y + 5);
                        break;
                    default: // a hook
                        for (int i = 0; i < 5; i++) Cut(x, y + i);
                        Cut(x + 1, y); Cut(x + 2, y); Cut(x + 3, y + 1); Cut(x + 3, y + 2); Cut(x + 2, y + 2);
                        break;
                }
            }
        Pix.Outline(c);
    }

    /// <summary>
    /// The cave painting, 32 by 52 (style guide, "The cave painting"): one upright slab with a rounded head in the
    /// rubble's tones, a darker course at its foot, and the painting in ochre and chalk: a ring with three marks round
    /// it in a triangle, and under them two beasts face to face. The drawing is our own.
    /// </summary>
    public static void PaintCavePainting(PixelCanvas c)
    {
        var light = Rgb(150, 138, 150);
        var mid = Rgb(118, 106, 122);
        var dark = Rgb(84, 74, 92);
        var edge = Rgb(58, 50, 66);
        var ochre = Rgb(196, 108, 64);
        var chalk = Rgb(222, 210, 196);

        // The slab: a whole tile across but for its outline, its head rounded, lit along its top and its left side and
        // shaded down its right
        for (int y = 1; y <= 50; y++)
        {
            int cut = y switch { 1 => 6, 2 => 4, 3 => 3, 4 => 2, 5 or 6 => 1, _ => 0 };
            int x0 = 1 + cut, x1 = 30 - cut;
            for (int x = x0; x <= x1; x++)
                c.Set(x, y, x >= x1 - 1 ? dark : x <= x0 + 1 || y <= 2 ? light : mid);
        }
        // The course it stands on, under a joint
        c.Rect(1, 45, 30, 6, dark);
        c.HLine(1, 44, 30, edge);
        c.HLine(2, 45, 27, mid);
        // Two cracks, down from the head and up from the foot
        for (int i = 0; i < 6; i++) c.Set(25 - i / 2, 5 + i, edge);
        for (int i = 0; i < 5; i++) c.Set(4 + i, 43 - i / 2, edge);

        // The greater light: a ring, and its heart
        for (int y = 11; y <= 23; y++)
            for (int x = 10; x <= 22; x++)
            {
                float u = x + 0.5f - 16f, v = y + 0.5f - 17f;
                float d = u * u + v * v;
                if (d <= 5.3f * 5.3f && d >= 3.7f * 3.7f) c.Set(x, y, chalk);
            }
        c.Rect(15, 16, 2, 2, ochre);
        // The three points of light round it, in a triangle
        c.Rect(15, 6, 2, 3, ochre);
        c.HLine(14, 7, 4, ochre);
        c.HLine(6, 24, 3, ochre);
        c.VLine(7, 23, 3, ochre);
        c.HLine(23, 24, 3, ochre);
        c.VLine(24, 23, 3, ochre);

        // The two beasts under them, face to face: a body, two legs, a neck and a head toward the other, a fin, a tail
        void Beast(Color paint, bool mirrored)
        {
            int X(int x) => mirrored ? 31 - x : x;
            void Row(int from, int to, int y) { for (int x = from; x <= to; x++) c.Set(X(x), y, paint); }
            void Column(int x, int from, int to) { for (int y = from; y <= to; y++) c.Set(X(x), y, paint); }
            Row(4, 11, 34);
            Row(4, 11, 35);
            Column(5, 36, 39);
            Column(10, 36, 39);
            Column(11, 31, 33);
            Row(11, 13, 30);
            Row(11, 13, 31);
            c.Set(X(6), 33, paint);
            c.Set(X(7), 32, paint);
            c.Set(X(8), 33, paint);
            c.Set(X(3), 33, paint);
            c.Set(X(3), 32, paint);
        }
        Beast(ochre, false);
        Beast(chalk, true);
        // The line they stand on
        c.HLine(4, 41, 24, dark);
        Pix.Outline(c);
    }

    /// <summary>
    /// The boulder that Strength pushes, 30 by 30: one round stone, smooth where the others are broken, with a
    /// ring of highlight on its upper left and a single dimple.
    /// </summary>
    public static void PaintStrengthBoulder(PixelCanvas c)
    {
        var light = Rgb(214, 210, 204);
        var mid = Rgb(164, 160, 162);
        var dark = Rgb(112, 108, 122);
        for (int y = 1; y <= 28; y++)
            for (int x = 1; x <= 28; x++)
            {
                float u = (x + 0.5f - 15f) / 14f, v = (y + 0.5f - 15f) / 14f;
                float d = u * u + v * v;
                if (d > 1f) continue;
                c.Set(x, y, u + v < -0.75f ? light : u + v > 0.5f || d > 0.86f && u + v > -0.2f ? dark : mid);
            }
        // The dimple, and the glint that makes it round
        c.Rect(17, 16, 3, 2, dark);
        c.HLine(17, 18, 3, light);
        c.Rect(8, 7, 3, 2, Rgb(244, 242, 238));
        Pix.Outline(c);
    }

    /// <summary>
    /// The Magma Stone, 30 by 28 (style guide, "The Magma Stone"): a squat lump of the lava pool's crust, flat where it
    /// sits, split by three cracks that glow as the pool's do, with an ember where they meet.
    /// </summary>
    public static void PaintMagmaStone(PixelCanvas c)
    {
        var light = Rgb(90, 70, 70);
        var mid = Rgb(60, 46, 50);
        var dark = Rgb(40, 32, 40);
        var lip = Rgb(150, 44, 30);
        var glow = Rgb(222, 94, 36);
        var heart = Rgb(250, 158, 50);
        var ember = Rgb(255, 224, 118);

        // The lump: an ellipse broader than tall, cut flat along its foot
        for (int y = 2; y <= 26; y++)
            for (int x = 1; x <= 28; x++)
            {
                float u = (x + 0.5f - 15f) / 14f, v = (y + 0.5f - 16f) / 13.5f;
                float d = u * u + v * v;
                if (d > 1f || y > 25) continue;
                c.Set(x, y, u + v < -0.7f ? light : u + v > 0.55f || y >= 24 || d > 0.84f && u + v > -0.1f ? dark : mid);
            }

        // A crack: lips of deep red either side of a line of glow, with its heart along the middle of its run
        void Crack((int X, int Y)[] run)
        {
            foreach (var (x, y) in run)
            {
                if (c.Get(x - 1, y).A > 0) c.Set(x - 1, y, lip);
                if (c.Get(x + 1, y).A > 0) c.Set(x + 1, y, lip);
            }
            for (int i = 0; i < run.Length; i++)
                c.Set(run[i].X, run[i].Y, i > 0 && i < run.Length - 1 ? heart : glow);
        }

        // Down from the crown, out to the left shoulder and out to the right foot: they meet a little above the middle
        Crack(new[] { (14, 4), (14, 5), (15, 6), (15, 7), (14, 8), (14, 9), (15, 10), (15, 11), (15, 12) });
        Crack(new[] { (4, 15), (5, 15), (6, 14), (7, 14), (8, 13), (9, 13), (10, 13), (11, 12), (12, 12), (13, 12), (14, 12) });
        Crack(new[] { (16, 13), (17, 14), (18, 14), (19, 15), (20, 16), (21, 17), (22, 17), (23, 18), (24, 19), (24, 20), (25, 21) });
        c.Rect(14, 12, 3, 2, ember);
        c.Set(15, 11, heart);
        c.Set(13, 13, heart);
        c.Set(17, 14, heart);
        Pix.Outline(c);
    }

    /// <summary>A wooden notice board on two posts, 30 by 30.</summary>
    public static void PaintSignpost(PixelCanvas c) => PaintSignpost(c, null);

    /// <summary>A signpost as a region has it: under a little roof in Johto, a road's green plate in Unova, white in an iron frame in Kalos, pale wood with a flower in Alola, red wood in Hoenn.</summary>
    internal static void PaintSignpost(PixelCanvas c, string? land)
    {
        if (land is not (null or "kanto"))
        {
            var (post, board, plate, line) = land switch
            {
                "johto" => (Tone.Of(110, 80, 60), Tone.Of(110, 80, 60), Tone.Of(232, 216, 178), Rgb(74, 56, 52)),
                "unova" => (Tone.Of(170, 180, 194), Tone.Of(232, 238, 240), Tone.Of(56, 132, 98), Rgb(240, 246, 244)),
                "kalos" => (Tone.Of(74, 78, 98), Tone.Of(74, 78, 98), Tone.Of(246, 242, 232), Rgb(96, 100, 130)),
                "alola" => (Tone.Of(202, 170, 126), Tone.Of(202, 170, 126), Tone.Of(238, 218, 178), Rgb(140, 96, 70)),
                _ => (Tone.Of(158, 88, 62), Tone.Of(158, 88, 62), Tone.Of(238, 206, 156), Rgb(128, 66, 52))
            };
            foreach (int x in new[] { 6, 21 })
            {
                c.Rect(x, 16, 3, 14, post.Base);
                c.VLine(x, 16, 14, post.Light);
                c.VLine(x + 2, 16, 14, post.Dark);
            }
            Pix.Raised(c, 1, 4, 28, 15, board);
            Pix.Raised(c, 3, 6, 24, 11, plate);
            c.HLine(6, 9, 18, line);
            c.HLine(6, 11, 14, line);
            c.HLine(6, 13, 9, line);
            if (land == "johto")
                for (int row = 0; row < 5; row++) c.HLine(4 - row, row, 22 + row * 2, row == 0 ? Rgb(126, 132, 156) : row == 4 ? Rgb(52, 56, 78) : Rgb(86, 92, 118));
            else if (land == "kalos") { c.HLine(10, 1, 10, post.Base); c.Rect(8, 2, 2, 2, post.Base); c.Rect(20, 2, 2, 2, post.Base); c.Rect(14, 0, 2, 2, post.Light); }
            else if (land == "alola") { c.Rect(22, 2, 5, 5, Rgb(236, 82, 104)); c.Rect(24, 1, 1, 7, Rgb(255, 146, 158)); c.Rect(21, 4, 7, 1, Rgb(255, 146, 158)); c.Rect(24, 4, 1, 1, Rgb(255, 226, 120)); }
            else if (land == "unova") { c.Rect(22, 8, 1, 7, line); c.Rect(21, 9, 3, 1, line); }
            Pix.Outline(c);
            return;
        }
        foreach (int x in new[] { 6, 21 })
        {
            c.Rect(x, 16, 3, 14, DarkWood.Base);
            c.VLine(x, 16, 14, DarkWood.Light);
            c.VLine(x + 2, 16, 14, DarkWood.Dark);
        }
        Pix.Raised(c, 1, 2, 28, 16, DarkWood);
        Pix.Raised(c, 3, 4, 24, 12, Tone.Of(226, 196, 140));
        var ink = Rgb(124, 84, 58);
        c.HLine(6, 7, 18, ink);
        c.HLine(6, 10, 14, ink);
        c.HLine(6, 13, 9, ink);
        Pix.Outline(c);
    }

    // ---- Plan 19 · K4, part b: things of Kanto's story (style guide, "Obstacles" and what follows it)

    /// <summary>An electric gate, 32 by 30: two steel posts with a lamp on each cap and three beams between them.</summary>
    public static void PaintElectricGate(PixelCanvas c)
    {
        var steel = Rgb(70, 72, 84);
        var lit = Rgb(112, 116, 130);
        var cap = Rgb(150, 154, 168);
        var lamp = Rgb(250, 214, 64);
        var core = Rgb(255, 246, 180);
        var glow = Rgb(246, 206, 60);
        var spark = Rgb(255, 255, 224);
        foreach (int x in new[] { 1, 26 })
        {
            c.Rect(x, 8, 5, 22, steel);
            c.VLine(x, 8, 22, lit);
            c.Rect(x - 1, 6, 7, 3, cap);
            c.Rect(x + 1, 4, 3, 2, lamp);
        }
        foreach (int y in new[] { 12, 18, 24 })
        {
            c.HLine(6, y - 1, 20, glow);
            c.HLine(6, y, 20, core);
            c.HLine(6, y + 1, 20, glow);
            c.Set(6, y, spark);
            c.Set(25, y, spark);
            c.Set(7, y - 2, spark);
            c.Set(24, y + 2, spark);
        }
        Pix.Outline(c);
    }

    /// <summary>A fossil in its stone, 24 by 16: the Dome Fossil's ribbed half disc or the Helix Fossil's spiral.</summary>
    public static void PaintFossil(PixelCanvas c, bool helix)
    {
        var stone = Rgb(168, 150, 128);
        var light = Rgb(198, 184, 160);
        var shade = Rgb(118, 104, 92);
        var shell = Rgb(132, 112, 96);
        for (int y = 2; y < 16; y++)
            for (int x = 1; x < 23; x++)
            {
                float u = (x + 0.5f - 12f) / 11f, v = (y + 0.5f - 9f) / 7f;
                float d = u * u + v * v;
                if (d > 1f) continue;
                c.Set(x, y, u + v < -0.6f ? light : u + v > 0.6f || y >= 14 ? shade : stone);
            }
        if (helix)
        {
            // Four turns of a spiral, from the middle out
            for (float t = 0; t < 4 * MathF.Tau; t += 0.05f)
            {
                float r = 0.35f * t;
                int x = (int)MathF.Round(12f + r * MathF.Cos(t)), y = (int)MathF.Round(9f + 0.7f * r * MathF.Sin(t));
                if (c.Get(x, y).A > 0) c.Set(x, y, shell);
            }
        }
        else
        {
            // A half disc standing on its flat side, ribbed by three arcs
            for (int y = 4; y <= 12; y++)
                for (int x = 4; x <= 20; x++)
                {
                    float u = (x + 0.5f - 12.5f) / 8f, v = (y + 0.5f - 12.5f) / 8f;
                    if (u * u + v * v <= 1f) c.Set(x, y, shell);
                }
            foreach (int r in new[] { 3, 5, 7 })
                for (float t = MathF.PI; t <= MathF.Tau; t += 0.04f)
                    c.Set((int)MathF.Round(12f + r * MathF.Cos(t)), (int)MathF.Round(12f + r * MathF.Sin(t)), light);
        }
        Pix.Outline(c);
    }

    /// <summary>The Old Amber on its stand, 20 by 20: a lump of honey with a dark speck held inside.</summary>
    public static void PaintOldAmber(PixelCanvas c)
    {
        var amber = Rgb(222, 150, 50);
        var lit = Rgb(250, 206, 108);
        var shade = Rgb(170, 96, 34);
        var speck = Rgb(92, 52, 30);
        var wood = Rgb(120, 84, 56);
        c.Rect(3, 16, 14, 4, wood);
        c.HLine(3, 16, 14, Rgb(150, 110, 76));
        for (int y = 2; y < 16; y++)
            for (int x = 3; x < 17; x++)
            {
                float u = (x + 0.5f - 10f) / 7f, v = (y + 0.5f - 9.5f) / 7f;
                float d = u * u + v * v;
                if (d > 1f) continue;
                c.Set(x, y, u + v < -0.7f ? lit : u + v > 0.5f ? shade : amber);
            }
        c.Rect(9, 9, 2, 2, speck);
        c.Set(8, 10, speck);
        Pix.Outline(c);
    }

    /// <summary>
    /// A Zygarde Cell, 16 by 16 (plan 23, the rest of the islands; our own drawing): a small round blob of glossy green on
    /// the ground with a red-orange core in its middle and a lighter top, a darker rim where it touches the ground.
    /// </summary>
    public static void PaintZygardeCell(PixelCanvas c)
    {
        var green = Rgb(62, 178, 92);
        var lit = Rgb(140, 226, 150);
        var shade = Rgb(30, 112, 62);
        var core = Rgb(232, 92, 52);
        var coreLit = Rgb(252, 178, 110);
        for (int y = 3; y < 15; y++)
            for (int x = 2; x < 14; x++)
            {
                float u = (x + 0.5f - 8f) / 6f, v = (y + 0.5f - 9.5f) / 5.5f;
                if (u * u + v * v > 1f) continue;
                c.Set(x, y, v > 0.55f ? shade : u + v < -0.6f ? lit : green);
            }
        c.Rect(7, 8, 2, 3, core);
        c.Set(7, 8, coreLit);
        Pix.Outline(c);
    }

    /// <summary>
    /// A giant olive of Katy's olive roll, 30 by 28 (plan 34 · PD3's second session; style guide, "A giant olive"): a round
    /// olive-green fruit as wide as the card, lit up and to the left and shaded along its foot and right, a pale glint high
    /// on its left, a short brown stalk with one leaf at its top.
    /// </summary>
    public static void PaintGiantOlive(PixelCanvas c)
    {
        var olive = Rgb(120, 140, 58);
        var lit = Rgb(168, 186, 92);
        var shade = Rgb(78, 94, 40);
        var glint = Rgb(214, 224, 150);
        var stalk = Rgb(104, 78, 46);
        var leaf = Rgb(86, 120, 52);
        for (int y = 4; y < 28; y++)
            for (int x = 1; x < 29; x++)
            {
                float u = (x + 0.5f - 15f) / 13.5f, v = (y + 0.5f - 16f) / 11.5f;
                if (u * u + v * v > 1f) continue;
                c.Set(x, y, v > 0.6f || u > 0.75f ? shade : u + v < -0.7f ? lit : olive);
            }
        c.Rect(8, 9, 2, 2, glint);
        c.Rect(14, 1, 2, 4, stalk);
        c.Rect(16, 1, 4, 2, leaf);
        c.Set(20, 2, leaf);
        Pix.Outline(c);
    }

    /// <summary>A Pokédex laid on a desk, 16 by 12: a closed red book with a hinge line and a small blue lens.</summary>
    public static void PaintDeskPokedex(PixelCanvas c)
    {
        var red = Rgb(206, 56, 48);
        var shade = Rgb(148, 36, 38);
        c.Rect(1, 2, 14, 9, red);
        c.HLine(1, 10, 14, shade);
        c.VLine(14, 2, 9, shade);
        c.VLine(5, 2, 9, Rgb(82, 24, 30));
        c.Rect(8, 4, 3, 3, Rgb(112, 190, 240));
        c.Set(8, 4, Rgb(220, 240, 255));
        Pix.Outline(c);
    }

    /// <summary>The Town Map rolled up on a table, 20 by 12: a roll of paper tied with a red ribbon.</summary>
    public static void PaintRolledTownMap(PixelCanvas c)
    {
        var paper = Rgb(236, 228, 204);
        var shade = Rgb(196, 186, 160);
        c.Rect(1, 3, 18, 7, paper);
        c.HLine(1, 8, 18, shade);
        c.HLine(1, 9, 18, shade);
        c.Rect(1, 3, 2, 7, shade);
        c.Set(1, 6, Rgb(160, 150, 126));
        c.Rect(9, 2, 2, 9, Rgb(206, 56, 48));
        Pix.Outline(c);
    }
}

/// <summary>
/// The cards the things on the ground are drawn with (plan 02 · S2): an item's ball, and the three obstacles that
/// field moves clear, which are objects of the map like the ball (<see cref="Overworld.NPC.IsThing"/>) and no longer
/// part of a chunk's scenery, so one that is cut down or pushed along needs nothing rebuilt.
/// </summary>
public static class ThingCards
{
    /// <summary>
    /// The art of a kind of thing where the world is built to a grown body (<see cref="GrownScale"/>): a festival's thing
    /// that a grown crowd stands under drawn larger, at the scenery's 32 texels to the tile still (style guide,
    /// "Festivals", "In a grown region"); every other kind as anywhere.
    /// </summary>
    public static PixelCanvas Paint(PropType kind, bool grown)
    {
        if (!grown || !HasGrownSize(kind)) return Paint(kind);
        var (w, h) = GrownSizeOf(kind);
        var art = new PixelCanvas(w, h);
        FestivalArt.PaintLeiArch(art);
        return art;
    }

    /// <summary>Whether a kind is drawn larger where the world is built to a grown body: the lei arch, which a grown body walks under.</summary>
    public static bool HasGrownSize(PropType kind) => kind == PropType.FestivalLeiArch;

    /// <summary>A grown region's size of a kind of thing that has one, in texels.</summary>
    public static (int Width, int Height) GrownSizeOf(PropType kind) => kind switch
    {
        PropType.FestivalLeiArch => (FestivalArt.GrownLeiWidth, FestivalArt.GrownLeiHeight),
        _ => (0, 0)
    };

    /// <summary>The art of a kind of thing: an obstacle's, or an item's ball for anything else.</summary>
    public static PixelCanvas Paint(PropType kind)
    {
        var (w, h, paint) = kind switch
        {
            PropType.CutTree => (26, 40, (Action<PixelCanvas>)OutdoorProps.PaintCutTree),
            PropType.CrackedRock => (30, 26, OutdoorProps.PaintCrackedRock),
            PropType.StrengthBoulder => (30, 30, OutdoorProps.PaintStrengthBoulder),
            PropType.PunchingBag => (24, 44, GymArt.PaintPunchingBag),
            PropType.TireStack => (30, 30, GymArt.PaintTireStack),
            PropType.Bollard => (16, 28, GymArt.PaintBollard),
            PropType.Snowball => (30, 30, GymArt.PaintSnowball),
            PropType.IceBlock => (30, 30, GymArt.PaintIceBlock),
            PropType.GymStatue => (22, 38, GymArt.PaintGymStatue),
            PropType.GalacticDoor => (GalacticArt.DoorWidth, GalacticArt.DoorHeight, GalacticArt.PaintDoor),
            PropType.Rubble => (30, 20, OutdoorProps.PaintRubble),
            PropType.CavePainting => (32, 52, OutdoorProps.PaintCavePainting),
            PropType.UnownWall => (32, 52, OutdoorProps.PaintUnownWall),
            PropType.MagmaStone => (30, 28, OutdoorProps.PaintMagmaStone),
            PropType.ElectricGate => (32, 30, OutdoorProps.PaintElectricGate),
            PropType.DomeFossil => (24, 16, c => OutdoorProps.PaintFossil(c, helix: false)),
            PropType.HelixFossil => (24, 16, c => OutdoorProps.PaintFossil(c, helix: true)),
            PropType.OldAmber => (20, 20, OutdoorProps.PaintOldAmber),
            PropType.DeskPokedex => (16, 12, OutdoorProps.PaintDeskPokedex),
            PropType.RolledTownMap => (20, 12, OutdoorProps.PaintRolledTownMap),
            PropType.Microwave => (30, 22, ApplianceArt.PaintMicrowave),
            PropType.WashingMachine => (28, 30, ApplianceArt.PaintWashingMachine),
            PropType.Refrigerator => (24, 40, ApplianceArt.PaintRefrigerator),
            PropType.ElectricFan => (26, 32, ApplianceArt.PaintElectricFan),
            PropType.Lawnmower => (30, 22, ApplianceArt.PaintLawnmower),
            PropType.GrottoHollow => (32, 30, GrottoArt.PaintHollow),
            // The waterfall's first frame (it falls in GymPieces; this is its picture on a plan)
            PropType.GymWaterfall => (GymArt.WaterfallWidth, GymArt.WaterfallHeight, c => GymArt.PaintWaterfall(c, 0)),
            PropType.CratePile => (30, 34, GymArt.PaintCratePile),
            PropType.DeoxysTriangle => (HoennArt.TriangleWidth, HoennArt.TriangleHeight, HoennArt.PaintTriangle),
            PropType.ZygardeCell => (16, 16, OutdoorProps.PaintZygardeCell),
            PropType.GiantOlive => (30, 28, OutdoorProps.PaintGiantOlive),
            PropType.Seagallop => (SeviiArt.SeagallopWidth, SeviiArt.SeagallopHeight, SeviiArt.PaintSeagallop),
            PropType.NetworkMachine => (SeviiArt.MachineWidth, SeviiArt.MachineHeight, SeviiArt.PaintNetworkMachine),
            PropType.NurseryBasket => (PastureArt.BasketWidth, PastureArt.BasketHeight, PastureArt.PaintBasket),
            PropType.CaveCart => (PastureArt.CartWidth, PastureArt.CartHeight, PastureArt.PaintCart),
            PropType.FestivalLanterns => (FestivalArt.LanternsWidth, FestivalArt.LanternsHeight, FestivalArt.PaintLanterns),
            PropType.FestivalMoonLantern => (FestivalArt.MoonWidth, FestivalArt.MoonHeight, FestivalArt.PaintMoonLantern),
            PropType.FestivalPine => (FestivalArt.PineWidth, FestivalArt.PineHeight, c => FestivalArt.PaintPine(c, holiday: false)),
            PropType.FestivalArch => (FestivalArt.ArchWidth, FestivalArt.ArchHeight, FestivalArt.PaintArch),
            PropType.FestivalStall => (FestivalArt.StallWidth, FestivalArt.StallHeight, FestivalArt.PaintStall),
            PropType.FestivalBells => (FestivalArt.BellsWidth, FestivalArt.BellsHeight, FestivalArt.PaintBells),
            PropType.FestivalBunting => (FestivalArt.BuntingWidth, FestivalArt.BuntingHeight, FestivalArt.PaintBunting),
            PropType.HolidayTree => (FestivalArt.TreeWidth, FestivalArt.TreeHeight, c => FestivalArt.PaintPine(c, holiday: true)),
            PropType.EggBasket => (FestivalArt.BasketWidth, FestivalArt.BasketHeight, FestivalArt.PaintEggBasket),
            PropType.NewYearBanner => (FestivalArt.BannerWidth, FestivalArt.BannerHeight, FestivalArt.PaintNewYearBanner),
            PropType.ValentineHeart => (FestivalArt.HeartWidth, FestivalArt.HeartHeight, FestivalArt.PaintValentineHeart),
            PropType.FestivalMusicStand => (FestivalArt.StandWidth, FestivalArt.StandHeight, FestivalArt.PaintMusicStand),
            PropType.FestivalLeiArch => (FestivalArt.LeiWidth, FestivalArt.LeiHeight, FestivalArt.PaintLeiArch),
            PropType.FestivalHayBales => (FestivalArt.BalesWidth, FestivalArt.BalesHeight, FestivalArt.PaintHayBales),
            PropType.FestivalSheaves => (FestivalArt.SheavesWidth, FestivalArt.SheavesHeight, FestivalArt.PaintSheaves),
            // The gathering spots (plan 39 · CR2), bearing and bare
            PropType.GatherRock => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintRock(c, bearing: true)),
            PropType.GatherRockBare => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintRock(c, bearing: false)),
            PropType.GatherWood => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintWood(c, bearing: true)),
            PropType.GatherWoodBare => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintWood(c, bearing: false)),
            PropType.GatherPlant => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintPlant(c, bearing: true)),
            PropType.GatherPlantBare => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintPlant(c, bearing: false)),
            PropType.GatherShore => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintShore(c, bearing: true)),
            PropType.GatherShoreBare => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintShore(c, bearing: false)),
            PropType.GatherSnow => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintSnow(c, bearing: true)),
            PropType.GatherSnowBare => (GatherArt.Width, GatherArt.Height, c => GatherArt.PaintSnow(c, bearing: false)),
            _ => (OutdoorProps.ItemBallCard, OutdoorProps.ItemBallCard, OutdoorProps.PaintItemBall)
        };
        var art = new PixelCanvas(w, h);
        paint(art);
        return art;
    }

    /// <summary>
    /// How far into its tile, from the north, a thing stands: an item's ball at the middle, an obstacle a little
    /// south of it, where it stood as a prop.
    /// </summary>
    public static float FootOf(PropType kind) => kind switch
    {
        PropType.CutTree or PropType.StrengthBoulder or PropType.MagmaStone => 20f / 32f,
        PropType.CrackedRock or PropType.Rubble => 19f / 32f,
        PropType.PunchingBag or PropType.TireStack or PropType.Bollard or PropType.Snowball or PropType.IceBlock or PropType.GymStatue => 18f / 32f,
        // A pile of crates fills its tile, its foot near the tile's south edge
        PropType.CratePile => 26f / 32f,
        // A shutter stands across the middle of its gap
        PropType.GalacticDoor => 0.5f,
        // The painting stands well back in its tile's south half, a slab filling the niche it is set in
        PropType.CavePainting or PropType.UnownWall => 26f / 32f,
        _ => 0.5f
    };

    /// <summary>
    /// Whether a kind is drawn as a card of a wall (the scenery's shader), so that what its art marks as lit glows after
    /// dark: the festivals' things (plan 40 · GE9; style guide, "Festivals").
    /// </summary>
    public static bool PartOfAWall(PropType kind) => kind is PropType.FestivalLanterns or PropType.FestivalMoonLantern
        or PropType.FestivalPine or PropType.FestivalArch or PropType.FestivalStall or PropType.FestivalBells
        or PropType.FestivalBunting or PropType.HolidayTree or PropType.EggBasket or PropType.NewYearBanner or PropType.ValentineHeart
        or PropType.FestivalMusicStand or PropType.FestivalLeiArch or PropType.FestivalHayBales or PropType.FestivalSheaves;
}
