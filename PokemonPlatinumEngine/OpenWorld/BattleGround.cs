using System;
using System.Collections.Generic;
using System.Linq;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// What a battle asks of the land (plan 50 · IP1): where the player and the foe stand as they meet, how tall the two
/// Pokémon are, and what else has a say. Nothing here is read from the game's state, so whoever asks the same thing of
/// the same map is answered the same.
/// </summary>
public sealed record BattleAsk(OpenPos Player, OpenPos Foe, double OwnMetres, double FoeMetres)
{
    /// <summary>Whether the player is afloat (swimming, or riding on the water): the battle is on the water's surface.</summary>
    public bool Afloat { get; init; }

    /// <summary>Whether the foe has a trainer, who wants somewhere to stand behind their Pokémon.</summary>
    public bool FoeHasTrainer { get; init; }

    /// <summary>The way to the sun (its light's direction, upward), or null where the hour has none: sun is preferred to a hill's shadow, never asked for.</summary>
    public OpenVec? Sun { get; init; }

    /// <summary>Whoever stands about and won't move (a clerk at a stall): the battle's ground keeps clear of them.</summary>
    public IReadOnlyList<OpenPos> Standing { get; init; } = Array.Empty<OpenPos>();

    /// <summary>Metres more on the line's length and half as much on its width, for a battle that wants room (a giant's, a double's; plan 50 · IP11, IP12).</summary>
    public double MoreRoom { get; init; }

    /// <summary>
    /// Whether the player's Pokémon and the foe may Dynamax there (a band in the bag, a trainer's; plan 50 · IP11): a line with room
    /// behind them for a giant is preferred, as the sun is, and never asked for, since a giant is as tall as there is room for.
    /// </summary>
    public bool OwnMayGrow { get; init; }
    public bool FoeMayGrow { get; init; }

    /// <summary>
    /// How tall everybody is who stands on a side, where more than one does on either (plan 50 · IP12: a double, a horde, a raid): null
    /// for one against one, which is asked to the bit as it always was. They stand as <see cref="BattleRows"/> has them, and
    /// <see cref="OwnMetres"/> and <see cref="FoeMetres"/> are the tallest of each.
    /// </summary>
    public IReadOnlyList<double>? OwnRow { get; init; }
    public IReadOnlyList<double>? FoeRow { get; init; }

    /// <summary>Whether the first of the foes stands where it was met and the others are places for whoever answers its call.</summary>
    public bool FoeCalls { get; init; }

    /// <summary>Whether somebody stands beside the player and beside the foe's trainer.</summary>
    public bool OwnHasPartner { get; init; }
    public bool FoeHasSecond { get; init; }

    /// <summary>Whether more than one stands on a side.</summary>
    public bool Many => OwnRow != null || FoeRow != null;

    /// <summary>The rows, one of one where a side has only one.</summary>
    internal IReadOnlyList<double> Owns => OwnRow ?? new[] { OwnMetres };
    internal IReadOnlyList<double> Foes => FoeRow ?? new[] { FoeMetres };

    /// <summary>How far out from the line the two rows reach, metres.</summary>
    internal double Reach => Math.Max(BattleRows.Reach(Owns, true), BattleRows.Reach(Foes, false, FoeCalls));

    /// <summary>How tall a Pokémon is drawn in a battle on the land (decision 2): its own height between 0.6 m and 5 m.</summary>
    public static double InField(double metres) => Math.Clamp(metres, 0.6, 5.0);

    /// <summary>From the one's feet to the other's, metres: 6 m for the two smallest, longer with the two, 13 m at most (IP0's measure).</summary>
    public double Length => Math.Clamp(4.7 + 1.15 * (InField(OwnMetres) + InField(FoeMetres)), 6.0, 13.0) + MoreRoom;

    /// <summary>Half the width that must be clear either side of the line, metres.</summary>
    public double HalfWidth => Many ? Math.Max(Alone, Reach + 0.3) : Alone;

    private double Alone => Math.Clamp(0.9 + 0.3 * Math.Max(InField(OwnMetres), InField(FoeMetres)), 1.2, 2.4) + MoreRoom / 2;
}

/// <summary>
/// Why a line won't do (plan 50 · IP1), in the order the finder asks: of a place where none did, the furthest any line
/// came is what was missing.
/// </summary>
public enum BattleFault
{
    None,

    /// <summary>Nothing under the player to begin from.</summary>
    NoGround,

    /// <summary>A wall, a house, a tree, a crop, a drop, the water's edge or a face too steep to walk within the clear width.</summary>
    NotClear,

    /// <summary>Somewhere for a trainer to stand.</summary>
    NoTrainerSpot,

    /// <summary>The land under one of the places, along the line or across it, too steep.</summary>
    Steep,

    /// <summary>A hump between the two that hides one from the other, or a hollow.</summary>
    Rough,

    /// <summary>A ceiling too low for the bodies.</summary>
    LowCeiling,

    /// <summary>No room for the camera, behind the player's Pokémon or on either side of the line.</summary>
    NoCamera
}

/// <summary>A place a battle can stand (plan 50 · IP1): the line, everyone's feet and what the finder knows of the land there. Metres.</summary>
public sealed class BattlePlace
{
    internal BattlePlace(BattleSheet sheet) => this.sheet = sheet;
    private readonly BattleSheet sheet;

    /// <summary>The feet of the player's Pokémon and of the foe, on the land (or on the water's surface).</summary>
    public required OpenVec Own { get; init; }
    public required OpenVec Foe { get; init; }

    /// <summary>Where the player stands (beside their Pokémon, half a step back, on the side the camera is not) and where the foe's trainer would.</summary>
    public required OpenVec Trainer { get; init; }
    public required OpenVec FoeTrainer { get; init; }

