using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using PokemonPlatinumEngine.Models.Studio;
using PokemonPlatinumEngine.Battle.Sim.Ai;

namespace PokemonPlatinumEngine.Battle.Sim;

/// <summary>Why a recorded battle's file is not played (plan 08 · P10): what its reader says, with a notice for each.</summary>
public enum ReplayRefusal
{
    /// <summary>Nothing: it is played.</summary>
    None,
    /// <summary>It can't be read: not a file of this kind, or cut short.</summary>
    Damaged,
    /// <summary>A file written by a later game, in a shape this one doesn't know.</summary>
    OtherFileVersion,
    /// <summary>
    /// Written by a game whose species, moves, abilities, items or trainers were other than these
    /// (<see cref="GameDataFiles.Version"/>): played on, it would be another battle (plan 08's risk "A replay goes stale").
    /// </summary>
    OtherDataVersion,
    /// <summary>
    /// A take of the film studio (plan 42 · PS4) whose film this game's data lacks: its foe's moves and fixed rolls are
    /// the film's, so without it the take would be another battle.
    /// </summary>
    NoSuchFilm
}

/// <summary>What reading a recorded battle's file came to: the file, or why there is none.</summary>
public sealed record RecordFileReading(BattleRecordFile? File, ReplayRefusal Refused);

/// <summary>
/// A battle kept on the Vs. Recorder (plan 08 · P10; design "Recorded battles"): everything the rules need to fight it
/// again with no screen, as plain data. Both sides as they were before the first line (<see cref="SavedPokemonData"/>,
/// with the two counters a save doesn't keep), the trainers, the format, the rules' preset, the
/// <see cref="BattleConditions"/>, the player's name, the day, the version of the game's data it was fought under, and
/// the <see cref="BattleRecord"/> (the seed and every answer given from outside). A replay rebuilds its Pokémon from the
/// file, so the events of the log name the replay's own: this is the wire format plan 28 · I1 sends, and the battle
/// plan 12 · Q25 keeps as a battle begins.
/// <para>
/// GPU-free and file-free but for <see cref="WriteTo"/>: <see cref="Opening"/> is taken from a battle's setup before the
/// rules have done anything, <see cref="Closing"/> adds what the battle came to, <see cref="Serialize"/> and
/// <see cref="Read"/> are its text, and <see cref="Replay"/> fights it again.
/// </para>
/// </summary>
public sealed partial class BattleRecordFile
{
    /// <summary>The shape of the file this game writes for a battle of turns (<see cref="LiveFileVersion"/> is one in real time's); a later one is refused (<see cref="ReplayRefusal.OtherFileVersion"/>).</summary>
    public const int CurrentFileVersion = 1;

    /// <summary>A recorded battle's file ends so.</summary>
    public const string Extension = "json";

    /// <summary>The key item that keeps battles: no recording is kept without it.</summary>
    public const string RecorderItem = "Vs. Recorder";

    public int FileVersion { get; set; } = CurrentFileVersion;

    /// <summary>The game's data it was fought under (<see cref="GameDataFiles.Version"/>).</summary>
    public string DataVersion { get; set; } = "";

    /// <summary>The rules' preset it was fought by.</summary>
    public RulesPreset Rules { get; set; }

    public BattleFormat Format { get; set; }
    public BattleKind Kind { get; set; }

    /// <summary>The name the battle's lines give the player.</summary>
    public string PlayerName { get; set; } = "";

    /// <summary>The day it was fought on (<see cref="GameClock.Today"/>); null until <see cref="Closing"/>.</summary>
    public DateTime? Day { get; set; }

    /// <summary>The player's team as it went in, in its order.</summary>
    public List<RecordedPokemon> Player { get; set; } = new();

    /// <summary>The wild Pokémon met; empty in a trainer's battle.</summary>
    public List<RecordedPokemon> Wild { get; set; } = new();

    /// <summary>The trainers across the field, each with their team as it went in.</summary>
    public List<RecordedTrainer> Trainers { get; set; } = new();

    /// <summary>The first trainer's first Pokémon by its place in their team, where it isn't the first; −1 for the first.</summary>
    public int FirstTrainerIndex { get; set; } = -1;

    /// <summary>The trainer beside the player in a tag battle.</summary>
    public RecordedTrainer? Partner { get; set; }

