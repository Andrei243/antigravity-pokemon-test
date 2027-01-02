using System;
using System.Collections.Generic;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;

namespace PokemonPlatinumEngine.Story;

/// <summary>What one line of a script does. <c>docs/scripts.md</c> describes each as it is written.</summary>
public enum Op
{
    // What is said
    Say, Text, SayOwn, TrainerLine, Speaker, Ask, Choose,
    // Where the script goes next
    If, Goto, Call, Return, End,
    // What the story remembers
    SetFlag, ClearFlag, SetVar, AddVar,
    // What the player is given, finds and has taken back
    Give, Find, AddItem, Take, GivePokemon, GiveBadge, GiveMoney, TakeMoney, Heal,
    // The Hallowed Tower's count of people spoken to (plan 08 · P12)
    ClearGreetings,
    // Battles
    Battle, WildBattle, CatchingLesson,
    // People and the field
    Face, Walk, Move, WaitMoves, Emote, Show, Hide, Place, Warp, Fade, Wait, Camera,
    // Field moves (plan 02 · S2)
    UseMove, Surf, Climb, Fly, Teleport, Escape, SweetScent, SmashEncounter, Headbutt,
    // The Pokétch (plan 02 · S2)
    Poketch, PoketchApp,
    // The Great Marsh's Safari Game (plan 01 · M7)
    Safari,
    // Turnback Cave's doors (plan 01 · M8)
    Turnback,
    // Someone travelling with the player (plan 02 · S6)
    Partner,
    // The Gyms (plan 01 · M9): a trainer beaten without a battle, and the Eterna Gym's flower clock
    Defeat, FlowerClock, PressButton,
    // Sound
    Music, Fanfare, Sound, Cry,
    // The screens that exist
    Starter, Shop, Pc, Travel,
    // The wardrobe and the boutiques (plan 11 · C10)
    Wardrobe,
    // The trainer tools (plan 06 · R12)
    ChoosePokemon, Trade, HallOfFame,
    // Wild Pokémon (plan 06 · R13)
    HoneyTree, Swarms, TrophyGarden, Roamer, SurvivePoison,
    // The day's events and the berry patches (plan 06 · R14a)
    Lottery, Berry, ChooseItem,
    // Poffins (plan 06 · R14c)
    Poffin,
    // The Day Care and Eggs (plan 06 · R15)
    DayCare, GiveEgg, Hatch,
    // The Sunyshore Gym's gears (plan 01 · M9, part 2c)
    GearButton,
    // The Super Contests and the Fashion Case (plan 06 · R17a)
    SuperContest, GiveAccessory,
    // The League's platform lifts (plan 01 · M9, part 2d)
    PlatformLift,
    // Ball Capsules, Seals and ribbons (plan 06 · R17b)
    Seal, Ribbon,
    // The Underground (plan 06 · R16a)
    Underground,
    // A Pokémon the story shows goes into the Pokédex as seen (plan 02 · S12)
    Seen,
    // Fossils, the Game Corner, the Villa and Pal Park (plan 06 · R16b)
    Fossil, GameCorner, Villa, PalPark,
    // A die of the script's own (plan 01 · M11): the original's GetRandom
    Random,
    // The Battle Frontier's frame and the Battle Tower (plan 06 · R18a)
    Frontier, Tower,
    // What a room's people ask of the team and do for it (plan 01 · M11, part b): a massage, a Pokémon of a level,
    // a pair of Combee, the condition a scarf is given for
    Team,
    // The Battle Factory (plan 06 · R18b)
    Factory,
    // The Hall of Fame's end (plan 02 · S14): the game written to its save unasked, and the credits
    Save, Credits,
    // After the Hall of Fame (plan 02 · S15): the Pokédex upgraded to the National one (the original's
    // SetNationalDexEnabled)
    NationalDex,
    // The Battle Hall and the Battle Castle (plan 06 · R18c)
    Hall, Castle,
    // The move tutors and the Move Deleter (plan 01 · M11, part d)
    Tutor,
    // The Battle Arcade (plan 06 · R18d)
    Arcade,
    // Amity Square's walk (plan 06 · R16c)
    Amity,
    // The story's scene effects (plan 09 · L11): a burst, a beam, a rift, a shadow, a ripple, sparkles
    Effect,
    // Gestures and faces on cue (plan 11 · C11): a gesture played, waited for as a walk is, and a face held
    Act, Mood,
    // The camera kit (plan 09 · L4): the cinema bars and slow motion (the camera's own moves are Camera's)
    Letterbox, SlowMotion,
    // The original's set pieces (plan 09 · L12): a machine at work, a PC switched on or off, a lift's ride; someone
    // shaken; someone flickering
    Anim, Shake, Flicker,
    // A scene that may be skipped (plan 12 · Q20): where it begins, and where it has been played to its end
    Scene, EndScene,
    // Master Trainers (plan 14 · B14): one of the team, the one choosepokemon chose, against its species' master
    Master,
    // The Pokégear's phone (plan 20 · J3): a number registered
    AddContact,
    // A stone panel of the Ruins of Alph (plan 20 · J5): its pieces put back together on a screen
    Puzzle,
    // On or off the Bicycle by the story's say (plan 19 · K6: the Cycling Road of FireRed puts its riders on it)
    Bicycle,
    // On the back of a Ride Pager's Pokémon or off it (plan 23, wave 91: Alola's rides on land)
    RidePokemon,
    // Down to the sea floor under the dark water, or back up from it (plan 21 · H5: Emerald's Dive)
    Dive,
    // A television's programme, made of what is true of the game (plan 08 · P8, Broadcasts)
    Broadcast,
    // A map on a wall looked at: the Town Map's screen in its wall mode (plan 08 · P8)
    TownMap,
    // A phrase of two words asked for on the phrase picker, kept by its name (plan 08 · P9)
    Phrase,
    // Someone set to sit, to sit on the ground, to lie or to stand (plan 11 · C7)
    Pose,
    // What to do next (plan 12 · Q14): the objective the story is at, stored as VAR_OBJECTIVE
    Objective,
    // The keyboard for the rival of the region the script plays in (plan 18 · W4, part b): a region crossed into names its own
    NameRival,
    // A floor switch of the Mossdeep Gym (plan 21 · H8): everyone on the colour's arrows steps round their loop and turns
    RotateTiles,
    // The National Park's Bug-Catching Contest (plan 15 · E5): begun, asked about, judged and ended
    BugContest,
    // The Pokéathlon (plan 15 · E6): whether three may go in, the courses run, the Athlete Points
    Athlon,
    // Apricorn trees, the Apricorn Box and Kurt's balls (plan 20 · J6)
    Apricorn,
    // Shoal Cave's tide read by the hour as the player comes in from outdoors (plan 21 · H8, part d: Emerald's
    // UpdateShoalTideFlag), FLAG_SYS_SHOAL_TIDE set at high tide
    Tide,
    // A secret base (plan 21 · H10): made at the spot ahead with Secret Power and gone into, asked about, decorated,
    // packed up, and its decoration PC filled
    OpenBase,
    // The Battle Subway (plan 22 · U6, part d): a run of cars from the desk to the last battle and back
    Subway,
    // Hoenn's contests (plan 21 · H11): the rank and the quality set, the Pokémon checked, the appeals held, what a win gave;
    // and the Berry Blender and the Pokéblock Case
    Appeals,
    Pokeblock,
    // The Battle Dome's tournament and its bracket (plan 14 · B8): entered, drawn, looked at, fought round by round
    Bracket,
    // The Battle Palace's and the Battle Arena's rounds of seven (plan 14 · B9): entered, drawn, fought battle by battle
    Venue,
    // The Battle Pike's rooms of chance and the Battle Pyramid's floors (plan 14 · B10)
    Pike, Pyramid,
    // The World Tournament (plan 14 · B11): an event chosen, three entered, a bracket of eight fought round by round
    Tournament,
    // A photograph of the screen as it stands, kept beside the player's screenshots (plan 20 · J13: Clair's in the Dragon's Den)
    Photograph,
    // A request's step taken (plan 12 · Q21): its number stored as VAR_REQUEST_<ID>, where no flag of the original marks it
    Request,
    // A trainer tip raised (plan 12 · Q23): shown once, at the next quiet moment, while the options' TIPS row holds
    Tip,
    // The Lilycove Lady's favour (plan 21 · H11, part c): the kind of thing she wants, an item handed over and counted
    FavorLady,
    // The Poké Jobs board (plan 15 · E3): a PC's board of the boxes' Pokémon sent on jobs while the game is shut
    Jobs,
    // A Hidden Grotto (plan 22 · U11): its mouth found, what it holds, its Pokémon met or its item taken
    Grotto,
    // The Seaside Cycling Road's timed run (plan 21 · H12, part k): judged at its end and its record read
    CyclingRoad,
    // The Trainer Hill's climb on Route 111 (plan 21, part l): begun at its counter, its floors' trainers, the roof's prize
    TrainerHill,
    // Cameron's photographs (plan 20, part q): one taken for the album, the album looked through, how many it holds
    Photo,
    // Join Avenue's growth (plan 22 · U11): the day's visitors, the avenue's rank and its shops' stock by it
    JoinAvenue,
    // The last line's voice waited for to its end, for a scene timed to speech (plan 26 · V2)
    WaitVoice,
    // A friend's trainer of the friends' hall (plan 13 · V23): beaten today, their two lines, their battle at level 50
    Friend,
    // The Global Link counter (plan 07 · O5, O7): whether a server is set (RESULT), and the counter's screen opened
    GlobalLink,
    // Black City's Black Tower (plan 22 · U10, the last part): a climb of five areas with the Frontier's rules lent, Benga at its top
    BlackTower,
    // A Battle Royal (plan 14 · B13): three people of the map, each battling as a trainer of the data, every one for themselves
    Royal,
    // The crafting kit (plan 39 · CR1): held or not, given, the pouch's materials taken and counted, the kit looked into
    Craft,
    // The training hall (plan 36 · TR2): whether its Champion's things are open, a drill on the Pokémon chosen, effort reset, the drills' prizes
    Train,
    // The charms of a Pokédex filled (plan 40 · GE5): how many are due, and the first handed over
    Charm,
    // The open world's places (plan 32 · OW5): someone walked to, put at and turned to a marker, the player warped to an
    // open map's marker, and the camera sent to look at one
    WalkTo, PlaceAt, FaceTo, WarpTo, LookAt,
    // The later games' battle places (plan 37 · FC2): one command for all of them, `facility <place> <word> [what]`
    Facility,
    // The gift box (plan 40 · GE7): what waits at a Gift Runner, the box opened, a gift handed over, words told, a backdrop given
    Gift,
    // The Laurel Circuit (plan 41 · EG4): begun at its desk, its stamps, its level, the final's Champions and the final won
    Circuit,
    // A case's deduction at Looker's desk (plan 41 · EG7): the field's question over the clues found, RESULT 1 for the one that answers
    Deduce,
    // The powers (plan 36 · TR8): a teacher's kinds learned at a level by the Halls of Fame entered, or one granted outright
    Power,
    // Pennant Hall, the hub's plaza (plan 41 · EG3): its rank and pennants, a stall set out at a pitch, a keeper's stall and
    // its goods, the day's guests, their word and their battle
    Plaza,
    // The Week's Work, the hub's board of missions (plan 41 · EG6): the board read and opened, a timed mission begun, the rewards claimed
    Missions,
    // Galar's Max Raid dens (plan 33 · GL3): a den looked into, its light's Watts, its raid fought, its felled boss caught
    Raid,
    // The stage show (plan 42 · PS1, PS2): the owner's trunk, the dressing room, a show on the stage, a fan's gift
    StageShow,
    // Treats (plan 35 · BN3): the baker's three berries of a flavour, or one of each, made into a finer treat
    Treat,
    // The film studio (plan 42 · PS4): a film shot, whether one is open, a film's best stars, the studio's rank
    Studio,
    // Locked hearts (plan 44 · SD2): the Reclaimer held and given, the spring's rite, hearts opened, the locks counted
    Heart,
    // The pasture (plan 35 · BN5): in at its gate from a PC and back, the box shown, and a Pokémon of the meadow petted,
    // fed, cared for, found holding something or taken along
    Pasture,
    // Records mixed between one's own saves (plan 40 · GE10): mixed at the record desk, the mixed bases counted and named
    Records,
    // The photo tour (plan 44 · SD5): a ride on a course, whether a course is open, the report's total
    Tour,
    // The Stroll Counter (plan 35 · BN7): its Pokémon back from a PC with what it met and found, and another put in
    Stroll,
    // The field's light held at an hour for a scene, or given back to the clock (plan 20, part w: the night aboard the
    // S.S. Aqua); the picture's alone, never the hour the rules read
    Lighting,
    // The delve (plan 44 · SD8, SD9): a run down a hollow, whether a hollow is open, the camp's board, rank and prizes
    Delve,
    // The Tales (plan 46 · CP12): a tale learned into the Book of Tales, or whether one is there
    Tale,
    // Galar's Battle Tower ladder in Rose Tower (plan 33 · GL7, part b): ten ranks with the Frontier's rules lent, Leon at the Master Rank
    GalarTower,
    // The rides of the beaches (plan 42 · PS7): a course surfed off a beach's hut, its runs and its best
    Ride,
    // A raid on a Team Star base's gate begun (plan 34 · PD5): the field's own play with Let's Go against the clock,
    // which the game ends by starting the base's script won or lost
    StarRaid,
    // The loop catch (plan 44 · SD10): a try at one of the station's tasks
    Loop,
    // The cafés (plan 43 · LF9): a drink asked for, paid for and drunk, the card stamped and shown, the tenth's gift
    Cafe,
    // The travelling folk (plan 43 · LF9): who sits in the café, and the singer's, the storyteller's, the swapper's,
    // the chatterer's and the word-collector's turns
    Folk,
    // The neighbours (plan 43 · LF8): their lines, their flag and the battle for it
    Neighbour,
    // The film desk (plan 43 · LF10): opened and waited for
    Film,
    // A frenzied Noble's fight in the field (plan 23 · Z19): begun, played by the engine, its end a script of the place's
    Noble,
    // A garment given or found (plan 47 · WD7a): "wardrobe give" and "wardrobe find", into the wardrobe with no screen
    Garment,
    // A professor's notes read page by page (plan 46 · CP27, the chapters' A-1): opened and waited for, RESULT 1 where the
    // last page was reached
    Notes,
    // Toma's căluș (plan 46 · CP23): danced and waited for, RESULT 1 where the figure was danced
    Calus,
    // Lavinia's choir (plan 46 · CP24): led and waited for, RESULT 1 where the chorus kept in time
    Choir,
    // The Max Lair's Dynamax Adventures (plan 33 · GL9): a way down of rentals, dens and a legend
    Adventure,
}

