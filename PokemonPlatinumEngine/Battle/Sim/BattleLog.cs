using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>A place on the field: a side and one of its slots.</summary>
public readonly record struct Place(BattleSide Side, int Slot)
{
    /// <summary>The place's number as the original counts them: the player's first, the foe's first, then the second of each.</summary>
    public int Number => Slot * 2 + (Side == BattleSide.Enemy ? 1 : 0);

    /// <summary>
    /// How many numbers a place can have (plan 14 · B3): five slots a side, a horde's widest, so what is kept by a
    /// place's number (the field's places, what a Pokémon took from each this turn) is sized by it.
    /// </summary>
    public const int MaxNumber = 10;
}

/// <summary>
/// One thing a battle's log says happened (plan 06 · R2). The core works a whole turn out at once and writes what
/// happened here, in order; whoever shows the battle plays the log back at its own pace. It is the same split the
/// original has between its battle logic and the "controller" it sends messages to, and what lets a battle run
/// with no screen at all (tests, a server, a replay).
/// <para>
/// Pokémon in events are the core's own (<see cref="BattleCore"/> works on copies); a place is where on the field.
/// </para>
/// </summary>
public abstract record BattleEvent;

/// <summary>
/// A line of text. Whatever is attached happens as the line appears (<see cref="Shows"/>) or at the moment a move
/// lands (<see cref="OnImpact"/>); an event that stands in the log by itself happens once the line before it has
/// been read.
/// </summary>
public sealed record Said(string Text) : BattleEvent
{
    public List<BattleEvent> Shows { get; } = new();
    public List<BattleEvent> OnImpact { get; } = new();

    public Said With(BattleEvent happening)
    {
        Shows.Add(happening);
        return this;
    }

    public Said AtImpact(BattleEvent happening)
    {
        OnImpact.Add(happening);
        return this;
    }
}

/// <summary>The trainers standing across the field as the battle opens.</summary>
public sealed record TrainersStand(string First, string? Second) : BattleEvent;

/// <summary>
/// A species has been met (it goes in the Pokédex as seen), in the form and of the gender it was met in (plan 08 · P19):
/// plain values, which is all the Pokédex's record of looks needs. <see cref="Form"/> is null for the species' own.
/// </summary>
public sealed record Seen(PokemonSpecies Species, string? Form = null, Gender Gender = Gender.Genderless) : BattleEvent
{
    /// <summary>A Pokémon as it is met.</summary>
    public static Seen Of(Pokemon pokemon) => new(pokemon.Species, pokemon.Form, pokemon.Gender);
}

/// <summary>A Pokémon takes a place: thrown out of a ball, or already there when a wild battle opens.</summary>
public sealed record Entered(Place Place, Pokemon Pokemon, bool FromBall) : BattleEvent;

/// <summary>A Pokémon is called back (the animation); <see cref="Left"/> is when it is gone.</summary>
public sealed record Recalled(Place Place) : BattleEvent;
/// <param name="Ran">A wild Pokémon that ran away (a roamer, one of the Great Marsh's), not one called back.</param>
public sealed record Left(Place Place, bool Ran = false) : BattleEvent;

/// <summary>A Pokémon starts its move.</summary>
public sealed record Lunged(Place Place, MoveCategory Category) : BattleEvent;

/// <summary>A move's effect travels from its user to one target, and how it came out there.</summary>
public sealed record MoveShown(string Move, PokemonType Type, MoveCategory Category, Place From, Place To,
    bool Missed, bool Blocked, bool Critical, bool SuperEffective) : BattleEvent;

/// <summary>A move's damage lands: the HP its target is left with.</summary>
public sealed record Struck(Place Place, int Hp, bool Hard) : BattleEvent;

/// <summary>The sound of the hits of one move landing: super effective on any target, or not very effective on all.</summary>
public sealed record HitSounded(bool SuperEffective, bool NotVeryEffective = false) : BattleEvent;

/// <summary>A Pokémon is confused: it has just become so, or its confusion holds as it tries to move.</summary>
public sealed record Confused(Place Place) : BattleEvent;

