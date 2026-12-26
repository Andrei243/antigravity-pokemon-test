using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.SuperContests;
using PokemonPlatinumEngine.Models.Underground;
using PokemonPlatinumEngine.UI;
using PokemonPlatinumEngine.UI.Kit;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 17 · N6's last names: the contests' accessories, backdrops and themes, the Seals, the Underground's traps,
/// Spheres, treasures and goods, and the roll of credits. The data, the save and the rules keep the English names;
/// only what is shown is the language's.
/// </summary>
[Collection("Shared clocks and dice")]
public class RomanianLastNamesTests
{
    private const string Romanian = "ro";

    private static IEnumerable<(string Section, IEnumerable<string> English)> Wanted()
    {
        yield return ("accessories", SuperContestDatabase.Accessories);
        yield return ("backdrops", SuperContestDatabase.Backdrops);
        yield return ("themes", SuperContestDatabase.Themes.Select(t => t.Name));
        yield return ("seals", Enumerable.Range(1, SealDatabase.Count).Select(SealDatabase.Name));
        yield return ("traps", Enumerable.Range(1, UndergroundDatabase.TrapCount).Select(UndergroundDatabase.TrapName));
        yield return ("spheres", Enumerable.Range(1, UndergroundDatabase.FirstTreasure - 1).Select(UndergroundDatabase.TreasureName)
            .Concat(Enum.GetValues<SphereKind>().Where(k => k != SphereKind.None).Select(UndergroundDatabase.SphereName)));
        // "-" is the original's dummy good, which nobody can have
        yield return ("goods", Enumerable.Range(1, UndergroundDatabase.GoodCount).Select(UndergroundDatabase.GoodName).Where(n => n != "-"));
        // The Sinnoh and Hoenn contests share some of the ribbons' names
        yield return ("ribbons", RibbonDatabase.All.Select(r => r.Name).Distinct());
        yield return ("decorations", DecorationDatabase.All.Select(d => d.Name));
        // The player's clothes (plan 47 · WD7c)
        yield return ("clothes", ClothingDatabase.All.Concat(ClothingDatabase.Proposed.Values.SelectMany(p => p)).Select(g => g.Name));
    }

    [Fact]
    public void RomanianNamesEveryAccessorySealTrapAndGoodAndNothingElse()
    {
        var wrong = new List<string>();
        var sections = Wanted().ToList();
        Assert.Equal(LocalNames.OwnOnlySections.OrderBy(s => s), sections.Select(s => s.Section).OrderBy(s => s));
        foreach (var (section, english) in sections)
        {
            var own = LocalNames.Section(Romanian, section);
            var names = english.ToHashSet(StringComparer.Ordinal);
            wrong.AddRange(names.Where(n => !own.TryGetValue(n, out var ro) || ro.Length == 0).Select(n => $"{section}: no Romanian for {n}"));
            wrong.AddRange(own.Keys.Where(k => !names.Contains(k)).Select(k => $"{section}: {k} is nothing of the data"));
            foreach (string ro in own.Values)
            {
                if (ro.Contains('ş') || ro.Contains('ţ') || ro.Contains('ã')) wrong.Add($"{section}: cedilla or ã in {ro}");
                if (TextMetrics.Undrawable(ro, UiWeight.Black).Any()) wrong.Add($"{section}: can't be drawn: {ro}");
                // A list's row holds an icon, the name at 34 and a value at its right: 600 of its 940 are the name's
                if (TextMetrics.Measure(ro, 34, UiWeight.Black) > 600f) wrong.Add($"{section}: too wide for a list's row: {ro}");
            }
            // Two things of one kind must not be told alike (the PCs and the dummies share their English)
            wrong.AddRange(own.GroupBy(p => p.Value).Where(g => g.Count() > 1 && section != "spheres").Select(g => $"{section}: {g.Key} names {g.Count()} things"));
        }
        Assert.True(wrong.Count == 0, string.Join("\n", wrong));
    }

