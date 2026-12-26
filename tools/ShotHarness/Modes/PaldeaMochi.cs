using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// Mochi Mayhem (plan 34 · PD12; the <c>paldea</c> mode with <c>PALDEA_ONLY=mochi</c>, not part of <c>all</c>), Paldea's
    /// epilogue, each scene in a new game of its own at its count and played by its own script, a shot as each line named
    /// is said and every battle at its menu, then won: the plush in the shop (<c>pm00</c>), home and the letter
    /// (<c>pm05</c>), off the bus, the grandparents' house and the square (<c>pm10</c> to <c>pm24</c>), film night and the
    /// remote control (<c>pm30</c> on), the two villagers at the door (<c>pm40</c> on), the hall (<c>pm50</c> on), the well
    /// (<c>pm60</c> on), the plaza, Nemona and Pecharunt (<c>pm70</c> to <c>pm79</c>), the morning (<c>pm80</c> on) and the guests
    /// in Blueberry's club room (<c>pm90</c>). It prints what each left behind.
    /// </summary>
    void PaldeaMochi()
    {
        var valley = engine.OpenMapNamed("Kitakami")!;
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        const string Flag = "FLAG_PALDEA_MOCHI_";

        void Begin(int count, params string[] flags)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Clear();
            foreach (string species in new[] { "Skeledirge", "Garganacl", "Ogerpon" }) game.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, 90));
            game.Bag.AddItem(ItemDatabase.Get("Tera Orb")!, 1);
            Frames(10);
            foreach (string flag in new[] { "PaldeaHallOfFame", "FLAG_PALDEA_OGERPON_CAUGHT", "FLAG_PALDEA_KITAKAMI_TRIP", "FLAG_PALDEA_FESTIVAL_ON", "FLAG_PALDEA_FESTIVAL_MET", "FLAG_PALDEA_CARMINE_IN_SQUARE", "FLAG_PALDEA_HIDE_CLAVELL_HOME" }
                .Concat(flags.Select(f => Flag + f))) game.Story.Set(flag);
            foreach (var (variable, value) in new[] { ("VAR_PALDEA_STORY", 7), ("VAR_PALDEA_KITAKAMI", 16), ("VAR_PALDEA_BLUEBERRY", 11), ("VAR_PALDEA_ZERO", 8), ("VAR_PALDEA_MOCHI", count) }) game.Story.SetVar(variable, value);
            game.Flow.EncounterAids.RepelSteps = 1_000_000;
            game.OpenWeather = FieldWeather.Clear;
        }
        void Win()
        {
            var fight = game.Battle!;
            for (int guard = 0; guard < 700 && !fight.IsBattleOver; guard++)
            {
                if (fight.HUD.MenuState == BattleMenuState.Main)
                {
                    foreach (var place in fight.Core.EnemySlots) if (place.Pokemon is { IsFainted: false } up) up.CurrentHP = 1;
                    foreach (var foe in fight.EnemyParty?.Members ?? new List<Pokemon>()) foe.CurrentHP = Math.Min(foe.CurrentHP, 1);
                    if (fight.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                    var lead = fight.PlayerPokemon;
                    if (lead != null) lead.CurrentHP = lead.MaxHP;
                    fight.SelectMainMenuOption(0);
                    if (lead != null) foreach (var m in lead.Moves) m.CurrentPP = m.MaxPP;
                    int hurts = lead == null ? 0 : lead.Moves.Select((m, i) => (m, i)).Where(p => p.m.Data.Category != MoveCategory.Status && p.m.Data.Target == MoveTarget.Selected)
                        .OrderByDescending(p => p.m.Data.Power).Select(p => p.i).DefaultIfEmpty(0).First();
                    fight.SelectMove(hurts);
                    if (fight.HUD.MenuState == BattleMenuState.SelectTarget) fight.SelectTarget(0);
                }
                else Confirm(fight);
                Skip(0.4);
            }
            for (int i = 0; i < 1500 && game.State == GameState.Battle; i++) Frames(1);
            Frames(10);
        }
        // What runs read to its end: a shot wherever a line begins as one of the keys does, each battle at its menu by the next name
        void PlayOn(Dictionary<string, string> lines, params string[] battles)
        {
            var fights = new Queue<string>(battles);
            var left = new Dictionary<string, string>(lines);
            int idle = 0;
            for (int i = 0; i < 20000 && idle < 60; i++)
            {
                if (game.State == GameState.Battle)
                {
                    idle = 0;
                    if (fights.TryDequeue(out string? shot))
                    {
                        Skip(1.0);
                        ToMainMenu(game.Battle!);
                        if (Wanted(shot)) Shot(shot);
                        Console.WriteLine($"  {shot}: {string.Join(" and ", game.Battle!.Core.EnemySlots.Select(s => s.Pokemon?.Species.Name))}, boss HP {game.Battle.Core.EnemySlots[0].Pokemon?.MaxHP}");
                    }
                    Win();
                    continue;
                }
                idle = !engine.ScriptRunning && !game.Dialogue.IsActive && game.State == GameState.Overworld ? idle + 1 : 0;
                if (game.Dialogue.IsActive && game.Dialogue.IsCurrentLineComplete)
                {
                    string line = game.Dialogue.CurrentLine;
                    if (left.Keys.FirstOrDefault(k => line.StartsWith(k, StringComparison.Ordinal)) is { } key)
                    {
                        Frames(60);
                        if (Wanted(left[key])) Shot(left[key]);
                        Console.WriteLine($"  {left[key]}: {line}");
                        left.Remove(key);
                    }
                    if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
                    else if (!game.Dialogue.IsQuestion) { game.Dialogue.Advance(); Frames(2); }
                    else Frames(1);
                }
                else Frames(1);
            }
            foreach (var (key, shot) in left) Console.WriteLine($"  !! never happened: {shot} ({key})");
            foreach (string shot in fights) Console.WriteLine($"  !! never happened: {shot}");
            Console.WriteLine($"  count {game.Story.Var("VAR_PALDEA_MOCHI")}, {(game.Flow.Open is { } o ? "in " + o.Map.Name : "in " + game.Map.Name)}");
        }
        void Room(string room, int x, int y)
        {
            At(room, x, y, Direction.Up);
            game.LocationSign.Hide();
            game.ArriveOnMap();
            Frames(20);
            game.LocationSign.Hide();
        }
        // Onto a marker as a door or a warp puts the player there, the place's OnEnter with it
        void Come(string marker)
        {
            game.PlaceOpen(valley, valley.Marker(marker)!.Pos, valley.Marker(marker)!.Yaw);
            game.LocationSign.Hide();
            Frames(2);
            engine.StartScript("OnEnter", file: "kitakami_mossui_town");
        }
        // Beside a trigger, and into it by the stick
        void WalkIn(double x, double z, double yaw)
        {
            if (DryGroundNear(valley, x, z, 200, -20) is not { } at) { Console.WriteLine($"!! no ground at {x}, {z}"); return; }
            PutInLab(valley, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            double rad = yaw * Math.PI / 180;
            for (int f = 0; f < 900 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick((sbyte)Math.Round(127 * Math.Sin(rad)), (sbyte)Math.Round(127 * Math.Cos(rad))));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) Console.WriteLine("  !! the scene never began");
        }
        bool Any(string prefix) => Enumerable.Range(0, 10).Any(n => Wanted(prefix + n + "_"));

        if (Any("pm0"))
        {
            Begin(0);
            Room("Kitakami_Shop", 5, 3);
            game.Player.SetPosition(5, 3, Direction.Right);
            Frames(60);
            Shot("pm00_the_shop");
            game.Interact();
            PlayOn(new() { ["On the floor"] = "pm01_the_plush", ["When"] = "pm02_gone" });
            Room("CaboPoco_PlayersHouse_1F", 6, 10);
            PlayOn(new() { ["I packed for two"] = "pm05_a_full_table", ["\"Would you come"] = "pm06_the_letter" });
        }
        if (Any("pm1"))
        {
            Begin(3, "ON", "AT_STOP");
            Come("kitakami_bus_stop");
            PlayOn(new() { ["Here you all are"] = "pm10_off_the_bus", ["Smell that"] = "pm11_something_sweet" });
            Room("Kitakami_GrandparentsHouse", 5, 8);
            PlayOn(new() { ["Um. Hi. I'm Kieran"] = "pm12_two_champions", ["Something stood on"] = "pm13_under_a_cloth" });
        }
        if (Any("pm2"))
        {
            Begin(5, "ON", "IN_SQUARE");
            WalkIn(17, 101, 270);
            PlayOn(new() { ["The battle was over"] = "pm20_the_square", ["Carmine danced"] = "pm21_carmine_dances", ["Her eyes are"] = "pm22_her_eyes" });
        }
        if (Any("pm3"))
        {
            Begin(6, "ON", "IN_CENTER", "NEMONA_IN_CENTER", "KIERAN_IN_CENTER");
            Room("Kitakami_CommunityCenter", 7, 9);
            PlayOn(new() { ["Right! Film night"] = "pm30_film_night", ["Grandpa takes it"] = "pm31_no_remote" });
            Room("Kitakami_CommunityCenter", 5, 4);
            game.Interact();
            PlayOn(new() { ["On the top shelf"] = "pm32_the_fridge", ["The shop shuts"] = "pm33_forty_minutes" });
        }
        if (Any("pm4"))
        {
            Begin(8, "ON", "NIGHT", "DANCERS", "IN_CENTER");
            // Out of the room by its own door, as a player goes: the town's arrival is what begins the night
            Room("Kitakami_CommunityCenter", 7, 8);
            for (int f = 0; f < 600 && !(engine.ScriptRunning && game.Flow.Open != null); f++)
            {
                InputManager.Feed(ActionFrame.Stick(0, 127));
                Frames(1);
            }
            InputManager.Feed(null);
            Console.WriteLine(game.Flow.Open != null && engine.ScriptRunning ? "  the night began at the door" : "  !! the door began nothing");
            PlayOn(new() { ["It's quiet"] = "pm40_no_frogs", ["Left foot"] = "pm41_two_left_feet", ["Tatsu and Mina sat"] = "pm43_asleep", ["There, in the"] = "pm44_nemona" }, "pm42_battle");
        }
        if (Any("pm5"))
        {
            Begin(9, "ON", "NIGHT", "AT_HALL", "IN_CENTER");
            WalkIn(120, 34, 180);
            PlayOn(new() { ["Eat up, dear"] = "pm50_the_recipe", ["...Mochi. Mochi"] = "pm51_grandfather", ["Grandmother sat"] = "pm53_on_the_step" }, "pm52_battle");
        }
        if (Any("pm6"))
        {
            Begin(10, "ON", "NIGHT", "AT_WELL");
            WalkIn(2, 88, 0);
            PlayOn(new() { ["There you are"] = "pm60_by_the_well", ["The plush opened"] = "pm61_it_opened", ["Not them too"] = "pm62_everybody", ["Arven lay down"] = "pm64_lying_down" }, "pm63_battle");
        }
        if (Any("pm7"))
        {
            Begin(11, "ON", "NIGHT", "AT_PLAZA");
            WalkIn(-4, 62, 180);
            PlayOn(new()
            {
                ["The whole village"] = "pm70_the_whole_village", ["Mochi, mochi. Mochi... Ba"] = "pm71_nemona", ["Hah... That"] = "pm73_a_good_one", ["There was nobody left"] = "pm74_the_peach",
                ["Pecharunt sat down"] = "pm76_everybody_down", ["Take it with you"] = "pm77_take_it_with_you", ["What do you mean"] = "pm80_everybody_up", ["It was the oldest"] = "pm81_the_oldest_book"
            }, "pm72_nemona_battle", "pm75_pecharunt");
            var got = game.Party.Members.FirstOrDefault(p => p.Species.Name == "Pecharunt");
            Console.WriteLine($"  Pecharunt: {(got == null ? "!! not on the team" : $"level {got.Level}, {got.Ability?.Name}, {string.Join(", ", got.Moves.Select(m => m.Data.Name))}")}");
        }
        if (Any("pm9"))
        {
            Begin(14, "COACHES");
            foreach (string flag in new[] { "FLAG_PALDEA_BB_KIERAN_IN_CLUB", "FLAG_PALDEA_BB_CARMINE_IN_CLUB" }) game.Story.Set(flag);
            Room("Blueberry_LeagueClub", 7, 8);
            Shot("pm90_the_club_room");
            Room("Blueberry_LeagueClub", 6, 6);
            game.Player.SetPosition(6, 6, Direction.Left);
            game.Interact();
            PlayOn(new() { ["Twice the"] = "pm92_twice" }, "pm91_guest_battle");
        }
        game.OpenWeather = null;
    }
}
