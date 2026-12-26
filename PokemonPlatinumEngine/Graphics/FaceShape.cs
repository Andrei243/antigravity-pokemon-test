using System;
using System.Numerics;
using Raylib_cs;
using PokemonPlatinumEngine.Core;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The kind of face a look has (style guide, "Characters from files", "Faces of their own"); left out, one worked out from its name.</summary>
internal enum FaceKind { Soft, Round, Square, Long, Sharp, Heart }

/// <summary>
/// A grown person's own face (style guide, "Characters from files", "Faces of their own"): the one head a build's file
/// has, bent a little in the engine by a dozen measures (the jaw, the chin, the cheekbones, the nose, the eyes, the
/// brow, the mouth) and coloured as living skin is (warmer on the cheeks, the nose, the ears and the lids, cooler
/// under the jaw, a shadow of a beard on some men). The measures are the look's kind (<c>face</c> in characters.json)
/// and, over it, small differences decided by its name, so two of a kind are never one face. Everything that grows on
/// or lies over the head (the eyes, the brows, a beard, glasses, the hair) is bent by the same rule and stays on it.
/// Lengths are shares of half the head's height; nought everywhere is the file's own face. GPU-free.
/// </summary>
internal sealed record FaceShape
{
    /// <summary>The whole head's breadth; the jaw's under the eyes; the chin's length, breadth and how far it stands forward; the cheekbones.</summary>
    public float Width, Jaw, ChinLong, ChinWide, ChinOut, Cheeks;

    /// <summary>The nose: how far it stands out, its breadth, how low its tip is, and its bridge between the eyes.</summary>
    public float NoseOut, NoseWide, NoseLow, Bridge;

    /// <summary>The eyes: their size, how far their outer corners are lifted, and how far apart they stand.</summary>
    public float EyeSize, EyeTall, EyeTilt, EyeApart;

    /// <summary>The brow bone, how high the brows are, and how far the forehead leans back.</summary>
    public float Ridge, BrowHigh, Forehead;

    /// <summary>The mouth's breadth, height on the face and the lips' fulness.</summary>
    public float MouthWide, MouthLow, Lips;

    /// <summary>How flushed the skin is (1 as most are) and how much of a beard's shadow is on the jaw.</summary>
    public float Flush = 1f, Stubble;

    /// <summary>A look's face: its kind's measures and its name's own over them; the player's is the file's own but for its skin.</summary>
    public static FaceShape Of(string name, CharacterStyle s)
    {
        bool woman = s.CurvedFigure() || s.Lashes, young = s.Build is BodyBuild.Teen or BodyBuild.Child, broad = s.Build == BodyBuild.GrownBroad;
        name = name.ToLowerInvariant();
        if (name is "player" or "dawn") return new FaceShape();
        var draws = new SplitMix(SplitMix.Fnv("face/" + name));
        // Each measure a little either way, the middle likelier than the ends
        float D(float most) => (draws.Float() + draws.Float() - 1f) * most;
        var kind = s.Face ?? (FaceKind)(woman ? draws.Pick(0, 0, 1, 3, 4, 5, 5) : broad ? draws.Pick(1, 2, 2, 3) : draws.Pick(0, 1, 2, 3, 3, 4));
        var f = kind switch
        {
            FaceKind.Round => new FaceShape { Width = 0.05f, Jaw = 0.09f, ChinLong = -0.05f, Cheeks = 0.035f, NoseOut = -0.012f, NoseWide = 0.12f, NoseLow = -0.02f, EyeSize = 0.04f, EyeTilt = -0.02f, Lips = 0.1f },
            FaceKind.Square => new FaceShape { Width = 0.02f, Jaw = 0.17f, ChinLong = 0.02f, ChinWide = 0.22f, ChinOut = 0.025f, NoseOut = 0.03f, NoseWide = 0.14f, Bridge = 0.03f, EyeSize = -0.08f, EyeTall = -0.08f, Ridge = 0.03f, BrowHigh = -0.03f, MouthWide = 0.1f },
            FaceKind.Long => new FaceShape { Width = -0.05f, Jaw = 0.02f, ChinLong = 0.09f, ChinOut = 0.01f, Cheeks = -0.01f, NoseOut = 0.03f, NoseLow = 0.05f, Bridge = 0.025f, EyeSize = -0.06f, EyeTall = -0.06f, MouthLow = 0.03f },
            FaceKind.Sharp => new FaceShape { Width = -0.02f, Jaw = -0.05f, ChinLong = 0.05f, ChinWide = -0.12f, ChinOut = 0.015f, Cheeks = 0.04f, NoseOut = 0.025f, NoseWide = -0.1f, Bridge = 0.03f, EyeSize = -0.04f, EyeTall = -0.12f, EyeTilt = 0.05f, BrowHigh = -0.02f },
            FaceKind.Heart => new FaceShape { Width = 0.03f, Jaw = -0.06f, ChinLong = 0.01f, ChinWide = -0.1f, Cheeks = 0.04f, NoseOut = -0.005f, NoseWide = -0.06f, NoseLow = -0.02f, EyeSize = 0.05f, EyeTilt = 0.03f, Lips = 0.12f },
            _ => new FaceShape { Width = 0f, Jaw = 0.02f, Cheeks = 0.015f, EyeSize = 0.01f }
        };
        // A child's and a teenager's face is still soft
        float grown = young ? 0.6f : 1f, man = woman ? 0f : grown;
        return f with
        {
            Width = f.Width * grown + D(0.03f), Jaw = f.Jaw * grown + D(0.05f), ChinLong = f.ChinLong * grown + D(0.035f), ChinWide = f.ChinWide * grown + D(0.08f), ChinOut = f.ChinOut * grown + D(0.015f),
            Cheeks = f.Cheeks * grown + D(0.02f), NoseOut = f.NoseOut * grown + D(0.03f) + 0.02f * man, NoseWide = f.NoseWide * grown + D(0.14f), NoseLow = f.NoseLow * grown + D(0.03f), Bridge = f.Bridge * grown + D(0.02f) + 0.01f * man,
            EyeSize = f.EyeSize * grown + D(0.07f) - 0.05f * man, EyeTall = f.EyeTall * grown + D(0.09f) - 0.05f * man, EyeTilt = f.EyeTilt * grown + D(0.05f), EyeApart = D(0.02f),
            Ridge = f.Ridge * grown + 0.018f * man + D(0.01f), BrowHigh = f.BrowHigh * grown + D(0.03f), Forehead = f.Forehead + D(0.04f) + 0.02f * man,
            MouthWide = f.MouthWide * grown + D(0.12f), MouthLow = f.MouthLow * grown + D(0.02f), Lips = f.Lips + D(0.22f),
            // (a grown face that blushes is one whose own skin is warmer: a patch laid on it had an edge)
            Flush = 1f + D(0.5f) + (s.Blush ? 0.8f : 0f), Stubble = man >= 1f && !s.Beard && draws.Float() < 0.45f ? 0.35f + 0.5f * draws.Float() : 0f
        };
    }

