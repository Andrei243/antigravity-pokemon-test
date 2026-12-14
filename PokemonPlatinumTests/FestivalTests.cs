using System;
using System.Linq;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Story;
using System.Collections.Generic;
using PokemonPlatinumEngine.Overworld;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 40 · GE9: festivals on the calendar (Models/Festivals.cs, Data/festivals.json; rulings, "Festivals on the
/// calendar"). Each window keeps its days and no others, one crosses the year's end, Easter follows the Gregorian
/// reckoning, the flags are set and cleared as the day turns, and the harness's day is touched by none.
/// </summary>
public class FestivalTests
{
    private static Festival F(string id) => Festivals.Get(id)!;
    private static bool On(string id, int y, int m, int d) => Festivals.Keeps(F(id), new DateTime(y, m, d));

    [Fact]
    public void EachRegionHasItsFestivalsAndEveryRegionTheGreatDays()
    {
        string[] sinnoh = { "lanterns", "midwinter", "blossom", "summer" };
        Assert.All(sinnoh, id => Assert.Equal(RegionDatabase.Sinnoh, F(id).Region));
        Assert.Equal(RegionDatabase.Kanto, F("harvest_moon").Region);
        Assert.Equal(RegionDatabase.Johto, F("bellfall").Region);
        Assert.Equal(RegionDatabase.Hoenn, F("tide_day").Region);
        Assert.Equal(RegionDatabase.Unova, F("bridgelight").Region);
        Assert.Equal(RegionDatabase.Kalos, F("serenade").Region);
        Assert.Equal("lumiose_city", F("serenade").Town);
        // Alola's, Galar's and Hisui's own, each in its town (Galar's inside Wedgehurst's Pokémon Center, its towns being open maps)
        Assert.Equal((RegionDatabase.Alola, "hauoli_city"), (F("garland").Region, F("garland").Town));
        Assert.Equal((RegionDatabase.Galar, "wedgehurst"), (F("wool_fair").Region, F("wool_fair").Town));
        Assert.Equal((RegionDatabase.Hisui, "jubilife_village"), (F("sheaf_feast").Region, F("sheaf_feast").Town));
        // Carpathia's four (plan 46 · CP27, its third sitting), each inside its town's Pokémon Center
        Assert.Equal((RegionDatabase.Carpathia, "ochisoara"), (F("martisor").Region, F("martisor").Town));
        Assert.Equal((RegionDatabase.Carpathia, "voioasa"), (F("dragobete").Region, F("dragobete").Town));
        Assert.Equal((RegionDatabase.Carpathia, "chipeana"), (F("sanziene").Region, F("sanziene").Town));
        Assert.Equal((RegionDatabase.Carpathia, "sindrilesti"), (F("mask_dances").Region, F("mask_dances").Town));
        Assert.True(F("sanziene").Night && F("mask_dances").Night);
        // The three great days and the quiet fourth belong to no one region: every region's Gift Runners keep them
        Assert.All(new[] { "new_year", "easter", "christmas", "valentine" }, id => Assert.Null(F(id).Region));
        // A town's festival has a stall of its own in marts.json
        Assert.All(Festivals.All.Where(f => f.Town != null), f =>
            Assert.True(MartDatabase.Specialties.ContainsKey(f.Stall!), $"{f.Id}: no stall {f.Stall}"));
    }

    [Fact]
    public void EachWindowKeepsItsDaysAndNoOthers()
    {
        Assert.False(On("lanterns", 2026, 10, 9));
        Assert.True(On("lanterns", 2026, 10, 10));
        Assert.True(On("lanterns", 2026, 10, 16));
        Assert.False(On("lanterns", 2026, 10, 17));
        Assert.True(On("tide_day", 2026, 6, 20));
        Assert.False(On("tide_day", 2026, 6, 21));
        // Kalos's Solstice Serenade keeps the longest day alone
        Assert.False(On("serenade", 2026, 6, 20));
        Assert.True(On("serenade", 2026, 6, 21));
        Assert.False(On("serenade", 2026, 6, 22));
        Assert.False(On("garland", 2026, 8, 7));
        Assert.True(On("garland", 2026, 8, 8) && On("garland", 2026, 8, 10));
        Assert.False(On("garland", 2026, 8, 11));
        Assert.False(On("wool_fair", 2026, 4, 30));
        Assert.True(On("wool_fair", 2026, 5, 1) && On("wool_fair", 2026, 5, 3));
        Assert.False(On("wool_fair", 2026, 5, 4));
        Assert.False(On("sheaf_feast", 2026, 9, 21));
        Assert.True(On("sheaf_feast", 2026, 9, 22) && On("sheaf_feast", 2026, 9, 24));
        Assert.False(On("sheaf_feast", 2026, 9, 25));
        // Carpathia's: Mărțișor to the end of Baba Dochia's nine days, Dragobete and the Sânziene each a day, the mask dances
        // across the year's end
        Assert.False(On("martisor", 2027, 2, 28));
        Assert.True(On("martisor", 2027, 3, 1) && On("martisor", 2027, 3, 9));
        Assert.False(On("martisor", 2027, 3, 10));
        Assert.True(On("dragobete", 2027, 2, 24) && !On("dragobete", 2027, 2, 25) && !On("dragobete", 2027, 2, 23));
        Assert.True(On("sanziene", 2027, 6, 24) && !On("sanziene", 2027, 6, 23) && !On("sanziene", 2027, 6, 25));
        Assert.False(On("mask_dances", 2026, 12, 29));
        Assert.True(On("mask_dances", 2026, 12, 30) && On("mask_dances", 2027, 1, 1) && On("mask_dances", 2027, 1, 2));
        Assert.False(On("mask_dances", 2027, 1, 3));
        Assert.True(On("valentine", 2027, 2, 14));
        Assert.False(On("valentine", 2027, 2, 15));
        // Across the year's end: Snowpoint's Midwinter Lights, 18 December to 2 January
        Assert.False(On("midwinter", 2026, 12, 17));
        Assert.True(On("midwinter", 2026, 12, 18));
        Assert.True(On("midwinter", 2026, 12, 31));
        Assert.True(On("midwinter", 2027, 1, 1));
        Assert.True(On("midwinter", 2027, 1, 2));
        Assert.False(On("midwinter", 2027, 1, 3));
        Assert.True(On("new_year", 2026, 12, 31) && On("new_year", 2027, 1, 1) && !On("new_year", 2027, 1, 2));
    }

    [Fact]
    public void EasterIsTheGregorianReckoningFromGoodFridayToEasterMonday()
    {
        Assert.Equal(new DateTime(2025, 4, 20), Festivals.EasterSunday(2025));
        Assert.Equal(new DateTime(2026, 4, 5), Festivals.EasterSunday(2026));
        Assert.Equal(new DateTime(2027, 3, 28), Festivals.EasterSunday(2027));
        Assert.Equal(new DateTime(2038, 4, 25), Festivals.EasterSunday(2038));
        Assert.False(On("easter", 2026, 4, 2));
        Assert.True(On("easter", 2026, 4, 3));
        Assert.True(On("easter", 2026, 4, 6));
        Assert.False(On("easter", 2026, 4, 7));
    }

    [Fact]
    public void TheFlagIsSetAndClearedAsTheDayTurns()
    {
        var story = new StoryState();
        Assert.True(Festivals.Keep(story, new DateTime(2026, 10, 12)));
        Assert.True(story.Has(Festivals.FlagOf("lanterns")));
        Assert.Equal("FLAG_FESTIVAL_LANTERNS", Festivals.FlagOf("lanterns"));
        // The same day again changes nothing
        Assert.False(Festivals.Keep(story, new DateTime(2026, 10, 12)));
        Assert.True(Festivals.Keep(story, new DateTime(2026, 10, 17)));
        Assert.False(story.Has(Festivals.FlagOf("lanterns")));
        Assert.True(Festivals.Keep(story, new DateTime(2026, 12, 25)));
        Assert.True(story.Has(Festivals.FlagOf("christmas")) && story.Has(Festivals.FlagOf("midwinter")));
    }

    [Fact]
    public void TheHarnesssDayIsTouchedByNone()
    {
        // The harness fixes 1 June (GameClock.FixedDate): no festival may keep it in any year, or every mode's shots move
        for (int year = 2020; year <= 2060; year++)
            Assert.Empty(Festivals.On(new DateTime(year, 6, 1)));
        // ...nor does any gift by date wait on it
        var box = new GiftBox();
        Assert.Empty(box.Due(new GiftFacts { Today = new DateTime(2026, 6, 1) }).Where(g => g.When.Dates != null || g.When.Festival != null));
    }

    // Every festival thing and stall keeper the overlays stand, by the map they stand on (plan 40 · GE9's things)
    private static readonly Lazy<List<(Map Map, NPC Npc)>> Placed = new(() =>
        MapDatabase.MapNames.Select(MapDatabase.Get).Distinct()
            .SelectMany(m => m.Everyone.Where(n => n.ShownBy?.StartsWith("FLAG_FESTIVAL_", StringComparison.Ordinal) == true).Select(n => (m, n)))
            .ToList());

    [Fact]
    public void EveryTownFestivalDressesItsTownAndEveryFestivalTownKeepsTheHolidays()
    {
        foreach (var f in Festivals.All.Where(f => f.Town != null))
        {
            string flag = Festivals.FlagOf(f.Id);
            var mine = Placed.Value.Where(p => p.Npc.ShownBy == flag).Select(p => p.Npc).ToList();
            // Two things or more besides its stall, the stall and its keeper selling the festival's own stock, all in its town
            Assert.True(mine.Count(n => n.GymThing != null && n.GymThing != PropType.FestivalStall) >= 2, $"{f.Id}: too few things in {f.Town}");
            Assert.Contains(mine, n => n.GymThing == PropType.FestivalStall);
            Assert.Contains(mine, n => n.IsPokeMartClerk && n.Mart == f.Stall);
            Assert.All(mine, n => Assert.StartsWith(f.Town + ".", n.Key ?? ""));
        }
        // The holidays: a decorated pine, a basket of eggs, a banner and a heart in each region's festival town (Jubilife City in
        // Sinnoh), and in the regions with no festival of their own: Lumiose, Hau'oli, Jubilife Village, Wayhaven and,
        // Galar's towns being open maps, inside Wedgehurst's Pokémon Center
        string[] towns = { "jubilife_city", "celadon_city", "ecruteak", "slateport_city", "castelia_city_2", "lumiose_city", "hauoli_city", "jubilife_village", "hub_town", "wedgehurst" };
        foreach (string holiday in new[] { "christmas", "easter", "new_year", "valentine" })
            foreach (string town in towns)
                Assert.Contains(Placed.Value, p => p.Npc.ShownBy == Festivals.FlagOf(holiday) && (p.Npc.Key ?? "").StartsWith(town + ".", StringComparison.Ordinal));
    }

    [Fact]
    public void EveryGalarPokemonCenterHasAGiftRunner()
    {
        // Galar's Centers are rooms of their own on one plan (plan 40 · GE7's owed line): a Runner in each, by the counter
        foreach (string town in new[] { "Wedgehurst", "Motostoke", "Turffield", "Hulbury", "Hammerlocke", "StowOnSide", "Ballonlea", "Circhester", "Spikemuth" })
            Assert.Contains(MapDatabase.Get(town + "_PokemonCenter").Everyone, n => n.Script == "Courier" && n.NpcType == "gift_runner");
    }

    [Fact]
    public void CarpathiasFestivalTownsHaveAGiftRunner()
    {
        // Plan 46 · CP27, its third sitting: the four festival towns' Centers, and Pescărușa's by the boats
        foreach (string town in new[] { "Ochisoara", "Voioasa", "Chipeana", "Sindrilesti", "Pescarusa" })
            Assert.Contains(MapDatabase.Get(town + "_PokemonCenter").Everyone, n => n.Script == "Courier" && n.NpcType == "gift_runner");
    }

    [Fact]
    public void AFestivalThingStandsOnOpenGroundOffTheWays()
    {
        foreach (var (map, npc) in Placed.Value)
        {
            int x = npc.GridX, y = npc.GridY;
            string who = $"{map.Name} {npc.Key} at {x},{y}";
            Assert.False(map.IsSolid(x, y), who + " stands on a blocked tile");
            Assert.False(map.IsLedge(x, y), who + " stands on a ledge");
            Assert.True(map.GetWarpAt(x, y) == null && map.GetWarpAt(x, y - 1) == null, who + " stands on a door or the step out of it");
            Assert.False(map.Signboards.ContainsKey((x, y)) || map.SignScripts.ContainsKey((x, y)), who + " stands on a sign");
            Assert.False(map.HiddenItems.ContainsKey((x, y)), who + " stands on a hidden item");
            Assert.True(!map.TriggersAt(x, y).Any(), who + " stands on a trigger");
            Assert.True(map.Everyone.Count(n => n.GridX == x && n.GridY == y) == 1, who + " shares its tile");
        }
    }
}
