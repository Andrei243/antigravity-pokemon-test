using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Battle.Effects;
using PokemonPlatinumEngine.Battle.Live;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>What a battle's rules start from. The Pokémon handed over are the core's to change.</summary>
public sealed class CoreSetup
{
    public required Party PlayerParty { get; init; }

    /// <summary>The wild Pokémon met (one, or two in a wild double battle). Empty in trainer battles.</summary>
    public List<Pokemon> WildPokemon { get; init; } = new();

    /// <summary>The opposing trainers: one, or two who each send one Pokémon at a time.</summary>
    public List<Trainer> Trainers { get; init; } = new();

    /// <summary>The first trainer's first Pokémon when it isn't the first of their party.</summary>
    public Pokemon? FirstTrainerPokemon { get; init; }

    public BattleFormat Format { get; init; } = BattleFormat.Single;
    public Random? Random { get; init; }
    public Ruleset? Rules { get; init; }
    public BattleConditions Conditions { get; init; } = new();

    /// <summary>The player's name, for the lines that say it.</summary>
    public string PlayerName { get; init; } = "Player";

    /// <summary>Who chooses for the player's side from inside the core; null when the choices come from outside.</summary>
    public IBattleController? PlayerController { get; init; }

    /// <summary>
    /// The trainer the player's side thinks as when <see cref="PlayerController"/> is the trainer AI (plan 13 · V15,
    /// tests and tools only: Remix's balance check plays a reference team with a trainer's flags). Null, the player's
    /// side thinks with nothing and draws its moves at random, as ever; a recorded battle doesn't keep it.
    /// </summary>
    public Trainer? PlayerTrainer { get; init; }

    /// <summary>Who chooses for the other side; left out, the opponents' own chooser (<see cref="TrainerAi"/>).</summary>
    public IBattleController? EnemyController { get; init; } = TrainerAi.Instance;

    /// <summary>What kind of battle it is (<see cref="BattleKind"/>).</summary>
    public BattleKind Kind { get; init; } = BattleKind.Normal;

    /// <summary>The trainer beside the player in a tag battle: their party fills the player's second place.</summary>
    public Trainer? Partner { get; init; }

    /// <summary>Who chooses for the partner; left out, the trainer AI.</summary>
    public IBattleController? PartnerController { get; init; } = TrainerAi.Instance;

    /// <summary>The player can't run from this battle.</summary>
    public bool CannotFlee { get; init; }

    /// <summary>The game's first battle: no critical hits (<c>BATTLE_STATUS_FIRST_BATTLE</c>).</summary>
    public bool FirstBattle { get; init; }

    /// <summary>The Safari Balls or Park Balls the player has.</summary>
    public int SpecialBalls { get; init; }

    /// <summary>
    /// How many more Pokémon the player's team and boxes hold, where a catch joins them; null where nobody counts (a
    /// battle given no PC, a battle watched, the lesson, Pal Park and the Bug-Catching Contest, whose catches go
    /// elsewhere). With none left no ball is thrown, as the original's battle bag refuses one
    /// (<c>BattleBag_Text_CantUseBallNoRoomLeft</c>): the catch had nowhere to go, and was dropped. It bounds only what
    /// the player may choose, so a record made under it replays under none, and a recorded battle's file doesn't keep it.
    /// </summary>
    public int? RoomForCatches { get; init; }

    /// <summary>
    /// Hoenn's Safari Zone (plan 21 · H11, part e): the Safari battle is Emerald's, with POKéBLOCK and GO NEAR in place of
    /// the Great Marsh's bait and mud, its catch and escape factors in place of the Marsh's stages.
    /// </summary>
    public bool EmeraldSafari { get; init; }

    /// <summary>
    /// A battle of the Battle Frontier (<c>BATTLE_TYPE_FRONTIER</c>, plan 06 · R18a): no item from the bag
    /// (<c>PLAYER_INPUT_ITEM</c>), no EXP (<c>BATTLE_TYPE_NO_EXPERIENCE</c>), no money won or lost and nothing picked up
    /// (<c>subscript_battle_won</c>, <c>subscript_battle_lost</c>), RUN gives the match up, a Soul Dew does nothing
    /// (<c>BattleSystem_CalcMoveDamage</c>), the foes may take the player's items (<c>BtlCmd_TryStealItem</c>), every
    /// Pokémon obeys (<c>BattleSystem_CheckObedience</c>) and Burmy keeps its cloak (<c>BattleSystem_SetBurmyForm</c>).
    /// </summary>
    public bool Frontier { get; init; }

    /// <summary>
    /// A battle that is no part of a game (the Battle Room's puzzles, plan 13 · V26): no EXP, no prize and nothing picked
    /// up, as in the Frontier, with the bag and running left as they are.
    /// </summary>
    public bool NoRewards { get; init; }

    /// <summary>
    /// Nothing may be used from the bag by either side (plan 14 · B14, Let's Go's Master Trainers; plan 13 · V5's run
    /// rule of the same name): <see cref="BattleCore.WhyNot"/> refuses every item, and the trainer AI reaches for none.
    /// </summary>
    public bool NoBattleItems { get; init; }

    /// <summary>
    /// Battle Style Shift (plan 08 · P1; the original's <c>OPTIONS_BATTLE_STYLE_SHIFT</c>): when a trainer's Pokémon
    /// faints with another to come, the player is asked whether to switch before it comes in
    /// (<see cref="SwitchOfferRequest"/>). Off unless given, which is Set: nothing is asked.
    /// </summary>
    public bool OffersSwitch { get; init; }

    /// <summary>
    /// The player carries the Reclaimer (plan 44 · SD1): a ball may be thrown at a trainer's locked Pokémon, which
    /// <see cref="BattleCore.WhyNot"/> refuses for any other. Off unless given; read only under rules with locked hearts.
    /// </summary>
    public bool Reclaimer { get; init; }

    /// <summary>A den's Mega Dynamax boss (plan 06 · R20c): the wild side has a Key Stone and a Mega Max Band.</summary>
    public bool MegaMaxDen { get; init; }

    /// <summary>A Max Raid den's battle (plan 33 · GL3): its stars and the three raiders; null for any other.</summary>
    public RaidTerms? Raid { get; init; }

    /// <summary>
    /// The difficulty chosen at NEW GAME (plan 13 · V2): under Easy a battle gives three halves of the EXP
    /// (<see cref="DifficultyRules.ScaleExp"/>). Normal unless given, which changes nothing; a record of the battle keeps it.
    /// </summary>
    public Difficulty Difficulty { get; init; } = Difficulty.Normal;

    /// <summary>
    /// The level no Pokémon of the player's grows past in this battle (plan 13 · V3, <see cref="RunRules.LevelCap"/>): EXP
    /// stops at the start of this level (<see cref="LevelCaps.Allowed"/>) and the battle says so once. 0 for none, which
    /// changes nothing; a record of the battle keeps it.
    /// </summary>
    public int RunLevelCap { get; init; }

    /// <summary>
    /// The battle is fought in a region the game crossed into (plan 18 · W4b-3, Design C): every EXP it gives is half as
    /// much again (<see cref="LevelCaps.CrossedExp"/>), after the formula and before Easy's three halves, with which it
    /// stacks. Off unless given, which changes nothing; a record of the battle keeps it.
    /// </summary>
    public bool CrossedExp { get; init; }

    /// <summary>
    /// The Nuzlocke's terms for this battle (plan 13 · V4): no revive for the player, and a wild Pokémon that may not be
    /// caught refuses every ball (<see cref="NuzlockeTerms.Catch"/>). Null for none, which changes nothing. A record of the
    /// battle doesn't keep it: it only refuses choices, so the answers a battle was given replay alike without it.
    /// </summary>
    public NuzlockeTerms? Nuzlocke { get; init; }

    /// <summary>
    /// The run's restrictions on this battle (plan 13 · V5): no ball at all, no running, and a Monotype every Pokémon
    /// caught must have, each refused for the player's side in <see cref="BattleCore.WhyNot"/>. Null for none, which changes
    /// nothing; like <see cref="Nuzlocke"/> a record of the battle doesn't keep it.
    /// </summary>
    public RunTerms? Restrictions { get; init; }

    /// <summary>
    /// The player has a Key Stone (plan 06 · R20): under rules with <see cref="Ruleset.MegaEvolution"/> one of their
    /// own Pokémon may Mega Evolve once in the battle. A trainer has theirs as <see cref="Trainer.KeyStone"/>.
    /// </summary>
    public bool KeyStone { get; init; }

    /// <summary>
    /// The player has a Z-Ring (plan 06 · R21): under rules with <see cref="Ruleset.ZMoves"/> one of their own Pokémon
    /// may use a Z-Move once in the battle, and one may Ultra Burst. A trainer has theirs as <see cref="Trainer.ZRing"/>.
    /// </summary>
    public bool ZRing { get; init; }

    /// <summary>
    /// The player has a Dynamax Band (plan 06 · R22): under rules with <see cref="Ruleset.Dynamax"/> one of their own
    /// Pokémon may Dynamax once in the battle. A trainer has theirs as <see cref="Trainer.DynamaxBand"/>.
    /// </summary>
    public bool DynamaxBand { get; init; }

    /// <summary>The player has a Mega Max Band (plan 06 · R20c): under rules with <see cref="Ruleset.MegaDynamax"/> a Mega of theirs may Dynamax. A trainer has theirs as <see cref="Trainer.MegaMaxBand"/>.</summary>
    public bool MegaMaxBand { get; init; }

    /// <summary>
    /// The tales the player may tell (plan 46 · CP11): the ids of those learned, with the Book of Tales in the bag; null
    /// with no Book. A trainer has theirs as <see cref="Trainer.Tales"/>.
    /// </summary>
    public IReadOnlyList<string>? Tales { get; init; }

    /// <summary>The tales' rules this battle reads (null: the game's, <see cref="TaleTable.Default"/>); a test hands one of its own.</summary>
    public TaleTable? TaleTable { get; init; }

    /// <summary>
    /// The winter masks the player holds (plan 46 · CP13; <see cref="WinterMasks"/>'s ids, those in the bag); null or
    /// empty for none. A trainer has theirs as <see cref="Trainer.Masks"/>.
    /// </summary>
    public IReadOnlyList<string>? Masks { get; init; }

    /// <summary>
    /// The player has a Tera Orb (plan 06 · R23): under rules with <see cref="Ruleset.Terastallization"/> one of their
    /// own Pokémon may Terastallize once in the battle. A trainer has theirs as <see cref="Trainer.TeraOrb"/>.
    /// </summary>
    public bool TeraOrb { get; init; }

    /// <summary>
    /// A battle of the Battle Palace (plan 14 · B9): every Pokémon on both sides chooses by its nature
    /// (<see cref="PalaceController"/>), nobody is asked, and one at half its HP says so once. A record keeps it.
    /// </summary>
    public bool Palace { get; init; }

    /// <summary>
    /// A battle of the Battle Arena (plan 14 · B9): a bout of two facing each other that has run this many turns with both
    /// standing is judged (<see cref="ArenaJudge"/>, the <see cref="Judged"/> event) and the loser falls; the player may
    /// not switch, and the next in the team's order comes in. 0 for none, which changes nothing. A record keeps it.
    /// </summary>
    public int TurnLimit { get; init; }

    /// <summary>
    /// A staged battle's first term (docs/mechanics/rulings.md, "Staged battles"): the foe's level is drawn as ??? on the
    /// screen. The rules read nothing of it but that the battle is staged (<see cref="BattleCore.Staged"/>); a record keeps it.
    /// </summary>
    public bool HideLevel { get; init; }

    /// <summary>
    /// A staged battle's second term: every move aimed at a Pokémon of the other side fails with a fixed line, and does
    /// nothing at all to anyone (<see cref="BattleCore.Untouched"/>). Off unless given, which changes nothing; a record keeps it.
    /// </summary>
    public bool Untouchable { get; init; }

    /// <summary>
    /// A staged battle's third term: the other side chooses nothing and is asked nothing; each turn it only watches, and
    /// says so. Off unless given, which changes nothing; a record keeps it.
    /// </summary>
    public bool Passive { get; init; }

