using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core.Diagnostics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Carpathia's trials in the open field (plan 46 · CP21, CP22 and CP19; rulings, "Carpathia's trials in the open"): Vasile's
/// round-up (<see cref="FlockDrive"/>), Viorica's sledge run (<see cref="SledgeRide"/>), Nicoleta's boat course
/// (<see cref="BuoyCourse"/>) and Pavel's bell glide (<see cref="BellGlide"/>). A Leader's script puts the player on the trial's marker and sets its variable to under
/// way; the field begins it on its next frame, steps it after the player's every tick, and starts its won or lost script
/// at its end. While one is under way the field is the trial's: no wild Pokémon is met, no trainer looks, no trigger or
/// door is crossed, nobody is spoken to, the mount stays away and the game isn't saved; the Menu button gives it up.
/// </summary>
public partial class GameEngine
{
    private FlockDrive? flock;
    private SledgeRide? sledge;
    private SledgeRide? sledgeSeen;
    private BuoyCourse? buoys, buoysSeen;
    private BellGlide? bells, bellsSeen;

    // Somebody who came down off the towers taken back up behind the dark: nothing else of the glide goes on meanwhile
    private bool backUpTheTower;

    // What the picture shows of it: the drive itself, and once it is over the lambs where they stand while its end is told
    private FlockDrive? flockSeen;

    /// <summary>Whether a trial has the open field now.</summary>
    private bool TrialUnderWay => flock != null || sledge != null || buoys != null || bells != null;

    /// <summary>Whether the player is on Viorica's sledge.</summary>
    internal bool OnTheSledge => sledge != null;

    /// <summary>Whether a trial carries the player, whose way is then its own: the sledge, the skiff, the wing while it is open.</summary>
    private bool CarriedByTheTrial => sledge != null || buoys != null || bells is { Flying: true };

    /// <summary>A trial its Leader's script has set under way, begun: the field's wild Pokémon gone from it, its looks asked for.</summary>
    private void BeginATrial(OpenField field)
    {
        if (TrialUnderWay) return;
        if (flow.Story.Var(SledgeRide.Var) == SledgeRide.Under)
        {
            // Off down the path as the player was put down facing
            double yaw = OpenYaw.Radians(field.Player.Yaw);
            sledgeSeen = sledge = new SledgeRide(Math.Sin(yaw), Math.Cos(yaw));
            field.Player.Body.Carried = 0;
            field.Follower = null;
            field.Wild.Clear();
            Log.Info($"Viorica's sledge run begins: {SledgeRide.Gates.Count} gates, {SledgeRide.Seconds} s.");
            return;
        }
        if (flow.Story.Var(BuoyCourse.Var) == BuoyCourse.Under)
        {
            double yaw = OpenYaw.Radians(field.Player.Yaw);
            buoysSeen = buoys = new BuoyCourse(Math.Sin(yaw), Math.Cos(yaw));
            field.Follower = null;
            field.Wild.Clear();
            Log.Info($"Nicoleta's boat course begins: {BuoyCourse.Buoys.Count} buoys, {BuoyCourse.Seconds} s.");
            return;
        }
        if (flow.Story.Var(BellGlide.Var) == BellGlide.Under)
        {
            double yaw = OpenYaw.Radians(field.Player.Yaw);
            bellsSeen = bells = new BellGlide(Math.Sin(yaw), Math.Cos(yaw));
            backUpTheTower = false;
            field.Follower = null;
            field.Wild.Clear();
            // (Pavel's own bell, struck as the player goes: its hum is the glide's clock)
            RingTheTower(0);
            Log.Info($"Pavel's bell glide begins: {BellGlide.Bells} bells, {BellGlide.Seconds} s.");
            return;
        }
        if (flow.Story.Var(FlockDrive.Var) != FlockDrive.Under) return;
        flockSeen = flock = new FlockDrive(field.Map.Ground);
        field.Wild.Clear();
        Log.Info($"Vasile's round-up begins: {FlockDrive.Count} lambs, {FlockDrive.Seconds} s.");
        if (IsHeadless) return;
        PokemonModels.Request(FlockDrive.Species);
        PokemonModels.Request(CartPony);
        CharacterModels.Preload(new[] { DroverLook });
    }

