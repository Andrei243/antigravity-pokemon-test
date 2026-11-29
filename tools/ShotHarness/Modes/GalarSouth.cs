using System;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.OpenWorld;

partial class Harness
{
    /// <summary>The Wild Area's parts (plan 33 · GL2, GL5, wave 119): each shot from the middle of its area, its key in the shot's name.</summary>
    static readonly string[] WildAreaParts =
    {
        "wild_area_meetup_spot", "wild_area_rolling_fields", "wild_area_dappled_grove", "wild_area_watchtower_ruins",
        "wild_area_lake_axewell", "wild_area_giants_seat", "wild_area_lake_miloch", "wild_area_motostoke_riverbank",
        "wild_area_hammerlocke_hills", "wild_area_dusty_bowl", "wild_area_stony_wilderness", "wild_area_giants_cap",
        "wild_area_lake_of_outrage", "wild_area_bridge_field", "wild_area_giants_mirror"
    };

    /// <summary>
    /// The places of GL1 to GL4 the <c>galar</c> mode owed (plan 33; <c>GALAR_FROM=south</c> alone): the Wild Area's parts
    /// from their middles by day (<c>ga60_*</c>), four of them after dark (<c>ga61_*_night</c>), the meet-up spot in
    /// four weathers and Giant's Seat's (<c>ga62_*</c>), the Stone Arch and the station (<c>ga63*</c>), Motostoke
    /// (<c>ga64*</c>), Route 5 (<c>ga65*</c>) and Hulbury (<c>ga66*</c>). It prints the area, the zone and the weather of each.
    /// </summary>
    /// <summary>A landmark behind a marker that faces out of it, shot from in front: the target <paramref name="behind"/> metres back from the marker against its way, the player <paramref name="back"/> metres from that.</summary>
    void ShootFront(OpenMap galar, string shot, string marker, double behind, double back)
    {
        if (!Wanted(shot)) return;
        if (galar.Marker(marker) is not { } m) { Console.WriteLine($"!! {galar.Name} has no marker {marker}"); return; }
        double yaw = OpenYaw.Radians(m.Yaw);
        double fx = Math.Sin(yaw), fz = Math.Cos(yaw);
        ShootToward(galar, shot, marker, m.Pos.X / 1000.0 - fx * behind, m.Pos.Z / 1000.0 - fz * behind, back);
    }

    /// <summary>
    /// The highest walkable ground at x, z, or where water stands over it the nearest dry such ground within forty metres
    /// (of the area <paramref name="area"/>, where one is given), so no shot begins with the player in a lake; null where
    /// there is none.
    /// </summary>
    OpenPos? DryGroundNear(OpenMap galar, double x, double z, double top, double bottom, string? area = null)
    {
        for (int ring = 0; ring <= 20; ring++)
            for (int k = 0; k < Math.Max(1, ring * 8); k++)
            {
                double angle = ring == 0 ? 0 : k * Math.PI * 2 / (ring * 8);
                double px = x + Math.Sin(angle) * ring * 2, pz = z + Math.Cos(angle) * ring * 2;
                if (galar.Ground.Footing(px, pz, top, bottom, walkableOnly: true) is not { } ground) continue;
                if (galar.Ground.WaterAt(px, pz) is { } water && water > ground.Y) continue;
                var at = OpenPos.FromMetres(px, ground.Y, pz);
                if (area == null || galar.AreaAt(at)?.Key == area) return at;
            }
        return null;
    }

    void GalarSouth(OpenMap galar)
    {
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
        game.OpenWeather = FieldWeather.Clear;
        OpenPos? MiddleOf(string key)
        {
            if (galar.Areas.FirstOrDefault(a => a.Key == key) is not { } area || area.Polygon.Count == 0) return null;
            double x = area.Polygon.Average(p => p.X) / 1000.0, z = area.Polygon.Average(p => p.Z) / 1000.0;
            return DryGroundNear(galar, x, z, 200, -200, key);
        }
        void ShootArea(string shot, string key, double yaw)
        {
            if (!Wanted(shot)) return;
            if (MiddleOf(key) is not { } at) { Console.WriteLine($"  -- {shot}: no ground of {key} at its middle"); return; }
            PutInLab(galar, at, yaw, yaw);
            game.LocationSign.Hide();
            Frames(40);
            Shot(shot);
            TellOpenShot(shot);
        }
        var parts = WildAreaParts.Where(k => galar.Areas.Any(a => a.Key == k)).ToList();
        foreach (var missing in WildAreaParts.Where(k => galar.Areas.All(a => a.Key != k))) Console.WriteLine($"  (no area {missing} in Galar)");
        foreach (var key in parts) ShootArea($"ga60_{key["wild_area_".Length..]}", key, 0);

        // After dark: four parts
        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        foreach (var key in new[] { "wild_area_meetup_spot", "wild_area_rolling_fields", "wild_area_giants_seat", "wild_area_dusty_bowl" }.Where(k => parts.Contains(k)))
            ShootArea($"ga61_{key["wild_area_".Length..]}_night", key, 0);
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);

        // The weathers the parts take by day (GL2's calendar), each laid over the meet-up spot
        foreach (var weather in new[] { FieldWeather.Rain, FieldWeather.Thunderstorm, FieldWeather.Snow, FieldWeather.Sandstorm, FieldWeather.Fog })
        {
            game.OpenWeather = weather;
            ShootArea($"ga62_meetup_spot_{weather.ToString().ToLowerInvariant()}", "wild_area_meetup_spot", 0);
        }
        game.OpenWeather = FieldWeather.Clear;

        // The Stone Arch and the Wild Area's station, from in front of each
        // (the Stone Arch's marker faces along its lintel: it is shot across, from the south, where it reads as an arch)
        ShootToward(galar, "ga63_stone_arch", "stone_arch", -44, -528, 30);
        ShootAt(galar, "ga63b_wild_area_station", "wild_area_station");

        // Motostoke, Route 5 and Hulbury (GL4): a door's marker faces out of its door, so each building is shot from in
        // front of it, the player stood back on the marker's side facing it
        ShootAt(galar, "ga64_motostoke_top_of_steps", "motostoke_top_of_steps");
        ShootFront(galar, "ga64b_motostoke_center", "motostoke_center_door", 6, 26);
        ShootFront(galar, "ga64c_motostoke_stadium", "motostoke_stadium_door", 12, 44);
        ShootFront(galar, "ga64d_motostoke_hotel", "motostoke_hotel_door", 8, 30);
        ShootAt(galar, "ga65_route_5_south", "route5_south");
        ShootFront(galar, "ga65b_route_5_nursery", "route5_nursery_door", 6, 24);
        ShootAt(galar, "ga65c_route_5_gap", "route5_gap");
        ShootAt(galar, "ga66_hulbury_west", "hulbury_west");
        ShootFront(galar, "ga66b_hulbury_center", "hulbury_center_door", 6, 26);
        ShootFront(galar, "ga66c_hulbury_lighthouse", "hulbury_lighthouse_door", 6, 34);
        ShootFront(galar, "ga66d_hulbury_stadium", "hulbury_stadium_door", 12, 30);
        game.OpenWeather = null;
    }
}
