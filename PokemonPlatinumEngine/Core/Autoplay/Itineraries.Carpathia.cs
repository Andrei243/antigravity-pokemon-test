using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Core.Autoplay;

/// <summary>
/// Carpathia's prologue as plan 46 · CP18's first sitting builds it: from the bedroom in Vatra Nucului through the
/// evening of tales at Bunica Floarea's, the battle under the walnut tree, the night and the morning, to the pony lent at
/// the hill farm. The rooms' scenes by their arrivals and the open map's by their triggers, as
/// <c>CarpathiaTests.TheProloguePlaysFromTheBedroomToThePonyLentHeadless</c> plays the scripts one by one; each leg is
/// done when <c>VAR_CARPATHIA_STORY</c> (vatra_nucului.txt's header has its count) says so.
/// </summary>
public static partial class Itineraries
{
    private const string CarpathiaMap = "Carpathia";

    private static Func<StoryState, bool> CarpathiaStory(int at) => story => story.Var("VAR_CARPATHIA_STORY") >= at;

    /// <summary>Mom's evening word, the tales and the painted chest, the battle under the walnut tree, Mom's morning word and the pony.</summary>
    public static IReadOnlyList<Leg> CarpathiaPrologue { get; } = new[]
    {
        Leg.Enter("VatraNucului_PlayersHouse_1F") with { Until = CarpathiaStory(1) },
        Leg.Enter("VatraNucului_FloareasHouse") with { Until = CarpathiaStory(2) },
        Leg.OpenTrigger(CarpathiaMap, "under_the_walnut") with { Until = CarpathiaStory(3) },
        // (the night's warp puts the player in the bedroom; the morning is Mom's, downstairs)
        Leg.Enter("VatraNucului_PlayersHouse_1F") with { Until = CarpathiaStory(4) },
        Leg.OpenTrigger(CarpathiaMap, "the_farm_yard") with { Until = CarpathiaStory(5) },
    };
}
