using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;

namespace PokemonPlatinumTests;

/// <summary>
/// Conditions, abilities, items and the moves with ways of their own on the clock (plan 49 · LB2; rulings, "Battles in
/// real time"): what decision 8 makes of each condition, what stands for a roll of accuracy or a place in a turn's order,
/// and the moves that get ready, call another, or were made of turns.
/// </summary>
public partial class LiveBattleTests
{
    private static Pokemon Able(Pokemon p, string ability)
    {
        p.AbilityName = ability;
        return p;
    }

    private static Pokemon Holding(Pokemon p, string item)
    {
        p.HeldItem = ItemDatabase.Get(item) ?? throw new ArgumentException(item);
        return p;
    }

    /// <summary>A foe that tells its first move at a tick, and nothing else.</summary>
    private static ILiveMind TellsAt(int tick) => new Told(b => new(Move: b.Tick == tick ? 1 : 0));

    private static LiveMove Row(string move) => LiveMoves.For(MoveDatabase.Get(move));

    /// <summary>The wind-up of the player's first move as it is told, in a battle set up afresh.</summary>
    private static LiveMove ToldAs(Pokemon mine, Pokemon foe, BattleRandom? rolls = null, BattleWeather sky = BattleWeather.None, Action<LiveBattle>? before = null)
    {
        var b = Live(mine, foe, rolls, sky: sky);
        before?.Invoke(b);
        Tell(b);
        return b.MyBody.Act!.Shape;
    }

    // ---------------------------------------------------------------- where a roll for accuracy was

    [Fact]
    public void WhatNeverMissesGoesAfterItsTargetAndASideStepIsTheAnswer()
    {
        // It walks out of the band's way the whole time
        var walks = new Told(b => new(Walk: b.MyBody.Act is { } laid ? new(laid.Way.Z, -laid.Way.X) : default));
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Meganium", 50, "Magical Leaf"), foe, mind: walks);
        Tell(b);
        var laid = b.MyBody.Act!;
        var way = laid.Way;
        Until(b, () => b.MyBody.Act == null);
        Assert.NotEqual(way, laid.Way);
        Assert.True(foe.CurrentHP < foe.MaxHP);
        Assert.True(Assert.Single(Of<WindingUp>(b)).Follows);

        foe = Modern("Snorlax", 50);
        b = Live(Modern("Meganium", 50, "Magical Leaf"), foe, mind: new Told(b => new(Dodge: b.MyBody.Act is { } coming && coming.LandsAt - b.Tick == 4 ? new(1000, 0) : null)));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
    }

    [Fact]
    public void WhatMakesAMoveSureMakesItsShapeFollow()
    {
        Pokemon Foe() => Modern("Snorlax", 50);
        Assert.False(ToldAs(Modern("Raichu", 50, "Thunder"), Foe()).Follows);
        Assert.True(ToldAs(Modern("Raichu", 50, "Thunder"), Foe(), sky: BattleWeather.Rain).Follows);
        Assert.True(ToldAs(Able(Modern("Raichu", 50, "Thunder"), "No Guard"), Foe()).Follows);
        Assert.True(ToldAs(Modern("Raichu", 50, "Thunder"), Able(Foe(), "No Guard")).Follows);
        Assert.True(ToldAs(Modern("Raichu", 50, "Thunder"), Foe(), before: b =>
        {
            b.Core.At(LiveBattle.Foe).Volatile.LockOnTurns = 2;
            b.Core.At(LiveBattle.Foe).Volatile.LockedOnBy = LiveBattle.Mine;
        }).Follows);
        Assert.True(ToldAs(Modern("Arbok", 50, "Toxic"), Foe()).Follows);
        Assert.False(ToldAs(Modern("Meganium", 50, "Toxic"), Foe()).Follows);
    }

