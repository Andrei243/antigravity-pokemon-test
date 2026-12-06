using System;
using System.Numerics;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Overworld;

/// <summary>What a Noble is doing (plan 23 · Z19).</summary>
public enum NoblePhase { Watching, Winding, Charging, Recovering, Stunned, Calmed }

/// <summary>How a Noble's fight ended, or that it hasn't.</summary>
public enum NobleEnd { None, Calmed, DrivenBack, OutOfBalm }

/// <summary>What the player does in a frame of a Noble's fight: where they stand (tiles, the tile's middle), which way they face, and their presses.</summary>
public readonly record struct NobleInput(Vector2 Player, Direction Facing, bool Throw, bool Battle);

/// <summary>A balm in flight: from where to where, thrown when, and whether it will strike.</summary>
public readonly record struct BalmFlight(Vector2 From, Vector2 To, float ThrownAt, float Lands, bool Strikes);

/// <summary>
/// A frenzied Noble's fight in the field (plan 23 · Z19; Legends: Arceus's, in our own numbers and on the tile grid; style
/// guide, "Life", "A Noble's frenzy"; <c>docs/mechanics/rulings.md</c>, "The Nobles"). GPU-free and a pure function of its
/// seed and the player's input frame by frame (<see cref="Step"/>, at any frame length): the Noble watches the player,
/// walking toward them; winds up for <see cref="WindTime"/> with its line of charge laid on the ground; charges along it
/// <see cref="ChargeLength"/> tiles in <see cref="ChargeTime"/>, striking a player within <see cref="StrikeReach"/> of its
/// path (three strikes drive the player back: the fight is lost); and recovers. A balm thrown at it (the player faces it and
/// it is within <see cref="BalmReach"/>) lowers its frenzy by <see cref="BalmCalm"/> where it lands, unless it was charging
/// meanwhile; <see cref="DazeToStun"/> balms between two charges stun it for <see cref="StunTime"/>, and while it is stunned
/// the player may send a Pokémon out to battle it (<see cref="BattleWanted"/>): a battle won lowers its frenzy by
/// <see cref="BattleCalm"/> (<see cref="AfterBattle"/>). At no frenzy it is calmed. The engine plays it on the grid; the
/// Noble's place is its own, in tiles, and nothing of it is saved: a fight put down begins again.
/// </summary>
public sealed class NobleFight
{
    /// <summary>The scripts of the Noble's place a fight's end runs: calmed, and driven back or out of balms.</summary>
    public const string CalmedScript = "Calmed", DrivenBackScript = "DrivenBack";

    /// <summary>The level a Noble is battled at while stunned when <see cref="Levels"/> names it not: Kleavor's.</summary>
    public const int Level = 18;

    /// <summary>
    /// Each Noble's level when it is battled stunned, by the species or form its body stands as (plan 23 · Z20; ours, a step
    /// past each open area's wild Pokémon, as Kleavor's 18 is past the Fieldlands'), in Hisui's own levels.
    /// </summary>
    public static readonly System.Collections.Generic.IReadOnlyDictionary<string, int> Levels =
        new System.Collections.Generic.Dictionary<string, int>(StringComparer.OrdinalIgnoreCase)
        {
            ["Kleavor"] = Level, ["Lilligant-Hisui"] = 30, ["Arcanine-Hisui"] = 36, ["Electrode-Hisui"] = 46, ["Avalugg-Hisui"] = 56,
            // The Lumiose era's Rogue Mega Absol, fought in the field first (plan 23 · Z22, second part): its rogue battle's own level
            ["Absol"] = 22
        };

    /// <summary>The frenzy gauge's full measure.</summary>
    public const int FullFrenzy = 100;

    /// <summary>What a balm that lands takes off, and a battle won while it was stunned.</summary>
    public const int BalmCalm = 6, BattleCalm = 40;

    /// <summary>Balms landed between two charges that stun it.</summary>
    public const int DazeToStun = 4;

    /// <summary>The balms the player is given for a fight.</summary>
    public const int Balms = 30;

    /// <summary>How far a balm reaches, in tiles, and how its flight lasts: a base and so long a tile.</summary>
    public const float BalmReach = 8f, BalmBase = 0.25f, BalmPerTile = 0.05f;

    /// <summary>How long between two throws.</summary>
    public const float ThrowGap = 0.6f;

    /// <summary>The Noble's walk while it watches, in tiles a second, and how near it comes before winding up.</summary>
    public const float WalkSpeed = 1.6f, WindWithin = 4.5f;

    /// <summary>How long it watches before winding up at the most, and the least.</summary>
    public const float WatchLeast = 0.8f, WatchMost = 1.8f;

