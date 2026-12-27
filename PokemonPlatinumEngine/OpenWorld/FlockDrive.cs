using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>One of Vasile's lambs on the road (plan 46 · CP21): the capsule it walks with, and what it is about.</summary>
public sealed class FlockLamb
{
    public int Id { get; }

    /// <summary>The capsule: the player's own rules, no grants, so a wall, a slope or a fence is a lamb's as it is anyone's.</summary>
    public OpenBody Body { get; }

    /// <summary>Whether it is in the fold, where nothing drives it any more.</summary>
    public bool Home { get; internal set; }

    /// <summary>Ticks it goes on bolting for after being run at.</summary>
    public int Bolting { get; internal set; }

    // The way it is going, a share of its best pace east and south
    internal double Vx, Vz;
    internal double BoltX, BoltZ;

    public OpenPos Pos => Body.Pos;
    public int Yaw => Body.Yaw;

    public FlockLamb(int id, OpenPos at, int yaw)
    {
        Id = id;
        Body = new OpenBody(at, yaw);
    }
}

/// <summary>A pony cart coming down the road from the pass (plan 46 · CP21): how far along the road it stands, in metres.</summary>
public sealed class FlockCart
{
    /// <summary>Where the pony stands along the road's line, in metres from its foot.</summary>
    public double Along { get; internal set; }

    /// <summary>The ticks before it sets off.</summary>
    public int Waits { get; internal set; }

    /// <summary>The distance it has rolled, in metres (its wheels' turning).</summary>
    public double Rolled { get; internal set; }

    /// <summary>Whether it stands still now for whoever is in the road before it.</summary>
    public bool Held { get; internal set; }

    public OpenPos Pony { get; internal set; }
    public OpenPos Wagon { get; internal set; }

    /// <summary>The way the pony goes, and the way the wagon behind it points (toward the pony).</summary>
    public int Yaw { get; internal set; }
    public int WagonYaw { get; internal set; }
}

/// <summary>
/// Vasile Stâncu's round-up (plan 46 · CP21, its owed trial; rulings, "Carpathia's trials in the open"): <see cref="Lambs"/>
/// lambs in Route 4's lower meadow, to be driven up the pony road to the fold by his gym before the rain comes over the
/// crest. Nobody takes hold of them: a lamb goes away from whoever comes near it (<see cref="Reach"/>; further, and in a
/// way of its own, from one who runs at it), keeps with the others, and keeps off the pony carts that come down the road,
/// which stop for whoever stands before them. All of them in the fold wins; the clock run out loses, and costs nothing.
/// <para>
/// Everything goes by the open field's ticks and the four operations and the square root, each lamb's bolt drawn from a
/// generator of the drive's own: never <c>Dice</c> nor a clock, so the same ticks and the same player give the same
/// drive. A drive is never saved (<see cref="Var"/> is put back where a field is begun). GPU-free.
/// </para>
/// </summary>
public sealed class FlockDrive
{
    /// <summary>The story's variable: 0 not asked for, <see cref="Under"/> under way, <see cref="Done"/> all home.</summary>
    public const string Var = "VAR_CARPATHIA_FLOCK";
    public const int Under = 1, Done = 2;

    /// <summary>The scripts the game starts at its ends, in <see cref="File"/>.</summary>
    public const string File = "coltul_vantului", WonScript = "FlockHome", LostScript = "FlockRainedOn";

    /// <summary>The marker the player is put on for it, below the lambs.</summary>
    public const string Start = "flock_start";

    public const string Species = "Lanita";

    public const int Count = 8, Seconds = 300;

    /// <summary>How near the player a lamb gives way, in metres: to one who walks, and to one who runs.</summary>
    public const double Reach = 6.5, RunReach = 9.0;

    /// <summary>Run at from nearer than this, in metres, a lamb bolts for <see cref="BoltTicks"/>.</summary>
    public const double BoltReach = 3.5;
    public const int BoltTicks = OpenClock.TicksPerSecond * 3 / 2;

    /// <summary>A lamb's best pace, metres a second.</summary>
    public const double Best = 3.4;

    /// <summary>The carts' pace, metres a second, how near one a lamb shies, and how near before it anyone stops it.</summary>
    public const double CartPace = 0.9, CartShy = 5.0, CartStops = 3.2;

