using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// Catching from the field (plan 23 · Z18; <c>docs/mechanics/rulings.md</c>, "Catching from the field"): a throw's odds are
/// a battle's first-turn ball's, a throw at a Pokémon's back counts its rate twice, each ball carries as far as its family
/// lets it, one that broke free stays, runs or fights, and a Bidoof caught in the Obsidian Fieldlands registers as a
/// battle's catch would.
/// </summary>
[Collection("Shared clocks and dice")]
public class FieldCatchTests
{
    private static ItemData Ball(string name) => ItemDatabase.Get(name)!;

    private static Pokemon Wild(string species, int level, int seed) => new(PokemonDatabase.Get(species)!, level, new Random(seed));

    [Fact]
    public void AThrowsOddsAreABattlesAtTurnNoughtForTheSameBall()
    {
        var conditions = new BattleConditions();
        foreach (string ball in new[] { "Poké Ball", "Great Ball", "Ultra Ball", "Feather Ball", "Quick Ball" })
            for (int seed = 0; seed < 200; seed++)
            {
                var wild = Wild(seed % 2 == 0 ? "Bidoof" : "Shinx", 5 + seed % 10, seed);
                var field = FieldCatch.Throw(wild, Ball(ball), 2, unaware: false, alpha: false, canFight: true, new Random(seed), conditions, Ruleset.Modern, null);
                var battle = CatchCalculator.Throw(wild, Ball(ball), new Random(seed), 0, conditions, rules: Ruleset.Modern);
                Assert.Equal(battle.Shakes, field.Shakes);
                Assert.Equal(battle.IsCaught, field.End == FieldThrowEnd.Caught);
            }
    }

    [Fact]
    public void AThrowFromBehindCountsTheSpeciesRateTwiceOver()
    {
        Assert.True(FieldCatch.Unaware(Direction.Up, Direction.Up));
        Assert.False(FieldCatch.Unaware(Direction.Up, Direction.Down));
        var conditions = new BattleConditions();
        int plain = 0, behind = 0;
        for (int seed = 0; seed < 2000; seed++)
        {
            // Staravia's rate is 120: twice over is 240, still under the ceiling
            var wild = Wild("Staravia", 20, seed);
            if (CatchCalculator.Throw(wild, Ball("Poké Ball"), new Random(seed), 0, conditions).IsCaught) plain++;
            if (CatchCalculator.Throw(wild, Ball("Poké Ball"), new Random(seed), 0, conditions, unaware: true).IsCaught) behind++;
        }
        Assert.True(behind > plain, $"{behind} caught from behind against {plain}");
        // A rate of 255 holds either way: a rate twice over never passes it
        var easy = Wild("Bidoof", 2, 1);
        easy.CurrentHP = 1;
        Assert.True(CatchCalculator.Throw(easy, Ball("Ultra Ball"), new Random(1), 0, conditions, unaware: true).IsCaught);
    }

    [Fact]
    public void AGigatonBallAtADistanceFallsShortAndDrawsNothing()
    {
        Assert.Equal(3, FieldCatch.ReachOf("Gigaton Ball"));
        Assert.Equal(FieldCatch.Furthest, FieldCatch.ReachOf("Jet Ball"));
        Assert.True(FieldCatch.ReachOf("Feather Ball") > FieldCatch.ReachOf("Poké Ball"));
        var rng = new Random(5);
        int next = new Random(5).Next();
        var short_ = FieldCatch.Throw(Wild("Bidoof", 4, 2), Ball("Gigaton Ball"), 5, false, false, true, rng, new BattleConditions(), Ruleset.Modern, null);
        Assert.Equal(FieldThrowEnd.FellShort, short_.End);
        Assert.Equal(next, rng.Next());
        // The same ball close enough throws as any ball does
        var near = FieldCatch.Throw(Wild("Bidoof", 4, 2), Ball("Gigaton Ball"), 2, false, false, true, new Random(5), new BattleConditions(), Ruleset.Modern, null);
        Assert.NotEqual(FieldThrowEnd.FellShort, near.End);
    }

