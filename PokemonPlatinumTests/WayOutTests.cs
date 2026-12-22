using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>
/// The way back out of a cave (Dig, an Escape Rope) in every region (found 2026-12-22, the sixteenth pass: only a door off
/// the map of Sinnoh was noted, so a rope never worked in a game begun elsewhere, and used in Mt. Moon by a Champion from
/// Sinnoh it carried them back to Sinnoh); and a save made on a ride a tile only rides cross, taken up on its back. Whole
/// games with no window, so the class runs alone.
/// </summary>
[Collection("Shared clocks and dice")]
public class WayOutTests
{
    // The first way off a region's own map into a cave a rope leads out of
    private static (Warp Door, Map Cave) CaveOf(string region)
    {
        var over = MapDatabase.Get(RegionDatabase.Get(region)!.OverworldMap!);
        foreach (var w in over.Warps)
        {
            if (MapDatabase.TryGet(w.TargetMap) is not { } cave || cave == over) continue;
            var spot = FieldMoveRules.SpotOf(cave, w.TargetX, w.TargetY, Direction.Up, new Walker(TravelMode.OnFoot, cave.HeightAt(w.TargetX, w.TargetY)));
            if (spot.CaveWithAWayOut) return (w, cave);
        }
        throw new InvalidOperationException($"no cave with a way out in {region}");
    }

    [Theory]
    [InlineData(RegionDatabase.Kanto)]
    [InlineData(RegionDatabase.Johto)]
    [InlineData(RegionDatabase.Hoenn)]
    [InlineData(RegionDatabase.Unova)]
    public void ARopeLeadsOutOfACaveToItsOwnRegionsGround(string region)
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            Headless.PastTheOpening(engine);
            var (door, cave) = CaveOf(region);
            var over = MapDatabase.Get(RegionDatabase.Get(region)!.OverworldMap!);
            var rope = ItemDatabase.Get("Escape Rope")!;
            game.Bag.AddItem(rope, 1);

            // The last door gone in by was one of Sinnoh's, before the crossing: no way out of a cave here
            game.Flow.ExitSpot = new MapSpot("Sinnoh", 116, 886, Direction.Down);
            game.Place(cave, door.TargetX, door.TargetY, Direction.Up);
            game.UseFieldItem(rope);
            Assert.False(engine.ScriptRunning, "The rope of a cave of another region led back to Sinnoh.");

            // Gone in by its own door, the rope leads back to it
            game.Place(over, door.SourceX, door.SourceY, Direction.Up);
            engine.NoteTheWayIn(door);
            Assert.Equal(over.Name, game.Flow.ExitSpot?.Map);
            game.Place(cave, door.TargetX, door.TargetY, Direction.Up);
            game.UseFieldItem(rope);
            Assert.True(engine.ScriptRunning);
        });
    }

    [Fact]
    public void ATownOnAMapOfItsOwnIsAWayOutToo()
    {
        Headless.Play(engine =>
        {
            // Sootopolis City, come to from the sea floor: the Cave of Origin's rope leads back to its door there
            var game = engine.Drive;
            Headless.PastTheOpening(engine);
            var town = SpawnLocations.In(RegionDatabase.Hoenn).Single(s => s.Area == "sootopolis_city");
            Assert.NotEqual(RegionDatabase.Get(RegionDatabase.Hoenn)!.OverworldMap, town.Map);
            var map = MapDatabase.Get(town.Map);
            var door = map.Warps.First(w => MapDatabase.TryGet(w.TargetMap) is { } to && to != map && w.TargetMap != RegionDatabase.Get(RegionDatabase.Hoenn)!.OverworldMap);
            game.Place(map, door.SourceX, door.SourceY, Direction.Up);
            engine.NoteTheWayIn(door);
            Assert.Equal(map.Name, game.Flow.ExitSpot?.Map);
            // And so does a white-out there, on the town's own tile (it was noted on Hoenn's own map, at another place)
            Assert.Equal(new MapSpot(map.Name, town.X, town.Y, Direction.Down), engine.TownsTile(town));
            // The bedroom upstairs, first of the list, is neither
            var home = SpawnLocations.In(RegionDatabase.Hoenn).First(s => MapDatabase.Get(s.Map).IsIndoors);
            Assert.Null(engine.TownsTile(home));
            var bedroom = MapDatabase.Get(home.Map);
            game.Flow.ExitSpot = null;
            game.Place(bedroom, home.X, home.Y, Direction.Up);
            engine.NoteTheWayIn(bedroom.Warps.First());
            Assert.Null(game.Flow.ExitSpot);
        });
    }

    [Fact]
    public void ATownOfAnOpenRegionHasNoTileToLeadOutTo()
    {
        Headless.Play(engine =>
        {
            // (it was noted as a corner of Sinnoh's forest)
            Assert.Equal(RegionDatabase.Galar, engine.Here.Id);
            foreach (var town in SpawnLocations.In(RegionDatabase.Galar)) Assert.Null(engine.TownsTile(town));
        }, region: "Galar");
    }

    [Fact]
    public void AGameSavedOnTheMamoswineInADriftWakesOnItsBack()
    {
        Headless.Play(engine =>
        {
            var game = engine.Drive;
            Headless.PastTheOpening(engine);
            var kalos = MapDatabase.Get(RegionDatabase.Get(RegionDatabase.Kalos)!.OverworldMap!);
            bool Drift(int x, int y) => kalos.InBounds(x, y) && kalos.BehaviourAt(x, y) == TileBehavior.SnowDrift;
            var (dx, dy) = (from y in Enumerable.Range(1, kalos.Height - 2)
                            from x in Enumerable.Range(1, kalos.Width - 2)
                            where Drift(x, y) && Drift(x - 1, y) && Drift(x + 1, y) && Drift(x, y - 1) && Drift(x, y + 1)
                            select (x, y)).First();
            game.Place(kalos, dx, dy, Direction.Down);
            Assert.True(game.Player.SetRiding("Mamoswine"));
            Assert.Equal(TravelMode.Riding, game.Player.Mode);
            var save = game.BuildSave();
            game.ApplySave(save);
            var walker = new Walker(game.Player.Mode, game.Player.HeightOn(game.Map), Moves: game.Player.Moves) { Steed = game.Player.Steed };
            Assert.Contains(Enum.GetValues<Direction>(), d => FieldMovement.Step(game.Map, dx, dy, d, walker).Kind != StepKind.Blocked);
        });
    }
}
