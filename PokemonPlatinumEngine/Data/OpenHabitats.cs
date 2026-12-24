using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Data;

/// <summary>
/// Where each species lives in an open region (plan 46 · CP24's follow-up), for the Pokédex's area page: an open region
/// (one described under <c>Data/world3d/&lt;region&gt;</c>, plan 32 · OW5) has no importer to write a habitats file, so
/// the file is made from its places as the game reads them, and can never go stale. Each wild zone of a place is a
/// habitat of the place's area, its rows by the hour they are met at (<c>Any</c> all day, <c>Morning</c>, <c>Day</c>,
/// <c>Night</c>), its rustling grass all day, a species of ours past level 100 its own way (as a grid region's
/// overlays' <c>ours</c> are); and its cells are the Town Map's blocks of that area (<c>townmap.json</c>), as a grid
/// region's are the chunks of the area. A hand-written <c>special.json</c> beside the Town Map (the Pokémon met in a
/// scene of their own) gives a place by its key, and is given the area's cells where it gives none. GPU-free.
/// </summary>
public static class OpenHabitats
{
    /// <summary>The habitats of the open region of <paramref name="folder"/> (its folder under <c>Data/world</c> and <c>Data/world3d</c>); null where it has no places or no Town Map.</summary>
    public static Habitats? For(string folder)
    {
        string places = GameDataFiles.PathOf(Path.Combine("world3d", folder, OpenPlaceFiles.Folder));
        if (!Directory.Exists(places) || RegionMap.Of(folder) is not { } map) return null;
        var (file, ours) = FileOf(folder, map);
        string special = Path.Combine(World.Folder, folder, Habitats.SpecialFileName);
        WorldHabitatsFile? specials = DataArchive.Exists(GameDataFiles.PathOf(special)) ? GameDataFiles.Load<WorldHabitatsFile>(special) : null;
        if (specials != null)
            foreach (var area in specials.Areas.Where(a => string.IsNullOrWhiteSpace(a.Cells)))
                area.Cells = CellsOf(map, area.Key);
        return new Habitats(file, specials, ours);
    }

