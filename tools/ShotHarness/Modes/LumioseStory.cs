partial class Harness
{
    /// <summary>
    /// The Lumiose era's story to its end (plan 23 · Z24; the <c>zastory</c> mode, not part of <c>all</c>): a new game of the
    /// era with the welcome's work set by hand and the Royale's rank at V. Hotel Z's lobby telling the second chapter
    /// (<c>wz40_chapter_two</c>), the Rogue Mega Malamar in Wild Zone 6 (<c>wz41_rogue_malamar</c>), its question
    /// (<c>wz42_rogue_malamar_ask</c>), its battle at the menu (<c>wz43_rogue_malamar_battle</c>), the stone it left
    /// (<c>wz44_rogue_malamar_stone</c>), the Trainer Card's front with the rank in the badges' place
    /// (<c>wz45_card_royale_rank</c>), the start menu's next step (<c>wz46_next_step_climb</c>); then at rank B with a ticket,
    /// the judge putting the last match off while the Dragonite runs loose (<c>wz47_judge_waits</c>), the Dragonite calmed by
    /// hand and the last match's line and battle (<c>wz48_promotion_a</c>, <c>wz49_promotion_a_battle</c>), the tower lit
    /// at the era's end (<c>wz50_tower_lights</c>), Zéphyrine's word (<c>wz51_era_end</c>) and the card at rank A after it
    /// (<c>wz52_card_rank_a</c>). It prints the story's count, the rank, the flags and the objective at each.
    /// </summary>
    public void LumioseStoryMode()
    {
        var story = game.Story;
        DialogueManager Box() => game.Dialogue;
        engine.Settings.WildInSight = false;
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.Settings.BattleStyle = BattleStyle.Set;
        engine.ApplySettings(window: false);
        engine.NewGameRegion = "Lumiose";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        for (int k = 0; k < 6; k++) game.Party.Add(new Pokemon(PokemonDatabase.Get(k == 0 ? "Chikorita" : "Arceus")!, k == 0 ? 40 : 100));
        story.SetVar("VAR_ZA_STORY", 1);
        story.Set("FLAG_ZA_STORY_BEGUN");
        story.SetVar(Royale.RankVar, 4);
        game.LocationSign.Hide();
        void Tell(string shot) => Console.WriteLine($"{shot}: story {story.Var("VAR_ZA_STORY")}, rank {Royale.Letter(story.Var(Royale.RankVar))}, "
            + $"ticket {story.Var(Royale.TicketVar)}, era over {story.Has("LumioseHallOfFame")}, objective {Objectives.Current(story, RegionDatabase.Lumiose)?.Name}"
            + (Box().IsActive ? $", \"{Box().VisibleText}\"" : ""));

        bool WaitFor(Func<bool> until, int frames = 900)
        {
            for (int i = 0; i < frames; i++)
            {
                if (until()) return true;
                if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
                else if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
                else Frames(1);
            }
            Console.WriteLine("  !! never came");
            return false;
        }
        bool Says(string words) => Box().IsActive && Box().IsCurrentLineComplete && Box().VisibleText.Contains(words);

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
                        if (lead != null) { lead.CurrentHP = lead.MaxHP; foreach (var m in lead.Moves) m.CurrentPP = m.MaxPP; }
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

        void Card(string shot)
        {
            game.State = GameState.Overworld;
            game.ChooseFromStartMenu(StartMenuChoice.Trainer);
            Frames(40);
            Shot(shot);
            game.TrainerCard.Close();
            Frames(10);
        }

        // ---- The second chapter, told in Hotel Z's lobby at rank V
        At("LumioseZA_HotelZ", 6, 9, Direction.Up);
        game.ArriveOnMap();
        WaitFor(() => Says("Rank V"));
        Frames(20);
        Shot("wz40_chapter_two");
        Tell("wz40");
        PlayOn();

        // ---- The Rogue Mega Malamar in Wild Zone 6
        story.Set("FLAG_ZA_WILD_ZONE_6_OPEN");
        var city = MapDatabase.Get(Royale.MapName);
        var malamar = city.Everyone.First(n => n.Key == "rogue_malamar");
        At(Royale.MapName, malamar.GridX, malamar.GridY + 3, Direction.Up);
        Frames(120);
        game.LocationSign.Hide();
        Frames(2);
        Shot("wz41_rogue_malamar");
        Console.WriteLine($"wz41: Malamar on the map {city.NPCs.Contains(malamar)} at {malamar.GridX},{malamar.GridY}");
        At(Royale.MapName, malamar.GridX, malamar.GridY + 1, Direction.Up);
        Frames(10);
        game.Interact();
        for (int i = 0; i < 600 && !engine.Choice.IsOpen; i++)
        {
            if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
            else Frames(1);
        }
        Frames(20);
        Shot("wz42_rogue_malamar_ask");
        Tell("wz42");
        PlayOn(() => Shot("wz43_rogue_malamar_battle"));
        Frames(20);
        game.LocationSign.Hide();
        Shot("wz44_rogue_malamar_stone");
        Console.WriteLine($"wz44: calmed {story.Has("FLAG_ZA_ROGUE_MALAMAR_CALMED")}, Malamarite {game.Bag.GetQuantity(ItemDatabase.Get("Malamarite")!)}");
        Tell("wz44");

        story.SetVar(Royale.PointsVar, 80);
        Card("wz45_card_royale_rank");
        game.StartMenu.Open();
        Frames(40);
        Shot("wz46_next_step_climb");
        game.StartMenu.Hide();
        Frames(10);

        // ---- The last match: put off while the Dragonite runs loose, then fought, and the era's end
        story.SetVar(Royale.RankVar, 24);
        story.SetVar(Royale.TicketVar, 1);
        story.SetVar("VAR_ZA_STORY", 5);
        var judge = city.Everyone.First(n => n.Key == "judge");
        At(Royale.MapName, judge.GridX + 1, judge.GridY, Direction.Left);
        Frames(10);
        game.Interact();
        WaitFor(() => Says("Rogue Mega"));
        Frames(20);
        Shot("wz47_judge_waits");
        Tell("wz47");
        PlayOn();

        story.Set("FLAG_ZA_ROGUE_DRAGONITE_CALMED");
        game.Party.Members.RemoveAt(0); // the last match is fought by the five Arceus
        At(Royale.MapName, judge.GridX + 1, judge.GridY, Direction.Left);
        Frames(10);
        game.Interact();
        WaitFor(() => Says("Aurélien"));
        Frames(20);
        Shot("wz48_promotion_a");
        Tell("wz48");
        bool lit = false, zephyrine = false, told = false;
        for (int i = 0; i < 30000; i++)
        {
            if (game.State == GameState.Battle)
            {
                var fight = game.Battle;
                if (fight.IsBattleOver) { if (!told) { Console.WriteLine($"last match: {fight.Result}"); told = true; } Confirm(fight); Skip(0.5); continue; }
                if (fight.HUD.MenuState == BattleMenuState.Main)
                {
                    if (i < 6000 && !lit) { Frames(20); Shot("wz49_promotion_a_battle"); lit = true; }
                    foreach (var slot in fight.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                    if (fight.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                    var lead = fight.PlayerPokemon;
                    if (lead != null) { lead.CurrentHP = lead.MaxHP; foreach (var m in lead.Moves) m.CurrentPP = m.MaxPP; }
                    fight.SelectMainMenuOption(0);
                    fight.SelectMove(lead == null ? 0 : Math.Max(0, lead.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status && m.Data.Power > 0)));
                }
                else Confirm(fight);
                Skip(0.5);
                continue;
            }
            if (Says("tower lit up")) { Frames(20); Shot("wz50_tower_lights"); Tell("wz50"); Box().Advance(); Frames(2); continue; }
            if (!zephyrine && Says("since I was a girl")) { Frames(20); Shot("wz51_era_end"); Tell("wz51"); zephyrine = true; Box().Advance(); Frames(2); continue; }
            if (!engine.ScriptRunning && !Box().IsActive && game.State == GameState.Overworld) break;
            if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
            else if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
            else Frames(1);
        }
        Tell("after the end");
        Card("wz52_card_rank_a");
    }
}
