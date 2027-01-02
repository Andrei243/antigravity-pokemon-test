using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Models;

/// <summary>The Pokégear's cards (HeartGold's <c>include/constants/pokegear_card.h</c>, the clock being on every card).</summary>
public enum PokegearCard { Phone, Map, Radio }

/// <summary>
/// What the radio plays over the field (HeartGold's <c>enum RadioMusicPlayingSeq</c>, <c>GetRadioMusicPlayingSeq</c>):
/// the songs whose playing changes the wild Pokémon.
/// </summary>
public enum RadioSong { None, March, Lullaby, HoennSound, SinnohSound, Unown, PokeFlute }

/// <summary>The radio's stations, in HeartGold's order (<c>include/constants/radio_station.h</c>).</summary>
public enum RadioStation
{
    PokemonMusic, PokemonTalk, SearchParty, RadioDrama, BuenasPassword, TrainerProfiles, ThatTownThesePeople,
    PokeFlute, Unown, TeamRocket, MahoganySignal, Commercials,

    /// <summary>The lucky number draw (plan 42 · PS3): this week's number read out, slot 9 of Johto's dial (a spot of ours).</summary>
    LuckyNumber
}

/// <summary>What the radio picks up where the player is (<c>Radio_GetAvailableChannels</c>, the part Johto has so far).</summary>
public enum RadioSignal { Johto, NoSignal, Alph, Rocket, Mahogany, Kanto }

/// <summary>
/// One contact of the phone book (plan 20 · J3; HeartGold's <c>files/tel/pmtel_book.json</c>, which the importer writes
/// into <c>Data/world/johto/phone.json</c> as numbers): who they are, the trainer they are, where they are met, their
/// gift, and the day and hour they ask for a rematch on. No line of a call is in it: those are ours, in
/// <c>Data/scripts/phone.txt</c>.
/// </summary>
public sealed class PhoneContact
{
    /// <summary>The contact's constant without <c>PHONE_CONTACT_</c>, lower case (<c>mother</c>, <c>joey</c>).</summary>
    public string Id { get; set; } = "";

    /// <summary>The original's kind of caller: 0 a trainer, 1 Mom, 2 Elm, 11 the friend, 12 a Gym Leader…</summary>
    public int Type { get; set; }
    public string Class { get; set; } = "";
    public string? Trainer { get; set; }
    public string Area { get; set; } = "";
    public string? Gift { get; set; }
    public string? RematchDay { get; set; }
    public string? RematchTime { get; set; }

    /// <summary>
    /// The look the travel phone shows on a call (plan 43 · LF6; <c>characters.json</c>'s name, taken in the region's
    /// kit): its face, rendered as the bands' busts are. Null for a contact with none (the Pokégear's and the PokéNav's
    /// show no face).
    /// </summary>
    public string? Look { get; set; }

    /// <summary>The script of <c>phone.txt</c> a call to or from them plays: their id with its first letter up (<c>Joey</c>).</summary>
    public string Script => Id.Length == 0 ? "" : string.Concat(Id.Split('_').Select(p => p.Length == 0 ? p : char.ToUpperInvariant(p[0]) + p[1..]));

    /// <summary>
    /// The name the phone lists them by: a trainer's class and name (Youngster Joey), everyone else's of the string
    /// table (<c>pokegear.people.mother</c>: Mom).
    /// </summary>
    public string Name
    {
        get
        {
            if (Trainer is { } t && TrainerDatabase.Get(t) is { } record)
                return Text.Of("battle.fullTitle", ("class", Models.Trainer.ClassName(record.Class)), ("name", record.Name));
            // (the table's key is the id in camel case: prof_elm is profElm)
            string person = char.ToLowerInvariant(Script[0]) + Script[1..];
            // (Hoenn's rival is whichever hero the player isn't: the table says {rival})
            return PlayerIdentity.Fill(Text.Of($"pokegear.people.{person}"));
        }
    }

    /// <summary>The region whose book the contact is in (<c>johto</c>, <c>hoenn</c>), set as the book is read.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public string Region { get; set; } = "johto";

    /// <summary>The kinds that ring on their own (<c>ov02_02251FDC</c>): trainers, Gym Leaders, the friend, Buena and the juggler.</summary>
    public bool RingsOnItsOwn => Type is 0 or 10 or 11 or 12 or 14;
}

/// <summary>
/// The phone books: Johto's, read once from <c>Data/world/johto/phone.json</c>, and the PokéNav's Match Call of Hoenn
/// (plan 21 · H2, part b), from <c>Data/world/hoenn/phone.json</c>, written by hand. An id is never in both, and
/// <c>addcontact</c> registers a number of either.
/// </summary>
public static class PhoneBook
{
    private static List<PhoneContact> Read(string region)
    {
        string path = Path.Combine(World.Folder, region, "phone.json");
        var book = File.Exists(GameDataFiles.PathOf(path)) ? GameDataFiles.Load<List<PhoneContact>>(path) : new List<PhoneContact>();
        foreach (var contact in book) contact.Region = region;
        return book;
    }

