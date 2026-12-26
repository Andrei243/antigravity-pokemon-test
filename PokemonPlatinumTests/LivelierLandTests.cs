using System.Numerics;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Raylib_cs;

namespace PokemonPlatinumTests;

/// <summary>Livelier land in the grid's regions (style guide, "Livelier land"): what stands and moves there, with no window.</summary>
public class LivelierLandTests
{
    private static WildMoment At(Map map, float x, float z, double now, float hour = 12f, FieldWeather weather = FieldWeather.Clear) =>
        new(map, x, z, hour, weather, now, null, (px, pz) => Relief.At(map, px, pz));

    private static (Map Map, float X, float Z) Middle(string map, string area)
    {
        var m = MapDatabase.Get(map);
        var b = m.AreaBounds(area)!.Value;
        var here = m.FindArea(area);
        var open = new List<(int X, int Y)>();
        for (int y = b.Y; y < b.Y + b.Height; y++)
            for (int x = b.X; x < b.X + b.Width; x++)
                if (m.AreaAt(x, y) == here && m.IsWalkable(x, y)) open.Add((x, y));
        double cx = open.Average(t => t.X), cy = open.Average(t => t.Y);
        var (sx, sy) = open.MinBy(t => (t.X - cx) * (t.X - cx) + (t.Y - cy) * (t.Y - cy));
        return (m, sx + 0.5f, sy + 0.5f);
    }

    [Fact]
    public void EverySpeciesThatStandsAboutIsInTheData()
    {
        // (a name the data lacks would be drawn as the stand-in: found in Celadon City on the first look)
        foreach (var (region, species) in FieldCritters.Everyone())
        {
            Assert.True(PokemonDatabase.GetAll().Any(s => s.Name == species), $"{region}: {species}");
            Assert.NotNull(RegionDatabase.Get(region.ToLowerInvariant()) ?? RegionDatabase.Get(region));
        }
    }

    [Fact]
    public void EveryGroveIsAnAreaOfTheWorld()
    {
        var keys = MapDatabase.MapNames.SelectMany(n => MapDatabase.Get(n).Areas).Select(a => a.Key).ToHashSet(StringComparer.OrdinalIgnoreCase);
        foreach (string key in Groves.Areas.Keys) Assert.Contains(key, keys);
        Assert.Equal(Grove.None, Groves.Of("route_201"));
        Assert.Equal(Grove.None, Groves.Of(null));
    }

    [Fact]
    public void AMomentIsTheSameHoweverOftenItIsAskedAndNothingOfTheOpenLivesInARoomOrACavesAir()
    {
        var (map, x, z) = Middle("Sinnoh", "route_201");
        List<WildQuad> first = new(), again = new();
        FieldWildlife.Quads(At(map, x, z, 123.4), first);
        FieldWildlife.Quads(At(map, x, z, 123.4), again);
        Assert.NotEmpty(first);
        Assert.Equal(first, again);

        var cave = new List<WildQuad>();
        FieldWildlife.Quads(At(MapDatabase.Get("OreburghGate1F"), 16, 22, 50), cave);
        // A cave's own life (CaveLife) and nothing of the open's: no butterfly, bird, petal or fish
        Assert.NotEmpty(cave);
        Assert.All(cave, q => Assert.DoesNotContain(q.Cell, new[] { WildlifeArt.Butterfly, WildlifeArt.Dragonfly, WildlifeArt.Petal, WildlifeArt.Bird, WildlifeArt.Leaf, WildlifeArt.Deep }));

        var room = new List<WildQuad>();
        FieldWildlife.Quads(At(MapDatabase.Get("PlayerHouse"), 5, 5, 50), room);
        Assert.Empty(room);
    }

