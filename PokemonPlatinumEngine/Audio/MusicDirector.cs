using System;
using System.Collections.Generic;
using System.Linq;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;

namespace PokemonPlatinumEngine.Audio;

/// <summary>
/// The music that isn't tied to a place: the title, riding, a trainer's eyes meeting the player's, battles,
/// victories and fanfares. The eye and battle roles follow Platinum's own set of themes
/// (<c>SEQ_EYE_BOY</c> … <c>SEQ_EYE_CHAMP</c>, <c>SEQ_BA_*</c>); a role without a song of its own falls back to a
/// more general one (<see cref="MusicDirector.Fallback"/>).
/// </summary>
public enum MusicRole
{
    Title,
    /// <summary>The new-game introduction: the professor's welcome.</summary>
    Introduction,
    /// <summary>The rival's own theme, for the scenes where he bursts in.</summary>
    Rival,
    /// <summary>The evolution scene.</summary>
    Evolution,
    Surf,
    Bicycle,
    EyeBoy,
    EyeGirl,
    EyeKid,
    EyeLady,
    EyeRich,
    EyeMountain,
    EyeFighter,
    EyeSport,
    EyeFun,
    EyeMystery,
    EyeSailor,
    EyeGalactic,
    EyeAce,
    EyeEliteFour,
    EyeChampion,
    BattleWild,
    BattleTrainer,
    BattleGymLeader,
    BattleRival,
    BattleGalactic,
    BattleGalacticBoss,
    BattleEliteFour,
    BattleChampion,
    BattleLegendary,
    VictoryWild,
    VictoryTrainer,
    VictoryGymLeader,
    /// <summary>After beating Team Galactic's grunts and commanders.</summary>
    VictoryGalactic,
    /// <summary>After beating the Galactic boss.</summary>
    VictoryGalacticBoss,
    VictoryEliteFour,
    VictoryChampion,
    FanfareHeal,
    FanfareItem,
    FanfareLevelUp,
    FanfarePokemon,
    FanfareEvolution,
    FanfareBadge,
    FanfareTM,
    FanfareKeyItem,
    /// <summary>A medal won (plan 13 · V9), with the options' MEDAL NOTICES row on.</summary>
    FanfareMedal,
    /// <summary>The World Tournament's hall, its battles and its wins (plan 14 · B11; songs of our own in <c>common/tournament</c>).</summary>
    Tournament, BattleTournament, VictoryTournament,
    /// <summary>A battle against Lockwork's agents and admins (plan 44 · SD3; a clipped march of our own in <c>common</c>, Team Galactic's while it is missing).</summary>
    BattleLockwork,
    /// <summary>The title's menu, once a button has opened it: the opening's song (<see cref="Title"/>) is the film's.</summary>
    TitleMenu
}

/// <summary>
/// Decides what plays, without touching the audio device. Areas name their theme in their map file; roles are
/// looked up first in the current region's folder, then in <c>common</c>, then through a more general role (a gym
/// leader without a theme of its own gets the trainer battle theme). What a trainer class brings (its eye theme,
/// and a battle theme of its own for the few that have one) is the sound map, <c>Data/audio/sound-map.json</c>.
/// </summary>
public static class MusicDirector
{
    public const string Common = "common";

    /// <summary>The eye themes by the short names the sound map uses.</summary>
    public static readonly IReadOnlyDictionary<string, MusicRole> EyeThemes = new Dictionary<string, MusicRole>(StringComparer.OrdinalIgnoreCase)
    {
        ["boy"] = MusicRole.EyeBoy,
        ["girl"] = MusicRole.EyeGirl,
        ["kid"] = MusicRole.EyeKid,
        ["lady"] = MusicRole.EyeLady,
        ["rich"] = MusicRole.EyeRich,
        ["mountain"] = MusicRole.EyeMountain,
        ["fighter"] = MusicRole.EyeFighter,
        ["sport"] = MusicRole.EyeSport,
        ["fun"] = MusicRole.EyeFun,
        ["mystery"] = MusicRole.EyeMystery,
        ["sailor"] = MusicRole.EyeSailor,
        ["galactic"] = MusicRole.EyeGalactic,
        ["ace"] = MusicRole.EyeAce,
        ["eliteFour"] = MusicRole.EyeEliteFour,
        ["champion"] = MusicRole.EyeChampion
    };

