using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Core.Autoplay;

/// <summary>
/// Carpathia's prologue as plan 46 · CP18's first sitting builds it: from the bedroom in Vatra Nucului through the
/// evening of tales at Bunica Floarea's, the battle under the walnut tree, the night and the morning, to the pony lent at
/// the hill farm, and on (its second sitting) to Doina's lab in Ochișoara, Mara's lesson, Ilie's observatory and Costel's map. The rooms' scenes by their arrivals and the open map's by their triggers, as
/// <c>CarpathiaTests.TheProloguePlaysFromTheBedroomToThePonyLentHeadless</c> plays the scripts one by one; each leg is
/// done when <c>VAR_CARPATHIA_STORY</c> (vatra_nucului.txt's header has its count) says so.
/// </summary>
public static partial class Itineraries
{
    private const string CarpathiaMap = "Carpathia";

    private static Func<StoryState, bool> CarpathiaStory(int at) => story => story.Var("VAR_CARPATHIA_STORY") >= at;

    /// <summary>Mom's evening word, the tales and the painted chest, the battle under the walnut tree, Mom's morning word, the pony, Doina's lab, the lesson, the observatory and the map.</summary>
    public static IReadOnlyList<Leg> CarpathiaPrologue { get; } = new[]
    {
        Leg.Enter("VatraNucului_PlayersHouse_1F") with { Until = CarpathiaStory(1) },
        Leg.Enter("VatraNucului_FloareasHouse") with { Until = CarpathiaStory(2) },
        Leg.OpenTrigger(CarpathiaMap, "under_the_walnut") with { Until = CarpathiaStory(3) },
        // (the night's warp puts the player in the bedroom; the morning is Mom's, downstairs)
        Leg.Enter("VatraNucului_PlayersHouse_1F") with { Until = CarpathiaStory(4) },
        Leg.OpenTrigger(CarpathiaMap, "the_farm_yard") with { Until = CarpathiaStory(5) },
        // (CP18's second sitting) north through the narrows and up the Red Gorge to Doina's lab in Ochișoara, Mara's lesson
        // in its forecourt, up Route 3's hairpins to Ilie's observatory, and Costel's map at its door
        Leg.Enter("Ochisoara_DoinasLab") with { Until = CarpathiaStory(6) },
        Leg.OpenTrigger(CarpathiaMap, "the_catching_lesson") with { Until = CarpathiaStory(7) },
        Leg.Enter("PlaiulSoarelui_Observatory") with { Until = CarpathiaStory(8) },
        Leg.OpenTrigger(CarpathiaMap, "the_map_at_the_door") with { Until = CarpathiaStory(9) },
    };

    /// <summary>
    /// Plan 46 · CP19, its second sitting: from Pescărușa's square, Nicoleta's Water Badge won in her gym's room (the third,
    /// where two are held already), and the chapters' I-6 in the old casino on the promenade: Sabina's false dawn and the
    /// tag battle beside the rival. The casino's leg is done once the scene has set FLAG_CARPATHIA_FALSE_DAWN_DONE, not at its door.
    /// </summary>
    public static IReadOnlyList<Leg> CarpathiaFalseDawn { get; } = new[]
    {
        Leg.Heal("Pescarusa_PokemonCenter"),
        Leg.Talk("Pescarusa_Gym", "valureanu") with { Until = story => story.HasBadge(RegionDatabase.Carpathia, "Water") },
        Leg.Heal("Pescarusa_PokemonCenter"),
        Leg.Enter("Pescarusa_Casino") with { Until = Flag("FLAG_CARPATHIA_FALSE_DAWN_DONE") },
    };
}
