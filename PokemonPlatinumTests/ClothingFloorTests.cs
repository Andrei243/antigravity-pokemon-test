using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;
using Wardrobe = PokemonPlatinumEngine.Models.Wardrobe;

namespace PokemonPlatinumTests;

/// <summary>
/// The clothing floors of the grid stores and the garments scattered through their lands (plan 47 · WD7a): what each
/// floor sells, who gives what, what lies where, the lifts that reach the floors and the home wardrobe's headings; and
/// the drawn stores of the later lands (plan 47 · WD7b): Shopping Mall Nine's third floor, Lumiose's Couture upstairs,
/// the Megamart's Island Wear and Jubilife Village's clothier, with fifteen garments scattered through each of those lands.
/// </summary>
public class ClothingFloorTests
{
    /// <summary>The floors' rooms, laid out like the stores' own, their back wall three rows deep.</summary>
    public static readonly string[] Rooms = { "VeilstoneStoreWear", "CeladonCity_DepartmentStore_6F", "Goldenrod_DeptStore_7F", "LilycoveCity_DepartmentStore_6F" };

    private static readonly string[] Regions = { "sinnoh", "kanto", "johto", "hoenn", "unova", "kalos", "alola", "hisui" };

    /// <summary>The drawn stores' floors of WD7b: the room, its stock and the way the player comes up or in.</summary>
    public static readonly string[] LaterRooms = { "ShoppingMallNine_3F", "LumioseCity_Boutique_2F", "RoyalAvenue_Megamart_2F", "JubilifeVillage_Clothier" };

    // Maps of this class's own, so a script that turns a lift's attendant, or another test's doings, show nowhere else
    private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, Lazy<Dictionary<string, Map>>> Worlds = new();

    private static Dictionary<string, Map> BuiltOf(string region) => Worlds.GetOrAdd(region, id => new Lazy<Dictionary<string, Map>>(() =>
        World.LoadAll().Single(w => w.Index.Region.Equals(id, StringComparison.OrdinalIgnoreCase)).BuildMaps().ToDictionary(m => m.Name))).Value;

    /// <summary>A hand-made room, read afresh from its file.</summary>
    private static Map Room(string name) => GameDataFiles.Load<MapFile>(Path.Combine(MapDatabase.Folder, name + ".json")).ToMap();

    private static IEnumerable<Garment> Scattered => ClothingDatabase.All.Where(g => g.Found != null);

    /// <summary>Every <c>wardrobe give</c> and <c>wardrobe find</c> of the scripts: how, the garment and the script.</summary>
    private static List<(string How, string Garment, Script Script)> Handed() =>
        ScriptLibrary.Default.All.SelectMany(s => s.Code.Where(i => i.Op == Op.Garment).Select(i => (i.Name, i.Other, s))).ToList();

    private static (HeadlessScriptHost Host, ScriptRunner Runner) Run(Script script, NPC? subject = null, HeadlessScriptHost? host = null)
    {
        host ??= new HeadlessScriptHost();
        var runner = new ScriptRunner(ScriptLibrary.Default, host);
        runner.Start(script, subject);
        runner.RunToEnd();
        return (host, runner);
    }

    // ------------------------------------------------------------------ the data

    [Theory]
    [InlineData("veilstone", 20)]
    [InlineData("celadon", 20)]
    [InlineData("goldenrod", 19)]
    [InlineData("lilycove", 22)]
    [InlineData("mall_nine", 19)]
    [InlineData("lumiose_couture", 19)]
    [InlineData("megamart_wear", 18)]
    [InlineData("clothier", 14)]
    public void AFloorSellsItsOwnRowsOfTodaysShapes(string floor, int rows)
    {
        var stock = ClothingDatabase.Stock(floor);
        Assert.Equal(rows, stock.Count);
        Assert.All(stock, g => Assert.Null(g.Found));
        // The shapes of WD4 and the kit's tops that clothes.json can't yet name are owed: nothing here asks for them
        Assert.All(stock, g => Assert.False(g.Coat || g.Scarf, g.Id));
        // Sold on this floor alone
        foreach (var (other, ids) in ClothingDatabase.Boutiques)
            if (other != floor) Assert.Empty(ids.Intersect(stock.Select(g => g.Id)));
    }

