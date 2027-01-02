using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What one frame of an open map shows: the map, the player, the camera, the hour, the weather and the cave's share, in
/// metres; and (plan 32 · OW9) who and what stands there beside the player, and whom the grass parts round; and (plan
/// 46 · CP16) the season it is drawn in, null where its region has none.
/// </summary>
internal sealed record OpenScene(
    OpenMap Map, Vector3 Feet, float Yaw, CharacterPose Pose, string? Look,
    Vector3 Eye, Vector3 Target, float Hour, FieldWeather Weather, float CaveShare, double Time,
    bool Swimming = false, float Lens = (float)OrbitCamera.LensDegrees,
    IReadOnlyList<OpenFigure>? Figures = null, IReadOnlyList<Vector3>? Walkers = null,
    OpenMountDraw? Mount = null, Matrix4x4? RiderRoot = null, IReadOnlyList<DenBeam>? Beams = null,
    string? Mood = null, float MoodShare = 0f, Core.Season? Season = null, OpenBikeDraw? Bike = null,
    IReadOnlyList<SceneQuad>? Effects = null,
    // The "!" over the player, by how long it has stood (a bite on the rod), or null for none
    float? PlayerBubble = null,
    // The things that move about the map and are nobody (plan 46 · CP21: carts), or null for none
    IReadOnlyList<OpenThingDraw>? Things = null,
    // What the player's feet do to the ground (2027-01-02), or null for a tool's scene without it
    OpenTrail? Trail = null);

/// <summary>
/// The mount as a frame draws it (plan 30 · FM13; style guide, "Open world", "The mount"): its ride form's model, its
/// root, pose and flash. Drawn as the player is (cast into the first two shadow maps, mirrored, coloured and outlined);
/// the rider's own root is <see cref="OpenScene.RiderRoot"/>.
/// </summary>
internal sealed record OpenMountDraw(PokeModel Model, Matrix4x4 Root, PokePose Pose, float Flash);

/// <summary>
/// The open world's renderer (plan 32 · OW8 and OW9; style guide, "Open world"): an open map's baked land streamed by
/// its rings, its cover chosen texel by texel and lit through three shadow maps from the sun, its water in the field's
/// pixel art with the mirror on High and Medium, the sky of the hour by the camera's own pitch, the rings to the horizon
/// beyond the region's last chunks (<see cref="OpenHorizon"/>), the weather in the air, the cave's light under rock and
/// the player as plan 30's grown rig; and (OW9) the map's buildings and solids (<see cref="OpenBuildingKit"/>), its trees
/// near and far and the grass's tufts (<see cref="OpenFoliage"/>), and its people, follower and Pokémon
/// (<see cref="OpenFigureDraw"/>), all drawn into the scene target at 1920×1080 and composited under the interface's 4K
/// as the field is. It shares the <see cref="RenderContext"/> with the grid's and the battle's renderers, so every
/// uniform it reads it sets each frame; nothing of theirs changes for it.
/// </summary>
internal sealed partial class OpenRenderer
{
    /// <summary>The width the scene is drawn at in an open map, on every preset (decision 5).</summary>
    public const int SceneWidth = 1920;

    /// <summary>The scene's width on High in a window that shows more than <see cref="SceneWidth"/>: the window's, up to this.</summary>
    public const int WidestScene = 2560;

    /// <summary>A width a tool holds the scene at, whatever the window (the harness's <c>SHOTS_OPENWIDTH</c>); null for the rule.</summary>
    internal static int? HeldWidth { get; set; }

    /// <summary>How far past the region's last chunks the land reaches, in metres (<see cref="OpenHorizon.Reach"/>).</summary>
    public const float HorizonReach = OpenHorizon.Reach;

    private readonly RenderContext context;
    private readonly OpenShaders shaders = new();
    private readonly OpenCascades cascades = new();
    private readonly OpenStream stream = new();
    private readonly OpenRings rings = new();
    private readonly List<WeatherPiece> pieces = new();
    private readonly List<WeatherPiece> beamPieces = new();
    private readonly List<WeatherPiece> lifeLit = new();
    private readonly List<WeatherPiece> lifeDots = new();
    private readonly List<WeatherPiece> lifeGlow = new();
    private readonly List<WeatherPiece> beamSolids = new();
    private readonly OpenFoliage foliage = new();
    private readonly OpenBuildingKit buildings = new();
    private readonly OpenFigureDraw figureDraw = new();

    /// <summary>The trees and grass (what they drew last frame), the buildings and the figures (plan 32 · OW9).</summary>
    public OpenFoliage Foliage => foliage;
    public OpenBuildingKit Buildings => buildings;
    public OpenFigureDraw Figures => figureDraw;

    /// <summary>The land beyond the region as it was made for the map in use (its mesh's triangles, its far trees).</summary>
    public int HorizonTriangles { get; private set; }
    public int HorizonTrees { get; private set; }
    private Texture2D atlas;
    private Material terrain, water, depth, fall;
    private readonly OpenFalls falls = new();
    private bool resources;
    private Mesh horizon;
    private bool horizonLoaded;
    // The sea beyond the region where its border is sea (plan 34 · PD1's second session), drawn with the water
    private Mesh horizonSea;
    private bool horizonSeaLoaded;

    /// <summary>The sea beyond the region as it was made for the map in use: its triangles, none where the border is land.</summary>
    public int HorizonSeaTriangles { get; private set; }
    private readonly Matrix4x4[] lightVP = new Matrix4x4[OpenCascades.Count];

    /// <summary>Whether level 0's skirts are drawn: not since the thinned levels meet it on its own vertices (OW2), and a skirt hung from a tunnel's roof along a chunk's border is a fin in the tunnel.</summary>
    public bool DrawSkirts { get; set; }

    // What the last frame drew, for the harness and the profiler
    public int[] ChunksAt { get; private set; } = new int[3];
    public int ChunksDrawn { get; private set; }
    public int TerrainTriangles { get; private set; }
    public int WaterTriangles { get; private set; }
    public int[] ShadowTriangles { get; } = new int[OpenCascades.Count];
    public int WeatherPieces { get; private set; }

    /// <summary>How many pieces of the air's life the last frame drew (style guide, "Life in the air").</summary>
    public int LifePieces { get; private set; }

    /// <summary>How many chimneys the map's buildings have: where its smoke rises from.</summary>
    public int Chimneys => buildings.Chimneys.Count;

    /// <summary>How many ribbons the last frame drew of the dens' beams (plan 33 · GL3), for a tool to print.</summary>
    public int BeamPieces { get; private set; }
    public bool Mirrored { get; private set; }
    public float MirrorPlane { get; private set; }
    public bool PlayerDrawn { get; private set; }
    public float CaveShare { get; private set; }
    public float Step { get; private set; } = 1f;
    public LightRig Rig { get; private set; }
    public OpenStream Stream => stream;
    public OpenRings Rings => rings;
    public Camera3D Camera { get; private set; }

    private FieldWeather weather;
    private double time;

    /// <summary>Where the player's middle was on the picture the last time it was drawn, in shares of its width and height.</summary>
    public Vector2 PlayerOnPicture { get; private set; } = new(0.5f, 0.5f);

    /// <summary>Who draws beside the map's own people (plan 50): null in every game but for the frame of a battle a tool has put on the land.</summary>
    internal IOpenGuest? Guest { get; set; }

    public OpenRenderer(RenderContext context) => this.context = context;

    /// <summary>
    /// The step of the preset's target the scene is drawn at: 1920 across (half of High's 4K, two thirds of Medium's,
    /// the whole of Low's), and on High as wide as the window up to <see cref="WidestScene"/>: a 1080p scene spread
    /// over a 4K display was a blur the shots, 1080p themselves, never showed.
    /// </summary>
    public static float StepFor(int targetWidth, int windowWidth = SceneWidth)
    {
        int width = HeldWidth ?? (targetWidth >= 3840 ? Math.Clamp(windowWidth, SceneWidth, WidestScene) : SceneWidth);
        return targetWidth <= width ? 1f : width / (float)targetWidth;
    }

    /// <summary>
    /// The scene's step under dynamic resolution's share: from its own width at the whole down to 1920 at a half, never
    /// less (the two shares multiplied had drawn the land at 960×540 and spread it over a 4K display). A preset that
    /// draws it at 1920 already goes down with the share, as the grid's scene does.
    /// </summary>
    public static float StepAt(int targetWidth, int windowWidth, float share)
    {
        float whole = StepFor(targetWidth, windowWidth), least = SceneWidth / (float)targetWidth;
        if (whole <= least * 1.001f) return targetWidth > SceneWidth ? whole : whole * share;
        return least + (whole - least) * Math.Clamp((share - 0.5f) / 0.5f, 0f, 1f);
    }

