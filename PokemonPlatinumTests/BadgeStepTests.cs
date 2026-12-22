using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Platinum's tables count to eight Badges (a traded Pokémon's obedience, the Marts' common counter, what a loss costs),
/// and three regions have no eight to give: Alola's island challenge has four stamps, the Lumiose era has the Royale's
/// ranks and Hisui the Survey Corps'. Read by the bare count, a traded Pokémon over level 50 never obeyed Alola's own
/// Champion, and one over 10 never obeyed anyone in the era or in Hisui (found 2026-12-22, the fifteenth pass). A whole
/// game with no window, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class BadgeStepTests
{
    /// <summary>A game standing in a region with its story as told, a wild battle begun there: the Badges its rules are given.</summary>
    private static int BadgesOfABattleIn(string region, Action<GameEngine.Driver> tell)
    {
        int badges = 0;
        InAGameOf(region, (engine, game) =>
        {
            tell(game);
            game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Pikipek", MinLevel = 5, MaxLevel = 5, Weight = 100 });
            for (int f = 0; f < 600 && game.State != GameState.Battle; f++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
            }
            Assert.Equal(GameState.Battle, game.State);
            badges = game.Battle!.Core.Conditions.Badges;
        });
        return badges;
    }

    private static void InAGameOf(string region, Action<GameEngine, GameEngine.Driver> play)
    {
        Dice.Seed(47);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.NewGameRegion = region;
        engine.StartNewGame();
        try
        {
            var game = engine.Drive;
            game.State = GameState.Overworld;
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Machoke")!, 60));
            play(engine, game);
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            PlayerIdentity.InRegion(RegionDatabase.First);
        }
    }

    [Fact]
    public void ATradedPokemonObeysWhoeverHoldsAllFourOfAlolasStamps()
    {
        int badges = BadgesOfABattleIn(RegionDatabase.Alola, game => game.Story.SetBadges(RegionDatabase.Alola, 0b1111));
        Assert.Null(Obedience.LevelCap(badges));
    }

    [Fact]
    public void ATradedPokemonObeysAChampionOfTheRoyale()
    {
        int badges = BadgesOfABattleIn(RegionDatabase.Lumiose, game => game.Story.SetVar(Royale.RankVar, Royale.Ranks - 1));
        Assert.Null(Obedience.LevelCap(badges));
    }

    [Fact]
    public void ATradedPokemonObeysAChampionOfHisui()
    {
        int badges = BadgesOfABattleIn(RegionDatabase.Hisui, game => game.Story.Set(RegionDatabase.Get(RegionDatabase.Hisui)!.StoryCompleteFlag));
        Assert.Null(Obedience.LevelCap(badges));
    }

    /// <summary>Alola's Marts stock the last of the common counter for whoever holds the four stamps, as Sinnoh's do for eight Badges.</summary>
    [Fact]
    public void AnAlolanMartSellsAllItHasForFourStamps() => InAGameOf(RegionDatabase.Alola, (engine, game) =>
    {
        game.Story.SetBadges(RegionDatabase.Alola, 0b1111);
        var (map, clerk) = MapDatabase.MapNames.Select(MapDatabase.Get)
            .Where(m => RegionDatabase.RegionOfMap(m.Name)?.Id == RegionDatabase.Alola)
            .SelectMany(m => m.NPCs.Where(n => n.IsPokeMartClerk && string.IsNullOrEmpty(n.Mart)).Select(n => (Map: m, Clerk: n))).First();
        // Across the counter, or beside them where they stand in the open
        int below = map.IsWalkable(clerk.GridX, clerk.GridY + 1) ? 1 : 2;
        game.Place(map, clerk.GridX, clerk.GridY + below, Direction.Up);
        game.Interact();
        for (int f = 0; f < 1200 && game.State != GameState.Shop; f++)
        {
            InputManager.Feed(f % 12 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(1f / 60f);
        }
        Assert.Equal(GameState.Shop, game.State);
        Assert.Equal(MartDatabase.Stock(null, 8).Select(i => i.Name), game.Shop.Stock.Select(i => i.Name));
        Assert.True(MartDatabase.Stock(null, 4).Count < game.Shop.Stock.Count);
    });

    /// <summary>Each ladder as its share of eight, rounded down, a region of eight Badges its own count.</summary>
    [Fact]
    public void EachLadderIsItsShareOfEight()
    {
        var story = new StoryState();
        int[] Stamps() => new[] { 0, 0b1, 0b11, 0b111, 0b1111 }.Select(mask =>
        {
            story.SetBadges(RegionDatabase.Alola, mask);
            return BadgeSteps.Of(RegionDatabase.Alola, story);
        }).ToArray();
        Assert.Equal(new[] { 0, 2, 4, 6, 8 }, Stamps());

        // Z, the first rank worth a Badge, the middle, the last short of the top, and A
        Assert.Equal(new[] { 0, 0, 1, 4, 7, 8 }, new[] { 0, 3, 4, 13, 24, 25 }.Select(rank =>
        {
            story.SetVar(Royale.RankVar, rank);
            return BadgeSteps.Of(RegionDatabase.Lumiose, story);
        }));

        // The Survey Corps' ranks from the first to the tenth; none where the rank isn't asked for (the general store); a Champion all eight
        Assert.Equal(new[] { 0, 0, 1, 2, 3, 4, 5, 6, 7, 8 }, Enumerable.Range(1, 10).Select(rank => BadgeSteps.Of(RegionDatabase.Hisui, story, rank)));
        Assert.Equal(0, BadgeSteps.Of(RegionDatabase.Hisui, story));
        story.Set(RegionDatabase.Get(RegionDatabase.Hisui)!.StoryCompleteFlag);
        Assert.Equal(8, BadgeSteps.Of(RegionDatabase.Hisui, story, 1));

        // ... and every region of eight Badges, its count at every step
        foreach (var region in RegionDatabase.All.Where(r => r.BadgeNames.Count == BadgeSteps.Most))
            for (int held = 0; held <= 8; held++)
            {
                story.SetBadges(region.Id, (1 << held) - 1);
                Assert.Equal(held, BadgeSteps.Of(region.Id, story));
            }
    }
}
