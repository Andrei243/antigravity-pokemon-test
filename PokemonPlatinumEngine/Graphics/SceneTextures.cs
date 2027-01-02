using System;
using System.Collections.Generic;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The field's shared textures at 32 texels per tile: repeating plant, rock and roof-tile art (point-filtered
/// pixel art drawn in <see cref="NatureArt"/> and <see cref="BuildingArt"/>), and the soft, filtered shapes that
/// are added as light and shadow. Buildings and props are painted per map into an <see cref="ArtSheet"/> instead.
/// </summary>
internal static class SceneTextures
{
    // Read from the threads that prepare chunks of the world, written only by the thread that owns the window
    private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, Texture2D> Cache = new();
    private static int ownerThread;

    /// <summary>
    /// Makes every texture the field's scenery can ask for, on the thread that owns the window. After this the
    /// chunks of the world can be prepared on other threads: they only look textures up.
    /// </summary>
    public static void Warm()
    {
        ownerThread = Environment.CurrentManagedThreadId;
        _ = White; _ = Bark; _ = BirchBark; _ = PalmBark; _ = Frond; _ = Plants; _ = Leaves; _ = LeafShell; _ = Needles; _ = TallGrass; _ = Kelp; _ = LawnTuft; _ = Flowers; _ = Reeds; _ = LilyPads; _ = Floes; _ = LedgeFaceIn(SeasonPalette.Default); _ = RockLedgeFace;
        _ = BankFaceIn(SeasonPalette.Default); _ = RockFace; _ = PowerFace; _ = Waterfall; _ = IslandUnderside; _ = DistortionFace; _ = DistortionLedge; _ = DistortionGrowths; _ = DistortionGleam; _ = DistortionRaft; _ = DistortionFall;
        _ = LeagueFace(LeagueArt.Stone.Slate); _ = LeagueFace(LeagueArt.Stone.Basalt); _ = LeagueFace(LeagueArt.Stone.Marble);
        _ = LeagueFace(LeagueArt.Stone.Sandstone); _ = RoomFace;
        _ = TimberFace; _ = CaveFace(CaveLook.Ruins); _ = CaveFace(CaveLook.Charred);
        _ = LightPool; _ = LampGlow; _ = SoftGlow; _ = WindowLight; _ = CragFace; _ = CragHoldsIn(null); _ = CragThings; _ = HeightThings; _ = SnowFaceIn(null); _ = SnowThingsIn(null);
        // The kinds of cave (style guide, "Caves", "Kinds of cave"): a face and a sheet of what stands there to each
        foreach (var kind in Enum.GetValues<CaveKind>()) { _ = CaveRock(kind); _ = CaveHolds(kind); _ = CaveThings(kind); _ = CaveLedge(kind); }
        // Unova's seasons' plants (plan 22 · U3), and every region's own (Lands): small sheets, made once, so a chunk baked in any finds them
        var unova = Lands.OfRegion("Unova");
        foreach (var season in Enum.GetValues<Core.Season>()) Greens(SeasonPalette.For(season), unova);
        // (and snow country's, which is drawn as winter is in any region)
        Greens(SeasonPalette.Winter, null);
        foreach (var land in Lands.All)
        {
            Greens(land.Green ?? SeasonPalette.Default, land); Greens(SeasonPalette.Winter, land);
            _ = CragFaceIn(land); _ = CragHoldsIn(land); _ = CragThingsIn(land); _ = SnowFaceIn(land); _ = SnowThingsIn(land);
        }
        static void Greens(SeasonPalette green, Land? land)
        {
            _ = TallGrassIn(green); _ = LawnTuftIn(green); _ = FlowersIn(green); _ = LedgeFaceIn(green, land); _ = BankFaceIn(green, land);
        }
    }

    // A texture is made by OpenGL, which belongs to one thread. Asking for a new one from another is a mistake
    // in the code that prepares scenes: whatever it needs must be warmed first.
    private static void MustOwn(string key)
    {
        if (ownerThread != 0 && Environment.CurrentManagedThreadId != ownerThread)
            throw new InvalidOperationException($"The texture '{key}' was first asked for off the main thread; warm it before preparing scenes in the background.");
    }