    [Fact]
    public void ButterfliesFlyByDayFirefliesByNightAndNeitherInTheRain()
    {
        var (map, x, z) = Middle("FloaromaMeadow", "floaroma_meadow");
        bool Any(float hour, FieldWeather weather, Func<int, bool> cell)
        {
            for (int t = 0; t < 40; t++)
            {
                var quads = new List<WildQuad>();
                FieldWildlife.Quads(At(map, x, z, t * 0.5, hour, weather), quads);
                if (quads.Any(q => cell(q.Cell))) return true;
            }
            return false;
        }
        static bool Butterfly(int cell) => cell is >= WildlifeArt.Butterfly and < WildlifeArt.Dragonfly;
        static bool Firefly(int cell) => cell == WildlifeArt.Halo;
        Assert.True(Any(12f, FieldWeather.Clear, Butterfly));
        Assert.False(Any(12f, FieldWeather.Clear, Firefly));
        Assert.True(Any(22f, FieldWeather.Clear, Firefly));
        Assert.False(Any(22f, FieldWeather.Clear, Butterfly));
        Assert.False(Any(12f, FieldWeather.Rain, Butterfly));
        Assert.False(Any(22f, FieldWeather.Rain, Firefly));
        // Its trees shed petals, a wood without a grove none
        Assert.True(Any(12f, FieldWeather.Clear, c => c is WildlifeArt.Petal or WildlifeArt.Petal + 1));
    }

    [Fact]
    public void TheFieldsAirHoldsOnlySoMuch()
    {
        foreach (var (map, area) in new[] { ("Sinnoh", "route_201"), ("FloaromaMeadow", "floaroma_meadow"), ("EternaForest", "eterna_forest"), ("LakeVerity", "lake_verity_low_water") })
        {
            var m = MapDatabase.Get(map);
            string key = m.FindArea(area) != null ? area : m.Areas[0].Key;
            var (_, x, z) = Middle(map, key);
            foreach (float hour in new[] { 8f, 13f, 22f })
                for (int t = 0; t < 60; t += 3)
                {
                    var quads = new List<WildQuad>();
                    FieldWildlife.Quads(At(m, x, z, t, hour), quads);
                    Assert.InRange(quads.Count, 0, 200);
                }
        }
    }

    [Fact]
    public void SmallPokemonStandAboutAndAreOffAsSomeoneComesNear()
    {
        var (map, x, z) = Middle("Sinnoh", "route_201");
        var critters = new FieldCritters();
        List<Critter> about = new();
        List<WildQuad> quads = new();
        critters.Gather(At(map, x, z, 10), "Sinnoh", about, quads);
        var standing = about.Where(c => !float.IsNaN(c.Floor)).ToList();
        Assert.NotEmpty(standing);
        foreach (var c in standing)
        {
            Assert.True(map.IsWalkable((int)MathF.Floor(c.At.X), (int)MathF.Floor(c.At.Z)), $"{c.Species} at {c.At}");
            Assert.NotEqual(TileType.TallGrass, map.GetGroundTile((int)MathF.Floor(c.At.X), (int)MathF.Floor(c.At.Z)));
        }

        // Someone walks up to the nearest of them: a moment later its group is on the way, and two seconds on it is gone
        var near = standing.MinBy(c => Vector2.Distance(new(c.At.X, c.At.Z), new(x, z)));
        int Here(double now)
        {
            about.Clear(); quads.Clear();
            critters.Gather(At(map, near.At.X + 2f, near.At.Z, now), "Sinnoh", about, quads);
            return about.Count(c => !float.IsNaN(c.Floor) && Vector2.Distance(new(c.At.X, c.At.Z), new(near.At.X, near.At.Z)) < 3f);
        }
        Here(10.02);
        Assert.Equal(0, Here(13.5));

        // Nobody is named for a region the game doesn't know, and nobody is about in a storm
        about.Clear();
        critters.Gather(At(map, x, z, 10), "Nowhere", about, quads);
        Assert.Empty(about);
        critters.Clear();
        critters.Gather(At(map, x, z, 10, weather: FieldWeather.Thunderstorm), "Sinnoh", about, quads);
        Assert.Empty(about);
    }

