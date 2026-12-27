using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// A buoy of the boat course (plan 46 · CP19): where it floats in metres, the way a boat goes past it (a unit length) and
/// the side it is passed on, where its arrow points: +1 to the right of that way, −1 to the left.
/// </summary>
public readonly record struct CourseBuoy(double X, double Z, double WayX, double WayZ, int Side)
{
    /// <summary>Which way its arrow points, a unit length: the water a boat passes it on.</summary>
    public (double X, double Z) Arrow => (-WayZ * Side, WayX * Side);
}

/// <summary>
/// Nicoleta Vălureanu's boat course (plan 46 · CP19, its owed trial; rulings, "Carpathia's trials in the open"): her
/// skiff sailed from the jetty's head at Pescărușa round <see cref="Buoys"/> one after another, each on the side its arrow
/// points to, and home to the jetty before the slack of the tide is over.
/// <para>
/// The boat has a heading and a speed of its own and the body only goes where it takes it (<see cref="OpenBody.Carried"/>),
/// swimming, on a grant of the trial's own (<see cref="Grants"/>). It gathers way slowly and loses it slowly, answers its
/// tiller only once it has some, and turns wider the faster it goes; the ebb sets it out to sea the while. The quay, the
/// moored boats, the jetty and the buoys hold it off and take its way from it. Everything goes by the open field's ticks,
/// the four operations and the square root: no chance and no clock. A course is never saved. GPU-free.
/// </para>
/// </summary>
public sealed class BuoyCourse
{
    /// <summary>The story's variable: 0 not asked for, <see cref="Under"/> under way, <see cref="Done"/> sailed in time.</summary>
    public const string Var = "VAR_CARPATHIA_BUOYS";
    public const int Under = 1, Done = 2;

    /// <summary>The flag that has Nicoleta on the jetty with her watch while a course is under way.</summary>
    public const string WatchesFlag = "FLAG_CARPATHIA_VALUREANU_WATCHES";

    /// <summary>The scripts the game starts at its ends, in <see cref="File"/>.</summary>
    public const string File = "pescarusa", WonScript = "BoatInTime", LostScript = "BoatTooLate";

    /// <summary>The marker the player is put on for it, afloat off the jetty's head.</summary>
    public const string Start = "boat_start";

    /// <summary>What the trial lets the body do while it is under way, whatever the story has granted.</summary>
    public const MovementGrants Grants = MovementGrants.Swim;

    public const int Seconds = 80;

    /// <summary>The fastest the boat sails, metres a second, and what the sail gives it at rest, a second a second (less as it nears its fastest).</summary>
    public const double Fastest = 8.5, Sail = 3.4;

    /// <summary>What the water takes from it, by its speed, and what a stick held against its way takes.</summary>
    public const double Drag = 0.16, Brake = 3.0;

    /// <summary>How fast it turns, radians a second: the most it answers its tiller, at the speed it does, and at its fastest.</summary>
    public const double TurnsMost = 1.55, AnswersAt = 3.2, TurnsFast = 1.05;

    /// <summary>The ebb: how it sets the boat, metres a second east and south.</summary>
    public const double EbbX = 0.35, EbbZ = 0.0;

    /// <summary>How far out from a buoy its line reaches, how big a buoy and a hull are round, in metres.</summary>
    public const double Reach = 14, BuoyRadius = 0.7, Hull = 1.0;

    /// <summary>The buoys in their order: down the harbour, round the far one under the casino, up the offing, round the one off the lighthouse and home.</summary>
    public static readonly IReadOnlyList<CourseBuoy> Buoys = new[]
    {
        new CourseBuoy(1508, 906, 0, 1, 1), new CourseBuoy(1503, 926, 0, 1, -1), new CourseBuoy(1512, 946, 0, 1, 1),
        new CourseBuoy(1508, 968, 1, 0, 1), new CourseBuoy(1519, 934, 0, -1, 1), new CourseBuoy(1523, 900, 0, -1, -1),
        new CourseBuoy(1512, 866, 0, -1, 1), new CourseBuoy(1519, 838, 0, -1, -1), new CourseBuoy(1509, 808, -1, 0, 1),
        new CourseBuoy(1510, 864, 0, 1, 1)
    };

