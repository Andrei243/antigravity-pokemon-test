using System;
using System.Collections.Generic;
using System.Linq;
using Xunit;
using PokemonPlatinumEngine.Audio;
using PokemonPlatinumEngine.Core;
using PokemonPlatinumEngine.Data;
using PokemonPlatinumEngine.Overworld;
using PokemonPlatinumEngine.Story;

namespace PokemonPlatinumTests;

/// <summary>The music: the song files, the director's choices, and the synthesiser's output, all without an audio device.</summary>
[Collection("MapDatabase")]
public class MusicTests
{
    private static float[] Render(Action<AudioMixer> start, double seconds)
    {
        var mixer = new AudioMixer();
        start(mixer);
        var buffer = new float[(int)(seconds * AudioMixer.Rate) * 2];
        for (int done = 0; done < buffer.Length; done += 2048)
            mixer.Render(buffer.AsSpan(done, Math.Min(2048, buffer.Length - done)));
        return buffer;
    }

    private static double Rms(float[] samples, int from = 0, int to = -1)
    {
        if (to < 0) to = samples.Length;
        double sum = 0;
        for (int i = from; i < to; i++) sum += samples[i] * samples[i];
        return Math.Sqrt(sum / Math.Max(1, to - from));
    }

    [Fact]
    public void TestEverySongFileParses()
    {
        Assert.NotEmpty(MusicLibrary.Ids);
        foreach (var song in MusicLibrary.All)
        {
            Assert.NotEmpty(song.Tracks);
            Assert.True(song.EndTick > 0, song.Id);
            Assert.True(song.EndTick % song.TicksPerBar == 0, $"{song.Id} ends mid-bar");
        }
    }

    [Fact]
    public void TestEveryMapPlaysASongThatExists()
    {
        MapDatabase.Initialize();
        foreach (var (place, track) in Themes())
            Assert.True(MusicLibrary.Exists(track), $"{place} plays '{track}', which is not in Data/music");
    }

    [Fact]
    public void TestEverySongTheCodeOrTheDataNamesExists()
    {
        // A song's id written in quotes ("sinnoh/route209"): a room made as it is come to names its song in the code, where
        // no check of the maps looks (the open places in the sky named one that was never there)
        string engine = System.IO.Path.Combine(Repository.Root, "PokemonPlatinumEngine");
        char slash = System.IO.Path.DirectorySeparatorChar;
        var folders = System.IO.Directory.GetDirectories(System.IO.Path.Combine(engine, "Data", "music")).Select(System.IO.Path.GetFileName);
        var id = new System.Text.RegularExpressions.Regex($"\"((?:{string.Join('|', folders)})/[a-zA-Z0-9_/]+)\"");
        // What holds no song's name and much else: a map's ground, an open region's bake, the translations, the voices, builds
        var aside = new[] { "bin", "obj", "chunks", "baked", "text", "voice" }.Select(d => $"{slash}{d}{slash}").ToArray();
        var named = new HashSet<string>();
        foreach (var pattern in new[] { "*.cs", "*.json", "*.txt" })
            foreach (var file in System.IO.Directory.EnumerateFiles(engine, pattern, System.IO.SearchOption.AllDirectories))
            {
                string relative = file[engine.Length..];
                if (aside.Any(relative.Contains)) continue;
                foreach (System.Text.RegularExpressions.Match match in id.Matches(System.IO.File.ReadAllText(file)))
                {
                    string song = match.Groups[1].Value;
                    named.Add(song);
                    Assert.True(MusicLibrary.Exists(song) || MusicLibrary.HasRecording(song), $"{relative} names '{song}', which is not in Data/music");
                }
            }
        Assert.True(named.Count >= 250, $"only {named.Count} songs named");
        // and the ones made of a folder and a name
        for (int tune = 0; tune < PokemonPlatinumEngine.Models.TravellingFolk.Tunes.Count; tune++)
            Assert.True(MusicLibrary.Exists(PokemonPlatinumEngine.Models.TravellingFolk.TrackOf(tune)));
    }

    /// <summary>Every place with a theme of its own: each small map, and each open area of a map of the imported world.</summary>
    private static IEnumerable<(string Place, string Track)> Themes()
    {
        foreach (var name in MapDatabase.MapNames)
        {
            var map = MapDatabase.Get(name);
            if (!map.IsStreamed) yield return (name, map.BgmTrack);
            else
                foreach (var area in map.Areas.Where(a => a.Open)) yield return ($"{name}/{area.Key}", area.BgmTrack);
        }
    }

