using System;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>
/// The wild Pokémon that swim (plan 32 · OW7's water zones; rulings, "Wild Pokémon that swim in the open maps"): a zone
/// whose place's file says it is <see cref="OpenZone.Water"/> brings its Pokémon out afloat, by the very rules of a
/// zone on land (the same draws, the same distances, never ahead of the player), only where the water is swum
/// (<see cref="OpenBody.SwimDepth"/> deep, on the navigation mesh's swum polygons), and none of them ever leaves the
/// water: its ways go over swum polygons alone, its capsule swims with the grant of its own, and a tick that would take
/// it into the shallows is undone. It pays heed only to a body afloat (one on the bank is out of its world, and it lets
/// go of a chase as the player lands), and is met only by a body in the water, so the battle is the water's.
/// GPU-free; ticks only.
/// </summary>
public sealed partial class OpenWildField
{
    /// <summary>The least water a swimmer is ever over, in metres: a step into less is undone (its ways keep to swum water, whose cells shelve a little at the edge).</summary>
    public const double ShallowsAt = OpenBody.SwimDepth / 2;

    /// <summary>The share of its pace a swimmer wanders at; coming over, fleeing and charging it swims at all of it.</summary>
    public const double DriftPace = 0.5;

    /// <summary>A swimmer's way may be this many times as long as the straight line to its end, and four metres more: it never goes round a spit of land for a place just across it.</summary>
    public const int MostDetour = 3;

    /// <summary>Ticks before a swimmer that found no way to the player asks its senses again (four seconds).</summary>
    public const int NoWayWait = 4 * OpenClock.TicksPerSecond;

    /// <summary>The place a swimmer floats at over x, z (its feet <see cref="OpenBody.SwimDepth"/> under the surface), or null where the water isn't swum or, given a zone, the zone doesn't hold it.</summary>
    internal static OpenPos? Afloat(OpenMap map, OpenZone? zone, int x, int z)
    {
        double mx = x / (double)OpenPos.PerMetre, mz = z / (double)OpenPos.PerMetre;
        if (map.Ground.WaterAt(mx, mz) is not { } surface) return null;
        if (zone != null && !zone.HoldsWater(x, z, OpenPos.Millimetres(surface))) return null;
        if (DepthAt(map, mx, mz, surface) is not { } depth || depth <= OpenBody.SwimDepth) return null;
        var pos = new OpenPos(x, OpenPos.Millimetres(surface - OpenBody.SwimDepth), z);
        if (map.Land?.Nav is { } mesh && (mesh.PolygonAt(pos) is not { } polygon || !mesh.Polygons[polygon].Swim)) return null;
        return pos;
    }

    /// <summary>The water's depth over the ground under its surface at a column, in metres; null where there is no ground under it (past the land).</summary>
    private static double? DepthAt(OpenMap map, double x, double z, double surface) =>
        map.Ground.Footing(x, z, surface, double.NegativeInfinity) is { } bed ? surface - bed.Y : null;

    /// <summary>A swimmer's tick: at rest it floats where it is; on its way it swims, and a tick into the shallows or out of the water is undone and its way given up.</summary>
    private static void Swim(OpenMap map, OpenWildPokemon w)
    {
        var walk = w.Walk;
        if (walk == null && w.Body.Stance == OpenStance.Swimming) return;
        var before = w.Pos;
        // (never a run: where the bed shelves at the edge the capsule stands, and would go at a runner's pace)
        var input = (walk?.InputFor(w.Body) ?? OpenInput.None) with { Run = false };
        if (w.Mood == OpenWildMood.Roaming) input = input with { StickX = input.StickX * DriftPace, StickZ = input.StickZ * DriftPace };
        w.Body.Step(map.Ground, input, MovementGrants.Swim);
        if (walk != null && walk.After(w.Body) && ReferenceEquals(w.Walk, walk)) w.Walk = null;
        var at = w.Pos;
        if (map.Ground.WaterAt(at.MetresX, at.MetresZ) is { } surface && DepthAt(map, at.MetresX, at.MetresZ, surface) >= ShallowsAt) return;
        w.PutBack(before);
        w.Walk = null;
    }

    /// <summary>A swimmer's way to a place over swum water alone, or null where there is none or it goes too far round (<see cref="MostDetour"/>).</summary>
    private static OpenPathWalk? WayAfloat(OpenMap map, OpenPos from, OpenPos to, bool run, int stopShort = OpenPathWalk.Within)
    {
        var mesh = map.Land?.Nav;
        var walk = OpenPathWalk.Over(map, from, to, OpenWalkKind.Wander, run, stopShort: stopShort, allowed: OpenNavFlags.Swim,
            barred: mesh == null ? null : polygon => !mesh.Polygons[polygon].Swim, straight: mesh == null);
        if (walk == null) return null;
        double length = 0;
        var last = from;
        foreach (var corner in walk.Corners)
        {
            length += Math.Sqrt(last.GroundDistanceSquared(corner));
            last = corner;
        }
        return length <= Math.Sqrt(from.GroundDistanceSquared(to)) * MostDetour + 4 * OpenPos.PerMetre ? walk : null;
    }
}