    [Fact]
    public void ShaftsFallOnlyInAWoodBesideItsTrees()
    {
        var (forest, x, z) = Middle("EternaForest", "eterna_forest");
        var shafts = new List<WorldRenderer.Shaft>();
        for (int dx = -20; dx <= 20; dx += 10) WorldRenderer.ShaftsIn(forest, x + dx, z, 5, shafts);
        Assert.NotEmpty(shafts);
        Assert.All(shafts, s => Assert.False(forest.GetGroundTile((int)s.X, (int)s.Z) is TileType.Tree or TileType.TreeTrunk));
        Assert.All(shafts, s => Assert.InRange(s.Strength, 0f, 1f));

        var (route, rx, rz) = Middle("Sinnoh", "route_201");
        shafts.Clear();
        WorldRenderer.ShaftsIn(route, rx, rz, 5, shafts);
        Assert.Empty(shafts);
        Assert.Equal(0f, WorldRenderer.ShaftLight(23f).Strength);
        Assert.True(WorldRenderer.ShaftLight(7f).Strength > WorldRenderer.ShaftLight(13f).Strength);
    }

    [Fact]
    public void TheTallGrassGrowsInDriftsThatMeetAcrossChunks()
    {
        float low = 1f, high = 0f;
        for (int i = 0; i < 400; i++)
        {
            float d = MapScene.GrassDrift(i * 0.7f, i * 0.31f);
            Assert.InRange(d, 0f, 1f);
            low = MathF.Min(low, d); high = MathF.Max(high, d);
        }
        Assert.True(low < 0.15f && high > 0.85f, $"{low:F2} to {high:F2}");
    }

    [Fact]
    public void PavingIsLaidOutByThePlaceAndTheSameEachTime()
    {
        var a = PixelGround.PavingLook.Of("hearthome_city");
        Assert.Equal(a, PixelGround.PavingLook.Of("hearthome_city"));
        Assert.True(PixelGround.PavingLook.Of("spear_pillar").Ancient);
        Assert.True(PixelGround.PavingLook.Of("spear_pillar_dialga").Ancient);
        Assert.False(a.Ancient);
        // A room's paving, which names no place, is the plain slabs it always was: no course, no crack
        var plain = new PixelCanvas(32, 32);
        PixelGround.PaintPaving(plain, 0, 0, 0, 0, true, true, true, true);
        var laid = new PixelCanvas(32, 32);
        PixelGround.PaintPaving(laid, 0, 0, 0, 0, true, true, true, true, a);
        Assert.NotEqual(plain.Get(3, 3), laid.Get(3, 3));
        Assert.Contains(plain.Get(3, 3), new[] { new Color(204, 206, 214, 255), new Color(194, 198, 208, 255) });
    }

    [Fact]
    public void TheAtlasDrawsEveryCellInsideItsSquare()
    {
        var atlas = WildlifeArt.Atlas();
        for (int cell = 0; cell < WildlifeArt.Cells; cell++)
        {
            int ox = cell % WildlifeArt.Columns * WildlifeArt.Cell, oy = cell / WildlifeArt.Columns * WildlifeArt.Cell, painted = 0;
            for (int y = 0; y < WildlifeArt.Cell; y++)
                for (int x = 0; x < WildlifeArt.Cell; x++)
                    if (atlas.Get(ox + x, oy + y).A > 0) painted++;
            Assert.True(painted >= 4, $"cell {cell} is empty");
            Assert.True(painted < WildlifeArt.Cell * WildlifeArt.Cell * 3 / 4, $"cell {cell} fills its square");
        }
    }