    /// <summary>The battle themes a trainer class can bring, by the short names the sound map uses.</summary>
    public static readonly IReadOnlyDictionary<string, MusicRole> BattleThemes = new Dictionary<string, MusicRole>(StringComparer.OrdinalIgnoreCase)
    {
        ["trainer"] = MusicRole.BattleTrainer,
        ["gym"] = MusicRole.BattleGymLeader,
        ["rival"] = MusicRole.BattleRival,
        ["galactic"] = MusicRole.BattleGalactic,
        ["galacticBoss"] = MusicRole.BattleGalacticBoss,
        ["eliteFour"] = MusicRole.BattleEliteFour,
        ["champion"] = MusicRole.BattleChampion,
        ["lockwork"] = MusicRole.BattleLockwork
    };

    /// <summary>The file name a role's song has in a region's folder.</summary>
    public static string FileName(MusicRole role) => role switch
    {
        MusicRole.Title => "title",
        MusicRole.Introduction => "intro",
        MusicRole.Rival => "rival",
        MusicRole.Evolution => "evolution",
        MusicRole.Surf => "surf",
        MusicRole.Bicycle => "bicycle",
        MusicRole.EyeBoy => "eye_boy",
        MusicRole.EyeGirl => "eye_girl",
        MusicRole.EyeKid => "eye_kid",
        MusicRole.EyeLady => "eye_lady",
        MusicRole.EyeRich => "eye_rich",
        MusicRole.EyeMountain => "eye_mountain",
        MusicRole.EyeFighter => "eye_fighter",
        MusicRole.EyeSport => "eye_sport",
        MusicRole.EyeFun => "eye_fun",
        MusicRole.EyeMystery => "eye_mystery",
        MusicRole.EyeSailor => "eye_sailor",
        MusicRole.EyeGalactic => "eye_galactic",
        MusicRole.EyeAce => "eye_ace",
        MusicRole.EyeEliteFour => "eye_elite_four",
        MusicRole.EyeChampion => "eye_champion",
        MusicRole.BattleWild => "battle_wild",
        MusicRole.BattleTrainer => "battle_trainer",
        MusicRole.BattleGymLeader => "battle_gym",
        MusicRole.BattleRival => "battle_rival",
        MusicRole.BattleGalactic => "battle_galactic",
        MusicRole.BattleGalacticBoss => "battle_galactic_boss",
        MusicRole.BattleEliteFour => "battle_elite_four",
        MusicRole.BattleChampion => "battle_champion",
        MusicRole.BattleLegendary => "battle_legendary",
        MusicRole.VictoryWild => "victory_wild",
        MusicRole.VictoryTrainer => "victory_trainer",
        MusicRole.VictoryGymLeader => "victory_gym",
        MusicRole.VictoryGalactic => "victory_galactic",
        MusicRole.VictoryGalacticBoss => "victory_galactic_boss",
        MusicRole.VictoryEliteFour => "victory_elite_four",
        MusicRole.VictoryChampion => "victory_champion",
        MusicRole.FanfareHeal => "fanfare_heal",
        MusicRole.FanfareItem => "fanfare_item",
        MusicRole.FanfareLevelUp => "fanfare_levelup",
        MusicRole.FanfarePokemon => "fanfare_pokemon",
        MusicRole.FanfareEvolution => "fanfare_evolution",
        MusicRole.FanfareBadge => "fanfare_badge",
        MusicRole.FanfareTM => "fanfare_tm",
        MusicRole.FanfareKeyItem => "fanfare_keyitem",
        MusicRole.FanfareMedal => "fanfare_medal",
        MusicRole.Tournament => "tournament/hall",
        MusicRole.BattleTournament => "tournament/battle",
        MusicRole.VictoryTournament => "tournament/victory",
        MusicRole.BattleLockwork => "battle_lockwork",
        MusicRole.TitleMenu => "title_menu",
        _ => throw new ArgumentOutOfRangeException(nameof(role))
    };

