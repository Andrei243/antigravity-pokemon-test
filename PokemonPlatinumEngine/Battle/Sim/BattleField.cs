using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>
/// The weather over a battle. Fog only ever comes from the field outside: no move or ability starts it. The later
/// games' join at the end (plan 06 · R19b): snow, which takes hail's place under the modern rules
/// (<see cref="Data.Ruleset.SnowInPlaceOfHail"/>), and the three strong weathers of the primal Pokémon and Mega
/// Rayquaza, which never wear off and keep every other weather away (<see cref="FieldState.WeatherIsStrong"/>).
/// </summary>
public enum BattleWeather { None, Rain, Sandstorm, Sun, Hail, Fog, Snow, HarshSun, HeavyRain, StrongWinds }

/// <summary>
/// What a side of the field can have (plan 25 · Y2): a screen, a veil, a wind or a chant up, or something lying at
/// its feet. The log tells of each as it comes and goes (<see cref="SideConditionChanged"/>); the later games' Aurora
/// Veil and Sticky Web joined at the end (plan 06 · R19b).
/// </summary>
public enum SideCondition { Reflect, LightScreen, Mist, Safeguard, Tailwind, LuckyChant, Spikes, ToxicSpikes, StealthRock, AuroraVeil, StickyWeb, Rainbow, SeaOfFire, Swamp, GMaxSteelsurge, GMaxWildfire, GMaxCannonade, GMaxVineLash, GMaxVolcalith }

/// <summary>
/// What the whole field can be under besides its weather (<see cref="FieldConditionChanged"/>): Trick Room, Gravity,
/// the later games' four terrains (plan 06 · R19b), of which the field has one at a time (<see cref="FieldState.Terrain"/>),
/// and Wonder Room and Magic Room (plan 06 · R25).
/// </summary>
public enum FieldCondition { TrickRoom, Gravity, ElectricTerrain, GrassyTerrain, MistyTerrain, PsychicTerrain, WonderRoom, MagicRoom }

/// <summary>What can wait for a place, whoever stands there when it arrives (<see cref="PlaceConditionChanged"/>).</summary>
public enum PlaceCondition { Wish, FutureSight, DoomDesire }

/// <summary>What one side of the field has up: screens, veils and what lies scattered at its feet.</summary>
public sealed class SideState
{
    /// <summary>
    /// How much of a condition the side has: the layers of Spikes (0 to 3) and of Toxic Spikes (0 to 2), 1 or 0 for
    /// everything else. What a <see cref="SideConditionChanged"/> carries, and what the screen's look is held to.
    /// </summary>
    public int Layers(SideCondition condition) => condition switch
    {
        SideCondition.Reflect => Reflect ? 1 : 0,
        SideCondition.LightScreen => LightScreen ? 1 : 0,
        SideCondition.Mist => Mist ? 1 : 0,
        SideCondition.Safeguard => Safeguard ? 1 : 0,
        SideCondition.Tailwind => Tailwind ? 1 : 0,
        SideCondition.LuckyChant => LuckyChant ? 1 : 0,
        SideCondition.Spikes => Spikes,
        SideCondition.ToxicSpikes => ToxicSpikes,
        SideCondition.StealthRock => StealthRock ? 1 : 0,
        SideCondition.AuroraVeil => AuroraVeil ? 1 : 0,
        SideCondition.StickyWeb => StickyWeb ? 1 : 0,
        SideCondition.Rainbow => Rainbow ? 1 : 0,
        SideCondition.SeaOfFire => SeaOfFire ? 1 : 0,
        SideCondition.Swamp => Swamp ? 1 : 0,
        SideCondition.GMaxSteelsurge => GMaxSteelsurge ? 1 : 0,
        SideCondition.GMaxWildfire => GMaxWildfireTurns > 0 ? 1 : 0,
        SideCondition.GMaxCannonade => GMaxCannonadeTurns > 0 ? 1 : 0,
        SideCondition.GMaxVineLash => GMaxVineLashTurns > 0 ? 1 : 0,
        SideCondition.GMaxVolcalith => GMaxVolcalithTurns > 0 ? 1 : 0,
        _ => 0
    };

    public int ReflectTurns, LightScreenTurns, MistTurns, SafeguardTurns, TailwindTurns, LuckyChantTurns;

    /// <summary>Aurora Veil (plan 06 · R19b): Reflect and Light Screen at once, five turns or eight with a Light Clay.</summary>
    public int AuroraVeilTurns;

