/// <summary>What a move told in the prototype takes in: the four shapes of plan 49's decision 4 that hit somebody.</summary>
enum LiveShape
{
    /// <summary>A short box in front of the user.</summary>
    Strike,
    /// <summary>A long band from the user through where the target stood as the move was told.</summary>
    Line,
    /// <summary>A circle on the ground where the target stood as the move was told.</summary>
    Circle,
    /// <summary>A circle round the user.</summary>
    Round
}

/// <summary>
/// A move's row on the clock (plan 49, decision 4), in centimetres and thirtieths of a second. <see cref="Of"/> is the
/// first cut of the rule that would write a row from the move's own data; <see cref="ByHand"/> says where it was wrong.
/// The numbers are ours.
/// </summary>
readonly record struct LiveRow(Move Move, LiveShape Shape, int Reach, int Half, int WindUp, int Travel, int Cooldown, bool ByHand)
{
    public string Name => Move.Data.Name;

    public static LiveRow Of(Move move)
    {
        var data = move.Data;
        bool hand = false;
        LiveShape shape;
        if (data.Target == MoveTarget.AllOthers) shape = LiveShape.Round;
        else if (data.Flags.HasFlag(MoveFlags.Contact)) shape = LiveShape.Strike;
        else if (move.Category == MoveCategory.Status || data.Accuracy == 0) shape = LiveShape.Circle;
        else shape = LiveShape.Line;
        // By hand: a bolt out of the sky falls on a spot, where the rule would send it along the ground
        if (data.Name == "Thunder") { shape = LiveShape.Circle; hand = true; }

        // How far it reaches from the user, half its width (a circle's radius), and its wind-up
        var (reach, half, windUp, travel) = shape switch
        {
            LiveShape.Strike => (120, 55, 12, 0),
            LiveShape.Line => (850, 45, 18, 10),
            LiveShape.Circle => (700, 130, 22, 10),
            _ => (0, 300, 20, 4)
        };
        // Decision 5: what would miss now and then winds up longer instead, a tick for every three points under 100
        if (data.Accuracy is > 0 and < 100) windUp += (100 - data.Accuracy) / 3;
        if (data.Priority > 0) windUp /= 2;
        // A second and a half, and a thirtieth more for every point of power; six seconds for a move that only gives a condition
        int cooldown = move.Category == MoveCategory.Status ? 180 : 45 + move.Power;
        return new LiveRow(move, shape, reach, half, windUp, travel, cooldown, hand);
    }

    public override string ToString() => $"{Name,-14} {Shape,-6} reach {Reach / 100.0:0.0} m, {(Shape is LiveShape.Strike or LiveShape.Line ? "half-width" : "radius")} {Half / 100.0:0.00} m, "
        + $"wind-up {WindUp / 30.0:0.00} s, travel {Travel / 30.0:0.00} s, cooldown {Cooldown / 30.0:0.0} s (power {Move.Power}, accuracy {(Move.Data.Accuracy == 0 ? "never misses" : Move.Data.Accuracy)}){(ByHand ? "  [row by hand]" : "")}";
}

/// <summary>A move under way or done: who told it, its shape as it was laid on the ground, and what it came to.</summary>
sealed class LiveAct
{
    public int Who;              // 1 the player's Pokémon, 2 the wild one
    public LiveRow Row;
    public int Start, Land;      // ticks: told, and landing
    public (int X, int Z) From, Dir, Spot;   // Dir in thousandths
    public int UserRadius;
    public bool HitFoe, HitTrainer, Critical, SuperEffective;
    public int Damage;
    public bool SteppedOut;      // someone it was laid under was out of it as it landed

    /// <summary>Whether a body of a radius standing at a point is in the shape.</summary>
    public bool Holds((int X, int Z) p, int radius)
    {
        switch (Row.Shape)
        {
            case LiveShape.Strike or LiveShape.Line:
                long rx = p.X - From.X, rz = p.Z - From.Z;
                long along = (rx * Dir.X + rz * Dir.Z) / 1000, across = Math.Abs(rx * Dir.Z - rz * Dir.X) / 1000;
                return along > -radius && along < UserRadius + Row.Reach + radius && across < Row.Half + radius;
            case LiveShape.Circle: return LiveProtoSim.Distance(p, Spot) < Row.Half + radius;
            default: return LiveProtoSim.Distance(p, From) < Row.Half + radius;
        }
    }
}

