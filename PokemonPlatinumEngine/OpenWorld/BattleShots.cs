using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>A camera's shot in an open map: where it stands, what it looks at, metres, and its lens in degrees.</summary>
public readonly record struct BattleShot(OpenVec Eye, OpenVec Target, double Lens);

/// <summary>Somebody who may stand before the camera: their feet, how tall they are and how far out from their middle, metres.</summary>
public readonly record struct BattleBody(OpenVec Feet, double Tall, double Wide);

/// <summary>
/// The shots of a battle on the land (plan 50 · IP2, IP3): the menu's, from behind the
/// player's Pokémon over one shoulder, the one from the side, and the close ones the director
/// (<c>LandDirector</c>) chooses among. Worked out from the two places and the two heights and
/// then let down onto the land. The finder (<see cref="BattleGround"/>) asks for these very shots, so a place it gives is
/// one the camera has room at. GPU-free, no clock: a function of what is asked.
/// </summary>
public static class BattleShots
{
    /// <summary>The lenses, degrees up and down the picture.</summary>
    public const double MenuLens = 40, SideLens = 38;

    /// <summary>How far over the land a camera stands at the least, and how far short of what stops it, metres.</summary>
    public const double OverLand = 0.5, ShortOfAWall = 0.3;

    /// <summary>
    /// How far a camera keeps off a building, metres: more than off a wall, since a building is drawn past its solid (a
    /// porch, a sign, a door's surround). At the League of Paldea the menu's shot stood in the porch, 0.3 m from the solid.
    /// </summary>
    public const double OffAHouse = 1.6;

    /// <summary>What a camera is swung about, on the line between the two: its way out from there is what must be clear.</summary>
    public static OpenVec MenuPivot(OpenVec own, OpenVec foe, double ownTall) => own + (foe - own) * 0.42 + new OpenVec(0, 0.35 * ownTall + 0.2, 0);

    /// <summary>
    /// The menu's shot before the land has its say: over the shoulder of the player's Pokémon on a side of the line (1 to
    /// the right of whoever looks along it, −1 to the left), the whole line before it, looking a little under it so that the
    /// two stand over the boxes.
    /// </summary>
    public static BattleShot Menu(OpenVec own, OpenVec foe, double ownTall, double foeTall, int side)
    {
        var (way, right, half) = LineOf(own, foe);
        var pivot = MenuPivot(own, foe, ownTall);
        double pull = PullBack(ownTall, foeTall, half);
        double back = MenuBack(ownTall, half) + pull, over = MenuOver(ownTall) + pull * PullRise, off = (0.95 + 0.3 * ownTall) * side;
        // (along the slope the two stand on, up it or down it, so that both are where they are on level ground)
        double falls = (foe.Y - own.Y) / (half * 2) * back;
        var eye = pivot - way * back + right * off + new OpenVec(0, over - falls, 0);
        return new BattleShot(eye, pivot + new OpenVec(0, 0.2 * foeTall - 0.35, 0), MenuLens);
    }

    // How far behind what it is swung about and how far over it the menu's camera stands, before a very large foe has it go further
    private static double MenuBack(double ownTall, double half) => half + 2.9 + 1.45 * ownTall;
    private static double MenuOver(double ownTall) => 1.15 + 0.6 * ownTall;

    /// <summary>
    /// The user's word of 2026-12-27: for a very large foe the camera goes further back, and nobody is made smaller. From
    /// <see cref="PullFrom"/> metres on, whole at <see cref="PullWhole"/>, the menu's camera goes back until the foe's head is
    /// under its own box, <see cref="HeadUnder"/> of the way down the picture, by no more than <see cref="MostPull"/> metres,
    /// rising <see cref="PullRise"/> to the metre.
    /// </summary>
    public const double PullFrom = 2.4, PullWhole = 3.2, HeadUnder = 0.235, MostPull = 11, PullRise = 0.12;

    /// <summary>How much further back the menu's camera stands for a foe's height, metres: nought for all but the very large.</summary>
    public static double PullBack(double ownTall, double foeTall, double half)
    {
        if (foeTall <= PullFrom) return 0;
        double pull = 0;
        while (pull < MostPull && HeadAt(ownTall, foeTall, half, pull) < HeadUnder) pull += 0.25;
        return pull * Math.Min(1, (foeTall - PullFrom) / (PullWhole - PullFrom));
    }