    /// <summary>The role to use when there is no song for this one anywhere.</summary>
    public static MusicRole? Fallback(MusicRole role) => role switch
    {
        // Riding: the place's own theme carries on (the engine plays it when the role resolves to nothing)
        MusicRole.EyeGirl or MusicRole.EyeKid or MusicRole.EyeMountain or MusicRole.EyeFighter or MusicRole.EyeSport
            or MusicRole.EyeFun or MusicRole.EyeMystery or MusicRole.EyeAce => MusicRole.EyeBoy,
        MusicRole.EyeLady or MusicRole.EyeRich => MusicRole.EyeGirl,
        MusicRole.EyeSailor => MusicRole.EyeMountain,
        MusicRole.EyeGalactic => MusicRole.EyeFighter,
        MusicRole.EyeEliteFour => MusicRole.EyeAce,
        MusicRole.EyeChampion => MusicRole.EyeEliteFour,
        MusicRole.BattleGymLeader or MusicRole.BattleRival or MusicRole.BattleGalactic => MusicRole.BattleTrainer,
        MusicRole.BattleGalacticBoss => MusicRole.BattleGalactic,
        MusicRole.BattleEliteFour => MusicRole.BattleGymLeader,
        MusicRole.BattleChampion => MusicRole.BattleEliteFour,
        MusicRole.BattleLegendary => MusicRole.BattleWild,
        MusicRole.VictoryGymLeader or MusicRole.VictoryGalactic => MusicRole.VictoryTrainer,
        MusicRole.VictoryGalacticBoss => MusicRole.VictoryGalactic,
        MusicRole.VictoryEliteFour => MusicRole.VictoryGymLeader,
        MusicRole.VictoryChampion => MusicRole.VictoryEliteFour,
        MusicRole.FanfareEvolution => MusicRole.FanfarePokemon,
        MusicRole.FanfareBadge or MusicRole.FanfareTM or MusicRole.FanfareKeyItem or MusicRole.FanfareMedal => MusicRole.FanfareItem,
        MusicRole.BattleTournament => MusicRole.BattleGymLeader,
        MusicRole.VictoryTournament => MusicRole.VictoryGymLeader,
        MusicRole.BattleLockwork => MusicRole.BattleGalactic,
        MusicRole.TitleMenu => MusicRole.Title,
        _ => null
    };

    /// <summary>
    /// The roles a region's original has no song of its own for and plays another of its own songs over, by region
    /// (plan 19 · K3; plan 19's design, "Music"): FireRed fights its rival, Team Rocket and Giovanni to the trainers'
    /// theme and the Elite Four to the Gym Leaders' (<c>GetBattleBGM</c> in <c>src/pokemon.c</c>), and wins over each
    /// to the same victories. Read by <see cref="Resolve"/> before <c>common</c>, so Sinnoh's songs never answer them.
    /// </summary>
    public static readonly IReadOnlyDictionary<string, IReadOnlyDictionary<MusicRole, MusicRole>> StandIns =
        new Dictionary<string, IReadOnlyDictionary<MusicRole, MusicRole>>(StringComparer.OrdinalIgnoreCase)
        {
            ["Kanto"] = new Dictionary<MusicRole, MusicRole>
            {
                [MusicRole.BattleRival] = MusicRole.BattleTrainer,
                [MusicRole.BattleGalactic] = MusicRole.BattleTrainer,
                [MusicRole.BattleGalacticBoss] = MusicRole.BattleTrainer,
                [MusicRole.BattleEliteFour] = MusicRole.BattleGymLeader,
                [MusicRole.VictoryGalactic] = MusicRole.VictoryTrainer,
                [MusicRole.VictoryGalacticBoss] = MusicRole.VictoryTrainer,
                [MusicRole.VictoryEliteFour] = MusicRole.VictoryGymLeader
            },
            // HeartGold wins over Team Rocket to the trainers' victory, and its boss's battle is the Rocket theme until
            // a later chapter of plan 20 brings his own (plan 20 · J4)
            ["Johto"] = new Dictionary<MusicRole, MusicRole>
            {
                [MusicRole.BattleGalacticBoss] = MusicRole.BattleGalactic,
                [MusicRole.VictoryGalactic] = MusicRole.VictoryTrainer,
                [MusicRole.VictoryGalacticBoss] = MusicRole.VictoryTrainer
            }
        };