/// <summary>HP restored, or lost to something that isn't a move's hit (poison, recoil): the HP it is left with.</summary>
public sealed record HpChanged(Place Place, int Hp, bool Healed) : BattleEvent;

public sealed record StageChanged(Place Place, StatType Stat, int Stage, bool Rose) : BattleEvent;

/// <summary>A status condition given, or cured (<see cref="StatusCondition.None"/>).</summary>
public sealed record StatusChanged(Place Place, StatusCondition Status) : BattleEvent;

public sealed record Fainted(Place Place) : BattleEvent;

/// <summary>The player has got away from the battle.</summary>
public sealed record GotAway : BattleEvent;

/// <summary>A Pokémon goes where it can't be seen (into the air, under the ground), and comes back.</summary>
public sealed record Vanished(Place Place) : BattleEvent;
public sealed record Reappeared(Place Place) : BattleEvent;

/// <summary>A Pokémon has taken another's shape (Transform): the screen shows it as the rules now have it.</summary>
public sealed record Reshaped(Place Place) : BattleEvent
{
    // The shape as the line has it, which the screen takes: the rules' own Pokémon are a turn ahead, and by the turn's
    // end may have changed shape again or be another, one that came in for a Pokémon that fainted (docs/bug-hunt-
    // 2026-12-05.md, 2.11). Kept from the log's text, which tells a shape by the lines round it, as it always did
    internal PokemonSpecies? Species { get; init; }
    internal string? Form { get; init; }
    internal string? Nickname { get; init; }
}

/// <summary>A Substitute is put up in a place, or is gone from it.</summary>
public sealed record SubstituteChanged(Place Place, bool Up) : BattleEvent;

/// <summary>
/// A line names the ability of the Pokémon in a place (plan 12 · Q11): the original's message tag for a battler's
/// ability (<c>BattleMessage_AbilityTag</c>), which tells the trainer AI of it (<c>BattleAI_SetAbility</c>). Whoever
/// reads the log learns it from this, never from the line's words: the trainer AI's memory, and the screen's
/// information panel, which says nothing the player hasn't been told.
/// </summary>
public sealed record AbilityShown(Place Place, string Ability) : BattleEvent;

/// <summary>A line names the held item of the Pokémon in a place (<c>BattleMessage_ItemTag</c>, <c>BattleAI_SetHeldItem</c>): a berry eaten, Leftovers, a Focus Sash, a Frisk.</summary>
public sealed record ItemShown(Place Place, string Item) : BattleEvent;

/// <summary>The weather over the battle is now this (none: it cleared).</summary>
public sealed record WeatherChanged(BattleWeather Weather) : BattleEvent;

/// <summary>
/// The weather goes on at the end of a turn (plan 25 · Y1): on the turn's weather line ("Rain continues to fall."), as the
/// original plays the weather's animation on each turn it lasts. The rules change nothing by it; the screen plays the weather's cue again.
/// </summary>
public sealed record WeatherContinues(BattleWeather Weather) : BattleEvent;

/// <summary>
/// A side of the field has more or less of something than it had (plan 25 · Y2): a screen, a veil, Tailwind or Lucky
/// Chant up (1) or gone (0), Spikes at 0 to 3 layers, Toxic Spikes at 0 to 2, Stealth Rock there or not. It rides on
/// the line that tells of it: the move that set it, the turn's end that wears it off, Brick Break, Defog, Rapid Spin,
/// a Poison type taking the Toxic Spikes up. The rules change nothing by it; the screen draws what lasts from it.
/// </summary>
public sealed record SideConditionChanged(BattleSide Side, SideCondition Condition, int Layers) : BattleEvent;

/// <summary>Trick Room or Gravity begins or ends, on its line (a battle that opens under Trick Room says so too).</summary>
public sealed record FieldConditionChanged(FieldCondition Condition, bool Up) : BattleEvent;

/// <summary>
/// Something begins to wait for a place, or waits no longer: a Wish, or a Future Sight or Doom Desire on its way.
/// It rides on the line that tells of it; where the rules let one go with no line (its turn comes and nobody stands
/// there), it stands in the log by itself.
/// </summary>
public sealed record PlaceConditionChanged(Place Place, PlaceCondition Condition, bool Up) : BattleEvent;
public sealed record ExpGained(Pokemon Pokemon, int Amount) : BattleEvent;

