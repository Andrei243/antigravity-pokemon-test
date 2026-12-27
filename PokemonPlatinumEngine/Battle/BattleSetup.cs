using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Battle;

/// <summary>
/// The battles that play by rules of their own (the original's battle types beyond trainer, wild and double;
/// plan 06 · R9).
/// </summary>
public enum BattleKind
{
    /// <summary>An ordinary battle.</summary>
    Normal,
    /// <summary>A roaming Pokémon: it runs on its first chance unless it is held.</summary>
    Roamer,
    /// <summary>The assistant's catching lesson on Route 202: the assistant's Pokémon uses a move by itself, then a ball is thrown that can't fail.</summary>
    CatchingLesson,
    /// <summary>The Great Marsh: Safari Balls, bait and mud, no Pokémon of the player's, a Pokémon that may run any turn.</summary>
    Safari,
    /// <summary>Pal Park's catching show: Park Balls that can't fail, no Pokémon of the player's.</summary>
    PalPark,
    /// <summary>
    /// A Rogue Mega Evolution of the Lumiose era (plan 23 · Z22; <c>docs/mechanics/rulings.md</c>, "Rogue Mega
    /// Evolutions"): one wild Pokémon holding its Mega Stone, which Mega Evolves as the battle opens and is wrapped in a
    /// totem's aura (<see cref="Sim.TotemAura"/>), fought alone; it can be neither caught nor run from, and its stone is
    /// the script's to give once it is beaten (<see cref="Sim.BattleCore"/>, <c>BattleCore.Special.cs</c>).
    /// </summary>
    Rogue
}

public enum BattleFormat
{
    /// <summary>One Pokémon per side.</summary>
    Single,
    /// <summary>Two Pokémon per side (twins, Galactic pairs, two trainers who spot the player together).</summary>
    Double,
    /// <summary>
    /// A horde (plan 14 · B3, X and Y's): one of the player's Pokémon against up to five wild ones at once. Fought only
    /// under rules that have it (<see cref="Data.Ruleset.Hordes"/>); anywhere else it falls back (<see cref="BattleFormats.FallBack"/>).
    /// </summary>
    Horde,
    /// <summary>
    /// An SOS battle (plan 14 · B5, Sun and Moon's): one wild Pokémon against the player's one, with a second place on the
    /// wild side left empty for an ally it calls for help. Fought only under rules that have it
    /// (<see cref="Data.Ruleset.SosCalls"/>); anywhere else it is the single it began as (<see cref="BattleFormats.FallBack"/>).
    /// </summary>
    Sos,
    /// <summary>
    /// A triple battle (plan 14 · B6, Black and White's): three places a side, and a move aimed at one reaches only the
    /// places beside its user and across from it (<see cref="Sim.BattleCore.InReach"/>). Fought only under rules that have
    /// it (<see cref="Data.Ruleset.Triples"/>) with three able to fight on each side; anywhere else it is the double, or the
    /// single, the sides can field (<see cref="BattleFormats.FallBack"/>).
    /// </summary>
    Triple,
    /// <summary>
    /// A rotation battle (plan 14 · B7, Black and White's): three of each side's Pokémon stand on a turntable and only the
    /// one in front fights; a move may be chosen for one of the other two, which rotates to the front as the turn begins
    /// (<see cref="Sim.BattleChoice.Rotation"/>). Fought only under rules that have it (<see cref="Data.Ruleset.Rotations"/>)
    /// against one trainer with three able on each side; anywhere else it is the single it began as (<see cref="BattleFormats.FallBack"/>).
    /// </summary>
    Rotation,
    /// <summary>
    /// A Battle Royal (plan 14 · B13, Sun and Moon's): four trainers, each for themselves, the player and three others with
    /// a Pokémon out each; the battle ends the moment any of the four has none left able to fight, and they are placed by
    /// knock-outs dealt and Pokémon left (<see cref="Sim.BattleCore.RoyalStanding"/>). Fought only under rules that have it
    /// (<see cref="Data.Ruleset.Royals"/>) against three trainers; anywhere else it is the double the first two make
    /// (<see cref="BattleFormats.FallBack"/>).
    /// </summary>
    Royal,
    /// <summary>
    /// A Max Raid battle (plan 33 · GL3, Sword and Shield's; <c>docs/mechanics/rulings.md</c>, "Max Raid dens"): the player
    /// and three Trainers of their own on four places against one wild Pokémon Dynamaxed for the whole battle
    /// (<see cref="Sim.RaidTerms"/>, <see cref="Sim.BattleCore.IsRaid"/>). Fought only under rules that have it
    /// (<see cref="Data.Ruleset.Raids"/>) against one wild Pokémon; anywhere else it is the single it began as.
    /// </summary>
    Raid
}

