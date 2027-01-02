using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Which strip of sprite frames a pose takes its frame from.</summary>
internal enum SpriteAnim { Idle, Walk, Run, Hop, Wave, Surprised, Nod, Cheer, Bow, Shrug, Point, Laugh, Sit, SitGround, Lie, Swim, Fish, Tug, Cycle, CycleLow, CycleHop, Glance, About }

/// <summary>One baked sprite frame: a character type, facing, strip, frame, its face, and the bicycle under a cyclist.</summary>
internal readonly record struct SpriteKey(CharacterRig Rig, int Facing, SpriteAnim Anim, int Frame, bool Blink, Expression Expression, bool Open = false, Overworld.BikeKind Bike = Overworld.BikeKind.Bicycle);

/// <summary>
/// HD-2D characters: each 3D rig is rendered once per facing and animation frame into a small pixel-art sprite (at
/// the field's texel density, with a pixel face stamped on and a one-pixel outline), then drawn in the field as an
/// upright billboard that is lit by the scene and casts a shadow. Frames: two breaths standing, eight each for
/// the walk and the run, three for a ledge hop and six for each emote (eight strips of them since plan 11 · C11);
/// blinking and expressions are their own
/// frames. A PNG in <c>overrides/sprites/&lt;TYPE&gt;/</c> next to the game replaces any baked frame
/// (<see cref="OverrideName"/>).
/// </summary>
internal static class CharacterSprites
{
    /// <summary>Sprite texels per world unit: the same density as the field's ground and building textures.</summary>
    public const int TexelsPerUnit = 32;

    public const int SpriteW = 40, SpriteH = 58;
    private const float FrameW = SpriteW / (float)TexelsPerUnit, FrameH = SpriteH / (float)TexelsPerUnit;

    // Seen a little from above, like hand-drawn overworld sprites
    internal const float ViewPitchDeg = 24f;

    public const int WalkFrames = 8, IdleFrames = 2, HopFrames = 3, EmoteFrames = 6, SwimFrames = 4, TugFrames = 3, CycleFrames = 8;

    /// <summary>A glance's turns of the head, to the right and to the left (radians): halfway there, and there. And the frames of what the hands do: each act half done and done.</summary>
    internal static readonly float[] GlanceTurns = { -0.46f, -0.22f, 0.22f, 0.46f };
    public static readonly int AboutFrames = 2 * (Enum.GetValues<IdleAct>().Length - 1);

    /// <summary>Seconds per idle breath (in and out), as in the idle clip.</summary>
    private const float BreathPeriod = 3.4f;

    public static string OverrideFolder { get; set; } = Path.Combine(AppContext.BaseDirectory, "overrides", "sprites");

    private sealed record Baked(Texture2D Texture, Material Color, Material Depth);

    private static readonly Dictionary<SpriteKey, Baked> Cache = new();
    private static RenderTexture2D target;
    private static Mesh quad, wallQuad;
    private static bool loaded;

    private static readonly SceneLighting StudioLight = new(Vector3.Normalize(new Vector3(-0.5f, 0.75f, 0.6f)),
        new Vector3(0.62f, 0.58f, 0.52f), new Vector3(0.6f, 0.62f, 0.7f), new Vector3(0.42f, 0.4f, 0.38f));

    private static void EnsureLoaded()
    {
        if (loaded) return;
        target = Gpu.Target(SpriteW, SpriteH, "characters");

        // Unit quad standing on the origin, facing +Z (toward the field camera)
        var b = new MeshBuilder();
        b.Quad(new(-0.5f, 0, 0), new(0.5f, 0, 0), new(0.5f, 1, 0), new(-0.5f, 1, 0), new(0, 1), new(1, 1), new(1, 0), new(0, 0),
            Color.White, Vector3.UnitZ);
        quad = b.Upload();

        // The same quad lit as a building's front wall is, for cards that are part of one (an open door)
        var w = new MeshBuilder();
        w.Quad(new(-0.5f, 0, 0), new(0.5f, 0, 0), new(0.5f, 1, 0), new(-0.5f, 1, 0), new(0, 1), new(1, 1), new(1, 0), new(0, 0),
            Color.White, KitBuilder.FrontNormal);
        wallQuad = w.Upload();
        loaded = true;
    }

    public static int FacingIndex(float yaw)
    {
        int i = (int)MathF.Round(yaw / (MathF.PI / 2f));
        return ((i % 4) + 4) % 4;
    }

