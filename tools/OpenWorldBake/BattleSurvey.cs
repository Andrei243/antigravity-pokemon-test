using System.Globalization;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.OpenWorld;
using Raylib_cs;

namespace OpenWorldBake;

/// <summary>
/// <c>battles [folder ...] [--places n] [--seed n] [--sun] [--two|--horde] [--out dir]</c> (plan 50 · IP1): asks
/// <see cref="BattleGround"/> for the ground of ten thousand battles in each open map (or those of the folders named),
/// where battles begin: in the zones' grass, anywhere else that is walked, on the water, and before every trainer who
/// stands there. It prints how many stand where the two met, turned or slid, how many have no place, and what was
/// missing; nothing is baked and nothing written but, with <c>--out</c>, a picture of each map and a list of the places
/// that fail. Counts, never timings. It ends with 1 where more than one place in fifty of a map has none (decision 7).
/// </summary>
public static class BattleSurvey
{
    /// <summary>Decision 7: more than this share of the places failing is not good enough.</summary>
    public const double MostFailing = 1 / 50.0;

    enum Where { Zone, Walked, Water, Trainer }

    private static (int Own, int Foe) several = (1, 1);

    private static BattleAsk Of(BattleAsk ask) => several == (1, 1) ? ask : ask with
    {
        OwnRow = Enumerable.Repeat(ask.OwnMetres, several.Own).ToArray(), FoeRow = Enumerable.Repeat(ask.FoeMetres, several.Foe).ToArray()
    };

    sealed record Meeting(Where Where, string Name, BattleAsk Ask);

    sealed class Tally
    {
        public int Asked, AsMet, Turned, Slid, Failed, Shaded;
        public double SlidMetres;
    }

    public static int Run(string[] args)
    {
        var folders = new List<string>();
        int places = 10_000;
        uint seed = 50;
        bool sun = false;
        string? dir = null;
        for (int i = 0; i < args.Length; i++)
            switch (args[i])
            {
                case "--places": places = int.Parse(args[++i], CultureInfo.InvariantCulture); break;
                case "--seed": seed = uint.Parse(args[++i], CultureInfo.InvariantCulture); break;
                case "--sun": sun = true; break;
                // (plan 50 · IP12: the same meetings of two on each side, or of one against five)
                case "--two": several = (2, 2); break;
                case "--horde": several = (1, 5); break;
                case "--out": dir = args[++i]; break;
                default:
                    if (args[i].StartsWith("--")) { Console.Error.WriteLine($"unknown argument {args[i]}"); return 2; }
                    folders.Add(args[i]);
                    break;
            }
        if (RegionFolders.Repository() is not { } root) { Console.Error.WriteLine("battles: the repository's folder isn't found from here"); return 2; }
        string worlds = Path.Combine(root, "PokemonPlatinumEngine", "Data", "world3d");
        if (folders.Count == 0) folders.AddRange(Directory.GetDirectories(worlds).Select(d => Path.GetFileName(d)!).Order());
        foreach (string f in folders)
            if (RegionFolders.Find(f) == null) { Console.Error.WriteLine($"battles: no region {f}"); return 2; }
        if (dir != null) Directory.CreateDirectory(dir);
        _ = PokemonDatabase.GetAll();

        // A map to a thread, each with its own land; told in the folders' order
        var told = new string[folders.Count];
        var good = new bool[folders.Count];
        Parallel.For(0, folders.Count, new ParallelOptions { MaxDegreeOfParallelism = 4 }, i =>
        {
            using var into = new StringWriter(CultureInfo.InvariantCulture);
            good[i] = true;
            foreach (var map in OpenPlaceFiles.LoadRegion(RegionFolders.Find(folders[i])!))
            {
                var (asked, none, unlike) = Ask(map, places, seed, sun, dir, into);
                good[i] &= none <= asked * MostFailing && unlike == 0;
            }
            told[i] = into.ToString();
        });
        foreach (string text in told) Console.Write(text);
        return good.All(g => g) ? 0 : 1;
    }

    static double MetresOf(string look) =>
        (PokemonDatabase.Get(look) ?? PokemonDatabase.SpeciesOfForm(look))?.Height ?? 1.0;

