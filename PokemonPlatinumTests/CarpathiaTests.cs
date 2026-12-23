using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Carpathia on the open world's engine (plan 46 · CP18; plan 32), as Galar and Paldea are: the region's record joined to
/// the chain after Paldea, its open map of Vatra Nucului and Route 1's first stretch described in
/// <c>Data/world3d/carpathia</c> and baked by <c>tools/OpenWorldBake</c>, its six grid rooms behind their doors, where a
/// new game there begins, the walk of the village through its doors and its navigation mesh, and the prologue's P1 to P4
/// played headless from the bedroom to the pony lent. Floors, not counts, wherever a later session builds more.
/// </summary>
public partial class CarpathiaTests
{
    private static Region Region => RegionDatabase.Get(RegionDatabase.Carpathia)!;

    private static readonly Held<OpenMap> Open = new(() => OpenRegions.Load(Region).Single());
    private static readonly Held<Func<string, Map>> Rooms = new(MapDatabase.Fresh);

    private static readonly Held<(Dictionary<Map, HashSet<(int X, int Y)>> Grid, Dictionary<string, OpenWalk> Open)> Walked = new(() =>
    {
        var open = new Dictionary<string, OpenWalk>(StringComparer.OrdinalIgnoreCase);
        var grid = WorldWalk.From(Rooms.Value, open, Region.Start!);
        return (grid, open);
    });

    // The keep's upper floors, come to by its stair from the hall below (plan 46 · CP25)
    private static readonly string[] Upstairs = { "CetateaCorbului_Keep2F", "CetateaCorbului_Keep3F", "CetateaCorbului_KeepRoof",
        // The palace's League (plan 46 · CP26): come to from its hall, room after room
        "Voioasa_PalaceNightRoom", "Voioasa_PalaceCalusRoom", "Voioasa_PalaceMeadowRoom", "Voioasa_PalaceMudRoom", "Voioasa_PalaceThroneRoom", "Voioasa_PalaceHallOfFame" };

    private static readonly string[] Areas = { "vatra_nucului", "carpathia_route_1", "carpathia_route_2", "ochisoara", "carpathia_route_3", "plaiul_soarelui", "pescarusa", "carpathia_route_14", "plaureni", "poiana_ielelor", "carpathia_route_9", "chipeana", "platoul_chipurilor", "carpathia_route_4", "coltul_vantului", "carpathia_route_5", "iezerul_fulgerului", "carpathia_route_6", "ocna_adanca", "salina_ocnei", "carpathia_route_6_west", "brumari", "pestera_ghetarului", "carpathia_route_7", "sindrilesti", "codrul_batran", "carpathia_route_8", "zugrava", "carpathia_route_11", "voioasa", "cetatea_corbului", "piatra_steagului", "carpathia_route_13", "carpathia_route_12", "fierbatoarea", "carpathia_route_15", "portile_de_arama" };