/// <summary>What each format is made of (plan 14 · B3): how many places a side has, and what a battle asked for becomes.</summary>
public static class BattleFormats
{
    /// <summary>
    /// The most places a side of a battle in this format has: one each in a single, two in a double, and in a horde
    /// one for the player and five for the wild Pokémon (a horde of fewer is fought with as many as it has).
    /// </summary>
    public static int PlacesOf(this BattleFormat format, BattleSide side) => format switch
    {
        BattleFormat.Double => 2,
        BattleFormat.Horde => side == BattleSide.Enemy ? 5 : 1,
        // The caller's place and the one an ally fills (plan 14 · B5)
        BattleFormat.Sos => side == BattleSide.Enemy ? 2 : 1,
        // Three a side (plan 14 · B6)
        BattleFormat.Triple => 3,
        // The player's one place and one for each of the three others (plan 14 · B13)
        BattleFormat.Royal => side == BattleSide.Enemy ? 3 : 1,
        // The player's place and three raiders' against the den's one (plan 33 · GL3)
        BattleFormat.Raid => side == BattleSide.Enemy ? 1 : 4,
        _ => 1
    };

    /// <summary>
    /// The format a battle asked for is fought in, by who can stand on each side. A double needs two able to fight on
    /// each side (a partner brings the player's second; a partner with nobody able is left out, <paramref name="partnerStays"/>),
    /// and is never the Great Marsh's or Pal Park's; a horde needs rules that have it, at least two wild Pokémon, a
    /// player alone with one able to fight and an ordinary battle, and falls back to a single, or to the double a
    /// partner makes. Everything else is a single.
    /// </summary>
    public static BattleFormat FallBack(BattleFormat asked, int ownAble, int partnerAble, bool partner, int trainers, int foesAble, int wild,
        BattleKind kind, Data.Ruleset rules, out bool partnerStays)
    {
        bool foesForTwo = trainers == 0 ? wild >= 2 : trainers >= 2 || foesAble >= 2;
        bool canDouble = partner ? ownAble > 0 && partnerAble > 0 && foesForTwo : ownAble >= 2 && foesForTwo;
        partnerStays = partner && canDouble;
        bool special = kind is BattleKind.Safari or BattleKind.PalPark;
        if (asked == BattleFormat.Horde && !partnerStays && rules.Hordes && trainers == 0 && wild >= 2 && ownAble > 0 && kind == BattleKind.Normal)
            return BattleFormat.Horde;
        // An SOS battle (plan 14 · B5): one wild Pokémon met by the player alone, under rules that have calls for help
        if (asked == BattleFormat.Sos && !partner && rules.SosCalls && trainers == 0 && wild == 1 && ownAble > 0 && kind == BattleKind.Normal)
            return BattleFormat.Sos;
        // A triple (plan 14 · B6): the player alone with three able to fight, against one trainer's three or three wild
        // Pokémon, under rules that have it; what can't be one is asked for as a double
        if (asked == BattleFormat.Triple)
        {
            if (!partner && rules.Triples && ownAble >= 3 && (trainers == 0 ? wild >= 3 : trainers == 1 && foesAble >= 3) && kind == BattleKind.Normal)
                return BattleFormat.Triple;
            asked = BattleFormat.Double;
        }
        // A rotation battle (plan 14 · B7): one place a side with two more Pokémon on the turntable behind it, the player
        // alone with three able against one trainer's three, under rules that have it; otherwise the single it began as
        if (asked == BattleFormat.Rotation)
        {
            if (!partner && rules.Rotations && ownAble >= 3 && trainers == 1 && foesAble >= 3 && kind == BattleKind.Normal)
                return BattleFormat.Rotation;
            asked = BattleFormat.Single;
        }
        // A Battle Royal (plan 14 · B13): the player alone against three trainers, each with one able to fight, under rules
        // that have it; otherwise the double the first two of them make
        if (asked == BattleFormat.Royal)
        {
            if (!partner && rules.Royals && trainers == 3 && ownAble > 0 && foesAble > 0 && kind == BattleKind.Normal)
                return BattleFormat.Royal;
            asked = BattleFormat.Double;
        }
        // A Max Raid (plan 33 · GL3): the player alone with a Pokémon able to fight against one wild Pokémon, under rules
        // that have it; otherwise the single it began as
        if (asked == BattleFormat.Raid)
        {
            if (!partner && rules.Raids && trainers == 0 && wild == 1 && ownAble > 0 && kind == BattleKind.Normal)
                return BattleFormat.Raid;
            asked = BattleFormat.Single;
        }
        return (asked == BattleFormat.Double || partnerStays) && canDouble && !special ? BattleFormat.Double : BattleFormat.Single;
    }
}

