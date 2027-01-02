using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Battle.Sim;

namespace PokemonPlatinumEngine.Battle.Live;

/// <summary>
/// The table of times of a battle on the clock (plan 49 · LB1): the seconds of every rule that counts in turns, and those
/// of the clock's own rules. The numbers are ours; <c>docs/mechanics/rulings.md</c>, "Battles in real time", has them
/// with why each is what it is, and changes with this file.
/// <para>
/// A rule's seconds are those of <b>one of its counts</b>: a bite's from one to the next, and for what lasts, the time of
/// each of the turns the rules give it, so a Light Clay's eight are eight fifths of a Reflect's five here too.
/// They begin with the thing itself, not with a beat all share.
/// </para>
/// </summary>
public sealed class LiveTimes
{
    public const int TicksPerSecond = 30;

    /// <summary>The table the game fights by.</summary>
    public static LiveTimes Default { get; } = new();

    private readonly int[] ticks = new int[Enum.GetValues<Timed>().Length];

    /// <summary>The table, or the table with a few of its times changed (a test's).</summary>
    public LiveTimes(IReadOnlyDictionary<Timed, double>? changed = null)
    {
        foreach (var rule in Enum.GetValues<Timed>())
            ticks[(int)rule] = Ticks(changed != null && changed.TryGetValue(rule, out double given) ? given : Seconds(rule));
    }

    /// <summary>The ticks of one of a rule's counts; never none.</summary>
    public int Of(Timed rule) => ticks[(int)rule];

    public static int Ticks(double seconds) => Math.Max(1, (int)Math.Round(seconds * TicksPerSecond));

    /// <summary>The seconds of one of a rule's counts.</summary>
    public static double Seconds(Timed rule) => rule switch
    {
        // What bites: an eighth every three seconds is a Pokémon gone in twenty-four, a condition that matters in a fight
        // of ten to twenty seconds and doesn't win it alone. The smaller bite of a burn comes oftener, the quarter of a
        // curse seldomer
        Timed.Poison or Timed.Toxic or Timed.LeechSeed or Timed.Nightmare or Timed.BadDreams => 3,
        Timed.Burn or Timed.Bind => 2,
        Timed.Curse => 4,
        Timed.WeatherWear or Timed.Loose => 3,
        Timed.SeaOfFireBurn or Timed.SaltCure => 2.5,
        Timed.Syrup => 2,
        Timed.Octolock => 3,
        // What gives back goes at the pace of what bites, so the two weigh against each other as they do in turns
        Timed.TerrainHeal or Timed.TaleHeal or Timed.Roots or Timed.Item or Timed.ItemHarm or Timed.Affection or Timed.Shape => 3,
        // An ability of the turn's end changes stages for good (Speed Boost, Moody): slower than any bite
        Timed.Ability => 4,

        // What takes a Pokémon out of the fight is the shortest: nobody watches theirs stand still for five seconds more.
        // A sleeper is only drowsy (LB2) and a hit wakes it, so its sleep is twice that
        Timed.Freeze or Timed.Confusion or Timed.Yawn => 1.5,
        Timed.Sleep => 3,
        Timed.Recharge => 2.5,
        Timed.Truant => 3,
        Timed.SlowStart => 4,
        // Paralysis's fit and love's are a roll about as often as a Pokémon gets a move off (every two seconds), a little seldomer
        Timed.Fit or Timed.Love => 3,

        // What holds back moves: a cooldown or two of them each
        Timed.Taunt or Timed.HealBlock or Timed.Embargo or Timed.MagnetRise or Timed.Telekinesis => 2.5,
        Timed.Encore or Timed.Disable or Timed.LockOn or Timed.Charge or Timed.Rampage or Timed.Uproar => 2,
        Timed.Perish => 5,
        Timed.FairyLock or Timed.LaserFocus => 4,
        Timed.ThroatChop => 5,

        // What a side puts up covers about three moves of a foe's, as it covers most of a battle in turns
        Timed.Reflect or Timed.LightScreen or Timed.AuroraVeil or Timed.Mist or Timed.Safeguard or Timed.LuckyChant => 3,
        Timed.Rainbow or Timed.SeaOfFire or Timed.Swamp => 3,
        Timed.Tailwind or Timed.TrickRoom => 2.5,
        Timed.Gravity or Timed.WonderRoom or Timed.MagicRoom => 3,
        // (a tale, which an ability can tell, goes with the sky it brought)
        Timed.Weather or Timed.Terrain or Timed.Tale => 4,
        // What is on its way comes while it is still remembered
        Timed.Wish => 2.5,
        Timed.Ahead => 2,
        Timed.Echo => 3,

        // "This turn": long enough to be used on purpose, short enough to be missed
        Timed.Guard or Timed.SideGuard => 1.5,
        Timed.Coat or Timed.Roost or Timed.Acted or Timed.StagesMoved or Timed.HeadsUsed or Timed.Fusion => 2,
        Timed.Mark or Timed.IonDeluge or Timed.Blow or Timed.FirstMoments or Timed.Failure or Timed.EchoedVoice => 3,
        Timed.Fallen => 4,

        Timed.BallTurn => 3,
        _ => throw new ArgumentOutOfRangeException(nameof(rule), rule, null)
    };

