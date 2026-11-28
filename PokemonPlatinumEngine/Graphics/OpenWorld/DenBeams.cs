using System;
using System.Collections.Generic;
using System.Numerics;
using Raylib_cs;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>
/// A Max Raid den whose beam stands today: the middle of its ring on the ground, in metres, and its boss's stars; or a Tera
/// crystal of Paldea's (plan 34 · PD7), whose <see cref="Tera"/> colours a shorter glow over a crystal at its foot.
/// </summary>
internal readonly record struct DenBeam(Vector3 Foot, int Stars, Models.TeraType? Tera = null);

/// <summary>
/// The beams of light over Galar's lit Max Raid dens (plan 33 · GL3, its second session; style guide, "Max Raid dens"):
/// each a column of soft red light rising from its den's ring, about two metres wide at the foot and fading out at
/// thirty metres, breathing over two seconds. Our own. Made as ribbons that face the camera (the weather's own
/// <see cref="WeatherPiece"/>), stacked a few metres at a time so the light fades as it climbs, in three widths: a hot
/// core, the column and a faint halo. A pure function of the beams, the eye and the field's time; GPU-free.
/// </summary>
internal static class DenBeams
{
    /// <summary>How high a beam reaches, how wide its column stands at its foot, and how long one breath takes, in metres and seconds.</summary>
    public const float Height = 30f, Width = 2f, Breath = 2f;

    /// <summary>How many stacked lengths a beam is drawn in, and how far off one is still drawn.</summary>
    public const int Lengths = 6;
    public const float Reach = 420f;

    /// <summary>The beam's red, deepening toward its top.</summary>
    public static readonly Color Foot = new(255, 92, 70, 255), Top = new(214, 36, 52, 255);

    /// <summary>The three widths a beam is laid in (a share of <see cref="Width"/>) and how strong each is.</summary>
    private static readonly (float Share, float Strength)[] Layers = { (0.35f, 0.85f), (1f, 0.45f), (2.4f, 0.14f) };

    /// <summary>
    /// The ribbons of every beam within <see cref="Reach"/> of the eye: their light added to <paramref name="into"/>, which
    /// is drawn additively, and a black crystal's body to <paramref name="solid"/>, which is drawn over the picture first,
    /// since dark light adds nothing (to <paramref name="into"/> too where no list is handed for it).
    /// </summary>
    public static void Pieces(IReadOnlyList<DenBeam> beams, Vector3 eye, double time, List<WeatherPiece> into, List<WeatherPiece>? solid = null)
    {
        into.Clear();
        solid?.Clear();
        if (beams.Count == 0) return;
        // A two-second breath: between 80 % and 100 % of its light
        float breath = 0.9f + 0.1f * MathF.Sin((float)(time % 3600.0) * MathF.Tau / Breath);
        foreach (var beam in beams)
        {
            if (Vector3.DistanceSquared(beam.Foot, eye) > Reach * Reach) continue;
            if (beam.Tera is { } tera)
            {
                Crystal(beam, tera, breath, into, solid ?? into, eye);
                continue;
            }
            // A boss of more stars stands a little brighter in its column (four and five stars the brightest)
            float stars = 0.85f + 0.05f * Math.Clamp(beam.Stars, 1, 5);
            for (int i = 0; i < Lengths; i++)
            {
                float y0 = Height * i / Lengths, y1 = Height * (i + 1) / Lengths;
                // Full at the foot, gone at the top: the strength of a length is that of its middle
                float fade = 1f - (i + 0.5f) / Lengths;
                fade *= fade;
                var colour = Mix(Foot, Top, (i + 0.5f) / Lengths);
                foreach (var (share, strength) in Layers)
                {
                    int alpha = (int)MathF.Round(255f * strength * fade * breath * stars);
                    if (alpha <= 0) continue;
                    into.Add(new WeatherPiece(beam.Foot + new Vector3(0, y1, 0), beam.Foot + new Vector3(0, y0, 0), Width * share,
                        new Color(colour.R, colour.G, colour.B, (byte)Math.Min(255, alpha))));
                }
            }
        }
    }

