partial class Harness
{
    // ---------------------------------------------------------------- a whole region of the grid, a shot to an area

    // `regions <region> [part/parts] [day|evening|night|dawn] [area ...]` goes round every open area of the region that lies
    // under the sky (caves with REGIONS_CAVES=1), stands the player on the open tile nearest the middle of its ground and
    // shoots it (<region>_<area>[_<hour>]), so that a region can be looked at whole. Two or three parts can be run side by
    // side, each with an out dir of its own. REGIONS_STRIP=1 shoots each place four times a third of a second apart as
    // well (_s1 to _s4), to see what moves there; REGIONS_TIMES=1 prints the frame's time instead of shooting, =2 its floor and each pass's share.
    public void RegionsMode()
    {
        string region = args.Length > 2 ? args[2] : "Sinnoh";
        var rest = args.Skip(3).ToList();
        int part = 0, parts = 1;
        if (rest.Count > 0 && rest[0].Split('/') is [var a, var b] && int.TryParse(a, out part) && int.TryParse(b, out parts)) { part--; rest.RemoveAt(0); }
        else part = 0;
        var hours = new Dictionary<string, TimeOfDay>(StringComparer.OrdinalIgnoreCase)
        {
            ["day"] = TimeOfDay.Day, ["evening"] = TimeOfDay.Twilight, ["night"] = TimeOfDay.Night, ["dawn"] = TimeOfDay.Morning
        };
        string hour = rest.Count > 0 && hours.ContainsKey(rest[0]) ? rest[0].ToLowerInvariant() : "day";
        if (rest.Count > 0 && hours.ContainsKey(rest[0])) rest.RemoveAt(0);
        engine.Settings.TimeOfDay = hours[hour];
        engine.ApplySettings(window: false);

        // REGIONS_CAVES=1 adds the caves, =only shoots them alone; REGIONS_ROOMS=1 shoots the region's rooms instead of its
        // open country, one to a plan (rooms of the same size, people and furniture are shot once)
        string caveWish = Environment.GetEnvironmentVariable("REGIONS_CAVES") ?? "";
        bool caves = caveWish is "1" or "only", rooms = Environment.GetEnvironmentVariable("REGIONS_ROOMS") == "1";
        int strip = int.TryParse(Environment.GetEnvironmentVariable("REGIONS_STRIP"), out int apart) ? apart == 1 ? 20 : apart : 0; bool times = Environment.GetEnvironmentVariable("REGIONS_TIMES") is "1" or "2";
        var places = new List<(string Key, Map Map)>();
        var plans = new HashSet<string>();
        foreach (var name in MapDatabase.MapNames)
        {
            var map = MapDatabase.Get(name);
            if (rooms)
            {
                if (!map.IsIndoors || !string.Equals(RegionDatabase.RegionOfMap(name)?.Id, region, StringComparison.OrdinalIgnoreCase)) continue;
                if (rest.Count > 0 ? rest.Contains(name) : plans.Add($"{map.Width}x{map.Height} {map.Interior} {string.Join(',', map.Props.Take(12).Select(p => $"{p.Type}{p.X - map.Props[0].X}"))}")) places.Add(("", map));
                continue;
            }
            if (caveWish == "only" && !map.IsCave) continue;
            if (map.IsIndoors || map.IsVoid || map.IsCave && !caves || map.IsUnderwater || !map.IsStreamed) continue;
            if (!string.Equals(RegionDatabase.RegionOfMap(name)?.Id, region, StringComparison.OrdinalIgnoreCase)) continue;
            foreach (var area in map.Areas)
                if (area.Key.Length > 0 && (rest.Count == 0 || rest.Contains(area.Key))) places.Add((area.Key, map));
        }
        Console.WriteLine($"{region}: {places.Count} places, part {part + 1} of {parts}");
        for (int i = part; i < places.Count; i += parts)
        {
            var (key, map) = places[i];
            if (SpotIn(map, key) is not { } at) { Console.WriteLine($"  {key}: no open ground"); continue; }
            At(map.Name, at.X, at.Y, Direction.Down);
            // (on a bridge, whoever walked there stands on its deck and not on the sea's bed)
            if (map.DeckAt(at.X, at.Y) is { } deck) game.Player.SetHeight(deck);
            string shot = $"{region.ToLowerInvariant()}_{(key.Length > 0 ? key : map.Name)}{(hour == "day" ? "" : "_" + hour)}";
            if (times)
            {
                // (REGIONS_TIMES=2: the scene's floor and each pass's share of it, as `profile` tells them)
                if (Environment.GetEnvironmentVariable("REGIONS_TIMES") == "2") Profile(shot, 150); else Timing(shot, 120);
                continue;
            }
            Frames(30); // whatever eases in has eased in, whatever lives there is about its business
            Shot(shot);
            if (strip > 0) for (int s = 1; s <= 4; s++) { Frames(strip); Shot($"{shot}_s{s}"); }
            Console.WriteLine($"  {shot}: {map.Name} ({at.X}, {at.Y})");
        }
        engine.Settings.TimeOfDay = TimeOfDay.Day;
        engine.ApplySettings(window: false);
    }