    // ---------------------------------------------------------------- the clock's own rules, in ticks

    /// <summary>A Pokémon stands a third of a second once its move has landed.</summary>
    public const int Recovers = 10;

    /// <summary>A flinch breaks the wind-up it catches and holds its Pokémon half a second.</summary>
    public const int Flinch = 15;

    /// <summary>A side-step: about a quarter of a second in which nothing hits, and two and a half seconds until the next.</summary>
    public const int Dodge = 8, DodgeAgain = 75;

    /// <summary>A Pokémon called back is gone after half a second, and the next call waits two.</summary>
    public const int Recall = 15, SwitchAgain = 60;

    /// <summary>The trainer's hands: three seconds between two things from the bag, a ball thrown or a try at running.</summary>
    public const int HandsFull = 90;

    /// <summary>After a faint: a foe's trainer sends the next in a second and a half; the player has five to choose, and then the next in the team's order goes.</summary>
    public const int FoeSends = 45, PlayerSends = 150;

    /// <summary>The trainer taken in by a wild Pokémon's moves three times in six seconds: their Pokémon is stunned for a second and a half.</summary>
    public const int TrainerHitsWithin = 180, TrainerHitsToStun = 3, Stun = 45;

    /// <summary>A move told and not begun for want of reach is forgotten after four seconds.</summary>
    public const int OrderLapses = 120;

    /// <summary>A wild Pokémon met from behind does nothing for two seconds.</summary>
    public const int OffGuard = 60;

    /// <summary>What a turn comes to for whoever counts them outside the battle: two seconds, about what a Pokémon takes to get a move off.</summary>
    public const int ATurn = 60;

    /// <summary>What lasts for a while and is there for that: what a move at full force makes last longer (plan 49 · LB5). Nothing that only waits to happen (a Yawn, a Wish, Perish Song) or bites.</summary>
    internal static bool Lasts(Timed rule) => rule is Timed.Reflect or Timed.LightScreen or Timed.AuroraVeil or Timed.Mist or Timed.Safeguard or Timed.LuckyChant or Timed.Tailwind
        or Timed.Weather or Timed.Terrain or Timed.TrickRoom or Timed.Gravity or Timed.WonderRoom or Timed.MagicRoom or Timed.Sleep or Timed.Confusion
        or Timed.Taunt or Timed.Encore or Timed.Disable or Timed.HealBlock or Timed.Embargo or Timed.MagnetRise or Timed.Telekinesis or Timed.LockOn or Timed.Charge;

    /// <summary>A Pokémon taken by a fit of its paralysis, or by love, or that won't do as it is told, stands a second.</summary>
    public const int Seized = 30;