/// <summary>How two numbers are compared in a condition.</summary>
public enum Compare { Equal, NotEqual, Less, LessOrEqual, Greater, GreaterOrEqual }

/// <summary>What a condition asks about.</summary>
public enum Query
{
    Flag, Var, Badge, Badges, Item, Party, Knows, Has, Yes, No, Won, Lost, Result, Defeated, Taken, Starter, Money, Facing, Boy, Girl, Poketch, PoketchApp, Pokerus, Safari, Rematch, Partner, Time, Weekday, NationalDex,
    /// <summary>The badge a field move needs in the player's region is won, or the region asks none (plan 19 · K4, part b): <c>movebadge "Cut"</c>.</summary>
    MoveBadge,
    /// <summary>The player is in a region (plan 19 · K6): <c>region "Kanto"</c>, for a common script two regions share (the Safari Game's end).</summary>
    Region,
    /// <summary>
    /// Whoever the script belongs to is someone of its place by their id in the area's file (plan 19 · K6, part b):
    /// <c>subject "pushable_boulder_2"</c>, for a script many things share that does something of each's own (a
    /// Seafoam boulder down a hole shows a boulder of its own on the floor below).
    /// </summary>
    Subject,
    /// <summary>The story has something to say of what to do next here, and the player's options allow it (plan 12 · Q14): <c>objective</c>, before a line that says <c>{objective}</c>.</summary>
    Objective,
    /// <summary>A species the player has, wherever it is kept: the team, the PC, the Day Care (<see cref="IScriptHost.Owns"/>): <c>owns "Kubfu"</c>.</summary>
    Owns,
    /// <summary>A wild helper does this field move now, the options' row on and the Badge and HM held (plan 12 · Q18): <c>granted "Cut"</c>, asked beside <c>knows</c>.</summary>
    Granted,
    /// <summary>
    /// The friendship of the first of the team that is no Egg (plan 09 · L9: Dr. Footstep's reading; the original's
    /// <c>GetFirstNonEggInParty</c> and <c>GetPartyMonFriendship</c>): <c>friendship &gt;= 200</c>. False with no such Pokémon.
    /// </summary>
    Friendship,
    /// <summary>The run has a rule on (plan 13 · V5): <c>rule nocenter</c>, by a word of <see cref="Models.RunRules.RuleNames"/>; Normal has none.</summary>
    Rule,
    /// <summary>
    /// The master of the species of the Pokémon the last <c>choosepokemon</c> chose is beaten already (plan 14 · B15,
    /// the Masters' Hall): <c>titled</c>. False with nobody chosen.
    /// </summary>
    Titled,
    /// <summary>
    /// Mirage Island stands off Route 130 today for this team (plan 21 · H12, part h; Emerald's <c>IsMirageIslandPresent</c>,
    /// <see cref="Overworld.MirageIsland.Present"/>): <c>mirage</c>.
    /// </summary>
    Mirage,
    /// <summary>The game is played by the modern rules (plan 15 · E3: the PC offers Poké Jobs only then): <c>modern</c>.</summary>
    Modern,
    /// <summary>
    /// The phrase kept under a name is two words exactly (plan 21 · H12, part k: the Berry Master's wife's sayings, Emerald's
    /// <c>BerryMastersHouse</c> easy-chat checks): <c>phrase NAME "feelings:great" "people:rival"</c>, the words by key, so
    /// any language asks alike. <see cref="Condition.Name"/> is the phrase's name and <see cref="Condition.Other"/> the two keys.
    /// </summary>
    Phrase,
    /// <summary>
    /// The player holds the diploma of a Pokédex (plan 40 · GE4): <c>if diploma Johto</c>, <c>diploma National</c>,
    /// <c>diploma Ours</c> (the Pokédex of our own's), by a region's name (every Pokédex it has), <c>National</c>,
    /// <c>Ours</c> or a Pokédex's identifier (<see cref="Models.Pokedex.DiplomaDexes"/>). False with no Pokédex.
    /// </summary>
    Diploma,
    /// <summary>
    /// The Pokédex holds a species caught (plan 40 · GE6): <c>if caught "Mewtwo"</c>, which a story version step asks to
    /// mark the legendaries an older save caught. Not the built-in <c>CAUGHT</c>, which is the count of species caught.
    /// False with no Pokédex.
    /// </summary>
    Caught,
    /// <summary>The PC offers the pasture here (plan 35 · BN5): the region the player stands in has one, under the modern rules: <c>pasture</c>.</summary>
    Pasture
}

