using System.Diagnostics;
using System.Globalization;
using System.Text;
using PokemonPlatinumEngine.Core.Autoplay;
using Live = PokemonPlatinumEngine.Battle.Live;

partial class Harness
{
    // ---------------------------------------------------------------- plan 49 · LB6, the record and the tools

    /// <summary>
    /// Plan 49 · LB6, with no window and no game made: <c>live lengths</c> writes the rulings' table of how long a battle in
    /// real time is (two hundred of each kind and level between two minds) into <c>live_lengths.txt</c>, and
    /// <c>live records</c> fights battles on the screen's own terms (three against three, the menus' hands, a Mega Evolution,
    /// a catch, what the rules refuse, an uneven picture), writes each as the Vs. Recorder does, reads it back, and plays it again with no
    /// screen and watched at both paces: a line that begins with <c>!!</c> is one that came out otherwise.
    /// </summary>
    public static bool LiveTool(string outDir, string what)
    {
        if (what == "lengths") LiveLengthsTable(outDir);
        else if (what == "records") LiveRecordsCheck(outDir);
        else return false;
        return true;
    }

    static void LiveLengthsTable(string outDir)
    {
        var told = new StringBuilder();
        // (as in every game)
        Ruleset.Use(RulesPreset.Modern);
        void Tell(string line) { Console.WriteLine(line); told.AppendLine(line); }
        Tell("kind | level | battles | mean | one in ten under | median | one in ten over | landings | on % | side-stepped % | walked out of % | fled % | open %");
        foreach (var kind in TwoMinds.Kinds)
            foreach (int level in TwoMinds.Levels)
            {
                var unended = new List<string>();
                var l = TwoMinds.Lengths(kind, level, unended: (seed, b) => unended.Add($"  not over in five minutes, seed {seed}: "
                    + string.Join(" against ", new[] { Live.LiveBattle.Mine, Live.LiveBattle.Foe }.Select(p => b.Core.At(p).Pokemon).Select(p => $"{p.Species.Name} ({p.AbilityName}, {p.CurrentHP}/{p.MaxHP}: {string.Join(", ", p.Moves.Select(m => m.Name))})")) + "\n      its last lines: " + string.Join(" / ", b.Core.Log.OfType<Said>().TakeLast(10).Select(s => s.Text.Replace('\n', ' ')))));
                Tell(string.Create(CultureInfo.InvariantCulture, $"{l.Kind} | {l.Level} | {l.Battles} | {l.Mean:0.0} | {l.Tenth:0.0} | {l.Median:0.0} | {l.Ninetieth:0.0} | {l.Landings:0.0} | {l.OnTheFoe} | {l.SideStepped} | {l.Walked} | {l.Fled} | {l.Open}"));
                unended.ForEach(Tell);
            }
        File.WriteAllText(Path.Combine(outDir, "live_lengths.txt"), told.ToString());
    }

    /// <summary>A log as text, everything a line carries with it.</summary>
    static string LiveLog(BattleCore core)
    {
        static string Of(BattleEvent e) => e is Said said ? $"\"{said.Text}\" shows [{string.Join("; ", said.Shows.Select(Of))}] lands [{string.Join("; ", said.OnImpact.Select(Of))}]" : e.ToString()!;
        return string.Join("\n", core.Log.Select(Of));
    }

