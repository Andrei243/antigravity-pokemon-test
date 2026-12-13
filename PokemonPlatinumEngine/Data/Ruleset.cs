using System.Collections.Generic;

namespace PokemonPlatinumEngine.Data;

/// <summary>Whose rules an adventure is played by. Chosen when it begins, kept in its save and never changed after.</summary>
public enum RulesPreset
{
    /// <summary>Platinum's own rules: the default, and what the story is balanced for.</summary>
    Platinum,
    /// <summary>The newest games' rules, wherever they changed something Platinum has.</summary>
    Modern
}

/// <summary>
/// Every number and rule that differs between the generations (plan 06, decision 1). Code that runs such a rule
/// asks the rules for it instead of knowing the number itself, so the two presets can't drift apart in a dozen
/// places. <c>docs/mechanics/rulings.md</c> lists what each preset says, including the differences that wait for
/// the session that writes their rule: add those here when their code is written, never as a constant beside it.
/// </summary>
public sealed class Ruleset
{
    public RulesPreset Preset { get; }

    /// <summary>The name the game shows for the preset.</summary>
    public string Name => Preset == RulesPreset.Modern ? "Modern rules" : "Platinum rules";

    /// <summary>A critical hit is one in this many, by critical-hit stage (0 to 4).</summary>
    public IReadOnlyList<int> CriticalOdds { get; private init; } = new[] { 16, 8, 4, 3, 2 };

    /// <summary>What a critical hit multiplies the damage by. Sniper raises it by half again.</summary>
    public float CriticalMultiplier { get; private init; } = 2f;

    /// <summary>A burn takes one part in this many of the Pokémon's HP at the end of each turn.</summary>
    public int BurnDamageDivisor { get; private init; } = 8;

    /// <summary>Paralysis divides Speed by this.</summary>
    public int ParalysisSpeedDivisor { get; private init; } = 4;

    /// <summary>What paralysis multiplies Speed by.</summary>
    public float ParalysisSpeed => 1f / ParalysisSpeedDivisor;

    /// <summary>Electric types can't be paralysed (from Generation 6).</summary>
    public bool ElectricTypesCantBeParalyzed { get; private init; }

    /// <summary>How many lengths a sleep can have, each as likely as the others.</summary>
    public int SleepLengths { get; private init; } = 4;

    /// <summary>A confused Pokémon hurts itself one time in this many.</summary>
    public int ConfusionSelfHitOdds { get; private init; } = 2;

    /// <summary>Steel resists Ghost and Dark, as it did until Generation 6.</summary>
    public bool SteelResistsGhostAndDark { get; private init; } = true;

    /// <summary>
    /// Moves have the power, accuracy and PP of the newest games (Tackle is 40 and never weaker for missing)
    /// instead of Platinum's (35, 95% accurate): <see cref="Models.MoveData.Modern"/>.
    /// </summary>
    public bool ModernMoveValues { get; private init; }

    /// <summary>
    /// Species and their forms have the types and base stats of the newest games (Clefairy is a Fairy type, Pikachu's
    /// Defense is 40) instead of Platinum's: <see cref="Models.PokemonSpecies.Modern"/>.
    /// </summary>
    public bool ModernSpeciesValues { get; private init; }

    // ---- Conditions and the field (plan 06 · R3). A count is of turn ends still to come unless it says otherwise.

    /// <summary>
    /// A sleep's counter starts at this plus one of <see cref="SleepLengths"/>. It drops by one each time the
    /// sleeper's turn comes, and the turn it reaches nothing the Pokémon wakes and moves.
    /// </summary>
    public int SleepCounterBase => 2;

    /// <summary>Weather brought by an ability (Drizzle, Sand Stream…) lasts this many turns; 0 is for as long as the battle.</summary>
    public int AbilityWeatherTurns { get; private init; }

    /// <summary>How long a Taunt lasts, from the shortest to the longest (each as likely).</summary>
    public (int Min, int Max) TauntTurns { get; private init; } = (3, 5);

    /// <summary>Encore's and Disable's counters: each lasts one turn end more than it says.</summary>
    public (int Min, int Max) EncoreTurns { get; private init; } = (3, 7);
    public (int Min, int Max) DisableTurns { get; private init; } = (3, 6);

