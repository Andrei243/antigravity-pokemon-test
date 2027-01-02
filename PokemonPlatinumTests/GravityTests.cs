using PokemonPlatinumEngine.Audio;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using Xunit;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumTests;

/// <summary>The Distortion World's walls and ceilings that are walked on (style guide, "Where gravity turns"; docs/data-files.md, "Walls walked on").</summary>
public class GravityTests
{
    private static readonly string[] Walled = { "DistortionWorldB1F", "DistortionWorldB2F", "DistortionWorldB3F", "DistortionWorldB4F", "DistortionWorldTurnbackCaveRoom" };

    private static readonly Lazy<Dictionary<string, Map>> Maps = new(() => World.LoadAll().Single(w => w.Index.Region == "Sinnoh").BuildMaps().Where(m => Walled.Contains(m.Name)).ToDictionary(m => m.Name));

    public static IEnumerable<object[]> Every => Walled.Select(w => new object[] { w });

    private static HashSet<(int X, int Y)> Walk(Map map, (int X, int Y) from, TravelMode mode = TravelMode.OnFoot)
    {
        var seen = new HashSet<(int X, int Y)> { from };
        var open = new Queue<(int X, int Y)>(seen);
        while (open.Count > 0)
        {
            var (x, y) = open.Dequeue();
            foreach (Direction way in Enum.GetValues<Direction>())
                if (FieldMovement.Step(map, x, y, way, new Walker(mode, map.HeightAt(x, y))) is { Moves: true } step && seen.Add((step.X, step.Y))) open.Enqueue((step.X, step.Y));
        }
        return seen;
    }

    [Theory]
    [MemberData(nameof(Every))]
    public void EveryTurnLeadsOntoOpenStoneAndBack(string name)
    {
        var map = Maps.Value[name];
        var gravity = map.Gravity!;
        Assert.NotEmpty(gravity.Nets);
        foreach (var (from, to) in gravity.Ways)
        {
            Assert.False(map.IsSolid(from.X, from.Y), $"{name}: a turn is taken from the blocked tile {from}");
            Assert.False(map.IsSolid(to.X, to.Y), $"{name}: a turn comes to the blocked tile {to}");
            Assert.NotEqual(gravity.At(from.X, from.Y), gravity.At(to.X, to.Y));
            Assert.Contains((to, from), gravity.Ways);
        }
        // Each wall is laid among nothing, in chunks of its own, so that only the turns lead there
        foreach (var net in gravity.Nets)
        {
            Assert.True(net.X > gravity.FloorWidth && net.X + net.Cols < map.Width);
            for (int z = net.Z - 1; z <= net.Z + net.Rows; z++)
                foreach (int x in new[] { net.X - 1, net.X + net.Cols })
                    if (map.InBounds(x, z)) Assert.True(map.IsSolid(x, z));
        }
        Assert.Equal(map.BgmTrackAt(5, 5), map.BgmTrackAt(gravity.Nets[0].X, gravity.Nets[0].Z));
    }

    [Theory]
    [InlineData("DistortionWorldB1F", 12, 23, 12, 14)]
    [InlineData("DistortionWorldB2F", 16, 22, 16, 15)]
    [InlineData("DistortionWorldB3F", 10, 28, 10, 39)]
    [InlineData("DistortionWorldB4F", 48, 22, 109, 36)]
    [InlineData("DistortionWorldTurnbackCaveRoom", 48, 37, 48, 25)]
    public void AWallIsWalkedFromEndToEnd(string name, int x, int y, int toX, int toY) => Assert.Contains((toX, toY), Walk(Maps.Value[name], (x, y)));

    [Fact]
    public void AStepOntoAWallTakesNoRiderAndNobodysPlace()
    {
        var map = Maps.Value["DistortionWorldB1F"];
        var step = FieldMovement.Step(map, 12, 23, Direction.Left, new Walker(Height: map.HeightAt(12, 23)));
        Assert.Equal((StepKind.Turn, 76, 23), (step.Kind, step.X, step.Y));
        Assert.False(FieldMovement.Step(map, 12, 23, Direction.Left, new Walker(TravelMode.Cycling, map.HeightAt(12, 23))).Moves);
        // (north along the floor it is a step like any other)
        Assert.NotEqual(StepKind.Turn, FieldMovement.Step(map, 12, 23, Direction.Up, new Walker(Height: map.HeightAt(12, 23))).Kind);
    }

