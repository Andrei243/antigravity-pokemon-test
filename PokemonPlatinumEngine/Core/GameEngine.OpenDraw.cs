using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using System.Numerics;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The open field's picture (plan 32 · OW8; the <c>Draw</c> half OW1 left): while the player is in an open map the
/// field's 3D scene is the open renderer's, its camera the orbit camera behind the player, and its picture is
/// composited where the grid's was. Nothing of a region of today reaches it: no region's file says <c>open</c>, so
/// <c>flow.Open</c> is null in every game and the grid's field is drawn as it always was.
/// </summary>
public partial class GameEngine
{
    private OpenRenderer? openRenderer;
    private readonly OrbitCamera openCamera = new();
    private readonly OpenUnderRock openUnderRock = new();
    // A place's own light (plan 33 · GL6): Spikemuth's night, the Darkest Day over Wyndon
    private readonly OpenMoodEase openMood = new();
    private float openFrameSeconds;
    private bool openScriptWasRunning, openViewSettled;
    private double openWalked;
    private OpenVec? openLastFeet;
    // The player's grown body's motion (plan 30 · FM6): its gait, yaw, lean and turns from how fast the drawn feet moved
    private GrownMotion? openMotion;
    private Vector3 openMotionFeet;
    private float openStoodFor;

    /// <summary>The open renderer, made the first time an open map is drawn (it needs the window).</summary>
    private OpenRenderer OpenRendererNow => openRenderer ??= new OpenRenderer(renderContext);

    /// <summary>The open field's weather in place of its area's (a tool's: the harness's rain), or null.</summary>
    internal FieldWeather? OpenWeatherOverride { get; set; }

    /// <summary>A camera placed by hand in place of the orbit camera's (a tool's: the harness's views from over the land), or null.</summary>
    internal (Vector3 Eye, Vector3 Target)? OpenViewOverride { get; set; }

    /// <summary>
    /// The orbit camera begun afresh behind the player (a map come into, a save loaded, a place put down on): its arm let
    /// out whole and the cave's share settled at the next frame drawn, and the player's grown rig asked for ahead.
    /// </summary>
    private void BeginTheOpenCamera(int yaw)
    {
        openCamera.Reset(yaw);
        openMount.Reset();
        openMountAsked = 0;
        openViewSettled = false;
        openLastFeet = null;
        openWalked = 0;
        openMotion = null;
        if (!IsHeadless) CharacterModels.Preload(new[] { OpenPlayerLook });
        // The people's looks and the follower's, asked for behind the same fade (plan 32 · OW9)
        if (flow.Open is { } field) PreloadTheOpenLooks(field);
    }

    /// <summary>The player's look in the open world: plan 30 · FM4's grown kit (<c>PLAYER~Teen</c>), dressed as the player is.</summary>
    internal static string OpenPlayerLook => CharacterStyle.InKit(PlayerIdentity.Character, Data.CharacterKit.Grown);

    /// <summary>
    /// A frame of the open camera, beside the grid's camera rig (the field's states only): the shoulders turn it while
    /// the field is the player's, it eases behind a walking player, a script's look eases on and comes home once the
    /// script has ended, and the cave's share eases by whether rock is over it.
    /// </summary>
    private void KeepTheOpenCamera(float dt)
    {
        if (flow.Open is not { } open) return;
        openFrameSeconds = dt;
        KeepTheOpenSun(dt);
        // The grid's camera rig is moved on by the grid's renderer, which an open map never runs: its bars, lens and
        // slow motion are moved on here instead, or a scene's letterbox never comes in (plan 46 · CP27, the sanctuary)
        world.Camera.Advance(dt);
        bool theirs = flow.State == GameState.Overworld && !ScriptRunning && !flow.StartMenu.IsActive;
        if (theirs)
        {
            double turn = (InputManager.IsActionDown(GameAction.PageRight) ? 1 : 0) - (InputManager.IsActionDown(GameAction.PageLeft) ? 1 : 0);
            openCamera.Turn(turn, dt);
        }
        // Where the stick steers by the camera the camera stays where it is turned: eased behind the walker, it would turn
        // the way the stick goes with it, and a walk held to the side would run in circles (plan 32's decision 17)
        // (but on a sledge, in a boat or under a wing the way goes with the camera, so a stick held to the side steers it, plan 46 · CP22 and CP19)
        openCamera.FollowsPlayer = !SteersByTheCamera || CarriedByTheTrial;
        var feet = OpenVec.Of(open.Player.Pos);
        double speed = 0;
        if (openLastFeet is { } last && dt > 0)
        {
            double dx = feet.X - last.X, dz = feet.Z - last.Z;
            double moved = Math.Sqrt(dx * dx + dz * dz);
            speed = moved / dt;
            openWalked += moved;
            // The bike's wheels and crank turn by the distance ridden on land (style guide, "The Rotom Bike")
            if (open.Player.Body.Cycling && open.Player.Body.Stance != OpenStance.Swimming) openBikeRidden += moved;
        }
        openLastFeet = feet;
        // Over the mount while it is ridden (plan 30 · FM13): nothing of it reaches the camera on foot
        openCamera.Ride(open.Player.Body.Mounted || CarriedByTheTrial, open.Player.Body.Stance, speed, dt, open.Player.Body.Mounted && MountHere() == MountRules.Hutulmare ? 0.72 : 1);
        openCamera.Advance(dt, open.Player.Yaw, speed);
        if (openScriptWasRunning && !ScriptRunning) openCamera.Home();
        openScriptWasRunning = ScriptRunning;
    }

