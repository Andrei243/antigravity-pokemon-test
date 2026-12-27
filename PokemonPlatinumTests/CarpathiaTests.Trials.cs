using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The gyms' trials that are walked (plan 46 · CP20 and CP25, their owed trials): Ecaterina's candle, asked for before her
/// battle and carried through the castle's halls (its rules are <see cref="CandleWalkTests"/>'s), and Octavian's slate of
/// riddles, read before the stone faces of the plateau.
/// </summary>
public partial class CarpathiaTests
{
    private const string FacesVar = "VAR_CARPATHIA_FACES";

    /// <summary>Octavian's trial done, for the tests of what comes after his badge.</summary>
    private static void ReadTheFaces(StoryState story) => story.SetVar(FacesVar, 5);

    private StoryState TrialsStory()
    {
        var story = new StoryState();
        StoryMigration.BeginNewGame(story, ScriptLibrary.Default);
        story.SetVar("VAR_CARPATHIA_STORY", 9);
        return story;
    }

    [Fact]
    public void EcaterinaHandsOverACandleBeforeHerBattle()
    {
        var story = TrialsStory();

        // Turned down: no candle, no battle
        var no = CoastHost(story, "CetateaCorbului_Gym");
        no.Answers.Enqueue(1);
        Play(no, "CetateaCorbului_Gym", "Leader", "umbrescu");
        Assert.Equal(0, story.Var(CandleWalk.FlameVar));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Ghost"));

        // Taken: whole, as the rules have it, and the player in the halls, with no battle yet
        var yes = CoastHost(story, "CetateaCorbului_Gym");
        Play(yes, "CetateaCorbului_Gym", "Leader", "umbrescu");
        Assert.Equal(CandleWalk.Full, story.Var(CandleWalk.FlameVar));
        Assert.Contains(yes.Log, l => l.Contains(CandleWalk.MapName));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Ghost"));

        // Blown out: nothing carried, and she asks again
        Play(CoastHost(story, CandleWalk.MapName), CandleWalk.MapName, CandleWalk.OutScript);
        Assert.Equal(0, story.Var(CandleWalk.FlameVar));
        Assert.False(story.Has(CandleWalk.CarriedFlag));
        // The altar says nothing to whoever comes to it with no candle
        var empty = CoastHost(story, CandleWalk.MapName);
        Play(empty, CandleWalk.MapName, "Altar");
        Assert.Empty(empty.Transcript);

        // Carried: the battle, the badge, and never asked again
        CandleWalk.Light(story);
        Play(CoastHost(story, CandleWalk.MapName), CandleWalk.MapName, "Altar");
        Assert.True(story.Has(CandleWalk.CarriedFlag));
        var battle = CoastHost(story, "CetateaCorbului_Gym");
        Play(battle, "CetateaCorbului_Gym", "Leader", "umbrescu");
        Assert.DoesNotContain(battle.Asked, a => a.Question.Contains("candle"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Ghost"));
    }

    [Fact]
    public void OctaviansRiddlesAreReadBeforeTheFacesTheyMean()
    {
        var story = TrialsStory();
        // Without the slate a face says nothing
        var bare = CoastHost(story, null);
        Play(bare, "platoul_chipurilor", "FaceOfTheEvening");
        Assert.Empty(bare.Transcript);
        Assert.Empty(bare.Asked);

        Play(CoastHost(story, "Chipeana_Gym"), "Chipeana_Gym", "Leader", "chipescu");
        Assert.Equal(1, story.Var(FacesVar));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Psychic"));

        string[] right = { "FaceOfTheEvening", "FaceInTheGrass", "FaceOfTheMorning", "FaceOverTheRoofs" };
        string[] all = right.Concat(new[] { "FaceOfTheWest", "FaceOfTheEast" }).ToArray();
        for (int riddle = 1; riddle <= 4; riddle++)
        {
            // Every other face is the wrong one, and nothing is lost by it
            foreach (string wrong in all.Where(f => f != right[riddle - 1]))
            {
                Play(CoastHost(story, null), "platoul_chipurilor", wrong);
                Assert.Equal(riddle, story.Var(FacesVar));
            }
            // The right one passed by with a no is still to be read
            var no = CoastHost(story, null);
            no.Answers.Enqueue(1);
            Play(no, "platoul_chipurilor", right[riddle - 1]);
            Assert.Equal(riddle, story.Var(FacesVar));
            // He doesn't battle until all four are read
            Play(CoastHost(story, "Chipeana_Gym"), "Chipeana_Gym", "Leader", "chipescu");
            Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Psychic"));

            Play(CoastHost(story, null), "platoul_chipurilor", right[riddle - 1]);
            Assert.Equal(riddle + 1, story.Var(FacesVar));
        }
        var done = CoastHost(story, null);
        Play(done, "platoul_chipurilor", "FaceOfTheWest");
        Assert.Empty(done.Transcript);

        Play(CoastHost(story, "Chipeana_Gym"), "Chipeana_Gym", "Leader", "chipescu");
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Psychic"));
    }

    /// <summary>Vasile's trial done, for the tests of what comes after his badge.</summary>
    private static void BringTheFlockHome(StoryState story) => story.SetVar(FlockDrive.Var, FlockDrive.Done);

    [Fact]
    public void VasileSendsForHisLambsBeforeHisBattle()
    {
        var story = TrialsStory();
        // Turned down: no drive, no battle
        var no = CoastHost(story, "ColtulVantului_Gym");
        no.Answers.Enqueue(1);
        Play(no, "ColtulVantului_Gym", "Leader", "stancu");
        Assert.Equal(0, story.Var(FlockDrive.Var));
        // Taken: down in the lower meadow with the drive under way, and still no battle
        Play(CoastHost(story, "ColtulVantului_Gym"), "ColtulVantului_Gym", "Leader", "stancu");
        Assert.Equal(FlockDrive.Under, story.Var(FlockDrive.Var));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Rock"));
        // Rained on, it is asked for again
        Play(CoastHost(story, null), FlockDrive.File, FlockDrive.LostScript);
        Assert.Equal(0, story.Var(FlockDrive.Var));
        // All home: the battle and the badge, and never asked again
        Play(CoastHost(story, null), FlockDrive.File, FlockDrive.WonScript);
        Assert.Equal(FlockDrive.Done, story.Var(FlockDrive.Var));
        var battle = CoastHost(story, "ColtulVantului_Gym");
        Play(battle, "ColtulVantului_Gym", "Leader", "stancu");
        Assert.DoesNotContain(battle.Asked, a => a.Question.Contains("rain"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Rock"));
    }

    /// <summary>Viorica's trial done, for the tests of what comes after her badge.</summary>
    private static void RunTheSledge(StoryState story) => story.SetVar(SledgeRide.Var, SledgeRide.Done);

    [Fact]
    public void VioricaLendsHerSledgeBeforeHerBattle()
    {
        var story = TrialsStory();
        var no = CoastHost(story, "Brumari_Gym");
        no.Answers.Enqueue(1);
        Play(no, "Brumari_Gym", "Leader", "ghetaru");
        Assert.Equal(0, story.Var(SledgeRide.Var));
        Assert.False(story.Has(SledgeRide.WatchesFlag));
        Play(CoastHost(story, "Brumari_Gym"), "Brumari_Gym", "Leader", "ghetaru");
        Assert.Equal(SledgeRide.Under, story.Var(SledgeRide.Var));
        Assert.True(story.Has(SledgeRide.WatchesFlag));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Ice"));
        // Too late, it is asked for again
        Play(CoastHost(story, null), SledgeRide.File, SledgeRide.LostScript);
        Assert.Equal(0, story.Var(SledgeRide.Var));
        Assert.False(story.Has(SledgeRide.WatchesFlag));
        // In time: the battle and the badge, and never asked again
        story.Set(SledgeRide.WatchesFlag);
        Play(CoastHost(story, null), SledgeRide.File, SledgeRide.WonScript);
        Assert.Equal(SledgeRide.Done, story.Var(SledgeRide.Var));
        Assert.False(story.Has(SledgeRide.WatchesFlag));
        var battle = CoastHost(story, "Brumari_Gym");
        Play(battle, "Brumari_Gym", "Leader", "ghetaru");
        Assert.DoesNotContain(battle.Asked, a => a.Question.Contains("sledge"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Ice"));
    }

    /// <summary>Nicoleta's and Pavel's trials done, for the tests of what comes after their badges.</summary>
    private static void SailTheBuoys(StoryState story) => story.SetVar(BuoyCourse.Var, BuoyCourse.Done);
    private static void RingTheBells(StoryState story) => story.SetVar(BellGlide.Var, BellGlide.Done);

    [Fact]
    public void NicoletaLendsHerSkiffBeforeHerBattle()
    {
        var story = TrialsStory();
        var no = CoastHost(story, "Pescarusa_Gym");
        no.Answers.Enqueue(1);
        Play(no, "Pescarusa_Gym", "Leader", "valureanu");
        Assert.Equal(0, story.Var(BuoyCourse.Var));
        Assert.False(story.Has(BuoyCourse.WatchesFlag));
        Play(CoastHost(story, "Pescarusa_Gym"), "Pescarusa_Gym", "Leader", "valureanu");
        Assert.Equal(BuoyCourse.Under, story.Var(BuoyCourse.Var));
        Assert.True(story.Has(BuoyCourse.WatchesFlag));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Water"));
        // What it lets the player do is the trial's alone: the story has granted nothing
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        // Too late, it is asked for again
        Play(CoastHost(story, null), BuoyCourse.File, BuoyCourse.LostScript);
        Assert.Equal(0, story.Var(BuoyCourse.Var));
        Assert.False(story.Has(BuoyCourse.WatchesFlag));
        // In time: the battle and the badge, and never asked again
        story.Set(BuoyCourse.WatchesFlag);
        Play(CoastHost(story, null), BuoyCourse.File, BuoyCourse.WonScript);
        Assert.Equal(BuoyCourse.Done, story.Var(BuoyCourse.Var));
        Assert.False(story.Has(BuoyCourse.WatchesFlag));
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        var battle = CoastHost(story, "Pescarusa_Gym");
        Play(battle, "Pescarusa_Gym", "Leader", "valureanu");
        Assert.DoesNotContain(battle.Asked, a => a.Question.Contains("take her out"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Water"));
        // A save that won the badge before there was a trial is not asked either
        story.SetVar(BuoyCourse.Var, 0);
        var later = CoastHost(story, "Pescarusa_Gym");
        Play(later, "Pescarusa_Gym", "Leader", "valureanu");
        Assert.DoesNotContain(later.Asked, a => a.Question.Contains("take her out"));
    }

    [Fact]
    public void PavelLendsHisWingBeforeHisBattle()
    {
        var story = TrialsStory();
        var no = CoastHost(story, "Plaureni_Gym");
        no.Answers.Enqueue(1);
        Play(no, "Plaureni_Gym", "Leader", "stufaru");
        Assert.Equal(0, story.Var(BellGlide.Var));
        Assert.False(story.Has(BellGlide.WatchesFlag));
        Play(CoastHost(story, "Plaureni_Gym"), "Plaureni_Gym", "Leader", "stufaru");
        Assert.Equal(BellGlide.Under, story.Var(BellGlide.Var));
        Assert.True(story.Has(BellGlide.WatchesFlag));
        Assert.False(story.HasBadge(RegionDatabase.Carpathia, "Flying"));
        // What it lets the player do is the trial's alone: the story has granted nothing
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        // Too late, it is asked for again
        Play(CoastHost(story, null), BellGlide.File, BellGlide.LostScript);
        Assert.Equal(0, story.Var(BellGlide.Var));
        Assert.False(story.Has(BellGlide.WatchesFlag));
        // In time: the battle and the badge, and never asked again
        story.Set(BellGlide.WatchesFlag);
        Play(CoastHost(story, null), BellGlide.File, BellGlide.WonScript);
        Assert.Equal(BellGlide.Done, story.Var(BellGlide.Var));
        Assert.False(story.Has(BellGlide.WatchesFlag));
        Assert.Equal(MovementGrants.None, OpenGrants.Of(story, RegionDatabase.Carpathia));
        var battle = CoastHost(story, "Plaureni_Gym");
        Play(battle, "Plaureni_Gym", "Leader", "stufaru");
        Assert.DoesNotContain(battle.Asked, a => a.Question.Contains("Will you fly"));
        Assert.True(story.HasBadge(RegionDatabase.Carpathia, "Flying"));
        // A save that won the badge before there was a trial is not asked either
        story.SetVar(BellGlide.Var, 0);
        var later = CoastHost(story, "Plaureni_Gym");
        Play(later, "Plaureni_Gym", "Leader", "stufaru");
        Assert.DoesNotContain(later.Asked, a => a.Question.Contains("Will you fly"));
    }

    [Fact]
    public void EveryFaceIsStoodBeforeOnFoot()
    {
        var map = Open.Value;
        var walk = Walked.Value.Open["Carpathia"];
        foreach (var (marker, script) in new[]
        {
            ("face_evening", "FaceOfTheEvening"), ("face_grass", "FaceInTheGrass"), ("face_morning", "FaceOfTheMorning"),
            ("face_roofs", "FaceOverTheRoofs"), ("face_west", "FaceOfTheWest"), ("face_east", "FaceOfTheEast")
        })
        {
            var at = map.Marker(marker)!.Pos;
            Assert.True(walk.Reaches(at), $"{marker} is never reached");
            // The marker is in its own face's ring and in no other trigger of the plateau's
            var on = map.Triggers.Where(t => t.Shape.Contains(at with { Y = at.Y + 800 })).Select(t => t.Script).ToList();
            Assert.Equal(new[] { script }, on);
        }
    }
}
