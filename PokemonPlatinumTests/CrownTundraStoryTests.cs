using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Crown Tundra's legends (plan 33 · GL9, its second session; <c>docs/mechanics/rulings.md</c>, "The Crown Tundra's
/// legends" and "The Max Lair"): Calyrex and its steeds, the four temples and their titans, the three birds, the three swords
/// and Keldeo, Spiritomb, the dens, the tundra's Pokédex, and the Max Lair's Dynamax Adventures, played headless.
/// </summary>
public class CrownTundraStoryTests
{
    private static Region Region => RegionDatabase.Get(RegionDatabase.Galar)!;
    private static readonly Held<Dictionary<string, OpenMap>> Maps = new(() => OpenRegions.Load(RegionDatabase.Get(RegionDatabase.Galar)!).ToDictionary(m => m.Name));

    private sealed class Game
    {
        public readonly StoryState Story = new();
        public readonly Party Party = new();
        public readonly Inventory Bag = new();
        private readonly Func<string, Map> rooms = MapDatabase.Fresh();

        public Game()
        {
            Story.Set("GalarHallOfFame");
            Story.SetVar("VAR_GALAR_VERSION", 1);
            Story.SetVar("VAR_GALAR_TUNDRA", 3);
            Party.Add(new Pokemon(PokemonDatabase.Get("Rillaboom")!, 80, new Random(0)));
        }

        public int King => Story.Var("VAR_GALAR_CALYREX");

        public HeadlessScriptHost Play(string file, string script, string? who = null, Func<NPC?, BattleOutcome>? fight = null, string open = "CrownTundra", Action<HeadlessScriptHost>? before = null, bool hurry = false, params int[] answers)
        {
            bool room = OpenRegions.MapOfArea(file) == null;
            var map = room ? rooms(file) : null;
            map?.ApplyPresence(Story.Has);
            var host = new HeadlessScriptHost(Story, Party, Bag)
            {
                Fight = fight, Map = map, OpenMap = room ? null : Maps.Value[open], OpenMapNamed = n => Maps.Value.GetValueOrDefault(n), Region = RegionDatabase.Galar
            };
            before?.Invoke(host);
            foreach (int a in answers) host.Answers.Enqueue(a);
            var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
            runner.Start(ScriptLibrary.Default.Find(script, file) ?? throw new InvalidOperationException($"no script {file}.{script}"),
                who != null && map != null ? map.Everyone.Single(n => n.Id == who) : null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }

        public Pokemon? Holds(string species) => Party.Members.FirstOrDefault(p => p.Species.Name == species);
        public int Count(string item) => Bag.GetQuantity(ItemDatabase.Get(item)!);
    }

    private static BattleOutcome Catch(NPC? _) => BattleOutcome.Caught;

