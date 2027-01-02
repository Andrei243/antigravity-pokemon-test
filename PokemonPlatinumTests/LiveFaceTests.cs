using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.UI;
using Xunit;
using LiveInput = PokemonPlatinumEngine.Battle.Live.LiveInput;

namespace PokemonPlatinumTests;

/// <summary>A battle in real time on screen (plan 49 · LB4): the game's own battle face over the driver, with nothing drawn.</summary>
[Collection("Shared clocks and dice")]
public class LiveFaceTests
{
    private const float Frame = 1f / 60f;

    private static Pokemon Made(string species, int level, int seed, params string[] moves)
    {
        var p = new Pokemon(PokemonDatabase.Get(species)!, level, new Random(seed));
        if (moves.Length == 0) return p;
        p.Moves.Clear();
        foreach (var move in moves) p.Moves.Add(new Move(MoveDatabase.Get(move)!));
        return p;
    }

    private static BattleSetup Setup(uint seed, IEnumerable<Pokemon> team, Pokemon? wild, Trainer? trainer, bool alone)
    {
        var party = new Party();
        foreach (var p in team) party.Add(p);
        return new BattleSetup
        {
            PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = new BattleRandom(seed),
            WildPokemon = wild == null ? new() : new() { wild }, Trainers = trainer == null ? new() : new() { trainer }, Live = new LiveTerms { Alone = alone }
        };
    }

    private static BattleEngine Wild(uint seed, bool alone = false, params string[] moves) => new(Setup(seed,
        new[] { Made("Lucario", 40, 1, moves.Length > 0 ? moves : new[] { "Aura Sphere", "Metal Claw", "Quick Attack", "Swords Dance" }) },
        Made("Pangoro", 40, 2, "Crunch", "Circle Throw", "Bullet Punch", "Bulk Up"), null, alone));

    private static BattleEngine Trainers(uint seed)
    {
        var foe = new Trainer { Id = "test_foe", Name = "Lida", TrainerClass = "Ace Trainer" };
        foreach (var (name, i) in new[] { "Heliolisk", "Pangoro", "Gyarados" }.Select((n, i) => (n, i))) foe.Party.Add(Made(name, 40, 20 + i));
        return new BattleEngine(Setup(seed, new[] { Made("Meganium", 40, 31), Made("Lucario", 40, 32), Made("Talonflame", 40, 33) }, null, foe, false));
    }

    private static void Run(BattleEngine b, float seconds, float frame = Frame, Action? each = null)
    {
        for (float t = 0f; t < seconds && !b.IsBattleOver; t += frame)
        {
            b.Update(frame);
            each?.Invoke();
        }
    }

    [Fact]
    public void OnePlaceInTheGameStartsOneAndABattleOfTurnsHasNoClock()
    {
        var b = new BattleEngine(new BattleSetup { PlayerParty = TeamOf("Lucario"), Inventory = new Inventory(), Pokedex = new Pokedex(), WildPokemon = new() { Made("Pangoro", 40, 2) }, Random = new BattleRandom(1) });
        Assert.Null(b.Live);
        Assert.Null(b.Clock);
        Assert.False(b.OnTheClock);
        Assert.Null(b.LiveStickYaw);
        // One file of the engine hands the terms over (GameEngine.MakeTheBattle, plan 49 · LB5), so that one rule decides
        string engine = System.IO.Path.Combine(Repository.Root, "PokemonPlatinumEngine");
        // (GameEngine.Retry.cs, where MakeTheBattle is; a recording watched has the clock its file says, and the face asks whether
        // the terms it was handed are the game's own)
        Assert.Equal(new[] { "BattleEngine.Live.cs", "BattleEngine.Watching.cs", "GameEngine.Retry.cs" },
            System.IO.Directory.EnumerateFiles(engine, "*.cs", System.IO.SearchOption.AllDirectories)
                .Where(f => !f.Contains($"{System.IO.Path.DirectorySeparatorChar}obj{System.IO.Path.DirectorySeparatorChar}") && System.IO.Path.GetFileName(f) != "BattleSetup.cs")
                .Where(f => System.IO.File.ReadAllText(f).Contains("new LiveTerms")).Select(System.IO.Path.GetFileName).OrderBy(f => f, StringComparer.Ordinal));
    }

