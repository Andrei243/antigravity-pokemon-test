using System;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;

partial class Harness
{
    /// <summary>
    /// Galar on the open world (plan 33; not part of <c>all</c>; <c>galar</c>), begun by GL5's second session: a new game in
    /// Galar, the player put down on a marker of each place GL5 built and shot as the field draws it, from Hammerlocke's
    /// south gate to Spikemuth (<c>ga70</c> on). It prints the area each stands in. The places of GL1 to GL4 (<c>ga00</c> to
    /// <c>ga6*</c>, the story's <c>gas*</c>) are owed to a later session of the mode. GL6 adds Wyndon (<c>ga84</c> to
    /// <c>ga86</c>) and the Darkest Day's light over it (<c>ga87</c>).
    /// </summary>
    public void GalarMode()
    {
        engine.NewGameRegion = "Galar";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        game.Party.Add(new Pokemon(PokemonDatabase.Get("Grookey")!, 40));
        FieldRigs.Patient = true;
        Frames(10);
        var galar = engine.OpenMapNamed("Galar");
        if (galar == null) { Console.WriteLine("!! no open map called Galar"); return; }
        // GL7, part c: the Mega Max den's raid, played through the game by the stick
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "den") { GalarDenRaid(galar); return; }
        // The Rotom Bike (rulings, "The Rotom Bike"), and the places of GL1 to GL4 the mode owed
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "bike") { GalarBike(galar); return; }
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "south") { GalarSouth(galar); return; }
        // Plan 33 · GL8: the Isle of Armor, Galar's second open map
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "isle") { GalarIsle(); return; }
        // ...and its story's pieces, the towers and Galar's maps (plan 33 · GL8, its second session)
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "armor") { GalarArmor(); return; }
        // Plan 33 · GL9: the Crown Tundra, the third
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "tundra") { GalarTundra(); return; }
        // And its legends, the temples and the Max Lair (its second session)
        if (Environment.GetEnvironmentVariable("GALAR_FROM") == "legends") { GalarLegends(); return; }
        foreach (var (shot, marker) in new[]
        {
            ("ga70_hammerlocke", "hammerlocke_south_gate"),
            ("ga71_route_6", "route6_east"),
            ("ga72_stow_on_side_mural", "stow_mural_back"),
            ("ga73_glimwood_mouth", "glimwood_west"),
            ("ga74_ballonlea", "ballonlea_center_door"),
            ("ga75_hammerlocke_stadium", "hammerlocke_stadium_door"),
            ("ga76_route_7", "route7_south"),
            ("ga77_route_8_ruins", "route8_ruins"),
            ("ga78_circhester", "circhester_center_door"),
            ("ga79_heros_bath", "heros_bath"),
            ("ga80_route_9_east_shore", "route9_east"),
            ("ga81_spikemuth", "spikemuth_gate"),
            ("ga82_dusty_bowl", "dusty_bowl"),
            ("ga83_lake_of_outrage", "lake_of_outrage"),
            // Plan 33 · wave 119: the Wild Area's last two parts, and Route 10 from its station to Wyndon's south gate
            ("ga83b_bridge_field", "bridge_field"),
            ("ga83c_giants_mirror", "giants_mirror"),
            ("ga83d_route_10_station", "route10_station"),
            ("ga83e_route_10_bend", "route10_bend"),
            ("ga83f_route_10_gate", "route10_north"),
            ("ga83g_wyndon_south_gate", "wyndon_south_gate"),
            // Plan 33 · GL6: Wyndon's station square, the stadium's door and Rose Tower's
            ("ga84_wyndon_station", "wyndon_station"),
            ("ga85_wyndon_stadium", "wyndon_stadium_door"),
            ("ga86_rose_tower", "rose_tower_back"),
        })
            ShootAt(galar, shot, marker);
        // The Darkest Day's light over Wyndon (plan 33 · GL6), with its flag set and then cleared again
        if (Wanted("ga87_wyndon_darkest_day") || Wanted("ga87b_rose_tower_darkest_day"))
        {
            game.Story.Set("FLAG_GALAR_DARKEST_DAY");
            ShootAt(galar, "ga87_wyndon_darkest_day", "wyndon_stadium_door");
            ShootAt(galar, "ga87b_rose_tower_darkest_day", "rose_tower_back");
            game.Story.Unset("FLAG_GALAR_DARKEST_DAY");
        }
        // The landmarks themselves: a door's marker faces out of its door, so the shots above have the building behind the
        // camera. These stand the player back from each landmark on the marker's side and turn the camera to it.
        foreach (var (shot, marker, tx, tz, back) in new (string, string, double, double, double)[]
        {
            ("ga88_hammerlocke_stadium_front", "hammerlocke_stadium_door", 68, -1256, 46),
            ("ga88b_hammerlocke_vault", "hammerlocke_south_gate", -19, -1261, 40),
            ("ga89_stow_mural_front", "stow_mural_back", -132, -1385, 26),
            ("ga89b_stow_stadium_front", "stow_stadium_door", -64, -1385, 40),
            ("ga90_ballonlea_front", "ballonlea_center_door", 40, -1360, 44),
            ("ga91_circhester_stadium_front", "heros_bath", 104, -1510, 50),
            ("ga92_spikemuth_stage", "spikemuth_gate", -134, -1421, 22),
            ("ga83h_route_10_station_front", "route10_station", 143, -1556, 26),
            ("ga84b_wyndon_station_front", "wyndon_station", -129, -1654, 22),
            // The avenue's south side, from the north side of the street
            ("ga84c_wyndon_avenue_shops", "wyndon_stadium_door", -8, -1652, 22),
            ("ga93_wyndon_stadium_front", "wyndon_stadium_door", 0, -1705, 40),
            ("ga94_rose_tower_front", "rose_tower_back", 96, -1706, 58),
        })
            ShootToward(galar, shot, marker, tx, tz, back);
        if (Wanted("ga95_rose_tower_darkest_day_front"))
        {
            game.Story.Set("FLAG_GALAR_DARKEST_DAY");
            ShootToward(galar, "ga95_rose_tower_darkest_day_front", "rose_tower_back", 96, -1706, 58);
            game.Story.Unset("FLAG_GALAR_DARKEST_DAY");
        }
    }

    /// <summary>The player stood <paramref name="back"/> metres from a landmark, on its marker's side, facing it.</summary>
    void ShootToward(PokemonPlatinumEngine.OpenWorld.OpenMap galar, string shot, string marker, double tx, double tz, double back)
    {
        if (!Wanted(shot)) return;
        if (galar.Marker(marker) is not { } m) { Console.WriteLine($"!! {galar.Name} has no marker {marker}"); return; }
        double mx = m.Pos.X / 1000.0, mz = m.Pos.Z / 1000.0;
        double dx = mx - tx, dz = mz - tz, len = Math.Sqrt(dx * dx + dz * dz);
        if (len < 0.001) { dx = 0; dz = 1; len = 1; }
        double x = tx + dx / len * back, z = tz + dz / len * back;
        if (DryGroundNear(galar, x, z, 90, 0) is not { } at) { Console.WriteLine($"!! {shot}: no dry ground near ({x:0}, {z:0})"); return; }
        (x, z) = (at.X / 1000.0, at.Z / 1000.0);
        double yaw = Math.Atan2(tx - x, tz - z) * 180 / Math.PI;
        PutInLab(galar, at, yaw, yaw);
        game.LocationSign.Hide();
        Frames(40);
        Shot(shot);
        Console.WriteLine($"  {shot}: {back} m from ({tx}, {tz}) by {marker}, stood at {at} (water {galar.Ground.WaterAt(at.X / 1000.0, at.Z / 1000.0)}), {galar.AreaAt(at)?.Key ?? "no area"}");
    }

    void ShootAt(PokemonPlatinumEngine.OpenWorld.OpenMap galar, string shot, string marker)
    {
        if (!Wanted(shot)) return;
        if (galar.Marker(marker) is not { } m) { Console.WriteLine($"!! {galar.Name} has no marker {marker}"); return; }
        PutInOpenMap(galar, m.Pos, m.Yaw);
        game.LocationSign.Hide();
        Frames(40);
        Shot(shot);
        Console.WriteLine($"  {shot}: {marker} at {m.Pos}, {galar.AreaAt(m.Pos)?.Key ?? "no area"}");
    }
}