    [Theory]
    [InlineData(1, "Glastrier", "Spectrier", "Calyrex-Ice", "Glacial Lance")]
    [InlineData(2, "Spectrier", "Glastrier", "Calyrex-Shadow", "Astral Barrage")]
    public void TheKingsStoryRunsFromTheBreadBoardToTheShrineAndBothSteedsAreHad(int field, string steed, string other, string rider, string move)
    {
        var g = new Game();
        string? Next() => Objectives.Current(Past(g.Story), RegionDatabase.Galar)?.Name;
        Assert.Equal("galarTundraCrown", Next());
        // Peony knows of no crown until the king has been seen without one
        g.Play("Freezington_PeonysLodge", "Peony");
        g.Play("Freezington_PeonysLodge", "Peony");
        Assert.Equal(0, g.King);
        g.Play("tundra_freezington", "TheKing");
        g.Play("Freezington_PeonysLodge", "Peony");
        Assert.Equal(1, g.King);
        // The trial can't be lost: it is a few turns, and the king's answer is the same
        var trial = g.Play("tundra_freezington", "TheKing", fight: _ => BattleOutcome.Lost);
        Assert.Contains(trial.Log, l => l.StartsWith("wildbattle Calyrex 80", StringComparison.Ordinal) && l.Contains("hidelevel", StringComparison.Ordinal));
        Assert.Equal(2, g.King);
        Assert.Null(g.Holds("Calyrex"));
        Assert.True(g.Story.Has("FLAG_GALAR_CALYREX_IN_SQUARE"));
        Assert.False(g.Story.Has("FLAG_GALAR_PEONY_IN_SQUARE"));
        Assert.Equal("galarTundraKing", Next());
        g.Play("tundra_freezington", "Calyrex");
        g.Play("Freezington_MayorsHouse", "MayorsWife", "mayors_wife");
        g.Play("Freezington_MayorsHouse", "Mayor", "freezington_mayor");
        Assert.Equal(3, g.King);
        Assert.Equal("galarTundraSeeds", Next());
        // A no sows nothing; the field sown says which steed comes, and the other field stays bare
        (string File, string Script) here = field == 1 ? ("tundra_snowslide_slope", "TheIcyField") : ("tundra_old_cemetery", "TheDarkField");
        (string File, string Script) there = field == 1 ? ("tundra_old_cemetery", "TheDarkField") : ("tundra_snowslide_slope", "TheIcyField");
        g.Play(here.File, here.Script, answers: 1);
        Assert.Equal(3, g.King);
        g.Play(here.File, here.Script);
        Assert.Equal((4, field), (g.King, g.Story.Var("VAR_GALAR_CALYREX_STEED")));
        int bare = g.Story.Revision;
        g.Play(there.File, there.Script);
        g.Play(here.File, here.Script);
        Assert.Equal(bare, g.Story.Revision);
        // The steed comes to the square, and can't be caught there
        Assert.Equal("galarTundraSteed", Next());
        var square = g.Play("tundra_freezington", "Calyrex", fight: Catch);
        Assert.Contains(square.Log, l => l.StartsWith($"wildbattle {steed} 75", StringComparison.Ordinal));
        Assert.Null(g.Holds(steed));
        Assert.Equal(5, g.King);
        Assert.False(g.Story.Has("FLAG_GALAR_CALYREX_IN_SQUARE"));
        Assert.False(g.Story.Has($"FLAG_GALAR_{steed.ToUpperInvariant()}_IN_SQUARE"));
        // The reins, and before them the king only shows what it wants
        Assert.Equal("galarTundraReins", Next());
        g.Play("tundra_crown_shrine", "TheEmptySeat");
        Assert.Equal(5, g.King);
        g.Play("Freezington_MayorsHouse", "MayorsWife", "mayors_wife");
        Assert.Equal((6, 1), (g.King, g.Count("Reins of Unity")));
        // The shrine: beaten and not caught it waits, on the same steed, with the scene played once
        Assert.Equal("galarTundraShrine", Next());
        var first = g.Play("tundra_crown_shrine", "TheEmptySeat");
        Assert.Contains(first.Log, l => l.Contains("80 nofleeing", StringComparison.Ordinal));
        Assert.Equal(6, g.King);
        Assert.True(g.Story.Has(field == 1 ? "FLAG_GALAR_ICE_RIDER_AT_SHRINE" : "FLAG_GALAR_SHADOW_RIDER_AT_SHRINE"));
        Assert.False(g.Story.Has("FLAG_GALAR_CALYREX_AT_SHRINE"));
        var again = g.Play("tundra_crown_shrine", "TheEmptySeat", fight: Catch);
        Assert.True(again.Transcript.Count < first.Transcript.Count);
        Assert.Equal(7, g.King);
        Assert.False(g.Story.Has("FLAG_GALAR_ICE_RIDER_AT_SHRINE") || g.Story.Has("FLAG_GALAR_SHADOW_RIDER_AT_SHRINE"));
        // Caught riding, with its steed under it: the reins part the two, each a Pokémon of its own
        var king = g.Holds("Calyrex")!;
        Assert.Equal(rider, king.Form);
        Assert.True(king.Knows(move));
        Assert.Equal((steed, 75), (king.FusedWith!.Species.Name, king.FusedWith.Level));
        var reins = ItemDatabase.Get("Reins of Unity")!;
        Assert.True(FormChanges.Apply(reins, king, g.Party).Applied);
        Assert.Null(king.Form);
        Assert.False(king.Knows(move));
        Assert.NotNull(g.Holds(steed));
        Assert.True(FormChanges.WouldHelp(reins, king, g.Party));
        // The other steed: a second packet, the other field, and a wild battle that may be tried again tomorrow
        g.Play("Freezington_MayorsHouse", "Mayor", "freezington_mayor");
        Assert.True(g.Story.Has("FLAG_GALAR_SECOND_SEEDS"));
        int sown = g.Story.Revision;
        g.Play(here.File, here.Script);
        Assert.Equal(sown, g.Story.Revision);
        g.Play(there.File, there.Script);
        Assert.True(g.Story.Has($"FLAG_GALAR_{other.ToUpperInvariant()}_IN_FIELD"));
        g.Play(there.File, other);
        Assert.True(g.Story.Has("FLAG_DAILY_GALAR_SECOND_STEED") && g.Story.Has($"FLAG_GALAR_{other.ToUpperInvariant()}_IN_FIELD"));
        g.Play(there.File, other, fight: Catch);
        Assert.NotNull(g.Holds(other));
        Assert.False(g.Story.Has($"FLAG_GALAR_{other.ToUpperInvariant()}_IN_FIELD"));
    }

