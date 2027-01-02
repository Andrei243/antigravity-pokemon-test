using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Which shot a battle on the land is seen from: its director's (plan 50 · IP3), or, for a tool, the menu's or the one from the side throughout.</summary>
internal enum BattleLandShot { Directed, Menu, Side }

/// <summary>
/// The ground one battle on the land is drawn on (plan 50 · IP2): the finder's place, the frame that carries the battle
/// onto it, and its camera. Made once, as the two meet.
/// </summary>
internal sealed class BattleLand
{
    private readonly OpenGround ground;
    private readonly Dictionary<(int, int), LandGround> grounds = new();

    /// <param name="trees">The crowns of the trees near, in the world, whose leaves a heavy blow brings down.</param>
    public BattleLand(BattlePlace place, OpenGround ground, FieldWeather weather, string? trainer = null, IReadOnlyList<Vector3>? trees = null)
    {
        this.ground = ground;
        (Trainer, Place, Weather) = (trainer, place, weather);
        Frame = BattleFrame.Of(place);
        Director = new LandDirector(place, ground);
        Touch = new LandTouch(Frame, GroundAt, trees);
        Actor = new BattleActor(Frame, Touch);
    }

    /// <summary>The bodies that really move, and what the land does back (plan 50 · IP4).</summary>
    public BattleActor Actor { get; }
    public LandTouch Touch { get; }

    /// <summary>The ground itself, the giants worked out for who has stood here, the cues the land has answered and when its own weather went (plan 50 · IP11).</summary>
    public OpenGround Ground => ground;
    public Dictionary<(BattleSide, string, float), LandGiant> Giants { get; } = new();
    public HashSet<EffectCue> Answered { get; } = new();
    public float WeatherWent { get; set; }

    /// <summary>What the land is at a column of the world, by its cover, asked once for each half metre.</summary>
    public LandGround GroundAt(float x, float z)
    {
        if (Place.Afloat) return LandGround.Water;
        var cell = ((int)MathF.Floor(x * 2f), (int)MathF.Floor(z * 2f));
        if (grounds.TryGetValue(cell, out var known)) return known;
        double y = Place.Height(x, z);
        return grounds[cell] = ground.WaterAt(x, z) is { } water && water > y + 0.04 ? LandGround.Water : KindOf(ground.CoverUnder(x, z, y + 0.8, y - 0.8));
    }

    /// <summary>What a cover is to what falls on it; a box stood on (a floor, a stair) is stone.</summary>
    internal static LandGround KindOf(OpenCover? cover) => cover switch
    {
        OpenCover.Snow => LandGround.Snow,
        OpenCover.Sand => LandGround.Sand,
        OpenCover.Path or OpenCover.Mud => LandGround.Earth,
        OpenCover.Grass or OpenCover.GrassLight or OpenCover.GrassDeep or OpenCover.Highland => LandGround.Grass,
        _ => LandGround.Stone
    };

    /// <summary>The look the foe's trainer has where they stand on the map, or null for the battle's own.</summary>
    public string? Trainer { get; }

    public BattlePlace Place { get; }
    public BattleFrame Frame { get; }

    /// <summary>The weather the land has where the battle is fought, which goes on falling on it until the battle's own is another.</summary>
    public FieldWeather Weather { get; }

    /// <summary>Whether a move has put the land's own weather away.</summary>
    public bool WeatherGone { get; set; }

    /// <summary>The camera (plan 50 · IP3).</summary>
    public LandDirector Director { get; }

    /// <summary>Where the foe and its trainer stood as they were met, in the world, from where the way in has them walk to their places; null where nobody is seen to.</summary>
    public Vector3? FoeStood { get; init; }
    public Vector3? TrainerStood { get; init; }

    private (LandPassage Way, bool Clear)? swung;

    /// <summary>Whether the camera's whole way on a swing is clear: asked once for the way in and once for the way out.</summary>
    public bool SwingIsClear(LandPassage way, BattleShot from, BattleShot to, OpenVec about)
    {
        if (swung is not { } known || known.Way != way) swung = known = (way, BattleShots.SwingIsClear(ground, Place.Houses, from, to, about));
        return known.Clear;
    }

    /// <summary>How the foe's trainer moves on the way in.</summary>
    public GrownMotion? TrainerMotion { get; set; }

    /// <summary>
    /// Whether undergrowth is left out at a place: within <see cref="BattleRenderer.LandClearing"/> of the line, and in the
    /// lane the menu's camera looks down, from the first moment of the way in to the last of the way out. The lane of the
    /// shot on screen is kept clear beside it, so a bush further off can go as the camera cuts to where it stood in the way.
    /// </summary>
    public bool IsKeptClear(Vector3 at) => Off(at, Frame.Own, Frame.Foe) < BattleRenderer.LandClearing
        || Off(at, Frame.Own - Vector3.Normalize(Frame.Foe - Frame.Own) * 9f, Frame.Own) < BattleRenderer.LandLane + 1f;

    /// <summary>How far a place is from a line along the ground, metres.</summary>
    public static float Off(Vector3 at, Vector3 from, Vector3 to)
    {
        Vector2 p = new(at.X, at.Z), a = new(from.X, from.Z), ab = new Vector2(to.X, to.Z) - a;
        float t = Math.Clamp(Vector2.Dot(p - a, ab) / MathF.Max(1e-4f, ab.LengthSquared()), 0f, 1f);
        return Vector2.Distance(p, a + ab * t);
    }

    private (BattleLandShot Kind, float Own, float Foe, BattleShot Shot)? kept;

    /// <summary>A tool's shot for two heights, let down onto the land: worked out again only as the shot or who stands there changes.</summary>
    public BattleShot Shot(BattleLandShot kind, float own, float foe)
    {
        if (kept is { } k && k.Kind == kind && k.Own == own && k.Foe == foe) return k.Shot;
        var shot = kind == BattleLandShot.Side ? BattleShots.SideAt(Place, ground, own, foe) : BattleShots.MenuAt(Place, ground, own, foe);
        kept = (kind, own, foe, shot);
        return shot;
    }
}

/// <summary>The player as the open field draws them in a battle on the land: their look, where they stand (or sit) and their pose there.</summary>
internal readonly record struct LandPlayer(string Look, Matrix4x4 Root, CharacterPose Pose);

/// <summary>What the open field's picture takes from a battle on the land: the camera, the player's pose, the weather that falls.</summary>
internal readonly record struct LandPicture(Vector3 Eye, Vector3 Target, float Lens, CharacterPose Pose, FieldWeather Weather);

/// <summary>
/// A battle of turns drawn on the land it was met on (plan 50 · IP2; style guide, "A battle on the land"), as the open
/// renderer's guest: the land, its light, its shadows, its water, the sky and the player are the open field's own, and the
/// Pokémon, the foe's trainer, the balls and the effects are drawn into its passes. Everything is worked out in the
/// battle's own space and carried over by one <see cref="BattleFrame"/>. The rules, the log and the boxes are today's, and
/// a battle on a stage goes through none of it. Nothing in the game asks for it yet: only a tool's switch does
/// (<c>GameEngine.BattlesOnTheLand</c>).
/// </summary>
public sealed partial class BattleRenderer
{
    /// <summary>How near the two's line no undergrowth is drawn, and how near the camera's way to it: a bush is taller than most who fight here.</summary>
    internal const float LandClearing = 4.5f, LandLane = 1.8f;

