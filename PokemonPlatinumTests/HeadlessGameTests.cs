using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Foreign;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 16 · T12: the whole game with no window. A new game, steps through the engine's own steering, a wild
/// battle on seeded dice, a warp's fade over frames, the nurse spoken to, a save in a folder of the test's own and
/// the game continued from it: every frame the engine's own <see cref="GameEngine.Update"/>, fed its actions as
/// frames, and nothing drawn. It shares the dice, the save folder and the databases with the whole process, so it
/// runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class HeadlessGameTests
{
    private const float Frame = 1f / 60f;

    [Fact]
    public void ANewGameIsPlayedSavedAndContinuedWithNoWindow()
    {
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        var heard = AudioManager.Listen();
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(12);

            var engine = Headless();
            var game = engine.Drive;
            Assert.True(engine.IsHeadless);
            Assert.Equal(GameState.Title, game.State);

            // A new game begins in the player's room with nothing (plan 02 · S4); it is taken past the first chapter as
            // the harness takes it (OpeningTests plays the chapter itself)
            engine.NewGameRegion = "Sinnoh";
            engine.StartNewGame();
            Assert.Equal(0, game.Party.Count);
            Assert.Same(Ruleset.Modern, Ruleset.Current);
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            var lead = new Pokemon(PokemonDatabase.Get("Turtwig")!, 20);
            game.Party.Add(lead);
            game.Bag.AddItem(ItemDatabase.Get("Poké Ball")!, 10);
            game.State = GameState.Overworld;

            // Out on Route 201's grass, walked back and forth by the engine's own steps until something jumps out
            var sinnoh = MapDatabase.Get("Sinnoh");
            var (gx, gy) = GrassPair(sinnoh, 116, 886);
            game.Place(sinnoh, gx, gy, Direction.Right);
            game.TrainersLookOnArrival = false;
            int steps = 0;
            for (int f = 0; f < 60 * 600 && game.State == GameState.Overworld; f++)
            {
                engine.Steering = (game.Player.GridX == gx ? Direction.Right : Direction.Left, false);
                Run(engine, ActionFrame.None);
                if (game.Player.GridX != gx && game.Player.GridX != gx + 1) Assert.Fail($"The walk left the grass at {game.Player.GridX},{game.Player.GridY}.");
                steps++;
            }
            engine.Steering = null;
            Assert.NotEqual(GameState.Overworld, game.State);
            Until(engine, () => game.State == GameState.Battle, "the battle");

            // The battle, won with the lead's first damaging move (which the newest learnset puts where it puts it,
            // plan 06 · R19), its lines read on with the confirm button as frames
            var battle = game.Battle!;
            string foe = battle.EnemyPokemon.Species.Name;
            int hit = lead.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status);
            Until(engine, () => battle.IsBattleOver || battle.HUD.MenuState == BattleMenuState.Main, "the battle's menu", press: true);
            for (int guard = 0; guard < 60 * 120 && !battle.IsBattleOver; guard++)
            {
                if (battle.HUD.MenuState == BattleMenuState.Main) battle.SelectMove(hit);
                Run(engine, guard % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            }
            Assert.True(battle.IsBattleOver, $"The battle with {foe} never ended.");
            Until(engine, () => game.State == GameState.Overworld, "the field after the battle", press: true);
            Assert.False(lead.IsFainted);
            Assert.Contains(heard, s => s.StartsWith("cry "));

            // Into Sandgem Town's Pokémon Center by its door: a warp's fade closes, the map changes at its midpoint and
            // it opens on the room
            var door = sinnoh.Warps.FirstOrDefault(w => w.TargetMap == "PokemonCenter")
                ?? throw new InvalidOperationException("Sandgem Town's Pokémon Center has no door on the map of Sinnoh.");
            game.Place(sinnoh, door.SourceX, door.SourceY + 1, Direction.Up);
            engine.Steering = (Direction.Up, false);
            Until(engine, () => game.State == GameState.Transition, "the door's fade");
            engine.Steering = null;
            Until(engine, () => game.State == GameState.Overworld, "the room");
            Assert.Equal("PokemonCenter", game.Map.Name);

            // The nurse, spoken to from across her counter, heals the team: her lines and her question answered with
            // the confirm button
            var nurse = game.Map.NPCs.First(n => n.IsHealingNurse);
            game.Place(game.Map, nurse.GridX, nurse.GridY + 2, Direction.Up);
            lead.CurrentHP = 1;
            game.Interact();
            Until(engine, () => game.State == GameState.Overworld && !engine.ScriptRunning, "the nurse's end", press: true);
            Assert.Equal(lead.MaxHP, lead.CurrentHP);

            // Saved into the test's folder, and continued by a game started afresh on the same tile
            var (x, y) = (game.Player.GridX, game.Player.GridY);
            Assert.True(game.Save());
            Assert.True(File.Exists(Path.Combine(folder, SavePaths.SlotName(game.SaveSlot))));
            int slot = game.SaveSlot;

            var again = Headless();
            Assert.Equal(GameState.Title, again.Drive.State);
            again.ContinueGame(slot);
            Until(again, () => again.Drive.State == GameState.Overworld, "the continued game");
            Assert.Equal("PokemonCenter", again.Drive.Map.Name);
            Assert.Equal((x, y), (again.Drive.Player.GridX, again.Drive.Player.GridY));
            Assert.Equal("Turtwig", again.Drive.Party.Members[0].Species.Name);
            Assert.Equal(lead.Level, again.Drive.Party.Members[0].Level);
            Assert.True(steps > 0);
        }
        finally
        {
            InputManager.Feed(null);
            AudioManager.StopListening();
            Dice.Seed(null);
            // The game put the modern rules in force (plan 06 · R19); the rest of the run reads Platinum's baseline, as every
            // test does that hands its battle no rules of its own
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void TheWelcomePlaysTheSongOfTheRegionTheGameBeginsIn()
    {
        // NEW GAME on the title: Sinnoh's welcome has a song of its own (2026-12-24), every other region's the shared one,
        // whatever region was played before it
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        string? region = AudioManager.Region;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            foreach (var (begins, song) in new[] { (RegionDatabase.Sinnoh, "sinnoh/intro"), (RegionDatabase.Kanto, "common/intro"), (null, "sinnoh/intro") })
            {
                var engine = Headless();
                engine.NewGameRegion = begins;
                AudioManager.Region = RegionDatabase.Hoenn;
                Until(engine, () => engine.Drive.State == GameState.Intro, "the welcome", press: true);
                Assert.Equal(song, PokemonPlatinumEngine.Audio.MusicDirector.Resolve(PokemonPlatinumEngine.Audio.MusicRole.Introduction,
                    AudioManager.Region, PokemonPlatinumEngine.Audio.MusicLibrary.Exists));
            }
        }
        finally
        {
            InputManager.Feed(null);
            AudioManager.Region = region;
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void TheDexNavSwitchedOffPlaysPlatinumsGrassAndSwitchedOnFindsARustle()
    {
        // Plan 10 · F12: off, a walk through the grass finds nothing hiding and the run button stays a run; on, a rustle
        // turns up within the walk and the run button creeps. The player has no Pokémon, so no wild battle interrupts
        var paths = SavePaths.Current;
        try
        {
            Dice.Seed(12);
            foreach (bool on in new[] { false, true })
            {
                var engine = Headless();
                var game = engine.Drive;
                engine.NewGameRegion = "Sinnoh";
                engine.StartNewGame();
                StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
                game.Party.Clear();
                game.State = GameState.Overworld;
                var sinnoh = MapDatabase.Get("Sinnoh");
                var (gx, gy) = GrassPair(sinnoh, 116, 886);
                game.Place(sinnoh, gx, gy, Direction.Right);
                game.TrainersLookOnArrival = false;
                game.DexNav.On = on;
                bool rustled = false, creeps = false;
                for (int f = 0; f < 60 * 120 && !(on && rustled); f++)
                {
                    engine.Steering = (game.Player.GridX == gx ? Direction.Right : Direction.Left, false);
                    Run(engine, ActionFrame.None);
                    rustled |= game.DexNavRustle != null;
                    creeps |= game.Player.SneaksInsteadOfRunning;
                }
                engine.Steering = null;
                Assert.Equal(on, rustled);
                Assert.Equal(on, creeps);
            }
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
        }
    }

    [Fact]
    public void ARegionCrossedIntoMeetsThePlayerAtItsMappedLevels()
    {
        // Plan 18 · W4: a game begun in Sinnoh meets Kanto's wild Pokémon at Kanto's mapped levels (FireRed's 3 is 63:
        // 62 + 42 / 61, rounded), and one begun in Kanto at FireRed's own
        var paths = SavePaths.Current;
        try
        {
            Dice.Seed(12);
            foreach (var (began, expected) in new[] { ("Sinnoh", 63), ("Kanto", 3) })
            {
                var engine = Headless();
                var game = engine.Drive;
                engine.NewGameRegion = began;
                engine.StartNewGame();
                game.Party.Clear();
                game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 70));
                game.State = GameState.Overworld;
                Assert.Equal(began, game.BuildSave().BeganIn);
                // A save carries the build that wrote it (plan 16 · T2)
                Assert.Equal(PokemonPlatinumEngine.Core.Diagnostics.GameVersion.Shown, game.BuildSave().GameVersion);

                game.Place(MapDatabase.Get("Kanto"), 66, 268, Direction.Down);
                game.StartWildBattle(new WildEncounterEntry { SpeciesName = "Rattata", MinLevel = 3, MaxLevel = 3, Weight = 100 });
                Until(engine, () => game.State == GameState.Battle, "the battle");
                Assert.Equal(expected, game.Battle!.EnemyPokemon.Level);
            }
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
        }
    }

    [Fact]
    public void ATrainerOfARegionCrossedIntoIsMetAtTheStageItsLevelAllows()
    {
        // Plan 18 · W4b-2 with plan 03 · D15-A: Route 30's Joey's Rattata of 4 is met at 105 as a game begun in Sinnoh
        // meets Johto, a Raticate and then our Ratchisel; a game begun in Johto meets HeartGold's own Rattata
        var paths = SavePaths.Current;
        try
        {
            Dice.Seed(12);
            foreach (var (began, expected) in new[] { ("Sinnoh", "Ratchisel"), ("Johto", "Rattata") })
            {
                var engine = Headless();
                var game = engine.Drive;
                engine.NewGameRegion = began;
                engine.StartNewGame();
                game.Party.Clear();
                game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 70));
                game.State = GameState.Overworld;
                game.Place(MapDatabase.Get("Johto"), 553, 334, Direction.Up);
                var joey = game.Map.Everyone.First(n => n.Key == "r30_gsboy2");
                game.StartTrainerBattle(joey);
                Until(engine, () => game.State == GameState.Battle, "the battle");
                Assert.Equal(expected, game.Battle!.EnemyPokemon.Species.Name);
                // The trainer of the map keeps HeartGold's team
                Assert.Equal("Rattata", joey.TrainerData!.Party.Members[0].Species.Name);
            }
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
        }
    }

    [Fact]
    public void ARematchInARegionGonePastIsMetAtTheFurthestHallOfFamesLevels()
    {
        // Plan 18 · W4b, L9: Cynthia's rematch (her first Pokémon of 74) in Sinnoh is Platinum's until a Hall of Fame past
        // Sinnoh is entered, then Kanto's 119 and Johto's 149 (Models.RematchLevels; the numbers by the script of the
        // rulings' "Rematches of a region gone past"); a trainer of the place who is no rematch keeps Platinum's level
        var paths = SavePaths.Current;
        try
        {
            Dice.Seed(12);
            foreach (var (flags, cynthia) in new[] { (new string[0], 74), (new[] { "SinnohHallOfFame", "KantoHallOfFame" }, 119), (new[] { "SinnohHallOfFame", "KantoHallOfFame", "JohtoHallOfFame" }, 149) })
            {
                var engine = Headless();
                var game = engine.Drive;
                engine.NewGameRegion = "Sinnoh";
                engine.StartNewGame();
                foreach (var flag in flags) game.Story.Set(flag);
                game.Party.Clear();
                game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 100));
                game.State = GameState.Overworld;
                game.Place(MapDatabase.Get("Sinnoh"), 116, 886, Direction.Right);
                var someone = game.Map.Everyone.First(n => n.IsTrainer && n.TrainerData != null);
                var own = someone.TrainerData!;
                var team = new Trainer { Id = "champion_cynthia_rematch" };
                TrainerDatabase.Fill(team, TrainerDatabase.Get(team.Id)!);
                someone.TrainerData = team;
                game.StartTrainerBattle(someone);
                Until(engine, () => game.State == GameState.Battle, "the battle");
                Assert.Equal(cynthia, game.Battle!.EnemyPokemon.Level);
                // The trainer of the map keeps the data's team
                Assert.Equal(74, team.Party.Members[0].Level);
                someone.TrainerData = own;
            }
        }
        finally
        {
            InputManager.Feed(null);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
        }
    }

    [Fact]
    public void TheSignOverTheFieldNamesTheAreaInTheChosenLanguage()
    {
        // Plan 17 · N6b, slice 4: walking into an area showed its English name under every language
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(12);
            var engine = Headless();
            var game = engine.Drive;
            engine.NewGameRegion = "Sinnoh";
            engine.StartNewGame();
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            var sinnoh = MapDatabase.Get("Sinnoh");
            game.Place(sinnoh, 116, 886, Direction.Right);
            Text.Use("ro");
            game.EnterArea();
            Assert.Equal("Orășelul Twinleaf", game.LocationSign.Name);
        }
        finally
        {
            Text.Use(Text.English);
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void RouteFortysGuideCrossesIntoTheBattleFrontierAndBackWithTheTeamAndOneSetOfRecords()
    {
        // Plan 20 · J13, part d: a Johto Champion spoken to by Route 40's guide comes out on Sinnoh's Battle Frontier by
        // the game's own crossing, and the guide on the grounds takes them back; the team, the region and the records
        // come through as they were
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(12);
            var engine = Headless();
            var game = engine.Drive;
            engine.NewGameRegion = "Johto";
            engine.StartNewGame();
            game.Story.Set("JohtoHallOfFame");
            game.Story.SetVar(SpawnLocations.VariableOf(RegionDatabase.Johto), 2);
            game.Party.Clear();
            foreach (string species in new[] { "Typhlosion", "Ampharos", "Gyarados" }) game.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, 60));
            var team = game.Party.Members.ToList();
            var records = game.Frontier;
            records.GivePoints(12);
            game.State = GameState.Overworld;

            var gate = MapDatabase.Get("Route40_FrontierGate");
            Assert.Equal("Route40_FrontierGate", gate.Name);
            game.Place(gate, 5, 4, Direction.Up);
            game.TrainersLookOnArrival = false;
            game.Interact();
            Assert.True(engine.ScriptRunning);
            Until(engine, () => game.Map.Name == "BattleFrontier" && game.State == GameState.Overworld && !engine.ScriptRunning, "the Battle Frontier", press: true);
            Assert.Equal((47, 51), (game.Player.GridX, game.Player.GridY));
            Assert.Equal(RegionDatabase.Sinnoh, engine.Here.Id);
            Assert.Equal(team, game.Party.Members);
            Assert.All(game.Party.Members, p => Assert.Equal(RegionDatabase.Johto, p.Region));
            Assert.Same(records, game.Frontier);

            // The Johto guide stands beside the tile, and takes the player back to Route 40
            Assert.Contains(game.Map.NPCs, n => n.Name == "Guide" && (n.GridX, n.GridY) == (46, 51));
            game.Frontier.GivePoints(3);
            game.Place(game.Map, 47, 51, Direction.Left);
            game.Interact();
            Assert.True(engine.ScriptRunning);
            Until(engine, () => game.Map.Name == "Route40_FrontierGate" && game.State == GameState.Overworld && !engine.ScriptRunning, "Route 40's gate", press: true);
            Assert.Equal((5, 4), (game.Player.GridX, game.Player.GridY));
            Assert.Equal(RegionDatabase.Johto, engine.Here.Id);
            Assert.Equal(team, game.Party.Members);
            Assert.Same(records, game.Frontier);
            Assert.Equal(15, game.Frontier.BattlePoints);
            Assert.Equal(2, game.Story.Var(SpawnLocations.VariableOf(RegionDatabase.Johto)));
            // And the save holds the one set
            Assert.Equal(15, game.BuildSave().Frontier!.BattlePoints);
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
    public void AGameWithNoWindowRefusesToDraw()
    {
        var engine = new GameEngine(new GameSettings());
        engine.InitializeHeadless();
        Assert.Throws<InvalidOperationException>(engine.Draw);
        engine.Close();
    }

    [Fact]
    public void ATradeWhoseSaveFailedIsSavedBeforeItsReceiptIsAcknowledgedAndOnlyOnce()
    {
        // The bug hunt's 1.9 lead, the engine's half: a swap whose own write fails throws, so the receipt is not
        // acknowledged; while the slot can't be written EnsureSaved throws too; once it can, it writes the swap; and
        // once a save holds the swap it writes nothing more (WriteSave clears tradeNotSaved)
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            SavePaths.Current = SavePaths.In(folder);
            Dice.Seed(12);
            var engine = Headless();
            var game = engine.Drive;
            engine.NewGameRegion = "Sinnoh";
            engine.StartNewGame();
            StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
            var given = new Pokemon(PokemonDatabase.Get("Turtwig")!, 20);
            game.Party.Add(given);
            game.GiveIds();
            Assert.True(game.Save());
            var keeper = game.TradeKeeper;
            Assert.True(keeper.Holds(given.Id));

            // The slot can't be written: a folder stands where the save's temporary file goes
            string blocker = SaveManager.TempOf(game.SaveFile);
            Directory.CreateDirectory(blocker);
            var received = SavedPokemonData.FromPokemon(new Pokemon(PokemonDatabase.Get("Bidoof")!, 12));
            Assert.Throws<InvalidOperationException>(() => keeper.Swap(Guid.NewGuid(), received));
            Assert.ThrowsAny<IOException>(() => keeper.Swap(given.Id, received));
            Assert.Contains(game.Party.Members, p => p.Species.Name == "Bidoof");
            Assert.Equal("Turtwig", SpeciesSaved());
            Assert.ThrowsAny<IOException>(() => keeper.EnsureSaved());
            Assert.Equal("Turtwig", SpeciesSaved());

            // It can be written again: the swap goes into the slot
            Directory.Delete(blocker);
            keeper.EnsureSaved();
            Assert.Equal("Bidoof", SpeciesSaved());

            // and is never written again for that trade
            File.Delete(game.SaveFile);
            keeper.EnsureSaved();
            Assert.False(File.Exists(game.SaveFile));

            string SpeciesSaved()
            {
                var (outcome, save) = SaveManager.Load(game.SaveFile);
                Assert.Equal(SaveLoad.Ok, outcome);
                return save!.Party.Last().SpeciesName;
            }
        }
        finally
        {
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    [Fact]
    public void AMoveCutShortWhoseReceivingSaveIsDamagedIsKeptThroughASaveByHandUntilItCanBeUndone()
    {
        // The bug hunt's 1.9 lead, "BuildSave drops the receipts": a move between slots cut between its second and third
        // writes leaves the six in the receiving save alone, with an open receipt in both; if the receiving save then
        // reads as damaged in both its copies, the next start can't finish the move and leaves the source's receipt
        // open, which is the only record of the six once the damaged slot is deleted. A save by hand of the source in
        // the meantime must keep it, or the six are gone
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            var here = SavePaths.In(folder);
            SavePaths.Current = here;
            var six = AMoveCutShortIntoADamagedSave(here);

            // The game starts again, can't finish the move, and the source is continued and saved by hand
            var again = Headless();
            Assert.Equal(SaveLoad.Damaged, SaveSlots.Read(here, 2).Outcome);
            again.ContinueGame(1);
            Until(again, () => again.Drive.State == GameState.Overworld, "the continued game");
            Assert.True(again.Drive.Save());
            Assert.NotNull(SaveSlots.Read(here, 1).Save!.Receipts);

            // The damaged slot is deleted, and the next start gives the six back to the source
            Assert.True(SaveSlots.Delete(here, 2));
            SlotMoves.Resolve(here);
            var source = SaveSlots.Read(here, 1).Save!;
            Assert.Subset(SlotMoves.Held(source), six.ToHashSet());
            Assert.Null(source.Receipts);
        }
        finally
        {
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    // Slot 1 a game of eight Pokémon in its boxes, slot 2 a save with the National Pokédex; six of the eight moved from
    // the first into the second's park by a move cut short after its second write (both receipts open, the six in
    // slot 2 alone), and slot 2 then damaged in both its copies. Returns the six's ids
    private static List<Guid> AMoveCutShortIntoADamagedSave(SavePaths here)
    {
        Dice.Seed(12);
        var engine = Headless();
        var game = engine.Drive;
        engine.NewGameRegion = "Sinnoh";
        engine.StartNewGame();
        StoryMigration.PastTheOpening(game.Story, ScriptLibrary.Default);
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Turtwig")!, 20));
        for (int i = 0; i < 8; i++) Assert.NotNull(game.Boxes.Store(new Pokemon(PokemonDatabase.GetByDex(10 + i)!, 10)));
        game.SaveSlot = 1;
        Assert.True(game.Save());
        Assert.True(SaveSlots.Write(here, 2, new SaveData { PlayerName = "Dawn", NationalPokedex = true }));
        var six = SlotMoves.Boxed(SaveSlots.Read(here, 1).Save!).Select(b => b.Place.Pokemon.Id!.Value).Take(6).ToList();
        Assert.Equal(6, six.Count);
        Assert.Equal(MigrationBlock.CouldNotSave, SlotMoves.Move(here, 1, 2, six, write => write == 2));
        File.WriteAllText(here.Slot(2), "{ damaged");
        File.WriteAllText(SaveManager.BackupOf(here.Slot(2)), "{ damaged");
        Assert.Equal(SaveLoad.Damaged, SaveSlots.Read(here, 2).Outcome);
        return six;
    }

    [Fact]
    public void AMoveRefusedAtTheTitleAfterFinishingAnotherLeavesTheTitleHoldingTheSavesAsTheyNowAre()
    {
        // A move begins by finishing whatever an earlier one left (SlotMoves.Resolve), which can write any slot; refused
        // after that, it must not leave CONTINUE taking up the copy the title read before
        string folder = Path.Combine(Path.GetTempPath(), "headless-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var paths = SavePaths.Current;
        try
        {
            var here = SavePaths.In(folder);
            SavePaths.Current = here;
            var six = AMoveCutShortIntoADamagedSave(here);
            Assert.True(SaveSlots.Write(here, 3, new SaveData { PlayerName = "Barry", NationalPokedex = false }));

            // The title reads the saves (slot 1 without the six), the damaged slot is deleted, and a move into slot 3
            // is refused for its want of the National Pokédex, after it has given the six back to slot 1
            var engine = Headless();
            Assert.True(SaveSlots.Delete(here, 2));
            var request = new MigrateRequest(new MigrateTarget(3, SaveSlots.Read(here, 3).Save!),
                new MigrationSource("slot 1", null, default, Slot: 1), Array.Empty<ForeignPokemon>());
            Assert.Equal(MigrationBlock.NeedsNationalPokedex, engine.CarryOutMigration(request));
            Assert.Subset(SlotMoves.Held(SaveSlots.Read(here, 1).Save!), six.ToHashSet());

            engine.ContinueGame(1);
            Until(engine, () => engine.Drive.State == GameState.Overworld, "the continued game");
            var ids = engine.Drive.Boxes.All.Select(p => p.Id).ToHashSet();
            Assert.Subset(ids, six.ToHashSet());
        }
        finally
        {
            Dice.Seed(null);
            Ruleset.Use(RulesPreset.Platinum);
            SavePaths.Current = paths;
            try { Directory.Delete(folder, recursive: true); } catch (IOException) { }
        }
    }

    private static GameEngine Headless()
    {
        var engine = new GameEngine(new GameSettings { Muted = true });
        engine.InitializeHeadless();
        engine.PeopleStayPut = true;
        return engine;
    }

    // A frame of the game, its actions handed over as the keys would be
    private static void Run(GameEngine engine, ActionFrame frame)
    {
        InputManager.Feed(frame);
        engine.Update(Frame);
    }

    // Frames until the condition holds, pressing confirm every few if asked (a line read on, a question's first answer)
    private static void Until(GameEngine engine, Func<bool> done, string what, bool press = false, int most = 60 * 120)
    {
        for (int f = 0; f < most; f++)
        {
            if (done()) return;
            Run(engine, press && f % 8 == 0 ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
        }
        Assert.Fail($"Waited {most / 60} seconds of game time for {what}; the game is in {engine.Drive.State}.");
    }

    // The tall grass nearest a spot with grass on its east too, both open to walk on
    private static (int X, int Y) GrassPair(Map map, int x, int y)
    {
        for (int r = 1; r < 80; r++)
            for (int dy = -r; dy <= r; dy++)
                for (int dx = -r; dx <= r; dx++)
                {
                    if (Math.Max(Math.Abs(dx), Math.Abs(dy)) != r) continue;
                    int gx = x + dx, gy = y + dy;
                    if (map.IsTallGrass(gx, gy) && map.IsTallGrass(gx + 1, gy) && map.IsWalkable(gx, gy) && map.IsWalkable(gx + 1, gy))
                        return (gx, gy);
                }
        throw new InvalidOperationException("No tall grass near Twinleaf Town.");
    }
}