    [Fact]
    public void ThePlayerTurnsOverAndFacesUpTheWallOrOverItsTop()
    {
        var map = Maps.Value["DistortionWorldB2F"];
        var player = new Player(16, 22) { Facing = Direction.Left };
        void Go(Direction? way, int frames) { for (int i = 0; i < frames; i++) player.Advance(1f / 60f, map, way, false, null, null); }
        Go(Direction.Left, 2);
        Assert.NotNull(player.TurningOver);
        Go(null, 60);
        Assert.Equal((81, 22, Direction.Left), (player.GridX, player.GridY, player.Facing));
        Assert.Null(player.TurningOver);
        // Over its top onto the upper stones, whose way on is east
        player.SetPosition(73, 15, Direction.Left);
        Go(Direction.Left, 2);
        Go(null, 60);
        Assert.Equal((16, 15, Direction.Right), (player.GridX, player.GridY, player.Facing));
    }

    [Theory]
    [MemberData(nameof(Every))]
    public void TheWorldTurnsWithoutAJumpAndEndsUnderThePlayersFeet(string name)
    {
        var map = Maps.Value[name];
        var gravity = map.Gravity!;
        var view = new GravityView(gravity, map.GroundLevel);
        float Under(float x, float z) => Relief.At(map, x, z);
        foreach (var (from, to) in gravity.Ways)
        {
            view.Look(from.X + 0.5f, from.Y + 0.5f, Under(from.X + 0.5f, from.Y + 0.5f), Under, null);
            var (feet, roll, body) = (view.Feet, view.Roll, view.Body);
            for (int i = 0; i <= 40; i++)
            {
                view.Look(0f, 0f, 0f, Under, (from, to, i / 40f));
                Assert.True(Vector3.Distance(feet, view.Feet) < 0.16f, $"{name}: the feet jump {Vector3.Distance(feet, view.Feet):F2} at {i} from {from} to {to}");
                Assert.True(MathF.Abs(view.Roll - roll) < 0.1f && MathF.Abs(view.Body - body) < 0.1f);
                (feet, roll, body) = (view.Feet, view.Roll, view.Body);
            }
            view.Look(to.X + 0.5f, to.Y + 0.5f, Under(to.X + 0.5f, to.Y + 0.5f), Under, null);
            Assert.True(Vector3.Distance(feet, view.Feet) < 0.01f && MathF.Abs(view.Roll - roll) < 0.01f);
        }
        // Far from any turn the one underfoot lies as ground does, and a floor is drawn exactly as ever
        foreach (var net in gravity.Nets)
        {
            float x = net.X + net.Cols / 2f, z = net.Z + net.Rows / 2f;
            view.Look(x, z, net.Level - map.GroundLevel, Under, null);
            var (at, lean) = view.Place(new Vector3(x, net.Level - map.GroundLevel, z));
            Assert.True(Vector3.Distance(at, view.Feet) < 0.001f);
            Assert.True(MathF.Abs(lean) < 1f);
        }
        view.Look(30f, 5f, 0f, Under, null);
        Assert.Equal(0f, view.Roll);
        Assert.Equal(Matrix4x4.Identity, view.Of(-1));
    }

    [Fact]
    public void AWallStandsAtTheFloorsEdgeAndACeilingHangsOverIt()
    {
        var map = Maps.Value["DistortionWorldB4F"];
        var (wall, ceiling) = (map.Gravity!.Nets[0], map.Gravity.Nets[1]);
        var view = new GravityView(map.Gravity, map.GroundLevel);
        view.Look(20f, 40f, 0f, (x, z) => Relief.At(map, x, z), null);
        float floor = wall.Level - map.GroundLevel;
        var foot = view.Place(new Vector3(wall.X + 0.5f, floor, 25.5f)).At;
        Assert.True(Vector3.Distance(foot, new Vector3(49f, floor + 0.5f, 25.5f)) < 0.001f, $"the wall's foot is at {foot}");
        var over = view.Place(new Vector3(ceiling.X + 2.5f, floor, 30.5f)).At;
        Assert.True(Vector3.Distance(over, new Vector3(46.5f, floor + 9f, 30.5f)) < 0.001f, $"the ceiling is at {over}");
        // The water on it is surfed on, and falls into B5F's pool, which rises to it
        Assert.True(map.IsDeepWater(107, 43));
        Assert.Equal(("DistortionWorldB5F", 46, 43), (map.GetWarpAt(105, 43)!.TargetMap, map.GetWarpAt(105, 43)!.TargetX, map.GetWarpAt(105, 43)!.TargetY));
        Assert.Contains((105, 43), Walk(map, (107, 38), TravelMode.Surfing));
        Assert.DoesNotContain((105, 43), Walk(map, (48, 22)));
    }

