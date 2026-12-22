using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumEngine.Models;

/// <summary>
/// The levels a region crossed into is met at as the journey stands (the user's ruling of 2026-12-22;
/// <c>docs/mechanics/rulings.md</c>, "Levels climb with each region"). The chain's regions are met in one order, so each
/// file's own <c>levels</c> already begin at the Champion before it and end at its own. A side region (Hisui, the Lumiose
/// era) can be come to at any time once it opens, and its file's pairs stood for the first of those times alone: a team
/// that had climbed to Paldea met Hisui at Kanto's levels. So a side region climbs as the next region of the chain would,
/// its first level where that region's first route is met and its last where that region's Champion is, and never lower
/// than its own pairs. A region come back to along the chain keeps the levels it was met at ("Rematches of a region gone
/// past"). No drawing or input.
/// </summary>
public static class RegionLevels
{
    /// <summary>A region's levels for a team that crossed into it, as <paramref name="story"/> stands; null where its file maps none.</summary>
    public static LevelMapping? Met(Region region, StoryState story)
    {
        if (!region.Side || region.Levels is not { } own) return region.Levels;
        if (RematchLevels.Furthest(story) is not { } furthest || ClimbAfter(furthest) is not { } climb || climb.First <= own.Points[0].To) return own;
        return LevelMapping.From(new[] { new[] { own.Points[0].From, climb.First }, new[] { own.Points[^1].From, climb.Champion } });
    }

    /// <summary>
    /// The climb beyond a region of the chain: the next region's first route and its Champion, as met (its second pair, a
    /// region's Champion's in every file); after the last region, that one's own Champion and its post-game. Null after a
    /// region nothing maps on from.
    /// </summary>
    private static (int First, int Champion)? ClimbAfter(Region furthest)
    {
        var chain = RegionDatabase.All.Where(r => !r.Side).ToList();
        if (chain.Skip(chain.IndexOf(furthest) + 1).FirstOrDefault(r => r.Levels is { Points.Count: > 1 }) is { Levels: { } next })
            return (next.Points[0].To, next.Points[1].To);
        return furthest.Levels is { Points.Count: > 1 } last ? (last.Points[1].To, last.Points[^1].To) : null;
    }
}
