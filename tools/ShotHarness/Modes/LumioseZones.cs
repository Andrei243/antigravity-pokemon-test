partial class Harness
{
    /// <summary>
    /// The Lumiose era's first four Wild Zones and its Rogue Mega Absol (plan 23 · Z22; the <c>wildzones</c> mode, not part
    /// of <c>all</c>): a new game begun there with the welcome's work set by hand (a Chikorita, <c>VAR_ZA_STORY</c> 1, the
    /// first zone open), the options' WILD POKéMON row at HIDDEN throughout, so whatever stands in the grass is the zones' own.
    /// <c>wz10</c> the first zone's gate and its posts, <c>wz11</c> inside it with its Pokémon about, <c>wz12</c> the second
    /// zone's keeper in its gate, <c>wz13</c> to <c>wz15</c> the second, third and fourth zones open, <c>wz16</c> a gate's
    /// posts after dark; then the Rogue Mega Absol spoken to, its battle as it opens Mega Evolved in its aura
    /// (<c>wz20_rogue_mega_entry</c>, at the menu <c>wz20b</c>, close up as the first turn plays <c>wz20c</c>) and the field after it, the Absolite in the bag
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

        // A zone's shot waits on, half a second at a time and a minute at most, until as many of its Pokémon as asked stand
        // in sight (wave 124 saw zone 3 empty after ten seconds: the field brings one out where a tile drawn at random allows)
        void Look(string name, int x, int y, Direction facing, int frames = 240, int wild = 0)
        {
            At("LumioseZA", x, y, facing);
            Frames(frames);
            for (int f = 0; f < 3600 && game.WildInSight.All.Count < wild; f += 30) Frames(30);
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
        // From inside the gate in its north fence, its posts behind and the plaza's grass before (the user's answer B19)
        Look("wz14_zone3_open", 84, 113, Direction.Up, 600, wild: 2);
        Look("wz15_zone4_open", 131, 112, Direction.Right, 600);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        Look("wz16_zone1_gate_night", 145, 126, Direction.Down, 60);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // The second part's sixteen (plan 23 · Z22, second part), each open and looked at from the middle of its grass
        // (wz30_zone5_open to wz3f_zone20_open)
        for (int n = 5; n <= 20; n++) story.Set($"FLAG_ZA_WILD_ZONE_{n}_OPEN");
        for (int n = 5; n <= 20; n++)
        {
            var city = MapDatabase.Get("LumioseZA");
            var grass = new List<(int X, int Y)>();
            for (int y = 0; y < city.Height; y++)
                for (int x = 0; x < city.Width; x++)
                    if (city.AreaAt(x, y)?.Key == $"za_wild_zone_{n}" && city.BehaviourAt(x, y) == TileBehavior.TallGrass && city.IsWalkable(x, y))
                        grass.Add((x, y));
            if (grass.Count == 0) { Console.WriteLine($"  !! zone {n} has no grass"); continue; }
            var (gx, gy) = grass[grass.Count / 2];
            Look($"wz3{n - 5:x}_zone{n}_open", gx, gy, Direction.Down, 300);
        }

        // The rogue: spoken to from the west, its question answered yes, its battle won with it left a single HP
        story.Unset("FLAG_ZA_WILD_ZONE_2_OPEN");
        var absol = game.Map.Everyone.FirstOrDefault(n => n.Script == "RogueAbsol");
        if (absol == null) { Console.WriteLine("  !! no Rogue Mega Absol on the map"); return; }
        At("LumioseZA", absol.GridX - 1, absol.GridY, Direction.Right);
        Frames(30);
        game.Interact();
        // Its fight in the field first (plan 23 · Z22, second part: Z19's NobleFight): the question answered, the lines read,
        // then balms thrown and its charges stepped off (wz19_rogue_field_charge), its stun battled (wz19b_rogue_field_battle)
        for (int i = 0; i < 3000 && game.Noble == null; i++)
        {
            if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
            else if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
            else Frames(1);
        }
        Console.WriteLine($"rogue's field fight: {(game.Noble is { } rf ? $"{rf.Species} at {rf.At}, clearing {rf.Arena}" : "!! none began")}");
        CalmTheNoble(new System.Numerics.Vector2(absol.GridX - 1, absol.GridY), "wz19_rogue_field_charge", "wz19b_rogue_field_battle");
        bool shotEntry = false, shotHit = false;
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
                    if (!shotHit)
                    {
                        // The rogue as the director cuts to it in the first turn (the fixed seed has it move first, Detect): its aura
                        // seen from another camera than the overview's (the user's answer B19)
                        Skip(0.3);
                        Shot("wz20c_rogue_mega_turn");
                        shotHit = true;
                    }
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

    /// <summary>
    /// `profile`'s Wild Zone scene (plan 23 · Z22, second part): the Lumiose era's first Wild Zone, the largest with the
    /// fifth, from the middle of its grass with its Pokémon in sight (wildVisible, whatever the options' row says), after ten
    /// seconds for them to come out. Only when SHOTS_ONLY names it (lumiose_zone), or SHOTS_LOOK=1 asks for its picture, so
    /// the mode's other scenes and their dice are as they were; the player is put back where they stood afterwards.
    /// </summary>
    void LumioseZoneProfile()
    {
        const string label = "lumiose_zone";
        var only = (Environment.GetEnvironmentVariable("SHOTS_ONLY") ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries);
        bool look = Environment.GetEnvironmentVariable("SHOTS_LOOK") == "1";
        if (!only.Any(word => label.Contains(word, StringComparison.OrdinalIgnoreCase)) && !look) return;
        var city = MapDatabase.Get("LumioseZA");
        if (city.Name != "LumioseZA") { Console.WriteLine("!! no Lumiose era to time"); return; }
        var grass = new List<(int X, int Y)>();
        for (int y = 0; y < city.Height; y++)
            for (int x = 0; x < city.Width; x++)
                if (city.AreaAt(x, y)?.Key == "za_wild_zone_1" && city.BehaviourAt(x, y) == TileBehavior.TallGrass && city.IsWalkable(x, y))
                    grass.Add((x, y));
        if (grass.Count == 0) { Console.WriteLine("!! Wild Zone 1 has no grass"); return; }
        var (stood, sx, sy, facing) = (game.Map, game.Player.GridX, game.Player.GridY, game.Player.Facing);
        var (gx, gy) = grass[grass.Count / 2];
        At("LumioseZA", gx, gy, Direction.Down);
        Frames(600);
        game.LocationSign.Hide();
        Console.WriteLine($"lumiose_zone: {game.WildInSight.All.Count} wild in sight at ({gx}, {gy})");
        Profile("lumiose_zone: Wild Zone 1 with its Pokémon in sight, by day");
        game.Place(stood, sx, sy, facing);
    }
}
