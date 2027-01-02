using System.Collections.Generic;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class MoveStaging
{
    /// <summary>
    /// Plan 50 · IP10: the last of the game's moves, Origin Pulse (618) to Banner Howl (3107), and then every Z-Move, Max
    /// Move and G-Max Move, each looked at on the four grounds. Whoever uses a Max Move is a giant and stays where it
    /// stands: there the land carries the blow. A Z-Move's user goes to its foe as any other does.
    /// </summary>
    static partial void Batch6(Dictionary<string, LandStage> into)
    {
        void Row(LandStage stage, string moves) => Put(into, "IP10", stage, moves);

        // ---- run and strike, by limb
        Row(new() { Blow = LandBlow.Ram }, "Accelerock, Grassy Glide, Psyshield Bash");
        Row(new() { Blow = LandBlow.Ram, Without = [FxShape.Streak] }, "Trailblaze");
        Row(new() { Blow = LandBlow.Ram, Without = [FxShape.Palm], Blows = 3 }, "Veevee Volley");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true }, "Zippy Zap, Sizzly Slide");
        Row(new() { Blow = LandBlow.Ram, Cracks = 1.4f }, "Behemoth Bash");
        Row(new() { Blow = LandBlow.Ram, Spins = 6, Ploughs = true }, "Spin Out");
        Row(new() { Blow = LandBlow.Ram, Spins = 4 }, "Mortal Spin");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Rolls = true, Cracks = 1.1f, Without = [FxShape.Orb] }, "Steel Roller");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Ploughs = true, Cracks = 1.3f, Without = [FxShape.Horn] }, "Headlong Rush");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Horn, Wreathed = true, Crater = 1.2f, Bare = true }, "Meteor Assault");
        Row(new() { Blow = LandBlow.Horn }, "Smart Strike, Bolt Beak");
        Row(new() { Blow = LandBlow.Horn, Ploughs = true }, "Raging Bull");
        Row(new() { Blow = LandBlow.Bite, Own = FxShape.Fang }, "Fishious Rend");
        Row(new() { Blow = LandBlow.Bite, Own = FxShape.Fang, Keeps = 0.5f }, "Snap Trap");
        Row(new() { Blow = LandBlow.Punch }, "Double Iron Bash, Rage Fist, Spirit Break");
        Row(new() { Blow = LandBlow.Punch, Wreathed = true }, "Jet Punch");
        Row(new() { Blow = LandBlow.Punch, Wreathed = true, Crater = 1.2f }, "Plasma Fists");
        Row(new() { Blow = LandBlow.Kick }, "Trop Kick");
        Row(new() { Blow = LandBlow.Kick, Wreathed = true }, "Aqua Step");
        Row(new() { Blow = LandBlow.Kick, Lifts = 1.2f }, "Thunderous Kick");
        Row(new() { Blow = LandBlow.Kick, Spins = 3 }, "Triple Axel");
        Row(new() { Blow = LandBlow.Claw }, "Multi-Attack, False Surrender, Dire Claw, Kowtow Cleave, Psyblade, Bitter Blade, Ceaseless Edge, Upper Hand");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Claw }, "Comeuppance");
        Row(new() { Blow = LandBlow.Claw, Blows = 3 }, "Lash Out");
        Row(new() { Blow = LandBlow.Claw, Cracks = 1f, Bare = true }, "Stone Axe");
        Row(new() { Blow = LandBlow.Slam, Blows = 3 }, "Temper Flare");
        Row(new() { Blow = LandBlow.Slam, Spins = 3 }, "Darkest Lariat");
        Row(new() { Blow = LandBlow.Slam, Cracks = 1f, Without = [FxShape.Rock] }, "Dragon Hammer");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam }, "Order Up");
        Row(new() { Blow = LandBlow.Hold }, "Hard Press");
        // ---- with what it holds
        Row(new() { Blow = LandBlow.Slam, Wields = LandSolids.Sword, Long = 1.7f, Cracks = 1.5f, Without = [FxShape.Sword] }, "Behemoth Blade");
        Row(new() { Blow = LandBlow.Slam, Wields = LandSolids.Sword, Long = 1.3f, Cracks = 0.9f, Without = [FxShape.Sword] }, "Mighty Cleave");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam, Wields = LandSolids.Hammer, Long = 1.7f, Crater = 1.5f, Without = [FxShape.Hex, FxShape.Star, FxShape.Ring] }, "Gigaton Hammer");
        Row(new() { Blow = LandBlow.Slam, Wields = LandSolids.Hammer, Long = 1.1f, Cracks = 0.9f }, "Smith's Hammer");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam, Wields = LandSolids.Cudgel, Long = 1.15f, Bare = true }, "Ivy Cudgel");

        // ---- over the ground, and through the dark
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Claw }, "Pounce");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Ram, Cracks = 1.3f }, "Body Press");
        Row(new() { Way = ActWay.Leap, Wreathed = true }, "Floaty Fall");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Cracks = 1.3f, Without = [FxShape.Sword] }, "Glaive Rush");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Crater = 1.1f }, "Supercell Slam");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Crater = 1.2f, Soars = 1.2f }, "Hailstorm Rider");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Crater = 2f, Soars = 1.6f }, "Sunsteel Strike");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Crater = 1.6f, Soars = 2.4f }, "Dragon Ascent");
        Row(new() { Way = ActWay.Burrow, Dark = true, Without = [FxShape.Palm] }, "Spectral Thief");
        Row(new() { Way = ActWay.Burrow, Dark = true }, "Codru's Ambush");

        // ---- standing its ground
        Row(new() { Way = ActWay.Shoot }, "Snipe Shot, Buzzy Buzz, Glitzy Glow, Baddy Bad, Freezy Frost, Strange Steam, Freezing Glare, Scorching Sands, Hydro Steam, Chilling Water, Alluring Voice, Psychic Noise, "
            + "Torch Song, Fickle Beam, Bitter Malice, Eerie Spell, Shell Side Arm, Burning Jealousy, Malignant Chain, Mystical Power, Armor Cannon, Nature's Madness");
        Row(new() { Way = ActWay.Shoot, Wide = true }, "Fleur Cannon, Prismatic Laser, Moongeist Beam, Dynamax Cannon, Steel Beam, Chloroblast, Blood Moon, Electro Shot, Meteor Beam, Tera Blast");
        Row(new() { Way = ActWay.Shoot, Wide = true, Crater = 1.7f }, "Core Enforcer, Eternabeam");
        Row(new() { Way = ActWay.Shoot, Faces = true }, "Hyperspace Fury, Beak Blast, Esper Wing");
        Row(new() { Way = ActWay.Shoot, Drains = true }, "Matcha Gotcha");
        Row(new() { Way = ActWay.Shoot, Roots = true }, "Drum Beating");
        Row(new() { Way = ActWay.Shoot, Rooted = true }, "Thunder Cage");
        Row(new() { Way = ActWay.Shoot, Pours = true }, "Thunderclap, Pika Papow");
        Row(new() { Way = ActWay.Shoot, Heaves = 0.9f, Crater = 1f }, "Lumina Crash");
        Row(new() { Way = ActWay.Shoot, Sinks = 0.3f }, "Ruination");

        // ---- out of its hand
        Row(new() { Way = ActWay.Throw }, "Pollen Puff, Shadow Bone, Bouncy Bubble, Syrup Bomb");
        Row(new() { Way = ActWay.Throw, Wide = true }, "Astral Barrage, Infernal Parade");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Things = 4, Size = 0.6f }, "Poltergeist");
        Row(new() { Way = ActWay.Throw, Veils = true, Wide = true }, "Last Respects");
        Row(new() { Way = ActWay.Throw, Ball = new(1.3f), Dome = 1.1f, Bare = true, Wide = true }, "Ki Burst");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Seeds, Roots = true }, "Sappy Seed");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.Arrow, 1, 1.5f) { Sticks = true }, Without = [FxShape.Arrow, FxShape.Beam] }, "Spirit Shackle");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.Arrow, 3, 1.2f) { Sticks = true, Bows = 0.5f }, Without = [FxShape.Arrow] }, "Triple Arrows");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.Spine, 9, 0.5f) { Sticks = true }, Without = [FxShape.Streak] }, "Barb Barrage");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.Dart, 0, 1.5f) { Bows = 1.6f }, Without = [FxShape.Arrow], Wide = true }, "Dragon Darts");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.SteelBlade, 0, 1f) { Bows = 0.7f } }, "Tachyon Cutter");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.Scale, 0, 0.5f) { Bows = 0.4f }, Without = [FxShape.Hex] }, "Scale Shot");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Apple, 1, 0.5f), Without = [FxShape.Orb] }, "Apple Acid");
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Meteor, 1, 0.6f) { Trail = FxShape.Flame }, Crater = 0.9f, Without = [FxShape.Rock] }, "Pyro Ball");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Nothing, Hurls = new(LandSolids.Block, 4, 0.85f) { Round = 1f, Trail = FxShape.Snowflake }, Without = [FxShape.Shard], Wide = true }, "Mountain Gale");
        Row(new() { Way = ActWay.Throw, Flies = new(LandSolids.Star, 1, 0.5f), Dome = 0.9f }, "Flower Trick");

        // ---- out of the sky
        Row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Coin, 16, 0.5f) { Falls = true, Stands = true, Round = 1.9f }, Without = [FxShape.Orb], Wide = true }, "Make It Rain");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Nothing, Hurls = new(LandSolids.Block, 9, 0.34f) { Falls = true, Stands = true, Round = 0.9f }, Without = [FxShape.Hex, FxShape.Rock] }, "Salt Cure");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Nothing, Bare = true, Hurls = new(LandSolids.Frost, 6, 0.5f) { Falls = true, Stands = true, Round = 1.6f, Trail = FxShape.Snowflake }, Crater = 1.3f, Wide = true }, "Glacial Lance");
        Row(new() { Way = ActWay.Throw, Ball = new(2.2f) { Falls = true }, Crater = 1.8f, Dome = 1.5f, Bare = true, Wide = true }, "Sun Seizure");
        // ---- and out of the ground
        Row(new() { Way = ActWay.Throw, Ranks = LandWonders.RockBlade, Tall = 1.5f, Heaves = 1f, Crater = 1.5f, Without = [FxShape.Shard, FxShape.Rock], Wide = true }, "Precipice Blades");
        Row(new() { Way = ActWay.Throw, Call = CalledUp.Burst, Crater = 1.8f, Dome = 1.6f, Wide = true }, "Origin Pulse");

        // ---- over the land, and all round its user
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Wide = true }, "Sparkling Aria, Clanging Scales, Expanding Force");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Dome = 1.5f, Wide = true }, "Moon Howl, Banner Howl");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Blast = 1.8f, Wide = true }, "Mind Blown");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Dome = 2.4f, Wide = true }, "Misty Explosion");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Dragons = 2, Bare = true, Wide = true }, "Dragon Energy");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Spouts = 6f, Heaves = 1f, Wide = true }, "Photon Geyser");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Spouts = 2.6f, Heaves = 0.6f, Wide = true }, "Rising Voltage");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Funnel = true }, "Sparkly Swirl");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wave }, "Splishy Splash");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Heaves = 0.6f }, "Fiery Wrath");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true }, "Springtide Storm");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true, Carries = FxShape.Snowflake }, "Bleakwind Storm");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true, Pours = true }, "Wildbolt Storm");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true, Rooted = true }, "Sandsear Storm");

        // ---- on the spot
        Row(new() { Pose = LandPose.Guard }, "Baneful Bunker, Burning Bulwark, Silk Trap, Obstruct");
        Row(new() { Pose = LandPose.Curl }, "Shelter");
        Row(new() { Pose = LandPose.Plant }, "No Retreat");
        Row(new() { Pose = LandPose.Flare }, "Gear Up, Power Shift, Take Heart");
        Row(new() { Pose = LandPose.Cast }, "Floral Healing, Spotlight, Tar Shot, Octolock, Decorate, Spicy Extract, Doodle");
        Row(new() { Pose = LandPose.Cast, Veils = true, Without = [FxShape.Smoke] }, "Corrosive Gas");
        Row(new() { Pose = LandPose.Hop }, "Coaching");
        Row(new() { Pose = LandPose.Hop, Whole = true }, "Teatime");
        Row(new() { Pose = LandPose.Cry }, "Dragon Cheer");
        Row(new() { Pose = LandPose.Cry, Wide = true }, "Chilly Reception");
        Row(new() { Pose = LandPose.Dash }, "Tidy Up");
        Row(new() { Pose = LandPose.Summon }, "Jungle Healing, Lunar Blessing, Revival Blessing");
        Row(new() { Pose = LandPose.Summon, Wide = true }, "Court Change");
        Row(new() { Pose = LandPose.Stare, Wide = true }, "Speed Swap");
        Row(new(), "Victory Dance");

        ZMoves(Row);
        MaxMoves(Row);
    }

    /// <summary>The Z-Moves: the eighteen of the types and our own, whose category is that of whatever they were made of, and those of single species.</summary>
    private static void ZMoves(System.Action<LandStage, string> row)
    {
        // ---- its user goes there itself
        row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Wreathed = true, Lifts = 2f, Crater = 1.5f }, "Breakneck Blitz");
        row(new() { Way = ActWay.Leap, Blow = LandBlow.Ram, Wreathed = true, Soars = 3f, Crater = 1.7f }, "Supersonic Skystrike");
        row(new() { Way = ActWay.Burrow, Crater = 2f, Rifts = true }, "Tectonic Rage");
        row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Drills = 6, Keeps = 0.45f, Cracks = 1.5f }, "Corkscrew Crash");
        row(new() { Way = ActWay.Strike, Blow = LandBlow.Butt, Wreathed = true, Lifts = 3f, Dome = 1.5f }, "Twinkle Tackle");
        // ---- or stands and has it come
        row(new() { Way = ActWay.Throw, Batters = 0.7f }, "All-Out Pummeling");
        row(new() { Way = ActWay.Throw, Spouts = 2.2f, Sinks = 0.35f, Wide = true }, "Acid Downpour");
        row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Rains = 1, Breaks = true, Size = 4.6f, Crater = 2.4f, Wide = true }, "Continental Crush");
        row(new() { Way = ActWay.Lash, Lash = LashLook.Thread, Size = 2f, Batters = 1.6f }, "Savage Spin-Out");
        row(new() { Way = ActWay.Throw, Veils = true, Batters = 0.9f, Wide = true }, "Never-Ending Nightmare");
        row(new() { Way = ActWay.Throw, Ball = new(2.6f), Crater = 2f, Dome = 1.8f, Wide = true }, "Inferno Overdrive");
        row(new() { Way = ActWay.Call, Call = CalledUp.Wave, Funnel = true }, "Hydro Vortex");
        row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Spouts = 4f, Heaves = 1.2f, Wide = true }, "Bloom Doom");
        row(new() { Way = ActWay.Throw, Lance = true, Crater = 1.8f, Wide = true }, "Gigavolt Havoc");
        row(new() { Way = ActWay.Throw, Batters = 0.9f }, "Shattered Psyche");
        row(new() { Way = ActWay.Shoot, Ranks = LandWonders.IceBlade, Tall = 1.5f, Wide = true }, "Subzero Slammer");
        row(new() { Way = ActWay.Throw, Dragons = 1, Crater = 1.6f, Wide = true }, "Devastating Drake");
        row(new() { Way = ActWay.Throw, Ball = new(2.4f) { Hangs = true }, Heaves = 1.4f, Wide = true }, "Black Hole Eclipse");
        row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Dome = 2f, Crater = 1.4f, Wide = true }, "Resounding Finale");

        // ---- of single species
        row(new() { Way = ActWay.Leap, Blow = LandBlow.Ram, Wreathed = true, Soars = 3f, Crater = 2f }, "Catastropika");
        row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Arrow, 15, 1.4f) { Falls = true, Stands = true, Round = 1.9f, Trail = FxShape.Wisp }, Crater = 1.4f, Wide = true }, "Sinister Arrow Raid");
        row(new() { Way = ActWay.Leap, Blow = LandBlow.Slam, Soars = 2.5f, Crater = 2f }, "Malicious Moonsault");
        row(new() { Way = ActWay.Throw, Ball = new(2.8f) { Falls = true }, Spouts = 2.5f, Wide = true }, "Oceanic Operetta");
        row(new() { Way = ActWay.Throw, Ball = new(2.6f) { Falls = true }, Crater = 2.4f, Dome = 1.6f, Wide = true }, "Guardian of Alola");
        row(new() { Way = ActWay.Strike, Blow = LandBlow.Punch, Blows = 6, Crater = 1.4f }, "Soul-Stealing 7-Star Strike");
        row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Wreathed = true, Crater = 1.5f, Bare = true, Pours = true }, "Stoked Sparksurfer");
        row(new() { Way = ActWay.Leap, Blow = LandBlow.Ram, Soars = 3.5f, Crater = 2.6f }, "Pulverizing Pancake");
        row(new() { Way = ActWay.Throw, Ball = new(2.6f) { Falls = true }, Crater = 2.2f, Dome = 2f, Wide = true }, "Genesis Supernova");
        row(new() { Way = ActWay.Shoot, Pours = true, Crater = 1.8f, Wide = true }, "10,000,000 Volt Thunderbolt");
        row(new() { Way = ActWay.Throw, Ball = new(3f), Spouts = 6f, Crater = 2.2f, Wide = true }, "Light That Burns the Sky");
        row(new() { Way = ActWay.Leap, Blow = LandBlow.Ram, Wreathed = true, Soars = 3f, Crater = 2.6f, Dome = 1.5f }, "Searing Sunraze Smash");
        row(new() { Way = ActWay.Throw, Ball = new(2.6f), Crater = 2f, Dome = 1.8f, Wide = true }, "Menacing Moonraze Maelstrom");
        row(new() { Way = ActWay.Strike, Blow = LandBlow.Hold, Tosses = true, Crater = 1f }, "Let's Snuggle Forever");
        row(new() { Way = ActWay.Throw, Ranks = LandWonders.RockBlade, Tall = 1.6f, Hurls = new(1, 8, 0.7f) { Falls = true, Round = 1.8f }, Crater = 1.8f, Wide = true }, "Splintered Stormshards");
        row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Dragons = 2, Crater = 1.8f, Wide = true }, "Clangorous Soulblaze");
        row(new() { Pose = LandPose.Flare }, "Extreme Evoboost");
    }

    /// <summary>The Max Moves and the G-Max Moves: a giant stays where it stands, and the land at its foe's feet answers.</summary>
    private static void MaxMoves(System.Action<LandStage, string> row)
    {
        row(new() { Way = ActWay.Throw, Rifts = true, Crater = 2f, Dome = 1.8f, Wide = true }, "Max Strike");
        row(new() { Way = ActWay.Throw, Crater = 2.4f, Dome = 1.8f, Wide = true }, "Max Knuckle, G-Max Chi Strike, G-Max One Blow");
        row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true, Heaves = 1.2f }, "Max Airstream, G-Max Wind Rage");
        row(new() { Way = ActWay.Throw, Spouts = 3f, Heaves = 0.8f, Wide = true }, "Max Ooze");
        row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Rifts = true, Heaves = 1.4f, Crater = 2.2f }, "Max Quake");
        row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Rains = 1, Breaks = true, Size = 5f, Crater = 2.4f, Wide = true }, "Max Rockfall");
        row(new() { Way = ActWay.Throw, Dome = 2.2f, Crater = 1.2f, Wide = true }, "Max Flutterby, G-Max Befuddle");
        row(new() { Way = ActWay.Throw, Veils = true, Sinks = 0.4f, Wide = true }, "Max Phantasm, G-Max Terror");
        row(new() { Way = ActWay.Throw, Ranks = LandSolids.SteelBlade, Tall = 1.9f, Heaves = 0.8f, Wide = true }, "Max Steelspike, G-Max Steelsurge");
        row(new() { Way = ActWay.Throw, Ball = new(3f) { Falls = true }, Crater = 2.4f, Dome = 2f, Wide = true }, "Max Flare, G-Max Fireball");
        row(new() { Way = ActWay.Throw, Spouts = 5f, Heaves = 1.5f, Wide = true }, "Max Geyser, G-Max Foam Burst");
        row(new() { Way = ActWay.Throw, Roots = true, Heaves = 0.9f, Crater = 1.8f, Dome = 1.8f, Wide = true }, "Max Overgrowth, G-Max Sweetness");
        row(new() { Way = ActWay.Throw, Pours = true, Crater = 2f, Wide = true }, "Max Lightning, G-Max Volt Crash, G-Max Stun Shock");
        row(new() { Way = ActWay.Throw, Batters = 1.2f, Crater = 1.4f, Dome = 1.6f, Wide = true }, "Max Mindstorm");
        row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Block, 11, 0.8f) { Falls = true, Round = 2.2f, Trail = FxShape.Snowflake }, Crater = 1.8f, Wide = true }, "Max Hailstorm");
        row(new() { Way = ActWay.Throw, Dragons = 2, Crater = 1.8f, Wide = true }, "Max Wyrmwind, G-Max Depletion");
        row(new() { Way = ActWay.Throw, Ball = new(2.6f) { Hangs = true }, Crater = 1.6f, Wide = true }, "Max Darkness");
        row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Star, 12, 1f) { Falls = true, Round = 2.2f, Trail = FxShape.Spark }, Crater = 1.6f, Dome = 1.5f, Wide = true }, "Max Starfall, G-Max Smite");
        row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Dome = 2.4f, Crater = 1.6f, Wide = true }, "Max Chorus");
        row(new() { Pose = LandPose.Guard }, "Max Guard");

        // ---- of the Gigantamax forms, where their type's is not theirs
        row(new() { Way = ActWay.Throw, Ball = new(2.4f), Spouts = 3.5f, Heaves = 1f, Wide = true }, "G-Max Cannonade");
        row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Funnel = true, Rooted = true, Crater = 2f }, "G-Max Centiferno");
        row(new() { Way = ActWay.Throw, Heaves = 1f, Dome = 1.6f, Wide = true }, "G-Max Cuddle, G-Max Replenish");
        row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Roots = true, Heaves = 1.2f, Crater = 1.8f }, "G-Max Drum Solo");
        row(new() { Way = ActWay.Throw, Pours = true, Dome = 1.6f, Wide = true }, "G-Max Finale");
        row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Coin, 16, 0.7f) { Falls = true, Stands = true, Round = 2.4f }, Crater = 1.5f, Wide = true }, "G-Max Gold Rush");
        row(new() { Way = ActWay.Throw, Spouts = 3f, Sinks = 0.45f, Crater = 2f, Wide = true }, "G-Max Gravitas");
        row(new() { Way = ActWay.Throw, Lance = true, Crater = 1.6f, Wide = true }, "G-Max Hydrosnipe");
        row(new() { Way = ActWay.Throw, Veils = true, Spouts = 1.6f, Wide = true }, "G-Max Malodor");
        row(new() { Way = ActWay.Throw, Spouts = 2f, Sinks = 0.4f, Wide = true }, "G-Max Meltdown");
        row(new() { Way = ActWay.Call, Call = CalledUp.Wave }, "G-Max Rapid Flow");
        row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Ranks = LandWonders.IceBlade, Tall = 1.6f, Heaves = 0.6f, Wide = true }, "G-Max Resonance");
        row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true, Rooted = true, Sinks = 0.35f }, "G-Max Sandblast");
        row(new() { Way = ActWay.Throw, Veils = true, Dome = 1.5f, Wide = true }, "G-Max Snooze");
        row(new() { Way = ActWay.Call, Call = CalledUp.Wave, Ranks = LandWonders.RockBlade, Tall = 1.4f }, "G-Max Stonesurge");
        row(new() { Way = ActWay.Throw, Hurls = new(LandSolids.Apple, 1, 2f) { Falls = true }, Crater = 1.8f, Dome = 1.4f, Wide = true }, "G-Max Tartness");
        row(new() { Way = ActWay.Lash, Lash = LashLook.Vine, Size = 2.2f, Blows = 3, Crater = 1.6f }, "G-Max Vine Lash");
        row(new() { Way = ActWay.Throw, Ranks = LandWonders.RockBlade, Tall = 1.5f, Vents = true, Blast = 2f, Crater = 2f, Wide = true }, "G-Max Volcalith");
        row(new() { Way = ActWay.Throw, Spouts = 5f, Crater = 2.4f, Wide = true }, "G-Max Wildfire");
    }
}