    /// <summary>
    /// A staged battle ends by itself after this many turns, as the wild Pokémon's flight (<see cref="BattleResult.EnemyFled"/>).
    /// 0 for never, which changes nothing; a record keeps it.
    /// </summary>
    public int EndAfterTurns { get; init; }

    /// <summary>A wary meeting (plan 46 · CP25b): the other side only watches for this many turns (<see cref="BattleCore.WatchTurns"/>). 0 for none; a record keeps it.</summary>
    public int WatchTurns { get; init; }

    /// <summary>A wary meeting's flight: the other side runs at the end of this turn (<see cref="BattleCore.FleeAfterTurns"/>). 0 for never; a record keeps it.</summary>
    public int FleeAfterTurns { get; init; }

    /// <summary>
    /// A battle between two players (plan 28 · I4): both sides answered from outside, either of whom may give the match
    /// up at any question (<see cref="ChoiceKind.Forfeit"/>) and neither of whom may run. Made by
    /// <see cref="Link.LinkSetup"/> beside <see cref="Frontier"/>, whose rules it takes whole. Off unless given, which
    /// changes nothing; a record of the battle keeps it.
    /// </summary>
    public bool Link { get; init; }
}

/// <summary>
/// The rules of a battle and nothing else (plan 06 · R2): no screen, no sound, no keys, no clock. It is given the
/// two sides and a source of random numbers, asks for choices (<see cref="Request"/>), and each time it is answered
/// (<see cref="Submit"/>) works out everything that follows from them and writes it into its log
/// (<see cref="TakeLog"/>), up to the next thing it has to ask. The same seed and the same choices give the same
/// log, on any machine: that is a replay, and it is what a server runs for two players.
/// <para>
/// It changes the Pokémon it was handed as it goes, at once: a hit's damage is taken when the hit is worked out,
/// not when someone has read the line about it. So whoever shows the battle hands it copies and lets the log tell
/// them when each change is seen (<see cref="BattleEngine"/> does). Abilities and held items join in through
/// <see cref="BattleEffect"/>'s hooks, with the core as their <see cref="IBattleContext"/>.
/// </para>
/// Split over BattleCore.*.cs: this file is a battle's course and who goes first; .Choices.cs what may be chosen;
/// .Moves.cs a move from the checks before it to what follows it; .Effects.cs what each move does of its own;
/// .Switch.cs coming and going; .Turn.cs the end of a turn; .Context.cs the changes of HP, stats and conditions
/// that everything goes through.
/// </summary>
public sealed partial class BattleCore : IBattleContext
{
    public Party PlayerParty { get; }
    public IReadOnlyList<Trainer> Trainers { get; }
    public IReadOnlyList<Pokemon> WildPokemon { get; }
    public BattleFormat Format { get; }
    public Ruleset Rules { get; }

    public bool HealBlocked(Battler battler) => Rules.HealBlockStopsEveryHeal && battler.Volatile.HealBlockTurns > 0;
    public BattleConditions Conditions { get; }
    public Random Random => rng;

    public bool IsTrainerBattle => Trainers.Count > 0;
    public bool IsDouble => Format == BattleFormat.Double;

    /// <summary>One against one: no side has a second place (what a wild battle with others on the field isn't, a horde's included).</summary>
    // A rotation battle is one against one on the field (plan 14 · B7)
    public bool IsSingle => Format is BattleFormat.Single or BattleFormat.Rotation;

    /// <summary>The places on each side: one each in a single battle, two in a double, one against up to five in a horde.</summary>
    public IReadOnlyList<Battler> PlayerSlots { get; }
    public IReadOnlyList<Battler> EnemySlots { get; }
    public IEnumerable<Battler> AllBattlers => PlayerSlots.Concat(EnemySlots);

    /// <summary>The weather, the rooms and what each side has up or underfoot (plan 06 · R3).</summary>
    public FieldState Field { get; } = new();

    public BattleResult Result { get; private set; } = BattleResult.None;

    /// <summary>Turns played to their end; in a battle on the clock (plan 49 · LB1) the tick it stands at, which every rule reads through its own seconds (<see cref="FieldState.TurnsSince"/>).</summary>
    public int Turn { get; private set; }

    /// <summary>What the core waits for; null once the battle is over.</summary>
    public BattleRequest? Request { get; private set; }

    /// <summary>The player's Pokémon that gained a level, in the order they did.</summary>
    public IReadOnlyList<Pokemon> LeveledUp => leveledUp;

    /// <summary>What Pay Day has scattered for the player so far; picked up with the winnings.</summary>
    public int PayDayMoney { get; private set; }

    /// <summary>What kind of battle it is: a roamer, the catching lesson, the Great Marsh, Pal Park (plan 06 · R9).</summary>
    public BattleKind Kind { get; }

    /// <summary>The trainer beside the player in a tag battle, whose Pokémon stand in the player's second place.</summary>
    public Trainer? Partner { get; }

    /// <summary>Whom the player's own places think as under the trainer AI (<see cref="CoreSetup.PlayerTrainer"/>); null for nobody.</summary>
    public Trainer? PlayerTrainer { get; }

    /// <summary>The player can't run from this battle.</summary>
    public bool CannotFlee { get; }

    /// <summary>The game's first battle, which has no critical hits.</summary>
    public bool FirstBattle { get; }

    /// <summary>A battle of the Battle Frontier, with the rules of its own (<see cref="CoreSetup.Frontier"/>).</summary>
    public bool Frontier { get; }

    /// <summary>No EXP, prize or find (<see cref="CoreSetup.NoRewards"/>).</summary>
    public bool NoRewards { get; }

    /// <summary>Nothing may be used from the bag by either side (<see cref="CoreSetup.NoBattleItems"/>).</summary>
    public bool NoBattleItems { get; }

    /// <summary>Battle Style Shift: the player is offered a switch before a trainer's next Pokémon comes in (<see cref="CoreSetup.OffersSwitch"/>).</summary>
    public bool OffersSwitch { get; }

    /// <summary>The difficulty the battle is fought under (<see cref="CoreSetup.Difficulty"/>).</summary>
    public Difficulty Difficulty { get; }

    /// <summary>The level EXP stops at in this battle (<see cref="CoreSetup.RunLevelCap"/>), null for none.</summary>
    public int? RunLevelCap { get; }

    /// <summary>Whether this battle's EXP is a crossed region's, half as much again (<see cref="CoreSetup.CrossedExp"/>).</summary>
    public bool CrossedExp { get; }

    /// <summary>The Nuzlocke's terms (<see cref="CoreSetup.Nuzlocke"/>), null for none.</summary>
    public NuzlockeTerms? Nuzlocke { get; }

    /// <summary>The run's restrictions (<see cref="CoreSetup.Restrictions"/>), null for none.</summary>
    public RunTerms? Restrictions { get; }

    /// <summary>No critical hit lands in the catching lesson or the first battle (<c>BtlCmd_CalcCrit</c>).</summary>
    internal bool NoCriticalHits => Kind == BattleKind.CatchingLesson || FirstBattle;

    /// <summary>The Safari Balls or Park Balls left, in the Great Marsh and Pal Park.</summary>
    public int SpecialBalls { get; private set; }

    /// <summary>The places the player's team and boxes had for a catch as the battle began (<see cref="CoreSetup.RoomForCatches"/>); null where nobody counts.</summary>
    public int? RoomForCatches { get; }

    /// <summary>Whether a ball must be refused for want of a place for what it catches: every place is taken, by those there already or by those reclaimed this battle.</summary>
    internal bool NoRoomForACatch => RoomForCatches is { } room && reclaimed.Count >= room;

    /// <summary>What a ball is refused with when the team and every box are full: a line of our own on the original's refusal.</summary>
    public static string NoRoomRefusal => Text.Of("battle.noRoomForACatch");

    /// <summary>What the trainer AI knows of the battle (the moves, abilities and items it has seen, its trainers' items).</summary>
    public Ai.AiMemory AiMemory { get; } = new();

    /// <summary>The Great Marsh's two counters (the original's <c>safariCatchStage</c> and <c>safariEscapeCount</c>, 0 to 12, 6 to begin with): bait and mud move them.</summary>
    public int SafariCatchStage { get; private set; } = 6;
    public int SafariEscapeCount { get; private set; } = 6;

    /// <summary>Hoenn's Safari Zone plays Emerald's Safari battle (<see cref="CoreSetup.EmeraldSafari"/>).</summary>
    public bool EmeraldSafari { get; }

    /// <summary>
    /// Emerald's two factors (<c>safariCatchFactor</c>, 0 to 20, the species' catch rate × 100 / 1275 to begin with;
    /// <c>safariEscapeFactor</c>, 0 to 20, 3 to begin with): GO NEAR raises both, a Pokéblock lowers the second.
    /// </summary>
    public int SafariCatchFactor { get; private set; }
    public int SafariEscapeFactor { get; private set; } = 3;

    /// <summary>Emerald's <c>safariGoNearCounter</c> and <c>safariPkblThrowCounter</c> (each 0 to 3), and every Pokéblock thrown.</summary>
    public int SafariGoNearCount { get; private set; }
    public int SafariPokeblockCount { get; private set; }
    public int PokeblocksThrown { get; private set; }

    private readonly Random rng;
    private readonly string playerName;
    private readonly IBattleController? playerController, enemyController, partnerController;
    private readonly Pokemon? firstTrainerPokemon;
    private readonly List<Pokemon> leveledUp = new();
    private readonly HashSet<Pokemon> sentOut = new();

    /// <summary>The player's own Pokémon that were sent out in the battle (<c>battleParticipantMask</c>).</summary>
    public IReadOnlyCollection<Pokemon> SentOut => sentOut;

    /// <summary>What losing cost the player (<see cref="Formulas.MoneyPenalty"/>): taken off their money once the battle is over.</summary>
    public int MoneyLost { get; private set; }
    private readonly List<BattleEvent> log = new();
    private readonly List<IReadOnlyList<BattleChoice>> answers = new();
    private readonly uint? startedFrom;
    private int taken;
    private IEnumerator<BattleRequest>? course;
    private IReadOnlyList<BattleChoice> answer = new List<BattleChoice>();
    private int runAttempts;