    /// <summary>The frame a pose shows (shared by baking and drawing, so they always agree).</summary>
    public static SpriteKey KeyOf(CharacterRig rig, CharacterPose pose, float yaw)
    {
        int facing = FacingIndex(yaw);
        if (rig.Kind == RigKind.Rift)
            return new SpriteKey(rig, facing, SpriteAnim.Idle, (int)MathF.Floor(Fraction(pose.Time / 1.2f) * 6f), false, Expression.Neutral);
        if (rig.Kind != RigKind.Humanoid)
            return new SpriteKey(rig, facing, SpriteAnim.Idle, 0, false, Expression.Neutral);

        var expression = CharacterAnimation.ExpressionOf(pose);
        // On a bicycle: the crank's eighth, bent low or not, or a jump's third; no hop, stance's strip or gesture of someone on foot
        if (Cycles(pose))
        {
            var (strip, turn) = pose.Hop > 0f && pose.Hop < 1f
                ? (SpriteAnim.CycleHop, Math.Clamp((int)(pose.Hop * HopFrames), 0, HopFrames - 1))
                : (pose.Running ? SpriteAnim.CycleLow : SpriteAnim.Cycle, (int)MathF.Floor(Fraction(pose.Walk) * CycleFrames) % CycleFrames);
            return new SpriteKey(rig, facing, strip, turn, pose.Blink, expression, pose.MouthOpen, pose.Bike);
        }
        // A stance has its own two breaths, and nothing else shows over it (plan 11 · C7)
        if (pose.Stance != Overworld.Stance.Stand)
        {
            // A swim's four frames go round with its stroke and a tug's three with its pull (plan 11 · C8)
            int frame = pose.Stance switch
            {
                Overworld.Stance.Swim => (int)(Fraction(pose.Time / Overworld.Seats.StrokeSeconds) * SwimFrames) % SwimFrames,
                Overworld.Stance.Tug => (int)(Fraction(pose.Time / Overworld.Seats.TugSeconds) * TugFrames) % TugFrames,
                _ => MathF.Sin(pose.Time * MathF.Tau / BreathPeriod) > 0f ? 1 : 0
            };
            return new SpriteKey(rig, facing, StripOf(pose.Stance), frame, pose.Blink, expression, pose.MouthOpen);
        }
        if (pose.Hop > 0f && pose.Hop < 1f)
            return new SpriteKey(rig, facing, SpriteAnim.Hop, Math.Clamp((int)(pose.Hop * HopFrames), 0, HopFrames - 1), pose.Blink, expression, pose.MouthOpen);

        float duration = CharacterAnimation.Duration(pose.Emote);
        if (pose.Emote != Emote.None && pose.EmoteTime < duration)
        {
            int f = Math.Clamp((int)(pose.EmoteTime / duration * EmoteFrames), 0, EmoteFrames - 1);
            return new SpriteKey(rig, facing, StripOf(pose.Emote), f, pose.Blink, expression, pose.MouthOpen);
        }

        if (pose.WalkBlend >= 0.5f)
        {
            int f = (int)MathF.Floor(Fraction(pose.Walk) * WalkFrames) % WalkFrames;
            return new SpriteKey(rig, facing, pose.Running ? SpriteAnim.Run : SpriteAnim.Walk, f, pose.Blink, expression, pose.MouthOpen);
        }

        // Standing about: what the hands do, then a look to a side (style guide, "Sprites"); both held, so no breath goes with them
        // (a grown rig is live and turns its own head)
        bool chibi = rig.Style.Kit != Data.CharacterKit.Grown;
        if (chibi && pose.Idle != IdleAct.None && pose.IdleShare >= 0.25f)
            return new SpriteKey(rig, facing, SpriteAnim.About, ((int)pose.Idle - 1) * 2 + (pose.IdleShare >= 0.8f ? 1 : 0), pose.Blink, expression, pose.MouthOpen);
        if (chibi && MathF.Abs(pose.Gaze.X) >= 0.12f)
        {
            // Seen from the side it is always toward the camera: turned away there is no face to draw, only hair
            float turn = facing switch { 1 => -MathF.Abs(pose.Gaze.X), 3 => MathF.Abs(pose.Gaze.X), _ => pose.Gaze.X };
            return new SpriteKey(rig, facing, SpriteAnim.Glance, turn < 0f ? (turn < -0.32f ? 0 : 1) : turn > 0.32f ? 3 : 2, pose.Blink, expression, pose.MouthOpen);
        }

        int breath = MathF.Sin(pose.Time * MathF.Tau / BreathPeriod) > 0f ? 1 : 0;
        return new SpriteKey(rig, facing, SpriteAnim.Idle, breath, pose.Blink, expression, pose.MouthOpen);
    }

