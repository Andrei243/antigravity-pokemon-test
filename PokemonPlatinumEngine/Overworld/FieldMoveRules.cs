using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// The moves a Pokémon can use outside battle (plan 02 · S2), in the original's order (<c>FieldMoveList</c> in
/// <c>field_move_tasks.h</c>), which is also the order the party menu offers them in when one Pokémon knows several.
/// HeartGold's Whirlpool (plan 20 · J8) comes after Platinum's own, and Emerald's Dive (plan 21 · H5) after it, and its Secret Power
/// (plan 21 · H10) last.
/// </summary>
public enum FieldMove { Cut, Fly, Surf, Strength, Defog, RockSmash, Waterfall, RockClimb, Flash, Teleport, Dig, SweetScent, Chatter, MilkDrink, Softboiled, Whirlpool, Dive, SecretPower, Headbutt }

/// <summary>Why a field move can't be used here and now: the original's <c>FieldMoveError</c>.</summary>
public enum FieldMoveError
{
    None,
    /// <summary>Nothing here for it: no tree in front, no water, no fog, a town for Teleport.</summary>
    Location,
    /// <summary>The badge that lets it be used outside battle is missing.</summary>
    Badge,
    /// <summary>Someone is walking with the player (a partner of the story's), who can't follow.</summary>
    Partner,
    /// <summary>The player is already doing it: surfing, for Surf.</summary>
    State
}

/// <summary>
/// Where the player stands, as far as the field moves care: what lies in front, the place's weather and what the
/// place allows. The original works the same out in <c>FieldMoves_SetUsableMoves</c> and from the map's header;
/// the game fills one in from the map (<see cref="FieldMoveRules.SpotOf"/>), and a test writes one by hand.
/// </summary>
public sealed record FieldSpot
{
    /// <summary>The obstacle right in front of the player, if there is one.</summary>
    public PropType? Obstacle { get; init; }

    /// <summary>Deep water in front that the player could set out onto.</summary>
    public bool Water { get; init; }

    /// <summary>A rock face in front, along its grain.</summary>
    public bool RockFace { get; init; }

    /// <summary>A waterfall in front.</summary>
    public bool Waterfall { get; init; }

    /// <summary>A whirlpool in front (HeartGold's, plan 20 · J8).</summary>
    public bool Whirlpool { get; init; }

    /// <summary>
    /// Dark water under a surfer with a sea floor under it, where Dive goes down (Emerald's, plan 21 · H5;
    /// <see cref="FieldMovement.CanDive"/> without asking who knows the move).
    /// </summary>
    public bool Dive { get; init; }

    /// <summary>The sea floor under a diver, where Dive comes back up (<see cref="FieldMovement.CanSurface"/>).</summary>
    public bool Surface { get; init; }

    /// <summary>A secret base's spot in front (a tree, a shrub, an indent in rock: Emerald's, plan 21 · H10), where Secret Power opens a base.</summary>
    public bool SecretBase { get; init; }

    /// <summary>A tree in front that Headbutt shakes (HeartGold's behaviour, plan 38 · EX4).</summary>
    public bool HeadbuttTree { get; init; }

    /// <summary>
    /// The move a puzzle of the place wants worked on the tile the player stands on, if there is one (plan 21 · H12, part a;
    /// <see cref="Map.BrailleSpots"/>): that move can be used there whatever else the place says, and runs the puzzle's script.
    /// </summary>
    public FieldMove? Braille { get; init; }

    /// <summary>The place lies in fog that nobody has blown away.</summary>
    public bool Fog { get; init; }

    /// <summary>The place is a dark cave that nobody has lit.</summary>
    public bool Dark { get; init; }

    public bool Surfing { get; init; }

    /// <summary>The place's header lets one fly away from it (and so Teleport too, outside a town).</summary>
    public bool FlyAllowed { get; init; }

    /// <summary>A town or a city: Teleport isn't used there.</summary>
    public bool Town { get; init; }

    /// <summary>The region the player is in, whose badges open the field moves (plan 18 · W2; its file's <c>gates</c>).</summary>
    public string Region { get; init; } = RegionDatabase.Sinnoh;

    /// <summary>A cave whose header lets an Escape Rope be used in it: where Dig leads out.</summary>
    public bool CaveWithAWayOut { get; init; }

