using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Graphics.OpenWorld;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;
using PokemonPlatinumEngine.UI;
using Wardrobe = PokemonPlatinumEngine.Models.Wardrobe;

namespace PokemonPlatinumTests;

/// <summary>
/// The clothing floors of the grid stores and the garments scattered through their lands (plan 47 · WD7a): what each
/// floor sells, who gives what, what lies where, the lifts that reach the floors and the home wardrobe's headings; and
/// the drawn stores of the later lands (plan 47 · WD7b): Shopping Mall Nine's third floor, Lumiose's Couture upstairs,
/// the Megamart's Island Wear and Jubilife Village's clothier, with fifteen garments scattered through each of those lands;
/// and the open lands' (plan 47 · WD7c): Motostoke's and Mesagoza's boutiques behind their standing buildings' doors, with
/// fifteen garments scattered over each open map, the found ones in balls drawn as monuments of the map.
/// </summary>
public class ClothingFloorTests
{
    /// <summary>The floors' rooms, laid out like the stores' own, their back wall three rows deep.</summary>
    public static readonly string[] Rooms = { "VeilstoneStoreWear", "CeladonCity_DepartmentStore_6F", "Goldenrod_DeptStore_7F", "LilycoveCity_DepartmentStore_6F" };

    private static readonly string[] Regions = { "sinnoh", "kanto", "johto", "hoenn", "unova", "kalos", "alola", "hisui" };

    /// <summary>The lands on the open world's engine (WD7c), whose people and balls stand on their open maps.</summary>
    private static readonly string[] OpenLands = { "galar", "paldea" };

    private static readonly string[] Lands = Regions.Concat(OpenLands).ToArray();

    /// <summary>The open lands' boutiques: the room, its stock, the region and the area its door is in.</summary>
    private static readonly (string Room, string Floor, string Region, string Place)[] OpenShops =
    {
        ("Motostoke_Boutique", "motostoke", "galar", "motostoke"), ("Mesagoza_Boutique", "mesagoza", "paldea", "mesagoza")
    };

    private static readonly Held<System.Collections.Concurrent.ConcurrentDictionary<string, Lazy<OpenMap>>> OpenMaps = new(() => new());

    /// <summary>An open land's own map (its first folder's), read once.</summary>
    private static OpenMap OpenOf(string region) => OpenMaps.Value.GetOrAdd(region, id => new Lazy<OpenMap>(() =>
        OpenRegions.Load(RegionDatabase.All.Single(r => r.Id.Equals(id, StringComparison.OrdinalIgnoreCase))).Single(m => m.Name.Equals(id, StringComparison.OrdinalIgnoreCase)))).Value;

    /// <summary>The drawn stores' floors of WD7b: the room, its stock and the way the player comes up or in.</summary>
    public static readonly string[] LaterRooms = { "ShoppingMallNine_3F", "LumioseCity_Boutique_2F", "RoyalAvenue_Megamart_2F", "JubilifeVillage_Clothier" };

    // Maps of this class's own, so a script that turns a lift's attendant, or another test's doings, show nowhere else
    private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, Held<Dictionary<string, Map>>> Worlds = new();

    private static Dictionary<string, Map> BuiltOf(string region) => Worlds.GetOrAdd(region, id => new Held<Dictionary<string, Map>>(() =>
        World.LoadAll().Single(w => w.Index.Region.Equals(id, StringComparison.OrdinalIgnoreCase)).BuildMaps().ToDictionary(m => m.Name))).Value;

    /// <summary>A hand-made room, read afresh from its file.</summary>
    private static Map Room(string name) => GameDataFiles.Load<MapFile>(Path.Combine(MapDatabase.Folder, name + ".json")).ToMap();

    // (the Isle of Armor's dojo uniform, plan 33 · GL8, and the Festival of Masks' lent jacket and headband, plan 34 · PD10,
    // are garments of a story's own and none of their land's fifteen)
    private static bool IsScattered(Garment? g) => g?.Found != null && Lands.Contains(g.Found) && !g.Id.StartsWith("isle_dojo_", StringComparison.Ordinal) && !g.Id.StartsWith("masks_", StringComparison.Ordinal);

