using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The ridge's climax (plan 46 · CP25b, its first sitting): the chapters' Act III by VAR_CARPATHIA_RIDGE, from the rival at the
/// foot through Teodor, Zamfira, the crest's lost fight, the binding, Furtunaur caught, the dawn and the two labs.
/// </summary>
public partial class CarpathiaTests
{
    private static StoryState RidgeReady()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        foreach (string b in new[] { "Water", "Flying", "Rock", "Psychic", "Ghost", "Grass", "Ice" }) story.GiveBadge(RegionDatabase.Carpathia, b);
        story.Set("FLAG_CARPATHIA_STRONGHOLD_DONE");
        story.Set("FLAG_CARPATHIA_ZAMFIRA_BEATEN");
        return story;
    }

    [Fact]
    public void TheRivalsRidgeTeamsAreHisStrongestByTheStarter()
    {
        foreach (string id in new[] { "carpathia_rival_ridge_a", "carpathia_rival_ridge_b", "carpathia_rival_ridge_c" })
        {
            var record = TrainerDatabase.Get(id, Region.Folder)!;
            // (five, as the ridge's two executives field)
            Assert.Equal(5, record.Party.Count);
            Assert.Equal(56, record.Party[^1].Level);
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
        }
    }

    [Fact]
    public void TheRidgeWaitsForSevenBadgesTheStrongholdAndTheSaltMine()
    {
        var story = RidgeReady();
        story.Unset("FLAG_CARPATHIA_ZAMFIRA_BEATEN");
        Play(CoastHost(story, null), "coltul_vantului", "RivalAtTheFoot");
        Assert.Equal(0, story.Var("VAR_CARPATHIA_RIDGE"));
        story.Set("FLAG_CARPATHIA_ZAMFIRA_BEATEN");
        Play(CoastHost(story, null), "coltul_vantului", "RivalAtTheFoot");
        Assert.Equal(1, story.Var("VAR_CARPATHIA_RIDGE"));
        // The tunnel still turns the player back until Teodor and Zamfira are met
        Play(CoastHost(story, null), "iezerul_fulgerului", "StormOnTheCrest");
        Assert.Equal(1, story.Var("VAR_CARPATHIA_RIDGE"));
    }

    [Fact]
    public void TheRidgePlaysFromTheFootToTheLabs()
    {
        var story = RidgeReady();
        Play(CoastHost(story, null), "coltul_vantului", "RivalAtTheFoot");
        Play(CoastHost(story, null), "carpathia_route_5", "TeodorOnTheBend");
        Assert.Equal(2, story.Var("VAR_CARPATHIA_RIDGE"));
        Assert.True(story.Has("FLAG_CARPATHIA_ZAMFIRA_AT_TUNNEL"));
        Play(CoastHost(story, null), "iezerul_fulgerului", "StormOnTheCrest");
        Assert.Equal(3, story.Var("VAR_CARPATHIA_RIDGE"));
        Assert.True(story.Has("FLAG_CARPATHIA_RIDGE_HOLDERS"));

        // The crest: the lost fight is staged, and every way it ends goes on to the binding and the second fight
        var crest = CoastHost(story, "CreastaFurtunii");
        crest.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 56, new Random(0)));
        crest.Fight = _ => BattleOutcome.Lost;
        // (come in by the bore's door, as the open map's crest_door puts the player down)
        crest.PlayerTile = (7, 12);
        Play(crest, "CreastaFurtunii", "OnEnter");
        Assert.Equal(4, story.Var("VAR_CARPATHIA_RIDGE"));
        Assert.True(story.Has("FLAG_CARPATHIA_PROFESSORS_GONE"));
        Assert.Contains(crest.Log, l => l.StartsWith("wildbattle Furtunaur 260") && l.Contains("hidelevel"));
        Assert.Contains(crest.Log, l => l.StartsWith("wildbattle Furtunaur 56 nofleeing"));
        Assert.True(crest.Bag.GetQuantity(ItemDatabase.Get("Ultra Ball")!) >= 5);
        Assert.False(story.Has("FLAG_CARPATHIA_FURTUNAUR_DEALT"));

        // Spoken to again and caught
        var again = CoastHost(story, "CreastaFurtunii");
        again.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 56, new Random(0)));
        again.Fight = _ => BattleOutcome.Caught;
        Play(again, "CreastaFurtunii", "Furtunaur", "furtunaur");
        Assert.Equal(5, story.Var("VAR_CARPATHIA_RIDGE"));
        Assert.True(story.Has("FLAG_CARPATHIA_ROAMERS_OUT"));
        Assert.True(story.Has(TaleTable.FlagOf("solomonar")));
        Assert.Contains(again.Party.Members, p => p.Species.Name == "Furtunaur");

        // The dawn on the way back out, and the two labs
        Play(CoastHost(story, null), "iezerul_fulgerului", "StormOnTheCrest");
        Assert.Equal(6, story.Var("VAR_CARPATHIA_RIDGE"));
        Play(CoastHost(story, "Ochisoara_DoinasLab"), "Ochisoara_DoinasLab", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_SCARF_ON_DOOR"));
        Assert.Equal(6, story.Var("VAR_CARPATHIA_RIDGE"));
        Play(CoastHost(story, "PlaiulSoarelui_Observatory"), "PlaiulSoarelui_Observatory", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_SPECTACLES_ON_EYEPIECE"));
        Assert.Equal(7, story.Var("VAR_CARPATHIA_RIDGE"));
        Assert.Equal("carpathiaLeague", Objectives.Current(story, RegionDatabase.Carpathia)?.Name);
    }

    [Fact]
    public void TheRidgesActPlayedAndSkippedLeavesTheSame()
    {
        foreach (var (file, script, ridge) in new[] { ("coltul_vantului", "RivalAtTheFoot", 0), ("carpathia_route_5", "TeodorOnTheBend", 1), ("iezerul_fulgerului", "StormOnTheCrest", 2), ("iezerul_fulgerului", "StormOnTheCrest", 5), ("CreastaFurtunii", "TheRoamersLeave", 4) })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                bool room = file == "CreastaFurtunii";
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, Map = room ? Rooms.Value(file) : null, OpenMap = room ? null : Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 9);
                foreach (string b in new[] { "Water", "Flying", "Rock", "Psychic", "Ghost", "Grass", "Ice" }) host.Story.GiveBadge(RegionDatabase.Carpathia, b);
                host.Story.Set("FLAG_CARPATHIA_STRONGHOLD_DONE");
                host.Story.Set("FLAG_CARPATHIA_ZAMFIRA_BEATEN");
                host.Story.SetVar("VAR_CARPATHIA_RIDGE", ridge);
                if (room) { host.Story.Set("FLAG_CARPATHIA_BEASTS_ON_CREST"); host.Map!.ApplyPresence(host.Story.Has); }
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 56, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.True(host.Story.Var("VAR_CARPATHIA_RIDGE") > ridge, $"{file}.{script} at {ridge} moved nothing on");
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|"
                    + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script} skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
        }
    }}