    private BattleLand? land;
    private BattleEngine? landBattle;
    private readonly FxList landFx = new();
    private readonly List<LyingQuad> landLying = new();
    private readonly float[] landTurns = new float[2];
    private LandGuest? landGuest;

    /// <summary>Which shot a battle on the land is seen from: a tool's to set.</summary>
    internal BattleLandShot LandShot { get; set; }

    // Where each side's Pokémon stands now in the battle's own space, the way it goes while it walks there (or none), how
    // far it has walked and how large it is; and how old the recall is that takes the player's own off the field at the end
    private readonly Vector3[] landSpot = new Vector3[2];
    private readonly Vector3?[] landHeading = new Vector3?[2];
    private readonly float[] landWalked = new float[2], landSize = new float[2];
    private float landRecall = -1f, landTime, landMotionAt;
    private LandPassing landPassing;

    /// <summary>How many quads and ribbons of the last frame's effects stood over the land, and how many lay on it.</summary>
    internal (int Standing, int Lying) LandQuads => (landFx.Count, landLying.Count);

    /// <summary>The last frame's effects as they stand in the world, for a tool's checks.</summary>
    internal FxList LandWorldFx => landFx;

    /// <summary>How tall a Pokémon stands in a battle on the land (decision 2).</summary>
    private static float LandHeight(Pokemon p) => (float)BattleAsk.InField(p.Height * p.Scale);

    /// <summary>
    /// A frame of a battle on the land worked out: where everybody stands, the camera, the effects, the balls. What it
    /// returns is for the open field's scene, which is then drawn with this battle as its guest (<see cref="GuestOnTheLand"/>).
    /// </summary>
    internal LandPicture PrepareOnTheLand(BattleEngine battle, BattleLand on, LandPlayer player, LandPassing passing = default)
    {
        context.EnsureLoaded();
        var anim = battle.Anim;
        float seconds = ReferenceEquals(landBattle, battle) && ReferenceEquals(land, on) ? Math.Clamp(anim.Time - landTime, 0f, 0.1f) : 0f;
        (landTime, landPassing) = (anim.Time, passing);
        (land, landBattle) = (on, battle);
        // (the stage's director begins afresh if the battle ever goes back to it)
        lastBattle = null;
        Split = null;
        context.FreeSplit();
        var frame = on.Frame;

        // Where the two stand and how big they are, for the effects
        for (int side = 0; side < 2; side++)
        {
            var s = (BattleSide)side;
            var v = anim[s, 0];
            float height = 1f, half = 0f;
            // (past the way out's middle the game has let the foe's model go, and there is nobody there to see)
            if (v.Shown is { } shown && !(passing.HalfOut && s == BattleSide.Enemy))
            {
                var model = PokemonModels.Get(shown.LookName);
                float small = LandSmall(v, s);
                half = PokemonSprites.Framing(model, SpriteView.Front, PokemonSprites.Size).HalfWidth * small / MathF.Max(0.05f, model.Height);
                (landTall[side], landHalf[side]) = (LandGrows(on, v, s, model, small, half), half);
                landHalf[side] *= landTall[side] / small;
                height = small;
            }
            else LandIsSmall(on, s, 1f);
            if (DollOf(v) is { Visible: true } doll) height = height * doll.PokemonGrow + LandDoll * (1f - doll.PokemonGrow);
            on.Actor.Measure(s, v.Shown is { } there && !(passing.HalfOut && s == BattleSide.Enemy) ? SizeOf(there, height, half) : ActorSize.Typical(height));
            // Whoever has come in has done nothing yet, and what its place was doing is over
            if (v.SendOutAge >= 0f || v.RecallAge >= 0f || v.CaptureAge >= 0f) on.Actor.Clear(s);
            LandLeaves(on, v, s);
            // The effects go by where the body is, not by where it stands when it does nothing
            var body = landBodies[side] = on.Actor.Of(s, anim.Time);
            for (int slot = 0; slot < BattleAnimator.MostSlots; slot++) places.Set(s, slot, body.Hidden ? frame.Feet(s) : on.Actor.Rooted(s, anim.Time, body.Feet), height, half);
        }
        places.Fuller = MathF.Min(3f, 1f + 0.16f * frame.Length);
        LandPlacesOfGiants(on, anim, atItsFeet: true);

        LandWalks(anim, on, passing);

        // The camera, for whoever stands there now
        float ownTall = landGiants[0] != null ? landSmall[0] : LandHeight(anim[BattleSide.Player, 0].Shown ?? battle.PlayerPokemon), foeTall = landGiants[1] != null ? landSmall[1] : LandHeight(anim[BattleSide.Enemy, 0].Shown ?? battle.EnemyPokemon);
        var shot = Photo != null ? LandShotOf(Photo.Shot)
            : LandShot != BattleLandShot.Directed ? on.Shot(LandShot, ownTall, foeTall)
            : passing.Way != LandPassage.None ? LandSwing(on, passing, ownTall, foeTall, LandRan(anim, passing) >= 0f)
            : on.Director.Update(new LandMoment(anim, places, ownTall, foeTall, battle.HUD.MenuState != BattleMenuState.Message, (anim.EnemyTrainer ?? anim.EnemyTrainerLook) != null, seconds, on.Actor));
        var (eye, target) = (Metres(shot.Eye), Metres(shot.Target));
        camera = new Camera3D(eye, target, Vector3.UnitY, Canvas2D.Layout.FovYFor((float)shot.Lens), CameraProjection.Perspective);
        var seenFrom = frame.Local(eye);
        foreach (var s in new[] { BattleSide.Player, BattleSide.Enemy })
            landTurns[(int)s] = YawOf(seenFrom - frame.Feet(s)) - YawOf(BattleStage.CameraPosition - SpotOnStage(s));

        // The land's own weather is the battle's as long as the battle has the same
        // (which it says a moment after it has begun, so nothing in the air yet puts nothing away)
        var own = Weathers.InBattle(on.Weather);
        if (own != BattleWeather.None && !SameSky(anim.Weather, own) && (anim.Weather != BattleWeather.None || SameSky(anim.FadingWeather, own)) && !on.WeatherGone) (on.WeatherGone, on.WeatherWent) = (true, anim.Time);

        fx.Clear();
        LandEffects(anim, on);
        StageLit = StageLights.Of(anim);
        LandTrainers(anim, on, ref player);
        LandBalls(anim, frame, player);
        landFx.Clear();
        landLying.Clear();
        frame.Carry(fx, landFx, landLying);
        // (what a recipe has under the platform, the platform hid; the land's own depth would only hide half of it)
        landFx.Quads.RemoveAll(q => q.Center.Y < frame.Height(q.Center.X, q.Center.Z) - q.Size);
        landThings.Clear();
        on.Touch.Emit(anim.Time, landFx, landLying, landThings);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            if (on.Actor.ActOf(side, anim.Time) is { } thrower)
            {
                LandLances.Solid(thrower, anim.Time, places, frame, landThings);
                LandWonders.Solids(thrower, anim.Time, landBodies[(int)side], on.Actor.SizeOf(side), places, frame, landThings);
            }
        if (on.Touch.WaveAt(anim.Time) is { } wave)
            LandSolids.Spray(landFx, frame, frame.Feet(wave.Act.Side), BattleActor.Toward(wave.Act.Side), BattleActor.Across(wave.Act.Side), wave.Front, wave.High, wave.Share, anim.Time, wave.Act.Seed, WaveTint.Of(wave.Act));

        float shake = ((anim.ShakeAge >= 0f ? (1f - anim.ShakeAge / 0.4f) * anim.ShakeStrength : 0f) + MathF.Max(fx.Shake, on.Actor.ShakeAt(anim.Time))) * Accessibility.Motion;
        if (shake > 0f && Photo == null)
        {
            var off = new Vector3(MathF.Sin(anim.Time * 71f), MathF.Sin(anim.Time * 83f + 1f), MathF.Sin(anim.Time * 59f + 2f)) * 0.05f * MathF.Min(shake, 1.5f);
            eye += off;
            target += off * 0.7f;
            camera = camera with { Position = eye, Target = target };
        }
        if (passing.HalfOut) landLying.Clear();
        landRelics.Clear();
        if (!passing.HalfOut) LandField.Solids(anim.FieldLook, anim.Time, landStands[0], landStands[1], frame, landRelics);
        return new LandPicture(eye, target, (float)shot.Lens, player.Pose, LandOwnWeather(on) <= 0f ? FieldWeather.Clear : on.Weather);
    }