    public bool CannotFlee { get; set; }
    public bool FirstBattle { get; set; }
    public int SpecialBalls { get; set; }
    public bool EmeraldSafari { get; set; }
    public bool Frontier { get; set; }
    public bool NoRewards { get; set; }
    public bool NoBattleItems { get; set; }
    public bool OffersSwitch { get; set; }
    public bool MegaMaxDen { get; set; }

    /// <summary>The player carried the Reclaimer (plan 44 · SD1): a ball could be thrown at a trainer's locked Pokémon. Off, as a file without it.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool Reclaimer { get; set; }

    /// <summary>A Max Raid den's battle (plan 33 · GL3): its stars (nought for none, as a file without them), the three raiders as they went in, and whether it couldn't be lost.</summary>
    public int RaidStars { get; set; }
    public List<RecordedTrainer>? RaidAllies { get; set; }
    public bool? RaidCannotFail { get; set; }
    /// <summary>A Tera Raid's Tera Type (plan 34 · PD7: "Fire", "Stellar"), the boss's for the battle; null for a den's raid, as a file without it.</summary>
    public string? RaidTera { get; set; }

    /// <summary>The difficulty the battle was fought under (plan 13 · V2): Easy gives more EXP, so a replay needs it. A file without it is Normal.</summary>
    public Difficulty Difficulty { get; set; } = Difficulty.Normal;

    /// <summary>The level EXP stopped at under the run's level cap (plan 13 · V3); 0 for none, as a file without it.</summary>
    public int RunLevelCap { get; set; }

    /// <summary>A crossed region's EXP, half as much again (plan 18 · W4b-3); off, as a file without it.</summary>
    public bool CrossedExp { get; set; }

    /// <summary>The run's "No later mechanics" (plan 06 · R30): both sides were refused them, so the trainers chose otherwise; off, as a file without it.</summary>
    public bool NoLaterMechanics { get; set; }
    public bool KeyStone { get; set; }
    public bool ZRing { get; set; }
    public bool DynamaxBand { get; set; }
    public bool MegaMaxBand { get; set; }
    public bool TeraOrb { get; set; }

    /// <summary>The tales the player could tell, with the Book of Tales (plan 46 · CP11); null, as a file without them, for none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<string>? Tales { get; set; }

    /// <summary>The winter masks the player held (plan 46 · CP13); null, as a file without them, for none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<string>? Masks { get; set; }

    /// <summary>A Battle Palace's battle and a Battle Arena's bouts (plan 14 · B9): both change how it goes. A file without them is neither.</summary>
    public bool Palace { get; set; }
    public int TurnLimit { get; set; }

    /// <summary>A staged battle's terms (docs/mechanics/rulings.md, "Staged battles"): all off, as a file without them.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool HideLevel { get; set; }
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool Untouchable { get; set; }
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool Passive { get; set; }
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public int EndAfterTurns { get; set; }

    /// <summary>A wary meeting's turns of watching and the turn it runs at (plan 46 · CP25b), 0 for none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public int WatchTurns { get; set; }
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public int FleeAfterTurns { get; set; }

    /// <summary>A battle between two players (plan 28 · I4), which may be given up; null, as a file without it, for every other.</summary>
    public bool? Link { get; set; }

    /// <summary>A friend chose for the partner's place (plan 13 · V20), whose answers are in the record; null, as a file without it, for the partner's own mind.</summary>
    public bool? FriendPartner { get; set; }

    public RecordedConditions Conditions { get; set; } = new();

    /// <summary>Where the battle's chance began (<see cref="BattleRecord.Seed"/>).</summary>
    public uint Seed { get; set; }

    /// <summary>Every answer given from outside, a list to each time the rules asked (<see cref="BattleRecord.Answers"/>).</summary>
    public List<List<RecordedChoice>> Answers { get; set; } = new();

    /// <summary>
    /// The moves taken in place of others while it was fought (<see cref="BattleRecord.Learned"/>): left out of a battle
    /// in which none was, and of a file from before they were kept, whose replaced moves play back as never replaced.
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<RecordedLearning>? Learned { get; set; }

    /// <summary>How it ended, and after how many turns: what a list of recorded battles shows (plan 08 · P11).</summary>
    public BattleResult Result { get; set; }
    public int Turns { get; set; }