    private void EnsureResources(Core.Season? season)
    {
        context.EnsureLoaded();
        shaders.Load();
        cascades.Ensure(context.Quality.ShadowMapSize);
        // The trees and tufts in the season's look (plan 46 · CP16), made again and their impostors baked again only when it changes
        foliage.Ensure(shaders, season);
        // The trees' impostors are baked once, before anything of a frame is set (the bake has its own light)
        foliage.BakeImpostors(context, shaders);
        if (resources) return;
        atlas = OpenGroundArt.Upload();
        terrain = RenderContext.MaterialFor(shaders.Terrain, atlas);
        water = RenderContext.MaterialFor(shaders.Water, atlas);
        fall = RenderContext.MaterialFor(shaders.Fall, atlas);
        depth = context.Depth;
        resources = true;
    }

    /// <summary>
    /// The frame's scene into the scene target at 1920×1080 (outside any texture mode), and the post passes readied:
    /// the chunks streamed, the three shadow maps, the mirror where water is in view on a preset that reflects, the sky,
    /// the land and its skirts, the water, the player and the weather.
    /// </summary>
    public void Render(OpenScene scene)
    {
        EnsureResources(scene.Season);
        // The covers' greens of the season (plan 46 · CP16), handed over only when it changes
        shaders.SetCovers(scene.Season, scene.Map.Region);
        // 1920×1080, and up to 2560×1440 on High as the window shows it; dynamic resolution's last step is 1920×1080 on High (plan 16 · T23)
        // (By the target's height in 16:9's width, so a wider canvas keeps its texels: the same number on 16:9)
        Step = StepAt((int)(context.Target.Texture.Height * 16L / 9), context.OutputWidth, context.ResolutionStep);
        context.ResolutionStep = Step;
        weather = scene.Weather;
        time = scene.Time;
        CaveShare = scene.CaveShare;
        // The cave the player is in, kept while they come out of it
        if (scene.CaveShare > 0.02f || cave == null) cave = OpenCaves.LookOf(OpenCaves.At(scene.Map, scene.Feet + new Vector3(0, 1f, 0)));
        // A place's own light (plan 33 · GL6: Spikemuth's night, the Darkest Day) over the hour's, before the weather
        // and a season's light after the weather's, as the grid's (plan 46 · CP16; none is the rig itself)
        var rig = OpenLook.UnderRock(ArtLook.Seasoned(Aired(OpenLook.InMood(OpenLook.Open(scene.Hour), scene.Mood, scene.MoodShare), scene.Weather), scene.Season), scene.CaveShare, cave, scene.Mood, scene.MoodShare);
        // (a guest's light falls on the land and the sky; people and bodies keep the hour's own)
        var bodyRig = rig;
        if (Guest != null) (bodyRig, rig) = (Guest.BodyLight(rig), Guest.Light(rig));
        Rig = rig;
        float aspect = (float)context.PartWidth / context.PartHeight;
        var camera = new Camera3D(scene.Eye, scene.Target, Vector3.UnitY, Canvas2D.Layout.FovYFor(scene.Lens), CameraProjection.Perspective);
        Camera = camera;
        var view = new OpenView(scene.Eye, scene.Target, Canvas2D.Layout.FovYFor(scene.Lens), aspect, (float)OrbitCamera.Near, (float)OrbitCamera.Far);
        var feet = new OpenVec(scene.Feet.X, scene.Feet.Y, scene.Feet.Z);

        // The chunks: what the camera sees first, then the rest within reach (another map begins the rings afresh)
        if (!ReferenceEquals(stream.Map, scene.Map)) rings.Reset();
        // (another season's covers read again, plan 46 · CP16)
        stream.Use(scene.Map, scene.Season);
        rings.Move(feet);
        stream.Update(rings, feet, (x, z) => view.Sees(new Vector3(x * 32f, -400f, z * 32f), new Vector3(x * 32f + 32f, 800f, z * 32f + 32f)));
        PrepareHorizon(scene.Map);
        // What stands on the land (plan 32 · OW9): the map's buildings and trees made once a map, the frame's near trees
        // and tufts, and the figures in view, an impostor's look baked where one is wanted (before any of the frame's
        // uniforms: a bake sets its own light)
        buildings.Grain = atlas;
        buildings.Use(scene.Map, context, shaders);
        buildings.Eye = scene.Eye;
        foliage.Prepare(scene.Eye, scene.Feet, stream.Ready, Guest is { } here ? here.Clears : null);
        foliage.Fly(scene.Eye, scene.Feet.Y, scene.Time, scene.Hour is > 6.5f and < 18.5f && (scene.Weather is FieldWeather.Clear or FieldWeather.Cloudy) && scene.Mood == null && scene.CaveShare < 0.01f && scene.Map.Name != "Terarium");
        var figures = scene.Figures ?? Array.Empty<OpenFigure>();
        figureDraw.SetEye(scene.Eye);
        figureDraw.Player = scene.Feet;
        figureDraw.Ground = scene.Map.Ground;
        figureDraw.Prepare(context, shaders, figures, scene.Eye, scene.Time);
        FrameProfiler.Lap(FrameSection.Prepare);

        var fs = context.Shaders;
        fs.SetTime((float)(scene.Time % 3600.0));
        fs.SetWind(WindNow(scene.Weather));
        fs.SetWalkers(Array.Empty<Vector3>());
        fs.SetUpright(0f, 0f);
        fs.SetGlow(0f, 0f, Vector3.Zero);
        fs.SetFlash(default, 0f);
        fs.SetStageWash(StageLight.None);
        shaders.SetMotion((float)(scene.Time % 3600.0), WindNow(scene.Weather), Core.Accessibility.ReduceMotion, scene.Walkers ?? Array.Empty<Vector3>());

        // The rig on the screen: the player at the capsule's feet, facing its yaw
        var rigModel = scene.Look is { } look ? CharacterModels.TryGet(look, fs) : null;
        PlayerDrawn = rigModel != null;
        // (a rider's on the mount's seat, plan 30 · FM13)
        var root = scene.RiderRoot ?? Matrix4x4.CreateRotationY(scene.Yaw) * Matrix4x4.CreateTranslation(scene.Feet);

        RenderShadows(scene, rig, view, rigModel, root);
        FrameProfiler.Lap(FrameSection.Shadows);

        // The uniforms of the frame, the open programs' and the field's (which the player's rig is drawn with)
        shaders.SetLight(rig.Light, scene.Eye, view.Forward, OpenLook.Ramp);
        shaders.SetFog(rig.FogColor, rig.FogAmount, rig.FogNear, rig.FogFar, rig.CloudShade, (float)(scene.Time % 3600.0));
        var ends = new Vector3(OpenCascades.Ends[0], OpenCascades.Ends[1], OpenCascades.Ends[2]);
        var texelWorld = new Vector3(TexelWorld(0), TexelWorld(1), TexelWorld(2));
        shaders.SetCascades(lightVP, ends, texelWorld * 1.5f, new Vector3(Bias(0), Bias(1), Bias(2)),
            new Vector3(1f / cascades.SizeOf(0), 1f / cascades.SizeOf(1), 1f / cascades.SizeOf(2)), context.Quality.ShadowTaps);
        var lampAt = scene.Feet + new Vector3(0, (float)(OrbitCamera.Above + OpenLook.LampAbove), 0);
        shaders.SetLamp(lampAt, OpenLook.LampStrength(scene.CaveShare), OpenLook.LampOf(scene.Mood, scene.MoodShare, cave.Lamp), OpenLook.LampReach);
        CaveLightsOf(scene);
        shaders.SetCave(cave, OpenLook.LampStrength(scene.CaveShare), caveLights);
        shaders.SetMirrorClip(false, 0f);
        // Lit glass after dark, as the field's (plan 32 · OW9): lamps and shops all night, homes into the evening
        shaders.SetGlow(rig.LampGlow, rig.HomeGlow, rig.GlowColor);
        // The player is lit by the light about them under rock too, as the rock round them is
        float lamp = OpenLook.LampStrength(scene.CaveShare);
        var peopleLight = lamp > 0f ? bodyRig.Light with { SkyAmbient = bodyRig.Light.SkyAmbient + OpenLook.LampOf(scene.Mood, scene.MoodShare, cave.Lamp) * (lamp * 0.6f) + CaveLightAt(scene.Feet + new Vector3(0, 1f, 0)) * (lamp * 0.7f) } : bodyRig.Light;
        fs.SetLighting(lightVP[0], peopleLight, scene.Eye, 1f / cascades.SizeOf(0));
        fs.SetCharacterStyle(shadowStrength: 1f, rimStrength: rig.Rim);
        fs.SetFog(rig.FogColor, rig.FogAmount, rig.FogNear, rig.FogFar);
        fs.SetCloudShade(rig.CloudShade);

        RenderMirror(scene, rigModel, root);
        FrameProfiler.Lap(FrameSection.Reflections);

        // The scene: the sky, the land, the plain beyond it, the water, the player, the weather
        context.BeginScene();
        Raylib.ClearBackground(ToColour(rig.FogColor));
        var viewMatrix = Raymath.MatrixLookAt(scene.Eye, scene.Target, Vector3.UnitY);
        var projection = Raymath.MatrixPerspective(Canvas2D.Layout.FovYFor(scene.Lens) * Math.PI / 180, aspect, OrbitCamera.Near, OrbitCamera.Far);
        var inverse = Raymath.MatrixInvert(Raymath.MatrixMultiply(viewMatrix, projection));
        shaders.SetSky(inverse, new Vector2(context.PartWidth, context.PartHeight), scene.Eye, rig.Sky, rig.Light, (float)(scene.Time % 3600.0));
        Raylib.BeginShaderMode(shaders.Sky);
        Raylib.DrawRectangle(0, 0, context.PartWidth, context.PartHeight, Color.White);
        Raylib.EndShaderMode();

        Rlgl.SetClipPlanes(OrbitCamera.Near, OrbitCamera.Far);
        Raylib.BeginMode3D(camera);
        cascades.Bind();
        // What stands on the ground first, so the ground is not shaded where it stands
        buildings.Draw(view.Sees);
        foliage.Draw();
        FrameProfiler.Lap(FrameSection.Foliage);
        DrawLand(view, scene);
        FrameProfiler.Lap(FrameSection.Terrain);
        foliage.DrawImpostors(shaders, scene.Eye);
        figureDraw.DrawImpostors(shaders, scene.Eye);
        DrawWater(view);
        falls.Draw(view, scene.Eye, fall);
        FrameProfiler.Lap(FrameSection.Water);
        // A move that darkens the field darkens the land and the sky, never who stands there (plan 50 · IP2)
        var wash = Guest?.Wash ?? StageLight.None;
        if (wash.Any) DrawWash(wash, camera, aspect);
        if (rigModel != null)
        {
            CharacterRenderer.Draw(context, rigModel, scene.Pose, root, CharacterPass.Color);
            CharacterRenderer.Draw(context, rigModel, scene.Pose, root, CharacterPass.Outline);
        }
        DrawMount(scene, CharacterPass.Color);
        DrawMount(scene, CharacterPass.Outline);
        DrawBike(scene, CharacterPass.Color);
        DrawBike(scene, CharacterPass.Outline);
        DrawThings(scene, CharacterPass.Color);
        DrawThings(scene, CharacterPass.Outline);
        // (those wholly outside the view passed over: here only, never in a shadow map or the mirror)
        figureDraw.DrawLive(context, CharacterPass.Color, scene.Time, view: view);
        figureDraw.DrawLive(context, CharacterPass.Outline, scene.Time, view: view);
        Guest?.Draw(context, CharacterPass.Color);
        Guest?.Draw(context, CharacterPass.Outline);
        FrameProfiler.Lap(FrameSection.Characters);
        // The light the buildings throw on the ground after dark, the "!" over a trainer, then the weather
        buildings.DrawLights(wash.Any ? rig with { LampGlow = rig.LampGlow * wash.LightsLeft, HomeGlow = rig.HomeGlow * wash.LightsLeft } : rig);
        figureDraw.DrawBubbles(camera, Paper(rig), scene.Time, scene.PlayerBubble is { } age ? (scene.Feet, age) : null);
        DrawBeams(scene);
        DrawSceneEffects(scene);
        Guest?.Effects(context, camera);
        DrawLife(scene, rig);
        DrawWeather(scene, rig);
        // The rules as layers over everything (plan 32 · OW10), only where a tool has turned some on
        DrawLayers(scene, camera);
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        cascades.Unbind();
        Rlgl.SetClipPlanes(0.01, 1000.0);
        FrameProfiler.Lap(FrameSection.Scene);

        var middle = Raylib.GetWorldToScreenEx(scene.Feet + new Vector3(0, 0.8f, 0), camera, context.Width, context.Height);
        PlayerOnPicture = new Vector2(middle.X / context.Width, middle.Y / context.Height);
        context.PreparePost(rig.Post, new DepthRange((float)OrbitCamera.Near, (float)OrbitCamera.Far, Canvas2D.Layout.FovYFor(scene.Lens), aspect));
    }