    /// <summary>The role a region plays in place of this one, or null where it has its own or none is named.</summary>
    public static MusicRole? StandIn(string? region, MusicRole role) =>
        region != null && StandIns.TryGetValue(region, out var table) && table.TryGetValue(role, out var standIn) ? standIn : null;

    /// <summary>The song id for a role in a region, or null if nothing fits.</summary>
    public static string? Resolve(MusicRole role, string? region, Func<string, bool> exists)
    {
        for (MusicRole? r = role; r != null; r = Fallback(r.Value))
        {
            string file = FileName(r.Value);
            if (!string.IsNullOrEmpty(region))
            {
                string own = $"{region.ToLowerInvariant()}/{file}";
                if (exists(own)) return own;
                // A role the region's original plays another of its songs for (plan 19 · K3), before common's
                if (StandIn(region, r.Value) is { } standIn && exists($"{region.ToLowerInvariant()}/{FileName(standIn)}"))
                    return $"{region.ToLowerInvariant()}/{FileName(standIn)}";
            }
            string shared = $"{Common}/{file}";
            if (exists(shared)) return shared;
        }
        return null;
    }

    /// <summary>
    /// The song a region has for a scene that no role names (plan 19 · K8): <c>kanto/credits</c> for the credits,
    /// <c>kanto/hall_of_fame</c> for the Hall of Fame's ceremony. Null where the region has none, and the scene plays the
    /// role it always did (the title's theme under the credits, the Champion's victory under the ceremony).
    /// </summary>
    public static string? SceneSong(string? region, string name, Func<string, bool> exists)
    {
        if (string.IsNullOrEmpty(region)) return null;
        string own = $"{region.ToLowerInvariant()}/{name}";
        return exists(own) ? own : null;
    }

    /// <summary>The folder, in a region's music or <c>common</c>, of the legendary and mythical Pokémon's own battle themes.</summary>
    public const string LegendaryFolder = "legendary";

    /// <summary>
    /// The file name a species' own battle theme has in <see cref="LegendaryFolder"/>: its name in lower case, every
    /// run of other characters one underscore (<c>ho_oh</c>, <c>type_null</c>, <c>tapu_koko</c>).
    /// </summary>
    public static string LegendaryKey(string speciesName)
    {
        var key = new System.Text.StringBuilder();
        foreach (char c in speciesName.ToLowerInvariant())
        {
            if (char.IsAsciiLetterOrDigit(c)) key.Append(c);
            else if (key.Length > 0 && key[^1] != '_') key.Append('_');
        }
        return key.ToString().TrimEnd('_');
    }

    /// <summary>
    /// The battle theme for meeting a wild Pokémon. A legendary or mythical one brings its own (plan 05: every one has
    /// a theme of its own), looked for in the region's <c>legendary</c> folder before the shared one, and falling back
    /// to the legendary battle theme; anything else gets the wild battle theme. Its forms share it.
    /// </summary>
    public static string? WildBattleTheme(PokemonSpecies species, string? region, Func<string, bool> exists)
    {
        if (!species.Legendary && !species.Mythical) return Resolve(MusicRole.BattleWild, region, exists);
        string file = $"{LegendaryFolder}/{LegendaryKey(species.Name)}";
        if (!string.IsNullOrEmpty(region) && exists($"{region.ToLowerInvariant()}/{file}")) return $"{region.ToLowerInvariant()}/{file}";
        if (exists($"{Common}/{file}")) return $"{Common}/{file}";
        return Resolve(MusicRole.BattleLegendary, region, exists);
    }

    /// <summary>The theme that plays when a trainer of this class spots the player: the sound map's, or the boy's.</summary>
    public static MusicRole EyeRole(string? trainerClass)
    {
        if (trainerClass != null && SoundMap.EyeThemes.TryGetValue(trainerClass, out var theme) && EyeThemes.TryGetValue(theme, out var role))
            return role;
        return MusicRole.EyeBoy;
    }

