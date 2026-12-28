using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>Where the battle camera stands, what it looks at and its vertical field of view (degrees).</summary>
internal readonly record struct CameraShot(Vector3 Position, Vector3 Target, float Fov)
{
    public static CameraShot Lerp(CameraShot a, CameraShot b, float t) =>
        new(Vector3.Lerp(a.Position, b.Position, t), Vector3.Lerp(a.Target, b.Target, t), a.Fov + (b.Fov - a.Fov) * t);

    public Camera3D ToCamera() => new(Position, Target, Vector3.UnitY, Fov, CameraProjection.Perspective);
}

/// <summary>What the director is showing.</summary>
internal enum ShotKind
{
    Intro, Overview, SendOut, Attacker, Target, Self, Critical, Throw, Ball, BallClose, Faint, Trainer, Rotation, Push, Follow, Punch, Orbit, Giant, MaxMove, Held,
    /// <summary>A shot of a manner's idle cycle at the menu (plan 45 · BC2), but the overview and the player's own front.</summary>
    Idle,
    /// <summary>The player's own side from the front (plan 45 · BC2): a camera between the platforms looking south, only ever cut to and from.</summary>
    OwnFront,
    /// <summary>The one a super-effective or critical blow landed on, held a moment once the move's shots are over (plan 45 · BC4).</summary>
    React,
    /// <summary>A manner's opening (plan 45 · BC5): a wild Pokémon close through the overview's lens, a trainer on their platform, the crane down onto them.</summary>
    Opening,
    /// <summary>A manner's closing (plan 45 · BC5): the win's face-on shot of the player's Pokémon and trainer, the crane rising, the foe's side at a loss.</summary>
    Closing,
    /// <summary>An ally answering a call for help hopping onto its place (plan 45 · BC7): the foes' side from the front while it lands.</summary>
    Ally,
    /// <summary>A body that really goes to its foe over the land (plan 50 · IP4), the camera with it. The stage's director never asks for it: only <see cref="LandDirector"/> does.</summary>
    Chase,
    /// <summary>The whole line from the side, for what comes over the land from outside (plan 50 · IP4); the land's alone too.</summary>
    Wide,
}

/// <summary>
/// The battle's camera director (plan 04 · G8). The overview is the DS-like framing; the director sweeps in at the
/// start, moves in on a Pokémon being sent out, follows the attacker as it winds up and cuts to the target just
/// before the hit, punches in on a critical hit, follows a thrown ball and closes on it while it wobbles, and
/// watches a Pokémon faint. It eases between shots (cutting from attacker to target, into a critical punch-in, and
/// wherever easing would fly past the player's side), all as a function of the animator's state, so tests can check
/// every shot without a window.
/// </summary>
internal sealed partial class BattleCamera
{
    /// <summary>Time constant of the easing between shots, seconds.</summary>
    public const float Smoothing = 0.18f;

    /// <summary>The overview's field of view and pitch; see <see cref="BattleStage"/> for its position.</summary>
    public const float OverviewFov = BattleStage.FovYDeg;

    /// <summary>When the attacker's shot cuts to its target, seconds into the move (just before the impact).</summary>
    public const float CutTime = 0.24f;

    /// <summary>When a move's shots end and the camera eases back.</summary>
    public const float MoveShotEnd = 0.95f;

    /// <summary>How close a move between shots may pass to the player's platform before the director cuts instead.</summary>
    public const float Clearance = 3f;

    /// <summary>
    /// The furthest south (+Z) a shot of the foe's side may stand: in front of the player's platform, so a big foe is
    /// framed with a wider lens (up to <see cref="WidestFov"/>) instead of from among the player's side.
    /// </summary>
    public static readonly float FoeShotLimit = BattleStage.PlayerSpot.Z - 2.5f;

    /// <summary>The widest lens a shot may take on to frame a big foe, degrees.</summary>
    public const float WidestFov = 40f;

    /// <summary>
    /// The one number every camera move of a battle beyond its plain shots hangs on (plan 12 · Q9; plan 25 · Y17 and
    /// the Dynamax plan's whip, punch-in, pull-back and hit-stop read it too): 1, or nought under the options'
    /// REDUCE MOTION, when the shake is nought and a critical hit is watched from the ordinary target shot.
    /// Set by <see cref="Core.Accessibility.Use"/> alone; a test that changes it puts 1 back.
    /// </summary>
    public static float Motion { get; set; } = 1f;

    /// <summary>
    /// The manner the battle is filmed in (plan 45; style guide, "The battle's manners"): Classic, the director as it
    /// was, unless the game says otherwise. Set by the game every frame from the options' BATTLE CAMERA row and the
    /// region's file (<see cref="CameraManners.For"/>); the harness's options keep it Classic.
    /// </summary>
    public CameraManner Manner { get; set; } = CameraManners.Classic;

    /// <summary>
    /// The manner as it is filmed now: Classic under REDUCE MOTION (<see cref="Motion"/> at nought), whatever was
    /// chosen, and Classic where none is given.
    /// </summary>
    public static CameraManner MannerNow(CameraManner? manner) =>
        manner is null || Motion <= 0f ? CameraManners.Classic : manner;

    /// <summary>
    /// Whether the battle's Battle Scene is on (plan 45 · BC7): with it off the battle is filmed as Classic whatever
    /// manner is set, as it has no camera moves of its own to show (the face sets it every frame).
    /// </summary>
    public bool SceneOn { get; set; } = true;

    public CameraShot Current { get; private set; }
    public ShotKind Kind { get; private set; } = ShotKind.Intro;

    /// <summary>The shot the director last wanted, before any easing (plan 45 · BC7): where its cycle stands.</summary>
    public CameraShot Wanted { get; private set; }

    private bool started;
    private ShotKind lastKind;
    private EffectCue? lastCue;

    public void Reset() => started = false;