    /// <summary>
    /// A stage's light laid over what the scene has so far, the sky with it (plan 50 · IP2): a sheet just before the camera,
    /// blended by its amount, which is what the stage's programs do to every texel of theirs (<see cref="StageLight.Apply(Vector3)"/>).
    /// Its grey is told by a sheet of middle grey under it, since blending can't ask a texel's own.
    /// </summary>
    private static void DrawWash(StageLight wash, Camera3D camera, float aspect)
    {
        var forward = Vector3.Normalize(camera.Target - camera.Position);
        var right = Vector3.Normalize(Vector3.Cross(forward, camera.Up));
        var up = Vector3.Cross(right, forward);
        const float far = 2f;
        float high = far * MathF.Tan(camera.FovY * MathF.PI / 360f) * 1.05f, wide = high * aspect;
        var middle = camera.Position + forward * far;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthTest();
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        Rlgl.SetBlendMode(BlendMode.Alpha);
        void Sheet(Vector3 colour, float amount)
        {
            if (amount <= 0.002f) return;
            Rlgl.CheckRenderBatchLimit(4);
            Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
            Rlgl.Begin(DrawMode.Quads);
            Rlgl.Color4ub((byte)Math.Clamp(colour.X * 255f, 0f, 255f), (byte)Math.Clamp(colour.Y * 255f, 0f, 255f), (byte)Math.Clamp(colour.Z * 255f, 0f, 255f), (byte)Math.Clamp(amount * 255f, 0f, 255f));
            foreach (var (x, y) in new[] { (-1f, -1f), (1f, -1f), (1f, 1f), (-1f, 1f) })
            {
                var p = middle + right * (x * wide) + up * (y * high);
                Rlgl.Vertex3f(p.X, p.Y, p.Z);
            }
            Rlgl.End();
        }
        Sheet(new Vector3(0.42f), Math.Clamp(wash.Grey, 0f, 1f) * 0.6f);
        Sheet(wash.Color, Math.Clamp(wash.Amount, 0f, 1f));
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthTest();
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
    }

    /// <summary>The composite into the current target (the virtual screen's 2D pass), with a storm's lightning over it.</summary>
    public void DrawToScreen(int destWidth, int destHeight, SceneRipple ripple = default)
    {
        context.Composite(new Rectangle(0, 0, destWidth, destHeight), ripple);
        float flash = WeatherFx.Lightning(weather, time);
        if (flash > 0f) Raylib.DrawRectangle(0, 0, destWidth, destHeight, new Color(255, 255, 255, (int)(flash * 255f)));
        DrawLayerLabels(destWidth, destHeight);
    }

    // ------------------------------------------------------------------ the layers (plan 32 · OW10)

    /// <summary>The layers drawn over the open field (the console's, a scenario's or the harness's <c>layers</c>); none unless turned on.</summary>
    public DebugLayer Layers { get; set; }

    /// <summary>The field whose people and wild Pokémon the layers tell of (the game's), or null.</summary>
    public OpenField? LayerField { get; set; }

    /// <summary>What the layers drew the last frame (null while none is on).</summary>
    public OpenLayerPicture? LastLayers { get; private set; }

    private readonly List<(Vector2 At, string Text, Color Colour)> layerLabels = new();

    /// <summary>The level each chunk is drawn at this frame, for the chunks' layer.</summary>
    private int? LevelDrawn(int x, int z)
    {
        foreach (var chunk in stream.Ready)
            if (chunk.X == x && chunk.Z == z) return chunk.Level;
        return null;
    }

    private void DrawLayers(OpenScene scene, Camera3D camera)
    {
        layerLabels.Clear();
        if (Layers == DebugLayer.None)
        {
            LastLayers = null;
            return;
        }
        var picture = OpenDebugLayers.Build(scene.Map, LayerField, scene.Feet, Layers, LevelDrawn);
        LastLayers = picture;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthTest();
        Rlgl.DisableDepthMask();
        Rlgl.SetTexture(0);
        foreach (var line in picture.Lines)
        {
            Rlgl.CheckRenderBatchLimit(2);
            Raylib.DrawLine3D(line.A, line.B, line.Colour);
        }
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
        Rlgl.EnableDepthTest();
        foreach (var label in picture.Labels)
        {
            // (only what stands before the camera)
            if (Vector3.Dot(label.At - camera.Position, Vector3.Normalize(camera.Target - camera.Position)) <= 0.5f) continue;
            layerLabels.Add((Raylib.GetWorldToScreenEx(label.At, camera, context.Width, context.Height), label.Text, label.Colour));
        }
    }