    [Fact]
    public void EachLandHasFifteenGarmentsThatNoCounterSells()
    {
        Assert.Equal(Regions, Scattered.Select(g => g.Found!).Distinct());
        Assert.All(Regions, region => Assert.Equal(15, Scattered.Count(g => g.Found == region)));
        var sold = ClothingDatabase.Boutiques.Values.SelectMany(ids => ids).ToHashSet(StringComparer.OrdinalIgnoreCase);
        Assert.All(Scattered, g =>
        {
            Assert.DoesNotContain(g.Id, sold);
            // A free garment is everyone's from the start, which one to be found is not
            Assert.False(g.IsFree, g.Id);
        });
        Assert.Equal(ClothingDatabase.All.Count, ClothingDatabase.All.Select(g => g.Name).Distinct().Count());
    }

    [Fact]
    public void EveryScatteredGarmentIsGivenOrFoundOnceAndAboutHalfOfEach()
    {
        var handed = Handed();
        Assert.Equal(Scattered.Select(g => g.Id).OrderBy(id => id), handed.Select(h => h.Garment).OrderBy(id => id));
        Assert.Equal(60, handed.Count(h => h.How == "give"));
        Assert.Equal(60, handed.Count(h => h.How == "find"));
        foreach (string region in Regions)
            Assert.InRange(handed.Count(h => h.How == "give" && ClothingDatabase.Get(h.Garment)!.Found == region), 7, 8);
    }

    [Fact]
    public void EveryGarmentWithAPriceStandsUnderAHeading()
    {
        Assert.All(ClothingDatabase.All.Where(g => !g.IsFree), g => Assert.NotNull(ClothingDatabase.HomeOf(g.Id)));
        Assert.All(ClothingDatabase.Boutiques.Keys, key => Assert.Single(ClothingDatabase.Homes, h => h.Boutiques.Contains(key)));
        foreach (string home in ClothingDatabase.Homes.Select(h => h.Id).Append(ClothingDatabase.FoundHome))
            Assert.NotEqual($"outfits.group.{home}", Text.Of($"outfits.group.{home}"));
        // A garment sold in two regions is under the first; a dyed one stands with its plain one
        Assert.Equal("sinnoh", ClothingDatabase.HomeOf("navy_beret"));
        Assert.Equal("kalos", ClothingDatabase.HomeOf("cream_beret"));
        Assert.Equal("hoenn", ClothingDatabase.HomeOf("straw_hat~mint"));
        Assert.Equal(ClothingDatabase.FoundHome, ClothingDatabase.HomeOf("lake_tee~mint"));
        Assert.Null(ClothingDatabase.HomeOf("no_hat"));
    }

    // ------------------------------------------------------------------ the home wardrobe

    [Fact]
    public void AtHomeTheClothesStandUnderWhereTheyAreFromAndTheShouldersGoBetween()
    {
        var wardrobe = new Wardrobe();
        foreach (string id in new[] { "meadow_bow", "straw_hat", "red_cap", "cream_beret", "sun_hat", "navy_beret" }) wardrobe.Give(id);
        var screen = new WardrobeScreen();
        screen.Open(wardrobe);

        // The look's own and the free hat, then Sinnoh (in the file's order), Kanto, Hoenn, Kalos and the found
        Assert.Equal(new[] { null, "no_hat", "navy_beret", "red_cap", "sun_hat", "straw_hat", "cream_beret", "meadow_bow" }, screen.Rows);
        Assert.Equal(new[] { "sinnoh", "kanto", "hoenn", "kalos", "found" }, screen.Lines.Where(l => l.Row < 0).Select(l => l.Heading));
        Assert.Equal(screen.Rows.Count + 5, screen.Lines.Count);
        Assert.True(screen.HasGroups);

        foreach (int row in new[] { 2, 4, 5, 6, 7, 0 })
        {
            screen.JumpGroup(1);
            Assert.Equal(row, screen.SelectedIndex);
            // The row under the cursor is on show, with its heading
            int line = screen.Lines.ToList().FindIndex(l => l.Row == row);
            Assert.InRange(line, screen.FirstRow, screen.FirstRow + WardrobeScreen.VisibleRows - 1);
            if (line > 0 && screen.Lines[line - 1].Row < 0) Assert.True(screen.FirstRow <= line - 1, $"row {row}'s heading is off the list");
        }
        screen.JumpGroup(-1);
        Assert.Equal(7, screen.SelectedIndex);

        // Up and down go from garment to garment, over the headings
        screen.Move(-1);
        Assert.Equal("cream_beret", screen.Selected!.Id);
    }

