using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>
/// Hoenn as Emerald's maps make it (plan 21 · H1): what <c>Data/world/hoenn</c> opens, the overworld and its rooms
/// built from the GBA reader's files, the region's record, where a new game there begins, and the importer's rows for
/// Emerald's tilesets. Floors, not counts, wherever a later session opens more (plan 16 · T16).
/// </summary>
public class HoennTests
{
    // Maps of this class's own, so nothing another test does to the database's maps shows here. Read only.
    private static readonly Lazy<World> LoadedWorld = new(() => World.LoadAll().Single(w => w.Index.Region == "Hoenn"));
    private static readonly Lazy<Dictionary<string, Map>> BuiltMaps = new(() => LoadedWorld.Value.BuildMaps().ToDictionary(m => m.Name));
    private static readonly Lazy<Dictionary<Map, HashSet<(int X, int Y)>>> Walked = new(() =>
    {
        var starts = WorldWalk.OpenedAhead.Where(s => s.Map == "Hoenn").Prepend(RegionDatabase.Get(RegionDatabase.Hoenn)!.Start!).ToArray();
        var walked = WorldWalk.From(MapNamed, starts);
        // Shoal Cave's tide comes and goes (plan 21 · H8, part d): some of its rooms are reached only by surfing at high
        // tide, and the ice room below only on foot at low tide. The walk is made again on maps of its own with the high
        // tide's chunks laid, and what it reaches is added to the low tide's, map by map. Every other swap of a flag is laid
        // in the same walk (plan 21 · H12, part c: Sky Pillar cracked after the calm, Steven's cave open after the League)
        var flooded = LoadedWorld.Value.BuildMaps().ToDictionary(m => m.Name);
        foreach (var map in flooded.Values) map.ApplySwappedPlaces(_ => 0, _ => true);
        foreach (var (map, tiles) in WorldWalk.From(name => flooded.TryGetValue(name, out var m) ? m : MapDatabase.Get(name), starts))
        {
            var same = BuiltMaps.Value.TryGetValue(map.Name, out var built) ? built : map;
            if (walked.TryGetValue(same, out var had)) had.UnionWith(tiles);
            else walked[same] = tiles;
        }
        return walked;
    });

    private static World Hoenn => LoadedWorld.Value;
    private static Map Overworld => BuiltMaps.Value["Hoenn"];
    private static Map MapNamed(string name) => BuiltMaps.Value.TryGetValue(name, out var map) ? map : MapDatabase.Get(name);

    private static readonly string[] FirstAreas = { "littleroot_town", "route_101", "oldale_town", "route_102", "route_103", "petalburg_city" };

    [Fact]
    public void TheIndexOpensLittlerootTownToPetalburgCityWithTheirRooms()
    {
        Assert.Equal("Hoenn", Hoenn.Index.Region);
        Assert.True(Hoenn.Index.BuildingsAtDoors);
        foreach (string key in FirstAreas) Assert.Contains(key, Hoenn.Index.Areas);
        Assert.True(Hoenn.Index.Areas.Count >= 22, $"only {Hoenn.Index.Areas.Count} areas open in Hoenn");
        // Every map the index makes is the region's, and every room is a room
        var hoenn = RegionDatabase.Get(RegionDatabase.Hoenn)!;
        foreach (var entry in Hoenn.Index.Maps)
        {
            Assert.Contains(entry.Name, hoenn.Maps);
            Assert.True(BuiltMaps.Value.ContainsKey(entry.Name), $"{entry.Name} isn't built");
            if (entry.Setting == MapSetting.Indoors) Assert.True(BuiltMaps.Value[entry.Name].IsIndoors, $"{entry.Name} is no room");
        }
        // Every open area has its file and its overlay, and every map of the region a home in the index
        foreach (string key in Hoenn.Index.Areas)
        {
            Assert.NotNull(Hoenn.Area(key));
            Assert.NotNull(Hoenn.Overlay(key));
        }
        // (but the Trainer Hill's rooms of ours, which are map files, plan 21, part l, Lockwork's cell, plan 44 · SD4, and the clothing floor, plan 47 · WD7a)
        foreach (string map in hoenn.Maps.Except(TrainerHillTests.Rooms).Except(new[] { "LockworkCellHoenn", "HoennPasture", "LilycoveCity_DepartmentStore_6F" })) Assert.Contains(Hoenn.Index.Maps, e => e.Name == map);
    }

    [Fact]
    public void AnAreaKeyOrAMapOfHoennNeverMeetsAnotherRegions()
    {
        var others = World.LoadAll().Where(w => w.Index.Region != "Hoenn").SelectMany(w => w.Index.Areas).ToHashSet();
        Assert.Empty(Hoenn.Index.Areas.Where(others.Contains));
        foreach (var entry in Hoenn.Index.Maps) Assert.Equal(1, RegionDatabase.All.Count(r => r.Maps.Contains(entry.Name)));
        Assert.Contains("Hoenn", MapDatabase.MapNames);
    }

    [Fact]
    public void TheRegionsRecordIsEmeralds()
    {
        var hoenn = RegionDatabase.Get(RegionDatabase.Hoenn)!;
        Assert.True(hoenn.IsBuilt);
        Assert.Equal("hoenn", hoenn.Folder);
        Assert.Equal("Hoenn", hoenn.OverworldMap);
        Assert.Equal(new[] { "Treecko", "Torchic", "Mudkip" }, hoenn.Starters);
        Assert.Equal("Torchic", hoenn.RivalStarterFor("Treecko"));
        Assert.Equal(new[] { "Stone", "Knuckle", "Dynamo", "Heat", "Balance", "Feather", "Mind", "Rain" }, hoenn.BadgeNames);
        Assert.Equal("Stone", hoenn.Gates["Cut"]);
        Assert.Equal("Balance", hoenn.Gates["Surf"]);
        Assert.Equal("Rain", hoenn.Gates["Waterfall"]);
        Assert.Equal("Balance", FieldMoveRules.BadgeFor(FieldMove.Surf, RegionDatabase.Hoenn));
        Assert.Equal("hoenn", hoenn.Dex);
        // Emerald's regional Pokédex: 202 species, Treecko first
        Assert.Equal(202, PokemonDatabase.GetAll().Count(s => s.DexNumbers.ContainsKey("hoenn")));
        Assert.Equal(1, PokemonDatabase.Get("Treecko")!.DexNumbers["hoenn"]);
        // The rival is the other hero, so the introduction asks no rival's name; the professor is Birch
        Assert.Null(hoenn.Rival);
        Assert.Equal("Prof. Birch", hoenn.Professor!.Name);
        // The story begins with nothing since plan 21 · H2
        Assert.True(hoenn.HasStory);
        Assert.Equal("May", hoenn.RivalFor(PlayerLook.Boy));
    }

    [Fact]
    public void ANewGameInHoennBeginsBesideTheVanBeforeTheFamilysHouseInLittlerootTown()
    {
        var start = RegionDatabase.Get(RegionDatabase.Hoenn)!.Start!;
        // (The van stops beside the house, two tiles west and one south of its door: plan 21 · H2)
        Assert.Equal((123, 292), (start.X, start.Y));
        Assert.Equal("Hoenn", start.Map);
        Assert.True(Overworld.IsWalkable(start.X, start.Y));
        Assert.Equal("littleroot_town", Overworld.AreaAt(start.X, start.Y)?.Key);
        Assert.Equal("Littleroot Town", Overworld.DisplayNameAt(start.X, start.Y));
        Assert.Equal("LittlerootTown_BrendansHouse_1F", Overworld.GetWarpAt(start.X + 2, start.Y - 2)?.TargetMap);
        Assert.Equal("hoenn/littleroot", Overworld.BgmTrackAt(start.X, start.Y));
        Assert.Equal(Architecture.Sapling, Overworld.ArchitectureAt(start.X, start.Y));
    }

    [Fact]
    public void TheWalkFromTheStartReachesEveryOpenAreaAndEveryRoom()
    {
        var walked = Walked.Value;
        var outside = walked.Single(kv => kv.Key.Name == "Hoenn").Value;
        foreach (string key in FirstAreas)
            Assert.True(outside.Any(t => Overworld.AreaAt(t.X, t.Y)?.Key == key), $"{key} can't be walked to from the start");
        foreach (var entry in Hoenn.Index.Maps)
            Assert.True(walked.Keys.Any(m => m.Name == entry.Name), $"nobody walks into {entry.Name}");
        // A floor of tiles, so a route that opened half way shows
        Assert.True(outside.Count >= 2200, $"only {outside.Count} tiles of Hoenn walked");
    }