    /// <summary>
    /// The film a take of the studio was shot for (plan 42 · PS4), by its id; null for every other battle. A take's foe
    /// chooses by the film's moves turn by turn and its chance has the film's fixed rolls, which <see cref="ToSetup"/>
    /// takes from the film, and a file whose film the data lacks is refused (<see cref="ReplayRefusal.NoSuchFilm"/>).
    /// </summary>
    public string? StudioFilm { get; set; }

    /// <summary>The lines the player chose in the take, in order: what the premiere's director picks again.</summary>
    public List<string>? StudioPicks { get; set; }

    // ------------------------------------------------------------------ taking it

    /// <summary>
    /// A battle as its rules are about to begin it: the setup the core is handed, before it has changed anything. The
    /// rules are those the core will fight by (the setup's, or the game's in force).
    /// </summary>
    public static BattleRecordFile Opening(CoreSetup setup)
    {
        var rules = setup.Rules ?? Ruleset.Current;
        var first = setup.Trainers.Count > 0 && setup.FirstTrainerPokemon != null
            ? setup.Trainers[0].Party.Members.IndexOf(setup.FirstTrainerPokemon) : -1;
        var conditions = setup.Conditions;
        return new BattleRecordFile
        {
            DataVersion = GameDataFiles.Version,
            Rules = rules.Preset,
            Format = setup.Format,
            Kind = setup.Kind,
            PlayerName = setup.PlayerName,
            Player = setup.PlayerParty.Members.Select(RecordedPokemon.Of).ToList(),
            Wild = setup.WildPokemon.Select(RecordedPokemon.Of).ToList(),
            Trainers = setup.Trainers.Select(RecordedTrainer.Of).ToList(),
            FirstTrainerIndex = first,
            Partner = setup.Partner == null ? null : RecordedTrainer.Of(setup.Partner),
            CannotFlee = setup.CannotFlee,
            FirstBattle = setup.FirstBattle,
            SpecialBalls = setup.SpecialBalls,
            EmeraldSafari = setup.EmeraldSafari,
            Frontier = setup.Frontier,
            NoRewards = setup.NoRewards,
            NoBattleItems = setup.NoBattleItems,
            OffersSwitch = setup.OffersSwitch,
            MegaMaxDen = setup.MegaMaxDen,
            Reclaimer = setup.Reclaimer,
            RaidStars = setup.Raid?.Stars ?? 0,
            RaidAllies = setup.Raid?.Allies.Select(RecordedTrainer.Of).ToList(),
            RaidCannotFail = setup.Raid?.CannotFail == true ? true : null,
            RaidTera = setup.Raid?.Tera?.Name,
            Difficulty = setup.Difficulty,
            RunLevelCap = setup.RunLevelCap,
            CrossedExp = setup.CrossedExp,
            NoLaterMechanics = setup.Restrictions?.NoLaterMechanics == true,
            KeyStone = setup.KeyStone,
            ZRing = setup.ZRing,
            DynamaxBand = setup.DynamaxBand,
            MegaMaxBand = setup.MegaMaxBand,
            TeraOrb = setup.TeraOrb,
            Tales = setup.Tales?.ToList(),
            Masks = setup.Masks?.ToList(),
            Palace = setup.Palace,
            TurnLimit = setup.TurnLimit,
            HideLevel = setup.HideLevel,
            Untouchable = setup.Untouchable,
            Passive = setup.Passive,
            EndAfterTurns = setup.EndAfterTurns,
            WatchTurns = setup.WatchTurns,
            FleeAfterTurns = setup.FleeAfterTurns,
            Link = setup.Link ? true : null,
            FriendPartner = setup.Partner != null && setup.PartnerController == null ? true : null,
            Conditions = new RecordedConditions
            {
                Terrain = conditions.Terrain,
                Night = conditions.Night,
                Weather = conditions.Weather,
                TrickRoom = conditions.TrickRoom,
                Badges = conditions.Badges,
                Money = conditions.Money,
                Player = conditions.Player,
                Inverse = conditions.Inverse,
                Fishing = conditions.Fishing,
                OnlyBall = conditions.OnlyBall,
                CatchCeiling = conditions.CatchCeiling > 0 ? conditions.CatchCeiling : null,
                Surprised = conditions.Surprised,
                InTheAir = conditions.InTheAir,
                Styles = conditions.Styles,
                TotemAura = conditions.TotemAura,
                // The only species a battle asks about having caught is a wild one's (the Repeat Ball): those it opens
                // with, and in an SOS battle every ally a call can bring (docs/bug-hunt-2026-12-05.md, 2.11)
                Caught = WildSpeciesOf(setup).Where(conditions.HasCaught).Select(s => s.DexNumber).Distinct().ToList(),
                // What a critical capture reads, and the charms a battle reads (plan 40 · GE5)
                Champion = conditions.Champion,
                CaughtSpecies = conditions.CaughtSpecies,
                CatchingCharm = conditions.CatchingCharm,
                ExpCharm = conditions.ExpCharm,
                // The powers in force as it began (plan 36 · TR7)
                Powers = conditions.Powers is { IsEmpty: false } powers ? powers : null
            }
        };
    }

