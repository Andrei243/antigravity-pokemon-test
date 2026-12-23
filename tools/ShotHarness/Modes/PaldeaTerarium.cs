using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// Blueberry Academy and the Terarium (plan 34 · PD11; the <c>paldea</c> mode with <c>PALDEA_ONLY=terarium</c>, not part of
    /// <c>all</c>): the plaza under the dome and every biome by day (<c>pt00</c> to <c>pt45</c>), the caves (<c>pt50</c> on), dusk
    /// and dark (<c>pt60</c> on), a sandstorm and snow (<c>pt66</c>, <c>pt67</c>), the academy's rooms and Cyrano in Mesagoza's
    /// hall (<c>pt70</c> to <c>pt73</c>), the chapter's scenes at their lines (<c>pt80</c> on), a battle of the four's at its
    /// menu (<c>pt90</c>), and Paldea's Town Map with the Terarium on it (<c>pt95</c>).
    /// </summary>
    void PaldeaTerarium()
    {
        var dome = engine.OpenMapNamed("Terarium");
        if (dome == null) { Console.WriteLine("!! no open map called Terarium"); return; }

        void Hour(TimeOfDay time) { engine.Settings.TimeOfDay = time; engine.ApplySettings(window: false); }
        void League()
        {
            foreach (string flag in new[] { "PaldeaHallOfFame", "FLAG_PALDEA_OGERPON_CAUGHT", "FLAG_PALDEA_BLUEBERRY_INVITED", "FLAG_PALDEA_BB_LACEY_AT_COURT", "FLAG_PALDEA_BB_DRAYTON_AT_COURT", "FLAG_PALDEA_BB_CARMINE_IN_CLUB" })
                game.Story.Set(flag);
            game.Story.SetVar("VAR_PALDEA_KITAKAMI", 16);
            game.Story.SetVar("VAR_PALDEA_BLUEBERRY", 4);
        }
        void Stand(string shot, double x, double z, double yaw, double top = 49, double bottom = -20)
        {
            if (!Wanted(shot)) return;
            if (DryGroundNear(dome, x, z, top, bottom) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(dome, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
            TellOpenShot(shot);
        }

        Hour(TimeOfDay.Day);
        game.OpenWeather = FieldWeather.Clear;
        League();

        Stand("pt00_out_of_the_lift", 0, -16, 0);
        ShootToward(dome, "pt01_the_lift_house", "terarium_lift_door", 0, -20, 14);
        Stand("pt02_the_mast", 0, 20, 180);
        Stand("pt03_plaza_to_the_savanna", 14, 14, 45);
        Stand("pt04_plaza_to_the_coast", -14, 14, 315);
        Stand("pt05_plaza_to_the_canyon", -14, -14, 225);
        Stand("pt06_plaza_to_the_snow", 14, -14, 135);

        Stand("pt10_savanna", 50, 44, 60);
        Stand("pt11_savanna_court", 105, 47, 180);
        Stand("pt12_waterhole", 72, 66, 50);
        Stand("pt13_savanna_from_the_hill", 62, 126, 150);
        Stand("pt14_pepper_bush", 50, 90, 20);
        Stand("pt15_east_gap", 118, 18, 180);

        Stand("pt20_coast_from_the_meadow", -46, 46, 315);
        Stand("pt21_beach", -60, 58, 290);
        Stand("pt22_sand_bar", -70, 70, 315);
        Stand("pt23_island_court", -94, 100, 180);
        Stand("pt24_from_the_island", -92, 86, 135);
        Stand("pt25_palms_close", -58, 58, 60);

        Stand("pt30_canyon_way_in", -40, -40, 225);
        Stand("pt31_under_the_arch", -73, -70, 195, 16);
        Stand("pt32_canyon_west_arm", -92, -55, 270, 16);
        Stand("pt33_mesa_court", -102, -78, 180);
        Stand("pt34_from_the_mesa", -96, -80, 60);
        Stand("pt35_far_table_ring", -52, -86, 90);
        Stand("pt36_cavern_mouth", -44, -122, 100, 16);

        Stand("pt40_snowfield", 46, -44, 110);
        Stand("pt41_snow_court", 106, -36, 180);
        Stand("pt42_tarn", 56, -76, 130);
        Stand("pt43_from_the_snow_hill", 112, -98, 300);
        Stand("pt44_snow_hill", 92, -60, 160);

        Stand("pt50_chargestone_hall", -8, -112, 120, 15, 10);
        Stand("pt51_labyrinth_ring", -9, 74, 170, 15, 10);
        Stand("pt52_labyrinth_end", -3, 92, 10, 15, 10);

        Hour(TimeOfDay.Twilight);
        Stand("pt60_plaza_dusk", 0, 20, 180);
        Stand("pt61_beach_dusk", -60, 58, 290);
        Hour(TimeOfDay.Night);
        Stand("pt62_plaza_night", 0, -16, 0);
        Stand("pt63_savanna_court_night", 105, 50, 180);
        Stand("pt64_canyon_ring_night", -76, -78, 195, 16);
        Hour(TimeOfDay.Day);
        game.OpenWeather = FieldWeather.Sandstorm;
        Stand("pt66_canyon_sandstorm", -70, -60, 225, 16);
        game.OpenWeather = FieldWeather.Snow;
        Stand("pt67_snowfield_snow", 60, -46, 110);
        game.OpenWeather = FieldWeather.Clear;

        foreach (var (shot, room, x, y) in new[] { ("pt71_entrance_hall", "Blueberry_EntranceHall", 8, 10), ("pt72_classroom", "Blueberry_Classroom", 7, 8), ("pt73_club_room", "Blueberry_LeagueClub", 7, 8) })
            if (Wanted(shot)) { At(room, x, y, Direction.Up); Frames(40); game.LocationSign.Hide(); Frames(10); Shot(shot); }

        TerariumStory(dome, League);
        game.OpenWeather = null;
    }

    /// <summary>The chapter's scenes, a new game each, read a few lines on, one of the four's battles at its menu, and the Town Map.</summary>
    void TerariumStory(OpenMap dome, Action league)
    {
        void Begin(int count, params string[] flags)
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 80));
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Garganacl")!, 80));
            Frames(10);
            foreach (string flag in new[] { "PaldeaHallOfFame", "FLAG_PALDEA_OGERPON_CAUGHT" }.Concat(flags)) game.Story.Set(flag);
            game.Story.SetVar("VAR_PALDEA_KITAKAMI", 16);
            game.Story.SetVar("VAR_PALDEA_BLUEBERRY", count);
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
        void InRoom(string prefix, string room, int x, int y, int lines)
        {
            At(room, x, y, Direction.Up);
            game.ArriveOnMap();
            Frames(20);
            game.LocationSign.Hide();
            if (!engine.ScriptRunning) Console.WriteLine($"  !! {prefix}: the scene never began"); else ReadOn(prefix, lines);
        }
        if (Wanted("pt70_mesagoza_hall")) { Begin(0); At("Mesagoza_AcademyHall", 7, 9, Direction.Left); game.ArriveOnMap(); Frames(40); game.LocationSign.Hide(); Frames(10); Shot("pt70_mesagoza_hall"); }
        if (Wanted("pt80_welcome")) { Begin(1, "FLAG_PALDEA_BLUEBERRY_INVITED", "FLAG_PALDEA_BB_LACEY_IN_HALL"); InRoom("pt80_welcome", "Blueberry_EntranceHall", 8, 11, 4); }
        if (Wanted("pt81_tour"))
        {
            Begin(2, "FLAG_PALDEA_BLUEBERRY_INVITED", "FLAG_PALDEA_BB_LACEY_IN_PLAZA");
            PutInLab(dome, dome.Marker("terarium_lift_door")!.Pos, 0, 0);
            game.LocationSign.Hide();
            for (int f = 0; f < 1500 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick(0, 127));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) Console.WriteLine("  !! pt81_tour: the scene never began");
            else ReadOn("pt81_tour", 6);
        }
        if (Wanted("pt82_champion")) { Begin(3, "FLAG_PALDEA_BLUEBERRY_INVITED", "FLAG_PALDEA_BB_KIERAN_IN_CLUB", "FLAG_PALDEA_BB_CARMINE_IN_CLUB", "FLAG_PALDEA_BB_DRAYTON_IN_CLUB"); InRoom("pt82_champion", "Blueberry_LeagueClub", 7, 9, 7); }
        // (come to again in the same game's room: Kieran is back in his place whatever the first scene left)
        if (Wanted("pt83_challenger")) { Begin(5, "FLAG_PALDEA_BLUEBERRY_INVITED", "FLAG_PALDEA_BB_KIERAN_IN_CLUB", "FLAG_PALDEA_BB_CARMINE_IN_CLUB"); InRoom("pt83_challenger", "Blueberry_LeagueClub", 7, 9, 5); }
        if (Wanted("pt90_crispin"))
        {
            Begin(4, "FLAG_PALDEA_BLUEBERRY_INVITED");
            game.Story.SetVar("VAR_PALDEA_BB_CRISPIN", 2);
            PutInLab(dome, OpenPos.FromMetres(105, 12.4, 38.2), 180, 180);
            game.LocationSign.Hide();
            Frames(30);
            for (int n = 0; n < 40 && game.State != GameState.Battle; n++)
            {
                InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
                Frames(60);
            }
            if (game.Battle == null) Console.WriteLine("  !! pt90_crispin: no battle began");
            else { ToMainMenu(game.Battle); Frames(30); Shot("pt90_crispin"); Console.WriteLine($"  pt90_crispin: single {game.Battle.Core.IsSingle}"); }
        }
        if (Wanted("pt95_town_map"))
        {
            Begin(4, "FLAG_PALDEA_BLUEBERRY_INVITED");
            foreach (var town in SpawnLocations.In(RegionDatabase.Paldea)) game.Story.Set(town.ArrivalFlag);
            PutInLab(dome, dome.Marker("terarium_plaza")!.Pos, 0, 0);
            Frames(10);
            game.OpenTownMap(TownMapMode.Item);
            Frames(30);
            Shot("pt95_town_map");
            game.TownMapScreen.ToggleZoom();
            Frames(20);
            Shot("pt95_town_map_zoomed");
            game.TownMapScreen.Cancel();
            Frames(4);
        }
    }
}
