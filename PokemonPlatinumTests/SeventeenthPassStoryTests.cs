using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// The seventeenth pass over the regions' stories (found 2026-12-22): a Leader beaten out of order sets nothing back, a
/// thing had in one region doesn't stand in for another's, a scene that waits for a catch no run can make lets go, and a
/// Rogue Mega is left by no way but its end. Each script is the game's own, played on a host with no screen.
/// </summary>
public class SeventeenthPassStoryTests
{
    private static readonly Held<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static HeadlessScriptHost Host(StoryState story, string? room = null, params string[] team)
    {
        var host = new HeadlessScriptHost(story, new Party(), new Inventory()) { Map = room == null ? new Map(8, 8) : Rooms.Value(room), MapNamed = Rooms.Value, Rng = new Random(17) };
        foreach (string species in team.DefaultIfEmpty("Turtwig")) host.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, 60));
        return host;
    }

    private static HeadlessScriptHost Play(HeadlessScriptHost host, string file, string script, string? who = null)
    {
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find(script, file)!, who == null ? null : host.Map!.Everyone.First(n => n.Key == who && (host.Map.Name != "Sinnoh" || host.Map.AreaAt(n.GridX, n.GridY)?.Key == file)));
        runner.RunToEnd();
        return host;
    }

    private static bool Said(HeadlessScriptHost host, string part) => host.Transcript.Any(l => l.Text.Contains(part, StringComparison.Ordinal));

    // ------------------------------------------------------------------ Kalos

    [Fact]
    public void GrantBeatenAfterKorrinaSetsNothingBack()
    {
        var story = new StoryState();
        story.SetVar("VAR_KALOS_STORY", 22);
        story.GiveBadge("Kalos", "Rumble");
        Play(Host(story, "CyllageCity_Gym"), "CyllageCity_Gym", "Grant", "grant");
        Assert.True(story.HasBadge("Kalos", "Cliff"));
        Assert.Equal(22, story.Var("VAR_KALOS_STORY"));
        // In his turn he moves it on as ever
        var first = new StoryState();
        first.SetVar("VAR_KALOS_STORY", 17);
        Play(Host(first, "CyllageCity_Gym"), "CyllageCity_Gym", "Grant", "grant");
        Assert.Equal(18, first.Var("VAR_KALOS_STORY"));
    }

    [Theory]
    [InlineData(18, false, "", 22)]
    [InlineData(20, false, "", 22)]
    [InlineData(20, true, "", 22)]
    [InlineData(20, true, "Plant", 23)]
    [InlineData(19, true, "Plant,Voltage,Fairy", 26)]
    [InlineData(20, true, "Plant,Voltage,Fairy,Psychic", 27)]
    public void AKalosSetBackByGrantGoesOnFromTheTower(int count, bool towerDone, string badges, int comesTo)
    {
        var story = new StoryState();
        story.SetVar("VAR_KALOS_STORY", count);
        story.Set("FLAG_KALOS_HIDE_KORRINA_TOWER");
        foreach (string badge in ("Bug,Cliff,Rumble," + badges).Split(',', StringSplitOptions.RemoveEmptyEntries)) story.GiveBadge("Kalos", badge);
        if (towerDone)
        {
            story.Set("FLAG_KALOS_RECEIVED_HM03");
            story.Set("FLAG_KALOS_RECEIVED_LUCARIO");
        }
        var host = Play(Host(story, "ShalourCity_TowerOfMastery"), "ShalourCity_TowerOfMastery", "Guru", "gurkinn");
        Assert.Equal(comesTo, story.Var("VAR_KALOS_STORY"));
        Assert.Equal(!towerDone, host.Party.Members.Any(p => p.Species.Name == "Lucario"));
    }

    // ------------------------------------------------------------------ Galar

    [Theory]
    [InlineData("Turffield_StadiumPitch", "Milo", "milo", "Grass", 19)]
    [InlineData("Hulbury_StadiumPitch", "Nessa", "nessa", "Water", 21)]
    [InlineData("Motostoke_StadiumPitch", "Kabu", "kabu", "Fire", 24)]
    [InlineData("Ballonlea_StadiumPitch", "Opal", "opal", "Fairy", 30)]
    public void AGalarBadgeWonLateSetsNothingBack(string room, string script, string who, string badge, int count)
    {
        var story = new StoryState();
        story.SetVar("VAR_GALAR_STORY", 33);
        Play(Host(story, room), room, script, who);
        Assert.True(story.HasBadge("Galar", badge), badge);
        Assert.Equal(33, story.Var("VAR_GALAR_STORY"));
        Assert.DoesNotContain(story.Flags, f => f is "FLAG_GALAR_HOP_ROUTE_5" or "FLAG_GALAR_BEDE_IN_MINE_2" or "FLAG_GALAR_HOP_HAMMERLOCKE" or "FLAG_GALAR_HOP_CIRCHESTER");
        // In its turn it moves the count on, and whoever waits next is there
        var turn = new StoryState();
        turn.SetVar("VAR_GALAR_STORY", count - 1);
        Play(Host(turn, room), room, script, who);
        Assert.Equal(count, turn.Var("VAR_GALAR_STORY"));
    }

    [Fact]
    public void AGalarSetBackByMiloStillReachesSpikemuth()
    {
        var story = new StoryState();
        story.SetVar("VAR_GALAR_STORY", 20);
        story.Set("FLAG_GALAR_DEFEATED_CIRCHESTER_GYM");
        Play(Host(story), "galar_route_9", "BikeKit");
        Assert.True(story.Has("FLAG_GALAR_BIKE_WATER"));
        Assert.Equal(33, story.Var("VAR_GALAR_STORY"));
        // Set back once the kit was fitted, and once through the gate
        story.SetVar("VAR_GALAR_STORY", 20);
        Play(Host(story), "galar_route_9", "SpikemuthGate");
        Assert.Equal(34, story.Var("VAR_GALAR_STORY"));
        story.SetVar("VAR_GALAR_STORY", 20);
        var gate = Play(Host(story), "galar_route_9", "SpikemuthGate");
        Assert.False(gate.OnMarker.ContainsKey("player"), "The shutter was down again behind someone who had been through it.");
    }

    // ------------------------------------------------------------------ Sinnoh, with what another region gave

    [Fact]
    public void TheBattleZonesRoadsOpenForANationalPokedexHadElsewhere()
    {
        const string blockade = "FLAG_HIDE_FIGHT_AREA_BLOCKADE";
        var story = new StoryState();
        story.SetVar("VAR_FIGHT_AREA_STATE", 2);
        Play(Host(story, "Sinnoh"), "fight_area", "OnEnter");
        Assert.False(story.Has(blockade), "They wait for the National Pokédex.");
        var host = Host(story, "Sinnoh");
        host.NationalDex = true;
        Play(host, "fight_area", "OnEnter");
        Assert.True(story.Has(blockade));
        // Before the battle is won they stay, whatever the Pokédex
        var early = new StoryState();
        early.SetVar("VAR_FIGHT_AREA_STATE", 1);
        host = Host(early, "Sinnoh");
        host.NationalDex = true;
        Play(host, "fight_area", "OnEnter");
        Assert.False(early.Has(blockade));
    }

    [Fact]
    public void ThePokeRadarIsStillHadOnceTheNationalPokedexCameFromAnotherRegion()
    {
        var radar = ItemDatabase.Get("Poké Radar")!;
        var story = new StoryState();
        story.SetVar("VAR_SANDGEM_TOWN_LAB_STATE", 4);
        story.SetVar("VAR_SANDGEM_TOWN_STATE", 2);
        story.Set("FLAG_GAME_COMPLETED");
        story.Set("FLAG_RECEIVED_SANDGEM_TOWN_LAB_OTHER_STARTERS");
        HeadlessScriptHost Lab(int seen, Inventory? bag = null)
        {
            var host = Host(story, "RowanLab");
            host.NationalDex = true;
            host.SeenInSinnoh = seen;
            if (bag != null) host = new HeadlessScriptHost(story, host.Party, bag) { Map = host.Map, MapNamed = Rooms.Value, NationalDex = true, SeenInSinnoh = seen };
            return Play(host, "RowanLab", "Rowan", "prof_rowan");
        }
        Assert.Equal(0, Lab(209).Bag.GetQuantity(radar));
        var given = Lab(210);
        Assert.Equal(1, given.Bag.GetQuantity(radar));
        Assert.Equal(1, Lab(210, given.Bag).Bag.GetQuantity(radar));
    }

    [Fact]
    public void ALunarWingFromElsewhereDoesntKeepTheSailorAshore()
    {
        var story = new StoryState();
        story.SetVar("VAR_LUNAR_WING_EVENT_STATE", 2);
        HeadlessScriptHost Quay()
        {
            var host = Host(story, "Sinnoh");
            host.Bag.AddItem(ItemDatabase.Get("Lunar Wing")!, 1);
            return Play(host, "canalave_city", "Ferry", "sailor_eldritch");
        }
        Assert.Contains(Quay().Log, l => l.StartsWith("warp Sinnoh 39 277", StringComparison.Ordinal));
        // On the island he sails home only once she has been met
        var island = Host(story, "Sinnoh");
        island.Bag.AddItem(ItemDatabase.Get("Lunar Wing")!, 1);
        Assert.False(Said(Play(island, "fullmoon_island", "Ferry", "sailor"), "that's the Lunar Wing"));
        story.Set("FLAG_MET_CRESSELIA");
        var known = Quay();
        Assert.DoesNotContain(known.Log, l => l.StartsWith("warp", StringComparison.Ordinal));
        Assert.True(Said(known, "take it to my son"));
    }

    // ------------------------------------------------------------------ Alola and Unova

    [Fact]
    public void TheTwoTheRescueIsAboutAreNotOnTheSquare()
    {
        var story = new StoryState();
        story.SetVar("VAR_ALOLA_STORY", 47);
        story.Set("FLAG_ALOLA_AETHER_LUSAMINE_DONE");
        story.Set("FLAG_ALOLA_AETHER_LILLIE_DONE");
        story.Set("FLAG_ALOLA_AETHER_WICKE_DONE");
        Play(Host(story, "AetherParadise"), "aether_paradise", "Rescue");
        Assert.True(story.Has("FLAG_ALOLA_AETHER_HQ_OPEN"));
        Assert.True(story.Has("FLAG_ALOLA_AETHER_LUSAMINE_DONE") && story.Has("FLAG_ALOLA_AETHER_LILLIE_DONE"), "Lusamine and Lillie are on the square and in the office at once.");
        // The pier's row crossed again: Wicke has said it
        Assert.Empty(Play(Host(story, "AetherParadise"), "aether_paradise", "Rescue").Transcript);
    }

    [Theory]
    [InlineData("Rowlet", "Torracat")]
    [InlineData("Litten", "Brionne")]
    [InlineData("Popplio", "Dartrix")]
    public void HauBringsTheOneStrongAgainstThePlayersToMalie(string starter, string his)
    {
        var story = new StoryState();
        story.ChooseStarter(starter);
        story.SetVar("VAR_ALOLA_STORY", 41);
        var host = Host(story, "Ulaula");
        Play(host, "malie_city", "Arrival");
        string team = host.Log.First(l => l.Contains("alola_hau_malie", StringComparison.Ordinal)).Split(' ', '"').First(w => w.StartsWith("alola_hau_malie", StringComparison.Ordinal));
        Assert.Contains(TrainerDatabase.Get(team, "Alola")!.Party, p => p.Species == his);
    }

    [Fact]
    public void NsMachineTeachesTheMoveHeNames()
    {
        var host = Play(Host(new StoryState(), "UnovaVictoryRoad"), "unova_victory_road", "N", "0");
        Assert.True(Said(host, "Waterfall"));
        var machine = host.Bag.GetPocketItems(ItemPocket.TMsAndHMs).Single();
        Assert.Equal("Waterfall", machine.Data.TeachesMove);
    }

    // ------------------------------------------------------------------ Carpathia

    [Fact]
    public void TheRidgesSecondFightEndsForARunThatCanNeverCatchFurtunaur()
    {
        foreach (var rules in new[]
        {
            RunRules.Normal with { Monotype = PokemonType.Water },
            RunRules.Normal with { NoCatching = true },
            RunRules.NuzlockePreset with { GiftsCount = true }
        })
        {
            var story = new StoryState();
            story.SetVar("VAR_CARPATHIA_RIDGE", 4);
            var host = Host(story, "CreastaFurtunii");
            host.Rules = rules;
            Play(host, "CreastaFurtunii", "Furtunaur", "furtunaur");
            Assert.True(story.Has("FLAG_CARPATHIA_FURTUNAUR_DEALT"), $"{rules.Monotype} {rules.Nuzlocke}: it rises again for ever.");
        }
        // One who may catch it fights it again until it is caught
        var free = new StoryState();
        free.SetVar("VAR_CARPATHIA_RIDGE", 4);
        var dragon = Host(free, "CreastaFurtunii");
        dragon.Rules = RunRules.Normal with { Monotype = PokemonType.Dragon };
        Play(dragon, "CreastaFurtunii", "Furtunaur", "furtunaur");
        Assert.False(free.Has("FLAG_CARPATHIA_FURTUNAUR_DEALT"));
    }

    [Fact]
    public void CostelTellsTheTaleTheRidgeTookWithIt()
    {
        var story = new StoryState();
        story.SetVar("VAR_CARPATHIA_RIDGE", 7);
        story.Set("FLAG_CARPATHIA_COSTEL_INSIDE");
        story.Set("FLAG_CARPATHIA_PROFESSORS_GONE");
        Play(Host(story, "PlaiulSoarelui_Observatory"), "PlaiulSoarelui_Observatory", "Costel", "costel_observatory");
        Assert.True(story.Has(TaleTable.FlagOf("fatfrumos")));
        Assert.False(Said(Play(Host(story, "PlaiulSoarelui_Observatory"), "PlaiulSoarelui_Observatory", "Costel", "costel_observatory"), "He left a page"));
    }

    [Theory]
    [InlineData("Ochisoara_DoinasLab", "Mara", "mara_lab", "the way she did")]
    [InlineData("Ochisoara_DoinasLab", "Notes", null, "where she left them")]
    [InlineData("PlaiulSoarelui_Observatory", "Costel", "costel_observatory", "Eleven spots")]
    [InlineData("PlaiulSoarelui_Observatory", "Notes", null, "lies open on the table beside a cold cup")]
    public void NobodySpeaksOfTheProfessorsAsGoneWhileTheyAreThere(string room, string script, string? who, string gone)
    {
        // The League won before the ridge
        var story = new StoryState();
        story.Set("CarpathiaHallOfFame");
        story.Set("FLAG_CARPATHIA_COSTEL_INSIDE");
        story.Set(TaleTable.FlagOf("fatfrumos"));
        Assert.False(Said(Play(Host(story, room), room, script, who), gone));
        story.Set("FLAG_CARPATHIA_PROFESSORS_GONE");
        Assert.True(Said(Play(Host(story, room), room, script, who), gone));
    }

    // ------------------------------------------------------------------ a Rogue Mega

    private static BattleCore Rogue(Pokemon mine, Pokemon foe)
    {
        var party = new Party();
        party.Add(mine);
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = party, WildPokemon = new List<Pokemon> { foe }, Random = Calm(), Rules = Ruleset.Modern, PlayerController = null, EnemyController = null,
            PlayerName = "Lucas", Kind = BattleKind.Rogue
        });
        core.Start();
        return core;
    }

    [Theory]
    [InlineData("Teleport", "Growl")]
    [InlineData("Roar", "Growl")]
    [InlineData("Dragon Tail", "Growl")]
    [InlineData("Growl", "Roar")]
    public void ARogueMegaIsLeftByNoMove(string mine, string theirs)
    {
        var core = Rogue(Mon("Staraptor", 80, mine), Mon("Malamar", 80, theirs));
        Turn(core, 0, 0);
        Assert.Equal(BattleResult.None, core.Result);
    }

    [Fact]
    public void ARogueMegaIsLeftByNoPokeDoll()
    {
        var core = Rogue(Mon("Staraptor", 80, "Growl"), Mon("Malamar", 30, "Growl"));
        Assert.NotNull(core.WhyNot(BattleChoice.UseItem(Mine, "Poké Doll")));
    }
}
