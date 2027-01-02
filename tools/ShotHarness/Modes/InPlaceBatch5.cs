partial class Harness
{
    // Plan 50 · IP9's own words to the inplace mode's lists, in a file of its own as IP7's are
    readonly int inPlaceBatch5 = AddToInPlace(
        // These the rules refuse there or make another move of: nobody to copy, no item, no ally, no wound, nobody asleep or poisoned, no type in common, a first turn that is over
        needsMore: "Mirror Move, Sleep Talk, Nature Power, Assist, Me First, Snatch, Natural Gift, Recycle, Bestow, Hold Hands, Ally Switch, Mat Block, Crafty Shield, Nightmare, Refresh, Bide, "
            + "Flower Shield, Rototiller, Magnetic Flux, Lunar Dance, Captivate, Synchronoise, Conversion, Conversion 2, Morning Sun, Heal Order, Heal Bell, Ion Deluge, Fairy Lock, Happy Hour, Celebrate, Grudge, Mud Sport, Water Sport, Magnet Rise",
        // And these are not done with it: a rest to take, a foe still held, a second turn, a star on its way
        leaves: "Blast Burn, Hydro Cannon, Frenzy Plant, Roar of Time, Ice Ball, Clamp, Magma Storm, Doom Desire, Rage, Razor Wind, Skull Bash, Shadow Force, Sky Drop, Freeze Shock, Ice Burn, Psycho Boost, "
            + "Draco Meteor, V-create, Relic Song, Dizzy Punch, Signal Beam, Psywave, Chatter, Secret Power, Thousand Waves, Thousand Arrows")
        + Apart();

    /// <summary>Moves of one's own that are seen for what they let go at the foe in the end.</summary>
    static readonly HashSet<string> LetGoAtTheFoe = new() { "Bide" };

    static int Apart()
    {
        OnOnesOwn.UnionWith(new[] { "Hold Hands", "Flower Shield", "Rototiller", "Ion Deluge", "Fairy Lock", "Magnetic Flux", "Mat Block", "Crafty Shield", "Happy Hour", "Heal Bell", "Sleep Talk", "Assist", "Mud Sport", "Water Sport" });
        return OnOnesOwn.Count;
    }
}