    /// <summary>
    /// Where a photo begins (plan 45 · BC7; style guide, "Formats and the rest"): the shot on screen as the key is
    /// pressed, so a photo is composed from the cycle's idle shot and not from the overview; while the picture is split
    /// the foe's half (a Royal's first quarter), the half at the top.
    /// </summary>
    public static CameraShot PhotoStart(CameraShot current, SplitShot? split) => split is { In: >= 0.5f } s ? s.Foe : current;

    /// <summary>The shot a photo holds the camera on (plan 12 · Q17); null while the director directs.</summary>
    public CameraShot? Held { get; private set; }

    /// <summary>Holds the camera on a shot: the director eases nowhere and shakes nothing until <see cref="LetGo"/>.</summary>
    public void Hold(CameraShot shot) => Held = shot;

    /// <summary>Lets the director go: it eases from the held shot to whatever it wants.</summary>
    public void LetGo() => Held = null;

    /// <summary>Moves the camera toward what the director wants and returns it, shaken by <paramref name="shake"/> (0..2).</summary>
    /// <param name="choosing">The player is choosing a command: the camera goes back to the overview.</param>
    public Camera3D Update(float dt, BattleAnimator anim, FxPlaces places, float shake, bool choosing = false)
    {
        // A photo holds the shot: nothing is directed, eased or shaken (plan 12 · Q17)
        if (Held is { } held)
        {
            Current = held;
            started = true;
            Kind = lastKind = ShotKind.Held;
            lastCue = null;
            return held.ToCamera();
        }
        var (shot, kind, cue) = Direct(anim, places, choosing, SceneOn ? Manner : CameraManners.Classic);
        Wanted = shot;
        // Cut from the attacker to its target, into a critical hit's punch-in, onto the intro's own path, and
        // wherever easing would fly the camera past the player's side of the field; ease everything else
        bool cut = !started || kind == ShotKind.Intro
            || (kind == ShotKind.Target && lastKind == ShotKind.Attacker && cue == lastCue)
            || (kind == ShotKind.Critical && lastKind != ShotKind.Critical)
            // A signature move's snap from its push to the target, and its punch-in (plan 25 · Y17)
            || (kind == ShotKind.Target && lastKind == ShotKind.Push && cue == lastCue)
            || (kind == ShotKind.Punch && lastKind != ShotKind.Punch)
            // A Max Move's finisher follows its own function frame by frame: its whip is an ease of its own (plan 25 · YD2)
            || (kind == ShotKind.MaxMove && lastKind == ShotKind.MaxMove && cue == lastCue)
            // The player's own front is only ever cut to and from: it stands on the far side of their Pokémon from every
            // other shot (plan 45 · BC2, the corridors' rule)
            || (kind == ShotKind.OwnFront) != (lastKind == ShotKind.OwnFront)
            // A manner's opening and closing follow their own functions frame by frame, and the closing is cut to: its
            // win stands on the far side of the player's Pokémon from every other shot (plan 45 · BC5)
            || (kind == ShotKind.Opening && lastKind == ShotKind.Opening)
            || kind == ShotKind.Closing
            || CrossesPlayerSide(Current.Position, shot.Position);
        Current = cut ? shot : CameraShot.Lerp(Current, shot, 1f - MathF.Exp(-Math.Max(0f, dt) / Smoothing));
        started = true;
        lastKind = kind;
        lastCue = cue;
        Kind = kind;

        var camera = Current.ToCamera();
        shake *= Math.Clamp(Motion, 0f, 1f);
        if (shake > 0f)
        {
            float t = anim.Time;
            float reach = Vector3.Distance(Current.Position, Current.Target) / 26f;
            var jolt = new Vector3(MathF.Sin(t * 71f), MathF.Sin(t * 53f + 1f), 0) * 0.06f * shake * Math.Clamp(reach, 0.35f, 1f);
            camera.Position += jolt;
            camera.Target += jolt;
        }
        return camera;
    }

    /// <summary>
    /// Whether a straight move between two camera positions would carry the camera past the player's platform, where
    /// the trainer or the player's Pokémon would loom up in front of the lens on the way: from behind the platform to
    /// in front of it (or back), or within <see cref="Clearance"/> of it.
    /// </summary>
    public static bool CrossesPlayerSide(Vector3 a, Vector3 b)
    {
        float plane = BattleStage.PlayerSpot.Z;
        if ((a.Z - plane) * (b.Z - plane) < 0f) return true;
        var p = BattleStage.PlayerSpot + new Vector3(0, 1.2f, 0);
        var ab = b - a;
        float len = ab.LengthSquared();
        float t = len < 1e-6f ? 0f : Math.Clamp(Vector3.Dot(p - a, ab) / len, 0f, 1f);
        return Vector3.Distance(a + ab * t, p) < Clearance;
    }

    // ------------------------------------------------------------------ shots

    /// <summary>Over to the left, where the player runs in to throw a ball.</summary>
    private static CameraShot ThrowShot(float time)
    {
        var o = Overview(time);
        var shift = new Vector3(-1.5f, 0.1f, 1.2f);
        return o with { Position = o.Position + shift, Target = o.Target + shift * 0.6f };
    }

    /// <summary>The settled framing, with a slow drift about the middle of the field.</summary>
    public static CameraShot Overview(float time) => Orbit(0.012f * MathF.Sin(time * 0.35f), 1f);

    /// <summary>The opening sweep: in from the side and further out, settling into the overview over 1.8 s.</summary>
    public static CameraShot Intro(float time)
    {
        float t = Math.Clamp(time / 1.8f, 0f, 1f);
        float intro = (1f - t) * (1f - t) * (1f - t);
        return Orbit(0.55f * intro + 0.012f * MathF.Sin(time * 0.35f), 1f + 0.35f * intro);
    }

