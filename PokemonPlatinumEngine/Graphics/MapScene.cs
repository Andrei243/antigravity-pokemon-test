using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>A field camera: how steeply it looks down, how wide its view is from top to bottom, and how far away it stands (in tiles).</summary>
internal readonly record struct FieldView(float PitchDeg, float FovYDeg, float Distance)
{
    public static readonly FieldView Outdoor = new(MapScene.OutdoorPitchDeg, MapScene.OutdoorFovYDeg, MapScene.OutdoorDistance);
}

/// <summary>
/// The 3D model of one map, or of one chunk of a map of the imported world: textured ground, water lying in it,
/// trees, tall grass, buildings, and for interiors a furnished room. One world unit is one tile; +Y is up and +Z
/// is south, so the field camera looks north like the DS games. A chunk's geometry is in the map's own
/// coordinates, so the chunks of a map are simply drawn together.
/// <para>
/// Building is split in two. <see cref="Prepare"/> bakes the art and lays out the meshes without touching the
/// GPU, so chunks can be prepared on other threads while the game runs; <see cref="Finish"/> uploads the
/// result on the thread that owns the window.
/// </para>
/// </summary>
internal sealed partial class MapScene
{
    // Field camera from Pokémon Platinum (pret/pokeplatinum, src/overlay005/field_camera.c):
    // CAMERA_TYPE_DEFAULT is a perspective camera 666.9 units away, pitched -59.05°, with an 8.09° half FOV.
    public const float OutdoorPitchDeg = 59.05f;
    public const float OutdoorFovYDeg = 16.18f;
    public const float OutdoorDistance = 666.922f / 16f;

    // Its other field cameras (sCameraTypes, the same file). CAMERA_TYPE_CAVE is 574.6 units away, pitched
    // 63.26° with a 9.50° half FOV: nearer and steeper, so a cave's walls hide less of its floor.
    // CAMERA_TYPE_ZOOMED_IN (Floaroma Meadow, Eterna Forest, Amity Square) is 515.5 units away, pitched
    // 54.66° with a 10.46° half FOV: nearer and lower. All three show the same twelve tiles from top to bottom.
    public const float CavePitchDeg = 63.26f;
    public const float CaveFovYDeg = 19.0f;
    public const float CaveDistance = 574.578f / 16f;
    public const float ZoomedPitchDeg = 54.66f;
    public const float ZoomedFovYDeg = 20.92f;
    public const float ZoomedDistance = 515.456f / 16f;

    // The outside of Mt. Coronet's south face: further off and looking down steeply (CAMERA_TYPE_MT_CORONET_EXT_SOUTH)
    public const float CoronetSouthPitchDeg = 73.11f;
    public const float CoronetSouthFovYDeg = 12.67f;
    public const float CoronetSouthDistance = 866.554f / 16f;

    // The great room inside Stark Mountain: about as far off as the overworld's camera and far steeper, with a cave's
    // wide lens, so more of its floor is in view (CAMERA_TYPE_STARK_MOUNTAIN_ROOM_2: 662.9 units, 70.47°, a 9.85° half FOV)
    public const float StarkMountainPitchDeg = 70.47f;
    public const float StarkMountainFovYDeg = 19.7f;
    public const float StarkMountainDistance = 662.922f / 16f;

    // The Driftveil Drawbridge (plan 22 · U6, part b; style guide, "Relief", "A bridge over the sea"): lower and further
    // off than the overworld's, so the sea five tiles under the deck shows beside it (Black 2's camera 9 is its own too)
    public const float DrawbridgePitchDeg = 48f;
    public const float DrawbridgeFovYDeg = 17f;
    public const float DrawbridgeDistance = 760f / 16f;

    // A region whose people are grown (plan 30 · FM6, decision 3; style guide, "Scale in a grown region"): FM0's 50°,
    // a wider lens a little nearer, so a body 1.5 tiles tall shows its face and the ground across is about Platinum's
    public const float KalosPitchDeg = 50f;
    public const float KalosFovYDeg = 20f;
    public const float KalosDistance = 520f / 16f;

    // Alola's own (the user's switch of 2026-11-12; style guide, "Scale in a grown region", "Alola's camera"): lower and a
    // little nearer than Kalos's, so the islands' sea and far shore show past the player
    public const float SummitPitchDeg = 52f, SummitFovYDeg = 22f, SummitDistance = 540f / 16f;
    public const float AlolaPitchDeg = 46f;
    public const float AlolaFovYDeg = 22f;
    public const float AlolaDistance = 500f / 16f;

    // Rooms get a closer, wider perspective camera so their walls and furniture read as a 3D space
    public const float IndoorPitchDeg = 52f;
    public const float IndoorFovYDeg = 30f;
    public const float IndoorDistance = 18.5f;

    public const int OutdoorMargin = 8;
    private const float WaterLevel = 0.004f;

    public Map Map { get; }

    /// <summary>The chunk of a streamed map this scene is; null for the scene of a whole map.</summary>
    public TileWindow? Chunk { get; }

    /// <summary>
    /// The season this scene was baked in (plan 22 · U3; style guide, "Seasons"): null for a region without seasons,
    /// whose field is drawn as it always was. <see cref="WorldRenderer"/> lets the scene go when its map's season moves.
    /// </summary>
    public Core.Season? Season { get; private init; }

    private SeasonPalette Palette => palette ??= Lands.GreenOf(Map, Season);
    // What a tile is drawn in: in snow country (where the region has no seasons of its own) winter's
    private SeasonPalette PaletteAt(int x, int y) => Lying(x, y) ? SeasonPalette.Winter : Palette;
    // Whether a tile lies in snow country
    private bool Lying(int x, int y) => (snows ??= Season != null || !Map.IsStreamed ? SnowCountry.Share.None : SnowCountry.In(Map, ground)) switch
    {
        SnowCountry.Share.None => false, SnowCountry.Share.All => true, _ => SnowCountry.On(Map, x, y)
    };
    private SnowCountry.Share? snows;
    private SeasonPalette? palette;

    // The land the map's open country lies in (style guide, "Livelier land", "A region's own land"); null for the field's own
    private Land? Land => land ??= Lands.Of(Map);
    private Land? land;
    public bool Indoors => Map.IsIndoors;
    public float PitchDeg { get; }

    /// <summary>World height of one screen row: vertical sizes are divided by cos(pitch) so they read at full size.</summary>
    public float VS { get; }
    public int Margin { get; }
    public Vector3 RoomCenter { get; private set; }

    /// <summary>
    /// How deep a room is for the camera, counted as a hand-made room's height is (its floor, the two rows of wall
    /// behind it and the front wall): a room rebuilt to the original's plan may have more wall behind its floor.
    /// </summary>
    public int RoomDepth => Map.Height - roomCorner.Back + 2;

    /// <summary>How many tiles of floor a room is across, between its side walls.</summary>
    public int RoomWidth => Map.Width - 1 - roomCorner.Left;

    // Where a room's floor begins (Map.RoomCorner): its side wall stands west of it and its back wall north
    private readonly (int Left, int Back) roomCorner;

    // The void of a room that lies outside its plan (OutsideThePlan); null in a room with none
    private readonly bool[,]? outsideThePlan;

    /// <summary>The ground this scene can show something on: its tiles and what leans in from just outside them.</summary>
    public GroundRect Bounds => Reach(ground);

    /// <summary>
    /// The ground on which a view must fall for a scene of these tiles to be worth drawing. A building belongs
    /// to the chunk its north-west corner is in and may reach ten tiles into the next one east or south; and a
    /// tower stands so tall that it shows from eleven tiles of ground south of the view's bottom edge (four of
    /// which the view already allows for).
    /// </summary>
    public static GroundRect Reach(TileWindow tiles) => new(tiles.X - 3, tiles.Y - 8, tiles.Right + 10, tiles.Bottom + 10);

    // The tiles the ground mesh covers; the tiles whose grass, ledges, props and buildings are this scene's; and
    // the tiles whose trees are
    private readonly TileWindow ground, content, forest;

    private SceneMeshes meshes = null!;
    private readonly List<Texture2D> ownTextures = new();

    private MapScene(Map map, TileWindow? chunk)
    {
        Map = map;
        Chunk = chunk;
        PitchDeg = PitchOf(map);
        VS = VerticalScaleOf(map);
        Margin = map.IsIndoors || chunk != null ? 0 : OutdoorMargin;
        roomCorner = map.IsIndoors ? map.RoomCorner() : (1, 2);
        outsideThePlan = OutsideThePlan(map);
        goesOn = Beyond.GoesOn(map);
        if (chunk is { } c)
        {
            ground = content = forest = c;
            // (past the edge there is only ground and what grows on it)
            if (!map.IsIndoors && !map.InBounds(c.X, c.Y)) content = new TileWindow(c.X, c.Y, 0, 0);
        }
        else
        {
            ground = new TileWindow(-Margin, -Margin, map.Width + Margin * 2, map.Height + Margin * 2);
            content = new TileWindow(0, 0, map.Width, map.Height);
            // The camera never shows more than a few tiles past the map (more to the south, where tall trees
            // poke up into view), so the forest beyond that is left out
            forest = map.IsIndoors ? content : new TileWindow(-5, -5, map.Width + 10, map.Height + 5 + Margin);
        }
    }

    /// <summary>How the field is looked at on a map: a room's own camera, or the one the place's header names.</summary>
    public static FieldView ViewOf(Map map)
    {
        if (RoomInTheRound.Is(map)) return new FieldView(RoomInTheRound.PitchOf(map), RoomInTheRound.FovYDeg, RoomInTheRound.Distance);
        if (map.IsIndoors) return new FieldView(IndoorPitchDeg, IndoorFovYDeg, IndoorDistance);
        return map.Camera switch
        {
            FieldCamera.Cave => new FieldView(CavePitchDeg, CaveFovYDeg, CaveDistance),
            FieldCamera.ZoomedIn => new FieldView(ZoomedPitchDeg, ZoomedFovYDeg, ZoomedDistance),
            FieldCamera.CoronetSouth => new FieldView(CoronetSouthPitchDeg, CoronetSouthFovYDeg, CoronetSouthDistance),
            FieldCamera.StarkMountain => new FieldView(StarkMountainPitchDeg, StarkMountainFovYDeg, StarkMountainDistance),
            FieldCamera.Drawbridge => new FieldView(DrawbridgePitchDeg, DrawbridgeFovYDeg, DrawbridgeDistance),
            FieldCamera.SpearPillar => new FieldView(SummitPitchDeg, SummitFovYDeg, SummitDistance),
            FieldCamera.Kalos => OutdoorOverride ?? new FieldView(KalosPitchDeg, KalosFovYDeg, KalosDistance),
            FieldCamera.Alola => OutdoorOverride ?? new FieldView(AlolaPitchDeg, AlolaFovYDeg, AlolaDistance),
            _ => OutdoorOverride ?? FieldView.Outdoor
        };
    }

    /// <summary>
    /// The lens the open field is looked through in place of Platinum's (plan 30 · FM0's prototype of a Kalos camera):
    /// only the harness sets it, and forgets every scene before and after (their upright things are stretched by the
    /// pitch they were built under). Null in the game.
    /// </summary>
    internal static FieldView? OutdoorOverride;

    public static float PitchOf(Map map) => ViewOf(map).PitchDeg;

    public static float VerticalScaleOf(Map map) => 1f / MathF.Cos(PitchOf(map) * MathF.PI / 180f);

    /// <summary>The chunk of a streamed map at a column and row of its grid, cut off at the map's edge.</summary>
    public static TileWindow ChunkWindow(Map map, int chunkX, int chunkY)
    {
        // (one past the last on any side is the land beyond the edge, as deep as it goes: <see cref="Beyond"/>)
        static (int From, int Length) Along(int chunk, int chunks, int size) => chunk < 0 ? (-Beyond.Rim, Beyond.Rim)
            : chunk >= chunks ? (size, Beyond.Rim) : (chunk * Map.ChunkTiles, Math.Min(Map.ChunkTiles, size - chunk * Map.ChunkTiles));
        var (x, width) = Along(chunkX, map.ChunkColumns, map.Width);
        var (y, height) = Along(chunkY, map.ChunkRows, map.Height);
        return new TileWindow(x, y, width, height);
    }

    // ------------------------------------------------------------------ drawing

    /// <param name="view">The ground the camera can see, to skip the parts of the map outside it; null draws it all.</param>
    public void Draw(GroundRect? view = null) => meshes.Draw(view);

    /// <summary>
    /// Adds the light thrown on the ground: pools under lamps and lit doors, pools under the windows of homes,
    /// and in rooms the patches of daylight under the windows.
    /// </summary>
    public void DrawLights(float publicLevel, float homeLevel, Vector3 tint) => meshes.DrawLights(publicLevel, homeLevel, tint);

    /// <summary>Draws everything that casts shadows, for the shadow-map pass.</summary>
    /// <param name="casters">The ground whose shadows can reach the view; null draws every caster.</param>
    public void DrawDepth(GroundRect? casters = null) => meshes.DrawDepth(casters);

    /// <summary>What stands on the ground, for the mirror pass (plan 09 · L10); null draws all of it.</summary>
    public void DrawStanding(GroundRect? view = null) => meshes.DrawStanding(view);

    /// <summary>Whether the scene has water that can mirror.</summary>
    public bool HasWater => meshes.HasWater;

    /// <summary>Hands the scene's water the mirror's target, or a texture of id 0 for none (plan 09 · L10).</summary>
    public void MirrorWater(Texture2D mirror) => meshes.MirrorWater(mirror);

    // ------------------------------------------------------------------ building the scene

    /// <summary>The whole of a map, built in one go.</summary>
    public static MapScene Build(Map map, FieldShaders shaders, Core.Season? season = null) => Finish(Prepare(map, null, season), shaders);

    /// <summary>
    /// A scene that is baked, laid out and packed for the GPU but not yet on it: the art of its own as images,
    /// every mesh in native memory. What is left is the uploading itself.
    /// </summary>
    public sealed class Prepared
    {
        public required MapScene Scene { get; init; }

        /// <summary>The art baked for this scene (its ground, its water mask, its sheet of buildings and props), each with the meshes drawn with it.</summary>
        internal List<(Image Image, bool Clamp, List<(Mesh Mesh, MeshPass Pass)> Meshes)> Own { get; } = new();

        /// <summary>The meshes drawn with the field's shared textures.</summary>
        internal List<(Texture2D Tex, MeshPass Pass, Mesh Mesh, (Vector3 Min, Vector3 Max)? Bounds)> Shared { get; } = new();

        /// <summary>The faces of the sheet of buildings and props that move, each with its frames as images.</summary>
        internal List<(string Key, Art Region, Image[] Frames, float Rate)> Moving { get; } = new();

        /// <summary>Uploads in all: a texture or a mesh each.</summary>
        public int Steps => Own.Sum(o => 1 + o.Meshes.Count) + Shared.Count;

        // What each upload step still to run holds in main memory (its image, its packed mesh, a moving face's frames),
        // in the steps' order; a step that has run leaves null in its place. Null until <see cref="Uploads"/> makes the steps.
        internal List<Action?>? Unsent;

        /// <summary>
        /// Lets go of whatever of the bake never reached the graphics card: a chunk dropped while its uploads were
        /// still to come (its place's ground changed, the season turned, the map was left behind) would otherwise keep
        /// its images and packed meshes in main memory for good, since only the upload steps free them. What was
        /// uploaded is the scene's, freed by <see cref="MapScene.Unload"/>. Safe to call twice.
        /// </summary>
        public void Discard()
        {
            if (Unsent != null)
            {
                foreach (var free in Unsent) free?.Invoke();
                Unsent.Clear();
            }
            else
            {
                foreach (var (image, _, meshes) in Own)
                {
                    Raylib.UnloadImage(image);
                    foreach (var (mesh, _) in meshes) FreePacked(mesh);
                }
                foreach (var (_, _, mesh, _) in Shared) FreePacked(mesh);
                foreach (var (_, _, frames, _) in Moving)
                    foreach (var frame in frames) Raylib.UnloadImage(frame);
            }
            Own.Clear();
            Shared.Clear();
            Moving.Clear();
            Settle();
        }

