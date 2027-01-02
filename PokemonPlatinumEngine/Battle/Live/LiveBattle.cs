using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>A move under way: whose, its shape as it was laid on the ground, and the tick it lands.</summary>
public sealed class LiveAct
{
    public required Place Who { get; init; }
    public required Pokemon User { get; init; }
    public required Move Move { get; init; }

    /// <summary>The move's slot of its user's; −1 for Struggle.</summary>
    public required int Slot { get; init; }

    /// <summary>The move of its user's that came to this one (Metronome), and what it multiplies its damage by in tenths.</summary>
    public Move? Caller { get; init; }
    public int Tenths { get; init; } = 10;

    /// <summary>It is told at full force, from its side's gauge (plan 49 · LB5).</summary>
    public bool Force { get; init; }

    /// <summary>Its shape as laid: its width is its user's accuracy's and its target's evasion's by then, its wind-up what hastens or holds it up.</summary>
    public required LiveMove Shape { get; init; }

    /// <summary>Where it was told from (a strike's, a line's and a ring's middle), the way it goes, and the spot a circle is round.</summary>
    public required LivePoint From { get; init; }
    public required LivePoint Way { get; set; }
    public required LivePoint Spot { get; set; }
    public required int UserRadius { get; init; }
    public required int Told { get; init; }

    /// <summary>The tick until which its shape goes after its target: the one it was told at, the one it is ready at, or the one it lands at.</summary>
    public required int AimsUntil { get; init; }

    public int LandsAt => Told + Shape.Gathers + Shape.WindUp + Shape.Travel;

    /// <summary>Whether a body standing at a point has any of itself in the shape.</summary>
    public bool Holds(LivePoint at, int radius)
    {
        switch (Shape.Shape)
        {
            case LiveShape.Strike or LiveShape.Line:
                var off = at - From;
                long along = ((long)off.X * Way.X + (long)off.Z * Way.Z) / 1000, across = Math.Abs((long)off.X * Way.Z - (long)off.Z * Way.X) / 1000;
                return along > -radius && along < UserRadius + Shape.Reach + radius && across < Shape.Half + radius;
            case LiveShape.Circle: return at.DistanceTo(Spot) < Shape.Half + radius;
            case LiveShape.Round: return at.DistanceTo(From) < Shape.Half + radius;
            default: return false;
        }
    }

    /// <summary>How far a body must go by <see cref="WayOut"/> to have nothing of itself in the shape; none for one that is out of it.</summary>
    internal int Within(LivePoint at, int radius)
    {
        if (!Holds(at, radius)) return 0;
        if (Shape.Shape == LiveShape.Circle) return Shape.Half + radius - at.DistanceTo(Spot);
        if (Shape.Shape == LiveShape.Round) return Shape.Half + radius - at.DistanceTo(From);
        var off = at - From;
        return Shape.Half + radius - (int)(Math.Abs((long)off.X * Way.Z - (long)off.Z * Way.X) / 1000);
    }

    /// <summary>The shortest way out of the shape from a point in it: across a band, away from a circle's middle.</summary>
    public LivePoint WayOut(LivePoint at)
    {
        if (Shape.Shape == LiveShape.Circle) return Spot.WayTo(at, new(Way.Z, -Way.X));
        if (Shape.Shape == LiveShape.Round) return From.WayTo(at, Way);
        var off = at - From;
        return (long)off.X * Way.Z - (long)off.Z * Way.X >= 0 ? new(Way.Z, -Way.X) : new(-Way.Z, Way.X);
    }
}

/// <summary>Someone on the arena: where they stand, the way they look, and, for a Pokémon, what it is in the middle of.</summary>
public sealed class LiveBody
{
    public LivePoint At { get; internal set; }

    /// <summary>The way they look, a thousand long.</summary>
    public LivePoint Facing { get; internal set; }

    /// <summary>The circle they are, in centimetres.</summary>
    public int Radius { get; internal set; }

    /// <summary>The move it is winding up or has on its way.</summary>
    public LiveAct? Act { get; internal set; }

    /// <summary>The move it was told and is walking into reach of: its slot from 1, 0 for none.</summary>
    public int Ordered { get; internal set; }

    /// <summary>The ticks until which it stands (after a move, a flinch, a stun), side-steps, and may not side-step or be called back again.</summary>
    public int HeldUntil { get; internal set; }
    public int DodgesUntil { get; internal set; }
    public int DodgeReady { get; internal set; }
    public int SwitchReady { get; internal set; }

    /// <summary>The member called for while the one out goes back into its ball, by position, and the tick it is gone; −1 for none.</summary>
    public int Calling { get; internal set; } = -1;

    internal int OrderedAt, CalledAt, DownSince = -1;
    internal LivePower OrderedPower;
    internal LivePoint DodgeWay;
    internal Pokemon? Out;
    internal (LivePoint, LivePoint, bool) Told;
}

