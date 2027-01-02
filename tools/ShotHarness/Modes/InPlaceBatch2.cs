partial class Harness
{
    /// <summary>The second batch's moves the rules only refuse in <c>inplace</c>'s battle, or that end it before anybody has seen them (plan 50 · IP6): shown by hand.</summary>
    static readonly HashSet<string> NeedsMoreInBatch2 = new()
    {
        "Roar", "Whirlwind", "Guillotine", "Sheer Cold", "Baton Pass", "Parting Shot", "Shed Tail", "Psycho Shift", "Helping Hand", "Aromatic Mist", "Wide Guard", "Fling", "Aurora Veil",
        "Copycat", "Mimic", "Roost", "Synthesis", "Life Dew", "Destiny Bond", "Ingrain", "Focus Energy", "Aqua Ring"
    };

    /// <summary>Moves for one's own side whose target the data names otherwise than the user's.</summary>
    static readonly HashSet<string> OnOnesOwn = new() { "Life Dew", "Aromatic Mist", "Helping Hand" };

    /// <summary>Whether a move is shown by hand in <c>inplace</c>, whichever batch says so.</summary>
    static bool ByHand(string move) => NeedsMore.Contains(move) || NeedsMoreInBatch2.Contains(move);
}
