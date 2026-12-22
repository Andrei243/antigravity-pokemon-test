using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// The Pokémon at the head of the party, as far as the wild Pokémon care (the original's
/// <c>WildEncounters_FieldParams</c>): its ability works in the field whether it can fight or not, and so does
/// what it holds (<paramref name="HoldEffect"/>: a Cleanse Tag's <c>EncountersDown</c>). The bag's aids ride with it
/// (plan 06 · R11): <paramref name="RepelLevel"/> is the level of the team's first Pokémon that can fight while a
/// Repel works, and <paramref name="Flute"/> the flute played in this place. <paramref name="Feeder"/> is the Pokéblock
/// lying on a feeder of Hoenn's Safari Zone within reach of where the player stands (plan 21 · H11, part d), which
/// chooses the nature before the lead's Synchronize has its say.
/// </summary>
public readonly record struct WildLead(string? Ability, int Level, Nature Nature, Gender Gender, string? HoldEffect = null,
    int? RepelLevel = null, Flute Flute = Flute.None, Pokeblock? Feeder = null)
{
    public static WildLead? Of(Party party) =>
        party.Members.Count == 0 ? null
        // An Egg at the head of the team brings no ability to bear (the original's isFirstMonEgg; plan 06 · R15)
        : party.Members[0].IsEgg ? new WildLead(null, party.Members[0].Level, party.Members[0].Nature, party.Members[0].Gender)
        : new WildLead(party.Members[0].AbilityName, party.Members[0].Level, party.Members[0].Nature, party.Members[0].Gender, party.Members[0].HeldItem?.HoldEffect);

    /// <summary>The lead with the bag's aids: the Repel's level from the first that can fight (<c>Party_FindFirstEligibleBattler</c>), and the flute.</summary>
    public static WildLead? Of(Party party, EncounterAids aids) => Of(party) is { } lead
        ? lead with { RepelLevel = aids.RepelActive ? party.FirstUsable?.Level : null, Flute = aids.Flute }
        : null;
}

/// <summary>
/// What the lead's ability does to the wild Pokémon met (plan 06 · R7), following the original's
/// <c>src/overlay006/wild_encounters.c</c>, with no drawing or input: how often one is met, which of the place's
/// table it is, its level, whether it is scared off, its nature and its gender. Each function names the one it
/// was read from.
/// </summary>
public static class WildEncounterRules
{
    /// <summary>
    /// <c>ModifyEncounterRateWithFieldParams</c>: twice the place's rate with Arena Trap, No Guard or Illuminate;
    /// half with White Smoke, Quick Feet or Stench, with Sand Veil in a sandstorm and with Snow Cloak in the snow;
    /// never over a hundred. Then <c>ModifyEncounterRateWithFlute</c> (plan 06 · R11): half with the Black Flute,
    /// half again with the White one. Then <c>ModifyEncounterRateWithHeldItem</c>: two thirds of that with a Cleanse
    /// Tag or a Pure Incense in the lead's hands (plan 06 · R8).
    /// </summary>
    public static int Rate(int rate, WildLead? lead, FieldWeather weather)
    {
        if (lead is not { } first) return rate;
        switch (first.Ability)
        {
            case "Arena Trap" or "No Guard" or "Illuminate":
                rate *= 2;
                break;
            case "Sand Veil" when weather == FieldWeather.Sandstorm:
            case "Snow Cloak" when weather is FieldWeather.Snow or FieldWeather.HeavySnow or FieldWeather.Blizzard:
            case "White Smoke" or "Quick Feet" or "Stench":
                rate /= 2;
                break;
        }
        rate = Math.Min(rate, 100);
        if (first.Flute == Flute.Black) rate /= 2;
        else if (first.Flute == Flute.White) rate += rate / 2;
        if (first.HoldEffect == PokemonPlatinumEngine.Battle.Effects.HeldItemEffects.EncountersDown) rate = rate * 2 / 3;
        return rate;
    }

    /// <summary>Emerald's ceiling of a rate counted in sixteenths (<c>MAX_ENCOUNTER_RATE</c>, 2880).</summary>
    public const int GbaMaxEncounterRate = 2880;

    /// <summary>
    /// Whether a rock just smashed has a Pokémon under it (plan 21 · H4; Emerald's <c>RockSmashWildEncounter</c>, which
    /// calls <c>DoWildEncounterRateTest(rate, TRUE)</c>): the area's rate in sixteenths, two thirds of it with a Cleanse
    /// Tag in the lead's hands, half with the Black Flute and half again with the White, never over 2,880, against a
    /// draw out of 2,880 (<c>EncounterOddsCheck</c>). The lead's ability has no say, nor a Repel. Platinum has no such
    /// table, so its rocks hide nothing.
    /// </summary>
    public static bool RockSmashMeets(int rate, WildLead? lead, Random rng)
    {
        if (rate <= 0) return false;
        int odds = rate * 16;
        if (lead is { } first)
        {
            if (first.Flute == Flute.Black) odds /= 2;
            else if (first.Flute == Flute.White) odds += odds / 2;
            if (first.HoldEffect == PokemonPlatinumEngine.Battle.Effects.HeldItemEffects.EncountersDown) odds = odds * 2 / 3;
        }
        odds = Math.Min(odds, GbaMaxEncounterRate);
        return rng.Next(GbaMaxEncounterRate) < odds;
    }