/// <summary>
/// What a script or a venue asks of a battle beyond who fights it and where (plan 14): the formats of the later
/// games that are a flag on the battle. The game lays them over the place's own conditions as the battle is made
/// (<see cref="Sim.BattleConditions"/>), never into a battle that is running. B1: an inverse battle, whose type
/// chart is turned round (<see cref="Sim.BattleConditions.Inverse"/>). B14: a Master Trainer's battle, in which nothing
/// may be used from the bag by either side (<see cref="NoBattleItems"/>) and the player's side is one Pokémon of the
/// team alone (<see cref="Alone"/>): the team's own, not a copy, so what the battle does to it stays.
/// A staged battle (docs/mechanics/rulings.md, "Staged battles"): the foe's level drawn as ??? (<see cref="HideLevel"/>),
/// every move aimed at it failing (<see cref="Untouchable"/>), it choosing nothing (<see cref="Passive"/>), and the battle
/// ending by itself after so many turns (<see cref="EndAfterTurns"/>), each by itself. A wary meeting (plan 46 · CP25b:
/// a roamer met for the first time), which is no staged battle: the foe only watching for its first turns
/// (<see cref="WatchTurns"/>) and running at a turn's end (<see cref="FleeAfterTurns"/>).
/// </summary>
public sealed record BattleTerms(bool Inverse = false, bool NoBattleItems = false, Pokemon? Alone = null,
    bool HideLevel = false, bool Untouchable = false, bool Passive = false, int EndAfterTurns = 0,
    int WatchTurns = 0, int FleeAfterTurns = 0)
{
    /// <summary>Any of a staged battle's terms: no EXP, catch or Pokédex in it.</summary>
    public bool Staged => HideLevel || Untouchable || Passive || EndAfterTurns > 0;

    /// <summary>Either of a wary meeting's terms (plan 46 · CP25b): no staged battle, the foe only slow to fight and quick to run.</summary>
    public bool Wary => WatchTurns > 0 || FleeAfterTurns > 0;
}

/// <summary>
/// A word through a monster's throat (plan 46 · CP25b): the species that says it, whether it comes as the foe's HP falls
/// into the red (V3) or as the player sends it out (V4), and the line, in the language in force. No speaker is named.
/// </summary>
public sealed record BeastWord(string Species, bool InTheRed, string Line);

/// <summary>Everything a battle starts from.</summary>
public sealed class BattleSetup
{
    public required Party PlayerParty { get; init; }
    public required Inventory Inventory { get; init; }
    public required Pokedex Pokedex { get; init; }

    /// <summary>Where caught Pokémon go when the party is full.</summary>
    public PcBoxes? PcStorage { get; init; }

    /// <summary>The name of the place it is fought in: where a Pokémon caught in it was met (plan 06 · R12).</summary>
    public string? Place { get; init; }

    public BattleFormat Format { get; init; } = BattleFormat.Single;

