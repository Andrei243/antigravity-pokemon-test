using Live = PokemonPlatinumEngine.Battle.Live;

partial class Harness
{
    // ---------------------------------------------------------------- plan 49 · LB4, the face of a battle in real time

    /// <summary>
    /// Plan 49 · LB4 (not part of <c>all</c>): a battle in real time through
    /// the game's own Update and Draw, played to its end by <see cref="Live.LivePilot"/>. A wild Pikachu against the era's
    /// Chikorita (<c>lv0*</c>: the opening, a wind-up of each side's, a landing, a side-step, the rings, the trainer hit, a
    /// faint, the end) and a trainer of three (<c>lv1*</c>: both trainers, a Pokémon called back, one coming in); the wide
    /// arena of every kind of ground from over it and from the camera, by day and four after dark (<c>lv2*</c>); weather,
    /// a side's hazards and screens and a terrain on it (<c>lv3*</c>); the menus over it with the clock standing, a ball that
    /// doesn't hold and one that does, two left to struggle and a photo (<c>lv4*</c>, <c>lv5*</c>).
    /// <c>LIVE_PART=wild|trainer|arenas|field|menus|catch|struggle|photo|replay|profile</c> runs one (<c>replay</c>, LB6: a battle
    /// kept on the Vs. Recorder and watched, <c>lr*</c>; <c>bot</c>, only when named: the Vs. Recorder's question, the playthrough bot and the key fuzzer through battles of the era's, printed and not shot;
    /// <c>profile</c>, only when named: what <c>profile</c> times of it, <c>lp_*</c>).
    /// <c>live moves [move ...]</c> makes boards of the era's moves from the camera instead, twelve to a board, each at three
    /// moments beside its shape (<c>lm_NN</c>), and names those that look wrong by the numbers.
    /// </summary>
    public void LiveMode()
    {
        game.State = GameState.Overworld;
        Frames(2);
        if (args.Length > 2 && args[2] == "moves") { LiveMoveBoards(args.Skip(3).ToArray()); return; }
        string part = Environment.GetEnvironmentVariable("LIVE_PART") ?? "";
        if (part is "" or "wild") LiveWild();
        if (part is "" or "trainer") LiveTrainer();
        if (part is "" or "arenas") LiveArenaShots();
        if (part is "" or "field") LiveFieldShots();
        if (part is "" or "menus") LiveMenuShots();
        if (part is "" or "catch") LiveCatchShots();
        if (part is "" or "struggle") LiveStruggleShots();
        if (part is "" or "photo") LivePhotoShots();
        if (part is "" or "replay") LiveReplayShots();
        if (part is "bot") LiveBot();
        // (what `profile` times, looked at and not timed)
        if (part is "profile")
            foreach (var sky in new[] { BattleWeather.None, BattleWeather.Sandstorm })
            {
                LiveUnderWay(sky);
                Shot($"lp_live_battle_{sky.ToString().ToLowerInvariant()}");
                Skip(7.5);
                Console.WriteLine($"  {(game.Battle.Clock.IsOver ? "!! over before it could be timed" : "still going once it would have been timed")}: {game.Battle.PlayerPokemon.CurrentHP} and {game.Battle.EnemyPokemon.CurrentHP} HP left");
            }
        LiveHour(false);
        game.State = GameState.Overworld;
    }

    static Pokemon LiveMade(string species, int level, int seed, params string[] moves)
    {
        var p = new Pokemon(PokemonDatabase.Get(species)!, level, new Random(seed));
        if (moves.Length == 0) return p;
        p.Moves.Clear();
        foreach (var move in moves) p.Moves.Add(new Move(MoveDatabase.Get(move) ?? throw new ArgumentException($"no move called {move}")));
        return p;
    }

    static void LiveHour(bool night) => GameClock.Fixed = night ? TimeOfDay.Night : TimeOfDay.Day;