    private static float Smooth(float a, float b, float x)
    {
        float t = Math.Clamp((x - a) / (b - a), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    private static float Bump(float x, float y) => MathF.Exp(-(x * x + y * y));

    /// <summary>Where the eyes, the nose's tip and the mouth are on the file's head, in halves of the frame's head from the eye line, and how large that head is beside the frame's.</summary>
    private const float Eyes = 0.425f, NoseTip = -0.41f, Mouth = -0.65f, Big = 1.25f;

    /// <summary>A place on or over the head, in head's halves from its middle at the eyes, moved to where this face has it.</summary>
    private Vector3 Bend(Vector3 p)
    {
        float side = MathF.Sign(p.X), x = MathF.Abs(p.X), y = p.Y, z = p.Z;
        // Under the chin it lets go: the neck is everyone's
        float head = Smooth(-1.35f, -0.95f, y), front = Smooth(-0.1f, 0.5f, z), face = Smooth(0.35f, 0.8f, z);
        float nx = x, ny = y, nz = z;
        nx *= 1f + Width * head;
        nx *= 1f + Jaw * Smooth(-0.15f, -0.75f, y) * head * Smooth(-0.5f, 0.1f, z);
        nx *= 1f + ChinWide * Smooth(-0.62f, -0.95f, y) * front * head;
        float under = Smooth(-0.45f, -0.95f, y) * front * Smooth(-1.5f, -1.0f, y);
        ny -= ChinLong * under * Big;
        nz += ChinOut * Bump(x / 0.35f, (y + 0.95f) / 0.25f) * front * Big;
        float bone = Bump((x - 0.62f) / 0.24f, (y + 0.24f) / 0.24f) * Smooth(0f, 0.4f, z);
        nx += Cheeks * bone * Big; nz += Cheeks * 0.6f * bone * Big;
        // The nose, its bridge and its wings
        float nose = Bump(x / 0.17f, (y - NoseTip - 0.02f) / 0.17f) * face, bridge = Bump(x / 0.12f, (y + 0.06f) / 0.24f) * face;
        nz += (NoseOut * nose * 1.6f + Bridge * bridge) * Big;
        nx *= 1f + NoseWide * Bump(x / 0.20f, (y - NoseTip) / 0.14f) * face;
        ny -= NoseLow * nose * Big;
        // The eyes with their lids and lashes, and the brow over them
        float ex = x - Eyes, eye = MathF.Exp(-MathF.Pow((ex * ex + y * y) / (0.34f * 0.34f), 2f)) * face;
        nx += ex * EyeSize * eye + EyeApart * eye; ny += y * (EyeSize + EyeTall) * eye + ex * EyeTilt * 2f * eye;
        float brow = Bump((x - 0.45f) / 0.36f, (y - 0.34f) / 0.13f) * face;
        ny += BrowHigh * brow * Big;
        nz += Ridge * Bump(x / 0.6f, (y - 0.26f) / 0.15f) * face * Big;
        nz -= Forehead * Smooth(0.45f, 1.1f, y) * front * Big;
        // The mouth
        float lips = MathF.Exp(-MathF.Pow((x * x / (0.3f * 0.3f) + (y - Mouth) * (y - Mouth) / (0.13f * 0.13f)), 2f)) * face;
        nx *= 1f + MouthWide * lips; ny += (y - Mouth) * Lips * lips - MouthLow * lips * Big;
        return new Vector3(side * nx, ny, nz);
    }

    /// <summary>Whether a piece of a look goes with the head and is bent with it.</summary>
    public static bool Bends(string piece) => piece.Equals("body.head", StringComparison.OrdinalIgnoreCase)
        || piece.StartsWith("face.", StringComparison.OrdinalIgnoreCase) || piece.StartsWith("hair.", StringComparison.OrdinalIgnoreCase) || piece.StartsWith("hat.", StringComparison.OrdinalIgnoreCase);

    /// <summary>A vertex of the head and its normal on this face. Both sides of a crease move alike, so nothing parts.</summary>
    public (Vector3 At, Vector3 Normal) Place(GrownFrame f, Vector3 at, Vector3 normal)
    {
        float R = f.HeadR;
        var u = (at - f.HeadC) / R;
        if (u.Y < -1.6f) return (at, normal);
        const float E = 0.004f;
        var p = Bend(u);
        // A normal goes by the cofactors of how the skin was stretched about it
        var dx = (Bend(u + new Vector3(E, 0, 0)) - p) / E; var dy = (Bend(u + new Vector3(0, E, 0)) - p) / E; var dz = (Bend(u + new Vector3(0, 0, E)) - p) / E;
        var n = Vector3.Cross(dy, dz) * normal.X + Vector3.Cross(dz, dx) * normal.Y + Vector3.Cross(dx, dy) * normal.Z;
        return (f.HeadC + p * R, n.LengthSquared() > 1e-12f ? Vector3.Normalize(n) : normal);
    }

    /// <summary>The skin's colour at a place on the file's own head: flushed where the blood shows, cooler under the jaw, darker where a beard was shaved.</summary>
    public Color Skin(GrownFrame f, Vector3 at, Vector3 normal, Color skin, Color hair)
    {
        var u = (at - f.HeadC) / f.HeadR;
        if (u.Y < -1.3f) return skin;
        float x = MathF.Abs(u.X), y = u.Y, z = u.Z, face = Smooth(0.2f, 0.7f, z);
        float warm = 0.34f * Bump((x - 0.52f) / 0.26f, (y + 0.34f) / 0.2f) * face
            + 0.42f * Bump(x / 0.17f, (y - NoseTip) / 0.13f) * face
            + 0.20f * Bump((x - Eyes) / 0.3f, (y + 0.02f) / 0.26f) * face
            + 0.16f * Bump(x / 0.22f, (y + 0.95f) / 0.14f) * face
            + 0.50f * Smooth(0.80f, 0.92f, x) * Smooth(0.5f, 0.3f, MathF.Abs(y + 0.05f)) * Smooth(0.35f, 0.1f, z);
        float cool = 0.30f * Smooth(-0.75f, -1.05f, y) * Smooth(0.2f, -0.5f, normal.Y) + 0.14f * Bump((x - 0.75f) / 0.25f, (y + 0.55f) / 0.3f) * Smooth(0f, 0.4f, z);
        warm = Math.Clamp(warm * Flush, 0f, 0.6f);
        // Dark skin flushes less, and toward a deeper red
        float light = (skin.R * 0.3f + skin.G * 0.59f + skin.B * 0.11f) / 255f;
        var blood = new Vector3(skin.R * 1.0f, skin.G * (0.70f + 0.06f * (1f - light)), skin.B * (0.66f + 0.08f * (1f - light)));
        var shade = new Vector3(skin.R * 0.84f, skin.G * 0.80f, skin.B * 0.84f);
        var c = Vector3.Lerp(Vector3.Lerp(new Vector3(skin.R, skin.G, skin.B), blood, warm), shade, Math.Clamp(cool, 0f, 0.5f));
        if (Stubble > 0f)
        {
            float edge = x < 0.22f ? -0.50f : x < 0.5f ? -0.50f + (x - 0.22f) * 0.7f : -0.30f + (x - 0.5f) * 0.6f;
            float jaw = Smooth(edge + 0.10f, edge - 0.10f, y) * Smooth(-0.15f, 0.2f, z) * Smooth(-1.25f, -1.0f, y) * (1f - 0.7f * Bump(x / 0.24f, (y - Mouth) / 0.08f));
            // (as the hair is dark: a grey blue over the skin, none of its warmth taken)
            float dark = 1f - (hair.R * 0.3f + hair.G * 0.59f + hair.B * 0.11f) / 255f * 0.6f;
            c *= Vector3.Lerp(Vector3.One, new Vector3(0.80f, 0.79f, 0.85f), Stubble * jaw * dark);
        }
        return new Color((byte)Math.Clamp(c.X, 0, 255), (byte)Math.Clamp(c.Y, 0, 255), (byte)Math.Clamp(c.Z, 0, 255), (byte)255);
    }
}