/// <summary>A question a script asks of the game before a line: <c>if [not] ...</c>.</summary>
public sealed class Condition
{
    public Query Query { get; init; }
    public bool Negated { get; init; }

    /// <summary>The flag, variable, badge, item, move, species, trainer or direction asked about.</summary>
    public string Name { get; init; } = "";
    public Compare Compare { get; init; } = Compare.GreaterOrEqual;

    /// <summary>What a number is held against: a number, or a variable's name in <see cref="Other"/>.</summary>
    public int Number { get; init; }
    public string? Other { get; init; }

    /// <summary>
    /// For <c>has</c>, the place the Pokémon must have been met at (plan 20 · J8, part b: <c>if has "Geodude" met
    /// "Safari Zone"</c>, the original's <c>CheckSafariZoneChallengeCompleted</c>, by the Pokémon's <c>MetLocation</c>);
    /// null for any.
    /// </summary>
    public string? Place { get; init; }

    public static bool Holds(int left, Compare compare, int right) => compare switch
    {
        Compare.Equal => left == right,
        Compare.NotEqual => left != right,
        Compare.Less => left < right,
        Compare.LessOrEqual => left <= right,
        Compare.Greater => left > right,
        _ => left >= right
    };
}

/// <summary>
/// What the field's camera can be told: to look at a spot, to come back (and bring everything else back with it), to
/// shake, and with the camera kit (plan 09 · L4) to change its lens, to keep on someone's feet and to travel a path.
/// </summary>
public enum CameraMove { Pan, Release, Shake, Zoom, Follow, Path }

