using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using PokemonPlatinumEngine.Battle;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core.Autoplay;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using static PokemonPlatinumTests.CoreScenario;
using static PokemonPlatinumTests.Scenario;
using Written = PokemonPlatinumTests.Golden.BattleText;

namespace PokemonPlatinumTests;

/// <summary>
/// The minds of a battle on the clock (plan 49 · LB3): whole battles between two of them, what each kind of Pokémon does about
/// a wind-up, what is picked, who is called back and who runs.
/// </summary>
public partial class LiveBattleTests
{
    private static LiveBattle OfTwoMinds(int seed, int level, int each = 1, bool trainer = false) => TwoMinds.Battle(seed, level, each, trainer);

    private static void Fight(LiveBattle b, uint pilot, int most) => TwoMinds.Fight(b, pilot, most);

    // ---------------------------------------------------------------- whole battles

    [Fact]
    public void AHundredBattlesOfTwoMindsAllEnd()
    {
        var endless = new List<string>();
        for (int seed = 1; seed <= 100; seed++)
        {
            bool trainer = seed % 2 == 0;
            var b = OfTwoMinds(seed, new[] { 10, 30, 50, 75 }[seed / 2 % 4], trainer ? 3 : 1, trainer);
            Fight(b, (uint)seed + 5000, 300 * S);
            if (!b.IsOver) endless.Add($"{seed}: {Written.Written(b.Core).TakeLast(12).Aggregate((x, y) => x + "\n    " + y)}");
            else Assert.IsType<Ended>(b.Core.Log[^1]);
        }
        Assert.True(endless.Count == 0, $"{endless.Count} of 100 battles hadn't ended in five minutes:\n{string.Join("\n", endless.Take(3))}");
    }

    [Fact]
    public void ThePilotsRollsAreItsOwnSoItsRecordIsTheBattle()
    {
        foreach (int seed in new[] { 3, 8, 14 })
        {
            var first = OfTwoMinds(seed, 40, 3, trainer: true);
            Fight(first, 99, 120 * S);
            var again = OfTwoMinds(seed, 40, 3, trainer: true);
            again.Play(first.Record);
            Assert.Equal(Written.Written(first.Core), Written.Written(again.Core));
            Assert.Equal(first.Core.Result, again.Core.Result);

            // And a mind that has fought one battle begins the next afresh
            var mind = new LiveMind();
            var (one, two) = (AWild(mind), AWild(mind));
            Run(one, 10 * S, t => new() { Move = t % 90 == 0 ? 1 : 0 });
            Run(two, 10 * S, t => new() { Move = t % 90 == 0 ? 1 : 0 });
            Assert.Equal(Written.Written(one.Core), Written.Written(two.Core));
        }

        static LiveBattle AWild(LiveMind mind) => Live(Modern("Emboar", 50, "Tackle"), Modern("Snorlax", 50, "Body Slam", "Growl"), rolls: new BattleRandom(5), mind: mind);
    }

    /// <summary>How long battles are (LB2's measure, by the game's own minds). Two hundred of a kind, since the first thirty say nothing: many are over in a few seconds. The harness's <c>live lengths</c> plays every kind and writes the rulings' table.</summary>
    [Fact]
    public void ABattleOfTwoMindsIsNeitherABlowNorASiege()
    {
        foreach (int level in TwoMinds.Levels.Where(l => l <= 50))
            Assert.InRange(TwoMinds.Lengths(TwoMinds.Kinds[0], level).Mean, 5, 40);
    }

    // ---------------------------------------------------------------- out of the way

