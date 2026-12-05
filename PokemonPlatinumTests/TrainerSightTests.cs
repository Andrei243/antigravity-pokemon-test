using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// How a trainer watches (found 2026-12-05; the original's <c>trainer_encounter.c</c>): what stops a look is what
/// would stop that trainer, so a trainer in the water sees along it (asked whether each tile could be walked, a
/// swimmer saw the tile beside them and nothing beyond), and the trainers the original has watch every way at once
/// (the ninja boys hidden in the grass) are asked north, south, west and east.
/// </summary>
public class TrainerSightTests
{
    private static NPC Trainer(int x, int y, Direction facing, int sight, bool allWays = false) => new()
    {
        Name = "Lookout", IsTrainer = true, TrainerData = new Trainer { Id = "lookout", SightRange = sight },
        GridX = x, GridY = y, Facing = facing, WatchesAllWays = allWays
    };

    /// <summary>A map of grass with a channel of sea along one row.</summary>
    private static Map Channel(int row = 3, int from = 1, int to = 10)
    {
        var map = new Map(12, 7);
        for (int x = from; x <= to; x++) map.SetGroundTile(x, row, TileType.Water);
        return map;
    }

    [Fact]
    public void ATrainerInTheWaterSeesAlongItAsFarAsTheirSight()
    {
        var map = Channel();
        var swimmer = Trainer(2, 3, Direction.Right, 4);
        map.Add(swimmer);
        Assert.True(TrainerApproach.Swims(map, swimmer));
        for (int d = 1; d <= 4; d++) Assert.True(TrainerApproach.CanSee(map, swimmer, 2 + d, 3), $"{d} tiles along the water");
        Assert.False(TrainerApproach.CanSee(map, swimmer, 7, 3));
        // Not behind, and not off the row
        Assert.False(TrainerApproach.CanSee(map, swimmer, 1, 3));
        Assert.False(TrainerApproach.CanSee(map, swimmer, 3, 2));
        Assert.Same(swimmer, TrainerApproach.FindSpotter(map, 5, 3));
    }

    [Fact]
    public void WhatASwimmerCouldNotSwimThroughStopsTheirLook()
    {
        // A rock in the water, someone else in it, a bridge over it, and the shore
        var rock = Channel();
        rock.SetSolid(4, 3, true);
        var swimmer = Trainer(2, 3, Direction.Right, 6);
        rock.Add(swimmer);
        Assert.True(TrainerApproach.CanSee(rock, swimmer, 3, 3));
        Assert.False(TrainerApproach.CanSee(rock, swimmer, 5, 3));

        var crowded = Channel();
        var first = Trainer(2, 3, Direction.Right, 6);
        crowded.Add(first);
        crowded.Add(new NPC { Name = "Floater", GridX = 4, GridY = 3 });
        Assert.True(TrainerApproach.CanSee(crowded, first, 3, 3));
        Assert.False(TrainerApproach.CanSee(crowded, first, 5, 3));

        var bridged = Channel();
        bridged.SetDeck(4, 3, 1f);
        var under = Trainer(2, 3, Direction.Right, 6);
        bridged.Add(under);
        Assert.False(TrainerApproach.CanSee(bridged, under, 4, 3));
        Assert.False(TrainerApproach.CanSee(bridged, under, 5, 3));

        // The channel ends at x = 5: nobody on the shore beyond is seen, at any distance
        var shore = Channel(to: 5);
        var looking = Trainer(2, 3, Direction.Right, 6);
        shore.Add(looking);
        Assert.True(TrainerApproach.CanSee(shore, looking, 5, 3));
        Assert.False(TrainerApproach.CanSee(shore, looking, 6, 3));
        Assert.False(TrainerApproach.CanSee(shore, looking, 7, 3));
    }