    // A story whose earlier Galar objectives are done, so what is left is the tundra's
    private static StoryState Past(StoryState story)
    {
        story.SetVar("VAR_GALAR_STORY", 47);
        story.SetVar("VAR_GALAR_ARMOR", 15);
        foreach (string done in new[] { "FLAG_GALAR_LEON_TOWER_WON", "FLAG_GALAR_SHIELBERT_BEATEN", "FLAG_GALAR_SORDWARD_BEATEN" }) story.Set(done);
        return story;
    }

    [Fact]
    public void EachTempleOpensForWhatIsWrittenOverIt()
    {
        var g = new Game();
        // Rock: the stone that never changes, in the bag or held
        g.Play("tundra_giants_bed", "TheRockTemple");
        Assert.False(g.Story.Has("FLAG_GALAR_ROCK_TEMPLE_OPEN"));
        g.Party.Members[0].HeldItem = ItemDatabase.Get("Everstone");
        g.Play("tundra_giants_bed", "TheRockTemple");
        Assert.True(g.Story.Has("FLAG_GALAR_ROCK_TEMPLE_OPEN"));
        // Ice: the one who comes first; one further back isn't it
        g.Party.Add(new Pokemon(PokemonDatabase.Get("Cryogonal")!, 60, new Random(1)));
        g.Play("tundra_frostpoint_field", "TheTemple");
        Assert.False(g.Story.Has("FLAG_GALAR_ICE_TEMPLE_OPEN"));
        var lead = g.Party.Members[0];
        g.Party.Remove(lead);
        g.Party.Add(lead);
        g.Play("tundra_frostpoint_field", "TheTemple");
        Assert.True(g.Story.Has("FLAG_GALAR_ICE_TEMPLE_OPEN"));
        // Iron: three, a breath, and three
        foreach (int wrong in new[] { 0, 1, 3 }) g.Play("tundra_three_point_pass", "TheTemple", answers: wrong);
        Assert.False(g.Story.Has("FLAG_GALAR_IRON_TEMPLE_OPEN"));
        g.Play("tundra_three_point_pass", "TheTemple", answers: 2);
        Assert.True(g.Story.Has("FLAG_GALAR_IRON_TEMPLE_OPEN"));

        // Each titan waits in its hall: beaten it's back tomorrow, caught it's gone
        foreach (var (room, titan) in new[] { ("RockPeakRuins", "Regirock"), ("IcebergRuins", "Regice"), ("IronRuins", "Registeel") })
        {
            string id = titan.ToLowerInvariant() + "_hall", up = titan.ToUpperInvariant();
            Assert.True(g.Story.Has($"FLAG_GALAR_{up}_WAITS"));
            g.Play(room, "Titan", id);
            Assert.True(g.Story.Has($"FLAG_DAILY_GALAR_TUNDRA_{up}"));
            Assert.False(g.Story.Has($"FLAG_GALAR_TUNDRA_{up}"));
            g.Play(room, "Titan", id, fight: Catch);
            Assert.Equal(70, g.Holds(titan)!.Level);
            Assert.False(g.Story.Has($"FLAG_GALAR_{up}_WAITS"));
            // The door of two colours wants all three
            g.Play("tundra_giants_bed", "TheSplitTemple");
            Assert.Equal(titan == "Registeel", g.Story.Has("FLAG_GALAR_SPLIT_TEMPLE_OPEN"));
        }

        // One answers, and the other only once it has gone along with somebody: both in one game
        g.Play("SplitDecisionRuins", "Lights", answers: 2);
        Assert.False(g.Story.Has("FLAG_GALAR_SPLIT_CHOSEN"));
        g.Play("SplitDecisionRuins", "Lights", answers: 1);
        Assert.True(g.Story.Has("FLAG_GALAR_REGIDRAGO_ANSWERS"));
        Assert.False(g.Story.Has("FLAG_GALAR_REGIELEKI_ANSWERS"));
        g.Play("SplitDecisionRuins", "Regidrago", "regidrago_hall");
        g.Play("SplitDecisionRuins", "Lights", answers: 0);
        Assert.False(g.Story.Has("FLAG_GALAR_REGIELEKI_ANSWERS"));
        g.Play("SplitDecisionRuins", "Regidrago", "regidrago_hall", fight: Catch);
        g.Play("SplitDecisionRuins", "Lights");
        Assert.True(g.Story.Has("FLAG_GALAR_REGIELEKI_ANSWERS"));
        g.Play("SplitDecisionRuins", "Regieleki", "regieleki_hall", fight: Catch);
        Assert.NotNull(g.Holds("Regidrago") ?? g.Holds("Regieleki"));
        int quiet = g.Story.Revision;
        g.Play("SplitDecisionRuins", "Lights");
        Assert.Equal(quiet, g.Story.Revision);
    }

