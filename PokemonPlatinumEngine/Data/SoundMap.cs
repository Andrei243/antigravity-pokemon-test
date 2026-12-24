using System;
using System.Collections.Generic;
using System.Linq;

namespace PokemonPlatinumEngine.Data;

/// <summary>
/// <c>Data/audio/sound-map.json</c>: what music a trainer class brings, by our names for the classes. The eye
/// themes follow the original's table (<c>src/field_bgm.c</c>); the battle themes name the few opponents whose
/// battle has a theme of its own. Read once, with no audio device, so the director and the tests can ask it.
/// </summary>
public sealed class SoundMapFile
{
    public string Comment { get; set; } = "";

    /// <summary>Trainer class → the short name of an eye theme (<c>boy</c>, <c>girl</c>, <c>galactic</c>…).</summary>
    public Dictionary<string, string> EyeThemes { get; set; } = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>Trainer class → the short name of a battle theme (<c>gym</c>, <c>rival</c>, <c>galactic</c>…).</summary>
    public Dictionary<string, string> BattleThemes { get; set; } = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>
    /// Trainer class → the file of an eye song of a region's own folder (<c>eye_magma</c>), played in a region that has
    /// one in place of the class's eye theme (plan 21 · H4, part b: Emerald's two teams each have an eye song of their
    /// own); a region without the file plays the eye theme.
    /// </summary>
    public Dictionary<string, string> EyeSongs { get; set; } = new(StringComparer.OrdinalIgnoreCase);

    /// <summary>
    /// A trainer's id, or a stem ending in <c>*</c> → the files of a region's own folder that are their battle's song
    /// (<c>star_mela</c>, then <c>battle_star_rave</c>), the first there is played in that region in place of the
    /// class's battle theme (2026-12-24: Paldea's great battles, whose fighters share their classes with others). A
    /// region with none of the files plays the class's theme.
    /// </summary>
    public Dictionary<string, List<string>> BattleSongs { get; set; } = new(StringComparer.OrdinalIgnoreCase);
}

public static class SoundMap
{
    public const string FileName = "audio/sound-map.json";

    private static readonly Lazy<SoundMapFile> file = new(() =>
    {
        var read = GameDataFiles.Load<SoundMapFile>(FileName, strict: true);
        return new SoundMapFile
        {
            Comment = read.Comment,
            EyeThemes = new Dictionary<string, string>(read.EyeThemes, StringComparer.OrdinalIgnoreCase),
            BattleThemes = new Dictionary<string, string>(read.BattleThemes, StringComparer.OrdinalIgnoreCase),
            EyeSongs = new Dictionary<string, string>(read.EyeSongs, StringComparer.OrdinalIgnoreCase),
            BattleSongs = new Dictionary<string, List<string>>(read.BattleSongs, StringComparer.OrdinalIgnoreCase)
        };
    });

    public static IReadOnlyDictionary<string, string> EyeThemes => file.Value.EyeThemes;
    public static IReadOnlyDictionary<string, string> BattleThemes => file.Value.BattleThemes;
    public static IReadOnlyDictionary<string, string> EyeSongs => file.Value.EyeSongs;
    public static IReadOnlyDictionary<string, List<string>> BattleSongs => file.Value.BattleSongs;

    /// <summary>The battle songs a trainer brings by their id, the first there is to be played: their own entry, or the longest stem their id begins with; empty for none.</summary>
    public static IReadOnlyList<string> BattleSongsOf(string? trainerId)
    {
        if (string.IsNullOrEmpty(trainerId)) return Array.Empty<string>();
        if (BattleSongs.TryGetValue(trainerId, out var own)) return own;
        return BattleSongs.Where(s => s.Key.EndsWith('*') && trainerId.StartsWith(s.Key[..^1], StringComparison.OrdinalIgnoreCase))
            .OrderByDescending(s => s.Key.Length).Select(s => s.Value).FirstOrDefault() ?? (IReadOnlyList<string>)Array.Empty<string>();
    }
}
