using System;
using System.IO;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumTests;

/// <summary>
/// The Pokédex's area page for an open region (plan 46 · CP24's follow-up): its habitats are made from its places'
/// wild zones (<see cref="OpenHabitats"/>), every species a zone gives lives somewhere on the region's own Town Map,
/// and no habitat points at a place or a cell the map hasn't got.
/// </summary>
public sealed class OpenHabitatTests
{
    private static OpenPlaceFile[] PlacesOf(string region, out string[] keys)
    {
        string folder = GameDataFiles.PathOf(Path.Combine("world3d", region, OpenPlaceFiles.Folder));
        var files = Directory.GetFiles(folder, "*.json").OrderBy(f => f, StringComparer.Ordinal).ToArray();
        keys = files.Select(Path.GetFileNameWithoutExtension).ToArray()!;
        return files.Select(f => System.Text.Json.JsonSerializer.Deserialize<OpenPlaceFile>(File.ReadAllText(f), GameDataFiles.Json)!).ToArray();
    }

    [Theory]
    [InlineData("carpathia")]
    [InlineData("paldea")]
    public void EverySpeciesAZoneGivesLivesOnTheRegionsOwnMap(string region)
    {
        var habitats = Habitats.For(region);
        Assert.NotNull(habitats);
        // the path the area page takes: the region's folder
        var of = RegionDatabase.All.Single(r => string.Equals(r.Folder, region, StringComparison.OrdinalIgnoreCase));
        Assert.Same(habitats, Habitats.Of(of));
        Assert.NotNull(RegionMap.Of(of.Folder));
        var map = RegionMap.Of(region)!;
        var places = PlacesOf(region, out var keys);
        int checkedSpecies = 0;
        for (int i = 0; i < places.Length; i++)
            foreach (var zone in places[i].Zones)
            {
                // A zone's area is a place of the Town Map, or nothing of it would light
                Assert.True(map.Blocks.Any(b => string.Equals(b.Area.Key, keys[i], StringComparison.OrdinalIgnoreCase)), $"{keys[i]} has a wild zone and no block of the Town Map");
                foreach (var slot in zone.Slots.Concat(zone.Rustle ?? new()))
                {
                    Assert.True(habitats!.Of(slot.Species).Count > 0, $"{slot.Species} of {keys[i]}'s {zone.Name} has no habitat");
                    checkedSpecies++;
                }
            }
        Assert.True(checkedSpecies > 0);
    }

    [Theory]
    [InlineData("carpathia")]
    [InlineData("paldea")]
    public void NoHabitatPointsAtAPlaceOrACellTheMapHasNot(string region)
    {
        var habitats = Habitats.For(region)!;
        var map = RegionMap.Of(region)!;
        foreach (var species in PokemonDatabase.Everyone())
            foreach (var habitat in habitats.Of(species.Name))
            {
                Assert.NotEmpty(habitat.Cells);
                foreach (var (x, y) in habitat.Cells)
                    Assert.True(map.InView(x, y), $"{species.Name} in {habitat.Name}: {x},{y} is outside the Town Map's view");
            }
    }

    [Fact]
    public void AZonesRowMetAtOneHourIsMetThenAlone()
    {
        var habitats = Habitats.For("carpathia")!;
        var places = PlacesOf("carpathia", out var keys);
        var areas = System.Text.Json.JsonSerializer.Deserialize<OpenRegionIndexFile>(
            File.ReadAllText(GameDataFiles.PathOf(Path.Combine("world3d", "carpathia", "world.json"))), GameDataFiles.Json)!.Areas;
        // A row met only at one hour, in a place nothing else gives the species, is met at that hour alone there
        var slots = places.SelectMany((p, i) => p.Zones.SelectMany(z => z.Slots.Select(s => (Key: keys[i], Slot: s)))).ToList();
        var night = slots.FirstOrDefault(s => s.Slot.Time == OpenSlotTime.Night
            && slots.Count(o => o.Slot.Species == s.Slot.Species && o.Key == s.Key) == 1
            && PokemonDatabase.Get(s.Slot.Species)?.IsPastHundred != true);
        Assert.NotNull(night.Key);
        string name = areas.Single(a => a.Key == night.Key).Name ?? night.Key;
        var habitat = habitats.Of(night.Slot.Species).Single(h => h.Name == name);
        Assert.Equal(HabitatWays.Night, habitat.Ways);
    }
    [Fact]
    public void CarpathiasScenesLegendariesShowWhereTheirScenesAre()
    {
        var habitats = Habitats.For("carpathia")!;
        foreach (string species in new[] { "Ursifira", "Miezila", "Mumapadura", "Stindrac", "Maiastra", "Nazdravan", "Ielele", "Murgila", "Furtunaur" })
        {
            Assert.NotNull(PokemonDatabase.Get(species));
            var place = Assert.Single(habitats.Of(species), h => h.Ways == HabitatWays.Special);
            Assert.NotEmpty(place.Cells);
            Assert.False(string.IsNullOrWhiteSpace(place.How));
        }
    }
}
