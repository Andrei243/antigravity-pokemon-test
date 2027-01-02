using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;
using LiveInput = PokemonPlatinumEngine.Battle.Live.LiveInput;
using Written = PokemonPlatinumTests.Golden.BattleText;

namespace PokemonPlatinumTests;

/// <summary>
/// A battle in real time on the Vs. Recorder, and the tools through one (plan 49 · LB6): its file written, read, refused,
/// fought again and watched; what a battle of turns is written as, which nothing of it moves; the question and the list in
/// the Lumiose era; the playthrough bot, the key fuzzer and a recorded session through one. It shares the dice and the
/// input with the whole process, so it runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class LiveRecordTests
{
    private const float Frame = 1f / 60f;
    private static readonly DateTime Day = new(2026, 12, 27);

    private static Pokemon Made(string species, int level, int seed, params string[] moves)
    {
        var p = new Pokemon(PokemonDatabase.Get(species)!, level, new Random(seed));
        if (moves.Length == 0) return p;
        p.Moves.Clear();
        foreach (var move in moves) p.Moves.Add(new Move(MoveDatabase.Get(move)!));
        return p;
    }

    private static Trainer Lida(int level = 40)
    {
        var lida = new Trainer { Id = "live_record", Name = "Lida", TrainerClass = "Ace Trainer", PrizeMoney = 100 };
        lida.Party.Add(Made("Heliolisk", level, 20, "Thunderbolt", "Quick Attack", "Mud-Slap"));
        lida.Party.Add(Made("Pangoro", level, 21, "Bullet Punch", "Crunch", "Night Slash"));
        return lida;
    }

    private static BattleEngine Begun(uint seed, RunTerms? terms = null, LiveTerms? live = null)
    {
        var party = new Party();
        party.Add(Made("Meganium", 45, 31, "Petal Dance", "Magical Leaf", "Body Slam", "Synthesis"));
        party.Add(Made("Lucario", 45, 32, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance"));
        return new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = new BattleRandom(seed), PlayerName = "Lucas",
            Trainers = { Lida() }, Restrictions = terms, Live = live ?? new LiveTerms()
        });
    }

    private static BattleEngine Fought(uint seed, Func<LiveBattle, LiveInput>? hands = null, RunTerms? terms = null)
    {
        var b = Begun(seed, terms);
        b.LiveHands = hands ?? new LivePilot(7).Play;
        for (int f = 0; f < 60 * 300 && !b.IsBattleOver; f++)
        {
            b.Update(Frame);
            if (b.IsWaitingForConfirm || b.HUD.MenuState == BattleMenuState.LearnMove) b.ConfirmMessage();
        }
        Assert.True(b.IsBattleOver);
        return b;
    }

    /// <summary>A recording is played by the rules in force when it was fought, as a game's are; they are put back after.</summary>
    private static void UnderTheGamesRules(Action play)
    {
        Ruleset.Use(RulesPreset.Modern);
        try { play(); }
        finally { Ruleset.Use(RulesPreset.Platinum); }
    }

    // ---------------------------------------------------------------- the file

    [Fact]
    public void ItsFileIsTheBattleFoughtAgainAndWatchedAtBothPaces() => UnderTheGamesRules(() =>
    {
        foreach (uint seed in new uint[] { 3, 404 })
        {
            var b = Fought(seed);
            string text = b.RecordFile(Day)!.Serialize();
            var reading = BattleRecordFile.Read(text);
            Assert.Equal(ReplayRefusal.None, reading.Refused);
            var file = reading.File!;
            Assert.Equal(text, file.Serialize());
            Assert.Equal(BattleRecordFile.LiveFileVersion, file.FileVersion);
            Assert.Equal((b.Result, b.TurnsTaken, Day), (file.Result, file.Turns, file.Day!.Value));
            Assert.Empty(file.Answers);
            Assert.Equal(b.Clock!.Record.Ticks, file.Live!.Inputs);
            Assert.Equal(b.Clock.Tick / LiveTimes.TicksPerSecond, file.Live.Seconds);
            // Runs and not a row a tick: well under a quarter of the least a row could be
            Assert.True(file.Live.Ticks.Length < file.Live.Inputs.Count * 8, $"{file.Live.Ticks.Length} characters for {file.Live.Inputs.Count} ticks");

            var again = file.Replay();
            Assert.Equal(b.Result, again.Result);
            Assert.Equal(Written.Written(b.Core), Written.Written(again));

            int slow = 0;
            foreach (bool fast in new[] { false, true })
            {
                var watched = BattleEngine.ForReplay(BattleRecordFile.Read(text).File!);
                Assert.True(watched.Watching && watched.OnTheClock);
                int frames = 0;
                for (; frames < 60 * 600 && !watched.WatchOver; frames++) watched.Watch(Frame, fast, leave: false);
                Assert.True(watched.IsBattleOver);
                Assert.False(watched.WatchBroke || watched.WatchLeft);
                Assert.Equal(Written.Written(b.Core), Written.Written(watched.Core));
                if (!fast) slow = frames;
                else Assert.True(frames * 2 < slow, $"{frames} frames held against {slow}");
            }
        }
    });

    [Fact]
    public void MenuLeavesItAndTicksThatRunOutBreakItOff() => UnderTheGamesRules(() =>
    {
        string text = Fought(3).RecordFile(Day)!.Serialize();
        var watched = BattleEngine.ForReplay(BattleRecordFile.Read(text).File!);
        for (int f = 0; f < 300; f++) watched.Watch(Frame, false, leave: false);
        Assert.False(watched.WatchOver);
        watched.Watch(Frame, false, leave: true);
        Assert.True(watched.WatchLeft && watched.WatchOver && !watched.WatchBroke);

        var cut = BattleRecordFile.Read(text).File!;
        cut.Live = RecordedLive.Of(cut.Live!.Inputs.Take(40).ToList());
        var broken = BattleEngine.ForReplay(cut);
        for (int f = 0; f < 60 * 30 && !broken.WatchOver; f++) broken.Watch(Frame, false, leave: false);
        Assert.True(broken.WatchBroke);
        // One that ends otherwise than it is said to have was another battle
        var other = BattleRecordFile.Read(text).File!;
        other.Result = other.Result == BattleResult.PlayerVictory ? BattleResult.PlayerDefeat : BattleResult.PlayerVictory;
        var wrong = BattleEngine.ForReplay(other);
        for (int f = 0; f < 60 * 300 && !wrong.WatchOver; f++) wrong.Watch(Frame, true, leave: false);
        Assert.True(wrong.WatchBroke);
    });

    [Fact]
    public void TheTicksReadBackWhateverTheHandsDid()
    {
        var draw = new Random(5);
        var ticks = new List<LiveInput>();
        while (ticks.Count < 2000)
        {
            var held = new LiveInput { StickX = (sbyte)draw.Next(-100, 101), StickZ = (sbyte)draw.Next(-100, 101), Move = draw.Next(5), Dodge = draw.Next(4) == 0, Target = draw.Next(6) == 0, Gauge = draw.Next(6) == 0 };
            ticks.AddRange(Enumerable.Repeat(draw.Next(3) == 0 ? default : held, draw.Next(1, 60)));
            if (draw.Next(3) == 0) ticks[^1] = ticks[^1] with { Switch = draw.Next(1, 7) };
            if (draw.Next(3) == 0) ticks.Add(new LiveInput { Item = "Hyper Potion", ItemOn = draw.Next(7), Run = draw.Next(2) == 0, Calm = draw.Next(2) == 0 });
        }
        var was = CultureInfo.CurrentCulture;
        try
        {
            // (a computer whose numbers are written otherwise)
            CultureInfo.CurrentCulture = new CultureInfo("sv-SE");
            var kept = RecordedLive.Of(ticks);
            var back = GameDataFiles.Serialize(kept);
            var read = System.Text.Json.JsonSerializer.Deserialize<RecordedLive>(back, GameDataFiles.Json)!;
            Assert.Equal(ticks, read.Inputs);
            string numbers = RecordedLive.Numbers();
            CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            Assert.Equal(numbers, RecordedLive.Numbers());
        }
        finally { CultureInfo.CurrentCulture = was; }
        Assert.Contains(nameof(LiveNumbers.DamageShare) + "=" + LiveNumbers.DamageShare, RecordedLive.Numbers());
        Assert.Contains(nameof(Timed.Burn) + "=", RecordedLive.Numbers());
        Assert.Matches("^[0-9a-f]{16}$", RecordedLive.RulesNow);
    }

    [Fact]
    public void WhatIsNoRecordingOfThisGamesIsRefused()
    {
        string text = Fought(3).RecordFile(Day)!.Serialize();
        ReplayRefusal With(Action<BattleRecordFile> change)
        {
            var file = BattleRecordFile.Read(text).File!;
            change(file);
            return BattleRecordFile.Read(file.Serialize()).Refused;
        }
        Assert.Equal(ReplayRefusal.OtherDataVersion, With(f => f.Live!.Rules = "0123456789abcdef"));
        Assert.Equal(ReplayRefusal.OtherDataVersion, With(f => f.DataVersion = "0123456789abcdef"));
        Assert.Equal(ReplayRefusal.OtherFileVersion, With(f => f.FileVersion = BattleRecordFile.LiveFileVersion + 1));
        Assert.Equal(ReplayRefusal.OtherFileVersion, With(f => f.Live = null));
        Assert.Equal(ReplayRefusal.Damaged, With(f => f.FileVersion = BattleRecordFile.CurrentFileVersion));
        foreach (string bad in new[] { "5*0", "0,0:x", "0,0:7", "0,200", "-1*0,0", "9999999*0,0", "a*0,0", "0,0,0" })
            Assert.Equal(ReplayRefusal.Damaged, With(f => f.Live!.Ticks = bad));
        Assert.Equal(ReplayRefusal.Damaged, With(f => f.Live!.Hands = new() { new RecordedHands { Tick = 1_000_000, Run = true } }));
    }

    [Fact]
    public void ABattleOfTurnsIsWrittenAsItWas()
    {
        var party = new Party();
        party.Add(Made("Meganium", 45, 31, "Body Slam"));
        var battle = new BattleEngine(new BattleSetup { PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = new BattleRandom(9), Trainers = { Lida() } });
        var file = battle.RecordFile(Day)!;
        Assert.Equal(1, file.FileVersion);
        Assert.Null(file.Live);
        Assert.DoesNotContain("\"live\"", file.Serialize());
    }

    [Fact]
    public void WhatTheRulesRefusedIsNoPartOfTheRecord() => UnderTheGamesRules(() =>
    {
        // A run without items: whoever plays the file again has no run to refuse the X Attack by
        var pilot = new LivePilot(3);
        var b = Fought(6, c => c.Tick % 50 == 20 ? pilot.Play(c) with { Item = "X Attack" } : pilot.Play(c), new RunTerms(NoItems: true));
        Assert.DoesNotContain(b.Clock!.Record.Ticks, t => t.Item != null);
        Assert.Equal(Written.Written(b.Core), Written.Written(b.RecordFile(Day)!.Replay()));
    });

    [Fact]
    public void ABattleOfAToolsOwnTermsHasNoFile()
    {
        Assert.NotNull(Begun(1).RecordFile(Day));
        Assert.Null(Begun(1, live: new LiveTerms { Alone = true }).RecordFile(Day));
        Assert.Null(Begun(1, live: new LiveTerms(Mind: new LiveMind())).RecordFile(Day));
        Assert.Null(Begun(1, live: new LiveTerms(Times: new LiveTimes())).RecordFile(Day));
    }

    [Fact]
    public void AFilmIsCutFromBattlesOfTurnsAlone()
    {
        var file = Fought(3).RecordFile(Day)!;
        Assert.Empty(Highlights.Of(file));
        var desk = new FilmDeskScreen();
        desk.Open(new[] { new ReplayEntry("a", "a", file, ReplayRefusal.None) }, Array.Empty<string>(), Day);
        Assert.Empty(desk.Recordings);
        var film = new Film { Title = "A", Battle = file, Cuts = { new FilmCut { Turn = 1 } } };
        Assert.Equal(ReplayRefusal.Damaged, Film.Read(GameDataFiles.Serialize(film)).Refused);
    }

    // ---------------------------------------------------------------- in the era

    private static void InTheEra(Action<GameEngine> play) => Headless.Play(engine =>
    {
        SetDown(engine);
        play(engine);
    }, region: RegionDatabase.Lumiose);

    private static void SetDown(GameEngine engine)
    {
        var game = engine.Drive;
        game.TrainersLookOnArrival = false;
        game.Story.SetVar("VAR_ZA_STORY", 1);
        game.Story.Set("FLAG_ZA_STORY_BEGUN");
        game.Story.Set("FLAG_ZA_WILD_ZONE_1_OPEN");
        game.Place(MapDatabase.Get("LumioseZA"), 140, 131, Direction.Right);
        game.Party.Add(Made("Lucario", 60, 1, "Aura Sphere", "Metal Claw", "Quick Attack", "Close Combat"));
        game.Party.Add(Made("Garchomp", 60, 2, "Earthquake", "Dragon Claw", "Crunch", "Swords Dance"));
        game.State = GameState.Overworld;
    }

    private static void Until(GameEngine engine, Func<bool> so, string what, int seconds = 240)
    {
        for (int f = 0; f < seconds * 60; f++)
        {
            if (so()) return;
            InputManager.Feed(f % 10 == 0 && engine.Drive.State != GameState.Overworld ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(Frame);
        }
        Assert.Fail($"{what} never came: {engine.Drive.State}, {engine.Drive.Dialogue.CurrentLine}");
    }

    [Fact]
    public void TheVsRecorderAsksKeepsAndShowsOne() => InTheEra(engine =>
    {
        var game = engine.Drive;
        engine.Settings.RecordBattles = true;
        game.Bag.AddItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
        game.StartTrainerBattle(new NPC { Name = "Lida", NpcType = "ace_trainer_f", TrainerData = Lida(20) });
        Until(engine, () => game.State == GameState.Battle, "the battle");
        var battle = game.Battle!;
        battle.LiveHands = new LivePilot(3).Play;
        // It has a file, and still can't be suspended: no turn of it is there to be taken up again at
        Assert.False(game.CanSuspend);
        Until(engine, () => game.AskingToRecord && engine.Choice.IsOpen, "the question");
        InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
        engine.Update(Frame);
        Until(engine, () => game.LastRecorded != null, "the file");
        Until(engine, () => game.State == GameState.Overworld && !game.Dialogue.IsActive, "the field");
        var file = BattleRecordFile.ReadFile(game.LastRecorded!).File!;
        Assert.NotNull(file.Live!.Stage);
        Assert.Equal(Written.Written(battle.Core), Written.Written(file.Replay()));

        var held = (game.Money, game.Party.Members.Select(p => (p.CurrentHP, p.CurrentExp)).ToList());
        game.UseFieldItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
        Assert.Equal(GameState.ReplayList, game.State);
        game.ReplayList.Confirm();
        Until(engine, () => game.State == GameState.Battle && game.Battle is { Watching: true }, "the recording");
        var watched = game.Battle!;
        Until(engine, () => game.State == GameState.ReplayList, "the list again");
        Assert.False(game.ReplayBroke);
        Assert.Equal(battle.Result, watched.Result);
        Assert.Equal(held.Item1, game.Money);
        Assert.Equal(held.Item2, game.Party.Members.Select(p => (p.CurrentHP, p.CurrentExp)).ToList());
    });

    // ---------------------------------------------------------------- the bot, the fuzzer and a recorded session

    private static WildEncounterEntry Entry(string species, int level) => new() { SpeciesName = species, MinLevel = level, MaxLevel = level, Weight = 100 };

    private static void Play(Autoplayer bot, GameEngine engine, Func<bool> until, int seconds)
    {
        for (int f = 0; f < seconds * 60 && !until() && !bot.Stopped; f++) bot.Frame(Frame);
        Assert.True(until(), $"{engine.Drive.State}\n{bot.Report.ToMarkdown()}");
    }

    [Fact]
    public void TheBotFightsOneBacksOutOfAMenuLeftOpenAndCatches() => InTheEra(engine =>
    {
        var game = engine.Drive;
        var bot = new Autoplayer(engine, seed: 3);
        game.StartWildBattle(Entry("Bunnelby", 8));
        Until(engine, () => game.State == GameState.Battle && game.Battle!.LiveFighting, "the fight");
        Assert.True(game.Battle!.OpenLiveMenu(BattleMenuState.SelectBagPocket) && game.Battle.LiveMenuUp);
        Assert.True(bot.Settle(120));
        Assert.Equal((1, 1, 1), (bot.Report.Battles, bot.Report.BattlesInRealTime, bot.Report.BattlesWon));

        game.Party.HealAll();
        game.Bag.AddItem(ItemDatabase.Get("Ultra Ball")!, 50);
        bot.CatchSpecies.Add("Bunnelby");
        int had = game.Party.Count;
        game.StartWildBattle(Entry("Bunnelby", 8));
        Play(bot, engine, () => game.State == GameState.Battle, 20);
        var caught = game.Battle!;
        Assert.True(bot.Settle(300));
        Assert.Equal(BattleResult.EnemyCaught, caught.Result);
        Assert.Equal(had + 1, game.Party.Count);
        // A ball a throw, none lost on the way
        Assert.Equal(50 - caught.Clock!.Record.Ticks.Count(t => t.Item != null), game.Bag.GetQuantity(ItemDatabase.Get("Ultra Ball")!));
        Assert.True(bot.Report.Clean, bot.Report.ToMarkdown());
        Assert.Contains("in real time", bot.Report.ToMarkdown());
        bot.Release();
    });

    [Fact]
    public void TheKeyFuzzerMashesItsWayThroughSome() => InTheEra(engine =>
    {
        var game = engine.Drive;
        var pressed = new HashSet<string>();
        // (four of them, and a few more where those four never found one of the three: which keys a seed mashes moves with any key the game is given)
        for (int seed = 1; seed <= 4 || pressed.Count < 3 && seed <= 12; seed++)
        {
            foreach (var p in game.Party.Members) p.HealFull();
            var fuzzer = new Autoplayer(engine, seed, keys: true);
            game.StartWildBattle(Entry(new[] { "Bunnelby", "Fletchling", "Pansear", "Pidgey" }[(seed - 1) % 4], 20));
            Until(engine, () => game.State == GameState.Battle, "the battle");
            var battle = game.Battle!;
            for (int f = 0; f < 60 * 60 && !fuzzer.Stopped && game.Battle == battle && !battle.IsBattleOver; f++) fuzzer.Frame(Frame);
            Assert.True(fuzzer.Report.Clean, $"seed {seed}\n{fuzzer.Report.ToMarkdown()}");
            foreach (var t in battle.Clock!.Record.Ticks)
            {
                if (t.Move > 0) pressed.Add("move");
                if (t.Dodge) pressed.Add("dodge");
                if (t.StickX != 0 || t.StickZ != 0) pressed.Add("stick");
            }
            // Whatever it mashed plays again, as far as it got
            Assert.Equal(Written.Written(battle.Core), Written.Written(battle.RecordFile(Day)!.Replay()));
            Assert.True(fuzzer.Settle(300), $"seed {seed}: the field never came back");
            fuzzer.Release();
        }
        Assert.Equal(3, pressed.Count);
    });

    [Fact]
    public void WhereEveryoneStandsIsInTheHashAndNothingOfItInABattleOfTurns() => InTheEra(engine =>
    {
        var game = engine.Drive;
        game.StartWildBattle(Entry("Bunnelby", 8));
        Until(engine, () => game.State == GameState.Battle && game.Battle!.LiveFighting, "the fight");
        game.Battle!.LiveHands = _ => default;
        var before = StateHash.Of(game.Flow);
        game.Battle.Clock!.Trainer.At = new LivePoint(game.Battle.Clock.Trainer.At.X + 1, game.Battle.Clock.Trainer.At.Z);
        Assert.Equal(new[] { "battle" }, StateHash.Parted(before, StateHash.Of(game.Flow)));
    });
}