    public int TailwindTurns { get; private init; } = 3;
    public (int Min, int Max) UproarTurns { get; private init; } = (3, 6);

    /// <summary>A binding move (Wrap, Fire Spin) holds for this many turn ends, the last of them the one that frees.</summary>
    public (int Min, int Max) BindTurns { get; private init; } = (3, 6);

    /// <summary>The same count when the binder holds a Grip Claw.</summary>
    public int GripClawBindTurns { get; private init; } = 6;

    /// <summary>Each turn end it takes one part in this many of the bound Pokémon's HP.</summary>
    public int BindDamageDivisor { get; private init; } = 16;

    /// <summary>
    /// Protect, Detect and Endure work when a number drawn from 65,536 is no greater than this, by how many times
    /// in a row they have worked already (the last entry for every time after).
    /// </summary>
    public IReadOnlyList<int> ProtectRates { get; private init; } = new[] { 0xFFFF, 0x7FFF, 0x3FFF, 0x1FFF };

    /// <summary>Stages of evasion Minimize gives.</summary>
    public int MinimizeStages { get; private init; } = 1;

    /// <summary>Powder and spore moves do nothing to Grass types (from Generation 6).</summary>
    public bool GrassTypesIgnorePowder { get; private init; }

    /// <summary>Ghost types can always switch out and run (from Generation 6).</summary>
    public bool GhostTypesCantBeTrapped { get; private init; }

    /// <summary>Toxic never misses when a Poison type uses it (from Generation 6).</summary>
    public bool PoisonTypesNeverMissToxic { get; private init; }

    // ---- The move families (plan 06 · R4)

    /// <summary>A move of two to five hits draws its count out of a hundred (35, 35, 15 and 15 for 2 to 5) instead of Platinum's two draws of four.</summary>
    public bool MultiHitByHundredths { get; private init; }

    /// <summary>Explosion and Self-Destruct halve the target's Defense (until Generation 5).</summary>
    public bool ExplosionHalvesDefense { get; private init; } = true;

    /// <summary>Hidden Power's power: 0 for what the IVs make it (30 to 70), or the one number the newest games give it.</summary>
    public int HiddenPowerPower { get; private init; }

    // ---- The unique effects (plan 06 · R5)

    /// <summary>
    /// Chatter's chance of confusing, in hundredths. Platinum's went by the loudness of the cry recorded through
    /// the microphone (nothing, 10 or 30): this game has no microphone and takes the loudest. The newest games
    /// confuse every time.
    /// </summary>
    public int ChatterConfusionChance { get; private init; } = 30;

    /// <summary>Knock Off is half as strong again against a target holding an item it can knock off (Generation 6 on).</summary>
    public bool KnockOffStrongerOnItem { get; private init; }

    /// <summary>
    /// The opponents' Pokémon can take or swap the player's items with Thief, Covet, Trick and Switcheroo. In
    /// Platinum they can't outside the Battle Frontier and link battles (<c>BtlCmd_TryStealItem</c>); from
    /// Generation 5 on they can.
    /// </summary>
    public bool FoesCanTakeItems { get; private init; }

    // ---- Abilities (plan 06 · R7)

    /// <summary>
    /// Simple doubles each change to the holder's stat stages (Generation 5 on). In Platinum the stages change as
    /// anyone's do and count double wherever they are read: the damage formula, the accuracy check, the turn order.
    /// </summary>
    public bool SimpleDoublesChanges { get; private init; }

    // ---- After the battle (plan 06 · R10)

    /// <summary>
    /// EXP by the newest games' formula (Generation 7 on): the foe's base EXP and level over 5, scaled by the two
    /// levels (<c>((2L + 10) / (L + Lp + 10))^2.5</c>), plus one, and given to the whole party, the Pokémon that
    /// didn't fight getting half; no bonus for a trainer's Pokémon, a fifth more for one past the level it would
    /// evolve at. In Platinum the foe's base EXP times its level over 7 is shared among those who fought it, and
    /// an Exp. Share's holder takes half.
    /// </summary>
    public bool ScaledExp { get; private init; }

    /// <summary>The most effort one stat can hold: 255 in Platinum, 252 from Generation 6.</summary>
    public int EvStatCap { get; private init; } = 255;

