using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Graphics;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// The map of the region in the game (plan 01 · M12): where the rules of <see cref="RegionMap"/> and
/// <see cref="TownMapState"/> meet the game's state. The Town Map out of the bag, Fly's choice and a wall's map are
/// one screen (<see cref="UI.TownMapScreen"/>) opened here in its mode.
/// </summary>
public partial class GameEngine
{
    // The cell of the region's map each room and cave is come to from, worked out once (RegionMap.PlacesOf)
    private Dictionary<string, (int X, int Y)>? regionPlaces;
    private string? regionPlacesOf;

    /// <summary>The map of the region the player is in; null in a region that has none.</summary>
    private RegionMap? RegionMapNow => RegionMap.ForMap(flow.Map.Name);

    /// <summary>
    /// The cell of the region's map the player is in (<c>TownMapContext_Init</c>): their own on the overworld; off
    /// it, the cell they last went in from (the original's exit location) and, where nothing remembers that, the
    /// cell the place they are in is come to from. Null where nothing says.
    /// </summary>
    private (int X, int Y)? RegionCellNow(RegionMap region)
    {
        // In an open map the region's map is painted from (plan 34 · PD3's second session): the chunk the player stands in
        // (or a further open map laid on the same grid at its own cell, plan 33 · GL8: the Isle of Armor)
        if (flow.Open is { } open && open.Map.Land is { } land && region.Overworlds.TryGetValue(open.Map.Name, out var laid))
        {
            var (cx, cy) = RegionMapArt.OpenCellOf(land, open.Player.Pos);
            return (laid.X + cx, laid.Y + cy);
        }
        // In a room behind an open map's door (plan 33 · GL8): the cell the door is in
        foreach (var (name, at) in region.Overworlds)
            if (OpenMapNamed(name) is { Land: { } baked } outside
                && outside.Doors.FirstOrDefault(d => string.Equals(d.Room, flow.Map.Name, StringComparison.Ordinal)) is { } door)
            {
                var (dx, dy) = RegionMapArt.OpenCellOf(baked, door.Shape.Base);
                return (at.X + dx, at.Y + dy);
            }
        if (region.IsOverworld(flow.Map.Name)) return region.CellOn(flow.Map.Name, flow.Player.GridX, flow.Player.GridY);
        if (flow.ExitSpot is { } exit && region.IsOverworld(exit.Map)) return region.CellOn(exit.Map, exit.X, exit.Y);
        if (regionPlaces == null || regionPlacesOf != region.Region)
        {
            regionPlaces = region.PlacesOf(MapDatabase.MapNames.Select(MapDatabase.Get));
            regionPlacesOf = region.Region;
        }
        return regionPlaces.TryGetValue(flow.Map.Name, out var cell) ? cell : null;
    }

    /// <summary>
    /// Whether a town is there to fly to: its area open on the map it lies on, the region's overworld or a map of its own
    /// (Sootopolis City inside its crater, plan 21 · H8, part c).
    /// </summary>
    private bool Reachable(SpawnLocation town) =>
        MapDatabase.MapNames.Contains(town.Map) ? MapDatabase.Get(town.Map).Areas.Any(a => a.Key == town.Area && a.Open)
        // a town of an open map (plan 34 · PD3's second session): its area is one of the map's
        : OpenMapNamed(town.Map) is { } open && open.Areas.Any(a => a.Key == town.Area);

    /// <summary>What the game has put on the region's map now.</summary>
    private TownMapState? TownMapNow()
    {
        if (RegionMapNow is not { } region) return null;
        return new TownMapState(region, flow.Story, RegionCellNow(region), flow.MapTrail, Reachable);
    }

    /// <summary>
    /// What the game has put on a region's map (plan 18 · W9): the region the player is in as <see cref="TownMapNow"/>
    /// has it, and another with no player and no way come on it, its places open by its own flags. Null where the
    /// region has no map.
    /// </summary>
    private TownMapState? TownMapOf(Region region)
    {
        if (string.Equals(region.Id, Here.Id, StringComparison.OrdinalIgnoreCase)) return TownMapNow();
        if (RegionMap.Of(region.Id) is not { } map) return null;
        return new TownMapState(map, flow.Story, reachable: Reachable);
    }

