partial class Harness
{
    /// <summary>
    /// The Z-A Royale (plan 23 · Z23; the <c>royale</c> mode, not part of <c>all</c>): a new game of the Lumiose era begun
    /// with the welcome's work set by hand (a Chikorita, <c>VAR_ZA_STORY</c> 1) and the hour made night. Vert's plaza with
    /// the night's two challengers (<c>wz30_royale_zone_night</c>), one spoken to and its line (<c>wz31_royale_challenge</c>),
    /// its battle at the menu (<c>wz31b_royale_battle</c>), the panel with the points after the win
    /// (<c>wz32_royale_panel</c>); then the night's other challengers beaten in turn until the ticket is earned (on the
    /// harness's night, 2026-06-01, the second win in Vert does it: 30 and 20 for the card twice), a night on only if the points
    /// fall short, the judge in Centrico (<c>wz33_royale_promotion</c>), his match at its menu (<c>wz33c_royale_promotion_battle</c>)
    /// and rank Y on the panel (<c>wz33b_royale_rank_y</c>). It prints each night's draw, so two runs can be held to meet the same challengers.
    /// The names are this mode's own: <c>wildzones</c>' <c>wz30</c> to <c>wz3f</c> are others, so the two are shot into
    /// folders of their own.
    /// </summary>
    public void LumioseRoyaleMode()
    {
        var story = game.Story;
        DialogueManager Box() => game.Dialogue;
        engine.Settings.WildInSight = false;
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        engine.NewGameRegion = "Lumiose";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Chikorita")!, 32));
        story.SetVar("VAR_ZA_STORY", 1);
        story.Set("FLAG_ZA_STORY_BEGUN");
        game.LocationSign.Hide();

        var city = MapDatabase.Get(Royale.MapName);
        List<NPC> Slots() => city.Everyone.Where(n => n.Script == "RoyaleChallenger").ToList();
        void TellTheNight()
        {
            var night = Royale.NightOf(GameClock.Moment);
            Console.WriteLine($"night of {night:yyyy-MM-dd}, rank {Royale.Letter(story.Var(Royale.RankVar))}, card {Royale.CardOf(night)}: "
                + string.Join(", ", Slots().Select(n => $"{n.Key}={n.TrainerData?.Id} {n.TrainerData?.Name} "
                    + $"({string.Join("/", n.TrainerData?.Party.Members.Select(p => $"{p.Species.Name} {p.Level}") ?? Enumerable.Empty<string>())})")));
        }

        // Read on through whatever a script says and asks, and win whatever battle it starts, until the field is the player's
        void PlayOn(Action? atTheMenu = null)
        {
            bool shot = false;
            for (int i = 0; i < 9000; i++)
            {
                if (game.State == GameState.Battle)
                {
                    var fight = game.Battle;
                    if (fight.IsBattleOver) { Confirm(fight); Skip(0.5); continue; }
                    if (fight.HUD.MenuState == BattleMenuState.Main)
                    {
                        if (!shot && atTheMenu != null) { Frames(20); atTheMenu(); }
                        shot = true;
                        foreach (var slot in fight.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                        if (fight.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                        var lead = fight.PlayerPokemon;
                        if (lead != null) lead.CurrentHP = lead.MaxHP;
                        fight.SelectMainMenuOption(0);
                        int hurts = lead == null ? 0 : Math.Max(0, lead.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status && m.Data.Power > 0));
                        fight.SelectMove(hurts);
                    }
                    else Confirm(fight);
                    Skip(0.5);
                    continue;
                }
                if (!engine.ScriptRunning && !Box().IsActive && game.State == GameState.Overworld) return;
                if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
                else if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
                else Frames(1);
            }
            Console.WriteLine("  !! the script never ended");
        }

        void Challenge(NPC slot)
        {
            var (dx, dy) = slot.Facing switch { Direction.Left => (-1, 0), Direction.Right => (1, 0), Direction.Up => (0, -1), _ => (0, 1) };
            var back = slot.Facing switch { Direction.Left => Direction.Right, Direction.Right => Direction.Left, Direction.Up => Direction.Down, _ => Direction.Up };
            At(Royale.MapName, slot.GridX + dx, slot.GridY + dy, back);
            Frames(10);
            game.Interact();
        }

        // Vert at night, from below its plaza, out of both challengers' sight
        At(Royale.MapName, 64, 109, Direction.Up);
        Frames(240);
        game.LocationSign.Hide();
        Frames(2);
        TellTheNight();
        Shot("wz30_royale_zone_night");
        Console.WriteLine($"wz30: night flag {story.Has(Royale.NightFlag)}, standing {Slots().Count(n => city.NPCs.Contains(n))} of {Slots().Count}, panel {engine.RoyalePanelNow()}");

        var first = Slots().First(n => n.Key == "royale_vert_1");
        Challenge(first);
        for (int i = 0; i < 240 && !(Box().IsActive && Box().IsCurrentLineComplete); i++) Frames(1);
        Frames(20);
        Shot("wz31_royale_challenge");
        Console.WriteLine($"wz31: \"{Box().VisibleText}\"");
        PlayOn(() => Shot("wz31b_royale_battle"));
        Frames(30);
        game.LocationSign.Hide();
        Shot("wz32_royale_panel");
        Console.WriteLine($"wz32: points {story.Var(Royale.PointsVar)}, ticket {story.Var(Royale.TicketVar)}, {first.TrainerData?.Id} battled {first.HasBattled}");

        // Every challenger of the night, and nights on until the ticket is earned
        for (int nights = 0; nights < 6 && story.Var(Royale.TicketVar) == 0; nights++)
        {
            if (nights > 0)
            {
                GameClock.FixedDate = GameClock.FixedDate!.Value.AddDays(1);
                Frames(3);
                TellTheNight();
            }
            foreach (var slot in Slots())
            {
                if (slot.HasBattled || story.Var(Royale.TicketVar) != 0) continue;
                Challenge(slot);
                PlayOn();
                Console.WriteLine($"  beat {slot.TrainerData?.Id}: points {story.Var(Royale.PointsVar)}, ticket {story.Var(Royale.TicketVar)}");
            }
        }

        // The judge in Centrico, the ticket handed over and his match
        var judge = city.Everyone.First(n => n.Key == "judge");
        At(Royale.MapName, judge.GridX + 1, judge.GridY, Direction.Left);
        Frames(10);
        game.Interact();
        for (int i = 0; i < 600; i++)
        {
            if (Box().IsActive && Box().IsCurrentLineComplete && Box().VisibleText.Contains("Corentin")) break;
            if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
            else Frames(1);
        }
        Frames(20);
        Shot("wz33_royale_promotion");
        Console.WriteLine($"wz33: \"{Box().VisibleText}\"");
        PlayOn(() => Shot("wz33c_royale_promotion_battle"));
        Console.WriteLine($"after the judge: rank {Royale.Letter(story.Var(Royale.RankVar))}, points {story.Var(Royale.PointsVar)}, ticket {story.Var(Royale.TicketVar)}");
        At(Royale.MapName, 64, 109, Direction.Up);
        Frames(120);
        game.LocationSign.Hide();
        Frames(2);
        TellTheNight();
        Shot("wz33b_royale_rank_y");
        Console.WriteLine($"wz33b: panel {engine.RoyalePanelNow()}");
    }
}