    /// <summary>Someone of the story is walking with the player.</summary>
    public bool Partner { get; init; }
}

/// <summary>
/// The rules of the field moves (plan 02 · S2): which a Pokémon knows, the badge each needs, and whether one can be
/// used where the player stands, by the original's checks in <c>src/field_move_tasks.c</c>. No drawing and no input:
/// the party menu asks it what to offer, the field asks it before it offers to cut a tree, and tests ask it.
/// </summary>
public static class FieldMoveRules
{
    /// <summary>
    /// The original's flags for what a field move leaves in force (<c>system_flags.c</c>): boulders that can be
    /// pushed, a dark cave lit, fog blown away. Scripts set them (<c>setflag FLAG_STRENGTH_ACTIVE</c>) and ask them.
    /// </summary>
    public const string StrengthFlag = "FLAG_STRENGTH_ACTIVE", FlashFlag = "FLAG_FLASH_ACTIVE", DefogFlag = "FLAG_DEFOG_ACTIVE";

    /// <summary>
    /// What is forgotten when the player comes to another place, by a step into another area or a warp
    /// (<c>FieldMapChange_UpdateGameData</c>): the place's local flags (a tree cut down grows back), Strength
    /// (<c>FieldSystem_InitFlagsOnMapChange</c>), and Flash and Defog unless the place is a cave too, so a cave's
    /// floors stay lit from one to the next (<c>field_map_change_flags.c</c>).
    /// </summary>
    public static void LeavePlace(StoryState story, bool intoCave)
    {
        story.ClearLocal();
        story.Unset(StrengthFlag);
        if (intoCave) return;
        story.Unset(FlashFlag);
        story.Unset(DefogFlag);
    }

    /// <summary>
    /// The field move that a move of battle is, by its name; Chatter is left out (in the original it records the
    /// player's voice through the handheld's microphone, which this game hasn't got: <c>docs/mechanics/rulings.md</c>).
    /// </summary>
    public static FieldMove? Of(string moveName) => moveName switch
    {
        "Cut" => FieldMove.Cut,
        "Fly" => FieldMove.Fly,
        "Surf" => FieldMove.Surf,
        "Strength" => FieldMove.Strength,
        "Defog" => FieldMove.Defog,
        "Rock Smash" => FieldMove.RockSmash,
        "Waterfall" => FieldMove.Waterfall,
        "Rock Climb" => FieldMove.RockClimb,
        "Flash" => FieldMove.Flash,
        "Teleport" => FieldMove.Teleport,
        "Dig" => FieldMove.Dig,
        "Sweet Scent" => FieldMove.SweetScent,
        "Milk Drink" => FieldMove.MilkDrink,
        "Soft-Boiled" => FieldMove.Softboiled,
        "Whirlpool" => FieldMove.Whirlpool,
        "Dive" => FieldMove.Dive,
        "Secret Power" => FieldMove.SecretPower,
        "Headbutt" => FieldMove.Headbutt,
        _ => null
    };

    /// <summary>The move's name as the move data has it.</summary>
    public static string MoveName(FieldMove move) => move switch
    {
        FieldMove.RockSmash => "Rock Smash",
        FieldMove.RockClimb => "Rock Climb",
        FieldMove.SweetScent => "Sweet Scent",
        FieldMove.MilkDrink => "Milk Drink",
        FieldMove.Softboiled => "Soft-Boiled",
        FieldMove.SecretPower => "Secret Power",
        _ => move.ToString()
    };

    /// <summary>
    /// The badge a move needs before it can be used outside battle in a region, by its name in the region's list; null
    /// for a move the region asks nothing for. The gates are the region's file's (plan 18 · W2): Sinnoh's are Platinum's
    /// (Relic for Defog and Fen for Surf, not Diamond and Pearl's), each as the original's check asks it.
    /// </summary>
    public static string? BadgeFor(FieldMove move, string region) =>
        RegionDatabase.Get(region)?.Gates.TryGetValue(move.ToString(), out var badge) == true ? badge : null;

