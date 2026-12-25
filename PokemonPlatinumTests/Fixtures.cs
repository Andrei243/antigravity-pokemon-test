using System.Text.Json;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// The first towns and routes as they were hand-made before Sinnoh was imported (plan 01 · M2), and Jubilife
/// City as it was until its area was opened (plan 01 · M5), and the stand-in Pallet Town and its house until Kanto
/// was imported (plan 19 · K1), kept in
/// <c>Fixtures/maps</c> for the tests of the map-file format and of the field's art kits: small maps whose every
/// tile those tests know (a town with fenced gardens, a lake with boulders in it). The game no longer loads them.
/// </summary>
internal static class Fixtures
{
    public static readonly string[] Names = { "TwinleafTown", "Route201", "LakeVerity", "SandgemTown", "Route202", "JubilifeCity", "PalletTown", "PalletPlayerHouse" };

    /// <summary>A fresh copy of one of the old maps.</summary>
    public static Map Map(string name)
    {
        string path = Path.Combine(AppContext.BaseDirectory, "Fixtures", "maps", name + ".json");
        return JsonSerializer.Deserialize<MapFile>(File.ReadAllText(path), GameDataFiles.Json)!.ToMap();
    }

    /// <summary>
    /// A song of Sinnoh's as it was in the DS sound before Sinnoh's were remade for the orchestra (2026-12-24), under
    /// the id it had: <c>sinnoh/twinleaf</c> and <c>sinnoh/route201</c>, kept in <c>Fixtures/songs</c>. The hashes of the
    /// DS sound and of the mixer were measured on them, so the engine goes on being held to the sample by them.
    /// </summary>
    public static Song DsSong(string id)
    {
        string path = Path.Combine(AppContext.BaseDirectory, "Fixtures", "songs", id[(id.LastIndexOf('/') + 1)..] + ".mml");
        return Mml.Parse(id, File.ReadAllText(path));
    }

    /// <summary>A map by name: one of the old maps if it names one, the game's own otherwise.</summary>
    public static Map Any(string name) => Names.Contains(name) ? Map(name) : MapDatabase.Get(name);
}
