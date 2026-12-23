using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    /// <summary>
    /// The Crown Tundra's legends (plan 33 · GL9, its second session; <c>GALAR_FROM=legends</c> alone, not part of <c>all</c>): the
    /// halls of the four temples and the Max Lair (<c>gu00</c> to <c>gu05</c>), whoever the story stands in the open, each on its
    /// own flag (<c>gu10</c> to <c>gu32</c>), the king's two scenes played by their own triggers (<c>gu40</c>, <c>gu41</c>), and an
    /// adventure from the desk into its first raid (<c>gu50</c> on).
    /// </summary>
    void GalarLegends()
    {
        var tundra = engine.OpenMapNamed("CrownTundra");
        var galar = engine.OpenMapNamed("Galar");
        var isle = engine.OpenMapNamed("IsleOfArmor");
        if (tundra == null || galar == null || isle == null) { Console.WriteLine("!! an open map of Galar's is missing"); return; }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;

        void Begin(int king = 0)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Cinderace")!, 90));
            Frames(10);
            game.Story.Set("GalarHallOfFame");
            // (a Champion's eight badges: with none, everything here is over a ball's reach, Models/CatchLimits.cs)
            foreach (string badge in new[] { "Grass", "Water", "Fire", "Fighting", "Fairy", "Rock", "Dark", "Dragon" }) game.Story.GiveBadge(RegionDatabase.Galar, badge);
            game.Story.SetVar("VAR_GALAR_VERSION", 1);
            game.Story.SetVar("VAR_GALAR_TUNDRA", 3);
            game.Story.SetVar("VAR_GALAR_CALYREX", king);
            game.Story.SetVar("VAR_GALAR_CALYREX_STEED", 1);
        }
        void Room(string shot, string map, int x, int y, Direction facing, params string[] flags)
        {
            if (!Wanted(shot)) return;
            foreach (string f in flags) game.Story.Set(f);
            At(map, x, y, facing);
            Frames(30);
            game.LocationSign.Hide();
            Frames(10);
            Shot(shot);
        }
        // Someone of an open map, by their name in its places: looked at from so far off, on the side they face
        void See(OpenMap map, string shot, string who, double back, params string[] flags)
        {
            if (!Wanted(shot)) return;
            foreach (string f in flags) game.Story.Set(f);
            if (map.Person(who) is not { } person) { Console.WriteLine($"!! {shot}: nobody called {who}"); return; }
            double yaw = person.HomeYaw * Math.PI * 2 / OpenYaw.Turn;
            double px = person.Home.MetresX, pz = person.Home.MetresZ;
            double x = px + Math.Sin(yaw) * back, z = pz + Math.Cos(yaw) * back;
            if (DryGroundNear(map, x, z, person.Home.MetresY + 4, person.Home.MetresY - 6) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x:0}, {z:0})"); return; }
            double toward = Math.Atan2(px - at.MetresX, pz - at.MetresZ) * 180 / Math.PI;
            PutInLab(map, at, toward, toward);
            game.LocationSign.Hide();
            Frames(60);
            Shot(shot);
            TellOpenShot(shot);
        }
        void Read(string prefix, int lines)
        {
            for (int n = 0; n < lines; n++)
            {
                for (int f = 0; f < 900 && game.State != GameState.Dialogue && game.State != GameState.Battle; f++) Frames(1);
                if (game.State == GameState.Battle) { Console.WriteLine($"  {prefix}: a battle after {n} lines"); return; }
                Frames(150);
                Shot($"{prefix}_{n + 1}");
                Console.WriteLine($"  {prefix}_{n + 1}: {game.Dialogue.CurrentLine}");
                InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
                Frames(20);
            }
        }
        void Onto(string trigger, string from)
        {
            var t = System.Linq.Enumerable.First(tundra.Triggers, x => x.Name == trigger);
            var at = tundra.Marker(from)!.Pos;
            double yaw = Math.Atan2(t.Shape.Base.MetresX - at.MetresX, t.Shape.Base.MetresZ - at.MetresZ);
            PutInLab(tundra, at, yaw * 180 / Math.PI, yaw * 180 / Math.PI);
            game.LocationSign.Hide();
            for (int f = 0; f < 300 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick((sbyte)(Math.Sin(yaw) * 120), (sbyte)(Math.Cos(yaw) * 120)));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) Console.WriteLine($"  !! {trigger}: the scene never began");
        }

        // Whatever is said and asked read on (every question's first answer) until a battle begins, or the script has ended
        bool IntoBattle()
        {
            for (int n = 0; n < 900 && game.State != GameState.Battle && (n < 10 || engine.ScriptRunning); n++)
            {
                Frames(8);
                InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
            }
            if (game.State == GameState.Battle) { Skip(1.5); return true; }
            return false;
        }
        // The battle under way played to its end by the game's own rules: a ball at its first menu, or the move the engine suggests
        void PlayOut(string? ball)
        {
            var fight = game.Battle!;
            for (int guard = 0; guard < 500 && !fight.IsBattleOver; guard++)
            {
                if (fight.HUD.MenuState == PokemonPlatinumEngine.Battle.BattleMenuState.Main)
                {
                    if (ball != null) fight.UseBagItem(ball);
                    else { fight.SelectMainMenuOption(0); fight.SelectMove(Math.Max(0, fight.Suggest())); }
                }
                if (fight.HUD.MenuState == PokemonPlatinumEngine.Battle.BattleMenuState.SelectTarget) fight.SelectTarget(0);
                else if (fight.HUD.MenuState != PokemonPlatinumEngine.Battle.BattleMenuState.Main) Confirm(fight);
                Skip(0.5);
            }
            Console.WriteLine($"  the battle ended {fight.Result} on turn {fight.Core.Turn}");
            for (int f = 0; f < 900 && game.State == GameState.Battle; f++) Frames(1);
            Frames(30);
        }

        Begin();
        Room("gu00_rock_peak_ruins", "RockPeakRuins", 6, 9, Direction.Up, "FLAG_GALAR_REGIROCK_WAITS");
        Room("gu01_iceberg_ruins", "IcebergRuins", 6, 9, Direction.Up, "FLAG_GALAR_REGICE_WAITS");
        Room("gu02_iron_ruins", "IronRuins", 6, 9, Direction.Up, "FLAG_GALAR_REGISTEEL_WAITS");
        Room("gu03_split_decision_ruins", "SplitDecisionRuins", 6, 9, Direction.Up, "FLAG_GALAR_REGIELEKI_ANSWERS", "FLAG_GALAR_REGIDRAGO_ANSWERS");
        Room("gu05_max_lair", "MaxLair", 7, 6, Direction.Up, "FLAG_GALAR_PEONIA_IN_LAIR");

        See(tundra, "gu10_calyrex_in_the_square", "calyrex_square", 6, "FLAG_GALAR_CALYREX_IN_SQUARE");
        See(tundra, "gu11_glastrier_in_the_square", "glastrier_square", 9, "FLAG_GALAR_GLASTRIER_IN_SQUARE");
        See(tundra, "gu12_glastrier_in_its_field", "glastrier_field", 5, "FLAG_GALAR_GLASTRIER_IN_FIELD");
        See(tundra, "gu13_spectrier_by_the_wall", "spectrier_field", 9, "FLAG_GALAR_SPECTRIER_IN_FIELD");
        See(tundra, "gu14_the_ice_rider", "ice_rider_shrine", 9, "FLAG_GALAR_ICE_RIDER_AT_SHRINE");
        game.Story.Unset("FLAG_GALAR_ICE_RIDER_AT_SHRINE");
        See(tundra, "gu15_the_shadow_rider", "shadow_rider_shrine", 9, "FLAG_GALAR_SHADOW_RIDER_AT_SHRINE");
        See(tundra, "gu20_the_birds_at_the_tree", "articuno_tree", 12, "FLAG_GALAR_BIRDS_AT_TREE");
        See(tundra, "gu21_three_of_articuno", "articuno_middle", 13, "FLAG_GALAR_ARTICUNO_FOUND");
        See(galar, "gu22_zapdos_in_the_rolling_fields", "zapdos_fields_1", 10, "FLAG_GALAR_ZAPDOS_RUN_1");
        See(isle, "gu23_moltres_in_the_desert", "moltres_desert", 11, "FLAG_GALAR_MOLTRES_FOUND");
        See(tundra, "gu30_cobalion", "cobalion_field", 9, "FLAG_GALAR_COBALION_FOUND");
        See(tundra, "gu31_terrakion", "terrakion_hall", 7, "FLAG_GALAR_TERRAKION_FOUND");
        See(tundra, "gu32_virizion", "virizion_bed", 9, "FLAG_GALAR_VIRIZION_FOUND");
        See(tundra, "gu33_keldeo", "keldeo_shore", 8, "FLAG_GALAR_KELDEO_FOUND");

        if (Wanted("gu40_the_kings_crown"))
        {
            Begin(1);
            Onto("the_king_in_the_square", "freezington_square");
            Read("gu40_the_kings_crown", 3);
        }
        if (Wanted("gu41_the_kings_ride"))
        {
            Begin(6);
            game.Story.Set("FLAG_GALAR_CALYREX_AT_SHRINE");
            Onto("the_empty_seat", "crown_shrine");
            Read("gu41_the_kings_ride", 6);
            game.Bag.AddItem(ItemDatabase.Get("Master Ball")!, 1);
            if (IntoBattle())
            {
                Shot("gu42_the_kings_battle");
                PlayOut("Master Ball");
                IntoBattle();
                var king = System.Linq.Enumerable.FirstOrDefault(game.Party.Members, p => p.Species.Name == "Calyrex");
                Console.WriteLine($"  gu42: count {game.Story.Var("VAR_GALAR_CALYREX")}, caught {king?.Form} with {king?.FusedWith?.Species.Name} level {king?.FusedWith?.Level} in it, knowing {(king == null ? "" : string.Join(", ", System.Linq.Enumerable.Select(king.Moves, m => m.Name)))}");
            }
            else Console.WriteLine("  !! gu42: no battle began");
        }
        if (Wanted("gu50_an_adventure"))
        {
            Begin(7);
            game.Bag.AddItem(ItemDatabase.Get("Dynamax Band")!, 1);
            game.Story.Set("FLAG_GALAR_PEONIA_IN_LAIR");
            At("MaxLair", 7, 5, Direction.Up);
            Frames(20);
            game.LocationSign.Hide();
            game.Interact();
            // (every question's first answer: down with Peonia, the first of the three, the left den)
            for (int n = 0; n < 900 && game.State != GameState.Battle; n++)
            {
                Frames(8);
                if (n % 12 == 11 && game.State == GameState.Dialogue) { if (n < 200) Shot($"gu50_an_adventure_{n / 12:00}"); }
                InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
            }
            if (game.State != GameState.Battle) { Console.WriteLine("  !! gu50: no raid began"); return; }
            Skip(3);
            for (int n = 0; n < 200 && game.Battle!.HUD.MenuState != PokemonPlatinumEngine.Battle.BattleMenuState.Main; n++) { game.Battle.ConfirmMessage(); Skip(0.6); }
            Skip(1);
            Shot("gu51_a_raid_of_the_lair");
            var core = game.Battle!.Core;
            Console.WriteLine($"  gu51: {core.PlayerSlots[0].Pokemon!.Species.Name} and {string.Join(", ", System.Linq.Enumerable.Select(core.Raid!.Allies, a => a.Name + "'s " + a.Party.Members[0].Species.Name))} against "
                + $"{core.EnemySlots[0].Pokemon!.Species.Name} {core.EnemySlots[0].Pokemon!.CurrentHP}/{core.EnemySlots[0].Pokemon!.MaxHP}, the player's own team {game.Party.Count}");
            PlayOut(null);
            for (int f = 0; f < 600 && game.State != GameState.Dialogue; f++) Frames(1);
            Frames(120);
            Shot("gu52_after_the_raid");
            Console.WriteLine($"  gu52: {game.Dialogue.CurrentLine} (the one lent has {core.PlayerSlots[0].Pokemon!.CurrentHP}/{core.PlayerSlots[0].Pokemon!.MaxHP}, falls {core.RaidFalls})");
            // (the way down read on: the next den's raid, begun with what the first left)
            if (IntoBattle())
            {
                for (int n = 0; n < 200 && game.Battle!.HUD.MenuState != PokemonPlatinumEngine.Battle.BattleMenuState.Main; n++) { game.Battle.ConfirmMessage(); Skip(0.6); }
                Shot("gu53_the_second_den");
                Console.WriteLine($"  gu53: {game.Battle!.Core.PlayerSlots[0].Pokemon!.Species.Name} {game.Battle.Core.PlayerSlots[0].Pokemon!.CurrentHP}/{game.Battle.Core.PlayerSlots[0].Pokemon!.MaxHP} against {game.Battle.Core.EnemySlots[0].Pokemon!.Species.Name}");
            }
            else Console.WriteLine($"  gu53: the way down is over, {game.Story.Var("VAR_GALAR_DYNITE")} Dynite Ore");
        }
        game.OpenWeather = null;
    }
}