    /// <summary>How far a vitamin raises a stat's effort: 100 in Platinum, the stat's cap from Generation 8.</summary>
    public int VitaminLimit { get; private init; } = 100;

    /// <summary>Whether a Pokémon at the level cap still gains effort from a battle (Generation 5 on); in Platinum it gains nothing.</summary>
    public bool EvsAtTheCap { get; private init; }

    /// <summary>
    /// The highest level any rules let a Pokémon reach (plan 18 · W4, the user's ruling of 2026-10-21, raised by plan 46 ·
    /// CP15 for Carpathia, decision 3 of 2026-11-09): 300. It was 260, the study's fair climb under the modern EXP from
    /// Sinnoh to Paldea (<see cref="FormerHighestLevel"/>); Carpathia climbs on from there, its story from about 262 to
    /// 286 and its post-game to about 296. Whatever level a Pokémon is made or loaded at is held between 1 and this.
    /// </summary>
    public const int HighestLevel = 300;

    /// <summary>
    /// The highest level before plan 46 · CP15 (plan 18 · W4's 260): the top of the climb from Sinnoh to Paldea, which the
    /// regions before Carpathia keep. A crossed region whose levels end at or under it has its soft ceiling held under
    /// it (<c>LevelCaps.Ceiling</c>), so raising the cap moved nothing of theirs.
    /// </summary>
    public const int FormerHighestLevel = 260;

    /// <summary>
    /// The level no Pokémon grows past under these rules (plan 18 · W4): 100 in Platinum, <see cref="HighestLevel"/> by
    /// the modern rules, under which each later region's levels climb past 100 (the region file's <c>levels</c>,
    /// <see cref="LevelMapping"/>). A battle's EXP, the Rare Candy, the EXP Candies and the Day Care stop there.
    /// </summary>
    public int LevelCap { get; private init; } = 100;

    /// <summary>One wild or new Pokémon in how many is shiny: 8,192 in Platinum, 4,096 from Generation 6.</summary>
    public int ShinyOdds { get; private init; } = 8192;

    /// <summary>
    /// Whether poison hurts a Pokémon outside battle, a hit point every fourth step (plan 06 · R13,
    /// <c>Field_UpdatePoison</c>): in Platinum, and no longer from Generation 5.
    /// </summary>
    public bool PoisonInTheField { get; private init; } = true;

    /// <summary>
    /// Whether an Everstone always hands its holder's nature down, whichever parent holds it (plan 06 · R15; from Black 2
    /// and White 2). In Platinum only the mother's or Ditto's does, one time in two (<c>Daycare_GetParentToInheritNature</c>).
    /// </summary>
    public bool EverstoneAlwaysPassesNature { get; private init; }

    /// <summary>
    /// Whether an Egg's IVs are handed down the later way (plan 06 · R15): three different stats, five with a Destiny
    /// Knot (Generation 6), a Power item's stat from its holder (from HeartGold and SoulSilver). Platinum's three picks
    /// can fall on the same stat, and no item changes them (<c>Egg_InheritIVs</c>).
    /// </summary>
    public bool ModernInheritance { get; private init; }

    /// <summary>
    /// How many more times an Egg's personality is drawn for a shiny one when its parents come from games of different
    /// languages (the Masuda method, plan 06 · R15): four in Platinum (<c>Egg_SetInitialData</c>), five from Generation 5.
    /// </summary>
    public int MasudaRerolls { get; private init; } = 4;

    /// <summary>
    /// The later games' breeding (plan 36 · TR6; rulings, "Breeding and what a personality decides"): the mother's ability
    /// handed down (her hidden one 60 times in 100, a regular one's place 80 and the other 20; the other parent's beside
    /// Ditto, whatever its gender), her ball (a Master or Cherish Ball as a Poké Ball; a coin between two of one species),
    /// egg moves from both parents and no machine's move, and the Shiny Charm's two extra rolls for a Day-Care Egg. Every
    /// draw it adds comes after those Platinum's breeding makes, so an Egg under Platinum's rules is what it was.
    /// </summary>
    public bool ModernBreeding { get; private init; }

    /// <summary>
    /// Hail is snow (Generation 9, plan 06 · R19b): whatever would whip up a hailstorm (the move Hail, Snow Warning,
    /// a snowy place's sky) brings snow instead, which hurts nobody and raises an Ice type's Defense by half
    /// (<see cref="Battle.Sim.BattleWeather.Snow"/>); everything else hail does, snow does.
    /// </summary>
    public bool SnowInPlaceOfHail { get; private init; }

