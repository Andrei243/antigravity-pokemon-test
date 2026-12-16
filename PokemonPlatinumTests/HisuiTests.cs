using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// Hisui, a side region off Sinnoh (plan 23 · Z17; decision 3, the user's word of 2026-11-07 "build it"): its record and
/// its branch off the chain, the world files the drawings of <c>tools/MapDraw/hisui</c> make, Jubilife Village and
/// Prelude Beach built from them, their rooms, where a new game there begins and a Champion lands, the way in through
/// Celestic Town's ruins and back by the stone on the beach, and the first chapter played headless from the professor on
/// the beach to a night in the quarters. Floors, not counts, wherever a later session draws more.
/// </summary>
public class HisuiTests
{
    private static readonly Lazy<World> LoadedWorld = new(() => World.LoadAll().Single(w => w.Index.Region == "Hisui"));
    private static readonly Lazy<Dictionary<string, Map>> BuiltMaps = new(() => LoadedWorld.Value.BuildMaps().ToDictionary(m => m.Name));
    private static readonly Lazy<Dictionary<Map, HashSet<(int X, int Y)>>> Walked =
        new(() => WorldWalk.From(MapNamed, RegionDatabase.Get(RegionDatabase.Hisui)!.Start!));

    private static World Hisui => LoadedWorld.Value;
    private static Region Region => RegionDatabase.Get(RegionDatabase.Hisui)!;
    private static Map Overworld => BuiltMaps.Value["JubilifeVillage"];

    private static readonly Lazy<Func<string, Map>> Rooms = new(MapDatabase.Fresh);
    private static Map MapNamed(string name) => BuiltMaps.Value.TryGetValue(name, out var map) ? map : Rooms.Value(name);

    private static readonly string[] Areas = { "jubilife_village", "prelude_beach", "obsidian_fieldlands", "obsidian_base_camp", "crimson_mirelands", "crimson_base_camp", "obsidian_grandtree", "crimson_brava", "cobalt_coastlands", "cobalt_base_camp", "cobalt_firespit", "coronet_highlands", "coronet_base_camp", "coronet_plaza", "coronet_temple", "alabaster_icelands", "alabaster_base_camp", "alabaster_icepeak" };

    [Fact]
    public void HisuiIsASideRegionBuiltWithItsFileAStartAndMapsOfItsOwn()
    {
        Assert.True(Region.IsBuilt);
        Assert.True(Region.Side);
        Assert.Equal(8, Region.Generation);
        Assert.Equal(new[] { "Rowlet", "Cyndaquil", "Oshawott" }, Region.Starters);
        Assert.Empty(Region.BadgeNames);
        Assert.Equal("Prof. Laventon", Region.Professor!.Name);
        Assert.Equal("hisui", Region.Dex);
        Assert.Equal(242, SpeciesSources.DexOf(RegionDatabase.Hisui).Count);
        Assert.True(Region.HasStory);
        Assert.Equal("JubilifeVillage", Region.OverworldMap);
        Assert.Equal(62, Region.Levels!.Map(2));
        Assert.Null(LevelCaps.TableOf(RegionDatabase.Hisui));
        foreach (string name in Region.Maps)
        {
            Assert.Equal(1, RegionDatabase.All.Count(r => r.Maps.Contains(name)));
            Assert.NotNull(MapNamed(name));
        }
    }