    [Fact]
    public void AbilitiesItemsAndTheSkyAreAShapesWidth()
    {
        Pokemon Foe() => Modern("Snorlax", 50);
        int plain = Row("Thunder").Half;
        int Half(Pokemon mine, Pokemon foe, BattleWeather sky = BattleWeather.None) => ToldAs(mine, foe, sky: sky).Half;
        Pokemon Mine() => Modern("Raichu", 50, "Thunder");
        Assert.Equal(plain, Half(Mine(), Foe()));
        Assert.Equal(plain * 130 / 100, Half(Able(Mine(), "Compound Eyes"), Foe()));
        Assert.Equal(plain * 110 / 100, Half(Holding(Mine(), "Wide Lens"), Foe()));
        Assert.Equal(plain * 90 / 100, Half(Mine(), Holding(Foe(), "Bright Powder")));
        Assert.Equal(plain * 80 / 100, Half(Mine(), Able(Foe(), "Sand Veil"), BattleWeather.Sandstorm));
        // The sun over a Thunder: fifty in a hundred for seventy
        Assert.Equal(plain * 71 / 100, Half(Mine(), Foe(), BattleWeather.Sun));
        // Nothing narrows it past the half
        Assert.Equal(plain / 2, ToldAs(Mine(), Foe(), before: b => b.Core.At(LiveBattle.Foe).Pokemon!.StatStages[StatType.Evasion] = 6).Half);
        // And a move that never misses asks for none of it
        Assert.Equal(Row("Magical Leaf").Half, Half(Modern("Meganium", 50, "Magical Leaf"), Holding(Foe(), "Bright Powder")));
    }

    // ---------------------------------------------------------------- where a place in the turn's order was

    [Fact]
    public void WhatGoesFirstWindsUpHalfAsLongAndWhatGoesLastHalfAsLongAgain()
    {
        Pokemon Foe() => Modern("Snorlax", 50);
        int growl = Row("Growl").WindUp, tackle = Row("Tackle").WindUp;
        Assert.Equal(growl / 2, ToldAs(Able(Modern("Liepard", 50, "Growl"), "Prankster"), Foe()).WindUp);
        Assert.Equal(tackle, ToldAs(Able(Modern("Liepard", 50, "Tackle"), "Prankster"), Foe()).WindUp);
        Assert.Equal(tackle * 150 / 100, ToldAs(Able(Modern("Sableye", 50, "Tackle"), "Stall"), Foe()).WindUp);
        Assert.Equal(tackle * 150 / 100, ToldAs(Holding(Modern("Sableye", 50, "Tackle"), "Lagging Tail"), Foe()).WindUp);
        // A Quick Claw on one draw in five, rolled as the move is told
        Assert.Equal(tackle / 2, ToldAs(Holding(Modern("Sableye", 50, "Tackle"), "Quick Claw"), Foe(), Calm().Force(RollKind.Speed, 0)).WindUp);
        Assert.Equal(tackle, ToldAs(Holding(Modern("Sableye", 50, "Tackle"), "Quick Claw"), Foe(), Calm().Force(RollKind.Speed, 1)).WindUp);
    }

    [Fact]
    public void InATrickRoomEachWalksAtTheOthersPace()
    {
        int Walked(bool twisted)
        {
            var b = Live(Modern("Jolteon", 50), Modern("Snorlax", 50));
            if (twisted) b.Core.Field.TrickRoomTurns = 5;
            b.Trainer.At = new(0, 650);
            b.MyBody.At = new(0, -200);
            b.FoeBody.At = new(500, -400);
            var from = b.MyBody.At;
            Run(b, 20);
            return b.MyBody.At.DistanceTo(from);
        }
        Assert.True(Walked(twisted: false) > Walked(twisted: true) * 3 / 2, $"{Walked(false)} and {Walked(true)}");
    }

    // ---------------------------------------------------------------- conditions (decision 8)