    private static readonly Lazy<List<PhoneContact>> all = new(() => Read("johto"));
    private static readonly Lazy<List<PhoneContact>> hoenn = new(() => Read("hoenn"));

    /// <summary>Every contact of the Pokégear, in the book's order (the order the Pokégear lists them in).</summary>
    public static IReadOnlyList<PhoneContact> All => all.Value;

    /// <summary>Every contact of the PokéNav's Match Call, in the book's order.</summary>
    public static IReadOnlyList<PhoneContact> Hoenn => hoenn.Value;

    public static PhoneContact? Get(string id) =>
        Books().SelectMany(b => b).FirstOrDefault(c => string.Equals(c.Id, id, StringComparison.OrdinalIgnoreCase));

    /// <summary>The contact who is a trainer, by the trainer's id; null for none.</summary>
    public static PhoneContact? ByTrainer(string trainer) =>
        Books().SelectMany(b => b).FirstOrDefault(c => string.Equals(c.Trainer, trainer, StringComparison.OrdinalIgnoreCase));

    // The travel phone's books by region (plan 43 · LF6), read once each
    private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, List<PhoneContact>> books = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>
    /// A region's book (plan 43 · LF6): Johto's Pokégear's, Hoenn's Match Call's, or the travel phone's of a region
    /// whose file says the phone works there (<c>Data/world/&lt;folder&gt;/phone.json</c>, written by hand; its ids carry
    /// the region's name, so an id is in one book only). Empty for a region with none.
    /// </summary>
    public static IReadOnlyList<PhoneContact> Of(string region)
    {
        if (string.Equals(region, RegionDatabase.Johto, StringComparison.OrdinalIgnoreCase)) return All;
        if (string.Equals(region, RegionDatabase.Hoenn, StringComparison.OrdinalIgnoreCase)) return Hoenn;
        if (RegionDatabase.Get(region) is not { File.Phone: true } r) return Array.Empty<PhoneContact>();
        return books.GetOrAdd(r.Id, _ => Read(r.Folder));
    }

    /// <summary>Every contact of every book: Johto's, Hoenn's, then the travel phone's in the regions' order.</summary>
    public static IEnumerable<PhoneContact> Every => Books().SelectMany(b => b);

    // Every book: Johto's and Hoenn's, then the travel phone's
    private static IEnumerable<IReadOnlyList<PhoneContact>> Books()
    {
        yield return All;
        yield return Hoenn;
        foreach (var r in RegionDatabase.All)
            if (r.File?.Phone == true) yield return Of(r.Id);
    }
}

/// <summary>
/// The Pokégear (plan 20 · J3): the cards it holds, the numbers registered in its phone, the call a contact has
/// waiting and the radio's songs. What it remembers is the story's own flags and variables (the cards by HeartGold's
/// names, <c>FLAG_GOT_POKEGEAR</c>, <c>FLAG_GOT_MAP_CARD</c>, <c>FLAG_GOT_RADIO_CARD</c>; a number by a flag of ours,
/// <c>FLAG_PHONE_CONTACT_JOEY</c>), so a save keeps it with no field of its own, as Amity Square's walk is kept. It is
/// Johto's alone: in any other region it is nothing. No drawing or input.
/// </summary>
public static class Pokegear
{
    public const string Flag = "FLAG_GOT_POKEGEAR", MapCardFlag = "FLAG_GOT_MAP_CARD", RadioCardFlag = "FLAG_GOT_RADIO_CARD";

    /// <summary>
    /// What a call is, which the engine sets before a contact's script plays (a variable of ours): 0 the player rang
    /// them, 1 they rang to talk, 2 they rang to ask for a rematch, 3 a rematch they asked for is still waiting.
    /// </summary>
    public const string CallVar = "VAR_PHONE_CALL";
    public const int CallMade = 0, CallTalk = 1, CallRematch = 2, CallWaiting = 3;

    /// <summary>The script of <c>phone.txt</c> a contact with none of their own plays.</summary>
    public const string NobodysCall = "Nobody";

    /// <summary>The variables of the Pokégear that the game itself keeps: a script may ask them and sets none.</summary>
    public static readonly IReadOnlyList<string> KeptByTheGame = new[] { CallVar };

    /// <summary>Whether the Pokégear does anything here: it is Johto's, and the player has been given it.</summary>
    public static bool Has(StoryState story, string region) =>
        string.Equals(region, RegionDatabase.Johto, StringComparison.OrdinalIgnoreCase) && story.Has(Flag);

    /// <summary>The cards it holds, in its own order: the phone always, the map and the radio once given.</summary>
    public static IReadOnlyList<PokegearCard> Cards(StoryState story)
    {
        var cards = new List<PokegearCard> { PokegearCard.Phone };
        if (story.Has(MapCardFlag)) cards.Add(PokegearCard.Map);
        if (story.Has(RadioCardFlag)) cards.Add(PokegearCard.Radio);
        return cards;
    }

