using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using PokemonPlatinumEngine.Battle.Sim;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;

namespace PokemonPlatinumEngine.Models;

/// <summary>What a turn of a recorded battle holds that a film might want (plan 43 · LF10; <see cref="Highlights"/>).</summary>
[Flags]
public enum FilmMoments
{
    None = 0,
    /// <summary>A Pokémon fainted.</summary>
    KnockOut = 1,
    /// <summary>A hit was critical.</summary>
    CriticalHit = 2,
    /// <summary>A hit was super effective.</summary>
    SuperEffective = 4,
    /// <summary>A Mega Evolution, a Z-Move, an Ultra Burst, a Dynamax or a Terastallization.</summary>
    Power = 8,
    /// <summary>A trainer spoke of their last Pokémon as it came out.</summary>
    LastPokemon = 16,
    /// <summary>A Pokémon was caught.</summary>
    Catch = 32,
    /// <summary>The battle ended.</summary>
    Finish = 64
}

/// <summary>A turn of a recorded battle that holds a moment: its turn as the rules count them (the first is 0) and what it holds.</summary>
public sealed record Highlight(int Turn, FilmMoments Moments);

/// <summary>
/// A recorded battle fought again with no screen, turn by turn (plan 43 · LF10). <b>One rule says which turn anything
/// belongs to</b>, and the film's player goes by it too (<c>BattleEngine.Film.cs</c>): what an answer of the record works
/// out belongs to the turn the rules counted <i>before</i> they were given it. What the battle says before the first
/// answer is the opening, turn <see cref="Opening"/>.
/// </summary>
public static class Highlights
{
    /// <summary>The turn of what the rules work out before the first answer.</summary>
    public const int Opening = -1;

    /// <summary>
    /// The turns of a recording that hold its moments, in order. None for a record that doesn't fit its own battle (a
    /// battle changed outside the record, plan 08 · P10) or for a film studio's take (plan 42 · PS4), which has its own
    /// premiere, or for a battle in real time (plan 49), which has no turns to cut.
    /// </summary>
    public static IReadOnlyList<Highlight> Of(BattleRecordFile file)
    {
        if (file.StudioFilm != null || file.Live != null) return Array.Empty<Highlight>();
        var turns = new SortedDictionary<int, FilmMoments>();
        try
        {
            foreach (var (turn, events) in Turns(file))
            {
                var moments = FilmMoments.None;
                foreach (var e in events) moments |= MomentsOf(e);
                if (turn == Opening || moments == FilmMoments.None) continue;
                turns[turn] = turns.GetValueOrDefault(turn) | moments;
            }
        }
        catch (Exception e) when (e is ArgumentException or InvalidOperationException)
        {
            return Array.Empty<Highlight>();
        }
        return turns.Select(t => new Highlight(t.Key, t.Value)).ToList();
    }

    /// <summary>
    /// The log of a recording as it is fought again, a piece to the opening and to each answer, each with its turn. It
    /// builds the battle's own Pokémon (<see cref="BattleRecordFile.ToSetup"/>): nothing of the game is touched.
    /// </summary>
    public static IEnumerable<(int Turn, IReadOnlyList<BattleEvent> Events)> Turns(BattleRecordFile file)
    {
        var core = new BattleCore(file.ToSetup());
        core.Start();
        yield return (Opening, core.TakeLog());
        foreach (var answered in file.Record.Answers)
        {
            int turn = core.Turn;
            core.Submit(answered);
            yield return (turn, core.TakeLog());
        }
    }

    /// <summary>What an event holds, with what a line shows as it appears and what lands after it.</summary>
    public static FilmMoments MomentsOf(BattleEvent happening) => happening switch
    {
        Said said => said.Shows.Concat(said.OnImpact).Aggregate(IsCriticalLine(said.Text) ? FilmMoments.CriticalHit : FilmMoments.None,
            (held, e) => held | MomentsOf(e)),
        Fainted => FilmMoments.KnockOut,
        HitSounded { SuperEffective: true } => FilmMoments.SuperEffective,
        MegaEvolved or ZPowerUsed or UltraBursted or Dynamaxed or Terastallized => FilmMoments.Power,
        TrainerReacts { Cue: TrainerCue.LastPokemon } => FilmMoments.LastPokemon,
        Caught => FilmMoments.Catch,
        Ended => FilmMoments.Finish,
        _ => FilmMoments.None
    };

    // The rules tell of a critical hit only in words: the line, or the line that names whom it landed on
    private static bool IsCriticalLine(string line)
    {
        if (line == Text.Of("battle.aCriticalHit")) return true;
        string[] around = Text.Of("battle.aCriticalHitOn", ("target", "\u0001")).Split('\u0001');
        return around.Length == 2 && line.Length > around[0].Length + around[1].Length
            && line.StartsWith(around[0], StringComparison.Ordinal) && line.EndsWith(around[1], StringComparison.Ordinal);
    }
}

