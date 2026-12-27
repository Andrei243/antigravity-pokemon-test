using Live = PokemonPlatinumEngine.Battle.Live;

partial class Harness
{
    /// <summary>
    /// Plan 49 · LB5 (not part of <c>all</c>): the Lumiose era fought in real time, by the region's word and the options'
    /// BATTLES row, played by <see cref="Live.LivePilot"/> through the game's own Update and Draw. A new game begun there
    /// and welcomed at Hotel Z; Wild Zone 1's own Pokémon walked into (<c>le10</c>, <c>le11</c>); the Rogue Mega Absol, whose
    /// field fight with balms is left out (<c>le20</c> to <c>le24</c>); a challenger of the Royale by night, with the card's
    /// panel (<c>le30</c> to <c>le33</c>); the Mega gauge from empty through a Mega Evolution and a move at full force to its
    /// end (<c>le40</c> to <c>le48</c>); and the Controls page, the help's controls and the BATTLES row (<c>le50</c> to
    /// <c>le53</c>). <c>LIVE_PART=zone|rogue|royale|gauge|pages</c> runs one. It prints what each left behind, and a line
    /// that begins with <c>!!</c> is something that never happened.
    /// </summary>
    public void LiveEraMode()
    {
        string part = Environment.GetEnvironmentVariable("LIVE_PART") ?? "";
        engine.Settings.Battles = BattlesChoice.AsTheRegion;
        engine.Settings.WildInSight = false;
        engine.ApplySettings(window: false);
        if (part is "" or "zone" or "rogue" or "royale") LiveEraStory(part);
        if (part is "" or "gauge") LiveGaugeShots();
        if (part is "" or "pages") LivePageShots();
    }

    /// <summary>Reads on whatever is said and answers yes, until something is so.</summary>
    bool LiveReadOn(Func<bool> until, int most = 3600)
    {
        for (int i = 0; i < most; i++)
        {
            if (until()) return true;
            if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
            else if (game.Dialogue.IsActive && game.Dialogue.IsCurrentLineComplete && !game.Dialogue.IsQuestion) { game.Dialogue.Advance(); Frames(2); }
            else Frames(1);
        }
        return until();
    }

    /// <summary>A battle the game has just begun, played to its end by the pilot, or a line saying that it isn't in real time.</summary>
    bool LivePlayed(string what, uint pilot, List<(string Name, Func<BattleEngine, bool> When)> moments)
    {
        if (!LiveReadOn(() => game.State == GameState.Battle && game.Battle != null)) { Console.WriteLine($"  !! never happened: {what}"); return false; }
        var fight = game.Battle;
        if (!fight.OnTheClock) { Console.WriteLine($"  !! {what} is a battle of turns"); return false; }
        LivePlay(fight, pilot, moments);
        return true;
    }

    void LiveEraStory(string part)
    {
        var story = game.Story;
        engine.NewGameRegion = "Lumiose";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        Frames(30);
        LiveReadOn(() => game.State == GameState.StarterSelect);
        if (game.State == GameState.StarterSelect)
        {
            var choice = game.StarterSelect;
            choice.SelectedIndex = 0;
            choice.Confirm();
            choice.Move(1);
            Frames(20);
            InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null);
        }
        else Console.WriteLine("  !! never happened: the choice of three");
        LiveReadOn(() => !engine.ScriptRunning && !game.Dialogue.IsActive && game.State == GameState.Overworld);
        Console.WriteLine($"welcomed: VAR_ZA_STORY {story.Var("VAR_ZA_STORY")}, zone 1 open {story.Has("FLAG_ZA_WILD_ZONE_1_OPEN")}, "
            + $"{string.Join(", ", game.Party.Members.Select(p => $"{p.Species.Name} {p.Level}"))}; battles {engine.BattlesHere}");
        // Company for what follows: a starter fresh from the hotel would lose to the rogue
        game.Party.Add(LiveMade("Lucario", 30, 41, "Aura Sphere", "Metal Claw", "Quick Attack", "Swords Dance"));
        game.Party.Add(LiveMade("Talonflame", 30, 42, "Flame Charge", "Aerial Ace", "Steel Wing", "Roost"));