    /// <summary>The flag a contact's number is kept by.</summary>
    public static string ContactFlag(string id) => "FLAG_PHONE_CONTACT_" + id.ToUpperInvariant();

    /// <summary>The numbers registered, in the book's order.</summary>
    public static IReadOnlyList<PhoneContact> Contacts(StoryState story) => PhoneBook.All.Where(c => story.Has(ContactFlag(c.Id))).ToList();

    /// <summary>Registers a number (<c>addcontact</c>). False for one the book doesn't have or already registered.</summary>
    public static bool Register(StoryState story, string id)
    {
        if (PhoneBook.Get(id) is not { } contact || story.Has(ContactFlag(contact.Id))) return false;
        story.Set(ContactFlag(contact.Id));
        return true;
    }

    /// <summary>
    /// What the radio adds to a step's share of attempts that get through (HeartGold's <c>FieldSystem_EncounterRateRoll</c>:
    /// the March adds 25, the Lullaby takes 25 away).
    /// </summary>
    public static int RadioRateBonus(RadioSong song) => song switch
    {
        RadioSong.March => 25,
        RadioSong.Lullaby => -25,
        _ => 0
    };
}

/// <summary>
/// A trainer's rematch over the phone (plan 20 · J3; plan 06 · R12's rule of which team comes next,
/// <see cref="VsSeeker.RematchTeam"/>, which this is Johto's door to as the Vs. Seeker is Sinnoh's). A trainer whose
/// number is registered and who has been beaten asks for a rematch when they ring, or are rung, on their day of the
/// week at their time of day; they then wait on their map, spinning as the Vs. Seeker's do, until fought. Which team
/// they bring is the first of their row not yet beaten, held back to the levels the Johto Badges have unlocked
/// (<see cref="Unlocked"/>). No drawing or input.
/// </summary>
public static class PhoneRematch
{
    /// <summary>The flag a rematch asked for is kept waiting by (ours).</summary>
    public static string WaitingFlag(string contactId) => "FLAG_PHONE_REMATCH_" + contactId.ToUpperInvariant();

    /// <summary>
    /// The Badges of Johto each level of a row asks for: HeartGold moves each caller's team on by flags of its own
    /// story in their own scripts; ours by the Badges, about where those flags fall (a ruling).
    /// </summary>
    public static readonly int[] BadgesForLevel = { 2, 4, 6, 8 };

    /// <summary>Whether a level of a Johto trainer's row (1 to 5) is open: the first four by the Badges, the fifth after Johto's Hall of Fame.</summary>
    public static bool Unlocked(int level, StoryState story) => level switch
    {
        >= 1 and <= 4 => story.BadgeCount(RegionDatabase.Johto) >= BadgesForLevel[level - 1],
        5 => story.Has(RegionDatabase.Get(RegionDatabase.Johto)!.StoryCompleteFlag),
        _ => false
    };

    /// <summary>
    /// The Badges of Hoenn each level of a route trainer's row asks for (plan 21 · H12, part i; ours: Emerald's own rule
    /// is in its <c>match_call.c</c>, which the pinned cache doesn't hold): the second team from five Badges, then a team
    /// a Badge, the fifth with all eight. Emerald's rows are four teams after the first; a fifth level, should a row ever
    /// have one, is the Hall of Fame's.
    /// </summary>
    public static readonly int[] HoennBadgesForLevel = { 5, 6, 7, 8 };

    /// <summary>Whether a level of a Hoenn route trainer's row (1 to 5) is open.</summary>
    public static bool UnlockedInHoenn(int level, StoryState story) => level switch
    {
        >= 1 and <= 4 => story.BadgeCount(RegionDatabase.Hoenn) >= HoennBadgesForLevel[level - 1],
        5 => story.Has(RegionDatabase.Get(RegionDatabase.Hoenn)!.StoryCompleteFlag),
        _ => false
    };

    /// <summary>
    /// A trainer of Hoenn's routes in Match Call (plan 21 · H12, part i), told from the Gym Leaders, the Elite Four and
    /// Wally by their teams: Emerald numbers a route trainer's first team <c>_1</c> and calls them a plain trainer.
    /// </summary>
    public static bool IsHoennRouteTrainer(PhoneContact contact) =>
        string.Equals(contact.Region, RegionDatabase.Hoenn, StringComparison.OrdinalIgnoreCase) && contact.Type == 0
        && contact.Trainer is { } trainer && trainer.EndsWith("_1", StringComparison.Ordinal);

    /// <summary>The wild encounters' time of day (HeartGold's morning, day and night) a moment falls in.</summary>
    public static string TimeOf(TimeOfDay time) => time switch
    {
        TimeOfDay.Morning => "Morning",
        TimeOfDay.Day or TimeOfDay.Twilight => "Day",
        _ => "Night"
    };