    [Fact]
    public void TheBranchLeavesSinnohAfterItsHallOfFameAndIsNoStepOfTheJourney()
    {
        var branch = Assert.Single(RegionDatabase.SideLinksFrom(RegionDatabase.Sinnoh));
        Assert.Equal(LinkKind.Side, branch.Kind);
        Assert.Equal(RegionDatabase.Hisui, branch.To);
        Assert.Same(branch, RegionDatabase.SideLinkInto(RegionDatabase.Hisui));
        Assert.Equal("CelesticTownCave", branch.DepartureMap);
        Assert.Contains(branch.DepartureMap, RegionDatabase.Get(RegionDatabase.Sinnoh)!.Maps);
        // The chain goes on from Sinnoh to Kanto as before, and nothing goes on from Hisui
        Assert.Equal(RegionDatabase.Kanto, RegionDatabase.LinkFrom(RegionDatabase.Sinnoh)!.To);
        Assert.Null(RegionDatabase.LinkFrom(RegionDatabase.Hisui));
        Assert.Empty(RegionDatabase.SideLinksFrom(RegionDatabase.Hisui));

        var story = new StoryState();
        Assert.Equal(TravelCheck.StoryUnfinished, RegionDatabase.CheckTravel(branch, story));
        story.CompleteRegion(RegionDatabase.Sinnoh);
        Assert.Equal(TravelCheck.Ready, RegionDatabase.CheckTravel(branch, story));

        // No harbour sails to it, even once entered; Fly neither lands there nor leaves it for another region
        story.EnterRegion(RegionDatabase.Hisui);
        story.EnterRegion(RegionDatabase.Kanto);
        foreach (var region in RegionDatabase.All.Where(r => r.IsBuilt))
            Assert.DoesNotContain(RegionDatabase.LinksFrom(region, story), w => w.To == RegionDatabase.Hisui);
        var sinnoh = RegionDatabase.Get(RegionDatabase.Sinnoh)!;
        Assert.False(Crossing.CanFly(sinnoh, Region, story, new[] { "hisui", "extended-sinnoh" }));
        Assert.False(Crossing.CanFly(Region, sinnoh, story, new[] { "hisui", "extended-sinnoh" }));
        // Its Hall of Fame moves no other region's rematches (it is off the chain)
        story.CompleteRegion(RegionDatabase.Hisui);
        Assert.Equal(RegionDatabase.Sinnoh, RematchLevels.Furthest(story)!.Id);
    }

    [Fact]
    public void TheWorldFilesAreWhatTheDrawingsGive()
    {
        string root = MapDraw.Repository.Root();
        var files = MapDraw.Repository.Files(Path.Combine(root, "tools", "MapDraw", "hisui"), Path.Combine(root, "PokemonPlatinumEngine", "Data", "world", "hisui"));
        foreach (var (path, text) in files)
        {
            Assert.True(File.Exists(path), $"{path} is missing: run `dotnet run --project tools/MapDraw -- hisui`");
            Assert.True(File.ReadAllText(path).Replace("\r\n", "\n") == text, $"{path} is not what the drawings give: run `dotnet run --project tools/MapDraw -- hisui`");
        }
        Assert.Empty(MapDraw.Repository.Stale(Path.Combine(root, "PokemonPlatinumEngine", "Data", "world", "hisui"), files));
    }

    [Fact]
    public void TheVillageAndTheBeachAreOpenWithTheirSongsHousesAndOwnKeys()
    {
        Assert.Equal(Areas, Hisui.Index.Areas.Take(Areas.Length));
        foreach (string key in Areas)
        {
            Assert.NotNull(Hisui.Area(key));
            Assert.False(string.IsNullOrEmpty(Hisui.Overlay(key)?.BgmTrack), $"{key} has no song");
            Assert.Equal(Architecture.Hisuian, Hisui.Overlay(key)!.Architecture);
        }
        var others = World.LoadAll().Where(w => w.Index.Region != "Hisui").SelectMany(w => w.Index.Areas).ToHashSet();
        Assert.DoesNotContain(Hisui.Index.Areas, others.Contains);
        Assert.True(Overworld.PlacedBuildings.Count >= 7, "the houses are found at their doors");
        // The pastures' keeper opens the boxes, and Galaxy Hall's medic heals
        Assert.Contains(Overworld.Everyone, n => n.Script == "Pastures");
        Assert.Contains(MapNamed("JubilifeVillage_GalaxyHall").Everyone, n => n.IsHealingNurse);
        Assert.Contains(MapNamed("JubilifeVillage_GeneralStore").Everyone, n => n.IsPokeMartClerk);
    }

    [Fact]
    public void ANewGameInHisuiBeginsOnPreludeBeachAndAReturnArrivesBeforeGalaxyHall()
    {
        var start = Region.Start!;
        Assert.Equal("JubilifeVillage", start.Map);
        Assert.Equal("prelude_beach", Overworld.AreaAt(start.X, start.Y)?.Key);
        Assert.True(Overworld.IsWalkable(start.X, start.Y));
        // The stone the player wakes beside is read from the tile north of it, the way back
        Assert.False(Overworld.IsWalkable(start.X, start.Y - 1));

        var arrival = Region.ArrivalSpot!;
        Assert.Equal("JubilifeVillage", arrival.Map);
        Assert.True(Overworld.IsWalkable(arrival.X, arrival.Y));
        Assert.Equal("JubilifeVillage_GalaxyHall", Overworld.GetWarpAt(arrival.X, arrival.Y - 1)?.TargetMap);
        foreach (var spawn in Region.File!.Spawns)
        {
            Assert.True(Overworld.IsWalkable(spawn.X, spawn.Y), $"spawn {spawn.Id} stands on a blocked tile");
            Assert.Equal(spawn.Room, Overworld.GetWarpAt(spawn.X, spawn.Y - 1)?.TargetMap);
        }
    }

