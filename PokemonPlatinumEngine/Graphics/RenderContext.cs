using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// GPU resources shared by the 3D renderers (field and battle): shaders, the sun's shadow map, the scene target
/// (supersampled on the high preset, with a depth texture the post passes can read), half-resolution blur,
/// bloom and ambient-occlusion buffers, and the materials used for characters. Only one 3D scene is rendered per
/// frame, so they can share everything.
/// </summary>
public sealed class RenderContext
{
    /// <summary>The canvas's width in layout units (1920 on a 16:9 picture): every target the scene uses takes its shape.</summary>
    public int Width { get; private set; }

    /// <summary>The canvas's height in layout units (1080 on a 16:9 picture).</summary>
    public int Height { get; private set; }

    /// <summary>
    /// The picture's canvas, in layout units (rulings, "Other shapes of screen, and the resolution"): the scene's
    /// targets are made again at its shape once it changes, as a preset's change makes them; the shaders stay.
    /// </summary>
    public void SetCanvas(int width, int height)
    {
        if (width == Width && height == Height) return;
        UnloadTargets();
        Width = width;
        Height = height;
    }

    /// <summary>
    /// The most of the preset's width and height the scene is drawn at for the full-screen RESOLUTION (rulings, "Other
    /// shapes of screen, and the resolution"): 1 at NATIVE, and the smaller with <see cref="ResolutionStep"/> wins.
    /// </summary>
    public float ResolutionCap { get; set; } = 1f;

    /// <summary>The share of the target the scene is drawn into: dynamic resolution's step or the resolution's cap, whichever is smaller.</summary>
    private float Share => MathF.Min(ResolutionStep, ResolutionCap);

    internal FieldShaders Shaders { get; } = new();
    internal ShadowMap Shadows { get; } = new();
    internal RenderTexture2D Target { get; private set; }
    internal Material Toon { get; private set; }
    internal Material Outline { get; private set; }
    internal Material Depth { get; private set; }

    /// <summary>Skinned characters (<see cref="SkinnedModel"/>): lit, outline and shadow-map depth.</summary>
    internal Material ToonSkinned { get; private set; }
    internal Material OutlineSkinned { get; private set; }
    internal Material DepthSkinned { get; private set; }

    /// <summary>What the current graphics preset turns on.</summary>
    public QualityProfile Quality { get; private set; } = QualityProfile.For(GraphicsQuality.High);

    // The scene at half resolution, which the blurred copy (depth of field) and the glow (bloom) are both made
    // from; their ping-pong pairs; the depth buffer at half resolution, and quarter-resolution ambient occlusion
    // made from that
    private RenderTexture2D half, blurA, blurB, bloomA, bloomB, depthHalf, aoA, aoB;

    // The scene with its edges smoothed, at the scene's own size: what the composite enlarges when the scene is drawn
    // smaller than the picture; made the first time it is
    private RenderTexture2D smooth;

    /// <summary>
    /// What stands by the water, mirrored about its plane (plan 09 · L10): 1920×1080 with a depth buffer of its own,
    /// read once per field texel by the water program. Made only on a preset that reflects (<see cref="QualityProfile.Reflections"/>).
    /// </summary>
    internal RenderTexture2D Mirror { get; private set; }

    /// <summary>The mirror's size: <see cref="Reflections.TargetHeight"/> tall in the canvas's shape (1920×1080 on 16:9).</summary>
    internal int MirrorWidth => (int)((long)Reflections.TargetHeight * Width / Height);

    /// <inheritdoc cref="MirrorWidth"/>
    internal int MirrorHeight => Reflections.TargetHeight;

    /// <summary>Whether <see cref="Mirror"/> is there: the preset reflects and the targets are loaded.</summary>
    internal bool HasMirror => targetsLoaded && Quality.Reflections && Mirror.Id != 0;
    private PostSettings post;
    private DepthRange depthRange = new(1f, 100f, 30f, 16f / 9f);
    private GraphicsQuality? pendingQuality;
    private bool targetsLoaded;

    /// <summary>The width of the window the screen is shown in, in pixels: what decides whether edges need smoothing.</summary>
    public int OutputWidth { get; set; } = 1920;

