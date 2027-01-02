using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The eighteenth pass over the regions' stories (found 2027-01-02): a Leader's machine holds the move it is given for, what
/// was done in one region's game undoes nothing in another's, and a story whose Pokémon is gone for good goes on. Each script
/// is the game's own, played on a host with no screen.
/// </summary>
public class EighteenthPassStoryTests
{
    private static readonly Held<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static HeadlessScriptHost Host(StoryState story, string region, string? room = null, params string[] team)
    {
        var host = new HeadlessScriptHost(story, new Party(), new Inventory()) { Map = room == null ? new Map(8, 8) : Rooms.Value(room), MapNamed = Rooms.Value, Region = region, Rng = new Random(18) };
        foreach (string species in team.DefaultIfEmpty("Turtwig")) host.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, 60));
        return host;
    }

    private static HeadlessScriptHost Play(HeadlessScriptHost host, string file, string script, string? who = null)
    {
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find(script, file)!, who == null ? null : host.Map!.Everyone.First(n => n.Key == who));
        runner.RunToEnd();
        return host;
    }

    private static bool Said(HeadlessScriptHost host, string part) => host.Transcript.Any(l => l.Text.Contains(part, StringComparison.Ordinal));

    // ------------------------------------------------------------------ Sinnoh

    /// <summary>Three people of Platinum's who talked of a gift and gave none: the overlay had put them off "until plan 02" and nobody came back.</summary>
    [Fact]
    public void ThreePeopleOfSinnohGiveWhatTheyTalkOf()
    {
        var captivate = Play(Host(new StoryState(), RegionDatabase.Sinnoh, "Sinnoh"), "route_204_north", "AceTrainerF", "ace_trainer_f");
        var tm = ItemDatabase.Get("TM78")!;
        Assert.Equal("Captivate", tm.TeachesMove);
        Assert.Equal(1, captivate.Bag.GetQuantity(tm));
        Play(captivate, "route_204_north", "AceTrainerF", "ace_trainer_f");
        Assert.Equal(1, captivate.Bag.GetQuantity(tm));

        var tree = Play(Host(new StoryState(), RegionDatabase.Sinnoh, "Sinnoh"), "eterna_forest_outside", "PokemonBreederF", "pokemon_breeder_f");
        Assert.Equal(1, tree.FashionCase.Count(SuperContestDatabase.Accessory("Big Tree")));

        // The mask Veilstone's socialite doesn't give: of the two starters the player didn't choose, the other one's
        foreach (var (chosen, mask) in new[] { ("Turtwig", "Chimchar Mask"), ("Chimchar", "Piplup Mask"), ("Piplup", "Turtwig Mask") })
        {
            var story = new StoryState();
            story.ChooseStarter(chosen);
            var host = Host(story, RegionDatabase.Sinnoh, "Sinnoh");
            Play(host, "pastoria_city", "ParasolLady", "parasol_lady");
            Play(host, "pastoria_city", "ParasolLady", "parasol_lady");
            Assert.Equal(1, host.FashionCase.Count(SuperContestDatabase.Accessory(mask)));
        }
    }

    // ------------------------------------------------------------------ Unova

    [Theory]
    [InlineData("aspertia_city_gym", "Work Up")]
    [InlineData("virbank_city_gym_2", "Venoshock")]
    [InlineData("castelia_city_gym", "Struggle Bug")]
    [InlineData("nimbasa_city_gym", "Volt Switch")]
    [InlineData("DriftveilCity_Gym", "Bulldoze")]
    [InlineData("mistralton_city_gym", "Acrobatics")]
    [InlineData("opelucid_city_gym", "Dragon Tail")]
    [InlineData("humilau_city_gym", "Scald")]
    public void AnUnovaLeadersMachineHoldsTheLeadersMove(string file, string move)
    {
        // Black 2's machines go by other numbers than ours: each Leader's is the one that holds the move, wherever it is given
        string text = File.ReadAllText(Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "scripts", file + ".txt"));
        var given = Regex.Matches(text, "^\\s*give \"(TM\\d+)\"", RegexOptions.Multiline).Select(m => m.Groups[1].Value).ToList();
        Assert.NotEmpty(given);
        Assert.All(given, tm => Assert.Equal(move, ItemDatabase.Get(tm)!.TeachesMove));
    }

    // ------------------------------------------------------------------ Kanto and Johto

    [Fact]
    public void JohtosSnorlaxIsNotKantos()
    {
        // Beaten in FireRed's Kanto, it is still gone there after a walk over HeartGold's Route 12...
        var story = new StoryState();
        story.Set("FLAG_HIDE_ROUTE_12_SNORLAX");
        Play(Host(story, RegionDatabase.Johto), "johto_route_12", "OnEnter");
        Assert.True(story.Has("FLAG_HIDE_ROUTE_12_SNORLAX"));
        // ...whose own goes by a flag of its own, and once fought stays away for good
        var map = Rooms.Value("Johto");
        var snorlax = map.Everyone.Single(n => n.Key == "r12_kabigon");
        Assert.NotEqual("FLAG_HIDE_ROUTE_12_SNORLAX", snorlax.HiddenBy);
        Assert.False(story.Has(snorlax.HiddenBy!));
        story.Set("FLAG_JOHTO_FOUGHT_SNORLAX");
        Play(Host(story, RegionDatabase.Johto), "johto_route_12", "OnEnter");
        Assert.True(story.Has(snorlax.HiddenBy!));
    }

    [Fact]
    public void EachRegionsEggIsItsOwn()
    {
        // Johto's Egg, had from Elm's aide, doesn't stand for the one of Five Island's old gentleman
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.GiveBadge(RegionDatabase.Johto, "Zephyr");
        story.Unset("FLAG_HIDE_VIOLET_POKECENTER_AIDE");
        var johto = Play(Host(story, RegionDatabase.Johto, "Violet_PokemonCenter_1F"), "violet_pokecenter_1f", "Aide", "violet_pokecenter_1f.Aide");
        Assert.Contains(johto.Party.Members, p => p.IsEgg);
        var island = Host(story, RegionDatabase.Kanto, "FiveIsland");
        island.Party.Members[0].Friendship = 255;
        Play(island, "five_island_water_labyrinth", "EggGentleman");
        Assert.Contains(island.Party.Members, p => p.IsEgg);
        // and his is given once
        var again = Host(story, RegionDatabase.Kanto, "FiveIsland");
        again.Party.Members[0].Friendship = 255;
        Play(again, "five_island_water_labyrinth", "EggGentleman");
        Assert.DoesNotContain(again.Party.Members, p => p.IsEgg);
    }

    [Fact]
    public void ElmDoesntRingAboutTheEggOfFiveIsland()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        var island = Host(story, RegionDatabase.Kanto, "FiveIsland");
        island.Party.Members[0].Friendship = 255;
        Play(island, "five_island_water_labyrinth", "EggGentleman");
        story.Set(Pokegear.ContactFlag("prof_elm"));
        // (and a save from before the two Eggs had a flag each, whose one flag was set there)
        story.Set("FLAG_GOT_TOGEPI_EGG");
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Togepi")!, 5, new Random(1)));
        Assert.Null(StoryCalls.Due(story, party, new PcBoxes()));
        // Once Johto's own has been handed over by the aide in Violet City he rings
        story.GiveBadge(RegionDatabase.Johto, "Zephyr");
        story.Unset("FLAG_HIDE_VIOLET_POKECENTER_AIDE");
        Assert.Null(StoryCalls.Due(story, party, new PcBoxes()));
        story.Set("FLAG_HIDE_VIOLET_POKECENTER_AIDE");
        Assert.Equal(StoryCalls.ElmEgg, StoryCalls.Due(story, party, new PcBoxes()));
    }

    [Fact]
    public void TheKilnsCharcoalWaitsForIlexForestAndNotForKantosCut()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        // (Kanto's captain gave HM01 long ago)
        story.Set("FLAG_GOT_HM01");
        var host = Play(Host(story, RegionDatabase.Johto), "azalea_charcoal_kiln", "Apprentice");
        Assert.False(story.Has("FLAG_GOT_CHARCOAL_FROM_AZALEA_TOWN_MAN"));
        Assert.Equal(0, host.Bag.GetQuantity(ItemDatabase.Get("Charcoal")!));
        // Once the two birds are home he gives it
        story.Set("FLAG_BEAT_AZALEA_ROCKETS");
        story.Set("FLAG_HIDE_ILEX_APPRENTICE");
        Play(host, "azalea_charcoal_kiln", "Apprentice");
        Assert.Equal(1, host.Bag.GetQuantity(ItemDatabase.Get("Charcoal")!));
    }

    // ------------------------------------------------------------------ Carpathia

    [Theory]
    [InlineData("CarpathiaDoina", "Professor Lupescu")]
    [InlineData("CarpathiaIlie", "Professor Sorescu")]
    public void NobodyAnswersForTheProfessorsOnceTheyAreGone(string script, string who)
    {
        var story = new StoryState();
        Assert.Contains(Play(Host(story, RegionDatabase.Carpathia), "phone", script).Transcript, l => l.Speaker == who);
        story.Set("FLAG_CARPATHIA_PROFESSORS_GONE");
        var gone = Play(Host(story, RegionDatabase.Carpathia), "phone", script);
        Assert.NotEmpty(gone.Transcript);
        Assert.DoesNotContain(gone.Transcript, l => l.Speaker == who);
    }

    // ------------------------------------------------------------------ Galar, the Isle of Armor

    [Theory]
    [InlineData(8)]
    [InlineData(9)]
    [InlineData(10)]
    public void MustardHasAnotherCubForWhoeverHasLostTheirs(int count)
    {
        // Under a Nuzlocke a cub that falls in a tower is buried, and nobody else on the isle climbs them
        var story = new StoryState();
        story.SetVar("VAR_GALAR_ARMOR", count);
        var host = Play(Host(story, "Galar", "MasterDojo"), "MasterDojo", "Mustard", "mustard");
        Assert.Contains(host.Party.Members.Concat(host.Boxes), p => p.Species.Name == "Kubfu");
        // With theirs on the team, or in the PC, there is no other
        var kept = Play(Host(story, "Galar", "MasterDojo", "Kubfu"), "MasterDojo", "Mustard", "mustard");
        Assert.Single(kept.Party.Members, p => p.Species.Name == "Kubfu");
    }

    [Fact]
    public void ARandomisedRunsCubIsStillACub()
    {
        // The two towers are climbed by a Kubfu alone (`team pick "Kubfu"`), so the one Mustard hands over is never swapped
        Assert.Contains("Kubfu", ScriptLibrary.Default.SpeciesAsked);
        Assert.Contains("Furfrou", ScriptLibrary.Default.SpeciesAsked);
    }

    // ------------------------------------------------------------------ a run of one type

    [Theory]
    [InlineData("Articuno-Galar", PokemonType.Ice, true)]
    [InlineData("Articuno-Galar", PokemonType.Psychic, false)]
    [InlineData("Zapdos-Galar", PokemonType.Electric, true)]
    [InlineData("Zapdos-Galar", PokemonType.Fighting, false)]
    [InlineData("Moltres-Galar", PokemonType.Fire, true)]
    [InlineData("Moltres-Galar", PokemonType.Dark, false)]
    [InlineData("Calyrex-Ice", PokemonType.Grass, true)]
    [InlineData("Calyrex-Ice", PokemonType.Ice, false)]
    [InlineData("Calyrex-Shadow", PokemonType.Ghost, false)]
    public void WhatARunOfOneTypeCanNeverCatchIsAskedOfTheFormMet(string met, PokemonType type, bool never)
    {
        // The balls go by the wild Pokémon's own types (BattleCore.WhyNotItem): a bird that could still be caught had flown for good
        var host = Host(new StoryState(), "Galar");
        host.Rules = new RunRules { Monotype = type };
        var script = ScriptParser.Parse("asked", $"script Asked\n  if rule nocatching \"{met}\" setflag FLAG_NEVER\n  end\n").Single();
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(script, null);
        runner.RunToEnd();
        Assert.Equal(never, host.Story.Has("FLAG_NEVER"));
        // and it is the form the place's script asks about
        string file = met[..4] switch { "Arti" => "tundra_frostpoint_field", "Zapd" => "wild_area_rolling_fields", "Molt" => "armor_potbottom_desert", _ => "tundra_crown_shrine" };
        string text = File.ReadAllText(Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "scripts", file + ".txt"));
        Assert.Contains($"rule nocatching \"{met}\"", text);
    }

    // ------------------------------------------------------------------ the Crown Tundra's doors

    [Theory]
    [InlineData("nothing caught", true)]
    [InlineData("rock alone", true)]
    [InlineData("two at most", true)]
    [InlineData("in the PC", false)]
    public void TheTempleOfTwoColoursOpensForARunThatCanNeverBringTheThree(string run, bool opens)
    {
        var story = new StoryState();
        var host = Host(story, "Galar", null, run == "rock alone" ? "Regirock" : "Turtwig");
        host.Rules = run switch
        {
            "nothing caught" => new RunRules { NoCatching = true },
            "rock alone" => new RunRules { Monotype = PokemonType.Rock },
            "two at most" => new RunRules { PartyLimit = 2 },
            _ => RunRules.Normal
        };
        if (run is "two at most" or "in the PC")
            foreach (string titan in new[] { "Regirock", "Regice", "Registeel" }) host.Boxes.Add(new Pokemon(PokemonDatabase.Get(titan)!, 70));
        // Not before the three have been stood before...
        Play(host, "tundra_giants_bed", "TheSplitTemple");
        Assert.False(story.Has("FLAG_GALAR_SPLIT_TEMPLE_OPEN"));
        // ...and then for a run that can't have all of them along, and not for a player who has only left them in the PC
        foreach (string titan in new[] { "REGIROCK", "REGICE", "REGISTEEL" }) story.Set("FLAG_GALAR_TUNDRA_" + titan);
        Play(host, "tundra_giants_bed", "TheSplitTemple");
        Assert.Equal(opens, story.Has("FLAG_GALAR_SPLIT_TEMPLE_OPEN"));
        Assert.False(Said(host, "rattled"));
        // With the three it opens for anyone
        var three = Host(new StoryState(), "Galar", null, "Regirock", "Regice", "Registeel");
        Play(three, "tundra_giants_bed", "TheSplitTemple");
        Assert.True(three.Story.Has("FLAG_GALAR_SPLIT_TEMPLE_OPEN"));
        Assert.True(Said(three, "rattled"));
    }

    [Fact]
    public void TheTempleOfIceOpensForARunThatCanHaveNoneOfIce()
    {
        var story = new StoryState();
        Play(Host(story, "Galar"), "tundra_frostpoint_field", "TheTemple");
        Assert.False(story.Has("FLAG_GALAR_ICE_TEMPLE_OPEN"));
        var host = Host(story, "Galar");
        host.Rules = new RunRules { Monotype = PokemonType.Grass };
        Play(host, "tundra_frostpoint_field", "TheTemple");
        Assert.True(story.Has("FLAG_GALAR_ICE_TEMPLE_OPEN"));
        Assert.True(story.Has("FLAG_GALAR_REGICE_WAITS"));
        // An Egg at the head of the team isn't who opened it
        var egg = new Pokemon(PokemonDatabase.Get("Togepi")!, 1) { IsEgg = true };
        var cold = Host(new StoryState(), "Galar", null, "Glaceon");
        cold.Party.Members.Insert(0, egg);
        Play(cold, "tundra_frostpoint_field", "TheTemple");
        Assert.True(Said(cold, "Glaceon's Poké Ball"));
    }

    [Fact]
    public void ARunOfOneTypeJudgesWhoeverItReallyMet()
    {
        // A randomised run's static battle is with another species: what can be caught is asked of that one
        var rules = new RunRules { Monotype = PokemonType.Water, Random = new RandomizerOptions { Seed = 7, Species = true } };
        var random = Randomizer.For(rules)!;
        bool Water(string name) => PokemonDatabase.Get(name) is { } s && (s.PrimaryType == PokemonType.Water || s.SecondaryType == PokemonType.Water);
        string named = PokemonDatabase.GetAll().Select(s => s.Name).First(n => !Water(n) && random.Given(n) != n && Water(random.Given(n)));
        var host = Host(new StoryState(), "Galar");
        host.Rules = rules;
        host.Fight = _ => BattleOutcome.Won;
        var script = ScriptParser.Parse("asked", $"script Asked\n  wildbattle \"{named}\" 20\n  if rule nocatching \"{named}\" setflag FLAG_NEVER\n  end\n").Single();
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(script, null);
        runner.RunToEnd();
        Assert.False(host.Story.Has("FLAG_NEVER"));
    }

    // ------------------------------------------------------------------ Johto's own evidence

    [Fact]
    public void JohtosPeopleThankForWhatWasDoneInJohto()
    {
        // Kanto's HM02 and HM03 (a house on Route 16, the Safari Zone) are in the bag since long
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.Set("FLAG_GOT_HM02");
        story.Set("FLAG_GOT_HM03");
        Assert.True(Said(Play(Host(story, RegionDatabase.Johto, "Johto"), "cianwood", "ChucksWife", "t24_middlewoman1_2"), "My husband is the Gym Leader"));
        Assert.True(Said(Play(Host(story, RegionDatabase.Johto, "Ecruteak_DanceTheater"), "ecruteak_dance_theater", "Gentleman", "t27r0501_gsgentleman"), "never miss a performance"));
        story.SetVar("VAR_UNK_4116", 2);
        story.SetVar("VAR_UNK_410C", 3);
        Assert.True(Said(Play(Host(story, RegionDatabase.Johto, "Johto"), "cianwood", "ChucksWife", "t24_middlewoman1_2"), "Is Fly treating you well"));
        Assert.True(Said(Play(Host(story, RegionDatabase.Johto, "Ecruteak_DanceTheater"), "ecruteak_dance_theater", "Gentleman", "t27r0501_gsgentleman"), "Surf lets a Pokémon"));
    }

    // ------------------------------------------------------------------ Paldea

    [Theory]
    [InlineData(0)]
    [InlineData(11)]
    public void TheMachineTakesWhoeverCameBackDownUpToTheGate(int blueberry)
    {
        // Every ledge of the crater is jumped one way, and nothing flies or tunnels out of it
        var story = new StoryState();
        story.SetVar("VAR_PALDEA_ZERO", 8);
        story.SetVar("VAR_PALDEA_BLUEBERRY", blueberry);
        var host = Host(story, "Paldea", "AreaZero_ZeroLab");
        if (blueberry > 0) host.Answers.Enqueue(1);
        host.Answers.Enqueue(0);
        Play(host, "AreaZero_ZeroLab", "TheMachine");
        Assert.Equal("AreaZero_Gate", host.Map!.Name);
        // and not in the middle of the story, whose way out is its own
        story.SetVar("VAR_PALDEA_ZERO", 6);
        story.SetVar("VAR_PALDEA_BLUEBERRY", 0);
        Assert.Equal("AreaZero_ZeroLab", Play(Host(story, "Paldea", "AreaZero_ZeroLab"), "AreaZero_ZeroLab", "TheMachine").Map!.Name);
    }

    [Fact]
    public void ThoseWhoWentHomeAreNotStillInTheLabAndCarmineIsStillInTheHouse()
    {
        var story = new StoryState();
        story.Set("FLAG_PALDEA_WAY_HOME");
        foreach (string friend in new[] { "arven", "nemona", "penny" })
            Assert.True(Rooms.Value("AreaZero_ZeroLab").Everyone.Single(n => n.Key == friend).HiddenBy is { } gone && story.Has(gone), friend);
        // The mask mended: she says to hurry, and can be spoken to until the stones are come to
        story.SetVar("VAR_PALDEA_KITAKAMI", 10);
        story.Set("FLAG_PALDEA_CARMINE_AT_HOUSE");
        var host = Host(story, "Paldea", "Kitakami_GrandparentsHouse");
        Play(host, "Kitakami_GrandparentsHouse", "OnEnter");
        Assert.Equal(11, story.Var("VAR_PALDEA_KITAKAMI"));
        Assert.True(story.Has("FLAG_PALDEA_CARMINE_AT_HOUSE"));
    }
}