    // The open tile nearest the middle of an area's open ground on one map; null where it has none
    static (int X, int Y)? SpotIn(Map map, string key)
    {
        // (a room is looked for whole)
        if ((key.Length == 0 ? (0, 0, map.Width, map.Height) : map.AreaBounds(key)) is not (int X, int Y, int Width, int Height) b) return null;
        var area = key.Length == 0 ? null : map.FindArea(key);
        var open = new List<(int X, int Y)>();
        for (int y = b.Y; y < b.Y + b.Height; y++)
            for (int x = b.X; x < b.X + b.Width; x++)
                if ((area == null || map.AreaAt(x, y) == area) && map.IsWalkable(x, y)) open.Add((x, y));
        if (open.Count == 0) return null;
        double cx = open.Average(t => t.X), cy = open.Average(t => t.Y);
        return open.MinBy(t => (t.X - cx) * (t.X - cx) + (t.Y - cy) * (t.Y - cy));
    }
}

partial class Harness
{
    // ---------------------------------------------------------------- what moves there

    // `wildlife <region> <area>`: the livelier land at work (style guide, "Livelier land"), found where it is and not typed:
    // a group of small Pokémon walked up to and off (<region>_<area>_startled_1 to _6), a flock overhead (_flock_1, _2), a
    // fish out of the water (_fish), the wood's shafts at dawn (_shafts), and a lighthouse's beam after dark (_beam_1, _2).
    // It prints what was about at each; what isn't found there is said and left out.
    public void WildlifeMode()
    {
        string region = args.Length > 2 ? args[2] : "Sinnoh", key = args.Length > 3 ? args[3] : "route_201";
        var map = MapDatabase.MapNames.Select(MapDatabase.Get).First(m => m.IsStreamed && !m.IsIndoors
            && string.Equals(RegionDatabase.RegionOfMap(m.Name)?.Id, region, StringComparison.OrdinalIgnoreCase) && m.FindArea(key) != null);
        var spot = SpotIn(map, key) ?? throw new InvalidOperationException($"{key} has no open ground");
        string name = $"{region.ToLowerInvariant()}_{key}";
        At(map.Name, spot.X, spot.Y, Direction.Down); Frames(60);

        // The great wheel, where the place has it: from its door, from beside its station by day and after dark, and a moment on
        if (FerrisWheel.On(map).FirstOrDefault(b => map.FindArea(key) == map.AreaAt(b.X0, b.Y1 + 1)) is { } hall)
        {
            foreach (var (hour, tag) in new[] { (TimeOfDay.Day, ""), (TimeOfDay.Night, "_night") })
            {
                engine.Settings.TimeOfDay = hour; engine.ApplySettings(window: false);
                foreach (var (what, x, y) in new[] { ("door", (hall.X0 + hall.X1) / 2, hall.Y1 + 2), ("beside", hall.X0 - 2, hall.Y1 - 3), ("behind", (hall.X0 + hall.X1) / 2, hall.Y0 - 2) })
                {
                    var tile = Enumerable.Range(-6, 13).SelectMany(dx => Enumerable.Range(-3, 7).Select(dz => (X: x + dx, Y: y + dz)))
                        .Where(t => map.InBounds(t.X, t.Y) && map.IsWalkable(t.X, t.Y)).OrderBy(t => Math.Abs(t.X - x) + 2 * Math.Abs(t.Y - y)).FirstOrDefault();
                    if (tile == default) { Console.WriteLine($"  the wheel, {what}: no open ground"); continue; }
                    At(map.Name, tile.X, tile.Y, Direction.Down); Frames(30); Shot($"{name}_wheel_{what}{tag}");
                    Console.WriteLine($"  the wheel, {what}: {tile}, its hall {hall.X0},{hall.Y0} to {hall.X1},{hall.Y1}");
                }
            }
            engine.Settings.TimeOfDay = TimeOfDay.Day; engine.ApplySettings(window: false);
            return;
        }

        // The nearest group a way leads to, walked up to a tile at a time and shot as it goes
        var world = game.World;
        var group = world.CrittersNow.Where(c => !float.IsNaN(c.Floor)).OrderBy(c => MathF.Abs(c.At.X - spot.X) + MathF.Abs(c.At.Z - spot.Y)).ToList();
        Console.WriteLine($"  about: {string.Join(", ", group.Select(c => $"{c.Species} {c.At.X:F1},{c.At.Z:F1}"))}");
        if (group.Count > 0)
        {
            var (gx, gz) = ((int)group[0].At.X, (int)group[0].At.Z);
            var from = Enumerable.Range(-7, 15).SelectMany(dx => Enumerable.Range(-5, 11).Select(dz => (X: gx + dx, Y: gz + dz)))
                .Where(t => Math.Max(Math.Abs(t.X - gx), Math.Abs(t.Y - gz)) == 5 && map.IsWalkable(t.X, t.Y)).OrderBy(t => Math.Abs(t.Y - gz)).FirstOrDefault();
            if (from != default)
            {
                world.ForgetWildlife();
                At(map.Name, from.X, from.Y, gx > from.X ? Direction.Right : Direction.Left); Frames(20);
                Shot($"{name}_startled_1");
                int shot = 2;
                for (int step = 1; step <= 3; step++) { game.Player.SetPosition(from.X + Math.Sign(gx - from.X) * step, from.Y, gx > from.X ? Direction.Right : Direction.Left); Frames(1); if (step >= 2) break; }
                for (; shot <= 6; shot++) { Frames(14); Shot($"{name}_startled_{shot}"); }
            }
        }

        // (Skip draws one frame in six, which is all looking for something needs)
        bool Wait(string what, Func<bool> there, double seconds)
        {
            for (double t = 0; t < seconds; t += 0.25) { Skip(0.25); if (there()) return true; }
            Console.WriteLine($"  {what}: none in {seconds:0} seconds");
            return false;
        }
        At(map.Name, spot.X, spot.Y, Direction.Down);
        var at = new System.Numerics.Vector2(spot.X, spot.Y);
        if (Wait("a flock", () => world.WildNow.Count(q => !q.Flat && q.Cell is >= WildlifeArt.Bird and < WildlifeArt.Bird + 4 && MathF.Abs(q.At.X - at.X) < 6f && q.At.Z - at.Y is > -1f and < 6f) >= 4, 240))
        { Shot($"{name}_flock_1"); Frames(24); Shot($"{name}_flock_2"); }
        if (Wait("a fish", () => world.CrittersNow.Any(c => float.IsNaN(c.Floor) && MathF.Abs(c.At.X - at.X) < 9f && MathF.Abs(c.At.Z - at.Y) < 5f), 45)) { Frames(20); Shot($"{name}_fish"); }

        engine.Settings.TimeOfDay = TimeOfDay.Morning; engine.ApplySettings(window: false);
        At(map.Name, spot.X, spot.Y, Direction.Down); Frames(60); Shot($"{name}_shafts");
        if (world.Beacons(map).Count > 0)
        {
            var lamp = world.Beacons(map)[0];
            engine.Settings.TimeOfDay = TimeOfDay.Night; engine.ApplySettings(window: false);
            for (int dy = 5; dy < 14; dy++)
                if (map.IsWalkable((int)lamp.X, (int)lamp.Z + dy)) { At(map.Name, (int)lamp.X, (int)lamp.Z + dy, Direction.Up); break; }
            Frames(30); Shot($"{name}_beam_1"); Frames(120); Shot($"{name}_beam_2");
            Console.WriteLine($"  the lamp: {lamp}");
        }
        engine.Settings.TimeOfDay = TimeOfDay.Day; engine.ApplySettings(window: false);
    }
}