    /// <summary>Whether a pose is a cyclist's: on a bicycle and in no stance, which is taken off it.</summary>
    internal static bool Cycles(CharacterPose pose) => pose.Riding == Riding.Bicycle && pose.Stance == Overworld.Stance.Stand;

    private static bool IsCycle(SpriteAnim strip) => strip is SpriteAnim.Cycle or SpriteAnim.CycleLow or SpriteAnim.CycleHop;

    private static float Fraction(float x) => ((x % 1f) + 1f) % 1f;

    /// <summary>The strip an emote's frames are in: its own, but the battle's throw, which the field never plays and shows as a cheer.</summary>
    private static SpriteAnim StripOf(Emote emote) => emote switch
    {
        Emote.Wave => SpriteAnim.Wave,
        Emote.Surprised => SpriteAnim.Surprised,
        Emote.Nod => SpriteAnim.Nod,
        Emote.Bow => SpriteAnim.Bow,
        Emote.Shrug => SpriteAnim.Shrug,
        Emote.Point => SpriteAnim.Point,
        Emote.Laugh => SpriteAnim.Laugh,
        _ => SpriteAnim.Cheer
    };

    /// <summary>The strip of a stance (plan 11 · C7).</summary>
    private static SpriteAnim StripOf(Overworld.Stance stance) => stance switch
    {
        Overworld.Stance.Sit => SpriteAnim.Sit,
        Overworld.Stance.SitGround => SpriteAnim.SitGround,
        Overworld.Stance.Swim => SpriteAnim.Swim,
        Overworld.Stance.Fish => SpriteAnim.Fish,
        Overworld.Stance.Tug => SpriteAnim.Tug,
        _ => SpriteAnim.Lie
    };

    /// <summary>The stance a strip is baked in, or null for a strip of standing.</summary>
    internal static Overworld.Stance? StanceOf(SpriteAnim strip) => strip switch
    {
        SpriteAnim.Sit => Overworld.Stance.Sit,
        SpriteAnim.SitGround => Overworld.Stance.SitGround,
        SpriteAnim.Lie => Overworld.Stance.Lie,
        SpriteAnim.Swim => Overworld.Stance.Swim,
        SpriteAnim.Fish => Overworld.Stance.Fish,
        SpriteAnim.Tug => Overworld.Stance.Tug,
        _ => null
    };

    /// <summary>The emote a strip's frames are baked from.</summary>
    private static Emote EmoteOf(SpriteAnim strip) => strip switch
    {
        SpriteAnim.Wave => Emote.Wave,
        SpriteAnim.Surprised => Emote.Surprised,
        SpriteAnim.Nod => Emote.Nod,
        SpriteAnim.Bow => Emote.Bow,
        SpriteAnim.Shrug => Emote.Shrug,
        SpriteAnim.Point => Emote.Point,
        SpriteAnim.Laugh => Emote.Laugh,
        _ => Emote.Cheer
    };