    /// <summary>How far behind its pony a cart's axle is, in metres.</summary>
    public const double CartLength = 2.6;

    /// <summary>
    /// The pony road from the lower meadow's foot to the fold's mouth, in metres east and south (the road of the region's
    /// <c>roads.json</c>, and on across the square).
    /// </summary>
    public static readonly IReadOnlyList<(double X, double Z)> Road = new (double, double)[]
    {
        (-72, 58), (-54, 58), (-40, 62), (-26, 74), (-12, 88), (-2, 102), (6, 118), (10, 132), (14, 139), (22, 142.5), (27, 142.5)
    };

    /// <summary>Which of the road's corners a cart stands at before it comes: the square's edge.</summary>
    private const int CartsFrom = 7;

    /// <summary>The fold, its corners in metres: open to the square on its west side, fenced on the others.</summary>
    public const double FoldX0 = 22, FoldZ0 = 139, FoldX1 = 31, FoldZ1 = 146;

    // Where a lamb in the fold goes to stand
    private static (double X, double Z) SpotOf(int id) => (25.6 + id % 4 * 1.3, id < 4 ? 141.0 : 144.0);

    public IReadOnlyList<FlockLamb> Lambs => lambs;
    public IReadOnlyList<FlockCart> Carts => carts;
    public int TicksLeft { get; private set; } = Seconds * OpenClock.TicksPerSecond;
    public int Home { get; private set; }

    public bool Won => Home >= Count;
    public bool Lost => !Won && TicksLeft <= 0;
    public bool Over => Won || Lost;

    /// <summary>The seconds left, rounded up (what the corner shows).</summary>
    public int SecondsLeft => (TicksLeft + OpenClock.TicksPerSecond - 1) / OpenClock.TicksPerSecond;

    /// <summary>A lamb came into the fold in the last tick; a lamb began to bolt in it (what is heard).</summary>
    public bool CameHome { get; private set; }
    public bool Startled { get; private set; }

    private readonly OpenGround ground;
    private readonly FlockLamb[] lambs = new FlockLamb[Count];
    private readonly FlockCart[] carts;
    private readonly double[] lengths;
    private readonly (double X, double Z)[] at = new (double, double)[Count], wants = new (double, double)[Count];
    private readonly SplitMix draws = new(SplitMix.Fnv("flock/" + File));

    public FlockDrive(OpenGround ground)
    {
        this.ground = ground;
        lengths = new double[Road.Count];
        for (int i = 1; i < Road.Count; i++)
        {
            double dx = Road[i].X - Road[i - 1].X, dz = Road[i].Z - Road[i - 1].Z;
            lengths[i] = lengths[i - 1] + Math.Sqrt(dx * dx + dz * dz);
        }
        // Loose in the meadow, up the road from where the player is put down
        for (int i = 0; i < Count; i++)
        {
            double x = -49 + i % 4 * 2.1 + draws.Range(-0.5f, 0.5f), z = 57 + i / 4 * 3.4 + draws.Range(-0.7f, 0.7f);
            lambs[i] = new FlockLamb(i, On(x, z, 72), draws.Int(OpenYaw.Turn));
        }
        // One cart to a bend: they set off one after another from the square's edge
        double top = lengths[CartsFrom];
        carts = new[]
        {
            new FlockCart { Along = top - 58 }, new FlockCart { Along = top - 22 },
            new FlockCart { Along = top, Waits = 26 * OpenClock.TicksPerSecond }
        };
        foreach (var cart in carts) Stand(cart);
    }

    /// <summary>The ground at a place near a height, as a place to stand.</summary>
    private OpenPos On(double x, double z, double y) => OpenPos.FromMetres(x, ground.Footing(x, z, y + 12, y - 12)?.Y ?? y, z);

    /// <summary>The place so many metres along the road, and the way up it there (a unit length).</summary>
    public (double X, double Z, double Wx, double Wz) AlongTheRoad(double along)
    {
        int i = 1;
        while (i < Road.Count - 1 && lengths[i] < along) i++;
        double part = lengths[i] - lengths[i - 1], t = Math.Clamp((along - lengths[i - 1]) / part, 0, 1);
        double dx = (Road[i].X - Road[i - 1].X) / part, dz = (Road[i].Z - Road[i - 1].Z) / part;
        return (Road[i - 1].X + dx * part * t, Road[i - 1].Z + dz * part * t, dx, dz);
    }