/// <summary>
/// A battle in real time (plan 49 · LB1): a driver of its own, on a clock of thirty ticks a second, over the core's
/// battlers and its one way of carrying out a move. It keeps the clock, where everyone stands on the arena, the shapes
/// moves are laid in, their cooldowns, side-steps and switches; when a move lands, whoever stands in its shape is handed
/// to <see cref="BattleCore.LiveUse"/>, so every effect, ability and item runs as it does in a turn. What the core counts
/// in turns goes by seconds, each rule its own (<see cref="LiveTimes"/>): there is no turn and no beat they share.
/// <para>
/// No GPU, no clock but its ticks, no chance but the battle's own generator, whole numbers only: a seed and each tick's
/// <see cref="LiveInput"/> are the whole battle (<see cref="LiveRecord"/>). It changes the Pokémon it is handed, at once,
/// as the core does; whoever shows it hands it copies and plays its log.
/// </para>
/// </summary>
public sealed partial class LiveBattle
{
    public static readonly Place Mine = new(BattleSide.Player, 0), Foe = new(BattleSide.Enemy, 0);

    /// <summary>The rules, whose log is the battle's, the clock's own events among it.</summary>
    public BattleCore Core { get; }
    public LiveArena Arena { get; }
    public LiveTimes Times { get; }

    /// <summary>The ticks played.</summary>
    public int Tick { get; private set; }
    public bool IsOver => Core.Result != BattleResult.None;

    public LiveBody Trainer { get; } = new() { Radius = 28 };
    public LiveBody MyBody { get; } = new();
    public LiveBody FoeBody { get; } = new();
    public LiveBody BodyOf(Place place) => place.Side == BattleSide.Player ? MyBody : FoeBody;

    /// <summary>The foe is held in sight, as the battle begins.</summary>
    public bool Locked { get; private set; } = true;

    /// <summary>What refused the last thing from the bag or the last try at running, as a line; null when nothing did.</summary>
    public string? Refusal { get; private set; }

    /// <summary>When the trainer's hands are free again.</summary>
    public int HandsFreeAt { get; private set; }

    /// <summary>The ticks since either of the two that stand against each other last lost any HP, or came in.</summary>
    public int Quiet => Tick - quietSince;

    private int quietSince;
    private (Pokemon? Mine, Pokemon? Foe, int MineHad, int FoeHad) stood;

    public LiveRecord Record => new(seed, inputs.ToList());

    private readonly uint seed;
    private readonly ILiveMind? mind;
    private readonly List<LiveInput> inputs = new();
    private readonly List<int> trainerHits = new();

    /// <summary>The tick each move of each Pokémon is back at: a Pokémon called back keeps its own, running on.</summary>
    private readonly Dictionary<Pokemon, int[]> ready = new(ReferenceEqualityComparer.Instance);

    /// <summary>Whoever is drowsy, asleep as the rules have it: their cooldowns are longer until they wake.</summary>
    private readonly HashSet<Pokemon> drowsy = new(ReferenceEqualityComparer.Instance);

    /// <summary>When each thing that goes by a rule's time comes to it next, whose it was and how much of it there was when last looked at.</summary>
    private readonly Dictionary<(Timed, Place), (int At, object? Whose, int Count)> timers = new();

    /// <summary>A battle begun: its opening is told and everyone stands in their place. <paramref name="setup"/>'s generator must be a <see cref="BattleRandom"/>; without a <paramref name="mind"/> the other side stands still.</summary>
    public LiveBattle(CoreSetup setup, LiveArena? arena = null, ILiveMind? mind = null, LiveTimes? times = null)
    {
        seed = (setup.Random as BattleRandom ?? throw new ArgumentException("A battle on the clock is given its generator: its seed is half its record")).State;
        Core = new BattleCore(setup);
        Arena = arena ?? LiveArena.Plain;
        Times = times ?? LiveTimes.Default;
        this.mind = mind;

        // The player's end of the arena is +Z: the Pokémon seven metres apart in the middle, the trainer behind theirs
        Put(Trainer, new(-90, Arena.Radius * 4 / 5), new(0, -1000));
        Put(MyBody, new(0, Arena.Radius * 3 / 7), new(0, -1000));
        Put(FoeBody, new(0, -Arena.Radius * 3 / 7), new(0, 1000));
        Core.OpenLive(Times);
        foreach (var place in new[] { Mine, Foe }) if (Core.LiveHasAGauge(place.Side)) gauges[(int)place.Side] = new LiveGauge();
        SeeWhatBecame();
        if (Core.Conditions.Surprised && Core.Rules.BackStrikes) FoeBody.HeldUntil = LiveTimes.OffGuard;
        KeepTheTimers();
        SeeWhetherTheyCanHurt();
        TellWhereTheyStand(always: true);
    }

    private void Put(LiveBody body, LivePoint at, LivePoint facing)
    {
        body.At = Arena.Within(at, body.Radius);
        body.Facing = facing;
    }

    /// <summary>Plays a record through on a battle just begun between the same teams, from the same seed.</summary>
    public void Play(LiveRecord record)
    {
        if (Tick != 0 || seed != record.Seed) throw new ArgumentException("A replay starts from the record's own seed, on a battle just begun");
        foreach (var input in record.Ticks) Step(input);
    }