    /// <summary>The representative pose a frame is baked from: the middle of its slice of the clip.</summary>
    public static CharacterPose BakePose(SpriteKey key)
    {
        var pose = new CharacterPose { Blink = key.Blink, Expression = key.Expression, MouthOpen = key.Open };
        switch (key.Anim)
        {
            case SpriteAnim.Idle:
                // Fully out, or fully in; the Rift's frames step through its spin
                pose.Time = key.Rig.Kind == RigKind.Rift ? (key.Frame + 0.5f) / 6f * 1.2f : (key.Frame == 0 ? 0.75f : 0.25f) * BreathPeriod;
                break;
            case SpriteAnim.Glance:
                pose.Time = 0.75f * BreathPeriod;
                pose.Gaze = new Vector2(GlanceTurns[key.Frame], 0f);
                break;
            case SpriteAnim.About:
                pose.Time = 0.75f * BreathPeriod;
                (pose.Idle, pose.IdleShare) = ((IdleAct)(key.Frame / 2 + 1), key.Frame % 2 == 0 ? 0.5f : 1f);
                break;
            case SpriteAnim.Walk:
            case SpriteAnim.Run:
                pose.Walk = (key.Frame + 0.5f) / WalkFrames;
                pose.WalkBlend = 1f;
                pose.Running = key.Anim == SpriteAnim.Run;
                pose.Time = 0.4f;
                break;
            case SpriteAnim.Hop:
                pose.Hop = (key.Frame + 0.5f) / HopFrames;
                pose.Time = 0.4f;
                break;
            case SpriteAnim.Sit:
            case SpriteAnim.SitGround:
            case SpriteAnim.Lie:
            case SpriteAnim.Fish:
                // A stance's two breaths, as the idle's (plan 11 · C7)
                pose.Stance = StanceOf(key.Anim)!.Value;
                pose.Time = (key.Frame == 0 ? 0.75f : 0.25f) * BreathPeriod;
                break;
            case SpriteAnim.Swim:
                // The middle of each quarter of the stroke, and of each third of the pull (plan 11 · C8)
                pose.Stance = Overworld.Stance.Swim;
                pose.Time = (key.Frame + 0.5f) / SwimFrames * Overworld.Seats.StrokeSeconds;
                break;
            case SpriteAnim.Tug:
                pose.Stance = Overworld.Stance.Tug;
                pose.Time = (key.Frame + 0.5f) / TugFrames * Overworld.Seats.TugSeconds;
                break;
            case SpriteAnim.Cycle:
            case SpriteAnim.CycleLow:
                pose.Riding = Riding.Bicycle;
                pose.Bike = key.Bike;
                pose.Running = key.Anim == SpriteAnim.CycleLow;
                pose.Walk = (key.Frame + 0.5f) / CycleFrames;
                break;
            case SpriteAnim.CycleHop:
                // The pedals level, as one lands
                pose.Riding = Riding.Bicycle;
                pose.Bike = key.Bike;
                pose.Hop = (key.Frame + 0.5f) / HopFrames;
                pose.Walk = 0.25f;
                break;
            default:
                pose.Emote = EmoteOf(key.Anim);
                pose.EmoteTime = (key.Frame + 0.5f) / EmoteFrames * CharacterAnimation.Duration(pose.Emote);
                pose.Time = 0.4f;
                break;
        }
        return pose;
    }

    /// <summary>The file a hand-drawn frame is looked for under (in the character type's folder).</summary>
    public static string OverrideName(SpriteKey key) =>
        $"{(key.Facing switch { 0 => "down", 1 => "right", 2 => "up", _ => "left" })}_{key.Anim.ToString().ToLowerInvariant()}_{key.Frame}" +
        (key.Blink ? "_blink" : "") + (key.Expression != Expression.Neutral ? "_" + key.Expression.ToString().ToLowerInvariant() : "") + (key.Open ? "_open" : "")
        + (key.Bike != Overworld.BikeKind.Bicycle ? "_" + key.Bike.ToString().ToLowerInvariant() : "") + ".png";

    /// <summary>
    /// A pose as it may be shown this frame: a glance or an act whose frame isn't baked yet waits for its turn (one a
    /// frame, counted in <paramref name="bakes"/>), standing plainly meanwhile, so a crowd coming into view costs no hitch.
    /// </summary>
    public static CharacterPose InTurn(CharacterRig rig, CharacterPose pose, float yaw, ref int bakes)
    {
        var key = KeyOf(rig, pose, yaw);
        if (key.Anim is not (SpriteAnim.Glance or SpriteAnim.About) || Cache.ContainsKey(key)) return pose;
        return bakes++ == 0 ? pose : pose with { Idle = IdleAct.None, IdleShare = 0f, Gaze = Vector2.Zero };
    }

    /// <summary>Bakes the sprite this pose needs, if it isn't cached yet. Call outside any texture mode.</summary>
    public static void Prepare(RenderContext context, CharacterRig rig, CharacterPose pose, float yaw) => Bake(context, KeyOf(rig, pose, yaw));

    private static Baked Bake(RenderContext context, SpriteKey key)
    {
        if (Cache.TryGetValue(key, out var baked)) return baked;
        var canvas = LoadOverride(key) ?? Render(context, key);
        var tex = canvas.ToTexture();
        Raylib.SetTextureWrap(tex, TextureWrap.Clamp);
        baked = new Baked(tex, RenderContext.MaterialFor(context.Shaders.Sprite, tex), RenderContext.MaterialFor(context.Shaders.Depth, tex));
        Cache[key] = baked;
        return baked;
    }

    /// <summary>Frees every frame baked from this rig (<see cref="CharacterModels.Trim"/>): a rig built again is another rig, whose frames are baked afresh.</summary>
    public static unsafe void Forget(CharacterRig rig)
    {
        foreach (var key in Cache.Keys.Where(k => k.Rig == rig).ToList())
        {
            var baked = Cache[key];
            Cache.Remove(key);
            Gpu.Unload(baked.Texture);
            // Never UnloadMaterial: it would free the shared shaders the materials point at
            Raylib.MemFree(baked.Color.Maps);
            Raylib.MemFree(baked.Depth.Maps);
        }
    }