    private static Texture2D Get(string key, Func<PixelCanvas> build, bool repeat)
    {
        if (Cache.TryGetValue(key, out var tex)) return tex;
        MustOwn(key);
        tex = build().ToTexture();
        Raylib.SetTextureWrap(tex, repeat ? TextureWrap.Repeat : TextureWrap.Clamp);
        Cache[key] = tex;
        return tex;
    }

    /// <summary>A soft shape drawn with bilinear filtering: the alpha of each texel comes from <paramref name="alpha"/> (u, v in 0..1).</summary>
    private static Texture2D Soft(string key, Color color, Func<float, float, float> alpha)
    {
        if (Cache.TryGetValue(key, out var cached)) return cached;
        MustOwn(key);
        const int s = 64;
        var c = new PixelCanvas(s, s);
        for (int y = 0; y < s; y++)
            for (int x = 0; x < s; x++)
                c.SetRaw(x, y, new Color(color.R, color.G, color.B, (byte)Math.Clamp((int)(alpha((x + 0.5f) / s, (y + 0.5f) / s) * 255f), 0, 255)));
        var tex = c.ToTexture();
        Raylib.SetTextureFilter(tex, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(tex, TextureWrap.Clamp);
        Cache[key] = tex;
        return tex;
    }

    private static float Smooth(float t)
    {
        t = Math.Clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    private static float FromCenter(float u, float v) => MathF.Sqrt((u * 2f - 1f) * (u * 2f - 1f) + (v * 2f - 1f) * (v * 2f - 1f));

    // ------------------------------------------------------------------ repeating art

    public static Texture2D White => Get("white", () =>
    {
        var c = new PixelCanvas(4, 4);
        c.Fill(Color.White);
        return c;
    }, repeat: true);

    /// <summary>Roof tiles in one colour (<see cref="BuildingArt.RoofTiles"/>): one repeating texture per colour.</summary>
    public static Texture2D RoofTiles(Color color) =>
        Get($"roof_{color.R}_{color.G}_{color.B}", () => BuildingArt.RoofTiles(color), repeat: true);

    // Plants and rocks: the art is drawn in NatureArt (grey for trees, tinted per tree)
    public static Texture2D Bark => Get("bark", NatureArt.Bark, repeat: true);

    /// <summary>A birch's bark: white, with dark bars.</summary>
    public static Texture2D BirchBark => Get("birch_bark", NatureArt.BirchBark, repeat: true);

    /// <summary>A palm's trunk and half of its leaf (<see cref="Flora"/>).</summary>
    public static Texture2D PalmBark => Get("palm_bark", Flora.PalmBark, repeat: true);
    public static Texture2D Frond => Get("frond", Flora.Frond, repeat: false);

    /// <summary>The plants of the regions' lawns and beds, a cell of 16 by 24 to each <see cref="Plant"/>.</summary>
    public static Texture2D Plants => Get("plants", Flora.Sheet, repeat: false);

    /// <summary>Dense leaf clumps for the solid core of round tree crowns.</summary>
    public static Texture2D Leaves => Get("leaves", () => NatureArt.Leaves(cutout: false), repeat: true);

    /// <summary>Leaf clumps with gaps, for the outer shell that gives crowns a leafy silhouette.</summary>
    public static Texture2D LeafShell => Get("leaf_shell", () => NatureArt.Leaves(cutout: true), repeat: true);

    /// <summary>A pine tier: U wraps around the tree, V runs from the tip (0) to the toothed rim (1).</summary>
    public static Texture2D Needles => Get("needles", NatureArt.Needles, repeat: true);

    /// <summary>Clumps of tall grass, repeating along a row (cut out by the field shader).</summary>
    public static Texture2D TallGrass => Get("tall_grass", NatureArt.TallGrass, repeat: true);

    /// <summary>Kelp's fronds on the sea floor, repeating along a row (cut out by the field shader; plan 21 · H5).</summary>
    public static Texture2D Kelp => Get("kelp", NatureArt.Kelp, repeat: true);

    /// <summary>Reeds standing in a marsh, two frames side by side (style guide, "Livelier land").</summary>
    public static Texture2D Reeds => Get("reeds", NatureArt.Reeds, repeat: false);

    /// <summary>Lily pads lying on still water, three clusters side by side.</summary>
    public static Texture2D LilyPads => Get("lily_pads", NatureArt.LilyPads, repeat: false);

    /// <summary>Floes of ice lying on cold water, three side by side.</summary>
    public static Texture2D Floes => Get("floes", NatureArt.Floes, repeat: false);

    /// <summary>A small clump of grass for scattering over lawns.</summary>
    public static Texture2D LawnTuft => Get("lawn_tuft", NatureArt.LawnTuft, repeat: false);

    /// <summary>Three flowers side by side (white, red, yellow), one frame each.</summary>
    public static Texture2D Flowers => Get("flowers", NatureArt.Flowers, repeat: false);

    /// <summary>The tall grass in a season's shades (plan 22 · U3): <see cref="TallGrass"/> itself with no season or in spring.</summary>
    public static Texture2D TallGrassIn(SeasonPalette palette) =>
        Get(SeasonPalette.SheetOf("tall_grass", palette), () => NatureArt.TallGrass(palette), repeat: true);

    /// <summary>A lawn's tuft in a season's shades: <see cref="LawnTuft"/> itself with no season or in spring.</summary>
    public static Texture2D LawnTuftIn(SeasonPalette palette) =>
        Get(SeasonPalette.SheetOf("lawn_tuft", palette), () => NatureArt.LawnTuft(palette), repeat: false);

    /// <summary>A season's three flowers: <see cref="Flowers"/> itself with no season or in spring.</summary>
    public static Texture2D FlowersIn(SeasonPalette palette) =>
        Get(SeasonPalette.SheetOf("flowers", palette), () => NatureArt.Flowers(palette), repeat: false);

    /// <summary>A ledge's face, four tiles long, under a season's turf.</summary>
    public static Texture2D LedgeFaceIn(SeasonPalette palette, Land? land = null) => Get(LandKey("ledge_face", palette, land), () => Turf.LedgeFace(palette, land), repeat: true);
    public static Texture2D RockLedgeFace => Get("rock_ledge_face", NatureArt.RockLedgeFace, repeat: true);

    /// <summary>The face of a step in the ground under grass (style guide, "Relief"): its top rows once, the rest repeating downward.</summary>
    public static Texture2D BankFaceIn(SeasonPalette palette, Land? land = null) => Get(LandKey("bank_face", palette, land), () => Turf.BankFace(palette, land), repeat: true);

    // (a season's turf over a land's own earth is a sheet of its own)
    private static string LandKey(string name, SeasonPalette palette, Land? land) => SeasonPalette.SheetOf(name, palette) + (land != null && palette.Name != land.Key ? "_" + land.Key : "");

    /// <summary>The face of a step in the ground under rock, snow or a cave's floor.</summary>
    public static Texture2D RockFace => Get("rock_face", NatureArt.RockFace, repeat: true);

    /// <summary>The face of the Sunyshore Gym's steel decks over the dark (style guide, "Gyms").</summary>
    public static Texture2D PowerFace => Get("power_face", GymArt.PowerFace, repeat: true);

    /// <summary>The face a house's upper level stands on: its own panelled wainscot (style guide, "Rooms"; plan 01 · M11).</summary>
    public static Texture2D RoomFace => Get("room_face", GroundBaker.RoomFace, repeat: true);

    /// <summary>The face a wooden floor stands on over the dark: posts and braces under a beam (plan 20, wave 77: Sprout Tower, the Violet Gym).</summary>
    public static Texture2D TimberFace => Get("timber_face", BuiltArt.TimberFace, repeat: true);

    /// <summary>The face between the levels of a cave that is a building, in its look (plan 20, wave 77).</summary>
    /// <summary>The face of a cliff in the open and what stands on its top and lies under trees (style guide, "Livelier land", "Crags and the edges of woods").</summary>
    public static Texture2D CragFace => CragFaceIn(null);
    public static Texture2D CragFaceIn(Land? land) => Get(land == null ? "crag_face" : "crag_face_" + land.Key, () => Lands.Recut(land, Crags.Face()), repeat: true);
    /// <summary>A cliff's face and what stands on the crags in snow country (style guide, "Livelier land", "Snow country").</summary>
    public static Texture2D SnowFaceIn(Land? land) => Get(land == null ? "snow_face" : "snow_face_" + land.Key, () => SnowCountry.Cap(Lands.Recut(land, Crags.Face())), repeat: true);
    /// <inheritdoc cref="SnowFaceIn"/>
    public static Texture2D SnowThingsIn(Land? land) => Get(land == null ? "snow_things" : "snow_things_" + land.Key, () => SnowCountry.Dust(Crags.Things(land)), repeat: false);
    /// <summary>What stands on the regions' heights (<see cref="Graphics.Heights"/>), a cell to a thing.</summary>
    public static Texture2D HeightThings => Get("height_things", Heights.Sheet, repeat: false);
    public static Texture2D CragThings => CragThingsIn(null);
    public static Texture2D CragThingsIn(Land? land) => Get(land == null ? "crag_things" : "crag_things_" + land.Key, () => Crags.Things(land), repeat: false);

    /// <summary>The face of a kind of cave's walls: natural rock, but for the ruins' and the timber tower's (style guide, "Caves", "Kinds of cave").</summary>
    public static Texture2D CaveRock(CaveKind kind) => Get($"cave_rock_{kind}", () => kind == CaveKind.Ruin ? BuiltArt.Face(CaveLook.Ruins) : kind == CaveKind.Timber ? BuiltArt.TimberFace() : CaveArt.Face(kind), repeat: true);

    /// <summary>A face climbed with Rock Climb, seen on its slope, in a cave's stone and in a land's (style guide, "Relief", "A face that is climbed").</summary>
    public static Texture2D CaveHolds(CaveKind kind) => Get($"cave_holds_{kind}", () => NatureArt.ClimbHolds(CaveKinds.StoneOf(kind)), repeat: true);
    public static Texture2D CragHoldsIn(Land? land) => Get(land == null ? "crag_holds" : "crag_holds_" + land.Key, () => Lands.Recut(land, NatureArt.ClimbHolds()), repeat: true);

    /// <summary>The face of a ledge in a kind of cave, in its own stone.</summary>
    public static Texture2D CaveLedge(CaveKind kind) => Get($"cave_ledge_{kind}", () => NatureArt.RockLedgeFace(CaveKinds.StoneOf(kind)), repeat: true);

    /// <summary>What stands in a kind of cave, a cell to a thing (<see cref="CaveArt.Things"/>).</summary>
    public static Texture2D CaveThings(CaveKind kind) => Get($"cave_things_{kind}", () => CaveArt.Things(kind), repeat: false);

    public static Texture2D CaveFace(CaveLook look) => Get($"cave_face_{look}", () => BuiltArt.Face(look), repeat: true);

    /// <summary>The face the floors of a room of the League stand on, in its stone (style guide, "The League's rooms").</summary>
    public static Texture2D LeagueFace(LeagueArt.Stone stone) => Get($"league_face_{stone}", () => LeagueArt.Face(stone), repeat: true);

    /// <summary>The underside of the Distortion World's islands, which ends in points of rock over the void.</summary>
    public static Texture2D IslandUnderside => Get("island_underside", DistortionArt.Underside, repeat: true);

    /// <summary>The Distortion World's own (style guide, "The Distortion World"): the face its rock stands on and its ledges', what floats there, what grows, a scrap of light, the islands far off and the noise its void is made of.</summary>
    public static Texture2D DistortionFace => Get("distortion_face", DistortionArt.Face, repeat: true);
    public static Texture2D DistortionLedge => Get("distortion_ledge", DistortionArt.LedgeFace, repeat: true);
    public static Texture2D Distortion => Get("distortion", DistortionArt.Sheet, repeat: false);
    public static Texture2D DistortionRaft => Get("distortion_raft", DistortionArt.Raft, repeat: false);
    public static Texture2D DistortionFall => Get("distortion_fall", DistortionArt.Fall, repeat: true);
    public static Texture2D DistortionGrowths => Get("distortion_growths", DistortionArt.GrowthSheet, repeat: false);
    public static Texture2D DistortionGleam => Get("distortion_gleam", DistortionArt.Gleam, repeat: false);
    public static Texture2D VoidIslands => Get("void_islands", DistortionArt.IslandSheet, repeat: false);
    public static Texture2D VoidNoise => Smoothed("void_noise", DistortionArt.Noise);

    private static Texture2D Smoothed(string key, Func<PixelCanvas> build)
    {
        bool made = Cache.ContainsKey(key);
        var tex = Get(key, build, repeat: true);
        if (!made) Raylib.SetTextureFilter(tex, TextureFilter.Bilinear);
        return tex;
    }

    /// <summary>The sheet of a waterfall, repeating down it.</summary>
    public static Texture2D Waterfall => Get("waterfall", NatureArt.Waterfall, repeat: true);

    private static Image[]? waterfallFrames;
    private static int waterfallFrame;

    /// <summary>
    /// Lets the waterfalls fall: the sheet's art moves down four texels eight times a second, in whole texels,
    /// by rewriting the one texture every waterfall shares. Call on the thread that owns the window.
    /// </summary>
    public static unsafe void AnimateWaterfall(double time)
    {
        if (!Cache.TryGetValue("waterfall", out var texture)) return;
        int frame = (int)((long)(time * 8.0) % 8);
        if (frame == waterfallFrame) return;
        waterfallFrame = frame;
        if (waterfallFrames == null)
        {
            var art = NatureArt.Waterfall();
            waterfallFrames = new Image[8];
            for (int f = 0; f < 8; f++)
            {
                var shifted = new PixelCanvas(art.Width, art.Height);
                for (int y = 0; y < art.Height; y++)
                    for (int x = 0; x < art.Width; x++)
                        shifted.SetRaw(x, (y + f * 4) % art.Height, art.Get(x, y));
                waterfallFrames[f] = shifted.ToImage();
            }
        }
        Raylib.UpdateTexture(texture, waterfallFrames[frame].Data);
    }

    /// <summary>The cells of the field's small effects: prints, dust, leaves, drops, rings (<see cref="LifeArt.Atlas"/>).</summary>
    public static Texture2D Life => Get("life", LifeArt.Atlas, repeat: false);

    /// <summary>The cells of the story's scene effects: bursts, beams, rifts, shadows, sparkles (<see cref="LifeArt.Scene"/>).</summary>
    /// <summary>The field's wildlife (style guide, "Livelier land"): cells of 32 texels, tinted as they are drawn.</summary>
    public static Texture2D Wildlife => Get("wildlife", WildlifeArt.Atlas, repeat: false);

    /// <summary>What travels over the old regions (<see cref="SkyArt"/>).</summary>
    public static Texture2D Sky => Get("sky_travel", SkyArt.Atlas, repeat: false);

    public static Texture2D Effects => Get("scene_fx", LifeArt.Scene, repeat: false);

    /// <summary>
    /// The net of the waves' light over the sea floor (<see cref="LifeArt.Caustics"/>, plan 21 · H5): repeating and
    /// point-filtered, so it is drawn in whole texels.
    /// </summary>
    public static Texture2D Caustics => Get("caustics", LifeArt.Caustics, repeat: true);

    /// <summary>Mist, drawn large and smooth over the picture in drifting layers (<see cref="LifeArt.Haze"/>).</summary>
    /// <summary>Mt. Coronet's summit (style guide, "Spear Pillar"): the cliff under its floor, the root of a slab that has come away, and the sheet of what floats about it.</summary>
    public static Texture2D SummitCliff => Get("summit.cliff", SummitArt.Cliff, repeat: true);
    /// <inheritdoc cref="SummitCliff"/>
    public static Texture2D SummitRoot => Get("summit.root", SummitArt.Root, repeat: false);
    /// <inheritdoc cref="SummitCliff"/>
    public static Texture2D SummitThings => Get("summit.things", SummitArt.Sheet, repeat: false);
    /// <summary>The side of a summit's floor by which summit it is, and of a piece that has come away from it (style guide, "Spear Pillar", "The Hall of Origin", "High places").</summary>
    public static Texture2D CliffOf(Overworld.SummitLook look) => look switch
    {
        Overworld.SummitLook.Origin => OriginCurtain,
        Overworld.SummitLook.Pillar => Get("pillar.wall", HighArt.PillarWall, repeat: true),
        Overworld.SummitLook.Silver => Get("silver.cliff", HighArt.SilverCliff, repeat: true),
        Overworld.SummitLook.Deep => Get("cavern.cliff", CavernArt.Cliff, repeat: true),
        _ => SummitCliff
    };
    /// <inheritdoc cref="CliffOf"/>
    public static Texture2D RootOf(Overworld.SummitLook look) => look == Overworld.SummitLook.Pillar ? Get("pillar.root", HighArt.PillarRoot, repeat: false) : SummitRoot;
    /// <summary>The Bell Tower (style guide, "High places"): what is under its eaves, the roof of a storey further down and the wall it springs from, and the sheet of its bell, lanterns and leaves.</summary>
    public static Texture2D PagodaEave => Get("pagoda.eave", PagodaArt.Eave, repeat: true);
    /// <inheritdoc cref="PagodaEave"/>
    public static Texture2D PagodaLower => Get("pagoda.lower", PagodaArt.Lower, repeat: false);
    /// <inheritdoc cref="PagodaEave"/>
    public static Texture2D PagodaWall => Get("pagoda.wall", PagodaArt.Wall, repeat: true);
    /// <inheritdoc cref="PagodaEave"/>
    public static Texture2D PagodaThings => Get("pagoda.things", PagodaArt.Sheet, repeat: false);
    /// <summary>A rainbow laid on the clouds, in its own colours.</summary>
    public static Texture2D Rainbow => Get("high.rainbow", HighSky.Bow, repeat: false);
    /// <summary>What moves on Sky Pillar and Mt. Silver, and the light in the pillar's inlay.</summary>
    public static Texture2D HighThings => Get("high.things", HighArt.Sheet, repeat: false);
    /// <summary>Lugia's cavern (style guide, "High places", "Lugia's cavern"): the water that falls round it, what hangs in its air, and how far its lake is from a shore.</summary>
    public static Texture2D CavernFalls => Get("cavern.falls", CavernArt.Falls, repeat: true);
    /// <inheritdoc cref="CavernFalls"/>
    public static Texture2D CavernThings => Get("cavern.things", CavernArt.Sheet, repeat: false);
    /// <inheritdoc cref="CavernFalls"/>
    public static Texture2D CavernShore(Overworld.Summit plan) => Get("cavern.shore", () => CavernArt.Shore(plan), repeat: false);
    /// <inheritdoc cref="HighThings"/>
    public static Texture2D PillarGlow(Overworld.Summit plan) => Get("pillar.glow", () => HighArt.PillarGlow(plan), repeat: false);
    /// <summary>The whirl in the torn summit's floor, and the one in its gate's mouth: made the first time a summit that has one is drawn.</summary>
    public static Texture2D SummitTear => Get("summit.tear", () => SummitArt.Whirl(SummitArt.TearWide, grey: false), repeat: false);
    /// <inheritdoc cref="SummitTear"/>
    public static Texture2D SummitMouth => Get("summit.mouth", () => SummitArt.Whirl(SummitArt.MouthWide, grey: true), repeat: false);
    /// <summary>The light in the carving of a summit's floor.</summary>
    public static Texture2D SummitGlow(Summit plan) => Get($"summit.glow.{plan.Look}", () => SummitFloor.Glow(plan), repeat: false);
    /// <summary>The Hall of Origin (style guide, under that name): what hangs under its edge, the glass of its floor and the light in its gold, the sheet of its plates and stars, and its halo's frames.</summary>
    public static Texture2D OriginCurtain => Get("origin.curtain", OriginArt.Curtain, repeat: true);
    /// <inheritdoc cref="OriginCurtain"/>
    public static Texture2D OriginGlass(Summit plan) => Get("origin.glass", () => OriginArt.Glass(plan), repeat: false);
    /// <inheritdoc cref="OriginCurtain"/>
    public static Texture2D OriginGlow(Summit plan) => Get("origin.glow", () => OriginArt.Glow(plan), repeat: false);
    /// <inheritdoc cref="OriginCurtain"/>
    public static Texture2D OriginThings => Get("origin.things", OriginArt.Sheet, repeat: false);
    /// <inheritdoc cref="OriginCurtain"/>
    public static Texture2D OriginHalo => Get("origin.halo", OriginArt.Halo, repeat: false);
    /// <summary>What a battle's stage in the hall shows of the same, drawn smooth.</summary>
    public static Texture2D OriginFloorSoft => Smooth("origin.soft.floor", () => OriginArt.FloorPicture(1024));
    /// <inheritdoc cref="OriginFloorSoft"/>
    public static Texture2D OriginHaloSoft => Smooth("origin.soft.halo", () => OriginArt.HaloPicture(768));
    /// <inheritdoc cref="OriginFloorSoft"/>
    public static Texture2D OriginWheelSoft => Smooth("origin.soft.wheel", () => OriginArt.WheelPicture(640));
    /// <summary>What the platforms of a battle on the high places of other regions are laid with, and the bird of stone that stands by the one in Lugia's cavern (style guide, "High places", "The stages").</summary>
    public static Texture2D RoofWheelSoft => Smooth("roof.soft.wheel", () => HighStageArt.Roof(1024));
    /// <inheritdoc cref="RoofWheelSoft"/>
    public static Texture2D PillarWheelSoft => Smooth("pillar.soft.wheel", () => HighStageArt.Pillar(1024));
    /// <inheritdoc cref="RoofWheelSoft"/>
    public static Texture2D SilverWheelSoft => Smooth("silver.soft.wheel", () => HighStageArt.Silver(1024));
    /// <inheritdoc cref="RoofWheelSoft"/>
    public static Texture2D DeepWheelSoft => Smooth("deep.soft.wheel", () => HighStageArt.Deep(1024));
    /// <summary>A shaft of light that widens as it comes down, soft at its sides and gone before it lands.</summary>
    public static Texture2D ShaftSoft => Soft("shaft_soft", new Color(214, 240, 255, 255), (u, v) =>
        0.62f * Smooth(1f - MathF.Abs(u * 2f - 1f) / (0.34f + 0.66f * v)) * Smooth(v * 5f) * Smooth((1f - v) * 4f));
    /// <summary>What a battle's stage on the summit shows of the same, drawn smooth.</summary>
    public static Texture2D SummitWheel => Smooth("summit.soft.wheel", () => SummitFloor.WheelPicture(1024));
    /// <inheritdoc cref="SummitWheel"/>
    public static Texture2D SummitGateSoft => Smooth("summit.soft.gate", () => FineArt.Upscale(SummitArt.Gate(), 4));
    /// <inheritdoc cref="SummitWheel"/>
    public static Texture2D SummitMouthSoft => Smooth("summit.soft.mouth", () => SummitArt.Mouth(512));
    /// <inheritdoc cref="SummitWheel"/>
    public static Texture2D SummitAfloatSoft => Smooth("summit.soft.afloat", () => FineArt.Upscale(SummitArt.Part(0, 0, SummitArt.AfloatWide, SummitArt.AfloatHigh), 4));
    /// <inheritdoc cref="SummitWheel"/>
    public static Texture2D SummitPeaksSoft => Smooth("summit.soft.peaks", () => FineArt.Upscale(SummitArt.Part(0, SummitArt.Peaks[0].Y, SummitArt.PeaksWide, SummitArt.PeaksHigh), 2));

    private static Texture2D Smooth(string key, Func<PixelCanvas> build)
    {
        if (Cache.TryGetValue(key, out var made)) return made;
        var tex = Get(key, build, repeat: false);
        Raylib.SetTextureFilter(tex, TextureFilter.Bilinear);
        return tex;
    }

    /// <summary>The noise the sea of clouds is made of.</summary>
    public static Texture2D SummitNoise
    {
        get
        {
            var tex = Get("summit.noise", SummitSky.Noise, repeat: true);
            Raylib.SetTextureFilter(tex, TextureFilter.Bilinear);
            return tex;
        }
    }

    public static Texture2D Haze
    {
        get
        {
            if (Cache.TryGetValue("haze", out var cached)) return cached;
            var tex = Get("haze", LifeArt.Haze, repeat: true);
            Raylib.SetTextureFilter(tex, TextureFilter.Bilinear);
            return tex;
        }
    }

    /// <summary>
    /// The dark of an unlit cave round the player (<see cref="Overworld.Darkness"/>): clear in the middle, the
    /// dark's own colour past the circle's edge, smooth between. Its edge is <see cref="Overworld.Darkness.Reach"/>
    /// tiles from its middle.
    /// </summary>
    public static Texture2D Darkness => Soft("darkness",
        new Color(Overworld.Darkness.Colour.R, Overworld.Darkness.Colour.G, Overworld.Darkness.Colour.B, (byte)255),
        (u, v) => Overworld.Darkness.At(MathF.Sqrt((u - 0.5f) * (u - 0.5f) + (v - 0.5f) * (v - 0.5f)) * 2f * Overworld.Darkness.Reach));

    /// <summary>The bubble over someone's head, by what it shows.</summary>
    public static Texture2D Bubble(EmoteBubble kind) => Get("bubble_" + kind, () => LifeArt.Bubble(kind), repeat: false);

    /// <summary>Battle meadow and platform tops are smooth, filtered textures (see <see cref="SoftTextures"/>).</summary>
    public static Texture2D Meadow => SoftTextures.Meadow;

    public static Texture2D PlatformTop => SoftTextures.PlatformTop;

    // ------------------------------------------------------------------ light and shadow

    /// <summary>Soft round shadow (alpha-blended, not cut out).</summary>
    public static Texture2D ShadowBlob =>
        Soft("shadow_blob", Color.Black, (u, v) => 90f / 255f * Math.Clamp((1f - FromCenter(u, v)) * 2.2f, 0f, 1f));

    /// <summary>
    /// Warm light spilling onto the ground from a lit window or door (added after dark): brightest at the wall
    /// (top edge, centre) and fading out in a half ellipse.
    /// </summary>
    public static Texture2D LightPool => Soft("light_pool", new Color(255, 184, 104, 255),
        (u, v) => 105f / 255f * Smooth(1f - MathF.Sqrt((u * 2f - 1f) * (u * 2f - 1f) + v * v)));

    /// <summary>
    /// Lamplight fading out evenly from its middle (added after dark): the pool at a street lamp's foot and the
    /// halo round its lantern.
    /// </summary>
    public static Texture2D LampGlow => Soft("lamp_glow", new Color(255, 190, 110, 255), (u, v) => 120f / 255f * Smooth(1f - FromCenter(u, v)));

    /// <summary>
    /// Daylight through a window lying on a room's floor: soft at its edges and fading away from the wall (the
    /// top of the texture).
    /// </summary>
    public static Texture2D WindowLight => Soft("window_light", new Color(255, 248, 226, 255), (u, v) =>
        46f / 255f * Smooth(Math.Min(u, 1f - u) / 0.12f) * Smooth((1f - v) / 0.16f) * Smooth(v / 0.05f) * (1f - 0.45f * v));

    /// <summary>A soft white dot that fades out evenly, for glows and drifting motes (drawn additively).</summary>
    public static Texture2D SoftGlow => Soft("soft_glow", Color.White, (u, v) =>
    {
        float fall = Math.Clamp(1f - FromCenter(u, v), 0f, 1f);
        return fall * fall;
    });
}
