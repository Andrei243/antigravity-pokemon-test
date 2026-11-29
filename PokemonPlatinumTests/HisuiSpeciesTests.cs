using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Data;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// Plan 40 · GE1's check, begun for Hisui (plan 23 · Z17): every species of Legends: Arceus's Hisui Pokédex (PokeAPI's
/// <c>hisui</c>, 242) can be had in Hisui with nobody else (<see cref="SpeciesSources.Of(string)"/>), but what
/// <see cref="Owed"/> names, each with who owes it. Z17 builds the village and the beach alone, so all but the
/// professor's three are owed to the open areas of Z18 to Z20; a session that gives a species adds it to <see cref="Given"/>.
/// </summary>
public class HisuiSpeciesTests
{
    private const string Region = RegionDatabase.Hisui;

    private const string OpenAreas = "plan 23 · Z18 to Z20: Hisui's open areas, their wild Pokémon seen in the field";

    /// <summary>What Hisui gives today: the professor's three on Prelude Beach (plan 23 · Z17), the Obsidian Fieldlands' Pokémon (plan 23 · Z18), and what they grow into.</summary>
    private static readonly string[] Given =
    {
        "Rowlet", "Dartrix", "Decidueye", "Cyndaquil", "Quilava", "Typhlosion", "Oshawott", "Dewott", "Samurott",
        // The Obsidian Fieldlands' grass and water (plan 23 · Z18), and what they grow into
        "Bidoof", "Bibarel", "Starly", "Staravia", "Staraptor", "Shinx", "Luxio", "Luxray", "Wurmple", "Silcoon", "Beautifly",
        "Cascoon", "Dustox", "Ponyta", "Rapidash", "Kricketot", "Kricketune", "Buizel", "Floatzel", "Geodude", "Graveler",
        "Pichu", "Pikachu", "Abra", "Kadabra", "Psyduck", "Golduck", "Magikarp", "Gyarados",
        // The Crimson Mirelands' grass and water (plan 23 · Z18, second part), and what they grow into by level (Gallade,
        // Ursaluna and the rest that ask an item or a place stay owed)
        "Croagunk", "Toxicroak", "Hippopotas", "Hippowdon", "Stunky", "Skuntank", "Glameow", "Purugly", "Paras", "Parasect",
        "Ralts", "Kirlia", "Gardevoir", "Teddiursa", "Ursaring", "Drifloon", "Drifblim", "Barboach", "Whiscash", "Shellos", "Gastrodon",
        // Plan 23 · Z20: Ursaluna by the Mirelands scout's Peat Block, the Cobalt Coastlands' grass and water and what they grow
        // into (Arcanine by the Fire Stone Firespit Island's warden gives)
        "Ursaluna", "Chatot", "Machop", "Machoke", "Growlithe", "Arcanine", "Magnemite", "Magneton", "Spheal", "Sealeo", "Walrein",
        "Bronzor", "Bronzong", "Mime Jr.", "Mr. Mime", "Tentacool", "Tentacruel", "Finneon", "Lumineon", "Remoraid", "Octillery",
        "Qwilfish", "Mantyke", "Mantine",
        // Plan 23 · Z20, second part: Overqwil from the Coastlands' Hisuian Qwilfish, the Coronet Highlands' and the Alabaster
        // Icelands' Pokémon and what they grow into (Electrode by the Leaf Stone, Sneasler by the Razor Claw), Dialga at the
        // temple and Enamorus in the Brava Arena afterwards
        "Overqwil", "Dialga", "Enamorus", "Eevee", "Flareon", "Espeon", "Umbreon", "Sylveon", "Zubat", "Golbat", "Crobat", "Rhyhorn", "Rhydon",
        "Basculin", "Basculegion", "Gible", "Gabite", "Garchomp", "Nosepass", "Voltorb", "Electrode", "Cleffa", "Clefairy", "Clefable", "Sneasel",
        "Sneasler", "Weavile", "Snorunt", "Glalie", "Swinub", "Piloswine", "Mamoswine", "Bergmite", "Avalugg", "Snover", "Abomasnow", "Zorua",
        "Zoroark", "Rufflet", "Braviary"
    };

    /// <summary>What the Hisui Pokédex has that nothing in Hisui gives yet, and who owes it. A session that gives one adds it to <see cref="Given"/>.</summary>
    public static Dictionary<string, string> Owed =>
        SpeciesSources.DexOf(Region).Where(s => !Given.Contains(s)).ToDictionary(s => s, _ => OpenAreas);

    /// <summary>The items and places Hisui's evolutions ask for that Hisui gives today and the check still counts as owed: none (what Hisui gives, the Peat Block, the Sun Stone and the Fire Stone among them, drops out of the needs by itself).</summary>
    private static readonly string[] NeedsGiven = { };

    /// <summary>
    /// The items and places Hisui's evolutions ask for that nothing in Hisui gives, and who owes each: every one of them
    /// (the stones, the Linking Cord, Legends: Arceus's own items and places), owed to the open areas with their wild
    /// Pokémon. A session that gives one adds it to <see cref="NeedsGiven"/>.
    /// </summary>
    public static Dictionary<string, string> OwedNeeds =>
        RegionSpeciesCheck.Needs(SpeciesSources.Of(Region), SpeciesSources.DexOf(Region))
            .Keys.Where(k => !NeedsGiven.Contains(k)).ToDictionary(k => k, _ => OpenAreas);

    [Fact]
    public void EverySpeciesOfTheHisuiPokedexCanBeHadInHisuiButWhatIsOwed()
    {
        var dex = SpeciesSources.DexOf(Region);
        Assert.Equal(242, dex.Count);
        Assert.All(Given, s => Assert.Contains(s, dex));
        var problems = RegionSpeciesCheck.Problems(SpeciesSources.Of(Region), dex, Owed);
        Assert.True(problems.Count == 0, string.Join("\n", problems));
    }

    [Fact]
    public void EveryItemAndPlaceHisuisEvolutionsAskForIsInHisuiButWhatIsOwed()
    {
        var problems = RegionSpeciesCheck.NeedProblems(SpeciesSources.Of(Region), SpeciesSources.DexOf(Region), OwedNeeds);
        Assert.True(problems.Count == 0, string.Join("\n", problems));
    }

    [Fact]
    public void HisuisOwnWaysAreCountedTheProfessorsThree()
    {
        var hisui = SpeciesSources.Of(Region);
        foreach (string s in new[] { "Rowlet", "Cyndaquil", "Oshawott" }) Assert.Contains("professor", hisui.Ways[s]);
        // Sinnoh's Game Corner, Underground and Battle Frontier give Hisui nothing
        Assert.DoesNotContain(hisui.Items.Values, w => w.Contains("Underground") || w.Contains("Battle Points"));
    }
}
