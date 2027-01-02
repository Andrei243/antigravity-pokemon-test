using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// A battle in real time drawn (plan 49 · LB4; style guide, "A battle in real time"): the wide arena, everyone where
/// <see cref="LiveView"/> has them at their own height, the shapes of the moves under way on the ground, and the moves'
/// own effects from their user to their shape, all from the high camera. One unit is a metre. A battle of turns goes
/// through none of it.
/// </summary>
public sealed partial class BattleRenderer
{
    private const float LiveNear = 0.25f;

    /// <summary>How wide the ground a side's hazards and screens lie on is about its Pokémon: that of a battle of turns' platform, drawn in to this.</summary>
    private const float LiveGround = 1.5f;

    private readonly Dictionary<(ArenaSpec, float), SceneMeshes> liveStages = new();
    private readonly FxList aside = new();
    private readonly FxPlaces stagePlaces = new(), cuePlaces = new();
    private GrownMotion? liveWalk;
    private Vector3 liveFeet;
    private CharacterRig? liveTrainer;

    /// <summary>The light a battle in real time was last drawn in, its flash aside (for the harness).</summary>
    internal Camera3D LiveLens { get; private set; }

    /// <summary>The shot a battle in real time was last drawn from, which a photo of it begins at.</summary>
    internal CameraShot LiveShot { get; private set; }

    private static Vector3 Way(float yaw) => new(MathF.Sin(yaw), 0f, MathF.Cos(yaw));

    private static float LiveHeight(Pokemon p) => LiveView.DrawnHeight(p.Height * p.Scale);

    private SceneMeshes LiveStage(ArenaSpec spec, float radius)
    {
        if (liveStages.TryGetValue((spec, radius), out var stage)) return stage;
        var batches = new MeshBatches();
        BattleArenas.BuildLive(batches, spec, radius);
        return liveStages[(spec, radius)] = SceneMeshes.Upload(batches, context.Shaders, prepassEverything: true);
    }