    /// <summary>
    /// The reach the later games gave two of Platinum's moves (plan 06 · R25's leftovers; Pokémon Showdown's
    /// <c>defog</c> and <c>feint</c>): Defog clears the hazards from its user's own side too and lifts any terrain
    /// (Generations 6 and 8), and Feint strikes whether or not its target protects itself, breaking the side's guards
    /// as it breaks Protect (Generation 5). In Platinum Defog clears the target's side alone and Feint fails on a
    /// target that isn't protecting.
    /// </summary>
    public bool LaterMoveReach { get; private init; }

    /// <summary>
    /// Whether Synchronize hands bad poison back as bad poison (Generation 5 on; Pokémon Showdown's <c>synchronize</c>,
    /// which passes the status it was given). In Platinum a badly poisoned holder gives plain poison back
    /// (<c>BattleSystem_SynchronizeStatus</c> runs <c>subscript_poison</c> for any poison; Showdown's generation 4
    /// mod says the same: tox becomes psn). The holder itself stays badly poisoned either way.
    /// </summary>
    public bool SynchronizeKeepsBadPoison { get; private init; }

    // ---- Platinum's own numbers where every later game has another (the bug hunt of 2026-12-05, section 3; the
    // user's ruling of that day; each read from Pokémon Showdown at the importer's pinned commit)

    /// <summary>
    /// Low Kick's and Grass Knot's bands of weight begin at 10, 25, 50, 100 and 200 kg (Showdown's <c>lowkick</c>:
    /// 40 from 10.0 kg, 60 from 25.0, 80 from 50.0, 100 from 100.0, 120 from 200.0). Platinum's end there
    /// (<c>sWeightToPower</c>, read with <c>&gt;=</c> the weight in <c>battle_script.c</c> and in the trainer AI
    /// alike: 20 up to 10.0 kg, 40 up to 25.0 and so on), so a target of exactly 100 kg is hit with 80 in Platinum
    /// and with 100 everywhere else.
    /// </summary>
    public bool WeightBandsFromTheirMark { get; private init; }

    /// <summary>
    /// A Figy, Wiki, Mago, Aguav or Iapapa Berry is eaten at a quarter of its holder's HP (half with Gluttony) and
    /// gives back a third of its HP before any Dynamax (Generation 8 on; Showdown's <c>figyberry</c>:
    /// <c>hp &lt;= maxhp / 4</c>, <c>heal(baseMaxhp / 3)</c>). In Platinum it is eaten at half for the item's own
    /// parameter, an eighth (<c>HpRestoreSpicy</c> and its four fellows). The flavour a nature dislikes confuses
    /// either way.
    /// </summary>
    public bool FlavorBerriesInAPinch { get; private init; }

    /// <summary>
    /// A Heal Block keeps a held item from healing its holder (Generation 5 on; Showdown's <c>healblock</c>, whose
    /// <c>onTryHeal</c> turns down every heal but a Z-Power's, and a healing berry's <c>onTryEatItem</c>, which asks
    /// <c>TryHeal</c> first and so leaves the berry uneaten): Leftovers, Black Sludge, a Shell Bell and an Enigma Berry
    /// give nothing, a Sitrus, Oran or flavour berry stays held, and a berry eaten out of turn (Pluck, Bug Bite, Fling)
    /// is gone and heals nothing. So does an ability's (every <c>this.heal()</c> of <c>data/abilities.ts</c>): Water
    /// Absorb, Volt Absorb, Dry Skin and Earth Eater still take the move in and heal nothing, Rain Dish, Ice Body and
    /// Dry Skin's rain give nothing, Poison Heal neither hurts nor heals, and Hospitality passes a blocked ally by;
    /// Regenerator, whose <c>pokemon.heal()</c> asks nothing, still heals. In Platinum no item's or ability's heal asks
    /// after a Heal Block: only the moves, the drains, Leech Seed, Present and a Wish do. And the moves kept back are
    /// every move flagged <c>heal</c> (healblock's <c>onDisableMove</c> and <c>onBeforeMove</c>; the drains, Dream Eater,
    /// Shore Up, Strength Sap and Purify among them, a Z-Move's and a Max Move's never), where Platinum keeps back its
    /// list of fourteen and lets a drain hit (<c>sMovesAffectedByHealBlock</c>).
    /// </summary>
    public bool HealBlockStopsEveryHeal { get; private init; }

