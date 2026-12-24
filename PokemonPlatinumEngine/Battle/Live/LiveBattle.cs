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

    /// <summary>Its shape as laid: half its width is its user's accuracy's and its target's evasion's by then.</summary>
    public required LiveMove Shape { get; init; }

    /// <summary>Where it was told from (a strike's, a line's and a ring's middle), the way it goes, and the spot a circle is round.</summary>
    public required LivePoint From { get; init; }
    public required LivePoint Way { get; init; }
    public required LivePoint Spot { get; init; }
    public required int UserRadius { get; init; }
    public required int Told { get; init; }

    public int LandsAt => Told + Shape.WindUp + Shape.Travel;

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
public sealed class LiveBattle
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

    public LiveRecord Record => new(seed, inputs.ToList());

    private readonly uint seed;
    private readonly ILiveMind? mind;
    private readonly List<LiveInput> inputs = new();
    private readonly List<int> trainerHits = new();

    /// <summary>The tick each move of each Pokémon is back at: a Pokémon called back keeps its own, running on.</summary>
    private readonly Dictionary<Pokemon, int[]> ready = new(ReferenceEqualityComparer.Instance);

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
        SeeWhoIsOut(Mine);
        SeeWhoIsOut(Foe);
        if (Core.Conditions.Surprised && Core.Rules.BackStrikes) FoeBody.HeldUntil = LiveTimes.OffGuard;
        KeepTheTimers();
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
            foreach (var place in places) if (!IsOver && BodyOf(place).Act is { } act && act.LandsAt <= Tick) Land(act);
        }
        if (!IsOver) RunTheTimers();
        if (!IsOver) FillThePlaces();
        if (!IsOver) TellWhereTheyStand(always: false);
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

    /// <summary>A move of a Pokémon's on the clock, as it would be laid now, before anyone's accuracy and evasion.</summary>
    public LiveMove ShapeOf(Place place, Move move)
    {
        var (target, getsReady) = Core.LiveAim(place, move);
        return LiveMove.Of(move.Data, move.Category, move.Power, target, getsReady);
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
        if (input.Item == null && !input.Run) return;
        Refusal = null;
        if (Tick < HandsFreeAt || !Core.At(Mine).IsActive || MyBody.Calling >= 0) return;
        Refusal = Core.LiveAct(input.Run ? BattleChoice.Run(Mine) : BattleChoice.UseItem(Mine, input.Item!, input.ItemOn - 1));
        if (Refusal == null) HandsFreeAt = Tick + LiveTimes.HandsFull;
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
        if (order.Dodge is { } way && way != default && body.Act == null && Tick >= body.HeldUntil && Tick >= body.DodgeReady && CanStir(b))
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
        }
    }

    /// <summary>Awake and not frozen: able to walk at all.</summary>
    private static bool CanStir(Battler b) => b.Pokemon!.Status is not (StatusCondition.Sleep or StatusCondition.Freeze);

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
        if (body.Act != null || body.Calling >= 0 || Tick < body.HeldUntil || !CanStir(b)) return;

        var foe = Across(place);
        bool held = Core.At(foe).IsActive && (place != Mine || Locked);
        var toFoe = body.At.WayTo(BodyOf(foe).At, body.Facing);
        if (held) body.Facing = toFoe;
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
                if (!held || gap <= near) Tell(place, slot, move, shape, held);
                else Shift(body, toFoe, Math.Min(pace, gap - near + 1));
                return;
            }
        }
        if (walk == default) return;
        if (!held) body.Facing = walk;
        Shift(body, walk, pace);
    }

    /// <summary>The slot a move told names: its own, or Struggle's once nothing of its own is left it by the rules.</summary>
    private int SlotTold(Battler b, int told) =>
        told - 1 < b.Pokemon!.Moves.Count && Core.LiveRefusalOf(b.Place, new Move(BattleCore.StruggleData)) != LiveRefusal.None ? told - 1 : -1;

    /// <summary>
    /// How far a Pokémon walks in a tick: 1.8 metres a second and 2.4 centimetres a second more for each point of base
    /// Speed, times what the battle has made of its Speed (stages, paralysis, a tailwind), from a half to twice.
    /// </summary>
    private int Pace(Battler b)
    {
        int plain = 600 + b.Pokemon!.Species.BaseSpeed * 8, share = Math.Clamp(Core.EffectiveSpeed(b) * 1000 / Math.Max(1, b.Pokemon.Speed), 500, 2000);
        return Math.Max(1, (int)((long)plain * share / 100_000));
    }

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

    /// <summary>A move is told: its shape is laid on the ground, and there it will land.</summary>
    private void Tell(Place place, int slot, Move move, LiveMove shape, bool held)
    {
        var body = BodyOf(place);
        var (me, target) = (Core.At(place), Core.At(Across(place)));
        // Accuracy and evasion are the shape's width (decision 5), by the stages' own table, from half to half as much again
        if (shape.Half > 0 && target.IsActive)
            shape = shape with { Half = shape.Half * Math.Clamp(Formulas.HitRate(100, me.Pokemon!.StatStages.GetValueOrDefault(StatType.Accuracy), target.Pokemon!.StatStages.GetValueOrDefault(StatType.Evasion)), 50, 150) / 100 };
        var act = new LiveAct
        {
            Who = place, User = me.Pokemon!, Move = move, Slot = slot, Shape = shape, From = body.At, Way = body.Facing, UserRadius = body.Radius, Told = Tick,
            Spot = shape.Shape != LiveShape.Circle ? body.At : held ? BodyOf(Across(place)).At : body.At.Along(body.Facing, shape.Reach / 2)
        };
        body.Act = act;
        body.Ordered = 0;
        Core.Note(new WindingUp(place, move.Data.Name, move.Type, shape.Shape, act.Spot.X, act.Spot.Z, act.Way.X, act.Way.Z, shape.Reach, shape.Half, shape.WindUp, shape.Travel));
    }

    private void Land(LiveAct act)
    {
        var body = BodyOf(act.Who);
        var other = Across(act.Who);
        var theirs = BodyOf(other);
        body.Act = null;
        body.HeldUntil = Tick + LiveTimes.Recovers;

        bool aimed = act.Shape.Shape != LiveShape.Self, there = Core.At(other).IsActive;
        bool under = aimed && there && act.Holds(theirs.At, theirs.Radius), stepping = Tick < theirs.DodgesUntil;
        bool reaches = under && !stepping;
        // The trainer is in a wild Pokémon's way as well (decision 7), and never comes to harm by it
        bool trainer = aimed && act.Who == Foe && !Core.IsTrainerBattle && act.Holds(Trainer.At, Trainer.Radius);
        Core.Note(new Landed(act.Who, act.Move.Data.Name, reaches, trainer));
        if (aimed && there && !reaches) Core.Note(new Dodged(other, act.Move.Data.Name, theirs.DodgesUntil > act.Told));
        if (act.Slot >= 0)
        {
            if (!ready.TryGetValue(act.User, out var back) || back.Length <= act.Slot) ready[act.User] = back = Grown(back, act.Slot + 1);
            back[act.Slot] = Tick + act.Shape.Cooldown;
            Core.Note(new Cooldown(act.Who, act.Slot, act.Shape.Cooldown));
        }
        if (trainer) StrikeTheTrainer();
        // Aimed at a place nobody stands in, it is only spent
        if (!aimed || there) Core.LiveUse(act.Who, act.Move, reaches, theirs.Act?.Move);
        SeeWhatBecame();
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

    /// <summary>After anything the rules carried out: whoever flinched, fell, fell asleep or left has lost what they were getting ready.</summary>
    private void SeeWhatBecame()
    {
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
            if (body.Act is { } act && (!b.IsActive || b.Pokemon != act.User || Core.LiveRefusalOf(place, act.Move) is LiveRefusal.Asleep or LiveRefusal.Frozen)) Break(place);
            SeeWhoIsOut(place);
        }
    }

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
            // A circle of about a fifth of its height: twenty centimetres for a Pikachu, a metre at the most
            body.Radius = Math.Clamp(13 + (int)Math.Round(now.Height * 17), 15, 100);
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