    // ------------------------------------------------------------------ the bodies (plan 50 · IP4)

    private readonly ActorBody[] landBodies = new ActorBody[2];
    private readonly bool[] landGone = new bool[2];
    private readonly List<LandSolid> landThings = new();

    /// <summary>Where a side's body is on the land this frame.</summary>
    internal Vector3 LandFeet(BattleSide side) => land!.Frame.World(landBodies[(int)side].Hidden ? land.Frame.Feet(side) : landBodies[(int)side].Feet);

    /// <summary>The solids of the last frame, for a tool's checks.</summary>
    internal IReadOnlyList<LandSolid> LandThings => landThings;

    private static ActorSize SizeOf(Pokemon p, float tall, float half)
    {
        var model = PokemonModels.Get(p.LookName);
        return new ActorSize(tall, half, MathF.Min(model.Reach * tall / MathF.Max(0.05f, model.Height), tall * 1.6f), model.Imported is { Named: not null } rig ? rig.NamedPlan : model.Plan, model.Hovers);
    }

    /// <summary>One that goes under the ground for its move's turn leaves a mouth in the land and its clods.</summary>
    private void LandLeaves(BattleLand on, CombatantView v, BattleSide side)
    {
        bool gone = v.Away;
        if (gone && !landGone[(int)side] && v.AwayAge >= 0f && BodyMotions.WayOf(v.AwayMove) == GoneWay.Under)
        {
            float went = v.AwayAge > 0f ? landTime - v.AwayAge : landTime;
            if (v.AwayMove == "Dive") on.Touch.Pool(on.Frame.Feet(side), on.Actor.SizeOf(side), went, 4001 + (int)side);
            else on.Touch.Hole(on.Frame.Feet(side), on.Actor.SizeOf(side), went, 4001 + (int)side);
        }
        landGone[(int)side] = gone;
    }

    // ------------------------------------------------------------------ the ways in and out (plan 50 · IP3)

    /// <summary>
    /// The camera on the way in, swinging from behind the player to the menu's shot, and on the way out back again; never under
    /// the land between. Where a wall or a house stands in its way it is a cut instead: on the way in at once, so that the
    /// two are seen walking to their places, and half way on the way out.
    /// </summary>
    internal static BattleShot LandSwing(BattleLand on, in LandPassing passing, float ownTall, float foeTall, bool ran = false)
    {
        BattleShot from, to;
        float share;
        if (passing.Way == LandPassage.In)
        {
            (from, to, share) = (passing.From, on.Director.Menu(ownTall, foeTall), LandWays.Swung(passing));
            on.Director.Put(to);
        }
        else (from, to, share) = (on.Director.Current, passing.Home, passing.Share);
        var about = BattleShots.TurnedAbout(on.Place.Own, on.Place.Foe);
        if (share is <= 0f or >= 1f) return share <= 0f ? from : to;
        // (got away from, the player has run out of the picture: it is a cut to where they stand again)
        if (ran || !on.SwingIsClear(passing.Way, from, to, about)) return passing.Way == LandPassage.In || passing.HalfOut ? to : from;
        var shot = BattleShots.Swing(from, to, about, share);
        return shot with { Eye = shot.Eye with { Y = Math.Max(shot.Eye.Y, on.Frame.Height((float)shot.Eye.X, (float)shot.Eye.Z) + 0.3) } };
    }

    /// <summary>How long ago the player got away, seconds, or less than nought: hurried on over the way out, so a line read on at once leaves nobody half gone.</summary>
    internal static float LandRan(BattleAnimator anim, in LandPassing passing) =>
        anim.Closing is { Kind: BattleClosing.Ran } ? anim.ClosingAge + (passing.Way == LandPassage.Out ? passing.Seconds * 3f : 0f) : -1f;

    /// <summary>
    /// Where the two stand this frame: at their places, but on the way in, when the foe comes from where it was met; and once
    /// the player has got away, when it looks after them, turns and goes. The player's own is called back as they leave.
    /// </summary>
    private void LandWalks(BattleAnimator anim, BattleLand on, in LandPassing passing)
    {
        var frame = on.Frame;
        for (int side = 0; side < 2; side++) (landSpot[side], landHeading[side], landWalked[side], landSize[side]) = (frame.Feet((BattleSide)side), null, 0f, 1f);
        const int foe = (int)BattleSide.Enemy;
        if (passing.Way == LandPassage.In && on.FoeStood is { } stood)
        {
            var from = frame.Local(stood with { Y = frame.Height(stood.X, stood.Z) }) with { Y = BattleFrame.Floor };
            var way = landSpot[foe] - from;
            float far = way.Length(), share = passing.Share;
            landWalked[foe] = far * share;
            if (far > 0.4f && share < 0.92f) landHeading[foe] = way / far;
            landSpot[foe] = from + way * share;
        }
        float ran = LandRan(anim, passing);
        if (ran >= 0f)
        {
            var (far, size) = LandWays.Off(ran);
            landSpot[foe] -= BattleFrame.StageBack * far;
            landWalked[foe] = far;
            landSize[foe] = passing.HalfOut ? 0f : size;
            if (far > 0f) landHeading[foe] = -BattleFrame.StageBack;
        }
        var own = anim[BattleSide.Player, 0];
        landRecall = !own.Present || own.RecallAge >= 0f || own.FaintAge >= 0f ? -1f
            : ran >= 0f ? ran
            : passing.Way == LandPassage.Out ? passing.Seconds / MathF.Max(0.01f, passing.Whole) * BattleAnimator.RecallTime : -1f;
    }