    /// <summary>The wind-up, the charge, the recovery and the stun, in seconds; the charge's length in tiles.</summary>
    public const float WindTime = 1.0f, ChargeTime = 0.5f, RecoverTime = 1.4f, StunTime = 5f, ChargeLength = 7f;

    /// <summary>How near the charge's path a player must be to be struck, in tiles; strikes that drive the player back.</summary>
    public const float StrikeReach = 0.8f;
    public const int StrikesToLose = 3;

    /// <summary>How long a struck player is dazed (no throw).</summary>
    public const float DazeTime = 1.2f;

    private readonly Random rng;
    private float phaseTime, watchFor, lastThrow = -99f, dazedUntil = -99f;
    private bool struckThisCharge;

    /// <summary>The Noble's species.</summary>
    public string Species { get; }

    /// <summary>The arena it keeps within, in tiles (its left, top, right and bottom edges).</summary>
    public (float Left, float Top, float Right, float Bottom) Arena { get; }

    /// <summary>The time since the fight began.</summary>
    public float Time { get; private set; }

    public NoblePhase Phase { get; private set; } = NoblePhase.Watching;

    /// <summary>The Noble's place, in tiles (the middle of its tile when whole), and the way it faces.</summary>
    public Vector2 At { get; private set; }
    public Direction Facing { get; private set; } = Direction.Down;

    /// <summary>The frenzy left, <see cref="FullFrenzy"/> to nought.</summary>
    public int Frenzy { get; private set; } = FullFrenzy;

    /// <summary>Balms landed since the last charge; at <see cref="DazeToStun"/> it is stunned.</summary>
    public int Daze { get; private set; }

    /// <summary>The balms left, the times the player was struck.</summary>
    public int BalmsLeft { get; private set; } = Balms;
    public int Strikes { get; private set; }

    /// <summary>Where the wind-up aims and where the charge set out from, while either lasts.</summary>
    public Vector2 ChargeFrom { get; private set; }
    public Vector2 ChargeTo { get; private set; }

    /// <summary>The balm in flight, if any.</summary>
    public BalmFlight? Balm { get; private set; }

    /// <summary>When the player was last struck (for the shake), or −99.</summary>
    public float StruckAt { get; private set; } = -99f;

    /// <summary>The player has asked to battle it while it is stunned: the engine starts the battle and calls <see cref="AfterBattle"/>.</summary>
    public bool BattleWanted { get; private set; }

    /// <summary>How the fight ended.</summary>
    public NobleEnd End { get; private set; }

    /// <summary>The share of the phase gone, 0 to 1 (the wind-up's line and the stun's stars go by it).</summary>
    public float PhaseShare => Phase switch
    {
        NoblePhase.Winding => Math.Clamp(phaseTime / WindTime, 0f, 1f),
        NoblePhase.Charging => Math.Clamp(phaseTime / ChargeTime, 0f, 1f),
        NoblePhase.Recovering => Math.Clamp(phaseTime / RecoverTime, 0f, 1f),
        NoblePhase.Stunned => Math.Clamp(phaseTime / StunTime, 0f, 1f),
        _ => 0f
    };

    public NobleFight(string species, Vector2 start, (float Left, float Top, float Right, float Bottom) arena, int seed)
    {
        Species = species;
        At = start;
        Arena = arena;
        rng = new Random(seed);
        watchFor = NextWatch();
    }

    private float NextWatch() => WatchLeast + (float)rng.NextDouble() * (WatchMost - WatchLeast);

    private Vector2 Clamp(Vector2 v) => new(Math.Clamp(v.X, Arena.Left, Arena.Right), Math.Clamp(v.Y, Arena.Top, Arena.Bottom));

    /// <summary>Whether the player standing at <paramref name="from"/> facing <paramref name="facing"/> faces the Noble within a balm's reach.</summary>
    public bool InSight(Vector2 from, Direction facing)
    {
        var d = At - from;
        float dist = d.Length();
        if (dist > BalmReach || dist < 0.01f) return dist < 0.01f;
        var f = Forward(facing);
        float fx = f.X;
        // Within the quarter turn either side the player faces, with some width for a near Noble
        return Vector2.Dot(Vector2.Normalize(d), f) > 0.5f || (Vector2.Dot(d, f) > 0f && Math.Abs(fx != 0 ? d.Y : d.X) < 1.5f);
    }

