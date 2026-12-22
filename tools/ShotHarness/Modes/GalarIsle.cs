using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

partial class Harness
{
    /// <summary>
    /// The Isle of Armor (plan 33 · GL8; <c>GALAR_FROM=isle</c> alone, not part of <c>all</c>): the line's attendant in
    /// Wedgehurst Station and the isle's station hall (<c>gi00</c>, <c>gi01</c>), the station, the field and the dojo faced
    /// (<c>gi02</c> to <c>gi08</c>), every place of the isle by day (<c>gi10</c> to <c>gi29</c>), the sea ridden round it to
    /// Honeycalm Island (<c>gi30</c> on), four places at dusk and after dark (<c>gi4*</c>), the desert in its storm and the
    /// wetlands in the rain (<c>gi5*</c>), and the first chapter's two scenes at their lines (<c>gi60</c> to <c>gi69</c>).
    /// </summary>
    void GalarIsle()
    {
        var isle = engine.OpenMapNamed("IsleOfArmor");
        if (isle == null) { Console.WriteLine("!! no open map called IsleOfArmor"); return; }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;
        game.Story.Set("GalarHallOfFame");
        game.Story.SetVar("VAR_GALAR_VERSION", 1);
        game.Story.SetVar("VAR_GALAR_ARMOR", 2);
        game.Story.Set(OpenGrants.BikeWaterFlag);

        // A place stood in at x, z on the ground nearest y, the camera looking along yaw
        void Stand(string shot, double x, double z, double yaw, double top = 200, double bottom = -20)
        {
            if (!Wanted(shot)) return;
            if (DryGroundNear(isle, x, z, top, bottom) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(isle, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
            TellOpenShot(shot);
        }

        if (Wanted("gi00_wedgehurst_far_platform")) { At("Wedgehurst_Station", 7, 6, Direction.Right); Frames(30); game.LocationSign.Hide(); Frames(10); Shot("gi00_wedgehurst_far_platform"); }
        if (Wanted("gi01_armor_station_hall")) { At("ArmorStation", 6, 7, Direction.Up); Frames(30); game.LocationSign.Hide(); Frames(10); Shot("gi01_armor_station_hall"); }

        Stand("gi02_out_of_the_station", 27, 103, 180);
        ShootToward(isle, "gi03_armor_station_front", "armor_station_door", 27, 108, 24);
        Stand("gi04_the_field_west", 14, 92, 270);
        Stand("gi05_the_dojos_steps", -50, 118, 180);
        ShootToward(isle, "gi06_master_dojo_front", "master_dojo_door", -51, 78, 26);
        Stand("gi07_the_dojos_yard", -36, 93, 250);
        Stand("gi08_the_beach_and_jetty", -24, 122, 70);

        Stand("gi10_wetlands_from_the_field", -1, 48, 180);
        Stand("gi11_wetlands_west_pool", -4, 22, 230);
        Stand("gi12_wetlands_east_pool", 4, -6, 110);
        Stand("gi13_forest_way_in", 60, 1, 90);
        Stand("gi14_forest_fork", 90, 16, 100);
        Stand("gi15_challenge_beach", -88, 34, 260);
        ShootToward(isle, "gi16_tower_of_darkness", "tower_of_darkness_back", -138, 58, 34);
        Stand("gi16b_tower_of_darkness_from_the_beach", -84, 86, 244);
        Stand("gi17_brawlers_cave_mouth", -92, 6, 180);
        Stand("gi18_brawlers_chamber", -96, -34, 215, 6, 0);
        Stand("gi19_loop_lagoon", -80, -86, 230);
        Stand("gi19b_loop_lagoon_ring", -68, -118, 260);
        Stand("gi20_challenge_road_foot", 6, -38, 170);
        Stand("gi21_challenge_road_climb", 53, -100, 180);
        Stand("gi22_challenge_road_shoulder", 26, -146, 265);
        ShootToward(isle, "gi23_tower_of_waters", "tower_of_waters_back", 2, -126, 22);
        Stand("gi24_the_isle_from_the_summit", 8, -108, 0);
        Stand("gi25_training_lowlands", 118, -52, 200);
        Stand("gi26_lowlands_head", 100, -100, 180);
        Stand("gi27_warm_up_tunnel_mouth", 104, 48, 0);
        Stand("gi28_warm_up_tunnel", 104, 70, 20, 6, 0);
        Stand("gi29_potbottom_desert", 106, 100, 30);
        Stand("gi29b_potbottom_mesas", 104, 118, 80);

        // Out on the sea: the bike with its kit off the south beach, the far edge where the sea is only a picture, and Honeycalm
        if (Wanted("gi30_the_isle_from_the_sea") || Wanted("gi31_honeycalm_from_the_sea"))
        {
            if (ItemDatabase.Get(BikeRules.Item) is { } bike && game.Bag.GetQuantity(bike) == 0) game.Bag.AddItem(bike, 1);
            PokemonPlatinumEngine.Graphics.OpenWorld.RotomBikeArt.Get();
            PutInLab(isle, OnLabGround(isle, -84, 112, 200, -200), 225, 225);
            if (!game.ToggleBike()) Console.WriteLine("  !! the bike refused: " + game.WhyNotBike);
            Frames(4);
            void Ride(int x, int y, int frames)
            {
                for (int f = 0; f < frames; f++)
                {
                    InputManager.Feed(ActionFrame.Stick((sbyte)x, (sbyte)y));
                    Frames(1);
                }
                InputManager.Feed(null);
            }
            // (the world's ways are the stick's: south by west)
            Ride(-60, 110, 60 * 6);
            game.OpenCamera.Face(145 * Math.PI / 180);
            game.SettleOpenView();
            Frames(20);
            Shot("gi30_the_isle_from_the_sea");
            TellOpenShot("gi30_the_isle_from_the_sea");
            game.OpenCamera.Face(250 * Math.PI / 180);
            game.SettleOpenView();
            Frames(20);
            Shot("gi31_honeycalm_from_the_sea");
            TellOpenShot("gi31_honeycalm_from_the_sea");
            // on south until the baked sea ends
            Ride(0, 127, 60 * 16);
            Shot("gi32_the_seas_edge");
            TellOpenShot("gi32_the_seas_edge");
        }
        Stand("gi33_honeycalm_island", -138, 138, 225);

        engine.Settings.TimeOfDay = TimeOfDay.Twilight;
        engine.ApplySettings(window: false);
        ShootToward(isle, "gi40_master_dojo_dusk", "master_dojo_door", -51, 78, 26);
        Stand("gi41_challenge_beach_dusk", -88, 40, 270);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        Stand("gi42_the_station_night", 20, 88, 30);
        Stand("gi43_wetlands_night", 4, -6, 230);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        game.OpenWeather = FieldWeather.Sandstorm;
        Stand("gi50_desert_sandstorm", 106, 104, 40);
        game.OpenWeather = FieldWeather.Rain;
        Stand("gi51_wetlands_rain", -4, 22, 230);
        game.OpenWeather = FieldWeather.Clear;

        IsleStory(isle, 1, "klara");
        IsleStory(isle, 2, "avery");
        game.OpenWeather = null;
    }

    /// <summary>The rival outside the station in a version's game, at their first and second lines, and Mustard's entrance in the dojo.</summary>
    void IsleStory(OpenMap isle, int version, string who)
    {
        string rival = $"gi6{version - 1}_{who}", dojo = $"gi6{version + 3}_mustard_{who}";
        if (!Wanted(rival) && !Wanted(dojo)) return;
        // A new game for each scene, so the one before is not left running
        void Begin(int story)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Rillaboom")!, 66));
            Frames(10);
            game.Story.Set("GalarHallOfFame");
            game.Story.SetVar("VAR_GALAR_VERSION", version);
            game.Story.SetVar("VAR_GALAR_ARMOR", story);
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
        if (Wanted(rival))
        {
            Begin(1);
            game.Story.Set(version == 1 ? "FLAG_GALAR_KLARA_AT_STATION" : "FLAG_GALAR_AVERY_AT_STATION");
            PutInLab(isle, isle.Marker("armor_station_door")!.Pos, 180, 180);
            game.LocationSign.Hide();
            for (int f = 0; f < 240 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick(0, -127));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) Console.WriteLine($"  !! {rival}: the scene never began");
            else ReadOn(rival, 3);
        }
        if (Wanted(dojo))
        {
            Begin(2);
            At("MasterDojo", 8, 13, Direction.Up);
            game.ArriveOnMap();
            game.LocationSign.Hide();
            ReadOn(dojo, 6);
        }
    }
}
