using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Data;

/// <summary>
/// One garment of <c>clothes.json</c>: what it is called, where it is worn, what it costs and how it looks, as
/// values the character kit already has (a colour and a second colour, and the shape's few switches). A garment that
/// costs nothing is everyone's from the start (no hat, no bag).
/// </summary>
public sealed class Garment
{
    public string Id { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public ClothingSlot Slot { get; set; }
    public int Price { get; set; }

    /// <summary>A line about it for the wardrobe's card.</summary>
    public string Description { get; set; } = string.Empty;

    /// <summary>
    /// Its main colour as <c>#rrggbb</c>: the hat's crown, the top, the bottoms, the shoes or the bag. A hat or a
    /// bag with no colour is none at all (bare hair, nothing on the back).
    /// </summary>
    public string? Color { get; set; }

    /// <summary>Its second colour: the hat's band, the top's collar or scarf, the shoes' soles.</summary>
    public string? Accent { get; set; }

    /// <summary>A hat's kind, a <c>Headwear</c> by name (<c>Beret</c>, <c>Cap</c>, <c>FlatCap</c>...).</summary>
    public string? Hat { get; set; }

    // A top's shape
    public bool Coat { get; set; }
    public bool ShortSleeves { get; set; }
    public bool Stripes { get; set; }
    public bool Scarf { get; set; }

    /// <summary>A uniform's shirt (plan 47 · WD7c): a tie in the accent colour under a white collar.</summary>
    public bool Tie { get; set; }

    // The shapes of plan 47 · WD4 (style guide, "The new shapes"): the first four are the sculpting kits' own, which a
    // row could not name before; a top's row says one of them, or a hood, a short coat or both

    /// <summary>A zipped jacket with a ribbed hem and cuffs, on whoever wears it.</summary>
    public bool Jacket { get; set; }

    /// <summary>A coat (<see cref="Coat"/>, or a <see cref="ShortCoat"/>) closed down its front with buttons in the accent colour.</summary>
    public bool Buttoned { get; set; }

    /// <summary>A vest in the garment's colour, open over a shirt in its accent.</summary>
    public bool Vest { get; set; }

    /// <summary>A robe closed to the ankles with a sash in the accent colour.</summary>
    public bool Robe { get; set; }

    /// <summary>A hood lying down on the back, its edge in the accent colour: a hoodie, or a parka on a <see cref="ShortCoat"/>.</summary>
    public bool Hood { get; set; }

    /// <summary>A coat that ends at the top of the thighs, over the trousers or the skirt.</summary>
    public bool ShortCoat { get; set; }

    /// <summary>Shoes only: tall boots to just under the knee, over the trousers' legs.</summary>
    public bool Boots { get; set; }

    /// <summary>Whether a top is one of the shapes a look's own jacket is put off for: any but the first tops and coats.</summary>
    internal bool PutsOffAJacket => Tie || Jacket || Buttoned || Vest || Robe || Hood || ShortCoat;

    /// <summary>
    /// The shape it is worn as in the people's files, where the switches don't say it (plan 47 · WD2): a jacket is
    /// <c>Jacket</c>, which the sculpting kits know only as a look's own. Left out, the switches name it
    /// (<c>CharacterFiles.PieceOf</c>); the kits never read it.
    /// </summary>
    public string? Piece { get; set; }

    // The bottoms' shape: trousers unless one of these
    /// <summary>A pleated skirt to over the knee, or with <see cref="LongSkirt"/> one to the ankles.</summary>
    public bool Skirt { get; set; }

    /// <summary>A skirt to the ankles in soft folds (plan 47 · WD4), in place of the pleated one: a skirt by itself, whether the row says so or not.</summary>
    public bool LongSkirt { get; set; }
    public bool Shorts { get; set; }

    /// <summary>
    /// A bag's kind, a <c>BagKind</c> by name (plan 47 · WD4: <c>Shoulder</c>, <c>Waist</c>, <c>Tote</c>), whose strap or belt is in the
    /// accent colour; left out, the backpack, which wears no accent.
    /// </summary>
    public string? Bag { get; set; }

    /// <summary>
    /// For a garment scattered through a land (plan 47 · WD7a): the region it is given or found in. No counter sells
    /// one, and the home wardrobe heads them "found". Null for everything else.
    /// </summary>
    public string? Found { get; set; }

    /// <summary>For a dyed garment (<see cref="ClothingDatabase.Get"/>): the one it was before the dye, whose name and words its own are made of.</summary>
    internal Garment? Plain { get; init; }

    /// <summary>Its name as it is shown (plan 47 · WD7c): the language's own where its <c>names.clothes.json</c> has one. <see cref="Name"/> is the data's.</summary>
    public string DisplayName => Plain is { } plain
        ? Text.Of("salon.dyedName", ("garment", plain.DisplayName), ("dye", Text.Of($"salon.dye.{ClothingDatabase.DyeIn(Id)!.Id}")))
        : LocalNames.Garment(Name);

    /// <summary>Its line on the wardrobe's card as it is shown.</summary>
    public string DisplayDescription => Description.Length == 0 ? "" : LocalNames.GarmentDescription(Plain?.Name ?? Name, Description);

    public bool IsFree => Price <= 0;

    /// <summary>True for "no hat" and "no bag": the slot left empty.</summary>
    public bool IsNothing => Color == null;

    /// <summary>A <c>#rrggbb</c> colour as its three channels.</summary>
    public static (byte R, byte G, byte B) Rgb(string hex)
    {
        string h = hex.TrimStart('#');
        if (h.Length != 6 || !int.TryParse(h, NumberStyles.HexNumber, CultureInfo.InvariantCulture, out int v))
            throw new FormatException($"'{hex}' is not a colour written #rrggbb");
        return ((byte)(v >> 16), (byte)(v >> 8), (byte)v);
    }
}

/// <summary>
/// A set offered in the new-game introduction (plan 11 · C10): garments of the list, one to a slot, a slot left out
/// being the look's own; <see cref="For"/> keeps it to the boy or the girl (null: both).
/// </summary>
public sealed class OutfitSet
{
    public string Id { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public List<string> Garments { get; set; } = new();
    public PlayerLook? For { get; set; }

    /// <summary>The outfit the set is: each garment in its own slot (garments the data doesn't know are left off).</summary>
    public Outfit Outfit =>
        Garments.Select(ClothingDatabase.Get).OfType<Garment>().Aggregate(Outfit.Own, (o, g) => o.With(g.Slot, g.Id));

    public bool Suits(PlayerLook look) => For == null || For == look;
}

/// <summary>
/// A heading of the home wardrobe (plan 47 · WD7a): a region and the boutiques whose garments stand under it. The
/// order of <c>homes</c> in <c>clothes.json</c> is the headings' order, and a garment sold in several is under the first.
/// </summary>
public sealed class ClothingHome
{
    public string Id { get; set; } = string.Empty;
    public List<string> Boutiques { get; set; } = new();
}

/// <summary>What <c>clothes.json</c> holds: every garment, what each boutique sells by its key, and the introduction's sets.</summary>
public sealed class ClothingData
{
    public List<Garment> Garments { get; set; } = new();