    private static IEnumerable<Garment> Scattered => ClothingDatabase.All.Where(IsScattered);

    /// <summary>Every <c>wardrobe give</c> and <c>wardrobe find</c> of the scripts: how, the garment and the script.</summary>
    private static List<(string How, string Garment, Script Script)> Handed() =>
        ScriptLibrary.Default.All.SelectMany(s => s.Code.Where(i => i.Op == Op.Garment).Select(i => (i.Name, i.Other, s)))
            .Where(h => IsScattered(ClothingDatabase.Get(h.Other))).ToList();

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
    [InlineData("motostoke", 24)]
    [InlineData("mesagoza", 24)]
    public void AFloorSellsItsOwnRowsOfTodaysShapes(string floor, int rows)
    {
        var stock = ClothingDatabase.Stock(floor);
        Assert.Equal(rows, stock.Count);
        Assert.All(stock, g => Assert.Null(g.Found));
        // The shapes of WD4 wait for the user's word (TheNewShapesWaitForTheUsersWord): nothing here asks for them
        Assert.All(stock, g => Assert.False(g.Coat || g.Scarf, g.Id));
        // Sold on this floor alone
        foreach (var (other, ids) in ClothingDatabase.Boutiques)
            if (other != floor) Assert.Empty(ids.Intersect(stock.Select(g => g.Id)));
    }

    /// <summary>
    /// WD4's shapes wait for the user's look at their boards (plan 47 · WD4, first session): their rows are known by id under
    /// the counter that would sell each, and nothing sells, gives, finds or offers one until then.
    /// </summary>
    [Fact]
    public void TheNewShapesWaitForTheUsersWord()
    {
        // How many of each counter's owed rows this session's shapes are (plan 47, "WD4 as built")
        var counts = new Dictionary<string, int>
        {
            ["veilstone"] = 13, ["celadon"] = 7, ["goldenrod"] = 10, ["lilycove"] = 5, ["mall_nine"] = 12, ["lumiose_couture"] = 6, ["clothier"] = 5, ["motostoke"] = 9, ["mesagoza"] = 6
        };
        Assert.Equal(counts.OrderBy(c => c.Key), ClothingDatabase.Proposed.ToDictionary(p => p.Key, p => p.Value.Count).OrderBy(c => c.Key));
        Assert.All(ClothingDatabase.Proposed.Keys, counter => Assert.True(ClothingDatabase.Boutiques.ContainsKey(counter), counter));
        var proposed = ClothingDatabase.Proposed.Values.SelectMany(p => p).ToList();
        var ids = proposed.Select(g => g.Id).ToHashSet(StringComparer.OrdinalIgnoreCase);
        Assert.Equal(proposed.Count, ids.Count);
        Assert.Equal(proposed.Count, proposed.Select(g => g.Name).Distinct().Count());
        Assert.DoesNotContain(ClothingDatabase.All, g => ids.Contains(g.Id));
        Assert.Empty(ClothingDatabase.Boutiques.Values.SelectMany(b => b).Intersect(ids));
        Assert.Empty(ClothingDatabase.Boutiques.Keys.SelectMany(b => ClothingDatabase.Stock(b)).Select(g => g.Id).Intersect(ids));
        Assert.Empty(ClothingDatabase.Sets.SelectMany(s => s.Garments).Intersect(ids));
        Assert.Empty(ScriptLibrary.Default.All.SelectMany(s => s.Code.Where(i => i.Op == Op.Garment).Select(i => i.Other)).Intersect(ids));
        Assert.Empty(proposed.Select(g => g.Name).Intersect(ClothingDatabase.All.Select(g => g.Name)));
        // No row that is sold has one of the shapes either (the Forest Hoodie and the Black Boots are what they were)
        Assert.DoesNotContain(ClothingDatabase.All, IsNew);
        Assert.All(proposed, g =>
        {
            Assert.Same(g, ClothingDatabase.Get(g.Id));
            Assert.Null(ClothingDatabase.HomeOf(g.Id));
            Assert.True(IsNew(g), g.Id);
            Assert.True(g.Price > 0 && g.Description.Length > 0, g.Id);
            // A dyed one keeps its shape
            var dyed = ClothingDatabase.Get(ClothingDatabase.DyedId(g.Id, "plum"))!;
            Assert.Equal((g.Jacket, g.Buttoned, g.Vest, g.Robe, g.Hood, g.ShortCoat, g.Boots, g.Coat), (dyed.Jacket, dyed.Buttoned, dyed.Vest, dyed.Robe, dyed.Hood, dyed.ShortCoat, dyed.Boots, dyed.Coat));
        });
    }