    /// <summary>The layers' labels in the 2D pass, at caption size over a shadow of their own, as the grid's.</summary>
    private void DrawLayerLabels(int destWidth, int destHeight)
    {
        if (layerLabels.Count == 0) return;
        const float size = 15f;
        var shadow = new Color(0, 0, 0, 200);
        foreach (var (at, text, colour) in layerLabels)
        {
            float x = at.X * destWidth / context.Width, y = at.Y * destHeight / context.Height;
            if (x < -200f || y < -20f || x > destWidth || y > destHeight) continue;
            float w = UI.Kit.UiFonts.Measure(text, size);
            float left = MathF.Round(x - w / 2f), top = MathF.Round(y - size / 2f);
            UI.Kit.UiFonts.Draw(text, left + 1f, top + 1f, size, shadow);
            UI.Kit.UiFonts.Draw(text, left, top, size, colour);
        }
    }

    // ------------------------------------------------------------------ the shadows

    private float TexelWorld(int i) => sliceRadius[i] * 2f / cascades.SizeOf(i);

    // A bias in each map's own depth: about a few centimetres of the slice's depth range
    private float Bias(int i) => (0.03f + TexelWorld(i) * 0.5f) / (float)sliceRange[i];

    private readonly float[] sliceRadius = new float[OpenCascades.Count];
    private readonly double[] sliceRange = new double[OpenCascades.Count];

    /// <summary>How many frames the farthest shadow map is kept, and how far its slice may have moved meanwhile, metres (under the 3% it is drawn wider).</summary>
    public const int FarFrames = 4;
    private const float FarSlack = 2.5f;
    private OpenMap? farOf;
    private uint farTarget;
    private float farRadius;
    private Vector3 farCentre, farSun;
    private int farAge;

    // The middle map (18 m to 60 m) is drawn every other frame, never in the farthest one's: someone who runs through it
    // is a hand's breadth on by then, which nobody sees at that distance, and no frame draws all three
    private const float MiddleSlack = 1.1f;
    private OpenMap? middleOf;
    private uint middleTarget;
    private float middleRadius;
    private Vector3 middleCentre, middleSun;
    private bool middleKept;

    private void RenderShadows(OpenScene scene, LightRig rig, OpenView view, CharacterRig? rigModel, Matrix4x4 root)
    {
        float aspect = (float)context.PartWidth / context.PartHeight;
        var sun = rig.Light.SunDirection;
        for (int i = 0; i < OpenCascades.Count; i++)
        {
            float near = i == 0 ? (float)OrbitCamera.Near : OpenCascades.Ends[i - 1] * (1f - OpenCascades.Blend);
            var (centre, radius) = OpenCascades.Slice(scene.Eye, view.Forward, Canvas2D.Layout.FovYFor(scene.Lens), aspect, near, OpenCascades.Ends[i]);
            int size = cascades.SizeOf(i);
            // The farthest map holds hills, houses and trees alone, and is most of the pass's triangles: it is kept a few
            // frames (its own matrix with it, so what it says stays true) and drawn again at once when the view, the sun
            // or the map has moved on
            if (i == OpenCascades.Count - 1)
            {
                radius *= 1.03f;
                bool same = ReferenceEquals(farOf, scene.Map) && farTarget == cascades.Target(i).Id && farRadius == radius
                    && Vector3.DistanceSquared(centre, farCentre) < FarSlack * FarSlack && Vector3.Dot(sun, farSun) > 0.999995f;
                if (same && ++farAge < FarFrames) continue;
                (farOf, farTarget, farRadius, farCentre, farSun, farAge) = (scene.Map, cascades.Target(i).Id, radius, centre, sun, 0);
            }
            else if (i == 1)
            {
                radius *= 1.03f;
                bool same = ReferenceEquals(middleOf, scene.Map) && middleTarget == cascades.Target(i).Id && middleRadius == radius
                    && Vector3.DistanceSquared(centre, middleCentre) < MiddleSlack * MiddleSlack && Vector3.Dot(sun, middleSun) > 0.999995f;
                if (same && !middleKept) { middleKept = true; continue; }
                (middleOf, middleTarget, middleRadius, middleCentre, middleSun, middleKept) = (scene.Map, cascades.Target(i).Id, radius, centre, sun, false);
            }
            var (camera, clipNear, clipFar) = OpenCascades.Fit(centre, radius, sun, size);
            sliceRadius[i] = radius;
            sliceRange[i] = clipFar - clipNear;
            var target = cascades.Target(i);
            Raylib.BeginTextureMode(target);
            Raylib.ClearBackground(Color.White);
            Rlgl.SetClipPlanes(clipNear, clipFar);
            Raylib.BeginMode3D(camera);
            lightVP[i] = Raymath.MatrixMultiply(Rlgl.GetMatrixModelview(), Rlgl.GetMatrixProjection());
            Rlgl.DisableBackfaceCulling();
            ShadowTriangles[i] = 0;
            var forward = Vector3.Normalize(camera.Target - camera.Position);
            var right = Vector3.Normalize(Vector3.Cross(forward, camera.Up));
            var up = Vector3.Cross(right, forward);
            float back = (float)(clipFar - clipNear) - radius;
            run.Clear();
            foreach (var chunk in stream.Ready)
            {
                if (!InLightBox(chunk.Min, chunk.Max, camera.Target, right, up, forward, radius, back)) continue;
                run.Add(chunk.Surface);
                ShadowTriangles[i] += chunk.SurfaceTriangles;
            }
            MeshRuns.Draw(run, depth);
            // The buildings and the near trees cast into every map (plan 32 · OW9), the people and Pokémon into the first two, as the player
            var lightCentre = camera.Target;
            ShadowTriangles[i] += buildings.DrawDepth((min, max) => InLightBox(min, max, lightCentre, right, up, forward, radius, back), fine: i == 0, far: i == OpenCascades.Count - 1);
            ShadowTriangles[i] += foliage.DrawDepth((min, max) => InLightBox(min, max, lightCentre, right, up, forward, radius, back));
            if (rigModel != null && i < 2) CharacterRenderer.Draw(context, rigModel, scene.Pose, root, CharacterPass.Depth);
            if (i < 2) DrawMount(scene, CharacterPass.Depth);
            if (i < 2) DrawBike(scene, CharacterPass.Depth);
            if (i < 2) DrawThings(scene, CharacterPass.Depth);
            if (i < 2) figureDraw.DrawLive(context, CharacterPass.Depth, scene.Time, centre, radius);
            if (i < 2) Guest?.Draw(context, CharacterPass.Depth);
            Rlgl.EnableBackfaceCulling();
            Raylib.EndMode3D();
            Raylib.EndTextureMode();
        }
        Rlgl.SetClipPlanes(0.01, 1000.0);
    }

    /// <summary>Whether a box can cast into a map's box: within its side and its height on the plane facing the sun, and from behind it to its far side along the light.</summary>
    private static bool InLightBox(Vector3 min, Vector3 max, Vector3 centre, Vector3 right, Vector3 up, Vector3 forward, float radius, float behind)
    {
        float r0 = float.MaxValue, r1 = float.MinValue, u0 = float.MaxValue, u1 = float.MinValue, f0 = float.MaxValue, f1 = float.MinValue;
        for (int c = 0; c < 8; c++)
        {
            var p = new Vector3((c & 1) == 0 ? min.X : max.X, (c & 2) == 0 ? min.Y : max.Y, (c & 4) == 0 ? min.Z : max.Z) - centre;
            float r = Vector3.Dot(p, right), u = Vector3.Dot(p, up), f = Vector3.Dot(p, forward);
            r0 = MathF.Min(r0, r); r1 = MathF.Max(r1, r);
            u0 = MathF.Min(u0, u); u1 = MathF.Max(u1, u);
            f0 = MathF.Min(f0, f); f1 = MathF.Max(f1, f);
        }
        return r1 >= -radius && r0 <= radius && u1 >= -radius && u0 <= radius && f1 >= -behind && f0 <= radius;
    }

    // ------------------------------------------------------------------ the mount (plan 30 · FM13)

    /// <summary>Whether the last frame drew the mount, and in which form.</summary>
    public string? MountDrawn { get; private set; }

    /// <summary>The mount in a pass, its flash (out of its ball, a change of form) set for its colour and taken off after.</summary>
    private void DrawMount(OpenScene scene, CharacterPass pass)
    {
        if (pass == CharacterPass.Color) MountDrawn = scene.Mount?.Model.Species;
        if (scene.Mount is not { } mount) return;
        bool flash = pass == CharacterPass.Color && mount.Flash > 0f;
        if (flash) context.Shaders.SetFlash(Color.White, Core.Accessibility.Flash(Math.Clamp(mount.Flash, 0f, 1f)));
        PokemonRenderer.Draw(context, mount.Model, mount.Pose, mount.Root, pass);
        if (flash) context.Shaders.SetFlash(default, 0f);
    }

    /// <summary>Whether the last frame drew the Rotom Bike.</summary>
    public bool BikeDrawn { get; private set; }

