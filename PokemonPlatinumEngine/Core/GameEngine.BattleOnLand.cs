using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;
using Raylib_cs;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// A battle met in an open map drawn on the land it was met on (plan 50 · IP2; rulings, "Battles on the land"): the
/// picture's alone. The battle is made as ever, on the ground its rules ask of the player's own feet, and the player's
/// body stays where it met the foe; what is new is that <see cref="Draw"/> shows it in the open renderer, the player and
/// the foe's trainer standing by their Pokémon there, instead of on a stage. <b>Nothing here is asked by
/// <see cref="Update"/> of the game, saved, hashed or recorded</b>, and only a tool turns it on (<see cref="BattlesOnTheLand"/>).
/// </summary>
public partial class GameEngine
{
    /// <summary>Whether battles met in the open maps are drawn on the land: a tool's switch until plan 50 · IP13 makes it an option.</summary>
    internal bool BattlesOnTheLand { get; set; }

    /// <summary>Where a battle's two met in an open map, and what the land made of it once it was asked.</summary>
    private sealed class LandMeeting
    {
        public required OpenMap Map { get; init; }
        public required OpenPos Player { get; init; }
        public required OpenPos Foe { get; init; }
        public required bool Afloat { get; init; }

        /// <summary>The trainer battled as they stand on the map, or null for a wild Pokémon.</summary>
        public OpenPerson? Trainer { get; init; }

        /// <summary>The battle it is of: no other is ever drawn on its ground.</summary>
        public BattleEngine? Battle { get; set; }

        /// <summary>The two who meet, where one of each in turns is what will be fought: the land is asked for them before there is a battle, and the way in needs no curtain (plan 50 · IP3). Null for the rest.</summary>
        public Pokemon? OwnShown { get; init; }
        public Pokemon? FoeShown { get; init; }

        /// <summary>Where the camera and the player's drawn feet were as the way in began, and whether the player was riding.</summary>
        public BattleShot? From { get; set; }
        public Vector3 Feet { get; set; }
        public bool Rode { get; set; }

        /// <summary>The finder's answer, asked for once; and the ground made of it, or null where the battle has its stage.</summary>
        public BattleSearch? Search { get; set; }
        public BattleLand? Ground { get; set; }
    }

    private LandMeeting? landMeeting;

    // Whether the battle on screen was last drawn on the land: what photo mode asks, which is no part of the picture
    private bool battleShownOnLand;

    // Where the wild Pokémon the player has just touched stood, until its battle is begun
    private OpenPos? openWildStood;

    private readonly List<OpenPerson> landStanding = new();
    private readonly List<Vector3> landWalkers = new();
    private readonly OpenUnderRock landUnderRock = new();

    /// <summary>
    /// The meeting of a battle about to begin, for its picture: where the player and the foe stand now, or null where no
    /// open map knows where the foe stood (a Pokémon a script brings, one on a rod), and the battle has its stage.
    /// </summary>
    private LandMeeting? MeetingOnTheLand(OpenPos? foe, OpenPerson? trainer = null, Pokemon? shown = null, Party? own = null) =>
        // (kept from here on, for the way in: the battle it is of is told of it behind the way's middle)
        landMeeting = flow.Open is { } open && foe is { } at && !flow.Hooked
            ? new LandMeeting
            {
                Map = open.Map, Player = open.Player.Pos, Foe = at, Afloat = open.Player.Body.Stance == OpenStance.Swimming, Trainer = trainer,
                FoeShown = shown, OwnShown = own?.Members.FirstOrDefault(p => !p.IsFainted && !p.IsEgg)
            }
            : null;

    /// <summary>Who of the open map a trainer about to be battled is, or null.</summary>
    private OpenPerson? OpenPersonOf(NPC npc) =>
        flow.Open == null ? null : openNpcs.FirstOrDefault(p => ReferenceEquals(p.Value, npc)).Key;

