using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>A gate of the sledge run (plan 46 · CP22): its middle in metres, the way through it (a unit length) and how far out its poles stand.</summary>
public readonly record struct SledgeGate(double X, double Y, double Z, double WayX, double WayZ, double Half);

/// <summary>
/// Viorica Ghețaru's sledge run (plan 46 · CP22, its owed trial; rulings, "Carpathia's trials in the open"): her sledge
/// ridden from the doline's rim at Brumari down the path into it, in at the ice cave's mouth and round the giant's bone
/// through the four vaults, by <see cref="Gates"/> gates one after another, to the bone before her glass runs out.
/// <para>
/// The sledge has a heading and a speed of its own and the body only goes where it takes it (<see cref="OpenBody.Carried"/>):
/// a slope speeds it, the ground and the air slow it, the stick turns it (the faster it goes, the wider), kicks it along
/// while it is slow and, held against its way, brakes it. A wall takes most of its speed. Everything goes by the open
/// field's ticks, the four operations and the square root: no chance and no clock. A run is never saved. GPU-free.
/// </para>
/// </summary>
public sealed class SledgeRide
{
    /// <summary>The story's variable: 0 not asked for, <see cref="Under"/> under way, <see cref="Done"/> run in time.</summary>
    public const string Var = "VAR_CARPATHIA_SLEDGE";
    public const int Under = 1, Done = 2;

    /// <summary>The flag that has Viorica at the bone with her glass while a run is under way.</summary>
    public const string WatchesFlag = "FLAG_CARPATHIA_GHETARU_WATCHES";

    /// <summary>The scripts the game starts at its ends, in <see cref="File"/>.</summary>
    public const string File = "pestera_ghetarului", WonScript = "SledgeInTime", LostScript = "SledgeTooLate";

    /// <summary>The marker the player is put on for it, at the path's head.</summary>
    public const string Start = "sledge_start";

    public const int Seconds = 45;

    /// <summary>The fastest the sledge goes, and how fast a kicking foot can bring it, metres a second.</summary>
    public const double Fastest = 14, KickedTo = 6.5;

    /// <summary>What speeds and slows it, metres a second a second: a foot's kick, a foot's brake, the snow under the runners, and the air by the square of the speed.</summary>
    public const double Kick = 3.2, Brake = 8, Drag = 0.35, Air = 0.006;

    /// <summary>The share of its weight a slope lends it.</summary>
    public const double Slope = 0.75;

    /// <summary>How fast it turns, radians a second: standing, and at its fastest.</summary>
    public const double TurnsSlow = 2.9, TurnsFast = 1.5;

    /// <summary>How near a gate's middle counts as through it, over its half width, in metres.</summary>
    public const double Past = 0.8;

    /// <summary>The gates in their order: the bend of the path, the lane, the mouth, the east vaults, the north, the west and the bone.</summary>
    public static readonly IReadOnlyList<SledgeGate> Gates = new[]
    {
        Gate(-918, 60, -235, -16, -10, 2.6), Gate(-938, 45, -250, -12, -9, 2.6), Gate(-960, 34, -276, 0, -1, 2.8),
        Gate(-945, 34, -340, 5, -6, 3.6), Gate(-943, 34, -364, -2, -6, 3.6), Gate(-960, 34, -368, -1, 0, 3.6),
        Gate(-977, 34, -364, -2, 6, 3.6), Gate(-976, 34, -341, 5, 6, 3.6), Gate(-960, 34, -335.5, 1, 0, 3.6)
    };

    private static SledgeGate Gate(double x, double y, double z, double wx, double wz, double half)
    {
        double l = Math.Sqrt(wx * wx + wz * wz);
        return new SledgeGate(x, y, z, wx / l, wz / l, half);
    }

    /// <summary>Where a rider who knows the run steers, a gate's own middles among them (the autopilot's line).</summary>
    private static readonly (double X, double Z, int Gate)[] Line =
    {
        (-901, -222, 0), (-910, -230, 0), (-918, -235, 0), (-926, -240, 1), (-938, -250, 1), (-949, -257.5, 2), (-957, -262, 2), (-960, -270, 2), (-960, -276, 2),
        (-960, -300, 3), (-960, -325, 3), (-953, -333, 3), (-945, -340, 3), (-942, -352, 4), (-943, -364, 4), (-951, -369, 5), (-960, -368, 5), (-969, -369, 6),
        (-977, -364, 6), (-978, -352, 7), (-976, -341, 7), (-968, -335, 8), (-960, -335.5, 8), (-950, -335.5, 8)
    };

    public int Next { get; private set; }
    public int TicksLeft { get; private set; } = Seconds * OpenClock.TicksPerSecond;
    public bool Won => Next >= Gates.Count;
    public bool Lost => !Won && TicksLeft <= 0;
    public bool Over => Won || Lost;
    public int SecondsLeft => (TicksLeft + OpenClock.TicksPerSecond - 1) / OpenClock.TicksPerSecond;

    /// <summary>The sledge's speed, metres a second, and its heading, a unit length east and south.</summary>
    public double Speed { get; private set; }
    public double Hx { get; private set; }
    public double Hz { get; private set; }

    /// <summary>How it leans into its turn, −1 (left) to 1 (right), eased (the picture's).</summary>
    public double Lean { get; private set; }

    /// <summary>The slope it stands on along its way, the rise over the run, eased (the picture's).</summary>
    public double Rise { get; private set; }

    /// <summary>What the last tick brought (what is heard): a gate passed, a wall struck.</summary>
    public bool Passed { get; private set; }
    public bool Struck { get; private set; }

    /// <summary>The walls struck.</summary>
    public int Bumps { get; private set; }