    [Fact]
    public void OneThatBrokeFreeStaysRunsOrFightsAndAnAlphaAlwaysFights()
    {
        var seen = new HashSet<FieldEscape>();
        for (int seed = 0; seed < 300; seed++) seen.Add(FieldCatch.Escape(false, true, new Random(seed)));
        Assert.Equal(new HashSet<FieldEscape> { FieldEscape.Stays, FieldEscape.Flees, FieldEscape.Fights }, seen);
        for (int seed = 0; seed < 50; seed++)
        {
            Assert.Equal(FieldEscape.Fights, FieldCatch.Escape(true, true, new Random(seed)));
            Assert.NotEqual(FieldEscape.Fights, FieldCatch.Escape(false, false, new Random(seed)));
        }
    }

    [Fact]
    public void TheThrowIsSeenAsAFunctionOfItsTime()
    {
        var caught = new FieldThrowShow(new FieldThrowResult(FieldThrowEnd.Caught, 4, false, FieldEscape.None), "Poké Ball",
            new System.Numerics.Vector3(10.5f, 0, 10.5f), new System.Numerics.Vector3(10.5f, 0, 6.6f));
        Assert.Equal(FieldThrowPhase.Flight, caught.PhaseAt(0.01f));
        Assert.True(caught.BallAt(caught.FlightTime / 2).Y > FieldThrowShow.HandHeight);
        Assert.Equal(3, caught.Wobbles);
        Assert.Equal(FieldThrowPhase.Shaking, caught.PhaseAt(caught.FlightTime + FieldThrowShow.OpenTime + 0.1f));
        Assert.True(caught.Inside(caught.Duration - 0.01f));
        Assert.Contains(caught.Cues(), c => c.Sound == "ball_click");
        Assert.True(caught.Stars(caught.Duration - 0.1f) > 0f);

        var free = new FieldThrowShow(new FieldThrowResult(FieldThrowEnd.BrokeFree, 1, false, FieldEscape.Stays), "Heavy Ball",
            new System.Numerics.Vector3(0, 0, 0), new System.Numerics.Vector3(0, 0, -2));
        Assert.Contains(free.Cues(), c => c.Sound == "ball_break");
        Assert.False(free.Inside(free.Duration - 0.01f));
        Assert.True(free.Flash(free.Duration - FieldThrowShow.BurstTime + 0.01f) > 0.9f);
        // The Heavy family is lobbed higher than the Feather family flies
        var feather = new FieldThrowShow(free.Result, "Feather Ball", free.From, free.To);
        Assert.True(free.ArcHeight > feather.ArcHeight);
    }