/// <summary>One body on the arena: the trainer (0), the player's Pokémon (1) or the wild one (2). Whole centimetres.</summary>
struct LiveBody
{
    public int X, Z, DirX, DirZ, Walked, DodgeStart, HitAt, HP, MaxHP;
    public bool Poisoned, Moving;
    public readonly (int X, int Z) At => (X, Z);
}

/// <summary>A tick as it stood at its end: all a picture needs, so any tick can be drawn without the ones after it.</summary>
sealed record LiveTick(int Tick, int Bout, LiveBody[] Bodies, int[] Ready, int DodgeReady, int StunUntil, int[] TrainerHits, int FaintedAt, int Fainted, LiveAct?[] Acts);

/// <summary>
/// Plan 49 · LB0's fight on a clock (nothing of it is in the game): the era's Chikorita, its trainer and a wild
/// Pikachu on a disc fourteen metres across, thirty ticks a second, both Pokémon and the trainer driven by a first
/// mind. GPU-free, whole numbers, and every roll on the one <see cref="BattleRandom"/>, so a seed is the whole fight.
/// The damage is <see cref="DamageCalculator"/>'s own under the modern rules; everything else of a move but its damage
/// and Poison Powder's poison is left out, since the core's way of carrying a move out is LB1's.
/// </summary>
sealed class LiveProtoSim
{
    public const int TicksPerSecond = 30, Beat = 45, ArenaRadius = 700, Level = 38;
    public const int DodgeTicks = 8, DodgeCooldown = 75, DodgeStep = 22, StunTicks = 45, StunWindow = 180, BoutPause = 75;
    public static readonly int[] Radius = { 28, 34, 20 };
    static readonly string[] Names = { "the trainer", "Chikorita", "the wild Pikachu" };
    static readonly string[][] MovesOf = { Array.Empty<string>(), new[] { "Tackle", "Razor Leaf", "Magical Leaf", "Poison Powder" }, new[] { "Quick Attack", "Thunderbolt", "Thunder", "Discharge" } };

    public readonly uint Seed;
    public readonly List<LiveTick> Ticks = new();
    public readonly List<LiveAct> Acts = new();
    public readonly List<(int Tick, string Line)> Log = new();
    public readonly LiveRow[][] Rows = new LiveRow[3][];
    public readonly Pokemon[] Team = new Pokemon[3];
    public readonly List<(int Ticks, int Winner)> Bouts = new();
    public int Dodges, WalkedOut, TrainerHits, Stuns, Hits, Beats;

    readonly BattleRandom rng;
    readonly LiveBody[] body = new LiveBody[3];
    readonly int[][] ready = { new int[4], new int[4], new int[4] };
    readonly LiveAct?[] act = new LiveAct?[3];
    readonly Mind[] mind = { new(), new(), new() };
    readonly List<int> trainerHits = new();
    int stunUntil, fainted, faintedAt = -1, bout = 1, boutStart, tick;

    /// <summary>What a body's mind holds from tick to tick.</summary>
    sealed class Mind
    {
        public int Wait, Side = 1, SideUntil, Move = -1, MoveSince, DodgeAt = -1, DodgeReady;
        public (int X, int Z) DodgeDir;
        public LiveAct? Fleeing;
    }

    public LiveProtoSim(uint seed, int ticks = 60 * TicksPerSecond)
    {
        Seed = seed;
        rng = new BattleRandom(seed);
        Team[1] = new Pokemon(PokemonDatabase.Get("Chikorita")!.Under(Ruleset.Modern), Level, 0x4C423031u, rng);
        Team[2] = new Pokemon(PokemonDatabase.Get("Pikachu")!.Under(Ruleset.Modern), Level, 0x4C423032u, rng);
        for (int who = 0; who < 3; who++)
            Rows[who] = MovesOf[who].Select(m => LiveRow.Of(new Move(MoveDatabase.Get(m)!.Under(Ruleset.Modern)))).ToArray();
        Begin();
        for (int i = 0; i < ticks; i++) Step();
    }

