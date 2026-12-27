using System.Collections.Generic;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

public enum BuildingKind
{
    House,
    PokemonCenter,
    PokeMart,
    Lab,

    // Named by the map (see Map.BuildingKinds): a door's destination doesn't say what these are
    School,
    Office,
    TvStation,
    Terminal,
    Apartments,

    // Named by the model of the imported world (Data/WorldModels): what stands in Sinnoh's towns besides houses
    Gym,
    /// <summary>The house a road passes through between a route and a city.</summary>
    Gate,
    Museum,
    Library,
    /// <summary>A business with its name over the door: a flower shop, a café, a market, a department store.</summary>
    Shop,
    Hotel,
    /// <summary>A large public hall: the Contest Hall, Pal Park, the Battle Frontier's facilities.</summary>
    Hall,
    /// <summary>Hearthome's Foreign Building: tall, steep-roofed, with a rose window.</summary>
    Chapel,
    /// <summary>Snowpoint's temple: old stone in two tiers.</summary>
    Temple,
    /// <summary>A small wooden shrine under a heavy roof (Celestic).</summary>
    Shrine,
    /// <summary>A tall stone tower (the Lost Tower, the Battle Tower).</summary>
    Tower,
    Lighthouse,
    /// <summary>Works under sheet metal: the mine, the Windworks, the Ironworks.</summary>
    Factory,
    Warehouse,
    Mansion,
    /// <summary>Team Galactic's buildings: grey panels, slit windows, spikes on the roof.</summary>
    Galactic,
    League,
    /// <summary>Alola's Battle Tree on Poni Gauntlet: a hall grown into a great tree, its crown over the roof.</summary>
    BattleTree,
    /// <summary>Alola's geothermal power plant on Blush Mountain: panels, pipes, stacks and a cooling tower.</summary>
    PowerPlant,
    /// <summary>An observatory (Carpathia's Plaiul Soarelui): a low ground storey under a drum and a white dome with its telescope's slit.</summary>
    Observatory
}

/// <summary>A building found on an outdoor map: the rectangle of roof/wall tiles and what sits on its front row.</summary>
public sealed class BuildingInfo
{
    public int X0 { get; init; }
    public int Y0 { get; init; }
    public int X1 { get; init; }
    public int Y1 { get; init; }
    public BuildingKind Kind { get; init; }
    public TileType RoofTile { get; init; }

    /// <summary>
    /// A house found at its door in a GBA world (plan 19 · K2): no roof tile of a hand-made map gives its colour, so
    /// its roof is its town's own, as a building of Sinnoh's world takes its model's town's.
    /// </summary>
    public bool TownsRoof { get; init; }

    /// <summary>The original's short name for the model this building stands in for; empty on a hand-made map.</summary>
    public string Model { get; init; } = "";

    /// <summary>How it is built, for a building of the world, whose model says which town's it is; null follows the map.</summary>
    public Architecture? Town { get; init; }

    /// <summary>How many storeys it has; 0 leaves that to its style.</summary>
    public int Storeys { get; init; }

    /// <summary>The name over its door, where the model is a business; null for the kind's own sign.</summary>
    public string? Sign { get; init; }

    /// <summary>
    /// How many tiles deep a tall building of a GBA world stands behind its front (<see cref="MapStructures.LandmarkOf"/>), so that
    /// with its storeys it covers no more of the ground behind it than a house does; 0 for its whole footprint.
    /// </summary>
    public int Shallow { get; init; }

    /// <summary>For a gym: its leader's type, which colours it.</summary>
    public PokemonType? Theme { get; init; }

    /// <summary>A wing of a larger structure beside its main block: drawn plain, without an entrance.</summary>
    public bool Annex { get; init; }

    /// <summary>A low platform of stone before a hall whose doors are reached along a passage (plan 01 · M10, part b): no walls, no roof.</summary>
    public bool Forecourt { get; init; }

    /// <summary>How tall the original's model stands, in tiles; 0 when nothing says.</summary>
    public float Height { get; init; }

    /// <summary>
    /// How tall a tower's stages may stand together, in the art's rows; nought for the field's own bound (300, a great
    /// tower 380), which its steep camera needs. An open map's tower, seen from the ground, stands as tall as its box.
    /// </summary>
    public int TallestRows { get; init; }

    /// <summary>Doors on the front (bottom) row, with the map each one warps to (null for decorative doors).</summary>
    public List<(int X, string? Target)> Doors { get; } = new();

    /// <summary>Wall-mounted signs on the front row.</summary>
    public List<int> Plaques { get; } = new();