    /// <summary>How far along the road the place on it nearest x, z is, and how far off it x, z lies, in metres.</summary>
    public (double Along, double Off) NearestOnTheRoad(double x, double z)
    {
        double best = double.MaxValue, along = 0;
        for (int i = 1; i < Road.Count; i++)
        {
            double part = lengths[i] - lengths[i - 1];
            double dx = (Road[i].X - Road[i - 1].X) / part, dz = (Road[i].Z - Road[i - 1].Z) / part;
            double t = Math.Clamp((x - Road[i - 1].X) * dx + (z - Road[i - 1].Z) * dz, 0, part);
            double ox = Road[i - 1].X + dx * t - x, oz = Road[i - 1].Z + dz * t - z, d = ox * ox + oz * oz;
            if (d >= best) continue;
            best = d;
            along = lengths[i - 1] + t;
        }
        return (along, Math.Sqrt(best));
    }

    /// <summary>The road's length, in metres.</summary>
    public double RoadLength => lengths[^1];

    /// <summary>The drive given up (the player's Menu button): lost, unless already won.</summary>
    public void GiveUp() { if (!Won) TicksLeft = 0; }

    /// <summary>
    /// A tick of the field, after the player's: the clock, the carts and the lambs. <paramref name="runs"/> is whether the
    /// player is running over the ground now.
    /// </summary>
    public void Tick(OpenPos player, bool runs)
    {
        CameHome = Startled = false;
        if (Over) return;
        TicksLeft--;
        double px = player.MetresX, pz = player.MetresZ;
        for (int i = 0; i < Count; i++) at[i] = (lambs[i].Pos.MetresX, lambs[i].Pos.MetresZ);
        foreach (var cart in carts) Roll(cart, px, pz);
        // The flock's middle is that of those still out
        double cx = 0, cz = 0;
        int outside = Count - Home;
        for (int i = 0; i < Count; i++)
            if (!lambs[i].Home) { cx += at[i].X; cz += at[i].Z; }
        if (outside > 0) { cx /= outside; cz /= outside; }
        for (int i = 0; i < Count; i++) wants[i] = Want(i, px, pz, runs, cx, cz, outside);
        for (int i = 0; i < Count; i++) Walk(lambs[i], wants[i]);
    }