    /// <summary>What lies in the harbour and holds a hull off, in metres (x0, z0, x1, z1): the jetty and the boats moored about it (places/pescarusa.json's monuments).</summary>
    public static readonly IReadOnlyList<(double X0, double Z0, double X1, double Z1)> Moored = new[]
    {
        (1478.0, 876.0, 1500.0, 880.0), (1484.0, 881.0, 1492.0, 883.8), (1487.0, 872.2, 1494.0, 874.8), (1491.0, 896.0, 1494.0, 905.0), (1494.0, 850.0, 1497.0, 858.0)
    };

    /// <summary>Where a sailor who knows the course steers.</summary>
    private static readonly (double X, double Z)[] Line =
    {
        (1504.5, 896), (1503.5, 906), (1505, 916), (1507.5, 926), (1508.5, 936), (1507, 946), (1503, 957), (1502, 968), (1506, 974.5), (1512, 973), (1516.5, 962), (1521.5, 948),
        (1523.5, 934), (1522, 920), (1518.5, 908), (1518, 898), (1517.5, 882), (1516.5, 866), (1516, 852), (1514.5, 838), (1515, 822), (1514, 808), (1509, 801.5), (1503.5, 806),
        (1503, 820), (1504.5, 845), (1505, 864), (1505, 880)
    };

    public int Next { get; private set; }
    public int TicksLeft { get; private set; } = Seconds * OpenClock.TicksPerSecond;
    public bool Won => Next >= Buoys.Count;
    public bool Lost => !Won && TicksLeft <= 0;
    public bool Over => Won || Lost;
    public int SecondsLeft => (TicksLeft + OpenClock.TicksPerSecond - 1) / OpenClock.TicksPerSecond;

    /// <summary>The boat's speed through the water, metres a second, and its heading, a unit length east and south.</summary>
    public double Speed { get; private set; }
    public double Hx { get; private set; }
    public double Hz { get; private set; }

    /// <summary>How it heels as it turns, −1 (left) to 1 (right), eased (the picture's).</summary>
    public double Heel { get; private set; }

    /// <summary>What the last tick brought (what is heard): a buoy passed, something struck.</summary>
    public bool Passed { get; private set; }
    public bool Struck { get; private set; }

    /// <summary>The times it struck something.</summary>
    public int Bumps { get; private set; }

    private int sinceStruck = OpenClock.TicksPerSecond;
    private int leg;

    public BuoyCourse(double headingX, double headingZ)
    {
        double l = Math.Sqrt(headingX * headingX + headingZ * headingZ);
        (Hx, Hz) = l < 1e-9 ? (0, 1) : (headingX / l, headingZ / l);
    }

    /// <summary>The course given up (the player's Menu button): lost, unless already won.</summary>
    public void GiveUp() { if (!Won) TicksLeft = 0; }

    /// <summary>
    /// Before the body's tick: the boat turned and driven as the stick has it, held off whatever floats or is moored, and
    /// set by the ebb. Gives the body's own steering, the way it is carried over the ground, with its pace set on it.
    /// </summary>
    public OpenInput Steer(OpenBody body, OpenInput stick)
    {
        const double tick = 1.0 / OpenClock.TicksPerSecond;
        double tilt = Math.Min(1, Math.Sqrt(stick.StickX * stick.StickX + stick.StickZ * stick.StickZ));
        double speed = Speed, wanted = 0;
        Struck = false;
        sinceStruck++;
        if (tilt > OpenBody.DeadZone)
        {
            double sx = stick.StickX / tilt, sz = stick.StickZ / tilt;
            double along = sx * Hx + sz * Hz, across = Hx * sz - Hz * sx;
            // (held against its way the sail is backed; from a standstill it is a turn that is asked for)
            if (along < -0.75 && speed > 1.5) speed -= Brake * tilt * tick;
            else
            {
                double rate = speed < AnswersAt ? TurnsMost * (0.35 + 0.65 * speed / AnswersAt)
                    : TurnsMost + (TurnsFast - TurnsMost) * Math.Min(1, (speed - AnswersAt) / (Fastest - AnswersAt));
                double most = rate * tilt * tick;
                double turn = along > 0 ? Math.Clamp(across, -most, most) : across >= 0 ? most : -most;
                double hx = Hx - Hz * turn, hz = Hz + Hx * turn, l = Math.Sqrt(hx * hx + hz * hz);
                (Hx, Hz) = (hx / l, hz / l);
                wanted = most > 0 ? turn / most : 0;
                speed += (Sail * tilt * (1 - speed / Fastest) - Math.Abs(wanted) * speed * 0.14) * tick;
            }
        }
        speed -= Drag * speed * (tilt > OpenBody.DeadZone ? 0.25 : 1) * tick;
        Speed = Math.Clamp(speed, 0, Fastest);
        Heel += (wanted * Math.Min(1, Speed / 5) - Heel) * 0.03;

        // The way over the ground: its own and the ebb's, less whatever goes into something it lies against
        double vx = Hx * Speed + EbbX, vz = Hz * Speed + EbbZ;
        double x = body.Pos.MetresX, z = body.Pos.MetresZ, took = 0;
        foreach (var b in Buoys) HoldOff(x - b.X, z - b.Z, BuoyRadius + Hull, ref vx, ref vz, ref took);
        foreach (var m in Moored)
            HoldOff(x - Math.Clamp(x, m.X0, m.X1), z - Math.Clamp(z, m.Z0, m.Z1), Hull, ref vx, ref vz, ref took);
        if (took > 0.2) Strike(took);
        double over = Math.Sqrt(vx * vx + vz * vz);
        body.Carried = over;
        return over < 0.02 ? OpenInput.None : new OpenInput(vx / over, vz / over);
    }

