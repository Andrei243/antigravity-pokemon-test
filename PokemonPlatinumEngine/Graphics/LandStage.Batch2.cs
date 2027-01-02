namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the second batch's moves ask of a body and of the land beside the first's (plan 50 · IP6).</summary>
internal sealed partial record LandStage
{
    /// <summary>How often its user turns about its own length on the way to its foe, like a drill (Drill Peck, Drill Run).</summary>
    public int Drills { get; init; }

    /// <summary>How often its user turns about itself, upright, on the way to its foe, like a top (Rapid Spin, Gyro Ball).</summary>
    public int Spins { get; init; }

    /// <summary>Whoever is struck is thrown over: up, head over heels, and down again (Vital Throw, Submission).</summary>
    public bool Tosses { get; init; }

    /// <summary>A burrow through its user's own shadow, which runs over the ground: nothing is dug (Shadow Sneak).</summary>
    public bool Dark { get; init; }

    /// <summary>A pose that sends a wind over the land to its foe, or has one come up behind its user (Whirlwind, Tailwind).</summary>
    public bool Gale { get; init; }

    /// <summary>What a wind carries, where it is not its type's own (Petal Dance's petals).</summary>
    public FxShape? Carries { get; init; }

    /// <summary>A <see cref="Funnel"/> that comes up where its foe stands and goes nowhere (Fire Spin, Sand Tomb).</summary>
    public bool Rooted { get; init; }

    /// <summary>How deep whoever is caught goes into the ground, of its own height, before it is out again (Sand Tomb).</summary>
    public float Sinks { get; init; }

    /// <summary>How wide the land about its user is torn open by what breaks out of it, metres (Explosion, Lava Plume); nought for not at all.</summary>
    public float Blast { get; init; }

    /// <summary>A tremor that ploughs a ridge of the ground up before it, all the way to its foe (Bulldoze).</summary>
    public bool Ploughs { get; init; }

    /// <summary>Shapes of its recipe that stand for the very body that goes there, or were hung on it for the stage's camera, left out.</summary>
    public FxShape[]? Without { get; init; }

    /// <summary>A burst round its user, or what a pose lays over the whole field (a terrain), is filmed over the whole line, as what comes over the land is: it takes in both.</summary>
    public bool Whole { get; init; }

    /// <summary>Seen from the side with the whole line, by either batch's word for it (<see cref="Whole"/>, IP7's <see cref="Wide"/>).</summary>
    public bool Across => Whole || Wide;
}

internal static partial class MoveFx
{
    /// <summary>The colour of what a wind of its own carries (<see cref="LandStage.Carries"/>).</summary>
    internal static Raylib_cs.Color CarriedColour(FxShape what, Raylib_cs.Color otherwise) => what == FxShape.Petal ? new Raylib_cs.Color(255, 160, 190, 255) : what == FxShape.Shard ? new Raylib_cs.Color(222, 236, 250, 255) : otherwise;
}
