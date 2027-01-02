using System.Collections.Generic;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class MoveStaging
{
    /// <summary>
    /// Plan 50 · IP8: the last of the moves the open regions meet, 451 to 579 of decision 10's order (Facade to Permafrost
    /// Lance), each looked at on the four grounds. More than half are this game's own, learned past level 100, which have
    /// their type's template for a recipe: there the body and the land say what the move is.
    /// </summary>
    static partial void Batch4(Dictionary<string, LandStage> into)
    {
        void Row(LandStage stage, string moves) => Put(into, "IP8", stage, moves);

        // ---- run and strike, by limb
        Row(new() { Blow = LandBlow.Ram }, "Facade, Snapstep, Fey Strike");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true }, "Flip Turn, Magical Torque, Noxious Torque, Wicked Torque, Zing Zap, Voltstep");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true, Cracks = 0.9f }, "Glacier Ram");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true, Funnel = true }, "Maelstrom Crash");
        Row(new() { Blow = LandBlow.Ram, Cracks = 1f }, "Titan Tackle");
        Row(new() { Blow = LandBlow.Ram, Drains = true }, "Dew Kiss");
        Row(new() { Blow = LandBlow.Butt }, "Head Charge");
        Row(new() { Blow = LandBlow.Bite, Own = FxShape.Fang }, "Rending Fang");
        Row(new() { Blow = LandBlow.Bite, Own = FxShape.Fang, Keeps = 0.5f }, "Mandible Crush");
        Row(new() { Blow = LandBlow.Punch }, "Fire Punch, Mega Punch, Wicked Blow, Arm Thrust");
        Row(new() { Blow = LandBlow.Punch, Wreathed = true }, "Surging Strikes");
        Row(new() { Blow = LandBlow.Punch, Cracks = 1.3f }, "Mountain Breaker");
        Row(new() { Blow = LandBlow.Claw }, "First Impression, Population Bomb, Solar Blade, Thief, Pilfer Strike, Spectral Claw, Scale Rend");
        Row(new() { Blow = LandBlow.Slam }, "Gear Grind");
        Row(new() { Blow = LandBlow.Slam, Keeps = 0.4f, Without = [FxShape.Beam, FxShape.Fang] }, "Vise Grip");
        Row(new() { Blow = LandBlow.Slam, Cracks = 1.1f }, "Forge Hammer");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam, Blows = 3, Wreathed = true }, "Raging Fury");
        Row(new() { Blow = LandBlow.Horn, Without = [FxShape.Shard, FxShape.Beam] }, "Fell Stinger");
        Row(new() { Blow = LandBlow.Horn }, "Darting Sting");
        Row(new() { Blow = LandBlow.Kick, Lifts = 1f }, "Crescent Kick");
        Row(new() { Blow = LandBlow.Tail }, "Breaking Swipe, Poison Tail");

        // ---- over the ground
        Row(new() { Way = ActWay.Leap, Wreathed = true }, "Riptide Slam");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Soars = 2f, Cracks = 1.1f }, "Zenith Plunge");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Blow = LandBlow.Kick }, "Cinder Stomp, Talon Dive");
        Row(new() { Way = ActWay.Leap, Wreathed = true, Cracks = 1.1f }, "Serpent Crash");
        Row(new() { Way = ActWay.Leap, Cracks = 1.6f }, "Tectonic Rend");

        // ---- reaching over it
        Row(new() { Way = ActWay.Lash, Lash = LashLook.Vine, Size = 1.6f }, "Thornlash");

        // ---- standing its ground
        Row(new() { Way = ActWay.Shoot }, "Terrain Pulse, Snore, Electroweb, Burn Up, Astral Pulse, Mindbreak Wave, Phantom Lantern, Sunforge Blast, Umbral Pulse, Swarm Chorus, Resonant Hymn, Wyrmflare, Tera Starstorm");
        Row(new() { Way = ActWay.Shoot, Whirls = true }, "Fiery Dance");
        Row(new() { Way = ActWay.Shoot, Faces = true }, "Mind Blade");
        Row(new() { Way = ActWay.Shoot, Drains = true }, "Soul Siphon, Caustic Drain");
        Row(new() { Way = ActWay.Shoot, Pours = true, Bare = true }, "Ion Cascade");
        Row(new() { Way = ActWay.Shoot, Pours = true }, "Starlight Chorus");
        Row(new() { Way = ActWay.Throw, Lance = true, Bare = true }, "Arc Lance, Venom Lance, Pyre Lance, Magnet Lance, Crystal Lance, Permafrost Lance");
        Row(new() { Way = ActWay.Throw, Lance = true, Bare = true, Drains = true }, "Sap Lance");
        Row(new() { Way = ActWay.Throw }, "Sludge, Acid Spray, Pay Day, Water Spout");
        Row(new() { Way = ActWay.Throw, Anchor = true, Bare = true }, "Anchor Shot");
        Row(new() { Way = ActWay.Throw, Roots = true, Bare = true }, "Root Snare");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Pins, Things = 3, Size = 0.6f }, "Poison Sting");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Pins, Size = 1.9f }, "Rivet Shot");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Things = 1, Size = 2.4f, Breaks = true }, "Rock Wrecker");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Rains = 1, Size = 2.4f, Breaks = true, Cracks = 1.3f }, "Boulder Crush");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Rains = 7, Size = 1.1f, Burning = true }, "Skyfall Stone");

        // ---- over the land from outside, and out of its user
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Rifts = true }, "Fault Line");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wave }, "Abyssal Current, Miasma Torrent");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind }, "Jet Stream");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Veils = true, Bare = true }, "Whiteout Gale");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Blast = 1.3f, Vents = true, Bare = true }, "Magma Vein");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Wide = true, Blast = 1.4f }, "Shell Trap");

        // ---- on the spot
        Row(new() { Pose = LandPose.Cry }, "Rally Cry, Instruct");
        Row(new() { Pose = LandPose.Cast }, "Magic Powder, Toxic Thread, Sleep Powder, Purify, Lovely Kiss, Forest's Curse");
        Row(new() { Pose = LandPose.Cast, Wide = true }, "Toxic Spikes");
        Row(new() { Pose = LandPose.Cast, Wide = true, Veils = true, Without = [FxShape.Ring] }, "Grave Chill");
        Row(new() { Pose = LandPose.Cast, Wide = true, Veils = true, Lays = LandMarkKind.Soaked, Without = [FxShape.Ring] }, "Corrosive Haze");
        Row(new() { Pose = LandPose.Cast, Wide = true, Veils = true, Lays = LandMarkKind.Frosted, Without = [FxShape.Ring] }, "Hoarfrost");
        Row(new() { Pose = LandPose.Scrape, Wide = true, Veils = true, Without = [FxShape.Ring] }, "Dust Veil");
        Row(new() { Pose = LandPose.Flare, Wide = true, Veils = true, Without = [FxShape.Ring] }, "Dread Aura");
        Row(new() { Pose = LandPose.Stare }, "Quash, Laser Focus, Sketch, Clairvoyance");
        Row(new() { Pose = LandPose.Stare, Wide = true }, "Power Swap");
        Row(new() { Pose = LandPose.Hop }, "Follow Me");
        Row(new() { Pose = LandPose.Sway }, "Confide, Rage Powder");
        Row(new() { Pose = LandPose.Twirl }, "After You");
        Row(new() { Pose = LandPose.Summon }, "Verdant Renewal, Moonlit Grace, Tidal Ward");
        Row(new() { Pose = LandPose.Summon, Whole = true }, "Psychic Terrain");
        Row(new() { Pose = LandPose.Rise }, "Cosmic Power");
        Row(new() { Pose = LandPose.Rise, Gale = true }, "Updraft");
        Row(new() { Pose = LandPose.Curl }, "Slack Off");
        Row(new() { Pose = LandPose.Melt, Wide = true }, "Transform");
        Row(new() { Pose = LandPose.Guard }, "Magic Coat");
        Row(new() { Pose = LandPose.Flare }, "Overcharge, Molt Renewal");
        Row(new() { Pose = LandPose.Flare, Lays = LandMarkKind.Burnt }, "Kindle");
        Row(new() { Pose = LandPose.Plant }, "Shore Up, Alloy Plating, Centered Stance, Monolith Pose");
        // (a dance is danced whatever else is said of it)
        Row(new() { Pose = LandPose.Stand }, "Wyrm Dance");
    }
}