    private static bool IsNew(Garment g) => g.Jacket || g.Buttoned || g.Vest || g.Robe || g.Hood || g.ShortCoat || g.Boots;

    [Fact]
    public void EachLandHasFifteenGarmentsThatNoCounterSells()
    {
        Assert.Equal(Lands, Scattered.Select(g => g.Found!).Distinct());
        Assert.All(Lands, region => Assert.Equal(15, Scattered.Count(g => g.Found == region)));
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
        Assert.Equal(75, handed.Count(h => h.How == "give"));
        Assert.Equal(75, handed.Count(h => h.How == "find"));
        foreach (string region in Lands)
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
        // Each stands behind a counter facing the floor and is spoken to across it, the counter's tile between
        foreach (var who in map.Everyone.Where(n => n.Script is "Clerk" or "Dyer"))
        {
            var (dx, dy) = who.Facing switch { Direction.Up => (0, -1), Direction.Down => (0, 1), Direction.Left => (-1, 0), _ => (1, 0) };
            Assert.Equal(TileBehavior.Counter, map.BehaviourAt(who.GridX + dx, who.GridY + dy));
            Assert.Contains((who.GridX + 2 * dx, who.GridY + 2 * dy), walked);
            // and nobody walks round behind the counter to them
            Assert.DoesNotContain((who.GridX, who.GridY), walked);
        }
    }

    /// <summary>
    /// Each floor is a room of its own (plan 47 · WD7a, second sitting): its own size and plan, its own finish, its
    /// own clerk's and dyer's places, and clothes on show on its floor (rails, mannequins, hats, folded shelves, shoes).
    /// </summary>
    [Fact]
    public void EachFloorHasItsOwnPlanFinishAndClothesOnShow()
    {
        var rooms = Rooms.Concat(OpenShops.Select(s => s.Room)).ToArray();
        var maps = rooms.Select(Room).ToList();
        var shapes = maps.Select(m => string.Join("/", Enumerable.Range(0, m.Height).Select(y =>
            new string(Enumerable.Range(0, m.Width).Select(x => m.IsSolid(x, y) ? '#' : '.').ToArray())))).ToList();
        Assert.Equal(rooms.Length, shapes.Distinct().Count());
        Assert.Equal(rooms.Length, maps.Select(m => (m.Width, m.Height)).Distinct().Count());
        Assert.Equal(rooms.Length, maps.Select(m => m.Hall).Distinct().Count());
        Assert.All(maps, m => Assert.True(StoreArt.IsStore(m.Hall), $"{m.Name} has no store finish"));
        foreach (string id in new[] { "clerk", "dyer", "shopper", "shopper_2" })
            Assert.Equal(rooms.Length, maps.Select(m => m.Everyone.Single(n => n.Id == id)).Select(n => (n.GridX, n.GridY)).Distinct().Count());
        var clothes = new[] { PropType.GarmentRail, PropType.Mannequin, PropType.HatStand, PropType.FoldedShelf, PropType.ShoeDisplay };
        foreach (var m in maps)
        {
            Assert.All(clothes, kind => Assert.Contains(m.Props, p => p.Type == kind));
            Assert.True(m.Props.Count(p => clothes.Contains(p.Type)) >= 12, $"{m.Name} shows too few clothes");
            // The fittings block nothing by themselves: the room's own plan does, under every one that stands on the floor
            foreach (var p in m.Props.Where(p => clothes.Contains(p.Type) && p.Type != PropType.FoldedShelf))
            {
                Assert.False(p.IsSolid);
                for (int y = p.Y; y < p.Y + p.Depth; y++)
                    for (int x = p.X; x < p.X + p.Width; x++) Assert.True(m.IsSolid(x, y), $"{m.Name}: the {p.Type} at {x},{y} stands on open floor");
            }
        }
    }