    /// <summary>The field moves a Pokémon knows, in the order of its moves, as the party menu lists them.</summary>
    public static IEnumerable<FieldMove> Known(Pokemon pokemon)
    {
        foreach (var move in pokemon.Moves)
            if (Of(move.Name) is { } field) yield return field;
    }

    /// <summary>The first Pokémon of the team that knows a move (the original's <c>FindPartySlotWithMove</c>), fainted or not; never an Egg, which that passes by.</summary>
    public static Pokemon? Knower(Party party, FieldMove move) =>
        party.Members.FirstOrDefault(p => !p.IsEgg && p.Moves.Any(m => m.Name == MoveName(move)));

    /// <summary>
    /// Whether a move can be used where the player stands, by the original's check for it (<c>FieldMoves_Check*</c>):
    /// the badge first, then the place. Milk Drink and Soft-Boiled are judged in the party menu itself
    /// (<see cref="CanShareHp"/>).
    /// </summary>
    public static FieldMoveError Check(FieldMove move, FieldSpot spot, StoryState story)
    {
        if (BadgeFor(move, spot.Region) is { } badge && !story.HasBadge(spot.Region, badge)) return FieldMoveError.Badge;
        // A puzzle of the place that this move works where the player stands (Emerald's braille: the badge is still asked)
        if (spot.Braille == move) return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
        switch (move)
        {
            case FieldMove.Cut:
                return spot.Obstacle == PropType.CutTree ? FieldMoveError.None : FieldMoveError.Location;
            case FieldMove.RockSmash:
                return spot.Surfing || spot.Obstacle != PropType.CrackedRock ? FieldMoveError.Location : FieldMoveError.None;
            case FieldMove.Strength:
                return spot.Obstacle == PropType.StrengthBoulder ? FieldMoveError.None : FieldMoveError.Location;
            case FieldMove.Fly:
                if (!spot.FlyAllowed) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            case FieldMove.Surf:
                if (spot.Surfing) return FieldMoveError.State;
                if (!spot.Water) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            case FieldMove.Defog:
                return spot.Fog ? FieldMoveError.None : FieldMoveError.Location;
            case FieldMove.Waterfall:
                return spot.Waterfall ? FieldMoveError.None : FieldMoveError.Location;
            // HeartGold's: a whirlpool in front, faced from the water (plan 20 · J8)
            case FieldMove.Whirlpool:
                return spot.Whirlpool && spot.Surfing ? FieldMoveError.None : FieldMoveError.Location;
            // Emerald's: down from dark water with a floor under it, or up from the floor (SetUpFieldMove_Dive asks
            // TrySetDiveWarp for either), with nobody walking along (plan 21 · H5)
            case FieldMove.Dive:
                if (!spot.Dive && !spot.Surface) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            // Emerald's: a secret base's spot in front, on foot (SetUpFieldMove_SecretPower asks the tile ahead, and
            // a spot is never faced from the water), with nobody walking along (plan 21 · H10)
            case FieldMove.SecretPower:
                if (!spot.SecretBase || spot.Surfing) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            // HeartGold's: a tree in front, on foot, with no Badge asked (plan 38 · EX4)
            case FieldMove.Headbutt:
                return spot.HeadbuttTree && !spot.Surfing ? FieldMoveError.None : FieldMoveError.Location;
            case FieldMove.RockClimb:
                if (!spot.RockFace) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            case FieldMove.Flash:
                return spot.Dark ? FieldMoveError.None : FieldMoveError.Location;
            case FieldMove.Teleport:
                if (!spot.FlyAllowed || spot.Town) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            case FieldMove.Dig:
                if (!spot.CaveWithAWayOut) return FieldMoveError.Location;
                return spot.Partner ? FieldMoveError.Partner : FieldMoveError.None;
            case FieldMove.SweetScent:
                return FieldMoveError.None;
            default:
                // Milk Drink and Soft-Boiled are used on another Pokémon of the team, from the party menu
                return FieldMoveError.None;
        }
    }

    /// <summary>What the party menu says when a field move can't be used, in our own words.</summary>
    public static string Why(FieldMoveError error) => error switch
    {
        FieldMoveError.Badge => Text.Of("fieldMoves.why.badge"),
        FieldMoveError.Partner => Text.Of("fieldMoves.why.partner"),
        FieldMoveError.State => Text.Of("fieldMoves.why.state"),
        _ => Text.Of("fieldMoves.why.location")
    };

