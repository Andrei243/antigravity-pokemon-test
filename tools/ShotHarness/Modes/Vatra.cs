using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46 · CP18, Vatra Nucului

    /// <summary>
    /// Carpathia's home village on the open world (plan 46 · CP18; not part of <c>all</c>; <c>vatra</c>), for the user's
    /// judgement before the rest of the region is built: a new game in Carpathia, the player put down on Vatra Nucului's
    /// markers (<c>cv00</c> to <c>cv15</c>: the square under the walnut tree from four sides, the player's house, Bunica
    /// Floarea's with the stork's Barzlet, the hill farm's yard, the river bank, the fields and Route 1 to the narrows),
    /// a few buildings faced from the square (<c>cv20</c> to <c>cv24</c>), the six rooms (<c>cv30</c> to <c>cv35</c>), the
    /// square in the evening and after dark (<c>cv40</c> to <c>cv43</c>), and the prologue's two open scenes at their
    /// first line, the rival under the walnut tree and the shepherd in the farm's yard (<c>cv50</c>, <c>cv51</c>). It
    /// prints the area each shot stands in.
    /// </summary>
    public void VatraMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 6));
        FieldRigs.Patient = true;
        Frames(10);
        var carpathia = engine.OpenMapNamed("Carpathia");
        if (carpathia == null) { Console.WriteLine("!! no open map called Carpathia"); return; }

        ShootAt(carpathia, "cv00_square_from_the_south", "square_south");
        ShootAt(carpathia, "cv01_square_from_the_north", "square_north");
        ShootAt(carpathia, "cv02_square_from_the_east", "square_east");
        ShootAt(carpathia, "cv03_square_from_the_west", "square_west");
        // The doors faced from ten metres out in front of them (their markers face out of the door, the way a room's
        // way out puts the player down, so they are stood on and turned round rather than shot from)
        ShootToward(carpathia, "cv04_players_door", "players_door", -374, 596, 10);
        ShootToward(carpathia, "cv05_floareas_door", "floarea_door", -319, 610, 10);
        ShootToward(carpathia, "cv06_neighbours_door", "neighbour_door", -322, 648, 10);
        ShootToward(carpathia, "cv07_fishermans_hut", "hut_door", -288, 654.5, 10);
        ShootAt(carpathia, "cv08_hill_farm_yard", "farm_yard");
        ShootAt(carpathia, "cv09_farm_door", "farm_door");
        ShootAt(carpathia, "cv10_river_bank", "river_bank");
        ShootAt(carpathia, "cv11_fields", "fields");
        ShootAt(carpathia, "cv12_village_north", "village_north");
        ShootAt(carpathia, "cv13_route_1", "route_1_middle");
        ShootAt(carpathia, "cv14_route_1_narrows", "route_1_narrows");
        ShootAt(carpathia, "cv15_route_1_toward_the_village", "route_1_south");

        // The buildings faced from the square and the lanes
        ShootToward(carpathia, "cv20_players_house", "square_north", -374, 591, 20);
        ShootToward(carpathia, "cv21_floareas_house", "square_east", -319, 602, 22);
        ShootToward(carpathia, "cv22_hill_farm", "farm_yard", -445, 545, 22);
        ShootToward(carpathia, "cv23_walnut_tree", "square_south", -350, 625, 24);
        ShootToward(carpathia, "cv24_fishermans_hut", "river_bank", -288, 651, 18);

        foreach (var (shot, room) in new[]
        {
            ("cv30_players_house_1f", "VatraNucului_PlayersHouse_1F"),
            ("cv31_players_house_2f", "VatraNucului_PlayersHouse_2F"),
            ("cv32_floareas_house", "VatraNucului_FloareasHouse"),
            ("cv33_farmhouse", "VatraNucului_Farmhouse"),
            ("cv34_neighbours_house", "VatraNucului_NeighboursHouse"),
            ("cv35_fishermans_hut", "VatraNucului_FishermansHut"),
        })
            ShootRoom(shot, room);

        // The square in autumn and in winter (the region has seasons; the harness holds spring elsewhere)
        foreach (var (season, n) in new[] { (Season.Summer, 46), (Season.Autumn, 44), (Season.Winter, 45) })
        {
            engine.Settings.Season = season;
            engine.ApplySettings(window: false);
            ShootAt(carpathia, $"cv{n}_square_{season.ToString().ToLowerInvariant()}", "square_south");
        }
        engine.Settings.Season = Season.Spring;
        engine.ApplySettings(window: false);

        // The square in the evening of the tales and after dark
        var hour = engine.Settings.TimeOfDay;
        foreach (var (time, word, n) in new[] { (TimeOfDay.Twilight, "evening", 40), (TimeOfDay.Night, "night", 42) })
        {
            engine.Settings.TimeOfDay = time;
            engine.ApplySettings(window: false);
            ShootAt(carpathia, $"cv{n}_square_{word}", "square_south");
            ShootToward(carpathia, $"cv{n + 1}_floareas_house_{word}", "square_east", -319, 602, 22);
        }
        engine.Settings.TimeOfDay = hour;
        engine.ApplySettings(window: false);

        // The prologue's open scenes at their first line: the rival under the walnut tree (P3) and the shepherd in the yard (P4)
        foreach (var (shot, story, marker, show) in new[]
        {
            ("cv50_under_the_walnut", 2, "walnut", new[] { "FLAG_CARPATHIA_HIDE_RIVAL_WALNUT", "FLAG_CARPATHIA_HIDE_DOINA_WALNUT" }),
            ("cv51_the_pony", 4, "farm_door", new[] { "FLAG_CARPATHIA_HIDE_RIVAL_FARM" }),
        })
        {
            if (!Wanted(shot)) continue;
            // A new game for each, so the scene before is not left running
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.LocationSign.Hide();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 6));
            Frames(10);
            game.Story.SetVar("VAR_CARPATHIA_STORY", story);
            foreach (string flag in show) game.Story.Unset(flag);
            // The pony faced from the farmhouse side of the yard (out of the scene's trigger), the shepherd beyond it
            if (story == 4) ShootToward(carpathia, shot + "_before", "farm_door", -424, 553, 12);
            else ShootAt(carpathia, shot + "_before", marker);
            // The scene as its trigger starts it, read on to its first line
            var m = carpathia.Marker(marker)!;
            engine.StartScript(story == 2 ? "UnderTheWalnut" : "ThePony", file: "vatra_nucului");
            Frames(30);
            Shot(shot);
            Console.WriteLine($"  {shot}: from {m.Name}, script running {game.ScriptRunning}, {game.ScriptNow ?? "none"}");
        }

        // As the girl, whose rival is Radu: the rival under the walnut tree (cv52)
        if (Wanted("cv52_under_the_walnut_as_the_girl"))
        {
            engine.StartNewGame("Ana", PlayerLook.Girl);
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.LocationSign.Hide();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Pelicub")!, 6));
            game.Story.SetVar("VAR_CARPATHIA_STORY", 2);
            game.Story.Unset("FLAG_CARPATHIA_HIDE_RIVAL_WALNUT");
            game.Story.Unset("FLAG_CARPATHIA_HIDE_DOINA_WALNUT");
            Frames(10);
            ShootAt(carpathia, "cv52_under_the_walnut_as_the_girl", "walnut");
            Console.WriteLine($"  cv52: the rival is {PlayerIdentity.RivalName}");
        }

        // The introduction in Carpathia: Professor Lupescu's hello, the world and Barzlet out of its ball (cv60 to cv63)
        if (Wanted("cv6"))
        {
            var intro = game.Intro;
            game.State = GameState.Intro;
            intro.Open(region: RegionDatabase.Get(RegionDatabase.Carpathia));
            void Until(IntroPhase phase) { for (int guard = 0; guard < 2000 && intro.Phase != phase; guard++) { if (intro.Talking && intro.LineComplete) intro.PressConfirm(); Frames(1); } }
            void Line() { for (int guard = 0; guard < 600 && intro.Talking && !intro.LineComplete; guard++) Frames(1); Frames(2); }
            Until(IntroPhase.Greeting); Frames(40); Line(); Shot("cv60_intro_hello");
            Until(IntroPhase.World); Line(); Shot("cv61_intro_the_world");
            Until(IntroPhase.Alongside); Frames(14); Line(); Frames(30); Shot("cv62_intro_barzlet");
            Until(IntroPhase.ChooseLook); Frames(40); Shot("cv63_intro_boy_or_girl");
            game.State = GameState.Overworld;
        }
    }
}
