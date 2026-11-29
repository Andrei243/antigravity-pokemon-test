using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// Hisui's map (plan 23 · Z18, second part; <c>Data/world/hisui/townmap.json</c>): the village and the beach, the Obsidian
/// Fieldlands north of them and the Crimson Mirelands east of both, each a matrix of its own laid on one grid by the file's
/// <c>islands</c>, the village's own overworld laid at 0,3 rather than 0,0; the Pokédex's area page on the same grid.
/// </summary>
public class HisuiTownMapTests
{
    private static readonly Lazy<World> LoadedWorld = new(() => World.LoadAll().Single(w => w.Index.Region == "Hisui"));
    private static readonly Lazy<Dictionary<string, Map>> BuiltMaps = new(() => LoadedWorld.Value.BuildMaps().ToDictionary(m => m.Name));
    private static RegionMap Town => RegionMap.Of(RegionDatabase.Hisui)!;

    private static bool AreaInChunk(Map map, int lx, int ly, string key)
    {
        for (int y = 0; y < Map.ChunkTiles; y += 2)
            for (int x = 0; x < Map.ChunkTiles; x += 2)
                if (map.AreaAt(lx * Map.ChunkTiles + x, ly * Map.ChunkTiles + y)?.Key == key) return true;
        return false;
    }

    private static (Map Map, int X, int Y)? Under(int cx, int cy)
    {
        foreach (var (name, (ox, oy)) in Town.Overworlds)
        {
            var map = BuiltMaps.Value[name];
            if (cx >= ox && cy >= oy && cx < ox + map.ChunkColumns && cy < oy + map.ChunkRows) return (map, cx - ox, cy - oy);
        }
        return null;
    }

    [Fact]
    public void TheVillageTheFieldlandsAndTheMirelandsLieOnOneGridWithoutOverlapping()
    {
        var map = Town;
        Assert.Equal("JubilifeVillage", map.Map);
        Assert.Equal((0, 3), map.Overworlds["JubilifeVillage"]);
        Assert.Equal((0, 0), map.Overworlds["ObsidianFieldlands"]);
        Assert.Equal((3, 1), map.Overworlds["CrimsonMirelands"]);
        Assert.Equal((6, 1), map.Overworlds["CobaltCoastlands"]);
        Assert.Equal((9, 3), map.Overworlds["CoronetHighlands"]);
        Assert.Equal((9, 0), map.Overworlds["AlabasterIcelands"]);
        var taken = new HashSet<(int, int)>();
        foreach (var (name, (ox, oy)) in map.Overworlds)
        {
            var world = BuiltMaps.Value[name];
            Assert.True(ox + world.ChunkColumns <= map.Columns && oy + world.ChunkRows <= map.Rows, $"{name} reaches past the grid");
            for (int y = 0; y < world.ChunkRows; y++)
                for (int x = 0; x < world.ChunkColumns; x++)
                    Assert.True(taken.Add((ox + x, oy + y)), $"{name} overlaps another at {ox + x},{oy + y}");
        }
        // Every block lies on its place, named as the place is, and every open area has a block
        foreach (var block in map.Blocks)
        {
            var at = Under(block.X, block.Y);
            Assert.NotNull(at);
            Assert.True(AreaInChunk(at!.Value.Map, at.Value.X, at.Value.Y, block.Area.Key), $"{block.Name} at {block.X},{block.Y} is not on {block.Area.Key}");
            Assert.Equal(at.Value.Map.Areas.First(a => a.Key == block.Area.Key).DisplayName, block.Name);
        }
        foreach (var (name, _) in map.Overworlds)
            foreach (var area in BuiltMaps.Value[name].Areas.Where(a => a.Open))
                Assert.Contains(map.Blocks, b => b.Area.Key == area.Key);
        // The camps are shown on their own cells; Hisui has no Fly
        Assert.Equal("Fieldlands Camp", map.BlockAt(map.CellOn("ObsidianFieldlands", 47, 88).X, map.CellOn("ObsidianFieldlands", 47, 88).Y)!.Name);
        Assert.Equal("Mirelands Camp", map.BlockAt(map.CellOn("CrimsonMirelands", 47, 88).X, map.CellOn("CrimsonMirelands", 47, 88).Y)!.Name);
        Assert.Equal("Coastlands Camp", map.BlockAt(map.CellOn("CobaltCoastlands", 47, 88).X, map.CellOn("CobaltCoastlands", 47, 88).Y)!.Name);
        Assert.Equal((1, 3), map.CellOn("JubilifeVillage", 47, 11));
        Assert.Empty(map.FlySpots);
    }

    [Fact]
    public void ThePictureShowsAllThreeAndTheAreaPageLightsTheirPlaces()
    {
        var worlds = Town.Overworlds.Select(o => (BuiltMaps.Value[o.Key], o.Value.X, o.Value.Y)).ToList();
        var habitats = Habitats.Of(RegionDatabase.Get(RegionDatabase.Hisui)!)!;
        var picture = RegionMapArt.Paint(worlds, Town, (x, y) => habitats.LookAt(x, y) != ' ', new HashSet<string>());
        Assert.Equal((Town.View.Width * RegionMapArt.CellTexels, Town.View.Height * RegionMapArt.CellTexels), (picture.Width, picture.Height));

        Assert.True(habitats.Width <= Town.Columns && habitats.Height <= Town.Rows, $"{habitats.Width} by {habitats.Height}");
        // The Fieldlands' Bidoof and the Mirelands' Croagunk are lit on their own places' blocks
        foreach (var (species, name, area, camp, arena) in new[] { ("Bidoof", "Obsidian Fieldlands", "obsidian_fieldlands", "obsidian_base_camp", "obsidian_grandtree"), ("Croagunk", "Crimson Mirelands", "crimson_mirelands", "crimson_base_camp", "crimson_brava"), ("Chatot", "Cobalt Coastlands", "cobalt_coastlands", "cobalt_base_camp", "cobalt_firespit"), ("Gible", "Coronet Highlands", "coronet_highlands", "coronet_base_camp", "coronet_plaza"), ("Snorunt", "Alabaster Icelands", "alabaster_icelands", "alabaster_base_camp", "alabaster_icepeak") })
        {
            var place = Assert.Single(habitats.Of(species), h => h.Name == name);
            Assert.Equal(9, place.Cells.Count);
            Assert.All(place.Cells, c => Assert.Contains(Town.BlockAt(c.X, c.Y)?.Area.Key, new[] { area, camp, arena, "coronet_temple" }));
        }
    }
}