    /// <summary>The wild Pokémon met (one, or two in a wild double battle). Empty in trainer battles.</summary>
    public List<Pokemon> WildPokemon { get; init; } = new();

    /// <summary>
    /// The opposing trainers: one, or two in a double battle where each sends one Pokémon at a time (two trainers
    /// at once). A single trainer in a double battle sends two at a time.
    /// </summary>
    public List<Trainer> Trainers { get; init; } = new();

    /// <summary>
    /// Random numbers for every roll in the battle (fixed seeds make tests repeatable). A
    /// <see cref="Sim.BattleRandom"/> also lets a test fix the rolls of one kind.
    /// </summary>
    public Random? Random { get; init; }

    /// <summary>The rules the battle is fought by; left out, those of the game in progress.</summary>
    public Data.Ruleset? Rules { get; init; }

    /// <summary>
    /// What the rules ask of the world outside the battle (water or a cave underfoot, night, which species the
    /// player has caught); left out, a battle on land by day, with the Pokédex answering for what was caught.
    /// </summary>
    public Sim.BattleConditions? Conditions { get; init; }

    /// <summary>
    /// When and how a wild Pokémon was met (plan 10 · F9): the hour, the weather and whether a rod reeled it in, which
    /// its marks are read from as it is caught (<see cref="Models.EncounterMarks"/>). Left out, a catch carries no
    /// mark; nothing of the battle itself reads it.
    /// </summary>
    public Models.MarkMoment? Encounter { get; init; }

    /// <summary>What kind of battle it is (a roamer, the catching lesson, the Great Marsh, Pal Park).</summary>
    public BattleKind Kind { get; init; } = BattleKind.Normal;

    /// <summary>
    /// The trainer fighting beside the player in a tag battle (Cheryl in Eterna Forest, Dawn in Jubilife): their
    /// Pokémon stand in the player's second place and their AI chooses for them. The battle is a double one.
    /// </summary>
    public Trainer? Partner { get; init; }

    /// <summary>The player can't run (a legendary the story brings, the battles the original won't let anyone leave).</summary>
    public bool CannotFlee { get; init; }

    /// <summary>The game's first battle (the rival's on Route 201, <c>BATTLE_STATUS_FIRST_BATTLE</c>): no critical hits.</summary>
    public bool FirstBattle { get; init; }

    /// <summary>The Safari Balls or Park Balls the player has, in the Great Marsh and Pal Park.</summary>
    public int SpecialBalls { get; init; }

    /// <summary>
    /// Hoenn's Safari Zone (plan 21 · H11, part e): the Safari battle is Emerald's, with POKéBLOCK and GO NEAR in place of
    /// the Great Marsh's bait and mud, its catch and escape factors in place of the Marsh's stages.
    /// </summary>
    public bool EmeraldSafari { get; init; }

    /// <summary>The Pokéblock Case POKéBLOCK draws from in Hoenn's Safari Zone (the face's alone: a Pokéblock thrown leaves it).</summary>
    public Models.PokeblockCase? Pokeblocks { get; init; }

    /// <summary>The name the battle's lines give the player's side; left out, the player's (the catching lesson's is the assistant's).</summary>
    public string? PlayerName { get; init; }

    /// <summary>
    /// The look the figure on the player's platform is drawn in; left out, the player's own (the catching lesson's is
    /// whoever shows it: the assistant, or plan 21 · H2's Wally).
    /// </summary>
    public string? PlayerLook { get; init; }

    /// <summary>
    /// The move cards say how a damaging move will do against each foe already seen (plan 12 · Q10): presentation
    /// only, never read by the rules.
    /// </summary>
    public bool MoveHints { get; init; }

    /// <summary>
    /// The tales the player has learned (plan 46 · CP11; <see cref="Data.TaleTable.FlagOf"/>): they may tell them in the
    /// battle only with the Book of Tales in <see cref="Inventory"/>. Null or empty: none.
    /// </summary>
    public IReadOnlyList<string>? Tales { get; init; }

    /// <summary>
    /// The trainers across the field speak at the moments the rules mark (plan 11 · C12; <see cref="Sim.TrainerReacts"/>,
    /// <see cref="Data.TrainerLines"/>): presentation only, never read by the rules.
    /// </summary>
    public bool TrainerLines { get; init; }