    /// <summary>
    /// The habitats file an open region's places make (with the slots of ours, by area key, as the overlays' are handed
    /// over): every zone a habitat of its place's area in the places' order of the region's areas, then of the zones.
    /// </summary>
    public static (WorldHabitatsFile File, List<(string Key, OverlayOurs Ours)> Ours) FileOf(string folder, RegionMap map)
    {
        var file = new WorldHabitatsFile { Map = Picture(map) };
        var ours = new List<(string, OverlayOurs)>();
        // Every folder the region's land is in: its own, then those of a further bake (plan 33 · GL8: the Isle of Armor)
        var region = RegionDatabase.All.FirstOrDefault(r => string.Equals(r.Folder, folder, StringComparison.OrdinalIgnoreCase));
        var roots = region != null && OpenRegions.FoldersOf(region) is { Count: > 0 } all ? all
            : new[] { GameDataFiles.PathOf(Path.Combine("world3d", folder)) };
        foreach (var (placesFolder, area) in roots.SelectMany(AreasOf))
        {
            string path = Path.Combine(placesFolder, area.Key + ".json");
            if (!File.Exists(path)) continue;
            var place = JsonSerializer.Deserialize<OpenPlaceFile>(File.ReadAllText(path), GameDataFiles.Json);
            if (place == null || place.Zones.Count == 0) continue;
            string cells = CellsOf(map, area.Key);
            // Land the Town Map doesn't draw yet (a further bake, as Kitakami's is) has nothing to light, so no habitat
            if (cells.Length == 0) continue;
            var own = new OverlayOurs { Land = new List<OursSlot>() };
            foreach (var zone in place.Zones)
            {
                var habitat = new HabitatArea { Key = area.Key, Name = area.Name ?? area.Key, Cells = cells };
                foreach (var slot in zone.Slots.Concat(zone.Rustle ?? new List<OpenSlotFile>()))
                {
                    var time = zone.Rustle?.Contains(slot) == true ? OpenSlotTime.Any : slot.Time;
                    if (PokemonDatabase.Get(slot.Species)?.IsPastHundred == true)
                    {
                        (zone.Water ? own.Surf ??= new() : own.Land).Add(new OursSlot(slot.Species, slot.MinLevel, slot.MaxLevel));
                        continue;
                    }
                    // A zone of the water is met swimming, at whatever hour (the area page's Surfing has none)
                    if (zone.Water)
                    {
                        Add(habitat.Surf ??= new(), slot.Species);
                        continue;
                    }
                    if (time is OpenSlotTime.Any or OpenSlotTime.Morning) Add(habitat.Morning ??= new(), slot.Species);
                    if (time is OpenSlotTime.Any or OpenSlotTime.Day) Add(habitat.Day ??= new(), slot.Species);
                    if (time is OpenSlotTime.Any or OpenSlotTime.Night) Add(habitat.Night ??= new(), slot.Species);
                }
                // What each rod hooks in a zone of the water (rulings, "Fishing in the open maps")
                foreach (var rod in Enum.GetValues<Overworld.FishingRod>())
                    foreach (var slot in OpenFishing.Bites(rod, zone.Fishing ?? new List<OpenSlotFile>(), s => s.Weight))
                    {
                        if (PokemonDatabase.Get(slot.Species)?.IsPastHundred == true) continue;
                        Add(rod switch
                        {
                            Overworld.FishingRod.Old => habitat.OldRod ??= new(),
                            Overworld.FishingRod.Good => habitat.GoodRod ??= new(),
                            _ => habitat.SuperRod ??= new()
                        }, slot.Species);
                    }
                file.Areas.Add(habitat);
            }
            if (own.Land.Count > 0 || own.Surf is { Count: > 0 }) ours.Add((area.Key, own));
        }
        return (file, ours);
    }

    // The areas of one folder of open land, each with the folder its places are in
    private static IEnumerable<(string Places, OpenRegionAreaFile Area)> AreasOf(string root)
    {
        var index = JsonSerializer.Deserialize<OpenRegionIndexFile>(File.ReadAllText(Path.Combine(root, "world.json")), GameDataFiles.Json)
            ?? throw new InvalidDataException($"{root}: world.json is empty");
        string places = Path.Combine(root, OpenPlaceFiles.Folder);
        return index.Areas.Select(a => (places, a));
    }

    private static void Add(List<string> list, string species)
    {
        if (!list.Contains(species, StringComparer.OrdinalIgnoreCase)) list.Add(species);
    }

    /// <summary>The Town Map's cells of an area, as a habitat's <c>"x,y x,y"</c>: the blocks that name it.</summary>
    public static string CellsOf(RegionMap map, string area) =>
        string.Join(' ', map.Blocks.Where(b => string.Equals(b.Area.Key, area, StringComparison.OrdinalIgnoreCase))
            .Select(b => (b.X, b.Y)).Distinct().OrderBy(c => c.Y).ThenBy(c => c.X).Select(c => $"{c.X},{c.Y}"));

    /// <summary>
    /// The coarse picture the habitats keep (what the area page shows where there is no painted picture, and where a
    /// place with no drawn cell is moved to): a town's blocks <c>T</c>, every other block <c>.</c>, nothing elsewhere.
    /// </summary>
    private static List<string> Picture(RegionMap map)
    {
        var rows = Enumerable.Range(0, map.Rows).Select(_ => new char[map.Columns]).ToArray();
        foreach (var row in rows) Array.Fill(row, ' ');
        foreach (var b in map.Blocks)
            if (b.Y >= 0 && b.Y < map.Rows && b.X >= 0 && b.X < map.Columns && rows[b.Y][b.X] != 'T')
                rows[b.Y][b.X] = b.Kind == RegionBlockKind.Town ? 'T' : '.';
        return rows.Select(r => new string(r).TrimEnd()).ToList();
    }
}
