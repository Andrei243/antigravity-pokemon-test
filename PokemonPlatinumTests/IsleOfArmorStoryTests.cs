using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Isle of Armor's story (plan 33 · GL8, its second session; <c>docs/mechanics/rulings.md</c>, "The Isle of Armor's
/// story"): Mustard's three trials, Kubfu, the Towers of Two Fists and Urshifu's two styles, the honey, Max Soup and the
/// last battle, played headless in both versions; and the dojo's own things, the cram-o-matic, the repairs, Honey's gift,
/// the weaver and the dens.
/// </summary>
public class IsleOfArmorStoryTests
{
    private const string Name = "IsleOfArmor";
    private static readonly Held<OpenMap> Open = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Galar)!).Single(m => m.Name == Name));

    private sealed class Game
    {
        public readonly StoryState Story = new();
        public readonly Party Party = new();
        public readonly Inventory Bag = new();
        private readonly Func<string, Map> rooms = MapDatabase.Fresh();
        public HeadlessScriptHost Last = null!;

        public Game(int version, int count)
        {
            Story.Set("GalarHallOfFame");
            Story.SetVar("VAR_GALAR_VERSION", version);
            Story.SetVar("VAR_GALAR_ARMOR", count);
            Story.Set(version == 1 ? "FLAG_GALAR_KLARA_AT_DOJO" : "FLAG_GALAR_AVERY_AT_DOJO");
            Story.Set("FLAG_GALAR_MUSTARD_IN_DOJO");
            Party.Add(new Pokemon(PokemonDatabase.Get("Rillaboom")!, 65, new Random(0)));
        }

        public int Count => Story.Var("VAR_GALAR_ARMOR");

        /// <summary>Plays a script of a room (or of the isle's open map with none), with its answers in turn.</summary>
        public HeadlessScriptHost Play(string file, string script, string? room, string? who = null, Func<NPC?, BattleOutcome>? fight = null, params int[] answers)
        {
            var map = room != null ? rooms(room) : null;
            map?.ApplyPresence(Story.Has);
            Last = new HeadlessScriptHost(Story, Party, Bag)
            {
                Fight = fight, Map = map, OpenMap = room == null ? Open.Value : null,
                OpenMapNamed = n => n == Name ? Open.Value : null, Region = RegionDatabase.Galar
            };
            foreach (int a in answers) Last.Answers.Enqueue(a);
            var runner = new ScriptRunner(ScriptLibrary.Default, Last);
            runner.Start(ScriptLibrary.Default.Find(script, file) ?? throw new InvalidOperationException($"no script {file}.{script}"),
                who != null && map != null ? map.Everyone.Single(n => n.Id == who) : null);
            runner.RunToEnd();
            Assert.Empty(Last.Problems);
            return Last;
        }

        public HeadlessScriptHost Mustard(Func<NPC?, BattleOutcome>? fight = null, params int[] answers) => Play("MasterDojo", "Mustard", "MasterDojo", "mustard", fight, answers);
        public Pokemon? Holds(string species) => Party.Members.FirstOrDefault(p => p.Species.Name == species);
    }

    private static int Held(Inventory bag, string item) => bag.GetQuantity(ItemDatabase.Get(item)!);

    [Theory]
    [InlineData(1, "klara", "Darkness")]
    [InlineData(2, "avery", "Waters")]
    public void TheIslesStoryRunsFromTheFirstTrialToMustardsLastBattle(int version, string rival, string tower)
    {
        var g = new Game(version, 3);
        string? Next() => Objectives.Current(StoryPastTheRest(g.Story), RegionDatabase.Galar)?.Name;

        // The first trial: three Slowpoke, each a chase and then a battle
        Assert.Equal("galarArmorTrials", Next());
        g.Mustard();
        Assert.Equal(4, g.Count);
        Assert.Equal("galarArmorSlowpoke", Next());
        for (int n = 1; n <= 3; n++)
        {
            Assert.True(g.Story.Has($"FLAG_GALAR_ARMOR_SLOWPOKE_{n}A"));
            g.Play("armor_fields_of_honor", $"Slowpoke{n}", null);
            Assert.False(g.Story.Has($"FLAG_GALAR_ARMOR_SLOWPOKE_{n}A"));
            Assert.True(g.Story.Has($"FLAG_GALAR_ARMOR_SLOWPOKE_{n}B"));
            var met = g.Play("armor_fields_of_honor", $"Slowpoke{n}Again", null);
            Assert.Contains(met.Log, l => l.Contains("Slowpoke-Galar", StringComparison.Ordinal));
            Assert.False(g.Story.Has($"FLAG_GALAR_ARMOR_SLOWPOKE_{n}B"));
        }
        Assert.Equal(5, g.Count);

        // The second: three Max Mushrooms, a jacket for the walk
        Assert.Equal("galarArmorMushrooms", Next());
        Assert.Contains(g.Mustard().Log, l => l == "garment isle_dojo_top");
        Assert.Equal(6, g.Count);
        g.Mustard();
        Assert.Equal(6, g.Count);
        for (int n = 1; n <= 3; n++) g.Play("armor_warm_up_tunnel", $"Mushroom{n}", null);
        Assert.Equal(3, Held(g.Bag, "Max Mushrooms"));
        // One grows a day: picked, it is gone
        g.Play("armor_warm_up_tunnel", "Mushroom1", null);
        Assert.Equal(3, Held(g.Bag, "Max Mushrooms"));

        // The third follows at once: lost it is asked for again, won it gives Kubfu
        var match = g.Mustard(_ => BattleOutcome.Lost);
        Assert.Contains(match.Log, l => l.StartsWith($"battle galar_{rival}_2", StringComparison.Ordinal));
        Assert.Equal(7, g.Count);
        Assert.Equal(0, Held(g.Bag, "Max Mushrooms"));
        Assert.Null(g.Holds("Kubfu"));
        Assert.Equal("galarArmorMatch", Next());
        g.Mustard();
        Assert.Equal(8, g.Count);
        Assert.NotNull(g.Holds("Kubfu"));
        Assert.Contains(g.Holds("Kubfu")!.Moves, m => m.Name == "Close Combat");
        Assert.False(g.Story.Has("FLAG_GALAR_KUBFU_IN_DOJO"));

        // The three sights, each once
        Assert.Equal("galarArmorSights", Next());
        g.Play("armor_soothing_wetlands", "KubfuAtThePool", null);
        g.Play("armor_soothing_wetlands", "KubfuAtThePool", null);
        g.Play("armor_loop_lagoon", "KubfuAtTheLagoon", null);
        Assert.Equal(8, g.Count);
        g.Play("armor_training_lowlands", "KubfuInTheLowlands", null);
        Assert.Equal(9, g.Count);

        // The towers: both open, a cub alone on every floor, one style at the top and both doors shut
        g.Mustard();
        Assert.Equal(10, g.Count);
        Assert.Equal("galarArmorTowers", Next());
        Climb(g, tower);
        Assert.Equal(11, g.Count);
        var bear = g.Holds("Urshifu")!;
        Assert.Equal(tower == "Waters" ? "Urshifu-Rapid-Strike" : null, bear.Form);
        Assert.Equal(tower == "Waters" ? 2 : 1, g.Story.Var("VAR_GALAR_ARMOR_STYLE"));
        Assert.False(g.Story.Has("FLAG_GALAR_ARMOR_DARKNESS_OPEN"));
        Assert.False(g.Story.Has("FLAG_GALAR_ARMOR_WATERS_OPEN"));
        Assert.Equal(0, Held(g.Bag, $"Scroll of {tower}"));

        // The honey: a raid that may be lost, a jar for the pot
        Assert.Equal("galarArmorHoney", Next());
        g.Mustard();
        Assert.Equal(12, g.Count);
        g.Play("armor_honeycalm_island", "Nest", null, fight: _ => BattleOutcome.Lost);
        Assert.Equal(12, g.Count);
        var nest = g.Play("armor_honeycalm_island", "Nest", null, answers: new[] { 0, 2 });
        Assert.Contains(nest.Log, l => l.StartsWith("raidbattle ", StringComparison.Ordinal));
        Assert.Equal(13, g.Count);
        g.Mustard();
        Assert.Equal(14, g.Count);
        Assert.True(bear.GigantamaxFactor);
        Assert.Equal(tower == "Waters" ? "Urshifu-Rapid-Strike-Gmax" : "Urshifu-Single-Strike-Gmax", BattleCore.GigantamaxFormOf(bear));
        Assert.Equal((0, 0), (Held(g.Bag, "Max Mushrooms"), Held(g.Bag, "Max Honey")));

        // The last battle, against an Urshifu of the other style; lost it waits
        Assert.Equal("galarArmorMustard", Next());
        string other = tower == "Waters" ? "darkness" : "waters";
        Assert.Contains(g.Mustard(_ => BattleOutcome.Lost).Log, l => l.StartsWith($"battle galar_mustard_2_{other}", StringComparison.Ordinal));
        Assert.Equal(14, g.Count);
        g.Mustard();
        Assert.Equal(15, g.Count);
        // (and then the line to the Crown Tundra, plan 33 · GL9)
        Assert.Equal("galarTundraTrain", Next());

        // The second cub and the other tower: both styles in one game
        Assert.NotNull(g.Holds("Kubfu"));
        string second = tower == "Waters" ? "Darkness" : "Waters";
        Assert.True(g.Story.Has($"FLAG_GALAR_ARMOR_{second.ToUpperInvariant()}_OPEN"));
        Assert.False(g.Story.Has($"FLAG_GALAR_ARMOR_{tower.ToUpperInvariant()}_OPEN"));
        Climb(g, second);
        Assert.Equal(3, g.Story.Var("VAR_GALAR_ARMOR_STYLE"));
        Assert.Equal(15, g.Count);
        Assert.Equal(2, g.Party.Members.Count(p => p.Species.Name == "Urshifu"));
        Assert.Equal(2, g.Party.Members.Where(p => p.Species.Name == "Urshifu").Select(p => p.Form).Distinct().Count());

        // Zarude, in the forest until it is caught
        Assert.True(g.Story.Has("FLAG_GALAR_ZARUDE_IN_FOREST"));
        g.Play("armor_forest_of_focus", "Zarude", null);
        Assert.True(g.Story.Has("FLAG_GALAR_ZARUDE_IN_FOREST"));
        Assert.True(g.Story.Has("FLAG_DAILY_GALAR_ZARUDE"));
    }

    // A story whose earlier Galar objectives are done, so what is left is the isle's
    private static StoryState StoryPastTheRest(StoryState story)
    {
        story.SetVar("VAR_GALAR_STORY", 47);
        foreach (string done in new[] { "FLAG_GALAR_LEON_TOWER_WON", "FLAG_GALAR_SHIELBERT_BEATEN", "FLAG_GALAR_SORDWARD_BEATEN" }) story.Set(done);
        return story;
    }

    private static void Climb(Game g, string tower)
    {
        string room = "TowerOf" + tower;
        g.Play(room, "OnEnter", room);
        string[] floors = { "FloorOne", "FloorTwo", "FloorThree", "FloorFour" };
        for (int n = 1; n <= 4; n++)
        {
            Assert.True(g.Story.Has($"FLAG_GALAR_TOWER_FLOOR_{n}"), $"floor {n}");
            // Lost, the floor is as it was
            g.Play(room, floors[n - 1], room, $"tower_student_{n}", _ => BattleOutcome.Lost);
            Assert.True(g.Story.Has($"FLAG_GALAR_TOWER_FLOOR_{n}"));
            var fought = g.Play(room, floors[n - 1], room, $"tower_student_{n}");
            Assert.Contains(fought.Log, l => l.Contains("alone Kubfu", StringComparison.Ordinal) && l.Contains("noitems", StringComparison.Ordinal));
            Assert.False(g.Story.Has($"FLAG_GALAR_TOWER_FLOOR_{n}"));
        }
        var top = g.Play(room, "Master", room, "mustard");
        Assert.Contains(top.Log, l => l.StartsWith("evolved Kubfu into Urshifu", StringComparison.Ordinal));
        // Come into again, the hall is empty: its door is shut for good
        g.Play(room, "OnEnter", room);
        Assert.False(g.Story.Has("FLAG_GALAR_TOWER_FLOOR_1"));
    }

    [Fact]
    public void AFloorIsForKubfuAlone()
    {
        var g = new Game(1, 10);
        g.Story.Set("FLAG_GALAR_ARMOR_DARKNESS_OPEN");
        g.Play("TowerOfDarkness", "OnEnter", "TowerOfDarkness");
        var none = g.Play("TowerOfDarkness", "FloorOne", "TowerOfDarkness", "tower_student_1");
        Assert.DoesNotContain(none.Log, l => l.StartsWith("battle", StringComparison.Ordinal));
        var cub = new Pokemon(PokemonDatabase.Get("Kubfu")!, 58, new Random(1));
        g.Party.Add(cub);
        cub.CurrentHP = 0;
        Assert.DoesNotContain(g.Play("TowerOfDarkness", "FloorOne", "TowerOfDarkness", "tower_student_1").Log, l => l.StartsWith("battle", StringComparison.Ordinal));
        cub.CurrentHP = cub.MaxHP;
        Assert.Contains(g.Play("TowerOfDarkness", "FloorOne", "TowerOfDarkness", "tower_student_1").Log, l => l.StartsWith("battle", StringComparison.Ordinal));
    }

    [Fact]
    public void ABowlOfMaxSoupTurnsTheFactorRound()
    {
        var bag = new Inventory();
        Pokemon Mon(string species) => new(PokemonDatabase.Get(species)!, 60, new Random(0));
        var charizard = Mon("Charizard");
        Assert.Equal(SoupAnswer.Nobody, MaxSoup.Ask(null, bag));
        Assert.Equal(SoupAnswer.NoForm, MaxSoup.Ask(Mon("Bidoof"), bag));
        Assert.Equal(SoupAnswer.NoMushrooms, MaxSoup.Ask(charizard, bag));
        bag.AddItem(ItemDatabase.Get("Max Mushrooms")!, 9);
        Assert.Equal(SoupAnswer.Gains, MaxSoup.Ask(charizard, bag));
        MaxSoup.Serve(charizard, bag);
        Assert.True(charizard.GigantamaxFactor);
        Assert.Equal(SoupAnswer.Loses, MaxSoup.Ask(charizard, bag));
        MaxSoup.Serve(charizard, bag);
        Assert.False(charizard.GigantamaxFactor);
        Assert.Equal(3, Held(bag, "Max Mushrooms"));
        // A regional form with none of its own, and an Urshifu's honey
        Assert.Equal(SoupAnswer.NoForm, MaxSoup.Ask(Pokemon.InForm(PokemonDatabase.Get("Meowth")!, "Meowth-Galar", 60, new Random(0)), bag));
        var bear = Mon("Urshifu");
        Assert.Equal(SoupAnswer.WantsHoney, MaxSoup.Ask(bear, bag));
        bag.AddItem(ItemDatabase.Get("Max Honey")!, 1);
        MaxSoup.Serve(bear, bag);
        Assert.True(bear.GigantamaxFactor);
        Assert.Equal((0, 0), (Held(bag, "Max Mushrooms"), Held(bag, "Max Honey")));
    }

    [Fact]
    public void TheCramOMaticsShelvesRiseWithWhatGoesInAndNeverPayForThemselves()
    {
        ItemData I(string name) => ItemDatabase.Get(name) ?? throw new InvalidOperationException(name);
        Assert.Equal(CramOMatic.Shelves.Select(s => s.Worth).OrderBy(w => w), CramOMatic.Shelves.Select(s => s.Worth));
        // Whatever comes out sells for less than the four cost in a shop
        foreach (var shelf in CramOMatic.Shelves.Skip(1))
            foreach (string item in shelf.Items) Assert.True(I(item).Price / 2 < shelf.Worth, item);
        foreach (string item in CramOMatic.Shelves[0].Items) Assert.InRange(I(item).Price, 0, 200);
        foreach (var (four, one) in CramOMatic.Recipes) Assert.True(I(one).Price / 2 < 4 * I(four).Price, one);
        var mushrooms = Enumerable.Repeat(I("Big Mushroom"), 4).ToList();
        Assert.Equal("Max Mushrooms", CramOMatic.Cram(mushrooms, _ => throw new InvalidOperationException("a recipe draws nothing")));
        Assert.Equal(CramOMatic.Shelves[0], CramOMatic.ShelfOf(Enumerable.Repeat(I("Poké Ball"), 4)));

        // The machine by its script: four in and one out, and what was dropped in given back when the player stops short
        var g = new Game(1, 5);
        g.Bag.AddItem(I("Big Mushroom"), 5);
        var host = g.Play("MasterDojo", "Hyde", "MasterDojo", "hyde");
        Assert.Contains("Max Mushrooms", string.Join(" ", host.Transcript.Select(t => t.Text)));
        Assert.Equal((1, 1), (Held(g.Bag, "Big Mushroom"), Held(g.Bag, "Max Mushrooms")));
        g.Bag.RemoveItem(I("Max Mushrooms"), 1);
        g.Play("MasterDojo", "Hyde", "MasterDojo", "hyde");
        Assert.Equal(1, Held(g.Bag, "Big Mushroom"));
    }

    [Fact]
    public void HoneysRepairsTakeWattsAndHerGiftIsGivenOnce()
    {
        var g = new Game(1, 5);
        g.Story.SetVar(ScriptRunner.WattsVariable, 12000);
        g.Play("MasterDojo", "Honey", "MasterDojo", "honey", null, 1, 2);
        var squirtle = g.Holds("Squirtle")!;
        Assert.True(squirtle.GigantamaxFactor);
        Assert.Equal(10, squirtle.Level);
        foreach (int left in new[] { 11500, 10500, 8500, 5500, 500 })
        {
            g.Play("MasterDojo", "Honey", "MasterDojo", "honey", null, 0, 0);
            Assert.Equal(left, g.Story.Var(ScriptRunner.WattsVariable));
        }
        Assert.Equal(5, g.Story.Var("VAR_GALAR_DOJO_WORKS"));
        Assert.Single(g.Party.Members, p => p.Species.Name == "Squirtle");
        // All done: she battles, once a day
        Assert.Contains(g.Play("MasterDojo", "Honey", "MasterDojo", "honey", null, 0, 0).Log, l => l.StartsWith("battle galar_honey_1", StringComparison.Ordinal));
        Assert.DoesNotContain(g.Play("MasterDojo", "Honey", "MasterDojo", "honey", null, 0, 0).Log, l => l.StartsWith("battle", StringComparison.Ordinal));
        // The mushroom bed and the shelf give one thing a day
        g.Play("MasterDojo", "MushroomBed", "MasterDojo");
        g.Play("MasterDojo", "MushroomBed", "MasterDojo");
        Assert.Equal(1, Held(g.Bag, "Max Mushrooms"));
        // The PC stands once it is paid for
        var room = MapDatabase.Fresh()("MasterDojo");
        room.ApplyPresence(g.Story.Has);
        Assert.Contains(room.NPCs, n => n.IsPCTerminal);
    }

    [Fact]
    public void TheWeaverTakesTwigsAndGalarsSlowpokeEvolvesByWhatSheWeaves()
    {
        var g = new Game(1, 3);
        for (int n = 1; n <= 4; n++) { g.Play("armor_forest_of_focus", $"Twigs{n}", null); g.Play("armor_forest_of_focus", $"Twigs{n}", null); }
        Assert.Equal(8, g.Story.Var("VAR_GALAR_TWIGS"));
        g.Play("armor_forest_of_focus", "Weaver", null, answers: 1);
        Assert.Equal(0, Held(g.Bag, "Galarica Wreath"));
        g.Play("armor_forest_of_focus", "Weaver", null, answers: 0);
        Assert.Equal((0, 1), (g.Story.Var("VAR_GALAR_TWIGS"), Held(g.Bag, "Galarica Cuff")));
        g.Story.SetVar("VAR_GALAR_TWIGS", 15);
        g.Play("armor_forest_of_focus", "Weaver", null, answers: 1);
        Assert.Equal(1, Held(g.Bag, "Galarica Wreath"));
        foreach (var (item, into) in new[] { ("Galarica Cuff", "Slowbro-Galar"), ("Galarica Wreath", "Slowking-Galar") })
        {
            var slowpoke = Pokemon.InForm(PokemonDatabase.Get("Slowpoke")!, "Slowpoke-Galar", 60, new Random(0));
            var context = new EvolutionContext { Party = g.Party, Bag = g.Bag, Item = ItemDatabase.Get(item) };
            Evolution.Evolve(slowpoke, Evolution.Find(slowpoke, EvolutionTrigger.UseItem, context)!, context);
            Assert.Equal(into, slowpoke.Form);
        }
    }

    [Fact]
    public void EachDenOfTheIsleHoldsItsOwnPokedexAtTheIslesLevels()
    {
        var map = Open.Value;
        var triggers = map.Triggers.Where(t => t.Name.StartsWith("den_", StringComparison.Ordinal)).ToList();
        Assert.Equal(7, triggers.Count);
        foreach (var t in triggers)
        {
            var den = Raids.DenOfTrigger(t.Name);
            Assert.NotNull(den);
            Assert.Equal(den!.Area, map.AreaAt(OpenPos.FromMetres(t.Shape.Base.MetresX, 3, t.Shape.Base.MetresZ))!.Key);
            Assert.False(Raids.IsOpen(den, _ => false));
            foreach (var row in den.Rows)
                Assert.True((PokemonDatabase.Get(row.Species) ?? PokemonDatabase.SpeciesOfForm(row.Species))!.DexNumbers!.ContainsKey("isle-of-armor"), row.Species);
            for (uint day = 0; day < 40; day++) Assert.InRange(Raids.Today(den, day, 1, 8).Level, 58, 64);
        }
    }

    [Fact]
    public void MustardsLastTeamGigantamaxesAndHisCubsKnowTheirTowers()
    {
        foreach (var (id, form) in new[] { ("galar_mustard_2_darkness", (string?)null), ("galar_mustard_2_waters", "Urshifu-Rapid-Strike") })
        {
            var record = TrainerDatabase.Get(id, "galar")!;
            Assert.True(record.DynamaxBand);
            var bear = TrainerDatabase.PartyOf(record).Members.Last();
            Assert.Equal("Urshifu", bear.Species.Name);
            Assert.Equal(form, bear.Form);
            Assert.True(bear.GigantamaxFactor);
            Assert.NotNull(BattleCore.GigantamaxFormOf(bear));
        }
        // Every opponent of a floor is one Pokémon, no stronger than the cub given
        foreach (string tower in new[] { "darkness", "waters" })
            for (int n = 1; n <= 4; n++)
                Assert.InRange(Assert.Single(TrainerDatabase.Get($"galar_tower_{tower}_{n}", "galar")!.Party).Level, 55, 58);
    }

    [Fact]
    public void KubfusSightsPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script) in new[] { ("armor_soothing_wetlands", "KubfuAtThePool"), ("armor_loop_lagoon", "KubfuAtTheLagoon"), ("armor_training_lowlands", "KubfuInTheLowlands"), ("armor_forest_of_focus", "Zarude") })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Galar, OpenMap = Open.Value, OpenMapNamed = n => n == Name ? Open.Value : null };
                host.Story.SetVar("VAR_GALAR_ARMOR", 8);
                host.Story.SetVar("VAR_GALAR_KUBFU_SIGHTS", 2);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Kubfu")!, 58, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()));
            }
            Assert.Equal(ends[0], ends[1]);
        }
    }
}