    /// <summary>What goes into a thing <paramref name="reach"/> away is taken out of the way over the ground, and a hull inside it is let out.</summary>
    private static void HoldOff(double dx, double dz, double reach, ref double vx, ref double vz, ref double took)
    {
        double d2 = dx * dx + dz * dz;
        if (d2 >= reach * reach) return;
        double d = Math.Sqrt(d2);
        double nx = d < 1e-6 ? 1 : dx / d, nz = d < 1e-6 ? 0 : dz / d;
        double into = -(vx * nx + vz * nz);
        if (into <= 0) return;
        vx += nx * into;
        vz += nz * into;
        took = Math.Max(took, into);
    }

    /// <summary>Way lost to what was struck: a hard blow is heard and takes more than half of it, a brush a little.</summary>
    private void Strike(double into)
    {
        if (into > 1.5 && sinceStruck > OpenClock.TicksPerSecond / 2)
        {
            Struck = true;
            Bumps++;
            sinceStruck = 0;
            Speed *= 0.45;
        }
        else Speed *= 0.985;
    }

    /// <summary>After the body's tick: the walls it met, the buoys and the clock.</summary>
    public void After(OpenPos before, OpenPos now, OpenBody body)
    {
        Passed = false;
        if (Over) return;
        TicksLeft--;
        double x0 = before.MetresX, z0 = before.MetresZ, x1 = now.MetresX, z1 = now.MetresZ;
        // Held up by the quay or the shore: what it was going into it is lost
        double asked = (body.Carried ?? 0) / OpenClock.TicksPerSecond;
        if (asked > 0.004)
        {
            double dx = x1 - x0, dz = z1 - z0, kept = Math.Sqrt(dx * dx + dz * dz) / asked;
            if (kept < 0.8) Strike((1 - kept) * Speed);
        }
        // Past the next buoy: across its line, on the side its arrow points to, the way the course goes
        var b = Buoys[Next];
        double was = (x0 - b.X) * b.WayX + (z0 - b.Z) * b.WayZ, along = (x1 - b.X) * b.WayX + (z1 - b.Z) * b.WayZ;
        if (was > 0 || along <= 0) return;
        var (ax, az) = b.Arrow;
        double outward = (x1 - b.X) * ax + (z1 - b.Z) * az;
        if (outward < 0 || outward > Reach) return;
        Next++;
        Passed = true;
    }

    /// <summary>The stick of a sailor who knows the course (a tool's and a test's): along its line, a little ahead.</summary>
    public OpenInput Autopilot(OpenPos at)
    {
        double x = at.MetresX, z = at.MetresZ;
        while (leg < Line.Length - 1)
        {
            double lx = Line[leg].X - x, lz = Line[leg].Z - z, near = 2.5 + Speed * 0.35;
            if (lx * lx + lz * lz > near * near) break;
            leg++;
        }
        double dx = Line[leg].X - x, dz = Line[leg].Z - z, l = Math.Sqrt(dx * dx + dz * dz);
        return l < 1e-6 ? OpenInput.None : new OpenInput(dx / l, dz / l);
    }
}
