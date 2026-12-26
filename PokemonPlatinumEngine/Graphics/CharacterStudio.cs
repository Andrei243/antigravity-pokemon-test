using System;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Look-dev: renders a character's 3D model on its own, large and under a studio light, as battles show it
/// (smooth face, outline, materials). The harness uses it for turntables. Call outside any texture mode.
/// </summary>
internal static class CharacterStudio
{
    private static readonly SceneLighting Light = new(Vector3.Normalize(new Vector3(-0.5f, 0.8f, 0.55f)),
        new Vector3(0.52f, 0.48f, 0.4f), new Vector3(0.56f, 0.6f, 0.72f), new Vector3(0.48f, 0.47f, 0.42f));

    /// <summary>
    /// Renders a character into <paramref name="target"/> over nothing (the interface lays it over its own
    /// backdrop): the whole figure, <paramref name="viewHeight"/> model units tall round
    /// <paramref name="lookY"/> (both times the character's scale). Call outside any other texture mode.
    /// </summary>
    public static void Render(RenderContext context, string npcType, RenderTexture2D target, CharacterPose pose, float yaw = 0f,
        float viewHeight = 1.9f, float lookY = 0.8f, (Color Color, float Amount)? flash = null, bool worldUnits = false)
    {
        context.EnsureLoaded();
        var rig = CharacterModels.Get(npcType, context.Shaders);
        var shaders = context.Shaders;
        // In world units (plan 30, the crossing between kits): two bodies of different kits framed alike, so their heights compare
        float scale = worldUnits ? 1f : rig.Scale;
        var look = new Vector3(0, lookY * scale, 0);
        float pitch = 8f * MathF.PI / 180f;
        var camera = new Camera3D(look + new Vector3(0, MathF.Sin(pitch), MathF.Cos(pitch)) * 6f, look, Vector3.UnitY, viewHeight * scale, CameraProjection.Orthographic);

        Raylib.BeginTextureMode(target);
        Raylib.ClearBackground(new Color(0, 0, 0, 0));
        Rlgl.SetClipPlanes(0.5, 30.0);
        Raylib.BeginMode3D(camera);
        shaders.SetLighting(Matrix4x4.Identity, Light, camera.Position, 1f);
        shaders.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.3f);
        shaders.SetStudio();
        // A body gone white for a change (plan 30: the crossing between kits), by the characters' own flash
        if (flash is { } f) shaders.SetFlash(f.Color, f.Amount);
        Rlgl.DisableBackfaceCulling();
        var root = Matrix4x4.CreateRotationY(yaw);
        CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Color);
        if (flash != null) shaders.SetFlash(default, 0f);
        CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Outline);
        Rlgl.EnableBackfaceCulling();
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        Rlgl.SetClipPlanes(0.01, 1000.0);
    }

    /// <summary>
    /// How a whole figure is framed for the Trainer Card's design and the photo studio (plan 43; plan 30, the gate's owed):
    /// a chibi rig in the 1.9 model units round 0.78 it always was; a grown rig by its own height (its crown and a hat's
    /// room over it), so a child and an adult of the grown kit fill the picture alike. In model units before the rig's scale.
    /// </summary>
    public static (float ViewHeight, float LookY) FigureOf(CharacterRig rig)
    {
        if (rig.Style.Kit != Data.CharacterKit.Grown) return (1.9f, 0.78f);
        float tall = CharacterModels.GrownFrameOf(rig.Style.Build, rig.Style.CurvedFigure()).Crown + 0.12f;
        return (tall * 1.12f, tall * 0.48f);
    }

    /// <summary>
    /// A person whole, in the grown kit wherever their look is a person's (the introduction, the Hall of Fame: style
    /// guide, "Grown characters", "On a stage"), framed as <see cref="FigureOf"/> says.
    /// </summary>
    public static void RenderFigure(RenderContext context, string npcType, RenderTexture2D target, CharacterPose pose, float yaw = 0f)
    {
        context.EnsureLoaded();
        string look = CharacterModels.KindOf(npcType) == RigKind.Humanoid ? CharacterStyle.InKit(npcType, Data.CharacterKit.Grown) : npcType;
        var (view, middle) = FigureOf(CharacterModels.Get(look, context.Shaders));
        Render(context, look, target, pose, yaw, view, middle);
    }

    /// <summary>How much of a figure a bust shows, in model units, and how far over the point between the eyes its middle lies.</summary>
    public const float BustHeight = 0.84f, BustLift = 0.04f;

    /// <summary>
    /// A grown bust (plan 30 · FM6; style guide, "Scale in a grown region"): how many of the head's half heights it shows
    /// (a head and shoulders: a crown's room over the hair, the head, the neck and the shoulders to the chest), and how far
    /// under the eyes its middle lies, in the same.
    /// </summary>
    public const float GrownBustHalfHeads = 5.4f, GrownBustDrop = 0.6f;

    /// <summary>
    /// Where a bust's middle stands and how tall it is, in model units before the rig's scale (plan 30 · FM6): a chibi
    /// rig's as it always was (<see cref="BustHeight"/> round the eyes lifted by <see cref="BustLift"/>); a grown rig's by
    /// its own head (<see cref="GrownBustHalfHeads"/> of its half height, the middle <see cref="GrownBustDrop"/> of it
    /// under the eyes), so a grown portrait shows a head and shoulders, not a chest. GPU-free.
    /// </summary>
    public static (float Middle, float Height) BustOf(Data.CharacterKit kit, BodyBuild build, bool curved, float eyes)
    {
        if (kit != Data.CharacterKit.Grown) return (eyes + BustLift, BustHeight);
        float headR = CharacterModels.GrownFrameOf(build, curved).HeadR;
        return (eyes - GrownBustDrop * headR, GrownBustHalfHeads * headR);
    }

    // A bust is lit from the front more than from above: this close, the studio's high light leaves the neck and the
    // jaw in a band of shade that reads as a beard
    private static readonly SceneLighting BustLight = Light with { SunDirection = Vector3.Normalize(new Vector3(-0.3f, 0.3f, 0.9f)) };

    /// <summary>
    /// Renders a bust of a rig that is ready into <paramref name="target"/> over nothing (plan 09 · L15, a band's
    /// portrait): from the chest to over the hair or the hat, framed by where the face is, so a child and an adult,
    /// a short person and a tall one fill their pictures alike. It takes the rig itself and never waits for one:
    /// whoever calls asked <see cref="CharacterModels.TryGet"/>. Call outside any other texture mode.
    /// </summary>
    public static void RenderBust(RenderContext context, CharacterRig rig, RenderTexture2D target, CharacterPose pose, float yaw = 0f, float headroom = 0f)
    {
        context.EnsureLoaded();
        var shaders = context.Shaders;
        var (middle, height) = BustOf(rig.Style.Kit, rig.Style.Build, rig.Style.CurvedFigure(), rig.Face.Anchor.Y);
        // Room over the head where a caller asks for it (plan 43 · LF7's leftover: a chibi caller's hat), the chest kept where it was
        if (headroom > 0f) { height += headroom; middle += headroom / 2f; }
        var look = new Vector3(0, middle * rig.Scale, 0);
        float pitch = 4f * MathF.PI / 180f;
        var camera = new Camera3D(look + new Vector3(0, MathF.Sin(pitch), MathF.Cos(pitch)) * 6f, look, Vector3.UnitY, height * rig.Scale, CameraProjection.Orthographic);

        Raylib.BeginTextureMode(target);
        Raylib.ClearBackground(new Color(0, 0, 0, 0));
        Rlgl.SetClipPlanes(0.5, 30.0);
        Raylib.BeginMode3D(camera);
        shaders.SetLighting(Matrix4x4.Identity, BustLight, camera.Position, 1f);
        shaders.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.3f);
        shaders.SetStudio();
        Rlgl.DisableBackfaceCulling();
        var root = Matrix4x4.CreateRotationY(yaw);
        CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Color);
        CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Outline);
        Rlgl.EnableBackfaceCulling();
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        Rlgl.SetClipPlanes(0.01, 1000.0);
    }

    /// <summary>
    /// Renders a Poké Ball into <paramref name="target"/> over nothing, as battles show one: its button turned
    /// to the eye by <paramref name="yaw"/>, its lid <paramref name="open"/> from 0 (shut) to 1. Call outside
    /// any other texture mode.
    /// </summary>
    public static void RenderBall(RenderContext context, RenderTexture2D target, string ball, float open, float yaw)
    {
        context.EnsureLoaded();
        var shaders = context.Shaders;
        var model = BattleBall.Get(ball);
        var look = Vector3.Zero;
        float pitch = 14f * MathF.PI / 180f;
        var camera = new Camera3D(look + new Vector3(0, MathF.Sin(pitch), MathF.Cos(pitch)) * 6f, look, Vector3.UnitY, 1f, CameraProjection.Orthographic);

        Raylib.BeginTextureMode(target);
        Raylib.ClearBackground(new Color(0, 0, 0, 0));
        Rlgl.SetClipPlanes(0.5, 30.0);
        Raylib.BeginMode3D(camera);
        shaders.SetLighting(Matrix4x4.Identity, Light, camera.Position, 1f);
        shaders.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.3f);
        shaders.SetStudio();
        Rlgl.DisableBackfaceCulling();
        // Half the picture across, so the lid has room to swing back
        var world = BattleBall.Place(new Vector3(0, -0.1f, 0), 0.5f, yaw);
        BattleBall.Draw(context, model, world, open, CharacterPass.Color);
        BattleBall.Draw(context, model, world, open, CharacterPass.Outline);
        Rlgl.EnableBackfaceCulling();
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        Rlgl.SetClipPlanes(0.01, 1000.0);
    }

    /// <summary>
    /// One view per yaw, side by side, each <paramref name="w"/> × <paramref name="h"/> pixels, framing
    /// <paramref name="viewHeight"/> model units round <paramref name="lookY"/> (both times the character's scale).
    /// </summary>
    public static Image Turntable(RenderContext context, string npcType, float[] yaws, int w, int h, CharacterPose pose, float viewHeight = 1.7f, float lookY = 0.7f)
    {
        context.EnsureLoaded();
        var rig = CharacterModels.Get(npcType, context.Shaders);
        var shaders = context.Shaders;
        var sheet = Raylib.GenImageColor(w * yaws.Length, h, new Color(206, 218, 232, 255));
        var target = Gpu.Target(w, h, "studio");

        for (int i = 0; i < yaws.Length; i++)
        {
            var look = new Vector3(0, lookY * rig.Scale, 0);
            float pitch = 12f * MathF.PI / 180f;
            var camera = new Camera3D(look + new Vector3(0, MathF.Sin(pitch), MathF.Cos(pitch)) * 6f, look, Vector3.UnitY, viewHeight * rig.Scale, CameraProjection.Orthographic);
            var root = Matrix4x4.CreateRotationY(yaws[i]);

            Raylib.BeginTextureMode(target);
            Raylib.ClearBackground(new Color(206, 218, 232, 255));
            Rlgl.SetClipPlanes(0.5, 30.0);
            Raylib.BeginMode3D(camera);
            shaders.SetLighting(Matrix4x4.Identity, Light, camera.Position, 1f);
            shaders.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.3f);
            shaders.SetStudio();
            Rlgl.DisableBackfaceCulling();
            CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Color);
            CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Outline);
            Raylib.EndMode3D();
            Raylib.EndTextureMode();

            var view = Raylib.LoadImageFromTexture(target.Texture);
            Raylib.ImageFlipVertical(ref view);
            Raylib.ImageDraw(ref sheet, view, new Rectangle(0, 0, w, h), new Rectangle(i * w, 0, w, h), Color.White);
            Raylib.UnloadImage(view);
        }
        Rlgl.SetClipPlanes(0.01, 1000.0);
        Gpu.Unload(target);
        return sheet;
    }
}
