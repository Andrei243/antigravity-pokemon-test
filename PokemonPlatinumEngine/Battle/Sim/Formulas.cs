using System;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>
/// Platinum's own arithmetic, taken from the decompilation's battle code (<c>src/battle/</c>). It works in whole
/// numbers and rounds down after every step, and the order of the steps is part of the rule: two bonuses of a
/// half are not one bonus of five quarters. Everything here is a pure function, so a test can hold a number
/// against the original's by hand.
/// </summary>
public static class Formulas
{
    // sStatStageBoosts (battle_lib.c): a stat at stage −6 … +6 is × numerator / denominator
    private static readonly (int Num, int Den)[] StatStages =
    {
        (10, 40), (10, 35), (10, 30), (10, 25), (10, 20), (10, 15), (10, 10), (15, 10), (20, 10), (25, 10), (30, 10), (35, 10), (40, 10)
    };

    // HitRateByStage (include/data/hit_rate_stages.h): accuracy minus evasion, −6 … +6
    private static readonly (int Num, int Den)[] HitRates =
    {
        (33, 100), (36, 100), (43, 100), (50, 100), (60, 100), (75, 100), (1, 1), (133, 100), (166, 100), (2, 1), (233, 100), (133, 50), (3, 1)
    };

    /// <summary>A stat after its stage (−6 to +6).</summary>
    public static int Staged(int stat, int stage)
    {
        var (num, den) = StatStages[Math.Clamp(stage, -6, 6) + 6];
        return stat * num / den;
    }

    /// <summary>
    /// A value times a bonus, as the original writes its bonuses: in hundredths, rounded down
    /// (<c>× 150 / 100</c>, <c>× (100 + power) / 100</c>). The hooks of abilities and items give their bonus as a
    /// plain factor (1.5, 1.2, 0.5); this is where it becomes the whole-number step.
    /// </summary>
    public static int Scale(int value, float factor) => factor == 1f ? value : (int)((long)value * (int)MathF.Round(factor * 100f) / 100);

    /// <summary>
    /// <c>BattleSystem_Divide</c>: a division that never rounds a hit away to nothing (anything but zero stays at
    /// least one).
    /// </summary>
    public static int Divide(int dividend, int divisor)
    {
        if (dividend == 0) return 0;
        int result = dividend / divisor;
        return result == 0 ? Math.Sign(dividend) : result;
    }

    /// <summary>
    /// The heart of <c>BattleSystem_CalcMoveDamage</c>: the attacking stat times the power times
    /// (2 × level / 5 + 2), over the defending stat, over 50; halved by a burn, cut to three quarters when the
    /// move hits more than one Pokémon; plus 2.
    /// </summary>
    public static int BaseDamage(int level, int power, int attack, int defense, bool burned, bool spread) =>
        BaseDamage(level, power, attack, defense, burned, spread, screened: false, sharedScreen: false, BattleWeather.None, PokemonType.Normal,
            dimmedBeam: false, flashFire: false);

    /// <summary>
    /// The same with the field in it, each in the original's place: after a burn's halving a screen halves the
    /// hit (two thirds when two Pokémon stand behind it); after the cut for hitting several, rain halves Fire and
    /// adds half to Water and the sun does the opposite; Solar Beam is halved under any sky but a clear or a
    /// sunny one; Flash Fire adds half to a Fire move; and only then the 2.
    /// </summary>
    public static int BaseDamage(int level, int power, int attack, int defense, bool burned, bool spread, bool screened, bool sharedScreen,
        BattleWeather weather, PokemonType moveType, bool dimmedBeam, bool flashFire)
    {
        // In a long, so that no stat, power or level any rules allow can overflow it (plan 18 · W4); every step is the
        // whole number it was, so nothing under 100 moves
        int damage = Fit((long)attack * power * (level * 2 / 5 + 2) / Math.Max(1, defense) / 50);
        if (burned) damage /= 2;
        if (screened) damage = sharedScreen ? damage * 2 / 3 : damage / 2;
        if (spread) damage = damage * 3 / 4;
        if (weather == BattleWeather.Rain)
        {
            if (moveType == PokemonType.Fire) damage /= 2;
            else if (moveType == PokemonType.Water) damage = damage * 15 / 10;
        }
        if (dimmedBeam) damage /= 2;
        if (weather == BattleWeather.Sun)
        {
            if (moveType == PokemonType.Fire) damage = damage * 15 / 10;
            else if (moveType == PokemonType.Water) damage /= 2;
        }
        if (flashFire) damage = damage * 15 / 10;
        return damage + 2;
    }