/// <summary>
/// A Pokémon's EXP took it to a level (through every level it reached at once). <paramref name="Before"/> and
/// <paramref name="After"/> are its six stats as they stood before the EXP and as they stand at the new level (plan
/// 08 · P5; the original's level-up summary takes its two pages from the same two readings,
/// <c>SEQ_GET_EXP_LEVEL_UP_SUMMARY_PRINT_DIFF</c> and <c>_PRINT_TRUE</c>). Whoever shows the level takes its numbers
/// from here: the rules' copy has grown already, and the Pokémon the screen holds is behind it.
/// </summary>
public sealed record LevelRose(Pokemon Pokemon, int Level, StatSpread Before, StatSpread After) : BattleEvent;

/// <summary>
/// A Pokémon that knows four moves reached a level with a move to learn (plan 06 · R10): the screen asks the
/// player which move, if any, to forget for it (the original's <c>SEQ_GET_EXP_WANTS_TO_LEARN_MOVE</c>). The rules
/// have changed nothing; whatever is chosen is given to both the screen's Pokémon and the rules' copy.
/// </summary>
public sealed record MoveWanted(Pokemon Pokemon, string Move) : BattleEvent;

/// <summary>
/// A ball is thrown at the foe in a slot and shakes this many times (4: it holds). A critical capture (plan 40 · GE5, under
/// the modern rules) shakes once whichever way it goes: 4 held, 1 broken free.
/// </summary>
public sealed record BallThrown(string Ball, int Slot, int Shakes, bool Critical = false) : BattleEvent;

/// <summary>The wild Pokémon is the player's: in the party, or sent to the PC.</summary>
public sealed record Caught(Pokemon Pokemon, string Ball, bool ToBox) : BattleEvent;

/// <summary>The moments a trainer of the other side speaks at in battle (plan 11 · C12).</summary>
public enum TrainerCue
{
    /// <summary>The last of their Pokémon able to fight comes out (never the opening's send-out).</summary>
    LastPokemon,

    /// <summary>The first of their Pokémon falls, with others still able to fight.</summary>
    FirstDown,

    /// <summary>Their last Pokémon is in the red: a fifth of its HP or under (<see cref="BattleCore.RedShare"/>).</summary>
    LowHp
}

/// <summary>
/// A trainer of the other side reacts to a moment of the battle (plan 11 · C12): the trainer of the place named.
/// The rules write it whatever the options say, once per trainer and moment, with no roll and never after the end;
/// what the trainer says, if anything, is the face's own (<see cref="Data.TrainerLines"/>).
/// </summary>
public sealed record TrainerReacts(Place Place, TrainerCue Cue) : BattleEvent;

/// <summary>The other side has nobody left (the victory music starts before the last lines are read).</summary>
public sealed record Won : BattleEvent;

public sealed record Ended(BattleResult Result) : BattleEvent;

/// <summary>
/// The turn's moments (plan 25 · Y3): the original's battle animations that are not moves
/// (<c>generated/battle_sub_animations.txt</c>), but those drawn by other events (a stat's boost and drop, HP
/// restored, a condition given, the weathers, the doll's swaps) and those of plan 09 (shiny; a condition that lasts
/// on the model). Each is named after its original, <c>BATTLE_ANIMATION_…</c>, and written where the original plays
/// it (<c>BtlCmd_PlayBattleAnimation</c> in a subscript of <c>res/battle/scripts/subscripts</c>, named beside each).
/// </summary>
public enum BattleMoment
{
    /// <summary><c>subscript_sleeping</c>: asleep as it would have moved.</summary>
    Asleep,

    /// <summary><c>subscript_poison_damage</c>: poison biting at the turn's end.</summary>
    Poisoned,

    /// <summary><c>subscript_burn_damage</c>.</summary>
    Burned,

    /// <summary><c>subscript_frozen</c>: frozen solid as it would have moved.</summary>
    Frozen,

    /// <summary><c>subscript_fully_paralyzed</c>.</summary>
    Paralyzed,

