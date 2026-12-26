namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>
/// Every rule of a battle that goes by turns (plan 49 · LB1): what the end of a turn bites with, heals with or counts
/// down (BattleCore.Turn.cs), and what the rules ask of "this turn", "the turn before" or "five turns". In a battle of
/// turns it is only a name, everything being due as the turn ends; in a battle on the clock each has seconds of its own,
/// with no beat they share (<see cref="Live.LiveTimes"/>, the user's ruling of 2026-12-24). A new rule that counts in
/// turns is a value at the end of its group, its seconds there and, if it is there for as long as something lasts, a
/// line of <see cref="BattleCore.RunningNow"/>.
/// </summary>
public enum Timed
{
    // ---- what bites, or gives a little back, again and again
    Poison, Toxic, Burn, Curse, Nightmare, LeechSeed, Bind, WeatherWear, SeaOfFireBurn, SaltCure, Syrup, Octolock, BadDreams, Loose,
    TerrainHeal, TaleHeal, Roots, Item, ItemHarm, Ability, Affection, Shape,

    // ---- what a Pokémon has for a while
    Sleep, Freeze, Confusion, Recharge, Truant, SlowStart,
    Taunt, Encore, Disable, HealBlock, Embargo, MagnetRise, Telekinesis, Yawn, LockOn, Charge, Rampage, Uproar, Perish,
    FairyLock, ThroatChop, LaserFocus,

    // ---- what a side, a place or the field has for a while
    Reflect, LightScreen, AuroraVeil, Mist, Safeguard, Tailwind, LuckyChant, Rainbow, SeaOfFire, Swamp,
    Wish, Ahead, Echo, Weather, Terrain, TrickRoom, Gravity, WonderRoom, MagicRoom, Tale,

    // ---- how long "this turn" and "the turn before" are
    Guard, SideGuard, Coat, Mark, IonDeluge, Roost, Blow, Acted, StagesMoved, HeadsUsed, FirstMoments, Failure, Fallen, EchoedVoice, Fusion,

    // ---- what comes over a Pokémon now and then, a roll to each of its times (plan 49 · LB2: in turns, one to each move)
    Fit, Love,

    // ---- how long a turn is to a ball that goes by them (Timer Ball, Quick Ball)
    BallTurn
}