    [Fact]
    public void CarpathiaIsBuiltOnTheOpenWorldAfterPaldeaWithItsFileAStartAndRoomsOfItsOwn()
    {
        Assert.True(Region.IsBuilt);
        Assert.Equal(10, Region.Generation);
        Assert.Equal(FieldKind.Open, Region.Field);
        Assert.Equal(new[] { "Carpathia" }, Region.OpenMaps);
        Assert.Equal(new[] { "Lynkit", "Salamint", "Pelicub" }, Region.Starters);
        Assert.Equal(8, Region.BadgeNames.Count);
        Assert.Equal("Professor Lupescu", Region.Professor!.Name);
        // The rival is the hero the player isn't: Ilinca for a boy, Radu for a girl (plan 46 · decision 19)
        Assert.Equal("Ilinca", Region.RivalFor(PlayerLook.Boy));
        Assert.Equal("Radu", Region.RivalFor(PlayerLook.Girl));
        Assert.Equal("carpathia", Region.Dex);
        Assert.True(Region.HasStory);
        Assert.True(Region.HasSeasons);
        Assert.Equal(MovementDirections.Free, Region.Movement.Directions);
        Assert.Equal(CharacterKit.Grown, Region.Kit);
        // Its levels climb from Paldea's Champion (258) to the post-game's 296, under the cap of 300 (plan 46's levels)
        Assert.Equal(262, Region.Levels!.Map(2));
        Assert.Equal(286, Region.Levels!.Map(68));
        Assert.Equal(296, Region.Levels!.Map(70));
        Assert.Equal(new[] { 15, 22, 29, 35, 41, 47, 52, 57, 68 }, Region.File!.Caps);
        foreach (string name in Region.Maps)
        {
            Assert.Equal(1, RegionDatabase.All.Count(r => r.Maps.Contains(name)));
            Assert.NotNull(Rooms.Value(name));
            Assert.False(OpenRegions.IsOpenMap(name));
        }
        // Carpathia stands right after Paldea in the chain, the last of it; the ship from Paldea leaves Los Platos's
        // Pokémon Center, Paldea's harbour, once Paldea's Hall of Fame is entered, from its sailor
        var ids = RegionDatabase.All.Where(r => !r.Side).Select(r => r.Id).ToList();
        Assert.Equal(ids.IndexOf(RegionDatabase.Paldea) + 1, ids.IndexOf(RegionDatabase.Carpathia));
        Assert.Null(RegionDatabase.LinkFrom(RegionDatabase.Carpathia));
        var story = new StoryState();
        var link = RegionDatabase.LinkFrom(RegionDatabase.Paldea)!;
        Assert.Equal(RegionDatabase.Carpathia, link.To);
        Assert.Equal(TravelCheck.StoryUnfinished, RegionDatabase.CheckTravel(link, story));
        story.CompleteRegion(RegionDatabase.Paldea);
        Assert.Equal(TravelCheck.Ready, RegionDatabase.CheckTravel(link, story));
        var port = Rooms.Value(link.DepartureMap!);
        var sailor = port.Everyone.Single(n => n.IsTransportAttendant);
        Assert.Equal("PaldeaHallOfFame", sailor.ShownBy);
        Assert.True(port.IsWalkable(sailor.GridX, sailor.GridY) || port.GetNpcAt(sailor.GridX, sailor.GridY) == sailor);
        // A Champion's landing and a return are in Pescarusa's Pokémon Center on the coast, on open floor (CP19's second sitting)
        foreach (var spot in new[] { Region.ArrivalSpot!, Region.HarbourSpot! })
            Assert.True(Rooms.Value(spot.Map).IsWalkable(spot.X, spot.Y));
    }

    [Fact]
    public void TheBakeIsWhatTheDescriptionsGive()
    {
        string folder = Path.Combine(Repository.Root, "PokemonPlatinumEngine", "Data", "world3d", "carpathia");
        var description = OpenWorldBake.RegionDescription.Read(folder);
        var files = OpenWorldBake.RegionBake.Files(description);
        var differences = OpenWorldBake.RegionBake.Differences(Path.Combine(folder, "baked"), files);
        Assert.True(differences.Count == 0, "run `dotnet run --project tools/OpenWorldBake -- carpathia`:\n" + string.Join("\n", differences.Take(10)));
    }

    [Fact]
    public void TheOpenMapHasItsAreasTheirSongsAndTheirPlaces()
    {
        var map = Open.Value;
        Assert.Equal(Areas, map.Areas.Select(a => a.Key));
        foreach (var area in map.Areas) Assert.False(string.IsNullOrEmpty(area.Music), $"{area.Key} has no song");
        var others = World.LoadAll().SelectMany(w => w.Index.Areas).ToHashSet();
        Assert.DoesNotContain(Areas, others.Contains);
        Assert.All(Areas, a => Assert.Equal("Carpathia", OpenRegions.MapOfArea(a)));
        Assert.NotNull(map.Land);
        Assert.NotNull(map.Land!.Nav);
        // A door to each room (but upstairs, come to from downstairs), and each room's way out leads back through it
        Assert.Equal(Region.Maps.Where(m => m != "VatraNucului_PlayersHouse_2F" && !Upstairs.Contains(m)).OrderBy(m => m), map.Doors.Select(d => d.Room).Distinct().OrderBy(m => m));
        foreach (var door in map.Doors)
        {
            Assert.NotNull(map.Marker(door.Out));
            var room = Rooms.Value(door.Room);
            Assert.True(room.IsWalkable(door.RoomX, door.RoomY), $"{door.Name} lands on a blocked tile of {door.Room}");
            Assert.Contains(room.Warps.Where(w => w.TargetMap == "Carpathia"), way => Equals(door, map.DoorBackFrom(room.Name, way.SourceX, way.SourceY)));
        }
        // The rival stands under the walnut tree as the hero the player isn't, and the first route's Pokémon are the briefs'
        Assert.Equal("Rival:ilinca:radu", map.People.Single(p => p.Key == "rival_walnut").Look);
        var species = map.Zones.SelectMany(z => z.Slots).Select(s => s.Species).ToHashSet();
        Assert.Superset(new HashSet<string> { "Trillet", "Harciog", "Chirpet", "Buburel", "Iepurel", "Pupazel", "Cocosel" }, species);
        Assert.All(species, s => Assert.True(PokemonDatabase.Get(s)!.IsCarpathian, $"{s} is no Carpathian species"));
    }