    /// <summary>Whether it is the contact's day of the week and time of day.</summary>
    public static bool OnItsHour(PhoneContact contact, DateTime day, TimeOfDay time) =>
        contact.RematchDay is { } d && contact.RematchTime is { } t
        && string.Equals(day.DayOfWeek.ToString(), d, StringComparison.OrdinalIgnoreCase) && string.Equals(TimeOf(time), t, StringComparison.OrdinalIgnoreCase);

    /// <summary>
    /// Whether a call now with the contact asks for a rematch: a trainer with a row of teams, registered, beaten, and
    /// on their hour, not waiting for one already.
    /// </summary>
    public static bool Wants(PhoneContact contact, StoryState story, DateTime day, TimeOfDay time) =>
        contact.Trainer is { } trainer && TrainerDatabase.Get(trainer) is { Rematches.Count: > 0 }
        && story.Has(Pokegear.ContactFlag(contact.Id)) && story.HasDefeated(trainer)
        && RowOpen(contact, story)
        && !story.Has(WaitingFlag(contact.Id)) && OnItsHour(contact, day, time);

    /// <summary>
    /// Whether a contact's own row of rematches is open, by the book the contact is in (plan 43 · LF6: a contact's own row
    /// rather than a branch per device): Johto's Pokégear always (its levels are <see cref="Unlocked"/>'s); Hoenn's Gym
    /// Leaders, Elite Four and Wally only for a Champion of Hoenn and its route trainers once the first of their rows is
    /// open (plan 21 · H12, part i); a travel phone's contact once the region's Hall of Fame is entered, where plan 41's
    /// leaders of the later regions ask again.
    /// </summary>
    public static bool RowOpen(PhoneContact contact, StoryState story)
    {
        if (string.Equals(contact.Region, "johto", StringComparison.OrdinalIgnoreCase)) return true;
        if (string.Equals(contact.Region, "hoenn", StringComparison.OrdinalIgnoreCase))
            return IsHoennRouteTrainer(contact) ? UnlockedInHoenn(1, story) : story.Has(RegionDatabase.Get(RegionDatabase.Hoenn)!.StoryCompleteFlag);
        var region = RegionDatabase.All.FirstOrDefault(r => string.Equals(r.Folder, contact.Region, StringComparison.OrdinalIgnoreCase));
        return region?.StoryCompleteFlag is { Length: > 0 } flag && story.Has(flag);
    }

    /// <summary>The trainers of every book waiting for a rematch now.</summary>
    public static IEnumerable<string> Waiting(StoryState story) =>
        PhoneBook.Every.Where(c => c.Trainer != null && story.Has(WaitingFlag(c.Id))).Select(c => c.Trainer!);

    /// <summary>
    /// What a call is (<see cref="Pokegear.CallVar"/>), decided as it begins: a rematch already waiting, one asked for
    /// now (which from then on waits), or a talk, made by the player or by the contact.
    /// </summary>
    public static int Call(PhoneContact contact, StoryState story, DateTime day, TimeOfDay time, bool incoming)
    {
        if (story.Has(WaitingFlag(contact.Id))) return Pokegear.CallWaiting;
        if (Wants(contact, story, day, time))
        {
            story.Set(WaitingFlag(contact.Id));
            return Pokegear.CallRematch;
        }
        return incoming ? Pokegear.CallTalk : Pokegear.CallMade;
    }

    /// <summary>Whoever of these people a call asked to wait for a rematch spins where they stand until fought, as the Vs. Seeker's do.</summary>
    public static void KeepWaiting(IEnumerable<NPC> people, StoryState story)
    {
        var waiting = Waiting(story).ToHashSet(StringComparer.OrdinalIgnoreCase);
        if (waiting.Count == 0) return;
        foreach (var npc in people)
            if (npc.IsTrainer && npc.TrainerData != null && waiting.Contains(npc.TrainerData.Id)) npc.ReadyForRematch = true;
    }

    /// <summary>A rematch has been fought: the trainer waits no longer.</summary>
    public static void Fought(StoryState story, string trainer)
    {
        if (PhoneBook.ByTrainer(trainer) is { } contact) story.Unset(WaitingFlag(contact.Id));
    }
}

/// <summary>
/// When a contact rings on their own (HeartGold's <c>GearPhoneRingManager</c>, <c>ov02_02251F20</c>): once ten minutes
/// have passed since the last ring, the next step asks once, and one time in two (51 in a hundred) a contact rings: one
/// of the registered numbers that ring on their own, not met where the player is, drawn evenly. A miss, or nobody to
/// ring, waits another ten minutes. The minutes are the field's own; no drawing or input.
/// </summary>
public sealed class PhoneRinger
{
    public const float WaitSeconds = 600f;
    public const int Chance = 50;

    /// <summary>The field's seconds since the last ring or the last try.</summary>
    public float Waited { get; private set; }

    public void Advance(float seconds) => Waited += Math.Max(0f, seconds);

    public void Reset() => Waited = 0f;

    /// <summary>On a step: the contact who rings now, or null.</summary>
    public PhoneContact? TryRing(StoryState story, string? areaHere, Random rng) => TryRing(Pokegear.Contacts(story), areaHere, rng);

