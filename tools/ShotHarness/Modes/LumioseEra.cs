partial class Harness
{
    /// <summary>
    /// The Lumiose era (plan 23 · Z21; not part of <c>all</c>): a new game begun there (<c>--region Lumiose</c>) in Hotel
    /// Z's lobby with Zéphyrine's welcome under way, then the city drawn from Z2's by day (<c>wz01</c> to <c>wz08</c>: Hotel
    /// Z's door on the south square, Centrico Plaza at the tower's foot, the north square, the west boulevards, the two
    /// fenced Wild Zones' ground in the east, the outer ring closed where Z2's roads ran out), two of them after dark
    /// (<c>wz09</c>, <c>wz10</c>) and the three rooms (<c>wz20</c> to <c>wz22</c>). The welcome and the train are played
    /// headless by <c>LumioseTests</c>; this mode only looks.
    /// </summary>
    public void LumioseEraMode()
    {
        engine.NewGameRegion = "Lumiose";
        engine.StartNewGame();
        game.State = GameState.Overworld;
        game.SaveSlot = 1;
        game.LocationSign.Hide();
        Frames(30);
        Console.WriteLine($"a new game in the Lumiose era begins on {game.Map.Name} at ({game.Player.GridX}, {game.Player.GridY}), "
            + $"with {(game.Party.Members.Count == 0 ? "nobody" : string.Join(", ", game.Party.Members.Select(p => $"{p.Species.Name} {p.Level}")))}");
        Shot("wz00_new_game");

        (string Name, int X, int Y, Direction Facing)[] places =
        {
            ("wz01_hotel_z_door", 56, 125, Direction.Up),
            ("wz02_south_square", 71, 128, Direction.Up),
            ("wz03_centrico_plaza", 72, 81, Direction.Up),
            ("wz04_north_square", 71, 36, Direction.Up),
            ("wz05_vert_boulevard", 30, 76, Direction.Right),
            ("wz06_wild_zone_north", 112, 55, Direction.Up),
            ("wz07_wild_zone_south", 112, 95, Direction.Down),
            ("wz08_west_ring_closed", 22, 77, Direction.Left),
        };
        foreach (var (name, x, y, facing) in places)
        {
            At("LumioseZA", x, y, facing); Frames(2); game.LocationSign.Hide(); Shot(name);
            Console.WriteLine($"{name}: {game.Map.AreaAt(x, y)?.Name ?? "?"} at ({x}, {y})");
        }
        (string Name, string Map, int X, int Y, Direction Facing)[] rooms =
        {
            ("wz20_hotel_z_lobby", "LumioseZA_HotelZ", 6, 9, Direction.Up),
            ("wz21_hotel_z_room", "LumioseZA_HotelZRoom", 6, 7, Direction.Up),
            ("wz22_pokemon_center", "LumioseZA_PokemonCenter", 8, 10, Direction.Up),
        };
        foreach (var (name, map, x, y, facing) in rooms) { At(map, x, y, facing); Frames(2); Shot(name); }

        engine.Settings.TimeOfDay = TimeOfDay.Night;
        engine.ApplySettings(window: false);
        At("LumioseZA", 72, 81, Direction.Up); Frames(2); game.LocationSign.Hide(); Shot("wz09_centrico_night");
        At("LumioseZA", 56, 125, Direction.Up); Frames(2); game.LocationSign.Hide(); Shot("wz10_hotel_z_door_night");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
    }
}
