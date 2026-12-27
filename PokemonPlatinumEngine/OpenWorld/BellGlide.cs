using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>A reed tower of the bell glide (plan 46 · CP19): its middle and its deck's height, in metres.</summary>
public readonly record struct ReedTower(double X, double Z, double Deck);

/// <summary>A column of warm air over the delta: its middle and how far round it lifts, in metres.</summary>
public readonly record struct WarmAir(double X, double Z, double Radius);

/// <summary>
/// Pavel Stufaru's bell glide (plan 46 · CP19, its owed trial; rulings, "Carpathia's trials in the open"): under a wing of
/// his own from the first of the delta's reed towers to the next and the next, each tower's bell rung by coming down on
/// its deck, before the hum of his own bell has died away.
/// <para>
/// On a deck the player walks; off its edge the glide's button opens the wing and folds it again, on a grant that is the
/// trial's alone (<see cref="Grants"/>), whatever the story has granted. Open, the wing has a heading and a speed of its
/// own (<see cref="OpenBody.Carried"/>) and sinks slower than a walker's glide (<see cref="OpenBody.Lift"/>); over the
/// warm air between the towers, where the birds circle, it rises. Whoever comes down anywhere but on a deck is taken back
/// up to the last tower rung, and only the time is lost. Everything goes by the open field's ticks, the four operations
/// and the square root: no chance and no clock. A glide is never saved. GPU-free.
/// </para>
/// </summary>
public sealed class BellGlide
{
    /// <summary>The story's variable: 0 not asked for, <see cref="Under"/> under way, <see cref="Done"/> every bell rung in time.</summary>
    public const string Var = "VAR_CARPATHIA_BELLS";
    public const int Under = 1, Done = 2;

    /// <summary>The flag that has Pavel on the last tower while a glide is under way.</summary>
    public const string WatchesFlag = "FLAG_CARPATHIA_STUFARU_WATCHES";

    /// <summary>The scripts the game starts at its ends, in <see cref="File"/>.</summary>
    public const string File = "plaureni", WonScript = "BellsRung", LostScript = "BellsTooLate";

    /// <summary>The marker the player is put on for it, on the first tower's deck.</summary>
    public const string Start = "bells_start";

    /// <summary>What the trial lets the body do while it is under way: the glide, and nothing the story hasn't given besides.</summary>
    public const MovementGrants Grants = MovementGrants.Glide;

    public const int Seconds = 150;

    /// <summary>How fast the wing flies, metres a second: held back, let be, and leant into.</summary>
    public const double Slow = 4.5, Cruise = 7.0, Fast = 9.0;

    /// <summary>How fast it turns, radians a second, slow and fast.</summary>
    public const double TurnsSlow = 1.7, TurnsFast = 1.15;

    /// <summary>What the wing takes off a glide's sink, and what warm air adds to that, metres a second.</summary>
    public const double WingLift = 0.8, WarmLift = 3.4;

    /// <summary>The height past which the warm air lifts no more, in metres.</summary>
    public const double Ceiling = 27;

    /// <summary>Half a deck's side, in metres.</summary>
    public const double HalfDeck = 2.7;

    /// <summary>How long somebody who came down elsewhere sits there before being taken back up, in ticks.</summary>
    public const int DownTicks = OpenClock.TicksPerSecond;

    /// <summary>The towers in their order (places/plaureni.json and poiana_ielelor.json lay them): the first is set off from, each of the others has its bell to ring.</summary>
    public static readonly IReadOnlyList<ReedTower> Towers = new ReedTower[]
    {
        new(1438, 494, 17), new(1436, 441, 15.5), new(1384, 440, 15.5), new(1334, 442, 15), new(1322, 492, 15), new(1284, 520, 14), new(1319, 545, 12)
    };

    /// <summary>The warm air on the way to each tower after the first, a little off the straight way to it.</summary>
    public static readonly IReadOnlyList<WarmAir> Warm = new WarmAir[]
    {
        new(1444, 467, 8), new(1410, 432, 8), new(1359, 449, 8), new(1334, 468, 8), new(1300, 500, 8), new(1297, 540, 7)
    };

    public static int Bells => Towers.Count - 1;

    /// <summary>The tower whose bell is to be rung next (its number in <see cref="Towers"/>), and the bells rung.</summary>
    public int Next { get; private set; } = 1;
    public int Rung => Next - 1;