    /// <summary>On a step: the contact of these numbers who rings now (the travel phone's, plan 43 · LF6), or null.</summary>
    public PhoneContact? TryRing(IReadOnlyList<PhoneContact> contacts, string? areaHere, Random rng)
    {
        if (Waited < WaitSeconds) return null;
        Waited = 0f;
        // (MTRandom() % 100 > unk_var12: a miss)
        if (rng.Next(100) > Chance) return null;
        var callers = contacts.Where(c => c.RingsOnItsOwn && !string.Equals(c.Area, areaHere, StringComparison.OrdinalIgnoreCase)).ToList();
        return callers.Count == 0 ? null : callers[rng.Next(callers.Count)];
    }
}

/// <summary>
/// What the radio's stations say (plan 20 · J3): lines of our own in <c>Data/world/johto/radio.json</c>, by station,
/// drawn with the dice the game hands over. No drawing or input.
/// </summary>
public static class RadioShows
{
    private static readonly Lazy<Dictionary<string, List<string>>> lines = new(() =>
    {
        string path = Path.Combine(World.Folder, "johto", "radio.json");
        return File.Exists(GameDataFiles.PathOf(path))
            ? GameDataFiles.Load<Dictionary<string, List<string>>>(path)
            : new Dictionary<string, List<string>>();
    });

    /// <summary>A station's lines; none for one that says nothing.</summary>
    public static IReadOnlyList<string> Of(RadioStation station) =>
        lines.Value.TryGetValue(station.ToString(), out var list) ? list : (IReadOnlyList<string>)Array.Empty<string>();

    /// <summary>
    /// Professor Oak's bulletin of the day's swarm (plan 20 · J13, part c; <c>RadioShow_PokemonTalk_Init</c> reads the
    /// outbreak and tells it): the Pokémon and the place filled in, a line drawn from the English and said in the language's own words.
    /// </summary>
    public static string SwarmLine(Random rng, string species, string place)
    {
        if (!lines.Value.TryGetValue("PokemonTalkSwarm", out var all) || all.Count == 0) return "";
        return Text.OfData(all[rng.Next(all.Count)]).Replace("{swarm}", species).Replace("{swarmplace}", place);
    }

    /// <summary>
    /// Buena's show on the air (plan 20, Johto's leftovers): a line that says tonight's word (<see cref="BuenasPassword"/>),
    /// drawn from the English and said in the language's own words.
    /// </summary>
    public static string PasswordLine(Random rng, string word)
    {
        if (!lines.Value.TryGetValue("BuenasPasswordTonight", out var all) || all.Count == 0) return "";
        return Text.OfData(all[rng.Next(all.Count)]).Replace("{password}", word);
    }

    /// <summary>
    /// The lucky number draw on the air (plan 42 · PS3): one of the station's three lines (<see cref="Lottery.RadioLines"/>,
    /// <c>ui.json</c>'s <c>luckyDraw.radio.*</c>) for the week's ticket, drawn with the dice the game hands over.
    /// </summary>
    public static string LuckyLine(Random rng, int ticket)
    {
        var all = Lottery.RadioLines(ticket);
        return all[rng.Next(all.Count)];
    }

    /// <summary>Every line of every station, as its English is written: a language translates them in its <c>data.json</c> (plan 17 · N6f).</summary>
    public static IEnumerable<string> AllLines => lines.Value.Values.SelectMany(l => l).Where(l => l.Length > 0);

    /// <summary>
    /// A line of a station, drawn: <paramref name="species"/> and <paramref name="place"/> fill Professor Oak's talk (a
    /// Pokémon the player has seen and a place it lives in, or none, when his talk has nothing to say yet). The line is
    /// drawn from the English and said in the language's own words where its <c>data.json</c> has them
    /// (<see cref="Text.OfData"/>), so the dice draw the same line in every language.
    /// </summary>
    public static string Line(RadioStation station, Random rng, string? species, string? place)
    {
        var all = Of(station);
        if (all.Count == 0) return "";
        var usable = all.Where(l => !l.Contains("{species}", StringComparison.Ordinal) || species != null).ToList();
        if (usable.Count == 0) return "";
        string line = Text.OfData(usable[rng.Next(usable.Count)]);
        return line.Replace("{species}", species ?? "").Replace("{place}", place ?? "");
    }
}

/// <summary>
/// The radio's dial (HeartGold's <c>overlay_101_021F4F34.c</c>): a cursor moved over a round dial 52 units across its
/// middle, in the touch screen's own units, and the stations as spots on it. Within a spot's inner ring a station comes
/// in clearly; within its outer ring, through static. Which station a spot is depends on the hour
/// (<see cref="StationOf"/>) and on what is received where the player is. No drawing or input.
/// </summary>
public sealed class RadioDial
{
    /// <summary>The dial's middle and reach.</summary>
    public const int CenterX = 128, CenterY = 92, Reach = 52;