    /// <summary>How far down the picture the foe's head stands in the menu's shot on level ground, the camera pulled back by so much (0 the top, 1 the foot).</summary>
    public static double HeadAt(double ownTall, double foeTall, double half, double pull)
    {
        double pivot = 0.35 * ownTall + 0.2, eye = pivot + MenuOver(ownTall) + pull * PullRise, back = MenuBack(ownTall, half) + pull;
        double down = Math.Atan((eye - (pivot + 0.2 * foeTall - 0.35)) / back), up = Math.Atan((foeTall - eye) / (back + half * 2 * (1 - 0.42)));
        return 0.5 - 0.5 * Math.Tan(up + down) / Math.Tan(MenuLens * Math.PI / 360);
    }

    /// <summary>
    /// The menu's shot turned round the middle between the two (decision 6: the player's own hand, at the menu alone), radians
    /// to the right from above and radians higher. As it turns it comes to look at that middle, so both stay in it; not
    /// turned, it is the menu's shot to the bit.
    /// </summary>
    public static BattleShot Turned(BattleShot menu, OpenVec own, OpenVec foe, double yaw, double pitch)
    {
        if (yaw == 0 && pitch == 0) return menu;
        var middle = TurnedAbout(own, foe);
        var arm = menu.Eye - middle;
        double flat = Math.Sqrt(arm.X * arm.X + arm.Z * arm.Z), far = arm.Length;
        double around = Math.Atan2(arm.X, arm.Z) + yaw, up = Math.Clamp(Math.Atan2(arm.Y, flat) + pitch, LowestTurn, HighestTurn);
        var eye = middle + new OpenVec(Math.Sin(around) * Math.Cos(up), Math.Sin(up), Math.Cos(around) * Math.Cos(up)) * far;
        double share = Math.Min(1, (Math.Abs(yaw) + Math.Abs(pitch)) / 0.7);
        return menu with { Eye = eye, Target = menu.Target + (middle - menu.Target) * (share * share * (3 - 2 * share)) };
    }

    /// <summary>How low and how high the player may turn the menu's camera, radians over the middle it looks at.</summary>
    public const double LowestTurn = 0.05, HighestTurn = 0.75;

    /// <summary>What the menu's shot is turned about: a little over the ground half way between the two.</summary>
    public static OpenVec TurnedAbout(OpenVec own, OpenVec foe) => (own + foe) * 0.5 + new OpenVec(0, 0.6, 0);

    /// <summary>The nearest a close shot stands to the middle of what it looks at, metres.</summary>
    public const double Nearest = 2.3;

    /// <summary>
    /// A close shot of somebody: <paramref name="frame"/> metres from the top of the picture to its foot at them, from
    /// <paramref name="angle"/> radians off the way they face (<paramref name="toward"/>, a unit along the ground) round
    /// toward <paramref name="aside"/> (a unit across it), looking down by <paramref name="lift"/> at <paramref name="aim"/>
    /// of their height.
    /// </summary>
    public static BattleShot Close(OpenVec feet, double tall, OpenVec toward, OpenVec aside, double angle, double frame, double lift = 0.14, double aim = 0.5)
    {
        var from = toward * Math.Cos(angle) + aside * Math.Sin(angle);
        var focus = feet + new OpenVec(0, tall * aim, 0);
        double far = Math.Max(Nearest, frame / (2 * Math.Tan(SideLens * Math.PI / 360)));
        return new BattleShot(focus + from * (far * Math.Cos(lift)) + new OpenVec(0, far * Math.Sin(lift), 0), focus, SideLens);
    }

    /// <summary>How near the camera's way to what it looks at goes by somebody, metres from their edge: less than nought is through them.</summary>
    public static double PastSomebody(OpenVec eye, OpenVec target, BattleBody body)
    {
        double least = double.PositiveInfinity;
        for (int i = 0; i <= 24; i++)
        {
            var at = eye + (target - eye) * (i / 24.0);
            double dx = at.X - body.Feet.X, dz = at.Z - body.Feet.Z, over = Math.Max(0, Math.Max(body.Feet.Y - at.Y, at.Y - body.Feet.Y - body.Tall));
            least = Math.Min(least, Math.Sqrt(dx * dx + dz * dz + over * over) - body.Wide);
        }
        return least;
    }

    /// <summary>How much of a close shot's way must be clear for it to be taken at once, and the least one is ever taken with; how far off its way anybody else must be, metres.</summary>
    public const double RoomEnough = 0.8, RoomAtLeast = 0.45, OffSomebody = 0.12;