    /// <summary>
    /// <c>BattleSystem_CalcDamageVariance</c>: a hit is 100 hundredths of itself less the roll (0 to 15), and never
    /// less than one.
    /// </summary>
    public static int Variance(int damage, int roll)
    {
        if (damage == 0) return 0;
        return Math.Max(1, damage * (100 - roll) / 100);
    }

    // ---- The modern damage formula's arithmetic (plan 06 · R19c; Pokémon Showdown's, generation 5 on)

    /// <summary>A bonus as the later games write it, in 4096ths of the value: 1.5 is 6144, 1.3 is 5324 (rounded down, as a Life Orb's is).</summary>
    public static int In4096ths(float factor) => (int)MathF.Floor(factor * 4096f + 0.0001f);

    /// <summary>
    /// <c>pokeRound</c> of <paramref name="numerator"/> / 4096: rounded half down, so that exactly a half goes down
    /// and anything over it goes up.
    /// </summary>
    public static long RoundHalfDown(long numerator, long denominator = 4096)
    {
        long whole = numerator / denominator, rest = numerator % denominator;
        return rest * 2 > denominator ? whole + 1 : whole;
    }

    /// <summary>
    /// <c>chainMods</c>: several bonuses in 4096ths made one, each step rounded half up (<c>(M × mod + 2048) &gt;&gt; 12</c>)
    /// and the whole held between <paramref name="least"/> and <paramref name="most"/>.
    /// </summary>
    public static int Chain(System.Collections.Generic.IEnumerable<int> mods, int least, int most)
    {
        long m = 4096;
        foreach (int mod in mods)
            if (mod != 4096) m = (m * mod + 2048) >> 12;
        return (int)Math.Clamp(m, least, most);
    }

    /// <summary>A value times one bonus in 4096ths, rounded half down (a spread hit's 3072, the weather's 6144 and 2048).</summary>
    /// <summary>
    /// The most a hit's damage is carried as between the formula's steps (plan 46 · CP15, the overflow check at level
    /// 300): 2^28, past any Pokémon's HP by five orders and far from an int's end, so that what follows (a critical
    /// hit's half again, a modifier's 4096ths in a long) can't overflow whatever the level, stats and modifiers. Nothing
    /// any battle ever hit for was near it, so no hit's number moved.
    /// </summary>
    public const int MostDamage = 1 << 28;

    /// <summary>A step of the formula, worked in a long, held under <see cref="MostDamage"/>.</summary>
    private static int Fit(long damage) => (int)Math.Min(damage, MostDamage);

    public static int Modify(int value, int mod) => (int)RoundHalfDown((long)value * mod);

    /// <summary>
    /// The base damage of the later games (<c>getBaseDamage</c>): (2 × level / 5 + 2) × power × attack / defence / 50,
    /// each step rounded down, + 2. The burn, the screens and the weather are not in it.
    /// </summary>
    public static int ModernBaseDamage(int level, int power, int attack, int defense) =>
        Fit((long)(level * 2 / 5 + 2) * power * attack / Math.Max(1, defense) / 50) + 2;