        private bool settled;

        /// <summary>Nothing of this bake is in main memory any more: wholly uploaded, or discarded. Counted once.</summary>
        internal void Settle()
        {
            if (settled) return;
            settled = true;
            Interlocked.Decrement(ref inMainMemory);
        }
    }

    // How many prepared scenes are baked and not yet wholly uploaded or discarded: what a tool watches for a leak
    private static int inMainMemory;

    /// <summary>
    /// The scenes baked whose art and meshes are still in main memory (uploading, waiting to, or forgotten): a chunk
    /// thrown away without <see cref="Prepared.Discard"/> stays counted for good, which is how a tool finds one.
    /// </summary>
    internal static int PreparedInMainMemory => Volatile.Read(ref inMainMemory);

    /// <summary>The buildings a scene of a map (or of one chunk of it) draws: those whose north-west corner is in it.</summary>
    public static IEnumerable<BuildingInfo> BuildingsIn(Map map, TileWindow? chunk)
    {
        foreach (var b in MapStructures.BuildingsOf(map))
            if (chunk == null || chunk.Value.Contains(b.X0, b.Y0)) yield return b;
    }

    /// <summary>
    /// Makes sure the shared textures a scene will look up exist, which only the thread that owns the window can
    /// do. Call it there before <see cref="Prepare"/> runs anywhere else.
    /// </summary>
    public static void Warm(Map map, TileWindow? chunk)
    {
        SceneTextures.Warm();
        if (map.IsIndoors) return;
        if (Summit.LookOf(map) is { } look)
        {
            _ = SceneTextures.CliffOf(look);
            _ = SceneTextures.RootOf(look);
            if (look == SummitLook.Roof) { _ = SceneTextures.PagodaEave; _ = SceneTextures.PagodaLower; _ = SceneTextures.PagodaWall; }
        }
        foreach (var b in BuildingsIn(map, chunk))
        {
            var style = BuildingArt.StyleOf(b, map.ArchitectureAt(b.X0, b.Y0));
            _ = SceneTextures.RoofTiles(style.RoofColor);
            // A castle's turrets are capped in its accent, not in its roof's colour
            if (style.Gear.HasFlag(RoofGear.Turrets)) _ = SceneTextures.RoofTiles(style.Accent);
            // An observatory's dome and a hall's cupola are white
            if (b.Kind == BuildingKind.Observatory || style.Gear.HasFlag(RoofGear.Cupola)) _ = SceneTextures.RoofTiles(BuildingArt.SnowRoof);
        }
    }

    /// <summary>
    /// Bakes and lays out a map, or one chunk of a streamed map, without touching the GPU (the shared textures
    /// it looks up must exist: see <see cref="Warm"/>).
    /// </summary>
    /// <param name="season">The season the field is baked in (plan 22 · U3): null for a region without seasons. A room takes none.</param>
    /// <summary>
    /// Smoke climbing from a chimney's top (plan 23 · Z17, life; style guide, "Props", "Hisui's village"): a card of four
    /// frames standing on the chimney's mark, its puffs rising in whole texels as a fountain's water moves.
    /// </summary>
    private static void Smoke(KitBuilder kit, Vector3 chimneyTop)
    {
        kit.Origin = chimneyTop;
        kit.Sprite(kit.Frames("hisui.smoke", Landmarks.SmokeWidth, Landmarks.SmokeHeight, Landmarks.MovingFrames, 3f, Landmarks.PaintChimneySmoke), 0f, 0f);
    }

    public static Prepared Prepare(Map map, TileWindow? chunk = null, Core.Season? season = null)
    {
        var scene = new MapScene(map, chunk) { Season = map.IsIndoors ? null : season };
        var batches = new MeshBatches();

        PixelCanvas? waterMask = null;
        PixelCanvas ground;
        // A room of several chunks (plan 22, wave 48: the Nimbasa Gym, Join Avenue) is drawn a chunk at a time, and each
        // chunk's floor takes its own part of the room's floor: its texture coordinates run over the chunk alone
        if (map.IsIndoors && chunk is { } part)
        {
            ground = GroundBaker.BakeInterior(map, out var pools).Crop(part.X * GroundBaker.ArtTile, part.Y * GroundBaker.ArtTile, part.Width * GroundBaker.ArtTile, part.Height * GroundBaker.ArtTile);
            waterMask = pools?.Crop(part.X * GroundBaker.ArtTile, part.Y * GroundBaker.ArtTile, part.Width * GroundBaker.ArtTile, part.Height * GroundBaker.ArtTile);
        }
        else if (map.IsIndoors) ground = GroundBaker.BakeInterior(map, out waterMask);
        else if (chunk is { } window) ground = PixelGround.Bake(map, window, PixelGround.ChunkPad, worldSeeds: true, scene.Season, out waterMask);
        else ground = PixelGround.Bake(map, scene.Margin, MapStructures.BuildingsOf(map), out waterMask);

        // Buildings and props are painted face by face into one sheet of art for the scene
        var prepared = new Prepared { Scene = scene };
        // A room that is stood in has its art at four times the fineness, and models in place of painted boxes
        bool round = RoomInTheRound.Is(map);
        var kit = new KitBuilder(round ? new ArtSheet { FineBy = 4, Span = 1024 } : new ArtSheet(), scene.VS)
        {
            OnPale = map.IsIndoors ? null : (x, z) => map.InBounds((int)MathF.Floor(x), (int)MathF.Floor(z)) && map.GetGroundTile((int)MathF.Floor(x), (int)MathF.Floor(z)) == TileType.Paving
        };
        MeshBuilder groundMesh = new(), waterMesh = new();
        scene.AddGround(groundMesh, batches.For(SceneTextures.White, MeshPass.Ground));

        if (map.IsIndoors)
        {
            scene.AddInterior(batches, kit);
            if (waterMask != null) scene.AddWater(waterMesh, batches);
            scene.AddFaces(batches);
        }
        else if (Summit.Of(map) is { Abroad: true } high) scene.AddAbroad(high, batches, kit);
        else if (Summit.Of(map) is { } summit)
        {
            scene.AddSummitEdges(summit, batches);
            scene.AddSummitThings(summit, kit);
        }
        else
        {
            if (waterMask != null) scene.AddWater(waterMesh, batches);
            scene.AddFaces(batches);
            scene.AddClimbs(batches);
            scene.AddTrees(batches);
            scene.AddTallGrass(batches);
            if (map.IsUnderwater) scene.AddKelp(batches.For(SceneTextures.Kelp, MeshPass.Ground));
            scene.AddLawnDetail(batches);
            if (map.IsCave) scene.AddCaveThings(batches);
            else if (!map.IsVoid && !map.IsUnderwater) scene.AddCrags(batches);
            if (map.IsVoid) { scene.AddLedges(batches); scene.AddStrange(batches); } else scene.AddBanks(groundMesh, batches);

            var targets = new BuildingTargets
            {
                RoofTiles = color => batches.For(SceneTextures.RoofTiles(color)),
                PublicLight = batches.For(SceneTextures.LightPool, MeshPass.Light),
                HomeLight = batches.For(SceneTextures.LightPool, MeshPass.HomeLight)
            };
            // A building stands on the ground at the foot of its front wall
            foreach (var b in BuildingsIn(map, chunk))
            {
                int marked = kit.Marks.Count;
                var town = map.ArchitectureAt(b.X0, b.Y0);
                BuildingModels.Add(kit, b, BuildingArt.StyleOf(b, town, GrownScale.Of(map)), targets, Relief.At(map, b.X0 + b.Width / 2f, b.Y1 + 0.5f));
                HouseFronts.Add(kit, map, b, town);
                Rooftops.Add(kit, b, BuildingArt.StyleOf(b, town, GrownScale.Of(map)), town, targets.RoofTiles);
                // Hisui's village keeps its hearths lit: smoke climbs from its chimneys (plan 23 · Z17, life)
                // and everywhere else five chimneys of nine have a fire under them (style guide, "Livelier land")
                if (town == Architecture.Hisuian ? b.Model.Length == 0 : Rand(b.X0, b.Y0, 651) < 5f / 9f)
                    for (int i = marked; i < kit.Marks.Count; i++) Smoke(kit, kit.Marks[i]);
            }
            // (nothing of the map's stands past its edge)
            if (scene.content.Width > 0) OutdoorProps.Add(kit, map, batches.For(SceneTextures.LampGlow, MeshPass.Light), chunk);
            if (scene.content.Width > 0) Railings.Add(kit, map, batches.For(SceneTextures.LampGlow, MeshPass.Light), scene.content);
            if (scene.content.Width > 0) GreatBridges.Add(kit, map, scene.content);
            // Steam out of some of the lids in a great city's streets
            foreach (var lid in TownGround.Of(map).Lids)
                if (lid.Steams && scene.content.Contains(lid.X, lid.Y)) Smoke(kit, new Vector3(lid.X + 0.5f, Relief.At(map, lid.X + 0.5f, lid.Y + 0.5f) + 0.02f, lid.Y + 0.55f));
        }

        // Everything is packed here, so the thread that owns the window is left with the uploads alone
        static List<(Mesh, MeshPass)> Packed(params (MeshBuilder Builder, MeshPass Pass)[] meshes)
        {
            var packed = new List<(Mesh, MeshPass)>();
            foreach (var (builder, pass) in meshes)
                if (builder.VertexCount > 0) packed.Add((builder.Pack(), pass));
            return packed;
        }

        // (under a floor of the room's own make the baked one is never seen)
        if (round && (map.HasRelief || !OpenWorld.OpenMonumentArt.HasShell(map))) ground = FineArt.Upscale(ground, ground.Width * ground.Height <= 600_000 ? 4 : 2);
        prepared.Own.Add((ground.ToImage(), false, Packed((groundMesh, MeshPass.Ground))));
        if (waterMask != null && waterMesh.VertexCount > 0)
            prepared.Own.Add((waterMask.ToImage(), false, Packed((waterMesh, MeshPass.Water))));
        if (kit.Solid.VertexCount + kit.Flat.VertexCount > 0)
        {
            var art = kit.Sheet.ToCanvas().ToImage();
            foreach (var (key, region, frames, rate) in kit.Sheet.Moving)
            {
                int by = kit.Sheet.FineBy;
                prepared.Moving.Add((key, new Art(region.X * by, region.Y * by, region.Width * by, region.Height * by), frames.Select(f => (by > 1 ? FineArt.Upscale(f, by) : f).ToImage()).ToArray(), rate));
            }
            kit.Finish();
            prepared.Own.Add((art, true, Packed((kit.Solid, MeshPass.Opaque), (kit.Flat, MeshPass.Ground))));
        }
        foreach (var (tex, pass, chunked, builder) in batches.All)
            if (builder.VertexCount > 0) prepared.Shared.Add((tex, pass, builder.Pack(), chunked ? builder.Bounds() : null));
        Interlocked.Increment(ref inMainMemory);
        return prepared;
    }

    /// <summary>
    /// The uploads a prepared scene needs, one texture or one mesh to a step, in the order they must run. They
    /// must run on the thread that owns the window; the scene can be drawn once the last has.
    /// </summary>
    public static Queue<Action> Uploads(Prepared prepared, FieldShaders shaders)
    {
        var scene = prepared.Scene;
        scene.meshes = new SceneMeshes();
        var steps = new Queue<Action>();
        // Beside each step, what it still holds in main memory, for a scene dropped before its last step has run
        // (Prepared.Discard); the step that has run has nothing left to free, and the last one settles the bake
        var unsent = prepared.Unsent = new List<Action?>();
        int left = 0;
        void Step(Action upload, Action free)
        {
            int at = unsent.Count;
            unsent.Add(free);
            left++;
            steps.Enqueue(() =>
            {
                upload();
                unsent[at] = null;
                if (--left == 0) prepared.Settle();
            });
        }

        foreach (var (image, clamp, meshes) in prepared.Own)
        {
            // The steps that upload the meshes use the texture the step before them makes
            Texture2D texture = default;
            Step(() =>
            {
                texture = Gpu.TextureFromImage(image, "chunk");
                Raylib.UnloadImage(image);
                Raylib.SetTextureFilter(texture, RoomInTheRound.Is(scene.Map) ? TextureFilter.Bilinear : TextureFilter.Point);
                scene.ownTextures.Add(texture);
                if (!clamp) return;
                // The sheet of buildings and props: its moving faces will be redrawn into it frame by frame
                Raylib.SetTextureWrap(texture, TextureWrap.Clamp);
                foreach (var (key, region, frames, rate) in prepared.Moving)
                    scene.moving.Add(new MovingArt(texture, new Rectangle(region.X, region.Y, region.Width, region.Height), frames, new FaceFrames(key, frames.Length, rate)));
            }, () =>
            {
                Raylib.UnloadImage(image);
                // The moving faces' frames are the scene's only once this step has handed them over
                if (!clamp) return;
                foreach (var (_, _, frames, _) in prepared.Moving)
                    foreach (var frame in frames) Raylib.UnloadImage(frame);
            });
            foreach (var (packed, pass) in meshes)
                Step(() => scene.meshes.Add(OnGpu(packed), texture, pass, null, shaders), () => FreePacked(packed));
        }

        foreach (var (tex, pass, packed, bounds) in prepared.Shared)
            Step(() => scene.meshes.Add(OnGpu(packed), tex, pass, bounds, shaders), () => FreePacked(packed));
        // A scene of nothing at all has no step to settle it
        if (left == 0) prepared.Settle();
        return steps;
    }

    /// <summary>Frees a packed mesh that will never be uploaded (the main memory <see cref="MeshBuilder.Pack"/> gave it).</summary>
    private static unsafe void FreePacked(Mesh mesh)
    {
        Raylib.MemFree(mesh.Vertices);
        Raylib.MemFree(mesh.TexCoords);
        Raylib.MemFree(mesh.Normals);
        Raylib.MemFree(mesh.Colors);
    }

    /// <summary>
    /// Uploads a packed mesh and lets go of its copy in main memory: the GPU has it now, and a streamed world
    /// would otherwise keep every chunk's geometry twice.
    /// </summary>
    private static unsafe Mesh OnGpu(Mesh mesh)
    {
        Gpu.Upload(ref mesh, "chunk");
        Raylib.MemFree(mesh.Vertices); mesh.Vertices = null;
        Raylib.MemFree(mesh.TexCoords); mesh.TexCoords = null;
        Raylib.MemFree(mesh.Normals); mesh.Normals = null;
        Raylib.MemFree(mesh.Colors); mesh.Colors = null;
        return mesh;
    }

    /// <summary>Uploads a prepared scene in one go. Must run on the thread that owns the window.</summary>
    public static MapScene Finish(Prepared prepared, FieldShaders shaders)
    {
        var steps = Uploads(prepared, shaders);
        while (steps.Count > 0) steps.Dequeue()();
        return prepared.Scene;
    }

    /// <summary>Frees the scene's meshes and the textures baked for it, when its chunk of the world is left behind.</summary>
    public void Unload()
    {
        meshes.Unload();
        foreach (var texture in ownTextures) Gpu.Unload(texture);
        ownTextures.Clear();
        foreach (var art in moving)
            foreach (var frame in art.Frames) Raylib.UnloadImage(frame);
        moving.Clear();
    }

    private sealed class MovingArt(Texture2D texture, Rectangle rect, Image[] frames, FaceFrames clock)
    {
        public Texture2D Texture { get; } = texture;
        public Rectangle Rect { get; } = rect;
        public Image[] Frames { get; } = frames;
        public FaceFrames Clock { get; } = clock;
    }

    private readonly List<MovingArt> moving = new();

    /// <summary>
    /// Shows the frame each moving face of the scene's art has reached (a fountain's water, a turbine's blades) or
    /// is held on (a machine's tray, a PC's screen) by redrawing its rectangle of the sheet, and only when the frame
    /// has changed. Call on the thread that owns the window, before drawing.
    /// </summary>
    public unsafe void Animate(double time)
    {
        foreach (var art in moving)
            if (art.Clock.Turn(time) is { } frame)
                Raylib.UpdateTextureRec(art.Texture, art.Rect, art.Frames[frame].Data);
    }

