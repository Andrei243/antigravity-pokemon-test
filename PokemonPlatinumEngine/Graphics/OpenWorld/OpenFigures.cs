using System;
using System.Collections.Generic;
using System.Numerics;
using PokemonPlatinumEngine.OpenWorld;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Graphics.OpenWorld;

/// <summary>What a figure of an open map is drawn as: a person (a rig of the grown kit) or a Pokémon (its model).</summary>
internal enum OpenFigureKind
{
    Person,
    Pokemon
}

/// <summary>
/// Someone or something standing in an open map that the renderer draws (plan 32 · OW9; style guide, "Open world",
/// "People and Pokémon"), beside the player: one of the map's people, whoever follows the player, and the wild Pokémon
/// in the field (plan 32 · OW7, which adds its own to the same list, <c>GameEngine.GatherOpenFigures</c>). A key the
/// renderer knows it by from frame to frame (its walk's phase is worked out from how far it moved), its look (a look of
/// <c>characters.json</c> in the grown kit, or a Pokémon's look name), where its feet are and the way it faces (radians,
/// nought south), whether the "!" is over it, and for a Pokémon its height in metres. GPU-free.
/// </summary>
internal readonly record struct OpenFigure(OpenFigureKind Kind, string Key, string Look, Vector3 Feet, float Yaw, bool Exclaiming = false, float Height = 0f)
{
    /// <summary>Whether they are speaking (the hand), and whether their mouth moves with a voice's syllables.</summary>
    public bool Saying { get; init; }
    public bool MouthOpen { get; init; }

    /// <summary>Whether they dance on the spot (<see cref="OpenPersonMoves.Dance"/>).</summary>
    public bool Dancing { get; init; }

    /// <summary>The bubble a script has put over their head and how long it has stood there (<c>emote</c>); none for most.</summary>
    public EmoteBubble Bubble { get; init; }
    public float BubbleAge { get; init; }

    /// <summary>The gesture a script has given them and how old it is (<c>act</c>), and the face it has them hold.</summary>
    public Gesture? Gesture { get; init; }
    public float GestureAge { get; init; }
    public Mood Mood { get; init; }

    /// <summary>Someone who only passes by (<see cref="OpenTownsfolk"/>): of the picture alone.</summary>
    public bool Passing { get; init; }

    /// <summary>How a script has set them, sitting on the ground or lying (<c>pose</c>); null for standing as they please.</summary>
    public Overworld.Stance? Posed { get; init; }

    /// <summary>How high the seat is they sit on, in metres; nought for one of their own measure.</summary>
    public float Seat { get; init; }

    /// <summary>What their impostor is known by: their look, and how they sit where they do.</summary>
    public string Impostor => Posed is null or Overworld.Stance.Stand ? Look : $"{Look}/{Posed}";
}

/// <summary>
/// Which of the figures in view are drawn as themselves and which as their impostors (plan 32 · OW9's levels of detail,
/// the plan's "twelve live, the rest impostors"): the <see cref="MostLive"/> nearest the eye within
/// <see cref="LiveReach"/> are live, and of those the ones within <see cref="OutlineReach"/> keep their outline's shell
/// (a Pokémon's middle level is its model without the shell); the rest within <see cref="DrawReach"/> are impostors, eight
/// views baked once a look. Ties of distance go to the figure first in the list, so the choice is the same every frame
/// for the same places. GPU-free.
/// </summary>
internal static class OpenFigures
{
    /// <summary>How quickly a figure's drawn place comes to its own, a second, and the way it is put there at once from, in metres.</summary>
    public const float EaseRate = 18f, EaseReach = 2f;

    /// <summary>
    /// Where a figure is drawn this frame, from where it was drawn last and where the field has it: the field moves
    /// everyone by whole ticks and a frame holds one, two or three of them, so drawn at the ticks' own places a walker
    /// trembled. Someone put down elsewhere is there at once.
    /// </summary>
    public static Vector3 Eased(Vector3 shown, Vector3 at, float dt) =>
        dt <= 0f || Vector3.DistanceSquared(shown, at) > EaseReach * EaseReach ? at
            : Vector3.DistanceSquared(shown, at) < 1e-7f ? at : Vector3.Lerp(shown, at, 1f - MathF.Exp(-EaseRate * dt));

    /// <summary>How many figures are drawn live at most.</summary>
    public const int MostLive = 12;

    /// <summary>How near the eye a figure is drawn live, and with its outline's shell, in metres.</summary>
    public const float LiveReach = 45f, OutlineReach = 26f;

    /// <summary>How far from the eye someone is drawn in fewer triangles (<see cref="CoarseMesh"/>), and how far off their shadow is, metres.</summary>
    public const float CoarseReach = 12f, CoarseShadow = 7f;

    /// <summary>How near the eye a passer-by is drawn live, in metres: they are the picture's alone and many, so they give way to an impostor sooner than anyone one can speak to.</summary>
    public const float PassingLiveReach = 20f;

    /// <summary>How near the eye a figure is drawn at all, in metres: past the fog's near edge, where an impostor is a few pixels.</summary>
    public const float DrawReach = 240f;

    /// <summary>
    /// The figures' indices into <paramref name="live"/> (nearest first) and <paramref name="far"/> (in the list's order),
    /// each cleared first; figures further than <see cref="DrawReach"/> are in neither.
    /// </summary>
    public static void Choose(IReadOnlyList<OpenFigure> figures, Vector3 eye, List<int> live, List<int> far)
    {
        live.Clear();
        far.Clear();
        var near = new List<(float D, int I)>();
        for (int i = 0; i < figures.Count; i++)
        {
            float d = Vector3.Distance(figures[i].Feet, eye);
            if (d > DrawReach || InTheLens(figures[i], eye)) continue;
            if (d <= (figures[i].Passing ? PassingLiveReach : LiveReach)) near.Add((d, i));
            else far.Add(i);
        }
        near.Sort((a, b) => a.D != b.D ? a.D.CompareTo(b.D) : a.I.CompareTo(b.I));
        for (int k = 0; k < near.Count; k++)
        {
            if (k < MostLive) live.Add(near[k].I);
            else far.Add(near[k].I);
        }
        far.Sort();
    }

    /// <summary>How near the camera's axis a person stands to fill the lens, in metres: one who walks through it isn't drawn while they do.</summary>
    public const float Lens = 1.25f;

    /// <summary>Whether somebody stands in the camera itself: their head and arms would be the whole picture.</summary>
    public static bool InTheLens(in OpenFigure f, Vector3 eye) =>
        f.Kind == OpenFigureKind.Person && eye.Y - f.Feet.Y is > 0.2f and < 2.4f && new Vector2(f.Feet.X - eye.X, f.Feet.Z - eye.Z).Length() < Lens;

    /// <summary>
    /// How deep a swimming Pokémon of a height floats, in metres: two fifths of it under the water, and never more than
    /// the player's own feet are, so a goby shows as surely as a sturgeon does.
    /// </summary>
    public static float Draught(float height) => Math.Min(height * 0.4f, 1.1f);

    /// <summary>The height a Pokémon of the field is drawn at, in metres: its own, kept between a hand's breadth and a house's storey so neither vanishes nor fills the view.</summary>
    public static float PokemonHeight(float metres) => Math.Clamp(metres, 0.35f, 3.5f);
}