    /// <summary>What a lamb wants of this tick: a way over the ground, a unit length its best pace.</summary>
    private (double X, double Z) Want(int i, double px, double pz, bool runs, double cx, double cz, int outside)
    {
        var lamb = lambs[i];
        var (x, z) = at[i];
        if (lamb.Home)
        {
            // Into the fold to a place of its own, and there it stays
            var (sx, sz) = SpotOf(i);
            double hx = sx - x, hz = sz - z, h = Math.Sqrt(hx * hx + hz * hz);
            return h < 0.25 ? (0, 0) : (hx / h * 0.4, hz / h * 0.4);
        }
        double wx = 0, wz = 0;
        void Away(double fromX, double fromZ, double reach, double strength)
        {
            double dx = x - fromX, dz = z - fromZ, d = Math.Sqrt(dx * dx + dz * dz);
            if (d >= reach || d < 1e-6) return;
            double k = strength * (1 - d / reach) / d;
            wx += dx * k;
            wz += dz * k;
        }
        void Toward(double toX, double toZ, double strength)
        {
            double dx = toX - x, dz = toZ - z, d = Math.Sqrt(dx * dx + dz * dz);
            if (d < 1e-6) return;
            wx += dx / d * strength;
            wz += dz / d * strength;
        }

        double fromPlayer = Math.Sqrt((x - px) * (x - px) + (z - pz) * (z - pz));
        double reach = runs ? RunReach : Reach;
        bool pressed = fromPlayer < reach;
        Away(px, pz, reach, runs ? 2.2 : 1.7);
        if (runs && fromPlayer < BoltReach && lamb.Bolting == 0)
        {
            // Run at, it bolts: away, and off to a side of its own
            double dx = (x - px) / Math.Max(fromPlayer, 0.01), dz = (z - pz) / Math.Max(fromPlayer, 0.01);
            double side = draws.Range(-1.1f, 1.1f);
            (lamb.BoltX, lamb.BoltZ) = (dx - dz * side, dz + dx * side);
            lamb.Bolting = BoltTicks;
            Startled = true;
        }
        if (lamb.Bolting > 0)
        {
            lamb.Bolting--;
            wx += lamb.BoltX;
            wz += lamb.BoltZ;
        }

        // With the others: apart by a lamb's length, together past a few, and going their way
        double vx = 0, vz = 0;
        int near = 0;
        for (int j = 0; j < Count; j++)
        {
            if (j == i || lambs[j].Home) continue;
            double dx = x - at[j].X, dz = z - at[j].Z, d = Math.Sqrt(dx * dx + dz * dz);
            if (d < 1.2) Away(at[j].X, at[j].Z, 1.2, 0.9);
            if (d >= 4.5) continue;
            vx += lambs[j].Vx;
            vz += lambs[j].Vz;
            near++;
        }
        if (near > 0) { wx += vx / near * 0.35; wz += vz / near * 0.35; }
        double fromMiddle = Math.Sqrt((x - cx) * (x - cx) + (z - cz) * (z - cz));
        double loose = pressed ? 2.0 : 3.2;
        if (outside > 1 && fromMiddle > loose) Toward(cx, cz, Math.Min(0.6, (fromMiddle - loose) * 0.14));

        // Off the carts, and not far off the road
        foreach (var cart in carts)
        {
            Away(cart.Pony.MetresX, cart.Pony.MetresZ, CartShy, 1.9);
            Away(cart.Wagon.MetresX, cart.Wagon.MetresZ, CartShy, 1.9);
        }
        var (along, off) = NearestOnTheRoad(x, z);
        if (off > 7)
        {
            var (rx, rz, _, _) = AlongTheRoad(along);
            Toward(rx, rz, Math.Min(0.5, (off - 7) * 0.06));
        }
        // At the fold's mouth with others in it, it goes in after them
        double fx = FoldX0 + 3 - x, fz = (FoldZ0 + FoldZ1) / 2 - z;
        if (Home > 0 && fx * fx + fz * fz < 11 * 11) Toward(FoldX0 + 3, (FoldZ0 + FoldZ1) / 2, 0.4);
        return (wx, wz);
    }

    private void Walk(FlockLamb lamb, (double X, double Z) want)
    {
        double length = Math.Sqrt(want.X * want.X + want.Z * want.Z);
        double k = length < 0.12 ? 0 : length > 1 ? 1 / length : 1;
        lamb.Vx += (want.X * k - lamb.Vx) * 0.05;
        lamb.Vz += (want.Z * k - lamb.Vz) * 0.05;
        double share = Best / OpenBody.RunSpeed;
        double pace = Math.Sqrt(lamb.Vx * lamb.Vx + lamb.Vz * lamb.Vz);
        // (a pace under a twentieth of its best is a lamb standing, which doesn't turn on the spot)
        lamb.Body.Step(ground, pace < 0.05 ? OpenInput.None : new OpenInput(lamb.Vx * share, lamb.Vz * share, Run: true));
        if (lamb.Home) return;
        double x = lamb.Pos.MetresX, z = lamb.Pos.MetresZ;
        if (x < FoldX0 + 1 || x > FoldX1 || z < FoldZ0 || z > FoldZ1) return;
        lamb.Home = true;
        lamb.Bolting = 0;
        Home++;
        CameHome = true;
    }

    /// <summary>A cart's tick: down the road at its pace, held by the player or a lamb in the road before the pony.</summary>
    private void Roll(FlockCart cart, double px, double pz)
    {
        cart.Held = false;
        if (cart.Waits > 0) { cart.Waits--; return; }
        if (cart.Along <= 0) return;
        var (x, z, wx, wz) = AlongTheRoad(cart.Along);
        bool Before(double ox, double oz)
        {
            // (the pony goes down the road, against the way up it)
            double dx = ox - x, dz = oz - z, ahead = -(dx * wx + dz * wz), aside = dx * wz - dz * wx;
            return ahead > -0.5 && ahead < CartStops && aside < 1.6 && aside > -1.6;
        }
        cart.Held = Before(px, pz);
        for (int i = 0; i < Count && !cart.Held; i++) cart.Held = Before(at[i].X, at[i].Z);
        if (cart.Held) return;
        double step = CartPace / OpenClock.TicksPerSecond;
        cart.Along = Math.Max(0, cart.Along - step);
        cart.Rolled += step;
        Stand(cart);
    }