    /// <summary>
    /// Asks a held face of the scene's art for the frame a set piece has reached (plan 09 · L12): the next
    /// <see cref="Animate"/> redraws it if that isn't the frame it shows. A scene with no such face does nothing, so
    /// whoever plays a piece need not know which rooms have its machine.
    /// </summary>
    public void Hold(string key, int frame)
    {
        foreach (var art in moving)
            if (art.Clock.Key == key) art.Clock.Hold(frame);
    }

    /// <summary>
    /// Asks every held face whose key begins with <paramref name="prefix"/> for a frame, but the one named, which is
    /// asked for its own: a room's PCs are all dark but the one switched on.
    /// </summary>
    public void HoldEach(string prefix, int frame, string? but = null, int butFrame = 0)
    {
        foreach (var art in moving)
            if (art.Clock.IsHeld && art.Clock.Key.StartsWith(prefix, StringComparison.Ordinal))
                art.Clock.Hold(art.Clock.Key == but ? butFrame : frame);
    }

    /// <summary>The frame a face of the scene's art shows now, by its key; null when the scene has no such face. For tools and tests.</summary>
    public int? FrameShown(string key)
    {
        foreach (var art in moving)
            if (art.Clock.Key == key) return art.Clock.Shown;
        return null;
    }

    private TileType? TypeAt(int x, int y) => GroundBaker.TypeAt(Map, x, y);

    // Whether the land goes on past this map's edge (style guide, "Livelier land", "Past the edge")
    private readonly bool goesOn;

    private static float Rand(int x, int y, int salt) => GroundBaker.Rand01(x, y, salt);

    private static readonly Vector3 Up = Vector3.UnitY;
    private static readonly Vector3 South = Vector3.UnitZ;

    // ------------------------------------------------------------------ ground & water

    private void AddGround(MeshBuilder b, MeshBuilder flat)
    {
        float tilesW = ground.Width, tilesH = ground.Height;
        var pagoda = Summit.Of(Map) is { Look: SummitLook.Roof } roof ? roof : null;
        for (int ty = ground.Y; ty < ground.Bottom; ty++)
        {
            for (int tx = ground.X; tx < ground.Right; tx++)
            {
                var t = TypeAt(tx, ty);
                if (t == null) continue;
                if (Map.IsIndoors && !IsInteriorFloor(tx, ty, t.Value)) continue;
                // Under the Distortion World's islands there is no ground: the void shows through
                if (t == TileType.Void) continue;

                float u0 = (tx - ground.X) / tilesW, u1 = (tx - ground.X + 1) / tilesW;
                float v0 = (ty - ground.Y) / tilesH, v1 = (ty - ground.Y + 1) / tilesH;
                if (!Map.HasRelief)
                {
                    b.Quad(new(tx, 0, ty + 1), new(tx + 1, 0, ty + 1), new(tx + 1, 0, ty), new(tx, 0, ty),
                        new(u0, v1), new(u1, v1), new(u1, v0), new(u0, v0), Color.White, Up);
                    continue;
                }

                // (the Bell Tower's roof is laid to its own hips and eaves, not a tile at a time)
                if (pagoda?.Walked(tx, ty) == false)
                {
                    AddRoofTile(b, tx, ty, u0, v0, u1, v1);
                    continue;
                }
                // With relief each tile lies at its own corners' heights: flat, a slope, or a bank up to a higher neighbour
                var (nw, ne, sw, se) = Relief.Corners(Map, tx, ty);
                if (Relief.Deck(Map, tx, ty) is { } deck)
                {
                    // A bridge: its boards at the deck's height. Water runs on under it (the water's own mesh
                    // draws that); over dry ground the ground under it is drawn in shade. A boardwalk lies a
                    // hair above the water it rests on. (In a cave the shade is the rock's, not a lawn's: the Seafoam
                    // Islands' B2F, plan 20 · J15, had a strip of green under its plank bridge.)
                    if (!GroundBaker.IsWaterAt(Map, tx, ty) && deck - MathF.Max(MathF.Max(nw, ne), MathF.Max(sw, se)) > 0.3f)
                        flat.Quad(new(tx, sw, ty + 1), new(tx + 1, se, ty + 1), new(tx + 1, ne, ty), new(tx, nw, ty), default, default, default, default,
                            Map.IsCave && !Map.IsIndoors && Map.CaveLook == CaveLook.Rock ? UnderRock(CaveKinds.StoneOf(CaveKinds.Of(Map)))
                            : Map.IsIndoors || Map.IsCave ? new Color(52, 46, 52, 255) : new Color(70, 96, 78, 255), Up);
                    nw = ne = sw = se = deck + WaterLevel * 3f;
                }

                // Stairs and ramps catch the light as slopes, though less than they would in life, so every flight
                // keeps its treads readable; a bank that only meets its neighbour is lit as flat ground
                if (AddBroken(b, tx, ty, nw)) continue;
                var (slopeX, slopeZ) = Map.SlopeAt(tx, ty);
                var normal = slopeX == 0f && slopeZ == 0f ? Up : Vector3.Normalize(new Vector3(-slopeX, 2f, -slopeZ));
                b.Quad(new(tx, sw, ty + 1), new(tx + 1, se, ty + 1), new(tx + 1, ne, ty), new(tx, nw, ty),
                    new(u0, v1), new(u1, v1), new(u1, v0), new(u0, v0), Color.White, normal);
            }
        }

        // A chunk has its neighbours all round it; a whole map ends, and needs something beyond its edge
        if (!Map.IsIndoors && Chunk == null)
        {
            // Far skirt so nothing past the forest margin ever shows the clear color
            var skirt = new Color(56, 134, 88, 255);
            float x0 = -Margin, x1 = Map.Width + Margin, z0 = -Margin, z1 = Map.Height + Margin, far = 80f, y = -0.02f;
            void Skirt(float ax, float az, float bx, float bz) =>
                flat.Quad(new(ax, y, bz), new(bx, y, bz), new(bx, y, az), new(ax, y, az), default, default, default, default, skirt, Up);
            Skirt(x0 - far, z0 - far, x1 + far, z0);
            Skirt(x0 - far, z1, x1 + far, z1 + far);
            Skirt(x0 - far, z0, x0, z1);
            Skirt(x1, z0, x1 + far, z1);
        }
    }

    // ------------------------------------------------------------------ relief

    /// <summary>The drawn height of the ground at a point of the map (0 on a map without relief).</summary>
    private float Y(float x, float z) => Relief.At(Map, x, z);

    private static bool IsRocky(TileType type) => type is TileType.Rock or TileType.Snow or TileType.Ice or TileType.CaveFloor or TileType.CaveWall or TileType.CaveMouth
        or TileType.DistortionGround or TileType.DistortionSlab;

    /// <summary>
    /// The faces between levels (style guide, "Relief"): wherever a tile stands higher than its neighbour to the
    /// south, east or west by more than a slope takes up, a wall from the lower ground to the higher, in earth
    /// under grass and in rock under rock. They cast shadows; the flat ground does not.
    /// </summary>
    private void AddFaces(MeshBatches batches)
    {
        if (!Map.HasRelief) return;
        var earth = batches.For(SceneTextures.BankFaceIn(Palette, Land));
        // A cave that is a building stands its levels on its own faces: dressed stone, charred planks (plan 20, wave 77)
        // and every other cave in its own kind of rock (style guide, "Caves", "Kinds of cave")
        CaveKind? kind = Map.IsCave && !Map.IsIndoors && Map.CaveLook == CaveLook.Rock ? CaveKinds.Of(Map) : null;
        // and the open country's cliffs in crags ("Livelier land", "Crags and the edges of woods")
        var rock = batches.For(kind is { } cut ? SceneTextures.CaveRock(cut) : Map.CaveLook != CaveLook.Rock ? SceneTextures.CaveFace(Map.CaveLook)
            : Map.IsVoid ? SceneTextures.DistortionFace : Map.IsIndoors || Map.IsUnderwater ? SceneTextures.RockFace : SceneTextures.CragFaceIn(Land));
        // (in snow country under a lip of snow and icicles)
        var (bareRock, bareEarth) = (rock, earth);
        MeshBuilder? whiteRock = null, whiteEarth = null;
        bool capped = kind == null && Map.CaveLook == CaveLook.Rock && !Map.IsIndoors && !Map.IsVoid && !Map.IsUnderwater;
        var beams = batches.For(SceneTextures.White);
        var beam = GreatBridges.Of(Map) is { } great ? GreatBridges.SteelOf(great).Dark : new Color(104, 74, 54, 255);
        var legs = new List<DeckLeg>();
        // In the Distortion World an island's edge over the void is its underside, ending in points of rock
        var under = Map.IsVoid ? batches.For(SceneTextures.IslandUnderside) : null;
        bool Over(int x, int y) => under != null && TypeAt(x, y) == TileType.Void;

        // In a room only the floor has faces, and only toward more of the floor: its walls stand on its highest ground
        bool Drawn(int x, int y) => !Map.IsIndoors || Map.InBounds(x, y) && IsInteriorFloor(x, y, Map.GetGroundTile(x, y));
        var hall = HallFace(batches);
        // A room's void is the dark under a Gym's pieces (the Sunyshore Gym's gears): a floor's face beside it runs down
        // to the room's lowest ground, whatever walkway lies level with the floor there, so the floor reads as a deck
        float? dark = Map.IsIndoors ? Darkest() : null;
        // A wooden tower's and the Violet Gym's floors each stand on WellDepth of posts, whatever the floors round them do
        // (plan 20, wave 77): their walkways read as decks, not as scaffolds as tall as the hall
        bool decks = Map.Interior is InteriorStyle.Tower or InteriorStyle.Aerie;
        float wellFoot = 0f;
        (float NW, float NE, float SW, float SE) Beyond(int x, int y) =>
            dark is { } d && TypeAt(x, y) == TileType.Void ? decks ? (wellFoot, wellFoot, wellFoot, wellFoot) : (d, d, d, d) : Relief.Corners(Map, x, y);

        // (and past an edge where the land goes on)
        bool There(int x, int y) => goesOn || Map.InBounds(x, y);
        for (int ty = ground.Y; ty < ground.Bottom; ty++)
            for (int tx = ground.X; tx < ground.Right; tx++)
            {
                if (!There(tx, ty) || !Drawn(tx, ty)) continue;
                if (capped)
                {
                    bool white = Lying(tx, ty);
                    (rock, earth) = white ? (whiteRock ??= batches.For(SceneTextures.SnowFaceIn(Land)), whiteEarth ??= batches.For(SceneTextures.BankFaceIn(SeasonPalette.Winter, Land))) : (bareRock, bareEarth);
                }
                // The void has no ground, so no edge of its own: only an island's edge over it shows. Nor has a room's:
                // what stands over it is a Gym's own piece (the Sunyshore Gym's gears), drawn apart
                if ((under != null || Map.IsIndoors) && TypeAt(tx, ty) == TileType.Void) continue;
                var (nw, ne, sw, se) = Relief.Corners(Map, tx, ty);
                wellFoot = MathF.Min(MathF.Min(nw, ne), MathF.Min(sw, se)) - WellDepth;
                // (a wooden tower's floors stand on timber and a built cave's on its own face, whatever ground each tile is)
                var face = Map.CaveLook != CaveLook.Rock ? rock
                    : Map.Interior is InteriorStyle.Tower or InteriorStyle.Aerie ? hall!
                    : IsRocky(TypeAt(tx, ty) ?? TileType.Grass) ? rock
                    // (nothing in a cave is earth under grass: whatever its ground, it stands on the cave's rock)
                    : hall ?? (kind != null ? rock : earth);

                // Each edge against the matching edge of the tile beyond it; a face that would look north is never seen
                float wide = face == rock && Map.CaveLook == CaveLook.Rock && kind is not (CaveKind.Ruin or CaveKind.Timber) ? NatureArt.RockFaceTiles : face == earth ? Turf.FaceTiles : 1f;
                bool island = under != null && TypeAt(tx, ty) != TileType.Void;
                if (There(tx, ty + 1) && Drawn(tx, ty + 1))
                {
                    var s = Beyond(tx, ty + 1);
                    if (island && Over(tx, ty + 1)) Underside(under!, new(tx, 0, ty + 1), sw, new(tx + 1, 0, ty + 1), se, South, tx);
                    else if (!BrokenFaces(face, tx, ty, 0, 1, sw, se, s.NW, s.NE, wide)) Face(face, new(tx, 0, ty + 1), sw, s.NW, new(tx + 1, 0, ty + 1), se, s.NE, South, tx, wide);
                }
                if (There(tx + 1, ty) && Drawn(tx + 1, ty))
                {
                    var e = Beyond(tx + 1, ty);
                    if (island && Over(tx + 1, ty)) Underside(under!, new(tx + 1, 0, ty + 1), se, new(tx + 1, 0, ty), ne, Vector3.UnitX, ty);
                    else if (!BrokenFaces(face, tx, ty, 1, 0, ne, se, e.NW, e.SW, wide)) Face(face, new(tx + 1, 0, ty + 1), se, e.SW, new(tx + 1, 0, ty), ne, e.NW, Vector3.UnitX, ty, wide);
                }
                if (There(tx - 1, ty) && Drawn(tx - 1, ty))
                {
                    var w = Beyond(tx - 1, ty);
                    if (island && Over(tx - 1, ty)) Underside(under!, new(tx, 0, ty), nw, new(tx, 0, ty + 1), sw, -Vector3.UnitX, ty);
                    else if (!BrokenFaces(face, tx, ty, -1, 0, nw, sw, w.NE, w.SE, wide)) Face(face, new(tx, 0, ty), nw, w.NE, new(tx, 0, ty + 1), sw, w.SE, -Vector3.UnitX, ty, wide);
                }
                InnerFaces(face, tx, ty, nw, wide);
                // (a rock's side to the north is never seen, but what stands casts the shadows and the ground on top of it none: without
                // it the sun came through to the ground beyond in bars)
                if (Map.InBounds(tx, ty - 1) && Ridges.On(Map) && Ridges.IsRock(Map, tx, ty))
                {
                    var n = Relief.Corners(Map, tx, ty - 1);
                    if (!BrokenFaces(face, tx, ty, 0, -1, nw, ne, n.SW, n.SE, wide)) Face(face, new(tx + 1, 0, ty), ne, n.SE, new(tx, 0, ty), nw, n.SW, -South, tx, wide);
                }

                // A bridge of a cave's own rock is a slab of it, its broken side seen along each side that is open
                if (Map.IsCave && Map.GetGroundTile(tx, ty) != TileType.Planks && Relief.Deck(Map, tx, ty) is { } slab)
                {
                    float foot = slab - RockDeckDepth, along = Map.CaveLook == CaveLook.Rock ? NatureArt.RockFaceTiles : 1f;
                    if (Relief.Deck(Map, tx, ty + 1) == null) Face(rock, new(tx, 0, ty + 1), slab, foot, new(tx + 1, 0, ty + 1), slab, foot, South, tx, along);
                    if (Relief.Deck(Map, tx + 1, ty) == null) Face(rock, new(tx + 1, 0, ty + 1), slab, foot, new(tx + 1, 0, ty), slab, foot, Vector3.UnitX, ty, along);
                    if (Relief.Deck(Map, tx - 1, ty) == null) Face(rock, new(tx, 0, ty), slab, foot, new(tx, 0, ty + 1), slab, foot, -Vector3.UnitX, ty, along);
                    // (its far side is never seen, so the edge over the way behind it is drawn on its top, as rock's is)
                    if (Relief.Deck(Map, tx, ty - 1) == null && slab - Relief.At(Map, tx + 0.5f, ty - 0.5f) >= Relief.WeldLimit)
                    {
                        const float rim = 2f / 32f;
                        float y = slab + WaterLevel * 4f;
                        beams.Quad(new(tx, y, ty + rim), new(tx + 1, y, ty + rim), new(tx + 1, y, ty), new(tx, y, ty), default, default, default, default,
                            CaveKinds.StoneOf(kind ?? CaveKind.Stone).TopRim, Up);
                    }
                }
                // Any other bridge's deck has a beam along each side that is open
                else if (Relief.Deck(Map, tx, ty) is { } deck)
                {
                    const float depth = BeamDepth;
                    void Beam(Vector3 a, Vector3 c, Vector3 normal) =>
                        beams.Quad(a with { Y = deck - depth }, c with { Y = deck - depth }, c with { Y = deck }, a with { Y = deck }, default, default, default, default, beam, normal);
                    if (Relief.Deck(Map, tx, ty + 1) == null) Beam(new(tx, 0, ty + 1), new(tx + 1, 0, ty + 1), South);
                    if (Relief.Deck(Map, tx + 1, ty) == null) Beam(new(tx + 1, 0, ty + 1), new(tx + 1, 0, ty), Vector3.UnitX);
                    if (Relief.Deck(Map, tx - 1, ty) == null) Beam(new(tx, 0, ty), new(tx, 0, ty + 1), -Vector3.UnitX);

                    // A bridge of planks stands on legs (style guide, "Relief", "A bridge stands on legs")
                    legs.Clear();
                    LegsOf(Map, tx, ty, legs);
                    foreach (var leg in legs)
                        beams.Quad(new(leg.X0, leg.Foot, leg.Z), new(leg.X1, leg.Foot, leg.Z), new(leg.X1, leg.Top, leg.Z), new(leg.X0, leg.Top, leg.Z), default, default, default, default, beam, South);
                }
            }
    }