    /// <summary>
    /// Everybody's feet on each side, in the order of the battle's places (plan 50 · IP12): <see cref="Own"/> and <see cref="Foe"/> alone
    /// for one against one; of several those two are the middles of their rows, where nobody need stand.
    /// </summary>
    public IReadOnlyList<OpenVec> Owns { get; init; } = Array.Empty<OpenVec>();
    public IReadOnlyList<OpenVec> Foes { get; init; } = Array.Empty<OpenVec>();

    /// <summary>How tall each of them was asked for, as they are drawn, metres.</summary>
    public IReadOnlyList<double> OwnTalls { get; init; } = Array.Empty<double>();
    public IReadOnlyList<double> FoeTalls { get; init; } = Array.Empty<double>();

    /// <summary>Whether more than one stands on a side.</summary>
    public bool Many => Owns.Count > 1 || Foes.Count > 1;

    /// <summary>Where whoever battles beside the player stands, and the second of two trainers on the other side.</summary>
    public OpenVec Partner { get; init; }
    public OpenVec FoeSecond { get; init; }

    /// <summary>
    /// The line between two of them as if they alone fought there (plan 50 · IP12): a move goes from one to another along their
    /// own way, and everything a battle of two has of the land is had of this one.
    /// </summary>
    public BattlePlace Between(OpenVec own, OpenVec foe, OpenVec trainer, OpenVec foeTrainer)
    {
        double dx = foe.X - own.X, dz = foe.Z - own.Z, far = Math.Max(1e-6, Math.Sqrt(dx * dx + dz * dz));
        return new BattlePlace(sheet)
        {
            Own = own, Foe = foe, Trainer = trainer, FoeTrainer = foeTrainer, Way = new OpenVec(dx / far, 0, dz / far), Length = far, HalfWidth = HalfWidth,
            Afloat = Afloat, CameraSide = CameraSide, RoomRight = RoomRight, RoomLeft = RoomLeft, Slid = Slid, Turned = Turned, Rise = (foe.Y - own.Y) / far, Sunlit = Sunlit, Cost = Cost
        };
    }

    /// <summary>The way from the player's Pokémon to the foe on the ground, a unit long.</summary>
    public required OpenVec Way { get; init; }

    public required double Length { get; init; }
    public required double HalfWidth { get; init; }

    /// <summary>Whether it stands on the water.</summary>
    public required bool Afloat { get; init; }

    /// <summary>The side of the line the menu's camera looks over: 1 to the right of whoever looks along it, −1 to the left.</summary>
    public required int CameraSide { get; init; }

    /// <summary>Whether the side shots have room to the right of the line and to the left (one at least has).</summary>
    public required bool RoomRight { get; init; }
    public required bool RoomLeft { get; init; }

    /// <summary>How far the battle's middle is from the middle of the two as they met, and how far its line is turned from theirs (nought to half a turn, in degrees).</summary>
    public required double Slid { get; init; }
    public required double Turned { get; init; }

    /// <summary>How the line rises from the player's Pokémon to the foe, metres to the metre.</summary>
    public required double Rise { get; init; }

    /// <summary>Whether no hill or house stands between it and the sun (true where no sun was asked about).</summary>
    public required bool Sunlit { get; init; }

    /// <summary>What it cost: the slide, the turn, the slope, the shadow; the finder's answer is the one that costs least.</summary>
    public required double Cost { get; init; }

    public OpenVec Middle => (Own + Foe) * 0.5;

    /// <summary>The buildings near, which a camera keeps further off than a wall (<see cref="BattleShots.OffAHouse"/>).</summary>
    public IReadOnlyList<OpenBox> Houses => sheet.Houses;

    /// <summary>What stands near with its box, which a giant and the camera on it keep out of (plan 50 · IP11).</summary>
    internal BattleThings.Nearby Things => sheet.Things;

    /// <summary>The line's way as a yaw.</summary>
    public int Yaw => OpenTriangles.YawOf(Way.X, Way.Z);

    /// <summary>
    /// The height of what the battle stands on over a column, metres: the land's, or the water's for one afloat,
    /// smooth between the points of a half metre's grid. Past the ground the finder walked, the land nearest the line's
    /// own height.
    /// </summary>
    public double Height(double x, double z) => sheet.Smooth(x, z, Middle.Y);

    public override string ToString() => FormattableString.Invariant(
        $"{Own} to {Foe}, {Length:0.0} m, slid {Slid:0.0} m, turned {Turned:0}°, rising {Rise * 100:0} in 100{(Afloat ? ", afloat" : "")}{(Sunlit ? "" : ", in shadow")}, camera {(CameraSide > 0 ? "right" : "left")}");
}

/// <summary>What the finder came to: the place, or none and why, with what it asked (counts, never times).</summary>
public sealed class BattleSearch
{
    public BattlePlace? Place { get; internal set; }

    /// <summary>What was missing where no place was found: the furthest fault any line came to; and what was wrong with the line as the two met (<see cref="BattleFault.None"/> when it was good).</summary>
    public BattleFault Fault { get; internal set; }
    public BattleFault AsMet { get; internal set; } = BattleFault.None;

    /// <summary>The lines looked at, the columns of ground asked for and the rays sent.</summary>
    public int Lines { get; internal set; }
    public int Columns { get; internal set; }
    public int Rays { get; internal set; }

    /// <summary>What stood in the way of the ground walked, by its kind (a tree, a solid, a monument's kind), in points of the grid.</summary>
    public Dictionary<string, int> InTheWay { get; } = new();
}

/// <summary>
/// The ground a battle in an open map stands on (plan 50 · IP1): from where the player and the foe are as they meet, the
/// middle, the way and the length of a line the two Pokémon can stand on, their trainers beside them. It asks the
/// collision (<see cref="OpenGround"/>), what the map has with no solid of its own (trees, crops) and nothing of the
/// picture. GPU-free, no clock and no chance: a function of the map and what is asked.
/// <para>
/// <b>How it looks.</b> The land is walked outward from the player's feet over a grid of half a metre, stopped by
/// whatever stops a walker (a step over <see cref="StepUp"/>, a drop, a wall, the water's edge, a solid trunk), so a
/// place it gives can be walked to and lies on the player's own floor, in a cave as on a hill; a crop or a tree with no
/// solid trunk is walked through and never fought in. The line as the two met
/// is asked first; then it is turned by sixteenths and slid outward, and the line that costs least is the answer: a slide
/// costs the most, then a shadow and a slope, a turn little. Nothing further than <see cref="MostSlide"/> is asked.
/// </para>
/// </summary>
public static class BattleGround
{
    /// <summary>How far the battle's middle may be from where the two met, metres (decision 7: "some 15 m").</summary>
    public const double MostSlide = 15.0;