    void Begin()
    {
        body[0] = new LiveBody { X = -90, Z = 560, DirZ = -1000 };
        body[1] = new LiveBody { X = 0, Z = 300, DirZ = -1000, HP = Team[1].MaxHP, MaxHP = Team[1].MaxHP };
        body[2] = new LiveBody { X = 40, Z = -360, DirZ = 1000, HP = Team[2].MaxHP, MaxHP = Team[2].MaxHP };
        for (int who = 0; who < 3; who++)
        {
            body[who].DodgeStart = body[who].HitAt = -1000;
            mind[who] = new Mind { Wait = tick + 20 + who * 6 };
            Array.Fill(ready[who], 0);
            act[who] = null;
        }
        trainerHits.Clear();
        stunUntil = 0;
        fainted = 0;
        faintedAt = -1;
        boutStart = tick;
        Say($"-- bout {bout}: Chikorita (HP {body[1].HP}) against a wild Pikachu (HP {body[2].HP}), both at level {Level}");
    }

    void Say(string line) => Log.Add((tick, line));

    static long Root(long v)
    {
        long r = (long)Math.Sqrt(v);
        while (r * r > v) r--;
        while ((r + 1) * (r + 1) <= v) r++;
        return r;
    }

    public static int Distance((int X, int Z) a, (int X, int Z) b)
    {
        long dx = a.X - b.X, dz = a.Z - b.Z;
        return (int)Root(dx * dx + dz * dz);
    }

    /// <summary>The way from one point to another, in thousandths (south when they are one).</summary>
    static (int X, int Z) Way((int X, int Z) from, (int X, int Z) to)
    {
        long dx = to.X - from.X, dz = to.Z - from.Z, len = Root((dx * dx + dz * dz) * 1_000_000);
        return len == 0 ? (0, 1000) : ((int)(dx * 1_000_000 / len), (int)(dz * 1_000_000 / len));
    }

    int Roll(int sides) => rng.Roll(RollKind.AiChoice, sides);

    /// <summary>How far a Pokémon walks in a tick: 1.8 m a second, and 2.4 cm a second more for each point of base Speed.</summary>
    int Pace(int who) => who == 0 ? 9 : 6 + Team[who].Species.BaseSpeed * 8 / 100;

    void Move(int who, (int X, int Z) dir, int pace)
    {
        ref var b = ref body[who];
        int x = b.X + dir.X * pace / 1000, z = b.Z + dir.Z * pace / 1000;
        // Kept on the disc, and out of the other bodies
        int room = ArenaRadius - Radius[who];
        int d = Distance((x, z), (0, 0));
        if (d > room) (x, z) = (x * room / d, z * room / d);
        for (int other = 0; other < 3; other++)
        {
            if (other == who) continue;
            int apart = Radius[who] + Radius[other], now = Distance((x, z), body[other].At);
            if (now >= apart) continue;
            var away = Way(body[other].At, (x, z));
            x += away.X * (apart - now) / 1000;
            z += away.Z * (apart - now) / 1000;
        }
        b.Walked += Distance((x, z), b.At);
        b.Moving = x != b.X || z != b.Z;
        b.X = x;
        b.Z = z;
    }

    void Step()
    {
        tick++;
        for (int who = 0; who < 3; who++) body[who].Moving = false;
        if (faintedAt >= 0)
        {
            if (tick - faintedAt >= BoutPause) { bout++; Begin(); }
        }
        else
        {
            WalkTheTrainer();
            // The faster goes first, as it would be asked first
            foreach (int who in new[] { 2, 1 }) Think(who);
            foreach (int who in new[] { 2, 1 }) if (act[who] is { } a && a.Land == tick) Land(a);
            if (tick % Beat == 0 && faintedAt < 0) OnTheBeat();
        }
        Ticks.Add(new LiveTick(tick, bout, (LiveBody[])body.Clone(), (int[])ready[1].Clone(), mind[1].DodgeReady, stunUntil, trainerHits.ToArray(), faintedAt, fainted, (LiveAct?[])act.Clone()));
    }