    private static Party TeamOf(string species)
    {
        var party = new Party();
        party.Add(Made(species, 40, 1));
        return party;
    }

    [Fact]
    public void ABattlePlayedByThePilotGoesFromItsOpeningToItsEndWithNothingPressed()
    {
        for (uint seed = 1; seed <= 6; seed++)
            foreach (var b in new[] { Wild(seed), Trainers(seed) })
            {
                var hands = new LivePilot(seed + 50);
                b.LiveHands = hands.Play;
                Assert.True(b.OnTheClock);
                Assert.False(b.LiveFighting);
                Run(b, BattleEngine.LiveOpening * 0.9f);
                Assert.Equal(0, b.Clock!.Tick);
                Run(b, 240f, each: () =>
                {
                    Assert.False(b.IsWaitingForConfirm);
                    Assert.InRange(b.Live!.Feed.Count, 0, LiveView.FeedLines);
                });
                Assert.True(b.IsBattleOver, $"seed {seed}");
                Assert.NotEqual(BattleResult.None, b.Result);
                // The screen's Pokémon are the rules' again
                for (int i = 0; i < b.PlayerParty.Count; i++) Assert.Equal(b.Core.PlayerParty.Members[i].CurrentHP, b.PlayerParty.Members[i].CurrentHP);
            }
    }

    [Fact]
    public void WhatIsShownChangesNothingOfTheBattle()
    {
        // The same hands through the face at two frame rates and through the driver alone: one log's lines, one record
        List<string> Lines(IEnumerable<BattleEvent> log) => log.OfType<Said>().Select(s => s.Text).ToList();
        var logs = new List<List<string>>();
        LiveRecord? record = null;
        foreach (float frame in new[] { 1f / 60f, 1f / 144f, 1f / 23f })
        {
            var b = Trainers(77);
            var hands = new LivePilot(9);
            b.LiveHands = hands.Play;
            Run(b, 240f, frame);
            Assert.True(b.IsBattleOver);
            logs.Add(Lines(b.Core.Log));
            if (record != null) Assert.Equal(record.Ticks, b.Clock!.Record.Ticks);
            record = b.Clock!.Record;
        }
        Assert.Equal(logs[0], logs[1]);
        Assert.Equal(logs[0], logs[2]);
        var again = Trainers(77);
        int tick = 0;
        again.LiveHands = _ => record!.Ticks[tick++];
        Run(again, 240f);
        Assert.Equal(logs[0], Lines(again.Core.Log));
    }

    [Fact]
    public void AMovesEffectLandsWithTheMove()
    {
        // A told move of each pace: its effect is at its impact in the frame its tick lands, and is heard once
        foreach (var name in new[] { "Aura Sphere", "Quick Attack", "Metal Claw" })
        {
            var b = Wild(3, alone: true, name);
            b.LiveHands = c => c.Tick == 0 ? new LiveInput { Move = 1 } : default;
            var heard = AudioManager.Listen();
            float landed = -1f;
            try
            {
                Run(b, 8f, each: () =>
                {
                    if (landed < 0f && b.EnemyPokemon.CurrentHP < b.EnemyPokemon.MaxHP)
                        landed = Assert.Single(b.Anim.Cues, c => c.Kind == CueKind.Move).Age;
                });
            }
            finally { AudioManager.StopListening(); }
            Assert.InRange(landed, BattleAnimator.ImpactTime - 0.05f, BattleAnimator.ImpactTime + 0.05f);
            Assert.Single(heard, s => s == SoundBank.MoveSound(name, MoveDatabase.Get(name)!.Type));
        }
    }