    public int TicksLeft { get; private set; } = Seconds * OpenClock.TicksPerSecond;
    public bool Won => Next >= Towers.Count;
    public bool Lost => !Won && TicksLeft <= 0;
    public bool Over => Won || Lost;
    public int SecondsLeft => (TicksLeft + OpenClock.TicksPerSecond - 1) / OpenClock.TicksPerSecond;

    /// <summary>Whether the wing is open, its speed and its heading (a unit length east and south).</summary>
    public bool Flying { get; private set; }
    public double Speed { get; private set; }
    public double Hx { get; private set; }
    public double Hz { get; private set; }

    /// <summary>How it banks, −1 (left) to 1 (right), eased (the picture's).</summary>
    public double Bank { get; private set; }

    /// <summary>Whether warm air holds the wing up now.</summary>
    public bool Rising { get; private set; }

    /// <summary>What the last tick brought: a bell rung (its tower's number, or 0), and somebody come down elsewhere to be taken back up.</summary>
    public int RangNow { get; private set; }
    public bool TakeBack { get; private set; }

    /// <summary>The times somebody was taken back up.</summary>
    public int Falls { get; private set; }

    private int down, falling;

    public BellGlide(double headingX, double headingZ)
    {
        double l = Math.Sqrt(headingX * headingX + headingZ * headingZ);
        (Hx, Hz) = l < 1e-9 ? (0, -1) : (headingX / l, headingZ / l);
    }

    /// <summary>The glide given up (the player's Menu button): lost, unless already won.</summary>
    public void GiveUp() { if (!Won) TicksLeft = 0; }

    /// <summary>The tower set off from again after a fall: the last one rung, or the first.</summary>
    public ReedTower Last => Towers[Next - 1];

    /// <summary>The way from <see cref="Last"/> to the next tower, a unit length.</summary>
    public (double X, double Z) WayOn
    {
        get
        {
            var (a, b) = (Last, Towers[Math.Min(Next, Towers.Count - 1)]);
            double dx = b.X - a.X, dz = b.Z - a.Z, l = Math.Sqrt(dx * dx + dz * dz);
            return l < 1e-9 ? (0, -1) : (dx / l, dz / l);
        }
    }

    /// <summary>
    /// Before the body's tick: a walker's stick as it is on a deck and in a fall; with the wing open, its turn, its speed
    /// and its lift set on the body, and the steering straight along its heading.
    /// </summary>
    public OpenInput Steer(OpenBody body, OpenInput stick)
    {
        const double tick = 1.0 / OpenClock.TicksPerSecond;
        bool open = body.Stance == OpenStance.Gliding;
        if (!open)
        {
            Flying = Rising = false;
            Bank -= Bank * 0.05;
            body.Carried = null;
            body.Lift = 0;
            return stick;
        }
        if (!Flying)
        {
            // Opened: off the way the body faces, at the wing's own pace
            Flying = true;
            double yaw = OpenYaw.Radians(body.Yaw);
            (Hx, Hz) = (Math.Sin(yaw), Math.Cos(yaw));
            Speed = Cruise;
        }
        double tilt = Math.Min(1, Math.Sqrt(stick.StickX * stick.StickX + stick.StickZ * stick.StickZ));
        double wanted = 0, pace = Cruise;
        if (tilt > OpenBody.DeadZone)
        {
            double sx = stick.StickX / tilt, sz = stick.StickZ / tilt;
            double along = sx * Hx + sz * Hz, across = Hx * sz - Hz * sx;
            if (along < -0.8) pace = Cruise + (Slow - Cruise) * tilt;
            else
            {
                if (along > 0.8) pace = Cruise + (Fast - Cruise) * tilt;
                double rate = TurnsSlow + (TurnsFast - TurnsSlow) * Math.Clamp((Speed - Slow) / (Fast - Slow), 0, 1);
                double most = rate * tilt * tick;
                double turn = along > 0 ? Math.Clamp(across, -most, most) : across >= 0 ? most : -most;
                double hx = Hx - Hz * turn, hz = Hz + Hx * turn, l = Math.Sqrt(hx * hx + hz * hz);
                (Hx, Hz) = (hx / l, hz / l);
                wanted = most > 0 ? turn / most : 0;
            }
        }
        Speed += Math.Clamp(pace - Speed, -3.5 * tick, 2.5 * tick);
        Bank += (wanted - Bank) * 0.03;
        Rising = body.Pos.MetresY < Ceiling && InWarmAir(body.Pos.MetresX, body.Pos.MetresZ);
        body.Lift = WingLift + (Rising ? WarmLift : 0);
        body.Carried = Speed;
        return new OpenInput(Hx, Hz, Jump: stick.Jump);
    }