    public BattleCore(CoreSetup setup)
    {
        PlayerParty = setup.PlayerParty;
        Trainers = setup.Trainers;
        WildPokemon = setup.WildPokemon;
        Rules = setup.Rules ?? Ruleset.Current;
        Conditions = setup.Conditions;
        rng = setup.Random ?? new BattleRandom(unchecked((uint)Dice.Shared.Next()));
        startedFrom = (rng as BattleRandom)?.State;
        playerName = setup.PlayerName;
        firstTrainerPokemon = setup.FirstTrainerPokemon;
        // The Battle Palace's Pokémon choose for themselves on both sides; the Arena judges its bouts (plan 14 · B9)
        Palace = setup.Palace;
        TurnLimit = Math.Max(0, setup.TurnLimit);
        playerController = setup.PlayerController ?? (Palace ? PalaceController.Instance : null);
        enemyController = Palace ? PalaceController.Instance : setup.EnemyController;
        partnerController = setup.PartnerController;
        Kind = setup.Kind;
        PlayerTrainer = setup.PlayerTrainer;
        // A Rogue Mega can't be run from, whatever the setup says (plan 23 · Z22)
        CannotFlee = setup.CannotFlee || setup.Kind == BattleKind.Rogue;
        FirstBattle = setup.FirstBattle;
        Frontier = setup.Frontier;
        Link = setup.Link;
        NoRewards = setup.NoRewards;
        OffersSwitch = setup.OffersSwitch;
        Reclaimer = setup.Reclaimer;
        MegaMaxDen = setup.MegaMaxDen;
        Difficulty = setup.Difficulty;
        RunLevelCap = setup.RunLevelCap > 0 ? setup.RunLevelCap : null;
        CrossedExp = setup.CrossedExp;
        Nuzlocke = setup.Nuzlocke;
        Restrictions = setup.Restrictions;
        KeyStone = setup.KeyStone;
        ZRing = setup.ZRing;
        DynamaxBand = setup.DynamaxBand;
        MegaMaxBand = setup.MegaMaxBand;
        TeraOrb = setup.TeraOrb;
        PlayerTales = setup.Tales;
        talesGiven = setup.TaleTable;
        PlayerMasks = setup.Masks is { Count: > 0 } masks ? masks : null;
        Field.Frontier = Frontier;
        NoBattleItems = setup.NoBattleItems;
        Field.Inverse = Conditions.Inverse;
        SpecialBalls = setup.SpecialBalls;
        RoomForCatches = setup.RoomForCatches;
        EmeraldSafari = setup.EmeraldSafari && Kind == BattleKind.Safari;
        // Emerald's catch factor begins from the species' catch rate (TryDoEventsBeforeFirstTurn)
        if (EmeraldSafari && setup.WildPokemon.FirstOrDefault() is { } met) SafariCatchFactor = met.CatchRate * 100 / 1275;
        safariFleeFactor = SafariEscapeFactor;
        Partner = Kind is BattleKind.Safari or BattleKind.PalPark ? null : setup.Partner;

        // A double battle needs two Pokémon able to fight on each side; a partner brings the player's second. A horde
        // needs the rules that have it and wild Pokémon enough (plan 14 · B3): what can't be had falls back
        Format = BattleFormats.FallBack(setup.Format, PlayerParty.Members.Count(p => !p.IsFainted), Partner?.Party.Members.Count(p => !p.IsFainted) ?? 0,
            Partner != null, Trainers.Count, Trainers.Count == 0 ? 0 : setup.Format == BattleFormat.Royal ? Trainers.Min(t => t.Party.Members.Count(p => !p.IsFainted))
                : Trainers[0].Party.Members.Count(p => !p.IsFainted), WildPokemon.Count,
            Kind, Rules, out bool partnerStays);
        if (!partnerStays) Partner = null;
        // A Battle Royal is fought for its placing alone, from the team alone: no EXP, prize or white-out, and nothing from the bag (plan 14 · B13)
        if (IsRoyal)
        {
            NoRewards = true;
            NoBattleItems = true;
        }
        // Nothing is used from the bag in a raid (plan 33 · GL3); its catch is the den's, after the battle
        if (IsRaid) NoBattleItems = true;
        // A staged battle (a foe that can't be beaten or can't be touched) gives nothing and takes nothing
        HideLevel = setup.HideLevel;
        Untouchable = setup.Untouchable;
        Passive = setup.Passive;
        EndAfterTurns = Math.Max(0, setup.EndAfterTurns);
        // A wary meeting's watching and its flight (plan 46 · CP25b): no staged terms, so the battle gives and takes as any
        WatchTurns = Math.Max(0, setup.WatchTurns);
        FleeAfterTurns = Math.Max(0, setup.FleeAfterTurns);
        if (Staged) NoRewards = true;
        int slots = Format.PlacesOf(BattleSide.Player);
        // A horde of fewer than five is fought with as many places as it has Pokémon
        int foeSlots = IsHorde ? Math.Min(Format.PlacesOf(BattleSide.Enemy), WildPokemon.Count) : Format.PlacesOf(BattleSide.Enemy);
        // Every place draws a number for the turn: the original's four, or a number for each a horde can have. A raid's
        // side has four places too, numbered 0, 2, 4 and 6: a Quick Claw in the third or fourth raider's hands read
        // past the four (it reached them only by changing hands, since the raiders hold nothing of their own)
        speedRolls = new int[IsHorde || IsTriple || IsRoyal || IsRaid ? Place.MaxNumber : 4];

        PlayerSlots = Enumerable.Range(0, slots).Select(i => new Battler(BattleSide.Player, i)
        {
            Roster = i == 1 && Partner != null ? Partner.Party : PlayerParty,
            Trainer = i == 1 ? Partner : null,
            Field = Field
        }).ToList();
        foreach (var p in PlayerParty.Members) Evolution.BeginBattle(p);
        EnemySlots = Enumerable.Range(0, foeSlots).Select(i => new Battler(BattleSide.Enemy, i) { Field = Field }).ToList();
        Field.WeatherIgnored = () => AllBattlers.Any(b => b.IsActive && BattleEffects.Of(b).Any(e => e.IgnoresWeather));
        Field.MudSport = () => AllBattlers.Any(b => b.IsActive && b.Volatile.MudSport);
        Field.WaterSport = () => AllBattlers.Any(b => b.IsActive && b.Volatile.WaterSport);
        Field.Standing = side => SlotsOf(side).Count(b => b.IsActive);
        Field.Turn = () => Turn;
        Field.Battlers = () => AllBattlers;

        // The first Pokémon in: the first ones able to fight (a partner sends its own first)
        var leads = PlayerParty.Members.Where(p => !p.IsFainted).Take(Partner != null || IsRaid ? 1 : slots).ToList();
        if (leads.Count == 0) leads.Add(PlayerParty.Members.First());
        if (Partner != null) leads.Add(Partner.Party.Members.First(p => !p.IsFainted));
        for (int i = 0; i < leads.Count; i++) PlayerSlots[i].Pokemon = leads[i];

        for (int i = 0; i < foeSlots; i++)
        {
            var place = EnemySlots[i];
            if (IsTrainerBattle)
            {
                var trainer = Trainers[Math.Min(i, Trainers.Count - 1)];
                place.Trainer = trainer;
                place.Roster = trainer.Party;
                place.Pokemon = i == 0 && firstTrainerPokemon != null
                    ? firstTrainerPokemon
                    : NextFromRoster(place, EnemySlots.Take(i).Select(b => b.Pokemon));
            }
            else if (i < WildPokemon.Count)
            {
                place.Pokemon = WildPokemon[i];
            }
        }

        foreach (var b in AllBattlers.Where(b => b.Pokemon != null)) b.Pokemon!.ResetStatStages();
        // A rotation battle's two seats behind each front (plan 14 · B7)
        SetUpTheTurntables();
        // A sky battle's teams can all fly (plan 14 · B2)
        CheckTheSky();
        // A raid's three raiders beside the player (plan 33 · GL3)
        SetUpTheRaid(setup.Raid);
    }

    // ---------------------------------------------------------------- asking and answering

    /// <summary>Plays the opening, up to the first choice.</summary>
    public void Start()
    {
        if (course != null || IsLive) throw new InvalidOperationException("The battle has already started");
        course = Course().GetEnumerator();
        Step();
    }

    /// <summary>Answers <see cref="Request"/> and plays on to the next one, or to the end.</summary>
    public void Submit(params BattleChoice[] choices) => Submit((IReadOnlyList<BattleChoice>)choices);

    public void Submit(IReadOnlyList<BattleChoice> choices)
    {
        // A player of a link battle gives the match up at any question (plan 28 · I4)
        if (choices.FirstOrDefault(c => c.Kind == ChoiceKind.Forfeit) is { } giving)
        {
            Forfeit(giving);
            return;
        }
        switch (Request)
        {
            case null:
                throw new InvalidOperationException("The battle isn't waiting for a choice");
            case ActionRequest asked:
                var missing = asked.Places.Where(p => choices.Count(c => c.Who == p) != 1).ToList();
                if (missing.Count > 0 || choices.Count != asked.Places.Count)
                    throw new ArgumentException($"One choice is wanted for each of: {string.Join(", ", asked.Places)}");
                foreach (var choice in choices)
                    if (WhyNot(choice) is { } refusal) throw new ArgumentException(refusal);
                // One Mega Evolution a trainer (plan 06 · R20): two in one answer are refused
                if (choices.Where(c => c.Mega).GroupBy(c => MegaKey(At(c.Who))).Any(g => g.Count() > 1))
                    throw new ArgumentException(Text.Of("battle.megaOnlyOnce"));
                // And one Z-Move and one Ultra Burst (plan 06 · R21)
                RefuseTwoZ(choices);
                // And one Dynamax (plan 06 · R22)
                RefuseTwoDynamax(choices);
                // And one Terastallization (plan 06 · R23)
                RefuseTwoTera(choices);
                // And one tale (plan 46 · CP11)
                RefuseTwoTales(choices);
                // And one mask (plan 46 · CP13)
                RefuseTwoMasks(choices);
                break;
            case ReplacementRequest replacement:
                if (choices.Count != 1 || choices[0].Kind != ChoiceKind.Switch || choices[0].Who != replacement.Place || !CanSendIn(At(replacement.Place), choices[0].SwitchTo))
                    throw new ArgumentException($"A Pokémon able to fight is wanted for {replacement.Place}");
                break;
            case SwitchOfferRequest offer:
                if (choices.Count != 1 || choices[0].Who != offer.Place || choices[0].Kind is not (ChoiceKind.Stay or ChoiceKind.Switch))
                    throw new ArgumentException($"Stay or a switch is wanted for {offer.Place}");
                if (WhyNot(choices[0]) is { } refused) throw new ArgumentException(refused);
                break;
        }
        answer = choices.ToList();
        answers.Add(answer);
        Step();
    }

    private void Step()
    {
        // A link battle's lines are written for both its players (plan 28 · I3): each side's view reads its own
        using var narration = Narration.ForBothSides(Link);
        Request = course!.MoveNext() ? course.Current : null;
    }

    /// <summary>How the player is named to the other side of a link battle: as a trainer of their class (plan 28 · I3).</summary>
    private string PlayerTitle => Text.Of("battle.fullTitle", ("class", Trainer.ClassName(PokemonPlatinumEngine.Battle.Sim.Link.LinkSetup.PlayerClass)), ("name", playerName));

    /// <summary>
    /// The battle so far, small enough to keep or send: where its random numbers began and every answer it was
    /// given from outside. Null when its numbers aren't a <see cref="BattleRandom"/>'s: nothing else comes out
    /// the same everywhere. Null for a battle on the clock too, whose record is its ticks' (<see cref="Live.LiveRecord"/>).
    /// </summary>
    public BattleRecord? Record => !IsLive && startedFrom is uint seed ? new BattleRecord(seed, answers.ToList(), Inverse, OffersSwitch, Difficulty, RunLevelCap ?? 0, Format, CrossedExp, LaterMechanicsBarred, FriendPartner, InTheAir, Reclaimer, Styles,
        learned.Count > 0 ? learned.ToList() : null) : null;

    // The moves taken in place of others while the battle was fought (LearnedMove), in the order they were taken
    private readonly List<LearnedMove> learned = new();

    /// <summary>
    /// A wanted move takes the place of one the Pokémon knew (the screen's question answered, or a record's answer
    /// played again): the rules' own Pokémon takes it, and the record keeps that it did. <paramref name="wanted"/> is
    /// the place of the <see cref="MoveWanted"/> among the battle's, from nought. Nothing is said and nothing drawn:
    /// the rules never ask this question, and a battle nobody answers it in (the golden ones) is what it was.
    /// </summary>
    public void Learn(int wanted, Pokemon pokemon, int slot, string move)
    {
        if (slot < 0 || slot >= pokemon.Moves.Count) return;
        pokemon.ReplaceMove(slot, move);
        learned.Add(new LearnedMove(wanted, slot));
    }

    /// <summary>The wanted moves the log holds from an event on, each with its place among the battle's.</summary>
    private void LearnAsRecorded(BattleRecord record, ref int read, ref int wanted)
    {
        for (; read < log.Count; read++)
        {
            if (log[read] is not MoveWanted want) continue;
            int at = wanted++;
            if (record.Learned == null) continue;
            foreach (var taken in record.Learned)
                if (taken.Wanted == at) Learn(at, want.Pokemon, taken.Slot, want.Move);
        }
    }

    /// <summary>
    /// A friend chooses for the partner's place (plan 13 · V20): there is a partner, and nobody inside the rules thinks
    /// for it, so its place is asked from outside like the player's own and its answers are the record's.
    /// </summary>
    public bool FriendPartner => Partner != null && partnerController == null;

