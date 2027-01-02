using System.Collections.Generic;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class MoveStaging
{
    /// <summary>
    /// Plan 50 · IP9: the first half of the moves nobody in the open regions knows when it is met (none of decision 10's
    /// order), by their numbers: Karate Chop (2) to Light of Ruin (617), each looked at on the four grounds.
    /// </summary>
    static partial void Batch5(Dictionary<string, LandStage> into)
    {
        void Row(LandStage stage, string moves) => Put(into, "IP9", stage, moves);

        // ---- run and strike, by limb
        Row(new() { Blow = LandBlow.Ram }, "Return, Struggle");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true }, "Volt Tackle");
        Row(new() { Blow = LandBlow.Butt, Without = [FxShape.Swirl] }, "Skull Bash");
        Row(new() { Blow = LandBlow.Butt, Wreathed = true, Crater = 1.5f }, "V-create");
        Row(new() { Blow = LandBlow.Bite, Own = FxShape.Fang }, "Hyper Fang, Thunder Fang");
        Row(new() { Blow = LandBlow.Bite, Keeps = 0.5f }, "Clamp");
        Row(new() { Blow = LandBlow.Punch }, "Comet Punch, Thunder Punch, Dizzy Punch, Mach Punch, Smelling Salts, Shadow Punch, Force Palm, Drain Punch, Hold Back, Power-Up Punch");
        Row(new() { Blow = LandBlow.Punch, Blows = 4 }, "Needle Arm");
        Row(new() { Blow = LandBlow.Punch, Lifts = 1.6f }, "Sky Uppercut");
        Row(new() { Blow = LandBlow.Claw }, "Karate Chop, Double Slap, Cut, Feint Attack, Sacred Sword");
        Row(new() { Blow = LandBlow.Claw, Blows = 3 }, "Chip Away");
        Row(new() { Blow = LandBlow.Claw, Blows = 4 }, "Wake-Up Slap");
        Row(new() { Blow = LandBlow.Slam }, "Rage");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam }, "Bide, Bone Club, Bone Rush");
        Row(new() { Blow = LandBlow.Slam, Blows = 3 }, "Frustration");
        Row(new() { Blow = LandBlow.Kick }, "Triple Kick");
        Row(new() { Blow = LandBlow.Kick, Spins = 2 }, "Rolling Kick");
        Row(new() { Blow = LandBlow.Hold }, "Constrict, Wring Out");
        Row(new() { Blow = LandBlow.Hold, Without = [FxShape.Crack] }, "Crush Grip");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Rolls = true, Without = [FxShape.Orb, FxShape.Star, FxShape.Swirl] }, "Steamroller");
        Row(new() { Blow = LandBlow.Ram, Ploughs = true, Without = [FxShape.Rock] }, "Rock Climb");

        // ---- over the ground, and through the dark
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Kick }, "Jump Kick, Heart Stamp");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Claw }, "Sky Drop");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Slam }, "Flying Press");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Crater = 1.5f }, "Bolt Strike");
        Row(new() { Way = ActWay.Burrow, Dark = true }, "Shadow Force");

        // ---- reaching over it
        Row(new() { Way = ActWay.Lash, Lash = LashLook.Vine, Bare = true }, "Vine Whip");
        Row(new() { Way = ActWay.Lash, Lash = LashLook.Whip, Blows = 2 }, "Punishment");

        // ---- standing its ground
        Row(new() { Way = ActWay.Shoot }, "Smog, Bubble, Hidden Power, Signal Beam, Doom Desire, Chatter, Scald, Relic Song, Ice Burn, Hyperspace Hole");
        // (a beam as broad as its foe is a white wall to a camera that stands at the foe: seen from the side, as the land is wide enough for)
        Row(new() { Way = ActWay.Shoot, Wide = true }, "Dragon Rage, Psywave, Aeroblast, Hydro Cannon, Psycho Boost, Roar of Time, Psystrike, Techno Blast, Blue Flare, Oblivion Wing, Light of Ruin");
        Row(new() { Way = ActWay.Shoot, Faces = true }, "Sonic Boom, Spacial Rend, Secret Sword");
        Row(new() { Way = ActWay.Shoot, Without = [FxShape.Fist] }, "Vacuum Wave");
        Row(new() { Way = ActWay.Shoot, Trips = true }, "Grass Knot");
        Row(new() { Way = ActWay.Shoot, Crater = 0.9f }, "Sacred Fire");
        Row(new() { Way = ActWay.Shoot, Funnel = true, Rooted = true, Crater = 1f }, "Magma Storm");
        Row(new() { Way = ActWay.Throw }, "Twineedle, Barrage, Octazooka, Secret Power, Luster Purge, Mist Ball, Trump Card, Focus Blast, Mud Bomb, Mirror Shot, Water Shuriken");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Pins }, "Spike Cannon");
        Row(new() { Way = ActWay.Throw, Crater = 1f }, "Flame Burst, Searing Shot");
        Row(new() { Way = ActWay.Throw, Crater = 2f }, "Blast Burn");
        Row(new() { Way = ActWay.Throw, Crater = 1.8f }, "Fusion Flare, Fusion Bolt");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Egg, 1, 0.55f), Crater = 0.8f, Without = [FxShape.Dot] }, "Egg Bomb");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Apple, 1, 0.34f), Without = [FxShape.Dot] }, "Natural Gift");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Steel, 4, 0.26f) { Round = 0.5f }, Without = [FxShape.Orb] }, "Magnet Bomb");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.IceBall, 1, 0.95f) { Bowls = true, Trail = FxShape.Snowflake }, Without = [FxShape.Orb, FxShape.Glow], Wide = true }, "Ice Ball");
        // ---- out of the sky
        Row(new() { Way = ActWay.Throw, Hurls = new(1, 9, 0.8f) { Falls = true, Round = 3f, Trail = FxShape.Flame }, Crater = 2.2f, Without = [FxShape.Rock], Wide = true }, "Draco Meteor");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Arrow, 14, 1.5f) { Falls = true, Stands = true, Round = 2f }, Without = [FxShape.Arrow], Wide = true }, "Thousand Arrows");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Block, 1, 1.25f) { Falls = true, Trail = FxShape.Spark }, Crater = 1.2f, Without = [FxShape.Hex], Wide = true }, "Freeze Shock");

        // ---- over the land from outside, and out of it
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wave }, "Thousand Waves");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind }, "Glaciate, Razor Wind");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Carries = FxShape.Shard }, "Silver Wind");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true, Bare = true }, "Twister, Leaf Tornado");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Carries = FxShape.Shard, Hurls = new(LandSolids.Diamond, 12, 0.42f) { Falls = true, Stands = true, Round = 2.2f } }, "Diamond Storm");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor }, "Magnitude");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Ploughs = true, Heaves = 0.7f }, "Frenzy Plant");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Heaves = 1.4f, Crater = 1.6f }, "Land's Wrath");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Heaves = 0.8f, Wide = true }, "Water Pledge, Fire Pledge, Grass Pledge");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Heaves = 1.3f, Wide = true }, "Steam Eruption");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Wide = true }, "Synchronoise");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Crater = 1.6f }, "Judgment, Seed Flare");

        // ---- on the spot
        Row(new() { Pose = LandPose.Cast }, "Kinesis, Poison Gas, Spider Web, Nightmare, Embargo, Heal Block, Powder, Dark Void");
        Row(new() { Pose = LandPose.Stare }, "Mind Reader, Foresight, Odor Sleuth, Miracle Eye, Grudge");
        Row(new() { Pose = LandPose.Croon }, "Heal Bell, Grass Whistle");
        Row(new() { Pose = LandPose.Hop }, "Assist, Happy Hour, Celebrate");
        Row(new() { Pose = LandPose.Twirl }, "Recycle, Water Sport");
        Row(new() { Pose = LandPose.Scrape }, "Mud Sport");
        Row(new() { Pose = LandPose.Wag }, "Tail Glow");
        Row(new() { Pose = LandPose.Sway }, "Captivate, Hold Hands");
        Row(new() { Pose = LandPose.Flare }, "Flash, Sharpen, Conversion, Conversion 2, Magnetic Flux");
        Row(new() { Pose = LandPose.Curl }, "Meditate, Sleep Talk, Refresh, Camouflage, Spiky Shield");
        Row(new() { Pose = LandPose.Guard }, "Barrier, Mat Block, Crafty Shield");
        Row(new() { Pose = LandPose.Summon }, "Morning Sun, Nature Power, Lucky Chant, Heal Order, Lunar Dance, Geomancy");
        Row(new() { Pose = LandPose.Summon, Hovers = true }, "Magnet Rise");
        Row(new() { Pose = LandPose.Dash }, "Ally Switch");
        // Between the two, or over them both
        Row(new() { Pose = LandPose.Dash, Wide = true }, "Snatch, Me First");
        Row(new() { Pose = LandPose.Stare, Wide = true }, "Heart Swap, Reflect Type, Mirror Move");
        Row(new() { Pose = LandPose.Cast, Wide = true }, "Bestow, Electrify");
        Row(new() { Pose = LandPose.Cast, Wide = true, Floats = 0.9f }, "Telekinesis");
        Row(new() { Pose = LandPose.Summon, Wide = true }, "Ion Deluge, Flower Shield, Fairy Lock");
        Row(new() { Pose = LandPose.Summon, Wide = true, AtFoe = true }, "Trick Room");
        Row(new() { Pose = LandPose.Scrape, Wide = true, Tills = true }, "Rototiller");
    }
}
