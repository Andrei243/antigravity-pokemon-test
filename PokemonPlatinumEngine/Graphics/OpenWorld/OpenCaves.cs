using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
using PokemonPlatinumEngine.OpenWorld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>The kinds of cave of the open maps (style guide, "Open world", "Caves").</summary>
internal enum CaveKind
{
    /// <summary>Brown rock with nothing of its own but stones and a few teeth: a tunnel, a pass.</summary>
    Stone,
    /// <summary>Pale limestone hung with teeth, glow-worms on its roof.</summary>
    Karst,
    /// <summary>Under woods or a wet shore: moss, roots through the roof, pale mushrooms that glow.</summary>
    Damp,
    /// <summary>A salt mine: white and rose walls, crystals of salt.</summary>
    Salt,
    /// <summary>Ice over blue rock, icicles.</summary>
    Ice,
    /// <summary>Rock full of electricity, blue crystals.</summary>
    Crystal,
    /// <summary>Wet dark rock by the sea, sea-green lights.</summary>
    Sea,
    /// <summary>Warm sandstone with amber in it, torches.</summary>
    Ember,
    /// <summary>The ogre's den: dark plum rock, violet mushrooms and crystals.</summary>
    Den
}

/// <summary>
/// How a kind of cave looks: its stone's colour and how far the covers' own give way to it, how wet it shines, how much
/// of the moss of the open cliffs it keeps; the light from its rock all round, from above and from below, its haze and
/// the light about the player; the colour of the motes in its air; and what stands at its walls' feet, hangs from its
/// roof and lies on its floor (a square metre's number of each, in a cluster).
/// </summary>
internal sealed record CaveLook(Vector3 Stone, float Tint, float Gloss, float Moss, Vector3 Sky, Vector3 Ground, Vector3 Fog, Vector3 Lamp, Vector3 Motes,
    CaveThing[] Foot, CaveThing[] Roof, CaveThing[] Floor);

/// <summary>A thing of a cave: its kind, how many a square metre of a cluster holds, and its least and greatest size.</summary>
internal readonly record struct CaveThing(OpenClutterKind Kind, float Density, float Least, float Most);

/// <summary>A light of a cave in a frame: where it hangs, its colour and how far it reaches, in metres.</summary>
internal readonly record struct CaveLight(Vector3 At, Vector3 Colour, float Reach);

/// <summary>
/// Which cave is of which kind, by its area's key, and how each kind looks (style guide, "Open world", "Caves"). The
/// picture's alone: nothing of it is in the rules, the save or the hash. GPU-free.
/// </summary>
internal static class OpenCaves
{
    /// <summary>The caves by the key of the area each lies in; an area named nowhere is <see cref="CaveKind.Stone"/>.</summary>
    public static readonly (string Area, CaveKind Kind)[] Table =
    {
        ("alfornada_cavern", CaveKind.Karst),
        ("kitakami_infernal_pass", CaveKind.Den),
        ("terarium_chargestone_cavern", CaveKind.Crystal),
        ("terarium_torchlit_labyrinth", CaveKind.Ember),
        ("tundra_lakeside_cave", CaveKind.Ice),
        ("tundra_tunnel_to_the_top", CaveKind.Ice),
        ("tundra_roaring_sea_caves", CaveKind.Sea),
        ("armor_brawlers_cave", CaveKind.Ember),
        ("armor_warm_up_tunnel", CaveKind.Damp),
        ("salina_ocnei", CaveKind.Salt),
        ("ocna_adanca", CaveKind.Salt),
        ("pestera_ghetarului", CaveKind.Ice)
    };

    private static readonly CaveThing[] none = Array.Empty<CaveThing>();