    /// <summary>
    /// Two that can do nothing to one another both struggle once neither has lost any HP for half a minute: past the twenty
    /// seconds after which a trainer sends another, so that whoever has someone better on the bench has sent them.
    /// </summary>
    public const int Deadlock = 900;
}

/// <summary>
/// The other numbers of a battle on the clock (plan 49 · LB2), to be judged with the table above once two minds fight
/// (LB3) and changed here alone: the rule a move's row is written by (<see cref="LiveMoves.ByTheRule"/>; the rows written by
/// hand hold their own), what lengthens or shortens every battle, and what conditions, abilities and items come to where a
/// roll or a turn's order was their whole effect. Shares are in hundredths. <c>docs/mechanics/rulings.md</c> has them too.
/// </summary>
public static class LiveNumbers
{
    /// <summary>Raised when a rule of the clock changes and no number does, so that a battle recorded under the old rule is refused (<c>RecordedLive.RulesNow</c> reads every field here).</summary>
    public const int Revision = 2;

    // ---------------------------------------------------------------- the rule of a move's row

    /// <summary>A shape's reach past its user, half its width, its wind-up and its way there in seconds.</summary>
    public static readonly (int Reach, int Half, double WindUp, double Travel) Strike = (120, 55, 0.4, 0), Line = (850, 45, 0.6, 0.33), Fan = (600, 110, 0.65, 0.33),
        Circle = (700, 130, 0.73, 0.33), Round = (0, 300, 0.67, 0.13), Self = (0, 0, 0.33, 0);

    /// <summary>What each point of accuracy under a hundred puts on the wind-up, in seconds: Thunder's seventy a third of a second.</summary>
    public const double WindUpPerMiss = 0.011;

    /// <summary>The wind-up of a move that goes first in a turn, and of one that goes last.</summary>
    public const int QuickShare = 50, SlowShare = 150;

    /// <summary>What a turn spent getting ready comes to, in seconds, before the wind-up.</summary>
    public const double Gathers = 1.33;

    /// <summary>A second and a half away and a thirtieth more for every point of power; six seconds for a move that only gives something.</summary>
    public const double CooldownBase = 1.5, CooldownPerPower = 1.0 / 30, StatusCooldown = 6;

    /// <summary>What a power worked out as the move lands counts as (Grass Knot, Flail).</summary>
    public const int PowerUnknown = 70;

    // ---------------------------------------------------------------- how long a battle is

    /// <summary>Every cooldown, the hand rows' too: above a hundred makes every battle longer.</summary>
    public const int CooldownShare = 100;

    /// <summary>
    /// What everything that hurts comes to, in hundredths of what it is in a turn (the user, 2026-12-26): a move's hit, what
    /// bites by its own seconds, a hazard, a crash. What a Pokémon pays (a Substitute's quarter, Struggle's) is whole, and
    /// so is a move that is no strength but an outcome (a one-hit knockout, half of what is left).
    /// </summary>
    public const int DamageShare = 60;

    /// <summary>An amount of damage at that share, a point of it at the least.</summary>
    public static int Shared(int damage) => damage <= 0 ? damage : Math.Max(1, damage * DamageShare / 100);

    // ---------------------------------------------------------------- what stood for a roll or the turn's order

    /// <summary>The least and the most a shape's width comes to by accuracy, evasion and all that touches them.</summary>
    public const int Narrowest = 50, Widest = 150;

    /// <summary>The wind-up of a move its user's ability or item puts first (Prankster, a Quick Claw), and of one they put last (Stall, a Lagging Tail).</summary>
    public const int Hastened = 50, Lagged = 150;

    /// <summary>How far a confused Pokémon's move goes astray, as the sine and cosine of sixty degrees in thousandths.</summary>
    public const int StraySine = 866, StrayCosine = 500;

