using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.UI;

partial class Harness
{
    /// <summary>
    /// Kitakami (plan 34 · PD10; the <c>paldea</c> mode with <c>PALDEA_ONLY=kitakami</c>, not part of <c>all</c>): Briar in the
    /// academy's hall (<c>pk00</c>), Mossui Town from the bus and its three buildings faced (<c>pk01</c> to <c>pk08</c>), every
    /// place of the valley by day (<c>pk10</c> to <c>pk34</c>), four places at dusk and after dark (<c>pk4*</c>), the rooms
    /// (<c>pk50</c> to <c>pk52</c>), the first chapter's scenes at their lines (<c>pk60</c>, <c>pk61</c>), and the tale's (plan 34 · PD10,
    /// its second session: <c>pk70</c> to <c>pk79</c>, each walked into from beside its trigger, the wild battles at their menus), what
    /// Carmine lends to wear (<c>pk80</c>), the festival's berries (<c>pk81</c>), its crystals (<c>pk82</c>), the paddies (<c>pk83</c>) and the maps and the Pokédex (<c>pk90</c> on).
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
        KitakamiTale(valley);
        KitakamiMaps(valley);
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

    /// <summary>The tale's scenes, each in a game of its own at its count: the player put down beside the trigger, walked into it by the stick, and every line shot.</summary>
    void KitakamiTale(OpenMap valley)
    {
        // A game of its own, with nothing left of the scene before it
        void Afresh()
        {
            engine.StartNewGame();
            game.State = GameState.Overworld;
            game.Dialogue.Close();
            game.Party.Clear();
            game.Party.Add(new Pokemon(PokemonDatabase.Get("Skeledirge")!, 78));
            Frames(10);
        }

        void Scene(string shot, int count, string[] flags, double x, double z, double yaw, int lines, bool battle = false, double top = 200, TimeOfDay hour = TimeOfDay.Day)
        {
            if (!Wanted(shot)) return;
            Afresh();
            engine.Settings.TimeOfDay = hour;
            engine.ApplySettings(window: false);
            game.OpenWeather = FieldWeather.Clear;
            foreach (string flag in flags.Concat(new[] { "PaldeaHallOfFame", "FLAG_PALDEA_KITAKAMI_TRIP" })) game.Story.Set(flag);
            game.Story.SetVar("VAR_PALDEA_KITAKAMI", count);
            game.Story.SetVar("VAR_PALDEA_BLOODMOON", 4);
            if (DryGroundNear(valley, x, z, top, -20) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x}, {z})"); return; }
            PutInLab(valley, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(20);
            double rad = yaw * Math.PI / 180;
            for (int f = 0; f < 900 && !engine.ScriptRunning; f++)
            {
                InputManager.Feed(ActionFrame.Stick((sbyte)Math.Round(127 * Math.Sin(rad)), (sbyte)Math.Round(127 * Math.Cos(rad))));
                Frames(1);
            }
            InputManager.Feed(null);
            if (!engine.ScriptRunning) { Console.WriteLine($"  !! {shot}: the scene never began"); return; }
            for (int n = 0; n < lines; n++)
            {
                for (int f = 0; f < 900 && game.State != GameState.Dialogue; f++) Frames(1);
                if (game.State != GameState.Dialogue) { Console.WriteLine($"  !! {shot}_{n + 1}: no line, {game.State}"); break; }
                Frames(150);
                Shot($"{shot}_{n + 1:00}");
                Console.WriteLine($"  {shot}_{n + 1:00}: {game.Dialogue.CurrentLine}");
                InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
                Frames(20);
            }
            if (!battle) return;
            for (int f = 0; f < 1500 && game.State != GameState.Battle; f++)
            {
                // (a line still up is read on)
                if (f % 40 == 39 && game.State == GameState.Dialogue) InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
            }
            if (game.State != GameState.Battle) { Console.WriteLine($"  !! {shot}: no battle, {game.State}"); return; }
            ToMainMenu(game.Battle!);
            Shot(shot + "_battle");
        }

        string[] on = { "FLAG_PALDEA_FESTIVAL_ON" }, met = { "FLAG_PALDEA_FESTIVAL_ON", "FLAG_PALDEA_FESTIVAL_MET" };
        Scene("pk70_first_board", 4, new[] { "FLAG_PALDEA_KIERAN_AT_PLAZA" }, -5, 51.4, 270, 5);
        Scene("pk71_festival", 7, on, 120, 34, 180, 9);
        Scene("pk72_the_pool", 9, new[] { "FLAG_PALDEA_CARMINE_AT_POOL" }, 23.6, -38, 330, 2, battle: true);
        Scene("pk73_the_stones", 11, new[] { "FLAG_PALDEA_KIERAN_AT_STONES" }, -4, 62, 180, 3);
        Scene("pk74_the_robbery", 12, met, 120, 34, 180, 4);
        Scene("pk75_okidogi", 13, new[] { "FLAG_PALDEA_LOYAL_THREE_LOOSE" }, -106, 117, 270, 2, battle: true);
        Scene("pk76_munkidori", 13, new[] { "FLAG_PALDEA_LOYAL_THREE_LOOSE" }, -115, -18, 270, 2, battle: true);
        Scene("pk77_fezandipiti", 13, new[] { "FLAG_PALDEA_LOYAL_THREE_LOOSE" }, -55, -101, 290, 2, battle: true, top: 12);
        Scene("pk78_the_den", 14, new[] { "FLAG_PALDEA_OGRE_HOME", "FLAG_PALDEA_FRIENDS_AT_DEN" }, -37, -31, 90, 6, top: 9);
        Scene("pk79_the_bear", 13, Array.Empty<string>(), 100, -52, 180, 1, battle: true, hour: TimeOfDay.Night);

        // Ogerpon herself, once only the trial is left, and the stones after Kieran's battle
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        if (Wanted("pk78b_ogerpon"))
        {
            Afresh();
            game.Story.Set("FLAG_PALDEA_OGRE_HOME");
            game.Story.Unset("FLAG_PALDEA_FRIENDS_AT_DEN");
            game.Story.SetVar("VAR_PALDEA_KITAKAMI", 15);
            if (DryGroundNear(valley, -31, -31, 9, 2) is { } at) PutInLab(valley, at, 90, 90);
            game.LocationSign.Hide();
            Frames(40);
            Shot("pk78b_ogerpon");
        }
        if (Wanted("pk80_festival_clothes"))
        {
            Afresh();
            foreach (string flag in met) game.Story.Set(flag);
            foreach (string id in new[] { "masks_jacket", "masks_headband" }) game.Wardrobe.Give(id);
            var before = PlayerIdentity.Outfit;
            PlayerIdentity.SetOutfit(before with { Top = "masks_jacket", Hat = "masks_headband" });
            engine.Settings.TimeOfDay = TimeOfDay.Twilight;
            engine.ApplySettings(window: false);
            if (DryGroundNear(valley, 120, 30, 200, -20) is { } at) PutInLab(valley, at, 0, 180);
            game.LocationSign.Hide();
            Frames(60);
            Shot("pk80_festival_clothes");
            PlayerIdentity.SetOutfit(before);
            engine.Settings.TimeOfDay = TimeOfDay.Day;
            engine.ApplySettings(window: false);
        }
        // The stall's berries: the stallkeeper spoken to, yes, and the game on its screen
        if (Wanted("pk81_berries"))
        {
            Afresh();
            foreach (string flag in met) game.Story.Set(flag);
            if (DryGroundNear(valley, 116.7, 30.2, 200, -20) is { } at) PutInLab(valley, at, 180, 180);
            game.LocationSign.Hide();
            Frames(40);
            for (int f = 0; f < 900 && game.State != GameState.Ride; f++)
            {
                if (f % 30 == 29) InputManager.Feed(ActionFrame.Press(GameAction.Confirm));
                Frames(1);
                InputManager.Feed(null);
            }
            if (game.State != GameState.Ride) Console.WriteLine($"  !! pk81: no game, {game.State}");
            if (game.State == GameState.Ride)
            {
                Frames(60);
                Shot("pk81_berries_briefing");
                game.RideScreen.Confirm();
                Frames(4);
                game.RideScreen.PlayLink(240, e => e.Autopilot(0.9f));
                Frames(1);
                Shot("pk81_berries_play");
            }
        }
        // The valley's four crystals on a day each is lit, and the paddies with whoever lives in them
        foreach (var crystal in Raids.Paldea.Dens.Where(c => c.Id.StartsWith("kitakami_", StringComparison.Ordinal)))
        {
            string shot = "pk82_crystal_" + crystal.Id;
            if (!Wanted(shot)) continue;
            Afresh();
            game.Story.Set("PaldeaHallOfFame");
            int stars = Raids.TeraMostStarsOf(game.Story);
            uint day = game.Flow.Encounters.DailyNumber;
            for (uint d = 0; d < 60; d++)
                if (Raids.CrystalStandsUpTo(crystal, day + d, 1, stars, false)) { game.Flow.Encounters.DailyNumber = day + d; break; }
            var spot = valley.Triggers.First(t => t.Name == "crystal_" + crystal.Id).Shape.Base;
            if (DryGroundNear(valley, spot.X / 1000.0, spot.Z / 1000.0 + 8, 200, -20) is { } at) PutInLab(valley, at, 180, 180);
            game.LocationSign.Hide();
            Frames(60);
            Shot(shot);
        }
        if (Wanted("pk83_paddies"))
        {
            Afresh();
            if (DryGroundNear(valley, -112, 53, 200, -20) is { } at) PutInLab(valley, at, 270, 270);
            Skip(20);
            game.LocationSign.Hide();
            Frames(10);
            Shot("pk83_paddies");
        }
    }