    [Fact]
    public void FromTheBeachEveryRoomAndTheVillageAreReachedOnFoot()
    {
        var walked = Walked.Value;
        foreach (string key in Areas)
            Assert.True(walked.Any(p => p.Value.Any(t => p.Key.AreaAt(t.X, t.Y)?.Key == key)), $"{key} is never reached");
        foreach (string room in Region.Maps.Where(m => m != "JubilifeVillage"))
            Assert.True(walked.Keys.Any(m => m.Name == room), $"{room} is never reached");
    }

    [Fact]
    public void AChampionCrossesThroughTheRuinsPaintingAndComesBackByTheStone()
    {
        var story = new StoryState();
        var party = new Party();
        party.Add(new Pokemon(PokemonDatabase.Get("Torterra")!, 62));
        story.Set("FLAG_EXAMINED_CELESTIC_TOWN_CAVE_PAINTING");
        var library = ScriptLibrary.Default;

        // Before Sinnoh's Hall of Fame the painting is only a painting
        var host = new HeadlessScriptHost(story, party, new Inventory()) { Region = RegionDatabase.Sinnoh, BeganInRegion = RegionDatabase.Sinnoh };
        Run(library, host, "celestic_town_cave", "Painting");
        Assert.Empty(host.Crossings);

        // After it, the light at its heart takes the whole team to Prelude Beach, with Hisui's story begun
        story.CompleteRegion(RegionDatabase.Sinnoh);
        Run(library, host, "celestic_town_cave", "Painting");
        Assert.Equal(new[] { RegionDatabase.Hisui }, host.Crossings);
        Assert.Equal(RegionDatabase.Hisui, host.Region);
        Assert.Equal((48, 77), host.PlayerTile);
        Assert.True(story.Has("FLAG_HISUI_STORY_BEGUN"));
        Assert.True(story.Has("FLAG_HISUI_HIDE_BEACH_ROWLET"));
        Assert.True(story.HasEntered(RegionDatabase.Hisui));
        Assert.Single(party.Members);

        // The stone on the beach brings a Champion back to the painting
        Run(library, host, "prelude_beach", "Stone");
        Assert.Equal(new[] { RegionDatabase.Hisui, RegionDatabase.Sinnoh }, host.Crossings);
        Assert.Equal((9, 3), host.PlayerTile);

        // Once the story there has reached the village, the painting lands the player before Galaxy Hall
        story.SetVar("VAR_HISUI_STORY", 3);
        Run(library, host, "celestic_town_cave", "Painting");
        Assert.Equal(Region.ArrivalSpot!.X, host.PlayerTile.X);
        Assert.Equal(Region.ArrivalSpot!.Y, host.PlayerTile.Y);
    }

    [Fact]
    public void AGameBegunInHisuiFindsNoWayOutByTheStone()
    {
        var story = new StoryState();
        var host = new HeadlessScriptHost(story, new Party(), new Inventory()) { Region = RegionDatabase.Hisui };
        Run(ScriptLibrary.Default, host, "prelude_beach", "Stone");
        Assert.Empty(host.Crossings);
        Assert.Empty(host.Asked);
    }

