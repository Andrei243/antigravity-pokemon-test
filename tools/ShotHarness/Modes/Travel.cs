partial class Harness
{
    // ---------------------------------------------------------------- what travels, and what the towns and the land put on

    // `travel <what>:<Map>,<x>,<y>[,night] ...` (or `<what>:<region>/<area>[,night]`, the open tile of the area it is seen best from): stands the player there, waits until what is asked for is in the picture and
    // shoots it, and again a second on (tv_<what>_<map>_<x>_<y>_1, _2): balloon, airship, plane, boat, cable, fireworks,
    // lanterns, whirl, weed, falls (style guide, "Livelier land", "What travels", "Shows by night", "What the land does"). It
    // prints how long it waited and what was about; what doesn't come in two minutes is said and left out. TRAVEL_FAR=1 takes
    // it wherever it is in the picture, not only near the middle.
    public void TravellersMode()
    {
        var world = game.World;
        int filmed = 0;
        bool far = Environment.GetEnvironmentVariable("TRAVEL_FAR") == "1";
        foreach (var wish in args.Skip(2).Where(a => a.Contains(':')))
        {
            var (what, place) = (wish[..wish.IndexOf(':')], wish[(wish.IndexOf(':') + 1)..].Split(','));
            if (place[0].Contains('/'))
            {
                var (region, key) = (place[0].Split('/')[0], place[0].Split('/')[1]);
                var on = MapDatabase.MapNames.Select(MapDatabase.Get).FirstOrDefault(m => !m.IsIndoors && string.Equals(RegionDatabase.RegionOfMap(m.Name)?.Id, region, StringComparison.OrdinalIgnoreCase) && m.FindArea(key) != null);
                if (on == null || SeenFrom(on, key, what) is not { } spot) { Console.WriteLine($"  {wish}: no such place, or no open tile it is seen from"); continue; }
                place = new[] { on.Name, spot.X.ToString(), spot.Y.ToString() }.Concat(place.Skip(1)).ToArray();
            }
            int x = int.Parse(place[1]), y = int.Parse(place[2]);
            string name = $"tv_{what}_{place[0].ToLowerInvariant()}_{x}_{y}";
            engine.Settings.TimeOfDay = place.Length > 3 && place[3] == "night" ? TimeOfDay.Night : TimeOfDay.Day;
            engine.ApplySettings(window: false);
            At(place[0], x, y, Direction.Down); Frames(20);
            bool Near(System.Numerics.Vector3 at, float wide, float north, float south) => far ? MathF.Abs(at.X - x) < 13f && at.Z - y is > -8f and < 11f : MathF.Abs(at.X - x) < wide && at.Z - y > -north && at.Z - y < south;
            bool Piece(Func<SkyArt.Piece, bool> is_, float wide, float north, float south) => world.TravelNow.Any(q => !q.Flat && is_(q.Piece) && Near(q.At, wide, north, south));
            bool There() => what switch
            {
                "balloon" => Piece(p => p.H == 112 && p.Y == 0, 8f, 1f, 9f),
                "airship" => Piece(p => p == SkyArt.Airship, 6f, 1f, 9f),
                "plane" => Piece(p => p == SkyArt.Plane, 4f, 0f, 11f),
                "boat" => Piece(p => p == SkyArt.Sail || p == SkyArt.Sail2 || p == SkyArt.Fisher || p == SkyArt.Steamer, 9f, 7f, 6f),
                "fireworks" => world.ShellsNow.Count(s => !s.Climbing && s.Burst < 0.6f) >= 3,
                "lanterns" => world.TravelNow.Count(q => q.Piece == SkyArt.Lantern && MathF.Abs(q.At.X - x) < 11f && MathF.Abs(q.At.Z - y) < 9f) >= 6,
                "whirl" => world.TravelNow.Any(q => q.Piece.H == 76 && q.Tint.A > 180 && Near(q.At, 9f, 5f, 5f)),
                "weed" => Piece(p => p.Y == 80 && p.H == 28, 9f, 6f, 6f),
                _ => true
            };
            double waited = 0;
            while (!There() && waited < 120) { Skip(0.25); waited += 0.25; }
            if (!There()) { Console.WriteLine($"  {name}: none in {waited:0} seconds"); continue; }
            // (TRAVEL_TIMES=1: what it costs instead: ten frames with all of it and ten without, by turns, so that whatever else the machine does falls on both alike)
            if (Environment.GetEnvironmentVariable("TRAVEL_TIMES") == "1")
            {
                var spent = new[] { new List<double>(), new List<double>() };
                for (int i = 0; i < 480; i++)
                {
                    int with = i / 10 % 2;
                    world.NoTravel = with == 0;
                    var watch = System.Diagnostics.Stopwatch.StartNew();
                    Frames(1);
                    if (i % 10 > 0) spent[with].Add(watch.Elapsed.TotalMilliseconds);
                }
                world.NoTravel = false;
                foreach (var list in spent) list.Sort();
                double Share(int with, double at) => spent[with][(int)(spent[with].Count * at)];
                Console.WriteLine($"  {name}: floor {Share(0, 0.1):F2} without, {Share(1, 0.1):F2} with; median {Share(0, 0.5):F2} without, {Share(1, 0.5):F2} with");
                continue;
            }
            // (TRAVEL_FILM=6: six seconds of it, twenty pictures a second, one place after another, film_00000 on)
            if (int.TryParse(Environment.GetEnvironmentVariable("TRAVEL_FILM"), out int seconds))
                for (int i = 0; i < seconds * 20; i++) { Frames(3); Shot($"film_{filmed++:00000}"); }
            else { Frames(1); Shot($"{name}_1"); Frames(60); Shot($"{name}_2"); }
            Console.WriteLine($"  {name}: after {waited:0} s; {world.TravelNow.Count} pictures, {world.WildNow.Count} small ones, {world.ShellsNow.Count} shells");
        }
        engine.Settings.TimeOfDay = TimeOfDay.Day; engine.ApplySettings(window: false);
    }

    // The open tile of an area a thing is seen best from: a few rows from a boat's lane or a fall's foot, in the middle of the dry sand; else the middle of its ground
    (int X, int Y)? SeenFrom(Map map, string key, string what)
    {
        if (map.AreaBounds(key) is not (int X, int Y, int Width, int Height) b) return null;
        var area = map.FindArea(key);
        IEnumerable<(int X, int Y)> Open()
        {
            for (int y = b.Y; y < b.Y + b.Height; y++) for (int x = b.X; x < b.X + b.Width; x++) if (map.AreaAt(x, y) == area && map.IsWalkable(x, y)) yield return (x, y);
        }
        double Off((int X, int Y) t) => what switch
        {
            "boat" => Lanes(t).Select(l => Math.Abs(Math.Abs(l.Z - t.Y) - 4.5) + Math.Max(0, Math.Max(l.West - t.X, t.X - l.East))).DefaultIfEmpty(1e6).Min(),
            "falls" => LandAirs.FallsNear(map, t.X, t.Y).Select(f => Math.Abs(t.Y - f.Foot - 4) + Math.Abs(t.X - f.Middle) - f.Wide * 0.5).DefaultIfEmpty(1e6).Min(),
            _ => 0
        };
        IEnumerable<Travellers.Lane> Lanes((int X, int Y) t)
        {
            for (int sz = (t.Y - 8) / Travellers.LaneDeep; sz <= (t.Y + 8) / Travellers.LaneDeep; sz++)
                for (int sx = (t.X - 40) / Travellers.LaneWide; sx <= (t.X + 20) / Travellers.LaneWide; sx++)
                    if (Travellers.LaneOf(map, sx, sz) is { } lane) yield return lane;
        }
        if (what == "fireworks" && game.World.ShowsOff(map).Where(s => map.AreaAt((int)s.X, (int)s.Y + 1) == area).ToList() is { Count: > 0 } shows)
            return Open().MinBy(t => Math.Abs(t.X - shows[0].X) + Math.Abs(t.Y - shows[0].Y - 2));
        if (what is "whirl" or "weed")
        {
            var dry = Open().Where(t => LandAirs.DryOf(map, t.X / Map.ChunkTiles, t.Y / Map.ChunkTiles) != LandAirs.DryKind.None && map.GetGroundTile(t.X, t.Y) is TileType.Sand or TileType.Snow).ToList();
            if (dry.Count == 0)
            {
                Console.WriteLine($"  {key} on {map.Name}: no dry stretch among {string.Join(", ", Open().GroupBy(t => map.GetGroundTile(t.X, t.Y)).OrderByDescending(g => g.Count()).Take(5).Select(g => $"{g.Count()} {g.Key}"))}");
                return null;
            }
            double mx = dry.Average(t => t.X), my = dry.Average(t => t.Y);
            return dry.MinBy(t => (t.X - mx) * (t.X - mx) + (t.Y - my) * (t.Y - my));
        }
        if (what is not ("boat" or "falls")) return SpotIn(map, key);
        var best = Open().Select(t => (Tile: t, Off: Off(t))).OrderBy(t => t.Off).FirstOrDefault();
        return best.Tile == default || best.Off > 9 ? null : best.Tile;
    }
}