    /// <summary>
    /// Whether a Pokémon has the HP to give some away with Milk Drink or Soft-Boiled: more than a fifth of its
    /// most (<c>PartyMenu_StartFieldMoveHPTransfer</c>).
    /// </summary>
    public static bool CanShareHp(Pokemon giver) => giver.CurrentHP > giver.MaxHP / 5;

    /// <summary>
    /// Milk Drink or Soft-Boiled from one Pokémon to another: a fifth of the giver's most HP, or what the other is
    /// missing if that is less. Zero, with nothing changed, when it can't be done: itself, an Egg, a fainted
    /// Pokémon or one already at full health (<c>CheckCanUseHPTransferFieldMove</c>), or a giver too weak.
    /// </summary>
    public static int ShareHp(Pokemon giver, Pokemon taker)
    {
        if (!CanShareHp(giver) || taker == giver || taker.CurrentHP == 0 || taker.CurrentHP >= taker.MaxHP) return 0;
        int amount = Math.Min(giver.MaxHP / 5, taker.MaxHP - taker.CurrentHP);
        giver.CurrentHP -= amount;
        taker.CurrentHP += amount;
        return amount;
    }

    /// <summary>
    /// What lies where the player stands and in front of them, for <see cref="Check"/>: the obstacle, the water, a
    /// rock face or a waterfall ahead, and the place's weather and rules (fog that Defog has lifted reads as clear,
    /// a dark place Flash has lit as lit: <see cref="Map.FogLifted"/>, <see cref="Map.Lit"/>).
    /// </summary>
    public static FieldSpot SpotOf(Map map, int x, int y, Direction facing, Walker walker)
    {
        var (dx, dy) = FieldMovement.Delta(facing);
        int nx = x + dx, ny = y + dy;
        var area = map.AreaAt(x, y);
        var ahead = map.InBounds(nx, ny) ? map.BehaviourAt(nx, ny) : TileBehavior.None;
        var obstacle = map.InBounds(nx, ny) ? map.NpcIn(nx, ny, map.SurfaceAt(nx, ny, walker.Height).Height)?.Obstacle : null;
        return new FieldSpot
        {
            Obstacle = obstacle,
            Water = FieldMovement.CanStartSurf(map, x, y, facing, walker),
            RockFace = FieldMovement.IsRockFace(ahead, facing),
            Waterfall = ahead == TileBehavior.Waterfall,
            Whirlpool = ahead == TileBehavior.Whirlpool,
            Dive = FieldMovement.CanDive(map, x, y, walker with { Moves = walker.Moves | FieldMoves.Dive }),
            Surface = walker.Mode == TravelMode.Diving && FieldMovement.CanSurface(map, x, y),
            SecretBase = map.SecretBaseSpots.ContainsKey((nx, ny)),
            HeadbuttTree = ahead == TileBehavior.HeadbuttTree,
            Braille = map.BrailleSpots.TryGetValue((x, y), out var puzzle) ? puzzle.Move : null,
            Fog = map.WeatherAt(x, y) == FieldWeather.Fog,
            // (Flash is no use where it lifts no dark: the Battle Pyramid's floors, plan 14 · B10)
            Dark = Darkness.Covers(map) && map.FlashLifts,
            Surfing = walker.Mode == TravelMode.Surfing,
            Region = RegionDatabase.RegionOfMap(map.Name)?.Id ?? RegionDatabase.Sinnoh,
            // (nobody flies, teleports or digs out of the pasture: its gate is the way back to the PC, plan 35 · BN5)
            // (nor out of a cave made from a map file: a hideaway, plan 38 · EX6; nor out of Unova's reserve, whose
            // Safari Game ends at its gate, plan 38 · EX9)
            FlyAllowed = area?.FlyAllowed ?? (!map.IsIndoors && !map.IsCave && !Pasture.IsPasture(map.Name) && map.Name != Models.UnovaReserve.ZoneMap),
            Town = area?.IsTown ?? false,
            CaveWithAWayOut = (area?.IsCave ?? map.Setting == MapSetting.Cave) && (area?.EscapeRopeAllowed ?? false)
        };
    }
}