    /// <summary>
    /// Garments of a shape the user hasn't approved yet (plan 47 · WD4, "board first"), by the counter that would sell
    /// them: known by id, so the harness can dress a player in one, but in no list a counter, a script, the introduction
    /// or a wardrobe is made from.
    /// </summary>
    public Dictionary<string, List<Garment>> Proposed { get; set; } = new();

    public Dictionary<string, List<string>> Boutiques { get; set; } = new();
    public List<OutfitSet> Sets { get; set; } = new();

    /// <summary>The home wardrobe's headings (plan 47 · WD7a).</summary>
    public List<ClothingHome> Homes { get; set; } = new();

    /// <summary>The salon's cuts (<c>HairCut</c> by name), colours, eyes and tones (plan 43 · LF3).</summary>
    public List<string> Hair { get; set; } = new();
    public List<SalonColour> HairColours { get; set; } = new();
    public List<SalonColour> EyeColours { get; set; } = new();
    public List<SalonColour> SkinTones { get; set; } = new();

    /// <summary>The dye house's dyes (plan 43 · LF3).</summary>
    public List<Dye> Dyes { get; set; } = new();

    /// <summary>What the salon's chair and the dye house's counter ask.</summary>
    public SalonPrices Prices { get; set; } = new();
}

/// <summary>A colour of the salon's (plan 43 · LF3): its id, named in <c>ui.json</c>'s <c>salon</c> section, and <c>#rrggbb</c>.</summary>
public sealed class SalonColour
{
    public string Id { get; set; } = string.Empty;
    public string Color { get; set; } = "#000000";
}

/// <summary>A dye of the dye house (plan 43 · LF3): the colour and accent it gives a garment, the berry it is made with, and whether a counter sells it.</summary>
public sealed class Dye
{
    public string Id { get; set; } = string.Empty;
    public string Color { get; set; } = "#ffffff";
    public string Accent { get; set; } = "#ffffff";
    public string Berry { get; set; } = string.Empty;
    public bool Sold { get; set; } = true;
}

/// <summary>What each change at the salon costs, and a dye at the counter (plan 43 · LF3).</summary>
public sealed class SalonPrices
{
    public int Cut { get; set; } = 2000;
    public int Colour { get; set; } = 1500;
    public int Eyes { get; set; } = 1000;
    public int Skin { get; set; } = 1000;
    public int Dye { get; set; } = 800;
}

/// <summary>
/// The clothes the player can wear (plan 11 · C9 and C10, first part): the garments, and the boutiques' stock by key
/// (<c>wardrobe "jubilife"</c> in a script). Our own clothes; Platinum has no boutique, so none of this is imported.
/// </summary>
public static class ClothingDatabase
{
    public const string FileName = "clothes.json";