    [Fact]
    public void TheSeaFloorLiesTileForTileUnderTheSeaItIsDivedTo()
    {
        // Plan 21 · H5: Underwater Route 124 under Route 124, the first pair; a dive lands on the same coordinates, so
        // an offset wrong by a tile would put the player in rock
        var floor = BuiltMaps.Value["HoennUnderwater"];
        Assert.True(floor.IsUnderwater);
        Assert.Contains("route_124", Hoenn.Index.Areas);
        Assert.Contains("underwater_route_124", Hoenn.Index.Areas);
        int down = 0, up = 0;
        for (int y = 0; y < Overworld.Height; y++)
            for (int x = 0; x < Overworld.Width; x++)
            {
                // (Route 134 dives to a floor of its own, the Sealed Chamber's way: plan 21 · H12, part a)
                if (Overworld.BehaviourAt(x, y) != TileBehavior.DiveWater || Overworld.DiveAt(x, y) is not { } below || Overworld.AreaAt(x, y)?.DiveSpot != null) continue;
                // (and Routes 105, 125 and 129 dive to floors of their own, the Marine Cave's ways: plan 21 · H12, part e)
                var under = BuiltMaps.Value[below];
                Assert.True(below == "HoennUnderwater" || Overworld.FlaggedDarkWater.ContainsKey((x, y)), $"{x},{y} dives to {below}");
                Assert.True(under.InBounds(x, y) && !under.IsSolid(x, y), $"the dark water at {x},{y} dives onto rock");
                down++;
            }
        for (int y = 0; y < floor.Height; y++)
            for (int x = 0; x < floor.Width; x++)
            {
                // (a warp of the floor is gone through, not come up from: the Seafloor Cavern's way in, plan 21 · H8, part b)
                if (floor.IsSolid(x, y) || !FieldMovement.CanSurface(floor, x, y) || floor.GetWarpAt(x, y) != null) continue;
                Assert.Equal("Hoenn", floor.EmergeAt(x, y));
                Assert.True(FieldMovement.SurfacesOnto(Overworld, x, y), $"the sea floor at {x},{y} comes up onto {Overworld.BehaviourAt(x, y)}");
                up++;
            }
        // Route 124's trenches: 188 tiles each way when it was opened
        Assert.True(down >= 150, $"only {down} tiles of dark water dive");
        Assert.True(up >= 150, $"only {up} tiles of the sea floor come up");
        // Clamperl, Chinchou and Relicanth in its seaweed, and the seaweed is kelp
        var area = floor.Areas.Single(a => a.Key == "underwater_route_124");
        Assert.Contains(area.WaterEncounters, e => e.SpeciesName == "Clamperl");
        Assert.Contains(area.WaterEncounters, e => e.SpeciesName == "Relicanth");
        int kelp = 0;
        for (int y = 0; y < floor.Height; y++)
            for (int x = 0; x < floor.Width; x++)
                if (floor.BehaviourAt(x, y) is TileBehavior.Seaweed or TileBehavior.SeaweedNoSurfacing && !floor.IsSolid(x, y))
                {
                    Assert.Equal(TileType.Kelp, floor.GetGroundTile(x, y));
                    kelp++;
                }
        Assert.True(kelp > 0, "no kelp on the sea floor");
    }

    [Fact]
    public void TheWalkDivesToTheSeaFloorAndComesBackUp()
    {
        // From Route 124, come to by sea from Lilycove City since plan 21 · H7, part a, down to the floor and up again
        var floor = Walked.Value.Single(kv => kv.Key.Name == "HoennUnderwater").Value;
        Assert.True(floor.Count >= 400, $"only {floor.Count} tiles of the sea floor swum");
        var outside = Walked.Value.Single(kv => kv.Key.Name == "Hoenn").Value;
        Assert.Contains(outside, t => Overworld.AreaAt(t.X, t.Y)?.Key == "route_124" && Overworld.BehaviourAt(t.X, t.Y) == TileBehavior.DiveWater);
        Assert.Empty(WorldWalk.OpenedAhead);
    }

    [Fact]
    public void EveryWayIntoARoomLandsOnOpenGroundAndLeadsBack()
    {
        // (a secret base's room is come into by Secret Power at a spot, not by a warp: SecretBaseTests holds its door)
        foreach (var room in BuiltMaps.Value.Values.Where(m => m.IsIndoors && !SecretBaseLayouts.IsBaseMap(m.Name)))
            foreach (var warp in room.Warps.Where(w => w.TargetMap == "Hoenn"))
            {
                // (someone of the story may stand on it for a while: Team Aqua queues at the Oceanic Museum's door until
                // the shipyard sends them in, plan 21 · H3, and nobody comes out of the museum before then)
                // (or the water, which the player comes out onto riding: Team Aqua's hideout, left by Surf as in Emerald,
                // plan 21 · H7, part b; Player.ComeDownOn)
                Assert.True(Overworld.IsWalkable(warp.TargetX, warp.TargetY) || Overworld.GetWarpAt(warp.TargetX, warp.TargetY) != null
                    || TileBehaviors.IsSurfable(Overworld.BehaviourAt(warp.TargetX, warp.TargetY))
                    || (!Overworld.IsSolid(warp.TargetX, warp.TargetY) && Overworld.GetNpcAt(warp.TargetX, warp.TargetY) is { HiddenBy: not null }),
                    $"{room.Name}'s way out lands on {warp.TargetX},{warp.TargetY}, which is shut");
                Assert.Contains(Overworld.Warps, w => w.TargetMap == room.Name);
            }
    }

    [Fact]
    public void RoomsAreOfTheirKindAndFurnished()
    {
        Assert.Equal(InteriorStyle.House, BuiltMaps.Value["LittlerootTown_BrendansHouse_1F"].Interior);
        Assert.Equal(InteriorStyle.PokemonCenter, BuiltMaps.Value["OldaleTown_PokemonCenter_1F"].Interior);
        Assert.Equal(InteriorStyle.PokeMart, BuiltMaps.Value["OldaleTown_Mart"].Interior);
        Assert.Equal(InteriorStyle.Lab, BuiltMaps.Value["LittlerootTown_ProfessorBirchsLab"].Interior);
        // Emerald's rows of the interior table: the lab's shelves and machines, the house's television, the Center's machine
        Assert.Contains(BuiltMaps.Value["LittlerootTown_ProfessorBirchsLab"].Props, p => p.Type == PropType.Bookshelf);
        Assert.Contains(BuiltMaps.Value["LittlerootTown_ProfessorBirchsLab"].Props, p => p.Type == PropType.LabMachine);
        Assert.Contains(BuiltMaps.Value["LittlerootTown_BrendansHouse_1F"].Props, p => p.Type == PropType.Television);
        Assert.Contains(BuiltMaps.Value["OldaleTown_PokemonCenter_1F"].Props, p => p.Type == PropType.HealingMachine);
        Assert.Contains(BuiltMaps.Value["OldaleTown_Mart"].Props, p => p.Type == PropType.StoreShelf);
        // Emerald's PC is a tile, which runs the common PC (plan 19's last notes): every Pokémon Center's and the bedrooms'
        var withoutPc = BuiltMaps.Value.Values.Where(m => m.Name.EndsWith("_PokemonCenter_1F", StringComparison.Ordinal))
            .Where(m => !m.TileScripts.Any(kv => kv.Value == "PC")).Select(m => m.Name).ToList();
        Assert.True(withoutPc.Count == 0, "No PC in " + string.Join(", ", withoutPc));
        // (the player's own bedroom's, by its sign event read as the PC; the neighbours' child's PC is only looked at)
        Assert.Contains(BuiltMaps.Value["LittlerootTown_BrendansHouse_2F"].TileScripts, kv => kv.Value == "PC");
        Assert.DoesNotContain(BuiltMaps.Value["LittlerootTown_MaysHouse_2F"].TileScripts, kv => kv.Value == "PC");
        Assert.All(BuiltMaps.Value.Values.Where(m => m.TileScripts.Values.Contains("PC")),
            m => Assert.True(m.Interior == InteriorStyle.PokemonCenter || m.Name == "LittlerootTown_BrendansHouse_2F", m.Name));
    }

    [Fact]
    public void MomSeesToTheTeamAndAWhiteOutWakesBesideHer()
    {
        var home = BuiltMaps.Value["LittlerootTown_BrendansHouse_1F"];
        var mom = Assert.Single(home.Everyone, n => n.IsHealingNurse);
        var (x, y, _) = GameEngine.HomeSpot(mom);
        Assert.True(home.IsWalkable(x, y), $"nobody can wake at {x},{y}");
        var first = SpawnLocations.Of(RegionDatabase.Get(RegionDatabase.Hoenn)!)[0];
        Assert.Equal("LittlerootTown_BrendansHouse_1F", first.Room);
        Assert.Equal("littleroot_town", first.Area);
        // And every Pokémon Center has its nurse
        foreach (string center in new[] { "OldaleTown_PokemonCenter_1F", "PetalburgCity_PokemonCenter_1F" })
            Assert.Single(BuiltMaps.Value[center].Everyone, n => n.Script == "Nurse");
    }

    [Fact]
    public void RouteOneHundredAndOneHasEmeraldsPokemonInItsGrass()
    {
        var route = Overworld.Areas.Single(a => a.Key == "route_101");
        Assert.Equal(new[] { "Poochyena", "Wurmple", "Zigzagoon" }, route.WildEncounters.Select(e => e.SpeciesName).Distinct().OrderBy(s => s));
        Assert.True(route.LandRate > 0);
        Assert.Equal("Route 101", route.DisplayName);
        Assert.Equal("hoenn/route101", route.BgmTrack);
        int grass = 0;
        for (int y = 0; y < Overworld.Height; y++)
            for (int x = 0; x < Overworld.Width; x++)
                if (Overworld.AreaAt(x, y) == route && Overworld.BehaviourAt(x, y) == TileBehavior.TallGrass) grass++;
        Assert.True(grass >= 60, $"only {grass} tiles of tall grass on Route 101");
    }

