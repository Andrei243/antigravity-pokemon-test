using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// The Crown Tundra (plan 33 · GL9; <c>GALAR_FROM=tundra</c> alone, not part of <c>all</c>): Wedgehurst's end platform and
    /// the three rooms (<c>gt00</c> to <c>gt03</c>), the station, the lair and Freezington (<c>gt04</c> to <c>gt11</c>), every
    /// other place by day (<c>gt12</c> to <c>gt36</c>), four at dusk and after dark (<c>gt4*</c>), a blizzard and the mist
    /// (<c>gt5*</c>), the first chapter's two scenes at their lines (<c>gt60</c>, <c>gt61</c>), and the Town Map (<c>gt70</c>).
    /// </summary>
    void GalarTundra()
    {
        var tundra = engine.OpenMapNamed("CrownTundra");
        if (tundra == null) { Console.WriteLine("!! no open map called CrownTundra"); return; }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;
        game.Story.Set("GalarHallOfFame");
        game.Story.SetVar("VAR_GALAR_VERSION", 1);
        game.Story.SetVar("VAR_GALAR_TUNDRA", 3);
        game.Story.Set("FLAG_GALAR_PEONIA_AT_LAIR");
        game.Story.Set("FLAG_GALAR_PEONY_AT_LODGE");

        void Stand(string shot, double x, double z, double yaw, double top = 200, double bottom = -20)
        {
            if (!Wanted(shot)) return;
            if (DryGroundNear(tundra, x, z, top, bottom) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(tundra, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
            TellOpenShot(shot);
        }
        // What stands too tall for the walk's own camera: the same, looked up at (a pitch under nought) or down on
        void Up(string shot, double x, double z, double yaw, double pitch, double arm)
        {
            if (!Wanted(shot)) return;
            if (DryGroundNear(tundra, x, z, 200, -20) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(tundra, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(38);
            game.OpenCamera.Pose(yaw * Math.PI / 180, pitch * Math.PI / 180, arm);
            Frames(2);
            Shot(shot);
            TellOpenShot(shot);
        }
        void Room(string shot, string map, int x, int y, Direction facing)
        {
            if (!Wanted(shot)) return;
            At(map, x, y, facing);
            Frames(30);
            game.LocationSign.Hide();
            Frames(10);
            Shot(shot);
        }

        Room("gt00_wedgehurst_end_platform", "Wedgehurst_Station", 7, 7, Direction.Right);
        Room("gt01_tundra_station_hall", "CrownTundraStation", 6, 7, Direction.Up);
        Room("gt02_peonys_lodge", "Freezington_PeonysLodge", 6, 6, Direction.Up);
        Room("gt03_mayors_house", "Freezington_MayorsHouse", 6, 7, Direction.Up);

        ShootToward(tundra, "gt04_tundra_station_front", "tundra_station_yard", -118, 142, 24);
        Stand("gt05_up_slippery_slope", -112, 131, 90);
        Stand("gt06_the_slopes_bend", -78, 127, 100);
        ShootToward(tundra, "gt07_max_lair_front", "max_lair_door", -30, 110, 24);
        Stand("gt08_into_freezington", -66, 95, 235);
        ShootToward(tundra, "gt09_the_wooden_king", "freezington_square", -90, 75, 9);
        ShootToward(tundra, "gt10_peonys_lodge_front", "peonys_lodge_door", -117, 60, 22);
        Stand("gt11_freezington_from_the_north", -97, 52, 10);
        Stand("gt12_frostpoint_field", -99, 36, 180);
        Stand("gt13_frostpoint_west", -108, 10, 260);
        ShootToward(tundra, "gt14_iceberg_ruins", "frostpoint_temple", -138, -8, 22);
        Stand("gt15_snowslide_foot", -105, -40, 180);
        Stand("gt16_snowslide_top_looking_back", -107, -96, 0);
        Stand("gt17_tunnel_mouth", -106, -92, 170);
        Stand("gt18_tunnel_hall", -86, -117, 90, 36, 24);
        Stand("gt19_the_peaks_path", -52, -113, 95);
        Stand("gt20_the_tundra_from_the_path", -14, -111.4, 20);
        ShootToward(tundra, "gt21_crown_shrine", "crown_shrine", 36, -131, 20);
        Stand("gt22_the_tundra_from_the_shrine", 36, -119, 0);
        Stand("gt23_down_into_the_giants_bed", -38, 72, 110);
        Stand("gt24_giants_bed", 4, 28, 180);
        ShootToward(tundra, "gt25_rock_peak_ruins", "rock_temple", -26, -36, 20);
        ShootToward(tundra, "gt26_split_decision_ruins", "split_temple", 56, -6, 20);
        Stand("gt27_old_cemetery", -4, -62, 180);
        Stand("gt28_giants_foot", 94, 18, 80);
        Stand("gt29_lakeside_cave_mouth", 105, 0, 180);
        Stand("gt30_lakeside_cave", 103, -20, 230, 14, 4);
        Stand("gt31_ballimere_lake", 88, -60, 160);
        Up("gt32_the_great_red_tree", 88, -72, 77, -2, 8);
        Up("gt33_the_red_tree_close", 118, -50, 131, -10, 8);
        Stand("gt34_roaring_sea_caves", 113, 74, 60, 13, 2);
        Stand("gt35_frigid_sea", 72, 106, 30);
        Stand("gt36_three_point_pass", 9, 96, 0);
        ShootToward(tundra, "gt37_iron_ruins", "iron_temple", 2, 132, 20);

        engine.Settings.TimeOfDay = TimeOfDay.Twilight;
        engine.ApplySettings(window: false);
        Stand("gt40_freezington_dusk", -84, 87, 225);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        ShootToward(tundra, "gt41_max_lair_night", "max_lair_door", -30, 110, 24);
        Stand("gt42_freezington_night", -84, 87, 225);
        Stand("gt43_old_cemetery_night", -4, -62, 180);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Blizzard;
        Stand("gt50_frostpoint_blizzard", -99, 36, 180);
        game.OpenWeather = FieldWeather.Fog;
        Stand("gt51_old_cemetery_mist", -4, -62, 180);
        game.OpenWeather = FieldWeather.Clear;

        TundraStory(tundra);
        if (Wanted("gt70_town_map"))
        {
            foreach (var town in SpawnLocations.In(RegionDatabase.Galar)) game.Story.Set(town.ArrivalFlag);
            PutInLab(tundra, tundra.Marker("freezington_square")!.Pos, 180, 180);
            Frames(10);
            game.OpenTownMap(TownMapMode.Item);
            Frames(30);
            Shot("gt70_town_map");
            Console.WriteLine($"  gt70: the player's cell {game.TownMapScreen.State?.Here}");
            game.TownMapScreen.Cancel(); Frames(4);
            game.State = GameState.Overworld;
        }
        game.OpenWeather = null;
    }

    /// <summary>Peony and Peonia before the station and the three legends in the lodge, each in a new game, line by line.</summary>
    void TundraStory(OpenMap tundra)
    {
        void Begin(int story)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Cinderace")!, 70));
            Frames(10);
            game.Story.Set("GalarHallOfFame");
            game.Story.SetVar("VAR_GALAR_VERSION", 1);
            game.Story.SetVar("VAR_GALAR_TUNDRA", story);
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
        if (Wanted("gt60_the_quarrel"))
        {
            Begin(1);
            game.Story.Set("FLAG_GALAR_PEONY_AT_STATION");
            PutInLab(tundra, tundra.Marker("tundra_station_door")!.Pos, 160, 160);
            game.LocationSign.Hide();
            for (int f = 0; f < 240 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick(30, -120));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) Console.WriteLine("  !! gt60: the scene never began");
            else ReadOn("gt60_the_quarrel", 6);
        }
        if (Wanted("gt61_the_three_legends"))
        {
            Begin(2);
            game.Story.Set("FLAG_GALAR_PEONY_AT_LODGE");
            At("Freezington_PeonysLodge", 5, 8, Direction.Up);
            game.ArriveOnMap();
            game.LocationSign.Hide();
            ReadOn("gt61_the_three_legends", 3);
        }
    }
}
