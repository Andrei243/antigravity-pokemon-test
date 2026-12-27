using System;
using System.Collections.Generic;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>A camera's shot in an open map: where it stands, what it looks at, metres, and its lens in degrees.</summary>
public readonly record struct BattleShot(OpenVec Eye, OpenVec Target, double Lens);

/// <summary>
/// The shots of a battle on the land (plan 50 · IP2; IP3 makes the director's of them): the menu's, from behind the
/// player's Pokémon over one shoulder, and the one from the side. Worked out from the two places and the two heights and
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
        double back = half + 2.9 + 1.45 * ownTall, over = 1.15 + 0.6 * ownTall, off = (0.95 + 0.3 * ownTall) * side;
        // (along the slope the two stand on, up it or down it, so that both are where they are on level ground)
        double falls = (foe.Y - own.Y) / (half * 2) * back;
        var eye = pivot - way * back + right * off + new OpenVec(0, over - falls, 0);
        return new BattleShot(eye, pivot + new OpenVec(0, 0.2 * foeTall - 0.35, 0), MenuLens);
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

    /// <summary>The menu's shot at a place for two heights, let down onto the land there.</summary>
    public static BattleShot MenuAt(BattlePlace place, OpenGround ground, double ownTall, double foeTall) =>
        LetDown(ground, place.Height, place.Houses, Menu(place.Own, place.Foe, ownTall, foeTall, place.CameraSide), MenuPivot(place.Own, place.Foe, ownTall)).Shot;

    /// <summary>The shot from the side at a place, from the side that has room.</summary>
    public static BattleShot SideAt(BattlePlace place, OpenGround ground, double ownTall, double foeTall)
    {
        int side = place.CameraSide > 0 ? place.RoomRight ? 1 : -1 : place.RoomLeft ? -1 : 1;
        var shot = Side(place.Own, place.Foe, ownTall, foeTall, side);
        return LetDown(ground, place.Height, place.Houses, shot, shot.Target).Shot;
    }
}
