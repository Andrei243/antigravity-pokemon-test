using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Mochi Mayhem (plan 34 · PD12; <c>docs/mechanics/rulings.md</c>, "Mochi Mayhem"), Paldea's epilogue in Kitakami: the plush
/// in Mossui Town's shop, home and the letter, the friends' visit, the night everyone danced, Pecharunt and the morning,
/// played headless from count 0 to 14 (<c>Kitakami_Shop.txt</c>'s header); the friends in Blueberry's club room after it;
/// and what the chapter gave the scripts and the open maps: a second trainer battling <c>as</c> someone of the data, and
/// people who dance.
/// </summary>
public class MochiMayhemTests
{
    private const string Name = "Kitakami", Shop = "Kitakami_Shop", Home = "CaboPoco_PlayersHouse_1F", House = "Kitakami_GrandparentsHouse",
        Center = "Kitakami_CommunityCenter", Club = "Blueberry_LeagueClub", Town = "kitakami_mossui_town";

    private static Region Region => RegionDatabase.Get(RegionDatabase.Paldea)!;
    private static readonly Held<OpenMap> Open = new(() => OpenRegions.Load(Region).Single(m => m.Name == Name));
    private static OpenMap Valley => Open.Value;

    private sealed class Game
    {
        public readonly StoryState Story = new();
        public readonly Party Party = new();
        public readonly Inventory Bag = new();
        public RunRules Rules = RunRules.Normal;
        private readonly Func<string, Map> rooms = MapDatabase.Fresh();