    /// <summary>A meeting given the battle made of it (behind the dark), or taken away from a battle that has none.</summary>
    private void SetTheBattleOnTheLand(LandMeeting? meeting)
    {
        if (meeting != null) meeting.Battle = flow.Battle;
        landMeeting = meeting;
        LetTheBodiesLead(flow.Battle);
    }

    /// <summary>
    /// A battle drawn on the land has its moves wait for the bodies that play them (plan 50 · IP4). With the switch off, and
    /// in a game with no window, nobody is asked and nothing waits.
    /// </summary>
    private void LetTheBodiesLead(BattleEngine? battle)
    {
        if (!BattlesOnTheLand || IsHeadless || battle == null || !ReferenceEquals(landMeeting?.Battle, battle)) return;
        battle.MoveLead = shows =>
        {
            if (BattleOnTheLand() is not { Ground: { } on } || shows.OfType<MoveShown>().FirstOrDefault() is not { } move) return 0f;
            var anim = battle.Anim;
            // (whoever has just come back into sight for this very move is still where it was out of it)
            var user = anim[move.From.Side, move.From.Slot];
            GoneWay? away = (user.Away || user.BackAge is >= 0f and < 0.1f) && user.AwayMove == move.Move ? BodyMotions.WayOf(user.AwayMove) : null;
            static float Tall(Pokemon p) => (float)BattleAsk.InField(p.Height * p.Scale);
            float lead = on.Actor.Begin(move, anim.Time, Tall(anim[BattleSide.Player, 0].Shown ?? battle.PlayerPokemon), Tall(anim[BattleSide.Enemy, 0].Shown ?? battle.EnemyPokemon), away,
                anim[move.To.Side, move.To.Slot].BehindDoll, battle.BlowsLanding);
            return new MoveLeadTime(lead, battle.BlowsLanding > 1 ? on.Actor.LastBegun?.Between ?? 0f : 0f);
        };
    }

    /// <summary>The crowns of the trees near a place, in the world.</summary>
    private static List<Vector3> CrownsNear(OpenMap map, BattlePlace place)
    {
        var found = new List<Vector3>();
        foreach (var tree in map.Trees)
        {
            double x = tree.X / (double)OpenPos.PerMetre, z = tree.Z / (double)OpenPos.PerMetre;
            if (Math.Abs(x - place.Middle.X) > 14 || Math.Abs(z - place.Middle.Z) > 14) continue;
            double y = tree.Y is { } foot ? foot / (double)OpenPos.PerMetre : place.Height(x, z);
            found.Add(new Vector3((float)x, (float)y + 3.2f * tree.Scale, (float)z));
        }
        return found;
    }

    /// <summary>A battle fought again stands where the first did.</summary>
    private void SetTheBattleOnTheLandAgain(BattleEngine lost)
    {
        if (landMeeting is not { } m || !ReferenceEquals(m.Battle, lost)) return;
        m.Battle = flow.Battle;
        LetTheBodiesLead(flow.Battle);
    }

    /// <summary>
    /// Whether a battle can be drawn on the land (plan 50 · IP2): one Pokémon a side, in turns, nobody beside the player,
    /// nothing with a ground of its own. The rest wait for IP11 and IP12 on their stages.
    /// </summary>
    internal static bool CanStandOnTheLand(BattleEngine battle) =>
        battle.Format == BattleFormat.Single && !battle.OnTheClock && battle.Kind == BattleKind.Normal && battle.Anim.PartnerTrainer == null && !battle.Anim.Royal;