    [Fact]
    public void HoennsTrainersAreEmeraldsUnderTheirOwnPrefixWithEmeraldsPrize()
    {
        // Calvin of Route 102: a Youngster with a Poochyena at 5, by Emerald's rate of 4 (four times the level, times the rate)
        var calvin = TrainerDatabase.Get("TRAINER_CALVIN_1", RegionDatabase.Hoenn)!;
        Assert.Equal("hoenn_calvin_1", calvin.Id);
        Assert.Equal(80, calvin.PrizeMoney);
        // The placed trainers of the open routes battle with Emerald's teams
        var route102 = Overworld.Everyone.Where(n => n.IsTrainer && Overworld.AreaAt(n.GridX, n.GridY)?.Key == "route_102").ToList();
        Assert.Equal(4, route102.Count);
        Assert.All(route102, t => Assert.StartsWith("hoenn_", t.TrainerData!.Id));
        Assert.Equal(4 * 5 * 4, MapImporter.Gba.GbaTables.PrizeMoney("YOUNGSTER", 5, false, MapImporter.Gba.GbaTables.EmeraldMoneyRates));
        Assert.Equal(4 * 58 * 50, MapImporter.Gba.GbaTables.PrizeMoney("CHAMPION", 58, false, MapImporter.Gba.GbaTables.EmeraldMoneyRates));
    }