    /// <summary>
    /// Every species a battle can bring out on the wild side: those it opens with, and in an SOS battle (plan 14 · B5)
    /// every species a call can bring, an ally's own calls included (<see cref="SosAllies.Candidates"/> at any level, the
    /// file's pairs among them) and the ally a totem's aura names. More than the battle meets is harmless: the record
    /// keeps only those the player had caught, which is all a Repeat Ball asks.
    /// </summary>
    private static IEnumerable<PokemonSpecies> WildSpeciesOf(CoreSetup setup)
    {
        var met = setup.WildPokemon.Select(p => p.Species).ToList();
        if (setup.Format != BattleFormat.Sos) return met;
        if (setup.Conditions.TotemAura?.Ally is { } named && PokemonDatabase.Get(named) is { } totemsAlly) met.Add(totemsAlly);
        var seen = new HashSet<string>();
        var found = new List<PokemonSpecies>();
        var waiting = new Queue<PokemonSpecies>(met);
        while (waiting.TryDequeue(out var species))
        {
            if (!seen.Add(species.Name)) continue;
            found.Add(species);
            foreach (var (ally, _) in SosAllies.Candidates(species, int.MaxValue)) waiting.Enqueue(ally);
        }
        return found;
    }

    /// <summary>
    /// The opening with what the battle came to: its record, its end and the day. Null when the battle's chance was
    /// no <see cref="BattleRandom"/> (a test's own generator): nothing else comes out the same again.
    /// </summary>
    public BattleRecordFile? Closing(BattleCore core, DateTime day)
    {
        if (core.Record is not { } record) return null;
        var file = (BattleRecordFile)MemberwiseClone();
        file.Seed = record.Seed;
        file.Answers = record.Answers.Select(turn => turn.Select(RecordedChoice.Of).ToList()).ToList();
        file.Learned = record.Learned?.Select(l => new RecordedLearning { Wanted = l.Wanted, Slot = l.Slot }).ToList();
        file.Result = core.Result;
        file.Turns = core.Turn;
        file.Day = day.Date;
        return file;
    }