/// <summary>One line of a script, checked and taken apart when its file was read.</summary>
public sealed class Instruction
{
    public Op Op { get; init; }

    /// <summary>A <c>wardrobe</c>'s counter that is the salon's chair, and the start of one that is a boutique's dye house (plan 43 · LF3).</summary>
    public const string SalonCounter = "salon", DyeCounter = "dye:";

    /// <summary>The line of the file it was written on, for messages about it.</summary>
    public int Line { get; init; }

    /// <summary>Who or what the line is about: a flag, a variable, a person, an item, a species, a label, a script, a map, a song.</summary>
    public string Name { get; init; } = "";

    /// <summary>
    /// An event Pokémon's own (plan 40 · GE7): <c>givepokemon</c>'s and <c>giveegg</c>'s <c>in "&lt;ball&gt;"</c>,
    /// <c>ribbon &lt;RIBBON&gt;</c> and <c>from "&lt;sender&gt;"</c>; empty for none.
    /// </summary>
    public string Ball { get; init; } = "";
    public string Ribbon { get; init; } = "";
    public string Sender { get; init; } = "";

    /// <summary>A second name: who a person turns to face, the second trainer of a battle against two.</summary>
    public string Other { get; init; } = "";

    /// <summary>
    /// A move a Pokémon given comes with in its first place (plan 20 · J11, part c: <c>givepokemon "Dratini" 15 knowing
    /// "Extreme Speed"</c>, as the Dragon Shrine's elder gives HeartGold's with <c>SetMonMove</c>); empty for none.
    /// </summary>
    public string Move { get; init; } = "";

