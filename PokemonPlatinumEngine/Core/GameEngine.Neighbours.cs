using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The neighbours in the game (plan 43 · LF8; <see cref="Neighbours"/>): once the player has a home of their own, up to
/// three other homes stand at spots of a region by the day. A neighbour's spot faced is visited; their room is laid out
/// with their things, they stand in it, and their flag hangs over their PC until it is won from them today. The flags
/// taken raise the player's home's rank, whose flag hangs over its PC. A game with no home meets none of this.
/// </summary>
public partial class GameEngine
{
    /// <summary>A room that is a friend's or a neighbour's, whose PC is not the player's to use.</summary>
    private bool VisitingAnothersHome => flow.Records.Visiting != null || flow.HomeFlags.Visiting != null;

    // Each region's spots, gathered from its maps the first time they are asked for (forgotten as a game loads)
    private readonly Dictionary<string, List<HomeSpot>> homeSpots = new(StringComparer.OrdinalIgnoreCase);

    private void ForgetTheNeighbourhood() => homeSpots.Clear();

    /// <summary>Every spot of a region's maps where a home may be opened.</summary>
    internal IReadOnlyList<HomeSpot> HomeSpotsOf(Region region)
    {
        if (homeSpots.TryGetValue(region.Id, out var known)) return known;
        var found = new List<HomeSpot>();
        foreach (var name in region.Maps)
            if (MapDatabase.TryGet(name) is { } map)
                found.AddRange(map.SecretBaseSpots.Select(s => new HomeSpot(map.Name, s.Key.X, s.Key.Y, s.Value)));
        return homeSpots[region.Id] = found;
    }

    /// <summary>
    /// Today's neighbours in a region: none before the player has a home of their own, and never at its spot nor at a
    /// friend's base's.
    /// </summary>
    internal IReadOnlyList<Neighbour> NeighboursIn(Region region)
    {
        if (flow.SecretBase is not { } home || !SecretBases.HasSpots(region.Id)) return Array.Empty<Neighbour>();
        return Neighbours.Today(ApricornBox.DayOf(GameClock.Today), region.Id, flow.TrainerId, HomeSpotsOf(region),
            s => s.Map == home.Map && s.X == home.X && s.Y == home.Y || RecordMix.BaseAt(flow.Records, s.Map, s.X, s.Y) != null);
    }

    /// <summary>Today's neighbours whose homes stand on a map.</summary>
    private IEnumerable<Neighbour> NeighboursOn(Map map) =>
        flow.SecretBase != null && map.SecretBaseSpots.Count > 0 && RegionDatabase.RegionOfMap(map.Name) is { } region
            ? NeighboursIn(region).Where(n => n.Spot.Map == map.Name)
            : Enumerable.Empty<Neighbour>();

    /// <summary>The neighbour whose home is at the spot ahead; null with none.</summary>
    private Neighbour? NeighbourAhead() =>
        SpotAhead() is { } spot ? NeighboursOn(flow.Map).FirstOrDefault(n => n.Spot.X == spot.X && n.Spot.Y == spot.Y) : null;

    /// <summary>Into a neighbour's home at the spot ahead, inside its door, facing into the room.</summary>
    private bool VisitNeighbour()
    {
        if (NeighbourAhead() is not { } n) return false;
        flow.Records.Visiting = null;
        flow.HomeFlags.Visiting = new NeighbourVisit
        {
            Person = n.Person.Id, Region = n.Region, Map = n.Spot.Map, X = n.Spot.X, Y = n.Spot.Y, Id = n.Spot.Id,
            OutX = flow.Player.GridX, OutY = flow.Player.GridY, Day = n.Day
        };
        var layout = n.Room;
        var map = MapDatabase.Get(layout.Map);
        var door = map.Warps.FirstOrDefault();
        var (x, y) = door == null ? (layout.PcFrontX, layout.PcFrontY) : (door.SourceX, door.SourceY - 1);
        AudioManager.PlaySound("stairs");
        PlayAreaMusic(map, x, y);
        StartTransition(GameState.Overworld, () =>
        {
            flow.Map = map;
            flow.Player.SetPosition(x, y, Direction.Up);
            ArriveOnMap();
            AnnounceLocation();
            world?.Life.Clear();
        });
        return true;
    }

    /// <summary>
    /// A neighbour's home laid out in its room: their things by rule, themselves on the open floor nearest the PC with
    /// their team (met at the region's levels like any trainer's, <see cref="LevelHere"/>), their flag over the PC while
    /// it hasn't been taken today, and the door back to their spot.
    /// </summary>
    private void LayOutNeighbourBase(Map room, Neighbour n, NeighbourVisit visit)
    {
        var floor = BaseFloor.Of(room, n.Room);
        var (tile, pieces) = Neighbours.Furnish(n, floor, (x, y) => room.IsSolid(x, y) || room.GetNpcAt(x, y) != null);
        foreach (var piece in pieces)
            if (DecorationDatabase.Get(piece.Decoration) is { } decoration)
                LayPiece(room, decoration, piece.X, piece.Y);
        if (tile is { } at)
        {
            var region = RegionDatabase.Get(n.Region);
            var owner = new NPC
            {
                Id = n.TrainerId,
                Key = n.TrainerId,
                Name = n.Person.Name,
                NpcType = n.Person.Look,
                GridX = at.X,
                GridY = at.Y,
                Facing = Direction.Down,
                Script = FieldScripts.Neighbour,
                TrainerData = Neighbours.TrainerOf(n, flow.Story.BadgeCount(n.Region),
                    region != null && flow.Story.Has(region.StoryCompleteFlag))
            };
            room.Add(owner);
            baseOwner = owner;
        }
        if (!flow.HomeFlags.TakenOn(n, ApricornBox.DayOf(GameClock.Today))) HangTheFlag(room, n.Room, "neighbour");
        if (room.Warps.FirstOrDefault() is { } door)
        {
            door.TargetMap = visit.Map;
            door.TargetX = visit.OutX;
            door.TargetY = visit.OutY;
            door.TargetFacing = visit.OutY > visit.Y ? Direction.Down : visit.OutY < visit.Y ? Direction.Up
                : visit.OutX < visit.X ? Direction.Left : Direction.Right;
        }
    }

    /// <summary>A flag hung over a base's PC (style guide, "Secret bases", "The flag over the PC"), which blocks nothing.</summary>
    private void HangTheFlag(Map room, SecretBaseLayout layout, string which)
    {
        if (!room.InBounds(layout.PcFrontX, layout.PcFrontY - 1)) return;
        var flag = new Prop { Type = PropType.HomeFlag, X = layout.PcFrontX, Y = layout.PcFrontY - 1, Width = 1, Depth = 1, Model = which };
        room.Props.Add(flag);
        baseProps.Add(flag);
    }

    /// <summary>The neighbour's flag just taken comes down from over their PC.</summary>
    private void TakeTheFlagDown()
    {
        if (baseRoom == null) return;
        foreach (var flag in baseProps.Where(p => p.Type == PropType.HomeFlag).ToList())
        {
            baseRoom.Props.Remove(flag);
            baseProps.Remove(flag);
        }
        world?.Forget(baseRoom, 0, 0, baseRoom.Width, baseRoom.Height);
    }

    private sealed partial class FieldHost
    {
        public Neighbour? NeighbourOf(NPC? person) =>
            person != null && person == game.baseOwner && game.flow.HomeFlags.Visiting?.Neighbour is { } n ? n : null;

        public HomeFlagsState? HomeFlags => game.flow.HomeFlags;

        public void NeighbourFlagTaken() => game.TakeTheFlagDown();
    }
}