    BattleEngine LiveBegin(Pokemon[] team, Pokemon wild, Trainer trainer, uint seed, BattleArena arena, bool alone = false, BattleConditions conditions = null, BattleRandom rolls = null, params string[] bag)
    {
        var party = new Party();
        foreach (var p in team) party.Add(p);
        var inventory = new Inventory();
        foreach (var item in bag) inventory.AddItem(ItemDatabase.Get(item)!, 5);
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = inventory, Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = rolls ?? new BattleRandom(seed),
            WildPokemon = wild == null ? new List<Pokemon>() : new List<Pokemon> { wild }, Trainers = trainer == null ? new List<Trainer>() : new List<Trainer> { trainer },
            Conditions = conditions, Live = new LiveTerms { Alone = alone }
        });
        game.BattleRenderer.SetArena(arena);
        game.Battle = battle;
        game.State = GameState.Battle;
        return battle;
    }

    /// <summary>Plays a battle to its end by the pilot, a shot the first time each moment comes, and tells its lines and how it went.</summary>
    void LivePlay(BattleEngine b, uint pilot, List<(string Name, Func<BattleEngine, bool> When)> moments, bool walksIn = false)
    {
        b.LiveHands = LiveHandsOf(pilot, walksIn);
        string said = "";
        int frames = 0;
        for (; frames < 60 * 180 && game.State == GameState.Battle && !b.IsBattleOver; frames++)
        {
            Frames(1);
            if (b.Live.Feed.Count > 0 && b.Live.Feed[^1] is { } line && line.Text != said) Console.WriteLine($"    {b.Clock.Tick / 30.0,6:0.00} s  {said = line.Text}".Replace('\n', ' '));
            foreach (var m in moments.Where(m => m.When(b)).ToList())
            {
                Shot(m.Name);
                moments.Remove(m);
                Console.WriteLine($"  {m.Name}: tick {b.Clock.Tick}, trainer {b.Live.At(LiveWho.Trainer):0.0}, mine {b.Live.At(LiveWho.Mine):0.0}, foe {b.Live.At(LiveWho.Foe):0.0}, effects {game.BattleRenderer.Effects.Count}");
            }
        }
        Console.WriteLine($"  {(b.IsBattleOver ? "played to its end" : "!! not over")}: {b.Result} after {b.Clock.Tick / 30.0:0.0} s of the clock, {frames / 60.0:0.0} s of the picture");
        foreach (var m in moments) Console.WriteLine($"  !! {m.Name} never came");
    }

    static bool Mid(Live.LiveView v, BattleSide side, float from, float to) =>
        v.Shapes().Any(s => s.Act.Who.Side == side && s.Left >= 1f && !s.GettingReady && s.Filled >= from && s.Filled <= to);

    static bool JustLanded(BattleEngine b, BattleSide from) =>
        b.Anim.Cues.Any(c => c.Kind == CueKind.Move && c.FromSide == from && !c.OnSelf && c.Landed && c.Age is > 0.42f and < 0.5f);

    BattleEngine LiveWildBattle(uint seed) => LiveBegin(new[] { LiveMade("Chikorita", 38, 11, "Razor Leaf", "Magical Leaf", "Tackle", "Poison Powder") },
        LiveMade("Pikachu", 38, 12, "Thunderbolt", "Quick Attack", "Thunder", "Discharge"), null, seed, BattleArena.City);

    /// <summary>The pilot's hands; or a trainer's who tells nothing and keeps walking up to the foe, into what comes.</summary>
    static Func<Live.LiveBattle, Live.LiveInput> LiveHandsOf(uint pilot, bool walksIn)
    {
        var hands = new Live.LivePilot(pilot);
        return b =>
        {
            if (!walksIn) return hands.Play(b);
            var way = b.Trainer.At.WayTo(b.FoeBody.At, b.Trainer.Facing);
            return new Live.LiveInput { StickX = (sbyte)(way.X / 10), StickZ = (sbyte)(way.Z / 10) };
        };
    }

    /// <summary>The first seed whose battle has a moment in it, found by playing battles with nothing drawn.</summary>
    uint LiveSeed(uint pilot, bool walksIn, Func<BattleEngine, bool> has)
    {
        for (uint seed = 1; seed < 200; seed++)
        {
            var b = LiveWildBattle(seed);
            b.LiveHands = LiveHandsOf(pilot, walksIn);
            for (int i = 0; i < 60 * 60 && !b.Clock.IsOver; i++)
            {
                b.Update(1f / 60f);
                if (has(b)) return seed;
            }
        }
        Console.WriteLine("  !! no seed has it");
        return 71;
    }

    void LiveWild()
    {
        const uint pilot = 5;
        uint seed = LiveSeed(pilot, false, x => x.Clock.MyBody.DodgesUntil > 0 && x.Clock.Tick > 90);
        Console.WriteLine($"  the battle of seed {seed}");
        var b = LiveWildBattle(seed);
        float over = -1f;
        LivePlay(b, pilot, new()
        {
            ("lv00_opening", x => x.Anim.Time > 0.75f),
            ("lv01_ready", x => x.LiveFighting && x.Clock.Tick > 3),
            ("lv02_windup_own", x => Mid(x.Live, BattleSide.Player, 0.5f, 0.75f)),
            ("lv03_windup_foe", x => Mid(x.Live, BattleSide.Enemy, 0.5f, 0.75f)),
            ("lv04_landing_own", x => JustLanded(x, BattleSide.Player)),
            ("lv04b_landing_foe", x => JustLanded(x, BattleSide.Enemy)),
            ("lv05_side_step", x => x.Live.SideStep(LiveWho.Mine) is > 0.35f and < 0.7f || x.Live.SideStep(LiveWho.Foe) is > 0.35f and < 0.7f),
            ("lv06_rings", x => Enumerable.Range(0, 4).Count(s => x.Live.CooldownOf(s).Back is > 0.1f and < 0.9f) >= 2),
            ("lv08_faint", x => x.Anim[BattleSide.Enemy, 0].FaintAge > 0.35f || x.Anim[BattleSide.Player, 0].FaintAge > 0.35f),
            ("lv09_over", x => x.Clock.IsOver && (over < 0f ? (over = x.Anim.Time) < 0f : x.Anim.Time - over > 1.4f))
        });

        // A trainer who walks into it: hit, and at the third their Pokémon stunned
        seed = LiveSeed(pilot, true, x => x.Live.Stunned);
        Console.WriteLine($"  the battle of seed {seed}, its trainer in the way");
        LivePlay(LiveWildBattle(seed), pilot, new()
        {
            ("lv07_trainer_hit", x => x.Live.TrainerHitAge is > 0.05f and < 0.2f),
            ("lv07b_stunned", x => x.Live.Stunned && x.Live.TrainerHitAge > 0.2f)
        }, walksIn: true);
    }

    void LiveTrainer()
    {
        var foe = new Trainer { Name = "Lida", TrainerClass = "Ace Trainer" };
        foe.Party.Add(LiveMade("Heliolisk", 45, 21, "Thunderbolt", "Quick Attack", "Mud-Slap", "Parabolic Charge"));
        foe.Party.Add(LiveMade("Pangoro", 45, 22, "Bullet Punch", "Crunch", "Circle Throw", "Night Slash"));
        foe.Party.Add(LiveMade("Gyarados", 45, 23, "Waterfall", "Ice Fang", "Twister", "Crunch"));
        var b = LiveBegin(new[]
        {
            LiveMade("Meganium", 45, 24, "Petal Dance", "Magical Leaf", "Body Slam", "Synthesis"),
            LiveMade("Lucario", 45, 25, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance"),
            LiveMade("Talonflame", 45, 26, "Flame Charge", "Aerial Ace", "Steel Wing", "Roost")
        }, null, foe, 404, BattleArena.City);
        LivePlay(b, 9, new()
        {
            ("lv10_opening", x => x.Anim.Time > 0.3f),
            ("lv11_ready", x => x.LiveFighting && x.Clock.Tick > 3),
            ("lv12_landing_own", x => JustLanded(x, BattleSide.Player)),
            ("lv13_called_back", x => x.Anim[BattleSide.Player, 0].RecallAge > 0.55f || x.Anim[BattleSide.Enemy, 0].RecallAge > 0.55f),
            ("lv14_comes_in", x => x.Clock.Tick > 30 && (x.Anim[BattleSide.Player, 0].SendOutAge is > 0.4f and < 0.6f || x.Anim[BattleSide.Enemy, 0].SendOutAge is > 0.4f and < 0.6f)),
            ("lv15_a_giant", x => x.Anim[BattleSide.Enemy, 0].Shown?.Species.Name == "Gyarados" && Mid(x.Live, BattleSide.Enemy, 0.5f, 0.8f))
        });
    }

    void LiveArenaShots()
    {
        foreach (var kind in Enum.GetValues<BattleArena>())
            foreach (bool night in kind is BattleArena.City or BattleArena.Grass or BattleArena.Forest or BattleArena.Water ? new[] { false, true } : new[] { false })
            {
                string name = $"lv2_{kind.ToString().ToLowerInvariant()}{(night ? "_night" : "")}";
                if (!Wanted(name) && !Wanted(name + "_b")) continue;
                LiveHour(night);
                var b = LiveBegin(new[] { LiveMade("Meganium", 45, 24) }, LiveMade("Pikachu", 38, 12), null, 3, kind, alone: true);
                // The trainer walks a quarter round the disc, so that another side is seen as well
                b.LiveHands = _ => default;
                Skip(2.6);
                Shot(name);
                b.LiveHands = c => new Live.LiveInput { StickX = (sbyte)(c.Trainer.At.Z / 7), StickZ = (sbyte)(-c.Trainer.At.X / 7) };
                Skip(2.4);
                Shot(name + "_b");
            }
        LiveHour(false);
    }

    void LiveFieldShots()
    {
        // What lasts, told by the moves that bring it, each from a Pokémon that stands alone
        foreach (var (name, moves) in new[]
        {
            ("lv30_rain", new[] { "Rain Dance" }), ("lv31_sandstorm", new[] { "Sandstorm" }), ("lv32_sun", new[] { "Sunny Day" }), ("lv33_snow", new[] { "Snowscape" }),
            ("lv34_hazards", new[] { "Spikes", "Stealth Rock" }), ("lv35_screens", new[] { "Reflect", "Light Screen" }), ("lv36_terrain", new[] { "Electric Terrain" }), ("lv37_trick_room", new[] { "Trick Room" }), ("lv38_doll", new[] { "Substitute" })
        })
        {
            if (!Wanted(name)) continue;
            var known = moves.Where(m => Live.LiveMoves.Has(MoveDatabase.Get(m)!)).ToArray();
            if (known.Length < moves.Length) Console.WriteLine($"  {name}: {string.Join(", ", moves.Except(known))} has no row on the clock");
            if (known.Length == 0) continue;
            var b = LiveBegin(new[] { LiveMade("Meganium", 45, 24, known) }, LiveMade("Pikachu", 38, 12), null, 3, BattleArena.City, alone: true);
            int next = 0;
            b.LiveHands = c => next < known.Length && c.MyBody.Act == null && c.Tick >= c.MyBody.HeldUntil && c.Tick % 40 == 1 ? new Live.LiveInput { Move = ++next } : default;
            Skip(2.4 + known.Length * 1.6 + 1.6);
            Shot(name);
        }
    }

    // ---------------------------------------------------------------- the trainer's hands (LB4's second session)

    void LiveMenuShots()
    {
        var foe = new Trainer { Name = "Lida", TrainerClass = "Ace Trainer" };
        foe.Party.Add(LiveMade("Heliolisk", 45, 21, "Thunderbolt", "Quick Attack", "Mud-Slap", "Parabolic Charge"));
        var team = new[]
        {
            LiveMade("Meganium", 45, 24, "Petal Dance", "Magical Leaf", "Body Slam", "Synthesis"),
            LiveMade("Lucario", 45, 25, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance"),
            LiveMade("Talonflame", 45, 26, "Flame Charge", "Aerial Ace", "Steel Wing", "Roost")
        };
        var b = LiveBegin(team, null, foe, 404, BattleArena.City, alone: true, bag: new[] { "Super Potion", "Ultra Ball", "X Attack", "Ether" });
        b.LiveHands = _ => default;
        Skip(2.6);
        int stands = b.Clock.Tick;
        Console.WriteLine($"  the commands opened: {b.OpenLiveMenu(BattleMenuState.Main)}");
        Skip(0.5);
        Shot("lv40_commands");
        b.SelectMainMenuOption(3);
        Skip(0.3);
        Shot("lv41_no_running");
        b.SelectMainMenuOption(2);
        Skip(0.3);
        Shot("lv42_team");
        Console.WriteLine($"  the clock stood at {stands}: {b.Clock.Tick}");
        b.SelectSwitch(1);
        Skip(0.35);
        Shot("lv42b_called_back");
        Skip(1.2);
        Console.WriteLine($"  out now: {b.PlayerPokemon.DisplayName}");
        b.PlayerPokemon.CurrentHP = 30;
        b.Core.At(Live.LiveBattle.Mine).Pokemon.CurrentHP = 30;
        b.OpenLiveMenu(BattleMenuState.SelectBagPocket);
        Skip(0.2);
        Shot("lv43_bag");
        b.SelectBagPocket(0);
        Skip(0.2);
        Shot("lv43b_items");
        b.UseBagItem("Super Potion", 1);
        Skip(0.6);
        Shot("lv44_potion");
        Console.WriteLine($"  a Super Potion used: {b.PlayerPokemon.CurrentHP} HP, {b.PlayerInventory.GetQuantity(ItemDatabase.Get("Super Potion"))} left; the bag again at once: {b.OpenLiveMenu(BattleMenuState.SelectBagPocket)}");
        Skip(0.3);
        Shot("lv44b_hands_full");
        // Fallen, the next is asked for
        b.Core.At(Live.LiveBattle.Mine).Pokemon.CurrentHP = 0;
        b.Core.LiveSpent(Live.LiveBattle.Mine);
        b.Core.EndLiveAction();
        Skip(1.4);
        Shot("lv45_who_goes_next");
        b.OpenLiveMenu(BattleMenuState.SwitchPokemon);
        Skip(0.3);
        Shot("lv45b_team");
        b.SelectSwitch(2);
        Skip(0.6);
        Shot("lv45c_comes_in");
        Console.WriteLine($"  out now: {b.PlayerPokemon.DisplayName}");
    }

    void LiveCatchShots()
    {
        var rolls = new BattleRandom(12).Force(RollKind.CriticalCapture, 65535).Force(RollKind.CatchShake, 65535);
        var b = LiveBegin(new[] { LiveMade("Lucario", 45, 25, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance") }, LiveMade("Pikachu", 30, 12, "Thunderbolt"), null, 12, BattleArena.City, alone: true, rolls: rolls, bag: new[] { "Ultra Ball" });
        b.LiveHands = _ => default;
        Skip(2.6);
        Throw("lv46");
        Skip(3.2);
        rolls.Force(RollKind.CatchShake, 0);
        Throw("lv47");
        Shot("lv48_caught");
        Console.WriteLine($"  {b.Result}: {b.Live.Feed.LastOrDefault()?.Text}".Replace('\n', ' '));

        void Throw(string name)
        {
            b.OpenLiveMenu(BattleMenuState.SelectBagPocket);
            b.UseBagItem("Ultra Ball");
            for (int i = 0; i < 20 && b.Anim.Ball == null; i++) Frames(1);
            Console.WriteLine($"  {name}: a ball in the air {b.Anim.Ball != null}, {b.Anim.Ball?.Shakes} shakes, tick {b.Clock.Tick}, the rules' word {b.Clock.Core.Result}, the screen's {b.Result}");
            foreach (var (part, age) in new[] { ("hand", 0.45f), ("flight", 1.0f), ("open", 1.68f), ("lies", 2.35f), ("rocks", 2.75f), ("end", b.Anim.Ball == null ? 0f : BattleAnimator.BallSettleTime(b.Anim.Ball.Shakes) + 0.12f) })
            {
                for (int i = 0; i < 600 && b.Anim.Ball is { } ball && ball.Age < age; i++) Frames(1);
                Shot($"{name}_{part}");
            }
            for (int i = 0; i < 600 && b.Anim.Ball is { Caught: false }; i++) Frames(1);
            Skip(0.8);
            Shot($"{name}_after");
        }
    }

    void LiveStruggleShots()
    {
        var b = LiveBegin(new[] { LiveMade("Snorlax", 50, 41, "Body Slam", "Mega Punch") }, LiveMade("Gengar", 50, 42, "Lick", "Night Shade"), null, 9, BattleArena.City);
        LivePlay(b, 3, new()
        {
            ("lv50_neither", x => x.Core.IsDeadlocked && x.Live.Feed.Count > 0),
            ("lv51_struggles", x => x.Core.IsDeadlocked && Mid(x.Live, BattleSide.Player, 0.3f, 1f))
        });
    }

    void LivePhotoShots()
    {
        var b = LiveBegin(new[] { LiveMade("Lucario", 45, 25, "Aura Sphere") }, LiveMade("Pangoro", 45, 12, "Splash"), null, 12, BattleArena.City, alone: true);
        b.LiveHands = c => c.Tick == 0 ? new Live.LiveInput { Move = 1 } : default;
        for (int i = 0; i < 600 && !JustLanded(b, BattleSide.Player); i++) Frames(1);
        Shot("lv55_before");
        Console.WriteLine($"  a photo begun: {game.OpenBattlePhoto()}, tick {b.Clock.Tick}");
        Skip(0.5);
        Shot("lv55b_photo");
        for (int i = 0; i < 60; i++) game.BattlePhoto.Turn(new Vector2(1f, 0.4f), 1f / 60f);
        game.BattlePhoto.ZoomBy(2);
        Skip(0.2);
        Shot("lv56_turned");
        game.CloseBattlePhoto();
        Console.WriteLine($"  and left at tick {b.Clock.Tick}");
        Skip(0.5);
        Shot("lv57_goes_on");
    }

    // ---------------------------------------------------------------- boards of moves

    /// <summary>
    /// Every move of the clock's at three moments, from the camera's middle: its shape under way with its effect just set off, a
    /// moment before it lands, and just landed. Beside the boards a line to a move that something may be wrong with
    /// (<c>!</c>): its user or its target out of the picture's middle or not drawn as it lands, or none of its effect in its
    /// shape. <c>LIVE_TURNED=1</c> has the trainer walk round the foe first, so that nothing stands along the arena's own ways;
    /// <c>LIVE_FOE=1</c> has the foe use the moves, on the player's own.
    /// </summary>
    void LiveMoveBoards(string[] asked)
    {
        var moves = (asked.Length > 0 ? asked.Select(m => MoveDatabase.Get(m) ?? throw new ArgumentException($"no move called {m}")) : MoveDatabase.GetAll().Where(Live.LiveMoves.Has)).ToList();
        bool turned = Environment.GetEnvironmentVariable("LIVE_TURNED") == "1", theirs = Environment.GetEnvironmentVariable("LIVE_FOE") == "1";
        const int cw = 480, ch = 270, bar = 34, perBoard = 12, wide = cw * 3 + 20;
        // The middle of the picture, where the two stand
        var middle = new Rectangle(440, 130, 1040, 585);
        Console.WriteLine($"  {moves.Count} moves on the clock");
        for (int page = 0; page * perBoard < moves.Count; page++)
        {
            string name = $"lm_{page:00}";
            if (!Wanted(name)) continue;
            var some = moves.Skip(page * perBoard).Take(perBoard).ToList();
            var board = Raylib.GenImageColor(wide * 2 + 10, (ch + bar + 6) * 6 + 10, new Color(24, 26, 34, 255));
            for (int i = 0; i < some.Count; i++)
            {
                var move = some[i];
                var row = Live.LiveMoves.For(move);
                int x = 10 + i % 2 * wide, y = 10 + i / 2 * (ch + bar + 6);
                // (one that what is thrown at it hurts: a landing on an immune one is a puff)
                var struck = LiveMade(move.Type == PokemonType.Psychic ? "Machamp" : "Pangoro", 60, 31, "Splash");
                var user = LiveMade("Lucario", 30, 32, move.Name);
                var b = LiveBegin(new[] { theirs ? struck : user }, theirs ? user : struck, null, 7, BattleArena.City, alone: !theirs);
                int tells = turned ? 75 : 0;
                b.LiveHands = c =>
                {
                    if (c.Tick >= tells) return !theirs && c.MyBody.Act == null && c.MyBody.Ordered == 0 && c.Tick < tells + 60 && c.ReadyAt(c.Core.At(Live.LiveBattle.Mine).Pokemon!, 0) <= c.Tick ? new Live.LiveInput { Move = 1 } : default;
                    var way = c.Trainer.At.WayTo(c.FoeBody.At, c.Trainer.Facing);
                    return new Live.LiveInput { StickX = (sbyte)(-way.Z / 10), StickZ = (sbyte)(way.X / 10) };
                };
                Skip(BattleEngine.LiveOpening);
                Live.LiveAct act = null;
                int cell = 0;
                string wrong = "";
                // (a frame to a tick's half: the first is drawn as the effect sets off, a third of a second before the landing)
                for (int frame = 0; frame < 60 * 12 && cell < 3; frame++)
                {
                    FrameClock.Fixed = ++tick / 60.0;
                    engine.Update(1f / 60f);
                    act ??= theirs ? b.Clock.FoeBody.Act : b.Clock.MyBody.Act;
                    if (act == null) continue;
                    int due = act.LandsAt + (cell switch { 0 => -Math.Min(7, Math.Max(1, act.Shape.WindUp + act.Shape.Travel - 1)), 1 => -2, _ => 3 });
                    if (b.Clock.Tick < due) continue;
                    Cell(x + cell++ * (cw + 4), y);
                    if (cell == 3) wrong = LiveWrongs(b, act);
                }
                if (cell < 3) wrong += " never landed";
                Raylib.ImageDrawText(ref board, $"{move.Name}: {row.Shape} {row.Reach / 100.0:0.0} by {row.Half / 100.0:0.0} m, {(row.Gathers + row.WindUp + row.Travel) / 30.0:0.0} s{(row.Follows ? ", follows" : "")}{(row.Carries ? ", carries" : "")}{(wrong.Length > 0 ? "  !" + wrong : "")}", x + 4, y + 6, 24, Color.White);
                if (wrong.Length > 0) Console.WriteLine($"  ! {name} {move.Name}:{wrong}");
                game.State = GameState.Overworld;
            }
            Save(board, name);

            void Cell(int x, int y)
            {
                var img = Capture();
                float by = img.Width / 1920f;
                Raylib.ImageCrop(ref img, new Rectangle(middle.X * by, middle.Y * by, middle.Width * by, middle.Height * by));
                Raylib.ImageResize(ref img, cw, ch);
                Raylib.ImageDraw(ref board, img, new Rectangle(0, 0, cw, ch), new Rectangle(x, y + bar, cw, ch), Color.White);
                Raylib.UnloadImage(img);
            }
        }
    }

    /// <summary>What of a move that has just landed looks wrong by the numbers: whoever isn't to be seen, an effect that isn't where the move is.</summary>
    string LiveWrongs(BattleEngine b, Live.LiveAct act)
    {
        string wrong = "";
        var view = b.Live;
        bool theirs = act == b.Clock.FoeBody.Act || Environment.GetEnvironmentVariable("LIVE_FOE") == "1";
        var user = b.Anim[theirs ? BattleSide.Enemy : BattleSide.Player, 0];
        // (one its move costs its life, or takes out, isn't there to see)
        if (user.Away) wrong += " user out of sight";
        var spot = act.Shape.Shape == Live.LiveShape.Self ? view.At(theirs ? LiveWho.Foe : LiveWho.Mine) : act.Shape.Shape == Live.LiveShape.Round ? Live.LiveView.Metres(act.From) : view.SpotOf(act);
        float reach = act.Shape.Shape switch { Live.LiveShape.Circle or Live.LiveShape.Round => act.Shape.Half / 100f, Live.LiveShape.Self => 1.2f, _ => 1.3f };
        var pieces = game.BattleRenderer.Effects.Quads.Select(q => q.Center).Concat(game.BattleRenderer.Effects.Ribbons.SelectMany(r => r.Points)).ToList();
        bool Near(Vector3 p, float r) => new Vector2(p.X - spot.X, p.Z - spot.Z).Length() <= r;
        int there = pieces.Count(p => Near(p, reach) && p.Y is > -0.3f and < 3f);
        if (pieces.Count == 0) wrong += " no effect";
        else if (there < 3) wrong += $" {there} of {pieces.Count} pieces in its shape";
        return wrong;
    }
}
