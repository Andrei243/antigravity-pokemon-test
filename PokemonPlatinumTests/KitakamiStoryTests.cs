using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Kitakami's tale (plan 34 · PD10, its second session; <c>docs/mechanics/rulings.md</c>, "Kitakami's tale"): the walk of
/// the three boards, the Festival of Masks, the mask mended, the three woken and beaten in any order, Kieran's last
/// battle, Ogerpon's trial and catch, the photographer's bear, played headless from count 4 to 16; and the valley's
/// Pokédex, its Town Map, Fly and its place on the area page.
/// </summary>
public class KitakamiStoryTests
{
    private const string Name = "Kitakami";
    private static Region Region => RegionDatabase.Get(RegionDatabase.Paldea)!;
    private static readonly Held<Dictionary<string, OpenMap>> Maps = new(() => OpenRegions.Load(Region).ToDictionary(m => m.Name));
    private static OpenMap Valley => Maps.Value[Name];

    private sealed class Game
    {
        public readonly StoryState Story = new();
        public readonly Party Party = new();
        public readonly Inventory Bag = new();
        public RunRules Rules = RunRules.Normal;
        private readonly Func<string, Map> rooms = MapDatabase.Fresh();

        public Game(int count)
        {
            Story.Set("PaldeaHallOfFame");
            Story.Set("FLAG_PALDEA_KITAKAMI_TRIP");
            Story.SetVar("VAR_PALDEA_KITAKAMI", count);
            Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 75, new Random(0)));
        }

        public int Count => Story.Var("VAR_PALDEA_KITAKAMI");

        /// <summary>Who of the valley is there now.</summary>
        public string[] There() => Valley.People.Where(p => (p.ShownBy == null || Story.Has(p.ShownBy)) && (p.HiddenBy == null || !Story.Has(p.HiddenBy))).Select(p => p.Key).ToArray();

        public HeadlessScriptHost Play(string file, string script, string? room = null, BattleOutcome wild = BattleOutcome.Won, BattleOutcome battle = BattleOutcome.Won, TimeOfDay? time = null, params int[] answers)
        {
            var map = room != null ? rooms(room) : null;
            map?.ApplyPresence(Story.Has);
            var host = new HeadlessScriptHost(Story, Party, Bag)
            {
                Fight = who => who == null ? wild : battle, Map = map, OpenMap = room == null ? Valley : null,
                OpenMapNamed = n => n == Name ? Valley : null, Region = RegionDatabase.Paldea, Rules = Rules
            };
            if (map != null)
            {
                // (a room is come into by its door)
                var door = Valley.Doors.Single(d => d.Room == room);
                host.PlayerTile = (door.RoomX, door.RoomY);
                host.PlayerFacing = Direction.Up;
            }
            if (time is { } hour) host.TimeOfDay = hour;
            foreach (int a in answers) host.Answers.Enqueue(a);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(script, file) ?? throw new InvalidOperationException($"no script {file}.{script}"), null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }

        /// <summary>A trigger of the valley by its script, held to the value it waits for, and played.</summary>
        public HeadlessScriptHost Cross(string script, BattleOutcome wild = BattleOutcome.Won, BattleOutcome battle = BattleOutcome.Won, TimeOfDay? time = null)
        {
            var trigger = Valley.Triggers.Single(t => t.Script == script);
            if (trigger.Variable is { Length: > 0 } variable) Assert.Equal(trigger.Value, Story.Var(variable));
            return Play(trigger.Place, script, null, wild, battle, time);
        }

        public string? Next() => Objectives.All.Where(o => o.Name.StartsWith("paldeaKitakami", StringComparison.Ordinal)).OrderBy(o => o.Id).FirstOrDefault(o => !o.Done(Story))?.Name;
    }

    private static readonly string[] Three = { "Okidogi", "Munkidori", "Fezandipiti" };
    private static string PlaceOf(string who) => who switch { "Okidogi" => "kitakami_paradise_barrens", "Munkidori" => "kitakami_wistful_fields", _ => "kitakami_fellhorn_gorge" };

    [Theory]
    [InlineData(0, 1, 2, false)]
    [InlineData(2, 0, 1, true)]
    [InlineData(1, 2, 0, false)]
    public void TheTaleRunsFromTheBoardsToOgerponsCatchWithTheThreeInAnyOrder(int first, int second, int third, bool lostAtTheBarrens)
    {
        // A save of the first session's: battled, Kieran still by the well and Carmine in the centre
        var g = new Game(4);
        g.Story.Set("FLAG_PALDEA_KIERAN_IN_SQUARE");
        g.Story.Set("FLAG_PALDEA_CARMINE_AT_CENTER");
        Assert.Equal("paldeaKitakamiBoards", g.Next());
        // The boards are read as before until he has his route, and he is where he says he'll be
        g.Play("kitakami_loyalty_plaza", "TaleBoard");
        Assert.Equal(4, g.Count);
        g.Play("kitakami_mossui_town", "KieranSquare");
        Assert.True(g.Story.Has("FLAG_PALDEA_KITAKAMI_POKEDEX"));
        Assert.Contains("kieran_plaza", g.There());
        Assert.DoesNotContain("kieran_square", g.There());
        g.Play("kitakami_loyalty_plaza", "TaleBoard");
        Assert.Contains("kieran_pass", g.There());
        g.Play("kitakami_infernal_pass", "TaleBoard");
        Assert.Contains("kieran_barrens", g.There());
        var third1 = g.Play("kitakami_paradise_barrens", "TaleBoard", battle: lostAtTheBarrens ? BattleOutcome.Lost : BattleOutcome.Won);
        Assert.Contains(third1.Log, l => l.StartsWith("battle paldea_kieran_2", StringComparison.Ordinal));
        Assert.Equal(7, g.Count);

        // The festival waits for something to wear
        Assert.Equal("paldeaKitakamiFestival", g.Next());
        Assert.Contains("carmine_square", g.There());
        g.Cross("Festival");
        Assert.Equal(7, g.Count);
        var dressed = g.Play("kitakami_mossui_town", "CarmineSquare");
        Assert.Contains("garment masks_jacket", dressed.Log);
        Assert.Contains("garment masks_headband", dressed.Log);
        foreach (string who in new[] { "ogre_hall", "kieran_hall", "carmine_hall", "festival_berries" }) Assert.Contains(who, g.There());
        g.Cross("Festival");
        Assert.Equal(8, g.Count);
        Assert.DoesNotContain("ogre_hall", g.There());
        Assert.Contains("festival_berries", g.There());

        // The tale as it was, the shard and the mask, and who was listening
        Assert.Equal("paldeaKitakamiHouse", g.Next());
        g.Play("Kitakami_GrandparentsHouse", "OnEnter", "Kitakami_GrandparentsHouse");
        Assert.Equal(9, g.Count);
        Assert.Contains("carmine_pool", g.There());
        // Run from, the pool's keeper is met again
        g.Play("kitakami_crystal_pool", "ThePool", wild: BattleOutcome.Fled);
        Assert.Equal(9, g.Count);
        Assert.Contains(g.Play("kitakami_crystal_pool", "ThePool").Log, l => l.StartsWith("wildbattle Milotic 66", StringComparison.Ordinal));
        Assert.Equal(10, g.Count);
        g.Play("Kitakami_GrandparentsHouse", "OnEnter", "Kitakami_GrandparentsHouse");
        Assert.Equal(11, g.Count);
        Assert.Contains("kieran_stones", g.There());

        // The stones
        Assert.Equal("paldeaKitakamiStones", g.Next());
        Assert.Contains(g.Cross("TheStones").Log, l => l.StartsWith("battle paldea_kieran_3", StringComparison.Ordinal));
        Assert.Equal(12, g.Count);
        Assert.DoesNotContain("okidogi_plaza", g.There());
        g.Cross("TheRobbery");
        Assert.Equal(13, g.Count);

        // The three, in any order, each once
        foreach (int which in new[] { first, second, third })
        {
            string who = Three[which];
            Assert.Equal("paldeaKitakamiThree", g.Next());
            Assert.Contains(who.ToLowerInvariant() + who switch { "Okidogi" => "_barrens", "Munkidori" => "_fields", _ => "_gorge" }, g.There());
            Assert.Contains(g.Cross(who).Log, l => l.StartsWith($"titanbattle {who} 68", StringComparison.Ordinal));
            if (g.Count == 13) Assert.DoesNotContain(g.Cross(who).Log, l => l.StartsWith("titanbattle", StringComparison.Ordinal));
        }
        Assert.Equal(14, g.Count);

        // The den: the masks, Kieran's last battle, and nothing more until Ogerpon is asked
        foreach (string who in new[] { "ogre_den", "kieran_den", "carmine_den" }) Assert.Contains(who, g.There());
        Assert.Contains(g.Play("kitakami_infernal_pass", "TheDen").Log, l => l.StartsWith("battle paldea_kieran_4", StringComparison.Ordinal));
        Assert.Equal(15, g.Count);
        Assert.DoesNotContain("kieran_den", g.There());
        g.Play("kitakami_infernal_pass", "Ogerpon", answers: 1);
        Assert.Equal(15, g.Count);
        // Beaten in the green mask she waits, and only that battle is asked again
        string[] Fights(HeadlessScriptHost host) => host.Log.Where(l => l.Contains("battle Ogerpon", StringComparison.Ordinal)).ToArray();
        Assert.Equal(4, Fights(g.Play("kitakami_infernal_pass", "Ogerpon")).Length);
        Assert.Equal(15, g.Count);
        Assert.Contains("ogre_den", g.There());
        Assert.Single(Fights(g.Play("kitakami_infernal_pass", "Ogerpon", wild: BattleOutcome.Caught)));
        Assert.Equal(16, g.Count);
        Assert.DoesNotContain("ogre_den", g.There());
        Assert.Null(g.Next());
        foreach (string mask in new[] { "Wellspring Mask", "Hearthflame Mask", "Cornerstone Mask" }) Assert.Equal(1, g.Bag.GetQuantity(ItemDatabase.Get(mask)!));

        // Afterwards: the three again until caught, once a day each, and Carmine's rematch
        foreach (string who in Three)
        {
            string back = who.ToLowerInvariant() + "_back";
            Assert.Contains(back, g.There());
            g.Play(PlaceOf(who), who + "Again");
            Assert.DoesNotContain(g.Play(PlaceOf(who), who + "Again", wild: BattleOutcome.Caught).Log, l => l.StartsWith("wildbattle", StringComparison.Ordinal));
            g.Story.Unset("FLAG_DAILY_PALDEA_" + who.ToUpperInvariant());
            g.Play(PlaceOf(who), who + "Again", wild: BattleOutcome.Caught);
            Assert.DoesNotContain(back, g.There());
        }
        Assert.Contains(g.Play("kitakami_mossui_town", "CarmineSquare").Log, l => l.StartsWith("battle paldea_carmine_2", StringComparison.Ordinal));
        Assert.DoesNotContain(g.Play("kitakami_mossui_town", "CarmineSquare").Log, l => l.StartsWith("battle", StringComparison.Ordinal));
        // What is read about the valley says what it has come to, and changes nothing
        int before = g.Story.Revision;
        foreach (var (file, script) in new[] { ("kitakami_loyalty_plaza", "TaleBoard"), ("kitakami_infernal_pass", "TheDen"), ("kitakami_hall", "HallDoors") }) g.Play(file, script);
        g.Play("Kitakami_GrandparentsHouse", "Grandfather", "Kitakami_GrandparentsHouse");
        Assert.Equal(before, g.Story.Revision);
    }

    [Fact]
    public void ThePhotographersBearLeavesThreeSignsAndIsMetAfterDarkOnceANight()
    {
        var g = new Game(3);
        g.Play("kitakami_timeless_woods", "Perrin");
        Assert.Equal(0, g.Story.Var("VAR_PALDEA_BLOODMOON"));
        g.Story.SetVar("VAR_PALDEA_KITAKAMI", 4);
        g.Play("kitakami_timeless_woods", "Perrin", answers: 1);
        Assert.Equal(0, g.Story.Var("VAR_PALDEA_BLOODMOON"));
        g.Play("kitakami_timeless_woods", "Perrin");
        foreach (string sign in new[] { "SignOne", "SignTwo", "SignThree" }) g.Cross(sign);
        Assert.Equal(4, g.Story.Var("VAR_PALDEA_BLOODMOON"));
        Assert.DoesNotContain(g.Cross("TheBear", time: TimeOfDay.Day).Log, l => l.StartsWith("wildbattle", StringComparison.Ordinal));
        Assert.Contains(g.Cross("TheBear", time: TimeOfDay.Night).Log, l => l.StartsWith("wildbattle Ursaluna", StringComparison.Ordinal));
        Assert.DoesNotContain(g.Cross("TheBear", time: TimeOfDay.Night).Log, l => l.StartsWith("wildbattle", StringComparison.Ordinal));
        Assert.DoesNotContain("moon_bear", g.There());
        // A battle lost ends the script, and leaves no bear on the path
        g.Story.Unset("FLAG_DAILY_PALDEA_BLOODMOON");
        g.Cross("TheBear", wild: BattleOutcome.Lost, time: TimeOfDay.Night);
        Assert.DoesNotContain("moon_bear", g.There());
        Assert.Equal(4, g.Story.Var("VAR_PALDEA_BLOODMOON"));
        g.Story.Unset("FLAG_DAILY_PALDEA_BLOODMOON");
        g.Cross("TheBear", wild: BattleOutcome.Caught, time: TimeOfDay.Night);
        Assert.Equal(5, g.Story.Var("VAR_PALDEA_BLOODMOON"));
    }

    [Fact]
    public void TheStallsGiveAndSellWhatTheValleysEvolutionsAsk()
    {
        var g = new Game(4);
        g.Play("kitakami_mossui_town", "AppleSeller");
        Assert.Equal(1, g.Bag.GetQuantity(ItemDatabase.Get("Syrupy Apple")!));
        g.Play("kitakami_mossui_town", "AppleSeller");
        Assert.Equal(1, g.Bag.GetQuantity(ItemDatabase.Get("Syrupy Apple")!));
        var potter = MapDatabase.Fresh()("Kitakami_Shop").Everyone.Single(n => n.Id == "potter");
        Assert.Equal("mossui_teacups", potter.Mart);
        Assert.Contains("Linking Cord", MartDatabase.Stock("mossui_curios", 0).Select(i => i.Name));
        // The festival's berries: the berry race with the valley's own three
        Assert.Contains(g.Play("kitakami_hall", "BerryStall").Log, l => l == "open Ride");
        Assert.True(PokemonPlatinumEngine.Models.LinkRooms.LinkGames.TryRead("link:berries:kitakami", out _, out _));
    }

    /// <summary>Every scene of the tale on the open map, played and skipped (<c>SceneSkipTests</c> leaves them to this).</summary>
    [Fact]
    public void EveryOpenSceneOfTheTalePlayedAndSkippedLeavesTheSame()
    {
        var scenes = new (string File, string Script, int Count, string[] Flags, TimeOfDay Time)[]
        {
            ("kitakami_loyalty_plaza", "TaleBoard", 4, new[] { "FLAG_PALDEA_KIERAN_AT_PLAZA" }, TimeOfDay.Day),
            ("kitakami_loyalty_plaza", "TheStones", 11, new[] { "FLAG_PALDEA_KIERAN_AT_STONES" }, TimeOfDay.Day),
            ("kitakami_infernal_pass", "TaleBoard", 5, new[] { "FLAG_PALDEA_KIERAN_AT_PASS" }, TimeOfDay.Day),
            ("kitakami_infernal_pass", "TheDen", 14, new[] { "FLAG_PALDEA_OGRE_HOME", "FLAG_PALDEA_FRIENDS_AT_DEN" }, TimeOfDay.Day),
            ("kitakami_infernal_pass", "Ogerpon", 15, new[] { "FLAG_PALDEA_OGRE_HOME" }, TimeOfDay.Day),
            ("kitakami_paradise_barrens", "TaleBoard", 6, new[] { "FLAG_PALDEA_KIERAN_AT_BARRENS" }, TimeOfDay.Day),
            ("kitakami_paradise_barrens", "Okidogi", 13, new[] { "FLAG_PALDEA_MUNKIDORI_BEATEN", "FLAG_PALDEA_FEZANDIPITI_BEATEN" }, TimeOfDay.Day),
            ("kitakami_wistful_fields", "Munkidori", 13, Array.Empty<string>(), TimeOfDay.Day),
            ("kitakami_fellhorn_gorge", "Fezandipiti", 13, Array.Empty<string>(), TimeOfDay.Day),
            ("kitakami_paradise_barrens", "OkidogiAgain", 16, Array.Empty<string>(), TimeOfDay.Day),
            ("kitakami_wistful_fields", "MunkidoriAgain", 16, Array.Empty<string>(), TimeOfDay.Day),
            ("kitakami_fellhorn_gorge", "FezandipitiAgain", 16, Array.Empty<string>(), TimeOfDay.Day),
            ("kitakami_crystal_pool", "ThePool", 9, new[] { "FLAG_PALDEA_CARMINE_AT_POOL" }, TimeOfDay.Day),
            ("kitakami_hall", "Festival", 7, new[] { "FLAG_PALDEA_FESTIVAL_ON" }, TimeOfDay.Day),
            ("kitakami_hall", "TheRobbery", 12, new[] { "FLAG_PALDEA_FESTIVAL_ON", "FLAG_PALDEA_FESTIVAL_MET" }, TimeOfDay.Day),
            ("kitakami_timeless_woods", "TheBear", 13, Array.Empty<string>(), TimeOfDay.Night)
        };
        foreach (var (file, script, count, flags, time) in scenes)
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Paldea, OpenMap = Valley, OpenMapNamed = n => n == Name ? Valley : null, TimeOfDay = time };
                host.Story.SetVar("VAR_PALDEA_KITAKAMI", count);
                host.Story.SetVar("VAR_PALDEA_BLOODMOON", 4);
                foreach (string flag in flags) host.Story.Set(flag);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 75, new Random(0)));
                int before = host.Story.Revision;
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.True(host.Story.Revision > before, $"{file}.{script} did nothing");
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script}\n{ends[0]}\n{ends[1]}");
        }
    }

    // ------------------------------------------------------------------ the Pokédex, the Town Map, Fly and the area page

    [Fact]
    public void TheValleysPokedexIsHandedOverByTheExerciseAndNeverByTheCrossing()
    {
        const string dex = "kitakami";
        var pokedex = new Pokedex();
        var story = new StoryState();
        pokedex.Enter(Region);
        pokedex.EnterLater(Region, story.Has);
        Assert.Equal(new[] { "paldea" }, Region.Dexes);
        Assert.DoesNotContain(dex, pokedex.Dexes);
        story.Set("FLAG_PALDEA_KITAKAMI_POKEDEX");
        pokedex.EnterLater(Region, story.Has);
        Assert.Single(pokedex.Dexes, d => d == dex);
        Assert.Equal(200, Pokedex.Entries(dex).Count);
        Assert.Equal(RegionDatabase.Paldea, Pokedex.RegionOf(dex)!.Id);
        foreach (string path in new[] { "mode", "modeName", "diploma", "diploma.line" }) Assert.NotEqual($"pokedex.{path}.kitakami", Text.Of($"pokedex.{path}.kitakami"));
        Assert.Equal(new[] { dex }, Pokedex.DiplomaDexes(dex));
        Assert.Equal(new[] { "paldea" }, Pokedex.DiplomaDexes("Paldea"));
        var g = new Game(2);
        g.Play("Kitakami_CommunityCenter", "OnEnter", "Kitakami_CommunityCenter");
        Assert.True(g.Story.Has("FLAG_PALDEA_KITAKAMI_POKEDEX"));
    }

    [Fact]
    public void TheValleyLiesBesideTheMainlandOnPaldeasTownMapAndFlyLandsInItsSquare()
    {
        var map = RegionMap.Of("paldea")!;
        Assert.Same(map, RegionMap.ForMap(Name));
        Assert.Equal(new[] { Name, "Paldea", "Terarium" }, map.Overworlds.Keys.OrderBy(k => k, StringComparer.Ordinal));
        var taken = new HashSet<(int, int)>();
        foreach (var (name, at) in map.Overworlds)
        {
            var (_, _, columns, rows) = RegionMapArt.OpenBoundsOf(Maps.Value[name].Land!);
            Assert.InRange(at.X + columns, 1, map.Columns);
            Assert.InRange(at.Y + rows, 1, map.Rows);
            for (int y = 0; y < rows; y++) for (int x = 0; x < columns; x++) Assert.True(taken.Add((at.X + x, at.Y + y)), $"{name} lies over the other at {x},{y}");
        }
        Assert.All(Valley.Areas, a => Assert.Contains(map.Blocks, b => b.Area.Key == a.Key));
        Assert.Equal(144, map.Blocks.Count(b => b.Area.Key.StartsWith("kitakami_", StringComparison.Ordinal)));
        var town = SpawnLocations.In(RegionDatabase.Paldea).Single(s => s.Area == "kitakami_mossui_town");
        var spot = map.FlySpots.Single(f => f.Spawn == town.Id);
        var landing = GameEngine.FlyLandingIn(Valley, map, town.Id)!.Value.Marker;
        Assert.Equal("mossui_square", spot.Marker);
        Assert.Equal(Valley.Marker("mossui_square"), landing);
        var (cx, cy) = RegionMapArt.OpenCellOf(Valley.Land!, landing.Pos);
        Assert.Contains((map.Overworlds[Name].X + cx, map.Overworlds[Name].Y + cy), spot.Cells);
        var story = new StoryState();
        Assert.DoesNotContain(new TownMapState(map, story).Spots, s => s.Open);
        story.Set("FLAG_FIRST_ARRIVAL_KITAKAMI_MOSSUI_TOWN");
        Assert.Equal(new[] { "kitakami_mossui_town" }, new TownMapState(map, story).Spots.Where(s => s.Open).Select(s => s.Town.Area));
    }

    [Fact]
    public void TheValleysWildPokemonAreOnPaldeasAreaPage()
    {
        var (file, _) = OpenHabitats.FileOf("paldea", RegionMap.Of("paldea")!);
        Assert.Contains(file.Areas, a => a.Key == "south_province_area_one");
        Assert.Contains(file.Areas, a => a.Key == "kitakami_infernal_pass" && a.Day!.Contains("Houndour"));
        Assert.All(file.Areas, a => Assert.False(string.IsNullOrEmpty(a.Cells), a.Key));
        Assert.Equal(12, file.Areas.Where(a => a.Key.StartsWith("kitakami_", StringComparison.Ordinal)).Select(a => a.Key).Distinct().Count());
        Assert.NotNull(OpenHabitats.For("paldea"));
    }

    /// <summary>What the valley's own Pokédex has that nothing in Paldea gives yet; a session that gives one takes it off.</summary>
    [Fact]
    public void EverySpeciesOfTheValleysPokedexCanBeHadInPaldeaButWhatIsOwed()
    {
        var problems = RegionSpeciesCheck.Problems(SpeciesSources.Of(RegionDatabase.Paldea), Pokedex.Entries("kitakami").Select(e => e.Species.Name).ToList(), Owed);
        Assert.True(problems.Count == 0, string.Join("\n", problems));
    }

    private static readonly Dictionary<string, string> Owed = new();

    [Theory]
    [InlineData("nothing caught", 16)]
    [InlineData("fire alone", 16)]
    [InlineData("gifts counted", 16)]
    [InlineData("grass alone", 15)]
    [InlineData("normal", 15)]
    public void ARunThatCanNeverCatchOgerponGoesOnOnceItIsBeaten(string run, int count)
    {
        // Found 2027-01-02: the valley's tale waited for a ball such a run can't throw, and the academy's, the disk's and the
        // mochi's after it. A run that could catch it still tries again
        var g = new Game(15)
        {
            Rules = run switch
            {
                "nothing caught" => new RunRules { NoCatching = true },
                "fire alone" => new RunRules { Monotype = PokemonType.Fire },
                "gifts counted" => new RunRules { Nuzlocke = true, GiftsCount = true },
                "grass alone" => new RunRules { Monotype = PokemonType.Grass },
                _ => RunRules.Normal
            }
        };
        g.Story.Set("FLAG_PALDEA_OGERPON_TRIAL");
        g.Story.Set("FLAG_PALDEA_OGRE_HOME");
        g.Play("kitakami_infernal_pass", "Ogerpon");
        Assert.Equal(count, g.Count);
        Assert.Equal(count == 16, g.Story.Has("FLAG_PALDEA_OGERPON_CAUGHT"));
        Assert.Equal(count == 16, !g.There().Contains("ogre_den"));
        Assert.Equal(count == 16 ? 1 : 0, g.Bag.GetQuantity(ItemDatabase.Get("Cornerstone Mask")!));
    }
}