    /// <summary>
    /// The first of the shots wanted that has room on the land with nobody before what it looks at, let down there
    /// (<see cref="LetDown"/>); where none has, the one with the most; null where even that is held in under
    /// <see cref="RoomAtLeast"/> or looks through somebody, and the menu's shot is the answer.
    /// </summary>
    public static BattleShot? First(OpenGround ground, Func<double, double, double> land, IReadOnlyList<OpenBox> houses, IEnumerable<BattleShot> wanted, IReadOnlyList<BattleBody> others)
    {
        BattleShot? best = null;
        double most = RoomAtLeast;
        foreach (var shot in wanted)
        {
            var (stands, clear) = LetDown(ground, land, houses, shot, shot.Target);
            bool through = false;
            foreach (var body in others) through |= PastSomebody(stands.Eye, stands.Target, body) < OffSomebody;
            if (through) continue;
            if (clear >= RoomEnough) return stands;
            if (clear > most) (best, most) = (stands, clear);
        }
        return best;
    }

    /// <summary>
    /// A move of the camera from one shot to another a share of the way (0 to 1): round <paramref name="about"/>, the
    /// shorter way, its distance, its height and its lens with it, so that a camera behind somebody swings round and never
    /// goes through the middle. The two shots themselves, to the bit, at its ends.
    /// </summary>
    public static BattleShot Swing(BattleShot from, BattleShot to, OpenVec about, double share)
    {
        if (share <= 0) return from;
        if (share >= 1) return to;
        double ax = from.Eye.X - about.X, az = from.Eye.Z - about.Z, bx = to.Eye.X - about.X, bz = to.Eye.Z - about.Z;
        double near = Math.Sqrt(ax * ax + az * az), far = Math.Sqrt(bx * bx + bz * bz);
        double begins = near < 1e-6 ? Math.Atan2(bx, bz) : Math.Atan2(ax, az), turns = far < 1e-6 || near < 1e-6 ? 0 : OrbitCamera.Angle(Math.Atan2(bx, bz) - begins);
        double at = begins + turns * share, out_ = near + (far - near) * share;
        return new BattleShot(new OpenVec(about.X + Math.Sin(at) * out_, from.Eye.Y + (to.Eye.Y - from.Eye.Y) * share, about.Z + Math.Cos(at) * out_),
            from.Target + (to.Target - from.Target) * share, from.Lens + (to.Lens - from.Lens) * share);
    }

    /// <summary>Whether a swing (<see cref="Swing"/>) goes through nothing: no wall or land between one place of it and the next, and no building it was not beside as it began.</summary>
    public static bool SwingIsClear(OpenGround ground, IReadOnlyList<OpenBox> houses, BattleShot from, BattleShot to, OpenVec about)
    {
        const int Steps = 16;
        var last = from.Eye;
        for (int i = 1; i <= Steps; i++)
        {
            var at = Swing(from, to, about, i / (double)Steps).Eye;
            var way = at - last;
            double far = way.Length;
            if (far > 1e-6 && ground.Raycast(last, way * (1 / far), far) != null) return false;
            foreach (var house in houses)
                if (at.X > house.Min.MetresX && at.X < house.Max.MetresX && at.Z > house.Min.MetresZ && at.Z < house.Max.MetresZ && at.Y > house.Min.MetresY && at.Y < house.Max.MetresY) return false;
            last = at;
        }
        return true;
    }

    /// <summary>The shot from a side of the line, both Pokémon whole in it.</summary>
    public static BattleShot Side(OpenVec own, OpenVec foe, double ownTall, double foeTall, int side)
    {
        var (way, right, half) = LineOf(own, foe);
        double wide = (half * 2 + 0.9 * (ownTall + foeTall) * 0.6) * 0.86 + 1.7 + 0.35 * Math.Max(ownTall, foeTall);
        var at = (own + foe) * 0.5 + new OpenVec(0, 0.3 * (ownTall + foeTall) + 0.2, 0);
        return new BattleShot(at + right * (side * wide) - way * (wide * 0.34) + new OpenVec(0, 0.5 + 0.16 * wide, 0), at, SideLens);
    }

