using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// A Pokémon registered in Alola's Ride Pager (plan 23 · Z5, second part): its species, the field move it does in place
/// of a team member who knows it, the story flag that registers it and the region it answers in.
/// </summary>
public sealed record Ride(string Species, FieldMove Move, string Flag, string Region);

/// <summary>
/// Alola's Ride Pager (plan 23 · Z5; Sun and Moon's Poké Ride, as plan 23's Alola decisions have it: the pager's
/// Pokémon are grants). GPU-free, and nothing is stored but the story's flags: a ride is registered by its flag (the
/// kahuna's or the captain's script sets it), and while the player is in the ride's region its move is granted to the
/// field whatever the team knows, as <see cref="FieldHelp"/>'s helpers are but with no option and no HM, since the
/// island challenge hands the rides over in place of HMs. The ride's species is who is seen doing the move
/// (<see cref="FieldHelp.HelperFor(FieldMove, StoryState?, string?)"/>). Stoutland's Search and Mudsdale's Gallop are no
/// field move of the grid's and are not listed: Stoutland is a story flag alone (FLAG_ALOLA_RIDE_STOUTLAND), Mudsdale is one too
/// (plan 23 · Z7: MudsdaleFlag, lent by Tapu Village's rancher). Since wave 91 the three that carry the player on land
/// (<see cref="LandRides"/>) are ridden: the key item (<see cref="Item"/>) opens <c>common.RidePager</c>, whose
/// <c>ride "Tauros"</c> puts the player on its back (<see cref="TravelMode.Riding"/>, drawn sitting on its field sprite as a
/// surfer is) at a run's pace, and a charging Tauros breaks a cracked rock it runs into (<see cref="Charges"/>).
/// </summary>
public static class RidePager
{
    /// <summary>The key item that calls a ride (wave 91), handed over with Tauros by Hala's grand trial.</summary>
    public const string Item = "Ride Pager";

    /// <summary>The rides that carry the player on land, by species, and the flag each is registered by.</summary>
    public static readonly IReadOnlyList<(string Species, string Flag)> LandRides = new[]
    {
        ("Tauros", "FLAG_ALOLA_RIDE_TAUROS"),
        ("Stoutland", StoutlandFlag),
        ("Mudsdale", MudsdaleFlag),
    };

    /// <summary>
    /// The rides over the water (plan 23, Alola's water ride; rulings, "Poni's last places, Blush Mountain, Route 11 and the
    /// rides of the rough ground and the sea"): Sharpedo, registered by the gambler of Route 15, called under a surfer, at a
    /// bicycle's top speed, and ramming the rocks of the sea that stop a Lapras (<see cref="Rams"/>).
    /// </summary>
    public static readonly IReadOnlyList<(string Species, string Flag)> WaterRides = new[]
    {
        ("Sharpedo", SharpedoFlag),
        ("Mantine", MantineFlag),
    };

    /// <summary>The flag that registers Mantine (Big Wave Beach's surfer, once the player has ridden the beach's course).</summary>
    public const string MantineFlag = "FLAG_ALOLA_RIDE_MANTINE";

    /// <summary>
    /// Whether a ride over the water skims the sea so lightly that nothing in it notices the rider (Mantine Surf): a surfer
    /// on its back meets no wild Pokémon in the water (plan 23, Mantine Surf; rulings, "Sharpedo's currents, Mantine Surf,
    /// ...").
    /// </summary>
    public static bool Skims(string? species) => string.Equals(species, "Mantine", StringComparison.OrdinalIgnoreCase);

    /// <summary>The flag that registers Sharpedo (Route 15's gambler).</summary>
    public const string SharpedoFlag = "FLAG_ALOLA_RIDE_SHARPEDO";

    /// <summary>A ride over the water by its species; null where the pager has none.</summary>
    public static (string Species, string Flag)? WaterRideOf(string? species) =>
        WaterRides.FirstOrDefault(r => string.Equals(r.Species, species, StringComparison.OrdinalIgnoreCase)) is { Species: not null } ride ? ride : null;

    /// <summary>Whether a species is a ride over the water.</summary>
    public static bool IsWaterRide(string? species) => WaterRideOf(species) != null;

    /// <summary>The ride a tile is crossed on and on nothing else (<see cref="FieldMovement.Step"/>): Route 17's drifts, Alola's rough ground; null for any other.</summary>
    public static string? OnlyRideOver(TileBehavior behaviour) => behaviour switch
    {
        TileBehavior.SnowDrift => "Mamoswine",
        TileBehavior.RoughGround => "Mudsdale",
        _ => null
    };

    /// <summary>Whether a ride gallops over rough ground (Mudsdale's Gallop, <see cref="TileBehavior.RoughGround"/>).</summary>
    public static bool CrossesRoughGround(string? species) => string.Equals(species, "Mudsdale", StringComparison.OrdinalIgnoreCase);

    /// <summary>Whether a ride rams the rocks of the sea apart (Sharpedo's Jet).</summary>
    public static bool Rams(string? species) => string.Equals(species, "Sharpedo", StringComparison.OrdinalIgnoreCase);

