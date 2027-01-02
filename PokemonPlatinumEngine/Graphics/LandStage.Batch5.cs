namespace PokemonPlatinumEngine.Graphics;

/// <summary>
/// Something solid of a move's own that crosses the land to its foe (plan 50 · IP9; <see cref="LandStage.Hurls"/>): an egg,
/// a ball of ice that rolls there, arrows out of the sky.
/// </summary>
/// <param name="Shape">One of <see cref="LandSolids"/>' shapes.</param>
/// <param name="Count">How many of them; nought for one to each blow.</param>
/// <param name="Size">How large, metres.</param>
internal sealed record Hurled(int Shape, int Count, float Size)
{
    /// <summary>Comes down out of the air over the foe, rather than out of its user's hand.</summary>
    public bool Falls { get; init; }

    /// <summary>Rolls there along the ground.</summary>
    public bool Bowls { get; init; }

    /// <summary>Stands in the ground where it came down; otherwise it is gone as it lands, burst or broken.</summary>
    public bool Stands { get; init; }

    /// <summary>How far round the foe they come down, metres; the first always on the foe.</summary>
    public float Round { get; init; }

    /// <summary>What it leaves behind it in the air: flames, sparks, frost.</summary>
    public FxShape? Trail { get; init; }
}

/// <summary>What the fifth batch's moves ask of a body and of the land beside the others' (plan 50 · IP9).</summary>
internal sealed partial record LandStage
{
    public Hurled? Hurls { get; init; }

    /// <summary>How high whatever breaks out of the ground under the foe throws it, metres (the pledges, Steam Eruption).</summary>
    public float Heaves { get; init; }

    /// <summary>How wide the land about the foe is torn open by what lands there, metres (Draco Meteor, Blast Burn).</summary>
    public float Crater { get; init; }

    /// <summary>Its foe is tripped: over on its face and up again (Grass Knot).</summary>
    public bool Trips { get; init; }

    /// <summary>A pose that lifts its foe off the ground and holds it there, metres (Telekinesis).</summary>
    public float Floats { get; init; }

    /// <summary>A pose whose user rises off the ground itself (Magnet Rise).</summary>
    public bool Hovers { get; init; }

    /// <summary>A pose that turns up the ground in three furrows between the two (Rototiller).</summary>
    public bool Tills { get; init; }
}