    /// <summary>A photo of the battle on the land begun from the shot on screen: turned round what the shot is of, and never put under the land or into a wall.</summary>
    internal BattlePhotoView? LandPhoto(OpenGround ground)
    {
        if (land is not { } on) return null;
        var (eye, target) = (camera.Position, camera.Target);
        float lens = (float)on.Director.Current.Lens;
        // (the menu's looks past the two: it is turned round the point of its line nearest their middle)
        var middle = Metres(BattleShots.TurnedAbout(on.Place.Own, on.Place.Foe));
        var way = Vector3.Normalize(target - eye);
        var pivot = on.Director.Subject == LandSubject.Menu ? eye + way * MathF.Max(1f, Vector3.Dot(middle - eye, way)) : target;
        return new BattlePhotoView(new CameraShot(eye, target, lens), pivot, (at, about) =>
        {
            var shot = new BattleShot(new OpenVec(at.X, at.Y, at.Z), new OpenVec(about.X, about.Y, about.Z), lens);
            return Metres(BattleShots.LetDown(ground, on.Place.Height, on.Place.Houses, shot, shot.Target).Shot.Eye);
        });
    }

    private static BattleShot LandShotOf(CameraShot shot) =>
        new(new OpenVec(shot.Position.X, shot.Position.Y, shot.Position.Z), new OpenVec(shot.Target.X, shot.Target.Y, shot.Target.Z), shot.Fov);

    private static Vector3 Metres(OpenVec v) => new((float)v.X, (float)v.Y, (float)v.Z);

    /// <summary>Whether two weathers of battles are one on the land: hail and snow are, whichever the rules make of it.</summary>
    private static bool SameSky(BattleWeather a, BattleWeather b)
    {
        static BattleWeather One(BattleWeather w) => w == BattleWeather.Snow ? BattleWeather.Hail : w;
        return One(a) == One(b);
    }

    /// <summary>The battle prepared last as the open renderer's guest.</summary>
    internal IOpenGuest GuestOnTheLand => landGuest ??= new LandGuest(this);

    /// <summary>The flash over the picture of a battle on the land, over the whole canvas.</summary>
    internal void DrawLandFlash()
    {
        if (fx.Flash > 0.004f)
            Canvas2D.Draw((w, h) => Raylib.DrawRectangle(0, 0, w, h, new Color(fx.FlashColor.R, fx.FlashColor.G, fx.FlashColor.B, (byte)(255 * fx.Flash))));
    }

    // ------------------------------------------------------------------ effects

    /// <summary>How tall a Substitute's doll stands on the land, metres.</summary>
    private const float LandDoll = 0.8f;