    /// <summary>Whether a place is over any of the delta's warm air.</summary>
    public static bool InWarmAir(double x, double z)
    {
        foreach (var w in Warm)
            if ((x - w.X) * (x - w.X) + (z - w.Z) * (z - w.Z) <= w.Radius * w.Radius) return true;
        return false;
    }

    /// <summary>The tower whose deck a body stands on (its number), or −1.</summary>
    public static int DeckUnder(OpenPos at)
    {
        for (int i = 0; i < Towers.Count; i++)
        {
            var t = Towers[i];
            if (Math.Abs(at.MetresX - t.X) <= HalfDeck + 0.05 && Math.Abs(at.MetresZ - t.Z) <= HalfDeck + 0.05 && Math.Abs(at.MetresY - t.Deck) < 0.3) return i;
        }
        return -1;
    }

    /// <summary>After the body's tick: the deck it has come down on and its bell, or anywhere else and the way back up, and the clock.</summary>
    public void After(OpenPos now, OpenBody body)
    {
        RangNow = 0;
        TakeBack = false;
        if (Over) return;
        TicksLeft--;
        if (body.Stance is not (OpenStance.Standing or OpenStance.Swimming)) { down = 0; return; }
        int deck = body.Stance == OpenStance.Standing ? DeckUnder(now) : -1;
        if (deck == Next)
        {
            Next++;
            RangNow = deck;
            down = 0;
            return;
        }
        if (deck >= 0 && deck < Next) { down = 0; return; }
        if (++down < DownTicks) return;
        down = 0;
        Falls++;
        TakeBack = true;
    }

    /// <summary>
    /// The stick of a glider who knows the towers (a tool's and a test's): off the deck at a run, the wing open, round in
    /// the warm air until there is height enough, and on to the deck, folding over it.
    /// </summary>
    public OpenInput Autopilot(OpenPos at, OpenBody body)
    {
        if (Won) return OpenInput.None;
        double x = at.MetresX, y = at.MetresY, z = at.MetresZ;
        var next = Towers[Next];
        var warm = Warm[Next - 1];
        if (body.Stance == OpenStance.Standing)
        {
            falling = 0;
            var (wx, wz) = Toward(x, z, warm.X, warm.Z);
            return new OpenInput(wx, wz, Run: true);
        }
        double dx = next.X - x, dz = next.Z - z, far = Math.Sqrt(dx * dx + dz * dz);
        if (body.Stance == OpenStance.Falling)
        {
            var (fx, fz) = Toward(x, z, far < HalfDeck + 1 ? next.X : warm.X, far < HalfDeck + 1 ? next.Z : warm.Z);
            // (over the next deck the fall is meant)
            return new OpenInput(fx, fz, Run: true, Jump: far >= HalfDeck && ++falling == 20);
        }
        falling = 0;
        if (body.Stance != OpenStance.Gliding) return OpenInput.None;
        if (far < 1.2 && y > next.Deck) return new OpenInput(dx / Math.Max(far, 1e-6), dz / Math.Max(far, 1e-6), Jump: true);
        double needs = next.Deck + 1.0 + far / Cruise * (OpenBody.GlideSink - WingLift);
        if (y >= needs) return new OpenInput(dx / far, dz / far);
        // Not high enough yet: to the warm air, and round in it
        double rx = x - warm.X, rz = z - warm.Z, r = Math.Sqrt(rx * rx + rz * rz);
        if (r > warm.Radius * 0.75 || r < 1e-6)
        {
            var (ix, iz) = Toward(x, z, warm.X, warm.Z);
            return new OpenInput(ix, iz);
        }
        // (the tangent on the hand it is turning to already, a little inward)
        double side = Hx * -rz + Hz * rx >= 0 ? 1 : -1;
        double tx = -rz / r * side - rx / r * 0.5, tz = rx / r * side - rz / r * 0.5, tl = Math.Sqrt(tx * tx + tz * tz);
        return new OpenInput(tx / tl, tz / tl);
    }

    private static (double X, double Z) Toward(double x, double z, double tx, double tz)
    {
        double dx = tx - x, dz = tz - z, l = Math.Sqrt(dx * dx + dz * dz);
        return l < 1e-6 ? (0, 0) : (dx / l, dz / l);
    }
}
