using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The levels a region's Pokémon are met at climb with every region behind the player (the user's ruling of 2026-12-22;
/// <c>docs/mechanics/rulings.md</c>, "Levels climb with each region"): the chain's regions by their own pairs, each from the
/// Champion before it, and a side region, which can be come to at any time after it opens, from wherever the journey stands.
/// </summary>
[Collection("Shared clocks and dice")]
public class RegionLevelsTests
{
    private static StoryState After(params string[] finished)
    {
        var story = new StoryState();
        foreach (string id in finished) story.CompleteRegion(id);
        return story;
    }

    private static readonly string[] Chain =
    {
        RegionDatabase.Sinnoh, RegionDatabase.Kanto, RegionDatabase.Johto, RegionDatabase.Hoenn, RegionDatabase.Unova,
        RegionDatabase.Kalos, RegionDatabase.Alola, RegionDatabase.Galar, RegionDatabase.Paldea, RegionDatabase.Carpathia
    };

    private static (int First, int Last) MetIn(string region, StoryState story)
    {
        var of = RegionDatabase.Get(region)!;
        var levels = RegionLevels.Met(of, story)!;
        return (levels.Map(of.Levels!.Points[0].From), levels.Map(of.Levels.Points[^1].From));
    }

    [Fact]
    public void EveryRegionOfTheChainIsMetAtItsOwnPairsWhateverIsFinished()
    {
        foreach (string id in Chain)
        {
            var region = RegionDatabase.Get(id)!;
            for (int done = 0; done <= Chain.Length; done++) Assert.Same(region.Levels, RegionLevels.Met(region, After(Chain.Take(done).ToArray())));
        }
    }

    /// <summary>Hisui climbs as the next region of the chain would: from the furthest Champion's level to the next one's.</summary>
    [Fact]
    public void HisuiClimbsFromTheFurthestHallOfFame()
    {
        var met = Enumerable.Range(1, Chain.Length).Select(done => MetIn(RegionDatabase.Hisui, After(Chain.Take(done).ToArray()))).ToArray();
        Assert.Equal(new[]
        {
            (62, 104), (104, 136), (136, 162), (162, 185), (185, 205), (205, 224), (224, 242), (242, 258), (262, 286), (286, 296)
        }, met);
    }

    /// <summary>The Lumiose era opens after Kalos, where its own pairs stand; each region finished after it carries it on.</summary>
    [Fact]
    public void TheLumioseEraClimbsOnceAlolaIsFinished()
    {
        Assert.Equal((205, 222), MetIn(RegionDatabase.Lumiose, After(Chain.Take(6).ToArray())));
        Assert.Equal((224, 242), MetIn(RegionDatabase.Lumiose, After(Chain.Take(7).ToArray())));
        Assert.Equal((286, 296), MetIn(RegionDatabase.Lumiose, After(Chain)));
        // Its caps climb with it, so what grows there goes on growing
        var story = After(Chain.Take(7).ToArray());
        Assert.Equal(242, LevelCaps.TableOf(RegionDatabase.Lumiose, crossed: true, story)![^1]);
        Assert.True(LevelCaps.Ceiling(RegionDatabase.Lumiose, story) > 224);
    }

    /// <summary>A whole game: a team that has finished Kanto meets Hisui's wild Pokémon above Lance's levels, and its battle knows a Champion.</summary>
    [Fact]
    public void AWildPokemonOfHisuiIsMetAtTheJourneysLevels()
    {
        Dice.Seed(71);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.StartNewGame();
        try
        {
            var game = engine.Drive;
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            var hisui = RegionDatabase.Get(RegionDatabase.Hisui)!;
            game.Place(MapDatabase.Get(hisui.Start!.Map), hisui.Start.X, hisui.Start.Y, Direction.Down);
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Machoke")!, 110));
            Assert.False(MeetAShinx().Conditions.Champion);

            game.Story.CompleteRegion(RegionDatabase.Sinnoh);
            game.Story.CompleteRegion(RegionDatabase.Kanto);
            var core = MeetAShinx();
            Assert.True(core.Conditions.Champion);
            Assert.InRange(game.Battle!.EnemyPokemon!.Level, 104, 110);

            BattleCore MeetAShinx()
            {
                game.State = GameState.Overworld;
                game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Shinx", MinLevel = 5, MaxLevel = 5, Weight = 100 });
                for (int f = 0; f < 600 && game.State != GameState.Battle; f++)
                {
                    InputManager.Feed(ActionFrame.None);
                    engine.Update(1f / 60f);
                }
                Assert.Equal(GameState.Battle, game.State);
                return game.Battle!.Core;
            }
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            PlayerIdentity.InRegion(RegionDatabase.First);
        }
    }
}