    [Fact]
    public void ABidoofIsCaughtFromTheFieldInTheFieldlandsAsABattlesCatchWouldRegister()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            var map = MapDatabase.Get("ObsidianFieldlands");
            // Open ground south of the river, the path's west side
            game.Place(map, 46, 60, Direction.Up);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 5));
            game.Bag.AddItem(ItemDatabase.Get("Poké Ball")!, 30);
            Assert.True(game.FieldCatchHere);
            int caughtBefore = game.Pokedex.CaughtCount;

            Pokemon? caught = null;
            for (int seed = 0; seed < 40 && caught == null; seed++)
            {
                game.FieldRandom = new Random(seed);
                var bidoof = game.StandWild("Bidoof", 3, 46, 57, Direction.Up);
                bidoof.Pokemon.CurrentHP = 1;
                int balls = game.Bag.GetQuantity(ItemDatabase.Get("Poké Ball")!);
                Assert.True(game.ThrowFromTheField());
                Assert.NotNull(game.FieldThrow);
                Assert.Equal(balls - 1, game.Bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
                for (int f = 0; f < 600 && game.KeepTheThrow(1f / 60f); f++) { }
                Assert.Null(game.FieldThrow);
                if (game.LastFieldThrow!.End == FieldThrowEnd.Caught) caught = game.LastFieldCatch;
                else if (game.WildInSight.Of(bidoof.Body) is { } left) game.WildInSight.Remove(left, (b, on) => { if (!on) map.NPCs.Remove(b); });
                // One that turned to fight began a battle: back to the field for the next throw
                game.State = GameState.Overworld;
            }
            Assert.NotNull(caught);
            Assert.Contains(caught!, game.Party.Members);
            Assert.Equal("Poké Ball", caught!.Ball);
            Assert.Equal("Obsidian Fieldlands", caught.MetLocation);
            Assert.True(game.Pokedex.IsCaught(caught.Species.DexNumber));
            Assert.True(game.Pokedex.CaughtCount >= caughtBefore + 1);
            Assert.NotNull(caught.Id);
            Assert.True(game.Statistics.Get(Statistics.FieldCatches) >= 1);
            // What a battle's catch writes besides (BattleEngine.Show's Caught): the level it was met at, the day, the
            // research's count, the catch counted, and the stages reset
            Assert.Equal(caught.Level, caught.MetLevel);
            Assert.Equal(GameClock.Today.Date, caught.MetDate);
            Assert.True(game.Statistics.Get(Statistics.Catches) >= 1);
            Assert.True(BrightPokemon.CountOf(game.Pokedex, caught.Species) >= 1);
            Assert.DoesNotContain(map.NPCs, n => game.WildInSight.Of(n)?.Pokemon == caught);
        }
        finally
        {
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    [Fact]
    public void NoBallIsThrownInTheFieldWithNoPlaceLeftForTheCatch()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            var map = MapDatabase.Get("ObsidianFieldlands");
            game.Place(map, 46, 60, Direction.Up);
            while (!game.Party.IsFull) game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 5));
            while (game.Boxes.Store(new Pokemon(PokemonDatabase.Get("Bidoof")!, 2)) != null) { }
            var ball = ItemDatabase.Get("Poké Ball")!;
            game.Bag.AddItem(ball, 30);
            int balls = game.Bag.GetQuantity(ball);
            game.FieldRandom = new Random(3);
            game.StandWild("Bidoof", 3, 46, 57, Direction.Up);

            // The key is the throw's, and no ball flies: none is spent, and nothing is caught into nowhere
            Assert.True(game.ThrowFromTheField());
            Assert.Null(game.FieldThrow);
            Assert.Equal(balls, game.Bag.GetQuantity(ball));

            // With a place in a box the ball flies
            Assert.True(game.Boxes.Remove(game.Boxes.All.First()));
            Assert.True(game.ThrowFromTheField());
            Assert.NotNull(game.FieldThrow);
            Assert.Equal(balls - 1, game.Bag.GetQuantity(ball));
        }
        finally
        {
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    [Fact]
    public void TheGameIsNotSavedWhileABallThrownInTheFieldIsInTheAir()
    {
        // The ball is spent as it leaves the hand and what it caught is kept only as the throw ends: the close
        // button's SAVE AND QUIT between the two would save the ball gone and no Pokémon
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        var game = engine.Drive;
        // What the close button's question would offer this moment
        bool CanSave()
        {
            game.RequestClose();
            bool can = game.ClosePrompt.CanSave;
            game.AnswerClose(PokemonPlatinumEngine.UI.CloseChoice.KeepPlaying);
            return can;
        }
        try
        {
            var map = MapDatabase.Get("ObsidianFieldlands");
            game.Place(map, 46, 60, Direction.Up);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 5));
            game.Bag.AddItem(ItemDatabase.Get("Poké Ball")!, 30);
            game.State = GameState.Overworld;
            // The place is come to through the game's own loop: a frame or two, before anything wild is near
            for (int f = 0; f < 10 && !CanSave(); f++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
            }
            Assert.True(CanSave(), $"with nothing under way the field can be saved (the game is in {game.State}, script {game.ScriptNow})");

            game.FieldRandom = new Random(3);
            var (x, y) = (game.Player.GridX, game.Player.GridY);
            game.Place(map, x, y, Direction.Up);
            var bidoof = game.StandWild("Bidoof", 3, x, y - 3, Direction.Up);
            bidoof.Pokemon.CurrentHP = 1;
            Assert.True(game.ThrowFromTheField());
            Assert.NotNull(game.FieldThrow);
            Assert.False(CanSave(), "SAVE AND QUIT was offered with the ball in the air");

            for (int f = 0; f < 600 && game.KeepTheThrow(1f / 60f); f++) { }
            Assert.Null(game.FieldThrow);
            // (one that broke free and turned to fight has begun a battle, which is another reason not to save)
            if (game.State == GameState.Overworld) Assert.True(CanSave(), "the throw is over and the field can't be saved");
        }
        finally
        {
            InputManager.Feed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    [Fact]
    public void AnAlphaThatBreaksFreeTurnsToFightAndIsMetInTheFieldsOwnWildBattle()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            var map = MapDatabase.Get("ObsidianFieldlands");
            game.Place(map, 46, 60, Direction.Up);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 5));
            game.Bag.AddItem(ItemDatabase.Get("Poké Ball")!, 5);
            var alpha = game.StandWild("Geodude", 15, 46, 57, Direction.Down, alpha: true);
            Assert.True(alpha.Pokemon.IsAlpha);
            // A seed under which the ball breaks: an alpha that breaks free always fights
            int seed = Enumerable.Range(0, 500).First(s => FieldCatch.Throw(alpha.Pokemon, ItemDatabase.Get("Poké Ball")!, 3, false, true, true,
                new Random(s), new BattleConditions(), Ruleset.Current, game.Party.Members[0]).End == FieldThrowEnd.BrokeFree);
            game.FieldRandom = new Random(seed);
            Assert.True(game.ThrowFromTheField());
            for (int f = 0; f < 600 && game.KeepTheThrow(1f / 60f); f++) { }
            Assert.Equal(FieldEscape.Fights, game.LastFieldThrow!.Escape);
            for (int f = 0; f < 600 && game.Battle == null; f++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
            }
            Assert.NotNull(game.Battle);
            Assert.Equal(alpha.Pokemon.Personality, game.Battle!.EnemyPokemon.Personality);
            Assert.True(game.Battle.EnemyPokemon.IsAlpha);
            Assert.Null(game.LastFieldCatch);
        }
        finally
        {
            InputManager.Feed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    [Fact]
    public void AThrowIsAimedStraightAheadFirstAndOtherwiseOffTheLineWithinTheCone()
    {
        static bool Open(int x, int y, int tx, int ty) => true;
        // Facing north from 10,10: one straight ahead at five tiles wins over a nearer one off the line
        var places = new List<(int, int)> { (11, 8), (10, 5) };
        Assert.Equal((1, 5), FieldCatch.Aim(Direction.Up, 10, 10, places, Open));
        // With none straight ahead the nearest off the line is aimed at, its distance as the crow flies
        Assert.Equal((0, 2), FieldCatch.Aim(Direction.Up, 10, 10, new List<(int, int)> { (11, 8), (13, 4) }, Open));
        // Too far to one side (a tile sideways for every two ahead), behind, or beyond the furthest reach: nobody
        Assert.Null(FieldCatch.Aim(Direction.Up, 10, 10, new List<(int, int)> { (13, 8), (10, 12), (10, -1) }, Open));
        // A tile between that is shut stops the line, and the next one is aimed at
        bool Wall(int x, int y, int tx, int ty) => (x, y) != (10, 7);
        Assert.Equal((1, 4), FieldCatch.Aim(Direction.Up, 10, 10, new List<(int, int)> { (10, 5), (12, 7) }, Wall));
        // The same field always gives the same aim, west before east at the same distance
        Assert.Equal((1, 2), FieldCatch.Aim(Direction.Up, 10, 10, new List<(int, int)> { (11, 8), (9, 8) }, Open));
    }

    [Fact]
    public void AnOffTheLineThrowLandsOnTheLineToThePokemon()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            var map = MapDatabase.Get("ObsidianFieldlands");
            game.Place(map, 46, 60, Direction.Up);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 5));
            game.Bag.AddItem(ItemDatabase.Get("Poké Ball")!, 5);
            var bidoof = game.StandWild("Bidoof", 3, 47, 57, Direction.Up);
            var aim = game.WildAhead();
            Assert.NotNull(aim);
            Assert.Same(bidoof, aim!.Value.Wild);
            Assert.Equal(3, aim.Value.Distance);
            game.FieldRandom = new Random(1);
            Assert.True(game.ThrowFromTheField());
            var show = game.FieldThrow!;
            // The ball comes down on the Pokémon's own tile, a tile east of the thrower's line
            Assert.InRange(show.To.X, 47f, 48f);
            Assert.InRange(show.To.Z, 57f, 58.2f);
        }
        finally
        {
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    [Fact]
    public void TheShouldersTurnTheHandThroughTheBallsToTheLeadWhichIsSentToBattle()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = RegionDatabase.Hisui;
        engine.StartNewGame();
        var game = engine.Drive;
        try
        {
            var map = MapDatabase.Get("ObsidianFieldlands");
            game.Place(map, 46, 60, Direction.Up);
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rowlet")!, 5));
            game.Bag.AddItem(ItemDatabase.Get("Poké Ball")!, 3);
            game.Bag.AddItem(ItemDatabase.Get("Feather Ball")!, 2);
            var choices = game.HandChoices();
            Assert.Equal(3, choices.Count);
            Assert.Contains("Poké Ball", choices);
            Assert.Contains("Feather Ball", choices);
            Assert.Null(choices[^1]);
            // A step on from the ball in hand, through the other ball, to the Pokémon and round again
            string first = game.BallInHand()!.Name;
            Assert.True(game.TurnTheHand(1));
            Assert.NotEqual(first, game.BallInHand()!.Name);
            Assert.True(game.TurnTheHand(1));
            Assert.True(game.HoldsPokemon);
            Assert.True(game.TurnTheHand(1));
            Assert.False(game.HoldsPokemon);
            Assert.Equal(first, game.BallInHand()!.Name);
            Assert.True(game.TurnTheHand(-1));
            Assert.True(game.HoldsPokemon);

            // Too far for the lead: told so, and nothing happens
            var far = game.StandWild("Bidoof", 3, 46, 53, Direction.Down);
            Assert.True(game.ThrowFromTheField());
            Assert.Null(game.Battle);
            Assert.Null(game.FieldThrow);
            game.WildInSight.Remove(far, (b, on) => { if (!on) map.NPCs.Remove(b); });
            // Within reach the two battle, no ball spent
            var near = game.StandWild("Starly", 3, 46, 57, Direction.Up);
            Assert.True(game.ThrowFromTheField());
            for (int f = 0; f < 600 && game.Battle == null; f++)
            {
                InputManager.Feed(ActionFrame.None);
                engine.Update(1f / 60f);
            }
            Assert.NotNull(game.Battle);
            Assert.Equal(near.Pokemon.Personality, game.Battle!.EnemyPokemon.Personality);
            Assert.Equal(3, game.Bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        }
        finally
        {
            InputManager.Feed(null);
            Ruleset.Use(RulesPreset.Platinum);
        }
    }

    [Fact]
    public void APokemonOfHisuisIsShownInAStrangeBallOutsideHisuiAndItsOwnBallStays()
    {
        var mon = new Pokemon(PokemonDatabase.Get("Bidoof")!, 5) { Ball = "Feather Ball", Region = RegionDatabase.Hisui };
        Assert.Equal("Feather Ball", StrangeBall.Shown(mon, mon.Ball!, RegionDatabase.Hisui));
        Assert.Equal(StrangeBall.Name, StrangeBall.Shown(mon, mon.Ball!, RegionDatabase.Sinnoh));
        // A tool or a test with no game shows every ball as its own
        Assert.Equal("Feather Ball", StrangeBall.Shown(mon, mon.Ball!, null));
        var sinnohs = new Pokemon(PokemonDatabase.Get("Bidoof")!, 5) { Ball = "Poké Ball", Region = RegionDatabase.Sinnoh };
        Assert.Equal("Poké Ball", StrangeBall.Shown(sinnohs, sinnohs.Ball!, RegionDatabase.Sinnoh));
        string? before = StrangeBall.Here;
        try
        {
            StrangeBall.Here = RegionDatabase.Sinnoh;
            Assert.Equal(StrangeBall.Name, PokemonPlatinumEngine.Graphics.BattleBall.NameFor(mon));
            Assert.Equal("Feather Ball", mon.Ball);
        }
        finally
        {
            StrangeBall.Here = before;
        }
    }
}