    /// <summary>
    /// A tick: what the player does and what the other side's mind does, everyone's steps, what lands, what comes to its
    /// time, and whoever comes in for the fallen. Nothing happens once the battle is over.
    /// </summary>
    public void Step(LiveInput input = default)
    {
        if (IsOver) return;
        inputs.Add(input);
        Core.AtTick(++Tick);

        if (input.Target) Locked = !Locked;
        Arm(input);
        WalkTheTrainer(input);
        UseTheHands(input);
        if (!IsOver)
        {
            var order = mind?.Think(this) ?? default;
            Hear(Mine, new(default, input.Move, input.Dodge ? DodgeOf(input) : null, input.Switch));
            Hear(Foe, order);
            // Whoever is quicker goes first, the player's between equals: nothing is rolled for it
            var places = Core.At(Foe).IsActive && Core.At(Mine).IsActive && Core.EffectiveSpeed(Core.At(Foe)) > Core.EffectiveSpeed(Core.At(Mine)) ? new[] { Foe, Mine } : new[] { Mine, Foe };
            foreach (var place in places) Move(place, place == Mine ? Beside() : order.Walk);
            foreach (var place in places) if (!IsOver) CallBack(place);
            if (order.Flee && !IsOver) RunOff();
            foreach (var place in places) if (!IsOver && BodyOf(place).Act is { } aims) Aim(aims);
            foreach (var place in places) if (!IsOver && BodyOf(place).Act is { } act && act.LandsAt <= Tick) Land(act);
        }
        if (!IsOver) RunTheTimers();
        if (!IsOver) FillThePlaces();
        if (!IsOver) DrainTheGauges();
        if (!IsOver) SeeWhetherTheyCanHurt();
        if (!IsOver) TellWhereTheyStand(always: false);
    }

    /// <summary>
    /// No PP runs out here to end what neither side can win, so two that can do nothing to one another struggle, as they
    /// would in turns once theirs had: when nobody has lost any HP for <see cref="LiveTimes.Deadlock"/>, and from then on
    /// until one of the two is another or finds an attack that works. A newcomer begins the count again only if one of the
    /// pair it makes can hurt the other, or a trainer who keeps swapping would keep such a battle from ever ending.
    /// </summary>
    private void SeeWhetherTheyCanHurt()
    {
        var (mine, foe) = (Core.At(Mine).Pokemon, Core.At(Foe).Pokemon);
        if (stood.Mine?.CurrentHP < stood.MineHad || stood.Foe?.CurrentHP < stood.FoeHad) quietSince = Tick;
        // While a place is empty, one going and the next not yet there, the two that stood are still the ones remembered
        if (!Core.At(Mine).IsActive || !Core.At(Foe).IsActive)
        {
            stood = (stood.Mine, stood.Foe, stood.Mine?.CurrentHP ?? 0, stood.Foe?.CurrentHP ?? 0);
            Core.LiveDeadlock(false);
            return;
        }
        bool same = mine == stood.Mine && foe == stood.Foe;
        if (!same && (Core.LiveTouches(Mine) || Core.LiveTouches(Foe))) quietSince = Tick;
        stood = (mine, foe, mine!.CurrentHP, foe!.CurrentHP);
        Core.LiveDeadlock(Quiet > LiveTimes.Deadlock || same && Core.IsDeadlocked);
    }

    // ---------------------------------------------------------------- what is asked

    /// <summary>The tick a Pokémon's move is back at (its slot from nought).</summary>
    public int ReadyAt(Pokemon pokemon, int slot) => ready.TryGetValue(pokemon, out var at) && slot >= 0 && slot < at.Length ? at[slot] : 0;

    /// <summary>Why the Pokémon in a place can't be told one of its moves now; the slot from nought, −1 for Struggle.</summary>
    public LiveRefusal WhyNot(Place place, int slot)
    {
        var b = Core.At(place);
        if (!b.IsActive) return LiveRefusal.Down;
        if (Core.LiveRefusalOf(place, MoveOf(b.Pokemon!, slot)) is not LiveRefusal.None and var refused) return refused;
        var body = BodyOf(place);
        if (body.Act != null || Tick < body.HeldUntil || Tick < body.DodgesUntil || body.Calling >= 0) return LiveRefusal.Busy;
        // Held to a move it goes on with it at once: that is what being held is
        return !b.IsHeldToItsMove && ReadyAt(b.Pokemon!, slot) > Tick ? LiveRefusal.Cooldown : LiveRefusal.None;
    }

    /// <summary>Whether whatever the Pokémon in a place is told, it struggles: nothing of its own is left it by the rules, or neither of the two can hurt the other.</summary>
    public bool Struggles(Place place) => Core.LiveRefusalOf(place, new Move(BattleCore.StruggleData)) == LiveRefusal.None;

    /// <summary>A move of a Pokémon's on the clock, its row of the table, before anyone's accuracy and evasion. One that isn't meant for the foe as its user makes it needs nobody anywhere (a Curse of anyone's but a Ghost's).</summary>
    public LiveMove ShapeOf(Place place, Move move)
    {
        var row = LiveMoves.For(move.Data);
        return row.Shape == LiveShape.Self || Core.LiveIsAimed(place, move) ? row : row with { Shape = LiveShape.Self, Reach = 0, Half = 0, Travel = 0, Follows = false, Carries = false };
    }

    private static Move MoveOf(Pokemon pokemon, int slot) => slot >= 0 && slot < pokemon.Moves.Count ? pokemon.Moves[slot] : new Move(BattleCore.StruggleData);

    private static Place Across(Place place) => place == Mine ? Foe : Mine;

    // ---------------------------------------------------------------- the trainer

