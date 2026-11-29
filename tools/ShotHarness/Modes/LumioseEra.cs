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

        // Zéphyrine's welcome played through: the choice of three, then the hero the player isn't comes on
        DialogueManager Box() => game.Dialogue;
        void Play(Func<bool> until, int most = 2400)
        {
            for (int i = 0; i < most && !until(); i++)
            {
                if (engine.Choice.IsOpen) { Frames(10); engine.Choice.Confirm(); Frames(4); }
                else if (Box().IsActive && Box().IsCurrentLineComplete && !Box().IsQuestion) { Box().Advance(); Frames(2); }
                else Frames(1);
            }
        }
        Play(() => game.State == GameState.StarterSelect);
        Frames(40); Shot("wz00b_the_choice_of_three");
        if (game.State == GameState.StarterSelect)
        {
            var choice = game.StarterSelect;
            choice.SelectedIndex = 0;
            choice.Confirm();
            choice.Move(1);
            Frames(20);
            InputManager.Feed(ActionFrame.Press(GameAction.Confirm)); Frames(1); InputManager.Feed(null);
        }
        else Console.WriteLine("  !! never happened: the choice of three");
        Play(() => Box().IsActive && Box().CurrentLine.Contains("arrived only yesterday"));
        Frames(20); Shot("wz00c_the_partner");
        Play(() => !engine.ScriptRunning && !Box().IsActive && game.State == GameState.Overworld);
        Console.WriteLine($"the welcome leaves VAR_ZA_STORY {game.Story.Var("VAR_ZA_STORY")} and {string.Join(", ", game.Party.Members.Select(p => $"{p.Species.Name} {p.Level}"))}");

        (string Name, int X, int Y, Direction Facing)[] places =
        {
            ("wz01_hotel_z_door", 88, 157, Direction.Up),
            ("wz02_south_square", 103, 160, Direction.Up),
            ("wz03_centrico_plaza", 107, 112, Direction.Up),
            ("wz04_north_square", 103, 68, Direction.Up),
            ("wz05_vert_boulevard", 68, 109, Direction.Left),
            ("wz06_wild_zone_north", 144, 81, Direction.Down),
            ("wz07_wild_zone_south", 144, 127, Direction.Down),
            ("wz08_west_ring_closed", 54, 108, Direction.Left),
        };
        foreach (var (name, x, y, facing) in places)
        {
            At("LumioseZA", x, y, facing); Frames(120); game.LocationSign.Hide(); Shot(name);
            Console.WriteLine($"{name}: {game.Map.AreaAt(x, y)?.Key ?? "?"} at ({x}, {y})");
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
        At("LumioseZA", 107, 112, Direction.Up); Frames(30); game.LocationSign.Hide(); Shot("wz09_centrico_night");
        At("LumioseZA", 88, 157, Direction.Up); Frames(30); game.LocationSign.Hide(); Shot("wz10_hotel_z_door_night");
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
    }
}