    [Fact]
    public void TheThreeBirdsPartAndEachIsMetInItsOwnLandInItsOwnWay()
    {
        var g = new Game();
        g.Story.SetVar("VAR_GALAR_TUNDRA", 2);
        int before = g.Story.Revision;
        g.Play("tundra_dyna_tree_hill", "TheRedTree");
        g.Play("tundra_frostpoint_field", "ThreeOfIt");
        Assert.Equal(before, g.Story.Revision);
        g.Story.SetVar("VAR_GALAR_TUNDRA", 3);
        g.Play("tundra_dyna_tree_hill", "TheRedTree");
        Assert.True(g.Story.Has("FLAG_GALAR_BIRDS_PARTED"));
        Assert.False(g.Story.Has("FLAG_GALAR_BIRDS_AT_TREE"));

        // Articuno: only the one the shadow is under is there
        g.Play("tundra_frostpoint_field", "ThreeOfIt", before: h => h.Rolls.Enqueue(1));
        Assert.Equal(1, g.Story.Var("VAR_GALAR_ARTICUNO_TRUE"));
        var wrong = g.Play("tundra_frostpoint_field", "ArticunoWest", before: h => h.Rolls.Enqueue(2));
        Assert.DoesNotContain(wrong.Log, l => l.StartsWith("wildbattle", StringComparison.Ordinal));
        Assert.Equal(2, g.Story.Var("VAR_GALAR_ARTICUNO_TRUE"));
        g.Play("tundra_frostpoint_field", "ArticunoEast");
        Assert.True(g.Story.Has("FLAG_DAILY_GALAR_ARTICUNO") && g.Story.Has("FLAG_GALAR_ARTICUNO_FOUND"));
        g.Story.Unset("FLAG_DAILY_GALAR_ARTICUNO");
        g.Play("tundra_frostpoint_field", "ArticunoEast", fight: Catch);
        Assert.Equal("Articuno-Galar", g.Holds("Articuno")!.Form);
        Assert.False(g.Story.Has("FLAG_GALAR_ARTICUNO_FOUND"));

        // Zapdos: twice off, and then it stands; not caught, it's back at its first place
        const string fields = "wild_area_rolling_fields";
        for (int round = 0; round < 2; round++)
        {
            Assert.True(g.Story.Has("FLAG_GALAR_ZAPDOS_RUN_1"));
            g.Play(fields, "ZapdosFirst", open: "Galar");
            g.Play(fields, "ZapdosSecond", open: "Galar");
            Assert.True(g.Story.Has("FLAG_GALAR_ZAPDOS_RUN_3"));
            g.Play(fields, "ZapdosThird", open: "Galar", fight: round == 0 ? null : Catch);
        }
        Assert.Equal("Zapdos-Galar", g.Holds("Zapdos")!.Form);
        Assert.False(g.Story.Has("FLAG_GALAR_ZAPDOS_RUN_1") || g.Story.Has("FLAG_GALAR_ZAPDOS_RUN_3"));

        // Moltres: only for somebody who stands still
        const string desert = "armor_potbottom_desert";
        foreach (int no in new[] { 0, 1, 3 }) Assert.DoesNotContain(g.Play(desert, "Moltres", open: "IsleOfArmor", answers: no).Log, l => l.StartsWith("wildbattle", StringComparison.Ordinal));
        g.Play(desert, "Moltres", open: "IsleOfArmor", fight: Catch, answers: 2);
        Assert.Equal("Moltres-Galar", g.Holds("Moltres")!.Form);
        Assert.True(Objectives.Find("galarTundraBirds")!.Done(g.Story));
    }