    [Fact]
    public void TheNamesAreShownInRomanianAndTheIdentifiersStayEnglish()
    {
        int seal = SealDatabase.Seal("Heart Seal A"), accessory = SuperContestDatabase.Accessory("Fluffy Bed");
        int table = UndergroundDatabase.GoodId("Plain Table"), trap = UndergroundDatabase.TrapId("Bubble Trap");
        int stone = UndergroundDatabase.TreasureId("Fire Stone");
        Assert.Equal("Fluffy Bed", SuperContestDatabase.AccessoryShown(accessory));
        Assert.Equal("Table", UndergroundDatabase.GoodWord(table));
        try
        {
            Text.Use(Romanian);
            Assert.Equal("Pat pufos", SuperContestDatabase.AccessoryShown(accessory));
            Assert.Equal("Fluffy Bed", SuperContestDatabase.AccessoryName(accessory));
            Assert.Equal("Sticker Inimă A", SealDatabase.ShownName(seal));
            Assert.Equal("Heart Seal A", SealDatabase.Name(seal));
            Assert.Equal("Ranch", SuperContestDatabase.BackdropName(1));
            Assert.Equal("Fermă", SuperContestDatabase.BackdropShown(1));
            Assert.Equal("Capcană cu bule", UndergroundDatabase.TrapShown(trap));
            Assert.Equal("Bubble Trap", UndergroundDatabase.TrapName(trap));
            Assert.Equal("Masă simplă", UndergroundDatabase.GoodShown(table));
            Assert.Equal("Masă", UndergroundDatabase.GoodWord(table));
            Assert.Equal("Sferă Roșie", UndergroundDatabase.SphereShown(SphereKind.Red));
            // A treasure that goes into the bag is told as the bag tells it
            Assert.Equal(LocalNames.Item("Fire Stone"), UndergroundDatabase.TreasureShown(stone));
            Assert.NotEqual("Fire Stone", UndergroundDatabase.TreasureShown(stone));
            // The base's decorating screen is handed the shown name, and the word its piece is lettered with
            var kind = SecretBaseRules.Decorating(new UndergroundState { Base = new SavedBase() }).KindOf(table);
            Assert.Equal(("Masă simplă", "Masă"), (kind.Name, kind.Word));
        }
        finally { Text.Use(Text.English); }
    }

    [Fact]
    public void ARibbonIsShownInRomanianAndKeptByItsConstant()
    {
        Assert.Equal("Effort Ribbon", RibbonDatabase.ShownName(RibbonRules.Effort));
        try
        {
            Text.Use(Romanian);
            Assert.Equal("Panglica Efortului", RibbonDatabase.ShownName(RibbonRules.Effort));
            Assert.Equal("Effort Ribbon", RibbonDatabase.Name(RibbonRules.Effort));
            Assert.Equal("Panglica Durității (Maestru)", LocalNames.Ribbon(ContestRules.RibbonName(ContestStat.Tough, ContestRank.Master)));
            // The ribbons' page draws the name at 40 beside the icon, in a box 1104 wide less 208
            Assert.All(RibbonDatabase.All, r => Assert.True(TextMetrics.Measure(RibbonDatabase.ShownName(r.Id), 40, UiWeight.Black) <= 896f, r.Id));
        }
        finally { Text.Use(Text.English); }
    }