    /// <summary>
    /// The meeting of the battle on screen where it is drawn on the land, or null for its stage. The finder is asked once,
    /// the first time the battle is drawn, and the answer kept: it is a function of the map and of where the two met.
    /// </summary>
    private LandMeeting? BattleOnTheLand()
    {
        if (!BattlesOnTheLand || IsHeadless || flow.Open is not { } open || flow.Battle is not { } battle) return null;
        if (landMeeting is not { } m || !ReferenceEquals(m.Battle, battle) || !ReferenceEquals(m.Map, open.Map)) return null;
        // (a stage of its own: the sky's, a star base's)
        if (!CanStandOnTheLand(battle) || battleRenderer.Arena.Kind is BattleArena.Sky or BattleArena.StarBase)
        {
            (m.Search, m.Ground) = (m.Search ?? new BattleSearch(), null);
            return null;
        }
        return AskTheLand(open, m, battle.PlayerPokemon, battle.EnemyPokemon) ? m : null;
    }

    /// <summary>Asks the finder for a meeting's place, once: whether there is one.</summary>
    private bool AskTheLand(OpenField open, LandMeeting m, Pokemon own, Pokemon foe)
    {
        if (m.Search != null) return m.Ground != null;
        var sun = Graphics.OpenWorld.OpenLook.Open(OpenPictureHour).Light.SunDirection;
        var standing = open.Map.PeopleNear(m.Player, 26 * OpenPos.PerMetre, landStanding).Where(p => p.Present && p != m.Trainer && p.Look != NPC.ItemBallType).Select(p => p.Pos).ToList();
        m.Search = BattleGround.Find(open.Map, new BattleAsk(m.Player, m.Foe, own.Height * own.Scale, foe.Height * foe.Scale)
        {
            OwnMayGrow = MayGrow(flow.Bag), FoeMayGrow = m.Trainer is { } grower && NpcOf(open.Map, grower).TrainerData is { } theirs && (theirs.DynamaxBand || theirs.MegaMaxBand),
            Afloat = m.Afloat, FoeHasTrainer = m.Trainer != null, Standing = standing, Sun = sun.Y > 0f ? new OpenVec(sun.X, sun.Y, sun.Z) : null
        });
        if (m.Search.Place is { } place)
            m.Ground = new BattleLand(place, open.Map.Ground, OpenWeatherHere(open), m.Trainer is { } person ? OpenLookOf(open.Map, person) : null, CrownsNear(open.Map, place))
            {
                FoeStood = m.Trainer == null ? V(OpenVec.Of(m.Foe)) : null, TrainerStood = m.Trainer is { } them ? V(OpenVec.Of(them.Pos)) : null
            };
        return m.Ground != null;
    }

    /// <summary>Whether the player has what lets a Pokémon of theirs Dynamax (plan 50 · IP11): their battles are fought where a giant has room.</summary>
    private static bool MayGrow(Inventory bag) =>
        new[] { BattleCore.DynamaxBandItem, BattleCore.MegaMaxBandItem }.Any(name => Data.ItemDatabase.Get(name) is { } band && bag.GetQuantity(band) > 0);

    // ------------------------------------------------------------------ the ways in and out (plan 50 · IP3)

    /// <summary>
    /// Whether the picture is on its way into a battle on the land or out of it with no curtain, and how far (decision 4).
    /// <b>The transition is the game's own, to the frame</b>: it takes the time it always took and runs what it always ran at
    /// its middle, and only what is drawn over it is another thing. A way with a show of its own (a band, a legendary's) keeps
    /// it; so do a loss, which closes to the dark, an evolution's scene, and every battle under REDUCE MOTION.
    /// </summary>
    private LandPassing LandWayNow()
    {
        if (!BattlesOnTheLand || IsHeadless || Accessibility.ReduceMotion || flow.Shown != GameState.Transition) return default;
        if (landMeeting is not { } m || flow.Open is not { } open || !ReferenceEquals(m.Map, open.Map)) return default;
        float shut = SceneTransition.OutSeconds(flow.Kind), whole = shut + SceneTransition.InSeconds(flow.Kind), at = flow.Closing ? flow.Clock : shut + flow.Clock;
        if (flow.After == GameState.Battle && flow.Before != GameState.Battle && SceneTransition.IsByPlace(flow.Kind))
        {
            bool stands = flow.Closing ? m.Battle == null && m is { OwnShown: { } own, FoeShown: { } foe } && AskTheLand(open, m, own, foe) : m.From != null && BattleOnTheLand() != null;
            return stands ? new LandPassing(LandPassage.In, at, whole, m.From ?? default) : default;
        }
        if (flow.Before == GameState.Battle && flow.After == GameState.Overworld && flow.Kind == TransitionKind.Fade && m.Ground != null
            && m.Battle is { Result: not (BattleResult.PlayerDefeat or BattleResult.None) } fought && ReferenceEquals(fought, flow.Battle))
        {
            var (eye, target) = openCamera.Place(open.Map.Ground, DrawnFeet(open), 0);
            return new LandPassing(LandPassage.Out, at, whole, Home: new BattleShot(eye, target, openCamera.RideLens(OrbitCamera.LensFor(world.Camera.Lens))));
        }
        return default;
    }