    /// <summary>
    /// Whether a ride goes through a current against its flow (Sharpedo's Jet): a surfer on Lapras's back is carried on by a
    /// current (<see cref="FieldMovement.Carries"/>) and cannot fight it; on Sharpedo's they cross it as calm water (plan 23,
    /// Alola's strong currents; rulings, "Sharpedo's currents, Mantine Surf, ...").
    /// </summary>
    public static bool StemsCurrents(string? species) => string.Equals(species, "Sharpedo", StringComparison.OrdinalIgnoreCase);

    /// <summary>A ride on land by its species; null where the pager has none.</summary>
    public static (string Species, string Flag)? LandRideOf(string species) =>
        LandRides.FirstOrDefault(r => string.Equals(r.Species, species, StringComparison.OrdinalIgnoreCase)) is { Species: not null } ride ? ride : null;

    /// <summary>
    /// The rides a place lends, with no pager and no flag (plan 23, Kalos's Mamoswine ride; docs/mechanics/rulings.md,
    /// "Kalos's Gyms, its water and the Mamoswine ride"): X and Y's Mamoswine waits at both ends of Route 17, the
    /// Mamoswine Road, whose drifts only a ridden Pokémon crosses (<see cref="TileBehavior.SnowDrift"/>). Got on there by
    /// talking to it (<c>common.Mamoswine</c>'s <c>ride "Mamoswine"</c>), and got off as the player leaves the area.
    /// </summary>
    public static readonly IReadOnlyList<(string Species, string Region, string Area)> LentRides = new[]
    {
        ("Mamoswine", RegionDatabase.Kalos, "kalos_route_17"),
    };

    /// <summary>A lent ride by its species; null where no place lends one.</summary>
    public static (string Species, string Region, string Area)? LentRideOf(string? species) =>
        LentRides.FirstOrDefault(r => string.Equals(r.Species, species, StringComparison.OrdinalIgnoreCase)) is { Species: not null } ride ? ride : null;

    /// <summary>Whether a lent ride may be ridden in a region's area: only where it is lent.</summary>
    public static bool LentHere(string? species, string region, string? area) =>
        LentRideOf(species) is { } lent && lent.Region == region && string.Equals(lent.Area, area, StringComparison.OrdinalIgnoreCase);

    /// <summary>The species a ride is known by, the pager's or a lent one's; null for neither.</summary>
    public static string? SpeciesOf(string species) => LandRideOf(species)?.Species ?? LentRideOf(species)?.Species ?? WaterRideOf(species)?.Species;

    /// <summary>
    /// Whether the player may get on a ride here: the region offers riding (<c>movement.modes</c> lists
    /// <see cref="RegionMode.Ride"/>, Alola's) and the ride is registered by its flag; or the ride is lent in the area the
    /// player stands in (<paramref name="area"/>: Kalos's Mamoswine on Route 17), whatever the region offers.
    /// </summary>
    public static bool CanRide(string species, StoryState story, Region region, string? area = null) =>
        LentHere(species, region.Id, area)
        || region.Movement.Offers(RegionMode.Ride) && (LandRideOf(species) ?? WaterRideOf(species)) is { } ride && story.Has(ride.Flag);

    /// <summary>Whether a ride breaks a cracked rock it runs into (Tauros's charge), as Rock Smash does.</summary>
    public static bool Charges(string? species) => string.Equals(species, "Tauros", StringComparison.OrdinalIgnoreCase);

    /// <summary>The rides, in the order the island challenge hands them over.</summary>
    public static readonly IReadOnlyList<Ride> Rides = new[]
    {
        // Hala's, after Melemele's grand trial: a charge that breaks cracked rocks
        new Ride("Tauros", FieldMove.RockSmash, "FLAG_ALOLA_RIDE_TAUROS", RegionDatabase.Alola),
        // Lana's, at Brooklet Hill: across the water
        new Ride("Lapras", FieldMove.Surf, "FLAG_ALOLA_RIDE_LAPRAS", RegionDatabase.Alola),
        // Kiawe's, after Wela Volcano Park's trial: to any place visited (plan 23 · Z6 hands it over)
        new Ride("Charizard", FieldMove.Fly, "FLAG_ALOLA_RIDE_CHARIZARD", RegionDatabase.Alola),
        // Poni's: boulders pushed (plan 23 · Z7 hands it over)
        new Ride("Machamp", FieldMove.Strength, "FLAG_ALOLA_RIDE_MACHAMP", RegionDatabase.Alola),
    };

    /// <summary>The flag that registers Stoutland, whose Search finds hidden items; no field move of the grid's.</summary>
    public const string StoutlandFlag = "FLAG_ALOLA_RIDE_STOUTLAND";

    /// <summary>The flag that registers Mudsdale, whose Gallop crosses rough ground; no field move of the grid's either (plan 23 · Z7: Tapu Village's rancher lends it).</summary>
    public const string MudsdaleFlag = "FLAG_ALOLA_RIDE_MUDSDALE";

    /// <summary>The rides registered and answering in a region.</summary>
    public static IEnumerable<Ride> Registered(StoryState story, string region) =>
        Rides.Where(r => r.Region == region && story.Has(r.Flag));

    /// <summary>The field moves the registered rides grant in a region.</summary>
    public static IEnumerable<FieldMove> Granted(StoryState story, string region) =>
        Registered(story, region).Select(r => r.Move).Distinct();

    /// <summary>The ride that does a move in a region, if one is registered.</summary>
    public static Ride? RideFor(FieldMove move, StoryState story, string region) =>
        Registered(story, region).FirstOrDefault(r => r.Move == move);
}
