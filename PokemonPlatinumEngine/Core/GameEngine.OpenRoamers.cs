using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// Carpathia's roamers on its open map (plan 46 · CP25b, its second sitting; <see cref="OpenRoamers"/> has the rules):
/// each stands at its place of the day while its hour lasts, a wild Pokémon of the field like any other (drawn by the
/// field's own figures and met by its own touch), but put down by the engine in a zone of its own, so the map's zones
/// bring nothing else out of it and nothing of it is drawn from the field's chance. It runs from a player who comes
/// near, three times, then stands at bay; met, it is the roamer the save keeps, at the HP it was left with, in a wary
/// battle: two turns of watching and a run at the end of the third unless held. Having run, it is gone for the day.
/// </summary>
public partial class GameEngine
{
    /// <summary>The scripts' file of the roamers' moments (<c>Data/scripts/carpathia_roamers.txt</c>), which the engine starts itself.</summary>
    public const string RoamerScripts = "carpathia_roamers";

    /// <summary>The scripts of that file the game starts itself: each one's first sight (the chapters' V2).</summary>
    public static readonly string[] RoamerSeenScripts = OpenRoamers.SeenScripts;

    // The slot of the roamer whose battle is under way, met in an open map; -1 otherwise
    private int openRoamerMet = -1;

    /// <summary>A roamer's senses: it sees thirty metres before it, smells fifteen (thirty for one who runs), and keeps no distance.</summary>
    private static readonly OpenWildKind RoamerSenses = new(OpenTemperament.Shy, 30_000, OpenYaw.Turn * 90 / 360, 15_000, 0);

    /// <summary>
    /// After a frame's ticks in an open map of Carpathia: each roamer out now stands at its place when the player is near
    /// it, and one whose hour is over, or that is gone for the day, is taken off the field. Nothing is drawn.
    /// </summary>
    private void KeepTheOpenRoamers(OpenField field)
    {
        if (!string.Equals(field.Map.Region, RegionDatabase.Carpathia, StringComparison.OrdinalIgnoreCase)) return;
        int hour = (int)GameClock.Hour;
        for (int slot = 0; slot < Roamers.Slots.Length; slot++)
        {
            if (!Roamers.OnAnOpenMap(slot)) continue;
            OpenWildPokemon? standing = null;
            foreach (var w in field.Wild.All) if (w.RoamerSlot == slot) { standing = w; break; }
            string? place = OpenRoamers.WhereNow(slot, flow.Encounters, flow.Story, hour);
            if (place == null || field.Map.Marker(place) is not { } marker)
            {
                if (standing != null) field.Wild.Remove(standing);
                continue;
            }
            if (standing != null || ScriptRunning) continue;
            // Put down only while the player is between twenty and sixty-four metres off: never on top of someone who has
            // just arrived at its place (Pescărușa's quay is where the fisherman's boat lands)
            long far = marker.Pos.GroundDistanceSquared(field.Player.Pos);
            if (far > (long)OpenRoamers.ShowWithin * OpenRoamers.ShowWithin || far < (long)OpenRoamers.NotWithin * OpenRoamers.NotWithin) continue;
            var roamer = flow.Encounters.Roamers[slot];
            var zone = RoamerZone(field.Map, slot, place, marker.Pos);
            field.Wild.Put(field.Map, zone, zone.Slots[0], roamer.Level, marker.Pos, marker.Yaw, RoamerSenses, slot);
        }
    }

    // A roamer's zone at a marker, made once: twenty metres about it, which its wandering keeps to
    private readonly Dictionary<(int Slot, string Place), OpenZone> roamerZones = new();

    private OpenZone RoamerZone(OpenMap map, int slot, string place, OpenPos at)
    {
        if (roamerZones.TryGetValue((slot, place), out var zone)) return zone;
        const int half = 20_000;
        var square = new List<(int, int)> { (at.X - half, at.Z - half), (at.X + half, at.Z - half), (at.X + half, at.Z + half), (at.X - half, at.Z + half) };
        string species = Roamers.Slots[slot].Species;
        zone = new OpenZone("roamer_" + species.ToLowerInvariant(), map.AreaAt(at)?.Key ?? map.Name, square, at.Y - 10_000, at.Y + 10_000,
            new[] { new OpenSlot(species, Roamers.Slots[slot].Level, Roamers.Slots[slot].Level, 1) }, 0, 1);
        roamerZones[(slot, place)] = zone;
        return zone;
    }