    /// <summary>How far one press of an arrow moves the cursor.</summary>
    public const int Step = 4;

    /// <summary>A station's spot on the dial: its middle, the ring it is clear within and the one it is heard within, and the slot it is.</summary>
    public readonly record struct Spot(int X, int Y, int Clear, int Heard, int Slot);

    /// <summary>The spots of each signal (<c>sTuningHitboxes_Johto</c>, <c>_Alph</c>).</summary>
    public static IReadOnlyList<Spot> SpotsOf(RadioSignal signal) => signal switch
    {
        // The fifth, the lucky number draw (plan 42 · PS3), is a spot of ours at the dial's upper left, clear of the others' rings
        RadioSignal.Johto => new[] { new Spot(112, 76, 4, 16, 0), new Spot(152, 76, 4, 20, 1), new Spot(96, 108, 4, 16, 2), new Spot(136, 116, 4, 20, 3), new Spot(80, 80, 4, 12, 9) },
        RadioSignal.Alph => new[] { new Spot(128, 92, 4, 16, 5) },
        // Team Rocket's broadcast and the hideout's signal are on every station Johto has (HeartGold's takeover and
        // Mahogany's "strange signal": each station gives way to them while they last)
        RadioSignal.Rocket => SpotsOf(RadioSignal.Johto).Select(s => s with { Slot = 6 }).ToArray(),
        RadioSignal.Mahogany => SpotsOf(RadioSignal.Johto).Select(s => s with { Slot = 7 }).ToArray(),
        // Kanto's stations, once the Expn Card is in the bag (plan 20, part q): the music and Professor Oak's talk where
        // Johto has them, the Kanto Radio Tower's "That Town, These People" (slot 8) and the Poké Flute (slot 4) where
        // Johto's lower two are; the spots are ours, HeartGold's sTuningHitboxes_Kanto not being read
        RadioSignal.Kanto => new[] { new Spot(112, 76, 4, 16, 0), new Spot(152, 76, 4, 20, 1), new Spot(96, 108, 4, 16, 8), new Spot(136, 116, 4, 20, 4) },
        _ => Array.Empty<Spot>()
    };

    /// <summary>The key item by which HeartGold's Kanto hears Kanto's stations (plan 20, part q).</summary>
    public const string ExpnCard = "Expn Card";

    public int X { get; private set; } = CenterX;
    public int Y { get; private set; } = CenterY;
    public RadioSignal Signal { get; set; }

    /// <summary>Moves the cursor, kept on the dial.</summary>
    public void Move(int dx, int dy)
    {
        int x = X + dx * Step, y = Y + dy * Step;
        if ((x - CenterX) * (x - CenterX) + (y - CenterY) * (y - CenterY) > Reach * Reach) return;
        X = x;
        Y = y;
    }

    public void Place(int x, int y)
    {
        X = x;
        Y = y;
    }

    /// <summary>The spot under the cursor, and whether it is clear; null where nothing is received.</summary>
    public (Spot Spot, bool Clear)? Tuned()
    {
        foreach (var spot in SpotsOf(Signal))
        {
            int d2 = (X - spot.X) * (X - spot.X) + (Y - spot.Y) * (Y - spot.Y);
            if (d2 <= spot.Heard * spot.Heard) return (spot, d2 <= spot.Clear * spot.Clear);
        }
        return null;
    }

    /// <summary>
    /// The station a slot is at an hour (<c>RadioShow_TranslateStationID</c>): the music, Professor Oak's talk, the
    /// trainers' profiles at even hours and the towns' people at odd, the search party, the serial drama and Buena's
    /// password by the hour's remainder by three, the Unown in the Ruins of Alph.
    /// </summary>
    public static RadioStation StationOf(int slot, int hour) => slot switch
    {
        0 => RadioStation.PokemonMusic,
        1 => RadioStation.PokemonTalk,
        2 => RadioStation.TrainerProfiles + hour % 2,
        3 => RadioStation.SearchParty + hour % 3,
        4 => RadioStation.PokeFlute,
        5 => RadioStation.Unown,
        6 => RadioStation.TeamRocket,
        7 => RadioStation.MahoganySignal,
        8 => RadioStation.ThatTownThesePeople,
        9 => RadioStation.LuckyNumber,
        _ => RadioStation.PokemonMusic
    };

    /// <summary>
    /// The song of the Pokémon Music channel on a day (<c>RadioShow_PokemonMusic_Setup</c>): the March on Sundays,
    /// Mondays and Fridays, the Lullaby on Tuesdays and Saturdays, and with the National Pokédex the Hoenn Sound on
    /// Wednesdays and the Sinnoh Sound on Thursdays (the March and the Lullaby without it). GB Sounds is decision 8's.
    /// </summary>
    public static RadioSong MusicOn(DayOfWeek day, bool nationalDex) => day switch
    {
        DayOfWeek.Tuesday or DayOfWeek.Saturday => RadioSong.Lullaby,
        DayOfWeek.Wednesday => nationalDex ? RadioSong.HoennSound : RadioSong.March,
        DayOfWeek.Thursday => nationalDex ? RadioSong.SinnohSound : RadioSong.Lullaby,
        _ => RadioSong.March
    };