    /// <summary>
    /// Who battles beside the player (plan 06 · R9): a person of the map, or with <see cref="PartnerById"/> a trainer
    /// of Platinum's data by its id.
    /// </summary>
    public string Partner { get; init; } = "";
    public bool PartnerById { get; init; }

    /// <summary>A battle that is the game's first (the rival's on Route 201): no critical hits.</summary>
    public bool FirstBattle { get; init; }

    /// <summary>
    /// A battle against someone of the map with a team of Platinum's other than their own (<c>battle self as
    /// "rival_route_201_turtwig"</c>): the rival, whose team depends on the starter the player took. Empty for their own.
    /// </summary>
    public string AsTrainer { get; init; } = "";

    /// <summary>The trainer of the data the second of two battles as (<c>battle a as "x" and b as "y"</c>); empty for their own.</summary>
    public string SecondAs { get; init; } = "";

    /// <summary>
    /// For <c>team size</c>, the variable the record is kept in (plan 19 · K9, part c: Kanto's other size measurers
    /// each keep a record of their own, FireRed's <c>VAR_…_SIZE_RECORD</c>); empty for the story's own
    /// (<see cref="Models.SizeContest.RecordVariable"/>), which Route 222's fisherman keeps.
    /// </summary>
    public string Record { get; init; } = "";

