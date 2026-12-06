partial class Harness
{
    /// <summary>
    /// The Lumiose era's first four Wild Zones and its Rogue Mega Absol (plan 23 · Z22; the <c>wildzones</c> mode, not part
    /// of <c>all</c>): a new game begun there with the welcome's work set by hand (a Chikorita, <c>VAR_ZA_STORY</c> 1, the
    /// first zone open), the options' WILD POKéMON row at HIDDEN throughout, so whatever stands in the grass is the zones' own.
    /// <c>wz10</c> the first zone's gate and its posts, <c>wz11</c> inside it with its Pokémon about, <c>wz12</c> the second
    /// zone's keeper in its gate, <c>wz13</c> to <c>wz15</c> the second, third and fourth zones open, <c>wz16</c> a gate's
    /// posts after dark; then the Rogue Mega Absol spoken to, its battle as it opens Mega Evolved in its aura
    /// (<c>wz20_rogue_mega_entry</c>, at the menu <c>wz20b</c>) and the field after it, the Absolite in the bag
    /// (<c>wz21_rogue_mega_won</c>). The names are this mode's own: the <c>lumiose</c> mode's <c>wz10</c>, <c>wz20</c> and
    /// <c>wz21</c> are others, so the two are shot into folders of their own.
    /// </summary>
    public void LumioseZonesMode()
    {
        var story = game.Story;
        DialogueManager Box() => game.Dialogue;
        engine.Settings.WildInSight = false;
        engine.ApplySettings(window: false);
        engine.NewGameRegion = "Lumiose";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Chikorita")!, 32));
        story.SetVar("VAR_ZA_STORY", 1);
        story.Set("FLAG_ZA_STORY_BEGUN");
        story.Set("FLAG_ZA_WILD_ZONE_1_OPEN");
        game.LocationSign.Hide();

        void Look(string name, int x, int y, Direction facing, int frames = 240)
        {
            At("LumioseZA", x, y, facing);
            Frames(frames);
            game.LocationSign.Hide();
            Frames(2);
            Shot(name);
            Console.WriteLine($"{name}: {game.Map.AreaAt(x, y)?.Key ?? "?"} at ({x}, {y}), {game.WildInSight.All.Count} wild in sight, "
                + $"seen here {game.Player.WildInSight}");
        }

        Look("wz10_zone1_gate", 145, 126, Direction.Down);
        Look("wz11_zone1_inside", 140, 131, Direction.Right, 600);
        Look("wz12_zone2_keeper", 144, 80, Direction.Down);
        story.Set("FLAG_ZA_WILD_ZONE_2_OPEN");
        story.Set("FLAG_ZA_WILD_ZONE_3_OPEN");
        story.Set("FLAG_ZA_WILD_ZONE_4_OPEN");
        Look("wz13_zone2_open", 144, 83, Direction.Right, 600);
        Look("wz14_zone3_open", 84, 112, Direction.Left, 600);
        Look("wz15_zone4_open", 131, 112, Direction.Right, 600);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        Look("wz16_zone1_gate_night", 145, 126, Direction.Down, 60);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // The rogue: spoken to from the west, its question answered yes, its battle won with it left a single HP
        story.Unset("FLAG_ZA_WILD_ZONE_2_OPEN");
        var absol = game.Map.Everyone.FirstOrDefault(n => n.Script == "RogueAbsol");
        if (absol == null) { Console.WriteLine("  !! no Rogue Mega Absol on the map"); return; }
        At("LumioseZA", absol.GridX - 1, absol.GridY, Direction.Right);
        Frames(30);
        game.Interact();
        bool shotEntry = false;
        for (int i = 0; i < 9000; i++)
        {
            if (game.State == GameState.Battle)
            {
                var fight = game.Battle;
                if (!shotEntry)
                {
                    // Read on, a line a second as a player reads, to the aura's line: the Mega Evolution has played by then
                    string aura = Text.Of("battle.rogueAura", ("pokemon", ""));
                    string tail = aura.Substring(aura.IndexOf(' ') + 1);
                    for (int r = 0; r < 20 && !fight.IsBattleOver && !(fight.IsWaitingForConfirm && fight.CurrentMessage.Contains(tail)); r++)
                    {
                        if (fight.HUD.MenuState != BattleMenuState.Message) break;
                        Skip(1.0);
                        Confirm(fight);
                    }
                    Skip(0.8);
                    Shot("wz20_rogue_mega_entry");
                    var foe = fight.EnemyPokemon;
                    Console.WriteLine($"wz20 at \"{fight.CurrentMessage}\"; the rogue is {(string.IsNullOrEmpty(foe?.Form) ? foe?.Species.Name : foe!.Form)}, holding {foe?.HeldItem?.Name ?? "nothing"}");
                    ToMainMenu(fight);
                    Frames(20);
                    Shot("wz20b_rogue_mega_menu");
                    shotEntry = true;
                }
                if (fight.IsBattleOver) { Confirm(fight); Skip(0.5); continue; }
                if (fight.HUD.MenuState == BattleMenuState.Main)
                {
                    if (fight.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                    foreach (var slot in fight.Core.EnemySlots) if (slot.Pokemon is { } p) p.CurrentHP = Math.Min(p.CurrentHP, 1);
                    var lead = fight.PlayerPokemon;
                    if (lead != null) lead.CurrentHP = lead.MaxHP;
                    fight.SelectMainMenuOption(0);
                    int hurts = lead == null ? 0 : Math.Max(0, lead.Moves.FindIndex(m => m.Data.Category != MoveCategory.Status));
                    fight.SelectMove(hurts);
                }
                else Confirm(fight);
                Skip(0.5);
                continue;
            }
            if (shotEntry && !engine.ScriptRunning && !Box().IsActive && game.State == GameState.Overworld) break;
            if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
            else if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
            else Frames(1);
        }
        Frames(30);
        game.LocationSign.Hide();
        Shot("wz21_rogue_mega_won");
        var stone = ItemDatabase.Get("Absolite");
        Console.WriteLine($"after the rogue: calmed {story.Has("FLAG_ZA_ROGUE_ABSOL_CALMED")}, zone 2 open {story.Has("FLAG_ZA_WILD_ZONE_2_OPEN")}, "
            + $"Absolite x{(stone == null ? 0 : game.Bag.GetQuantity(stone))}");
        if (!shotEntry) Console.WriteLine("  !! never happened: the rogue's battle");
    }
}