    /// <summary>A trial's frame before its ticks: the Menu button gives it up.</summary>
    private void KeepTheTrial()
    {
        if (!InputManager.IsActionPressed(GameAction.Menu)) return;
        flock?.GiveUp();
        sledge?.GiveUp();
        buoys?.GiveUp();
        bells?.GiveUp();
    }

    /// <summary>
    /// The open field's frame under a trial: the player walked by the stick as ever, the trial stepped after every tick,
    /// and nothing else of the field asked.
    /// </summary>
    private void RunTheTrial(OpenField field, float dt, bool waited)
    {
        field.PeopleMayWander = !PeopleStayPut;
        field.WildMayAct = false;
        LetTheOpenPeopleGo(field);
        var stick = InputManager.GetStick();
        bool run = InputManager.IsActionDown(GameAction.Run) != Settings.Autorun;
        var input = new OpenInput(stick.X, stick.Y, run);
        // What the trial lets the body do, for as long as it lasts, whatever the story has granted and nothing it hasn't:
        // the boat its water, the wing its air (the field's own grants are worked out again on its next frame)
        field.Grants = buoys != null ? BuoyCourse.Grants : bells != null ? BellGlide.Grants : MovementGrants.None;
        TakeThemBackUp(field);
        // (the button is the frame's first tick's alone, as on any frame of the field)
        bool jump = bells != null && (waited || InputManager.IsActionPressed(GameAction.Confirm));
        // (what carries the player is steered tick by tick, and the body goes where it takes it)
        field.Run(dt, f =>
        {
            var tick = jump ? input with { Jump = true } : input;
            jump = false;
            var body = f.Player.Body;
            return sledge is { } ride ? ride.Steer(body, tick) : buoys is { } course ? course.Steer(body, tick)
                : bells is not { } glide ? tick : backUpTheTower ? OpenInput.None : glide.Steer(body, tick);
        }, TrialTick);
        jumpWaits = jump && bells != null;
        // (what is crossed under a trial is no crossing once it is over)
        openCrossings.Settle(field.Map, field.Player.Pos);
        ComeToTheOpenArea(field);
    }

    /// <summary>A tick of the trial after the player's; true at its end, which starts its script and ends the frame's walking.</summary>
    private bool TrialTick(OpenField field)
    {
        if (sledge is { } ride) return SledgeTick(field, ride);
        if (buoys is { } course) return BuoyTick(field, course);
        if (bells is { } glide) return BellTick(field, glide);
        if (flock is not { } drive) return false;
        var at = field.Player.Pos;
        // (running is what the feet do, not what the button says: a stick at rest runs at nobody)
        double pace = Math.Sqrt(at.GroundDistanceSquared(field.Player.Before)) / OpenPos.PerMetre * OpenClock.TicksPerSecond;
        drive.Tick(at, pace > (OpenBody.WalkSpeed + OpenBody.RunSpeed) / 2);
        if (drive.CameHome) { if (PokemonDatabase.Get(FlockDrive.Species) is { } lamb) AudioManager.PlayCry(lamb); }
        if (drive.Startled) AudioManager.PlaySound("exclaim");
        if (!drive.Over) return false;
        flock = null;
        Log.Info($"Vasile's round-up ends {(drive.Won ? "won" : "lost")}: {drive.Home} home, {drive.SecondsLeft} s left.");
        StartScript(drive.Won ? FlockDrive.WonScript : FlockDrive.LostScript, file: FlockDrive.File);
        return true;
    }