    /// <summary>The meetings asked about in a map: the same for a seed.</summary>
    static List<Meeting> Meetings(OpenMap map, int places, uint seed)
    {
        var nav = map.Land?.Nav ?? throw new InvalidDataException($"{map.Name} has no navigation mesh: bake its region");
        var draw = new SplitMix(seed ^ SplitMix.Fnv(map.Name));
        var starts = map.Markers.Select(m => m.Pos).Concat(map.People.Select(p => p.Home));
        var flags = OpenNavFlags.Walk | OpenNavFlags.Drop | OpenNavFlags.Swim | OpenNavFlags.Jump | OpenNavFlags.HighJump | OpenNavFlags.Climb | OpenNavFlags.Glide;
        var walk = OpenWalk.From(nav, starts, flags);

        double AreaOf(OpenNavPolygon p)
        {
            double twice = 0;
            for (int k = 2; k < p.Corners.Length; k++)
            {
                OpenVec a = nav.Corner(p, 0), b = nav.Corner(p, k - 1), c = nav.Corner(p, k);
                twice += Math.Abs(OpenNavMesh.Turn(a.X, a.Z, b.X, b.Z, c.X, c.Z));
            }
            return twice / 2;
        }
        // The polygons come to, by where a battle in them would be, with their ground's running sum to draw from
        var zonesOf = new (List<OpenNavPolygon> P, List<double> Sum, List<OpenZone?> Zone)[3];
        for (int i = 0; i < 3; i++) zonesOf[i] = (new(), new(), new());
        var zones = map.Zones.Select(z => (Zone: z, X0: z.Polygon.Min(p => p.X), Z0: z.Polygon.Min(p => p.Z), X1: z.Polygon.Max(p => p.X), Z1: z.Polygon.Max(p => p.Z))).ToList();
        foreach (int id in walk.Reached)
        {
            var p = nav.Polygons[id];
            OpenZone? zone = null;
            foreach (var z in zones)
            {
                if (z.Zone.Water != p.Swim || p.Hub.X < z.X0 || p.Hub.X > z.X1 || p.Hub.Z < z.Z0 || p.Hub.Z > z.Z1) continue;
                if (p.Swim ? OpenPolygons.Holds(z.Zone.Polygon, p.Hub.X, p.Hub.Z) : z.Zone.Contains(p.Hub)) { zone = z.Zone; break; }
            }
            var (list, sum, of) = zonesOf[p.Swim ? 2 : zone != null ? 0 : 1];
            list.Add(p);
            of.Add(zone);
            sum.Add((sum.Count > 0 ? sum[^1] : 0) + AreaOf(p));
        }

        var species = map.Zones.SelectMany(z => z.Slots).Select(s => s.Species).Distinct().Order(StringComparer.Ordinal).ToList();
        if (species.Count == 0) species.Add("Pikachu");
        double Tall(OpenZone? zone) => MetresOf(zone is { Slots.Count: > 0 } z ? z.Slots[draw.Int(z.Slots.Count)].Species : species[draw.Int(species.Count)]);

        var meetings = new List<Meeting>();
        void Draw(int which, int count, Where where)
        {
            var (list, sum, of) = zonesOf[which];
            if (list.Count == 0) return;
            for (int n = 0; n < count; n++)
            {
                double at = (draw.Next() / 4294967296.0) * sum[^1];
                int i = sum.BinarySearch(at);
                if (i < 0) i = ~i;
                i = Math.Min(i, list.Count - 1);
                var p = list[i];
                // A triangle of its fan by its area, and a point of that
                double left = (draw.Next() / 4294967296.0) * AreaOf(p);
                int k = 2;
                for (; k < p.Corners.Length - 1; k++)
                {
                    OpenVec a0 = nav.Corner(p, 0), b0 = nav.Corner(p, k - 1), c0 = nav.Corner(p, k);
                    left -= Math.Abs(OpenNavMesh.Turn(a0.X, a0.Z, b0.X, b0.Z, c0.X, c0.Z)) / 2;
                    if (left <= 0) break;
                }
                double u = draw.Float(), v = draw.Float();
                if (u + v > 1) (u, v) = (1 - u, 1 - v);
                OpenVec a = nav.Corner(p, 0), b = nav.Corner(p, k - 1), c = nav.Corner(p, k);
                double x = a.X + (b.X - a.X) * u + (c.X - a.X) * v, z = a.Z + (b.Z - a.Z) * u + (c.Z - a.Z) * v;
                double y = nav.FeetIn(p, x, z), way = draw.Float() * Math.PI * 2;
                // As the two touch: the reach of a wild meeting
                double apart = OpenWildField.TouchReach / 1000.0;
                meetings.Add(new Meeting(where, of[i]?.Name ?? map.AreaAt(OpenPos.FromMetres(x, y, z))?.Key ?? "",
                    new BattleAsk(OpenPos.FromMetres(x, y, z), OpenPos.FromMetres(x + Math.Sin(way) * apart, y, z + Math.Cos(way) * apart), Tall(of[i]), Tall(of[i])) { Afloat = p.Swim }));
            }
        }
        int water = zonesOf[2].P.Count == 0 ? 0 : places / 10, grass = zonesOf[0].P.Count == 0 ? 0 : (places - water) / 2;
        Draw(0, grass, Where.Zone);
        Draw(1, places - water - grass, Where.Walked);
        Draw(2, water, Where.Water);
        foreach (var person in map.People)
        {
            if (person.TrainerId == null || person.Species != null) continue;
            // Two metres before them, where they speak
            double yaw = OpenYaw.Radians(person.HomeYaw), x = person.Home.MetresX + Math.Sin(yaw) * 2, z = person.Home.MetresZ + Math.Cos(yaw) * 2;
            double y = map.Ground.Footing(x, z, person.Home.MetresY + 1.5, person.Home.MetresY - 1.5)?.Y ?? person.Home.MetresY;
            meetings.Add(new Meeting(Where.Trainer, person.Key, new BattleAsk(OpenPos.FromMetres(x, y, z), person.Home, Tall(null), Tall(null)) { FoeHasTrainer = true }));
        }
        return meetings;
    }

