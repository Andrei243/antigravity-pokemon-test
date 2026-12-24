using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.OpenWorld;

/// <summary>Where a rod's line lies in an open map: on the water's surface at a place, and the zone of the water it is in (null where none is, and nothing bites).</summary>
public sealed record OpenCast(OpenPos Float, OpenZone? Zone);

/// <summary>
/// The three rods in an open map (rulings, "Fishing in the open maps"): a cast flies straight ahead of whoever stands on
/// the ground and comes down on the first water deep enough to be swum within <see cref="Reach"/> with nothing in the
/// way of a line thrown out at the eyes' height and dropped (so over a quay's lip, and never through a wall or a deck), over an edge no more than <see cref="Drop"/> high; what bites is the
/// <see cref="OpenZone.Fishing"/> table of the zone of the water there, one table for the three rods, of which each rod
/// hooks its share (<see cref="Bites"/>). The cast itself (its stages, the bite's moment) is the grid's
/// <see cref="FishingAttempt"/>. GPU-free; draws only from the generator it is handed.
/// </summary>
public static class OpenFishing
{
    /// <summary>How far a line is cast, in metres, how near the float may lie, and the step the water ahead is asked at.</summary>
    public const double Reach = 8, Nearest = 1, Step = 0.5;

    /// <summary>How far below the feet the water may lie (a quay, a bank, a low bridge), and how far above them (whoever wades), in metres.</summary>
    public const double Drop = 6, Wade = OpenBody.SwimDepth;

    /// <summary>Where the eyes are over the feet, in metres: a line is cast over whatever is lower.</summary>
    private const double Eyes = 1.5;

    /// <summary>The Good Rod hooks the rows that make this many in a hundred of their table or more.</summary>
    public const int GoodRodShare = 15;

    /// <summary>The chance in a hundred that anything bites: Platinum's rates, the same at nearly every water of Sinnoh's.</summary>
    public static int Rate(FishingRod rod) => rod switch { FishingRod.Old => 25, FishingRod.Good => 50, _ => 75 };

    /// <summary>
    /// The rows of a water's table a rod hooks: the Old Rod its commonest alone (each, where several are as common), the
    /// Good Rod those that make <see cref="GoodRodShare"/> in a hundred or more (and the commonest, whatever they make),
    /// the Super Rod every one. The weights stay the table's own.
    /// </summary>
    public static IEnumerable<T> Bites<T>(FishingRod rod, IReadOnlyList<T> rows, Func<T, int> weight)
    {
        if (rows.Count == 0) return rows;
        int most = rows.Max(weight), total = rows.Sum(weight);
        return rod switch
        {
            FishingRod.Old => rows.Where(r => weight(r) == most),
            FishingRod.Good => rows.Where(r => weight(r) == most || weight(r) * 100 >= total * GoodRodShare),
            _ => rows
        };
    }

    /// <summary>
    /// Where a line cast from a place comes down, facing a way (65,536ths of a turn), or null where there is no water to
    /// fish ahead. Whether the caster may cast at all (standing, not swimming) is the caller's.
    /// </summary>
    public static OpenCast? Cast(OpenMap map, OpenPos feet, int yaw)
    {
        double turn = OpenYaw.Radians(yaw), wayX = Math.Sin(turn), wayZ = Math.Cos(turn);
        for (double ahead = Nearest; ahead <= Reach + 1e-6; ahead += Step)
        {
            var at = OpenPos.FromMetres(feet.MetresX + wayX * ahead, 0, feet.MetresZ + wayZ * ahead);
            if (map.Ground.WaterAt(at.MetresX, at.MetresZ) is not { } surface) continue;
            if (surface > feet.MetresY + Wade || surface < feet.MetresY - Drop) continue;
            if (OpenWildField.Afloat(map, null, at.X, at.Z) == null) continue;
            var float_ = at with { Y = OpenPos.Millimetres(surface) };
            // Out level from the eyes, then down: something as high as the eyes stops every cast beyond it, a deck only what is under it
            var eyes = new OpenVec(feet.MetresX, feet.MetresY + Eyes, feet.MetresZ);
            if (map.Ground.Raycast(eyes, new OpenVec(wayX, 0, wayZ), ahead) is not null) return null;
            if (map.Ground.Raycast(new OpenVec(at.MetresX, eyes.Y, at.MetresZ), new OpenVec(0, -1, 0), eyes.Y - surface) is not null) continue;
            // (the later of two zones over one another, as an area's is)
            return new OpenCast(float_, map.Zones.LastOrDefault(z => z.Water && z.HoldsWater(at.X, at.Z, float_.Y)));
        }
        return null;
    }

    /// <summary>
    /// What a cast hooks, or null for nothing: the rod's <see cref="Rate"/>, then a row of its share of the zone's table
    /// among those met now (<see cref="OpenWildField.InTheDraw"/>), the lead's ability having its say as on the grid and
    /// never a Repel. The level is the table's own, mapped by the region as any wild Pokémon's of an open map is.
    /// </summary>
    public static WildEncounterEntry? Hook(OpenZone? zone, FishingRod rod, OpenWildField wild, WildLead? lead, Random random)
    {
        if (zone == null || !wild.IsOpen(zone)) return null;
        var weather = wild.WeatherOf?.Invoke(zone) ?? FieldWeather.Clear;
        var rows = zone.Fishing.Where(s => wild.InTheDraw(s, weather)).ToList();
        if (rows.Count == 0 || random.Next(100) >= Rate(rod)) return null;
        var table = Bites(rod, rows, s => s.Weight).Select(EntryOf).ToList();
        return WildEncounterRules.Meet(table, water: true, lead is { } first ? first with { RepelLevel = null } : null, random);
    }

    /// <summary>A row of an open map's table as the grid's tables have it: a form by its species and its name, a row of ours at its own levels.</summary>
    private static WildEncounterEntry EntryOf(OpenSlot slot)
    {
        bool form = PokemonDatabase.Get(slot.Species) == null;
        return new WildEncounterEntry
        {
            SpeciesName = form ? PokemonDatabase.SpeciesOfForm(slot.Species)?.Name ?? slot.Species : slot.Species,
            FormName = form ? slot.Species : null,
            MinLevel = slot.MinLevel,
            MaxLevel = slot.MaxLevel,
            Weight = slot.Weight,
            Unmapped = slot.Ours
        };
    }
}
