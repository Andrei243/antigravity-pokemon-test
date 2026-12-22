using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Data;

/// <summary>The ways a wild Pokémon is met in a place, as the Pokédex's area page tells them apart.</summary>
[Flags]
public enum HabitatWays
{
    None = 0,
    Morning = 1,
    Day = 2,
    Night = 4,
    Surfing = 8,
    OldRod = 16,
    GoodRod = 32,
    SuperRod = 64,
    /// <summary>Met in a way of its own, which the habitat's <see cref="Habitat.How"/> tells (plan 08 · P12).</summary>
    Special = 128,
    /// <summary>One of our own species past level 100, in a rare slot of its own after the Hall of Fame (plan 03 · D15).</summary>
    Ours = 256,
    /// <summary>Shaken out of a tree with Headbutt (plan 38 · EX4; HeartGold's trees).</summary>
    Headbutt = 512,
    /// <summary>Met in a hideaway under the Underground, after Sinnoh's Hall of Fame (plan 38 · EX6).</summary>
    Hideaway = 1024,
    Grass = Morning | Day | Night,
    Fishing = OldRod | GoodRod | SuperRod
}

/// <summary>A place a species lives: the areas of one name (a cave's floors are one place), where it is on the map and how it is met there.</summary>
public sealed record Habitat(string Name, IReadOnlyList<(int X, int Y)> Cells, HabitatWays Ways)
{
    /// <summary>How it is met where it is <see cref="HabitatWays.Special"/>: "The Hallowed Tower".</summary>
    public string? How { get; init; }
}

/// <summary>A species that lives in a cell of the map, the place it lives in there and the ways it is met (plan 10 · F11).</summary>
public sealed record HabitatHere(string Species, string Place, HabitatWays Ways);

/// <summary>
/// Where each species lives in a region, for the Pokédex's area page (plan 03 · D10): read from the region's
/// habitats file (<see cref="WorldHabitatsFile"/>), which <c>tools/MapImporter</c> writes for every area with wild
/// Pokémon, open or not, with a coarse picture of the overworld to show them on; and from the hand-written special
/// file (<see cref="SpecialFileName"/>, plan 08 · P12) the Pokémon no table lists, met in a way of their own.
/// </summary>
public sealed class Habitats
{
    private readonly Dictionary<string, List<Habitat>> bySpecies = new(StringComparer.OrdinalIgnoreCase);
    private readonly string[] map;

    public int Width { get; }
    public int Height { get; }

    /// <summary>The hand-written file beside the habitats file, which the importer never writes.</summary>
    public const string SpecialFileName = "special.json";

