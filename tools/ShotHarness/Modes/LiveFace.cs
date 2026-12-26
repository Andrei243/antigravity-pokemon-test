using Live = PokemonPlatinumEngine.Battle.Live;

partial class Harness
{
    // ---------------------------------------------------------------- plan 49 · LB4, the face of a battle in real time

    /// <summary>
    /// Plan 49 · LB4 (not part of <c>all</c>; nothing in the game starts such a battle yet): a battle in real time through
    /// the game's own Update and Draw, played to its end by <see cref="Live.LivePilot"/>. A wild Pikachu against the era's
    /// Chikorita (<c>lv0*</c>: the opening, a wind-up of each side's, a landing, a side-step, the rings, the trainer hit, a
    /// faint, the end) and a trainer of three (<c>lv1*</c>: both trainers, a Pokémon called back, one coming in); the wide
    /// arena of every kind of ground from over it and from the camera, by day and four after dark (<c>lv2*</c>); weather,
    /// a side's hazards and screens and a terrain on it (<c>lv3*</c>). <c>LIVE_PART=wild|trainer|arenas|field</c> runs one.
    /// <c>live moves [move ...]</c> makes boards of the era's moves from the camera instead, ten to a board, each winding up
    /// and just landed beside its shape (<c>lm_NN</c>; plan 49 · LB4's second session looks at them all).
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

    BattleEngine LiveBegin(Pokemon[] team, Pokemon wild, Trainer trainer, uint seed, BattleArena arena, bool alone = false, BattleConditions conditions = null)
    {
        var party = new Party();
        foreach (var p in team) party.Add(p);
        var battle = new BattleEngine(new BattleSetup
        {
            PlayerParty = party, Inventory = new Inventory(), Pokedex = new Pokedex(), Rules = Ruleset.Modern, Random = new BattleRandom(seed),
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

    // ---------------------------------------------------------------- boards of moves

    void LiveMoveBoards(string[] asked)
    {
        var moves = (asked.Length > 0 ? asked.Select(m => MoveDatabase.Get(m) ?? throw new ArgumentException($"no move called {m}")) : MoveDatabase.GetAll().Where(Live.LiveMoves.Has)).ToList();
        const int cw = 640, ch = 360, bar = 40, perBoard = 10;
        Console.WriteLine($"  {moves.Count} moves on the clock");
        for (int page = 0; page * perBoard < moves.Count; page++)
        {
            string name = $"lm_{page:00}";
            if (!Wanted(name)) continue;
            var some = moves.Skip(page * perBoard).Take(perBoard).ToList();
            var board = Raylib.GenImageColor(cw * 4 + 50, (ch + bar + 10) * 5 + 10, new Color(24, 26, 34, 255));
            for (int i = 0; i < some.Count; i++)
            {
                var move = some[i];
                var row = Live.LiveMoves.For(move);
                int x = 10 + i % 2 * (2 * cw + 20), y = 10 + i / 2 * (ch + bar + 10);
                var foe = LiveMade("Pangoro", 60, 31, "Splash");
                var b = LiveBegin(new[] { LiveMade("Lucario", 30, 32, move.Name) }, foe, null, 7, BattleArena.City, alone: true);
                b.LiveHands = c => c.Tick == 0 ? new Live.LiveInput { Move = 1 } : default;
                Skip(BattleEngine.LiveOpening);
                Live.LiveAct act = null;
                bool wound = false, landed = false;
                for (int frame = 0; frame < 60 * 9 && !landed; frame++)
                {
                    FrameClock.Fixed = ++tick / 60.0;
                    engine.Update(1f / 60f);
                    act ??= b.Clock.MyBody.Act;
                    if (act == null) continue;
                    if (!wound && b.Clock.Tick >= act.LandsAt - Math.Max(1, act.Shape.WindUp / 3)) { wound = true; Cell(x, y); }
                    else if (b.Clock.Tick >= act.LandsAt + 3) { landed = true; Cell(x + cw + 5, y); }
                }
                string told = $"{move.Name}: {row.Shape} {row.Reach / 100.0:0.0} by {row.Half / 100.0:0.0} m, {(row.Gathers + row.WindUp + row.Travel) / 30.0:0.0} s{(row.Follows ? ", follows" : "")}{(row.Carries ? ", carries" : "")}{(landed ? "" : "  !! never landed")}";
                Raylib.ImageDrawText(ref board, told, x + 4, y + 6, 30, Color.White);
                if (!landed) Console.WriteLine($"  !! {move.Name} never landed");
                game.State = GameState.Overworld;
            }
            Save(board, name);

            void Cell(int x, int y)
            {
                var img = Capture();
                Raylib.ImageResize(ref img, cw, ch);
                Raylib.ImageDraw(ref board, img, new Rectangle(0, 0, cw, ch), new Rectangle(x, y + bar, cw, ch), Color.White);
                Raylib.UnloadImage(img);
            }
        }
    }
}
