using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's capital (plan 46 · CP24, its first sitting): Route 11 east out of the village over the ford and through
/// the cutting, shut by the road mender until the pony is lent; Voioasa with its boulevard, the arch and the opera's
/// square; Lavinia Cântărescu's Sound gym in the opera scaled to the badges held, and the Miorița's tale on its stage;
/// and the chapters' II-4, the second sun at the arch, at six badges.
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void CantarescuIsScaledToTheBadgesHeldWithSoundTypes()
    {
        for (int b = 0; b < 8; b++)
        {
            var record = TrainerDatabase.Get($"carpathia_cantarescu_b{b}", Region.Folder)!;
            Assert.Equal("Leader", record.Class);
            Assert.All(record.Party, p =>
            {
                var species = PokemonDatabase.Get(p.Species)!;
                Assert.True(species.IsCarpathian, p.Species);
                Assert.True(species.PrimaryType == PokemonType.Sound || species.SecondaryType == PokemonType.Sound, $"{p.Species} is no Sound type");
            });
            Assert.Equal(record.Party.Max(p => p.Level), record.Party[^1].Level);
            if (b > 0) Assert.True(record.Party[^1].Level > TrainerDatabase.Get($"carpathia_cantarescu_b{b - 1}", Region.Folder)!.Party[^1].Level);
        }
        Assert.Equal("Tambalon", TrainerDatabase.Get("carpathia_cantarescu_b7", Region.Folder)!.Party[^1].Species);
        foreach (string id in new[] { "carpathia_gym_trainer_aurelia", "carpathia_gym_trainer_matei", "carpathia_zenith_sabina_2", "carpathia_picnicker_viorica", "carpathia_bird_keeper_radu" })
            Assert.NotNull(TrainerDatabase.Get(id, Region.Folder));
    }

    [Fact]
    public void CantarescuTheMioritaAndTheSecondSunPlayInTheirOrder()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // The Sound gym: the badge, and the Miorița's tale sung on the empty stage
        Play(CoastHost(story, "Voioasa_Gym"), "Voioasa_Gym", "Leader", "cantarescu");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Sound"));
        Assert.True(story.Has(TaleTable.FlagOf("miorita")));

        // Before six badges the boulevard by the arch is only a boulevard
        Play(CoastHost(story, null), "voioasa", "SecondSun");
        Assert.False(story.Has("FLAG_CARPATHIA_SECOND_SUN_DONE"));

        // II-4 at six badges: Sabina under the arch, a battle, the mirrors dark and Miezilă glimpsed, and midnight
        foreach (string b in new[] { "Water", "Flying", "Rock", "Ice", "Grass" }) story.GiveBadge(RegionDatabase.Carpathia, b);
        var arch = CoastHost(story, null);
        arch.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 50, new Random(0)));
        Play(arch, "voioasa", "SecondSun");
        Assert.True(story.Has("FLAG_CARPATHIA_SECOND_SUN_DONE"));
        Assert.False(story.Has("FLAG_CARPATHIA_SABINA_AT_ARCH"));
        Assert.False(story.Has("FLAG_CARPATHIA_MIEZILA_GLIMPSED"));
        // The mirrors' light held in the arch until they go dark, and the crescent's sparkles (CP24's second sitting)
        Assert.Contains("effect Beam at voioasa_arch hold", arch.Log);
        Assert.Contains("effect stop at voioasa_arch", arch.Log);
        Assert.Contains(arch.Log, l => l.StartsWith("effect Sparkles at miezila_glimpse_crescent", StringComparison.Ordinal));
        Assert.Empty(arch.HeldEffects);
        Assert.Empty(arch.Problems);
        // ...and once
        var again = CoastHost(story, null);
        Play(again, "voioasa", "SecondSun");
        Assert.Empty(again.Transcript);
    }

    [Fact]
    public void LaviniaAsksTheChoirOnceBeforeHerBattle()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);

        // A song lost ends the talk: no battle, no badge, and it is asked again
        var lost = CoastHost(story, "Voioasa_Gym");
        lost.ChoirFalters = true;
        Play(lost, "Voioasa_Gym", "Leader", "cantarescu");
        Assert.Contains(lost.Log, l => l == "open Choir 0");
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Sound"));
        Assert.False(story.Has("FLAG_CARPATHIA_CHOIR_LED"));

        // Led in time: the battle and the badge, and it is never asked again
        var led = CoastHost(story, "Voioasa_Gym");
        Play(led, "Voioasa_Gym", "Leader", "cantarescu");
        Assert.Contains(led.Log, l => l == "open Choir 1");
        Assert.True(story.Has("FLAG_CARPATHIA_CHOIR_LED"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Sound"));
    }

    [Fact]
    public void TheCuttingIsShutUntilThePonyIsLent()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        var shut = CoastHost(story, null);
        Play(shut, "carpathia_route_11", "TheCutting");
        Assert.NotEmpty(shut.Transcript);
        story.Set("FLAG_CARPATHIA_PONY_LENT");
        var open = CoastHost(story, null);
        Play(open, "carpathia_route_11", "TheCutting");
        Assert.Empty(open.Transcript);
    }

    [Fact]
    public void TheCapitalsScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, set) in new (string, string, Action<StoryState>)[]
        {
            ("voioasa", "SecondSun", s => { foreach (string b in new[] { "Water", "Flying", "Rock", "Ice", "Grass", "Ghost" }) s.GiveBadge(RegionDatabase.Carpathia, b); }),
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 9);
                set(host.Story);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 50, new Random(0)));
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
    public void TheCapitalIsComeToOnFoot()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route_11_ford", "route_11_cutting", "route_11_plain", "voioasa_west", "voioasa_arch", "second_sun_watch", "voioasa_square", "voioasa_center_door", "voioasa_opera_door", "voioasa_palace", "voioasa_park" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        foreach (string room in new[] { "Voioasa_PokemonCenter", "Voioasa_Gym" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
        Assert.Contains(map.Triggers, t => t.Name == "the_second_sun" && t.Script == "SecondSun");
    }
}