    /// <summary>The record the rules replay: the seed and the answers, with the two flags a record keeps.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public BattleRecord Record => new(Seed, Answers.Select(turn => (IReadOnlyList<BattleChoice>)turn.Select(c => c.ToChoice()).ToList()).ToList(),
        Conditions.Inverse, OffersSwitch, Difficulty, RunLevelCap, CrossedExp: CrossedExp, NoLaterMechanics: NoLaterMechanics, FriendPartner: FriendPartner == true, InTheAir: Conditions.InTheAir, Reclaimer: Reclaimer, Styles: Conditions.Styles,
        Learned: Learned?.Select(l => new LearnedMove(l.Wanted, l.Slot)).ToList());

    /// <summary>Whom the battle was against: the first trainer's class and name, or the first wild Pokémon's species.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public string Foe => Trainers.Count > 0 ? Trainer.ClassName(Trainers[0].TrainerClass) + " " + Trainers[0].Name
        : Wild.Count > 0 ? Wild[0].Pokemon.SpeciesName : "";

    // ------------------------------------------------------------------ fighting it again

    /// <summary>
    /// What the rules start from, rebuilt from the file: new Pokémon, new trainers, a generator of the record's seed,
    /// the trainers' own minds and the player's choices left to the record.
    /// </summary>
    public CoreSetup ToSetup()
    {
        var rules = Ruleset.Of(Rules);
        var party = new Party();
        foreach (var p in Player) party.Add(p.ToPokemon(rules));
        var trainers = Trainers.Select(t => t.ToTrainer(rules)).ToList();
        Pokemon? first = trainers.Count > 0 && FirstTrainerIndex >= 0 && FirstTrainerIndex < trainers[0].Party.Count
            ? trainers[0].Party.Members[FirstTrainerIndex] : null;
        var caught = Conditions.Caught.ToHashSet();
        // A take of the studio fights on the film's own chance and its foe's moves (plan 42 · PS4)
        var film = StudioFilm is { } filmId ? StudioFilms.Get(filmId) : null;
        return new CoreSetup
        {
            PlayerParty = party,
            WildPokemon = Wild.Select(p => p.ToPokemon(rules)).ToList(),
            Trainers = trainers,
            FirstTrainerPokemon = first,
            Format = Format,
            Random = film != null ? Puzzles.Random(film.Battle) : new BattleRandom(Seed),
            Rules = rules,
            Conditions = new BattleConditions
            {
                Terrain = Conditions.Terrain,
                Night = Conditions.Night,
                HasCaught = species => caught.Contains(species.DexNumber),
                Weather = Conditions.Weather,
                TrickRoom = Conditions.TrickRoom,
                Badges = Conditions.Badges,
                Money = Conditions.Money,
                Player = Conditions.Player,
                Inverse = Conditions.Inverse,
                Fishing = Conditions.Fishing,
                OnlyBall = Conditions.OnlyBall,
                CatchCeiling = Conditions.CatchCeiling ?? 0,
                Surprised = Conditions.Surprised,
                InTheAir = Conditions.InTheAir,
                Styles = Conditions.Styles,
                TotemAura = Conditions.TotemAura,
                Champion = Conditions.Champion,
                CaughtSpecies = Conditions.CaughtSpecies,
                CatchingCharm = Conditions.CatchingCharm,
                ExpCharm = Conditions.ExpCharm,
                Powers = Conditions.Powers
            },
            PlayerName = PlayerName,
            PlayerController = null,
            // A link battle's other side was a player too, whose answers are in the record (plan 28 · I5)
            EnemyController = Link == true ? null : film != null ? new PuzzleFoe(film.Battle.FoeMoves) : TrainerAi.Instance,
            // And a friend's at the partner's place (plan 13 · V20)
            PartnerController = FriendPartner == true ? null : TrainerAi.Instance,
            Kind = Kind,
            Partner = Partner?.ToTrainer(rules),
            CannotFlee = CannotFlee,
            FirstBattle = FirstBattle,
            SpecialBalls = SpecialBalls,
            EmeraldSafari = EmeraldSafari,
            Frontier = Frontier,
            NoRewards = NoRewards,
            NoBattleItems = NoBattleItems,
            OffersSwitch = OffersSwitch,
            MegaMaxDen = MegaMaxDen,
            Reclaimer = Reclaimer,
            Raid = RaidStars > 0 ? new RaidTerms(RaidStars, (RaidAllies ?? new()).Select(t => t.ToTrainer(rules)).ToList(), RaidCannotFail == true, Tera: TeraType.Parse(RaidTera)) : null,
            Difficulty = Difficulty,
            RunLevelCap = RunLevelCap,
            CrossedExp = CrossedExp,
            Restrictions = NoLaterMechanics ? new RunTerms(NoLaterMechanics: true) : null,
            KeyStone = KeyStone,
            ZRing = ZRing,
            DynamaxBand = DynamaxBand,
            MegaMaxBand = MegaMaxBand,
            TeraOrb = TeraOrb,
            Tales = Tales,
            Masks = Masks,
            Palace = Palace,
            TurnLimit = TurnLimit,
            HideLevel = HideLevel,
            Untouchable = Untouchable,
            Passive = Passive,
            EndAfterTurns = EndAfterTurns,
            WatchTurns = WatchTurns,
            FleeAfterTurns = FleeAfterTurns,
            Link = Link == true
        };
    }

    /// <summary>
    /// Fights the battle again with no screen, from the file alone, to its end: the same log, line for line, and the
    /// same <see cref="BattleResult"/>. The game's own rules must be the ones in force when it was fought (a species'
    /// values are swapped in place by <see cref="Ruleset.Use"/>), which a game that plays it is.
    /// </summary>
    public BattleCore Replay()
    {
        if (Live != null) return ReplayTheClock();
        var core = new BattleCore(ToSetup());
        core.Replay(Record);
        return core;
    }

    // ------------------------------------------------------------------ its text and its file

    public string Serialize() => GameDataFiles.Serialize(this);

    /// <summary>
    /// Reads a file's text: the file, or why it is refused. A file of another shape, or written under data other than
    /// <paramref name="dataVersion"/> (left out, the game's own, <see cref="GameDataFiles.Version"/>), is refused rather
    /// than played wrong.
    /// </summary>
    public static RecordFileReading Read(string text, string? dataVersion = null)
    {
        BattleRecordFile? file;
        try
        {
            file = JsonSerializer.Deserialize<BattleRecordFile>(text, GameDataFiles.Json);
        }
        catch (JsonException)
        {
            return new RecordFileReading(null, ReplayRefusal.Damaged);
        }
        if (file == null) return new RecordFileReading(null, ReplayRefusal.Damaged);
        var refused = Refusal(file, dataVersion);
        return new RecordFileReading(refused == ReplayRefusal.None ? file : null, refused);
    }

    /// <summary>Why a recording read from a file's text is not played, if it isn't (a film's own is held to the same, plan 43 · LF10).</summary>
    public static ReplayRefusal Refusal(BattleRecordFile file, string? dataVersion = null)
    {
        if (file.Player == null || file.Wild == null || file.Player.Count == 0 && file.Wild.Count == 0) return ReplayRefusal.Damaged;
        if (file.FileVersion > LiveFileVersion || file.FileVersion < 1) return ReplayRefusal.OtherFileVersion;
        if (file.DataVersion != (dataVersion ?? GameDataFiles.Version)) return ReplayRefusal.OtherDataVersion;
        if (file.StudioFilm is { } film && StudioFilms.Get(film) == null) return ReplayRefusal.NoSuchFilm;
        return LiveRefusal(file);
    }

    /// <summary>Reads a file from the disk (<see cref="Read(string, string?)"/>); one that can't be opened is damaged.</summary>
    public static RecordFileReading ReadFile(string path)
    {
        try
        {
            return Read(File.ReadAllText(path));
        }
        catch (IOException)
        {
            return new RecordFileReading(null, ReplayRefusal.Damaged);
        }
        catch (UnauthorizedAccessException)
        {
            return new RecordFileReading(null, ReplayRefusal.Damaged);
        }
    }

    /// <summary>What a list of recorded battles says of a file it won't play (plan 08 · P11).</summary>
    public static string Notice(ReplayRefusal refused) => refused switch
    {
        ReplayRefusal.OtherDataVersion => Text.Of("engine.recordBattle.otherVersion"),
        ReplayRefusal.OtherFileVersion => Text.Of("engine.recordBattle.otherFile"),
        ReplayRefusal.Damaged => Text.Of("engine.recordBattle.damaged"),
        ReplayRefusal.NoSuchFilm => Text.Of("engine.recordBattle.noSuchFilm"),
        _ => ""
    };

    /// <summary>
    /// The file's name in its folder, by the day and the foe (<c>20261020-YoungsterTristan</c>), with a number after it
    /// where that name is taken.
    /// </summary>
    public static string NameFor(DateTime day, string foe, Func<string, bool> taken)
    {
        string who = Trainer.KeyOf(foe);
        if (who.Length == 0) who = nameof(Battle);
        string stem = $"{day:yyyyMMdd}-{who}";
        string name = $"{stem}.{Extension}";
        for (int n = 2; taken(name); n++) name = $"{stem}-{n}.{Extension}";
        return name;
    }

    /// <summary>
    /// Writes the file into a folder (the game's is <see cref="SavePaths.Replays"/>), made if it isn't there; returns
    /// where. Written beside itself first and moved into place, so a file cut short is never left under its name.
    /// </summary>
    public string WriteTo(string folder)
    {
        Directory.CreateDirectory(folder);
        string name = NameFor(Day ?? DateTime.MinValue, Foe, n => File.Exists(Path.Combine(folder, n)));
        string path = Path.Combine(folder, name);
        string temporary = SaveManager.TempOf(path);
        File.WriteAllText(temporary, Serialize());
        File.Move(temporary, path, overwrite: true);
        return path;
    }
}