    /// <summary>
    /// The wild Pokémon a step has met, or null when the lead scared it off (<c>TryGenerateWildMon</c>): the slot
    /// of the table, its level, Keen Eye and Intimidate's say, then the gender and the nature the lead's ability
    /// chose for it. What comes back is a row of its own, with the level decided.
    /// </summary>
    /// <param name="keptAway">
    /// Whether Keen Eye, Intimidate and a Repel can keep the Pokémon away: not one drawn out by Sweet Scent or Honey
    /// (<c>WildEncounters_TrySweetScentEncounter</c> sets <c>ignoreAbilityBlock</c> and leaves the Repel out).
    /// </param>
    public static WildEncounterEntry? Meet(IReadOnlyList<WildEncounterEntry> table, bool water, WildLead? lead, Random rng, bool keptAway = true)
    {
        if (table.Count == 0) return null;
        var slot = Slot(table, water, lead, rng);
        int level = Level(table, slot, water, lead, rng);
        if (keptAway && ScaredOff(lead, level, rng)) return null;
        if (keptAway && RepelTurnsAway(lead, level)) return null;
        // A horde's others each draw a level of their own as the first did (plan 14 · B3); nothing is drawn for one alone
        int[]? others = slot.Count > 1 ? Enumerable.Range(1, slot.Count - 1).Select(_ => Level(table, slot, water, lead, rng)).ToArray() : null;
        return new WildEncounterEntry
        {
            SpeciesName = slot.SpeciesName,
            MinLevel = level,
            MaxLevel = level,
            Weight = slot.Weight,
            Count = slot.Count,
            OthersLevels = others,
            Unmapped = slot.Unmapped,
            FormName = slot.FormName,
            Outbreak = slot.Outbreak,
            Moves = slot.Moves,
            Gender = GenderFor(PokemonDatabase.Get(slot.SpeciesName), lead, rng),
            Nature = NatureFor(lead, rng)
        };
    }

    /// <summary>
    /// Which row of the table: with Magnet Pull one time in two a Steel type's row, with Static an Electric
    /// type's, each such row as likely as another, when the table has some and isn't made of them
    /// (<c>TryGetSlotForTypeMatchAbility</c>); otherwise a row by its weight. On the water only Static pulls: the
    /// original overwrites what Magnet Pull found there, and so does this.
    /// </summary>
    public static WildEncounterEntry Slot(IReadOnlyList<WildEncounterEntry> table, bool water, WildLead? lead, Random rng)
    {
        var pulled = lead?.Ability switch
        {
            "Magnet Pull" when !water => OfType(table, PokemonType.Steel, rng),
            "Static" => OfType(table, PokemonType.Electric, rng),
            _ => null
        };
        if (pulled != null) return pulled;

        int roll = rng.Next(table.Sum(e => e.Weight));
        foreach (var e in table)
        {
            roll -= e.Weight;
            if (roll < 0) return e;
        }
        return table[0];
    }

    private static WildEncounterEntry? OfType(IReadOnlyList<WildEncounterEntry> table, PokemonType type, Random rng)
    {
        if (rng.Next(2) != 0) return null;
        var matching = table.Where(e => PokemonDatabase.Get(e.SpeciesName) is { } s && (s.PrimaryType == type || s.SecondaryType == type)).ToList();
        return matching.Count == 0 || matching.Count == table.Count ? null : matching[rng.Next(matching.Count)];
    }

    /// <summary>
    /// The level: a row's own, or one of its range. With Hustle, Vital Spirit or Pressure one time in two it is
    /// the highest the place has for that species: the top of the row's range (<c>GetWildMonLevel</c>, the
    /// water's rows), or the row of the same species with the highest level (<c>TryFindHigherLevelSlot</c>, the
    /// land's, whose rows have one level each).
    /// </summary>
    public static int Level(IReadOnlyList<WildEncounterEntry> table, WildEncounterEntry slot, bool water, WildLead? lead, Random rng)
    {
        int low = Math.Min(slot.MinLevel, slot.MaxLevel), high = Math.Max(slot.MinLevel, slot.MaxLevel);
        int level = high > low ? low + rng.Next(high - low + 1) : low;
        if (lead?.Ability is not ("Hustle" or "Vital Spirit" or "Pressure") || rng.Next(2) == 0) return level;
        if (water) return high;
        return Math.Max(high, table.Where(e => e.SpeciesName == slot.SpeciesName).Max(e => Math.Max(e.MinLevel, e.MaxLevel)));
    }