        public Game(int count = 0, string starter = "Sprigatito")
        {
            foreach (string flag in new[] { "PaldeaHallOfFame", "FLAG_PALDEA_KITAKAMI_TRIP", "FLAG_PALDEA_OGERPON_CAUGHT", "FLAG_PALDEA_CARMINE_IN_SQUARE", "FLAG_PALDEA_FESTIVAL_ON", "FLAG_PALDEA_FESTIVAL_MET",
                "FLAG_PALDEA_BB_KIERAN_IN_CLUB", "FLAG_PALDEA_BB_CARMINE_IN_CLUB" }) Story.Set(flag);
            Story.SetVar("VAR_PALDEA_STORY", 7);
            Story.SetVar("VAR_PALDEA_KITAKAMI", 16);
            Story.SetVar("VAR_PALDEA_BLUEBERRY", 11);
            Story.SetVar("VAR_PALDEA_MOCHI", count);
            Story.ChooseStarter(starter);
            Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 88, new Random(0)));
            Party.Add(new Pokemon(PokemonDatabase.Get("Garganacl")!, 88, new Random(1)));
        }

        public int Count => Story.Var("VAR_PALDEA_MOCHI");

        public string[] There() => Valley.People.Where(p => (p.ShownBy == null || Story.Has(p.ShownBy)) && (p.HiddenBy == null || !Story.Has(p.HiddenBy))).Select(p => p.Key).ToArray();

        public string[] In(string room)
        {
            var map = rooms(room);
            foreach (var person in map.Everyone) person.Forced = null;
            map.ApplyPresence(Story.Has);
            return map.NPCs.Select(n => n.Id ?? "").ToArray();
        }

        public HeadlessScriptHost Play(string file, string script, BattleOutcome wild = BattleOutcome.Won, BattleOutcome battle = BattleOutcome.Won, string? self = null, params int[] answers)
        {
            bool room = char.IsUpper(file[0]);
            var map = room ? rooms(file) : null;
            if (map != null) In(file);
            var host = new HeadlessScriptHost(Story, Party, Bag)
            {
                Fight = who => who == null ? wild : battle, Map = map, OpenMap = room ? null : Valley,
                OpenMapNamed = n => n == Name ? Valley : null, Region = RegionDatabase.Paldea, Rules = Rules
            };
            if (map != null)
            {
                var way = map.Warps.OrderByDescending(w => w.SourceY).First();
                host.PlayerTile = (way.SourceX, way.SourceY - 1);
                host.PlayerFacing = Direction.Up;
            }
            foreach (int a in answers) host.Answers.Enqueue(a);
            var runner = new ScriptRunner(ScriptLibrary.Default, host);
            runner.Start(ScriptLibrary.Default.Find(script, file) ?? throw new InvalidOperationException($"no script {file}.{script}"), self == null ? null : map!.Everyone.Single(n => n.Id == self));
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }

        /// <summary>The trigger of the valley that waits for the count as it stands, and its script played.</summary>
        public HeadlessScriptHost Cross(string script, BattleOutcome wild = BattleOutcome.Won, BattleOutcome battle = BattleOutcome.Won)
        {
            var trigger = Valley.Triggers.Single(t => t.Script == script && t.Value == Count);
            Assert.Equal("VAR_PALDEA_MOCHI", trigger.Variable);
            return Play(trigger.Place, script, wild, battle);
        }

        public string? Next() => Objectives.All.Where(o => o.Name.StartsWith("paldeaMochi", StringComparison.Ordinal)).OrderBy(o => o.Id).FirstOrDefault(o => !o.Done(Story))?.Name;
    }

    private static string[] Fights(HeadlessScriptHost host) => host.Log.Where(l => l.StartsWith("battle ", StringComparison.Ordinal) || l.Contains("battle Pecharunt", StringComparison.Ordinal)).ToArray();

    [Fact]
    public void ThePlushWaitsForBothTalesAndIsLookedAtOnce()
    {
        foreach (var (blueberry, ogerpon) in new[] { (10, true), (11, false) })
        {
            var early = new Game();
            early.Story.SetVar("VAR_PALDEA_BLUEBERRY", blueberry);
            if (!ogerpon) early.Story.Unset("FLAG_PALDEA_OGERPON_CAUGHT");
            early.Play(Shop, "OnEnter");
            Assert.DoesNotContain("mochi_plush", early.In(Shop));
        }
        // An older save past both finds it the next time it comes in, with no story version
        var g = new Game();
        Assert.Equal("paldeaMochiPlush", g.Next());
        g.Play(Shop, "OnEnter");
        Assert.Contains("mochi_plush", g.In(Shop));
        g.Play(Shop, "ThePlush", self: "mochi_plush");
        Assert.Equal(1, g.Count);
        int before = g.Story.Revision;
        g.Play(Shop, "OnEnter");
        Assert.Equal(before, g.Story.Revision);
        Assert.DoesNotContain("mochi_plush", g.In(Shop));
        // The house as it always was for anyone whose first morning it is
        var first = new Game();
        first.Story.SetVar("VAR_PALDEA_STORY", 0);
        Assert.Contains(first.Play(Home, "OnEnter").Transcript, l => l.Text.Contains("student council", StringComparison.Ordinal));
    }

    [Theory]
    [InlineData("Sprigatito", "a", false)]
    [InlineData("Fuecoco", "b", true)]
    [InlineData("Quaxly", "c", false)]
    public void TheNightRunsFromTheLetterToTheMorning(string starter, string nemonas, bool lostEveryTime)
    {
        var g = new Game(starter: starter);
        g.Play(Shop, "OnEnter");
        g.Play(Shop, "ThePlush", self: "mochi_plush");

        // Home: the three at the table, the letter, and nobody leaves before the player says so
        Assert.Equal("paldeaMochiHome", g.Next());
        foreach (string who in new[] { "nemona_home", "arven_home", "penny_home" }) Assert.Contains(who, g.In(Home));
        g.Play(Home, "OnEnter");
        Assert.Equal(2, g.Count);
        g.Play(Home, "FriendsAtTheTable", self: "arven_home", answers: 1);
        Assert.Equal(2, g.Count);
        Assert.Contains("kieran_club", g.In(Club));
        Assert.Contains(g.Play(Home, "FriendsAtTheTable", self: "nemona_home").Log, l => l.Contains(Name, StringComparison.Ordinal));
        Assert.Equal(3, g.Count);
        Assert.DoesNotContain("nemona_home", g.In(Home));
        foreach (string who in new[] { "kieran_club", "carmine_club" }) Assert.DoesNotContain(who, g.In(Club));

        // Off the bus, the grandparents' house, the square
        foreach (string who in new[] { "caretaker_stop", "nemona_stop", "arven_stop", "penny_stop" }) Assert.Contains(who, g.There());
        Assert.DoesNotContain("carmine_square", g.There());
        g.Play(Town, "OnEnter");
        Assert.Equal(4, g.Count);
        Assert.Equal("paldeaMochiHouse", g.Next());
        foreach (string who in new[] { "kieran_guests", "nemona_guests", "kitakami_grandmother" }) Assert.Contains(who, g.In(House));
        g.Play(House, "OnEnter");
        Assert.Equal(5, g.Count);
        Assert.Equal("paldeaMochiSquare", g.Next());
        Assert.Empty(Fights(g.Cross("TwoChampions")));
        Assert.Equal(6, g.Count);

        // Film night, and the remote control where the pickles are
        Assert.Equal("paldeaMochiCenter", g.Next());
        Assert.Contains("nemona_center", g.In(Center));
        Assert.DoesNotContain("briar_center", g.In(Center));
        g.Play(Center, "OnEnter");
        Assert.Equal(7, g.Count);
        Assert.DoesNotContain("nemona_center", g.In(Center));
        Assert.Equal("paldeaMochiRemote", g.Next());
        g.Play(Center, "TheTable");
        g.Play(Center, "TheTelevision");
        g.Play(Center, "FriendsInTheCenter", self: "penny_center");
        Assert.Equal(7, g.Count);
        g.Play(Center, "TheFridge");
        Assert.Equal(8, g.Count);

        // Out of the door: the village's own are abed or dancing
        Assert.Equal("paldeaMochiNemona", g.Next());
        foreach (string who in new[] { "tatsu_night", "mina_night" }) Assert.Contains(who, g.There());
        foreach (string who in new[] { "mossui_old_man", "kitakami_tatsu", "kitakami_mina", "hall_keeper", "festival_dancer", "mask_seller" }) Assert.DoesNotContain(who, g.There());
        HeadlessScriptHost Fight(Func<BattleOutcome, HeadlessScriptHost> play)
        {
            int count = g.Count;
            if (lostEveryTime)
            {
                play(BattleOutcome.Lost);
                Assert.Equal(count, g.Count); // (and the same battle is asked again)
            }
            return play(BattleOutcome.Won);
        }
        Assert.Equal("battle paldea_mochi_tatsu and paldea_mochi_mina with paldea_mochi_kieran_1 Won", Assert.Single(Fights(Fight(o => g.Play(Town, "OnEnter", battle: o)))));
        Assert.Equal(9, g.Count);
        Assert.DoesNotContain("tatsu_night", g.There());
        Assert.DoesNotContain("kitakami_grandmother", g.In(House));
        foreach (string who in new[] { "grandmother_hall", "grandfather_hall" }) Assert.Contains(who, g.There());
        Assert.Equal("battle paldea_mochi_grandmother and paldea_mochi_grandfather with paldea_mochi_kieran_1 Won", Assert.Single(Fights(Fight(o => g.Cross("TheRecipe", battle: o)))));
        Assert.Equal(10, g.Count);
        Assert.DoesNotContain("arven_center", g.In(Center));
        Assert.Equal("paldeaMochiWell", g.Next());

        // The well: walked into, or come to out of a door or by Fly after a battle lost
        Assert.Contains("pecharunt_well", g.There());
        Assert.Equal("battle paldea_mochi_arven and paldea_mochi_penny with paldea_mochi_kieran_2 Won",
            Assert.Single(Fights(lostEveryTime ? Fight(o => o == BattleOutcome.Lost ? g.Cross("FourMochi", battle: o) : g.Play(Town, "OnEnter")) : g.Cross("FourMochi"))));
        Assert.Equal(11, g.Count);
        Assert.Equal("paldeaMochiPlaza", g.Next());

        // The plaza: Nemona by the starter she knows, and the peach, which a battle lost begins again without her
        foreach (string who in new[] { "nemona_plaza", "pecharunt_plaza", "carmine_plaza", "keeper_plaza", "child_plaza" }) Assert.Contains(who, g.There());
        if (lostEveryTime)
        {
            g.Cross("TheLastOneAwake", battle: BattleOutcome.Lost);
            Assert.Equal(11, g.Count);
            Assert.Equal(2, Fights(g.Cross("TheLastOneAwake", wild: BattleOutcome.Lost)).Length);
            Assert.Equal(12, g.Count);
            Assert.StartsWith("wildbattle Pecharunt 88 ", Assert.Single(Fights(g.Cross("TheLastOneAwake"))));
        }
        else
        {
            var fights = Fights(g.Cross("TheLastOneAwake"));
            Assert.Equal($"battle paldea_mochi_nemona_{nemonas} Won", fights[0]);
            Assert.StartsWith("wildbattle Pecharunt 88 ", fights[1]);
        }
        Assert.Equal(13, g.Count);
        var caught = g.Party.Members.Single(p => p.Species.Name == "Pecharunt");
        Assert.Equal((88, "Poison Puppeteer"), (caught.Level, caught.Ability?.Name));
        Assert.DoesNotContain("pecharunt_plaza", g.There());

        // The morning after, and everyone where they were
        foreach (string who in new[] { "kieran_morning", "carmine_morning", "nemona_morning", "arven_morning", "penny_morning" }) Assert.Contains(who, g.In(Center));
        g.Play(Center, "OnEnter");
        Assert.Equal(14, g.Count);
        Assert.Null(g.Next());
        Assert.Equal(5, g.Bag.GetQuantity(ItemDatabase.Get("Pecha Berry")!));
        foreach (string who in new[] { "briar_center", "academy_student_center" }) Assert.Contains(who, g.In(Center));
        Assert.Contains("kitakami_grandmother", g.In(House));
        foreach (string who in new[] { "carmine_square", "mossui_old_man", "mossui_child", "kitakami_tatsu", "hall_keeper", "festival_berries", "mask_seller" }) Assert.Contains(who, g.There());
        foreach (string flag in g.Story.Flags.Where(f => f.StartsWith("FLAG_PALDEA_MOCHI_", StringComparison.Ordinal))) Assert.Equal("FLAG_PALDEA_MOCHI_COACHES", flag);
        foreach (string who in new[] { "kieran_club", "carmine_club", "nemona_club", "arven_club", "penny_club" }) Assert.Contains(who, g.In(Club));
        // Nothing of it is played twice
        int before = g.Story.Revision;
        foreach (var (file, script) in new[] { (Shop, "OnEnter"), (Home, "OnEnter"), (Town, "OnEnter"), (House, "OnEnter"), (Center, "OnEnter"), (Center, "TheFridge"), (Center, "TheTable") })
            Assert.Empty(Fights(g.Play(file, script)));
        Assert.Equal(before, g.Story.Revision);
    }

    [Fact]
    public void ARunThatCatchesNothingLetsItRollAway()
    {
        var g = new Game(12) { Rules = RunRules.Normal with { NoCatching = true } };
        foreach (string flag in new[] { "ON", "NIGHT", "AT_PLAZA" }) g.Story.Set("FLAG_PALDEA_MOCHI_" + flag);
        g.Cross("TheLastOneAwake");
        Assert.Equal(13, g.Count);
        Assert.DoesNotContain(g.Party.Members, p => p.Species.Name == "Pecharunt");
        Assert.DoesNotContain("pecharunt_plaza", g.There());
    }

    [Fact]
    public void ABallThatHoldsItIsAsGoodAsItsOwnMind()
    {
        var g = new Game(12);
        foreach (string flag in new[] { "ON", "NIGHT", "AT_PLAZA" }) g.Story.Set("FLAG_PALDEA_MOCHI_" + flag);
        var end = g.Cross("TheLastOneAwake", wild: BattleOutcome.Caught);
        Assert.Equal(13, g.Count);
        Assert.Contains(end.Transcript, l => l.Text.StartsWith("You caught it!", StringComparison.Ordinal));
        // (the battle itself gave it: the script gives no second one)
        Assert.DoesNotContain(end.Log, l => l.StartsWith("givepokemon", StringComparison.Ordinal));
        Assert.False(g.Story.Has("FLAG_PALDEA_MOCHI_CAUGHT"));
    }

    [Fact]
    public void OgerponAndTheThreeKnowWhoItIs()
    {
        string[] Said(params string[] team)
        {
            var g = new Game(12);
            foreach (string flag in new[] { "ON", "NIGHT", "AT_PLAZA" }) g.Story.Set("FLAG_PALDEA_MOCHI_" + flag);
            foreach (string who in team) g.Party.Add(new Pokemon(PokemonDatabase.Get(who)!, 70, new Random(3)));
            return g.Cross("TheLastOneAwake").Transcript.Select(l => l.Text).ToArray();
        }
        Assert.DoesNotContain(Said(), l => l.Contains("Ogerpon", StringComparison.Ordinal) || l.Contains("old master", StringComparison.Ordinal));
        Assert.Contains(Said("Ogerpon"), l => l.Contains("Ogerpon's ball", StringComparison.Ordinal));
        foreach (string who in new[] { "Okidogi", "Munkidori", "Fezandipiti" }) Assert.Contains(Said(who), l => l.Contains("old master", StringComparison.Ordinal));
    }

    /// <summary>Every scene of the night on the open map, played and skipped (<c>SceneSkipTests</c> leaves them to this).</summary>
    [Fact]
    public void EveryOpenScenePlayedAndSkippedLeavesTheSame()
    {
        foreach (var (file, script, count, flags) in new (string, string, int, string)[]
        {
            (Town, "OnEnter", 3, "AT_STOP"), (Town, "TwoChampions", 5, "IN_SQUARE"), (Town, "OnEnter", 8, "NIGHT DANCERS"), (Town, "FourMochi", 10, "NIGHT AT_WELL"),
            ("kitakami_hall", "TheRecipe", 9, "NIGHT AT_HALL"), ("kitakami_loyalty_plaza", "TheLastOneAwake", 11, "NIGHT AT_PLAZA"), ("kitakami_loyalty_plaza", "TheLastOneAwake", 12, "NIGHT AT_PLAZA")
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Paldea, OpenMap = Valley, OpenMapNamed = n => n == Name ? Valley : null };
                host.Story.SetVar("VAR_PALDEA_MOCHI", count);
                host.Story.ChooseStarter("Quaxly");
                foreach (string flag in flags.Split(' ').Append("ON")) host.Story.Set("FLAG_PALDEA_MOCHI_" + flag);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 88, new Random(0)));
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Garganacl")!, 88, new Random(1)));
                int before = host.Story.Revision;
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.True(host.Story.Revision > before, $"{file}.{script} at {count} did nothing");
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script} at {count}\n{ends[0]}\n{ends[1]}");
        }
    }

    [Fact]
    public void TheThreeGuestsOfTheClubBattleOnceADayTwoAgainstTwoForPoints()
    {
        var g = new Game(14);
        g.Story.Set("FLAG_PALDEA_MOCHI_COACHES");
        foreach (var (who, script, team, daily) in new[] { ("nemona_club", "NemonaGuest", "paldea_guest_nemona_a", "NEMONA"), ("arven_club", "ArvenGuest", "paldea_guest_arven", "ARVEN"), ("penny_club", "PennyGuest", "paldea_guest_penny", "PENNY") })
        {
            Assert.True(TrainerDatabase.Get(team, "paldea")!.DoubleBattle, team);
            int points = g.Story.Var(BlueberryPoints.Variable);
            Assert.Empty(Fights(g.Play(Club, script, self: who, answers: 1)));
            Assert.Equal($"battle {team} Won", Assert.Single(Fights(g.Play(Club, script, self: who))));
            Assert.Equal(points + 60, g.Story.Var(BlueberryPoints.Variable));
            Assert.Empty(Fights(g.Play(Club, script, self: who)));
            Assert.True(g.Story.Has("FLAG_DAILY_PALDEA_BB_" + daily));
        }
    }

    [Fact]
    public void EveryBattleOfTheNightHasTheNightsSongAndItsPeopleStandWhereTheyCanBeComeTo()
    {
        foreach (string id in new[] { "tatsu", "mina", "grandmother", "grandfather", "arven", "penny", "nemona_a", "nemona_b", "nemona_c", "kieran_1", "kieran_2" })
        {
            var record = TrainerDatabase.Get("paldea_mochi_" + id, "paldea");
            Assert.NotNull(record);
            Assert.All(record!.Party, m => Assert.InRange(m.Level, 79, 87));
        }
        Assert.True(MusicLibrary.Exists("paldea/battle_mochi"));
        // (KitakamiTests walks the whole valley to everyone who stands there, these among them)
        Assert.Equal(13, Valley.People.Count(p => p.Moves == OpenPersonMoves.Dance));
    }

    /// <summary>A dancer stands still to the rules, and the picture keeps them within a step of their place, everyone on one beat.</summary>
    [Fact]
    public void WhoeverDancesNeverLeavesTheirPlace()
    {
        var dancer = Valley.People.First(p => p.Moves == OpenPersonMoves.Dance);
        Assert.Null(dancer.Walk);
        float most = 0f;
        for (int i = 0; i < 400; i++)
        {
            var (aside, up, turn) = OpenFigureDraw.DanceAt(i * 0.02);
            Assert.InRange(aside, -OpenFigureDraw.DanceStep, OpenFigureDraw.DanceStep);
            Assert.InRange(up, 0f, OpenFigureDraw.DanceHop);
            Assert.InRange(turn, -OpenFigureDraw.DanceSwing, OpenFigureDraw.DanceSwing);
            most = MathF.Max(most, MathF.Abs(aside));
        }
        Assert.True(most > OpenFigureDraw.DanceStep * 0.9f);
        // The dance goes round: four beats on it stands as it stood
        var a = OpenFigureDraw.DanceAt(0.3);
        var b = OpenFigureDraw.DanceAt(0.3 + 4 * OpenFigureDraw.DanceBeat);
        Assert.Equal(a.Aside, b.Aside, 3);
    }

    [Fact]
    public void ASecondTrainerBattlesAsSomeoneOfTheDataToo()
    {
        var battle = ScriptParser.Parse("test", "script A\n  battle one as \"paldea_mochi_tatsu\" and two as \"paldea_mochi_mina\" with \"paldea_mochi_kieran_1\"\n")[0].Everything().Single(i => i.Op == Op.Battle);
        Assert.Equal(("one", "paldea_mochi_tatsu", "two", "paldea_mochi_mina", "paldea_mochi_kieran_1"), (battle.Name, battle.AsTrainer, battle.Other, battle.SecondAs, battle.Partner));
        // Anywhere else in the line it is the first's, as it always was
        battle = ScriptParser.Parse("test", "script A\n  battle one and two canlose as \"paldea_mochi_tatsu\"\n")[0].Everything().Single(i => i.Op == Op.Battle);
        Assert.Equal(("paldea_mochi_tatsu", ""), (battle.AsTrainer, battle.SecondAs));
    }

    [Fact]
    public void PecharuntIsHadInPaldea() =>
        Assert.True(SpeciesSources.Of(RegionDatabase.Paldea).Has("Pecharunt"));
}