    static BattleEngine LiveOffScreen(List<Pokemon> team, Pokemon wild, Trainer trainer, uint seed, RunTerms refused = null, params (string Item, int Count)[] bag)
    {
        var party = new Party();
        foreach (var p in team) party.Add(p);
        var inventory = new Inventory();
        foreach (var (item, count) in bag) inventory.AddItem(ItemDatabase.Get(item)!, count);
        return new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = inventory, Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = new BattleRandom(seed), PlayerName = "Lucas", Restrictions = refused,
            WildPokemon = wild == null ? new List<Pokemon>() : new List<Pokemon> { wild }, Trainers = trainer == null ? new List<Trainer>() : new List<Trainer> { trainer }, Live = new LiveTerms()
        });
    }

    static void LiveRecordsCheck(string outDir)
    {
        var day = new DateTime(2026, 12, 27);
        // (a recording is played by the rules in force, as in a game)
        Ruleset.Use(RulesPreset.Modern);
        int wrong = 0;
        void Check(bool holds, string what)
        {
            if (holds) return;
            wrong++;
            Console.WriteLine($"  !! {what}");
        }

        void Case(string name, BattleEngine b, Action<BattleEngine, int> hand = null, Func<int, float> pace = null)
        {
            var pilot = new Live.LivePilot(7);
            b.LiveHands ??= pilot.Play;
            int frame = 0;
            for (; frame < 60 * 600 && !b.IsBattleOver; frame++)
            {
                hand?.Invoke(b, frame);
                b.Update(pace?.Invoke(frame) ?? 1f / 60f);
                if (b.IsWaitingForConfirm || b.HUD.MenuState == BattleMenuState.LearnMove) b.ConfirmMessage();
            }
            Check(b.IsBattleOver, $"{name}: never over");
            var file = b.RecordFile(day);
            if (file == null) { Check(false, $"{name}: no file"); return; }
            string text = file.Serialize();
            File.WriteAllText(Path.Combine(outDir, $"live_{name}.json"), text);
            var reading = BattleRecordFile.Read(text);
            Check(reading.Refused == ReplayRefusal.None, $"{name}: refused, {reading.Refused}");
            if (reading.File is not { } read) return;
            Check(read.Serialize() == text, $"{name}: read back and written again it is another file");
            Check(read.Live!.Inputs.SequenceEqual(b.Clock!.Record.Ticks), $"{name}: other ticks");
            string fought = LiveLog(b.Core);
            var again = read.Replay();
            var (was, isNow) = (fought.Split('\n'), LiveLog(again).Split('\n'));
            int parts = Enumerable.Range(0, Math.Min(was.Length, isNow.Length)).FirstOrDefault(i => was[i] != isNow[i], -1);
            if (parts >= 0) Console.WriteLine($"    parts at event {parts}:\n      {was[parts]}\n      {isNow[parts]}");
            Check(LiveLog(again) == fought && again.Result == b.Core.Result, $"{name}: played again it is another battle ({again.Result}, {again.Log.Count} events against {b.Core.Log.Count})");
            foreach (bool fast in new[] { false, true })
            {
                var watched = BattleEngine.ForReplay(BattleRecordFile.Read(text).File!);
                int shown = 0;
                for (; shown < 60 * 600 && !watched.WatchOver; shown++) watched.Watch(1f / 60f, fast, leave: false);
                Check(watched.WatchOver && !watched.WatchBroke && LiveLog(watched.Core) == fought, $"{name}: watched{(fast ? " fast" : "")} it is another battle (over {watched.WatchOver}, broke {watched.WatchBroke}, {watched.Result})");
            }
            Console.WriteLine($"{name}: {b.Result} in {b.Clock.Tick / 30.0:0.0} s, {b.Core.Log.Count} events, {read.Live.Hands?.Count ?? 0} thing(s) of the menus', {text.Length / 1024.0:0.0} KB, {read.Live.Ticks.Length / 1024.0:0.0} of it the ticks'");
        }

        for (int seed = 1; seed <= 12; seed++)
        {
            var setup = TwoMinds.Setup(seed, TwoMinds.Levels[seed % 4], seed % 3 == 0 ? 1 : 3, trainer: seed % 3 != 0);
            Case($"minds_{seed:00}", LiveOffScreen(setup.PlayerParty.Members.ToList(), setup.WildPokemon.FirstOrDefault(), setup.Trainers.FirstOrDefault(), (uint)seed));
        }

        Trainer Lida(params Pokemon[] team)
        {
            var lida = new Trainer { Id = "lida", Name = "Lida", TrainerClass = "Ace Trainer", PrizeMoney = 100 };
            foreach (var p in team) lida.Party.Add(p);
            return lida;
        }
        List<Pokemon> Team() => new()
        {
            LiveMade("Meganium", 45, 24, "Petal Dance", "Magical Leaf", "Body Slam", "Synthesis"), LiveMade("Lucario", 45, 25, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance"),
            LiveMade("Talonflame", 45, 26, "Flame Charge", "Aerial Ace", "Steel Wing", "Roost")
        };
        Pokemon[] Theirs() => new[]
        {
            LiveMade("Heliolisk", 45, 21, "Thunderbolt", "Quick Attack", "Mud-Slap", "Parabolic Charge"), LiveMade("Pangoro", 45, 22, "Bullet Punch", "Crunch", "Circle Throw", "Night Slash"),
            LiveMade("Gyarados", 45, 23, "Waterfall", "Ice Fang", "Twister", "Crunch")
        };

        // The menus' hands: a Pokémon called and a Potion from the bag, each with the clock standing, in a picture of uneven frames
        bool called = false, healed = false;
        Case("hands", LiveOffScreen(Team(), null, Lida(Theirs()), 404, bag: ("Hyper Potion", 3)), (b, frame) =>
        {
            if (!b.LiveFighting || b.LiveMenuUp || !b.Core.At(Live.LiveBattle.Mine).IsActive) return;
            if (!called && b.Clock.Tick > 60) { b.OpenLiveMenu(BattleMenuState.SwitchPokemon); b.SelectSwitch(b.PlayerParty.Members.FindIndex(p => !p.IsFainted && p != b.PlayerPokemon)); called = b.HUD.MenuState == BattleMenuState.Message; b.HUD.MenuState = BattleMenuState.Message; }
            else if (called && !healed && b.Clock.Tick > 200 && b.LiveHandsRefused == null && b.PlayerPokemon.CurrentHP < b.PlayerPokemon.MaxHP)
            {
                b.UseBagItem("Hyper Potion", b.PlayerParty.Members.IndexOf(b.PlayerPokemon));
                healed = true;
            }
        }, frame => frame % 7 == 0 ? 0.09f : frame % 3 == 0 ? 0.004f : 1f / 60f);
        Check(called && healed, "hands: a call or a Potion never came");

        // A Mega Evolution out of the gauge
        var lucario = LiveMade("Lucario", 60, 31, "Aura Sphere", "Metal Claw", "Bone Rush", "Quick Attack");
        lucario.HeldItem = ItemDatabase.Get("Lucarionite");
        foreach (var move in lucario.Moves) move.Mastered = true;
        var mega = LiveOffScreen(new() { lucario }, null, Lida(LiveMade("Avalugg", 60, 32), LiveMade("Goodra", 60, 33), LiveMade("Steelix", 60, 34)), 17, bag: ("Key Stone", 1));
        Case("mega", mega);
        Check(mega.Core.Log.OfType<Said>().Any(s => s.Shows.OfType<MegaEvolved>().Any()), "mega: nobody Mega Evolved");

        // A ball that holds; and a run whose rules refuse the bag, which whoever plays the file again knows nothing of
        Case("catch", LiveOffScreen(Team(), LiveMade("Pikachu", 20, 12), null, 5, bag: ("Master Ball", 1)), (b, frame) =>
        {
            if (b.LiveFighting && b.Clock.Tick == 30 && b.LiveHandsRefused == null && b.PlayerInventory.AllItems.Any()) b.UseBagItem("Master Ball");
        });
        var hands = new Live.LivePilot(3);
        var refused = LiveOffScreen(Team(), LiveMade("Pangoro", 45, 12), null, 6, new RunTerms(NoItems: true));
        refused.LiveHands = c => c.Tick % 50 == 20 ? hands.Play(c) with { Item = "X Attack" } : hands.Play(c);
        Case("refused", refused);
        Check(refused.Clock.Record.Ticks.All(t => t.Item == null), "refused: what the rules refused is in the record");

        // What is no recording of this game's: cut short, tuned since, of a shape to come, and ticks that can't be read
        var whole = BattleRecordFile.Read(File.ReadAllText(Path.Combine(outDir, "live_minds_01.json"))).File!;
        string Changed(Action<BattleRecordFile> change)
        {
            var file = BattleRecordFile.Read(whole.Serialize()).File!;
            change(file);
            return file.Serialize();
        }
        Check(BattleRecordFile.Read(Changed(f => f.Live!.Rules = "0")).Refused == ReplayRefusal.OtherDataVersion, "other rules of the clock were let through");
        Check(BattleRecordFile.Read(Changed(f => f.FileVersion = 3)).Refused == ReplayRefusal.OtherFileVersion, "a later shape was let through");
        Check(BattleRecordFile.Read(Changed(f => f.FileVersion = 1)).Refused == ReplayRefusal.Damaged, "ticks in a file of turns were let through");
        foreach (string bad in new[] { "5*0", "0,0:x", "0,200", "-1*0,0", "9999999*0,0", "a*0,0" })
            Check(BattleRecordFile.Read(Changed(f => f.Live!.Ticks = bad)).Refused == ReplayRefusal.Damaged, $"the ticks {bad} were let through");
        var cut = BattleEngine.ForReplay(BattleRecordFile.Read(Changed(f => { f.Live!.Ticks = "60*0,0"; f.Live.Hands = null; })).File!);
        for (int i = 0; i < 60 * 60 && !cut.WatchOver; i++) cut.Watch(1f / 60f, false, false);
        Check(cut.WatchBroke, "a recording cut short didn't break off");

        Console.WriteLine(wrong == 0 ? "every battle came out as it was fought" : $"!! {wrong} thing(s) came out otherwise");
    }

    // ---------------------------------------------------------------- on the Vs. Recorder

    /// <summary>A trainer's battle kept on the Vs. Recorder and watched there: the list (<c>lr00</c>), the battle on its stage (<c>lr01</c>), three times as fast (<c>lr02</c>) and left for the list (<c>lr03</c>).</summary>
    void LiveReplayShots()
    {
        var foe = new Trainer { Name = "Lida", TrainerClass = "Ace Trainer" };
        foe.Party.Add(LiveMade("Heliolisk", 45, 21, "Thunderbolt", "Quick Attack", "Mud-Slap", "Parabolic Charge"));
        foe.Party.Add(LiveMade("Pangoro", 45, 22, "Bullet Punch", "Crunch", "Circle Throw", "Night Slash"));
        var fought = LiveBegin(new[] { LiveMade("Meganium", 45, 24, "Petal Dance", "Magical Leaf", "Body Slam", "Synthesis"), LiveMade("Lucario", 45, 25, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance") }, null, foe, 404, BattleArena.City);
        fought.LiveHands = new Live.LivePilot(9).Play;
        for (int i = 0; i < 60 * 300 && !fought.IsBattleOver; i++) fought.Update(1f / 60f);
        var file = fought.RecordFile(GameClock.Today)!;
        file.Live!.Stage = BattleArena.City;
        string path = file.WriteTo(game.ReplaysFolder);
        Console.WriteLine($"  kept as {Path.GetFileName(path)}: {fought.Result} in {file.Live.Seconds} s of the clock");
        game.Battle = null;
        game.State = GameState.Overworld;

        game.UseFieldItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
        Frames(20);
        Shot("lr00_list");
        game.ReplayList.Confirm();
        for (int i = 0; i < 900 && !(game.State == GameState.Battle && game.Battle?.LiveFighting == true); i++) Frames(1);
        if (game.Battle is not { OnTheClock: true } watched) { Console.WriteLine("  !! the recording never came on"); return; }
        for (int i = 0; i < 60 * 30 && !Mid(watched.Live, BattleSide.Player, 0.4f, 0.8f); i++) Frames(1);
        Shot("lr01_watching");
        InputManager.Feed(ActionFrame.Press(GameAction.Run).Next(GameAction.Run));
        Frames(50);
        Shot("lr02_fast");
        Console.WriteLine($"  watched to tick {watched.Clock.Tick} of {watched.Watched.Live.Inputs.Count}, fast {watched.WatchFast}");
        InputManager.Feed(ActionFrame.Press(GameAction.Menu)); Frames(1); InputManager.Feed(null);
        for (int i = 0; i < 600 && game.State != GameState.ReplayList; i++) Frames(1);
        Frames(20);
        Shot("lr03_list_again");
        Console.WriteLine($"  left {watched.WatchLeft}, broke {game.ReplayBroke}, back at {game.State}");
        game.ReplayList.Cancel();
        Frames(2);
    }

    /// <summary>The era's battles through the tools that play the game: a trainer's asked about and kept, a wild one the bot takes over with a menu left open, one it catches, and four the key fuzzer mashes through.</summary>
    void LiveBot()
    {
        engine.Settings.Battles = BattlesChoice.AsTheRegion;
        engine.Settings.WildInSight = false;
        engine.Settings.RecordBattles = true;
        engine.NewGameRegion = "Lumiose";
        engine.StartNewGame();
        game.Story.SetVar("VAR_ZA_STORY", 1);
        game.Story.Set("FLAG_ZA_STORY_BEGUN");
        game.TrainersLookOnArrival = false;
        game.Party.Add(LiveMade("Lucario", 60, 1, "Aura Sphere", "Metal Claw", "Quick Attack", "Close Combat"));
        game.Party.Add(LiveMade("Garchomp", 60, 2, "Earthquake", "Dragon Claw", "Crunch", "Swords Dance"));
        game.Bag.AddItem(ItemDatabase.Get(BattleRecordFile.RecorderItem)!);
        game.State = GameState.Overworld;
        At("LumioseZA", 140, 131, Direction.Right);
        var bot = new Autoplayer(engine, seed: 3);
        void Tell(string what, bool holds) => Console.WriteLine($"  {(holds ? "" : "!! ")}{what}: {holds}");

        var lida = new Trainer { Id = "live_bot", Name = "Lida", TrainerClass = "Ace Trainer", PrizeMoney = 100 };
        lida.Party.Add(LiveMade("Pangoro", 20, 22));
        game.StartTrainerBattle(new NPC { Name = "Lida", NpcType = "ace_trainer_f", TrainerData = lida });
        for (int f = 0; f < 60 * 20 && game.State != GameState.Battle; f++) bot.Frame(1f / 60f);
        var kept = game.Battle;
        Tell("a trainer's battle is in real time and can't be suspended", kept is { OnTheClock: true } && !game.CanSuspend);
        bool back = bot.Settle(300);
        // (the question comes a frame after the field)
        for (int f = 0; f < 60 * 10 && game.LastRecorded == null; f++) bot.Frame(1f / 60f);
        Tell("the bot is back in the field", back && bot.Settle(60));
        var file = game.LastRecorded is { } path ? BattleRecordFile.ReadFile(path).File : null;
        Tell($"it was kept, on the stage {file?.Live?.Stage}, and plays again the same", file != null && LiveLog(file.Replay()) == LiveLog(kept.Core));
        engine.Settings.RecordBattles = false;

        WildEncounterEntry Entry(string species, int level) => new() { SpeciesName = species, MinLevel = level, MaxLevel = level, Weight = 100 };
        game.StartWildBattle(Entry("Bunnelby", 8));
        for (int f = 0; f < 60 * 20 && game.Battle?.LiveFighting != true; f++) { InputManager.Feed(ActionFrame.None); engine.Update(1f / 60f); }
        Tell("the bag is left open", game.Battle.OpenLiveMenu(BattleMenuState.SelectBagPocket));
        Tell("the bot backs out of it and wins", bot.Settle(120));

        game.Party.HealAll();
        game.Bag.AddItem(ItemDatabase.Get("Ultra Ball")!, 50);
        bot.CatchSpecies.Add("Bunnelby");
        game.StartWildBattle(Entry("Bunnelby", 8));
        for (int f = 0; f < 60 * 20 && game.State != GameState.Battle; f++) bot.Frame(1f / 60f);
        var caught = game.Battle;
        Tell("the bot catches one", bot.Settle(300) && caught.Result == BattleResult.EnemyCaught);
        int thrown = caught.Clock.Record.Ticks.Count(t => t.Item != null), left = game.Bag.GetQuantity(ItemDatabase.Get("Ultra Ball")!);
        Tell($"{thrown} ball(s) thrown and {left} of 50 left", thrown + left == 50);
        Console.WriteLine($"  {bot.Report.Battles} battles, {bot.Report.BattlesInRealTime} in real time, {bot.Report.BattlesWon} won; findings: {(bot.Report.Clean ? "none" : bot.Report.ToMarkdown())}");

        for (int seed = 1; seed <= 4; seed++)
        {
            game.Party.HealAll();
            var fuzzer = new Autoplayer(engine, seed, keys: true);
            game.StartWildBattle(Entry(new[] { "Bunnelby", "Fletchling", "Pansear", "Pidgey" }[seed - 1], 20));
            for (int f = 0; f < 60 * 20 && game.State != GameState.Battle; f++) { InputManager.Feed(ActionFrame.None); engine.Update(1f / 60f); }
            var mashed = game.Battle;
            for (int f = 0; f < 60 * 60 && !fuzzer.Stopped && game.Battle == mashed && !mashed.IsBattleOver; f++) fuzzer.Frame(1f / 60f);
            Tell($"the fuzzer's seed {seed}, {mashed.Clock.Tick} ticks and {mashed.Result}, plays again the same", LiveLog(mashed.RecordFile(GameClock.Today).Replay()) == LiveLog(mashed.Core));
            Tell("the field comes back", fuzzer.Settle(300));
            if (!fuzzer.Report.Clean) Console.WriteLine("  !! " + fuzzer.Report.ToMarkdown());
            fuzzer.Release();
        }
        bot.Release();
        InputManager.Feed(null);
    }

    // ---------------------------------------------------------------- its scene of `profile`

    /// <summary>
    /// A battle in real time under way (<c>profile</c>'s <c>live battle</c>): both sides played by minds on the city's arena,
    /// their shapes on the ground, their effects in the air and the screen's own rings, by day and in a sandstorm. Two that
    /// take a great deal of felling, made from fixed numbers, so that it goes on for as long as it is timed.
    /// </summary>
    void LiveBattleProfile()
    {
        var only = (Environment.GetEnvironmentVariable("SHOTS_ONLY") ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries);
        foreach (var (label, sky) in new[] { ("live battle, in the city", BattleWeather.None), ("live battle in a sandstorm", BattleWeather.Sandstorm) })
        {
            if (only.Length > 0 && !only.Any(word => label.Contains(word, StringComparison.OrdinalIgnoreCase))) continue;
            var b = LiveUnderWay(sky);
            Profile(label);
            if (b.Clock.IsOver) Console.WriteLine($"  !! {label}: it was over before it was timed, after {b.Clock.Tick / 30.0:0.0} s");
        }
        game.State = GameState.Overworld;
    }

    BattleEngine LiveUnderWay(BattleWeather sky)
    {
        var b = LiveBegin(new[] { LiveMade("Meganium", 100, 24, "Petal Dance", "Magical Leaf", "Body Slam", "Razor Leaf") }, LiveMade("Goodra", 100, 32, "Water Pulse", "Dragon Breath", "Body Slam", "Muddy Water"), null, 71, BattleArena.City,
            conditions: new BattleConditions { Weather = sky });
        b.LiveHands = new Live.LivePilot(5).Play;
        Skip(2.2 + 3);
        return b;
    }
}