    [Fact]
    public void TheFirstChapterRunsFromTheBeachToANightInTheQuartersHeadless()
    {
        var story = new StoryState();
        var party = new Party();
        var bag = new Inventory();
        var library = ScriptLibrary.Default;
        void Play(string file, string script, Map map)
        {
            var host = new HeadlessScriptHost(story, party, bag) { Map = map, Region = RegionDatabase.Hisui };
            Run(library, host, file, script);
        }
        string? Next() => Objectives.Current(story, RegionDatabase.Hisui)?.Name;

        Play("common", "HisuiNewGame", Overworld);
        Assert.Equal("hisuiLaventon", Next());
        Assert.False(story.Has("FLAG_HISUI_HIDE_LAVENTON_BEACH"));
        Play("prelude_beach", "Laventon", Overworld);
        Assert.Equal(1, story.Var("VAR_HISUI_STORY"));
        Assert.False(story.Has("FLAG_HISUI_HIDE_BEACH_ROWLET"));
        Assert.Equal("hisuiGather", Next());
        Play("prelude_beach", "Rowlet", Overworld);
        Play("prelude_beach", "Cyndaquil", Overworld);
        Assert.Equal(1, story.Var("VAR_HISUI_STORY"));
        Play("prelude_beach", "Oshawott", Overworld);
        Assert.Equal(2, story.Var("VAR_HISUI_STORY"));
        Assert.True(story.Has("FLAG_HISUI_HIDE_BEACH_OSHAWOTT"));
        Assert.Equal("hisuiPartner", Next());
        Play("prelude_beach", "Laventon", Overworld);
        Assert.Equal(3, story.Var("VAR_HISUI_STORY"));
        Assert.Single(party.Members);
        Assert.Contains(party.Members[0].Species.Name, Region.Starters);
        Assert.Equal(5, bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        Assert.True(story.Has("FLAG_HISUI_HIDE_LAVENTON_BEACH"));
        Assert.False(story.Has("FLAG_HISUI_HIDE_LAVENTON_VILLAGE"));
        Assert.Equal("hisuiVillage", Next());
        Play("jubilife_village", "Welcome", Overworld);
        Assert.Equal(4, story.Var("VAR_HISUI_STORY"));
        Assert.Equal("hisuiWallflower", Next());
        Play("JubilifeVillage_Wallflower", "OnEnter", MapNamed("JubilifeVillage_Wallflower"));
        Assert.Equal(5, story.Var("VAR_HISUI_STORY"));
        Assert.False(story.Has("FLAG_HISUI_HIDE_CYLLENE_HALL"));
        Assert.True(story.Has("FLAG_HISUI_HIDE_CYLLENE_WALLFLOWER"));
        Assert.Equal("hisuiHall", Next());
        Play("JubilifeVillage_GalaxyHall", "OnEnter", MapNamed("JubilifeVillage_GalaxyHall"));
        Assert.Equal(6, story.Var("VAR_HISUI_STORY"));
        Assert.True(story.Has("FLAG_HAS_POKEDEX"));
        Assert.Equal("hisuiQuarters", Next());
        Play("JubilifeVillage_Quarters", "OnEnter", MapNamed("JubilifeVillage_Quarters"));
        Assert.Equal(7, story.Var("VAR_HISUI_STORY"));
        Assert.Equal("hisuiTrial", Next());
        // Plan 23 · Z18: the front gate's guards see the player through to the Fieldlands Camp, where the trial is set
        var fieldlands = BuiltMaps.Value["ObsidianFieldlands"];
        var gate = new HeadlessScriptHost(story, party, bag) { Map = Overworld, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        Run(library, gate, "jubilife_village", "FrontGate");
        Assert.Equal("ObsidianFieldlands", gate.Map.Name);
        int balls = bag.GetQuantity(ItemDatabase.Get("Poké Ball")!);
        Play("obsidian_base_camp", "OnEnter", fieldlands);
        Assert.Equal(8, story.Var("VAR_HISUI_STORY"));
        Assert.Equal(balls + 10, bag.GetQuantity(ItemDatabase.Get("Poké Ball")!));
        Assert.Equal("hisuiCatch", Next());
        // Two caught from the field are not yet the trial; three are
        var camp = new HeadlessScriptHost(story, party, bag) { Map = fieldlands, Region = RegionDatabase.Hisui, FieldCaught = 2 };
        Run(library, camp, "obsidian_base_camp", "Laventon");
        Assert.Equal(8, story.Var("VAR_HISUI_STORY"));
        camp.FieldCaught = 3;
        Run(library, camp, "obsidian_base_camp", "Laventon");
        Assert.Equal(9, story.Var("VAR_HISUI_STORY"));
        Assert.True(story.Has("FLAG_HISUI_SURVEY_CORPS"));
        Assert.Equal(5, bag.GetQuantity(ItemDatabase.Get("Feather Ball")!));
        Assert.Equal("hisuiMirelandsWord", Next());
        // Plan 23 · Z18, second part: the professor's word of the Crimson Mirelands opens them; the gate's guards then see
        // the player to either camp, the Mirelands Camp's first arrival reaches it, and the two wardens go between the camps
        Run(library, camp, "obsidian_base_camp", "Laventon");
        Assert.True(story.Has("FLAG_HISUI_MIRELANDS_OPEN"));
        Assert.Equal("hisuiMirelands", Next());
        var mirelands = BuiltMaps.Value["CrimsonMirelands"];
        var gate2 = new HeadlessScriptHost(story, party, bag) { Map = Overworld, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        gate2.Answers.Enqueue(1);
        Run(library, gate2, "jubilife_village", "FrontGate");
        Assert.Equal("CrimsonMirelands", gate2.Map.Name);
        Assert.Equal("crimson_base_camp", mirelands.AreaAt(gate2.PlayerTile.X, gate2.PlayerTile.Y)?.Key);
        Play("crimson_base_camp", "OnEnter", mirelands);
        Assert.True(story.Has("FLAG_HISUI_CAMP_CRIMSON"));
        Assert.Equal("hisuiExplore", Next());
        Assert.Equal(999, Objectives.Find("hisuiExplore")!.Id);
        var warden = new HeadlessScriptHost(story, party, bag) { Map = mirelands, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        warden.Answers.Enqueue(1);
        Run(library, warden, "crimson_base_camp", "Warden");
        Assert.Equal("ObsidianFieldlands", warden.Map.Name);
        warden.Answers.Enqueue(1);
        Run(library, warden, "obsidian_base_camp", "Warden");
        Assert.Equal("CrimsonMirelands", warden.Map.Name);
        warden.Answers.Enqueue(0);
        Run(library, warden, "crimson_base_camp", "Warden");
        Assert.Equal("JubilifeVillage", warden.Map.Name);
        // Plan 23 · Z19: the professor's word of the Noble Kleavor waits for the Survey Corps' rank 2, read from the research
        var professor = new HeadlessScriptHost(story, party, bag) { Map = fieldlands, Region = RegionDatabase.Hisui, HisuiRank = 1 };
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.False(story.Has("FLAG_HISUI_KLEAVOR_WORD"));
        professor.HisuiRank = 2;
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.True(story.Has("FLAG_HISUI_KLEAVOR_WORD"));
        Assert.Equal("hisuiKleavor", Next());
        // Kleavor's warden lets the player try, the fight is begun, and its calmed end gives the Black Augurite and hides it
        Assert.Equal("obsidian_grandtree", fieldlands.AreaAt(18, 6)?.Key);
        Assert.Contains(fieldlands.NPCs, n => n.Species == "Kleavor");
        var arena = new HeadlessScriptHost(story, party, bag) { Map = fieldlands, Region = RegionDatabase.Hisui };
        arena.Answers.Enqueue(0);
        Run(library, arena, "obsidian_grandtree", "Warden");
        Assert.Equal(new[] { "Kleavor" }, arena.NobleFights);
        Run(library, arena, "obsidian_grandtree", "DrivenBack");
        Assert.False(story.Has("FLAG_HISUI_KLEAVOR_CALMED"));
        Run(library, arena, "obsidian_grandtree", "Calmed");
        Assert.True(story.Has("FLAG_HISUI_KLEAVOR_CALMED"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Black Augurite")!));
        Assert.Equal("hisuiLilligantWord", Next());
        // Plan 23 · Z20: the Mirelands Camp's scout hands over a Peat Block once
        var scout = new HeadlessScriptHost(story, party, bag) { Map = mirelands, Region = RegionDatabase.Hisui };
        Run(library, scout, "crimson_base_camp", "Scout");
        Run(library, scout, "crimson_base_camp", "Scout");
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Peat Block")!));
        // The professor's word of the Noble Lilligant waits for rank 3; its warden in the Brava Arena lets the player try,
        // and its calmed end gives a Sun Stone and hides it
        professor.HisuiRank = 2;
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.False(story.Has("FLAG_HISUI_LILLIGANT_WORD"));
        professor.HisuiRank = 3;
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.True(story.Has("FLAG_HISUI_LILLIGANT_WORD"));
        Assert.Equal("hisuiLilligant", Next());
        Assert.Equal("crimson_brava", mirelands.AreaAt(17, 5)?.Key);
        Assert.Contains(mirelands.NPCs, n => n.Species == "Lilligant-Hisui");
        var brava = new HeadlessScriptHost(story, party, bag) { Map = mirelands, Region = RegionDatabase.Hisui };
        brava.Answers.Enqueue(0);
        Run(library, brava, "crimson_brava", "Warden");
        Assert.Equal(new[] { "Lilligant-Hisui" }, brava.NobleFights);
        Run(library, brava, "crimson_brava", "Calmed");
        Assert.True(story.Has("FLAG_HISUI_LILLIGANT_CALMED"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Sun Stone")!));
        Assert.Equal("hisuiCoastlandsWord", Next());
        // The word of the Cobalt Coastlands waits for rank 4; the gate's guards then see the player there, the Coastlands
        // Camp's first arrival reaches it, and every warden goes between the three camps
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.False(story.Has("FLAG_HISUI_COASTLANDS_OPEN"));
        professor.HisuiRank = 4;
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.True(story.Has("FLAG_HISUI_COASTLANDS_OPEN"));
        Assert.Equal("hisuiCoastlands", Next());
        var coastlands = BuiltMaps.Value["CobaltCoastlands"];
        var gate3 = new HeadlessScriptHost(story, party, bag) { Map = Overworld, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        gate3.Answers.Enqueue(2);
        Run(library, gate3, "jubilife_village", "FrontGate");
        Assert.Equal("CobaltCoastlands", gate3.Map.Name);
        Assert.Equal("cobalt_base_camp", coastlands.AreaAt(gate3.PlayerTile.X, gate3.PlayerTile.Y)?.Key);
        Play("cobalt_base_camp", "OnEnter", coastlands);
        Assert.True(story.Has("FLAG_HISUI_CAMP_COBALT"));
        Assert.Equal("hisuiArcanine", Next());
        var travel = new HeadlessScriptHost(story, party, bag) { Map = coastlands, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        travel.Answers.Enqueue(1);
        Run(library, travel, "cobalt_base_camp", "Warden");
        Assert.Equal("ObsidianFieldlands", travel.Map.Name);
        travel.Answers.Enqueue(2);
        Run(library, travel, "obsidian_base_camp", "Warden");
        Assert.Equal("CobaltCoastlands", travel.Map.Name);
        travel.Answers.Enqueue(2);
        Run(library, travel, "cobalt_base_camp", "Warden");
        Assert.Equal("CrimsonMirelands", travel.Map.Name);
        travel.Answers.Enqueue(2);
        Run(library, travel, "crimson_base_camp", "Warden");
        Assert.Equal("CobaltCoastlands", travel.Map.Name);
        // Arcanine on Firespit Island: its warden lets the player try, and its calmed end gives a Fire Stone and hides it
        Assert.Equal("cobalt_firespit", coastlands.AreaAt(85, 15)?.Key);
        Assert.Contains(coastlands.NPCs, n => n.Species == "Arcanine-Hisui");
        var firespit = new HeadlessScriptHost(story, party, bag) { Map = coastlands, Region = RegionDatabase.Hisui };
        firespit.Answers.Enqueue(0);
        Run(library, firespit, "cobalt_firespit", "Warden");
        Assert.Equal(new[] { "Arcanine-Hisui" }, firespit.NobleFights);
        Run(library, firespit, "cobalt_firespit", "Calmed");
        Assert.True(story.Has("FLAG_HISUI_ARCANINE_CALMED"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Fire Stone")!));
        Assert.Equal("hisuiHighlandsWord", Next());
        // Plan 23 · Z20, second part: the word of the Coronet Highlands waits for rank 5; the gate sees the player there, the
        // Highlands Camp's first arrival reaches it, and Electrode's warden lets the player try, calmed for a Leaf Stone
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.False(story.Has("FLAG_HISUI_HIGHLANDS_OPEN"));
        professor.HisuiRank = 5;
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.True(story.Has("FLAG_HISUI_HIGHLANDS_OPEN"));
        Assert.Equal("hisuiHighlands", Next());
        var highlands = BuiltMaps.Value["CoronetHighlands"];
        var gate4 = new HeadlessScriptHost(story, party, bag) { Map = Overworld, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        gate4.Answers.Enqueue(3);
        Run(library, gate4, "jubilife_village", "FrontGate");
        Assert.Equal("CoronetHighlands", gate4.Map.Name);
        Assert.Equal("coronet_base_camp", highlands.AreaAt(gate4.PlayerTile.X, gate4.PlayerTile.Y)?.Key);
        Play("coronet_base_camp", "OnEnter", highlands);
        Assert.True(story.Has("FLAG_HISUI_CAMP_CORONET"));
        Assert.Equal("hisuiElectrode", Next());
        Assert.Equal("coronet_plaza", highlands.AreaAt(17, 5)?.Key);
        Assert.Contains(highlands.NPCs, n => n.Species == "Electrode-Hisui");
        var plaza = new HeadlessScriptHost(story, party, bag) { Map = highlands, Region = RegionDatabase.Hisui };
        plaza.Answers.Enqueue(0);
        Run(library, plaza, "coronet_plaza", "Warden");
        Assert.Equal(new[] { "Electrode-Hisui" }, plaza.NobleFights);
        Run(library, plaza, "coronet_plaza", "Calmed");
        Assert.True(story.Has("FLAG_HISUI_ELECTRODE_CALMED"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Leaf Stone")!));
        Assert.Equal("hisuiIcelandsWord", Next());
        // The Alabaster Icelands at rank 6, their camp, Avalugg calmed for a Razor Claw, and every warden between all five camps
        professor.HisuiRank = 6;
        Run(library, professor, "obsidian_base_camp", "Laventon");
        Assert.True(story.Has("FLAG_HISUI_ICELANDS_OPEN"));
        Assert.Equal("hisuiIcelands", Next());
        var icelands = BuiltMaps.Value["AlabasterIcelands"];
        var gate5 = new HeadlessScriptHost(story, party, bag) { Map = Overworld, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        gate5.Answers.Enqueue(4);
        Run(library, gate5, "jubilife_village", "FrontGate");
        Assert.Equal("AlabasterIcelands", gate5.Map.Name);
        Assert.Equal("alabaster_base_camp", icelands.AreaAt(gate5.PlayerTile.X, gate5.PlayerTile.Y)?.Key);
        Play("alabaster_base_camp", "OnEnter", icelands);
        Assert.True(story.Has("FLAG_HISUI_CAMP_ALABASTER"));
        Assert.Equal("hisuiAvalugg", Next());
        var camps = new HeadlessScriptHost(story, party, bag) { Map = icelands, Region = RegionDatabase.Hisui, MapNamed = MapNamed };
        foreach (var (file, answer, to) in new[] { ("alabaster_base_camp", 4, "CoronetHighlands"), ("coronet_base_camp", 4, "AlabasterIcelands"),
                     ("alabaster_base_camp", 1, "ObsidianFieldlands"), ("obsidian_base_camp", 4, "AlabasterIcelands"), ("alabaster_base_camp", 2, "CrimsonMirelands"),
                     ("crimson_base_camp", 3, "CoronetHighlands"), ("coronet_base_camp", 3, "CobaltCoastlands"), ("cobalt_base_camp", 4, "AlabasterIcelands") })
        {
            camps.Answers.Enqueue(answer);
            Run(library, camps, file, "Warden");
            Assert.Equal(to, camps.Map.Name);
        }
        Assert.Equal("alabaster_icepeak", icelands.AreaAt(78, 5)?.Key);
        Assert.Contains(icelands.NPCs, n => n.Species == "Avalugg-Hisui");
        Assert.Contains(highlands.NPCs, n => n.Name == "Galaxy Guard");
        var icepeak = new HeadlessScriptHost(story, party, bag) { Map = icelands, Region = RegionDatabase.Hisui };
        icepeak.Answers.Enqueue(0);
        Run(library, icepeak, "alabaster_icepeak", "Warden");
        Assert.Equal(new[] { "Avalugg-Hisui" }, icepeak.NobleFights);
        Run(library, icepeak, "alabaster_icepeak", "Calmed");
        Assert.True(story.Has("FLAG_HISUI_AVALUGG_CALMED"));
        Assert.Equal(1, bag.GetQuantity(ItemDatabase.Get("Razor Claw")!));
        Assert.Equal("hisuiTemple", Next());
        // The temple: the lord of the rift battled, the rift closed and Hisui's story ended
        Assert.Equal("coronet_temple", highlands.AreaAt(47, 6)?.Key);
        var temple = new HeadlessScriptHost(story, party, bag) { Map = highlands, Region = RegionDatabase.Hisui };
        Run(library, temple, "coronet_temple", "Lord");
        Assert.True(story.Has("FLAG_HISUI_TEMPLE_DONE"));
        Assert.True(story.Has(Region.StoryCompleteFlag));
        Assert.Equal("hisuiExplore", Next());
        // Afterwards Enamorus in the Brava Arena, met once
        var enamorus = new HeadlessScriptHost(story, party, bag) { Map = mirelands, Region = RegionDatabase.Hisui };
        Run(library, enamorus, "crimson_brava", "Enamorus");
        Assert.True(story.Has("FLAG_HISUI_ENAMORUS_MET"));
    }

    [Fact]
    public void ANobleOfAHisuianFormIsBattledInItsFormAtItsOwnLevel()
    {
        // Plan 23 · Z20: the Nobles after Kleavor stand as Hisuian forms, and each has its own level
        var lilligant = PokemonPlatinumEngine.Core.GameEngine.NobleFoe("Lilligant-Hisui", l => l)!;
        Assert.Equal(("Lilligant", "Lilligant-Hisui", 30), (lilligant.Species.Name, lilligant.Form, lilligant.Level));
        var arcanine = PokemonPlatinumEngine.Core.GameEngine.NobleFoe("Arcanine-Hisui", l => l)!;
        Assert.Equal(("Arcanine", "Arcanine-Hisui", 36), (arcanine.Species.Name, arcanine.Form, arcanine.Level));
        Assert.Equal(18, PokemonPlatinumEngine.Core.GameEngine.NobleFoe("Kleavor", l => l)!.Level);
        // A Champion who crossed in meets it at the region's mapping, as any wild Pokémon is
        Assert.Equal(60, PokemonPlatinumEngine.Core.GameEngine.NobleFoe("Arcanine-Hisui", l => l + 24)!.Level);
    }

    [Fact]
    public void AGameSavedWithTheTrialWaitingIsToldOfTheTrialAgain()
    {
        // Z17's quarters stored objective 999 for the trial, which is now the Survey Corps' own (plan 23 · Z18)
        var story = new StoryState();
        story.SetVar("VAR_HISUI_STORY", 7);
        story.SetVar("VAR_OBJECTIVE", 999);
        Assert.Equal("hisuiExplore", Objectives.Current(story, RegionDatabase.Hisui)?.Name);
        var host = new HeadlessScriptHost(story, new Party(), new Inventory()) { Map = Overworld, Region = RegionDatabase.Hisui };
        Run(ScriptLibrary.Default, host, "jubilife_village", "OnEnter");
        Assert.Equal("hisuiTrial", Objectives.Current(story, RegionDatabase.Hisui)?.Name);
    }

    private static void Run(ScriptLibrary library, HeadlessScriptHost host, string file, string script)
    {
        var runner = new ScriptRunner(library, host);
        runner.Start(library.Find(script, file)!, null);
        runner.RunToEnd();
    }

    [Fact]
    public void TheVillagesLifeStandsAndItsAirFliesOnlyWhereItsOverlaySays()
    {
        // Plan 23 · Z17, life: the market, the well, the forge and the rest laid by the overlay, the new people and
        // Pokémon on the map, and butterflies by day and fireflies after dark over the village's grass alone
        var village = Overworld;
        foreach (var type in new[] { PropType.MarketStall, PropType.VillageWell, PropType.HayStack, PropType.DryingRack, PropType.LaundryLine, PropType.Firewood, PropType.BellPost, PropType.Forge })
            Assert.Contains(village.Props, p => p.Type == type);
        foreach (var key in new[] { "stallholder", "smith", "elder", "pen_buneary_1", "smithy_machop" })
            Assert.Contains(village.Everyone, n => n.Key == key);
        Assert.True(village.AreaAt(47, 30)!.AirLife);
        var life = new PokemonPlatinumEngine.Graphics.FieldLife();
        life.Advance(3f);
        List<PokemonPlatinumEngine.Graphics.LifeQuad> At(Map map, float x, float z, float hour, FieldWeather weather = FieldWeather.Clear)
        {
            var quads = new List<PokemonPlatinumEngine.Graphics.LifeQuad>();
            life.AirQuads(map, x, z, hour, weather, (_, _) => 0f, quads);
            return quads;
        }
        var day = At(village, 30, 50, 12f);
        Assert.NotEmpty(day);
        Assert.All(day, q => Assert.False(q.Glows));
        Assert.True(day.Count <= PokemonPlatinumEngine.Graphics.FieldLife.MostInTheAir);
        var night = At(village, 30, 50, 22f);
        Assert.NotEmpty(night);
        Assert.All(night, q => Assert.True(q.Glows));
        Assert.Empty(At(village, 30, 50, 19f));
        Assert.Empty(At(village, 30, 50, 12f, FieldWeather.Rain));
        Assert.Empty(At(BuiltMaps.Value["ObsidianFieldlands"], 40, 40, 12f));
        // The same moment draws the same air
        Assert.Equal(day, At(village, 30, 50, 12f));
    }
}