    /// <summary>The effects of the moment in the battle's own space: the recipes as they are, from where the two stand.</summary>
    private void LandEffects(BattleAnimator anim, BattleLand on)
    {
        var frame = on.Frame;
        foreach (var cue in anim.Cues)
        {
            aside.Clear();
            // (a weather comes over the whole field, wherever the two stand on it)
            if (cue.Kind == CueKind.Weather)
            {
                // (rain, hail and snow come out of the whole sky here, and need no gust of the stage's over the one place)
                if (cue.Weather is BattleWeather.Rain or BattleWeather.HeavyRain or BattleWeather.Hail or BattleWeather.Snow or BattleWeather.StrongWinds) continue;
                MoveFx.Play(cue, stagePlaces, aside);
                Bring(null, all: true);
                continue;
            }
            var act = cue.Kind == CueKind.Move && !cue.Charging && !cue.Arriving ? on.Actor.ActOf(cue.FromSide, anim.Time) is { } its && its.Move == cue.Move ? its : null : null;
            // (a wave goes over the land itself: the recipe's own little one gives way to it, and only its blow is left)
            if (act?.Stage is { Bare: true }) MoveFx.Blow(cue, places, aside);
            else if (cue.Kind == CueKind.Move && !cue.OnSelf && !cue.Arriving && !cue.Charging && !cue.MaxMove && !cue.ZMove && MoveStaging.CallOf(cue.Move) == CalledUp.Wave) MoveFx.Blow(cue, places, aside);
            else
            {
                MoveFx.Play(act?.Stage is { AtFoe: true } ? LandBlows.AtTheFoe(cue) : cue, places, aside);
                // (the stage's picture of a foot or a fist stands in for the limb that strikes here)
                if (act != null)
                {
                    aside.Quads.RemoveAll(q => LandBlows.StandsFor(act, q.Shape));
                    LandBlows.NotYet(act, cue.ShownAge, places, aside);
                }
            }
            // (water has no cracks in it)
            if (on.Place.Afloat) aside.Quads.RemoveAll(q => q.Shape == FxShape.Crack);
            // What is drawn at the foe for the stage's one camera is turned to this one
            // (what lies down over the whole field is turned about nobody)
            if (act is { Way: ActWay.Self, Stage: { Whole: true } }) Bring(null, all: true);
            else if (act != null && LandBlows.Faces(act) && cue.FromSide != cue.ToSide) Bring(cue.ToSide, all: false);
            else Bring(cue.FromSide == cue.ToSide ? cue.FromSide : null, all: cue.FromSide != cue.ToSide || act?.Stage is { Wide: true });
        }
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
            if (on.Actor.ActOf(side, anim.Time) is { } act)
            {
                // Each blow after the first bursts as the first did, and what reaches over the land is drawn over it
                aside.Clear();
                LandBlows.Again(act, anim.Time, places, aside);
                Bring(side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player, all: false);
                LandBlows.Lashes(act, anim.Time, places, BattleActor.Across(side), fx);
                LandBlows.Funnel(act, anim.Time, places, fx);
                LandBlast.Emit(act, anim.Time, places, fx);
                LandLances.Emit(act, anim.Time, places, fx);
                LandWonders.Emit(act, anim.Time, places, fx);
                LandBlows.Wreath(act, anim.Time, landBodies[(int)side], on.Actor.SizeOf(side), fx);
            }
        // The marks about each body, seen as the stage's camera sees them there
        LandAnswers(on, anim);
        LandPlacesOfGiants(on, anim, atItsFeet: false);
        aside.Clear();
        MoveFx.Conditions(anim, places, aside);
        MoveFx.Giants(anim, places, aside);
        MoveFx.Totems(anim, places, aside);
        Bring(null, all: false);

        LandStorm(anim);
        TaleFx.Emit(anim, places, true, fx);
        // What falls out of the sky is the open world's own (IOpenGuest.Called); the sun's motes and the fog's banks are the stage's
        if (anim.FadingWeather is BattleWeather.Sun or BattleWeather.HarshSun or BattleWeather.Fog && LandCallsIt(on, anim.FadingWeather))
            ArenaFx.Weather(anim.FadingWeather, BattleAnimator.WeatherFadeTime, anim.Time, stagePlaces, fx, anim.FadingStrength * LandStays);
        if (anim.Weather is BattleWeather.Sun or BattleWeather.HarshSun or BattleWeather.Fog && LandCallsIt(on, anim.Weather))
            ArenaFx.Weather(anim.Weather, anim.WeatherAge, anim.Time, stagePlaces, fx, LandStays);
        LandLasts(anim, on);
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var v = anim[side, 0];
            if (v.Substitute != null && v.FaintAge < 0f) SubstituteDoll.Effects(v.Substitute, LandDollFeet(frame, side), LandDoll, fx);
        }
    }

    /// <summary>
    /// What was drawn aside, into the frame's effects. A move that goes from one to the other goes as it is
    /// (<paramref name="all"/>); a mark about one body is turned about it, so that what the recipe put before it for the
    /// stage's camera is before it for this one: about <paramref name="body"/>, or with none, about whichever is nearer.
    /// What a move cast on oneself draws at the other (Imprison) stays where the other is.
    /// </summary>
    private void Bring(BattleSide? body, bool all)
    {
        var own = places.Feet(BattleSide.Player, 0);
        var foe = places.Feet(BattleSide.Enemy, 0);
        BattleSide? Of(Vector3 p)
        {
            if (all) return null;
            float a = new Vector2(p.X - own.X, p.Z - own.Z).LengthSquared(), b = new Vector2(p.X - foe.X, p.Z - foe.Z).LengthSquared();
            var nearer = a <= b ? BattleSide.Player : BattleSide.Enemy;
            return body == null || body == nearer ? nearer : null;
        }
        Vector3 Turned(Vector3 p, BattleSide side, out Matrix4x4 turn)
        {
            turn = Matrix4x4.CreateRotationY(landTurns[(int)side]);
            var about = side == BattleSide.Player ? own : foe;
            return about + Vector3.TransformNormal(p - about, turn);
        }
        foreach (var quad in aside.Quads)
        {
            var q = quad;
            if (Of(q.Center) is { } side)
            {
                q.Center = Turned(q.Center, side, out var turn);
                if (q.Along != Vector3.Zero) q.Along = Vector3.TransformNormal(q.Along, turn);
                if (q.Normal != Vector3.Zero)
                {
                    if (MathF.Abs(q.Normal.Y) > 0.9f) q.Rotation += landTurns[(int)side] * MathF.Sign(q.Normal.Y);
                    q.Normal = Vector3.TransformNormal(q.Normal, turn);
                }
            }
            fx.Quads.Add(q);
        }
        foreach (var r in aside.Ribbons)
            fx.Ribbons.Add(Of(r.Points[0]) is not { } side ? r
                : new FxRibbon { Points = Array.ConvertAll(r.Points, p => Turned(p, side, out _)), Width = r.Width, Color = r.Color, Blend = r.Blend, Shape = r.Shape, Depth = r.Depth });
        fx.ScreenFlash(aside.FlashColor, aside.Flash);
        fx.Shake = Math.Max(fx.Shake, aside.Shake);
    }

    // ------------------------------------------------------------------ the trainers and their balls

    /// <summary>The foe's trainer where they stand behind their Pokémon, and the player's arm as they throw: the player is the open field's to draw.</summary>
    private void LandTrainers(BattleAnimator anim, BattleLand on, ref LandPlayer player)
    {
        trainers.Clear();
        var pose = player.Pose;
        LiveThrow(ref pose, anim[BattleSide.Player, 0]);
        if (anim.Ball is { } ball && ball.Age - BattleAnimator.BallReleaseTime + CharacterAnimation.ThrowRelease is >= 0f and < 0.9f and var arm)
        {
            pose.Ready = false;
            pose.Emote = Emote.Throw;
            pose.EmoteTime = arm;
        }
        LandCalls(ref pose, anim, BattleSide.Player);
        // How it went is in the player's face
        if (anim.Closing is { Kind: not BattleClosing.Ran } closing && closing.Start <= anim.Time)
        {
            pose.Ready = false;
            pose.Expression = CharacterAnimation.ExpressionOf(closing.Kind == BattleClosing.Lost ? Overworld.Mood.Sad : Overworld.Mood.Happy);
        }
        player = player with { Pose = pose };

        if ((anim.EnemyTrainer ?? anim.EnemyTrainerLook) is not { } inBattle) return;
        // (as they are dressed on the map, where they were a moment ago)
        string theirs = on.Trainer ?? inBattle;
        var feet = Metres(on.Place.FoeTrainer);
        float yaw = YawOf(on.Frame.Own - feet), time = anim.Time + 1.3f;
        // (to their place on the way in, and back to where they stand on the map on the way out)
        bool walks = landPassing.Way != LandPassage.None && on.TrainerStood != null;
        if (walks) feet = Vector3.Lerp(on.TrainerStood!.Value, feet, landPassing.Way == LandPassage.In ? landPassing.Share : 1f - landPassing.Share);
        feet.Y = on.Frame.Height(feet.X, feet.Z);
        if (on.Place.Afloat) feet.Y -= (float)OpenBody.SwimDepth;
        var stands = new CharacterPose { Time = time, Blink = time % 3.7f < 0.12f, Ready = true };
        if (walks) yaw = LandStep(on, look: CharacterStyle.InKit(theirs, CharacterKit.Grown), theirs, feet, yaw, ref stands);
        LiveThrow(ref stands, anim[BattleSide.Enemy, 0]);
        LandCalls(ref stands, anim, BattleSide.Enemy);
        // They are there all along, so whoever has a line to say says it from where they stand
        if (anim.Speaking is { LeaveAge: < 0f } speaking)
        {
            stands.Ready = false;
            stands.Expression = CharacterAnimation.ExpressionOf(speaking.Mood);
            stands.MouthOpen = speaking.MouthOpen;
            if (speaking.Gesture is { } gesture && speaking.GestureAge >= 0f && speaking.GestureAge < Acting.Length(gesture))
                CharacterAnimation.Act(ref stands, gesture, speaking.GestureAge);
        }
        string look = CharacterModels.KindOf(theirs) == RigKind.Humanoid ? CharacterStyle.InKit(theirs, CharacterKit.Grown) : theirs;
        trainers.Add(new TrainerPlacement(look, Matrix4x4.CreateRotationY(yaw) * Matrix4x4.CreateTranslation(feet), stands));
    }

    private Vector3 landTrainerWas;

    // The foe's trainer walking to their place: the grown body's own gait, by how far they have come since the last frame
    private float LandStep(BattleLand on, string look, string theirs, Vector3 feet, float yaw, ref CharacterPose pose)
    {
        if (CharacterModels.KindOf(theirs) != RigKind.Humanoid) return yaw;
        float now = (float)(FrameClock.Now % 3600.0), dt = Math.Clamp(now - landMotionAt, 0f, 0.1f);
        if (on.TrainerMotion == null)
        {
            on.TrainerMotion = GrownMotion.For(CharacterModels.Get(look, context.Shaders), yaw);
            (landTrainerWas, dt) = (feet, 0f);
        }
        on.TrainerMotion.Step(dt, FieldRigChoice.VelocityOf(landTrainerWas, feet, dt, 1f), yaw);
        (landTrainerWas, landMotionAt) = (feet, now);
        pose.Ready = false;
        on.TrainerMotion.Fill(ref pose);
        return on.TrainerMotion.Yaw;
    }

    /// <summary>Where a side's trainer has their hand, in the battle's own space; from beyond their Pokémon where nobody stands.</summary>
    private Vector3 LandHand(BattleFrame frame, BattleSide side, LandPlayer player, bool letGo = false)
    {
        string look;
        Matrix4x4 root;
        CharacterPose pose;
        if (side == BattleSide.Player) (look, root, pose) = (player.Look, player.Root, player.Pose);
        else if (trainers.Count > 0) (look, root, pose) = (trainers[0].Type, trainers[0].Root, trainers[0].Pose);
        else return frame.Feet(side) + new Vector3(0f, 1.2f, 0f) - BattleFrame.StageBack * 2f;
        if (letGo) pose = pose with { Ready = false, Emote = Emote.Throw, EmoteTime = CharacterAnimation.ThrowRelease };
        var rig = CharacterModels.Get(look, context.Shaders);
        if (rig.Skeleton.Count <= HumanBones.HandR) return frame.Local(Vector3.Transform(new Vector3(0f, 1.2f, 0.2f), root));
        rig.Animate(pose);
        return frame.Local(Vector3.Transform(rig.Skeleton[HumanBones.HandR].Joint, rig.Skin[HumanBones.HandR] * Matrix4x4.CreateScale(rig.Scale) * root));
    }

    /// <summary>The balls between their trainers' hands and where the Pokémon stand, in the battle's own space and then set on the land.</summary>
    private void LandBalls(BattleAnimator anim, BattleFrame frame, LandPlayer player)
    {
        balls.Clear();
        var eye = frame.Local(camera.Position);
        if (anim.Ball is { } thrown)
        {
            var feet = frame.Feet(BattleSide.Enemy);
            float h = places.Height(BattleSide.Enemy, 0);
            // (to the player's side of the foe, wherever the camera has gone meanwhile)
            var toPlayer = BattleFrame.StageBack;
            var over = places.Body(BattleSide.Enemy, 0) + Vector3.UnitY * MathF.Max(0.25f, h * 0.35f) + toPlayer * h * 0.25f;
            var rest = feet + toPlayer * MathF.Min(0.25f + h * 0.12f, 0.6f) + Vector3.UnitY * LiveCaughtBall * 0.5f;
            if (landPassing.Way == LandPassage.Out && thrown.Caught)
            {
                // Caught, it comes to the player's hand as they turn to go
                float t = Math.Clamp(landPassing.Seconds / MathF.Max(0.01f, landPassing.Whole) * 1.5f, 0f, 1f);
                if (t < 1f) balls.Add(new BallDraw(BattleBall.Get(thrown.Ball), BattleBall.Place(BattleBall.Arc(rest, LandHand(frame, BattleSide.Player, player), LandArc(frame), t), LiveCaughtBall + (LiveHandBall - LiveCaughtBall) * t, YawOf(toPlayer), t * MathF.Tau * 2f), 0f));
            }
            else CaptureBall(anim, thrown, h, toPlayer, over, rest, YawOf(toPlayer), LiveCaughtBall, LiveHandBall, LandArc(frame),
                age => LandHand(frame, BattleSide.Player, player, letGo: age >= BattleAnimator.BallReleaseTime));
        }
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var v = anim[side, 0];
            if (v.Shown is not { } shown) continue;
            float h = LandHeight(shown), facing = YawOf(eye - frame.Feet(side));
            var open = frame.Feet(side) + Vector3.UnitY * MathF.Max(0.35f, h * 0.45f);
            var model = BattleBall.Get(v.Ball);
            // (one that breaks out of the ball thrown at it comes out of that)
            float age = side == BattleSide.Enemy && anim.Ball != null ? -1f : v.SendOutAge;
            if (age is >= 0f and < BattleAnimator.SendOutBallTime)
            {
                float t = Math.Clamp((age - SendOutRelease) / (BattleAnimator.SendOutBallTime - SendOutRelease), 0f, 1f);
                var at = age < SendOutRelease ? LandHand(frame, side, player) : BattleBall.Arc(LandHand(frame, side, player, letGo: true), open, 0.4f, t);
                balls.Add(new BallDraw(model, BattleBall.Place(at, LiveHandBall + (LiveBall - LiveHandBall) * t, facing, t * MathF.Tau * 2f), 0f));
            }
            else if (age >= 0f && age < BattleAnimator.SendOutBallTime + 0.3f)
            {
                float k = (age - BattleAnimator.SendOutBallTime) / 0.3f;
                balls.Add(new BallDraw(model, BattleBall.Place(open, LiveBall * (1f - k), facing), Smooth(0f, 0.3f, k)));
                BattleBall.ReleaseOf(model.Look).Emit(fx, open, MathF.Max(0.7f, h), age - BattleAnimator.SendOutBallTime, (int)side * 7);
            }
            float recall = side == BattleSide.Player && landRecall >= 0f ? landRecall : v.RecallAge;
            if (recall < 0f) continue;
            var step = BallRecall.At(recall, BattleAnimator.RecallTime, LandHand(frame, side, player), places.Feet(side, 0) + Vector3.UnitY * (h + 0.25f), h, LiveBall, LiveHandBall);
            if (!step.Visible) continue;
            balls.Add(new BallDraw(model, BattleBall.Place(step.At, step.Size, facing, 0f), step.Open));
            BallRecall.Beam(fx, step.Beam, anim.Time, step.At, places.Body(side, 0), h);
        }
        LandCallBall(anim, frame, player);
        for (int i = 0; i < balls.Count; i++) balls[i] = balls[i] with { World = frame.Set(balls[i].World) };
    }

    /// <summary>How high over the straight way a ball thrown the length of the line goes, metres: a throw, no lob.</summary>
    private static float LandArc(BattleFrame frame) => 0.25f + 0.05f * frame.Length;

    // ------------------------------------------------------------------ bodies

    private static Vector3 LandDollFeet(BattleFrame frame, BattleSide side) =>
        frame.Feet(side) + (side == BattleSide.Player ? -BattleFrame.StageBack : BattleFrame.StageBack) * 0.2f;

    private void DrawOnTheLand(CharacterPass pass)
    {
        if (land is not { } on || landBattle is not { } battle) return;
        var anim = battle.Anim;
        foreach (var t in trainers) CharacterRenderer.Draw(context, CharacterModels.Get(t.Type, context.Shaders), t.Pose, t.Root, pass);
        foreach (var side in new[] { BattleSide.Enemy, BattleSide.Player })
        {
            LandPokemon(anim, on, side, pass);
            var doll = DollOf(anim[side, 0]);
            if (!doll.Visible) continue;
            var toward = side == BattleSide.Player ? -BattleFrame.StageBack : BattleFrame.StageBack;
            SubstituteDoll.Draw(context, on.Frame.Set(SubstituteDoll.Place(LandDollFeet(on.Frame, side), toward, LandDoll, doll)), pass, doll.Fade);
        }
        DrawBalls(pass);
        LandSolids.Draw(context, landThings, pass);
        Graphics.LandRelics.Draw(context, landRelics, pass);
    }

    /// <summary>
    /// A Pokémon on the land: its own height in metres, turned to the other, on the slope it stands on (four feet along it,
    /// two hardly, what floats not at all) or in the water to its draught; in everything else as the stage draws it.
    /// </summary>
    private void LandPokemon(BattleAnimator anim, BattleLand on, BattleSide side, CharacterPass pass)
    {
        var v = anim[side, 0];
        if (v.Shown is not { } shown) return;
        // (nobody is a dark shape before the camera settles: it was seen in the grass a moment ago)
        float called = v.RecallAge;
        if (side == BattleSide.Player && landRecall >= 0f) v.RecallAge = MathF.Min(landRecall, BattleAnimator.RecallTime);
        // (nor does anybody flicker as they are hit: they give way)
        var a = Appear(anim, v, isPlayer: true, flickers: false);
        v.RecallAge = called;
        var acts = landBodies[(int)side];
        if (acts.Hidden) return;
        a.Grow *= landSize[(int)side];
        if (!a.Visible || a.Grow <= 0.01f) return;
        var frame = on.Frame;
        var model = PokemonModels.Get(shown.LookName);
        float h = landTall[(int)side], scale = h / MathF.Max(0.05f, model.Height);
        var toward = landHeading[(int)side] ?? (side == BattleSide.Player ? -BattleFrame.StageBack : BattleFrame.StageBack);
        var spot = landSpot[(int)side] + LandBackOf(side);
        var held = LandHeld(anim, side);
        float gap = MathF.Max(0.1f, frame.Length - places.HalfWidth(BattleSide.Player, 0) - places.HalfWidth(BattleSide.Enemy, 0));
        var motion = BodyMotions.Of(anim, side, 0);
        bool strikes = on.Actor.ActOf(side, anim.Time) is { Way: ActWay.Strike or ActWay.Leap };
        // A body that really goes there has none of the stage's hops toward its foe (plan 50 · IP4), nor its coming up again
        if (acts.Acting) (motion, a.Lunge) = (motion with { Toward = 0f, Up = 0f, Sink = v.SpentAge >= 0f ? motion.Sink : 0f, Squash = 0f, Spin = strikes ? 0f : motion.Spin }, 0f);
        var feet = spot + (acts.Feet - frame.Feet(side)) + new Vector3(-toward.Z, 0f, toward.X) * held.Aside * h + toward * MathF.Min(gap, a.Lunge * h * 0.5f + motion.Toward * h)
            + new Vector3(-toward.Z, 0f, toward.X) * a.Shake * h * 0.06f
            + Vector3.UnitY * (motion.Up - motion.Sink - a.Sink - acts.Sunk) * h;
        float dodge = Math.Max(0f, BattleAnimator.Progress(v.DodgeAge, BattleAnimator.DodgeTime));
        if (dodge > 0f) feet += PokemonAnimation.DodgeAway(frame.Feet(v.DodgeFromSide), spot) * PokemonAnimation.DodgeAside(model, dodge) * h;

        // Along the slope, or afloat
        float lean = model.Hovers ? 0f : model.Plan switch { BodyPlan.Quadruped or BodyPlan.Serpent => 0.85f, BodyPlan.Fish => 0.6f, _ => 0.2f }, pitch = 0f;
        if (on.Place.Afloat)
        {
            if (!model.Hovers) feet.Y -= OpenFigures.Draught(h);
        }
        else if (lean > 0f && !acts.Airborne)
        {
            float reach = MathF.Max(0.3f, MathF.Min(model.Reach * scale, h * 1.6f) * 0.7f);
            var ground = feet with { Y = BattleFrame.Floor };
            pitch = -lean * MathF.Atan2(frame.World(ground + toward * reach).Y - frame.World(ground - toward * reach).Y, reach * 2f);
        }

        var (width, tall) = (motion with { Squash = motion.Squash + acts.Squash + held.Press }).Shape;
        float size = scale * a.Grow * motion.Grow;
        if (size <= 0.001f) return;
        var stands = Matrix4x4.CreateScale(size * width, size * tall, size * width);
        if (acts.Twist != 0f) stands *= Matrix4x4.CreateRotationY(acts.Twist);
        // (tipped about its middle, or a body in the air would swing about its feet)
        if (acts.Pitch != 0f) stands *= Matrix4x4.CreateTranslation(0f, -h * 0.45f, 0f) * Matrix4x4.CreateRotationX(acts.Pitch) * Matrix4x4.CreateTranslation(0f, h * 0.45f, 0f);
        if (acts.Roll != 0f) stands *= Matrix4x4.CreateTranslation(0f, -h * 0.5f, 0f) * Matrix4x4.CreateRotationZ(acts.Roll) * Matrix4x4.CreateTranslation(0f, h * 0.5f, 0f);
        var root = frame.Set(stands * Matrix4x4.CreateRotationX(pitch)
            * Matrix4x4.CreateRotationY(YawOf(toward) + motion.Spin + acts.Yaw + acts.Spin) * Matrix4x4.CreateTranslation(feet));
        float phase = side == BattleSide.Player ? 0.37f : 0f;
        var pose = new PokePose
        {
            // (the battle's clock has stopped on the way out, and nobody stands like a statue)
            Time = Photo?.PoseTime(anim.Time, phase) ?? anim.Time + phase + (landPassing.Way == LandPassage.Out ? landPassing.Seconds : 0f),
            Blink = (anim.Time + (Photo?.PoseStep ?? 0f) + phase * 3f) % 3.3f < 0.12f ? 1f : 0f,
            Walk = landHeading[(int)side] == null ? acts.Walk : landWalked[(int)side] / MathF.Max(0.5f, h * 1.3f) % 1f,
            Moving = landHeading[(int)side] == null ? acts.Moving : 1f,
            Run = acts.Run, Crouch = acts.Crouch, Leap = acts.Leap, Landing = acts.Landing, Brace = acts.Brace, Digging = acts.Digging, Heave = acts.Heave, Reel = acts.Reel, Blow = acts.Blow, BlowBy = acts.Limb, BlowSide = acts.BlowSide,
            // (a blow by limb takes the place of the stage's one clip for every physical move)
            Attack = strikes ? 0f : Math.Max(0f, BattleAnimator.Progress(v.AttackAge, BattleAnimator.AttackTime)),
            Kind = v.AttackCategory,
            Hurt = Math.Max(0f, BattleAnimator.Progress(v.HitAge, BattleAnimator.HitTime)),
            Faint = a.Faint,
            Entry = a.Entry,
            Asleep = v.Condition.Status == StatusCondition.Sleep,
            Frozen = v.Condition.Status == StatusCondition.Freeze,
            Dodge = dodge,
            Tired = v.Tired,
            Cheer = Math.Max(0f, BattleAnimator.Progress(v.CheerAge, BattleAnimator.CheerTime)),
            Charge = BattleAnimator.Gathered(v),
            Stat = BattleAnimator.StatShown(v)
        };
        if (pass == CharacterPass.Color)
        {
            var change = ChangeCast(anim, side, 0);
            var giant = MoveFx.GiantCast(v, anim.Time);
            if (giant.Amount > change.Amount) change = giant;
            if (a.Flash > 0f) context.Shaders.SetFlash(a.FlashColor, Accessibility.Flash(Math.Clamp(a.Flash, 0f, 1f) * 0.85f));
            else if (change.Amount > 0f) context.Shaders.SetFlash(change.Color, Math.Clamp(change.Amount, 0f, 1f));
            else
            {
                var cast = MoveFx.Cast(v.Condition);
                var tint = BodyTints.At(anim, side, 0);
                if (tint.Amount > cast.Amount) cast = tint;
                if (cast.Amount > 0f) context.Shaders.SetFlash(cast.Color, Math.Clamp(cast.Amount, 0f, 1f));
            }
        }
        PokemonRenderer.Draw(context, model, pose, root, pass, fierce: shown.IsAlpha);
        if (shown.WornMask is { } mask) WinterMaskModels.Draw(context, model, mask, root, pass);
        if (pass == CharacterPass.Color) context.Shaders.SetFlash(default, 0f);
    }

    // ------------------------------------------------------------------ the guest

    private sealed class LandGuest(BattleRenderer of) : IOpenGuest
    {
        /// <summary>The battle's weather and Gravity over the land's light: a move's darkness is laid on by <see cref="Wash"/>.</summary>
        public LightRig Light(LightRig rig)
        {
            if (of.land is not { } on || of.landBattle is not { } battle) return rig;
            var anim = battle.Anim;
            if (LandCallsIt(on, anim.FadingWeather)) rig = LandUnder(rig, anim.FadingWeather, anim.FadingStrength * of.LandStays);
            if (LandCallsIt(on, anim.Weather)) rig = LandUnder(rig, anim.Weather, anim.WeatherStrength * of.LandStays);
            rig = ArtLook.UnderGravity(rig, anim.FieldLook.Of(FieldCondition.Gravity).Presence);
            // A photo's filter, laid last, as the stage's is
            return of.Photo is { } photo ? PhotoFilters.Filtered(rig, photo.Filter) : rig;
        }

        // The bodies stand in the same weather as the land
        public LightRig BodyLight(LightRig rig) => Light(rig);

        public StageLight Wash => of.StageLit;

        public float OwnWeather => of.land is { } on ? of.LandOwnWeather(on) : 1f;

        public void Called(List<(FieldWeather Weather, float Share)> into)
        {
            if (of.land is not { } on || of.landBattle is not { Anim: var anim }) return;
            if (LandCallsIt(on, anim.FadingWeather)) into.Add((Weathers.FromBattle(anim.FadingWeather), anim.FadingStrength * of.LandStays));
            if (LandCallsIt(on, anim.Weather)) into.Add((Weathers.FromBattle(anim.Weather), anim.WeatherStrength * of.LandStays));
        }

        public void Draw(RenderContext context, CharacterPass pass) => of.DrawOnTheLand(pass);

        public void Effects(RenderContext context, Camera3D camera)
        {
            if (of.land is not { } on || of.landBattle is not { } battle) return;
            LyingFx.Draw(of.landLying, on.Frame);
            if (on.Touch.WaveAt(battle.Anim.Time) is { } wave)
                LandSolids.DrawWave(on.Frame, on.Frame.Feet(wave.Act.Side), BattleActor.Toward(wave.Act.Side), BattleActor.Across(wave.Act.Side), wave.Front, wave.High, wave.Share, WaveTint.Of(wave.Act));
            FxRenderer.Draw(of.landFx, camera);
        }

        public bool Clears(Vector3 at)
        {
            if (of.land is not { } on) return false;
            return on.IsKeptClear(at) || BattleLand.Off(at, of.camera.Position, of.camera.Target) < LandLane;
        }
    }
}