    private void WalkTheTrainer(LiveInput input)
    {
        int tilt = Math.Min(100, (int)LivePoint.Root(input.StickX * input.StickX + input.StickZ * input.StickZ));
        if (tilt < 20) return;
        Trainer.Facing = default(LivePoint).WayTo(new(input.StickX, input.StickZ), Trainer.Facing);
        // Four and a half metres a second at the stick's full tilt
        Shift(Trainer, Trainer.Facing, 15 * tilt / 100);
    }

    private void UseTheHands(LiveInput input)
    {
        if (input.Item == null && !input.Run && !input.Calm) return;
        Refusal = null;
        bool busy = Tick < HandsFreeAt || !Core.At(Mine).IsActive || MyBody.Calling >= 0;
        if (!busy) Refusal = Core.LiveAct(input.Run ? BattleChoice.Run(Mine) : input.Calm ? BattleChoice.Calm(Mine) : BattleChoice.UseItem(Mine, input.Item!, input.ItemOn - 1));
        if (busy || Refusal != null)
        {
            // What came to nothing is kept out of the record: whoever plays it again has no run to refuse it by (a Nuzlocke's ball)
            inputs[^1] = input with { Item = null, ItemOn = 0, Run = false, Calm = false };
            return;
        }
        HandsFreeAt = Tick + LiveTimes.HandsFull;
        SeeWhatBecame();
    }

    /// <summary>Where the player's Pokémon keeps with nothing told: two metres before its trainer, toward the foe.</summary>
    private LivePoint Beside()
    {
        var want = Trainer.At.Along(Trainer.At.WayTo(FoeBody.At, Trainer.Facing), 200);
        return MyBody.At.DistanceTo(want) > 60 ? MyBody.At.WayTo(want, default) : default;
    }

    private LivePoint DodgeOf(LiveInput input) => input.StickX != 0 || input.StickZ != 0 ? default(LivePoint).WayTo(new(input.StickX, input.StickZ), MyBody.Facing)
        : FoeBody.Act is { } coming && coming.Holds(MyBody.At, MyBody.Radius) ? coming.WayOut(MyBody.At)
        : new(MyBody.Facing.Z, -MyBody.Facing.X);

    // ---------------------------------------------------------------- the Pokémon

    /// <summary>What a Pokémon is told this tick is taken up, if it can be.</summary>
    private void Hear(Place place, LiveOrder order)
    {
        var b = Core.At(place);
        var body = BodyOf(place);
        // With nobody standing there a member called is who comes in next (FillThePlaces)
        if (order.Switch > 0 && !b.IsActive && Core.CanSendIn(b, order.Switch - 1)) body.Calling = order.Switch - 1;
        if (!b.IsActive || body.Calling >= 0) return;

        if (order.Switch > 0 && Tick >= body.SwitchReady && Core.WhyNot(BattleChoice.Switch(place, order.Switch - 1)) == null)
        {
            Break(place);
            body.Ordered = 0;
            body.Calling = order.Switch - 1;
            body.CalledAt = Tick;
            return;
        }
        if (order.Dodge is { } way && way != default && body.Act == null && Tick >= body.HeldUntil && Tick >= body.DodgeReady && !IsFrozen(b) && !IsDrowsy(b))
        {
            body.DodgeWay = way;
            body.DodgesUntil = Tick + LiveTimes.Dodge;
            body.DodgeReady = Tick + LiveTimes.DodgeAgain;
        }
        // A move told while it is busy is kept, and begun when it can be, unless its time runs out first
        if (order.Move > 0)
        {
            body.Ordered = order.Move;
            body.OrderedAt = Tick;
            body.OrderedPower = order.Power;
        }
    }

    /// <summary>A frozen Pokémon doesn't walk or side-step at all, and uses only what thaws it, from where it stands.</summary>
    private static bool IsFrozen(Battler b) => b.Pokemon!.Status == StatusCondition.Freeze;

    /// <summary>What sleep is here (decision 8): slower, its cooldowns longer, no side-step, until its time is up or a hit wakes it.</summary>
    private static bool IsDrowsy(Battler b) => b.Pokemon!.Status == StatusCondition.Sleep;

    /// <summary>A Pokémon's tick on its feet: a side-step, the way to the reach of the move it was told, or where it would walk by itself.</summary>
    private void Move(Place place, LivePoint walk)
    {
        var b = Core.At(place);
        var body = BodyOf(place);
        if (!b.IsActive) return;
        if (Tick < body.DodgesUntil)
        {
            Shift(body, body.DodgeWay, 22);
            return;
        }
        if (body.Act != null || body.Calling >= 0 || Tick < body.HeldUntil) return;

        var foe = Across(place);
        bool held = Core.At(foe).IsActive && (place != Mine || Locked);
        var toFoe = body.At.WayTo(BodyOf(foe).At, body.Facing);
        bool stuck = IsFrozen(b);
        // (what a frozen Pokémon tells goes the foe's way all the same)
        if (held && (!stuck || body.Ordered > 0)) body.Facing = toFoe;
        int pace = Pace(b);
        if (body.Ordered > 0)
        {
            int slot = SlotTold(b, body.Ordered);
            var refused = WhyNot(place, slot);
            if (refused != LiveRefusal.None || Tick - body.OrderedAt > LiveTimes.OrderLapses) body.Ordered = 0;
            else
            {
                var move = MoveOf(b.Pokemon!, slot);
                var shape = ShapeOf(place, move);
                int near = shape.From(body.Radius, BodyOf(foe).Radius), gap = body.At.DistanceTo(BodyOf(foe).At);
                if (!held || stuck || gap <= near) Tell(place, slot, move, shape, held);
                else Shift(body, toFoe, Math.Min(pace, gap - near + 1));
                return;
            }
        }
        if (walk == default || stuck) return;
        if (!held) body.Facing = walk;
        Shift(body, walk, pace);
    }