    [Fact]
    public void NinePrintsLeadToTheThreeSwordsAndTheThreeToKeldeo()
    {
        var g = new Game();
        var prints = new Dictionary<string, (string File, string Script)[]>
        {
            ["Cobalion"] = new[] { ("tundra_frostpoint_field", "TracksBlue1"), ("tundra_snowslide_slope", "TracksBlue2"), ("tundra_slippery_slope", "TracksBlue3") },
            ["Terrakion"] = new[] { ("tundra_giants_foot", "TracksBrown1"), ("tundra_roaring_sea_caves", "TracksBrown2"), ("tundra_lakeside_cave", "TracksBrown3") },
            ["Virizion"] = new[] { ("tundra_giants_bed", "TracksGreen1"), ("tundra_giants_bed", "TracksGreen2"), ("tundra_old_cemetery", "TracksGreen3") }
        };
        var stands = new Dictionary<string, string> { ["Cobalion"] = "tundra_frostpoint_field", ["Terrakion"] = "tundra_lakeside_cave", ["Virizion"] = "tundra_giants_bed" };
        foreach (var (sword, three) in prints)
        {
            string found = $"FLAG_GALAR_{sword.ToUpperInvariant()}_FOUND";
            foreach (var (file, script) in three)
            {
                Assert.False(g.Story.Has(found));
                g.Play(file, script);
                g.Play(file, script);
            }
            Assert.Equal(3, g.Story.Var($"VAR_GALAR_TRACKS_{sword.ToUpperInvariant()}"));
            Assert.True(g.Story.Has(found));
            g.Play(stands[sword], sword);
            Assert.True(g.Story.Has($"FLAG_DAILY_GALAR_{sword.ToUpperInvariant()}"));
            Assert.False(g.Story.Has("FLAG_GALAR_KELDEO_FOUND"));
            g.Play(stands[sword], sword, fight: Catch);
            Assert.NotNull(g.Holds(sword));
        }
        Assert.True(g.Story.Has("FLAG_GALAR_KELDEO_FOUND"));
        g.Play("tundra_ballimere_lake", "Keldeo", fight: Catch);
        Assert.Equal(65, g.Holds("Keldeo")!.Level);
        Assert.False(g.Story.Has("FLAG_GALAR_KELDEO_FOUND"));
    }

    [Fact]
    public void TheSmallGraveTalksAfterDarkUntilItsTenantIsCaught()
    {
        var g = new Game();
        bool Fought(HeadlessScriptHost h) => h.Log.Any(l => l.StartsWith("wildbattle Spiritomb", StringComparison.Ordinal));
        Assert.False(Fought(g.Play("tundra_old_cemetery", "TheSmallGrave", before: h => h.TimeOfDay = TimeOfDay.Day)));
        Assert.True(Fought(g.Play("tundra_old_cemetery", "TheSmallGrave", before: h => h.TimeOfDay = TimeOfDay.Night)));
        Assert.False(Fought(g.Play("tundra_old_cemetery", "TheSmallGrave", before: h => h.TimeOfDay = TimeOfDay.Night)));
        g.Story.Unset("FLAG_DAILY_GALAR_SPIRITOMB");
        Assert.True(Fought(g.Play("tundra_old_cemetery", "TheSmallGrave", before: h => h.TimeOfDay = TimeOfDay.LateNight, fight: Catch)));
        Assert.True(g.Story.Has("FLAG_GALAR_TUNDRA_SPIRITOMB"));
    }