    /// <summary>Sticky Web (plan 06 · R19b): whoever comes in on the ground here loses a stage of Speed.</summary>
    public bool StickyWeb;

    /// <summary>Follow Me: the foes' moves aimed at one Pokémon of this side go to whoever stands here instead, this turn.</summary>
    public Place? FollowMe { get; internal set; }

    /// <summary>Layers of Spikes (up to three) and of Toxic Spikes (up to two), and whether Stealth Rock floats there.</summary>
    public int Spikes, ToxicSpikes;
    public bool StealthRock;

    public bool Reflect => ReflectTurns > 0;
    public bool LightScreen => LightScreenTurns > 0;
    public bool Mist => MistTurns > 0;
    public bool Safeguard => SafeguardTurns > 0;
    public bool Tailwind => TailwindTurns > 0;
    public bool LuckyChant => LuckyChantTurns > 0;
    public bool AuroraVeil => AuroraVeilTurns > 0;

    /// <summary>
    /// What two Pledges together leave for four turns (plan 06 · R25's leftovers; Showdown's waterpledge, firepledge
    /// and grasspledge side conditions): a rainbow over the side whose Water and Fire Pledges met (its moves' side
    /// effects twice as likely), a sea of fire round the side the Fire and Grass Pledges struck (an eighth of every
    /// Pokémon's HP that isn't a Fire type at each turn's end) and a swamp round the side the Grass and Water Pledges
    /// struck (a quarter of its Speed).
    /// </summary>
    public int RainbowTurns, SeaOfFireTurns, SwampTurns;
    public bool Rainbow => RainbowTurns > 0;
    public bool SeaOfFire => SeaOfFireTurns > 0;
    public bool Swamp => SwampTurns > 0;

    /// <summary>
    /// G-Max Steelsurge's sharp steel (plan 06 · R22; Showdown's gmaxsteelsurge): whoever comes in here takes what
    /// Stealth Rock would do if it were of the Steel type. Defog and Rapid Spin clear it, as they clear Stealth Rock.
    /// </summary>
    public bool GMaxSteelsurge;

    /// <summary>
    /// What G-Max Wildfire, Cannonade, Vine Lash and Volcalith leave round the other side for four turns (plan 06 ·
    /// R22): a sixth of every Pokémon's HP that isn't of the move's type, at each turn's end.
    /// </summary>
    public int GMaxWildfireTurns, GMaxCannonadeTurns, GMaxVineLashTurns, GMaxVolcalithTurns;
}

/// <summary>
/// What waits for a place on the field whoever stands there when it arrives: a Wish, and a Future Sight or Doom
/// Desire on its way.
/// </summary>
public sealed class PlaceState
{
    /// <summary>Turn ends left before the Wish comes true (0: none), and who made it.</summary>
    public int WishTurns;
    public string WishFrom = "";

    /// <summary>Turn ends left before the attack lands (0: none), with the damage it was worked out to do.</summary>
    public int DoomTurns;
    public MoveData? DoomMove;
    public Place DoomFrom;
    public int DoomDamage;

    /// <summary>Which of the two attacks that are sent ahead a move is.</summary>
    public static PlaceCondition AheadAs(MoveData move) => move.Name == "Doom Desire" ? PlaceCondition.DoomDesire : PlaceCondition.FutureSight;

    /// <summary>Whether something waits for the place (what a <see cref="PlaceConditionChanged"/> tells of).</summary>
    public bool Has(PlaceCondition condition) => condition switch
    {
        PlaceCondition.Wish => WishTurns > 0,
        PlaceCondition.FutureSight or PlaceCondition.DoomDesire => DoomTurns > 0 && DoomMove != null && AheadAs(DoomMove) == condition,
        _ => false
    };
}

/// <summary>
/// A tale told over the field (plan 46 · CP11): which (<c>Data/tales.json</c>'s id), the side whose trainer told it, the
/// turn ends it has left, its rule as the battle's table has it, and whether it brought the weather now over the field
/// (which goes with it). It holds over both sides alike.
/// </summary>
public sealed record TaleState(string Id, BattleSide Teller, int Turns, Data.TaleRule Rule, bool BroughtWeather = false)
{
    /// <summary>Turn ends the tale has seen since it was told (the Draco's banner rises by them).</summary>
    public int Rounds { get; init; }
}