    /// <summary>The slot a move told names: its own, or Struggle's once nothing of its own is left it by the rules.</summary>
    private int SlotTold(Battler b, int told) =>
        told - 1 < b.Pokemon!.Moves.Count && !Struggles(b.Place) ? told - 1 : -1;

    /// <summary>
    /// How far a Pokémon walks in a tick: 1.8 metres a second and 2.4 centimetres a second more for each point of base
    /// Speed, times what the battle has made of its Speed (stages, paralysis, a tailwind), from a half to twice. In a Trick
    /// Room each walks at the other's pace; the drowsy are slower than either.
    /// </summary>
    private int Pace(Battler b)
    {
        var walker = b;
        if (Core.Field.TrickRoom && Core.At(Across(b.Place)) is { IsActive: true } other) b = other;
        int plain = 600 + b.Pokemon!.Species.BaseSpeed * 8, share = Math.Clamp(Core.EffectiveSpeed(b) * 1000 / Math.Max(1, b.Pokemon.Speed), 500, 2000);
        if (IsDrowsy(walker)) share = share * LiveNumbers.DrowsyPace / 100;
        return Math.Max(1, (int)((long)plain * share / 100_000));
    }

    internal int PaceOf(Place place) => Pace(Core.At(place));

    private void Shift(LiveBody body, LivePoint way, int by)
    {
        var at = Arena.Within(body.At.Along(way, by), body.Radius);
        // Nobody walks through anybody
        foreach (var other in new[] { Trainer, MyBody, FoeBody })
        {
            if (other == body || other != Trainer && !Core.At(other == MyBody ? Mine : Foe).IsActive) continue;
            int apart = body.Radius + other.Radius;
            if (at.DistanceTo(other.At) < apart) at = other.At.Along(other.At.WayTo(at, new(-way.X, -way.Z)), apart);
        }
        body.At = Arena.Within(at, body.Radius);
    }

    // ---------------------------------------------------------------- moves

    /// <summary>
    /// A move is told: its shape is laid on the ground, and there it will land. One that gets ready first does so now, its
    /// shape following the foe meanwhile; one that can't miss follows until it lands; one that comes to another (Metronome)
    /// is the other from here on.
    /// </summary>
    private void Tell(Place place, int slot, Move move, LiveMove shape, bool held)
    {
        var body = BodyOf(place);
        var user = Core.At(place).Pokemon!;
        body.Ordered = 0;

        // Someone else's Pokémon may not do as it is told, and a locked heart may break loose
        var asked = move;
        if (place == Mine && Core.LiveIgnores(place, ref move, m => WhyNot(place, user.Moves.IndexOf(m)) == LiveRefusal.None))
        {
            body.HeldUntil = Tick + LiveTimes.Seized;
            SeeWhatBecame();
            return;
        }
        if (move != asked) slot = user.Moves.IndexOf(move);
        // What was armed for it is taken from the gauge: a Mega Evolution comes first, and then the move
        if (Spend(place, user, move, place == Mine ? Armed : body.OrderedPower) is not { } power) return;
        if (move != asked || power == LivePower.Mega) shape = ShapeOf(place, move);

        Move? caller = null;
        int tenths = 10;
        // (a Metronome may come to a Nature Power, which comes to another again)
        while (BattleCore.LiveCalls(move.Data))
        {
            if (Core.LiveCall(place, move, BodyOf(Across(place)).Act?.Move) is not { } called)
            {
                body.HeldUntil = Tick + LiveTimes.Recovers;
                PutAway(place, user, slot, shape.Cooldown);
                return;
            }
            var before = shape;
            (caller, move, tenths) = (caller ?? move, new Move(called.Move), called.Tenths);
            shape = ShapeOf(place, move);
            // Nobody walked up to the foe for it, so a strike goes as far as it must
            if (shape.Shape == LiveShape.Strike) shape = shape with { Reach = Math.Max(shape.Reach, body.At.DistanceTo(BodyOf(Across(place)).At)), Carries = true };
            shape = shape with { WindUp = before.WindUp + shape.WindUp, Cooldown = Math.Max(before.Cooldown, shape.Cooldown) };
        }

        // Accuracy and evasion are the shape's width (decision 5), and what can't miss goes after its target
        if (shape.Shape != LiveShape.Self)
        {
            var (width, sure) = Core.LiveAimOf(place, move, BodyOf(Across(place)).Act != null);
            shape = shape with { Half = shape.Half * width / 100, Follows = shape.Follows || sure };
        }
        shape = shape with { WindUp = Math.Max(1, shape.WindUp * Core.LiveHaste(place, caller ?? move) / 100) };

        // Confusion sends it off to one side of where it was meant to go, and there it stays
        var way = body.Facing;
        int off = held ? body.At.DistanceTo(BodyOf(Across(place)).At) : shape.Reach / 2;
        int astray = shape.Shape is LiveShape.Strike or LiveShape.Line or LiveShape.Circle ? Core.LiveStrays(place) : 0;
        if (astray != 0) way = body.Facing = new((way.X * LiveNumbers.StrayCosine - way.Z * LiveNumbers.StraySine * astray) / 1000, (way.X * LiveNumbers.StraySine * astray + way.Z * LiveNumbers.StrayCosine) / 1000);

        if (!Core.LiveGathers(place, move)) shape = shape with { Gathers = 0 };
        var act = new LiveAct
        {
            Who = place, User = user, Move = move, Slot = slot, Caller = caller, Tenths = tenths, Force = power == LivePower.Force, Shape = shape, From = body.At, Way = way, UserRadius = body.Radius, Told = Tick,
            Spot = shape.Shape != LiveShape.Circle ? body.At : body.At.Along(way, Math.Min(off, shape.Reach)),
            AimsUntil = !held || astray != 0 || shape.Shape is LiveShape.Self or LiveShape.Round ? Tick
                : shape.Follows ? Tick + shape.Gathers + shape.WindUp + shape.Travel : Tick + shape.Gathers
        };
        body.Act = act;
        Core.Note(new WindingUp(place, move.Data.Name, move.Type, shape.Shape, act.Spot.X, act.Spot.Z, act.Way.X, act.Way.Z, shape.Reach, shape.Half, shape.WindUp, shape.Travel, shape.Gathers, act.AimsUntil == act.LandsAt && shape.Follows));
        SeeWhatBecame();
    }

