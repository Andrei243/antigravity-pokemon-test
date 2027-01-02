namespace PokemonPlatinumEngine.Graphics;

/// <summary>Solids that fly at their foe point first and level, out of the hand (plan 50 · IP10; <see cref="LandStage.Flies"/>).</summary>
/// <param name="Shape">One of <see cref="LandSolids"/>' shapes.</param>
/// <param name="Count">How many; nought for one to each blow.</param>
/// <param name="Size">How long each is, metres.</param>
internal sealed record Volley(int Shape, int Count, float Size)
{
    /// <summary>Stays in its foe a moment, where it is otherwise gone as it strikes.</summary>
    public bool Sticks { get; init; }

    /// <summary>How far to either side they swing out on their way, metres.</summary>
    public float Bows { get; init; }
}

/// <summary>A ball of a type's own matter as large as somebody (plan 50 · IP10; <see cref="LandStage.Ball"/>): a sun, a sea, a hole in the light.</summary>
/// <param name="Size">How far across, metres.</param>
internal sealed record Balled(float Size)
{
    /// <summary>Comes down out of the sky on the foe; otherwise it is gathered over its user's head and thrown.</summary>
    public bool Falls { get; init; }

    /// <summary>Opens over the foe and hangs there, drawing everything in.</summary>
    public bool Hangs { get; init; }
}

/// <summary>What the sixth batch's moves ask of a body and of the land beside the others' (plan 50 · IP10): the last signature moves, the Max, G-Max and Z-Moves.</summary>
internal sealed partial record LandStage
{
    public Volley? Flies { get; init; }
    public Balled? Ball { get; init; }

    /// <summary>What its user brings its blow down with: one of <see cref="LandSolids"/>' weapons, and how long beside its user's height; nought for its own limb.</summary>
    public int Wields { get; init; }
    public float Long { get; init; } = 1f;

    /// <summary>Blades driven up out of the ground in a row from its user to the foe and in a ring about it: one of <see cref="LandSolids"/>' shapes, and how tall they stand there, metres.</summary>
    public int? Ranks { get; init; }
    public float Tall { get; init; } = 1.2f;

    /// <summary>A column of its type's own matter that stands up out of the ground under the foe, metres high (a geyser, a pillar of light).</summary>
    public float Spouts { get; init; }

    /// <summary>How many dragons of light go over the land and wind about the foe.</summary>
    public int Dragons { get; init; }

    /// <summary>What breaks out as the blow lands, a dome of its type's own matter as wide as this, metres: about its user, or about the foe where its user threw it.</summary>
    public float Dome { get; init; }

    /// <summary>The foe is taken off its feet and thrown from side to side in the air before it is let fall, metres each way.</summary>
    public float Batters { get; init; }
}
