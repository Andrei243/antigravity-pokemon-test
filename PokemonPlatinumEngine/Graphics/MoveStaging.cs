using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Graphics;

/// <summary>The seven ways a body plays a move on the land (plan 50 · IP4, the plan's table).</summary>
internal enum ActWay
{
    /// <summary>Runs the real distance, strikes at the body's edge, springs or steps back to its place.</summary>
    Strike,
    /// <summary>Up over the ground and down on the foe.</summary>
    Leap,
    /// <summary>Into the land and out under the foe.</summary>
    Burrow,
    /// <summary>Stands its ground, takes aim with the whole body, is pushed back by it.</summary>
    Shoot,
    /// <summary>Something leaves the body or answers it, crosses the land and lies there afterwards.</summary>
    Throw,
    /// <summary>Something comes over the land from outside.</summary>
    Call,
    /// <summary>A pose on the spot.</summary>
    Self,
    /// <summary>Stands its ground and reaches the foe over the land: a vine, a tentacle, a tongue (IP5).</summary>
    Lash
}

/// <summary>What a <see cref="ActWay.Call"/> brings over the land.</summary>
internal enum CalledUp
{
    /// <summary>A wall of water or mud.</summary>
    Wave,
    /// <summary>A wind with what it carries.</summary>
    Wind,
    /// <summary>A tremor of the ground itself.</summary>
    Tremor,
    /// <summary>Something let go all round the user (a discharge, a burst, a voice): the recipe's own is enough.</summary>
    Burst
}

/// <summary>What a <see cref="ActWay.Throw"/> throws, for what flies and what lies there afterwards.</summary>
internal enum Thrown
{
    /// <summary>The recipe's own missiles, which leave nothing.</summary>
    Nothing,
    /// <summary>Stones that fall on the foe out of the air, roll down the slope and lie there.</summary>
    Stones,
    /// <summary>Splinters of ice.</summary>
    Ice,
    /// <summary>Seeds that burst and leave their husks.</summary>
    Seeds,
    /// <summary>Blades of rock driven up out of the ground round the foe, which stand there (IP5).</summary>
    Spikes,
    /// <summary>Clods of the ground itself, flung at the foe (IP6).</summary>
    Clods,
    /// <summary>Lumps of snow that come down on the foe out of the air (IP6).</summary>
    Snow,
    /// <summary>Pins, one after another (IP7).</summary>
    Pins,
    /// <summary>One apple as large as a boulder, out of the air (IP7).</summary>
    Apple
}

/// <summary>
/// How each move is staged on the land (plan 50 · IP4; style guide, "A battle on the land", "Bodies that really move"):
/// its way of moving, and when its blow lands. By the move's own data where that says it (contact, a ballistic move, one
/// that takes in everybody), by name where it doesn't. The move batches (IP5 to IP10) put a move that wants another way in
/// <see cref="Named"/>; nothing else changes. <b>The times are worked out from data alone</b> (the line's length and the
/// two heights), never from a model or a frame, since the battle's lines wait by them. GPU-free.
/// </summary>
internal static partial class MoveStaging
{
    /// <summary>Moves whose way their data doesn't say.</summary>
    public static readonly IReadOnlyDictionary<string, ActWay> Named = Table(
        (ActWay.Leap, "Fly, Bounce, Sky Drop, Body Slam, Jump Kick, High Jump Kick, Flying Press, Heavy Slam, Heat Crash, Stomp, Steamroller, Dragon Ascent, "
            + "Sky Attack, Aerial Ace, Acrobatics, Brave Bird, Floaty Fall, Triple Dive, Axe Kick, Supercell Slam, Talon Dive, Zenith Plunge, Stomping Tantrum, "
            + "Body Press, Steel Roller, Cinder Stomp, Riptide Slam, Pounce, Dual Wingbeat, Wing Attack, Bouncy Bubble, Meteor Assault, Glaive Rush, Collision Course"),
        (ActWay.Burrow, "Dig, Dive, Phantom Force, Shadow Force, Headlong Rush, Tectonic Rend"),
        // Its target is seized where it stands, or answered there
        (ActWay.Shoot, "Counter, Seismic Toss, Bide, Grass Knot, Metal Burst, Comeuppance, Trump Card, Beak Blast, Fusion Bolt, Sacred Fire, Spirit Shackle, Freeze Shock, Psycho Cut, Aqua Cutter, Mind Blade, Venom Lance, Hyperspace Fury"),
        (ActWay.Strike, "Beat Up, Feint, Bone Club, Secret Power, Raging Fury, Order Up, Gigaton Hammer, Ivy Cudgel, Blazing Torque, Wicked Torque, Noxious Torque, Combat Torque, Magical Torque"),
        (ActWay.Throw, "Egg Bomb, Sludge Bomb, Octazooka, Zap Cannon, Focus Blast, Shadow Ball, Energy Ball, Weather Ball, Acid Spray, Pollen Puff, Power Gem, Ancient Power, Meteor Beam"),
        (ActWay.Call, "Surf, Muddy Water, Whirlpool, Razor Wind, Gust, Hurricane, Fissure, Earth Power, Sand Tomb, Water Pledge, Draco Meteor, Thunder, Bleakwind Storm"));

