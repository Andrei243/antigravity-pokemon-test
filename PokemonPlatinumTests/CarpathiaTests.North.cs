using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's wooden north (plan 46 · CP23, its first sitting): Route 7 out of Ochișoara's north gate through the
/// basin's rim onto the upland; Șindrilești with Toma Lemnaru's Grass gym scaled to the badges held; Codrul Bătrân and
/// Muma Pădurii's tale at the carved gate; Route 8 and Zugrava, the painted monastery, with the chapters' I-5 (Teodor's
/// blank wall, at two badges).
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void LemnaruIsScaledToTheBadgesHeld()
    {
        for (int b = 0; b < 8; b++)
        {
            var record = TrainerDatabase.Get($"carpathia_lemnaru_b{b}", Region.Folder)!;
            Assert.Equal("Leader", record.Class);
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
            Assert.Equal(record.Party.Max(p => p.Level), record.Party[^1].Level);
            if (b > 0) Assert.True(record.Party[^1].Level > TrainerDatabase.Get($"carpathia_lemnaru_b{b - 1}", Region.Folder)!.Party[^1].Level);
        }
        foreach (string id in new[] { "carpathia_gym_trainer_mihaela", "carpathia_gym_trainer_grigore", "carpathia_bug_catcher_luca", "carpathia_picnicker_irina", "carpathia_woodcutter_vlad", "carpathia_aroma_lady_elena", "carpathia_ranger_sorina", "carpathia_zenith_teodor_1" })
            Assert.NotNull(TrainerDatabase.Get(id, Region.Folder));
    }

    [Fact]
    public void LemnaruMumaPaduriiAndTeodorPlayInTheirOrder()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // Before two badges the monastery's courtyard is only a courtyard
        Play(CoastHost(story, null), "zugrava", "BlankWall");
        Assert.False(story.Has("FLAG_CARPATHIA_TEODOR_BEATEN"));

        // The Grass gym: the badge, and Toma gone out to the carved gate to tell Muma Pădurii's tale
        Play(CoastHost(story, "Sindrilesti_Gym"), "Sindrilesti_Gym", "Leader", "lemnaru");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Grass"));
        Assert.True(story.Has("FLAG_CARPATHIA_LEMNARU_AT_GATE"));
        Play(CoastHost(story, null), "codrul_batran", "MumaPaduriiTale");
        Assert.True(story.Has(TaleTable.FlagOf("mumapadurii")));
        Assert.False(story.Has("FLAG_CARPATHIA_LEMNARU_AT_GATE"));

        // I-5 at two badges: Teodor at the wall, a battle, and gone
        story.GiveBadge(RegionDatabase.Carpathia, "Water");
        var wall = CoastHost(story, null);
        wall.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 45, new Random(0)));
        Play(wall, "zugrava", "BlankWall");
        Assert.True(story.Has("FLAG_CARPATHIA_TEODOR_BEATEN"));
        Assert.False(story.Has("FLAG_CARPATHIA_TEODOR_AT_WALL"));
        // The sisters' thanks, and the wall as Teodor left it: neither lifted nor held by the roots any more
        Assert.Equal(1, wall.Crafting!.Pouch.Count("frescoFlake"));
        Assert.False(story.Has("FLAG_CARPATHIA_WALL_LIFTED"));
        Assert.False(story.Has("FLAG_CARPATHIA_WALL_ROOTS"));
        // The paint sparkles as it settles back, and stops with the scene (plan 46 · CP24, the looks' sitting)
        Assert.Contains("effect Sparkles at forest_scene hold", wall.Log);
        Assert.Empty(wall.HeldEffects);
        // ...and once
        var again = CoastHost(story, null);
        Play(again, "zugrava", "BlankWall");
        Assert.Empty(again.Transcript);
    }

    [Fact]
    public void TomaAsksTheCalusOnceBeforeHisBattle()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // A dance lost ends the talk: no battle, no badge, and it is asked again
        var lost = CoastHost(story, "Sindrilesti_Gym");
        lost.CalusStumbles = true;
        Play(lost, "Sindrilesti_Gym", "Leader", "lemnaru");
        Assert.Contains(lost.Log, l => l == "open Calus 0");
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Grass"));
        Assert.False(story.Has("FLAG_CARPATHIA_CALUS_DANCED"));

        // Danced: the battle and the badge
        var danced = CoastHost(story, "Sindrilesti_Gym");
        Play(danced, "Sindrilesti_Gym", "Leader", "lemnaru");
        Assert.Contains(danced.Log, l => l == "open Calus 1");
        Assert.True(story.Has("FLAG_CARPATHIA_CALUS_DANCED"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Grass"));
    }

    [Fact]
    public void TheNorthsScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, set) in new (string, string, Action<StoryState>)[]
        {
            ("zugrava", "BlankWall", s => { foreach (string b in new[] { "Water", "Flying" }) s.GiveBadge(RegionDatabase.Carpathia, b); }),
            ("codrul_batran", "MumaPaduriiTale", s => s.Set("FLAG_CARPATHIA_LEMNARU_AT_GATE")),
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
    public void TheWoodenNorthIsComeToOnFoot()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "ochisoara_north_gate", "route_7_rim", "route_7_meadow", "route_7_north", "sindrilesti_square", "sindrilesti_center_door", "sindrilesti_gym_door", "sindrilesti_church", "old_forest_path", "carved_gate", "route_8_west", "route_8_saddle", "route_8_east", "zugrava_gate", "zugrava_courtyard", "painted_wall" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        foreach (string room in new[] { "Sindrilesti_PokemonCenter", "Sindrilesti_Gym" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
        Assert.Contains(map.Triggers, t => t.Name == "the_blank_wall" && t.Script == "BlankWall");
    }
}