    [Fact]
    public void SixDensHoldTheTundrasOwnPokemonAndEachHasItsPlace()
    {
        var map = Maps.Value["CrownTundra"];
        var dens = Raids.Galar.Dens.Where(d => d.Area.StartsWith("tundra_", StringComparison.Ordinal)).ToList();
        Assert.Equal(6, dens.Count);
        foreach (var den in dens)
        {
            Assert.Equal("GalarHallOfFame", den.Opens);
            var trigger = map.Triggers.Single(t => Raids.DenOfTrigger(t.Name)?.Id == den.Id);
            Assert.NotNull(ScriptLibrary.Default.Find(trigger.Script, den.Area));
            foreach (var row in den.Rows) Assert.True(PokemonDatabase.Get(row.Species)!.DexNumbers!.ContainsKey("crown-tundra"), row.Species);
        }
    }

    [Fact]
    public void ThePokedexIsPeonysToGiveAndEverySpeciesOfItCanBeHadInGalar()
    {
        const string tundra = "crown-tundra";
        var pokedex = new Pokedex();
        var g = new Game();
        pokedex.Enter(Region);
        pokedex.EnterLater(Region, g.Story.Has);
        Assert.DoesNotContain(tundra, pokedex.Dexes);
        // A save that heard the legends before there were pages is given them by the next word with him
        g.Play("Freezington_PeonysLodge", "Peony");
        Assert.True(g.Story.Has("FLAG_GALAR_TUNDRA_POKEDEX"));
        pokedex.EnterLater(Region, g.Story.Has);
        Assert.Single(pokedex.Dexes, d => d == tundra);
        Assert.Equal(210, Pokedex.Entries(tundra).Count);
        Assert.Equal(RegionDatabase.Galar, Pokedex.RegionOf(tundra)!.Id);
        foreach (string path in new[] { "mode", "modeName", "diploma", "diploma.line" })
            Assert.NotEqual($"pokedex.{path}.crowntundra", Text.Of($"pokedex.{path}.crowntundra"));
        Assert.Equal(new[] { tundra }, Pokedex.DiplomaDexes(tundra));
        Assert.Equal(new[] { "galar" }, Pokedex.DiplomaDexes("Galar"));
        var problems = RegionSpeciesCheck.Problems(SpeciesSources.Of(RegionDatabase.Galar), Pokedex.Entries(tundra).Select(e => e.Species.Name).ToList(), new Dictionary<string, string>());
        Assert.True(problems.Count == 0, string.Join("\n", problems));
    }

    // ---------------------------------------------------------------- the Max Lair

    [Fact]
    public void TheLairsFileNamesSpeciesOfTheGamesAndNoLegendIsLent()
    {
        var lair = DynamaxAdventure.Lair;
        Assert.Equal(lair.Rentals.Count, lair.Rentals.Distinct().Count());
        Assert.Equal(lair.Legends.Count, lair.Legends.Distinct().Count());
        Assert.True(lair.Rentals.Count >= 24);
        Assert.All(lair.Rentals, s => Assert.False(PokemonDatabase.Get(s)!.Legendary || PokemonDatabase.Get(s)!.Mythical, s));
        Assert.All(lair.Legends, s => Assert.NotNull(PokemonDatabase.Get(s)));
        // The first is Peonia's; then one a day and an adventure, never one that has gone home while others are left
        Assert.Equal("Suicune", DynamaxAdventure.LegendToday(5, 0, _ => false));
        var kept = new HashSet<string>();
        for (uint day = 0; day < 40; day++)
        {
            string legend = DynamaxAdventure.LegendToday(day, 3, kept.Contains);
            Assert.Equal(legend, DynamaxAdventure.LegendToday(day, 3, kept.Contains));
            Assert.True(kept.Add(DynamaxAdventure.LegendFlag(legend)), legend);
        }
        Assert.NotNull(DynamaxAdventure.LegendToday(1, 9, _ => true));
    }