    /// <summary>The grid's cell, and the most the ground may change from one cell to the next and still be walked, metres.</summary>
    public const double Cell = 0.5, StepUp = 0.45;

    /// <summary>The deepest water stood in as land, and the shallowest a battle is afloat on, metres.</summary>
    public const double Wading = 0.35;

    /// <summary>The steepest a line may rise, the land may lie across it and under one of the places, metres to the metre.</summary>
    public const double MostRise = 0.4, MostAcross = 0.42, MostUnderfoot = 0.55;

    /// <summary>How far the ground may stand over the straight line between the two, and under it, metres.</summary>
    public const double MostHump = 0.8, MostHollow = 1.6;

    /// <summary>How much of a camera's way from what it looks at must be clear.</summary>
    public const double CameraClear = 0.85;

    /// <summary>How far toward the sun is looked for a hill, metres: further would read half the region's chunks.</summary>
    public const double SunReach = 60.0;

    private const double RingStep = 1.5;
    private const int Turns = 16;

    // What a line costs: a metre slid, half a turn turned, a slope of one in one along and across, a metre of hump, the shade, the camera on its other side, one side alone
    private const double SlideCost = 0.12, TurnCost = 0.35;
    internal const double RiseCost = 0.9, AcrossCost = 0.7, BumpCost = 0.25, ShadeCost = 0.6, OtherSideCost = 0.05, OneSideCost = 0.1, GiantCost = 1.1;

    // The turns' sines and cosines, a sixteenth of a turn each
    private static readonly (double Sin, double Cos)[] turns = MakeTurns();

    private static (double, double)[] MakeTurns()
    {
        // By square roots alone, so they are the same on any machine
        double h = Math.Sqrt(0.5), c = Math.Sqrt((1 + h) / 2), s = Math.Sqrt((1 - h) / 2);
        var quarter = new[] { (0.0, 1.0), (s, c), (h, h), (c, s) };
        var all = new (double, double)[Turns];
        for (int i = 0; i < Turns; i++)
        {
            var (sin, cos) = quarter[i % 4];
            for (int q = 0; q < i / 4; q++) (sin, cos) = (cos, -sin);
            all[i] = (sin, cos);
        }
        return all;
    }

    /// <summary>The place a battle stands, or why there is none (today's stage is the answer then, decision 7).</summary>
    public static BattleSearch Find(OpenMap map, BattleAsk ask)
    {
        var search = new BattleSearch();
        double px = ask.Player.MetresX, pz = ask.Player.MetresZ, fx = ask.Foe.MetresX, fz = ask.Foe.MetresZ;
        double depth = map.Ground.WaterAt(px, pz) is { } water && map.Ground.Footing(px, pz, ask.Player.MetresY + 1.0, ask.Player.MetresY - 60) is { } bed ? water - bed.Y : 0;

        // Somebody swimming battles on the water; somebody wading on dry land if there is any near, and else on the water
        if (ask.Afloat) return Look(map, ask, true, px, pz, fx, fz, search);
        Look(map, ask, false, px, pz, fx, fz, search);
        if (search.Place == null && depth > Wading) Look(map, ask, true, px, pz, fx, fz, search);
        return search;
    }

    private static BattleSearch Look(OpenMap map, BattleAsk ask, bool afloat, double px, double pz, double fx, double fz, BattleSearch search)
    {
        var sheet = new BattleSheet(map, ask, afloat, search);
        if (!sheet.Begin())
        {
            if (search.Fault == BattleFault.None) search.Fault = BattleFault.NoGround;
            if (search.AsMet == BattleFault.None) search.AsMet = BattleFault.NoGround;
            return search;
        }
        double mx = (px + fx) / 2, mz = (pz + fz) / 2;
        double dx = fx - px, dz = fz - pz, apart = Math.Sqrt(dx * dx + dz * dz);
        (dx, dz) = apart > 0.05 ? (dx / apart, dz / apart) : (0, 1);

        var line = new BattleLine(map, ask, sheet, afloat, search);
        double reach = Math.Max(ask.Length / 2 + 3.5, ask.Many ? ask.HalfWidth + 2 : 0);
        BattlePlace? best = null;
        var furthest = BattleFault.NoGround;
        for (int ring = 0; ring * RingStep <= MostSlide + 1e-9; ring++)
        {
            double r = ring * RingStep;
            if (best != null && r * SlideCost >= best.Cost) break;
            sheet.Walk(mx, mz, r + reach);
            int round = ring == 0 ? 1 : Math.Max(8, (int)(r * Math.PI));
            for (int i = 0; i < round; i++)
            {
                // Round the ring from the way the two met
                double a = i * 2 * Math.PI / round, sin = Math.Sin(a), cos = Math.Cos(a);
                double x = mx + r * (dx * cos + dz * sin), z = mz + r * (dz * cos - dx * sin);
                if (ring > 0 && !sheet.Reached(x, z)) continue;
                for (int t = 0; t < Turns; t++)
                {
                    // The way as met, then a sixteenth to either side, and so on round to its opposite
                    int turn = (t % 2 == 1 ? t + 1 : -t) / 2;
                    double cost = r * SlideCost + Math.Abs(turn) * TurnCost * 2 / Turns;
                    if (best != null && cost >= best.Cost) break;
                    var (ts, tc) = turns[(turn + Turns) % Turns];
                    var fault = line.Ask(x, z, dx * tc + dz * ts, dz * tc - dx * ts, r, Math.Abs(turn) * 360.0 / Turns, cost, ref best);
                    if (ring == 0 && t == 0 && !(afloat && !ask.Afloat)) search.AsMet = fault;
                    if (fault > furthest) furthest = fault;
                }
            }
        }
        search.Place = best;
        search.Fault = best != null ? BattleFault.None : furthest;
        return search;
    }
}