    /// <summary>
    /// Plays a record through. The battle must be new, between teams as they were when the recorded one began,
    /// and have been given a <see cref="BattleRandom"/> of the record's seed: then its log is the recorded
    /// battle's, line for line.
    /// </summary>
    public void Replay(BattleRecord record)
    {
        if (startedFrom != record.Seed) throw new ArgumentException("A replay starts from the record's own seed");
        if (Inverse != record.Inverse) throw new ArgumentException("A replay is fought under the record's own chart: an inverse battle's as an inverse battle");
        if (OffersSwitch != record.OffersSwitch) throw new ArgumentException("A replay offers a switch where the recorded battle did (plan 08 · P1): Shift's as Shift's");
        if (Difficulty != record.Difficulty) throw new ArgumentException("A replay is fought under the record's own difficulty (plan 13 · V2): Easy's EXP as Easy's");
        if ((RunLevelCap ?? 0) != record.RunLevelCap) throw new ArgumentException("A replay is fought under the record's own level cap (plan 13 · V3): a capped battle's EXP as capped");
        if (LaterMechanicsBarred != record.NoLaterMechanics) throw new ArgumentException("A replay bars the later mechanics where the recorded battle did (plan 06 · R30): the trainers' choices hang on it");
        if (CrossedExp != record.CrossedExp) throw new ArgumentException("A replay gives the record's own EXP (plan 18 · W4b-3): a crossed region's half again as such");
        if (FriendPartner != record.FriendPartner) throw new ArgumentException("A replay is answered for the partner's place where the recorded battle was (plan 13 · V20): a friend's answers as a friend's");
        if (InTheAir != record.InTheAir) throw new ArgumentException("A replay is fought where the recorded battle was (plan 14 · B2): a sky battle's in the air");
        if (Styles != record.Styles) throw new ArgumentException("A replay offers the battle styles where the recorded battle did (plan 23 · Z19): Hisui's as Hisui's");
        if (Reclaimer != record.Reclaimer) throw new ArgumentException("A replay carries the Reclaimer where the recorded battle did (plan 44 · SD1): a reclaim's ball as thrown");
        if (record.Format is { } format && format != Format) throw new ArgumentException("A replay is fought in the record's own format (plan 14 · B3): a horde's as a horde");
        // A move taken in place of another is taken where it was: once the log has told of the wanted move, before
        // the answer after it (the screen asked its question while that stretch of the log was read)
        int read = 0, wanted = 0;
        Start();
        LearnAsRecorded(record, ref read, ref wanted);
        foreach (var answered in record.Answers)
        {
            Submit(answered);
            LearnAsRecorded(record, ref read, ref wanted);
        }
    }

    /// <summary>Everything that has happened, from the first line on.</summary>
    public IReadOnlyList<BattleEvent> Log => log;

    /// <summary>Takes what has happened since the last time this was asked.</summary>
    public List<BattleEvent> TakeLog()
    {
        var fresh = log.GetRange(taken, log.Count - taken);
        taken = log.Count;
        return fresh;
    }

    /// <summary>The place a battler stands in.</summary>
    public Battler At(Place place) => SlotsOf(place.Side)[place.Slot];

    public IReadOnlyList<Battler> SlotsOf(BattleSide side) => side == BattleSide.Player ? PlayerSlots : EnemySlots;

    private static BattleSide Other(BattleSide side) => side == BattleSide.Player ? BattleSide.Enemy : BattleSide.Player;

    /// <summary>
    /// Who chooses for a place from inside the core: the opponents' chooser for the other side, the partner's for the
    /// partner's place, the player's own (null: the choices come from outside) for the player's. The catching
    /// lesson's helper chooses by itself.
    /// </summary>
    private IBattleController? ControllerOf(Battler b)
    {
        if (!b.IsPlayerSide) return enemyController;
        // (a raider beside the player is thought for as a partner is: plan 33 · GL3)
        if (b.Trainer != null) return partnerController ?? (IsRaid ? TrainerAi.Instance : null);
        if (Kind == BattleKind.CatchingLesson) return TrainerAi.Instance;
        return playerController;
    }

    /// <summary>The player's party member at this position could come in: it can fight and isn't out already.</summary>
    public bool CanSendIn(int partyIndex) => CanSendIn(PlayerSlots[0], partyIndex);

    /// <summary>The member at this position of the party that sends Pokémon to this place could come in there.</summary>
    public bool CanSendIn(Battler place, int partyIndex)
    {
        var roster = At(place.Place).Roster;
        if (roster == null || partyIndex < 0 || partyIndex >= roster.Count) return false;
        var p = roster.Members[partyIndex];
        return !p.IsFainted && SlotsOf(place.Side).All(b => b.Pokemon != p) && !OnTheWheel(place.Side).Contains(p);
    }

    // ---------------------------------------------------------------- the log

    private Said Say(string text)
    {
        var said = new Said(text);
        // What the line names comes with it (plan 12 · Q11)
        said.Shows.AddRange(named);
        named.Clear();
        log.Add(said);
        return said;
    }

    /// <summary>The abilities and items named for the next line said (<see cref="AbilityOf"/>, <see cref="ItemOf"/>).</summary>
    private readonly List<BattleEvent> named = new();

    /// <summary>
    /// The ability in force of the Pokémon in a place, named in the next line said: the original's message tag
    /// (<c>BattleMessage_AbilityTag</c>), which tells whoever reads the log of it by an <see cref="AbilityShown"/>
    /// attached to the line (plan 12 · Q11). Every line that names a Pokémon's ability asks for its name here.
    /// </summary>
    public string AbilityOf(Battler holder)
    {
        string name = holder.Ability?.Name ?? holder.Pokemon?.AbilityName ?? "";
        if (holder.Pokemon != null && name.Length > 0) named.Add(new AbilityShown(holder.Place, name));
        return name.Length == 0 ? name : LocalNames.Ability(name);
    }

    /// <summary>
    /// The held item of the Pokémon in a place, named in the next line said (<c>BattleMessage_ItemTag</c>), or the
    /// one given when it has already left its hands (a berry eaten, an item knocked off).
    /// </summary>
    public string ItemOf(Battler holder, ItemData? item = null)
    {
        item ??= holder.Pokemon?.HeldItem;
        if (item == null) return "";
        if (holder.Pokemon != null) named.Add(new ItemShown(holder.Place, item.Name));
        return item.DisplayName;
    }

    /// <summary>A line made with a name in it isn't said after all: what it named goes unsaid too.</summary>
    private void Unsaid() => named.Clear();

    private void Emit(BattleEvent happening) => log.Add(happening);

    /// <summary>Runs something and takes back what it wrote into the log, to say it later.</summary>
    private List<BattleEvent> Capture(Action action)
    {
        int before = log.Count;
        action();
        var written = log.GetRange(before, log.Count - before);
        log.RemoveRange(before, written.Count);
        return written;
    }

    internal static string JoinNames(IEnumerable<string> names)
    {
        var list = names.ToList();
        return list.Count <= 1 ? list.FirstOrDefault() ?? "" : Text.Of("battle.names", ("some", string.Join(Text.Of("battle.namesComma"), list.Take(list.Count - 1))), ("last", list[^1]));
    }

    /// <summary>"your team" for the player's side and "the foe's team" for the other, as the field's lines say it.</summary>
    private static string TeamOf(BattleSide side, bool capital = false) =>
        Narration.Sided(side, Text.Of(capital ? "battle.team.yoursCapital" : "battle.team.yours"), Text.Of(capital ? "battle.team.foesCapital" : "battle.team.foes"));

    // ---------------------------------------------------------------- the course of a battle

    private IEnumerable<BattleRequest> Course()
    {
        Intro();
        // An Intimidate as the battle opens sets off an Eject Pack or a Mirror Herb (plan 06 · R28b)
        foreach (var request in ItemsAfterTheEntry()) yield return request;
        while (Result == BattleResult.None)
        {
            // Whoever faces a foe at the start of a turn has fought it, for the EXP it leaves
            foreach (var foe in EnemySlots.Where(b => b.IsActive))
                foreach (var mine in PlayerSlots.Where(b => b.IsActive)) foe.FoughtAgainst.Add(mine.Pokemon!);

            // A Pokémon in the middle of a move, or that has to recharge, has nothing to choose
            var choices = new List<BattleChoice>();
            // A staged battle's passive side chooses nothing and is asked nothing (BattleCore.Staged.cs)
            var free = ThatChoose(InTurnOrderOfPlaces().Where(b => b.IsActive && !b.IsHeldToItsMove)).ToList();
            var asked = free.Where(b => ControllerOf(b) == null).Select(b => b.Place).ToList();
            megaChosen.Clear();
            zChosen.Clear();
            dynamaxChosen.Clear();
            teraChosen.Clear();
            // A bout of the Battle Arena begins between whoever face each other now (plan 14 · B9)
            KeepTheBout();
            if (asked.Count > 0)
            {
                yield return new ActionRequest(asked);
                choices.AddRange(answer);
                ChooseMegas(answer);
            }
            // The Battle Palace's own Pokémon choose for themselves, and the battle says so (plan 14 · B9)
            ChoosesForItself(free);
            foreach (var b in free.Where(b => ControllerOf(b) != null))
            {
                var chosen = AsTheVenueLets(b, ControllerOf(b)!.ChooseAction(this, b));
                // A chooser inside may only Mega Evolve where the rules let it (plan 06 · R20)
                if (chosen.Mega && !CanMegaEvolve(b)) chosen = chosen with { Mega = false };
                // And use a Z-Move or Ultra Burst only where they let it (plan 06 · R21)
                chosen = AsTheZRulesLet(b, chosen);
                // And Dynamax only where they let it (plan 06 · R22)
                chosen = AsTheDynamaxRulesLet(b, chosen);
                // And Terastallize only where they let it (plan 06 · R23)
                chosen = AsTheTeraRulesLet(b, chosen);
                // And tell a tale only where they let it (plan 46 · CP11)
                chosen = AsTheTaleRulesLet(b, chosen);
                // And wear a mask only where they let it (plan 46 · CP13)
                chosen = AsTheMaskRulesLet(b, chosen);
                ChooseMegas(new[] { chosen });
                choices.Add(chosen);
            }
            // The Great Marsh's Pokémon and Pal Park's have no moves to choose: they watch, or run
            if (Kind is BattleKind.Safari or BattleKind.PalPark) choices.RemoveAll(c => c.Who.Side == BattleSide.Enemy);
            foreach (var b in ThatChoose(InTurnOrderOfPlaces().Where(b => b.IsActive && b.IsHeldToItsMove)))
                choices.Add(BattleChoice.GoOn(b.Place));

            foreach (var request in PlayTurn(choices)) yield return request;
            // A staged battle that ends by itself once its turns are played (BattleCore.Staged.cs)
            EndIfTheTurnsAreOver();
            // A wary meeting that runs once its turns are played (BattleCore.Staged.cs)
            FleeIfItsTime();
        }
    }