    /// <summary>The Rotom Bike in a pass (style guide, "The Rotom Bike").</summary>
    private void DrawBike(OpenScene scene, CharacterPass pass)
    {
        if (pass == CharacterPass.Color) BikeDrawn = scene.Bike != null;
        if (scene.Bike is not { } bike) return;
        RotomBikeArt.Draw(context, bike, pass);
    }

    /// <summary>The frame's moving things in a pass (style guide, "Open world", "Things that move").</summary>
    private void DrawThings(OpenScene scene, CharacterPass pass)
    {
        if (scene.Things is { } things) OpenThings.Draw(context, things, pass);
    }

    // ------------------------------------------------------------------ the mirror

    /// <summary>
    /// On a preset that reflects, with water near the middle of the picture: the land and the player mirrored about the
    /// water's height there into the mirror (style guide, "Open world", "Water"), and the water told of it.
    /// </summary>
    private void RenderMirror(OpenScene scene, CharacterRig? rigModel, Matrix4x4 root)
    {
        Mirrored = false;
        shaders.SetWaterMirror(false, 0f, Matrix4x4.Identity);
        if (!context.HasMirror) return;
        // The water's height nearest where the camera looks: where its ray meets the feet's height, or the feet
        var look = Vector3.Normalize(scene.Target - scene.Eye);
        var at = look.Y < -0.05f ? scene.Eye + look * ((scene.Feet.Y - scene.Eye.Y) / look.Y) : scene.Feet;
        if (stream.WaterNear(at.X, at.Z, 40f) is not { } plane) return;
        Mirrored = true;
        MirrorPlane = plane;
        var eye = new Vector3(scene.Eye.X, 2f * plane - scene.Eye.Y, scene.Eye.Z);
        var target = new Vector3(scene.Target.X, 2f * plane - scene.Target.Y, scene.Target.Z);
        var mirror = new Camera3D(eye, target, Vector3.UnitY, Canvas2D.Layout.FovYFor(scene.Lens), CameraProjection.Perspective);
        float aspect = context.MirrorWidth / (float)context.MirrorHeight;
        var view = new OpenView(eye, target, Canvas2D.Layout.FovYFor(scene.Lens), aspect, (float)OrbitCamera.Near, 300f);

        Raylib.BeginTextureMode(context.Mirror);
        Raylib.ClearBackground(new Color(0, 0, 0, 0));
        Rlgl.SetClipPlanes(OrbitCamera.Near, 300.0);
        Raylib.BeginMode3D(mirror);
        var vp = Raymath.MatrixMultiply(Rlgl.GetMatrixModelview(), Rlgl.GetMatrixProjection());
        cascades.Bind();
        shaders.SetMirrorClip(true, plane - 0.02f);
        // Seen from under the plane, what faces it is the side its reflection shows
        Rlgl.EnableBackfaceCulling();
        run.Clear();
        foreach (var chunk in stream.Ready)
            if (view.Sees(chunk.Min, chunk.Max) && chunk.Max.Y > plane) run.Add(chunk.Surface);
        MeshRuns.Draw(run, terrain);
        // What stands over the water is mirrored too (plan 32 · OW9): the buildings, the near trees and the live figures
        buildings.Draw(view.Sees);
        foliage.Draw();
        // A rider stands over the water even while the mount swims (plan 30 · FM13): the clip plane takes what is under it
        if (rigModel != null && (!scene.Swimming || scene.Mount != null || scene.Bike != null))
        {
            CharacterRenderer.Draw(context, rigModel, scene.Pose, root, CharacterPass.Color);
            CharacterRenderer.Draw(context, rigModel, scene.Pose, root, CharacterPass.Outline);
        }
        DrawMount(scene, CharacterPass.Color);
        DrawBike(scene, CharacterPass.Color);
        DrawThings(scene, CharacterPass.Color);
        figureDraw.DrawLive(context, CharacterPass.Color, scene.Time);
        Guest?.Draw(context, CharacterPass.Color);
        shaders.SetMirrorClip(false, 0f);
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        cascades.Unbind();
        Rlgl.SetClipPlanes(0.01, 1000.0);
        shaders.SetWaterMirror(true, plane, vp);
    }

    // ------------------------------------------------------------------ the land, the plain and the water

    // The land's pieces of a pass, gathered in their order and drawn as one run (MeshRuns): they share a material and
    // stand where they were made, and a region's land in view is hundreds of them
    private readonly List<Mesh> run = new();
    private readonly List<(float Away, Mesh Land)> nearFirst = new();

    private void DrawLand(OpenView view, OpenScene scene)
    {
        Array.Clear(ChunksAt);
        if (ChunksAt.Length < 3) ChunksAt = new int[3];
        ChunksDrawn = 0;
        TerrainTriangles = 0;
        Rlgl.EnableBackfaceCulling();
        run.Clear();
        foreach (var chunk in stream.Ready)
        {
            if (chunk.Level < ChunksAt.Length) ChunksAt[chunk.Level]++;
            if (!view.Sees(chunk.Min, chunk.Max)) continue;
            float dx = MathF.Max(0f, MathF.Max(chunk.Min.X - scene.Eye.X, scene.Eye.X - chunk.Max.X)), dz = MathF.Max(0f, MathF.Max(chunk.Min.Z - scene.Eye.Z, scene.Eye.Z - chunk.Max.Z));
            nearFirst.Add((dx * dx + dz * dz, chunk.Surface));
            FrameProfiler.Count(chunk.SurfaceTriangles);
            TerrainTriangles += chunk.SurfaceTriangles;
            ChunksDrawn++;
        }
        // (from near to far, so a hill's far side is never shaded under its near one)
        nearFirst.Sort(static (a, b) => a.Away.CompareTo(b.Away));
        foreach (var (_, land) in nearFirst) run.Add(land);
        nearFirst.Clear();
        if (horizonLoaded) { run.Add(horizon); FrameProfiler.Count(horizon.TriangleCount); }
        foreach (var tile in between)
        {
            if (!view.Sees(tile.Min, tile.Max)) continue;
            run.Add(tile.Land);
            FrameProfiler.Count(tile.Land.TriangleCount);
        }
        MeshRuns.Draw(run, terrain);
        if (!DrawSkirts) return;
        // The skirts hang under the borders: drawn from either side, cast nothing
        Rlgl.DisableBackfaceCulling();
        run.Clear();
        foreach (var chunk in stream.Ready)
            if (chunk.Skirts is { } skirts && view.Sees(chunk.Min - new Vector3(0, 1, 0), chunk.Max))
            {
                run.Add(skirts);
                FrameProfiler.Count(skirts.TriangleCount);
            }
        MeshRuns.Draw(run, terrain);
        Rlgl.EnableBackfaceCulling();
    }

    private void DrawWater(OpenView view)
    {
        WaterTriangles = 0;
        var mirror = Mirrored ? context.Mirror.Texture : atlas;
        Raylib.SetMaterialTexture(ref water, MaterialMapIndex.Metalness, mirror);
        run.Clear();
        foreach (var chunk in stream.Ready)
        {
            if (chunk.Water is not { } mesh || !view.Sees(chunk.Min, chunk.Max)) continue;
            run.Add(mesh);
            FrameProfiler.Count(chunk.WaterTriangles);
            WaterTriangles += chunk.WaterTriangles;
        }
        foreach (var tile in between)
        {
            if (tile.Sea is not { } sheet || !view.Sees(tile.Min, tile.Max)) continue;
            run.Add(sheet);
            FrameProfiler.Count(sheet.TriangleCount);
        }
        if (horizonSeaLoaded)
        {
            run.Add(horizonSea);
            FrameProfiler.Count(HorizonSeaTriangles);
            WaterTriangles += HorizonSeaTriangles;
        }
        MeshRuns.Draw(run, water);
    }

    // The land between the places, which the baker left out (OpenBetween), a tile to a square of eight chunks
    private readonly List<(Mesh Land, Mesh? Sea, Vector3 Min, Vector3 Max)> between = new();

    private void UnloadHorizonSea()
    {
        foreach (var tile in between)
        {
            Gpu.Unload(tile.Land);
            if (tile.Sea is { } sheet) Gpu.Unload(sheet);
        }
        between.Clear();
        if (horizonSeaLoaded) Gpu.Unload(horizonSea);
        horizonSeaLoaded = false;
        HorizonSeaTriangles = 0;
    }

