using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using static PokemonPlatinumTests.Scenario;

namespace PokemonPlatinumTests;

/// <summary>
/// No room for a Pokémon (found 2026-12-05; rulings, "No room for a Pokémon"): with the team and every box full a
/// catch or a gift had nowhere to go and was dropped, registered in the Pokédex and told "was transferred to the
/// box". A ball is refused before it is spent, in a battle and in the field; what the game itself gives is held aside,
/// saved, and put into a box by itself as soon as one has a place. The engine's tests run a whole game with no window,
/// on seeded dice, in a folder of their own, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class NoRoomTests
{
    private const float Frame = 1f / 60f;

    private static Party FullTeam()
    {
        var party = new Party();
        for (int i = 0; i < 6; i++) party.Add(Mon("Machamp", 50, "Strength"));
        return party;
    }

    private static PcBoxes FullPc(int free = 0)
    {
        var pc = new PcBoxes();
        while (pc.Free > free) Assert.NotNull(pc.Store(Mon("Bidoof", 2)));
        return pc;
    }

    private static BattleEngine Wild(Party party, PcBoxes? pc, Inventory bag, BattleKind kind = BattleKind.Normal, BattleConditions? conditions = null, int balls = 0) =>
        new(new BattleSetup
        {
            PlayerParty = party, Inventory = bag, Pokedex = new Pokedex(), PcStorage = pc, Kind = kind, Conditions = conditions, SpecialBalls = balls,
            WildPokemon = new List<Pokemon> { Mon("Starly", 3) },
            Random = Steady().Force(RollKind.CatchShake, 0), Rules = Ruleset.Platinum
        });

    private static Inventory BagOf(string item, int count)
    {
        var bag = new Inventory();
        bag.AddItem(ItemDatabase.Get(item)!, count);
        return bag;
    }

    // ------------------------------------------------------------------ a ball in a battle

    [Fact]
    public void ABallIsRefusedWithNoPlaceLeftForTheCatchAndNothingIsSpent()
    {
        var (party, pc, bag) = (FullTeam(), FullPc(), BagOf("Poké Ball", 5));
        var battle = Wild(party, pc, bag);
        Settle(battle);
        Assert.Equal(0, battle.Core.RoomForCatches);

        battle.UseBagItem("Poké Ball");
        Assert.Equal("There's no room left on your team or in your PC Boxes!", battle.CurrentMessage);
        Settle(battle);

        Assert.Null(battle.Caught);
        Assert.False(battle.IsBattleOver);
        Assert.Equal(5, bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        Assert.DoesNotContain(battle.Core.Log, e => e is BallThrown);
        Assert.Equal(BattleMenuState.Main, battle.HUD.MenuState);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void WithOnePlaceLeftTheCatchLandsInIt(bool inABox)
    {
        var party = FullTeam();
        if (!inABox) party.RemoveAt(5);
        var pc = FullPc(free: inABox ? 1 : 0);
        var bag = BagOf("Poké Ball", 5);
        var battle = Wild(party, pc, bag);
        Settle(battle);
        Assert.Equal(1, battle.Core.RoomForCatches);

        battle.UseBagItem("Poké Ball");
        Settle(battle);

        var caught = battle.Caught;
        Assert.NotNull(caught);
        Assert.Equal(4, bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        Assert.Equal(inABox, pc.All.Contains(caught!));
        Assert.Equal(!inABox, party.Members.Contains(caught!));
    }

    [Fact]
    public void WhereTheCatchGoesElsewhereOrNobodyCountsABallIsThrownAsBefore()
    {
        // Pal Park's catch is the show's and the Bug-Catching Contest's the contest's: a full PC is no reason there
        var park = Wild(FullTeam(), FullPc(), BagOf("Safari Ball", 1), BattleKind.PalPark, balls: 6);
        Settle(park);
        Assert.Null(park.Core.RoomForCatches);
        Assert.Null(park.Core.WhyNot(BattleChoice.UseItem(park.Core.PlayerSlots[0].Place, "Safari Ball")));

        var contest = Wild(FullTeam(), FullPc(), BagOf("Sport Ball", 1), conditions: new BattleConditions { OnlyBall = "Sport Ball" }, balls: 20);
        Settle(contest);
        Assert.Null(contest.Core.RoomForCatches);
        Assert.Null(contest.Core.WhyNot(BattleChoice.UseItem(contest.Core.PlayerSlots[0].Place, "Sport Ball")));

        // A battle given no PC (a tool's, a test's) counts nothing, as it always did
        var noPc = Wild(FullTeam(), null, BagOf("Poké Ball", 1));
        Settle(noPc);
        Assert.Null(noPc.Core.RoomForCatches);
        Assert.Null(noPc.Core.WhyNot(BattleChoice.UseItem(noPc.Core.PlayerSlots[0].Place, "Poké Ball")));

        // The Great Marsh's catch joins the team or a box like any other
        var marsh = Wild(FullTeam(), FullPc(), new Inventory(), BattleKind.Safari, balls: 30);
        Settle(marsh);
        Assert.Equal(0, marsh.Core.RoomForCatches);
        Assert.Equal(BattleCore.NoRoomRefusal, marsh.Core.WhyNot(BattleChoice.UseItem(marsh.Core.PlayerSlots[0].Place, "Safari Ball")));
    }

    // ------------------------------------------------------------------ what the game gives

    private static GameEngine NewGame()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        engine.NewGameRegion = "Sinnoh";
        engine.StartNewGame();
        var game = engine.Drive;
        StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
        game.Party.Clear();
        for (int i = 0; i < 6; i++) game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 30));
        game.State = GameState.Overworld;
        game.Place(MapDatabase.Get("Sinnoh"), 116, 886, Direction.Right);
        game.TrainersLookOnArrival = false;
        for (int f = 0; f < 120; f++) Run(engine);
        return engine;
    }

    private static void Run(GameEngine engine, bool press = false)
    {
        InputManager.Feed(press ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
        engine.Update(Frame);
    }

    private static void InAFolder(Action test)
    {
        string folder = Path.Combine(Path.GetTempPath(), "no-room-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(7);
            test();
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            PlayerIdentity.InRegion(RegionDatabase.First);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void AGiftWithNoPlaceLeftIsHeldAsideSavedAndBoxedWhenAPlaceComesFree()
    {
        InAFolder(() =>
        {
            var engine = NewGame();
            var game = engine.Drive;
            while (game.Boxes.Store(new Pokemon(PokemonDatabase.Get("Bidoof")!, 2)) != null) { }
            Assert.True(game.Boxes.IsFull);
            Assert.Equal(0, engine.RoomLeft);

            // A script's gift, through the game's own host: the flag after it is set, as it always was
            var library = ScriptLibrary.FromSources(("test", """
                script Gift
                  givepokemon "Eevee" 20
                  setflag FLAG_TEST_GOT_THE_GIFT
                """), ("common", ""));
            engine.StartScript(library.All.First(s => s.File == "test"));
            for (int f = 0; f < 600 && engine.ScriptRunning; f++) Run(engine, press: f % 8 == 0);
            Assert.False(engine.ScriptRunning);
            Assert.True(game.Story.Has("FLAG_TEST_GOT_THE_GIFT"));

            // The Eevee is nowhere on the team or in a box, and is not lost: it is held aside, the player's own
            var eevee = Assert.Single(game.OwnedPokemon, p => p.Species.Name == "Eevee");
            Assert.DoesNotContain(eevee, game.Party.Members);
            Assert.DoesNotContain(eevee, game.Boxes.All);
            for (int f = 0; f < 30; f++) Run(engine);
            Assert.Single(game.OwnedPokemon, p => p.Species.Name == "Eevee");

            // It is kept by the save, with an id of its own
            Assert.True(game.Save());
            var saved = SaveSlots.Read(SavePaths.Current, game.SaveSlot).Save!;
            var held = Assert.Single(saved.HeldAside!);
            Assert.Equal("Eevee", held.SpeciesName);
            Assert.NotNull(held.Id);
            Assert.Contains(held.Id!.Value, SlotMoves.Held(saved));

            var again = new GameEngine(new GameSettings { Muted = true });
            again.InitializeHeadless();
            again.PeopleStayPut = true;
            again.ContinueGame(game.SaveSlot);
            for (int f = 0; f < 600 && again.Drive.State != GameState.Overworld; f++) Run(again);
            for (int f = 0; f < 120; f++) Run(again);
            var back = Assert.Single(again.Drive.OwnedPokemon, p => p.Species.Name == "Eevee");
            Assert.Equal(held.Id, back.Id);
            Assert.DoesNotContain(back, again.Drive.Boxes.All);

            // A place comes free in a box: it goes there by itself, and never onto the team
            again.Drive.Party.RemoveAt(5);
            for (int f = 0; f < 30; f++) Run(again);
            Assert.DoesNotContain(back, again.Drive.Boxes.All);
            var freed = again.Drive.Boxes.All.First(p => p.Species.Name == "Bidoof");
            Assert.True(again.Drive.Boxes.Remove(freed));
            for (int f = 0; f < 30; f++) Run(again);
            Assert.Contains(back, again.Drive.Boxes.All);
            Assert.DoesNotContain(back, again.Drive.Party.Members);
            Assert.True(again.Drive.Save());
            Assert.Null(SaveSlots.Read(SavePaths.Current, again.Drive.SaveSlot).Save!.HeldAside);
        });
    }

    [Fact]
    public void AGameWithRoomKeepsNobodyAsideAndItsSaveSaysNothingOfIt()
    {
        InAFolder(() =>
        {
            var engine = NewGame();
            var game = engine.Drive;
            Assert.Equal(Kept.InABox, engine.TakeIn(new Pokemon(PokemonDatabase.Get("Eevee")!, 20)));
            game.Party.RemoveAt(5);
            Assert.Equal(Kept.OnTheTeam, engine.TakeIn(new Pokemon(PokemonDatabase.Get("Starly")!, 4)));
            Assert.Equal(Kept.InABox, engine.TakeIn(new Pokemon(PokemonDatabase.Get("Shinx")!, 4), boxOnly: true));
            Assert.True(game.Save());
            Assert.DoesNotContain("heldAside", File.ReadAllText(SavePaths.Current.Slot(game.SaveSlot)), StringComparison.OrdinalIgnoreCase);
        });
    }
}