    /// <summary>The trainer's opening lines and the send-outs, then the weather of the place and the abilities that act on entry.</summary>
    private void Intro()
    {
        var foes = EnemySlots.Where(b => b.Pokemon != null).ToList();
        var mine = PlayerSlots.Where(b => b.Pokemon != null).ToList();
        foreach (var foe in foes) Emit(Seen.Of(foe.Pokemon!));
        // A rotation battle's foes behind the front are out on the turntable from the start (plan 14 · B7)
        foreach (var behind in OnTheWheel(BattleSide.Enemy)) Emit(Seen.Of(behind));

        if (IsTrainerBattle)
        {
            Emit(new TrainersStand(Trainers[0].TrainerClass, Trainers.Count > 1 ? Trainers[1].TrainerClass : null));
            Say(IsRoyal ? RoyalBegins()
                // A battle of four between players: each side reads the other's two (plan 13 · V21)
                : Link && Partner != null && Trainers.Count > 1
                ? Narration.Sided(BattleSide.Player, Text.Of("battle.wouldLikeToBattle", ("trainer", Trainers[0].FullTitle), ("trainer2", Trainers[1].FullTitle)),
                    Text.Of("battle.wouldLikeToBattle", ("trainer", PlayerTitle), ("trainer2", Partner.FullTitle)))
                : Trainers.Count > 1
                ? Text.Of("battle.wouldLikeToBattle", ("trainer", Trainers[0].FullTitle), ("trainer2", Trainers[1].FullTitle))
                : Link ? Narration.Sided(BattleSide.Player, Text.Of("battle.wantsToBattle", ("trainer", Trainers[0].FullTitle)), Text.Of("battle.wantsToBattle", ("trainer", PlayerTitle)))
                : Text.Of("battle.wantsToBattle", ("trainer", Trainers[0].FullTitle)));

            // Each trainer announces their own Pokémon
            foreach (var group in foes.GroupBy(b => b.Trainer!))
            {
                var sentOut = Text.Of("battle.sentOut", ("trainer", group.Key.FullTitle), ("pokemon", JoinNames(group.Select(b => ShownAs(b, b.Pokemon!)))));
                // A link battle's other player reads their own send-out as "Go!" (plan 28 · I3)
                var said = Say(Link ? Narration.Sided(BattleSide.Enemy, Text.Of("battle.go", ("pokemon", JoinNames(group.Select(b => ShownAs(b, b.Pokemon!))))), sentOut) : sentOut);
                foreach (var b in group)
                {
                    OnEntered(b, opening: true);
                    Bringing(said.With(new Entered(b.Place, b.Pokemon!, FromBall: true)), b);
                }
            }
        }
        else
        {
            foreach (var b in foes)
            {
                OnEntered(b, opening: true);
                Emit(new Entered(b.Place, b.Pokemon!, FromBall: false));
                // What it has as it is met shows from the start (plan 09 · L2)
                foreach (var brought in Brought(b)) Emit(brought);
            }
            Say(IsHorde ? HordeAppears(foes) : foes.Count > 1
                ? Text.Of("battle.wildAppeared", ("pokemon", JoinNames(foes.Select(b => b.Pokemon!.DisplayName))))
                : Text.Of("battle.aWildAppeared", ("pokemon", foes[0].Pokemon!.DisplayName)));
        }

        // The Great Marsh and Pal Park are played with balls alone: none of the player's Pokémon comes out
        if (Kind is BattleKind.Safari or BattleKind.PalPark)
        {
            OpenUnderTheSky();
            return;
        }

        // A partner sends theirs out with their own line
        var own = mine.Where(b => b.Trainer == null).ToList();
        var goLine = Text.Of("battle.go", ("pokemon", JoinNames(own.Select(b => GoesOutAs(b, b.Pokemon!)))));
        var go = Say(Link ? Narration.Sided(BattleSide.Player, goLine, Text.Of("battle.sentOut", ("trainer", PlayerTitle), ("pokemon", JoinNames(own.Select(b => ShownAs(b, b.Pokemon!)))))) : goLine);
        foreach (var b in own)
        {
            OnEntered(b, opening: true);
            Bringing(go.With(new Entered(b.Place, b.Pokemon!, FromBall: true)), b);
        }
        foreach (var b in mine.Where(b => b.Trainer != null))
        {
            OnEntered(b, opening: true);
            Bringing(Say(Text.Of("battle.sentOut", ("trainer", b.Trainer!.FullTitle), ("pokemon", ShownAs(b, b.Pokemon!)))).With(new Entered(b.Place, b.Pokemon!, FromBall: true)), b);
        }

        AnnounceFormat();
        // A Rogue Mega takes its Mega form, then its aura (plan 23 · Z22)
        RogueMegaEvolves();
        // A trial's totem is wrapped in its aura (plan 23 · Z6)
        RaiseTheTotemsAura();
        // A raid's boss Dynamaxes for the whole battle (plan 33 · GL3)
        BeginTheRaid();
        OpenUnderTheSky();
        SwitchInChecks();
    }

    /// <summary>A turn: everyone acts in order, the end of the turn runs, fainted Pokémon are replaced.</summary>
    private IEnumerable<BattleRequest> PlayTurn(List<BattleChoice> choices)
    {
        // A rotation battle's turntables turn before anything else (plan 14 · B7)
        TurnTheTurntables(choices);
        foreach (var b in AllBattlers)
        {
            b.MovedThisTurn = false;
            b.Flinched = false;
            b.TookCriticalHit = false;
            b.Turn = new TurnFlags();
            b.Volatile.ItemWentOff = false;
        }
        Field.Side(BattleSide.Player).FollowMe = null;
        Field.Side(BattleSide.Enemy).FollowMe = null;
        // A Pokémon in the bear's mask draws the foes' moves meant for its allies (plan 46 · CP13)
        BearsDrawTheFoes();

        // Every place draws a number for the turn; a Quick Claw works on one in five of them
        for (int i = 0; i < speedRolls.Length; i++) speedRolls[i] = rng.Roll(RollKind.Speed, 65536);
        waiting = Order(choices.Select(ToAct).ToList());

        // Whoever chose Focus Punch tightens its focus first (BattleControllerPlayer_CheckPreMoveActions)
        foreach (var act in waiting.Where(a => a.Choice.Kind == ChoiceKind.Fight && a.Move?.Data.Effect == "HitLastWhiffIfHit" && a.User.IsActive && a.User.Pokemon!.Status != StatusCondition.Sleep && !Loafs(a.User)))
            Say(Text.Of("battle.isTighteningItsFocus", ("user", act.User.Name)));
        // Beak Blast heats its beak and Shell Trap is set before anyone moves (plan 06 · R25; Showdown's priorityChargeCallback)
        GetReady();

        bool megasDone = false;
        while (waiting.Count > 0)
        {
            var act = waiting[0];
            // The turn's Mega Evolutions come once its switches and items are done, before its first move (plan 06 ·
            // R20); the moves still to come are then put in order again by the Speeds they gave
            if (!megasDone && act.Choice.Kind is not (ChoiceKind.Item or ChoiceKind.Switch or ChoiceKind.Run or ChoiceKind.Shift or ChoiceKind.Calm))
            {
                megasDone = true;
                // The Dynamaxes come after them (plan 06 · R22; Showdown's runDynamax, order 105)
                // And the Terastallizations after those (plan 06 · R23; Showdown's terastallize, order 106)
                // And the tales after those (plan 46 · CP11)
                // And the masks after the tales (plan 46 · CP13)
                if (MegaEvolutions(waiting) | Dynamaxes(waiting) | Terastallizations(waiting) | TellTales(waiting) | WearMasks(waiting))
                {
                    if (Result != BattleResult.None) yield break;
                    waiting = Order(waiting);
                    continue;
                }
            }
            waiting.RemoveAt(0);
            if (Result != BattleResult.None) yield break;
            speedOrder = BySpeed();
            // A Pokémon that fainted (or was switched out by its own trainer) loses its action
            if (act.User.Pokemon != act.Actor || !act.User.IsActive) continue;
            // What a stage noted before this action and nothing took up goes no further (plan 06 · R28b)
            ejectPacks.Clear();
            mirrored.Clear();

            switch (act.Choice.Kind)
            {
                case ChoiceKind.Run:
                    if (!act.User.IsPlayerSide) Flee(act.User);
                    else if (!ranThisTurn) TryRun(act.User);
                    break;
                case ChoiceKind.Bait:
                    ThrowBait(act.User);
                    break;
                case ChoiceKind.Mud:
                    ThrowMud(act.User);
                    break;
                case ChoiceKind.Pokeblock:
                    ThrowPokeblock(act.User, act.Choice.Block!);
                    break;
                case ChoiceKind.GoNear:
                    GoNear(act.User);
                    break;
                case ChoiceKind.Fight:
                    // In an SOS battle a wild Pokémon may spend its turn calling for help (plan 14 · B5)
                    if (CallsForHelp(act)) break;
                    foreach (var request in ExecuteMove(act)) yield return request;
                    break;
                case ChoiceKind.Switch:
                    ExecuteSwitch(act.User, act.Choice.SwitchTo);
                    break;
                case ChoiceKind.Item:
                    ExecuteItemUse(act.User, act);
                    break;
                case ChoiceKind.Shift:
                    // A triple battle's shift to the centre is the Pokémon's turn (plan 14 · B6)
                    ShiftToTheCentre(act.User);
                    break;
                case ChoiceKind.Calm:
                    // A loose Pokémon calmed is the Pokémon's turn (plan 44 · SD1)
                    CalmDown(act.User);
                    break;
            }
            act.User.Turn.Acted = true;
            if (Result == BattleResult.None) ResolveFaints();
            if (Result == BattleResult.None) ItemsAfterTheAction();
            // What acts on entry is looked for again after every action (an ability gained by a Transform, a
            // shape the weather changed), as the original runs its switch-in check after every move
            if (Result == BattleResult.None) SwitchInChecks();
            // An Eject Pack and a Mirror Herb take up what a coming in did (plan 06 · R28b)
            foreach (var request in ItemsAfterTheEntry()) yield return request;
            // A trainer whose last Pokémon the action left in the red speaks once it has been told (plan 11 · C12)
            WatchTheRed();

            // Trick Room turns the rest of the turn round
            if (orderChanged)
            {
                orderChanged = false;
                waiting = Order(waiting);
            }
        }
        ranThisTurn = false;
        if (Result != BattleResult.None) yield break;

        // The Great Marsh's Pokémon has its say once the player has thrown: it runs, or watches
        if (Kind == BattleKind.Safari)
        {
            SafariPokemonActs();
            if (Result != BattleResult.None) yield break;
            Turn++;
            yield break;
        }
        if (Kind == BattleKind.PalPark)
        {
            Turn++;
            yield break;
        }

        // A staged battle's passive side only watches, and says so (BattleCore.Staged.cs)
        SayItOnlyWatches();
        // A raid's boss of four or five stars acts again before the turn's end (plan 33 · GL3)
        foreach (var request in TheBossActsAgain()) yield return request;
        if (Result != BattleResult.None) yield break;
        EndOfTurn();
        if (Result != BattleResult.None) yield break;
        WatchTheRed();
        // The Palace's Pokémon at half their HP say so, and the Arena's bouts that have run their turns are judged (plan 14 · B9)
        AtTheVenuesTurnEnd();
        if (Result != BattleResult.None) yield break;

        foreach (var request in ReplaceFainted()) yield return request;
        if (Result != BattleResult.None) yield break;
        // A triple battle's last two out of each other's reach go to the centre (plan 14 · B6)
        MoveToTheCentre();
        // A rotation battle's fallen front with nobody to send in turns away (plan 14 · B7)
        TurnPastTheFallen();
        // A Tera Raid's clock runs out (plan 34 · PD7)
        if (TheTeraClockRanOut()) yield break;
        Turn++;
        SetUpNextTurn();
        // The original's switch-in check opens every turn: Slow Start's five turns end here, and a shape follows the weather
        SwitchInChecks();
    }

    private bool ranThisTurn;

    /// <summary>The actions of the turn still to come, in order.</summary>
    private List<Act> waiting = new();

    /// <summary>The last move anyone got to use (the original's <c>movePrev</c>): what Copycat copies. Null after a move that never got going.</summary>
    private MoveData? lastMoveShown;

    /// <summary>Items knocked off their holders, lost for the battle and given back at its end (the original's <c>knockedOffItemsMask</c>).</summary>
    private readonly Dictionary<Pokemon, ItemData> knockedOff = new();

    /// <summary>Something changed who is faster in the middle of a turn: what is still to come is put in order again.</summary>
    private bool orderChanged;

    // ---------------------------------------------------------------- who goes first

    /// <summary>One choice with the places and moves it names found.</summary>
    private sealed class Act
    {
        public required BattleChoice Choice;
        public required Battler User;
        public Pokemon? Actor;
        public Move? Move;
        public Battler? Target;
        public ItemData? Item;
        /// <summary>Its item makes it move first among moves of its priority this turn (a Quick Claw, a Custap Berry), or last (a Lagging Tail).</summary>
        public bool MovesFirst, Lags;
    }

    private Act ToAct(BattleChoice choice)
    {
        var user = At(choice.Who);
        var act = new Act { Choice = choice, User = user, Actor = user.Pokemon };
        switch (choice.Kind)
        {
            case ChoiceKind.Fight:
                act.Move = MoveFor(user, choice.Move);
                if (choice.Target is { } target) act.Target = At(target);
                break;
            case ChoiceKind.Item:
                act.Item = ItemDatabase.Get(choice.Item ?? "") ?? throw new ArgumentException($"There is no item called {choice.Item}");
                break;
        }
        return act;
    }