    /// <summary><c>RepelPreventsEncounter</c>: while a Repel works, a wild Pokémon of a lower level than the team's first that can fight stays away.</summary>
    public static bool RepelTurnsAway(WildLead? lead, int wildLevel) => lead?.RepelLevel is { } level && level > wildLevel;

    /// <summary><c>FirstMonAbilityPreventsEncounter</c>: with Keen Eye or Intimidate on a lead above level 5, a wild Pokémon five levels or more below it stays away one time in two.</summary>
    public static bool ScaredOff(WildLead? lead, int wildLevel, Random rng)
    {
        if (lead is not { Ability: "Keen Eye" or "Intimidate" } first || first.Level <= 5) return false;
        return wildLevel <= first.Level - 5 && rng.Next(2) == 0;
    }

    /// <summary>
    /// <c>GetNatureForWildMon</c>: with Synchronize the lead's own nature one time in two; null leaves it to chance. In
    /// Hoenn's Safari Zone a Pokéblock on a feeder in reach chooses first (Emerald's <c>PickWildMonNature</c>, plan 21 ·
    /// H11, part d; <see cref="PokeblockFeeders.NatureFor"/>), and nothing is drawn for it where none lies.
    /// </summary>
    public static Nature? NatureFor(WildLead? lead, Random rng)
    {
        if (lead?.Feeder is { } block && PokeblockFeeders.NatureFor(block, rng) is { } liked) return liked;
        return lead is { Ability: "Synchronize" } first && rng.Next(2) == 0 ? first.Nature : null;
    }

    /// <summary>
    /// What a wild Pokémon is holding (plan 06 · R13; <c>Pokemon_GiveHeldItem</c>, from <c>AddWildMonToParty</c>): a
    /// species whose two items are one and the same always holds it; otherwise, out of a hundred, 45 hold nothing, 50
    /// its common item and 5 its rare one, or with Compound Eyes at the head of the party 20, 60 and 20. A trainer's
    /// Pokémon, a roamer and the catching lesson's are given nothing this way. The roll is drawn whatever the species.
    /// The Spindle Charm in the bag (plan 46 · CP27, ours) gives Compound Eyes' shares with the same one draw, and the two
    /// don't add up.
    /// </summary>
    public static ItemData? HeldItem(PokemonSpecies species, WildLead? lead, Random rng, bool spindleCharm = false)
    {
        int roll = rng.Next(100);
        var items = species.WildItems;
        string? common = items?.Common, rare = items?.Rare;
        if (common != null && common == rare) return ItemDatabase.Get(common);
        var (none, upToCommon) = lead?.Ability == "Compound Eyes" || spindleCharm ? (20, 80) : (45, 95);
        if (roll < none) return null;
        string? held = roll < upToCommon ? common : rare;
        return held == null ? null : ItemDatabase.Get(held);
    }

    /// <summary><c>CreateWildMon</c>: with Cute Charm, two times in three, the gender the lead isn't, for a species that has both; null leaves it to chance.</summary>
    public static Gender? GenderFor(PokemonSpecies? species, WildLead? lead, Random rng)
    {
        if (lead is not { Ability: "Cute Charm" } first || species == null || species.GenderRatio is <= 0 or >= 8) return null;
        if (first.Gender == Gender.Genderless || rng.Next(3) == 0) return null;
        return first.Gender == Gender.Female ? Gender.Male : Gender.Female;
    }
}

/// <summary>
/// What an SOS battle's chain gives the ally that answers a call (plan 14 · B5; <c>docs/mechanics/rulings.md</c>,
/// "SOS calls"): the IVs it is sure to have whole, the chance in a hundred that it has its hidden ability, and the extra
/// rolls it is given for being shiny, each by the chain's length (the calls answered in the battle, this one included),
/// in Sun and Moon's steps. A chain of its own: it shares nothing with the Poké Radar's (plan 06 · R13) or the DexNav's.
/// </summary>
public static class SosChain
{
    /// <param name="PerfectIvs">How many of its six IVs are 31, each a different stat.</param>
    /// <param name="HiddenAbilityChance">Out of 100, the chance it has its species' hidden ability (under rules that have SOS calls alone).</param>
    /// <param name="ShinyRolls">How many more personalities are drawn for it, against the odds the run gives, if it came out plain.</param>
    public readonly record struct Bonus(int PerfectIvs, int HiddenAbilityChance, int ShinyRolls);

    /// <summary>The longest chain counted: a longer one gives what this one does.</summary>
    public const int Longest = 255;

    /// <summary>The bonus of the ally that makes the chain <paramref name="chain"/> long.</summary>
    public static Bonus Of(int chain)
    {
        chain = Math.Clamp(chain, 0, Longest);
        int ivs = chain switch { >= 30 => 4, >= 20 => 3, >= 10 => 2, >= 5 => 1, _ => 0 };
        int hidden = chain switch { >= 30 => 15, >= 20 => 10, >= 10 => 5, _ => 0 };
        int shiny = chain switch { >= 31 => 12, >= 21 => 8, >= 11 => 4, _ => 0 };
        return new Bonus(ivs, hidden, shiny);
    }
}
