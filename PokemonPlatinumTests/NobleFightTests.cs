using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// A frenzied Noble's fight (plan 23 · Z19; docs/mechanics/rulings.md, "The Nobles"): its charges as a function of time, a
/// strike on a player on its line, balms that stun it, a stun opening the battle and a battle won calming it; and the
/// Survey Corps' rank read from the research.
/// </summary>
public class NobleFightTests
{
    private static readonly (float, float, float, float) Clearing = (5, 4, 31, 10);
    private const float Frame = 1f / 30f;

    private static NobleFight Kleavor(int seed = 7) => new("Kleavor", new Vector2(18, 6), Clearing, seed);

    /// <summary>Steps a fight for so many seconds with the same input every frame.</summary>
    private static void Run(NobleFight fight, float seconds, NobleInput input)
    {
        for (float t = 0; t < seconds && fight.End == NobleEnd.None; t += Frame) fight.Step(Frame, input);
    }

    /// <summary>Steps a fight a frame at a time until it is in <paramref name="phase"/>; how long that took.</summary>
    private static float Until(NobleFight fight, NoblePhase phase, NobleInput input)
    {
        float t = 0;
        for (int i = 0; i < 3000 && fight.Phase != phase && fight.End == NobleEnd.None; i++, t += Frame) fight.Step(Frame, input);
        Assert.Equal(phase, fight.Phase);
        return t;
    }

    [Fact]
    public void ItWatchesWindsUpChargesAlongItsLineAndRecoversInTime()
    {
        var fight = Kleavor();
        // A player far off to the south: it walks toward them and winds up within its longest watch
        var player = new NobleInput(new Vector2(18, 11), Direction.Up, false, false);
        Assert.InRange(Until(fight, NoblePhase.Winding, player), NobleFight.WatchLeast - Frame, NobleFight.WatchMost + Frame);
        var from = fight.ChargeFrom;
        var to = fight.ChargeTo;
        // Its line runs toward the player, as far as the clearing lets it
        Assert.True(to.Y > from.Y);
        Assert.True(to.Y <= 10f);
        var aside = new NobleInput(new Vector2(25, 11), Direction.Up, false, false);
        Assert.InRange(Until(fight, NoblePhase.Charging, aside), NobleFight.WindTime - 2 * Frame, NobleFight.WindTime + 2 * Frame);
        // Halfway through the charge it is halfway along the line
        Run(fight, NobleFight.ChargeTime / 2f, aside);
        Assert.Equal(NoblePhase.Charging, fight.Phase);
        Assert.True(Vector2.Distance(fight.At, Vector2.Lerp(from, to, fight.PhaseShare)) < 0.01f);
        Assert.InRange(Until(fight, NoblePhase.Recovering, aside), 0f, NobleFight.ChargeTime);
        Assert.Equal(to, fight.At);
        Assert.Equal(0, fight.Strikes);
    }

    [Fact]
    public void APlayerOnTheLineIsStruckAndThreeStrikesDriveThemBack()
    {
        var fight = Kleavor();
        // Standing still on its line, the player is struck once by each charge, and the third ends the fight
        Run(fight, 60f, new NobleInput(new Vector2(18, 10), Direction.Up, false, false));
        Assert.Equal(NobleFight.StrikesToLose, fight.Strikes);
        Assert.Equal(NobleEnd.DrivenBack, fight.End);
    }

    [Fact]
    public void BalmsStunItAndAStunOpensTheBattle()
    {
        var fight = Kleavor(3);
        var at = new Vector2(18, 10);
        // Facing it from below, throwing while it isn't charging
        for (int i = 0; i < 600 && fight.Phase != NoblePhase.Stunned; i++)
        {
            at = NobleFight.Dodge(fight, at);
            fight.Step(Frame, NobleFight.Autopilot(fight, at) with { Battle = false });
        }
        Assert.Equal(NoblePhase.Stunned, fight.Phase);
        // Every balm that landed took its share, the last four of them since the last charge
        int calmed = NobleFight.FullFrenzy - fight.Frenzy;
        Assert.Equal(0, calmed % NobleFight.BalmCalm);
        Assert.True(calmed >= NobleFight.DazeToStun * NobleFight.BalmCalm);
        Assert.Equal(NobleFight.DazeToStun, fight.Daze);
        Assert.False(fight.BattleWanted);
        // While it reels the Let's Go key opens the battle; a battle won takes its share of the frenzy
        fight.Step(Frame, new NobleInput(at, Direction.Up, false, true));
        Assert.True(fight.BattleWanted);
        int before = fight.Frenzy;
        fight.AfterBattle(won: true);
        Assert.False(fight.BattleWanted);
        Assert.Equal(before - NobleFight.BattleCalm, fight.Frenzy);
        Assert.Equal(NoblePhase.Recovering, fight.Phase);
    }

