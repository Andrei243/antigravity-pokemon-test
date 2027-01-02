using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    // ---------------------------------------------------------------- plan 50 · IP2: battles on the open regions' land, the game's own

    /// <summary>
    /// Plan 50 · IP2 (not part of <c>all</c>; nothing in the game turns it on yet): battles begun and fought by the game's
    /// own engine and drawn on the land they were met on (<c>Driver.BattlesOnTheLand</c>). In Paldea: a wild battle on a
    /// meadow from its first moment to its end (<c>ld00</c> to <c>ld09</c>), a hillside, a shore, a battle afloat, the
    /// night and a trainer (<c>ld10</c> to <c>ld19</c>), moves as they come through the frame on a slope, four moments of
    /// each (<c>ld20_*</c>), what lies on the field and the weathers (<c>ld30_*</c>), the same battle with the switch off
    /// (<c>ld40</c>), the menu's shot round the League (<c>ld50_*</c>), a battle of two against two with a switch and both sides' faints, and a wild one walked into (<c>ld18_*</c>, <c>ld19_*</c>);
    /// and plan 50 · IP3's (<c>Modes/LandWays.cs</c>, <c>ld60</c> to <c>ld77</c>): the ways in and out frame by frame, a trainer's, a Leader's band, a slide, the director's shots of a turn, the menu turned by hand,
    /// a photo, the ball, running, a win and a loss. <c>LAND_PART=wild|places|change|moves|field|stage|league|ways|turn|hand|photo|ends|band</c>
    /// runs one part. It prints the finder's place and its counts, or why a battle keeps its stage, and what each frame
    /// drew; a line that begins with <c>!!</c> is a check of its own that failed. No timings.
    /// </summary>
    public void LandMode()
    {
        engine.NewGameRegion = "Paldea";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        Frames(5);
        landMap = engine.OpenMapNamed("Paldea");
        if (landMap == null) { Console.WriteLine("!! no open map called Paldea"); return; }
        game.Bag.AddItem(ItemDatabase.Get("Master Ball")!, 10);
        game.BattlesOnTheLand = true;
        string part = Environment.GetEnvironmentVariable("LAND_PART") ?? "";
        bool Part(string name) => part == "" || part.Split(',').Contains(name);
        LandSite meadow = null, hillside = null, shore = null, night = null;
        if (Part("wild") || Part("stage") || Part("field")) meadow = FindLand("meadow", 9f, 12f, (0f, 0.05f), wet: false);
        if (Part("places") || Part("moves")) hillside = FindLand("hillside", 9.5f, 12f, (0.16f, 0.34f), wet: false);
        if (Part("places") || Part("moves")) shore = FindLand("shore", 9f, 12f, (0f, 0.09f), wet: true);
        if (Part("places")) night = FindLand("night", 9f, 21.5f, (0.02f, 0.12f), wet: false);

        if (Part("wild")) LandWild(meadow);
        if (Part("places")) LandPlaces(hillside, shore, night);
        if (Part("change")) LandChange();
        if (Part("moves")) LandMoves(hillside, shore);
        if (Part("field")) LandField(meadow);
        if (Part("stage"))
        {
            game.BattlesOnTheLand = false;
            var b = LandMeet(meadow, "Sprigatito", "Lechonk", new[] { "Tackle" });
            ToMainMenu(b);
            Shot("ld40_the_stage_with_the_switch_off");
            TellLand("ld40", b);
            LandLeave();
            game.BattlesOnTheLand = true;
        }
        if (Part("league")) LandLeague();
        LandWaysParts(Part);
    }

    static Pokemon LandMon(string name, int level, params string[] moves)
    {
        var species = PokemonDatabase.Get(name);
        var p = species != null ? new Pokemon(species, level) : Pokemon.InForm(PokemonDatabase.SpeciesOfForm(name)!, name, level);
        if (moves.Length == 0) return p;
        p.Moves.Clear();
        foreach (var m in moves) p.Moves.Add(new Move(MoveDatabase.Get(m)!));
        return p;
    }

    void LandTeam(params Pokemon[] team)
    {
        var p = game.Party;
        p.Clear();
        foreach (var mon in team) p.Add(mon);
        // (plan 50 · IP11: who goes first may hold a stone, or grow into a Gigantamax)
        if (LandTeamHolds is { } held) team[0].HeldItem = ItemDatabase.Get(held);
        if (LandTeamGmax) team[0].GigantamaxFactor = true;
    }

    void LandStand(LandSite site)
    {
        engine.Settings.TimeOfDay = site.Hour > 19f ? TimeOfDay.Night : TimeOfDay.Day;
        engine.ApplySettings(window: false);
        var middle = (site.Own + site.Foe) * 0.5f;
        var way = Vector2.Normalize(site.Foe - site.Own);
        double yaw = Math.Atan2(way.X, way.Y) * 180 / Math.PI;
        var at = middle - way * 0.5f;
        double y = landMap.Ground.Footing(at.X, at.Y, site.Y + 6, site.Y - 6)?.Y ?? site.Y;
        PutInLab(landMap, OpenPos.FromMetres(at.X, y, at.Y), yaw, yaw);
    }

    /// <summary>A wild Pokémon met at a site, a step before the player, by the game's own way into a battle.</summary>
    BattleEngine LandMeet(LandSite site, string mine, string foe, string[] moves, string[] foes = null, int level = 40, int foeLevel = 40)
    {
        LandTeam(LandMon(mine, level, moves), LandMon("Fuecoco", 30));
        LandStand(site);
        var feet = game.OpenField!.Player.Pos;
        var way = Vector2.Normalize(site.Foe - site.Own);
        game.MeetWildAt(LandMon(foe, foeLevel, foes ?? new[] { "Splash" }), OpenPos.FromMetres(feet.MetresX + way.X, feet.MetresY, feet.MetresZ + way.Y));
        for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
        return game.Battle!;
    }

    void LandLeave()
    {
        game.State = GameState.Overworld;
        Frames(2);
    }

    void TellLand(string name, BattleEngine b)
    {
        if (game.BattleLand is not { } land)
        {
            Console.WriteLine($"  {name}: on its stage" + (game.BattleLandSearch is { } none ? $" ({none.Fault}, as met {none.AsMet}, {none.Lines} lines)" : " (the land was not asked)"));
            return;
        }
        var s = game.BattleLandSearch!;
        var cam = game.OpenRenderer!.Camera;
        var (standing, lying) = game.BattleRenderer.LandQuads;
        Console.WriteLine($"  {name}: {land.Place}; {s.Lines} lines, {s.Rays} rays; camera ({cam.Position.X:0.0}, {cam.Position.Y:0.0}, {cam.Position.Z:0.0}); {standing} quads over the land and {lying} on it, {b.PlayerPokemon.Species.Name} against {b.EnemyPokemon.Species.Name}");
        // What the tests hold, held here too
        var frame = land.Frame;
        foreach (var side in new[] { BattleSide.Player, BattleSide.Enemy })
        {
            var want = side == BattleSide.Player ? frame.Own : frame.Foe;
            if (Vector3.Distance(frame.World(frame.Feet(side)), want) > 0.02f) Console.WriteLine($"!! {name}: {side}'s feet are carried to {frame.World(frame.Feet(side))} and not to {want}");
        }
        for (int i = 0; i < 40; i++)
        {
            var p = new Vector3(-12 + i * 7 % 23, i % 9 * 0.6f, -4 + i * 5 % 21);
            if (Vector3.Distance(frame.Local(frame.World(p)), p) > 0.05f && frame.Length > 0.1f) Console.WriteLine($"!! {name}: {p} comes back as {frame.Local(frame.World(p))}");
        }
        var film = land.Director;
        Console.WriteLine($"  {name}: filmed {film.Kind} of {film.Subject}, {film.Asked} shots asked of the land and {film.NoRoom} with no room");
        if (landMap.Ground.Footing(cam.Position.X, cam.Position.Z, cam.Position.Y + 30, cam.Position.Y - 0.2) is { } over && over.Y > cam.Position.Y) Console.WriteLine($"!! {name}: the camera is under the ground");
    }

    void ShootLand(string name, BattleEngine b)
    {
        Shot(name);
        TellLand(name, b);
    }

    // ------------------------------------------------------------------ one battle whole

    void LandWild(LandSite site)
    {
        var b = LandMeet(site, "Sprigatito", "Lechonk", new[] { "Tackle", "Magical Leaf", "Swords Dance", "Seed Bomb" }, new[] { "Tackle" }, 24, 21);
        var feet = game.OpenField!.Player.Pos;
        Skip(0.5);
        ShootLand("ld00_met", b);
        for (int i = 0; i < 900 && b.Anim[BattleSide.Player, 0].SendOutAge < 0f; i++) { if (i % 90 == 89) Confirm(b); Skip(1 / 60.0); }
        for (int i = 0; i < 60 && b.Anim[BattleSide.Player, 0].SendOutAge is >= 0f and < 0.3f; i++) Skip(1 / 60.0);
        ShootLand("ld01_the_ball_in_the_air", b);
        for (int i = 0; i < 60 && b.Anim[BattleSide.Player, 0].SendOutAge is >= 0f and < 0.75f; i++) Skip(1 / 60.0);
        ShootLand("ld02_out_of_its_ball", b);
        for (int i = 0; i < 20 && b.HUD.MenuState != BattleMenuState.Main; i++) { Skip(0.8); if (b.HUD.MenuState != BattleMenuState.Main) Confirm(b); }
        Skip(0.5);
        ShootLand("ld03_menu", b);
        game.BattleRenderer.LandShot = BattleLandShot.Side;
        Frames(2);
        ShootLand("ld04_from_the_side", b);
        game.BattleRenderer.LandShot = BattleLandShot.Directed;
        foreach (int move in new[] { 0, 1 })
        {
            if (!UntilTheCue(b, move, 0.42f)) continue;
            ShootLand($"ld05_{(move == 0 ? "tackle" : "magical_leaf")}", b);
            BackToTheMenu(b);
        }
        b.EnemyPokemon.CurrentHP = 1;
        if (UntilTheCue(b, 0, 0.5f))
        {
            for (int i = 0; i < 600 && b.Anim[BattleSide.Enemy, 0].FaintAge < 0.45f; i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            ShootLand("ld06_faint", b);
        }
        for (int i = 0; i < 60 && game.State == GameState.Battle; i++) { Skip(0.8); if (game.State == GameState.Battle) Confirm(b); }
        for (int i = 0; i < 120 && game.State != GameState.Overworld; i++) Skip(0.1);
        Skip(0.5);
        Shot("ld07_the_field_again");
        Console.WriteLine($"  after it the player stands at {game.OpenField?.Player.Pos}, {(game.OpenField?.Player.Pos.Equals(feet) == true ? "where the two met" : $"!! and met it at {feet}")}; {b.Result}");

        // A ball thrown at one
        b = LandMeet(site, "Sprigatito", "Lechonk", new[] { "Tackle" });
        ToMainMenu(b);
        b.UseBagItem("Master Ball");
        foreach (var (at, name) in new[] { (0.75f, "ld08_a_ball_thrown"), (2.6f, "ld09_it_lies_on_the_grass") })
        {
            for (int i = 0; i < 600 && (b.Anim.Ball?.Age ?? 0f) < at; i++) { if (b.Anim.Ball == null && i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            ShootLand(name, b);
        }
        LandLeave();
    }

    /// <summary>The menu brought up, a move of the player's chosen, and the battle run to an age of its cue.</summary>
    bool UntilTheCue(BattleEngine b, int move, float age)
    {
        BackToTheMenu(b);
        if (b.HUD.MenuState != BattleMenuState.Main) { Console.WriteLine("!! the menu never came"); return false; }
        string name = b.PlayerPokemon.Moves[move].Name;
        b.PlayerPokemon.CurrentHP = b.PlayerPokemon.MaxHP;
        b.SelectMainMenuOption(0);
        Skip(0.1);
        b.SelectMove(move);
        for (int i = 0; i < 1500; i++)
        {
            if (b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Move && c.FromSide == BattleSide.Player && c.Move == name) is { } cue && cue.Age >= age) return true;
            if (i % 60 == 59) Confirm(b);
            Skip(1 / 60.0);
        }
        Console.WriteLine($"!! {name} never came");
        return false;
    }

    void BackToTheMenu(BattleEngine b)
    {
        for (int i = 0; i < 60 && !b.IsBattleOver && b.HUD.MenuState != BattleMenuState.Main; i++) { Skip(0.7); if (b.HUD.MenuState != BattleMenuState.Main) Confirm(b); }
    }

    // ------------------------------------------------------------------ other ground

    void LandPlaces(LandSite hillside, LandSite shore, LandSite night)
    {
        foreach (var (name, site, mine, foe) in new[] { ("ld10_hillside", hillside, "Lycanroc", "Mudbray"), ("ld11_shore", shore, "Floatzel", "Psyduck"), ("ld12_night", night, "Skeledirge", "Houndoom"), ("ld13_a_large_one", hillside, "Pikachu", "Wailord") })
        {
            if (site == null) continue;
            var b = LandMeet(site, mine, foe, new[] { "Tackle" });
            ToMainMenu(b);
            ShootLand(name, b);
            game.BattleRenderer.LandShot = BattleLandShot.Side;
            Frames(2);
            ShootLand(name + "_side", b);
            game.BattleRenderer.LandShot = BattleLandShot.Directed;
            LandLeave();
        }
        if (shore != null)
        {
            // Out on the water: the player put afloat past the shore, by the swim's own rules
            var way = Vector2.Normalize(shore.Foe - shore.Own);
            for (float out_ = 12f; out_ < 70f; out_ += 4f)
            {
                var at = shore.Foe + way * out_;
                if (landMap.Ground.WaterAt(at.X, at.Y) is not { } water || landMap.Ground.Footing(at.X, at.Y, water + 1, water - 60) is not { } bed || water - bed.Y < 2.2) continue;
                LandTeam(LandMon("Floatzel", 40, "Surf"), LandMon("Fuecoco", 30));
                engine.Settings.TimeOfDay = TimeOfDay.Day;
                engine.ApplySettings(window: false);
                game.Story.Set("FLAG_PALDEA_MOUNT_SWIM");
                PutInLab(landMap, OpenPos.FromMetres(at.X, water - OpenBody.SwimDepth, at.Y), Math.Atan2(way.X, way.Y) * 180 / Math.PI);
                Skip(0.5);
                var stance = game.OpenField.Player.Body.Stance;
                var feet = game.OpenField.Player.Pos;
                Console.WriteLine($"  afloat: {stance} at {feet}, {water - bed.Y:0.0} m of water");
                if (stance != OpenStance.Swimming) break;
                game.MeetWildAt(LandMon("Psyduck", 40, "Splash"), OpenPos.FromMetres(feet.MetresX + way.X, feet.MetresY, feet.MetresZ + way.Y));
                for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
                ToMainMenu(game.Battle!);
                ShootLand("ld14_afloat", game.Battle!);
                LandLeave();
                break;
            }
        }
        // A trainer where they stand on the map, spoken to from two metres before them
        foreach (string key in new[] { "student_lucia", "student_iris" })
        {
            var person = landMap.People.FirstOrDefault(p => p.Key == key);
            if (person == null) { Console.WriteLine($"!! nobody called {key}"); continue; }
            LandTeam(LandMon("Lycanroc", 40, "Tackle"), LandMon("Fuecoco", 30));
            engine.Settings.TimeOfDay = TimeOfDay.Day;
            engine.ApplySettings(window: false);
            double yaw = OpenYaw.Radians(person.Yaw), x = person.Pos.MetresX + Math.Sin(yaw) * 2, z = person.Pos.MetresZ + Math.Cos(yaw) * 2;
            double y = landMap.Ground.Footing(x, z, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY;
            PutInLab(landMap, OpenPos.FromMetres(x, y, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
            game.StartTrainerBattle(engine.NpcOf(landMap, person));
            for (int i = 0; i < 1800 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
            var b = game.Battle!;
            Skip(0.6);
            ShootLand($"ld15_{key}_met", b);
            for (int i = 0; i < 900 && b.Anim[BattleSide.Enemy, 0].SendOutAge < 0f; i++) { if (i % 90 == 89) Confirm(b); Skip(1 / 60.0); }
            for (int i = 0; i < 60 && b.Anim[BattleSide.Enemy, 0].SendOutAge is >= 0f and < 0.3f; i++) Skip(1 / 60.0);
            ShootLand($"ld16_{key}_sends_out", b);
            BackToTheMenu(b);
            ShootLand($"ld17_{key}_menu", b);
            LandLeave();
        }
    }

    // ------------------------------------------------------------------ who stands there changes

    void LandChange()
    {
        // A trainer of the map with two, and the player's three of three sizes: a switch, a faint on each side
        var person = landMap.People.First(p => p.Key == "student_lucia");
        var small = LandMon("Pikachu", 60, "Thunderbolt");
        LandTeam(LandMon("Lycanroc", 60, "Tackle"), LandMon("Garchomp", 60, "Dragon Claw"), small);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        double yaw = OpenYaw.Radians(person.Yaw), x = person.Pos.MetresX + Math.Sin(yaw) * 2, z = person.Pos.MetresZ + Math.Cos(yaw) * 2;
        double y = landMap.Ground.Footing(x, z, person.Pos.MetresY + 2, person.Pos.MetresY - 2)?.Y ?? person.Pos.MetresY;
        PutInLab(landMap, OpenPos.FromMetres(x, y, z), yaw * 180 / Math.PI + 180, yaw * 180 / Math.PI + 180);
        game.StartTrainerBattle(engine.NpcOf(landMap, person));
        for (int i = 0; i < 1800 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
        var b = game.Battle!;
        BackToTheMenu(b);
        b.SelectSwitch(1);
        void Until(string name, Func<bool> there)
        {
            for (int i = 0; i < 1500 && !there(); i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            if (there()) ShootLand(name, b); else Console.WriteLine($"!! {name} never came");
        }
        CombatantView Of(BattleSide side) => b.Anim[side, 0];
        Until("ld18a_called_back", () => Of(BattleSide.Player).RecallAge > 0.3f);
        BackToTheMenu(b);
        ShootLand("ld18b_a_larger_one_in", b);
        // The player's own falls, and the small one comes in for it
        b.PlayerPokemon.CurrentHP = 1;
        b.EnemyPokemon.CurrentHP = b.EnemyPokemon.MaxHP;
        for (int turn = 0; turn < 12 && Of(BattleSide.Player).FaintAge < 0f && !b.IsBattleOver; turn++)
        {
            BackToTheMenu(b);
            if (b.HUD.MenuState != BattleMenuState.Main) break;
            b.PlayerPokemon.CurrentHP = 1;
            b.EnemyPokemon.CurrentHP = b.EnemyPokemon.MaxHP;
            // (the foe's weak, so its own moves are lent a stronger one)
            b.EnemyPokemon.Moves.Clear();
            b.EnemyPokemon.Moves.Add(new Move(MoveDatabase.Get("Quick Attack")!));
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.SelectMove(0);
            for (int i = 0; i < 1200 && b.HUD.MenuState != BattleMenuState.Main && b.HUD.MenuState != BattleMenuState.SwitchPokemon && Of(BattleSide.Player).FaintAge < 0.3f && Of(BattleSide.Enemy).FaintAge < 0f; i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            if (Of(BattleSide.Enemy).FaintAge >= 0f) { Until("ld18c_the_foe_replaced", () => Of(BattleSide.Enemy).SendOutAge > 0.35f); continue; }
        }
        if (Of(BattleSide.Player).FaintAge >= 0f)
        {
            ShootLand("ld18d_the_players_own_falls", b);
            for (int i = 0; i < 1500 && b.HUD.MenuState != BattleMenuState.SwitchPokemon && !b.IsBattleOver; i++) { if (i % 60 == 59) Confirm(b); Skip(1 / 60.0); }
            ShootLand("ld18e_choosing_the_next", b);
            b.SelectSwitch(2);
            BackToTheMenu(b);
            ShootLand("ld18f_a_small_one_in", b);
        }
        else Console.WriteLine("!! the player's own never fell");
        for (int i = 0; i < 60 && !b.IsBattleOver; i++)
        {
            BackToTheMenu(b);
            if (b.HUD.MenuState != BattleMenuState.Main) break;
            b.PlayerPokemon.CurrentHP = b.PlayerPokemon.MaxHP;
            b.EnemyPokemon.CurrentHP = 1;
            b.SelectMainMenuOption(0);
            Skip(0.1);
            b.SelectMove(0);
            for (int k = 0; k < 40 && !b.IsBattleOver && b.HUD.MenuState != BattleMenuState.Main; k++) { Skip(0.6); Confirm(b); if (k == 4) TellLand("ld18g", b); }
        }
        for (int i = 0; i < 60 && game.State != GameState.Overworld; i++) { Skip(0.8); if (game.State == GameState.Battle) Confirm(b); }
        Skip(0.5);
        Shot("ld18h_the_field_again");
        Console.WriteLine($"  ld18: {b.Result}, {game.State}");

        // And one of a zone's own walked into with the stick, as a player does
        LandLeave();
        LandTeam(LandMon("Lycanroc", 40, "Tackle"));
        var zone = landMap.Zones.First(o => !o.Water && o.Name.Length > 0 && o.Slots.Count > 0);
        PutInLab(landMap, OpenPos.FromMetres(x, y, z), 90, 90);
        var field = game.OpenField!;
        var slot = zone.Slots[0];
        var here = field.Player.Pos;
        var ahead = landMap.Ground.Footing(here.MetresX + 2, here.MetresZ, here.MetresY + 2, here.MetresY - 2);
        for (int i = 0; i < OpenWildField.Grace; i++) game.OpenWild!.Step(field, false);
        game.OpenWild!.Put(landMap, zone, slot, 12, OpenPos.FromMetres(here.MetresX + 2, ahead?.Y ?? here.MetresY, here.MetresZ), OpenYaw.West);
        for (int i = 0; i < 600 && game.State != GameState.Battle; i++)
        {
            InputManager.Feed(game.State == GameState.Overworld ? ActionFrame.Stick(127, 0) : ActionFrame.None);
            Skip(1 / 60.0);
        }
        InputManager.Feed(null);
        if (game.State == GameState.Battle)
        {
            ToMainMenu(game.Battle!);
            ShootLand("ld19_walked_into", game.Battle!);
        }
        else Console.WriteLine($"!! nothing was met walking ({slot.Species}, the player at {field.Player.Pos}, {game.State}, script {game.ScriptNow ?? "none"}, \"{game.Dialogue.CurrentLine}\")");
        LandLeave();
    }

    // ------------------------------------------------------------------ the moves

    void LandMoves(LandSite hillside, LandSite shore)
    {
        foreach (var (move, site, mine, foe) in new[]
        {
            ("Flamethrower", hillside, "Skeledirge", "Mudbray"), ("Earthquake", hillside, "Garchomp", "Growlithe"), ("Rock Slide", hillside, "Garganacl", "Tauros"),
            ("Hyper Beam", hillside, "Garchomp", "Mudbray"), ("Thunderbolt", hillside, "Pikachu", "Mudbray"), ("Surf", shore, "Floatzel", "Psyduck"), ("Swords Dance", hillside, "Ceruledge", "Lechonk"),
            ("Dark Pulse", hillside, "Houndoom", "Lechonk"), ("Aura Sphere", hillside, "Lucario", "Lechonk"), ("Protect", hillside, "Lucario", "Lechonk")
        })
        {
            string name = $"ld20_{move.ToLowerInvariant().Replace(' ', '_')}";
            if (site == null || !Wanted(name)) continue;
            var cells = new List<(Image, string)>();
            var b = LandMeet(site, mine, foe, new[] { move });
            ToMainMenu(b);
            bool ok = true;
            foreach (float at in new[] { 0.12f, 0.3f, 0.45f, 0.85f })
            {
                if (cells.Count == 0) ok = UntilTheCue(b, 0, at);
                else for (int i = 0; i < 120 && b.Anim.Cues.FirstOrDefault(c => c.Kind == CueKind.Move) is { } cue && cue.Age < at; i++) Skip(1 / 60.0);
                if (!ok) break;
                cells.Add((LandImage(), $"{move}  {at:0.00} s"));
                TellLand($"{name} {at:0.00}", b);
            }
            if (cells.Count > 0) LandSheet(name, cells);
            LandLeave();
        }
    }

    void LandField(LandSite site)
    {
        foreach (var (name, moves, waits) in new[]
        {
            ("ld30_spikes_and_stones", new[] { "Spikes", "Stealth Rock" }, 1f), ("ld31_screens", new[] { "Reflect", "Light Screen" }, 1f), ("ld32_rain", new[] { "Rain Dance" }, 1f),
            ("ld33_sandstorm", new[] { "Sandstorm" }, 1f), ("ld34_grassy_terrain", new[] { "Grassy Terrain" }, 1f), ("ld35_trick_room", new[] { "Trick Room" }, 1f), ("ld36_sleep", new[] { "Spore" }, 1f), ("ld37_a_doll", new[] { "Substitute" }, 1f)
        })
        {
            if (!Wanted(name)) continue;
            var b = LandMeet(site, "Lucario", "Mudbray", moves);
            ToMainMenu(b);
            // (a Substitute is a cue of its own kind, not its move's: chosen, and seen at the next menu)
            if (moves[0] == "Substitute") { b.SelectMainMenuOption(0); Skip(0.1); b.SelectMove(0); Skip(0.5); }
            else for (int i = 0; i < moves.Length; i++) UntilTheCue(b, i, 0.5f);
            BackToTheMenu(b);
            Skip(waits);
            ShootLand(name, b);
            LandLeave();
        }
    }

    // ------------------------------------------------------------------ round the League

    void LandLeague()
    {
        var b0 = LandMon("Lycanroc", 40, "Tackle");
        int shot = 0;
        foreach (var marker in landMap.Markers.Where(m => (landMap.AreaAt(m.Pos)?.Key ?? "").Contains("league") || m.Name.Contains("league", StringComparison.OrdinalIgnoreCase)))
        {
            for (int k = 0; k < 4; k++)
            {
                double yaw = k * Math.PI / 2;
                LandTeam(b0);
                engine.Settings.TimeOfDay = TimeOfDay.Day;
                engine.ApplySettings(window: false);
                PutInLab(landMap, marker.Pos, yaw * 180 / Math.PI, yaw * 180 / Math.PI);
                var feet = game.OpenField!.Player.Pos;
                game.MeetWildAt(LandMon("Lechonk", 40, "Splash"), OpenPos.FromMetres(feet.MetresX + Math.Sin(yaw), feet.MetresY, feet.MetresZ + Math.Cos(yaw)));
                for (int i = 0; i < 1200 && game.State != GameState.Battle; i++) Skip(1 / 60.0);
                ToMainMenu(game.Battle!);
                ShootLand($"ld50_{++shot:00}_{marker.Name}_{k}", game.Battle!);
                LandLeave();
            }
        }
    }
}