/// <summary>One search's lines held to what a battle asks (<see cref="BattleGround"/>), cheapest question first.</summary>
internal sealed class BattleLine(OpenMap map, BattleAsk ask, BattleSheet sheet, bool afloat, BattleSearch search)
{
    private readonly double length = ask.Length, wide = ask.HalfWidth;
    private readonly double own = BattleAsk.InField(ask.OwnMetres), foe = BattleAsk.InField(ask.FoeMetres);
    private readonly Dictionary<(int, int), bool> sunny = new();
    // The height of the land beyond what was walked is the nearest to the line's own
    private double level;

    private double Land(double x, double z) => sheet.Smooth(x, z, level);

    /// <summary>What is wrong with a line through x, z along dx, dz (nothing when it would do), and the best place so far, which it takes when it costs less.</summary>
    public BattleFault Ask(double x, double z, double dx, double dz, double slid, double turned, double cost, ref BattlePlace? best)
    {
        search.Lines++;
        double half = length / 2;
        // Right of whoever looks from the player's Pokémon to the foe (south is +z: looking north, right is east)
        double sx = -dz, sz = dx;

        // Clear ground from behind the one to behind the other, across the width, with no drop inside it
        double from = -half - 0.8 - 0.3 * own, to = half + 0.8 + 0.3 * foe;
        int across = (int)Math.Ceiling(wide / BattleGround.Cell);
        for (int k = 0; k <= across * 2; k++)
        {
            // (from the middle outward: what stands in the way mostly stands near it)
            double side = ((k & 1) == 1 ? k + 1 : -k) / 2 * wide / across;
            double before = double.NaN;
            for (double s = from; ; s = Math.Min(s + BattleGround.Cell, to))
            {
                if (sheet.At(x + dx * s + sx * side, z + dz * s + sz * side) is not { } h) return BattleFault.NotClear;
                if (h - before > BattleGround.StepUp * 1.5 || before - h > BattleGround.StepUp * 1.5) return BattleFault.NotClear;
                before = h;
                if (s >= to) break;
            }
        }
        var a = On(x - dx * half, z - dz * half);
        var b = On(x + dx * half, z + dz * half);

        // The trainers: beside their Pokémon, half a step back, on the side the camera is not
        OpenVec? Beside(OpenVec at, double back, double size, int side)
        {
            double off = 0.95 + 0.55 * size, tx = at.X + dx * back + sx * side * off, tz = at.Z + dz * back + sz * side * off;
            return sheet.At(tx, tz) is { } y ? new OpenVec(tx, y, tz) : null;
        }
        double behind = 0.2 + 0.35 * own, beyond = 0.6 + 0.35 * foe;
        // (of several each where they stand; a trainer at the outer end of the row, and the foe's behind theirs)
        var (owns, foes) = ask.Many ? (Row(a, ask.Owns, true, false, -1), Row(b, ask.Foes, false, ask.FoeCalls, 1)) : (null, null);
        if (ask.Many && (owns == null || foes == null)) return BattleFault.NotClear;
        OpenVec[]? Row(OpenVec middle, IReadOnlyList<double> metres, bool player, bool calls, int away)
        {
            var row = BattleRows.Of(metres, player, calls);
            var at = new OpenVec[row.Count];
            for (int i = 0; i < at.Length; i++)
            {
                double px = middle.X + sx * row[i].Right + dx * row[i].Back * away, pz = middle.Z + sz * row[i].Right + dz * row[i].Back * away;
                if (sheet.At(px, pz) is not { } y) return null;
                at[i] = new OpenVec(px, y, pz);
            }
            return at;
        }
        OpenVec? AtTheEnd(OpenVec middle, double back, double out_, int side)
        {
            double tx = middle.X + dx * back + sx * side * out_, tz = middle.Z + dz * back + sz * side * out_;
            return sheet.At(tx, tz) is { } y ? new OpenVec(tx, y, tz) : null;
        }
        double end = ask.OwnRow != null ? BattleRows.Reach(ask.Owns, true) + 0.75 : 0;
        var left = ask.OwnRow != null ? AtTheEnd(a, -0.9, end, -1) : Beside(a, -behind, own, -1);
        var right = ask.OwnRow != null ? AtTheEnd(a, -0.9, end, 1) : Beside(a, -behind, own, 1);
        if (left == null && right == null) return BattleFault.NoTrainerSpot;
        var theirs = Beside(b, beyond, foe, 1) ?? Beside(b, beyond, foe, -1);
        OpenVec? second = null;
        if (ask.FoeRow != null && ask.FoeHasTrainer)
        {
            // (behind the row, each of two behind their own, or between the two Pokémon of one)
            double back = 0.9 + 0.35 * foe;
            theirs = AtTheEnd(b, back, ask.FoeHasSecond ? Math.Abs(BattleRows.Of(ask.Foes, false)[0].Right) : 0, 1);
            second = ask.FoeHasSecond ? AtTheEnd(b, back, Math.Abs(BattleRows.Of(ask.Foes, false)[^1].Right), -1) : null;
            if (ask.FoeHasSecond && second == null) return BattleFault.NoTrainerSpot;
        }
        if (ask.OwnHasPartner && (left == null || right == null)) return BattleFault.NoTrainerSpot;
        if (theirs == null && ask.FoeHasTrainer) return BattleFault.NoTrainerSpot;

        double rise = (b.Y - a.Y) / length, tilt = 0, bump = 0;
        if (!afloat)
        {
            if (Math.Abs(rise) > BattleGround.MostRise || Underfoot(a) || Underfoot(b)) return BattleFault.Steep;
            foreach (double s in new[] { -half, 0, half })
            {
                double l = On(x + dx * s - sx * wide, z + dz * s - sz * wide).Y, r = On(x + dx * s + sx * wide, z + dz * s + sz * wide).Y;
                tilt = Math.Max(tilt, Math.Abs(l - r) / (2 * wide));
            }
            if (tilt > BattleGround.MostAcross) return BattleFault.Steep;
            for (double s = -half + BattleGround.Cell; s < half; s += BattleGround.Cell)
            {
                double over = On(x + dx * s, z + dz * s).Y - (a.Y + rise * (s + half));
                if (over > BattleGround.MostHump || over < -BattleGround.MostHollow) return BattleFault.Rough;
                bump = Math.Max(bump, Math.Abs(over));
            }
        }
        cost += Math.Abs(rise) * BattleGround.RiseCost + tilt * BattleGround.AcrossCost + bump * BattleGround.BumpCost;
        if (best != null && cost >= best.Cost) return BattleFault.None;

        // A ceiling over the bodies and the way between them
        if (Low(a, own) || Low(b, foe) || Low((a + b) * 0.5, Math.Max(own, foe))) return BattleFault.LowCeiling;

        // The menu's camera behind the player's Pokémon, over one shoulder or the other; and the side shots' from one side at least
        var middle = (a + b) * 0.5;
        level = middle.Y;
        int camera = 0;
        foreach (int side in new[] { 1, -1 })
        {
            if ((side == 1 ? left : right) == null) continue;
            if (!Sees(ask.Many ? BattleShots.MenuOfMany(a, b, owns!, foes!, ask.Owns, ask.Foes, side) : BattleShots.Menu(a, b, own, foe, side), BattleShots.MenuPivot(a, b, own))) continue;
            camera = side;
            break;
        }
        if (camera == 0) return BattleFault.NoCamera;
        bool Side(int side)
        {
            var shot = ask.Many ? BattleShots.SideOfMany(a, b, owns!, foes!, ask.Owns, ask.Foes, side) : BattleShots.Side(a, b, own, foe, side);
            return Sees(shot, ask.Many ? (a + b) * 0.5 + new OpenVec(0, 1, 0) : shot.Target);
        }
        bool roomRight = Side(1), roomLeft = Side(-1);
        if (!roomRight && !roomLeft) return BattleFault.NoCamera;
        if (camera < 0) cost += BattleGround.OtherSideCost;
        if (!roomRight || !roomLeft) cost += BattleGround.OneSideCost;
        if (best != null && cost >= best.Cost) return BattleFault.None;

        bool sunlit = Sunny(a) && Sunny(middle) && Sunny(b);
        if (!sunlit) cost += BattleGround.ShadeCost;
        if (best != null && cost >= best.Cost) return BattleFault.None;
        foreach (bool mine in stackalloc[] { true, false })
            if (mine ? ask.OwnMayGrow : ask.FoeMayGrow) cost += BattleGround.GiantCost * (1 - RoomBehind(mine ? a : b, mine ? -1 : 1, dx, dz));
        if (best != null && cost >= best.Cost) return BattleFault.None;
        best = new BattlePlace(sheet)
        {
            Own = a, Foe = b, Trainer = (camera > 0 ? left : right)!.Value, FoeTrainer = theirs ?? b, Way = new OpenVec(dx, 0, dz),
            Length = length, HalfWidth = wide, Afloat = afloat, CameraSide = camera, RoomRight = roomRight, RoomLeft = roomLeft,
            Slid = slid, Turned = turned, Rise = rise, Sunlit = sunlit, Cost = cost,
            Owns = owns ?? new[] { a }, Foes = foes ?? new[] { b }, OwnTalls = ask.Owns.Select(BattleAsk.InField).ToArray(), FoeTalls = ask.Foes.Select(BattleAsk.InField).ToArray(),
            Partner = (camera > 0 ? right : left) ?? a, FoeSecond = second ?? theirs ?? b
        };
        return BattleFault.None;
    }