    [Fact]
    public void ABalmThrownAwayFromItMissesAndOneThrownAtItLandsAfterItsFlight()
    {
        var fight = Kleavor();
        fight.Step(Frame, new NobleInput(new Vector2(18, 10), Direction.Down, true, false));
        Assert.False(fight.Balm!.Value.Strikes);
        Run(fight, 1f, new NobleInput(new Vector2(18, 10), Direction.Down, false, false));
        Assert.Equal(NobleFight.FullFrenzy, fight.Frenzy);
        var again = Kleavor();
        again.Step(Frame, new NobleInput(new Vector2(18, 10), Direction.Up, true, false));
        Assert.True(again.Balm!.Value.Strikes);
        Assert.Equal(NobleFight.Balms - 1, again.BalmsLeft);
        Run(again, 0.6f, new NobleInput(new Vector2(18, 10), Direction.Up, false, false));
        Assert.Equal(NobleFight.FullFrenzy - NobleFight.BalmCalm, again.Frenzy);
    }

    [Fact]
    public void TheAutopilotCalmsItWithBattlesWonAndTheSameSeedPlaysTheSame()
    {
        static (NobleEnd End, float Time, int Strikes) Play(int seed)
        {
            var fight = new NobleFight("Kleavor", new Vector2(18, 6), Clearing, seed);
            var at = new Vector2(18, 10);
            for (int i = 0; i < 30 * 600 && fight.End == NobleEnd.None; i++)
            {
                at = NobleFight.Dodge(fight, at);
                fight.Step(Frame, NobleFight.Autopilot(fight, at));
                if (fight.BattleWanted) fight.AfterBattle(won: true);
            }
            return (fight.End, fight.Time, fight.Strikes);
        }
        var first = Play(11);
        Assert.Equal(NobleEnd.Calmed, first.End);
        Assert.Equal(first, Play(11));
    }

    [Fact]
    public void TheStunnedNoblesStarsStandOverItsHeadAsItsSpriteIsStretched()
    {
        var fight = Kleavor(11);
        var at = new Vector2(18, 10);
        for (int i = 0; i < 30 * 600 && fight.Phase != NoblePhase.Stunned && fight.End == NobleEnd.None; i++)
        {
            at = NobleFight.Dodge(fight, at);
            fight.Step(Frame, NobleFight.Autopilot(fight, at));
        }
        Assert.Equal(NoblePhase.Stunned, fight.Phase);
        // Upright things in the field are stretched against the steep camera: the stars' height is stretched with the sprite's
        var flat = new System.Collections.Generic.List<PokemonPlatinumEngine.Graphics.LifeQuad>();
        var upright = new System.Collections.Generic.List<PokemonPlatinumEngine.Graphics.LifeQuad>();
        var life = new PokemonPlatinumEngine.Graphics.FieldLife { Noble = fight };
        life.NobleQuads((_, _) => 1f, flat, upright, 2f);
        var stars = upright.FindAll(q => q.Cell == PokemonPlatinumEngine.Graphics.FieldLife.Star);
        Assert.Equal(3, stars.Count);
        Assert.All(stars, s => Assert.Equal(1f + PokemonPlatinumEngine.Graphics.FieldLife.NobleStarsOver * 2f, s.At.Y, 3));
    }

    [Fact]
    public void ACalmedNobleThatWouldHideThePlayerStepsAside()
    {
        // North of the player, two tiles off to a side, or far below, it hides nobody
        Assert.Null(NobleFight.StepsAside((18, 6), (18, 9), Clearing));
        Assert.Null(NobleFight.StepsAside((20, 9), (18, 8), Clearing));
        Assert.Null(NobleFight.StepsAside((18, 10), (18, 6), Clearing));
        // Just south of them it goes the way it leans, on its own row, with the other side to fall back on
        Assert.Equal(new[] { (15, 9), (21, 9) }, NobleFight.StepsAside((17, 9), (18, 8), Clearing));
        // Straight below, the roomier side first; against the arena's edge only the side that clears them
        Assert.Equal((21, 8), NobleFight.StepsAside((18, 8), (18, 7), Clearing)![0]);
        Assert.Equal(new[] { (8, 8) }, NobleFight.StepsAside((5, 8), (5, 6), Clearing));
    }

    [Fact]
    public void TheRankIsTheHisuiPokedexsResearchPointsAgainstItsThresholds()
    {
        Assert.Equal(1, HisuiRank.RankFor(0));
        Assert.Equal(1, HisuiRank.RankFor(HisuiRank.Thresholds[1] - 1));
        Assert.Equal(2, HisuiRank.RankFor(HisuiRank.Thresholds[1]));
        Assert.Equal(HisuiRank.Highest, HisuiRank.RankFor(100000));
        var research = new Research();
        Assert.Equal(1, HisuiRank.Of(research));
        // Each species met and caught once is two points: six of the Fieldlands' reach rank 2
        foreach (string name in new[] { "Bidoof", "Starly", "Shinx", "Kricketot", "Ponyta", "Geodude" })
        {
            var species = PokemonDatabase.Get(name)!;
            research.Tell(species, ResearchKind.Met);
            research.Tell(species, ResearchKind.Caught);
        }
        Assert.Equal(12, HisuiRank.ScoreOf(research));
        Assert.Equal(HisuiRank.ForKleavor, HisuiRank.Of(research));
        // A species outside the Hisui Pokédex counts nothing
        research.Tell(PokemonDatabase.Get("Torchic")!, ResearchKind.Caught);
        Assert.Equal(12, HisuiRank.ScoreOf(research));
    }
}
