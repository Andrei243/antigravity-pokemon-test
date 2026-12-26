using System;
using System.Collections.Generic;
using System.Linq;
using Raylib_cs;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The second pass over the grid's regions (style guide, "Kinds of cave", "Houses of their own", "Crags and the edges of
/// woods"): each cave's stone and what stands and moves in it, each house's look, and what grows on the open country's rock.
/// </summary>
public class CavesAndHousesTests
{
    private static IEnumerable<Map> Caves => MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m.IsCave && !m.IsIndoors && !m.IsVoid);
    private static IEnumerable<Map> Houses => MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => HouseLooks.Of(m) != null);

    private static WildMoment At(Map map, float x, float z, double now) => new(map, x, z, 12f, FieldWeather.Clear, now, null, (a, b) => Relief.At(map, a, b));

    // ------------------------------------------------------------------ caves

    [Fact]
    public void EveryNameInTheTableOfCavesIsACaveOfTheWorld()
    {
        var keys = Caves.SelectMany(m => m.Areas.Select(a => a.Key).Append(m.Name)).ToHashSet(StringComparer.OrdinalIgnoreCase);
        foreach (var (part, _) in CaveKinds.Table) Assert.True(keys.Any(k => k.Contains(part, StringComparison.OrdinalIgnoreCase)), $"no cave is named after {part}");
        Assert.Equal(CaveKind.Earth, CaveKinds.OfKey("oreburgh_gate_1f"));
        Assert.Equal(CaveKind.Crystal, CaveKinds.OfKey("mt_coronet_2f"));
        Assert.Equal(CaveKind.Ice, CaveKinds.OfKey("ice_path_1f"));
        Assert.Equal(CaveKind.Fire, CaveKinds.OfKey("magma_hideout_1f"));
        Assert.Equal(CaveKind.Hall, CaveKinds.OfKey("hoenn_victory_road_1f"));
        Assert.Equal(CaveKind.Timber, CaveKinds.OfKey("bell_tower_3f"));
        Assert.Equal(CaveKind.Stone, CaveKinds.OfKey("wherever_else"));
        // No kind is without a cave but plain stone's own rule
        foreach (var kind in Enum.GetValues<CaveKind>()) Assert.Contains(Caves, m => CaveKinds.Of(m) == kind);
    }

    [Fact]
    public void WhatStandsInACaveHidesNobodyAndShutsNoWay()
    {
        int found = 0;
        foreach (var map in Caves.Where(m => m.CaveLook == CaveLook.Rock).Where((_, i) => i % 9 == 0))
        {
            var kind = CaveKinds.Of(map);
            for (int y = 0; y < map.Height; y++)
                for (int x = 0; x < map.Width; x++)
                {
                    if (CaveKinds.On(map, kind, x, y) is not { } it) continue;
                    found++;
                    Assert.Empty(map.WarpsAt(x, y));
                    // On the rock it is as tall as a person: nobody walks within three tiles behind it
                    if (map.IsSolid(x, y)) for (int up = 1; up <= 3; up++) Assert.False(map.InBounds(x, y - up) && map.IsWalkable(x, y - up), $"{map.Name}: a {it.Thing} at {x},{y} hides {x},{y - up}");
                    else Assert.True(it.Thing is CaveKinds.Thing.Torch or CaveKinds.Thing.Shards or CaveKinds.Thing.Caps or CaveKinds.Thing.Fern or CaveKinds.Thing.Bones or CaveKinds.Thing.Pebbles, $"{map.Name}: a {it.Thing} stands on the floor");
                    if (it.Thing == CaveKinds.Thing.Torch) Assert.True(CaveKinds.IsRock(map, x, y - 1), $"{map.Name}: a torch at {x},{y} hangs on nothing");
                }
        }
        Assert.True(found > 200, $"only {found} things in a ninth of the caves");
    }

    [Fact]
    public void EveryKindOfCaveHasItsOwnStoneAndCleanArt()
    {
        var floors = Enum.GetValues<CaveKind>().Select(k => CaveKinds.StoneOf(k).Floor).ToList();
        Assert.Equal(floors.Count, floors.Distinct().Count());
        foreach (var kind in Enum.GetValues<CaveKind>())
        {
            var stone = CaveKinds.StoneOf(kind);
            // The rock's top stays the cave's dark, never a second floor
            Assert.True(Light(stone.Top) < Light(stone.Floor) * 0.6f, $"{kind}: the rock's top is as light as its floor");
            Assert.True(Light(stone.FaceLit) > Light(stone.Face) && Light(stone.Face) > Light(stone.FaceDeep) && Light(stone.FaceDeep) > Light(stone.FaceCrack), $"{kind}: its face's shades are out of order");
            var face = CaveArt.Face(kind);
            Assert.Equal((32 * NatureArt.RockFaceTiles, NatureArt.FaceCap + NatureArt.FaceBody), (face.Width, face.Height));
            for (int y = 0; y < face.Height; y++) for (int x = 0; x < face.Width; x++) Assert.Equal(255, face.Get(x, y).A);
            var things = CaveArt.Things(kind);
            for (int cell = 0; cell < CaveArt.Cells; cell++) Assert.True(Painted(things, cell * CaveArt.Cell, CaveArt.Cell, CaveArt.CellTall) >= 12, $"{kind}: nothing in cell {(CaveKinds.Thing)cell}");
        }
    }

    [Fact]
    public void ACavesLifeIsTheSameHoweverOftenItIsAskedAndHoldsOnlySoMuch()
    {
        foreach (var name in new[] { "OreburghGate1F", "MtCoronet2F", "VictoryRoad1F", "RavagedPath" })
        {
            var map = MapDatabase.Get(name);
            int most = 0;
            for (int i = 0; i < 40; i++)
            {
                double now = 10 + i * 3.7;
                List<WildQuad> first = new(), again = new();
                CaveLife.Quads(At(map, map.Width / 2f, map.Height / 2f, now), first);
                CaveLife.Quads(At(map, map.Width / 2f, map.Height / 2f, now), again);
                Assert.Equal(first, again);
                most = Math.Max(most, first.Count);
            }
            Assert.InRange(most, 1, 260);
        }
    }

    [Fact]
    public void DaylightFallsInOnlyWhereACaveOpensOnTheOpen()
    {
        var gate = MapDatabase.Get("OreburghGate1F");
        var mouths = CaveLife.MouthsOf(gate);
        Assert.NotEmpty(mouths);
        foreach (var m in mouths) Assert.False(gate.IsSolid((int)m.X + m.InX, (int)m.Z + m.InZ), $"the light at {m.X},{m.Z} falls into the rock");
        Assert.Empty(CaveLife.MouthsOf(MapDatabase.Get("Sinnoh")));
        var shafts = new List<WorldRenderer.Shaft>();
        CaveLife.Skylights(MapDatabase.Get("MtCoronet2F"), CaveKind.Ice, 30, 30, 5, shafts);
        Assert.Empty(shafts);
    }

    // ------------------------------------------------------------------ houses

    [Fact]
    public void AHouseLooksTheSameOnAllItsFloorsAndARoomThatIsNoHouseHasNoLook()
    {
        Assert.Equal("Azalea_House", HouseLooks.HouseOf("Azalea_House_2F"));
        Assert.Equal("JubilifeCondominiums", HouseLooks.HouseOf("JubilifeCondominiums1F"));
        Assert.Equal("SootopolisCity_MysteryEventsHouse", HouseLooks.HouseOf("SootopolisCity_MysteryEventsHouse_B1F"));
        foreach (var house in Houses.GroupBy(m => (HouseLooks.HouseOf(m.Name), RegionDatabase.RegionOfMap(m.Name)?.Id)).Where(g => g.Count() > 1))
            Assert.Single(house.Select(HouseLooks.Of).Distinct());
        Assert.Null(HouseLooks.Of(MapDatabase.Get("PokemonCenter")));
        Assert.Null(HouseLooks.Of(MapDatabase.Get("Sinnoh")));
        foreach (var map in MapDatabase.MapNames.Select(MapDatabase.Get).Where(RoomInTheRound.Is)) Assert.Null(HouseLooks.Of(map));
        // Each region of the grid shows several, and not one more than another by far
        foreach (var region in new[] { "sinnoh", "kanto", "johto", "hoenn", "unova" })
        {
            var looks = Houses.Where(m => string.Equals(RegionDatabase.RegionOfMap(m.Name)?.Id, region, StringComparison.OrdinalIgnoreCase)).Select(m => HouseLooks.Of(m)!.Name).ToList();
            Assert.True(looks.Distinct().Count() >= 5, $"{region} has {looks.Distinct().Count()} looks");
            Assert.True(looks.GroupBy(l => l).Max(g => g.Count()) < looks.Count * 0.55, $"{region}: one look has more than half its houses");
        }
    }

    [Fact]
    public void EveryLooksWallAndFloorAreCleanPixelArtThatLinesUp()
    {
        foreach (var look in HouseLooks.All)
        {
            var wall = new PixelCanvas(64, PropModels.WallHeight);
            GroundBaker.PaintWall(wall, InteriorStyle.House, 0, null, null, look);
            for (int y = 0; y < wall.Height; y++) for (int x = 0; x < 48; x++) Assert.Equal(wall.Get(x, y), wall.Get(x + 16, y));
            Assert.True(Alone(wall) < 0.01, $"{look.Name}: its wall has specks");
            var floor = new PixelCanvas(256, 256);
            for (int y = 0; y < 256; y++) for (int x = 0; x < 256; x++) floor.SetRaw(x, y, HouseLooks.FloorTexel(look, x, y));
            Assert.True(Alone(floor) < 0.01, $"{look.Name}: its floor has specks");
        }
    }

    [Fact]
    public void ARugLiesOnTheFloorAndWhatHangsHangsOnABareWall()
    {
        int rugs = 0, hung = 0, windows = 0;
        foreach (var map in Houses)
        {
            var look = HouseLooks.Of(map)!;
            var (left, back) = map.RoomCorner();
            if (HouseLooks.RugOf(map, look) is { } rug)
            {
                rugs++;
                for (int y = rug.Y; y < rug.Y + rug.Height; y++)
                    for (int x = rug.X; x < rug.X + rug.Width; x++)
                    {
                        Assert.True(x >= left && x < map.Width - 1 && y >= back && y < map.Height - 1, $"{map.Name}: the rug runs out of the room at {x},{y}");
                        Assert.Null(map.GetWarpAt(x, y));
                    }
            }
            foreach (var (what, x, width) in HouseLooks.OnTheWalls(map, look))
            {
                hung++;
                if (what == HouseLooks.Hung.Window) windows++;
                for (int i = 0; i < width; i++)
                {
                    Assert.True(x + i >= left && x + i < map.Width - 1, $"{map.Name}: a {what} hangs off the wall");
                    Assert.NotEqual(TileType.Wall, map.GetGroundTile(x + i, back));
                    Assert.DoesNotContain(map.Props, p => x + i >= p.X && x + i < p.X + p.Width && p.Y <= back);
                }
            }
        }
        Assert.True(rugs > 60 && hung > 300 && windows > 60, $"{rugs} rugs, {hung} things hung, {windows} windows");
    }

    [Fact]
    public void ABlockOfAnImportedHouseIsFurnitureAndAHandMadeRoomsWallsAreWalls()
    {
        Assert.Empty(HouseLooks.BlocksOf(MapDatabase.Get("PlayerHouse")));
        int tables = 0;
        foreach (var map in Houses.Where(m => m.IsStreamed))
            foreach (var block in HouseLooks.BlocksOf(map))
            {
                if (block.Type == PropType.Table) tables++;
                for (int y = block.Y; y < block.Y + block.Depth; y++)
                    for (int x = block.X; x < block.X + block.Width; x++)
                    {
                        Assert.Equal(TileType.Wall, map.GetGroundTile(x, y));
                        Assert.Null(map.GetWarpAt(x, y));
                    }
            }
        Assert.True(tables > 20, $"{tables} tables");
    }

    [Fact]
    public void ATelevisionPlaysAndWhatHangsIsPainted()
    {
        var frames = Enumerable.Range(0, PropModels.TelevisionFrames).Select(f => { var c = new PixelCanvas(22, 20); PropModels.PaintTelevision(c, f); return c; }).ToList();
        for (int f = 1; f < frames.Count; f++) Assert.NotEqual(Texels(frames[f - 1]), Texels(frames[f]));
        // Every frame has the first's rim, as a face that moves must
        foreach (var frame in frames) for (int x = 0; x < 22; x++) { Assert.Equal(frames[0].Get(x, 0), frame.Get(x, 0)); Assert.Equal(frames[0].Get(x, 19), frame.Get(x, 19)); }
        foreach (var what in new[] { HouseLooks.Hung.Sea, HouseLooks.Hung.Peaks, HouseLooks.Hung.Ball, HouseLooks.Hung.Flowers })
        {
            var c = new PixelCanvas(26, 20);
            HouseLooks.PaintPicture(c, what);
            Assert.True(Alone(c) < 0.05, $"{what}: specks");
        }
    }

    // ------------------------------------------------------------------ the open country

    [Fact]
    public void WhatStandsOnACragHidesNobodyAndWhatLiesUnderTreesLiesOnLawn()
    {
        var sinnoh = MapDatabase.Get("Sinnoh");
        int crags = 0, woods = 0;
        for (int y = 300; y < 900; y += 1)
            for (int x = 100; x < 900; x += 3)
            {
                if (Crags.OnRock(sinnoh, x, y) is { })
                {
                    crags++;
                    for (int up = 1; up <= 3; up++) Assert.False(sinnoh.InBounds(x, y - up) && sinnoh.IsWalkable(x, y - up), $"a crag's tree at {x},{y} hides {x},{y - up}");
                }
                if (Crags.UnderTrees(sinnoh, x, y) is { } low)
                {
                    woods++;
                    Assert.Equal(TileType.Grass, sinnoh.GetGroundTile(x, y));
                    Assert.True(low.Thing >= Crags.Thing.Fern, $"a {low.Thing} stands on the lawn");
                }
            }
        Assert.True(crags > 50 && woods > 200, $"{crags} on crags, {woods} under trees");
    }

    [Fact]
    public void TheCragsArtIsWholeAndTheGroundsEdgesMeetAcrossChunks()
    {
        var face = Crags.Face();
        for (int y = 0; y < face.Height; y++) for (int x = 0; x < face.Width; x++) Assert.Equal(255, face.Get(x, y).A);
        var things = Crags.Things();
        for (int cell = 0; cell < Crags.Cells; cell++) Assert.True(Painted(things, cell * Crags.Cell, Crags.Cell, Crags.CellTall) >= 20, $"nothing in cell {(Crags.Thing)cell}");
        // The same ground baked in two windows, whose borders cut a wandering edge at different places
        var map = MapDatabase.Get("Sinnoh");
        var area = map.Areas.First(a => a.Key == "route_201");
        (int X, int Y) at = default;
        for (int y = 0; y < map.Height && at == default; y++) for (int x = 0; x < map.Width && at == default; x++) if (map.AreaAt(x, y) == area && map.GetGroundTile(x, y) == TileType.Path) at = (x, y);
        var one = PixelGround.Bake(map, new TileWindow(at.X - 6, at.Y - 6, 12, 12), 2, true, out _);
        var two = PixelGround.Bake(map, new TileWindow(at.X - 2, at.Y - 3, 8, 9), 2, true, out _);
        for (int y = 0; y < 8 * 32; y++) for (int x = 0; x < 8 * 32; x++) Assert.Equal(one.Get(x + 4 * 32, y + 3 * 32), two.Get(x, y));
    }

    // ------------------------------------------------------------------ helpers

    private static float Light(Color c) => 0.3f * c.R + 0.59f * c.G + 0.11f * c.B;

    private static int Painted(PixelCanvas c, int ox, int w, int h)
    {
        int n = 0;
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) if (c.Get(ox + x, y).A > 0) n++;
        return n;
    }

    private static string Texels(PixelCanvas c)
    {
        var all = new System.Text.StringBuilder();
        for (int y = 0; y < c.Height; y++) for (int x = 0; x < c.Width; x++) { var t = c.Get(x, y); all.Append(t.R).Append(',').Append(t.G).Append(',').Append(t.B).Append(' '); }
        return all.ToString();
    }

    // The share of texels none of whose eight neighbours has their colour
    private static float Alone(PixelCanvas c)
    {
        int alone = 0, all = 0;
        for (int y = 1; y < c.Height - 1; y++)
            for (int x = 1; x < c.Width - 1; x++)
            {
                var at = c.Get(x, y);
                if (at.A == 0) continue;
                all++;
                bool same = false;
                for (int dy = -1; dy <= 1 && !same; dy++)
                    for (int dx = -1; dx <= 1 && !same; dx++)
                    {
                        if (dx == 0 && dy == 0) continue;
                        var n = c.Get(x + dx, y + dy);
                        same = n.R == at.R && n.G == at.G && n.B == at.B && n.A == at.A;
                    }
                if (!same) alone++;
            }
        return all == 0 ? 0f : alone / (float)all;
    }
}