    /// <summary>For <c>battle self rematch</c>: the trainer fights with the team the Vs. Seeker has them bring (plan 06 · R12).</summary>
    public bool Rematch { get; init; }

    /// <summary>For <c>royal</c> (plan 14 · B13): the trainers of the data the three people battle as, in the order they are named.</summary>
    public IReadOnlyList<string> Trainers { get; init; } = Array.Empty<string>();

    /// <summary>For <c>battle self inverse</c>: an inverse battle, its type chart turned round (plan 14 · B1).</summary>
    public bool Inverse { get; init; }

    /// <summary>For <c>battle self as "…" alone</c>: the Pokémon chosen last by itself, with the bag closed (plan 33 · GL8).</summary>
    public bool Alone { get; init; }

    /// <summary>
    /// For <c>battle</c> and <c>wildbattle</c> with <c>hidelevel</c>, <c>untouchable</c>, <c>passive</c> and <c>endafter N</c>:
    /// a staged battle's terms (docs/mechanics/rulings.md, "Staged battles"); null for none.
    /// </summary>
    public Battle.BattleTerms? Staged { get; init; }

    /// <summary>For <c>wildbattle … canlose</c>: a loss the story goes on from, as <c>battle … canlose</c>'s.</summary>
    public bool CanLose { get; init; }