    /// <param name="ours">The overlays' slots of our own species past level 100, by area key (plan 03 · D15): shown in the areas of those keys.</param>
    /// <param name="hideaways">The hideaways under the Underground (plan 38 · EX6): each place's name, the cells over its way down and its species.</param>
    public Habitats(WorldHabitatsFile file, WorldHabitatsFile? special = null, IEnumerable<(string Key, OverlayOurs Ours)>? ours = null,
        IEnumerable<(string Name, IReadOnlyList<(int X, int Y)> Cells, IEnumerable<string> Species)>? hideaways = null)
    {
        map = file.Map.ToArray();
        Height = map.Length;
        Width = map.Length == 0 ? 0 : map.Max(r => r.Length);

        // Every way each species is met in each area, then the areas of one name taken together
        var ways = new Dictionary<(string Species, string Name), (HabitatWays Ways, SortedSet<(int, int)> Cells, int First)>();
        int order = 0;
        foreach (var area in file.Areas)
        {
            var cells = ParseCells(area.Cells);
            void Add(List<string>? species, HabitatWays way)
            {
                foreach (string s in species ?? new List<string>())
                {
                    var key = (s, area.Name);
                    if (!ways.TryGetValue(key, out var entry)) entry = (HabitatWays.None, new SortedSet<(int, int)>(), order++);
                    foreach (var c in cells) entry.Cells.Add(c);
                    ways[key] = (entry.Ways | way, entry.Cells, entry.First);
                }
            }
            Add(area.Morning, HabitatWays.Morning);
            Add(area.Day, HabitatWays.Day);
            Add(area.Night, HabitatWays.Night);
            Add(area.Surf, HabitatWays.Surfing);
            Add(area.OldRod, HabitatWays.OldRod);
            Add(area.GoodRod, HabitatWays.GoodRod);
            Add(area.SuperRod, HabitatWays.SuperRod);
            Add(area.Headbutt, HabitatWays.Headbutt);
        }
        // Our own species past level 100, a way of their own in the areas their overlays name (plan 03 · D15)
        var byKey = file.Areas.GroupBy(a => a.Key, StringComparer.OrdinalIgnoreCase).ToDictionary(g => g.Key, g => g.First(), StringComparer.OrdinalIgnoreCase);
        foreach (var (key, slots) in ours ?? Enumerable.Empty<(string, OverlayOurs)>())
        {
            if (!byKey.TryGetValue(key, out var area)) continue;
            var cells = ParseCells(area.Cells);
            void AddOurs(List<OursSlot>? list, HabitatWays way)
            {
                foreach (var slot in list ?? new List<OursSlot>())
                {
                    var at = (slot.Species, area.Name);
                    if (!ways.TryGetValue(at, out var entry)) entry = (HabitatWays.None, new SortedSet<(int, int)>(), order++);
                    foreach (var c in cells) entry.Cells.Add(c);
                    ways[at] = (entry.Ways | way | HabitatWays.Ours, entry.Cells, entry.First);
                }
            }
            AddOurs(slots.Land, HabitatWays.Grass);
            AddOurs(slots.Surf, HabitatWays.Surfing);
            AddOurs(slots.SuperRod, HabitatWays.SuperRod);
        }
        foreach (var ((species, name), (w, cells, _)) in ways.OrderBy(p => p.Value.First))
        {
            if (!bySpecies.TryGetValue(species, out var list)) bySpecies[species] = list = new List<Habitat>();
            list.Add(new Habitat(name, cells.ToList(), w));
            // ...and the other way round, by cell (plan 10 · F11), in the same order
            foreach (var cell in cells)
            {
                if (!byCell.TryGetValue(cell, out var here)) byCell[cell] = here = new List<HabitatHere>();
                here.Add(new HabitatHere(species, name, w));
            }
        }

        // The hideaways under the Underground, after the overworld's places (plan 38 · EX6); never on a cell's HERE list,
        // since nothing of them is on the surface over them. A way down under a cell the map draws nothing on (Mire Pool's) is shown at the
        // nearest cell the map draws, or the page would point at nothing.
        foreach (var (name, cells, pool) in hideaways ?? Enumerable.Empty<(string, IReadOnlyList<(int X, int Y)>, IEnumerable<string>)>())
        {
            var shown = cells.Select(NearestDrawn).Distinct().ToList();
            foreach (string s in pool)
            {
                if (!bySpecies.TryGetValue(s, out var list)) bySpecies[s] = list = new List<Habitat>();
                list.Add(new Habitat(name, shown, HabitatWays.Hideaway));
            }
        }

        // The Pokémon met in a way of their own, after the tables' places
        foreach (var area in special?.Areas ?? new List<HabitatArea>())
            foreach (string s in area.Special ?? new List<string>())
            {
                if (!bySpecies.TryGetValue(s, out var list)) bySpecies[s] = list = new List<Habitat>();
                list.Add(new Habitat(area.Name, ParseCells(area.Cells), HabitatWays.Special) { How = area.How });
            }
    }

    /// <summary>The places a species lives, in the order the region's areas come (empty if none).</summary>
    public IReadOnlyList<Habitat> Of(string species) => bySpecies.TryGetValue(species, out var list) ? list : Array.Empty<Habitat>();

    /// <summary>A habitat's cells are the region map's chunks, so a tile of the overworld is in the cell of its chunk.</summary>
    public const int CellTiles = 32;

    /// <summary>
    /// What lives in a cell of the map (plan 10 · F11, the DexNav's HERE list): every species the tables of the areas
    /// on it give, with the ways each is met there, in the order the region's areas come; the other way round from
    /// <see cref="Of(string)"/>. Those met in a way of their own (<see cref="HabitatWays.Special"/>) are left out.
    /// </summary>
    public IReadOnlyList<HabitatHere> At(int cellX, int cellY) =>
        byCell.TryGetValue((cellX, cellY), out var list) ? list : Array.Empty<HabitatHere>();

    /// <summary>What lives at a tile of the overworld: <see cref="At(int, int)"/> of its cell.</summary>
    public IReadOnlyList<HabitatHere> AtTile(int x, int y) =>
        x < 0 || y < 0 ? Array.Empty<HabitatHere>() : At(x / CellTiles, y / CellTiles);

    private readonly Dictionary<(int, int), List<HabitatHere>> byCell = new();

    /// <summary>
    /// The places a species lives in a randomised run (plan 13 · V6), where the species of the tables stand for others: the
    /// places of every species that goes to it (<c>Randomizer.Sources</c>), the areas of one name taken together, in the
    /// order the region's areas come.
    /// </summary>
    public IReadOnlyList<Habitat> Of(IEnumerable<string> standingFor)
    {
        var merged = new Dictionary<string, (HabitatWays Ways, SortedSet<(int, int)> Cells, string? How, int First)>(StringComparer.Ordinal);
        int order = 0;
        foreach (string source in standingFor)
            foreach (var h in Of(source))
            {
                if (!merged.TryGetValue(h.Name, out var m)) m = (HabitatWays.None, new SortedSet<(int, int)>(), h.How, order++);
                foreach (var c in h.Cells) m.Cells.Add(c);
                merged[h.Name] = (m.Ways | h.Ways, m.Cells, m.How, m.First);
            }
        return merged.OrderBy(p => p.Value.First).Select(p => new Habitat(p.Key, p.Value.Cells.ToList(), p.Value.Ways) { How = p.Value.How }).ToList();
    }