    /// <summary>How thick a bridge of a cave's own rock is, in tiles: room is left under it for whoever walks there to be seen going in.</summary>
    internal const float RockDeckDepth = 0.6f;

    // The way under one: the floor in the dark of the rock over it
    private static Color UnderRock(CaveStone stone) => PixelCanvas.Mix(stone.Floor, stone.Top, 0.6f);

    /// <summary>
    /// The faces climbed with Rock Climb (style guide, "Relief", "A face that is climbed"): a sheet of holds down the
    /// world's own slope, in the stone of the rock round it, its rows running down whichever way the face falls.
    /// </summary>
    private void AddClimbs(MeshBatches batches)
    {
        if (!Map.HasRelief) return;
        MeshBuilder? holds = null;
        for (int ty = ground.Y; ty < ground.Bottom; ty++)
            for (int tx = ground.X; tx < ground.Right; tx++)
            {
                if (!Map.InBounds(tx, ty) || !FieldMovement.IsRockFace(Map.BehaviourAt(tx, ty))) continue;
                holds ??= batches.For(Map.IsCave ? SceneTextures.CaveHolds(CaveKinds.Of(Map)) : SceneTextures.CragHoldsIn(Land), MeshPass.Ground);
                const float lift = WaterLevel * 2f;
                var (nw, ne, sw, se) = Relief.Corners(Map, tx, ty);
                var (slopeX, slopeZ) = Map.SlopeAt(tx, ty);
                // Where a corner of the tile lies on the art, whose rows run downhill
                Vector2 On(float x, float z) => Map.BehaviourAt(tx, ty) == TileBehavior.RockClimbEastWest
                    ? slopeX > 0f ? new(z, -x) : new(-z, x)
                    : slopeZ > 0f ? new(-x, -z) : new(x, z);
                holds.Quad(new(tx, sw + lift, ty + 1), new(tx + 1, se + lift, ty + 1), new(tx + 1, ne + lift, ty), new(tx, nw + lift, ty),
                    On(tx, ty + 1), On(tx + 1, ty + 1), On(tx + 1, ty), On(tx, ty), Color.White, Vector3.Normalize(new Vector3(-slopeX, 2f, -slopeZ)));
            }
    }

    /// <summary>A leg under a bridge's deck: a post seen from the south, from <c>X0</c> to <c>X1</c> on the line <c>Z</c>, from what it stands on up to the beam.</summary>
    internal readonly record struct DeckLeg(float X0, float X1, float Z, float Foot, float Top);

    /// <summary>How deep the beam along a deck's open side is, in tiles.</summary>
    internal const float BeamDepth = 0.22f;

    /// <summary>
    /// The legs a tile of a bridge's deck stands on (style guide, "Relief", "A bridge stands on legs"), added to
    /// <paramref name="into"/>: none unless the deck is of planks, in the open, a tile or more over what is under it.
    /// Beside an open west or east edge, just outside the planks, on every second line between rows; under an open
    /// south edge, flush with the beam, on every line between columns. The lines are the map's own, so every chunk
    /// stands the same legs, and a leg stands only where the ground on both sides of its line lies a tile or more
    /// under the deck (none against the bank a bridge ends on). No GPU.
    /// </summary>
    internal static void LegsOf(Map map, int tx, int ty, List<DeckLeg> into)
    {
        // (a great bridge stands on its arches: GreatBridges)
        if (map.IsIndoors || map.IsCave || map.IsVoid || map.GetGroundTile(tx, ty) != TileType.Planks || GreatBridges.Of(map) != null) return;
        if (Relief.Deck(map, tx, ty) is not { } deck) return;
        const float w = LegTexels / 32f;
        bool Planks(int x, int y) => Relief.Deck(map, x, y) is { } other && MathF.Abs(other - deck) < 0.01f;
        // What a leg at a line stands on: the higher of the ground on its two sides
        float? Foot(float ax, float az, float bx, float bz)
        {
            float a = Relief.At(map, ax, az), b = Relief.At(map, bx, bz);
            return deck - MathF.Min(a, b) >= LegLeast && deck - MathF.Max(a, b) >= LegLeast ? MathF.Max(a, b) : null;
        }
        float top = deck - BeamDepth;
        if (ty % 2 == 0 && Planks(tx, ty - 1))
        {
            if (Relief.Deck(map, tx - 1, ty) == null && Relief.Deck(map, tx - 1, ty - 1) == null
                && Foot(tx - w / 2f, ty - 0.5f, tx - w / 2f, ty + 0.5f) is { } west) into.Add(new DeckLeg(tx - w, tx, ty, west, top));
            if (Relief.Deck(map, tx + 1, ty) == null && Relief.Deck(map, tx + 1, ty - 1) == null
                && Foot(tx + 1 + w / 2f, ty - 0.5f, tx + 1 + w / 2f, ty + 0.5f) is { } east) into.Add(new DeckLeg(tx + 1, tx + 1 + w, ty, east, top));
        }
        if (Relief.Deck(map, tx, ty + 1) == null && Planks(tx - 1, ty) && Relief.Deck(map, tx - 1, ty + 1) == null
            && Foot(tx - 0.5f, ty + 1 + w / 2f, tx + 0.5f, ty + 1 + w / 2f) is { } south) into.Add(new DeckLeg(tx - 3f / 32f, tx + 2f / 32f, ty + 1, south, top));
    }

    /// <summary>How wide a bridge's leg is, in texels, and how far over what is under it a deck must stand to have any: a tile.</summary>
    internal const int LegTexels = 5;
    internal const float LegLeast = 1f;

    /// <summary>The lowest drawn ground of a room, or null where it has no void to stand over.</summary>
    private float? Darkest()
    {
        float? low = null;
        bool any = false;
        for (int ty = 0; ty < Map.Height; ty++)
            for (int tx = 0; tx < Map.Width; tx++)
            {
                if (Map.GetGroundTile(tx, ty) == TileType.Void) any = true;
                float h = Relief.At(Map, tx + 0.5f, ty + 0.5f);
                if (low == null || h < low) low = h;
            }
        // A wooden tower's and the Violet Gym's dark lies two tiles under their lowest floor, so even a floor level with the
        // rest stands on its posts over it (plan 20, wave 77; style guide, "A wooden tower")
        if (any && Map.Interior is InteriorStyle.Tower or InteriorStyle.Aerie) return low - WellDepth;
        return any ? low : null;
    }

    /// <summary>How far under its lowest floor the dark of a wooden tower lies, in tiles.</summary>
    internal const float WellDepth = 2f;

    /// <summary>
    /// One face along a tile's edge from <paramref name="a"/> to <paramref name="b"/> (their heights are filled
    /// in here): from the lower ground beyond the edge up to this tile's own, wherever this tile is the higher.
    /// </summary>
    /// <param name="along">Where the edge starts along the face, in tiles, and <paramref name="wide"/> how many tiles one width of its art covers.</param>
    /// <param name="length">How much of a tile the face is long.</param>
    private void Face(MeshBuilder mesh, Vector3 a, float topA, float bottomA, Vector3 b, float topB, float bottomB, Vector3 normal, float along, float wide, float length = 1f)
    {
        const float least = 0.02f;
        if (topA - bottomA < least && topB - bottomB < least) return;
        bottomA = MathF.Min(bottomA, topA);
        bottomB = MathF.Min(bottomB, topB);

        // The art keeps square texels on screen: 32 columns to the tile and, seen from this steep, about 16 rows
        float rows = GroundBaker.ArtTile / VS, sheet = NatureArt.FaceCap + NatureArt.FaceBody;
        float u0 = along / wide, u1 = (along + length) / wide;
        void Piece(float fromA, float toA, float fromB, float toB, float v0A, float v1A, float v0B, float v1B) =>
            mesh.Quad(a with { Y = toA }, b with { Y = toB }, b with { Y = fromB }, a with { Y = fromA },
                new(u0, v1A / sheet), new(u1, v1B / sheet), new(u1, v0B / sheet), new(u0, v0A / sheet), Color.White, normal);

        bool level = MathF.Abs(topA - topB) < least && MathF.Abs(bottomA - bottomB) < least;
        float height = topA - bottomA;
        if (!level || height * rows <= sheet)
        {
            // One piece: the art from its top down as far as the face goes
            Piece(topA, bottomA, topB, bottomB, 0f, (topA - bottomA) * rows, 0f, (topB - bottomB) * rows);
            return;
        }

        // A tall face: the cap once, then the body as often as it takes
        float capHeight = NatureArt.FaceCap / rows, bodyHeight = NatureArt.FaceBody / rows;
        Piece(topA, topA - capHeight, topB, topB - capHeight, 0f, NatureArt.FaceCap, 0f, NatureArt.FaceCap);
        for (float y = topA - capHeight; y > bottomA + 0.0001f; y -= bodyHeight)
        {
            float to = MathF.Max(bottomA, y - bodyHeight), v1 = NatureArt.FaceCap + (y - to) * rows;
            Piece(y, to, y, to, NatureArt.FaceCap, v1, NatureArt.FaceCap, v1);
        }
    }

    /// <summary>
    /// The underside of one of the Distortion World's islands along a tile's edge over the void: the art stretched
    /// once from the island's edge down <see cref="Data.WorldMapBuilder.VoidDrop"/>, so its points of rock end where
    /// the face does and nothing shows below them, however deep the void beside it lies (an upper stone of B2F
    /// floats over a void that is lower under the floor beside it).
    /// </summary>
    private static void Underside(MeshBuilder mesh, Vector3 a, float topA, Vector3 b, float topB, Vector3 normal, float along)
    {
        float u0 = along / DistortionArt.UndersideTiles, u1 = (along + 1f) / DistortionArt.UndersideTiles;
        float drop = DistortionArt.UndersideDrop;
        mesh.Quad(a with { Y = topA - drop }, b with { Y = topB - drop }, b with { Y = topB }, a with { Y = topA },
            new(u0, 1f), new(u1, 1f), new(u1, 0f), new(u0, 0f), Color.White, normal);
    }

    private bool IsInteriorFloor(int tx, int ty, TileType t)
    {
        if (ty < roomCorner.Back) return false;
        if (ty == Map.Height - 1) return t == TileType.Door;
        // (the wall before a house's void is its front there, a kerb with no floor under it: style guide, "Rooms")
        if (t == TileType.Wall && Outside(tx, ty + 1)) return false;
        return tx >= roomCorner.Left && tx < Map.Width - 1;
    }

    /// <summary>Whether a tile of the room is void outside its plan (<see cref="OutsideThePlan"/>).</summary>
    private bool Outside(int tx, int ty) => outsideThePlan != null && Map.InBounds(tx, ty) && outsideThePlan[tx, ty];

    /// <summary>A house's room, or a secret base's in its kind's look (plan 43 · LF7), which is built as a house's is.</summary>
    internal static bool HouseLike(InteriorStyle style) => style is InteriorStyle.House or InteriorStyle.DenRedCave or InteriorStyle.DenBrownCave
        or InteriorStyle.DenBlueCave or InteriorStyle.DenYellowCave or InteriorStyle.DenTree or InteriorStyle.DenShrub;

