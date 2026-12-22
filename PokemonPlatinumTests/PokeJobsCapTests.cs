using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumTests;

/// <summary>
/// A job's EXP is held to the level cap, as a battle's, a candy's, the Day Care's and the Stroll Counter's are (found
/// 2026-12-22, the fifteenth pass): the board gave a level a night whatever the run's cap or the crossed region's
/// ceiling said. Through the game's own board, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class PokeJobsCapTests
{
    [Fact]
    public void ANightsErrandNeverGrowsAPokemonPastTheRunsLevelCap()
    {
        Dice.Seed(3);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.StartNewGame("Lucas", PlayerLook.Boy, null, RunRules.Normal with { LevelCap = true });
        try
        {
            var game = engine.Drive;
            int cap = game.LevelCap!.Value;
            var bidoof = PokemonDatabase.Get("Bidoof")!;
            // One on the cap's level, and one half way to it from the level before
            var held = new Pokemon(bidoof, cap);
            var near = new Pokemon(bidoof, cap - 1);
            near.CurrentExp += (near.ExpForNextLevel - near.ExpForCurrentLevel) / 2;
            Assert.Equal(cap - 1, near.Level);
            foreach (var p in new[] { held, near }) Assert.NotNull(game.JobBoard.Post(p, JobKind.Errand, 8, WallClock.UtcNow.AddHours(-9)));

            game.OpenJobs();
            for (int i = 0; i < 2; i++)
            {
                game.Jobs.Confirm(WallClock.UtcNow);
                Assert.Equal(8, game.Jobs.Result!.Hours);
                game.Jobs.Confirm(WallClock.UtcNow);
            }
            Assert.True(game.JobBoard.IsEmpty);
            Assert.Equal(new[] { cap, cap }, game.Boxes.All.Select(p => p.Level));
            Assert.All(game.Boxes.All, p => Assert.Equal(p.ExpForCurrentLevel, p.CurrentExp));
        }
        finally
        {
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            RunRules.Current = RunRules.Normal;
        }
    }
}