    /// <summary>Whether the land has the way in or out this frame: no curtain is drawn over it and none of the battle's boxes.</summary>
    private bool LandHasTheWay => LandWayNow().Way != LandPassage.None;

    /// <summary>
    /// The field's picture on the way: before the battle is made, the open field's own with its camera swinging in, the
    /// player and the foe walking to their places; after it is over, the battle's still, until the camera is home. False
    /// where the field is drawn as ever.
    /// </summary>
    private bool RenderTheWayOnTheLand()
    {
        var way = LandWayNow();
        if (way.Way == LandPassage.None || landMeeting is not { Ground: { } on } m || flow.Open is not { } open) return false;
        if (way.Way == LandPassage.Out)
        {
            RenderTheBattleOnTheLand(m);
            return true;
        }
        var scene = OpenSceneNow(open);
        if (m.From == null)
        {
            m.From = new BattleShot(new OpenVec(scene.Eye.X, scene.Eye.Y, scene.Eye.Z), new OpenVec(scene.Target.X, scene.Target.Y, scene.Target.Z), scene.Lens);
            (m.Feet, m.Rode) = (scene.Feet, open.Player.Body.Mounted || open.Player.Body.Cycling);
            way = way with { From = m.From.Value };
        }
        float Tall(Pokemon p) => (float)BattleAsk.InField(p.Height * p.Scale);
        var shot = BattleRenderer.LandSwing(on, way, Tall(m.OwnShown!), Tall(m.FoeShown!));
        // The player on their way to their place (riding, they are off their mount first), the foe or its trainer to theirs
        var pose = scene.Pose;
        var (feet, yaw) = m.Rode ? (scene.Feet, scene.Yaw) : PlayerOnTheLand(m, on, way, ref pose);
        FiguresRoundTheBattle(open, m);
        if (m.Trainer is { } person)
            openFigures.Add(new OpenFigure(OpenFigureKind.Person, "battle:trainer", OpenLookOf(open.Map, person),
                OnTheLand(on, Vector3.Lerp(on.TrainerStood!.Value, V(on.Place.FoeTrainer), way.Share)), (float)OpenYaw.Radians(person.Yaw)));
        else
        {
            var foe = m.FoeShown!;
            var at = OnTheLand(on, Vector3.Lerp(on.FoeStood!.Value, on.Frame.Foe, way.Share));
            var toward = way.Share < 0.92f && Vector3.Distance(on.FoeStood.Value, on.Frame.Foe) > 0.4f ? on.Frame.Foe - on.FoeStood.Value : on.Frame.Own - at;
            openFigures.Add(new OpenFigure(OpenFigureKind.Pokemon, "battle:foe", foe.LookName, at, MathF.Atan2(toward.X, toward.Z), Height: foe.Height * foe.Scale));
        }
        landWalkers.Clear();
        landWalkers.Add(feet);
        var renderer = OpenRendererNow;
        renderer.Layers = world.Layers;
        renderer.LayerField = open;
        renderer.Guest = new LandComing(on);
        try
        {
            renderer.Render(scene with { Eye = V(shot.Eye), Target = V(shot.Target), Lens = (float)shot.Lens, Feet = feet, Yaw = yaw, Pose = pose, Figures = openFigures, Walkers = landWalkers });
        }
        finally
        {
            renderer.Guest = null;
        }
        return true;
    }

