using System.Collections.Generic;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class MoveStaging
{
    /// <summary>
    /// Plan 50 · IP6: the second hundred and fifty moves in decision 10's order (the harness's <c>inplace</c> with
    /// <c>INPLACE_PART=order</c>, ranks 151 to 300: Icy Wind to Dream Eater), each looked at on the four grounds.
    /// </summary>
    static partial void Batch2(Dictionary<string, LandStage> into)
    {
        void Row(LandStage stage, string moves) => Put(into, "IP6", stage, moves);

        // ---- run and strike, by limb
        Row(new() { Blow = LandBlow.Ram }, "Draining Kiss, Retaliate, Lunge");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true }, "Giga Impact, Spark, Wild Charge");
        Row(new() { Blow = LandBlow.Ram, Spins = 4 }, "Rapid Spin");
        Row(new() { Blow = LandBlow.Ram, Spins = 6 }, "Gyro Ball");
        Row(new() { Blow = LandBlow.Butt }, "Head Smash");
        Row(new() { Blow = LandBlow.Bite }, "Fire Fang, Super Fang");
        Row(new() { Blow = LandBlow.Punch }, "Assurance, Feint, Payback, Focus Punch, Power Trip, Meteor Mash");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Punch }, "Counter");
        Row(new() { Blow = LandBlow.Punch, Wreathed = true }, "Double Shock");
        Row(new() { Blow = LandBlow.Claw }, "Scratch, Dragon Claw, Metal Claw, Shadow Claw, Pursuit, Double Hit");
        Row(new() { Blow = LandBlow.Slam }, "Strength, Guillotine, Wood Hammer, Cross Poison, Crabhammer");
        Row(new() { Blow = LandBlow.Horn }, "Megahorn");
        Row(new() { Blow = LandBlow.Horn, Drills = 4, Without = [FxShape.Swirl] }, "Drill Peck, Drill Run");
        Row(new() { Blow = LandBlow.Kick }, "Double Kick");
        Row(new() { Blow = LandBlow.Hold, Tosses = true }, "Submission, Vital Throw");

        // ---- over the ground, and through the dark
        Row(new() { Way = ActWay.Leap, Without = [FxShape.Hex] }, "Heavy Slam");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Kick }, "Stomp, High Jump Kick");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Kick, Blows = 3 }, "Stomping Tantrum");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Wing }, "Aerial Ace");
        Row(new() { Way = ActWay.Leap, Wreathed = true }, "Sky Attack");
        Row(new() { Way = ActWay.Burrow, Dark = true }, "Phantom Force, Shadow Sneak");

        // ---- standing its ground
        Row(new() { Way = ActWay.Shoot }, "Hyper Beam, Final Gambit, Overheat, Fire Blast, Mega Drain, Acid, Volt Switch, Inferno, Disarming Voice, Ember, Thunder Shock, "
            + "Metal Burst, Mirror Coat, Psycho Cut, Magical Leaf, Incinerate, Night Shade, Stored Power, Mystical Fire, Dream Eater");
        Row(new() { Way = ActWay.Shoot, Funnel = true, Rooted = true }, "Fire Spin");
        Row(new() { Way = ActWay.Throw }, "Sludge Bomb, Zap Cannon, Aura Sphere, Gunk Shot, Fling");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Things = 6, Size = 0.42f }, "Ancient Power");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Ice, Things = 4 }, "Ice Shard");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Clods, Things = 5 }, "Mud-Slap");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Snow, Size = 0.85f }, "Avalanche");

        // ---- over the land from outside
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Ploughs = true, Without = [FxShape.Rock] }, "Bulldoze");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor, Funnel = true, Rooted = true, Sinks = 0.45f }, "Sand Tomb");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wave }, "Surf, Sludge Wave");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind }, "Icy Wind, Sheer Cold, Gust, Air Cutter");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Carries = FxShape.Petal }, "Petal Dance");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Whole = true, Blast = 2.6f }, "Explosion");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Whole = true, Blast = 1.4f }, "Lava Plume");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst }, "Thunder");

        // ---- on the spot
        Row(new() { Pose = LandPose.Cry }, "Parting Shot, Torment, Supersonic, Roar");
        Row(new() { Pose = LandPose.Cast }, "Hypnosis, String Shot, Light Screen, Psycho Shift, Guard Split, Soak, Thunder Wave, Poison Powder, Aromatic Mist, Smokescreen");
        Row(new() { Pose = LandPose.Cast, Gale = true }, "Whirlwind");
        Row(new() { Pose = LandPose.Stare }, "Lock-On, Spite, Mimic, Glare, Destiny Bond");
        // (the stage's pair of eyes hung on its flank, seen from beside it)
        Row(new() { Pose = LandPose.Stare, Without = [FxShape.Orb, FxShape.Dot, FxShape.Star] }, "Baby-Doll Eyes");
        Row(new() { Pose = LandPose.Hop }, "Copycat");
        Row(new() { Pose = LandPose.Dash }, "Double Team");
        Row(new() { Pose = LandPose.Wag }, "Shed Tail");
        Row(new() { Pose = LandPose.Summon }, "Mist, Growth, Life Dew, Sunny Day, Synthesis, Wish, Aurora Veil");
        Row(new() { Pose = LandPose.Summon, Without = [FxShape.Rock] }, "Wide Guard");
        Row(new() { Pose = LandPose.Summon, Whole = true }, "Grassy Terrain, Misty Terrain, Electric Terrain");
        Row(new() { Pose = LandPose.Summon, Gale = true, Whole = true }, "Tailwind");
        Row(new() { Pose = LandPose.Curl }, "Roost, Stockpile, Protect, Ingrain, Coil");
        Row(new() { Pose = LandPose.Melt }, "Acid Armor");
        Row(new() { Pose = LandPose.Croon }, "Perish Song, Sweet Scent, Sing");
        Row(new() { Pose = LandPose.Twirl }, "Entrainment, Baton Pass, Helping Hand, Flatter, Role Play");
        Row(new() { Pose = LandPose.Flare }, "Charge, Focus Energy, Shell Smash, Shift Gear, Rock Polish, Acupressure");
        // (the stage's own puffing up, shrinking away or dance is all they need)
        Row(new() { Pose = LandPose.Stand }, "Dragon Dance, Quiver Dance, Belly Drum, Bulk Up, Memento, Healing Wish, Substitute, Aqua Ring");
    }

    /// <summary>What answers a stamp and comes down on the foe out of the air, rather than out of its user's hand.</summary>
    public static bool FallsOnIt(Thrown thrown, LandStage? stage) => thrown is Graphics.Thrown.Stones or Graphics.Thrown.Snow && stage is not { Things: > 0 } || stage is { Hurls.Falls: true } or { Ball.Falls: true };
}