    private static CameraShot Orbit(float angle, float zoom)
    {
        float pitch = BattleStage.PitchDeg * MathF.PI / 180f;
        var forward = new Vector3(0, -MathF.Sin(pitch), -MathF.Cos(pitch));
        var position = BattleStage.CameraPosition;
        var target = position + forward * 20f;
        var pivot = (BattleStage.EnemySpot + BattleStage.PlayerSpot) / 2f;
        var turn = Matrix4x4.CreateRotationY(angle);
        return new CameraShot(pivot + Vector3.Transform(position - pivot, turn) * zoom, pivot + Vector3.Transform(target - pivot, turn), OverviewFov);
    }

    /// <summary>
    /// A shot of <paramref name="focus"/> that fits <paramref name="size"/> world units in the frame's height, seen
    /// from the overview's side turned by <paramref name="yaw"/> and raised by <paramref name="lift"/> (radians). A
    /// shot that would stand further south than <paramref name="limitZ"/> comes closer and widens its lens instead.
    /// </summary>
    public static CameraShot Frame(Vector3 focus, float size, float yaw = 0f, float lift = 0f, float fov = OverviewFov,
        float limitZ = float.PositiveInfinity)
    {
        var from = BattleStage.CameraPosition - focus;
        from.Y = 0f;
        from = Vector3.Normalize(from);
        from = Vector3.Transform(from, Matrix4x4.CreateRotationY(yaw));
        float pitch = BattleStage.PitchDeg * MathF.PI / 180f + lift;
        var dir = Vector3.Normalize(from * MathF.Cos(pitch) + Vector3.UnitY * MathF.Sin(pitch));
        float dist = size / (2f * MathF.Tan(fov * MathF.PI / 360f));
        if (dir.Z > 0.01f && focus.Z + dir.Z * dist > limitZ)
        {
            dist = Math.Max(1f, (limitZ - focus.Z) / dir.Z);
            fov = Math.Min(WidestFov, 2f * MathF.Atan(size / (2f * dist)) * 180f / MathF.PI);
        }
        return new CameraShot(focus + dir * dist, focus, fov);
    }

    /// <summary>A Pokémon's own shot: the foe from the front, the player's from its right, a little in front.</summary>
    public static CameraShot Close(FxPlaces places, BattleSide side, int slot, float scale, float yaw = 0f)
    {
        float h = places.Height(side, slot);
        var focus = places.Feet(side, slot) + Vector3.UnitY * h * 0.5f;
        // The foe's shots look down a little more than the overview and stand in front of the player's platform
        return side == BattleSide.Enemy
            ? Frame(focus, h * scale, -0.18f + yaw, 0.1f, limitZ: FoeShotLimit)
            : Frame(focus, h * scale, -0.75f + yaw, 0.06f);
    }

