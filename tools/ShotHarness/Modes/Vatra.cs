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
        ShootAt(carpathia, "cv04_players_door", "players_door");
        ShootAt(carpathia, "cv05_floareas_door", "floarea_door");
        ShootAt(carpathia, "cv06_neighbours_door", "neighbour_door");
        ShootAt(carpathia, "cv07_fishermans_hut", "hut_door");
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
            game.Story.SetVar("VAR_CARPATHIA_STORY", story);
            foreach (string flag in show) game.Story.Unset(flag);
            ShootAt(carpathia, shot + "_before", marker);
            // The scene as its trigger starts it, read on to its first line
            var m = carpathia.Marker(marker)!;
            engine.StartScript(story == 2 ? "UnderTheWalnut" : "ThePony", file: "vatra_nucului");
            Frames(30);
            Shot(shot);
            Console.WriteLine($"  {shot}: from {m.Name}, script running {game.ScriptRunning}, {game.ScriptNow ?? "none"}");
        }
    }
}