/// <summary>
/// The battlefield beyond the Pokémon on it (plan 06 · R3): the weather, Trick Room, Gravity, each side's screens
/// and hazards, and what is on its way to each place. Counters count turn ends still to come, as the original's.
/// </summary>
public sealed class FieldState
{
    public BattleWeather Weather { get; internal set; }

    /// <summary>Turn ends the weather has left; 0 while <see cref="WeatherLasts"/>.</summary>
    public int WeatherTurns { get; internal set; }

    /// <summary>The weather has no end of its own: brought by an ability under Platinum's rules, or by the place the battle is fought in.</summary>
    public bool WeatherLasts { get; internal set; }

    /// <summary>
    /// The strong weather's (plan 06 · R19b): the ability that brought it, whose last holder on the field takes it
    /// away by leaving. Null while the weather is any other.
    /// </summary>
    public string? StrongWeatherBy { get; internal set; }

    /// <summary>The harsh sun, the heavy rain or the strong winds: no other weather can take their place.</summary>
    public bool WeatherIsStrong => Weather is BattleWeather.HarshSun or BattleWeather.HeavyRain or BattleWeather.StrongWinds;

    /// <summary>The terrain over the field (plan 06 · R19b): one of the four terrains of <see cref="FieldCondition"/>, or null.</summary>
    public FieldCondition? Terrain { get; internal set; }

    /// <summary>Turn ends the terrain has left: five, or eight from a Terrain Extender.</summary>
    public int TerrainTurns { get; internal set; }

    /// <summary>Whether a condition is one of the four terrains.</summary>
    public static bool IsTerrain(FieldCondition condition) => condition is >= FieldCondition.ElectricTerrain and <= FieldCondition.PsychicTerrain;

    public int TrickRoomTurns { get; internal set; }
    public int GravityTurns { get; internal set; }

    /// <summary>
    /// Wonder Room (every Pokémon's Defense and Sp. Def swapped) and Magic Room (no held item works): the turn ends
    /// left of each (plan 06 · R25; Showdown's pseudo-weathers of five turns).
    /// </summary>
    public int WonderRoomTurns { get; internal set; }
    public int MagicRoomTurns { get; internal set; }

    /// <summary>The battle is one of the Battle Frontier's (plan 06 · R18a): the damage formula leaves a Soul Dew out there.</summary>
    public bool Frontier { get; internal set; }

    /// <summary>
    /// The battle is an inverse one (plan 14 · B1, <see cref="BattleConditions.Inverse"/>): whoever asks the type
    /// chart for a Pokémon standing on this field asks it turned round. Set as the battle is made and never after.
    /// </summary>
    public bool Inverse { get; internal set; }

    /// <summary>
    /// An SOS battle's chain (plan 14 · B5): the calls for help answered in this battle so far, which is what the next
    /// ally's bonus goes by (<see cref="PokemonPlatinumEngine.Overworld.SosChain.Of"/>). Nothing outside the battle keeps it.
    /// </summary>
    public int SosChain { get; internal set; }

    /// <summary>The tale told over the field (plan 46 · CP11), or null: whose it is and the turn ends it has left.</summary>
    public TaleState? Tale { get; internal set; }

    public bool TrickRoom => TrickRoomTurns > 0;
    public bool Gravity => GravityTurns > 0;

    /// <summary>Whether the field is under a condition (what a <see cref="FieldConditionChanged"/> tells of).</summary>
    public bool Has(FieldCondition condition) => condition switch
    {
        FieldCondition.TrickRoom => TrickRoom,
        FieldCondition.Gravity => Gravity,
        FieldCondition.WonderRoom => WonderRoomTurns > 0,
        FieldCondition.MagicRoom => MagicRoomTurns > 0,
        _ => IsTerrain(condition) && Terrain == condition && TerrainTurns > 0
    };

    /// <summary>Indexed by <see cref="BattleSide"/>.</summary>
    public SideState[] Sides { get; } = { new(), new() };

    /// <summary>Indexed by a place's number (slot × 2, + 1 for the foe's side), up to a horde's widest (<see cref="Place.MaxNumber"/>).</summary>
    public PlaceState[] Places { get; } = Enumerable.Range(0, Place.MaxNumber).Select(_ => new PlaceState()).ToArray();

    public SideState Side(BattleSide side) => Sides[(int)side];
    public PlaceState At(Place place) => Places[place.Slot * 2 + (place.Side == BattleSide.Enemy ? 1 : 0)];