    /// <summary>
    /// The tiles (by their x) of an entrance built out a tile in front of the wall, on the row south of
    /// <see cref="Y1"/>: the walls of a porch. Empty when the doors are in the front wall itself.
    /// </summary>
    public List<int> Porch { get; } = new();

    /// <summary>
    /// True when the way in is open ground between the porch's sides, with the door set back in the wall behind;
    /// false when the door is in the porch's own front.
    /// </summary>
    public bool PorchIsOpen { get; set; }

    /// <summary>The rows of the doors in the side walls: a gate house on a road that runs east and west.</summary>
    public List<int> SideDoors { get; } = new();

    public int Width => X1 - X0 + 1;
    public int Depth => Y1 - Y0 + 1;
}

/// <summary>Derives larger structures (buildings) from a map's tile grid so they can be rendered as single 3D models.</summary>
public static class MapStructures
{
    public static bool IsRoof(TileType t) => t is TileType.RoofRed or TileType.RoofBlue or TileType.RoofGreen;

    /// <summary>A signpost set into a wall row is a name plate on the building rather than a free-standing sign.</summary>
    public static bool IsWallSign(Map map, int x, int y)
    {
        // On a map of the world a building is exactly its model's footprint, and a sign beside it stands on its own
        if (map.PlacedBuildings != null) return false;
        if (!map.InBounds(x, y) || map.GetGroundTile(x, y) != TileType.Signpost) return false;
        return IsWallOrDoor(map, x - 1, y) || IsWallOrDoor(map, x + 1, y);
    }

    public static bool IsBuildingTile(Map map, int x, int y)
    {
        if (map.IsIndoors || !map.InBounds(x, y)) return false;
        var t = map.GetGroundTile(x, y);
        return IsRoof(t) || t == TileType.Wall || t == TileType.Door || IsWallSign(map, x, y);
    }

    /// <summary>
    /// The buildings of a map as it was when first asked: found once and kept, which matters for the map of the
    /// whole world. Use <see cref="FindBuildings"/> after changing a map's tiles.
    /// </summary>
    public static IReadOnlyList<BuildingInfo> BuildingsOf(Map map)
    {
        lock (map) return map.BuildingCache ??= FindBuildings(map);
    }

    public static List<BuildingInfo> FindBuildings(Map map)
    {
        var result = new List<BuildingInfo>();
        if (map.IsIndoors) return result;
        // A map of the world was given its buildings by the import's models (WorldMapBuilder)
        if (map.PlacedBuildings != null) return new List<BuildingInfo>(map.PlacedBuildings);

        var seen = new bool[map.Width, map.Height];
        for (int sy = 0; sy < map.Height; sy++)
        {
            for (int sx = 0; sx < map.Width; sx++)
            {
                if (seen[sx, sy] || !IsBuildingTile(map, sx, sy)) continue;

                // Flood fill one connected block of building tiles
                int x0 = sx, x1 = sx, y0 = sy, y1 = sy;
                TileType roof = TileType.RoofRed;
                bool roofFound = false;
                var stack = new Stack<(int X, int Y)>();
                stack.Push((sx, sy));
                seen[sx, sy] = true;
                var tiles = new List<(int X, int Y)>();

                while (stack.Count > 0)
                {
                    var (x, y) = stack.Pop();
                    tiles.Add((x, y));
                    x0 = System.Math.Min(x0, x); x1 = System.Math.Max(x1, x);
                    y0 = System.Math.Min(y0, y); y1 = System.Math.Max(y1, y);
                    if (!roofFound && IsRoof(map.GetGroundTile(x, y)))
                    {
                        roof = map.GetGroundTile(x, y);
                        roofFound = true;
                    }

                    foreach (var (nx, ny) in new[] { (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1) })
                    {
                        if (map.InBounds(nx, ny) && !seen[nx, ny] && IsBuildingTile(map, nx, ny))
                        {
                            seen[nx, ny] = true;
                            stack.Push((nx, ny));
                        }
                    }
                }

                var doors = new List<(int X, string? Target)>();
                var plaques = new List<int>();
                foreach (var (x, y) in tiles)
                {
                    if (y != y1) continue;
                    if (map.GetGroundTile(x, y) == TileType.Door) doors.Add((x, map.GetWarpAt(x, y)?.TargetMap));
                    else if (IsWallSign(map, x, y)) plaques.Add(x);
                }
                doors.Sort((a, b) => a.X.CompareTo(b.X));
                plaques.Sort();

                var kind = BuildingKind.House;
                foreach (var (_, target) in doors) kind = KindOfDoor(target) ?? kind;

                // What the map says outright wins over what the door suggests
                foreach (var (tile, named) in map.BuildingKinds)
                {
                    if (tile.X >= x0 && tile.X <= x1 && tile.Y >= y0 && tile.Y <= y1) kind = named;
                }

                var info = new BuildingInfo { X0 = x0, Y0 = y0, X1 = x1, Y1 = y1, Kind = kind, RoofTile = roof };
                info.Doors.AddRange(doors);
                info.Plaques.AddRange(plaques);
                result.Add(info);
            }
        }
        return result;
    }