    /// <summary>
    /// Inner Focus, Oblivious, Own Tempo and Scrappy keep an Intimidate off their holder's Attack (Generation 8 on;
    /// Showdown's <c>onTryBoost</c> of each, which takes the Attack out of an Intimidate's change). In Platinum none
    /// of the four has a say in it.
    /// </summary>
    public bool IntimidateKeptOff { get; private init; }

    /// <summary>
    /// Effect Spore draws once out of a hundred: sleep on 0 to 10, paralysis on 11 to 20, poison on 21 to 29
    /// (Generation 5 on), and does nothing to whoever powder can't reach: a Grass type, a holder of Overcoat or of
    /// Safety Goggles (Generation 6 on; Showdown's <c>effectspore</c>: <c>runStatusImmunity('powder')</c>, then
    /// <c>random(100)</c> against 11, 21 and 30). Platinum draws for its three times in ten and then for one of the
    /// three alike.
    /// </summary>
    public bool EffectSporeOutOfAHundred { get; private init; }

    /// <summary>How many times in a hundred Shed Skin cures its holder at a turn's end: 30 in Platinum, 33 from Generation 5 (Showdown's <c>shedskin</c>: <c>randomChance(33, 100)</c>).</summary>
    public int ShedSkinChance { get; private init; } = 30;

    /// <summary>
    /// The damage formula of Generation 5 on (plan 06 · R19c; Pokémon Showdown's <c>getDamage</c> and <c>modifyDamage</c>):
    /// the bonuses to the power, the stats and the damage chained in 4096ths and rounded half down, the weather and a
    /// spread hit after the + 2, a burn after the roll, the same-type bonus and the type chart, and the screens, a Life
    /// Orb, an Expert Belt, Filter and Tinted Lens as final modifiers (<see cref="Battle.DamageCalculator"/>). In
    /// Platinum every bonus is a step of its own rounded down, and the burn, the screens and the weather come inside the
    /// base damage, before the + 2 (<c>BattleSystem_CalcMoveDamage</c>).
    /// </summary>
    public bool ModernDamageFormula { get; private init; }

    /// <summary>
    /// Mega Evolution and Primal Reversion (plan 06 · R20; Pokémon Showdown's <c>canMegaEvo</c>, <c>runMegaEvo</c> and
    /// the orbs' <c>onSwitchIn</c>): a trainer with a Key Stone may Mega Evolve one Pokémon holding its own Mega Stone
    /// (or a Rayquaza that knows Dragon Ascent) once a battle, before the turn's moves; Kyogre and Groudon holding
    /// their orbs revert as they come in; a Mega Stone or an orb never leaves its own species' hands. Platinum has none
    /// of it, and where it is handed over is each region's (Kalos's for the Key Stone).
    /// </summary>
    public bool MegaEvolution { get; private init; }

    /// <summary>
    /// Z-Moves and Ultra Burst (plan 06 · R21; Pokémon Showdown's <c>canZMove</c>, <c>getActiveZMove</c>,
    /// <c>runZPower</c> and <c>canUltraBurst</c>): a trainer with a Z-Ring may turn one move a battle into its Z-Move
    /// through the Z-Crystal its Pokémon holds, and a Necrozma fused with Solgaleo or Lunala holding Ultranecrozium Z
    /// may Ultra Burst once; a Z-Crystal never leaves the hands it is in. Platinum has none of it, and the Z-Ring is
    /// Alola's to hand over.
    /// </summary>
    public bool ZMoves { get; private init; }

    /// <summary>
    /// Dynamax and Gigantamax (plan 06 · R22; Pokémon Showdown's <c>dynamax</c> condition, <c>getMaxMove</c>,
    /// <c>getActiveMaxMove</c> and the Max Moves' and G-Max Moves' own effects): a trainer with a Dynamax Band may
    /// Dynamax one Pokémon a battle for three turns, its HP raised by its Dynamax Level and its moves become Max Moves
    /// (G-Max Moves for one with the Gigantamax Factor). Platinum has none of it, and the band is Galar's to hand over.
    /// </summary>
    public bool Dynamax { get; private init; }