    /// <summary>The shot the director wants now, what kind it is, and the move cue it follows (if any).</summary>
    /// <param name="choosing">The player is choosing a command, which Classic always films from the overview.</param>
    /// <param name="manner">The manner the battle is filmed in (plan 45): Classic when none, and under REDUCE MOTION.</param>
    public static (CameraShot Shot, ShotKind Kind, EffectCue? Cue) Direct(BattleAnimator anim, FxPlaces places, bool choosing = false,
        CameraManner? manner = null)
    {
        var m = MannerNow(manner);
        if (choosing && anim.Time >= 1.8f)
        {
            // A battle over is filmed by its closing even under a question (plan 45 · BC5)
            if (m.Close && ClosingNow(anim, places, m) is { } closed) return closed;
            // A manner that films the menu: Sinnoh's breathing overview, a cycle's shots (plan 45 · BC2)
            if (!m.IsStill && IdleNow(anim, places, m) is { } idle) return idle;
            return (Overview(anim.Time), ShotKind.Overview, null);
        }

        // A thrown ball takes the camera with it
        if (anim.Ball is { } ball && !(ball.Caught && ball.Age > BattleAnimator.BallThrowTime(ball.Shakes, ball.Critical)))
            return BallShot(anim, ball, places);

        // A trainer back on their platform to say a line, while it is read (plan 11 · C13); eased back once they go
        if (anim.Speaking is { LeaveAge: < 0f } speaking)
            return (SpeakerShot(speaking, anim.EnemyTrainer2Look != null, places), ShotKind.Trainer, null);

        // The newest move
        EffectCue? move = null;
        for (int i = anim.Cues.Count - 1; i >= 0; i--)
            if (anim.Cues[i].Kind == CueKind.Move) { move = anim.Cues[i]; break; }

        // A giant growing or shrinking back (plan 25 · YD1), newer than any move playing, up to its let-go
        float motionNow = Math.Clamp(Motion, 0f, 1f);
        if (motionNow > 0f && GiantCueOf(anim) is { } giant && (move == null || giant.Age <= move.Age))
        {
            var shot = GiantShot(anim, places, giant);
            if (motionNow >= 1f) return (shot, ShotKind.Giant, giant);
            return (CameraShot.Lerp(Overview(anim.Time), shot, motionNow), motionNow >= 0.5f ? ShotKind.Giant : ShotKind.Overview, giant);
        }

        if (move != null)
        {
            // A Max Move's finisher (plan 25 · YD2), laid over the ordinary shots by the motion number
            float motion = Math.Clamp(Motion, 0f, 1f);
            if (motion > 0f && move.MaxMove && !move.OnSelf && !move.Arriving && !move.Charging
                && MaxMoveShot(anim, places, move) is { } max)
            {
                if (motion >= 1f) return (max, ShotKind.MaxMove, move);
                var (plain, plainKind) = move.Age < MoveShotEnd ? MoveShot(anim, places, move, m) : (Overview(anim.Time), ShotKind.Overview);
                return (CameraShot.Lerp(plain, max, motion), motion >= 0.5f ? ShotKind.MaxMove : plainKind, move);
            }
            // A signature move's own shot (plan 25 · Y17), laid over the ordinary one by the motion number
            if (motion > 0f && SignatureOf(move) is { } signature && move.Age < Directions.ShotEnd)
            {
                var (sig, sigKind) = SignatureShotOf(signature, anim, places, move);
                if (motion >= 1f) return (sig, sigKind, move);
                var (plain, plainKind) = move.Age < MoveShotEnd ? MoveShot(anim, places, move, m) : (Overview(anim.Time), ShotKind.Overview);
                return (CameraShot.Lerp(plain, sig, motion), motion >= 0.5f ? sigKind : plainKind, move);
            }
            if (move.Age < MoveShotEnd)
            {
                var (shot, kind) = MoveShot(anim, places, move, m);
                return (shot, kind, move);
            }
        }

        // A Mega Dynamax between its two halves (plan 25 · YD4): the giant shot held on the Mega until it grows
        if (motionNow > 0f && MegaMaxHeld(anim) is { } held)
        {
            var shot = GiantShot(anim, places, held);
            if (motionNow >= 1f) return (shot, ShotKind.Giant, held);
            return (CameraShot.Lerp(Overview(anim.Time), shot, motionNow), motionNow >= 0.5f ? ShotKind.Giant : ShotKind.Overview, held);
        }

        // A Pokémon coming out of its ball
        for (int side = 0; side < 2; side++)
        {
            float best = -1f;
            int slots = 0, first = -1;
            var coming = new List<(BattleSide, int)>();
            for (int slot = 0; slot < anim.SlotsOf((BattleSide)side); slot++)
            {
                float age = anim[(BattleSide)side, slot].SendOutAge;
                if (age < 0f) continue;
                slots++;
                if (first < 0) first = slot;
                best = Math.Max(best, age);
                coming.Add(((BattleSide)side, slot));
            }
            if (slots == 0 || best >= BattleAnimator.SendOutTime - 0.1f) continue;
            var s = (BattleSide)side;
            if (slots == 1) return (Close(places, s, first, 3.6f, s == BattleSide.Player ? 0.35f : 0f), ShotKind.SendOut, null);
            // Two of a double framed together, as ever; more come out together framed as a group (plan 14 · B4)
            var both = slots == 2 ? new List<(BattleSide, int)> { (s, 0), (s, 1) } : coming;
            return (TargetShot(places, both, 3.6f), ShotKind.SendOut, null);
        }

        // A rotation battle's turntable turning (plan 14 · B7): the side's platform close, a little wider than a send-out's,
        // so the table's seats are in the shot as they turn
        for (int side = 0; side < 2; side++)
        {
            var s = (BattleSide)side;
            if (anim.Turntables && anim.RotationAge(s) >= 0f)
                return (Close(places, s, 0, RotationShotScale, s == BattleSide.Player ? 0.35f : 0f), ShotKind.Rotation, null);
        }

        // An ally answering a call for help hopping onto its place (plan 45 · BC7, a manner that reacts): the foes' side
        // from the front while it lands, in place of the overview over an empty place
        if (m.React && motionNow > 0f && AllyNow(anim, places) is { } ally) return (ally, ShotKind.Ally, null);

        // A Pokémon fainting
        for (int side = 0; side < 2; side++)
            for (int slot = 0; slot < anim.SlotsOf((BattleSide)side); slot++)
            {
                var v = anim[(BattleSide)side, slot];
                if (v.FaintAge >= 0f && v.FaintDelay <= 0f)
                    return (Close(places, (BattleSide)side, slot, 3.4f, (BattleSide)side == BattleSide.Player ? 0.4f : 0f), ShotKind.Faint, null);
            }

        // A manner that reacts: the one a super-effective or critical blow landed on, held a moment once the move's
        // shots are over, unless another move has begun (plan 45 · BC4)
        if (m.React && motionNow > 0f && ReactNow(anim, places, move) is { } react) return react;

        // A manner's closing once the battle has ended, and its opening in the battle's first moments (plan 45 · BC5)
        if (m.Close && ClosingNow(anim, places, m) is { } closing) return closing;
        if (m.Open && motionNow > 0f)
        {
            if (OpeningNow(anim, places, m) is { } opening) return opening;
            // The sweep is Classic's opening and stays its own: a manner that opens goes to the overview after its own
            return (Overview(anim.Time), ShotKind.Overview, null);
        }

        if (anim.Time < 1.8f) return (Intro(anim.Time), ShotKind.Intro, null);
        return (Overview(anim.Time), ShotKind.Overview, null);
    }

    /// <summary>An ordinary move's shots: the attacker, the cut to its target, a critical hit's punch-in.</summary>
    /// <param name="manner">The manner the battle is filmed in: one that pushes (plan 45 · BC4) moves the attacker's and the target's shots.</param>
    private static (CameraShot Shot, ShotKind Kind) MoveShot(BattleAnimator anim, FxPlaces places, EffectCue move, CameraManner? manner = null)
    {
        if (move.OnSelf) return (Close(places, move.FromSide, move.FromSlot, 2.9f), ShotKind.Self);
        float cut = move.Category == MoveCategory.Status ? 0.3f : CutTime;
        float push = PushOf(manner);
        // An attack sent ahead is watched where it lands from the start: nobody need stand where it was sent from (plan 25 · Y3)
        if (move.Age < cut && !move.Arriving)
        {
            if (push <= 0f) return (Close(places, move.FromSide, move.FromSlot, 3.0f), ShotKind.Attacker);
            return (PushedAttacker(places, move, cut, push), ShotKind.Attacker);
        }
        var targets = TargetsOf(anim, move);
        var target = push <= 0f
            ? TargetShot(places, targets, move.Category == MoveCategory.Status ? 3.4f : 3.0f)
            : PulledTarget(places, targets, move, push, (manner?.Low ?? 0f) * Math.Clamp(Motion, 0f, 1f));
        if (Motion > 0f && move.Critical && move.Age >= BattleAnimator.ImpactTime && move.Age < BattleAnimator.ImpactTime + 0.4f)
            return (TargetShot(places, targets, 2.1f), ShotKind.Critical);
        return (target, ShotKind.Target);
    }