    /// <summary>Asks a map's places and tells of them: how many were asked, how many had none and how many were answered otherwise the second time.</summary>
    public static (int Asked, int None, int Unlike) Ask(OpenMap map, int places, uint seed, bool sun, string? dir, TextWriter into)
    {
        // (a sun of the forenoon, in the south-east and half way up)
        OpenVec? light = sun ? new OpenVec(0.5, 0.7, 0.5).Normalized() : null;
        // A chunk at a time, row by row, so the land is read once
        const int side = OpenMap.ChunkSide;
        var meetings = Meetings(map, places, seed)
            .OrderBy(m => (int)Math.Floor(m.Ask.Player.Z / (double)side)).ThenBy(m => (int)Math.Floor(m.Ask.Player.X / (double)side)).ThenBy(m => m.Ask.Player.X).ThenBy(m => m.Ask.Player.Z).ToList();
        var tallies = Enum.GetValues<Where>().ToDictionary(w => w, _ => new Tally());
        var faults = new Dictionary<BattleFault, int>();
        var inTheWay = new Dictionary<string, int>();
        var failed = new List<(Meeting M, BattleSearch S)>();
        var dots = new List<(OpenPos At, Color Colour)>();
        long columns = 0, rays = 0, lines = 0;
        int mostColumns = 0, mostRays = 0, unlike = 0, row = int.MinValue;
        for (int n = 0; n < meetings.Count; n++)
        {
            var m = meetings[n];
            int z = (int)Math.Floor(m.Ask.Player.Z / (double)side);
            if (z != row) { map.Land!.Forget(); row = z; }
            var ask = Of(m.Ask) with { Sun = light };
            var search = BattleGround.Find(map, ask);
            // One in a hundred is asked twice: the same answer, or it is no function
            if (n % 100 == 0 && BattleGround.Find(map, ask).Place?.ToString() != search.Place?.ToString()) unlike++;
            var tally = tallies[m.Where];
            tally.Asked++;
            columns += search.Columns; rays += search.Rays; lines += search.Lines;
            mostColumns = Math.Max(mostColumns, search.Columns);
            mostRays = Math.Max(mostRays, search.Rays);
            Color colour;
            if (search.Place is not { } place)
            {
                tally.Failed++;
                faults[search.Fault] = faults.GetValueOrDefault(search.Fault) + 1;
                foreach (var (kind, count) in search.InTheWay) inTheWay[kind] = inTheWay.GetValueOrDefault(kind) + (count > 0 ? 1 : 0);
                failed.Add((m, search));
                colour = new Color(230, 40, 40, 255);
            }
            else
            {
                if (!place.Sunlit) tally.Shaded++;
                if (place.Slid > 0) { tally.Slid++; tally.SlidMetres += place.Slid; colour = new Color(250, 170, 40, 255); }
                else if (place.Turned > 0) { tally.Turned++; colour = new Color(240, 226, 60, 255); }
                else { tally.AsMet++; colour = new Color(70, 200, 90, 255); }
            }
            if (dir != null) dots.Add((m.Ask.Player, colour));
        }

        var all = tallies.Values.ToList();
        int asked = all.Sum(t => t.Asked), none = all.Sum(t => t.Failed);
        double rate = none / (double)Math.Max(1, asked);
        into.WriteLine($"{map.Name}: {asked} places asked, {none} with none ({Percent(none, asked)}{(rate > MostFailing ? ", !! more than one in fifty" : "")})");
        foreach (var (where, t) in tallies)
            if (t.Asked > 0)
                into.WriteLine($"  {where switch { Where.Zone => "wild grass", Where.Walked => "other ground", Where.Water => "on the water", _ => "before a trainer" },-17} {t.Asked,6}: as met {Percent(t.AsMet, t.Asked)}, turned {Percent(t.Turned, t.Asked)}, "
                    + $"slid {Percent(t.Slid, t.Asked)} ({(t.Slid > 0 ? t.SlidMetres / t.Slid : 0):0.0} m on the mean){(sun ? $", in shadow {Percent(t.Shaded, t.Asked)}" : "")}, none {Percent(t.Failed, t.Asked)}");
        if (none > 0)
        {
            into.WriteLine("  what was missing: " + string.Join(", ", faults.OrderByDescending(f => f.Value).Select(f => $"{f.Key} {f.Value}")));
            into.WriteLine("  standing near those with none: " + string.Join(", ", inTheWay.OrderByDescending(f => f.Value).Take(12).Select(f => $"{f.Key} {f.Value}")));
            into.WriteLine("  where: " + string.Join(", ", failed.GroupBy(f => f.M.Where == Where.Trainer ? "trainers" : f.M.Name).OrderByDescending(g => g.Count()).Take(12).Select(g => $"{g.Key} {g.Count()}")));
        }
        into.WriteLine($"  a search asks {columns / Math.Max(1, asked)} columns, {lines / Math.Max(1, asked)} lines and {rays / (double)Math.Max(1, asked):0.0} rays on the mean, {mostColumns} columns and {mostRays} rays at most"
            + (unlike > 0 ? $"; !! {unlike} answered otherwise the second time" : "; asked twice, answered the same"));
        if (dir != null)
        {
            File.WriteAllLines(Path.Combine(dir, $"battles_{map.Name}.txt"), failed.Select(f => string.Create(CultureInfo.InvariantCulture,
                $"{f.S.Fault}\t{f.M.Where}\t{f.M.Name}\t{f.M.Ask.Player.MetresX:0.0},{f.M.Ask.Player.MetresY:0.0},{f.M.Ask.Player.MetresZ:0.0}\t{f.M.Ask.OwnMetres:0.0} m and {f.M.Ask.FoeMetres:0.0} m\tas met: {f.S.AsMet}\t{string.Join(" ", f.S.InTheWay.OrderByDescending(k => k.Value).Take(4).Select(k => $"{k.Key}:{k.Value}"))}")));
            Picture(map, dots, Path.Combine(dir, $"battles_{map.Name}.png"));
            into.WriteLine($"  wrote {Path.Combine(dir, $"battles_{map.Name}.png")} and .txt (green as met, yellow turned, orange slid, red none; grey what is walked, blue what is swum)");
        }
        return (asked, none, unlike);
    }