    private static PixelCanvas? LoadOverride(SpriteKey key)
    {
        if (!Overrides.Enabled) return null;
        string? path = Overrides.FindFile(Overrides.FoldersFor(OverrideFolder, "sprites"), Path.Combine(key.Rig.Type, OverrideName(key)));
        if (path == null) return null;
        var image = Raylib.LoadImage(path);
        try
        {
            if (image.Width != SpriteW || image.Height != SpriteH) return null;
            return PixelCanvas.FromImage(image);
        }
        finally
        {
            Raylib.UnloadImage(image);
        }
    }

    /// <summary>
    /// The row of a swimmer's sprite the water's surface lies along (plan 11 · C8): the shoulders' height as the
    /// sprite's camera, 24° above, sees it. Everything below it is left out of the frame.
    /// </summary>
    public static int WaterLineRow(CharacterRig rig)
    {
        float pitch = ViewPitchDeg * MathF.PI / 180f;
        float shoulders = WaterLineHeight(rig), look = FrameH / 2f - 0.05f;
        return (int)MathF.Round(SpriteH / 2f - (shoulders - look) * MathF.Cos(pitch) * TexelsPerUnit);
    }

    /// <summary>How high on a swimmer the water comes, in the rig's units: a little under the shoulders, so they and the stroke show.</summary>
    public static float WaterLineHeight(CharacterRig rig) => (rig.Skeleton[HumanBones.UpperArmL].Joint.Y - 0.07f) * rig.Scale;

    /// <summary>Renders the frame from the 3D rig, stamps the pixel face and outlines it.</summary>
    internal static PixelCanvas Render(RenderContext context, SpriteKey key)
    {
        EnsureLoaded();
        var rig = key.Rig;
        var pose = BakePose(key);
        float yaw = key.Facing * MathF.PI / 2f;
        var root = Matrix4x4.CreateRotationY(yaw);
        // A cyclist's bicycle is drawn with them, the wheels' foot where the feet would be, both tipped in a jump
        bool cycles = IsCycle(key.Anim);
        var ground = cycles ? BicycleArt.Tilt(rig, pose.Hop) * root : root;
        if (cycles) root = BicycleArt.RiderRoot(rig, ground);

        var shaders = context.Shaders;
        float pitch = ViewPitchDeg * MathF.PI / 180f;
        var look = new Vector3(0, FrameH / 2f - 0.05f, 0);
        if (cycles) look -= new Vector3(0, MathF.Cos(pitch), -MathF.Sin(pitch)) * (CycleRows / (float)TexelsPerUnit);
        var camera = new Camera3D(look + new Vector3(0, MathF.Sin(pitch), MathF.Cos(pitch)) * 20f, look, Vector3.UnitY,
            FrameH, CameraProjection.Orthographic);

        Raylib.BeginTextureMode(target);
        Raylib.ClearBackground(new Color(0, 0, 0, 0));
        Rlgl.SetClipPlanes(1.0, 60.0);
        Raylib.BeginMode3D(camera);
        shaders.SetLighting(Matrix4x4.Identity, StudioLight, camera.Position, 1f);
        shaders.SetCharacterStyle(shadowStrength: 0f, rimStrength: 0.2f);
        shaders.SetStudio();
        CharacterRenderer.Draw(context, rig, pose, root, CharacterPass.Color, drawFace: false);
        // (the wheels half a turn for one of the crank: with four spokes the last frame runs into the first)
        if (cycles) BicycleArt.Draw(context, BicycleArt.Get(rig.Style.Kit, key.Bike), rig, ground, pose.Walk, pose.Walk * 0.5f, CharacterPass.Color);
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        Rlgl.SetClipPlanes(0.01, 1000.0);

        var image = Raylib.LoadImageFromTexture(target.Texture);
        Raylib.ImageFlipVertical(ref image);
        var canvas = PixelCanvas.FromImage(image);
        Raylib.UnloadImage(image);

        if (rig.Kind == RigKind.Humanoid)
        {
            // Where the point between the eyes landed: the rig was just posed for this frame
            var anchor = Vector3.Transform(Skeleton.Transform(rig.Face.Anchor, HumanBones.Head, rig.Skin), Matrix4x4.CreateScale(rig.Scale) * root);
            var d = anchor - look;
            var up = new Vector3(0, MathF.Cos(pitch), -MathF.Sin(pitch));
            var px = new Vector2(SpriteW / 2f + d.X * TexelsPerUnit, SpriteH / 2f - Vector3.Dot(d, up) * TexelsPerUnit);
            CharacterFaces.Stamp(canvas, px, key.Facing, rig.Style, key.Expression, key.Blink, key.Open);
        }
        // A swimmer is what shows above the water: nothing below the shoulders' line (plan 11 · C8)
        if (key.Anim == SpriteAnim.Swim)
        {
            int line = WaterLineRow(rig);
            for (int y = line + 1; y < SpriteH; y++)
                for (int x = 0; x < SpriteW; x++) canvas.SetRaw(x, y, new Color(0, 0, 0, 0));
        }
        canvas.OutlinePass(innerSeams: false);
        return canvas;
    }