/// <summary>Draws the effects' quads that lie on the land (<see cref="LyingQuad"/>), each cut small enough to follow it and hidden by what stands before it.</summary>
internal static class LyingFx
{
    /// <summary>How wide a piece of a lying quad is at the most, metres, and the most pieces across one.</summary>
    public const float Piece = 0.4f;
    public const int MostAcross = 14;

    public static void Draw(List<LyingQuad> quads, BattleFrame frame)
    {
        if (quads.Count == 0) return;
        Rlgl.DrawRenderBatchActive();
        Rlgl.DisableDepthMask();
        Rlgl.DisableBackfaceCulling();
        // Matter first, then the light added to it
        foreach (var blend in new[] { FxBlend.Alpha, FxBlend.Add })
        {
            Rlgl.SetBlendMode(blend == FxBlend.Add ? BlendMode.Additive : BlendMode.Alpha);
            foreach (var q in quads)
                if (q.Blend == blend) Lay(q, frame);
            Rlgl.DrawRenderBatchActive();
        }
        Rlgl.SetTexture(0);
        Rlgl.SetBlendMode(BlendMode.Alpha);
        Rlgl.EnableDepthMask();
        Rlgl.EnableBackfaceCulling();
    }

    private static void Lay(in LyingQuad q, BattleFrame frame)
    {
        if (q.Color.A == 0 || q.Size <= 0f) return;
        int n = Math.Clamp((int)MathF.Ceiling(q.Size * 2f / Piece), 1, MostAcross);
        var (min, max) = FxTextures.UV(q.Shape);
        Span<Vector3> before = stackalloc Vector3[MostAcross + 1], row = stackalloc Vector3[MostAcross + 1];
        for (int i = 0; i <= n; i++) before[i] = frame.Corner(q, i * 2f / n - 1f, -1f);
        for (int k = 1; k <= n; k++)
        {
            for (int i = 0; i <= n; i++) row[i] = frame.Corner(q, i * 2f / n - 1f, k * 2f / n - 1f);
            float v0 = max.Y + (min.Y - max.Y) * (k - 1) / n, v1 = max.Y + (min.Y - max.Y) * k / n;
            for (int i = 0; i < n; i++)
            {
                float u0 = min.X + (max.X - min.X) * i / n, u1 = min.X + (max.X - min.X) * (i + 1) / n;
                Rlgl.CheckRenderBatchLimit(4);
                Rlgl.SetTexture(FxTextures.Atlas.Id);
                Rlgl.Begin(DrawMode.Quads);
                Rlgl.Color4ub(q.Color.R, q.Color.G, q.Color.B, q.Color.A);
                Rlgl.TexCoord2f(u0, v0); Rlgl.Vertex3f(before[i].X, before[i].Y, before[i].Z);
                Rlgl.TexCoord2f(u1, v0); Rlgl.Vertex3f(before[i + 1].X, before[i + 1].Y, before[i + 1].Z);
                Rlgl.TexCoord2f(u1, v1); Rlgl.Vertex3f(row[i + 1].X, row[i + 1].Y, row[i + 1].Z);
                Rlgl.TexCoord2f(u0, v1); Rlgl.Vertex3f(row[i].X, row[i].Y, row[i].Z);
                Rlgl.End();
            }
            row.CopyTo(before);
        }
    }
}