    // ------------------------------------------------------------------ signature moves (plan 25 · Y17)

    /// <summary>The furthest south a projectile's follow may stand: 3.2 units in front of the player's platform.</summary>
    public static readonly float FollowLimit = BattleStage.PlayerSpot.Z - 3.2f;

    /// <summary>The widest a signature's orbit swings round a foe, and round the player's own Pokémon, radians.</summary>
    public const float OrbitSwingFoe = 1.8f, OrbitSwingOwn = 1.2f;

    /// <summary>The signature shot a move cue takes, if any: a strike at another, or the charge turn of a pushing move.</summary>
    public static SignatureShot? SignatureOf(EffectCue move)
    {
        if (Directions.For(move) is not { Shot: not SignatureShot.None } d) return null;
        if (move.Charging) return d.Shot == SignatureShot.ChargePush ? d.Shot : null;
        return move.OnSelf ? null : d.Shot;
    }

    /// <summary>
    /// A shot riding with a projectile at <paramref name="point"/>: from the overview's side turned 0.6 rad and lifted,
    /// fitting <paramref name="size"/>, and never further south than <see cref="FollowLimit"/>; a camera that would be
    /// is brought north to it, looking back at the point with a lens widened to keep the size (up to <see cref="WidestFov"/>).
    /// </summary>
    public static CameraShot FollowShot(Vector3 point, float size)
    {
        var shot = Frame(point, size, -0.6f, 0.12f);
        if (shot.Position.Z <= FollowLimit) return shot;
        var at = shot.Position with { Z = FollowLimit };
        float dist = Math.Max(1f, Vector3.Distance(at, point));
        float fov = Math.Clamp(2f * MathF.Atan(size / (2f * dist)) * 180f / MathF.PI, OverviewFov, WidestFov);
        return new CameraShot(at, point, fov);
    }

