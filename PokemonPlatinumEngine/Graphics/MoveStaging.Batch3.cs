using System.Collections.Generic;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class MoveStaging
{
    /// <summary>
    /// Plan 50 · IP7: the moves met third in the open regions, 301 to 450 of decision 10's order (Bullet Punch to Dual
    /// Chop), each looked at on the four grounds.
    /// </summary>
    static partial void Batch3(Dictionary<string, LandStage> into)
    {
        void Row(LandStage stage, string moves) => Put(into, "IP7", stage, moves);

        // ---- run and strike, by limb
        Row(new() { Blow = LandBlow.Ram }, "Extreme Speed, Nuzzle, Skitter Smack");
        Row(new() { Blow = LandBlow.Butt }, "Zen Headbutt");
        Row(new() { Blow = LandBlow.Bite }, "Leech Life, Poison Fang, Psychic Fangs");
        Row(new() { Blow = LandBlow.Bite, Keeps = 0.55f }, "Jaw Lock");
        Row(new() { Blow = LandBlow.Punch }, "Bullet Punch, Ice Punch, Rock Smash, Revenge, Branch Poke");
        Row(new() { Blow = LandBlow.Slam }, "Ice Hammer, Fake Out, Cross Chop, Beat Up");
        Row(new() { Blow = LandBlow.Claw }, "Fury Swipes, Throat Chop, Crush Claw, False Swipe, Dual Chop");
        Row(new() { Blow = LandBlow.Horn }, "Horn Attack");
        Row(new() { Blow = LandBlow.Horn, Whirls = true }, "Horn Drill, Hyper Drill");
        Row(new() { Blow = LandBlow.Kick }, "Mega Kick, Low Kick, Low Sweep, Blaze Kick");
        Row(new() { Blow = LandBlow.Tail }, "Brutal Swing, Tail Slap");
        Row(new() { Blow = LandBlow.Tail, Lifts = 1.2f }, "Dragon Tail");
        // Wrapped in what they are of, and rolled up
        Row(new() { Blow = LandBlow.Ram, Wreathed = true }, "Flame Charge, Electro Drift, Blazing Torque, Combat Torque");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true, Lifts = 1.5f }, "Waterfall");
        Row(new() { Blow = LandBlow.Ram, Rolls = true }, "Rollout");
        Row(new() { Blow = LandBlow.Ram, Rolls = true, Wreathed = true }, "Flame Wheel");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Ram, Rolls = true, Wreathed = true }, "Aura Wheel");
        Row(new() { Blow = LandBlow.Ram, Whirls = true, Wreathed = true }, "Ice Spinner");
        // Taken hold of: squeezed where it stands, or lifted off its feet and thrown down
        Row(new() { Blow = LandBlow.Hold }, "Wrap, Bind");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam, Toss = 1.05f, Lifts = 3f }, "Seismic Toss");
        Row(new() { Way = ActWay.Strike, Blow = LandBlow.Slam, Toss = 0.6f, Lifts = 1.4f }, "Circle Throw, Storm Throw");

        // ---- over the ground
        Row(new() { Way = ActWay.Leap }, "Acrobatics, Axe Kick");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Wing }, "Dual Wingbeat");
        Row(new() { Way = ActWay.Leap, Wreathed = true }, "Heat Crash, Triple Dive, Collision Course");

        // ---- reaching over it
        Row(new() { Way = ActWay.Lash, Lash = LashLook.Tongue }, "Lick");
        Row(new() { Way = ActWay.Lash, Lash = LashLook.Whip }, "Fire Lash");

        // ---- standing its ground
        Row(new() { Way = ActWay.Shoot }, "Frost Breath, Twin Beam, Spit Up, Venoshock, Infestation, Tri Attack, Dragon Breath, Aqua Cutter, Brine, Shock Wave, Freeze-Dry, Charge Beam, "
            + "Thunderbolt, Overdrive, Mud Shot, Revelation Dance, Swift, Delta Horn, Clear Smog, Attack Order");
        Row(new() { Way = ActWay.Throw }, "Leafage, Electro Ball, Weather Ball, Present, Bonemerang");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Pins }, "Pin Missile");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Ice }, "Icicle Spear");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Apple }, "Grav Apple");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Size = 1.25f }, "Rock Tomb");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones }, "Eruption");

        // ---- over the land from outside, and out of its user
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind }, "Petal Blizzard, Heat Wave, Fairy Wind");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst, Funnel = true }, "Whirlpool");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst }, "Parabolic Charge, Night Daze, Self-Destruct");

        // ---- on the spot
        Row(new() { Pose = LandPose.Cry }, "Noble Roar, Eerie Impulse");
        Row(new() { Pose = LandPose.Cast }, "Gastro Acid, Venom Drench, Worry Seed, Spikes, Sticky Web, Simple Beam, Spore, Cotton Spore, Strength Sap, Sweet Kiss, Trick-or-Treat, Topsy-Turvy, Defog");
        Row(new() { Pose = LandPose.Stare }, "Skill Swap, Guard Swap, Power Split, Pain Split, Mean Look, Disable, Imprison");
        Row(new() { Pose = LandPose.Hop }, "Encore, Stuff Cheeks, Work Up");
        Row(new() { Pose = LandPose.Dash }, "Trick, Switcheroo, Autotomize, Detect");
        Row(new() { Pose = LandPose.Sway }, "Play Nice, Tickle, Attract, Metronome, Teeter Dance, Tearful Look");
        Row(new() { Pose = LandPose.Summon }, "Hail, Haze, Gravity, Wonder Room, Magic Room, Howl, Moonlight, Aromatherapy, Defend Order");
        Row(new() { Pose = LandPose.Curl }, "Harden, Withdraw, Minimize, Swallow, Milk Drink, Soft-Boiled");
        Row(new() { Pose = LandPose.Guard }, "Endure, Block, Quick Guard, King's Shield, Reflect");
        Row(new() { Pose = LandPose.Stand }, "Teleport, Clangorous Soul, Fillet Away, Power Trick");
    }
}