    /// <summary>
    /// Whether an open map is steered by the camera (plan 32's decision 17, the user's answer of 2026-12-14: up goes the
    /// way the camera looks), the camera turned by the mouse (<see cref="ByTheWindow"/>) and left where it is
    /// turned: set by <c>Program.Main</c> for the game's own window. The engine never turns the stick itself: the window
    /// turns it by <see cref="OpenStickYaw"/> as it is read (<see cref="CameraSteering"/>), before the frame is recorded,
    /// so a recording keeps the world's ways and plays back on an engine with no camera to steer by. A tool's or a
    /// test's engine keeps the world's own directions (up is north), which the bot and the scenarios steer by.
    /// </summary>
    public bool SteersByTheCamera { get; set; }

    /// <summary>
    /// The camera's yaw a frame read from the stick is turned by (<see cref="CameraSteering.Turn(InputFrame, double?)"/>):
    /// the open camera's while the player walks an open map's field and the engine <see cref="SteersByTheCamera"/>,
    /// a battle's in real time while it is fought; null otherwise (the grid, a menu, a script, a battle of turns), which leaves the frame as it was read.
    /// </summary>
    public double? OpenStickYaw =>
        !SteersByTheCamera ? null
            : flow.Open != null && flow.State == GameState.Overworld && !ScriptRunning && !flow.StartMenu.IsActive ? openCamera.Yaw
            // A battle in real time walks its trainer by its own camera (plan 49 · LB4)
            : flow.State == GameState.Battle ? flow.Battle?.LiveStickYaw
            : null;

    /// <summary>Where the player's feet are drawn: between the field's last two ticks, by how far the next has come.</summary>
    private static OpenVec DrawnFeet(OpenField open)
    {
        var before = OpenVec.Of(open.Player.Before);
        var now = OpenVec.Of(open.Player.Pos);
        return before + (now - before) * open.Clock.Between;
    }

    /// <summary>The weather where the player stands: the tool's, else the area's of the day (<see cref="OpenWeather"/>).</summary>
    private FieldWeather OpenWeatherHere(OpenField open)
    {
        if (OpenWeatherOverride is { } forced) return forced;
        // The area's by the region's calendar for today where it keeps one (plan 33 · GL2), its own otherwise
        return OpenWeather.At(open.Map, open.Player.Pos, GameClock.Today);
    }

    /// <summary>The open scene of the last frame drawn (a tool's, which measures how steadily it moves).</summary>
    internal OpenScene? OpenSceneShown { get; private set; }