    [Fact]
    public void AWindUpThatComesToNothingTakesItsEffectWithIt()
    {
        // Called back just as its effect sets off
        var party = new[] { Made("Lucario", 40, 1, "Aura Sphere"), Made("Meganium", 40, 3) };
        var b = new BattleEngine(Setup(5, party, Made("Pangoro", 40, 2, "Splash"), null, alone: true));
        b.LiveHands = c => c.Tick == 0 ? new LiveInput { Move = 1 } : c.MyBody.Act is { } act && act.LandsAt - c.Tick == 4 ? new LiveInput { Switch = 2 } : default;
        bool began = false, dropped = false;
        Run(b, 8f, each: () =>
        {
            bool playing = b.Anim.Cues.Any(c => c.Kind == CueKind.Move);
            began |= playing;
            dropped |= began && !playing && b.Clock!.MyBody.Calling >= 0;
        });
        Assert.True(began);
        Assert.True(dropped);
        Assert.Equal("Meganium", b.PlayerPokemon.Species.Name);
        Assert.Equal(b.EnemyPokemon.MaxHP, b.EnemyPokemon.CurrentHP);
    }

    // ---------------------------------------------------------------- the trainer's hands

    private static BattleEngine WithABag(BattleRandom? rolls = null, bool trainer = false, params string[] items)
    {
        var bag = new Inventory();
        foreach (var item in items) bag.AddItem(ItemDatabase.Get(item)!, 2);
        var party = new Party();
        foreach (var p in new[] { Made("Lucario", 40, 1, "Aura Sphere", "Metal Claw"), Made("Meganium", 40, 3, "Body Slam") }) party.Add(p);
        var foe = Made("Pikachu", 20, 2, "Splash");
        var lida = new Trainer { Id = "test_foe", Name = "Lida", TrainerClass = "Ace Trainer" };
        lida.Party.Add(foe);
        var b = new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = bag, Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = rolls ?? new BattleRandom(5), Place = "Wild Zone 1",
            WildPokemon = trainer ? new() : new() { foe }, Trainers = trainer ? new() { lida } : new(), Live = new LiveTerms { Alone = true }
        });
        b.LiveHands = _ => default;
        Run(b, BattleEngine.LiveOpening + 0.1f);
        return b;
    }

    [Fact]
    public void AMenuStopsTheClockAndWhatItChoosesIsTheNextTicks()
    {
        var b = WithABag(items: "Super Potion");
        Assert.True(b.OpenLiveMenu(BattleMenuState.Main));
        int tick = b.Clock!.Tick;
        Run(b, 1f);
        Assert.Equal(tick, b.Clock.Tick);
        Assert.Null(b.LiveStickYaw);
        b.SelectMainMenuOption(2);
        Assert.Equal(BattleMenuState.SwitchPokemon, b.HUD.MenuState);
        // The one that is out can't be called for: said, and the team stays open
        b.SelectSwitch(0);
        Assert.NotNull(b.Live!.Refused);
        Assert.True(b.LiveMenuUp);
        b.SelectSwitch(1);
        Assert.False(b.LiveMenuUp);
        Run(b, LiveTimes.Recall / 30f + 0.2f);
        Assert.Equal("Meganium", b.PlayerPokemon.Species.Name);
        // And not straight back
        Assert.True(b.OpenLiveMenu(BattleMenuState.SwitchPokemon));
        b.SelectSwitch(0);
        Assert.True(b.LiveMenuUp);
    }

    [Fact]
    public void SomethingFromTheBagIsUsedOnceAndTheHandsAreFullAWhile()
    {
        var b = WithABag(items: new[] { "Super Potion", "Ether" });
        foreach (var p in new[] { b.PlayerPokemon, b.Core.At(LiveBattle.Mine).Pokemon! }) p.CurrentHP = 10;
        Assert.True(b.OpenLiveMenu(BattleMenuState.SelectBagPocket));
        // No PP is spent here, and none given back
        b.UseBagItem("Super Potion", 0);
        Assert.False(b.LiveMenuUp);
        Run(b, 0.1f);
        Assert.True(b.PlayerPokemon.CurrentHP > 10);
        Assert.Equal(1, b.PlayerInventory.GetQuantity(ItemDatabase.Get("Super Potion")!));
        Assert.False(b.OpenLiveMenu(BattleMenuState.SelectBagPocket));
        Assert.Equal(1, b.Clock!.Record.Ticks.Count(t => t.Item != null));
        Run(b, LiveTimes.HandsFull / 30f + 0.1f);
        Assert.True(b.OpenLiveMenu(BattleMenuState.SelectBagPocket));
        b.SelectBagPocket(0);
        b.SelectBagItem(b.BagListed.ToList().FindIndex(i => i.Data.Name == "Ether"));
        Assert.True(b.LiveMenuUp);
        Assert.NotNull(b.Live!.Refused);
        Assert.Equal(2, b.PlayerInventory.GetQuantity(ItemDatabase.Get("Ether")!));
    }

    [Fact]
    public void RunningIsOnThePanelAndNotFromATrainer()
    {
        var b = WithABag();
        b.OpenLiveMenu(BattleMenuState.Main);
        b.SelectMainMenuOption(3);
        Run(b, 0.1f);
        Assert.True(b.Clock!.IsOver || b.Clock.HandsFreeAt > b.Clock.Tick);
        b = WithABag(trainer: true);
        b.OpenLiveMenu(BattleMenuState.Main);
        b.SelectMainMenuOption(3);
        Assert.True(b.LiveMenuUp);
        Assert.NotNull(b.Live!.Refused);
    }

    [Fact]
    public void ABallThrownIsWatchedToItsRestBeforeAnybodyHearsWhatCameOfIt()
    {
        foreach (bool holds in new[] { false, true })
        {
            var b = WithABag(new BattleRandom(5).Force(RollKind.CatchShake, holds ? 0 : 65535), items: "Ultra Ball");
            b.OpenLiveMenu(BattleMenuState.SelectBagPocket);
            b.UseBagItem("Ultra Ball");
            Run(b, 0.05f);
            Assert.NotNull(b.Anim.Ball);
            int tick = b.Clock!.Tick;
            // The rules know already; the screen doesn't, and the clock stands
            Run(b, BattleAnimator.BallSettleTime(b.Anim.Ball!.Shakes) - 0.2f);
            Assert.Equal(tick, b.Clock.Tick);
            Assert.Equal(BattleResult.None, b.Result);
            Assert.Equal(holds, b.Clock.IsOver);
            Run(b, 2f);
            Assert.Equal(holds ? BattleResult.EnemyCaught : BattleResult.None, b.Result);
            // (and it keeps where it was met and at what level, which the rules' own copy had taken back: found 2027-01-02)
            if (holds) Assert.Equal(("Wild Zone 1", 20), (b.Caught!.MetLocation, b.Caught.MetLevel));
            if (!holds) Assert.True(b.Clock.Tick > tick);
            Run(b, BattleEngine.LiveClosing + 1f);
            Assert.Equal(holds, b.IsBattleOver);
        }
    }

    [Fact]
    public void WhoeverWentUpIsSeenComingDownOnItsMarkAsItsMoveLands()
    {
        foreach (var name in new[] { "Fly", "Dig", "Phantom Force" })
        {
            var b = Wild(3, alone: true, name);
            b.LiveHands = c => c.Tick == 0 ? new LiveInput { Move = 1 } : default;
            LiveAct? act = null;
            bool gone = false;
            Run(b, 9f, each: () =>
            {
                act ??= b.Clock!.MyBody.Act;
                if (act == null || b.Clock!.Tick > act.LandsAt) return;
                gone |= b.Anim[BattleSide.Player, 0].Away;
                if (b.Clock.Tick != act.LandsAt - 1) return;
                Assert.False(b.Anim[BattleSide.Player, 0].Away, name);
                Assert.True(Vector3.Distance(b.Live!.At(LiveWho.Mine), LiveView.Metres(act.Spot)) < 1.2f, name);
            });
            Assert.True(gone, name);
        }
    }

    [Fact]
    public void ALandingOnBareGroundIsAPuffAndNobodysHit()
    {
        var b = Wild(3, alone: true, "Aura Sphere", "Thunder Punch");
        // Let go of the foe and turned away, the move lands where nobody is
        b.LiveHands = c => c.Tick == 0 ? new LiveInput { Target = true, StickX = 100 } : c.Tick < 40 ? new LiveInput { StickX = 100 } : c.Tick == 41 ? new LiveInput { Move = 2 } : default;
        bool puff = false;
        Run(b, 9f, each: () => puff |= b.Anim.Cues.Any(c => c.Kind == CueKind.Move && c.Blocked));
        Assert.True(puff);
        Assert.Equal(b.EnemyPokemon.MaxHP, b.EnemyPokemon.CurrentHP);
    }

    [Fact]
    public void ALevelPressesNothingAndAMoveThatDoesntFitIsAskedAboutAtTheEnd()
    {
        // A Lucario one level short of a move of its own, with four already, against a foe worth the level
        var species = PokemonDatabase.Get("Lucario")!;
        int level = species.Learnset.Where(l => l.Level > 40).Min(l => l.Level) - 1;
        var mine = Made("Lucario", level, 1, "Aura Sphere", "Metal Claw", "Quick Attack", "Swords Dance");
        mine.GainExp(Pokemon.GetExpForLevel(level + 1, species.GrowthRate) - mine.CurrentExp - 1, out _, out _, 100);
        Assert.Equal(level, mine.Level);
        var b = new BattleEngine(Setup(4, new[] { mine }, Made("Pangoro", 30, 2, "Splash"), null, alone: true));
        b.LiveHands = c => c.MyBody.Act == null ? new LiveInput { Move = 1 + c.Tick / 30 % 3 } : default;
        for (int i = 0; i < 60 * 60 && b.OnTheClock; i++)
        {
            b.Update(Frame);
            Assert.Null(b.LevelUp);
        }
        Assert.Contains(b.PlayerPokemon, b.LeveledUp);
        Assert.False(b.IsBattleOver);
        for (int i = 0; i < 20 && !b.IsBattleOver; i++) b.ConfirmMessage();
        Assert.True(b.IsBattleOver);
        Assert.Equal(4, b.PlayerPokemon.Moves.Count);
    }

    // ---------------------------------------------------------------- the view

    [Fact]
    public void AShapeIsDrawnWhereItHits()
    {
        // Points just inside a shape's drawn edge are in it for a body of nothing, and points just outside aren't
        foreach (var name in new[] { "Metal Claw", "Aura Sphere", "Rock Slide", "Earthquake" })
        {
            var b = Wild(3, alone: true, name);
            b.LiveHands = c => c.Tick == 0 ? new LiveInput { Move = 1 } : default;
            LiveAct? act = null;
            Run(b, 8f, each: () => act ??= b.Clock!.MyBody.Act);
            Assert.NotNull(act);
            static LivePoint Cm(Vector3 p) => new((int)MathF.Round(p.X * 100f), (int)MathF.Round(p.Z * 100f));
            bool band = act!.Shape.Shape is LiveShape.Strike or LiveShape.Line;
            for (float across = 0.05f; across < 1f; across += 0.1f)
            {
                Assert.True(act.Holds(Cm(LiveView.PointOf(act, 0.97f, across)), 0), $"{name} inside at {across}");
                Assert.False(act.Holds(Cm(LiveView.PointOf(act, 1.03f, across)), 0), $"{name} outside at {across}");
            }
            if (!band) continue;
            Assert.True(act.Holds(Cm(LiveView.PointOf(act, 0.5f, 0.03f)), 0));
            Assert.False(act.Holds(Cm(LiveView.PointOf(act, 0.5f, -0.04f)), 0));
        }
    }

    [Fact]
    public void TheGlowFillsFromTheTellingToTheLanding()
    {
        var b = Wild(3, alone: true, "Aura Sphere");
        b.LiveHands = c => c.Tick == 0 ? new LiveInput { Move = 1 } : default;
        float last = 0f, most = 0f;
        Run(b, 8f, each: () =>
        {
            foreach (var shape in b.Live!.Shapes().Where(s => s.Left >= 1f))
            {
                Assert.True(shape.Filled >= last);
                most = Math.Max(most, last = shape.Filled);
            }
        });
        Assert.InRange(most, 0.9f, 1f);
        Assert.Empty(b.Live!.Shapes());
    }

    [Fact]
    public void NobodyJumpsFromOneFrameToTheNextHoweverUnevenTheyAre()
    {
        var uneven = new[] { 0.011f, 0.021f, 0.016f, 0.009f, 0.028f, 0.0167f };
        var b = Trainers(12);
        var hands = new LivePilot(3);
        b.LiveHands = hands.Play;
        var last = new Dictionary<LiveWho, (Vector3 At, Pokemon? Who)>();
        for (int i = 0; i < 60 * 90 && !b.IsBattleOver; i++)
        {
            float dt = uneven[i % uneven.Length];
            b.Update(dt);
            foreach (var who in Enum.GetValues<LiveWho>())
            {
                var out_ = who == LiveWho.Trainer ? null : b.Core.At(who == LiveWho.Mine ? LiveBattle.Mine : LiveBattle.Foe).Pokemon;
                var at = b.Live!.At(who);
                // A move that carries its user is the fastest anything goes: some eight metres in a quarter of a second
                if (last.TryGetValue(who, out var was) && was.Who == out_)
                    Assert.True(Vector3.Distance(was.At, at) < 0.35f + dt * 60f, $"{who} went {Vector3.Distance(was.At, at):0.00} m in {dt:0.000} s at tick {b.Clock!.Tick}");
                last[who] = (at, out_);
            }
        }
    }

    [Fact]
    public void TheCameraHoldsTheTrainerAndTheFoeInThePicture()
    {
        for (uint seed = 1; seed <= 4; seed++)
        {
            var b = Trainers(seed);
            var hands = new LivePilot(seed);
            b.LiveHands = hands.Play;
            int frames = 0, seen = 0;
            Run(b, 90f, each: () =>
            {
                if (!b.LiveFighting || !b.Clock!.Locked) return;
                var view = b.Live!;
                frames++;
                bool Seen(Vector3 p) => view.Camera.OnPicture(p, 1920, 1080) is { } at && at.X is > 0 and < 1920 && at.Y is > 0 and < 1080;
                if (Seen(view.At(LiveWho.Trainer) + Vector3.UnitY * 0.2f) && Seen(view.At(LiveWho.Foe) + Vector3.UnitY * 0.2f)) seen++;
            });
            Assert.True(seen > frames * 0.97f, $"seed {seed}: {seen} of {frames}");
        }
    }

    [Fact]
    public void TheCooldownsRingClosesAsTheMoveComesBack()
    {
        var b = Wild(3, alone: true, "Aura Sphere");
        b.LiveHands = c => c.Tick == 0 ? new LiveInput { Move = 1 } : default;
        float before = -1f;
        bool away = false, back = false;
        var heard = AudioManager.Listen();
        try
        {
            Run(b, 14f, each: () =>
            {
                var (share, seconds) = b.Live!.CooldownOf(0);
                if (share < 1f)
                {
                    Assert.True(share >= before && seconds > 0f);
                    (away, before) = (true, share);
                }
                else back |= away;
            });
        }
        finally { AudioManager.StopListening(); }
        Assert.True(away && back);
        Assert.Single(heard, s => s == "live_ready");
    }

    [Fact]
    public void TheStickIsTurnedByTheCameraOnlyWhereTheGamesWindowReadsIt()
    {
        // Behind the trainer as the battle begins, up is the way to the foe: the arena's −Z, as the world's ways have it
        var b = Wild(3, alone: true);
        Assert.Null(b.LiveStickYaw);
        Run(b, BattleEngine.LiveOpening + 0.1f);
        double yaw = b.LiveStickYaw!.Value;
        var up = CameraSteering.Turn(new ActionFrame(1u << (int)GameAction.Up, 0), yaw);
        Assert.True(up.MoveY < -110 && Math.Abs((int)up.MoveX) < 40);
    }

    [Fact]
    public void TheKeysReachTheClockOnceWhateverTheFrameRate()
    {
        var b = Wild(3, alone: true);
        try
        {
            void Press(uint down, uint pressed, float dt)
            {
                InputManager.Feed(new ActionFrame(down, pressed));
                b.Update(dt);
            }
            for (int i = 0; i < 700 && !b.LiveFighting; i++) Press(0, 0, Frame / 4f);
            // Pressed in a frame that plays no tick, and held after: told once, by the next tick
            uint move = 1u << (int)GameAction.LiveMove2, target = 1u << (int)GameAction.LiveTarget;
            Press(move | target, move | target, 0.001f);
            for (int i = 0; i < 40; i++) Press(move | target, 0, 0.004f);
            var ticks = b.Clock!.Record.Ticks;
            Assert.Single(ticks, t => t.Move == 2);
            Assert.Single(ticks, t => t.Target);
            Assert.False(b.Clock.Locked);
        }
        finally { InputManager.Reset(); InputManager.Feed(null); }
    }

    // ---------------------------------------------------------------- the arenas, the actions and the sounds

    [Fact]
    public void NoTwoOfALiveBattlesActionsShareAnInput()
    {
        // (that the player is told of them all: LiveEraTests)
        Assert.Empty(InputManager.NotReadYet);
        Assert.Empty(SoundBank.NotHeardYet);
        // In one battle no two of its own share a button, nor any with the steps, the shoulders or the menu
        foreach (var mode in Enum.GetValues<ButtonMode>())
        {
            var bindings = InputBindings.For(mode);
            var read = Enum.GetValues<GameAction>().Where(a => a >= GameAction.LiveTarget || a is GameAction.Up or GameAction.Down or GameAction.Left or GameAction.Right or GameAction.PageLeft or GameAction.PageRight or GameAction.Menu or GameAction.Photo).ToList();
            var pads = read.SelectMany(a => bindings[a].Pad).ToList();
            Assert.Equal(pads.Count, pads.Distinct().Count());
            var keys = read.SelectMany(a => bindings[a].Keys).ToList();
            Assert.Equal(keys.Count, keys.Distinct().Count());
        }
    }

    [Theory]
    [InlineData(0.3f, 0.5f)]
    [InlineData(1.6f, 1.6f)]
    [InlineData(6.5f, 3.35f)]
    [InlineData(14.5f, 3.6f)]
    public void APokemonIsDrawnAtItsOwnHeightWithinWhatTheArenaBears(float metres, float drawn) => Assert.Equal(drawn, LiveView.DrawnHeight(metres), 2);

    [Fact]
    public void ABitesHpIsNotWrittenOverTheBlowThatFollowsIt()
    {
        // Found 2027-01-02: a third of a second after a burn's bite the bar sprang back to what it had been at the bite
        var hurt = Made("Lucario", 40, 1, "Swords Dance");
        hurt.Status = StatusCondition.Burn;
        var b = new BattleEngine(Setup(5, new[] { hurt }, Made("Pangoro", 40, 2, "Bulk Up"), null, true));
        int whole = b.PlayerPokemon!.CurrentHP;
        for (int i = 0; i < 60 * 20 && b.PlayerPokemon!.CurrentHP == whole; i++) b.Update(Frame);
        int bitten = b.PlayerPokemon!.CurrentHP;
        Assert.InRange(bitten, 1, whole - 1);
        b.Clock!.Core.LiveUse(LiveBattle.Foe, new Move(MoveDatabase.Get("Crunch")!.Under(Ruleset.Modern)), true, null, b.Clock.Tick);
        int struck = b.Clock.Core.At(LiveBattle.Mine).Pokemon!.CurrentHP;
        Assert.InRange(struck, 1, bitten - 1);
        Run(b, 0.6f);
        Assert.Equal(struck, b.PlayerPokemon!.CurrentHP);
    }

    [Fact]
    public void WhatTheHandsHaveBeenToldIsDoneBeforeTheBagOpensAgain()
    {
        // Within one tick of the first thing chosen a second took its place, and the first was out of the bag for nothing
        var b = WithABag(items: new[] { "Super Potion", "Ether" });
        foreach (var p in new[] { b.PlayerPokemon, b.Core.At(LiveBattle.Mine).Pokemon! }) p!.CurrentHP = 10;
        Assert.True(b.OpenLiveMenu(BattleMenuState.SelectBagPocket));
        b.UseBagItem("Super Potion", 0);
        Assert.False(b.OpenLiveMenu(BattleMenuState.SelectBagPocket));
        Run(b, 0.1f);
        Assert.True(b.PlayerPokemon!.CurrentHP > 10);
    }
}
