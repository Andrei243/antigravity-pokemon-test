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

        // What takes a Pokémon out of the fight is the shortest: nobody watches theirs stand still for five seconds more
        Timed.Sleep or Timed.Freeze or Timed.Confusion or Timed.Yawn => 1.5,
        Timed.Recharge => 2.5,
        Timed.Truant => 3,
        Timed.SlowStart => 4,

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
}