    /// <summary>For <c>wildbattle … shiny</c>: the Pokémon met is a shiny one (plan 20 · J11: the Lake of Rage's red Gyarados).</summary>
    public bool Shiny { get; init; }

    /// <summary>For <c>wildbattle … totem defense</c>: the Pokémon met is a trial's totem, with this aura (plan 23 · Z6).</summary>
    public Battle.Sim.TotemAura? Totem { get; init; }

    /// <summary>For <c>wildbattle … rogue</c>: the Pokémon met is a Rogue Mega Evolution (plan 23 · Z22), its aura in <see cref="Totem"/>.</summary>
    public bool Rogue { get; init; }

    /// <summary>A count, a level, an amount, a value; and a tile where the line names one.</summary>
    public int Number { get; init; }
    public int X { get; init; }
    public int Y { get; init; }
    public float Seconds { get; init; }
    public Direction? Direction { get; init; }

    /// <summary>Several numbers a line gives at once: a Poffin's five flavours and its smoothness (<c>poffin give</c>).</summary>
    public IReadOnlyList<int> Numbers { get; init; } = Array.Empty<int>();

    /// <summary>The lines said, or a question followed by its answers.</summary>
    public IReadOnlyList<string> Lines { get; init; } = Array.Empty<string>();

    /// <summary>
    /// Which text-bearing line of its script this is, counted from nought in the order they are written (a line an
    /// <c>if</c> guards counts after the <c>if</c>): <c>say</c>, <c>text</c>, <c>ask</c>, <c>choose</c> with its answers and a
    /// <c>speaker</c> given a name (plan 17 · N4). A translation file lists these in this order; -1 for a line that says nothing.
    /// </summary>
    public int TextIndex { get; set; } = -1;

    /// <summary>For a <c>speaker</c> given an id before its name (<c>speaker rowan "Prof. Rowan"</c>): the cast entry of <c>Data/voice/cast.json</c> that speaks the lines after it (plan 26 · V1); empty for a speaker found by name.</summary>
    public string VoiceId { get; init; } = "";

