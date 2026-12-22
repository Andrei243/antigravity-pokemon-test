using System.Collections.Generic;
using System.Linq;
using System.Text.Json.Serialization;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Core;

/// <summary>
/// What a save keeps of the place the player stood in beyond what the story tells: how the room's puzzle stood
/// (<see cref="GymPuzzle.Kept"/>) and where the boulders had been pushed (<see cref="Map.PushedObstacles"/>). The original
/// saves both with the game (its persisted map features and its map objects) and lays them out afresh only as the player
/// comes in. No drawing or input.
/// </summary>
public sealed class SavedRoom
{
    /// <summary>The puzzle's name, so numbers of another are never read into it.</summary>
    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public string? Puzzle { get; set; }

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public List<int>? Kept { get; set; }

    [JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)]
    public List<int>? Pushed { get; set; }

    /// <summary>A map as it stands; null where there is nothing to keep, as nearly everywhere.</summary>
    public static SavedRoom? Of(Map map)
    {
        var kept = map.Puzzle?.Kept(map);
        var pushed = map.PushedObstacles();
        return kept == null && pushed == null ? null : new SavedRoom { Puzzle = kept == null ? null : map.Puzzle!.Name, Kept = kept?.ToList(), Pushed = pushed };
    }
}
