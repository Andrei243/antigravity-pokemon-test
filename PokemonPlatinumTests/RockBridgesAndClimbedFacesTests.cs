using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Overworld;
using Direction = PokemonPlatinumEngine.Data.Direction;

namespace PokemonPlatinumTests;

/// <summary>
/// The bridges of a cave's own rock and the faces climbed with Rock Climb (style guide, "Caves" and "Relief"; found by the
/// user in Mt. Coronet, 2026-12-29: a bridge that was a wall, and a face that looked like any other). Read only.
/// </summary>
public class RockBridgesAndClimbedFacesTests
{
    private static (int X, int Y, float Height) Walk(Map map, int x, int y, Direction way, int steps)
    {
        float height = map.HeightAt(x, y);
        for (int i = 0; i < steps; i++)
        {
            var step = FieldMovement.Step(map, x, y, way, new Walker(Height: height));
            Assert.True(step.Kind == StepKind.Walk, $"{map.Name} {x},{y} at {height}: {step.Obstacle}");
            (x, y, height) = (step.X, step.Y, step.Height);
        }
        return (x, y, height);
    }

    [Fact]
    public void MtCoronetsRockBridgesAreWalkedUnderAndOver()
    {
        var floor = MapDatabase.Get("MtCoronet2F");
        // The one of the west room: under it from its south, over it from side to side
        Assert.Equal((8, 35, 1f), Walk(floor, 8, 39, Direction.Up, 4));
        Assert.Equal((5, 37, 3f), Walk(floor, 11, 37, Direction.Left, 6));
        // The wide one between the floor's two halves
        Assert.Equal((19, 31, 1f), Walk(floor, 19, 27, Direction.Down, 4));
        Assert.Equal((24, 29, 3f), Walk(floor, 14, 29, Direction.Right, 10));
        // Whoever goes under is hidden by it, and whoever stands on it isn't
        Assert.NotNull(Relief.DeckOver(floor, 8.5f, 37.5f, 1f - floor.GroundLevel));
        Assert.Null(Relief.DeckOver(floor, 8.5f, 37.5f, 3f - floor.GroundLevel));
    }

    [Fact]
    public void AFloorHiddenUnderATerraceStaysHidden()
    {
        // Victory Road's lower floor runs on under this terrace in the world's plates, shut in by rock on every side
        var road = MapDatabase.Get("VictoryRoad1F");
        for (int y = 62; y <= 63; y++)
            for (int x = 13; x <= 17; x++)
                Assert.Equal((1f, (float?)null), (road.HeightAt(x, y), road.DeckAt(x, y)));
        // and the water over Tohjo Falls' passage is no bridge
        Assert.Null(MapDatabase.Get("TohjoFalls").DeckAt(27, 12));
    }

    [Fact]
    public void EveryFaceThatIsClimbedLiesOnItsOwnSlopeWithNothingOnIt()
    {
        int faces = 0;
        foreach (var map in MapDatabase.MapNames.Select(MapDatabase.Get).Where(m => m.IsStreamed))
        {
            var climbed = new HashSet<(int, int)>();
            for (int y = 0; y < map.Height; y++)
                for (int x = 0; x < map.Width; x++)
                {
                    var behaviour = map.BehaviourAt(x, y);
                    if (!FieldMovement.IsRockFace(behaviour)) continue;
                    faces++;
                    climbed.Add((x, y));
                    Assert.True(map.IsSolid(x, y) && map.GetGroundTile(x, y) is TileType.Rock or TileType.CaveWall, $"{map.Name} {x},{y}");
                    var (slopeX, slopeZ) = map.SlopeAt(x, y);
                    Assert.True((behaviour == TileBehavior.RockClimbEastWest ? slopeX : slopeZ) != 0f, $"{map.Name} {x},{y} is stood up as a wall");
                    // As a wall's edge it is never broken or stepped, and the sheet of holds lies flat along it
                    Assert.False(Ridges.IsRock(map, x, y));
                    var (nw, ne, sw, se) = Relief.Corners(map, x, y);
                    Assert.Equal(nw - sw, ne - se, 3);
                }
            Assert.DoesNotContain(map.Props, p => p.Type is PropType.Fence or PropType.LampPost && climbed.Contains((p.X, p.Y)));
        }
        Assert.True(faces > 400, $"{faces} tiles of rock face");
    }

    [Theory]
    [InlineData("MtCoronet1FSouth", 27, 10, Direction.Up, 27, 7)]
    [InlineData("MtCoronet1FTunnelRoom", 11, 47, Direction.Down, 11, 51)]
    [InlineData("MtCoronet1FTunnelRoom", 3, 52, Direction.Right, 8, 52)]
    public void AFaceIsClimbedFromEitherWayItRuns(string name, int x, int y, Direction way, int toX, int toY)
    {
        var map = MapDatabase.Get(name);
        var climb = FieldMovement.Step(map, x, y, way, new Walker(Height: map.HeightAt(x, y), Moves: FieldMoves.RockClimb, Climbing: true));
        Assert.Equal((StepKind.Climb, toX, toY), (climb.Kind, climb.X, climb.Y));
        Assert.Equal(Obstacle.RockFace, FieldMovement.Step(map, x, y, way, new Walker(Height: map.HeightAt(x, y))).Obstacle);
    }

    [Fact]
    public void TheHoldsStandOutOfTheRockRoundThem()
    {
        foreach (var stone in Enum.GetValues<CaveKind>().Select(k => (CaveStone?)CaveKinds.StoneOf(k)).Append(null))
        {
            var art = NatureArt.ClimbHolds(stone);
            Assert.Equal((32, 32), (art.Width, art.Height));
            int pale = 0;
            var top = stone?.FaceTop ?? new Raylib_cs.Color(214, 206, 192, 255);
            for (int y = 0; y < 32; y++)
                for (int x = 0; x < 32; x++)
                {
                    Assert.Equal(255, art.Get(x, y).A);
                    var c = art.Get(x, y);
                    if ((c.R, c.G, c.B) == (top.R, top.G, top.B)) pale++;
                }
            Assert.InRange(pale, 60, 100);
        }
    }
}