    /// <summary>
    /// The fittings and the walls and floors are painted in each finish's own colours (style guide, "Rooms", "The
    /// clothing floors"): every fitting builds something in every room it stands in, its sprites are outlined cut-outs
    /// with nothing see-through inside, and no two finishes paint a wall, a floor or a rail alike.
    /// </summary>
    [Fact]
    public void TheFittingsWallsAndFloorsAreEachFinishsOwn()
    {
        var finishes = new[] { HallStyle.StoreStone, HallStyle.StoreBright, HallStyle.StoreBrass, HallStyle.StoreSea, HallStyle.StoreWool, HallStyle.StoreClay };
        var walls = new List<string>();
        var floors = new List<string>();
        var rails = new List<string>();
        foreach (var finish in finishes)
        {
            var wall = new PixelCanvas(64, PropModels.WallHeight);
            GroundBaker.PaintWall(wall, InteriorStyle.PokeMart, 0, null, finish);
            for (int y = 0; y < wall.Height; y++) Assert.Equal(wall.Get(20, y), wall.Get(36, y));
            walls.Add(Picture(wall));
            var floor = new PixelCanvas(64, 64);
            for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) floor.SetRaw(x, y, StoreArt.FloorTexel(finish, x, y));
            floors.Add(Picture(floor));
            var pal = StoreArt.Of(finish);
            var rail = new PixelCanvas(60, 46);
            StoreArt.PaintRail(rail, pal, 0);
            rails.Add(Picture(rail));
            foreach (var art in new[] { rail, Painted(24, 58, c => StoreArt.PaintMannequin(c, pal, 1)), Painted(24, 52, c => StoreArt.PaintHatStand(c, pal, 2)) })
            {
                // A cut-out: its corners clear, its middle column solid somewhere, every texel whole or nothing
                Assert.False(art.IsOpaque(0, 0));
                Assert.Contains(Enumerable.Range(0, art.Height), y => art.IsOpaque(art.Width / 2, y));
                for (int y = 0; y < art.Height; y++)
                    for (int x = 0; x < art.Width; x++) Assert.True(art.Get(x, y).A is 0 or 255);
            }
        }
        Assert.Equal(finishes.Length, walls.Distinct().Count());
        Assert.Equal(finishes.Length, floors.Distinct().Count());
        Assert.Equal(finishes.Length, rails.Distinct().Count());