    /// <summary>The places in the order the original numbers them: the player's first, the foe's first, then the second of each.</summary>
    private IEnumerable<Battler> InTurnOrderOfPlaces() => AllBattlers.OrderBy(Number);

    private static int Number(Battler b) => b.Place.Number;

    /// <summary>
    /// The order of a turn, as the original works it out: the player's running first (in a link battle, or against a
    /// trainer, either side's); then items and switches, in the order of the places; then the moves, by priority, a
    /// Quick Claw or Custap Berry, a Lagging Tail, Stall and Speed, with a coin for Pokémon of equal Speed. A wild
    /// Pokémon that runs does so among the moves: the original's roamer chooses its flight in the place of a move
    /// (<c>COMMAND_SELECTION_MOVE_SELECT</c>'s fifth, its selected command still <c>PLAYER_INPUT_FIGHT</c>), so a ball
    /// is thrown at it first and whoever is faster acts first (found 2026-12-22: it was gone before either).
    /// </summary>
    private List<Act> Order(List<Act> acts)
    {
        foreach (var act in acts) ItemsInTheOrder(act);

        var byPlace = acts.OrderBy(a => Number(a.User)).ToList();
        var runner = byPlace.FirstOrDefault(a => a.Choice.Kind == ChoiceKind.Run && (a.User.IsPlayerSide || IsTrainerBattle));
        if (runner != null) return byPlace.Where(a => a == runner).Concat(byPlace.Where(a => a != runner)).ToList();

        // A triple battle's shifts go with the switches, before any move (plan 14 · B6)
        var order = byPlace.Where(a => a.Choice.Kind is ChoiceKind.Item or ChoiceKind.Switch or ChoiceKind.Shift or ChoiceKind.Calm)
            .Concat(byPlace.Where(a => a.Choice.Kind is not (ChoiceKind.Item or ChoiceKind.Switch or ChoiceKind.Shift or ChoiceKind.Calm))).ToList();
        for (int i = 0; i < order.Count - 1; i++)
        {
            for (int j = i + 1; j < order.Count; j++)
            {
                if (KindInTheOrder(order[i]) != KindInTheOrder(order[j])) continue;
                if (GoesAfter(order[i], order[j])) (order[i], order[j]) = (order[j], order[i]);
            }
        }
        return order;
    }

    /// <summary>What an action is compared with in the turn's order: a wild Pokémon's flight with the moves.</summary>
    private static ChoiceKind KindInTheOrder(Act act) => act.Choice.Kind == ChoiceKind.Run ? ChoiceKind.Fight : act.Choice.Kind;

    private readonly int[] speedRolls;

    /// <summary>Everyone from the fastest to the slowest, as last worked out (before each action and at the turn's end).</summary>
    private List<Battler> speedOrder = new();

    /// <summary><c>BattleSystem_CompareBattlerSpeed</c>: whether the first of two actions of a kind should come second.</summary>
    private bool GoesAfter(Act first, Act second)
    {
        var a = first.User.Pokemon!;
        var b = second.User.Pokemon!;
        if (a.CurrentHP <= 0 && b.CurrentHP > 0) return true;
        if (a.CurrentHP > 0 && b.CurrentHP <= 0) return false;

        // (A Max Move goes by its own priority, Max Guard's +4 and the rest's 0: plan 06 · R22)
        int priorityA = ActPriority(first), priorityB = ActPriority(second);
        if (priorityA != priorityB) return priorityA < priorityB;

        // A Quick Claw or a Custap Berry that went off (two: by Speed alone, Trick Room or not), then a Lagging
        // Tail or Full Incense (two: the faster goes after), then Stall and Speed
        if (first.MovesFirst && second.MovesFirst) return ByPlainSpeed(first.User, second.User, fasterGoesAfter: false);
        if (first.MovesFirst != second.MovesFirst) return second.MovesFirst;
        if (first.Lags && second.Lags) return ByPlainSpeed(first.User, second.User, fasterGoesAfter: true);
        if (first.Lags != second.Lags) return first.Lags;
        return IsSlower(first.User, second.User);
    }

    /// <summary>By Speed alone, Trick Room or not (how the original settles two Quick Claws or two Lagging Tails), a coin between equals.</summary>
    private bool ByPlainSpeed(Battler first, Battler second, bool fasterGoesAfter)
    {
        int speedA = EffectiveSpeed(first), speedB = EffectiveSpeed(second);
        if (speedA != speedB) return fasterGoesAfter ? speedA > speedB : speedA < speedB;
        return rng.Roll(RollKind.SpeedTie, 2) == 1;
    }

    /// <summary>
    /// By Speed alone, once a Quick Claw has had its say: whoever has Stall goes after (both: the faster goes
    /// after, Trick Room or not); then the slower goes after, or the faster while Trick Room is up; a coin between equals.
    /// </summary>
    private bool IsSlower(Battler first, Battler second)
    {
        int speedA = EffectiveSpeed(first), speedB = EffectiveSpeed(second);
        bool stallA = Has(first, "Stall"), stallB = Has(second, "Stall");
        if (stallA && stallB) return speedA != speedB ? speedA > speedB : rng.Roll(RollKind.SpeedTie, 2) == 1;
        if (stallA != stallB) return stallA;
        if (speedA != speedB) return Field.TrickRoom ? speedA > speedB : speedA < speedB;
        return rng.Roll(RollKind.SpeedTie, 2) == 1;
    }

    /// <summary>
    /// Everyone on the field from the fastest to the slowest (<c>BattleSystem_SortMonSpeedOrder</c>): the order
    /// the end of a turn, the weather and what acts on entry go in. A Pokémon that can't fight is behind those
    /// that can.
    /// </summary>
    private List<Battler> BySpeed()
    {
        var order = InTurnOrderOfPlaces().Where(b => b.Pokemon != null).ToList();
        for (int i = 0; i < order.Count - 1; i++)
        {
            for (int j = i + 1; j < order.Count; j++)
            {
                bool downA = !order[i].IsActive, downB = !order[j].IsActive;
                bool swap = downA != downB ? downA : !downA && IsSlower(order[i], order[j]);
                if (swap) (order[i], order[j]) = (order[j], order[i]);
            }
        }
        return order;
    }

    /// <summary>
    /// Speed as the turn order sees it (<c>BattleSystem_CompareBattlerSpeed</c>, in its order): the stat by its
    /// stage (doubled for Simple under Platinum's rules), what its ability makes of the weather, its items (a Macho
    /// Brace, an Iron Ball or a Power item halves it, read from the item itself so that neither an Embargo nor
    /// Klutz undoes it; a Choice Scarf adds half; a Quick Powder doubles a Ditto's), Quick Feet with a condition or
    /// else paralysis, Slow Start's first five turns, Unburden once its item is gone, then a tailwind.
    /// </summary>
    public int EffectiveSpeed(Battler b)
    {
        var p = b.Pokemon!;
        string? ability = b.Ability?.Name;
        int stage = p.StatStages.GetValueOrDefault(StatType.Speed);
        if (ability == "Simple" && !Rules.SimpleDoublesChanges) stage = Math.Clamp(stage * 2, -6, 6);
        int speed = Formulas.Staged(p.Speed, stage);
        if (b.Ability?.Effect is { } own) speed = Formulas.Scale(speed, own.SpeedMultiplier(b));
        if (p.HeldItem?.HoldEffect is { } raw && HeldItemEffects.HalvesSpeed(raw)) speed /= 2;
        string? hold = BattleEffects.HoldEffectOf(b);
        if (hold == "ChoiceSpeed" && !b.Volatile.Dynamaxed) speed = speed * 15 / 10;
        if (hold == "DittoSpeedUp" && p.Species.Name == "Ditto") speed *= 2;
        if (ability == "Quick Feet" && p.Status != StatusCondition.None) speed = speed * 15 / 10;
        else if (p.Status == StatusCondition.Paralyze) speed /= Rules.ParalysisSpeedDivisor;
        if (ability == "Slow Start" && Field.TurnsSince(b.Volatile.SlowStartTurn, Timed.SlowStart) < 5) speed /= 2;
        if (ability == "Unburden" && b.Volatile.CanUnburden && p.HeldItem == null) speed *= 2;
        if (Field.Side(b.Side).Tailwind) speed *= 2;
        // A swamp round its side quarters it (plan 06 · R25's leftovers; Showdown's grasspledge onModifySpe)
        if (Field.Side(b.Side).Swamp) speed = Formulas.Modify(speed, 1024);
        return Math.Max(1, speed);
    }

    // ---------------------------------------------------------------- balls and running (the rest of the bag is in BattleCore.Items.cs)

    private void ThrowBall(ItemData ball)
    {
        var target = EnemySlots.FirstOrDefault(b => b.IsActive);
        if (target == null) return;
        var foe = target.Pokemon!;
        Say(Text.Of("battle.usedOne", ("player", playerName), ("item", Kind == BattleKind.PalPark ? "Park Ball" : ball.DisplayName)));

        // A Pokémon that isn't there to be hit can't be caught either
        if (target.IsElsewhere)
        {
            Say(Text.Of("battle.thePokemonCouldntBe"));
            return;
        }

        // The catching lesson's ball and Pal Park's can't fail (BATTLE_TYPE_ALWAYS_CATCH); under the modern rules a throw
        // may be a critical capture, one shake check where a plain one is four (plan 40 · GE5)
        var thrown = Kind is BattleKind.CatchingLesson or BattleKind.PalPark ? new CatchCalculator.CatchResult { IsCaught = true, Shakes = 4 }
            : CatchCalculator.Throw(foe, ball, rng, Field.TurnsSince(0, Timed.BallTurn), Conditions, SafariCatchStage, Rules, PlayerSlots.FirstOrDefault(b => b.IsActive)?.Pokemon,
                EmeraldSafari ? EmeraldSafariRate : null, heldDay: TaleHoldsTheDay);
        int shakes = thrown.Shakes;
        if (ball.Name == "Safari Ball" || ball.Name == Conditions.OnlyBall) SpecialBalls = Math.Max(0, SpecialBalls - 1);
        Emit(new BallThrown(ball.Name, target.Slot, shakes, thrown.Critical));
        if (shakes < 4)
        {
            Say(shakes switch
            {
                0 => Text.Of("battle.ohNoThePokemon"),
                1 => Text.Of("battle.awwItAppearedTo"),
                2 => Text.Of("battle.aarghAlmostHadIt"),
                _ => Text.Of("battle.gahItWasSo")
            });
            if (Kind == BattleKind.Safari) SafariGameOver();
            if (Conditions.OnlyBall != null)
            {
                ContestBallsGone();
                if (Result != BattleResult.None) return;
            }
            // Ball Fetch picks the first ball that failed up (plan 06 · R27b)
            FetchTheBall(ball);
            return;
        }

        // A trainer's locked Pokémon is reclaimed (plan 44 · SD1): the battle goes on
        if (IsTrainerBattle)
        {
            Reclaim(target, ball);
            return;
        }

        // The lesson's catch is the assistant's own: it stays theirs
        if (Kind == BattleKind.CatchingLesson)
        {
            Emit(new Caught(foe, ball.Name, ToBox: false));
            Say(Text.Of("battle.gotchaWasCaught", ("foe", foe.DisplayName)));
            End(BattleResult.EnemyCaught);
            return;
        }

        foe.ResetStatStages();
        foe.Ball = ball.Name;
        // A Heal Ball makes it whole and a Friend Ball its friend (plan 06 · R28a)
        CatchCalculator.AfterTheCatch(foe, ball);
        // The Bug-Catching Contest keeps its catch for itself: it joins neither the team nor the PC here (plan 15 · E5)
        if (Conditions.OnlyBall != null)
        {
            Emit(new Caught(foe, ball.Name, ToBox: false));
            Say(Text.Of("battle.gotchaWasCaught", ("foe", foe.DisplayName)));
            ExpForTheCatch(target);
            End(BattleResult.EnemyCaught);
            return;
        }
        bool toBox = PlayerParty.IsFull;
        Emit(new Caught(foe, ball.Name, toBox));
        Say(Text.Of("battle.gotchaWasCaught", ("foe", foe.DisplayName)));
        // Its EXP before it joins the team, so it gains none of its own (plan 40 · GE5)
        ExpForTheCatch(target);
        if (!toBox) PlayerParty.Add(foe);
        if (toBox) Say(Text.Of("battle.wasTransferredToBox", ("foe", foe.DisplayName)));
        End(BattleResult.EnemyCaught);
    }