    [Fact]
    public void ANewGameInCarpathiaBeginsInThePlayersRoomAndAChampionArrivesAtThePort()
    {
        var start = Region.Start!;
        Assert.Equal("VatraNucului_PlayersHouse_2F", start.Map);
        var bedroom = Rooms.Value(start.Map);
        Assert.True(bedroom.IsIndoors);
        Assert.True(bedroom.IsWalkable(start.X, start.Y));
        var downstairs = Rooms.Value("VatraNucului_PlayersHouse_1F");
        Assert.Contains(downstairs.NPCs, n => n.Name == "Mom" && n.IsHealingNurse);
        // A Champion lands in Pescarusa's Pokémon Center, inside its door onto the open map, and is sent out onto the quay
        // (CP19's second sitting): the same tile as a return's
        var arrival = Region.ArrivalSpot!;
        Assert.Equal("Pescarusa_PokemonCenter", arrival.Map);
        Assert.Equal(Region.HarbourSpot, arrival);
        Assert.Equal("Carpathia", Rooms.Value(arrival.Map).GetWarpAt(arrival.X, arrival.Y + 1)?.TargetMap);
        // A white-out goes home: the village has no Pokémon Center, as Cabo Poco has none
        Assert.Equal(new[] { "VatraNucului_PlayersHouse_1F", "Ochisoara_PokemonCenter", "Pescarusa_PokemonCenter", "Chipeana_PokemonCenter", "ColtulVantului_PokemonCenter", "OcnaAdanca_PokemonCenter", "Brumari_PokemonCenter", "Sindrilesti_PokemonCenter", "Voioasa_PokemonCenter", "CetateaCorbului_PokemonCenter" }, Region.File!.Spawns.Select(s => s.Room));
        Assert.Contains(Rooms.Value("Ochisoara_PokemonCenter").NPCs, n => n.IsHealingNurse);
    }