    /// <summary>
    /// A roamer of the open map touched: the Pokémon the save keeps for its slot (its IVs, HP and condition as the last
    /// meeting left them), in a wary battle that gives what any wild battle gives. Nothing is drawn for it here: its
    /// nature and gender were drawn as it was set loose.
    /// </summary>
    private bool MeetOpenRoamer(OpenField field, OpenWildPokemon seen)
    {
        int slot = seen.RoamerSlot;
        field.Wild.Met(seen);
        openWildMet = seen.Zone;
        openRoamerMet = slot;
        var wild = Roamers.ToBattle(flow.Encounters.Roamers[slot]);
        flow.FieldEncounter = true;
        wildSurprised = OpenWildField.FromBehind(field.Player.Yaw, seen.Yaw);
        string place = field.Map.AreaAt(field.Player.Pos)?.Key ?? field.Map.Name;
        openWildStood = seen.Pos;
        MeetWildPokemon(wild, BattleKind.Normal, nuzlockeCatch: Nuzlocke.Meet(flow.Run, flow.RunState, place, wild, flow.Pokedex),
            terms: new BattleTerms(WatchTurns: 2, FleeAfterTurns: 3));
        return true;
    }

    /// <summary>
    /// How a battle with a roamer of the open map ended, once <see cref="Roamers.AfterBattle"/> has kept its HP or let it
    /// go: one still roaming has run (by its own flight or the player's), and is gone for the day.
    /// </summary>
    private void OpenRoamerAfterBattle()
    {
        if (openRoamerMet < 0) return;
        int slot = openRoamerMet;
        openRoamerMet = -1;
        if (flow.Encounters.Roamers[slot].Active) flow.Story.Set(OpenRoamers.GoneFlag(slot));
    }

    /// <summary>
    /// A roamer of the open map that noticed the player in the frame's ticks, the first time each is seen (the chapters'
    /// V2): its moment's script, a cry and a word through a monster's throat, as it turns to run. True when one began.
    /// </summary>
    private bool HearARoamerSeen(OpenWildPokemon wild)
    {
        if (wild.RoamerSlot < 0 || ScriptRunning || flow.Story.Has(OpenRoamers.SeenFlag(wild.RoamerSlot))) return false;
        flow.Story.Set(OpenRoamers.SeenFlag(wild.RoamerSlot));
        return StartScript(RoamerSeenScripts[OpenRoamers.IndexOf(wild.RoamerSlot)], file: RoamerScripts);
    }

    /// <summary>
    /// The words through a monster's throat waiting for a battle about to be made (plan 46 · CP25b, the chapters' V3 and
    /// V4), by the story's flags: one of the professors' met in the wild says its word the first time its HP falls into
    /// the red, and one the player has sends its word the first time it is sent out. Null when there is none.
    /// </summary>
    private List<BeastWord>? BeastWordsFor(BattleSetup setup)
    {
        List<BeastWord>? words = null;
        foreach (var foe in setup.WildPokemon)
            if (BeastLine(foe.Species.Name, inTheRed: true) is { } line && Roamers.SlotOf(foe.Species.Name, OpenRoamers.Region) is int slot
                && !flow.Story.Has(OpenRoamers.RedFlag(slot)))
                (words ??= new()).Add(new BeastWord(foe.Species.Name, true, line));
        foreach (var mine in setup.PlayerParty.Members)
            if (!mine.IsEgg && BeastLine(mine.Species.Name, inTheRed: false) is { } line && !flow.Story.Has(OpenRoamers.SentFlag(mine.Species.Name))
                && (words == null || !words.Exists(w => !w.InTheRed && w.Species == mine.Species.Name)))
                (words ??= new()).Add(new BeastWord(mine.Species.Name, false, line));
        return words;
    }

    /// <summary>The word of one of the professors' (plan 46 · CP25b), or null for any other species.</summary>
    public static string? BeastLine(string species, bool inTheRed)
    {
        // Carpathia's two roamers are the professors' (the slots name them), and no other species has a word
        if (Roamers.SlotOf(species, OpenRoamers.Region) is not int slot) return null;
        string when = inTheRed ? "red" : "sent";
        return Text.Of($"battle.beast.{when}.{slot}");
    }

    /// <summary>The words said in a battle are said for good (plan 46 · CP25b): each moment comes once.</summary>
    private void BeastWordsAfterBattle(BattleEngine? battle)
    {
        if (battle == null) return;
        foreach (var word in battle.BeastWordsSaid)
        {
            if (!word.InTheRed) flow.Story.Set(OpenRoamers.SentFlag(word.Species));
            else if (Roamers.SlotOf(word.Species, OpenRoamers.Region) is int slot) flow.Story.Set(OpenRoamers.RedFlag(slot));
        }
    }

    internal sealed partial class Driver
    {
        /// <summary>The slot of the open map's roamer whose battle is under way, or -1.</summary>
        public int OpenRoamerMet => game.openRoamerMet;
    }
}