    /// <summary>
    /// What a building is by the room its door leads into, or null where the name doesn't say. Each of Sinnoh's
    /// towns has its own Center and Mart (<c>JubilifePokemonCenter</c>), named after Sandgem's; a GBA game's rooms are
    /// named by their map (plan 18 · W7: <c>ViridianCity_PokemonCenter_1F</c>, <c>ViridianCity_Mart</c>,
    /// <c>PewterCity_Gym</c>, <c>PalletTown_ProfessorOaksLab</c>).
    /// </summary>
    public static BuildingKind? KindOfDoor(string? target) => target switch
    {
        null => null,
        string t when t.EndsWith("PokemonCenter") || t.Contains("_PokemonCenter_") => BuildingKind.PokemonCenter,
        string t when t.EndsWith("PokeMart") || t.EndsWith("_Mart") => BuildingKind.PokeMart,
        "RowanLab" => BuildingKind.Lab,
        string t when t.Contains('_') && t.EndsWith("Lab") => BuildingKind.Lab,
        string t when t.Contains('_') && (t.EndsWith("_Gym") || t.Contains("_Gym_")) => BuildingKind.Gym,
        // Plan 19 · K5: Lavender Town's Pokémon Tower, FireRed's seven floors
        string t when t.StartsWith("PokemonTower_") => BuildingKind.Tower,
        // Plan 21 · H9: Hoenn's Pokémon League at the top of Ever Grande City, its hall the Center's counter and the Mart's
        "EverGrandeCity_PokemonLeague_1F" => BuildingKind.League,
        // Plan 21 · H12, part p: the Trainer Hill on Route 111 (a tall tower of floors), and the Battle Frontier island's
        // Ranking Hall and Exchange Service Corner
        "TrainerHillLobby" => BuildingKind.Tower,
        // Plan 23 · Z3: Shalour City's Tower of Mastery, a tall hall of stone on the shore
        "ShalourCity_TowerOfMastery" => BuildingKind.Tower,
        "BattleFrontier_RankingHall" => BuildingKind.Hall,
        // Plan 23, Kalos's last places: Kiloude City's Battle Maison and station, the Poké Ball Factory in Laverre City, the
        // Battle Château on Route 7, and Lumiose City's shops behind its last doors
        "KiloudeCity_BattleMaison" => BuildingKind.Hall,
        "KiloudeCity_Station" => BuildingKind.Terminal,
        "LaverreCity_PokeBallFactory" => BuildingKind.Factory,
        "KalosRoute7_BattleChateau" => BuildingKind.Mansion,
        "LumioseCity_BallBoutique" or "LumioseCity_Herboriste" => BuildingKind.Shop,
        // Plan 23, Kalos finished: Parfum Palace at the head of Route 6, and the Friend Safari's gate in Kiloude City
        "KalosRoute6_ParfumPalace" => BuildingKind.Mansion,
        "KiloudeCity_FriendSafari" => BuildingKind.Gate,
        "BattleFrontier_ExchangeServiceCorner" => BuildingKind.Shop,
        // Plan 23, Alola's last places: the Battle Tree at Poni Gauntlet's head and the power plant on Blush Mountain
        "PoniGauntlet_BattleTree" => BuildingKind.BattleTree,
        "BlushMountain_PowerPlant" => BuildingKind.PowerPlant,
        // Plan 41 · EG1: the hub's harbour hall, its plaza (EG3), hall of Champions (EG2) and arena (EG4), and Looker's office (EG7)
        "Hub_HarbourHall" => BuildingKind.Terminal,
        "Hub_Plaza" => BuildingKind.Shop,
        "Hub_HallOfChampions" => BuildingKind.Hall,
        "Hub_Arena" => BuildingKind.Hall,
        "Hub_Office" => BuildingKind.Office,
        _ => null
    };

    /// <summary>What a town is known by: the kind of building it is, how many storeys it would have, and the name over its door.</summary>
    public readonly record struct Landmark(BuildingKind Kind, int Storeys, string? Sign);