    private static (OpenVec Way, OpenVec Right, double Half) LineOf(OpenVec own, OpenVec foe)
    {
        double dx = foe.X - own.X, dz = foe.Z - own.Z, length = Math.Sqrt(dx * dx + dz * dz);
        if (length < 1e-6) (dx, dz, length) = (0, 1, 1);
        dx /= length;
        dz /= length;
        // Right of whoever looks along the line (south is +z: looking north, right is east)
        return (new OpenVec(dx, 0, dz), new OpenVec(-dz, 0, dx), length / 2);
    }

    /// <summary>
    /// A shot let down onto the land: its eye never nearer the ground than <see cref="OverLand"/>, and brought in short of
    /// whatever stands between it and what it is swung about, and of any building by <see cref="OffAHouse"/>.
    /// <paramref name="land"/> is the height under a column, <paramref name="houses"/> the buildings near.
    /// </summary>
    /// <returns>The shot, and how much of its way out from <paramref name="pivot"/> was clear (1: all of it).</returns>
    public static (BattleShot Shot, double Clear) LetDown(OpenGround ground, Func<double, double, double> land, IReadOnlyList<OpenBox> houses, BattleShot shot, OpenVec pivot)
    {
        var eye = Over(land, shot.Eye, OverLand);
        var way = eye - pivot;
        double far = way.Length;
        if (far < 1e-6) return (shot with { Eye = eye }, 1);
        way = way * (1 / far);
        // (as far again as it is to stand off a wall, or a lens stands in one it was just short of)
        double reach = far;
        if (ground.Raycast(pivot, way, far + ShortOfAWall) is { } hit) reach = Math.Min(far, hit - ShortOfAWall);
        foreach (var house in houses) reach = Math.Min(reach, ToAHouse(house, pivot, way, far));
        if (reach >= far) return (shot with { Eye = eye }, 1);
        double at = Math.Max(Math.Min(0.8, far), reach);
        return (shot with { Eye = Over(land, pivot + way * at, OverLand * 0.7) }, Math.Min(1, at / far));
    }

    /// <summary>How far along a way a building's own room begins (its box and <see cref="OffAHouse"/> round it), or <paramref name="far"/>; one the pivot stands in the room of already is only a wall.</summary>
    private static double ToAHouse(OpenBox house, OpenVec from, OpenVec way, double far)
    {
        double near = double.NegativeInfinity, last = far;
        static bool Slab(double from, double way, double lo, double hi, ref double near, ref double last)
        {
            if (Math.Abs(way) < 1e-9) return from > lo && from < hi;
            double a = (lo - from) / way, b = (hi - from) / way;
            near = Math.Max(near, Math.Min(a, b));
            last = Math.Min(last, Math.Max(a, b));
            return near < last;
        }
        return Slab(from.X, way.X, house.Min.MetresX - OffAHouse, house.Max.MetresX + OffAHouse, ref near, ref last)
            && Slab(from.Z, way.Z, house.Min.MetresZ - OffAHouse, house.Max.MetresZ + OffAHouse, ref near, ref last)
            && Slab(from.Y, way.Y, house.Min.MetresY, house.Max.MetresY + OffAHouse, ref near, ref last) && near > 0 ? near : far;
    }

    private static OpenVec Over(Func<double, double, double> land, OpenVec eye, double by) => eye with { Y = Math.Max(eye.Y, land(eye.X, eye.Z) + by) };

    // ------------------------------------------------------------------ several on a side (plan 50 · IP12)

    /// <summary>The menu's shot of several: how far round from straight behind the player's own it stands and how steeply it looks down, radians.</summary>
    public static readonly double[] ManyAsides = { 0.16, 0.34, 0.5, 0.0 }, ManyDowns = { 0.27, 0.36, 0.46, 0.56 };

    /// <summary>Where everybody must be in the picture of the menu's shot of several, of half its height and half its width (−1 its foot, 1 its top): clear of the message box and the boxes.</summary>
    public const double ManyFoot = -0.52, ManyHead = 0.6, ManyWide = 0.8;

    /// <summary>How far to the left anybody is with three foes and more, whose boxes stand one under another down the picture's left side.</summary>
    public const double PastTheBoxes = -0.34;

    /// <summary>And how far to the right with three of the player's side and more, whose boxes stand one under another on that side.</summary>
    public const double ShortOfTheBoxes = 0.4;

