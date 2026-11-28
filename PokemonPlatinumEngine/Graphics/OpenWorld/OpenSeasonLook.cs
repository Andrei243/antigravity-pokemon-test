using System;
using Raylib_cs;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// What a season changes of the open world's look (plan 46 · CP16; style guide, "Seasons in the open world"): the four
/// green covers' colours as the ground's program is handed them, the tufts' colours and whether flowers grow, and the
/// trees' crowns. No GPU calls, so the numbers can be held to the style guide.
/// <para><see cref="Default"/> is the open world as it has always been, the literals of <see cref="OpenCoverArt"/>,
/// <see cref="OpenGrass"/> and <see cref="OpenTreeArt"/> themselves, which every region without seasons is drawn with and
/// what spring is: nothing of it is worked out again.</para>
/// </summary>
internal sealed record OpenSeasonLook(
    (Color Base, Color Patch, Color Dark, Color Light)[]? Greens,
    (Color Root, Color Tip)[]? Tufts,
    bool Flowers,
    (Color A, Color B) BroadDark, (Color A, Color B) BroadLight,
    (Color A, Color B) PineDark, (Color A, Color B) PineLight)
{
    private static Color Rgb(int r, int g, int b) => new(r, g, b, 255);

    /// <summary>The covers a season recolours, in the order of <see cref="Greens"/>: the three grasses and the highland.</summary>
    public static readonly OpenCover[] GreenCovers = { OpenCover.Grass, OpenCover.GrassLight, OpenCover.GrassDeep, OpenCover.Highland };

    /// <summary>The open world's own look: no season, or spring. Its greens and tufts are none, so the table's own stand.</summary>
    public static readonly OpenSeasonLook Default = new(null, null, true,
        (Rgb(44, 96, 40), Rgb(54, 106, 44)), (Rgb(120, 182, 70), Rgb(142, 196, 78)),
        (Rgb(30, 76, 52), Rgb(36, 84, 54)), (Rgb(84, 142, 86), Rgb(98, 154, 90)));

    public static readonly OpenSeasonLook Summer = new(
        new[]
        {
            (Rgb(86, 176, 84), Rgb(102, 188, 90), Rgb(56, 134, 70), Rgb(146, 212, 108)),
            (Rgb(102, 188, 90), Rgb(114, 196, 98), Rgb(72, 156, 76), Rgb(156, 220, 118)),
            (Rgb(66, 150, 76), Rgb(78, 162, 82), Rgb(46, 114, 70), Rgb(118, 194, 102)),
            (Rgb(124, 160, 98), Rgb(136, 170, 108), Rgb(92, 130, 74), Rgb(166, 198, 134))
        },
        new[] { (Rgb(62, 138, 60), Rgb(118, 196, 92)), (Rgb(76, 150, 66), Rgb(132, 206, 100)), (Rgb(44, 114, 56), Rgb(94, 174, 86)), (Rgb(90, 124, 74), Rgb(146, 180, 114)) },
        true,
        (Rgb(34, 84, 34), Rgb(44, 94, 38)), (Rgb(100, 166, 58), Rgb(120, 180, 66)),
        (Rgb(26, 70, 48), Rgb(32, 78, 50)), (Rgb(74, 134, 78), Rgb(88, 146, 84)));

    public static readonly OpenSeasonLook Autumn = new(
        new[]
        {
            (Rgb(176, 170, 92), Rgb(192, 182, 104), Rgb(128, 112, 58), Rgb(222, 206, 130)),
            (Rgb(192, 182, 104), Rgb(204, 192, 116), Rgb(156, 138, 70), Rgb(232, 214, 140)),
            (Rgb(156, 146, 80), Rgb(168, 156, 90), Rgb(112, 92, 46), Rgb(206, 186, 112)),
            (Rgb(168, 138, 86), Rgb(180, 150, 96), Rgb(124, 96, 60), Rgb(212, 184, 130))
        },
        new[] { (Rgb(140, 120, 58), Rgb(220, 196, 112)), (Rgb(156, 136, 68), Rgb(230, 206, 124)), (Rgb(120, 96, 48), Rgb(200, 170, 92)), (Rgb(140, 96, 58), Rgb(206, 160, 104)) },
        false,
        (Rgb(150, 60, 30), Rgb(164, 82, 34)), (Rgb(236, 150, 56), Rgb(244, 184, 72)),
        (Rgb(32, 72, 52), Rgb(38, 80, 54)), (Rgb(82, 128, 84), Rgb(96, 140, 88)));

    public static readonly OpenSeasonLook Winter = new(
        new[]
        {
            (Rgb(146, 156, 146), Rgb(160, 168, 158), Rgb(100, 110, 100), Rgb(204, 212, 216)),
            (Rgb(160, 168, 158), Rgb(172, 178, 170), Rgb(112, 120, 110), Rgb(212, 218, 222)),
            (Rgb(128, 140, 130), Rgb(142, 152, 142), Rgb(88, 98, 90), Rgb(190, 198, 202)),
            (Rgb(172, 182, 186), Rgb(184, 192, 196), Rgb(128, 138, 144), Rgb(214, 220, 228))
        },
        new[] { (Rgb(108, 112, 100), Rgb(198, 204, 206)), (Rgb(118, 122, 110), Rgb(206, 210, 212)), (Rgb(92, 98, 88), Rgb(184, 190, 192)), (Rgb(130, 136, 140), Rgb(210, 216, 222)) },
        false,
        (Rgb(118, 126, 138), Rgb(128, 136, 148)), (Rgb(222, 228, 240), Rgb(232, 236, 246)),
        (Rgb(30, 72, 54), Rgb(36, 80, 56)), (Rgb(214, 224, 236), Rgb(226, 232, 242)));

    /// <summary>The look of a season's open map; none (a region without seasons) or spring is the open world's own.</summary>
    public static OpenSeasonLook For(Season? season) => season switch
    {
        Season.Summer => Summer,
        Season.Autumn => Autumn,
        Season.Winter => Winter,
        _ => Default
    };

    /// <summary>Whether a season's look is the open world's own (none, or spring): what nothing is made again for.</summary>
    public static bool IsOwn(Season? season) => ReferenceEquals(For(season), Default);

    /// <summary>A cover's colours under this look: a green cover's the season's, every other the table's own.</summary>
    public (Color Base, Color Patch, Color Dark, Color Light) ColoursOf(OpenCover cover)
    {
        if (Greens != null)
        {
            int i = Array.IndexOf(GreenCovers, cover);
            if (i >= 0) return Greens[i];
        }
        return OpenCoverArt.ColoursOf(cover);
    }

    /// <summary>A tuft's root and tip under this look, by the cover's tuft (<see cref="OpenGrass.VariantOf"/>).</summary>
    public (Color Root, Color Tip) TuftOf(int variant) => Tufts != null ? Tufts[variant] : OpenGrass.ColoursOf(variant);
}