    /// <summary>
    /// The song that plays when a trainer of this class spots the player in a region: the eye song of the region's own
    /// folder the sound map names for the class (<c>eyeSongs</c>, plan 21 · H4, part b: Team Magma's <c>eye_magma</c>),
    /// where the region has it, and otherwise the song of the class's eye theme (<see cref="EyeRole"/>).
    /// </summary>
    public static string? EyeSong(string? trainerClass, string? region, Func<string, bool> exists)
    {
        if (trainerClass != null && !string.IsNullOrEmpty(region) && SoundMap.EyeSongs.TryGetValue(trainerClass, out var file))
        {
            if (exists($"{region.ToLowerInvariant()}/{file}")) return $"{region.ToLowerInvariant()}/{file}";
            // a song of our own that every region shares (Lockwork's march, plan 44 · SD5)
            if (exists($"common/{file}")) return $"common/{file}";
        }
        return Resolve(EyeRole(trainerClass), region, exists);
    }

    /// <summary>The battle theme one trainer class brings: the sound map's, or the trainer battle theme.</summary>
    public static MusicRole BattleRoleOf(string? trainerClass)
    {
        if (trainerClass != null && SoundMap.BattleThemes.TryGetValue(trainerClass, out var theme) && BattleThemes.TryGetValue(theme, out var role))
            return role;
        return MusicRole.BattleTrainer;
    }

    /// <summary>The battle theme for a fight: wild Pokémon, or the most important of the opposing trainers.</summary>
    public static MusicRole BattleRole(IEnumerable<string> trainerClasses)
    {
        var classes = trainerClasses.ToList();
        if (classes.Count == 0) return MusicRole.BattleWild;
        return classes.Select(BattleRoleOf).MaxBy(Rank);
    }

    /// <summary>
    /// The song of a battle against these trainers in a region: the one of the region's own folder the sound map names
    /// for the first of them it names one for by id (<c>battleSongs</c>, 2026-12-24: Paldea's great battles, each its own
    /// song), the first of that trainer's files the region has, and otherwise the song of the most important of their classes' themes (<see cref="BattleRole"/>).
    /// </summary>
    public static string? BattleSong(IEnumerable<Trainer> trainers, string? region, Func<string, bool> exists)
    {
        var foes = trainers.ToList();
        if (!string.IsNullOrEmpty(region))
            foreach (var foe in foes)
                foreach (string file in SoundMap.BattleSongsOf(foe.Id))
                    if (exists($"{region.ToLowerInvariant()}/{file}"))
                        return $"{region.ToLowerInvariant()}/{file}";
        return Resolve(BattleRole(foes.Select(t => t.TrainerClass)), region, exists);
    }

    /// <summary>How much a battle theme matters when two trainers bring different ones: the champion's over a grunt's.</summary>
    private static int Rank(MusicRole role) => role switch
    {
        MusicRole.BattleChampion => 6,
        MusicRole.BattleEliteFour => 5,
        MusicRole.BattleGalacticBoss => 4,
        MusicRole.BattleGymLeader => 3,
        MusicRole.BattleRival => 2,
        MusicRole.BattleGalactic or MusicRole.BattleLockwork => 1,
        _ => 0
    };

    /// <summary>
    /// The victory theme that follows a battle theme, as the original's battle controller picks it by the trainer
    /// beaten (<c>BattleController_CheckBattleOver</c>): the gym leaders', the Elite Four's, the Champion's, Team
    /// Galactic's (grunts and commanders alike) and their boss's have their own; the rival's is a trainer's.
    /// </summary>
    public static MusicRole VictoryRole(MusicRole battle) => battle switch
    {
        MusicRole.BattleWild or MusicRole.BattleLegendary => MusicRole.VictoryWild,
        MusicRole.BattleGymLeader => MusicRole.VictoryGymLeader,
        MusicRole.BattleEliteFour => MusicRole.VictoryEliteFour,
        MusicRole.BattleChampion => MusicRole.VictoryChampion,
        MusicRole.BattleGalactic or MusicRole.BattleLockwork => MusicRole.VictoryGalactic,
        MusicRole.BattleGalacticBoss => MusicRole.VictoryGalacticBoss,
        _ => MusicRole.VictoryTrainer
    };

    /// <summary>Platinum switches to the night arrangements from evening's end until morning.</summary>
    public static bool IsNightArrangement(TimeOfDay time) => time is TimeOfDay.Night or TimeOfDay.LateNight;
}
