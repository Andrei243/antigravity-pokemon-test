using System.Collections.Concurrent;
using System.Text.Json;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Data;

/// <summary>
/// The names of species, categories, forms, moves, abilities, items, types, natures and places in the language the
/// options chose (plan 17 · N3). A language's <c>Data/text/&lt;tag&gt;/names.json</c> is written by <c>tools/DataImporter</c>
/// from PokeAPI's own tables, each entry keyed by the English name the data, the save and the rules go by, so a name
/// is only ever <em>shown</em> through here: <see cref="Models.PokemonSpecies.DisplayName"/> and its fellows. A name
/// the language's files lack is the English one, and the pseudo-language brackets every name as <see cref="Text"/>
/// brackets every string. GPU-free.
/// <para>
/// A language may also have hand-written files beside it (plan 17 · N6): <c>names.&lt;kind&gt;.json</c>
/// (<c>names.moves.json</c>, <c>names.abilities.json</c>, <c>names.items.json</c>), each in the shape of <c>names.json</c>
/// itself and holding only the sections it writes (<c>"moves": { "Tackle": "…" }</c> and
/// <c>"descriptions": { "moves": { "Tackle": "…" } }</c>). They are read after <c>names.json</c>, in the order of their
/// names, and an entry of theirs wins over the importer's. The importer writes <c>names.json</c> alone and never touches
/// them: they are how a language PokeAPI doesn't name (Romanian, whose names and descriptions are our own) has names.
/// </para>
/// </summary>
public static class LocalNames
{
    public const string FileName = "names.json";

    /// <summary>The hand-written files a language may have beside <see cref="FileName"/>: <c>names.&lt;kind&gt;.json</c>.</summary>
    public const string OwnFilePattern = "names.*.json";

    /// <summary>The name of a language's hand-written file for one kind of name (<c>moves</c>, <c>abilities</c>, <c>items</c>).</summary>
    public static string OwnFileName(string kind) => $"names.{kind}.json";

    private sealed class Names
    {
        public Dictionary<string, string> Species = new(), Categories = new(), Forms = new(), Moves = new(), Abilities = new(),
            Items = new(), Types = new(), Natures = new(), Places = new(), MoveText = new(), AbilityText = new(), ItemText = new(),
            Accessories = new(), Backdrops = new(), Themes = new(), Seals = new(), Traps = new(), Spheres = new(), Goods = new(), Ribbons = new(), Decorations = new(),
            Clothes = new(), ClothesText = new();
    }

    private static readonly ConcurrentDictionary<string, Names?> Loaded = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>Whether the chosen language is the pseudo-language, which brackets every name.</summary>
    private static bool Bracketed => Text.Language.Pseudo;

    /// <summary>The names of a language, or null where it has no file of them (English, the pseudo-language).</summary>
    private static Names? For(string tag) => Loaded.GetOrAdd(tag, Read);

    private static Names? Current => Text.Language.Pseudo || Text.Current == Text.English ? null : For(Text.Current);

    /// <summary>Whether a language has names of its own: the importer's file, hand-written ones (<see cref="OwnFilePattern"/>), or both.</summary>
    public static bool Has(string tag) => tag != Text.English && For(tag) != null;

    /// <summary>The entries of one section of a language's file, keyed by English name (nothing for a language with no file).</summary>
    public static IReadOnlyDictionary<string, string> Section(string tag, string section)
    {
        var names = For(tag);
        return names == null ? new Dictionary<string, string>() : Pick(names, section);
    }

    /// <summary>The sections of a names file, in the order the importer writes them.</summary>
    public static readonly IReadOnlyList<string> Sections = new[] { "species", "categories", "forms", "moves", "abilities", "items", "types", "natures", "places" };

    /// <summary>
    /// The sections only a language's own files write (plan 17 · N6): the contests' accessories, backdrops and themes,
    /// the Seals, the Underground's traps, Spheres and goods, the ribbons, the secret bases' decorations and the player's
    /// clothes (plan 47 · WD7c, with <c>descriptions.clothes</c>). PokeAPI's names
    /// tables have none of them, so the importer writes none. A treasure of the Underground that becomes a bag item is named by <c>items</c>.
    /// </summary>
    public static readonly IReadOnlyList<string> OwnOnlySections = new[] { "accessories", "backdrops", "themes", "seals", "traps", "spheres", "goods", "ribbons", "decorations", "clothes" };