    /// <summary>
    /// What one roll comes to in the later games (<c>getFinalDamage</c>): the roll (<paramref name="roll"/> 0 the
    /// strongest, as <see cref="Variance"/>'s), the same-type bonus rounded half down, the type chart rounded down, a
    /// burn's halving, then the final modifiers, rounded half down and never less than one.
    /// </summary>
    public static int ModernFinalDamage(int baseDamage, int roll, int stab, float effectiveness, bool burned, int finalMod, bool rolled = true)
    {
        long damage = rolled ? (long)baseDamage * (100 - roll) / 100 : baseDamage;
        if (stab != 4096) damage = RoundHalfDown(damage * stab);
        damage = (long)Math.Floor(damage * (double)effectiveness);
        if (burned) damage /= 2;
        long scaled = damage * finalMod;
        return scaled < 4096 ? 1 : Fit(RoundHalfDown(scaled));
    }

    /// <summary>
    /// The hit rate of a move before abilities and items (<c>BattleControllerPlayer_CheckMoveHitAccuracy</c>):
    /// its accuracy by the user's accuracy stage less the target's evasion stage. A move hits when a roll of 100
    /// comes out below the final rate.
    /// </summary>
    public static int HitRate(int accuracy, int accuracyStage, int evasionStage)
    {
        var (num, den) = HitRates[Math.Clamp(accuracyStage - evasionStage, -6, 6) + 6];
        return accuracy * num / den;
    }

    /// <summary>
    /// <c>Battler_CanEscape</c>: a Pokémon as fast as the foe always gets away. A slower one gets away when
    /// speed × 128 / the foe's speed + 30 for each earlier try, kept to one byte as the original keeps it, is more
    /// than a roll of 256.
    /// </summary>
    public static bool Escapes(int speed, int foeSpeed, int earlierTries, int roll)
    {
        if (speed >= foeSpeed) return true;
        int escape = (speed * 128 / Math.Max(1, foeSpeed) + earlierTries * 30) & 0xFF;
        return escape > roll;
    }

    /// <summary>
    /// <c>BtlCmd_CalcExpGain</c>: the foe's base EXP times its level over 7, shared among the Pokémon that fought
    /// it and are still standing. With an Exp. Share in the party half goes to those who fought and half to the
    /// holders. Nobody's share is less than one.
    /// </summary>
    public static (int Fought, int Shared) ExpShares(int baseExp, int level, int fought, int holders)
    {
        int exp = baseExp * level / 7;
        if (holders > 0)
            return (fought > 0 ? Math.Max(1, exp / 2 / fought) : 0, Math.Max(1, exp / 2 / holders));
        return (fought > 0 ? Math.Max(1, exp / fought) : 0, 0);
    }

    /// <summary>
    /// What one Pokémon gets of it: half as much again with a Lucky Egg, again from a trainer's Pokémon, and again
    /// for a Pokémon that came from another trainer (<c>BattleSystem_PokemonIsOT</c>), or seven tenths more for one
    /// from a game in another language (plan 06 · R12: the Meister's Magikarp), each step rounded down.
    /// </summary>
    public static int ExpFor(int share, bool luckyEgg, bool trainerBattle, bool traded = false, bool foreign = false)
    {
        if (luckyEgg) share = share * 150 / 100;
        if (trainerBattle) share = share * 150 / 100;
        if (traded) share = share * (foreign ? 170 : 150) / 100;
        return share;
    }

    /// <summary>
    /// The modern rules' EXP (Generation 7 on): the foe's base EXP times its level over 5, halved for a Pokémon
    /// that didn't fight, scaled by <c>((2L + 10) / (L + Lp + 10))^2.5</c> (L the foe's level, Lp the gainer's),
    /// plus one; then half as much again for one from another trainer, again with a Lucky Egg, and a fifth more
    /// for one past the level it would evolve at. Each step is rounded down.
    /// </summary>
    public static int ScaledExp(int baseExp, int foeLevel, int level, bool fought, bool traded, bool luckyEgg, bool pastEvolution, bool foreign = false)
    {
        double scale = Math.Pow((2.0 * foeLevel + 10) / (foeLevel + level + 10), 2.5);
        int exp = (int)Math.Floor(baseExp * foeLevel / 5.0 / (fought ? 1 : 2) * scale) + 1;
        if (traded) exp = exp * (foreign ? 170 : 150) / 100;
        if (luckyEgg) exp = exp * 150 / 100;
        if (pastEvolution) exp = exp * 120 / 100;
        return exp;
    }