    [Fact]
    public void TestAreaThemesLoopAndFanfaresPlayOnce()
    {
        MapDatabase.Initialize();
        foreach (var id in Themes().Select(t => t.Track).Distinct())
        {
            var song = MusicLibrary.Get(id)!;
            Assert.True(song.Loops, $"{id} should loop");
            Assert.True(song.LoopDuration() >= 25, $"{id} loops after only {song.LoopDuration():0.0} s");
        }
        // Sinnoh's own (2026-12-25) as the shared ones
        foreach (var region in new[] { null, RegionDatabase.Sinnoh })
        foreach (var role in Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Fanfare")))
        {
            var song = MusicLibrary.Get(MusicDirector.Resolve(role, region, MusicLibrary.Exists)!)!;
            Assert.False(song.Loops, $"{song.Id} should play once");
            Assert.InRange(song.Duration(), 0.5, 8);
        }
    }

    [Fact]
    public void TestEveryRoleHasASongInEveryRegion()
    {
        foreach (var region in RegionDatabase.All.Select(r => r.Id).Append(null))
        {
            foreach (var role in Enum.GetValues<MusicRole>())
            {
                Assert.NotNull(MusicDirector.Resolve(role, region, MusicLibrary.Exists));
            }
        }
    }

    [Fact]
    public void TestRegionsUseTheirOwnThemesBeforeTheSharedOnes()
    {
        Assert.Equal("kanto/battle_wild", MusicDirector.Resolve(MusicRole.BattleWild, RegionDatabase.Kanto, MusicLibrary.Exists));
        Assert.Equal("sinnoh/battle_wild", MusicDirector.Resolve(MusicRole.BattleWild, RegionDatabase.Sinnoh, MusicLibrary.Exists));
        Assert.Equal("johto/battle_wild", MusicDirector.Resolve(MusicRole.BattleWild, RegionDatabase.Johto, MusicLibrary.Exists));
        // A region with none of its own, and no region at all, the shared one
        Assert.Equal("common/battle_wild", MusicDirector.Resolve(MusicRole.BattleWild, RegionDatabase.Hisui, MusicLibrary.Exists));
        Assert.Equal("common/battle_wild", MusicDirector.Resolve(MusicRole.BattleWild, null, MusicLibrary.Exists));
    }

    [Fact]
    public void TestSinnohsOwnThemesAreHeardInSinnohAlone()
    {
        // Sinnoh's battle themes, five of the everyday roles' (2026-12-24), its eye themes, victories and fanfares (2026-12-25)
        // stand before common's there; every other region's roles are what they are without them, its own or common's
        foreach (var region in RegionDatabase.All.Select(r => r.Id).Where(r => r != RegionDatabase.Sinnoh).Append(null))
            foreach (var role in Enum.GetValues<MusicRole>())
                Assert.Equal(MusicDirector.Resolve(role, region, id => !id.StartsWith("sinnoh/") && MusicLibrary.Exists(id)),
                    MusicDirector.Resolve(role, region, MusicLibrary.Exists));
        foreach (var role in new[] { MusicRole.BattleWild, MusicRole.BattleTrainer, MusicRole.BattleGymLeader, MusicRole.BattleRival,
                     MusicRole.BattleGalactic, MusicRole.BattleGalacticBoss, MusicRole.BattleEliteFour, MusicRole.BattleChampion,
                     MusicRole.BattleLegendary,
                     MusicRole.Introduction, MusicRole.Rival, MusicRole.Evolution, MusicRole.Surf, MusicRole.Bicycle }
                     .Concat(EyesVictoriesAndFanfares))
            Assert.Equal("sinnoh/" + MusicDirector.FileName(role), MusicDirector.Resolve(role, RegionDatabase.Sinnoh, MusicLibrary.Exists));
    }

    /// <summary>Every eye theme, victory and fanfare but the tournament's: Sinnoh has its own version of each (2026-12-25).</summary>
    private static readonly MusicRole[] EyesVictoriesAndFanfares = Enum.GetValues<MusicRole>()
        .Where(r => r != MusicRole.VictoryTournament && (r.ToString().StartsWith("Eye") || r.ToString().StartsWith("Victory") || r.ToString().StartsWith("Fanfare"))).ToArray();

    /// <summary>The everyday songs Sinnoh has its own version of that a map or a script names, or could: <c>common/&lt;name&gt;</c> anywhere else.</summary>
    private static readonly string[] SinnohsEveryday =
        new[] { "pokecenter", "pokemart", "gym", "rowan", "assistant", "rival" }.Concat(EyesVictoriesAndFanfares.Select(MusicDirector.FileName)).ToArray();

    /// <summary>
    /// The rooms and caves of other regions whose files name a song of Sinnoh's places, as they did before Sinnoh's were
    /// remade: Hisui's village is Jubilife City long ago, Unova's caves and the others have no song of their own.
    /// </summary>
    private static readonly HashSet<string> BorrowSinnohs = new()
    {
        "CasteliaSewers sinnoh/cave", "GuidanceChamber sinnoh/cave", "MistraltonCave sinnoh/cave", "MistraltonCave_2F sinnoh/cave",
        "CreastaFurtunii sinnoh/spear_pillar",
        "JubilifeVillage_Clothier sinnoh/jubilife", "JubilifeVillage_GalaxyHall sinnoh/lab", "JubilifeVillage_GeneralStore sinnoh/jubilife",
        "JubilifeVillage_Quarters sinnoh/jubilife", "JubilifeVillage_Wallflower sinnoh/jubilife",
        "TrainerHillFloor sinnoh/veilstone", "TrainerHillLobby sinnoh/veilstone", "TrainerHillRoof sinnoh/veilstone"
    };

    [Fact]
    public void TestNoOtherRegionsPlacesPlaySinnohsSongs()
    {
        MapDatabase.Initialize();
        var everyday = SinnohsEveryday.Select(n => "common/" + n).ToHashSet();
        var borrowed = new HashSet<string>();
        var regionsOf = new Dictionary<string, HashSet<string>>(StringComparer.OrdinalIgnoreCase);
        void Place(string key, string region)
        {
            if (!regionsOf.TryGetValue(key, out var set)) regionsOf[key] = set = new HashSet<string>();
            set.Add(region);
        }
        foreach (var name in MapDatabase.MapNames)
        {
            var map = MapDatabase.Get(name);
            string region = RegionDatabase.RegionOfMap(name)?.Id ?? "";
            Place(name, region);
            foreach (var area in map.Areas) Place(area.Key, region);
            foreach (var track in map.Areas.Select(a => a.BgmTrack).Append(map.BgmTrack).Where(t => !string.IsNullOrEmpty(t)))
            {
                // Sinnoh's Pokémon Centers, Marts and Gyms play Sinnoh's version, and nobody else's do
                if (region == RegionDatabase.Sinnoh) Assert.False(everyday.Contains(track), $"{name} plays {track}, not Sinnoh's own");
                else if (track.StartsWith("sinnoh/")) borrowed.Add($"{name} {track}");
            }
        }
        Assert.Equal(BorrowSinnohs.Order(), borrowed.Order());

        // The scripts: a song of Sinnoh's is played in Sinnoh's places, and Sinnoh's never play the shared version
        int played = 0;
        foreach (var script in ScriptLibrary.Default.All)
            foreach (var line in script.Code.Where(i => i.Op == Op.Music && i.Name.Length > 0))
            {
                bool inSinnoh = regionsOf.TryGetValue(script.File, out var regions) && regions.SetEquals(new[] { RegionDatabase.Sinnoh });
                if (line.Name.StartsWith("sinnoh/")) { Assert.True(inSinnoh, $"{script.File}.{script.Name} plays {line.Name}"); played++; }
                else if (inSinnoh) Assert.False(everyday.Contains(line.Name), $"{script.File}.{script.Name} plays {line.Name}, not Sinnoh's own");
            }
        Assert.True(played >= 35, $"only {played} lines play a song of Sinnoh's");
    }

    [Fact]
    public void TestMoreSpecificRolesFallBackToGeneralOnes()
    {
        static bool OnlyShared(string id) => id is "common/battle_trainer" or "common/victory_trainer";

        Assert.Equal("common/battle_trainer", MusicDirector.Resolve(MusicRole.BattleRival, RegionDatabase.Sinnoh, OnlyShared));
        Assert.Equal("common/battle_trainer", MusicDirector.Resolve(MusicRole.BattleGymLeader, null, OnlyShared));
        Assert.Equal("common/victory_trainer", MusicDirector.Resolve(MusicRole.VictoryGymLeader, null, OnlyShared));
        Assert.Equal("common/victory_trainer", MusicDirector.Resolve(MusicRole.VictoryChampion, null, OnlyShared));
        Assert.Equal("common/victory_trainer", MusicDirector.Resolve(MusicRole.VictoryGalacticBoss, null, OnlyShared));
        Assert.Null(MusicDirector.Resolve(MusicRole.BattleWild, null, OnlyShared));

        // The nearest role first: the Champion's victory through the Elite Four's, the boss's through the grunts'
        static bool Some(string id) => id is "common/victory_gym" or "common/victory_galactic" or "common/victory_trainer";
        Assert.Equal("common/victory_gym", MusicDirector.Resolve(MusicRole.VictoryChampion, null, Some));
        Assert.Equal("common/victory_galactic", MusicDirector.Resolve(MusicRole.VictoryGalacticBoss, null, Some));
    }

    [Fact]
    public void TestBattleThemesFollowTheOpponent()
    {
        Assert.Equal(MusicRole.BattleWild, MusicDirector.BattleRole(Array.Empty<string>()));
        Assert.Equal(MusicRole.BattleTrainer, MusicDirector.BattleRole(new[] { "Youngster" }));
        Assert.Equal(MusicRole.BattleGymLeader, MusicDirector.BattleRole(new[] { "Lass", "Gym Leader" }));
        Assert.Equal(MusicRole.BattleRival, MusicDirector.BattleRole(new[] { "Rival" }));

        Assert.Equal(MusicRole.VictoryWild, MusicDirector.VictoryRole(MusicRole.BattleWild));
        Assert.Equal(MusicRole.VictoryTrainer, MusicDirector.VictoryRole(MusicRole.BattleRival));
        Assert.Equal(MusicRole.VictoryGymLeader, MusicDirector.VictoryRole(MusicRole.BattleGymLeader));
    }

    [Fact]
    public void TestNightArrangementsPlayAtNightOnly()
    {
        Assert.True(MusicDirector.IsNightArrangement(TimeOfDay.Night));
        Assert.True(MusicDirector.IsNightArrangement(TimeOfDay.LateNight));
        Assert.False(MusicDirector.IsNightArrangement(TimeOfDay.Morning));
        Assert.False(MusicDirector.IsNightArrangement(TimeOfDay.Day));
        Assert.False(MusicDirector.IsNightArrangement(TimeOfDay.Twilight));

        var twinleaf = MusicLibrary.Get("sinnoh/twinleaf")!;
        Assert.True(twinleaf.Duration(night: true) > twinleaf.Duration());
        Assert.Contains(twinleaf.Tracks, t => t.NightInstrument != null && t.NightInstrument != t.Instrument);
    }

    [Fact]
    public void TestEverySongRendersCleanly()
    {
        foreach (var song in MusicLibrary.All)
        {
            // The first stretch of each song: no NaNs, no clipping, and as loud as its bus's window (plan 05 · A7)
            double seconds = Math.Min(song.Duration(), 10);
            var samples = Render(m =>
            {
                if (song.Loops) m.Play(song, night: false);
                else m.PlayFanfare(song);
            }, seconds);

            Assert.All(samples, s => Assert.True(float.IsFinite(s)));
            Assert.True(samples.Max(MathF.Abs) < 1f, $"{song.Id} clips");
            Assert.True(Rms(samples) > 0.01, $"{song.Id} is nearly silent");
            var (low, high) = Loudness.Target(song.Loops ? AudioBus.Music : AudioBus.Fanfare);
            double loud = Loudness.Of(samples, 2, AudioMixer.Rate);
            Assert.True(loud >= low && loud <= high, $"{song.Id} measures {loud:0.0} dB, outside {low} to {high}");
        }
    }

    [Fact]
    public void TestSongsLoopBackToTheirLoopPoint()
    {
        var song = MusicLibrary.Get("common/battle_wild")!;
        Assert.True(song.LoopTick > 0, "the battle theme has an intro before its loop");

        var player = new SongPlayer();
        player.Start(song, atNight: false);
        int frames = (int)((song.Duration() + 1.0) * Synthesizer.DsRate);
        var buffer = new float[2048];
        for (int done = 0; done < frames; done += 1024) player.Render(buffer, 1f);

        Assert.Equal(1, player.Loops);
        Assert.InRange(player.Position, song.LoopTick * song.SecondsPerTick(false) + 0.9, song.LoopTick * song.SecondsPerTick(false) + 1.1);
        Assert.True(player.Playing);
    }

    [Fact]
    public void TestTheSameSongCarriesOnAndADifferentOneFadesIn()
    {
        var twinleaf = MusicLibrary.Get("sinnoh/twinleaf")!;
        var route = MusicLibrary.Get("sinnoh/route201")!;
        var mixer = new AudioMixer();
        var buffer = new float[2048];
        void Run(double seconds)
        {
            for (int done = 0; done < seconds * AudioMixer.Rate; done += 1024) mixer.Render(buffer);
        }

        mixer.Play(twinleaf, night: false);
        Run(1);
        mixer.Play(twinleaf, night: false);
        Assert.Equal("sinnoh/twinleaf", mixer.CurrentId);

        mixer.Play(route, night: false);
        Assert.Equal("sinnoh/route201", mixer.CurrentId);
        Run(1);
        Assert.Equal("sinnoh/route201", mixer.CurrentId);
    }

    [Fact]
    public void TestAFanfarePausesTheMusicAndLetsItResume()
    {
        // (a song of the DS sound, whose player is the one looked at)
        var twinleaf = Fixtures.DsSong("sinnoh/twinleaf");
        var heal = MusicLibrary.Get("common/fanfare_heal")!;
        var mixer = new AudioMixer();
        var player = (SongPlayer)typeof(AudioMixer).GetField("music", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!.GetValue(mixer)!;
        var buffer = new float[2048];
        void Run(double seconds)
        {
            for (int done = 0; done < seconds * AudioMixer.Rate; done += 1024) mixer.Render(buffer);
        }

        mixer.Play(twinleaf, night: false);
        Run(3);
        mixer.PlayFanfare(heal);
        Run(0.3);
        double held = player.Position;
        Run(1.5);
        Assert.True(mixer.FanfarePlaying);
        Assert.Equal(held, player.Position, 3);

        Run(heal.Duration() + 0.5);
        Assert.False(mixer.FanfarePlaying);
        Assert.True(player.Position > held, "the music carries on from where it stopped");
        Assert.Equal("sinnoh/twinleaf", mixer.CurrentId);
    }

    [Fact]
    public void TestMutedMusicIsSilent()
    {
        var samples = Render(m =>
        {
            m.Muted = true;
            m.Play(MusicLibrary.Get("sinnoh/twinleaf")!, night: false);
        }, 2);
        Assert.All(samples, s => Assert.Equal(0f, s));
    }

    [Fact]
    public void TestMmlNotesLengthsTiesChordsAndRepeats()
    {
        var song = Mml.Parse("test", """
            tempo 120
            track a flute
              o4 l8 c d4 e4. f^16 g16 | (c e g)2 [a b]2 |
            """);
        var notes = song.Tracks[0].Notes;

        Assert.Equal(new[] { 60, 62, 64, 65, 67, 60, 64, 67, 69, 71, 69, 71 }, notes.Select(n => n.Key));
        Assert.Equal(new[] { 24, 48, 72, 36, 12 }, notes.Take(5).Select(n => n.Length));
        Assert.Equal(new[] { 0, 24, 72, 144, 180 }, notes.Take(5).Select(n => n.Tick));
        Assert.Equal(3, notes.Count(n => n.Tick == 192));
        Assert.Equal(384, song.EndTick);
        Assert.False(song.Loops);
    }

    [Fact]
    public void TestMmlCatchesMisalignedBarsAndUnevenTracks()
    {
        var bar = Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a flute
              c4 d4 e4 | f4 |
            """));
        Assert.Contains("bar", bar.Message);

        var uneven = Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a flute
              c1 |
            track b bass
              c1 | c1 |
            """));
        Assert.Contains("bars long", uneven.Message);

        Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a kazoo
              c1 |
            """));
    }

    [Fact]
    public void ARepeatCountHasATop()
    {
        // docs/bug-hunt-2026-12-05.md, 4.6: a count had no top, so a song (a pack's too) of repeats in repeats wrote out
        // more notes than memory holds, and the reader's OutOfMemoryException is the one the music library lets through;
        // a count past an int's range threw an OverflowException where every other fault is a FormatException
        var tooMany = Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a flute
              [[c16]999]999
            """));
        Assert.Contains("repeat", tooMany.Message);
        Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a flute
              [c16]99999999999
            """));
        Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a flute
              [c1]1000 |
            """));
        // Counts under the top, in one another, are held by how much they write out
        var tooLong = Assert.Throws<FormatException>(() => Mml.Parse("test", """
            track a flute
              [[[[c16]200]200]200]200
            """));
        Assert.Contains("write out", tooLong.Message);
        // The game's own counts (64 at most) are far under it
        Assert.Equal(64, Mml.Parse("test", """
            track a flute
              [c4]64 |
            """).Tracks[0].Notes.Count);
    }

    [Fact]
    public void TestMmlLoopPointAndDrums()
    {
        var song = Mml.Parse("test", """
            meter 3/4
            track lead flute
              c2. | L d2. |
            track drums kit
              b4 s4 h4 | L (b c)4 x4 k4 |
            """);

        Assert.Equal(144, song.TicksPerBar);
        Assert.Equal(144, song.LoopTick);
        Assert.Equal(288, song.EndTick);
        Assert.Equal(new[] { Drum.Kick, Drum.Snare, Drum.HiHat, Drum.Kick, Drum.Crash, Drum.Clap, Drum.Shaker },
            song.Tracks[1].Notes.Select(n => (Drum)n.Key));
    }

    // ------------------------------------------------------------------ plan 05 · A2: the switching rules

    [Fact]
    public void TestLowHpArrangementSwitchesMidSongAndKeepsItsPlace()
    {
        var song = Mml.Parse("test", """
            tempo 120
            lowhptempo 1.5
            track lead flute lowhp=sawlead
              L [ c4 d4 e4 f4 | ]4
            track pad strings unless=lowhp
              L [ (c e g)1 | ]4
            track alarm pulse only=lowhp
              L [ c8 r8 c8 r8 c8 r8 c8 r8 | ]4
            """);
        Assert.Equal(1.5, song.LowHpTempo);
        Assert.Same(InstrumentBank.Get("sawlead"), song.Tracks[0].LowHpInstrument);
        Assert.Equal(new[] { TrackWhen.Always, TrackWhen.NotLowHp, TrackWhen.LowHp }, song.Tracks.Select(t => t.When));
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute only=night\n  c1 |\n"));

        var player = new SongPlayer();
        var buffer = new float[2048];
        void Run(double seconds)
        {
            for (int done = 0; done < seconds * Synthesizer.DsRate; done += 1024) player.Render(buffer, 1f);
        }

        // Switched on in the middle: the song keeps its place and goes on half as fast again
        player.Start(song, atNight: false);
        Run(1.0);
        double at = player.Position;
        Assert.InRange(at, 0.95, 1.05);
        player.Agitated = true;
        Assert.Equal(at, player.Position, 6);
        Run(1.0);
        Assert.InRange(player.Position - at, 1.45, 1.55);
        player.Agitated = false;
        Run(1.0);
        Assert.InRange(player.Position - at, 2.45, 2.55);
    }

    [Fact]
    public void TestTheArrangementsTracksPlayOnlyInTheirArrangement()
    {
        static double Loudness(string track, bool agitated)
        {
            var song = Mml.Parse("test", "tempo 120\n" + track + "\n  L c4 e4 g4 >c4 |\n");
            var player = new SongPlayer { Agitated = agitated };
            player.Start(song, atNight: false);
            var buffer = new float[Synthesizer.DsRate * 2];
            player.Render(buffer, 1f);
            return buffer.Sum(x => Math.Abs(x));
        }

        Assert.Equal(0, Loudness("track alarm pulse only=lowhp", agitated: false));
        Assert.True(Loudness("track alarm pulse only=lowhp", agitated: true) > 1);
        Assert.True(Loudness("track pad strings unless=lowhp", agitated: false) > 1);
        Assert.Equal(0, Loudness("track pad strings unless=lowhp", agitated: true));
        Assert.True(Loudness("track lead flute", agitated: true) > 1);
    }

    [Fact]
    public void TestEveryBattleThemeHasALowHpArrangement()
    {
        foreach (var role in Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Battle")))
        {
            foreach (var region in RegionDatabase.All.Select(r => r.Id))
            {
                var song = MusicLibrary.Get(MusicDirector.Resolve(role, region, MusicLibrary.Exists)!)!;
                Assert.True(song.LowHpTempo > 1.0, $"{song.Id} plays no faster in the red");
                Assert.Contains(song.Tracks, t => t.When == TrackWhen.LowHp);
                Assert.Contains(song.Tracks, t => t.LowHpInstrument != null);
            }
        }
    }

    [Fact]
    public void TestTheMixerPassesLowHpToTheMusicAndKeepsItAcrossSongs()
    {
        var mixer = new AudioMixer();
        var player = (SongPlayer)typeof(AudioMixer).GetField("music", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!.GetValue(mixer)!;
        mixer.Play(MusicLibrary.Get("common/battle_wild")!, night: false, immediate: true);
        Assert.False(player.Agitated);
        mixer.LowHp = true;
        Assert.True(player.Agitated);
        mixer.Play(MusicLibrary.Get("common/battle_trainer")!, night: false, immediate: true);
        Assert.True(mixer.LowHp);
        mixer.LowHp = false;
        Assert.False(player.Agitated);
    }

    // ------------------------------------------------------------------ plan Y · YD5: the giant arrangement

    [Fact]
    public void TestTheGiantArrangementIsReadAndDoublesAnotherTrack()
    {
        var song = Mml.Parse("test", """
            tempo 120
            gianttempo 1.05
            track lead flute giant=brass
              L [ c4 d8 e8 f4 g4 | ]2
            track bass bass unless=giant
              L [ c8 >c8 <g8 >g8 <f8 >f8 <g8 >g8 | ]2
            track choir choir only=giant double=lead shift=-12
            track timp timpani only=giant double=bass beats=4 shift=12
            """);
        Assert.Equal(1.05, song.GiantTempo);
        Assert.True(song.HasGiant);
        Assert.False(song.HasLowHp);
        Assert.Same(InstrumentBank.Get("brass"), song.Tracks[0].GiantInstrument);
        Assert.Equal(new[] { TrackWhen.Always, TrackWhen.NotGiant, TrackWhen.Giant, TrackWhen.Giant }, song.Tracks.Select(t => t.When));

        // A doubled track plays its source's notes moved and, with beats=, only those on the beat; it loops where its source does
        var lead = song.Tracks[0].Notes;
        Assert.Equal(lead.Select(n => (n.Tick, n.Key - 12)), song.Tracks[2].Notes.Select(n => (n.Tick, n.Key)));
        var bass = song.Tracks[1].Notes;
        Assert.Equal(bass.Where(n => n.Tick % Song.TicksPerQuarter == 0).Select(n => (n.Tick, n.Key + 12)), song.Tracks[3].Notes.Select(n => (n.Tick, n.Key)));
        Assert.Equal(8, song.Tracks[3].Notes.Count);
        Assert.Equal(0, song.LoopTick);

        // Nothing else is taken: a doubling needs a track above it, no notes of its own, and shift and beats go with it
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute double=b\n  c1 |\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute\n  c1 |\ntrack b brass double=a\n  c1 |\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute shift=12\n  c1 |\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute\n  c1 |\ntrack b brass double=a beats=5\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute\n  c1 |\ntrack b kit double=a\n"));
        Assert.Throws<FormatException>(() => Mml.Parse("test", "track a flute only=huge\n  c1 |\n"));
        // A song with none of it has no giant arrangement
        Assert.False(Mml.Parse("test", "track a flute only=lowhp\n  c1 |\n").HasGiant);
    }

    [Fact]
    public void TestTheGiantLayerSwitchesMidSongKeepsItsPlaceAndGoesWithTheRed()
    {
        static double Loudness(string track, bool giant, bool agitated = false)
        {
            var song = Mml.Parse("test", "tempo 120\n" + track + "\n  L c4 e4 g4 >c4 |\n");
            var player = new SongPlayer { Giant = giant, Agitated = agitated };
            player.Start(song, atNight: false);
            var buffer = new float[Synthesizer.DsRate * 2];
            player.Render(buffer, 1f);
            return buffer.Sum(x => Math.Abs(x));
        }

        Assert.Equal(0, Loudness("track choir choir only=giant", giant: false));
        Assert.True(Loudness("track choir choir only=giant", giant: true) > 1);
        Assert.True(Loudness("track pad strings unless=giant", giant: false) > 1);
        Assert.Equal(0, Loudness("track pad strings unless=giant", giant: true));
        // The two arrangements are independent: a giant in the red plays both layers
        Assert.True(Loudness("track choir choir only=giant", giant: true, agitated: true) > 1);
        Assert.Equal(0, Loudness("track alarm pulse only=lowhp", giant: true));

        var song = Mml.Parse("test", """
            tempo 120
            lowhptempo 1.5
            gianttempo 1.2
            track lead flute
              L [ c4 d4 e4 f4 | ]4
            """);
        var player = new SongPlayer();
        var buffer = new float[2048];
        void Run(double seconds)
        {
            for (int done = 0; done < seconds * Synthesizer.DsRate; done += 1024) player.Render(buffer, 1f);
        }
        player.Start(song, atNight: false);
        Run(1.0);
        double at = player.Position;
        player.Giant = true;
        Assert.Equal(at, player.Position, 6);
        Run(1.0);
        Assert.InRange(player.Position - at, 1.15, 1.25);
        player.Agitated = true;
        Run(1.0);
        Assert.InRange(player.Position - at, 2.95, 3.05);
        player.Giant = player.Agitated = false;
        Run(1.0);
        Assert.InRange(player.Position - at, 3.95, 4.05);
    }

    [Fact]
    public void TestTheMixerPassesGiantToTheMusicAndKeepsItAcrossSongs()
    {
        var mixer = new AudioMixer();
        var player = (SongPlayer)typeof(AudioMixer).GetField("music", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!.GetValue(mixer)!;
        mixer.Play(MusicLibrary.Get("common/battle_wild")!, night: false, immediate: true);
        Assert.False(player.Giant);
        mixer.Giant = true;
        Assert.True(player.Giant);
        Assert.False(player.Agitated);
        mixer.Play(MusicLibrary.Get("common/battle_champion")!, night: false, immediate: true);
        Assert.True(mixer.Giant);
        mixer.Giant = false;
        Assert.False(player.Giant);
    }

    /// <summary>Every theme a battle plays: each region's battle roles, and every song with a low-HP arrangement (the tournament's, every legendary's own).</summary>
    private static IEnumerable<Song> BattleThemes() =>
        Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Battle"))
            .SelectMany(role => RegionDatabase.All.Select(r => MusicDirector.Resolve(role, r.Id, MusicLibrary.Exists)!))
            .Concat(MusicLibrary.All.Where(s => s.HasLowHp).Select(s => s.Id))
            .Distinct().Select(id => MusicLibrary.Get(id)!);

    [Fact]
    public void TestEveryBattleThemeHasAGiantLayer()
    {
        // Every theme, so a trainer's Dynamax at the Frontier lifts too (plan Y, question 8): a layer that plays only
        // while a giant stands, and whatever it doubles is a track of the theme's own
        var themes = BattleThemes().ToList();
        Assert.True(themes.Count >= 120, $"{themes.Count} battle themes");
        foreach (var song in themes)
        {
            Assert.True(song.HasGiant, $"{song.Id} has no giant arrangement");
            Assert.Contains(song.Tracks, t => t.When == TrackWhen.Giant && t.Notes.Count > 0);
            Assert.DoesNotContain(song.Tracks, t => t.When == TrackWhen.NotGiant);
        }
    }

    [Fact]
    public void TestABattleThemePlaysAsItDidWithNoGiant()
    {
        // The giant layer is tracks of its own and nothing else: out of it a theme plays exactly as it did before the
        // layer was written, bar for bar, sample for sample (the arrangement's off-path is the old one)
        foreach (var id in new[] { "common/battle_champion", "common/battle_wild", "common/legendary/dialga", "unova/battle_trainer" })
        {
            string text = System.IO.File.ReadAllText(System.IO.Path.Combine(GameDataFiles.Directory, "music", id + ".mml"));
            int at = text.IndexOf("# Giant (plan Y", StringComparison.Ordinal);
            Assert.True(at > 0, id);
            var before = Mml.Parse(id, text[..at]);
            var now = MusicLibrary.Get(id)!;
            Assert.Equal(before.Tracks.Count + now.Tracks.Count(t => t.When is TrackWhen.Giant or TrackWhen.Tale), now.Tracks.Count);
            float[] Render(Song s)
            {
                var player = new SongPlayer();
                player.Start(s, atNight: false);
                var buffer = new float[Synthesizer.DsRate * 2 * 6];
                for (int done = 0; done < buffer.Length; done += 2048) player.Render(buffer.AsSpan(done, Math.Min(2048, buffer.Length - done)), 1f);
                return buffer;
            }
            Assert.Equal(Render(before), Render(now));
        }
    }

    [Fact]
    public void TestEyeThemesFollowTheSoundMap()
    {
        Assert.Equal(MusicRole.EyeBoy, MusicDirector.EyeRole("Youngster"));
        Assert.Equal(MusicRole.EyeGirl, MusicDirector.EyeRole("Lass"));
        Assert.Equal(MusicRole.EyeMountain, MusicDirector.EyeRole("Hiker"));
        Assert.Equal(MusicRole.EyeGalactic, MusicDirector.EyeRole("Galactic"));
        Assert.Equal(MusicRole.EyeChampion, MusicDirector.EyeRole("Champion"));
        Assert.Equal(MusicRole.EyeBoy, MusicDirector.EyeRole("Nobody"));
        Assert.Equal(MusicRole.EyeBoy, MusicDirector.EyeRole(null));

        // Every value the map gives is a theme the director knows, and every eye theme resolves to a song
        foreach (var (cls, theme) in SoundMap.EyeThemes) Assert.True(MusicDirector.EyeThemes.ContainsKey(theme), $"{cls}: '{theme}'");
        foreach (var (cls, theme) in SoundMap.BattleThemes) Assert.True(MusicDirector.BattleThemes.ContainsKey(theme), $"{cls}: '{theme}'");
        foreach (var role in Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Eye")))
            Assert.NotNull(MusicDirector.Resolve(role, null, MusicLibrary.Exists));
        Assert.Equal("common/eye_lady", MusicDirector.Resolve(MusicRole.EyeLady, null, MusicLibrary.Exists));
        Assert.Equal("common/eye_champion", MusicDirector.Resolve(MusicRole.EyeChampion, null, MusicLibrary.Exists));
        // Without its own song, an eye theme still falls back the way the director says
        Assert.Equal("common/eye_girl", MusicDirector.Resolve(MusicRole.EyeLady, null, id => id is "common/eye_girl" or "common/eye_boy"));

        // Every trainer class the game's maps use is in the map
        MapDatabase.Initialize();
        var classes = MapDatabase.MapNames.SelectMany(n => MapDatabase.Get(n).Everyone)
            .Select(n => n.TrainerData?.TrainerClass).Where(c => c != null && c != "Rival").Distinct().ToList();
        Assert.NotEmpty(classes);
        foreach (var cls in classes) Assert.True(SoundMap.EyeThemes.ContainsKey(cls!), $"the sound map has no eye theme for '{cls}'");
    }

    [Fact]
    public void TestBattleThemesFollowTheSoundMapAndTheMostImportantOpponent()
    {
        Assert.Equal(MusicRole.BattleGalactic, MusicDirector.BattleRole(new[] { "Galactic" }));
        Assert.Equal(MusicRole.BattleChampion, MusicDirector.BattleRole(new[] { "Youngster", "Champion" }));
        Assert.Equal(MusicRole.BattleGymLeader, MusicDirector.BattleRole(new[] { "Galactic", "Gym Leader" }));
        Assert.Equal(MusicRole.BattleTrainer, MusicDirector.BattleRole(new[] { "Nobody" }));

        // Each of them has its song now (plan 05 · A6)
        Assert.Equal("common/battle_galactic_boss", MusicDirector.Resolve(MusicRole.BattleGalacticBoss, null, MusicLibrary.Exists));
        Assert.Equal("common/battle_champion", MusicDirector.Resolve(MusicRole.BattleChampion, null, MusicLibrary.Exists));
        Assert.Equal("common/battle_legendary", MusicDirector.Resolve(MusicRole.BattleLegendary, null, MusicLibrary.Exists));
        Assert.Equal(MusicRole.VictoryWild, MusicDirector.VictoryRole(MusicRole.BattleLegendary));
    }

    [Fact]
    public void TestTheVictoryThemeFollowsTheTrainerBeaten()
    {
        // The original's battle controller: Team Galactic's commanders win the grunts' theme, the rival a trainer's
        MusicRole After(params string[] classes) => MusicDirector.VictoryRole(MusicDirector.BattleRole(classes));
        Assert.Equal(MusicRole.VictoryTrainer, After("Youngster"));
        Assert.Equal(MusicRole.VictoryTrainer, After("Rival"));
        Assert.Equal(MusicRole.VictoryGymLeader, After("Gym Leader"));
        Assert.Equal(MusicRole.VictoryGalactic, After("Galactic"));
        Assert.Equal(MusicRole.VictoryGalactic, After("Commander Mars"));
        Assert.Equal(MusicRole.VictoryGalacticBoss, After("Galactic Boss"));
        Assert.Equal(MusicRole.VictoryEliteFour, After("Elite Four"));
        Assert.Equal(MusicRole.VictoryChampion, After("Champion"));
        Assert.Equal(MusicRole.VictoryWild, After());

        // Each plays a song of its own, and loops while the player reads the prize
        var victories = Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Victory")).ToList();
        var songs = victories.Select(r => MusicDirector.Resolve(r, RegionDatabase.Sinnoh, MusicLibrary.Exists)!).ToList();
        Assert.Equal(victories.Count, songs.Distinct().Count());
        Assert.All(songs, id => Assert.True(MusicLibrary.Get(id)!.Loops, $"{id} should loop"));
    }

    [Fact]
    public void TestRidingThemesExistAndLoop()
    {
        foreach (var role in new[] { MusicRole.Surf, MusicRole.Bicycle, MusicRole.EyeBoy, MusicRole.EyeGirl })
        {
            var song = MusicLibrary.Get(MusicDirector.Resolve(role, null, MusicLibrary.Exists)!)!;
            Assert.True(song.Loops, $"{song.Id} should loop");
            Assert.True(song.LoopDuration() >= 8, $"{song.Id} loops after only {song.LoopDuration():0.0} s");
        }
    }

    [Fact]
    public void TestTheCoreRolesHaveSongsOfTheirOwn()
    {
        // Plan 05 · A5 and A6: every role has its own song; the fallbacks are for a region that brings only some of its own
        foreach (var role in Enum.GetValues<MusicRole>())
            Assert.True(MusicLibrary.Exists($"{MusicDirector.Common}/{MusicDirector.FileName(role)}"), $"{role} has no song of its own");
        foreach (var region in new[] { null, RegionDatabase.Sinnoh })
        foreach (var role in Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Eye")).Append(MusicRole.Evolution).Append(MusicRole.Rival).Append(MusicRole.Introduction))
        {
            var song = MusicLibrary.Get(MusicDirector.Resolve(role, region, MusicLibrary.Exists)!)!;
            Assert.True(song.Loops, $"{song.Id} should loop");
            Assert.True(song.LoopDuration() >= 8, $"{song.Id} loops after only {song.LoopDuration():0.0} s");
        }
        // Each eye theme is a tune of its own, not a copy of another's
        var eyes = Enum.GetValues<MusicRole>().Where(r => r.ToString().StartsWith("Eye")).Select(r => MusicDirector.Resolve(r, null, MusicLibrary.Exists)).ToList();
        Assert.Equal(eyes.Count, eyes.Distinct().Count());
        // The Marts play their own theme, Sinnoh's its own version of it
        MapDatabase.Initialize();
        foreach (var mart in MapDatabase.MapNames.Where(n => n.EndsWith("PokeMart")))
            Assert.Equal("sinnoh/pokemart", MapDatabase.Get(mart).BgmTrack);
    }

    [Fact]
    public void TestAnItemIsReceivedToTheFanfareOfItsKind()
    {
        Assert.Equal(MusicRole.FanfareItem, ScriptRunner.FanfareFor(ItemDatabase.Get("Potion")!));
        Assert.Equal(MusicRole.FanfareTM, ScriptRunner.FanfareFor(ItemDatabase.GetAll().First(i => i.Pocket == ItemPocket.TMsAndHMs)));
        Assert.Equal(MusicRole.FanfareKeyItem, ScriptRunner.FanfareFor(ItemDatabase.GetAll().First(i => i.Pocket == ItemPocket.KeyItems)));

        var library = ScriptLibrary.FromSources(("test", "script S\n give \"Potion\"\n give \"TM01\"\n givebadge Coal\n fanfare evolution"));
        var host = new HeadlessScriptHost();
        var runner = new ScriptRunner(library, host);
        runner.Start(library.All.First());
        runner.RunToEnd();
        Assert.Equal(new[] { "fanfare FanfareItem", "fanfare FanfareTM", "fanfare FanfareBadge", "fanfare FanfareEvolution" }, host.Log.Where(l => l.StartsWith("fanfare")));
    }

    [Fact]
    public void TestTheOpenAreasPlayTheThemeOfTheirRole()
    {
        // Plan 05 · A6: the original's role for each area (its header's day theme), by our song for it
        var expected = new Dictionary<string, string>
        {
            ["route_203"] = "sinnoh/route203", ["route_204_south"] = "sinnoh/route203", ["route_204_north"] = "sinnoh/route203",
            ["route_205_south"] = "sinnoh/route205", ["valley_windworks_outside"] = "sinnoh/route205", ["fuego_ironworks_outside"] = "sinnoh/route205",
            ["oreburgh_city"] = "sinnoh/oreburgh", ["floaroma_town"] = "sinnoh/floaroma", ["floaroma_meadow"] = "sinnoh/floaroma",
            ["oreburgh_gate_1f"] = "sinnoh/cave", ["oreburgh_gate_b1f"] = "sinnoh/cave", ["ravaged_path"] = "sinnoh/cave",
            ["oreburgh_mine_b1f"] = "sinnoh/mine", ["oreburgh_mine_b2f"] = "sinnoh/mine",
            // The centre (plan 01 · M6)
            ["route_205_north"] = "sinnoh/route205", ["eterna_forest_outside"] = "sinnoh/route205", ["eterna_forest"] = "sinnoh/forest",
            ["eterna_city"] = "sinnoh/eterna", ["route_206"] = "sinnoh/route206", ["route_207"] = "sinnoh/route206", ["route_208"] = "sinnoh/route206",
            ["wayward_cave_1f"] = "sinnoh/cave", ["mt_coronet_1f_south"] = "sinnoh/cave", ["hearthome_city"] = "sinnoh/hearthome",
            ["amity_square"] = "sinnoh/amity_square", ["route_209"] = "sinnoh/route209", ["solaceon_town"] = "sinnoh/solaceon",
            ["solaceon_ruins_room_1"] = "sinnoh/forest"
        };
        MapDatabase.Initialize();
        var themes = Themes().ToDictionary(t => t.Place[(t.Place.IndexOf('/') + 1)..], t => t.Track);
        foreach (var (area, track) in expected)
            Assert.Equal(track, themes[area]);
        // No town shares its theme with another any more
        var towns = new[] { "twinleaf_town", "sandgem_town", "jubilife_city", "oreburgh_city", "floaroma_town", "eterna_city", "hearthome_city", "solaceon_town" };
        Assert.Equal(towns.Length, towns.Select(t => themes[t]).Distinct().Count());
    }

    [Fact]
    public void TestACaveSoundsTheSameByDayAndByNight()
    {
        // The original's caves have one theme: their map headers give SEQ_D_04 or SEQ_D_05 by day and by night alike
        foreach (var id in new[] { "sinnoh/cave", "sinnoh/mine", "sinnoh/forest", "sinnoh/amity_square" })
        {
            var song = MusicLibrary.Get(id)!;
            Assert.False(song.HasNight);
            Assert.Equal(song.Duration(), song.Duration(night: true));
            var player = new SongPlayer();
            player.Start(song, atNight: true);
            Assert.False(player.Night);
        }
        Assert.True(MusicLibrary.Get("sinnoh/oreburgh")!.HasNight);
        Assert.Throws<FormatException>(() => Mml.Parse("test", "night some\ntrack a flute\n  c1 |\n"));
        Assert.False(Mml.Parse("test", "night none\ntrack a flute\n  c1 |\n").HasNight);
    }

    /// <summary>The legendary and mythical Pokémon with a theme of Sinnoh's own, in <c>sinnoh/legendary</c> (2026-12-25).</summary>
    private static readonly string[] SinnohsLegends =
    {
        "uxie", "mesprit", "azelf", "dialga", "palkia", "heatran", "regigigas", "giratina", "cresselia", "phione", "manaphy",
        "darkrai", "shaymin", "arceus",
    };

    [Fact]
    public void TestEveryLegendaryAndMythicalHasABattleThemeOfItsOwn()
    {
        var grand = PokemonDatabase.GetAll().Where(s => s.Legendary || s.Mythical).OrderBy(s => s.DexNumber).ToList();
        Assert.True(grand.Count >= 94);
        var themes = new HashSet<string>();
        foreach (var species in grand)
        {
            string key = MusicDirector.LegendaryKey(species.Name);
            // The shared theme everywhere, but for Sinnoh's own fourteen in Sinnoh (2026-12-25)
            foreach (var region in RegionDatabase.All.Select(r => r.Id).Append(null))
                Assert.Equal($"{(region == RegionDatabase.Sinnoh && SinnohsLegends.Contains(key) ? "sinnoh" : "common")}/legendary/{key}",
                    MusicDirector.WildBattleTheme(species, region, MusicLibrary.Exists));
            foreach (var id in new[] { null, RegionDatabase.Sinnoh }.Select(r => MusicDirector.WildBattleTheme(species, r, MusicLibrary.Exists)!).Distinct())
            {
                Assert.True(themes.Add(id), $"{species.Name} shares {id}");
                var song = MusicLibrary.Get(id)!;
                Assert.StartsWith("Battle!", song.Title);
                Assert.True(song.Loops && song.LoopDuration() >= 18, $"{id} loops after {song.LoopDuration():0.0} s");
                // A battle theme: it turns agitated while the player's Pokémon is in the red
                Assert.True(song.LowHpTempo > 1.0, $"{id} plays no faster in the red");
                Assert.Contains(song.Tracks, t => t.When == TrackWhen.LowHp);
                Assert.Contains(song.Tracks, t => t.LowHpInstrument != null);
            }
        }
        // They are Sinnoh's: every legendary and mythical Pokémon first met there
        Assert.Equal(SinnohsLegends.Order(), grand.Where(s => s.Generation == 4).Select(s => MusicDirector.LegendaryKey(s.Name)).Order());
        // Nothing else is in the folder: every theme there belongs to a species
        var keys = grand.Select(s => MusicDirector.LegendaryKey(s.Name)).ToHashSet();
        Assert.All(MusicLibrary.Ids.Where(i => i.Contains("/legendary/")), i => Assert.Contains(i[(i.LastIndexOf('/') + 1)..], keys));
    }

    [Fact]
    public void TestAWildLegendaryBringsItsOwnTheme()
    {
        var dialga = PokemonDatabase.Get("Dialga")!;
        Assert.Equal(("ho_oh", "type_null", "tapu_koko", "wo_chien"),
            (MusicDirector.LegendaryKey("Ho-Oh"), MusicDirector.LegendaryKey("Type: Null"), MusicDirector.LegendaryKey("Tapu Koko"), MusicDirector.LegendaryKey("Wo-Chien")));
        // Sinnoh's own where it is met in Sinnoh, the shared one anywhere else
        Assert.Equal("sinnoh/legendary/dialga", MusicDirector.WildBattleTheme(dialga, RegionDatabase.Sinnoh, MusicLibrary.Exists));
        Assert.Equal("common/legendary/dialga", MusicDirector.WildBattleTheme(dialga, RegionDatabase.Hisui, MusicLibrary.Exists));
        Assert.Equal("common/legendary/mew", MusicDirector.WildBattleTheme(PokemonDatabase.Get("Mew")!, RegionDatabase.Sinnoh, MusicLibrary.Exists));
        Assert.Equal("common/legendary/mew", MusicDirector.WildBattleTheme(PokemonDatabase.Get("Mew")!, RegionDatabase.Kanto, MusicLibrary.Exists));
        // Anyone else meets the wild battle theme (the region's own where it has one)
        Assert.Equal("sinnoh/battle_wild", MusicDirector.WildBattleTheme(PokemonDatabase.Get("Bidoof")!, RegionDatabase.Sinnoh, MusicLibrary.Exists));
        Assert.Equal("kanto/battle_wild", MusicDirector.WildBattleTheme(PokemonDatabase.Get("Pidgey")!, RegionDatabase.Kanto, MusicLibrary.Exists));
        // A region's own version first; without any, the legendary battle theme, then the wild one
        Assert.Equal("sinnoh/legendary/dialga", MusicDirector.WildBattleTheme(dialga, RegionDatabase.Sinnoh,
            id => id is "sinnoh/legendary/dialga" or "common/legendary/dialga"));
        Assert.Equal("common/battle_legendary", MusicDirector.WildBattleTheme(dialga, null, id => id is "common/battle_legendary" or "common/battle_wild"));
        Assert.Equal("common/battle_wild", MusicDirector.WildBattleTheme(dialga, null, id => id == "common/battle_wild"));
        // After it, the wild victory, as in the original
        Assert.Equal(MusicRole.VictoryWild, MusicDirector.VictoryRole(MusicDirector.BattleRole(Array.Empty<string>())));
    }

    [Fact]
    public void TestTheRivalsThemeCutsInWhileHeTalks()
    {
        // The rival running out of his door into the player (plan 02 · S4): his theme from the bump to his going back in
        var library = ScriptLibrary.Default;
        var outOfHisDoor = library.Find("RivalRunsOut", "twinleaf_town")!;
        var map = new Map(8, 8);
        map.NPCs.Add(new NPC { Key = "rival", Name = "{rival}", GridX = 3, GridY = 2 });
        var host = new HeadlessScriptHost { Map = map, PlayerTile = (3, 3) };
        var runner = new ScriptRunner(library, host);
        runner.Start(outOfHisDoor);
        runner.RunToEnd();
        Assert.Equal(new[] { "music sinnoh/rival", "music area" }, host.Log.Where(l => l.StartsWith("music")));
    }
}