    private static float Smooth(float t)
    {
        t = Math.Clamp(t, 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    /// <summary>How much lower a ground blow's punch-in looks, in the tallest target's height (plan 25 · Y17g).</summary>
    public const float LowPunch = 0.3f;

    /// <summary>A shot moved down (camera and look point together) by <see cref="LowPunch"/> of the tallest target's height, when <paramref name="low"/>.</summary>
    private static CameraShot Lowered(CameraShot shot, bool low, FxPlaces places, List<(BattleSide Side, int Slot)> targets)
    {
        if (!low) return shot;
        float h = 0f;
        foreach (var (side, slot) in targets) h = Math.Max(h, places.Height(side, slot));
        var down = Vector3.UnitY * (h * LowPunch);
        return shot with { Position = shot.Position - down, Target = shot.Target - down };
    }

    /// <summary>
    /// A signature move's shot at its shown age (style guide, "Camera (G8)"): the charge-up push, the follow of the
    /// projectile, the impact punch-in or the orbit. A pure function of the cue and the places.
    /// </summary>
    public static (CameraShot Shot, ShotKind Kind) SignatureShotOf(SignatureShot kind, BattleAnimator anim, FxPlaces places, EffectCue move)
    {
        float a = move.ShownAge;
        const float I = BattleAnimator.ImpactTime;
        CameraShot User(float scale) => Close(places, move.FromSide, move.FromSlot, scale);
        var targets = TargetsOf(anim, move);
        CameraShot Target(float scale) => TargetShot(places, targets, scale);

        switch (kind)
        {
            case SignatureShot.ChargePush:
                // A charge turn: the whole gathering, pushed in on
                if (move.Charging) return (User(3.0f - 0.9f * Smooth(a / 0.9f)), ShotKind.Push);
                if (a < CutTime) return (User(3.0f - 0.8f * Smooth(a / CutTime)), ShotKind.Push);
                // The beam lands: a step wider than an ordinary target's, so its length is in the shot
                return (Target(3.0f + 0.4f * Smooth((a - I - 0.3f) / 0.5f)), ShotKind.Target);

            case SignatureShot.FollowProjectile:
            {
                if (a >= I) return (Target(3.0f + 0.4f * Smooth((a - I - 0.3f) / 0.5f)), ShotKind.Target);
                float s = Smooth(a / I);
                var from = places.Body(move.FromSide, move.FromSlot);
                var to = places.Body(targets[0].Side, targets[0].Slot);
                var point = Vector3.Lerp(from, to, s);
                float hFrom = places.Height(move.FromSide, move.FromSlot), hTo = places.Height(targets[0].Side, targets[0].Slot);
                float size = (hFrom + (hTo - hFrom) * s) * 3.4f;
                if (move.FromSide == BattleSide.Player)
                {
                    // From over the player's own Pokémon's shoulder: the camera stays, turns after the shot and narrows on it
                    var over = User(3.0f);
                    float dist = Math.Max(1f, Vector3.Distance(over.Position, point));
                    float fit = Math.Clamp(2f * MathF.Atan(size / (2f * dist)) * 180f / MathF.PI, 12f, WidestFov);
                    return (new CameraShot(over.Position, point, over.Fov + (fit - over.Fov) * s), ShotKind.Follow);
                }
                return (FollowShot(point, size), ShotKind.Follow);
            }

            case SignatureShot.ImpactPunch:
            {
                if (a < CutTime) return (User(3.0f), ShotKind.Attacker);
                if (a < I - 0.02f) return (Target(3.0f), ShotKind.Target);
                // A blow whose mark is on the ground looks lower from the impact on, so the feet are in (plan 25 · Y17g)
                bool low = Directions.For(move) is { Low: true };
                if (a < I + 0.4f) return (Lowered(Target(2.0f), low, places, targets), ShotKind.Punch);
                // The late pull-back, wider than the shot it punched in from
                return (Lowered(Target(2.0f + 1.8f * Smooth((a - I - 0.4f) / 0.4f)), low, places, targets), ShotKind.Target);
            }

            case SignatureShot.Orbit:
            {
                if (a < CutTime) return (User(3.0f), ShotKind.Attacker);
                var (side, slot) = targets[0];
                float p = Math.Clamp((a - CutTime) / (Directions.ShotEnd - CutTime), 0f, 1f);
                float swing = MathF.Sin(MathF.PI * Smooth(p));
                // Round a foe the way of its open side; round the player's own the way away from the trainer behind it
                float yaw = side == BattleSide.Enemy ? OrbitSwingFoe * swing : -OrbitSwingOwn * swing;
                return (targets.Count == 1 ? Close(places, side, slot, 3.6f, yaw) : Target(3.6f), ShotKind.Orbit);
            }
        }
        return MoveShot(anim, places, move);
    }

    // ------------------------------------------------------------------ a Max Move's finisher (plan 25 · YD2)

    /// <summary>The Max Move finisher's beats (style guide, "Camera (G8)", "A Max Move"), in shown seconds.</summary>
    public const float MaxWhip = 0.08f, MaxPunchHold = 0.4f, MaxPullTime = 0.5f, MaxLetGo = 1.4f;

    /// <summary>The finisher's frames, in the user's or the target's heights: the user from below, the target held, the punch-in, the pull-back.</summary>
    public const float MaxUserFrame = 3.2f, MaxTargetFrame = 3.4f, MaxPunchFrame = 2.1f, MaxPullFrame = 4.6f;

    /// <summary>How far below level the user's shot looks up at it, degrees.</summary>
    public const float MaxUserPitchDeg = -4f;

    /// <summary>The turn of the player's own user shot from the overview's side (radians): to the east of it.</summary>
    public const float MaxOwnYaw = 0.55f;

    /// <summary>
    /// A Max Move's finisher at its shown age (plan 25 · YD2): the user from below, the whip across the stage onto the
    /// target from where the camera stood, a punch-in held through the hit-stop, a pull-back wide enough for the set
    /// piece, and nothing (null) once it lets go at <see cref="MaxLetGo"/>; a miss is held on its target to the
    /// ordinary move's end. A pure function of the cue and the places.
    /// </summary>
    public static CameraShot? MaxMoveShot(BattleAnimator anim, FxPlaces places, EffectCue move)
    {
        float a = move.ShownAge;
        const float I = BattleAnimator.ImpactTime;
        var targets = TargetsOf(anim, move);
        if (a >= MaxLetGo || (!move.Landed && a >= MoveShotEnd)) return null;
        var user = MaxUserShot(places, move.FromSide, move.FromSlot, PairYaw(anim, move.FromSide, move.FromSlot));
        if (a < CutTime) return user;
        // Onto the player's own from across the stage there is no whip: from where the foe's shot stands the player's
        // platform is too near to look at, and an ease would pass it, so it cuts as an ordinary move's attacker does
        if (targets.TrueForAll(t => t.Side == BattleSide.Player) && move.FromSide == BattleSide.Enemy && (a < I || !move.Landed))
            return MaxTargetShot(places, targets, MaxTargetFrame);
        if (a < I || !move.Landed)
        {
            // The whip: the camera stays and swings its aim onto the target, its lens fitting it
            float h = targets.Count == 1 ? places.Height(targets[0].Side, targets[0].Slot) : places.Height(move.ToSide, move.ToSlot);
            var aim = targets.Count == 1 ? places.Body(targets[0].Side, targets[0].Slot) : TargetShot(places, targets, MaxTargetFrame).Target;
            float dist = Math.Max(1f, Vector3.Distance(user.Position, aim));
            float fit = Math.Clamp(2f * MathF.Atan(h * MaxTargetFrame / (2f * dist)) * 180f / MathF.PI, 12f, WidestFov);
            float s = Smooth((a - CutTime) / MaxWhip);
            return new CameraShot(user.Position, Vector3.Lerp(user.Target, aim, s), user.Fov + (fit - user.Fov) * s);
        }
        if (a < I + MaxPunchHold) return MaxTargetShot(places, targets, MaxPunchFrame);
        float pull = Smooth((a - I - MaxPunchHold) / MaxPullTime);
        return MaxTargetShot(places, targets, MaxPunchFrame + (MaxPullFrame - MaxPunchFrame) * pull);
    }

    /// <summary>The least a shot of the player's own Pokémon frames in the finisher, world units: so small a body's punch-in keeps the camera clear of the player's platform.</summary>
    public const float MaxOwnLeast = 2.2f;

    /// <summary>A Max Move's target framed at <paramref name="scale"/> of its height, the player's own never under <see cref="MaxOwnLeast"/>.</summary>
    private static CameraShot MaxTargetShot(FxPlaces places, List<(BattleSide Side, int Slot)> targets, float scale)
    {
        if (targets.Count == 1 && targets[0].Side == BattleSide.Player)
        {
            float h = places.Height(BattleSide.Player, targets[0].Slot);
            return Close(places, BattleSide.Player, targets[0].Slot, Math.Max(scale, MaxOwnLeast / h));
        }
        return TargetShot(places, targets, scale);
    }

    /// <summary>A Max Move's user from below: from its own side (the foe's turn or the player's from its right), pitched up at it, never into the ground.</summary>
    /// <param name="pairYaw">In a battle of two or more a side, an end place's turn to its outer side (<see cref="PairYaw"/>), away from its partner; null in a single.</param>
    public static CameraShot MaxUserShot(FxPlaces places, BattleSide side, int slot, float? pairYaw = null)
    {
        float h = places.Height(side, slot);
        var feet = places.Feet(side, slot);
        var focus = feet + Vector3.UnitY * h * 0.5f;
        float lift = MaxUserPitchDeg * MathF.PI / 180f - BattleStage.PitchDeg * MathF.PI / 180f;
        var shot = side == BattleSide.Enemy
            ? Frame(focus, h * MaxUserFrame, -0.18f, lift, limitZ: FoeShotLimit)
            // The player's own from its left (east), away from where its trainer stands to call a Dynamax: the first
            // Max Move of a battle comes in the turn of the call, while the trainer still stands at the platform's west
            : Frame(focus, Math.Max(h * MaxUserFrame, MaxOwnLeast), pairYaw ?? MaxOwnYaw, lift);
        float floor = feet.Y + 0.25f;
        return shot.Position.Y >= floor ? shot : shot with { Position = shot.Position with { Y = floor } };
    }

    // ------------------------------------------------------------------ a giant's growth (plan 25 · YD1)

    /// <summary>How long before a growth's or an end's own end the giant shot lets go, eased back to the overview.</summary>
    public const float GiantLetGo = 0.3f;

    /// <summary>The grown body's frame in the giant shot (its height times this), and where it looks up the body (a share of its height).</summary>
    public const float GiantFrame = 1.7f, GiantLook = 0.45f;

    /// <summary>The giant shot's pitch: this far below level, looking up (degrees).</summary>
    public const float GiantPitchDeg = -5f;

    /// <summary>The turn of the player's own giant shot from the overview's side (radians), behind its right shoulder; the other way for the first of two or more.</summary>
    public const float GiantOwnYaw = 0.75f;

    /// <summary>The turn of an end place's own shots to its outer side in a battle of two or more a side (radians): side-on, the partner behind it.</summary>
    public const float PairOuterYaw = 1.5f;

    /// <summary>
    /// The player's own end place of two or more (plan 25's leftovers, the doubles): its giant shot and Max Move user shot
    /// turned to its outer side (the first, screen-left, to the west; the last to the east), so the partner stands
    /// behind the giant and further off, where from the overview's side it stood as near as the giant beside it. Null for
    /// a single, the foe's side and a middle place, which keep their own turns.
    /// </summary>
    public static float? PairYaw(BattleAnimator anim, BattleSide side, int slot)
    {
        int slots = anim.SlotsOf(side);
        if (side != BattleSide.Player || slots < 2) return null;
        if (slot == 0) return -PairOuterYaw;
        return slot == slots - 1 ? PairOuterYaw : null;
    }

    /// <summary>The narrowest lens the giant shot takes (degrees); the widest is <see cref="WidestFov"/>.</summary>
    public const float GiantNarrowest = 14f;

    /// <summary>A foe's trainer who calls a Dynamax, in the frame: their height times this.</summary>
    public const float CallFrame = 2.6f;

    /// <summary>The newest Dynamax or end of one still before its let-go, or null.</summary>
    public static EffectCue? GiantCueOf(BattleAnimator anim)
    {
        for (int i = anim.Cues.Count - 1; i >= 0; i--)
        {
            var c = anim.Cues[i];
            if (c.Kind is CueKind.Dynamax or CueKind.DynamaxEnd && c.Age < c.Length - GiantLetGo) return c;
            // The Mega Evolution of a Mega Dynamax takes the giant shot through its light, and never lets go (plan 25 · YD4)
            if (c.Kind == CueKind.Mega && c.MegaMax) return c;
        }
        return null;
    }

    /// <summary>
    /// The Mega Evolution of a Mega Dynamax whose growth hasn't come yet, held on its place once its own light is over
    /// (plan 25 · YD4): null once the growth begins, or its Pokémon is gone, fainting or going back.
    /// </summary>
    public static EffectCue? MegaMaxHeld(BattleAnimator anim)
    {
        if (anim.MegaMaxHold is not { } held) return null;
        var v = anim[held.ToSide, held.ToSlot];
        return v.Present && v.FaintAge < 0f && v.RecallAge < 0f && !v.Dynamaxed ? held : null;
    }

    /// <summary>
    /// The giant shot (style guide, "Camera (G8)", "A giant's growth"): through a trainer's call, the trainer and their
    /// platform; through the growth, low and looking up the body, the camera where a frame of the grown body would put
    /// it and its lens widening as the body grows. A pure function of the cue and the places.
    /// </summary>
    public static CameraShot GiantShot(BattleAnimator anim, FxPlaces places, EffectCue cue)
    {
        var side = cue.ToSide;
        int slot = cue.ToSlot;
        bool player = side == BattleSide.Player;
        if (cue.Kind == CueKind.Dynamax && cue.Age < cue.Lead) return CallShot(places, player, slot);

        var v = anim[side, slot];
        float h = places.Height(side, slot);
        bool paired = anim.Paired(side);
        float now = BattleAnimator.GiantOf(v, player, paired);
        float grown = h / Math.Max(0.05f, now) * BattleAnimator.GiantScale(player, paired);
        var feet = places.Feet(side, slot);
        float lift = GiantPitchDeg * MathF.PI / 180f - BattleStage.PitchDeg * MathF.PI / 180f;
        // The player's own from behind its right shoulder; in a battle of two or more a side an end place's from its outer
        // side, the partner hidden behind it, where it stood as near as the giant across the picture's middle
        float yaw = player ? PairYaw(anim, side, slot) ?? -GiantOwnYaw : -0.18f;
        var at = Frame(feet + Vector3.UnitY * grown * GiantLook, grown * GiantFrame, yaw, lift, 30f, player ? float.PositiveInfinity : FoeShotLimit);
        var target = feet + Vector3.UnitY * h * GiantLook;
        float dist = Math.Max(1f, Vector3.Distance(at.Position, target));
        float fov = Math.Clamp(2f * MathF.Atan(h * GiantFrame / (2f * dist)) * 180f / MathF.PI, GiantNarrowest, WidestFov);
        return new CameraShot(at.Position, target, fov);
    }

    /// <summary>A trainer's call before a Dynamax: the foe's trainer and their platform from the front, or the player's own platform from its right.</summary>
    public static CameraShot CallShot(FxPlaces places, bool player, int slot)
    {
        if (player) return Close(places, BattleSide.Player, slot, 4.2f, 0.35f);
        float h = TrainerHeight * BattleRenderer.CallerScale(false);
        var spot = BattleStage.CallSpot(false);
        var pokemon = places.Feet(BattleSide.Enemy, slot);
        var focus = Vector3.Lerp(new Vector3(pokemon.X, 0, pokemon.Z), spot, 0.55f) + Vector3.UnitY * (pokemon.Y + h * 0.55f);
        return Frame(focus, h * CallFrame, -0.18f, 0.06f, limitZ: FoeShotLimit);
    }

    /// <summary>How wide the shot of a turning turntable is, in the Pokémon's heights (a send-out's is 3.6): plan 14 · B7.</summary>
    public const float RotationShotScale = 4.4f;

    /// <summary>A trainer's height in their rig's own units, which the battle scales up (<see cref="BattleRenderer.SpeakerAt"/>).</summary>
    public const float TrainerHeight = 1.6f;

    /// <summary>
    /// A trainer who speaks (plan 11 · C13): a shot of them beside their Pokémon, from the front as the foe's shots
    /// are, centred a little toward the trainer at the edge of the platform they come back to (so they walk into the
    /// frame), and set high enough that their feet stand clear of the message box over the picture's lowest fifth.
    /// </summary>
    public static CameraShot SpeakerShot(SpeakingTrainer speaking, bool two, FxPlaces places)
    {
        float scale = two ? 2.1f : 2.3f;
        float h = TrainerHeight * scale;
        var spot = BattleStage.SpeakerSpot(speaking.Second);
        var pokemon = places.Feet(BattleSide.Enemy, speaking.Second ? 1 : 0);
        var focus = Vector3.Lerp(new Vector3(pokemon.X, 0, pokemon.Z), spot, 0.6f) + Vector3.UnitY * (pokemon.Y + h * 0.55f);
        return Frame(focus, h * 2.2f, -0.18f, 0.06f, limitZ: FoeShotLimit);
    }

    /// <summary>Every place the newest move is landing on (a move that hits both foes has a cue for each).</summary>
    private static List<(BattleSide Side, int Slot)> TargetsOf(BattleAnimator anim, EffectCue move)
    {
        var list = new List<(BattleSide, int)>();
        foreach (var c in anim.Cues)
            if (c.Kind == CueKind.Move && c.Move == move.Move && c.FromSide == move.FromSide && c.FromSlot == move.FromSlot
                && MathF.Abs(c.Age - move.Age) < 0.05f && !c.OnSelf && !list.Contains((c.ToSide, c.ToSlot)))
                list.Add((c.ToSide, c.ToSlot));
        if (list.Count == 0) list.Add((move.ToSide, move.ToSlot));
        return list;
    }

    /// <summary>A shot of one place or of several (framed together, from the side of the first).</summary>
    private static CameraShot TargetShot(FxPlaces places, List<(BattleSide Side, int Slot)> targets, float scale)
    {
        if (targets.Count == 1) return Close(places, targets[0].Side, targets[0].Slot, scale);
        var focus = Vector3.Zero;
        float h = 0f, spread = 0f;
        foreach (var (side, slot) in targets)
        {
            focus += places.Body(side, slot);
            h = Math.Max(h, places.Height(side, slot));
        }
        focus /= targets.Count;
        foreach (var (side, slot) in targets) spread = Math.Max(spread, Vector3.Distance(places.Body(side, slot), focus));
        bool allPlayer = targets.TrueForAll(t => t.Side == BattleSide.Player);
        bool allEnemy = targets.TrueForAll(t => t.Side == BattleSide.Enemy);
        if (!allPlayer && !allEnemy) return Overview(0f);
        return Frame(focus, Math.Max(h * scale, spread * 3.2f), allEnemy ? -0.18f : -0.75f, 0.04f,
            limitZ: allEnemy ? FoeShotLimit : float.PositiveInfinity);
    }

    /// <summary>Follows a thrown ball: the trainer's throw, the flight to the foe, close on it while it wobbles.</summary>
    private static (CameraShot, ShotKind, EffectCue?) BallShot(BattleAnimator anim, BallThrowView ball, FxPlaces places)
    {
        var (phase, progress, _) = BattleAnimator.BallStage(ball.Age, ball.Shakes, ball.Critical);
        switch (phase)
        {
            case BallPhase.RunIn:
                return (ThrowShot(anim.Time), ShotKind.Throw, null);
            case BallPhase.Flight:
            {
                // From behind the thrower, turning to where the ball is going and zooming in as it gets there (not
                // so far that its arc leaves the frame): from in front of the player's platform the ball would come
                // from behind the camera
                var from = ThrowShot(anim.Time);
                float h = places.Height(BattleSide.Enemy, ball.Slot);
                var to = BattleBall.CaptureOpen(places, ball.Slot);
                float fit = 2f * MathF.Atan(h * 4.5f / (2f * Vector3.Distance(from.Position, to))) * 180f / MathF.PI;
                float zoom = progress * progress * (3f - 2f * progress);
                return (new CameraShot(from.Position, to, OverviewFov + (Math.Clamp(fit, 15f, OverviewFov) - OverviewFov) * zoom), ShotKind.Throw, null);
            }
            case BallPhase.Open:
            case BallPhase.Rattle:
            case BallPhase.Drop:
            case BallPhase.Burst:
                return (Close(places, BattleSide.Enemy, ball.Slot, 3.0f), ShotKind.Ball, null);
            default:
            {
                // Close on the ball lying on the platform
                var feet = places.Feet(BattleSide.Enemy, ball.Slot);
                return (Frame(feet + Vector3.UnitY * 0.35f, 2.0f, -0.12f, 0.08f, limitZ: FoeShotLimit), ShotKind.BallClose, null);
            }
        }
    }
}