    /// <summary>How many of a hundred of the player's Water Guns the foe is out of, never harmed and never tired.</summary>
    private static int GetsOutOf(Pokemon foe, bool trainer = false, string trainerClass = "Ace Trainer", string move = "Water Gun")
    {
        // (too young to fell anyone in a blow, and the foe has a move that harms nobody: with none on the clock it would struggle)
        foe.Moves.Clear();
        foe.Moves.Add(new Move(MoveDatabase.Get("Growl")!.Under(Ruleset.Modern)));
        var mine = Modern("Emboar", 3, move);
        var party = new Party();
        party.Add(mine);
        var led = new Trainer { Id = "ace", Name = "Vera", TrainerClass = trainerClass, PrizeMoney = 100 };
        if (trainer) led.Party.Add(foe);
        var b = new LiveBattle(new CoreSetup
        {
            PlayerParty = party, WildPokemon = trainer ? new() : new() { foe }, Trainers = trainer ? new() { led } : new(), Random = new BattleRandom(7), Rules = Ruleset.Modern, PlayerName = "Lucas"
        }, mind: new LiveMind());
        int told = 0, read = 0, dodged = 0;
        while (told < 100)
        {
            Assert.True(b.Tick < 1200 * S && !b.IsOver, $"{b.Tick} {b.Core.Result}");
            (foe.CurrentHP, mine.CurrentHP, foe.Status) = (foe.MaxHP, mine.MaxHP, StatusCondition.None);
            b.Step(new() { Move = b.MyBody.Ordered == 0 && b.WhyNot(LiveBattle.Mine, 0) == LiveRefusal.None ? 1 : 0 });
            for (; read < b.Core.Log.Count; read++)
            {
                if (b.Core.Log[read] is Landed { Place.Side: BattleSide.Player }) told++;
                if (b.Core.Log[read] is Dodged { Place.Side: BattleSide.Enemy }) dodged++;
            }
        }
        return dodged;
    }

    private static Pokemon Alpha(Pokemon p)
    {
        p.Scale = 1.5f;
        Assert.True(p.IsAlpha);
        return p;
    }

    [Fact]
    public void AnAlphaATrainersAndTheHigherLevelsGetOutOfMore()
    {
        int young = GetsOutOf(Modern("Snorlax", 5)), old = GetsOutOf(Modern("Snorlax", 80)), alpha = GetsOutOf(Alpha(Modern("Snorlax", 5)));
        int trainers = GetsOutOf(Modern("Snorlax", 50), trainer: true), leaders = GetsOutOf(Modern("Snorlax", 50), trainer: true, trainerClass: "Leader");
        string all = $"level 5: {young}, level 80: {old}, an alpha: {alpha}, a trainer's: {trainers}, a Leader's: {leaders}";
        Assert.True(alpha > young + 10 && old > young && trainers > young + 10 && leaders > trainers, all);
        Assert.True(young < 20 && leaders < 75, all);
    }

    /// <summary>Whoever gets out of everything they read.</summary>
    private static readonly LiveTemper Wary = new(5, 100, 0, 5, 5, false, false);

    [Fact]
    public void ItWalksOutOfWhatIsSlowAndSideStepsWhatGoesAfterIt()
    {
        // Four seconds of a Fissure are walked out of, with no side-step spent
        var foe = Modern("Snorlax", 40);
        var b = Live(Modern("Golem", 60, "Fissure"), foe, mind: new LiveMind(Wary));
        Tell(b);
        Until(b, () => b.MyBody.Act == null);
        Assert.False(foe.IsFainted);
        Assert.False(Assert.Single(Of<Dodged>(b)).SideStepped);
        Assert.Equal(0, b.FoeBody.DodgeReady);

        // A Magical Leaf goes after it, so it steps aside as it comes
        b = Live(Modern("Meganium", 50, "Magical Leaf"), foe, mind: new LiveMind(Wary));
        Tell(b);
        Assert.True(b.MyBody.Act!.Shape.Follows);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
        Assert.True(Assert.Single(Of<Dodged>(b)).SideStepped);

        // While a Solar Beam gathers there is nothing to step out of; once it is laid there is
        b = Live(Modern("Meganium", 50, "Solar Beam"), foe, mind: new LiveMind(Wary));
        Tell(b);
        Assert.True(b.MyBody.Act!.Shape.Gathers > 0);
        Until(b, () => b.MyBody.Act == null);
        Assert.Equal(foe.MaxHP, foe.CurrentHP);
    }

    // ---------------------------------------------------------------- what it picks

    /// <summary>What the foe has told, by name, over so long.</summary>
    private static List<string> Tells(LiveBattle b, int seconds)
    {
        Run(b, seconds * S);
        return Of<WindingUp>(b).Where(w => w.Place == LiveBattle.Foe).Select(w => w.Move).ToList();
    }