    /// <summary>The valley beside the mainland on the Town Map, Fly's place in it, its Pokédex and the area page.</summary>
    void KitakamiMaps(OpenMap valley)
    {
        var paldea = RegionDatabase.Get(RegionDatabase.Paldea)!;
        foreach (var town in SpawnLocations.In(RegionDatabase.Paldea)) game.Story.Set(town.ArrivalFlag);
        game.Story.Set("FLAG_PALDEA_KITAKAMI_POKEDEX");
        if (Wanted("pk90_town_map") || Wanted("pk91_fly"))
        {
            PutInLab(valley, valley.Marker("mossui_square")!.Pos, 180, 180);
            Frames(10);
            game.OpenTownMap(TownMapMode.Item);
            Frames(30);
            Shot("pk90_town_map");
            Console.WriteLine($"  pk90: the player's cell {game.TownMapScreen.State?.Here}, {game.TownMapScreen.State?.Region.Region}");
            game.TownMapScreen.ToggleZoom();
            Frames(20);
            Shot("pk90b_town_map_zoomed");
            game.TownMapScreen.Cancel(); Frames(4);
            game.State = GameState.Overworld;
            game.OpenTownMap(TownMapMode.Fly);
            Frames(30);
            Shot("pk91_fly");
            game.TownMapScreen.Cancel(); Frames(4);
            game.State = GameState.Overworld;
        }
        if (!Wanted("pk92_pokedex")) return;
        var dex = game.Pokedex;
        dex.Enter(paldea);
        dex.EnterLater(paldea, game.Story.Has);
        foreach (string caught in new[] { "Yanma", "Applin", "Houndour", "Ogerpon" }) dex.RegisterCaught(PokemonDatabase.Get(caught)!.DexNumber);
        foreach (int seen in dex.SeenSpecies) PokemonSprites.Request(PokemonDatabase.GetByDex(seen)!.Name);
        PokemonSprites.Flush(game.RenderContext);
        game.State = GameState.PokedexMenu;
        var screen = game.PokedexScreen;
        screen.Open(dex, game.World.Portrait(PlayerIdentity.Character), paldea);
        for (int i = 0; i < 12 && screen.Mode != "kitakami"; i++) { screen.OpenSearch(); screen.Sideways(1); screen.Search(); }
        Frames(20);
        Shot("pk92_pokedex");
        Console.WriteLine($"  pk92: the Pokédex lists {screen.Mode}, {screen.Rows.Count} rows, its area page draws {screen.AreaRegion.Id}");
        screen.SelectedIndex = screen.Rows.ToList().FindIndex(r => r.Species.Name == "Houndour");
        screen.Confirm();
        while (screen.Page != PokedexPage.Area) screen.Sideways(1);
        Frames(20);
        Shot("pk92_pokedex_area");
        screen.Cancel();
        game.State = GameState.Overworld;
    }
}