    /// <summary>Rows left under a cyclist's place in the frame, for the nearer wheel seen from the front or behind.</summary>
    private const int CycleRows = 4;

    // How far a cyclist's place is over the frame's bottom row, in tiles: where the baking camera puts the ground, and the rows under it
    private static readonly float CycleMargin = FrameH / 2f - (FrameH / 2f - 0.05f) * MathF.Cos(ViewPitchDeg * MathF.PI / 180f) + CycleRows / (float)TexelsPerUnit;

    /// <summary>
    /// Where a card whose figure stands <paramref name="margin"/> tiles over its bottom row is stood so that none of it is
    /// in the ground and all of it shows where it would (style guide, "On a bicycle"): toward the camera by as much as a
    /// step over the ground lowers a thing on the picture, its bottom row on the ground. In place, with the margin under
    /// the ground, for the shadow and the mirror (<paramref name="inPlace"/>).
    /// </summary>
    internal static Vector3 OnItsFoot(Vector3 feet, float margin, float vs, bool inPlace)
    {
        float sin = MathF.Sqrt(MathF.Max(0f, 1f - 1f / (vs * vs)));
        return inPlace || sin < 0.2f ? feet - new Vector3(0, margin * vs, 0) : feet + new Vector3(0, 0, margin / sin);
    }

    /// <summary>
    /// Draws a prepared sprite as an upright card at <paramref name="feet"/>, stretched by the field's vertical
    /// scale so it reads at its true proportions from the steep camera.
    /// </summary>
    /// <summary>
    /// How far the next card leans about its foot, in radians counter-clockwise (the Distortion World's walls, <see cref="GravityView"/>):
    /// nought everywhere else, where a card is drawn exactly as ever.
    /// </summary>
    internal static float Lean;

    /// <summary>The colour the next sprite is drawn in, its alpha how much of its own is kept (the sprite program's <c>colDiffuse</c>); null, as ever, its own.</summary>
    internal static Color? Through;

    // A card's own matrix: as large as it is, turned about its foot where it leans. It is stretched upright for the steep
    // camera, and lying on its side it is its width that stands up: each is stretched by as much as it stands
    private static Matrix4x4 Standing(float wide, float high, float vs, Vector3 foot, Vector3 off)
    {
        if (Lean == 0f) return Matrix4x4.CreateScale(wide, high * vs, 1f) * Matrix4x4.CreateTranslation(foot + off);
        float cos = MathF.Cos(Lean), sin = MathF.Sin(Lean), low = 1f / (vs * vs);
        float up = 1f / MathF.Sqrt(sin * sin + cos * cos * low), across = 1f / MathF.Sqrt(cos * cos + sin * sin * low);
        return Matrix4x4.CreateScale(wide * across, high * up, 1f) * Matrix4x4.CreateTranslation(0f, off.Y / vs * up, 0f) * Matrix4x4.CreateRotationZ(Lean) * Matrix4x4.CreateTranslation(foot + new Vector3(0f, 0f, off.Z));
    }