    [Theory]
    [MemberData(nameof(Every))]
    public void NothingTallStandsOutOverAWall(string name)
    {
        var map = Maps.Value[name];
        foreach (var net in map.Gravity!.Nets.Where(n => n.Side != GravitySide.Ceiling))
            for (int z = net.Z; z < net.Z + net.Rows; z++)
                for (int i = 0; i < 6; i++)
                {
                    int x = net.Side == GravitySide.West ? (int)net.Edge + i : (int)net.Edge - 1 - i;
                    Assert.Empty(Distortion.ColumnsAt(map, x, z));
                    Assert.NotEqual(TileType.Tree, map.GetGroundTile(x, z));
                }
    }

    [Fact]
    public void GiratinaIsVastInItsOwnRoomAndAsEverElsewhere()
    {
        var room = new Map(8, 8) { Name = "DistortionWorldGiratinaRoom", Setting = MapSetting.Void };
        string vast = FieldSprites.NameOn(room, "Giratina-Origin", false);
        Assert.Equal("Giratina-Origin", FieldSprites.ModelOf(vast));
        Assert.True(FieldSprites.HeightOf(vast) > 5f);
        Assert.Equal(FieldSprites.Vast, FieldSprites.GrownClassOf(FieldSprites.HeightOf(vast)));
        // A guardian of the lakes is as tall as a child there, and its own small self anywhere else
        string keeper = FieldSprites.NameOn(room, "Mesprit", false);
        Assert.Equal("Mesprit", FieldSprites.ModelOf(keeper));
        Assert.InRange(FieldSprites.HeightOf(keeper), 1.2f, 1.42f);
        Assert.Equal(FieldSprites.Medium, FieldSprites.GrownClassOf(FieldSprites.HeightOf(keeper)));
        Assert.Equal("Mesprit", FieldSprites.NameOn(new Map(8, 8) { Name = "VerityCavern", Setting = MapSetting.Cave }, "Mesprit", false));
        var cave = new Map(8, 8) { Name = "TurnbackCaveGiratinaRoom", Setting = MapSetting.Cave };
        Assert.InRange(FieldSprites.HeightOf(FieldSprites.NameOn(cave, "Giratina", false)), 3f, 4f);
        Assert.Equal("Giratina", FieldSprites.NameOn(new Map(8, 8) { Name = "VerityCavern", Setting = MapSetting.Cave }, "Giratina", false));
        // A tall Pokémon of a grown region keeps the card it had
        Assert.Equal(FieldSprites.Giant, FieldSprites.GrownClassOf(3.7f));
    }

    [Fact]
    public void TheStonesComeUpOverTheGapThatIsJumpedAndNothingTallHidesAGuardian()
    {
        var map = World.LoadAll().Single(w => w.Index.Region == "Sinnoh").BuildMaps().Single(m => m.Name == "DistortionWorldB6F");
        var stones = Distortion.SteppingStones(map.Name);
        Assert.Equal(2, stones.Length);
        foreach (var (x, z, half, from) in stones)
        {
            // Each whole on its own tile of nothing, at the height of ground beside the gap
            Assert.Equal(TileType.Void, map.GetGroundTile((int)x, (int)z));
            Assert.True((int)(x - half) == (int)x && (int)(x + half) == (int)x && (int)(z - half) == (int)z && (int)(z + half) == (int)z);
            Assert.False(map.IsSolid(from.X, from.Y));
        }
        Assert.Empty(Distortion.SteppingStones("DistortionWorldB5F"));
        var keepers = map.Everyone.Where(n => n.IsPokemon).ToList();
        Assert.Equal(3, keepers.Count);
        foreach (var keeper in keepers)
        {
            Assert.NotNull(Distortion.Keeper(keeper.Species!));
            for (int z = keeper.GridY; z <= keeper.GridY + 3; z++) Assert.Empty(Distortion.ColumnsAt(map, keeper.GridX, z));
        }
        Assert.Equal(3, map.Everyone.Count(n => Distortion.AtRest(n.Key) != null));
    }