    /// <summary>The open frame's scene: the camera placed by its arm, the cave's share, the hour, the weather and the player's pose.</summary>
    private OpenScene OpenSceneNow(OpenField open)
    {
        // (aboard the salt mine's boat, where the boat is; plan 46 · CP22)
        var feet = AboardTheSaltBoat(DrawnFeet(open));
        var ground = open.Map.Ground;
        var (eye, target) = openCamera.Place(ground, feet, openViewSettled ? openFrameSeconds : 0);
        if (OpenViewOverride is { } byHand) (eye, target) = (new OpenVec(byHand.Eye.X, byHand.Eye.Y, byHand.Eye.Z), new OpenVec(byHand.Target.X, byHand.Target.Y, byHand.Target.Z));
        string? mood = OpenMoodEase.Wanted(open.Map.AreaAt(open.Player.Pos), flow.Story.Has);
        if (!openViewSettled) { openUnderRock.Settle(ground, eye); openMood.Settle(mood); openViewSettled = true; }
        else { openUnderRock.Advance(ground, eye, openFrameSeconds); openMood.Advance(mood, openFrameSeconds); }
        var body = open.Player.Body;
        double perTick = Math.Sqrt(open.Player.Pos.GroundDistanceSquared(open.Player.Before)) / OpenPos.PerMetre;
        double speed = perTick * OpenClock.TicksPerSecond;
        var pose = new CharacterPose
        {
            Time = (float)(FrameClock.Now % 3600.0),
            Walk = (float)(openWalked / 1.6 % 1.0),
            WalkBlend = speed > OrbitCamera.Walking ? 1f : 0f,
            Running = speed > 3.0
        };
        // The grown rig's gait, way, lean and turns from its own motion, handed the drawn feet's speed over the ground
        // (plan 30 · FM6); until the rig is made the walk above stands
        float yaw = (float)OpenYaw.Radians(body.Yaw);
        var drawn = V(feet);
        if (CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is { Style.Kit: Data.CharacterKit.Grown } rig)
        {
            if (openMotion == null || MathF.Abs(openMotion.Leg - GrownAnimation.LegsOf(rig.Skeleton).Length) > 1e-4f)
                (openMotion, openMotionFeet) = (GrownMotion.For(rig, yaw), drawn);
            float dt = openViewSettled ? openFrameSeconds : 0f;
            openMotion.Step(dt, FieldRigChoice.VelocityOf(openMotionFeet, drawn, dt, 1f), yaw);
            openMotionFeet = drawn;
            bool stands = body.Stance == OpenStance.Standing && !body.Mounted && !body.Cycling;
            openMotion.StandOn(dt, stands ? OpenFooting.SlopeUnder(ground, drawn, openMotion.Yaw) : System.Numerics.Vector2.Zero);
            // Standing about a while, the player is as alive as anybody in the street: they blink, look round, shift their weight
            openStoodFor = stands && openMotion.WalkBlend < 0.05f && flow.State == GameState.Overworld && !ScriptRunning && flow.Fishing == null ? openStoodFor + dt : 0f;
            openMotion.Attend(dt, openStoodFor > 2.5f ? IdleActs.Glance(0.37f, FrameClock.Now) : System.Numerics.Vector2.Zero, false);
            pose.Blink = IdleActs.Blinks(0.37f, FrameClock.Now);
            if (openStoodFor > 6f)
            {
                (pose.Idle, pose.IdleShare) = IdleActs.At(0.37f, FrameClock.Now);
                pose.IdleShare *= Math.Clamp((openStoodFor - 6f) / 0.8f, 0f, 1f);
            }
            openMotion.Fill(ref pose);
            yaw = openMotion.Yaw;
        }
        // Who and what stands there beside the player, and whom the grass parts round (plan 32 · OW9)
        var figures = GatherOpenFigures(open);
        // The mount and the rider on it (plan 30 · FM13): nothing of it on foot once a dismount is over
        openTrail.Reins.Clear();
        var (mount, riderRoot) = OpenMountNow(open, drawn, yaw, ref pose);
        TheFeetComeDown(open, drawn, yaw, pose, mount);
        // The Rotom Bike and its rider (style guide, "The Rotom Bike"): nothing on foot
        OpenBikeDraw? bike = null;
        if (body.Cycling && mount == null) (bike, riderRoot) = OpenBikeNow(open, drawn, yaw, ref pose, riderRoot);
        // Viorica's sledge and its rider (style guide, "The trials in the open"): nothing but under her run
        riderRoot = RiderOnTheSledge(drawn, ref pose, riderRoot);
        // ...nor Nicoleta's skiff and Pavel's wing but under theirs (CP19)
        riderRoot = SailorInTheSkiff(drawn, ref pose, riderRoot);
        riderRoot = FlierUnderTheWing(open, drawn, ref pose, riderRoot);
        riderRoot = PassengerOfTheSaltBoat(ref pose, riderRoot);
        // Fishing, the player holds the rod (rulings, "Fishing in the open maps"): their own look holding one, built in the
        // background the first time a cast is made, the plain look standing in until it is ready
        string look = OpenPlayerLook;
        if (flow.Fishing != null && !IsHeadless)
        {
            pose.Stance = OpenFishingStance;
            string holding = CharacterStyle.Holding(OpenPlayerLook, HeldProp.Rod);
            if (CharacterModels.TryGet(holding, renderContext.Shaders) != null) look = holding;
        }
        // A script's zoom (`camera zoom`) is the grid's rig's, which runs beside the orbit camera: its lens, not its arm;
        // riding widens it by the mount's share (nothing of it on foot)
        // (a script's `lighting` holds the open map's light as the grid's, plan 46 · CP24: the capital's false dawn and its midnight)
        return OpenSceneShown = new OpenScene(open.Map, V(feet), yaw, pose, look,
            V(eye), V(target), OpenPictureHour, OpenWeatherHere(open), (float)openUnderRock.Share, FrameClock.Now,
            body.Stance == OpenStance.Swimming && buoysSeen == null, (float)openCamera.RideLens(OrbitCamera.LensFor(world.Camera.Lens)), figures, OpenWalkersOf(open, figures),
            mount, riderRoot, OpenBeamsNow(open), openMood.Mood, (float)openMood.Share, SeasonOnOpen(open.Map), bike, OpenEffectsNow(), OpenBiteAge, OpenThingsNow(), openTrail);
    }