    // How much of the ground a giant would stand on behind a place is clear and no cliff's, 0 to 1
    private double RoomBehind(OpenVec at, int way, double dx, double dz)
    {
        int clear = 0, asked = 0;
        for (double s = 4; s <= 15; s += 2.75)
            foreach (double off in stackalloc[] { -4.5, 0, 4.5 })
            {
                asked++;
                double x = at.X + dx * s * way - dz * off, z = at.Z + dz * s * way + dx * off, y = Land(x, z);
                if (Math.Abs(y - at.Y) < 3.4 && (sheet.Things.StandingAt(x, y, z) is not { } thing || thing.Y1 - y < 1.5) && map.Ground.Underside(x, z, y + 1, y + 12) == null) clear++;
            }
        return clear / (double)asked;
    }

    private OpenVec On(double x, double z) => new(x, sheet.At(x, z) ?? 0, z);

    // The land under a body's feet, half a metre each way
    private bool Underfoot(OpenVec p)
    {
        double? e = sheet.At(p.X + 0.5, p.Z), w = sheet.At(p.X - 0.5, p.Z), n = sheet.At(p.X, p.Z - 0.5), s = sheet.At(p.X, p.Z + 0.5);
        double gx = (e ?? p.Y) - (w ?? p.Y), gz = (s ?? p.Y) - (n ?? p.Y);
        return gx * gx + gz * gz > BattleGround.MostUnderfoot * BattleGround.MostUnderfoot;
    }

    private bool Low(OpenVec p, double tall)
    {
        search.Columns++;
        return map.Ground.Underside(p.X, p.Z, p.Y + 0.5, p.Y + Math.Max(2.4, tall + 0.4)) != null;
    }

    /// <summary>Whether a shot has room: let down onto the land as the camera will be (<see cref="BattleShots.LetDown"/>), its way out from what it is swung about clear of land, walls, trees and crops.</summary>
    private bool Sees(BattleShot shot, OpenVec pivot)
    {
        search.Rays++;
        var (stands, clear) = BattleShots.LetDown(map.Ground, Land, sheet.Houses, shot, pivot);
        if (clear < BattleGround.CameraClear) return false;
        var way = stands.Eye - pivot;
        double far = way.Length;
        return !sheet.Things.Meets(pivot, way * (1 / far), far * BattleGround.CameraClear);
    }