    /// <summary>
    /// What a Pokémon of the professors' says through its throat in this battle, each once (plan 46 · CP25b, the
    /// chapters' V3 and V4): presentation only, never read by the rules, so no battle's log moves. Set by the game as the
    /// battle is made, from the story's flags.
    /// </summary>
    public IReadOnlyList<BeastWord>? BeastWords { get; set; }

    /// <summary>
    /// A battle of the Battle Frontier (plan 06 · R18a; the original's <c>BATTLE_TYPE_FRONTIER</c>): nothing from the
    /// bag, no EXP, no money either way, RUN is a forfeit, and the Pokédex is told nothing (<see cref="Sim.CoreSetup.Frontier"/>).
    /// The team it is handed is the battle's own copy (<see cref="Models.Frontier.FrontierRules.TeamFor"/>).
    /// </summary>
    public bool Frontier { get; init; }

    /// <summary>A battle that is no part of a game (the Battle Room's puzzles): no EXP, prize, find or white-out (<see cref="Sim.CoreSetup.NoRewards"/>).</summary>
    public bool NoRewards { get; init; }

    /// <summary>
    /// Nothing may be used from the bag, by either side (plan 14 · B14: a Master Trainer's battle; plan 13 · V5's run
    /// rule sets the same): the BAG command is greyed and says why (<see cref="Sim.CoreSetup.NoBattleItems"/>).
    /// </summary>
    public bool NoBattleItems { get; init; }

    /// <summary>
    /// Battle Style Shift (plan 08 · P1; the options' Battle Style): when a trainer's Pokémon faints with another to
    /// come, the player is asked whether to switch first (<see cref="Sim.CoreSetup.OffersSwitch"/>). Off unless given,
    /// which is Set: the game turns it on from its settings, and a battle a test or a tool builds itself asks nothing.
    /// </summary>
    public bool OffersSwitch { get; init; }

    /// <summary>The player carries the Reclaimer (plan 44 · SD1, <see cref="Sim.CoreSetup.Reclaimer"/>). Off unless given.</summary>
    public bool Reclaimer { get; init; }

    /// <summary>A Galar den's battle against a Mega Dynamax boss (plan 06 · R20c, question 14): the wild Pokémon there may Mega Evolve and Mega Dynamax by itself, under rules that have it. Off unless given.</summary>
    public bool MegaMaxDen { get; init; }

    /// <summary>A Max Raid den's battle (plan 33 · GL3): its stars and the three raiders beside the player; null for any other.</summary>
    public Sim.RaidTerms? Raid { get; init; }

    /// <summary>
    /// The difficulty chosen at NEW GAME (plan 13 · V2; <see cref="Sim.CoreSetup.Difficulty"/>): Easy gives more EXP. The
    /// game hands it over from the run's rules; a battle a test or a tool builds itself is Normal unless it asks.
    /// </summary>
    public Difficulty Difficulty { get; init; } = Difficulty.Normal;

    /// <summary>
    /// The level the run's cap holds the player's Pokémon to (plan 13 · V3; <see cref="Sim.CoreSetup.RunLevelCap"/>), 0 for
    /// none. The game hands it over from <see cref="Models.LevelCaps.For"/>; a battle a test or a tool builds is uncapped.
    /// </summary>
    public int RunLevelCap { get; init; }

    /// <summary>
    /// The battle is fought in a region the game crossed into (plan 18 · W4b-3; <see cref="Sim.CoreSetup.CrossedExp"/>): its
    /// foes give half as much EXP again. The game hands it over; a battle a test or a tool builds gives the plain EXP.
    /// </summary>
    public bool CrossedExp { get; init; }

    /// <summary>
    /// The Nuzlocke's terms (plan 13 · V4; <see cref="Sim.CoreSetup.Nuzlocke"/>): no revive, and whether the wild Pokémon
    /// may be caught. The game hands them over under a Nuzlocke run; null for none, which changes nothing.
    /// </summary>
    public NuzlockeTerms? Nuzlocke { get; init; }