    [Fact]
    public void ATrainerOnFootSeesAsBeforeAndNotAcrossTheWater()
    {
        var map = Channel(from: 5, to: 6);
        var walker = Trainer(2, 3, Direction.Right, 6);
        map.Add(walker);
        Assert.False(TrainerApproach.Swims(map, walker));
        Assert.True(TrainerApproach.CanSee(map, walker, 4, 3));
        // The first tile of water is seen if the player is on it, as it always was, and nothing past it
        Assert.True(TrainerApproach.CanSee(map, walker, 5, 3));
        Assert.False(TrainerApproach.CanSee(map, walker, 6, 3));
        Assert.False(TrainerApproach.CanSee(map, walker, 7, 3));

        // Someone standing on a deck over the water is on foot
        var pier = Channel();
        pier.SetDeck(2, 3, 0.5f);
        var fisher = Trainer(2, 3, Direction.Right, 4);
        fisher.Level = 0.5f;
        pier.Add(fisher);
        Assert.False(TrainerApproach.Swims(pier, fisher));
    }

    [Fact]
    public void OneWhoWatchesEveryWaySeesAllFourAndTurnsToWhoeverTheySaw()
    {
        var map = new Map(9, 9);
        var ninja = Trainer(4, 4, Direction.Down, 2, allWays: true);
        map.Add(ninja);
        foreach (var (x, y, way) in new[] { (4, 2, Direction.Up), (4, 6, Direction.Down), (2, 4, Direction.Left), (6, 4, Direction.Right) })
        {
            Assert.True(TrainerApproach.CanSee(map, ninja, x, y), $"looking {way}");
            ninja.Facing = Direction.Down;
            var player = new Player(x, y);
            var approach = new TrainerApproach(ninja, player);
            Assert.Equal(way, ninja.Facing);
            // ... and comes up along that way, to the tile before the player
            for (int f = 0; f < 600 && !approach.IsDone; f++) approach.Update(1f / 60f, player);
            Assert.True(approach.IsDone);
            Assert.Equal(1, Math.Abs(ninja.GridX - x) + Math.Abs(ninja.GridY - y));
            ninja.GridX = 4;
            ninja.GridY = 4;
            ninja.HasBattled = false;
        }
        // Not past their sight, nor off their row and column, nor past a wall
        Assert.False(TrainerApproach.CanSee(map, ninja, 4, 1));
        Assert.False(TrainerApproach.CanSee(map, ninja, 5, 5));
        map.SetSolid(4, 3, true);
        Assert.False(TrainerApproach.CanSee(map, ninja, 4, 2));
        Assert.True(TrainerApproach.CanSee(map, ninja, 4, 6));

        // An ordinary trainer looks the way they face and no other
        var plain = Trainer(4, 4, Direction.Down, 2);
        var other = new Map(9, 9);
        other.Add(plain);
        Assert.True(TrainerApproach.CanSee(other, plain, 4, 6));
        Assert.False(TrainerApproach.CanSee(other, plain, 4, 2));
        Assert.False(TrainerApproach.CanSee(other, plain, 6, 4));
    }

    [Fact]
    public void SinnohsSwimmersSeeAlongTheSeaAndItsNinjaBoysEveryWay()
    {
        var sinnoh = MapDatabase.Fresh()("Sinnoh");
        var trainers = sinnoh.Everyone.Where(n => n.IsTrainer && n.TrainerData != null).ToList();

        // The original's eleven who watch every way at once
        var ninjas = trainers.Where(n => n.WatchesAllWays).ToList();
        Assert.Equal(11, ninjas.Count);
        // (most of them the ninja boys hidden in the grass of Routes 210, 211, 217 and 228)
        Assert.True(ninjas.Count(n => n.TrainerData!.TrainerClass.Contains("Ninja Boy")) >= 8);

        // The trainers who wait in the water with a sight of two tiles or more: every one sees a surfer two tiles
        // along the way they face where that is open water with nobody in it, which none did
        var swimmers = trainers.Where(n => TrainerApproach.Swims(sinnoh, n) && n.TrainerData!.SightRange >= 2).ToList();
        Assert.True(swimmers.Count >= 20, $"{swimmers.Count} trainers of Sinnoh wait in the water with a sight of two or more");
        int looked = 0;
        foreach (var swimmer in swimmers)
        {
            var (dx, dy) = FieldMovement.Delta(swimmer.Facing);
            bool open = true;
            for (int d = 1; d <= 2 && open; d++)
            {
                int tx = swimmer.GridX + dx * d, ty = swimmer.GridY + dy * d;
                open = sinnoh.InBounds(tx, ty) && !sinnoh.IsSolid(tx, ty) && sinnoh.NPCs.At(tx, ty) == null
                    && TileBehaviors.IsSurfable(sinnoh.BehaviourAt(tx, ty)) && sinnoh.DeckAt(tx, ty) == null;
            }
            if (!open) continue;
            looked++;
            Assert.True(TrainerApproach.CanSee(sinnoh, swimmer, swimmer.GridX + dx * 2, swimmer.GridY + dy * 2),
                $"{swimmer.TrainerData!.Id} at {swimmer.GridX},{swimmer.GridY} doesn't see two tiles along the water");
        }
        Assert.True(looked >= 10, $"only {looked} of the swimmers face two tiles of open water");
    }
}