    /// <summary>A frame of the fight, <paramref name="dt"/> seconds long.</summary>
    public void Step(float dt, NobleInput input)
    {
        if (End != NobleEnd.None) return;
        Time += dt;
        phaseTime += dt;

        // A balm thrown
        if (input.Throw && Balm == null && BalmsLeft > 0 && Time - lastThrow >= ThrowGap && Time >= dazedUntil && Phase != NoblePhase.Calmed)
        {
            lastThrow = Time;
            BalmsLeft--;
            bool aimed = InSight(input.Player, input.Facing);
            var to = aimed ? At : input.Player + Forward(input.Facing) * BalmReach * 0.6f;
            float flight = BalmBase + BalmPerTile * Vector2.Distance(input.Player, to);
            Balm = new BalmFlight(input.Player, to, Time, Time + flight, aimed);
        }
        // A balm landing: it strikes where it was aimed unless the Noble charged off meanwhile
        if (Balm is { } balm && Time >= balm.Lands)
        {
            Balm = null;
            if (balm.Strikes && Phase is not (NoblePhase.Charging or NoblePhase.Calmed) && Vector2.Distance(balm.To, At) < 1.6f) Soothe();
        }
        // A battle asked for while it is stunned, near enough to send a Pokémon at
        if (input.Battle && Phase == NoblePhase.Stunned && Vector2.Distance(input.Player, At) <= BalmReach) BattleWanted = true;

        switch (Phase)
        {
            case NoblePhase.Watching:
                var toward = input.Player - At;
                if (toward.Length() > WindWithin)
                    At = Clamp(At + Vector2.Normalize(toward) * Math.Min(WalkSpeed * dt, toward.Length() - WindWithin));
                Facing = DirectionOf(toward, Facing);
                if (phaseTime >= watchFor) BeginWind(input.Player);
                break;
            case NoblePhase.Winding:
                Facing = DirectionOf(ChargeTo - ChargeFrom, Facing);
                if (phaseTime >= WindTime) Enter(NoblePhase.Charging);
                break;
            case NoblePhase.Charging:
                At = Vector2.Lerp(ChargeFrom, ChargeTo, PhaseShare);
                if (!struckThisCharge && DistanceToPath(input.Player) <= StrikeReach && Vector2.Distance(At, input.Player) <= StrikeReach + 0.6f)
                {
                    struckThisCharge = true;
                    Strikes++;
                    StruckAt = Time;
                    dazedUntil = Time + DazeTime;
                    if (Strikes >= StrikesToLose)
                    {
                        End = NobleEnd.DrivenBack;
                        return;
                    }
                }
                if (phaseTime >= ChargeTime)
                {
                    At = ChargeTo;
                    Daze = 0;
                    Enter(NoblePhase.Recovering);
                }
                break;
            case NoblePhase.Recovering:
                if (phaseTime >= RecoverTime)
                {
                    watchFor = NextWatch();
                    Enter(NoblePhase.Watching);
                }
                break;
            case NoblePhase.Stunned:
                if (phaseTime >= StunTime && !BattleWanted)
                {
                    Daze = 0;
                    watchFor = NextWatch();
                    Enter(NoblePhase.Watching);
                }
                break;
        }
        if (End == NobleEnd.None && Phase != NoblePhase.Calmed && BalmsLeft == 0 && Balm == null && Phase != NoblePhase.Stunned && !BattleWanted)
            End = NobleEnd.OutOfBalm;
    }

    /// <summary>A balm lands on it: its frenzy falls; enough between two charges stun it; at no frenzy it is calmed.</summary>
    private void Soothe()
    {
        Frenzy = Math.Max(0, Frenzy - BalmCalm);
        if (Frenzy == 0)
        {
            Calm();
            return;
        }
        if (Phase == NoblePhase.Stunned) return;
        if (++Daze >= DazeToStun) Enter(NoblePhase.Stunned);
    }

    /// <summary>The battle fought while it was stunned is over: won, it takes <see cref="BattleCalm"/> off its frenzy; either way it is up again.</summary>
    public void AfterBattle(bool won)
    {
        BattleWanted = false;
        if (won) Frenzy = Math.Max(0, Frenzy - BattleCalm);
        if (Frenzy == 0)
        {
            Calm();
            return;
        }
        Daze = 0;
        watchFor = NextWatch();
        Enter(NoblePhase.Recovering);
    }

    private void Calm()
    {
        Frenzy = 0;
        Enter(NoblePhase.Calmed);
        End = NobleEnd.Calmed;
    }

    private void BeginWind(Vector2 player)
    {
        ChargeFrom = At;
        var way = player - At;
        if (way.LengthSquared() < 0.01f) way = Forward(Facing);
        ChargeTo = Clamp(At + Vector2.Normalize(way) * ChargeLength);
        struckThisCharge = false;
        Enter(NoblePhase.Winding);
    }