    [Fact]
    public void ABoutiqueHasNoHeadings()
    {
        var screen = new WardrobeScreen();
        screen.Open(new Wardrobe(), ClothingDatabase.Stock("lilycove"), "Lilycove");
        Assert.False(screen.HasGroups);
        Assert.Equal(screen.Rows.Count, screen.Lines.Count);
        screen.JumpGroup(1);
        Assert.Equal(0, screen.SelectedIndex);
    }

    // ------------------------------------------------------------------ the gifts and the finds

    [Fact]
    public void AGiftIsGivenOnceAndTheirOwnLinesFollow()
    {
        var script = Handed().Single(h => h.Garment == "meadow_bow").Script;
        var lass = new NPC { Name = "Lass", Script = script.Name, DialogLines = new() { "With flowers on every side." } };
        var (host, _) = Run(script, lass);
        Assert.True(host.Wardrobe.Owns("meadow_bow"));
        Assert.Contains("garment meadow_bow", host.Log);
        Assert.True(host.Story.Has("FLAG_WD_GIFT_MEADOW_BOW"));
        Assert.Empty(host.Problems);

        host.Log.Clear();
        Run(script, lass, host);
        Assert.DoesNotContain("garment meadow_bow", host.Log);
    }

    [Fact]
    public void EveryGiftAndFindRunsAndKeepsItsGarment()
    {
        foreach (var (how, garment, script) in Handed())
        {
            var who = new NPC { Name = "who", DialogLines = new() { "A line." }, HiddenBy = how == "find" ? $"FLAG_WD_FOUND_{garment.ToUpperInvariant()}" : null };
            var (host, _) = Run(script, who);
            Assert.True(host.Wardrobe.Owns(garment), script.FullName);
            Assert.True(host.Story.Has($"FLAG_WD_{(how == "find" ? "FOUND" : "GIFT")}_{garment.ToUpperInvariant()}"), script.FullName);
            Assert.Empty(host.Problems);
        }
    }

    [Theory]
    [InlineData("sinnoh")]
    [InlineData("kanto")]
    [InlineData("johto")]
    [InlineData("hoenn")]
    [InlineData("unova")]
    [InlineData("kalos")]
    [InlineData("alola")]
    [InlineData("hisui")]
    public void EveryGarmentIsComeToOnTheMapsOfItsLand(string region)
    {
        var built = BuiltOf(region);
        var info = RegionDatabase.All.Single(r => r.Id.Equals(region, StringComparison.OrdinalIgnoreCase));
        var start = info.Start!;
        var starts = info.Id == RegionDatabase.Sinnoh ? WorldWalk.StoryArrivals.Prepend(start).ToArray()
            : info.Id == RegionDatabase.Kanto ? WorldWalk.FallenTo.Prepend(start).ToArray() : new[] { start };
        var walked = WorldWalk.From(name => built.TryGetValue(name, out var m) ? m : MapDatabase.Get(name), starts);
        foreach (var (how, garment, script) in Handed().Where(h => ClothingDatabase.Get(h.Garment)!.Found == region))
        {
            var found = built.Values.SelectMany(m => m.Everyone.Where(n => n.Script == script.Name && n.ScriptFile == script.File).Select(n => (Map: m, Who: n))).ToList();
            var (map, who) = Assert.Single(found);
            Assert.Equal(how == "find", who.IsItemBall);
            Assert.True(walked.TryGetValue(map, out var tiles), $"{garment}: {map.Name} is never come to");
            Assert.Contains(tiles!, tile => Math.Abs(tile.X - who.GridX) + Math.Abs(tile.Y - who.GridY) is 1 or 2);
            if (how == "find")
            {
                Assert.Equal($"FLAG_WD_FOUND_{garment.ToUpperInvariant()}", who.HiddenBy);
                Assert.Equal(script.File, map.AreaAt(who.GridX, who.GridY)?.Key);
            }
        }
    }

