partial class Harness
{
    // Plan 50 · IP8's own words to the inplace mode's lists, in a file of its own so that sessions side by side share no line
    readonly int inPlaceBatch4 = AddToInPlace(
        // These the rules refuse there, have nothing to do or carry no effect in their line
        needsMore: "Shell Trap, Purify, After You, Quash, Instruct, Sketch, Magic Coat, Follow Me, Rage Powder, Slack Off, Shore Up, Power Swap, Thief, Pilfer Strike, Verdant Renewal, Moonlit Grace, Flip Turn, First Impression",
        // And these are not done with it
        leaves: "Rock Wrecker, Solar Blade, Transform, Anchor Shot, Root Snare, First Impression, Raging Fury, Burn Up, Sunforge Blast, Soul Siphon, Caustic Drain, Sap Lance, Dew Kiss, Population Bomb");

    /// <summary>Moves for one's own side whose target the data names otherwise than the user's, of the fourth batch.</summary>
    readonly int inPlaceOwn4 = AddOwn("Rally Cry, Magic Coat");

    static int AddOwn(string moves)
    {
        OnOnesOwn.UnionWith(moves.Split(", "));
        return OnOnesOwn.Count;
    }
}