    /// <summary>The descriptions blocks of a names file.</summary>
    public static readonly IReadOnlyList<string> DescriptionSections = new[] { "moves", "abilities", "items" };

    private static Dictionary<string, string> Pick(Names n, string section) => section switch
    {
        "species" => n.Species, "categories" => n.Categories, "forms" => n.Forms, "moves" => n.Moves, "abilities" => n.Abilities,
        "items" => n.Items, "types" => n.Types, "natures" => n.Natures, "places" => n.Places,
        "accessories" => n.Accessories, "backdrops" => n.Backdrops, "themes" => n.Themes, "seals" => n.Seals,
        "traps" => n.Traps, "spheres" => n.Spheres, "goods" => n.Goods, "ribbons" => n.Ribbons, "decorations" => n.Decorations,
        "clothes" => n.Clothes, "descriptions.clothes" => n.ClothesText,
        "descriptions.moves" => n.MoveText, "descriptions.abilities" => n.AbilityText, "descriptions.items" => n.ItemText,
        _ => throw new ArgumentException($"No section {section} in a names file")
    };

    // ------------------------------------------------------------------ what is shown

    /// <summary>A species' name: <paramref name="english"/> in English, its own in a language that names it.</summary>
    public static string Species(string english) => Show(Current?.Species, english);

    /// <summary>A form's name: its own where the language names it, else the species' name in front of the English form's words (<c>Dracaufeu-Mega-X</c>).</summary>
    public static string Form(string formName, string speciesName)
    {
        var names = Current;
        if (names != null && names.Forms.TryGetValue(formName, out var own)) return Wrap(own);
        if (names != null && formName.StartsWith(speciesName + "-", StringComparison.Ordinal) && names.Species.TryGetValue(speciesName, out var species))
            return Wrap(species + formName[speciesName.Length..]);
        return Wrap(formName);
    }

    /// <summary>
    /// The whole phrase a species' kind is shown as ("Seed Pokémon"): the language's own category where the importer
    /// found one (PokeAPI's genus, whole), else the language's <c>pokedex.kind</c> around the English category.
    /// </summary>
    public static string Kind(string speciesName, string englishCategory)
    {
        var names = Current;
        if (names != null && names.Categories.TryGetValue(speciesName, out var own)) return own;
        return Text.Of("pokedex.kind", ("category", englishCategory));
    }

    /// <summary>A species' category as the <c>{category}</c> of the language's own kind phrase: the language's genus whole, or the English word.</summary>
    public static string Category(string speciesName, string englishCategory) =>
        Current != null && Current.Categories.TryGetValue(speciesName, out var own) ? own : englishCategory;

    public static string Move(string english) => Show(Current?.Moves, english);
    public static string Ability(string english) => Show(Current?.Abilities, english);
    public static string Item(string english) => Show(Current?.Items, english);
    public static string Place(string english) => Show(Current?.Places, english);
    public static string Accessory(string english) => Show(Current?.Accessories, english);
    public static string Backdrop(string english) => Show(Current?.Backdrops, english);
    public static string Theme(string english) => Show(Current?.Themes, english);
    public static string Seal(string english) => Show(Current?.Seals, english);
    public static string Trap(string english) => Show(Current?.Traps, english);
    public static string Sphere(string english) => Show(Current?.Spheres, english);
    public static string Good(string english) => Show(Current?.Goods, english);
    public static string Ribbon(string english) => Show(Current?.Ribbons, english);
    public static string Decoration(string english) => Show(Current?.Decorations, english);
    public static string Garment(string english) => Show(Current?.Clothes, english);

    /// <summary>
    /// The one word of a shown name the decorating screen letters a piece with: the English name's last
    /// ("Plain <em>Table</em>"), the first where the language names the thing itself ("<em>Masă</em> simplă").
    /// </summary>
    public static string HeadWord(string shown, bool english)
    {
        if (english) return shown[(shown.LastIndexOf(' ') + 1)..];
        int space = shown.IndexOf(' ');
        return (space < 0 ? shown : shown[..space]).TrimEnd(':');
    }

