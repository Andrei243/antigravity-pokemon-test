using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's ridge and its road (plan 46 · CP21, its first sitting): the pony as the region's mount, Route 4 up from
/// the plateau's meadows to Colțul Vântului on the high pass, Route 5 through the hollow to Iezerul Fulgerului under
/// the crest the storm shuts; Vasile Stâncu's Rock gym scaled to the badges held and Baba Dochia's tale at her rock;
/// the chapters' I-2 (Făt-Frumos' tale at Ilie's stall, at one badge) and I-4 (the rival on the pony road, at two).
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void ThePonyIsCarpathiasMountOnceLentAndOnlyThere()
    {
        var story = new StoryState();
        Assert.Equal(0, MountRules.MountIn(story, RegionDatabase.Carpathia));
        story.Set(MountRules.CarpathiaPonyFlag);
        Assert.Equal(MountRules.Hutulmare, MountRules.MountIn(story, RegionDatabase.Carpathia));
        // Paldea's variable is never read in Carpathia, and the pony is had nowhere else
        story.SetVar(MountRules.MountVariable, 1);
        Assert.Equal(MountRules.Hutulmare, MountRules.MountIn(story, RegionDatabase.Carpathia));
        Assert.Equal(1, MountRules.MountIn(story, "Paldea"));
        story.Unset(MountRules.CarpathiaPonyFlag);
        Assert.Equal(0, MountRules.MountIn(story, RegionDatabase.Carpathia));
        // The pony's one power is its dash
        Assert.Equal(MovementGrants.Dash, MountRules.Grants(story, MountRules.Hutulmare));
        Assert.Equal("Hutulmare", MountRules.SpeciesOf(MountRules.Hutulmare));
    }

    [Fact]
    public void StancuIsScaledToTheBadgesHeld()
    {
        int[] tops = { 15, 22, 29, 35, 41, 47, 52, 57 };
        for (int b = 0; b < 8; b++)
        {
            var record = TrainerDatabase.Get($"carpathia_stancu_b{b}", Region.Folder)!;
            Assert.Equal("Leader", record.Class);
            Assert.Equal(tops[b], record.Party.Max(p => p.Level));
            Assert.Equal(tops[b], record.Party[^1].Level);
            Assert.Equal(b >= 3 ? "Capraneagra" : "Caprita", record.Party[^1].Species);
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
        }
        foreach (string id in new[] { "carpathia_gym_trainer_petru", "carpathia_gym_trainer_sanda", "carpathia_shepherd_gheorghe", "carpathia_hiker_mihai", "carpathia_ranger_dan" })
            Assert.NotNull(TrainerDatabase.Get(id, Region.Folder));
        // The rival's three teams on the pony road tell the Sânziene's tale
        foreach (string id in new[] { "carpathia_rival_road_a", "carpathia_rival_road_b", "carpathia_rival_road_c" })
            Assert.Contains("sanziene", TrainerDatabase.Get(id, Region.Folder)!.Tales!);
    }

    [Fact]
    public void FatFrumosTheRivalStancuAndDochiaPlayInTheirOrder()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // No badge: Ilie stays in the observatory and the rival isn't on the road
        Play(CoastHost(story, "PlaiulSoarelui_Observatory"), "PlaiulSoarelui_Observatory", "Ilie", "ilie_observatory");
        Assert.False(story.Has("FLAG_CARPATHIA_ILIE_AT_STALL"));
        Play(CoastHost(story, null), "carpathia_route_4", "RivalOnTheRoad");
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_ROAD_2"));

        // The Rock gym first: the badge, and Vasile gone up to Baba Dochia's rock to tell her tale
        BringTheFlockHome(story);
        Play(CoastHost(story, "ColtulVantului_Gym"), "ColtulVantului_Gym", "Leader", "stancu");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Rock"));
        Assert.True(story.Has("FLAG_CARPATHIA_STANCU_AT_ROCK"));
        Play(CoastHost(story, null), "carpathia_route_5", "DochiaTale");
        Assert.True(story.Has(TaleTable.FlagOf("dochia")));
        Assert.False(story.Has("FLAG_CARPATHIA_STANCU_AT_ROCK"));

        // I-2 at one badge: Ilie goes out to the stall and tells Făt-Frumos' tale there
        Play(CoastHost(story, "PlaiulSoarelui_Observatory"), "PlaiulSoarelui_Observatory", "Ilie", "ilie_observatory");
        Assert.True(story.Has("FLAG_CARPATHIA_ILIE_AT_STALL"));
        Play(CoastHost(story, null), "plaiul_soarelui", "FatFrumosTale");
        Assert.True(story.Has(TaleTable.FlagOf("fatfrumos")));
        Assert.False(story.Has("FLAG_CARPATHIA_ILIE_AT_STALL"));

        // I-4 waits for two badges, then leaves its flag for I-4b
        Play(CoastHost(story, null), "carpathia_route_4", "RivalOnTheRoad");
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_ROAD_2"));
        ReadTheFaces(story);
        Play(CoastHost(story, "Chipeana_Gym"), "Chipeana_Gym", "Leader", "chipescu");
        var road = CoastHost(story, null);
        road.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 25, new Random(0)));
        Play(road, "carpathia_route_4", "RivalOnTheRoad");
        Assert.True(story.Has("FLAG_CARPATHIA_RIVAL_ROAD_2"));
        Assert.False(story.Has("FLAG_CARPATHIA_RIVAL_ON_ROAD"));
        // ...and once
        var again = CoastHost(story, null);
        Play(again, "carpathia_route_4", "RivalOnTheRoad");
        Assert.Empty(again.Transcript);
    }

    [Fact]
    public void TheRidgesScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, set) in new (string, string, Action<StoryState>)[]
        {
            ("carpathia_route_4", "RivalOnTheRoad", s => { s.GiveBadge(RegionDatabase.Carpathia, "Water"); s.GiveBadge(RegionDatabase.Carpathia, "Rock"); }),
            ("plaiul_soarelui", "FatFrumosTale", s => s.Set("FLAG_CARPATHIA_ILIE_AT_STALL")),
            ("carpathia_route_5", "DochiaTale", s => s.Set("FLAG_CARPATHIA_STANCU_AT_ROCK")),
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 9);
                set(host.Story);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 25, new Random(0)));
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

    /// <summary>
    /// The scenes the trials' ends, the stopped noon and the salt lake's boat play (plan 46 · CP19, CP21, CP22, CP25, CP26), which
    /// the engine or an open place starts and the walk of every script never reaches.
    /// </summary>
    [Fact]
    public void TheTrialsEndsTheNoonAndTheBoatPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, scene, set) in new (string, string, string, Action<StoryState>)[]
        {
            ("coltul_vantului", "FlockHome", "The lambs in the fold", _ => { }),
            ("pescarusa", "BoatInTime", "The skiff home", _ => { }),
            ("pestera_ghetarului", "SledgeInTime", "The sledge at the bone", _ => { }),
            ("plaureni", "BellsRung", "Six bells", _ => { }),
            ("phone", "CarpathiaEndlessNoon", "Noon that does not end", _ => { }),
            ("platoul_chipurilor", "OnEnter", "The evening comes home", s => s.Set("FLAG_CARPATHIA_EVENING_OWED")),
            ("salina_ocnei", "Boatman", "Over the salt lake", _ => { }),
            ("salina_ocnei", "Boatman", "Back over the salt lake", s => s.Set("FLAG_CARPATHIA_SALT_BOAT_WEST")),
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 12);
                set(host.Story);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 25, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.True(host.Story.ScenesSeen.Contains($"{file}.{scene}"), $"{file}.{scene} was not played to its end: {string.Join(", ", host.Story.ScenesSeen)}");
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|"
                    + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script} skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
        }
    }

    [Fact]
    public void TheRidgeIsComeToOnFootAndTheCrestIsShut()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route_4_foot", "route_4_lower_meadow", "route_4_upper_meadow", "route_4_top", "coltul_square", "route_5_foot", "route_5_hollow", "dochias_rock", "route_5_top", "lake_shore", "tunnel_mouth" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        foreach (string room in new[] { "ColtulVantului_PokemonCenter", "ColtulVantului_Gym" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
        // The ridge's peaks and the crest are never climbed
        Assert.False(walk.Reaches(OpenPos.FromMetres(62, 189, 276)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-38, 144.3, 150)));
        // The bore under the crest is shut by the storm's trigger (whose walk back the scenario's shots show), and the
        // rival's trigger spans the whole seam between the two meadows, so the road can't be walked round it
        Assert.Contains(map.Triggers, t => t.Name == "the_storm_on_the_crest" && t.Script == "StormOnTheCrest");
        Assert.Contains(map.Triggers, t => t.Name == "the_rival_on_the_road" && t.Script == "RivalOnTheRoad");
    }
}