    /// <summary>
    /// A wild Pokémon caught gives the team the EXP its faint would have (plan 40 · GE5, <see cref="Ruleset.ExpForACatch"/>;
    /// X and Y on): the same award as a faint's (<see cref="AwardExp"/>, so the crossed region's half, the Exp. Charm, Easy's
    /// share and the run's cap all hold), its lines, levels and moves after the catch's own line and before the battle
    /// ends. Nothing in the Great Marsh or Pal Park, where no Pokémon of the player's fights, nor under Platinum's rules.
    /// </summary>
    private void ExpForTheCatch(Battler caught)
    {
        if (Rules.ExpForACatch && Kind is not (BattleKind.Safari or BattleKind.PalPark)) AwardExp(caught);
    }

    /// <summary>Running from a wild battle works by the two Pokémon's Speed; each try that fails makes the next likelier.</summary>
    private void TryRun(Battler runner)
    {
        ranThisTurn = true;
        // COMMAND_SELECTION_RUN_SELECT in the Battle Frontier: the match is given up, and lost (a wild Pokémon of the Battle
        // Pike's or the Battle Pyramid's is run from as anywhere, plan 14 · B10)
        if (Frontier && IsTrainerBattle)
        {
            Say(Text.Of("battle.forfeitedTheMatch", ("player", playerName)));
            End(BattleResult.PlayerDefeat);
            return;
        }
        if (IsTrainerBattle)
        {
            Say(Text.Of("battle.noThereNoRunning"));
            return;
        }
        if (CannotFlee)
        {
            Say(Text.Of(IsRogue ? "battle.rogueNoRunning" : "battle.thereNoGettingAway"));
            return;
        }
        // The Great Marsh and Pal Park can always be left
        if (Kind is BattleKind.Safari or BattleKind.PalPark)
        {
            Say(Text.Of("battle.gotAwaySafely")).With(new GotAway());
            End(BattleResult.PlayerRan);
            return;
        }

        // Run Away and a Smoke Ball always get away, and don't count as a try
        bool away = BattleEffects.Of(runner).Any(e => e.AlwaysEscapes);
        if (!away)
        {
            var foe = RunAgainst();
            int speed = runner.Pokemon!.Speed, foeSpeed = foe.Pokemon?.Speed ?? 1;
            // The roll is only made for a Pokémon slower than the foe, as in the original
            away = speed >= foeSpeed || Formulas.Escapes(speed, foeSpeed, runAttempts, rng.Roll(RollKind.Escape, 256));
            runAttempts++;
        }
        if (!away)
        {
            Say(Text.Of("battle.cantEscape"));
            return;
        }
        Say(Text.Of("battle.gotAwaySafely")).With(new GotAway());
        End(BattleResult.PlayerRan);
    }

    // ---------------------------------------------------------------- fainting, EXP and the end of the battle

    /// <summary>
    /// Every Pokémon down to 0 HP faints (with EXP for the player's), then the battle ends if a side has nobody
    /// left. One brought down by a foe's move (<paramref name="by"/>) may take that foe with it (Destiny Bond,
    /// which is told first and faints the foe first) or leave the move without PP (Grudge), as the original's
    /// <c>subscript_faint_check_destiny_bond</c> has it. <paramref name="last"/> goes down after everyone else
    /// (the user of Explosion, after its targets).
    /// </summary>
    private void ResolveFaints(MoveUse? by = null, Battler? last = null)
    {
        while (Result == BattleResult.None)
        {
            var down = NextFallen(last);
            if (down == null) break;

            if (by != null && AreFoes(by.User, down) && by.User.IsActive && by.Hits.Any(h => h.Target == down && h.Touched))
            {
                var foe = by.User;
                // A Dynamaxed Pokémon isn't taken down (plan 06 · R22; Showdown's destinybond onFaint)
                // (nor a staged battle's untouchable foe: BattleCore.Staged.cs)
                if (down.Volatile.DestinyBond && !foe.Volatile.Dynamaxed && !IsUntouched(down, foe))
                {
                    foe.Pokemon!.CurrentHP = 0;
                    Say(Text.Of("battle.tookDownWithIt", ("pokemon", down.Name), ("foe", foe.Name))).With(new HpChanged(foe.Place, 0, Healed: false));
                    Faint(foe);
                }
                else if (down.Volatile.Grudge && by.Data != StruggleData && foe.Pokemon!.Moves.FirstOrDefault(m => m.Name == by.Move.Name) is { } used)
                {
                    // (no PP is spent on the clock: the move is longer away, plan 49 · LB2)
                    if (IsLive) SetBack(foe, used, LiveNumbers.Grudge);
                    else
                    {
                        used.CurrentPP = 0;
                        Say(Text.Of("battle.lostAllItsPp", ("foe", foe.Name), ("move", used.DisplayName)));
                    }
                }
            }
            Faint(down);
        }
        if (Result == BattleResult.None) CheckBattleEnd();
    }

    private void Faint(Battler down)
    {
        // Its higher attacking stat as it stood, for the Miorița's tale (plan 46 · CP11)
        var strength = StrongerAttackOf(down.Pokemon!);
        down.Pokemon!.Status = StatusCondition.Faint;
        down.Pokemon.CurrentHP = 0;
        var letGo = LetGoOf(down);
        ComeBack(down);
        if (down.HasSubstitute) Emit(new SubstituteChanged(down.Place, Up: false));
        Undynamax(down, said: false);
        Revert(down);
        // A Battle Royal counts who brought it down (plan 14 · B13)
        CreditTheKnockOut(down);
        down.ClearVolatile();
        NoteFaint(down);
        CountLockKnockOut(down);
        faintedOnTurn[down.Side] = Turn;
        CountTheFallen(down);
        CountTheRaidFall(down);
        var fell = Say(Text.Of("battle.fainted", ("pokemon", down.Name))).With(new Fainted(down.Place));
        // Whoever loved it no longer does, from the line that tells of its fall (plan 09 · L2)
        foreach (var told in letGo) fell.With(told);
        FellFirst(down, fell);
        if (!down.IsPlayerSide) AwardExp(down);
        CheckStrongWeather(down);
        // Soul-Heart answers every faint (plan 06 · R27), Receiver and Power of Alchemy an ally's (R27b)
        SoulHeart(down);
        Receives(down);
        // The Miorița's lament: an ally takes up its strength (plan 46 · CP11)
        TaleTakesTheStrength(down, strength);
    }

    /// <summary>The next Pokémon at 0 HP that hasn't been told so yet: the fastest first, as the original faints them.</summary>
    private Battler? NextFallen(Battler? last = null)
    {
        static bool Down(Battler b) => b.Pokemon != null && b.Pokemon.CurrentHP <= 0 && b.Pokemon.Status != StatusCondition.Faint;
        return speedOrder.Concat(InTurnOrderOfPlaces()).FirstOrDefault(b => b != last && Down(b)) ?? (last != null && Down(last) ? last : null);
    }

    /// <summary>
    /// What a faint leaves behind outside the battle: the player's Pokémon likes its trainer a little less (a lot
    /// less against a foe thirty levels above it) and loses what it had taken toward an evolution without fainting,
    /// and a foe going down counts for the Pokémon that were facing it, for the evolutions that count knock-outs.
    /// </summary>
    private void NoteFaint(Battler down)
    {
        if (down.IsPlayerSide)
        {
            int strongest = EnemySlots.Where(b => b.Pokemon != null).Select(b => b.Pokemon!.Level).DefaultIfEmpty(0).Max();
            FriendshipRules.Apply(down.Pokemon!, strongest - down.Pokemon!.Level >= 30 ? FriendshipEvent.FaintToStronger : FriendshipEvent.Faint);
            Evolution.CountFaint(down.Pokemon!);
            return;
        }
        foreach (var mine in PlayerSlots.Where(b => b.IsActive)) Evolution.CountDefeat(mine.Pokemon!, down.Pokemon!.Species);
    }

    private bool SideDefeated(IReadOnlyList<Battler> side) =>
        !side.Any(b => b.IsActive) && !side.Any(b => b.Roster != null && b.Roster.Members.Any(p => !p.IsFainted));

    private void CheckBattleEnd()
    {
        // A Battle Royal ends when any one of the four is out, and is placed (plan 14 · B13)
        if (IsRoyal)
        {
            EndTheRoyal();
            return;
        }
        // A raid ends at the raiders' fourth fall, or as the boss falls, and never because the raiders are all down at once (plan 33 · GL3)
        if (EndTheRaid()) return;
        // Beside a partner the player is beaten once their own party is down, whatever the partner has left
        // (BattleControllerPlayer_CheckBattleOver, for a battle with an AI partner). A battle of four between players
        // has no AI partner: its first side, like its second, is beaten once both its teams are down (plan 13 · V21)
        bool beaten = !IsRaid && (Partner != null && !Link ? !PlayerParty.Members.Any(p => !p.IsFainted) : SideDefeated(PlayerSlots));
        if (beaten)
        {
            // subscript_battle_lost: a share of the money, by the team's highest level and the badges
            // (BtlCmd_PayPrizeMoney), dropped before a wild Pokémon or handed to a trainer
            Say(Text.Of("battle.hasNoPokemonLeft", ("player", playerName)));
            // subscript_battle_lost in the Battle Frontier: no money changes hands and nobody blacks out
            if (Frontier || NoRewards)
            {
                End(BattleResult.PlayerDefeat);
                return;
            }
            int highest = PlayerParty.Members.Select(p => p.Level).DefaultIfEmpty(0).Max();
            MoneyLost = Formulas.MoneyPenalty(highest, Conditions.Badges, Conditions.Money);
            if (MoneyLost > 0)
                Say(IsTrainerBattle ? Text.Of("battle.handedOverToThe", ("player", playerName), ("money", MoneyLost)) : Text.Of("battle.droppedInThePanic", ("player", playerName), ("money", MoneyLost)));
            Say(Text.Of("battle.silence"));
            Say(Text.Of("battle.whitedOut", ("player", playerName)));
            End(BattleResult.PlayerDefeat);
            return;
        }

        // A trial's totem battle is won once the totem falls, whoever answered its calls still standing (plan 23 · Z6)
        if (!SideDefeated(EnemySlots) && !TotemFell) return;
        Emit(new Won());
        if (IsTrainerBattle)
        {
            Say(Trainers.Count > 1
                ? Text.Of("battle.defeatedBoth", ("player", playerName), ("trainer", Trainers[0].FullTitle), ("trainer2", Trainers[1].FullTitle))
                : Text.Of("battle.defeated", ("player", playerName), ("trainer", Trainers[0].FullTitle)));
            // subscript_battle_won skips the prize, what Pay Day scattered and Pickup's find in the Battle Frontier
            if (Frontier || NoRewards)
            {
                End(BattleResult.PlayerVictory);
                return;
            }
            Say(Text.Of("battle.receivedForWinning", ("player", playerName), ("money", PrizeMoney)));
        }
        else
        {
            Say(IsHorde ? Text.Of("battle.defeatedTheHorde", ("player", playerName))
                : RogueFell ? Text.Of("battle.defeatedTheRogue", ("player", playerName), ("pokemon", rogue!.DisplayName))
                : TotemFell ? Text.Of(Totem!.Titan ? "battle.defeatedTheTitan" : "battle.defeatedTheTotem",("player", playerName), ("pokemon", totem!.DisplayName))
                : Text.Of("battle.defeatedTheWild", ("player", playerName), ("pokemon", JoinNames(EnemySlots.Where(b => b.Pokemon != null).Select(b => b.Pokemon!.DisplayName)))));
        }
        // What Pay Day scattered, up to the original's most
        if (PayDayMoney > 0) Say(Text.Of("battle.pickedUp", ("player", playerName), ("money", Math.Min(PayDayMoney, 65535))));
        End(BattleResult.PlayerVictory);
    }