    /// <summary>A shape that still goes after its target is brought to where it stands now, as far as the move reaches.</summary>
    private void Aim(LiveAct act)
    {
        if (act.AimsUntil <= act.Told || Tick > act.AimsUntil) return;
        var body = BodyOf(act.Who);
        if (Core.At(Across(act.Who)).IsActive)
        {
            var target = BodyOf(Across(act.Who)).At;
            act.Way = body.Facing = act.From.WayTo(target, act.Way);
            if (act.Shape.Shape == LiveShape.Circle) act.Spot = act.From.Along(act.Way, Math.Min(act.Shape.Reach, act.From.DistanceTo(target)));
        }
        if (Tick == act.AimsUntil && Tick < act.LandsAt) Core.Note(new Laid(act.Who, act.Spot.X, act.Spot.Z, act.Way.X, act.Way.Z));
    }

    private void Land(LiveAct act)
    {
        var body = BodyOf(act.Who);
        var other = Across(act.Who);
        var theirs = BodyOf(other);
        body.Act = null;
        body.HeldUntil = Tick + LiveTimes.Recovers;

        bool aimed = act.Shape.Shape != LiveShape.Self, there = Core.At(other).IsActive;
        // Whoever is up in the air or underground is under no shape but a move's that goes there after them
        bool under = aimed && there && act.Holds(theirs.At, theirs.Radius) && !Core.LiveIsAway(other, act.Move), stepping = Tick < theirs.DodgesUntil;
        bool reaches = under && !stepping;
        // The trainer is in a wild Pokémon's way as well (decision 7), and never comes to harm by it
        bool trainer = aimed && act.Who == Foe && !Core.IsTrainerBattle && act.Holds(Trainer.At, Trainer.Radius);
        Core.Note(new Landed(act.Who, act.Move.Data.Name, reaches, trainer));
        if (aimed && there && !reaches) Core.Note(new Dodged(other, act.Move.Data.Name, theirs.DodgesUntil > act.Told));
        PutAway(act.Who, act.User, act.Slot, act.Shape.Cooldown * (100 + (aimed ? Core.LivePressure(other) * LiveNumbers.PressureShare : 0)) / 100);
        if (trainer) StrikeTheTrainer();
        if (act.Shape.Carries) Carry(act);
        // Meant for somebody and nobody stands there any more, it is only spent, whatever its shape (a Psych Up looks at the foe)
        if (there || !Core.LiveIsAimed(act.Who, act.Move))
        {
            // (what a Mega has drained of the gauge since it was told may have left too little)
            bool forced = act.Force && GaugeOf(act.Who) is { } gauge && gauge.Filled >= LiveNumbers.GaugeOfAForce;
            if (forced) KeepTheTimers();
            var before = forced ? new Dictionary<(Timed, Place), (int At, object? Whose, int Count)>(timers) : null;
            var gave = Core.LiveUse(act.Who, act.Move, reaches || !aimed, theirs.Act?.Move, act.Told, act.Caller, act.Tenths, forced);
            Pay(act, gave, forced, lengthened: before != null && Lengthen(before));
        }
        else Core.LiveSpent(act.Who);
        SeeWhatBecame();
    }

    /// <summary>Its user goes with a move that carries it: to the circle, or down the band as far as whoever is in its way.</summary>
    private void Carry(LiveAct act)
    {
        var body = BodyOf(act.Who);
        var goal = act.Shape.Shape == LiveShape.Circle ? act.Spot : act.From.Along(act.Way, act.Shape.Reach);
        int far = body.At.DistanceTo(goal);
        var way = body.At.WayTo(goal, act.Way);
        // A stride at a time, so that it stops where it runs into someone and isn't set down past them
        for (int gone = 0; gone < far; gone += 20)
        {
            var was = body.At;
            Shift(body, way, Math.Min(20, far - gone));
            if (body.At.DistanceTo(was) < 10) break;
        }
    }