    /// <summary>How high a Tera crystal's glow reaches, and how tall and wide the crystal at its foot stands, in metres (plan 34 · PD7).</summary>
    public const float CrystalGlow = 14f, CrystalHeight = 1.6f, CrystalWidth = 1.1f;

    /// <summary>The colour of a Tera Type's crystal: its type's own light (a move's colours), a Stellar crystal white.</summary>
    public static Color CrystalColour(Models.TeraType tera) =>
        tera.IsStellar ? new Color(250, 250, 255, 255) : MoveFx.ColorsOf(tera.Type).Main;

    /// <summary>
    /// A Tera crystal's pieces (plan 34 · PD7; style guide, "Tera crystals"; w117): a faceted point of crystal, a main
    /// shard and two smaller ones leaning out from its foot, each a kite (narrow at the ground, widest a third of the way
    /// up, tapering to its point without a step), its body laid over the picture in its colour with a lit facet beside the
    /// ridge and a shaded one under it, and a bright ridge and glints added; over it a glow of its type's colour, half as
    /// wide as a den's beam and under half as high, fading to nothing as it climbs and breathing as a den's does.
    /// </summary>
    private static void Crystal(DenBeam beam, Models.TeraType tera, float breath, List<WeatherPiece> into, List<WeatherPiece> solid, Vector3 eye)
    {
        var colour = CrystalColour(tera);
        var light = Mix(colour, new Color(255, 255, 255, 255), 0.55f);
        float stars = 0.85f + 0.03f * Math.Clamp(beam.Stars, 1, 7);
        // A black crystal (plan 34 · PD9, six and seven stars): a body near black, a fifth taller, lit from within
        bool black = IsBlack(beam.Stars);
        float height = black ? CrystalHeight * 1.2f : CrystalHeight;
        // Across the picture: the crystal's facets stand to either side of its ridge as the eye sees it
        var toEye = eye - beam.Foot;
        toEye.Y = 0f;
        var across = toEye.LengthSquared() > 1e-6f ? Vector3.Normalize(Vector3.Cross(Vector3.UnitY, toEye)) : Vector3.UnitX;
        var body = black ? BlackBody : Mix(colour, new Color(20, 20, 40, 255), 0.18f);
        var lit = black ? Mix(BlackBody, colour, 0.28f) : Mix(colour, new Color(255, 255, 255, 255), 0.35f);
        var shade = black ? Mix(BlackBody, new Color(0, 0, 0, 255), 0.4f) : Mix(colour, new Color(10, 10, 30, 255), 0.42f);
        byte bodyA = (byte)(black ? 245 : 235);
        // The two small shards first (behind the main one), leaning out from its foot, then the main shard
        foreach (var (offset, lean, size) in new[] { (-0.34f, -0.30f, 0.56f), (0.36f, 0.26f, 0.48f), (0f, 0f, 1f) })
        {
            var foot = beam.Foot + across * (offset * CrystalWidth);
            var top = foot + new Vector3(0, height * size, 0) + across * (lean * CrystalWidth * size);
            Shard(foot, top, CrystalWidth * size, across, body, lit, shade, bodyA, solid);
            // The ridge: a bright line up the shard's middle, added
            var ridge = black ? colour : light;
            var shoulder = Vector3.Lerp(foot, top, Shoulder);
            int ridgeA = (int)((black ? 200 : 210) * breath * stars);
            into.Add(new WeatherPiece(top, shoulder, 0f, new Color(ridge.R, ridge.G, ridge.B, (byte)Math.Min(255, ridgeA)), CrystalWidth * size * (black ? 0.16f : 0.12f)));
            into.Add(new WeatherPiece(shoulder, foot, CrystalWidth * size * (black ? 0.16f : 0.12f), new Color(ridge.R, ridge.G, ridge.B, (byte)Math.Min(255, ridgeA * 3 / 4)),
                CrystalWidth * size * 0.06f));
        }
        // A glint near the point of the main shard
        var glint = beam.Foot + new Vector3(0, height * 0.78f, 0) + across * (0.06f * CrystalWidth);
        var spark = new Color(255, 255, 255, (int)(180 * breath));
        into.Add(new WeatherPiece(glint + new Vector3(0, 0.1f, 0), glint, 0f, spark, 0.06f));
        into.Add(new WeatherPiece(glint, glint - new Vector3(0, 0.1f, 0), 0.06f, spark, 0f));
        // The glow over it
        for (int i = 0; i < Lengths; i++)
        {
            // From the point to its top (begun lower, its flat foot cut across the crystal's body)
            float from = height;
            float y0 = from + (CrystalGlow - from) * i / Lengths, y1 = from + (CrystalGlow - from) * (i + 1) / Lengths;
            float fade = 1f - (i + 0.5f) / Lengths;
            fade *= fade;
            // Narrowing as it climbs, each length as wide at its foot as the one under it at its head, so the glow is a
            // spire of light and not a stack of boxes (w117), in more widths than a den's so its edge is soft
            float wide0 = 1f - 0.55f * i / Lengths, wide1 = 1f - 0.55f * (i + 1) / Lengths;
            foreach (var (share, strength) in GlowLayers)
            {
                int alpha = (int)MathF.Round(255f * strength * 0.8f * fade * breath * stars);
                if (alpha <= 0) continue;
                into.Add(new WeatherPiece(beam.Foot + new Vector3(0, y1, 0), beam.Foot + new Vector3(0, y0, 0), Width * 0.5f * share * wide1,
                    new Color(colour.R, colour.G, colour.B, (byte)Math.Min(255, alpha)), Width * 0.5f * share * wide0));
            }
        }
    }