        foreach (string name in Rooms.Concat(OpenShops.Select(s => s.Room)))
        {
            var map = Room(name);
            foreach (var prop in map.Props.Where(p => StoreArt.Builds(p)))
            {
                var kit = new KitBuilder(new ArtSheet(), 1.624f);
                PropModels.Build(kit, prop, map);
                Assert.True(kit.Solid.VertexCount + kit.Flat.VertexCount > 0, $"{name}: the {prop.Type} at {prop.X},{prop.Y} builds nothing");
            }
        }
    }

    private static PixelCanvas Painted(int w, int h, Action<PixelCanvas> paint)
    {
        var c = new PixelCanvas(w, h);
        paint(c);
        return c;
    }

    private static string Picture(PixelCanvas c) => string.Join(",", Enumerable.Range(0, c.Height).SelectMany(y => Enumerable.Range(0, c.Width).Select(x => c.Get(x, y))).Select(col => $"{col.R}.{col.G}.{col.B}.{col.A}"));

    /// <summary>
    /// Every open tile of a floor is walked to from inside the lift's door, but the clerk's and the dyer's own
    /// places behind their counters: the floors were laid out again in the second sitting, and those places were laid
    /// over tiles nobody could stand on before (the old counters' pockets, walls, or ground the old room didn't have),
    /// so a game saved on any tile of the old floors that is still open walks out from there, and one saved on a tile
    /// now taken by a fitting is put down inside the door by SaveData.PlaceOn, which moves a save off a solid tile.
    /// </summary>
    [Theory]
    [MemberData(nameof(FloorRooms))]
    public void EveryOpenTileOfAFloorIsReachedFromTheLift(string room)
    {
        var map = Room(room);
        var door = map.Warps.Single(w => w.TargetMap.Contains("Elevator"));
        var walked = WorldWalk.From(name => name == room ? map : MapDatabase.Get(name), new MapSpot(room, door.SourceX, door.SourceY + 1, Direction.Down))[map];
        // The pockets behind the counters, each the open tiles joined to a clerk's or a dyer's own
        var behind = new HashSet<(int X, int Y)>();
        foreach (var who in map.Everyone.Where(n => n.Script is "Clerk" or "Dyer"))
        {
            var queue = new Queue<(int X, int Y)>();
            queue.Enqueue((who.GridX, who.GridY));
            while (queue.Count > 0)
            {
                var (x, y) = queue.Dequeue();
                if (!map.InBounds(x, y) || map.IsSolid(x, y) || walked.Contains((x, y)) || !behind.Add((x, y))) continue;
                queue.Enqueue((x + 1, y)); queue.Enqueue((x - 1, y)); queue.Enqueue((x, y + 1)); queue.Enqueue((x, y - 1));
            }
        }
        for (int y = 3; y < map.Height; y++)
            for (int x = 0; x < map.Width; x++)
                if (!map.IsSolid(x, y) && map.GetWarpAt(x, y) == null && !map.Everyone.Any(n => n.GridX == x && n.GridY == y))
                    Assert.True(walked.Contains((x, y)) || behind.Contains((x, y)), $"{room}: the open tile {x},{y} is shut off from the lift");
        // and the pockets behind both counters are small: nobody is lost in a room behind a counter
        Assert.True(behind.Count <= 16, $"{room}: {behind.Count} tiles behind the counters");
    }

    /// <summary>
    /// A game saved on a floor before its second sitting, on a tile a fitting or a counter takes now or beyond today's
    /// walls, wakes on an open tile reached from the lift (SaveData.PlaceOn): the three imported stores' lifts put the
    /// player down by script, so no warp of theirs names the floor and the floor is stepped into from its own door.
    /// </summary>
    [Theory]
    [MemberData(nameof(FloorRooms))]
    public void AGameSavedOnATileTakenNowWakesWhereTheLiftIsReached(string room)
    {
        var map = MapDatabase.Get(room);
        var door = map.Warps.Single(w => w.TargetMap.Contains("Elevator"));
        var walked = WorldWalk.From(MapDatabase.Get, new MapSpot(room, door.SourceX, door.SourceY + 1, Direction.Down))[map];
        var taken = new List<(int X, int Y)> { (map.Width, 5), (map.Width + 1, map.Height - 2) };
        for (int y = 3; y < map.Height - 1; y++)
            for (int x = 1; x < map.Width - 1; x++)
                if (map.IsSolid(x, y)) taken.Add((x, y));
        foreach (var (x, y) in taken)
        {
            var old = new SaveData { CurrentMapName = room, PlayerGridX = x, PlayerGridY = y, PlayerFacing = Direction.Up, WorldVersion = SaveData.CurrentWorld };
            var woke = old.PlaceOn(MapDatabase.Get);
            Assert.Equal(room, woke.Map);
            Assert.True(walked.Contains((woke.X, woke.Y)), $"{room}: a save on {x},{y} wakes on {woke.X},{woke.Y}");
        }
    }

    public static IEnumerable<object[]> FloorRooms() => Rooms.Select(r => new object[] { r });

    /// <summary>The lift puts whoever rides it to a clothing floor down on the open tile inside that floor's door.</summary>
    [Theory]
    [InlineData("VeilstoneStoreElevator", "Attendant", "1", "VeilstoneStoreWear")]
    [InlineData("celadon_city_department_store_elevator", "Panel", "0", "CeladonCity_DepartmentStore_6F")]
    [InlineData("goldenrod_department_store_elevator", "Attendant", "0", "Goldenrod_DeptStore_7F")]
    [InlineData("lilycove_city_department_store_elevator", "Attendant", "0", "LilycoveCity_DepartmentStore_6F")]
    public void TheLiftPutsThePlayerDownInsideTheFloorsDoor(string place, string name, string answers, string room)
    {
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
        Run(ScriptLibrary.Default.In(place, name)!, place == "lilycove_city_department_store_elevator" ? new NPC { Name = "Lift Attendant" } : null, host);
        if (place == "lilycove_city_department_store_elevator") Run(ScriptLibrary.Default.In(place, "Out")!, host: host);
        string warp = host.Log.Single(l => l.StartsWith($"warp {room} ", StringComparison.Ordinal));
        var words = warp.Split(' ');
        int x = int.Parse(words[2]), y = int.Parse(words[3]);
        var map = Room(room);
        var door = map.Warps.Single(w => w.TargetMap.Contains("Elevator"));
        Assert.Equal((door.SourceX, door.SourceY + 1), (x, y));
        Assert.False(map.IsSolid(x, y));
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

    // ------------------------------------------------------------------ the open lands (WD7c)

    /// <summary>
    /// Each boutique stands behind the door of the building that stood shut: the door's box is in the building's front, its
    /// marker is walkable ground a path leads to, the room is the region's, and inside it both counters are spoken to
    /// across and every open tile is reached from the door.
    /// </summary>
    [Fact]
    public void TheOpenLandsBoutiquesAreBehindTheirStandingBuildingsDoors()
    {
        foreach (var (room, floor, region, place) in OpenShops)
        {
            var open = OpenOf(region);
            Assert.Contains(room, RegionDatabase.All.Single(r => r.Id.Equals(region, StringComparison.OrdinalIgnoreCase)).Maps);
            var door = Assert.Single(open.Doors, d => d.Room == room);
            Assert.Equal(place, door.Place);
            Assert.Null(door.OpenedBy);
            var building = Assert.Single(open.Buildings, b => b.Sign == "BOUTIQUE" && b.Box.Min.X <= door.Shape.Min.X && b.Box.Max.X >= door.Shape.Max.X && b.Box.Max.Z == door.Shape.Min.Z);
            Assert.Equal(BuildingKind.Shop, building.Kind);
            // ...and the building is drawn with its door where the way in is
            Assert.True(OpenBuildingKit.PlanOf(building, open.Doors).DoorBay >= 0, room);
            Assert.True(Reached(open, open.Marker(door.Out)!.Pos, place), $"{room}: its door is never come to");

            var map = Room(room);
            var way = Assert.Single(map.Warps);
            Assert.Equal((way.SourceX, way.SourceY - 1), (door.RoomX, door.RoomY));
            Assert.Equal(open.Name, way.TargetMap);
            Assert.Contains($"open Wardrobe {floor}", Run(ScriptLibrary.Default.In(room, "Clerk")!).Host.Log);
            Assert.Contains($"open Wardrobe dye:{floor}", Run(ScriptLibrary.Default.In(room, "Dyer")!).Host.Log);
            var walked = WorldWalk.From(name => name == room ? map : MapDatabase.Get(name), new MapSpot(room, door.RoomX, door.RoomY, Direction.Up))[map];
            foreach (var who in map.Everyone)
            {
                Assert.False(map.IsSolid(who.GridX, who.GridY), $"{room}: {who.Name} stands in something");
                if (who.Script is not ("Clerk" or "Dyer")) continue;
                var (dx, dy) = who.Facing switch { Direction.Up => (0, -1), Direction.Down => (0, 1), Direction.Left => (-1, 0), _ => (1, 0) };
                Assert.Equal(TileBehavior.Counter, map.BehaviourAt(who.GridX + dx, who.GridY + dy));
                Assert.Contains((who.GridX + 2 * dx, who.GridY + 2 * dy), walked);
                Assert.DoesNotContain((who.GridX, who.GridY), walked);
            }
            foreach (var sign in map.Signboards.Keys) Assert.Contains((sign.X, sign.Y + 1), walked);
        }
    }

    /// <summary>Whether a spot of an open map is walked to, with no power, from one of the markers of its place (or of any place, where it has none).</summary>
    private static bool Reached(OpenMap map, OpenPos at, string place)
    {
        var mesh = map.Land!.Nav!;
        var own = map.Markers.Where(m => map.AreaAt(m.Pos)?.Key == place && m.Pos.GroundDistanceSquared(at) > 0).ToList();
        lock (OpenRegions.Reading)
            return (own.Count > 0 ? own : map.Markers.ToList()).Any(m => NavPath.Find(mesh, m.Pos, at, OpenNavMesh.Allowed(MovementGrants.None)) != null);
    }

    /// <summary>
    /// Every garment of the open lands is given by someone standing on the land's map or lies there in a ball: on ground
    /// that is walked to, in the area whose script file holds its script, and a ball by its own flag, drawn as a monument
    /// that goes with the flag and never as a figure.
    /// </summary>
    [Theory]
    [InlineData("galar")]
    [InlineData("paldea")]
    public void EveryGarmentOfAnOpenLandIsComeToOnItsMap(string region)
    {
        var map = OpenOf(region);
        foreach (var (how, garment, script) in Handed().Where(h => ClothingDatabase.Get(h.Garment)!.Found == region))
        {
            var who = Assert.Single(map.People, p => p.Script == script.Name && p.Place == script.File);
            Assert.Equal(how == "find", who.Look == NPC.ItemBallType);
            Assert.Equal(script.File, map.AreaAt(who.Home)?.Key);
            // (a person written a little off the ground comes down onto it; a ball is drawn and picked up where it is written)
            (double Y, int Triangle)? foot;
            lock (OpenRegions.Reading) foot = map.Ground.Footing(who.Home.MetresX, who.Home.MetresZ, who.Home.MetresY + 1.5, who.Home.MetresY - 1.5, walkableOnly: true);
            Assert.True(foot is { } f && Math.Abs(f.Y - who.Home.MetresY) < (how == "find" ? 0.2 : 1), $"{garment}: {who.Key} is at {who.Home.MetresY}, the ground at {foot?.Y}");
            Assert.True(Reached(map, who.Home, who.Place), $"{garment}: {who.Key} of {who.Place} is never come to");
            if (how != "find")
            {
                Assert.NotEmpty(who.Lines);
                Assert.Null(who.HiddenBy);
                Assert.Null(who.ShownBy);
                continue;
            }
            string flag = $"FLAG_WD_FOUND_{garment.ToUpperInvariant()}";
            Assert.Equal(flag, who.HiddenBy);
            var ball = Assert.Single(map.Monuments, m => m.Kind == OpenMonumentKind.ItemBall && m.Name == "ball:" + who.Key);
            Assert.True(ball.IsPresent(_ => false));
            Assert.False(ball.IsPresent(f => f == flag));
            // Clear of the walls: no solid of the map over it
            Assert.DoesNotContain(map.Solids, s => who.Home.X >= s.Min.X && who.Home.X <= s.Max.X && who.Home.Z >= s.Min.Z && who.Home.Z <= s.Max.Z && who.Home.Y >= s.Min.Y - 500 && who.Home.Y <= s.Max.Y);
        }
    }

    [Fact]
    public void ABallOfAnOpenMapNamesItsScriptAndItsFlag()
    {
        static OpenPlaceFile Read(string more) => OpenPlaceFiles.Read($$"""{ "people": [ { "name": "parcel", "at": [1, 2, 3], "look": "ItemBall"{{more}} } ] }""", "places/test.json");
        var map = new OpenMap("Test", "Galar");
        OpenPlaceFiles.Lay(map, "test", Read(""", "script": "Find", "hiddenBy": "FLAG_X" """));
        Assert.Equal("ball:parcel", Assert.Single(map.Monuments).Name);
        Assert.Contains("script", Assert.Throws<InvalidDataException>(() => Read(""", "hiddenBy": "FLAG_X" """)).Message);
        Assert.Contains("hiddenBy", Assert.Throws<InvalidDataException>(() => Read(""", "script": "Find" """)).Message);
        Assert.Contains("nobody", Assert.Throws<InvalidDataException>(() => Read(""", "script": "Find", "hiddenBy": "FLAG_X", "moves": "wander" """)).Message);

        // Built without the graphics card: a ball resting on the ground, about half a metre across
        var into = new MeshBuilder();
        OpenMonumentArt.Build(map.Monuments[0], new KitBuilder(new ArtSheet(), 1f), into, 2f);
        Assert.InRange(into.VertexCount, 100, 2500);
        var ys = into.Vertices.Select(p => p.Y).ToList();
        Assert.InRange(ys.Min(), 1.98f, 2.03f);
        Assert.InRange(ys.Max(), 2.4f, 2.55f);
    }
}