    [Theory]
    [InlineData(Direction.Left)]
    [InlineData(Direction.Right)]
    [InlineData(Direction.Up)]
    [InlineData(Direction.Down)]
    public void GiratinaGoesOverTheWholePictureAndIsOutOfItAtEachEnd(Direction way)
    {
        // In shares of the picture's width, from its middle: half of it is 0.5 across and 0.28 down
        var body = new Vector2[84];
        bool InSight(Vector2 p) => MathF.Abs(p.X) < 0.5f && MathF.Abs(p.Y) < 0.28f;
        Distortion.GoesOver(0f, way, body);
        Assert.DoesNotContain(body, InSight);
        Distortion.GoesOver(1f, way, body);
        Assert.DoesNotContain(body, InSight);
        Distortion.GoesOver(0.5f, way, body);
        Assert.Contains(body, InSight);
        var on = body[0] - body[20];
        Assert.True(way switch { Direction.Left => on.X < 0, Direction.Right => on.X > 0, Direction.Up => on.Y < 0, _ => on.Y > 0 });
    }

    [Fact]
    public void EveryFloorHasASkyOfItsOwnThatGrowsRedTowardGiratina()
    {
        var floors = new[] { "1F", "B1F", "B2F", "B3F", "B4F", "B5F", "B6F", "B7F", "GiratinaRoom" }.Select(f => Distortion.SkyOf("DistortionWorld" + f)).ToList();
        Assert.Equal(floors.Count, floors.Distinct().Count());
        for (int i = 1; i < floors.Count; i++) Assert.True(floors[i].Red >= floors[i - 1].Red);
        Assert.Equal(1f, floors[^1].Red);
    }

    [Fact]
    public void AStepSendsLightThroughTheSeamsAndItIsGoneInAMoment()
    {
        // The runs of a tile are its seams, texel for texel, and never longer than four
        foreach (bool rock in new[] { false, true })
        {
            var runs = Distortion.SeamsOf(7, 11, rock);
            Assert.NotEmpty(runs);
            Assert.All(runs, r => Assert.InRange(r.Long, 1, 4));
            int seams = 0;
            for (int y = 0; y < 32; y++) for (int x = 0; x < 32; x++) if (Distortion.SeamAt(7 * 32 + x, 11 * 32 + y, rock)) seams++;
            Assert.Equal(seams, runs.Sum(r => r.Long));
        }
        var life = new FieldLife();
        var map = new Map(12, 12) { Setting = MapSetting.Void };
        life.Footstep(map, 5, 5, Direction.Up, false, TravelMode.OnFoot);
        Assert.Single(life.Waves);
        for (int i = 0; i < 40; i++) life.Wave(3f, 3f, 12f);
        Assert.InRange(life.Waves.Count, 2, 8);
        // None on any other ground
        var field = new FieldLife();
        field.Footstep(new Map(12, 12), 5, 5, Direction.Up, false, TravelMode.OnFoot);
        Assert.Empty(field.Waves);
    }

    [Fact]
    public void LightningIsSeenForAMomentAndItsThunderComesAfterIt()
    {
        var path = new Vector2[13];
        double strikes = Distortion.BoltEvery * 3 - 8.0;
        Assert.Equal(0f, Distortion.Bolt(strikes - 0.05, path));
        Assert.Equal(1f, Distortion.Bolt(strikes + 0.02, path));
        Assert.Equal(0f, Distortion.Bolt(strikes + Distortion.BoltFor + 0.01, path));
        Assert.False(Distortion.ThunderBetween(strikes, strikes + 1.4));
        Assert.True(Distortion.ThunderBetween(strikes + 1.4, strikes + 1.6));
    }

    [Fact]
    public void TheEmptinessIsHeardInTheDistortionWorldAlone()
    {
        Assert.Equal(AmbienceBed.Void, Assert.Single(FieldAmbience.Around(new Map(8, 8) { Setting = MapSetting.Void }, 3, 3)).Bed);
        Assert.DoesNotContain(FieldAmbience.Around(new Map(8, 8) { Setting = MapSetting.Cave }, 3, 3), l => l.Bed == AmbienceBed.Void);
    }

    [Fact]
    public void TheFallStandsInTheWaterItIsSurfedIntoOnBothFloors()
    {
        var world = World.LoadAll().Single(w => w.Index.Region == "Sinnoh");
        foreach (var map in world.BuildMaps().Where(m => m.Name is "DistortionWorldB4F" or "DistortionWorldB5F"))
        {
            var fall = Distortion.FallOn(map.Name)!.Value;
            var ways = map.Warps.Where(w => map.IsDeepWater(w.SourceX, w.SourceY)).ToList();
            Assert.Equal(4, ways.Count);
            Assert.All(ways, w => Assert.True(w.SourceX >= fall.X - 0.01f && w.SourceX < fall.X + fall.Wide && w.SourceY >= fall.Z - 0.5f && w.SourceY < fall.Z + fall.Deep));
        }
        Assert.Null(Distortion.FallOn("DistortionWorldB6F"));
    }
}