    [Fact]
    public void ABallHoldsAnItemOrAScriptOfItsOwn()
    {
        var record = new MapFile.NpcRecord { Id = "parcel", Name = "Parcel", NpcType = NPC.ItemBallType, X = 1, Y = 1, Script = "WardrobeFind", HiddenBy = "FLAG_X" };
        Assert.Null(MapFile.BuildNpc(record, "test").Item);
        record.Script = null;
        Assert.Throws<InvalidDataException>(() => MapFile.BuildNpc(record, "test"));
        record.Script = "WardrobeFind";
        record.HiddenBy = null;
        Assert.Throws<InvalidDataException>(() => MapFile.BuildNpc(record, "test"));
    }

    // ------------------------------------------------------------------ the floors

    [Theory]
    [InlineData("VeilstoneStoreWear", "veilstone")]
    [InlineData("CeladonCity_DepartmentStore_6F", "celadon")]
    [InlineData("Goldenrod_DeptStore_7F", "goldenrod")]
    [InlineData("LilycoveCity_DepartmentStore_6F", "lilycove")]
    public void AFloorsClerkSellsAndItsDyerDyes(string room, string floor)
    {
        var map = Room(room);
        Assert.Equal(room, map.Name);
        foreach (var person in map.Everyone)
        {
            Assert.False(map.IsSolid(person.GridX, person.GridY), $"{room}: {person.Name} stands in something");
            Assert.True(person.Script != null || person.DialogLines.Count > 0, $"{room}: {person.Name} has nothing to say");
        }
        Assert.Contains($"open Wardrobe {floor}", Run(ScriptLibrary.Default.In(room, "Clerk")!).Host.Log);
        Assert.Contains($"open Wardrobe dye:{floor}", Run(ScriptLibrary.Default.In(room, "Dyer")!).Host.Log);

        // From where the lift puts the player down, both counters are spoken to across and the way back stands open
        var door = map.Warps.Single(w => w.TargetMap.Contains("Elevator"));
        var walked = WorldWalk.From(name => name == room ? map : MapDatabase.Get(name), new MapSpot(room, door.SourceX, door.SourceY + 1, Direction.Down))[map];
        Assert.Contains((door.SourceX, door.SourceY + 1), walked);
        foreach (var who in map.Everyone.Where(n => n.Script is "Clerk" or "Dyer"))
            Assert.Contains(walked, t => Math.Abs(t.X - who.GridX) == 2 && t.Y == who.GridY);
    }

    [Theory]
    [InlineData("VeilstoneStoreElevator", "Attendant", "0", "ROOFTOP", "VeilstoneStore5F")]
    [InlineData("VeilstoneStoreElevator", "Attendant", "1", "5F", "VeilstoneStoreWear")]
    [InlineData("VeilstoneStoreElevator", "Attendant", "4,0", "2F", "VeilstoneStore2F")]
    [InlineData("VeilstoneStoreElevator", "Attendant", "4,2", "B1F", "VeilstoneStoreB1F")]
    [InlineData("celadon_city_department_store_elevator", "Panel", "0", "6F", "CeladonCity_DepartmentStore_6F")]
    [InlineData("celadon_city_department_store_elevator", "Panel", "4,0", "2F", "CeladonCity_DepartmentStore_2F")]
    [InlineData("goldenrod_department_store_elevator", "Attendant", "0", "7F", "Goldenrod_DeptStore_7F")]
    [InlineData("goldenrod_department_store_elevator", "Attendant", "4,0", "3F", "Goldenrod_DeptStore_3F")]
    [InlineData("goldenrod_department_store_elevator", "Attendant", "4,3", "B1F", "Goldenrod_DeptStore_Basement")]
    public void ALiftRidesToTheFloorAsked(string place, string name, string answers, string floor, string map)
    {
        // The attendant of the lift is somebody on the car's map, whom the script turns about
        var host = new HeadlessScriptHost
        {
            Map = place switch
            {
                "VeilstoneStoreElevator" => Room("VeilstoneStoreElevator"),
                "goldenrod_department_store_elevator" => BuiltOf("johto")["Goldenrod_DeptStore_Elevator"],
                _ => null
            }
        };
        foreach (string answer in answers.Split(',')) host.Answers.Enqueue(int.Parse(answer));
        Run(ScriptLibrary.Default.In(place, name)!, host: host);
        Assert.True(host.Log.Any(l => l.StartsWith($"warp {map} ", StringComparison.Ordinal)), $"{floor}: {string.Join("; ", host.Log)}");
        Assert.Empty(host.Problems);
    }