    /// <summary>
    /// Terastallization (plan 06 · R23; Pokémon Showdown's <c>terastallize</c>, <c>canTerastallize</c>, the same-type
    /// bonus of <c>modifyDamage</c> and the power of 60 in <c>getDamage</c>): a trainer with a Tera Orb may Terastallize
    /// one Pokémon a battle, which takes its Tera Type for defence until the battle ends. Platinum has none of it, and
    /// the orb is Paldea's to hand over.
    /// </summary>
    public bool Terastallization { get; private init; }

    /// <summary>
    /// The Tales (plan 46 · CP11, our own; <c>docs/mechanics/rulings.md</c>, "The Tales"): a trainer with the Book of Tales
    /// and a tale learned may tell it once a battle with a move, and for five turns its rule holds over the whole field
    /// (<c>Data/tales.json</c>). Platinum has none of it, and the Book is Carpathia's to hand over.
    /// </summary>
    public bool Tales { get; private init; }

    /// <summary>
    /// The winter masks (plan 46 · CP13, our own; <c>docs/mechanics/rulings.md</c>, "The winter masks"): a trainer with a
    /// mask may put it on one Pokémon once a battle with a move, its second type and ability the mask's and its role for
    /// the rest of the battle (<see cref="WinterMasks"/>). Platinum has none of it, and the masks are Carpathia's.
    /// </summary>
    public bool Masks { get; private init; }

    /// <summary>
    /// Battle styles (plan 23 · Z19, our own numbers; <c>docs/mechanics/rulings.md</c>, "Battle styles"): in Hisui a
    /// mastered move may be used in the strong style (more power, later in its priority) or the agile style (less power,
    /// sooner), each costing a PP more. Only a battle whose conditions say so offers them
    /// (<see cref="Battle.Sim.BattleConditions.Styles"/>); Platinum has none of it.
    /// </summary>
    public bool BattleStyles { get; private init; }

    /// <summary>
    /// Mega Dynamax (plan 06 · R20c, our own; <c>docs/mechanics/rulings.md</c>, "Mega Dynamax"): a trainer with the Mega Max
    /// Band may Dynamax a Mega of a species that is neither legendary nor mythical, in the same choice as its Mega
    /// Evolution or on a later turn, spending both. Platinum has none of it.
    /// </summary>
    public bool MegaDynamax { get; private init; }

    /// <summary>
    /// The balls of the later games (plan 06 · R28a; <c>docs/mechanics/rulings.md</c>, "The later games' held items,
    /// medicine and balls"): each ball's bonus as the newest games give it (a Quick Ball's five times, a Net Ball's three
    /// and a half, a Timer Ball's 1229/4096 a turn), and the balls Platinum doesn't have (Johto's, the Dream, Beast and
    /// Hisui's). Platinum's own balls keep Platinum's bonuses without it (<see cref="Battle.Sim.Formulas.BallTenths"/>).
    /// </summary>
    public bool LaterBalls { get; private init; }

    /// <summary>
    /// Hordes (plan 14 · B3; X and Y's): a wild battle asked for as a <see cref="Battle.BattleFormat.Horde"/> is fought
    /// one against five. Platinum has none, and under its rules such a battle falls back to a single against the first
    /// (<see cref="Battle.BattleFormats.FallBack"/>), so <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool Hordes { get; private init; }

    /// <summary>
    /// Calls for help (plan 14 · B5; Sun and Moon's SOS battles): a wild battle asked for as a <see cref="Battle.BattleFormat.Sos"/>
    /// keeps a second place on the wild side for an ally its Pokémon may call. Platinum has none, and under its rules such
    /// a battle is the single it began as (<see cref="Battle.BattleFormats.FallBack"/>), so <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool SosCalls { get; private init; }

    /// <summary>
    /// A wild Pokémon seen in the field and met from behind loses its first turn (plan 10 · F5; Legends: Arceus's back
    /// strike, <see cref="Battle.Sim.BattleConditions.Surprised"/>). Platinum has no Pokémon seen in the grass, and
    /// under its rules none is surprised, so <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool BackStrikes { get; private init; }