    /// <summary>
    /// <c>BattleSystem_CalcMoneyPenalty</c>: what losing costs. The team's highest level, times 4, times the badges'
    /// step (2, 4, 6, 9, 12, 16, 20, 25, 30 for none to eight), and never more than the player has.
    /// </summary>
    public static int MoneyPenalty(int highestLevel, int badges, int money)
    {
        int[] steps = { 2, 4, 6, 9, 12, 16, 20, 25, 30 };
        int penalty = highestLevel * 4 * steps[Math.Clamp(badges, 0, steps.Length - 1)];
        return Math.Min(penalty, Math.Max(0, money));
    }

    /// <summary>
    /// The first half of <c>BattleScript_CalcCatchShakes</c>: the catch rate from the species' rate, the ball
    /// (in tenths), how hurt the Pokémon is and its condition. 255 or more is a certain catch.
    /// </summary>
    public static int CatchRate(int speciesRate, int ballTenths, int maxHp, int hp, StatusCondition status)
    {
        long rate = (long)(speciesRate * ballTenths / 10) * (maxHp * 3 - hp * 2) / (maxHp * 3);
        if (status is StatusCondition.Sleep or StatusCondition.Freeze) rate *= 2;
        if (status is StatusCondition.Poison or StatusCondition.Toxic or StatusCondition.Burn or StatusCondition.Paralyze) rate = rate * 15 / 10;
        return (int)Math.Min(rate, int.MaxValue);
    }

    /// <summary>
    /// The second half: what each of the four shakes is rolled against (a roll of 65,536 below it holds).
    /// (255 × 65,536 / rate), its square root taken twice, each time rounded down, then 1,048,560 over that.
    /// </summary>
    public static int ShakeRate(int catchRate)
    {
        uint root = WholeRoot(WholeRoot((0xFFu << 16) / (uint)Math.Max(1, catchRate)));
        return (int)((0xFFFFu << 4) / Math.Max(1u, root));
    }

    // The console's divider gives a square root in whole numbers
    private static uint WholeRoot(uint n) => (uint)Math.Floor(Math.Sqrt(n));

    /// <summary>
    /// What the caught count makes of a critical capture's chance (plan 40 · GE5; Generation 6 on, the later games'
    /// Pokédex modifier), in tenths: nothing to 30 species caught, a half to 150, the whole to 300, one and a half to 450,
    /// twice to 600 and two and a half beyond.
    /// </summary>
    public static int CriticalCaptureTenths(int caught) => caught switch
    {
        > 600 => 25,
        > 450 => 20,
        > 300 => 15,
        > 150 => 10,
        > 30 => 5,
        _ => 0
    };

    /// <summary>
    /// A critical capture's chance out of 256 (plan 40 · GE5; Generation 6 on): the catch rate, at most 255, times the caught
    /// count's share (<see cref="CriticalCaptureTenths"/>), twice with the Catching Charm, over 6, rounded down once at the
    /// end. A roll of 256 below it makes the throw a critical capture: one shake check in place of four.
    /// </summary>
    public static int CriticalCapture(int catchRate, int caught, bool catchingCharm) =>
        (int)((long)Math.Clamp(catchRate, 0, 255) * CriticalCaptureTenths(caught) * (catchingCharm ? 2 : 1) / 60);