    /// <summary>The points of everybody a shot of several must hold: their feet, their heads and their sides.</summary>
    private static List<OpenVec> PointsOf(IReadOnlyList<OpenVec> own, IReadOnlyList<OpenVec> foe, IReadOnlyList<double> ownTalls, IReadOnlyList<double> foeTalls, OpenVec right)
    {
        var points = new List<OpenVec>();
        void Add(IReadOnlyList<OpenVec> feet, IReadOnlyList<double> talls)
        {
            for (int i = 0; i < feet.Count; i++)
            {
                double tall = BattleAsk.InField(talls[Math.Min(i, talls.Count - 1)]);
                points.Add(feet[i]);
                points.Add(feet[i] + new OpenVec(0, tall, 0));
                points.Add(feet[i] + right * (tall * 0.4) + new OpenVec(0, tall * 0.5, 0));
                points.Add(feet[i] - right * (tall * 0.4) + new OpenVec(0, tall * 0.5, 0));
            }
        }
        Add(own, ownTalls);
        Add(foe, foeTalls);
        return points;
    }

    /// <summary>
    /// The nearest shot from a way (a unit along the ground, from what is looked at to the camera), looking down by
    /// <paramref name="down"/>, that holds every point within <paramref name="foot"/> and <paramref name="head"/> of the
    /// picture and its sides.
    /// </summary>
    internal static BattleShot Holding(IReadOnlyList<OpenVec> points, OpenVec from, double down, double lens, double foot, double head, double wide, double leftmost = double.NaN)
    {
        OpenVec middle = default;
        foreach (var p in points) middle += p * (1.0 / points.Count);
        double half = Math.Tan(lens * Math.PI / 360), first = double.IsNaN(leftmost) ? -wide : leftmost;
        var back = from * Math.Cos(down) + new OpenVec(0, Math.Sin(down), 0);
        var right = new OpenVec(from.Z, 0, -from.X);
        var up = from * -Math.Sin(down) + new OpenVec(0, Math.Cos(down), 0);
        double Dot(OpenVec a, OpenVec b) => a.X * b.X + a.Y * b.Y + a.Z * b.Z;
        for (double far = 3; ; far += 0.25)
        {
            // Where the points are across it and up it, and the lens moved so that they stand in the middle of what is free
            double left = double.MaxValue, most = double.MinValue, low = double.MaxValue, high = double.MinValue;
            bool before = true;
            foreach (var p in points)
            {
                var at = p - middle;
                double depth = far - Dot(at, back);
                before &= depth > 1;
                (left, most) = (Math.Min(left, Dot(at, right) / depth), Math.Max(most, Dot(at, right) / depth));
                (low, high) = (Math.Min(low, Dot(at, up) / depth), Math.Max(high, Dot(at, up) / depth));
            }
            bool fits = before && most - left <= half * 16 / 9 * (wide - first) && high - low <= half * (head - foot);
            if (!fits && far < 30) continue;
            // (the camera turned, not moved, by so little that the picture hardly changes)
            double across = (left + most) / 2 - half * 16 / 9 * (wide + first) / 2, rise = (high - half * head + low - half * foot) / 2;
            var eye = middle + back * far;
            return new BattleShot(eye, eye + (back * -1 + right * across + up * rise) * far, lens);
        }
    }

    /// <summary>The menu's shot of several on a side: behind the player's own and higher than a single battle's, over one shoulder of their row, with everybody in it.</summary>
    public static BattleShot MenuOfMany(OpenVec own, OpenVec foe, IReadOnlyList<OpenVec> owns, IReadOnlyList<OpenVec> foes, IReadOnlyList<double> ownTalls, IReadOnlyList<double> foeTalls, int side)
    {
        var (way, right, half) = LineOf(own, foe);
        double falls = Math.Atan2(foe.Y - own.Y, half * 2);
        var points = PointsOf(owns, foes, ownTalls, foeTalls, right);
        BattleShot best = default;
        double least = double.MaxValue;
        // (a tall one of the player's own before a foe: from further round or from higher, whichever shows them all first)
        foreach (double down in ManyDowns)
            foreach (double aside in ManyAsides)
            {
                var from = way * -Math.Cos(aside) + right * (Math.Sin(aside) * side);
                var shot = Holding(points, from, Math.Clamp(down - falls, 0.12, 0.62), MenuLens, ManyFoot, ManyHead, owns.Count > 2 ? ShortOfTheBoxes : ManyWide, foes.Count > 2 ? PastTheBoxes : -ManyWide);
                double hidden = Hidden(shot, owns, foes, ownTalls, foeTalls);
                if (hidden <= 0.02) return shot;
                if (hidden < least - 0.05) (best, least) = (shot, hidden);
            }
        return best;
    }