    [Fact]
    public void NimbasasGreatWheelStandsOnItsStationAndTurnsWithEveryCabinUpright()
    {
        var park = MapDatabase.Get("NimbasaCity_AmusementPark");
        var hall = Assert.Single(FerrisWheel.On(park));
        Assert.Equal("FERRIS WHEEL", hall.Sign);
        var style = BuildingArt.StyleOf(hall, park.ArchitectureAt(hall.X0, hall.Y1));
        // It stands on the roof it is told stands there, and its lowest cabin clears it
        Assert.Equal(RoofShape.Flat, style.Roof);
        Assert.Equal(FerrisWheel.RoofHeight, style.WallHeight / 32f);
        Assert.True(FerrisWheel.HubHeight - FerrisWheel.Radius - 0.86f > 0f);
        // Once round in its own time, and the same at the same moment
        float turn = FerrisWheel.TurnAt(12.0);
        Assert.Equal(turn, FerrisWheel.TurnAt(12.0 + FerrisWheel.TurnSeconds), 3);
        var cabins = FerrisWheel.CabinsAt(turn).ToList();
        Assert.Equal(FerrisWheel.Cabins, cabins.Count);
        Assert.All(cabins, c => Assert.Equal(FerrisWheel.Radius, Vector2.Distance(c.Foot + new Vector2(0f, 0.86f), new Vector2(0f, FerrisWheel.HubHeight)), 3));
        // Half its bulbs are lit at any moment, and the light goes round
        int lit = FerrisWheel.BulbsAt(turn, 1.0).Count(b => b.Lit == 1f);
        Assert.Equal(FerrisWheel.Bulbs / 2, lit);
        Assert.NotEqual(FerrisWheel.BulbsAt(turn, 1.0).Select(b => b.Lit), FerrisWheel.BulbsAt(turn, 1.3).Select(b => b.Lit));
        Assert.Empty(FerrisWheel.On(MapDatabase.Get("Sinnoh")));
    }

    [Fact]
    public void NoLawnShowsBetweenAPathAndItsPavingNorAlongAHouseInAStreet()
    {
        // Undella Town: paved streets, a path of earth through them, houses on both
        var map = MapDatabase.Get("Unova");
        var b = map.AreaBounds("undella_town")!.Value;
        var window = new TileWindow(b.X, b.Y, b.Width, b.Height);
        var ground = PixelGround.Bake(map, window, PixelGround.ChunkPad, worldSeeds: true, out _);
        bool Is(int x, int y, params TileType[] types) => map.InBounds(x, y) && types.Contains(map.GetGroundTile(x, y));
        bool House(int x, int y) => MapStructures.IsBuildingTile(map, x, y);
        bool Green(int x, int y, int tx, int ty) { var c = ground.Get((x - b.X) * 32 + tx, (y - b.Y) * 32 + ty); return c.G > c.R + 20 && c.G > c.B + 20; }
        TileType[] lawn = { TileType.Grass, TileType.FlowerGrass, TileType.TallGrass, TileType.Tree, TileType.TreeTrunk };
        bool NearLawn(int x, int y, int reach) { for (int dy = -reach; dy <= reach; dy++) for (int dx = -reach; dx <= reach; dx++) if (Is(x + dx, y + dy, lawn)) return true; return false; }
        int corners = 0, feet = 0;
        for (int y = b.Y + 1; y < b.Y + b.Height - 1; y++)
            for (int x = b.X + 1; x < b.X + b.Width - 1; x++)
            {
                if (Is(x, y, TileType.Path) && !NearLawn(x, y, 2))
                    foreach (var (dx, dy) in new[] { (-1, -1), (1, -1), (-1, 1), (1, 1) })
                        if (Is(x + dx, y, TileType.Paving) && Is(x, y + dy, TileType.Paving) && Is(x + dx, y + dy, TileType.Paving))
                        {
                            corners++;
                            Assert.False(Green(x, y, dx < 0 ? 1 : 30, dy < 0 ? 1 : 30), $"lawn in the corner of the path at {x}, {y}");
                        }
                if (House(x, y) && !House(x - 1, y) && Is(x - 1, y, TileType.Paving, TileType.Path) && !NearLawn(x, y, 1))
                {
                    feet++;
                    Assert.False(Green(x, y, 1, 16), $"lawn along the house at {x}, {y}");
                }
            }
        Assert.True(corners > 0 && feet > 0, $"{corners} corners, {feet} feet of houses");
    }
}