    // Whether the sun reaches a place, asked once for each square of two metres
    private bool Sunny(OpenVec p)
    {
        if (ask.Sun is not { } sun || sun.Y <= 0) return true;
        var key = ((int)Math.Floor(p.X / 2), (int)Math.Floor(p.Z / 2));
        if (sunny.TryGetValue(key, out bool lit)) return lit;
        search.Rays++;
        return sunny[key] = map.Ground.Raycast(p + new OpenVec(0, 1, 0), sun.Normalized(), BattleGround.SunReach) == null;
    }
}

/// <summary>
/// The land round a meeting as it can be walked from the player's feet (<see cref="BattleGround"/>): heights on a grid
/// of half a metre lined up with the world, each point come to from a neighbour no more than a step higher or lower,
/// with nothing solid standing on it; a point not come to has none, and one in a crop is walked and not clear. For a battle afloat, the water's surface.
/// </summary>
internal sealed class BattleSheet
{
    private readonly OpenMap map;
    private readonly BattleAsk ask;
    private readonly bool afloat;
    private readonly BattleSearch search;
    private readonly int west, north, side;
    private readonly double[] heights;
    private readonly bool[] hidden;
    private readonly List<(int I, int K)> edge = new();

    // How far the grid reaches either side of the player: the slide, half the longest line, what is behind it and the two's own distance
    private double Half => BattleGround.MostSlide + ask.Length / 2 + 5 + (ask.Many ? 3 : 0);

    public BattleSheet(OpenMap map, BattleAsk ask, bool afloat, BattleSearch search)
    {
        this.map = map;
        this.ask = ask;
        this.afloat = afloat;
        this.search = search;
        west = Node(ask.Player.MetresX - Half);
        north = Node(ask.Player.MetresZ - Half);
        side = (int)(Half * 2 / BattleGround.Cell) + 2;
        heights = new double[side * side];
        hidden = new bool[side * side];
        Array.Fill(heights, double.NaN);
        Things = map.BattleThings.Near(ask.Player.MetresX, ask.Player.MetresZ, Half + 12, ask.Standing);
        double reach = Half + 12, mx = ask.Player.MetresX, mz = ask.Player.MetresZ;
        Houses = map.Buildings.Select(b => b.Box).Where(b => b.Min.MetresX < mx + reach && b.Max.MetresX > mx - reach && b.Min.MetresZ < mz + reach && b.Max.MetresZ > mz - reach).ToList();
    }

    /// <summary>The buildings near.</summary>
    public IReadOnlyList<OpenBox> Houses { get; }

    /// <summary>What stands near with its box: the solids, the trees and what has no solid of its own.</summary>
    public BattleThings.Nearby Things { get; }

    private static int Node(double v) => (int)Math.Floor(v / BattleGround.Cell + 0.5);
    private int? Index(int i, int k) => i >= 0 && k >= 0 && i < side && k < side ? k * side + i : null;

    /// <summary>The height come to at the point of the grid nearest a column, or null where it wasn't or something stands that is walked through.</summary>
    public double? At(double x, double z) =>
        Index(Node(x) - west, Node(z) - north) is { } n && !double.IsNaN(heights[n]) && !hidden[n] ? heights[n] : null;

    public bool Reached(double x, double z) => At(x, z) != null;

    /// <summary>Puts the player on the grid: the point nearest them that can be stood on, a metre and a half off at most.</summary>
    public bool Begin()
    {
        double x = ask.Player.MetresX, z = ask.Player.MetresZ, y = ask.Player.MetresY;
        if (afloat && map.Ground.WaterAt(x, z) is { } surface) y = surface;
        int i0 = Node(x) - west, k0 = Node(z) - north;
        for (int reach = 0; reach <= 3; reach++)
            for (int k = k0 - reach; k <= k0 + reach; k++)
                for (int i = i0 - reach; i <= i0 + reach; i++)
                {
                    if (Math.Max(Math.Abs(i - i0), Math.Abs(k - k0)) != reach) continue;
                    if (Stand(i, k, y, 0.6 + 0.5 * reach) is not { } h) continue;
                    heights[Index(i, k)!.Value] = h;
                    edge.Add((i, k));
                    return true;
                }
        return false;
    }

    /// <summary>Walks on from where the grid was come to, to every point within <paramref name="reach"/> metres of x, z.</summary>
    public void Walk(double x, double z, double reach)
    {
        double cx = x / BattleGround.Cell - west, cz = z / BattleGround.Cell - north, most = reach / BattleGround.Cell;
        var open = new Queue<(int I, int K)>(edge);
        edge.Clear();
        while (open.TryDequeue(out var at))
        {
            if ((at.I - cx) * (at.I - cx) + (at.K - cz) * (at.K - cz) > most * most)
            {
                edge.Add(at);
                continue;
            }
            double h = heights[Index(at.I, at.K)!.Value];
            Step(at.I + 1, at.K, h, open);
            Step(at.I - 1, at.K, h, open);
            Step(at.I, at.K + 1, h, open);
            Step(at.I, at.K - 1, h, open);
        }
    }

    private void Step(int i, int k, double from, Queue<(int, int)> open)
    {
        if (Index(i, k) is not { } n || !double.IsNaN(heights[n]) || Stand(i, k, from, BattleGround.StepUp) is not { } h) return;
        heights[n] = h;
        open.Enqueue((i, k));
    }

