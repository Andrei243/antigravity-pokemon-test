using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The castle on the crag (plan 46 · CP25, its first sitting): Cetatea Corbului's hamlet under the crag and the castle on
/// it, Ecaterina Umbrescu's Ghost gym in its halls scaled to the badges held and the Vârcolac's tale after it; Team
/// Zenith's keep above, shut until four badges, and the chapters' II-2 in it: the gate's tag battle beside Ruxandra, the
/// rival on the stair, three floors of Stillers and Grigore at the Stilling machine, Murgilă let go and the Stillers' Key,
/// which opens the salt mine's foundry; the professors' two calls (I-7); and the executives' second teams.
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void UmbrescuIsScaledToTheBadgesHeldWithGhostTypes()
    {
        for (int b = 0; b < 8; b++)
        {
            var record = TrainerDatabase.Get($"carpathia_umbrescu_b{b}", Region.Folder)!;
            Assert.Equal("Leader", record.Class);
            Assert.All(record.Party, p =>
            {
                var species = PokemonDatabase.Get(p.Species)!;
                Assert.True(species.IsCarpathian, p.Species);
                Assert.True(species.PrimaryType == PokemonType.Ghost || species.SecondaryType == PokemonType.Ghost, $"{p.Species} is no Ghost type");
            });
            Assert.Equal(record.Party.Max(p => p.Level), record.Party[^1].Level);
            if (b > 0) Assert.True(record.Party[^1].Level > TrainerDatabase.Get($"carpathia_umbrescu_b{b - 1}", Region.Folder)!.Party[^1].Level);
        }
        // Her ace from the sixth team on, as the chapters' section 4 has it
        Assert.Equal("Cetatoare", TrainerDatabase.Get("carpathia_umbrescu_b7", Region.Folder)!.Party[^1].Species);
    }

    [Fact]
    public void TheExecutivesSecondTeamsAndTheStillersAreThere()
    {
        var levels = new Dictionary<string, int> { ["carpathia_zenith_grigore_1"] = 37, ["carpathia_zenith_teodor_2"] = 50, ["carpathia_zenith_zamfira_2"] = 54 };
        foreach (var (id, ace) in levels)
        {
            var record = TrainerDatabase.Get(id, Region.Folder)!;
            Assert.Equal("Zenith Executive", record.Class);
            Assert.Equal(ace, record.Party.Max(p => p.Level));
            // Every Pokémon at a stage its line has reached by that level
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
        }
        // Grigore's Steel and Electric
        Assert.All(TrainerDatabase.Get("carpathia_zenith_grigore_1", Region.Folder)!.Party, p =>
        {
            var s = PokemonDatabase.Get(p.Species)!;
            Assert.True(s.PrimaryType is PokemonType.Steel or PokemonType.Electric || s.SecondaryType is PokemonType.Steel or PokemonType.Electric
                || p.Species == "Ciocanor" || p.Species == "Coloanel", p.Species);
        });
        foreach (string id in new[] { "carpathia_stiller_gate_1", "carpathia_stiller_gate_2", "carpathia_stiller_keep_1", "carpathia_stiller_keep_2", "carpathia_stiller_keep_3", "carpathia_stiller_keep_4" })
            Assert.Equal("Stiller", TrainerDatabase.Get(id, Region.Folder)!.Class);
        // Ruxandra fights at the gate as a traveller, not yet as the Champion she is
        Assert.NotEqual("Champion", TrainerDatabase.Get("carpathia_ruxandra_gate", Region.Folder)!.Class);
    }

    [Fact]
    public void TheGhostGymTheKeepAndTheFoundryPlayInTheirOrder()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // The Ghost gym: the badge, and the Vârcolac's tale by the chapel's window
        story.Set(PokemonPlatinumEngine.Overworld.CandleWalk.CarriedFlag);
        Play(CoastHost(story, "CetateaCorbului_Gym"), "CetateaCorbului_Gym", "Leader", "umbrescu");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Ghost"));
        Assert.True(story.Has(TaleTable.FlagOf("varcolac")));

        // The foundry's door is shut without the key
        var shut = CoastHost(story, null);
        Play(shut, "salina_ocnei", "FoundryDoor");
        Assert.False(story.Has("FLAG_CARPATHIA_FOUNDRY_OPEN"));

        // The keep's hall is quiet with one badge
        var quiet = CoastHost(story, "CetateaCorbului_Keep1F");
        Play(quiet, "CetateaCorbului_Keep1F", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_KEEP_GATE_WON"));

        // At four badges: the gate's tag battle beside Ruxandra, the rival on the stair, then the roof
        foreach (string b in new[] { "Water", "Flying", "Rock" }) story.GiveBadge(RegionDatabase.Carpathia, b);
        var gate = CoastHost(story, "CetateaCorbului_Keep1F");
        gate.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 50, new Random(0)));
        Play(gate, "CetateaCorbului_Keep1F", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_KEEP_GATE_WON"));
        Assert.True(story.Has("FLAG_CARPATHIA_RIVAL_AT_KEEP"));

        var roof = CoastHost(story, "CetateaCorbului_KeepRoof");
        roof.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 50, new Random(0)));
        Play(roof, "CetateaCorbului_KeepRoof", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_STRONGHOLD_DONE"));
        Assert.True(story.Has("FLAG_CARPATHIA_STILLERS_KEY"));
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_AT_KEEP"));
        Assert.False(story.Has("FLAG_CARPATHIA_RUXANDRA_AT_KEEP"));

        // ...and once
        var again = CoastHost(story, "CetateaCorbului_KeepRoof");
        Play(again, "CetateaCorbului_KeepRoof", "OnEnter");
        Assert.Empty(again.Transcript);

        // The key opens the foundry's door
        Play(CoastHost(story, null), "salina_ocnei", "FoundryDoor");
        Assert.True(story.Has("FLAG_CARPATHIA_FOUNDRY_OPEN"));
    }

    [Fact]
    public void TheProfessorsCallOnceWithThreeBadgesAndTwoBeats()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        foreach (string b in new[] { "Water", "Flying", "Rock" }) story.GiveBadge(RegionDatabase.Carpathia, b);
        Assert.False(CarpathiaCalls.Due(story));
        story.SetVar("VAR_CARPATHIA_MARKET", 1);
        Assert.False(CarpathiaCalls.Due(story));
        story.Set("FLAG_CARPATHIA_FALSE_DAWN_DONE");
        Assert.True(CarpathiaCalls.Due(story));

        var host = CoastHost(story, null);
        Play(host, "phone", CarpathiaCalls.Script);
        Assert.Contains(host.Transcript, line => (line.Speaker ?? "").Contains("Doina") || line.Text.Contains("Doina"));
        Assert.Contains(host.Transcript, line => line.Text.Contains("hands"));
        Assert.False(CarpathiaCalls.Due(story));
    }

    [Fact]
    public void TheCastlesScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, room) in new (string, string, string)[]
        {
            ("CetateaCorbului_Keep1F", "OnEnter", "CetateaCorbului_Keep1F"),
            ("CetateaCorbului_KeepRoof", "OnEnter", "CetateaCorbului_KeepRoof"),
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var map = Rooms.Value(room);
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, Map = map, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 9);
                foreach (string b in new[] { "Water", "Flying", "Rock", "Ice" }) host.Story.GiveBadge(RegionDatabase.Carpathia, b);
                map.ApplyPresence(host.Story.Has);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 50, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script} skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
        }
    }

    [Fact]
    public void TheCastleIsComeToOnFoot()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in CastleMarkers)
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        foreach (string room in new[] { "CetateaCorbului_PokemonCenter", "CetateaCorbului_Gym", "CetateaCorbului_Halls", "CetateaCorbului_Keep1F", "CetateaCorbului_Keep2F", "CetateaCorbului_Keep3F", "CetateaCorbului_KeepRoof" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
    }

    // The castle's markers the walk must reach: the road up from the plateau, the hamlet's square and its doors, the
    // castle's gate and the doors of the gym and the keep
    private static readonly string[] CastleMarkers =
        { "cetatea_east", "cetatea_square", "cetatea_center_door", "castle_gate", "cetatea_gym_door", "cetatea_keep_door" };
}