/// <summary>A cut of a film: the turn of the recording it plays, and its caption of two words, by their keys (<see cref="PhraseGroups"/>).</summary>
public sealed class FilmCut
{
    public int Turn { get; set; }

    /// <summary>The caption's words by key (<c>feelings:happy</c>), never as shown, so it reads in the language of the moment; null for none.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public List<string>? Caption { get; set; }
}

/// <summary>Reading a film's file came to: the film, or why there is none.</summary>
public sealed record FilmReading(Film? Film, ReplayRefusal Refused);

/// <summary>
/// A film cut from a recorded battle (plan 43 · LF10; rulings, "The film desk"): a title, a song heard, up to
/// <see cref="MaxCuts"/> turns with their captions, and <b>the recording itself</b>, so a film outlives the recording it
/// was cut from. It is watched as a recorded battle is, the cuts at their pace and the rest unseen
/// (<c>BattleEngine.ForFilm</c>); it changes nothing of the game. GPU-free; its files are the player's own, in
/// <c>films</c> beside the saves (<see cref="SavePaths.Films"/>).
/// </summary>
public sealed class Film
{
    /// <summary>The shape of the file this game writes; a later one is refused.</summary>
    public const int CurrentFileVersion = 1;

    /// <summary>The most cuts a film has.</summary>
    public const int MaxCuts = 6;

    /// <summary>The most letters its title has.</summary>
    public const int TitleLength = 16;

    public int FileVersion { get; set; } = CurrentFileVersion;

    public string Title { get; set; } = "";

    /// <summary>The song that plays over it, by its id; null for the battle's own music.</summary>
    public string? Song { get; set; }

    /// <summary>The cuts, in the battle's own order.</summary>
    public List<FilmCut> Cuts { get; set; } = new();

    /// <summary>The day it was cut on.</summary>
    public DateTime? Made { get; set; }

    /// <summary>The recording it is cut from, whole.</summary>
    public BattleRecordFile Battle { get; set; } = new();

    public string Serialize() => GameDataFiles.Serialize(this);

    /// <summary>
    /// Reads a film's text: the film, or why it is refused. Its recording is held to what a recording is held to
    /// (<see cref="BattleRecordFile.Refusal"/>), so a film of other data is refused as its recording would be.
    /// </summary>
    public static FilmReading Read(string text, string? dataVersion = null)
    {
        Film? film;
        try
        {
            film = JsonSerializer.Deserialize<Film>(text, GameDataFiles.Json);
        }
        catch (JsonException)
        {
            return new FilmReading(null, ReplayRefusal.Damaged);
        }
        if (film?.Battle == null || film.Title == null || film.Cuts == null) return new FilmReading(null, ReplayRefusal.Damaged);
        if (film.FileVersion > CurrentFileVersion || film.FileVersion < 1) return new FilmReading(null, ReplayRefusal.OtherFileVersion);
        var refused = BattleRecordFile.Refusal(film.Battle, dataVersion);
        if (refused != ReplayRefusal.None) return new FilmReading(null, refused);
        if (!film.CutsHold || film.Battle.StudioFilm != null || film.Battle.Live != null) return new FilmReading(null, ReplayRefusal.Damaged);
        return new FilmReading(film, ReplayRefusal.None);
    }

    /// <summary>One to <see cref="MaxCuts"/> cuts, each a turn later than the one before.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool CutsHold => Cuts.Count is >= 1 and <= MaxCuts && Cuts.All(c => c != null && c.Turn >= 0)
        && Cuts.Zip(Cuts.Skip(1)).All(pair => pair.First.Turn < pair.Second.Turn);

    public static FilmReading ReadFile(string path)
    {
        try
        {
            return Read(File.ReadAllText(path));
        }
        catch (IOException)
        {
            return new FilmReading(null, ReplayRefusal.Damaged);
        }
        catch (UnauthorizedAccessException)
        {
            return new FilmReading(null, ReplayRefusal.Damaged);
        }
    }

    /// <summary>
    /// Writes the film into a folder (the game's is <see cref="SavePaths.Films"/>), made if it isn't there, under a
    /// name no file there has; returns where. Written beside itself first and moved into place, over nothing.
    /// </summary>
    public string WriteTo(string folder)
    {
        Directory.CreateDirectory(folder);
        string name = BattleRecordFile.NameFor(Made ?? DateTime.MinValue, Title, n => File.Exists(Path.Combine(folder, n)));
        string path = Path.Combine(folder, name);
        string temporary = SaveManager.TempOf(path);
        File.WriteAllText(temporary, Serialize());
        File.Move(temporary, path, overwrite: false);
        return path;
    }
}