    private static readonly ClothingData Data = GameDataFiles.Load<ClothingData>(FileName);
    private static readonly Dictionary<string, Garment> ById = Data.Garments.Concat(Data.Proposed.Values.SelectMany(p => p)).ToDictionary(g => g.Id, StringComparer.OrdinalIgnoreCase);

    public static IReadOnlyList<Garment> All => Data.Garments;

    /// <summary>The garments that wait for the user's word on their shape, by the counter that would sell them (<see cref="ClothingData.Proposed"/>): never among <see cref="All"/>.</summary>
    public static IReadOnlyDictionary<string, List<Garment>> Proposed => Data.Proposed;

    public static IReadOnlyDictionary<string, List<string>> Boutiques => Data.Boutiques;

    /// <summary>
    /// A garment by id; a dyed one (<c>striped_tee~mint</c>, plan 43 · LF3) is its garment in the dye's colours, named
    /// for both. Null for an id the data doesn't know, a dye on nothing, or a dye on a garment that has no colour.
    /// </summary>
    public static Garment? Get(string? id)
    {
        if (id == null) return null;
        if (ById.TryGetValue(id, out var g)) return g;
        int at = id.IndexOf(DyeMark);
        if (at <= 0 || !ById.TryGetValue(id[..at], out var plain) || plain.IsNothing || DyeOf(id[(at + 1)..]) is not { } dye) return null;
        return new Garment
        {
            Id = plain.Id + DyeMark + dye.Id, Name = Text.Of("salon.dyedName", ("garment", plain.Name), ("dye", Text.Of($"salon.dye.{dye.Id}"))),
            Slot = plain.Slot, Price = plain.Price, Description = plain.Description, Found = plain.Found,
            Color = dye.Color, Accent = dye.Accent, Hat = plain.Hat, Coat = plain.Coat, ShortSleeves = plain.ShortSleeves,
            Stripes = plain.Stripes, Scarf = plain.Scarf, Tie = plain.Tie, Skirt = plain.Skirt, LongSkirt = plain.LongSkirt, Shorts = plain.Shorts, Bag = plain.Bag,
            Jacket = plain.Jacket, Buttoned = plain.Buttoned, Vest = plain.Vest, Robe = plain.Robe, Hood = plain.Hood, ShortCoat = plain.ShortCoat, Boots = plain.Boots,
            Piece = plain.Piece, Plain = plain
        };
    }

