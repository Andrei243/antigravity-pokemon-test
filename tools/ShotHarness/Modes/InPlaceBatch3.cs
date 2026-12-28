partial class Harness
{
    // Plan 50 · IP7's own words to the inplace mode's lists, in a file of its own so that sessions side by side share no
    // line. (An instance's field, since the lists are statics, which are all there by then.)
    readonly int inPlaceBatch3 = AddToInPlace(
        // These the rules refuse there: a first turn that is over, a foe that has done nothing, no item, no wound, no Morpeko
        needsMore: "Fake Out, Encore, Disable, Trick, Switcheroo, Stuff Cheeks, Attract, Venom Drench, Teleport, Topsy-Turvy, Milk Drink, Soft-Boiled, Moonlight, Aura Wheel, Metronome, Present, "
            + "Circle Throw, Dragon Tail, Quick Guard, Clangorous Soul, Imprison, Aromatherapy, Defog, Trick-or-Treat, Beat Up, Guard Swap, Power Split, Skill Swap, Haze, Minimize",
        // And these are not done with it
        leaves: "Wrap, Bind, Infestation, Whirlpool, Jaw Lock, Self-Destruct, Leech Life, Clear Smog, Eruption, Fake Out, Circle Throw, Dragon Tail, Beat Up, Present");

    static int AddToInPlace(string needsMore, string leaves)
    {
        NeedsMore.UnionWith(needsMore.Split(", "));
        LeavesSomething.UnionWith(leaves.Split(", "));
        return NeedsMore.Count;
    }

    /// <summary><c>INPLACE_FOE</c> and <c>INPLACE_MINE</c>: whoever they name fights on every ground (an Electric move does nothing to a Mudbray).</summary>
    static List<(string Name, LandSite Site, string Mine, string Foe)> InPlaceWho(List<(string Name, LandSite Site, string Mine, string Foe)> sites) =>
        sites.Select(s => (s.Name, s.Site, Environment.GetEnvironmentVariable("INPLACE_MINE") ?? s.Mine, Environment.GetEnvironmentVariable("INPLACE_FOE") ?? s.Foe)).ToList();
}