    private void Enter(NoblePhase phase)
    {
        Phase = phase;
        phaseTime = 0f;
    }

    /// <summary>
    /// Where a calmed Noble may step to for the closing words so that it doesn't hide the player: null where it hides
    /// nobody. Standing on the player's tile or up to <see cref="HidesBelow"/> tiles south of them, within a tile to
    /// either side, its tall sprite covers them from the field's steep camera; the answer is a tile on its own row
    /// <see cref="AsideBy"/> tiles to one side of the player, the side it already leans to first (the roomier one where it
    /// leans to neither), then the other, each kept within the arena and given only where it is clear of them.
    /// </summary>
    public static System.Collections.Generic.IReadOnlyList<(int X, int Y)>? StepsAside((int X, int Y) noble, (int X, int Y) player,
        (float Left, float Top, float Right, float Bottom) arena)
    {
        int dx = noble.X - player.X, dy = noble.Y - player.Y;
        if (dy < 0 || dy > HidesBelow || Math.Abs(dx) > 1) return null;
        int side = dx != 0 ? Math.Sign(dx) : arena.Right - player.X >= player.X - arena.Left ? 1 : -1;
        var spots = new System.Collections.Generic.List<(int X, int Y)>();
        foreach (int way in new[] { side, -side })
        {
            int x = (int)Math.Clamp(player.X + way * AsideBy, arena.Left, arena.Right);
            if (Math.Abs(x - player.X) > 1) spots.Add((x, noble.Y));
        }
        return spots;
    }

    /// <summary>How far south of the player a Noble's sprite still hides them, and how far aside it steps, in tiles.</summary>
    public const int HidesBelow = 3, AsideBy = 3;

    /// <summary>How far a point lies from the charge's path, in tiles.</summary>
    public float DistanceToPath(Vector2 p)
    {
        var ab = ChargeTo - ChargeFrom;
        float len = ab.LengthSquared();
        if (len < 1e-4f) return Vector2.Distance(p, ChargeFrom);
        float t = Math.Clamp(Vector2.Dot(p - ChargeFrom, ab) / len, 0f, 1f);
        return Vector2.Distance(p, ChargeFrom + ab * t);
    }

    /// <summary>Where the balm in flight is now, and how high over the ground (tiles), or null.</summary>
    public (Vector2 At, float Height)? BalmAt()
    {
        if (Balm is not { } b) return null;
        float t = Math.Clamp((Time - b.ThrownAt) / Math.Max(0.01f, b.Lands - b.ThrownAt), 0f, 1f);
        return (Vector2.Lerp(b.From, b.To, t), 0.9f + 1.2f * t * (1f - t) - 0.5f * t);
    }

    private static Vector2 Forward(Direction d) => d switch
    {
        Direction.Up => new Vector2(0, -1),
        Direction.Down => new Vector2(0, 1),
        Direction.Left => new Vector2(-1, 0),
        _ => new Vector2(1, 0)
    };

    private static Direction DirectionOf(Vector2 v, Direction otherwise)
    {
        if (v.LengthSquared() < 0.01f) return otherwise;
        return Math.Abs(v.X) > Math.Abs(v.Y) ? (v.X > 0 ? Direction.Right : Direction.Left) : (v.Y > 0 ? Direction.Down : Direction.Up);
    }

    /// <summary>
    /// The way the tests and the harness play a fight to its end: stand off its line, face it, throw while it isn't
    /// charging, and ask for a battle when it is stunned (which the caller fights or settles). The player's place is the
    /// caller's to move: this only says where it would stand.
    /// </summary>
    public static NobleInput Autopilot(NobleFight fight, Vector2 player)
    {
        var d = fight.At - player;
        var facing = DirectionOf(d, Direction.Up);
        bool throwNow = fight.Phase is NoblePhase.Watching or NoblePhase.Recovering or NoblePhase.Winding;
        return new NobleInput(player, facing, throwNow, fight.Phase == NoblePhase.Stunned);
    }

    /// <summary>Where the autopilot steps the player to dodge a wind-up's line: a tile and a half aside of it, if it stands on it.</summary>
    public static Vector2 Dodge(NobleFight fight, Vector2 player)
    {
        if (fight.Phase != NoblePhase.Winding || fight.DistanceToPath(player) > StrikeReach + 0.5f) return player;
        var path = fight.ChargeTo - fight.ChargeFrom;
        var side = Vector2.Normalize(new Vector2(-path.Y, path.X));
        var a = fight.Clamp(player + side * 2.5f);
        var b = fight.Clamp(player - side * 2.5f);
        return fight.DistanceToPath(a) >= fight.DistanceToPath(b) ? a : b;
    }
}