    // ------------------------------------------------------------------ the minds

    /// <summary>The player's stand-in: keeps behind and beside the Pokémon, and walks out of a shape that takes them in, one time in two.</summary>
    void WalkTheTrainer()
    {
        var m = mind[0];
        if (act[2] is { } told && told.Start == tick - 9 && told.Holds(body[0].At, Radius[0]) && Roll(100) < 50)
        {
            m.Fleeing = told;
            m.DodgeDir = OutOf(told, body[0].At);
        }
        if (m.Fleeing is { } f && f.Land >= tick && f.Holds(body[0].At, Radius[0] + 6)) { Turn(0, m.DodgeDir); Move(0, m.DodgeDir, 15); return; }
        m.Fleeing = null;
        var back = Way(body[2].At, body[1].At);
        // Two metres and a half behind the Pokémon and half a one to its left, so a long shape laid at it can take the trainer in as well
        var want = (X: body[1].X + back.X * 250 / 1000 + back.Z * 50 / 1000, Z: body[1].Z + back.Z * 250 / 1000 - back.X * 50 / 1000);
        int off = Distance(want, body[0].At);
        if (off > (m.Side == 1 ? 90 : 25)) { m.Side = 0; var to = Way(body[0].At, want); Turn(0, to); Move(0, to, Math.Min(off, off > 200 ? 14 : 9)); }
        else { m.Side = 1; Turn(0, Way(body[0].At, body[2].At)); }
    }

    /// <summary>The way out of a shape from a point in it: across a band, away from a circle's middle.</summary>
    (int X, int Z) OutOf(LiveAct a, (int X, int Z) p)
    {
        if (a.Row.Shape is LiveShape.Circle) return Way(a.Spot, p);
        if (a.Row.Shape is LiveShape.Round) return Way(a.From, p);
        long side = (long)(p.X - a.From.X) * a.Dir.Z - (long)(p.Z - a.From.Z) * a.Dir.X;
        // From the very middle either side does: the roll says which
        if (Math.Abs(side) < 12_000) side = Roll(2) == 0 ? 1 : -1;
        return side > 0 ? (a.Dir.Z, -a.Dir.X) : (-a.Dir.Z, a.Dir.X);
    }

    void Turn(int who, (int X, int Z) dir) { body[who].DirX = dir.X; body[who].DirZ = dir.Z; }

    void Think(int who)
    {
        int foe = 3 - who;
        var m = mind[who];
        if (act[who] is { } mine)
        {
            // Told: it stands and winds up, and stands a third of a second more once it has landed
            if (tick < mine.Land + 10) return;
            act[who] = null;
        }
        if (who == 1 && tick < stunUntil) return;

        // A shape laid under it: seen a quarter of a second later, and dodged now and then (what lands sooner than that is never dodged)
        if (act[foe] is { } told && told.Start == tick - 8 && told.Land > tick && told.Holds(body[who].At, Radius[who]) && tick >= m.DodgeReady && Roll(100) < (who == 1 ? 45 : 35))
        {
            m.DodgeDir = OutOf(told, body[who].At);
            body[who].DodgeStart = tick;
            m.DodgeReady = tick + DodgeCooldown;
            Say($"{Names[who]} dodges {told.Row.Name}");
        }
        if (tick - body[who].DodgeStart < DodgeTicks) { Move(who, m.DodgeDir, DodgeStep); return; }

        int gap = Distance(body[who].At, body[foe].At);
        Turn(who, Way(body[who].At, body[foe].At));
        if (tick >= m.Wait)
        {
            if (m.Move < 0 || tick - m.MoveSince > 60) Choose(who, foe);
            if (m.Move >= 0)
            {
                var row = Rows[who][m.Move];
                int reach = row.Shape == LiveShape.Round ? row.Half - 40 : row.Shape == LiveShape.Strike ? Radius[who] + row.Reach - 25 : row.Reach - 80;
                if (gap - Radius[foe] < reach) { Tell(who, foe, m.Move); return; }
                Move(who, Way(body[who].At, body[foe].At), Pace(who));
                return;
            }
        }
        // Nothing to use yet: it circles the other at the distance it likes
        if (tick >= m.SideUntil) { m.Side = Roll(2) == 0 ? 1 : -1; m.SideUntil = tick + 40 + Roll(50); }
        var to = Way(body[who].At, body[foe].At);
        int likes = who == 1 ? 340 : 430;
        int inward = gap > likes + 60 ? 600 : gap < likes - 60 ? -600 : 0;
        Move(who, ((to.Z * m.Side * 800 + to.X * inward) / 1000, (-to.X * m.Side * 800 + to.Z * inward) / 1000), Pace(who) * 7 / 10);
    }