    /// <summary>
    /// The run's restrictions (plan 13 · V5; <see cref="Sim.CoreSetup.Restrictions"/>): no catching, no running, a Monotype.
    /// The game hands them over under a run that has any; null for none, which changes nothing.
    /// </summary>
    public RunTerms? Restrictions { get; init; }

    /// <summary>
    /// The options' Battle Scene (plan 08 · P1): on unless given, the moves and the turn's animations play; off, the
    /// face shows none of them and a line's hits land at once (<see cref="BattleEngine.Scene"/>). Presentation only,
    /// never read by the rules.
    /// </summary>
    public bool Scene { get; init; } = true;

    /// <summary>
    /// Who chooses for the player's side from inside the rules (plan 14 · B9; <see cref="Sim.CoreSetup.PlayerController"/>):
    /// null, the player through the menus. A Palace battle needs none given: its own is <see cref="Sim.PalaceController"/>.
    /// </summary>
    public Sim.IBattleController? PlayerController { get; init; }

    /// <summary>
    /// Who chooses for the other side, where it isn't the trainer AI (<see cref="Sim.CoreSetup.EnemyController"/>): a battle
    /// puzzle's foe, which uses the moves its file names (plan 13 · V26, <see cref="Models.PuzzleFoe"/>). Null keeps the AI.
    /// </summary>
    public Sim.IBattleController? EnemyController { get; init; }

    /// <summary>
    /// A friend chooses for the <see cref="Partner"/>'s place through the battle's own menus (plan 13 · V20): the rules
    /// are handed no mind for it (<see cref="Sim.CoreSetup.PartnerController"/> null), so the place is asked like the
    /// player's own. Off, the partner thinks for itself as ever. Nothing without a partner.
    /// </summary>
    public bool FriendPartner { get; init; }

    /// <summary>A battle of the Battle Palace (plan 14 · B9; <see cref="Sim.CoreSetup.Palace"/>): the menus never open.</summary>
    public bool Palace { get; init; }

    /// <summary>A battle of the Battle Arena (plan 14 · B9; <see cref="Sim.CoreSetup.TurnLimit"/>): the turns a bout runs before it is judged, 0 for none.</summary>
    public int TurnLimit { get; init; }

    /// <summary>The victory's song in place of the one the trainers' classes bring (plan 14 · B11: the World Tournament's own); null for theirs.</summary>
    public Audio.MusicRole? VictoryMusic { get; init; }

    /// <summary>
    /// A film shot on this battle (plan 42 · PS4): its director, asked for the beats due as each menu opens. The face's
    /// alone; the rules never see it. Null for any other battle.
    /// </summary>
    public Models.Studio.StudioDirector? StudioFilm { get; init; }

    /// <summary>The take's number on the title card (the films shot of it so far, and one).</summary>
    public int StudioTakeNumber { get; init; }

    /// <summary>A staged battle's terms (<see cref="BattleTerms"/>; <see cref="Sim.CoreSetup.HideLevel"/> and the three after it). Off unless given, which changes nothing.</summary>
    public bool HideLevel { get; init; }
    public bool Untouchable { get; init; }
    public bool Passive { get; init; }
    public int EndAfterTurns { get; init; }

    /// <summary>A wary meeting's terms (<see cref="Sim.CoreSetup.WatchTurns"/>, <see cref="Sim.CoreSetup.FleeAfterTurns"/>). 0 unless given.</summary>
    public int WatchTurns { get; init; }
    public int FleeAfterTurns { get; init; }

    /// <summary>
    /// A battle in real time (plan 49 · LB4): fought on a clock (<see cref="Live.LiveBattle"/>) and shown on the wide arena.
    /// Null, a battle of turns, unless given: the game gives it where the region fights so (<c>GameEngine.MakeTheBattle</c>,
    /// plan 49 · LB5) and <see cref="KeptInTurns"/> has nothing against it.
    /// </summary>
    public LiveTerms? Live { get; set; }

