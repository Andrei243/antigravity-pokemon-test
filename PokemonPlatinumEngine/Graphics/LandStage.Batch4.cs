namespace PokemonPlatinumEngine.Graphics;

/// <summary>What the fourth batch's moves ask of a body and of the land beside the first three's (plan 50 · IP8).</summary>
internal sealed partial record LandStage
{
    /// <summary>One long spear of its type's own matter goes from its user to the foe and stands in it a moment (<see cref="LandLances"/>).</summary>
    public bool Lance { get; init; }

    /// <summary>An anchor on its chain, thrown as a lance is and fast in the foe as the blow lands (Anchor Shot).</summary>
    public bool Anchor { get; init; }

    /// <summary>What the blow has taken out of the foe goes back over the land to its user.</summary>
    public bool Drains { get; init; }

    /// <summary>What its type is of comes down on the foe out of the air in a sheet (Ion Cascade, Starlight Chorus).</summary>
    public bool Pours { get; init; }

    /// <summary>Roots come up out of the ground about the foe and close over it.</summary>
    public bool Roots { get; init; }

    /// <summary>A low cloud of its type's own rolls over the ground from its user to the foe and lies about it.</summary>
    public bool Veils { get; init; }

    /// <summary>A <see cref="Blast"/> that breaks out under the foe instead of about its user, molten (Magma Vein).</summary>
    public bool Vents { get; init; }

    /// <summary>A tremor that opens the ground in one line from the one to the other (Fault Line).</summary>
    public bool Rifts { get; init; }

    /// <summary>How wide the ground cracks under the foe as the blow lands, metres; nought for not at all.</summary>
    public float Cracks { get; init; }

    /// <summary>How much higher than any other a leap goes, metres (Zenith Plunge).</summary>
    public float Soars { get; init; }

    /// <summary>How many stones fall, where it is not the many their kind has (one for Boulder Crush).</summary>
    public int Rains { get; init; }

    /// <summary>Its one stone, as large as its foe, breaks on it: whole it would stand in everybody's way.</summary>
    public bool Breaks { get; init; }

    /// <summary>Its stones come down burning (Skyfall Stone).</summary>
    public bool Burning { get; init; }

    /// <summary>What a pose leaves on the ground about whoever it is cast on.</summary>
    public LandMarkKind? Lays { get; init; }
}