    /// <summary>A tick of the sledge run, after the body has gone where it took it.</summary>
    private bool SledgeTick(OpenField field, SledgeRide ride)
    {
        ride.After(field.Player.Before, field.Player.Pos, field.Player.Body);
        if (ride.Passed) AudioManager.PlaySound("select");
        if (ride.Struck) AudioManager.PlaySound("bump");
        if (!ride.Over) return false;
        OffTheSledge();
        Log.Info($"Viorica's sledge run ends {(ride.Won ? "won" : "lost")}: gate {ride.Next}, {ride.SecondsLeft} s left, {ride.Bumps} walls.");
        StartScript(ride.Won ? SledgeRide.WonScript : SledgeRide.LostScript, file: SledgeRide.File);
        return true;
    }

    /// <summary>A tick of the boat course, after the body has gone where the boat took it.</summary>
    private bool BuoyTick(OpenField field, BuoyCourse course)
    {
        // (heard as it steered, before the body went)
        bool struck = course.Struck;
        course.After(field.Player.Before, field.Player.Pos, field.Player.Body);
        // (the boat's nose is where it is headed, whatever the ebb does with it: the camera follows that)
        field.Player.Body.Face(OpenTriangles.YawOf(course.Hx, course.Hz));
        if (course.Passed) AudioManager.PlaySound("select");
        if (struck || course.Struck) AudioManager.PlaySound("bump");
        if (!course.Over) return false;
        buoys = null;
        field.Player.Body.Carried = null;
        Log.Info($"Nicoleta's boat course ends {(course.Won ? "won" : "lost")}: buoy {course.Next}, {course.SecondsLeft} s left, {course.Bumps} bumps.");
        StartScript(course.Won ? BuoyCourse.WonScript : BuoyCourse.LostScript, file: BuoyCourse.File);
        return true;
    }

    /// <summary>A tick of the bell glide, after the body's: a bell rung, a fall to be taken back up from, its end.</summary>
    private bool BellTick(OpenField field, BellGlide glide)
    {
        if (backUpTheTower) return false;
        glide.After(field.Player.Pos, field.Player.Body);
        if (glide.RangNow > 0) RingTheTower(glide.RangNow);
        // (not with the clock run out on the same tick: the dark would be asked for after the end had looked for it)
        if (glide.TakeBack && !glide.Over)
        {
            backUpTheTower = true;
            flow.ScriptFade.To(true, 0.25f);
        }
        if (!glide.Over) return false;
        bells = null;
        backUpTheTower = false;
        if (flow.ScriptFade.Level > 0f) flow.ScriptFade.To(false, 0.25f);
        (field.Player.Body.Carried, field.Player.Body.Lift) = (null, 0);
        Log.Info($"Pavel's bell glide ends {(glide.Won ? "won" : "lost")}: {glide.Rung} bells, {glide.SecondsLeft} s left, {glide.Falls} falls.");
        StartScript(glide.Won ? BellGlide.WonScript : BellGlide.LostScript, file: BellGlide.File);
        return true;
    }

    /// <summary>Somebody who came down off the towers, once it is dark: put on the last tower rung, facing the next, and the picture opened again.</summary>
    private void TakeThemBackUp(OpenField field)
    {
        if (!backUpTheTower || bells is not { } glide || flow.ScriptFade.IsMoving) return;
        backUpTheTower = false;
        var tower = glide.Last;
        var (wx, wz) = glide.WayOn;
        int yaw = OpenTriangles.YawOf(wx, wz);
        field.Player.Place(OpenPos.FromMetres(tower.X, tower.Deck, tower.Z), yaw);
        BeginTheOpenCamera(yaw);
        flow.ScriptFade.To(false, 0.3f);
    }

    /// <summary>The ride over: the body its own again (the picture keeps the rider kneeling while the end is told, before the way back to the gym).</summary>
    private void OffTheSledge()
    {
        if (sledge == null) return;
        sledge = null;
        if (flow.Open is { } field) field.Player.Body.Carried = null;
    }