    /// <summary>A Pokémon's move is away for so long from now; longer while it is drowsy.</summary>
    private void PutAway(Place who, Pokemon user, int slot, int ticks)
    {
        if (slot < 0) return;
        if (drowsy.Contains(user)) ticks = ticks * LiveNumbers.DrowsyCooldown / 100;
        BackAt(user, slot + 1)[slot] = Tick + ticks;
        Core.Note(new Cooldown(who, slot, ticks));
    }

    private int[] BackAt(Pokemon pokemon, int slots)
    {
        if (!ready.TryGetValue(pokemon, out var back) || back.Length < slots) ready[pokemon] = back = Grown(back, slots);
        return back;
    }

    /// <summary>Whoever has just fallen asleep, or woken, has what is left of each cooldown drawn out, or in again.</summary>
    private void Stretch(Place who, Pokemon pokemon, int by, int over)
    {
        var back = BackAt(pokemon, 0);
        for (int slot = 0; slot < Math.Min(back.Length, pokemon.Moves.Count); slot++)
        {
            if (back[slot] <= Tick) continue;
            back[slot] = Tick + Math.Max(1, (back[slot] - Tick) * by / over);
            Core.Note(new Cooldown(who, slot, back[slot] - Tick));
        }
    }

    private static int[] Grown(int[]? was, int length)
    {
        var grown = new int[Math.Max(4, length)];
        was?.CopyTo(grown, 0);
        return grown;
    }

    private void StrikeTheTrainer()
    {
        trainerHits.RemoveAll(t => Tick - t > LiveTimes.TrainerHitsWithin);
        trainerHits.Add(Tick);
        bool stuns = trainerHits.Count >= LiveTimes.TrainerHitsToStun;
        Core.Note(new TrainerStruck(trainerHits.Count, stuns));
        if (!stuns) return;
        trainerHits.Clear();
        Break(Mine);
        MyBody.HeldUntil = Math.Max(MyBody.HeldUntil, Tick + LiveTimes.Stun);
    }

    /// <summary>A Pokémon's wind-up, if it has one, comes to nothing. The move isn't spent.</summary>
    private void Break(Place place)
    {
        var body = BodyOf(place);
        if (body.Act is not { } act) return;
        body.Act = null;
        Core.Note(new WindUpBroken(place, act.Move.Data.Name));
        if (Core.At(place).Pokemon == act.User && Core.At(place).IsActive) Core.LiveBroken(place);
    }

    /// <summary>
    /// After anything the rules carried out: whoever flinched, was taken by a fit, fell, fell asleep, was frozen, was kept
    /// from their move (a Taunt) or left has lost what they were getting ready.
    /// </summary>
    private void SeeWhatBecame()
    {
        foreach (var (who, move, ticks) in Core.LiveSetBacks())
        {
            if (Core.At(who).Pokemon is not { } theirs || theirs.Moves.FindIndex(m => m.Data == move) is not (>= 0 and var slot)) continue;
            int from = Math.Max(Tick, ReadyAt(theirs, slot));
            BackAt(theirs, slot + 1)[slot] = from + ticks;
            Core.Note(new Cooldown(who, slot, from + ticks - Tick));
        }
        if (IsOver) return;
        foreach (var place in new[] { Mine, Foe })
        {
            var b = Core.At(place);
            var body = BodyOf(place);
            if (Core.LiveFlinch(place))
            {
                Break(place);
                body.HeldUntil = Math.Max(body.HeldUntil, Tick + LiveTimes.Flinch);
            }
            if (Core.LiveSeized(place) && b.IsActive)
            {
                Break(place);
                body.HeldUntil = Math.Max(body.HeldUntil, Tick + LiveTimes.Seized);
            }
            if (Core.LiveCutShort(place) && b.IsActive) Break(place);
            if (b.IsActive && b.Pokemon is { } p && IsDrowsy(b) != drowsy.Contains(p))
            {
                if (drowsy.Remove(p)) Stretch(place, p, 100, LiveNumbers.DrowsyCooldown);
                else
                {
                    drowsy.Add(p);
                    Stretch(place, p, LiveNumbers.DrowsyCooldown, 100);
                    // Falling asleep breaks the wind-up it catches; what a sleeper tells afterwards goes on
                    if (body.Act?.User == p) Break(place);
                }
            }
            if (body.Act is { } act && (!b.IsActive || b.Pokemon != act.User || IsFrozen(b) && !act.Move.Data.ThawsUser || Core.LiveStopped(place, act.Caller ?? act.Move))) Break(place);
            SeeWhoIsOut(place);
        }
    }

    /// <summary>A circle of about a fifth of its height: twenty centimetres for a Pikachu, a metre at the most.</summary>
    private static int RadiusOf(Pokemon p) => Math.Clamp(13 + (int)Math.Round(p.Height * 17), 15, 100);