    /// <summary>The move off cooldown that would do the most, by the damage formula's own number and a spread of a roll.</summary>
    void Choose(int who, int foe)
    {
        var m = mind[who];
        m.Move = -1;
        int best = 0;
        for (int i = 0; i < Rows[who].Length; i++)
        {
            if (ready[who][i] > tick) continue;
            var row = Rows[who][i];
            int worth = row.Move.Category == MoveCategory.Status ? (body[foe].Poisoned ? 0 : 30)
                : DamageCalculator.Calculate(On(who), On(foe), row.Move, rng, spread: false, rules: Ruleset.Modern, noCrit: true, noVariance: true).Damage;
            // What takes longer to land is worth a little less
            int score = worth * (70 + Roll(60)) / (20 + row.WindUp + row.Travel);
            if (worth > 0 && score >= best) { best = score; m.Move = i; }
        }
        m.MoveSince = tick;
    }

    Battler On(int who) => new(who == 1 ? BattleSide.Player : BattleSide.Enemy, 0) { Pokemon = Team[who] };

    void Tell(int who, int foe, int move)
    {
        var row = Rows[who][move];
        var a = new LiveAct
        {
            Who = who, Row = row, Start = tick, Land = tick + row.WindUp + row.Travel, From = body[who].At, Dir = Way(body[who].At, body[foe].At),
            Spot = row.Shape == LiveShape.Round ? body[who].At : body[foe].At, UserRadius = Radius[who]
        };
        if (row.Shape == LiveShape.Strike) a.Spot = (a.From.X + a.Dir.X * (Radius[who] + row.Reach * 2 / 3) / 1000, a.From.Z + a.Dir.Z * (Radius[who] + row.Reach * 2 / 3) / 1000);
        act[who] = a;
        Acts.Add(a);
        ready[who][move] = a.Land + row.Cooldown;
        mind[who].Move = -1;
        mind[who].Wait = a.Land + 14 + Roll(22);
        Say($"{Names[who]} winds up {row.Name} ({row.Shape.ToString().ToLowerInvariant()}, lands in {(row.WindUp + row.Travel) / 30.0:0.00} s)");
    }

    // ------------------------------------------------------------------ what lands