    /// <summary>The height a point of the grid is stood at, no more than <paramref name="step"/> from a height, or null: no ground, the wrong side of the water's edge, something standing there.</summary>
    private double? Stand(int i, int k, double near, double step)
    {
        double x = (i + west) * BattleGround.Cell, z = (k + north) * BattleGround.Cell;
        search.Columns++;
        double? water = map.Ground.WaterAt(x, z);
        double height;
        if (afloat)
        {
            if (water is not { } surface || Math.Abs(surface - near) > step) return null;
            if (map.Ground.Footing(x, z, surface + 1.0, surface - 200) is not { } bed || surface - bed.Y < BattleGround.Wading) return null;
            height = surface;
        }
        else
        {
            if (map.Ground.Footing(x, z, near + step, near - step) is not { } foot) return null;
            if (water is { } surface && surface - foot.Y > BattleGround.Wading) return null;
            height = foot.Y;
        }
        if (Things.StandingAt(x, height, z) is not { } what) return height;
        search.InTheWay[what.Kind] = search.InTheWay.GetValueOrDefault(what.Kind) + 1;
        if (what.Solid) return null;
        if (Index(i, k) is { } n) hidden[n] = true;
        return height;
    }

    /// <summary>The height between the grid's points; where one was not come to, the land nearest <paramref name="near"/> there.</summary>
    public double Smooth(double x, double z, double near)
    {
        double gx = x / BattleGround.Cell, gz = z / BattleGround.Cell;
        int i = (int)Math.Floor(gx), k = (int)Math.Floor(gz);
        double u = gx - i, v = gz - k;
        double At(int ni, int nk)
        {
            if (Index(ni - west, nk - north) is { } n && !double.IsNaN(heights[n])) return heights[n];
            double wx = ni * BattleGround.Cell, wz = nk * BattleGround.Cell;
            double land = map.Ground.Footing(wx, wz, near + 4, near - 14, boxes: false)?.Y ?? near;
            return map.Ground.WaterAt(wx, wz) is { } w && w > land && w < near + 4 ? w : land;
        }
        double a = At(i, k) * (1 - u) + At(i + 1, k) * u, b = At(i, k + 1) * (1 - u) + At(i + 1, k + 1) * u;
        return a * (1 - v) + b * v;
    }
}

/// <summary>
/// What of an open map stands in a battle's way (plan 50 · IP1), by squares: its solids, every tree (one with no solid
/// trunk is walked through, and still hides whoever stands behind it) and every monument with no solid of its own (a
/// field of sunflowers is one: IP0's first meadow was in it), but those that lie flat or hang overhead
/// (<see cref="OverheadOrFlat"/>). Made once a map and again when something is added to it. A tree's foot is looked for
/// the first time somebody comes near it, so nothing is read of the land for it before.
/// </summary>
public sealed class BattleThings
{
    /// <summary>What a thing in the way is: a box between two heights, by name for a tool's count.</summary>
    internal readonly record struct Thing(string Kind, double X0, double Y0, double Z0, double X1, double Y1, double Z1, bool Solid, bool Crown = false);

    /// <summary>
    /// The monuments with no solid that a battle may stand on or under: what lies flat and what hangs over the heads.
    /// Every other kind is in the way.
    /// </summary>
    public static readonly IReadOnlySet<OpenMonumentKind> OverheadOrFlat = new HashSet<OpenMonumentKind>
    {
        OpenMonumentKind.TerariumDome, OpenMonumentKind.BattleCourt, OpenMonumentKind.Rosette, OpenMonumentKind.SunDisc, OpenMonumentKind.FairyRing,
        OpenMonumentKind.StoneCircle, OpenMonumentKind.Festoon, OpenMonumentKind.LanternLine, OpenMonumentKind.WashingLine, OpenMonumentKind.Apples,
        OpenMonumentKind.RingBeacon, OpenMonumentKind.QuayWall, OpenMonumentKind.Jetty, OpenMonumentKind.WallRoots, OpenMonumentKind.GreatTree,
        OpenMonumentKind.ItemBall, OpenMonumentKind.GalaricaTwigs
    };

    /// <summary>A tree at size one (style guide, "Open world", "Trees"): its height, where its leaves begin, half its crown's width and half what its trunk takes, metres.</summary>
    private static (double Tall, double Leaves, double Crown, double Trunk) TreeOf(OpenTreeKind kind) =>
        kind == OpenTreeKind.Pine ? (8.4, 1.9, 1.5, 0.3) : (6.6, 2.3, 1.9, 0.3);

    private const double Square = 16;

    /// <summary>What stands higher over the feet than a step, and lower than this, is in the way, metres.</summary>
    private const double Overhead = 2.2;

    private readonly OpenMap map;
    private readonly Dictionary<(int, int), List<int>> squares = new();
    private readonly List<(Thing Thing, OpenMonument? Monument)> things = new();
    private readonly Dictionary<(int, int), List<int>> treeSquares = new();
    private readonly Dictionary<int, double?> feet = new();
    private readonly int solids, trees, monuments;

    internal BattleThings(OpenMap map)
    {
        this.map = map;
        (solids, trees, monuments) = (map.Solids.Count, map.Trees.Count, map.Monuments.Count);
        static Thing Boxed(string kind, OpenBox b, bool solid) =>
            new(kind, b.Min.MetresX, b.Min.MetresY, b.Min.MetresZ, b.Max.MetresX, b.Max.MetresY, b.Max.MetresZ, solid);
        foreach (var solid in map.Solids) Lay(Boxed("a solid", solid, true), null);
        int own = things.Count;
        foreach (var m in map.Monuments)
        {
            if (OverheadOrFlat.Contains(m.Kind)) continue;
            // One with solids inside its box is as solid as they are
            var box = Boxed(m.Kind.ToString(), m.Box, false);
            bool solid = false;
            foreach (int i in Within(squares, box.X0, box.Z0, box.X1, box.Z1))
                if (i < own && m.Holds(map.Solids[i])) { solid = true; break; }
            if (!solid) Lay(box, m);
        }
        for (int i = 0; i < map.Trees.Count; i++)
        {
            var key = (Of(map.Trees[i].X / 1000.0), Of(map.Trees[i].Z / 1000.0));
            if (!treeSquares.TryGetValue(key, out var list)) treeSquares[key] = list = new List<int>();
            list.Add(i);
        }
    }