    /// <summary>The Lilycove lift moves the car and its doorway lets the player out at the floor it stands at.</summary>
    [Theory]
    [InlineData("0", 6, "LilycoveCity_DepartmentStore_6F")]
    [InlineData("4,0", 2, "LilycoveCity_DepartmentStore_2F")]
    [InlineData("4,1", 1, "LilycoveCity_DepartmentStore_1F")]
    public void LilycovesLiftMovesTheCar(string answers, int floor, string map)
    {
        var host = new HeadlessScriptHost();
        foreach (string answer in answers.Split(',')) host.Answers.Enqueue(int.Parse(answer));
        const string place = "lilycove_city_department_store_elevator";
        Run(ScriptLibrary.Default.In(place, "Attendant")!, new NPC { Name = "Lift Attendant" }, host);
        Assert.Equal(floor, host.Story.Var("VAR_DEPT_STORE_FLOOR"));
        Run(ScriptLibrary.Default.In(place, "Out")!, host: host);
        Assert.True(host.Log.Any(l => l.StartsWith($"warp {map} ", StringComparison.Ordinal)), string.Join("; ", host.Log));
    }

    [Fact]
    public void TheVeilstoneFloorStandsBetweenTheFourthFloorAndTheRoof()
    {
        Assert.Equal("VeilstoneStoreWear", Room("VeilstoneStore4F").GetWarpAt(12, 8)!.TargetMap);
        Assert.Equal("VeilstoneStoreWear", Room("VeilstoneStore5F").GetWarpAt(7, 8)!.TargetMap);
        var floor = Room("VeilstoneStoreWear");
        Assert.Equal("VeilstoneStore4F", floor.GetWarpAt(7, 8)!.TargetMap);
        Assert.Equal("VeilstoneStore5F", floor.GetWarpAt(12, 8)!.TargetMap);
        var host = Run(ScriptLibrary.Default.In("VeilstoneStoreWear", "OnEnter")!).Host;
        Assert.Equal(7, host.Story.Var("VAR_VEILSTONE_STORE_LIFT_FLOOR"));
        Assert.True(host.Story.Has("FLAG_VEILSTONE_STORE_LIFT_AT_WEAR"));
    }

    // ------------------------------------------------------------------ the later lands' floors (WD7b)

    [Theory]
    [InlineData("ShoppingMallNine_3F", "mall_nine")]
    [InlineData("LumioseCity_Boutique_2F", "lumiose_couture")]
    [InlineData("RoyalAvenue_Megamart_2F", "megamart_wear")]
    [InlineData("JubilifeVillage_Clothier", "clothier")]
    public void ALaterFloorsClerkSellsAndItsDyerDyes(string room, string floor)
    {
        var map = Room(room);
        Assert.Equal(room, map.Name);
        foreach (var person in map.Everyone)
        {
            Assert.False(map.IsSolid(person.GridX, person.GridY), $"{room}: {person.Name} stands in something");
            Assert.True(person.Script != null || person.DialogLines.Count > 0, $"{room}: {person.Name} has nothing to say");
        }
        Assert.Contains($"open Wardrobe {floor}", Run(ScriptLibrary.Default.In(room, "Clerk")!).Host.Log);
        Assert.Contains($"open Wardrobe dye:{floor}", Run(ScriptLibrary.Default.In(room, "Dyer")!).Host.Log);
        Assert.Contains(map.Signboards.Values, text => !string.IsNullOrEmpty(text));

        // From the tile the way in puts the player on, the clerk, the dyer and the sign are come to and the way back is open
        var way = Assert.Single(map.Warps);
        var arrival = ArrivalIn(room);
        var walked = WorldWalk.From(name => name == room ? map : MapDatabase.Get(name), new MapSpot(room, arrival.X, arrival.Y, Direction.Down))[map];
        Assert.Contains((way.SourceX, way.SourceY), walked);
        foreach (var who in map.Everyone.Where(n => n.Script is "Clerk" or "Dyer"))
            Assert.Contains(walked, t => Math.Abs(t.X - who.GridX) + Math.Abs(t.Y - who.GridY) == 1);
        foreach (var sign in map.Signboards.Keys)
            Assert.Contains((sign.X, sign.Y + 1), walked);
    }