    /// <summary>
    /// Fly's choice now (plan 18 · W9): a tab for the region the player is in and for every other
    /// <see cref="Crossing.CanFly"/> allows, in the chain's order, and which tab is the player's own.
    /// </summary>
    private (IReadOnlyList<TownMapState> Tabs, int Home) FlyChoiceNow()
    {
        var tabs = new List<TownMapState>();
        int home = 0;
        foreach (var region in Crossing.FlyRegions(Here, flow.Story, flow.Pokedex.Entered))
        {
            if (TownMapOf(region) is not { } state) continue;
            if (string.Equals(region.Id, Here.Id, StringComparison.OrdinalIgnoreCase)) home = tabs.Count;
            tabs.Add(state);
        }
        return (tabs, home);
    }

    /// <summary>
    /// Opens the map of the region to be looked at: the Town Map out of the bag (it goes back to the bag) or off
    /// the item button, or a map on a wall. False where the region has no map.
    /// </summary>
    private bool OpenTownMap(TownMapMode mode, bool fromBag, Pokemon? flier = null)
    {
        if (TownMapNow() is not { } state) return false;
        townMapFromBag = fromBag;
        flow.TownMapScreen.Open(state, mode, flier);
        // The day's report on the item button, for the map looked at (plan 38 · EX2): the region the player is in, once its
        // Hall of Fame is entered
        if (mode is TownMapMode.Item or TownMapMode.Card) flow.TownMapScreen.SetReport(FieldReportNow());
        flow.State = GameState.FlyMap;
        return true;
    }

    /// <summary>The map is put away: back to the team Fly was chosen from, the bag the Town Map came out of, or the field.</summary>
    private void CloseTownMap()
    {
        if (flow.TownMapScreen.Mode == TownMapMode.Fly)
        {
            flow.State = GameState.PartyMenu;
            flow.PartyScreen.IsActive = true;
        }
        else if (townMapFromPokegear)
        {
            // The map card goes back to the Pokégear, on its own card (plan 20 · J3)
            townMapFromPokegear = false;
            OpenPokegear(PokegearCard.Map);
        }
        else if (townMapFromPhone)
        {
            // The phone's map card goes back to the phone, on its own card (plan 43 · LF6)
            townMapFromPhone = false;
            OpenPhone(PhoneCard.Map);
        }
        else if (townMapFromPokeNav)
        {
            // The map page goes back to the PokéNav, on its own page (plan 21 · H2, part b)
            townMapFromPokeNav = false;
            OpenPokeNav(PokeNavPage.Map);
        }
        else if (townMapFromBag)
        {
            flow.State = GameState.BagMenu;
            flow.BagScreen.Resume();
        }
        else flow.State = GameState.Overworld;
    }

    /// <summary>
    /// A first arrival that the region's map waits to hear of (plan 01 · M12): the original's own map scripts set a
    /// landmark's flag as the player first comes there, and where no script of ours does, the map's file names the
    /// place whose arrival does (<see cref="RegionMap.ArrivalFlags"/>).
    /// </summary>
    private void NoteArrivalOnTheMap()
    {
        if (RegionMapNow is not { } region) return;
        foreach (string flag in region.ArrivalFlags(flow.Map.Name)) flow.Story.Set(flag);
        if (flow.Map.AreaAt(flow.Player.GridX, flow.Player.GridY)?.Key is { Length: > 0 } key)
            foreach (string flag in region.ArrivalFlags(key)) flow.Story.Set(flag);
    }

    /// <summary>
    /// Coming onto the overworld by a door, a ship or a flight is written into the way come with no way faced
    /// (<c>OverworldMapHistory_PushViaWarp</c>, from <c>FieldSystem_InitFlagsOnMapChange</c>).
    /// </summary>
    private void NoteTheTrailOnArrival()
    {
        if (RegionMapNow is not { } region || !region.IsOverworld(flow.Map.Name)) return;
        var (x, y) = region.CellOn(flow.Map.Name, flow.Player.GridX, flow.Player.GridY);
        flow.MapTrail.PushViaWarp(x, y);
    }

    /// <summary>The region's picture shows the hidden places the story has revealed, and is painted again when another is.</summary>
    private void KeepTheRegionsPicture()
    {
        // (A game with no window has no picture to paint, plan 16 · T12)
        if (IsHeadless) return;
        foreach (var region in RegionDatabase.All)
            if (RegionMap.Of(region.Id) is { } map)
                RegionMapPictures.Show(map, map.Hidden.Where(h => flow.Story.Var(h.Variable) == h.Value).Select(h => h.Key));
    }
}