    /// <summary>
    /// Whether the composite must smooth edges itself (FXAA). A window that shows the scene at three quarters
    /// of its size or less already smooths it by scaling it down, and FXAA would cost half a millisecond for
    /// nothing: the 4K scene of the high preset needs it only in a window wider than 2880, the medium preset's
    /// only in one wider than 2160, the low preset's in all but the smallest.
    /// </summary>
    public static bool NeedsFxaa(QualityProfile quality, int sceneWidth, int windowWidth) =>
        quality.Fxaa && sceneWidth * 3 < windowWidth * 4;

    /// <summary>
    /// The share of the preset's width and height the scene is drawn at (plan 16 · T23, dynamic resolution): one of
    /// <see cref="ResolutionScale.Steps"/>, 1 unless dynamic resolution or the harness's <c>SHOTS_SCALE</c> says
    /// otherwise. The target stays the preset's; the scene is drawn into its top-left part (<see cref="BeginScene"/>),
    /// and the post passes read that part. At 1 nothing is done that wasn't done before.
    /// </summary>
    public float ResolutionStep { get; set; } = 1f;

    /// <summary>The part of the scene target the scene is drawn into, in pixels: the whole target at a step of 1.</summary>
    public int PartWidth => Share >= 1f ? Target.Texture.Width : Math.Max(1, (int)(Target.Texture.Width * Share));

    /// <inheritdoc cref="PartWidth"/>
    public int PartHeight => Share >= 1f ? Target.Texture.Height : Math.Max(1, (int)(Target.Texture.Height * Share));

    /// <summary>The part's share of the target, across and down: what the post passes scale their reading by.</summary>
    private Vector2 Part => new((float)PartWidth / Target.Texture.Width, (float)PartHeight / Target.Texture.Height);

    /// <summary>
    /// Opens the scene target for the scene's pass, as <c>BeginTextureMode(Target)</c> does, drawing into the part
    /// of it the step allows (plan 16 · T23): the viewport and the 2D projection are the part's, so a 3D camera and a
    /// sky painted at <see cref="PartWidth"/> × <see cref="PartHeight"/> fill it. Closed with <c>EndTextureMode</c>.
    /// </summary>
    internal void BeginScene()
    {
        Raylib.BeginTextureMode(Target);
        if (Share >= 1f) return;
        Rlgl.Viewport(0, 0, PartWidth, PartHeight);
        Rlgl.MatrixMode(MatrixMode.Projection);
        Rlgl.LoadIdentity();
        Rlgl.Ortho(0, PartWidth, PartHeight, 0, 0, 1);
        Rlgl.MatrixMode(MatrixMode.ModelView);
        Rlgl.LoadIdentity();
    }

    public bool Loaded { get; private set; }

    public RenderContext(int width, int height)
    {
        Width = width;
        Height = height;
    }

    /// <summary>Requests a preset; it takes effect before the next frame is rendered.</summary>
    public void SetQuality(GraphicsQuality quality) => pendingQuality = quality;

    public void EnsureLoaded()
    {
        if (pendingQuality.HasValue)
        {
            var profile = QualityProfile.For(pendingQuality.Value);
            pendingQuality = null;
            if (profile != Quality)
            {
                // Only the targets depend on the preset; shaders stay, since cached materials refer to them
                UnloadTargets();
                Quality = profile;
            }
        }
        if (!Loaded)
        {
            Shaders.Load();
            Toon = MaterialFor(Shaders.Character, SceneTextures.White);
            Outline = MaterialFor(Shaders.Outline, SceneTextures.White);
            Depth = MaterialFor(Shaders.Depth, SceneTextures.White);
            ToonSkinned = MaterialFor(Shaders.CharacterSkinned, SceneTextures.White);
            OutlineSkinned = MaterialFor(Shaders.OutlineSkinned, SceneTextures.White);
            DepthSkinned = MaterialFor(Shaders.DepthSkinned, SceneTextures.White);
            Loaded = true;
        }
        if (targetsLoaded) return;

        Target = LoadSceneTarget((int)(Width * Quality.SceneScale), (int)(Height * Quality.SceneScale));
        half = HalfTarget();
        depthHalf = LoadDepthCopy(Width / 2, Height / 2);
        blurA = HalfTarget();
        blurB = HalfTarget();
        bloomA = HalfTarget();
        bloomB = HalfTarget();
        aoA = HalfTarget(4);
        aoB = HalfTarget(4);
        if (Quality.Reflections)
        {
            // Read in whole texels of the field, so it is never filtered
            // (The canvas's shape at 1080 tall: 1920×1080 on a 16:9 picture)
            var mirror = Gpu.Target(MirrorWidth, MirrorHeight, "post");
            Raylib.SetTextureFilter(mirror.Texture, TextureFilter.Point);
            Raylib.SetTextureWrap(mirror.Texture, TextureWrap.Clamp);
            Mirror = mirror;
        }
        Shadows.Load(Quality.ShadowMapSize);
        Shaders.SetShadowQuality(Quality.ShadowTaps, 1.8f);
        targetsLoaded = true;
    }