    /// <summary>
    /// The void tiles of a room that lie outside its plan (style guide, "Rooms": a room whose plan is no rectangle
    /// has nothing where its plan has nothing). In a house every void tile is; in a laboratory's room only a run of
    /// void that no floor touches, shut off from the room by its own walls (Professor Rowan's lab), since void the
    /// floor runs up to is a well inside the room (Pal Park's gallery). Null where there is none. No GPU calls.
    /// </summary>
    internal static bool[,]? OutsideThePlan(Map map)
    {
        if (!map.IsIndoors || !(HouseLike(map.Interior) || map.Interior == InteriorStyle.Lab)) return null;
        bool Void(int x, int y) => map.InBounds(x, y) && map.GetGroundTile(x, y) == TileType.Void;
        bool Floor(int x, int y) => map.InBounds(x, y) && map.GetGroundTile(x, y) is not (TileType.Wall or TileType.Void);
        bool[,]? outside = null;
        var seen = new bool[map.Width, map.Height];
        var run = new List<(int X, int Y)>();
        for (int y = 0; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
            {
                if (seen[x, y] || !Void(x, y)) continue;
                run.Clear();
                run.Add((x, y));
                seen[x, y] = true;
                bool touched = false;
                for (int i = 0; i < run.Count; i++)
                    foreach (var (nx, ny) in new[] { (run[i].X + 1, run[i].Y), (run[i].X - 1, run[i].Y), (run[i].X, run[i].Y + 1), (run[i].X, run[i].Y - 1) })
                    {
                        touched |= Floor(nx, ny);
                        if (Void(nx, ny) && !seen[nx, ny]) { seen[nx, ny] = true; run.Add((nx, ny)); }
                    }
                if (touched && !HouseLike(map.Interior)) continue;
                outside ??= new bool[map.Width, map.Height];
                foreach (var (rx, ry) in run) outside[rx, ry] = true;
            }
        return outside;
    }

    /// <summary>
    /// The water's surface lies just above the ground over every water tile and its neighbours; the water shader
    /// keeps only the texels the mask marks as water, so the shore is as round as the baked ground's.
    /// </summary>
    private void AddWater(MeshBuilder water, MeshBatches batches)
    {
        var falls = batches.For(SceneTextures.Waterfall, MeshPass.Ground);
        var spray = batches.For(SceneTextures.White, MeshPass.Ground);
        var foam = new Color(236, 246, 255, 255);
        float tilesW = ground.Width, tilesH = ground.Height;
        bool NearWater(int x, int y)
        {
            for (int dy = -1; dy <= 1; dy++)
                for (int dx = -1; dx <= 1; dx++)
                    if (GroundBaker.IsWaterAt(Map, x + dx, y + dy)) return true;
            return false;
        }

        for (int ty = ground.Y; ty < ground.Bottom; ty++)
        {
            for (int tx = ground.X; tx < ground.Right; tx++)
            {
                if (!NearWater(tx, ty)) continue;
                float u0 = (tx - ground.X) / tilesW, u1 = (tx - ground.X + 1) / tilesW;
                float v0 = (ty - ground.Y) / tilesH, v1 = (ty - ground.Y + 1) / tilesH;
                // The surface follows the ground it lies on (level with its banks: see Relief)
                var (nw, ne, sw, se) = Relief.Corners(Map, tx, ty);
                if (Map.InBounds(tx, ty) && Map.BehaviourAt(tx, ty) == TileBehavior.Waterfall)
                {
                    // Falling water: a sheet of streaks down the slope, with a line of foam where it goes over the
                    // edge and a wider one where it lands
                    const float lift = WaterLevel * 2f;
                    falls.Quad(new(tx, sw + lift, ty + 1), new(tx + 1, se + lift, ty + 1), new(tx + 1, ne + lift, ty), new(tx, nw + lift, ty),
                        new(tx, ty + 1), new(tx + 1, ty + 1), new(tx + 1, ty), new(tx, ty), Color.White, Up);
                    // Foam in clumps six texels wide with gaps between, the gaps at different places in each row of it
                    void Foam(float z0, float z1, int phase)
                    {
                        float Yat(float x, float z) => Relief.At(Map, x, Math.Clamp(z, ty + 0.001f, ty + 0.999f)) + lift * 1.5f;
                        for (int clump = 0; clump < 4; clump++)
                        {
                            if ((clump + tx + phase) % 4 == 3) continue;
                            float x0 = tx + clump * 0.25f + (phase % 2) * (2f / 32f), x1 = MathF.Min(tx + 1f, x0 + 6f / 32f);
                            spray.Quad(new(x0, Yat(x0, z1), z1), new(x1, Yat(x1 - 0.001f, z1), z1), new(x1, Yat(x1 - 0.001f, z0), z0), new(x0, Yat(x0, z0), z0),
                                default, default, default, default, foam, Up);
                        }
                    }
                    if (Map.BehaviourAt(tx, ty - 1) != TileBehavior.Waterfall) Foam(ty, ty + 2f / 32f, 0);
                    if (Map.BehaviourAt(tx, ty + 1) != TileBehavior.Waterfall)
                    {
                        Foam(ty + 1 - 6f / 32f, ty + 1 - 3f / 32f, 1);
                        Foam(ty + 1 - 3f / 32f, ty + 1, 2);
                    }
                    continue;
                }
                water.Quad(new(tx, sw + WaterLevel, ty + 1), new(tx + 1, se + WaterLevel, ty + 1), new(tx + 1, ne + WaterLevel, ty), new(tx, nw + WaterLevel, ty),
                    new(u0, v1), new(u1, v1), new(u1, v0), new(u0, v0), Color.White, Up);
            }
        }
    }

    // ------------------------------------------------------------------ trees

    private void AddTrees(MeshBatches batches)
    {
        string region = RegionId;
        // From the south, nearest the camera, to the north: each row then hides the one behind it before that
        // row is shaded, which in a forest saves most of the work
        for (int ty = forest.Bottom - 1; ty >= forest.Y; ty--)
        {
            for (int tx = forest.X; tx < forest.Right; tx++)
            {
                if (TypeAt(tx, ty) is not (TileType.Tree or TileType.TreeTrunk)) continue;

                float cx = tx + 0.5f + (Rand(tx, ty, 1) - 0.5f) * 0.34f;
                float cz = ty + 0.5f + (Rand(tx, ty, 2) - 0.5f) * 0.34f;
                // Deep in a wood the trees are of every size; at its edge they keep nearer the plain one (style guide, "Livelier land")
                float size = Wooded(tx - 1, ty) && Wooded(tx + 1, ty) && Wooded(tx, ty - 1) && Wooded(tx, ty + 1)
                    // (and one in nine stands a head over the rest)
                    ? Rand(tx, ty, 10) < 0.11f ? 1.3f + 0.22f * Rand(tx, ty, 9) : 0.88f + 0.28f * Rand(tx, ty, 9) : 0.98f + 0.02f * Rand(tx, ty, 9);
                // Trees are most of a map's geometry, so they are kept in chunks and only those in view are drawn
                batches.Chunk = MeshBatches.ChunkOf(tx, ty);
                var (ax, ay) = Beyond.Nearest(Map, tx, ty);
                var area = Map.AreaAt(ax, ay);
                var grove = Season == null ? Groves.Of(area?.Key) : Grove.None;
                bool deep = Wooded(tx - 1, ty) && Wooded(tx + 1, ty) && Wooded(tx, ty - 1) && Wooded(tx, ty + 1), snowbound = area?.Snowbound == true || Lying(tx, ty);
                var green = PaletteAt(tx, ty);
                // (a small map's few trees are all its own kind, and so are a grove's)
                bool pine = StyleOfTree(tx, ty) == TreeStyle.Pine;
                var kind = !Map.IsStreamed || grove != Grove.None || snowbound ? pine ? WoodKind.Conifer : WoodKind.Broad
                    : Woods.KindAt(tx, ty, pine, deep, deep && Wooded(tx, ty - 2) && Wooded(tx, ty - 3), Flora.ClimateOf(region, area, () => BySand(tx, ty)));
                if (Map.IsVoid) { TreeModels.Warped(batches, cx, cz, tx, ty, size, Y(cx, cz)); continue; }
                if (kind == WoodKind.Conifer) TreeModels.Pine(batches, cx, cz, tx, ty, size, y0: Y(cx, cz), snow: snowbound, season: green);
                else if (kind == WoodKind.Palm) TreeModels.Palm(batches, cx, cz, tx, ty, size, Y(cx, cz), green);
                else if (kind == WoodKind.Clipped) TreeModels.Clipped(batches, tx + 0.5f, ty + 0.5f, (int)(HouseLooks.Hash(area!.Key) % 3), tx, ty, 1f, Y(tx + 0.5f, ty + 0.5f), green);
                else if (kind == WoodKind.Broad) TreeModels.Round(batches, cx, cz, tx, ty, size, y0: Y(cx, cz), season: green, grove: grove);
                else
                {
                    // (slender ones stand further off their tiles' middles, or their rows show)
                    float off = deep && kind is WoodKind.Birch or WoodKind.Poplar ? 0.34f : 0f, wx = cx + (Rand(tx, ty, 1530) - 0.5f) * off, wz = cz + (Rand(tx, ty, 1531) - 0.5f) * off;
                    TreeModels.Wood(batches, kind, wx, wz, tx, ty, size, Y(wx, wz), green);
                }
                // Bushes along a wood's southern edge, on the trees' own tiles
                if (Map.IsStreamed && !snowbound && !Wooded(tx, ty + 1) && Rand(tx, ty, 1527) < 0.5f)
                {
                    float bx = tx + 0.2f + 0.6f * Rand(tx, ty, 1528), radius = 0.2f + 0.1f * Rand(tx, ty, 1529), bz = ty + 0.98f - radius * 0.8f;
                    TreeModels.Bush(batches, bx, bz, tx, ty, radius, Y(bx, bz), green);
                }
            }
        }
        batches.Chunk = 0;
    }

    // The region this map belongs to: what grows there is its own (Flora)
    private string RegionId => regionId ??= Data.RegionDatabase.RegionOfMap(Map.Name)?.Id ?? "";
    private string? regionId;

    // Sand within four tiles, where a tropic's palms stand
    private bool BySand(int x, int y)
    {
        for (int dy = -4; dy <= 4; dy++) for (int dx = -4; dx <= 4; dx++) if (TypeAt(x + dx, y + dy) == TileType.Sand) return true;
        return false;
    }

    // Deep water within seven tiles, and no wall or tree in the way of a beach that is one
    private bool BySea(int x, int y)
    {
        for (int d = 1; d <= 7; d++) foreach (var (dx, dy) in new[] { (d, 0), (-d, 0), (0, d), (0, -d) }) if (Map.InBounds(x + dx, y + dy) && Map.IsDeepWater(x + dx, y + dy)) return true;
        return false;
    }

    private bool Wooded(int x, int y) => TypeAt(x, y) is TileType.Tree or TileType.TreeTrunk or null;

    /// <summary>
    /// The kind of tree on a tile. Where two areas of the world meet, each tree takes the kind of a tile a few
    /// steps off in a direction of its own, so one forest thins into the other instead of ending on a ruled line.
    /// </summary>
    private TreeStyle StyleOfTree(int tx, int ty)
    {
        if (!Map.IsStreamed) return Map.Trees;
        const float reach = 9f;
        int jx = (int)MathF.Round((Rand(tx, ty, 7) - 0.5f) * reach), jy = (int)MathF.Round((Rand(tx, ty, 8) - 0.5f) * reach);
        return Map.TreesAt(Math.Clamp(tx + jx, 0, Map.Width - 1), Math.Clamp(ty + jy, 0, Map.Height - 1));
    }

    // ------------------------------------------------------------------ tall grass, lawns, ledges

    /// <summary>
    /// Two rows of clumps per tile, the second half a clump out of step with the first. The tops sway, and lean
    /// away from anyone walking through (see the field shaders).
    /// </summary>
    private void AddTallGrass(MeshBatches batches)
    {
        var own = batches.For(SceneTextures.TallGrassIn(Palette), MeshPass.Ground);
        float h = 0.5f * VS;
        var normal = Vector3.Normalize(new Vector3(0, 0.7f, 0.7f));
        for (int ty = content.Y; ty < content.Bottom; ty++)
        {
            for (int tx = content.X; tx < content.Right; tx++)
            {
                var b = Lying(tx, ty) ? batches.For(SceneTextures.TallGrassIn(SeasonPalette.Winter), MeshPass.Ground) : own;
                if (Map.GetGroundTile(tx, ty) != TileType.TallGrass)
                {
                    if (Map.IsStreamed && Map.GetGroundTile(tx, ty) is TileType.Grass or TileType.FlowerGrass) Strays(b, tx, ty, h, normal);
                    continue;
                }
                // It grows in drifts of light and height (style guide, "Livelier land")
                for (int row = 0; row < 2; row++)
                {
                    float z = ty + 0.26f + row * 0.5f;
                    float drift = GrassDrift(tx + 0.5f, z);
                    float tall = h * (0.86f + 0.34f * drift), light = 0.74f + 0.26f * drift;
                    var tip = MeshBuilder.Sway(new Color((int)(255 * light), (int)(255 * (0.3f + 0.7f * light)), (int)(255 * MathF.Min(1f, light + 0.1f)), 255), 1f);
                    var foot = new Color((int)(255 * light), (int)(255 * (0.3f + 0.7f * light)), 255, 255);
                    // Four pieces to a row, so the tops can bend smoothly round a walker
                    for (int piece = 0; piece < 4; piece++)
                    {
                        float u0 = piece * 0.25f, u1 = u0 + 0.25f;
                        float x0 = tx - row * 0.25f + u0, x1 = x0 + 0.25f;
                        // Every other clump stands a little further back, which breaks the rows up
                        float cz = z + ((piece / 2 + row + tx) % 2 == 0 ? 0f : 0.16f);
                        float y0 = Y(tx + 0.5f, cz);
                        b.Quad(new(x0, y0, cz), new(x1, y0, cz), new(x1, y0 + tall, cz), new(x0, y0 + tall, cz),
                            new(u0, 1), new(u1, 1), new(u1, 0), new(u0, 0), foot, tip, normal);
                    }
                }
            }
        }
    }

    /// <summary>
    /// Clumps that have strayed from the tall grass onto the lawn beside it, half as high and the fewer the further off, so that a
    /// field of it ends as grass ends and not on a ruled line. Nobody is met in them: the tile is lawn.
    /// </summary>
    private void Strays(MeshBuilder b, int tx, int ty, float h, Vector3 normal)
    {
        bool Tall(int dx, int dy) => TypeAt(tx + dx, ty + dy) == TileType.TallGrass;
        bool west = Tall(-1, 0), east = Tall(1, 0), north = Tall(0, -1), south = Tall(0, 1);
        if (!west && !east && !north && !south) return;
        for (int i = 0; i < 9; i++)
        {
            float x = (i % 3 + 0.15f + 0.7f * Rand(tx, ty, 1840 + i)) / 3f, z = (i / 3 + 0.1f + 0.8f * Rand(tx, ty, 1850 + i)) / 3f;
            float off = MathF.Min(MathF.Min(west ? x : 1f, east ? 1f - x : 1f), MathF.Min(north ? z : 1f, south ? 1f - z : 1f));
            if (off > 0.62f || Rand(tx, ty, 1860 + i) > 0.95f - off * 1.35f) continue;
            float tall = h * (0.74f - 0.45f * off) * (0.85f + 0.3f * Rand(tx, ty, 1870 + i)), wide = 0.25f, u = (int)(Rand(tx, ty, 1880 + i) * 4) * 0.25f, light = 0.9f - 0.12f * Rand(tx, ty, 1890 + i);
            float x0 = tx + MathF.Round((x - wide / 2f) * GroundBaker.ArtTile) / GroundBaker.ArtTile, cz = ty + z, y0 = Y(tx + 0.5f, cz);
            var foot = new Color((int)(255 * light), (int)(255 * (0.3f + 0.7f * light)), 255, 255);
            b.Quad(new(x0, y0, cz), new(x0 + wide, y0, cz), new(x0 + wide, y0 + tall, cz), new(x0, y0 + tall, cz),
                new(u, 1), new(u + 0.25f, 1), new(u + 0.25f, 0), new(u, 0), foot, MeshBuilder.Sway(foot, 0.9f), normal);
        }
    }

    /// <summary>How high the tall grass's drift stands at a point, 0 to 1: a noise five tiles wide, the same from chunk to chunk.</summary>
    internal static float GrassDrift(float x, float z) => Math.Clamp((SoftCanvas.Fbm(x / 5f, z / 5f, 411) - 0.28f) / 0.44f, 0f, 1f);

    /// <summary>
    /// The sea floor's kelp (plan 21 · H5; style guide, "The sea floor"): one row of fronds a tile tall standing
    /// across the middle of each kelp tile, in two pieces so the tops bend round a diver as tall grass does, and
    /// sway with it. In the ground pass, so it takes shadows and casts none.
    /// </summary>
    private void AddKelp(MeshBuilder b)
    {
        float h = 1f * VS;
        var normal = Vector3.Normalize(new Vector3(0, 0.7f, 0.7f));
        var top = MeshBuilder.Sway(Color.White, 1f);
        for (int ty = content.Y; ty < content.Bottom; ty++)
            for (int tx = content.X; tx < content.Right; tx++)
            {
                if (Map.GetGroundTile(tx, ty) != TileType.Kelp) continue;
                float z = ty + 0.5f;
                for (int piece = 0; piece < 2; piece++)
                {
                    float u0 = piece * 0.5f, u1 = u0 + 0.5f;
                    float x0 = tx + u0, x1 = x0 + 0.5f;
                    float y0 = Y(tx + 0.5f, z);
                    b.Quad(new(x0, y0, z), new(x1, y0, z), new(x1, y0 + h, z), new(x0, y0 + h, z),
                        new(u0, 1), new(u1, 1), new(u1, 0), new(u0, 0), Color.White, top, normal);
                }
            }
    }

    /// <summary>Grass tufts scattered on lawns and flowers standing in the flower beds, placed on the texel grid.</summary>
    private void AddLawnDetail(MeshBatches batches)
    {
        // Like the tall grass, these are in the ground pass: they take shadows but cast none (theirs would be specks)
        var (ownTufts, ownFlowers) = (batches.For(SceneTextures.LawnTuftIn(Palette), MeshPass.Ground), batches.For(SceneTextures.FlowersIn(Palette), MeshPass.Ground));
        const float texel = 1f / GroundBaker.ArtTile;
        // What grows on the region's own lawns and in its beds (style guide, "Livelier land", "What grows where")
        var growth = Map.IsStreamed && !Map.IsCave && !Map.IsVoid && !Map.IsUnderwater ? Flora.Of(RegionId) : null;
        var grown = new List<(Plant What, float X, float Z)>();
        var plants = batches.For(SceneTextures.Plants, MeshPass.Ground);
        for (int ty = content.Y; ty < content.Bottom; ty++)
        {
            for (int tx = content.X; tx < content.Right; tx++)
            {
                var t = Map.GetGroundTile(tx, ty);
                // (snow country's are winter's)
                bool snowed = Lying(tx, ty);
                var tufts = snowed ? batches.For(SceneTextures.LawnTuftIn(SeasonPalette.Winter), MeshPass.Ground) : ownTufts;
                var flowers = snowed ? batches.For(SceneTextures.FlowersIn(SeasonPalette.Winter), MeshPass.Ground) : ownFlowers;
                bool planted = false;
                // (the Distortion World's green is its own: AddStrange)
                if (Map.IsVoid) continue;
                if (growth != null && t is TileType.Grass or TileType.FlowerGrass && !snowed && Map.AreaAt(tx, ty)?.Snowbound != true)
                {
                    Flora.On(growth!, t, tx, ty, grown);
                    planted = grown.Count > 0;
                    foreach (var (what, px, pz) in grown)
                        TreeModels.Card(plants, tx + px - 0.25f, ty + pz, 0.5f, 0.75f * VS, (int)what / (float)Flora.Kinds, ((int)what + 1) / (float)Flora.Kinds, Y(tx + 0.5f, ty + pz));
                }
                if (growth != null && t == TileType.Sand && Flora.OnBeach(RegionId, tx, ty, () => BySea(tx, ty)) is { } left)
                    TreeModels.Card(plants, tx + 0.1f + 0.3f * Rand(tx, ty, 1792), ty + 0.35f + 0.5f * Rand(tx, ty, 1793), 0.5f, 0.75f * VS, (int)left / (float)Flora.Kinds, ((int)left + 1) / (float)Flora.Kinds, Y(tx + 0.5f, ty + 0.5f), stands: true);
                // (on the turf that has come through in a road: style guide, "Livelier land", "Roads")
                if (t == TileType.Path && Map.IsStreamed && !Map.IsCave && !Map.IsVoid && Roads.Tuft(Map, tx, ty) is { } road)
                    TreeModels.Card(tufts, road.X - 0.25f, road.Z, 0.5f, 0.375f * VS, 0f, 1f, Y(road.X, road.Z));
                if (t == TileType.FlowerGrass)
                {
                    for (int i = 0; i < 3 && !planted; i++)
                    {
                        float x = tx + (2 + i * 10 + (int)(Rand(tx, ty, 60 + i) * 3)) * texel;
                        float z = ty + 0.25f + Rand(tx, ty, 70 + i) * 0.6f;
                        float pick = Rand(tx, ty, 75 + i);
                        int kind = pick < 0.6f ? 0 : pick < 0.82f ? 1 : 2;
                        TreeModels.Card(flowers, x, z, 0.5f, 0.5f * VS, kind / 3f, (kind + 1) / 3f, Y(tx + 0.5f, z));
                    }
                }
                else if (t == TileType.TallGrass && Season != Core.Season.Winter && !snowed && Rand(tx, ty, 84) < 1f / 7f && SoftCanvas.Noise(tx / 6f, ty / 6f, 412) > 0.5f)
                {
                    // A flower standing over the grass, in drifts of them
                    float x = tx + (int)(Rand(tx, ty, 85) * 16) * texel, z = ty + 0.3f + Rand(tx, ty, 86) * 0.5f;
                    int kind = Rand(tx / 5, ty / 5, 87) < 0.5f ? 0 : 2;
                    TreeModels.Card(flowers, x, z, 0.5f, 0.74f * VS, kind / 3f, (kind + 1) / 3f, Y(tx + 0.5f, z));
                }
                else if (t == TileType.Marsh && Rand(tx, ty, 88) < 1f / 6f)
                {
                    float x = tx + (int)(Rand(tx, ty, 89) * 16) * texel, z = ty + 0.25f + Rand(tx, ty, 90) * 0.55f;
                    float frame = Rand(tx, ty, 91) < 0.5f ? 0f : 0.5f;
                    TreeModels.Card(batches.For(SceneTextures.Reeds, MeshPass.Ground), x, z, 0.5f, 0.75f * VS, frame, frame + 0.5f, Y(tx + 0.5f, z));
                }
                else if (t == TileType.Water && Rand(tx, ty, 95) < 0.16f && StillFreshShore(tx, ty))
                {
                    // Lily pads: a quad lying a hair over the water, one of the sheet's three clusters
                    int kind = (int)(Rand(tx, ty, 96) * 3f);
                    float y = Y(tx + 0.5f, ty + 0.5f) + WaterLevel * 3f;
                    batches.For(SceneTextures.LilyPads, MeshPass.Ground).Quad(new(tx, y, ty + 1), new(tx + 1, y, ty + 1), new(tx + 1, y, ty), new(tx, y, ty),
                        new(kind / 3f, 1), new((kind + 1) / 3f, 1), new((kind + 1) / 3f, 0), new(kind / 3f, 0), Color.White, Up);
                }
                else if (t == TileType.Water && Rand(tx, ty, 97) < 0.34f && Waters.HasFloe(Map, tx, ty))
                {
                    // A floe of ice, lying as the lily pads do
                    int kind = (int)(Rand(tx, ty, 98) * 3f);
                    float y = Y(tx + 0.5f, ty + 0.5f) + WaterLevel * 3f;
                    batches.For(SceneTextures.Floes, MeshPass.Ground).Quad(new(tx, y, ty + 1), new(tx + 1, y, ty + 1), new(tx + 1, y, ty), new(tx, y, ty),
                        new(kind / 3f, 1), new((kind + 1) / 3f, 1), new((kind + 1) / 3f, 0), new(kind / 3f, 0), Color.White, Up);
                }
                else if (t == TileType.Grass && Rand(tx, ty, 80) < 0.35f)
                {
                    float x = tx + (int)(Rand(tx, ty, 81) * 16) * texel;
                    float z = ty + 0.2f + Rand(tx, ty, 82) * 0.6f;
                    TreeModels.Card(tufts, x, z, 0.5f, 0.375f * VS, 0f, 1f, Y(tx + 0.5f, z));
                }
            }
        }
    }

    /// <summary>
    /// Whether lily pads may lie on a tile of water (style guide, "Livelier land"): still, a tile from a green shore, with
    /// no sand, rock or paving about, so never the sea's nor a harbour's.
    /// </summary>
    private bool StillFreshShore(int x, int y)
    {
        if (Season == Core.Season.Winter || Map.AreaAt(x, y)?.Snowbound == true || !Map.IsDeepWater(x, y) || PixelGround.CurrentCode(Map, x, y) != 0) return false;
        bool green = false;
        for (int dy = -3; dy <= 3; dy++)
            for (int dx = -3; dx <= 3; dx++)
            {
                var t = TypeAt(x + dx, y + dy);
                if (t is null or TileType.Sand or TileType.Rock or TileType.Paving or TileType.Planks or TileType.Snow or TileType.Ice) return false;
                if (Map.BehaviourAt(x + dx, y + dy) == TileBehavior.Waterfall) return false;
                if (Math.Abs(dx) <= 1 && Math.Abs(dy) <= 1 && t is TileType.Grass or TileType.TallGrass or TileType.FlowerGrass or TileType.Marsh or TileType.Tree) green = true;
            }
        return green;
    }

    /// <summary>What grows on the Distortion World's islands and the columns that stand up out of their rock (style guide, "The Distortion World").</summary>
    private void AddStrange(MeshBatches batches)
    {
        var growths = batches.For(SceneTextures.DistortionGrowths, MeshPass.Ground);
        var stone = batches.For(SceneTextures.White);
        Color side = new(92, 86, 124, 255), head = new(90, 86, 118, 255), pale = new(118, 114, 148, 255);
        for (int ty = content.Y; ty < content.Bottom; ty++)
            for (int tx = content.X; tx < content.Right; tx++)
            {
                bool built = false;
                foreach (var (x, z, wide, high) in Distortion.ColumnsAt(Map, tx, ty))
                {
                    built |= high > 0.16f;
                    stone.Cylinder(new(x, Y(x, z) - 0.02f, z), wide, wide * 0.94f, high * VS, 6, side, cap: true, capColor: Rand(tx, ty, 3211) < 0.4f ? pale : head);
                }
                if (built || Distortion.GrowthAt(Map, tx, ty) is not { } grown) continue;
                float u0 = grown.Look / (float)DistortionArt.Growths, u1 = (grown.Look + 1) / (float)DistortionArt.Growths;
                TreeModels.Card(growths, MathF.Round((tx + grown.X) * GroundBaker.ArtTile) / GroundBaker.ArtTile, ty + grown.Z, 0.5f, 0.75f * VS, u0, u1, Y(tx + 0.5f, ty + grown.Z), stands: grown.Look is >= 3 and <= 6);
            }
    }

    /// <summary>
    /// A ledge of the Distortion World is a low ridge: its stone rises gently from the north to a flat top, then drops in a
    /// face. It can be jumped down, not climbed. (Every other place's ledges are banks: <see cref="AddBanks"/>.)
    /// </summary>
    private void AddLedges(MeshBatches batches)
    {
        float h = 0.375f * VS;
        Color lawn = new(142, 142, 166, 255), dirt = new(74, 70, 98, 255);
        var flat = batches.For(SceneTextures.White);
        var face = batches.For(SceneTextures.DistortionLedge);
        for (int ty = content.Y; ty < content.Bottom; ty++)
        {
            for (int tx = content.X; tx < content.Right; tx++)
            {
                var type = Map.GetGroundTile(tx, ty);
                if (type is TileType.LedgeLeft or TileType.LedgeRight)
                {
                    AddSideLedge(flat, face, tx, ty, type, h, lawn, dirt);
                    continue;
                }
                if (type != TileType.LedgeDown) continue;
                bool left = Map.InBounds(tx - 1, ty) && Map.GetGroundTile(tx - 1, ty) == TileType.LedgeDown;
                bool right = Map.InBounds(tx + 1, ty) && Map.GetGroundTile(tx + 1, ty) == TileType.LedgeDown;
                float x0 = tx + (left ? 0f : 0.125f), x1 = tx + 1 - (right ? 0f : 0.125f);
                float zBack = ty + 0.12f, zTop = ty + 0.36f, zFront = ty + 0.62f;
                float g = Y(tx + 0.5f, ty + 0.5f), top = g + h;

                flat.Quad(new(x0, g, zBack), new(x1, g, zBack), new(x1, top, zTop), new(x0, top, zTop), default, default, default, default,
                    lawn, Vector3.Normalize(new Vector3(0, 1, -0.7f)));
                flat.Quad(new(x0, top, zFront), new(x1, top, zFront), new(x1, top, zTop), new(x0, top, zTop), default, default, default, default, lawn, Up);
                face.Quad(new(x0, g, zFront), new(x1, g, zFront), new(x1, top, zFront), new(x0, top, zFront),
                    new(x0, 1), new(x1, 1), new(x1, 0), new(x0, 0), Color.White, South);
                if (!left)
                {
                    flat.Tri(new(x0, g, zBack), new(x0, top, zTop), new(x0, g, zTop), default, default, default, dirt, -Vector3.UnitX);
                    flat.Quad(new(x0, g, zFront), new(x0, g, zTop), new(x0, top, zTop), new(x0, top, zFront), default, default, default, default, dirt, -Vector3.UnitX);
                }
                if (!right)
                {
                    flat.Tri(new(x1, g, zBack), new(x1, top, zTop), new(x1, g, zTop), default, default, default, dirt, Vector3.UnitX);
                    flat.Quad(new(x1, g, zTop), new(x1, g, zFront), new(x1, top, zFront), new(x1, top, zTop), default, default, default, default, dirt, Vector3.UnitX);
                }
            }
        }
    }

    /// <summary>
    /// A ledge that is hopped westward or eastward: the same ridge turned to run north and south. The lawn rises
    /// from the side one comes from to a flat top, then drops in a face toward the side one lands on. The
    /// camera sees that face edge on, so what shows is the top, its grass lip, and the ridge's end where the run stops.
    /// </summary>
    private void AddSideLedge(MeshBuilder flat, MeshBuilder face, int tx, int ty, TileType type, float h, Color lawn, Color dirt)
    {
        bool north = Map.InBounds(tx, ty - 1) && Map.GetGroundTile(tx, ty - 1) == type;
        bool south = Map.InBounds(tx, ty + 1) && Map.GetGroundTile(tx, ty + 1) == type;
        float z0 = ty + (north ? 0f : 0.125f), z1 = ty + 1 - (south ? 0f : 0.125f);
        float g = Y(tx + 0.5f, ty + 0.5f), top = g + h;

        // Measured from the side one comes from: a westward ledge is come at from the east
        bool westward = type == TileType.LedgeLeft;
        float X(float fromBack) => westward ? tx + 1 - fromBack : tx + fromBack;
        float xBack = X(0.12f), xTop = X(0.36f), xFront = X(0.62f);
        var outward = westward ? -Vector3.UnitX : Vector3.UnitX;
        var slope = Vector3.Normalize(new Vector3(westward ? 0.7f : -0.7f, 1, 0));
        // (a paler line of its stone)
        var lip = new Color(196, 194, 222, 255);

        flat.Quad(new(xBack, g, z1), new(xTop, top, z1), new(xTop, top, z0), new(xBack, g, z0), default, default, default, default, lawn, slope);
        flat.Quad(new(xTop, top, z1), new(xFront, top, z1), new(xFront, top, z0), new(xTop, top, z0), default, default, default, default, lawn, Up);
        // The bright edge along the top of the drop: a strip two texels wide
        float edge = westward ? xFront + 2f / 32f : xFront - 2f / 32f;
        flat.Quad(new(edge, top + 0.001f, z1), new(xFront, top + 0.001f, z1), new(xFront, top + 0.001f, z0), new(edge, top + 0.001f, z0),
            default, default, default, default, lip, Up);
        face.Quad(new(xFront, g, z1), new(xFront, g, z0), new(xFront, top, z0), new(xFront, top, z1),
            new(z1, 1), new(z0, 1), new(z0, 0), new(z1, 0), Color.White, outward);

        // The ridge's end, where the run stops: its profile in dirt (the south end is the one the camera sees)
        void End(float z, Vector3 normal)
        {
            flat.Tri(new(xBack, g, z), new(xTop, top, z), new(xTop, g, z), default, default, default, dirt, normal);
            flat.Quad(new(xTop, g, z), new(xFront, g, z), new(xFront, top, z), new(xTop, top, z), default, default, default, default, dirt, normal);
        }
        if (!south) End(z1, South);
        if (!north) End(z0, -South);
    }

    // ------------------------------------------------------------------ interiors

    /// <summary>
    /// A room seen like a doll's house: a back wall and two side walls painted for this room, cut away at the
    /// front with a gap for the door, furniture, and a patch of daylight on the floor under each window.
    /// </summary>
    private void AddInterior(MeshBatches batches, KitBuilder kit)
    {
        const int T = GroundBaker.ArtTile, cap = 16;
        // A room of an open region is stood in: walls a storey high, which throw no shadow over it, and a ceiling
        bool round = RoomInTheRound.Is(Map);
        int wallH = round ? RoomInTheRound.WallHeight : PropModels.WallHeight;
        var walls = round ? kit.Flat : kit.Solid;
        int w = Map.Width, h = Map.Height;
        var (lx, by) = roomCorner;
        int left = lx * T, right = (w - 1) * T, back = by * T, front = (h - 1) * T;
        var style = Map.Interior;
        kit.Origin = Vector3.Zero;

        var theme = Map.ArenaType;
        var look = Map.Hall;
        string? house = RoomInTheRound.HouseOf(Map);
        // A house of the grid's regions in its own look (style guide, "Rooms", "Houses of their own")
        var dressed = HouseLooks.Of(Map);
        void PaintWhole(PixelCanvas c)
        {
            if (house != null) RoomInTheRound.PaintHouse(c, house);
            else if (round) RoomInTheRound.PaintWall(c, low => GroundBaker.PaintWall(low, style, 0, theme, look));
            else GroundBaker.PaintWall(c, style, 0, theme, look, dressed);
        }

        // A room with relief (plan 01 · M9: the Oreburgh Gym's tiers) has its walls standing on its highest ground,
        // and under them, wherever the floor beside a wall is lower, the face of the ground from the floor up to it
        float wallFoot = 0f;
        if (Map.HasRelief)
        {
            for (int ty = by; ty < h - 1; ty++)
                for (int tx = lx; tx < w - 1; tx++)
                {
                    var (cnw, cne, csw, cse) = Relief.Corners(Map, tx, ty);
                    wallFoot = MathF.Max(wallFoot, MathF.Max(MathF.Max(cnw, cne), MathF.Max(csw, cse)));
                }
            Plinths(batches, lx, by, wallFoot);
        }
        kit.Origin = new Vector3(0, wallFoot, 0);
        // A wall longer than the art sheet is wide (a hall of more than sixty-three tiles: the basement of Team Galactic's
        // headquarters, plan 02 · S11) is laid in lengths of thirty-two tiles. The wall's pattern repeats every sixteen
        // texels, so the lengths meet without a seam, and a top's pale line is left off where two of them meet
        int length = (round ? 28 : 32) * T;
        bool whole = right - left <= length;
        // A room that is stood in has walls, a floor and a ceiling of its own make (OpenMonumentArt.RoomShell)
        bool shell = round && OpenWorld.OpenMonumentArt.HasShell(Map);
        for (int a = left; a < right && !shell; a += length)
        {
            int run = Math.Min(length, right - a);
            var backWall = kit.Face(whole ? "wall.back" : $"wall.back.{run}", run, wallH, PaintWhole);
            kit.Quad(kit.At(a, 0, back), kit.At(a + run, 0, back), kit.At(a + run, wallH, back), kit.At(a, wallH, back), backWall, KitBuilder.FrontNormal, walls);
        }
        // A house whose plan is no rectangle (plan 01 · M11, part b: the Pokémon Mansion's cross; style guide, "Rooms")
        // has nothing where its plan has nothing: beyond the wall that bounds its floor the tiles are void. A side wall
        // stops where the void beside it begins, and the wall before the void is the room's front there: the same kerb
        bool Nothing(int x, int y) => Outside(x, y);
        int SideEnd(int column)
        {
            int row = h - 1;
            while (row - 1 > by + 1 && Nothing(column, row - 1)) row--;
            return row == h - 1 ? front : (row - 1) * T;
        }
        int westEnd = SideEnd(lx), eastEnd = SideEnd(w - 2);
        Art SideWall(int end) => kit.Face(end == front ? "wall.side" : $"wall.side.{end - back}", end - back, wallH, PaintWhole);
        // A room deeper than the art sheet is wide (Petalburg's Gym, a hundred and twelve tiles from its door to its
        // Leader, plan 21 · H2) has its side walls laid in lengths of thirty-two tiles too, as the back wall is
        if (shell) OpenWorld.OpenMonumentArt.BuildRoomShell(kit, Map, lx, w - 1, by, h - 1, westEnd / (float)T, eastEnd / (float)T);
        else if (westEnd - back <= length && eastEnd - back <= length)
        {
            kit.Quad(kit.At(left, 0, westEnd), kit.At(left, 0, back), kit.At(left, wallH, back), kit.At(left, wallH, westEnd), SideWall(westEnd), Vector3.UnitX, walls);
            kit.Quad(kit.At(right, 0, back), kit.At(right, 0, eastEnd), kit.At(right, wallH, eastEnd), kit.At(right, wallH, back), SideWall(eastEnd), -Vector3.UnitX, walls);
        }
        else
        {
            for (int a = back; a < westEnd; a += length)
            {
                int run = Math.Min(length, westEnd - a);
                var side = kit.Face($"wall.side.run.{run}", run, wallH, PaintWhole);
                kit.Quad(kit.At(left, 0, a + run), kit.At(left, 0, a), kit.At(left, wallH, a), kit.At(left, wallH, a + run), side, Vector3.UnitX, walls);
            }
            for (int a = back; a < eastEnd; a += length)
            {
                int run = Math.Min(length, eastEnd - a);
                var side = kit.Face($"wall.side.run.{run}", run, wallH, PaintWhole);
                kit.Quad(kit.At(right, 0, a), kit.At(right, 0, a + run), kit.At(right, wallH, a + run), kit.At(right, wallH, a), side, -Vector3.UnitX, walls);
            }
        }

        // A way on through the back wall of a room that is no Gym (a warp on the row behind the floor: the laboratory
        // of Team Galactic's headquarters, plan 02 · S11): a doorway on the wall, which whoever takes it walks into.
        // In a house the same goes for the back wall come forward (plan 01 · M11, part b: the Pokémon Mansion's
        // corridors, whose own back wall stands three tiles before the hall's): the doorway is on that wall's face
        if (style != InteriorStyle.Gym)
            foreach (var warp in Map.Warps)
            {
                if (warp.SourceX < lx || warp.SourceX >= w - 1) continue;
                bool forward = warp.SourceY >= by && warp.SourceY < h - 2 && Map.GetGroundTile(warp.SourceX, warp.SourceY) == TileType.Wall
                    && BackWallJog(Map, warp.SourceX, warp.SourceY);
                if (warp.SourceY != by - 1 && !forward) continue;
                if (shell)
                {
                    OpenWorld.OpenMonumentArt.BuildDoorway(kit, Map, warp.SourceX + 0.5f, forward ? warp.SourceY + 1 : by, Map.BehaviourAt(warp.SourceX, warp.SourceY) == TileBehavior.Door);
                    continue;
                }
                const int dw = GalacticArt.DoorwayWidth, dh = GalacticArt.DoorwayHeight;
                // Team Galactic's frame in their rooms (the lab's); in any other room a lift's doors where the tile is
                // the original's door, and a doorway framed in the house's wood otherwise (plan 01 · M11)
                var doorway = style == InteriorStyle.Lab ? kit.Face("wall.doorway", dw, dh, GalacticArt.PaintDoorway)
                    : Map.BehaviourAt(warp.SourceX, warp.SourceY) == TileBehavior.Door ? kit.Face("wall.liftdoors", dw, dh, PropModels.PaintLiftDoors)
                    : kit.Face("wall.doorway.house", dw, dh, PropModels.PaintDoorway);
                float x0 = warp.SourceX * T + (T - dw) / 2f, z = (forward ? (warp.SourceY + 1) * T : back) + 0.5f;
                kit.Quad(kit.At(x0, 0, z), kit.At(x0 + dw, 0, z), kit.At(x0 + dw, dh, z), kit.At(x0, dh, z), doorway, KitBuilder.FrontNormal);
            }

        // The palace's ways on (plan 46 · CP26): a carved door at each warp of the back wall, held shut or open as the
        // way is (WorldRenderer.HoldFaces)
        if (PalaceArt.IsPalace(look))
            foreach (var warp in Map.Warps)
            {
                if (warp.SourceY != by - 1 || warp.SourceX < lx || warp.SourceX >= w - 1) continue;
                var door = kit.Held(PalaceArt.DoorPrefix + warp.SourceX, PalaceArt.DoorWidth, PalaceArt.DoorHeight, 2, (c, frame) => PalaceArt.PaintDoor(c, look!.Value, frame));
                float x0 = warp.SourceX * T + (T - PalaceArt.DoorWidth) / 2f, z = back + 0.6f;
                kit.Quad(kit.At(x0, 0, z), kit.At(x0 + PalaceArt.DoorWidth, 0, z), kit.At(x0 + PalaceArt.DoorWidth, PalaceArt.DoorHeight, z), kit.At(x0, PalaceArt.DoorHeight, z), door, KitBuilder.FrontNormal);
            }

        if (house != null && shell) OpenWorld.OpenMonumentArt.HangInTheRoom(kit, Map, lx, w - 1, by, westEnd / (float)T, eastEnd / (float)T);
        else if (house != null) RoomInTheRound.HangOnTheWalls(kit, house, left, right, back, westEnd, eastEnd);
        if (round && !shell) RoomInTheRound.AddCeiling(kit, left, right, back, front, lamps: style != InteriorStyle.Gym);
        // The dark tops of the cut-away walls frame the room
        Art Top(int tw, int td) => kit.Face($"wall.top.{tw}x{td}", tw, td, GroundBaker.PaintWallTop);
        // One length of a long top or kerb: its pale line along its sides, and at an end only where the whole run ends
        Art TopOf(string what, int tw, int td, bool west, bool east) => west && east ? what == "top" ? Top(tw, td) : kit.Face($"wall.{what}.{tw}", tw, td, GroundBaker.PaintWallTop)
            : kit.Face($"wall.{what}.{tw}x{td}.{(west ? "w" : "")}{(east ? "e" : "")}", tw, td, c => GroundBaker.PaintWallTop(c, true, true, west, east));
        for (int a = left - cap, end = right + cap; a < end && !round; a += length)
        {
            int run = end - a <= length + 2 * cap ? end - a : length;
            kit.Box(a, a + run, back - cap, back, wallH - 1, wallH, top: TopOf("top", run, cap, a == left - cap, a + run == end));
            if (a + run == end) break;
        }
        if (!round) kit.Box(left - cap, left, back, westEnd + cap, wallH - 1, wallH, top: Top(cap, westEnd - back + cap));
        if (!round) kit.Box(right, right + cap, back, eastEnd + cap, wallH - 1, wallH, top: Top(cap, eastEnd - back + cap));

        // The front wall is cut down to a low kerb so the camera can see in, with a gap for the door; with relief it
        // stands on the floor of the front row, not on the walls' foot
        float frontFoot = 0f;
        if (Map.HasRelief)
            for (int tx = lx; tx < w - 1; tx++)
            {
                var (_, _, csw, cse) = Relief.Corners(Map, tx, h - 2);
                frontFoot = MathF.Max(frontFoot, MathF.Max(csw, cse));
            }
        kit.Origin = new Vector3(0, frontFoot, 0);
        // A run of kerb before the tiles from one to another, its north edge at z
        void Kerb(int from, int to, int z)
        {
            for (int a = from * T, last = (to + 1) * T; a < last; a += length)
            {
                int part = Math.Min(length, last - a);
                bool west = a == from * T, east = a + part == last;
                kit.Box(a, a + part, z, z + cap, 0, 8, TopOf("top", part, cap, west, east), TopOf("kerb", part, 8, west, east));
            }
        }
        bool NoKerb(int tx) => Map.GetGroundTile(tx, h - 1) == TileType.Door || Nothing(tx, h - 2);
        for (int tx = 1; tx < w - 1; tx++)
        {
            if (NoKerb(tx)) continue;
            int end = tx;
            while (end + 1 < w - 1 && !NoKerb(end + 1)) end++;
            Kerb(tx, end, front);
            tx = end;
        }
        kit.Origin = Vector3.Zero;

        // The room's own inner walls (a room rebuilt to the original's plan: the Valley Windworks' hall and the
        // corridor below it) are cut away as the front wall is, so the camera sees over them, but only down to the
        // wainscot: each face that looks onto the floor is the lower part of the room's wall, under a cap in the room's own colours
        const int innerH = PropModels.InnerWallHeight;
        bool Floor(int x, int y) => x >= lx && x < w - 1 && y >= by && y < h - 1 && Map.GetGroundTile(x, y) != TileType.Wall;
        Art? inner = null, jog = null;
        // (what an import knows only as blocked tiles stands as furniture in a house, not as wall)
        var blocks = dressed != null ? HouseLooks.BlocksOf(Map) : new List<Prop>();
        bool Jog(int x, int y) => BackWallJog(Map, x, y);
        // (a wall with nothing beyond it to the south is the room's front there: the front wall's kerb)
        bool Low(int x, int y) => x >= lx && x < w - 1 && y >= by && y < h - 2 && Map.GetGroundTile(x, y) == TileType.Wall && Nothing(x, y + 1) && !Jog(x, y);
        var shutIn = Map.Partitions != PartitionLook.Wall ? ShutInBetweenPartitions(Map.Width, Map.Height, (x, y) => x >= lx && x < w - 1 && y >= by && y < h - 1 && Map.GetGroundTile(x, y) == TileType.Wall, Floor) : null;
        for (int ty = by; ty < h - 1; ty++)
            for (int tx = lx; tx < w - 1; tx++)
            {
                if (Map.GetGroundTile(tx, ty) != TileType.Wall) continue;
                if (blocks.Exists(b => b.Covers(tx, ty))) continue;
                if (Low(tx, ty))
                {
                    int end = tx;
                    while (Low(end + 1, ty)) end++;
                    kit.Origin = Vector3.Zero;
                    Kerb(tx, end, ty * T);
                    tx = end;
                    continue;
                }
                // (beside a kerb a wall's side shows, as it does beside the floor)
                bool n = Floor(tx, ty - 1), s = Floor(tx, ty + 1), wst = Floor(tx - 1, ty) || Low(tx - 1, ty), e = Floor(tx + 1, ty) || Low(tx + 1, ty);
                // A room whose inner walls stand for something of their own (plan 20 · J15, part s: the Goldenrod Gym's
                // hedges, the S.S. Aqua's bulkheads) builds that, low enough to be seen over, never the back wall come forward
                var partition = Map.PartitionAt(tx, ty);
                if (partition != PartitionLook.Wall)
                {
                    // (a tile with no floor within two tiles is the solid between the room's halls, not a partition: it is the
                    // room's dark at the floor's level, as beyond a house's plan, so no hall of floor shows where nobody walks)
                    // (but a run of such tiles shut in by partitions all round, which never reaches the room's edge, is the
                    // inside of one block of them: built as partitions too, or it showed as a patch of floor among them)
                    if (!PartitionNearFloor(Floor, tx, ty) && !(shutIn?[tx, ty] ?? false))
                    {
                        var dark = kit.Face("partition.beyond", T, T, c => c.Rect(0, 0, T, T, new Color(30, 26, 38, 255)));
                        kit.Origin = Vector3.Zero;
                        kit.Box(tx * T, tx * T + T, ty * T, ty * T + T, 0, 1, dark);
                        continue;
                    }
                    kit.Origin = new Vector3(0f, Map.HasRelief ? InnerWallFoot(tx, ty) : 0f, 0f);
                    // (a run of one look reads as one piece: beside a patch of another look the side shows)
                    bool Other(int x, int y) => x >= lx && x < w - 1 && y >= by && y < h - 1
                        && Map.GetGroundTile(x, y) == TileType.Wall && Map.PartitionAt(x, y) != partition;
                    PartitionArt.Build(kit, partition, tx, ty, n || Other(tx, ty - 1), s || Other(tx, ty + 1), wst || Other(tx - 1, ty), e || Other(tx + 1, ty));
                    continue;
                }
                if (Jog(tx, ty))
                {
                    jog ??= kit.Face("wall.jog", T, wallH, PaintWhole);
                    var jogTop = kit.Face($"wall.top.jog.{(s ? "s" : "")}{(wst ? "w" : "")}{(e ? "e" : "")}", T, T, c => GroundBaker.PaintJogTop(c, style, theme, look, s, wst, e, dressed));
                    // Beside a lower wall its side shows too, above that wall's top
                    bool west = wst || tx - 1 >= lx && Map.GetGroundTile(tx - 1, ty) == TileType.Wall && !Jog(tx - 1, ty), east = e || tx + 1 < w - 1 && Map.GetGroundTile(tx + 1, ty) == TileType.Wall && !Jog(tx + 1, ty);
                    bool south = s || ty + 1 < h - 1 && Map.GetGroundTile(tx, ty + 1) == TileType.Wall && !Jog(tx, ty + 1);
                    kit.Origin = Vector3.Zero;
                    if (shell)
                    {
                        if (south) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx + 0.5f, ty + 1, 0f, high: true, tx);
                        if (west) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx, ty + 0.5f, -MathF.PI / 2, high: true, ty);
                        if (east) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx + 1, ty + 0.5f, MathF.PI / 2, high: true, ty);
                        continue;
                    }
                    kit.Box(tx * T, tx * T + T, ty * T, ty * T + T, 0, wallH, jogTop, south ? jog : null, west ? jog : null, east ? jog : null);
                    continue;
                }
                if (shell && !Map.HasRelief)
                {
                    if (s) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx + 0.5f, ty + 1, 0f, high: false, tx);
                    if (n) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx + 0.5f, ty, MathF.PI, high: false, tx);
                    if (wst) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx, ty + 0.5f, -MathF.PI / 2, high: false, ty);
                    if (e) OpenWorld.OpenMonumentArt.BuildInnerWall(kit, Map, tx + 1, ty + 0.5f, MathF.PI / 2, high: false, ty);
                    OpenWorld.OpenMonumentArt.BuildInnerCap(kit, Map, tx, ty);
                    continue;
                }
                inner ??= kit.Face("wall.inner", T, innerH, c => GroundBaker.PaintWall(c, style, PropModels.WallHeight - innerH, theme, look, dressed));
                // (deep in an import's block of wall, with no floor within two tiles, is the solid between its rooms: its cap in deep shade,
                // where a whole hall of it lay in the Gym's brightest colour)
                bool deep = Map.IsStreamed;
                for (int oy = -2; oy <= 2 && deep; oy++) for (int ox = -2; ox <= 2 && deep; ox++) deep = !Floor(tx + ox, ty + oy);
                var top = deep ? kit.Face("wall.top.deep", T, T, c => { GroundBaker.PaintInnerWallTop(c, style, theme, look, false, false, false, false, dressed); Pix.Shade(c, 0, 0, T, T, 0.62f); }) : kit.Face($"wall.top.inner.{(n ? "n" : "")}{(s ? "s" : "")}{(wst ? "w" : "")}{(e ? "e" : "")}", T, T,
                    c => GroundBaker.PaintInnerWallTop(c, style, theme, look, n, s, wst, e, dressed));
                // With relief a wall stands on the highest floor beside it (the Pastoria Gym's wings by its entrance)
                kit.Origin = new Vector3(0f, Map.HasRelief ? InnerWallFoot(tx, ty) : 0f, 0f);
                kit.Box(tx * T, tx * T + T, ty * T, ty * T + T, 0, innerH, top, s ? inner : null, wst ? inner : null, e ? inner : null);
            }
        kit.Origin = Vector3.Zero;

        if (shell && !Map.HasRelief)
            OpenWorld.OpenMonumentArt.BuildRoomFloor(kit, Map, (x, y) => Floor(x, y) && !Nothing(x, y) && Map.GetGroundTile(x, y) != TileType.Void,
                (x, y) => Map.Warps.Exists(q => q.SourceX == x && q.SourceY == y) && y == h - 1);
        var daylight = batches.For(SceneTextures.WindowLight, MeshPass.Light);
        // Rails of timber along a wooden tower's and the Violet Gym's floors where they end over the dark (plan 20, wave 77)
        if (style is InteriorStyle.Tower or InteriorStyle.Aerie) Rails(kit, lx, by);

        var furnishings = Map.Props;
        if (dressed != null)
        {
            HouseLooks.HangOnTheWalls(kit, Map, dressed);
            foreach (var (what, wx, wide) in HouseLooks.OnTheWalls(Map, dressed))
                if (what == HouseLooks.Hung.Window) furnishings = furnishings.Append(new Prop { Type = PropType.Window, X = wx, Y = by - 1, Width = wide, Depth = 1 }).ToList();
            foreach (var block in blocks) furnishings = furnishings.Append(block).ToList();
        }
        foreach (var prop in furnishings)
        {
            // Sprout Tower's pillar is no columns standing still: it sways, drawn apart (GymPieces)
            if (style == InteriorStyle.Tower && prop.Type == PropType.Column) continue;
            PropModels.Build(kit, prop, Map);
            if (prop.Type != PropType.Window) continue;

            // Light from the window falls across the floor, slanting the way the room's shadows do
            const float y = 0.012f, reach = 2.3f, slant = 0.8f;
            float x0 = prop.X + 0.2f, x1 = prop.X + prop.Width - 0.2f, z0 = by + 0.02f;
            daylight.Quad(new(x0 + slant, y, z0 + reach), new(x1 + slant, y, z0 + reach), new(x1, y, z0), new(x0, y, z0),
                new(0, 1), new(1, 1), new(1, 0), new(0, 0), Color.White, Up);
        }
        for (int ty = by; ty < h - 1; ty++)
            for (int tx = lx; tx < w - 1; tx++)
                if (Map.GetGroundTile(tx, ty) == TileType.PC) PropModels.BuildPc(kit, tx, ty, PropModels.IsTerminal(Map, tx, ty));

        RoomCenter = new Vector3((lx + w - 1) / 2f, 0.6f * VS, (back + front) / (2f * T) + 0.2f);
    }

    /// <summary>
    /// Whether a wall tile inside a house's floor is the back wall come forward (plan 01 · M11; style guide, "Rooms"):
    /// a block of wall that reaches the back wall with nothing but wall behind it (the flank of a staircase, a chimney
    /// breast) stands the wall's full height, since there is nothing behind it for the camera to see. Anything that
    /// stands on such a tile keeps it low, and so does a partition: a wall one tile thick with floor on both sides is
    /// seen over. No GPU calls.
    /// </summary>
    internal static bool BackWallJog(Map map, int x, int y)
    {
        if (!HouseLike(map.Interior)) return false;
        var (left, back) = map.RoomCorner();
        bool Floor(int fx, int fy) => fx >= left && fx < map.Width - 1 && fy >= back && fy < map.Height - 1 && map.GetGroundTile(fx, fy) != TileType.Wall;
        if (x < left || x >= map.Width - 1 || y < back || y >= map.Height - 1) return false;
        // (a way through such a wall is a doorway on its face: the warp's own tile stands as high as the rest)
        for (int yy = back; yy <= y; yy++)
            if (map.GetGroundTile(x, yy) != TileType.Wall || map.Props.Exists(p => p.Covers(x, yy)) || yy < y && map.GetWarpAt(x, yy) != null
                || Floor(x - 1, yy) && Floor(x + 1, yy)) return false;
        return true;
    }

    /// <summary>Texels a rail stands over its floor (style guide, "A wooden tower").</summary>
    internal const int RailHeight = 18;

    /// <summary>
    /// A rail of timber along every edge of a floor that ends over the dark (style guide, "A wooden tower"): a post four
    /// texels square at each end of the edge, a top bar three texels deep along its head and a bar two deep half way up,
    /// a texel in from the edge, standing on the floor's own height. A floor tile that is a way somewhere has none.
    /// </summary>
    private void Rails(KitBuilder kit, int lx, int by)
    {
        const int T = GroundBaker.ArtTile, post = 4, top = 3, mid = 2, inset = 1;
        int w = Map.Width, h = Map.Height;
        var postSide = kit.Face("rail.post", post, RailHeight, BuiltArt.PaintPost);
        var cap = kit.Face("rail.cap", post, post, BuiltArt.PaintCap);
        var barTop = kit.Face("rail.bar.top", T, top, BuiltArt.PaintBar);
        var barMid = kit.Face("rail.bar.mid", T, mid, BuiltArt.PaintBar);
        var barCap = kit.Face("rail.bar.cap", T, post - 2, BuiltArt.PaintCap);
        bool Dark(int x, int y) => Map.InBounds(x, y) && Map.GetGroundTile(x, y) == TileType.Void;
        for (int ty = by; ty < h - 1; ty++)
            for (int tx = lx; tx < w - 1; tx++)
            {
                var t = Map.GetGroundTile(tx, ty);
                if (t is TileType.Void or TileType.Wall || Map.GetWarpAt(tx, ty) != null) continue;
                kit.Origin = new Vector3(0f, Relief.At(Map, tx + 0.5f, ty + 0.5f), 0f);
                float x0 = tx * T, z0 = ty * T, x1 = x0 + T, z1 = z0 + T;
                // An edge along x at depth z (north or south) or along z at x (west or east): its two posts and its bars
                void AlongX(float z)
                {
                    float za = z - (post - 2) / 2f, zb = za + post - 2;
                    kit.Box(x0, x1, za, zb, RailHeight - top, RailHeight, barCap, barTop, null, null, barTop);
                    kit.Box(x0, x1, za, zb, 7, 7 + mid, null, barMid, null, null, barMid);
                    foreach (float px in new[] { x0, x1 - post })
                        kit.Box(px, px + post, z - post / 2f, z + post / 2f, 0, RailHeight, cap, postSide, postSide, postSide, postSide);
                }
                void AlongZ(float x)
                {
                    float xa = x - (post - 2) / 2f, xb = xa + post - 2;
                    var side = kit.Face("rail.bar.side", T, top, BuiltArt.PaintBar);
                    var sideMid = kit.Face("rail.bar.sidemid", T, mid, BuiltArt.PaintBar);
                    var sideCap = kit.Face("rail.bar.sidecap", post - 2, T, BuiltArt.PaintCap);
                    kit.Box(xa, xb, z0, z1, RailHeight - top, RailHeight, sideCap, null, side, side);
                    kit.Box(xa, xb, z0, z1, 7, 7 + mid, null, null, sideMid, sideMid);
                    foreach (float pz in new[] { z0, z1 - post })
                        kit.Box(x - post / 2f, x + post / 2f, pz, pz + post, 0, RailHeight, cap, postSide, postSide, postSide, postSide);
                }
                if (Dark(tx, ty + 1)) AlongX(z1 - post / 2f - inset);
                if (Dark(tx, ty - 1)) AlongX(z0 + post / 2f + inset);
                if (Dark(tx - 1, ty)) AlongZ(x0 + post / 2f + inset);
                if (Dark(tx + 1, ty)) AlongZ(x1 - post / 2f - inset);
            }
        kit.Origin = Vector3.Zero;
    }

    /// <summary>The drawn height an inner wall stands at: the highest of the floor round it.</summary>
    /// <summary>Whether an inner wall of a room of partitions has floor within two tiles of it: a partition, not the solid between halls.</summary>
    internal static bool PartitionNearFloor(Func<int, int, bool> floor, int tx, int ty)
    {
        for (int dy = -2; dy <= 2; dy++)
            for (int dx = -2; dx <= 2; dx++)
                if (floor(tx + dx, ty + dy)) return true;
        return false;
    }

    /// <summary>
    /// The inner walls of a room of partitions that have no floor within two tiles but are shut in by partitions all
    /// round (plan 21 · part r: the S.S. Tidal's corridor's middle and the walls between its cabins): each run of such
    /// tiles that never reaches the edge of the room's walls is the inside of one block of partitions, and is built as
    /// one. Runs that do reach it are the solid between the room's halls, left dark. No GPU calls.
    /// </summary>
    internal static bool[,] ShutInBetweenPartitions(int width, int height, Func<int, int, bool> wall, Func<int, int, bool> floor)
    {
        var shut = new bool[width, height];
        var seen = new bool[width, height];
        var run = new List<(int X, int Y)>();
        bool Far(int x, int y) => x >= 0 && y >= 0 && x < width && y < height && wall(x, y) && !PartitionNearFloor(floor, x, y);
        for (int y = 0; y < height; y++)
            for (int x = 0; x < width; x++)
            {
                if (seen[x, y] || !Far(x, y)) continue;
                run.Clear();
                run.Add((x, y));
                seen[x, y] = true;
                bool edge = false;
                for (int i = 0; i < run.Count; i++)
                    foreach (var (nx, ny) in new[] { (run[i].X + 1, run[i].Y), (run[i].X - 1, run[i].Y), (run[i].X, run[i].Y + 1), (run[i].X, run[i].Y - 1) })
                    {
                        // Beyond the room's walls is the edge: a run that touches it is no block's inside
                        if (nx < 0 || ny < 0 || nx >= width || ny >= height || !wall(nx, ny) && !floor(nx, ny)) { edge = true; continue; }
                        if (Far(nx, ny) && !seen[nx, ny]) { seen[nx, ny] = true; run.Add((nx, ny)); }
                    }
                if (edge) continue;
                foreach (var (rx, ry) in run) shut[rx, ry] = true;
            }
        return shut;
    }

    private float InnerWallFoot(int tx, int ty)
    {
        float foot = 0f;
        foreach (var (x, y) in new[] { (tx, ty - 1), (tx, ty + 1), (tx - 1, ty), (tx + 1, ty) })
            if (Map.InBounds(x, y) && Map.GetGroundTile(x, y) != TileType.Wall)
                foot = MathF.Max(foot, Relief.At(Map, x + 0.5f, y + 0.5f));
        return foot;
    }

    /// <summary>
    /// The face a Gym's hall stands on where its leader's colours give it one of its own (style guide, "Gyms"): the
    /// Sunyshore Gym's floors are decks of steel over the dark, the League's stand on dressed stone. Null for the rest,
    /// whose floors stand on earth.
    /// </summary>
    private MeshBuilder? HallFace(MeshBatches batches)
    {
        // A house with a floor above its floor (the Old Chateau's gallery, plan 01 · M11) stands it on its own wainscot
        if (HouseLike(Map.Interior)) return batches.For(SceneTextures.RoomFace);
        // A wooden tower's floors and the Violet Gym's walkways stand on posts and braces over the dark (plan 20, wave 77)
        if (Map.Interior is InteriorStyle.Tower or InteriorStyle.Aerie) return batches.For(SceneTextures.TimberFace);
        if (Map.Interior != InteriorStyle.Gym) return null;
        if (Map.ArenaType == Data.PokemonType.Electric) return batches.For(SceneTextures.PowerFace);
        // The League's rooms stand on dressed stone: marble in the Champion's, basalt over Flint's lava, sandstone under
        // Bertha's walls, slate in the passages
        if (Map.Hall == HallStyle.Champion) return batches.For(SceneTextures.LeagueFace(LeagueArt.Stone.Marble));
        if (Map.Hall != null) return batches.For(SceneTextures.LeagueFace(LeagueArt.Stone.Slate));
        if (Map.Arena == BattleArena.League && Map.ArenaType == Data.PokemonType.Fire) return batches.For(SceneTextures.LeagueFace(LeagueArt.Stone.Basalt));
        if (Map.Arena == BattleArena.League && Map.ArenaType == Data.PokemonType.Ground) return batches.For(SceneTextures.LeagueFace(LeagueArt.Stone.Sandstone));
        // An imported Gym's tiers stand on dressed stone in its hall's tone, never on earth under grass (but a greenhouse's)
        if (Map.IsStreamed && Map.ArenaType is { } type and not (Data.PokemonType.Grass or Data.PokemonType.Bug))
            return batches.For(SceneTextures.LeagueFace(type switch
            {
                Data.PokemonType.Fire or Data.PokemonType.Dark => LeagueArt.Stone.Basalt,
                Data.PokemonType.Ground or Data.PokemonType.Rock or Data.PokemonType.Fighting => LeagueArt.Stone.Sandstone,
                Data.PokemonType.Dragon or Data.PokemonType.Ghost or Data.PokemonType.Steel => LeagueArt.Stone.Slate,
                _ => LeagueArt.Stone.Marble
            }));
        return null;
    }

    /// <summary>
    /// The ground's face under a room's back and side walls where the floor beside them lies lower than the walls'
    /// foot: rock under rocky ground, earth under the rest, as the faces between the floor's own levels.
    /// </summary>
    private void Plinths(MeshBatches batches, int lx, int by, float foot)
    {
        var earth = batches.For(SceneTextures.BankFaceIn(Palette, Land));
        var rock = batches.For(SceneTextures.RockFace);
        var hall = HallFace(batches);
        // Beside a Gym's void the wall runs down to the room's lowest ground, as a floor's face does (AddFaces)
        float? dark = Darkest();
        int w = Map.Width, h = Map.Height;
        for (int ty = by; ty < h - 1; ty++)
            for (int tx = lx; tx < w - 1; tx++)
            {
                bool decks = Map.Interior is InteriorStyle.Tower or InteriorStyle.Aerie;
                // (a wooden tower's walls stand over its dark with nothing under them: plan 20, wave 77)
                if (decks && Map.GetGroundTile(tx, ty) == TileType.Void) continue;
                var face = decks ? hall! : IsRocky(Map.GetGroundTile(tx, ty)) ? rock : hall ?? earth;
                float wide = face == rock ? NatureArt.RockFaceTiles : face == earth ? Turf.FaceTiles : 1f;
                var (nw, ne, sw, se) = dark is { } d && Map.GetGroundTile(tx, ty) == TileType.Void ? (d, d, d, d) : Relief.Corners(Map, tx, ty);
                if (ty == by) Face(face, new(tx, 0, ty), foot, nw, new(tx + 1, 0, ty), foot, ne, South, tx, wide);
                if (tx == lx) Face(face, new(tx, 0, ty + 1), foot, sw, new(tx, 0, ty), foot, nw, Vector3.UnitX, ty, wide);
                if (tx == w - 2) Face(face, new(tx + 1, 0, ty), foot, ne, new(tx + 1, 0, ty + 1), foot, se, -Vector3.UnitX, ty, wide);
            }
    }
}
