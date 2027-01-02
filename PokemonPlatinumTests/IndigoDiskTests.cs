using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The Indigo Disk's end (plan 34 · PD11, its second session; <c>docs/mechanics/rulings.md</c>, "The Indigo Disk"): from the
/// match agreed (count 6) through the match for the title, Briar's disk, the Underdepths and Terapagos's catch to the League
/// club's points, dues and rematches, Snacksworth's twenty-five guests, the six of another time and the academy's Pokédex.
/// </summary>
public class IndigoDiskTests
{
    private static Region Region => RegionDatabase.Get(RegionDatabase.Paldea)!;
    private static readonly Held<Dictionary<string, OpenMap>> Maps = new(() => OpenRegions.Load(Region).ToDictionary(m => m.Name));
    private static readonly string[] Paradoxes = { "Gouging Fire", "Raging Bolt", "Walking Wake", "Iron Crown", "Iron Boulder", "Iron Leaves" };

    private sealed class Game
    {
        public readonly StoryState Story = new();
        public readonly Party Party = new();
        public readonly Inventory Bag = new();
        public readonly Func<string, Map> Rooms = MapDatabase.Fresh();

        public Game(int count)
        {
            Story.Set("PaldeaHallOfFame");
            Story.SetVar("VAR_PALDEA_KITAKAMI", 16);
            Story.SetVar("VAR_PALDEA_ZERO", 8);
            Story.Set("FLAG_PALDEA_OGERPON_CAUGHT");
            Story.Set("FLAG_PALDEA_BB_CARMINE_IN_CLUB");
            Story.SetVar("VAR_PALDEA_BLUEBERRY", count);
            Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 85, new Random(0)));
            Party.Add(new Pokemon(PokemonDatabase.Get("Garganacl")!, 85, new Random(1)));
        }

        public int Count => Story.Var("VAR_PALDEA_BLUEBERRY");
        public int Points { get => Story.Var(BlueberryPoints.Variable); set => Story.SetVar(BlueberryPoints.Variable, value); }

        public string[] In(string room)
        {
            var map = Rooms(room);
            foreach (var person in map.Everyone) person.Forced = null;
            map.ApplyPresence(Story.Has);
            return map.NPCs.Select(n => n.Id ?? "").ToArray();
        }

        public string[] There(string openMap) => Maps.Value[openMap].People
            .Where(p => (p.ShownBy == null || Story.Has(p.ShownBy)) && (p.HiddenBy == null || !Story.Has(p.HiddenBy))).Select(p => p.Key).ToArray();

        public HeadlessScriptHost Play(string file, string script, BattleOutcome wild = BattleOutcome.Won, BattleOutcome battle = BattleOutcome.Won, string? self = null, string? open = null, params int[] answers)
        {
            Map? room = open == null ? Rooms(file) : null;
            if (room != null)
            {
                foreach (var person in room.Everyone) person.Forced = null;
                room.ApplyPresence(Story.Has);
            }
            var host = new HeadlessScriptHost(Story, Party, Bag)
            {
                Fight = who => who == null ? wild : battle, Map = room, OpenMap = open == null ? null : Maps.Value[open],
                OpenMapNamed = n => Maps.Value.GetValueOrDefault(n), Region = RegionDatabase.Paldea
            };
            if (room != null)
            {
                var way = room.Warps.OrderByDescending(w => w.SourceY).First();
                host.PlayerTile = (way.SourceX, way.SourceY - 2);
                host.PlayerFacing = Direction.Up;
            }
            foreach (int a in answers) host.Answers.Enqueue(a);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(script, file) ?? throw new InvalidOperationException($"no script {file}.{script}"),
                self == null ? null : room != null ? room.Everyone.Single(n => n.Id == self) : new NPC { Id = self, Key = self, Name = self });
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }

        public string? Next() => Objectives.All.Where(o => o.Name.StartsWith("paldeaBlueberry", StringComparison.Ordinal)).OrderBy(o => o.Id).FirstOrDefault(o => !o.Done(Story))?.Name;
    }

    private static string[] Fights(HeadlessScriptHost host) => host.Log.Where(l => l.Contains("battle ", StringComparison.Ordinal)).ToArray();

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void TheDiskIsPlayedFromTheMatchToTerapagossCatch(bool lostOnTheWay)
    {
        var g = new Game(6);
        // The hall: the academy's Pokédex first, then Cyrano, who has it all arranged
        g.Play("Blueberry_EntranceHall", "OnEnter");
        Assert.True(g.Story.Has("FLAG_PALDEA_BLUEBERRY_POKEDEX"));
        Assert.Equal("paldeaBlueberryMatch", g.Next());
        Assert.DoesNotContain(g.Play("Blueberry_EntranceHall", "Cyrano", answers: 1).Log, l => l.Contains("Blueberry_MatchHall", StringComparison.Ordinal));
        Assert.Contains(g.Play("Blueberry_EntranceHall", "Cyrano").Log, l => l.Contains("Blueberry_MatchHall", StringComparison.Ordinal));
        foreach (string who in new[] { "kieran_match", "briar_match", "carmine_match", "drayton_match" }) Assert.Contains(who, g.In("Blueberry_MatchHall"));
        if (lostOnTheWay)
        {
            g.Play("Blueberry_MatchHall", "OnEnter", battle: BattleOutcome.Lost);
            Assert.Equal(6, g.Count);
        }
        Assert.Contains(Fights(g.Play("Blueberry_MatchHall", "OnEnter")), l => l.StartsWith("battle paldea_kieran_champion", StringComparison.Ordinal));
        Assert.Equal(7, g.Count);
        Assert.Empty(g.In("Blueberry_MatchHall"));

        // Briar waits until the lab has been come to with the friends
        Assert.Equal("paldeaBlueberryBriar", g.Next());
        Assert.Contains("briar_hall", g.In("Blueberry_EntranceHall"));
        g.Story.SetVar("VAR_PALDEA_ZERO", 4);
        Assert.Empty(g.Play("Blueberry_EntranceHall", "Briar").Asked);
        g.Story.SetVar("VAR_PALDEA_ZERO", 8);
        Assert.Contains(g.Play("Blueberry_EntranceHall", "Briar").Log, l => l.Contains("AreaZero_Underdepths", StringComparison.Ordinal));
        Assert.DoesNotContain("carmine_club", g.In("Blueberry_LeagueClub"));

        // The Underdepths: two walls, each a battle, the friends going on ahead
        const string Under = "AreaZero_Underdepths", Deep = "AreaZero_CrystalHall";
        g.Play(Under, "OnEnter");
        Assert.Equal(8, g.Count);
        Assert.Equal("paldeaBlueberryUnderdepths", g.Next());
        Assert.Contains("kieran_ud1", g.In(Under));
        Assert.Empty(Fights(g.Play(Under, "FirstWall", answers: 1)));
        Assert.Contains(Fights(g.Play(Under, "FirstWall")), l => l.StartsWith("titanbattle Glimmora 74", StringComparison.Ordinal));
        Assert.DoesNotContain("glimmora_wall", g.In(Under));
        Assert.Contains("kieran_ud2", g.In(Under));
        Assert.DoesNotContain("kieran_ud1", g.In(Under));
        Assert.Contains(Fights(g.Play(Under, "SecondWall")), l => l.StartsWith("titanbattle Garganacl 75", StringComparison.Ordinal));
        Assert.Equal(9, g.Count);
        Assert.Equal("paldeaBlueberryTerapagos", g.Next());

        // The hall: Kieran's battle with it, the raid of the four, his last ball
        foreach (string who in new[] { "terapagos", "kieran_deep", "carmine_deep", "briar_deep" }) Assert.Contains(who, g.In(Deep));
        if (lostOnTheWay)
        {
            g.Play(Deep, "OnEnter", battle: BattleOutcome.Lost);
            Assert.Equal(9, g.Count);
            Assert.Contains("terapagos", g.In(Deep));
        }
        var end = g.Play(Deep, "OnEnter");
        Assert.Equal(new[] { "battle paldea_kieran_terapagos", "raidbattle Terapagos 80" }, Fights(end).Select(l => string.Join(' ', l.Split(' ').Take(l.StartsWith("raid") ? 3 : 2))));
        Assert.Contains(end.Log, l => l.Contains("5 stars with Kieran:Hydrapple,Carmine:Sinistcha,Briar:Farigiraf tera Stellar", StringComparison.Ordinal));
        Assert.Equal(11, g.Count);
        Assert.Null(g.Next());
        var caught = g.Party.Members.Single(p => p.Species.Name == "Terapagos");
        Assert.Null(caught.Form);
        Assert.Equal((80, "Premier Ball", TeraType.Stellar), (caught.Level, caught.Ball, caught.TeraType));
        Assert.Equal(0, g.Bag.GetQuantity(ItemDatabase.Get("Premier Ball")!));
        Assert.DoesNotContain("terapagos", g.In(Deep));

        // Home: Kieran and Carmine in the club room, Briar in the hall, the gentleman with the tray
        foreach (string who in new[] { "kieran_club", "carmine_club" }) Assert.Contains(who, g.In("Blueberry_LeagueClub"));
        Assert.Contains("briar_hall", g.In("Blueberry_EntranceHall"));
        Assert.Contains("snacksworth", g.There("Terarium"));
        int before = g.Story.Revision;
        foreach (var (file, script) in new[] { ("Blueberry_EntranceHall", "OnEnter"), ("Blueberry_EntranceHall", "Cyrano"), ("Blueberry_EntranceHall", "Briar"),
            ("Blueberry_LeagueClub", "OnEnter"), ("Blueberry_LeagueClub", "Carmine"), ("Blueberry_MatchHall", "OnEnter"), (Under, "OnEnter"), (Deep, "OnEnter") })
            Assert.Empty(Fights(g.Play(file, script)));
        Assert.Equal(before, g.Story.Revision);
        // The lab's machine goes down again
        Assert.Contains(g.Play("AreaZero_ZeroLab", "TheMachine").Log, l => l.Contains(Under, StringComparison.Ordinal));
    }

    [Fact]
    public void ASaveMadeBetweenKieransBattleAndTheRaidGoesOnAtTheRaid()
    {
        var g = new Game(10);
        g.Story.Set("FLAG_PALDEA_UD_FRIENDS_3");
        var end = g.Play("AreaZero_CrystalHall", "OnEnter");
        Assert.StartsWith("raidbattle Terapagos", Assert.Single(Fights(end)));
        Assert.Equal(11, g.Count);
    }

    /// <summary>The battle itself: Terapagos comes in as it is, takes its Terastal Form and, by the raid's light, its Stellar one; it can't be failed and leaves nothing on the Pokémon given.</summary>
    [Fact]
    public void TerapagossRaidIsFoughtAgainstItsStellarForm()
    {
        var boss = new Pokemon(PokemonDatabase.Get("Terapagos")!, 80, new Random(3)) { TeraType = TeraType.Stellar };
        var allies = new[] { "paldea_raid_kieran", "paldea_raid_carmine", "paldea_raid_briar" }.Select(id =>
        {
            var ally = new Trainer { Id = id };
            TrainerDatabase.Fill(ally, TrainerDatabase.Get(id, "paldea")!);
            return ally;
        }).ToList();
        var mine = new Party();
        mine.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 85, new Random(4)));
        var core = new BattleCore(new CoreSetup
        {
            PlayerParty = mine, WildPokemon = { boss }, Format = PokemonPlatinumEngine.Battle.BattleFormat.Raid, Rules = Ruleset.Modern, Random = new BattleRandom(5),
            Raid = new RaidTerms(5, allies, CannotFail: true, Tera: TeraType.Stellar)
        });
        core.Start();
        Assert.True(core.IsTeraRaid);
        Assert.Equal("Terapagos-Stellar", boss.Form);
        Assert.Equal(TeraType.Stellar, boss.Terastallized);
    }

    // ------------------------------------------------------------------ the club's points, dues and rematches

    [Fact]
    public void PointsAreWrittenDownForWhatIsDoneInTheTerariumAlone()
    {
        Assert.Equal(BlueberryPoints.Caught, BlueberryPoints.For(BattleResult.EnemyCaught, false, false, "Terarium"));
        Assert.Equal(BlueberryPoints.Felled, BlueberryPoints.For(BattleResult.PlayerVictory, false, false, "Terarium"));
        Assert.Equal(BlueberryPoints.Trainer, BlueberryPoints.For(BattleResult.PlayerVictory, true, false, "Terarium"));
        Assert.Equal(BlueberryPoints.Raid, BlueberryPoints.For(BattleResult.PlayerVictory, false, true, "Terarium"));
        Assert.Equal(0, BlueberryPoints.For(BattleResult.PlayerVictory, false, false, "Paldea"));
        Assert.Equal(0, BlueberryPoints.For(BattleResult.PlayerVictory, false, false, null));
        Assert.Equal(0, BlueberryPoints.For(BattleResult.PlayerDefeat, true, false, "Terarium"));
        // The four and the Champion pay by their own scripts, and aren't paid for a second time (found 2027-01-02)
        Assert.Equal(0, BlueberryPoints.For(BattleResult.PlayerVictory, true, false, "Terarium", student: false));
        Assert.NotNull(TrainerDatabase.Get(BlueberryPoints.Students + "dario", RegionDatabase.Paldea));
        // Over the most, which a script's sixty may bring them to, nothing is added and nothing taken
        var full = new StoryState();
        full.SetVar(BlueberryPoints.CountVariable, 11);
        full.SetVar(BlueberryPoints.Variable, BlueberryPoints.Most + 51);
        Assert.Equal(0, BlueberryPoints.Add(full, BlueberryPoints.Trainer));
        Assert.Equal(BlueberryPoints.Most + 51, full.Var(BlueberryPoints.Variable));
        var story = new StoryState();
        story.SetVar("VAR_PALDEA_BLUEBERRY", 3);
        Assert.Equal(0, BlueberryPoints.Add(story, 10));
        story.SetVar("VAR_PALDEA_BLUEBERRY", 4);
        Assert.Equal(10, BlueberryPoints.Add(story, 10));
        story.SetVar(BlueberryPoints.Variable, BlueberryPoints.Most - 4);
        Assert.Equal(4, BlueberryPoints.Add(story, 10));
    }

    [Fact]
    public void TheClubsDuesBringTheRegionsPartnersToEachBiome()
    {
        var g = new Game(6) { Points = 1000 };
        Assert.Empty(g.Play("Blueberry_LeagueClub", "TheBook").Asked);
        g = new Game(7) { Points = 350 };
        string[] flags = { "SAVANNA", "COAST", "CANYON", "SNOW" };
        for (int i = 0; i < 3; i++)
        {
            g.Play("Blueberry_LeagueClub", "TheBook", answers: i);
            Assert.True(g.Story.Has("FLAG_PALDEA_BB_DUES_" + flags[i]));
        }
        // Paid twice costs nothing, and fifty points buy nothing
        g.Play("Blueberry_LeagueClub", "TheBook", answers: 0);
        g.Play("Blueberry_LeagueClub", "TheBook", answers: 3);
        Assert.Equal(50, g.Points);
        Assert.False(g.Story.Has("FLAG_PALDEA_BB_DUES_SNOW"));

        var zones = Maps.Value["Terarium"].Zones.Where(z => z.OpenedBy != null).ToList();
        Assert.Equal(flags.Select(f => "FLAG_PALDEA_BB_DUES_" + f).Order(), zones.Select(z => z.OpenedBy!).Order());
        // Every region's first partners of the academy's Pokédex, each once
        var partners = zones.SelectMany(z => z.Slots).Select(s => s.Species).ToList();
        Assert.Equal(24, partners.Distinct().Count());
        Assert.Equal(24, partners.Count);
        var starters = RegionDatabase.All.SelectMany(r => r.Starters).Where(s => PokemonDatabase.Get(s)!.DexNumbers!.ContainsKey("blueberry")).Distinct();
        Assert.Empty(starters.Except(partners));
    }

    [Fact]
    public void TheLeaguesFiveAreBattledAgainOnceADayForPoints()
    {
        var g = new Game(11);
        foreach (var (file, script, id, open) in new[] { ("Blueberry_LeagueClub", "Kieran", "paldea_kieran_rematch", (string?)null), ("terarium_savanna_biome", "Crispin", "paldea_crispin_rematch", "Terarium"),
            ("terarium_coastal_biome", "Lacey", "paldea_lacey_rematch", "Terarium"), ("terarium_canyon_biome", "Amarys", "paldea_amarys_rematch", "Terarium"), ("terarium_polar_biome", "Drayton", "paldea_drayton_rematch", "Terarium") })
        {
            if (open != null) g.Story.SetVar("VAR_PALDEA_BB_" + script.ToUpperInvariant(), 99);
            int before = g.Points;
            Assert.StartsWith("battle " + id, Assert.Single(Fights(g.Play(file, script, open: open))));
            Assert.Equal(before + 60, g.Points);
            Assert.Empty(Fights(g.Play(file, script, open: open)));
        }
    }

    // ------------------------------------------------------------------ Snacksworth's guests and the six of another time

    [Fact]
    public void SnacksworthsTwentyFiveComeOneByOneToPlacesOnPaldeasOwnMap()
    {
        var g = new Game(11) { Points = 40 };
        g.Play("terarium_central_plaza", "Snacksworth", open: "Terarium");
        Assert.Equal((0, 40), (g.Story.Var("VAR_PALDEA_SNACKS"), g.Points));
        g.Points = 25 * 50;
        var guests = Maps.Value["Paldea"].People.Where(p => p.ShownBy?.StartsWith("FLAG_PALDEA_SNACK_", StringComparison.Ordinal) == true).ToList();
        Assert.Equal(25, guests.Count);
        Assert.Equal(25, guests.Select(p => p.Species).Distinct().Count());
        Assert.All(guests, p => Assert.DoesNotContain(p.Key, g.There("Paldea")));
        for (int i = 1; i <= 25; i++)
        {
            g.Play("terarium_central_plaza", "Snacksworth", open: "Terarium");
            Assert.Equal(i, g.Story.Var("VAR_PALDEA_SNACKS"));
            Assert.Equal(i, guests.Count(p => g.There("Paldea").Contains(p.Key)));
        }
        Assert.Equal(0, g.Points);
        Assert.Empty(g.Play("terarium_central_plaza", "Snacksworth", open: "Terarium").Asked);
        foreach (var guest in guests)
        {
            string who = guest.Species!, key = guest.ShownBy!["FLAG_PALDEA_SNACK_".Length..];
            Assert.StartsWith($"wildbattle {who} 70", Assert.Single(Fights(g.Play(guest.Place, guest.Script!, self: guest.Key, open: "Paldea"))));
            Assert.Empty(Fights(g.Play(guest.Place, guest.Script!, self: guest.Key, open: "Paldea")));
            Assert.Contains(guest.Key, g.There("Paldea"));
            g.Story.Unset("FLAG_DAILY_PALDEA_SNACK_" + key);
            g.Play(guest.Place, guest.Script!, wild: BattleOutcome.Caught, self: guest.Key, open: "Paldea");
            Assert.DoesNotContain(guest.Key, g.There("Paldea"));
        }
    }

    [Fact]
    public void TheSixOfAnotherTimeAreMetInTheUnderdepthsUntilCaught()
    {
        const string Under = "AreaZero_Underdepths";
        var g = new Game(11);
        foreach (string who in Paradoxes)
        {
            string id = who.ToLowerInvariant().Replace(' ', '_');
            Assert.DoesNotContain(id, g.In(Under));
            g.Story.Set("FLAG_PALDEA_UD_" + id.ToUpperInvariant());
            Assert.Contains(id, g.In(Under));
            string script = "Paradox" + who.Replace(" ", "");
            Assert.StartsWith($"wildbattle {who} 75", Assert.Single(Fights(g.Play(Under, script, self: id))));
            Assert.Empty(Fights(g.Play(Under, script, self: id)));
            g.Story.Unset("FLAG_DAILY_PALDEA_UD_" + id.ToUpperInvariant());
            g.Play(Under, script, wild: BattleOutcome.Caught, self: id);
            Assert.DoesNotContain(id, g.In(Under));
        }
    }

    // ------------------------------------------------------------------ the rooms and the Pokédex

    [Fact]
    public void TheUnderdepthsAreWalkedFromTheLiftToTheHallOnceTheWallsAreOpen()
    {
        var rooms = MapDatabase.Fresh();
        var map = rooms("AreaZero_Underdepths");
        var story = new StoryState();
        HashSet<(int, int)> Walk()
        {
            map.ApplyPresence(story.Has);
            var seen = new HashSet<(int, int)> { (11, 28) };
            var queue = new Queue<(int, int)>(seen);
            while (queue.TryDequeue(out var at))
                foreach (var (dx, dy) in new[] { (0, 1), (0, -1), (1, 0), (-1, 0) })
                    if (map.IsWalkable(at.Item1 + dx, at.Item2 + dy) && seen.Add((at.Item1 + dx, at.Item2 + dy))) queue.Enqueue((at.Item1 + dx, at.Item2 + dy));
            return seen;
        }
        Assert.DoesNotContain((11, 18), Walk());
        story.Set("FLAG_PALDEA_UD_FIRST_WALL_OPEN");
        Assert.Contains((11, 10), Walk());
        Assert.DoesNotContain((11, 8), Walk());
        story.Set("FLAG_PALDEA_UD_SECOND_WALL_OPEN");
        Assert.Contains((11, 1), Walk());
        foreach (string who in Paradoxes) story.Set("FLAG_PALDEA_UD_" + who.ToUpperInvariant().Replace(' ', '_'));
        var open = Walk();
        foreach (var n in map.NPCs) Assert.True(new[] { (0, 1), (0, -1), (1, 0), (-1, 0) }.Any(d => open.Contains((n.GridX + d.Item1, n.GridY + d.Item2))), n.Id);
        foreach (var way in map.Warps)
        {
            var to = rooms(way.TargetMap);
            Assert.True(to.IsWalkable(way.TargetX, way.TargetY), $"{way.TargetMap} {way.TargetX},{way.TargetY}");
        }
    }

    [Fact]
    public void TheAcademysPokedexIsHandedOverOnceTheTerariumHasBeenShown()
    {
        const string dex = "blueberry";
        var g = new Game(2);
        g.Play("Blueberry_EntranceHall", "OnEnter");
        Assert.False(g.Story.Has("FLAG_PALDEA_BLUEBERRY_POKEDEX"));
        var pokedex = new Pokedex();
        pokedex.Enter(Region);
        pokedex.EnterLater(Region, g.Story.Has);
        Assert.DoesNotContain(dex, pokedex.Dexes);
        g.Story.SetVar("VAR_PALDEA_BLUEBERRY", 3);
        g.Play("Blueberry_EntranceHall", "OnEnter");
        pokedex.EnterLater(Region, g.Story.Has);
        Assert.Single(pokedex.Dexes, d => d == dex);
        Assert.Equal(243, Pokedex.Entries(dex).Count);
        Assert.Equal(RegionDatabase.Paldea, Pokedex.RegionOf(dex)!.Id);
        foreach (string path in new[] { "mode", "modeName", "diploma", "diploma.line" }) Assert.NotEqual($"pokedex.{path}.blueberry", Text.Of($"pokedex.{path}.blueberry"));
        Assert.Equal(new[] { dex }, Pokedex.DiplomaDexes(dex));
    }

    /// <summary>What the academy's own Pokédex has that nothing in Paldea gives yet; a session that gives one takes it off.</summary>
    [Fact]
    public void EverySpeciesOfTheAcademysPokedexCanBeHadInPaldeaButWhatIsOwed()
    {
        var sources = SpeciesSources.Of(RegionDatabase.Paldea);
        var all = Pokedex.Entries("blueberry").Select(e => e.Species.Name).ToList();
        var owed = new Dictionary<string, string>(); // (Pecharunt, the last of them, is plan 34 · PD12's: MochiMayhemTests)
        // The lagoon's fish come with the water zones of the Terarium's own sea (plan 32 · OW7's, a session beside this one):
        // owed only while no zone has them, so either session may be merged first
        foreach (string fish in new[] { "Bruxish", "Luvdisc", "Finneon", "Lumineon", "Alomomola" }) if (!sources.Has(fish)) owed[fish] = "plan 32 · OW7: the lagoon's water zone";
        var problems = RegionSpeciesCheck.Problems(sources, all, owed);
        problems.AddRange(RegionSpeciesCheck.NeedProblems(sources, all, new Dictionary<string, string>()));
        Assert.True(problems.Count == 0, string.Join("\n", problems));
    }
}