    private void End(BattleResult result)
    {
        GiveBackWhatWasTheBattles();
        if (result == BattleResult.PlayerVictory && !Frontier && !NoRewards) PickUp();
        // Burmy takes the cloak of the ground it fought on (BattleSystem_SetBurmyForm; not in the Great Marsh or Pal Park)
        if (Kind is not (BattleKind.Safari or BattleKind.PalPark or BattleKind.CatchingLesson) && !Frontier)
            FormRules.CloakBurmy(sentOut, Conditions.Terrain);
        Result = result;
        Emit(new Ended(result));
    }

    /// <summary>
    /// The battle left where it stands, by whoever fights it on the player's own Pokémon and stops before its end (a
    /// Let's Go broken off at its last turn): what it changed for itself is given back, as at an end, and there is no
    /// result, no word and nothing found. Nothing is asked of the battle afterwards.
    /// </summary>
    internal void LeaveOff()
    {
        if (Result == BattleResult.None) GiveBackWhatWasTheBattles();
    }

    private void GiveBackWhatWasTheBattles()
    {
        // Whatever a move changed for the battle is put back (the original's party data was never touched), and
        // a knocked-off item is in its holder's hands again
        // A Dynamax ends with the battle (plan 06 · R22)
        foreach (var b in AllBattlers.Where(b => b.Pokemon != null)) Undynamax(b, said: false);
        foreach (var b in AllBattlers.Concat(WheelBattlers).Where(b => b.Pokemon != null)) Revert(b);
        // And the shapes that last the battle out are given back (plan 06 · R19b: Disguise, Ice Face, Zero to Hero)
        GiveBackLastingShapes();
        // And a tale ends, its forms given back (plan 46 · CP11)
        EndTalesWithTheBattle();
        // And so are the Mega and primal forms (plan 06 · R20)
        GiveBackMegas();
        // And a Terastallization ends (plan 06 · R23)
        EndTerastallizations();
        // And every mask comes off, its wearer's ability given back (plan 46 · CP13)
        TakeOffMasks();
        foreach (var (pokemon, item) in knockedOff) pokemon.HeldItem ??= item;
        knockedOff.Clear();
    }

    /// <summary>What Pickup finds, from the commonest up: the table slides up a row every ten levels (the original's <c>sCommonPickupItems</c>).</summary>
    internal static readonly string[] PickupCommon =
    {
        "Potion", "Antidote", "Super Potion", "Great Ball", "Repel", "Escape Rope", "Full Heal", "Hyper Potion", "Ultra Ball",
        "Revive", "Rare Candy", "Dusk Stone", "Shiny Stone", "Dawn Stone", "Full Restore", "Max Revive", "PP Up", "Max Elixir"
    };

    /// <summary>
    /// The two rare finds of each row (<c>sRarePickupItems</c>). Three are TMs, which no bag gives to hold: whatever
    /// asks what a hand can hold (<c>PokemonCheck.MayBeHeld</c>) lets a TM through for them.
    /// </summary>
    internal static readonly string[] PickupRare =
    {
        "Hyper Potion", "Nugget", "King's Rock", "Full Restore", "Ether", "White Herb", "TM44", "Elixir", "TM01", "Leftovers", "TM26"
    };

    /// <summary>The draw of 100 each common find's share ends at (<c>sCommonPickupRate</c>): 30%, then 10% each down to 4%, 4%, and 1% for each rare find.</summary>
    private static readonly int[] PickupRates = { 30, 40, 50, 60, 70, 80, 90, 94, 98 };

    /// <summary>Honey Gather's chance in a hundred, by ten levels (<c>sHoneyGatherRate</c>).</summary>
    private static readonly int[] HoneyGatherRates = { 5, 10, 15, 20, 25, 30, 35, 40, 45, 50 };

    /// <summary>
    /// <c>BtlCmd_GenerateEndOfBattleItem</c>, at the end of a battle won: each of the player's Pokémon with Pickup
    /// and no item has one chance in ten of finding one, drawn by its level, and each with Honey Gather and no item
    /// its level's chance of finding Honey. Nothing is said of it.
    /// </summary>
    private void PickUp()
    {
        foreach (var p in PlayerParty.Members)
        {
            if (p.HeldItem != null) continue;
            if (p.AbilityName == "Pickup" && rng.Roll(RollKind.Pickup, 10) == 0)
            {
                int draw = rng.Roll(RollKind.Pickup, 100);
                int row = Math.Min((p.Level - 1) / 10, PickupRates.Length);
                for (int j = 0; j < PickupRates.Length; j++)
                {
                    if (PickupRates[j] > draw)
                    {
                        p.HeldItem = ItemDatabase.Get(PickupCommon[row + j]);
                        break;
                    }
                    if (draw >= 98)
                    {
                        p.HeldItem = ItemDatabase.Get(PickupRare[row + (99 - draw)]);
                        break;
                    }
                }
            }
            else if (p.AbilityName == "Honey Gather" && rng.Roll(RollKind.Pickup, 100) < HoneyGatherRates[Math.Min((Math.Max(1, p.Level) - 1) / 10, 9)])
            {
                p.HeldItem = ItemDatabase.Get("Honey");
            }
        }
    }

    /// <summary>
    /// The EXP a fainted foe leaves (<c>Task_GiveExperience</c>; <see cref="Formulas.ExpShares"/>): shared among the
    /// player's Pokémon that fought it and are still standing, with the Exp. Share's half for its holders, and the
    /// Lucky Egg's, a trainer battle's and another trainer's Pokémon's bonus on each one's part. Whoever gains EXP
    /// gains the foe's effort too (<see cref="EffortRules.Gain"/>); a Pokémon at the rules' level cap gains neither
    /// (100 in Platinum; 300 by the modern rules since plan 46 · CP15, where effort still comes). By the modern rules the
    /// whole party gains by the scaled formula (<see cref="Formulas.ScaledExp"/>).
    /// </summary>
    private void AwardExp(Battler defeated)
    {
        // BATTLE_TYPE_NO_EXPERIENCE: nothing is gained in the Battle Frontier
        if (Frontier || NoRewards) return;
        var foe = defeated.Pokemon!;
        var standing = PlayerParty.Members.Where(p => !p.IsFainted).ToList();
        var fought = standing.Where(defeated.FoughtAgainst.Contains).ToList();

        if (Rules.ScaledExp)
        {
            foreach (var p in standing)
            {
                bool traded = Obedience.IsOutsider(p, Conditions.Player);
                if (p.Level >= Rules.LevelCap)
                {
                    if (Rules.EvsAtTheCap) EffortRules.Gain(p, foe.EvYield, Rules, Conditions.Powers?.Effort ?? 0);
                    continue;
                }
                bool past = p.Species.LevelEvolution is { } next && p.Level >= next.Level;
                int exp = Formulas.ScaledExp(foe.BaseExpYield, foe.Level, p.Level, fought.Contains(p), traded,
                    p.HeldItem?.HoldEffect == HeldItemEffects.ExpUp, past, foreign: p.Language != null);
                Give(p, exp, traded, foe, fought.Contains(p));
            }
            return;
        }

        var holders = standing.Where(p => p.HeldItem?.HoldEffect == HeldItemEffects.ExpShare).ToList();
        if (fought.Count == 0 && holders.Count == 0) return;

        var (share, shared) = Formulas.ExpShares(foe.BaseExpYield, foe.Level, fought.Count, holders.Count);
        foreach (var p in standing)
        {
            if (p.Level >= Rules.LevelCap) continue;
            int part = (fought.Contains(p) ? share : 0) + (holders.Contains(p) ? shared : 0);
            if (part == 0) continue;
            bool traded = Obedience.IsOutsider(p, Conditions.Player);
            Give(p, Formulas.ExpFor(part, p.HeldItem?.HoldEffect == HeldItemEffects.ExpUp, IsTrainerBattle, traded, foreign: p.Language != null), traded, foe);
        }
    }

    /// <summary>
    /// One Pokémon's EXP: the line, the foe's effort (before the level, which counts it), the levels it reaches and
    /// the moves they bring. A move it can't fit is the screen's to ask about (<see cref="MoveWanted"/>).
    /// </summary>
    private void Give(Pokemon p, int exp, bool boosted, Pokemon foe, bool fought = true)
    {
        // What comes after the formula, in this order (plan 40 · GE5; docs/mechanics/rulings.md, "The charms, critical
        // captures and EXP for a catch"), each step rounded down: affection's fifth, plan 36 · TR7's EXP power, a crossed
        // region's half, the Exp. Charm's half, Easy's three halves, and last the run's level cap
        // A Pokémon of the player's that loves it gains a fifth more (plan 10 · F7), before everything after the formula
        exp = WithAffection(p, exp);
        // The EXP Power in force as the battle began (plan 36 · TR7), after affection and before a crossed region's half
        exp = PowerSet.Raise(exp, Conditions.Powers?.Exp ?? 0);
        // A crossed region's foes give half as much again (plan 18 · W4b-3), after the formula and before Easy's three halves
        if (CrossedExp) exp = LevelCaps.CrossedExp(exp);
        // The Exp. Charm in the bag gives half as much again (plan 40 · GE5, the Lucky Egg's share), after a crossed region's half
        if (Conditions.ExpCharm) exp = Charms.ExpShare(exp);
        // Easy gives three halves of it (plan 13 · V2); the other difficulties leave it as it is
        exp = DifficultyRules.ScaleExp(exp, Difficulty);
        // The run's level cap (plan 13 · V3) lets through only what takes it to the cap's level; with none, exp is exp
        // A locked heart holds what it earns, given whole when it opens (plan 44 · SD1)
        if (HoldsTheExp(p, exp)) return;
        int wantedExp = exp;
        exp = LevelCaps.Allowed(p, exp, RunLevelCap);
        bool stopped = exp < wantedExp;
        if (exp > 0 || !stopped) Say(boosted ? Text.Of("battle.gainedABoostedExp", ("pokemon", p.DisplayName), ("exp", exp)) : Text.Of("battle.gainedExpPoints", ("pokemon", p.DisplayName), ("exp", exp)));
        // The Effort Power in force (plan 36 · TR7) adds its share of each stat's yield
        EffortRules.Gain(p, foe.EvYield, Rules, Conditions.Powers?.Effort ?? 0);
        // The stats it had, for the level-up panel (plan 08 · P5): effort changes none of them until a level reckons them again
        var before = p.Stats();
        bool rose = p.GainExp(exp, out var learned, out var wanted, Rules.LevelCap);
        if (exp > 0 || !stopped) Emit(new ExpGained(p, exp));
        if (!rose)
        {
            if (stopped && fought) SayLevelCap(p);
            return;
        }

        // Evolution waits for the battle to end (see LeveledUp)
        if (!leveledUp.Contains(p)) leveledUp.Add(p);
        Emit(new LevelRose(p, p.Level, before, p.Stats()));
        var grew = Say(Text.Of("battle.grewToLv", ("pokemon", p.DisplayName), ("level", p.Level)));
        // Only a Pokémon standing on the field plays the level's animation (SEQ_GET_EXP_CHECK_LEVEL_UP; plan 25 · Y3)
        if (PlayerSlots.FirstOrDefault(b => b.IsActive && b.Pokemon == p) is { } standing) grew.With(Moment(standing, BattleMoment.LevelUp));
        foreach (string move in learned) Say(Text.Of("battle.learned", ("pokemon", p.DisplayName), ("move", LocalNames.Move(move))));
        if (stopped && fought) SayLevelCap(p);
        foreach (string move in wanted) Emit(new MoveWanted(p, move));
    }

    /// <summary>Said once a battle for each Pokémon the run's level cap holds back: it can't grow further yet (plan 13 · V3).</summary>
    private void SayLevelCap(Pokemon p)
    {
        if (RunLevelCap is not { } cap || !levelCapSaid.Add(p)) return;
        Say(Text.Of("battle.levelCapped", ("pokemon", p.DisplayName), ("level", cap)));
    }

    private readonly HashSet<Pokemon> levelCapSaid = new();
}