    [Fact]
    public void FromTheBedroomEveryRoomAndEveryPlaceOfTheOpenMapIsReachedOnFoot()
    {
        var (grid, open) = Walked.Value;
        foreach (string room in Region.Maps)
            Assert.True(grid.Keys.Any(m => m.Name == room), $"{room} is never reached");
        Assert.True(open.TryGetValue("Carpathia", out var walk), "the walk never came out into Carpathia");
        var map = Open.Value;
        // A marker only an effect is lit at (`effect <kind> at <marker>`, CP24's second sitting: the crescent over Miezilă's
        // head; the old forest's scene on Zugrava's wall) or the camera is sent to look at (the carved face at Porțile de
        // Aramă) is a point in the air, never a place to stand; every other marker is walked to
        var code = ScriptLibrary.Default.All.SelectMany(s => s.Code).ToList();
        var lit = code.Where(i => i.Op == Op.Effect && i.Other != "").Select(i => i.Other).ToHashSet();
        lit.UnionWith(code.Where(i => i.Op == Op.LookAt && i.Name == "portile_face").Select(i => i.Name));
        var named = code.Where(i => i.Op != Op.Effect && !(i.Op == Op.LookAt && i.Name == "portile_face")).SelectMany(i => new[] { i.Name, i.Other }).ToHashSet();
        var effectOnly = lit.Where(m => !named.Contains(m)).ToHashSet();
        Assert.Equal(new[] { "forest_scene", "miezila_crescent", "miezila_glimpse_crescent", "portile_face" }, effectOnly.Order());
        Assert.Empty(walk!.Unreached(map.Markers.Where(m => !effectOnly.Contains(m.Name))).Select(m => m.Name));
        foreach (var trigger in map.Triggers)
        {
            var at = trigger.Shape.Base;
            (double Y, int Triangle)? ground;
            lock (OpenRegions.Reading) ground = map.Ground.Footing(at.MetresX, at.MetresZ, trigger.Shape.Max.MetresY, trigger.Shape.Min.MetresY, walkableOnly: true);
            Assert.True(ground != null, $"the trigger {trigger.Name} has no ground in it");
            Assert.True(walk.Reaches(OpenPos.FromMetres(at.MetresX, ground!.Value.Y, at.MetresZ)), $"the trigger {trigger.Name} can't be come to");
        }
        foreach (var person in map.People)
            Assert.True(walk.Reaches(person.Home), $"{person.Key} stands where nobody can come");
        // The hill farm's yard is come to up its track; the hills at the region's present edges never are: the west woods'
        // rise, the hills before the gorge and west of Route 1, the narrows' bend and the far bank's bluffs over the Red
        // River (the walk swims, as WorldWalk.Open grants, so the great river along the south is no edge of the walk's)
        Assert.True(walk.Reaches(OpenPos.FromMetres(-430, 9.5, 566)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-500, 11, 640)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-430, 14, 370)));
        // (CP18's second sitting) the narrows lead on up the Red Gorge to Ochișoara and up Route 3 to the observatory; the
        // ridge's walls either side of the gorge and round the plateau's basin are never climbed
        Assert.True(walk.Reaches(OpenPos.FromMetres(-350, 32, -118)));
        Assert.True(walk.Reaches(OpenPos.FromMetres(-110, 70, 62)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-420, 64, 200)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-260, 64, 200)));
        Assert.False(walk.Reaches(OpenPos.FromMetres(-192, 10, 625)));
    }

    [Fact]
    public void TheProloguePlaysFromTheBedroomToTheCountryOpenHeadless()
    {
        var story = new StoryState();
        var party = new Party();
        var bag = new Inventory();
        var library = ScriptLibrary.Default;
        var open = OpenRegions.Load(Region).Single();
        HeadlessScriptHost Play(string file, string script, string? room = null)
        {
            var host = new HeadlessScriptHost(story, party, bag)
            {
                Map = room != null ? Rooms.Value(room) : null,
                OpenMap = room == null ? open : null,
                OpenMapNamed = name => name == open.Name ? open : null,
                Region = RegionDatabase.Carpathia
            };
            var runner = new ScriptRunner(library, host);
            runner.Start(library.Find(script, file)!, null);
            runner.RunToEnd();
            Assert.Empty(host.Problems);
            return host;
        }
        string? Next() => Objectives.Current(story, RegionDatabase.Carpathia)?.Name;

        StoryMigration.BeginNewGame(story, library);
        Assert.Equal("carpathiaDownstairs", Next());
        Assert.True(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_WALNUT"));
        Assert.False(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_FLOAREA"));
        // P1: Mom on the evening of the tales
        Play("VatraNucului_PlayersHouse_1F", "OnEnter", "VatraNucului_PlayersHouse_1F");
        Assert.Equal(1, story.Var("VAR_CARPATHIA_STORY"));
        Assert.Equal("carpathiaChest", Next());
        // P1 and P2: the tales and the painted chest at Bunica Floarea's
        Play("VatraNucului_FloareasHouse", "OnEnter", "VatraNucului_FloareasHouse");
        Assert.Equal(2, story.Var("VAR_CARPATHIA_STORY"));
        Assert.Single(party.Members);
        Assert.Contains(party.Members[0].Species.Name, Region.Starters);
        Assert.True(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_FLOAREA"));
        Assert.False(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_WALNUT"));
        Assert.Equal("carpathiaWalnut", Next());
        // P3: the battle under the walnut tree, and home to sleep
        var walnut = Play("vatra_nucului", "UnderTheWalnut");
        Assert.Equal(3, story.Var("VAR_CARPATHIA_STORY"));
        Assert.True(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_WALNUT"));
        Assert.False(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_FARM"));
        Assert.Equal("carpathiaMorning", Next());
        // The next morning downstairs, and P4: the pony at the hill farm
        Play("VatraNucului_PlayersHouse_1F", "OnEnter", "VatraNucului_PlayersHouse_1F");
        Assert.Equal(4, story.Var("VAR_CARPATHIA_STORY"));
        Assert.Equal("carpathiaFarm", Next());
        Play("vatra_nucului", "ThePony");
        Assert.Equal(5, story.Var("VAR_CARPATHIA_STORY"));
        Assert.True(story.Has("FLAG_CARPATHIA_PONY_LENT"));
        Assert.True(story.Has("FLAG_CARPATHIA_HIDE_RIVAL_FARM"));
        Assert.Equal("carpathiaGorge", Next());
        // (CP18's second sitting) P5: Doina's lab, the Pokédex, the Book of Tales, the Sânziene's tale and the phone; then
        // Mara's catching lesson in the forecourt and five Poké Balls
        Play("Ochisoara_DoinasLab", "OnEnter", "Ochisoara_DoinasLab");
        Assert.Equal(6, story.Var("VAR_CARPATHIA_STORY"));
        Assert.True(story.Has("FLAG_HAS_POKEDEX"));
        Assert.True(story.Has(TaleTable.FlagOf("sanziene")));
        Assert.True(story.Has(TravelPhone.Flag));
        Assert.True(bag.GetQuantity(ItemDatabase.Get("Book of Tales")!) > 0);
        Assert.Equal("carpathiaLesson", Next());
        Play("ochisoara", "CatchingLesson");
        Assert.Equal(7, story.Var("VAR_CARPATHIA_STORY"));
        Assert.Equal(5, bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        Assert.Equal("carpathiaObservatory", Next());
        // P6: Ilie's observatory, the bear mask's pattern and the kit; P7: Costel's map at the door
        Play("PlaiulSoarelui_Observatory", "OnEnter", "PlaiulSoarelui_Observatory");
        Assert.Equal(8, story.Var("VAR_CARPATHIA_STORY"));
        Assert.Equal("carpathiaMap", Next());
        Play("plaiul_soarelui", "TheCountryOpens");
        Assert.Equal(9, story.Var("VAR_CARPATHIA_STORY"));
        Assert.All(PhoneBook.Of(RegionDatabase.Carpathia), c => Assert.True(story.Has(Pokegear.ContactFlag(c.Id)), c.Id));
        Assert.Equal("carpathiaFirstBadge", Next());
    }

    [Fact]
    public void TheRivalTakesTheStarterStrongAgainstThePlayers()
    {
        // The rival's first teams (world/carpathia/trainers.json): the one the chapters' P2 has the rival take, at level 5
        foreach (var (id, species) in new[] { ("carpathia_rival_1a", "Salamint"), ("carpathia_rival_1b", "Pelicub"), ("carpathia_rival_1c", "Lynkit") })
        {
            var record = TrainerDatabase.Get(id, Region.Folder)!;
            Assert.True(TrainerDatabase.IsRival(record.Class));
            Assert.Equal(species, Assert.Single(record.Party).Species);
            Assert.Equal(5, record.Party[0].Level);
        }
    }

    [Fact]
    public void EveryOpenSceneOfTheProloguePlayedAndSkippedLeavesTheSame()
    {
        foreach (var (file, script, story) in new[] { ("vatra_nucului", "UnderTheWalnut", 2), ("vatra_nucului", "ThePony", 4), ("ochisoara", "CatchingLesson", 6), ("plaiul_soarelui", "TheCountryOpens", 8) })
        {
            var ends = new List<string>();
            foreach (bool hurry in new[] { false, true })
            {
                var host = new HeadlessScriptHost { Region = RegionDatabase.Carpathia, OpenMap = Open.Value, OpenMapNamed = n => n == "Carpathia" ? Open.Value : null };
                StoryMigration.BeginNewGame(host.Story, ScriptLibrary.Default);
                host.Story.SetVar("VAR_CARPATHIA_STORY", story);
                if (story >= 2) { host.Story.Unset("FLAG_CARPATHIA_HIDE_RIVAL_WALNUT"); host.Story.Unset("FLAG_CARPATHIA_HIDE_DOINA_WALNUT"); }
                if (story >= 3) host.Story.Unset("FLAG_CARPATHIA_HIDE_RIVAL_FARM");
                host.Party.Add(new Pokemon(PokemonDatabase.Get("Lynkit")!, 5, new Random(0)));
                var runner = new ScriptRunner(ScriptLibrary.Default, host) { Impatient = hurry };
                runner.Start(ScriptLibrary.Default.Find(script, file)!, null);
                runner.RunToEnd();
                Assert.Empty(host.Problems);
                Assert.True(host.Story.Var("VAR_CARPATHIA_STORY") > story, $"{file}.{script} left the story where it was");
                ends.Add(System.Text.Json.JsonSerializer.Serialize(host.Story.Snapshot()) + "|" + string.Join(",", host.Party.Members.Select(p => p.Species.Name))
                    + "|" + string.Join(",", host.OnMarker.OrderBy(m => m.Key).Select(m => m.Key + "=" + m.Value)));
            }
            Assert.True(ends[0] == ends[1], $"{file}.{script} skipped leaves otherwise than played:\n{ends[0]}\n{ends[1]}");
        }
    }
}