        if (part is "" or "zone") LiveZone();
        if (part is "" or "rogue") LiveRogue();
        if (part is "" or "royale") LiveRoyale();
    }

    void LiveZone()
    {
        At("LumioseZA", 140, 131, Direction.Right);
        // Until one of the zone's own stands in sight, and then up to it on foot
        for (int f = 0; f < 3600 && game.WildInSight.All.Count == 0; f += 30) Frames(30);
        game.LocationSign.Hide();
        Shot("le10_zone_1");
        Console.WriteLine($"le10: {game.WildInSight.All.Count} wild in sight");
        for (int f = 0; f < 60 * 40 && game.State == GameState.Overworld; f++)
        {
            var near = game.WildInSight.All.Select(w => w.Body).OrderBy(w => Math.Abs(w.GridX - game.Player.GridX) + Math.Abs(w.GridY - game.Player.GridY)).FirstOrDefault();
            if (near != null)
            {
                int dx = near.GridX - game.Player.GridX, dy = near.GridY - game.Player.GridY;
                engine.Steering = (Math.Abs(dx) >= Math.Abs(dy) ? dx > 0 ? Direction.Right : Direction.Left : dy > 0 ? Direction.Down : Direction.Up, false);
            }
            Frames(1);
        }
        engine.Steering = null;
        LivePlayed("a wild Pokémon walked into", 7, new()
        {
            ("le11_zone_ready", x => x.LiveFighting && x.Clock.Tick > 3),
            ("le12_zone_windup", x => Mid(x.Live, BattleSide.Player, 0.5f, 0.8f))
        });
        LiveReadOn(() => !engine.ScriptRunning && game.State == GameState.Overworld);
        Console.WriteLine($"back in the field: {string.Join(", ", game.Party.Members.Select(p => $"{p.Species.Name} {p.Level} {p.CurrentHP}/{p.MaxHP}"))}");
        game.Party.HealAll();
    }

    void LiveRogue()
    {
        var story = game.Story;
        var absol = MapDatabase.Get("LumioseZA").Everyone.First(n => n.Script == "RogueAbsol");
        At("LumioseZA", absol.GridX - 1, absol.GridY, Direction.Right);
        Frames(30);
        game.Interact();
        LivePlayed("the Rogue Mega Absol", 11, new()
        {
            ("le20_rogue_opening", x => x.Anim.Time > 0.6f),
            ("le21_rogue_mega", x => x.Anim.Cues.Any(c => c.Kind == CueKind.Mega && c.Age > 0.5f)),
            ("le22_rogue_ready", x => x.LiveFighting && x.Clock.Tick > 3),
            ("le23_rogue_windup", x => Mid(x.Live, BattleSide.Enemy, 0.5f, 0.8f)),
            ("le24_rogue_over", x => x.Clock.IsOver)
        });
        Console.WriteLine($"a field fight began: {game.Noble != null}");
        LiveReadOn(() => !engine.ScriptRunning && !game.Dialogue.IsActive && game.State == GameState.Overworld);
        Console.WriteLine($"after the rogue: calmed {story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED")}, zone 2 open {story.Has("FLAG_ZA_WILD_ZONE_2_OPEN")}, "
            + $"Absolite x{game.Bag.GetQuantity(ItemDatabase.Get("Absolite")!)}");
        game.Party.HealAll();
    }

    void LiveRoyale()
    {
        var story = game.Story;
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        // A night whose card is the quick win's
        while (Royale.CardOf(Royale.NightOf(GameClock.Moment)) != RoyaleCard.WithinThreeTurns) GameClock.FixedDate = GameClock.Today.AddDays(1);
        At(Royale.MapName, 64, 109, Direction.Up);
        Frames(240);
        game.LocationSign.Hide();
        Frames(2);
        Shot("le30_royale_card");
        Console.WriteLine($"le30: {engine.RoyalePanelNow()}");
        var slot = MapDatabase.Get(Royale.MapName).Everyone.First(n => n.Key == "royale_vert_1");
        var (dx, dy) = slot.Facing switch { Direction.Left => (-1, 0), Direction.Right => (1, 0), Direction.Up => (0, -1), _ => (0, 1) };
        At(Royale.MapName, slot.GridX + dx, slot.GridY + dy, slot.Facing switch { Direction.Left => Direction.Right, Direction.Right => Direction.Left, Direction.Up => Direction.Down, _ => Direction.Up });
        Frames(10);
        game.Interact();
        LivePlayed("a challenger of the Royale", 13, new()
        {
            ("le31_royale_ready", x => x.LiveFighting && x.Clock.Tick > 3),
            ("le32_royale_landing", x => JustLanded(x, BattleSide.Player))
        });
        LiveReadOn(() => !engine.ScriptRunning && !game.Dialogue.IsActive && game.State == GameState.Overworld);
        Frames(20);
        Shot("le33_royale_points");
        Console.WriteLine($"after the challenger: points {story.Var(Royale.PointsVar)} (its tier's, and {Royale.CardBonus} more for the card)");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
    }

    /// <summary>The gauge, in a battle of the harness's own: filled by landings, a Mega Evolution, a move at full force, and what is left run out.</summary>
    void LiveGaugeShots()
    {
        game.State = GameState.Overworld;
        var lucario = LiveMade("Lucario", 50, 51, "Aura Sphere", "Metal Claw", "Bone Rush", "Swords Dance");
        lucario.HeldItem = ItemDatabase.Get("Lucarionite");
        foreach (var m in lucario.Moves.Take(2)) m.Mastered = true;
        // Somebody it can go on hitting for the length of a gauge
        var b = LiveBegin(new[] { lucario }, LiveMade("Snorlax", 100, 52, "Splash"), null, 21, BattleArena.City, alone: true, bag: BattleCore.KeyStoneItem);
        var landings = new Live.LivePilot(17);
        // The pilot's hands, its own use of the gauge aside: what is pressed is what is shot
        bool arms = false, rests = false;
        b.LiveHands = x =>
        {
            var plays = rests ? new Live.LiveInput { Gauge = arms } : landings.Play(x) with { Gauge = arms };
            arms = false;
            return plays;
        };
        void Wait(string shot, Func<bool> when, Action then = null)
        {
            for (int i = 0; i < 60 * 60 && !b.IsBattleOver; i++)
            {
                if (when())
                {
                    Shot(shot);
                    var gauge = b.Clock.GaugeOf(Live.LiveBattle.Mine);
                    Console.WriteLine($"  {shot}: tick {b.Clock.Tick}, gauge {gauge?.Filled} of {Live.LiveNumbers.GaugeFull}, armed {b.Clock.Armed}, {b.PlayerPokemon.ModelName}");
                    then?.Invoke();
                    return;
                }
                Frames(1);
            }
            Console.WriteLine($"  !! {shot} never came");
        }
        Live.LiveGauge Mine() => b.Clock.GaugeOf(Live.LiveBattle.Mine)!;
        Wait("le40_gauge_empty", () => b.LiveFighting && b.Clock.Tick > 3);
        Wait("le41_gauge_filling", () => Mine().Share is > 0.35f and < 0.9f);
        Wait("le42_gauge_full", () => Mine().IsFull, () =>
        {
            // The same as a pad's player sees it: the bag has no button of its own there
            InputManager.LastDevice = InputDevice.Pad;
            Frames(1);
            Shot("le42p_gauge_full_pad");
            InputManager.LastDevice = InputDevice.Keyboard;
            arms = true;
        });
        Wait("le43_mega_armed", () => b.Clock.Armed == Live.LivePower.Mega);
        Wait("le44_mega_evolving", () => b.Anim.Cues.Any(c => c.Kind == CueKind.Mega && c.Age > 0.7f));
        Wait("le45_mega", () => Mine().Mega != null && b.LiveFighting && Mine().Share < 0.95f, () => arms = true);
        Wait("le46_force_armed", () => b.Clock.Armed == Live.LivePower.Force);
        Wait("le47_force", () => b.Live.ActOf(LiveWho.Mine) is { Force: true } && Mid(b.Live, BattleSide.Player, 0.5f, 0.9f), () => rests = true);
        Wait("le48_mega_over", () => Mine().Mega == null && Mine().Filled < 40);
        game.State = GameState.Overworld;
    }

    void LivePageShots()
    {
        game.State = GameState.Options;
        var options = game.Options;
        options.Open();
        options.Select(OptionRow.Battles);
        Frames(30);
        Shot("le50_battles_row");
        OptionsScreen.Change(engine.Settings, OptionRow.Battles, 1);
        Frames(10);
        Shot("le50b_battles_row_turns");
        OptionsScreen.Change(engine.Settings, OptionRow.Battles, 1);
        options.Select(OptionRow.Controls);
        options.Confirm(engine.Settings);
        for (int i = 0; i < Array.IndexOf(ControlsScreen.Actions, GameAction.LiveMove1); i++) options.Controls.Move(1);
        Frames(20);
        Shot("le51_controls");
        for (int i = 0; i < 6; i++) options.Controls.Move(1);
        Frames(10);
        Shot("le52_controls_end");
        options.Controls.Close();
        options.Help.Open();
        for (int up = 0; up < 20 && !options.Help.OnTabs; up++) options.Help.Move(0, -1);
        for (int page = 0; page < 6 && options.Help.Page != HelpPage.Controls; page++) options.Help.Move(1, 0);
        Frames(30);
        Shot("le53_help_controls");
        options.Help.Close();
        game.State = GameState.Overworld;
    }
}