    /// <summary>Whether the map has had something added since.</summary>
    internal bool Stale => solids != map.Solids.Count || trees != map.Trees.Count || monuments != map.Monuments.Count;

    private static int Of(double v) => (int)Math.Floor(v / Square);

    private void Lay(Thing thing, OpenMonument? monument)
    {
        things.Add((thing, monument));
        for (int k = Of(thing.Z0); k <= Of(thing.Z1); k++)
            for (int i = Of(thing.X0); i <= Of(thing.X1); i++)
            {
                if (!squares.TryGetValue((i, k), out var list)) squares[(i, k)] = list = new List<int>();
                list.Add(things.Count - 1);
            }
    }

    private static IEnumerable<int> Within(Dictionary<(int, int), List<int>> squares, double x0, double z0, double x1, double z1)
    {
        for (int k = Of(z0); k <= Of(z1); k++)
            for (int i = Of(x0); i <= Of(x1); i++)
                if (squares.TryGetValue((i, k), out var list))
                    foreach (int n in list) yield return n;
    }

    /// <summary>What stands within a reach of a place, and those who stand about there.</summary>
    internal Nearby Near(double x, double z, double reach, IReadOnlyList<OpenPos> standing)
    {
        var near = new List<Thing>();
        foreach (int i in Within(squares, x - reach, z - reach, x + reach, z + reach).Distinct())
        {
            var (thing, monument) = things[i];
            if (monument != null && map.AbsentMonuments.Contains(monument.Name)) continue;
            near.Add(thing);
        }
        foreach (int i in Within(treeSquares, x - reach, z - reach, x + reach, z + reach))
        {
            var tree = map.Trees[i];
            double tx = tree.X / 1000.0, tz = tree.Z / 1000.0;
            if (Math.Abs(tx - x) > reach || Math.Abs(tz - z) > reach) continue;
            // Its foot as it is drawn: the ground nearest its height, or the highest there
            if (!feet.TryGetValue(i, out var foot))
                feet[i] = foot = (tree.Y is { } y ? map.Ground.Footing(tx, tz, y / 1000.0 + 3, y / 1000.0 - 3) : map.Ground.Footing(tx, tz, 2000, -2000))?.Y;
            if (foot is not { } f) continue;
            var (tall, leaves, crown, trunk) = TreeOf(tree.Kind);
            double s = tree.Size / 1000.0;
            near.Add(new Thing("a tree", tx - trunk * s, f, tz - trunk * s, tx + trunk * s, f + tall * s, tz + trunk * s, tree.Trunk));
            // (a round crown as the box inside it)
            near.Add(new Thing("a tree's leaves", tx - crown * s * 0.7, f + leaves * s, tz - crown * s * 0.7, tx + crown * s * 0.7, f + tall * s * 0.85, tz + crown * s * 0.7, false, Crown: true));
        }
        foreach (var p in standing)
            near.Add(new Thing("someone", p.MetresX - 0.5, p.MetresY, p.MetresZ - 0.5, p.MetresX + 0.5, p.MetresY + 1.7, p.MetresZ + 0.5, true));
        return new Nearby(near);
    }

    /// <summary>What stands near one battle.</summary>
    internal sealed class Nearby
    {
        private readonly List<Thing> things;
        private readonly Dictionary<(int, int), List<int>> cells = new();

        public Nearby(List<Thing> things)
        {
            this.things = things;
            for (int n = 0; n < things.Count; n++)
                for (int k = Of(things[n].Z0 - 1); k <= Of(things[n].Z1 + 1); k++)
                    for (int i = Of(things[n].X0 - 1); i <= Of(things[n].X1 + 1); i++)
                    {
                        if (!cells.TryGetValue((i, k), out var list)) cells[(i, k)] = list = new List<int>();
                        list.Add(n);
                    }
        }

        // (smaller squares than the map's: each point of the grid asks)
        private static int Of(double v) => (int)Math.Floor(v / 4);

        /// <summary>What stands on the land at a point (a quarter metre's grace round each), what is solid before what is walked through, or null.</summary>
        public Thing? StandingAt(double x, double y, double z)
        {
            if (!cells.TryGetValue((Of(x), Of(z)), out var list)) return null;
            const double grace = 0.25;
            Thing? through = null;
            foreach (int n in list)
            {
                var t = things[n];
                if (t.Crown || x < t.X0 - grace || x > t.X1 + grace || z < t.Z0 - grace || z > t.Z1 + grace) continue;
                if (t.Y1 > y + BattleGround.StepUp && t.Y0 < y + Overhead)
                {
                    if (t.Solid) return t;
                    through ??= t;
                }
            }
            return through;
        }

        /// <summary>Whether a way (a unit long) from a point meets any of it within <paramref name="far"/> metres.</summary>
        public bool Meets(OpenVec from, OpenVec way, double far)
        {
            foreach (var t in things)
            {
                double near = 0, last = far;
                if (Slab(from.X, way.X, t.X0, t.X1, ref near, ref last) && Slab(from.Z, way.Z, t.Z0, t.Z1, ref near, ref last)
                    && Slab(from.Y, way.Y, t.Y0, t.Y1, ref near, ref last)) return true;
            }
            return false;
        }

        private static bool Slab(double from, double way, double lo, double hi, ref double near, ref double far)
        {
            if (Math.Abs(way) < 1e-9) return from >= lo && from <= hi;
            double a = (lo - from) / way, b = (hi - from) / way;
            if (a > b) (a, b) = (b, a);
            near = Math.Max(near, a);
            far = Math.Min(far, b);
            return near <= far;
        }
    }
}

public sealed partial class OpenMap
{
    private BattleThings? battleThings;

    /// <summary>What stands in a battle's way in the map (plan 50 · IP1), made the first time a battle's ground is looked for.</summary>
    internal BattleThings BattleThings => battleThings is { Stale: false } kept ? kept : battleThings = new BattleThings(this);
}