    [Fact]
    public void AnAdventureIsThreeDensAndTheLegendAndOneOfTheHaulIsKept()
    {
        var g = new Game();
        g.Story.Set("FLAG_GALAR_PEONIA_AT_LAIR");
        g.Play("tundra_slippery_slope", "Peonia");
        Assert.True(g.Story.Has("FLAG_GALAR_MAX_LAIR_OPEN") && g.Story.Has("FLAG_GALAR_PEONIA_IN_LAIR"));
        // Not yet; then down with Peonia: the second of three, the right den, a swap, and the legend kept
        g.Play("MaxLair", "Desk", "lair_desk", answers: 1);
        Assert.Equal(0, g.Story.Var("VAR_GALAR_LAIR_BEGUN"));
        var down = g.Play("MaxLair", "Desk", "lair_desk", answers: new[] { 0, 1, 1, 0, 0, 1, 1, 1, 0 });
        var raids = down.Log.Where(l => l.StartsWith("adventurebattle", StringComparison.Ordinal)).ToList();
        Assert.Equal(4, raids.Count);
        Assert.All(raids, r => Assert.Contains("Peonia:", r));
        Assert.Contains(" Suicune 70 4 stars", raids[3]);
        // (swapped: the second raid is fought with what the first caught)
        Assert.Equal(raids[0].Split(' ')[2], raids[1].Split(' ')[1]);
        Assert.Equal((12, 1), (g.Story.Var("VAR_GALAR_DYNITE"), g.Story.Var("VAR_GALAR_LAIR_BEGUN")));
        Assert.Equal(70, g.Holds("Suicune")!.Level);
        Assert.Equal(2, g.Party.Count);
        Assert.True(g.Story.Has("FLAG_GALAR_LAIR_SUICUNE"));

        // Thrown out of the first den there's nothing to keep; out of the second, one
        g.Play("MaxLair", "Desk", "lair_desk", fight: _ => BattleOutcome.Lost);
        Assert.Equal((12, 2), (g.Story.Var("VAR_GALAR_DYNITE"), g.Party.Count));
        int fights = 0;
        g.Play("MaxLair", "Desk", "lair_desk", fight: _ => fights++ == 0 ? BattleOutcome.Won : BattleOutcome.Lost);
        Assert.Equal((14, 3), (g.Story.Var("VAR_GALAR_DYNITE"), g.Party.Count));
        Assert.Equal(65, g.Party.Members[2].Level);
        // The trader: a stone for four, and nothing for somebody short
        g.Play("MaxLair", "Trader", "dynite_trader", answers: 2);
        Assert.Equal((10, 1), (g.Story.Var("VAR_GALAR_DYNITE"), g.Count("Dusk Stone")));
        g.Play("MaxLair", "Trader", "dynite_trader", answers: new[] { 5, 5, 4 });
        Assert.Equal((10, 0), (g.Story.Var("VAR_GALAR_DYNITE"), g.Count("Ability Patch")));
    }

    [Fact]
    public void WhatARaidLeavesOfTheOneInHandStaysAndARestGivesHalfBack()
    {
        var way = new DynamaxAdventure("Mewtwo", new Random(3), withPeonia: false);
        Assert.Equal(3, way.Offered.Distinct().Count());
        Assert.Equal(3, way.Raiders.Select(r => r.Name).Distinct().Count());
        way.Take(0);
        Assert.True(way.GoOn());
        Assert.Equal(2, way.Ways.Distinct().Count());
        way.Enter(0);
        var hand = way.Team!.Members[0];
        hand.CurrentHP = 1;
        way.Fought(true);
        way.Rest();
        Assert.Equal(1 + hand.MaxHP / 2, hand.CurrentHP);
        hand.CurrentHP = 0;
        way.Rest();
        Assert.Equal(hand.MaxHP / 2, hand.CurrentHP);
        Assert.False(hand.IsFainted);
        way.GoOn();
        way.Enter(1);
        way.Fought(false);
        Assert.False(way.GoOn());
        Assert.Equal((1, DynamaxAdventure.OrePerRaid), (way.Haul.Count, way.Ore));
    }