    /// <summary>
    /// Triple battles (plan 14 · B6; Black and White's): a battle asked for as a <see cref="Battle.BattleFormat.Triple"/> is
    /// fought three against three, reach by position. Platinum has none, and under its rules such a battle is the double
    /// or single the sides can field (<see cref="Battle.BattleFormats.FallBack"/>), so <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool Triples { get; private init; }

    /// <summary>
    /// Rotation battles (plan 14 · B7; Black and White's): a battle asked for as a <see cref="Battle.BattleFormat.Rotation"/>
    /// is fought with three on each side's turntable, the front one fighting. Platinum has none, and under its rules such a
    /// battle is a single (<see cref="Battle.BattleFormats.FallBack"/>), so <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool Rotations { get; private init; }

    /// <summary>
    /// Battles Royal (plan 14 · B13; Sun and Moon's): a battle asked for as a <see cref="Battle.BattleFormat.Royal"/> is fought
    /// four ways, each for themselves. Platinum has none, and under its rules such a battle is the double the first two
    /// trainers make (<see cref="Battle.BattleFormats.FallBack"/>), so <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool Royals { get; private init; }

    /// <summary>
    /// Max Raid battles (plan 33 · GL3; Sword and Shield's): a battle asked for as a <see cref="Battle.BattleFormat.Raid"/> is
    /// fought four against one Dynamaxed boss. Platinum has none, and under its rules it is the single it began as, so
    /// <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool Raids { get; private init; }

    /// <summary>
    /// Affection's perks in battle (plan 10 · F7, <see cref="Models.Affection"/>): a Pokémon of the player's at
    /// friendship 220 or more gains a fifth more EXP, may hold on at 1 HP or shake off a status, and at 255 may dodge a
    /// move and lands critical hits a stage more often. Platinum has no affection, so under its rules nothing of it is
    /// asked and <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool AffectionPerks { get; private init; }

    /// <summary>
    /// Locked hearts (plan 44 · SD1, <see cref="Models.HeartLock"/>; <c>docs/mechanics/rulings.md</c>, "Locked hearts"): a
    /// locked Pokémon of the player's holds its EXP, has its sealed moves refused and may break loose, and a ball may be
    /// thrown at a trainer's locked Pokémon with the Reclaimer. Platinum has none, so under its rules nothing of it is asked
    /// and <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool LockedHearts { get; private init; }

    /// <summary>
    /// Critical captures (plan 40 · GE5; Generation 5 on; <c>docs/mechanics/rulings.md</c>, "The charms, critical captures
    /// and EXP for a catch"): before a thrown ball's shakes, one roll of 256 against a chance made of the catch rate and of
    /// how many species the player has caught (<see cref="Battle.Sim.Formulas.CriticalCapture"/>), doubled by the Catching
    /// Charm; a critical capture is one shake check where a plain one is four. Platinum has none, so under its rules
    /// nothing more is rolled and <c>battles-platinum.txt</c> never moves for it.
    /// </summary>
    public bool CriticalCaptures { get; private init; }

    /// <summary>
    /// EXP for a catch (plan 40 · GE5; X and Y on): a wild Pokémon caught gives the team the EXP its faint would have given
    /// (<c>BattleCore.ThrowBall</c>), before the battle ends. In Platinum a catch gives nothing.
    /// </summary>
    public bool ExpForACatch { get; private init; }

    /// <summary>
    /// The later games' machines and their compatibility (plan 36 · TR9; <c>docs/mechanics/rulings.md</c>, "The later TMs
    /// and tutors"): the machines of ours from TM93 on teach their moves, and every species takes the machines its later
    /// games taught it (<see cref="Models.PokemonSpecies.LaterMachines"/>, <see cref="Models.MoveTeaching.Takes"/>).
    /// Platinum's rules teach Platinum's machines by Platinum's lists, as they always did.
    /// </summary>
    public bool LaterMachines { get; private init; }

    /// <summary>The weather these rules make of one asked for: snow for hail where <see cref="SnowInPlaceOfHail"/> holds.</summary>
    public Battle.Sim.BattleWeather Sky(Battle.Sim.BattleWeather weather) =>
        SnowInPlaceOfHail && weather == Battle.Sim.BattleWeather.Hail ? Battle.Sim.BattleWeather.Snow : weather;