    /// <summary><c>subscript_confused</c>, <c>subscript_hurt_self_in_confusion</c>: confused as it tries to move.</summary>
    Confused,

    /// <summary><c>subscript_infatuated</c>: in love as it tries to move.</summary>
    Infatuated,

    /// <summary><c>Task_GetExp</c>, <c>SEQ_GET_EXP_CHECK_LEVEL_UP</c>: a Pokémon on the field reaches a level.</summary>
    LevelUp,

    /// <summary>An item from the bag used on a Pokémon on the field (<c>BtlCmd_UseBagItem</c>).</summary>
    BagItem,

    /// <summary><c>subscript_escape_item</c>: a Poké Doll or a Fluffy Tail gets the player away.</summary>
    EscapeItem,

    /// <summary><c>subscript_safari_throw_bait</c>: the Great Marsh's Pokémon as the bait lands.</summary>
    Happy,

    /// <summary><c>subscript_safari_throw_bait</c>: and as it eats.</summary>
    Eating,

    /// <summary><c>subscript_safari_throw_rock</c>: the Great Marsh's Pokémon as the mud lands.</summary>
    Angry,

    /// <summary><c>subscript_curse_damage</c>.</summary>
    Curse,

    /// <summary><c>subscript_nightmare_effect</c>.</summary>
    Nightmare,

    /// <summary><c>subscript_leech_seed_effect</c>: between the seeded Pokémon and the place the seed was sown from.</summary>
    LeechSeed,

    /// <summary><c>subscript_ingrain_heal</c>.</summary>
    Ingrain,

    /// <summary><c>subscript_bind_effect</c>, by the move that binds: Bind, and any move it has no animation of its own for.</summary>
    Bind,
    Wrap,
    FireSpin,
    MagmaStorm,
    Clamp,
    Whirlpool,
    SandTomb,

    /// <summary>
    /// The original's <c>BATTLE_ANIMATION_HELD_ITEM</c>: a held item goes off (Leftovers, a berry eaten, a Focus Sash,
    /// a Quick Claw…). A line that only names an item (Frisk, Knock Off, Trick) carries its <see cref="ItemShown"/>
    /// and no moment, which is why this is one: plan 12 · Q11's event is wider than the animation.
    /// </summary>
    HeldItem
}

/// <summary>
/// A moment of the turn plays on the Pokémon in a place (plan 25 · Y3), on the line that tells of it. Where the line
/// also changes that Pokémon's HP, the moment comes first and the bar then drains or fills with no flinch and no
/// sound of a hit, as the original skips the sprite's blink (<c>SYSCTL_SKIP_SPRITE_BLINK</c>). The rules change
/// nothing by it and never ask whether it can be seen: the screen decides that
/// (<c>BattleSystem_ShouldShowStatusEffect</c>).
/// </summary>
/// <param name="From">
/// The other end of a moment between two places: for Leech Seed, the place the seed was sown from, which is where
/// the sapped health goes. Null for a moment on one Pokémon.
/// </param>
public sealed record MomentShown(Place Place, BattleMoment Moment, Place? From = null) : BattleEvent;

/// <summary>
/// An attack sent ahead lands (Future Sight, Doom Desire; plan 25 · Y3): its move's own effect in its landing half,
/// from the place it was sent from to the place it was aimed at, on the line that says the attack was taken, once
/// its accuracy has been rolled (the original's <c>PlayMoveAnimationOnMons</c> in
/// <c>subscript_future_sight_damage</c>, which plays nothing when the attack fails).
/// </summary>
public sealed record AheadLanded(string Move, PokemonType Type, MoveCategory Category, Place From, Place To) : BattleEvent;

/// <summary>
/// The two passing conditions a Pokémon shows for as long as it has them (plan 09 · L2), as they stand from this
/// line on: whether the Pokémon in a place is confused, and whether it is in love. It rides on every line where
/// either begins or ends: the move, the ability or the berry that confuses, Attract and Cute Charm, a Destiny Knot,
/// the herb, the berries and the bag's items that cure them, a confusion running out, and the send-out of a Pokémon
/// a confusion was passed to by Baton Pass. Where the rules end a love with no line (the one loved is called back),
/// it stands in the log by itself. The rules change nothing by it; the screen draws what lasts from it, and
/// <see cref="Confused"/> and the moments go on telling of what is played as each happens.
/// </summary>
public sealed record VolatileChanged(Place Place, bool Confused, bool InLove) : BattleEvent;