    /// <summary>
    /// No trial under way: a field begun or a save taken up. One that was is nothing begun, since none is ever saved: its
    /// Leader gives it again.
    /// </summary>
    private void ForgetTheTrial()
    {
        flock = flockSeen = null;
        sledge = sledgeSeen = null;
        buoys = buoysSeen = null;
        bells = bellsSeen = null;
        if (backUpTheTower) flow.ScriptFade.Clear();
        backUpTheTower = false;
        rang.Clear();
        if (flow.Story.Var(FlockDrive.Var) == FlockDrive.Under) flow.Story.SetVar(FlockDrive.Var, 0);
        if (flow.Story.Var(BuoyCourse.Var) == BuoyCourse.Under)
        {
            flow.Story.SetVar(BuoyCourse.Var, 0);
            flow.Story.Unset(BuoyCourse.WatchesFlag);
        }
        if (flow.Story.Var(BellGlide.Var) == BellGlide.Under)
        {
            flow.Story.SetVar(BellGlide.Var, 0);
            flow.Story.Unset(BellGlide.WatchesFlag);
        }
        if (flow.Story.Var(SledgeRide.Var) != SledgeRide.Under) return;
        flow.Story.SetVar(SledgeRide.Var, 0);
        flow.Story.Unset(SledgeRide.WatchesFlag);
    }

    // ------------------------------------------------------------------ the picture

    private static string CartPony => MountRules.SpeciesOf(MountRules.Hutulmare)!;
    private static string DroverLook => CharacterStyle.InKit(CharacterStyles.Default.CharacterFor("shepherd"), CharacterKit.Grown);

    private readonly List<OpenThingDraw> openThings = new();