    /// <summary>The song a station plays over the field, if any.</summary>
    public static RadioSong SongOf(RadioStation station, DayOfWeek day, bool nationalDex) => station switch
    {
        RadioStation.PokemonMusic => MusicOn(day, nationalDex),
        RadioStation.Unown => RadioSong.Unown,
        RadioStation.PokeFlute => RadioSong.PokeFlute,
        _ => RadioSong.None
    };

    /// <summary>What is received in an area (<c>MapHeader_CanReceiveRadioSignal</c>, <c>sAlphMaps</c>): nothing in a cave, the Unown in the Ruins of Alph's halls.</summary>
    public static RadioSignal SignalAt(string? areaKey, bool cave) =>
        areaKey is { } key && key.StartsWith("ruins_of_alph_", StringComparison.OrdinalIgnoreCase) && key.Contains("hall", StringComparison.OrdinalIgnoreCase) ? RadioSignal.Alph
        : cave ? RadioSignal.NoSignal : RadioSignal.Johto;

    /// <summary>
    /// What is received where the player is, the story told (Johto's leftovers): while Team Rocket hold the Radio Tower
    /// (<c>VAR_SCENE_ROCKET_TAKEOVER</c> from 2, Elm's call, to 4, before Archer is beaten) their broadcast is on every
    /// station anywhere a signal comes in; while the hideout under Mahogany's souvenir shop is still at work (Ariana not
    /// beaten, <c>FLAG_HIDE_MAHOGANY_SHOP_SHADY_SALESMAN</c> unset) the signal driving the lake's Magikarp drowns the
    /// stations out in Mahogany Town, on Route 43 and its gate and at the Lake of Rage, once the red Gyarados has been
    /// met (HeartGold's Mahogany signal). The Ruins of Alph's halls and caves keep what they receive.
    /// </summary>
    public static RadioSignal SignalAt(string? areaKey, bool cave, StoryState story) => SignalAt(areaKey, cave, story, kanto: false, expnCard: false);

    /// <summary>
    /// What is received where the player is, in Johto or in HeartGold's Kanto (plan 20, part q): an area whose header
    /// is Kanto's (<see cref="MapArea.InKanto"/>) takes Kanto's stations once the Expn Card is in the bag, and Johto's
    /// as before without it. Team Rocket's broadcast and Mahogany's signal are Johto's alone.
    /// </summary>
    public static RadioSignal SignalAt(string? areaKey, bool cave, StoryState story, bool kanto, bool expnCard)
    {
        var signal = SignalAt(areaKey, cave);
        if (signal != RadioSignal.Johto) return signal;
        if (kanto) return expnCard ? RadioSignal.Kanto : RadioSignal.Johto;
        int takeover = story.Var("VAR_SCENE_ROCKET_TAKEOVER");
        if (takeover >= 2 && takeover <= 4) return RadioSignal.Rocket;
        if (areaKey is { } key && IsMahogany(key) && story.Has("FLAG_HIDE_LAKE_OF_RAGE_RED_GYARADOS")
            && !story.Has("FLAG_HIDE_MAHOGANY_SHOP_SHADY_SALESMAN"))
            return RadioSignal.Mahogany;
        return signal;
    }

    /// <summary>The places the hideout's signal is heard in: Mahogany Town and its rooms, Route 43 and its gate, the Lake of Rage and its houses.</summary>
    public static bool IsMahogany(string areaKey) =>
        areaKey.StartsWith("mahogany", StringComparison.OrdinalIgnoreCase)
        || areaKey.StartsWith("route_43", StringComparison.OrdinalIgnoreCase)
        || areaKey.StartsWith("lake_of_rage", StringComparison.OrdinalIgnoreCase);

    /// <summary>The song's file under <c>Data/music/johto</c>.</summary>
    public static string? SongFile(RadioSong song) => song switch
    {
        RadioSong.March => "johto/radio_march",
        RadioSong.Lullaby => "johto/radio_lullaby",
        RadioSong.HoennSound => "johto/radio_hoenn_sound",
        // (HeartGold's Sinnoh Sound is Route 201's theme: ours is Route 201's own)
        RadioSong.SinnohSound => "sinnoh/route201",
        RadioSong.Unown => "johto/radio_unown",
        RadioSong.PokeFlute => "kanto/poke_flute",
        _ => null
    };
}

/// <summary>
/// HeartGold's calls that the story makes rather than a contact's day (plan 20, part q; the beats HeartGold's, the
/// conditions and the words ours): Professor Elm once the Egg his aide handed over has hatched, the Goldenrod bike
/// shop's owner a day after lending the Bicycle, and Bill each time another box of the PC has filled. Each asks for the
/// caller's number in the Pokégear and is noted as it rings (<see cref="Ring"/>), so it doesn't ring again; its words
/// are a script of <c>phone.txt</c>. No drawing or input.
/// </summary>
public static class StoryCalls
{
    /// <summary>The scripts of <c>phone.txt</c> the three calls play.</summary>
    public const string ElmEgg = "ProfElmEgg", BikeShop = "BikeShopLoan", BillBoxes = "BillBoxFull";