    [Fact]
    public void EmeraldsTilesetsHaveTheirOwnRowsApartFromFireReds()
    {
        var emerald = MapImporter.Gba.GbaGame.Emerald;
        // Emerald's forest, path and lawn under an overhang, which FireRed's rows for the same tileset's name would misread
        Assert.Equal(TerrainCover.Tree, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_General", 0x1D4, emerald));
        Assert.Equal(TerrainCover.Path, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_General", 0x1D9, emerald));
        Assert.Equal(TerrainCover.Grass, MapImporter.Gba.GbaCover.Of(TileBehavior.None, "METATILE_General_Grass_TreeLeft", "gTileset_General", 0x1CE, emerald));
        Assert.Equal(TerrainCover.Cliff, MapImporter.Gba.GbaCover.Of(TileBehavior.None, "METATILE_General_RockWall_GrassBase", "gTileset_General", 0x079, emerald));
        Assert.Equal(TerrainCover.Fence, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Petalburg", 0x24C, emerald));
        // FireRed's General keeps its own rows, and Emerald's never see them
        Assert.Equal(TerrainCover.Tree, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_General", 0x014));
        Assert.Equal(TerrainCover.Unknown, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_General", 0x0E7, emerald));
        // The interior table likewise
        Assert.Equal(PropType.Bookshelf, MapImporter.Gba.GbaFurniture.Of("MB_NORMAL", "gTileset_Lab", 0x22C, emerald));
        Assert.Equal(PropType.LabDesk, MapImporter.Gba.GbaFurniture.Of("MB_NORMAL", "gTileset_Lab", 0x2A8));
        Assert.Equal(PropType.StoreShelf, MapImporter.Gba.GbaFurniture.Of("MB_SHOP_SHELF", "gTileset_Shop", 0x22B, emerald));
        foreach (var (_, ranges) in MapImporter.Gba.GbaCover.HoennRanges)
            foreach (var (from, to, _) in ranges) Assert.True(from <= to && to < 0x400);
    }

    // ------------------------------------------------------------------ plan 21 · H6: Route 118 to Fortree City

    [Fact]
    public void FortreeCityIsOpenWithItsFlySpotItsTreetopsAndItsRooms()
    {
        foreach (string key in new[] { "route_118", "route_119", "fortree_city", "route_120", "fortree_city_gym", "route_119_weather_institute_1f", "route_119_weather_institute_2f" })
            Assert.Contains(key, Hoenn.Index.Areas);
        var fortree = SpawnLocations.Of(RegionDatabase.Get(RegionDatabase.Hoenn)!).Single(s => s.Area == "fortree_city");
        Assert.Equal("FortreeCity_PokemonCenter_1F", fortree.Room);
        Assert.True(Overworld.IsWalkable(fortree.X, fortree.Y), $"nobody can land at {fortree.X},{fortree.Y}");
        Assert.Equal(Architecture.Treetop, Overworld.ArchitectureAt(335, 10));
        Assert.Equal("hoenn/fortree", Overworld.BgmTrackAt(335, 10));
        Assert.Single(BuiltMaps.Value["FortreeCity_PokemonCenter_1F"].Everyone, n => n.Script == "Nurse");
        // Fly over Hoenn: the Town Map has a place for Fortree on its own cell, and one for every spawn on the overworld
        var townMap = RegionMap.Of(RegionDatabase.Hoenn)!;
        Assert.Contains(townMap.FlySpots, f => f.Spawn == 7 && f.Cells.Contains((10, 0)));
        foreach (var spawn in SpawnLocations.Of(RegionDatabase.Get(RegionDatabase.Hoenn)!).Where(s => s.Id != 0))
            Assert.Contains(townMap.FlySpots, f => f.Spawn == spawn.Id);
        Assert.IsType<FortreeGates>(BuiltMaps.Value["FortreeCity_Gym"].Puzzle);
        // The plank walks between the tree houses are bridges, the forest floor under them earth, the trunks trees
        var emerald = MapImporter.Gba.GbaGame.Emerald;
        Assert.Equal(TerrainCover.Bridge, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Fortree", 0x23B, emerald));
        Assert.Equal(TerrainCover.Path, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Fortree", 0x241, emerald));
        Assert.Equal(TerrainCover.Tree, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Fortree", 0x206, emerald));
    }

    [Fact]
    public void RoutesOneNineteenAndOneTwentyHaveTheirWeatherAndTheirSongs()
    {
        // Emerald sets the weather by script as the player crosses its rows: here each stretch is a zone of the area
        Assert.True(Weathers.IsRain(Overworld.WeatherAt(300, 60)), "Route 119's middle should be under rain");
        Assert.Equal(FieldWeather.Clear, Overworld.WeatherAt(270, 148));
        Assert.True(Weathers.IsRain(Overworld.WeatherAt(380, 30)), "Route 120's north should be under rain");
        Assert.Equal(FieldWeather.Cloudy, Overworld.WeatherAt(380, 80));
        Assert.Equal("hoenn/route118", Overworld.BgmTrackAt(270, 148));
        Assert.Equal("hoenn/route119", Overworld.BgmTrackAt(300, 60));
        Assert.Equal("hoenn/route120", Overworld.BgmTrackAt(380, 30));
    }

    [Fact]
    public void AKecleonNobodyCanSeeStandsInTheWayOnFortreesBridge()
    {
        var kecleon = Assert.Single(Overworld.Everyone, n => n.Key == "kecleon" && n.GridX == 345 && n.GridY == 8);
        Assert.True(kecleon.IsUnseen);
        Assert.True(kecleon.IsThing);
        Assert.Equal("FLAG_HIDE_FORTREE_CITY_KECLEON", kecleon.HiddenBy);
        // And the one on Route 120's bridge, beside Steven
        var bridge = Assert.Single(Overworld.Everyone, n => n.Key == "bridge_kecleon");
        Assert.True(bridge.IsUnseen);
        Assert.Contains(Overworld.Everyone, n => n.Key == "route120_steven");
    }

    [Fact]
    public void TheFortreeGymsGatesTurnWhenPushedAndHoldAgainstAWall()
    {
        var gym = BuiltMaps.Value["FortreeCity_Gym"];
        var gates = new FortreeGates();
        int count = FortreeGates.Layout.Length;
        var start = Enumerable.Range(0, count).Select(gates.TurnOf).ToArray();
        Assert.Equal(FortreeGates.Layout.Select(g => g.Start), start);
        int turned = 0, held = 0;
        foreach (var gate in FortreeGates.Layout)
            for (int y = gate.Y - 2; y <= gate.Y + 1; y++)
                for (int x = gate.X - 2; x <= gate.X + 1; x++)
                    foreach (var dir in new[] { Direction.Up, Direction.Down, Direction.Left, Direction.Right })
                    {
                        var probe = new FortreeGates();
                        if (probe.Bars(gym, x, y, dir)) { held++; continue; }
                        probe.Crossed(gym, x, y, dir);
                        if (Enumerable.Range(0, count).Any(i => probe.TurnOf(i) != start[i])) turned++;
                    }
        Assert.True(turned > 0, "no step pushes a gate round");
        Assert.True(held > 0, "no gate ever holds against a wall");
        // Coming in again lays every gate out afresh
        gates.Reset();
        Assert.Equal(start, Enumerable.Range(0, count).Select(gates.TurnOf));
    }

    // ------------------------------------------------------------------ plan 21 · H6, part b: Route 121 and the Safari Zone

    [Fact]
    public void RouteOneTwentyOneAndTheSafariZoneAreOpenWithTheirTables()
    {
        foreach (string key in new[] { "route_121", "route_121_safari_zone_entrance", "hoenn_safari_zone_south", "hoenn_safari_zone_southwest",
                     "hoenn_safari_zone_north", "hoenn_safari_zone_northwest", "hoenn_safari_zone_northeast", "hoenn_safari_zone_southeast",
                     "hoenn_safari_zone_rest_house", "ancient_tomb", "scorched_slab" })
            Assert.Contains(key, Hoenn.Index.Areas);
        Assert.Equal("route_121", Overworld.AreaAt(429, 94)?.Key);
        Assert.Equal("hoenn/route120", Overworld.BgmTrackAt(429, 94));
        // The zone's six parts are one map, each part its own area with Emerald's own table and the zone's own song
        var zone = BuiltMaps.Value["HoennSafariZone"];
        Assert.Equal("hoenn_safari_zone_south", zone.AreaAt(72, 75)?.Key);
        Assert.Equal("hoenn/safari_zone", zone.BgmTrackAt(72, 75));
        Assert.Contains(Hoenn.Area("hoenn_safari_zone_south")!.Land!, e => e.Species == "Girafarig");
        foreach (string part in new[] { "south", "southwest", "north", "northwest" })
            Assert.NotEmpty(Hoenn.Area($"hoenn_safari_zone_{part}")!.Land!);
        // FireRed's Safari Zone keeps its keys: Hoenn's take the region's prefix, so the two never meet
        Assert.DoesNotContain("safari_zone_south", Hoenn.Index.Areas);
        // The zone's attendant stands before its door back to the gate, and the counter's trigger is in the gate
        Assert.Contains(zone.Everyone, n => n.Key == "safari_exit_attendant" && n.GridX == 72 && n.GridY == 74);
        Assert.Contains(BuiltMaps.Value["Route121_SafariZoneEntrance"].Triggers, t => t.Script == "Counter");
        Assert.True(MusicLibrary.Exists("hoenn/safari_zone"));
        Assert.True(MusicLibrary.Exists("hoenn/sealed_chamber"));
    }

    [Fact]
    public void TheAncientTombAndTheScorchedSlabOpenOffRouteOneTwenty()
    {
        // Route 120's two ways in are open since part b
        foreach (string target in new[] { "AncientTomb", "ScorchedSlab" })
            Assert.Contains(Overworld.Warps, w => w.TargetMap == target && !w.Shut);
        var tomb = BuiltMaps.Value["AncientTomb"];
        Assert.Equal("hoenn/sealed_chamber", tomb.BgmTrackAt(8, 25));
        // Registeel waits in its chamber, behind the wall of dots (plan 21 · H12, part a: HoennPostGameTests)
        Assert.Contains(tomb.Everyone, n => n.Key == "registeel");
        // The Scorched Slab's TM11, Sunny Day, lies on its far side
        Assert.Contains(BuiltMaps.Value["ScorchedSlab"].Everyone, n => n.IsItemBall && n.Item == "TM11");
    }

    [Fact]
    public void LavaridgesBuriedTrainersLieOnPatchesThatLeadNowhere()
    {
        // A buried trainer springs up at whoever comes near and stays on the patch once beaten, so the warp under one
        // is never taken: the reader writes it as a landing (plan 21 · H6, part b), as Gerald's at 2,15 is
        var gym = Hoenn.Area("lavaridge_town_gym_1f")!;
        Assert.True(gym.Warps.Single(w => w.X == 2 && w.Z == 15).Landing == true);
        Assert.True(gym.Warps.Single(w => w.X == 5 && w.Z == 14).Landing != true);
        var b1f = Hoenn.Area("lavaridge_town_gym_b1f")!;
        Assert.Contains(b1f.Warps, w => w.Landing == true);
    }

    // ------------------------------------------------------------------ plan 21 · H7, part a: Lilycove City and Mt. Pyre

    [Fact]
    public void LilycoveCityIsOpenWithItsFlySpotItsStoreAndItsShutDoors()
    {
        foreach (string key in new[] { "lilycove_city", "route_122", "route_123", "lilycove_city_department_store_1f",
                     "lilycove_city_department_store_rooftop", "lilycove_city_lilycove_museum_2f", "route_123_berry_masters_house" })
            Assert.Contains(key, Hoenn.Index.Areas);
        var lilycove = SpawnLocations.Of(RegionDatabase.Get(RegionDatabase.Hoenn)!).Single(s => s.Area == "lilycove_city");
        Assert.Equal("LilycoveCity_PokemonCenter_1F", lilycove.Room);
        Assert.True(Overworld.IsWalkable(lilycove.X, lilycove.Y), $"nobody can land at {lilycove.X},{lilycove.Y}");
        Assert.Equal("hoenn/lilycove", Overworld.BgmTrackAt(507, 80));
        Assert.Single(BuiltMaps.Value["LilycoveCity_PokemonCenter_1F"].Everyone, n => n.Script == "Nurse");
        // The Contest Lobby is open since plan 21 · H11, and the store's lift on every floor since plan 21 · H12, part k
        // (Team Aqua's hideout opened with part b, and the harbour with plan 21 · H9, part b)
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "LilycoveCity_ContestLobby" && !w.Shut);
        foreach (string floor in new[] { "1F", "2F", "3F", "4F", "5F" })
            Assert.Contains(BuiltMaps.Value[$"LilycoveCity_DepartmentStore_{floor}"].Warps,
                w => w.TargetMap == "LilycoveCity_DepartmentStoreElevator" && !w.Shut);
        // The floors are joined by their stairs, up to the roof
        Assert.Contains(BuiltMaps.Value["LilycoveCity_DepartmentStore_5F"].Warps, w => w.TargetMap == "LilycoveCity_DepartmentStoreRooftop");
        // Team Aqua's Wailmer lie in the water east of the city, on the tiles Emerald draws them on
        Assert.Equal(3, Overworld.Everyone.Count(n => n.Species == "Wailmer" && n.GridX >= 556 && n.GridY >= 82 && n.GridY <= 87));
        // Lilycove's open metatiles are its paving
        var emerald = MapImporter.Gba.GbaGame.Emerald;
        Assert.Equal(TerrainCover.Paving, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Lilycove", 0x22B, emerald));
    }

    [Fact]
    public void MtPyreIsOpenFromRouteOneTwentyTwoToItsSummit()
    {
        foreach (string floor in new[] { "MtPyre_1F", "MtPyre_2F", "MtPyre_3F", "MtPyre_4F", "MtPyre_5F", "MtPyre_6F", "MtPyre_Exterior", "MtPyre_Summit" })
            Assert.True(BuiltMaps.Value.ContainsKey(floor), floor);
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "MtPyre_1F" && !w.Shut);
        Assert.Equal("hoenn/mt_pyre", BuiltMaps.Value["MtPyre_3F"].BgmTrackAt(6, 6));
        // The summit is in mist, and the mountainside above its middle too
        Assert.Equal(FieldWeather.Fog, BuiltMaps.Value["MtPyre_Summit"].WeatherAt(23, 20));
        Assert.Equal(FieldWeather.Fog, BuiltMaps.Value["MtPyre_Exterior"].WeatherAt(20, 12));
        Assert.NotEqual(FieldWeather.Fog, BuiltMaps.Value["MtPyre_Exterior"].WeatherAt(10, 40));
        // Team Aqua's four grunts are trainers of Emerald's table on the way up
        var summit = BuiltMaps.Value["MtPyre_Summit"];
        Assert.Equal(4, summit.Everyone.Count(n => n.TrainerData?.Id.StartsWith("hoenn_grunt_mt_pyre_") == true));
        Assert.Contains(summit.Triggers, t => t.Script == "AquaTrigger1" && t.X == 23 && t.Y == 7);
        // Shuppet haunt the tower's halls
        Assert.Contains(Hoenn.Area("mt_pyre_1f")!.Land!, e => e.Species == "Shuppet");
    }

    [Fact]
    public void TheTwoTeamsHideoutsAreOpenWithTheirTrainersAndTheirSong()
    {
        // Team Magma's eight halls, come to from Jagged Pass, and Team Aqua's three floors, from Lilycove's cove
        string[] magma = { "MagmaHideout_1F", "MagmaHideout_2F_1R", "MagmaHideout_2F_2R", "MagmaHideout_2F_3R",
            "MagmaHideout_3F_1R", "MagmaHideout_3F_2R", "MagmaHideout_3F_3R", "MagmaHideout_4F" };
        string[] aqua = { "AquaHideout_1F", "AquaHideout_B1F", "AquaHideout_B2F" };
        foreach (string room in magma.Concat(aqua))
        {
            Assert.True(BuiltMaps.Value.ContainsKey(room), room);
            Assert.Equal("hoenn/aqua_magma_hideout", BuiltMaps.Value[room].BgmTrackAt(5, 5));
        }
        Assert.Contains(BuiltMaps.Value["JaggedPass"].Warps, w => w.TargetMap == "MagmaHideout_1F");
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "AquaHideout_1F");

        // Sixteen grunts and Tabitha in Team Magma's, eight grunts in Team Aqua's, all of Emerald's table
        Assert.Equal(16, magma.Sum(r => BuiltMaps.Value[r].Everyone.Count(n => n.TrainerData?.Id.StartsWith("hoenn_grunt_magma_hideout_") == true)));
        Assert.Contains(BuiltMaps.Value["MagmaHideout_4F"].Everyone, n => n.TrainerData?.Id == "hoenn_tabitha_magma_hideout");
        Assert.Equal(8, aqua.Sum(r => BuiltMaps.Value[r].Everyone.Count(n => n.TrainerData?.Id.StartsWith("hoenn_grunt_aqua_hideout_") == true)));

        // Team Aqua's first basement is a maze of warp panels that lead about the same floor
        var b1f = BuiltMaps.Value["AquaHideout_B1F"];
        Assert.True(b1f.Warps.Count(w => w.TargetMap == "AquaHideout_B1F") >= 15);
        Assert.Contains(b1f.Warps, w => b1f.BehaviourAt(w.SourceX, w.SourceY) == TileBehavior.WarpPanel);
    }

    // ------------------------------------------------------------------ plan 21 · H8, part a: Mossdeep City

    [Fact]
    public void MossdeepCityIsOpenWithItsFlySpotItsGymAndItsRooms()
    {
        foreach (string key in new[] { "route_125", "route_126", "route_127", "mossdeep_city", "mossdeep_city_gym",
                     "mossdeep_city_space_center_1f", "mossdeep_city_space_center_2f", "mossdeep_city_stevens_house",
                     "route_124_diving_treasure_hunters_house", "underwater_route_126", "underwater_route_127" })
            Assert.Contains(key, Hoenn.Index.Areas);
        var mossdeep = SpawnLocations.Of(RegionDatabase.Get(RegionDatabase.Hoenn)!).Single(s => s.Area == "mossdeep_city");
        Assert.Equal("MossdeepCity_PokemonCenter_1F", mossdeep.Room);
        Assert.True(Overworld.IsWalkable(mossdeep.X, mossdeep.Y), $"nobody can land at {mossdeep.X},{mossdeep.Y}");
        Assert.Equal(Architecture.Starward, Overworld.ArchitectureAt(mossdeep.X, mossdeep.Y));
        Assert.Equal("hoenn/rustboro", Overworld.BgmTrackAt(mossdeep.X, mossdeep.Y));
        Assert.Single(BuiltMaps.Value["MossdeepCity_PokemonCenter_1F"].Everyone, n => n.Script == "Nurse");
        // The eastern sea plays Route 120's song, Route 124's too now that it is written
        Assert.Equal("hoenn/route120", Overworld.BgmTrackAt(647, 91));
        Assert.Equal("route_125", Overworld.AreaAt(647, 91)?.Key);
        // The Game Corner (Emerald's room of link games) is open since plan 21 · H12, part i (Shoal Cave opened with plan
        // 21 · H8, part d); the treasure hunter's house on Route 124 is open
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "MossdeepCity_GameCorner_1F" && !w.Shut);
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "Route124_DivingTreasureHuntersHouse" && !w.Shut);
        // The Space Center's two floors are joined by their stairs
        Assert.Contains(BuiltMaps.Value["MossdeepCity_SpaceCenter_1F"].Warps, w => w.TargetMap == "MossdeepCity_SpaceCenter_2F");
        // Route 125 has no dark water but the post-game's Marine Cave's (Emerald's abnormal weather lays it, plan 21 · H12,
        // part e: an overlay's darkWater, laid only while its flag is set), and its sea floor is a map of its own
        Assert.Contains("underwater_route_125", Hoenn.Index.Areas);
        Assert.Equal(2 * 2 * 2, Overworld.FlaggedDarkWater.Keys.Count(t => Overworld.AreaAt(t.X, t.Y)?.Key == "route_125"));
        // Mossdeep's open metatiles are its sandy paths, and Emerald's shallows are water to look at
        var emerald = MapImporter.Gba.GbaGame.Emerald;
        Assert.Equal(TerrainCover.Path, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Mossdeep", 0x2F0, emerald));
        Assert.Equal(TerrainCover.Water, MapImporter.Gba.GbaCover.Of(TileBehavior.ShallowWater, null, "gTileset_General", 0x19E, emerald));
    }

    [Fact]
    public void TheTwinsAndStevensTeamOfTheSpaceCenterAreEmeralds()
    {
        // Tate and Liza are one trainer of two, a double battle, their name kept apart by its ampersand
        var twins = TrainerDatabase.Get("hoenn_tate_and_liza_1")!;
        Assert.Equal("Tate & Liza", twins.Name);
        Assert.True(twins.DoubleBattle);
        Assert.Equal("Tate & Liza", MapImporter.Gba.GbaTables.Titled("TATE&LIZA"));
        Assert.Equal("Miu & Yuki", MapImporter.Gba.GbaTables.Titled("MIU & YUKI"));
        // Steven's own three of the multi battle beside him (Emerald's sStevenMons)
        var steven = TrainerDatabase.Get("hoenn_steven_partner")!;
        Assert.Equal(new[] { "Metang", "Skarmory", "Aggron" }, steven.Party.Select(p => p.Species));
        Assert.Equal(new[] { 42, 43, 44 }, steven.Party.Select(p => p.Level));
        Assert.All(steven.Party, p => Assert.Equal(255, p.IvScale));
        Assert.Equal(new[] { 2, 8, 3 }, steven.Party.Select(p => (int)(p.Personality % 25)));
        // Steven and Wally are of the rival's class in Emerald, and keep their own names
        var trainer = new Trainer { Id = steven.Id };
        TrainerDatabase.Fill(trainer, steven);
        Assert.Equal("Steven", trainer.Name);
        var wally = new Trainer { Id = "hoenn_wally_mauville" };
        TrainerDatabase.Fill(wally, TrainerDatabase.Get("hoenn_wally_mauville")!);
        Assert.Equal("Wally", wally.Name);
        // Steven's HM is the ninth, Dive, learned by whoever learns Dive by a machine in any game
        var hm = ItemDatabase.Get("HM09")!;
        Assert.Equal("Dive", hm.TeachesMove);
        Assert.True(MoveTeaching.IsHm(hm));
        Assert.Contains("HM09", PokemonDatabase.Get("Wailmer")!.TmMoves!);
        Assert.Contains("HM09", PokemonDatabase.Get("Buizel")!.TmMoves ?? new());
        Assert.DoesNotContain("HM09", PokemonDatabase.Get("Charmander")!.TmMoves ?? new());
    }

    [Fact]
    public void TheMossdeepGymsSwitchesTurnWhoeverStandsOnTheirArrows()
    {
        var gym = BuiltMaps.Value["MossdeepCity_Gym"];
        Assert.IsType<MossdeepTiles>(gym.Puzzle);
        // Eleven loops of four arrows, each pointing on round its loop the other way to a clock's hands
        Assert.Equal(44, MossdeepTiles.Arrows.Count);
        foreach (var arrow in MossdeepTiles.Arrows)
        {
            var (dx, dy) = FieldMovement.Delta(arrow.Way);
            var next = MossdeepTiles.ArrowAt(arrow.X + dx, arrow.Y + dy);
            Assert.True(next != null, $"the arrow at {arrow.X},{arrow.Y} points off its loop");
            Assert.Equal(arrow.Colour, next!.Value.Colour);
            Assert.False(gym.IsSolid(arrow.X, arrow.Y), $"the arrow at {arrow.X},{arrow.Y} lies on a wall");
        }
        // Each switch is a trigger of the room running its colour's script
        foreach (var (x, y, colour) in MossdeepTiles.Switches)
            Assert.Contains(gym.Triggers, t => t.X == x && t.Y == y && t.Script == $"{colour}Switch");
        // The statues are things of the map, drawn as cards
        var statues = gym.Everyone.Where(n => n.NpcType == NPC.GymStatueType).ToList();
        Assert.Equal(21, statues.Count);
        Assert.All(statues, s => Assert.Equal(PropType.GymStatue, s.GymThing));
        // The yellow switch moves the eight on yellow arrows: Preston steps east and turns from south to east
        var preston = gym.Everyone.Single(n => n.TrainerData?.Id == "hoenn_preston");
        Assert.Equal((1, 30), (preston.GridX, preston.GridY));
        var turns = MossdeepTiles.Turns(MossdeepTiles.Colour.Yellow, (x, y) => gym.NPCs.At(x, y));
        Assert.Equal(8, turns.Count);
        var his = turns.Single(t => t.Who == preston);
        Assert.Equal(Direction.Right, his.Step);
        Assert.Equal(MossdeepTiles.Anticlockwise(preston.Facing), his.Facing);
        Assert.Equal(Direction.Up, MossdeepTiles.Anticlockwise(Direction.Right));
        Assert.Equal(Direction.Left, MossdeepTiles.Anticlockwise(Direction.Up));
        // Nobody is on the red arrows but Sylvia and the statues beside her
        Assert.Contains(MossdeepTiles.Turns(MossdeepTiles.Colour.Red, (x, y) => gym.NPCs.At(x, y)), t => t.Who.TrainerData?.Id == "hoenn_sylvia");
    }

    [Fact]
    public void TheSeafloorCavernAndSootopolisCityAreComeToByDive()
    {
        // Plan 21 · H8, part b: Route 128 and its floor, the cavern and its pool, Sootopolis and the pool under its
        // harbour, the Cave of Origin
        foreach (string key in new[] { "route_128", "underwater_route_128", "underwater_seafloor_cavern", "seafloor_cavern_entrance",
                     "seafloor_cavern_room_9", "sootopolis_city", "underwater_sootopolis_city", "sootopolis_city_pokemon_center_1f",
                     "sootopolis_city_mart", "cave_of_origin_entrance", "cave_of_origin_1f", "cave_of_origin_b1f" })
            Assert.Contains(key, Hoenn.Index.Areas);

        // The passage of Route 128's floor leads into the cavern's pool, which comes up in the cavern's mouth at Emerald's
        // setdivewarp, and the mouth's dark water goes back down to the pool
        var floor = BuiltMaps.Value["HoennUnderwater"];
        Assert.Contains(floor.Warps, w => w.TargetMap == "Underwater_SeafloorCavern" && !w.Shut);
        var pool = BuiltMaps.Value["Underwater_SeafloorCavern"];
        Assert.True(pool.IsUnderwater);
        var up = pool.EmergeTargetAt(6, 5);
        Assert.Equal(new MapSpot("SeafloorCavern_Entrance", 10, 17, Direction.Up), up);
        var mouth = BuiltMaps.Value["SeafloorCavern_Entrance"];
        Assert.True(FieldMovement.SurfacesOnto(mouth, 10, 17), "the cavern's mouth has no water to come up into");
        Assert.True(FieldMovement.CanSurface(pool, 6, 5));
        Assert.Contains(mouth.Warps, w => w.TargetMap == "SeafloorCavern_Room1");

        // Sootopolis: its harbour's dark water dives to the pool under it, and the pool comes up in the harbour
        var soot = BuiltMaps.Value["SootopolisCity"];
        var dark = Enumerable.Range(0, soot.Height).SelectMany(y => Enumerable.Range(0, soot.Width).Select(x => (x, y)))
            .Where(t => soot.BehaviourAt(t.x, t.y) == TileBehavior.DiveWater).ToList();
        Assert.NotEmpty(dark);
        foreach (var (x, y) in dark)
            Assert.Equal(new MapSpot("Underwater_SootopolisCity", 9, 6, Direction.Up), soot.DiveTargetAt(x, y));
        var under = BuiltMaps.Value["Underwater_SootopolisCity"];
        Assert.False(under.IsSolid(9, 6), "the pool under Sootopolis is rock where Dive comes down");
        Assert.Equal(new MapSpot("SootopolisCity", 29, 53, Direction.Up), under.EmergeTargetAt(9, 6));
        Assert.True(FieldMovement.SurfacesOnto(soot, 29, 53), "Sootopolis's harbour has no water where the pool comes up");
        // The pool is joined to Route 126's floor by the passage under the crater's wall
        Assert.Contains(floor.Warps, w => w.TargetMap == "Underwater_SootopolisCity" && !w.Shut);
        Assert.Contains(under.Warps, w => w.TargetMap == "HoennUnderwater");

        // The city's look and song, its Pokémon Center's nurse, and its Gym and Mystery Events house shut
        Assert.Equal(Architecture.Crater, soot.ArchitectureAt(43, 30));
        Assert.Equal("hoenn/sootopolis", soot.BgmTrackAt(43, 30));
        Assert.Single(BuiltMaps.Value["SootopolisCity_PokemonCenter_1F"].Everyone, n => n.Script == "Nurse");
        // (the Gym's door waits for Archie and Maxie to leave, plan 21 · H8, part c)
        Assert.Contains(soot.Warps, w => w.TargetMap == "SootopolisCity_Gym_1F" && w.OpenedBy == "FLAG_SOOTOPOLIS_ARCHIE_MAXIE_LEAVE");
        Assert.Contains(soot.Warps, w => w.TargetMap == "CaveOfOrigin_Entrance");
        Assert.Equal(TerrainCover.Paving, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Sootopolis", 0x2D9, MapImporter.Gba.GbaGame.Emerald));
        foreach (string song in new[] { "sootopolis", "abnormal_weather" })
            Assert.True(File.Exists(Path.Combine(AppContext.BaseDirectory, "Data", "music", "hoenn", song + ".mml")), song);
        Assert.Equal(["Ultra Ball", "Hyper Potion", "Max Potion", "Full Heal", "Revive", "Max Repel", "X Attack", "X Defense"],
            MartDatabase.Specialties["sootopolis"]);
    }

    [Fact]
    public void PacifidlogSkyPillarAndJuansGymAreOpen()
    {
        // Plan 21 · H8, part c: Routes 129 to 131, Pacifidlog Town and its rooms, Sky Pillar and Juan's Gym
        foreach (string key in new[] { "route_129", "route_130", "route_131", "pacifidlog_town", "pacifidlog_town_pokemon_center_1f",
                     "pacifidlog_town_house_5", "sky_pillar_outside", "sky_pillar_entrance", "sky_pillar_1f", "sky_pillar_5f", "sky_pillar_top",
                     "sootopolis_city_gym_1f", "sootopolis_city_gym_b1f" })
            Assert.Contains(key, Hoenn.Index.Areas);
        var hoenn = RegionDatabase.Get(RegionDatabase.Hoenn)!;
        foreach (string map in new[] { "SootopolisCity_Gym_1F", "SootopolisCity_Gym_B1F", "PacifidlogTown_PokemonCenter_1F", "SkyPillar_Top" })
            Assert.Contains(map, hoenn.Maps);
        // Route 131's shore leads into Sky Pillar's cave, and the cave up to its island; the tower's door opens for Wallace
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "SkyPillar_Entrance");
        Assert.Contains(BuiltMaps.Value["SkyPillar_Entrance"].Warps, w => w.TargetMap == "SkyPillar_Outside");
        Assert.Contains(BuiltMaps.Value["SkyPillar_Outside"].Warps, w => w.TargetMap == "SkyPillar_1F" && w.OpenedBy == "FLAG_WALLACE_GOES_TO_SKY_PILLAR");
        Assert.Contains(BuiltMaps.Value["SkyPillar_5F"].Warps, w => w.TargetMap == "SkyPillar_Top");
        // Pacifidlog's rafts, its song and its Pokémon Center
        Assert.Equal(Architecture.Raft, Overworld.ArchitectureAt(488, 276));
        Assert.Equal("hoenn/lilycove", Overworld.BgmTrackAt(488, 276));
        Assert.Single(BuiltMaps.Value["PacifidlogTown_PokemonCenter_1F"].Everyone, n => n.Script == "Nurse");
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "PacifidlogTown_PokemonCenter_1F");
        // Juan's Gym is its ice
        Assert.IsType<SootopolisIce>(BuiltMaps.Value["SootopolisCity_Gym_1F"].Puzzle);
        Assert.Equal(TileBehavior.ThinIce, BuiltMaps.Value["SootopolisCity_Gym_1F"].BehaviourAt(8, 18));
        Assert.Contains(BuiltMaps.Value["SootopolisCity_Gym_B1F"].Warps, w => w.TargetMap == "SootopolisCity_Gym_1F");
        // Sky Pillar's floors are worn stone, not lawn
        Assert.Equal(TerrainCover.Paving, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_Pacifidlog", 0x234, MapImporter.Gba.GbaGame.Emerald));
        Assert.True(File.Exists(Path.Combine(AppContext.BaseDirectory, "Data", "music", "hoenn", "rayquaza_appears.mml")));
        Assert.False(MusicLibrary.Get("hoenn/rayquaza_appears")!.Loops);

        // Sootopolis is flown to on its own map, from the middle of Route 126's cells
        var spawn = SpawnLocations.In(RegionDatabase.Hoenn).Single(s => s.Area == "sootopolis_city");
        Assert.Equal("SootopolisCity", spawn.Map);
        Assert.False(BuiltMaps.Value["SootopolisCity"].IsSolid(spawn.X, spawn.Y));
        Assert.Contains(RegionMap.Of(RegionDatabase.Hoenn)!.FlySpots, f => f.Spawn == spawn.Id);
    }

    [Fact]
    public void EverGrandeCityVictoryRoadAndTheLeagueAreOpen()
    {
        // Plan 21 · H9: Ever Grande City, its Pokémon Center, Victory Road and the Pokémon League's rooms
        foreach (string key in new[] { "ever_grande_city", "ever_grande_city_pokemon_center_1f", "hoenn_victory_road_1f", "hoenn_victory_road_b1f",
                     "hoenn_victory_road_b2f", "ever_grande_city_pokemon_league_1f", "ever_grande_city_hall_5", "ever_grande_city_sidneys_room",
                     "ever_grande_city_drakes_room", "ever_grande_city_hall_4", "ever_grande_city_champions_room", "ever_grande_city_hall_of_fame" })
            Assert.Contains(key, Hoenn.Index.Areas);
        var hoenn = RegionDatabase.Get(RegionDatabase.Hoenn)!;
        foreach (string map in new[] { "EverGrandeCity_PokemonLeague_1F", "EverGrandeCity_SidneysRoom", "EverGrandeCity_ChampionsRoom",
                     "EverGrandeCity_HallOfFame", "HoennVictoryRoad_1F", "HoennVictoryRoad_B2F" })
            Assert.Contains(map, hoenn.Maps);
        // Kanto's Victory Road keeps its name: Hoenn's is named apart
        Assert.DoesNotContain("VictoryRoad_1F", hoenn.Maps);

        // The city: its flowers, its song, the League's hall at the top and Victory Road's two mouths
        Assert.Equal(Architecture.Bloomstone, Overworld.ArchitectureAt(778, 195));
        Assert.Equal("hoenn/ever_grande", Overworld.BgmTrackAt(778, 195));
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "EverGrandeCity_PokemonLeague_1F");
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "EverGrandeCity_PokemonCenter_1F");
        Assert.Equal(2, Overworld.Warps.Count(w => w.TargetMap == "HoennVictoryRoad_1F"));
        Assert.Contains(Overworld.PlacedBuildings, b => b.Kind == BuildingKind.League && b.X0 <= 778 && 778 <= b.X1 && b.Y0 <= 185 && 185 <= b.Y1);
        Assert.Equal(TerrainCover.Paving, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_EverGrande", 0x23D, MapImporter.Gba.GbaGame.Emerald));
        Assert.Equal(TerrainCover.Flowers, MapImporter.Gba.GbaCover.Of(TileBehavior.None, null, "gTileset_EverGrande", 0x28A, MapImporter.Gba.GbaGame.Emerald));

        // The League: a room's door ahead waits for its master, none leads back, the halls lead only on, and the Champion's
        // door to the Hall of Fame waits for Wallace
        var sidney = BuiltMaps.Value["EverGrandeCity_SidneysRoom"];
        Assert.Contains(sidney.Warps, w => w.TargetMap == "EverGrandeCity_Hall1" && w.OpenedBy == "FLAG_DEFEATED_ELITE_4_SIDNEY");
        Assert.DoesNotContain(sidney.Warps, w => w.TargetMap == "EverGrandeCity_Hall5");
        Assert.Equal(new[] { "EverGrandeCity_PhoebesRoom" }, BuiltMaps.Value["EverGrandeCity_Hall1"].Warps.Select(w => w.TargetMap).Distinct());
        Assert.Contains(BuiltMaps.Value["EverGrandeCity_DrakesRoom"].Warps, w => w.TargetMap == "EverGrandeCity_Hall4" && w.OpenedBy == "FLAG_DEFEATED_ELITE_4_DRAKE");
        Assert.Contains(BuiltMaps.Value["EverGrandeCity_ChampionsRoom"].Warps, w => w.TargetMap == "EverGrandeCity_HallOfFame" && w.OpenedBy == "FLAG_HOENN_DEFEATED_WALLACE");
        Assert.Empty(BuiltMaps.Value["EverGrandeCity_HallOfFame"].Warps);
        foreach (var (room, look) in new[] { ("EverGrandeCity_SidneysRoom", "sidney"), ("EverGrandeCity_PhoebesRoom", "phoebe"),
                     ("EverGrandeCity_GlaciasRoom", "glacia"), ("EverGrandeCity_DrakesRoom", "drake"), ("EverGrandeCity_ChampionsRoom", "wallace") })
            Assert.Contains(BuiltMaps.Value[room].Everyone, n => string.Equals(n.NpcType, look, StringComparison.OrdinalIgnoreCase));
        Assert.Single(BuiltMaps.Value["EverGrandeCity_PokemonLeague_1F"].Everyone, n => n.Script == "Nurse");

        // Where a battle lost in the League wakes the player, and the Center by the shore
        var spawns = SpawnLocations.In(RegionDatabase.Hoenn);
        Assert.Contains(spawns, s => s.Id == 20 && s.Room == "EverGrandeCity_PokemonLeague_1F");
        Assert.Contains(spawns, s => s.Id == 11 && s.Room == "EverGrandeCity_PokemonCenter_1F");
        foreach (string song in new[] { "victory_road", "ever_grande", "hall_of_fame", "credits" })
            Assert.True(File.Exists(Path.Combine(AppContext.BaseDirectory, "Data", "music", "hoenn", song + ".mml")), song);
    }

    [Fact]
    public void ShoalCaveAndTheRoutesOfCurrentsBackToSlateportAreOpen()
    {
        // Plan 21 · H8, part d: Shoal Cave's five rooms and Routes 132 to 134
        foreach (string key in new[] { "shoal_cave_low_tide_entrance_room", "shoal_cave_low_tide_inner_room", "shoal_cave_low_tide_stairs_room",
                     "shoal_cave_low_tide_lower_room", "shoal_cave_low_tide_ice_room", "route_132", "route_133", "route_134" })
            Assert.Contains(key, Hoenn.Index.Areas);
        var hoenn = RegionDatabase.Get(RegionDatabase.Hoenn)!;
        foreach (string map in new[] { "ShoalCave_LowTideEntranceRoom", "ShoalCave_LowTideInnerRoom", "ShoalCave_LowTideStairsRoom",
                     "ShoalCave_LowTideLowerRoom", "ShoalCave_LowTideIceRoom" })
            Assert.Contains(map, hoenn.Maps);
        // Route 125's islet leads into the cave, no longer locked; the lower room leads down to the ice
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "ShoalCave_LowTideEntranceRoom" && !w.Shut);
        Assert.Contains(BuiltMaps.Value["ShoalCave_LowTideLowerRoom"].Warps, w => w.TargetMap == "ShoalCave_LowTideIceRoom");
        Assert.Equal("hoenn/mt_pyre", BuiltMaps.Value["ShoalCave_LowTideEntranceRoom"].BgmTrackAt(20, 29));
        // The salt and the shells are read where Emerald has them
        Assert.Equal("ShoalShell1", BuiltMaps.Value["ShoalCave_LowTideInnerRoom"].TileScripts[(41, 20)]);
        Assert.Equal("ShoalSalt4", BuiltMaps.Value["ShoalCave_LowTideLowerRoom"].TileScripts[(18, 2)]);
        // Emerald's currents run through the three routes
        int currents = 0;
        for (int x = 250; x < 470; x++)
            for (int y = 255; y < 300; y++)
                if (Overworld.AreaAt(x, y)?.Key is "route_132" or "route_133" or "route_134"
                    && Overworld.BehaviourAt(x, y) is TileBehavior.CurrentWest or TileBehavior.CurrentEast or TileBehavior.CurrentNorth or TileBehavior.CurrentSouth)
                    currents++;
        Assert.True(currents > 100, $"only {currents} tiles of current on Routes 132 to 134");
    }

    [Fact]
    public void ShoalCavesTwoUpperRoomsLieUnderTheTideWhileItsFlagIsSet()
    {
        // Emerald lays the high tide's layouts over the entrance and inner rooms (setmaplayoutindex): the reader writes
        // their chunks and world.json swaps them in by FLAG_SYS_SHOAL_TIDE
        foreach (string name in new[] { "ShoalCave_LowTideEntranceRoom", "ShoalCave_LowTideInnerRoom" })
        {
            var map = LoadedWorld.Value.BuildMaps().Single(m => m.Name == name);
            int Water() => Enumerable.Range(0, map.Width).SelectMany(x => Enumerable.Range(0, map.Height).Select(y => map.BehaviourAt(x, y)))
                .Count(TileBehaviors.IsSurfable);
            var place = Assert.Single(map.SwappedPlaces);
            Assert.Equal(ShoalTide.Flag, place.Flag);
            int low = Water();
            Assert.Empty(map.ApplySwappedPlaces(_ => 0, _ => false));
            Assert.Single(map.ApplySwappedPlaces(_ => 0, f => f == ShoalTide.Flag));
            Assert.True(Water() > low, $"{name} has no more water at high tide ({low})");
            // The way in from Route 125 stays dry at high tide
            if (name == "ShoalCave_LowTideEntranceRoom") Assert.False(map.IsSolid(20, 29));
        }
    }

    [Fact]
    public void RouteOneTwentysBridgeIsADeckOverItsPondAndStevenStandsOnIt()
    {
        // Plan 21 · H8, part c: the import gives water a bridge crosses the lowest level of its shores, so the deck
        // stands over the whole pond (its west half took the level of the bridge's raised ends, and had no deck)
        for (int x = 370; x <= 381; x++)
        {
            Assert.True(Overworld.DeckAt(x, 15) is { } deck && deck > Overworld.HeightAt(x, 15) + 1f, $"Route 120's bridge has no deck at {x},15");
            Assert.Equal(Overworld.HeightAt(370, 14), Overworld.HeightAt(x, 14));
        }
        // Steven stands on the deck, where the player crossing the bridge speaks to him
        var steven = Overworld.Everyone.Single(n => n.Key == "route120_steven");
        Assert.Equal(Overworld.DeckAt(373, 15), steven.Level);
        Assert.Same(steven, Overworld.NpcIn(373, 15, Overworld.DeckAt(373, 16)!.Value));
        // Route 128's islet, where Archie, Maxie and Steven stand, is a sandbar among the deep water, not open sea
        Assert.Equal(TileType.Sand, Overworld.GetGroundTile(677, 242));
        Assert.Equal(TileBehavior.ShallowWater, Overworld.BehaviourAt(677, 242));
    }

    /// <summary>The weather and songs a map's zones hold by the story (Map.ApplyPresence does it in the game), without moving its people.</summary>
    private static void Follow(Map map, Func<string, bool> has)
    {
        foreach (var area in map.Areas)
            foreach (var zone in area.Zones)
                zone.Follow(has);
    }

    [Fact]
    public void TheTitansWeatherTakesTurnsOverTheEasternSeaWhileTheStoryKeepsIt()
    {
        // Emerald's abnormal weather: the downpour first, then the drought, ten seconds of the field's clock each
        Assert.Equal(FieldWeather.HeavyRain, Weathers.Alternating(FieldWeather.Abnormal, 0));
        Assert.Equal(FieldWeather.Drought, Weathers.Alternating(FieldWeather.Abnormal, Weathers.AbnormalTurn + 0.5));
        Assert.Equal(FieldWeather.HeavyRain, Weathers.Alternating(FieldWeather.Abnormal, 2 * Weathers.AbnormalTurn + 0.5));
        Assert.Equal(FieldWeather.Rain, Weathers.Alternating(FieldWeather.Rain, Weathers.AbnormalTurn + 0.5));
        // A drought opens a battle in the sun, and lights the field harder and warmer
        Assert.Equal(PokemonPlatinumEngine.Battle.Sim.BattleWeather.Sun, Weathers.InBattle(FieldWeather.Drought));
        Assert.False(Weathers.IsRain(FieldWeather.Drought));
        var day = PokemonPlatinumEngine.Graphics.ArtLook.FieldRigFor(TimeOfDay.Day);
        var dry = PokemonPlatinumEngine.Graphics.ArtLook.Weathered(day, FieldWeather.Drought);
        Assert.True(dry.Light.SunColor.X > day.Light.SunColor.X, "a drought's sun should be stronger");

        // Over Route 128 the weather is the area's own until the story takes it over, and its own again after
        var sea = Overworld;
        var (x, y) = (700, 245);
        Assert.Equal("route_128", sea.AreaAt(x, y)?.Key);
        try
        {
            Follow(sea, _ => false);
            Assert.Equal(FieldWeather.Clear, sea.WeatherAt(x, y));
            Assert.Equal("hoenn/route120", sea.BgmTrackAt(x, y));
            Follow(sea, flag => flag == "FLAG_SYS_WEATHER_CTRL");
            sea.WeatherClock = 0;
            Assert.Equal(FieldWeather.HeavyRain, sea.WeatherAt(x, y));
            sea.WeatherClock = Weathers.AbnormalTurn + 1;
            Assert.Equal(FieldWeather.Drought, sea.WeatherAt(x, y));
            Assert.Equal("hoenn/abnormal_weather", sea.BgmTrackAt(x, y));
            // Mossdeep City has the weather and keeps its own song
            Assert.Equal(FieldWeather.Drought, sea.WeatherAt(668, 117));
            Assert.Equal("hoenn/rustboro", sea.BgmTrackAt(668, 117));
            // Away from the eastern sea nothing changes
            Assert.Equal(FieldWeather.Clear, sea.WeatherAt(125, 291));
        }
        finally
        {
            Follow(sea, _ => false);
            sea.WeatherClock = 0;
        }

        // Sootopolis: the downpour from the titans' coming, the two by turns once their clash is seen
        var soot = BuiltMaps.Value["SootopolisCity"];
        try
        {
            Follow(soot, flag => flag == "FLAG_SYS_WEATHER_CTRL");
            soot.WeatherClock = Weathers.AbnormalTurn + 1;
            Assert.Equal(FieldWeather.HeavyRain, soot.WeatherAt(43, 30));
            Follow(soot, flag => flag is "FLAG_SYS_WEATHER_CTRL" or "FLAG_HOENN_SOOTOPOLIS_CLASH_SEEN");
            Assert.Equal(FieldWeather.Drought, soot.WeatherAt(43, 30));
            Assert.Equal("hoenn/abnormal_weather", soot.BgmTrackAt(43, 30));
        }
        finally
        {
            Follow(soot, _ => false);
            soot.WeatherClock = 0;
        }
    }

    // ------------------------------------------------------------------ plan 21 · H9, part b: the harbour and the way on

    [Fact]
    public void LilycovesHarbourIsOpenAndItsCaptainSailsToUnovaOnceHoennsHallOfFameIsEntered()
    {
        Assert.Contains("lilycove_city_harbor", Hoenn.Index.Areas);
        Assert.Contains("LilycoveCity_Harbor", RegionDatabase.Get(RegionDatabase.Hoenn)!.Maps);
        // Lilycove's door to it is open, and the walk of the whole game comes into it
        Assert.Contains(Overworld.Warps, w => w.TargetMap == "LilycoveCity_Harbor" && !w.Shut);
        Assert.Contains(Walked.Value.Keys, m => m.Name == "LilycoveCity_Harbor");
        // The link from Hoenn is a ship from the harbour, its captain beside the ferry desk's attendant on the gangway
        var link = RegionDatabase.LinkFrom(RegionDatabase.Hoenn)!;
        Assert.Equal((RegionDatabase.Unova, Transport.Boat, "ship", "LilycoveCity_Harbor"), (link.To, link.Transport, link.VesselWord, link.DepartureMap));
        var harbour = BuiltMaps.Value["LilycoveCity_Harbor"];
        var captain = harbour.Everyone.Single(n => n.IsTransportAttendant);
        Assert.Equal((7, 10), (captain.GridX, captain.GridY));
        Assert.Equal(RegionDatabase.Get(RegionDatabase.Hoenn)!.StoryCompleteFlag, captain.ShownBy);
        Assert.True(harbour.IsWalkable(7, 11), "the captain is spoken to from the quay");
        Assert.Contains(harbour.Everyone, n => n.Key == "lilycove_harbor_attendant");
        // Emerald's ferry sailor and Mr. Briney, who stand on the attendant's own tile for the voyages of H12, are left out
        Assert.Single(harbour.Everyone, n => n.GridX == 8 && n.GridY == 10);
        // Only a Champion of Hoenn sails, and Unova is built
        var story = new PokemonPlatinumEngine.Story.StoryState();
        Assert.Equal(TravelCheck.StoryUnfinished, RegionDatabase.CheckTravel(link, story));
        story.CompleteRegion(RegionDatabase.Hoenn);
        Assert.Equal(TravelCheck.Ready, RegionDatabase.CheckTravel(link, story));
        Assert.NotNull(RegionDatabase.Get(RegionDatabase.Unova)!.ArrivalSpot);
    }

    [Fact]
    public void LatiasAndLatiosRoamEmeraldsRoutesOfHoennAlone()
    {
        // Emerald's sRoamerLocations: the twenty routes, every one an area of the world, each beside the others it names
        Assert.Equal(20, Roamers.HoennRoutes.Length);
        foreach (string route in Roamers.HoennRoutes) Assert.Contains(route, Hoenn.Index.Areas);
        Assert.True(Roamers.InHoenn("Latias") && Roamers.InHoenn("Latios"));
        Assert.False(Roamers.InSinnoh("Latias"));
        Assert.Same(Roamers.HoennRoutes, Roamers.RoutesOf("Latios"));
        foreach (string species in new[] { "Latias", "Latios" })
        {
            var state = new SpecialEncounters { PreviousPlace = "route_110" };
            int slot = Roamers.SlotOf(species)!.Value;
            var rng = new Random(7);
            Roamers.SetLoose(state, slot, rng);
            var roamer = state.Roamers[slot];
            Assert.Equal(40, roamer.Level);
            var seen = new HashSet<string>();
            for (int i = 0; i < 300; i++)
            {
                Roamers.PlayerWalkedInto(state, i % 2 == 0 ? "route_118" : "route_119", rng);
                seen.Add(Roamers.PlaceOf(roamer)!);
            }
            Assert.All(seen, place => Assert.Contains(place, Roamers.HoennRoutes));
            Assert.True(seen.Count > 8, $"{species} only went to {string.Join(", ", seen)}");
            Assert.DoesNotContain(Roamers.Routes, seen.Contains);
            Assert.DoesNotContain(Roamers.JohtoRoutes, seen.Contains);
            // Met where it is: a roamer at a place is met one time in two
            int met = 0;
            for (int i = 0; i < 200; i++) if (Roamers.MeetHere(state, Roamers.PlaceOf(roamer), rng) == slot) met++;
            Assert.InRange(met, 60, 140);
        }
    }
}