    /// <summary>Where the way into a later floor puts the player: its stairs' or its door's far side.</summary>
    private static (int X, int Y) ArrivalIn(string room) => room switch
    {
        "ShoppingMallNine_3F" => (12, 3),
        "LumioseCity_Boutique_2F" => (6, 3),
        "RoyalAvenue_Megamart_2F" => (10, 3),
        _ => (5, 7),
    };

    [Fact]
    public void TheBoutiquesAndTheMegamartGoUpstairsAndBackDown()
    {
        foreach (var (below, x, y, above, ax, ay) in new[] { ("LumioseCity_Boutique", 3, 3, "LumioseCity_Boutique_2F", 7, 3), ("RoyalAvenue_Megamart", 3, 4, "RoyalAvenue_Megamart_2F", 11, 3) })
        {
            var up = Room(below).GetWarpAt(x, y)!;
            Assert.Equal(above, up.TargetMap);
            Assert.Equal(ArrivalIn(above), (up.TargetX, up.TargetY));
            var down = Room(above).GetWarpAt(ax, ay)!;
            Assert.Equal(below, down.TargetMap);
            // Back down beside the stairs, on open floor, facing away from them
            Assert.Equal(Direction.Right, down.TargetFacing);
            Assert.False(Room(below).IsSolid(down.TargetX, down.TargetY), below);
            Assert.Equal((x + 1, y), (down.TargetX, down.TargetY));
            // A flight of stairs on each floor, beside its way
            Assert.Contains(Room(below).Props, p => p.Type == PropType.SideStairsUp && p.X + p.Width == x && p.Y == y);
            Assert.Contains(Room(above).Props, p => p.Type == PropType.SideStairsDown && p.X == ax + 1 && p.Y == ay);
        }
    }

    [Fact]
    public void TheMallsThirdFloorIsUpTheStairsInTheUpperLevelsNorthEastRoom()
    {
        var first = BuiltOf("unova")["ShoppingMallNine_1F"];
        var up = first.GetWarpAt(25, 3)!;
        Assert.Equal("ShoppingMallNine_3F", up.TargetMap);
        Assert.Contains(first.Props, p => p.Type == PropType.SideStairsUp && p.X + p.Width == 25 && p.Y == 3);
        var down = Room("ShoppingMallNine_3F").GetWarpAt(13, 3)!;
        Assert.Equal(("ShoppingMallNine_1F", 25, 4), (down.TargetMap, down.TargetX, down.TargetY));
        Assert.False(first.IsSolid(25, 4));
        // The floor is come to from the mall's own door
        var walked = WorldWalk.From(name => BuiltOf("unova").TryGetValue(name, out var m) ? m : MapDatabase.Get(name), new MapSpot("ShoppingMallNine_1F", 15, 27, Direction.Up));
        Assert.Contains(walked, w => w.Key.Name == "ShoppingMallNine_3F");
    }

    [Fact]
    public void JubilifeVillagesClothierIsOpen()
    {
        var village = BuiltOf("hisui")["JubilifeVillage"];
        var door = village.GetWarpAt(59, 48)!;
        Assert.Equal("JubilifeVillage_Clothier", door.TargetMap);
        Assert.Equal((5, 7), (door.TargetX, door.TargetY));
        var back = Room("JubilifeVillage_Clothier").GetWarpAt(5, 8)!;
        Assert.Equal(("JubilifeVillage", 59, 49), (back.TargetMap, back.TargetX, back.TargetY));
        Assert.False(village.IsSolid(59, 49));
    }
}