    /// <summary>
    /// The land beyond the region's last chunks (style guide, "Open world", "Beyond the region"; plan 32 · OW9's rings
    /// to the horizon, <see cref="OpenHorizon"/>), made once a map: rings round the region's extent that meet its border
    /// at the border's own heights and ease to its median by 124 m, as OW8's plain did, and rise from there into far hills
    /// with their forests out to the fog. The heights are the ground's the rules collide with, read every 2 m round the border.
    /// </summary>
    private void PrepareHorizon(OpenMap map)
    {
        var bounds = stream.Bounds;
        if (bounds.X1 < bounds.X0)
        {
            foliage.Use(map, null);
            return;
        }
        if (horizonLoaded && ReferenceEquals(horizonMap, map)) return;
        if (horizonLoaded) Gpu.Unload(horizon);
        horizonLoaded = false;
        UnloadHorizonSea();
        var ground = map.Ground;
        // The rings to the horizon (plan 32 · OW9), their hills the map's own by its name, and their far forests; where
        // a long run of the border is under water, the sea beyond it (plan 34 · PD1's second session)
        float? HeightAt(float x, float z) => ground.Footing(x, z, 2000, -2000, boxes: false)?.Y is { } y ? (float)y : null;
        float? WaterAt(float x, float z) => ground.WaterAt(x, z) is { } w ? (float)w : null;
        bool SnowAt(float x, float z) => ground.CoverUnder(x, z, 2000, -2000) == OpenCover.Snow;
        // Whatever chunk of the region's rectangle was never baked is given land first, and the rings begin from that too
        var filled = OpenBetween.Of(bounds, stream.Has, HeightAt, WaterAt, Core.SplitMix.Fnv(map.Name), SnowAt);
        bool Between(float x, float z) => filled != null && filled.Holds((int)MathF.Floor(x / 32f), (int)MathF.Floor(z / 32f));
        var land = OpenHorizon.Of(bounds, (x, z) => Between(x, z) ? filled!.HeightAt(x, z) : HeightAt(x, z), Core.SplitMix.Fnv(map.Name),
            waterAt: (x, z) => Between(x, z) ? filled!.WaterAt(x, z) : WaterAt(x, z), snowAt: SnowAt, counts: (x, z) => !Between(x, z));
        if (filled != null)
        {
            foreach (var tile in filled.Tiles)
            {
                var mesh = tile.Land.Pack();
                Gpu.Upload(ref mesh, "openchunk");
                Mesh? sheet = null;
                if (tile.Sea.Count > 0)
                {
                    var packed = tile.Sea.Pack();
                    Gpu.Upload(ref packed, "openchunk");
                    sheet = packed;
                }
                between.Add((mesh, sheet, tile.Min, tile.Max));
            }
            land.Trees.AddRange(filled.Trees);
        }
        horizon = land.Mesh.Pack();
        Gpu.Upload(ref horizon, "openchunk");
        HorizonTriangles = land.Mesh.Triangles;
        if (land.Sea is { Triangles: > 0 } sea)
        {
            horizonSea = sea.Pack();
            Gpu.Upload(ref horizonSea, "openchunk");
            horizonSeaLoaded = true;
            HorizonSeaTriangles = sea.Triangles;
        }
        HorizonTrees = land.Trees.Count;
        horizonLoaded = true;
        horizonMap = map;
        falls.Use(map);
        foliage.Use(map, land.Trees);
    }

    private OpenMap? horizonMap;

    /// <summary>How far under the region the first ring begins, and how far out it keeps the border's own heights, in metres (<see cref="OpenHorizon"/>'s).</summary>
    public const float HorizonUnder = OpenHorizon.Under, HorizonNear = OpenHorizon.Near;

    /// <summary>How far out the land has come to the border's median height, in metres, where the far hills begin.</summary>
    public const float HorizonLevel = OpenHorizon.Level;

    /// <summary>How far under the border's own height the first rings lie: under the region's ground, too little for the outlines.</summary>
    public const float HorizonDrop = OpenHorizon.Drop;

    /// <summary>
    /// The land beyond a region as vertices (GPU-free; <see cref="OpenHorizon.Of"/> without its trees, the hills of seed
    /// nought): the region's extent in chunks, and the ground's height at a point (null where there is none).
    /// </summary>
    public static OpenVertices Horizon((int X0, int Z0, int X1, int Z1) bounds, Func<float, float, float?> heightAt) =>
        OpenHorizon.Of(bounds, heightAt, 0u, trees: false).Mesh;

    // ------------------------------------------------------------------ the weather

    // Where the weather stops in each metre's column of the map: the first surface a ray down from the sky meets
    private readonly Dictionary<(int, int), float> shelter = new();
    private OpenMap? shelterMap;

    /// <summary>How high the sky's weather comes down in a column of the map: the first ground a ray from far over it meets, kept once asked (a metre's column).</summary>
    private float ShelterAt(OpenMap map, float x, float z)
    {
        if (!ReferenceEquals(shelterMap, map)) { shelter.Clear(); shelterMap = map; }
        var key = ((int)MathF.Floor(x), (int)MathF.Floor(z));
        if (shelter.TryGetValue(key, out float height)) return height;
        const double From = 400;
        var hit = map.Ground.Raycast(new OpenVec(key.Item1 + 0.5, From, key.Item2 + 0.5), new OpenVec(0, -1, 0), From * 2);
        height = hit is { } t ? (float)(From - t) : float.MinValue;
        shelter[key] = height;
        return height;
    }

    // The water's surface over a metre's column of the map, kept as the shelter's heights are (the air's life asks it
    // of the same few spots every frame)
    private readonly Dictionary<(int, int), float?> waterOver = new();
    private OpenMap? waterMap;

    private float? WaterOver(OpenMap map, float x, float z)
    {
        if (!ReferenceEquals(waterMap, map)) { waterOver.Clear(); grassAt.Clear(); waterMap = map; }
        var key = ((int)MathF.Floor(x), (int)MathF.Floor(z));
        if (waterOver.TryGetValue(key, out float? level)) return level;
        level = map.Ground.WaterAt(key.Item1 + 0.5, key.Item2 + 0.5) is { } w ? (float)w : null;
        waterOver[key] = level;
        return level;
    }

    private readonly Dictionary<(int, int), bool> grassAt = new();

    // Whether the first ground the sky meets over a metre's column is grass (not a road, paving, sand, rock or a roof)
    private bool GrassAt(OpenMap map, float x, float z)
    {
        if (!ReferenceEquals(waterMap, map)) { waterOver.Clear(); grassAt.Clear(); waterMap = map; }
        var key = ((int)MathF.Floor(x), (int)MathF.Floor(z));
        if (grassAt.TryGetValue(key, out bool grass)) return grass;
        float top = ShelterAt(map, x, z);
        grass = top > float.MinValue / 2f
            && map.Ground.CoverUnder(key.Item1 + 0.5, key.Item2 + 0.5, top + 0.6, top - 1.0) is OpenCover.Grass or OpenCover.GrassLight or OpenCover.GrassDeep or OpenCover.Highland;
        grassAt[key] = grass;
        return grass;
    }

    private CaveLook? cave;
    private readonly List<CaveLight> caveLights = new();

    /// <summary>The lights of the cave the player is in, for the harness.</summary>
    public int CaveLights => caveLights.Count;

    // The frame's lights under rock: what is strewn there that glows, and the torches and charged stones a place stands
    private void CaveLightsOf(OpenScene scene)
    {
        caveLights.Clear();
        if (scene.CaveShare <= 0f) return;
        var found = foliage.Lights;
        foreach (var o in scene.Map.Monuments)
        {
            if (OpenCaves.LightOf(o.Kind) is not { } glow) continue;
            const float m = OpenPos.PerMetre;
            var at = new Vector3((o.Box.Min.X + o.Box.Max.X) / 2f / m, o.Box.Min.Y / m, (o.Box.Min.Z + o.Box.Max.Z) / 2f / m);
            float d = Vector2.Distance(new Vector2(at.X, at.Z), new Vector2(scene.Eye.X, scene.Eye.Z));
            if (d >= OpenCaves.LightsWithin) continue;
            float tall = (o.Box.Max.Y - o.Box.Min.Y) / (float)m, wavers = o.Kind == OpenMonumentKind.Torch ? OpenCaves.Flicker(at, scene.Time) : 1f;
            // (a place's own lights before what is strewn at the same distance)
            found.Add((MathF.Max(0f, d - 6f), new CaveLight(at + new Vector3(0, MathF.Min(glow.Over, tall), 0), glow.Colour * wavers, glow.Reach)));
        }
        OpenCaves.Choose(found, caveLights);
    }

    // What those lights come to at a place, for whoever stands there
    private Vector3 CaveLightAt(Vector3 at)
    {
        var sum = Vector3.Zero;
        foreach (var light in caveLights)
        {
            float k = Math.Clamp(1f - Vector3.Distance(at, light.At) / light.Reach, 0f, 1f);
            sum += light.Colour * (k * k);
        }
        return sum;
    }

