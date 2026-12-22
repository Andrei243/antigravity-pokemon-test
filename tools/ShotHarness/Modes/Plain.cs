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
    /// the inn, the ford and the great cone at dusk (<c>cp30</c> to <c>cp32</c>); and since its fourth sitting Route 15 west of
    /// the village and Porțile de Aramă's gorge (<c>cp40</c> to <c>cp47</c>), the carved face and the old bridge faced (<c>cp50</c>
    /// to <c>cp53</c>) and the bridge and the face at dusk (<c>cp60</c>, <c>cp61</c>); and
    /// last the looks' sitting: the face from the terrace and as its stonecarver shows it, the walls' crags, the mud field's
    /// vents, the morning on the face and the great cone at night (<c>cp70</c> to <c>cp78</c>). It prints the area each shot stands in.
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

        // (CP24, its fourth sitting) Route 15 and Porțile de Aramă
        ShootAt(carpathia, "cp40_route_15_west_gate", "route_15_west_gate");
        ShootAt(carpathia, "cp41_route_15_meadow", "route_15_meadow");
        ShootAt(carpathia, "cp42_route_15_rest", "route_15_rest");
        ShootAt(carpathia, "cp43_route_15_bridge_north", "route_15_bridge_north");
        ShootAt(carpathia, "cp44_route_15_south_meadow", "route_15_south_meadow");
        ShootAt(carpathia, "cp45_portile_way_in", "portile_way_in");
        ShootAt(carpathia, "cp46_portile_terrace", "portile_terrace");
        ShootAt(carpathia, "cp47_portile_west", "portile_west");
        ShootToward(carpathia, "cp50_the_carved_face", "portile_terrace", -985, 740, 30);
        ShootToward(carpathia, "cp51_the_old_bridge", "route_15_reeds", -868, 745, 40);
        ShootToward(carpathia, "cp52_the_face_from_the_ledge", "portile_ledge", -985, 740, 30);
        LookUpAt(carpathia, "cp53_the_face_looked_up_at", "portile_terrace", -985, 740);

        var hour = engine.Settings.TimeOfDay;
        engine.Settings.TimeOfDay = TimeOfDay.Twilight;
        engine.ApplySettings(window: false);
        ShootAt(carpathia, "cp30_dusk_inn", "route_13_inn");
        ShootAt(carpathia, "cp31_dusk_ford", "route_13_ford");
        ShootAt(carpathia, "cp32_dusk_great_cone", "fierbatoarea_great_cone");
        ShootAt(carpathia, "cp60_dusk_route_15_bridge", "route_15_bridge_north");
        ShootToward(carpathia, "cp61_dusk_the_carved_face", "portile_terrace", -985, 740, 30);
        engine.Settings.TimeOfDay = hour;
        engine.ApplySettings(window: false);

        // (The looks' sitting) The face from the terrace at the field's usual pitch and as the stonecarver's script turns the
        // camera to it, in the morning's sun with its vultures, the crags of Route 13's walls, and the mud field's vents
        ShootToward(carpathia, "cp70_the_face_from_the_terraces_back", "portile_terrace", -985, 740, 60);
        LookAtTheFace(carpathia, "cp71_the_face_shown_by_the_stonecarver");
        ShootToward(carpathia, "cp72_the_gorge_from_the_way_in", "portile_way_in", -985, 744, 90);
        ShootToward(carpathia, "cp73_route_13s_north_wall", "route_13_toward_the_capital", 665, 600, 40);
        ShootToward(carpathia, "cp74_route_13s_south_wall", "route_13_sunflowers", 1134, 690, 40);
        ShootToward(carpathia, "cp75_the_mud_field", "fierbatoarea_way_in", 740, 404, 34);
        engine.Settings.TimeOfDay = TimeOfDay.Morning;
        engine.ApplySettings(window: false);
        LookAtTheFace(carpathia, "cp76_morning_the_face_shown_by_the_stonecarver");
        LookUpAt(carpathia, "cp77_morning_the_face_looked_up_at", "portile_terrace", -985, 740);
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        ShootToward(carpathia, "cp78_night_the_great_cone", "fierbatoarea_great_cone", 770, 384, 30);
        engine.Settings.TimeOfDay = hour;
        engine.ApplySettings(window: false);
    }

    /// <summary>The player beside the old stonecarver with the camera sent to the face as his script sends it (<c>camera look portile_face</c>).</summary>
    void LookAtTheFace(PokemonPlatinumEngine.OpenWorld.OpenMap map, string shot)
    {
        if (!Wanted(shot)) return;
        PutInLab(map, PokemonPlatinumEngine.OpenWorld.OpenPos.FromMetres(-972, 4, 788), 180, 180);
        if (!game.OpenLookAt("portile_face", 0f)) Console.WriteLine($"!! {map.Name} has no marker portile_face");
        game.LocationSign.Hide();
        Frames(40);
        Shot(shot);
        game.OpenLookHome();
        Console.WriteLine($"  {shot}: beside the stonecarver, the camera on portile_face");
    }

    /// <summary>Stood at a marker facing a spot with the camera low behind and looking up (the carved face whole, which the
    /// field's usual pitch from the terrace cuts at its brow).</summary>
    void LookUpAt(PokemonPlatinumEngine.OpenWorld.OpenMap map, string shot, string marker, double tx, double tz)
    {
        if (!Wanted(shot)) return;
        if (map.Marker(marker) is not { } m) { Console.WriteLine($"!! {map.Name} has no marker {marker}"); return; }
        double yaw = Math.Atan2(tx - m.Pos.X / 1000.0, tz - m.Pos.Z / 1000.0) * 180 / Math.PI;
        var at = new PokemonPlatinumEngine.OpenWorld.OpenPos(m.Pos.X + 9000, m.Pos.Y, m.Pos.Z);
        yaw = Math.Atan2(tx - at.X / 1000.0, tz - at.Z / 1000.0) * 180 / Math.PI;
        PutInLab(map, at, yaw, yaw);
        game.OpenCamera.Pose(yaw * Math.PI / 180, -14 * Math.PI / 180, 8);
        game.SettleOpenView();
        game.LocationSign.Hide();
        Frames(40);
        Shot(shot);
        Console.WriteLine($"  {shot}: from {marker} looking up at ({tx}, {tz}), {map.AreaAt(m.Pos)?.Key ?? "no area"}");
    }
}