    public static void DrawBillboard(RenderContext context, CharacterRig rig, CharacterPose pose, float yaw, Vector3 feet, float vs, CharacterPass pass, bool mirrored = false)
    {
        if (pass == CharacterPass.Outline) return;
        if (!Cache.TryGetValue(KeyOf(rig, pose, yaw), out var baked)) return;

        // The sprite's bottom row is a little below the feet (the frame leaves a margin under the shoes)
        bool cycles = rig.Kind == RigKind.Humanoid && Cycles(pose);
        if (cycles) feet = OnItsFoot(feet, CycleMargin, vs, pass == CharacterPass.Depth || mirrored || FacingIndex(yaw) is 1 or 3);
        var at = new Vector3(WorldRenderer.SnapToTexel(feet.X), feet.Y, WorldRenderer.SnapToTexel(feet.Z));
        var m = Standing(FrameW, FrameH, vs, at, new Vector3(0, cycles ? 0f : -0.05f * vs, 0.02f));
        if (Through is { } tint && pass == CharacterPass.Color)
        {
            unsafe
            {
                var was = baked.Color.Maps[(int)MaterialMapIndex.Albedo].Color;
                baked.Color.Maps[(int)MaterialMapIndex.Albedo].Color = tint;
                Raylib.DrawMesh(quad, baked.Color, Matrix4x4.Transpose(m));
                baked.Color.Maps[(int)MaterialMapIndex.Albedo].Color = was;
            }
        }
        else Raylib.DrawMesh(quad, pass == CharacterPass.Depth ? baked.Depth : baked.Color, Matrix4x4.Transpose(m));
        FrameProfiler.Count(2);
    }

    /// <summary>
    /// A character's reflection in a puddle (style guide, "Puddles"): the baked sprite upside down on the ground
    /// under the feet, as long as it looks tall (its height over the sine of the camera's pitch), tinted and fading
    /// to nothing, and cut off <paramref name="reach"/> tiles south of the feet, where the puddle ends. Drawn with
    /// rlgl and the default shader inside the scene pass, as the blob shadows are; given the field's camera, each
    /// corner on raised ground is moved where the scenery's shader puts the ground (<see cref="WorldRenderer.Straighten"/>).
    /// </summary>
    /// <param name="tint">The reflection's colour and its strength at the feet: a puddle's or a polished floor's (<see cref="Reflections.TintOf"/>).</param>
    public static void DrawReflection(CharacterRig rig, CharacterPose pose, float yaw, Vector3 feet, float pitchDeg, float reach, Camera3D? straight, Reflections.Tint tint)
    {
        if (!Cache.TryGetValue(KeyOf(rig, pose, yaw), out var baked)) return;
        DrawReflection(baked.Texture, FrameW, FrameH, feet, pitchDeg, reach, straight, tint, Cycles(pose) ? CycleMargin : 0.05f);
    }

    /// <summary>
    /// A frame of <paramref name="FrameW"/> by <paramref name="FrameH"/> tiles mirrored in a puddle as a sprite is, its feet
    /// <paramref name="margin"/> over its bottom row: a sprite's own, or a grown region's impostor (plan 30 · FM3).
    /// </summary>
    internal static void DrawReflection(Texture2D texture, float FrameW, float FrameH, Vector3 feet, float pitchDeg, float reach, Camera3D? straight, Reflections.Tint tint, float margin = 0.05f)
    {
        float sin = MathF.Sin(pitchDeg * MathF.PI / 180f);
        float length = FrameH / sin;
        float shown = MathF.Min(length, reach);
        if (shown <= 1f / TexelsPerUnit) return;

        // The feet stand a little above the sprite's bottom row (DrawBillboard's margin): the mirror starts at them
        float footV = 1f - margin / FrameH;
        float endV = MathF.Max(0f, footV - shown * sin / FrameH);
        float x0 = WorldRenderer.SnapToTexel(feet.X) - FrameW / 2f, x1 = x0 + FrameW;
        float z0 = WorldRenderer.SnapToTexel(feet.Z), z1 = z0 + MathF.Round(shown * TexelsPerUnit) / TexelsPerUnit;
        float y = feet.Y + 0.012f;
        byte near = tint.Near, far = (byte)(near * Math.Clamp(1f - shown / length, 0f, 1f));

        float X(float x, float z) => straight is { } cam && feet.Y != WorldRenderer.StraightGround ? WorldRenderer.Straighten(cam, pitchDeg, x, y, z) : x;
        Rlgl.CheckRenderBatchLimit(4);
        Rlgl.SetTexture(texture.Id);
        Rlgl.Begin(DrawMode.Quads);
        Rlgl.Color4ub(tint.R, tint.G, tint.B, near);
        Rlgl.TexCoord2f(0, footV); Rlgl.Vertex3f(X(x0, z0), y, z0);
        Rlgl.Color4ub(tint.R, tint.G, tint.B, far);
        Rlgl.TexCoord2f(0, endV); Rlgl.Vertex3f(X(x0, z1), y, z1);
        Rlgl.TexCoord2f(1, endV); Rlgl.Vertex3f(X(x1, z1), y, z1);
        Rlgl.Color4ub(tint.R, tint.G, tint.B, near);
        Rlgl.TexCoord2f(1, footV); Rlgl.Vertex3f(X(x1, z0), y, z0);
        Rlgl.End();
        FrameProfiler.Count(2);
    }