/// <summary>
/// A Pokémon takes its place with a status condition it already had (plan 09 · L2): asleep on the bench, poisoned
/// before the battle began. It rides on the line that sends it out (or stands beside a wild Pokémon's
/// <see cref="Entered"/>), so whoever shows the battle knows what the newcomer brings without asking the rules,
/// which are a turn ahead. Nothing is given by it and nothing is played for it: <see cref="StatusChanged"/> is a
/// condition given or cured on the field. A send-out that carries none brings none, whatever the Pokémon had when
/// it was last seen: a cure on the bench (Heal Bell, Natural Cure, medicine out of the bag) has no event of its own.
/// </summary>
public sealed record CameInWith(Place Place, StatusCondition Status) : BattleEvent;

/// <summary>
/// A Pokémon spends a turn getting a move ready (plan 25 · Y5): Solar Beam's light, Skull Bash's tuck, Sky Attack's
/// glow, Fly's rise, Dig's burrow and the rest of the moves of two turns. It rides on the line that tells of the
/// charge (<c>BeginCharge</c>), so whoever shows the battle can gather the body and a type's aura round it until the
/// move is let go next turn. The rules change nothing by it.
/// </summary>
public sealed record Charging(Place Place, string Move) : BattleEvent;

/// <summary>
/// A Pokémon Mega Evolves, or reverts to its primal form (plan 06 · R20): it rides on the line that says so, and from
/// that line on the Pokémon in the place is in <paramref name="Form"/>, with that form's stats, ability and types.
/// Whoever shows the battle takes the new form from it (plan 25 · Y14 gives it a look of its own); the rules change
/// nothing more by it.
/// </summary>
public sealed record MegaEvolved(Place Place, string Form, bool Primal) : BattleEvent;

/// <summary>
/// A Pokémon surrounds itself with its Z-Power (plan 06 · R21): it rides on the line that says so, before the move,
/// which is <paramref name="ZMove"/> made of <paramref name="From"/> (the same move for a status move's Z-Power).
/// Whoever shows the battle may show the Z-Power on it (plan 25 · Y14); the rules change nothing by it.
/// </summary>
public sealed record ZPowerUsed(Place Place, string ZMove, string From) : BattleEvent;

/// <summary>
/// A Necrozma Ultra Bursts (plan 06 · R21): it rides on the line that says so, and from that line on the Pokémon in
/// the place is in <paramref name="Form"/>, with that form's stats, ability and types, as after a Mega Evolution.
/// </summary>
public sealed record UltraBursted(Place Place, string Form) : BattleEvent;

/// <summary>
/// Two places of a side change Pokémon (Ally Switch, plan 06 · R25's leftovers; Showdown's <c>swapPosition</c>): from
/// this line on whoever stood in <paramref name="First"/> stands in <paramref name="Second"/>, and the other way
/// round, with everything that lasts on each. What waits for a place (a Wish, an attack sent ahead) stays where it
/// is. Whoever shows the battle moves the two Pokémon, their boxes and their marks; the rules change nothing more.
/// </summary>
public sealed record PlacesSwapped(Place First, Place Second) : BattleEvent;

/// <summary>
/// A Pokémon Dynamaxes (plan 06 · R22): it rides on the line that says so, and from that line on the Pokémon in the
/// place has <paramref name="MaxHp"/> and <paramref name="Hp"/>, raised by its Dynamax Level, and is in
/// <paramref name="Form"/> (its Gigantamax form where <paramref name="Gigantamax"/>, or the form it was in). Whoever
/// shows the battle takes the HP and the form from it (plan 25 · Y15 gives it a look of its own).
/// </summary>
public sealed record Dynamaxed(Place Place, string? Form, bool Gigantamax, int MaxHp, int Hp) : BattleEvent;