    private static Vector3 OnTheLand(BattleLand on, Vector3 at)
    {
        at.Y = on.Frame.Height(at.X, at.Z);
        if (on.Place.Afloat) at.Y -= (float)OpenBody.SwimDepth;
        return at;
    }

    private GrownMotion? landMotion;
    private Vector3 landFeetWere;
    private float landClock;

    /// <summary>
    /// Where the player is drawn in a battle on the land and which way they face, their gait in <paramref name="pose"/>: by
    /// their Pokémon, but on the way in from where they stood, once it is over on the way back there, and got away from,
    /// running from it.
    /// The body the rules move has never left that spot.
    /// </summary>
    private (Vector3 Feet, float Yaw) PlayerOnTheLand(LandMeeting m, BattleLand on, in LandPassing way, ref CharacterPose pose)
    {
        var place = V(on.Place.Trainer);
        var home = V(DrawnFeet(flow.Open!));
        Vector3 at = place;
        float ran = m.Battle is { } fought ? BattleRenderer.LandRan(fought.Anim, way) : -1f;
        if (way.Way == LandPassage.In)
        {
            // (off the mount at the way's middle, and only then on their way)
            float shut = SceneTransition.OutSeconds(flow.Kind);
            float share = m.Rode ? LandWays.Smooth((way.Seconds - shut) / MathF.Max(0.01f, way.Whole - shut)) : way.Share;
            at = Vector3.Lerp(m.Feet, place, share);
        }
        // (away from the foe and past the camera; back where they stood once the picture has cut there)
        else if (ran >= 0f) at = way.HalfOut ? home : place - V(on.Place.Way) * LandWays.Ran(ran);
        else if (way.Way == LandPassage.Out) at = Vector3.Lerp(place, home, way.Share);
        var feet = OnTheLand(on, at);
        // Home, they are on the very ground they stood on
        if (Vector3.Distance(at with { Y = 0 }, home with { Y = 0 }) < 0.01f) feet = home;
        bool leaves = ran > 0f || way.Way == LandPassage.Out;
        float face = leaves ? (float)OpenYaw.Radians(flow.Open!.Player.Yaw) : MathF.Atan2(on.Frame.Foe.X - feet.X, on.Frame.Foe.Z - feet.Z);
        if (CharacterModels.TryGet(OpenPlayerLook, renderContext.Shaders) is not { Style.Kit: Data.CharacterKit.Grown } rig) return (feet, face);
        float now = (float)(FrameClock.Now % 3600.0), dt = Math.Clamp(now - landClock, 0f, 0.1f);
        landClock = now;
        if (landMotion == null || MathF.Abs(landMotion.Leg - GrownAnimation.LegsOf(rig.Skeleton).Length) > 1e-4f || Vector3.Distance(landFeetWere, feet) > 3f)
        {
            landMotion = GrownMotion.For(rig, way.Way == LandPassage.In ? (float)OpenYaw.Radians(flow.Open!.Player.Yaw) : face);
            landFeetWere = feet;
        }
        landMotion.Step(dt, FieldRigChoice.VelocityOf(landFeetWere, feet, dt, 1f), face);
        landFeetWere = feet;
        if (landMotion.WalkBlend > 0.02f || leaves || way.Way == LandPassage.In && way.Share < 0.9f)
        {
            pose.Ready = false;
            landMotion.Fill(ref pose);
        }
        return (feet, landMotion.Yaw);
    }