    /// <summary>
    /// A character's field sprite standing still and facing the camera, for the interface to show large (the
    /// Trainer Card, the name entry). Bakes it if it isn't baked yet, so call outside any texture mode.
    /// </summary>
    public static Texture2D Portrait(RenderContext context, string npcType)
    {
        EnsureLoaded();
        var rig = CharacterModels.Get(npcType, context.Shaders);
        return Bake(context, new SpriteKey(rig, 0, SpriteAnim.Idle, 0, false, Expression.Neutral)).Texture;
    }

    // ------------------------------------------------------------------ painted cards

    /// <summary>A sprite painted by hand that stands in the field the way a character's does: lit, shadowed, drawn upright.</summary>
    internal sealed record Card(Texture2D Texture, Material Color, Material Depth, float Width, float Height, bool Wall = false);

    /// <summary>
    /// Makes a card of a piece of pixel art, at the field's 32 texels to the tile. A card that is
    /// <paramref name="partOfAWall"/> is shaded as the scenery is, so it matches the wall it lies on and its
    /// marked glass lights up after dark; any other is shaded as the people are.
    /// </summary>
    public static Card MakeCard(RenderContext context, PixelCanvas art, bool partOfAWall = false)
    {
        EnsureLoaded();
        var tex = art.ToTexture();
        Raylib.SetTextureWrap(tex, TextureWrap.Clamp);
        var shader = partOfAWall ? context.Shaders.World : context.Shaders.Sprite;
        return new Card(tex, RenderContext.MaterialFor(shader, tex), RenderContext.MaterialFor(context.Shaders.Depth, tex),
            art.Width / (float)TexelsPerUnit, art.Height / (float)TexelsPerUnit, partOfAWall);
    }

    /// <summary>
    /// Stands a card with the middle of its foot on a point of the ground, at <paramref name="scale"/> times its size
    /// (an alpha's field sprite, plan 10 · F10; at 1 the card is drawn as it always was, to the bit).
    /// </summary>
    public static unsafe void DrawCard(Card card, Vector3 foot, float vs, CharacterPass pass, float scale = 1f, Color? tint = null)
    {
        if (pass == CharacterPass.Outline) return;
        var at = new Vector3(WorldRenderer.SnapToTexel(foot.X), foot.Y, WorldRenderer.SnapToTexel(foot.Z));
        var m = Standing(card.Width * scale, card.Height * scale, vs, at, Vector3.Zero);
        var material = pass == CharacterPass.Depth ? card.Depth : card.Color;
        // A tint is the material's own colour for this one draw (a locked heart's grey, plan 44 · SD2), put back after
        if (tint is { } t && pass != CharacterPass.Depth && material.Maps != null)
        {
            var was = material.Maps[(int)MaterialMapIndex.Albedo].Color;
            material.Maps[(int)MaterialMapIndex.Albedo].Color = t;
            Raylib.DrawMesh(card.Wall ? wallQuad : quad, material, Matrix4x4.Transpose(m));
            material.Maps[(int)MaterialMapIndex.Albedo].Color = was;
        }
        else Raylib.DrawMesh(card.Wall ? wallQuad : quad, material, Matrix4x4.Transpose(m));
        FrameProfiler.Count(2);
    }

    /// <summary>The grey a locked heart's field sprite is drawn in (plan 44 · SD2; style guide, "A locked heart"): its alpha is the share of its own colour kept.</summary>
    public static readonly Color LockedTint = new(196, 190, 214, 90);

    /// <summary>
    /// Every frame of a strip for one facing, side by side, enlarged without filtering (for the harness's sprite
    /// sheets). Bakes what isn't baked yet; call outside any texture mode.
    /// </summary>
    internal static Image Sheet(RenderContext context, string npcType, int facing, SpriteAnim anim, int frames, int scale, bool blink = false, Expression expression = Expression.Neutral, Overworld.BikeKind bike = Overworld.BikeKind.Bicycle)
    {
        var rig = CharacterModels.Get(npcType, context.Shaders);
        var sheet = new PixelCanvas(SpriteW * frames, SpriteH);
        for (int f = 0; f < frames; f++)
        {
            var key = new SpriteKey(rig, facing, anim, f, blink, expression, Bike: bike);
            Bake(context, key);
            sheet.Blit(LoadOverride(key) ?? Render(context, key), f * SpriteW, 0);
        }
        return sheet.ToImage(scale);
    }
}