    /// <summary>What a called move brings, where it is no burst round its user.</summary>
    public static readonly IReadOnlyDictionary<string, CalledUp> Calls = Table(
        (CalledUp.Wave, "Surf, Muddy Water, Whirlpool, Water Pledge, Sludge Wave, Splishy Splash, Origin Pulse"),
        (CalledUp.Wind, "Blizzard, Powder Snow, Icy Wind, Twister, Heat Wave, Air Cutter, Razor Wind, Gust, Hurricane, Petal Blizzard, Glaciate, Springtide Storm, Bleakwind Storm, "
            + "Wildbolt Storm, Sandsear Storm, Whiteout Gale, Razor Leaf, Fiery Wrath"),
        (CalledUp.Tremor, "Earthquake, Magnitude, Bulldoze, Fissure, Earth Power, Precipice Blades, Land's Wrath, Thousand Waves, Fault Line, Sand Tomb"));

    /// <summary>What a thrown move leaves on the land.</summary>
    public static readonly IReadOnlyDictionary<string, Thrown> Throws = Table(
        (Thrown.Stones, "Rock Slide, Rock Throw, Rock Tomb, Rock Blast, Rock Wrecker, Smack Down, Boulder Crush, Skyfall Stone, Ancient Power, Diamond Storm, Stone Edge, Salt Cure"),
        (Thrown.Ice, "Icicle Spear, Ice Shard, Icicle Crash, Glacial Lance, Mountain Gale"),
        (Thrown.Seeds, "Seed Bomb, Bullet Seed, Grav Apple, Sappy Seed"));

    /// <summary>Moves that are there before anybody has seen them set off.</summary>
    private static readonly HashSet<string> Quick = new(StringComparer.Ordinal)
    {
        "Quick Attack", "Extreme Speed", "Mach Punch", "Bullet Punch", "Aqua Jet", "Shadow Sneak", "Sucker Punch", "Accelerock", "Fake Out", "Jet Punch", "First Impression", "Grassy Glide", "Zippy Zap", "Upper Hand", "Snapstep", "Voltstep", "Darting Sting"
    };

    private static IReadOnlyDictionary<string, T> Table<T>(params (T What, string Moves)[] rows)
    {
        var table = new Dictionary<string, T>(StringComparer.Ordinal);
        foreach (var (what, moves) in rows)
            foreach (string move in moves.Split(", ")) table.TryAdd(move, what);
        return table;
    }