/// <summary>A Pokémon of a recorded battle as it went in: what a save keeps of it, and the two counters a save doesn't.</summary>
public sealed class RecordedPokemon
{
    public SavedPokemonData Pokemon { get; set; } = new();

    /// <summary>The turns of sleep it has left, which a battle goes on counting (<see cref="Models.Pokemon.SleepTurns"/>).</summary>
    public int SleepTurns { get; set; }

    /// <summary>How far a bad poisoning has gone (<see cref="Models.Pokemon.ToxicCounter"/>).</summary>
    public int ToxicCounter { get; set; }

    public static RecordedPokemon Of(Pokemon p) => new()
    {
        Pokemon = SavedPokemonData.FromPokemon(p),
        SleepTurns = p.SleepTurns,
        ToxicCounter = p.ToxicCounter
    };

    public Pokemon ToPokemon(Ruleset rules)
    {
        var p = Pokemon.ToPokemon(rules);
        p.SleepTurns = SleepTurns;
        p.ToxicCounter = ToxicCounter;
        return p;
    }
}

/// <summary>A trainer of a recorded battle: who they are, how they think, what they carry and their team as it went in.</summary>
public sealed class RecordedTrainer
{
    public string Id { get; set; } = "";
    public string Name { get; set; } = "";
    public string TrainerClass { get; set; } = "";
    public int PrizeMoney { get; set; }
    public bool DoubleBattle { get; set; }
    public AiFlags Ai { get; set; }
    public List<string> Items { get; set; } = new();
    public bool KeyStone { get; set; }
    public bool ZRing { get; set; }
    public bool DynamaxBand { get; set; }
    public bool MegaMaxBand { get; set; }
    public bool TeraOrb { get; set; }