    /// <summary>
    /// What lives in the air (style guide, "Open world", "Life in the air"; <see cref="OpenLife"/>): butterflies,
    /// birds and seeds lit by the scene as the weather's pieces are, the fireflies' light added to it. In the scene's
    /// pass alone (never the mirror's), over the first ground the sky meets.
    /// </summary>
    private void DrawLife(OpenScene scene, LightRig rig)
    {
        var look = scene.Target - scene.Eye;
        var air = new OpenAir(scene.Eye, scene.Time, scene.Hour, InTheAir(scene.Weather), scene.CaveShare,
            OpenSeasonLook.For(scene.Season).Flowers, scene.Season == Core.Season.Winter,
            look.LengthSquared() > 1e-6f ? Vector3.Normalize(look) : default, scene.CaveShare > 0f ? cave?.Motes ?? default : default);
        OpenLife.Pieces(air, (x, z) => ShelterAt(scene.Map, x, z), (x, z) => WaterOver(scene.Map, x, z), lifeLit, lifeDots, lifeGlow, buildings.Chimneys,
            (x, z) => GrassAt(scene.Map, x, z), scene.Map.AirSpots);
        scene.Trail?.Pieces(scene.Time, lifeLit, lifeDots, scene.Eye);
        LifePieces = lifeLit.Count + lifeDots.Count + lifeGlow.Count;
        if (LifePieces == 0) return;
        var lightLevel = rig.Light.SkyAmbient * 0.8f + rig.Light.SunColor * MathF.Max(0f, rig.Light.SunDirection.Y) * 0.9f;
        float lit = Math.Clamp((lightLevel.X + lightLevel.Y + lightLevel.Z) / 3f * 1.35f, 0.25f, 1.1f);
        if (scene.Trail is { Prints.Count: > 0 } trail) DrawPrints(trail, scene.Time, lit);
        DrawBeamRibbons(scene, lifeLit, BlendMode.Alpha, lit);
        DrawDots(scene, lifeDots, BlendMode.Alpha, lit);
        DrawDots(scene, lifeGlow, BlendMode.Additive, 1f);
    }

    /// <summary>
    /// The prints on the ground (style guide, "Open world", "Under the feet"): each an oval laid on the slope it was made on, a
    /// hair over it, dark at the middle and soft at its rim; a hoof's is two halves with the ground showing between.
    /// </summary>
    private static void DrawPrints(OpenTrail trail, double now, float lit)
    {
        Rlgl.DrawRenderBatchActive();
        Raylib.BeginBlendMode(BlendMode.Alpha);
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        Rlgl.Begin(DrawMode.Triangles);
        foreach (var print in trail.Prints)
        {
            float shows = OpenTrail.Shows(print, now);
            if (shows <= 0f) continue;
            (float sin, float cos) = MathF.SinCos(print.Yaw);
            var ahead = new Vector3(sin, print.Slope.Y, cos);
            var left = new Vector3(cos, print.Slope.X, -sin);
            var c = print.Colour;
            byte r = (byte)Math.Min(255f, c.R * lit), g = (byte)Math.Min(255f, c.G * lit), b = (byte)Math.Min(255f, c.B * lit), a = (byte)(c.A * shows);
            void Oval(Vector3 middle, float along, float across)
            {
                const int Sides = 9;
                for (int i = 0; i < Sides; i++)
                {
                    (float s0, float c0) = MathF.SinCos(MathF.PI * 2f * i / Sides);
                    (float s1, float c1) = MathF.SinCos(MathF.PI * 2f * (i + 1) / Sides);
                    var p0 = middle + ahead * (c0 * along) + left * (s0 * across);
                    var p1 = middle + ahead * (c1 * along) + left * (s1 * across);
                    Rlgl.Color4ub(r, g, b, a);
                    Rlgl.Vertex3f(middle.X, middle.Y, middle.Z);
                    Rlgl.Color4ub(r, g, b, 0);
                    Rlgl.Vertex3f(p0.X, p0.Y, p0.Z);
                    Rlgl.Vertex3f(p1.X, p1.Y, p1.Z);
                }
            }
            var at = print.At + new Vector3(0f, 0.022f, 0f);
            if (print.Hoof)
            {
                Oval(at + left * (print.Wide * 0.30f), print.Long * 0.62f, print.Wide * 0.36f);
                Oval(at - left * (print.Wide * 0.30f), print.Long * 0.62f, print.Wide * 0.36f);
            }
            else
            {
                Oval(at + ahead * (print.Long * 0.20f), print.Long * 0.42f, print.Wide * 0.66f);
                Oval(at - ahead * (print.Long * 0.34f), print.Long * 0.24f, print.Wide * 0.52f);
            }
        }
        Rlgl.End();
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableBackfaceCulling();
        Rlgl.EnableDepthMask();
        Raylib.EndBlendMode();
    }

    /// <summary>
    /// Round dots, each whole at its middle and fading to nothing at its rim: a piece's middle is the dot's, its width
    /// the dot's size across. Added to the picture they are lights (a firefly and its halo); blended over it they are
    /// soft things lit by the scene (a seed on the wind). A fan of triangles facing the camera with the colour at its
    /// hub and nothing at its rim, so no texture is asked for: six triangles for a dot under 0.3 m across, eight for a
    /// larger one (each corner is a call of its own, and a town's air is hundreds of dots).
    /// </summary>
    private static void DrawDots(OpenScene scene, List<WeatherPiece> pieces, BlendMode blend, float lit)
    {
        if (pieces.Count == 0) return;
        bool added = blend == BlendMode.Additive;
        Rlgl.DrawRenderBatchActive();
        Raylib.BeginBlendMode(blend);
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        Rlgl.Begin(DrawMode.Triangles);
        foreach (var piece in pieces)
        {
            var middle = (piece.Head + piece.Tail) * 0.5f;
            var toEye = scene.Eye - middle;
            if (toEye.LengthSquared() < 1e-8f) continue;
            toEye = Vector3.Normalize(toEye);
            var right = Vector3.Cross(Vector3.UnitY, toEye);
            right = right.LengthSquared() < 1e-8f ? Vector3.UnitX : Vector3.Normalize(right);
            var up = Vector3.Cross(toEye, right);
            float radius = piece.Width * 0.5f, a = piece.Colour.A / 255f;
            // Added, the alpha scales the colour and the rim is black; blended, the colour is the scene's light on it and the rim clear
            float scale = added ? a : lit;
            byte r = (byte)Math.Min(255f, piece.Colour.R * scale), g = (byte)Math.Min(255f, piece.Colour.G * scale), b = (byte)Math.Min(255f, piece.Colour.B * scale);
            byte hub = added ? (byte)255 : piece.Colour.A;
            var ring = piece.Width < 0.3f ? SmallDot : LargeDot;
            var p0 = middle + (right * ring[0].X + up * ring[0].Y) * radius;
            for (int s = 1; s < ring.Length; s++)
            {
                var p1 = middle + (right * ring[s].X + up * ring[s].Y) * radius;
                Rlgl.Color4ub(r, g, b, hub);
                Rlgl.Vertex3f(middle.X, middle.Y, middle.Z);
                if (added) Rlgl.Color4ub(0, 0, 0, 255); else Rlgl.Color4ub(r, g, b, 0);
                Rlgl.Vertex3f(p0.X, p0.Y, p0.Z);
                Rlgl.Vertex3f(p1.X, p1.Y, p1.Z);
                p0 = p1;
            }
        }
        Rlgl.End();
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
        Raylib.EndBlendMode();
    }

    // A dot's rim: the corners of its fan round the unit circle, the first again at the end
    private static readonly Vector2[] SmallDot = RingOf(6), LargeDot = RingOf(8);

    private static Vector2[] RingOf(int spokes)
    {
        var ring = new Vector2[spokes + 1];
        for (int s = 0; s <= spokes; s++) ring[s] = new Vector2(MathF.Cos(s * MathF.Tau / spokes), MathF.Sin(s * MathF.Tau / spokes));
        return ring;
    }

    private void DrawWeather(OpenScene scene, LightRig rig)
    {
        // Nothing falls under what roofs it over (a tunnel seen from its mouth) or inside rock: only over the first ground
        // the sky meets
        OpenWeatherFx.Pieces(scene.Weather, scene.Eye, scene.Time, (1f - scene.CaveShare) * (Guest?.OwnWeather ?? 1f), pieces, (x, z) => ShelterAt(scene.Map, x, z));
        CalledDown(scene);
        WeatherPieces = pieces.Count;
        if (pieces.Count == 0) return;
        // Lit by the scene's light as it stands: no rain glows at night
        var lightLevel = rig.Light.SkyAmbient * 0.8f + rig.Light.SunColor * MathF.Max(0f, rig.Light.SunDirection.Y) * 0.9f;
        float lit = Math.Clamp((lightLevel.X + lightLevel.Y + lightLevel.Z) / 3f * 1.35f, 0.25f, 1.1f);
        Rlgl.DrawRenderBatchActive();
        Raylib.BeginBlendMode(BlendMode.Alpha);
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        Rlgl.Begin(DrawMode.Quads);
        foreach (var piece in pieces)
        {
            var along = piece.Head - piece.Tail;
            var toEye = scene.Eye - (piece.Head + piece.Tail) * 0.5f;
            var side = Vector3.Cross(along.LengthSquared() > 1e-8f ? along : Vector3.UnitY, toEye);
            if (side.LengthSquared() < 1e-10f) continue;
            side = Vector3.Normalize(side) * (piece.Width * 0.5f);
            var c = piece.Colour;
            Rlgl.Color4ub((byte)Math.Min(255, c.R * lit), (byte)Math.Min(255, c.G * lit), (byte)Math.Min(255, c.B * lit), c.A);
            // A flake is as long as it is wide: a square facing the camera
            var tail = along.LengthSquared() < piece.Width * piece.Width ? piece.Head - Vector3.Normalize(Vector3.Cross(side, toEye)) * piece.Width : piece.Tail;
            Rlgl.Vertex3f(piece.Head.X - side.X, piece.Head.Y - side.Y, piece.Head.Z - side.Z);
            Rlgl.Vertex3f(tail.X - side.X, tail.Y - side.Y, tail.Z - side.Z);
            Rlgl.Vertex3f(tail.X + side.X, tail.Y + side.Y, tail.Z + side.Z);
            Rlgl.Vertex3f(piece.Head.X + side.X, piece.Head.Y + side.Y, piece.Head.Z + side.Z);
        }
        Rlgl.End();
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
        Raylib.EndBlendMode();
    }