    /// <summary>A colour target whose depth is a texture (raylib's own render textures keep depth in a renderbuffer).</summary>
    private static unsafe RenderTexture2D LoadSceneTarget(int width, int height)
    {
        var rt = new RenderTexture2D { Id = Gpu.Framebuffer("post") };
        Rlgl.EnableFramebuffer(rt.Id);
        rt.Texture = new Texture2D
        {
            Id = Gpu.RawTexture(width, height, PixelFormat.UncompressedR8G8B8A8, "post"),
            Width = width,
            Height = height,
            Format = PixelFormat.UncompressedR8G8B8A8,
            Mipmaps = 1
        };
        rt.Depth = new Texture2D
        {
            Id = Gpu.DepthTexture(width, height, "post"),
            Width = width,
            Height = height,
            Format = (PixelFormat)19,
            Mipmaps = 1
        };
        Rlgl.FramebufferAttach(rt.Id, rt.Texture.Id, FramebufferAttachType.ColorChannel0, FramebufferAttachTextureType.Texture2D, 0);
        Rlgl.FramebufferAttach(rt.Id, rt.Depth.Id, FramebufferAttachType.Depth, FramebufferAttachTextureType.Texture2D, 0);
        Rlgl.FramebufferComplete(rt.Id);
        Rlgl.DisableFramebuffer();
        Raylib.SetTextureFilter(rt.Texture, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(rt.Texture, TextureWrap.Clamp);
        return rt;
    }

    /// <summary>A colour target with no depth of its own, read filtered.</summary>
    private static unsafe RenderTexture2D LoadColour(int width, int height)
    {
        var rt = new RenderTexture2D { Id = Gpu.Framebuffer("post") };
        Rlgl.EnableFramebuffer(rt.Id);
        rt.Texture = new Texture2D
        {
            Id = Gpu.RawTexture(width, height, PixelFormat.UncompressedR8G8B8A8, "post"),
            Width = width,
            Height = height,
            Format = PixelFormat.UncompressedR8G8B8A8,
            Mipmaps = 1
        };
        Rlgl.FramebufferAttach(rt.Id, rt.Texture.Id, FramebufferAttachType.ColorChannel0, FramebufferAttachTextureType.Texture2D, 0);
        Rlgl.FramebufferComplete(rt.Id);
        Rlgl.DisableFramebuffer();
        Raylib.SetTextureFilter(rt.Texture, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(rt.Texture, TextureWrap.Clamp);
        return rt;
    }

    /// <summary>
    /// A target of one 32-bit float to a pixel, without a depth buffer of its own: the scene's depth is copied
    /// into it small, because the occlusion pass reads depth at scattered places and the 4K buffer is slow to read so.
    /// </summary>
    private static unsafe RenderTexture2D LoadDepthCopy(int width, int height)
    {
        var rt = new RenderTexture2D { Id = Gpu.Framebuffer("post") };
        Rlgl.EnableFramebuffer(rt.Id);
        rt.Texture = new Texture2D
        {
            Id = Gpu.RawTexture(width, height, PixelFormat.UncompressedR32, "post"),
            Width = width,
            Height = height,
            Format = PixelFormat.UncompressedR32,
            Mipmaps = 1
        };
        Rlgl.FramebufferAttach(rt.Id, rt.Texture.Id, FramebufferAttachType.ColorChannel0, FramebufferAttachTextureType.Texture2D, 0);
        Rlgl.FramebufferComplete(rt.Id);
        Rlgl.DisableFramebuffer();
        Raylib.SetTextureFilter(rt.Texture, TextureFilter.Point);
        Raylib.SetTextureWrap(rt.Texture, TextureWrap.Clamp);
        return rt;
    }

    /// <summary>A filtered target a fraction of the virtual screen (half for blur and bloom, a quarter for occlusion).</summary>
    private RenderTexture2D HalfTarget(int divisor = 2)
    {
        var rt = Gpu.Target(Width / divisor, Height / divisor, "post");
        Raylib.SetTextureFilter(rt.Texture, TextureFilter.Bilinear);
        Raylib.SetTextureWrap(rt.Texture, TextureWrap.Clamp);
        return rt;
    }

    internal static Material MaterialFor(Shader shader, Texture2D texture)
    {
        var material = Raylib.LoadMaterialDefault();
        material.Shader = shader;
        Raylib.SetMaterialTexture(ref material, MaterialMapIndex.Albedo, texture);
        return material;
    }

    /// <summary>Binds the shadow map for sampling by the scene shaders.</summary>

    internal void BindShadowMap()
    {
        Rlgl.ActiveTextureSlot(FieldShaders.ShadowMapSlot);
        Rlgl.EnableTexture(Shadows.DepthTextureId);
        Rlgl.ActiveTextureSlot(0);
    }

    internal void UnbindShadowMap()
    {
        Rlgl.ActiveTextureSlot(FieldShaders.ShadowMapSlot);
        Rlgl.DisableTexture();
        Rlgl.ActiveTextureSlot(0);
    }

    /// <summary>
    /// Chooses the grading for the next composite and renders what it needs from the scene target: the blurred
    /// and glowing copies, and ambient occlusion from the depth buffer (<paramref name="depth"/> describes the
    /// camera that drew it). Call after the scene is rendered, outside any other texture mode.
    /// </summary>
    internal void PreparePost(PostSettings settings, DepthRange depth, float aoRadius = 0.6f)
    {
        post = settings;
        depthRange = depth;

        // Off under the options' REDUCE MOTION too (plan 12 · Q9)
        if (!Quality.DepthOfField || Core.Accessibility.ReduceMotion) post = post with { Dof = 0f };
        if (!Quality.AmbientOcclusion) post = post with { AoStrength = 0f };
        if (!targetsLoaded) return;

        // Smoothed at its own size, where its texels are, before the composite enlarges it (smoothing the enlarged
        // picture instead only spread the blur)
        smoothReady = false;
        if (Enlarged && NeedsFxaa(Quality, PartWidth, OutputWidth))
        {
            if (smooth.Id == 0) smooth = LoadColour(Target.Texture.Width, Target.Texture.Height);
            Pass(Target.Texture, smooth, Shaders.Smooth, () => Shaders.SetSmooth(Texel(Target.Texture)), PartWidth, PartHeight, partOnly: true);
            smoothReady = true;
        }

        // The 4K picture is read once, into its half-size copy; the wide blur and the glow both start from that
        // (the glow keeps only what is bright as it takes its first step)
        if (post.Dof > 0f || post.BloomStrength > 0f)
            Pass(Target.Texture, half, Shaders.Down, () => Shaders.SetDown(Texel(Target.Texture)), PartWidth, PartHeight);
        if (post.Dof > 0f) BlurChain(half.Texture, blurA, blurB, 1.5f, rounds: 2, threshold: 1f);
        FrameProfiler.Lap(FrameSection.Blur);
        if (post.BloomStrength > 0f) BlurChain(half.Texture, bloomA, bloomB, 1.2f, rounds: 2, post.BloomThreshold);
        FrameProfiler.Lap(FrameSection.Bloom);
        if (post.AoStrength > 0f)
        {
            Pass(Target.Depth, depthHalf, Shaders.DepthCopy, () => { }, PartWidth, PartHeight);
            // (The pass steps three of its texels to either side to find the surface's slope: one texel of the copy)
            Pass(depthHalf.Texture, aoA, Shaders.Ssao, () => Shaders.SetSsao(Texel(depthHalf.Texture) / 3f, depth, aoRadius));
            BlurChain(aoA.Texture, aoA, aoB, 0.6f, rounds: 1, threshold: 1f);
        }
        FrameProfiler.Lap(FrameSection.Occlusion);
    }

    private bool smoothReady;

    /// <summary>Whether the scene is drawn smaller than the 4K picture it is composited to.</summary>
    private bool Enlarged => PartWidth * 20 < Width * 2 * 19;

    private static Vector2 Texel(Texture2D t) => new(1f / t.Width, 1f / t.Height);

    /// <summary>
    /// Rounds of separable blur of <paramref name="source"/>, each twice as wide as the last, ending in
    /// <paramref name="a"/>. The first step keeps only what is brighter than <paramref name="threshold"/>
    /// (1 keeps everything).
    /// </summary>
    private void BlurChain(Texture2D source, RenderTexture2D a, RenderTexture2D b, float radius, int rounds, float threshold)
    {
        var texel = Texel(a.Texture);
        float r = radius;
        for (int i = 0; i < rounds; i++, r *= 2.2f)
        {
            float rr = r;
            bool first = i == 0;
            Pass(first ? source : a.Texture, b, Shaders.Blur, () => Shaders.SetBlur(new Vector2(texel.X * rr, 0), first ? threshold : 1f));
            Pass(b.Texture, a, Shaders.Blur, () => Shaders.SetBlur(new Vector2(0, texel.Y * rr), 1f));
        }
    }

    /// <summary>
    /// Draws <paramref name="source"/> over all of <paramref name="destination"/> through a shader, keeping its
    /// orientation. Nothing is cleared first: every pixel is written.
    /// </summary>
    /// <param name="width">How much of the source is read across, in pixels (all of it unless given): the scene's part (plan 16 · T23).</param>
    /// <param name="height">How much of the source is read down, the same way.</param>
    private static void Pass(Texture2D source, RenderTexture2D destination, Shader shader, System.Action setUniforms, int width = 0, int height = 0, bool partOnly = false)
    {
        setUniforms();
        Raylib.BeginTextureMode(destination);
        Raylib.BeginShaderMode(shader);
        Raylib.DrawTexturePro(source, new Rectangle(0, 0, width > 0 ? width : source.Width, -(height > 0 ? height : source.Height)),
            partOnly ? new Rectangle(0, destination.Texture.Height - height, width, height) : new Rectangle(0, 0, destination.Texture.Width, destination.Texture.Height), Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
        Raylib.EndTextureMode();
    }

    /// <summary>Draws the scene target into the current target with the post effects and colour grading.</summary>
    public void Composite(Rectangle destination, SceneRipple ripple = default)
    {
        if (!targetsLoaded) return;
        // At a step of dynamic resolution the scene is the target's top-left part: FXAA is asked by the part's width,
        // the outlines are as many of its texels narrower, and the shader reads the part (plan 16 · T23)
        bool fxaa = NeedsFxaa(Quality, PartWidth, OutputWidth);
        // A scene smaller than the picture is enlarged by a sharp curve, from its smoothed copy where it has one
        bool enlarged = Enlarged, smoothed = enlarged && smooth.Id != 0 && smoothReady;
        var part = Part;
        Shaders.SetPost(Texel(Target.Texture), post, depthRange, fxaa && !smoothed, Quality.SceneScale * part.X, ripple, part, enlarged ? 1f : 0f);
        Raylib.BeginShaderMode(Shaders.Post);
        Shaders.BindPostTextures(blurA.Texture, bloomA.Texture, aoA.Texture, Target.Depth);
        var src = new Rectangle(0, 0, PartWidth, -PartHeight);
        Raylib.DrawTexturePro(smoothed ? smooth.Texture : Target.Texture, src, destination, Vector2.Zero, 0f, Color.White);
        Raylib.EndShaderMode();
        FrameProfiler.Lap(FrameSection.Composite);
    }

    // ------------------------------------------------------------------ the split's halves (plan 45 · BC3)

    /// <summary>The largest a half of a split is drawn: 1920×1080, or the scene's own size where that is smaller.</summary>
    public const int SplitMostWidth = 1920, SplitMostHeight = 1080;

    private RenderTexture2D splitFoe, splitOwn;

    /// <summary>Whether the split's two targets are made: only while a split is on screen (<see cref="EnsureSplit"/>, <see cref="FreeSplit"/>).</summary>
    internal bool HasSplit => splitFoe.Id != 0;

    /// <summary>The target of a split's half: the foe's or the player's.</summary>
    internal RenderTexture2D SplitTarget(bool foe) => foe ? splitFoe : splitOwn;

    /// <summary>A half's target's part (dynamic resolution's step, as the scene's): pixels across and down.</summary>
    internal int SplitPartWidth => !HasSplit ? 0 : Share >= 1f ? splitFoe.Texture.Width : Math.Max(1, (int)(splitFoe.Texture.Width * Share));

    /// <inheritdoc cref="SplitPartWidth"/>
    internal int SplitPartHeight => !HasSplit ? 0 : Share >= 1f ? splitFoe.Texture.Height : Math.Max(1, (int)(splitFoe.Texture.Height * Share));

    /// <summary>
    /// Makes the split's two targets, each the scene target's shape at most 1920×1080, with a depth texture as the
    /// scene's has, and smaller still where the two halves' boxes would draw more pixels than the scene target holds
    /// (plan 45 · BC3, decision 4: the low preset's 1080p scene), by <see cref="SplitSize"/>.
    /// </summary>
    internal void EnsureSplit()
    {
        if (HasSplit || !targetsLoaded) return;
        var (w, h) = SplitSize(Target.Texture.Width, Target.Texture.Height);
        splitFoe = LoadSceneTarget(w, h);
        splitOwn = LoadSceneTarget(w, h);
    }

    /// <summary>
    /// The size of a split's half's target for a scene target of this size: 1920×1080 at most, and no larger than lets
    /// the two halves' boxes (each <see cref="SplitBand.BoxShare"/> of its picture, held whole) draw more pixels than
    /// the scene target holds. GPU-free.
    /// </summary>
    public static (int Width, int Height) SplitSize(int sceneWidth, int sceneHeight)
    {
        float w = Math.Min(SplitMostWidth, sceneWidth), h = Math.Min(SplitMostHeight, sceneHeight);
        float most = (float)sceneWidth * sceneHeight / (2f * SplitBand.BoxShare);
        if (w * h > most)
        {
            float g = MathF.Sqrt(most / (w * h));
            w *= g;
            h *= g;
        }
        return (Math.Max(1, (int)w), Math.Max(1, (int)h));
    }

    /// <summary>Lets the split's targets go once no split is on screen.</summary>
    internal void FreeSplit()
    {
        if (!HasSplit) return;
        foreach (var rt in new[] { splitFoe, splitOwn })
        {
            Gpu.UnloadFramebuffer(rt.Id);
            Gpu.UnloadRawTexture(rt.Texture.Id);
            Gpu.UnloadRawTexture(rt.Depth.Id);
        }
        splitFoe = splitOwn = default;
    }

    /// <summary>
    /// Opens a half's target for its view, drawing into its part (as <see cref="BeginScene"/>) and only into
    /// <paramref name="box"/> of it (layout units of the 1920×1080 picture): a scissor, so a half draws only what is
    /// seen of it. Closed with <see cref="EndSplitHalf"/>.
    /// </summary>
    internal void BeginSplitHalf(bool foe, Rectangle box)
    {
        int pw = SplitPartWidth, ph = SplitPartHeight;
        Raylib.BeginTextureMode(SplitTarget(foe));
        Rlgl.Viewport(0, 0, pw, ph);
        Rlgl.MatrixMode(MatrixMode.Projection);
        Rlgl.LoadIdentity();
        Rlgl.Ortho(0, pw, ph, 0, 0, 1);
        Rlgl.MatrixMode(MatrixMode.ModelView);
        Rlgl.LoadIdentity();
        var px = SplitPixels(box);
        // The target's rows go up from its bottom, where the part's lowest row is
        Rlgl.EnableScissorTest();
        Rlgl.Scissor((int)px.X, ph - (int)(px.Y + px.Height), (int)px.Width, (int)px.Height);
    }

    /// <summary>A box of the picture (layout units) in a half's part's pixels, rounded out to whole pixels.</summary>
    internal Rectangle SplitPixels(Rectangle box)
    {
        float sx = SplitPartWidth / SplitBand.Width, sy = SplitPartHeight / SplitBand.Height;
        float x0 = MathF.Floor(box.X * sx), y0 = MathF.Floor(box.Y * sy);
        float x1 = MathF.Ceiling((box.X + box.Width) * sx), y1 = MathF.Ceiling((box.Y + box.Height) * sy);
        return new Rectangle(x0, y0, x1 - x0, y1 - y0);
    }

    /// <summary>Closes a half's target.</summary>
    internal void EndSplitHalf()
    {
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableScissorTest();
        Raylib.EndTextureMode();
    }

    /// <summary>
    /// The grading for halves drawn while the scene's own passes are not (a split whole on screen): what
    /// <see cref="PreparePost"/> would choose, with nothing rendered.
    /// </summary>
    internal void KeepPost(PostSettings settings, DepthRange depth)
    {
        post = settings;
        depthRange = depth;
        if (!Quality.DepthOfField || Core.Accessibility.ReduceMotion) post = post with { Dof = 0f };
        if (!Quality.AmbientOcclusion) post = post with { AoStrength = 0f };
    }

    /// <summary>
    /// Draws a half of a split into the current target over <paramref name="polygon"/> (layout units of
    /// <paramref name="destination"/>, a convex polygon) through the composite's own grading: its tilt, outlines, tints,
    /// saturation, contrast and vignette, as the scene has them. The scene's blur, glow and occlusion, made from the
    /// scene target, are not laid on a half.
    /// </summary>
    internal void CompositeHalf(bool foe, IReadOnlyList<Vector2> polygon, Rectangle destination)
    {
        if (!targetsLoaded || !HasSplit || polygon.Count < 3) return;
        var rt = SplitTarget(foe);
        int pw = SplitPartWidth, ph = SplitPartHeight;
        var part = new Vector2((float)pw / rt.Texture.Width, (float)ph / rt.Texture.Height);
        bool fxaa = NeedsFxaa(Quality, pw, OutputWidth);
        var half = post with { Dof = 0f, AoStrength = 0f, BloomStrength = 0f };
        Shaders.SetPost(Texel(rt.Texture), half, depthRange, fxaa, (float)rt.Texture.Width / Width * part.X, default, part);
        Rlgl.DisableBackfaceCulling();
        Raylib.BeginShaderMode(Shaders.Post);
        Shaders.BindPostTextures(blurA.Texture, bloomA.Texture, aoA.Texture, rt.Depth);
        Rlgl.SetTexture(rt.Texture.Id);
        Rlgl.Begin(DrawMode.Triangles);
        Rlgl.Color4ub(255, 255, 255, 255);
        void Corner(Vector2 p)
        {
            float u = (p.X - destination.X) / destination.Width, v = (p.Y - destination.Y) / destination.Height;
            // The target's rows go up from its bottom: the picture's top is the part's top row
            Rlgl.TexCoord2f(u * part.X, (1f - v) * part.Y);
            Rlgl.Vertex2f(p.X, p.Y);
        }
        for (int i = 1; i + 1 < polygon.Count; i++)
        {
            Corner(polygon[0]);
            Corner(polygon[i]);
            Corner(polygon[i + 1]);
        }
        Rlgl.End();
        Rlgl.SetTexture(0);
        Raylib.EndShaderMode();
        Rlgl.EnableBackfaceCulling();
    }

    private void UnloadTargets()
    {
        if (!targetsLoaded) return;
        FreeSplit();
        Gpu.UnloadFramebuffer(Target.Id);
        Gpu.UnloadRawTexture(Target.Texture.Id);
        Gpu.UnloadRawTexture(Target.Depth.Id);
        Gpu.UnloadFramebuffer(depthHalf.Id);
        Gpu.UnloadRawTexture(depthHalf.Texture.Id);
        foreach (var rt in new[] { half, blurA, blurB, bloomA, bloomB, aoA, aoB }) Gpu.Unload(rt);
        if (smooth.Id != 0)
        {
            Gpu.UnloadFramebuffer(smooth.Id);
            Gpu.UnloadRawTexture(smooth.Texture.Id);
            smooth = default;
        }
        if (Mirror.Id != 0) Gpu.Unload(Mirror);
        Mirror = default;
        Shadows.Unload();
        targetsLoaded = false;
    }

    public void Unload()
    {
        UnloadTargets();
        if (!Loaded) return;
        Shaders.Unload();
        Loaded = false;
    }
}
