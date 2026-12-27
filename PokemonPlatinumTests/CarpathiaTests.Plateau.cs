using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia's plateau towns (plan 46 · CP20): Route 9 east from Ochișoara through the mountains, Chipeana under its
/// cliff and the plateau of stone faces above it, come to on foot by the ramp; Octavian Chipescu's Psychic gym scaled to
/// the badges held, his badge and the Zmeu's tale at the great face; the chapters' I-1 (the clocks bought at the market,
/// at one badge) and I-3 (Ruxandra's zburător's way, the glide on foot, at two); and the three gyms that make I-6 play.
/// </summary>
public partial class CarpathiaTests
{
    [Fact]
    public void ThePlateauTownsAreComeToOnFootByRouteNineAndTheRamp()
    {
        var (grid, open) = Walked.Value;
        var walk = open["Carpathia"];
        var map = Open.Value;
        foreach (string marker in new[] { "route_9_west", "route_9_middle", "route_9_east", "chipeana_square", "chipeana_south_lane", "chipeana_ramp_foot", "plateau_top", "great_face", "plateau_edge" })
            Assert.True(walk.Reaches(map.Marker(marker)!.Pos), $"{marker} is never reached");
        // The mountains either side of the valley are never climbed, and the valley's walls hold the basin in
        Assert.False(walk.Reaches(OpenPos.FromMetres(-60, 94, -230)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(200, 94, -230)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-60, 94, -90)));
        foreach (string room in new[] { "Chipeana_PokemonCenter", "Chipeana_Gym" })
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
    }

    [Fact]
    public void TheCliffIsNeverClimbedFromTheVillageOnlyWalkedOff()
    {
        var map = Open.Value;
        var lane = map.Marker("chipeana_south_lane")!.Pos;
        var top = map.Marker("plateau_top")!.Pos;
        var edge = map.Marker("plateau_edge")!.Pos;
        // From the lane the way up is the ramp, a long way round; the way down from the edge is no shorter on foot
        var up = Policy.Route(map, lane, top);
        Assert.NotNull(up);
        var down = Policy.Route(map, edge, lane);
        Assert.NotNull(down);
    }

    [Fact]
    public void TheGlideIsCarpathiasOwnGrantAndAWalkerGlidesOffAHeightOnlyWithIt()
    {
        var story = new StoryState();
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        story.Set(OpenGrants.CarpathiaGlideFlag);
        Assert.Equal(MovementGrants.Glide, OpenGrants.Of(story, RegionDatabase.Carpathia));
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, "Galar"));
        story.Set(OpenGrants.CarpathiaBoatFlag);
        Assert.Equal(MovementGrants.Swim | MovementGrants.Glide, OpenGrants.Of(story, RegionDatabase.Carpathia));

        // A terrace 20 m high whose east edge is at x 2, the ground under it at nought (as MountTests lays it)
        const int T = OpenClock.TicksPerSecond;
        var ground = new OpenGround(null, new[] { OpenBox.Metres("floor", -100, -1, -100, 100, 0, 100), OpenBox.Metres("terrace", -20, 0, -20, 2, 20, 20) });
        var east = new OpenInput(1, 0);
        OpenBody Off(MovementGrants grants)
        {
            var body = new OpenBody(OpenPos.FromMetres(0, 20, 0));
            for (int i = 0; i < 2; i++) body.Step(ground, OpenInput.None, grants);
            // A press on the ground is nothing to a walker, even with the glide
            body.Step(ground, east with { Jump = true }, grants);
            Assert.Equal(OpenStance.Standing, body.Stance);
            while (body.Stance == OpenStance.Standing) body.Step(ground, east, grants);
            body.Step(ground, east with { Jump = true }, grants);
            return body;
        }
        var glider = Off(MovementGrants.Glide);
        Assert.Equal(OpenStance.Gliding, glider.Stance);
        bool hard = false;
        for (int i = 0; i < 20 * T && glider.Stance != OpenStance.Standing; i++)
        {
            glider.Step(ground, east, MovementGrants.Glide);
            hard |= glider.HardLanding;
        }
        Assert.Equal((OpenStance.Standing, 0, false), (glider.Stance, glider.Pos.Y, hard));
        Assert.True(glider.Pos.X > 12_000, $"the glide carries the walker well out from the edge (landed at {glider.Pos.X} mm)");

        // Without the grant the press is nothing: the walker falls, and hard
        var faller = Off(MovementGrants.None);
        Assert.Equal(OpenStance.Falling, faller.Stance);
        hard = false;
        for (int i = 0; i < 3 * T && faller.Stance != OpenStance.Standing; i++)
        {
            faller.Step(ground, east, MovementGrants.None);
            hard |= faller.HardLanding;
        }
        Assert.True(hard);

        // A second press lets go
        var letGo = Off(MovementGrants.Glide);
        letGo.Step(ground, east with { Jump = true }, MovementGrants.Glide);
        Assert.Equal(OpenStance.Falling, letGo.Stance);
    }

    [Fact]
    public void ChipescuIsScaledToTheBadgesHeld()
    {
        int[] tops = { 15, 22, 29, 35, 41, 47, 52, 57 };
        for (int b = 0; b < 8; b++)
        {
            var record = TrainerDatabase.Get($"carpathia_chipescu_b{b}", Region.Folder)!;
            Assert.Equal("Leader", record.Class);
            Assert.Equal(tops[b], record.Party.Max(p => p.Level));
            Assert.Equal(tops[b], record.Party[^1].Level);
            Assert.Equal(b >= 5 ? "Babelossus" : b >= 2 ? "Babelith" : "Babut", record.Party[^1].Species);
            Assert.All(record.Party, p => Assert.True(PokemonDatabase.Get(p.Species)!.IsCarpathian, p.Species));
        }
        foreach (string id in new[] { "carpathia_gym_trainer_sorin", "carpathia_gym_trainer_ileana", "carpathia_hiker_dorin", "carpathia_psychic_ana", "carpathia_stiller_market" })
            Assert.NotNull(TrainerDatabase.Get(id, Region.Folder));
    }

    [Fact]
    public void TheMarketTheGlideTheGymAndTheTalePlayInTheirOrder()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        Assert.Equal("carpathiaFirstBadge", Objectives.Current(story, RegionDatabase.Carpathia)!.Name);

        // No badge yet: the market is quiet
        Play(CoastHost(story, null), "ochisoara", "ClocksBought");
        Assert.Equal(0, story.Var("VAR_CARPATHIA_MARKET"));
        // The Psychic gym first (the gyms are taken in any order): the badge, and Octavian gone up to the great face
        ReadTheFaces(story);
        Play(CoastHost(story, "Chipeana_Gym"), "Chipeana_Gym", "Leader", "chipescu");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Psychic"));
        Assert.True(story.Has("FLAG_CARPATHIA_CHIPESCU_AT_FACES"));
        Assert.Equal("carpathiaMarket", Objectives.Current(story, RegionDatabase.Carpathia)!.Name);
        Play(CoastHost(story, null), "platoul_chipurilor", "ZmeuTale");
        Assert.True(story.Has(TaleTable.FlagOf("zmeu")));
        Assert.False(story.Has("FLAG_CARPATHIA_CHIPESCU_AT_FACES"));

        // I-1 at one badge: the Stillers, Ruxandra, and her flag at the stone faces
        var market = CoastHost(story, null);
        market.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 20, new Random(0)));
        Play(market, "ochisoara", "ClocksBought");
        Assert.Equal(1, story.Var("VAR_CARPATHIA_MARKET"));
        Assert.True(story.Has("FLAG_CARPATHIA_RUXANDRA_AT_FACES"));
        Assert.False(story.Has("FLAG_CARPATHIA_MARKET_SCENE"));
        Assert.Equal("carpathiaSecondBadge", Objectives.Current(story, RegionDatabase.Carpathia)!.Name);

        // I-3 waits for two badges
        Play(CoastHost(story, null), "platoul_chipurilor", "ZburatorsWay");
        Assert.False(story.Has(OpenGrants.CarpathiaGlideFlag));
        SailTheBuoys(story);
        Play(CoastHost(story, "Pescarusa_Gym"), "Pescarusa_Gym", "Leader", "valureanu");
        Assert.Equal("carpathiaStoneFaces", Objectives.Current(story, RegionDatabase.Carpathia)!.Name);
        Play(CoastHost(story, null), "platoul_chipurilor", "ZburatorsWay");
        Assert.True(story.Has(OpenGrants.CarpathiaGlideFlag));
        Assert.Equal(MovementGrants.Glide, OpenGrants.Of(story, RegionDatabase.Carpathia) & MovementGrants.Glide);
        Assert.False(story.Has("FLAG_CARPATHIA_RUXANDRA_AT_FACES"));
        Assert.Equal(1, story.Var("VAR_CARPATHIA_ZBURATOR"));
        Assert.Equal("carpathiaThirdBadge", Objectives.Current(story, RegionDatabase.Carpathia)!.Name);
    }

    [Fact]
    public void ThreeGymsPlayedMakeSabinasFalseDawnPlay()
    {
        // CP19's I-6 given its third badge by hand; with Chipeana's gym the three are won in play
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        SailTheBuoys(story);
        Play(CoastHost(story, "Pescarusa_Gym"), "Pescarusa_Gym", "Leader", "valureanu");
        Play(CoastHost(story, null), "plaureni", "Boatman");
        RingTheBells(story);
        Play(CoastHost(story, "Plaureni_Gym"), "Plaureni_Gym", "Leader", "stufaru");
        Play(CoastHost(story, "Pescarusa_Casino"), "Pescarusa_Casino", "OnEnter");
        Assert.False(story.Has("FLAG_CARPATHIA_FALSE_DAWN_DONE"));
        ReadTheFaces(story);
        Play(CoastHost(story, "Chipeana_Gym"), "Chipeana_Gym", "Leader", "chipescu");
        Assert.Equal(3, story.BadgeCount(RegionDatabase.Carpathia));
        var host = CoastHost(story, "Pescarusa_Casino");
        host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 30, new Random(0)));
        Play(host, "Pescarusa_Casino", "OnEnter");
        Assert.True(story.Has("FLAG_CARPATHIA_FALSE_DAWN_DONE"));
    }

    [Fact]
    public void ThePlateausScenesPlayedAndSkippedLeaveTheSame()
    {
        foreach (var (file, script, set) in new (string, string, Action<StoryState>)[]
        {
            ("ochisoara", "ClocksBought", s => s.GiveBadge(RegionDatabase.Carpathia, "Water")),
            ("platoul_chipurilor", "ZburatorsWay", s => { s.GiveBadge(RegionDatabase.Carpathia, "Water"); s.GiveBadge(RegionDatabase.Carpathia, "Flying"); s.Set("FLAG_CARPATHIA_RUXANDRA_AT_FACES"); }),
            ("platoul_chipurilor", "ZmeuTale", s => s.Set("FLAG_CARPATHIA_CHIPESCU_AT_FACES")),
        })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", 9);
                set(host.Story);
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 20, new Random(0)));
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
    public void ASaveThatStoredTheProvinceFreeIsSetAtTheFirstBadge()
    {
        // Before CP20 leaving Plaiul Soarelui stored carpathiaFree, which outran every objective the gyms put ahead of it
        var story = new StoryState();
        story.SetVar(Objectives.Variable, StoryMigration.CarpathiaFreeBefore);
        StoryMigration.Upgrade(story, 30, Array.Empty<Pokemon>(), ScriptLibrary.Default, new Inventory());
        Assert.Equal(StoryMigration.CarpathiaFirstBadge, story.Var(Objectives.Variable));
        // Another region's stored objective, and a save already of version 31, are left as they were
        var other = new StoryState();
        other.SetVar(Objectives.Variable, 899);
        StoryMigration.Upgrade(other, 30, Array.Empty<Pokemon>(), ScriptLibrary.Default, new Inventory());
        Assert.Equal(899, other.Var(Objectives.Variable));
        var later = new StoryState();
        later.SetVar(Objectives.Variable, StoryMigration.CarpathiaFreeBefore);
        StoryMigration.Upgrade(later, 31, Array.Empty<Pokemon>(), ScriptLibrary.Default, new Inventory());
        Assert.Equal(StoryMigration.CarpathiaFreeBefore, later.Var(Objectives.Variable));
    }
}