    /// <summary>
    /// The lit dens' beams (plan 33 · GL3; style guide, "Max Raid dens"): light added to the scene, undimmed at every hour
    /// so that after dark they are the brightest thing on the downs, hidden behind the hills by the depth already drawn
    /// and writing none of their own.
    /// </summary>
    private void DrawBeams(OpenScene scene)
    {
        DenBeams.Pieces(scene.Beams ?? Array.Empty<DenBeam>(), scene.Eye, scene.Time, beamPieces, beamSolids);
        BeamPieces = beamPieces.Count + beamSolids.Count;
        if (BeamPieces == 0) return;
        // A black crystal's body first, over the picture; then every light, added to it
        DrawBeamRibbons(scene, beamSolids, BlendMode.Alpha);
        DrawBeamRibbons(scene, beamPieces, BlendMode.Additive);
    }

    /// <summary>
    /// How many metres a tile of a scene effect is drawn at when it is lit at a marker of an open map (plan 46 · CP24;
    /// style guide, "Open world", "Scene effects at a marker"): twice the building kit's tile, since an open map is
    /// looked at from further off than the grid.
    /// </summary>
    public const float EffectMetresPerTile = 3f;

    /// <summary>
    /// A script's scene effects lit at markers (plan 46 · CP24): the grid's own cells of their atlas, a standing piece
    /// turned to the eye about the upright and a flat one lying on the ground, drawn as the grid draws them, undimmed
    /// and writing no depth.
    /// </summary>
    private void DrawSceneEffects(OpenScene scene)
    {
        if (scene.Effects is not { Count: > 0 } effects) return;
        var atlas = SceneTextures.Effects;
        const float cell = SceneFx.Cell;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        foreach (var q in effects)
        {
            float u0 = q.Cell % SceneFx.Columns * cell / atlas.Width, u1 = (q.Cell % SceneFx.Columns + 1) * cell / atlas.Width;
            float v0 = q.Cell / SceneFx.Columns * cell / atlas.Height, v1 = (q.Cell / SceneFx.Columns + 1) * cell / atlas.Height;
            Vector3 a, b, c, d;
            if (q.Flat)
            {
                float hw = q.Width / 2f, hd = q.Height / 2f, y = q.At.Y + 0.05f;
                a = new(q.At.X - hw, y, q.At.Z + hd); b = new(q.At.X + hw, y, q.At.Z + hd);
                c = new(q.At.X + hw, y, q.At.Z - hd); d = new(q.At.X - hw, y, q.At.Z - hd);
            }
            else
            {
                var toEye = new Vector2(scene.Eye.X - q.At.X, scene.Eye.Z - q.At.Z);
                var side = toEye.LengthSquared() < 1e-6f ? Vector2.UnitX : Vector2.Normalize(new Vector2(-toEye.Y, toEye.X));
                var half = new Vector3(side.X, 0, side.Y) * (q.Width / 2f);
                var foot = q.At + Vector3.UnitY * q.Lift;
                var top = foot + Vector3.UnitY * q.Height;
                a = foot - half; b = foot + half; c = top + half; d = top - half;
            }
            Rlgl.CheckRenderBatchLimit(4);
            Rlgl.SetTexture(atlas.Id);
            Rlgl.Begin(DrawMode.Quads);
            Rlgl.Color4ub(q.Tint.R, q.Tint.G, q.Tint.B, q.Tint.A);
            Rlgl.TexCoord2f(u0, v1); Rlgl.Vertex3f(a.X, a.Y, a.Z);
            Rlgl.TexCoord2f(u1, v1); Rlgl.Vertex3f(b.X, b.Y, b.Z);
            Rlgl.TexCoord2f(u1, v0); Rlgl.Vertex3f(c.X, c.Y, c.Z);
            Rlgl.TexCoord2f(u0, v0); Rlgl.Vertex3f(d.X, d.Y, d.Z);
            Rlgl.End();
        }
        Rlgl.SetTexture(0);
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableBackfaceCulling();
        Rlgl.EnableDepthMask();
    }

    private static void DrawBeamRibbons(OpenScene scene, List<WeatherPiece> pieces, BlendMode blend, float lit = 1f)
    {
        if (pieces.Count == 0) return;
        Rlgl.DrawRenderBatchActive();
        Raylib.BeginBlendMode(blend);
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        Rlgl.SetTexture(Rlgl.GetTextureIdDefault());
        Rlgl.Begin(DrawMode.Quads);
        foreach (var piece in pieces)
        {
            var along = piece.Head - piece.Tail;
            var toEye = scene.Eye - (piece.Head + piece.Tail) * 0.5f;
            var side = Vector3.Cross(along, toEye);
            if (side.LengthSquared() < 1e-10f) continue;
            side = Vector3.Normalize(side);
            // A tapering piece (a crystal's facet) is as wide at each end as it says
            var head = side * (piece.Width * 0.5f);
            var tail = side * (piece.WidthAtTail * 0.5f);
            var c = piece.Colour;
            // Additive: the alpha scales the colour, so a faint halo adds little
            float a = c.A / 255f;
            // (what the scene lights, by its light as it stands: the air's life; a beam's body at its own colour)
            if (blend == BlendMode.Alpha) Rlgl.Color4ub((byte)Math.Min(255f, c.R * lit), (byte)Math.Min(255f, c.G * lit), (byte)Math.Min(255f, c.B * lit), c.A);
            else Rlgl.Color4ub((byte)(c.R * a), (byte)(c.G * a), (byte)(c.B * a), 255);
            Rlgl.Vertex3f(piece.Head.X - head.X, piece.Head.Y - head.Y, piece.Head.Z - head.Z);
            Rlgl.Vertex3f(piece.Tail.X - tail.X, piece.Tail.Y - tail.Y, piece.Tail.Z - tail.Z);
            Rlgl.Vertex3f(piece.Tail.X + tail.X, piece.Tail.Y + tail.Y, piece.Tail.Z + tail.Z);
            Rlgl.Vertex3f(piece.Head.X + head.X, piece.Head.Y + head.Y, piece.Head.Z + head.Z);
        }
        Rlgl.End();
        Rlgl.DrawRenderBatchActive();
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
        Raylib.EndBlendMode();
    }

    private static Color ToColour(Vector3 c) =>
        new((int)Math.Clamp(c.X * 255f, 0f, 255f), (int)Math.Clamp(c.Y * 255f, 0f, 255f), (int)Math.Clamp(c.Z * 255f, 0f, 255f), 255);

    /// <summary>How bright a bubble's paper is under a rig: dimmed some of the way with the scene after dark, as the grid's (it is paper, not a lamp).</summary>
    private static float Paper(LightRig rig)
    {
        var level = rig.Light.SkyAmbient * 0.8f + rig.Light.SunColor * MathF.Max(0f, rig.Light.SunDirection.Y) * 0.9f;
        float brightness = Math.Clamp((level.X + level.Y + level.Z) / 3f * 1.35f, 0f, 1f);
        return 0.35f + 0.65f * brightness;
    }

    /// <summary>Lets go of the map's chunks, buildings and trees (another map, or none).</summary>
    public void Forget()
    {
        stream.Use(null);
        buildings.Use(null, context, shaders);
        foliage.Use(null, null);
        falls.Use(null);
        farOf = null;
        // The land beyond is made again with the trees, whatever map comes next
        horizonMap = null;
    }

    public void Unload()
    {
        stream.Use(null);
        cascades.Unload();
        if (horizonLoaded) Gpu.Unload(horizon);
        horizonLoaded = false;
        UnloadHorizonSea();
        horizonMap = null;
        if (resources) Gpu.Unload(atlas);
        resources = false;
        buildings.Unload();
        falls.Unload();
        foliage.Unload();
        figureDraw.Unload();
        shaders.Unload();
    }
}