    /// <summary>
    /// What a chunk of the overworld looks like on the map: <c>~</c> water, <c>.</c> land, <c>T</c> a town or a city,
    /// a space where there is nothing.
    /// </summary>
    public char LookAt(int x, int y) => y >= 0 && y < Height && x >= 0 && x < map[y].Length ? map[y][x] : ' ';

    /// <summary>The cell itself if the map draws something there, else the nearest that it does (by rings, west to east and north to south in each).</summary>
    private (int X, int Y) NearestDrawn((int X, int Y) cell)
    {
        if (LookAt(cell.X, cell.Y) != ' ') return cell;
        for (int r = 1; r < Math.Max(Width, Height); r++)
            for (int dy = -r; dy <= r; dy++)
                for (int dx = -r; dx <= r; dx++)
                    if (Math.Max(Math.Abs(dx), Math.Abs(dy)) == r && LookAt(cell.X + dx, cell.Y + dy) != ' ')
                        return (cell.X + dx, cell.Y + dy);
        return cell;
    }

    /// <summary>The way of meeting Pokémon in the grass at a time of day: Platinum's evening counts as day, its late night as night.</summary>
    public static HabitatWays GrassAt(TimeOfDay time) => time switch
    {
        TimeOfDay.Morning => HabitatWays.Morning,
        TimeOfDay.Day or TimeOfDay.Twilight => HabitatWays.Day,
        _ => HabitatWays.Night
    };

    private static List<(int, int)> ParseCells(string text)
    {
        var cells = new List<(int, int)>();
        foreach (string pair in text.Split(' ', StringSplitOptions.RemoveEmptyEntries))
        {
            var parts = pair.Split(',');
            if (parts.Length != 2) throw new InvalidDataException($"Habitat cell '{pair}' is not 'x,y'.");
            cells.Add((int.Parse(parts[0], CultureInfo.InvariantCulture), int.Parse(parts[1], CultureInfo.InvariantCulture)));
        }
        return cells;
    }

    private static readonly Dictionary<string, Habitats?> loaded = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>A region's habitats (by its folder under <c>Data/world</c>), read once; an open region's made from its places (<see cref="OpenHabitats"/>); null if neither is there.</summary>
    public static Habitats? For(string region)
    {
        lock (loaded)
        {
            if (loaded.TryGetValue(region, out var habitats)) return habitats;
            string folder = region.ToLowerInvariant();
            string path = Path.Combine(World.Folder, folder, WorldHabitatsFile.FileName);
            string special = Path.Combine(World.Folder, folder, SpecialFileName);
            if (DataArchive.Exists(GameDataFiles.PathOf(path)))
                habitats = new Habitats(GameDataFiles.Load<WorldHabitatsFile>(path),
                    DataArchive.Exists(GameDataFiles.PathOf(special)) ? GameDataFiles.Load<WorldHabitatsFile>(special) : null,
                    OursOf(Path.Combine(World.Folder, folder)),
                    folder == "sinnoh" ? HideawaysOf() : null);
            // An open region has no importer to write the file: its places' wild zones make it (plan 46 · CP24's follow-up)
            else habitats = OpenHabitats.For(folder);
            return loaded[region] = habitats;
        }
    }

    /// <summary>Sinnoh's hideaways for the area page (plan 38 · EX6): the cell over each way down, every species its pool holds with the National Pokédex.</summary>
    private static List<(string, IReadOnlyList<(int X, int Y)>, IEnumerable<string>)> HideawaysOf() =>
        Models.Underground.Hideaways.All.Select(h => (h.Name, (IReadOnlyList<(int X, int Y)>)new[] { Models.Underground.Hideaways.CellOver(h.DownX, h.DownZ) },
            (IEnumerable<string>)Models.Underground.Hideaways.Pool(h, national: true))).ToList();

    /// <summary>The slots of ours a region's overlays give (plan 03 · D15), by area key, in the order of the keys.</summary>
    private static List<(string Key, OverlayOurs Ours)> OursOf(string regionFolder)
    {
        var found = new List<(string, OverlayOurs)>();
        string overlays = GameDataFiles.PathOf(Path.Combine(regionFolder, "overlays"));
        if (!Directory.Exists(overlays)) return found;
        foreach (string file in Directory.GetFiles(overlays, "*.json").OrderBy(f => f, StringComparer.Ordinal))
        {
            // Most overlays hold none: only those that name the key are read whole
            if (!DataArchive.ReadText(file).Contains("\"ours\"", StringComparison.Ordinal)) continue;
            var overlay = GameDataFiles.Load<WorldOverlayFile>(Path.Combine(regionFolder, "overlays", Path.GetFileName(file)), strict: true);
            if (overlay.Ours != null) found.Add((Path.GetFileNameWithoutExtension(file), overlay.Ours));
        }
        return found;
    }

    /// <summary>A region's habitats, read from its folder; null for a region with none (plan 18 · W3).</summary>
    public static Habitats? Of(Region region) => For(region.Folder);

    /// <summary>Sinnoh's habitats.</summary>
    public static Habitats? Sinnoh => For("sinnoh");
}
