using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46 · CP24, the plain east of the capital

    /// <summary>
    /// Carpathia's plain east of the capital (plan 46 · CP24, its third sitting; not part of <c>all</c>; <c>plain</c>): a
    /// new game in Carpathia with the country open, the player put down on Route 13's, Route 12's and Fierbătoarea's
    /// markers by day (<c>cp00</c> to <c>cp13</c>: the east gate, the road west, the Crossroads Inn, the salt brook's ford,
    /// the sunflowers, the pass, Route 12's bends, the mud volcanoes), a few things faced (<c>cp20</c> to <c>cp23</c>), and
    /// the inn, the ford and the great cone at dusk (<c>cp30</c> to <c>cp32</c>). It prints the area each shot stands in.
    /// </summary>
    public void PlainMode()
    {
        engine.NewGameRegion = RegionDatabase.Carpathia;
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.Dialogue.Close();
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Story.SetVar("VAR_CARPATHIA_STORY", 9);
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 18));
        FieldRigs.Patient = true;
        Frames(10);
        var carpathia = engine.OpenMapNamed("Carpathia");
        if (carpathia == null) { Console.WriteLine("!! no open map called Carpathia"); return; }

        ShootAt(carpathia, "cp00_route_13_east_gate", "route_13_east_gate");
        ShootAt(carpathia, "cp01_route_13_west", "route_13_west");
        ShootAt(carpathia, "cp02_route_13_crossroads", "route_13_crossroads");
        ShootAt(carpathia, "cp03_route_13_inn", "route_13_inn");
        ShootAt(carpathia, "cp04_route_13_toward_the_capital", "route_13_toward_the_capital");
        ShootAt(carpathia, "cp05_route_13_ford", "route_13_ford");
        ShootAt(carpathia, "cp06_route_13_sunflowers", "route_13_sunflowers");
        ShootAt(carpathia, "cp07_route_13_pass", "route_13_pass");
        ShootAt(carpathia, "cp08_route_12_south", "route_12_south");
        ShootAt(carpathia, "cp09_route_12_bend", "route_12_bend");
        ShootAt(carpathia, "cp10_route_12_north", "route_12_north");
        ShootAt(carpathia, "cp11_fierbatoarea_way_in", "fierbatoarea_way_in");
        ShootAt(carpathia, "cp12_fierbatoarea_great_cone", "fierbatoarea_great_cone");
        ShootAt(carpathia, "cp13_fierbatoarea_east", "fierbatoarea_east");

        ShootToward(carpathia, "cp20_the_inn", "route_13_crossroads", 562, 617, 22);
        ShootToward(carpathia, "cp21_the_ford", "route_13_ford", 826, 645, 18);
        ShootToward(carpathia, "cp22_the_great_cone", "fierbatoarea_way_in", 770, 384, 26);
        ShootToward(carpathia, "cp23_the_pass_from_the_coast", "route_13_pass", 1150, 640, 26);

        var hour = engine.Settings.TimeOfDay;
        engine.Settings.TimeOfDay = TimeOfDay.Twilight;
        engine.ApplySettings(window: false);
        ShootAt(carpathia, "cp30_dusk_inn", "route_13_inn");
        ShootAt(carpathia, "cp31_dusk_ford", "route_13_ford");
        ShootAt(carpathia, "cp32_dusk_great_cone", "fierbatoarea_great_cone");
        engine.Settings.TimeOfDay = hour;
        engine.ApplySettings(window: false);
    }
}