    [Fact]
    public void ItUsesWhatWorksAndNothingThatWouldBeWasted()
    {
        // Nothing Normal at a Ghost, no healing whole, no guard with nothing coming, no knockout of a higher level
        var told = Tells(Live(Modern("Dusknoir", 80), Modern("Snorlax", 40, "Body Slam", "Crunch", "Recover", "Protect"), mind: new LiveMind(), rolls: new BattleRandom(3)), 40);
        Assert.True(told.Count > 5);
        Assert.All(told, m => Assert.Equal("Crunch", m));
        told = Tells(Live(Modern("Snorlax", 80), Modern("Golem", 40, "Fissure", "Rock Throw"), mind: new LiveMind(), rolls: new BattleRandom(3)), 30);
        Assert.True(told.Count > 5);
        Assert.DoesNotContain("Fissure", told);

        // Hurt, it heals
        var hurt = Modern("Snorlax", 40, "Crunch", "Recover");
        hurt.CurrentHP = hurt.MaxHP / 6;
        Assert.Contains("Recover", Tells(Live(Modern("Dusknoir", 80), hurt, mind: new LiveMind(), rolls: new BattleRandom(3)), 6));

        // ...itself, never the Pokémon across from it: a Heal Pulse is for somebody else (found 2027-01-02)
        foreach (string pulse in new[] { "Heal Pulse", "Floral Healing" })
        {
            var gives = Modern("Slowbro", 60, pulse, "Confusion");
            gives.CurrentHP = gives.MaxHP / 4;
            var across = Modern("Snorlax", 80);
            across.CurrentHP = across.MaxHP / 2;
            told = Tells(Live(across, gives, mind: new LiveMind(), rolls: new BattleRandom(3)), 12);
            Assert.NotEmpty(told);
            Assert.DoesNotContain(pulse, told);
        }

        // With nothing else to its name it uses that: a battle goes on, as a wild Pokémon's of turns does
        Assert.NotEmpty(Tells(Live(Modern("Dusknoir", 80), Modern("Snorlax", 40, "Body Slam"), mind: new LiveMind(), rolls: new BattleRandom(3)), 10));
    }

    [Fact]
    public void AKnockoutIsForWhoeverCantGetAway()
    {
        // Four seconds in the open are walked out of, so a trainer's Pokémon has a use for them only against one that is held
        var told = Tells(Live(new[] { Modern("Snorlax", 50) }, new[] { Modern("Golem", 50, "Fissure", "Rock Slide") }, trainer: true, mind: new LiveMind(), rolls: new BattleRandom(3)), 4);
        Assert.Equal("Rock Slide", told[0]);
        var frozen = Modern("Snorlax", 50);
        frozen.Status = StatusCondition.Freeze;
        told = Tells(Live(new[] { frozen }, new[] { Modern("Golem", 50, "Fissure", "Rock Slide") }, trainer: true, mind: new LiveMind(), rolls: new BattleRandom(3).Force(RollKind.Thaw, 4)), 8);
        Assert.Contains("Fissure", told);
    }

    [Fact]
    public void AMoveWithNoPpLeftElsewhereIsPickedAllTheSame()
    {
        var foe = Modern("Snorlax", 40, "Crunch");
        foe.Moves[0].CurrentPP = 0;
        Assert.Contains("Crunch", Tells(Live(Modern("Dusknoir", 80), foe, mind: new LiveMind(), rolls: new BattleRandom(3)), 8));
    }

    // ---------------------------------------------------------------- coming and going

    [Fact]
    public void ATrainerCallsBackWhoHasNothingForTheFoe()
    {
        // Two Electric moves at a Ground type, and a Water type behind (the routine's two times in three, looked at again after each blow)
        int switched = 0;
        for (uint seed = 1; seed <= 10; seed++)
        {
            var raichu = Modern("Raichu", 50, "Thunderbolt", "Discharge");
            var blastoise = Modern("Blastoise", 50, "Surf");
            var b = Live(new[] { Modern("Golem", 50, "Rock Throw") }, new[] { raichu, blastoise }, trainer: true, mind: new LiveMind(), rolls: new BattleRandom(seed));
            Run(b, 6 * S, t => new() { Move = t % 60 == 0 ? 1 : 0 });
            if (b.Core.At(LiveBattle.Foe).Pokemon == blastoise && !raichu.IsFainted) switched++;
        }
        Assert.True(switched >= 7, $"{switched} of 10");

        // One that has an answer stays, and a wild Pokémon is nobody's to call back
        var stays = Live(new[] { Modern("Golem", 50, "Rock Throw") }, new[] { Modern("Blastoise", 50, "Surf"), Modern("Raichu", 50, "Thunderbolt") }, trainer: true, mind: new LiveMind(), rolls: new BattleRandom(4));
        Run(stays, 3 * S);
        Assert.Equal("Blastoise", stays.Core.At(LiveBattle.Foe).Pokemon!.Species.Name);
    }