    private Ruleset(RulesPreset preset) => Preset = preset;

    public static Ruleset Platinum { get; } = new(RulesPreset.Platinum);

    public static Ruleset Modern { get; } = new(RulesPreset.Modern)
    {
        CriticalOdds = new[] { 24, 8, 2, 1, 1 },
        CriticalMultiplier = 1.5f,
        BurnDamageDivisor = 16,
        ParalysisSpeedDivisor = 2,
        ElectricTypesCantBeParalyzed = true,
        SleepLengths = 3,
        ConfusionSelfHitOdds = 3,
        SteelResistsGhostAndDark = false,
        ModernMoveValues = true,
        ModernSpeciesValues = true,
        AbilityWeatherTurns = 5,
        TauntTurns = (3, 3),
        EncoreTurns = (2, 2),
        DisableTurns = (4, 4),
        TailwindTurns = 4,
        UproarTurns = (3, 3),
        BindTurns = (5, 6),
        GripClawBindTurns = 8,
        BindDamageDivisor = 8,
        // A third as likely each time, down to 1 in 729
        ProtectRates = new[] { 0xFFFF, 21845, 7281, 2427, 809, 269, 89 },
        MinimizeStages = 2,
        GrassTypesIgnorePowder = true,
        GhostTypesCantBeTrapped = true,
        PoisonTypesNeverMissToxic = true,
        MultiHitByHundredths = true,
        ExplosionHalvesDefense = false,
        HiddenPowerPower = 60,
        ChatterConfusionChance = 100,
        KnockOffStrongerOnItem = true,
        FoesCanTakeItems = true,
        SimpleDoublesChanges = true,
        ScaledExp = true,
        EvStatCap = 252,
        VitaminLimit = 252,
        EvsAtTheCap = true,
        LevelCap = HighestLevel,
        ShinyOdds = 4096,
        PoisonInTheField = false,
        EverstoneAlwaysPassesNature = true,
        ModernInheritance = true,
        MasudaRerolls = 5,
        ModernBreeding = true,
        SnowInPlaceOfHail = true,
        LaterMoveReach = true,
        SynchronizeKeepsBadPoison = true,
        WeightBandsFromTheirMark = true,
        FlavorBerriesInAPinch = true,
        HealBlockStopsEveryHeal = true,
        IntimidateKeptOff = true,
        EffectSporeOutOfAHundred = true,
        ShedSkinChance = 33,
        ModernDamageFormula = true,
        MegaEvolution = true,
        ZMoves = true,
        Dynamax = true,
        Terastallization = true,
        Tales = true,
        Masks = true,
        BattleStyles = true,
        LaterBalls = true,
        Hordes = true,
        SosCalls = true,
        BackStrikes = true,
        Triples = true,
        Rotations = true,
        Royals = true,
        Raids = true,
        MegaDynamax = true,
        AffectionPerks = true,
        LockedHearts = true,
        CriticalCaptures = true,
        ExpForACatch = true,
        LaterMachines = true
    };

    public static Ruleset Of(RulesPreset preset) => preset == RulesPreset.Modern ? Modern : Platinum;

    /// <summary>
    /// The rules of the game in progress: what a battle uses when it isn't handed rules of its own, and what the
    /// moves' and the species' values follow. Static, like <see cref="Core.PlayerIdentity"/>, and for the same reason tests must
    /// not change it (they run side by side): a test of the modern rules hands them to its battle
    /// (<see cref="Battle.BattleSetup.Rules"/>) and asks a move for its values under them
    /// (<see cref="Models.MoveData.Under"/>).
    /// </summary>
    public static Ruleset Current { get; private set; } = Platinum;

    /// <summary>
    /// Makes a preset the rules of the game in progress. The engine calls it once, as a new game begins or a save
    /// is loaded, before any of that game's Pokémon are made.
    /// </summary>
    public static void Use(RulesPreset preset)
    {
        // A randomised run's swap of abilities, moves and types is put back first (plan 13 · V7), so the rules' own
        // values are taken over the data as loaded and a game begun afterwards starts from it
        Models.Randomizer.PutBack();
        Current = Of(preset);
        MoveDatabase.UseRules(Current);
        PokemonDatabase.UseRules(Current);
    }
}