/// <summary>
/// A Dynamax ends (plan 06 · R22): at its third turn's end on the line that says so, or by itself as its Pokémon
/// leaves, faints or the battle ends. From it on the Pokémon in the place has <paramref name="MaxHp"/> and
/// <paramref name="Hp"/> again, and is in <paramref name="Form"/>.
/// </summary>
public sealed record DynamaxEnded(Place Place, string? Form, int MaxHp, int Hp) : BattleEvent;

/// <summary>
/// A Dynamaxed Pokémon's move becomes its Max Move (plan 06 · R22): it rides on the line "X used Y!", where the move
/// is <paramref name="MaxMove"/> made of <paramref name="From"/>. Whoever shows the battle may show the Max Move by
/// it (plan 25 · Y15); the rules change nothing by it.
/// </summary>
public sealed record MaxMoveUsed(Place Place, string MaxMove, string From) : BattleEvent;

/// <summary>
/// A Pokémon Terastallizes (plan 06 · R23): it rides on the line that says so, and from that line on the Pokémon in
/// the place has the Tera Type <paramref name="TeraType"/> (a type's name, or "Stellar") until the battle ends, and is
/// in <paramref name="Form"/> where that is not null (a Terapagos in its Stellar Form, with <paramref name="MaxHp"/> and
/// <paramref name="Hp"/>). Whoever shows the battle takes them from it (plan 25 gives it a look of its own).
/// </summary>
public sealed record Terastallized(Place Place, string TeraType, string? Form, int MaxHp, int Hp) : BattleEvent;

/// <summary>
/// What a later move leaves on a Pokémon for as long as it stays in (plan 06 · R26b): Salt Cure's salt and Syrup
/// Bomb's syrup, at the enum's end for those to come.
/// </summary>
public enum MoveMark { SaltCure, SyrupBomb }

/// <summary>
/// A later move's mark on a Pokémon comes or goes (plan 06 · R26b): it rides on the line that tells of it, or stands by
/// itself where the mark goes with no line (the syrup's last turn, its user gone). Leaving the field or fainting clears
/// every mark with no event, as it clears a confusion. Whoever shows the battle shows the mark while it lasts.
/// </summary>
public sealed record MarkChanged(Place Place, MoveMark Mark, bool On) : BattleEvent;

/// <summary>
/// A form taken in the middle of a battle raised its most HP, and its HP with it (plan 06 · R27b: Power Construct's
/// Complete Forme): on the line that tells of it, beside its <see cref="Reshaped"/>.
/// </summary>
public sealed record FormHpChanged(Place Place, int MaxHp, int Hp) : BattleEvent;

/// <summary>
/// A wild Pokémon of an SOS battle spends its turn calling for help (plan 14 · B5): it rides on the line that says so,
/// and says whether the call was answered (the ally's own line follows). Whoever shows the battle lets the caller cry
/// out; the rules change nothing by it.
/// </summary>
public sealed record CalledForHelp(Place Caller, bool Answered) : BattleEvent;

/// <summary>
/// An ally that answered a call comes onto the wild side's empty place (plan 14 · B5). It stands by itself just before
/// the ally's own line, which carries its <see cref="Entered"/> (not out of a ball). <paramref name="Pokemon"/> is the
/// rules' own, <paramref name="AsItCame"/> a copy as it came (the rules are a turn ahead of the screen, which shows the
/// copy), and <paramref name="Chain"/> the calls answered in the battle, this one included.
/// </summary>
public sealed record AllyJoined(Place Place, Pokemon Pokemon, Pokemon AsItCame, int Chain) : BattleEvent;

/// <summary>
/// A rotation battle's turntable turns (plan 14 · B7): <paramref name="Way"/> +1 or −1, and <paramref name="Pokemon"/>
/// (the rules' own) is at the front of the place now, with what lasted on it while it waited behind: its own doll
/// (<paramref name="Substitute"/>), and what it brings, told on the same line by a <see cref="CameInWith"/> and a
/// <see cref="VolatileChanged"/>. It rides on the line that says so.
/// </summary>
public sealed record Rotated(Place Place, int Way, Pokemon Pokemon, bool Substitute) : BattleEvent;