    private void Stand(FlockCart cart)
    {
        var (x, z, wx, wz) = AlongTheRoad(cart.Along);
        var (bx, bz, _, _) = AlongTheRoad(cart.Along + CartLength);
        double near = cart.Pony.Y != 0 ? cart.Pony.MetresY : 72 + 24 * Math.Clamp(cart.Along / lengths[CartsFrom], 0, 1);
        cart.Pony = On(x, z, near);
        cart.Wagon = On(bx, bz, near);
        cart.Yaw = OpenTriangles.YawOf(-wx, -wz);
        cart.WagonYaw = OpenTriangles.YawOf(x - bx, z - bz);
    }

    /// <summary>
    /// The stick of a shepherd who knows the work (a tool's and a test's): behind a lamb that has strayed, to bring it back
    /// to the others, and otherwise behind the flock from where it is to go next, at a walk near them and at a run round
    /// them.
    /// </summary>
    public OpenInput Autopilot(OpenPos player)
    {
        double px = player.MetresX, pz = player.MetresZ, cx = 0, cz = 0;
        int outside = 0;
        foreach (var lamb in lambs)
        {
            if (lamb.Home) continue;
            cx += lamb.Pos.MetresX;
            cz += lamb.Pos.MetresZ;
            outside++;
        }
        if (outside == 0) return OpenInput.None;
        cx /= outside;
        cz /= outside;
        double worst = 0, sx = cx, sz = cz;
        foreach (var lamb in lambs)
        {
            if (lamb.Home) continue;
            double lx = lamb.Pos.MetresX, lz = lamb.Pos.MetresZ, d = Math.Sqrt((lx - cx) * (lx - cx) + (lz - cz) * (lz - cz));
            if (d > worst) (worst, sx, sz) = (d, lx, lz);
        }
        // What is driven, and where to
        var (along, _) = NearestOnTheRoad(cx, cz);
        double gx, gz;
        if (worst > 4.8) (gx, gz) = (cx, cz);
        else
        {
            var (rx, rz, _, _) = AlongTheRoad(Math.Min(along + 7, RoadLength));
            (sx, sz, gx, gz) = (cx, cz, rx, rz);
        }
        double wayX = gx - sx, wayZ = gz - sz, way = Math.Max(1e-6, Math.Sqrt(wayX * wayX + wayZ * wayZ));
        wayX /= way;
        wayZ /= way;
        double behind = worst > 4.8 ? 2.4 : 2.2 + worst * 0.45;
        double tx = sx - wayX * behind, tz = sz - wayZ * behind;
        double dx = tx - px, dz = tz - pz, left = Math.Sqrt(dx * dx + dz * dz);
        if (left < 0.4) return OpenInput.None;
        dx /= left;
        dz /= left;
        // Round what is driven, never through it: on the side the place behind it is nearer
        double ox = px - sx, oz = pz - sz, off = Math.Sqrt(ox * ox + oz * oz);
        double ahead = off < 1e-6 ? 0 : (ox * wayX + oz * wayZ) / off;
        if (ahead > -0.5 && off < 11)
        {
            double side = ox * wayZ - oz * wayX >= 0 ? 1 : -1;
            // Along a circle round it, and out where nearer than seven metres
            double outX = ox / Math.Max(off, 1e-6), outZ = oz / Math.Max(off, 1e-6);
            double roundX = -outZ * side, roundZ = outX * side;
            // (the way round that goes back behind it)
            if (roundX * wayX + roundZ * wayZ > 0) { roundX = -roundX; roundZ = -roundZ; }
            double push = off < 7.5 ? 0.8 : 0;
            dx = roundX + outX * push;
            dz = roundZ + outZ * push;
            double l = Math.Sqrt(dx * dx + dz * dz);
            dx /= l;
            dz /= l;
        }
        return new OpenInput(dx, dz, Run: left > 4 && off > RunReach - 1);
    }
}