    private readonly List<Graphics.SceneQuad> openEffects = new();

    /// <summary>The scene's effects lit at markers now, in metres (plan 46 · CP24); null while none is, as most frames.</summary>
    private IReadOnlyList<Graphics.SceneQuad>? OpenEffectsNow()
    {
        openEffects.Clear();
        world.Life.OpenQuads(openEffects, Graphics.OpenWorld.OpenRenderer.EffectMetresPerTile);
        return openEffects.Count == 0 ? null : openEffects;
    }

    // The distance the bike has been ridden on land, which turns its wheels and its crank
    private double openBikeRidden;

    /// <summary>
    /// The bike's frame and its rider on it (style guide, "The Rotom Bike"): the rider's pose made a Bicycle rider's,
    /// their root raised so their crank is the bike's, the saddle under their hips, and on deep water both raised so the
    /// kit's floats ride the surface. Null and the root it was given until the bike and the rider's rig are made, and in
    /// a headless game.
    /// </summary>
    private (OpenBikeDraw? Bike, Matrix4x4? RiderRoot) OpenBikeNow(OpenField open, Vector3 feet, float yaw, ref CharacterPose pose, Matrix4x4? root)
    {
        if (IsHeadless) return (null, root);
        if (RotomBikeArt.TryGet() is not { } model) return (null, root);
        if (CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is not { } rig) return (null, root);
        var body = open.Player.Body;
        bool swimming = body.Stance == OpenStance.Swimming;
        pose.Riding = Riding.Bicycle;
        pose.Running = false;
        pose.RunBlend = 0f;
        pose.Walk = swimming ? 0f : (float)(openBikeRidden / RotomBikeArt.CrankStride % 1.0);
        pose.WalkBlend = swimming ? 0f : pose.WalkBlend;
        var crank = GrownAnimation.BicycleCrankOf(rig.Skeleton) * rig.Scale;
        var seat = GrownAnimation.BicycleSeatOf(rig.Skeleton) * rig.Scale;
        // The rider moved so their crank is the bike's; the saddle under their hips, in the bike's own space
        var shift = RotomBikeArt.Crank - crank;
        float lift = swimming ? (float)OpenBody.SwimDepth - RotomBikeArt.FloatDraught - (RotomBikeArt.WheelRadius - RotomBikeArt.FloatsUnderAxle) : 0f;
        var draw = RotomBikeArt.Place(model, feet, yaw, lift, openBikeRidden, seat + shift, flow.Story.Has(OpenGrants.BikeWaterFlag));
        var riderRoot = Matrix4x4.CreateTranslation(shift) * draw.Root;
        openBikeTold = $"the bike: lift {lift:0.00} m, the rider's crank {crank.Y:0.000} m up and {crank.Z:0.000} m ahead moved by ({shift.Y:0.000}, {shift.Z:0.000}), the saddle {(seat + shift).Y:0.000} m up, the kit on {draw.Kit}, ridden {openBikeRidden:0.0} m";
        return (draw, riderRoot);
    }

    private string? openBikeTold;

    // ------------------------------------------------------------------ the dens' beams (plan 33 · GL3)

    private readonly List<DenBeam> openBeams = new();
    private (OpenMap? Map, uint Day, int Revision) openBeamsFor;

