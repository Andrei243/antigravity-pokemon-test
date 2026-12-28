using System.Collections.Generic;

namespace PokemonPlatinumEngine.Graphics;

internal static partial class MoveStaging
{
    /// <summary>
    /// Plan 50 · IP5: the hundred and fifty moves the open regions' wild Pokémon and trainers use most (decision 10; the
    /// harness's <c>inplace</c> with <c>INPLACE_PART=order</c> counts them), each looked at on the four grounds. The next
    /// batch's table is a file beside this one, its <c>Batch2</c>.
    /// </summary>
    static partial void Batch1(Dictionary<string, LandStage> into)
    {
        void Row(LandStage stage, string moves) => Put(into, "IP5", stage, moves);

        // ---- run and strike, by limb
        Row(new() { Blow = LandBlow.Ram }, "Tackle, Take Down, Double-Edge, Endeavor, Quick Attack, U-turn, Last Resort");
        Row(new() { Blow = LandBlow.Ram, Wreathed = true }, "Aqua Jet, Flare Blitz, Liquidation, Wave Crash, Dragon Rush");
        Row(new() { Blow = LandBlow.Butt }, "Headbutt, Iron Head");
        Row(new() { Blow = LandBlow.Bite }, "Crunch, Bite, Bug Bite, Ice Fang");
        Row(new() { Blow = LandBlow.Punch }, "Covet, Sucker Punch, Pound, Poison Jab, Dynamic Punch");
        Row(new() { Blow = LandBlow.Claw }, "Brick Break, Razor Shell, Slash, Leaf Blade, Foul Play, Fury Cutter, Knock Off, Night Slash");
        Row(new() { Blow = LandBlow.Slam }, "Superpower, Hammer Arm, Astonish, X-Scissor");
        Row(new() { Blow = LandBlow.Horn }, "Peck, Horn Leech, Fury Attack, Pluck");
        Row(new() { Blow = LandBlow.Kick }, "High Horsepower");
        Row(new() { Blow = LandBlow.Tail }, "Slam, Aqua Tail, Iron Tail");
        Row(new() { Blow = LandBlow.Wing }, "Steel Wing");
        // Many blows where the rules have one
        Row(new() { Blow = LandBlow.Punch, Blows = 5, Bare = true }, "Close Combat");
        Row(new() { Blow = LandBlow.Punch, Blows = 3 }, "Play Rough, Reversal");
        Row(new() { Blow = LandBlow.Slam, Blows = 3 }, "Thrash, Outrage");
        Row(new() { Blow = LandBlow.Ram, Blows = 3 }, "Flail");

        // ---- over the ground, and under it
        Row(new() { Way = ActWay.Leap }, "Bounce, Body Slam, Fly");
        Row(new() { Way = ActWay.Leap, Wreathed = true }, "Brave Bird");
        Row(new() { Way = ActWay.Leap, Blow = LandBlow.Wing }, "Wing Attack");
        Row(new() { Way = ActWay.Burrow }, "Dive, Dig");

        // ---- reaching over it
        Row(new() { Way = ActWay.Lash, Lash = LashLook.Vine }, "Power Whip");

        // ---- standing its ground
        Row(new() { Way = ActWay.Shoot }, "Round, Hyper Voice, Moonblast, Hydro Pump, Bug Buzz, Psychic, Extrasensory, Water Gun, Psybeam, Water Pulse, Bubble Beam, Hex, "
            + "Air Slash, Future Sight, Ice Beam, Echoed Voice, Dazzling Gleam, Giga Drain, Uproar, Snarl, Absorb, Solar Beam, Aurora Beam, Flamethrower, Belch, Flash Cannon, Psyshock, "
            + "Struggle Bug, Confusion, Dragon Pulse, Dark Pulse");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones }, "Rock Slide, Rock Blast");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Things = 2 }, "Rock Throw");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Stones, Things = 1, Size = 1.5f }, "Smack Down");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Spikes, Bare = true }, "Stone Edge");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Ice }, "Icicle Crash");
        Row(new() { Way = ActWay.Throw, Thrown = Graphics.Thrown.Seeds }, "Seed Bomb, Bullet Seed");
        Row(new() { Way = ActWay.Throw }, "Power Gem, Shadow Ball, Energy Ball");

        // ---- over the land from outside
        Row(new() { Way = ActWay.Call, Call = CalledUp.Tremor }, "Earthquake, Earth Power, Fissure");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wave }, "Muddy Water");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind }, "Blizzard, Razor Leaf, Powder Snow, Leaf Storm, Ominous Wind");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Wind, Funnel = true }, "Hurricane");
        Row(new() { Way = ActWay.Call, Call = CalledUp.Burst }, "Discharge, Boomburst");

        // ---- on the spot
        Row(new() { Pose = LandPose.Cry }, "Growl, Screech, Metal Sound, Swagger, Taunt");
        Row(new() { Pose = LandPose.Cast }, "Toxic, Leech Seed, Confuse Ray, Stun Spore, Will-O-Wisp, Heal Pulse, Stealth Rock, Yawn");
        Row(new() { Pose = LandPose.Stare }, "Leer, Scary Face, Psych Up");
        Row(new() { Pose = LandPose.Hop }, "Splash, Charm");
        Row(new() { Pose = LandPose.Dash }, "Agility");
        Row(new() { Pose = LandPose.Wag }, "Tail Whip");
        Row(new() { Pose = LandPose.Scrape }, "Sand Attack");
        Row(new() { Pose = LandPose.Summon }, "Rain Dance, Sandstorm, Snowscape, Safeguard, Hone Claws");
        Row(new() { Pose = LandPose.Curl }, "Iron Defense, Defense Curl, Cotton Guard, Curse, Rest, Fake Tears");
        Row(new() { Pose = LandPose.Stand }, "Swords Dance, Feather Dance, Calm Mind, Nasty Plot, Recover, Amnesia");
    }
}
