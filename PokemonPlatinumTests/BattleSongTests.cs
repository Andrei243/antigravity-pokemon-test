using System;
using System.Linq;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Models;
using Xunit;

namespace PokemonPlatinumTests;

/// <summary>
/// The battle songs a trainer brings by their id (the sound map's <c>battleSongs</c>, 2026-12-24): each of Paldea's great
/// battles its own, one of the two techno takes until it is there, and by the class where nothing is named.
/// </summary>
public class BattleSongTests
{
    private static Trainer Paldean(string id) => TrainerDatabase.Get(id, "paldea") is { } t
        ? new Trainer { Id = t.Id, Name = t.Name, TrainerClass = t.Class } : throw new InvalidOperationException(id);

    private static string? Song(string region, params string[] ids) => MusicDirector.BattleSong(ids.Select(Paldean), region, MusicLibrary.Exists);

    private const string Rave = "battle_star_rave", ZeroHour = "battle_zero_hour";

    [Theory]
    [InlineData("star_giacomo", Rave, "paldea_star_giacomo")]
    [InlineData("star_mela", Rave, "paldea_star_mela")]
    [InlineData("star_atticus", Rave, "paldea_star_atticus")]
    [InlineData("star_ortega", Rave, "paldea_star_ortega")]
    [InlineData("star_eri", Rave, "paldea_star_eri")]
    [InlineData("elite_rika", Rave, "paldea_rika", "paldea_rika_rematch")]
    [InlineData("elite_poppy", Rave, "paldea_poppy", "paldea_poppy_rematch")]
    [InlineData("elite_larry", Rave, "paldea_larry_elite", "paldea_larry_elite_rematch")]
    [InlineData("elite_hassel", Rave, "paldea_hassel", "paldea_hassel_rematch")]
    [InlineData("champion_geeta", ZeroHour, "paldea_geeta", "paldea_geeta_rematch")]
    [InlineData("final_nemona", ZeroHour, "paldea_nemona_8a", "paldea_nemona_8b", "paldea_nemona_8c",
        "paldea_nemona_8a_rematch", "paldea_nemona_8b_rematch", "paldea_nemona_8c_rematch")]
    [InlineData("climax_sada", ZeroHour, "paldea_ai_sada", "paldea_ai_sada_legend")]
    [InlineData("climax_turo", ZeroHour, "paldea_ai_turo", "paldea_ai_turo_legend")]
    [InlineData("bb_crispin", Rave, "paldea_crispin", "paldea_crispin_rematch")]
    [InlineData("bb_amarys", Rave, "paldea_amarys", "paldea_amarys_rematch")]
    [InlineData("bb_lacey", Rave, "paldea_lacey_2", "paldea_lacey_rematch")]
    [InlineData("bb_drayton", Rave, "paldea_drayton", "paldea_drayton_rematch")]
    [InlineData("bb_kieran", ZeroHour, "paldea_kieran_champion", "paldea_kieran_rematch")]
    [InlineData("climax_terapagos", ZeroHour, "paldea_kieran_terapagos")]
    public void EachGreatBattlePicksItsOwnSongAndATakeUntilItIsThere(string own, string take, params string[] ids)
    {
        foreach (string id in ids)
        {
            // With the song there, and without it: whichever of them the folder holds today
            Assert.Equal($"paldea/{own}", MusicDirector.BattleSong(new[] { Paldean(id) }, "Paldea", s => s == $"paldea/{own}" || MusicLibrary.Exists(s)));
            Assert.Equal($"paldea/{take}", MusicDirector.BattleSong(new[] { Paldean(id) }, "Paldea", s => s != $"paldea/{own}" && MusicLibrary.Exists(s)));
        }
    }