    /// <summary>The trial's figures (<see cref="GatherOpenFigures"/>): the lambs, and each cart's pony and the drover who walks beside it.</summary>
    private void GatherTrialFigures()
    {
        if (!TrialUnderWay && !ScriptRunning) (flockSeen, sledgeSeen, buoysSeen, bellsSeen) = (null, null, null, null);
        // (a trial its script has set under way is seen while the script's last words are still on: nobody swims beside a boat)
        if (ScriptRunning && !TrialUnderWay && flow.Open is { } field)
        {
            double yaw = OpenYaw.Radians(field.Player.Yaw);
            if (flow.Story.Var(BuoyCourse.Var) == BuoyCourse.Under) buoysSeen ??= new BuoyCourse(Math.Sin(yaw), Math.Cos(yaw));
            if (flow.Story.Var(BellGlide.Var) == BellGlide.Under) bellsSeen ??= new BellGlide(Math.Sin(yaw), Math.Cos(yaw));
        }
        if (flockSeen is not { } drive) return;
        foreach (var lamb in drive.Lambs)
            openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, "flock:" + lamb.Id, FlockDrive.Species, Feet(lamb.Pos), (float)OpenYaw.Radians(lamb.Yaw),
                lamb.Bolting > FlockDrive.BoltTicks * 2 / 3, HeightOf(FlockDrive.Species)));
        for (int i = 0; i < drive.Carts.Count; i++)
        {
            var cart = drive.Carts[i];
            float yaw = (float)OpenYaw.Radians(cart.Yaw);
            var pony = Feet(cart.Pony);
            openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, "cart:" + i, CartPony, pony, yaw, Height: HeightOf(CartPony)));
            // (at the pony's head, on its left, on the ground as the pony has it)
            var beside = pony + new Vector3(MathF.Cos(yaw), 0, -MathF.Sin(yaw)) * 0.95f;
            openFigures.Add(new OpenFigure(OpenFigureKind.Person, "drover:" + i, DroverLook, beside, yaw));
        }
    }

    /// <summary>The trial's things (<see cref="OpenScene.Things"/>): the carts; null while there are none.</summary>
    private IReadOnlyList<OpenThingDraw>? OpenThingsNow()
    {
        openThings.Clear();
        if (IsHeadless) return null;
        if (flockSeen is { } drive)
            foreach (var cart in drive.Carts) OpenThings.Cart(openThings, Feet(cart.Wagon), Feet(cart.Pony), (float)cart.Rolled);
        if (sledgeSeen is { } ride)
        {
            if (sledgeRoot is { } root) OpenThings.Sledge(openThings, root);
            for (int i = 0; i < SledgeRide.Gates.Count; i++)
            {
                // (a gate behind is dark again)
                var gate = SledgeRide.Gates[i];
                foreach (int side in new[] { -1, 1 })
                {
                    double x = gate.X - gate.WayZ * gate.Half * side, z = gate.Z + gate.WayX * gate.Half * side;
                    double y = flow.Open?.Map.Ground.Footing(x, z, gate.Y + 4, gate.Y - 6)?.Y ?? gate.Y;
                    OpenThings.GatePole(openThings, new Vector3((float)x, (float)y, (float)z), MathF.Atan2((float)gate.WayX, (float)gate.WayZ), lit: i == ride.Next);
                }
            }
        }
        SkiffAndBuoys();
        WingBellsAndBirds();
        TheVarcolacOnTheRoof();
        TheMinesThings();
        return openThings.Count == 0 ? null : openThings;
    }

    // Where the sledge stands under its rider this frame
    private Matrix4x4? sledgeRoot;

    /// <summary>
    /// The sledge's frame and its rider kneeling on it (style guide, "The trials in the open"): turned the way it goes,
    /// tipped by its slope and leant into its turn. The root it was given with no sledge, in a headless game, or until the
    /// rider's rig is made.
    /// </summary>
    private Matrix4x4? RiderOnTheSledge(Vector3 feet, ref CharacterPose pose, Matrix4x4? root)
    {
        sledgeRoot = null;
        if (sledgeSeen is not { } ride || IsHeadless) return root;
        sledgeRoot = Matrix4x4.CreateRotationZ((float)ride.Lean * 0.16f) * Matrix4x4.CreateRotationX(-MathF.Atan((float)ride.Rise))
            * Matrix4x4.CreateRotationY(MathF.Atan2((float)ride.Hx, (float)ride.Hz)) * Matrix4x4.CreateTranslation(feet);
        pose.Riding = Riding.Surf;
        pose.Running = false;
        pose.RunBlend = 0f;
        pose.WalkBlend = 0f;
        return Matrix4x4.CreateTranslation(0, OpenThings.SledgeDeck, OpenThings.SledgeSeat) * sledgeRoot;
    }

    // ---- Nicoleta's skiff (CP19)

    // The skiff's frame this frame, the same with no heel (its wash lies flat), and its sail's angle, eased
    private Matrix4x4? skiffRoot;
    private Matrix4x4 skiffLevel;
    private float skiffSheet;

    /// <summary>
    /// The skiff's frame and its sailor sitting in its stern (style guide, "The trials in the open"): on the water over the
    /// swimming body's feet, turned the way it heads, rocked by the harbour and heeled out of its turn. The root it was given
    /// with no course, or in a headless game.
    /// </summary>
    private Matrix4x4? SailorInTheSkiff(Vector3 feet, ref CharacterPose pose, Matrix4x4? root)
    {
        skiffRoot = null;
        if (buoysSeen is not { } course || IsHeadless) return root;
        float t = (float)(FrameClock.Now % 3600.0), way = (float)(course.Speed / BuoyCourse.Fastest);
        float yaw = MathF.Atan2((float)course.Hx, (float)course.Hz);
        var on = feet + new Vector3(0, (float)OpenBody.SwimDepth + 0.03f * MathF.Sin(t * 1.5f), 0);
        skiffLevel = Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(on);
        skiffRoot = Matrix4x4.CreateRotationZ((float)course.Heel * 0.22f + 0.03f * MathF.Sin(t * 1.2f))
            * Matrix4x4.CreateRotationX(-0.05f * way + 0.02f * MathF.Sin(t * 1.9f)) * skiffLevel;
        // The boom swings to the lee side: the land's wind blows out to sea (east), and it lies as near down it as it can
        float lee = Math.Clamp(MathF.Atan2(-(float)course.Hz, -(float)course.Hx) * 0.8f, -1.05f, 1.05f);
        skiffSheet += (lee - skiffSheet) * MathF.Min(1f, openFrameSeconds * 3.5f);
        pose.Stance = Overworld.Stance.Sit;
        float scale = CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is { } rig ? rig.Scale : 1f;
        pose.Seat = (OpenThings.SkiffSeat - SkiffFloor) / scale;
        pose.Running = false;
        pose.RunBlend = 0f;
        pose.WalkBlend = 0f;
        return Matrix4x4.CreateTranslation(0, SkiffFloor, OpenThings.SkiffSailor) * skiffRoot;
    }

    /// <summary>How high the skiff's floor boards are over the water, in metres.</summary>
    private const float SkiffFloor = 0.07f;

    /// <summary>The course's buoys, the next one alight, and the skiff.</summary>
    private void SkiffAndBuoys()
    {
        if (buoysSeen is not { } course) return;
        if (skiffRoot is { } root) OpenThings.Skiff(openThings, root, skiffLevel, skiffSheet, (float)(course.Speed / BuoyCourse.Fastest));
        for (int i = 0; i < BuoyCourse.Buoys.Count; i++)
        {
            var b = BuoyCourse.Buoys[i];
            float y = (float)(flow.Open?.Map.Ground.WaterAt(b.X, b.Z) ?? 0);
            OpenThings.Buoy(openThings, new Vector3((float)b.X, y, (float)b.Z), new Vector2((float)b.Arrow.X, (float)b.Arrow.Z), i == course.Next, FrameClock.Now);
        }
    }

    // ---- Pavel's wing and the towers' bells (CP19)

    /// <summary>When each tower's bell was last rung, by the frame clock (what it swings by).</summary>
    private readonly Dictionary<int, double> rang = new();

    private Matrix4x4? wingRoot;

    private void RingTheTower(int tower)
    {
        rang[tower] = FrameClock.Now;
        AudioManager.PlaySound("tower_bell");
    }

    /// <summary>
    /// The wing's frame and its flier hung under it (style guide, "The trials in the open"): laid forward, turned the way it
    /// flies and banked into its turn. The root it was given while the wing is shut, or in a headless game.
    /// </summary>
    private Matrix4x4? FlierUnderTheWing(OpenField open, Vector3 feet, ref CharacterPose pose, Matrix4x4? root)
    {
        wingRoot = null;
        if (bells is not { Flying: true } glide || open.Player.Body.Stance != OpenStance.Gliding || IsHeadless) return root;
        if (CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is not { } rig) return root;
        float hip = rig.Skeleton[HumanBones.Hips].Joint.Y * rig.Scale, shoulder = rig.Skeleton[HumanBones.UpperArmL].Joint.Y * rig.Scale;
        float rising = glide.Rising ? -0.10f : 0.06f;
        var way = Matrix4x4.CreateRotationZ(-(float)glide.Bank * 0.5f) * Matrix4x4.CreateRotationY(MathF.Atan2((float)glide.Hx, (float)glide.Hz))
            * Matrix4x4.CreateTranslation(feet + new Vector3(0, 0.85f, 0));
        // (the flier's hips under the wing's keel, their shoulders ahead by the back's length)
        const float laid = 1.38f;
        wingRoot = Matrix4x4.CreateRotationX(rising) * Matrix4x4.CreateTranslation(0, 0.10f, (shoulder - hip) * MathF.Sin(laid)) * way;
        pose.Riding = Riding.Wing;
        pose.Running = false;
        pose.RunBlend = 0f;
        pose.WalkBlend = 0f;
        return Matrix4x4.CreateTranslation(0, -hip, 0) * Matrix4x4.CreateRotationX(laid) * way;
    }

    /// <summary>
    /// The bells of the reed towers near the player, which hang there whether anybody flies or not, stirring in the wind and
    /// swinging when rung; and under the glide the wing, the pennon on the tower that is next and the birds in the warm air
    /// on the way to it and to the one after.
    /// </summary>
    private void WingBellsAndBirds()
    {
        if (flow.Open is not { } field) return;
        var here = Feet(field.Player.Pos);
        double now = FrameClock.Now;
        foreach (var m in field.Map.Monuments)
        {
            if (m.Kind != OpenMonumentKind.ReedTower) continue;
            var deck = new Vector3((m.Box.Min.X + m.Box.Max.X) / 2000f, m.Box.Max.Y / 1000f - OpenMonumentArt.ReedTowerHead, (m.Box.Min.Z + m.Box.Max.Z) / 2000f);
            if (Vector3.DistanceSquared(deck, here) > 260f * 260f) continue;
            float swing = 0.05f * MathF.Sin((float)(now % 3600.0) * 1.3f + deck.X);
            foreach (var (tower, at) in rang)
            {
                var t = BellGlide.Towers[tower];
                if (Math.Abs(t.X - deck.X) > 1 || Math.Abs(t.Z - deck.Z) > 1) continue;
                float age = (float)(now - at);
                if (age is >= 0f and < 12f) swing += 0.85f * MathF.Exp(-age * 0.45f) * MathF.Sin(age * 4.6f);
            }
            OpenThings.Bell(openThings, deck + OpenMonumentArt.ReedTowerBell, swing);
        }
        if (bellsSeen is not { } glide) return;
        if (wingRoot is { } root) OpenThings.Wing(openThings, root);
        if (glide.Won) return;
        var next = BellGlide.Towers[glide.Next];
        OpenThings.Pennon(openThings, new Vector3((float)next.X + 2.35f, (float)next.Deck, (float)next.Z + 2.35f), now);
        for (int i = glide.Next - 1; i < Math.Min(glide.Next + 1, BellGlide.Warm.Count); i++)
        {
            var w = BellGlide.Warm[i];
            OpenThings.Birds(openThings, new Vector3((float)w.X, 1f, (float)w.Z), (float)w.Radius, (float)BellGlide.Ceiling, now);
        }
    }

    /// <summary>The trial's corner: how far it has come, and its clock.</summary>
    private void DrawTheTrial()
    {
        if (flow.Open == null) return;
        if (flock is { } drive) ModernUi.TrialCount(VirtualWidth, Text.Of("field.trial.fold"), drive.Home, FlockDrive.Count, drive.SecondsLeft);
        if (sledge is { } ride) ModernUi.TrialCount(VirtualWidth, Text.Of("field.trial.gates"), ride.Next, SledgeRide.Gates.Count, ride.SecondsLeft, late: 10);
        if (buoys is { } course) ModernUi.TrialCount(VirtualWidth, Text.Of("field.trial.buoys"), course.Next, BuoyCourse.Buoys.Count, course.SecondsLeft, late: 15);
        if (bells is { } glide) ModernUi.TrialCount(VirtualWidth, Text.Of("field.trial.bells"), glide.Rung, BellGlide.Bells, glide.SecondsLeft);
    }

    internal sealed partial class Driver
    {
        /// <summary>Vasile's round-up under way (plan 46 · CP21), or null.</summary>
        public FlockDrive? Flock => game.flock;

        /// <summary>Viorica's sledge run under way (plan 46 · CP22), or null.</summary>
        public SledgeRide? Sledge => game.sledge;

        /// <summary>Nicoleta's boat course under way (plan 46 · CP19), or null.</summary>
        public BuoyCourse? Buoys => game.buoys;

        /// <summary>Pavel's bell glide under way (plan 46 · CP19), or null, and whether a fall is being taken back up from.</summary>
        public BellGlide? Bells => game.bells;
        public bool BackUpTheTower => game.backUpTheTower;
    }
}
