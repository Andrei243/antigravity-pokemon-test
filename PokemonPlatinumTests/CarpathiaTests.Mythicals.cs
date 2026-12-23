using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// After the Hall of Fame (plan 46 · CP27, its second sitting; the chapters' A-7 and section 9): the mythicals, each met
/// once at its own place and hour, battled at 66 to 68 and catchable, and back another day if beaten or run from. The
/// three brothers come in order (Murgilă at dusk on the keep's roof, Miezilă at midnight under the arch once Murgilă is
/// caught or beaten, Zorilă at dawn on the crest once both are), the Ielele dance on their meadow at night after the
/// rival's verse, Muma Pădurii comes to the carved gate after dark with the wall whole and the Grass Badge, the old horse
/// comes back to its stall at noon once Ilie's notes are read, and Măiastra sings on the sanctuary's stones at dusk after
/// the verse. The three Fates (its third sitting) are met alone in the same way, each at its own place and hour.
/// </summary>
public partial class CarpathiaTests
{
    /// <summary>One meeting: where, which script, who, at what level and hour, what it needs, and its flags.</summary>
    public sealed record Mythical(string File, string Script, string Species, int Level, TimeOfDay Hour, string[] Needs, bool Grid);

    public static readonly Mythical[] Mythicals =
    {
        new("CetateaCorbului_KeepRoof", "OnEnter", "Murgila", 66, TimeOfDay.Twilight, new[] { "FLAG_CARPATHIA_STRONGHOLD_DONE" }, true),
        new("voioasa", "Midnight", "Miezila", 67, TimeOfDay.LateNight, new[] { "FLAG_CARPATHIA_MURGILA_MET" }, false),
        new("CreastaFurtunii", "OnEnter", "Zorila", 68, TimeOfDay.Morning, new[] { "FLAG_CARPATHIA_MURGILA_MET", "FLAG_CARPATHIA_MIEZILA_MET" }, true),
        new("poiana_ielelor", "NightDance", "Ielele", 66, TimeOfDay.Night, new[] { "FLAG_CARPATHIA_RIVAL_VERSE_HEARD" }, false),
        new("codrul_batran", "ForestMother", "Mumapadura", 67, TimeOfDay.Night, new[] { "FLAG_CARPATHIA_WALL_WHOLE", "badge:grass" }, false),
        new("plaiul_soarelui", "EmptyStall", "Nazdravan", 68, TimeOfDay.Day, new[] { "FLAG_CARPATHIA_PROFESSORS_GONE", "FLAG_CARPATHIA_READ_ILIES_NOTES" }, false),
        new("piatra_steagului", "RivalVerse", "Maiastra", 68, TimeOfDay.Twilight, new[] { "FLAG_CARPATHIA_RIVAL_VERSE_HEARD" }, false),
        // The three Fates (CP27, its third sitting), each met alone and needing nothing but the Hall of Fame: the spinner at
        // the sezatoare in Floarea's house at night, the measurer in Doina's garden at midday, the cutter on the storm's
        // crest at dusk, where the binding was
        new("VatraNucului_FloareasHouse", "OnEnter", "Ursivia", 66, TimeOfDay.Night, Array.Empty<string>(), true),
        new("ochisoara", "Measurer", "Ursifira", 67, TimeOfDay.Day, Array.Empty<string>(), false),
        new("CreastaFurtunii", "OnEnter", "Ursimora", 68, TimeOfDay.Twilight, Array.Empty<string>(), true),
    };

    public static TheoryData<int> MythicalIndices()
    {
        var data = new TheoryData<int>();
        for (int i = 0; i < Mythicals.Length; i++) data.Add(i);
        return data;
    }