    /// <summary>Someone else stands in a place than did: the newcomer has everything before it.</summary>
    private void SeeWhoIsOut(Place place)
    {
        var body = BodyOf(place);
        var now = Core.At(place).Pokemon;
        if (now == null) return;
        if (body.Out != now)
        {
            bool first = body.Out == null;
            body.Out = now;
            body.Radius = RadiusOf(now);
            body.Ordered = 0;
            body.DodgesUntil = body.HeldUntil = 0;
            body.Calling = -1;
            body.DownSince = -1;
            body.SwitchReady = first ? 0 : Tick + LiveTimes.SwitchAgain;
            // The player's come out before their trainer, a foe's where the last one stood
            if (!first && place == Mine) body.At = Trainer.At.Along(Trainer.At.WayTo(FoeBody.At, Trainer.Facing), Trainer.Radius + body.Radius + 80);
            Shift(body, body.Facing, 0);
        }
    }

    // ---------------------------------------------------------------- coming and going

    /// <summary>A wild Pokémon that has made it to the arena's edge is gone, unless something holds it: until then the player has time to hold, fell or catch it.</summary>
    private void RunOff()
    {
        if (Core.IsTrainerBattle || !Core.At(Foe).IsActive || FoeBody.Act != null || Tick < FoeBody.HeldUntil || !Core.LiveMayFlee(Foe)) return;
        if (FoeBody.At.DistanceTo(default) < Arena.Radius - FoeBody.Radius - LiveNumbers.EdgeOfTheArena) return;
        Core.LiveFlee(Foe);
    }

    /// <summary>A Pokémon called back is gone once its half second is up, and the one called for is out.</summary>
    private void CallBack(Place place)
    {
        var body = BodyOf(place);
        if (body.Calling < 0 || !Core.At(place).IsActive || Tick - body.CalledAt < LiveTimes.Recall) return;
        int index = body.Calling;
        body.Calling = -1;
        // (something may have taken hold of it meanwhile)
        if (Core.WhyNot(BattleChoice.Switch(place, index)) == null) Core.LiveSwitch(place, index);
        SeeWhatBecame();
    }

    /// <summary>The places of the fallen: a trainer sends the next after a moment, the player whom they call for, or the next of the team once their time to choose is up.</summary>
    private void FillThePlaces()
    {
        foreach (var place in new[] { Foe, Mine })
        {
            var body = BodyOf(place);
            if (IsOver) return;
            if (Core.At(place).IsActive) continue;
            if (body.DownSince < 0)
            {
                body.DownSince = Tick;
                body.Ordered = 0;
            }
            // (one called for as it fell still comes, if it can)
            if (body.Calling >= 0 && !Core.CanSendIn(Core.At(place), body.Calling)) body.Calling = -1;
            int since = Tick - body.DownSince;
            int next = place == Foe ? since >= LiveTimes.FoeSends ? Core.LivePick(Foe) : -1
                : body.Calling >= 0 && since >= LiveTimes.Recall ? body.Calling
                : since >= LiveTimes.PlayerSends ? Core.FirstAble(Mine) : -1;
            if (next < 0) continue;
            Core.LiveSendIn(place, next);
            SeeWhatBecame();
        }
    }

    // ---------------------------------------------------------------- what goes by its own time

    /// <summary>What has come to its time runs, each thing by its own seconds from when it began.</summary>
    private void RunTheTimers()
    {
        KeepTheTimers();
        var due = new HashSet<(Timed, Place)>();
        foreach (var (key, timer) in timers.ToList())
        {
            if (timer.At > Tick) continue;
            due.Add(key);
            timers[key] = timer with { At = Tick + Times.Of(key.Item1) };
        }
        if (due.Count == 0) return;
        Core.RunDue(due);
        SeeWhatBecame();
        if (!IsOver) KeepTheTimers();
    }

    /// <summary>A time starts as its thing comes up, begins again when it is another's or there is more of it than there was (a sky changed, a second blow), and is forgotten with it.</summary>
    private void KeepTheTimers()
    {
        var now = new HashSet<(Timed, Place)>();
        foreach (var running in Core.RunningNow().ToList())
        {
            var key = (running.Rule, running.At);
            now.Add(key);
            bool goesOn = timers.TryGetValue(key, out var timer) && Equals(timer.Whose, running.Whose) && running.Count <= timer.Count;
            timers[key] = (goesOn ? timer.At : Tick + Times.Of(running.Rule), running.Whose, running.Count);
        }
        foreach (var gone in timers.Keys.Where(k => !now.Contains(k)).ToList()) timers.Remove(gone);
    }

    // ---------------------------------------------------------------- the log

    /// <summary>Where everyone stands goes into the log every third tick, for whoever has moved or turned.</summary>
    private void TellWhereTheyStand(bool always)
    {
        if (!always && Tick % 3 != 0) return;
        foreach (var (who, body) in new[] { (LiveWho.Trainer, Trainer), (LiveWho.Mine, MyBody), (LiveWho.Foe, FoeBody) })
        {
            if (who != LiveWho.Trainer && !Core.At(who == LiveWho.Mine ? Mine : Foe).IsActive) continue;
            var stands = (body.At, body.Facing, Tick < body.DodgesUntil);
            if (!always && stands == body.Told) continue;
            body.Told = stands;
            Core.Note(new Moved(who, body.At.X, body.At.Z, body.Facing.X, body.Facing.Z, stands.Item3));
        }
    }
}
