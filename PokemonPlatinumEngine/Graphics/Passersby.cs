using System;
using Raylib_cs;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// The people who pass by in an open region's streets (style guide, "Open world", "Townsfolk"): nobody in particular,
/// each worked out from a number, so a town holds a crowd of whom no two are dressed alike. A look named
/// <c>passer_&lt;number&gt;</c> is one of them wherever a look is asked for (<see cref="CharacterStyle.For"/>): the
/// build, the skin, the hair and its cut, the face and the clothes, out of a wardrobe of quiet everyday colours, so a
/// passer-by is never taken for one of the cast. GPU-free, and the same on every run.
/// </summary>
internal static class Passersby
{
    public const string Prefix = "passer_";

    public static string Name(int number) => Prefix + number;

    /// <summary>The look a name of a passer-by stands for, or null for any other name.</summary>
    public static CharacterStyle? Of(string character) =>
        character.StartsWith(Prefix, StringComparison.OrdinalIgnoreCase) && int.TryParse(character.AsSpan(Prefix.Length), out int n) ? Make(n) : null;

    private static Color C(uint rgb) => new((byte)(rgb >> 16), (byte)(rgb >> 8), (byte)rgb, (byte)255);

    private static readonly uint[] Skins = { 0xFCDAB8, 0xF6CDA6, 0xEFC09A, 0xE2AC82, 0xCC9268, 0xB07850, 0x8A5A3E };
    private static readonly uint[] Hairs = { 0x2A2024, 0x3A2A24, 0x4E3626, 0x6E4A2C, 0x8E5E34, 0xB07C42, 0xD2A860, 0xA8482C };
    private static readonly uint[] Greys = { 0xB8B8C0, 0xD6D6DC, 0x8E8E98 };
    private static readonly uint[] Irises = { 0x4A3426, 0x5E4430, 0x3E6A8A, 0x4E7E5A, 0x6A6E7A };
    private static readonly uint[] Tops = { 0x3E5A7E, 0x7A8FA6, 0xB65A4A, 0x5E7E5A, 0xE4DCCB, 0xC89A4A, 0x7A5A7E, 0x3A4048, 0xD8A8A0, 0x4E8A8A, 0xF0EFEA, 0x9A5A3A };
    private static readonly uint[] Coats = { 0x4A4E5C, 0x8A6A4A, 0x3A4A3E, 0xC2B08E, 0x6A3A40, 0x2E3A52 };
    private static readonly uint[] Trousers = { 0x3A4A6A, 0x2E3038, 0x6A5A46, 0x5A6470, 0x8A7E68, 0x44384A };
    private static readonly uint[] Accents = { 0xF0E8D8, 0xD8B45A, 0x9AB4C8, 0xC86A5A, 0x5A7A6A };
    private static readonly uint[] ShoesOf = { 0x3A2E2A, 0x5E4632, 0x2A2A30, 0xD8D4CC, 0x7A4A3A };

    private static CharacterStyle Make(int number)
    {
        var d = new SplitMix(SplitMix.Mix(0x9A55E7u, (uint)number, 7u));
        bool Chance(float share) => d.Float() < share;
        Color From(uint[] colours) => C(colours[d.Int(colours.Length)]);
        bool woman = (number & 1) == 0;
        float age = d.Float();
        var build = age < 0.12f ? BodyBuild.Child : age < 0.34f ? BodyBuild.Teen : age > 0.86f ? BodyBuild.GrownElder : !woman && Chance(0.25f) ? BodyBuild.GrownBroad : BodyBuild.Grown;
        bool child = build == BodyBuild.Child, elder = build == BodyBuild.GrownElder;
        var s = new CharacterStyle
        {
            Kit = Data.CharacterKit.Grown, Build = build, Lashes = woman, Curved = woman && !child ? true : null,
            Skin = From(Skins), HairColor = elder ? From(Greys) : From(Hairs), Eyes = From(Irises),
            Hair = woman ? d.Pick(HairCut.Long, HairCut.Long, HairCut.Ponytail, HairCut.Bun, HairCut.Short, child ? HairCut.Bunches : HairCut.Curls)
                : elder ? d.Pick(HairCut.Swept, HairCut.Bald, HairCut.Short) : d.Pick(HairCut.Short, HairCut.Short, HairCut.Swept, HairCut.Curls, HairCut.Spiky),
            Top = From(Tops), Accent = From(Accents), Bottom = From(Trousers), Shoes = From(ShoesOf), Height = 0.965f + 0.07f * d.Float()
        };
        // A wardrobe of whole outfits, never a flag against another
        int outfit = d.Int(child ? 3 : 8);
        switch (outfit)
        {
            case 0: s.ShortSleeves = true; s.Shorts = !elder && Chance(0.5f); break;
            case 1: s.Stripes = true; break;
            case 2: s.Hood = true; break;
            case 3: s.Jacket = true; break;
            case 4: s.Coat = true; s.Top = From(Coats); s.Scarf = Chance(0.4f); break;
            case 5: s.ShortCoat = true; s.Top = From(Coats); s.Buttoned = true; break;
            case 6: s.Vest = From(Coats); s.Top = C(0xF0EFEA); s.Tie = !woman; break;
            default: s.Scarf = Chance(0.3f); break;
        }
        if (woman && !s.Shorts && Chance(0.45f)) { if ((Chance(0.4f) || elder) && !child) s.LongSkirt = true; s.Skirt = true; }
        if (Chance(0.3f)) (s.Hat, s.HatColor, s.HatBand) = (woman ? d.Pick(Headwear.WideHat, Headwear.Beret, Headwear.Beanie) : elder ? d.Pick(Headwear.FlatCap, Headwear.Fedora) : d.Pick(Headwear.Cap, Headwear.Beanie, Headwear.FlatCap), From(Coats), From(Accents));
        if (Chance(0.35f)) (s.Bag, s.BagKind) = (From(ShoesOf), child || build == BodyBuild.Teen ? BagKind.Backpack : woman ? d.Pick(BagKind.Shoulder, BagKind.Tote) : d.Pick(BagKind.Shoulder, BagKind.Backpack));
        if (Chance(elder ? 0.5f : 0.15f)) s.Glasses = C(0x3A3238);
        if (!woman && !child && build != BodyBuild.Teen) { s.Beard = Chance(elder ? 0.4f : 0.18f); s.Mustache = s.Beard && Chance(0.6f) || Chance(0.12f); }
        return s;
    }
}