    /// <summary>The tales the trainer could tell (plan 46 · CP11); null, as a file without them, for none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<string>? Tales { get; set; }

    /// <summary>The winter masks the trainer held (plan 46 · CP13); null, as a file without them, for none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<string>? Masks { get; set; }

    /// <summary>The look the person who carries them is drawn in, for a replay's screen; the rules never read it.</summary>
    public string? Look { get; set; }

    public List<RecordedPokemon> Party { get; set; } = new();

    public static RecordedTrainer Of(Trainer t) => new()
    {
        Id = t.Id,
        Name = t.Name,
        TrainerClass = t.TrainerClass,
        PrizeMoney = t.PrizeMoney,
        DoubleBattle = t.DoubleBattle,
        Ai = t.Ai,
        Items = t.Items.ToList(),
        KeyStone = t.KeyStone,
        ZRing = t.ZRing,
        DynamaxBand = t.DynamaxBand,
        MegaMaxBand = t.MegaMaxBand,
        TeraOrb = t.TeraOrb,
        Tales = t.Tales?.ToList(),
        Masks = t.Masks?.ToList(),
        Look = t.Look,
        Party = t.Party.Members.Select(RecordedPokemon.Of).ToList()
    };

    public Trainer ToTrainer(Ruleset rules)
    {
        var trainer = new Trainer
        {
            Id = Id,
            Name = Name,
            TrainerClass = TrainerClass,
            PrizeMoney = PrizeMoney,
            DoubleBattle = DoubleBattle,
            Ai = Ai,
            Items = Items.ToList(),
            KeyStone = KeyStone,
            ZRing = ZRing,
            DynamaxBand = DynamaxBand,
            MegaMaxBand = MegaMaxBand,
            TeraOrb = TeraOrb,
            Tales = Tales?.ToList(),
            Masks = Masks?.ToList(),
            Look = Look
        };
        foreach (var p in Party) trainer.Party.Add(p.ToPokemon(rules));
        return trainer;
    }
}

/// <summary>What a recorded battle's rules knew of the world outside it (<see cref="BattleConditions"/>, as plain data).</summary>
public sealed class RecordedConditions
{
    public BattleTerrain Terrain { get; set; }
    public bool Night { get; set; }
    public BattleWeather Weather { get; set; }
    public bool TrickRoom { get; set; }
    public int Badges { get; set; }
    public int Money { get; set; }
    public TrainerMark? Player { get; set; }
    public bool Inverse { get; set; }
    public bool Fishing { get; set; }
    public string? OnlyBall { get; set; }