    [Fact]
    public void ASleeperIsDrowsySlowerAndLongerBetweenMoves()
    {
        int Walked(bool asleep)
        {
            var p = Modern("Jolteon", 50);
            if (asleep) (p.Status, p.SleepTurns) = (StatusCondition.Sleep, 3);
            var b = Live(p, Modern("Snorlax", 50));
            b.MyBody.At = new(0, -200);
            b.Trainer.At = new(0, 650);
            var from = b.MyBody.At;
            Run(b, 20);
            return b.MyBody.At.DistanceTo(from);
        }
        Assert.InRange(Walked(true) * 100 / Walked(false), LiveNumbers.DrowsyPace - 5, LiveNumbers.DrowsyPace + 5);

        var mine = Modern("Meganium", 50, "Razor Leaf");
        (mine.Status, mine.SleepTurns) = (StatusCondition.Sleep, 3);
        var foe = Modern("Snorlax", 50);
        var b = Live(mine, foe);
        // It tells moves and they land, it doesn't side-step
        b.Step(new() { Dodge = true });
        Assert.True(b.MyBody.DodgesUntil <= b.Tick);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP);
        int cooldown = Row("Razor Leaf").Cooldown;
        Assert.Equal(cooldown * LiveNumbers.DrowsyCooldown / 100, Of<Cooldown>(b).Last().Ticks);
        // Awake again, what is left of it is what it would have been
        int left = b.ReadyAt(mine, 0) - b.Tick;
        mine.Status = StatusCondition.None;
        b.Step(new() { Item = "Super Potion" });
        Until(b, () => Of<Cooldown>(b).Count == 2, 10 * S);
        Assert.InRange(b.ReadyAt(mine, 0) - b.Tick, 1, left * 100 / LiveNumbers.DrowsyCooldown);
    }

    [Fact]
    public void FallingAsleepBreaksAWindUpAndAHitWakes()
    {
        // The foe's Spore lands while a Solar Beam gathers
        var mine = Modern("Meganium", 50, "Solar Beam", "Tackle");
        var b = Live(mine, Modern("Breloom", 50, "Spore", "Swift"), rolls: Calm().Force(RollKind.SleepTurns, 0), mind: new Told(b => new(Move: b.Tick == 1 ? 1 : b.MyBody.Act == null && b.Core.At(LiveBattle.Mine).Pokemon!.Status == StatusCondition.Sleep && b.FoeBody.Ordered == 0 ? 2 : 0)));
        // (Meganium is a Grass type, which powder doesn't touch)
        mine = Modern("Typhlosion", 50, "Solar Beam", "Tackle");
        b = Live(mine, Modern("Breloom", 50, "Spore", "Swift"), mind: new Told(b => new(Move: b.Tick == 1 ? 1 : mine.Status == StatusCondition.Sleep && b.FoeBody.Ordered == 0 && b.FoeBody.Act == null ? 2 : 0)));
        Run(b, 15);
        Tell(b);
        Until(b, () => mine.Status == StatusCondition.Sleep);
        Assert.Equal("Solar Beam", Assert.Single(Of<WindUpBroken>(b)).Move);
        int hp = mine.CurrentHP;
        Until(b, () => mine.CurrentHP < hp, 5 * S);
        Assert.Equal(StatusCondition.None, mine.Status);
        Assert.Contains(Lines(b.Core.Log), l => l.Contains("woke up"));
    }

    [Fact]
    public void WhatIsForASleeperWorksOnTheDrowsy()
    {
        // Snore from one, Dream Eater on one, which has its answer before the hit wakes it
        var mine = Modern("Snorlax", 50, "Snore");
        (mine.Status, mine.SleepTurns) = (StatusCondition.Sleep, 5);
        var foe = Modern("Golem", 50);
        var b = Live(mine, foe);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP);

        foe = Modern("Snorlax", 50);
        (foe.Status, foe.SleepTurns) = (StatusCondition.Sleep, 5);
        b = Live(Modern("Gengar", 50, "Dream Eater"), foe);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP);
        Assert.Equal(StatusCondition.None, foe.Status);
    }

    [Fact]
    public void ParalysisHalvesThePaceAndStopsItInFits()
    {
        var mine = Modern("Meganium", 50, "Solar Beam");
        mine.Status = StatusCondition.Paralyze;
        // Every fit's roll a nought: each three seconds, one second
        var b = Live(mine, Modern("Snorlax", 50), rolls: Calm().Force(RollKind.FullParalysis, 0));
        Run(b, 2 * S);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(3 * S, b.Tick);
        Assert.Equal("Solar Beam", Assert.Single(Of<WindUpBroken>(b)).Move);
        Assert.Equal(b.Tick + LiveTimes.Seized, b.MyBody.HeldUntil);
        Assert.Equal(LiveRefusal.Busy, b.WhyNot(LiveBattle.Mine, 0));
        // It wasn't spent
        Assert.Empty(Of<Cooldown>(b));

        // One in four: any other face and nothing comes of it
        b = Live(mine, Modern("Snorlax", 50), rolls: Calm().Force(RollKind.FullParalysis, 1));
        Run(b, 10 * S);
        Assert.DoesNotContain(Lines(b.Core.Log), l => l.Contains("can't move"));
        // Nor with Magic Guard, as in a turn
        b = Live(Able(mine, "Magic Guard"), Modern("Snorlax", 50), rolls: Calm().Force(RollKind.FullParalysis, 0));
        Run(b, 10 * S);
        Assert.DoesNotContain(Lines(b.Core.Log), l => l.Contains("can't move"));
    }

    [Fact]
    public void LoveStopsItsPokemonNowAndThen()
    {
        var b = Live(Modern("Meganium", 50, "Tackle"), Modern("Snorlax", 50), rolls: Calm().Force(RollKind.Infatuation, 0, 1));
        b.Core.At(LiveBattle.Mine).Volatile.InLoveWith = LiveBattle.Foe;
        b.Step();
        Assert.Equal(3 * S, Until(b, () => b.MyBody.HeldUntil > b.Tick));
        Assert.Contains(Lines(b.Core.Log), l => l.Contains("immobilized by love"));
        int said = b.Core.Log.Count(e => e is Said);
        Run(b, 4 * S);
        Assert.Equal(said, b.Core.Log.Count(e => e is Said));
    }

    [Fact]
    public void AFrozenPokemonStandsAndUsesOnlyWhatThawsIt()
    {
        var mine = Modern("Typhlosion", 50, "Tackle", "Flame Wheel");
        mine.Status = StatusCondition.Freeze;
        var b = Live(mine, Modern("Snorlax", 50), rolls: Calm().Force(RollKind.Thaw, 4));
        Assert.Equal(LiveRefusal.Frozen, b.WhyNot(LiveBattle.Mine, 0));
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 1));
        var stood = b.MyBody.At;
        Run(b, S, _ => new() { StickX = 100 });
        Assert.Equal(stood, b.MyBody.At);
        // From where it stands, whoever is in reach; and it thaws as it goes
        Tell(b, 2);
        Assert.Equal(stood, b.MyBody.At);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(StatusCondition.None, mine.Status);

        // Its own roll, one in five each second and a half
        mine.Status = StatusCondition.Freeze;
        b = Live(mine, Modern("Snorlax", 50), rolls: Calm().Force(RollKind.Thaw, 4, 4, 0));
        Assert.Equal(3 * LiveTimes.Default.Of(Timed.Freeze), Until(b, () => mine.Status == StatusCondition.None));
    }

    [Fact]
    public void ConfusionSendsAMoveAstrayAndHarmsNobody()
    {
        foreach (var (roll, hits) in new[] { (0, false), (1, true) })
        {
            var mine = Modern("Meganium", 50, "Flamethrower");
            var foe = Modern("Snorlax", 50);
            var b = Live(mine, foe, rolls: Calm().Force(RollKind.ConfusionSelfHit, roll));
            b.Core.At(LiveBattle.Mine).ConfusionTurns = 5;
            Tell(b);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(hits, foe.CurrentHP < foe.MaxHP);
            Assert.Equal(mine.MaxHP, mine.CurrentHP);
            Assert.Equal(!hits, Lines(b.Core.Log).Any(l => l.Contains("is confused")));
        }
    }

    [Fact]
    public void ATauntOrADisableStopsTheWindUpItCatches()
    {
        var b = Live(Modern("Meganium", 50, "Dark Void"), Modern("Liepard", 50, "Taunt"), mind: TellsAt(1));
        // Told a little after, so that the Taunt lands first
        Run(b, 20);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal("Dark Void", Assert.Single(Of<WindUpBroken>(b)).Move);
        Assert.Contains(Lines(b.Core.Log), l => l.Contains("taunt", StringComparison.OrdinalIgnoreCase));
        Assert.Equal(LiveRefusal.ByTheRules, b.WhyNot(LiveBattle.Mine, 0));
    }

    // ---------------------------------------------------------------- abilities

    [Fact]
    public void AbilitiesDoWhatTheyDoInATurn()
    {
        // On entry
        var mine = Modern("Snorlax", 50, "Earthquake");
        var b = Live(mine, Able(Modern("Gyarados", 50), "Intimidate"));
        Assert.Equal(-1, mine.StatStages.GetValueOrDefault(StatType.Attack));
        // Against a ground's ring: under it, and not touched
        var floats = Able(Modern("Gengar", 50), "Levitate");
        b = Live(Modern("Snorlax", 50, "Earthquake"), floats);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(Assert.Single(Of<Landed>(b)).OnTheFoe);
        Assert.Equal(floats.MaxHP, floats.CurrentHP);
        // A Shadow Tag holds
        b = Live(new[] { Modern("Snorlax", 50), Modern("Golem", 50) }, new[] { Able(Modern("Wobbuffet", 50), "Shadow Tag") });
        b.Step(new() { Switch = 2 });
        Assert.Equal(-1, b.MyBody.Calling);
    }

    [Fact]
    public void PressureSpiteAndAGrudgeAreTimeAway()
    {
        int away = Row("Razor Leaf").Cooldown;
        var b = Live(Modern("Meganium", 50, "Razor Leaf"), Able(Modern("Snorlax", 50), "Pressure"));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(away * (100 + LiveNumbers.PressureShare) / 100, Assert.Single(Of<Cooldown>(b)).Ticks);

        var mine = Modern("Meganium", 50, "Razor Leaf");
        b = Live(mine, Modern("Misdreavus", 60, "Spite"), mind: new Told(b => new(Move: Of<Landed>(b).Count == 1 && b.FoeBody.Ordered == 0 && b.FoeBody.Act == null ? 1 : 0)));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        int back = b.ReadyAt(mine, 0);
        Until(b, () => Of<Landed>(b).Count == 2);
        Assert.Equal(back + LiveTimes.Ticks(LiveNumbers.Spite), b.ReadyAt(mine, 0));
        Assert.Equal(mine.Moves[0].MaxPP, mine.Moves[0].CurrentPP);
        Assert.Contains(Lines(b.Core.Log), l => l.Contains("take longer to come back"));
    }

    // ---------------------------------------------------------------- moves with ways of their own

    [Fact]
    public void AMoveThatGetsReadyIsOutOfSightAndComesDownWhereTheFoeWasAsItWasReady()
    {
        // Out of a Razor Leaf's way, not out of a Gust's
        foreach (var (comes, reaches) in new[] { ("Swift", false), ("Gust", true) })
        {
            var mine = Modern("Pidgeot", 50, "Fly");
            var foe = Modern("Snorlax", 50, comes);
            var b = Live(mine, foe, mind: TellsAt(12));
            Tell(b);
            Assert.True(b.Core.At(LiveBattle.Mine).IsElsewhere);
            Until(b, () => b.FoeBody.Act != null);
            Until(b, () => b.FoeBody.Act == null);
            Assert.NotNull(b.MyBody.Act);
            Assert.Equal(reaches, mine.CurrentHP < mine.MaxHP);
            Until(b, () => b.MyBody.Act == null);
            Assert.False(b.Core.At(LiveBattle.Mine).IsElsewhere);
            Assert.True(foe.CurrentHP < foe.MaxHP);
            // And it is where it came down
            Assert.True(b.MyBody.At.DistanceTo(b.FoeBody.At) < b.MyBody.Radius + b.FoeBody.Radius + 40);
        }

        // Its circle goes after the foe until it is ready, then is laid
        var walker = new Told(b => new(Walk: new(1000, 0)));
        var c = Live(Modern("Pidgeot", 50, "Fly"), Modern("Snorlax", 50), mind: walker);
        Tell(c);
        var act = c.MyBody.Act!;
        Until(c, () => Of<Laid>(c).Count == 1);
        Assert.Equal(act.Told + act.Shape.Gathers, c.Tick);
        var spot = act.Spot;
        Assert.True(spot.DistanceTo(c.FoeBody.At) < 5);
        Run(c, 5);
        Assert.Equal(spot, act.Spot);
    }

    [Fact]
    public void WhatGettingReadyGivesComesAtOnceAndTheSunNeedsNone()
    {
        var mine = Modern("Snorlax", 50, "Skull Bash");
        var b = Live(mine, Modern("Golem", 50));
        Tell(b);
        Assert.Equal(1, mine.StatStages.GetValueOrDefault(StatType.Defense));
        Assert.True(b.MyBody.Act!.Shape.Gathers > 0);

        Assert.True(ToldAs(Modern("Meganium", 50, "Solar Beam"), Modern("Snorlax", 50)).Gathers > 0);
        Assert.Equal(0, ToldAs(Modern("Meganium", 50, "Solar Beam"), Modern("Snorlax", 50), sky: BattleWeather.Sun).Gathers);
        var herbed = Holding(Modern("Meganium", 50, "Solar Beam"), "Power Herb");
        Assert.Equal(0, ToldAs(herbed, Modern("Snorlax", 50)).Gathers);
        Assert.Null(herbed.HeldItem);
    }

    [Fact]
    public void AMoveThatCallsAnotherWindsUpTheOther()
    {
        // Nature Power on the plain is an Earthquake
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Meganium", 50, "Nature Power"), foe);
        b.Step(new() { Move = 1 });
        Until(b, () => b.MyBody.Act != null);
        Assert.Equal("Earthquake", b.MyBody.Act!.Move.Data.Name);
        Assert.Equal(LiveShape.Round, b.MyBody.Act.Shape.Shape);
        b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 200);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP);
        // What is away is the move told
        Assert.Equal(LiveRefusal.Cooldown, WhenFree(b));

        // Me First takes what the foe winds up, and with nothing wound up it fails
        foe = Modern("Snorlax", 50, "Hyper Beam");
        b = Live(Modern("Meowth", 50, "Me First"), foe, mind: TellsAt(1));
        b.Step();
        Tell(b);
        Assert.Equal("Hyper Beam", b.MyBody.Act!.Move.Data.Name);
        Assert.Equal(15, b.MyBody.Act.Tenths);
        b = Live(Modern("Meowth", 50, "Me First"), Modern("Snorlax", 50));
        b.Step(new() { Move = 1 });
        Run(b, 3);
        Assert.Null(b.MyBody.Act);
        Assert.Contains("But it failed!", Lines(b.Core.Log));
        Assert.Single(Of<Cooldown>(b));

        // What it comes to holds nobody to it: a Rollout, of its uses, would hold for good
        foreach (string held in new[] { "Rollout", "Outrage" })
        {
            b = Live(Modern("Pidgeot", 50, "Mirror Move", "Tackle"), Modern("Snorlax", 50));
            b.Core.At(LiveBattle.Mine).Volatile.MirrorMove = MoveDatabase.Get(held);
            Tell(b);
            Assert.Equal(held, b.MyBody.Act!.Move.Data.Name);
            Until(b, () => b.MyBody.Act == null);
            Assert.False(b.Core.At(LiveBattle.Mine).IsHeldToItsMove);
            Run(b, LiveTimes.Recovers);
            Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, 1));
        }

        // Metronome, by the battle's own dice, any number of times
        for (int pick = 0; pick < 400; pick += 13)
        {
            b = Live(Modern("Clefable", 50, "Metronome"), Modern("Snorlax", 50), rolls: Calm().Force(RollKind.Pick, pick, pick + 1, pick + 2, pick + 3, 0));
            b.Step(new() { Move = 1 });
            Run(b, 8 * S);
            Assert.True(Of<Landed>(b).Count + Of<WindUpBroken>(b).Count >= 1, $"pick {pick}");
        }
    }

    [Fact]
    public void ACallerMayComeToACaller()
    {
        // A Mirror Move of a Nature Power is the Earthquake that comes to, wound up with its own ring
        var b = Live(Modern("Pidgeot", 50, "Mirror Move"), Modern("Snorlax", 50));
        b.Core.At(LiveBattle.Mine).Volatile.MirrorMove = MoveDatabase.Get("Nature Power");
        Tell(b);
        Assert.Equal("Earthquake", b.MyBody.Act!.Move.Data.Name);
        Assert.Equal("Mirror Move", b.MyBody.Act.Caller!.Data.Name);
        Assert.Equal(LiveShape.Round, b.MyBody.Act.Shape.Shape);
    }

    [Fact]
    public void OneThatKnowsNothingOfTheErasStruggles()
    {
        var foe = Modern("Snorlax", 50);
        var b = Live(Modern("Oranguru", 50, "Instruct"), foe);
        Assert.Equal(LiveRefusal.NotOnTheClock, b.WhyNot(LiveBattle.Mine, 0));
        Assert.Equal(LiveRefusal.None, b.WhyNot(LiveBattle.Mine, -1));
        Tell(b);
        Assert.Equal(-1, b.MyBody.Act!.Slot);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(foe.CurrentHP < foe.MaxHP);
        // With one move of the era's left it, it doesn't
        b = Live(Modern("Oranguru", 50, "Instruct", "Tackle"), Modern("Snorlax", 50));
        Assert.Equal(LiveRefusal.ByTheRules, b.WhyNot(LiveBattle.Mine, -1));
    }

    [Fact]
    public void WhatLooksAtTheFoeIsSpentWithNobodyThere()
    {
        // The foe falls while a Psych Up is told; its trainer's next is a second and a half away
        var foes = new[] { Modern("Starly", 5), Modern("Snorlax", 50) };
        var b = Live(new[] { Modern("Meganium", 50, "Psych Up") }, foes, trainer: true);
        Tell(b);
        foes[0].CurrentHP = 0;
        Until(b, () => b.MyBody.Act == null);
        Assert.Single(Of<Landed>(b));
        Assert.DoesNotContain(Lines(b.Core.Log), l => l.Contains("Psych Up"));
        Assert.Single(Of<Cooldown>(b));
    }

    private static LiveRefusal WhenFree(LiveBattle b)
    {
        Run(b, LiveTimes.Recovers + 1);
        return b.WhyNot(LiveBattle.Mine, 0);
    }

    [Fact]
    public void ABideGivesBackWhatItTookWhileItGathered()
    {
        var mine = Modern("Snorlax", 60, "Bide");
        var foe = Modern("Golem", 50, "Swift");
        var b = Live(mine, foe, mind: TellsAt(5));
        b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 200);
        Tell(b);
        Until(b, () => mine.CurrentHP < mine.MaxHP);
        int took = mine.MaxHP - mine.CurrentHP;
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(took * 2, foe.MaxHP - foe.CurrentHP);
        // Nothing taken, nothing given
        b = Live(Modern("Snorlax", 60, "Bide"), foe = Modern("Golem", 50));
        b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 200);
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
        Assert.False(b.Core.At(LiveBattle.Mine).IsHeldToItsMove);
    }

    [Fact]
    public void ASkyDropGoesUpAloneAndComesDownOnWhoeverIsUnderIt()
    {
        foreach (var (target, hurts) in new[] { ("Golem", true), ("Pidgeot", false) })
        {
            var foe = Modern(target, 50);
            var b = Live(Modern("Hawlucha", 50, "Sky Drop"), foe);
            Tell(b);
            Assert.True(b.Core.At(LiveBattle.Mine).IsElsewhere);
            Assert.False(b.Core.At(LiveBattle.Foe).IsElsewhere);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(hurts, foe.CurrentHP < foe.MaxHP);
            Assert.False(b.Core.At(LiveBattle.Mine).IsElsewhere);
            Assert.False(b.Core.At(LiveBattle.Mine).IsHeldToItsMove);
        }
    }

    [Fact]
    public void AKnockoutIsRolledForNowhereAndAsksOnlyForTheLevel()
    {
        foreach (var (level, falls) in new[] { (50, true), (51, false) })
        {
            var foe = Modern("Snorlax", level);
            var b = Live(Modern("Golem", 50, "Fissure"), foe, rolls: Calm().Force(RollKind.Accuracy, 99));
            Tell(b);
            Assert.True(b.MyBody.Act!.Shape.WindUp >= 3 * S);
            Until(b, () => b.MyBody.Act == null);
            Assert.Equal(falls, foe.IsFainted);
        }
    }

    [Fact]
    public void AFocusIsLostByAHitSinceItWasToldAndByNoneBefore()
    {
        foreach (var (foeTells, tells, lands) in new[] { (1, 1 * S + 15, true), (30, 1, false) })
        {
            var mine = Modern("Snorlax", 60, "Focus Punch");
            var foe = Modern("Golem", 50, "Swift");
            var b = Live(mine, foe, mind: TellsAt(foeTells));
            b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 200);
            Run(b, tells);
            Tell(b);
            Assert.Contains(Lines(b.Core.Log), l => l.Contains("focus"));
            Until(b, () => b.MyBody.Act == null);
            Assert.True(mine.CurrentHP < mine.MaxHP);
            Assert.Equal(lands, foe.CurrentHP < foe.MaxHP);
        }
    }

    [Fact]
    public void ADashTakesItsUserAlong()
    {
        var b = Live(Modern("Raichu", 50, "Quick Attack"), Modern("Snorlax", 50));
        Tell(b);
        var from = b.MyBody.At;
        Until(b, () => b.MyBody.Act == null);
        Assert.True(b.MyBody.At.DistanceTo(from) > 100);
        Assert.True(b.MyBody.At.DistanceTo(b.FoeBody.At) >= b.MyBody.Radius + b.FoeBody.Radius - 2);
        Assert.True(b.MyBody.At.Z > b.FoeBody.At.Z, "it stopped short of the foe, not behind it");
    }

    [Fact]
    public void ACurseIsAGhostsToLayAndAnyoneElsesToWear()
    {
        var mine = Modern("Snorlax", 50, "Curse");
        var b = Live(mine, Modern("Golem", 50));
        Tell(b);
        Assert.Equal(LiveShape.Self, b.MyBody.Act!.Shape.Shape);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(1, mine.StatStages.GetValueOrDefault(StatType.Attack));
        b = Live(Modern("Gengar", 50, "Curse"), Modern("Golem", 50));
        Tell(b);
        Assert.Equal(LiveShape.Circle, b.MyBody.Act!.Shape.Shape);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(b.Core.At(LiveBattle.Foe).Volatile.Cursed);
    }

    // ---------------------------------------------------------------- the eighteenth pass (found 2027-01-02)

    [Theory]
    [InlineData("Smack Down")]
    [InlineData("Thousand Arrows")]
    public void OneBroughtDownOutOfTheAirLosesItsStrike(string move)
    {
        // The stone is on its way as the foe goes up, sooner or later: whenever it meets it in the air it brings it down for good
        int broughtDown = 0;
        for (int goesUp = 0; goesUp < 80; goesUp += 4)
        {
            var mine = Modern("Tyranitar", 50, move);
            var b = Live(mine, Modern("Pidgeot", 60, "Fly"), mind: TellsAt(goesUp));
            bool caught = false;
            b.Step(new() { Move = 1 });
            for (int i = 0; i < 6 * S; i++)
            {
                int Fallen() => Lines(b.Core.Log).Count(l => l.Contains("fell straight down"));
                int fallen = Fallen();
                bool up = b.Core.At(LiveBattle.Foe).Volatile.Elsewhere == Elsewhere.InTheAir;
                b.Step();
                caught |= up && Fallen() > fallen;
            }
            if (!caught) continue;
            broughtDown++;
            Assert.Contains(Of<WindUpBroken>(b), w => w.Place == LiveBattle.Foe);
            Assert.Equal(mine.MaxHP, mine.CurrentHP);
        }
        Assert.True(broughtDown > 0);
    }

    [Fact]
    public void AnEerieSpellIsTimeAwayAndTakesNoPp()
    {
        var mine = Modern("Meganium", 50, "Razor Leaf");
        var b = Live(mine, Modern("Slowking", 30, "Eerie Spell"), mind: new Told(b => new(Move: Of<Landed>(b).Count == 1 && b.FoeBody.Ordered == 0 && b.FoeBody.Act == null ? 1 : 0)));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        int back = b.ReadyAt(mine, 0);
        Until(b, () => Of<Landed>(b).Count == 2);
        Run(b, 2);
        Assert.Equal(mine.Moves[0].MaxPP, mine.Moves[0].CurrentPP);
        Assert.Equal(back + LiveTimes.Ticks(LiveNumbers.Spite * 3 / 4), b.ReadyAt(mine, 0));
    }

    [Theory]
    [InlineData("Encore")]
    [InlineData("Disable")]
    [InlineData("Spite")]
    public void AMoveWithNoPpLeftIsAMoveLikeAnyOtherOnTheClock(string move)
    {
        // (no PP is spent or asked for there: one that came in with none is told all the same)
        var mine = Modern("Meganium", 50, "Razor Leaf");
        mine.Moves[0].CurrentPP = 0;
        var b = Live(mine, Modern("Misdreavus", 60, move), mind: new Told(b => new(Move: Of<Landed>(b).Count == 1 && b.FoeBody.Ordered == 0 && b.FoeBody.Act == null ? 1 : 0)));
        Tell(b);
        Until(b, () => Of<Landed>(b).Count == 2);
        Run(b, 2);
        Assert.DoesNotContain(Lines(b.Core.Log), l => l.Contains("But it failed"));
    }

    [Fact]
    public void ARampageOverIsOverWhateverWasStillBeingWoundUp()
    {
        // Told again at every chance: the blow being wound up as it ended had begun another rampage, its user confused already
        var mine = Modern("Garchomp", 50, "Outrage", "Tackle");
        var b = Live(mine, Modern("Golem", 90), rolls: Calm().Force(RollKind.Duration, 0));
        for (int i = 0; i < 20 * S && !b.Core.At(LiveBattle.Mine).IsConfused; i++) b.Step(new() { Move = 1 });
        Assert.True(b.Core.At(LiveBattle.Mine).IsConfused);
        Run(b, 2 * S);
        Assert.False(b.Core.At(LiveBattle.Mine).IsHeldToItsMove);
        Assert.NotEqual(LiveRefusal.Held, b.WhyNot(LiveBattle.Mine, 1));
    }

    [Fact]
    public void AFlinchEndsARampageWithNoConfusion()
    {
        var b = Live(Modern("Garchomp", 50, "Outrage", "Tackle"), Modern("Golem", 90), rolls: Calm().Force(RollKind.Duration, 0));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.True(b.Core.At(LiveBattle.Mine).IsHeldToItsMove);
        b.Core.LiveBroken(LiveBattle.Mine);
        Assert.False(b.Core.At(LiveBattle.Mine).IsHeldToItsMove);
        for (int i = 0; i < 5 * S; i++) b.Step();
        Assert.False(b.Core.At(LiveBattle.Mine).IsConfused);
    }
}