    /// <summary>What joins a garment's id and its dye's in a dyed garment's id.</summary>
    public const char DyeMark = '~';

    /// <summary>A dyed garment's id: the garment's and the dye's.</summary>
    public static string DyedId(string garment, string dye) => PlainOf(garment) + DyeMark + dye;

    /// <summary>A garment's own id with any dye taken off.</summary>
    public static string PlainOf(string garment) => garment.IndexOf(DyeMark) is var at and > 0 ? garment[..at] : garment;

    /// <summary>The dye a garment's id names; null for a garment not dyed.</summary>
    public static Dye? DyeIn(string garment) => garment.IndexOf(DyeMark) is var at and > 0 ? DyeOf(garment[(at + 1)..]) : null;

    public static IReadOnlyList<string> Cuts => Data.Hair;
    public static IReadOnlyList<SalonColour> HairColours => Data.HairColours;
    public static IReadOnlyList<SalonColour> EyeColours => Data.EyeColours;
    public static IReadOnlyList<SalonColour> SkinTones => Data.SkinTones;
    public static IReadOnlyList<Dye> Dyes => Data.Dyes;
    public static SalonPrices Prices => Data.Prices;

    public static Dye? DyeOf(string? id) => Data.Dyes.FirstOrDefault(d => string.Equals(d.Id, id, StringComparison.OrdinalIgnoreCase));
    public static SalonColour? HairColourOf(string? id) => Data.HairColours.FirstOrDefault(c => string.Equals(c.Id, id, StringComparison.OrdinalIgnoreCase));
    public static SalonColour? EyeColourOf(string? id) => Data.EyeColours.FirstOrDefault(c => string.Equals(c.Id, id, StringComparison.OrdinalIgnoreCase));
    public static SalonColour? SkinToneOf(string? id) => Data.SkinTones.FirstOrDefault(c => string.Equals(c.Id, id, StringComparison.OrdinalIgnoreCase));

    /// <summary>What a boutique sells, in the file's order; an unknown key sells nothing.</summary>
    public static List<Garment> Stock(string? boutique) =>
        boutique != null && Data.Boutiques.TryGetValue(boutique, out var ids) ? ids.Select(Get).OfType<Garment>().ToList() : new();

    /// <summary>The home wardrobe's headings, in their order (plan 47 · WD7a); <see cref="FoundHome"/> comes after them.</summary>
    public static IReadOnlyList<ClothingHome> Homes => Data.Homes;

    /// <summary>The heading of the garments given or found, in no counter's stock.</summary>
    public const string FoundHome = "found";

    /// <summary>
    /// The heading a garment stands under at home (plan 47 · WD7a): <see cref="FoundHome"/> for one given or found, else
    /// the first region whose boutiques sell it; null for the free ones and for one nothing sells. Read from the data
    /// alone, never from a save: where it was bought is not remembered. A dyed garment stands with its plain one.
    /// </summary>
    public static string? HomeOf(string? garment)
    {
        if (garment == null || Get(PlainOf(garment)) is not { IsFree: false } g) return null;
        if (g.Found != null) return FoundHome;
        return Data.Homes.FirstOrDefault(h => h.Boutiques.Any(b =>
            Data.Boutiques.TryGetValue(b, out var ids) && ids.Contains(g.Id, StringComparer.OrdinalIgnoreCase)))?.Id;
    }

    /// <summary>The free garments: everyone's from the start.</summary>
    public static IEnumerable<Garment> Free => Data.Garments.Where(g => g.IsFree);

    /// <summary>Every set of the introduction, in the file's order.</summary>
    public static IReadOnlyList<OutfitSet> Sets => Data.Sets;

    /// <summary>The sets offered to <paramref name="look"/>, in the file's order.</summary>
    public static List<OutfitSet> SetsFor(PlayerLook look) => Data.Sets.Where(s => s.Suits(look)).ToList();
}