    /// <summary>The highest level a wild Pokémon could be caught at (plan 33 · GL2); a file without it, any.</summary>
    public int? CatchCeiling { get; set; }

    /// <summary>The wild Pokémon was met from behind (plan 10 · F5).</summary>
    public bool Surprised { get; set; }

    /// <summary>A sky battle (plan 14 · B2): who may take part and which moves may be used. A file without it was fought on the ground.</summary>
    public bool InTheAir { get; set; }

    /// <summary>A battle of Hisui's (plan 23 · Z19): the battle styles were offered. A file without it offered none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool Styles { get; set; }

    /// <summary>A trial's totem battle (plan 23 · Z6): the aura the totem took. A file without it was no totem's.</summary>
    public TotemAura? TotemAura { get; set; }

    /// <summary>The wild species met that the player had caught before, by their National Pokédex numbers (the Repeat Ball).</summary>
    public List<int> Caught { get; set; } = new();

    /// <summary>The player was a Champion, whom every Pokémon obeys (the ruling of 2026-12-22). A file without it is of a battle fought by the Badges alone.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public bool Champion { get; set; }

    /// <summary>How many species the player had caught (plan 40 · GE5), which a critical capture's chance is read by; a file without it, none.</summary>
    public int CaughtSpecies { get; set; }

    /// <summary>The Catching Charm and the Exp. Charm were in the bag (plan 40 · GE5); a file without them, neither.</summary>
    public bool CatchingCharm { get; set; }
    public bool ExpCharm { get; set; }

    /// <summary>The powers in force as the battle began (plan 36 · TR7); a file without them, none.</summary>
    public Models.PowerSet? Powers { get; set; }
}

/// <summary>An answer of a recorded battle (<see cref="BattleChoice"/>, as plain data).</summary>
/// <summary>A move taken in place of another, as a recorded battle's file keeps it (<see cref="LearnedMove"/>).</summary>
public sealed class RecordedLearning
{
    public int Wanted { get; set; }
    public int Slot { get; set; }
}

public sealed class RecordedChoice
{
    public BattleSide Side { get; set; }
    public int Slot { get; set; }
    public ChoiceKind Kind { get; set; }
    public int Move { get; set; } = -1;
    public BattleSide? TargetSide { get; set; }
    public int TargetSlot { get; set; }
    public int SwitchTo { get; set; } = -1;
    public string? Item { get; set; }
    public bool Mega { get; set; }
    public bool ZMove { get; set; }
    public bool UltraBurst { get; set; }
    public bool Dynamax { get; set; }
    public bool Terastallize { get; set; }

    /// <summary>The tale told with the move (plan 46 · CP11); null in every other answer.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? Tale { get; set; }

    /// <summary>The winter mask put on with the move (plan 46 · CP13); null in every other answer.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? Mask { get; set; }

    /// <summary>The style the move was used in (plan 23 · Z19); none in every other answer.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingDefault)]
    public MoveStyle Style { get; set; }

    /// <summary>A rotation battle's turn of the turntable with the move (plan 14 · B7); 0 in every other answer.</summary>
    public int Rotation { get; set; }

    public static RecordedChoice Of(BattleChoice c) => new()
    {
        Side = c.Who.Side,
        Slot = c.Who.Slot,
        Kind = c.Kind,
        Move = c.Move,
        TargetSide = c.Target?.Side,
        TargetSlot = c.Target?.Slot ?? 0,
        SwitchTo = c.SwitchTo,
        Item = c.Item,
        Mega = c.Mega,
        ZMove = c.ZMove,
        UltraBurst = c.UltraBurst,
        Dynamax = c.Dynamax,
        Terastallize = c.Terastallize,
        Tale = c.Tale,
        Mask = c.Mask,
        Style = c.Style,
        Rotation = c.Rotation
    };

    public BattleChoice ToChoice() => new(new Place(Side, Slot), Kind)
    {
        Move = Move,
        Target = TargetSide is { } side ? new Place(side, TargetSlot) : null,
        SwitchTo = SwitchTo,
        Item = Item,
        Mega = Mega,
        ZMove = ZMove,
        UltraBurst = UltraBurst,
        Dynamax = Dynamax,
        Terastallize = Terastallize,
        Tale = Tale,
        Mask = Mask,
        Style = Style,
        Rotation = Rotation
    };
}
