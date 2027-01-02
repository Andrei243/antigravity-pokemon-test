using PokemonPlatinumEngine.OpenWorld;

// The open regions' little map, looked at (not part of `all`; 2027-01-02; style guide, "The little map"): the player put
// down at places of the open maps and the corner shot at the screen's own resolution (mm_<n>_<place>), six to a sheet
// (mm_sheet_<n>). MINIMAP_AT=<map>:<marker>[:<yaw>[:<time of day>[:large|north|ride|<weather>]]];... names other places;
// MINIMAP_WHOLE=1 saves the whole frame beside each; MINIMAP_TIMES=1 weighs a frame with the map and without it by turns
partial class Harness
{
    internal void MiniMapMode()
    {
        static string Env(string name, string other) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } v ? v : other;
        var places = Env("MINIMAP_AT", "Carpathia:square_south:180:Day;Carpathia:square_south:180:Night;Carpathia:voioasa_square:150:Morning;Carpathia:pescarusa_quay:90:Twilight;Carpathia:mine_hall:200:Day;Carpathia:cetatea_square:0:Day:large")
            .Split(';', StringSplitOptions.RemoveEmptyEntries);
        bool whole = Env("MINIMAP_WHOLE", "") == "1", times = Env("MINIMAP_TIMES", "") == "1";
        var sheet = new List<Image>();
        int n = 0;
        foreach (string place in places)
        {
            var parts = place.Split(':');
            var map = engine.OpenMapNamed(parts[0]) ?? throw new ArgumentException($"no open map {parts[0]}");
            if (map.Marker(parts[1]) is not { } marker) throw new ArgumentException($"{place} is no marker; there are {string.Join(", ", map.Markers.Select(m => m.Name))}");
            double yaw = parts.Length > 2 ? double.Parse(parts[2], System.Globalization.CultureInfo.InvariantCulture) * Math.PI / 180 : OpenYaw.Radians(marker.Yaw);
            GameClock.Fixed = parts.Length > 3 ? Enum.Parse<TimeOfDay>(parts[3], ignoreCase: true) : TimeOfDay.Day;
            engine.Settings.TimeOfDay = GameClock.Fixed;
            string how = parts.Length > 4 ? parts[4] : "";
            engine.Settings.MiniMap = how == "north" ? PokemonPlatinumEngine.Core.MiniMapMode.NorthUp : PokemonPlatinumEngine.Core.MiniMapMode.Turning;
            PutInOpenMap(map, marker.Pos, OpenYaw.FromRadians(yaw));
            game.OpenCamera.Pose(yaw, 0.2, 5.5);
            if (how == "ride") game.ToggleMount();
            Frames(20);
            if (how == "large") { InputManager.Feed(new ActionFrame(0, ActionFrame.Press(GameAction.Poketch).Down)); Frames(1); InputManager.Feed(null); }
            // Until the land in view is painted (the painter is a worker of its own, so the wait is the computer's)
            for (int k = 0; k < 400 && (k < 60 || game.MiniMapWaiting > 0); k++) { Frames(1); if (game.MiniMapWaiting > 0) Thread.Sleep(4); }
            var img = Raylib.LoadImageFromTexture(game.VirtualScreen.Texture);
            Raylib.ImageFlipVertical(ref img);
            string name = $"mm_{++n}_{parts[1]}";
            Console.WriteLine($"{name}: {game.MiniMapSays}");
            if (whole)
            {
                var all = Raylib.ImageCopy(img);
                Raylib.ImageResize(ref all, 1920, 1080);
                Save(all, name + "_whole");
            }
            int side = how == "large" ? 1700 : 760;
            Raylib.ImageCrop(ref img, new Rectangle(img.Width - side, 0, side, side));
            if (how == "large") Raylib.ImageResize(ref img, 760, 760);
            sheet.Add(img);
            if (how == "ride") game.ToggleMount();
            if (how == "large") { InputManager.Feed(new ActionFrame(0, ActionFrame.Press(GameAction.Poketch).Down)); Frames(1); InputManager.Feed(null); }
            if (times)
            {
                // By turns in one run, so that what else the machine does falls on both alike
                var with = new List<double>();
                var without = new List<double>();
                for (int turn = 0; turn < 12; turn++)
                {
                    bool on = turn % 2 == 0;
                    engine.Settings.MiniMap = on ? PokemonPlatinumEngine.Core.MiniMapMode.Turning : PokemonPlatinumEngine.Core.MiniMapMode.Off;
                    Frames(24);
                    for (int f = 0; f < 30; f++)
                    {
                        var watch = System.Diagnostics.Stopwatch.StartNew();
                        Frames(1);
                        PokemonPlatinumEngine.Graphics.Gl.Finish();
                        (on ? with : without).Add(watch.Elapsed.TotalMilliseconds);
                    }
                }
                with.Sort(); without.Sort();
                Console.WriteLine($"{name}: a frame's floor {with[with.Count / 10]:0.00} ms with the map, {without[without.Count / 10]:0.00} without; median {with[with.Count / 2]:0.00} and {without[without.Count / 2]:0.00}");
            }
        }
        for (int page = 0; page * 6 < sheet.Count; page++)
        {
            var six = sheet.Skip(page * 6).Take(6).ToList();
            var board = Raylib.GenImageColor(3 * 760, (six.Count + 2) / 3 * 760, Color.Black);
            for (int i = 0; i < six.Count; i++) Raylib.ImageDraw(ref board, six[i], new Rectangle(0, 0, 760, 760), new Rectangle(i % 3 * 760, i / 3 * 760, 760, 760), Color.White);
            Save(board, $"mm_sheet_{page + 1}");
        }
        foreach (var i in sheet) Raylib.UnloadImage(i);
    }
}