    /// <summary>A drowsy Pokémon's pace, and what its cooldowns come to.</summary>
    public const int DrowsyPace = 60, DrowsyCooldown = 150;

    /// <summary>What a foe's Pressure puts on the cooldown of a move aimed at it, for each PP it would take.</summary>
    public const int PressureShare = 25;

    /// <summary>What Spite and a Grudge put on the cooldown of the move they take from, in seconds.</summary>
    public const double Spite = 6, Grudge = 15;

    /// <summary>What an Eerie Spell puts on it: the three PP it takes in a turn, by what Spite's four come to.</summary>
    public const double EerieSpell = 4.5;

    // ---------------------------------------------------------------- the Mega gauge (LB5, LiveGauge)

    /// <summary>
    /// A gauge full, which is also the ticks a Mega Evolution lasts: one a tick, twenty seconds. A blow landed gives a fifth
    /// of it and a move that gives something a tenth, so some five landings fill it; a move at full force takes a third.
    /// </summary>
    public const int GaugeFull = 600, GaugeByABlow = 120, GaugeByAGift = 60, GaugeOfAForce = 200;

    /// <summary>A move at full force: its damage in hundredths, and what is added to how long what it brings lasts, in hundredths.</summary>
    public const int ForceDamage = 125, ForceLasts = 25;

    // ---------------------------------------------------------------- the minds (LB3, LiveMind)

    /// <summary>
    /// The four ways a Pokémon is led: the ticks until it reads a wind-up; what is added to its share of those it gets out
    /// of; how far each move's worth is clouded as it picks; the least and the most ticks it waits between two moves.
    /// </summary>
    public static readonly (int Notices, int Evades, int Clouded, int Least, int Most) WildsMind = (9, 0, 60, 15, 45), AlphasMind = (7, 30, 40, 8, 25),
        TrainersMind = (7, 20, 30, 8, 25), MastersMind = (5, 35, 15, 4, 14);

    /// <summary>What everyone gets out of, in a hundred wind-ups read while standing in them: five, one more every four levels, and never more than so many.</summary>
    public const int EvadesBase = 5, LevelsPerEvade = 4, EvadesMost = 75;

    /// <summary>A shy wild Pokémon hit and under so many hundredths of its HP makes off so many times in a hundred, and is gone at so many centimetres from the edge.</summary>
    public const int FleesUnder = 40, FleesOdds = 50, EdgeOfTheArena = 15;

    /// <summary>With nothing worth using back, the ticks until it looks again; and the least it goes round one way.</summary>
    public const int LooksAgain = 10, TurnsRoundLeast = 30;

    /// <summary>How near and how far it keeps with every move away, in centimetres, and its pace going round, in hundredths.</summary>
    public const int StandsLeast = 180, StandsMost = 480, Strolls = 33;

    /// <summary>A trainer whose Pokémon hasn't brought its foe any lower for so many ticks sends another.</summary>
    public const int Patience = 600;

    /// <summary>A move that gives something and came to nothing is left alone for so many ticks.</summary>
    public const int LeavesAFailure = 450;

    /// <summary>How likely a mind takes a move to land, in hundredths: at once, less for each second it is there to be read, never less than so much; and one that goes after its target.</summary>
    public const int LandsAtOnce = 95, LandsLessASecond = 24, LandsLeast = 10, LandsFollowing = 85;

    /// <summary>What a move is worth to a mind, in hundredths of what the foe has left: a knockout; a condition given; health, of a hundred missing, and from how much missing; a guard with something coming; anything else a move gives, and how much less for each stage it has already.</summary>
    public const int WorthAKnockout = 150, WorthOfACondition = 24, WorthOfHealth = 60, HealsFrom = 35, WorthOfAGuard = 40, WorthOfAGift = 14, WorthLessAStage = 4;

    /// <summary>What each point the trainer AI's routines put on a move is worth, and the mark-down from which it would fail.</summary>
    public const int WorthOfASay = 3, WouldFail = -8;
}