    /// <summary>The way a move is played. A move used on its own user or its own side is a pose, whatever else it is.</summary>
    public static ActWay WayOf(MoveData move, bool onSelf)
    {
        if (onSelf || move.Category == MoveCategory.Status) return ActWay.Self;
        // A Max Move and a Z-Move have their set pieces until IP10 stages them: whoever uses one stands its ground
        if (move.Kind != MoveKind.Standard) return ActWay.Shoot;
        if (StageOf(move.Name) is { Way: { } staged }) return staged;
        if (Named.TryGetValue(move.Name, out var way)) return way;
        if (Throws.ContainsKey(move.Name)) return ActWay.Throw;
        if (move.Flags.HasFlag(MoveFlags.Contact)) return ActWay.Strike;
        if (Calls.ContainsKey(move.Name) || move.Target is MoveTarget.AllOthers or MoveTarget.AllPokemon) return ActWay.Call;
        return move.Category == MoveCategory.Physical || move.Flags.HasFlag(MoveFlags.Ballistic) ? ActWay.Throw : ActWay.Shoot;
    }

    public static CalledUp CallOf(string move) => StageOf(move) is { Call: { } staged } ? staged : Calls.TryGetValue(move, out var call) ? call : CalledUp.Burst;
    public static Thrown ThrownBy(string move) => StageOf(move) is { Thrown: { } staged } ? staged : Throws.TryGetValue(move, out var thrown) ? thrown : Thrown.Nothing;

    // ------------------------------------------------------------------ when

    /// <summary>How long a body gathers itself before it sets off, crouches before a leap and digs itself in, seconds.</summary>
    public const float Gather = 0.24f, Crouch = 0.32f, Dig = 0.5f;

    /// <summary>The shortest and the longest a run takes, whoever runs, and what a move that comes first takes of it, seconds.</summary>
    public const float ShortestRun = 0.5f, LongestRun = 1.1f, QuickRun = 0.3f;

    /// <summary>How fast somebody of a height runs, metres a second: a small one scurries, a large one covers the ground in a few strides.</summary>
    public static float PaceOf(float tall) => 4f + 4.2f * MathF.Sqrt(tall);

    /// <summary>How long the way to the foe takes on foot, seconds.</summary>
    public static float RunTime(string move, float length, float own, float foe)
    {
        // (the ground between the two bodies, by what bodies of such heights commonly take up)
        float ground = MathF.Max(1f, length - 0.4f * (own + foe));
        float seconds = Math.Clamp(ground / PaceOf(own), ShortestRun, LongestRun);
        // (one that comes first is there at once, but nobody is quicker over the ground than the eye goes with)
        return Quick.Contains(move) ? MathF.Min(seconds, MathF.Max(QuickRun, ground * 0.062f)) : seconds;
    }

    /// <summary>How long after it sets off a move's blow lands, seconds: what its line's damage, sounds and words wait for.</summary>
    public static float BlowAt(ActWay way, string move, float length, float own, float foe) => way switch
    {
        ActWay.Strike => Gather + RunTime(move, length, own, foe) + (StageOf(move)?.Toss ?? 0f),
        ActWay.Leap => Crouch + 0.62f + 0.02f * length,
        ActWay.Burrow => Dig + 0.4f + 0.045f * length,
        ActWay.Shoot => 0.6f,
        ActWay.Throw => FallsOnIt(ThrownBy(move), StageOf(move)) ? 1.0f : 0.75f,
        ActWay.Lash => 0.66f,
        ActWay.Call => CallOf(move) switch { CalledUp.Wave => 1.25f, CalledUp.Wind => 0.95f, CalledUp.Tremor => 0.62f, _ => 0.6f },
        _ => Battle.BattleAnimator.ImpactTime
    };

    /// <summary>How long a line waits before its effect begins, so that it lands with the body: the blow's moment less the effect's own 0.35 s.</summary>
    public static float LeadOf(ActWay way, string move, float length, float own, float foe) =>
        MathF.Max(0f, BlowAt(way, move, length, own, foe) - Battle.BattleAnimator.ImpactTime);
}