    private void RenderLive(BattleEngine battle, LiveView view)
    {
        var anim = battle.Anim;
        var stage = LiveStage(Arena, battle.Clock!.Arena.Radius / 100f);
        if (!ReferenceEquals(battle, lastBattle) || anim.Time < lastTime)
        {
            liveWalk = null;
            lastBattle = battle;
            lastTime = anim.Time;
        }
        float dt = Math.Clamp(anim.Time - lastTime, 0f, 0.1f);
        lastTime = anim.Time;
        Split = null;
        context.FreeSplit();

        var rig = ArtLook.ArenaRig(Arena, Photo?.Hour ?? HeldHour ?? GameClock.Hour);
        bool night = Arena.Outdoors && rig.Sky.Stars > 0f;
        rig = ArtLook.InBattleWeather(ArtLook.InBattleWeather(rig, anim.FadingWeather, anim.FadingStrength), anim.Weather, anim.WeatherStrength);
        rig = ArtLook.UnderGravity(rig, anim.FieldLook.Of(FieldCondition.Gravity).Presence);
        if (Photo != null) rig = PhotoFilters.Filtered(rig, Photo.Filter);

        // Where everybody stands, for the effects
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var who = side == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe;
            float height = 1f, half = 0f;
            if (anim[side, 0].Shown is { } shown)
            {
                height = LiveHeight(shown);
                var model = PokemonModels.Get(shown.LookName);
                half = PokemonSprites.Framing(model, SpriteView.Front, PokemonSprites.Size).HalfWidth * height / MathF.Max(0.05f, model.Height);
            }
            for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) places.Set(side, slot, view.At(who), height, half);
        }

        LiveShot = Photo?.Shot ?? new CameraShot(view.Camera.Eye, view.Camera.Target, LiveCamera.Lens);
        var lens = new Camera3D(LiveShot.Position, LiveShot.Target, Vector3.UnitY, Canvas2D.Layout.FovYFor(LiveShot.Fov), CameraProjection.Perspective);
        camera = lens;
        fx.Clear();
        LiveEffects(battle, view, anim, night);
        if (Photo == null && (anim.ShakeAge >= 0f || fx.Shake > 0f))
        {
            // A hit's tremble, a third of a battle of turns': the same lens is nearer here
            float shake = ((anim.ShakeAge >= 0f ? (1f - anim.ShakeAge / 0.4f) * anim.ShakeStrength : 0f) + fx.Shake) * 0.03f * Accessibility.Motion;
            var off = new Vector3(MathF.Sin(anim.Time * 71f), MathF.Sin(anim.Time * 83f + 1f), 0f) * shake;
            lens.Position += off;
            lens.Target += off;
        }
        LiveLens = camera = lens;
        StageLit = StageLights.Of(anim);
        LiveTrainers(battle, view, anim, dt);
        LiveBalls(view, anim);

        FrameProfiler.Lap(FrameSection.Prepare);
        DrawLiveStage(stage, battle, view, anim, rig, StageLit);
        FrameProfiler.Lap(FrameSection.Scene);
        context.PreparePost(rig.Post, new DepthRange(LiveNear, Far, camera.FovY, (float)context.Width / context.Height));
    }

    private void DrawLiveStage(SceneMeshes stage, BattleEngine battle, LiveView view, BattleAnimator anim, LightRig rig, StageLight stageLight)
    {
        var shaders = context.Shaders;
        shaders.SetTime(anim.Time);
        shaders.SetWind(0f);
        shaders.SetWalkers(Array.Empty<Vector3>());
        var lightCamera = context.Shadows.LightCamera(Vector3.Zero, rig.Light.SunDirection, 34f);
        Raylib.BeginTextureMode(context.Shadows.Target);
        Raylib.ClearBackground(Color.White);
        Rlgl.SetClipPlanes(1.0, 200.0);
        Raylib.BeginMode3D(lightCamera);
        var lightView = Rlgl.GetMatrixModelview();
        var lightProjection = Rlgl.GetMatrixProjection();
        Rlgl.DisableBackfaceCulling();
        stage.DrawDepth();
        LiveFigures(view, anim, CharacterPass.Depth);
        Rlgl.EnableBackfaceCulling();
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        FrameProfiler.Lap(FrameSection.Shadows);

        shaders.SetLighting(Raymath.MatrixMultiply(lightView, lightProjection), rig.Light, camera.Position, context.Shadows.Texel);
        shaders.SetCharacterStyle(shadowStrength: 1f, rimStrength: rig.Rim);
        shaders.SetWorldRamp(ArtLook.BattleRamp);
        shaders.SetFog(rig.FogColor, rig.FogAmount, rig.FogNear, rig.FogFar);
        shaders.SetCloudShade(rig.CloudShade);
        shaders.SetGlow(0f, 0f, Vector3.Zero);
        shaders.SetUpright(0f, 0f);
        context.BeginScene();
        if (Arena.Kind == BattleArena.Distortion) DrawVoid(anim.Time, context.PartWidth, context.PartHeight, stageLight);
        else SkyPainter.Draw(anim.Time, context.PartWidth, context.PartHeight, stageLight.Apply(rig.Sky), clouds: Arena.Outdoors);
        Rlgl.SetClipPlanes(LiveNear, Far);
        Raylib.BeginMode3D(camera);
        Rlgl.DisableBackfaceCulling();
        context.BindShadowMap();
        shaders.SetStageWash(stageLight);
        stage.Draw();
        stage.DrawLights(rig.LampGlow * stageLight.LightsLeft, 0f, Arena.Kind == BattleArena.Indoors ? rig.GlowColor : Vector3.One);
        shaders.SetStageWash(StageLight.None);
        // The shapes lie on the ground under everybody; a foe in a ball has none
        foreach (var shape in view.Shapes())
            if (anim[shape.Act.Who.Side, 0].CaptureAge < 0f && (anim.Ball == null || shape.Act.Who.Side == BattleSide.Player)) LiveShapes.Draw(shape, anim.Time);
        LiveFigures(view, anim, CharacterPass.Color);
        Rlgl.EnableBackfaceCulling();
        LiveFigures(view, anim, CharacterPass.Outline);
        FxRenderer.Draw(fx, camera);
        Raylib.EndMode3D();
        Raylib.EndTextureMode();
        context.UnbindShadowMap();
        Rlgl.SetClipPlanes(0.01, 1000.0);
    }

    private void LiveFigures(LiveView view, BattleAnimator anim, CharacterPass pass)
    {
        foreach (var t in trainers) CharacterRenderer.Draw(context, CharacterModels.Get(t.Type, context.Shaders), t.Pose, t.Root, pass);
        LivePokemon(view, anim, BattleSide.Enemy, pass);
        LivePokemon(view, anim, BattleSide.Player, pass);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var v = anim[side, 0];
            var look = DollOf(v);
            if (!look.Visible) continue;
            var who = side == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe;
            var toward = Way(view.YawOf(who));
            SubstituteDoll.Draw(context, SubstituteDoll.Place(view.At(who) + toward * 0.2f, toward, 0.8f, look), pass, look.Fade);
        }
        DrawBalls(pass);
    }

    // ------------------------------------------------------------------ effects

    /// <summary>
    /// The effects of the moment. A move's own goes from its user to the shape it is laid in, so each has places of its
    /// own; what a battle of turns lays on its platforms or fills its sky with is carried over from there.
    /// </summary>
    private void LiveEffects(BattleEngine battle, LiveView view, BattleAnimator anim, bool night)
    {
        foreach (var cue in anim.Cues)
        {
            if (cue.Kind == CueKind.Weather)
            {
                aside.Clear();
                MoveFx.Play(cue, stagePlaces, aside);
                CarrySky();
                continue;
            }
            // A mark on one body, which goes nowhere, is seen as the camera sees it
            if (cue.Kind != CueKind.Move && cue.FromSide == cue.ToSide)
            {
                StandApart();
                MoveFx.Play(cue, cuePlaces, aside);
                CarryMarks(view);
                continue;
            }
            var act = battle.LiveActOf(cue);
            var other = cue.FromSide == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;
            // One that takes its user along goes from where it set off, whoever's feet are where by now
            var from = act is { Shape.Carries: true } ? LiveView.Metres(act.From) : places.Feet(cue.FromSide, 0);
            var to = places.Feet(other, 0);
            // Before it lands nothing knows whether anyone will be there: it goes where it was laid. Landed on somebody, it is theirs
            if (act is { Shape.Shape: not (LiveShape.Self or LiveShape.Round) } && !(cue.Landed && cue.Age >= BattleAnimator.ImpactTime)) to = view.SpotOf(act);
            PlayAlong(cue, from, to, other, act != null ? new Vector3(act.Way.X, 0f, act.Way.Z) : Way(view.YawOf(cue.FromSide == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe)));
            if (cue.Kind == CueKind.Move && cue.ToSide == other) StruckMark(cue, other, anim);
        }
        StandApart();
        MoveFx.Conditions(anim, cuePlaces, aside);
        MoveFx.Totems(anim, cuePlaces, aside);
        CarryMarks(view);

        aside.Clear();
        ArenaFx.Emit(Arena, anim.Time, night, aside, Math.Max(anim.WeatherStrength, anim.FadingStrength));
        ArenaFx.Weather(anim.FadingWeather, BattleAnimator.WeatherFadeTime, anim.Time, stagePlaces, aside, anim.FadingStrength);
        ArenaFx.Weather(anim.Weather, anim.WeatherAge, anim.Time, stagePlaces, aside);
        CarrySky();

        if (anim.FieldLook.Any)
        {
            foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            {
                aside.Clear();
                foreach (var kind in Enum.GetValues<SideCondition>()) BattleFieldFx.Side(side, kind, anim.FieldLook.Of(side, kind), anim.Time, stagePlaces, aside);
                foreach (var kind in Enum.GetValues<PlaceCondition>()) BattleFieldFx.Place(new Place(side, 0), kind, anim.FieldLook.Of(new Place(side, 0), kind), anim.Time, stagePlaces, aside);
                CarrySide(view, side);
            }
            foreach (var kind in Enum.GetValues<FieldCondition>())
            {
                aside.Clear();
                BattleFieldFx.Field(kind, anim.FieldLook.Of(kind), anim.Time, stagePlaces, aside);
                // A room's grid and Gravity's dust fill the whole field; the rest lies on either side's ground
                if (kind is FieldCondition.TrickRoom or FieldCondition.Gravity) Carry(new Vector3(-3.5f, 0f, 7f), Vector3.Zero, 0f, 0.52f, null);
                else foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy }) CarrySide(view, side);
            }
        }
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var v = anim[side, 0];
            var who = side == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe;
            if (v.Substitute != null && v.FaintAge < 0f) SubstituteDoll.Effects(v.Substitute, view.At(who) + Way(view.YawOf(who)) * 0.2f, 0.8f, fx);
        }
    }

    private static Vector3 SpotOnStage(BattleSide side) => side == BattleSide.Player ? BattleStage.PlayerSpot : BattleStage.EnemySpot;

    private static float YawOf(Vector3 way) => MathF.Atan2(way.X, way.Z);

    /// <summary>
    /// A move's effect, from its user to where it goes. The recipes were made for a battle of turns' stage: what gathers
    /// "before" its user or falls "this side" of a target is written there along the stage's own ways, which on the arena
    /// point anywhere. So each is played as if its user stood on its platform with the other as far off as it is here, on
    /// the line to the other platform, and what it draws is brought over and turned to the line it has here.
    /// </summary>
    private void PlayAlong(EffectCue cue, Vector3 from, Vector3 to, BattleSide other, Vector3 facing)
    {
        var line = to - from;
        line.Y = 0f;
        float apart = line.Length();
        if (apart < 0.15f) (line, apart) = (facing, 0.15f);
        var there = SpotOnStage(cue.FromSide);
        var over = HeldBefore.Contains(cue.Move) ? Vector3.UnitX : SpotOnStage(other) - there;
        // One its user turns on itself has no line to keep to: what faced the stage's camera faces this one, the other standing where that leaves them
        if (cue.ToSide == cue.FromSide && !HeldBefore.Contains(cue.Move)) over = Way(YawOf(line) - YawOf(camera.Position - from) + YawOf(BattleStage.CameraPosition - there));
        for (int slot = 0; slot < BattleAnimator.MostSlots; slot++)
        {
            cuePlaces.Set(cue.FromSide, slot, there, places.Height(cue.FromSide, 0), places.HalfWidth(cue.FromSide, 0));
            cuePlaces.Set(other, slot, there + Vector3.Normalize(over) * apart, places.Height(other, 0), places.HalfWidth(other, 0));
        }
        aside.Clear();
        MoveFx.Play(cue, cuePlaces, aside);
        // What dips under a platform's edge there would lie well short of the foe from this high up: nothing goes under the ground
        for (int i = 0; i < aside.Quads.Count; i++)
            if (aside.Quads[i] is var q && q.Center.Y < q.Size * 0.4f && q.Normal == Vector3.Zero)
            {
                q.Center.Y = MathF.Max(q.Center.Y, MathF.Min(q.Size * 0.4f, 0.4f));
                aside.Quads[i] = q;
            }
        Carry(there, from, YawOf(line) - YawOf(over), 1f, null);
    }

    /// <summary>
    /// A blow that lands leaves the same mark whatever the move, so that it reads on pale ground and on a body lit white: a
    /// ring in its type's dark tone (its light one on a darkened stage) running out over the ground from the struck Pokémon's feet, and six sparks thrown off it.
    /// </summary>
    private void StruckMark(EffectCue cue, BattleSide struck, BattleAnimator battleAnim)
    {
        const float time = 0.4f;
        float k = (cue.Age - BattleAnimator.ImpactTime) / time;
        if (k is < 0f or >= 1f || !cue.Landed || cue.Category == MoveCategory.Status) return;
        var (feet, h, wide) = (places.Feet(struck, 0), places.Height(struck, 0), places.HalfWidth(struck, 0));
        // (on a stage its move has darkened a dark ring would be lost)
        var (col, stage) = (MoveFx.ColorsOf(cue.Type), StageLights.Of(battleAnim));
        var ink = stage.Amount > 0.3f && stage.Color.X + stage.Color.Y + stage.Color.Z < 0.9f ? col.Light : col.Dark;
        float outward = Fx.EaseOut(k);
        fx.Flat(FxShape.Ring, feet + Vector3.UnitY * 0.05f, Vector3.UnitY, wide * (1.2f + 1.6f * outward), Fx.Fade(ink, 0.9f * (1f - k)), FxBlend.Alpha, depth: true);
        for (int i = 0; i < 6; i++)
        {
            float a = MathF.Tau * (i + Fx.Rand(cue.Seed, i, 901) * 0.6f) / 6f, r = wide * (0.9f + 1.1f * outward);
            var way = new Vector3(MathF.Sin(a), 0.25f + 0.6f * Fx.Rand(cue.Seed, i, 902), MathF.Cos(a));
            fx.Streak(FxShape.Streak, feet + Vector3.UnitY * h * 0.5f + way * r, way, h * 0.045f, 4f * (1f - k) + 0.5f, Fx.Fade(ink, 1f - k), FxBlend.Alpha);
        }
    }

    /// <summary>
    /// Moves that hold something before their user (a ball that swells, a pane, a blade), which their recipes write as so
    /// far along the stage's x: to the right on the picture there, where the foe is. Seen from behind it would hang at the
    /// user's side, so for these the line to the other is that x itself.
    /// </summary>
    private static readonly HashSet<string> HeldBefore = new()
    {
        "Aura Sphere", "Barb Barrage", "Beak Blast", "Bolt Beak", "Chloroblast", "Energy Ball", "Eternabeam", "Fickle Beam", "Fleur Cannon", "Freezing Glare", "Hyper Voice",
        "Luster Purge", "Matcha Gotcha", "Mirror Coat", "Mist Ball", "Moongeist Beam", "Multi-Attack", "Natural Gift", "Order Up", "Power Gem", "Prismatic Laser", "Psyblade",
        "Rock Wrecker", "Shell Side Arm", "Solar Blade", "Spicy Extract", "Spike Cannon", "Tera Blast", "Torch Song", "Trailblaze",
        // (and what is put up before it, or swung there)
        "Barrier", "Coaching", "Gyro Ball", "Kinesis", "Laser Focus", "Metronome", "Steel Roller", "Tearful Look"
    };

    /// <summary>How far from one another two bodies stand for what is drawn about each alone, so that whose each piece is can be told by where it is.</summary>
    private const float Apart = 1000f;

    private static Vector3 AloneAt(BattleSide side) => SpotOnStage(side) + new Vector3(side == BattleSide.Player ? 0f : Apart, 0f, 0f);

    /// <summary>Both bodies on a battle of turns' stage by themselves, for the marks about each.</summary>
    private void StandApart()
    {
        aside.Clear();
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) cuePlaces.Set(side, slot, AloneAt(side), places.Height(side, 0), places.HalfWidth(side, 0));
    }

    /// <summary>The marks about each body brought over to it, turned so that what faced the stage's camera faces this one.</summary>
    private void CarryMarks(LiveView view)
    {
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var feet = view.At(side == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe);
            var (toOurs, toTheirs) = (camera.Position - feet, BattleStage.CameraPosition - SpotOnStage(side));
            Carry(AloneAt(side), feet, YawOf(toOurs) - YawOf(toTheirs), 1f, Apart / 2f);
        }
    }

    /// <summary>What fills a battle of turns' sky, over the arena: its box stood round the middle of the field there.</summary>
    private void CarrySky() => Carry(new Vector3(-2.5f, 0f, 6.5f), Vector3.Zero, 0f, 0.85f, null);

    private void CarrySide(LiveView view, BattleSide side)
    {
        bool mine = side == BattleSide.Player;
        var (from, other) = mine ? (BattleStage.PlayerSpot, BattleStage.EnemySpot) : (BattleStage.EnemySpot, BattleStage.PlayerSpot);
        float there = MathF.Atan2(other.X - from.X, other.Z - from.Z), radius = mine ? BattleStage.PlayerPlatformRadius : BattleStage.EnemyPlatformRadius;
        var who = mine ? LiveWho.Mine : LiveWho.Foe;
        Carry(from + Vector3.UnitY * BattleStage.PlatformHeight, view.At(who), view.YawOf(who) - there, LiveGround / radius, radius * 1.8f);
    }

    /// <summary>What was drawn aside about a point of a battle of turns' stage, brought over to a point of the arena, turned and to another size; with a reach, only what stands within it.</summary>
    private void Carry(Vector3 from, Vector3 to, float turned, float size, float? within)
    {
        var turn = Matrix4x4.CreateRotationY(turned);
        Vector3 At(Vector3 p) => to + Vector3.Transform(p - from, turn) * size;
        bool Near(Vector3 p) => within is not { } r || new Vector2(p.X - from.X, p.Z - from.Z).Length() <= r;
        foreach (var quad in aside.Quads)
        {
            if (!Near(quad.Center)) continue;
            var q = quad;
            q.Center = At(q.Center);
            q.Size *= size;
            if (q.Along != Vector3.Zero) q.Along = Vector3.TransformNormal(q.Along, turn);
            if (q.Normal != Vector3.Zero) q.Normal = Vector3.TransformNormal(q.Normal, turn);
            fx.Quads.Add(q);
        }
        foreach (var ribbon in aside.Ribbons)
        {
            if (!Near(ribbon.Points[0])) continue;
            fx.Ribbon(Array.ConvertAll(ribbon.Points, At), ribbon.Width * size, ribbon.Color, ribbon.Blend, ribbon.Shape, ribbon.Depth);
        }
        fx.ScreenFlash(aside.FlashColor, aside.Flash);
        aside.Flash = 0f;
        fx.Shake = Math.Max(fx.Shake, aside.Shake);
    }

    // ------------------------------------------------------------------ the trainers and their balls

    /// <summary>Where the trainer of the other side stands: outside the kerb behind their Pokémon's end, and never in the fight.</summary>
    private Vector3 FoesTrainerSpot(BattleEngine battle) => new(0.9f, 0f, -(battle.Clock!.Arena.Radius / 100f + 1.1f));

    private void LiveTrainers(BattleEngine battle, LiveView view, BattleAnimator anim, float dt)
    {
        trainers.Clear();
        // The people of a battle in real time are grown, as the era's are; a look is made before the picture opens
        string mine = CharacterStyle.InKit(anim.PlayerTrainerLook ?? PlayerIdentity.Character, CharacterKit.Grown);
        liveTrainer = CharacterModels.Get(mine, context.Shaders);
        var feet = view.At(LiveWho.Trainer);
        if (liveWalk == null)
        {
            liveWalk = GrownMotion.For(liveTrainer, view.TrainerLooks);
            liveFeet = feet;
        }
        if (dt > 0f) liveWalk.Step(dt, new Vector2(feet.X - liveFeet.X, feet.Z - liveFeet.Z) / dt, view.TrainerLooks);
        liveFeet = feet;
        var pose = new CharacterPose { Time = anim.Time, Blink = anim.Time % 3.7f < 0.12f, Ready = liveWalk.WalkBlend < 0.1f };
        liveWalk.Fill(ref pose);
        if (view.TrainerHitAge is >= 0f and < 0.9f) pose.Expression = Expression.Surprised;
        LiveThrow(ref pose, anim[BattleSide.Player, 0]);
        if (anim.Ball is { } ball && ball.Age - BattleAnimator.BallReleaseTime + CharacterAnimation.ThrowRelease is >= 0f and < 0.9f and var arm)
        {
            pose.Ready = false;
            pose.Emote = Emote.Throw;
            pose.EmoteTime = arm;
        }
        if (view.TrainerHitAge is >= 0f and < 0.35f) feet.X += MathF.Sin(view.TrainerHitAge * 60f) * 0.05f * (1f - view.TrainerHitAge / 0.35f);
        trainers.Add(new TrainerPlacement(mine, Matrix4x4.CreateRotationY(liveWalk.Yaw) * Matrix4x4.CreateTranslation(feet), pose));

        if (anim.EnemyTrainerLook is not { } theirs) return;
        var spot = FoesTrainerSpot(battle);
        var toward = view.At(LiveWho.Foe) - spot;
        var stands = new CharacterPose { Time = anim.Time + 1.3f, Blink = (anim.Time + 1.3f) % 3.7f < 0.12f, Ready = true };
        LiveThrow(ref stands, anim[BattleSide.Enemy, 0]);
        trainers.Add(new TrainerPlacement(CharacterStyle.InKit(theirs, CharacterKit.Grown), Matrix4x4.CreateRotationY(MathF.Atan2(toward.X, toward.Z)) * Matrix4x4.CreateTranslation(spot), stands));
    }

    /// <summary>A trainer throws the ball a Pokémon is coming out of, the arm already back as the ball is there.</summary>
    private static void LiveThrow(ref CharacterPose pose, CombatantView v)
    {
        if (v.SendOutAge is < 0f or > 0.7f) return;
        pose.Ready = false;
        pose.Emote = Emote.Throw;
        pose.EmoteTime = v.SendOutAge + EmoteSkip;
    }

    private Vector3 LiveHand(BattleSide side, Func<CharacterPose, CharacterPose>? posed = null)
    {
        int index = side == BattleSide.Player ? 0 : 1;
        if (index >= trainers.Count) return places.Feet(side, 0) + new Vector3(0f, 1.2f, side == BattleSide.Player ? 3f : -3f);
        var t = trainers[index];
        var rig = CharacterModels.Get(t.Type, context.Shaders);
        rig.Animate(posed == null ? t.Pose : posed(t.Pose));
        return Vector3.Transform(rig.Skeleton[HumanBones.HandR].Joint, rig.Skin[HumanBones.HandR] * Matrix4x4.CreateScale(rig.Scale) * t.Root);
    }

    private const float LiveBall = 0.22f, LiveHandBall = 0.14f, LiveCaughtBall = 0.26f;

    /// <summary>The ball thrown at a wild Pokémon: from the trainer's hand to over the foe, and down before its feet on the camera's side.</summary>
    private void LiveCapture(LiveView view, BattleAnimator anim, BallThrowView ball)
    {
        var feet = view.At(LiveWho.Foe);
        float h = places.Height(BattleSide.Enemy, 0);
        var toCamera = camera.Position - feet;
        toCamera.Y = 0f;
        toCamera = Vector3.Normalize(toCamera);
        var open = places.Body(BattleSide.Enemy, 0) + Vector3.UnitY * MathF.Max(0.25f, h * 0.35f) + toCamera * h * 0.25f;
        var rest = feet + toCamera * 0.25f + Vector3.UnitY * LiveCaughtBall * 0.5f;
        // Let go at the arm's own moment, wherever the arm is by now
        Vector3 HandAt(float age) => age < BattleAnimator.BallReleaseTime ? LiveHand(BattleSide.Player)
            : LiveHand(BattleSide.Player, pose => pose with { Ready = false, Emote = Emote.Throw, EmoteTime = CharacterAnimation.ThrowRelease });
        CaptureBall(anim, ball, h, toCamera, open, rest, MathF.Atan2(toCamera.X, toCamera.Z), LiveCaughtBall, LiveHandBall, 1.1f, HandAt);
    }

    /// <summary>The balls Pokémon come out of and go back into, between their trainer's hand and where they stand.</summary>
    private void LiveBalls(LiveView view, BattleAnimator anim)
    {
        balls.Clear();
        if (anim.Ball is { } thrown) LiveCapture(view, anim, thrown);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var v = anim[side, 0];
            if (v.Shown is not { } shown) continue;
            var who = side == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe;
            float h = LiveHeight(shown), facing = MathF.Atan2(camera.Position.X - view.At(who).X, camera.Position.Z - view.At(who).Z);
            var open = view.At(who) + Vector3.UnitY * MathF.Max(0.35f, h * 0.45f);
            var model = BattleBall.Get(v.Ball);
            // (one that breaks out of the ball thrown at it comes out of that)
            float age = side == BattleSide.Enemy && anim.Ball != null ? -1f : v.SendOutAge;
            if (age is >= 0f and < BattleAnimator.SendOutBallTime)
            {
                float t = Math.Clamp((age - SendOutRelease) / (BattleAnimator.SendOutBallTime - SendOutRelease), 0f, 1f);
                var at = age < SendOutRelease ? LiveHand(side) : BattleBall.Arc(LiveHand(side), open, 0.7f, t);
                balls.Add(new BallDraw(model, BattleBall.Place(at, LiveHandBall + (LiveBall - LiveHandBall) * t, facing, t * MathF.Tau * 2f), 0f));
            }
            else if (age >= 0f && age < BattleAnimator.SendOutBallTime + 0.3f)
            {
                float k = (age - BattleAnimator.SendOutBallTime) / 0.3f;
                balls.Add(new BallDraw(model, BattleBall.Place(open, LiveBall * (1f - k), facing), Smooth(0f, 0.3f, k)));
                BattleBall.ReleaseOf(model.Look).Emit(fx, open, MathF.Max(0.7f, h), age - BattleAnimator.SendOutBallTime, (int)side * 7);
            }
            if (v.RecallAge < 0f) continue;
            var over = view.At(who) + Vector3.UnitY * (h + 0.25f);
            var step = BallRecall.At(v.RecallAge, BattleAnimator.RecallTime, LiveHand(side), over, h, LiveBall, LiveHandBall);
            if (!step.Visible) continue;
            balls.Add(new BallDraw(model, BattleBall.Place(step.At, step.Size, facing, 0f), step.Open));
            BallRecall.Beam(fx, step.Beam, anim.Time, step.At, places.Body(side, 0), h);
        }
    }

    // ------------------------------------------------------------------ Pokémon

    private static readonly Dictionary<string, float> LiveStrides = new();

    /// <summary>
    /// A Pokémon on the arena: its own height, walking by the ground it covers, gathered through a wind-up and let go at
    /// the landing, leaping over a side-step, and in everything else as a battle of turns draws it.
    /// </summary>
    private void LivePokemon(LiveView view, BattleAnimator anim, BattleSide side, CharacterPass pass)
    {
        var v = anim[side, 0];
        if (v.Shown is not { } shown) return;
        // (struck, it is lit and stays in sight: a body that flickered away would be lost among those that move)
        var a = Appear(anim, v, isPlayer: true, flickers: false);
        if (!a.Visible) return;
        var who = side == BattleSide.Player ? LiveWho.Mine : LiveWho.Foe;
        var model = PokemonModels.Get(shown.LookName);
        float h = LiveHeight(shown), scale = h / MathF.Max(0.05f, model.Height), yaw = view.YawOf(who);
        var toward = Way(yaw);
        var feet = view.At(who) - Vector3.UnitY * a.Sink * h + Vector3.UnitX * a.Shake * h * 0.06f;

        var act = view.ActOf(who);
        var motion = BodyMotions.Of(anim, side, 0);
        // A strike goes into its shape and back; a move that carries its user takes the whole body, and needs no rush of its own
        if (act is { Shape.Carries: true }) motion = motion with { Toward = 0f };
        else if (motion.Toward == 0f && a.Lunge > 0f) feet += toward * a.Lunge * MathF.Min(0.9f, LiveGap(view, h));
        feet += toward * MathF.Min(motion.Toward * h, LiveGap(view, h)) + Vector3.UnitY * (motion.Up - motion.Sink) * h;
        float step = view.SideStep(who);
        if (step >= 0f) feet.Y += MathF.Sin(step * MathF.PI) * MathF.Min(0.45f, h * 0.45f);

        var (width, tall) = motion.Shape;
        float size = scale * a.Grow * motion.Grow;
        if (size <= 0.001f) return;
        var root = Matrix4x4.CreateScale(size * width, size * tall, size * width) * Matrix4x4.CreateRotationY(yaw + motion.Spin) * Matrix4x4.CreateTranslation(feet);
        float phase = side == BattleSide.Player ? 0.37f : 0f, stride = MathF.Max(0.35f, h * 0.9f);
        // Gathered from its telling until its effect sets off; the drowsy are slow, not still
        float gathered = act == null || v.AttackAge >= 0f ? 0f : Math.Clamp((anim.Time - LiveToldAt(view, act, anim)) / 0.4f, 0f, 1f);
        var pose = new PokePose
        {
            Time = Photo?.PoseTime(anim.Time, phase) ?? anim.Time + phase,
            Blink = (anim.Time + (Photo?.PoseStep ?? 0f) + phase * 3f) % 3.3f < 0.12f ? 1f : 0f,
            Walk = view.Walked(who) / stride % 1f,
            Moving = Math.Clamp(view.Pace(who) / 0.6f, 0f, 1f),
            Attack = Math.Max(0f, BattleAnimator.Progress(v.AttackAge, BattleAnimator.AttackTime)),
            Kind = v.AttackCategory,
            Hurt = Math.Max(0f, BattleAnimator.Progress(v.HitAge, BattleAnimator.HitTime)),
            Faint = a.Faint,
            Entry = a.Entry,
            Asleep = v.Condition.Status == StatusCondition.Sleep && view.Pace(who) < 0.2f && act == null,
            Frozen = v.Condition.Status == StatusCondition.Freeze,
            Tired = v.Tired,
            Cheer = Math.Max(0f, BattleAnimator.Progress(v.CheerAge, BattleAnimator.CheerTime)),
            Charge = gathered,
            Stat = BattleAnimator.StatShown(v)
        };
        if (pass == CharacterPass.Color)
        {
            var change = ChangeCast(anim, side, 0);
            if (a.Flash > 0f) context.Shaders.SetFlash(a.FlashColor, Accessibility.Flash(Math.Clamp(a.Flash, 0f, 1f) * 0.85f));
            else if (change.Amount > 0f) context.Shaders.SetFlash(change.Color, Math.Clamp(change.Amount, 0f, 1f));
            else if (v.HitAge >= 0f && (int)(v.HitAge / BattleAnimator.HitTime * 10f) % 2 == 1) context.Shaders.SetFlash(Color.White, 0.55f);
            else
            {
                var cast = MoveFx.Cast(v.Condition);
                var tint = BodyTints.At(anim, side, 0);
                if (tint.Amount > cast.Amount) cast = tint;
                if (cast.Amount > 0f) context.Shaders.SetFlash(cast.Color, Math.Clamp(cast.Amount, 0f, 1f));
            }
        }
        PokemonRenderer.Draw(context, model, pose, root, pass, fierce: shown.IsAlpha);
        if (pass == CharacterPass.Color) context.Shaders.SetFlash(default, 0f);
    }

    /// <summary>When a move was told, by the picture's clock.</summary>
    private static float LiveToldAt(LiveView view, LiveAct act, BattleAnimator anim) =>
        anim.Time + view.LandsIn(act) - (act.LandsAt - act.Told) / (float)LiveTimes.TicksPerSecond;

    /// <summary>The bare ground between the two Pokémon: a strike goes no further into the other than its own edge.</summary>
    private static float LiveGap(LiveView view, float height) =>
        MathF.Max(0.1f, Vector3.Distance(view.At(LiveWho.Mine), view.At(LiveWho.Foe)) - height * 0.5f);
}