    // The first of these the name of the room behind a door holds says what stands there (style guide, "Buildings", "Landmarks of
    // the old towns"): a GBA game draws its houses into its tiles, and every one of them was the town's cottage here
    internal static readonly (string Part, Landmark What)[] Landmarks =
    {
        ("SilphCo_", new(BuildingKind.Office, 8, "SILPH CO")), ("DevonCorp_", new(BuildingKind.Office, 5, "DEVON")), ("SpaceCenter_", new(BuildingKind.Office, 4, "SPACE")),
        ("DepartmentStore_", new(BuildingKind.Shop, 5, "STORE")), ("Condominiums_", new(BuildingKind.Apartments, 5, null)), ("RustboroCity_Flat", new(BuildingKind.Apartments, 4, null)),
        ("GameCorner", new(BuildingKind.Shop, 1, "GAMES")), ("BikeShop", new(BuildingKind.Shop, 1, "CYCLES")), ("Restaurant", new(BuildingKind.Shop, 1, "DINER")), ("FlowerShop", new(BuildingKind.Shop, 1, "FLOWERS")),
        ("HerbShop", new(BuildingKind.Shop, 1, "HERBS")), ("GlassWorkshop", new(BuildingKind.Shop, 1, "GLASS")), ("FanClub", new(BuildingKind.Shop, 1, "FANS")), ("SaffronCity_Dojo", new(BuildingKind.Shop, 1, "DOJO")),
        ("PokemonDayCare", new(BuildingKind.Shop, 1, "CARE")), ("Hotel", new(BuildingKind.Hotel, 1, "HOTEL")), ("Motel", new(BuildingKind.Hotel, 1, "MOTEL")),
        ("Museum", new(BuildingKind.Museum, 2, "MUSEUM")), ("SafariZone_Entrance", new(BuildingKind.Hall, 1, "SAFARI")), ("SafariZoneEntrance", new(BuildingKind.Hall, 1, "SAFARI")),
        ("ContestLobby", new(BuildingKind.Hall, 1, "CONTEST")), ("ContestHall", new(BuildingKind.Hall, 1, "CONTEST")), ("BattleTentLobby", new(BuildingKind.Hall, 1, "TENT")),
        ("City_School", new(BuildingKind.School, 1, null)), ("PokemonSchool", new(BuildingKind.School, 1, null)), ("PokemonLab_Entrance", new(BuildingKind.Lab, 1, null)), ("PokemonMansion_1F", new(BuildingKind.Mansion, 2, null)),
        ("WeatherInstitute_1F", new(BuildingKind.Observatory, 1, null)), ("PowerPlant", new(BuildingKind.PowerPlant, 2, null)), ("Shipyard_1F", new(BuildingKind.Warehouse, 1, null)), ("City_Harbor", new(BuildingKind.Warehouse, 1, null)),
        ("UndergroundPath_", new(BuildingKind.Gate, 1, null)), ("CableCarStation", new(BuildingKind.Gate, 1, null)), ("_EastEntrance", new(BuildingKind.Gate, 1, null)), ("_WestEntrance", new(BuildingKind.Gate, 1, null)),
        ("_NorthEntrance", new(BuildingKind.Gate, 1, null)), ("_SouthEntrance", new(BuildingKind.Gate, 1, null))
    };

    /// <summary>What a building found at its door is known as by the room behind it, or null for a house.</summary>
    public static Landmark? LandmarkOf(string? target)
    {
        if (target != null)
            foreach (var (part, what) in Landmarks) if (target.Contains(part, StringComparison.Ordinal)) return what;
        return null;
    }

    /// <summary>
    /// How many storeys a building may have, of those it would, and how many tiles deep it then stands: its front and its roof
    /// together cover its own rows, the blocked rows behind it (<paramref name="spare"/>) and the tile and a half a house hides.
    /// </summary>
    internal static (int Storeys, int Shallow) Raised(int wanted, int depth, int spare)
    {
        if (wanted < 3) return (wanted, 0);
        const int ground = 66, storey = 32, least = 48, tile = 32;
        int room = (depth + spare) * tile + 52;
        int storeys = Math.Clamp(1 + (room - least - ground) / storey, Math.Min(2, wanted), wanted);
        int roof = (room - ground - (storeys - 1) * storey) / tile;
        return (storeys, Math.Clamp(roof, 2, Math.Max(2, depth - 1)));
    }

    private static bool IsWallOrDoor(Map map, int x, int y) =>
        map.InBounds(x, y) && map.GetGroundTile(x, y) is TileType.Wall or TileType.Door;
}