    /// <summary>How much of the foes the player's own hide in a shot: a share of each foe's body, added up.</summary>
    internal static double Hidden(BattleShot shot, IReadOnlyList<OpenVec> owns, IReadOnlyList<OpenVec> foes, IReadOnlyList<double> ownTalls, IReadOnlyList<double> foeTalls)
    {
        var ahead = (shot.Target - shot.Eye).Normalized();
        var right = new OpenVec(-ahead.Z, 0, ahead.X).Normalized();
        var up = new OpenVec(right.Y * ahead.Z - right.Z * ahead.Y, right.Z * ahead.X - right.X * ahead.Z, right.X * ahead.Y - right.Y * ahead.X);
        double Dot(OpenVec a, OpenVec b) => a.X * b.X + a.Y * b.Y + a.Z * b.Z;
        (double L, double R, double B, double T) Box(OpenVec feet, double tall)
        {
            tall = BattleAsk.InField(tall);
            OpenVec low = feet - shot.Eye, high = low + new OpenVec(0, tall, 0);
            double near = Math.Max(0.5, Dot(low, ahead)), far = Math.Max(0.5, Dot(high, ahead)), x = Dot(low, right) / near, wide = tall * 0.3 / near;
            double a = Dot(low, up) / near, b = Dot(high, up) / far;
            return (x - wide, x + wide, a, b);
        }
        double sum = 0;
        for (int f = 0; f < foes.Count; f++)
        {
            var it = Box(foes[f], foeTalls[Math.Min(f, foeTalls.Count - 1)]);
            double most = 0;
            for (int o = 0; o < owns.Count; o++)
            {
                var mine = Box(owns[o], ownTalls[Math.Min(o, ownTalls.Count - 1)]);
                double across = Math.Min(it.R, mine.R) - Math.Max(it.L, mine.L), over = Math.Min(it.T, mine.T) - Math.Max(it.B, mine.B);
                if (across > 0 && over > 0) most = Math.Max(most, across * over / Math.Max(1e-6, (it.R - it.L) * (it.T - it.B)));
            }
            sum += most;
        }
        return sum;
    }

    /// <summary>The shot from a side of the line with everybody in it.</summary>
    public static BattleShot SideOfMany(OpenVec own, OpenVec foe, IReadOnlyList<OpenVec> owns, IReadOnlyList<OpenVec> foes, IReadOnlyList<double> ownTalls, IReadOnlyList<double> foeTalls, int side)
    {
        var (way, right, _) = LineOf(own, foe);
        var from = (right * (side * 0.94) - way * 0.342).Normalized();
        return Holding(PointsOf(owns, foes, ownTalls, foeTalls, way), from, 0.3, SideLens, -0.5, 0.7, 0.84);
    }

    /// <summary>The menu's shot at a place for two heights, let down onto the land there; turned by the player's hand where it is.</summary>
    public static BattleShot MenuAt(BattlePlace place, OpenGround ground, double ownTall, double foeTall, double yaw = 0, double pitch = 0)
    {
        var shot = place.Many ? MenuOfMany(place.Own, place.Foe, place.Owns, place.Foes, place.OwnTalls, place.FoeTalls, place.CameraSide) : Menu(place.Own, place.Foe, ownTall, foeTall, place.CameraSide);
        if (yaw == 0 && pitch == 0) return LetDown(ground, place.Height, place.Houses, shot, MenuPivot(place.Own, place.Foe, ownTall)).Shot;
        return LetDown(ground, place.Height, place.Houses, Turned(shot, place.Own, place.Foe, yaw, pitch), TurnedAbout(place.Own, place.Foe)).Shot;
    }

    /// <summary>The shot from the side at a place, from the side that has room.</summary>
    public static BattleShot SideAt(BattlePlace place, OpenGround ground, double ownTall, double foeTall)
    {
        int side = place.CameraSide > 0 ? place.RoomRight ? 1 : -1 : place.RoomLeft ? -1 : 1;
        if (place.Many)
            return LetDown(ground, place.Height, place.Houses, SideOfMany(place.Own, place.Foe, place.Owns, place.Foes, place.OwnTalls, place.FoeTalls, side), place.Middle + new OpenVec(0, 1, 0)).Shot;
        var shot = Side(place.Own, place.Foe, ownTall, foeTall, side);
        return LetDown(ground, place.Height, place.Houses, shot, shot.Target).Shot;
    }
}