    /// <summary>A crystal's glow in five widths, fainter as they widen, so its edge fades rather than ends.</summary>
    private static readonly (float Share, float Strength)[] GlowLayers = { (0.3f, 0.7f), (0.6f, 0.32f), (1f, 0.18f), (1.6f, 0.09f), (2.4f, 0.05f) };

    /// <summary>How far up a shard it is widest (a share of its height).</summary>
    private const float Shoulder = 0.34f;

    /// <summary>
    /// One shard: its body a kite from a foot 0.55 of its width through its shoulder to its point, its lit facet the half
    /// on one side of the ridge (toward the light) and a thin shaded facet down the other edge, all laid over the picture.
    /// </summary>
    private static void Shard(Vector3 foot, Vector3 top, float width, Vector3 across, Color body, Color lit, Color shade, byte alpha, List<WeatherPiece> solid)
    {
        var shoulder = Vector3.Lerp(foot, top, Shoulder);
        solid.Add(new WeatherPiece(top, shoulder, 0f, body with { A = alpha }, width));
        solid.Add(new WeatherPiece(shoulder, foot, width, body with { A = alpha }, width * 0.55f));
        // The shaded facet along the far edge, the lit one beside the ridge on the near side
        var shadeOff = across * (width * 0.36f);
        solid.Add(new WeatherPiece(top - shadeOff * 0.05f, shoulder + shadeOff, 0f, shade with { A = alpha }, width * 0.26f));
        solid.Add(new WeatherPiece(shoulder + shadeOff, foot + shadeOff * 0.55f, width * 0.26f, shade with { A = alpha }, width * 0.14f));
        var litOff = -across * (width * 0.2f);
        solid.Add(new WeatherPiece(top + litOff * 0.05f, shoulder + litOff, 0f, lit with { A = alpha }, width * 0.4f));
        solid.Add(new WeatherPiece(shoulder + litOff, foot + litOff * 0.55f, width * 0.4f, lit with { A = alpha }, width * 0.22f));
    }

    /// <summary>The body of a black crystal (plan 34 · PD9; style guide, "Tera crystals"): near black, lit from within by its core.</summary>
    public static readonly Color BlackBody = new(28, 22, 34, 255);

    /// <summary>Whether a crystal of so many stars is a black one: six and seven, after Paldea's Hall of Fame.</summary>
    public static bool IsBlack(int stars) => stars >= 6;

    private static Color Mix(Color a, Color b, float t) =>
        new((byte)(a.R + (b.R - a.R) * t), (byte)(a.G + (b.G - a.G) * t), (byte)(a.B + (b.B - a.B) * t), (byte)255);
}