    /// <summary>
    /// A place's name as it is shown (plan 17 · N4), by the first of these a language has: the place's own file
    /// (<c>maps/&lt;Name&gt;.json</c> or an overlay's, <paramref name="place"/> being its map's name or area's key), PokeAPI's
    /// name for it (<c>names.json</c>), the <c>places</c> section of the language's <c>ui.json</c> for a place PokeAPI
    /// doesn't name, and the English. The pseudo-language brackets the English. <c>{player}</c> is left for the caller to fill.
    /// </summary>
    public static string PlaceShown(string? place, string english)
    {
        if (english.Length == 0) return english;
        if (Bracketed) return Text.Language.Bracket(english);
        if (Text.PlaceName(place, english) is { } own) return own;
        if (Current?.Places is { } places && places.TryGetValue(english, out var named)) return named;
        string name = Models.Trainer.KeyOf(english);
        string key = $"places.{name}";
        if (Text.HasOwn(key)) return Text.Of(key);
        // A name kept with no place to find its file by (where a Pokémon was met): a room's, which only the room's own
        // file has (the bug hunt's twelfth pass), and one kept with the player's or the rival's name filled in. A sign
        // is handed its place and keeps to that place's file; English has nothing to look up
        if (place != null || Text.Current == Text.English) return english;
        var rooms = TranslationFiles.PlaceNames(Text.Current);
        if (rooms.Names.TryGetValue(english, out var room)) return room;
        foreach (var (withHoles, shown) in rooms.WithPlaceholders)
            if (PlayerIdentity.Fill(withHoles) == english) return PlayerIdentity.Fill(shown);
        return english;
    }

    /// <summary>A type's name in the language's names file; null where it has none (the string table then names it).</summary>
    public static string? TypeName(PokemonType type) => Current != null && Current.Types.TryGetValue(type.ToString(), out var n) ? n : null;

    /// <summary>A nature's name in the language's names file; null where it has none.</summary>
    public static string? NatureName(Nature nature) => Current != null && Current.Natures.TryGetValue(nature.ToString(), out var n) ? n : null;

    /// <summary>A move's description: PokeAPI's own short prose where the language has it, else the English one.</summary>
    public static string MoveDescription(string move, string english) => Show(Current?.MoveText, move, english);
    public static string AbilityDescription(string ability, string english) => Show(Current?.AbilityText, ability, english);
    public static string GarmentDescription(string garment, string english) => Show(Current?.ClothesText, garment, english);
    public static string ItemDescription(string item, string english) => Show(Current?.ItemText, item, english);

    private static string Show(Dictionary<string, string>? table, string english) => Show(table, english, english);

    private static string Show(Dictionary<string, string>? table, string key, string english) =>
        Wrap(table != null && table.TryGetValue(key, out var own) ? own : english);

    private static string Wrap(string name) => Bracketed ? Text.Language.Bracket(name) : name;

    // ------------------------------------------------------------------ the files

    /// <summary>The files a language's names are read from, in the order they are read: <c>names.json</c>, then its own files by name.</summary>
    public static IReadOnlyList<string> FilesOf(string tag)
    {
        var files = new List<string>();
        if (tag == Text.English) return files;
        string folder = GameDataFiles.PathOf(Path.Combine("text", tag));
        if (!Directory.Exists(folder)) return files;
        string main = Path.Combine(folder, FileName);
        if (File.Exists(main)) files.Add(main);
        files.AddRange(Directory.GetFiles(folder, OwnFilePattern).Where(f => Path.GetFileName(f) != FileName)
            .OrderBy(f => Path.GetFileName(f), StringComparer.Ordinal));
        return files;
    }

    private static Names? Read(string tag)
    {
        var files = FilesOf(tag);
        if (files.Count == 0) return null;
        var names = new Names();
        foreach (string path in files)
        {
            using var document = JsonDocument.Parse(File.ReadAllText(path));
            foreach (var section in document.RootElement.EnumerateObject())
            {
                if (section.Name == "descriptions")
                {
                    foreach (var d in section.Value.EnumerateObject()) Fill(Pick(names, "descriptions." + d.Name), d.Value);
                    continue;
                }
                Fill(Pick(names, section.Name), section.Value);
            }
        }
        return names;
    }

    private static void Fill(Dictionary<string, string> into, JsonElement section)
    {
        foreach (var entry in section.EnumerateObject()) into[entry.Name] = entry.Value.GetString() ?? "";
    }
}