    /// <summary>
    /// The lair's raids by the rules themselves: the one lent plays by the trainer AI, as a player who does nothing clever, and
    /// the way down is not hopeless.
    /// </summary>
    [Fact]
    public void TheWayDownIsWonOftenEnough()
    {
        int fought = 0, won = 0;
        const int tries = 6;
        for (int seed = 0; seed < tries; seed++)
        {
            var way = new DynamaxAdventure(DynamaxAdventure.Lair.Legends[seed % DynamaxAdventure.Lair.Legends.Count], new Random(seed), withPeonia: false);
            way.Take(seed % 3);
            while (way.GoOn())
            {
                way.Enter(0);
                fought++;
                way.Fought(Fight(way, seed));
                way.Rest();
            }
            won += way.Won;
        }
        // (a few ways down alone, since a raid is a long battle: three raids in five at the least)
        Assert.True(won >= tries && won * 5 >= fought * 3, $"{won} of {fought} raids won in {tries} adventures");
        TestContext.Current.TestOutputHelper?.WriteLine($"{won} of {fought} raids won in {tries} adventures");
    }

    private static bool Fight(DynamaxAdventure way, int seed)
    {
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = way.Team!, WildPokemon = { way.Boss! }, Format = PokemonPlatinumEngine.Battle.BattleFormat.Raid, Raid = way.Terms, Frontier = true,
            DynamaxBand = true, Rules = Ruleset.Modern, Random = new BattleRandom((uint)(seed * 7 + way.Won + 1)), PlayerController = TrainerAi.Instance,
            PlayerTrainer = new Trainer { Id = "reference", Name = "Reference", Ai = PokemonPlatinumEngine.Battle.Sim.Ai.AiFlags.Basic | PokemonPlatinumEngine.Battle.Sim.Ai.AiFlags.EvalAttack | PokemonPlatinumEngine.Battle.Sim.Ai.AiFlags.Expert }
        });
        core.Start();
        Assert.NotEqual(PokemonPlatinumEngine.Battle.BattleResult.None, core.Result);
        return core.Result == PokemonPlatinumEngine.Battle.BattleResult.PlayerVictory;
    }

    // ---------------------------------------------------------------- the scenes, played and skipped

    [Theory]
    [InlineData("tundra_freezington", "TheKing", "VAR_GALAR_CALYREX", 1)]
    [InlineData("tundra_freezington", "Calyrex", "VAR_GALAR_CALYREX", 4)]
    [InlineData("tundra_crown_shrine", "TheEmptySeat", "VAR_GALAR_CALYREX", 6)]
    [InlineData("tundra_dyna_tree_hill", "TheRedTree", "VAR_GALAR_TUNDRA", 3)]
    [InlineData("armor_potbottom_desert", "Moltres", "VAR_GALAR_TUNDRA", 3)]
    public void EveryOpenSceneOfTheLegendsPlayedAndSkippedLeavesTheSame(string file, string script, string variable, int value)
    {
        foreach (int steed in new[] { 1, 2 })
            foreach (var outcome in new[] { BattleOutcome.Won, BattleOutcome.Caught })
            {
                var ends = new List<string>();
                foreach (bool hurry in new[] { false, true })
                {
                    var g = new Game();
                    g.Story.SetVar("VAR_GALAR_CALYREX_STEED", steed);
                    g.Story.SetVar(variable, value);
                    var host = g.Play(file, script, fight: _ => outcome, hurry: hurry, open: file.StartsWith("armor", StringComparison.Ordinal) ? "IsleOfArmor" : "CrownTundra", answers: 2);
                    ends.Add(System.Text.Json.JsonSerializer.Serialize(g.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value))
                        + "|" + string.Join(",", g.Party.Members.Select(p => p.Species.Name)));
                }
                Assert.Equal(ends[0], ends[1]);
            }
    }
}
