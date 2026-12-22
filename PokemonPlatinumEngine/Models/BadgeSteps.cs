using System;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// How far a region's challenge has been taken, told in the original's eight Badges (found 2026-12-22, the bug hunt's
/// fifteenth pass; <c>docs/mechanics/rulings.md</c>, "A region with other than eight Badges"). Platinum's tables count to
/// eight: the level a traded Pokémon obeys up to (<see cref="Obedience"/>), the Marts' common counter
/// (<see cref="MartDatabase.StepFor"/>), what a loss costs. Three regions have no eight to give: Alola's island challenge
/// has four stamps, the Lumiose era the Royale's twenty-six ranks and Hisui the Survey Corps' ten. Read by the bare count,
/// a traded Pokémon over level 50 never obeyed Alola's own Champion and one over 10 obeyed nobody in the other two. So
/// each region's own ladder is read as its share of eight, rounded down, its top being all eight; a region of eight
/// Badges is its count, as ever. What a region's own rules or scripts ask (<c>BADGE_COUNT</c>, its level caps) is still
/// its own count. No drawing or input.
/// </summary>
public static class BadgeSteps
{
    /// <summary>The Badges the original's tables count to.</summary>
    public const int Most = 8;

    /// <summary>
    /// The region's challenge in eight Badges as the story stands. <paramref name="surveyRank"/> is the Survey Corps' rank
    /// (<see cref="HisuiRank"/>), which only Hisui's reading asks and which the story doesn't keep: left out, Hisui has none,
    /// as its general store sells (rulings, "Hisui's first steps").
    /// </summary>
    public static int Of(string regionId, StoryState story, int? surveyRank = null)
    {
        var region = RegionDatabase.Get(regionId);
        int own = region?.BadgeNames.Count ?? 0;
        if (own == Most) return story.BadgeCount(regionId);
        if (own > 0) return Share(story.BadgeCount(regionId), own);
        if (region?.File?.Royale == true) return Share(story.Var(Royale.RankVar), Royale.Ranks - 1);
        if (surveyRank is not { } rank || !string.Equals(region?.Id, RegionDatabase.Hisui, StringComparison.OrdinalIgnoreCase)) return 0;
        return story.IsRegionComplete(regionId) ? Most : Share(rank - 1, HisuiRank.Highest - 1);
    }

    private static int Share(int step, int top) => Math.Clamp(step, 0, top) * Most / top;
}