    /// <summary>Someone on the field has Cloud Nine or Air Lock: the weather is there, and does nothing.</summary>
    internal Func<bool> WeatherIgnored = () => false;

    /// <summary>Someone on the field has used Mud Sport (Electric moves are halved) or Water Sport (Fire moves are).</summary>
    internal Func<bool> MudSport = () => false, WaterSport = () => false;

    /// <summary>How many Pokémon of a side stand on the field and can fight.</summary>
    internal Func<BattleSide, int> Standing = _ => 1;

    /// <summary>The turn being played, counted from 0 (Slow Start counts its five turns from the holder's first).</summary>
    internal Func<int> Turn = () => 0;

    /// <summary>
    /// In a battle on the clock (plan 49 · LB1), how many ticks stand for a turn of a rule: each rule has its own, and
    /// what is noted with the turn it happened on is noted with its tick. Null in a battle of turns.
    /// </summary>
    internal Func<Timed, int>? LiveTicks;

    /// <summary>How many of a rule's turns have gone by since something noted on a turn.</summary>
    internal int TurnsSince(int noted, Timed rule) => LiveTicks is { } ticks ? (Turn() - noted) / ticks(rule) : Turn() - noted;

    /// <summary>Whether something was noted this turn, or on the clock within the rule's own seconds.</summary>
    internal bool JustNow(int noted, Timed rule) => LiveTicks != null ? Lately(noted, rule) : noted == Turn();

    /// <summary>Whether something was noted on the turn before this one, or on the clock within the rule's own seconds.</summary>
    internal bool JustBefore(int noted, Timed rule) => LiveTicks != null ? Lately(noted, rule) : noted == Turn() - 1;

    private bool Lately(int noted, Timed rule) => noted >= 0 && Turn() - noted <= LiveTicks!(rule);

    /// <summary>The last turn something set now holds through, so many turns ahead, or on the clock so many of the rule's.</summary>
    internal int Ahead(int turns, Timed rule) => Turn() + (LiveTicks is { } ticks ? turns * ticks(rule) : turns);

    /// <summary>Whether a Pokémon came in this turn (and so hasn't had one of its own yet), or on the clock is in its first moments out.</summary>
    internal bool CameInThisTurn(Battler b) => LiveTicks != null ? Lately(b.Volatile.FirstTurn, Timed.FirstMoments) : b.Volatile.FirstTurn > Turn();

    /// <summary>Every place on the field with its Pokémon (Plus and Minus, Flower Gift ask after the holder's side).</summary>
    internal Func<IEnumerable<Battler>> Battlers = () => Array.Empty<Battler>();

    /// <summary>
    /// The weather as the rules read it: none while Cloud Nine or Air Lock is out. The later weathers read as the
    /// ones they are kin to (plan 06 · R19b): the harsh sun as the sun and the heavy rain as the rain (the moves they
    /// stop are <see cref="BattleCore"/>'s), snow as hail (but for hail's wear, which asks <see cref="SkyInEffect"/>),
    /// and the strong winds as no weather at all (they only take the Flying type's weaknesses away, which
    /// <see cref="DamageCalculator"/> asks of the sky). So Weather Ball, Solar Beam, Thunder, Blizzard, the healing
    /// moves, Castform and every ability of the weather follow them with no rule of their own.
    /// </summary>
    public BattleWeather WeatherInEffect => AsTheRulesRead(SkyInEffect);

    /// <summary>The weather itself, as it bears on the battle: none while Cloud Nine or Air Lock is out.</summary>
    public BattleWeather SkyInEffect => WeatherIgnored() ? BattleWeather.None : Weather;

    /// <summary>What a weather is to the rules that ask which of Platinum's weathers is out (<see cref="WeatherInEffect"/>).</summary>
    public static BattleWeather AsTheRulesRead(BattleWeather weather) => weather switch
    {
        BattleWeather.HarshSun => BattleWeather.Sun,
        BattleWeather.HeavyRain => BattleWeather.Rain,
        BattleWeather.Snow => BattleWeather.Hail,
        BattleWeather.StrongWinds => BattleWeather.None,
        _ => weather
    };

    /// <summary>Rain, a sandstorm, hail or fog: what weakens Solar Beam and the healing of Morning Sun.</summary>
    public bool WeatherDimsTheSun => WeatherInEffect is BattleWeather.Rain or BattleWeather.Sandstorm or BattleWeather.Hail or BattleWeather.Fog;
}