    /// <summary>
    /// A ball's strength in tenths (<c>sBasicBallMod</c> and the special balls of
    /// <c>BattleScript_CalcCatchShakes</c>). A Master Ball is not here: it catches whatever the rolls say.
    /// </summary>
    public static int BallTenths(string ball, Pokemon target, int turn, BattleConditions conditions, bool? night = null) => ball switch
    {
        "Ultra Ball" => 20,
        "Great Ball" or "Safari Ball" => 15,
        "Net Ball" when HasType(target, PokemonType.Water) || HasType(target, PokemonType.Bug) => 30,
        "Dive Ball" when conditions.Terrain == BattleTerrain.Water => 35,
        "Nest Ball" when target.Level < 40 => Math.Max(10, 40 - target.Level),
        "Repeat Ball" when conditions.HasCaught(target.Species) => 30,
        "Timer Ball" => Math.Min(40, 10 + turn),
        "Dusk Ball" when (night ?? conditions.Night) || conditions.Terrain == BattleTerrain.Cave => 35,
        "Quick Ball" when turn < 1 => 40,
        _ => 10
    };

    private static bool HasType(Pokemon p, PokemonType type) => p.HasType(type);
}

/// <summary>Where a battle is fought, as far as a rule asks (the Dive and Dusk Balls today).</summary>
/// <summary>
/// The ground a battle is fought on, in the original's terms (<c>enum BattleTerrain</c>): what the Dive and
/// Dusk Balls, Camouflage, Nature Power and Secret Power go by. The game picks it from the tile under the player
/// and the area's battle background (<c>GameEngine.TerrainAt</c>). <see cref="Special"/> stands for the
/// League's rooms, the Distortion World and the Battle Frontier, which the original lists one by one; a puddle
/// and a bridge are in its tables but nothing in Platinum picks them.
/// </summary>
public enum BattleTerrain { Plain, Sand, Grass, Puddle, Mountain, Cave, Snow, Water, Ice, Building, GreatMarsh, Bridge, Special }

/// <summary>What a battle's rules need to know of the world outside it.</summary>
public sealed class BattleConditions
{
    public BattleTerrain Terrain { get; init; }

    /// <summary>It is night or late night by the game's clock.</summary>
    public bool Night { get; init; }

    /// <summary>Whether the player has caught one of a species before (the Repeat Ball).</summary>
    public Func<PokemonSpecies, bool> HasCaught { get; init; } = _ => false;

    /// <summary>The weather of the place: a battle fought under it opens with it, and it stays.</summary>
    public BattleWeather Weather { get; init; }

    /// <summary>The place bends the order of things: the battle opens with five turns of Trick Room.</summary>
    public bool TrickRoom { get; init; }

    /// <summary>How many badges the player has: what a traded Pokémon obeys by, and what losing costs (plan 06 · R10).</summary>
    public int Badges { get; init; }

    /// <summary>The player's money, which a loss takes a share of.</summary>
    public int Money { get; init; }

    /// <summary>Who the player is, as a Pokémon's original trainer is marked: one marked otherwise is someone else's. Null takes every Pokémon for the player's own.</summary>
    public TrainerMark? Player { get; init; }

    /// <summary>
    /// An inverse battle (plan 14 · B1; <c>docs/mechanics/rulings.md</c>, "Formats of the later games"): the type
    /// chart is turned round for the whole battle (<see cref="TypeChart.GetEffectiveness"/>). It is handed in with
    /// the battle's other conditions and never changes while the battle runs; <see cref="FieldState.Inverse"/> is
    /// where the rules read it, and a <see cref="BattleRecord"/> keeps it.
    /// </summary>
    public bool Inverse { get; init; }

    /// <summary>The wild Pokémon was hooked on a rod (plan 06 · R28a: what the Lure Ball asks).</summary>
    public bool Fishing { get; init; }

    /// <summary>
    /// The one ball the battle may throw, and nothing else from the bag (plan 15 · E5: the Bug-Catching Contest's
    /// Sport Ball). The battle is fought with the player's own Pokémon, the balls counted by <c>SpecialBalls</c>, and a
    /// catch is the contest's, not the team's. Null in every other battle, where that ball is refused.
    /// </summary>
    public string? OnlyBall { get; init; }

    /// <summary>
    /// The highest level a wild Pokémon may be caught at now (plan 33 · GL2; Sword and Shield's rule for the Wild Area's
    /// strong Pokémon): Galar's row of <see cref="Models.CatchLimits"/> by the region's badges held, nought for none, which
    /// is every battle outside Galar. A ball is refused for a wild Pokémon above it (<c>BattleCore.WhyNotItem</c>).
    /// </summary>
    public int CatchCeiling { get; init; }