    void Land(LiveAct a)
    {
        int who = a.Who, foe = 3 - who;
        bool safe = tick - body[foe].DodgeStart < DodgeTicks;
        if (a.Holds(body[foe].At, Radius[foe]) && !safe)
        {
            a.HitFoe = true;
            Hits++;
            body[foe].HitAt = tick;
            if (a.Row.Move.Category == MoveCategory.Status)
            {
                body[foe].Poisoned = true;
                Say($"{a.Row.Name} lands: {Names[foe]} was poisoned");
            }
            else
            {
                var hit = DamageCalculator.Calculate(On(who), On(foe), a.Row.Move, rng, spread: false, rules: Ruleset.Modern);
                a.Damage = hit.Damage;
                a.Critical = hit.IsCritical;
                a.SuperEffective = hit.IsSuperEffective;
                body[foe].HP = Math.Max(0, body[foe].HP - hit.Damage);
                Say($"{a.Row.Name} lands: {Names[foe]} loses {hit.Damage} (HP {body[foe].HP}/{body[foe].MaxHP}){(hit.IsCritical ? ", a critical hit" : "")}{(hit.IsSuperEffective ? ", super effective" : hit.IsNotVeryEffective ? ", not very effective" : "")}");
            }
        }
        else
        {
            a.SteppedOut = true;
            bool dodged = tick - body[foe].DodgeStart < a.Row.WindUp + a.Row.Travel;
            if (dodged) Dodges++;
            else WalkedOut++;
            Say($"{a.Row.Name} lands on nothing: {Names[foe]} {(dodged ? "had dodged" : "had walked out of it")}");
        }
        // The trainer is in a wild Pokémon's way as well (decision 7), and is never hurt by it
        if (who == 2 && a.Holds(body[0].At, Radius[0]))
        {
            a.HitTrainer = true;
            TrainerHits++;
            body[0].HitAt = tick;
            trainerHits.RemoveAll(t => tick - t > StunWindow);
            trainerHits.Add(tick);
            Say($"{a.Row.Name} takes in the trainer ({trainerHits.Count} in {StunWindow / TicksPerSecond} s)");
            if (trainerHits.Count >= 3)
            {
                Stuns++;
                trainerHits.Clear();
                stunUntil = tick + StunTicks;
                Say($"the third: Chikorita is stunned for {StunTicks / 30.0:0.0} s");
            }
        }
        if (body[foe].HP <= 0) Faint(foe);
    }

    void OnTheBeat()
    {
        Beats++;
        var bitten = new List<string>();
        for (int who = 1; who < 3; who++)
        {
            if (!body[who].Poisoned || body[who].HP <= 0) continue;
            int bite = Math.Max(1, body[who].MaxHP / 8);
            body[who].HP = Math.Max(0, body[who].HP - bite);
            bitten.Add($"{Names[who]} is hurt by poison, {bite} (HP {body[who].HP}/{body[who].MaxHP})");
        }
        Say($"beat {tick / Beat}{(bitten.Count > 0 ? ": " + string.Join("; ", bitten) : "")}");
        for (int who = 1; who < 3; who++) if (body[who].HP <= 0 && faintedAt < 0) Faint(who);
    }

    void Faint(int who)
    {
        if (faintedAt >= 0) return;
        fainted = who;
        faintedAt = tick;
        Bouts.Add((tick - boutStart, 3 - who));
        Say($"{Names[who]} fainted, {(tick - boutStart) / 30.0:0.0} s into the bout");
    }

    // ------------------------------------------------------------------ the run told

    /// <summary>The whole run as text: a line for every tick with where everyone stands, and the log's lines under the tick they came at.</summary>
    public string Tell()
    {
        var text = new System.Text.StringBuilder();
        int line = 0;
        while (line < Log.Count && Log[line].Tick == 0) text.Append("           ").Append(Log[line++].Line).Append('\n');
        foreach (var t in Ticks)
        {
            var b = t.Bodies;
            text.Append($"{t.Tick,5} {t.Tick / 30.0,6:0.00}s  trainer {b[0].X,5},{b[0].Z,5}  Chikorita {b[1].X,5},{b[1].Z,5} HP {b[1].HP,3}  Pikachu {b[2].X,5},{b[2].Z,5} HP {b[2].HP,3}  apart {Distance(b[1].At, b[2].At),4}");
            for (int who = 1; who < 3; who++)
                if (t.Acts[who] is { } a)
                    text.Append($"  {(who == 1 ? "C" : "P")}:{a.Row.Name} {(t.Tick < a.Start + a.Row.WindUp ? $"winding {t.Tick - a.Start}/{a.Row.WindUp}" : t.Tick < a.Land ? "on its way" : "landed")}");
            text.Append('\n');
            while (line < Log.Count && Log[line].Tick == t.Tick) text.Append("           * ").Append(Log[line++].Line).Append('\n');
        }
        return text.ToString();
    }
}