    private static HeadlessScriptHost MeetingHost(Mythical m, TimeOfDay hour, BattleOutcome outcome, bool needsMet, StoryState? story = null)
    {
        var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null, TimeOfDay = hour, Fight = _ => outcome };
        if (story == null)
        {
            StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
            host.Story.Set("CarpathiaHallOfFame");
            if (needsMet)
                foreach (string need in m.Needs)
                    if (need.StartsWith("badge:")) host.Story.GiveBadge(RegionDatabase.Carpathia, need[6..]);
                    else host.Story.Set(need);
        }
        else
        {
            foreach (var f in story.Snapshot().Flags) host.Story.Set(f);
            foreach (string badge in RegionDatabase.Get(RegionDatabase.Carpathia)!.BadgeNames)
                if (story.HasBadge(RegionDatabase.Carpathia, badge)) host.Story.GiveBadge(RegionDatabase.Carpathia, badge);
        }
        if (m.Grid) host.Map = GameDataFiles.Load<MapFile>(Path.Combine("maps", m.File + ".json")).ToMap();
        host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 70, new Random(0)));
        return host;
    }

    private static void Meet(HeadlessScriptHost host, Mythical m, bool hurry = false)
    {
        var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
        runner.Start(ScriptLibrary.Default.Find(m.Script, m.File)!, null);
        runner.RunToEnd();
        Assert.True(host.Problems.Count == 0, string.Join("; ", host.Problems));
    }

    private static bool Battled(HeadlessScriptHost host, Mythical m) => host.Log.Any(l => l.StartsWith($"wildbattle {m.Species} {m.Level}"));

    [Theory]
    [MemberData(nameof(MythicalIndices))]
    public void EachMythicalComesOnlyAtItsHourWithWhatItNeeds(int index)
    {
        var m = Mythicals[index];
        // At its hour with all it needs: the battle, at its level
        var met = MeetingHost(m, m.Hour, BattleOutcome.Won, needsMet: true);
        Meet(met, m);
        Assert.True(Battled(met, m), $"{m.Species} never came at its hour");

        // At another hour, nothing
        var hour = m.Hour == TimeOfDay.Day ? TimeOfDay.Night : TimeOfDay.Day;
        var early = MeetingHost(m, hour, BattleOutcome.Won, needsMet: true);
        Meet(early, m);
        Assert.False(Battled(early, m), $"{m.Species} came at {hour}");

        // Without what it needs, nothing (the keep's roof needs its stronghold's end only to reach the meeting at all)
        if (m.File != "CetateaCorbului_KeepRoof" && m.Needs.Length > 0)
        {
            var unready = MeetingHost(m, m.Hour, BattleOutcome.Won, needsMet: false);
            Meet(unready, m);
            Assert.False(Battled(unready, m), $"{m.Species} came before it was due");
        }

        // Before the Hall of Fame, nothing
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        foreach (string need in m.Needs) if (!need.StartsWith("badge:")) story.Set(need);
        var before = MeetingHost(m, m.Hour, BattleOutcome.Won, needsMet: false, story);
        if (m.Needs.Any(n => n.StartsWith("badge:"))) before.Story.GiveBadge(RegionDatabase.Carpathia, "grass");
        Meet(before, m);
        Assert.False(Battled(before, m), $"{m.Species} came before the Hall of Fame");
    }

    [Theory]
    [MemberData(nameof(MythicalIndices))]
    public void AMythicalIsNeverLeftStandingAndComesAgainADayLaterUntilCaught(int index)
    {
        var m = Mythicals[index];
        string upper = m.Species.ToUpperInvariant();
        foreach (var outcome in new[] { BattleOutcome.Caught, BattleOutcome.Won, BattleOutcome.Lost, BattleOutcome.Fled })
        {
            var host = MeetingHost(m, m.Hour, outcome, needsMet: true);
            Meet(host, m);
            Assert.False(host.Story.Has($"FLAG_CARPATHIA_{upper}_DOWN"), $"{m.Species} left standing after {outcome}");
            Assert.Equal(outcome == BattleOutcome.Caught, host.Story.Has($"FLAG_CARPATHIA_{upper}_CAUGHT"));
            Assert.Equal(outcome is BattleOutcome.Caught or BattleOutcome.Won, host.Story.Has($"FLAG_CARPATHIA_{upper}_MET"));
            Assert.False(host.Story.Has("FLAG_CARPATHIA_RUXANDRA_AT_DAWN"));

            // Not again the same day, whatever came of it
            var sameDay = MeetingHost(m, m.Hour, BattleOutcome.Won, needsMet: true, host.Story);
            Meet(sameDay, m);
            Assert.False(Battled(sameDay, m), $"{m.Species} came twice in a day after {outcome}");

            // The next day at its hour, unless caught
            host.Story.ClearDaily();
            var again = MeetingHost(m, m.Hour, BattleOutcome.Won, needsMet: true, host.Story);
            Meet(again, m);
            Assert.Equal(outcome != BattleOutcome.Caught, Battled(again, m));
        }
    }

    [Fact]
    public void TheBrothersComeInTheirOrder()
    {
        var murgila = Mythicals[0];
        var miezila = Mythicals[1];
        var zorila = Mythicals[2];
        // Murgilă run from: no Miezilă yet
        var fled = MeetingHost(murgila, murgila.Hour, BattleOutcome.Fled, needsMet: true);
        Meet(fled, murgila);
        var tooSoon = MeetingHost(miezila, miezila.Hour, BattleOutcome.Won, needsMet: false, fled.Story);
        Meet(tooSoon, miezila);
        Assert.False(Battled(tooSoon, miezila));

        // Murgilă beaten: Miezilă; Miezilă beaten: Zorilă
        var beaten = MeetingHost(murgila, murgila.Hour, BattleOutcome.Won, needsMet: true);
        Meet(beaten, murgila);
        var mid = MeetingHost(miezila, miezila.Hour, BattleOutcome.Caught, needsMet: false, beaten.Story);
        Meet(mid, miezila);
        Assert.True(Battled(mid, miezila));
        var dawn = MeetingHost(zorila, zorila.Hour, BattleOutcome.Won, needsMet: false, mid.Story);
        Meet(dawn, zorila);
        Assert.True(Battled(dawn, zorila));
        Assert.Contains(dawn.Transcript, t => t.Text.Contains("Ruxandra"));
    }

    [Fact]
    public void TheMythicalsMeetingsPlayedAndSkippedLeaveTheSame()
    {
        foreach (var m in Mythicals)
            foreach (var outcome in new[] { BattleOutcome.Caught, BattleOutcome.Won, BattleOutcome.Lost })
            {
                var ends = new List<string>();
                foreach (bool hurry in new[] { false, true })
                {
                    var host = MeetingHost(m, m.Hour, outcome, needsMet: true);
                    Meet(host, m, hurry);
                    Assert.NotEmpty(host.Story.ScenesSeen);
                    ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|"
                        + string.Join(",", host.OnMarker.OrderBy(p => p.Key).Select(p => p.Key + "=" + p.Value)));
                }
                Assert.True(ends[0] == ends[1], $"{m.Species} ({outcome}) skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
            }
    }

    [Fact]
    public void TheCutterIsNeverMetBesideTheLantern()
    {
        // The chapters' section 9: Ursimora stands where the binding was, never by the lantern left burning at the edge
        var crest = GameDataFiles.Load<MapFile>(Path.Combine("maps", "CreastaFurtunii.json")).ToMap();
        var lantern = crest.Props.Single(p => p.Type == PokemonPlatinumEngine.Overworld.PropType.LampPost);
        var cutter = crest.Everyone.Single(n => n.Name == "Ursimora");
        Assert.True(Math.Abs(cutter.GridX - lantern.X) + Math.Abs(cutter.GridY - lantern.Y) >= 5, "Ursimora stands beside the lantern");
        Assert.True(Math.Abs(cutter.GridX - 7) <= 1, "Ursimora stands off the middle of the crest, where the binding was");
    }
}