    [Fact]
    public void ADecorationIsShownAndLetteredInRomanian()
    {
        var tent = DecorationDatabase.Get("Red Tent")!;
        var flowers = SafariObjects.Catalogue.First(t => t.Key == "flowerPatch");
        Assert.Equal(("Red Tent", "Tent"), (SecretBases.KindOf(tent.Id).Name, SecretBases.KindOf(tent.Id).Word));
        Assert.Equal("Patch", SafariObjects.KindOf(flowers.Id).Word);
        try
        {
            Text.Use(Romanian);
            Assert.Equal(("Cort roșu", "Cort"), (SecretBases.KindOf(tent.Id).Name, SecretBases.KindOf(tent.Id).Word));
            Assert.Equal("Red Tent", tent.Name);
            Assert.Equal(("Strat de Flori", "Strat"), (SafariObjects.KindOf(flowers.Id).Name, SafariObjects.KindOf(flowers.Id).Word));
            // A piece already standing in a room is lettered as the one in hand is
            var store = new List<StoredDecoration> { new() { Kind = tent.Id, Out = true } };
            var floor = new BaseFloor { Floor = new HashSet<(int, int)> { (0, 0) }, Wall = new HashSet<(int, int)>(), KeptClear = new List<(int X, int Y)>(), Start = (0, 0) };
            var room = SecretBases.Room(new SecretBaseSave { Placed = new List<PlacedDecoration> { new() { Slot = 0 } } }, store, floor);
            Assert.Equal("Cort", Assert.Single(room.Pieces).Word);
        }
        finally { Text.Use(Text.English); }
    }

    [Fact]
    public void AGarmentIsShownInRomanianWithItsDyeAndItsLine()
    {
        var cap = ClothingDatabase.Get("red_cap")!;
        Assert.Equal((cap.Name, cap.Description), (cap.DisplayName, cap.DisplayDescription));
        Assert.Equal("Striped Tee (Mint)", ClothingDatabase.Get("striped_tee~mint")!.DisplayName);
        var lines = LocalNames.Section(Romanian, "descriptions.clothes");
        var all = ClothingDatabase.All.Concat(ClothingDatabase.Proposed.Values.SelectMany(p => p)).ToList();
        Assert.All(all, g => Assert.False(string.IsNullOrWhiteSpace(lines.GetValueOrDefault(g.Name)), g.Name));
        Assert.Equal(all.Count, lines.Count);
        Assert.All(lines.Values, l => Assert.True(!TextMetrics.Undrawable(l, UiWeight.Bold).Any() && !l.Contains('ş') && !l.Contains('ţ'), l));
        try
        {
            Text.Use(Romanian);
            Assert.Equal("Red Cap", cap.Name);
            Assert.Equal("Șapcă roșie", cap.DisplayName);
            Assert.Equal("Șapca roșie clasică. Orice antrenor are nevoie de una.", cap.DisplayDescription);
            var dyed = ClothingDatabase.Get("striped_tee~mint")!;
            Assert.Equal("Tricou în dungi (Mentă)", dyed.DisplayName);
            Assert.Equal(ClothingDatabase.Get("striped_tee")!.DisplayDescription, dyed.DisplayDescription);
        }
        finally { Text.Use(Text.English); }
    }

    [Fact]
    public void TheRollOfCreditsIsRomanianUnderRomanian()
    {
        var table = Text.DataTable(Romanian);
        var lines = CreditsDatabase.Sections.SelectMany(s => s.Entries.SelectMany(e => new[] { e.Name, e.Note }).Prepend(s.Heading))
            .Append(CreditsDatabase.End).Append(CreditsDatabase.Farewell)
            .OfType<string>().Where(l => l.Length > 0 && l != "{player}").ToList();
        Assert.Empty(lines.Where(l => !table.ContainsKey(l)));
        Assert.All(lines, l => Assert.Contains(l, TextSources.DataLines()));
        var team = Array.Empty<(string, string)>();
        var (english, _) = CreditsRoll.Lay(CreditsDatabase.Sections, "Lucas", team);
        Assert.Contains(english, l => l.Text == "MADE WITH");
        try
        {
            Text.Use(Romanian);
            var (romanian, _) = CreditsRoll.Lay(CreditsDatabase.Sections, "Lucas", team);
            Assert.Contains(romanian, l => l.Text == "FĂCUT CU");
            Assert.Contains(romanian, l => l.Kind == CreditLineKind.Name && l.Text == "Lucas");
            Assert.DoesNotContain(romanian, l => l.Text is "MADE WITH" or "Thank you for playing");
            Assert.Equal("SFÂRȘIT", Text.OfData(CreditsDatabase.End));
        }
        finally { Text.Use(Text.English); }
    }
}