    /// <summary>
    /// The menu's camera turned by the player's hand (decision 6), read by the game's own window as the open camera is: the
    /// pad's right stick, and at the commands the shoulders, which the move cards have for the mask and the tale. Nothing of
    /// it is in the frame the rules are handed.
    /// </summary>
    private void TurnTheLandCameraByHand(InputFrame frame)
    {
        if (!BattlesOnTheLand || flow.State != GameState.Battle || battlePhoto != null || flow.Battle is not { } battle || battle.HUD.MenuState == BattleMenuState.Message) return;
        var stick = InputManager.ReadRightStick();
        double yaw = -stick.X * StickTurn, pitch = stick.Y * StickTip;
        if (battle.HUD.MenuState == BattleMenuState.Main)
            yaw -= ((frame.Actions.IsDown(GameAction.PageRight) ? 1 : 0) - (frame.Actions.IsDown(GameAction.PageLeft) ? 1 : 0)) * OrbitCamera.TurnRate;
        TurnTheLandCamera(yaw * frame.Dt, pitch * frame.Dt);
    }

    /// <summary>Turns the camera of the battle on the land at its menu, radians round and up; nothing on a stage or while a line is read.</summary>
    internal void TurnTheLandCamera(double yaw, double pitch)
    {
        if (yaw == 0 && pitch == 0 || flow.Battle is not { } battle || battle.HUD.MenuState == BattleMenuState.Message) return;
        BattleOnTheLand()?.Ground!.Director.Turn(yaw, pitch);
    }

    /// <summary>What the land is drawn with before there is a battle on it: nobody of the guest's own, and the undergrowth gone already from where they will stand.</summary>
    private sealed class LandComing(BattleLand on) : IOpenGuest
    {
        public LightRig Light(LightRig rig) => rig;
        public void Draw(RenderContext context, CharacterPass pass) { }
        public void Effects(RenderContext context, Camera3D camera) { }
        public bool Clears(Vector3 at) => on.IsKeptClear(at);
    }


    /// <summary>The battle on the land drawn into the scene target: the open field's own renderer, with the battle as its guest for the frame.</summary>
    private void RenderTheBattleOnTheLand(LandMeeting meeting)
    {
        var open = flow.Open!;
        var on = meeting.Ground!;
        var place = on.Place;
        var way = LandWayNow();
        // The player stands by their Pokémon, in the picture alone (a photo holds them as it holds the battle)
        float time = battlePhoto != null ? flow.Battle!.Anim.Time : (float)(FrameClock.Now % 3600.0);
        var pose = new CharacterPose { Time = time, Blink = time % 3.7f < 0.12f, Ready = true };
        var (feet, yaw) = PlayerOnTheLand(meeting, on, way, ref pose);
        var body = open.Player.Body;
        // (their mount or their bike with them, stood still: no time passes for the ride)
        bool settled = openViewSettled;
        openViewSettled = false;
        var (mount, riderRoot) = body.Mounted ? OpenMountNow(open, feet, yaw, ref pose) : (null, null);
        OpenBikeDraw? bike = null;
        if (body.Cycling && mount == null) (bike, riderRoot) = OpenBikeNow(open, feet, yaw, ref pose, riderRoot);
        openViewSettled = settled;
        var root = riderRoot ?? Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(feet);
        CharacterModels.Get(OpenPlayerLook, renderContext.Shaders);

        var picture = battleRenderer.PrepareOnTheLand(flow.Battle!, on, new LandPlayer(OpenPlayerLook, root, pose), way);
        var eye = new OpenVec(picture.Eye.X, picture.Eye.Y, picture.Eye.Z);
        landUnderRock.Settle(open.Map.Ground, eye);
        landWalkers.Clear();
        landWalkers.Add(feet);
        // (the grass parts round the bodies where they are, and not where they stand when nothing moves them)
        landWalkers.Add(battleRenderer.LandFeet(BattleSide.Player));
        landWalkers.Add(battleRenderer.LandFeet(BattleSide.Enemy));
        var scene = new OpenScene(open.Map, feet, yaw, picture.Pose, OpenPlayerLook, picture.Eye, picture.Target,
            battlePhoto?.Hour ?? OpenPictureHour, picture.Weather, (float)landUnderRock.Share, FrameClock.Now, place.Afloat && mount == null && bike == null, picture.Lens,
            FiguresRoundTheBattle(open, meeting), landWalkers, mount, riderRoot, OpenBeamsNow(open), openMood.Mood, (float)openMood.Share,
            SeasonOnOpen(open.Map), bike, OpenEffectsNow(), null, OpenThingsNow());
        var renderer = OpenRendererNow;
        renderer.Layers = world.Layers;
        renderer.LayerField = open;
        renderer.Guest = battleRenderer.GuestOnTheLand;
        try
        {
            renderer.Render(scene);
        }
        finally
        {
            renderer.Guest = null;
        }
    }