    private static readonly Dictionary<CaveKind, CaveLook> looks = new()
    {
        [CaveKind.Stone] = new(new(0.80f, 0.70f, 0.60f), 0.25f, 0.10f, 0.15f, OpenLook.CaveSky, OpenLook.CaveGround, new(0.10f, 0.09f, 0.11f), OpenLook.LampColour, new(0.95f, 0.80f, 0.55f),
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.16f, 0.6f, 1.5f), new(OpenClutterKind.Stalagmites, 0.10f, 0.6f, 1.2f) },
            new CaveThing[] { new(OpenClutterKind.Stalactites, 0.10f, 0.5f, 1.2f), new(OpenClutterKind.Roots, 0.04f, 0.7f, 1.3f) },
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.02f, 0.35f, 0.7f) }),
        [CaveKind.Karst] = new(new(0.92f, 0.82f, 0.68f), 0.55f, 0.35f, 0.10f, new(0.50f, 0.50f, 0.55f), new(0.29f, 0.24f, 0.20f), new(0.09f, 0.10f, 0.14f), new Vector3(1.0f, 0.82f, 0.58f) * 1.1f, new(0.45f, 0.85f, 1.0f),
            new CaveThing[] { new(OpenClutterKind.Stalagmites, 0.34f, 0.7f, 2.0f), new(OpenClutterKind.Rubble, 0.12f, 0.6f, 1.4f), new(OpenClutterKind.GlowCaps, 0.035f, 0.8f, 1.5f) },
            new CaveThing[] { new(OpenClutterKind.Stalactites, 0.34f, 0.7f, 2.2f), new(OpenClutterKind.GlowWorms, 0.10f, 0.8f, 1.4f) },
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.015f, 0.35f, 0.7f) }),
        [CaveKind.Damp] = new(new(0.74f, 0.74f, 0.58f), 0.40f, 0.30f, 0.90f, new(0.47f, 0.55f, 0.49f), new(0.25f, 0.24f, 0.18f), new(0.08f, 0.12f, 0.10f), new Vector3(1.0f, 0.82f, 0.56f) * 1.05f, new(0.55f, 1.0f, 0.65f),
            new CaveThing[] { new(OpenClutterKind.GlowCaps, 0.10f, 0.8f, 1.9f), new(OpenClutterKind.Fern, 0.10f, 0.7f, 1.2f), new(OpenClutterKind.Rubble, 0.12f, 0.6f, 1.3f), new(OpenClutterKind.Stalagmites, 0.08f, 0.6f, 1.3f) },
            new CaveThing[] { new(OpenClutterKind.Roots, 0.26f, 0.8f, 1.8f), new(OpenClutterKind.Stalactites, 0.10f, 0.6f, 1.3f), new(OpenClutterKind.GlowWorms, 0.04f, 0.8f, 1.3f) },
            new CaveThing[] { new(OpenClutterKind.Mushrooms, 0.03f, 0.8f, 1.5f), new(OpenClutterKind.Stones, 0.015f, 0.5f, 1.0f) }),
        [CaveKind.Salt] = new(new(1.30f, 1.17f, 1.12f), 0.88f, 0.50f, 0f, new(0.70f, 0.65f, 0.68f), new(0.42f, 0.34f, 0.33f), new(0.17f, 0.14f, 0.15f), new Vector3(1.0f, 0.84f, 0.66f) * 0.8f, new(1.0f, 0.90f, 0.84f),
            new CaveThing[] { new(OpenClutterKind.SaltLamps, 0.045f, 0.7f, 1.5f), new(OpenClutterKind.SaltCrystals, 0.16f, 0.7f, 2.1f), new(OpenClutterKind.SaltTeeth, 0.10f, 0.7f, 1.5f) },
            new CaveThing[] { new(OpenClutterKind.SaltHangings, 0.20f, 0.6f, 1.6f) },
            new CaveThing[] { new(OpenClutterKind.SaltLamps, 0.0016f, 0.35f, 0.7f), new(OpenClutterKind.SaltCrystals, 0.005f, 0.35f, 0.6f) }),
        [CaveKind.Ice] = new(new(0.80f, 0.98f, 1.16f), 0.80f, 0.85f, 0f, new(0.50f, 0.62f, 0.78f), new(0.22f, 0.29f, 0.42f), new(0.10f, 0.15f, 0.23f), new Vector3(0.88f, 0.90f, 0.92f) * 1.05f, new(0.75f, 0.92f, 1.0f),
            new CaveThing[] { new(OpenClutterKind.IceSpikes, 0.30f, 0.7f, 2.1f), new(OpenClutterKind.SnowStones, 0.14f, 0.7f, 1.5f) },
            new CaveThing[] { new(OpenClutterKind.Icicles, 0.42f, 0.6f, 1.9f) },
            new CaveThing[] { new(OpenClutterKind.SnowStones, 0.012f, 0.4f, 0.8f) }),
        [CaveKind.Crystal] = new(new(0.62f, 0.70f, 0.92f), 0.62f, 0.45f, 0f, new(0.44f, 0.52f, 0.72f), new(0.19f, 0.22f, 0.35f), new(0.07f, 0.10f, 0.18f), new Vector3(0.80f, 0.84f, 0.96f) * 0.95f, new(0.45f, 0.80f, 1.0f),
            new CaveThing[] { new(OpenClutterKind.BlueCrystals, 0.34f, 0.6f, 2.2f), new(OpenClutterKind.Rubble, 0.28f, 0.6f, 1.6f), new(OpenClutterKind.Stalagmites, 0.18f, 0.6f, 1.6f) },
            new CaveThing[] { new(OpenClutterKind.Stalactites, 0.26f, 0.7f, 2.0f), new(OpenClutterKind.GlowWorms, 0.08f, 0.8f, 1.4f) },
            new CaveThing[] { new(OpenClutterKind.BlueCrystals, 0.010f, 0.25f, 0.5f), new(OpenClutterKind.Rubble, 0.035f, 0.35f, 0.8f) }),
        [CaveKind.Sea] = new(new(0.58f, 0.70f, 0.74f), 0.62f, 0.75f, 0.35f, new(0.43f, 0.56f, 0.63f), new(0.18f, 0.26f, 0.30f), new(0.06f, 0.11f, 0.14f), new Vector3(0.95f, 0.86f, 0.70f) * 1.0f, new(0.40f, 1.0f, 0.85f),
            new CaveThing[] { new(OpenClutterKind.GlowCaps, 0.08f, 0.8f, 1.8f), new(OpenClutterKind.Rubble, 0.20f, 0.7f, 1.6f), new(OpenClutterKind.Stalagmites, 0.12f, 0.6f, 1.4f) },
            new CaveThing[] { new(OpenClutterKind.Stalactites, 0.22f, 0.6f, 1.6f), new(OpenClutterKind.GlowWorms, 0.16f, 0.8f, 1.5f) },
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.03f, 0.35f, 0.7f) }),
        [CaveKind.Ember] = new(new(0.96f, 0.74f, 0.54f), 0.55f, 0.15f, 0.05f, new(0.54f, 0.46f, 0.43f), new(0.31f, 0.22f, 0.15f), new(0.13f, 0.09f, 0.07f), OpenLook.LampColour, new(1.0f, 0.72f, 0.36f),
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.30f, 0.6f, 1.7f), new(OpenClutterKind.AmberCrystals, 0.11f, 0.6f, 1.7f), new(OpenClutterKind.Stalagmites, 0.20f, 0.6f, 1.6f) },
            new CaveThing[] { new(OpenClutterKind.Stalactites, 0.16f, 0.5f, 1.4f) },
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.02f, 0.35f, 0.7f) }),
        [CaveKind.Den] = new(new(0.66f, 0.52f, 0.68f), 0.62f, 0.25f, 0.05f, new(0.46f, 0.39f, 0.57f), new(0.23f, 0.16f, 0.25f), new(0.10f, 0.06f, 0.13f), new Vector3(1.0f, 0.74f, 0.56f) * 1.0f, new(0.80f, 0.50f, 1.0f),
            new CaveThing[] { new(OpenClutterKind.VioletCaps, 0.26f, 0.8f, 2.2f), new(OpenClutterKind.VioletCrystals, 0.14f, 0.5f, 1.7f), new(OpenClutterKind.Rubble, 0.28f, 0.6f, 1.6f) },
            new CaveThing[] { new(OpenClutterKind.Stalactites, 0.20f, 0.6f, 1.5f), new(OpenClutterKind.Roots, 0.10f, 0.8f, 1.5f) },
            new CaveThing[] { new(OpenClutterKind.Rubble, 0.02f, 0.35f, 0.7f) })
    };

    public static CaveLook LookOf(CaveKind kind) => looks[kind];

    public static CaveKind KindOf(string? area)
    {
        foreach (var (key, kind) in Table) if (key == area) return kind;
        return CaveKind.Stone;
    }

    /// <summary>The kind of the cave a place under rock lies in, by the map's area there.</summary>
    public static CaveKind At(OpenMap map, Vector3 at) =>
        KindOf(map.AreaAt(new OpenPos((int)MathF.Round(at.X * OpenPos.PerMetre), (int)MathF.Round(at.Y * OpenPos.PerMetre), (int)MathF.Round(at.Z * OpenPos.PerMetre)))?.Key);

    /// <summary>What a strewn thing gives of light: its colour and its reach at size one, or null for one that gives none.</summary>
    public static (Vector3 Colour, float Reach, float Over)? LightOf(OpenClutterKind kind) => kind switch
    {
        OpenClutterKind.BlueCrystals => (new(0.30f, 0.72f, 1.15f), 6.0f, 0.7f),
        OpenClutterKind.AmberCrystals => (new(1.15f, 0.62f, 0.22f), 5.0f, 0.7f),
        OpenClutterKind.VioletCrystals => (new(0.72f, 0.36f, 1.10f), 5.0f, 0.7f),
        OpenClutterKind.SaltLamps => (new(1.25f, 0.62f, 0.34f), 8.0f, 0.6f),
        OpenClutterKind.GlowCaps => (new(0.24f, 0.92f, 0.70f), 4.0f, 0.5f),
        OpenClutterKind.VioletCaps => (new(0.70f, 0.32f, 1.0f), 4.0f, 0.5f),
        OpenClutterKind.GlowWorms => (new(0.22f, 0.52f, 0.85f), 4.0f, -0.6f),
        _ => null
    };

    /// <summary>The same of a thing a place stands: a torch, a charged stone, a Max mushroom.</summary>
    public static (Vector3 Colour, float Reach, float Over)? LightOf(OpenMonumentKind kind) => kind switch
    {
        OpenMonumentKind.Torch => (new(1.10f, 0.58f, 0.24f), 9.5f, 2.3f),
        OpenMonumentKind.ChargedStone => (new(0.36f, 0.84f, 1.35f), 9.0f, 1.6f),
        OpenMonumentKind.MaxMushroom => (new(1.10f, 0.34f, 0.40f), 5.5f, 0.8f),
        _ => null
    };

    /// <summary>How many of a cave's lights a frame is lit by at most, how near the eye they are, and over how many metres one fades in.</summary>
    public const int MostLights = 8;
    public const float LightsWithin = 38f, LightsFade = 9f;

    /// <summary>
    /// A frame's lights out of <paramref name="found"/> (each with its distance from the eye): the nearest that stand
    /// apart from one another, never more than <see cref="MostLights"/>, each faded by its distance so that none leaps in
    /// or out; into <paramref name="chosen"/>, cleared first.
    /// </summary>
    public static void Choose(List<(float Distance, CaveLight Light)> found, List<CaveLight> chosen)
    {
        chosen.Clear();
        found.Sort((a, b) => a.Distance != b.Distance ? a.Distance.CompareTo(b.Distance) : a.Light.At.X.CompareTo(b.Light.At.X));
        // The one left out sets where the last ones have faded to nothing
        float end = LightsWithin;
        int kept = 0;
        for (int i = 0; i < found.Count; i++)
        {
            if (found[i].Distance >= LightsWithin) break;
            bool apart = true;
            for (int j = 0; j < i && apart; j++)
                apart = found[j].Distance < 0f || Vector3.DistanceSquared(found[i].Light.At, found[j].Light.At) > 5.3f;
            if (!apart) { found[i] = (-1f, found[i].Light); continue; }
            if (kept == MostLights) { end = found[i].Distance; break; }
            kept++;
        }
        foreach (var (distance, light) in found)
        {
            if (distance < 0f) continue;
            if (distance >= end || chosen.Count == MostLights) break;
            float share = Math.Clamp((end - distance) / MathF.Min(LightsFade, end * 0.35f), 0f, 1f);
            chosen.Add(light with { Colour = light.Colour * share });
        }
    }

    /// <summary>A torch's flame wavers: its light's share at a moment, by where it stands.</summary>
    public static float Flicker(Vector3 at, double time)
    {
        double t = time % 3600.0, phase = at.X * 1.7 + at.Z * 2.3;
        return (float)(0.90 + 0.06 * Math.Sin(t * 9.1 + phase) + 0.04 * Math.Sin(t * 23.7 + phase * 1.9));
    }
}
