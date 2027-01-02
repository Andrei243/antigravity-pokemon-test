using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

namespace PokemonPlatinumTests;

/// <summary>
/// Battles in real time in the game (plan 49 · LB5): where the region's file and the options' BATTLES row start one, what
/// stays in turns all the same, and what of the Lumiose era goes by it. It shares the dice and the databases with the
/// whole process, so it runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class LiveEraTests
{
    private const float Frame = 1f / 60f;

    // ---------------------------------------------------------------- whose word it is

    [Fact]
    public void OnlyTheLumioseEraFightsInRealTime()
    {
        foreach (var region in RegionDatabase.All)
            Assert.Equal(region.Id == RegionDatabase.Lumiose ? RegionBattles.Live : RegionBattles.Turns, region.Battle);
    }

    [Fact]
    public void TheRowFollowsTheRegionUnlessChosen()
    {
        var rows = Enum.GetValues<OptionRow>();
        // (the little map's row stands between it and HELP)
        Assert.Equal(OptionRow.Battles, rows[Array.IndexOf(rows, OptionRow.Help) - 2]);
        Assert.Equal(OptionCategory.Battle, OptionsScreen.CategoryOf(OptionRow.Battles));
        var s = new GameSettings();
        Assert.Equal(BattlesChoice.AsTheRegion, s.Battles);
        string asIs = OptionsScreen.Describe(s, OptionRow.Battles).Value;
        OptionsScreen.Change(s, OptionRow.Battles, 1);
        Assert.Equal(BattlesChoice.TurnBased, s.Battles);
        Assert.NotEqual(asIs, OptionsScreen.Describe(s, OptionRow.Battles).Value);
        OptionsScreen.Change(s, OptionRow.Battles, 1);
        Assert.Equal(BattlesChoice.AsTheRegion, s.Battles);
        foreach (string tag in new[] { "en", "ro" })
            foreach (var choice in Enum.GetValues<BattlesChoice>())
                Assert.Contains($"options.battles.help.{choice}", Text.KeysOf(tag));
    }

    [Fact]
    public void WhatTheClockHasNoRulesForIsKeptInTurns()
    {
        static BattleSetup Of(BattleFormat format = BattleFormat.Single, BattleKind kind = BattleKind.Normal, bool frontier = false, bool hidden = false, int wary = 0,
            Trainer? partner = null, BattleConditions? conditions = null, bool first = false, int wild = 1)
        {
            var party = new Party();
            party.Add(new Pokemon(PokemonDatabase.Get("Lucario")!, 40));
            return new BattleSetup
            {
                PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), WildPokemon = Enumerable.Range(0, wild).Select(_ => new Pokemon(PokemonDatabase.Get("Pangoro")!, 40)).ToList(),
                Format = format, Kind = kind, Frontier = frontier, HideLevel = hidden, WatchTurns = wary, Partner = partner, Conditions = conditions, FirstBattle = first
            };
        }
        Assert.False(Of().KeptInTurns(Ruleset.Modern));
        Assert.False(Of(kind: BattleKind.Rogue).KeptInTurns(Ruleset.Modern));
        Assert.True(Of().KeptInTurns(Ruleset.Platinum));
        Assert.True(Of(partner: new Trainer()).KeptInTurns(Ruleset.Modern));
        Assert.True(Of(frontier: true).KeptInTurns(Ruleset.Modern));
        // The Noble's stunned battle, and with it the Absol's of the field fight, is a staged one
        Assert.True(Of(hidden: true).KeptInTurns(Ruleset.Modern));
        Assert.True(Of(wary: 3).KeptInTurns(Ruleset.Modern));
        Assert.True(Of(first: true).KeptInTurns(Ruleset.Modern));
        Assert.True(Of(wild: 2).KeptInTurns(Ruleset.Modern));
        Assert.True(Of(conditions: new BattleConditions { InTheAir = true }).KeptInTurns(Ruleset.Modern));
        foreach (var format in Enum.GetValues<BattleFormat>().Where(f => f != BattleFormat.Single)) Assert.True(Of(format: format).KeptInTurns(Ruleset.Modern));
        foreach (var kind in Enum.GetValues<BattleKind>().Where(k => k is not (BattleKind.Normal or BattleKind.Rogue))) Assert.True(Of(kind: kind).KeptInTurns(Ruleset.Modern));
    }

    [Fact]
    public void WhatABattleInRealTimeReadsIsOnTheControlsPageAndItsSoundsInTheJukebox()
    {
        foreach (var action in Enum.GetValues<GameAction>().Where(a => a >= GameAction.LiveTarget))
        {
            Assert.Contains(action, ControlsScreen.Actions);
            foreach (string tag in new[] { "en", "ro" }) Assert.Contains($"controls.action.{action}", Text.KeysOf(tag));
        }
        foreach (string sound in new[] { "live_dodge", "live_ready", "live_trainer_hit" }) Assert.Contains(JukeboxScreen.Sounds(), e => e.Id == sound);
        // An action is a bit of a frame, which has 32
        Assert.True(Enum.GetValues<GameAction>().Length <= 32);
    }

    // ---------------------------------------------------------------- the Royale's card

    [Fact]
    public void TheQuickCardAsksForTwentySecondsOfTheClock()
    {
        var nothing = Array.Empty<BattleEvent>();
        Assert.True(Royale.Score(nothing, 20 * LiveTimes.TicksPerSecond, RoyaleCard.WithinThreeTurns, realTime: true));
        Assert.False(Royale.Score(nothing, 20 * LiveTimes.TicksPerSecond + 1, RoyaleCard.WithinThreeTurns, realTime: true));
        Assert.True(Royale.Score(nothing, 2, RoyaleCard.WithinThreeTurns));
        Assert.False(Royale.Score(nothing, 3, RoyaleCard.WithinThreeTurns));
    }

    // ---------------------------------------------------------------- the rogue's script

    private static HeadlessScriptHost PlayTheAbsol(bool realTime)
    {
        var maps = MapDatabase.Fresh();
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Chikorita")!, 30));
        var map = maps("LumioseZA");
        var host = new HeadlessScriptHost(new StoryState(), party, new Inventory()) { Map = map, Region = RegionDatabase.Lumiose, RealTimeBattles = realTime };
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(ScriptLibrary.Default.Find("RogueAbsol", "za_wild_zone_1")!, map.Everyone.First(n => n.Script == "RogueAbsol"));
        runner.RunToEnd();
        return host;
    }

    [Fact]
    public void TheAbsolsFieldFightIsForBattlesInTurnsAlone()
    {
        var turns = PlayTheAbsol(false);
        Assert.Equal(new[] { "Absol" }, turns.NobleFights);
        Assert.False(turns.Story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED"));

        var live = PlayTheAbsol(true);
        Assert.Empty(live.NobleFights);
        Assert.Contains(live.Log, l => l.StartsWith("roguebattle Absol") && l.Contains("holding Absolite"));
        Assert.True(live.Story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED"));
        Assert.True(live.Story.Has("FLAG_ZA_WILD_ZONE_2_OPEN"));
        Assert.Equal(1, live.Bag.GetQuantity(ItemDatabase.Get("Absolite")!));
        Assert.DoesNotContain(live.Transcript, l => l.Text.Contains("balms") || l.Text.Contains("staggers"));
    }

    // ---------------------------------------------------------------- in the game

    private static Pokemon Strong(string species, int level, params string[] moves)
    {
        var p = new Pokemon(PokemonDatabase.Get(species)!, level);
        p.Moves.Clear();
        foreach (var move in moves) p.Moves.Add(new Move(MoveDatabase.Get(move)!));
        return p;
    }

    /// <summary>Frames until something is so, whatever is said read on and answered yes, a battle in real time played by the pilot.</summary>
    private static void Until(GameEngine engine, Func<bool> so, string what, int seconds = 240)
    {
        var game = engine.Drive;
        for (int f = 0; f < seconds * 60; f++)
        {
            if (so()) return;
            if (game.State == GameState.Battle && game.Battle is { OnTheClock: true } live) live.LiveHands ??= new LivePilot(3).Play;
            InputManager.Feed(f % 10 == 0 && game.State != GameState.Overworld ? ActionFrame.Press(GameAction.Confirm) : ActionFrame.None);
            engine.Update(Frame);
        }
        Assert.Fail($"{what} never came: {game.State}, {game.Dialogue.CurrentLine}");
    }

    private static void InTheEra(Action<GameEngine> play) => Headless.Play(engine =>
    {
        var game = engine.Drive;
        game.TrainersLookOnArrival = false;
        game.Story.SetVar("VAR_ZA_STORY", 1);
        game.Story.Set("FLAG_ZA_STORY_BEGUN");
        game.Story.Set("FLAG_ZA_WILD_ZONE_1_OPEN");
        game.Place(MapDatabase.Get("LumioseZA"), 140, 131, Direction.Right);
        game.Party.Add(Strong("Lucario", 70, "Aura Sphere", "Metal Claw", "Quick Attack", "Close Combat"));
        game.Party.Add(Strong("Garchomp", 70, "Earthquake", "Dragon Claw", "Crunch", "Swords Dance"));
        play(engine);
    }, region: RegionDatabase.Lumiose);

    private static WildEncounterEntry Entry(string species, int level) => new() { SpeciesName = species, MinLevel = level, MaxLevel = level, Weight = 100 };

    [Fact]
    public void AWildPokemonOfTheEraIsFoughtInRealTimeAndTheFieldGoesOnAfterIt() => InTheEra(engine =>
    {
        var game = engine.Drive;
        Assert.Equal(RegionBattles.Live, engine.BattlesHere);
        game.StartWildBattle(Entry("Bunnelby", 8));
        Until(engine, () => game.State == GameState.Battle, "the battle");
        var battle = game.Battle!;
        Assert.True(battle.OnTheClock);
        // What it knows by level is mastered as the battle is made (a Lucario's Metal Claw, learned young)
        Assert.Contains(game.Party.Members.SelectMany(p => p.Moves), m => m.Mastered);
        Until(engine, () => game.State == GameState.Overworld, "the field");
        Assert.Equal(BattleResult.PlayerVictory, battle.Result);
        // (a wild one is never offered to the Vs. Recorder, but its file plays again like any other)
        Assert.Equal(battle.Result, battle.RecordFile(new DateTime(2026, 12, 27))!.Replay().Result);
        Assert.Equal(battle.Clock!.Tick / LiveTimes.ATurn, battle.TurnsTaken);
    });

    [Fact]
    public void WithTheRowOnTurnsTheSameBattleIsToday() => InTheEra(engine =>
    {
        var game = engine.Drive;
        engine.Settings.Battles = BattlesChoice.TurnBased;
        Assert.Equal(RegionBattles.Turns, engine.BattlesHere);
        game.StartWildBattle(Entry("Bunnelby", 8));
        Until(engine, () => game.State == GameState.Battle, "the battle");
        Assert.False(game.Battle!.OnTheClock);
        Assert.Null(game.Battle.Clock);
        Assert.DoesNotContain(game.Party.Members.SelectMany(p => p.Moves), m => m.Mastered);
        Assert.Equal(game.Battle.Core.Turn, game.Battle.TurnsTaken);
    });

    [Fact]
    public void AWildPokemonCaughtInRealTimeIsThePlayers() => InTheEra(engine =>
    {
        var game = engine.Drive;
        game.Bag.AddItem(ItemDatabase.Get("Master Ball")!, 1);
        game.StartWildBattle(Entry("Bunnelby", 8));
        Until(engine, () => game.State == GameState.Battle && game.Battle!.LiveFighting, "the fight");
        var battle = game.Battle!;
        battle.LiveHands = _ => default;
        battle.UseBagItem("Master Ball");
        Until(engine, () => game.State == GameState.Overworld, "the field");
        Assert.Equal(BattleResult.EnemyCaught, battle.Result);
        Assert.Contains(game.Party.Members, p => p.Species.Name == "Bunnelby");
        Assert.Equal(0, game.Bag.GetQuantity(ItemDatabase.Get("Master Ball")!));
    });

    [Fact]
    public void TheRogueAbsolIsFoughtFromTheFirstBlowAndGivesItsStone() => InTheEra(engine =>
    {
        var game = engine.Drive;
        var city = MapDatabase.Get("LumioseZA");
        var absol = city.Everyone.First(n => n.Script == "RogueAbsol");
        game.Place(city, absol.GridX - 1, absol.GridY, Direction.Right);
        game.Interact();
        Until(engine, () => game.State == GameState.Battle, "the rogue");
        Assert.True(game.Battle!.OnTheClock);
        Assert.True(game.Battle.Core.IsRogue);
        Assert.Equal("Absol-Mega", game.Battle.Core.At(LiveBattle.Foe).Pokemon!.Form);
        Assert.Null(game.Noble);
        Until(engine, () => game.State == GameState.Overworld && !engine.ScriptRunning, "the zone after it");
        Assert.True(game.Story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED"));
        Assert.Equal(1, game.Bag.GetQuantity(ItemDatabase.Get("Absolite")!));
    });

    [Fact]
    public void EveryOtherRegionsBattlesAreInTurnsWhateverTheRow() => Headless.Play(engine =>
    {
        Headless.PastTheOpening(engine);
        var game = engine.Drive;
        game.StartWildBattle(Entry("Bidoof", 3));
        Until(engine, () => game.State == GameState.Battle, "the battle");
        Assert.Null(game.Battle!.Clock);
    });
}