    /// <summary>
    /// Who else is in the picture of a battle on the land: the map's own figures but the trainer battled, who stands by
    /// their Pokémon, whoever of the team followed the player, and whoever would stand in the middle of it (a passer-by, a
    /// wild Pokémon: IP12 has them draw back).
    /// </summary>
    private IReadOnlyList<OpenFigure> FiguresRoundTheBattle(OpenField open, LandMeeting meeting)
    {
        var place = meeting.Ground!.Place;
        string? trainer = meeting.Trainer is { } p ? "person:" + p.Key : null;
        GatherOpenFigures(open);
        openFigures.RemoveAll(f =>
        {
            if (f.Key == trainer || f.Key == "follower" && f.Kind == OpenFigureKind.Pokemon) return true;
            if (f.Key.StartsWith("person:", StringComparison.Ordinal)) return false;
            // Within the ground the battle keeps clear, or before its camera
            double along = (f.Feet.X - place.Middle.X) * place.Way.X + (f.Feet.Z - place.Middle.Z) * place.Way.Z;
            double across = (f.Feet.X - place.Middle.X) * -place.Way.Z + (f.Feet.Z - place.Middle.Z) * place.Way.X;
            return Math.Abs(across) < place.HalfWidth + 1.6 && along > -place.Length / 2 - 8 && along < place.Length / 2 + 3;
        });
        return openFigures;
    }

    /// <summary>The picture of the battle on the land composited, its flash over it; the boxes come after, as over a stage.</summary>
    private void DrawTheBattleOnTheLand()
    {
        Canvas2D.Draw((w, h) => openRenderer!.DrawToScreen(w, h));
        battleRenderer.DrawLandFlash();
    }

    internal sealed partial class Driver
    {
        /// <summary>Whether the way into the battle or out of it is drawn on the land with no curtain (plan 50 · IP3), and how far through it is, 0 to 1.</summary>
        public (bool On, float Share) LandWay => game.LandWayNow() is { Way: not LandPassage.None } way ? (true, way.Seconds / way.Whole) : (false, 0f);

        /// <summary>The camera of the battle on the land turned at its menu, as the right stick turns it (radians).</summary>
        public void TurnTheLandCamera(double yaw, double pitch) => game.TurnTheLandCamera(yaw, pitch);

        /// <summary>Battles met in the open maps drawn on the land (plan 50 · IP2): off in every game, a tool's to turn on.</summary>
        public bool BattlesOnTheLand
        {
            get => game.BattlesOnTheLand;
            set => game.BattlesOnTheLand = value;
        }

        /// <summary>The ground the battle on screen is drawn on, or null on its stage; and what the finder said of it, or null where it wasn't asked.</summary>
        public BattleLand? BattleLand => game.BattleOnTheLand()?.Ground;
        public BattleSearch? BattleLandSearch => game.landMeeting is { } m && ReferenceEquals(m.Battle, game.flow.Battle) ? m.Search : null;

        /// <summary>A wild Pokémon met as one that stood at a place of the open map (plan 50 · IP2's shots), by the game's own way from there on.</summary>
        public void MeetWildAt(Pokemon wild, OpenPos at)
        {
            game.openWildStood = at;
            game.MeetWildPokemon(wild);
        }
    }
}