    /// <summary>
    /// The beams over the open map's lit Max Raid dens (plan 33 · GL3, second session; style guide, "Max Raid dens"): each
    /// trigger of a den (`den_<id>`) whose den stands lit today by the same question its script asks (`Raids.BeamStands`:
    /// the day's draw or a Wishing Piece, and not felled today), at the ground under the trigger's middle. Worked out
    /// again only when the map, the day or the story changes; nothing of it reaches the rules.
    /// </summary>
    internal IReadOnlyList<DenBeam> OpenBeamsNow(OpenField open)
    {
        var key = (open.Map, flow.Encounters.DailyNumber, flow.Story.Revision);
        if (openBeamsFor == key) return openBeams;
        openBeamsFor = key;
        openBeams.Clear();
        int version = Math.Max(1, flow.Story.Var("VAR_GALAR_VERSION"));
        int badges = flow.Story.BadgeCount(RegionDatabase.Galar);
        foreach (var trigger in open.Map.Triggers)
        {
            // A Tera crystal of Paldea's (plan 34 · PD7): its glow in its Tera Type's colour, where its script would call it lit
            if (Raids.CrystalOfTrigger(trigger.Name) is { } crystal)
            {
                int paldeaVersion = Math.Max(1, flow.Story.Var("VAR_PALDEA_VERSION"));
                int paldeaStars = Raids.TeraMostStarsOf(flow.Story);
                if (!Raids.CrystalStandsUpTo(crystal, key.DailyNumber, paldeaVersion, paldeaStars, flow.Story.Has(Story.ScriptRunner.CrystalFlag(crystal.Id)))) continue;
                var today = Raids.CrystalTodayUpTo(crystal, key.DailyNumber, paldeaVersion, paldeaStars);
                openBeams.Add(new DenBeam(FootOf(open, trigger), today.Stars, today.Tera));
                continue;
            }
            if (Raids.DenOfTrigger(trigger.Name) is not { } den) continue;
            bool wished = flow.Story.Has(Story.ScriptRunner.DenFlag(den.Id, "WISHED"));
            bool felled = flow.Story.Has(Story.ScriptRunner.DenFlag(den.Id, "DONE"));
            if (!Raids.BeamStands(den, key.DailyNumber, version, badges, wished, felled, Raids.IsOpen(den, flow.Story.Has))) continue;
            int stars = Raids.Today(den, key.DailyNumber, version, badges, wished).Stars;
            openBeams.Add(new DenBeam(FootOf(open, trigger), stars));
        }
        return openBeams;
    }

    /// <summary>The ground under a trigger's middle, in metres (its floor's height plus one where no ground is found).</summary>
    private static Vector3 FootOf(OpenField open, OpenTrigger trigger)
    {
        var middle = trigger.Shape.Base;
        double x = middle.X / (double)OpenPos.PerMetre, z = middle.Z / (double)OpenPos.PerMetre;
        double top = trigger.Shape.Max.Y / (double)OpenPos.PerMetre, bottom = trigger.Shape.Min.Y / (double)OpenPos.PerMetre;
        double y = open.Map.Ground.Footing(x, z, top, bottom)?.Y ?? bottom + 1;
        return new Vector3((float)x, (float)y, (float)z);
    }

    // ------------------------------------------------------------------ the mount as a rig (plan 30 · FM13)

    private readonly MountRig openMount = new();