    [Fact]
    public void ATrainerWhoGetsNowhereSendsAnother()
    {
        // One Ghost move at a Normal type, which the switching routine has nothing to say about (it asks for two), and nobody is hit
        var gengar = Modern("Gengar", 50, "Shadow Ball", "Growl");
        var machamp = Modern("Machamp", 50, "Karate Chop");
        var b = Live(new[] { Modern("Snorlax", 50, "Growl") }, new[] { gengar, machamp }, trainer: true, mind: new LiveMind(), rolls: new BattleRandom(5));
        Run(b, LiveNumbers.Patience - 10);
        Assert.Same(gengar, b.Core.At(LiveBattle.Foe).Pokemon);
        Run(b, 3 * S);
        Assert.Same(machamp, b.Core.At(LiveBattle.Foe).Pokemon);
    }

    [Fact]
    public void AShyWildPokemonRunsWhenHurtAndIsGoneAtTheEdge()
    {
        LiveBattle Hurt(Pokemon foe, uint seed, bool trainer = false)
        {
            var b = Live(new[] { Modern("Emboar", 50, "Tackle") }, new[] { foe }, trainer: trainer, mind: new LiveMind(), rolls: new BattleRandom(seed));
            b.FoeBody.At = b.MyBody.At.Along(new(0, -1000), 200);
            foe.CurrentHP = foe.MaxHP / 3;
            foe.Moves.Clear();
            foe.Moves.Add(new Move(MoveDatabase.Get("Growl")!.Under(Ruleset.Modern)));
            for (int i = 0; i < 12 * S && !b.IsOver; i++)
            {
                foe.CurrentHP = Math.Max(foe.CurrentHP, 2);
                b.Step(new() { Move = b.Tick < 2 * S && b.Tick % 30 == 0 ? 1 : 0 });
            }
            return b;
        }
        int gone = 0;
        for (uint seed = 1; seed <= 20; seed++)
        {
            var b = Hurt(Modern("Pidgeot", 70), seed);
            if (b.Core.Result != BattleResult.EnemyFled) continue;
            gone++;
            // It had to get there: seven metres of arena, less where it stood
            Assert.True(b.FoeBody.At.DistanceTo(default) > b.Arena.Radius - b.FoeBody.Radius - 20);
            Assert.True(b.Tick > S);
            Assert.IsType<Ended>(b.Core.Log[^1]);
        }
        Assert.InRange(gone, 5, 19);

        for (uint seed = 1; seed <= 8; seed++)
        {
            // An alpha stands its ground, a calm one too, and a trainer's is the trainer's
            Assert.NotEqual(BattleResult.EnemyFled, Hurt(Alpha(Modern("Pidgeot", 70)), seed).Core.Result);
            Assert.NotEqual(BattleResult.EnemyFled, Hurt(Modern("Snorlax", 70), seed).Core.Result);
            Assert.NotEqual(BattleResult.EnemyFled, Hurt(Modern("Pidgeot", 70), seed, trainer: true).Core.Result);
        }
    }

    [Fact]
    public void WhoeverIsHeldDoesntGetAway()
    {
        var foe = Modern("Pidgeot", 50);
        var b = Live(Modern("Umbreon", 50, "Mean Look"), foe, mind: new Told(b => new(Walk: new(0, -1000), Flee: true)));
        b.FoeBody.At = new(0, -500);
        b.Core.At(LiveBattle.Foe).Volatile.TrappedBy = LiveBattle.Mine;
        Run(b, 5 * S);
        Assert.False(b.IsOver);
        b.Core.At(LiveBattle.Foe).Volatile.TrappedBy = null;
        Until(b, () => b.IsOver);
        Assert.Equal(BattleResult.EnemyFled, b.Core.Result);
    }
}
