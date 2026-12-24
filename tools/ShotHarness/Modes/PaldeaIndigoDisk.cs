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
    /// The Indigo Disk's end (plan 34 · PD11, its second session; the <c>paldea</c> mode with <c>PALDEA_ONLY=disk</c>, not part
    /// of <c>all</c>), each part a new game of its own played by its own scripts, every battle won: the match for the title
    /// (<c>pi00</c> to <c>pi05</c>), the Underdepths and their two walls (<c>pi10</c> to <c>pi16</c>), the Crystal Hall: Kieran's
    /// Terapagos, the raid and the ball (<c>pi20</c> to <c>pi29</c>), then the club room with its book (<c>pi30</c> on), Snacksworth
    /// (<c>pi40</c>), three of his guests on Paldea's own map (<c>pi42</c> on), the six of another time (<c>pi50</c>), a biome's
    /// partners and its Tera crystal (<c>pi60</c> on). It prints what each part left behind, Terapagos's form with it.
    /// </summary>
    void PaldeaIndigoDisk(OpenMap paldea)
    {
        var dome = engine.OpenMapNamed("Terarium")!;
        void Begin(int count, params string[] flags)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Clear();
            foreach (var (species, level) in new[] { ("Skeledirge", 88), ("Garganacl", 88), ("Pawmot", 88) }) game.Party.Add(new Pokemon(PokemonDatabase.Get(species)!, level));
            game.Bag.AddItem(ItemDatabase.Get("Tera Orb")!, 1);
            Frames(10);
            foreach (string flag in new[] { "PaldeaHallOfFame", "FLAG_PALDEA_OGERPON_CAUGHT", "FLAG_PALDEA_BLUEBERRY_INVITED", "FLAG_PALDEA_BLUEBERRY_POKEDEX", "FLAG_PALDEA_BB_LACEY_AT_COURT", "FLAG_PALDEA_BB_DRAYTON_AT_COURT" }.Concat(flags)) game.Story.Set(flag);
            game.Story.SetVar("VAR_PALDEA_KITAKAMI", 16);
            game.Story.SetVar("VAR_PALDEA_ZERO", 8);
            game.Story.SetVar("VAR_PALDEA_VERSION", 1);
            game.Story.SetVar("VAR_PALDEA_BLUEBERRY", count);
            game.Flow.EncounterAids.RepelSteps = 1_000_000;
        }
        void WinOne()
        {
            var fight = game.Battle!;
            for (int guard = 0; guard < 700 && !fight.IsBattleOver; guard++)
            {
                if (fight.HUD.MenuState == BattleMenuState.Main)
                {
                    foreach (var foe in fight.EnemyParty?.Members ?? new List<Pokemon>()) foe.CurrentHP = Math.Min(foe.CurrentHP, 1);
                    if (fight.EnemyPokemon is { } met) met.CurrentHP = Math.Min(met.CurrentHP, 1);
                    foreach (var mine in game.Party.Members) mine.CurrentHP = mine.MaxHP;
                    var lead = fight.PlayerPokemon;
                    foreach (var own in fight.Core.PlayerSlots) if (own.Pokemon is { IsFainted: false } up) up.CurrentHP = up.MaxHP;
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
        // Plays what is running to its end: a shot wherever a line begins as one of the keys does, each battle at its menu by the next name
        void PlayOn(Dictionary<string, string> lines, params string[] battles)
        {
            var fights = new Queue<string>(battles);
            var left = new Dictionary<string, string>(lines);
            int idle = 0;
            for (int i = 0; i < 12000 && idle < 40; i++)
            {
                if (game.State == GameState.Battle)
                {
                    idle = 0;
                    if (fights.TryDequeue(out string? shot))
                    {
                        Skip(1.0);
                        ToMainMenu(game.Battle!);
                        if (Wanted(shot)) Shot(shot);
                        Console.WriteLine($"  {shot}: {game.Battle!.EnemyPokemon?.LookName}, single {game.Battle.Core.IsSingle}, Tera Raid {game.Battle.Core.IsTeraRaid}, boss HP {game.Battle.Core.EnemySlots[0].Pokemon?.MaxHP}");
                    }
                    WinOne();
                    continue;
                }
                idle = !engine.ScriptRunning && !game.Dialogue.IsActive && game.State == GameState.Overworld ? idle + 1 : 0;
                if (game.Dialogue.IsActive && game.Dialogue.IsCurrentLineComplete)
                {
                    string line = game.Dialogue.CurrentLine;
                    if (left.Keys.FirstOrDefault(k => line.StartsWith(k, StringComparison.Ordinal)) is { } key)
                    {
                        Frames(20);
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
        }
        void Room(string room, int x, int y, Direction facing = Direction.Up)
        {
            At(room, x, y, facing);
            game.LocationSign.Hide();
            game.ArriveOnMap();
            Frames(20);
            game.LocationSign.Hide();
        }
        bool Any(string prefix) => Enumerable.Range(0, 10).Any(n => Wanted(prefix + n + "_"));

        if (Any("pi0"))
        {
            Begin(6, "FLAG_PALDEA_BB_MATCH_DAY");
            Room("Blueberry_MatchHall", 8, 14);
            PlayOn(new() { ["Students, teachers"] = "pi00_match_hall", ["I've watched you"] = "pi01_kieran", ["...No. No,"] = "pi03_beaten", ["And last week"] = "pi04_the_disk", ["Oh, I know that voice"] = "pi05_carmine" }, "pi02_match");
            Console.WriteLine($"  the match: count {game.Story.Var("VAR_PALDEA_BLUEBERRY")}");
        }
        if (Any("pi1"))
        {
            Begin(7, "FLAG_PALDEA_UD_FRIENDS_1");
            Room("AreaZero_Underdepths", 11, 27);
            PlayOn(new() { ["It took the disk"] = "pi10_under_the_floor", ["It's the crystal"] = "pi11_kieran_under" });
            Room("AreaZero_Underdepths", 11, 20);
            Frames(20);
            Shot("pi12_first_wall");
            game.Interact();
            PlayOn(new() { ["Go, go, go"] = "pi14_open" }, "pi13_glimmora");
            Room("AreaZero_Underdepths", 11, 14);
            Shot("pi15_underdepths_middle");
            Room("AreaZero_Underdepths", 11, 10);
            game.Interact();
            PlayOn(new() { ["...That was amazing"] = "pi16_second_wall" });
            Room("AreaZero_Underdepths", 11, 6);
            Shot("pi17_before_the_hall");
            Console.WriteLine($"  the Underdepths: count {game.Story.Var("VAR_PALDEA_BLUEBERRY")}");
        }
        if (Any("pi2"))
        {
            Begin(9, "FLAG_PALDEA_UD_FRIENDS_3", "FLAG_PALDEA_UD_FIRST_WALL_OPEN", "FLAG_PALDEA_UD_SECOND_WALL_OPEN");
            Room("AreaZero_CrystalHall", 7, 12);
            PlayOn(new() { ["A small Pokémon lay"] = "pi20_asleep", ["You always get there"] = "pi21_kieran_and_it", ["It can't stop"] = "pi23_too_much_light", ["The great shell"] = "pi25_blinking", ["Here. It's my last"] = "pi26_his_last_ball", ["...Wowzers"] = "pi27_wowzers" },
                "pi22_kierans_terapagos", "pi24_the_raid");
            var got = game.Party.Members.FirstOrDefault(p => p.Species.Name == "Terapagos");
            Console.WriteLine($"  the Crystal Hall: count {game.Story.Var("VAR_PALDEA_BLUEBERRY")}, on {game.Map.Name}, Terapagos {(got == null ? "!! not on the team" : $"{got.LookName} level {got.Level} HP {got.CurrentHP}/{got.MaxHP} Tera {got.TeraType} in a {got.Ball}")}");
        }
        void After(params string[] flags) => Begin(11, new[] { "FLAG_PALDEA_BB_KIERAN_IN_CLUB", "FLAG_PALDEA_BB_CARMINE_IN_CLUB", "FLAG_PALDEA_BB_BRIAR_IN_HALL", "FLAG_PALDEA_BB_SNACKSWORTH", "FLAG_PALDEA_UD_FIRST_WALL_OPEN", "FLAG_PALDEA_UD_SECOND_WALL_OPEN",
            "FLAG_PALDEA_UD_TERAPAGOS_GONE", "FLAG_PALDEA_UD_GOUGING_FIRE", "FLAG_PALDEA_UD_RAGING_BOLT", "FLAG_PALDEA_UD_WALKING_WAKE", "FLAG_PALDEA_UD_IRON_CROWN", "FLAG_PALDEA_UD_IRON_BOULDER", "FLAG_PALDEA_UD_IRON_LEAVES" }.Concat(flags).ToArray());
        if (Any("pi3"))
        {
            After();
            game.Story.SetVar(BlueberryPoints.Variable, 260);
            Room("Blueberry_LeagueClub", 7, 6);
            Frames(20);
            Shot("pi30_club_room");
            Room("Blueberry_LeagueClub", 12, 4);
            game.Interact();
            PlayOn(new() { ["The League's table"] = "pi31_the_book", ["Which biome"] = "pi32_dues", ["One hundred points"] = "pi33_paid" });
            Room("Blueberry_EntranceHall", 8, 9);
            Frames(20);
            Shot("pi34_entrance_hall");
        }
        void Beside(OpenMap map, string who, string shot, double off = 4)
        {
            if (!Wanted(shot)) return;
            var person = map.People.Single(p => p.Key == who);
            double x = person.Home.MetresX, y = person.Home.MetresY, z = person.Home.MetresZ, turn = person.HomeYaw / 65536.0 * Math.Tau;
            for (int n = 0; n < 8; n++)
            {
                double a = turn + n * Math.PI / 4;
                if (DryGroundNear(map, x + off * Math.Sin(a), z + off * Math.Cos(a), y + 1.5, y - 1.5) is not { } at) continue;
                double yaw = Math.Atan2(x - at.MetresX, z - at.MetresZ) * 180 / Math.PI;
                PutInLab(map, at, yaw, yaw);
                game.LocationSign.Hide();
                Frames(60);
                Shot(shot);
                TellOpenShot(shot);
                return;
            }
            Console.WriteLine($"  !! {shot}: no ground beside {who}");
        }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        if (Any("pi4"))
        {
            After();
            game.Story.SetVar(BlueberryPoints.Variable, 60);
            foreach (var guest in paldea.People.Where(p => p.ShownBy?.StartsWith("FLAG_PALDEA_SNACK_", StringComparison.Ordinal) == true)) game.Story.Set(guest.ShownBy!);
            game.OpenWeather = FieldWeather.Clear;
            Beside(dome, "snacksworth", "pi40_snacksworth", 2.4);
            int n = 41;
            foreach (var guest in paldea.People.Where(p => p.ShownBy?.StartsWith("FLAG_PALDEA_SNACK_", StringComparison.Ordinal) == true))
                Beside(paldea, guest.Key, $"pi4{(n - 41) % 9 + 1}_guest_{guest.Key}", 6 + n++ * 0);
            game.OpenWeather = null;
        }
        if (Any("pi5"))
        {
            After();
            // One of the guests spoken to by the button, as a player does: its script found in its own place's file, and its battle
            game.Story.Set("FLAG_PALDEA_SNACK_RAIKOU");
            Beside(paldea, paldea.People.Single(p => p.ShownBy == "FLAG_PALDEA_SNACK_RAIKOU").Key, "pi54_guest_spoken_to", 1.3);
            InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
            Frames(1);
            InputManager.Feed(null);
            PlayOn(new() { ["It has crumbs"] = "pi55_crumbs" }, "pi56_guest_battle");
            Room("AreaZero_Underdepths", 10, 16);
            Shot("pi50_gouging_fire");
            Room("AreaZero_Underdepths", 15, 13);
            Shot("pi51_raging_bolt");
            Room("AreaZero_Underdepths", 11, 7);
            Shot("pi52_walking_wake_and_iron_leaves");
            Room("AreaZero_Underdepths", 11, 24);
            Shot("pi53_iron_crown_and_iron_boulder");
        }
        if (Any("pi6"))
        {
            After("FLAG_PALDEA_BB_DUES_SAVANNA", "FLAG_PALDEA_BB_DUES_COAST", "FLAG_PALDEA_BB_DUES_CANYON", "FLAG_PALDEA_BB_DUES_SNOW", "FLAG_PALDEA_WAY_HOME");
            game.OpenWeather = FieldWeather.Clear;
            int n = 60;
            foreach (var crystal in Raids.Paldea.Dens.Where(c => c.Id.StartsWith("terarium_", StringComparison.Ordinal)))
            {
                string shot = $"pi{n++}_crystal_{crystal.Id}";
                if (!Wanted(shot)) continue;
                uint day = game.Flow.Encounters.DailyNumber;
                int stars = Raids.TeraMostStarsOf(game.Story);
                for (uint d = 0; d < 400; d++) if (Raids.CrystalStandsUpTo(crystal, day + d, 1, stars, false)) { game.Flow.Encounters.DailyNumber = day + d; break; }
                var at = dome.Triggers.Single(t => t.Name == "crystal_" + crystal.Id).Shape.Base;
                if (DryGroundNear(dome, at.MetresX, at.MetresZ + 7, 49, 1) is not { } spot) { Console.WriteLine($"  !! {shot}: no ground"); continue; }
                PutInLab(dome, spot, 180, 180);
                game.LocationSign.Hide();
                Frames(240);
                Shot(shot);
                TellOpenShot(shot);
                Console.WriteLine($"  {shot}: {string.Join(", ", game.Flow.Open!.Wild.All.Select(w => w.Species))}");
            }
            game.OpenWeather = null;
        }
    }
}