/// <summary>
/// The Battle Arena's judge gives a bout that ran its turns its verdict (plan 14 · B9; <see cref="ArenaJudge"/>): the
/// three counts of each side and who won, none on a draw. It rides on the line that says the time is up; the losers'
/// HP falls to nothing on the lines after it.
/// </summary>
public sealed record Judged(ArenaVerdict Verdict) : BattleEvent;

/// <summary>
/// A Battle Royal is over (plan 14 · B13; <see cref="BattleCore.RoyalStanding"/>): the four camps first first (0 the
/// player's, 1 to 3 the other side's places) and each one's score, in the same order. It stands by itself in the log,
/// after the lines that place them.
/// </summary>
public sealed record RoyalPlaced(IReadOnlyList<int> Standing, IReadOnlyList<int> Scores) : BattleEvent;

/// <summary>
/// A trial's totem is wrapped in its aura as the battle opens (plan 23 · Z6; <see cref="BattleCore.Totem"/>): the place
/// of the totem, whose aura the screen draws from this line on. It rides on the line that says so; the stat stages
/// come after it on lines of their own.
/// </summary>
public sealed record TotemAuraRaised(Place Place) : BattleEvent;

/// <summary>
/// A raid's boss behind its barrier (plan 33 · GL3; <see cref="BattleCore.RaidShields"/>): the shields standing from this
/// line on, nought as the barrier falls. It rides on the line that tells of it.
/// </summary>
public sealed record RaidBarrier(Place Place, int Shields) : BattleEvent;

/// <summary>
/// A locked heart shows (plan 44 · SD1, <see cref="Models.HeartLock"/>): the Pokémon in <paramref name="Place"/> carries a
/// lock with <paramref name="Bars"/> of its five bars left. It rides on the line that sends the Pokémon out, as what it
/// brings does (<see cref="CameInWith"/>), and the screen hangs the lock's haze about it from that line on.
/// </summary>
public sealed record LockShown(Place Place, int Bars) : BattleEvent;

/// <summary>
/// A locked Pokémon of the player's breaks loose (plan 44 · SD1): from this line on it heeds an order one time in two and
/// loses a sixteenth of its HP at each turn's end, until it is calmed. It rides on the line that says so.
/// </summary>
public sealed record BrokeLoose(Place Place) : BattleEvent;

/// <summary>
/// A loose Pokémon calmed (plan 44 · SD1, <see cref="ChoiceKind.Calm"/>): its lock has <paramref name="Bars"/> of its bars
/// left after the calm lowered it. It rides on the line that says so.
/// </summary>
public sealed record Calmed(Place Place, int Bars) : BattleEvent;

/// <summary>
/// A locked Pokémon's EXP held by its lock (plan 44 · SD1): <paramref name="Amount"/> more, given when its heart opens. It
/// rides on the line that says so, where an unlocked Pokémon's <see cref="ExpGained"/> would.
/// </summary>
public sealed record ExpHeld(Pokemon Pokemon, int Amount) : BattleEvent;

/// <summary>
/// A tale told (plan 46 · CP11): the trainer of <paramref name="Teller"/>'s side tells <paramref name="Tale"/>, whose rule now
/// holds over the field for <paramref name="Turns"/> turn ends. It rides on the line that names the tale; whoever shows
/// the battle takes the tale's sky from it, never from the rules' field.
/// </summary>
public sealed record TaleTold(BattleSide Teller, string Tale, int Turns) : BattleEvent;

/// <summary>
/// A tale answered (plan 46 · CP11): the trainer of <paramref name="Teller"/>'s side answers the other side's
/// <paramref name="Ended"/> with <paramref name="Tale"/>, which ends the first at once and holds for <paramref name="Turns"/>.
/// </summary>
public sealed record TaleAnswered(BattleSide Teller, string Tale, string Ended, int Turns) : BattleEvent;

/// <summary>A tale's turns are over (plan 46 · CP11): the field is as it was, on the line that says so.</summary>
public sealed record TaleEnded(string Tale) : BattleEvent;

