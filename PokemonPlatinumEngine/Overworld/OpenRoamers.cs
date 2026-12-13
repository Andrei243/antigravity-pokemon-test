using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>
/// Carpathia's two roamers on its open map (plan 46 · CP25b, its second sitting; the chapters' section 6, decisions 18
/// and 21), with no drawing or input. Solzmeu and Lunacolac are set loose on the ridge at III-8 (<c>roamer start</c>,
/// at level 70) and from then on stand at one of their places a day: Solzmeu by day (6:00 to 18:00) at the observatory's
/// pass, the stone faces, the coast's harbour or the high pass, Lunacolac by night at the plateau town's lab garden, the
/// reed meadow, the old forest's gate or the castle's gate, so they are never out at once and never in one area. Each
/// day's place is worked out from the day's number (<see cref="SpecialEncounters.DailyNumber"/>), never drawn: a game
/// that has them takes nothing more from <see cref="Dice"/> or the field's chance than one that hasn't. Met in battle
/// it only watches for two turns and runs at the end of the third unless held (the battle's wary terms), and having
/// fled it is gone for the day (<see cref="GoneFlag"/>, a daily flag). It keeps its HP and condition between meetings
/// as every roamer does (<see cref="Roamers.AfterBattle"/>); caught or knocked out it roams no more.
/// </summary>
public static class OpenRoamers
{
    /// <summary>The flag the ridge sets at III-8 (<c>CreastaFurtunii.txt</c>, <c>TheRoamersLeave</c>): until then neither is out.</summary>
    public const string OutFlag = "FLAG_CARPATHIA_ROAMERS_OUT";

    /// <summary>The region whose roamers these are, as <see cref="Roamers.RegionOf"/> names it.</summary>
    public const string Region = "carpathia";

    /// <summary>The scripts of <c>carpathia_roamers.txt</c> the game starts as each is first seen (the chapters' V2), by <see cref="IndexOf"/>.</summary>
    public static readonly string[] SeenScripts = { "SolzmeuSeen", "LunacolacSeen" };

    /// <summary>Which of the two a roamers' slot is (0 Solzmeu, 1 Lunacolac), counted among the region's slots.</summary>
    public static int IndexOf(int slot)
    {
        int n = 0;
        for (int i = 0; i < slot; i++)
            if (Roamers.RegionOf(i) == Region) n++;
        return n;
    }

    /// <summary>Solzmeu's places, by the open map's markers, in the order the day's number picks them.</summary>
    public static readonly string[] SolzmeuPlaces = { "observatory_pasture", "great_face", "pescarusa_quay", "route_8_saddle" };

    /// <summary>Lunacolac's places, by the open map's markers.</summary>
    public static readonly string[] LunacolacPlaces = { "lesson_grass", "ielele_meadow", "carved_gate", "castle_gate" };

    /// <summary>How far from the player one is put down at its place (the open field's own reach, inside its despawn).</summary>
    public const int ShowWithin = 64_000;

    /// <summary>Nor while the player is nearer than this, in millimetres: one who arrives at its place doesn't land on it.</summary>
    public const int NotWithin = 20_000;

    /// <summary>
    /// How many legs one runs from a player who comes near (each the field's flight from them, some 12 m) before it
    /// stands at bay and lets itself be touched: sensing the player at thirty metres, it would otherwise never be reached.
    /// </summary>
    public const int Flights = 6;

    /// <summary>The places of a slot's roamer, or nothing for a slot that isn't one of Carpathia's.</summary>
    public static string[] PlacesOf(int slot) => Roamers.Slots[slot].Species switch
    {
        "Solzmeu" when Roamers.OnAnOpenMap(slot) => SolzmeuPlaces,
        "Lunacolac" when Roamers.OnAnOpenMap(slot) => LunacolacPlaces,
        _ => Array.Empty<string>()
    };

    /// <summary>Whether a slot's roamer is out at an hour of the day: Solzmeu from 6:00 to 18:00, Lunacolac the rest.</summary>
    public static bool OutAt(int slot, int hour)
    {
        bool day = hour is >= 6 and < 18;
        return Roamers.Slots[slot].Species == "Solzmeu" ? day : !day;
    }

    /// <summary>The marker of a slot's place today: one of its four, by the day's number and the slot.</summary>
    public static string PlaceToday(int slot, uint dailyNumber)
    {
        var places = PlacesOf(slot);
        if (places.Length == 0) return "";
        return places[(int)(SplitMix.Mix(dailyNumber, (uint)slot, 0xC25Bu) % (uint)places.Length)];
    }

    /// <summary>The daily flag set once a slot's roamer has fled the player (in battle or by the player's running): gone until tomorrow.</summary>
    public static string GoneFlag(int slot) => $"{StoryState.DailyFlagPrefix}CARPATHIA_{Roamers.Slots[slot].Species.ToUpperInvariant()}_GONE";

    /// <summary>The flag set the first time a slot's roamer is seen on the open map (the chapters' V2, once).</summary>
    public static string SeenFlag(int slot) => $"FLAG_CARPATHIA_{Roamers.Slots[slot].Species.ToUpperInvariant()}_SEEN_ROAMING";

    /// <summary>The flag set the first time a slot's roamer's HP falls into the red in battle (the chapters' V3, once).</summary>
    public static string RedFlag(int slot) => $"FLAG_CARPATHIA_{Roamers.Slots[slot].Species.ToUpperInvariant()}_SPOKE_IN_BATTLE";

    /// <summary>The flag set the first time the player sends a caught one out (the chapters' V4, once).</summary>
    public static string SentFlag(string species) => $"FLAG_CARPATHIA_{species.ToUpperInvariant()}_SPOKE_SENT_OUT";

    /// <summary>
    /// The marker a slot's roamer stands at now, or null when it isn't out: set loose and still roaming, the ridge's
    /// flag set, its hour, and not gone for the day.
    /// </summary>
    public static string? WhereNow(int slot, SpecialEncounters state, StoryState story, int hour)
    {
        if (!Roamers.OnAnOpenMap(slot) || slot >= state.Roamers.Count) return null;
        if (!state.Roamers[slot].Active || story.Var(Roamers.StateVariable(slot)) != Roamers.Roaming) return null;
        if (!story.Has(OutFlag) || story.Has(GoneFlag(slot)) || !OutAt(slot, hour)) return null;
        return PlaceToday(slot, state.DailyNumber);
    }
}