    static string Percent(int part, int whole) => string.Create(CultureInfo.InvariantCulture, $"{part * 100.0 / Math.Max(1, whole):0.0}%");

    /// <summary>The map from above: what is walked and swum, and a dot to a place asked, the failed over the rest.</summary>
    static void Picture(OpenMap map, List<(OpenPos At, Color Colour)> dots, string path)
    {
        var nav = map.Land!.Nav!;
        double x0 = map.Land.Chunks.Min(c => c.X) * 32.0, z0 = map.Land.Chunks.Min(c => c.Z) * 32.0;
        double x1 = (map.Land.Chunks.Max(c => c.X) + 1) * 32.0, z1 = (map.Land.Chunks.Max(c => c.Z) + 1) * 32.0;
        double scale = 1600 / Math.Max(x1 - x0, z1 - z0);
        var canvas = new PixelCanvas((int)((x1 - x0) * scale) + 1, (int)((z1 - z0) * scale) + 1);
        canvas.Fill(new Color(24, 26, 32, 255));
        void Dot(double x, double z, int r, Color c)
        {
            int px = (int)((x - x0) * scale), pz = (int)((z - z0) * scale);
            for (int k = -r; k <= r; k++)
                for (int i = -r; i <= r; i++) canvas.Set(px + i, pz + k, c);
        }
        foreach (var p in nav.Polygons) Dot(p.Hub.MetresX, p.Hub.MetresZ, 0, p.Swim ? new Color(40, 70, 110, 255) : new Color(74, 78, 84, 255));
        bool Red(Color c) => c.G < 60;
        foreach (var (at, c) in dots.Where(d => !Red(d.Colour))) Dot(at.MetresX, at.MetresZ, 0, c);
        foreach (var (at, c) in dots.Where(d => Red(d.Colour))) Dot(at.MetresX, at.MetresZ, 1, c);
        Pictures.Save(canvas, path);
    }
}