/// <summary>
/// A Pokémon bound to a tale wakes into its Tale Form (<paramref name="Woke"/>) or goes back from it (plan 46 · CP11):
/// <paramref name="Form"/> is the form it now stands in (null: its species' own). It rides on the line that says so.
/// </summary>
public sealed record TaleFormChanged(Place Place, string? Form, bool Woke) : BattleEvent;

/// <summary>
/// A winter mask put on (plan 46 · CP13): the Pokémon in <paramref name="Place"/> wears <paramref name="Mask"/>
/// (<see cref="Data.WinterMasks"/>'s id) for the rest of the battle, its second type and ability the mask's. It rides on
/// the line that says so.
/// </summary>
public sealed record MaskWorn(Place Place, string Mask) : BattleEvent;

/// <summary>A move is used in Hisui's strong or agile style (plan 23 · Z19), on the line that says so.</summary>
public sealed record StyleUsed(Place Place, MoveStyle Style) : BattleEvent;

// ---------------------------------------------------------------- a battle on the clock (plan 49 · LB1)
// What the clock adds to the log: where everyone stands, and a move from its wind-up to where it lands. They stand by
// themselves, written at the tick they happen; a battle of turns writes none of them. Distances are whole centimetres on
// the arena's plane, times ticks of a thirtieth of a second.

/// <summary>Whoever stands on the arena of a battle on the clock.</summary>
public enum LiveWho { Trainer, Mine, Foe }

/// <summary>Someone stands here now, facing this way (in thousandths), every few ticks while they move.</summary>
/// <param name="SideStepping">A Pokémon in the middle of a side-step, which nothing hits.</param>
public sealed record Moved(LiveWho Who, int X, int Z, int FaceX, int FaceZ, bool SideStepping) : BattleEvent;

/// <summary>
/// A Pokémon winds a move up: the shape it will land in, laid on the ground at the tick it is told and never moved after,
/// but for a move that gets ready first, whose shape is laid anew once it is ready (<see cref="Laid"/>), and one that
/// <paramref name="Follows"/> its target until it lands.
/// A strike and a line go from (<paramref name="X"/>, <paramref name="Z"/>) the way of (<paramref name="WayX"/>, <paramref name="WayZ"/>) in
/// thousandths for <paramref name="Reach"/>, <paramref name="Half"/> to each side; a circle is round (<paramref name="X"/>,
/// <paramref name="Z"/>), of a radius of <paramref name="Half"/>. It gets ready for <paramref name="Gathers"/>, winds up for <paramref name="WindUp"/> and lands <paramref name="Travel"/> later.
/// </summary>
public sealed record WindingUp(Place Place, string Move, PokemonType Type, Live.LiveShape Shape, int X, int Z, int WayX, int WayZ,
    int Reach, int Half, int WindUp, int Travel, int Gathers = 0, bool Follows = false) : BattleEvent;

/// <summary>A move that got ready first is about to be let go: its shape is here now, and stays.</summary>
public sealed record Laid(Place Place, int X, int Z, int WayX, int WayZ) : BattleEvent;

/// <summary>A wind-up comes to nothing: its Pokémon flinched, fell, fell asleep, was taken by a fit, was stopped by a Taunt and the like, or was called back.</summary>
public sealed record WindUpBroken(Place Place, string Move) : BattleEvent;

/// <summary>A move lands, and whom its shape has in it; what comes of it is the lines after.</summary>
public sealed record Landed(Place Place, string Move, bool OnTheFoe, bool OnTheTrainer) : BattleEvent;

/// <summary>A move aimed at the Pokémon in a place landed without it: it side-stepped, or had walked out of the shape.</summary>
public sealed record Dodged(Place Place, string Move, bool SideStepped) : BattleEvent;

/// <summary>The move in a slot of a Pokémon's is away for this long from now, whatever was said of it before.</summary>
public sealed record Cooldown(Place Place, int Slot, int Ticks) : BattleEvent;

/// <summary>A wild Pokémon's move took the player's trainer in, for the so-manieth time lately; at the third their Pokémon is stunned.</summary>
public sealed record TrainerStruck(int Lately, bool Stuns) : BattleEvent;