    /// <summary>Flags and the variable of ours the calls keep: Elm has rung, the bike was lent today, the shop has rung, the boxes Bill last rang about.</summary>
    public const string ElmEggFlag = "FLAG_JOHTO_ELM_EGG_CALL", BikeLentTodayFlag = "FLAG_DAILY_JOHTO_BIKE_LENT",
        BikeShopFlag = "FLAG_JOHTO_BIKE_SHOP_CALL", BillBoxesVar = "VAR_JOHTO_BILL_FULL_BOXES";

    /// <summary>The species the Mystery Egg hatches into, and what it grows into.</summary>
    private static readonly string[] EggLine = { "Togepi", "Togetic", "Togekiss" };

    /// <summary>How many of the PC's boxes are full.</summary>
    public static int FullBoxes(PcBoxes boxes) => boxes.Boxes.Count(b => b.Count >= PcBoxes.BoxSize);

    /// <summary>
    /// Whether Elm's aide has handed Johto's Egg over in Violet City: he comes with the Zephyr Badge and goes home once it is
    /// given. The flag alone was Five Island's old gentleman's too in saves from before he had one of his own (found 2027-01-02).
    /// </summary>
    private static bool AideGaveTheEgg(StoryState story) =>
        story.Has("FLAG_GOT_TOGEPI_EGG") && story.HasBadge(RegionDatabase.Johto, "Zephyr") && story.Has("FLAG_HIDE_VIOLET_POKECENTER_AIDE");

    /// <summary>The script of the call due now, or null: Elm first, then the shop, then Bill.</summary>
    public static string? Due(StoryState story, Party party, PcBoxes boxes)
    {
        if (story.Has(Pokegear.ContactFlag("prof_elm")) && AideGaveTheEgg(story) && !story.Has(ElmEggFlag)
            && party.Members.Any(p => !p.IsEgg && EggLine.Contains(p.Species.Name)))
            return ElmEgg;
        if (story.Has(Pokegear.ContactFlag("bike_shop")) && story.Has("FLAG_UNK_089") && !story.Has(BikeLentTodayFlag) && !story.Has(BikeShopFlag))
            return BikeShop;
        if (story.Has(Pokegear.ContactFlag("bill")) && FullBoxes(boxes) > story.Var(BillBoxesVar))
            return BillBoxes;
        return null;
    }

    /// <summary>The call due now (<see cref="Due"/>), noted as rung: its flag set, or the boxes Bill has rung about counted.</summary>
    public static string? Ring(StoryState story, Party party, PcBoxes boxes)
    {
        var script = Due(story, party, boxes);
        if (script == ElmEgg) story.Set(ElmEggFlag);
        else if (script == BikeShop) story.Set(BikeShopFlag);
        else if (script == BillBoxes) story.SetVar(BillBoxesVar, FullBoxes(boxes));
        return script;
    }
}

/// <summary>
/// Carpathia's two calls (plan 46 · CP25; the chapters' I-7): with three of Carpathia's badges, on the next step outdoors
/// after two of the first act's beats (the market, Făt-Frumos' tale, the stone faces, the pony road, the blank wall, the
/// casino's false dawn), Doina rings with a hunch about the tales and a minute later Ilie with one about the sun, on the
/// travel phone. One script plays both (<see cref="Script"/>, in <c>phone.txt</c>), and sets <see cref="Flag"/> itself so
/// it rings once. (The chapters close it for good once the ridge is done: the ridge is plan 46 · CP25b's, and its flag joins
/// here then.)
/// </summary>
public static class CarpathiaCalls
{
    public const string Script = "CarpathiaHunches", Flag = "FLAG_CARPATHIA_PROFESSORS_CALLED";

    /// <summary>How many of the first act's six beats the story has played.</summary>
    public static int BeatsPlayed(StoryState story) =>
        (story.Var("VAR_CARPATHIA_MARKET") >= 1 ? 1 : 0) + (story.Has("FLAG_TALE_FATFRUMOS") ? 1 : 0)
        + (story.Var("VAR_CARPATHIA_ZBURATOR") >= 1 ? 1 : 0) + (story.Has("FLAG_CARPATHIA_RIVAL_ROAD_2") ? 1 : 0)
        + (story.Has("FLAG_CARPATHIA_TEODOR_BEATEN") ? 1 : 0) + (story.Has("FLAG_CARPATHIA_FALSE_DAWN_DONE") ? 1 : 0);

    /// <summary>Whether the two calls are due now.</summary>
    public static bool Due(StoryState story) =>
        !story.Has(Flag) && story.BadgeCount(RegionDatabase.Carpathia) >= 3 && BeatsPlayed(story) >= 2;
}