    /// <summary>
    /// Why this battle is fought in turns wherever it is met (plan 49, decision 11), or null when the clock has rules for
    /// all of it: the core's own reasons (<see cref="Sim.BattleCore.KeptOffTheClock"/>), and what this setup alone knows of.
    /// </summary>
    public string? KeptInTurns(Data.Ruleset rules)
    {
        if (Sim.BattleCore.KeptOffTheClock(rules, Format, Partner != null, Frontier || Palace || TurnLimit > 0,
            HideLevel || Untouchable || Passive || EndAfterTurns > 0 || WatchTurns > 0 || FleeAfterTurns > 0, Kind) is { } why) return why;
        if (Trainers.Count > 1 || WildPokemon.Count > 1) return "more than one stands against the player";
        if (Conditions is { InTheAir: true } or { OnlyBall: not null }) return "a sky battle or a contest's";
        if (FirstBattle || Raid != null || MegaMaxDen) return "the first battle, or a den's";
        return PlayerController != null || EnemyController != null || StudioFilm != null ? "somebody else chooses in it" : null;
    }

    /// <summary>The trainer's first Pokémon when it isn't the first in their party (the old constructor's foe argument).</summary>
    internal Pokemon? FirstTrainerPokemon { get; init; }

    /// <summary>
    /// The same battle against foes made afresh (plan 12 · Q25: a lost battle fought again, a suspended one taken up):
    /// everything of this setup but the wild Pokémon, the trainers, the partner and the chance, which are given; a
    /// <paramref name="random"/> left out is a new one from <see cref="Core.Dice"/>. A field added to this class is added here too.
    /// </summary>
    public BattleSetup Again(List<Pokemon> wild, List<Trainer> trainers, Trainer? partner, Pokemon? first, Random? random) => new()
    {
        PlayerParty = PlayerParty,
        Inventory = Inventory,
        Pokedex = Pokedex,
        PcStorage = PcStorage,
        Place = Place,
        // (how it was met, for the mark of a catch still to come, plan 10 · F9)
        Encounter = Encounter,
        Format = Format,
        WildPokemon = wild,
        Trainers = trainers,
        Random = random,
        Rules = Rules,
        Conditions = Conditions,
        Kind = Kind,
        Partner = partner,
        CannotFlee = CannotFlee,
        FirstBattle = FirstBattle,
        SpecialBalls = SpecialBalls,
        EmeraldSafari = EmeraldSafari,
        Pokeblocks = Pokeblocks,
        PlayerName = PlayerName,
        PlayerLook = PlayerLook,
        MoveHints = MoveHints,
        Tales = Tales,
        TrainerLines = TrainerLines,
        BeastWords = BeastWords,
        Frontier = Frontier,
        NoRewards = NoRewards,
        NoBattleItems = NoBattleItems,
        OffersSwitch = OffersSwitch,
        Reclaimer = Reclaimer,
        MegaMaxDen = MegaMaxDen,
        Raid = Raid,
        Difficulty = Difficulty,
        RunLevelCap = RunLevelCap,
        CrossedExp = CrossedExp,
        Nuzlocke = Nuzlocke,
        Restrictions = Restrictions,
        Scene = Scene,
        PlayerController = PlayerController,
        EnemyController = EnemyController,
        // (a friend chooses for the partner in the second try as in the first, plan 13 · V20)
        FriendPartner = FriendPartner,
        Palace = Palace,
        TurnLimit = TurnLimit,
        VictoryMusic = VictoryMusic,
        HideLevel = HideLevel,
        Untouchable = Untouchable,
        Passive = Passive,
        EndAfterTurns = EndAfterTurns,
        WatchTurns = WatchTurns,
        FleeAfterTurns = FleeAfterTurns,
        Live = Live,
        // (a film's take is never fought again: its director has been used, and a take is a Frontier battle, which no retry takes)
        FirstTrainerPokemon = first
    };
}

/// <summary>
/// What a battle in real time is fought on and by (plan 49 · LB4): its arena (the plain disc unless given), whoever thinks
/// for the other side (the game's mind unless given; <see cref="Alone"/> for nobody, a tool's), and the table of times.
/// </summary>
public sealed record LiveTerms(Live.LiveArena? Arena = null, Live.ILiveMind? Mind = null, Live.LiveTimes? Times = null)
{
    /// <summary>The other side stands still (the harness's boards of moves).</summary>
    public bool Alone { get; init; }
}