    /// <summary>Whether the line carries words a translation may replace.</summary>
    public bool SpeaksText => Op is Op.Say or Op.Text or Op.Ask or Op.Choose || (Op == Op.Speaker && Name.Length > 0);

    /// <summary>The words of a speaker line, which are <see cref="Name"/> and not <see cref="Lines"/>: what a translation file lists for it.</summary>
    public IReadOnlyList<string> Words => Op == Op.Speaker ? new[] { Name } : Lines;

    /// <summary>The steps of a walk, each onto the next tile, on the spot or keeping the facing (plan 11 · C11).</summary>
    public IReadOnlyList<ScriptStep> Path { get; init; } = Array.Empty<ScriptStep>();

    /// <summary>For <see cref="Op.Act"/>: the gesture played (plan 11 · C11).</summary>
    public Gesture Gesture { get; init; }

    /// <summary>For <see cref="Op.Mood"/>: the face held (plan 11 · C11).</summary>
    public Mood Mood { get; init; }

    /// <summary>For <see cref="Op.Pose"/>: the stance they are set in (plan 11 · C7).</summary>
    public Stance Stance { get; init; }

    /// <summary>A word that changes how the line is carried out: a walk at a run, a battle that may be lost, a fade to black.</summary>
    public bool Option { get; init; }

    /// <summary>
    /// The line means what the script was started with rather than something it names: the item of the ball or
    /// of the hidden spot (<c>find own</c>), the flag that keeps it gone (<c>setflag own</c>).
    /// </summary>
    public bool Own { get; init; }

    public EmoteBubble Bubble { get; init; }
    public CameraMove Camera { get; init; }

    /// <summary>For the camera kit (plan 09 · L4): a zoom's factor, a path's pace in tiles a second, slow motion's share of the field's pace.</summary>
    public float Factor { get; init; } = 1f;

    /// <summary>For <c>camera path</c>: the tiles it goes through (plan 09 · L4).</summary>
    public IReadOnlyList<(int X, int Y)> Tiles { get; init; } = Array.Empty<(int X, int Y)>();

    /// <summary>For <see cref="Op.Effect"/>: the kind lit (plan 09 · L11).</summary>
    public SceneEffect Effect { get; init; }

    /// <summary>For <see cref="Op.Anim"/>: the set piece played (plan 09 · L12).</summary>
    public SetPiece Piece { get; init; }
    public Audio.MusicRole Role { get; init; }

    /// <summary>For <see cref="Op.If"/>: the question, and the line carried out when the answer is yes.</summary>
    public Condition? Condition { get; init; }
    public Instruction? Then { get; init; }

    /// <summary>For <see cref="Op.Goto"/>: where in the script the label is, filled in once the whole script is read.</summary>
    public int Target { get; set; } = -1;
}

/// <summary>A script: a name and the lines carried out one after another when it is started.</summary>
public sealed class Script
{
    /// <summary>The file it is written in, without its ending: an area's key, a hand-made map's name, or <c>common</c>.</summary>
    public string File { get; }
    public string Name { get; }
    public int Line { get; }
    public IReadOnlyList<Instruction> Code { get; }
    public IReadOnlyDictionary<string, int> Labels { get; }

    /// <summary>How other files call it: <c>file.Name</c>.</summary>
    public string FullName => File + "." + Name;

    public Script(string file, string name, int line, IReadOnlyList<Instruction> code, IReadOnlyDictionary<string, int> labels)
    {
        File = file;
        Name = name;
        Line = line;
        Code = code;
        Labels = labels;
    }

    public override string ToString() => FullName;

    /// <summary>Every line of the script, with the line an <c>if</c> guards after the <c>if</c> itself.</summary>
    public IEnumerable<Instruction> Everything()
    {
        foreach (var i in Code)
        {
            yield return i;
            if (i.Then != null) yield return i.Then;
        }
    }
}

/// <summary>Something wrong with a script: where it is written, or what happened as it ran.</summary>
public sealed class ScriptException : Exception
{
    public ScriptException(string message) : base(message) { }
}
