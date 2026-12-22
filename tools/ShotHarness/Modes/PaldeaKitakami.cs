using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    /// <summary>
    /// Kitakami (plan 34 · PD10; the <c>paldea</c> mode with <c>PALDEA_ONLY=kitakami</c>, not part of <c>all</c>): Briar in the
    /// academy's hall (<c>pk00</c>), Mossui Town from the bus and its three buildings faced (<c>pk01</c> to <c>pk08</c>), every
    /// place of the valley by day (<c>pk10</c> to <c>pk34</c>), four places at dusk and after dark (<c>pk4*</c>), the rooms
    /// (<c>pk50</c> to <c>pk52</c>), and the first chapter's scenes at their lines (<c>pk60</c> on).
    /// </summary>
    void PaldeaKitakami()
    {
        var valley = engine.OpenMapNamed("Kitakami");
        if (valley == null) { Console.WriteLine("!! no open map called Kitakami"); return; }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;
        game.Story.Set("PaldeaHallOfFame");

        // A place stood in at x, z on the ground under top, the camera looking along yaw
        void Stand(string shot, double x, double z, double yaw, double top = 200, double bottom = -20)
        {
            if (!Wanted(shot)) return;
            if (DryGroundNear(valley, x, z, top, bottom) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(valley, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
            TellOpenShot(shot);
        }

        if (Wanted("pk00_academy_hall")) { At("Mesagoza_AcademyHall", 7, 9, Direction.Right); game.ArriveOnMap(); Frames(40); game.LocationSign.Hide(); Frames(10); Shot("pk00_academy_hall"); }
        game.Story.Set("FLAG_PALDEA_KITAKAMI_TRIP");
        game.Story.SetVar("VAR_PALDEA_KITAKAMI", 4);
        game.Story.Set("FLAG_PALDEA_KIERAN_IN_SQUARE");
        game.Story.Set("FLAG_PALDEA_CARMINE_AT_CENTER");

        Stand("pk01_the_bus_stop", 1, 146, 180);
        Stand("pk02_the_bus_and_tunnel", 1, 128, 10);
        Stand("pk03_mossui_square", 0, 113, 180);
        ShootToward(valley, "pk04_community_center", "mossui_centre_door", 26, 97, 11);
        ShootToward(valley, "pk05_shop", "mossui_shop_door", -26, 96, 11);
        ShootToward(valley, "pk06_grandparents_house", "mossui_house_door", 26, 109, 11);
        Stand("pk07_square_to_the_west", 12, 100, 270);
        Stand("pk08_town_from_the_north", 0, 72, 0);

        Stand("pk10_loyalty_plaza", -4.5, 52, 180);
        Stand("pk11_tale_board", -7, 52, 280);
        Stand("pk12_apple_hills_way_in", 62, 92, 80);
        Stand("pk13_the_orchard", 88, 114, 270);
        Stand("pk14_the_orchard_east", 100, 92, 80);
        Stand("pk15_revelers_road", 54, 45, 95);
        Stand("pk16_revelers_road_stalls", 84, 49.6, 90);
        Stand("pk17_kitakami_hall_steps", 120, 51, 180);
        Stand("pk18_kitakami_hall", 120, 31, 180);
        Stand("pk19_the_valley_from_the_hall", 104, 24, 285);
        Stand("pk20_oni_mountain", 24, 44, 195);
        Stand("pk21_oni_mountain_road", 52, -20, 170);
        Stand("pk22_oni_mountain_shelf", -24, -38, 330);
        Stand("pk23_crystal_pool", 22, -26, 300);
        Stand("pk24_the_valley_from_the_summit", 18, -20, 20);
        Stand("pk25_infernal_pass", -55, 8, 180, 12);
        Stand("pk26_the_pass_board", -56, -36, 130, 12);
        Stand("pk27_the_ogres_den_mouth", -56, -30, 90, 12);
        Stand("pk28_the_ogres_den", -34, -31, 90, 8, 2);
        Stand("pk29_timeless_woods", 88, -18, 180);
        Stand("pk29b_timeless_woods_middle", 100, -60, 200);
        Stand("pk30_chilling_waterhead", 18, -103, 170);
        Stand("pk31_fellhorn_gorge", -36, -104.5, 275, 12);
        Stand("pk31b_under_the_arch", -76, -94, 75, 12);
        Stand("pk32_wistful_fields", -92, -30, 330);
        Stand("pk33_wistful_lake", -80, 30, 280);
        Stand("pk34_paradise_barrens", -76, 106, 270);
        Stand("pk34b_the_barrens_board", -90, 104, 180);

        game.OpenWeather = FieldWeather.Fog;
        Stand("pk35_timeless_woods_fog", 90, -34, 195);
        game.OpenWeather = FieldWeather.Clear;

        engine.Settings.TimeOfDay = TimeOfDay.Twilight;
        engine.ApplySettings(window: false);
        Stand("pk40_revelers_road_dusk", 66, 48.6, 90);
        Stand("pk41_mossui_square_dusk", 0, 113, 180);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        Stand("pk42_kitakami_hall_night", 120, 36, 180);
        Stand("pk43_the_bus_stop_night", -1, 128, 350);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        foreach (var (shot, room, x, y) in new[] { ("pk50_community_center", "Kitakami_CommunityCenter", 7, 8), ("pk51_shop", "Kitakami_Shop", 5, 7), ("pk52_grandparents_house", "Kitakami_GrandparentsHouse", 5, 7) })
            if (Wanted(shot)) { At(room, x, y, Direction.Up); Frames(40); game.LocationSign.Hide(); Frames(10); Shot(shot); }

        KitakamiStory(valley);
        game.OpenWeather = null;
    }

    /// <summary>The chapter's scenes in a new game each: Carmine at the head of the bus road, walked into, Briar's exercise, and Kieran in the square.</summary>
    void KitakamiStory(OpenMap valley)
    {
        void Begin(int count)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 70));
            Frames(10);
            foreach (string flag in new[] { "PaldeaHallOfFame", "FLAG_PALDEA_KITAKAMI_TRIP" }) game.Story.Set(flag);
            game.Story.SetVar("VAR_PALDEA_KITAKAMI", count);
        }
        void ReadOn(string prefix, int lines)
        {
            for (int n = 0; n < lines; n++)
            {
                for (int f = 0; f < 600 && game.State != GameState.Dialogue; f++) Frames(1);
                Frames(180);
                Shot($"{prefix}_{n + 1}");
                Console.WriteLine($"  {prefix}_{n + 1}: {game.Dialogue.CurrentLine}");
                if (n == lines - 1) break;
                InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
                Frames(30);
            }
        }
        if (Wanted("pk60_carmine"))
        {
            Begin(1);
            game.Story.Set("FLAG_PALDEA_CARMINE_AT_GATE");
            PutInLab(valley, valley.Marker("kitakami_bus_stop")!.Pos, 180, 180);
            game.LocationSign.Hide();
            for (int f = 0; f < 1500 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick(0, -127));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) Console.WriteLine("  !! pk60_carmine: the scene never began");
            else ReadOn("pk60_carmine", 4);
        }
        if (Wanted("pk61_exercise"))
        {
            Begin(2);
            At("Kitakami_CommunityCenter", 7, 9, Direction.Up);
            game.ArriveOnMap();
            game.LocationSign.Hide();
            ReadOn("pk61_exercise", 9);
        }
    }
}
