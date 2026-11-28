using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The five travelling folk (plan 43 · LF9; the user's 34a): a singer, a storyteller, a swapper, a chatterer and a
/// word-collector, all of ours. In the cafés' order of <c>cafes.json</c>.
/// </summary>
public enum Folk { Singer, Storyteller, Swapper, Chatterer, Collector }

/// <summary>What the storyteller's tale is told from: the counters, the Badges, the Halls of Fame and the medals.</summary>
public sealed record TaleFacts
{
    public int Badges { get; init; }
    public int Champions { get; init; }
    public long Steps { get; init; }
    public long TrainersBeaten { get; init; }
    public long Caught { get; init; }
    public int Medals { get; init; }

    public static readonly TaleFacts None = new();
}

/// <summary>
/// The travelling folk's rules (plan 43 · LF9; style guide, "Characters", "The travelling folk"), GPU-free. They remember
/// only in the story's own variables and phrases, as the Lilycove Lady does, so a save needs no field of theirs. Each
/// week (by <see cref="GameClock.Today"/>) the five sit in five of the six cafés, one to a café, the sixth empty; which is
/// a stable hash of the week's number, never a draw, so a week is the same however often it is asked. The singer's tune
/// is a stable hash (FNV-1a) of the two words' keys; the storyteller's tale grows as the counters pass its marks; the
/// swapper offers three decorations of ours by the week; the word-collector teaches the Roadside Sayings six at a visit.
/// </summary>
public static class TravellingFolk
{
    /// <summary>Every one of the five, in the enum's order.</summary>
    public static IReadOnlyList<Folk> All => Enum.GetValues<Folk>();

    /// <summary>A folk's word in flags, text keys and songs: <c>singer</c>.</summary>
    public static string Tag(Folk folk) => folk switch
    {
        Folk.Singer => "singer",
        Folk.Storyteller => "storyteller",
        Folk.Swapper => "swapper",
        Folk.Chatterer => "chatterer",
        _ => "collector"
    };

    /// <summary>The flag that stands a folk in the café the player is in (set and cleared by <c>common.FolkSeat</c>).</summary>
    public static string HereFlag(Folk folk) => "FLAG_FOLK_" + Tag(folk).ToUpperInvariant() + "_HERE";

    /// <summary>The week's number of a date: the weeks since Monday the 3rd of January 2000, so a week runs Monday to Sunday.</summary>
    public static int Week(DateTime date) => (int)Math.Floor((date.Date - new DateTime(2000, 1, 3)).TotalDays / 7.0);

    /// <summary>Who sits in each of the six cafés in a week (null for the one left empty), in <c>cafes.json</c>'s order.</summary>
    public static IReadOnlyList<Folk?> Seating(int week)
    {
        int cafes = CafeDatabase.All.Count;
        var seats = new Folk?[cafes];
        if (cafes == 0) return seats;
        uint h = SplitMix.Hash(week, 0x43F9u);
        int empty = (int)(h % (uint)cafes);
        int turn = (int)(h / (uint)cafes % (uint)All.Count);
        int k = 0;
        for (int c = 0; c < cafes; c++)
        {
            if (c == empty || k >= All.Count) continue;
            seats[c] = All[(k + turn) % All.Count];
            k++;
        }
        return seats;
    }

    /// <summary>Who sits in a café in a week; null where nobody does, or for a café of no such id.</summary>
    public static Folk? At(string cafe, int week)
    {
        int at = CafeDatabase.All.ToList().FindIndex(c => string.Equals(c.Id, cafe, StringComparison.OrdinalIgnoreCase));
        return at < 0 ? null : Seating(week)[at];
    }

    // ------------------------------------------------------------------ the singer

    /// <summary>The five tunes (the user's 35a), each a song of <c>Data/music/common</c>.</summary>
    public static readonly IReadOnlyList<string> Tunes = new[]
    {
        "folk_morning_road", "folk_rain_on_canvas", "folk_long_fence", "folk_lamp_lane", "folk_last_ferry"
    };

    /// <summary>The phrase the singer sings, as a script's <c>phrase SONG</c> keeps it.</summary>
    public const string SongPhrase = "SONG";

    /// <summary>The tune two words are sung to: FNV-1a of their keys, the same in every language and on every run.</summary>
    public static int TuneOf(IReadOnlyList<string> words) => (int)(SplitMix.Fnv(string.Join("|", words)) % (uint)Tunes.Count);

    /// <summary>The song's track, as <c>music</c> names it.</summary>
    public static string TrackOf(int tune) => "common/" + Tunes[tune];

    // ------------------------------------------------------------------ the storyteller

    /// <summary>The tale's marks after its opening, in order: each a chapter that is told once its fact is passed.</summary>
    private static readonly Func<TaleFacts, bool>[] Marks =
    {
        f => f.Badges >= 1,
        f => f.Caught >= 10,
        f => f.TrainersBeaten >= 25,
        f => f.Steps >= 10000,
        f => f.Badges >= 8,
        f => f.Champions >= 1,
        f => f.Caught >= 100,
        f => f.Medals >= 10,
        f => f.Champions >= 3
    };

    /// <summary>How many marks there are past the opening.</summary>
    public static int Chapters => Marks.Length;

    /// <summary>The chapters of the tale that are told for these facts: their numbers from 1, the opening (0) always first.</summary>
    public static IReadOnlyList<int> TaleOf(TaleFacts facts)
    {
        var told = new List<int> { 0 };
        for (int i = 0; i < Marks.Length; i++)
            if (Marks[i](facts)) told.Add(i + 1);
        return told;
    }

    // ------------------------------------------------------------------ the swapper

    /// <summary>The decorations of ours the swapper carries (the user's 38a): one of three of these offered each week.</summary>
    public static readonly IReadOnlyList<string> SwapperGoods = new[]
    {
        "Tin Lantern", "Patchwork Rug", "Tinker's Clock", "Road Map Poster", "Wicker Basket", "Pressed Flowers", "Travel Trunk", "Folk Fiddle"
    };

    /// <summary>The three the swapper offers in a week, the same all week.</summary>
    public static IReadOnlyList<string> SwapOffers(int week)
    {
        var pool = SwapperGoods.ToList();
        var offers = new List<string>();
        for (uint n = 0; offers.Count < 3 && pool.Count > 0; n++)
        {
            int at = (int)(SplitMix.Hash(week, 0x5A9u + n) % (uint)pool.Count);
            offers.Add(pool[at]);
            pool.RemoveAt(at);
        }
        return offers;
    }

    /// <summary>The variable that holds the week (plus one) of the swapper's last trade: one trade a week.</summary>
    public const string SwapWeekVar = "VAR_FOLK_SWAP_WEEK";

    // ------------------------------------------------------------------ the chatterer

    /// <summary>The phrase the chatterer chatters with: the last the player gave anywhere (<see cref="Story.StoryState.LastPhrase"/>).</summary>
    public const string LastPhrase = Story.StoryState.LastPhrase;

    // ------------------------------------------------------------------ the word-collector

    /// <summary>The words the collector teaches at a visit.</summary>
    public const int WordsAVisit = 6;

    /// <summary>How many of the Roadside Sayings the collector has taught, and the day (plus one) of the last lesson.</summary>
    public const string TaughtVar = "VAR_FOLK_WORDS_TAUGHT", TaughtDayVar = "VAR_FOLK_WORDS_DAY";

    /// <summary>The Roadside Sayings taught so far, in the group's order.</summary>
    public static IReadOnlyList<string> Taught(int count) =>
        PhraseGroups.OwnWords(PhraseGroup.Roadside).Take(Math.Clamp(count, 0, PhraseGroups.OwnWords(PhraseGroup.Roadside).Count)).ToList();

    /// <summary>
    /// The lesson of a visit on a day: how many new words, none where today's lesson was given already or every word is
    /// taught. The variables are moved on by the caller.
    /// </summary>
    public static int Lesson(int taught, int lastDay, int day)
    {
        int all = PhraseGroups.OwnWords(PhraseGroup.Roadside).Count;
        if (lastDay == day + 1 || taught >= all) return 0;
        return Math.Min(WordsAVisit, all - taught);
    }
}