    private int sinceStruck = OpenClock.TicksPerSecond;
    private int leg;

    public SledgeRide(double headingX, double headingZ)
    {
        double l = Math.Sqrt(headingX * headingX + headingZ * headingZ);
        (Hx, Hz) = l < 1e-9 ? (-1, 0) : (headingX / l, headingZ / l);
    }

    /// <summary>The run given up (the player's Menu button): lost, unless already won.</summary>
    public void GiveUp() { if (!Won) TicksLeft = 0; }

    /// <summary>
    /// Before the body's tick: the sledge turned, kicked, braked and carried by its slope as the stick has it. Gives the
    /// body's own steering, straight along the heading, with the pace it is to take set on it.
    /// </summary>
    public OpenInput Steer(OpenBody body, OpenInput stick)
    {
        double tilt = Math.Min(1, Math.Sqrt(stick.StickX * stick.StickX + stick.StickZ * stick.StickZ));
        const double tick = 1.0 / OpenClock.TicksPerSecond;
        double wanted = 0, speed = Speed;
        if (body.Grounded)
        {
            // (a unit of slope is the rise over the run; its sine is what its weight goes by)
            speed -= OpenBody.Gravity * Slope * Rise / Math.Sqrt(1 + Rise * Rise) * tick;
            if (tilt > OpenBody.DeadZone)
            {
                double sx = stick.StickX / tilt, sz = stick.StickZ / tilt;
                double along = sx * Hx + sz * Hz, across = Hx * sz - Hz * sx;
                if (along < -0.6 && speed > 0.6) speed -= Brake * tilt * tick;
                else
                {
                    // Turned toward the stick, wider the faster it goes: a small turn of the heading, made a unit length again
                    double rate = TurnsSlow + (TurnsFast - TurnsSlow) * Math.Min(1, speed / Fastest);
                    double most = rate * tilt * tick;
                    double turn = along > 0 ? Math.Clamp(across, -most, most) : across >= 0 ? most : -most;
                    double hx = Hx - Hz * turn, hz = Hz + Hx * turn, l = Math.Sqrt(hx * hx + hz * hz);
                    (Hx, Hz) = (hx / l, hz / l);
                    wanted = most > 0 ? turn / most : 0;
                    // (a turn scrubs a little of its speed off)
                    speed -= Math.Abs(wanted) * speed * 0.10 * tick;
                    if (speed < KickedTo) speed = Math.Min(KickedTo, speed + Kick * tilt * tick);
                }
            }
            speed -= (Drag + Air * speed * speed) * tick;
        }
        Speed = Math.Clamp(speed, 0, Fastest);
        Lean += (wanted * Math.Min(1, Speed / 5) - Lean) * 0.05;
        body.Carried = Speed;
        return Speed < 0.02 ? OpenInput.None : new OpenInput(Hx, Hz);
    }

    /// <summary>After the body's tick: what it met, the slope it is on, the gates and the clock.</summary>
    public void After(OpenPos before, OpenPos now, OpenBody body)
    {
        Passed = Struck = false;
        if (Over) return;
        TicksLeft--;
        sinceStruck++;
        double dx = now.MetresX - before.MetresX, dz = now.MetresZ - before.MetresZ, dy = now.MetresY - before.MetresY;
        double went = Math.Sqrt(dx * dx + dz * dz), asked = Speed / OpenClock.TicksPerSecond;
        double rise = went > 0.004 && body.Grounded ? Math.Clamp(dy / went, -1, 1) : 0;
        Rise += (rise - Rise) * 0.08;
        // Held up by a wall: what it was going into it is lost, and a hard one is heard
        if (body.Pushes > 0 && asked > 0.004)
        {
            double kept = Math.Clamp((dx * Hx + dz * Hz) / asked, 0, 1);
            if (kept < 0.92)
            {
                if (kept < 0.75 && Speed > 2.5 && sinceStruck > OpenClock.TicksPerSecond / 2)
                {
                    Struck = true;
                    Bumps++;
                    sinceStruck = 0;
                    Speed *= 0.45;
                }
                else Speed *= 1 - (1 - kept) * 0.06;
                // It slides along what it met
                if (went > 0.002)
                {
                    double hx = Hx + dx / went * 0.12, hz = Hz + dz / went * 0.12, l = Math.Sqrt(hx * hx + hz * hz);
                    if (l > 1e-6) (Hx, Hz) = (hx / l, hz / l);
                }
            }
        }
        var gate = Gates[Next];
        double gx = now.MetresX - gate.X, gz = now.MetresZ - gate.Z, reach = gate.Half + Past;
        if (gx * gx + gz * gz > reach * reach || Math.Abs(now.MetresY - gate.Y) > 6) return;
        Next++;
        Passed = true;
    }

    /// <summary>The stick of a rider who knows the run (a tool's and a test's): along its line, easing off before the bends.</summary>
    public OpenInput Autopilot(OpenPos at)
    {
        double x = at.MetresX, z = at.MetresZ;
        while (leg < Line.Length - 1)
        {
            double lx = Line[leg].X - x, lz = Line[leg].Z - z;
            double near = 2.5 + Speed * 0.22;
            if (lx * lx + lz * lz > near * near) break;
            leg++;
        }
        double dx = Line[leg].X - x, dz = Line[leg].Z - z, l = Math.Sqrt(dx * dx + dz * dz);
        if (l < 1e-6) return OpenInput.None;
        dx /= l;
        dz /= l;
        double along = dx * Hx + dz * Hz;
        // Too fast for the bend it is come to: a foot down
        if (along < 0.75 && Speed > 6) return new OpenInput(-Hx, -Hz);
        return new OpenInput(dx, dz);
    }
}