    /// <summary>
    /// The mount's frame and the rider placed on it (plan 30 · FM13; style guide, "Open world", "The mount"): the rig
    /// stepped by the frame's time with the body's stance, the ride form's model asked for (and its fellows ahead, so a
    /// change of form never waits), the rider's pose made a rider's and their root the seat's. Null and null on foot, and
    /// while the form's model is still being made (the rider is drawn standing at the feet meanwhile).
    /// </summary>
    private (OpenMountDraw? Mount, Matrix4x4? RiderRoot) OpenMountNow(OpenField open, Vector3 feet, float yaw, ref CharacterPose pose)
    {
        var body = open.Player.Body;
        int which = MountHere();
        var cling = body.Cling;
        float dt = openViewSettled ? openFrameSeconds : 0f;
        // (a mount whose model has jointed legs goes by its gaits, over the slope under it)
        float leg = 0f;
        var slope = Vector2.Zero;
        if (body.Mounted && !IsHeadless && openMount.Target is { } shown && PokemonModels.TryGet(shown, out var ridden) && ridden.Imported?.Legs is { } legs)
        {
            leg = legs.Reach * MountRig.MetresPerUnit(which);
            if (body.Grounded) slope = OpenFooting.SlopeUnder(open.Map.Ground, feet, yaw, 0.55f, 0.28f);
        }
        var frame = openMount.Step(dt, new MountInput(body.Mounted, which, body.Stance, feet, yaw, ((float)cling.X, (float)cling.Z), FrameClock.Now, slope, leg));
        if (frame is not { } f) return (null, null);
        if (IsHeadless) return (null, null);
        AskForTheRideForms(which);
        // (asked for again on every miss: a battle's or a warp's trim may have let it go since the ride began)
        if (!PokemonModels.TryGet(f.Form, out var model))
        {
            PokemonModels.Request(f.Form);
            return (null, null);
        }
        var rig = CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders);
        float rigScale = rig?.Scale ?? 1f;
        if (f.Seated > 0f)
        {
            pose.Riding = Riding.Mount;
            pose.RideStance = f.Stance;
            pose.RunBlend = f.RunBlend;
            pose.Running = false;
            pose.Astride = MountLooks.HalfWidth(model, f) / rigScale;
            // (the walk's own fields stand as the motion filled them: the rock of the ride is the mount's stride)
            pose.Walk = f.Pose.Walk;
            pose.WalkBlend = f.Pose.Moving;
            pose.RideGait = f.Pose.Gait?.Gait;
        }
        float saddle = rig != null ? GrownAnimation.SaddleOf(rig.Skeleton) * rigScale : 0.8f;
        var riderRoot = MountLooks.RiderRoot(model, f, saddle);
        ReinsInHand(rig, model, f, pose, riderRoot);
        var seat = MountLooks.SeatOf(model);
        openMountTold = $"{f.Form}: size {f.Scale:0.000} m a unit, flash {f.Flash:0.00}, the rider {(f.Seated >= 1f ? "seated" : $"{f.Seated:0.00} of the way to the seat")}, {f.Stance} (crouch {f.RunBlend:0.00}), seat {seat.Rest.Y * f.Scale:0.00} m up on its line {seat.Rest.Z:0.000}, half width {seat.HalfWidth * f.Scale:0.00} m, astride {pose.Astride:0.000}";
        return (new OpenMountDraw(model, MountLooks.Place(f, seat), f.Pose, f.Flash), riderRoot);
    }

    // ------------------------------------------------------------------ under the feet (2027-01-02)

    private readonly OpenTrail openTrail = new();
    private OpenMap? openTrailOn;
    private float openTrailPhase;
    private bool openTrailRode;

    /// <summary>The reins from the mount's bit to the rider's hands, as both are posed this frame.</summary>
    private void ReinsInHand(CharacterRig? rig, PokeModel model, in MountFrame frame, CharacterPose pose, Matrix4x4 riderRoot)
    {
        if (rig == null || frame.Seated < 1f || MountLooks.BitOf(model, frame) is not { } bit) return;
        rig.Animate(pose);
        Vector3 Hand(int bone) => Vector3.Transform(Vector3.Transform(rig.Skeleton[bone].Joint - new Vector3(0f, 0.03f, 0f), rig.Skin[bone]) * rig.Scale, riderRoot);
        float slack = 0.05f - 0.03f * Math.Clamp(frame.Pose.Gait?.Gait ?? 0f, 0f, 3f) / 3f;
        var left = Vector3.Normalize(Vector3.TransformNormal(Vector3.UnitX, frame.Turn)) * (0.11f * frame.Scale);
        OpenTrail.Rein(bit.Left, Hand(HumanBones.HandL), slack, left, openTrail.Reins);
        OpenTrail.Rein(bit.Right, Hand(HumanBones.HandR), slack, -left, openTrail.Reins);
    }

    /// <summary>
    /// The feet that came down this frame, the player's own or their mount's (style guide, "Open world", "Under the feet"):
    /// each raises what it stands on, leaves its print where the ground takes one and is heard. Only out in the field, at the
    /// frame's own pace.
    /// </summary>
    private void TheFeetComeDown(OpenField open, Vector3 feet, float yaw, in CharacterPose pose, OpenMountDraw? mount)
    {
        if (openTrailOn != open.Map)
        {
            openTrail.Clear();
            openTrailOn = open.Map;
        }
        var body = open.Player.Body;
        bool rides = mount?.Pose.Gait != null, walks = openMotion != null && !body.Mounted && !body.Cycling;
        if (body.Stance != OpenStance.Standing || !(rides || walks) || flow.State is not (GameState.Overworld or GameState.Dialogue)) return;
        float phase = rides ? openMount.Going.Phase : openMotion!.Cycle, was = openTrailPhase;
        openTrailPhase = phase;
        // (just got on or off: the two strides have nothing to do with one another)
        if (openTrailRode != rides) { openTrailRode = rides; return; }
        float went = phase - was;
        went -= MathF.Floor(went);
        float going = rides ? openMount.Going.Moving : openMotion!.WalkBlend;
        if (went <= 0f || went > 0.45f || going < 0.35f) return;
        bool Passed(float at)
        {
            float since = phase - at;
            return since - MathF.Floor(since) < went;
        }
        float speed = rides ? openMount.Going.Speed : openMotion!.Speed;
        void Down(float left, float ahead, float hard, bool hoof, float gain)
        {
            (float sin, float cos) = MathF.SinCos(yaw);
            var at = feet + new Vector3(cos * left + sin * ahead, 0f, -sin * left + cos * ahead);
            if (OpenFooting.HeightAt(open.Map.Ground, at.X, at.Z, feet.Y, MathF.Abs(ahead) + 0.2f) is { } y) at.Y = y;
            var water = open.Map.Ground.WaterAt(at.X, at.Z);
            bool shallows = water is { } surface && surface > at.Y + 0.03;
            if (shallows) at.Y = (float)water!.Value;
            var cover = open.Map.Ground.CoverUnder(at.X, at.Z, at.Y + 0.6, at.Y - 0.8);
            openTrail.Foot(at, yaw, speed, cover, shallows, rides ? openMount.Going.Slope : openMotion!.Slope, hard, hoof, FrameClock.Now);
            AudioManager.PlayStep(OpenTrail.SoundOf(cover, shallows, hoof), gain, Math.Clamp(left * 0.5f, -0.3f, 0.3f));
        }
        if (rides)
        {
            var gait = mount!.Pose.Gait!.Value;
            var shape = GaitShape.At(gait.Gait);
            float scale = MountRig.MetresPerUnit(MountHere());
            yaw = MathF.Atan2(mount.Root.M31, mount.Root.M33);
            foreach (var leg in mount.Model.Imported!.Legs!.Legs)
                if (Passed(LegRig.LandsAt(leg, shape)))
                {
                    var on = mount.Model.Imported.Legs.LandsOn(leg, gait) * scale;
                    Down(on.X, on.Y, Math.Clamp(0.14f + speed / 11f, 0f, 1f), true, Math.Clamp(0.35f + 0.06f * speed, 0.35f, 1f) * (leg.Hind ? 0.85f : 1f));
                }
            return;
        }
        float run = openMotion!.RunBlend, step = (GrownAnimation.WalkStance + (GrownAnimation.RunStance - GrownAnimation.WalkStance) * run) * openMotion.Stride / 2f;
        for (int side = 0; side < 2; side++)
            if (Passed(side * 0.5f)) Down(side == 0 ? 0.085f : -0.085f, step, 0.10f + 0.40f * run, false, 0.45f + 0.4f * run);
    }

    private int openMountAsked;
    private string? openMountTold;

    /// <summary>The mount's eight forms asked for once a mount is ridden, so the next form is made before it is wanted.</summary>
    private void AskForTheRideForms(int which)
    {
        if (openMountAsked == which) return;
        openMountAsked = which;
        foreach (var stance in new[] { OpenStance.Standing, OpenStance.Swimming, OpenStance.Gliding })
            foreach (bool ridden in new[] { false, true })
                if (MountRules.FormFor(which, stance, ridden) is { } form) PokemonModels.Request(form);
    }

    private static Vector3 V(OpenVec v) => new((float)v.X, (float)v.Y, (float)v.Z);

    /// <summary>The field's 3D scene this frame: the open map's where the player is in one, the grid's otherwise.</summary>
    private void RenderTheField()
    {
        // On the way into a battle on the land, or out of it, the picture is the battle's (plan 50 · IP3: a tool's switch)
        if (RenderTheWayOnTheLand()) return;
        if (flow.Open is { } open)
        {
            // The layers the console, a scenario or the harness turned on are the grid's and the open world's alike (plan 32 · OW10)
            OpenRendererNow.Layers = world.Layers;
            OpenRendererNow.LayerField = open;
            OpenRendererNow.Render(OpenSceneNow(open));
            return;
        }
        // Whose mouth is open is read as the frame is drawn, after the box's voice has moved on (plan 26 · V6)
        world.Talking = SpeakerNow();
        world.Saying = SayingNow();
        // A grown region's people are live rigs (plan 30 · FM3); everywhere else the sprites they always were
        world.GrownField = KitHere == Data.CharacterKit.Grown;
        // A talk under way (a box of text, a script): a grown player before the one they face stands back a little
        world.InTalk = flow.State == GameState.Dialogue || flow.Runner.IsRunning;
        // (a room of the plateau has the noon in its windows too, plan 46 · CP25)
        world.PlaceHour = NoonHolds ? HourHere : null;
        world.Render(flow.Map, flow.Player);
    }

    /// <summary>The field's picture composited into the 2D pass: the open map's or the grid's.</summary>
    private void DrawTheField(SceneRipple ripple = default)
    {
        // Over the whole canvas, where the window is another shape than 16:9 (rulings, "Other shapes of screen")
        if (flow.Open != null && openRenderer != null)
        {
            // (plan 46 · CP27) A scene's whole-picture effects in an open map: its ripple, and a burst's white flash over the
            // picture, as the grid's composite draws them (the effects' pieces in the world are the grid's alone)
            var own = world.Life.Ripple;
            if (Accessibility.ReduceMotion) ripple = default; // as the grid's composite (plan 12 · Q9)
            var wavers = ripple.Reach > own.Reach ? ripple : own;
            float flash = world.Life.Flash;
            Canvas2D.Draw((w, h) =>
            {
                openRenderer.DrawToScreen(w, h, wavers);
                if (flash > 0f) Raylib.DrawRectangle(0, 0, w, h, new Color(255, 255, 255, (int)(flash * 255f)));
            });
        }
        else Canvas2D.Draw((w, h) => world.DrawToScreen(w, h, ripple));
    }

    /// <summary>Where the player's middle is on the field's picture, in shares of it: the open map's or the grid's.</summary>
    private Vector2 FieldPlayerOnPicture => flow.Open != null && openRenderer != null ? openRenderer.PlayerOnPicture : world.PlayerOnPicture;

    internal sealed partial class Driver
    {
        /// <summary>The open map's orbit camera (plan 32 · OW8): the harness turns it to its four yaws.</summary>
        public OrbitCamera OpenCamera => game.openCamera;

        /// <summary>Whether rock is over the camera, and how far the cave's light is in.</summary>
        public OpenUnderRock OpenUnderRock => game.openUnderRock;

        /// <summary>The open renderer, once an open map has been drawn: what its last frame drew.</summary>
        public OpenRenderer? OpenRenderer => game.openRenderer;

        /// <summary>The open field's weather in place of its area's, or null for the area's.</summary>
        public FieldWeather? OpenWeather
        {
            get => game.OpenWeatherOverride;
            set => game.OpenWeatherOverride = value;
        }

        /// <summary>A camera placed by hand in place of the orbit camera's, or null for the orbit camera.</summary>
        public (Vector3 Eye, Vector3 Target)? OpenView
        {
            get => game.OpenViewOverride;
            set => game.OpenViewOverride = value;
        }

        /// <summary>
        /// Whether an open map of no region of the data (the harness's labs) is drawn and met in the field's season (plan
        /// 46 · CP16), or null for the region's own word; the season itself is the options' (<c>GameSettings.Season</c>).
        /// </summary>
        public bool? OpenSeasons
        {
            get => game.OpenSeasonsOverride;
            set => game.OpenSeasonsOverride = value;
        }

        /// <summary>The season the open map the player stands in is drawn in, or null.</summary>
        public Season? OpenSeasonHere => game.flow.Open is { } open ? game.SeasonOnOpen(open.Map) : null;

        /// <summary>The open map's weather where the player stands, as the renderer takes it.</summary>
        public FieldWeather OpenWeatherHere => game.flow.Open is { } open ? game.OpenWeatherHere(open) : FieldWeather.Clear;

        /// <summary>What the last frame drew of the mount and its rider (plan 30 · FM13), or null on foot.</summary>
        public string? MountTold => game.openMount.Target == null ? null : game.openMountTold;

        /// <summary>The form the mount's rig wants now, or null.</summary>
        public string? MountForm => game.openMount.Target;

        /// <summary>The player's look in the open world (the grown kit).</summary>
        public string OpenPlayerLook => GameEngine.OpenPlayerLook;

        /// <summary>
        /// The open view settled for a shot: the camera's arm let out whole where nothing holds it, the cave's share
        /// whole or nothing, and every chunk on the card at the level its ring wants, with the player's rig made.
        /// </summary>
        public void SettleOpenView()
        {
            if (game.flow.Open is not { } open || game.IsHeadless) return;
            game.openViewSettled = false;
            game.openCamera.Settle();
            CharacterModels.Get(GameEngine.OpenPlayerLook, game.renderContext.Shaders);
            var renderer = game.OpenRendererNow;
            var scene = game.OpenSceneNow(open);
            // Every figure's rig or model made now, so what a shot shows never waits on a background build (plan 32 · OW9)
            foreach (var figure in scene.Figures ?? Array.Empty<OpenFigure>())
                if (figure.Kind == OpenFigureKind.Person) CharacterModels.Get(figure.Look, game.renderContext.Shaders);
                else PokemonModels.Get(figure.Look);
            game.openCamera.Settle();
            renderer.Rings.Reset();
            renderer.Rings.Move(new OpenVec(scene.Feet.X, scene.Feet.Y, scene.Feet.Z));
            renderer.Stream.Use(open.Map, scene.Season);
            renderer.Stream.Settle(renderer.Rings, new OpenVec(scene.Feet.X, scene.Feet.Y, scene.Feet.Z));
            game.openViewSettled = false;
        }
    }
}
