using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's caves (plan 46 · CP22, its first sitting): Route 6 out of Ochișoara's basin to Ocna Adâncă and on to
/// Brumari; Salina Ocnei, the salt mine under the salt hill with its lake in a cave; Peștera Ghețarului, the ice cave
/// at the doline's foot; Viorica Ghețaru's Ice gym scaled to the badges held and the Uriași's tale at the giant's bone;
/// the chapters' II-3 (Zamfira at the salt lake, at five badges).
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void GhetaruIsScaledToTheBadgesHeld()
    {
        int[] tops = { 15, 22, 29, 35, 41, 47, 52, 57 };
        for (int b = 0; b < 8; b++)
        {
            var record = TrainerDatabase.Get($"carpathia_ghetaru_b{b}", Region.Folder)!;
            Assert.Equal("Leader", record.Class);
            Assert.Equal(tops[b], record.Party.Max(p => p.Level));
            Assert.Equal(tops[b], record.Party[^1].Level);
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
        }
        foreach (string id in new[] { "carpathia_gym_trainer_ilinca", "carpathia_gym_trainer_toma", "carpathia_hiker_toma", "carpathia_breeder_maria", "carpathia_ranger_ioan", "carpathia_hiker_gelu", "carpathia_stiller_mine_1", "carpathia_stiller_mine_2", "carpathia_zenith_zamfira_1" })
            Assert.NotNull(TrainerDatabase.Get(id, Region.Folder));
    }

    [Fact]
    public void VioricaTheUriasiAndZamfiraPlayInTheirOrder()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // Without five badges the Stillers' man turns the player back and Zamfira waits
        var shut = CoastHost(story, null);
        Play(shut, "salina_ocnei", "ShutGallery");
        Assert.NotEmpty(shut.Transcript);
        Play(CoastHost(story, null), "salina_ocnei", "Zamfira");
        Assert.False(story.Has("FLAG_CARPATHIA_ZAMFIRA_BEATEN"));

        // The Ice gym: the badge, and Viorica gone down to the giant's bone to tell the Uriași's tale
        RunTheSledge(story);
        Play(CoastHost(story, "Brumari_Gym"), "Brumari_Gym", "Leader", "ghetaru");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Ice"));
        Assert.True(story.Has("FLAG_CARPATHIA_GHETARU_AT_BONE"));
        Play(CoastHost(story, null), "pestera_ghetarului", "UriasiTale");
        Assert.True(story.Has(TaleTable.FlagOf("uriasi")));
        Assert.False(story.Has("FLAG_CARPATHIA_GHETARU_AT_BONE"));

        // II-3 at five badges: the gallery lets the player by, Zamfira battles on the landing and goes
        foreach (string badge in new[] { "Water", "Flying", "Rock", "Grass" })
            story.GiveBadge(RegionDatabase.Carpathia, badge);
        var open = CoastHost(story, null);
        Play(open, "salina_ocnei", "ShutGallery");
        Assert.Empty(open.Transcript);
        var lake = CoastHost(story, null);
        lake.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 45, new Random(0)));
        Play(lake, "salina_ocnei", "Zamfira");
        Assert.True(story.Has("FLAG_CARPATHIA_ZAMFIRA_BEATEN"));
        // ...and once
        var again = CoastHost(story, null);
        Play(again, "salina_ocnei", "Zamfira");
        Assert.Empty(again.Transcript);
    }

    [Fact]
    public void TheCavesScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, set) in new (string, string, Action<StoryState>)[]
        {
            ("salina_ocnei", "Zamfira", s => { foreach (string b in new[] { "Water", "Flying", "Rock", "Ice", "Grass" }) s.GiveBadge(RegionDatabase.Carpathia, b); }),
            ("pestera_ghetarului", "UriasiTale", s => s.Set("FLAG_CARPATHIA_GHETARU_AT_BONE")),
            ("salina_ocnei", "Boatman", s => s.Set("FLAG_CARPATHIA_ZAMFIRA_BEATEN")),
            ("salina_ocnei", "Boatman", s => { s.Set("FLAG_CARPATHIA_ZAMFIRA_BEATEN"); s.Set(SaltMine.BoatWestFlag); }),
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 9);
                set(host.Story);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 45, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|"
                    + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script} skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
        }
    }

    [Fact]
    public void TheCavesAreComeToOnFoot()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route6_valley", "route6_rim", "ocna_square", "ocna_mine_lane", "mine_gallery", "mine_hall", "salt_lake_landing", "salt_lake_west_shore", "foundry", "route6_west", "brumari_square", "doline_rim", "doline_floor", "ice_cave_mouth", "ice_hall", "giants_bone", "ice_hall_north" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        foreach (string room in new[] { "OcnaAdanca_PokemonCenter", "Brumari_PokemonCenter", "Brumari_Gym" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
        // Vârful Ghețarului is never climbed (the salt hill, gentler, is a walk over the mine's roof)
        Assert.False(walk.Reaches(OpenPos.FromMetres(-960, 106, -352)));
        // The gallery's man and the lake's landing are triggers the walk can't go round
        Assert.Contains(map.Triggers, t => t.Name == "the_shut_gallery" && t.Script == "ShutGallery");
        Assert.Contains(map.Triggers, t => t.Name == "the_salt_lake_landing" && t.Script == "Zamfira");
    }
}
