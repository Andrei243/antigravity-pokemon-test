using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

partial class Harness
{
    // ---------------------------------------------------------------- plan 46, Route 10: the castle's pass

    /// <summary>
    /// Carpathia's Route 10 (plan 46, the user's word of 2026-12-28; not part of <c>all</c>; <c>castlepass</c>): a new game in
    /// Carpathia with the country open, the player put down at the pass's markers from the castle to the capital by day
    /// (<c>rt00</c> to <c>rt10</c>), what stands there faced and the view down the pass and up it (<c>rt20</c> to <c>rt28</c>),
    /// and three at dusk and one at night (<c>rt30</c> to <c>rt33</c>). It prints the area each shot stands in.
    /// </summary>
    public void CastlePassMode()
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

        string[] way = { "route_10_top", "route_10_pasture", "route_10_lookout", "route_10_bends", "route_10_beeches", "route_10_toll_gate", "route_10_toll_gate_south", "route_10_plum_meadow", "route_10_mouth", "route_10_gate", "route_10_turned_back" };
        for (int i = 0; i < way.Length; i++) ShootAt(carpathia, $"rt{i:00}_{way[i]}", way[i]);

        ShootToward(carpathia, "rt20_the_way_out_of_the_hamlet", "cetatea_square", 128, 230, 30);
        ShootToward(carpathia, "rt21_the_sheepfold", "route_10_pasture", 184, 268, 22);
        ShootToward(carpathia, "rt22_down_the_pass_from_the_lookout", "route_10_lookout", 135, 400, 126);
        ShootToward(carpathia, "rt23_the_toll_gate_from_above", "route_10_toll_gate", 140, 366, 22);
        ShootToward(carpathia, "rt24_the_toll_gate_from_below", "route_10_plum_meadow", 140, 362, 26);
        ShootToward(carpathia, "rt25_the_plum_meadow", "route_10_toll_gate_south", 142, 410, 30);
        ShootToward(carpathia, "rt26_up_the_pass_from_its_mouth", "route_10_mouth", 140, 400, 65);
        ShootToward(carpathia, "rt27_the_foot_from_the_capital", "voioasa_center_door", 80, 500, 85);
        ShootToward(carpathia, "rt28_the_capital_from_the_foot", "route_10_turned_back", 90, 640, 138);

        var hour = engine.Settings.TimeOfDay;
        engine.Settings.TimeOfDay = TimeOfDay.Twilight;
        engine.ApplySettings(window: false);
        ShootToward(carpathia, "rt30_dusk_down_the_pass", "route_10_lookout", 135, 400, 126);
        ShootToward(carpathia, "rt31_dusk_the_toll_gate", "route_10_toll_gate", 140, 366, 22);
        ShootToward(carpathia, "rt32_dusk_the_sheepfold", "route_10_pasture", 184, 268, 22);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        ShootToward(carpathia, "rt33_night_the_toll_gate_from_below", "route_10_plum_meadow", 140, 362, 26);
        engine.Settings.TimeOfDay = hour;
        engine.ApplySettings(window: false);
    }
}