    /// <summary>
    /// The wild Pokémon was met from behind (plan 10 · F5: one seen in the grass, walked into while it faced away).
    /// Under rules with <see cref="Ruleset.BackStrikes"/> it loses its first turn (Legends: Arceus); Platinum's never read it.
    /// </summary>
    public bool Surprised { get; init; }

    /// <summary>
    /// A sky battle (plan 14 · B2; <c>docs/mechanics/rulings.md</c>, "Sky battles"): fought in the air by Pokémon that fly
    /// or float alone (<see cref="Data.SkyBattles.CanFly"/>), the moves that need the ground refused
    /// (<see cref="Data.SkyBattles.Grounded"/>). Handed in with the battle's other conditions and never changed while it
    /// runs; a <see cref="BattleRecord"/>'s file keeps it.
    /// </summary>
    public bool InTheAir { get; init; }

    /// <summary>
    /// A battle fought in Hisui (plan 23 · Z19; <c>docs/mechanics/rulings.md</c>, "Battle styles"): a mastered move may be
    /// used in the strong or the agile style, under rules with <see cref="Data.Ruleset.BattleStyles"/>. Handed in with the
    /// battle's other conditions and never changed while it runs; a <see cref="BattleRecord"/>'s file keeps it.
    /// </summary>
    public bool Styles { get; init; }

    /// <summary>
    /// A trial's totem battle (plan 23 · Z6; <c>docs/mechanics/rulings.md</c>, "Totems and their aura"): the first wild
    /// Pokémon is the totem, which takes these stat stages as the battle opens, calls an ally that always answers on its
    /// first action and can't be caught. Null in every other battle. Handed in with the battle's other conditions and
    /// never changed while it runs; a <see cref="BattleRecord"/>'s file keeps it.
    /// </summary>
    public TotemAura? TotemAura { get; init; }

    /// <summary>
    /// The player has entered a region's Hall of Fame, any region's (the user's ruling of 2026-12-22): every Pokémon obeys a
    /// Champion, traded or not, whatever its level and however few Badges the region stood in has given
    /// (<c>BattleCore.Disobeys</c>). Off unless given; a record's file keeps it.
    /// </summary>
    public bool Champion { get; init; }

    /// <summary>
    /// How many species the player has caught (plan 40 · GE5): the National Pokédex's count, species of our own left out
    /// (<see cref="Models.Pokedex.CaughtCount"/>), which a critical capture's chance is read by under the modern rules
    /// (<see cref="Formulas.CriticalCapture"/>). 0 unless given, which gives no critical capture; a record's file keeps it.
    /// </summary>
    public int CaughtSpecies { get; init; }

    /// <summary>
    /// The Catching Charm is in the player's bag (plan 40 · GE5, <see cref="Models.Charms"/>): a critical capture's chance
    /// is doubled before it is divided. Off unless given; a record's file keeps it.
    /// </summary>
    public bool CatchingCharm { get; init; }

    /// <summary>
    /// The Exp. Charm is in the player's bag (plan 40 · GE5): every EXP the battle gives the player's Pokémon is half as much
    /// again, after a crossed region's half and before Easy's (<c>BattleCore.Give</c>). Off unless given; a record's file keeps it.
    /// </summary>
    public bool ExpCharm { get; init; }

    /// <summary>
    /// The powers in force as the battle began (plan 36 · TR7, <see cref="Models.PowerSet"/>): EXP and effort in
    /// <c>BattleCore.Give</c>, prize money in <c>BattleCore.PrizeMoney</c>, the catch rate in <c>CatchCalculator.Shakes</c>.
    /// Null unless given, which changes nothing (every battle a test or a tool makes, and Platinum's); fixed for the battle,
    /// and a record's file keeps it.
    /// </summary>
    public Models.PowerSet? Powers { get; init; }
}