/// <summary>
/// A swimmer's look played through the game itself (no window, seeded dice, so it runs alone): seen from three tiles
/// along the sea, the swimmer comes up over the water to a surfing player and the battle begins. A trainer who saw
/// and couldn't arrive would hold the field for good.
/// </summary>
[Collection("Shared clocks and dice")]
public class SwimmerApproachTests
{
    [Fact]
    public void ASwimmerWhoSeesASurferSwimsUpAndTheBattleBegins()
    {
        Dice.Seed(41);
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = "Sinnoh";
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            PokemonPlatinumEngine.Story.StoryMigration.PastTheOpening(game.Story, PokemonPlatinumEngine.Story.ScriptLibrary.Default);
            game.Party.Clear();
            var lead = new Pokemon(PokemonDatabase.Get("Empoleon")!, 60);
            lead.TryLearn("Surf");
            game.Party.Add(lead);
            var sinnoh = MapDatabase.Get("Sinnoh");

            // A swimmer of the sea routes with three tiles of open water ahead and a sight that reaches them
            (NPC Swimmer, int Dx, int Dy)? found = null;
            foreach (var n in sinnoh.Everyone.Where(n => n.IsTrainer && n.TrainerData is { SightRange: >= 3 } && TrainerApproach.Swims(sinnoh, n)))
            {
                var (dx, dy) = FieldMovement.Delta(n.Facing);
                bool open = Enumerable.Range(1, 3).All(d =>
                {
                    int tx = n.GridX + dx * d, ty = n.GridY + dy * d;
                    return sinnoh.InBounds(tx, ty) && !sinnoh.IsSolid(tx, ty) && sinnoh.NPCs.At(tx, ty) == null
                        && TileBehaviors.IsSurfable(sinnoh.BehaviourAt(tx, ty)) && sinnoh.DeckAt(tx, ty) == null;
                });
                // (nobody else looking at the same tile: the test is of one swimmer)
                if (open && TrainerApproach.FindSpotter(sinnoh, n.GridX + dx * 3, n.GridY + dy * 3, except: n) == null) { found = (n, dx, dy); break; }
            }
            Assert.NotNull(found);
            var (swimmer, sx, sy) = found!.Value;
            int px = swimmer.GridX + sx * 3, py = swimmer.GridY + sy * 3;

            game.Place(sinnoh, px, py, swimmer.Facing);
            game.Player.SetMode(TravelMode.Surfing);
            game.State = GameState.Overworld;
            for (int f = 0; f < 60 * 60 && game.State != GameState.Battle; f++)
            {
                InputManager.Feed(f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
                engine.Update(1f / 60f);
            }
            Assert.True(game.State == GameState.Battle, $"{swimmer.TrainerData!.Id} at {swimmer.GridX},{swimmer.GridY} saw the surfer at {px},{py} and no battle began (the game is in {game.State}, script {game.ScriptNow})");
            Assert.Same(swimmer.TrainerData, game.Battle!.Trainers.Single());
            // The swimmer came up over the water to the tile before the player, and the player turned to face them
            Assert.Equal((px - sx, py - sy), (swimmer.GridX, swimmer.GridY));
            Assert.Equal(FieldMovement.Opposite(swimmer.Facing), game.Player.Facing);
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
