partial class Harness
{
    // Plan 50 · IP10's own words to the inplace mode's lists, in a file of its own as the other batches' are
    readonly int inPlaceBatch6 = AddToInPlace(
        // These the rules refuse there or have nothing to do with: nobody at its side, no item, no terrain, a full team, no turn before
        needsMore: "Hyperspace Fury, Thunderclap, Comeuppance, Upper Hand, Steel Roller, Poltergeist, Coaching, Gear Up, Jungle Healing, Lunar Blessing, Revival Blessing, Dragon Cheer, Floral Healing, Teatime, Spotlight, Speed Swap, Court Change, "
            + "Doodle, Tidy Up, Corrosive Gas, Octolock, Decorate, Take Heart, Chilly Reception, Codru's Ambush, Victory Dance, Pollen Puff, Last Respects, Aqua Step, Max Guard, Extreme Evoboost, No Retreat, Obstruct, Baneful Bunker, Burning Bulwark, Silk Trap",
        leaves: "Prismatic Laser, Meteor Assault, Eternabeam, Mind Blown, Steel Beam, Chloroblast, Misty Explosion, Electro Shot, Meteor Beam, Thunder Cage, Snap Trap, Spirit Shackle, Blood Moon, Gigaton Hammer, Glaive Rush, "
            + "Tera Blast, Salt Cure, Syrup Bomb, Malignant Chain, Sun Seizure, Hailstorm Rider, Steel Roller, Psychic Noise, Stone Axe, Ceaseless Edge, Armor Cannon")
        + AddOwn("Gear Up, Coaching, Jungle Healing, Lunar Blessing, Dragon Cheer, Chilly Reception, Revival Blessing");

    /// <summary>A Max Move, a G-Max Move or a Z-Move, whose field each leaves behind it: the next has a battle of its own.</summary>
    static bool OfAnotherKind(string move) => MoveDatabase.Get(move)!.Kind != MoveKind.Standard;
}