    [Theory]
    [InlineData(ZeroHour, "paldea_kieran_3")]
    [InlineData(Rave, "paldea_kieran_4")]
    [InlineData("battle_rival", "paldea_nemona_1a", "paldea_nemona_1b", "paldea_nemona_1c", "paldea_arven")]
    [InlineData("battle_gym", "paldea_katy", "paldea_larry", "paldea_larry_rematch", "paldea_grusha_rematch")]
    [InlineData("battle_trainer", "paldea_student_lucia", "paldea_lacey_1", "paldea_carmine_1", "paldea_kieran_1", "paldea_bb_alaric")]
    public void TheRestOfPaldeasBattlesPlayTheirs(string file, params string[] ids)
    {
        foreach (string id in ids) Assert.True($"paldea/{file}" == Song("Paldea", id), $"{id} plays {Song("Paldea", id)}");
    }

    [Fact]
    public void ASongByIdIsTheRegionsOwnAndNoOtherRegionChanges()
    {
        // Met anywhere else, the class decides as it always did
        Assert.Equal("common/battle_champion", Song("Sinnoh", "paldea_geeta"));
        Assert.Equal("kalos/battle_elite_four", Song("Kalos", "paldea_rika"));
        Assert.Empty(SoundMap.BattleSongsOf("champion_cynthia"));
        Assert.Empty(SoundMap.BattleSongsOf(null));
        // Every trainer of the tables outside Paldea: the class's own song, in their region
        foreach (var region in RegionDatabase.All.Select(r => r.Id).Where(r => r != "Paldea"))
            foreach (var t in TrainerDatabase.All)
                Assert.Equal(MusicDirector.Resolve(MusicDirector.BattleRoleOf(t.Class), region, MusicLibrary.Exists),
                    MusicDirector.BattleSong(new[] { new Trainer { Id = t.Id, TrainerClass = t.Class } }, region, MusicLibrary.Exists));
    }

    [Fact]
    public void TheFirstFoeWithASongBringsItAndACopyKeepsIt()
    {
        Assert.Equal(Song("Paldea", "paldea_star_eri"), Song("Paldea", "paldea_student_lucia", "paldea_star_eri"));
        // The copies the battle is handed (a crossed region's levels, a difficulty) keep the id the song is found by
        var made = new Trainer { Id = "paldea_geeta" };
        TrainerDatabase.Fill(made, TrainerDatabase.Get("paldea_geeta", "paldea")!);
        foreach (var copy in new[] { made.Copied(), made.Relevelled(l => l + 5, grow: true) })
            Assert.Equal(Song("Paldea", "paldea_geeta"), MusicDirector.BattleSong(new[] { copy }, "Paldea", MusicLibrary.Exists));
    }

    [Fact]
    public void EveryEntryNamesATrainerThereIsAndASongThereIs()
    {
        var ids = TrainerDatabase.OfRegion("paldea").Select(t => t.Id).ToList();
        foreach (var (key, files) in SoundMap.BattleSongs)
        {
            // The last is what plays until the others are written, so it must be there
            Assert.True(MusicLibrary.Exists($"paldea/{files[^1]}"), $"{key} ends on {files[^1]}");
            Assert.True(key.EndsWith('*') ? ids.Any(i => i.StartsWith(key[..^1], StringComparison.Ordinal)) : ids.Contains(key), $"{key} is no trainer");
        }
    }

    [Theory]
    [InlineData("PaldeaLeague_Court")]
    [InlineData("Mesagoza_AceCourt")]
    [InlineData("AreaZero_ZeroLab")]
    [InlineData("AreaZero_CrystalHall")]
    [InlineData("Blueberry_MatchHall")]
    [InlineData("Blueberry_LeagueClub")]
    public void TheRoomsOfTheGreatBattlesPlayPaldeasSongs(string room) => Assert.Equal("Paldea", RegionDatabase.RegionOfMap(room)?.Id);

    [Theory]
    [InlineData("paldea")]
    [InlineData("kitakami")]
    [InlineData("terarium")]
    public void SoDoTheOpenMaps(string folder) =>
        Assert.Contains("\"region\": \"Paldea\"", System.IO.File.ReadAllText(GameDataFiles.PathOf($"world3d/{folder}/world.json")));
}
